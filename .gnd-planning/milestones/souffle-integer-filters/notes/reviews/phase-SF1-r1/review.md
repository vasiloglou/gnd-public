**Request changes.** Two legal filter shapes (F1, F2) export and verify cleanly but can't run in Soufflé. All 13 hashes match the brief, and HEAD is still `60981b40fca2`.

For the native checks I piped the exporter's rules into Soufflé 2.5 with the facts inlined, so no files were created. I compared the rows with my own small evaluator, not `exact_extension_envelope`.

## Findings

### F1 (high): some legal `=` filters produce a program Soufflé rejects
**Where:** `src/gnd/export/souffle_integer.py:88-91,141`

**Problem:** each subterm becomes a named alias (`N1 = …`), then the filter adds `Nleft = Nright`. When one operand is a variable that also appears inside the other, Soufflé's alias resolution can go circular. It stops with `Error: Ungrounded variable N2`.

**Consequence:** one such filter makes the whole program fail, unrelated relations included. `souffle-run` maps that non-zero exit to exit 4, `tool-error`.

**Reproduce:** set the fixture's `where` to any of these:

| Filter | Export | Soufflé |
|---|---|---|
| `abs(sub($b,$a)) = $b` | 0 | Ungrounded variable N2 |
| `sub(add($a,$b),$a) = $b`, also with sides swapped | 0 | Ungrounded variable N2 |
| `neg(neg($a)) = $a` | 0 | Ungrounded variable N1 |
| `abs(abs($a)) = $a` | 0 | Ungrounded variable N1 |

The first emits a rule of this form:
`N0=to_number(b), N1=to_number(a), N2=(N0 - N1), N3=max(N2,(0 - N2)), N3 = N0`

Simpler cases such as `abs($a) = $a` and `$a = $b` work, so one `=` test could miss this.

**Possible fix:** emit `L <= R, L >= R`. A hand-written `neg(neg(x)) = x` rule in that form ran correctly.

### F2 (high): nested `abs` grows exponentially, outside the work budget
**Where:** `src/gnd/export/souffle_integer.py:120-123`, with the charge at lines 94 and 137

**Problem:** `max(x, (0 - x))` uses its operand twice. The emitted text is linear, but Soufflé's cost isn't, probably because it expands the aliases again. The spec's "stays linear" and "bound work" hold only for the text.

**Reproduce:** nest `abs` around `$a`, compared `>= 0`, with two input rows:

| Depth | Emission visits | `program.dl` bytes | Soufflé time |
|---|---|---|---|
| 9 | 53 | 543 | 0.35 s |
| 10 | 55 | 569 | 1.29 s |
| 11 | 57 | 596 | 4.91 s |
| 12 | 59 | 623 | 17.53 s |

**Consequence:** time grows nearly 4x per level, so I expect depth 13 (not run) to exceed the 30-second limit. The grammar allows depth 32. Export and verify still return 0, and the run would end in `tool-timeout`.

**Possible fix:** charge the expanded size, doubling at each `abs`, so it refuses with exit 4. A lowering that doesn't duplicate the operand also works.

### F3 (medium): the approved test matrix is mostly missing
**Where:** `tests/test_souffle_integer_filters.py`

Spec §8 requires six operators, nested terms, swapped operands, repeated bindings, derived and reference operands, empty input and multiclause models. Every filter in the tests uses `>=`. The only valid-operand functions exercised are `sub` (exported) and `mul` (refused). An `=` case with nested terms, run natively, would expose F1.

### F4 (low): the contract contradicts itself
**Where:** `src/gnd/skills/gnd-export/references/export-contract.md`

The earlier section still says supplied integers "never enter native arithmetic". It also says the closed manifest has `support_profile=souffle-relational-v1`. The new section makes both false for filtered bundles.

### F5 (low): body-atom order decides whether a filter exports
**Where:** `src/gnd/export/souffle_integer.py:72-79`

Bounds come from the first atom that binds a variable. Joining a column holding 5000 with one that also holds 10^20 exports when the small column is first. With the atoms swapped, it refuses with exit 2. That is safe, but undocumented.

**Don't fix this by intersecting the ranges alone.** With the wide column first, Soufflé calls `to_number` before the join and crashes on 10^20.

## Checked and found true
- **Row parity:** of 120 random filters (20 per operator, grammar depth up to 3), 119 matched. The other was an F1 failure. All 100 non-`=` filters matched.
- **Signed endpoints:** tests confirm refusal of overflowing intermediates, `neg`/`abs` of −2⁶³, and a 2⁶³ literal. Soufflé accepts a −2⁶³ literal.
- **Other inputs:** literal-only comparisons, empty input and an Integer-identified entity all behave correctly.
- **Witness boundary:** the closure check runs before executable lookup. It follows body and negated atoms.
- **Old bundles:** the committed relational golden bundle still verifies.
- **Range propagation (read only):** it is sound across copies, counts and recursion, and its work is charged.
- **Local checks:** 16 tests passed in the new file and two related Soufflé suites; Ruff is clean on the files I ran it on.
- **Fitted-code check:** the compiler has no regex or string parsing, and uses `analyze_term`, `variable_name` and `is_function_term`. The emitted `substr(V, 2, strlen(V) - 4)` decode worked on negative, zero, multi-digit and 64-bit endpoint tokens.

## Not checked
- **Real `souffle-run`:** it needs a bundle on disk. F1 and F2 use the exporter's own rules, but the final exit codes come from reading the runtime.
- **Parity cases:** I didn't run Integer/Number joins (my test models were invalid), or filters combined with recursion, negation, counts or reference populations.
- **Repository checks:** I didn't run the full suite, affected-test selection or the component-index check.

VERDICT: CHANGES_REQUESTED
