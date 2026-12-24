"""Check question cases on an isolated model extension using the ordinary checker."""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from itertools import chain
from pathlib import Path

from gnd import checker, disclosure
from gnd.datafile import load_model_file, parse_failures
from gnd.errors import (
    ModelLoadError,
    ModelValidationError,
    PopulationLoadError,
    TraceModelUnsupportedError,
)
from gnd.exits import EXIT_ILL_FORMED, EXIT_IO, EXIT_NO_INPUT
from gnd.extension_selection import extension_request, selected_extensions
from gnd.model import (
    bind_population,
    derivation_dependencies,
    derivation_strata,
    iter_derivation_clauses,
    resolve_context,
)
from gnd.model._unattended import _declared_spans
from gnd.model_index import ModelIndex, scoped
from gnd.population import MAX_POPULATION_BYTES, Population, load_population_bytes
from gnd.question_binding import TemporaryDeclarations
from gnd.question_inputs import MAX_ROWS, MAX_TOTAL_ROWS, RulesError, load_cases, load_rules
from gnd.question_values import domain_for
from gnd.redaction import RedactionPolicy
from gnd.safefs import read_bytes_bounded
from gnd.terms import variable_name

REPORT_FORMAT = "gnd-question-rules-report-v1"
MAX_EVALUATIONS = 256
MAX_EVIDENCE = 32 * 1024 * 1024
MAX_WORK = 2_000_000
MAX_INPUT_WORK = 128 * 1024 * 1024


class EvaluationLimit(RulesError):
    """Valid case declarations whose evaluation exceeds a work or output ceiling."""


@dataclass
class _Budget:
    rows_left: int = MAX_TOTAL_ROWS
    work_left: int = MAX_WORK
    evidence_left: int = MAX_EVIDENCE

    def rows(self, count):
        self.rows_left -= count
        if self.rows_left < 0:
            raise EvaluationLimit("$.cases", "more than 100000 cumulative rows")

    def work(self, count):
        self.work_left -= count
        if self.work_left < 0:
            raise EvaluationLimit("$.cases", "case work limit exceeded")

    def inputs(self, size):
        if size > MAX_INPUT_WORK:
            raise EvaluationLimit("$.cases", "repeated model, population and reference work exceeds 128 MiB")

    def evidence(self, value):
        for chunk in json.JSONEncoder(ensure_ascii=False, allow_nan=False, sort_keys=True).iterencode(value):
            self.evidence_left -= len(chunk.encode())
            if self.evidence_left < 0:
                raise EvaluationLimit("$.cases", "serialized evidence exceeds 32 MiB")


def _policy(model, index, sets, budget):
    """Propagate all three policies once per dependency component, including cycles."""
    doc = model.model_dump()
    deps = derivation_dependencies(doc)
    redaction = RedactionPolicy.from_model(model)
    protected = set()
    computed = set()
    inputs = {name: {name} for name in sets}
    for fact in index.iter_fact_types_shared():
        name = fact["id"]
        if redaction.fact_roles(name) or redaction.derivation_roles(name):
            protected.add(name)
        for clause in iter_derivation_clauses(fact.get("derivation_rule")):
            if ("aggregate" in clause or clause.get("where") or clause.get("negate")
                    or any(variable_name(term) is None for term in clause["head"].values())):
                computed.add(name)
    for group in derivation_strata(doc):
        read = set(group)
        for name in group:
            read.update(deps[name])
        if read & protected:
            protected.update(group)
        if read & computed:
            computed.update(group)
        used = set()
        for name in read:
            budget.work(len(inputs.get(name, ())))
            used.update(inputs.get(name, ()))
        inputs.update(dict.fromkeys(group, used))
    return computed, protected, inputs


def _bind(path, base, rules):
    extension = TemporaryDeclarations(path, base)
    for kind in ("fact_types", "object_types"):
        for item in rules[kind]:
            if item["id"] in extension.taken:
                raise RulesError("$." + kind, f"the model already declares {item['id']!r}")
    facts = rules["fact_types"]
    objects = rules["object_types"]
    if base.source.get("mode") == "unattended" and (facts or objects):
        documents = {d["sha256"] for d in base.source.get("documents", [])}
        index = ModelIndex.for_model(base)
        owners = chain(index.iter_fact_types_shared(), index.object_types_by_id().values(),
                       (constraint for _, constraint, _ in index.iter_constraints_shared()))
        span = next((span for owner in owners for _, span in _declared_spans(owner, documents, samples=False)), None)
        if span is None and any("provenance" not in entry for entry in (*facts, *objects)):
            raise RulesError("$.fact_types", "no citable source passage for the binding")
        facts = [{"provenance": {"spans": [span]}, **fact} for fact in facts]
        objects = [{"provenance": {"spans": [span]}, **obj} for obj in objects]
    try:
        return extension.load(facts, objects)
    except (ModelValidationError, ModelLoadError) as error:
        raise RulesError("$.fact_types", "the model refuses the declarations") from error


@dataclass
class _Question:
    definition: dict
    parameters: dict
    columns: dict
    sets: dict
    protected: bool

    def players(self):
        return chain(self.parameters.values(), self.columns.values(), self.sets.values())


@dataclass
class _Case:
    identifier: str
    question: _Question
    parameters: dict
    expected: set
    status: str | None


@dataclass
class _Batch:
    sets: dict
    names: set = field(default_factory=set)
    cases: list = field(default_factory=list)


class Bound:
    """Bind once. Population-specific identities and set evaluations belong to one answer call."""

    def __init__(self, model: str | Path, rules: dict):
        if Path(model).is_dir():
            raise IsADirectoryError(model)
        self.base = load_model_file(model)
        self.model = _bind(model, self.base, rules)
        self.index = ModelIndex.for_model(self.model)
        self.players = self.index.role_object_types()
        self.asserted = {f["id"] for f in rules["fact_types"] if f.get("derivation_rule") is None}
        budget = _Budget()
        computed, self.protected, inputs = _policy(self.model, self.index, self.asserted, budget)
        self.questions = {}
        self.domains = {}
        for pos, q in enumerate(rules["questions"]):
            path = f"$.questions[{pos}]"
            parameters, columns, sets = {}, {}, {}
            targets = set()
            for name, place in q.get("sets", {}).items():
                fact = place["fact_type"]
                roles = self.players[fact]
                if len(roles) != 1 or place["role"] not in roles:
                    raise RulesError(path, "a set fact must have the named role alone")
                sets[name] = roles[place["role"]]
            for result in q.get("results", ()):
                fact = result["fact_type"]
                targets.add(fact)
                if q["answer"] == "reported" and fact in computed:
                    raise RulesError(path, "a reported rule carries no aggregate or hidden computation; use computed")
                if inputs[fact] != {p["fact_type"] for p in q["sets"].values()}:
                    raise RulesError(path, "declare exactly the sets read by each projection")
                roles = self.players[fact]
                for kind, types in (("parameters", parameters), ("returns", columns)):
                    for name, role in result[kind].items():
                        if role not in roles:
                            raise RulesError(path, f"the result has no role {role!r}")
                        if types.setdefault(name, roles[role]) != roles[role]:
                            raise RulesError(path, f"incompatible {kind} across projections")
            for player in {*parameters.values(), *columns.values(), *sets.values()}:
                if player not in self.domains:
                    budget.work(len(self.players))
                    self.domains[player] = domain_for(self.model, self.index, self.players, player, self.protected)
            self.questions[q["id"]] = _Question(q, parameters, columns, sets, bool(targets & self.protected))
        self.remaining_work = budget.work_left

    def _prepare(self, item, path, domains, *, preflight=False):
        q = self.questions.get(item["question"])
        if q is None:
            raise RulesError(path, f"no question {item['question']!r}")
        if "inexpressible" in q.definition:
            return _Case(item["id"], q, {}, set(), "inexpressible"), {}, ()

        def token(player, value):
            domain = domains[player]
            read = domain.decode if preflight else domain.supplied
            return read(value, path)[0]

        names = q.parameters.keys() | q.sets.keys()
        if item["parameters"].keys() != names:
            raise RulesError(path, f"question takes {sorted(names)}")
        statuses = {domains[player].status for player in q.players()}
        status = "protected" if q.protected else next((s for s in ("protected", "unavailable") if s in statuses), None)
        parameters, sets, group = {}, {}, {}
        for name, value in item["parameters"].items():
            if name in q.sets:
                if not isinstance(value, list):
                    raise RulesError(path, "a set parameter is a list")
                place = q.definition["sets"][name]
                if preflight:
                    # Equivalent spellings may share a wire in the accepted population.
                    group[place["fact_type"]] = frozenset(token(q.sets[name], member) for member in value)
                    continue
                members = domains[q.sets[name]].members(value, path)
                group[place["fact_type"]] = frozenset(members)
                sets[place["fact_type"]] = [{place["role"]: member} for member in members.values()]
            else:
                if isinstance(value, list):
                    raise RulesError(path, "this parameter holds one value")
                parameters[name] = token(q.parameters[name], value)
        expected = set()
        for row in item["expect"]:
            cells = []
            for column, value in row.items():
                if column in q.columns:
                    cell = token(q.columns[column], value)
                else:
                    # An additional column makes a well-formed row a different answer.
                    cell = json.dumps(value, sort_keys=True)
                cells.append((column, cell))
            expected.add(frozenset(cells))
        return _Case(item["id"], q, parameters, expected, status), sets, frozenset(group.items())

    def validate(self, cases):
        """Validate all typed inputs and count the minimum distinct set selections."""
        selections = set()
        for i, item in enumerate(cases):
            case, _, key = self._prepare(item, f"$.cases[{i}]", self.domains, preflight=True)
            if not case.status and len(selections) <= MAX_EVALUATIONS:
                selections.add(key)
        return len(selections)

    def reserve(self, population, cases, count, budget, *, encoded=None):
        """Charge all supplied rows and repeated inputs after validating the last case."""
        if count > MAX_EVALUATIONS:
            raise EvaluationLimit("$.cases", "more than 256 distinct evaluations")
        if encoded is None:
            encoded = _encode(_document(population))
        size = len(encoded) + len(self.model.model_dump_json().encode())
        if self.base.reference_populations:
            size += sum(len(raw) for _, _, raw in resolve_context(self.base)._snapshots)
        budget.rows(sum(len(item["expect"]) for item in cases))
        budget.inputs(size * count)

    def prepare(self, population: Population, cases: list[dict], budget):
        """Resolve all case inputs and reserve the batches before any evaluation."""
        from copy import deepcopy

        # Binding validates every declaration. Only exercised questions need
        # population identities, including those of their filters and sets.
        asked = {item["question"] for item in cases}
        active = [q for name, q in self.questions.items() if name in asked]
        required = {player for q in active for player in q.players()}
        domains = {player: deepcopy(domain) for player, domain in self.domains.items() if player in required}
        document = _document(population)
        data = _encode(document)
        if not population.matches_validation_marker(self.base):
            population = load_population_bytes(data, source="case.json", model=self.base)
        view = population
        if self.base.reference_populations:
            context = resolve_context(self.base)
            view = bind_population(self.base, population, references=context).combined
        for domain in domains.values():
            domain.resolve(view, budget)
        # A set is injected as asserted facts. Use existing unprotected spellings
        # for identity joins, never a claimed extension or a hidden value.
        players = {player for q in active if not q.protected
                   for player in q.sets.values() if domains[player].primitive is not None}
        if players:
            asserted = {f["id"] for f in self.index.iter_fact_types_shared() if not f.get("derivation_rule")}
            visible = {k: v for k, v in view.facts.items() if k in asserted and k not in self.protected}
            public = view.model_copy(update={"facts": visible})
            budget.work(len(players) * (len(self.players) + sum(map(len, public.instances.values()))
                                        + sum(len(rows) * len(self.players[k]) for k, rows in visible.items())))
            for player in players:
                domains[player].index_members(player, self.model, public)
        groups = {}
        prepared = []
        for i, item in enumerate(cases):
            case, sets, key = self._prepare(item, f"$.cases[{i}]", domains)
            prepared.append(case)
            if not case.status and len(groups) <= MAX_EVALUATIONS:
                group = groups.setdefault(key, _Batch(sets))
                group.names.update(result["fact_type"] for result in case.question.definition["results"])
                group.cases.append(case)
        self.reserve(population, cases, len(groups), budget, encoded=data)
        budget.work(len(groups) * (len(self.players) + sum(map(len, view.facts.values())) + sum(map(len, view.instances.values()))))
        if any(len(batch.names) > 64 for batch in groups.values()):
            raise EvaluationLimit("$.cases", "more than 64 extensions for one set selection")

        return document, domains, prepared, groups

    def answer(self, population: Population, cases: list[dict], *, budget=None, typed=False) -> list[dict]:
        """Evaluate in input order. Scoring consumes the typed sets before comparison."""
        budget = budget or _Budget(work_left=self.remaining_work)
        document, domains, prepared, groups = self.prepare(population, cases, budget)
        results = {}
        for batch in groups.values():
            rows = self._evaluate(document, batch.sets, batch.names, budget)
            # Price the whole case-by-row product before materializing a single projection.
            budget.work(sum(len(rows[p["fact_type"]].get("rows", ())) * (len(p["parameters"]) + len(p["returns"]))
                            for case in batch.cases for p in case.question.definition["results"]))
            for case in batch.cases:
                results[case.identifier] = _compare(case, rows, domains, budget, typed)
        return [results[c.identifier] if not c.status else _outcome(c, c.status) for c in prepared]

    def _evaluate(self, document, sets, names, budget):
        header = document["population"]
        facts = {**document["facts"], **{name: [] for name in self.asserted}, **sets}
        source = {**document, "facts": facts, "population": {**header, "covers": sorted(set(header["covers"]) | self.asserted)}}
        made = load_population_bytes(_encode(source), source="case.json", model=self.model)
        limit = min(MAX_ROWS, budget.rows_left)
        with selected_extensions(extension_request(sorted(names), limit), limit) as rows:
            checker.check(self.model, made)
        for extension in rows.values():
            if extension["status"] == "output-limit":
                raise EvaluationLimit("$.cases", "more than 10000 joint extension rows or 100000 cumulative rows")
            budget.rows(len(extension.get("rows", ())))
        return rows


def _encode(document):
    return json.dumps(document, ensure_ascii=False, allow_nan=False).encode()


def _document(population):
    header = population.model_dump(exclude={"instances", "facts", "warnings"}, exclude_none=True)
    return {"format_version": population.format_version, "population": header,
            "instances": population.instances, "facts": population.facts}


def _outcome(case, status):
    q = case.question.definition
    result = {"case": case.identifier, "question": q["id"], "outcome": status}
    if status == "inexpressible":
        result["reason"] = q["inexpressible"]
    return result


def _compare(case, extensions, domains, budget, typed):
    q = case.question
    projections = q.definition["results"]
    statuses = {extensions[p["fact_type"]]["status"] for p in projections}
    if statuses != {"complete"}:
        return _outcome(case, "protected" if "protected" in statuses else "unavailable")
    got, shown = set(), []
    for result in projections:
        rows = extensions[result["fact_type"]]["rows"]
        for row in rows:
            if any(domains[q.parameters[name]].produced(row[role])[0] != case.parameters[name]
                   for name, role in result["parameters"].items()):
                continue
            cells = {name: domains[q.columns[name]].produced(row[role]) for name, role in result["returns"].items()}
            token = frozenset((name, cell[0]) for name, cell in cells.items())
            if token not in got:
                if len(got) >= MAX_ROWS:
                    raise EvaluationLimit("$.cases", "more than 10000 rows in a case result")
                budget.rows(1)
                output = {name: cell[1] for name, cell in cells.items()}
                budget.evidence(output)
                shown.append(output)
                got.add(token)
    if typed:
        return {"question": q.definition["id"], "wanted": case.expected, "returned": got}
    return {**_outcome(case, "pass" if got == case.expected else "fail"), "answer": q.definition["answer"],
            "rows": shown, "missing": len(case.expected - got), "surplus": len(got - case.expected)}


@scoped
def check(model, rules, population, cases) -> tuple[dict, int]:
    """Read four files and return the complete bounded report with its coverage exit code."""
    disclosure.resolve()
    parsed, asked = load_rules(rules), load_cases(cases)
    bound = Bound(model, parsed)
    pop = load_population_bytes(read_bytes_bounded(population, max_bytes=MAX_POPULATION_BYTES),
                                source=Path(population), model=bound.base)
    results = bound.answer(pop, asked["cases"])
    counts = Counter(item["outcome"] for item in results)
    missing = sorted(bound.questions.keys() - {item["question"] for item in results})
    reasons = [{"question": q["id"], "reason": q["inexpressible"]} for q in parsed["questions"] if "inexpressible" in q]
    report = {"format": REPORT_FORMAT, "questions": len(bound.questions), "inexpressible": reasons,
              "without_a_case": missing, "counts": dict(counts), "cases": results}
    _Budget(evidence_left=MAX_EVIDENCE - 1).evidence(report)  # Include the CLI newline.
    return report, 0 if not reasons and not missing and set(counts) == {"pass"} else 1


def run(model, rules, population, cases):
    """Translate input errors without printing an answer or quoting population values."""
    try:
        report, code = check(model, rules, population, cases)
    except FileNotFoundError:
        return EXIT_NO_INPUT, None, "missing input file"
    except OSError:
        return EXIT_IO, None, "could not read an input file"
    except RulesError as error:
        return EXIT_ILL_FORMED, None, f"rules or cases refused: {error}"
    except TraceModelUnsupportedError as error:
        return EXIT_ILL_FORMED, None, str(error)
    except (ModelLoadError, ModelValidationError, PopulationLoadError, *parse_failures()):
        return EXIT_ILL_FORMED, None, "invalid model, declarations, references or population"
    return code, report, None
