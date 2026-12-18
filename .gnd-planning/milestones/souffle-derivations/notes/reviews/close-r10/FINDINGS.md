# Close round ten · pending repair

Five valid opinions met the project threshold. Codex approved and Qwen, Gemini, Kimi and GLM requested revision. All concerns except Qwen's memory concern have verbatim anchors. The related GLM memory concern is anchored. This is the evidence from one round, without combining previous opinions.

## F1 · Native range, value and guarded constraint admission

Blocking. The [overflow controls](overflow-controls.txt) on validated models paired a 1-row archive with 9,000 rows. A negative signed minimum in neg, an addition of one to the signed maximum, and data-bound addition over a maximum signed Integer each returned unsupported-feature at 1 row but resource-limit at 9,000. Both the private preparation and the prepared API returned the same classifications. Neither returns result rows. A [fractional Number control](fractional-controls.txt) with the filter removed and a valid Number role and a [retained disjunctive guarded constraint](guarded-controls.txt) also reproduced this ordering. The first malformed fractional test is recorded separately from the valid reproduction. The source renderer rejects these inputs before native execution at a lower work estimate. The approved C2 range-proof and refusal-priority requirements warrant a general fix. The Soufflé maintainer owns reuse of the bounded renderer admission and range proof before conflicting work refusal at the new phase's approved scope. Preserve input and execution limits.

## F2 · Public typed support versus compile budget

Blocking under the common refusal order. In the [typed budget control](typed-budget-controls.txt) use 1,025 legal clauses. Each has a different Integer threshold, with the last clause joining a link and comparing two String variables. The private preparation returns unsupported-feature; the prepared API returns resource-limit. The type-aware adapter stage is later than the common compile-budget gate. The integration maintainer and adapter maintainer must preserve shared validation, checked role bindings and refusal order, including over-budget supported controls. No new public registry entry.

## F3 · Private role identity

Reproduced hardening. [Controls](private-role-controls.txt) changed a covered empty base role name and a derived role name in private plans with otherwise valid source clauses. Both raised KeyError. A forged derived primitive returned malformed-result. A normal validated model returned a complete empty relation. The earlier nonempty base role control refused malformed-result. The source role schema must be checked for all selected relations and heads when preparing a private bundle without relying on populated rows. The private adapter maintainer owns this in the new repair, with integration maintaining consistent shared role resolution under #443.

## F4 · Process memory

Evidence gap. The current reports give separate cumulative counters, no observed simultaneous process-tree peak or exact process census. GLM and Qwen ask for better evidence. An independent external process-tree observer run has been started on beast-3 with the unchanged round-ten source and exact driver inputs. Retain the limits of sampling, including short-lived and reparented processes, and repeat on the eventual repaired candidate. No total memory ceiling claim.

## F5 · Timing context

Resolved as reporting clarification. The results explicitly state that final focused checks overlapped the benchmark. The medians are pooled individual-head elapsed times during that load. No speedup or production latency promise follows. Use a separate quiet measurement on the final repair candidate if a speed comparison is needed.

## F6 · Delta scope

Resolved. The [complete changed paths](application-files.txt) list the 12 application and inventory paths at 4c40eb71 compared with 7c7de0e9. Four generated component/catalog pages are omitted from the application diff in the packet. The strict checks count all twelve paths. No benchmark driver or input-generator change occurred. All frozen digests, case outcomes and fit sizes matched prior measurements.

The phase owner keeps the private milestone open until F1 and F2 are corrected and the new close decision is supported by four valid reviews. Retain #443. No publication or merge.
