# NJ1 review

## Product blockers

**1. The release gate can pass a policy that failed or stalled on another packet** (`evidence/r9/release_gate.py`, `freeze`/`draw`/`reserve`/`seal`)

The sticky `failed` row is written only when `seal` runs, and `seal` is only called when the operator chooses to call it.

- **Repro:** Call `freeze(I)` twice, then `draw` and `reserve` both packets, P1 and P2. Observe NJ3 on both. Seal only P2, which passes. Then run and seal NJ4 on P2. P1 stays unsealed forever.
- **Expected:** `reserve` or `draw` refuses while an earlier reservation for the same `policy` is still unsealed. Every attempt counts toward the decision.
- **Actual:** P2 passes, and P1 is never graded.

The same retry path exists in two more places:
- An `incomplete` seal is not sticky, so the operator can simply draw again.
- In `_compare`, a field that is in `wanted` but missing from the actual output grades as `incomplete`, not `fail`. An adapter that drops a wrong `coefficients` field turns a sticky failure into a retryable result. A missing semantic field should grade as `fail`, or `incomplete` should consume the policy's attempt.

**2. A declared rule that binds only some roles is proposed again as new** (`numeric_join.py`, `rule_key` and `candidates_for`)

`candidates_for` computes the key after adding `$unusedN` bindings for every role. `rule_key` puts every variable's coordinates into the key, including singleton variables that the comparison never references. A user rule that binds fewer roles therefore never matches. Partial binds are legal input: `rule_key`'s own test uses them.

- **Repro:** Declare a rule with `invoice{order_id:$k,total:$y}`, `shipment{order_id:$k,subtotal:$s}` and `$y >= $s`, on the conditional-fee data.
- **Expected:** The candidate is suppressed as `declared`.
- **Actual:** It is emitted as a new `nj_…` proposal, because `express`, `international` and the other roles make the key different.
- **Fix:** Drop singleton variables that are not referenced in the comparison before building the key.

**3. The certificate reference disagrees with the implementation, which would cause sticky false fails** (`evidence/r9/numeric_certificate.py`)

Any of these divergences permanently fails a correct policy:

- **Guard conflicts.** `reference` has no guards. Take shipment rows with the same `order_id` and `subtotal` but different `express`:
  - The implementation refuses with `conflicting-projection`, and `test_conflicting_guard_projection…` asserts this.
  - The reference reports `fit`/`no-fit`.
  - The `feature-conflict` case makes this reachable.
- **Replay `binding_count`.** The reference uses `len(bindings)`, which counts distinct keys. The checker counts the product of distinct full rows per key.
  - Repro: the ancillary `parcel` input from `test_support_counts…`.
  - Expected: 5, which is what the checker reports. The reference gives 4.
  - An adapter cannot recover this from keys.
- **Reference cap.** `rows[:256]` is hard-coded, while the implementation uses `EXAMPLES_MAX`. Unless `EXAMPLES_MAX == 256`, every case with 1000 or 10000 rows mismatches on `references`.
- **Fact ordering.** `ft0`/`ft1` are hard-coded. If the right fact is declared first, or another fact precedes either one, the references are wrong.
- **Constant predictors.** The implementation drops constant predictors before searching, so it reports `no-fit` for `y = x0 + flat` when `flat` is constant. If the generator's "certified optimum" is computed over raw columns, it reports `fit (1,1)`. Pin down which semantics is intended, and either derive the optimum the same way or emit a distinct status such as `no-fit-varying`.

## Hardening

- **Categorical refusal is too broad** (`numeric_join.templates`). `categorical-disclosure` raises inside `generate`, which drops every numeric rule, including the ones that don't involve guards. Refuse only the templates.
- **Literal disclosure.** Categorical literals are capped at 32, not at `--max-values`. The test also shows `private-route` appearing under `internal` without `--show-values`. Confirm that values are meant to be shown by default rather than opt-in.
- **`show_digests` is discarded** (`commands/discover.py`). It is resolved when only numeric-join runs but never forwarded, so `value,numeric-join` ignores the digest disclosure decision.
- **Side channel through `checker_bindings`.** It is computed from full rows, redacted roles included, so it reveals per-key multiplicity of a redacted role (5 vs 4 in the parcel case).
- **Over-strict conflict check.** A conflict on a key that has no match on the other side still refuses the whole family.
- **Greedy `--numeric-right` (`nargs="+"`).** Placed before the positionals, it swallows `model` and `population` as predictor roles.
- **Self-join keys collapse in `rule_key`.** For a declared rule with two atoms of the same fact, `$a <= $b` on the same role cancels to an empty key. This is harmless today but is a false equivalence.
- **`reserve` signature is self-attested.** `signed_digest` is caller-supplied, and equality with `digest(packet)` is the only check. `runs.signature` therefore always equals `key`.
- **`initialize` is not atomic.** `executescript` commits the `BEGIN IMMEDIATE` first. An `IntegrityError` (for example, seeds `1` and `"1"` both stringify to `"1"`) leaves a file with tables but no identity row. That file cannot be re-initialized because of `xb`, and `draw` then crashes on `fetchone()[0]`.
- **Unhandled replay conflict.** `reference` raises when a replay population (not training) has a conflicting projection.
- **Hard-coded grade counts.** `_grade` reports `numeric: 216` and `features: 10` as constants, while `roster()` yields 212 numeric, 4 refusal and 10 feature cases. Derive them from `roster()`.
- **Test dependency.** The CLI tests read a fixture from `.gnd-planning/…`, so they break if that directory isn't shipped.

## Checked and correct

- `_enumerate` orders by (terms, magnitudes, lexicographic), which matches the oracle.
- In `_reduced`, the free-support break is sound, `divmod` is correct for negative values, and the RREF span cache is correct.
- Constant-column restoration indexes the original predictor positions.
- Direct and sparse rules dedupe correctly.
- `int`/`bool` rejection is correct.
- Exposed-seed and exposed-input reuse raises `IntegrityError`.
- Discovery-before-replay ordering and the NJ3→NJ4 order are enforced.
