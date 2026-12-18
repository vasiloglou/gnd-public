Review of phase-7 repair packet (static only; measurements treated as historical).

**Findings**

1. MEDIUM (predicted; unverified) — `src/gnd/derivation_backend_duckdb.py:455-467` (`_check_typed_comparisons`, replacing the old inline gate). Admission is tighter than before for the non-aggregate term path. Input: `where [{"left":"$flag","operator":"<","right":true}]` over a Boolean column, or `{"left":"$d","operator":"=","right":"$r"}` with Decimal/Rational columns. Old gate admitted these (no Float/String clause; Boolean pair equal) and evaluation yielded per-head typed failure or exact result, matching Python. Predicted actual: whole-batch `unsupported-feature`, where Python backend returns per-head unavailable/complete — a parity-shape change for a legal model. Evidence limit: `analyze_term`/`filter_binding` are not in the packet; if analysis reports an issue for these inputs, old and new both refuse and this is moot. Spec F2's conservative-admission mandate may sanction it; flagging for a control test either way.
2. LOW (style) — requested-tuple validation is triplicated: `derivation_backend_duckdb.py:769-776`, `derivation_backends.py:179-185`, `prepared_derivations.py:36-37`; three matchers for one contract.
3. LOW — `_check_typed_projection` (`derivation_backend_duckdb.py:436-452`) now statically refuses head-type mismatches formerly surfacing as per-head failures. No breaking input found; `allowed_projection` precedes it. Spec-sanctioned.

**Verified (statically)**

- Requested-order collection (`derivation_backend_duckdb.py:751-765, 880-901`): overflow prefixes discarded, remaining budget preserved across overflow, empty head at limit 0 is complete-empty, cumulative cell cap refuses with no partial rows; legacy `requested=None` plans keep `_collect_head` prefixes and byte-identical payload keys.
- `validate_output` (`derivation_backends.py:187-215, 258-262`): rejects forged rows on overflow/unavailable heads, overflow∩unavailable, duplicates, out-of-order and foreign overflow heads; keys exact per mode.
- Unavailable propagated to requested heads only; dependency failures consume no return budget; work still charged.
- `supports_plan` (`:125-151`): malformed role maps (empty, non-tuple, bad primitive, duplicate role) and missing/duplicate/mis-headed components refuse before SQL; run re-refuses with `unsupported-feature`.
- F2 operand gate (`:631-646`): sum/min/max/avg over String/Boolean/Float refused regardless of source emptiness; count-over-String and Integer/Decimal/Rational operands with typed post-filters admitted (tests 3395-3465).
- `run_backend` sets `requested` only for DuckDB snapshot sessions (`prepared_derivations.py:35-37`); Python and one-shot paths unchanged; public `remaining` accounting consistent with session truncation since affected/opaque heads are excluded from selection.
- Standing check: only new literal matcher is `term == "$" + average_integer_result` — exact token grammar; tried `$n` vs `$mean`/`$nx`; no partial-match input. No regex/split added.
- Docs and COMPONENTS "does" lines match code behavior.

**Could not check**

No commands run: sha256 manifests/gate hashes, successor counts (10038/12438), `_root.md` line numbers (drift direction only), historical timing/memory tables, and the absent `gnd.terms`/`derivation_backend_duckdb_numeric` semantics underpinning finding 1 and the old avg `$p="a"` post-filter refusal (green-suite claim relied on).

VERDICT: APPROVE