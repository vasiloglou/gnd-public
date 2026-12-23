# Prove one release decision agrees with one exported GND rule

Draft r2 · December 23, 2026 · 1 phase · [Milestone 33](https://github.com/vasiloglou/gnd-public/milestone/33) · [Issue #452](https://github.com/vasiloglou/gnd-public/issues/452). Plan review [round 1](reviews/plan-r1/FINDINGS.md) reached no quorum, so no panel opinion exists yet. Base `92096d86c28f5fb79ae5300438fccae1340a1d20`. Authority is recorded in the [intake](auto-intake.md).

GND exports a finite policy to Lean and leaves its obligations unproved. This milestone supplies one worked proof beside that export. A small executable decision, written independently of the policy, is proved to return the same Boolean as the exported `approved_requested` rule for every well-typed population over the five declared release IDs. A deliberately wrong decision is refuted with an example that GND's own checker reproduces.

The first useful result is one command that reads a verified bundle and reports `proved` with the exact theorem, its axioms and the digests it depends on. The milestone is complete when that command, the refutation, the replay and the stale-evidence refusal have run with output kept, the tutorial has been executed as written, and the plan and close have recorded light panel reviews.

dvt-mvp {"version":1,"outcome":"Report a checked proof that the release decision agrees with approved_requested on every well-typed population","core":["phase-1"],"requirement":"C1","command":"uv run pytest -q -m proof tests/test_decision_proof.py::test_native_agreement_is_proved --tb=short","expected":"Outcome proved, the exact universal statement, and only approved axioms","checkpoint":"first focused run"}

dvt-plan-review {"driver":"claude","decision":"owner selected","rounds":[1,2],"budget":2,"stop":"No third round. Stop and report if round 2 also misses four valid responses"}

dvt-close {"phases":["phase-1"],"questions":["Who owns running the proved function in an application?"],"requirements":{"C1":"uv run pytest -q -m proof tests/test_decision_proof.py --tb=short","C2":"uv run python tools/run_tutorials.py --group runtime-lean --lane lean"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Explicit owner request","reason":"No historical bytes or census inputs change"}}

## 0. Binding design rules

Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md), including their six paid-for design rules, and the [development agreements](../../../../AGENTS.md). Four rules bind this work most directly.

- A compiler exit of zero is not a proof. Only the audited theorem, with its exact statement and transitive dependencies, supports `proved`.
- The reviewer controls the statement. The module that states the claim never imports the candidate or the proof.
- Absence of a proof is not evidence of a defect. A failed tactic, timeout, missing tool or refused audit is `inconclusive`.
- Structured text is read with its own parser. Constraints and relations are resolved through JSON documents and Lean's environment, never by matching Lean source text.

## 1. Scope, sources and authority

Issue #452, "A small first experiment", steps 1 to 4, and "What the first proof needs to show" define the scope. Its roadmap section is excluded. The existing baseline is observed, not proposed.

| Existing capability | Source | Decision |
|---|---|---|
| Finite export, source map, obligations | `gnd.export.lean.render_lean` | Reuse unchanged |
| Bundle verification by exact reconstruction | `gnd.api.verify_lean` | Reuse unchanged, before every run |
| Bounded native execution | the process runner behind `gnd.api.compile_lean` | Reuse; no second process supervisor |
| Constraint outcomes with stable IDs | `gnd check --rule-ids` | Reuse as the only replay authority |
| Subset lemmas and axiom listing in the tutorial | `Proofs.lean` | Keep as they are |
| Exact-statement, independence and stale-evidence checks | none found by component search for `axiom audit` and `lean export proof bundle` | Add, beside the example only |

### What was measured before this plan

Each probe ran in a private scratch folder under Lean 4.34.0 (commit `293d5d0c`), on the bundle exported from the committed example. No repository file was created for them.

| Probe | Observed |
|---|---|
| The universal theorem without `hard`, using only approvals inside the extent | Compiles. Axioms `propext`, `Classical.choice`, `Quot.sound` |
| Always-accept control on the REL-103 witness | Disagreement decided by the kernel. Axiom `propext` |
| Helper lemma proved by `sorry`, then used | Audit lists `sorryAx` for the final theorem |
| Extra `hard p = true` premise under a matching name | Exact statement comparison is false |
| Candidate that calls `c2` through a helper | Reachable constants include `GND.c2` and `GND.holds` |
| Declaration added with the kernel check switched off | Compiles and lists no axioms. The pinned `leanchecker` rejects it |
| Replay of the witness | `approved_requested` and `reviewed_requested` fail, `approved_reviewed` passes |
| Same witness, selected subset reversed | `approved_requested` passes, the run still exits 1 |
| Reversed model exported again | The predicate is still `c2` and `source-map.json` is byte-identical |

The last two rows decide the design. Symbol names and the source map cannot detect a changed rule, and an axiom listing alone cannot detect an unchecked declaration.

## 2. Contract

**Selection.** Start from the constraint ID `approved_requested` and the fact type IDs `approved` and `requested`. Read their addresses in the bundle's model, then their symbols in the source map and obligations. A missing, repeated, inactive or non-subset constraint is refused. A small generated Lean module gives those symbols readable names. The bundle is verified first and its bytes are compared again afterwards.

**Claim.** With `policy` standing for the resolved predicate, the statement is

```lean
∀ p : Population, wellTyped p = true → candidate p = holds (policy p)
```

It covers empty lists, duplicates and every ordering, because `Population` holds arbitrary lists. It does not assume `hard`, `without2` or any other rule.

**Candidate.** It visits every release in the extent and evaluates `!approved(x) || requested(x)`. It may reach only the population type, the extent and the two selected relations. Reaching any generated predicate, `holds`, `wellTyped`, `hard` or the reviewed relation is a refusal.

**Audit.** The theorem's type must be structurally equal to the reviewer-owned statement applied to the candidate. The walk over its dependencies collects every axiom and compares it with a fixed list of Lean's three standard axioms. `sorryAx`, `native_decide` axioms and project axioms are refused at any depth. A candidate whose compiled body is replaced is refused. The pinned `leanchecker` replays the modules through the kernel.

**Control.** Remove only the request for REL-103 from the exported population, found through the source map. Prove in Lean that the always-accept decision returns true while the policy does not hold, and that the universal claim is therefore false for it. Read the witness back out of Lean, decode it with the source map and check it with GND. The outcomes for the selected constraint must match.

**Outcomes.**

| Outcome | Exit | Requires |
|---|---|---|
| `proved` | 0 | Verified bundle, exact statement, independent candidate, approved axioms, kernel replay |
| `disagreement` | 1 | A checked Lean disagreement and the same selected outcome from GND |
| `inconclusive` | 4 | Anything else, with a closed reason. Both observations are kept if Lean and GND differ |
| refused input | 3 | Unverified bundle, unresolvable selection, malformed or stale evidence |

**Evidence.** One JSON document binds the model, verified definitions, selection, candidate, statement, proof, audit program and toolchain by digest, with the theorem and axiom list. It is a record and carries no authority. Confirming it compares those digests with the bundle in hand and then runs the proof again. Changing the selected direction must be refused as stale before any proof is attempted.

## 3. Dependencies and artifact homes

No other milestone is a prerequisite. The example files live in `src/gnd/examples/release_governance/decision-proof/`, beside the tutorial's existing proofs. Tests live in `tests/test_decision_proof.py`. Nothing is added to the `gnd` command, its API or the exporter. Run output is kept in this milestone's `evidence/` folder.

The pinned toolchain is already installed on the development machine, so nothing is downloaded. Lean stays opt-in through the existing `lean` tutorial lane and `proof` test marker.

## 4. Phases and obligations

One phase carries the experiment. Splitting it would separate the audit from the control that shows the audit can fail.

### Phase 1

| ID | Deliverable | Exit evidence |
|---|---|---|
| **C1** | Selection, candidate, proof, control, replay and audit command | The proof reports `proved`. The control reports `disagreement` and names REL-103. Each planted fault below is refused for its own reason |
| **C2** | Extended Lean tutorial | Every command on the page runs as written, in the offline and Lean lanes |

dvt-obligation {"id":"select-by-id","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"independent-candidate","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"universal-proof","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"negative-control-replay","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"stale-evidence-refused","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"bound-audit-command","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"distinct-outcomes","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"tutorial","producer":"phase-1","consumer":"phase-1"}

Planted faults the phase must refuse, each with a case that fails without its check:

1. `sorry` in a helper lemma, and a project axiom in a helper lemma.
2. An added premise under the expected theorem name.
3. A candidate that reaches the reference predicate through a helper.
4. A declaration that bypassed the kernel.
5. Evidence from the original model offered with the reversed model's bundle.
6. A Lean and GND disagreement on the selected outcome, simulated at the comparison.
7. A missing tool, a wrong tool version and a timeout.

Empty and duplicate lists are covered by the theorem and also shown by evaluating the candidate and policy on both.

## 5. Documentation and compatibility

`docs/runtimes/lean.md` gains the proof, the control, the replay, the audit command and a plain statement of what is not covered: the exporter, the input mapping, deployed code and diagnostic reasons. It follows [the documentation guide](../../../../docs/development/documentation.md). The existing page's commands and conclusions stay valid.

The docs index, site navigation and `PROJECT.md` are owned by the coordinating session. The close record lists the entries they need. The component catalog in `dev/components/` changes only if the example adds a module it counts.

## 6. Risks and controls

| Risk | Control |
|---|---|
| A proof file changes how the audit reads the statement | The audit loads compiled modules as data and never elaborates in their presence. The statement module does not import them |
| The candidate is the policy restated | Reachability check, and a planted candidate that calls the policy |
| Readers take the result as assurance about an application | The boundary is stated in the page, the evidence and the command output |
| A tutorial example grows into a verifier | One selected constraint, one shape, no plug-in points |
| A missing toolchain triggers a download | The command checks the installed version first and reports `inconclusive` |

## 7. Out of scope

A Python parser, a general program verifier, a new `gnd` command, a new CI requirement, changes to the exporter, other constraint families, running the proved function in an application, workflow and trace properties, Lean 4.35 features, and any claim about diagnostic reasons.

## 8. Execution and review

The owner delegated plan, spec and close rulings with `auto=true` and selected the light panel for the plan and the close. A gate needs four valid responses. The plan gate has a budget of two rounds. The close may take one further round, only for a missing quorum or a verified blocking repair. Stop when most findings are completeness or a repair causes the next finding. The phase diff has one reviewer in a different tool where the owner permits it. Merge, push, pull requests, publication and certification are not authorized.

## 9. Verification

| Check | Command | Expected |
|---|---|---|
| Direct offline cases | `uv run pytest -q tests/test_decision_proof.py --tb=short` | Selection, staleness, outcome and refusal cases pass without Lean |
| Direct native cases | `uv run pytest -q -m proof tests/test_decision_proof.py --tb=short` | Proof, control, replay and planted faults behave as in section 4 |
| Tutorial | `uv run python tools/run_tutorials.py --group runtime-lean --lane lean` | Every block runs with its stated exit |
| Existing consumers | `uv run pytest -q tests/test_external_runtime_tutorials.py tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short` | No regression |
| Structure guards | the list in the project rules | No regression from the base |
| Site and lint | `uv run --group docs zensical build --strict`, `uv run python tools/check_docs.py site`, `uv run ruff check` | No new finding against the base |

The native cases need the `proof` marker, which the default configuration excludes. They are this milestone's own tests and are selected by name. No other `proof` test is brought into the gate.

## 10. Decisions and open questions

Conservative answers are taken under the delegation and listed for the owner's review at close.

| Question | Answer taken |
|---|---|
| Which axioms are approved? | Lean's standard three only: `propext`, `Classical.choice`, `Quot.sound` |
| Does a disagreement need both Lean and GND? | Yes. One alone is `inconclusive` |
| Is saved evidence trusted? | No. It is compared, then the proof is run again |
| Is the kernel replay required? | Yes. It ships with the pinned toolchain and closes a gap the axiom list leaves |
| Who owns running the proved function in an application? | Open. Carried to the close for the owner |
