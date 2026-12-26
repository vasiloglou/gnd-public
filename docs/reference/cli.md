# Find the right command

Use this page as a task index. The installed `--help` is the complete argument
reference for your version. Uppercase names below are placeholders for files
you have authored; these forms are contextual, not a script to paste as a unit.
For complete runnable examples, start with [BookRec](../bookrec/01-model.md),
[expenses](../expense/01-model.md), or the [quickstart](../quickstart.md).

The root option `--disclosure internal|customer` goes before the subcommand
(`gnd --disclosure customer check …`) and sets the
[disclosure mode](disclosure.md) for that invocation; `GND_DISCLOSURE` sets it
for a process. It is accepted only at the root.

## Models and facts

| Command form | Result |
|---|---|
| `gnd validate MODEL --format json` | Structural and semantic model validation |
| `gnd validate MODEL --document DOC` | Also re-hash an unattended model's source spans over a declared document |
| `gnd validate MODEL --document DOC --require-documents` | Exit 3 unless every source span of an unattended model was re-hashed; without the flag, unchecked spans are counted in one `unattended:spans-unchecked` warning |
| `gnd validate MODEL --trace` | Text report of transition digests and obligations, without evaluating a walk |
| `gnd check MODEL POPULATION --format json` | Snapshot constraint and derivation findings |
| `gnd check MODEL POPULATION --rule-ids --format json` | Report version 15: each verdict carries its rule's declared id and remedy when present, else its position and `null` ([rule-check report](rule-check-report.md)) |
| `gnd check MODEL POPULATION --baseline BASE --format json` | Marks each violation new or standing against BASE; exit 1 only for new must-hold violations, while vacuous and undecided rules keep their own exits ([how-to](../how-to/adopt-rules-with-a-baseline.md)) |
| `gnd check MODEL POPULATION --allow-vacuous --format json` | Exits 0 when vacuous rules are the only shortfall |
| `gnd check MODEL POPULATION --guarded-diagnostics --format json` | Reports guarded binding counts, first empty positive atoms and `any_of` failures. See [rule-check reports](rule-check-report.md). |
| `gnd check HEAD POPULATION --baseline-model BASE --format json` | Compares offending findings by rule ID across editions. See [rule-check reports](rule-check-report.md). |
| `gnd check MODEL POPULATION --admission --format json` | The check plus an asserted-occurrence admission partition |
| `gnd check MODEL --populations DIR` | Batch checking of population files |
| `gnd check MODEL --pre PRE --steps STEPS --post POST --format json` | Audit of a declared operation walk |
| `gnd check MODEL --pre PRE --steps LOG --format json` | Judges a log of tool calls, with the trace rules of the model ([how-to](../how-to/audit-tool-calls.md), [exits](formats.md#call-logs-and-trace-rules)) |
| `gnd compose` with a `resolution` entry | Verify source evidence and cross-source identity decisions ([resolution](composition.md#resolution)) |
| `gnd check MODEL COMPOSED --composition RECORD --sources DIR` | Re-derive a composition, then check it with lineage ([composition](composition.md)) |
| `gnd verbalize population MODEL POPULATION --format jsonl` | Deterministic sentences for supplied facts |
| `gnd compose MODEL DIR --out COMPOSED --record RECORD` | One population from several anchored sources, with a value-free record |
| `gnd diff MODEL_A MODEL_B --populations DIR --format json` | Bounded comparisons over a shared vocabulary; names each changed operation, precondition and dynamic rule |
| `gnd coverage MODEL --check REPORT --format json` | Model-element claims and cited evidence; flags select evidence families |

Use `--anchors PATH --document PATH` for snapshot source anchoring; the
sidecar format is in the [anchor sidecar reference](anchors.md).
Check-family reports normally apply declared redaction; `--unredacted` requests
the value-bearing view. The disclosure mode can grant or refuse that request;
see [what customer mode refuses](disclosure.md#what-customer-mode-refuses).
`validate --trace` is a text surface: JSON validation
does not add trace fields.

## Questions and needs

These commands build a model from the questions it must answer. See
[Build a model from questions](../how-to/build-a-model-from-questions.md).

| Command form | Result |
|---|---|
| `gnd needs check MODEL NEEDS` | Checks a typed needs file against a model |
| `gnd needs review MODEL NEEDS` | Reports a value fixed by a need that the closed list of its role does not allow |
| `gnd catalogue check MODEL` | Checks the catalogue of a model's closed lists |
| `gnd accept MODEL POPULATION --view VIEW` | Reports mandatory exclusions and writes the accepted view |
| `gnd rules check MODEL RULES --population VIEW --cases CASES` | Checks question rules against independent cases |
| `gnd score MODEL --rules RULES --cases CASES --expected EXPECTED --extracted EXTRACTED --scoring SCORING` | Measures raw extraction and accepted question answers |

## Project generation and change

| Command form | Result |
|---|---|
| `gnd consolidate candidates MODEL [--inventory] [--nominations FILE] [--document FILE ...] [--max-items N] [--max-pairs N]` | Ranked consolidation groups with source locations. Use `--inventory` for semantic discovery and `--nominations` to submit the skill’s model-bound assessments. Repeat `--document FILE` for cited source passages. See the [nomination wire reference](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-consolidate/references/nominations.md). Defaults are 20,000,000 charged items and 1,000,000 distinct name pairs. Exit 0 means complete, including zero groups. Exit 19 returns partial JSON and a warning on stderr. Unseen groups can outrank the reported groups. Increase the limiting option and rerun. Work counts apply to discovery after input validation. In ordinary discovery, a declaration count rules out insufficient budgets before index setup. Fresh nominations undergo structural and source verification first. For viable budgets, model loading and index construction also use memory proportional to the input. |
| `gnd consolidate candidates A B [C ...] [--inventory] [--nominations FILE] [--mappings FILE] [--document FILE ...]` | Compare verified source models or supply one v2 union envelope. The report identifies each declaration, role and observation by origin. Fact proposals show the affected rows, qualifiers, proposed drops and unresolved choices. The same discovery limits apply across input forms. [Multiple-source reference](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md). |
| `python -m gnd.evolve.consolidation A B --review-dir DIR --mappings FILE --destination OUT` | Add `--preview` for the proposed model, source projections and approval subject. Use `--approve FILE` to record a named reviewer's decision, then `--publish` or `--recover`. Supply the same documents and publication choices used for the preview. [Publication contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md). |
| `gnd codegen MODEL --out DIR` | Derived project files and initial extension structure |
| `gnd conformance MODEL DIR --format json` | Static integrity, currency, structure and architecture findings |
| `gnd evolve preview MODEL PROPOSAL --workspace ROOT --records DIR --out PREVIEW [--policy additive --populated FT --check-population FILE] [--shape-report] [--previous-include ID=PATH]` | Immutable proposal preview for review; the [additive policy](evolve-policy.md) refuses non-additive operations, and [admits a constraint on clean data](evolve-policy.md#admitting-a-constraint-on-clean-data) with `--check-population`; the [shape report](evolve-policy.md#shape-report) lists same-shaped fact types |
| `gnd evolve apply MODEL PROPOSAL --preview PREVIEW --workspace ROOT --records DIR [--policy additive --populated FT --check-population FILE]` | Model publication and linked-project rechecks; repeats the preview's policy and population check |
| `gnd evolve finalize MODEL PENDING --workspace ROOT --records DIR` | Completion of an interrupted published evolution |
| `gnd discover MODEL POPULATION --out PROPOSAL --report REPORT --actor ID --requested-at 2026-10-24T12:00:00+00:00` | Candidate constraints observed in one population, as a reviewable evolve proposal plus a report; `--families fact-type` opts in to proposing fact types from generic rows; `--type-evidence` writes their evidence, and `--type-evidence-in` with `--duplicate-judgements` or `--shape-judgements` renders a skill's verdicts ([contract](discover.md)) |
| `gnd recovery inventory ROOT --source SRC --tests TESTS --out INVENTORY` | Bounded static census of explicitly selected roots |
| `gnd recovery verify ROOT REPORT` | Recheck a recovered-model bundle and source evidence |
| `gnd import rai-orm RAI_MODEL --out DIR` | Import of the supported RAI ORM input profile and evidence |

Model authoring and recovery interpretation are agent/human workflows, not
automatic side effects of validation. See [evolution and recovery](../guides/evolution-and-recovery.md).

## Data and documents

| Command form | Result |
|---|---|
| `gnd synth MODEL --out CORPUS --class all --seed 17` | Supported labeled synthetic populations and provenance |
| `gnd measure MODEL --populations CORPUS --format json` | Per-constraint false-pass, false-fail and undecided rates |
| `gnd measure MODEL --labels MANIFEST --format json` | The same rates over populations you labelled yourself, or class-mode agreement counts ([contract](measure-labels.md)) |
| `gnd export ilp MODEL --labels MANIFEST --target popper --out DIR` | Background facts, examples and modes for an ILP learner, from a class-mode label manifest; `--target` is `popper`, `neutral`, `ilasp` or `rules` ([contract](ilp-bridge.md)) |
| `gnd export ilp MODEL --population POPULATION --target amie --out DIR` | One unlabelled population's binary fact types as typed triples for a rule miner ([contract](ilp-bridge.md#amie-style-miner)) |
| `gnd import ilp-rules MODEL CLAUSES --labels MANIFEST --reported-coverage RUN --target popper --out PROPOSAL` | Learned clauses as induced, advisory guarded constraints, admitted only when GND's coverage equals the learner's; `--target` is `popper`, `neutral`, `ilasp`, `llm` or `rules` ([contract](ilp-bridge.md)) |
| `gnd import mined-rules MODEL RULES --population POPULATION --reported REPORTED --target amie --out PROPOSAL` | A rule miner's rules as induced, advisory guarded constraints, admitted only when every count equals the miner's and every rule holds ([contract](ilp-bridge.md#amie-style-miner)) |
| `gnd extract MODEL --out ARTIFACTS [--guidelines]` | Offline schema/vocabulary bundle for a separate extraction workflow; `--guidelines` adds a constraint-blind per-fact-type guideline file |
| `gnd flatten MODEL --out DIR [--format json]` | Write an include root's flat model and its versioned record (`gnd-flattening/1` for v5, `gnd-flattening/2` for v6), temporal roots included ([include routes](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md)) |
| `gnd verify MODEL POPULATION --artifacts ARTIFACTS --format json` | Bound extraction-handoff validation followed by checking |
| `gnd verify MODEL POPULATION --no-extraction --format json` | Explicitly check directly authored, unextracted facts |
| `gnd doccheck MODEL MANIFEST --artifacts ARTIFACTS` | Validation of a rendered document's obligations |
| `gnd fidelity MODEL --cases CASES --artifacts ARTIFACTS --format json` | Per-fact-type extraction fidelity over retained cases |

## Experiments, review, and orchestration

| Command form | Result |
|---|---|
| `gnd exp init EXP-001-example --out DIR --kind data-driven --question Q1=TEXT` | New experiment spec with a named question |
| `gnd exp validate EXPERIMENT` | Structural validation of its spec |
| `gnd exp author-expectation ...` | Author and bind an exact expected output; see command help before use |
| `gnd exp run EXPERIMENT --adapter codex` | A legacy-adapter session under the authored contract |
| `gnd exp run EXPERIMENT --adapter-policy POLICY` | A declared-policy session under the authored contract |
| `gnd exp close EXPERIMENT` | Completeness gate for questions/evidence and kind-specific obligations |
| `gnd judgments check MODEL POPULATION --policy POLICY --receipts RECEIPTS --trusted-root ROOT --format json` | Evaluate saved external opinions and evidence floors; an include root is resolved as `gnd check` resolves it ([include routes](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md)) |
| `gnd review panel ...` / `gnd review panel-light ...` | Explicit advisory reviewer run; inspect help for the selected artifact kind |
| `gnd review finalize ...` | Validate and render a supplied synthesis against retained reviewer evidence |
| `gnd solve MODEL --workspace DIR ...` | Gated selected CLI station sequence and walk log |

A session adapter may invoke a configured external tool or provider. Those
prerequisites and credentials are separate from deterministic tutorial runs.

## Proofs, exports, and skill installation

| Command form | Result |
|---|---|
| `gnd witness MODEL POPULATION --targets REQUEST` | Redacted finite-witness result (raw under `internal`) |
| `gnd witness MODEL POPULATION --targets REQUEST --raw --out CERTIFICATE` | Explicit new raw certificate; refused under `customer` |
| `gnd replay MODEL POPULATION CERTIFICATE --json` | Independent finite inference replay |
| `gnd witness-count MODEL POPULATION --request REQUEST --raw --out CERTIFICATE` | [Bounded COUNT membership](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-export/references/count-witness-contract.md) for one covered group |
| `gnd replay-count MODEL POPULATION CERTIFICATE --request REQUEST` | Independent COUNT membership replay, including a covered empty group |
| `gnd witness ... --composition RECORD` / `gnd replay ... --composition RECORD` | Version-2 witness of a composed population, traced to its sources ([composition](composition.md#trace-a-derived-fact-back-to-its-sources)) |
| `gnd witness-view CERTIFICATE --json` | Non-replayable presentation of a certificate |
| `gnd why-not MODEL POPULATION --fact-type ID` | Where each clause of a derivation stops, values redacted (raw under `internal`) |
| `gnd why-not MODEL POPULATION --fact-type ID --row REQUEST` | Where a derivation stops for one claimed row, with values spelled differently counted; values redacted |
| `gnd export souffle ...` / `gnd export lean ...` / `gnd export pyrel ...` | Selected bounded export profile |
| `gnd export ossie MODEL --out OUT` | An Ossie ontology, its sidecar and loss report, a semantic model and a mapping. Options: `--format`, `--loss-report`, `--strict`, `--ontology-only`, `--physical-binding FILE`, `--max-output-bytes N`. [Rules](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#ossie-interchange) |
| `gnd import ossie ONTOLOGY --out MODEL` | A GND model restored from an Ossie ontology, with an import report. Options: `--loss-report`, `--max-input-bytes N`. [Rules](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#ossie-interchange) |
| `gnd install --project` | Copy packaged skills to project discovery roots |
| `gnd doctor --project` | Diagnose installed skills and shadowing across scopes |
| `gnd install --sync` | Refresh standard roots with existing installation receipts |
| `gnd uninstall --project` | Remove managed skills while preserving user edits |

`gnd export pyrel` exits `3`, with no output file, for every model that
`gnd validate` rejects, in all three modes. That includes a model whose
reference population files are missing or changed: keep them beside the model.
See [PyRel export exits](../runtimes/pyrel.md#export-a-standalone-policy-audit).

The readable PyRel rules profiles (`gnd export pyrel --rules duckdb` and
`--rules lqp`) lower simple guarded antecedent filters and finite membership
on bound Integer, String or Boolean variables. DuckDB reports unresolved
negative filters by rule when claimed relations lack coverage. The LQP
execution profile requires coverage before it evaluates those filters. Unsupported terms, existential
membership, disjunctions and plans with the new clauses receive named
refusals. The embedded PyRel checker profile also refuses the new clauses.
Lean and Soufflé refuse unsupported guarded forms. Ossie's loss report
names which rules remain in the source sidecar. Strict Ossie export
refuses those rules.


## Interpret exits in the command's context

Snapshot check and verify bands are `0` pass, `1` alethic failure, `2` vacuous,
`3` invalid input, and `4` indeterminate. A witness band `2` instead means
missing, unknown, or unsupported targets. A why-not band `0` means an answer
(`blocked` or `derived`), `2` an unsupported rule and `4` an unavailable term
or a work limit. A session band `15` means
nonacceptance; conformance band `13` means drift; closure band `14` means
incomplete obligations; solve band `17` means a halted walk.

General command refusals may use `64` for usage, `66` for missing inputs,
`70` for internal faults, or `74` for I/O. Consult the command report/help
rather than assigning one universal meaning to every nonzero exit.
A request for values refused by the disclosure mode exits `3` with nothing on
stdout. A misspelled or repeated `--disclosure` is a usage error, `64`.

The authoritative parser lives in
[cli.py](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/cli.py).
CLI composition does not enlarge the stable [Python API](python-api.md),
whose function list is the one count of record.

Shared-vocabulary models use the canonical
[model includes contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#model-includes-version-5).
`gnd verbalize model MODEL` reads the composed model and identifies its includes.
The subtype sentence names its parents and explains how instances are identified.
For example, a Student with its own StudentNumber renders as “Student is a kind of Person, identified by StudentNumber.”
Use `gnd verbalize model MODEL --for-growth` for canonical UTF-8 JSON containing
the composed vocabulary and constraint signatures for a growth prompt.
For an edition update, see the
[expense walkthrough](../how-to/shared-expense-policies-commands.md#review-edition-2)
and the evolution contract linked above; `--previous-include ID=PATH` supplies
verified historical bytes when the old edition is unavailable.

### Consolidation candidates

The candidate report distinguishes group membership from evidence. A stable group ID covers the signal, element kind and sorted member IDs. Its evidence digest covers the public names, roles and located observations shown in the report. Reordering declarations preserves both identities. Sample values participate in the singleton count internally. The report carries row positions and source locations so a reviewer with the model can inspect them.

A near-name comparison uses shared character trigrams. Each distinct comparison consumes one pair; revisiting a posting consumes item work. An incomplete report names the exhausted budget. Unit and counted-noun signals are suggestions for review. Explicit unit-based references identify their measure directly. Lexical detection requires a recognized multi-letter unit.


### Listing experiment trials

Run `gnd exp list DIR --format json` to recursively list experiment directories
in stable path order. Each row reports the relative path, declared ID, kind,
title, status, close exit code, disposition, work location, cost category and
spend decision. An open experiment can appear in a successful listing. An
invalid record has status `invalid` and its close exit code. The command reads
the same records and evaluates the same obligations as `gnd exp close`.
Directory symlinks below DIR are skipped. The command writes no experiment files.

`gnd exp init` creates a version 2 spec. Use `--location BRANCH` for a branch
name or other work location. Use `--cost paid --spend-decision ID` to record
spending authorization. Both values are declarations. GND treats the location
and decision as opaque text. Unpaid trials can omit cost or use `--cost unpaid`.
In CONCLUSIONS.md set the top-level `disposition` to `kept` or `dropped`.
A missing disposition keeps a version 2 trial open (exit 14). Earlier unversioned
specs retain their existing closure rules and list an unrecorded disposition as null.
