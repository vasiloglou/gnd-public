"""Unit U3 (phase OQ1b): the catalogue of a closed list, its check and what a bundle carries.

The gates read the repaired model of the regression case. The other tests use
a made-up model of a tea shop and two models the repository ships for other
purposes, so no rule of the catalogue is fitted to the case.
"""

from __future__ import annotations

import copy
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support.cli_runner import completed_text
from support.oq_regression import (
    planning_guard,  # noqa: F401  (autouse: the planning folder is closed)
)

from gnd import catalogue
from gnd.extraction_scope import REFERENCE_OWNED_INAPPLICABLE_REASON
from gnd.vocabulary import FIXED_FACTS_LINE

REPO = Path(__file__).resolve().parents[1]
REFERENCES = REPO / "src/gnd/skills/gnd-orm-core/references"
HOME = REFERENCES / "catalogue-format.md"
OTHER_MODELS = [REPO / "tests/fixtures/reference-corpus/dispatch/model.orm.yaml",
                REPO / "tests/fixtures/v71/phase3/dispatch/model.orm.yaml"]
QUOTE = {"user_quote": "Stated by the shopkeeper."}


def _run(*arguments: Any):
    """The command run in process, with its streams as text."""
    return completed_text(case.gnd(*arguments))


def _roles(first: tuple[str, str], second: tuple[str, str]) -> list[dict[str, str]]:
    return [{"object_type": first[0], "role_name": first[1]}, {"object_type": second[0], "role_name": second[1]}]


def _tea(*, swap: bool = False) -> tuple[dict[str, Any], dict[str, list[dict[str, str]]]]:
    """A made-up tea shop: a closed list of grades with a full catalogue, as a model and its reference rows."""
    def fact(name: str, field: str) -> dict[str, Any]:
        roles = _roles(("grade", "grade"), ("note", field))
        return {"id": f"grade_has_{name}", "reading": "{Note} is of {Grade}" if swap else "{Grade} has {Note}",
                "roles": roles[::-1] if swap else roles}

    model = {
        "version": 5, "model_id": "urn:example:tea", "source": {"kind": "text-conversation", "mode": "one-shot"},
        "object_types": [
            {"id": "grade", "kind": "value", "primitive": "String"},
            {"id": "note", "kind": "value", "primitive": "String"},
            {"id": "tin", "kind": "entity", "reference": {"mode": "popular", "value_type": "tin_label"}},
            {"id": "tin_label", "kind": "value", "primitive": "String"},
        ],
        "fact_types": [
            fact("definition", "definition"), fact("alias", "alias"), fact("exclusion", "exclusion"),
            fact("example", "example"),
            {"id": "tin_has_grade", "reading": "{Tin} has {Grade}", "roles": _roles(("tin", "tin"), ("grade", "grade"))},
        ],
        "constraints": [{"type": "value", "object_type": "grade", "allowed": ["whole leaf", "broken", "dust"],
                         "modality": "alethic", "source": "explicit", "provenance": QUOTE, "status": "confirmed"}],
    }
    rows = {
        "grade_has_definition": [{"grade": "whole leaf", "definition": "leaves that are not cut"},
                                 {"grade": "broken", "definition": "leaves cut once; \"second\" on a chest"},
                                 {"grade": "dust", "definition": "what the sieve lets through"}],
        "grade_has_alias": [{"grade": "broken", "alias": "BOP"}, {"grade": "broken", "alias": "broken orange pekoe"}],
        "grade_has_exclusion": [{"grade": "dust", "exclusion": "fannings"}],
        "grade_has_example": [{"grade": "whole leaf", "example": "a rolled leaf\nthat opens in the pot"}],
    }
    return model, rows


def _write(folder: Path, model: dict[str, Any], rows: dict[str, list[dict[str, str]]], *,
           owned: list[str] | None = None, digest: str | None = None) -> Path:
    """MODEL beside a reference population that holds ROWS and owns OWNED (default: every fact type with rows)."""
    folder.mkdir(parents=True, exist_ok=True)
    model = copy.deepcopy(model)
    owned = sorted(rows) if owned is None else owned
    if owned:
        data = json.dumps({"population": {"model": "model.orm.json", "model_id": model["model_id"], "source": "fixture",
                                          "covers": owned}, "facts": rows}).encode()
        (folder / "catalogue.pop.json").write_bytes(data)
        model["reference_populations"] = [{"id": "catalogue", "path": "catalogue.pop.json",
                                           "sha256": digest or hashlib.sha256(data).hexdigest(), "fact_types": owned}]
    path = folder / "model.orm.json"
    path.write_text(json.dumps(model), encoding="utf-8")
    return path


def _check(path: Path) -> tuple[int, dict[str, Any]]:
    result = _run("catalogue", "check", path)
    assert "Traceback" not in result.stderr, result.stderr
    return result.returncode, json.loads(result.stdout) if result.stdout else {}


def _bundle(workspace: Path, model: Path, *flags: str) -> dict[str, Any]:
    out = workspace / "bundle"
    made = _run("extract", model, *flags, "--out", out)
    assert made.returncode == 0, made.stderr
    files = {path.name: path.read_text(encoding="utf-8") for path in sorted(out.iterdir())}
    artifacts = json.loads(next(text for name, text in files.items() if name.endswith(".artifacts.json")))
    projection = json.loads(next(text for name, text in files.items() if name.endswith(".projection.schema.json")))
    return {"files": files, "covers": artifacts["header_template"]["covers"],
            "projection": projection["properties"]["facts"]["properties"],
            "verbalization": next(text for name, text in files.items() if name.endswith(".verbalization.txt"))}


def _catalogue_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("String catalogue for ")]


def _parsed(line: str) -> dict[str, Any]:
    """One catalogue line as data, read with a JSON decoder at each quoted place."""
    decoder = json.JSONDecoder()
    rest = line.removeprefix("String catalogue for ")
    object_type, end = decoder.raw_decode(rest)
    rest = rest[end:].removeprefix(" value ")
    value, end = decoder.raw_decode(rest)
    label, _, rest = rest[end:].partition("): ")
    status, modality = label.removeprefix(" (status ").split(", modality ")
    fields: dict[str, Any] = {}
    while rest:
        name, _, rest = rest.partition(" ")
        fields[name], end = decoder.raw_decode(rest)
        rest = rest[end:].removeprefix("; ")
    return {"object_type": object_type, "value": value, "status": status, "modality": modality, "fields": fields}


# --- C1: how a catalogue is known ---

@pytest.mark.parametrize("swap", [False, True])
def test_c1_a_catalogue_is_known_by_role_name_in_either_role_order(tmp_path: Path, swap: bool) -> None:
    code, report = _check(_write(tmp_path, *_tea(swap=swap)))
    (entry,) = report["lists"]
    assert (code, entry["outcome"], entry["object_type"]) == (0, "pass", "grade")
    assert entry["sources"] == {"alias": ["grade_has_alias"], "definition": ["grade_has_definition"],
                                   "example": ["grade_has_example"], "exclusion": ["grade_has_exclusion"]}
    assert entry["values"] == [{"value": "broken", "definition": 1, "aliases": 2, "exclusions": 0, "examples": 0},
                               {"value": "dust", "definition": 1, "aliases": 0, "exclusions": 1, "examples": 0},
                               {"value": "whole leaf", "definition": 1, "aliases": 0, "exclusions": 0, "examples": 1}]


def test_c1_a_fact_type_no_reference_population_owns_is_no_catalogue(tmp_path: Path) -> None:
    model, rows = _tea()
    code, report = _check(_write(tmp_path, model, {key: value for key, value in rows.items() if "definition" not in key}))
    (entry,) = report["lists"]
    assert (code, entry["outcome"], entry["values"]) == (0, "no-catalogue", [])
    assert "definition" not in entry["sources"]


def test_c1_two_lists_on_one_type_share_its_catalogue_and_other_shapes_are_not_one(tmp_path: Path) -> None:
    model, rows = _tea()
    model["constraints"].append({"type": "value", "object_type": "grade", "allowed": ["whole leaf", "dust"], "id": "sold",
                                 "modality": "deontic", "source": "explicit", "provenance": QUOTE, "status": "confirmed"})
    # A third role, a second field role and a non-String field are none of them a catalogue fact type.
    model["object_types"].append({"id": "weight", "kind": "value", "primitive": "Integer"})
    model["fact_types"] += [
        {"id": "grade_note_pair", "reading": "{Grade} has {Note} and {Note}",
         "roles": [*_roles(("grade", "grade"), ("note", "definition")), {"object_type": "note", "role_name": "alias"}]},
        {"id": "note_pair", "reading": "{Note} is {Note}", "roles": _roles(("note", "definition"), ("note", "alias"))},
        {"id": "grade_weight", "reading": "{Grade} weighs {Weight}", "roles": _roles(("grade", "grade"), ("weight", "example"))},
    ]
    rows = {**rows, "grade_note_pair": [], "note_pair": [], "grade_weight": [{"grade": "dust", "example": 3}]}
    code, report = _check(_write(tmp_path, model, rows))
    assert code == 0 and [entry["constraint"] for entry in report["lists"]] == ["constraints[0]", "sold"]
    for entry in report["lists"]:
        assert entry["outcome"] == "pass"
        assert entry["sources"] == {field: [f"grade_has_{field}"] for field in ("alias", "definition", "example", "exclusion")}
    assert [item["value"] for item in report["lists"][1]["values"]] == ["dust", "whole leaf"]
    # A row about a value that one list of the type allows is not unlisted for the narrower list.
    assert all(entry["findings"] == [] for entry in report["lists"])


# --- C3: the check ---

def test_c3_each_finding_names_its_value_and_no_other(tmp_path: Path) -> None:
    model, rows = _tea()
    rows["grade_has_definition"] = [row for row in rows["grade_has_definition"] if row["grade"] != "dust"]
    rows["grade_has_definition"].append({"grade": "broken", "definition": "a second meaning"})
    rows["grade_has_alias"].append({"grade": "gunpowder", "alias": "pearl tea"})
    code, report = _check(_write(tmp_path, model, rows))
    (entry,) = report["lists"]
    assert (code, entry["outcome"], report["counts"]) == (1, "fail", {"fail": 1})
    assert entry["findings"] == [{"finding": "missing-definition", "value": "dust"},
                                 {"finding": "several-definitions", "value": "broken"},
                                 {"finding": "unlisted-value", "value": "gunpowder"}]


def test_c1_without_a_reference_population_nothing_is_a_catalogue() -> None:
    from gnd.model import load_model_bytes

    model, _rows = _tea()
    entries = catalogue.read_lists(load_model_bytes(json.dumps(model).encode(), source="tea.json"))
    assert [entry["sources"] for entry in entries] == [{}]  # no reference population: nothing is a catalogue


def test_c3_the_report_prints_no_catalogue_text(tmp_path: Path) -> None:
    model, rows = _tea()
    result = _run("catalogue", "check", _write(tmp_path, model, rows))
    texts = [text for held in rows.values() for row in held for key, text in row.items() if key != "grade"]
    assert result.returncode == 0 and len(texts) == 7
    printed = result.stdout + result.stderr
    assert not [text for text in texts if text in printed or json.dumps(text)[1:-1] in printed]


# --- C4: refusals and protection ---

def test_c4_a_changed_reference_file_or_a_wrong_shape_is_refused(tmp_path: Path) -> None:
    model, rows = _tea()
    assert _check(_write(tmp_path / "digest", model, rows, digest="0" * 64))[0] == 3
    assert _check(_write(tmp_path / "unknown", model, rows, owned=[*sorted(rows), "no_such_fact_type"]))[0] == 3
    wrong = {**rows, "grade_has_alias": [{"grade": "broken", "nickname": "BOP"}]}
    assert _check(_write(tmp_path / "role", model, wrong))[0] == 3
    path = _write(tmp_path / "not-a-list", model, rows)
    held = path.with_name("catalogue.pop.json")
    data = held.read_bytes().replace(b'"facts": {', b'"facts": [], "x": {', 1)
    held.write_bytes(data)
    document = json.loads(path.read_text())
    document["reference_populations"][0]["sha256"] = hashlib.sha256(data).hexdigest()
    path.write_text(json.dumps(document))
    assert _check(path)[0] == 3
    assert _run("catalogue", "check", tmp_path / "absent.orm.json").returncode == 66


@pytest.mark.parametrize("field,code,outcome", [("definition", 4, "unchecked"), ("alias", 0, "pass")])
def test_c4_a_redact_role_is_protected_and_its_text_is_never_written(tmp_path: Path, field: str, code: int,
                                                                      outcome: str) -> None:
    model, rows = _tea()
    (fact,) = [item for item in model["fact_types"] if item["id"] == f"grade_has_{field}"]
    fact["roles"][1]["redact"] = True
    path = _write(tmp_path, model, rows)
    result = _run("catalogue", "check", path)
    (entry,) = json.loads(result.stdout)["lists"]
    assert (result.returncode, entry["outcome"], entry["protected"]) == (code, outcome, [field])
    assert all(catalogue.FIELDS[field] not in value for value in entry["values"])
    hidden = [row[field] for row in rows[f"grade_has_{field}"]]
    printed = result.stdout + result.stderr
    assert hidden and not [text for text in hidden if text in printed or json.dumps(text)[1:-1] in printed]
    bundle = _bundle(tmp_path, path, "--value-lists", "--guidelines")
    assert not [text for text in hidden for content in bundle["files"].values()
                if text in content or json.dumps(text)[1:-1] in content]
    lines = [_parsed(line) for line in _catalogue_lines(bundle["verbalization"])]
    assert len(lines) == (0 if field == "definition" else 3)
    assert all(catalogue.FIELDS[field] not in line["fields"] for line in lines)


def test_c4_one_protected_fact_type_hides_no_finding_of_another(tmp_path: Path) -> None:
    model, rows = _tea()
    model["fact_types"].append({"id": "grade_has_trade_name", "reading": "{Grade} is traded as {Note}",
                                "roles": _roles(("grade", "grade"), ("note", "alias"))})
    model["fact_types"][1]["roles"][1]["redact"] = True   # grade_has_alias alone is protected
    rows["grade_has_trade_name"] = [{"grade": "gunpowder", "alias": "pearl tea"}]
    code, report = _check(_write(tmp_path, model, rows))
    (entry,) = report["lists"]
    assert (code, entry["outcome"], entry["protected"]) == (1, "fail", ["alias"])
    assert entry["findings"] == [{"finding": "unlisted-value", "value": "gunpowder"}]
    # A second definition fact type that may be read: its doubled value is found, a missing one cannot be told.
    model, rows = _tea()
    model["fact_types"].append({"id": "grade_has_gloss", "reading": "{Grade} is glossed {Note}",
                                "roles": _roles(("grade", "grade"), ("note", "definition"))})
    model["fact_types"][0]["roles"][1]["redact"] = True
    rows["grade_has_gloss"] = [{"grade": "dust", "definition": "one"}, {"grade": "dust", "definition": "two"}]
    code, report = _check(_write(tmp_path / "definitions", model, rows))
    assert (code, report["lists"][0]["findings"]) == (1, [{"finding": "several-definitions", "value": "dust"}])
    rows["grade_has_gloss"].pop()
    code, report = _check(_write(tmp_path / "hidden", model, rows))
    assert (code, report["lists"][0]["outcome"], report["lists"][0]["findings"]) == (4, "unchecked", [])


def test_c3_a_list_with_a_value_that_is_not_a_string_is_not_reported_whole(tmp_path: Path) -> None:
    model, rows = _tea()
    model["constraints"][0]["allowed"].append(1)
    code, report = _check(_write(tmp_path, model, rows))
    (entry,) = report["lists"]
    assert (code, entry["outcome"], entry["other_values"], entry["findings"]) == (4, "unchecked", 1, [])
    rows["grade_has_definition"].pop()
    code, report = _check(_write(tmp_path / "missing", model, rows))
    assert (code, report["lists"][0]["outcome"]) == (1, "fail")


@pytest.mark.parametrize("data", [b"version: 1\n\xff\n", b"!!set x\n", b"", b"[1, 2]\n", b"{"],
                         ids=["not-utf8", "tagged-scalar", "empty", "a-list", "cut-off"])
def test_c4_bytes_that_are_no_model_are_refused_without_a_traceback(tmp_path: Path, data: bytes) -> None:
    for name in ("model.orm.yaml", "model.orm.json"):
        (tmp_path / name).write_bytes(data)
        result = _run("catalogue", "check", tmp_path / name)
        assert result.returncode == 3 and "Traceback" not in result.stderr and not result.stdout, result.stderr


# --- C2: what a bundle carries ---

def test_c2_the_bundle_carries_every_field_of_every_value_as_json(tmp_path: Path) -> None:
    model, rows = _tea()
    bundle = _bundle(tmp_path, _write(tmp_path, model, rows), "--value-lists", "--guidelines")
    lines = [_parsed(line) for line in _catalogue_lines(bundle["verbalization"])]
    assert [(line["object_type"], line["value"], line["status"], line["modality"]) for line in lines] == [
        ("grade", value, "confirmed", "alethic") for value in ("broken", "dust", "whole leaf")]
    assert lines[0]["fields"] == {"definition": "leaves cut once; \"second\" on a chest",
                                  "aliases": ["BOP", "broken orange pekoe"], "exclusions": [], "examples": []}
    assert lines[2]["fields"]["examples"] == ["a rolled leaf\nthat opens in the pot"]  # a line break stays inside its string
    guidelines = next(text for name, text in bundle["files"].items() if name.endswith(".guidelines.md"))
    assert len(_catalogue_lines(guidelines)) == 3
    blind = _bundle(tmp_path / "blind", _write(tmp_path / "blind", model, rows), "--guidelines")
    assert not [name for name, text in blind["files"].items() if "String catalogue" in text or "leaves that are not cut" in text]


def test_c2_t01_the_repaired_bundle_carries_the_sixteen_fields(tmp_path: Path) -> None:
    """Gate 1 and datum T01: every definition of the catalogue is in the bundle, labelled with its measure."""
    bundle = _bundle(tmp_path, case.REPAIRED, "--value-lists")
    lines = [_parsed(line) for line in _catalogue_lines(bundle["verbalization"])]
    held = case.load_json(case.REPAIRED.parent / "references" / "catalogue.pop.json")["facts"]
    (listed,) = [rule for rule in case.load_yaml(case.REPAIRED)["constraints"]
                 if rule["type"] == "value" and rule["object_type"] == "measure"]
    assert sorted(line["value"] for line in lines) == sorted(listed["allowed"]) and len(lines) == 4
    assert {(line["status"], line["modality"]) for line in lines} == {(listed["status"], listed["modality"])}
    assert sum(len(line["fields"]) for line in lines) == 16
    targets = {row["id"]: row for row in case.load_yaml(case.EXPECTED / "targets.yaml")["targets"]}
    target = targets["T01-definitions-in-bundle"]
    assert (target["owner"], target["finding"], target["subject"]) == ("OQ1b", 1, "measure_has_definition")
    definitions = sorted((row["measure"], row["definition"]) for row in held[target["subject"]])
    actual = sorted((line["value"], line["fields"]["definition"]) for line in lines)
    assert actual == definitions
    assert [(name, text) for (name, _), (_, text) in zip(actual, reversed(actual), strict=True)] != definitions
    for line in lines:
        for field, label in catalogue.FIELDS.items():
            texts = sorted(row[field] for row in held[f"measure_has_{field}"] if row["measure"] == line["value"])
            assert texts, (line["value"], field)
            assert line["fields"][label] == (texts[0] if field == "definition" else texts)


# --- C3 on the case: gate 2 and datum T02 ---

def test_c3_gate_the_full_catalogue_passes_and_a_removed_definition_is_named(tmp_path: Path) -> None:
    code, report = _check(case.REPAIRED)
    outcomes = {entry["object_type"]: entry["outcome"] for entry in report["lists"]}
    assert (code, outcomes) == (0, {"measure": "pass", "scale": "no-catalogue", "scope": "no-catalogue"})
    folder = tmp_path / "case"
    shutil.copytree(case.REPAIRED.parent, folder)
    held = folder / "references" / "catalogue.pop.json"
    document = json.loads(held.read_text())
    subject = "profit_attributable_to_owners"   # T02: no definition until the amended document is admitted
    definitions = document["facts"]["measure_has_definition"]
    document["facts"]["measure_has_definition"] = [row for row in definitions if row["measure"] != subject]
    data = json.dumps(document).encode()
    held.write_bytes(data)
    model = case.load_yaml(folder / "model.orm.yaml")
    model["reference_populations"][0]["sha256"] = hashlib.sha256(data).hexdigest()
    (folder / "model.orm.yaml").write_text(json.dumps(model, default=str), encoding="utf-8")
    code, report = _check(folder / "model.orm.yaml")
    (entry,) = [item for item in report["lists"] if item["object_type"] == "measure"]
    targets = {row["id"]: row for row in case.load_yaml(case.EXPECTED / "targets.yaml")["targets"]}
    target = targets["T02-definition-missing"]
    assert (target["owner"], target["finding"]) == ("OQ1b", 2)
    assert (code, entry["findings"]) == (1, [{"finding": "missing-definition", "value": target["subject"]}])
    assert target["subject"] == subject
    # The same count with a different missing definition must fail the target.
    other = next(row["measure"] for row in definitions if row["measure"] != subject)
    document["facts"]["measure_has_definition"] = [row for row in definitions if row["measure"] != other]
    data = json.dumps(document).encode()
    held.write_bytes(data)
    model["reference_populations"][0]["sha256"] = hashlib.sha256(data).hexdigest()
    (folder / "model.orm.yaml").write_text(json.dumps(model, default=str), encoding="utf-8")
    code, report = _check(folder / "model.orm.yaml")
    (different,) = [item for item in report["lists"] if item["object_type"] == "measure"]
    assert (code, different["findings"]) == (1, [{"finding": "missing-definition", "value": other}])
    assert different["findings"] != entry["findings"]
    held.write_bytes(data + b" ")   # the pin no longer matches: refused, not checked
    assert _check(folder / "model.orm.yaml")[0] == 3
    # The grown model holds its definitions as samples, not as a reference population: no catalogue yet.
    code, report = _check(case.GROWN)
    assert code == 0 and {entry["outcome"] for entry in report["lists"]} == {"no-catalogue"}


# --- C5: fixed supplied facts and extraction scope ---

def _fixed_blocks(text: str) -> int:
    return text.split("\n").count(FIXED_FACTS_LINE)


@pytest.mark.parametrize("flags", [(), ("--value-lists",)], ids=["blind", "disclosed"])
def test_c5_gate_reference_owned_fact_types_leave_covers_and_are_marked_fixed(tmp_path: Path, flags: tuple[str, ...]) -> None:
    owned = sorted(name for population in case.load_yaml(case.REPAIRED)["reference_populations"]
                   for name in population["fact_types"])
    bundle = _bundle(tmp_path, case.REPAIRED, *flags, "--guidelines")
    assert len(owned) == 6 and not [name for name in owned if name in bundle["covers"]]
    assert not [name for name in owned if name in bundle["projection"]]
    assert _fixed_blocks(bundle["verbalization"]) == 6
    # Each mark closes the block of a reference-owned reading, and of no other.
    from gnd.datafile import load_model_file

    names = [str(fact_type["id"]) for fact_type in load_model_file(case.REPAIRED).fact_types]  # the order of the blocks
    blocks = bundle["verbalization"].split("=== Fact Types ===\n", 1)[1].split("\n\n")[:len(names)]
    assert all(block.split("\n")[1].startswith("  - ") for block in blocks)
    marked = sorted(name for name, block in zip(names, blocks, strict=True) if block.split("\n")[-1] == FIXED_FACTS_LINE)
    assert marked == owned
    applicable = json.loads(next(text for name, text in bundle["files"].items() if name.endswith(".applicable.json")))
    assert sorted(row["id"] for row in applicable["fact_types"]
                  if not row["applicable"] and row["reason"] == REFERENCE_OWNED_INAPPLICABLE_REASON) == owned
    assert all(row["applicable"] == (row["id"] in bundle["covers"]) for row in applicable["fact_types"])
    guidelines = next(text for name, text in bundle["files"].items() if name.endswith(".guidelines.md"))
    assert guidelines.count("- Fixed supplied facts: not extracted from documents") == 6
    stored = [item["id"] for item in case.load_yaml(case.REPAIRED)["fact_types"] if item.get("derivation") != "derived"]
    assert sorted(bundle["covers"]) == sorted(set(stored) - set(owned))


def test_c5_the_scope_gives_the_reason_and_a_population_may_still_cover_reference_facts() -> None:
    from gnd.extraction_scope import fact_type_scope
    from gnd.model import load_model

    model = load_model(case.REPAIRED)
    scope = fact_type_scope(model)
    assert scope["scale_has_exponent"] == REFERENCE_OWNED_INAPPLICABLE_REASON
    assert scope["observation_has_measure"] is None
    checked = _run("check", case.REPAIRED, case.POPULATIONS / "repaired.pop.json")
    assert checked.returncode == 0, checked.stdout[-400:]


def test_c5_a_population_that_mentions_a_reference_owned_fact_type_is_refused_as_before(tmp_path: Path) -> None:
    """The scope change adds no rule to the population check: its refusal of supplied facts in a candidate is its own."""
    model, rows = _tea()
    path = _write(tmp_path, model, rows)
    held = {"population": {"model": path.name, "model_id": model["model_id"], "source": "fixture",
                           "covers": ["grade_has_alias", "tin_has_grade"]},
            "facts": {"grade_has_alias": [], "tin_has_grade": [{"tin": "T1", "grade": "dust"}]}}
    population = tmp_path / "tins.pop.json"
    population.write_text(json.dumps(held), encoding="utf-8")
    checked = _run("check", path, population)
    assert checked.returncode == 3 and "candidate cannot mention a reference-owned fact type" in checked.stdout
    held["population"]["covers"], held["facts"] = ["tin_has_grade"], {"tin_has_grade": held["facts"]["tin_has_grade"]}
    population.write_text(json.dumps(held), encoding="utf-8")
    checked = _run("check", path, population)
    assert checked.returncode == 0, checked.stdout[-400:] + checked.stderr[-400:]


# --- C6: models that declare no reference population keep their bundles ---

#: SHA-256 over each file's name and bytes. The plain bundle retains dd35e950's
#: pin. The flagged bundle includes the four Decimal hints from #485.
BUNDLE_DIGESTS = {
    (): "26bec4ac3f5f54b587f92a0d8e32e71dd7a9d55870e5168bf02d29960d354246",
    ("--value-lists", "--guidelines"): "a64dda78a433b9370bad13dccca9630db9ed23482e1f1e6e027679d38b076d0a",
}


def test_c6_a_model_without_reference_populations_has_no_mark_and_no_catalogue_line(tmp_path: Path, monkeypatch) -> None:
    from gnd import resolve_version
    from gnd.extract import service

    for position, flags in enumerate(((), ("--value-lists", "--guidelines"))):
        bundle = _bundle(tmp_path / str(position), case.GROWN.relative_to(REPO), *flags)
        # Keep dd35e950's version fixed for both byte pins, then verify
        # the entire live bundle with only the installed version substituted.
        with monkeypatch.context() as patch:
            patch.setattr(service, "resolve_version", lambda: "0.7.2")
            captured = _bundle(tmp_path / f"historical-{position}", case.GROWN.relative_to(REPO), *flags)["files"]
        digest = hashlib.sha256()
        for name, text in sorted(captured.items()):
            digest.update(name.encode() + b"\0" + text.encode("utf-8") + b"\0")
        assert digest.hexdigest() == BUNDLE_DIGESTS[flags]
        (index,) = [name for name in captured if name.endswith(".artifacts.json")]
        expected = {**json.loads(captured[index]), "gnd_version": resolve_version()}
        assert bundle["files"] == {**captured, index: json.dumps(expected, indent=2, sort_keys=True, ensure_ascii=False) + "\n"}
        assert not [name for name, text in bundle["files"].items()
                    if FIXED_FACTS_LINE in text or "Fixed supplied facts" in text or "String catalogue" in text]
        stored = [item["id"] for item in case.load_yaml(case.GROWN)["fact_types"] if item.get("derivation") != "derived"]
        assert sorted(bundle["covers"]) == sorted(stored)


# --- C8: models that have nothing to do with the case ---

@pytest.mark.parametrize("model", OTHER_MODELS, ids=["reference-corpus-dispatch", "v71-dispatch"])
def test_c8_other_domain_models(tmp_path: Path, model: Path) -> None:
    declared = case.load_yaml(model)
    owned = sorted(name for population in declared["reference_populations"] for name in population["fact_types"])
    code, report = _check(model)
    assert (code, report["counts"].get("fail"), report["counts"].get("pass")) == (0, None, None)
    assert all(entry["outcome"] == "no-catalogue" for entry in report["lists"])
    bundle = _bundle(tmp_path, model, "--value-lists")
    assert owned and not [name for name in owned if name in bundle["covers"] or name in bundle["projection"]]
    assert _fixed_blocks(bundle["verbalization"]) == len(owned)
    assert not _catalogue_lines(bundle["verbalization"])
    others = [item["id"] for item in declared["fact_types"] if item["id"] not in owned and item.get("derivation") != "derived"]
    assert others and sorted(bundle["covers"]) == sorted(others)


# --- G1: the normative home ---

def test_g1_the_page_names_every_field_finding_outcome_and_key() -> None:
    page = HOME.read_text(encoding="utf-8")
    model, _rows = _tea()
    names = {catalogue.REPORT_FORMAT, catalogue.MISSING_DEFINITION, catalogue.SEVERAL_DEFINITIONS, catalogue.UNLISTED_VALUE,
             *catalogue.FIELDS, *catalogue.FIELDS.values(), "pass", "fail", "unchecked", "no-catalogue",
             FIXED_FACTS_LINE.strip()}
    from gnd.model import load_model_bytes

    _code, report = catalogue.check(load_model_bytes(json.dumps(model).encode(), source="tea.json"))
    names |= set(report) | {key for entry in report["lists"] for key in entry}
    assert not sorted(name for name in names if name not in page)
    assert REFERENCE_OWNED_INAPPLICABLE_REASON in " ".join(page.split())
    formats = (REPO / "docs/reference/formats.md").read_text(encoding="utf-8")
    index = (REFERENCES.parent / "SKILL.md").read_text(encoding="utf-8")
    assert "references/catalogue-format.md" in formats and "references/catalogue-format.md" in index
