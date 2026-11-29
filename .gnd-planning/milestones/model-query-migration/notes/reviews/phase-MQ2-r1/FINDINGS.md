# MQ2 findings

Direct Claude Code review of the phase diff at c0afc59e returned APPROVE.

| Finding | Reproduced | Class | Disposition and evidence |
|---|---|---|---|
| F1. Retained computed receivers share the original fallback | Yes | Completeness | Corrected the per-occurrence dispositions for call and subscript receivers. Their evaluation needs a caller pin before migration. The anchors entry now names the component layer rule. |
| F2. Four comprehension iterables have redundant parentheses | Yes | Hardening | Deferred to the next edit of these comprehensions. The parsed expressions match, Ruff passes, and the source-bound readers retain the reviewed phase bytes. |
