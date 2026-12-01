# GF4 local verification

| Public operation | v0.6.6 (b3083a89) | GF4 |
|---|---|---|
| Redundant modify or cancelling addition/deletion, with default, additive or kind-report preview | 70, empty blast radius | 3, evolve:no-change |
| Verify a relative-path extraction with the original spelling | 0 | 0 |
| Verify with the absolute path to those bytes | 3, deterministic header mismatch | 0 |

The baseline used the four-type Benchmark/CoffeeBench model and a legacy GF2 sidecar. The regression suite also verifies renamed root files with pinned includes, refusal for changed included bytes, and ambiguous or unsafe bundle artifacts.

Run `pytest -q tests/test_growth_feedback_repairs.py tests/test_lx1_flattening.py` for the dedicated checks (42 passed). The affected suite against 20457ea6 plus the explicit GF1, GF2, fidelity and evolution regressions passed 1,134 tests. The strict component check reported zero findings. Independent diff review is pending.
