"""Select an accepted population by repeated checking and native GND inference.

Only opaque integer keys cross into the disposition model. The checker owns
participation, including the covered-empty family predicate. The public format
lives in skills/gnd-question-rules/references/acceptance-format.md.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from importlib.resources import as_file, files
from pathlib import Path

from gnd import checker, disclosure, safefs, semantic_spec
from gnd.artifacts import ArtifactError, read_regular_bounded_at
from gnd.datafile import load_model_file, parse_failures
from gnd.errors import (
    ModelLoadError,
    ModelValidationError,
    PopulationLoadError,
    TraceModelUnsupportedError,
)
from gnd.exits import EXIT_ILL_FORMED, EXIT_IO, EXIT_NO_INPUT
from gnd.extension_preparation import CHECKED_EXTENSIONS
from gnd.extension_selection import extension_request, selected_extensions
from gnd.extensions import WITNESS_TRACE
from gnd.graphs import strongly_connected_components
from gnd.model import (
    Model,
    bind_population,
    resolve_context,
    retained_root,
    structured_derivation_ids,
)
from gnd.model_index import ModelIndex, scoped
from gnd.population import (
    MAX_POPULATION_BYTES,
    Population,
    _build_population,
    _parse_document_bytes,
    load_population_bytes,
)
from gnd.redaction import RedactionPolicy
from gnd.semantic_adapter import adapt_snapshot
from gnd.semantic_rows import scalar_identity
from gnd.universe import constraint_role_refs, instance_values_of
from gnd.values import canonical_scalar, identity_key

POLICY = files("gnd").joinpath("policies", "acceptance.orm.yaml")
MAX_PASSES = 64
MAX_VISITS = 100_000
MAX_INPUT = 128 * 1024 * 1024
MAX_EVIDENCE = 32 * 1024 * 1024


class Withheld(Exception):
    """The bounded operation could not establish a complete result."""


def _encode(value, limit):
    out = bytearray()
    for chunk in json.JSONEncoder(ensure_ascii=False, allow_nan=False, sort_keys=True).iterencode(value):
        data = chunk.encode()
        if len(data) > limit - len(out):
            raise Withheld("output limit exceeded")
        out.extend(data)
    return bytes(out)


class _Budget:
    def __init__(self):
        self.visits = MAX_VISITS
        self.remaining = MAX_INPUT

    def read(self, size):
        self.remaining -= size
        if self.remaining < 0:
            raise Withheld("cumulative input limit exceeded")

    def charge(self, amount=1):
        self.visits -= amount
        if self.visits < 0:
            raise Withheld("cumulative work limit exceeded")

    def row(self, *_args):
        self.charge()

    def check(self, model, pop, **kwargs):
        # Use the evaluator's own pre-merge and product charges. Keep no trace.
        token = WITNESS_TRACE.set(self)
        try:
            return checker.check(model, pop, **kwargs)
        finally:
            WITNESS_TRACE.reset(token)


def _policy(model, facts, subjects, budget):
    """Validate the adapter population and require a total disjoint partition."""
    budget.charge(sum(map(len, facts.values())))
    data = _encode({"population": {"model": POLICY.name, "source": "tool-output",
                                   "producer": "gnd accept", "covers": sorted(facts)},
                    "facts": facts}, MAX_POPULATION_BYTES)
    budget.read(len(data) + len(model.model_dump_json().encode()))
    pop = load_population_bytes(data, source="evidence.json", model=model)
    limit = min(10_000, budget.visits)
    names = extension_request(("usable", "excluded", "unknown"), limit)
    with selected_extensions(names, limit) as extensions:
        budget.check(model, pop)
    if extensions.keys() != set(names):
        raise Withheld("missing policy extension")
    result = {}
    for name, extension in extensions.items():
        if extension["status"] != "complete" or extension["fact_type"] != name:
            raise Withheld("incomplete policy evaluation")
        budget.charge(len(extension["rows"]))
        for row in extension["rows"]:
            key = row["subject"]
            if type(key) is not int or key in result or key not in subjects:
                raise Withheld("ambiguous policy result")
            result[key] = name
    if result.keys() != subjects:
        raise Withheld("missing policy result")
    return result


@dataclass(frozen=True)
class _Requirement:
    kind: str
    hosts: frozenset[str]
    reason: dict


def _requirements(index):
    for ref, rule, host in index.iter_constraints_shared():
        if rule["type"] not in {"mandatory", "mandatory-disjunctive"} or rule["status"] != "confirmed":
            continue
        if host is not None:
            roles = [(host["id"], rule["role"])]
        else:
            roles = [(r["fact_type"], r["role"]) for r in constraint_role_refs(rule)]
        kinds = {index.role_object_type(name, role) for name, role in roles}
        if len(kinds) != 1 or None in kinds:
            raise Withheld("unresolved mandatory subject")
        kind, = kinds
        if index.kind(kind) == "entity":
            reason = {"rule": ref, "type": rule["type"], "modality": rule["modality"]}
            if host is not None:
                reason["fact_type"] = host["id"]
            if "id" in rule:
                reason["id"] = rule["id"]
            yield _Requirement(kind, frozenset(name for name, _ in roles), reason)


def _opaque(value):
    return isinstance(value, dict) and set(value) == {"$opaque"}


def _occurrences(pop, players):
    """Visit each source cell once, before expanding subtype membership."""
    for kind, values in pop.instances.items():
        for value in values:
            yield kind, value
    for name, rows in pop.facts.items():
        for row in rows:
            for role, kind in players[name].items():
                yield kind, row[role]


class _Subjects:
    """Connect observed memberships upward, including ungoverned subtypes."""

    def __init__(self, index, population, players, kinds, private_types, budget):
        subtypes = {child for children in index.subtype_children().values() for child in children}
        type_count = len(index.object_types_by_id()) if subtypes else 0
        ancestors = {}

        def parents(kind):
            if kind not in subtypes:
                return ()
            if kind not in ancestors:
                # supertype_closure scans the declarations on each new type.
                budget.charge(type_count)
                ancestors[kind] = index.supertype_closure(kind)
            return ancestors[kind]

        # A protected role can name a shared identity through any ancestor.
        protected = private_types | {p for kind in private_types for p in parents(kind)}
        self.hidden = set()
        members = {kind: {} for kind in sorted(kinds)}
        links = defaultdict(list)
        for position, (kind, value) in enumerate(_occurrences(population, players)):
            if kind not in kinds and kind not in subtypes:
                continue
            # One unreadable cell can appear in several universes. Its label
            # never establishes equality with a different cell.
            unreadable = _opaque(value)
            key = ("unreadable", position) if unreadable else identity_key(value)
            node = (kind, key)
            if node in links:  # Its entire ancestor closure is already linked.
                continue
            supers = parents(kind)
            budget.charge(1 + len(supers))
            links[node].extend((parent, key) for parent in supers)
            for parent in supers:
                links[parent, key].append(node)
            for owner in (kind, *supers):
                if owner in members:
                    members[owner].setdefault(key, value)
                    if unreadable:
                        self.hidden.add(owner)

        self.ids = {}
        for number, group in enumerate(strongly_connected_components(links, links)):
            governed = {kind for kind, _ in group if kind in kinds}
            if not governed:
                continue
            if any(kind in protected for kind, _ in group):
                self.hidden.update(governed)
            for node in group:
                self.ids[node] = number
        self.by_kind = {kind: {self.ids[kind, k]: value for k, value in values.items()}
                        for kind, values in members.items()}

    def get(self, kind, value):
        if _opaque(value):
            return None
        return self.ids.get((kind, identity_key(value)))


def _observations(requirements, population, verdicts, subjects, active, model, covered, hidden):
    """Project actual verdicts, coverage and named witnesses without reading messages."""
    facts = {name: [] for name in ("requires_check", "covered", "passed", "breached", "offender")}
    reasons = defaultdict(list)
    observed = defaultdict(list)
    for row in verdicts:
        observed[row.constraint_ref].append(row)
    snapshot = None
    for number, requirement in enumerate(requirements):
        kind, reason = requirement.kind, requirement.reason
        members = subjects.by_kind[kind].keys() & active
        if not members:
            continue
        obligation = {"obligation": number}
        facts["requires_check"].extend({"subject": s, **obligation} for s in members)
        if not requirement.hosts <= covered:
            continue
        facts["covered"].append(obligation)
        rows = observed[reason["rule"]]
        if kind in hidden or len(rows) != 1:
            continue
        row, = rows
        if (row.constraint_type != reason["type"] or row.status != "confirmed"
                or row.modality != reason["modality"]):
            continue
        verdict = row.verdict
        witnesses = {subjects.get(kind, value) for value in row.offending_facts}
        if verdict == "vacuous":
            # Ordinary reporting stops before the family predicate on an empty
            # relation. Ask that same registered predicate about the full roster.
            if snapshot is None:
                snapshot = adapt_snapshot(model, population)
                rules = {rule.ref: rule for rule in snapshot.constraints}
            rule = rules[reason["rule"]]
            if semantic_spec.applicability_of(rule, snapshot) != "vacuous-empty-subject":
                continue
            state, missing = semantic_spec.snapshot_family_result(rule, snapshot)
            if state < 0:
                continue
            primitive = ModelIndex.for_model(model).primitive(kind, variant="strict")
            by_scalar = {scalar_identity(canonical_scalar(subjects.by_kind[kind][s], primitive)): s for s in members}
            witnesses = {by_scalar.get(scalar_identity(value)) for value, in missing}
            verdict = "pass" if state else "fail"
        if not witnesses <= members:
            continue
        if verdict == "pass":
            facts["passed"].append(obligation)
        elif verdict in {"warning", "fail"}:
            facts["breached"].append(obligation)
        else:
            continue
        for subject in witnesses:
            facts["offender"].append({"subject": subject, **obligation})
            reasons[subject].append(reason)
    return facts, reasons


def _document(pop, claims, wire=None):
    header = pop.model_dump(exclude={"facts", "instances", "warnings"}, exclude_none=True)
    header["covers"] = sorted(set(pop.covers) - claims)
    instances = pop.instances if wire is None else wire.get("instances", {})
    facts = pop.facts if wire is None else wire["facts"]
    return {"format_version": pop.format_version, "population": header,
            "instances": {k: list(v) for k, v in instances.items()},
            "facts": {k: list(v) for k, v in facts.items() if k not in claims}}


def _reload(model, document, budget, target):
    raw = _encode(document, MAX_POPULATION_BYTES - 1) + b"\n"
    budget.read(len(raw))
    return load_population_bytes(raw, source=target, model=model), raw


def _prune(document, pop, players, subjects, excluded):
    """Remove all participating rows and explicit roster entries, preserving wire spellings."""
    for kind, values in pop.instances.items():
        document["instances"][kind] = [
            wire for value, wire in zip(values, document["instances"][kind], strict=True)
            if subjects.get(kind, value) not in excluded]
    for name, rows in pop.facts.items():
        document["facts"][name] = [
            wire for row, wire in zip(rows, document["facts"][name], strict=True)
            if not any(subjects.get(kind, row[role]) in excluded for role, kind in players[name].items())]


def _restore_members(model, combined, subjects, active, document):
    # A deleted link may have been the last assertion naming its other
    # endpoint. Carry that member forward for the next mandatory check.
    changed = False
    for kind, members in subjects.by_kind.items():
        # Hidden types keep their original obligations without a witness.
        # In particular, an opaque cell cannot become a roster identity.
        if kind in subjects.hidden:
            continue
        present = {subjects.get(kind, v) for v in instance_values_of(kind, model, combined)}
        lost = (active & members.keys()) - present
        if lost:
            document["instances"].setdefault(kind, []).extend(members[s] for s in sorted(lost))
            changed = True
    return changed


def _report(subjects, states, reasons, claims, initial, retained, status):
    kinds = {}
    for kind, members in subjects.by_kind.items():
        items = [{"instance": value, "reasons": reasons[s]} for s, value in members.items()
                 if states[s] == "excluded"]
        items.sort(key=lambda item: json.dumps(item["instance"], sort_keys=True))
        kinds[kind] = {"instances": len(members), "usable": sum(states[s] == "usable" for s in members),
                       "unusable": items, "unknown": sum(states[s] == "unknown" for s in members)}
    view = {"status": status}
    if retained is not None:
        rows = sum(map(len, retained.facts.values()))
        view.update(rows=rows, rows_left_out=initial - rows, claims_left_out=sorted(claims))
    return {"format": "gnd-acceptance-v1", "kinds": kinds, "view": view,
            "unusable": sum(v == "excluded" for v in states.values()),
            "unknown": sum(v == "unknown" for v in states.values())}


def _coverage(candidate, context):
    """Completeness must come from the owner, even if another file lists the fact."""
    if context is None:
        return set(candidate.covers)
    owners = dict(context._owners)
    covered = set(candidate.covers) - owners.keys()
    for (origin, _, _), fixed in zip(context._snapshots, context._populations, strict=True):
        covered.update(name for name in fixed.covers if owners.get(name) == origin.id)
    return covered


def _evaluate(model, population, budget, target, *, wire=None, source_size=0):
    index = ModelIndex.for_model(model)
    players = index.role_object_types()
    budget.charge(len(players) * len(index.object_types_by_id()))
    requirements = tuple(_requirements(index))
    kinds = {r.kind for r in requirements}
    with as_file(POLICY) as path:
        policy = load_model_file(path)
    redaction = RedactionPolicy.from_model(model)
    protected = {name for name in players if redaction.fact_roles(name) or redaction.derivation_roles(name)}
    derived = set(structured_derivation_ids(model))
    claims = derived & (population.facts.keys() | set(population.covers))
    document = _document(population, claims, wire)
    model_size = max(len(model.model_dump_json().encode()), source_size + sum(len(f.raw) for f in model._included))
    initial = sum(map(len, document["facts"].values()))
    context = resolve_context(model) if model.reference_populations else None
    fixed = context._populations if context else ()
    if context:
        model_size += sum(len(raw) for _, _, raw in context._snapshots)
    covered = _coverage(population, context) - claims
    reference_visits = sum(_visits(p, players) for p in fixed)
    states, reasons = {}, {}
    subjects = None
    for _ in range(MAX_PASSES):
        budget.read(model_size)
        pop, raw = _reload(model, document, budget, target)
        budget.charge(_visits(pop, players) + reference_visits + len(requirements))
        combined = bind_population(model, pop, references=context).combined if context else pop
        if subjects is None:
            # Protect identities by role, and evidence by the relations it reads.
            private_types = {players[name][role] for name, role in redaction.effective_roles}
            private_types.update(index.denoted_by(private_types))
            subjects = _Subjects(index, combined, players, kinds, private_types, budget)
            active = set(subjects.ids.values())
            hidden = subjects.hidden | {r.kind for r in requirements if r.hosts & protected}
        elif _restore_members(model, combined, subjects, active, document):
            budget.read(model_size)
            budget.charge(_visits(combined, players))
            pop, raw = _reload(model, document, budget, target)
            combined = bind_population(model, pop, references=context).combined if context else pop
        # Price the complete obligation product before either checker sees it.
        if len(active) > 10_000:
            raise Withheld("policy selection limit exceeded")
        sizes = {kind: len(members.keys() & active) for kind, members in subjects.by_kind.items()}
        budget.charge(sum(sizes[r.kind] for r in requirements))
        _price_predicates(requirements, combined, model, covered, budget)
        report = _check_candidate(model, combined, context, index, derived, budget)
        evidence, why = _observations(requirements, combined, report.verdicts, subjects,
                                      active, model, covered, hidden)
        disposition = _policy(policy, evidence, active, budget) if active else {}
        states.update(disposition)
        reasons.update(why)
        excluded = {s for s, state in disposition.items() if state == "excluded"}
        # Unknown subjects stay active while independent exclusions cascade.
        if not excluded or any(_participates(p, players, subjects, excluded) for p in fixed):
            if "unknown" in disposition.values():
                status = "unknown"
            elif excluded:
                status = "fixed-reference"
            else:
                status = "protected" if protected else "ready"
            if status != "ready":
                pop = raw = None
            return _report(subjects, states, reasons, claims, initial, pop, status), pop, raw
        active -= excluded
        _prune(document, pop, players, subjects, excluded)
    raise Withheld("population check limit exceeded")


def _visits(pop, players):
    return sum(map(len, pop.instances.values())) + sum(
        len(rows) * (1 + len(players[name])) for name, rows in pop.facts.items())


def _check_candidate(model, pop, context, index, derived, budget):
    """Reserve join prefixes before the checker materializes guarded bindings."""
    pending = []

    def reserve(names, extensions):
        product = 1
        for name in names:
            rows = extensions[name].rows if name in extensions else pop.facts.get(name, ())
            product *= len(rows)
            budget.charge(product)

    for _, rule, _ in index.iter_constraints_shared():
        if rule["type"] == "guarded":
            names = [atom["fact_type"] for atom in rule["antecedent"]]
            if derived.isdisjoint(names):
                reserve(names, {})
            else:
                pending.append(names)

    # This observation runs after derivation and before constraint evaluation.
    def observe(_model, _pop, extensions):
        for names in pending:
            reserve(names, extensions)

    token = CHECKED_EXTENSIONS.set(observe)
    try:
        return budget.check(model, pop, references=context)
    finally:
        CHECKED_EXTENSIONS.reset(token)


def _price_predicates(requirements, pop, model, covered, budget):
    """The reference disjunction and covered-empty providers scan roster pairs."""
    counts = {}

    def reserve(kind, rows):
        if kind not in counts:
            counts[kind] = len(instance_values_of(kind, model, pop))
        budget.charge(counts[kind] * (counts[kind] + rows))

    for r in requirements:
        if (r.reason["type"] == "mandatory" and r.hosts <= covered
                and not any(pop.facts.get(name) for name in r.hosts)):
            reserve(r.kind, 0)

    # The checker also evaluates proposed disjunctions and value roles.
    # Count each role, including two positions in the same relation.
    index = ModelIndex.for_model(model)
    admitted = set(pop.covers)
    for _, rule, _ in index.iter_constraints_shared():
        if rule["type"] == "mandatory-disjunctive":
            refs = tuple(constraint_role_refs(rule))
            if refs and all(ref["fact_type"] in admitted for ref in refs):
                kind = index.role_object_type(refs[0]["fact_type"], refs[0]["role"])
                reserve(kind, sum(len(pop.facts.get(ref["fact_type"], ())) for ref in refs))


def _participates(pop, players, subjects, excluded):
    return any(subjects.get(kind, value) in excluded for kind, value in _occurrences(pop, players))


@scoped
def accepted(model: Model, population: Population) -> tuple[dict, Population | None]:
    """Evaluate loaded inputs without publication. The returned view is model-validated."""
    disclosure.resolve()
    if not population.matches_validation_marker(model):
        raise PopulationLoadError("acceptance requires a validated population")
    budget = _Budget()
    report, retained, _ = _evaluate(model, population, budget, "view.json")
    _encode(report, MAX_EVIDENCE - 1)
    return report, retained


def _stamp(path):
    info = path.stat()
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _publish(model, inputs, target, raw, budget):
    """Recheck the read set before a create-only publication."""
    root = inputs[0][0].parent
    pins = [(item.path, item.raw) for item in model._included]
    if model.reference_populations:
        pins.extend((path, data) for _, path, data in resolve_context(model)._snapshots)
    try:
        if pins:
            with retained_root(root) as directory:
                for path, data in pins:
                    budget.read(len(data))
                    current, _ = read_regular_bounded_at(directory, path, max_bytes=len(data))
                    if current != data:
                        raise OSError("input changed")
        if any(_stamp(path) != stamp for path, stamp in inputs):
            raise OSError("input changed")
        safefs.publish_new_files([(target, raw)])
    except (FileNotFoundError, ArtifactError) as error:
        raise OSError("view publication failed") from error


@scoped
def accept(model: str | Path, population: str | Path, *, view: str | Path | None = None) -> dict:
    """Report on a population and optionally create a separate checked view."""
    disclosure.resolve()
    model, population = Path(model), Path(population)
    model_stamp = _stamp(model)
    loaded = load_model_file(model)
    inputs = [(model, model_stamp), (population, _stamp(population))]
    data = safefs.read_bytes_bounded(population, max_bytes=MAX_POPULATION_BYTES)
    # The population loader's two steps, retaining the wire spelling of exact
    # values alongside their validated counterparts, including composite cells.
    wire = _parse_document_bytes(data, suffix=population.suffix, source=str(population))
    pop = _build_population(wire, model=loaded)
    if view is not None and (Path(view).exists() or Path(view).is_symlink()):
        raise ValueError("view target must be new")
    budget = _Budget()
    budget.read(len(data))
    report, _, raw = _evaluate(loaded, pop, budget, view or "view.json",
                               wire=wire, source_size=model_stamp[2])
    report["population_sha256"] = hashlib.sha256(data).hexdigest()
    if view is not None and raw is not None:
        report["view"]["sha256"] = hashlib.sha256(raw).hexdigest()
    _encode(report, MAX_EVIDENCE - 1)
    if view is not None and raw is not None:
        _publish(loaded, inputs, Path(view), raw, budget)
    return report


def run(model, population, *, view=None):
    """Translate failures without disclosing any input values or paths."""
    try:
        report = accept(model, population, view=view)
    except FileNotFoundError:
        return EXIT_NO_INPUT, None, "missing input file"
    except OSError:
        return EXIT_IO, None, "could not read inputs or publish view"
    except Withheld as error:
        return 1, None, str(error)
    except TraceModelUnsupportedError as error:
        return EXIT_ILL_FORMED, None, str(error)
    except (ModelLoadError, ModelValidationError, PopulationLoadError, *parse_failures()):
        return EXIT_ILL_FORMED, None, "invalid model, population, references or view target"
    return int(view is not None and report["view"]["status"] != "ready"), report, None
