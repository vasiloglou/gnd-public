---
milestone: model-query-migration
station: milestone-close
scope: milestone-close
date: 2026-11-28
---

# Model query migration

[MQ1](002-phase-MQ1.md) and [MQ2](004-phase-MQ2.md) completed in order. The [plan gate](001-plan-gate.md) and [MQ2 gate](003-MQ2-spec-gate.md) record the delegated decisions. The [light close panel](notes/close-review-r1.md) examined the three artifacts committed at 84fc7181. Five of six seats returned valid opinions. Gemini returned malformed output. All twelve concerns from Claude, Qwen, Kimi and GLM anchored to the input. Codex returned no concerns. The panel validated four shared concern groups; the run digest is 9adc5747074f34104a38266d21849be5006cea215d217545c7bea3e938fd96a1.

* The [negative controls](evidence/MQ2/discriminate.py) patched the lookup used by each caller in memory. A copying roles selector failed all 61 vectors, optional reference lookup failed all three strict consumers, reversed duplicate selection failed both IR maps, and an unsorted traversal failed the live declaration consumer. Each restored lookup passed the identical vector. Run with PYTHONPATH=tests and the project's Python.
* The [layer comparison](evidence/MQ2/layer-comparison.json) measured zero wrong-way edges and zero allowances on both b437e30d and 84fc7181. Both revisions produced identical parent-package initialization cycles. A wider 48-case selection caught a historical package-initialization ratchet failure on those same cycles. The dedicated direct/dynamic query policy and damage cases passed.
* All 418 pairwise object-identity checks passed. The older package tests check additional properties. For example, the historical model schema loader's qualified name changed when its implementation moved. The [17-node comparison](evidence/MQ2/historical-test-comparison.json) includes source-body, name metadata, size and scope checks for model, primitive and checker owners. These were present at the predecessor to MQ2. RI1 rechecks live import and patch behavior. The body and package-size history belongs to the corresponding implementation homes. The three MQ2 checker hash successors in 84fc7181 match both sides of the changed source. Claude read c0afc59e before these test and description repairs.
* The [dispositions](evidence/MQ2/dispositions.tsv) bind 284 retentions to individual consumers and reevaluation triggers. The [policy delta](evidence/MQ2/query-successor.json) names the three added owner reads individually. The roles owner preserves the exact fallback and object identity, the reference owner preserves required lookup, and the typed IR owner preserves last-wins duplicates. Each stays charged once. All 351 starting occurrences are accounted for. The new total is 287 occurrences across 227 rows.

The 16 ordinary guard files listed in the project phase rules passed 873 tests with two exclusions under the project's default marker expression. The focused and affected selections passed 113, 392 and 70 tests. Ruff and the strict component index passed. The additional historical suite returned 233 passed and 17 failed at both revisions.

Delegated approval (auto=true), November 28, accepts both phases and each retained row in the disposition table under the plan and its recorded scope. Issue #305 and GitHub milestone 9 remain open until integration. [PR #353](https://github.com/vasiloglou/gnd-public/pull/353).
