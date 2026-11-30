# Final design review: #365, #372, milestone plan, CC1 spec

This covers design readiness of the supplied bytes only. The gate record, panels and prior reviews are cited but not supplied. Spec §1 says the ruling is recorded while §11 and plan §10 still frame D2–D6 and CC1-D2–D5 as proposals, so I confirm no gate approval or implementation.

## Dispositions

| Item | Disposition |
|---|---|
| CC1 | **Ready with named conditions** (C1–C5). Nothing blocks starting; C1–C3 need rulings before T5, T6, T14 and T15 can freeze expectations. |
| CC2 direction | **Ready with named conditions** (S1–S4) for its spec. |
| CC3 direction | **Ready with named conditions** (S5–S8). S5 is the one open semantic; rule on it before CC2 freezes the mapping format. |

## Owner requirements

- **Parity (D1):** Covered for A+B, B+A and both envelope encodings (plan §2 "same input", §9 parity, leave and bounds gates). The "lossless union" is the v2 envelope only; an ordinary merged model, which is #372's actual input, sits outside parity (plan, final Fable paragraph).
- **Ownership:** Covered. The skill discovers without a caller list (D1, CC1-D1, T2, T10).
- **Shared authoring/growth logic:** Covered: one v1 reader and driver, the shared traversal with byte-stable growth output (T13), and authoring renderers and reader reused in CC3. Leave stability under growth is not (C1, C2).
- **Source fidelity:** Verification at admission, suppression, decision, preview and apply is specified. Gaps are C3 and C4.
- **Transactions:** CC1 reuses existing recovery (T7). The multi-store commit is underspecified (S4, S7).

## The three named cases

1. **Method pin-only, Alpha in both roots.** This is an existing requirement (plan §9 "CC2 correspondence and keys").
   - Method coalesces once by pin digest and stays read-only; Alpha is two individuals keyed by originating root.
   - CC2 lists the collision; CC3 exits 3 with both origins unless identity is explicitly approved.
   - Open points are in S6.
2. **Identical offsets from two roots.** This is decided: one document by digest, one physical span on the row, two occurrence-table rows, and deleting either fails projection.
   - Missing test: the unidentified branch for objectified results, where two result identities share one span and each occurrence resolves only to its own.
3. **Source fact with no accepted mapping.** This is genuinely undecided (S5).
   - §2.3 ("reviewed role mapping for each source fact") and D4 imply refusal.
   - §2 ("keep the facts separate") and §4 ("facts outside an accepted overlap") imply carry-through.
   - No fixture pins it, because all four #365 facts are mapped.

## CC1 conditions

- **C1, undecided (§6 Identity; Clarifications bullet 1):** "Resolved declaration evidence" has no boundary.
  - Input: a leave cites `paper_has_author`, then growth adds one uncited row to it. Re-offer or suppression is unspecified, and T13 routes growth through this path.
  - Fix: digest the cited declaration's schema plus cited samples only, and add both outcomes to T5.
- **C2, missing test and instruction:** A v1 file is void after any mutation (§6, last paragraph), and step 4 says "reassess".
  - An agent that re-cites a different span changes the evidence digest and re-offers a left group.
  - Fix: instruct verbatim carry-forward of unchanged assessments under the new digest. Add a T6 case: leave one group, merge another, zero re-offers.
- **C3, undecided:** Three statements disagree on an absent cited document.
  - Plan §9 says mark it unassessable; T14 says refuse with file/data exits; T15 says a reviewed leave still restricts with no sidecar.
  - Input: a source-backed `distinct` leave, then a legacy invocation with neither option where near-name offers the same pair.
  - Fix: state a fail-closed restriction (contrary evidence shown as unverified, supersession still required). Choose whole-file or per-group for T14. Place document verification in the §6 normative order with one competing-failure case.
- **C4, undecided, small:** The `span` selector is ambiguous when two rows of one declaration share a span.
  - Fix: the selector denotes the physical span, resolves if at least one sample carries it, and is hashed once. Add one T5 case.
- **C5, missing requirement:** Nothing requires a cited declaration to involve its member; add a T3 refusal.
  - Also record an integration base containing `bee0334e`, and correct §9's "#371 has its own fix branch".

## CC2 spec conditions

- **S1, missing test:** Name Work/Publication/Paper split across separate roots as a parity case through the origin map.
- **S2, undecided:** Plan "CC2 mapping and identity" identifies declarations by source digest, while CC1 excludes the root digest from suppression.
  - An unrelated edit to A would orphan every leave in the review directory.
  - Fix: bind root digests to previews and publication only, and test both edits.
- **S3, phase boundary:** The "leave across input forms" gate requires a CC3 merge, and CC2 gates use "preview" while CC3 owns the byte-bound preview.
  - Fix: name CC2's preview artifact; test refusal at preview in CC2 and at apply in CC3.
- **S4, undecided:** "Ledger revision" equality would stale route 2's approval once route 1 publishes into the same directory.
  - Fix: define it as "no conflicting entry since", and test sequential destinations.

## CC3 spec conditions

- **S5, decision:** Add one sentence to §2.3/D4 and give the v2 format an explicit "carried" state. I recommend:
  - Unselected and left facts carry unchanged under their origin alias, with rows and spans, and are listed in the preview.
  - Refusal applies only to unmapped roles of selected members.
  - Add one unmatched fact to the #365 fixture on all forms.
- **S6, fixture and decision:** Three points on Alpha.
  - The §9 equal-values gate needs both roots' Alpha in one output, so its fixed decisions must include the identity approval or it contradicts the collision rule.
  - Decide whether a true homonym has any publishable outcome besides refusal.
  - Decide whether approval is per key pair ("Implementation decisions") or per rule (§2 table).
- **S7, implementation and tests:** Name the single commit point across output, mapping record, destination journal and ledger. Add an interruption before it; the plan names only the one after.
- **S8, fixture key:** Two items to freeze.
  - The positive variant declares only Method, but the third outperforms role is Benchmark in A and Metric in B; choose a general player or qualifiers.
  - Name the reviewer of record for drops and identity approvals under reviewer `none`.

## Acceptance sufficiency

- **CC1:** T1–T16 are sufficient in kind once C1–C4 add their cases.
- **CC2 and CC3:** The §9 gates are adequately phase-local; beyond S1–S8, nothing more is needed up front.
- **Residual:** Thresholds bind fixtures only. Recall on #372's 271-type model stays unmeasured (plan §1, §7), and the close record should say so.