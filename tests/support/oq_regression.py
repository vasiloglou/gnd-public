"""Paths and helpers of the ontology-from-questions regression case.

The case is a made-up world under
``tests/fixtures/ontology-from-questions/regression/``. Its entry point is the
README there; the answer key is under ``expected/``.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import shutil
import sys
import unicodedata
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML
from support.cli_runner import RunResult, run_main
from support.repository import REPO_ROOT

from gnd.anchors import canonical_document_text

CASE = REPO_ROOT / "tests" / "fixtures" / "ontology-from-questions" / "regression"
SPEC = CASE / "spec"
GROWTH = CASE / "growth"
SEED = GROWTH / "seed.orm.yaml"
GROWN = CASE / "grown" / "model.orm.yaml"
REPAIRED = CASE / "repaired" / "model.orm.yaml"
PINNED_ROOT = CASE / "pinned" / "root.orm.yaml"
REPORTS = CASE / "reports"
POPULATIONS = CASE / "populations"
EXPECTED = CASE / "expected"
NOMINATIONS = CASE / "nominations" / "transaction-family.json"
FINDER_BASELINE = EXPECTED / "finder-baseline.json"
ROUNDS = (1, 2, 3, 4)
ROUND_DOCUMENTS = ("01-measures.md", "02-figures.md", "03-transactions.md", "04-profit-attribution.md")


def reply_path(number: int) -> Path:
    return GROWTH / f"round-{number:02d}.reply.json"


def proposal_path(number: int) -> Path:
    return GROWTH / f"round-{number:02d}.proposal.json"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_yaml(path: Path) -> Any:
    return YAML(typ="safe").load(path.read_text(encoding="utf-8"))


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def canonical_text(raw: bytes) -> str:
    """The text a quote is located in: NFC of the strict UTF-8 decoding."""
    return canonical_document_text(raw)


def locate(text: str, quote: str, occurrence: int | None = None) -> tuple[int, int] | None:
    """The half-open code-point span of QUOTE in TEXT, by the host's locating rule.

    Without OCCURRENCE the quote must match exactly once. With it (0-based) it
    selects that match. Anything else does not locate.
    """
    starts = []
    position = text.find(quote) if quote else -1
    while position >= 0:
        starts.append(position)
        position = text.find(quote, position + 1)
    if occurrence is None:
        if len(starts) != 1:
            return None
        start = starts[0]
    elif isinstance(occurrence, bool) or not isinstance(occurrence, int) or not 0 <= occurrence < len(starts):
        return None
    else:
        start = starts[occurrence]
    return start, start + len(quote)


def table_row(text: str, span: tuple[int, int]) -> tuple[list[str], list[str]] | None:
    """The header cells and the cells of the pipe-table row that SPAN starts in.

    A table is a run of lines that begin with a pipe, and its first line is the
    header. A row is its cells between single pipes. A row that escapes a pipe,
    or whose cell count differs from the header's, is no row here.
    """
    lines = text.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    (index,) = [number for number in range(len(lines)) if starts[number] <= span[0] < starts[number + 1]]
    top = index
    while top > 0 and lines[top - 1].startswith("|"):
        top -= 1

    def cells(line: str) -> list[str] | None:
        inner = line.strip()
        if "\\" in inner or not (inner.startswith("|") and inner.endswith("|") and len(inner) >= 2):
            return None
        return [cell.strip() for cell in inner[1:-1].split("|")]

    header, row = cells(lines[top]), cells(lines[index])
    if header is None or row is None or len(header) != len(row):
        return None
    return header, row


def gnd(*args: str | Path, cwd: Path | None = None) -> RunResult:
    """Run the GND CLI in process and keep its exit code and streams."""
    return run_main([str(arg) for arg in args], cwd=cwd)


def spec_document_args(labels: tuple[str, ...] = ROUND_DOCUMENTS) -> list[str]:
    arguments: list[str] = []
    for label in labels:
        arguments += ["--document", str(SPEC / label)]
    return arguments


def replay_rounds(workspace: Path, rounds: tuple[int, ...] = ROUNDS, *, extra: tuple[str, ...] = ()) -> Path:
    """Apply the committed round proposals to a copy of the seed under WORKSPACE.

    Returns the model path. Each round is previewed and applied with the
    additive policy, as the growth procedure says.
    """
    workspace.mkdir(parents=True, exist_ok=True)
    workspace = workspace.resolve()
    model = workspace / "model.orm.yaml"
    shutil.copyfile(SEED, model)
    for number in rounds:
        proposal = workspace / proposal_path(number).name
        shutil.copyfile(proposal_path(number), proposal)
        preview = workspace / f"preview-{number:02d}.json"
        common = ["--workspace", workspace, "--records", workspace / "records", "--policy", "additive"]
        previewed = gnd("evolve", "preview", model, proposal, *common, "--out", preview, *extra, cwd=workspace)
        if previewed.returncode != 0:
            raise AssertionError(f"round {number} preview: {previewed.returncode}\n"
                                 f"{previewed.stdout.decode()}\n{previewed.stderr.decode()}")
        applied = gnd("evolve", "apply", model, proposal, "--preview", preview, *common, cwd=workspace)
        if applied.returncode != 0:
            raise AssertionError(f"round {number} apply: {applied.returncode}\n"
                                 f"{applied.stdout.decode()}\n{applied.stderr.decode()}")
    return model


def derived_fact_type(model: dict[str, Any], identifier: str, binding: dict[str, Any]) -> dict[str, Any]:
    """BINDING (a needs-file binding) as a structured derived fact type of MODEL.

    A head role takes the object type its part names, or else the player of
    the first positive body role that binds its variable. In an unattended
    model the new fact type cites the spans of the first body fact type.
    """
    fact_types = {item["id"]: item for item in model["fact_types"]}
    clauses = binding.get("clauses", [binding])
    players: dict[str, str] = {}
    for clause in clauses:
        for atom in clause["body"]:
            roles = {role["role_name"]: role["object_type"] for role in fact_types[atom["fact_type"]]["roles"]}
            for role, term in atom["bind"].items():
                if isinstance(term, str) and term.startswith("$"):
                    players.setdefault(term, roles[role])
    head = binding.get("head") or clauses[0]["head"]
    types = binding.get("head_types", {})
    roles = [{"object_type": types.get(name) or players[term], "role_name": name} for name, term in head.items()]
    slots = " ".join("{" + role["object_type"] + ":" + role["role_name"] + "}" for role in roles)
    reading = identifier.replace("_", " ") + " " + slots
    rule = {key: binding[key] for key in ("body", "negate", "where", "aggregate", "clauses", "head") if key in binding}
    fact_type: dict[str, Any] = {"id": identifier, "reading": reading, "roles": roles, "derivation": "derived",
                                 "storage": "computed", "derivation_rule": rule}
    first = fact_types[clauses[0]["body"][0]["fact_type"]]
    if model.get("source", {}).get("mode") == "unattended":
        fact_type["provenance"] = {"spans": first["provenance"]["spans"]}
    return fact_type


def write_bound_model(source: Path, workspace: Path, bindings: dict[str, dict[str, Any]]) -> Path:
    """A copy of the model at SOURCE under WORKSPACE with one derived fact type per binding.

    The copy sits beside a copy of the model's reference populations, so a
    model that declares them still binds.
    """
    workspace.mkdir(parents=True, exist_ok=True)
    model = load_yaml(source)
    for identifier, binding in bindings.items():
        model["fact_types"].append(derived_fact_type(model, identifier, binding))
    references = source.parent / "references"
    if references.is_dir():
        shutil.copytree(references, workspace / "references", dirs_exist_ok=True)
    target = workspace / "model.orm.yaml"
    target.write_text(json.dumps(model, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return target


def write_claim(population: Path, workspace: Path, claims: dict[str, list[dict[str, Any]]],
                name: str = "claim.pop.json") -> Path:
    """A copy of POPULATION that also claims CLAIMS, complete, for derived fact types."""
    document = load_json(population)
    for fact_type, rows in claims.items():
        document["facts"][fact_type] = rows
        document["population"]["covers"].append(fact_type)
    target = workspace / name
    target.write_text(json.dumps(document, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return target


# --- The needs file in the format the round-trip check reads ---

# The one quantity OQ0's file names two ways; the check tells meanings apart by part name.
NEEDS_PART_NAMES = {"N08-share-or-amount": {"amount": "consideration"}}


def _projected_clause(item: dict[str, Any], head: dict[str, Any] | None, constants: dict[str, Any]) -> dict[str, Any]:
    body = [{"fact_type": atom["fact_type"],
             "bind": {role: "$" + role if role in constants and constants[role] == term else term
                      for role, term in atom["bind"].items()}} for atom in item["body"]]
    result = {"body": body, "head": dict(item.get("head") or head)}
    for key in ("negate", "where"):
        if key in item:
            result[key] = item[key]
    return result


def project_needs(binding_key: str) -> dict[str, Any]:
    """OQ0's needs file as a gnd-needs-v1 document holding each need's BINDING_KEY binding.

    A body literal becomes the variable of a constant when the role carries
    the constant's name and the literal is its value. Nothing else changes
    but the part names of NEEDS_PART_NAMES; the keys v1 does not have are
    left out.
    """
    needs = []
    for need in load_yaml(CASE / "needs.v0.yaml")["needs"]:
        source = need[binding_key]
        given, fixed = dict(need.get("constants") or {}), dict(source.get("constants") or {})
        constants = {**given, **fixed}
        names = NEEDS_PART_NAMES.get(need["id"], {})
        if "clauses" in source:
            binding = {"clauses": [_projected_clause(item, source.get("head"), constants) for item in source["clauses"]]}
        else:
            binding = _projected_clause(source, None, constants)
        if "head_types" in source:
            binding["head_types"] = dict(source["head_types"])
        if "part_roles" in source:
            binding["part_roles"] = {names.get(part, part): role for part, role in source["part_roles"].items()}
        if fixed:
            binding["constants"] = fixed
        projected = {"id": need["id"], "question": need["question"],
                     "parts": [{**part, "name": names.get(part["name"], part["name"])} for part in need["parts"]],
                     "grain": need["grain"], "rows_per_instance": need["rows_per_instance"], "binding": binding}
        if given:
            projected["constants"] = given
        needs.append(projected)
    return {"format": "gnd-needs-v1", "needs": needs}


# --- The planning folder is closed to this milestone's tests (plan B2) ---

# Written in two pieces, so no source file of this milestone holds the name.
PLANNING_NAME = ".gnd-" + "planning"
PLANNING_ROOT = (REPO_ROOT / PLANNING_NAME).resolve()
PLANNING_READERS = frozenset({"planning_tree", "pyrel_application_successors", "rf1_pins", "rf5_sources",
                              "rf8_sources", "rf9_ci_sources"})


def _identity(path: Path) -> tuple[int, int] | None:
    try:
        status = os.stat(path)
    except OSError:
        return None
    return status.st_dev, status.st_ino


def under_planning(target: Any) -> bool:
    """Whether TARGET, a path an open call was given, is the planning folder or lies in it.

    A folder is recognized by what it is on disk, not by how its path is
    spelled, so a symbolic link or another spelling of the same folder counts.
    """
    if isinstance(target, int):
        return False
    try:
        given = Path(os.fsdecode(target))
        resolved = Path(os.path.realpath(given))
    except (TypeError, ValueError, OSError):
        return False
    if not given.is_absolute() and any(part.casefold() == PLANNING_NAME.casefold() for part in given.parts):
        return True  # a relative path may be opened against another folder than the current one
    if resolved == PLANNING_ROOT or PLANNING_ROOT in resolved.parents:
        return True
    planning = _identity(PLANNING_ROOT)
    return planning is not None and any(_identity(folder) == planning for folder in (resolved, *resolved.parents))


GUARDED_EVENTS = frozenset({"open", "os.listdir", "os.scandir", "os.chdir"})
_GUARD: dict[str, Any] = {"installed": False, "refused": None}


def _audit(event: str, arguments: tuple[Any, ...]) -> None:
    refused = _GUARD["refused"]
    if refused is None or event not in GUARDED_EVENTS or not arguments:
        return
    target = os.getcwd() if arguments[0] is None else arguments[0]  # a listing without a path lists this folder
    if under_planning(target):
        refused.append(os.fsdecode(target))
        raise AssertionError(f"a test of this milestone opened a planning file: {target}")


@pytest.fixture(autouse=True)
def planning_guard() -> Iterator[list[str]]:
    """Fail any open or listing of a path under the planning folder; yields the refused paths.

    The check is an interpreter audit hook, so it sees every way of opening a
    file: ``open``, ``io.open``, ``io.FileIO``, ``os.open`` and ``Path`` methods.
    A hook cannot be removed, so it is installed once and is idle between tests.
    """
    if not _GUARD["installed"]:
        sys.addaudithook(_audit)
        _GUARD["installed"] = True
    refused: list[str] = []
    _GUARD["refused"] = refused
    try:
        yield refused
    finally:
        _GUARD["refused"] = None


def string_constants(source: Path) -> list[str]:
    """Every string constant of the Python file at SOURCE."""
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    return [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]


def imported_modules(source: Path) -> set[str]:
    """The last name of every module the Python file at SOURCE imports, and every name it imports from one."""
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {alias.name.rsplit(".", 1)[-1] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.add(node.module.rsplit(".", 1)[-1])
            names |= {alias.name for alias in node.names}
    return names


# --- Made-up names only (plan B1, decision D7 of the phase spec) ---

def _capital(character: str) -> bool:
    """Whether CHARACTER is an upper-case or a title-case letter, by its Unicode category."""
    return unicodedata.category(character) in {"Lu", "Lt"}


def words(text: str) -> list[tuple[str, bool]]:
    """The words of TEXT, each with whether it continues the run of the word before it.

    A word is a maximal run of letters and of the marks that combine with
    them, cut where a lower-case letter meets a capital one, so the parts of
    ``PeriodEnd`` are two words. A word continues a run when nothing or only
    white space separates it from the word before.
    """
    found: list[tuple[str, bool]] = []
    current = ""
    joined = False
    gap_is_space = True
    for character in text:
        if character.isalpha() or (current and unicodedata.category(character).startswith("M")):
            if current and current[-1].islower() and _capital(character):
                found.append((current, joined))
                current, joined = "", True
            elif not current:
                joined = gap_is_space and bool(found)
            current += character
            continue
        if current:
            found.append((current, joined))
            current, gap_is_space = "", True
        gap_is_space = gap_is_space and character.isspace()
    if current:
        found.append((current, joined))
    return found


def capitalized_runs(text: str) -> list[tuple[str, ...]]:
    """Each maximal run of adjacent words of TEXT that begin with a capital letter."""
    runs: list[tuple[str, ...]] = []
    run: list[str] = []
    for word, joined in words(text):
        if not _capital(word[0]):
            if run:
                runs.append(tuple(run))
            run = []
            continue
        if run and not joined:
            runs.append(tuple(run))
            run = []
        run.append(word)
    if run:
        runs.append(tuple(run))
    return runs


NAME_GAP = ";"


def without_names(text: str, roster: list[str]) -> str:
    """TEXT with each whole occurrence of a roster name replaced by a separator.

    An occurrence is whole when no letter or digit touches it on either side.
    Longer names are taken first, so a name inside a longer name is not taken
    out of it.
    """
    for name in sorted({unicodedata.normalize("NFC", name) for name in roster}, key=len, reverse=True):
        position = text.find(name)
        while position >= 0:
            end = position + len(name)
            touching = text[max(position - 1, 0):position] + text[end:end + 1]
            if any(character.isalnum() for character in touching):
                position = text.find(name, position + 1)
                continue
            text = text[:position] + NAME_GAP + text[end:]
            position = text.find(name, position + len(NAME_GAP))
    return text


def unknown_names(text: str, roster: list[str], ordinary: set[str]) -> list[str]:
    """The capitalized words of TEXT that are neither in a roster name nor ordinary words.

    Roster names are taken out whole first, in the text's NFC form. Of what
    is left, each run of capitalized words that are not ordinary is unknown,
    so a piece of a roster name is unknown too.
    """
    unknown: list[str] = []
    for run in capitalized_runs(without_names(unicodedata.normalize("NFC", text), roster)):
        part: list[str] = []
        for word in [*run, None]:
            if word is not None and word not in ordinary:
                part.append(word)
                continue
            if part:
                unknown.append(" ".join(part))
            part = []
    return unknown


def string_scalars(value: Any) -> Iterator[str]:
    """Every string in a loaded YAML or JSON value, keys included, whatever container holds it."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, Mapping):
        for key, item in value.items():
            yield from string_scalars(key)
            yield from string_scalars(item)
    elif isinstance(value, Iterable) and not isinstance(value, bytes | bytearray):
        for item in value:
            yield from string_scalars(item)


def fixture_strings(path: Path) -> list[str]:
    """The string scalars of one fixture file; a Markdown file is one string."""
    if path.suffix == ".json":
        return list(string_scalars(load_json(path)))
    if path.suffix == ".yaml":
        return list(string_scalars(load_yaml(path)))
    return [path.read_text(encoding="utf-8")]


def roster_names(names: dict[str, Any]) -> list[str]:
    return [name for kind in names["roster"].values() for name in kind]


# --- The answer key, recomputed from the gold facts ---

def whole(value: Fraction) -> str:
    """VALUE as the key writes it: an integer when it is one, else a fraction."""
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def absolute(gold: dict[str, Any], amount: str, scale: str) -> Fraction:
    return Fraction(amount) * 10 ** gold["scales"][scale]


def figures(gold: dict[str, Any], **parts: str) -> list[dict[str, Any]]:
    """The gold observations whose parts equal PARTS."""
    return [row for row in gold["observations"] if all(row.get(key) == value for key, value in parts.items())]


class NotOneFigure(LookupError):
    """A figure an answer is computed from is not held exactly once."""


def _revenue(gold: dict[str, Any], firm: str, quarter: str, measure: str = "revenue") -> Fraction:
    rows = figures(gold, firm=firm, period=quarter, measure=measure, scope="company")
    if len(rows) != 1:
        raise NotOneFigure(firm, quarter, measure, len(rows))
    return absolute(gold, rows[0]["amount"], rows[0]["scale"])


def _breakdown(gold: dict[str, Any], scope: str, keys: tuple[str, ...], parameters: dict[str, Any]
               ) -> list[dict[str, str]]:
    rows = figures(gold, firm=parameters["firm"], period=parameters["quarter"], measure="revenue", scope=scope)
    return [{**{key: row[key] for key in keys}, "amount": whole(absolute(gold, row["amount"], row["scale"]))}
            for row in rows]


def _profit(gold: dict[str, Any], parameters: dict[str, Any]) -> list[dict[str, str]]:
    """Profit for the period; where it is not printed and the firm states it has no
    non-controlling interests for the period, the attributable profit is the same figure."""
    firm, quarter = parameters["firm"], parameters["quarter"]
    rows = figures(gold, firm=firm, period=quarter, measure="profit_for_period", scope="company")
    stated = any(row["firm"] == firm and row["period"] == quarter and row["kind"] == "no_non_controlling_interests"
                 for row in gold["statements"])
    if not rows and stated:
        rows = figures(gold, firm=firm, period=quarter, measure="profit_attributable_to_owners", scope="company")
    return [{"amount": whole(absolute(gold, row["amount"], row["scale"]))} for row in rows]


def _acquisitions(gold: dict[str, Any], parameters: dict[str, Any]) -> list[dict[str, Any]]:
    return [row for row in gold["acquisitions"] if row["acquirer"] == parameters["firm"]
            and parameters.get("business", row["business"]) == row["business"]]


def _latest(gold: dict[str, Any], firm: str, *, first: bool = False) -> str:
    ends = {row["period_end"]: row["period"] for row in gold["observations"] if row["firm"] == firm}
    return ends[min(ends) if first else max(ends)]


def growth(gold: dict[str, Any], firm: str, parameters: dict[str, Any]) -> tuple[Fraction, Fraction]:
    before = _revenue(gold, firm, parameters["quarter1"])
    after = _revenue(gold, firm, parameters["quarter2"])
    return (after - before) / before, after - before


def _best(scores: dict[str, Fraction]) -> list[dict[str, str]]:
    return [{"firm": firm} for firm, score in scores.items() if score == max(scores.values())]


ANSWERERS = {
    "Q01": lambda gold, p: [{"amount": whole(_revenue(gold, p["firm"], p["quarter"]))}],
    "Q02": lambda gold, p: _breakdown(gold, "division", ("division",), p),
    "Q03": lambda gold, p: _breakdown(gold, "region", ("region",), p),
    "Q04": lambda gold, p: _breakdown(gold, "division_by_region", ("division", "region"), p),
    "Q05": _profit,
    "Q06": lambda gold, p: [
        {"amount": whole(absolute(gold, row["amount"], row["scale"]))}
        for row in figures(gold, firm=p["firm"], period=p["quarter"], measure="profit_attributable_to_owners")],
    "Q07": lambda gold, p: [
        {"business": row["business"], "seller": row["seller"], "announced": row["announced"],
         "completed": row["completed"],
         "consideration": whole(absolute(gold, row["consideration"], row["scale"]))}
        for row in _acquisitions(gold, p)],
    "Q08": lambda gold, p: [
        {"completed": row["completed"], "share_percent": row["share_percent"]} if row["share_percent"] is not None
        else {"completed": row["completed"], "amount": whole(absolute(gold, row["consideration"], row["scale"]))}
        for row in _acquisitions(gold, p)],
    "Q09": lambda gold, p: [{"quarter": _latest(gold, p["firm"])}],
    "Q10": lambda gold, p: [
        {"firm": row["firm"], "amount": whole(absolute(gold, row["amount"], row["scale"]))}
        for row in figures(gold, division=p["division"], period=p["quarter"], measure="revenue", scope="division")],
    "Q11": lambda gold, p: [{"amount": whole(sum(
        (_revenue(gold, firm, p["quarter"], "operating_profit") for firm in p["firms"]), Fraction(0)))}],
    "Q12": lambda gold, p: _best({firm: _revenue(gold, firm, p["quarter"]) for firm in p["firms"]}),
    "Q13": lambda gold, p: _best({firm: growth(gold, firm, p)[0] for firm in p["firms"]}),
    "Q14": lambda gold, p: [{"count": str(len({row["division"] for row in figures(
        gold, firm=p["firm"], period=p["quarter"], scope="division")}))}],
}


def ordered(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(rows, key=lambda row: sorted(row.items()))


def answers(gold: dict[str, Any], questions: dict[str, Any]) -> dict[str, list[dict[str, str]]]:
    """The rows each question instance wants, computed from GOLD with exact arithmetic.

    An instance whose answer rests on a figure that GOLD does not hold exactly
    once has no rows.
    """
    found: dict[str, list[dict[str, str]]] = {}
    for question in questions["questions"]:
        for instance in question["instances"]:
            try:
                found[instance["id"]] = ordered(ANSWERERS[question["id"]](gold, instance["parameters"]))
            except NotOneFigure:
                found[instance["id"]] = []
    return found


def with_planted_errors(gold: dict[str, Any], errors: dict[str, Any]) -> dict[str, Any]:
    """A copy of GOLD as an extraction with the ledger's planted errors would give it."""
    observations = [dict(row) for row in gold["observations"] if row["id"] not in errors.get("omitted", [])]
    by_id = {row["id"]: row for row in observations}
    for change in errors.get("changed", []):
        by_id[change["id"]].update(change["set"])
    for extra in errors.get("added", []):
        observations.append({**by_id[extra["copy_of"]], **extra["set"]})
    return {**gold, "observations": observations}


FIGURE_PARTS = ("report", "line_ref", "firm", "measure", "period", "period_end", "scope", "division", "region",
                "printed_amount", "amount", "scale")


def scores(gold: dict[str, Any], extracted: dict[str, Any], questions: dict[str, Any], needs: dict[str, Any]
           ) -> dict[str, str]:
    """The six scores of an extraction against the gold facts, as exact fractions."""
    def parts(row: dict[str, Any]) -> tuple[Any, ...]:
        return tuple(row.get(key) for key in FIGURE_PARTS)

    def line(row: dict[str, Any]) -> tuple[str, str]:
        return row["report"], row["line_ref"].partition(":")[0]

    wanted = Counter(parts(row) for row in gold["observations"])
    found = Counter(parts(row) for row in extracted["observations"])
    right = sum((wanted & found).values())
    lines = {line(row) for row in gold["observations"]}
    measures: dict[tuple[str, str], set[str]] = {}
    for row in extracted["observations"]:
        measures.setdefault(line(row), set()).add(row["measure"])
    key, got = answers(gold, questions), answers(extracted, questions)
    correct = {instance for instance in key if got[instance] == key[instance]}
    asked = {question["id"]: [instance["id"] for instance in question["instances"]]
             for question in questions["questions"]}
    rejoined = [need for need in needs["needs"] if set(asked[need["question"]]) <= correct]
    fractions = {
        "recall": Fraction(right, sum(wanted.values())),
        "precision": Fraction(right, sum(found.values())),
        "captions_on_one_measure": Fraction(sum(1 for item in lines if len(measures.get(item, ())) == 1), len(lines)),
        "needs_that_rejoin": Fraction(len(rejoined), len(needs["needs"])),
        "rules_that_run": Fraction(sum(1 for instance in key if got[instance]), len(key)),
        "answers_right": Fraction(len(correct), len(key)),
    }
    return {name: whole(value) for name, value in fractions.items()}
