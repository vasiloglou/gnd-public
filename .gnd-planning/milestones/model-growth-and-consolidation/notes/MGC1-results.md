# MGC1 measured controls

The command `uv run python scripts/test_affected.py tests/test_evolve_kind_report.py tests/test_evolve_substitutions.py tests/test_identical_readings.py` exited 0 with **194 passed in 2.75s**. At e9d744c0 the same command exited 0 with **197 passed in 2.44s**, including the four subtype-link grades and project smoke tests.

| Criterion | Observable behavior exercised |
|---|---|
| K1 | Repeated Coffee-Bench references count once. PAINTMethod gets modifier evidence. RepaintedMethod versus paint stays a singleton, and absent or multiple references get distinct grades. Adding a supertype link to an existing entity also exercises exact, singleton, multiple and insufficient grades. |
| K2 | CulturalDataset, SWMBenchmark and LabelNoiseModel have existing alternatives, including two competing alternatives for the last. The bounded scan exposes incomplete work. |
| K3 | A GoldCustomer/LargeOrder proposal resolves to an existing Customer/Order signature and returns the existing fact ID, its reading and the substitution mapping. Historical apply, rename identity and the charged long-reading witnesses pass. |
| F1 | Validate text and JSON report both fact IDs with exit 0. The preview identifies a newly created collision and its predecessor. Apply succeeds. A rename preserving a historical collision does not create a new one. |
| F2 | Two exact facts rank above the loose groups, including the 42-member control. Exhausted candidate discovery exits 19. |
| H1 | Both report flags leave blast radius equal to plain preview and preserve successful apply. The unattended-growth guide asks the host to assess the passage, using CoffeeBench as a possible Benchmark row and ClinicalBenchmark as a possible genuine subtype. |

These checks concern the public fixture models. They make no measurement of cross-paper reuse. MGC1 adds no runtime code.

## Correction after independent review

K3 returns the existing ID, its reading and the substitution mapping. The earlier wording “both readings” overstated the output. For K1, an added supertype link on an existing entity must also report its evidence grade. The retained-sample subtype control now asserts exact, singleton, multiple and insufficient grades. H1 routes shape and kind feedback; the route for the duplicate-reading diagnostic is validation and preview as specified in F1. The reporter's #396 follow-up confirms the v0.6.6 round report met their needs in their separate replay.
