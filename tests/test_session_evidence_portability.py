"""Compare raw portable-v1 session evidence while varying one input at a time."""

import hashlib
import json
import mimetypes
import re
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest
from support.rf1_pins import evidence_tree
from test_rf1_session_pins import BUILDERS, run_main

from gnd import declared_adapter
from gnd.exp import session, session_runtime

MATRIX = Path(__file__).parent / "fixtures/session-portability/portable-v1-coordinates.json"


def digest_coordinates(files):
    """Keep nulls and array positions, including maps of named digests."""
    result = {}

    def visit(value, path, digest=False):
        if isinstance(value, dict):
            for key, item in value.items():
                visit(item, (*path, key), digest or key.endswith("sha256"))
        elif isinstance(value, list):
            for index, item in enumerate(value):
                visit(item, (*path, index), digest)
        elif digest or isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value):
            result[path] = value

    for leaf, raw in files.items():
        if leaf.endswith(".json"):
            visit(json.loads(raw), (leaf,))
    return result


def differences(left, right):
    assert left.keys() == right.keys(), left.keys() ^ right.keys()
    return {path for path in left if left[path] != right[path]}


def measure(version, tmp_path, monkeypatch):
    # The fixture includes the external command, its state and its policy.
    # Rebuild each trial from the same pristine tree at the same absolute path.
    work = tmp_path / "work"
    work.mkdir()
    built = BUILDERS[version](work, monkeypatch)
    relative = built.root.relative_to(work)
    contract = built.root / "session.contract.json"
    content = json.loads(contract.read_bytes())
    content["prompt_format"] = "portable-v1"
    contract.write_text(json.dumps(content, sort_keys=True))
    (built.root / "candidate" / "portable.txt").write_bytes(b"a")
    seed = tmp_path / "seed"
    work.rename(seed)
    return {
        trial: run_trial(trial, work, seed, relative, built, monkeypatch)
        for trial in ("baseline", "root", "host", "extension", "contract", "candidate", "clock")
    }


def run_trial(trial, work, seed, relative, built, monkeypatch):
    invoke = declared_adapter.invoke_declared_adapter
    shutil.copytree(seed, work)
    root = work / relative
    if trial == "root":
        root = _relocate(root, work)
    if trial == "contract":
        with (root / "session.contract.json").open("ab") as stream:
            stream.write(b" ")
    candidate = root / "candidate" / "portable.txt"
    if trial == "candidate":
        candidate.write_bytes(b"b")
    if trial == "extension":
        candidate.rename(candidate.with_suffix(".bin"))

    tick = 2.0 if trial == "clock" else 1.0
    start = 10.0
    clock = SimpleNamespace(monotonic=lambda: start)

    async def observed_invocation(*args, **kwargs):
        nonlocal start
        actual = await invoke(*args, **kwargs)
        before = start
        start += tick
        return actual.model_copy(update={"started_monotonic": before, "ended_monotonic": start})

    def media(path, *, strict):
        if Path(path).suffix == ".txt":
            return ("text/x-alternate" if trial == "host" else "text/plain", None)
        return "application/octet-stream", None

    with monkeypatch.context() as patch:
        patch.setattr(session, "time", clock)
        patch.setattr(session_runtime, "time", clock)
        patch.setattr(declared_adapter, "invoke_declared_adapter", observed_invocation)
        patch.setattr(mimetypes, "guess_type", media)
        argv = [str(root) if v == str(built.root) else v for v in built.argv]
        result = run_main(argv, cwd=work)
    assert result.returncode == 0, (result.stdout, result.stderr)
    files = evidence_tree(root / "runs/run-0001")
    work.rename(work.parent / trial)
    return result.returncode, files


def _relocate(root, work):
    parent = work / "relocated"
    parent.mkdir()
    return root.rename(parent / root.name)


@pytest.mark.parametrize("version", [6, 7, 8])
def test_portable_evidence_factors(version, tmp_path, monkeypatch):
    outputs = measure(version, tmp_path, monkeypatch)
    exit_code, baseline = outputs["baseline"]
    expected = digest_coordinates(baseline)
    assert all(code == exit_code for code, _ in outputs.values())
    assert outputs["root"][1] == baseline
    matrix = json.loads(MATRIX.read_bytes())[str(version)]
    assert set(baseline) == set(matrix["leaves"])
    coordinates = {tuple(row["path"]): row["changes"] for row in matrix["coordinates"]}
    assert expected.keys() == coordinates.keys()
    assert not differences(expected, digest_coordinates(outputs["root"][1]))
    launch = "launches/0001.json"
    for trial in ("host", "candidate", "clock", "contract"):
        changed = differences(expected, digest_coordinates(outputs[trial][1]))
        assert changed == {path for path, factors in coordinates.items() if trial in factors}
        assert changed, trial
        if trial in ("host", "candidate"):
            assert (launch, "candidate_inventory_sha256") in changed
            assert (launch, "candidate_sha256") in changed
        if trial == "contract":
            for key in ("contract_sha256", "base_prompt_sha256", "controller_prompt_sha256", "effective_prompt_sha256"):
                assert (launch, key) in changed
        if trial == "clock":
            assert (launch, "candidate_sha256") not in changed
            assert any(path[-1] == "best_attempt_manifest_sha256" for path in changed)
    renamed_fields = digest_coordinates(outputs["extension"][1])
    assert differences(expected, renamed_fields) == {path for path, factors in coordinates.items() if "extension" in factors}
    renamed = json.loads(outputs["extension"][1][launch])
    original = json.loads(baseline[launch])
    assert renamed["candidate_sha256"] != original["candidate_sha256"]
    for record, suffix, media_type in ((original, ".txt", "text/plain"), (renamed, ".bin", "application/octet-stream")):
        entry = next(f for f in record["candidate_inventory"]["files"] if f["path"] == "portable" + suffix)
        assert entry["media_type"] == media_type
        assert entry["sha256"] == hashlib.sha256(b"a").hexdigest()

def test_comparison_detects_absent_and_null():
    raw = {"launches/0001.json": b'{"feedback_sha256":null}'}
    removed = {"launches/0001.json": b'{}'}
    expected = digest_coordinates(raw)
    with pytest.raises(AssertionError):
        differences(expected, digest_coordinates(removed))
    observed = set(digest_coordinates(removed))
    pinned = json.loads(MATRIX.read_bytes())["6"]["coordinates"]
    assert ("launches/0001.json", "feedback_sha256") in {tuple(row["path"]) for row in pinned} - observed
