# Independent review of phase 6

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Missing role map for a private hand-built head | yes | hardening | deferred | — | On beast-3 direct _Session.run with Plan(("h",), (), {}, {}) raises KeyError for h before checking components. The public builder populates each selected role and the public support guard catches exceptions. Track malformed private plans in #443 integration. |
| 2 | Cached filter decisions rely on pure expressions | no | hardening | rejected | — | Inspection of filter_binding and project_head in derivation_backend_duckdb_numeric.py shows only ordered terms over the supplied binding. The compiled variable list supplies those terms. Reassess if context-dependent expressions are ever added. |
| 3 | Alternative spellings could affect binary exact comparisons | no | hardening | rejected | — | On beast-3 canonical_scalar gave token 1 for 1, 01, 1.0 and 1.00, token 0 for negative zero, and token 1/2 for 2/4 and 1/2. The loader and literal checks require canonical text. No mismatched comparison found. |
