## AC4 review: the seven isolated publications and both combined orders pass, but changes are requested

All 11 files match the SHA-256 values in the brief, and the diff touches only those files. The new suite passes: `uv run pytest tests/test_authored_model_acceptance.py` gave 12 passed in 72 s. The main problems are that the rule comparison can't handle rules with negation or aggregates, which the spec says it checks, and that the T6 evidence isn't in the diff.

### 1. Findings

**F1 (medium): the rule comparison only handles positive body atoms, so it doesn't cover the rules the spec says it compares** — `tests/test_authored_model_acceptance.py:262-268`
- **What's wrong:** `assert_recovered_rule` translates destination names back to source names only for atoms in `copy["body"]`. The rule format also allows a `negate` list of atoms and an `aggregate` object (`representation-format.md:1135`, `1193`). None of the fixture's rules use either. So T2's promise to compare "literals ... and aggregate arguments" is neither exercised nor handled.
- **Breaking input:** a copy of A.yaml plus one legal fact, `unqualified`, with body `rate {work:$w, value:$v}`, `negate: [qualifies {work:$w}]` and head `{work:$w}`. I ran it through the test's own `route` and `publish` helpers with all groups plus the mapping, then called `assert_recovered_rule`.
- **Result:** publication exits 0, and the publisher carries the rule correctly: the `negate` atom points to the destination name for `qualifies`. The helper still raises `AssertionError: {'negate': [{... 'fact_type': 'gnd_296dec…'}]} != {'negate': [{'fact_type': 'qualifies', …}]}`. It should have passed.
- **Consequence:** the test would wrongly fail any corpus that uses negation or an aggregate. The spec's claim about literals and aggregate arguments is therefore unproven.
- **Fix:** translate every atom position the grammar allows (body, `negate`, and the atoms inside an aggregate). Add one rule with negation and one with an aggregate to the fixture.
- **Reproduce:** `/tmp/ac4probe/test_probe.py`, run with `PYTHONPATH=tests uv run pytest -s --rootdir=/tmp/ac4probe /tmp/ac4probe/test_probe.py`.

**F2 (medium): none of the evidence T6 asks for is in the diff** — spec lines 53 and 55
- **What's wrong:** there is no `evidence/AC4` directory, no run manifest, and no private-replay entry marked unavailable for each group. The test does write `evidence.json` and `observations.json`, but only into pytest's temporary directory, which is thrown away (`tests/test_authored_model_acceptance.py:197`, `236`).
- **Consequence:** T1's requirement to "record all seven outcomes separately" and the whole of T6 can't be checked from these bytes. This may be planned for the phase record, but this diff doesn't establish it.

**F3 (low): the test never checks that recovery left exactly one installation** — `tests/test_authored_model_acceptance.py:186-196`
- **What's wrong:** after the injected interruption, the test checks that two recoveries return the same output and leave the files unchanged. It never reads the publication ledger (`review/consolidation-publications.json`) or looks for leftover staging directories. The test this seam was borrowed from does check the ledger (`tests/test_consolidation_publication.py:393-394`).
- **Current behaviour:** my probe found the product correct today: `completed=[…/CBA/out]`, `intents=[]`, and no `.gnd-consolidation-stage-*` sibling directory.
- **Consequence:** a regression that leaves a stale intent in the ledger, or a stray staging directory, would still pass AC4.

**F4 (low): the seven isolated runs check only which types were merged** — `tests/test_authored_model_acceptance.py:221-225`
- **What's wrong:** `test_one_equivalence` calls only `assert_equivalences`. It doesn't check, per group, that answers, occurrences and citations survive, or what the checker reports.
- **Consequence:** a single-group publication that merged types correctly but dropped rows or broke a carried rule would pass. The combined runs catch this only for the all-groups case.

**F5 (low): there is no fixed table of expected checker results** — `tests/test_authored_model_acceptance.py:343-352`
- **What's wrong:** the expected result is the literal `"pass"`, written in the test, and the test only checks the constraints each source declares. Nothing in `expected.json` records verdicts, and the total number of verdicts in the destination isn't compared.
- **Current behaviour:** today the destination has exactly 5 verdicts, all pass, matching the 5 source constraints. An extra constraint introduced by publication that failed or went unchecked would not be noticed.

**F6 (style): the operand-change control doesn't confirm the answer stayed the same** — `tests/test_authored_model_acceptance.py:317-321`
- The control changes `round`'s precision from 2 to 3 and checks that the rule comparison fails. Spec T4 says this must fail "even if the sampled answer happens to stay the same", but the test never evaluates the altered rule to show that the answer did stay the same.

**F7 (style): the `commit:` provenance fields hold file hashes, not commits** — A.yaml, B.yaml and C.yaml, the `commit:` lines under the imported uniqueness constraints
- The values `f8017fc…`, `fb630ce…` and `1071f1f…` are exactly what `git hash-object` gives for A.txt, B.txt and C.txt. They are not commit ids, and `git cat-file -t` can't resolve them. This has no effect on the tests, but the provenance is mislabelled.

### 2. Checked and found true

**Groups and fixture**
- The 7 groups in `expected.json` match the spec's table.
- B's `LocalFraction` and `LocalCount` have the same declarations as their A and C counterparts but are not nominated. `assert_equivalences` confirms they keep their own identity, which makes them a useful negative control.
- Each root passes `validate --require-documents` and `check`, and every sample span is checked against its document.

**Answers and checker results**
- Source answers are rate 3, 2 and 3. W1 qualifies in A and C. The published, source-evaluator and hand-written answers agree.
- With A's numerator set to 2, the rates become 1, 2 and 3. Appending a second measurement makes the uniqueness constraint fail.

**Combined runs and recovery**
- The ABC and CBA snapshots are equal, and their preview digests differ.
- The interruption is injected just after the destination directory is renamed into place, using the same seam as the existing recovery test.

**The mapped `listed` fact**
- It produces exactly one target row, with two source occurrences from A and B, each citing its own document.
- Removing one occurrence makes the witness comparison fail, as it should.

**Refusals**
- Each refusal case exits 3 with a relevant message and installs no destination. The cases are a missing decision, a wrong destination, an incompatible unit, a missing pairwise identity witness, and a widened dependency.
- The budget case (`--max-pairs 0`) exits 19 with `complete: false`.
- Source hashes are checked before and after every route.

**Unit-refusal fixture**
- After `ruamel` re-dumps it, the only change besides line wrapping is the unit.

**Matchers I tried, as the standing check asks**
- `assert_recovered_rule`, tried with a negated atom: breaks (F1).
- The hard-coded span index of 0 at line 303, tried against several spans for one row: that input is illegal, because the format requires each sample row to be named exactly once (U6, `representation-format.md:767`). Not a finding.
- `named_types`, which looks types up by display name: two types with the same name in one root aren't legal input. Not a finding.
- The literal special cases `listed`, `"shared"` and `"W1"`: these are deliberate test controls tied to the fixture, not product code.

**Claim C1**
- The fixture is synthetic and contains nothing that looks like private corpus material.

### 3. Not checked
- Whether the private corpus is unavailable: I can't verify that from the repository.
- The full default pytest suite, and the affected consolidation and evaluator suites, which T6 asks for: not run, for time.
- Behaviour of the item budget (`--max-items`): the test only uses `--max-pairs`.

Side effects: `uv run` created a gitignored `.venv` in the repository, and my probe files are in `/tmp/ac4probe`. Nothing in the repository was edited.

VERDICT: CHANGES_REQUESTED
