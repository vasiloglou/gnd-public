# Review: cross-model consolidation plan and CC1 spec

**Disposition: revise both before approval.** The plan is not ready for its gate because of findings 1–5. CC1 is implementable once findings 2–5 and 10–12 are fixed. No finding calls for a redesign.

## Blocking

**1. Eligibility differs by packaging form** (plan §2 "What counts as the same input", §7; spec §6 "included declaration … refuses").
- Failure: a union `U` that includes A and B, the natural origin-preserving encoding, makes every A/B entity an included declaration. Nominations then exit 3 on `U`, while the same entities are root-owned under A+B.
- A flat `U` instead needs origin and rename fields, and §3/§5 name no format home for them.
- Fix: define eligibility as "root-owned in its origin input; shared pinned declarations ineligible in every form". Name the admissible union encodings and the origin/rename carrier as a wire format. Put both an include-form and a flat-form union in the parity gate.

**2. Nomination wire v1 cannot carry cross-model identity or replay across forms** (spec §6 wire format, CC1-D2; plan §2.2, §9 CC3).
- Failure: A and B both declare `paper`, so `["paper","work"]` is ambiguous, and there is only one `model_sha256`.
- Failure: choices reviewed on A+B and replayed on `U` hit a stale digest and exit 3. Replaying the "same reviewed choices" therefore needs a translation no component owns, and if the harness does it, the gate tests the harness.
- Fix: separate a form-independent claim identity (origin digest plus local ID per member) from the per-run byte binding (list of input digests). Make rebinding through the origin correspondence a product operation. Otherwise declare v1 single-model only and make CC2 own v2 with a compatibility test.

**3. The parity gate mixes deterministic and agent behaviour, and the inventory has no surface** (plan §9 CC2 discovery parity; spec §3 "common comparison inventory" discharged by T1/T2/T8/T10; §6 "CC2 must present this same inventory").
- Failure: no module emits an inventory and none of those tests checks one.
- Failure: "identical required groups" passes a union loader that drops a non-required B declaration, and fails a correct implementation on agent variance.
- Fix: add a deterministic inventory output to CC1 surfaces and split the gate in two:
  - canonical inventory, built-in finder candidates and eligibility for all candidates identical across the three forms, modulo the origin map;
  - agent recall of required groups per form, with pinned model ID, run count and pass rule.

**4. The blind fixture is contaminated by the shipped instructions** (spec §6 step 3 and the "Carry any limit" paragraph; plan §5 worked example, §9 "How to grade"; T2, T11, T12).
- Failure: the skill text names Paper, Work, books, editions and identifiers, which are the graded controls. A skill that pattern-matches those labels passes every CC1 gate.
- Spec §3 already forbids this for suffixes.
- Fix: grade on a domain disjoint from every shipped example, or hold out a second domain. Assert that no fixture label or passage appears in the installed skill or reference.

**5. Leave and unattended replay are unstable for `nominated`** (spec §5, §6 "Identity and ordering" and final paragraph, T6, T9; plan §4 CC1, §9 close, D5).
- Failure: leave `{paper, work}` as subtype, then merge an unrelated `{venue, conference}`. The digest changes, the skill must regenerate the file, the rationale is reworded, the evidence digest changes and the left group is re-offered.
- T6 passes only because it reuses identical bytes.
- Failure: a two-decision unattended replay needs one file per intermediate digest, but there is a single `--nominations FILE`.
- Fix: key suppression on relation, direction, citation set and resolved evidence. Exclude free-text rationale and `model_sha256`, and journal the full payload instead. Define multi-step replay.
- Test: leave G1, mutate via G2, regenerate with reworded rationale and require G1 not offered; change a citation and require it offered.
- This narrows D5's "reasons", so it needs an owner ruling.

## Major

**6. Instance identification has no decision, mapping slot or oracle** (plan §1 CC3 row, §2 key row, §4 CC2 emit list, §9, §10).
- Failure: A.Paper "P1" and B.Paper "P1" are different papers, and the types are accepted as equivalent. Silent coalescence merges their authorship, violates no uniqueness constraint and passes every gate.
- Fix: add a D7 with default "no coalescence without a recorded basis", a field in the mapping format, and a fixture run with and without the rule.

**7. The Alpha fixture avoids the hard qualifier case** (plan §6 "two equal quantities under different settings", §9 CC3 migration safety, D3).
- Failure: the two rows differ in metric and benchmark, so keying results by `(method, benchmark)` or `(method, metric, benchmark, value)` passes.
- Fix: add Alpha 90% Accuracy on Bench1 three times: zero-shot in A, few-shot in B, and no setting in B. Require three results and no setting on the third.

**8. The inverse-reading oracle is a round trip** (plan §9 CC2 parity "projecting … back"; source-questions preamble).
- Failure: a positional binding of B's inverse reading projects back to the original row through its own inverse. "Identical across forms" also accepts identical-and-wrong.
- Fix: key the answer in the target vocabulary. "X outperforms Y" in A and "Y is outperformed by X" in B must give one target tuple with two occurrences. Assert the distinct-tuple count and the target winner.

**9. The order between entity correspondences and fact comparability is undefined** (plan §2.2 "declared common supertypes", §3, §4 "independently testable", §0 immutability).
- Failure: in the authorship fixture, A.Paper and B.Work have no common supertype until A.Paper ≃ B.Paper is accepted. Accepting it through a CC1 merge mutates the bytes that CC2 previews.
- Fix: make accepted entity correspondences a bound input to CC2 proposals and have CC3 apply the bundle atomically. List the presupposed entity decisions in the restricted-overlap gate.

**10. Validation order and work charges are not observable or pinned** (spec §4, §6 "Normative order", T3, T9, CC1-D4; plan §9).
- A stale digest and an unknown member both exit 3, so T3 cannot pin their order by exit code. Assert a stable reason code.
- Failure: the item budget exhausts at group k and group k+1 has an unknown ID. The spec does not say whether that is exit 3 or 19.
- "Pin deduplication …" is a to-do, so T9's expected counters cannot be derived. Give the formula and the charge order relative to the legacy scan.
- §4 "cap group cardinality" conflicts with D4's lack of a ceiling.
- Failure: at a budget equal to `U`'s exact scan charge, A+B may exit 19 if union construction is charged to the same counter. Pin a separate counter and run exact and one-less on each form.

**11. The evidence requirement is trivially satisfiable and the example contradicts the instructions** (spec §6 wire example and citation rules; T2, T12; plan §0, §2.4).
- Failure: citing each member's own declaration as `supports` passes "evidence for each member".
- The subtype example cites no book witness, although the instructions require one.
- The closed schema omits sample-selector field names, bounds, and whether a cited declaration may be included.
- The finder takes no documents, so spans are checked only against model-recorded digests.
- Fix: non-equivalence claims need at least one citation beyond the members' own declarations. Correct the example and have T12 assert the citation resolves to the book witness. Publish the full schema and state whether documents are verified at admission.

**12. Pair conflicts are handled inconsistently** (spec §6 "Reject … same member set", "Permit a member…", "expose the disagreement"; T11 "Reject … conflicting overlapping claims").
- Failure: `{work, publication, paper}` equivalent plus `{paper, work}` subtype in one file could be admitted, flagged or refused; the text supports all three.
- Failure: a pair nominated `distinct` may still be mergeable through its legacy near-name group.
- Fix: refuse at admission when one unordered pair receives two relations. Let a non-equivalent reviewed claim block a merge of that pair under any signal. Add both cases to T11.

**13. Constraint and migration semantics are under-tested** (plan §2 fact and constraint rows, §9 CC3 constraints).
- Failure: A requires every Paper to have an author, and B has a typed Paper with no author row. Only uniqueness is gated, so the outcome is unspecified.
- The plan does not say whether eligible B rows are moved or copied. Copying doubles the occurrence count.
- The finite "converse" check is vacuous, because every target row has a source preimage.
- Fix: add the mandatory-participation fixture. State move semantics and the invariant that output occurrences equal input occurrences minus approved drops. Describe the converse check as what it actually tests: role typing and constraints.

## Sound as written

- The restricted-overlap removal oracle (one eligible row, then zero) distinguishes a wrong implementation.
- T7 covers post-publication recovery.
- The exact and one-less budget tests are sound in principle.
- Whole-file refusal under CC1-D2 is the right call.

## Limits

- I reviewed only the two supplied documents and used no tools, so I did not verify the SHA-256 values.
- I did not see the repository, the issues, the research report, the project rules or the predecessor plans.
- Findings 1, 5, 10 and 11 assume things the text implies but I could not confirm: how includes and root ownership work, whether the model format already carries origin data, what the existing evidence digest covers, and the current exit and counter behaviour.
- This is a single-reviewer reading and does not replace the owner-selected panel.
