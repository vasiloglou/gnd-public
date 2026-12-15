# The running agent's report, as returned

A fresh agent was given the questions, the two skill pages and the how-to,
and nothing from the tests or the planning folder. This is its report. Paths
are relative to its run folder; `run-a` used the needs file as the skill
says to write it, `run-b` the workaround.

## Results

A. Partly. `gnd catalogue check` exit 0, `gnd needs review` exit 0. `gnd needs check` ends at exit 4 with the needs file written as the skill says (count as a computed part): 3 pass, need 4 `unchecked`: "clause 1: a part is computed, not read from a stored role". It reaches exit 0 only with a workaround file where need 4 returns the (pier, vessel) rows and the answer is the row count.

B. Succeeded mechanically, twice (same document, reply and grown model; different needs file).
- run-a (faithful needs): grown-model `needs check` exit 4, `needs review` 0, `readiness` exit 1, `ready: false`.
- run-b (workaround needs): `needs check` exit 0, `needs review` 0, `readiness` exit 0, `ready: true`, 4/4 pass, 0 uncleared, 0 families, checkpoint not held.

10 pending rules, all confirmed alethic. 4 gap items (name-keyed-entities) kept with a reason.

C. Succeeded. Rows are right: 6 lengths; 6 (pier, vessel, berth) rows; seasonal = MV-101, MV-103 (North), MV-105 (South); count North 4, South 2 (faithful file, exit 4), or 4+2 rows (workaround, exit 0).

## Where the text was wrong or missing

- gnd-question-spec/SKILL.md step 7 says "write the rule in the binding". A binding refuses it: "ERROR: needs file refused: $.needs[3].binding: unknown key 'aggregate'". needs-format.md says a clause "has the keys of a structured derivation rule" but lists no `aggregate`. I had to work out that the count must be a derived fact type in the model.
- Then needs-format.md makes such a need `unchecked` (exit 4) always, so "Growth starts only when all three exit 0" and readiness (`ready` needs every need to pass) are unreachable for any computed question. No page says what to do. The skill's example has no computed need.
- Readiness headline reports the unchecked need as `"failed": 1`, though nothing failed.
- The skill and how-to do not say the vocabulary/reply must contain the derived fact type, nor that the catalogue cannot be regrown (reply format has no reference population); the grown model has no catalogue.
- Step 5 (identity): the material gives a mooring no identifier; I invented a mooring number. No guidance on role-identified entities in the needs/skill pages.
- The first `run checkpoint` exits 1 (held) and `gap-report` exits 1; the how-to shows them as plain steps without exit codes. `--record-review`, the `gnd-resolutions-v1` and decisions file shapes, and `--interval 1` appear only in specification_replay.py, not in the how-to or the Specification mode section. Without the replay script I could not have finished.
- how-to step 3 shows `--keeps keeps.json` with no format pointer (not needed here).
- `--population` rows cover all parameter values; nothing lets you supply {pier}. Decimal "11.0" comes back as "11".

## Attempts

needs check (vocabulary): 3 attempts (exit 3, exit 4, then exit 0 only with the workaround). catalogue check: 1. needs review: 2 (first exit 3 from the same refused file). Part B commands: each passed first time. Grown-model needs check: 1 per run.

## Not verified

- I did not run specification_replay.py itself, only read it.
- Held-round / specification_gap path, keeps and families, and a non-confirm decision were not exercised.
- `catalogue check` was not run on the grown model.
- Whether the workaround need is an acceptable reading of "computed" is the owner's call; it does not make the model compute the count for the check.
