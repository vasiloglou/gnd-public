---
milestone: ontology-from-questions
station: phase-OQ0
scope: phase-OQ0
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-amendment-1.md sha256 80ad61b31d3c21f6706ef6f18e31766c68920e38b696ff5bbd3b8a2b8da09f12"
    exit: "n/a -- ruling"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py"
    exit: 0
    output: "40 passed, 6 xfailed in 30.08s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py -k g01"
    exit: 0
    output: "6 passed, 40 deselected in 3.50s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py -k g02"
    exit: 0
    output: "4 passed, 42 deselected in 1.89s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py -k g03"
    exit: 0
    output: "19 passed, 21 deselected, 6 xfailed in 11.89s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py -k g04"
    exit: 0
    output: "3 passed, 43 deselected in 0.66s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py -k g05"
    exit: 0
    output: "7 passed, 39 deselected in 12.54s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py -k g06"
    exit: 0
    output: "5 passed, 41 deselected in 1.14s"
  - command: "uv run pytest -q tests/test_oq0_regression_case.py -k g07"
    exit: 0
    output: "1 passed, 45 deselected in 0.59s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 303.83s (0:05:03)"
  - command: "uv run ruff check tests/test_oq0_regression_case.py tests/support/oq_regression.py tests/support/oq_regression_build.py"
    exit: 0
    output: "All checks passed!"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. All in ten files the phase does not touch; see amendment 1"
  - command: "uv run python scripts/components_index.py changed --base b5d7fe98"
    exit: 0
    output: "changed against b5d7fe98 (b5d7fe9): 62 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "explicit owner selection; the intake leaves the broad lanes off"
  reason: "the phase adds tests and fixtures only and changes no product code"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md
    sha256: decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8
  - path: .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md
    sha256: 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-amendment-1.md
    sha256: 80ad61b31d3c21f6706ef6f18e31766c68920e38b696ff5bbd3b8a2b8da09f12
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/BRIEF.md
    sha256: 7c8508d2394c58666a6ea2a0f7b7c07afed236765f074f175de1067d00cb1e33
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/review.md
    sha256: 4a6b9ff19f9dae9b688aa52ee7c2a289a73e115aa072a648c6be3b1097adba8d
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/FINDINGS.md
    sha256: 43da3bb0cb763972da2e82f64cb815ec0a7af6698ad07e5ab5e75b3f3617811c
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r2/BRIEF.md
    sha256: 96f1f1b425fca3fd6e2321127b1421686f0618ff846db04fb3c3f939bbf1dad1
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r2/review.md
    sha256: 0ea78683a696da8d77a46fd39a48cad0f6d960a3b0be87fb1e6bb0b347c6f442
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r2/FINDINGS.md
    sha256: 11a6331c11aacaec428b92ca5566ac2e823d6a4131f9f4f8d508549dfb1aa99d
  - path: tests/test_oq0_regression_case.py
    sha256: f2dcc5bdd046b6a1feaa4f1f509e0d9d048bab435e47980070b660a198299173
  - path: tests/support/oq_regression.py
    sha256: 76214a547ca704672e75dd960f16c46352b6265664deed55af143a0f2c3cb2c7
  - path: tests/support/oq_regression_build.py
    sha256: d9a2b7b95ecfecd329899158a7c0cf4ef79328a66a7e2e77d609344730d7b2eb
  - path: tests/fixtures/ontology-from-questions/regression/README.md
    sha256: af8b11f494280b037a895d16641ede1845731f0e54c1e8988c1d4fb7baf23431
  - path: tests/fixtures/ontology-from-questions/regression/names.yaml
    sha256: 5201befc5e1d493fd2d56264caaac833457cb8b4fc499f59579e5f8e21b83876
  - path: tests/fixtures/ontology-from-questions/regression/questions.yaml
    sha256: 4c42c44a2900195a69ec5f3f355f98b2d2fa861bc53b9de4d326f27472ee7689
  - path: tests/fixtures/ontology-from-questions/regression/needs.v0.yaml
    sha256: 4f280d15a964d088a33cb9b9bcb19aeca3034e39f7c73239472d5c2bc43f0a50
  - path: tests/fixtures/ontology-from-questions/regression/grown/model.orm.yaml
    sha256: a46dbbacb26f8dc744d52ce66cd53d1cd193e805e76835bc2c4dafb72bfdee72
  - path: tests/fixtures/ontology-from-questions/regression/repaired/model.orm.yaml
    sha256: aae7f5fe97f43325703aa1d853b8373e474f763be325175059eb2bb38c621c5c
  - path: tests/fixtures/ontology-from-questions/regression/expected/facts.yaml
    sha256: f211edf901acbc34c86ddb934bd656813796c12be159a446ccc28bec6c690a71
  - path: tests/fixtures/ontology-from-questions/regression/expected/answers.yaml
    sha256: eb24c059e5e2df604a595b5fb9a3c63a1ec6b505f2c0ad9577b2924fdadd3e96
  - path: tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml
    sha256: 67e9c31e0bfb18bc5b8a86a9f9aa1aba96052b8d2b99573c951e5266ccca24be
  - path: tests/fixtures/ontology-from-questions/regression/expected/targets.yaml
    sha256: 050e7f25672e2c6435c3af9d821067283ba39ff36134af05d290c515a081f03e
  - path: tests/fixtures/ontology-from-questions/regression/expected/finder-baseline.json
    sha256: 0d1d8d3288523dcfb56a80a730968a43e4a4085b99f217fd2dcefa2643e5b019
  - path: tests/fixtures/ontology-from-questions/regression/expected/finder-classification.yaml
    sha256: eb7f145b84903bec96ad6f2ae279e18871d75572eba8655931cafd1314c9ad8f
---

# Phase OQ0 -- the made-up regression case

Spec: [phase-OQ0-spec.md](notes/phase-OQ0-spec.md), r2, approved by the owner
on 2026-12-13 (record 010). Plan r4 (record 009). Run under
`process-milestone ontology-from-questions auto=true` with the intake in
[auto-intake.md](notes/auto-intake.md).

ruling: delegated (auto=true) approved
[phase-OQ0-amendment-1.md](notes/phase-OQ0-amendment-1.md) at the SHA-256 in
the header, on 2026-12-13. Authorization source: the owner's intake for this
milestone and the standing rule that a needed change is an amendment with a
new delegated ruling. Scope: the lint clause of gate G0.7 for phase OQ0 only.
It is not the owner's own reading of the amendment.

## Claim

The fixture corpus under `tests/fixtures/ontology-from-questions/regression/`
(49 files, about 9,500 lines), two support modules and the test module
`tests/test_oq0_regression_case.py` exist and pass. The module has 40 passing
tests and six strict `xfail` targets. It reproduces findings 1 to 15 on
made-up material, checks the gold facts and the answer key with exact
arithmetic, and guards the two standing rules (made-up names only, no read of
the planning folder). No product code changed. Nothing was pushed.

## What shipped

| Path | What it is |
|---|---|
| `tests/fixtures/ontology-from-questions/regression/` | the case: README, roster, 14 questions with 18 instances, 15 needs, five specification documents, three reports, the seed, four growth replies with their proposals, the repaired, gap-declaring and rerun replies, the grown and repaired models, a pinned root, the nominations, eight populations, and `expected/` (gold facts, answers, ledger, targets, finder baseline and its classification) |
| `tests/support/oq_regression.py` | paths, the locating rule, in-process GND runs, the round replay, bindings as derived fact types, the planning guard, the name check, the answer key and the six extraction scores |
| `tests/support/oq_regression_build.py` | rebuilds every derived file from the authored ones: `PYTHONPATH=tests uv run python -m support.oq_regression_build` |
| `tests/test_oq0_regression_case.py` | `tNN` corpus checks, `rNN` reproductions, `xNN` strict targets; every name begins with its gate |

Commits: `812591c8` (corpus and tests), `62f10140` and `295e7bfa` (repairs
after the two review rounds), `5d3373e2` (review rounds and amendment 1).

## Gate output

Each command and its summary line is in the header. Run on the final bytes
(`295e7bfa`).

- G0.1 to G0.6: pass.
- G0.7: the guard list passes (937 passed). `uv run ruff check` on the
  phase's sources passes. The repository-wide run exits 1 with 116 findings
  in ten files this phase does not touch; amendment 1 states the clause the
  phase is held to and why.
- `uv run python scripts/test_affected.py --base b5d7fe98` at `812591c8`:
  193 passed, 6 xfailed.

## The two measurements for the owner

Both were taken on 2026-12-13 with GND 0.7.2 and are held in
`expected/ledger.yaml`.

**R13: what `gnd evolve preview` does today with the widening of the closed
list.** The rerun proposal widens the populated list of measures from three
values to four and cites the amended document. `gnd evolve preview --policy
additive` refuses it with exit 3: policy issue `constraint.populated.modify`
on operation `widen-model-0`, detail ending "provenance.spans neither". The
model is unchanged. The same widening with the old spans kept (only
`allowed` changes) previews with exit 0 and applies. So the additive policy
admits a wider list but not the new document's spans on a populated rule.
OQ2b therefore owns a change to the additive policy or to the evolution
contract, not only a driver around today's command.

**R8: whether the fixture produces each kind of finder noise.** It does.
`gnd consolidate candidates` on the grown model exits 0 with 8 groups, of
which 5 are noise: two reading-pattern groups, the reading-substitution group
of `division` and `region`, the near-name group of `observation` and
`observation_id` (an entity and its own name type), and the near-name pair
`observation_for_period` and `observation_for_period_ending`. 0 of the 7
contained pairs are grouped. The pinned root yields 1 group made only of
pinned elements. The nominations file is refused with exit 3 ("invalid
nomination envelope"). The noise count wanted after OQ1a is 3.

## Deviations from the spec

| Deviation | Why |
|---|---|
| A second support module, `oq_regression_build.py` | the spec's layout names one. The proposals, populations, nominations and finder baseline are derived, and T2 fails when a committed copy differs from a fresh build |
| ruamel's safe loader in place of `yaml.safe_load` | this repository reads YAML with ruamel and does not depend on PyYAML |
| T1 validates each model with the documents that model declares | the seed declares only the first document, and `--require-documents` refuses any other |
| The needs carry bindings and the keys `head_types`, `one_of`, `part_roles` and `computed_attempt` | a binding is what makes a need checkable today; the format stays provisional (spec D3) |
| Repaired heads carry `acquisition` and `division_name` beyond the parts | review r1 F1 and F8: the Q07 needs join on the acquisition, and a division part is the entity |
| `--allow-vacuous` on checks of the grown model | the wrong acquired-once rule (D8) is vacuous on populations without acquisitions, and `gnd check` then exits 2 |
| Value types beyond the spec's sketch: trading and former names, registry number, `stated_quantity`, `quantity_basis`; a derived `acquisition_states_share` | the two-clause N08 binding needs head roles of one type and a bound variable under `negate` |
| The roster holds trading names, former names and registry numbers | they are names in the reports |
| 26 fact types and 23 unconstrained ones in the grown model, where the spec estimated 22 | counted from the built model |
| `spec/03-transactions.md` states that business and completion date identify an acquisition | review r1 F14: the repaired key had no sentence behind it |
| The planning guard is an interpreter audit hook, not wrappers around three open calls | review r1 F2 and r2 F1 |
| G0.7's lint clause | amendment 1 |
| The review ran `codex exec` with the brief on stdin, not `review_tool.py run` | the intake requires the prompt on stdin, and the helper passes it as an argument. The rounds therefore hold no `run.json`, and the helper's `status` reports them as not run |
| Size: test module 1,180 lines, support 595 and 470, fixtures about 9,500 | the spec estimated 650, 220 and 2,700. The reproductions compute what they claim, and the derived files are committed |

## Review

Instrument: Codex (`codex-cli 0.177.4`, reasoning effort high, read-only
sandbox), one reviewer, prompt on stdin, as the intake selects. One reviewer
is one reviewer.

Round budget and stop rule, declared before round two: two rounds at most;
stop when more than half of a round's findings attack text the previous
repair created.

| Round | Subject | Findings | Verdict | Evidence |
|---|---|---|---|---|
| r1 | `b5d7fe98..812591c8` | 14 (7 High, 7 Medium by the reviewer) | CHANGES_REQUESTED | [phase-OQ0-r1](notes/reviews/phase-OQ0-r1/) |
| r2 | `812591c8..62f10140` | 12 (6 High, 6 Medium by the reviewer) | CHANGES_REQUESTED | [phase-OQ0-r2](notes/reviews/phase-OQ0-r2/) |

Round one: all 14 reproduced. 13 fixed at `62f10140`; F7 deferred (below).
Round two confirmed that the round-one counterexamples now fail, except the
parts it raised again. Of its 12 findings, 11 attack text the first repair
wrote and 1 (X10) is older: a ratio of 11/12, above one half, with the count
nearly flat (14, then 12). The stop rule ends the loop. All 12 were
reproduced and repaired at `295e7bfa` with the limits listed in its ledger.

**The bytes of `295e7bfa` have had no review.** No third round ran. Each
findings ledger gives the class, the disposition and the test per finding.

No finding touched product code. The standing check for code fitted to its
examples ran in both rounds and is where most findings came from.

## Refactoring review

**None executed.** The phase adds test code only.

Seen and deferred:

- `oq_regression.py` now holds five concerns (paths and runs, the guard, the
  name check, the answer key, the scores). Splitting it is worth doing when
  OQ2a or OQ2d adds to the answer key; target: OQ2a's spec.
- `_test_kind` and `_test_number` in the test module parse the same token.
  Target: the next phase that adds a test kind.

## Boundary -- what this phase does NOT establish

- **No finding is fixed.** The six targets fail today by design, and the
  eleven ledger data are read by later phases.
- **The repaired bytes are unreviewed** (above).
- **The guard does not cover** a path given relative to a folder descriptor
  through a symbolic link of another name, or a file opened by a child
  process. The lint test starts one child process, in a temporary folder.
- **The name check** accepts any run of whole roster names. It cannot know
  the private project's names; it only keeps capitalized words to the roster
  and the listed ordinary words.
- **X15's mark** is the word "fixed" in the table's paragraph. A paragraph
  that says "not fixed" would pass. OQ1b's spec settles the text.
- **X8b** assumes the accepted output keeps the keys of the nominations
  file (`relation`, `missing_entities`, `roles`). OQ1a's spec may change the
  target with a ruling.
- **Two things in T10 are read, not computed:** the status of each open
  question in the ledger, and whether a located quote supports its rule.
- **The scores** treat a question whose figure is missing or doubled as
  unanswered. They are not a general extraction scorer.
- **Not run:** the default suite, and the evidence and census lanes.
- **Lint:** the repository-wide run is not clean (amendment 1).
- **Token capture is partial** (below).

## Open questions

| ID | Question | Owner |
|---|---|---|
| OQ0-Q1 | Q12 and Q13 have no need of their own, and N01 carries the printed amount without its scale (review r1 F7). The approved spec fixes the fifteen needs. Should version 1 of the needs format give the two comparison questions a need and carry the scale? | OQ2a's spec |
| OQ0-Q2 | The exact text that marks a reference-owned table fixed in the verbalization, so X15 can be tightened | OQ1b's spec |
| OQ0-Q3 | The repository-wide `uv run ruff check` has 116 findings in ten files outside this milestone. Clean them, exclude the dev-tools scripts as `scripts/components_index.py` is, or amend the milestone's exit gate? | the owner, before the close |
| OQ0-Q4 | R13: OQ2b must change the additive policy or the evolution contract to admit the amended document's spans on a populated rule. Confirm that this is in OQ2b's scope | the owner; OQ2b's spec |
| OQ0-Q5 | Token capture lost most of this phase to superseded runs, and output counts were unavailable. Does the owner accept the gap, and should later phases keep each implementation turn short enough to end before the client continues it? | the owner, before OQ1b is armed |

## Refuted premises

- **"`uv run ruff check` exits 0 on this repository"** (plan G0.7, spec T9).
  It exits 1 at the phase's base.
- **"The review helper can run the selected review"** (project rules). Its
  `run` passes the prompt as an argument, which the intake rules out.
- **"A check over three open calls closes the planning folder"** (spec
  section 4, T6b as first written). Two review rounds showed otherwise.
- **"The repaired model's acquisition key follows from the transactions
  document"** (fixture as first authored). The sentence had to be added.

## Token capture

Armed for `phase-0` and checked at entry (exit 0) before implementation.
Commands, with private identifiers left out:

| Command | Exit | Result |
|---|---|---|
| `usage_capture.py check ... --phase phase-0 --harness claude --session <id> --completed <run retained at entry>` | 1 | "driver run superseded" |
| `usage_capture.py check ... --runs` | 0 | seven runs: five superseded with no observation, one completed, one open (the turn that wrote this section) |
| `usage_capture.py check ... --completed <the completed run>` | 0 | 6 observations |

Observed counters of the completed run: fresh input 12, cache read
1,786,055, cache write 12,356; output and reasoning output unknown on all 6
rows. Trace issue: 187 duplicate rows.

**Gaps.** The implementation ran as one long piece of work that the client
cut into several driver turns: the context was summarized once, and the
session was continued several times. Each continuation began a new run and
superseded the one before, so:

- the run retained at entry and four later runs are superseded and hold no
  observation (each with trace issue `ambiguous_start`: 1);
- the one completed run covers the last stretch only, and its output token
  counts are unavailable;
- the token cost of authoring the corpus and of the first review round is
  therefore not observed.

**Re-verification.** In the fresh measured turn that wrote this section,
every gate was run again on the unchanged bytes (`5d3373e2`): g01 6 passed,
g02 4 passed, g03 19 passed and 6 xfailed, g04 3 passed, g05 7 passed, g06 5
passed, g07 1 passed; the module 40 passed, 6 xfailed in 16.91s; the guard
list 937 passed, 2 deselected in 303.64s; the phase's sources lint clean.
That turn's own completed check can only run after it ends, so it is not in
this record. It is to be run before another phase is armed.

The capture setup was not changed.
