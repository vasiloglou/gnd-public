# Milestone 20 results for the close review

Revision: the commit that adds this file. No file under `src/gnd` was changed by this milestone; the process cleanup fix came from another branch.

| Criterion | Evidence | Result |
|---|---|---|
| C1 inventory | [contract](../../notes/tool-compatibility.md), [phase 1 record](../../002-phase-1.md), `tests/test_trace_tool_compatibility.py`, 96 samples in `evidence/phase-1/samples.json` | 24 command rows run on a control and on two models with an unknown rule. 15 further rows for Python, sessions and absent parts |
| C2 vectors and expectations | [phase 2 record](../../004-phase-2.md), `tests/fixtures/trace-compatibility/v1/`, `tests/test_trace_vectors.py` | 18 runs match the answer key that was ruled first. Nine future verdicts, 25 refusals and six gaps are pending. A blind reader agreed on 9 of 9 verdicts |
| C3 documentation | `docs/reference/trace-compatibility.md`, its diagram, six linked pages | Strict build exit 0, 21,883 links checked, runnable blocks executed by the tutorial test |

| Gate | Exit | Output |
|---|---|---|
| Focused tests | 0 | 332 passed |
| Tutorial and release documentation tests | 0 | 114 passed |
| Guard list | 0 | 416 passed; 527 passed after one link repair |
| Affected tests | 0 | 462 passed |
| `uv run ruff check` | 1 | 116 findings, the count reported on main; none in files of this milestone |

## Known limits

- No tool supports trace rules. Nothing about future behaviour has run.
- Lean, Soufflé and PyRel engines were not run. Unknown rules were not tried on `gnd evolve` and `gnd exp run`.
- Codex reviewed each phase twice and asked for changes each time. The last repairs, 6b6e946b and d855d973: the first was read in phase 2, the second by nobody.
- The plan was ruled with three valid panel responses, by an owner exception for that gate.
- The new page has no navigation entry. The coordinating session adds it.
