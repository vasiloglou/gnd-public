# RI2 · Checker imports selected for 0.7.0

| Obligation | Decision and observable result |
| --- | --- |
| RF-D5 and RI1 notice | v0.6.0 at 4fa91552 published the migration notice and retained the aliases. Inspect the tagged guide and the installed release wheel. |
| Owner decision for RI2 | Target the later 0.7.0 release. Remove only the 17 named checker exports below. Keep 1,232 live spellings and the three earlier FU5 retirements. Keep issue 297 open. |
| §4 compatibility | Importing a retired symbol from the façade fails. Its implementation binding and standard-library replacement still resolve to the same object. Check every retained row, both bound rules, prior removals and defining homes. |
| §9 consumers | Refresh the source and test observations on base 97b4d429 and candidate. Exercise an effective checker patch and an ineffective façade patch, the witness call-count and injected-error tests. External and dynamic use is unknown. |
| §5 documentation | Update the guide, public TSV, release notes under Unreleased, and roadmap. Serve the TSV byte-for-byte in a strict site build. Keep the 0.6 historical F7 report reproducible. |
| §6 risk and §10 decision | Distinguish removal of an export from removal at its defining home. Preserve the exact FU5 contract and full predecessor inventory, and keep internal and standard-library objects available. |

## Approved names and design

The approved gnd.checker members are Any, Literal, NamedTuple, Protocol, Iterable, Mapping, Sequence, dataclass, replace, UTC, date, datetime, CycleError, TopologicalSorter, MappingProxyType, math and annotations. These are explicit imports in the checker façade. No checker algorithms move. Use the existing F7 public lookup, bound-rule checks and AST-based consumer/patch scan. The RI1 TSV identifies all historical rows. Preserve its historical evidence. The release-specific list is data shared by the successor import test and migration report. Keep the checker-only test independent of unrelated model metadata drift. Standards and storage: no new runtime format, evaluator, policy or input. The change removes lookups with no work added to the runtime path. The approved names have zero observed old-name patch sites on the recommendation snapshot.

## Verification and bounds

Run direct absent import, identity, negative and patch cases; the complete RI1 compatibility inventory; focused checker families, why-not and snapshot tests; RF6 predecessor comparisons and FU5 controls; the 16 project guards; Ruff, component index, strict site build and rendered TSV comparison. Record baseline and candidate failures separately. Do not broaden to historical certification or claim a published 0.7.0. One independent Claude Code phase review and the selected light panel at close. Open a topic PR referencing 297 without a closing keyword.

Implementability sweep: all removals are module-level re-exports with available standard-library objects. Audit input is trusted checked-in data. The current target release can be exercised on a development revision. Release publication and issue closure remain separate owner actions. No package version bump.
