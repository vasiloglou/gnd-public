"""Project cited source rows into an event's facts during a reviewed restructuring."""

from __future__ import annotations

from operator import itemgetter

from pydantic import BaseModel, ConfigDict, Field, field_validator

from gnd import exact_numbers
from gnd.artifacts import canonical_json_bytes
from gnd.model_queries import ordered_declared_roles
from gnd.values import identity_key


class _Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Assignment(_Entry):
    """One occurrence, addressed within its source fact at the reviewed digest."""

    row: int = Field(strict=True, ge=0)
    key: str = Field(min_length=1)

    @field_validator("key")
    @classmethod
    def _valid_key(cls, value):
        if value != value.strip():
            raise ValueError("an event key must be nonblank with no surrounding whitespace")
        return value


class Projection(_Entry):
    """Map every non-event target role to the source role supplying its value."""

    fact_type: str = Field(min_length=1)
    roles: dict[str, str] = Field(min_length=1)
    # Omit the default so earlier approvals and journal entries retain their identities.
    multiple: bool = Field(default=False, strict=True, exclude_if=lambda value: not value)


class RowMapping(_Entry):
    """The event of each row and the destinations of its displaced roles."""

    fact_type: str = Field(min_length=1)
    assignments: tuple[Assignment, ...] = Field(min_length=1)
    project: tuple[Projection, ...] = Field(min_length=1)


def _players(fact):
    players = {}
    for role in ordered_declared_roles(fact):
        name = role.get("role_name")
        if not isinstance(name, str) or not name or name in players:
            raise ValueError(f"row mapping needs distinct named roles on {fact['id']}")
        players[name] = role.get("object_type")
    return players


def _provenance(fact):
    evidence = fact.get("provenance", {})
    if not isinstance(evidence, dict) or any(not isinstance(evidence.get(field, []), list)
                                              for field in ("spans", "sample_spans")):
        raise ValueError(f"invalid provenance on {fact['id']}")
    return evidence


def _index(mapping, rows):
    keys = {}
    for entry in mapping.assignments:
        if entry.row >= len(rows):
            raise ValueError(f"unknown row {entry.row} of {mapping.fact_type}")
        if entry.row in keys:
            raise ValueError(f"duplicate assignment of {mapping.fact_type} row {entry.row}")
        keys[entry.row] = entry.key
    if len(keys) != len(rows):
        raise ValueError(f"row mapping must cover every row of {mapping.fact_type}")
    return keys


def _citations(fact, count):
    bindings = _provenance(fact).get("sample_spans", [])
    spans = {}
    for entry in bindings:
        row = entry.get("row") if isinstance(entry, dict) else None
        if type(row) is not int or not 0 <= row < count or row in spans or not isinstance(entry.get("span"), dict):
            raise ValueError(f"invalid sample span on {fact['id']}")
        spans[row] = entry["span"]
    return spans


class _Target:
    """One added fact, indexed by event or by complete typed tuple."""

    def __init__(self, fact, entity, *, multiple, index):
        self.fact = fact
        self.multiple = multiple
        self.players = _players(fact)
        events = [role for role, player in self.players.items() if player == entity]
        if len(events) != 1:
            raise ValueError(f"row target {fact['id']} needs exactly one event role")
        self.event = events[0]
        del self.players[self.event]
        # Read in destination order even when sources list their mappings differently.
        self.fields = [(itemgetter(role), index.primitive(player, variant="strict"))
                       for role, player in self.players.items()] if multiple else []
        self.positions = {}
        self.rows = []
        self.spans = {}
        self.bindings = {}
        self.cite(_provenance(fact).get("spans", []))

    def cite(self, spans):
        for span in spans:
            self.spans.setdefault(canonical_json_bytes(span), span)

    def _tuple_key(self, key, values):
        # Normalize only for comparison. The cited row keeps its original spelling.
        cells = []
        for read, primitive in self.fields:
            value = read(values)
            if primitive in exact_numbers.KINDS and isinstance(value, str):
                value = exact_numbers.parse(primitive, value)
            cells.append(value)
        return identity_key((key, *cells))

    def add(self, key, values, span):
        row = {self.event: key, **values}
        identity = self._tuple_key(key, values) if self.multiple else key
        position = self.positions.setdefault(identity, len(self.rows))
        if position == len(self.rows):
            self.rows.append(row)
        elif not self.multiple and identity_key(self.rows[position]) != identity_key(row):
            raise ValueError(f"conflicting values for the same event in {self.fact['id']}")
        if span is not None:
            # U6 allows one binding per row. Keep all evidence, including secondary
            # citations, and record every source row's destination in the journal.
            self.bindings.setdefault(position, span)
            self.cite([span])
        return position

    def finish(self):
        self.fact["sample_population"] = self.rows
        if self.spans:
            self.fact.setdefault("provenance", {})["spans"] = list(self.spans.values())
        if self.bindings:
            self.fact.setdefault("provenance", {})["sample_spans"] = [
                {"row": row, "span": span} for row, span in self.bindings.items()]


def _projections(mapping, source, players, displaced, targets, redacted):
    remaining = set(displaced)
    selected = {}
    for projection in mapping.project:
        name = projection.fact_type
        if name not in targets or name in selected:
            raise ValueError(f"unknown or repeated projection target {name} for {mapping.fact_type}")
        target = targets[name]
        if projection.roles.keys() != target.players.keys():
            raise ValueError(f"projection must supply every non-event role of {name}")
        for dest, old in projection.roles.items():
            if old not in remaining or players[old] != target.players[dest]:
                raise ValueError(f"invalid or repeated role mapping from {mapping.fact_type}.{old} to {name}.{dest}")
            remaining.remove(old)
            if (mapping.fact_type, old) in redacted:
                target.fact["redact"] = True
        target.cite(_provenance(source).get("spans", []))
        selected[name] = projection.roles
    if remaining:
        raise ValueError(f"unmapped roles of {mapping.fact_type}: {', '.join(sorted(remaining))}")
    return selected


def move_rows(body, facts, added, redacted, *, index):
    """Fill only the private candidate copies. Return rewired rows and source-to-output bindings."""
    rewires = {entry.fact_type: entry for entry in body.rewire}
    required = {name for name in (*body.remove, *rewires) if facts[name].get("sample_population")}
    names = [entry.fact_type for entry in body.row_mapping]
    if set(names) != required or len(names) != len(required):
        raise ValueError("row mapping must name every populated removed or rewired fact exactly once")
    single, multiple = set(), set()
    for mapping in body.row_mapping:
        for part in mapping.project:
            (multiple if part.multiple else single).add(part.fact_type)
    inconsistent = single & multiple
    if inconsistent:
        raise ValueError(f"all projections must agree on multiple for {', '.join(sorted(inconsistent))}")
    targets = {}
    for fact in added:
        if _provenance(fact).get("sample_spans"):
            raise ValueError("added sample spans must come from the mapped rows")
        if fact["id"] in single or fact["id"] in multiple:
            targets[fact["id"]] = _Target(fact, body.entity["id"], multiple=fact["id"] in multiple, index=index)
    rewritten, destinations = {}, {}
    for mapping in body.row_mapping:
        name = mapping.fact_type
        source = facts[name]
        rows = source["sample_population"]
        keys = _index(mapping, rows)
        spans = _citations(source, len(rows))
        players = _players(source)
        rewire = rewires.get(name)
        displaced = {rewire.role} if rewire else set(players)
        if not displaced <= players.keys():
            raise ValueError(f"unknown role in rewire of {name}")
        selected = _projections(mapping, source, players, displaced, targets, redacted)
        positions = {target: [] for target in selected}
        destinations[name] = positions
        if rewire:
            rewritten[name] = []
        for i, row in enumerate(rows):
            if not isinstance(row, dict) or row.keys() != players.keys():
                raise ValueError(f"row {i} of {name} must supply exactly its declared roles")
            key = keys[i]
            if rewire:
                retained = dict(row)
                del retained[rewire.role]
                retained[rewire.role_name or rewire.role] = key
                rewritten[name].append(retained)
            for target, roles in selected.items():
                values = {dest: row[old] for dest, old in roles.items()}
                positions[target].append(targets[target].add(key, values, spans.get(i)))
    for target in targets.values():
        target.finish()
    return rewritten, destinations
