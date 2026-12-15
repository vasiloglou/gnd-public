# Unit U2 spec: typed needs file and the round-trip check (phase OQ2a)

Governed by plan r4 section 4, "OQ2a", and plan amendments
[1](plan-amendment-1.md) and [2](plan-amendment-2.md). This spec does not
restate them. Dated 2026-12-13.

## Obligations

| # | Obligation | Source | Test |
|---|---|---|---|
| O1 | A versioned needs-file format, `gnd-needs-v1`: per need its parts (kind, primitive, parameter mark), question constants, grain, rows per instance and one binding | OQ2a deliverable | T1, T9 |
| O2 | `gnd needs check MODEL NEEDS` builds made-up populations per need, evaluates the binding with the derivation evaluator and names one outcome per need | OQ2a deliverable | T2 to T5 |
| O3 | Over the grown model: exit 1; every need's outcome and the count per outcome equal the ledger's | OQ2a gate | T2, T3 |
| O4 | Over the repaired model: every need passes, exit 0 | OQ2a gate | T4 |
| O5 | N08's binding over the repaired gold facts returns 3 rows: 2 by the share clause, 1 by the amount clause | OQ2a gate | T5 |
| O6 | A malformed or hostile needs file exits 3 | OQ2a gate, B9 | T6 |
| O7 | The reader and neighbour generation are total and bounded; time-bound tests | B9 | T7 |
| O8 | One normative home for the format, cited from `docs/reference/` | B7 | T9 |
| O9 | Targets T04, T05 (cross-joined), T06 (instance check) and T09 hold; findings 4, 5 and 9 flip in the ledger | B5, A8 | T8 |

## Today's behaviour (probed on `f8a14169`)

Probes ran an uncommitted prototype over both fixture models.

| # | Statement | Status | Result |
|---|---|---|---|
| S1 | With the rules of "Design", the as-grown bindings give exactly the ledger's 15 outcomes and counts (pass 3, neighbour-matched 7, part-not-bound 2, join-not-connected 1, instances-cross-joined 1, kind-mismatch 1) | measured | prototype run: 137 evaluations, 21 s |
| S2 | The repaired bindings give 15 passes once D7 is applied | measured | prototype run: 196 evaluations, 37 s |
| S3 | Without D7, N07 and N08 report `neighbour-matched` against each other on the repaired model | measured | prototype run with the rename off |
| S4 | Without the rule of D6, N09 on the repaired model reports `instances-cross-joined` | measured | prototype run before the rule |
| S5 | A check against a model that declares reference populations spends about 1.1 s of 1.5 s validating the reference declaration again; with the reference rows written into the made-up population and the declaration dropped, one evaluation takes about 0.15 s | measured | `cProfile` of one call |
| S6 | An unattended model wants provenance spans on a new fact type; copying the first body fact type's spans is accepted | measured | the grown runs of S1 |
| S7 | N10 as grown also shows the cross-join of two divisions sharing a name; N11 as grown also shows a kind mismatch (`power` is Integer there) | measured | prototype `also` lists |
| S8 | How a new command meets the rf5 command inventory, the layer map and the link inventory | assumed | the guard list at the end decides |

## Design in brief

One module, `gnd.needs` (entry layer), and `gnd.commands.needs`.

**Format.** A body term is a literal or a `$variable`. A variable named
after a constant stands for that constant. A need's own `constants` are the
question's givens (the measure). A binding's `constants` are how this model
fixes the need's meaning (the scope). A part is held by the head role of its
name, or the one `part_roles` names. A binding has one body or `clauses`.

**Reading the binding alone.** `part-not-bound`: no clause's head binds the
part to a body variable. `join-not-connected`: a clause's positive atoms
fall into groups sharing no variable. `kind-mismatch`: the role that binds a
part is played by a type of the other kind, or by another primitive.

**Made-up populations.** A true instance is the positive body with a fresh
value per variable, typed by the role's player; a value-constrained type
takes an allowed value. An atom over a derived fact type is replaced by its
rule's first positive body. An atom over a reference-owned fact type takes a
row the reference population holds. The binding becomes one derived fact
type on a copy of the model and is evaluated in process.

- *Neighbour.* Another need is a neighbour when the two share a fact type
  and either differ in grain or hold differently named parts in one role.
  Its instance is its own body joined with this need's body on the fact
  types both use. Where they disagree the neighbour's binding wins, except
  that the instance answers this need's question constants. It shares this
  need's parameters and entity parts and has its own values elsewhere.
  `neighbour-matched`: adding it changes the rows.
- *Two instances sharing a part,* one part at a time. A row of the second
  that an alethic uniqueness constraint ties to the first is made equal to
  it; deontic ones are not applied.
  `instances-cross-joined`: the rows differ from the union of each alone.
- *Clauses.* One instance satisfying every clause must return no more rows
  than one clause's instance, unless alethic uniqueness makes it impossible.
  A surplus is `neighbour-matched`.

**Report.** Per need: `outcome` (the first failure in the ledger's order,
`pass` or `unchecked`), `also` and findings; then the count per outcome. Exit 1 if any need fails, else 4 if any is unchecked,
else 0; exit 3 for a refused model, needs file, or binding that names what
the model lacks.

## Decisions (delegated)

| # | Decision | Reason |
|---|---|---|
| D1 | Neighbours come from the other needs in the file, not from the model's unused fact types | A model cannot say which extra fact changes a meaning; the needs file can. |
| D2 | Needs that differ only in a question constant are not neighbours | The constant tells them apart; otherwise N06 is flagged against N05 on the repaired model |
| D3 | Only alethic uniqueness shapes the made-up rows | A deontic rule can be broken by data; applying the grown model's one deontic uniqueness hid N07's cross-join |
| D4 | `subsystem.synth` is not reused | It builds populations against constraints, not instances of one body sharing chosen values |
| D5 | Evaluation is `gnd.api.check_with_extensions`, in process, with the reference rows written into the population (S5) | The existing evaluator, far cheaper |
| D6 | For a need with one row per instance, a second instance that shares its only parameter is the same instance and is not built (S4) | "The latest period of a firm" has one row per firm |
| D7 | The gate reads OQ0's needs file through a projection in test support: it picks `as_grown` or `repaired`, writes each constant as a variable where the role and the value match, drops `one_of` and `computed_attempt`, and renames N08's part `amount` to `consideration`, the name N07 gives the same quantity (S3). OQ0's file is not edited | OQ0 wrote format `oq-needs-v0` with two bindings per need. The rename is an A6 ruling: the format tells meanings apart by part name, and v0 names one quantity two ways. The owner may overrule |
| D8 | The gold-rows gate (O5) is an option: `--population POP` adds each need's row count over that population to the report | The gate needs the rows; no second command |
| D9 | A need whose true instance returns no row is `unchecked` with its reason, not a sixth failure name | The plan names five |
| D10 | `where` and `negate` are evaluated but not solved for: instances come from positive atoms only | Enough for every binding of the case |

## Tests

New module `tests/test_oq2a_needs_check.py`, under the planning guard.

- T1 the projection of OQ0's file parses; a round trip of the constants gives back v0's bodies.
- T2 grown model through the CLI: exit 1 and the eight outcomes the gate names.
- T3 every need's outcome and the count per outcome equal the ledger's; N10 also lists `instances-cross-joined` (T06).
- T4 repaired model: 15 passes, exit 0.
- T5 `--population` with the repaired gold facts: N08 has 3 rows, 2 with basis `share`, 1 with `amount`.
- T6 malformed and hostile files exit 3: wrong format, unknown key, duplicate need, non-mapping, oversize, alias-expanding YAML, unknown fact type or role.
- T7 time-bound: the reader over a file at the size cap, and neighbour generation over a made-up file of many needs on one fact type, each under a stated number of seconds; the scenario limit gives `unchecked`.
- T8 OQ0 module: datum targets T04, T05 (cross-joined), T06 (instance check), T09 become `met`; ledger rows updated.
- T9 the reference page names every key the reader accepts and every outcome; `formats.md` links it.
- T10 small made-up models, one per failure name, each with a passing counterpart, so no rule is fitted to the case.

## Size

Estimate: 1,250 changed lines (module 600, command and registration 80,
reference page and citation 170, tests and projection 400). Stop line 2,500
(A5).

## Out of scope

Solving `where` conditions; the gap report (OQ2b); restructuring (OQ3c).
