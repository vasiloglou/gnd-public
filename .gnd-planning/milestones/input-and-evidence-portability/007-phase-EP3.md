---
milestone: input-and-evidence-portability
station: phase-EP3
scope: phase-EP3
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-11-28
---

# EP3 · Portable candidate evidence

The [spec](notes/phase-EP3-spec.md) at ed503864ffd2c290e123a2a93903ebe522d047e3d98b0ed2dcc607eb29257e23 and [spec ruling](006-EP3-spec-gate.md) bind this phase. The [public skill](../../../src/gnd/skills/gnd-dev-session/SKILL.md) describes the opt-in format. The [measurement](evidence/EP3/portable-v2-observations.json) retains the roster digest and separate changed-file and changed-JSON counts. Trials ran declared offline adapters. Root, registry, candidate byte, clock, contract byte and extension changed individually.

| Version | Files | All coordinates | Root | Registry | Candidate | Clock | Contract | Extension |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 19 | 667 | 0 | 0 | 59 | 12 | 42 | 69 |
| 7 | 24 | 1,160 | 0 | 0 | 57 | 12 | 46 | 65 |
| 8 | 43 | 2,245 | 0 | 0 | 57 | 12 | 46 | 65 |

The v6 profile needed a digest-bearing terminal format even for a transition with zero walk floors. Reusing schema 5 adds the contract digest, redaction field and walk list to that terminal. The other historical coordinates independently match the EP1 roster. The classifying table uses the final case-insensitive POSIX suffix. Raw bytes independently select the encoding. Each store and replay operation selects the classifier locally, so concurrent contracts do not change a global registry.

The compatibility controls copy complete old and new experiments and run the close checker with work-session obligations. They exercise an ordinary terminal resume refusal, original declared-adapter contracts, changed bytes, a missing contract, result-version consistency and a changed best snapshot. Historical absolute and portable-v1 publishers keep their original bytes. A declared-adapter archive now needs its original contract to corroborate a terminal result at close. The selected sessions exercise particular successful verifier paths. Uncontrolled wall-clock runs are outside the equality claim.

## Independent review and refactoring

The [Claude Code opinion](notes/EP3-Claude-review.md) covers a04f0713. The direct process exited 0 and verified all twenty brief inputs. It requested changes. The [dispositions](notes/reviews/phase-EP3-r1/FINDINGS.md) and 6d3dcfd6 cover the restored independent launch binding and clearer diagnostics. The managed helper provided the brief and shows no managed opinion. The repaired bytes have no separate phase review. Refactoring kept one classifier, one immutable contract read for digest verification and the existing store and replay readers. The exact source-successor fixtures preserve the historical AST observations.

## Gates

The focused pytest run covered session portability, historical prompt contracts, close-work obligations, store persistence and public reader boundaries. It reported **170 passed, 1 warning in 80.59s**. The warning came from the existing test that deliberately corrupts Pydantic model-copy fields. The query/graph/source guard subset reported **26 passed in 27.11s**. The whole-tree Ruff check and strict component index both exited 0. The component change check reported zero fixes and zero warnings.

The sixteen ordinary project files reported 871 passed and two dynamic-inventory failures on the initial repair. Both identified the new annotated helper. The exact successor now records that source observation. The 26-test rerun includes both failures and all query and architecture checks. All project guard cases thus passed across the two selections. A single-command run of all sixteen files on the final revision was started for milestone close.

Delegated phase acceptance (auto=true), 2026-11-28. The owner selected this milestone, the phase instrument and local test budget. The three required phases have completed their scoped checks. The milestone close panel and delegated close ruling follow separately.
