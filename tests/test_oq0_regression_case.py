"""Phase OQ0: the made-up regression case of the ontology-from-questions milestone.

Every test name begins ``test_g0N_`` with the number of the plan gate it
serves. ``tNN`` tests check the corpus, ``rNN`` tests pin today's behaviour for
one finding, and ``xNN`` tests are strict ``xfail`` targets a later phase turns
green. The ledger under the fixture's ``expected/`` folder names each of them.
"""
from __future__ import annotations

import ast
import inspect
import io
import json
import os
import shutil
import subprocess
import sys
import textwrap
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support import oq_regression_build as build
from support.oq_regression import (
    planning_guard,  # noqa: F401 -- autouse for every test of this module
)
from support.repository import REPO_ROOT

from gnd.model import load_model
from gnd.model_index import ModelIndex
from gnd.vocabulary import reading_text

PHASES = {"OQ1a", "OQ1b", "OQ1c", "OQ1d", "OQ2a", "OQ2b", "OQ2c", "OQ2d", "OQ3a", "OQ3b", "OQ3c", "OQ3d", "OQ4a",
          "OQ4b", "OQ5"}
XFAIL_FINDINGS = {7, 8, 10, 15}
MET_FINDINGS = {7, 8, 10, 15}  # targets a later unit has delivered: the test carries no mark
REPLY_KEYS = {"document", "object_types", "fact_types", "subtype_links", "constraints", "derived_fact_types",
              "open_questions"}
OQ_SOURCES = sorted([*(REPO_ROOT / "tests").glob("test_oq*.py"), *(REPO_ROOT / "tests" / "support").glob("oq*.py")])


# --- shared readers ---

def _ledger() -> dict[str, Any]:
    return case.load_yaml(case.EXPECTED / "ledger.yaml")


def _finding(number: int) -> dict[str, Any]:
    (row,) = [row for row in _ledger()["findings"] if row["finding"] == number]
    return row["expected"]


def _gold() -> dict[str, Any]:
    return case.load_yaml(case.EXPECTED / "facts.yaml")


def _questions() -> dict[str, Any]:
    return case.load_yaml(case.CASE / "questions.yaml")


def _needs() -> dict[str, dict[str, Any]]:
    return {need["id"]: need for need in case.load_yaml(case.CASE / "needs.v0.yaml")["needs"]}


def _replies(folder: Path = case.GROWTH) -> list[dict[str, Any]]:
    return [case.load_json(folder / f"round-{number:02d}.reply.json") for number in case.ROUNDS]


def _report(result: Any) -> dict[str, Any]:
    """The check report of a ``gnd check --format json`` run, with or without a reference binding."""
    document = json.loads(result.stdout)
    return document.get("report", document)


def _text(result: Any) -> str:
    return result.stdout.decode("utf-8") + result.stderr.decode("utf-8")


def _claim_exit(workspace: Path, source: Path, population: Path, name: str, binding: dict[str, Any],
                rows: list[dict[str, Any]], *flags: str) -> int:
    """The exit code of ``gnd check`` when POPULATION claims exactly ROWS for BINDING over the model at SOURCE."""
    model = case.write_bound_model(source, workspace, {name: binding})
    assert case.gnd("validate", model).returncode == 0
    claim = case.write_claim(population, workspace, {name: rows}, f"{len(rows)}-rows.pop.json")
    return case.gnd("check", model, claim, *flags).returncode


def _finder(model: Path, *arguments: Any) -> Any:
    return case.gnd("consolidate", "candidates", model.name, *arguments, cwd=model.parent)


def _groups(model: Path) -> list[dict[str, Any]]:
    found = _finder(model)
    assert found.returncode == 0, _text(found)
    return json.loads(found.stdout)["groups"]


def _bundle(workspace: Path, model: Path) -> dict[str, Any]:
    """The extraction bundle of MODEL: its header, its projection and the text of every file."""
    out = workspace / "bundle"
    made = case.gnd("extract", model, "--value-lists", "--out", out)
    assert made.returncode == 0, _text(made)
    files = {path.name: path.read_text(encoding="utf-8") for path in sorted(out.iterdir())}
    assert len(files) == 4
    return {"files": files,
            "covers": json.loads(files["model.artifacts.json"])["header_template"]["covers"],
            "projection": json.loads(files["model.projection.schema.json"])["properties"]["facts"]["properties"]}


def _unknown_names(paths: list[Path]) -> dict[str, list[str]]:
    names = case.load_yaml(case.CASE / "names.yaml")
    roster, ordinary = case.roster_names(names), set(names["ordinary"])
    unknown: dict[str, list[str]] = {}
    for path in paths:
        found = [name for text in case.fixture_strings(path) for name in case.unknown_names(text, roster, ordinary)]
        if found:
            unknown[path.name] = found
    return unknown


def _decoded(files: dict[str, str]) -> list[str]:
    """Every string a bundle carries: the decoded strings of a JSON file, the text of any other."""
    texts: list[str] = []
    for name, content in files.items():
        texts += case.string_scalars(json.loads(content)) if name.endswith(".json") else [content]
    return texts


def _blocks(verbalization: str, model: Path, fact_types: list[str]) -> dict[str, str]:
    """The paragraph of VERBALIZATION whose first line holds the reading of each of FACT_TYPES."""
    readings = {item["id"]: reading_text(item["reading"]) for item in case.load_yaml(model)["fact_types"]
                if item["id"] in fact_types}
    paragraphs = verbalization.split("\n\n")
    found: dict[str, str] = {}
    for name, reading in readings.items():
        (found[name],) = [text for text in paragraphs if reading in text.partition("\n")[0]]
    return found


def _marked_fixed(paragraph: str) -> bool:
    """Whether PARAGRAPH carries the line OQ1b writes under the reading of a fixed, supplied fact type."""
    from gnd.vocabulary import FIXED_FACTS_LINE

    return FIXED_FACTS_LINE in paragraph.split("\n")


def _real_group(group: set[str], counts: dict[str, Any]) -> bool:
    """Whether GROUP lies within one family, or within one fact type and the parts it contains."""
    allowed = [set(family["members"]) for family in counts["families"]]
    wholes: dict[str, set[str]] = {}
    for part, whole in counts["contained_pairs"]:
        wholes.setdefault(whole, {whole}).add(part)
    return any(group <= members for members in [*allowed, *wholes.values()])


def _clauses(binding: dict[str, Any]) -> list[dict[str, Any]]:
    return binding.get("clauses", [binding])


def _disconnected(binding: dict[str, Any]) -> bool:
    """Whether some clause of BINDING has body atoms that no chain of shared variables joins."""
    for clause in _clauses(binding):
        groups: list[set[str]] = []
        for atom in clause["body"]:
            variables = {term for term in atom["bind"].values() if isinstance(term, str) and term.startswith("$")}
            joined = [group for group in groups if group & variables]
            groups = [group for group in groups if not group & variables] + [variables.union(*joined)]
        if len(groups) > 1:
            return True
    return False


def _part_roles(need: dict[str, Any], side: str) -> dict[str, str]:
    """The head role that carries each part of NEED in its SIDE binding: the part's name unless the binding maps it."""
    mapped = need[side].get("part_roles", {})
    return {part["name"]: mapped.get(part["name"], part["name"]) for part in need["parts"]}


def _kind_mismatches(model: Path, needs: dict[str, dict[str, Any]], side: str) -> list[str]:
    """The needs whose SIDE binding gives a bound part an object type of another kind than the part declares."""
    document = case.load_yaml(model)
    kinds = {item["id"]: item["kind"] for item in document["object_types"]}
    wrong = []
    for name, need in needs.items():
        roles = {role["role_name"]: role["object_type"]
                 for role in case.derived_fact_type(document, "need", need[side])["roles"]}
        carried = _part_roles(need, side)
        if any(carried[part["name"]] in roles and kinds[roles[carried[part["name"]]]] != part["kind"]
               for part in need["parts"]):
            wrong.append(name)
    return wrong


def _unbound_parts(needs: dict[str, dict[str, Any]], side: str) -> list[str]:
    """The needs whose SIDE binding has a clause whose head lacks the role of a part."""
    return sorted(name for name, need in needs.items() if not all(
        set(_part_roles(need, side).values()) <= set(clause.get("head", need[side].get("head", {})))
        for clause in _clauses(need[side])))


def _unclosed_text_types(model: Path, needs: dict[str, dict[str, Any]]) -> list[str]:
    """The ledger's first gap kind, computed from the model and the as-grown bindings by its stated rule."""
    document = case.load_yaml(model)
    objects = {item["id"]: item for item in document["object_types"]}
    fact_types = {item["id"]: item for item in document["fact_types"]}
    listed = {rule["object_type"] for rule in document["constraints"] if rule["type"] == "value"}
    naming = {item.get("reference", {}).get("value_type") for item in objects.values()}
    used: set[str] = set()
    for need in needs.values():
        binding = need["as_grown"]
        asked = {binding["head"].get(part["name"]) for part in need["parts"] if part.get("parameter")}
        homes: dict[tuple[str, str], set[str]] = {}
        for atom in binding["body"]:
            roles = {role["role_name"]: role["object_type"] for role in fact_types[atom["fact_type"]]["roles"]}
            for role, term in atom["bind"].items():
                if not term.startswith("$"):
                    used.add(roles[role])
                elif term not in asked:
                    homes.setdefault((term, roles[role]), set()).add(atom["fact_type"])
        used |= {player for (_, player), held in homes.items() if len(held) >= 2}
    return sorted(name for name in used if objects[name]["kind"] == "value"
                  and objects[name].get("primitive") == "String" and name not in listed | naming)


def _tests() -> dict[str, Any]:
    return {name: value for name, value in globals().items() if name.startswith("test_") and callable(value)}


def _test_kind(name: str) -> str:
    """The letter of a test name's own token: the first token after the gate tokens (``t``, ``r`` or ``x``)."""
    own = next(token for token in name.split("_")[1:] if not (token[:1] == "g" and token[1:].isdigit()))
    return own[:1] if own[1:3].isdigit() else ""


def _test_number(name: str) -> int:
    """The number in a test name's own token."""
    own = next(token for token in name.split("_")[1:] if not (token[:1] == "g" and token[1:].isdigit()))
    return int(own[1:3])


def _findings_read(function: Any) -> set[int]:
    """The findings whose ledger row FUNCTION reads, from its source."""
    tree = ast.parse(textwrap.dedent(inspect.getsource(function)))
    return {node.args[0].value for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_finding"
            and node.args and isinstance(node.args[0], ast.Constant)}


def _xfail_marks(function: Any) -> list[Any]:
    return [mark for mark in getattr(function, "pytestmark", []) if mark.name == "xfail"]


# --- G0.1: the models are valid and the rounds replay ---

@pytest.mark.parametrize(("model", "documents"), [
    (case.SEED, ("01-measures.md",)),
    (case.GROWN, case.ROUND_DOCUMENTS),
    (case.REPAIRED, ()),
    (case.PINNED_ROOT, ()),
], ids=["seed", "grown", "repaired", "pinned-root"])
def test_g01_t01_models_validate(model: Path, documents: tuple[str, ...]) -> None:
    """Each model validates with every document it declares, and with documents required."""
    declared = case.load_yaml(model).get("source", {}).get("documents", [])
    assert {item["label"] for item in declared} == set(documents)
    result = case.gnd("validate", model, *case.spec_document_args(documents), "--require-documents")
    assert result.returncode == 0, _text(result)


def test_g01_t02_rounds_replay_to_grown(tmp_path: Path) -> None:
    replayed = case.replay_rounds(tmp_path / "replay")
    assert case.sha256_file(replayed) == case.sha256_file(case.GROWN)


def test_g01_t02_derived_files_are_current() -> None:
    """The committed proposals, nominations and populations equal a fresh build from the authored files."""
    for number, (built, _) in zip(case.ROUNDS, build.defective_rounds(), strict=True):
        assert case.proposal_path(number).read_text(encoding="utf-8") == build.proposal_text(built)
    assert build.RERUN_PROPOSAL.read_text(encoding="utf-8") == build.proposal_text(build.rerun_proposal())
    assert case.load_json(case.NOMINATIONS) == build.nominations()
    gold = _gold()
    populations = {**build.grown_populations(gold), "repaired": build.repaired_population(gold)}
    assert {path.name for path in case.POPULATIONS.iterdir()} == {f"{name}.pop.json" for name in populations}
    for name, document in populations.items():
        assert case.load_json(case.POPULATIONS / f"{name}.pop.json") == document


# --- G0.4: the gold facts locate and add up ---

def test_g04_t03_gold_quotes_locate() -> None:
    gold = _gold()
    texts = {label: case.canonical_text((case.REPORTS / label).read_bytes()) for label in gold["reports"]}
    quoted = [(label, row, "quote") for label, row in gold["reports"].items()]
    for section in ("observations", "acquisitions", "statements", "names", "registry_numbers"):
        quoted += [(row["report"], row, "quote") for row in gold[section]]
    quoted += [(row["report"], row, "completed_quote") for row in gold["acquisitions"]]
    assert len(quoted) == 3 + 38 + 3 + 1 + 5 + 2 + 3
    regions = {row["region"] for row in gold["observations"] if "region" in row}
    for label, row, key in quoted:
        found = case.locate(texts[label], row[key], row.get(f"{key}_occurrence"))
        assert found is not None, (label, row[key])
        if key == "quote" and "printed_amount" in row:
            line, _, column = row["line_ref"].partition(":")
            assert Decimal(row["printed_amount"].replace(",", "")) == Decimal(row["amount"]), row["id"]
            if not row[key].startswith("|"):  # a sentence, not a table row: the amount is one of its words
                assert row["printed_amount"] in [word.rstrip(".") for word in row[key].split()], row["id"]
                continue
            header, cells = case.table_row(texts[label], found)
            assert cells[0] == line and (header.count(column) == 1 if column else len(header) == 3), row["id"]
            assert cells[header.index(column) if column else -1] == row["printed_amount"], row["id"]
            if column in gold["period_ends"]:
                assert column == row["period"], row["id"]
            elif column:
                assert column == row["region"] if "region" in row else column not in regions, row["id"]


def test_g04_t03_locating_rule_refuses_an_ambiguous_quote() -> None:
    assert case.locate("one two one", "one") is None
    assert case.locate("one two one", "one", 1) == (8, 11)
    assert case.locate("one two one", "one", 2) is None
    assert case.locate("one two one", "three") is None


def test_g04_t04_arithmetic_and_answers() -> None:
    gold, key = _gold(), case.load_yaml(case.EXPECTED / "answers.yaml")
    assert case.answers(gold, _questions()) == {name: case.ordered(rows) for name, rows in key["answers"].items()}

    def total(**parts: str) -> Fraction:
        rows = case.figures(gold, measure="revenue", **parts)
        assert rows
        return sum((case.absolute(gold, row["amount"], row["scale"]) for row in rows), Fraction(0))

    sums = key["checks"]["revenue_sums"]
    firm = {"firm": sums["firm"], "period": sums["quarter"]}
    company = total(scope="company", **firm)
    assert case.whole(company) == sums["total"]
    assert total(scope="division", **firm) == total(scope="region", **firm) == company
    assert total(scope="division_by_region", **firm) == company
    for division in ("Retail", "Wholesale"):
        assert total(scope="division_by_region", division=division, **firm) == total(
            scope="division", division=division, **firm)
    for region in ("North", "South"):
        assert total(scope="division_by_region", region=region, **firm) == total(scope="region", region=region, **firm)

    growth = key["checks"]["q13_growth"]
    (asked,) = [instance["parameters"] for question in _questions()["questions"] if question["id"] == "Q13"
                for instance in question["instances"]]
    assert set(growth) == set(asked["firms"])
    for name, stated in growth.items():
        fraction, change = case.growth(gold, name, asked)
        assert (Fraction(stated["fraction"]), Fraction(stated["absolute_change"])) == (fraction, change), name
    percent = key["checks"]["q13_growth_percent"]
    fastest = max(growth, key=lambda name: Fraction(growth[name]["fraction"]))
    assert key["answers"]["Q13-all-2026-Q1-2026-Q2"] == [{"firm": fastest}]
    assert Fraction(growth[fastest]["fraction"]) * 100 == Fraction(percent[fastest])
    largest_change = max(growth, key=lambda name: Fraction(growth[name]["absolute_change"]))
    assert largest_change == key["checks"]["q13_by_absolute_change"] != fastest
    assert key["checks"]["first_reported_quarter"] == {name: "2026-Q1" for name in growth}

    published = {label: report["published_at"] for label, report in gold["reports"].items()}
    instants = {label: datetime.fromisoformat(text) for label, text in published.items()}
    for label, report in gold["reports"].items():
        stated = datetime.fromisoformat(report["published_instant_utc"])
        assert instants[label] == stated and stated.utcoffset() == UTC.utcoffset(None)
    publication = key["checks"]["publication"]
    latest, earliest = max(instants, key=instants.__getitem__), min(instants, key=instants.__getitem__)
    assert publication["latest"] == {"report": latest, "published_at": published[latest]}
    assert publication["earliest"] == {"report": earliest, "published_at": published[earliest]}
    as_text = max(published, key=published.__getitem__)
    assert publication["greatest_as_text"] == {"report": as_text, "published_at": published[as_text]}
    assert as_text != latest


# --- G0.6: made-up names only, and no read of the planning folder ---

def test_g06_t05_names_are_in_the_roster(tmp_path: Path) -> None:
    files = sorted(path for path in case.CASE.rglob("*") if path.is_file())
    assert {path.suffix for path in files} == {".md", ".yaml", ".json"}
    assert _unknown_names(files) == {}
    planted = tmp_path / "planted.md"
    report = (case.REPORTS / "cobwell-instruments.md").read_text(encoding="utf-8")
    planted.write_text(report + "\nThe Sensors division was sold to Zephyrine Holdings Ltd.\n", encoding="utf-8")
    assert _unknown_names([planted]) == {"planted.md": ["Zephyrine Holdings Ltd"]}
    nested = tmp_path / "planted.json"
    pieces = ["Yard Storage Ltd", "Yard\tStorage", "\u01c5uro", "Retail\nNorth Fennick Yard Storage Ltd",
              "Alderbrook Pantry", "JL", "\U0001d4acuillon", "A\u0301lvaro"]
    nested.write_text(json.dumps({"rows": [{"Quillon Mercer": 1}, *pieces]}), encoding="utf-8")
    assert _unknown_names([nested]) == {"planted.json": [
        "Quillon Mercer", "Yard Storage Ltd", "Yard Storage", "\u01c5uro", "Alderbrook Pantry", "JL",
        "\U0001d4acuillon", "\u00c1lvaro"]}
    tagged = tmp_path / "planted.yaml"
    tagged.write_text("rows: !!set {Quillon Mercer: null}\npairs: !!pairs [Zephyrine Holdings: 1]\n", encoding="utf-8")
    assert _unknown_names([tagged]) == {"planted.yaml": ["Quillon Mercer", "Zephyrine Holdings"]}


def test_g06_t06_no_planning_reference_in_sources(tmp_path: Path) -> None:
    assert Path(__file__) in OQ_SOURCES and len(OQ_SOURCES) >= 3
    for source in OQ_SOURCES:
        assert not [text for text in case.string_constants(source) if case.PLANNING_NAME in text], source
        assert not case.imported_modules(source) & case.PLANNING_READERS, source
    planted = tmp_path / "planted.py"
    planted.write_text(f"from support.planning_tree import x\nROOT = 'notes/{case.PLANNING_NAME}/file.md'\n",
                       encoding="utf-8")
    assert [text for text in case.string_constants(planted) if case.PLANNING_NAME in text]
    assert case.imported_modules(planted) & case.PLANNING_READERS == {"planning_tree"}


def test_g06_t06_planning_reader_list_is_current() -> None:
    """The support modules that name the planning folder today are exactly the guard's list."""
    readers = {source.stem for source in (REPO_ROOT / "tests" / "support").glob("*.py")
               if any(case.PLANNING_NAME in text for text in case.string_constants(source))}
    assert readers == case.PLANNING_READERS


def test_g06_t06b_runtime_guard_refuses_planning_open(request: pytest.FixtureRequest, tmp_path: Path) -> None:
    assert "planning_guard" in request.fixturenames
    refused = request.getfixturevalue("planning_guard")
    target = case.PLANNING_ROOT / "PROJECT.md"
    in_pieces = Path(str(REPO_ROOT), "tests", "..", case.PLANNING_NAME[:5] + case.PLANNING_NAME[5:], "PROJECT.md")
    def opened(path: Any, mode: str = "r") -> None:
        with open(path, mode, encoding="utf-8"):
            pass

    def path_opened() -> None:
        with target.open(encoding="utf-8"):
            pass

    def descriptor() -> None:
        os.close(os.open(target, os.O_RDONLY))

    attempts = [lambda: opened(target), path_opened, lambda: target.read_text(encoding="utf-8"),
                lambda: opened(in_pieces), lambda: opened(str(case.PLANNING_ROOT / "milestones" / "new.md"), "w"),
                target.read_bytes, lambda: io.FileIO(target).close(), descriptor,
                lambda: os.listdir(case.PLANNING_ROOT), lambda: sorted(case.PLANNING_ROOT.iterdir())]
    def beside() -> None:
        folder = os.open(REPO_ROOT / "tests", os.O_RDONLY)
        try:
            os.close(os.open(Path("..", case.PLANNING_NAME, "PROJECT.md"), os.O_RDONLY, dir_fd=folder))
        finally:
            os.close(folder)

    attempts += [beside, lambda: os.chdir(case.PLANNING_ROOT)]
    respelled = Path(str(REPO_ROOT), case.PLANNING_NAME.upper(), "PROJECT.md")
    if respelled.exists():
        attempts += [respelled.read_bytes, lambda: opened(respelled)]
    linked = tmp_path / "linked"
    linked.symlink_to(case.PLANNING_ROOT, target_is_directory=True)
    attempts.append((linked / "PROJECT.md").read_bytes)
    for attempt in attempts:
        with pytest.raises(AssertionError, match="planning file"):
            attempt()
    assert len(refused) == len(attempts)
    outside = tmp_path / "outside.txt"
    outside.write_text("readable", encoding="utf-8")
    with open(outside, encoding="utf-8") as stream:
        assert stream.read() == "readable"
    assert not case.under_planning(outside) and not case.under_planning(3)


def test_g06_t06b_every_test_of_the_module_has_the_guard(request: pytest.FixtureRequest) -> None:
    items = [item for item in request.session.items if item.path == Path(__file__)]
    assert items and all("planning_guard" in item.fixturenames for item in items)


# --- G0.2 and G0.3: the ledger ---

def test_g02_t07_ledger_findings() -> None:
    ledger, tests = _ledger(), _tests()
    targets = {row["id"]: row for row in case.load_yaml(case.EXPECTED / "targets.yaml")["targets"]}
    rows = ledger["findings"]
    assert [row["finding"] for row in rows] == list(range(1, 16))
    used: set[str] = set()
    for row in rows:
        for field in ("title", "artifact", "observed", "discriminating_instance", "expected"):
            assert row[field], (row["finding"], field)
        assert row["kind"] in {"tool", "model", "process"}
        target = row["target"]
        assert row["reproduction"] and set(row["reproduction"]) <= set(tests), row["finding"]
        assert all(row["finding"] in _findings_read(tests[name]) for name in row["reproduction"]), row["finding"]
        assert all(not _xfail_marks(tests[name]) for name in row["reproduction"])
        assert target["owners"] and set(target["owners"]) <= PHASES
        if target["kind"] in {"xfail", "met"}:
            assert row["finding"] in XFAIL_FINDINGS
            assert (target["kind"] == "met") == (row["finding"] in MET_FINDINGS)
            assert {_test_number(name) for name in target["tests"]} == {row["finding"]}
            assert all(bool(_xfail_marks(tests[name])) == (target["kind"] == "xfail") for name in target["tests"])
            assert target.get("met_by") in ({None} if target["kind"] == "xfail" else set(target["owners"]))
        else:
            assert target["kind"] == "datum" and row["finding"] not in XFAIL_FINDINGS
            for name in target["rows"]:
                assert targets[name]["finding"] == row["finding"] and targets[name]["expected"]
                assert targets[name]["owner"] in target["owners"]
            used |= set(target["rows"])
    assert used == set(targets)
    assert {row["finding"] for row in targets.values() if "why_not_xfail" in row} == {1, 2, 3, 13}
    named = {name for row in rows for name in [*row["reproduction"], *row["target"].get("tests", [])]}
    assert {name for name in tests if _test_kind(name) in {"r", "x"}} <= named
    assert {_test_kind(name) for name in tests} == {"t", "r", "x"}


def test_g02_t07_ledger_counts_match_the_fixture() -> None:
    counts, needs = _ledger()["counts"], _needs()
    for name in ("gap_report_grown", "gap_report_repaired", "finder", "families", "contained_pairs", "replies",
                 "open_questions", "proposed_rules", "c1_outcomes"):
        assert name in counts
    gap = counts["gap_report_grown"]
    assert [name.partition("-")[0] for name in gap] == ["1", "2", "3", "4", "5", "6", "7"]
    assert all(row["rule"] and row["count"] == len(row.get("items", range(row["count"]))) for row in gap.values())

    replies = _replies()
    assert sum(len(reply["open_questions"]) for reply in replies) == counts["open_questions"] == 7
    assert gap["6-open-questions"]["count"] == 7
    assert sum(len(reply["constraints"]) for reply in replies) == counts["proposed_rules"] == 4
    logs = {number: log for number, (_, log) in zip(case.ROUNDS, build.defective_rounds(), strict=True)}
    assert counts["replies"] == {number: {"reused_object_types": log["reused"]["object_types"],
                                          "reused_fact_types": log["reused"]["fact_types"],
                                          "dropped": log["host_drops"]} for number, log in logs.items()}

    def unconstrained(model: Path) -> list[str]:
        index = ModelIndex.for_model(load_model(model))
        cited = {fact_type["id"] for _, _, fact_type in index.iter_constraints() if fact_type}
        cited |= {ref["fact_type"] for _, rule, fact_type in index.iter_constraints() if not fact_type
                  for ref in rule.get("role_refs", [])}
        return [fact_type["id"] for fact_type in index.iter_fact_types()
                if fact_type["id"] not in cited and fact_type.get("derivation", "asserted") == "asserted"]

    assert _unclosed_text_types(case.GROWN, needs) == gap["1-unclosed-text-types"]["items"]
    assert unconstrained(case.GROWN) == gap["3-unconstrained-fact-types"]["items"]
    assert set(gap["3-unconstrained-fact-types"]["discriminating_pair"]) <= set(unconstrained(case.GROWN))
    assert unconstrained(case.REPAIRED) == counts["gap_report_repaired"]["3-unconstrained-fact-types"]["items"]

    grown = ModelIndex.for_model(load_model(case.GROWN))
    fact_types = {fact_type["id"]: fact_type for fact_type in grown.iter_fact_types()}

    def binds_measure(binding: dict[str, Any]) -> bool:
        return any(role["object_type"] == "measure" for atom in binding["body"]
                   for role in fact_types[atom["fact_type"]]["roles"] if role["role_name"] in atom["bind"])

    with_measure = [need for need in needs.values() if "measure" in need.get("constants", {})]
    assert [need["id"] for need in with_measure if not binds_measure(need["as_grown"])] == gap[
        "5-figure-needs-without-measure"]["items"]
    amount_homes = {atom["fact_type"] for need in with_measure for atom in need["as_grown"]["body"]
                    if "$amount" in atom["bind"].values()}
    assert amount_homes == set(gap["7-figures-without-document-link"]["items"])
    assert set(gap["4-measures-named-in-fact-types"]["items"]) <= set(fact_types)

    outcomes = counts["c1_outcomes"]
    assert set(outcomes["needs"]) == set(needs) and outcomes["repaired"] == {"pass": len(needs)}
    assert outcomes["per_outcome"] == {name: list(outcomes["needs"].values()).count(name)
                                       for name in outcomes["per_outcome"]}
    assert sum(outcomes["per_outcome"].values()) == len(needs)

    def with_outcome(outcome: str) -> list[str]:
        return sorted(name for name, held in outcomes["needs"].items() if held == outcome)

    assert with_outcome("part-not-bound") == _unbound_parts(needs, "as_grown")
    assert with_outcome("join-not-connected") == [name for name, need in needs.items()
                                                  if _disconnected(need["as_grown"])]
    assert with_outcome("kind-mismatch") == _kind_mismatches(case.GROWN, needs, "as_grown")

    members = [member for family in counts["families"] for member in family["members"]]
    assert len(members) == len(set(members)) == 9 and set(members) <= set(fact_types)
    pairs = counts["contained_pairs"]
    assert len(pairs) == len({tuple(pair) for pair in pairs}) == counts["finder"]["contained_pairs"] == 8
    assert len([pair for pair in pairs if set(pair) <= set(members)]) == counts["finder"]["contained_pairs_in_families"] == 7
    # The ledger's list is every pair the rule admits: no fact type is inside another without being listed.
    players = {name: sorted(role["object_type"] for role in fact["roles"]) for name, fact in fact_types.items()}
    admitted = {(part, whole) for part in players for whole in players
                if len(players[part]) >= 2 and len(players[part]) < len(players[whole])
                and not Counter(players[part]) - Counter(players[whole])}
    assert admitted == {tuple(pair) for pair in pairs}
    for part, whole in pairs:
        players = [sorted(role["object_type"] for role in fact_types[name]["roles"]) for name in (part, whole)]
        assert len(players[0]) < len(players[1]) and all(player in players[1] for player in players[0])


def test_g02_t10_ledger_inputs() -> None:
    inputs = {row["id"]: row for row in _ledger()["inputs"]}
    assert set(inputs) == {
        "repaired-replies", "gap-reply", "rerun-reply", "nominations", "pinned-root", "split-populations",
        "publication-times", "unconstrained-twins", "first-checkpoint-decisions", "second-checkpoint-decisions",
        "repaired-run-decisions", "repaired-run-open-questions", "family-outcomes", "restructuring-decision",
        "tie-case", "incomplete-observations", "extraction-errors"}
    for row in inputs.values():
        assert row["content"] and row["expected"] and set(row["read_by"]) <= PHASES, row["id"]
        assert all((case.CASE / name).is_file() for name in row.get("files", [])), row["id"]

    gold, questions = _gold(), _questions()
    errors = inputs["extraction-errors"]
    extracted = case.with_planted_errors(gold, errors["content"])
    needs = case.load_yaml(case.CASE / "needs.v0.yaml")
    assert case.scores(gold, extracted, questions, needs) == errors["expected"]
    assert set(errors["definitions"]) == set(errors["expected"]) and len(errors["expected"]) == 6
    assert set(case.scores(gold, gold, questions, needs).values()) == {"1"}

    tie = inputs["tie-case"]
    tied = case.answers(case.with_planted_errors(gold, tie["content"]), questions)
    assert tied[tie["expected"]["question"]] == tie["expected"]["rows"] and len(tie["expected"]["rows"]) == 2

    grown = {item["id"]: item for item in case.load_yaml(case.GROWN)["fact_types"]}
    repaired = {item["id"]: item for item in case.load_yaml(case.REPAIRED)["fact_types"]}
    decision = inputs["restructuring-decision"]["content"]
    assert set(decision["added"]) <= set(repaired) and not set(decision["added"]) & set(grown)
    assert set(decision["removed"]) <= set(grown) and not set(decision["removed"]) & set(repaired)
    assert set(decision["rewired"]) <= set(grown) & set(repaired)
    transaction = {name for name, item in repaired.items()
                   if any(role["object_type"] == "acquisition" for role in item["roles"])}
    assert transaction == set(decision["added"]) | set(decision["rewired"])

    def proposed(rule: dict[str, str]) -> bool:
        held = case.load_yaml(case.GROWN)["constraints"] if rule["host"] == "model" else grown[rule["host"]].get(
            "constraints", [])
        return [item["status"] for item in held if item["type"] == rule["type"]
                and item.get("object_type") == rule.get("object_type")] == ["proposed"]

    first = inputs["first-checkpoint-decisions"]["content"]
    assert [row["decision"] for row in first] == ["confirm", "confirm", "keep", "reject"]
    assert all(proposed(row["rule"]) for row in [*first, *inputs["second-checkpoint-decisions"]["content"]])
    statuses = [row["status"] for row in inputs["repaired-run-open-questions"]["content"]]
    assert len(statuses) == 7 and set(statuses) == {"resolved by a change", "kept with a reason",
                                                    "sent back as an amendment"}
    families = {family["id"] for family in _ledger()["counts"]["families"]}
    assert {row["family"] for row in inputs["family-outcomes"]["content"]} == families
    incomplete = inputs["incomplete-observations"]
    assert [row["missing"] for row in incomplete["content"]] == ["measure", "period", "scope"]
    assert all(row["missing"] not in row for row in incomplete["content"])
    assert incomplete["expected"]["usable"] == len(gold["observations"])


def test_g02_t10_later_replies_parse_and_locate() -> None:
    repaired = _replies(case.GROWTH / "repaired")
    gap = case.load_json(case.GROWTH / "round-04-gap.reply.json")
    rerun = case.load_json(build.RERUN_REPLY)
    for reply in [*repaired, gap, rerun]:
        assert set(reply) == REPLY_KEYS
        text = case.canonical_text((case.SPEC / reply["document"]).read_bytes())
        entries = [entry for key in REPLY_KEYS - {"document"} for entry in reply[key]]
        entries += [row for entry in reply["fact_types"] for row in entry.get("rows", [])]
        assert entries
        for entry in entries:
            assert case.locate(text, entry["quote"], entry.get("quote_occurrence")) is not None, entry["quote"]
    assert [reply["document"] for reply in repaired] == ["01-measures-amended.md", *case.ROUND_DOCUMENTS[1:]]
    assert sum(len(reply["open_questions"]) for reply in repaired) == 7

    model = case.load_yaml(case.REPAIRED)
    declared = {item["id"] for item in model["object_types"]} | {item["id"] for item in model["fact_types"]}
    grown_by_replies = {entry["id"] for reply in repaired
                        for key in ("object_types", "fact_types", "derived_fact_types") for entry in reply[key]}
    assert grown_by_replies == declared
    rules = len(model["constraints"]) + sum(len(item.get("constraints", [])) for item in model["fact_types"])
    assert sum(len(reply["constraints"]) for reply in repaired) == rules
    held = {item["id"]: item for item in model["fact_types"]}
    for reply in repaired:
        for entry in [*reply["fact_types"], *reply["derived_fact_types"]]:
            assert held[entry["id"]]["roles"] == entry["roles"], entry["id"]
            assert held[entry["id"]].get("derivation_rule") == entry.get("derivation_rule"), entry["id"]
    def stated(rule: dict[str, Any]) -> str:
        return json.dumps({key: value for key, value in rule.items()
                           if key not in {"source", "status", "modality", "provenance"}}, sort_keys=True)

    proposed: dict[str, list[str]] = {}
    for reply in repaired:
        for entry in reply["constraints"]:
            proposed.setdefault(entry["host"], []).append(stated(entry["constraint"]))
    hosts = {"model": model["constraints"], **{name: item["constraints"] for name, item in held.items()
                                               if item.get("constraints")}}
    assert {host: sorted(rules) for host, rules in proposed.items()} == {
        host: sorted(stated(rule) for rule in rules) for host, rules in hosts.items()}
    fixed = {}
    for population in model["reference_populations"]:
        fixed.update(case.load_json(case.REPAIRED.parent / population["path"])["facts"])
    rows = {entry["id"]: [row["values"] for row in entry["rows"]] for reply in repaired
            for entry in reply["fact_types"] if entry.get("rows")}
    assert rows == fixed
    asked = [row["text"] for row in _ledger()["inputs"] if row["id"] == "repaired-run-open-questions"
             for row in row["content"]]
    assert [entry["note"] for reply in repaired for entry in reply["open_questions"]] == asked

    declarations = [entry for entry in gap["open_questions"] if entry["note"].startswith("SPECIFICATION GAP:")]
    assert len(declarations) == 1 and not gap["fact_types"] and not gap["constraints"]
    (widened,) = rerun["constraints"]
    assert rerun["document"] == "01-measures-amended.md" and not rerun["fact_types"] and not rerun["open_questions"]
    assert widened["constraint"]["allowed"] == [*case.load_yaml(case.GROWN)["constraints"][0]["allowed"],
                                                "profit_attributable_to_owners"]


def test_g03_t07_targets_are_classified() -> None:
    """Four findings have test targets, strict xfail until met, and eleven have ledger data (plan G0.3)."""
    kinds = {row["finding"]: row["target"]["kind"] for row in _ledger()["findings"]}
    assert {number for number, kind in kinds.items() if kind in {"xfail", "met"}} == XFAIL_FINDINGS
    assert {number for number, kind in kinds.items() if kind == "met"} == MET_FINDINGS
    assert sorted(number for number, kind in kinds.items() if kind == "datum") == [1, 2, 3, 4, 5, 6, 9, 11, 12, 13, 14]


def test_g03_t11_xfail_markers_are_strict() -> None:
    marked = {name: _xfail_marks(function) for name, function in _tests().items() if _xfail_marks(function)}
    assert sorted(marked) == []  # every target is met since OQ1a
    # One marked test group per finding whose target is still owed, and none for a finding that is met.
    owed = {row["finding"] for row in _ledger()["findings"] if row["target"]["kind"] == "xfail"}
    assert {int(name.split("_x")[1][:2]) for name in marked} == owed and not owed & MET_FINDINGS
    for marks in marked.values():
        assert len(marks) == 1 and marks[0].kwargs["strict"] is True and "owned by OQ" in marks[0].kwargs["reason"]


# --- G0.3 and G0.5: the reproductions ---

def test_g03_r01_bundle_holds_no_definition(tmp_path: Path) -> None:
    expected = _finding(1)
    (fact_type,) = [item for item in case.load_yaml(case.GROWN)["fact_types"] if item["id"] == "measure_has_definition"]
    definitions = [row["definition"] for row in fact_type["sample_population"]]
    assert len(definitions) == expected["definitions_in_model"]
    carried = _decoded(_bundle(tmp_path, case.GROWN)["files"])
    reached = [text for text in definitions for content in carried if text in content]
    assert any(reading_text(fact_type["reading"]) in content for content in carried)
    assert len(reached) == expected["definitions_in_bundle"]


def test_g03_g05_r02_missing_measure_leaves_the_profit_need_empty(tmp_path: Path) -> None:
    expected, need = _finding(2), _needs()["N05-profit-for-period"]
    grown = {item["id"] for item in case.load_yaml(case.GROWN)["fact_types"]}
    assert expected["measure_named_in"] in grown
    assert "profit_attributable_to_owners" not in case.load_yaml(case.GROWN)["constraints"][0]["allowed"]
    population = case.POPULATIONS / "profit-grown.pop.json"
    assert set(case.load_json(population)["facts"]) == {expected["measure_named_in"]}
    (wanted,) = case.load_yaml(case.EXPECTED / "answers.yaml")["answers"]["Q05-cobwell-2026-Q2"]
    row = {"firm": "Cobwell Instruments plc", "period": "2026-Q2", "amount": wanted["amount"]}
    assert case.load_json(population)["facts"][expected["measure_named_in"]] == [row]

    def exit_of(rows: list[dict[str, str]]) -> int:
        return _claim_exit(tmp_path / str(len(rows)), case.GROWN, population, "need_n05", need["as_grown"], rows,
                           "--allow-vacuous")

    assert exit_of([row]) == expected["wanted_claim_exit"]
    assert exit_of([]) == 0


def test_g03_r03_proposed_rules_only_warn(tmp_path: Path) -> None:
    expected = _finding(3)
    for name, key, rule in (("gross-bookings", "gross_bookings", "value"), ("no-measure", "no_measure", "mandatory")):
        population = case.POPULATIONS / f"{name}.pop.json"
        checked = case.gnd("check", case.GROWN, population, "--format", "json", "--allow-vacuous")
        counts = _report(checked)["counts"]
        warned = [verdict for verdict in _report(checked)["verdicts"] if verdict["verdict"] == "warning"]
        assert [(verdict["constraint_type"], verdict["status"]) for verdict in warned] == [(rule, "proposed")]
        assert ("observation_has_measure" in warned[0]["constraint_ref"]) == (rule == "mandatory")
        assert {"exit": checked.returncode, "warnings": counts["warning"], "fails": counts["fail"]} == expected[key]
        assert case.gnd("check", case.GROWN, population).returncode == expected["exit_without_allow_vacuous"]
    (listed,) = case.load_yaml(case.GROWN)["constraints"]
    assert (listed["status"], listed["modality"]) == ("proposed", "deontic")
    projection = json.dumps(_bundle(tmp_path, case.GROWN)["projection"])
    assert sum(value in projection for value in listed["allowed"]) == expected["listed_values_in_projection"]
    held = case.load_json(case.POPULATIONS / "gross-bookings.pop.json")["facts"]["observation_has_measure"]
    assert held == [{"observation": "B-9", "measure": "gross_bookings"}]


def _wanted_and_returned(tmp_path: Path, population: str, need: str, wanted: list[dict[str, str]],
                         returned: list[dict[str, str]], expected: dict[str, Any]) -> None:
    """The as-grown binding of NEED returns RETURNED over POPULATION where WANTED is wanted."""
    binding = _needs()[need]["as_grown"]
    assert (len(returned), len(wanted)) == (expected["rows_returned"], expected["rows_wanted"])
    for rows, key in ((wanted, "wanted_claim_exit"), (returned, "returned_claim_exit")):
        code = _claim_exit(tmp_path / key, case.GROWN, case.POPULATIONS / population, "need", binding, rows,
                           "--allow-vacuous")
        assert code == expected[key], (key, code)


def test_g03_g05_r04_total_binding_matches_breakdowns(tmp_path: Path) -> None:
    firm = {"firm": "Alderbrook Pantry plc", "period": "2026-Q3"}
    wanted = [{**firm, "amount": "410.0"}]
    returned = [{**firm, "amount": amount} for amount in ("410.0", "300.0", "110.0", "250.0", "160.0")]
    facts = case.load_json(case.POPULATIONS / "figures-grown.pop.json")["facts"]
    assert len(facts["observation_for_division"]) == len(facts["observation_for_region"]) == 2
    broken_down = {row["observation"] for name in ("observation_for_division", "observation_for_region")
                   for row in facts[name]}
    assert len(broken_down) == 4
    amounts = {row["observation"]: row["amount"] for row in facts["observation_has_amount"]}
    assert sorted(amounts[name] for name in broken_down) == sorted(row["amount"] for row in returned[1:])
    assert [amount for name, amount in amounts.items() if name not in broken_down] == [wanted[0]["amount"]]
    _wanted_and_returned(tmp_path, "figures-grown.pop.json", "N01-total-revenue", wanted, returned, _finding(4))


def test_g03_g05_r05_two_acquisitions_cross_join(tmp_path: Path) -> None:
    expected = _finding(5)
    parties = {"firm": "Alderbrook Pantry plc", "business": "Juniper Lane Bakeries Ltd"}
    dates, amounts = ("2026-02-14", "2026-08-03"), ("12.0", "20.5")
    wanted = [{**parties, "completed": date, "consideration": amount}
              for date, amount in zip(dates, amounts, strict=True)]
    returned = [{**parties, "completed": date, "consideration": amount} for date in dates for amount in amounts]
    _wanted_and_returned(tmp_path, "acquisitions-grown.pop.json", "N07-acquisition", wanted, returned, expected)
    players = {role["object_type"] for item in case.load_yaml(case.GROWN)["fact_types"] for role in item["roles"]}
    assert len(players & {"document"}) == expected["document_roles"]


def test_g03_g05_r06_same_named_divisions_merge(tmp_path: Path) -> None:
    expected = _finding(6)
    owners = case.load_json(case.POPULATIONS / "retail-grown.pop.json")["facts"]["division_of_firm"]
    assert {row["division"] for row in owners} == {"Retail"} and len(owners) == expected["firms_of_retail"]
    rows = {"Alderbrook Pantry plc": "300.0", "Birchmoor Haulage plc": "41200"}
    shared = {"division": "Retail", "period": "2026-Q3"}
    wanted = [{**shared, "firm": firm, "amount": amount} for firm, amount in rows.items()]
    returned = [{**shared, "firm": firm, "amount": amount} for firm in rows for amount in rows.values()]
    _wanted_and_returned(tmp_path, "retail-grown.pop.json", "N10-division-by-name", wanted, returned, expected)
    proposed = [entry["host"] for reply in _replies() for entry in reply["constraints"]]
    assert "division_of_firm" not in proposed


def test_g03_r07_finder_groups_only_identical_parts() -> None:
    """What the finder gave before OQ1a, read from the recorded output (the reproduction is retired)."""
    expected = _finding(7)
    families = {family["id"]: set(family["members"]) for family in _ledger()["counts"]["families"]}
    groups = [set(group["members"]) for group in case.load_json(case.FINDER_BASELINE)["groups"]]
    whole = sorted(name for name, members in families.items() if members in groups)
    assert whole == sorted(expected["families_grouped_whole"])
    (partial,) = [group for group in groups if group < families["relationship"]]
    assert sorted(partial) == expected["relationship_members_grouped"]
    assert not [group for group in groups if group & families["relationship"] and group != partial]


def test_g03_r08_finder_baseline_and_noise() -> None:
    """The recorded output of the finder before OQ1a, and its classification (the reproduction is retired)."""
    expected = _finding(8)
    document = case.load_json(case.FINDER_BASELINE)
    assert _finder(case.GROWN).stdout != case.FINDER_BASELINE.read_bytes()
    assert document["complete"] is True
    groups = document["groups"]
    classified = case.load_yaml(case.EXPECTED / "finder-classification.yaml")["groups"]
    assert [row["group_id"] for row in classified] == [group["group_id"] for group in groups]
    for row, group in zip(classified, groups, strict=True):
        assert (row["members"], row["signal"], row["kind"]) == (group["members"], group["signal"], group["kind"])
        assert row["class"] in {"real", "noise"} and row["reason"]
    noise = [row for row in classified if row["class"] == "noise"]
    assert (len(groups), len(noise)) == (expected["groups"], expected["noise_groups"])
    assert {row["noise_kind"] for row in noise} == {"reading-pattern", "entity-and-own-name", "near-name"}
    by_signal = {(group["signal"], group["kind"]): group["members"] for group in groups if group["kind"] == "object"}
    assert by_signal[("reading-substitution", "object")] == expected["reading_substitution_members"]
    assert by_signal[("near-name", "object")] == expected["near_name_members"]
    pairs = _ledger()["counts"]["contained_pairs"]
    together = [pair for pair in pairs if any(set(pair) <= set(group["members"]) for group in groups)]
    assert len(together) == expected["contained_pairs_grouped"]
    assert [row["class"] for row in classified] == [
        "real" if _real_group(set(group["members"]), _ledger()["counts"]) else "noise" for group in groups]
    counts = _ledger()["counts"]["finder"]
    assert (counts["groups_today"], counts["noise_groups_today"]) == (len(groups), len(noise))
    assert counts["noise_groups_post_fix"] <= 3


def test_g03_r09_id_and_citation_check_passes_planted_errors(tmp_path: Path) -> None:
    expected, needs = _finding(9), _needs()
    assert len(needs) == expected["needs"]
    grown = {item["id"] for item in case.load_yaml(case.GROWN)["fact_types"]}
    asked = {question["id"] for question in _questions()["questions"]}
    unknown = [name for need in needs.values() for name in need["as_grown"]["fact_types"] if name not in grown]
    assert len(unknown) == expected["unknown_fact_types"]
    assert len([need for need in needs.values() if need["question"] not in asked]) == expected["uncited_needs"]
    for need in needs.values():
        assert need["as_grown"]["fact_types"] == list(dict.fromkeys(
            atom["fact_type"] for atom in need["as_grown"]["body"]))
    bound = case.write_bound_model(case.GROWN, tmp_path, {
        "need_" + str(number): need["as_grown"] for number, need in enumerate(needs.values())})
    assert case.gnd("validate", bound).returncode == expected["validate_exit"]
    assert set(expected["planted_errors"]) <= set(needs)

    assert _unbound_parts(needs, "as_grown") == ["N04-division-region-revenue", "N08-share-or-amount"]
    assert [name for name, need in needs.items() if _disconnected(need["as_grown"])] == ["N03-region-revenue"]
    assert _kind_mismatches(case.GROWN, needs, "as_grown") == ["N07c-seller"]
    completed, announced = (needs[name]["as_grown"] for name in ("N07a-completion-date", "N07b-announcement-date"))
    assert [(atom["fact_type"], sorted(atom["bind"])) for atom in completed["body"]] == [
        (atom["fact_type"], sorted(atom["bind"])) for atom in announced["body"]]
    planted = {*_unbound_parts(needs, "as_grown"), "N03-region-revenue", "N07c-seller", "N07a-completion-date",
               "N07b-announcement-date"}
    assert planted == set(expected["planted_errors"])


def test_g03_r10_latest_quarter_is_stored_and_extracted(tmp_path: Path) -> None:
    """The half of finding 10 that is still open: the computed term is a stored fact and is extracted."""
    expected, need = _finding(10), _needs()["N09-latest-quarter"]
    (stored,) = [item for item in case.load_yaml(case.GROWN)["fact_types"] if item["id"] == expected["in_covers"]]
    assert stored.get("derivation", "asserted") == "asserted"
    assert need["as_grown"]["fact_types"] == [expected["in_covers"]]
    assert expected["in_covers"] in _bundle(tmp_path, case.GROWN)["covers"]
    ends = case.load_json(case.POPULATIONS / "periods-grown.pop.json")["facts"]["observation_for_period_ending"]
    assert {row["period_end"] for row in ends} == {"2026-03-31", "2026-06-30", "2026-09-30"}


def test_g03_r11_kind_report_is_insufficient_for_every_new_kind(tmp_path: Path) -> None:
    expected = _finding(11)
    workspace = (tmp_path / "rounds").resolve()
    case.replay_rounds(workspace, extra=("--kind-report",))
    for number in case.ROUNDS:
        report = case.load_json(workspace / f"preview-{number:02d}.json")["kind_report"]
        assert report["complete"] is True
        assert [entity["id"] for entity in report["entities"]] == expected["new_kinds"][number]
        assert {entity["evidence_grade"] for entity in report["entities"]} <= {expected["grade"]}
    fact_types = case.load_yaml(case.GROWN)["fact_types"]
    several = [item["id"] for item in fact_types
               if len({span["document_sha256"] for span in item["provenance"]["spans"]}) >= 2]
    assert (len(fact_types), len(several)) == (expected["fact_types"], expected["fact_types_with_two_documents"])


def test_g03_r12_open_questions_are_only_in_the_replies() -> None:
    expected = _finding(12)
    notes = [entry["note"] for reply in _replies() for entry in reply["open_questions"]]
    assert len(notes) == len(set(notes)) == expected["open_questions"]
    listed = [row["text"] for row in _ledger()["inputs"] if row["id"] == "repaired-run-open-questions"
              for row in row["content"]]
    assert notes == listed
    carried = [case.GROWN, *(case.proposal_path(number) for number in case.ROUNDS)]
    texts = [text for path in carried for text in case.fixture_strings(path)]
    assert sum(note in text for note in notes for text in texts) == expected["open_questions_in_model_or_proposals"]


def test_g03_r13_widening_preview_today(tmp_path: Path) -> None:
    """What ``gnd evolve preview`` does with the widened list.

    OQ0 measured a refusal of the rerun, which the ledger keeps as its record.
    OQ2b admitted a rule's spans following a declared document, so the rerun
    now previews with exit 0 (the gate is in ``test_oq2b_gap_report.py``).
    The widening that keeps the first document's spans is admitted as before.
    """
    expected = _finding(13)

    def preview(workspace: Path, proposal: str) -> tuple[Any, list[str], Path]:
        model = case.replay_rounds(workspace, (1, 2, 3))
        (workspace / "rerun.proposal.json").write_text(proposal, encoding="utf-8")
        common = ["--workspace", model.parent, "--records", model.parent / "records", "--policy", "additive"]
        arguments = [model, model.parent / "rerun.proposal.json", *common]
        return case.gnd("evolve", "preview", *arguments, "--out", model.parent / "rerun.json",
                        cwd=model.parent), arguments, model

    built = build.rerun_proposal()
    refused, _, model = preview(tmp_path / "rerun", build.proposal_text(built))
    before = case.sha256_file(model)
    assert expected["rerun"] == {"exit": 3, "policy_issue": "constraint.populated.modify",
                                 "detail_ends": "provenance.spans neither", "operation": "widen-model-0"}  # as recorded
    assert refused.returncode == 0 and case.load_json(model.parent / "rerun.json")["policy_issues"] == []
    assert case.sha256_file(model) == before  # a preview changes nothing

    (widen,) = [operation for operation in built.operations if operation.kind is build.EvolutionOperationKind.MODIFY]
    kept = build.EvolutionOperation(operation_id=widen.operation_id, kind=widen.kind, locator=widen.locator,
                                    before=widen.before, after={**widen.before, "allowed": widen.after["allowed"]})
    held = build.YAML(typ="safe").load(build.defective_rounds()[2][0].candidate_model.text)
    candidate = build.output.candidate_text(build.output.candidate_document(held, (kept,)))
    allowed_only = build.EvolutionProposal(
        schema_version=3, proposal_id="round-04-allowed-only", expected_model_sha256=built.expected_model_sha256,
        candidate_model=build.CommittedText.from_text(candidate, media_type="application/yaml"),
        operations=(kept,), rationale=built.rationale, audit=built.audit)
    admitted, arguments, model = preview(tmp_path / "allowed-only", build.proposal_text(allowed_only))
    applied = case.gnd("evolve", "apply", *arguments, "--preview", model.parent / "rerun.json", cwd=model.parent)
    assert {"preview_exit": admitted.returncode, "apply_exit": applied.returncode} == expected["allowed_only"]
    assert len(case.load_yaml(model)["constraints"][0]["allowed"]) == 4


def test_g03_r14_no_command_reads_a_reply(tmp_path: Path) -> None:
    """OQ0 recorded that no command read a reply. OQ1d added ``gnd evolve from-reply``; the rest holds."""
    expected = _finding(14)
    assert expected["from_reply_exit"] == 64  # as recorded: the subcommand did not exist
    assert case.gnd("evolve", "from-reply", "--help").returncode == 0
    workspace = tmp_path.resolve()
    model = workspace / "model.orm.yaml"
    shutil.copyfile(case.SEED, model)
    shutil.copyfile(case.reply_path(1), workspace / "reply.json")
    refused = case.gnd("evolve", "preview", model, workspace / "reply.json", "--workspace", workspace, "--records",
                       workspace / "records", "--policy", "additive", "--out", workspace / "preview.json",
                       cwd=workspace)
    assert refused.returncode == expected["reply_as_proposal_exit"]
    drops = [log["host_drops"] for _, log in build.defective_rounds()]
    assert [len(dropped) for dropped in drops] == [0, 1, 0, 1]


def test_g03_r15_fixed_tables_stay_in_covers(tmp_path: Path) -> None:
    expected = _finding(15)
    tables = expected["tables"]
    grown = _bundle(tmp_path / "grown", case.GROWN)
    assert len([name for name in tables if name in grown["covers"]]) == expected["grown_in_covers"]
    declared = {name for population in case.load_yaml(case.REPAIRED)["reference_populations"]
                for name in population["fact_types"]}
    assert set(tables) <= declared
    repaired = _bundle(tmp_path / "repaired", case.REPAIRED)
    assert len([name for name in tables if name in repaired["projection"]]) == expected["repaired_in_projection"]
    # Since OQ1b the repaired model's tables leave covers and are marked fixed: test_g03_x15 pins that.
    # The grown model declares no reference population, so its tables stay facts to find.
    blocks = _blocks(grown["files"]["model.verbalization.txt"], case.GROWN, tables)
    assert sorted(blocks) == sorted(tables)
    assert len([name for name, text in blocks.items() if _marked_fixed(text)]) == 0


def test_g03_r16_nominations_are_refused(tmp_path: Path) -> None:
    expected = _finding(8)
    nominations = case.load_json(case.NOMINATIONS)
    assert nominations["model_sha256"] == case.sha256_file(case.GROWN)
    (group,) = nominations["groups"]
    families = {family["id"]: family["members"] for family in _ledger()["counts"]["families"]}
    assert sorted(group["members"]) == sorted(families["relationship"] + families["dates"])
    text = case.canonical_text((case.SPEC / "03-transactions.md").read_bytes())
    digest = case.sha256_file(case.SPEC / "03-transactions.md")
    cited = [*group["evidence"], *nominations["missing_entities"][0]["evidence"]]
    assert {entry["member"] for entry in group["evidence"]} == set(group["members"])
    for entry in cited:
        assert entry["span"]["document_sha256"] == digest and 0 <= entry["span"]["start"] < entry["span"]["end"] <= len(text)
    # Before OQ1a the file was refused twice over; the ledger keeps both messages as the record.
    assert expected["nominations"]["exit"] == expected["nominations_groups_only"]["exit"] == 3
    # A file of an unknown version is still refused with the first of them.
    stale = tmp_path / "version-2.json"
    stale.write_text(json.dumps({**nominations, "version": 2}), encoding="utf-8")
    refused = _finder(case.GROWN, "--nominations", stale, *case.spec_document_args())
    assert (refused.returncode, refused.stderr.decode().strip()) == (
        expected["nominations"]["exit"], expected["nominations"]["message"])


def _pinned_only(groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The groups none of whose members the root model itself declares."""
    root = case.load_yaml(case.PINNED_ROOT)
    owned = {item["id"] for key in ("object_types", "fact_types") for item in root.get(key, [])}
    return [group for group in groups if not set(group["members"]) & owned]


def test_g03_r17_pinned_only_group_is_emitted() -> None:
    """The fixture that gave one group of pinned elements before OQ1a (the reproduction is retired)."""
    assert _finding(8)["pinned_only_groups"] == 1
    reviewed = case.load_yaml(case.PINNED_ROOT.parent / "reviewed.orm.yaml")
    readings = [fact["reading"] for fact in reviewed["fact_types"]]
    assert len(readings) - len(set(readings)) == 1
    root = case.load_yaml(case.PINNED_ROOT)
    assert not root.get("fact_types") and not root.get("object_types")
    (include,) = root["includes"]
    assert include["sha256"] == case.sha256_file(case.PINNED_ROOT.parent / include["path"])


# --- G0.5 (contrast): the repaired bindings return exactly the wanted rows ---

def test_g05_t08_repaired_bindings_return_wanted_rows(tmp_path: Path) -> None:
    gold, needs = _gold(), _needs()

    def figure(row: dict[str, Any], *names: str) -> dict[str, str]:
        return {name: row[name] for name in names}

    acquisitions = gold["acquisitions"]
    population = case.POPULATIONS / "repaired.pop.json"
    facts = case.load_json(population)["facts"]
    owners = {row["division"]: row["firm"] for row in facts["division_of_firm"]}
    divisions = {(owners[row["division"]], row["name"]): row["division"] for row in facts["division_has_name"]}
    assert len(divisions) == len(owners) == len(gold["divisions"])

    def acquisition(row: dict[str, Any], *names: str) -> dict[str, str]:
        return {"acquisition": row["id"], **figure(row, *names)}

    wanted = {
        "N01-total-revenue": [figure(row, "firm", "period", "amount")
                              for row in case.figures(gold, measure="revenue", scope="company")],
        "N07-acquisition": [{"firm": row["acquirer"], **acquisition(row, "business", "completed", "consideration")}
                            for row in acquisitions],
        "N07a-completion-date": [acquisition(row, "business", "completed") for row in acquisitions],
        "N07b-announcement-date": [acquisition(row, "business", "announced") for row in acquisitions],
        "N07c-seller": [acquisition(row, "business", "seller") for row in acquisitions],
        "N08-share-or-amount": [
            {"firm": row["acquirer"], "business": row["business"], "completed": row["completed"],
             "basis": "amount" if row["share_percent"] is None else "share",
             "quantity": row["consideration"] if row["share_percent"] is None else row["share_percent"]}
            for row in acquisitions],
        "N10-division-by-name": [
            {"division": divisions[row["firm"], row["division"]], "division_name": row["division"],
             **figure(row, "period", "firm", "amount")}
            for row in case.figures(gold, measure="revenue", scope="division")],
    }
    assert {name: len(rows) for name, rows in wanted.items()} == {
        "N01-total-revenue": 8, "N07-acquisition": 3, "N07a-completion-date": 3, "N07b-announcement-date": 3,
        "N07c-seller": 3, "N08-share-or-amount": 3, "N10-division-by-name": 6}
    assert len({row["acquisition"] for row in wanted["N07-acquisition"]}) == 3
    assert len({row["business"] for row in wanted["N07-acquisition"]}) == 2
    assert len({row["division"] for row in wanted["N10-division-by-name"]}) > len(
        {row["division_name"] for row in wanted["N10-division-by-name"]})
    assert len(wanted["N08-share-or-amount"]) == _ledger()["counts"]["c1_outcomes"]["n08_repaired_rows"]
    assert [row["basis"] for row in wanted["N08-share-or-amount"]] == ["share", "share", "amount"]
    assert len(needs["N08-share-or-amount"]["repaired"]["clauses"]) == 2
    assert "negate" in needs["N08-share-or-amount"]["repaired"]["clauses"][1]

    names = {need: "need_" + need.partition("-")[0].lower() for need in wanted}
    model = case.write_bound_model(case.REPAIRED, tmp_path, {names[need]: needs[need]["repaired"] for need in wanted})
    assert case.gnd("validate", model).returncode == 0
    exact = case.write_claim(population, tmp_path, {names[need]: rows for need, rows in wanted.items()})
    checked = case.gnd("check", model, exact, "--format", "json")
    assert checked.returncode == 0, _report(checked)["counts"]
    for need in wanted:
        short = {names[other]: rows[1:] if other == need else rows for other, rows in wanted.items()}
        claim = case.write_claim(population, tmp_path, short, f"short-{names[need]}.pop.json")
        assert case.gnd("check", model, claim).returncode == 1, need

    first, second = (row for row in facts["acquisition_announced_on"]
                     if row["acquisition"] in {item["id"] for item in acquisitions[:2]})
    assert acquisitions[0]["business"] == acquisitions[1]["business"]
    swapped = [{**row, "date": second["date"] if row is first else first["date"] if row is second else row["date"]}
               for row in facts["acquisition_announced_on"]]
    moved = tmp_path / "swapped.pop.json"
    document = case.load_json(exact)
    document["facts"]["acquisition_announced_on"] = swapped
    moved.write_text(json.dumps(document), encoding="utf-8")
    assert case.gnd("check", model, moved).returncode == 1


def test_g05_t08_every_repaired_binding_validates(tmp_path: Path) -> None:
    needs = _needs()
    repaired = {item["id"] for item in case.load_yaml(case.REPAIRED)["fact_types"]}
    assert all(set(need["repaired"]["fact_types"]) <= repaired for need in needs.values())
    bound = case.write_bound_model(case.REPAIRED, tmp_path, {
        "need_" + str(number): need["repaired"] for number, need in enumerate(needs.values())})
    assert case.gnd("validate", bound).returncode == 0
    assert case.gnd("check", case.REPAIRED, case.POPULATIONS / "repaired.pop.json").returncode == 0
    assert _unbound_parts(needs, "repaired") == [] == _kind_mismatches(case.REPAIRED, needs, "repaired")
    assert not [name for name, need in needs.items() if _disconnected(need["repaired"])]


# --- G0.7: lint ---

def test_g07_t09_phase_sources_are_lint_clean(tmp_path: Path) -> None:
    """The lint half of G0.7 over this phase's sources; the guard list runs as its own command."""
    checked = subprocess.run([sys.executable, "-m", "ruff", "check", *map(str, OQ_SOURCES)], cwd=tmp_path,
                             capture_output=True, text=True, check=False)
    assert checked.returncode == 0, checked.stdout


# --- G0.3: the targets that were strict xfail until their unit met them ---

def test_g03_x07_each_family_is_one_group() -> None:
    """Each family is reported as exactly one group of its own members."""
    groups = [set(group["members"]) for group in _groups(case.GROWN)]
    for family in _ledger()["counts"]["families"]:
        assert groups.count(set(family["members"])) == 1, family["id"]


def test_g03_x08a_noise_is_bounded_and_pairs_are_grouped() -> None:
    """Every contained pair sits in a group within one family or one whole and its parts; any other group is noise."""
    counts = _ledger()["counts"]
    groups = [set(group["members"]) for group in _groups(case.GROWN)]
    pairs = [set(pair) for pair in counts["contained_pairs"]]
    assert all(any(pair <= group for group in groups if _real_group(group, counts)) for pair in pairs)
    noise = [group for group in groups if not _real_group(group, counts)]
    assert len(noise) == counts["finder"]["noise_groups_post_fix"]
    assert not [group for group in groups if group == {"observation", "observation_id"}]


def test_g03_x08b_nominations_are_accepted() -> None:
    """The nominated group and the missing entity both appear in the output."""
    nominations = case.load_json(case.NOMINATIONS)
    accepted = _finder(case.GROWN, "--nominations", case.NOMINATIONS, *case.spec_document_args())
    assert accepted.returncode == 0, _text(accepted)
    document = json.loads(accepted.stdout)
    (nominated,) = nominations["groups"]
    (found,) = [group for group in document["groups"] if set(group["members"]) == set(nominated["members"])]
    assert found["relation"] == nominated["relation"]
    assert [(entity["id"], entity["roles"]) for entity in document["missing_entities"]] == [
        (entity["id"], entity["roles"]) for entity in nominations["missing_entities"]]


def test_g03_x08c_no_group_of_pinned_elements_only() -> None:
    assert _pinned_only(_groups(case.PINNED_ROOT)) == []


def test_g03_x10_date_max_evaluates(tmp_path: Path) -> None:
    gold, need = _gold(), _needs()["N09-latest-quarter"]
    answers = case.load_yaml(case.EXPECTED / "answers.yaml")["answers"]
    asked = {instance["id"]: instance["parameters"]["firm"] for question in _questions()["questions"]
             if question["id"] == "Q09" for instance in question["instances"]}
    assert len(asked) == 3
    rows = [{"firm": firm, "period_end": gold["period_ends"][answers[instance][0]["quarter"]]}
            for instance, firm in asked.items()]
    assert len({row["period_end"] for row in rows}) == 2
    held = case.load_json(case.POPULATIONS / "periods-grown.pop.json")
    for order in ("as-held", "reversed"):
        document = {**held, "facts": {name: rows_[::-1] if order == "reversed" else rows_
                                      for name, rows_ in held["facts"].items()}}
        population = tmp_path / f"{order}.pop.json"
        population.write_text(json.dumps(document), encoding="utf-8")
        code = _claim_exit(tmp_path / order, case.GROWN, population, "need_latest",
                           need["as_grown"]["computed_attempt"], rows, "--allow-vacuous")
        assert code == 0, order


def test_g03_x15_fixed_tables_leave_covers(tmp_path: Path) -> None:
    tables = _finding(15)["tables"]
    bundle = _bundle(tmp_path, case.REPAIRED)
    assert not [name for name in tables if name in bundle["covers"]]
    blocks = _blocks(bundle["files"]["model.verbalization.txt"], case.REPAIRED, tables)
    assert all(_marked_fixed(text) for text in blocks.values()) and len(blocks) == len(tables)
