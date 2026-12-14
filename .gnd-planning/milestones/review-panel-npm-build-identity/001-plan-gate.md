---
milestone: review-panel-npm-build-identity
station: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: plan-gate
date: 2026-12-13
gate:
  command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md sha256 2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7"
  exit: n/a -- ruling
evidence:
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md
    sha256: 2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/auto-intake.md
    sha256: 20b8011f3bf9568d7190d92411b4c8b814f17535df5999c96e00def78938029e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/plan-disposition-r1.md
    sha256: 1b712efbaf50d2d82704f81cf1b11f7d8ca82580e0c24c7c930d92f0cbaf2ec0
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/plan-request-r1.json
    sha256: d296c01a648d93c0cc3dce8469cd0eed34900177085a91af97274214a2a06e8f
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/plan-synthesis-r1.json
    sha256: 64f074b84269ccc4942831d65fdc46d04d20589c6ce61ad7e16f0fc48e79fd42
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/plan-panel-r1.md
    sha256: 683e778313b356f092fcc48100e088e087f685ea1aeeb6430efc02d70a5a1037
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/plan-request-r2.json
    sha256: 9eca5220a6025866f35ca82a45f23f4d00a3f9f2d9344158e29695bf8de5d07a
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/plan-synthesis-r2.json
    sha256: 0f38392c05381e7141f6ffb5c7cf6139dfd72e89f2766e5e2660e53122e03314
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/plan-panel-r2.md
    sha256: 10cc77e3f6d5f8472566172fd41a40d581b0ccf18ba58ad9ad27d2ed0b81a373
---

# Plan approval for milestone 18

Delegated approval (auto=true) of [r2](notes/review-panel-npm-build-identity-plan.md) on 2026-12-13.
The owner authorized this milestone and its limited exceptions in the
[scope decision](notes/auto-intake.md). This record supersedes the draft
status of those exact plan bytes. The phase spec has its own gate.

## Gate output (verbatim)

    ruling: delegated (auto=true) approved .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md sha256 2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7
    n/a -- ruling

### Product decisions

- **D1 approved.** Use the three statuses in §2. Only complete, case-sensitive
  agreement confirms version identity. Keep route health separate. An
  inventory-only build remains a mismatch and needs an explanation.
- **D2 approved.** Successful inspection exits 0, including when a build
  is unverified. For a supported post-apply snapshot, unresolved means any
  final current flag is false. That includes build-unverified. Exit 1 with
  both snapshots in that case. Exit 0 only if every final flag is true.
  Skip exact and build-unverified npm entries independently. A command
  failure is an error, never evidence of a successful verification.
- **D3 approved.** Use the 14 original cases plus the controls below as the
  phase instrument. Reuse the applicable #431 changes after red tests, with
  no claims based on that PR's old gates. The offline probes demonstrate
  feasible observations, including empty and mixed batches. The revised
  LINT command accepted the exact baseline and rejected a different Ruff
  diagnostic with the same exit and a baseline changed by one newline.
  TOUCHED exited 0.

### Review of the approved bytes

The full GND 0.7.2 panel and finalization each exited 0 in both rounds.
The runtime requires three valid responses among six attempted seats. The
project requires four. Deadlines were 600 seconds per reviewer and 900 per
panel. The full profile requested xhigh for Claude and Codex only. All
retained responses were complete and every concern had anchored evidence.
Capability probes precede dispatch. GND checked the named artifact before
and after each run. Neither that check nor vendor flags sandbox these CLIs.

[Round 1](notes/plan-disposition-r1.md) reviewed r1 at 6b53afcf. It
contributes no opinion on r2. [Round 2](notes/plan-panel-r2.md) reviewed
the exact approved plan at b04f89d4 using the [second request](notes/plan-request-r2.json).
Codex and Qwen approved. Claude and GLM requested changes. Gemini exited 1
in both rounds. Kimi returned malformed output in round 2. Neither failed
response contributes an opinion. The [validated synthesis](notes/plan-synthesis-r2.json)
retains five distinct concerns.

| Round | Valid seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdicts |
|---|---|---|---|---|---|---|
| 1 | 5 | Claude 4, Codex 2, Qwen 2, Kimi 1, GLM 1 | 0/10 | 0/10 | medium | 5 revise |
| 2 | 4 | Claude 3, Codex 0, Qwen 0, GLM 2 | 4/5 | 1/5 | high | 2 approve, 2 revise |

The four findings about warnings, manual checks, lint retention and recurring
repairs concern new r2 wording. The exit question predates r2. Counts above
retain reviewer classifications. Both the DVTM stop rule and the approved
two-round limit end plan review here.

### Disposition of the five second-round concerns

1. **GLM, exit definition.** The ambiguity is real when reading §2 alone.
   D2 resolves it. N01 and N05 remain unverified and exit 1 on apply while
   N11 confirms the skipped build and exits 0. Inspection exits 0 in each.
   This settles the reported blocker without changing an expected result.
2. **GLM, recurring repair.** An unchanged suffix-free banner and a retained
   inventory build deterministically produce another attempt on another
   apply. Document the risk and tell operators to stop automatic retries
   and inspect the executable and inventory. Avoid persistent suppression
   that could conceal later repairs. Pin this with N15.
3. **Claude, partial changes.** Carry the warning into the phase for failures
   after mutation begins, including a native failure after a successful npm
   batch. A stub at b5d35ff5 observed Codex installation followed by a
   native failure with no route selection and no partial-change warning.
   Require N16 and N17. Keep preflight refusals distinct.
4. **Claude, lint retention.** The comparison itself consumes the concise
   stream. Separately retain and hash the same-revision concise output and
   record all exits at phase and close. Do not reinterpret Ruff exit 1 as 0.
5. **Claude, manual checks.** Preserve the actual readiness exit in phase
   evidence. Run the released commit-checks scripts/check.py --staged on
   each staged change. The seven verification commands remain additional.

## Boundary -- what this result did NOT establish

The report is advisory. The ruling belongs to the delegate. No implementation,
phase completion, merge or publication follows from this record alone.
The immutable raw runs are local only under evidence/plan-review-r1 and
evidence/plan-review-r2. Only the holder can replay them. Their canonical
SHA-256 values in round order are
`6aaf3841b801c5dd41c47039dc576d27e4eb26058382f003eb7f73688f0eb81d`
and `9e41e41b38dab3eeba68bae146c12bb037fbad99066dfb1e882f27d2ef5bd234`.

## Open questions

None.
