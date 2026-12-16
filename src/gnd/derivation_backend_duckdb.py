"""Private DuckDB SQL implementation for the bounded nonrecursive derivation fragment."""
from __future__ import annotations

from dataclasses import dataclass

from gnd.derivation_backends import MAX_INTERMEDIATE_ROWS, MAX_RETURNED_CELLS, BackendRefused

BACKEND = "duckdb"
_TYPES = {"String": "VARCHAR", "Boolean": "BOOLEAN", "Integer": "BIGINT"}
_MIN_INT = -(1 << 63)
_MAX_INT = (1 << 63) - 1


def _refuse(reason):
    raise BackendRefused(BACKEND, reason)


def _cell(value, primitive):
    if primitive == "String":
        return type(value) is str and "\x00" not in value
    if primitive == "Boolean":
        return type(value) is bool
    if primitive == "Integer":
        return type(value) is int and _MIN_INT <= value <= _MAX_INT
    return False


def _variable(term):
    return term[1:] if isinstance(term, str) and term.startswith("$") and len(term) > 1 else None


def _column(index):
    return f"c{index}"


@dataclass(frozen=True)
class _Query:
    sql: str
    parameters: tuple
    count_sql: str
    count_parameters: tuple


class DuckDBAdapter:
    """Explicitly injected adapter. Importing this module never opens DuckDB."""

    snapshot_session = True

    def runtime_available(self):
        try:
            import duckdb  # noqa: F401 -- optional runtime probe
        except ImportError:
            return False
        return True

    def supports(self, kind, clause):
        if kind not in {"positive", "negation", "filter"}:
            return False
        rule = clause.rule
        if not isinstance(rule, dict) or not isinstance(rule.get("body"), list) or not rule["body"]:
            return False
        if "aggregate" in rule or any(key not in {"body", "negate", "where", "head"} for key in rule):
            return False
        if not isinstance(rule.get("negate", []), list) or not isinstance(rule.get("where", []), list):
            return False
        for item in rule.get("where", ()):
            if (not isinstance(item, dict) or set(item) != {"left", "operator", "right"}
                    or item["operator"] not in {"=", "!=", "<", "<=", ">", ">="}):
                return False
        return True

    def prepare(self, base, derived):
        return _Session(base, derived)


class _Session:
    def __init__(self, base, derived):
        import duckdb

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
                    primitive not in _TYPES for _role, primitive in roles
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
                    if not isinstance(row, tuple) or len(row) != len(roles) or any(
                        not _cell(value, primitive)
                        for value, (_role, primitive) in zip(row, roles, strict=True)
                    ):
                        _refuse("unsupported-feature")
                    rows.append(row)
                    if self.loaded_rows + len(rows) > MAX_INTERMEDIATE_ROWS:
                        _refuse("resource-limit")
                if rows:
                    placeholders = ", ".join("?" for _ in roles)
                    self.connection.executemany(
                        f"INSERT INTO {table} VALUES ({placeholders})", rows
                    )
                    self.loaded_rows += len(rows)
                    self.load_batches += 1
        except BaseException:
            self.close()
            raise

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

        for comparison in rule.get("where", ()):
            left, right, operator = (
                comparison["left"], comparison["right"], comparison["operator"]
            )
            if operator not in {"=", "!=", "<", "<=", ">", ">="}:
                _refuse("unsupported-feature")
            expressions = []
            for term in (left, right):
                variable = _variable(term)
                if variable is not None:
                    if variable not in variables or variable_types[variable] != "Integer":
                        _refuse("unsupported-feature")
                    expressions.append(variables[variable])
                elif type(term) is int and _MIN_INT <= term <= _MAX_INT:
                    expressions.append("?")
                    parameters.append(term)
                else:
                    _refuse("unsupported-feature")
            predicates.append(f"{expressions[0]} {operator} {expressions[1]}")

        projection = []
        head = rule.get("head")
        if not isinstance(head, dict) or set(head) != {role for role, _type in head_roles}:
            _refuse("unsupported-feature")
        for role, primitive in head_roles:
            term = head[role]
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

    def run(self, plan, max_rows):
        if type(max_rows) is not int or max_rows < 0 or max_rows > 10_000:
            _refuse("resource-limit")
        produced = {}
        work = 0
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
            queries = [self._compile_clause(clause, roles) for clause in component.clauses]
            for query in queries:
                count = self.connection.execute(
                    query.count_sql, list(query.count_parameters)
                ).fetchone()[0]
                work += count
                if work > MAX_INTERMEDIATE_ROWS:
                    _refuse("resource-limit")
            clauses = []
            params = []
            for query in queries:
                clauses.append(query.sql)
                params.extend(query.parameters)
            union = " UNION ".join(clauses)
            fields = ", ".join(
                f"{_column(index)} {_TYPES[primitive]}"
                for index, (_role, primitive) in enumerate(roles)
            )
            table = f"d{len(self.roles)}"
            self.connection.execute(f"CREATE TEMP TABLE {table} ({fields})")
            self.roles[head] = (table, roles)
            self._derived_tables.append((head, table))
            self.connection.execute(
                f"INSERT INTO {table} SELECT DISTINCT * FROM ({union})", params
            )
            cursor = self.connection.execute(
                f"SELECT * FROM {table} LIMIT {max_rows + 1}"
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
            produced[head] = [list(row) for row in rows]
            if sum(len(row) for rows in produced.values() for row in rows) > MAX_RETURNED_CELLS:
                _refuse("resource-limit")
        return {"relations": produced, "intermediate_rows": work}
