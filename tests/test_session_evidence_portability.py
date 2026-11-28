"""Compare raw portable-v1 session evidence while varying one input at a time."""

import hashlib
import json
import mimetypes
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest
from support.rf1_pins import evidence_tree
from test_rf1_session_pins import BUILDERS, run_main

from gnd import declared_adapter
from gnd.exp import session, session_runtime

MATRIX = Path(__file__).parent / "fixtures/session-portability/portable-v1-coordinates.json"


def coordinates(files):
    """Observe each raw leaf, JSON container and typed scalar without normalization."""
    observed = {}

    def visit(value, path):
        # Container tags keep empty arrays, objects, and null distinguishable.
        if isinstance(value, dict):
            observed[path] = "object"
            for key, item in value.items():
                visit(item, (*path, key))
        elif isinstance(value, list):
            observed[path] = "array"
            for index, item in enumerate(value):
                visit(item, (*path, index))
        else:
            observed[path] = ("scalar", type(value).__name__, value)

    for leaf, raw in files.items():
        observed[("raw", leaf)] = hashlib.sha256(raw).hexdigest()
        if leaf.endswith(".json"):
            visit(json.loads(raw), ("json", leaf))
    return observed


def changed_coordinates(left, right):
    return (left.keys() ^ right.keys()) | {p for p in left.keys() & right.keys() if left[p] != right[p]}


def roster_digest(observed):
    # JSON array encoding preserves the distinction between a key "0" and index 0.
    names = sorted(json.dumps(path, ensure_ascii=True) for path in observed)
    return hashlib.sha256("\n".join(names).encode()).hexdigest()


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
    expected = coordinates(baseline)
    assert all(code == exit_code for code, _ in outputs.values())
    assert outputs["root"][1] == baseline
    matrix = json.loads(MATRIX.read_bytes())[str(version)]
    assert roster_digest(expected) == matrix["coordinate_roster_sha256"]
    launch = "launches/0001.json"
    for trial, (_, files) in outputs.items():
        if trial == "baseline":
            continue
        changed = changed_coordinates(expected, coordinates(files))
        pinned = {tuple(row["path"]) for row in matrix["changes"] if trial in row["factors"]}
        assert changed == pinned, (trial, changed ^ pinned)
        if trial in ("host", "candidate"):
            assert ("json", launch, "candidate_inventory_sha256") in changed
            assert ("json", launch, "candidate_sha256") in changed
        if trial == "contract":
            for key in ("contract_sha256", "base_prompt_sha256", "controller_prompt_sha256", "effective_prompt_sha256"):
                assert ("json", launch, key) in changed
        if trial == "clock":
            assert ("json", launch, "candidate_sha256") not in changed
            assert any(path[-1] == "best_attempt_manifest_sha256" for path in changed)
    renamed = json.loads(outputs["extension"][1][launch])
    original = json.loads(baseline[launch])
    assert renamed["candidate_sha256"] != original["candidate_sha256"]
    for record, suffix, media_type in ((original, ".txt", "text/plain"), (renamed, ".bin", "application/octet-stream")):
        entry = next(f for f in record["candidate_inventory"]["files"] if f["path"] == "portable" + suffix)
        assert entry["media_type"] == media_type
        assert entry["sha256"] == hashlib.sha256(b"a").hexdigest()

def test_comparison_detects_absence_and_opaque_values():
    source = {"attempt.json": b'{"scope_digest":null,"other":"sha256:abc","empty":[]}', "receipt": b"x"}
    baseline = coordinates(source)
    altered = coordinates({"attempt.json": b'{"other":"sha256:def","empty":{}}'})
    changed = changed_coordinates(baseline, altered)
    assert changed == {
        ("raw", "attempt.json"), ("raw", "receipt"), ("json", "attempt.json", "scope_digest"),
        ("json", "attempt.json", "empty"), ("json", "attempt.json", "other"),
    }
    assert roster_digest(baseline) != roster_digest(altered)
    assert changed_coordinates(coordinates({"r.json": b"true"}), coordinates({"r.json": b"1"}))
