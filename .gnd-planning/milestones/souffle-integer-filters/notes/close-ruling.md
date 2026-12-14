# Local close decision for Soufflé Integer filters

2026-12-13. Delegated approval (auto=true) under the owner's process-milestone request for souffle-integer-filters and the confirmations in notes/auto-intake.md. Accept SF1 and SF2 for local milestone close with the five decisions below. Keep PR #432 in draft. No merge, release or certification.

This is the driver's decision under the named delegation. The owner
authorized native tests, the full GND panel and draft updates. The owner
did not personally rule on the five findings below. The original
[plan gate](../001-plan.md), the [SF2 decision](phase-SF2-approval.md)
and the recorded phase approvals remain in force within these limits.

## Decision inputs

| Artifact | SHA-256 |
|---|---|
| `notes/souffle-integer-filters-plan.md` | `1ce76663f671e92af829f95f3c25246619f1d295f1ce8772b06ea92c52b17456` |
| `001-plan.md` | `148d155e94861b816575411aad4d2cef051cec19518079fb25fc87bdf4162ca7` |
| `notes/phase-SF1-spec.md` | `b41599493b8052ae54c931c4c8b23277948bbd4e25029bed93869a25197ab0bb` |
| `notes/phase-SF2-spec.md` | `b94d01d826d455423e680a3057bff89e7b370e7b3a2feb48351a93a16c8f03ef` |
| `002-phase-SF1.md` | `26f89e6ecb4a5131a3d9e03bba5e2a5cdffb8c0d43ddd508a422b3e7d4739103` |
| `003-phase-SF2.md` | `ac288c4e727a8d3d1f04d2ab66311a3970e2dcad8b1fc5d0386a518d21c2f5ff` |
| `004-panel.md` | `62c18b117643231a184ea8b134c2998933e63ab2569b4d973c4d20bb1467f1f4` |
| `evidence/close-r1/PANEL-REVIEW.md` | `d91d1ea3826ae755715257cf345ba2f6c8684f787265c3af2564ecd005484fdd` |
| `evidence/close-controls/refusal_order.py` | `04b93d928cf545c762688797ddcac77ce2707218ad3046d916d753fc80ea6f5d` |
| `evidence/close-controls/refusal-order.md` | `53f23dd535d0edfe0ea8b4d68695d7f54ad6d5a95d34e1874f9fb47d713afe4d` |

The issue now runs through validation, export, verification and native
execution. The two resulting extensions agree with the expected rows.
The [SF2 verification](../evidence/sf2/verification-b1a2baec.md) covers
the complete parity, composition and proof controls. The
[close record](../005-milestone-close.md) gives the new check results.

The project requires four successful reviews of the close material.
The single authorized full GND round used limits of 600 seconds per
reviewer and 900 seconds overall. Five reviewers responded, all with
`revise`. The [report](../evidence/close-r1/PANEL-REVIEW.md) has no
blocking concern. It is advisory. The phase diff instrument was Claude.
No additional review round, larger test budget or external service is
authorized by this decision.

## Decisions on the five recommendations

1. **Accept a bounded gap in independent review.** The final four files
   below have no independent diff opinion covering their latest edits.
   The compiler change at `cdd8591c` charges recursive rule copies. Its
   regression refuses the costly recursive clause and accepts the reduced
   control. The SF2 repair at `b1a2baec` pins comparison rows and clarifies
   nonaggregate scope and whole-export refusal. Native, offline, tutorial
   and documentation checks support accepting these edits. The SF1
   convergence stop and the single SF2 review budget stand. The export
   contract changed after SF1 review but was included in SF2 review.
   None of this extends the five close opinions to a product diff.

2. **Accept the diagnostic change when checks overlap.** Plan §2 said
   “Preserve existing refusal reasons outside this change.” For
   nonaggregate filters the original exporter rejected the whole class
   up front. Under the new compiler, exhaustion of the emission budget
   returns exit 4 (`work-limit`) even if a later type check would have
   returned exit 2 (`fragment-unsupported`). With sufficient work, an
   unsupported operand still returns 2. Keep the hard work limit, since
   continuing analysis past it to classify a later error would defeat
   the limit. The [executable comparison](../evidence/close-controls/refusal-order.md)
   demonstrates both orders, including at the default ceiling. Accept
   this narrow exception to identical diagnostics. No change to accepted
   operands, budget size or the prohibition on partial output.

3. **Retain both related refusals.** Membership in a derivation still
   returns exit 2, `membership-unsupported`. A guarded `any_of` consequent
   still refuses the model at exit 2, `guarded-disjunction-unsupported`,
   including when membership is also present. Skipping constraints would
   change what the exported model represents. The export maintainer owns
   separate proposals for membership and explicit constraint projection.
   Document these outcomes here and in the PR. Defer naming both codes
   on the public reference page to the maintainer's next export guide
   update. No flag, silent omission or follow-up implementation is approved.

4. **Accept reconstructed sensitivity for SF1.** The initial tests and
   compiler landed together. Eleven cases failed on earlier revisions.
   Accept that evidence for plan §4 in place of a demonstrated red-first
   sequence. No claim about the order of development follows.

5. **Retain the capture gap.** SF1's original implementation window has
   no measured coverage. As [SF1](../002-phase-SF1.md) states, “This
   establishes coverage for the recheck only. The earlier gap remains.”
   The measured recheck had 61 observations and SF2 had 107. Do not
   extrapolate usage from either turn.

## Exact review boundary

The delegated acceptance in decision 1 applies to these bytes only.

| File | SHA-256 |
|---|---|
| `src/gnd/export/souffle_integer.py` | `39c9509605e9c918a495cd49e7b5acf05654e079d91a87e41006ba2339f83fe5` |
| `docs/guides/exports.md` | `4cefcd8c432c076c18928e8183936082a112e4081d7097f75143be73e2ba5b82` |
| `docs/runtimes/souffle.md` | `a61f1144f6604b2e98fe206ec12f6625f4a15c517cce5a29c910ad0b515fea94` |
| `tests/test_souffle_integer_filters.py` | `0ca3018913705a7a1192b5a7906f54009518d7587ca093e24fac8b2315870757` |

The owner separately accepted only the 116 inherited Ruff diagnostics
matching the baseline and the SF1/SF2 Git hook exceptions. Advisory
component ownership remains unverified. No new exception follows from
this ruling. The PR and any later integration decision remain separate.
