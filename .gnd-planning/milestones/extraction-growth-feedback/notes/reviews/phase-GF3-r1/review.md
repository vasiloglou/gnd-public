# GF3 review: single-model substitution candidates and seed-reuse report

Both claims hold. I tried to break each one and couldn't. I found two small defects and some missing tests, none of which affects the CLI acceptance cases.

**Hashes:** all 25 files in the brief match their listed SHA-256. `git diff 8b06be44 275ed6b8` also hashes to the brief's `diff.patch` digest (`d907f91f…`). One thing to know: the spec's "Delegated ruling" approved an earlier text with digest `e8db0f7d…`. The file the brief pins (`652d0baf…`) is that text plus the ruling paragraph.

## 1. Findings

**F1 (bug, low): `src/gnd/evolve/kinds.py:197` crashes when no proposal is passed.**
- **What's wrong:** the grown-kind citation reads `proposal.candidate_model.sha256`. The spec's own signature lets `proposal` default to `None`.
- **Consequence:** calling `kind_evidence(grown, grown, limit=10**6, seed=(locator, seed_model))` on the fixture raises `AttributeError: 'NoneType' object has no attribute 'candidate_model'`. It should return a complete seed report with the Work → ResearchPaper finding.
- **Scope:** the CLI always passes a proposal, so only Python API callers hit this. The existing budget test (`test_seed_budget_is_incomplete`) misses it because it runs out of budget before reaching this line.
- **Fix:** refuse a seed without a proposal, or take the candidate digest from somewhere else.

**F2 (spec deviation, low): `src/gnd/evolve/candidates.py:424-425` blocks merges whenever any member comes from an include.**
- **What's wrong:** if any member of a `reading-substitution` group is declared in an include, the group gets `allowed_actions=["leave"]`. The spec says include members should "retain existing ownership restrictions." The existing rule (the nominated path at `candidates.py:227-230`, and the `gnd-consolidate` skill) allows a merge when at most one member is pinned and the pinned type survives.
- **Consequence:** `_check_assessed_mutation` (`consolidation.py:138`) refuses a merge decision for a pair where one member is in the root model and the other in an include. The existing rules would allow that merge. The new behaviour is stricter, not looser, but it doesn't match the stated rule.
- **What I ran:** I only ran the case where both members come from the include. Both resulting groups were leave-only, which is correct there. The mixed root/include case is from reading the code.

**F3 (test coverage): several approved test cases (T1–T7) have no test.** `tests/test_kind_growth_feedback.py` does not cover:
- **T1:** ties between groups with equal support, decided by member IDs.
- **T3:** a large bucket full of duplicates; the include-member and stale-evidence-digest checks on decisions.
- **T4:** a seed ID that is repurposed (only the "added seed ID" case is tested); substitution running without any seed.
- **T5:** checking each citation against its declaration (only the snapshot digests are asserted).
- **T7:** text output; the cross-model control.

The code behaves correctly where I probed it, but these behaviours aren't locked in by tests.

**F4 (style): the text output shows only part of the shared purpose (`cli_service.py:384-385`).** It prints the two kinds, both counts and the row meaning, but not the shared reference value type, which is part of the evidence. I ran it and saw `work (1 facts) and researchpaper (4 facts): 'one published research paper.'`.

## 2. What I checked and found true

- **Tests:**
  - The 5 named suites: 471 passed.
  - `scripts/test_affected.py --base 8b06be44`: 916 passed.
  - The working tree was unchanged afterwards.
- **C1 (substitution groups):**
  - Readings are visited in code-point fact-ID order (`sorted_vocabulary`), so `setdefault` keeps the smallest fact ID per player.
  - Placeholder positions follow the declared role order, which validation enforces (`_validation.py:525-546`).
  - Templates use tagged literal, player and hole tokens. Only entity players can be the substituted slot. Inverse readings are ignored. Cross-model discovery (`_compared`) skips this signal.
  - Support counts distinct template keys. Pairs are ordered by ID.
  - These groups sort after legacy groups at score 90, then by descending support and members.
  - The evidence digest covers both the member evidence and the witnesses.
  - Every item and pair is charged before its work, and a stopped scan exits 19.
- **C2 (seed reuse):**
  - Fact IDs are distinct and sorted, and a fact counts once per kind even when the kind plays two roles (`cites`).
  - Thresholds are seed uses ≤1 and grown uses ≥2. Grown means "not in the seed", so kinds grown in earlier rounds count.
  - A match needs a non-blank row description (NFC, casefolded, whitespace collapsed) plus a direct `popular` reference with the same value type. No reading overlap is needed.
  - Lineage: every seed entity must survive in both the before and candidate models with the same reference and row meaning, and a `model_id` on the seed must match.
  - Findings sort by descending use difference. Running out of budget gives `incomplete` / `kind-limit` with no findings; with no seed the block stays `unavailable`.
  - Replay: v1 and v2 reports still replay. Apply re-reads the seed and its includes before writing, and refuses with exit 3 if the seed or an include was altered.
- **Probes I ran, all correct:**
  - A semantically invalid seed is refused with exit 3.
  - An uppercase digest is refused with exit 3.
  - A lone seed flag is a usage error, exit 64.
  - A row meaning differing only in whitespace (including a no-break space), line break and case still matched.
- **Standing check (code fitted to its examples).** Each matcher I looked at, and what I fed it:

| Matcher | Input I ran | Result |
|---|---|---|
| `_PLACEHOLDER.finditer` (reuses the validator's grammar) | `{framework}` vs `{Framework}` label case | Matched (correct: placeholders resolve to object IDs) |
| | ternary reading with two players changed | No pair (correct) |
| | unary reading | Paired (correct) |
| | literals `(hole)` and `('hole',)` that look like tokens | No collision |
| | wrong placeholder count | Refused by validation, exit 3 |
| Qualifier `partition(":")[2].strip()` | `{Framework: x}` vs `{Method:x}` | Treated as the same qualifier, consistent with how the validator strips labels |
| Whitespace collapse `" ".join(...split())` | no-break space, line break, mixed case | Matched |
| `composed_address.startswith("$.object_types[")` | include-origin fixture | Gives `includes[vocab]`; an existing helper in `evolve/_includes.py:374` uses the same idiom |

  None of these produced a wrong result.

## 3. What I couldn't check

- **Mixed root/include merge (F2):** I didn't run a full decision for one root member and one include member; that part is from reading the code.
- **Corpus:** I didn't run the full default suite, lint, or the live 200-round corpus, which the spec puts outside this phase.
- **Docs and recorded evidence:** I didn't independently check the component-index docs or the CLI-successor evidence JSON beyond the affected tests passing.
- **Empty qualifier:** I didn't run `{Method:}` (an empty qualifier). I suspect it is treated the same as `{Method}`; that is untested.

VERDICT: APPROVE
