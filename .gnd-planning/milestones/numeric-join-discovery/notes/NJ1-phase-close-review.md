# NJ1 phase-close review, 2026-11-29

**Changes requested. NJ1 remains open.** The owner approved the refund/payment and ledger-reconciliation workloads, S1/S2/C1/C2 and the original limits of 30 seconds and 512 MiB. The [signoff receipt](../evidence/NJ1/owner-signoff-r5.json) binds those decisions to manifest SHA-256 `701e85688b5bf0f16458d446373f0669f4254f18e95c7894efa1cc55b50e84f2`. No held-out policy invocation occurred.

## Findings that prevent close

1. After a veto, a replacement candidate could ship on the same evaluation seeds. A separate synthetic run shipped with one witness for both sides of the same dispatch boundary.
2. The timed comparator imports modified source outside its recorded identity. Replaying the gate requires a reproducible runtime and fresh calibration. A second calibration issue allows a one-byte, successful process exit tagged as a memory stop to count as censored.
3. A forced sparse-search cutoff lost three already-computed direct comparisons. The spec requires an incomplete sparse outcome with those direct results available.

The [findings ledger](reviews/phase-NJ1-r1/FINDINGS.md) records the disposition of every independent finding, the additional local cases, and the work needed before close. A successor freeze that changes the scorer or comparator needs its own manifest and owner signoff. The current receipt remains tied to the original bytes.

## Evidence and review boundary

All 155 focused tests passed. All 212 A/A decisions and all 2,120 cold attempts checked out against the stored observations. The worst noise ratio was 0.532 against an allowed 1.000. The exact searches also agreed with exhaustive enumeration in 384 additional development comparisons. The repository guard selection had 864 passes, two existing failures and two deselections. Repository-wide Ruff reported nine pre-existing findings. [Verification record](reviews/phase-NJ1-r1/gates.md) · [Local audit](reviews/phase-NJ1-r1/local-audit.md)

One reviewer is one reviewer. The owner authorized the signed-in Claude Code reviewer to receive the 26 named files. The repository launcher failed before generating a review because its prompt was consumed as an option argument. A retry passed the same brief via stdin to Claude Opus with read/search tools and exited 0. The reviewer inspected the source, certificates and observations. The local checks verified all 26 file digests and exercised the reported cases. [Brief](reviews/phase-NJ1-r1/BRIEF.md) · [Verbatim independent review](reviews/phase-NJ1-r1/independent-review.md) · [Retry receipt](reviews/phase-NJ1-r1/retry.json)

## Refactoring review

No behavior-preserving refactor is needed for this review. The typed join and exact search already have separate implementation modules, and the independent fixture oracle lives outside the timed worker. The open defects require changes to evidence validation, identity and observable cutoff behavior. Those are substantive repairs to verify against the approved contract.

The phase has no completion commit. The review requested changes to the signed implementation. NJ2 remains unopened.
