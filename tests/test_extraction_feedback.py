"""GF2 T1–T4 public verification and legacy fidelity controls."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from support.cli_runner import run_main
from test_extract_value_lists import MODEL as POLARITY_MODEL
from test_verify_cli import _write_sidecar

from gnd.anchors import MAX_DOCUMENT_BYTES
from gnd.artifacts import canonical_json_bytes
from gnd.report import load_report_schema

FIXTURES = Path(__file__).resolve().parent / "fixtures"
FROZEN = FIXTURES / "extraction-feedback"
SIDE = Path("extracted.population.extraction.json")
POP = Path("extracted.population.json")
MODEL = Path("model.orm.yaml")
DOC = Path("document.txt")
EMPTY = {"unplaced": [], "stretched": []}
UNKNOWN = {"status": "unknown", "unplaced_claims": None, "stretched_rows": None}
EXPECTED = json.loads((FROZEN / "expected.json").read_bytes())
REPORT_SCHEMA = Draft202012Validator(load_report_schema())
VERIFY = ["verify", str(MODEL), str(POP), "--artifacts", "bundle"]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def report(args, code):
    result = run_main([*args, "--format", "json"])
    assert result.returncode == code, (result.stdout, result.stderr)
    payload = json.loads(result.stdout)
    if args[0] == "verify":
        REPORT_SCHEMA.validate(payload)
    return payload


def recorded(unplaced, stretched):
    return {"status": "recorded", "unplaced_claims": unplaced, "stretched_rows": stretched}


@pytest.fixture
def side(tmp_path, monkeypatch):
    shutil.copytree(FROZEN, tmp_path, dirs_exist_ok=True)
    monkeypatch.chdir(tmp_path)
    assert run_main(["extract", str(MODEL), "--out", "bundle"]).returncode == 0
    return json.loads(SIDE.read_bytes())


def assert_refused(rule, location):
    payload = report(VERIFY, 3)
    block = payload["extraction"]
    assert block["state"] == "failed" and "feedback" not in block
    assert any(i["rule_id"] == rule and location in (i["path"] + " " + i["message"])
               for i in payload["issues"]), payload["issues"]
    assert "private observation" not in json.dumps(payload)


def test_inventory_and_withholding(side):
    def inventory():
        text = DOC.read_text(encoding="utf-8")
        return {entry["id"]: text[entry["span"]["start"]:entry["span"]["end"]]
                for entries in side["feedback"].values() for entry in entries}

    assert report(VERIFY, 0)["extraction"]["feedback"] == recorded(2, 1)
    assert inventory() == EXPECTED["claims"]
    # Verify authenticates each remaining observation. The independent inventory
    # alone can tell that an omitted claim should have been reported.
    for entry in side["feedback"]["unplaced"].copy():
        side["feedback"]["unplaced"].remove(entry)
        write(SIDE, side)
        assert report(VERIFY, 0)["extraction"]["feedback"] == recorded(1, 1)
        assert set(EXPECTED["claims"]) - set(inventory()) == {entry["id"]}
        side["feedback"]["unplaced"].append(entry)
    assert POP.read_bytes() == (FROZEN / POP).read_bytes()


def test_ordinary_marked_and_legacy_parity(side):
    first = json.loads(POP.read_bytes())["facts"]["run_metric_value"][0]
    second_marker = dict(side["feedback"]["stretched"][0], id="also-mark-first", row_index=0,
                         row_sha256=digest(canonical_json_bytes(first)))
    side["feedback"]["stretched"].append(second_marker)
    observations = [(side, recorded(2, 2), "2 stretched rows"),
                    (side | {"feedback": EMPTY}, recorded(0, 0), "0 stretched rows"),
                    ({k: v for k, v in side.items() if k != "feedback"} | {"schema_version": 1},
                     UNKNOWN, "unknown")]
    baseline = None
    for data, counts, phrase in observations:
        write(SIDE, data)
        payload = report(VERIFY, 0)
        assert payload["extraction"].pop("feedback") == counts
        if baseline is None:
            baseline = payload
        assert payload == baseline
        text = run_main(VERIFY)
        assert text.returncode == 0
        assert sum(phrase in line for line in text.stdout.decode().splitlines()) == 1
        assert POP.read_bytes() == (FROZEN / POP).read_bytes()


@pytest.mark.parametrize(("path", "value", "location"), [
    (("schema_version",), 3, "schema_version"),
    (("schema_version",), True, "schema_version"),
    (("feedback",), {}, "feedback.unplaced"),
    (("feedback", "unplaced", 0, "nearest"), {"fact_type": "run_metric_value", "reason": "  "}, "reason"),
    (("feedback", "unplaced", 0, "span", "unexpected"), "private observation", "unexpected"),
    (("feedback", "unplaced", 0, "note"), {"value": "private observation"}, "note"),
    (("feedback", "stretched", 0, "row_index"), True, "row_index"),
    (("feedback", "stretched", 0, "row_index"), -1, "row_index"),
    (("feedback", "stretched", 0, "row_sha256"), "A" * 64, "row_sha256"),
    (("feedback", "stretched", 0, "id"), "u-optimizer", "stretched[0].id"),
])
def test_closed_structure(side, path, value, location):
    obj = side
    for key in path[:-1]:
        obj = obj[key]
    obj[path[-1]] = value
    write(SIDE, side)
    assert_refused(EXPECTED["refusals"]["duplicate-id"], location)


def test_duplicate_row_marker(side):
    marked = side["feedback"]["stretched"]
    marked.append(dict(marked[0], id="another"))
    write(SIDE, side)
    assert_refused("extraction:sidecar-invalid", "stretched[1].row_index")


@pytest.mark.parametrize(("field", "value", "location"), [
    ("fact_type", "missing", ".fact_type"),
    ("row_index", 20, ".row_index"),
    ("row_index", 0, ".row_sha256"),
    ("row_sha256", "0" * 64, ".row_sha256"),
    ("span.document_sha256", "0" * 64, ".span.document_sha256"),
    ("span.excerpt_sha256", "0" * 64, ".span"),
    ("span.start", 52, ".span"),
    ("span.end", 10000, ".span"),
])
def test_authenticated_references(side, field, value, location):
    marked = side["feedback"]["stretched"][0]
    marked["note"] = "private observation"
    if field.startswith("span."):
        marked["span"][field.removeprefix("span.")] = value
    else:
        marked[field] = value
    write(SIDE, side)
    assert_refused(EXPECTED["refusals"]["stale-row"], "feedback.stretched[0]" + location)


def test_nearest_fact(side):
    claim = side["feedback"]["unplaced"][0]
    claim["nearest"] = {"fact_type": "run_metric_value", "reason": "private observation"}
    write(SIDE, side)
    assert report(VERIFY, 0)["extraction"]["feedback"] == recorded(2, 1)
    claim["nearest"]["fact_type"] = "absent"
    write(SIDE, side)
    assert_refused("extraction:feedback-invalid", "feedback.unplaced[0].nearest.fact_type")


@pytest.mark.parametrize("field", ["model_sha256", "population_sha256", "projection_sha256", "document_sha256"])
def test_outer_digests_win_over_invalid_evidence(side, field):
    side[field] = "f" * 64
    side["feedback"]["stretched"][0]["row_sha256"] = "0" * 64
    write(SIDE, side)
    assert_refused(EXPECTED["refusals"]["wrong-source"], field)


def test_reauthenticated_reordered_rows(side):
    population = json.loads(POP.read_bytes())
    population["facts"]["run_metric_value"].reverse()
    write(POP, population)
    side["population_sha256"] = digest(POP.read_bytes())
    write(SIDE, side)
    assert_refused("extraction:feedback-invalid", "feedback.stretched[0].row_sha256")


def test_nfc_offsets_and_refreshed_source(side):
    raw = "🦉e\u0301X".encode()
    DOC.write_bytes(raw)
    claim = side["feedback"]["unplaced"][0]
    side["document_sha256"] = digest(raw)
    side["feedback"] = {"unplaced": [claim], "stretched": []}
    claim["span"] = {"document_sha256": digest(raw), "start": 1, "end": 2,
                     "excerpt_sha256": digest("é".encode())}
    write(SIDE, side)
    assert report(VERIFY, 0)["extraction"]["feedback"] == recorded(1, 0)
    DOC.write_bytes("🦉XY".encode())
    side["document_sha256"] = claim["span"]["document_sha256"] = digest(DOC.read_bytes())
    write(SIDE, side)
    assert_refused("extraction:feedback-invalid", "feedback.unplaced[0].span")


@pytest.mark.parametrize("oversize", [False, True], ids=["malformed-utf8", "over-cap"])
def test_only_span_bearing_sidecars_require_bounded_text(side, oversize):
    raw = b"x" * (MAX_DOCUMENT_BYTES + 1) if oversize else b"\xff"
    DOC.write_bytes(raw)
    side["document_sha256"] = digest(raw)
    for items in side["feedback"].values():
        for item in items:
            item["span"]["document_sha256"] = digest(raw)
    write(SIDE, side)
    assert_refused("extraction:feedback-invalid", "feedback")
    side["feedback"] = EMPTY
    write(SIDE, side)
    assert report(VERIFY, 0)["extraction"]["feedback"] == recorded(0, 0)
    del side["feedback"]
    side["schema_version"] = 1
    write(SIDE, side)
    assert report(VERIFY, 0)["extraction"]["feedback"] == UNKNOWN


def test_skipped_and_missing(side):
    SIDE.unlink()
    assert_refused("extraction:sidecar-missing", "")
    payload = report(["verify", str(MODEL), str(POP), "--no-extraction"], 0)
    assert payload["extraction"]["state"] == "skipped" and "feedback" not in payload["extraction"]


@pytest.mark.parametrize(("literal", "code"), [("asserted", 0), ("positive", 1)])
def test_v066_extractor_checker_parity(tmp_path, literal, code):
    bundle = tmp_path / "bundle"
    assert run_main(["extract", str(POLARITY_MODEL), "--out", str(bundle)]).returncode == 0
    header = json.loads(next(bundle.glob("*.artifacts.json")).read_bytes())["header_template"]
    row = {"assertion": "a", "polarity": literal}
    pop = tmp_path / "population.json"
    write(pop, {"population": header, "instances": {}, "facts": {"assertion_has_polarity": [row]}})
    path = _write_sidecar(pop, POLARITY_MODEL)
    args = ["verify", str(POLARITY_MODEL), str(pop), "--artifacts", str(bundle)]
    old = report(args, code)
    assert old["extraction"].pop("feedback") == UNKNOWN
    data = json.loads(path.read_bytes())
    raw = (tmp_path / data["document"]).read_bytes()
    span = {"document_sha256": digest(raw), "start": 0, "end": len(raw), "excerpt_sha256": digest(raw)}
    marked = {"id": "s", "note": "private observation", "fact_type": "assertion_has_polarity",
              "row_index": 0, "row_sha256": digest(canonical_json_bytes(row)), "span": span}
    for stretched in ([], [marked]):
        write(path, data | {"schema_version": 2, "feedback": {"stretched": stretched, "unplaced": []}})
        new = report(args, code)
        assert new["extraction"].pop("feedback") == recorded(0, len(stretched))
        assert new == old


def test_frozen_fidelity_case_reads_both_versions(tmp_path):
    cases = tmp_path / "cases"
    faithful = cases / "faithful"
    shutil.copytree(FIXTURES / "roundtrip/faithful", faithful)
    args = ["fidelity", str(FIXTURES / "checker/setfam.orm.yaml"), "--cases", str(cases),
            "--artifacts", str(FIXTURES / "roundtrip/artifacts")]
    old = report(args, 0)
    assert old["cases"] == {"ran": 1, "skipped": 0, "failed": 0, "reasons": []}
    path = faithful / SIDE
    data = json.loads(path.read_bytes())
    assert data["schema_version"] == 1
    write(path, data | {"schema_version": 2, "feedback": EMPTY})
    assert report(args, 0) == old


def rebind_model(side, doc):
    write(MODEL, doc)
    result = run_main(["extract", str(MODEL), "--out", "bundle"])
    assert result.returncode == 0, result.stdout
    side["model_sha256"] = digest(MODEL.read_bytes())
    side["projection_sha256"] = digest(next(Path("bundle").glob("*.projection.schema.json")).read_bytes())


def test_number_spelling_binds_original_row_without_float_rounding(side):
    from decimal import Decimal

    doc = json.loads(MODEL.read_bytes())
    value_type = next(obj for obj in doc["object_types"] if obj["id"] == "value")
    value_type["primitive"] = "Number"
    rebind_model(side, doc)
    population = json.loads(POP.read_bytes())
    row = population["facts"]["run_metric_value"][1]
    row["value"] = Decimal("1.234567890123456789")
    POP.write_bytes(canonical_json_bytes(population, exact_numbers=True))
    side["population_sha256"] = digest(POP.read_bytes())
    marker = side["feedback"]["stretched"][0]
    marker["row_sha256"] = digest(canonical_json_bytes(row, exact_numbers=True))
    write(SIDE, side)
    assert report(VERIFY, 0)["extraction"]["feedback"] == recorded(2, 1)
    row["value"] = float(row["value"])
    marker["row_sha256"] = digest(canonical_json_bytes(row))
    write(SIDE, side)
    assert_refused("extraction:feedback-invalid", "feedback.stretched[0].row_sha256")


def test_redacted_verification_omits_observation_content(side):
    doc = json.loads(MODEL.read_bytes())
    doc["fact_types"][0]["roles"][1]["redact"] = True
    rebind_model(side, doc)
    side["feedback"]["stretched"][0]["note"] = "private observation"
    write(SIDE, side)
    payload = report(VERIFY, 0)
    assert payload["redaction"]["mode"] == "applied"
    assert payload["extraction"]["feedback"] == recorded(2, 1)
    for flags in ([], ["--format", "json"]):
        result = run_main([*VERIFY, *flags])
        assert result.returncode == 0
        assert all(secret not in result.stdout + result.stderr
                   for secret in (b"private observation", b"MAE on Delta", b"Atlas used 8 GPUs."))


def test_sidecar_version_is_required_and_legacy_shape_stays_closed(side):
    del side["schema_version"]
    write(SIDE, side)
    assert_refused("extraction:sidecar-invalid", "schema_version")
    side["schema_version"] = 1
    write(SIDE, side)
    assert_refused("extraction:sidecar-invalid", "feedback")


@pytest.mark.parametrize("version", [1, 2])
def test_invalid_sidecar_reason_names_field_without_value(side, version):
    side["schema_version"] = version
    if version == 1:
        del side["feedback"]
    side["unexpected"] = "private observation"
    write(SIDE, side)
    payload = report(VERIFY, 3)
    assert "unexpected" in payload["extraction"]["reason"]
    assert "private observation" not in json.dumps(payload)


def test_feedback_resolves_an_included_fact_type(side, tmp_path):
    from test_mc1_model_includes import split_existing

    _, root, included = split_existing(tmp_path, MODEL)
    vocabulary = json.loads(included.read_bytes())
    del vocabulary["source"]
    write(included, vocabulary)
    root["includes"][0]["sha256"] = digest(included.read_bytes())
    assert "fact_types" not in root
    rebind_model(side, root)
    write(SIDE, side)
    assert report(VERIFY, 0)["extraction"]["feedback"] == recorded(2, 1)
