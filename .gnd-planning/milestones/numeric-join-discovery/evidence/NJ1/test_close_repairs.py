"""Regression witnesses from NJ1 close review, using development inputs only."""

import signal
from unittest.mock import patch

import pytest
from calibrate import RSS_LIMIT, WALL_NS, grade
from test_shipping_scorer import Experiment

from gnd.discover import numeric_join
from gnd.discover.numeric_search import search


def test_distinct_witnesses_per_threshold():
    exp = Experiment()
    exp.wins("S1")
    below, above = exp.freeze["boundaries"]
    discarded = above["id"]
    for field in ("id", "input_sha256", "certificate_sha256", "seed", "replay_seed"):
        above[field] = below[field]
    del exp.freeze["routes"][discarded], exp.certs[discarded]
    exp.records = {k: v for k, v in exp.records.items() if k[0] != discarded}
    exp.rebind()
    assert exp.score()["decision"] == "experiment-incomplete"


@pytest.mark.parametrize("method", ["enumerate", "reduce"])
def test_cooperative_cutoff_discards_unproved_optimum(method):
    rows = [(i, i, i) for i in (2, 3, 4)]
    result = search(rows, method=method, max_candidates=1)
    assert not result.complete and result.coefficients is None


def test_forced_timeout_preserves_direct_comparisons():
    from evaluation_manifest import binding
    from worker import run

    left = [{"k": i, "y": i * 10} for i in range(3)]
    right = [{"k": i, "paid": i * 10} for i in range(3)]
    data = {"predictors": ["paid"], "left": left, "right": right, "replay": {}}
    with patch.object(numeric_join, "search", side_effect=TimeoutError):
        result = run(data, binding(data), "policy")
    assert not result["sparse"]["complete"] and result["sparse"]["coefficients"] is None
    assert result["direct"] == [(0, "="), (0, "<="), (0, ">=")]
    assert result["replay"] == [["training", [["pass", 3, []]] * 3]]


@pytest.mark.parametrize("status", ["wall", "memory"])
def test_impossible_cap_cannot_censor_aa(status):
    rows = [
        {"pair": i, "lane": l, "status": "complete", "wall_ns": 1, "peak_bytes": 1, "exit": 0}
        for i in range(5)
        for l in "AB"
    ]
    rows[-1]["status"] = status
    assert grade(rows, False)["status"] == "invalid"
    rows[-1].update(
        exit=-signal.SIGKILL,
        monitor_stop=status,
        peak_bytes=RSS_LIMIT + 1 if status == "memory" else 1,
        wall_ns=WALL_NS + 1 if status == "wall" else 1,
    )
    assert grade(rows, False)["status"] == "unavailable"


def authorize(exp, registry):
    from evaluation_manifest import HERE, binding, sha
    from evaluation_registry import registry_id

    for field, filename in (
        ("scorer_sha256", "shipping_scorer.py"),
        ("registry_code_sha256", "evaluation_registry.py"),
        ("fixture_generator_sha256", "fixtures.py"),
        ("generator_sha256", "evaluation_manifest.py"),
    ):
        exp.manifest[field] = sha((HERE / filename).read_bytes())
    exp.manifest["measurement_setup_sha256"] = binding("synthetic calibrated monitor")
    exp.freeze["measurement_setup_sha256"] = exp.manifest["measurement_setup_sha256"]
    exp.manifest["registry_id"] = registry_id(registry)
    manifest_id = binding(exp.manifest)
    owner = {
        "decision": "approved",
        "approved_manifest": manifest_id,
        "caps": exp.manifest["caps"],
        "approved_cells": exp.manifest["nominated_cells"],
    }
    exp.freeze.update(approved_manifest=manifest_id, owner_signoff_sha256=binding(owner))
    exp.rebind()
    return owner


def test_veto_seals_seeds_and_exact_observations(tmp_path):
    from evaluation_manifest import binding
    from evaluation_registry import initialize
    from shipping_scorer import reserve, score
    from test_shipping_scorer import TINY

    registry = tmp_path / "registry.db"
    initialize(registry)
    e = Experiment()
    e.wins()
    owner = authorize(e, registry)

    def result():
        return score(e.manifest, e.certs, e.freeze, e.records.values(), registry=registry)

    assert result()["decision"] == "experiment-incomplete"
    reserve(e.manifest, e.freeze, owner, registry=registry)
    a = e.records[TINY, 0, "candidate", "original"]["answer"]
    a["support"] += 1
    veto = result()
    assert veto["decision"] == "solver-free" and veto["candidate_veto"]
    assert result() == veto
    a["support"] -= 1
    assert result()["decision"] == "experiment-incomplete"
    e.freeze["policies"]["candidate"] = binding("replacement")
    for row in e.records.values():
        if row["policy"] == "candidate":
            row["policy_sha256"] = e.freeze["policies"]["candidate"]
    e.rebind()
    with pytest.raises(ValueError, match="already reserved"):
        reserve(e.manifest, e.freeze, owner, registry=registry)
    assert result()["decision"] == "experiment-incomplete"
    overlap = Experiment("fresh-population")
    overlap.manifest["replicas"][0]["seed"] = e.manifest["replicas"][0]["replay_seed"]
    new_owner = authorize(overlap, registry)
    with pytest.raises(ValueError, match="already reserved"):
        reserve(overlap.manifest, overlap.freeze, new_owner, registry=registry)
    other = tmp_path / "replacement.db"
    initialize(other)
    with pytest.raises(ValueError, match="differs from signed"):
        reserve(e.manifest, e.freeze, owner, registry=other)


def test_invalid_evidence_recovery_cannot_omit_history(tmp_path):
    from evaluation_manifest import binding
    from evaluation_registry import initialize, invalid_history, transaction
    from shipping_scorer import reserve, score

    registry = tmp_path / "registry.db"
    initialize(registry)
    first = Experiment()
    reserve(first.manifest, first.freeze, authorize(first, registry), registry=registry)
    assert score(first.manifest, first.certs, first.freeze, [], registry=registry)["invalid"]
    fresh = Experiment("disjoint")
    fresh.wins()
    owner = authorize(fresh, registry)
    with pytest.raises(ValueError, match="repair receipts"):
        reserve(fresh.manifest, fresh.freeze, owner, registry=registry)
    with transaction(registry) as (db, _):
        (old,) = invalid_history(db)
    fresh.freeze["repairs"] = {
        binding(old): {k: binding(k) for k in ("repair", "regression", "reproducer", "refreeze")}
    }
    fresh.rebind()
    reserve(fresh.manifest, fresh.freeze, owner, registry=registry)
    assert (
        score(fresh.manifest, fresh.certs, fresh.freeze, fresh.records.values(), registry=registry)[
            "decision"
        ]
        == "ship-frozen-route"
    )


def test_r5_import_gap_is_bound_and_run_from_archive(tmp_path, monkeypatch):
    import json
    import subprocess
    import zipfile
    from pathlib import Path

    import frozen_runtime as runtime

    src = runtime.HERE / "runtime-04"
    descriptor = json.loads((src / "runtime.json").read_bytes())
    monkeypatch.setattr(runtime, "host", lambda: descriptor["host"])
    tree = tmp_path / "pkg"
    _, cmd = runtime.stage(src, tree)
    module = "gnd/model_verbalization.py"
    with zipfile.ZipFile(src / "runtime.zip") as archive:
        assert (tree / module).read_bytes() == archive.read(module)
    # Import the exact worker using its isolated sys.path and inspect the transitive lookup.
    probe = cmd[: cmd.index("-c")] + [
        "-c",
        "import sys;sys.path.insert(0,sys.argv[1]);import worker;print(sys.modules['gnd.model_verbalization'].__file__)",
        str(tree),
    ]
    assert Path(subprocess.check_output(probe, text=True).strip()) == tree / module
    altered = tmp_path / "different"
    altered.mkdir()
    (altered / "runtime.json").write_text(json.dumps(descriptor))
    with zipfile.ZipFile(altered / "runtime.zip", "w") as z:
        z.writestr(module, b"# different code")
    with pytest.raises(ValueError, match="differs from the freeze"):
        runtime.stage(altered, tmp_path / "other-tree")


@pytest.mark.parametrize("method", ["reduce", "enumerate"])
def test_large_integer_rank_deficiency_and_inconsistency(method):
    n = 2**53 + 1
    assert search([(n, n, 2 * n), (2 * n, 2 * n, 4 * n)], method=method).coefficients == (0, 2)
    assert search([(n, 1), (n + 1, 1)], method=method).coefficients is None


def test_swapping_equal_value_sets_warns_on_both_changed_keys():
    from evaluation_manifest import binding
    from worker import run

    left = [{"k": k, "y": y} for k, y in enumerate([10, 20, 30])]
    right = [{"k": k, "amount": row["y"]} for k, row in enumerate(left)]
    swapped = [dict(r) for r in right]
    swapped[0]["amount"], swapped[1]["amount"] = swapped[1]["amount"], swapped[0]["amount"]
    from worker import population

    case = {
        "left": left,
        "right": right,
        "predictors": ["amount"],
        "replay": {"swapped": population(left, swapped)},
    }
    answer = run(case, binding(case), "policy")
    assert answer["sparse"]["coefficients"] == (1,)
    assert answer["replay"][0][1][0] == ["pass", 3, []]
    verdict, count, keys = answer["replay"][1][1][0]
    assert verdict == "warning" and count == 3 and set(keys) == {0, 1}
    renamed = {
        "left": left,
        "right": [{"k": r["k"], "paid_total": r["amount"]} for r in reversed(right)],
        "predictors": ["paid_total"],
        "replay": {},
    }
    other = run(renamed, binding(renamed), "policy")
    assert (other["support"], other["direct"], other["sparse"]["coefficients"]) == (
        answer["support"],
        answer["direct"],
        (1,),
    )


def test_enumerated_control_ranks_checked_off_clock():
    from evaluation_manifest import input_bytes, sha
    from fixtures import add_replay, fixture
    from report import audit_fixture

    spec = {
        "id": "development",
        "shape": "inconsistent",
        "keys": 8,
        "width": 2,
        "seed": 123,
        "replay_seed": 124,
    }
    data, cert = fixture("inconsistent", 2, 8, 123)
    add_replay(data, cert, 124)
    spec["input_sha256"] = sha(input_bytes(data))
    assert (cert["rank"], cert["augmented_rank"]) == (2, 3)
    audit_fixture(spec, cert)
    with pytest.raises(ValueError, match="certificate mismatch"):
        audit_fixture(spec, dict(cert, augmented_rank=2))


def test_changed_setup_or_widened_signoff_cannot_open_evaluation(tmp_path):
    from evaluation_manifest import binding
    from evaluation_registry import initialize
    from shipping_scorer import reserve

    registry = tmp_path / "registry.db"
    initialize(registry)
    e = Experiment()
    owner = authorize(e, registry)
    e.freeze["measurement_setup_sha256"] = binding("other timer")
    with pytest.raises(ValueError, match="measurement setup"):
        reserve(e.manifest, e.freeze, owner, registry=registry)
    e.freeze["measurement_setup_sha256"] = e.manifest["measurement_setup_sha256"]
    owner["approved_cells"] = ["S1"]
    e.freeze["owner_signoff_sha256"] = binding(owner)
    with pytest.raises(ValueError, match="outside owner signoff"):
        reserve(e.manifest, e.freeze, owner, registry=registry)


def test_inflight_experiment_cannot_bypass_recovery(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    from evaluation_registry import initialize
    from shipping_scorer import reserve

    registry = tmp_path / "registry.db"
    initialize(registry)
    experiments = [Experiment("first"), Experiment("second")]
    inputs = [(e, authorize(e, registry)) for e in experiments]

    def begin(pair):
        exp, owner = pair
        try:
            reserve(exp.manifest, exp.freeze, owner, registry=registry)
        except ValueError as exc:
            assert "outstanding" in str(exc)
            return False
        return True

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(begin, inputs)) == [False, True]


def test_registered_cli_receives_and_seals_the_real_evidence_format(tmp_path):
    import json
    import shutil
    import subprocess
    import sys

    from evaluation_manifest import HERE, canonical
    from evaluation_registry import initialize

    for module in (
        "evaluation_registry.py",
        "evaluation_manifest.py",
        "shipping_scorer.py",
        "fixtures.py",
    ):
        shutil.copyfile(HERE / module, tmp_path / module)
    registry = tmp_path / "evaluation-registry.sqlite3"
    initialize(registry)
    e = Experiment()
    e.wins()
    owner = authorize(e, registry)
    for name, value in (
        ("manifest", e.manifest),
        ("freeze", e.freeze),
        ("owner", owner),
        ("certificates", e.certs),
    ):
        (tmp_path / name).write_bytes(canonical(value))
    attempts = tmp_path / "attempts.jsonl"
    attempts.write_text("".join(json.dumps(r) + "\n" for r in e.records.values()))
    cli = [sys.executable, str(tmp_path / "shipping_scorer.py")]
    grade = [*cli, "score", "manifest", "freeze", "certificates", "attempts.jsonl"]
    premature = subprocess.run(grade, cwd=tmp_path, capture_output=True, check=False)
    assert premature.returncode == 2 and json.loads(premature.stdout)["invalid"]
    subprocess.run(
        [*cli, "reserve", "manifest", "freeze", "owner"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    assert (
        json.loads(subprocess.check_output(grade, cwd=tmp_path))["decision"] == "ship-frozen-route"
    )
    attempts.write_text("")
    after = subprocess.run(grade, cwd=tmp_path, capture_output=True, check=False)
    assert (
        after.returncode == 2
        and "observations differ from the sealed evaluation" in json.loads(after.stdout)["invalid"]
    )


def test_failed_calibration_draft_cannot_be_reserved_even_with_an_owner_receipt(tmp_path):
    from evaluation_registry import initialize
    from shipping_scorer import reserve, score

    registry = tmp_path / "registry.db"
    initialize(registry)
    e = Experiment()
    e.wins()
    e.manifest.update(status="blocked-on-calibration", calibration_gate="failed")
    owner = authorize(e, registry)
    with pytest.raises(ValueError, match="passing calibration gate"):
        reserve(e.manifest, e.freeze, owner, registry=registry)
    decision = score(e.manifest, e.certs, e.freeze, e.records.values(), registry=registry)
    assert decision["decision"] == "experiment-incomplete"


def test_short_refusal_inputs_vary_with_seed_and_keep_both_matching_keys():
    from evaluation_manifest import coordinates, input_bytes, materialize

    row = next(r for r in coordinates() if r["shape"] == "insufficient-support")
    populations = set()
    for seed in range(32):
        data, cert = materialize(dict(row, seed=seed, replay_seed=seed + 100))
        assert cert == {"reason": "insufficient-support", "proposals": []}
        left = {f["k"] for f in data["left"]}
        assert len(left) == 2 and left == {f["k"] for f in data["right"]}
        populations.add(input_bytes(data))
    assert len(populations) == 32
