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
    expected = (subjects("endorsed") & subjects("filed")) | subjects("invited")
    assert expected == subjects("scheduled") == set(KEY["a"]["scheduled"])
    assert expected.isdisjoint(KEY["a"]["near_misses"])
    venue = [(r["item"], r["venue"]) for k, group in facts.items() if k.endswith("_venue") for r in group]
    assert sorted(venue) == sorted(map(tuple, KEY["a"]["venue_rows"]))
    facts["scheduled"].append({"item": "Rue"})
    report = check("a", model + ".yaml", probe(tmp_path, p), 1)
    assert [r["derivation_ref"] for r in report["derivations"] if r["verdict"] == "fail"] == ["derivation:scheduled"]
    facts["scheduled"].pop()
    # Withhold a necessary premise and its intermediate, leaving the claimed conclusion in place.
    facts["filed"].remove({"item": "Elm"})
    if "enrolled" in facts:
        facts["enrolled"].remove({"item": "Elm"})
    assert check("a", model + ".yaml", probe(tmp_path, p), 1)["counts"]["fail"] == 1
    del facts["scheduled"]
    p["population"]["covers"].remove("scheduled")
    assert check("a", model + ".yaml", probe(tmp_path, p), 4)["counts"]["unchecked"] == 1


def test_a_unsafe_rewrites():
    for model in ["shortened.yaml", "lifted.yaml"]:
        invoke("a", ["validate", model])
    bad = check("a", "shortened.yaml", code=1)
    assert bad["derivations"][0]["verdict"] == "fail"
    bad = check("a", "lifted.yaml", "compact-population.yaml", 1)
    assert {r["$s"] for r in next(v for v in bad["verdicts"] if v["verdict"] == "fail")["offending_facts"]} == {"Elm", "Ash", "Rue"}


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
    p = data("c", "population.yaml")
    assert measurements_supported(p)
    result = rows("c", model, "population.yaml")
    assert len(result) == 3
    for row in result:
        ref = row["fact_ref"]
        binding = p["facts"][ref["fact_type"]][ref["index"]]
        assert all("'" + str(value) + "'" in row["sentence"] for value in binding.values())
        if ref["fact_type"] == "above":
            assert "more than" in row["sentence"] or ">" in row["sentence"]
        if ref["fact_type"] == "exact":
            assert "exactly" in row["sentence"]
        if ref["fact_type"] == "report":
            assert "authors report" in row["sentence"]


def measurements_supported(p):
    expected = {}
    for key in ("above", "exact"):
        cohort, count, unit = KEY["c"][key]
        expected[key] = [{"cohort": cohort, "count": count, "unit": unit}]
    cohort, finding = KEY["c"]["report"]
    expected["report"] = [{"cohort": cohort, "finding": finding}]
    return p["facts"] == expected


@pytest.mark.parametrize("extra", [True, False])
def test_measurement_key_rejects_shifted_coordinates(tmp_path, extra):
    p = data("c", "population.yaml")
    row = {"cohort": "East" if extra else "Northwest", "count": 15 if extra else 150, "unit": "visits"}
    if extra:
        p["facts"]["above"].append(row)
    else:
        p["facts"]["above"] = [row]
    check("c", pop=probe(tmp_path, p))
    assert not measurements_supported(p)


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
    invoke("c", ["validate", "pooled.yaml"])
    check("c", "pooled.yaml", "pooled-population.yaml")
    rendered = rows("c", "pooled.yaml", "pooled-population.yaml")
    assert any("North" in r["sentence"] and "exactly" in r["sentence"] for r in rendered)
    assert "North cohort recorded over 15 visits" in (CORPUS / "c/source.txt").read_text()


def test_reviewed_baseline_gates_compression_staging(tmp_path):
    case = CORPUS / "a"
    record = json.loads((HOME / "grading/comparison.json").read_text())
    for n, invalid in enumerate([None, {**record, "source_sha256": ""}, {**record, "population_sha256": ""},
                                 {**record, "model_sha256": ""}, {**record, "decision": "unsupported"}]):
        dest = tmp_path / str(n)
        assert STAGE["stage"](case, dest, "compression", "compact.yaml", "compact-population.yaml", CLI, invalid) == "blocked"
        assert not dest.exists()
    assert STAGE["stage"](case, tmp_path/"yes", "compression", "compact.yaml", "compact-population.yaml", CLI, record) == "ready"
    for model, pop in [("lifted.yaml", "compact-population.yaml"), ("shortened.yaml", "population.yaml")]:
        dest = tmp_path / model
        assert STAGE["stage"](case, dest, "compression", model, pop, CLI, record) == "incomplete"
        assert not (dest / "rows.jsonl").exists()


@pytest.mark.parametrize(("model", "pop"), [("model.yaml", "population.yaml"), ("compact.yaml", "compact-population.yaml")])
def test_rostered_poster_cannot_evade_guard(tmp_path, model, pop):
    p = data("a", pop)
    p["instances"]["poster"].append("Zed")
    p["facts"]["rostered"].append({"item": "Zed"})
    assert check("a", model, probe(tmp_path, p), 1)["counts"]["fail"] == 1
    p["facts"]["poster_identity"].append({"item": "Zed"})
    d = check("a", model, probe(tmp_path, p), 1)
    assert any(v["offending_facts"] == [{"$s": "Zed"}] for v in d["verdicts"])
    p["facts"]["rostered"].remove({"item": "Zed"})
    check("a", model, probe(tmp_path, p))


def test_uncovered_premise_blocks_review(tmp_path):
    p = data("a", "population.yaml")
    del p["facts"]["filed"]
    p["population"]["covers"].remove("filed")
    path = probe(tmp_path, p)
    d = check("a", pop=path, code=1)
    assert d["derivations"][0]["verdict"] == "fail"
    assert STAGE["stage"](CORPUS/"a", tmp_path/"review", "reviewer", population=str(path), cli=CLI) == "incomplete"


def test_marker_in_literal_is_reviewable(tmp_path):
    p = data("d", "population.yaml")
    p["facts"]["retained"][0]["item"] = "[REDACTED INSTANCE DETAIL] banner"
    path = probe(tmp_path, p)
    assert STAGE["stage"](CORPUS/"d", tmp_path/"review", "reviewer", population=str(path), cli=CLI) == "ready"


def test_language_guide_does_not_supply_a_predicate_program(tmp_path):
    dest = tmp_path / "author"
    STAGE["stage"](CORPUS/"a", dest, "author", cli=CLI)
    guide = (dest/"guide.md").read_text()
    for predicate in ("endorsed", "filed", "scheduled"):
        assert f"fact_type: {predicate}" not in guide


def test_review_status_preserves_exit_zero_warning(tmp_path):
    dest = tmp_path / "review"
    assert STAGE["stage"](CORPUS / "b", dest, "reviewer", model="converse.yaml", cli=CLI) == "warning"
    assert (dest / "rows.jsonl").is_file()


def test_source_backed_rule_has_a_specific_failing_binding(tmp_path):
    p = data("a", "population.yaml")
    p["facts"]["invited"].remove({"item": "Iris"})
    p["facts"]["scheduled"].remove({"item": "Iris"})
    result = check("a", pop=probe(tmp_path, p), code=1)
    assert result["counts"]["fail"] == 1
    assert any(v["offending_facts"] == [{"$s": "Iris"}] for v in result["verdicts"])


def test_fixture_and_prompt_manifest():
    import hashlib

    manifest = json.loads((HOME / "grading/manifest.json").read_text())
    # The ST1 receipt names the prototype prompt bytes. ST2 ships successor prompts.
    snapshot = HOME / "st2/st1-prompt-snapshot"
    historical = {"src/gnd/skills/gnd-authoring/SKILL.md": snapshot / "guide.txt",
                  "src/gnd/skills/gnd-authoring/review.md": snapshot / "reader.txt",
                  "src/gnd/skills/gnd-orm-core/references/representation-format.md": snapshot / "representation-format.txt"}
    for name, expected in manifest.items():
        assert hashlib.sha256(historical.get(name, ROOT / name).read_bytes()).hexdigest() == expected, name


@pytest.mark.parametrize("view", ["model", "population"])
def test_d_render_failure_leaves_no_reviewable_packet(tmp_path, monkeypatch, view):
    import subprocess

    real_run = subprocess.run

    def unavailable(args, **kwargs):
        if args[1:3] == ["verbalize", view]:
            # The same public renderer returns a nonzero exit when its input is unavailable.
            args = [*args]
            args[3] = str(tmp_path / "unavailable.yaml")
        return real_run(args, **kwargs)

    monkeypatch.setattr(subprocess, "run", unavailable)
    dest = tmp_path / "packet"
    assert STAGE["stage"](CORPUS / "d", dest, "reviewer", cli=CLI) == "incomplete"
    assert not (dest / "rows.jsonl").exists()
    assert not (dest / "schema.txt").exists()
