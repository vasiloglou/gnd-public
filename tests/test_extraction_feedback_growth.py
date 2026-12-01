"""Replay the next host round from verified extraction observations (GF2 T5)."""
from __future__ import annotations

import json
import shutil
from copy import deepcopy
from pathlib import Path

import pytest
from ruamel.yaml import YAML
from support.cli_runner import run_main
from test_evolve_additive_policy import _element, _op, _proposal

from gnd.anchors import canonical_document_text
from gnd.artifacts import canonical_json_bytes, sha256_hex
from gnd.evolve import canonical_sha256

FIXTURE = Path(__file__).parent / "fixtures" / "extraction-feedback"
MODEL = "model.orm.yaml"
POPULATION = "extracted.population.json"
SIDECAR = "extracted.population.extraction.json"
EXPECTED = json.loads((FIXTURE / "expected.json").read_bytes())


def _read(work, name):
    return json.loads((work / name).read_bytes())


def _digest(work, name):
    return sha256_hex((work / name).read_bytes())


def _run(work, *args):
    result = run_main(args, cwd=work)
    assert result.returncode == 0, (result.stderr, result.stdout)
    return result.stdout


def _host_handoff(work):
    """Replay the frozen host's choices, considering only records actually received."""
    sidecar = _read(work, SIDECAR)
    decisions = _read(work, "host-decisions.json")
    trace = {"sidecar_sha256": _digest(work, SIDECAR), "observations": []}
    ops = []
    for kind, entries in sidecar["feedback"].items():
        for observation in entries:
            key = observation["id"]
            decision = decisions[key]
            span = observation["span"]
            entry = {"observation_id": key, "span": span}
            trace["observations"].append(entry)
            if kind == "stretched":
                entry["row"] = {k: observation[k] for k in ("fact_type", "row_index", "row_sha256")}
                entry["row"]["population_sha256"] = sidecar["population_sha256"]
            if "deferred" in decision:
                entry["deferred"] = decision["deferred"]
                continue
            after = dict(decision["declaration"], provenance={
                "spans": [span], "sample_spans": [{"row": 0, "span": span}],
            })
            operation = _op("add", _element("fact_types", after["id"]), after=after,
                            operation_id=decision["operation_id"])
            ops.append(operation)
            entry.update(operation_id=operation.operation_id, fact_type=after["id"],
                         after_sha256=operation.after_sha256)
    if ops:
        proposal = _proposal((work / MODEL).read_text(), tuple(ops), proposal_id="atlas-growth")
        (work / "proposal.json").write_text(proposal.model_dump_json(indent=2))
        trace.update(proposal_id=proposal.proposal_id, proposal_file_sha256=_digest(work, "proposal.json"))
        (work / "candidate.orm.yaml").write_text(proposal.candidate_model.text)
        _run(work, "validate", "candidate.orm.yaml", "--document", "document.txt")
        _run(work, "evolve", "preview", MODEL, "proposal.json", "--workspace", ".", "--records", "records",
             "--out", "preview.json", "--policy", "additive", "--populated", "run_metric_value",
             "--sample-document", "document.txt")
    (work / "trace.json").write_text(json.dumps(trace))


def _audit(work, trace, case):
    sidecar = _read(work, SIDECAR)
    assert trace["sidecar_sha256"] == _digest(work, SIDECAR)
    observations = {o["id"]: o for group in sidecar["feedback"].values() for o in group}
    source = (work / "document.txt").read_bytes()
    text = canonical_document_text(source)
    traced = trace["observations"]
    assert {entry["observation_id"] for entry in traced} == observations.keys()
    assert len(traced) == len(observations)
    selected = [entry for entry in traced if "operation_id" in entry]
    assert sorted(entry["operation_id"] for entry in selected) == sorted(case["operations"])
    for entry in traced:
        observation = observations[entry["observation_id"]]
        span = entry["span"]
        assert span == observation["span"]
        assert span["document_sha256"] == sha256_hex(source)
        excerpt = text[span["start"]:span["end"]]
        assert excerpt == EXPECTED["claims"][observation["id"]]
        assert sha256_hex(excerpt.encode()) == span["excerpt_sha256"]
        if "row_index" in observation:
            row = entry["row"]
            assert row["population_sha256"] == _digest(work, POPULATION)
            for key in ("fact_type", "row_index", "row_sha256"):
                assert row[key] == observation[key]
            original = _read(work, POPULATION)["facts"][row["fact_type"]][row["row_index"]]
            assert original == {"run": "Atlas", "metric": "MAE on Delta", "value": 3}
            assert sha256_hex(canonical_json_bytes(original, exact_numbers=True)) == row["row_sha256"]
        else:
            assert "row" not in entry
    deferred = [entry for entry in traced if "deferred" in entry]
    assert [entry["observation_id"] for entry in deferred] == ["u-optimizer"]
    if not selected:
        assert "proposal_id" not in trace
        assert not (work / "proposal.json").exists() and not (work / "preview.json").exists()
        return

    preview = _read(work, "preview.json")
    proposal = _read(work, "proposal.json")
    assert preview["policy_issues"] == []
    assert preview["proposal"] == proposal
    assert trace["proposal_id"] == proposal["proposal_id"]
    assert trace["proposal_file_sha256"] == _digest(work, "proposal.json")
    assert preview["candidate_model"]["sha256"] == _digest(work, "candidate.orm.yaml")
    candidate = YAML(typ="safe").load(preview["candidate_model"]["text"])
    facts = {f["id"]: f for f in candidate["fact_types"]}
    ops = {op["operation_id"]: op for op in proposal["operations"]}
    assert list(ops) == case["operations"]
    assert facts.keys() == {"run_metric_value", *(entry["fact_type"] for entry in selected)}
    samples = {
        "u-compute": {"run": "Atlas", "count": 8},
        "s-dataset": {"run": "Atlas", "dataset": "Delta", "metric": "MAE", "value": 3},
    }
    for entry in selected:
        op = ops[entry["operation_id"]]
        after = op["after"]
        assert op["kind"] == "add"
        assert entry["fact_type"] == op["locator"]["element_id"]
        assert facts[entry["fact_type"]] == after
        assert entry["after_sha256"] == op["after_sha256"] == canonical_sha256(after)
        assert after["provenance"]["spans"] == [entry["span"]], "wrong declaration span"
        assert after["provenance"]["sample_spans"] == [{"row": 0, "span": entry["span"]}]
        assert after["sample_population"] == [samples[entry["observation_id"]]]


@pytest.mark.parametrize("case", EXPECTED["replays"], ids=["both", "without-compute", "without-stretched", "deferred-only"])
def test_verified_feedback_drives_independent_additions(tmp_path, case):
    shutil.copytree(FIXTURE, tmp_path, dirs_exist_ok=True)
    sidecar = _read(tmp_path, SIDECAR)
    for key, entries in sidecar["feedback"].items():
        sidecar["feedback"][key] = [entry for entry in entries if entry["id"] not in case["withhold"]]
    if case["withhold"]:
        (tmp_path / SIDECAR).write_text(json.dumps(sidecar))
    _run(tmp_path, "extract", MODEL, "--out", "bundle")
    result = json.loads(_run(tmp_path, "verify", MODEL, POPULATION, "--artifacts", "bundle", "--format", "json"))
    unplaced, stretched = case["counts"]
    assert result["extraction"]["feedback"] == {
        "status": "recorded", "unplaced_claims": unplaced, "stretched_rows": stretched,
    }
    _host_handoff(tmp_path)
    trace = _read(tmp_path, "trace.json")
    _audit(tmp_path, trace, case)
    if not case["withhold"]:
        swapped = deepcopy(trace)
        selected = [entry for entry in swapped["observations"] if "operation_id" in entry]
        for key in ("operation_id", "fact_type", "after_sha256"):
            selected[0][key], selected[1][key] = selected[1][key], selected[0][key]
        with pytest.raises(AssertionError, match="wrong declaration span"):
            _audit(tmp_path, swapped, case)
    for name in (MODEL, POPULATION, "document.txt"):
        assert (tmp_path / name).read_bytes() == (FIXTURE / name).read_bytes()
