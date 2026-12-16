# Phase 1 amendment · 2026-12-15

The owner approved direct local work on slow tests after the scheduling changes left PR feedback slow. This extends §0 and §7 of the [plan](ci-performance-plan.md) and §§6 and 9 of the [spec](phase-1-spec.md) for this phase only. The earlier rulings and their hashes stay intact.

Allow two independent workers in each installed-package job on the existing runners. Reduce the cost of fixture mutation checks for plain JSON trees in the witness corpus. Retain YAML metadata, alias checks, isolation, baseline production and replay for every case.

Delegated approval (auto=true) covers focused before/after measurements, regression checks and one local commit on this branch. No further controller, external review, full suite, publication or merge. Existing reviews predate this amendment. Preserve test identities, assertions and platform coverage. Compare the same selected cases, check failure detection and retain the original hosted targets for close. The previous timing results apply to their measured revisions only.

## Verification

On macOS arm64 with Python 3.11, both worker configurations used the same retained artifacts built from the draft head `e0a955c2`. The release wheel sample included identity, all four negative controls, missing optional dependencies, synthesis, document checks, structural conformance, experiment sessions and reading replay. All 11 IDs and outcomes matched. Pytest took 209.83 s serially and 168.44 s with two workers. The comparison wheel's optional dependency and checker family checks also succeeded. Both workers created their own installations. The two samples overlapped other local work and give no hosted timing guarantee.

The largest family starts first. Both wheel selections retained their exact IDs (48 release and 43 comparison) across all 29 families. The 11-case comparison excluded the witness family. Its independent timing is below. The affected tests plus release preparation reported 227 passes and 92 deselections. Ruff's 116 diagnostics matched the pinned report byte for byte. The strict component index check exited 0.

The witness write check uses ordered JSON for trees of plain dictionaries, lists, strings, integers, booleans and nulls. Other values and repeated containers retain the YAML writer. Tests exercise YAML comments, aliases, type changes, order and a real write during a parse scope. The original production parser, time limits and expected answers remain unchanged.

Both focused runs of `python -m pytest -q tests/test_public_v71_witness_corpus.py` retained all 263 successful IDs, including the 258 branch cases. The full file took 568.68 s before and 362.09 s after, a 36.3% reduction locally. Checks of the installed wheels and the witness corpus are separate measurements. The retained wheels came from the draft before these changes. Neither percentage predicts the time of a complete GitHub run.
