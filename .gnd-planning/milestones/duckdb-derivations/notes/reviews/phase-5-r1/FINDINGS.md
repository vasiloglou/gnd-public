# Phase 5 independent review

GLM-5.4 approved the repair after static review. The supervisor ran additional checks against the same code on beast-3. The round-six selective Decimal case now passes. The larger duplicate-proof experiment below is a separate performance limitation for the close panel.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Unused count SQL on term queries | yes | hardening | deferred | — | The constructor still builds count_sql at lines 414–418. The run loop skips that count at line 649. Remove the unused construction when separating the query representations. No incorrect output was observed. |
| 2 | Differential evidence at the work limit | yes | completeness | deferred | — | The native test covers refusal but lacks the Python comparison. The supplemental experiment below fills the evidence gap. The backend maintainer should retain a paired control before registry admission. The prediction that Python also refuses was false. |
| 3 | Only the first predicate can prune | yes | hardening | deferred | — | The code checks only the first comparison to preserve error order. Both predicate orders pass the existing 100,001-row control. The predicted million-row timeout remains unverified. Measure high-volume predicate ordering separately before broadening performance claims. |
| 4 | Numeric ordering wording | yes | completeness | deferred | — | The reference discusses Decimal and Rational here. Integer ordering in the plain path uses exact BIGINT comparisons. Narrow the wording on the next reference update. |

## Supplemental public and private comparison

Use a three-role fact with Decimal lhs and rhs both equal to 1, plus a different Integer proof from zero through n minus one. Filter lhs equal to rhs and project the two Decimal columns. The single distinct output has n proofs.

| Proofs | Python public | DuckDB public | DuckDB private session |
|---:|---|---|---|
| 100,000 | One row | Timeout on all three attempts | One row with 100,000 intermediate bindings in 15.843 seconds |
| 100,001 | One row | Resource limit | Resource limit |

The two timed public repetitions took 5.508 and 5.507 seconds including cleanup. The private diagnostic ran without the public deadline. Its success cannot qualify a public call. At 100,001 the plan expressly requires refusal before deduplication. At 100,000 the public deadline prevented completion. All refusals returned empty extensions. The limit and deadline were unchanged. This leaves a performance risk even though the fixed 200-question benchmark passed and the original large source with one survivor is eligible. The panel should assess this limitation before any close ruling.
