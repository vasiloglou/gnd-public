# Plan review round 2 · classification before amendment

One light run at high effort over draft r2 at commit `6bc5a5fe`. The command exited 0 with three valid responses: Claude and Codex ask for revision, Qwen approves. The panel's own quorum of three is met. **The project bar of four is not met.** GLM timed out at 600 seconds without output. Kimi reviewed and wrote an approval with prose around it, which the parser refuses. Gemini's client is not supported for this account.

The classes below are this session's own.

| Seat | Id | Class | Reproduced | How |
|---|---|---|---|---|
| codex | witness-replay-binding | blocking | yes | Read against section 2. Nothing requires the decoded population to be the witness in the theorem |
| claude | refutation-not-audited | blocking | yes | Same gap. The audit names the agreement theorem only, so a refutation by `sorry` could report `disagreement` |
| claude | kernel-replay-module-coverage | blocking | yes | An unchecked declaration in an imported helper: `leanchecker` on the final module exits 0, and exits 1 once the helper is named |
| claude | evidence-omits-release-ids | blocking | yes | REL-101..105 renamed to REL-201..205: `inputs/model.json` and `Definitions.lean` are byte-identical, `source-map.json` and `manifest.json` differ |
| claude | close-command-deselects-offline-cases | hardening | yes | `-m proof` replaces the configured marker expression and drops unmarked tests |
| claude | version-check-through-elan-shim | hardening | yes | With an empty `ELAN_HOME` and network access denied, `lake --version` tried to download from release.lean-lang.org |

| Round | Seats | Counts | Self-inflicted / total | Blocking / total | Ceiling | Verdicts |
|---|---|---|---|---|---|---|
| 1 | 2 valid, no result | codex 0, qwen 1 | 0/1 | 0/1 | low | 1 approve, 1 revise |
| 2 | 3 valid | claude 5, codex 1, qwen 0 | 0/6 | 4/6 | medium | 1 approve, 2 revise |

The declared budget of two rounds is spent. No third round is authorized.

## Dispositions in draft r3

Every repair is in `formal-verification-plan.md` and marked (p2) there. No reviewer has read them.

| Seat | Id | Disposition | Repair | Failing case planned |
|---|---|---|---|---|
| codex | witness-replay-binding | repaired in draft | Section 2, Control: one named `witness` in the theorem, the output and the GND replay | Planted fault 6 |
| claude | refutation-not-audited | repaired in draft | Section 2, Control and Outcomes: its own statement and the same audit | Planted fault 1 |
| claude | kernel-replay-module-coverage | repaired in draft | Section 2, Audit: replay the whole project import closure | Planted fault 4 |
| claude | evidence-omits-release-ids | repaired in draft | Section 2, Evidence: bind the bundle manifest | Planted fault 5 |
| claude | close-command-deselects-offline-cases | repaired in draft | `dvt-close` and section 9: both commands | None, a selection rule |
| claude | version-check-through-elan-shim | repaired in draft | Section 6: never run a proxy | Planted fault 7 |
