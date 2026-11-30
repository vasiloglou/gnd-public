# Roster source comparison and review repairs

The source calls Elm, Ash and Rue notes and Iris and Yew posters. It gives a conditional obligation for rostered posters and identifies no roster members. The corrected population has no rostered row. The strict checker consequently reports one vacuous obligation. The replay records this separately and uses `--allow-vacuous` for the source comparison. Counterfactual populations activate the obligation with a rostered note, an invited rostered poster, and a rostered poster lacking an invitation.

The first reader checked the intermediate baseline (`baseline-v1`) and found that “only” and “no invitation” were readable but lacked executable exclusions. The revised baseline makes each exclusion checkable, links exclusive statuses to their positive observations, and computes the two known unscheduled outcomes. The five named entities still have visible type assertions, independent of the venue relation. The raw source matches the original ST1 document byte for byte.

## Reader and authoring fixes

The live reader CLI now accepts one case directory containing source.txt, model.json and population.json. It snapshots all three, validates the model, checks the population, and generates the two official renderings before dispatch. It binds the five artifacts to their SHA-256 hashes. Empty output, unsuccessful rendering and stale bytes block dispatch. Fixed input slots remove basename collisions. Each live receipt records the actual Codex version. The original frozen archive predates these fixes.

The updated installed author guide explains source mode, unattended document binding, population coverage and claimed computed rows. The separate author session received the source and its digest, the installed guide, three language references and a request to return its three artifacts. It selected unattended mode independently. Document-bound validation and population checking both exited zero, including the nonempty computed head. See author/input.txt, validation.json and check.json.

The separate grader received ten anonymous, similarly structured reports on the five original synthetic variants. Each variant had an independently paraphrased accurate report and a report with a wrong verdict or finding. The grader identified all five accurate reports and rejected all five faulty ones, including the wrong classification of the drawer capacity claim. These are calibration controls on known variants. The original ten trial scores remain on the original bytes.

Use repair/regenerate.py from the milestone st2 directory to regenerate the steward's five original packets with an environment interpreter named python or python3. The repaired copy selects the sibling gnd executable by filename. Using the original seed with python3 reproduced all five packet directories byte for byte. The original archive remains available.

## Independent review finding dispositions

| Finding | Repair and verification |
|---|---|
| F1 | The real entry point builds a validated snapshot and verifies five hashes immediately before dispatch. All eight focused host regression checks passed. |
| F2 | One case directory and fixed slots replace the free-form attachment list. The mixed-case regression is refused. |
| F3 | The installed guide now specifies source modes and coverage. The fresh author supplied a bound unattended program, complete checked population and ledger without setup hints. |
| F4 | A blinded grader classified five paraphrased accurate reports and five realistic faulty reports across all five classes correctly. |
| F5 | The repaired generator selects a sibling executable by filename. Five regenerated packet directories matched the originals byte for byte using python3. |
| F6 | New host receipts include the version reported by codex --version. The saved sessions used codex-cli 0.172.0. |

## Regression gates

The focused source, packaging and reader suites passed 102 tests. The combined phase regression run passed 1,255 tests with two deselected and reproduced the five inherited failures accepted for ST2. The full lint output was byte-identical to the inherited six findings. A preliminary test command used a relative PYTHONPATH that subprocesses lost on changing working directory. The reported regression result uses the absolute candidate source path and project environment.

## Structural replay

Two venue relations became one relation on Submission. The original note and poster type assertions remain individually visible. Elm and Iris are shown at Hall, and Yew is shown at Loft. All 24 rendered sentences match as a multiset after mapping the venue relation identifiers. The change widens the schema's permitted venue role to Submission; the source supplies no example from another subtype.

| Measurement | Corrected baseline | Compact |
|---|---:|---:|
| Full schema tokens | 2,931 | 2,834 |
| Full row tokens | 581 | 581 |
| Total rendered tokens | 3,512 | 3,415 |
| Fact types | 13 | 12 |

The 97-token saving is 2.8% of the full rendered input, measured with o200k_base. Across both versions the 18 source, perturbation, partial-coverage and roster probes have identical checker exits, counts, offending bindings and derivation verdicts. A deliberately overbroad invitation rule raises an erroneous warning for the hypothetical rostered note Elm even at exit zero.

The fresh baseline reader supported all 24 rows and both sets of computed outcomes. It flagged the identifier and storage choices as modeling conventions. It also found that the rendered rule explains how a submission qualifies for scheduling, but leaves the reverse direction of “exactly when” implicit. The host separately enumerated all eight possible premise combinations for a new note and claimed each conclusion both ways. In both versions exactly the source-licensed claim passed in all eight cases. This tests executable equivalence; the reader's concern about the visible wording remains on record.

Reproduce each results file with `python3 probes.py baseline --gnd /path/to/gnd` and `python3 truth_table.py baseline --gnd /path/to/gnd`, then substitute compact for baseline. All counterfactuals are temporary population copies. The two live readers saw only the original source and official renderings. The host kept probe results and earlier readers' findings outside their packets.

The independent compact reader supported every row and reported no contradiction. It also identified a material common defect. A newly declared Poster could lack the redundant poster_identity row and then escape the roster obligation. A counterexample with the hypothetical poster Linden reproduced this in both arms. The reviewed intermediate candidate was rejected.

The corrected pair requires every Poster to participate in poster_identity. The same counterexample now fails its mandatory check, and supplying that identity triggers the expected missing-invitation warning for Linden. Both models also state the reverse scheduling implication explicitly so the full “exactly when” can be read directly from the official rendering. The unchanged forward derivation still computes the schedule. These repairs apply equally to the two sides. The full schemas are now 3,341 and 3,244 tokens. The 581 row tokens on either side give totals of 3,922 and 3,825, a 97-token saving (2.5%). The 24 sentences, 18 paired probes, and 16 truth-table verdicts per model still agree. Run poster_probe.py against either corrected directory to reproduce the additional new-poster checks.

## Final independent comparison

Separate tool-disabled readers of baseline-corrected and compact-corrected each supported all 24 rows, both directions of scheduling and the roster-scoped poster obligation. Neither found a substantive omission or contradiction. Both identified the same provenance defect: mandatory participation in poster_identity is a representation invariant; its source annotation incorrectly cites the invitation sentence as establishing that invariant. Both also distinguished the schema's chosen Code and String representations from claims made by the document. These qualifications affect both versions. The paired result establishes preservation of the tested domain claims and derivations. Unqualified source fidelity remains open.

The raw final reports, exact reader inputs and CLI receipts are in the review subdirectory of each corrected model. Seven fresh sessions were used across this repair run: one author, one grader, three baseline readers and two compact readers.
