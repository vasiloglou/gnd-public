"""Measure raw extraction and accepted answers. See scoring-format.md for both wire formats."""
from __future__ import annotations

from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path

from gnd import acceptance, checker, disclosure, question_inputs, questionrules, score_policy
from gnd.artifacts import canonical_json_bytes, is_sha256_hex, sha256_hex
from gnd.datafile import parse_data, parse_failures, read_data_file
from gnd.errors import ModelLoadError, ModelValidationError, PopulationLoadError
from gnd.exits import EXIT_ILL_FORMED, EXIT_IO, EXIT_NO_INPUT
from gnd.extensions import WITNESS_TRACE
from gnd.model import MAX_MODEL_BYTES, resolve_context
from gnd.model_index import scoped
from gnd.population import MAX_POPULATION_BYTES, _build_population, _parse_document_bytes
from gnd.safefs import read_bytes_bounded
from gnd.score_facts import Projection

FORMAT = "gnd-scores-v1"
MAX_BYTES = 1 << 20
MAX_INPUT = 256 * MAX_BYTES
MAX_WORK = 2_000_000
MAX_ROWS = 100_000
RATIOS = {
    "recall": ("instances_right", "expected_instances"),
    "precision": ("instances_right", "extracted_instances"),
    "captions_on_one_measure": ("source_units_on_one_value", "source_units"),
    "needs_that_rejoin": ("needs_that_rejoin", "needs"),
    "rules_that_run": ("cases_with_rows", "cases"),
    "answers_right": ("cases_right", "cases"),
}
INPUTS = {"model", "context", "rules", "cases", "answers", "expected", "extracted", "scoring"}


class _Budget(acceptance._Budget):
    """One additional meter for both populations, all passes, batches and policies."""

    def __init__(self):
        self.remaining = MAX_INPUT
        self.visits = MAX_WORK
        self.rows_left = MAX_ROWS

    def work(self, count):
        self.charge(count)

    def rows(self, count):
        self.rows_left -= count
        if self.rows_left < 0:
            raise acceptance.Withheld("cumulative row limit exceeded")

    def row(self, *_args):
        self.rows(1)
        self.charge()


class _Bindings:
    """Count intermediate bindings at the engine's pre-merge callback, before projection."""

    def __init__(self, total, work):
        self.total = total
        self.work = work

    def charge(self, amount=1):
        self.total.rows(amount)
        self.work(amount)

    def row(self, *_args):
        self.charge()

    @contextmanager
    def trace(self):
        token = WITNESS_TRACE.set(self)
        try:
            yield
        finally:
            WITNESS_TRACE.reset(token)


class _AcceptanceBudget(acceptance._Budget):
    def __init__(self, total):
        super().__init__()
        self.total = total

    def read(self, size):
        self.total.read(size)
        super().read(size)

    def charge(self, amount=1):
        self.total.charge(amount)
        super().charge(amount)

    def check(self, model, pop, **kwargs):
        with _Bindings(self.total, self.charge).trace():
            return checker.check(model, pop, **kwargs)


class _CaseBudget(questionrules._Budget):
    def __init__(self, total, bound, *, preflight=False):
        super().__init__(work_left=bound.remaining_work)
        self.total = total
        self.preflight = preflight

    def inputs(self, size):
        super().inputs(size)
        if not self.preflight:
            self.total.read(size)

    def work(self, count):
        self.total.charge(count)
        super().work(count)

    def rows(self, count):
        self.total.rows(count)
        super().rows(count)


def _ratios(counts, basis):
    keys = {key for pair in RATIOS.values() for key in pair}
    if (not isinstance(counts, dict) or counts.keys() != keys
            or any(type(n) is not int or not 0 <= n <= MAX_ROWS for n in counts.values())):
        raise ValueError("invalid counts")
    if (counts["cases"] > question_inputs.MAX_CASES
            or (basis == "questions" and counts["needs"] > question_inputs.MAX_QUESTIONS)
            or (basis == "questions" and counts["needs_that_rejoin"] > counts["cases_right"])
            or counts["source_units"] > counts["expected_instances"]
            or sum(counts[key] for key in {n for n, _ in RATIOS.values()}) > score_policy.MAX_SELECTED):
        raise ValueError("inconsistent counts")
    result = {}
    for name, (numerator, denominator) in RATIOS.items():
        n, d = counts[numerator], counts[denominator]
        if not d or n > d:
            raise ValueError("invalid ratio")
        result[name] = str(Fraction(n, d))
    return result


def context_digest(model):
    """Bind the ordered include and reference snapshots as well as the authored root."""
    references = resolve_context(model)._snapshots if model.reference_populations else ()
    return sha256_hex(canonical_json_bytes({
        "includes": [item.sha256 for item in model._included],
        "references": [sha256_hex(raw) for _, _, raw in references],
    }))


def attachment(path, model_digest, context, needs_digest, count):
    """Authenticate the identities available to readiness. Other inputs remain historical."""
    try:
        report = read_data_file(path, max_bytes=MAX_BYTES, explicit_strings=True)
        basis = "questions" if needs_digest is None else "needs"
        if (not isinstance(report, dict) or report.keys() != {"format", "scores", "counts", "basis", "inputs"}
                or report["format"] != FORMAT or report["basis"] != basis
                or report["scores"] != _ratios(report["counts"], basis)):
            raise ValueError("invalid report")
        inputs = report["inputs"]
        required = INPUTS if needs_digest is None else INPUTS | {"needs"}
        if (not isinstance(inputs, dict) or inputs.keys() != required
                or not all(is_sha256_hex(value) for value in inputs.values())
                or inputs["model"] != model_digest or inputs["context"] != context
                or inputs.get("needs") != needs_digest
                or (needs_digest is not None and report["counts"]["needs"] != count)):
            raise ValueError("mismatched inputs")
        return {"status": "historical", **report}
    except parse_failures():
        raise ValueError("invalid or mismatched score attachment") from None


def _population(raw, path, model, budget):
    wire = _parse_document_bytes(raw, suffix=Path(path).suffix, source=str(path))
    pop = _build_population(wire, model=model)
    fixed = resolve_context(model)._populations if model.reference_populations else ()
    for part in (pop, *fixed):
        budget.rows(sum(map(len, part.facts.values())) + sum(map(len, part.instances.values())))
    return pop, wire


@scoped
def score(model, *, rules, cases, expected, extracted, scoring, needs=None, parse_needs=None):
    """Read each sidecar once. Grade only complete evidence from one set of inputs."""
    disclosure.resolve()
    total = _Budget()
    inputs = {}

    def read(name, path, limit):
        data = read_bytes_bounded(path, max_bytes=limit)
        total.read(len(data))
        inputs[name] = sha256_hex(data)
        return data

    def document(name, path, limit=MAX_BYTES):
        return parse_data(read(name, path, limit), source=path, max_bytes=limit, explicit_strings=True)

    parsed = question_inputs.parse_rules(document("rules", rules, question_inputs.MAX_BYTES))
    asked = question_inputs.parse_cases(document("cases", cases, question_inputs.MAX_BYTES))["cases"]
    if not asked:
        raise ValueError("empty cases")
    inputs["answers"] = sha256_hex(canonical_json_bytes({item["id"]: item["expect"] for item in asked}))
    spec = document("scoring", scoring)
    # The entry layer supplies its own reader so scoring never imports the
    # round-trip command and there is only one needs grammar.
    if needs is not None and parse_needs is None:
        raise ValueError("a needs file requires the needs reader")
    declared = parse_needs(document("needs", needs))["needs"] if needs is not None else None
    basis = "needs" if declared is not None else "questions"
    questions = parsed["questions"]
    units, linked = score_policy.links(questions, declared)
    total.rows(len(linked))

    root = Path(model)
    stamp = acceptance._stamp(root)
    authored = read("model", root, MAX_MODEL_BYTES)
    size = len(authored)
    bound = questionrules.Bound(root, parsed)
    base = bound.base
    projection = Projection(base, spec, total)
    selections = bound.validate(asked)
    total.work(questionrules.MAX_WORK - bound.remaining_work)
    inputs["context"] = context_digest(base)
    # Binding reopens the root. Equal metadata alone cannot pin its exact bytes.
    total.read(size)
    if (acceptance._stamp(root) != stamp or read_bytes_bounded(root, max_bytes=MAX_MODEL_BYTES) != authored
            or context_digest(bound.model) != inputs["context"]):
        raise OSError("changed model")
    for loaded in (base, bound.model):
        total.read(len(loaded.model_dump_json().encode()) + sum(len(f.raw) for f in loaded._included))
        if loaded.reference_populations:
            total.read(sum(len(data) for _, _, data in resolve_context(loaded)._snapshots))

    gold, _ = _population(read("expected", expected, MAX_POPULATION_BYTES), expected, base, total)
    raw = read("extracted", extracted, MAX_POPULATION_BYTES)
    found, wire = _population(raw, extracted, base, total)
    expected_side = projection.subjects(gold, bound.protected, expected=True)
    extracted_side = projection.subjects(found, bound.protected, expected=False)
    # Reserve repeated input work without resolving any case identity on raw rows.
    bound.reserve(found, asked, selections, _CaseBudget(total, bound, preflight=True))
    if bound.protected & projection.players.keys():
        raise acceptance.Withheld("protected evidence")
    left, right = projection.describe(expected_side), projection.describe(extracted_side)
    if not left.by_source or not right.descriptions:
        raise ValueError("empty denominator")
    admission = _AcceptanceBudget(total)
    admission.read(len(raw))
    evidence, retained, _ = acceptance._evaluate(base, found, admission, "view.json", wire=wire, source_size=size)
    acceptance._encode(evidence, acceptance.MAX_EVIDENCE - 1)
    if retained is None:
        raise acceptance.Withheld("accepted population unavailable")

    with _Bindings(total, total.work).trace():
        results = bound.answer(retained, asked, budget=_CaseBudget(total, bound), typed=True)
    counts = score_policy.credits(left, right, questions, results, units, linked, total)
    report = {"format": FORMAT, "basis": basis, "inputs": inputs, "counts": counts,
              "scores": _ratios(counts, basis)}
    acceptance._encode(report, MAX_BYTES - 1)
    return report


def run(model, **files):
    """Map refusal classes without quoting inputs, identifiers or partial scores."""
    try:
        return 0, score(model, **files), None
    except FileNotFoundError:
        return EXIT_NO_INPUT, None, "missing input file"
    except OSError:
        return EXIT_IO, None, "could not read stable inputs"
    except (acceptance.Withheld, questionrules.EvaluationLimit):
        return 1, None, "incomplete, protected or over-budget scoring evidence"
    except (ModelLoadError, ModelValidationError, PopulationLoadError, *parse_failures()):
        return EXIT_ILL_FORMED, None, "invalid scoring inputs or empty denominator"
