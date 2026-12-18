# Phase 3 · Repair pyrel close findings

This supplemental phase follows the [approved plan](pyrel-derivations-plan.md), the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) and all earlier phase records. Keep the previously approved plan and its exact version, refusal, deadline and coverage requirements. Preserve [the independent findings](reviews/close-r5/FINDINGS.md). Supersede historical results only with evidence on new bytes. No publication, integration, certification or closure of #443.

## Cases and independent answers

Prove distinct tuple grouping with the count operand separate from the over key. Two sample IDs with value 7 and three paths must yield 2, not 1 or 3. Exercise the count-two filter through private and public requests on real PyRel. Include empty typed columns. Test equivalent right-linear and variable-renamed closure and reject unsafe recursion before launching a worker. Audit admission against actual compilation. Establish that refusals avoid unnecessary startup and transfer, count attempted and successful calls separately, and label structural estimates.

Before coverage, measure the first comparable 15-head batch with fresh process startup. Preserve all 200 questions, ordered timing IDs, omission reasons and five and three paired repetitions. Require five seconds for supported batches including the first launch. Report fresh totals and evaluation separately, preserve all failures, and do not claim a pass if end-to-end misses. Resolve startup costs where possible without weakening bounds. No implicit fallback, timer changes, cache substitution or trial selection. Disclose 30 unsupported aggregate cases if unchanged. PyRel owns only the private backend, worker, measurement, tests and reference.

## Disposition checklist

Reproduce before repair. Retain the red and green commands. Document any unconfirmed finding or remaining prerequisite. No changes to shared admission without integrated verification.

- F1 Measure the first fresh launch before coverage. Report both end-to-end and evaluation times, then meet the five-second requirement or obtain an explicit scope decision.
- F2 Reproduce and explain required-success failures before making any local qualification claim.
- F3 Use three proof paths, two sample IDs sharing one value and a count-two filter through both interfaces. Disclose the 30 unsupported aggregate heads.
- F4 Instrument controller, worker and transfer counts for successes and refusals, distinguishing observed counts from estimates.
- F5 Test variable renaming and equivalent linear recursion forms at admission and execution.
- F6 Keep the signed-off baseline and rerun digest together with the close evidence.

## Verification

Run the frozen commands on the candidate. Require zero unexpected skips, mismatches or new findings. Also run affected tests, issue 171 guards, strict component checks against main and the phase base, changed consumer and layer checks. Apply the exact historical Ruff exception only. Preserve prior measurements and report benchmark eligibility and failures. Pending independent diff review prevents phase completion. A later close requires four valid reviews on the then-current evidence.

    uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
