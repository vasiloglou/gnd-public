# GLM Phase 2 diff review — needs round trip (base f2efa44c)

Read-only review by inspection of the supplied diff only. No execution claimed.

## Verdict

Substantially faithful to the phase obligations: signatures, report shape and exits are preserved; the explicit-string opt-in is confined to the needs reader; unfold semantics (private locals, repeated heads, computed/function heads, where/negate/multi-clause) match the normative page; budgets are real, measured at the edges, and preserve earlier failures. **One blocking finding** (a silent skip of the every-clause probe), plus hardening and completeness items below.

## Findings

1. **Blocking — differing literals in the same head role of two clauses silently skip the every-clause probe.**
   `src/gnd/needs.py`, `_every_clause`, head-unification loop: `if left[0] == right[0] == "literal": return`. The function is a generator, so a bare `return` before the `yield from` yields nothing; the consumer loop in `check_need` then runs zero iterations — no finding, no unchecked reason.
   *Legal, previously untested input* (literals in heads are legal — s16 writes one): lending model, one need, two clauses — clause 1 body `loan_by_member(loan=$l, member=$m), loan_due_on(loan=$l, due="2027-01-01")` with head `{loan: $l, due: "2027-01-01"}`; clause 2 identical with `"2027-02-01"`. One instance satisfies both bodies and returns 2 rows.
   *Expected* (old behavior; the old comment said "two different literals stay two: the clauses then differ there" and the merge continued): `neighbour-matched` — "an instance of every clause returns 2 rows where 1 are wanted", exit 1.
   *Actual*: outcome `pass`, exit 0 — a false pass with no disclosure. The page's exclusion clause covers only alethic-uniqueness contradictions, not literal disagreement. Repair, or document and test the skip.

2. **Hardening — the unfolding size guard sums alternative clause bodies, refusing files that should be unchecked.**
   `src/gnd/needs.py`, `_unfolded` (`sum(len(c["body"]) for c in clauses) > MAX_UNFOLDED_ATOMS`, evaluated before the `len(clauses) != 1` return) and the preparation loop in `check` (`_unfolded(shape, clause["body"])` with `values=None`, which union-expands all clauses).
   *Input*: a derived rule with two alternative clauses of 128 stored atoms each (each alone far under 256; union 256 + the calling atom = 257) read by a need.
   *Expected* per T2 ("extra clause … preserve all conditions or return unchecked") and the page ("multiple alternatives" → unchecked): `clause 1: cannot unfold R with clauses`, exit 4 for that need.
   *Actual*: NeedsError during static validation → whole file refused, exit 3, all needs refused. The standing rule "overflow in unfolding refuses the file" gives partial cover, but the sum-of-alternatives measure is nowhere stated; either use the per-clause maximum or document the conservative sum.

3. **Hardening — explicit standard tags other than `!!str` are refused; the page claims only "unknown tags".**
   `src/gnd/datafile.py`, `plain` with `explicit_strings=True`: any truthy `.tag` outside the `!!str` TaggedScalar branch raises "unsupported YAML tag".
   *Input*: `rows_per_instance: !!int 1` (or `!!bool true`, `!!float 1.5`) in a gnd-needs-v1 file.
   *Expected*: accepted like the untagged equivalent (§5 equivalent-rewrite survival; needs-format.md says "Unknown tags … are refused" and `!!int` is not unknown).
   *Actual*: DataFileError → NeedsError → exit 3. Accept the standard scalar tags or reword the page to "any tag other than an explicit `!!str`".

4. **Hardening — private reach-ins and repeated bounded reads.**
   `src/gnd/needs.py`, `check`: `context._populations` (private member of the loader context) and `from gnd.model._unattended import _declared_spans` (private helper of another component; disclosed in graph.md but a fragile coupling). Reference populations are now re-read on every `bind` (per need and per clause) through `load_model_bytes_composed`; each read is bounded, but the count scales with needs × clauses where the old code read each population once. Confirm this is within the intended bounded-work envelope.

5. **Completeness — attended models no longer attach provenance spans to the temporary binding.**
   `_Shape.spans` is populated only when `source.mode == "unattended"`; the old `fact["provenance"]["spans"]` path for attended models is removed, so `_result_fact_type` never cites passages for them. If any attended validation ever requires spans, the binding is refused. No test covers an attended model whose fact types carry provenance; verify or restore.

## Checks performed and confirmed

- Interfaces: `check`/`review`/`run` signatures, `gnd-needs-v1`/`gnd-needs-report-v1` fields, counts, ordering and the 0/1/3/4/66/74 mapping unchanged; `population_rows` statuses preserved (skip+protected now reports `protected` — deliberate, tested).
- Explicit strings confined to the needs reader (`explicit_strings=False` default; model loader and other consumers untouched); collision refusal works on keys and nested values; unhashable complex keys degrade to DataFileError through `parse_failures`.
- Unfolding: per-call counter with caller-name reservation (`$u1` capture test); repeated-head equality through nested unfolding; conflicting assignments → unchecked; computed/function heads → unchecked even with another binder; `where`/`negate`/multi-clause → unchecked except the fully-projected single-atom negate gate, whose witness is verified by the real evaluator in both pass and second-instance paths.
- Tied fits: `_overlays` streams all maximum one-to-one pairings, bounded per need; competing joins and competing clauses are tested in both atom orders; equal literals and distinct givens do not join positions; incompatible equal-priority assignments yield no evidence; `_Limit` preserves earlier proven failures.
- Bounds: exact 256-atom unfolding (pass at 256, static refusal at 257 with the instance observer proving no evaluation); exact 256 scenarios per need; exact 1024 evaluations per file; 100000-step reference and overlay boundaries measured (99 999+1 rows fits, one more exhausts; 7! fits enumerated, 8 raises); exhaustion leaves explicit unchecked reasons.
- Disclosure: base-model redaction policy gates protected needs before construction, fitting or evaluation in both modes (monkeypatched guards); protected needs are excluded as neighbours and report `population_rows: protected`; the protected marker value never appears.
- Composition and population: includes unmodified on disk; only root-declared passages qualify, foreign include spans ignored; no-passage root → located exit 3; caller population read once (byte-swap proof) and evaluated from its original bytes; reference ownership kept with the loader (population facts exclude model-owned types).
- Fixtures/docs: staffing (exit 1; 2 pass, 2 cross joins, 2 neighbour matches, 1 unbound, 1 disconnected) and approvals (exit 1; 2 pass, kind mismatch, independently joined rows) match T6 exactly; needs-format.md, COMPONENTS.md, graph.md, `_root.md`, the successor pin and its registration are consistent; `_table_rows` now uses the structured markdown reader; **no new regex, split or slice in product code**, and no example-fitted special cases found in `src` (the one bespoke case, the duplicated `constants` row tolerance, is test-side doc pinning).

## Not verifiable by inspection

- `iter_derivation_clauses` on a non-derived rule (projected stored atoms are exercised by tests, so presumably safe), plus `_declared_spans`, `structured_derivation_ids`, `shape.derived`, `resolve_context`/`_populations` filtering.
- `_parse_model_document`'s pre-existing stance on well-formed standard tags (the "newly refused" basis of finding 3 is inferred).
- `_population`'s covers/row exclusion under reference-bound bound models.
- Whether `_instance` previously set `made["link"]` (the new code overwrites it with the unfold link).
- Elided diff context: the variable branch of `_settled`, `_valid()`, several fixtures.
- All execution: pytest, ruff, components index, d7 comparison — not run; sizes (§10) not independently recomputable from the diff.

Now I'll save this review to the plan file and close out planning.
