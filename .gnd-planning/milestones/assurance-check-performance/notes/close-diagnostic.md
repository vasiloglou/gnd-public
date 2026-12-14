# Close review follow-up · 2026-12-13

Under the owner's auto=true mandate, run one bounded offline diagnostic
for the panel's authenticated-cost concern and the remaining default work.
Keep the original section 11 gates, records and all timings unchanged.
No panel seat is being retried. No implementation changes.

Alternate revision order over four pairs per API, six warm checks each,
one fresh child per side. Use temporary source archives and the same
project interpreter, tool and fixture. Reject a wrong import root, Python
version, availability, sample count or full report hash for that revision.
Compare medians, paired differences and signs. This is secondary evidence on
a shared host and does not resolve causation. Include the measured rows
even when they contradict the main run.

Separately profile 30 current warm absent calls on each public route,
after a first call and a warm-up. Compare nested cumulative times within
each route. Never sum overlapping rows or compare profiled times directly
to wall time. Entries contain relative file, line, function, call count,
exclusive seconds and cumulative seconds. No new timing gate.

Run the following from the repository root using `uv run python -`. Save
stdout to `evidence/close-diagnostic.jsonl`. The first 16 rows are timings
and the last two are instrumented profiles.

```python
import cProfile
import io
import json
import os
import pstats
import subprocess
import sys
import tarfile
import tempfile
from importlib import resources
from pathlib import Path

base = Path(".gnd-planning/milestones/assurance-check-performance")
variants = (("81bb99a6", "AP0/reverified-baseline"), ("7a7b48a7", "AP2/candidate"))
sys.path.insert(0, "tools")
from measure_assurance_check import api, digest, validate_row

with tempfile.TemporaryDirectory() as tmp:
    roots, controls = {}, {}
    for rev, name in variants:
        root = Path(tmp) / rev
        root.mkdir()
        archive = subprocess.check_output(["git", "archive", rev, "src/gnd",
            "tests/support", "tools/measure_assurance_check.py"])
        with tarfile.open(fileobj=io.BytesIO(archive)) as members:
            members.extractall(root, filter="data")
        roots[rev] = root
        rows = (base / f"evidence/{name}.jsonl").read_text().splitlines()
        controls[rev] = {json.loads(s)["mode"]: json.loads(s)["report_sha256"] for s in rows}

    for pair in range(4):
        for route in ("direct", "session"):
            for rev, name in (reversed(variants) if pair % 2 else variants):
                root = roots[rev]
                new = rev == variants[1][0]
                cmd = [sys.executable, "tools/measure_assurance_check.py", "--route", route,
                       "--mode", "available", "--count", "6"]
                result = subprocess.check_output(cmd + (["--candidate"] if new else []),
                    cwd=root, env=dict(os.environ, PYTHONPATH=str(root / "src")))
                row = json.loads(result)
                validate_row(row, route, "available", 6, False, new)
                assert row["import_root"] == "src/gnd" and row["python"] == "3.14.7"
                assert row["report_sha256"] == controls[rev]["available"]
                print(json.dumps(dict(row, pair=pair, revision=rev)), flush=True)

example = resources.files("gnd") / "examples/approvals"
model = api.load_model(example / "model.orm.yaml")
pop = api.load_population(example / "state.pop.yaml", model=model)
session = api.EvaluationSession(model)
for route, run in (("direct", lambda: api.check(model, pop)),
                   ("session", lambda: session.check(pop))):
    expected = run()
    assert digest(expected) == controls["7a7b48a7"]["installed"] and run() == expected
    with cProfile.Profile() as profile:
        results = [run() for _ in range(30)]
    assert all(r == expected for r in results)
    stats = pstats.Stats(profile)
    entries = []
    home = Path("src/gnd").resolve()
    for (file, line, func), (_, count, own, cumulative, _) in stats.stats.items():
        file = Path(file)
        if file.is_relative_to(home) and func in {
            "check", "_call", "transaction", "reuse", "_mint_execution",
            "_certify_assurance", "load_assurance_evidence", "derive_assurance_scope",
            "_run_check_raw", "build_check_payload", "render_json", "_clone"
        }:
            entries.append([str(file.relative_to(home)), line, func, count, own, cumulative])
    print(json.dumps(dict(route=route, checks=30, profile_seconds=stats.total_tt,
                          entries=sorted(entries))))
session.close()
```
