# SF2 specification gate · 2026-12-13

**Delegated approval (auto=true).** The owner renewed the whole-milestone
delegation for `souffle-integer-filters` in this conversation, accepted the
116 inherited Ruff diagnostics and confirmed the [scope](auto-intake.md).
Under that delegation the driver approves D1 and D2 in the
[completed SF2 spec](phase-SF2-spec.md). This decision authorizes SF2 tests,
the runnable example and documentation on the topic branch. Production
changes require reassessing the affected decision.

| Bound input | SHA-256 |
|---|---|
| [Plan approved in 001](souffle-integer-filters-plan.md) | `1ce76663f671e92af829f95f3c25246619f1d295f1ce8772b06ea92c52b17456` |
| [SF1 record](../002-phase-SF1.md) at `8cd758c9` | `26f89e6ecb4a5131a3d9e03bba5e2a5cdffb8c0d43ddd508a422b3e7d4739103` |
| [Original draft](../evidence/sf2/draft.md) at `8cb0bc3d` | `2aa4b9f544dace627abe30fe55f28e04e4c19a9bf54c6483ba4392884189afbd` |
| [SF2 specification](phase-SF2-spec.md) | `b94d01d826d455423e680a3057bff89e7b370e7b3a2feb48351a93a16c8f03ef` |
| [Readiness](../evidence/sf2/readiness.json) | `03f77ae8b9f86d8ad70311e3a52acc1cf090613e710ad5a21c5ac0fad9acce79` |

## Feasibility and verification

- **T1–T3.** The issue fixtures have Integer roles. The independent evaluator
  accepts a validated population, including the combined reference view.
  The dispatch fixture has count and recursive rules. Native output supplies
  typed cells for each derived relation. Compare complete lists and pin the
  reported results separately. Require evidence for both recursion and
  negation, resolving the draft's alternative in line with SF1.
- **T4–T5.** Verification re-emits the full retained mapping. The run path
  verifies before executable lookup. Witness eligibility uses the target
  dependency closure and successful proofs go through the replay kernel.
  The public service suppresses extensions and executable identity by default.
  The controls distinguish these paths from an unavailable tool.
- **T6.** The existing tutorial group loads its shared setup in a temporary
  directory. It executes offline prerequisites before native blocks and
  checks the runtime version and width. The example must supply its own
  inputs there.

The instrument is the spec prose and existing fixture corpus. SF2 checks
the existing contract, including earlier refusal codes and serialized forms.
No separate spec panel was selected. The SF1 review and measurement
limitations remain recorded. This gate makes no claim of SF2 execution.

## Execution limits

DVT admitted `souffle-integer-filters/phase-SF2` at `8cd758c9` in advisory
mode with unverified ownership and warning “missing source scope: supply
sources and exclusions”. Receipt SHA-256
`fee62f59cfd2c6fe23aeb99918da5aac16d05c8abf4fa45ef611766384856ae1`.
Readiness exited 1 for the absent commit hook. Apply the owner's SF2 exception
and run staged checks manually. Native capture uses `phase-2`. Check entry
on the first fresh prompt and observed usage after the turn ends.

Use the owner's selected Claude reviewer for one independent SF2 diff round
(DVT resolves Opus, default timeout 60 minutes). Apply DVT's convergence
rules, reproduce findings and record the boundaries of any repairs.
Reserve the full GND panel for milestone close, with the authorized limits
of 600 seconds per reviewer and 900 seconds per round. Updates go to draft
[PR #432](https://github.com/vasiloglou/gnd-public/pull/432). Merge, release
and certification remain outside this authorization.
