"""Replay the published GR2 host examples and check their extraction boundary."""

import hashlib
import json
from pathlib import Path

import pytest
from support.cli_runner import run_main
from support.markdown_sections import markdown_blocks

from gnd.model import load_model
from gnd.model_index import ModelIndex
from gnd.population import load_population

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "src/gnd/skills/gnd-ontology/references/host-replay.md"
EXTRACTION = Path(__file__).parent / "fixtures/extraction-feedback"


@pytest.fixture(scope="module")
def examples():
    namespace = {}
    for block in markdown_blocks(REFERENCE.read_text()):
        if block.kind == "fence" and block.info == "python":
            # Execute only the repository-owned, fixed-path host example.
            exec(compile(block.text, str(REFERENCE), "exec"), namespace)  # noqa: S102
    return namespace


def state(count, **overrides):
    inputs = [(f"paper-{i}", hashlib.sha256(str(i).encode()).hexdigest()) for i in range(12)]
    return {
        "inputs": inputs, "completed": inputs[:count], "recorded_digest": "revision-A",
        "model_digest": "revision-A", "reviewed_count": 0, "pending": False,
        "shared_players": False, "excess_entities": False, "excess_reviewed": False, **overrides,
    }


@pytest.mark.parametrize(("count", "overrides", "decision"), [
    (9, {}, "grow"), (10, {}, "review"), (11, {}, "incomplete"),
    (3, {"shared_players": True}, "review"), (4, {"excess_entities": True}, "review"),
    (4, {"pending": True}, "review"), (3, {"interval": 3}, "review"),
    (8, {"model_digest": "other"}, "reconcile"),
    (12, {"reviewed_count": 10}, "review"), (12, {"reviewed_count": 12}, "verify"),
    (5, {"inputs": state(5)["completed"]}, "review"),
    (4, {"reviewed_count": 3, "excess_entities": True, "excess_reviewed": True}, "grow"),
    (5, {"reviewed_count": 3, "excess_entities": True}, "review"),
])
def test_document_round_boundaries(examples, count, overrides, decision):
    evidence = state(count, **overrides)
    expected = evidence["inputs"][count] if decision == "grow" else None
    assert examples["next_round"](**evidence) == (decision, expected)


@pytest.mark.parametrize("result_digest", ["revision-A", "applied-revision"])
def test_reviewed_keep_or_apply_resumes_once(examples, result_digest):
    step = examples["next_round"]
    pending = state(10, pending=True)
    assert step(**pending) == ("review", None)  # owner declined apply
    reviewed = state(10, reviewed_count=10, model_digest=result_digest, recorded_digest=result_digest)
    expected = ("grow", reviewed["inputs"][10])
    assert step(**reviewed) == expected
    assert step(**reviewed) == expected
    reviewed["completed"].append(expected[1])
    assert step(**reviewed) == ("grow", reviewed["inputs"][11])
    reviewed["completed"][0] = ("renamed", reviewed["inputs"][0][1])
    assert step(**reviewed) == ("reconcile", None)


def test_distinct_training_support_and_empty_measurement(examples):
    counts = examples["reuse_counts"]
    options = {"training_digests": {"a", "b"}, "held_out_digest": "c"}
    rows = {"shared": [1, 2], "new": [3], "supported_seed": [4]}
    support = {"shared": ["a", "a", "b"], "single": ["a", "a"], "supported_seed": ["b"]}
    assert counts(["shared", "single", "new"], support, rows, **options) == ((1, 3), (3, 4))
    assert counts([], {}, {}, **options) == ((0, 0), (0, 0))
    with pytest.raises(ValueError, match="occurred in training"):
        counts([], {}, {}, training_digests={"c"}, held_out_digest="c")


def test_verify_population_from_disjoint_document(examples, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    model = Path("model.orm.yaml")
    model.write_bytes((EXTRACTION / model).read_bytes())
    digest = hashlib.sha256(model.read_bytes()).hexdigest()
    assert run_main(["extract", str(model), "--out", "bundle"]).returncode == 0
    document = Path("held-out.txt")
    document.write_text("Orion reported MAE 7.\n")
    source_digest = hashlib.sha256(document.read_bytes()).hexdigest()
    pop = json.loads((EXTRACTION / "extracted.population.json").read_bytes())
    pop["facts"]["run_metric_value"] = [{"run": "Orion", "metric": "MAE", "value": 7}]
    output = Path("extracted.population.json")
    output.write_text(json.dumps(pop))
    sidecar = json.loads((EXTRACTION / "extracted.population.extraction.json").read_bytes())
    sidecar.update(document=document.name, document_sha256=source_digest,
                   population_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                   feedback={"unplaced": [], "stretched": []})
    output.with_suffix(".extraction.json").write_text(json.dumps(sidecar))
    result = run_main(["verify", str(model), str(output), "--artifacts", "bundle", "--format", "json"])
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert hashlib.sha256(model.read_bytes()).hexdigest() == digest
    training = {d["sha256"] for d in load_model(model).source["documents"]}
    assert examples["reuse_counts"](["run_metric_value"], {"run_metric_value": training}, pop["facts"],
                                    training_digests=training, held_out_digest=source_digest) == ((0, 1), (1, 1))

def test_authored_computed_claim_is_checked_against_premises():
    case = ROOT / ".gnd-planning/milestones/source-to-theory/corpus/a"
    model = load_model(case / "model.yaml")
    fact = ModelIndex.for_model(model).fact_type("scheduled")
    assert fact["derivation_rule"]
    population = load_population(case / "population.yaml", model=model)
    assert population.facts["scheduled"]
    checked = run_main(["check", "model.yaml", "population.yaml", "--format", "json"], cwd=case)
    assert checked.returncode == 0
    assert any(row["derivation_ref"] == "derivation:scheduled" and row["verdict"] == "pass"
               for row in json.loads(checked.stdout)["derivations"])


def test_growth_samples_are_located_rows_in_the_authored_model():
    case = ROOT / "tests/fixtures/unattended-model-growth/ug3"
    model = case / "models/span-sample.orm.yaml"
    fact = ModelIndex.for_model(load_model(model)).fact_type("order_placed_by_customer")
    located = fact["provenance"]["sample_spans"]
    assert {entry["row"] for entry in located} == set(range(len(fact["sample_population"])))
    assert len({entry["span"]["document_sha256"] for entry in located}) == 2
    checked = run_main(["validate", str(model), "--require-documents",
                        "--document", str(case / "documents/ledger.txt"),
                        "--document", str(case / "documents/annex.txt")])
    assert checked.returncode == 0, checked.stderr
