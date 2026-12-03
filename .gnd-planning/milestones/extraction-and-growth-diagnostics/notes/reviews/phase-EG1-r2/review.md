# Review: phase-EG1-r2 (`d819a40a` → `d47ef76514fd`)

I requested changes: claim C1 is false in two places. On legal models, the code list shows labels that `gnd verify` rejects. Separately, nothing records which kind of bundle an extraction was made from, so "blind fidelity" is only checked on the bundle handed to `gnd fidelity`.

All 23 SHA-256 values in the brief match the files I read. While I was reviewing, another session changed three files the brief doesn't name: `tests/support/pyrel_application_successors.py` (one added line, an EG1 `dynamic-query-successor.json` path), a new untracked EG1 `dynamic-query-successor.json`, and a new `phase-EG2-spec.md`. I didn't write them, and I didn't review them. I rechecked the hashes of the four changed source and test files after that and they still match.

The first round's run (`phase-EG1-r1`) produced no review. Its `review.log` shows the `claude -p` command line was malformed: the prompt was taken as the value of `--add-dir`. So this is the first review of this code.

## 1. Findings

**F1: a type-wide value constraint placed under a fact type is left out of the code list.** `src/gnd/extract/guidelines.py:83`
- **What's wrong:** the selector skips any constraint whose owner is a fact type (`owner is not None`). But the checker applies such a constraint, when it has no `role_ref`, to the value type on every role it plays, including roles in other fact types.
- **What someone sees:** the code list advertises labels that verify fails on any role.
- **How I reproduced it:**
  1. Start from `polarity_codes.orm.yaml`.
  2. Add an inline constraint under `assertion_has_polarity`: `{type: value, object_type: polarity, allowed: [asserted, negated], status: confirmed, modality: alethic, …}`.
  3. Add a second fact type `other_pol` with a `polarity` role. `gnd validate` reports OK.
  4. `gnd extract --value-lists --guidelines` prints `String codes for "polarity": ["asserted", "negated", "speculated"]` in both prose files.
  5. A population that contains only an `other_pol` fact with `speculated` gets verify exit 1, failing `fact_types[assertion_has_polarity].constraints[0]`: "Each polarity value must be one of ['asserted', 'negated'] — violated: 'speculated'".
- **Should have:** listed `["asserted", "negated"]`.
- **The test pins the wrong result:** `test_extract_value_lists.py:113` adds an inline `["local"]` rule and still expects all three codes. Under the checker, that rule makes all three codes fail.

**F2: a confirmed list mixing strings and numbers is skipped, so it never narrows the code list.** `src/gnd/extract/guidelines.py:88-90`
- **What's wrong:** a list like `allowed: ["asserted", 2]` on a String type passes `gnd validate`, and the checker enforces it. The selector drops it instead of intersecting its string members.
- **What someone sees:** the list shows `["asserted", "negated", "speculated"]`. Verify passes `asserted` (exit 0) but fails `negated` (exit 1).
- **How I reproduced it:** add the mixed rule as a second confirmed, alethic, top-level constraint on `polarity`, then extract and verify both labels.
- **Should have:** listed `["asserted"]`.
- **The test pins the wrong result:** `test_extract_value_lists.py:109`.
- **Common cause of F1 and F2:** a declaration the checker enforces type-wide is excluded from the intersection, when it should still narrow it. Spec §6.1 does say to exclude mixed lists and non-top-level rules. So the code follows the spec here, but it breaks the conjunctive meaning that §6.2 and C1 promise.

**F3: the extraction doesn't record which bundle kind it was made from, so blind fidelity can be bypassed.** `src/gnd/fidelity/service.py:301, 311`
- **What's wrong:** the blind check only looks at the `value_lists` field of the bundle passed as `--artifacts`. The extraction sidecar ties an extraction only to the model, the document, the population and the projection. The projection, applicability file and header template are byte-identical in both modes; the new test asserts this at `test_extract_value_lists.py:39` and `:422`.
- **What someone sees:**
  1. Extract with `--value-lists` into directory A and run the extraction skill from A.
  2. Run `gnd extract` without the flag into directory B.
  3. `gnd fidelity --artifacts B` passes every check in `fidelity/service.py` around line 296 and reports the case as a blind result.
- **How I checked it:** by reading the code, not by running it; building a full fidelity case was out of scope. The test helper `tests/test_verify_cli.py:_write_sidecar` illustrates the problem: it always builds a blind bundle to bind the sidecar, whatever bundle the extraction actually used.
- **Possible fix:** record the mode, or the index or prose digest, in the sidecar and check it.
- **Severity:** hardening. The skill guidance does tell extractors to refuse a disclosed bundle when working blind.

**Style, no observable consequence:** the `fidelity.service` entry at `dev/components/COMPONENTS.md:978` has a grammar slip ("…bundle and Authenticate extraction bundles…").

## 2. What I checked and found true

- **The new tests pass:** all 7 in `test_extract_value_lists.py`, and the 2 extract nodes in `test_rf1_cli_pins.py`.
- **Escaping round-trips exactly:** I ran codes containing a backslash, a tab, a 5000-character string, `\x01`, `<!-- -->`, `## Fact type \`x\``, `\u0085` and `\ud7ff` through both `code_dictionary` and `render_guidelines` (which passes lines through `line_text`). Each produced exactly one line, and `json.loads` gave back exactly the sorted input. It uses `json.dumps` rather than a regex, which is the right tool here.
- **Constraint fields are required:** `status` and `modality` are required by the schema's `constraint_common`, so the `rule.get("modality", "alethic")` default never applies.
- **Role-scoped constraints:** a `role_ref` rule narrowing the only role is left out, so `negated` is shown but fails verify. Spec §9 explicitly excludes role-specific lists, so this is not a finding.
- **String ranges:** a confirmed range `{min: "a", max: "r"}` next to a list containing `zzz` still shows `zzz`. Verify marks string ranges "unchecked" (exit 4) rather than failing, so there's no contradiction to report.
- **Index mode check:** `value_lists` set to false or left out counts as blind, and any other value is refused. The check runs before the model's digest is checked or any prose is read.
- **Flag off:** the bundle is unchanged, and the blind header text is kept when `code_lists is None`.
- **Verify behaves the same in both modes:** the projection is identical across modes, and an out-of-list literal is reported the same way in each.

## 3. What I couldn't check

- I didn't run F3 end to end, because building a complete fidelity case was out of scope.
- I didn't look at how the guidelines show coded *reference* values of an entity (for example, an entity identified by a `polarity` value): the role line names the entity's ID, not `polarity`.
- I didn't run the full affected-test selector or the guard block.
- I didn't review the concurrent EG1 `dynamic-query-successor.json` change, since it isn't in this diff.

I wrote nothing in the repository; the probe files went in a temporary directory, now removed.

VERDICT: CHANGES_REQUESTED
