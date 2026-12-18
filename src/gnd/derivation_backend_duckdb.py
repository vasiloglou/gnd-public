"""Private DuckDB SQL implementation for the bounded nonrecursive derivation fragment."""
from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import islice

from gnd.derivation_backend_duckdb_numeric import (
    HEAD_TYPES,
    MAX_INT,
    MIN_INT,
    STORED_TYPES,
    allowed_projection,
    cell_reason,
    decode,
    filter_binding,
    native_fold,
    project,
    project_head,
)
from gnd.derivation_backends import MAX_INTERMEDIATE_ROWS, MAX_RETURNED_CELLS, BackendRefused
from gnd.extensions import DOMAIN_ROW_LIMIT
from gnd.terms import analyze_term, term_variables

BACKEND = "duckdb"
_TYPES = HEAD_TYPES
_MIN_INT = MIN_INT
_MAX_INT = MAX_INT
# Each exact predicate repeats prior width guards. Bound optional SQL pruning
# independently of where length; all filters still run in order below.
_MAX_SQL_PRUNING_COMPARISONS = 8


def _refuse(reason):
    raise BackendRefused(BACKEND, reason)


def _cell(value, primitive):
    return cell_reason(value, primitive) is None


def _variable(term):
    return term[1:] if isinstance(term, str) and term.startswith("$") and len(term) > 1 else None


def _column(index):
    return f"c{index}"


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


@dataclass(frozen=True)
class _Query:
    sql: str
    parameters: tuple
    count_sql: str
    count_parameters: tuple


@dataclass(frozen=True)
class _AggregateQuery(_Query):
    names: tuple
    primitives: tuple
    group: tuple
    value: str
    result: str
    function: str
    domain_sql: str | None


@dataclass(frozen=True)
class _TermQuery(_Query):
    names: tuple
    primitives: tuple


class DuckDBAdapter:
    """Qualified snapshot adapter. Importing this module never opens DuckDB."""

    snapshot_session = True
    supports_exact_primitives = True

    def runtime_available(self):
        try:
            import duckdb
        except ImportError:
            return False
        return duckdb.__version__ == "1.5.5"

    def supports_plan(self, plan):
        """Validate every selected clause before any candidate SQL executes."""
        from gnd.derivation_backend_duckdb_recursive import qualified_shape

        try:
            if plan.requested is not None:
                component_heads = tuple(
                    head for component in plan.components for head in component.heads
                )
                if (len(set(plan.heads)) != len(plan.heads)
                        or len(component_heads) != len(plan.heads)
                        or set(component_heads) != set(plan.heads)):
                    return False
            if not isinstance(plan.roles, dict) or any(
                name not in plan.roles
                or not isinstance(plan.roles[name], tuple)
                or not plan.roles[name]
                or any(
                    not isinstance(role, tuple) or len(role) != 2
                    or type(role[0]) is not str or type(role[1]) is not str
                    or role[1] not in _TYPES
                    for role in plan.roles[name]
                )
                or len({role[0] for role in plan.roles[name]}) != len(plan.roles[name])
                for name in plan.heads
            ):
                return False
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
            for component in plan.components:
                if len(component.heads) != 1 or not component.clauses:
                    return False
                head = component.heads[0]
                if plan.requested is not None and any(
                    clause.head != head for clause in component.clauses
                ):
                    return False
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

    def supports(self, kind, clause):
        if kind not in {"positive", "negation", "filter", "aggregate", "recursive"}:
            return False
        rule = clause.rule
        if not isinstance(rule, dict) or not isinstance(rule.get("body"), list) or not rule["body"]:
            return False
        if any(key not in {"body", "negate", "where", "head", "aggregate"} for key in rule):
            return False
        if "aggregate" in rule:
            aggregate = rule["aggregate"]
            if (not isinstance(aggregate, dict)
                    or set(aggregate) - {"fn", "of", "over", "as", "domain"}
                    or aggregate.get("fn") not in {"count", "sum", "min", "max", "avg"}
                    or not isinstance(aggregate.get("over"), list)
                    or not aggregate["over"]):
                return False
        if not isinstance(rule.get("negate", []), list) or not isinstance(rule.get("where", []), list):
            return False
        for item in rule.get("where", ()):
            if (not isinstance(item, dict) or set(item) != {"left", "operator", "right"}
                    or item["operator"] not in {"=", "!=", "<", "<=", ">", ">="}):
                return False
        return True

    def prepare(self, base, derived):
        if not self.runtime_available():
            raise BackendRefused("duckdb", "missing-runtime")
        return _Session(base, derived)


class _Session:
    def __init__(self, base, derived):
        import duckdb

        self.base = base
        self.connection = duckdb.connect(":memory:", config={
            "enable_external_access": "false",
            "autoload_known_extensions": "false",
            "autoinstall_known_extensions": "false",
            "threads": "1",
            "memory_limit": "256MB",
            "max_temp_directory_size": "0B",
        })
        self.roles = {}
        self._derived_tables = []
        self.loaded_rows = 0
        self.load_batches = 0
        try:
            for position, (name, relation) in enumerate(base.items()):
                if name in derived:
                    continue
                roles = relation.roles
                if not relation.covered or not isinstance(roles, tuple) or not roles or any(
                    primitive not in STORED_TYPES for _role, primitive in roles
                ):
                    continue
                table = f"t{position}"
                self.roles[name] = (table, roles)
                fields = ", ".join(
                    f"{_column(index)} {_TYPES[primitive]}"
                    for index, (_role, primitive) in enumerate(roles)
                )
                self.connection.execute(f"CREATE TABLE {table} ({fields})")
                rows = []
                for row in relation.rows:
                    if not isinstance(row, tuple) or len(row) != len(roles):
                        _refuse("unsupported-feature")
                    for value, (_role, primitive) in zip(row, roles, strict=True):
                        reason = cell_reason(value, primitive)
                        if reason is not None:
                            _refuse(reason)
                    rows.append(row)
                    if len(rows) == 10000:
                        self._insert_chunk(table, roles, rows)
                        rows.clear()
                if rows:
                    self._insert_chunk(table, roles, rows)
                if relation.rows:
                    self.load_batches += 1
        except BaseException:
            self.close()
            raise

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

    def close(self):
        connection = self.connection
        self.connection = None
        if connection is not None:
            connection.close()

    def reset(self):
        for name, table in reversed(self._derived_tables):
            self.connection.execute(f"DROP TABLE {table}")
            del self.roles[name]
        self._derived_tables.clear()

    def _relation(self, name):
        if name not in self.roles:
            _refuse("unsupported-feature")
        return self.roles[name]

    def _compile_clause(self, clause, head_roles):
        rule = clause.rule
        body = rule["body"]
        variables = {}
        variable_types = {}
        predicates = []
        parameters = []
        sources = []

        def bind(atom, alias, *, negative=False):
            table, roles = self._relation(atom["fact_type"])
            mapping = {role: index for index, (role, _type) in enumerate(roles)}
            local = []
            if not isinstance(atom.get("bind"), dict) or not set(atom["bind"]) <= set(mapping):
                _refuse("unsupported-feature")
            for role, term in atom["bind"].items():
                index = mapping[role]
                primitive = roles[index][1]
                expression = f"{alias}.{_column(index)}"
                if primitive == "String":
                    expression += ' COLLATE "binary"'
                variable = _variable(term)
                if variable is None:
                    if not _cell(term, primitive):
                        _refuse("unsupported-feature")
                    local.append(f"{expression} = ?")
                    parameters.append(term)
                elif variable in variables:
                    if variable_types[variable] != primitive:
                        _refuse("unsupported-feature")
                    local.append(f"{expression} = {variables[variable]}")
                elif negative:
                    _refuse("unsupported-feature")
                else:
                    variables[variable] = expression
                    variable_types[variable] = primitive
            return table, local

        for index, atom in enumerate(body):
            if not isinstance(atom, dict) or "fact_type" not in atom:
                _refuse("unsupported-feature")
            alias = f"a{index}"
            table, conditions = bind(atom, alias)
            sources.append(f"{table} AS {alias}")
            predicates.extend(conditions)

        for index, atom in enumerate(rule.get("negate", ())):
            if not isinstance(atom, dict) or "fact_type" not in atom:
                _refuse("unsupported-feature")
            alias = f"n{index}"
            table, conditions = bind(atom, alias, negative=True)
            predicate = " AND ".join(conditions) if conditions else "TRUE"
            predicates.append(f"NOT EXISTS (SELECT 1 FROM {table} AS {alias} WHERE {predicate})")

        if "aggregate" in rule:
            return self._compile_aggregate(
                rule, head_roles, variables, variable_types, predicates,
                parameters, sources,
            )
        if not isinstance(rule.get("head"), dict):
            _refuse("unsupported-feature")
        if (any(isinstance(term, dict) for term in rule["head"].values())
                or any(isinstance(item.get(side), dict)
                       or type(item.get(side)) is bool
                       or variable_types.get(_variable(item.get(side)))
                       in {"Boolean", "Decimal", "Rational"}
                       for item in rule.get("where", ())
                       for side in ("left", "right"))):
            return self._compile_terms(
                rule, head_roles, variables, variable_types, predicates,
                parameters, sources,
            )

        for comparison in rule.get("where", ()):
            left, right, operator = (
                comparison["left"], comparison["right"], comparison["operator"]
            )
            if operator not in {"=", "!=", "<", "<=", ">", ">="}:
                _refuse("unsupported-feature")
            expressions = []
            primitives = []
            for term in (left, right):
                variable = _variable(term)
                if variable is not None:
                    if variable not in variables:
                        _refuse("unsupported-feature")
                    primitive = variable_types[variable]
                    expressions.append(variables[variable])
                elif type(term) is int and _MIN_INT <= term <= _MAX_INT:
                    primitive = "Integer"
                    expressions.append("?")
                    parameters.append(term)
                elif type(term) is str and _cell(term, "String"):
                    primitive = "String"
                    expressions.append('? COLLATE "binary"')
                    parameters.append(term)
                else:
                    _refuse("unsupported-feature")
                primitives.append(primitive)
            if (primitives[0] != primitives[1]
                    or primitives[0] not in {"Integer", "String"}
                    or (primitives[0] == "String" and operator not in {"=", "!="})):
                _refuse("unsupported-feature")
            predicates.append(f"{expressions[0]} {operator} {expressions[1]}")

        projection = []
        head = rule.get("head")
        if not isinstance(head, dict) or set(head) != {role for role, _type in head_roles}:
            _refuse("unsupported-feature")
        for role, primitive in head_roles:
            term = head[role]
            if primitive == "Float":
                _refuse("unsupported-feature")
            variable = _variable(term)
            if variable is not None:
                if variable not in variables or variable_types[variable] != primitive:
                    _refuse("unsupported-feature")
                projection.append(variables[variable])
            else:
                if not _cell(term, primitive):
                    _refuse("unsupported-feature")
                projection.append("?")
                parameters.append(term)

        from_sql = " CROSS JOIN ".join(sources)
        where_sql = " WHERE " + " AND ".join(predicates) if predicates else ""
        raw = f"SELECT {', '.join(projection)} FROM {from_sql}{where_sql}"
        count = f"SELECT COUNT(*) FROM (SELECT 1 FROM {from_sql}{where_sql} LIMIT {MAX_INTERMEDIATE_ROWS + 1})"
        # Projection parameters follow WHERE parameters in the compiled SQL.
        projection_count = sum(expr == "?" for expr in projection)
        query_parameters = tuple(parameters[-projection_count:] + parameters[:-projection_count]) if projection_count else tuple(parameters)
        count_parameters = tuple(parameters[:-projection_count]) if projection_count else tuple(parameters)
        return _Query(raw, query_parameters, count, count_parameters)

    @staticmethod
    def _check_typed_projection(rule, head_roles, variable_types,
                                *, average_integer_result=None):
        for role, primitive in head_roles:
            term = rule["head"][role]
            analysis = analyze_term(term, variable_types)
            legacy_average = (
                average_integer_result is not None
                and term == "$" + average_integer_result
                and primitive in {"Integer", "Rational"}
            )
            if analysis.issue is not None or (
                analysis.primitive != primitive and not legacy_average
            ):
                _refuse("unsupported-feature")

    @staticmethod
    def _check_typed_comparisons(rule, variable_types):
        for comparison in rule.get("where", ()):
            primitives = []
            for side in ("left", "right"):
                analysis = analyze_term(comparison[side], variable_types)
                if analysis.issue is not None or analysis.primitive is None:
                    _refuse("unsupported-feature")
                primitives.append(analysis.primitive)
            pair = set(primitives)
            if ("Float" in pair
                    or len(pair) > 1 and not pair <= {"Integer", "Number"}
                    or pair & {"Boolean", "String"}
                    and comparison["operator"] not in {"=", "!="}):
                _refuse("unsupported-feature")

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
        self._check_typed_projection(rule, head_roles, variable_types)
        self._check_typed_comparisons(rule, variable_types)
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

    def _compile_aggregate(self, rule, head_roles, variables, variable_types,
                           predicates, parameters, sources):
        aggregate = rule["aggregate"]
        value = _variable(aggregate.get("of"))
        result = _variable(aggregate.get("as"))
        over = tuple(_variable(item) for item in aggregate["over"])
        head = rule.get("head")
        if (not isinstance(head, dict) or not allowed_projection(rule, head_roles)
                or value not in variables or result is None
                or any(name not in variables for name in over)
                or len(set(over)) != len(over)
                or result in variables):
            _refuse("unsupported-feature")
        group = tuple(sorted({
            name for term in head.values() for name in term_variables(term)
            if name != result
        }))
        if any(name not in variables for name in group):
            _refuse("unsupported-feature")
        projected_names = set(group) | {result}
        if any(name not in projected_names
               for term in head.values() for name in term_variables(term)):
            _refuse("unsupported-feature")
        if any(name not in projected_names
               for comparison in rule.get("where", ())
               for side in ("left", "right")
               for name in term_variables(comparison[side])):
            _refuse("unsupported-feature")
        function = aggregate["fn"]
        value_type = variable_types[value]
        if function != "count" and value_type not in {"Integer", "Decimal", "Rational"}:
            _refuse("unsupported-feature")
        result_type = (
            "Integer" if function == "count" else
            "Number" if function == "avg" and value_type == "Integer" else
            "Rational" if function == "avg" else value_type
        )
        post_types = {**{name: variable_types[name] for name in group},
                      result: result_type}
        self._check_typed_projection(
            rule, head_roles, post_types,
            average_integer_result=result if function == "avg"
            and value_type == "Integer" else None,
        )
        self._check_typed_comparisons(rule, post_types)
        names = tuple(dict.fromkeys((*group, *over, value)))
        select = ", ".join(f"{variables[name]} AS {_column(index)}"
                           for index, name in enumerate(names))
        from_sql = " CROSS JOIN ".join(sources)
        where_sql = " WHERE " + " AND ".join(predicates) if predicates else ""
        sql = f"SELECT DISTINCT {select} FROM {from_sql}{where_sql}"
        count = (f"SELECT COUNT(*) FROM (SELECT 1 FROM {from_sql}{where_sql} "
                 f"LIMIT {MAX_INTERMEDIATE_ROWS + 1})")
        domain_sql = None
        if "domain" in aggregate:
            domain = aggregate["domain"]
            if (aggregate["fn"] != "count" or not group or not isinstance(domain, dict)
                    or not isinstance(domain.get("bind"), dict)
                    or set(domain) != {"fact_type", "bind"}):
                _refuse("unsupported-feature")
            table, roles = self._relation(domain["fact_type"])
            mapping = {role: index for index, (role, _primitive) in enumerate(roles)}
            bindings = domain["bind"]
            if (not set(bindings) <= set(mapping)
                    or any(type(term) is not str for term in bindings.values())
                    or set(bindings.values()) != {"$" + name for name in group}
                    or len(bindings) != len(group)):
                _refuse("unsupported-feature")
            columns = []
            for index, name in enumerate(group):
                role = next(role for role, term in bindings.items() if term == "$" + name)
                if roles[mapping[role]][1] != variable_types[name]:
                    _refuse("unsupported-feature")
                columns.append(f"{_column(mapping[role])} AS {_column(index)}")
            domain_sql = f"SELECT DISTINCT {', '.join(columns)} FROM {table}"
        return _AggregateQuery(
            sql, tuple(parameters), count, tuple(parameters), names,
            tuple(variable_types[name] for name in names), group, value,
            result, aggregate["fn"], domain_sql,
        )

    def _aggregate_rows(self, query, rule, roles, candidate_count):
        if query.domain_sql is not None:
            if candidate_count > DOMAIN_ROW_LIMIT:
                return [], "aggregate:domain-row-limit"
            table = self._relation(rule["aggregate"]["domain"]["fact_type"])[0]
            domain_count = self.connection.execute(
                f"SELECT COUNT(*) FROM (SELECT 1 FROM {table} LIMIT {DOMAIN_ROW_LIMIT + 1})"
            ).fetchone()[0]
            if domain_count > DOMAIN_ROW_LIMIT:
                return [], "aggregate:domain-row-limit"
        elif (query.function != "count"
              and query.primitives[query.names.index(query.value)] in {"Decimal", "Rational"}
              and candidate_count > DOMAIN_ROW_LIMIT):
            return [], "aggregate:contribution-limit"
        grouped = {}
        group_width = len(query.group)
        if query.domain_sql is not None:
            for row in self.connection.execute(query.domain_sql).fetchall():
                grouped[tuple(row)] = []
        for row in self.connection.execute(query.sql, list(query.parameters)).fetchall():
            key = tuple(row[:group_width])
            if query.domain_sql is None or key in grouped:
                grouped.setdefault(key, []).append(row)
        rows = []
        for key in sorted(grouped):
            members = grouped[key]
            position = query.names.index(query.value)
            decoded = [decode(row[position], query.primitives[position])
                       for row in members]
            value, failure = native_fold(
                self.connection, query.function, query.primitives[position], decoded
            )
            if failure in {"unsupported-precision", "unsupported-feature", "malformed-result"}:
                _refuse(failure)
            if failure is not None:
                return [], failure
            binding = {
                name: decode(raw, query.primitives[query.names.index(name)])
                for name, raw in zip(query.group, key, strict=True)
            }
            binding[query.result] = value
            projected, failure = project(rule, roles, binding)
            if failure in {"unsupported-precision", "unsupported-feature"}:
                _refuse(failure)
            if failure is not None:
                return [], failure
            if projected is not None:
                rows.append(projected)
        return list(dict.fromkeys(rows)), None

    def _collect_head(self, table, roles, max_rows, produced):
        cursor = self.connection.execute(
            f"SELECT DISTINCT * FROM {table} LIMIT {max_rows + 1}"
        )
        used_cells = sum(len(row) for group in produced.values() for row in group)
        cell_rows = (MAX_RETURNED_CELLS - used_cells) // len(roles)
        rows = cursor.fetchmany(min(max_rows, cell_rows) + 1)
        if len(rows) > cell_rows:
            _refuse("resource-limit")
        for row in rows:
            if len(row) != len(roles) or any(
                not _cell(value, primitive)
                for value, (_role, primitive) in zip(row, roles, strict=True)
            ):
                _refuse("malformed-result")
        return [list(row) for row in rows]

    def _collect_requested(self, table, roles, remaining):
        rows = self.connection.execute(
            f"SELECT DISTINCT * FROM {table} LIMIT {remaining + 1}"
        ).fetchmany(remaining + 1)
        if len(rows) > remaining:
            return [], True
        for row in rows:
            if len(row) != len(roles) or any(
                not _cell(value, primitive)
                for value, (_role, primitive) in zip(row, roles, strict=True)
            ):
                _refuse("malformed-result")
        return [list(row) for row in rows], False

    def run(self, plan, max_rows):
        if type(max_rows) is not int or max_rows < 0 or max_rows > 10_000:
            _refuse("resource-limit")
        requested = plan.requested
        if requested is not None and (
            type(requested) is not tuple or not requested
            or any(type(head) is not str or head not in plan.heads for head in requested)
            or len(set(requested)) != len(requested)
        ):
            _refuse("unsupported-feature")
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
                if requested is None:
                    produced[head] = []
                continue
            if any("recursive" in clause.kinds for clause in component.clauses):
                from gnd.derivation_backend_duckdb_recursive import execute_recursive

                table, work = execute_recursive(
                    self, component, roles, work, _TYPES, _column
                )
                self._derived_tables.append((head, table))
                if requested is None:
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
                    if requested is None:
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
            if requested is None:
                produced[head] = self._collect_head(table, roles, max_rows, produced)
        if requested is not None:
            remaining = max_rows
            used_cells = 0
            overflow = []
            for head in requested:
                if head in unavailable:
                    produced[head] = []
                    continue
                table, roles = self.roles[head]
                rows, exceeded = self._collect_requested(table, roles, remaining)
                if exceeded:
                    overflow.append(head)
                else:
                    used_cells += len(rows) * len(roles)
                    if used_cells > MAX_RETURNED_CELLS:
                        _refuse("resource-limit")
                    remaining -= len(rows)
                produced[head] = rows
            return {"relations": produced, "intermediate_rows": work,
                    "unavailable": {head: unavailable[head] for head in requested
                                    if head in unavailable}, "overflow": overflow}
        return {"relations": produced, "intermediate_rows": work,
                "unavailable": unavailable}
