# Phase 1 verification against C1

December 23, 2026, by the session that took over milestone 19. Phase 1 inputs came from `codex/474-trace-policy-coverage` at `6e08f663`, merged unchanged in `939e2bcc`.

| C1 clause | Result | How it was checked |
|---|---|---|
| 24 + 33 + 41 formulas match the PDF | holds | Recounted `formulas.tsv`, then read all 98 rows beside pages 26–30 of the PDF (SHA-256 `f7a79eab…`). Ordinals, pages and content agree. |
| Every Airline clause has a disposition | holds | 128 rows, each with one. The policy lines without a row are headings and bare field lists only (lines 17–23, 30–33, 46–55 and section titles). |
| Duplicate ordinal and missing span detected at equal totals | holds | `tests/test_trace_policy_inventory.py`, 4 passed. It substitutes a duplicate in each table and requires a failure. |
| Two readers, policy and neutral histories only | holds | The driver log keeps the prompt builder: policy text plus `histories.json`, all tools forbidden except one write. It also logs that both prompts are byte-identical apart from the output name. |
| Readers were independent | holds, with a limit | Two separate sessions, one after the other. Both are the same model, so shared blind spots are possible. |
| Labels frozen before any checker output | holds | The digest `2edeec16…` was computed at 02:14 UTC on December 22 and committed in `d82e0cac`. It reproduces today. No GND or Soteria checker ran in that window. The archived December 18 verdicts existed, but were not in either prompt. |
| Disagreements and both cabin readings kept | holds | No label disagreements. H02 keeps both readings in both files. |

## Two things a reader of these tables must know

1. **`disposition` in `clauses.tsv` says whether a printed formula covers the clause.** It does not say whether GND can. "Unsupported" there means no formula. For example, "at most 5 passengers" is unsupported in the table, yet the archive already checks it in GND. Phase 2 measures GND separately.
2. The plan asks for a status and provenance on each clause. The frozen table has neither column. `policy-map.md` gives the revision for the whole table, and must also state the status: explicit policy text, extracted by a model, not reviewed clause by clause by the owner.

## Left before the phase 1 record

- Reword `policy-map.md` for finding F4 and point 2 above. The five frozen files do not change.
- Token capture already covers this phase: the private journal has 8 completed runs in 8 sessions, all with observed usage.
