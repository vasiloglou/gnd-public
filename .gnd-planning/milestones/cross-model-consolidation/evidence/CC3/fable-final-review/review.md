# CC3 independent phase review — head `1d7557a2`

**Disposition: not ready to close.** Nothing I found contradicts the four case outcomes, but two evidence blockers and one constraint-scope defect remain. This is a read-only review: nothing was run, and every behavioural claim below is by code inspection.

## Blockers

### B1. Close evidence does not describe the head (evidence)
- **Where:** `evidence/CC3/verification.json`, `notes/CC3-status.md`.
- **Actual:**
  - Status is `open`, implementation `5d091d26`, 34 focused tests. The head has 37 publication tests plus 5 measurement tests.
  - The 1088-test regression predates the partial-stage and mixed-mode probes and all reviewed-type and measurement code.
  - That later code changed shared modules: `nominations.resolve_groups`, `nomination_schema`, `cross_candidates` eligibility, `cross_review` decision fields and `verbalize_population.validate_model_object`.
  - `reviewed-measurements/publication-result.json` records 172 "affected" tests at `bc10ef29`, which is neither the head nor a full regression.
  - `independent_phase_diff` still reads "request changes"; the close panel and phase ruling are absent.
- **Required (spec item 6):** focused, regression, layer and lint results at the head or a stated code-identical commit, plus the reviewed diff, disposition, panel and ruling.
- **Repair:** rerun at the head, refresh `verification.json` and the status note, then run the close panel.

### B2. Blind verdicts are not bound to head output (evidence)
- **Where:** `tests/test_consolidation_measurement_review.py` and `test_reviewed_type_case…` in `tests/test_consolidation_publication.py`.
- **Example:** the measurement blind basis hashes equal the archived `publication-receipt.json` `files` (for example merged `model.txt` `8020a8ed…`). No test compares that inventory with what the head generates.
- **Actual:** a rendering or attribution change after `bc10ef29` would leave every test green while the reader's verdict covers different bytes. The merged official rendering has no assertion at all, although the spec asks for "source-specific and merged official rendering checks".
- **Repair:** assert `preview["files"] == json_file(CASE / "publication-receipt.json")["files"]` in both case tests, and the equivalent against `route-evidence.json` for the issue case. The inventory is route- and destination-independent, so this is one line each.

### B3. Source-scoped mandatory rule widens over a shared seed player (correctness, Medium)
- **Where:** `publication_model.Destination.carried` with `publication_rules.translate_rule`, checked in `publication_checks._measure`.
- **Example:** A adds `{"type":"mandatory","role":"method"}` to `logged`, whose player is the seed `Method`. Every A method has a note. B contributes Beta, Delta and Kappa as subtypes of the same seed `Method`.
- **Actual:** the rule is copied with only its coordinates renamed, so in the destination it ranges over B's individuals too.
  - If alethic, publication refuses as a "destination constraint" failure although neither source violates its own rule.
  - If deontic, publication succeeds with a wider obligation and a warning attributed to B's occurrences, with no `lift_constraints` approval.
- **Required:** "preserve source-specific attached constraints and scope"; widening needs a reviewed lift or a scoped refusal.
- **Why untested:** `_merge_equivalent` already guards this for equivalences, and seed facts are scoped per source, but seed-owned players are not. `test_mandatory_and_unique_paper_authorship_stays_source_scoped` passes only because `paper` is root-owned.
- **Repair:** refuse, with a scope-specific message, when a carried rule that ranges over a type's whole population (mandatory, subtype totality or exclusion) has a seed-owned or common player populated by another source. Add alethic and deontic tests. If the owner prefers to record this as a limit, the deontic case must still refuse.

## Non-blocking findings

| # | Where | Ordinary example | Actual vs required | Severity |
|---|---|---|---|---|
| N1 | `Destination._merge_equivalent` (`provenance_metadata` in the structure digest) | Two attended sources each declare `Benchmark` as String, with different `user_quote` text | Refused as "matching reference and declaration semantics". The documented rule is "identical scalar representation". Compare representation only and keep both provenance records in `source_definitions`. | Low–Medium (safe over-refusal, misleading message) |
| N2 | `Destination.carried`, inverse branch | `"inverse_reading": "{Work} was written by {Name}"` | Whole publication refuses with "inverse template needs a named source binding". Disposition 11's "plain binary inverse can retain its prose" holds only for placeholder-free inverses. I could not open the validator to confirm this form is legal input. Clarify the disposition and add a test for each inverse form. | Low |
| N3 | `carried` reading rewrite and the membership reading in `mapped` | Object type named `Score: F1` | The name is spliced into `{…}` unguarded. `_new_fact` falls back to the ID for `{`, `}` or `:`. Reuse that guard. | Low |
| N4 | `nominations.resolve_groups`, then `Destination.__init__` | Equivalence of a root value type with a pinned seed value type | Nomination and decision are accepted, then preview refuses "requires source-owned declarations". Refuse at nomination or document it. | Low |
| N5 | `verbalize_population.validate_model_object` | Any model with includes | The new early-return branch on a shared verbalizer has no dedicated test, such as a mutated composed model still being refused. | Low (evidence) |
| N6 | Disposition 12 | Symlinked destination parent | Code is present (`retained_root`, `samestat` before rename); no test in the diff. | Low (evidence) |

## Checked and found sound

- **Production entry points.** `consolidation.main` routes all four actions through `publication_step`. It refuses publication without `--review-dir`, with `--decision` or `--group-id`, or against a source alias or existing destination. Preview returns contents and digests without creating the destination lock.
- **Approvals through restart.** The approval subject binds ledger, source set, route (root order or union digest), destination, decision IDs, choices, effects and files. State is reloaded from disk on every invocation. Publish re-prepares after staging and before rename. Recovery requires the matching intent and receipt and a current approval before retrying. Superseded or partial stages are left on disk, as disposition 5 records.
- **Same-typed role binding.** `source_player_signatures` reads the full declared signature. An incomplete `approved_source_players` is refused, and so is one built from a mapping that omits a role. The destination approval binds the decision ID.
- **Individuals under merged types.** `_player_schemas` includes each type in its own ancestor closure, so equal keys under a merged entity type still require an identity pair. Non-clique pairs refuse.
- **Seed pins.** `load_bundle` enforces identical pin sets across roots, so taking includes from `sources[0]` is safe.
- **Repeated sample tuples.** Legal, and handled: target rows deduplicate while every occurrence is retained and accounted for by cardinality.
- **Independent projections.** `_views` reconstructs each source row from live target rows and checks result identity, membership and identity records. Every target row requires an origin.
- **Form parity.** File inventories are asserted identical across both orders and both union encodings for the controls and both reviewed cases, with four distinct approval subjects.
- **Provenance.** Each membership row cites its direct sentence, and the note rule's anchor, span and artifact digest are asserted.

## Case outcomes (kept separate)

- **Original:** observations recovered; the swapped control was detected; the missing membership prose is a fixture property.
- **Corrected prose:** seven of seven supported; type equivalence and role widening were left open by that reader.
- **Reviewed types:** equivalence and both comparison signatures supported with zero contribution instances; the measurement role and scalar questions were deferred.
- **Reviewed measurements:** signatures, both scalar equivalences, seven observations, nine memberships and the note rule supported, with zero contradictions. The benchmark roster and subtype disjointness are accepted as owner-dispositioned source limits and not reopened.

## Earlier findings (1–16)

- **Resolved by inspection:** 1, 2, 4, 5 (orphan stages accepted), 7, 9 (closed by the measurement case), 10, 13, 14, 15, 16.
- **Changed:**
  - 3: key-shape compatibility is enforced; semantic compatibility remains a review matter.
  - 8: sound, but the issue-case evaluator still assumes `span_index == 0`.
  - 11: see N2 and N3.
  - 12: untested, see N6.
- **Unresolved in part:** 6. Fact-scoped rules are preserved; population-wide rules over shared players are not (B3).

## To close

1. Repair B3 with tests.
2. Add the B2 assertions.
3. Refresh the B1 evidence at the head and run the close panel.

N1–N6 can be fixed or recorded as limitations.
