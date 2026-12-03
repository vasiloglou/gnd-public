"""Compare raw versioned session evidence while varying one input at a time."""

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


def measure(version, tmp_path, monkeypatch, selector="portable-v1", trials=None):
    # The fixture includes the external command, its state and its policy.
    # Rebuild each trial from the same pristine tree at the same absolute path.
    # The retained coordinate matrix includes each of the four entries in the
    # v7/v8 adapter environment (PATH, TMPDIR, LANG and LC_ALL).
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setenv("LANG", "C")
    monkeypatch.setenv("LC_ALL", "C")
    work = tmp_path / "work"
    work.mkdir()
    built = BUILDERS[version](work, monkeypatch)
    relative = built.root.relative_to(work)
    contract = built.root / "session.contract.json"
    content = json.loads(contract.read_bytes())
    content["prompt_format"] = selector
    contract.write_text(json.dumps(content, sort_keys=True))
    (built.root / "candidate" / "portable.txt").write_bytes(b"a")
    seed = tmp_path / "seed"
    work.rename(seed)
    return {
        trial: run_trial(trial, work, seed, relative, built, monkeypatch)
        for trial in trials or ("baseline", "root", "host", "extension", "contract", "candidate", "clock")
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


@pytest.mark.parametrize("version", [6, 7, 8])
def test_v2_raw_evidence_repeats_across_root_and_registry(version, tmp_path, monkeypatch):
    outputs = measure(version, tmp_path, monkeypatch, "portable-v2")
    _, baseline = outputs["baseline"]
    assert baseline == outputs["root"][1] == outputs["host"][1]
    observed = coordinates(baseline)
    # The prior profile pins this population independently. The opt-in v6
    # terminal adds exactly three fields to its existing envelope.
    historical_roster = dict(observed)
    if version == 6:
        for field in ("contract_sha256", "walk_floors", "redaction"):
            del historical_roster[("json", "result.json", field)]
    assert roster_digest(historical_roster) == json.loads(MATRIX.read_bytes())[str(version)]["coordinate_roster_sha256"]
    retained_path = Path(__file__).resolve().parents[1] / (
        ".gnd-planning/milestones/input-and-evidence-portability/evidence/EP3/portable-v2-observations.json"
    )
    expected = json.loads(retained_path.read_bytes())[str(version)]
    assert roster_digest(observed) == expected["coordinate_roster_sha256"]
    for trial, (code, files) in outputs.items():
        changed = changed_coordinates(observed, coordinates(files))
        assert expected["trials"][trial] == {
            "exit": code,
            "changed_json_coordinates": sum(path[0] == "json" for path in changed),
            "changed_raw_leaves": sum(path[0] == "raw" for path in changed),
        }
    for trial in ("extension", "contract", "candidate", "clock"):
        if trial != "extension":
            assert baseline.keys() == outputs[trial][1].keys()
        assert baseline != outputs[trial][1], trial
    launch = json.loads(baseline["launches/0001.json"])
    terminal = json.loads(baseline["result.json"])
    assert terminal["contract_sha256"] == launch["contract_sha256"]
    for trial in ("candidate", "extension"):
        other = json.loads(outputs[trial][1]["launches/0001.json"])
        assert other["candidate_inventory_sha256"] != launch["candidate_inventory_sha256"]
    other = json.loads(outputs["contract"][1]["result.json"])
    assert other["contract_sha256"] != terminal["contract_sha256"]
    assert json.loads(outputs["clock"][1]["result.json"])["best_attempt_manifest_sha256"] != terminal["best_attempt_manifest_sha256"]


@pytest.mark.parametrize(("filename", "media"), [
    ("nested/X.CsV", "text/csv"), ("foo.JSON", "application/json"), ("README.md", "text/markdown"),
    ("a.b.py", "text/x-python"), ("data.tsv", "text/tab-separated-values"), ("file.TXT", "text/plain"),
    ("m.YAML", "application/yaml"), ("m.yml", "application/yaml"), ("a.unknown", "application/octet-stream"),
    (".yaml", "application/octet-stream"), ("NOTICE", "application/octet-stream"),
])
def test_v2_media_and_encoding_are_independent(filename, media):
    from gnd.exp.session_records import _classify

    assert _classify(filename, b"x", portable_media=True) == (media, "utf-8")
    assert _classify(filename, b"\xff", portable_media=True) == (media, None)


@pytest.mark.parametrize("selector", ["absolute-v1", "portable-v1", "portable-v2"])
@pytest.mark.parametrize("version", [6, 7, 8])
def test_retained_evidence_replays_after_relocation(version, selector, tmp_path, monkeypatch):
    from gnd.exp.close import _session_runs, _work_findings
    from gnd.exp.frontmatter import read_frontmatter, render_frontmatter
    from gnd.exp.session import case_payload_versions
    from gnd.exp.session_contract import read_session_contract
    from gnd.exp.session_store import SessionStore
    from gnd.exp.spec import read_spec

    measure(version, tmp_path, monkeypatch, selector, ("baseline",))
    original, = (tmp_path / "baseline").rglob("session.contract.json")
    root = tmp_path / "copied-experiment"
    shutil.copytree(original.parent, root)
    spec_path = root / "SPEC.md"
    fields, body = read_frontmatter(spec_path)
    fields["kind"] = "work"
    spec_path.write_text(render_frontmatter(fields, body))
    spec = read_spec(spec_path)
    path = root / original.name
    run, = _session_runs(root)[0]
    terminal = run.root / "result.json"
    retained = evidence_tree(run.root)
    # Old contracts reproduce their publishing registry. v2 must also replay on
    # a host that disagrees about every type in the same candidate.
    def registry(name, *, strict):
        if selector == "portable-v2":
            return "text/x-other", None
        return ("text/plain" if Path(name).suffix == ".txt" else "application/octet-stream"), None

    monkeypatch.setattr(mimetypes, "guess_type", registry)
    contract = read_session_contract(path, experiment_root=root, experiment_id=json.loads(path.read_bytes())["experiment_id"])
    store = SessionStore(run.root, run_id=run.root.name, contract_id=contract.experiment_id)
    with pytest.raises(ValueError, match="terminal"):
        store.read_resume_state(contract)
    def findings():
        return _work_findings(spec, spec_path)

    assert findings() == []
    assert evidence_tree(run.root) == retained
    if version == 6 and selector == "portable-v2":
        terminal_bytes = terminal.read_bytes()
        downgraded = json.loads(terminal_bytes)
        downgraded["schema_version"] = 3
        for field in ("contract_sha256", "walk_floors", "redaction"):
            del downgraded[field]
        terminal.write_text(json.dumps(downgraded))
        assert "contract-bound terminal" in str(findings())
        terminal.write_bytes(terminal_bytes)

    contract_bytes = path.read_bytes()
    relabeled = json.loads(contract_bytes)
    relabeled["prompt_format"] = "absolute-v1" if selector == "portable-v1" else "portable-v1"
    path.write_text(json.dumps(relabeled))
    assert "different session contract digest" in str(findings())
    path.unlink()
    assert findings()
    path.write_bytes(contract_bytes)

    best = json.loads(terminal.read_bytes())["best_attempt"]
    leaf, = (run.root / "attempts" / f"{best:04d}").rglob("portable.txt")
    original_bytes = leaf.read_bytes()
    leaf.write_bytes(b"changed")
    assert findings()
    leaf.write_bytes(original_bytes)
    assert findings() == []
    if version == 6 and selector != "portable-v2":
        # Historical v6 without a walk floor used an unbound terminal envelope.
        # Exercise its complete immutable attempt reader on a disposable copy.
        terminal.unlink()
        state = store.read_resume_state(contract, expected_payload_versions=case_payload_versions(contract, root))
        assert state.next_attempt_index > 1
