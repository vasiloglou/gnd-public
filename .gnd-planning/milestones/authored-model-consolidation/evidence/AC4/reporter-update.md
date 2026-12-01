# Reporter retest of v0.6.3

The reporter retried 15 reviewed nominations with the original three programs. Discovery produced 110 groups from YAML, matching JSON. A diagnostic publication carried all 57 derived facts and passed the checker with the derived rows supplied. [Reporter’s retest](https://github.com/vasiloglou/gnd-public/issues/379#issuecomment-7300052775)

Five entity and measured-value groups still refused on constrained facts. The reporter counted 10 top-level single-fact uniqueness constraints, 7 value constraints, 12 guarded cross-fact checks and 1 ring constraint. All 30 were deontic. The two naming groups encountered a different refusal. Removing the notes in a diagnostic copy allowed their publication. The per-group public and reporter outcomes are recorded in results.json.

## Independent probes

The probes used a clean checkout of the default branch at e4fdd810 with temporary copies of the AC4 fixtures. They establish public reproductions. The reporter holds the three original programs.

| Report | Public input change | Observed result |
|---|---|---|
| #379 | In A, place a deontic uniqueness constraint at model level with explicit role references to work and numerator on measurement. Review the work equivalence. | The model loaded. Preview exited 3 with “equivalence would change the player of a constrained source fact”. This reproduces a single-fact, model-level key. The private value, guarded and ring cases are reporter evidence. |
| #383 | Add one top-level deontic note to A about an unresolved ambiguity, then review the backend-name equivalence. | The model loaded. Preview exited 3 with “needs a scoped translation of its operations or review notes”. The same AC4 equivalence published on the unchanged control. [Issue #383](https://github.com/vasiloglou/gnd-public/issues/383) |
| #384 | Give A a cited asserted Float row with value 82.78. Publish the backend-name equivalence and trace that row with its original model and document. | Publication succeeded. The shipped trace helper exited 2 with “reconstructed roles disagree with original row”. Both sides decoded to the same one-role row with value 82.78. [Issue #384](https://github.com/vasiloglou/gnd-public/issues/384) |

## Follow-up scope

Keep #379 open. Its remaining constraint families need source-specific verdict tests, including populations where widening changes a verdict. For #383, preserve and recover notes under their source identities and keep operations and rejected proposals under their existing gates. For #384, compare source and publication numbers under the same representation and test equal fractional values, genuinely different values, and precision boundaries. These proposals require separate implementation decisions.
