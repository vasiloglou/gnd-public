# EG4 r1 review: `e9a8488d` to `25bb39e1` (working tree)

Hash check first, as the brief asks: all 18 files match the SHA-256 values in the brief. Everything below was read from those bytes. I edited nothing in the repository. The probes ran as stdin scripts with bytecode writes and the pytest cache turned off.

## 1. Findings

**F1 (correctness): witnesses can name existing facts that the proposal deletes, renames or changes.**
- **Where:** `src/gnd/evolve/substitutions.py:71-75`, which indexes every fact in the base model as a target.
- **What's wrong:** entities get a survival filter (the comment at line 68 says retired base entity IDs cannot fill an extant role), but facts get none.
  - `existing` keeps the base fact ID even when that fact is gone from the candidate.
  - `substitutions`, in the same witness, uses candidate entity IDs. One witness therefore mixes two ID spaces.
- **Repro:** base has `customer_prepares_order` (players customer, order). The proposal adds GoldCustomer, LargeOrder and `gc_collects_lo`. I ran `kind_evidence` directly with legal models:

  | Extra operation on `customer_prepares_order` | Witness `existing` | Present in candidate? | Players in candidate |
  |---|---|---|---|
  | none (baseline) | `customer_prepares_order` | yes | customer, order |
  | renamed to `customer_cooks_order` | `customer_prepares_order` | **no** | – |
  | deleted | `customer_prepares_order` | **no** | – |
  | changed to (customer, note) | `customer_prepares_order` | yes | **customer, note** |

  In all four cases `complete` is True and the mapping is `{gold_customer: customer, large_order: order}`.
- **What someone would see:** the preview tells a host or reviewer that the new fact matches a reading the same proposal removes or changes. Under a rename, the reported ID can't be found in the candidate model. The skill text (`unattended-growth.md`) asks a host to keep separate relations based on these witnesses, so it would be comparing against a relation that no longer exists.
- **Related, by reading only (not run):** if a proposal deletes a base fact and adds a new one under the same ID, the new fact would be reported as matching its own deleted predecessor.
- **Ambiguity:** the spec says "Index the base fact signatures", but it also says "every matching existing fact" and "surviving pre-existing IDs". The phase needs to either filter or map surviving facts the way `object_origins` does for entities, or document and label witnesses on retired facts.

**F2 (spec gap, documentation): the exact work accounting isn't documented anywhere.**
- The spec says "Document the exact accounting in the implementation record." There's no such record under `notes/` or `evidence/EG4/`. The contract docs only say substitutions are counted in general terms.
- Proposal operations are charged twice: once at `kinds.py:229` and again, one unit each, at `substitutions.py:14`. In the baseline probe, 3 operations cost 6 units out of `substitutions=40`. I rebuilt that 40 by hand: 6 for operations, 2 for alternatives, 13 for base signatures, 3 for the added signature, 9 for target comparisons, 4 for attempted assignments and 3 for the one emitted witness.
- Charging twice is defensible, since the operations really are scanned twice. Without the record, though, a reader can't check budget claims against it.

**F3 (style, no breaking input found):** `_signature` (`substitutions.py:27-30`) reads `role["role_name"]` and `role["object_type"]` itself. The repository already has a reader for this: `fact_type_signatures` / `ModelIndex.role_object_types`. The metaschema makes both keys required, so I couldn't build a legal model that breaks it.

## 2. What I checked and found true

- **Completeness:** I compared `fact_witnesses` against a brute-force product oracle on 3,000 random cases (arity 1 to 4, mixed fixed and new players, unequal arities, empty or missing alternatives). There were 0 mismatches.
- **Mapping cases:**
  - Several new kinds mapping to one existing kind (gold and big customer to customer) gives the right witness.
  - A repeated new kind uses a single substitution.
  - A renamed existing entity used as a fixed player maps correctly to its current ID.
  - A ternary base fact doesn't match a binary added fact, so arity is respected.
- **The backtracking in `_assignments`:** the counts it subtracts are always restored, both on the way back up and after each yield. The witness dict is copied when it's emitted, and no duplicate mappings come out.
- **Budget exhaustion:** each witness is charged before it's added, so the found witnesses survive when the budget runs out. The authors' test sweeps every limit from 0 to the full total and checks the prefix property and that repeated runs are equal. If the earlier kind-report work runs out of budget, the result also stays `complete=false`.
- **Historical replay:** apply passes `kind_version` from the reviewed preview (`cli_service.py:920-922`), and the v1 path in `kind_evidence` is unchanged. The union `KindReportV2 | KindReport` separates the two versions by their literal `version` field, and both models are closed.
- **Matchers (the standing check):** the change adds no regular expressions and no string splits over structured text.
  - The rename branch of `_surviving_additions` (`op.after["id"]`) mirrors the existing `object_origins`.
  - I ran `_signature` and the `fixed <= remaining` multiset test on all the random inputs above, with no wrong result.
- **Existing tests:** `tests/test_evolve_substitutions.py` and `tests/test_evolve_kind_report.py` give 28 passed.

## 3. What I could not check

- I didn't run the full default suite, the guard suites or `test_rf5_commands`, because the brief limits this review to read-only work.
- I didn't check that the shape report's output is byte-identical with the kind report switched on and off. The tests only enable both together.
- I couldn't check the "spec gate binding" to EG3's field names; I found no gate record.

VERDICT: CHANGES_REQUESTED
