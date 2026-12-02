# GR5 · Public documentation and compatibility gates

The [migration guide](../../../docs/agents/skill-migration.md) maps every historical name and describes the split workflows. The installation, marketplace, operation and growth guides, release notes, and contributor entry points use the revised catalog. The strict Zensical build passed. The rendered site passed all 20,595 local link, asset and anchor checks. The installed candidate passed both GR1 bookmark inventories, the historical reference-link checks and the catalog comparison under optimized Python.

The [independent diff review](notes/reviews/phase-GR5-r1/review.md) verified both sets of historical bookmarks and identified four documentation verification and preview issues. The [dispositions](notes/reviews/phase-GR5-r1/FINDINGS.md) describe the fixes.

The final affected-test run passed all 1,191 selected cases. The final wheel has the same SHA-256 digest as the GR4 trial wheel. Its 33 installed descriptions exactly match the input to the successful blind routing checks on both hosts.

The [full-suite record](evidence/GR5-verification/suite.json) lists the individual results. The initial run completed with 23,500 passed, 83 failed, 49 skipped and 1,142 deselected. After the repairs, 17 of the 83 passed on replay. All 66 remaining failures also failed when replayed in a clean Git checkout of 48a67056 with its locked dependencies. The mandatory full-suite gate remains open and the PR remains a draft.
