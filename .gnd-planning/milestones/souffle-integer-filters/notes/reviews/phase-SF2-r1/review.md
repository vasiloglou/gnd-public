# SF2 r1 review: Integer filters (`12309b26` → working tree at `91cb63c65f8e`)

All seven SHA-256 digests named in the brief match, so I reviewed the right bytes. No findings block approval. The two documentation wording points (F1, F2) are optional fixes. I edited nothing in the repository. Pytest temp files and my scratch scripts went under `/tmp`, with no pytest cache and no bytecode written.

## 1. Findings

- **F1 (documentation wording, low): `docs/runtimes/souffle.md:127-128`.** The page says "If the exporter cannot prove those bounds, it refuses the comparison." In practice the whole export is refused: exit 2, `fragment-unsupported`, and no bundle files. A reader could think only that one comparison is dropped and the rest of the program still exports.
  - **Reproduce:** use the fixture with `where: [{left: {fn: sub, args: [$b, $a]}, operator: "=", right: 9223372036854775807}]` and rows `(start -1, end 2**63-2)` and `(0, 2**63-1)`. `api.export_souffle` returns `exit_code 2, reason fragment-unsupported`.
  - **Suggested fix:** say "it refuses the export".
- **F2 (style, no observable consequence): `docs/guides/exports.md:70-71`.** The guide lists "comparisons over Integer expressions" without saying they apply only to nonaggregate rules. The export contract does say this. I only read this one; I didn't run anything.
- **F3 (remaining gap, no breaking input found).**
  - The `>` and `!=` operators are only compared against GND's own result calculator (`exact_extension_envelope`). No test pins their expected rows directly.
  - That calculator and the exporter share `gnd.terms.analyze_term` for typing, but they evaluate separately.
  - Every other operator, and `sub` argument order, `add`, `abs` and `neg`, are pinned with explicit row expectations.

## 2. What I checked and found true

**Test runs**
- **Focused tests:** default lane 22 passed. Native lane (`-m derivation_oracle`) 59 passed in about 18 s on Soufflé 2.5 with 64-bit words.
- **Tutorials:** `tools/run_tutorials.py --group runtime-souffle` exited 0 in both lanes: offline (8 blocks) and souffle (18 blocks).

**C1, results match the exact calculator: true.**
- `native_parity` keeps duplicate rows (sorted list, not a set) and compares every relation key, including empty ones. It checks each cell's type against the model roles and requires an empty unavailable map.
- Issue pins hold: `sub(end,start) >= 3000` gives `a`, and `end >= start` gives `a` and `b`. The reversed-span control is excluded.
- I worked the recursion test by hand:
  - Without the `n >= 2` filter, B would reach 4 nodes; with it, B reaches only C. So the test discriminates.
  - The `small_count` join correctly excludes the request (A, F).

**C1, legal inputs the tests lack.** I ran each natively and compared against the calculator; all matched:
- a self-join on the same item, comparing two spans' durations (`a` only);
- an entity whose reference value is Integer, with `$i > 9`;
- an Integer key with `$i < neg(sub($a,$b))`;
- duplicate head rows from several spans of one item;
- a literal-only term (`abs(-5) = 5`) combined with `!=`;
- token order across 9/10, 100/99, -10/-9 and -9/-10.

**C2, the tests discriminate the cases they claim to: true.**
- **Tamper test:** rewriting the manifest's formatting alone still verifies at 0, so the exit 3 really comes from rebuilding the program. Verify and run both return `3 input-invalid` before the tool is looked up.
- **Witness refusal:** an unrelated target with an absent tool returns `4 tool-absent`. So the `2 fragment-unsupported` for the direct and transitive targets really happens before the tool is looked up.
- **Other ways to depend on the filtered rule:** targets that depend on it through negation or through a count are also refused at 2, with no certificate written.
- **Unrelated target:** it is proved and passes independent replay.
- **CLI output:** the default output hides extensions, tool path and digest; `--raw` shows them.

**C3, the documented example: true, apart from F1.** The example runs, its assertion would catch a wrong result, the 2500→5500 threshold case is correct, and the anchor link from the guide resolves.

**Standing check for code fitted to its examples.** The diff adds no regular expressions or string splits.
- The manifest entry is found by parsing the JSON and matching `path == "program.dl"`.
- `b"max("` is a byte check on the generated Datalog. It was already there in SF1 and only asserts that the construct is present, not what the results are.

## 3. What I could not check

- I didn't produce the separate native evidence record the spec asks for (executable digest, totals, elapsed time); that is a process artifact outside this diff.
- I didn't run `scripts/test_affected.py`, Ruff or the lint baseline, the structure and inventory guards, or the full suite. They fall outside the brief's bounded trials.

VERDICT: APPROVE
