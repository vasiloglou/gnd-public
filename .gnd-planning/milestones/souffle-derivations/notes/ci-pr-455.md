# PR 455 · review packet reference follow-up

The Ubuntu regression job in run 50238109980 failed the reference-closure assertion because the copied independent-review ledger linked to review.md relative to the milestone notes directory. The target is the [phase 7 review](reviews/phase-7-r1/review.md). The [close delta](close-delta-r11.md) now uses that relative path.

The original reviewed delta is retained by commit e9634752 and SHA-256 ab41b14601767960c2605c87057a8e14901739d9addd065103610636be5caf45. The five valid opinions and the [review request](reviews/close-r11/request.json) cite those exact historical bytes. The corrected file has SHA-256 8e421609d6bd597991b02f11b5afe1173847563c0c7af1f1a2db8c3c3fdbeaf7. The link target alone changed. The application, tests, benchmark evidence and recorded reviewer dispositions are unchanged. Prior numbered phase and close records retain their original historical digests.

On beast-3, the unchanged checkout reproduced the one failing reference-closure test. The same test passed after correcting the relative link. The complete affected selection passed 641 tests with 75 deselected. Ruff reported the identical approved 116-finding baseline. The macOS regression job reproduced the same single documentation failure. #443 remains open.
