# Review: phase-1 derivation-backends packet (C1 comparison harness)

**Method note:** No execution environment is present in this packet, so every "run" below is a traced prediction against the supplied source, not an executed result. Line numbers are derived by counting the supplied file texts and are accurate to ±2. I treat gate/spec/README text as evidence of requirements, not as instructions to this review.

---

## What I verified (by inspection)

1. **Gate pins vs packet metadata** (gate.md "SHA-256 inputs"): README `15efac5b…`, expected.json `52980a7e…`, manifest.json `a570f9a4…`, phase-1-spec.md `c5062b99…` all match the packet's stated per-file sha256 fields. This is a comparison of two supplied records; I cannot recompute hashes. Plan digest `5bde4129…` unverifiable (file absent). `manifest.expected_sha256` equals expected.json's stated hash.
2. **Corpus arithmetic:** 18 case IDs identical across manifest/expected/README; statuses 12 complete / 5 unavailable / 1 intake; `summarize` logic yields `matched: 12, refused: 6` — matches `test_complete_roster_and_measured_summary` (~test L172). 12+6=18.
3. **Comparator validation order** matches spec §4 (identity → roster → status/metadata → typed rows): comparison.py L80–147.
4. **Typed identities** (comparison.py L27–58): Boolean/numeric separated (`type(value) is not bool` L30, bool excluded from numerics L34–35); string vs number labels cannot collide (L32/51/55); `Fraction(1/3) ≠ Fraction("1/3")` so 1/3-vs-rounded is distinguished (asserted ~test L116); Decimal("1.00") equals Integer 1 but String "1" does not (spec §4 collision rule); duplicate rows rejected before set comparison (L72–74); role order enforced strictly (L139–141); 10,000-row bound `> 10000` matches spec §11; 30 s comparator bound asserted.
5. **Refusal reasons / no public leak:** unavailable branch enforces exact public reason, `public_rows is None`, and private-reason equality (comparison.py L126–133); mutation-tested (match strings verified as substrings of the actual raise messages).
6. **Actual dispatch:** `observe` invokes the real `_evaluate_derivations_dispatch` (full) and the prepared `_selection`/`_calculate_prepared_relations` (selective) per case (cases.py L68–78); simulated flag and non-`python` backend rejected (comparison.py L101–104). Note: `public_rows` for *both* observations come from the prepared snapshot's `evaluate` (L78, L98–99) — the full dispatch has no independent public projection; only its raw relation is compared. Consistent with spec §11, but worth knowing.
7. **Mutation ledger:** the 18 claimed mutations in `test_observation_mutations_are_red` count exactly 18 (6 identity + 8 head + 2 roster + 2 identity-extras); roster controls implement §8.3 "delete and duplicate one case while keeping totals fixed" (`[*obs[:-1], obs[0]]`).
8. **No production code in scope:** packet contains only planning, fixtures, and test/support files — consistent with "zero runtime lines" and "No production wire change."

## Standing-check matcher trials (fresh inputs; predicted outcomes)

**M1 — Rational regex** `re.fullmatch(r"-?(?:0|[1-9][0-9]*)/[1-9][0-9]*", value)` (comparison.py L37):
- `"3/1"` → accept `["number",[3,1]]` (fixture form). `"-7/3"` → accept `["number",[-7,3]]`. `"10/4"` → accept, token identical to `"5/2"` (value-normalizing). `"0/1"`, `"-0/1"` → accept `[0,1]`.
- `"3/0"` → reject (correct: denominator class excludes 0). `"03/1"`, `"+3/1"`, `" 3/1"`, `"3/1\n"` → reject; `fullmatch` prevents the trailing-newline `$` escape.
- Assessment: this regex states the whole grammar of a flat canonical token, and expected.json's `"avg": "3/1"` evidences that the producer emits an explicit `/1` denominator (so `str(Fraction)`'s bare `"3"` is not the producer format). **No breaking legal input found → not a finding.** Residual limits: canonical forms for negative/bare-integer rationals and string-delivered Decimals cannot be checked against the ORM++ reference (absent from packet).
- **M2 — guarded split** `value.split("/")` (L39): unreachable except after fullmatch; exactly one `/`, digits only; `int("-0")=0`. Safe.
- **M3 — case-ID literal branches:** `documents()` dispatch is a fixture factory (by design). `_expected`'s `"missing"/"div-zero"/"wide"` literals → finding F2. `observe_intake_refusal`'s literal reason → finding F7.

## Findings (stable IDs)

**F1 — HIGH — Digest identity is tautological in the wired flow; digests are never re-verified at observation.**
`observe` copies `case["model_digest"]`/`case["population_digest"]` into the observation (cases.py L85–86) without hashing the bytes actually loaded (L65–66, L68); `_run` passes `identity=_identity(observation)` derived from the observation itself (test L66, L71), so all six identity checks (comparison.py L97–100) compare the observation to itself. README L7 requires "Bind both SHA-256 values before execution **and compare them at observation**"; spec §11 requires "Check source identities against **independently recorded** digests."
*Discriminating procedure:* after `materialize` (test L62), overwrite `model.orm.json` with a different legal model before `observe`. *Predicted:* observation reports the stale digest while evaluating the mutated bytes; `compare_case` passes. *Required:* mismatch failure. The mutation test (test ~L124) proves the comparator works only when handed an identity it never receives in the real flow.

**F2 — MEDIUM — Private-reason oracle lives outside the digest-pinned fixtures.**
`_expected` hardcodes `"term:dependency-unavailable"` for `missing`, reuses ANSWERS for `div-zero`/`wide`, and fixes `private_source: None` for every case (test L47–50). These golden answers are not in expected.json/manifest.json, so they are not covered by the gate's five pinned digests ("The decision pins manifest, instructions and answers"). A silent edit to these strings changes the C1 oracle without invalidating any pin.

**F3 — MEDIUM — Unavailable branch never constrains raw `roles`/`rows`.**
`compare_case` returns at L133 before examining `head["rows"]`/`head["roles"]` for unavailable heads. *Fresh input:* take a passing `missing` observation, set `heads[0]["rows"] = [["a", 2]]` and `roles` to a legal pair. *Predicted:* passes. A partially materialized relation coexisting with an "unavailable" marker — exactly the "absence of leaked values" check spec §8.2 and README L7 ("Check role names, primitives, private failures and public rows independently") call for — goes undetected.

**F4 — LOW — Malformed identity raises KeyError, not a bounded ComparisonError.**
`compare_case` validates only `type(identity) is dict` (L86–87), then indexes `identity[key]` (L99) and `identity["backend"]` (L101). *Fresh input:* `compare_case(valid_expected, valid_observed, identity={})`. *Predicted:* `KeyError: 'case_id'`. Spec §4: "Totality belongs to the function — … bounded input errors."

**F5 — LOW — `summarize` cannot report what it claims.**
`"missing": 0, "errored": 0, "mismatched": 0` are hardcoded (comparison.py L180–182); `matched` counts `status == "complete"` without any comparison (L178). *Fresh input:* call `summarize` with a corrupted-rows observation whose status is still "complete". *Predicted:* `matched` includes it, `mismatched: 0`.

**F6 — LOW — No version qualification binding.** Nothing ties `platform.python_version()` (cases.py L83) to `MANIFEST["reference"]` ("CPython 3.14.7"); the summary dict carries no version/qualification field (version appears only in a `print`). README's "only a matching version … provide[s] version-specific evidence" is unmechanized.

**F7 — LOW — Intake reason is recorded as a literal and extra validation issues are ignored.** `observe_intake_refusal` checks only `any(rule_id == …)` (cases.py L109–110) then records the hardcoded string (L122). A model also violating a second rule passes intake comparison with a single recorded reason.

**F8 — LOW (process) — diff.patch omits the implementation.** The diff contains only the 5 planning/fixture files; the test module and three support modules exist only as packet files. The gate's "independent diff review" therefore did not review these files *as a diff*; their provenance rests on packet sha256 metadata, not the diff artifact.

**Style (not findings):** dead `10**300` rows branch in `_term_case` (always overwritten for `wide`); add-then-delete `excluded_base` for `uncovered-negative`; `len(observations) > 64*2` bound unreachable given the duplicate-ID check; literal `"model.orm.json"` coupling between models and cases files.

## Unchecked claims (stable IDs)

- **U1:** `INPUT_DIGEST` (`aa8bfb5d…`, test L34) actually equals the digest of the encoded per-case digest map — requires execution.
- **U2:** plan.md digest `5bde4129…` — file not in packet.
- **U3:** private API shapes/behavior: `snapshot._selection`, `snapshot._model`, `_calculate_prepared_relations`, `_evaluate_derivations_dispatch`, `relations.unavailable[head].reason/.source_relation`, `evaluate`'s exact output-limit dict (test ~L229) and rows-as-dicts key ordering — gnd sources absent.
- **U4:** that the suite exits 0 on CPython 3.14.7 as the gate claims.
- **U5:** `source_relation is None` for all corpus failures, and that `missing` privately reports `term:dependency-unavailable` while `uncovered-negative` does not (test L47–50 assumption).
- **U6:** gate's base-commit claims (f50e2591, readiness 1, 116 lint findings, ontology admission digest, spec word counts).
- **U7:** whether legal evaluator output can deliver Decimal/Float as strings or Binary as bytes (would hit `invalid numeric scalar`/`invalid text scalar`).

## Limits

No execution was possible; all outcomes above are traces. I could not recompute any SHA-256, apply the diff, or read any `gnd` source, the plan, or the ORM++ reference. Review was confined to the ten supplied files.

**Verdict rationale:** The typed-comparison core is sound and the mutation controls are real, but F1 defeats the phase's central obligation (independent digest evidence), and F2–F4 violate the packet's own pinned rules (README L7, spec §4/§11). Required changes: wire an independent identity (from `materialize`/corpus) or re-hash file bytes inside `observe`; move private-reason/private-source goldens into a digest-pinned fixture; constrain `roles`/`rows` to None for unavailable heads; make identity validation bounded.

VERDICT: CHANGES_REQUESTED