# DuckDB · Round nine evidence

The previous review produced two valid opinions. They are historical and do not contribute votes here. The new observer and timing reruns address the outstanding fit, contention and memory questions. There are no new application changes since the phase 6 implementation. The 256MB setting applies to DuckDB. The full evaluation includes other allocations. Peak group use is measured by time-series sampling over the full process lifetime with the interval and losses shown, alongside separate kernel high-water metrics. No total RSS cap is claimed. The driver and children have different lifetimes. Keep these metrics distinct when evaluating the plan requirement to label cumulative peak memory.

The controller ran the memory and timing measurements on beast-3. The memory report contains the measured values and scope. Here is the observer source and the trace reduction. The previous phase and its repaired cases follow.

### observe.c.txt · SHA-256 037860cfcc57b15cd0dce1d60c51fe79ca8102bcfca789c1c04ee2a16b399ec1

```c
// Darwin external observer. Run with a single command and arguments.
#include <sys/types.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/proc_info.h>
#include <libproc.h>
#include <unistd.h>
#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include <errno.h>
#include <stdlib.h>
#include <string.h>

static uint64_t stamp(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) abort();
    return (uint64_t)ts.tv_sec * 1000000000ULL + ts.tv_nsec;
}
int main(int argc, char **argv) {
    if (argc < 3) return 2;
    int ready[2];
    if (pipe(ready)) return 3;
    pid_t child = fork();
    if (child < 0) return 4;
    if (!child) {
        close(ready[0]);
        if (setsid() < 0 || write(ready[1], "Y", 1) != 1) _exit(125);
        close(ready[1]);
        execvp(argv[2], &argv[2]);
        _exit(126);
    }
    close(ready[1]);
    char byte;
    if (read(ready[0], &byte, 1) != 1) return 5;
    close(ready[0]);
    FILE *out = fopen(argv[1], "wx");
    if (!out) return 6;
    int status = 0, reaped = 0;
    struct rusage usage = {0};
    uint64_t start = stamp(), last = 0;
    fprintf(out, "ns,pid,role,rss,footprint,kernel_max\n");
    for (;;) {
        uint64_t now = stamp() - start;
        if (!reaped) {
            pid_t p = wait4(child, &status, WNOHANG, &usage);
            if (p < 0 && errno != EINTR) return 7;
            if (p == child) {reaped = 1; last = now;}
        }
        pid_t pids[512];
        int count = proc_listpids(PROC_PGRP_ONLY, child, pids, sizeof pids);
        if (count < 0 || count >= (int)sizeof pids) return 8;
        if (reaped && !count) break;
        if (reaped && now - last > 5000000000ULL) return 9;
        for (int i=0; i<count/(int)sizeof(pid_t); ++i) {
            pid_t pid=pids[i];
            struct rusage_info_v4 ru = {0};
            int failed = proc_pid_rusage(pid, RUSAGE_INFO_V4, (rusage_info_t *)&ru);
            char name[128]={0};
            proc_name(pid, name, sizeof name);
            const char *role = failed ? "exited" : pid==child ? "driver" :
                strcmp(name,"ps")==0 ? "ps" :
                strncasecmp(name,"python",6)==0 ? "python" : "other";
            fprintf(out, "%llu,%d,%s,%llu,%llu,%llu\n", now,pid,role,
                ru.ri_resident_size,ru.ri_phys_footprint,ru.ri_lifetime_max_phys_footprint);
        }
        usleep(1000);
    }
    fclose(out);
    printf("driver_pid=%d wait4_maxrss_bytes=%ld elapsed_ns=%llu\n",child,usage.ru_maxrss,stamp()-start);
    return WIFEXITED(status) ? WEXITSTATUS(status) : 10;
}

```

### summary.py.txt · SHA-256 42ee48a5bbecea3261bd0b1121575b73ef87c129ec0ed3fa245c0a938e16d2e9

```python
"""Summarize a Darwin process group trace with its original sampling gaps."""
import csv
import gzip
import itertools
import json
from pathlib import Path
from statistics import median, quantiles

def summarize(filename):
    groups = {}
    metrics = ('rss','footprint','kernel_max')
    gaps = []
    peaks = {m: {'bytes':0} for m in metrics}
    missed = 0
    prev = None
    live = 0
    with gzip.open(filename,'rt') as stream:
        for sample, values in itertools.groupby(csv.DictReader(stream),key=lambda item:int(item['ns'])):
            if prev is not None:
                assert sample > prev
                gaps.append(sample-prev)
            prev = sample
            rows = {}
            for row in values:
                if row['role']=='exited':
                    missed += 1
                    continue
                pid = row['pid']
                if pid not in groups:
                    groups[pid] = {'process':len(groups)+1,'role':row['role'],'first_ns':sample,'reads':0,**dict.fromkeys(metrics,0)}
                g = groups[pid]
                g['last_ns']=sample
                g['reads']+=1
                if g['role']=='other':
                    g['role']=row['role']
                point = {m:int(row[m]) for m in metrics}
                rows[g['process']] = point
                for m in metrics:
                    g[m]=max(g[m],point[m])
            live=max(live,len(rows))
            for m in metrics:
                size=sum(v[m] for v in rows.values())
                if size > peaks[m]['bytes']:
                    peaks[m]=dict(bytes=size,ns=sample,contributions={str(k):v[m] for k,v in rows.items()})
    drivers=[g for g in groups.values() if g['role']=='driver']
    children=[g for g in groups.values() if g['role']!='driver']
    assert len(drivers)==1 and len(children)>1 and len(gaps)>1000
    return dict(units='bytes and nanoseconds',groups=len(gaps)+1,median_gap_ns=median(gaps),
                p99_gap_ns=quantiles(gaps,n=100,method='inclusive')[98],max_gap_ns=max(gaps),
                unsuccessful_reads=missed,max_concurrent_readable=live,observed_processes=len(groups),
                peak_by_metric=peaks,
                sum_of_observed_lifetime_footprint_maxima=sum(g['kernel_max'] for g in groups.values()),
                max_child_kernel_footprint=max(g['kernel_max'] for g in children),
                max_child_sampled_rss=max(g['rss'] for g in children),
                processes=list(groups.values()))

if __name__=='__main__':
    for scale in ('small','large'):
        source=Path('peak-'+scale+'.csv.gz')
        report=summarize(source)
        Path('stats-'+scale+'.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        print(scale, {k:v for k,v in report.items() if k!='processes'})

```

# DuckDB · repairs since round seven

F1 involved downstream reads of a multiset. The engine now charges proof work separately from stored tuples. The per-stratum materialization applies to direct, computed and aggregate heads. A repeated projected tuple can participate only once in the next join. F2 involved the public 100,000-proof timeout. Charged work precedes deduplication even when materialization deduplicates early. F3 concerns the precision boundary for rounded outputs. The planner refuses downstream reads of those Float heads. F4 covers SQL expression size. Only a bounded, safely ordered prefix is pushed down. Later predicates remain subject to exact evaluation. The prior 15.843-second private diagnostic and three public timeouts belong to the preceding implementation. Compare the new public observations in results.

The registration decision and cross-backend parity remain with #443. A 200-question run establishes coverage of those inputs. It cannot show equivalence for every legal filter, a universal speedup or an integrated backend.

## Numbered records

Each record and evidence reference was checked at its recording commit. Later revisions supersede some evidence.

- 001-plan-gate.md at 0867e9398c7e with 8 references and 0 later changes.
- 002-phase-1.md at 9329bbc4f328 with 35 references and 10 later changes.
- 003-phase-2.md at 6685c5571cc2 with 34 references and 11 later changes.
- 004-phase-3.md at eed8b002195c with 44 references and 8 later changes.
- 005-phase-4.md at 76d1d3de5735 with 38 references and 7 later changes.
- 006-phase-5.md at ec6d80d0ecb5 with 35 references and 6 later changes.
- 007-phase-6.md at 71b4150951a9 with 34 references and 0 later changes.

## Phase 6 · independent GLM-5.4 review

VERDICT: APPROVE

# Independent review of phase 6

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Missing role map for a private hand-built head | yes | hardening | deferred | — | On beast-3 direct _Session.run with Plan(("h",), (), {}, {}) raises KeyError for h before checking components. The public builder populates each selected role and the public support guard catches exceptions. Track malformed private plans in #443 integration. |
| 2 | Cached filter decisions rely on pure expressions | no | hardening | rejected | — | Inspection of filter_binding and project_head in derivation_backend_duckdb_numeric.py shows only ordered terms over the supplied binding. The compiled variable list supplies those terms. Reassess if context-dependent expressions are ever added. |
| 3 | Alternative spellings could affect binary exact comparisons | no | hardening | rejected | — | On beast-3 canonical_scalar gave token 1 for 1, 01, 1.0 and 1.00, token 0 for negative zero, and token 1/2 for 2/4 and 1/2. The loader and literal checks require canonical text. No mismatched comparison found. |

## src/gnd/derivation_backend_duckdb.py

SHA-256 2e1d2ae3746986b67a239748f6a0f4e7eda26cc4efcd760ca847b7f1d2353c9a. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 50–60

```python
def _dependencies(rule):
    """List the relations read by a clause, including its count domain."""
    for section in ("body", "negate"):
        for atom in rule.get(section, ()):
            if isinstance(atom, dict):
                yield atom.get("fact_type")
    aggregate = rule.get("aggregate")
    if isinstance(aggregate, dict):
        domain = aggregate.get("domain")
        if isinstance(domain, dict):
            yield domain.get("fact_type")
```

Lines 63–78

```python
def _pruning_operand(term, primitive, variables, variable_types):
    """Return a direct typed SQL operand and its bound values, if available."""
    variable = _variable(term)
    if variable is not None:
        if variable_types.get(variable) == primitive:
            return variables[variable], ()
        return None
    if primitive in {"Integer", "Boolean", "String"}:
        if not _cell(term, primitive):
            return None
        return ('? COLLATE "binary"' if primitive == "String" else "?"), (term,)
    if (primitive in {"Decimal", "Rational"} and isinstance(term, dict)
            and set(term) == {primitive.lower()}
            and _cell(term[primitive.lower()], primitive)):
        return "?", (term[primitive.lower()],)
    return None
```

Lines 119–164

```python
    def supports_plan(self, plan):
        """Validate every selected clause before any candidate SQL executes."""
        from gnd.derivation_backend_duckdb_recursive import qualified_shape

        candidate = object.__new__(_Session)
        candidate.roles = {
            name: (f"b{index}", relation.roles)
            for index, (name, relation) in enumerate(plan.base.items())
            if name not in plan.heads and relation.covered
            and isinstance(relation.roles, tuple) and relation.roles
            and all(primitive in STORED_TYPES for _, primitive in relation.roles)
        }
        float_heads = {
            name for name in plan.heads
            if any(primitive == "Float" for _role, primitive in plan.roles[name])
        }
        try:
            for component in plan.components:
                if len(component.heads) != 1 or not component.clauses:
                    return False
                head = component.heads[0]
                roles = plan.roles[head]
                if not roles or any(primitive not in _TYPES for _, primitive in roles):
                    return False
                if any(not self.supports(kind, clause)
                       for clause in component.clauses for kind in clause.kinds):
                    return False
                if any(
                    name in float_heads
                    for clause in component.clauses
                    for name in _dependencies(clause.rule)
                ):
                    return False
                if any("recursive" in clause.kinds for clause in component.clauses):
                    if not qualified_shape(component, roles, plan.base):
                        return False
                else:
                    queries = [candidate._compile_clause(clause, roles)
                               for clause in component.clauses]
                    if any(isinstance(query, (_AggregateQuery, _TermQuery))
                           for query in queries) and len(queries) != 1:
                        return False
                candidate.roles[head] = (f"p{len(candidate.roles)}", roles)
        except (BackendRefused, KeyError, TypeError, ValueError):
            return False
        return True
```

Lines 247–257

```python
    def _insert_chunk(self, table, roles, rows, *, count_load=True):
        payload = json.dumps(rows, separators=(",", ":"))
        columns = ", ".join(
            f"CAST(json_extract_string(value, '$[{index}]') AS {_TYPES[primitive]})"
            for index, (_role, primitive) in enumerate(roles)
        )
        self.connection.execute(
            f"INSERT INTO {table} SELECT {columns} FROM json_each(?)",
            [payload],
        )
        self.loaded_rows += len(rows) if count_load else 0
```

Lines 408–499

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
            if ("Float" in primitives
                    or "Boolean" in primitives and primitives != ["Boolean", "Boolean"]
                    or "String" in primitives and (
                        primitives != ["String", "String"]
                        or comparison["operator"] not in {"=", "!="}
                    )):
                _refuse("unsupported-feature")
        # Only direct, typed comparisons enter this SQL prefix. Integer,
        # Boolean and binary String comparisons are total here. Canonical
        # exact equality is total for short operands: each cross product has
        # at most 36 digits. Retain long rows for ordered Python evaluation.
        # A long earlier operand also shields every later SQL predicate, so
        # SQL can never discard a row before its earlier failure is observed.
        unsafe_prior = []
        for comparison in islice(
            rule.get("where", ()), _MAX_SQL_PRUNING_COMPARISONS
        ):
            analyses = [
                analyze_term(comparison[side], variable_types)
                for side in ("left", "right")
            ]
            if any(item.issue is not None for item in analyses):
                break
            primitive = analyses[0].primitive
            operator = comparison["operator"]
            if (primitive != analyses[1].primitive
                    or primitive not in {"Integer", "Boolean", "String",
                                         "Decimal", "Rational"}
                    or primitive in {"Boolean", "String", "Decimal", "Rational"}
                    and operator not in {"=", "!="}):
                break
            operands = [
                _pruning_operand(comparison[side], primitive, variables, variable_types)
                for side in ("left", "right")
            ]
            if any(operand is None for operand in operands):
                break
            (lhs, left_values), (rhs, right_values) = operands
            alternatives = list(unsafe_prior)
            if primitive in {"Decimal", "Rational"}:
                guard = f"(LENGTH({lhs}) > 18 OR LENGTH({rhs}) > 18)"
                guard_values = left_values + right_values
                alternatives.append((guard, guard_values))
            sql_operator = "<>" if operator == "!=" else operator
            if primitive in {"Decimal", "Rational"}:
                verdict = (f'{lhs} COLLATE "binary" {sql_operator} '
                           f'{rhs} COLLATE "binary"')
            else:
                verdict = f"{lhs} {sql_operator} {rhs}"
            alternatives.append((verdict, left_values + right_values))
            predicates.append(
                "(" + " OR ".join(sql for sql, _values in alternatives) + ")"
            )
            for _sql, values in alternatives:
                parameters.extend(values)
            if primitive in {"Decimal", "Rational"}:
                unsafe_prior.append((guard, guard_values))
        # Source-only proof variables have already constrained SQL joins.
        # Fetch only variables needed by ordered filters or the head.
        names = tuple(name for name in variables if name in used)
        select = (", ".join(f"{variables[name]} AS {_column(index)}"
                            for index, name in enumerate(names))
                  if names else "1 AS c0")
        from_sql = " CROSS JOIN ".join(sources)
        where_sql = " WHERE " + " AND ".join(predicates) if predicates else ""
        return _TermQuery(
            f"SELECT {select} FROM {from_sql}{where_sql}", tuple(parameters),
            (f"SELECT COUNT(*) FROM (SELECT 1 FROM {from_sql}{where_sql} "
             f"LIMIT {MAX_INTERMEDIATE_ROWS + 1})"), tuple(parameters),
            names, tuple(variable_types[name] for name in names),
        )
```

Lines 501–553

```python
    def _term_rows(self, query, rule, roles, remaining):
        """Stream raw rows, counting qualifying bindings before DISTINCT."""
        # The head is a pure function of these variables. Keep the first
        # binding for each input while still filtering and charging every proof.
        head_names = tuple(dict.fromkeys(
            name for term in rule["head"].values() for name in term_variables(term)
        ))
        filter_names = tuple(dict.fromkeys(
            name for comparison in rule.get("where", ())
            for side in ("left", "right")
            for name in term_variables(comparison[side])
        ))
        bindings = {}
        candidates = 0
        last_filter_key = None
        last_filter_result = None
        cursor = self.connection.execute(query.sql, list(query.parameters))
        while batch := cursor.fetchmany(1024):
            for source_row in batch:
                binding = {
                    name: decode(value, primitive)
                    for name, value, primitive in zip(
                        query.names, source_row if query.names else (),
                        query.primitives, strict=True
                    )
                }
                # Ordered filters are pure in their operand variables. Reuse
                # only a consecutive identical decision, including failures.
                filter_key = tuple(binding[name] for name in filter_names)
                if filter_key != last_filter_key:
                    last_filter_result = filter_binding(rule, binding)
                    last_filter_key = filter_key
                selected, failure = last_filter_result
                if failure in {"unsupported-precision", "unsupported-feature"}:
                    _refuse(failure)
                if failure is not None:
                    return [], candidates, failure
                if not selected:
                    continue
                candidates += 1
                if candidates > remaining:
                    _refuse("resource-limit")
                key = tuple(binding[name] for name in head_names)
                bindings.setdefault(key, binding)
        rows = []
        for binding in bindings.values():
            projected, failure = project_head(rule, roles, binding)
            if failure in {"unsupported-precision", "unsupported-feature"}:
                _refuse(failure)
            if failure is not None:
                return [], candidates, failure
            rows.append(projected)
        return list(dict.fromkeys(rows)), candidates, None
```

Lines 686–793

```python
    def run(self, plan, max_rows):
        if type(max_rows) is not int or max_rows < 0 or max_rows > 10_000:
            _refuse("resource-limit")
        if not DuckDBAdapter().supports_plan(plan):
            _refuse("unsupported-feature")
        produced = {}
        unavailable = {}
        work = 0
        for component in plan.components:
            for clause in component.clauses:
                if not isinstance(clause.rule, dict) or clause.head not in plan.roles:
                    _refuse("unsupported-feature")
                if "aggregate" in clause.rule:
                    aggregate = clause.rule["aggregate"]
                    if not isinstance(aggregate, dict) or _variable(aggregate.get("of")) is None:
                        _refuse("unsupported-feature")
                if not allowed_projection(clause.rule, plan.roles[clause.head]):
                    _refuse("unsupported-feature")
        for component in plan.components:
            if len(component.heads) != 1:
                _refuse("unsupported-feature")
            head = component.heads[0]
            roles = plan.roles[head]
            if not roles or any(primitive not in _TYPES for _role, primitive in roles):
                _refuse("unsupported-feature")
            if not component.clauses or any(
                not DuckDBAdapter().supports(kind, clause)
                for clause in component.clauses for kind in clause.kinds
            ):
                _refuse("unsupported-feature")
            dependencies = [
                name for clause in component.clauses
                for name in _dependencies(clause.rule)
            ]
            failed_dependency = next((name for name in dependencies if name in unavailable), None)
            if failed_dependency is not None:
                unavailable[head] = unavailable[failed_dependency]
                produced[head] = []
                continue
            if any("recursive" in clause.kinds for clause in component.clauses):
                from gnd.derivation_backend_duckdb_recursive import execute_recursive

                table, work = execute_recursive(
                    self, component, roles, work, _TYPES, _column
                )
                self._derived_tables.append((head, table))
                produced[head] = self._collect_head(table, roles, max_rows, produced)
                continue
            queries = [self._compile_clause(clause, roles) for clause in component.clauses]
            if any(isinstance(query, (_AggregateQuery, _TermQuery)) for query in queries) and (
                len(queries) != 1 or not isinstance(queries[0], (_AggregateQuery, _TermQuery))
            ):
                _refuse("unsupported-feature")
            counts = []
            for query in queries:
                if isinstance(query, _TermQuery):
                    counts.append(None)
                    continue
                count = self.connection.execute(
                    query.count_sql, list(query.count_parameters)
                ).fetchone()[0]
                counts.append(count)
                work += count
                if work > MAX_INTERMEDIATE_ROWS:
                    _refuse("resource-limit")
            table = f"d{len(self.roles)}"
            fields = ", ".join(
                f"{_column(index)} {_TYPES[primitive]}"
                for index, (_role, primitive) in enumerate(roles)
            )
            if isinstance(queries[0], (_AggregateQuery, _TermQuery)):
                if isinstance(queries[0], _AggregateQuery):
                    rows, failure = self._aggregate_rows(
                        queries[0], component.clauses[0].rule, roles, counts[0]
                    )
                else:
                    rows, count, failure = self._term_rows(
                        queries[0], component.clauses[0].rule, roles,
                        MAX_INTERMEDIATE_ROWS - work,
                    )
                    work += count
                if failure is not None:
                    unavailable[head] = failure
                    produced[head] = []
                    continue
                self.connection.execute(f"CREATE TEMP TABLE {table} ({fields})")
                self.roles[head] = (table, roles)
                self._derived_tables.append((head, table))
                for start in range(0, len(rows), 10000):
                    self._insert_chunk(
                        table, roles, rows[start:start + 10000], count_load=False
                    )
            else:
                clauses = []
                params = []
                for query in queries:
                    clauses.append(query.sql)
                    params.extend(query.parameters)
                union = " UNION ".join(clauses)
                self.connection.execute(f"CREATE TEMP TABLE {table} ({fields})")
                self.roles[head] = (table, roles)
                self._derived_tables.append((head, table))
                self.connection.execute(
                    f"INSERT INTO {table} SELECT DISTINCT * FROM ({union})", params
                )
            produced[head] = self._collect_head(table, roles, max_rows, produced)
        return {"relations": produced, "intermediate_rows": work,
                "unavailable": unavailable}
```

## tests/test_duckdb_derivations.py

SHA-256 fb393f0aeec3c8026a8242ae1d6876ffe22cbf12b02441e7a870e6997a1e56e8. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 155–174

```python
def test_public_projected_relation_is_a_set_in_later_strata(
    tmp_path, monkeypatch, proofs
):
    model, population = _proof_documents(tmp_path, proofs)
    expected = {
        "selected": [{"fact_type": "selected", "status": "complete",
                      "rows": [{"a": "1", "b": "1"}]}],
        "joined": [{"fact_type": "joined", "status": "complete",
                    "rows": [{"start": "1", "finish": "1"}]}],
        "total": [{"fact_type": "total", "status": "complete",
                   "rows": [{"a": "1", "value": "1"}]}],
    }
    with api.prepare_derivations(model, population) as reference:
        python = {name: reference.evaluate(fact_types=[name])
                  for name in expected}
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = {name: native.evaluate(fact_types=[name])
                  for name in expected}
    assert actual == python == expected
```

Lines 179–202

```python
def test_public_duplicate_proof_budget_and_recoverable_reuse(
    tmp_path, monkeypatch, proofs
):
    model, population = _proof_documents(tmp_path, proofs)
    selected = [{"fact_type": "selected", "status": "complete",
                 "rows": [{"a": "1", "b": "1"}]}]
    witness = [{"fact_type": "witness", "status": "complete",
                "rows": [{"value": 7}]}]
    with api.prepare_derivations(model, population) as reference:
        assert reference.evaluate(fact_types=["selected"]) == selected
        assert reference.evaluate(fact_types=["witness"]) == witness
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        if proofs == 100_000:
            assert native.evaluate(fact_types=["selected"]) == selected
        else:
            assert native.evaluate_result(fact_types=["selected"]) == {
                "backend": "duckdb", "status": "refused",
                "reason": "resource-limit", "extensions": [],
            }
        worker = native._session._process
        assert worker is not None and worker.is_alive()
        assert native.evaluate(fact_types=["witness"]) == witness
        assert native._session._process is worker and worker.is_alive()
```

Lines 207–231

```python
def test_public_mixed_predicate_selects_one_of_100001_proofs(
    tmp_path, monkeypatch, reverse
):
    model, population = _proof_documents(tmp_path, 100_001)
    document = json.loads(model.read_text())
    selected = next(fact for fact in document["fact_types"]
                    if fact["id"] == "selected")
    integer = {"left": "$proof", "operator": ">=", "right": 0}
    exact = {"left": "$a", "operator": "=", "right": "$b"}
    selected["derivation_rule"]["where"] = (
        [exact, integer] if reverse else [integer, exact]
    )
    model.write_text(json.dumps(document))
    facts = json.loads(population.read_text())
    for proof, pair in enumerate(facts["facts"]["pair"]):
        pair["lhs"] = str(proof - 50_000)
        pair["rhs"] = "-2"
    population.write_text(json.dumps(facts))
    expected = [{"fact_type": "selected", "status": "complete",
                 "rows": [{"a": "-2", "b": "-2"}]}]
    with api.prepare_derivations(model, population) as reference:
        assert reference.evaluate(fact_types=["selected"]) == expected
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        assert native.evaluate(fact_types=["selected"]) == expected
```

Lines 311–403

```python
def test_rounded_float_is_final_only_even_for_noncomparison_consumers():
    base = {"observation": _TypedRelation(
        "observation", (("sample", "String"), ("number", "Integer")),
        (("one", 1), ("two", 2)),
    )}
    rounded_roles = (("sample", "String"), ("value", "Float"))
    ids_roles = (("sample", "String"),)
    round_rule = {
        "body": [_atom("observation", sample="$sample", number="$number")],
        "aggregate": {
            "fn": "avg", "of": "$number", "over": ["$sample"], "as": "$mean",
        },
        "head": {
            "sample": "all", "value": {"fn": "round", "args": ["$mean", 0]},
        },
    }
    first = Component(("rounded",), (
        Clause("rounded", 0, ("positive", "aggregate"), round_rule, round_rule),
    ))
    final = Plan(("rounded",), (first,), {"rounded": rounded_roles}, base)
    adapter = DuckDBAdapter()
    assert adapter.supports_plan(final)
    session = adapter.prepare(base, {"rounded", "ids"})
    try:
        assert session.run(final, 1000)["relations"]["rounded"] == [["all", 2.0]]
        session.reset()
        observed = _atom("observation", sample="$id", number="$number")
        rounded = _atom("rounded", sample="$label", value="$float")
        consumers = {
            "join": {
                "body": [rounded, rounded, observed],
                "head": {"sample": "$id"},
            },
            "negation": {
                "body": [rounded, observed],
                "negate": [rounded],
                "head": {"sample": "$id"},
            },
            "aggregate": {
                "body": [rounded, observed],
                "aggregate": {
                    "fn": "count", "of": "$number", "over": ["$id"],
                    "as": "$count",
                },
                "head": {"sample": "$id"},
            },
            "domain": {
                "body": [observed],
                "aggregate": {
                    "fn": "count", "of": "$number", "over": ["$id"],
                    "as": "$count",
                    "domain": _atom("rounded", sample="$id"),
                },
                "head": {"sample": "$id"},
            },
            "recursion": {
                "body": [rounded, observed],
                "head": {"sample": "$id"},
            },
        }
        for name, rule in consumers.items():
            kinds = {
                "negation": ("positive", "negation"),
                "aggregate": ("positive", "aggregate"),
                "domain": ("positive", "aggregate"),
                "recursion": ("positive", "recursive"),
            }.get(name, ("positive",))
            second = Component(("ids",), (
                Clause("ids", 0, kinds, rule, rule),
            ))
            plan = Plan(
                ("rounded", "ids"), (first, second),
                {"rounded": rounded_roles, "ids": ids_roles}, base,
            )
            assert not adapter.supports_plan(plan), name
            with pytest.raises(BackendRefused) as error:
                session.run(plan, 1000)
            assert error.value.reason == "unsupported-feature"
            assert session._derived_tables == []
        assert session.run(final, 1000)["relations"]["rounded"] == [["all", 2.0]]
        session.reset()
        float_filter = {
            "where": [{"left": "$float", "operator": "=", "right": "$float"}],
            "head": {"value": {"fn": "round", "args": [1, 0]}},
        }
        with pytest.raises(BackendRefused) as error:
            session._compile_terms(
                float_filter, (("value", "Float"),),
                {"float": "a0.c0"}, {"float": "Float"}, [], [], ["t0 AS a0"],
            )
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()
```
