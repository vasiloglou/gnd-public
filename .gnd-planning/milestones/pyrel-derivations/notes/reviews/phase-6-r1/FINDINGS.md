# Independent review of phase 6

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Conservative refusal of a disjoint plain join | yes | hardening | deferred | — | On beast-3 plain Integer inputs 5 and 7 for group g refused unsupported-feature. Inputs (5, 7) and (7, 8) compiled. The approved phase permits conservative refusal. The #443 integration maintainer owns wider empty-join support. |
| 2 | Asserted sibling control missing | yes | completeness | deferred | — | The supervisor added an independent check on beast-3 with a four-edge asserted chain and a separate asserted arc of the same shape. PyRel and Python returned the same ten pairs. Retain a permanent case in the #443 integration suite. |
| 3 | Missing edge metadata in benchmark | no | hardening | rejected | — | The selected edge and its fact metadata originate in the same index. The sibling control found the edge and the 200-case driver checked the timing omissions. No legal model with absent metadata was shown. |
