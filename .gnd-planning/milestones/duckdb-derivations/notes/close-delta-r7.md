# Changes since round six

The approved plan is unchanged. [Phase 5](phase-5-spec.md) supplements the original criteria. Use the current results and checks for every assertion about execution. Earlier measurements, acceptance decisions and reviews describe earlier revisions only. The phase repair remains distinct from a joint backend release. The earlier round is [recorded here](reviews/close-r6/FINDINGS.md).

## Independent review of the repair

GLM-5.4 reviewed the code diff and tests, with the benchmark summary and verification. One reviewer is one reviewer. The owner authorized this review separately from the original repair decision. The pending labels in the immutable verification record describe the point before this review. The raw ledgers are linked from the current results. The following disposition is the supervisor's assessment.

# Phase 5 independent review

GLM-5.4 approved the repair after static review. The supervisor ran additional checks against the same code on beast-3. The round-six selective Decimal case now passes. The larger duplicate-proof experiment below is a separate performance limitation for the close panel.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Unused count SQL on term queries | yes | hardening | deferred | — | The constructor still builds count_sql at lines 414–418. The run loop skips that count at line 649. Remove the unused construction when separating the query representations. No incorrect output was observed. |
| 2 | Differential evidence at the work limit | yes | completeness | deferred | — | The native test covers refusal but lacks the Python comparison. The supplemental experiment below fills the evidence gap. The backend maintainer should retain a paired control before registry admission. The prediction that Python also refuses was false. |
| 3 | Only the first predicate can prune | yes | hardening | deferred | — | The code checks only the first comparison to preserve error order. Both predicate orders pass the existing 100,001-row control. The predicted million-row timeout remains unverified. Measure high-volume predicate ordering separately before broadening performance claims. |
| 4 | Numeric ordering wording | yes | completeness | deferred | — | The reference discusses Decimal and Rational here. Integer ordering in the plain path uses exact BIGINT comparisons. Narrow the wording on the next reference update. |

## Supplemental public and private comparison

Use a three-role fact with Decimal lhs and rhs both equal to 1, plus a different Integer proof from zero through n minus one. Filter lhs equal to rhs and project the two Decimal columns. The single distinct output has n proofs.

| Proofs | Python public | DuckDB public | DuckDB private session |
|---:|---|---|---|
| 100,000 | One row | Timeout on all three attempts | One row with 100,000 intermediate bindings in 15.843 seconds |
| 100,001 | One row | Resource limit | Resource limit |

The two timed public repetitions took 5.508 and 5.507 seconds including cleanup. The private diagnostic ran without the public deadline. Its success cannot qualify a public call. At 100,001 the plan expressly requires refusal before deduplication. At 100,000 the public deadline prevented completion. All refusals returned empty extensions. The limit and deadline were unchanged. This leaves a performance risk even though the fixed 200-question benchmark passed and the original large source with one survivor is eligible. The panel should assess this limitation before any close ruling.

## Scope and decision

The private DuckDB 1.5.5 session uses one thread and a 256 MB engine limit without spill. The five-second request limit and separate second for cleanup remain. The exact term path checks Boolean and numeric conditions in order, counts surviving bindings before deduplication, and refuses unproved intermediate widths. A larger base table alone does not exhaust the 100,000-binding budget. Canonical short-column equality and inequality comparisons can prune known failures. Longer operands use the checked streaming path. The original Decimal counterexample now returns the same single row as Python. The negative Rational and Decimal controls add a different row count and reverse the equality comparison.

The prepared timing comparison uses 20 common heads and separates warm evaluation from fresh total time. No default registry change is requested. Other backends and integrated parity remain separate work under #443.

The additional public test with 100,000 distinct proofs of the same Decimal pair timed out in all three attempts. At 100,001 the native path refused excess work before deduplication. The Python reference returned a single row at both sizes. See the independent review dispositions for timings and the private control. No general latency claim follows from the benchmark. The owner and the close panel should assess this limitation before admission.

## Source and test evidence

- docs/reference/duckdb-derivations.md at cd0383bc7d86cc091d74f03a5e1d31e217c9efeff91a898184f7be2e9bc97086
- src/gnd/derivation_backend_duckdb.py at 734d7cf96e467983362aae9946b13e20bd2b10c64e233becc8c21ee756c85255
- src/gnd/derivation_backend_duckdb_numeric.py at ab3285bf2f976705eebbb2f49a8abee3eea0e738a64081e39342b9f64dcee5e1
- tests/fixtures/derivation_backends/duckdb/phase-5/dynamic-query-successor.json at 712a2c5b50d2f03f5804672aa1d6a079d5606fcf59f46af9cd8e4ec59914af09
- tests/support/pyrel_application_successors.py at bbd73918f9249be3283af5744f242955627d415d3471fc2463be1f1c86cc6e36
- tests/test_duckdb_derivations.py at 8b7534c614423aa00d3d6a370a78ec4d46eea3137ac7b4dfe3514f432c2705ac

## Historical audit

Each record was checked against its introducing commit and each bound file against the blob at that commit. Later changes do not alter earlier findings. The manual staged checks and identical Ruff exception apply to this phase. The ontology scope and exclusions are missing, so ontology admission remains advisory. Keep #443 open. Four valid responses in this round are required.

- 001-plan-gate.md introduced by 0867e9398c7e61f27ac4b5b7bc283cc48ae799a1. Record SHA-256 989c964c7f1491eb57fbfcfe3198e124eb1fd67b78d3848aebcf16e040e489bd.
- 002-phase-1.md introduced by 9329bbc4f32834c161fe7312e908946926890b1e. Record SHA-256 b40ab6e2c1568514171554058d04b620bdcafa72f09295d87df3593f97a720ca.
- 003-phase-2.md introduced by 6685c5571cc2f04de8e43490de42bd381802124a. Record SHA-256 690a13e9ce7a2b58111560c7bae5a691e947d0ed54a1e4ca11134f70bb5cc58c.
- 004-phase-3.md introduced by eed8b002195ca4b84b603424b55c8e61e2f71ff6. Record SHA-256 e36966ade656bfd64e18633be20942cb952d1ad718f1dab9d21902020430dc54.
- 005-phase-4.md introduced by 76d1d3de573597cdaab0107b2eef853bc1bbb6b6. Record SHA-256 d3bfb7a03522a36eac810d711af5e7cf0119e3265ae90bf2506ecb165f464701.
- 006-phase-5.md introduced by ec6d80d0ecb50034ec1995a910b165efd834f5ef. Record SHA-256 007a5852c755eb260564e360d00cb124ebd420e896f18ae89a8d977d0ec86c1c.

## Prior questions and next decision

- 001-plan-gate.md · Record measured capabilities and omissions at close. Preserve the series open questions and the shared writer constraint.
- 002-phase-1.md · C2 owns exact numerics and unavailable propagation. C3 owns recursion, performance and the qualification decision. Keep #443 open.
- 003-phase-2.md · C3 owns mixed failure ordering, per-group setup cost, recursive plans and the performance and qualification decisions. Four valid close reviews remain mandatory.
- 004-phase-3.md · C2 per-group DDL is measured in both reports. General mixed-failure ordering needs integrated verification before release. Keep four valid close reviews and leave #443 open.
- 005-phase-4.md · Integrated parity and registration remain with the owner under #443. Review the independent close findings before admitting this private implementation.
- 006-phase-5.md · Integrated parity and registration remain with the owner under #443. Review the independent close findings before admitting this private implementation.

The current results give the scoped capability, timing and resource evidence. The approved limits and refusal checks remain. Integrated parity, common dispatch order and registration stay with the repository owner under #443. Review the current findings before deciding eligibility. There is no release or certification request. Earlier phase reviews mark changed files as superseded. Do not count them toward this decision.

## Implementation excerpts

These are verbatim extracts from the candidate. The independent reviewer had the larger diff. Assess the stated scope against these controls and the run evidence.

### src/gnd/derivation_backend_duckdb.py lines 363–419

```python
    def _compile_terms(self, rule, head_roles, variables, variable_types,
                       predicates, parameters, sources):
        if not allowed_projection(rule, head_roles):
            _refuse("unsupported-feature")
        used = {
            name for term in rule["head"].values() for name in term_variables(term)
        }
        used.update(
            name for item in rule.get("where", ())
            for side in ("left", "right")
            for name in term_variables(item[side])
        )
        if not used <= set(variables):
            _refuse("unsupported-feature")
        for comparison in rule.get("where", ()):
            primitives = []
            for side in ("left", "right"):
                analysis = analyze_term(comparison[side], variable_types)
                if analysis.issue is not None or analysis.primitive is None:
                    _refuse("unsupported-feature")
                primitives.append(analysis.primitive)
            if ("Boolean" in primitives and primitives != ["Boolean", "Boolean"]
                    or "String" in primitives and (
                        primitives != ["String", "String"]
                        or comparison["operator"] not in {"=", "!="}
                    )):
                _refuse("unsupported-feature")
        # A canonical exact value has one spelling. With at most 18 ASCII
        # characters per operand, each numerator and denominator has at most
        # 18 digits, so both comparison cross products have at most 36 digits.
        # Only prune a false first filter in that proved domain. Long values
        # stay in the stream so project() can detect comparison overflow.
        first = next(iter(rule.get("where", ())), None)
        if first is not None and first["operator"] in {"=", "!="}:
            left = _variable(first["left"])
            right = _variable(first["right"])
            if (left in variables and right in variables
                    and variable_types[left] == variable_types[right]
                    and variable_types[left] in {"Decimal", "Rational"}):
                lhs, rhs = variables[left], variables[right]
                comparison = "=" if first["operator"] == "=" else "<>"
                predicates.append(
                    f'(LENGTH({lhs}) > 18 OR LENGTH({rhs}) > 18 OR '
                    f'{lhs} COLLATE "binary" {comparison} '
                    f'{rhs} COLLATE "binary")'
                )
        names = tuple(variables)
        select = ", ".join(f"{variables[name]} AS {_column(index)}"
                           for index, name in enumerate(names))
        from_sql = " CROSS JOIN ".join(sources)
        where_sql = " WHERE " + " AND ".join(predicates) if predicates else ""
        return _TermQuery(
            f"SELECT {select} FROM {from_sql}{where_sql}", tuple(parameters),
            (f"SELECT COUNT(*) FROM (SELECT 1 FROM {from_sql}{where_sql} "
             f"LIMIT {MAX_INTERMEDIATE_ROWS + 1})"), tuple(parameters),
            names, tuple(variable_types[name] for name in names),
        )
```

### src/gnd/derivation_backend_duckdb.py lines 421–453

```python
    def _term_rows(self, query, rule, roles, remaining):
        """Stream raw rows, counting qualifying bindings before DISTINCT."""
        bindings = []
        candidates = 0
        cursor = self.connection.execute(query.sql, list(query.parameters))
        while batch := cursor.fetchmany(1024):
            for source_row in batch:
                binding = {
                    name: decode(value, primitive)
                    for name, value, primitive in zip(
                        query.names, source_row, query.primitives, strict=True
                    )
                }
                selected, failure = filter_binding(rule, binding)
                if failure in {"unsupported-precision", "unsupported-feature"}:
                    _refuse(failure)
                if failure is not None:
                    return [], candidates, failure
                if not selected:
                    continue
                candidates += 1
                if candidates > remaining:
                    _refuse("resource-limit")
                bindings.append(binding)
        rows = []
        for binding in bindings:
            projected, failure = project_head(rule, roles, binding)
            if failure in {"unsupported-precision", "unsupported-feature"}:
                _refuse(failure)
            if failure is not None:
                return [], candidates, failure
            rows.append(projected)
        return rows, candidates, None
```

### src/gnd/derivation_backend_duckdb_numeric.py lines 212–234

```python
def filter_binding(rule, binding):
    """Evaluate ordered typed filters, including every required width check."""
    for comparison in rule.get("where", ()):
        for side in ("left", "right"):
            failure = _bounded_term(comparison[side], binding)
            if failure is not None:
                return False, failure
        left = _ratio(terms.evaluate_term(comparison["left"], binding).value)
        right = _ratio(terms.evaluate_term(comparison["right"], binding).value)
        if left is not None and right is not None:
            limit = 10 ** MAX_DECIMAL_DIGITS
            if (abs(left.numerator * right.denominator) >= limit
                    or abs(right.numerator * left.denominator) >= limit):
                return False, "unsupported-precision"
        decision = terms.compare_terms(
            comparison["operator"], comparison["left"], comparison["right"],
            binding, bound_cross_product=True,
        )
        if not decision.available:
            return False, decision.reason
        if decision.value is not True:
            return False, None
    return True, None
```

### src/gnd/derivation_backend_duckdb_numeric.py lines 237–255

```python
def project_head(rule, roles, binding):
    """Materialize a head after its ordered filters have passed."""
    row = []
    for name, primitive in roles:
        failure = _bounded_term(rule["head"][name], binding)
        if failure is not None:
            return None, failure
        answer = terms.evaluate_term(rule["head"][name], binding)
        if not answer.available:
            return None, answer.reason
        try:
            value = terms.materialize_scalar(answer.value)
        except ValueError:
            return None, "term:head-non-integral"
        reason = cell_reason(value, primitive)
        if reason is not None:
            return None, reason
        row.append(str(value) if primitive in exact_numbers.KINDS else value)
    return tuple(row), None
```

### tests/test_duckdb_derivations.py lines 157–187

```python
def test_exact_filter_counts_survivors_before_distinct_and_reuses_session():
    roles = (("left_number", "Decimal"), ("right_number", "Decimal"))
    source_roles = (*roles, ("proof", "Integer"))
    rows = tuple(("1", "1", proof) for proof in range(100_001))
    base = {"pair": _TypedRelation("pair", source_roles, rows)}

    def plan_for(operator):
        rule = {
            "body": [_atom("pair", left_number="$left", right_number="$right",
                           proof="$proof")],
            "where": [{"left": "$left", "operator": operator, "right": "$right"}],
            "head": {"left_number": "$left", "right_number": "$right"},
        }
        return _numeric_case(
            base, "selected", roles, rule, kind=("positive", "filter")
        )

    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan_for("="), 1000)
        assert error.value.reason == "resource-limit"
        assert session._derived_tables == []
        empty = session.run(plan_for("!="), 1000)
        assert empty["intermediate_rows"] == 0
        assert empty["relations"]["selected"] == []
        session.reset()
        assert session.run(plan_for("!="), 1000)["relations"]["selected"] == []
        assert session.load_batches == 1
    finally:
        session.close()
```

### tests/test_duckdb_derivations.py lines 350–400

```python
def test_python_reference_selects_one_of_100001_decimal_pairs(
    tmp_path, monkeypatch, offset
):
    from pathlib import Path

    from ruamel.yaml import YAML

    document = YAML(typ="safe").load(
        (Path(__file__).parent / "fixtures/v62-phase4/models/aggregates.orm.yaml").read_text()
    )
    document["object_types"] = [
        {"id": "decimal", "name": "Decimal", "kind": "value", "primitive": "Decimal"}
    ]
    roles = [
        {"object_type": "decimal", "role_name": "source_value"},
        {"object_type": "decimal", "role_name": "target_value"},
    ]
    rule = {
        "body": [_atom("pair", source_value="$source", target_value="$target")],
        "where": [{"left": "$source", "operator": "=", "right": "$target"}],
        "head": {"source_value": "$source", "target_value": "$target"},
    }
    document["fact_types"] = [
        {"id": "pair", "reading": "{Decimal} is paired with {Decimal}",
         "roles": roles},
        {"id": "selected", "reading": "{Decimal} is selected with {Decimal}",
         "roles": roles, "derivation": "derived", "derivation_rule": rule},
    ]
    document["operations"] = []
    document["constraints"] = []
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    selected = str(offset + 100_000)
    model.write_text(json.dumps(document))
    population.write_text(json.dumps({
        "population": {"model": model.name, "source": "fixture", "covers": ["pair"]},
        "facts": {"pair": [
            {"source_value": str(offset + index), "target_value": selected}
            for index in range(100_001)
        ]},
    }))
    expected = [{
        "fact_type": "selected", "status": "complete",
        "rows": [{"source_value": selected, "target_value": selected}],
    }]
    with api.prepare_derivations(model, population) as reference:
        python = reference.evaluate(fact_types=["selected"])
        monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
        with api.prepare_derivations(model, population, backend="duckdb") as native:
            actual = native.evaluate(fact_types=["selected"])
    assert actual == python == expected
```
