# AP1 review, round 1 (diff a820acbd → 47c9911e)

I found nothing that blocks AP1. I could not build any legal input that changes a report, leaks an execution without a producer, or contradicts a claim in the diff. There is one style nit (F1).

I edited nothing in the repository. The only things I wrote were two probe scripts in `/tmp/ap1review/` and the plan-mode note this session requires.

All 13 files named in the brief match their SHA-256 values. The source has not changed between `1898ea85`, where the profiles were recorded, and `47c9911e`.

## 1. Findings

- **F1 (style, no observable consequence)** — `src/gnd/assurance/core.py:414-415`. The new docstring says "Only private report projection with unavailable evidence may omit the producer." But `production_identity()` failing with `OSError` or `ValueError` also leaves `producer=None` (line 470), for every caller. That behaviour is older than AP1, and certification still refuses a missing producer. The sentence describes who may opt out, but it reads as if it lists every way the producer can be absent. Something like "Only … may opt out of the producer walk" would say it exactly.

## 2. What I checked and found true

**Where the new path is reached.** `report_only=True` is set in exactly one place, `_check_unresolved` (`api.py:757`). That function returns only `.payload`, so its private execution cannot reach a caller even before the service drops it.
- It is used by `api.check`, `EvaluationSession.check`, `check_with_feedback` and the admission calls at `api.py:1350/1355`.
- These callers keep the default and so still bind the producer: `check_with_receipt` (`api.py:207/218`), `check_with_extensions` (`api.py:843`) and the CLI `_cmd_check` (`commands/checking.py:323`). Transitions do not go through `_run_check` at all.

**No execution leaks.** `_finalize` receives `execution=None if report_only` (`checking_service.py:636`). The admission branch's `replace(...)` keeps that `None`, and the baseline / vacuous / compiled branch was already `None`.

**Reports cannot change when evidence is absent.**
- `certify_result` (`core.py:569-605`) uses `production_roster_digest` only inside `available`, which already requires `evidence.available`. Every field of the block is therefore the same whatever the producer is.
- `derive_assurance_scope` only copies the producer; it never branches on it.
- Trace, completeness, input scope and band checks all run before the producer step and are unchanged.

**Producer binding when evidence is available.** `require_producer=evidence is None or evidence.available` computes the producer independently whenever evidence is available, so certification still compares the producer against the evidence. Execution consumers keep the old order: mint → scope → load → certify.

**Error handling and order.**
- `load_assurance_evidence` never raises (`evidence.py:388-406`), so reading it before the mint cannot turn the old fallback block into an exception.
- There is no new cache and no remembered "absent" result. Each call reads the evidence once and uses that same object for both the producer decision and certification.

**Patch sites still work.**
- The service still looks up `load_assurance_evidence`, `derive_assurance_scope` and `_mint_execution` on its own module.
- `rf2_session_pins.capture_mint` patches `checking_service._mint_execution` with `*args, **kwargs`, so the new keyword passes through. It wraps the CLI, which keeps its producer, so its "stale mint producer" assertion still holds.
- The mint imports `production_identity` from `_wire` at call time, so the test patches on `bench._wire` take effect.

**Counters are live.**
- The tests check positive producer and fingerprint counts of 2.
- `_baseline_check` serves as a negative control: put back the unoptimized route and the tool fails with "producer".
- `read`/`derive` call counts of 2 show that each call derives its scope again.

**Profiles.** All six rows exit 0 with the requested number of checks.
- Absent evidence, 200 and 30 calls on each route: `roster_total` 0, `full_loads` 0, mints equal to the call count, and the same `report_sha256` (`a5b97335…`).
- Available evidence, 3 calls: `_fingerprint` 3 and `production_identity` 3, each counted separately, `report_sha256` `12a89b8b…`.

**Offline parity probe** (`/tmp/ap1review/probe*.py`):
- I compared `run_check` against `run_check(report_only=True)` and `api.check`, plain and with admission, on 15 model/population pairs. These came from the skeleton, staffing, rule_check, phase3 eligibility and the checker misc/ring/setfam fixtures, covering bands 0, 1, 2 and 4.
- I ran every pair with evidence absent and with the synthetic release installed: 30 comparisons per state across both runs.
- Result: 0 differences in payload or `json_text`, and `execution is None` every time.
- The producer was walked 0 times with evidence absent and once per call with evidence present.
- With evidence available, a forced producer mismatch (`"0"*64`) and a producer that raises `OSError` both give the same block as the full route, with `scope_digest=None`.

**Code fitted to its examples.** The diff adds no regular expression, split, slice or literal-name branch to source code. The new branches are one boolean flag and one availability test, and both cover their whole input class.
- In the tests, `command[command.index("--mode")+1]` predates AP1 and reads argv that the test builds itself.
- `_baseline_check` drops `report_only` unconditionally. It is only ever installed behind routes that pass that argument, so I tried no breaking input for it.

**Component index.** The new notes in `COMPONENTS.md` match the code, and the line-number shifts in `_root.md` and `assurance.md` match the inserted lines.

## 3. What I could not check

- **Derivation surface.** I did not reach the derivation surface through the report-only route. The `legacy-derived` fixture would not load with the populations I paired it with. I rely on reading the code: the block does not depend on the producer for any surface.
- **Not run, by the brief's limits:** the listed pytest suites, `test_affected`, the measurement profiles themselves, Ruff and timing. I relied on the recorded profiles and read the tests.
- **Concurrency.** I reviewed install/uninstall races between the evidence read and certification by reading only. Both orderings fail closed through the digest comparison. The spec explicitly does not promise an atomic snapshot.

VERDICT: APPROVE
