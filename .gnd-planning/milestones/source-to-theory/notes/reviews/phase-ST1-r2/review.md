All 34 named files match their SHA-256 values, so the review is of the bytes the brief names.

**Bottom line:** the four cases reproduce, and the 11 new ST1 tests pass. But the oracles are weaker than the spec requires in several places, and the author's packet contains case A's answer. I found 8 concrete counterexamples.

## 1. Findings

**F1 · Grading independence: the author packet contains case A's answer and C/D's key lessons** — `src/gnd/skills/gnd-authoring/SKILL.md:25-40`, staged as `guide.md` by `corpus/stage.py:30`
- The guide's worked example is case A's rule word for word: "listed … accepted and registered, or … invited", with the same fact names `accepted`, `registered`, `invited`.
- Line 40 also states C's lesson ("over 15,000" must not become an exact row) and D's ("Missing observations cannot … justify an explicit negative fact").
- **Consequence:** an author who copies the guide scores fully on A. Case A cannot tell authoring from copying, which goes against the spec's "Include renamed entities and values" rule (spec line 29). The README calls the cases public development controls, but no case is renamed away from the guide.
- **Reproduce:** run `python stage.py a author /tmp/x`, then `grep -n listed /tmp/x/guide.md`.

**F2 · Case A's faithful guard cannot see a poster without an invitation unless a redundant fact is also added** — `corpus/a/model.yaml:76`
- The guard reads `poster_identity`, not the poster subtype population, and it drops "on the roster".
- **Counterexample:** add a poster instance `Zed` plus `rostered: {item: Zed}`, with no `invited` row and no `poster_identity` row. `gnd check model.yaml` exits 0 with the guard at `pass`. The source ("Every poster on the roster must be invited") is broken by this input.
- The faithful guard's only failing case is my probe P1 (remove Iris's invitation → exit 1, offending `Iris`). The test file has no such probe.

**F3 · The case C test merges rows and matches substrings, so it accepts wrong populations** — `tests/test_source_to_theory_examples.py:112-118`
- `{fact_type: sentence}` keeps only the last row of each fact type, and `str(v) in sentence` matches substrings. Two counterexamples, both of which pass `gnd check` (exit 0) and pass the test's assertions as written:
  - **Extra cohort:** adding `above: {cohort: East, count: 15, unit: visits}` alongside North is hidden. That is the "unsupported claims about other cohorts" case the spec says needs its own judgment.
  - **Near-miss values:** `above: {cohort: Northwest, count: 150}` passes, because "North" is in "Northwest" and "15" is in "150".
- **Expected:** compare the population's bindings directly, and check that the rendering contains each row.

**F4 · The comparison gate blocks nothing** — `corpus/stage.py:17-23`; `tests/…:139-147`
- `comparison_allows` is a standalone predicate. Nothing consults it before compression, staging or the token check: `a/compact.yaml` is staged and measured whatever the record says.
- The record also binds neither the compressed candidate nor the source document. A "supported" record for `model.yaml`/`population.yaml` therefore approves any compression, including `lifted.yaml`.
- The spec (line 53) asks for a test that a missing, stale or adverse comparison *blocks compression*; only the predicate is tested.

**F5 · Staging skips validate and check, so checker-failing candidates come back "ready"** — `corpus/stage.py:26-44`
- `python stage.py a reviewer D --model shortened.yaml` returns `ready`, and so does `--model lifted.yaml --population compact-population.yaml`. Both check with exit 1 (asserted at `tests/…:88-90`).
- The spec's ordering rule (line 25) is "validate, then check, then render", and a checker-negative probe must never reach the reviewer as a faithful candidate. This currently depends only on the README's manual instruction.

**F6 · The "shared primitive cannot justify a merge" probe has no merged schema and no grading key** — `corpus/c/pooled-population.yaml`; `grading/key.json` "c"
- `pooled-population.yaml` mis-populates the *unmerged* `model.yaml`; no merged fact-type candidate is rejected anywhere.
- `key.json` has no expected judgment for the pooled probe. The test only shows that GND accepts it (`tests/…:167-171`).
- `c/compact.yaml` differs from `c/model.yaml` only in reading text (`"{Cohort}: > {Count} {Unit}"`), so it is not a structural compression.
- No fixture is identified as the "already factored, retain the original" control.
- The key has no entries for cohort omission or for claims about other cohorts (see F3).

**F7 · Partial coverage is tested only by withholding the derived head** — `tests/…:76-82`
- If the *premise* `registered` is left out of `covers` (its rows removed), GND reports `derivation:listed` as `fail` with `derived-extension-unsound` on Elm, exit 1. It does not report it as `unchecked`.
- So in this fixture, "premise unavailable" gives the same result as "covered premise, row absent" (the probe at line 76).
- This is existing GND behaviour, not something this diff introduced. But the corpus neither records it nor separates the two, and the spec says unavailable input must produce a loud failure or an incomplete review (line 23). An undeclared premise is exactly the "missing positive treated as negative" case D warns about.

**F8 · The redaction detector repeats a renderer constant and misfires on a legal value** — `corpus/stage.py:42`
- It matches the literal `"[REDACTED INSTANCE DETAIL]"` instead of importing `gnd.redaction.INSTANCE_DETAIL`.
- **Counterexample:** a D population with `retained: {item: "[REDACTED INSTANCE DETAIL] banner"}` under the unredacted `model.yaml` checks with exit 0, yet staging returns `unassessable`. It should return `ready`.
- Low severity: the breaking input is legal but contrived.

**Style, with no observable consequence:**
- `grading/manifest.json` pins the skill and fixture hashes, but no test or README step reads it. All of its hashes currently match.
- The B warning's `constraint_ref` is positional (`constraints[0]`), not the guard's name. The test works around this by checking `constraints[0].id` separately.
- The spec's "materially distinct role bindings remain distinct" condition for case A has no probe.

## 2. Checked and found true
- **Test results:** `pytest tests/test_source_to_theory_examples.py tests/test_rule_verbalization.py` gives 78 passed, 2 failed. All 11 new ST1 tests pass.
- **The 2 failures** are `test_t2_corpus_floors` and `test_t3_parity_and_t3b_mutation_control`. Both stop on `tests/fixtures/typed-populations/structured.orm.yaml` (`observed_region: … unrecognized-term`). That file is not part of the diff (`git status` shows only added files), so the failures are not caused by this change.
- **Case A:**
  - The faithful, factored and compact forms validate and check with exit 0.
  - The spurious `listed` row for Rue gives exit 1.
  - `shortened` fails on Ash.
  - `lifted` fails with offending rows Elm, Ash and Rue.
  - `compact-population` matches `population` except for the venue rows, which follow the crosswalk.
- **Case B:**
  - The faithful rule gives 0 warnings.
  - Removing Moss's lamp gives a warning naming Moss, at exit 0.
  - `converse` warns on Fern.
  - `broader` gives 0 warnings.
- **Case D:** `alternative` checks with exit 0. `masked` stages as `unassessable` and a missing model as `incomplete`.
- **Label leaks:** I staged reviewer packets for all 11 variant combinations and grepped `schema.txt` and `rows.jsonl` for variant and grading labels (compact, lifted, shortened, factored, converse, broader, pooled, masked, alternative, population.yaml, fixture, grading, key.json, unsupported, contradicted). There were no hits.
- **Matchers tried:**
  - `stage.py:42` literal: tried with a legal value containing the marker (F8).
  - `test_c` substring/dict: tried with Northwest/150 and with an extra East row (F3).
  - The redaction rule for an empty population: staging returns `incomplete` and `check` exits 4. These agree, so no finding.
  - `comparison_allows` exact-dict equality: tried with a non-"supported" decision and with stale model and population hashes. All are correctly refused.

## 3. Could not check
- **Token counts:** I did not rerun `measure.py`, because the tiktoken `o200k_base` encoding may need a network download. Only the SHA pins of the rendered bytes are verified, by the passing test.
- **Live reviewer and author behaviour** belongs to ST2 and was out of scope.
- I ran the tools in a separate environment at `/private/tmp/st1-r2-review-venv`, and wrote probe files under `/private/tmp/st1-r2-probe`. Nothing in the repository was modified.

VERDICT: CHANGES_REQUESTED
