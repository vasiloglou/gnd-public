# Review brief: unit U3, the value-list catalogue and the confirmation gate

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Unit U3 adds two things to GND. `gnd catalogue check MODEL` reads, from a model's supplied
reference facts, the meaning, other names, near terms and examples of each value of a
type-wide String value list, and `gnd extract --value-lists` prints them in the extraction
bundle; fact types a reference population owns leave the extraction scope.
`gnd ontology run decide ROOT --decisions FILE` moves each proposed rule an owner confirms
out of an unattended root into a reviewed include that later unattended growth cannot
change, keeps or rejects the others, and logs every decision. Later units read both as
evidence that a model is ready. Is each right for every legal input of its class, and
does each test fail when the behaviour it names is wrong?

## Claims to test

For each, try to show where it is false: a claim is met only if you looked for the case
that breaks it and did not find one.

- U1. Catalogue recognition (`gnd.catalogue.read_lists`) finds exactly the catalogue fact types the spec and `catalogue-format.md` define, whatever the order of roles, lists, fact types or reference populations, and with subtypes, several lists on one type, several populations and unary or ternary fact types near by.
- U2. `gnd catalogue check` reports exactly `missing-definition`, `several-definitions` and `unlisted-value` as the page defines them, exits 0, 1 or 3 only, and never prints the text of a role that declares `redact`, in any disclosure mode. The lines in the extraction bundle quote every string so that no value or text can forge another line.
- U3. Reference-owned fact types are out of `header_template.covers`, out of the projection schema and `applicable.json`, and marked fixed in the verbalization and guidelines, and nothing else about a bundle changes: a model with no reference population keeps its bundle bytes.
- U4. Proposal ids (`gnd.decisions`): a rule keeps its id when only source, status, modality, rationale or provenance change, gets a new one when its claim or host changes, and two different pending rules never share one silently.
- U5. Decide: after any accepted decisions file the root and the reviewed file each validate; the reviewed file holds exactly the confirmed rules and the root's own elements they need; nothing the root did not own moves; rules already in the reviewed file keep their content and order; a refused decide leaves every file's bytes as they were and leaves no staging directory. Look for a legal unattended root (subtypes, derivations, cross-fact-type rules, attached rules, sample rows, other includes, a root in a nested directory, a YAML or JSON root) where one of these fails.
- U6. The writes cannot leave a root that names a reviewed file with other bytes, short of a crash between two renames; say what a crash at each point leaves and whether a rerun recovers.
- U7. Paths: the reviewed file and the log are written only beside the root; a symlink, a `..` or an existing foreign file at either name is refused, not followed or overwritten.
- U8. Both readers (`gnd.datafile.read_data_file`, `gnd.decisions.load_decisions`) are total: any byte string within the cap gives a parsed file or exit 3, in time linear in its size.
- U9. `gnd.needs` behaves as before the two small changes to it in this diff (the reader moved to `gnd.datafile`; `_head_types` split out).
- U10. Each new test (`tests/test_oq1b_catalogue.py`, `tests/test_oq2c_decisions.py`) would fail if the behaviour in its name were wrong, and the changed expected value for finding 15 in the regression ledger is the right answer, not one fitted to the code.

## Standing checks

Code fitted to its examples: read each new regular expression, string split, slice and
special-case branch as a claim that it covers its input class. Build a legal input of
that class that the tests and fixtures lack, run it, and report a wrong result as a
finding that names the input.

Rules fitted to one case: name any rule that works only for the shapes of the regression
case under `tests/fixtures/ontology-from-questions/regression/` (its names, its sizes,
the order of its parts, its primitives). Report it as High.

## The change under review

`.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U3-r1/diff.patch`: the working tree against commit `dd35e950`, without the
planning folder and the generated component index. The spec is the second file below.
Its open questions U3-Q1 (the checkpoint packet, deferred to the next unit) and U3-Q2
(whether growth should read rejections) are known; do not report them. All fixture
material is made up.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U3-r1/diff.patch` | `ba3da428af493d28c6273dd0fdc9f8025f3e2cedbd0768c993416dd024c3ea28` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-U3-spec.md` | `c58ab8df4f785ff64db245dbe798feee4d6039f56b0e589e740f67e3b9b036e7` |
| `src/gnd/catalogue.py` | `efc768f641ab2e72769c6a38695bc336583edf12c2bea0de0eadb89d3eef9d3e` |
| `src/gnd/datafile.py` | `83c39ed269b206b4bb09f40bd72af040f1d8a8c03b30ddfbdffb059ececda3a7` |
| `src/gnd/decisions.py` | `3a9e4fadbc36ee121227a17eb2309cff0378697f4d82e21716b815e21a70e74f` |
| `src/gnd/commands/ontology.py` | `4e4e07a21cb2c7c4e76705e582719ef9d8748f67d5cb66d98b7b306a6b7463b3` |
| `src/gnd/commands/checking.py` | `fabddcdadddfe036cc4b3cf86a4e9316b4f8d904a826e20ac531c88f153abc50` |
| `src/gnd/extraction_scope.py` | `00a77cd596792caaa80d42640ff8bf622f67d816c64b836995bc8c62dc4cabc9` |
| `src/gnd/extract/guidelines.py` | `85a3d996c35dfd7fadc1b3f4292bf5b96d203cac192932c8c8cf9644f57a7d2e` |
| `src/gnd/vocabulary.py` | `2155a471f71d35bdd4af0f0a65b0851c3ef259a67be88f68851b328c97357cc5` |
| `src/gnd/popvalidate.py` | `edec1460fbbb0023d0b0a5b8e62626434de91dbc1befd3197da8bfaaf12a7cc7` |
| `src/gnd/needs.py` | `c4de446d271b71ee2c9e04deb2afe790033770e790f50f0d686eed3c0e9ddb6d` |
| `src/gnd/skills/gnd-orm-core/references/catalogue-format.md` | `769424a92daa5f7dbb5a0b66a45fabeb94fada34c75ec527d63dec1569af956c` |
| `src/gnd/skills/gnd-orm-core/references/decisions-format.md` | `c5c5bdfb1dbb1166e730ef7627ad99a0edf699428d84dbed87437744a68ba3e5` |
| `tests/test_oq1b_catalogue.py` | `77c540be077864daafcd462c8f195ddad50cb5dee83ded0d1c6cfc01b18a4dab` |
| `tests/test_oq2c_decisions.py` | `bf7b0b3283031025943763837afa5556bad05719c41ec6c99c421742fa059289` |
| `tests/test_oq0_regression_case.py` | `41efd86d81d0f20175a76f56d677613ec001b93b024bebf33ae5b06406d74d95` |
| `tests/fixtures/ontology-from-questions/other-domain/ledger.decisions.yaml` | `67f7f769f40f0d15a258f624f7e38c8de5361297e31337ea033c64db81223f70` |
| `tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml` | `d3819099fc6462022cda04e2ace4f5d26755b4f1e5ee96acc0f1782bf5c2f329` |
| `tests/support/oq_regression.py` | `e5330a4714982e1af45017c3b4ce258223d073d9a53a4fcf50e1d31e0f668b7c` |

You may read anything else in the repository. You may run `uv run gnd ...`,
`uv run python` and `uv run pytest -q <file>` on small inputs; write scratch files only
under a temporary directory outside the repository, and change no file of the repository.

## What to return

A verdict line, `APPROVE` or `CHANGES_REQUESTED`, then numbered findings. For each give:
a severity (High, Medium or Low); the file and line; the concrete input or command that
shows it, with the output you observed; and what a fix must do. Say plainly when you did
not run something. Do not report style.
