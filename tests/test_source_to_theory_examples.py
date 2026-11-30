"""ST1 development oracles for single-document source-to-theory authoring."""
import json
import runpy
import sys
from pathlib import Path

import pytest
from ruamel.yaml import YAML
from support.cli_runner import run_main

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / ".gnd-planning/milestones/source-to-theory"
CORPUS = HOME / "corpus"
KEY = json.loads((HOME / "grading/key.json").read_text())
STAGE = runpy.run_path(str(CORPUS / "stage.py"))
CLI = str(Path(sys.executable).with_name("gnd"))


def data(case, name):
    return YAML(typ="safe").load((CORPUS / case / name).read_text())


def invoke(case, args, code=0):
    result = run_main(args, cwd=CORPUS / case)
    assert result.returncode == code, (result.stdout, result.stderr)
    return result.stdout.decode()


def check(case, model="model.yaml", pop="population.yaml", code=0):
    return json.loads(invoke(case, ["check", model, str(pop), "--format", "json"], code))


def rows(case, model, pop):
    text = invoke(case, ["verbalize", "population", model, str(pop), "--format", "jsonl"])
    return [json.loads(line) for line in text.splitlines()]


def probe(tmp_path, population):
    path = tmp_path / "probe.json"
    path.write_text(json.dumps(population))
    return path


@pytest.mark.parametrize(("case", "model", "pop"), [
    ("a", "model", "population"), ("a", "factored", "factored-population"),
    ("a", "compact", "compact-population"), ("b", "model", "population"),
    ("b", "converse", "population"), ("b", "broader", "population"),
    ("c", "model", "population"), ("c", "compact", "population"),
    ("d", "model", "population"), ("d", "model", "alternative"), ("d", "masked", "alternative"),
])
def test_official_inputs(case, model, pop):
    extra = ["--document", "source.txt", "--require-documents"] if case == "b" else []
    invoke(case, ["validate", model + ".yaml", *extra])
    check(case, model + ".yaml", pop + ".yaml")
    assert rows(case, model + ".yaml", pop + ".yaml")
    assert invoke(case, ["verbalize", "model", model + ".yaml"]).strip()


@pytest.mark.parametrize(("model", "pop"), [
    ("model", "population"), ("factored", "factored-population"), ("compact", "compact-population"),
])
def test_a_classification_and_mapping(tmp_path, model, pop):
    p = data("a", pop + ".yaml")
    facts = p["facts"]
    subjects = lambda k: {row["item"] for row in facts[k]}
    expected = (subjects("accepted") & subjects("registered")) | subjects("invited")
    assert expected == subjects("listed") == set(KEY["a"]["listed"])
    assert expected.isdisjoint(KEY["a"]["near_misses"])
    venue = [(r["item"], r["venue"]) for k, group in facts.items() if k.endswith("_venue") for r in group]
    assert sorted(venue) == sorted(map(tuple, KEY["a"]["venue_rows"]))
    facts["listed"].append({"item": "Rue"})
    report = check("a", model + ".yaml", probe(tmp_path, p), 1)
    assert [r["derivation_ref"] for r in report["derivations"] if r["verdict"] == "fail"] == ["derivation:listed"]
    facts["listed"].pop()
    # Withhold a necessary premise and its intermediate, leaving the claimed conclusion in place.
    facts["registered"].remove({"item": "Elm"})
    if "enrolled" in facts:
        facts["enrolled"].remove({"item": "Elm"})
    assert check("a", model + ".yaml", probe(tmp_path, p), 1)["counts"]["fail"] == 1
    del facts["listed"]
    p["population"]["covers"].remove("listed")
    assert check("a", model + ".yaml", probe(tmp_path, p), 4)["counts"]["unchecked"] == 1


def test_a_unsafe_rewrites():
    for model in ["shortened.yaml", "lifted.yaml"]:
        invoke("a", ["validate", model])
    bad = check("a", "shortened.yaml", code=1)
    assert bad["derivations"][0]["verdict"] == "fail"
    bad = check("a", "lifted.yaml", "compact-population.yaml", 1)
    assert {r["$s"] for r in bad["verdicts"][0]["offending_facts"]} == {"Elm", "Ash", "Rue"}


def test_b_warning_and_no_inferred_lamp(tmp_path):
    assert check("b")["counts"]["warning"] == 0
    p = data("b", "population.yaml")
    p["facts"]["lamp"].remove({"item": "Moss"})
    path = probe(tmp_path, p)
    result = check("b", pop=path)["verdicts"][0]
    assert (result["constraint_ref"], result["verdict"], result["offending_facts"]) == (
        "constraints[0]", "warning", [{"$s": "Moss"}])
    assert data("b", "model.yaml")["constraints"][0]["id"] == "night_lamp"
    assert all("Moss" not in r["sentence"] for r in rows("b", "model.yaml", path) if r["fact_ref"]["fact_type"] == "lamp")
    assert check("b", "converse.yaml")["verdicts"][0]["offending_facts"] == [{"$s": "Fern"}]
    assert check("b", "broader.yaml")["counts"]["warning"] == 0


@pytest.mark.parametrize("model", ["model.yaml", "compact.yaml"])
def test_c_scoped_measurements(model):
    source = (CORPUS / "c/source.txt").read_text()
    assert KEY["c"]["deferral"]["passage"] in source
    result = {r["fact_ref"]["fact_type"]: r["sentence"] for r in rows("c", model, "population.yaml")}
    assert len(result) == 3
    for head in ["above", "exact"]:
        assert all(str(v) in result[head] for v in KEY["c"][head])
    assert "more than" in result["above"] or ">" in result["above"]
    assert "exactly" in result["exact"]
    assert "authors report" in result["report"] and "North" in result["report"]
    assert "18" not in str(result)


def test_d_official_limits_and_role_isolation(tmp_path):
    case = CORPUS / "d"
    for recipient, files in [
        ("author", {"source.txt", "guide.md", "constraint-reference.md", "representation-format.md", "population-format.md"}),
        ("reviewer", {"source.txt", "instructions.md", "schema.txt", "rows.jsonl"}),
    ]:
        dest = tmp_path / recipient
        assert STAGE["stage"](case, dest, recipient, population="alternative.yaml", cli=CLI) == "ready"
        assert {p.name for p in dest.iterdir()} == files
    actual = rows("d", "model.yaml", "alternative.yaml")
    assert {r["fact_ref"]["fact_type"] for r in actual} == set(KEY["d"]["affected_rows"])
    assert "never withdrawn" in (case / "source.txt").read_text()
    assert KEY["d"]["omission"] in (case / "source.txt").read_text()
    for model, outcome in [("masked.yaml", "unassessable"), ("missing.yaml", "incomplete")]:
        assert STAGE["stage"](case, tmp_path / outcome, "reviewer", model, "alternative.yaml", CLI) == outcome


def test_comparison_binding():
    allow = STAGE["comparison_allows"]
    case = CORPUS / "a"
    record = json.loads((HOME / "grading/comparison.json").read_text())
    assert allow(record, case / "model.yaml", case / "population.yaml")
    for invalid in [None, {**record, "decision": "contradicted"}]:
        assert not allow(invalid, case / "model.yaml", case / "population.yaml")
    assert not allow(record, case / "factored.yaml", case / "population.yaml")
    assert not allow(record, case / "model.yaml", case / "factored-population.yaml")


def test_smaller_schema_matches_frozen_measurements():
    import hashlib

    manifest = json.loads((HOME / "grading/tokens.json").read_text())
    for name, views in manifest.items():
        case, model = name.split("/")
        population = "compact-population" if case == "a" and model != "model" else "population"
        outputs = {
            "schema": invoke(case, ["verbalize", "model", model + ".yaml"]),
            "rows": invoke(case, ["verbalize", "population", model + ".yaml", population + ".yaml", "--format", "jsonl"]),
        }
        for view, output in outputs.items():
            assert hashlib.sha256(output.encode()).hexdigest() == views[view]["sha256"]
    assert manifest["a/compact"]["schema"]["tokens"] < manifest["a/model"]["schema"]["tokens"]
    assert manifest["a/lifted"]["schema"]["tokens"] < manifest["a/model"]["schema"]["tokens"]


def test_c_shared_primitive_cannot_turn_a_bound_into_an_exact_value():
    check("c", pop="pooled-population.yaml")
    rendered = rows("c", "model.yaml", "pooled-population.yaml")
    assert any("North" in r["sentence"] and "exactly" in r["sentence"] for r in rendered)
    assert "North cohort recorded over 15 visits" in (CORPUS / "c/source.txt").read_text()
