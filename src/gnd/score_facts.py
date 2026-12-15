"""Project raw asserted populations to complete typed descriptions and source cells."""
from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter

from gnd import acceptance
from gnd.json_input import validate_json_value
from gnd.model import bind_population, resolve_context, structured_derivation_ids
from gnd.model_index import ModelIndex
from gnd.population import Population
from gnd.question_binding import _mapping, _sequence, _text
from gnd.question_values import domain_for
from gnd.values import identity_key


@dataclass
class Observations:
    descriptions: list
    by_source: dict


@dataclass
class _Side:
    population: Population
    covered: set
    descriptions: dict
    incomplete: bool


class Projection:
    """Bind selectors to a single subject position. Never join alternative values."""

    def __init__(self, model, spec, budget):
        validate_json_value(spec)
        fields = ("format", "kind", "source_unit", "one_value")
        _mapping(spec, "$", fields, fields)
        index = ModelIndex.for_model(model)
        kind = _text(spec["kind"], "$.kind")
        if spec["format"] != "gnd-scoring-v1" or index.kind(kind) != "entity":
            raise ValueError("expected a scoring specification for an entity")
        self.model = model
        self.index = index
        self.players = index.role_object_types()
        self.members = index.descendants(kind)
        # Unary membership tokens are distinct from the three-part role facts.
        self.types = {kind: {(kind,)}}
        related = self.members | index.supertype_closure(kind)
        claims = set(structured_derivation_ids(model))
        self.anchors = {}
        for name, players in self.players.items():
            anchors = [role for role, player in players.items() if player in related]
            if anchors and name not in claims:
                self.anchors[name] = anchors

        def selector(place):
            keys = ("fact_type", "role")
            _mapping(place, "selector", keys, keys)
            name, role = (_text(place[k], k) for k in keys)
            anchors = self.anchors.get(name, ())
            if len(anchors) != 1 or role in anchors or role not in self.players[name]:
                raise ValueError("expected a role beside one subject")
            return name, role

        places = sum(map(len, self.players.values()))
        self.source = tuple(selector(item) for item in _sequence(spec["source_unit"], "source_unit", places))
        self.measure = selector(spec["one_value"])
        self.source_roles = frozenset(self.source)
        if len(self.source_roles) != len(self.source):
            raise ValueError("duplicate source selector")
        self.budget = budget
        budget.work(places)
        self.domains = self._neighbor_domains()
        self.context = resolve_context(model) if model.reference_populations else None
        # Intern completed keys across both sides. A shared parent used in
        # many roles never expands into a recursively repeated tuple.
        self.keys = {}

    def _neighbor_domains(self):
        """Validate the asserted neighbors and their key dependencies without reading rows."""
        # With several subject positions each can be a neighbor of another.
        pending = [player for name, anchors in self.anchors.items()
                   for role, player in self.players[name].items()
                   if len(anchors) > 1 or role != anchors[0]]
        domains = {}
        graph = TopologicalSorter()
        cost = len(self.players) + len(self.index.object_types_by_id())
        while pending:
            player = pending.pop()
            if player in domains:
                continue
            self.budget.work(cost)
            domain = domain_for(self.model, self.index, self.players, player, set(), nested=True)
            domains[player] = domain
            self.budget.work(len(domain.parts))
            parents = [self.players[name][role] for (name, role), (_, kind) in domain.parts.items()
                       if kind is None]
            graph.add(player, *parents)
            pending.extend(parents)
        try:
            graph.prepare()
        except CycleError as error:
            raise ValueError("cyclic external identity") from error
        return domains

    def subjects(self, population, protected, *, expected):
        """Establish known memberships and reject provably empty denominators."""
        covered = acceptance._coverage(population, self.context)
        if self.context:
            population = bind_population(self.model, population, references=self.context).combined
        descriptions = {}
        incomplete = False

        def include(player, value):
            nonlocal incomplete
            if acceptance._opaque(value):
                incomplete = True
                return
            if player not in self.types:
                self.budget.work(len(self.index.object_types_by_id()))
                known = self.members.intersection(self.index.supertype_closure(player) | {player})
                self.types[player] = {(kind,) for kind in known}
            self.budget.work(len(self.types[player]))
            descriptions.setdefault(identity_key(value), set()).update(self.types[player])

        for player in self.members:
            for value in population.instances.get(player, ()):
                include(player, value)
        for name, anchors in self.anchors.items():
            players = self.players[name]
            # Even the absence of a protected row is unavailable evidence.
            if name not in covered or name in protected:
                if any(players[anchor] in self.members for anchor in anchors):
                    incomplete = True
                continue
            rows = population.facts.get(name, ())
            self.budget.work(len(rows) * len(anchors) * (len(players) + 1))
            for anchor in anchors:
                if players[anchor] in self.members:
                    for row in rows:
                        include(players[anchor], row[anchor])

        # A source needs all selector facts on the same subject. Missing coverage
        # or an unreadable identity cannot establish an empty set.
        candidates = None if incomplete else descriptions.keys()
        if expected:
            for name in {name for name, _ in self.source} & (covered - protected):
                anchor, = self.anchors[name]
                rows = population.facts.get(name, ())
                if any(acceptance._opaque(r[anchor]) for r in rows):
                    continue
                subjects = {identity_key(r[anchor]) for r in rows}
                candidates = subjects if candidates is None else candidates & subjects
        if candidates is not None and not candidates:
            raise ValueError("empty denominator")
        return _Side(population, covered, descriptions, incomplete)

    def describe(self, side):
        """A local ID groups facts within a side. Only typed neighbor keys cross sides."""
        population, covered, descriptions = side.population, side.covered, side.descriptions
        if side.incomplete or not covered.issuperset(self.anchors):
            raise acceptance.Withheld("missing extraction evidence")
        budget = self.budget
        sources = defaultdict(dict)
        measures = defaultdict(set)
        domains = {}

        def local(value):
            if acceptance._opaque(value):
                raise acceptance.Withheld("unavailable extraction evidence")
            return identity_key(value)

        def nested(name, role, value):
            return neighbor(self.players[name][role], value)

        def neighbor(player, value):
            if player not in domains:
                template = self.domains[player]
                budget.work(len(template.parts))
                domain = deepcopy(template)
                if any(name not in covered for name, _ in domain.parts):
                    raise acceptance.Withheld("missing identity coverage")
                domain.resolve(population, budget, nested_key=nested)
                if domain.status:
                    raise acceptance.Withheld("incomplete identity evidence")
                domains[player] = domain
            domain = domains[player]
            budget.work(len(domain.parts))
            key = player, domain.produced(value)[0]
            return self.keys.setdefault(key, len(self.keys))

        for name, anchors in self.anchors.items():
            players = self.players[name]
            for row in population.facts.get(name, ()):
                for anchor in anchors:
                    subject = local(row[anchor])
                    if subject not in descriptions:
                        continue
                    cells = []
                    for role, player in players.items():
                        if role == anchor:
                            continue
                        value = row[role]
                        key = local(value)
                        token = None if role in anchors and key == subject else neighbor(player, value)
                        cells.append((role, token))
                        place = name, role
                        if place in self.source_roles and sources[subject].setdefault(place, token) != token:
                            raise ValueError("ambiguous source binding")
                        if place == self.measure:
                            measures[subject].add(token)
                    descriptions[subject].add((name, anchor, tuple(cells)))

        by_source = defaultdict(set)
        for subject, parts in sources.items():
            if len(parts) == len(self.source):
                by_source[tuple(parts[p] for p in self.source)].update(measures[subject])
        return Observations([frozenset(parts) for parts in descriptions.values()], by_source)
