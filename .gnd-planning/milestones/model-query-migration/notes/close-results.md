# Model query migration results

The MQ1 source inventory records 351 counted expressions in 287 rows. Each entry identifies its source and enclosing operation. Sixty-seven caller vectors qualified for migration. MQ2 routes 61 fact-role reads, three strict reference reads, two typed IR reads and one live declaration traversal. The exact policy removes 63 rows and adds three shared-owner reads. The resulting 227 rows contain 287 occurrences. The original 284 retained occurrences each have a responsible owner and reevaluation trigger in evidence/MQ2/dispositions.tsv.

The expression tests bind each original caller to the actual new lookup and check order, identity, missing vs null, malformed data and duplicate-ID precedence. The public model verbalizer also runs against a live mutated model. The 113 focused tests, 392 affected consumer tests and a separate 70-test public selection passed. In 43 isolated Python processes all 33 changed runtime modules imported and 418 distinct historical import pairs retained identity. The initial independent Claude Code MQ2 review approved and its findings ledger records the corrected retention descriptions and the cosmetic deferral.

The historical RF6 package and move suites returned 233 passes and 17 failures both at the pre-MQ2 revision and after the three affected checker source hashes received exact successors. The failure node IDs match in full. See evidence/MQ2/historical-test-comparison.json. The 16-file ordinary guards are a separate selection. Ruff and the strict component index passed.

The final ordinary guards passed 873 tests with two normal exclusions in 254.10 seconds.
