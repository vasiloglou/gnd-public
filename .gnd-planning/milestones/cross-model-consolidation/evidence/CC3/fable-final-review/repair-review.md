# Bounded re-review of B1–B3 at `24926b11`

**Verdict: the patch answers B3 and B2 on inspection, but B1 stays open until the post-repair results are recorded.** I found no new code blocker, though one outcome of the pending run would reopen B3. Nothing was run. I saw only the diff and the disposition, not `checks.json`, `verification.json`, `gnd.universe` or `scenario()`.

## B3: answered, on one condition
- **Repair:** `check_population_scopes` ignores modality, runs before `_measure` in `validate_destination`, and treats every pinned type as owned by all sources. The shared-seed-player case therefore refuses for alethic and deontic rules alike. Both tests assert the scope-specific message and that no destination is created.
- **Breadth:** a mandatory rule on a pinned player now refuses whenever a second source exists, whether or not that source has individuals of the type. A `lift_constraints` approval does not release it. This is the safe direction and acceptable as a recorded limit.
- **Condition:** the refusal must not hit an accepted case. I cannot tell from the diff whether the measurement case's note rule has a pinned player, or a pinned ancestor if `universe_types` returns ancestors. A "cannot preserve source scope" failure in the measurement replay reopens B3 as over-refusal of a reviewed case.
- **Coverage (non-blocking):** only the `mandatory` branch is tested. Record the disjunction, exclusive-or, subtype-partition, value and object-cardinality branches as inspected-only, or add a test for each.

## B2: answered in design, evidence incomplete at `24926b11`
- **Repair:** `assert_reviewed_files` pins every file except `reviewed-proposal.json` to the archived inventories. It covers the measurement case on all routes, the reviewed-type case, and the four issue routes against `route-evidence.json`. The corrected-prose test pins the three merged renderings to its blind basis.
- **Evidence owed:** of these, only the corrected-prose check is in your list of reproduced tests. The other three replays are the substance of B2 and must pass on `24926b11`. They are also the only tests that would catch a byte change from the membership-reading edit or a B3 refusal.
- **Archives:** `publication-receipt.json`, `route-evidence.json` and the `basis.json` files must be byte-identical to `1d7557a2`. If they were regenerated, the check is circular.
- **Proposal file (non-blocking):** the exemption for fresh decision IDs is reasonable, but the rest of that file is now unpinned. Compare it to the archive with decision IDs normalised.
- **Corrected prose (non-blocking):** if its basis lists source-view inputs, pin those as well as the merged ones.

## B1: not yet answered
- The `1d7557a2` results cannot stand for `24926b11`, because the repair changed `validate_destination`, which every publication passes through.
- The regression count went from 1,088 to 1,029 with no explanation in what I was given.

## Conditions on the pending results
1. They are run at `24926b11` and recorded separately from the `1d7557a2` results.
2. The focused count is 46 by my count (41 publication, 5 measurement), all passing, with none skipped or expected to fail.
3. These tests pass:
   - the measurement replay;
   - the reviewed-type replay;
   - `test_every_route_needs_a_destination_approval`;
   - `test_mandatory_and_unique_paper_authorship_stays_source_scoped`, which is the positive control for B3.
4. The only failure is the accepted historical link, with the same test ID and the same failure.
5. The 1,029 selection is defined, and it covers the shared modules named in B1.
6. Layer and lint results are at `24926b11`. `publication_rules` now imports `gnd.universe`, and the reference file gains a double blank line.
7. `verification.json`, the status note and `independent_phase_diff` are then refreshed, followed by the panel and ruling.

The two accepted source-text limits and the four historical fixture verdicts are not reopened.
