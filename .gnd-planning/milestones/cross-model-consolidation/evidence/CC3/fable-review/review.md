# CC3 phase diff review: verdict is request changes

**Evidence labels.** **[V]** verified by reading the diff alone. **[T]** an input I constructed and traced through the diff; any dependence on code outside the diff is stated. **[U]** needs code outside the diff or execution, neither available here. Nothing was run, and the CC3 fixtures, frozen answers and CC2 close record are not in the patch, so I could not confirm they exist or were frozen before implementation.

## Blocking findings

**1. The preview cannot be reviewed; the approver signs hashes. [V]**
`publication.py::_prepare` returns the approval subject, an effects summary and `files` as name-to-sha256 only. On `--preview` the built bytes are discarded.
- The spec requires the preview to include every carried declaration, selected and residual row, target constraint and the source-specific consequences.
- `cross-model-inputs.md` tells the reviewer to check the origin table, carried facts, residual rows and qualifiers, none of which they can see.
- `effects` omits residual rows, rule lifts and per-source consequences.
- Preview also creates a permanent `.gnd-consolidation-lock-*` file in the destination parent.

**2. An approved drop is still published whenever the source fact is carried for its constraints. [T]**
- Input: source B's `metric(method, benchmark, value, setting)` has an inline uniqueness constraint, or B's composed model has any model-level constraint, including a seed one. The mapping gives `setting` disposition `drop`.
- Trace: in `publication_model.py::Destination.mapped`, `original.get("constraints") or source.model.constraints` is true, so `keep` is all rows. `carried(..., witness=False)` then copies every declared role of every row.
- Result: `model.orm.json` and the merged rendering contain the `setting` values. Meanwhile `approved-losses.json`, `effects.drops` and `views/<B>/projections.json` assert the projection is lost.
- `test_approved_drop_accounts_for_remaining_qualifiers` inspects only the projection, so it cannot see this.

**3. Type, unit and key-scheme validation is skipped on the main path. [T]**
- **Existing-type players.** Input: I.Method keyed by `MethodName`, J.Method keyed by `Code`, disjoint values, reviewed player set to I.Method's alias (the shape every `scenario()` test uses). `_general_player` takes the `name in self.names` branch, which compares only `kind`. J.Method becomes a subtype of I.Method and J's codes are published in a role identified by method name. No identity pair is needed, so `SourceIdentities` never checks either.
- **Value players.** Both branches compare only `primitive`, `precision` and `scale`. A percentage with unit `%` and a fraction with unit `1` merge into one unit-less role, so 93 and 0.93 become comparable. `publication_keys.py` itself reads `unit`, so the attribute exists. Value constraints are dropped the same way.
- **Generated entity players.** The reference is hardcoded to `mode: "popular"` with `min(refs)` as the value type. A second call with a different player subset raises "inconsistent identification" on a legal mapping.

**4. Equal keys can never stay separate; the build refuses instead. [V]**
The spec says to keep source-qualified individuals separate until a reviewed pair authorizes unification. `SourceIdentities` sets `target_value = source_value` unconditionally and raises on equal keys in a shared domain.
- A reviewer who judges A's "Alpha" different from B's "Alpha" has no publishable outcome.
- `test_restricted_authorship_recovers_broader_view` rewrites fixture keys to avoid the case.
- Identity conversion is the identity function, so the evaluator's conversion check is vacuous.
- `identities.json` never records which individuals were unified.

**5. A stale intent wedges the destination permanently. [T]**
- Input: approve preview P1, publish, crash before rename (or hit "inputs changed during publication"). Then re-accept a correspondence or bind a successor, preview P2, approve, publish.
- Trace: in `publication.py::_locked` the P1 intent is found and approval P2 exists, but `receipt_sha` differs from `intent["receipt_sha256"]`. It raises "publication intent differs from the current approval". `--recover` takes the same path.
- Nothing removes an entry from `intents` except completion. The orphan stage, a complete tree with a receipt for a withdrawn approval, stays beside the destination.
- The crash tests recover only under an unchanged approval.

**6. Constraint preservation is unproven and in places lost.**
- **Seed constraints vacated. [T]** Seed model-level constraints are skipped by the `origin == "model"` filter, while a source's seed-fact rows move to per-source `source-seed-view` facts. Those constraints now range over empty seed facts. Cross-source contradictions under a seed rule also go undetected.
- **Partial population. [T, conditional on inline cross-fact rules]** With no model-level constraints, a restricted mapped fact Y is carried with residual rows only. Another fact's rule referencing Y is evaluated against the partial population.
- **No constraint accounting. [V]** Occurrences are counted; constraints are not. If the provenance token is not literally `"model"` or the address is not `$.constraints[i]`, root constraints vanish silently.
- **Field allow-list. [V]** `translate_rule` treats six key names as the complete set of model coordinates and `expression` as opaque. Any other reference key passes through untranslated, and unknown ids raise `KeyError`. Object-type constraints are never translated. Constraint ids bypass `allocate`.

**7. The validated model is an in-memory surrogate, not the staged tree.**
- **[V]** `validate_destination` calls private `_composed_view` with `root=` the review directory and `historical=` pin bytes. The staged tree is never loaded through the public loader. No test runs the spec's `gnd validate OUTPUT/model.orm.json --document … --require-documents`.
- **[V]** Pins come from `bundle.sources[0].model._included` only, renamed `seed{i}`. Another source's pins are excluded from `object_types` but never shipped.
- **[T, conditional]** The pin extension rule is `.json` if the path ends with `.json`, else `.yaml`. A pin named `seed.JSON` or with no extension is re-parsed as YAML.
- **[U]** `verbalize_population.py::validate_model_object` now skips structural and semantic validation for every composed model, for all callers. Whether `_model_warnings` raises on semantic errors, and whether ordinary loaders set `_composed_vocabulary_digest`, decides whether this is a relaxation or a regression. It has no test.

**8. The oracle and renderings cannot see whole classes of output.**
- **[V]** `views/<sha>/model.txt` renders the original source model. It cannot reveal added `subtype_of`, renamed types, lost units or rescoped rules.
- **[V]** `project_issue_answers` and `_views` iterate occurrences only. Target rows with no binding are unchecked: constraint-carried duplicates, lifted-fact rows and any fabricated row.
- **[V]** The oracle is keyed by `label/fact/row` in a dict. Multiple spans per row collapse, so it does not compare with cardinality.
- **[V]** It reads raw JSON and the side-table span, not the loaded model's `sample_spans`.
- **[V]** It is a near-copy of `_views` and consumes builder-authored bindings. A wrong reading or role type passes.
- **[V]** There are no official-rendering tests beyond one substring check, though the spec requires them in this module.

## Significant findings

**9. Provenance the documents cannot support. [V]**
- A lifted rule is a reviewer generalization. It is published with both sources' rule spans in a `reviewer: "none"` unattended root.
- The same applies to generated result types, general players and injected `subtype_of` links.
- `kind: "prose"` and `reviewer: "none"` are hardcoded for any unattended sources.
- `_measure` attaches every occurrence in the publication as `source_witnesses` to a failing constraint. The test asserts only that the key is present.

**10. Correspondence currency is weaker than the spec's recheck.**
- **[V]** `_accepted` matches on `claim` only. It does not compare `evidence_sha256` or `group_id`.
- **[V]** The builder uses the proposal's `players`, never the decision's `approved_players`.
- **[U]** Whether `_claims` covers dispositions and selected rows decides whether a stale accept can authorize a changed mapping or a grown successor.
- **[V]** The pre-rename recheck reuses the journal read at entry.
- **[U]** Its soundness depends on `step_bundle` taking the same directory `flock`.
- **[V]** The conflicting-leave branch is unreachable in tests; the leave test fails earlier on the accept count.

**11. Reading rewrite in `Destination.carried`.**
- **[T]** Forward placeholders are assigned positionally with `next(tokens)`. Roles `[paper: Paper, author: Person]` with reading `{Person:author} wrote {Paper:paper}` become `{Paper:author} wrote {Person:paper}`.
- **[V]** More placeholders than roles raises a bare `StopIteration`.
- **[V]** An unqualified inverse reading is refused.
- **[V]** `_new_fact` interpolates reviewer-supplied target and player names unescaped. A target named `win:loss` yields `{win:loss result:result}`.
- **[U]** Which of these shapes the grammar permits.

**12. Symlinked destination parent. [T, conditional on `retained_root`]**
With `--destination /tmp/out` on macOS, `os.stat(parent, follow_symlinks=False)` returns the link while `fstat(parent_fd)` returns `/private/tmp`. The check fails after the intent and stage are written, and finding 5 then applies. pytest resolves `tmp_path`, so the tests cannot hit it.

**13. Ring lifts. [T]**
`lifted_rules` renames roles for mandatory and uniqueness rules but not ring rules. It also demands equal declared-order projections. With I `beats[winner, opponent]` and J `beaten_by[opponent, winner]`, both asymmetric, the lift is refused as "directions differ". That is the inverse-form case the spec cares about.

**14. Deny-lists where allow-lists are needed. [V]**
- `_measure` refuses only `unchecked` and `fail`. Any other non-pass alethic verdict publishes.
- Only `operations`, `deontic_notes` and `rejected_proposals` trigger refusal. Other top-level sections, such as `reference_populations`, are dropped silently.

**15. Destination contents short of the spec. [V]**
- The origin map lacks generated ids: general players, result types and constraint id rewrites.
- Role mappings exist only implicitly in bindings.
- The reviewed proposal is not staged.
- Receipts live in an unchained side file, not the ledger.
- Drops are bound only through `effects_sha256`.

**16. Missing probes. [V]**
- Affected-constraint change with a prior approval.
- An existing different destination.
- A source alias.
- Transitive-identity refusal.
- Mandatory participation.
- Seed-attached constraints.
- Unsupported checking.
- Mixed-provenance refusal.
- A partial stage.
- CC3 cases through the union forms.

Several assertions also match almost any refusal, for example `"approval" in error`.

## Four forms and unrelated edits

- **Four forms. [V]** Equality is shown only for the issue fixture, via `files_sha256`.
- **Order sensitivity. [U]** `sources[0]` pins, `self.constraints` append order and last-wins `docs` are order-sensitive unless `bundle.sources` is canonical.
- **Unrelated edits. [V]** Any edit to any source changes its digest. That invalidates the choices `subject` and every endpoint `origin`, and it changes every `gnd_<digest>` name, result ID and `model_id`.
- **Row coordinates. [V]** They are positional. An inserted row silently re-points `identity_pairs` and `same_results` once digests are updated. Equal-valued rows, as in the equal-percentage case, would then merge without tripping the value check.
- **Lineage. [V]** It carries decisions but not publication choices.

## Refactoring and wasted work [V]

- **Repeated work.** The full `_prepare` (discovery, build, checker, all renderings, per-source views) runs twice per publish. Roots are read twice inside it.
- **Per-row cost.** `SourceIdentities` calls `reference_value_types()` and reverse-scans aliases for every row and role.
- **Duplicated output.** Any model-level constraint duplicates every mapped row. Lifted facts duplicate them again.
- **Private imports.** `_claims`, `_CAP`, `_JOURNAL`, `_missing_artifact`, `_rename_noreplace`, `_composed_view`, `_PLACEHOLDER` and `_model_warnings` are imported across modules.
- **Duplicated logic.** `_accepted` re-implements ledger verification that the decision driver already owns.
- **Coupling.** The argparse namespace is threaded into `_prepare`. `Destination` gains `identities` and `result_ids` only in `build`. `lifted_rules` drives builder internals.
- **Records.** `COMPONENTS.md` has no tests line for the new module and stale `in` and `out` lines. The new `gnd_layers.json` entries are out of order.

## Verdict

**Request changes; do not record this phase as independently reviewed.** Findings 1–8 each break a stated spec requirement. The exclusive rename, the receipt-bound `_inspect`, route binding and the internal `_views` source round-trip are sound as far as the diff shows. The [U] items need the regression suite and the out-of-diff loaders before close.
