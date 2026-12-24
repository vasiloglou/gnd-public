# Phase 1 · Prove, refute, replay and audit one release decision

Delegated approval recorded in [phase-1-gate.md](phase-1-gate.md) · December 23, 2026 · auto=true. Implemented; findings follow section 11.

## 2. Provenance

Derived from [plan r3](formal-verification-plan.md), sections 0 to 10, and issue #452 steps 1 to 4. Base for the phase diff is `92096d86`; the merge at `78e58e2e` brings in shared tooling that is not this phase's work. No review has read this spec. No earlier phase exists.

## 3. Obligations

| Source | Obligation | Discharged in |
|---|---|---|
| Plan §4 C1, select-by-id | Resolve the rule and both relations through the model and source map | §6 Selection, T1, T2 |
| C1, independent-candidate | The candidate reaches only population, extent and two relations | §6 Audit, T8 |
| C1, universal-proof | Exact universal theorem without `hard` | §6 Lean modules, T5 |
| C1, negative-control-replay | Named witness, audited refutation, GND replay | §6 Control, T6, T7 |
| C1, stale-evidence-refused | Reversed rule and renamed releases are refused before Lean runs | §6 Evidence, T3 |
| C1, bound-audit-command | One command, bound by digest | §6 Command, T5 |
| C1, distinct-outcomes | Separate outcomes and exits | §6 Outcomes, T4, T9 |
| C2, tutorial | Page extended and run as written | §6 Tutorial, T10 |
| Plan §4 planted faults 1 to 7 | Each refused for its own reason | T3, T4, T8, T9 |
| Plan §10 last row | Who runs the proved function in an application | Carried to the close |

## 4. Standing rules applied

1. **Totality.** `load_evidence` accepts any bytes and either returns a mapping of the expected shape or refuses with exit 3. It uses the exporter's bounded parser. T4 feeds it hostile input.
2. **Caps bound the work.** All native work shares one deadline and one output cap. Selection is linear in the model. T9 covers the deadline.
3. **Order.** Bundle, selection, stale binding, toolchain, compile, audit, kernel replay, witness, GND replay. T3 shows staleness is reported with no toolchain present.
4. **One walk.** One dependency walk in `Audit.lean` serves axioms, candidate reach and the module closure, for the proof and the control.
5. **One home for prose.** The contract is plan §2. The page explains it to readers and does not restate exit rules elsewhere.
6. **Measure.** The representation questions were settled by the probes in plan §1.

Decision scope: procedural. No GND model or product decision changes.

## 5. Goal

`check_decision.py prove` exits 0 with outcome `proved` on the committed example. `refute` exits 1 with `disagreement` naming REL-103. `confirm` exits 0 or 1 again on unchanged input and 3 on stale evidence. Every planted fault exits 4 or 3 with its own reason.

## 6. Design

### Reuse

| Capability | Search | Decision |
|---|---|---|
| Bundle verification with the verified bytes | `lean export proof bundle` | reuse `gnd.export.lean_io.verify_lean_bundle` |
| Bounded process with group cleanup | `lean export proof bundle` | reuse `gnd.export.souffle_runtime.command`, as `compile_lean` does |
| Bounded strict JSON reading | same | reuse `gnd.export.souffle.parse` |
| Stable-ID constraint outcomes | `gnd check --rule-ids` | reuse the command |
| Axiom and dependency audit | `axiom audit` | new, beside the example |

### Files

All under `src/gnd/examples/release_governance/`.

| File | Owner | Content |
|---|---|---|
| `check_decision.py` | reviewer | The command |
| `decision-proof/Statement.lean` | reviewer | `Agrees` and `Disagrees`. Imports `Selection` only |
| `decision-proof/Audit.lean` | reviewer | Loads compiled modules as data and prints one JSON object |
| `decision-proof/Candidate.lean` | author | `candidate` |
| `decision-proof/Agreement.lean` | author | `candidate_agrees` |
| `decision-proof/AlwaysAccept.lean` | author | `alwaysAccept` |
| `decision-proof/Disagreement.lean` | author | `always_accept_disagrees`, `always_accept_refuted` |

`Selection.lean` and `Witness.lean` are generated in a private folder on each run from the verified bundle.

```lean
def Agrees (candidate : Population → Bool) : Prop :=
  ∀ p : Population, wellTyped p = true → candidate p = holds (policy p)

def Disagrees (witness : Population) (candidate : Population → Bool) : Prop :=
  wellTyped witness = true ∧ candidate witness = true ∧ holds (policy witness) = false
```

### Selection

Read `obligations.json` for exactly one active `subset` entry with ID `approved_requested`. Follow its address in the model. Its two sides must be the fact types `approved` and `requested`, in either direction, one unary role each, asserted and not derived or reference-owned. Take their symbols from the source map by address. Record the direction.

### Audit

Order: compile `Definitions`, `Selection`, `Witness` when needed, `Statement`, then the author modules. `Statement` compiles before any author module exists, so it cannot import one. The audit loads the final module at trust level 0 and reports:

- whether the theorem is a theorem and its type equals the statement applied to its arguments, in applied or unfolded form
- every axiom reachable from it, and any constant that does not resolve
- the project modules in the import closure
- constants the candidate reaches in project modules, and any with a replaced compiled body

The command compares these with fixed allow-lists and runs `leanchecker` on every project module in the closure.

### Control

`Witness.lean` defines `witness` as the exported population with the REL-103 request removed. A generated probe that imports only generated modules prints the rows of each relation and the outcome of each constraint. The decoded document must equal the exported population minus that one request. GND checks the decoded document. `satisfied` maps to `pass` and `violated` to `fail`. Any other pair is a mismatch.

### Command

```text
check_decision.py prove   BUNDLE --out EVIDENCE [--proofs DIR] [--toolchain DIR] [--seconds N]
check_decision.py refute  BUNDLE --out EVIDENCE [--witness-out FILE] [same options]
check_decision.py confirm BUNDLE EVIDENCE [same options]
```

The toolchain is `--toolchain`, else the folder of `GND_TUTORIAL_LAKE` when it is a real toolchain, else the pinned folder under `ELAN_HOME` or `~/.elan`. A folder counts only if it holds `bin/lean`, `bin/leanchecker` and `lib/lean`. No proxy is executed.

### Outcomes

| Exit | Outcome | Reasons |
|---|---|---|
| 0 | `proved` | none |
| 1 | `disagreement` | none |
| 3 | `refused` | `bundle-invalid`, `selection-invalid`, `evidence-malformed`, `evidence-stale`, `output-exists` |
| 4 | `inconclusive` | `tool-absent`, `tool-version-unsupported`, `tool-timeout`, `tool-error`, `output-limit`, `not-compiled`, `statement-mismatch`, `candidate-dependent`, `candidate-replaced`, `unapproved-axiom`, `kernel-replay-failed`, `replay-mismatch` |

### Evidence

Keys: `version`, `kind`, `claim`, `outcome`, `reason`, `binding`, `theorem`, `observations`, `not_covered`. It holds no time or path, so a rerun on the same inputs gives the same document. `binding` holds the manifest digest, the selection, each source digest, the GND version, and the toolchain pin, version text and binary digests. An inconclusive run also writes its document, with a bounded `detail`.

### Tutorial

`docs/runtimes/lean.md` gains one section before the exercise, using the `lean` lane for native steps.

## 7. Decisions

| # | Question | Ruling, delegated, December 23, 2026 |
|---|---|---|
| D1 | Approval instrument | This prose. The outcome table and T1 to T10 fix the exits. A separate corpus would repeat the fixtures |
| D2 | Spec review | None. The panel read the contract this spec expands |
| D3 | Tests of the exit contract | Written with the code and shown to fail by planted faults |
| D4 | YAML model or population in the bundle | Refused as `selection-invalid`. The example is JSON |

## 8. Tests

`tests/test_decision_proof.py`. T1 to T4 and the first half of T9 run offline. The rest carry the `proof` marker and fail when the toolchain is absent.

| ID | Case | Expected |
|---|---|---|
| T1 | Selection on the example, and on a model with constraints and fact types reordered | Symbols follow the IDs |
| T2 | Missing, duplicate, rejected and non-subset selected rule, and a third relation | exit 3, `selection-invalid` |
| T3 | Confirm original evidence against the reversed model, the renamed releases and an edited candidate, with no toolchain | exit 3, `evidence-stale`. The reversed bundle keeps the predicate symbol |
| T4 | Hostile evidence bytes, tampered bundle, existing output | exit 3, own reasons |
| T5 | Prove, then confirm | exit 0, exact statement, approved axioms, bundle bytes unchanged |
| T6 | Refute, then confirm | exit 1, REL-103, selected outcome `violated` and `fail`, `reviewed_requested` also fails |
| T7 | Witness on the reversed model | Selected rule passes, the run still exits 1, and `refute` on that bundle is inconclusive |
| T8 | Planted `sorry` in proof and control, project axiom, added premise, candidate reaching the policy, replaced body, unchecked helper | exit 4, own reasons |
| T9 | Absent toolchain with no download, wrong version, deadline, forced replay mismatch, wrong witness | exit 4, own reasons |
| T10 | Empty and duplicate lists evaluated for candidate and policy. The tutorial in both lanes | Equal values. All blocks pass |

Verification selection:

```sh
uv run pytest -q tests/test_decision_proof.py --tb=short
uv run pytest -q -m proof tests/test_decision_proof.py --tb=short
uv run python tools/run_tutorials.py --group runtime-lean --lane lean
uv run pytest -q tests/test_external_runtime_tutorials.py tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short
uv run python scripts/test_affected.py
```

The project's guard list, the site build with its link check, the strict component check and `uv run ruff check` also run. Ruff is held to its recorded baseline. Broad historical lanes are not selected.

## 9. Out of scope

Everything in plan §7. No other constraint, no general entry point, no new `gnd` command.

## 10. Size

dvt-estimate {"source":[380,560],"tests":[220,360],"fixtures":[0,0],"generated":[0,40]}

## 11. Approval instrument

This prose, under D1.

## Implementation findings, December 23, 2026

1. **A Python crash exits 1, which section 6 assigns to `disagreement`.** The command now catches unexpected errors and exits 70 with outcome `internal-error`. A failure before the command starts, such as a missing `gnd` package, still exits 1. The page tells readers to read the `outcome` field.
2. **A source file can run code while it compiles.** It could replace the compiled statement. The command records each compiled module's digest and refuses a change with a new reason, `modules-changed`. This detects a replaced module. It is not a sandbox.
3. **New refusal reasons.** `output-invalid` covers a missing output folder and any output inside the bundle. `sources-unreadable` covers a missing proof file.
4. **The evidence also binds** the generated selection module and the command itself.
5. **The runner's version check can start a download.** `tools/run_tutorials.py` calls `lake --version` in a folder with no pin. On this machine elan's default is `stable`, so the first tutorial run began fetching Lean 4.37 and stopped at the runner's 30 second limit. Nothing was installed. Later runs set `GND_TUTORIAL_LAKE` to the pinned toolchain, and the page now says so. The runner itself is outside this phase.
6. **The site build and link check fail on the base.** `zensical build --strict` and `tools/check_docs.py site` exit 1 at `92096d86` with the same two broken links in `release-notes` and `python-api`.
7. **Codex round 1 found seven ways to get a wrong success, and all reproduced** ([ledger](reviews/phase-1-r1/FINDINGS.md)). The statement and audit now always come from the command's folder. Unexpected files in the build folder, raw field reads and compiler simplification entries are refused. A disagreement needs `violated` and `fail`. Sources are read once and compared again at the end. Evidence is compared by its JSON encoding. New reason: `sources-changed`.
8. **Limit of the replaced-body check.** It sees replacements that a compiled module records. An `attribute [local csimp]` affects compilation inside one file and leaves no entry, so it is not detected. The theorem is about the Lean definition, and the page already excludes compiled builds.
9. **The example README is pinned** by `checkpoints/manifest.json`, which records an earlier native run. The README edit was reverted and the note moved to `decision-proof/README.md`.
10. **Codex round 3 confirmed the eight repairs and found one regression** ([ledger](reviews/phase-1-r3/FINDINGS.md)). A process that had already loaded the command would not notice an edit to the command file. It now compares the file with the loaded digest at the start and end of each run. Round 2 returned no review.
11. **The close panel found two more gaps, and both reproduced** ([ledger](reviews/close-r1/FINDINGS.md)). Comparing a population with a rebuilt one reveals the reviewed relation. Three routes were tried: the constructor, a record update and an inductive type of the author's own. The allow-list admitted the constructor because the walk adds constructors of every type it meets. The audit now judges what the candidate's own terms mention and admits no constructor. The replay ran Python from a folder proof files could write to, so a planted `gnd` package answered for the checker. It now runs with `-P`.
12. **Limit recorded.** The audit does not require a decision to be executable. The committed candidate is evaluated in T10.
