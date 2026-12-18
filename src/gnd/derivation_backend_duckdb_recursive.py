"""Bounded SQL fixpoint for one binary linear transitive closure."""
from __future__ import annotations

from gnd.derivation_backends import MAX_INTERMEDIATE_ROWS, BackendRefused

MAX_RECURSIVE_ITERATIONS = 1024


def _refuse(reason="unsupported-feature"):
    raise BackendRefused("duckdb", reason)


def _atom_pair(atom, roles):
    if not isinstance(atom, dict) or set(atom) != {"fact_type", "bind"}:
        return None
    bindings = atom["bind"]
    if not isinstance(bindings, dict) or set(bindings) != {name for name, _ in roles}:
        return None
    pair = tuple(bindings[name] for name, _ in roles)
    if any(type(value) is not str or not value.startswith("$") or len(value) < 2
           for value in pair):
        return None
    return pair


def qualified_shape(component, roles, base):
    """Accept only one binary linear closure over one binary asserted edge."""
    if len(component.heads) != 1 or len(component.clauses) != 2:
        return False
    head = component.heads[0]
    if len(roles) != 2 or any(primitive != "String" for _, primitive in roles):
        return False
    seeds = []
    steps = []
    for clause in component.clauses:
        rule = clause.rule
        if (clause.head != head or not isinstance(rule, dict)
                or set(rule) - {"body", "head", "where", "negate"}
                or not {"body", "head"} <= set(rule)
                or rule.get("where", []) != []
                or rule.get("negate", []) != []):
            return False
        body = rule["body"]
        if not isinstance(body, list) or not isinstance(rule["head"], dict):
            return False
        if set(rule["head"]) != {name for name, _ in roles}:
            return False
        output = tuple(rule["head"][name] for name, _ in roles)
        if any(type(value) is not str or not value.startswith("$") for value in output):
            return False
        recursive = [atom for atom in body
                     if isinstance(atom, dict) and atom.get("fact_type") == head]
        if recursive:
            if len(recursive) != 1 or len(body) != 2:
                return False
            steps.append((body, output))
        else:
            if len(body) != 1:
                return False
            seeds.append((body[0], output))
    if len(seeds) != 1 or len(steps) != 1:
        return False
    seed, output = seeds[0]
    if not isinstance(seed, dict):
        return False
    edge = seed.get("fact_type")
    edge_relation = base.get(edge)
    if (edge == head or edge_relation is None or not edge_relation.covered
            or len(edge_relation.roles) != 2
            or any(primitive != "String" for _, primitive in edge_relation.roles)):
        return False
    seed_pair = _atom_pair(seed, edge_relation.roles)
    if seed_pair != output or len(set(output)) != 2:
        return False
    body, output = steps[0]
    pairs = []
    for atom in body:
        if not isinstance(atom, dict):
            return False
        name = atom.get("fact_type")
        if name not in {edge, head}:
            return False
        pair = _atom_pair(atom, roles if name == head else edge_relation.roles)
        if pair is None:
            return False
        pairs.append((name, pair))
    self_pair = next(pair for name, pair in pairs if name == head)
    edge_pair = next(pair for name, pair in pairs if name == edge)
    left, right = output
    return (len({*self_pair, *edge_pair}) == 3 and (
        (self_pair[0] == left and self_pair[1] == edge_pair[0]
         and edge_pair[1] == right)
        or (edge_pair[0] == left and edge_pair[1] == self_pair[0]
            and self_pair[1] == right)
    ))


def execute_recursive(session, component, roles, work, sql_types, column):
    """Grow deltas in SQL and publish only after a complete fixpoint."""

    head = component.heads[0]
    if not qualified_shape(component, roles, session.base):
        _refuse()
    seed = next(clause for clause in component.clauses
                if all(atom["fact_type"] != head for atom in clause.rule["body"]))
    step = next(clause for clause in component.clauses if clause is not seed)
    position = len(session.roles)
    table = f"d{position}"
    delta = (f"r{position}a", f"r{position}b")
    fields = ", ".join(f"{column(index)} {sql_types[primitive]}"
                       for index, (_name, primitive) in enumerate(roles))
    connection = session.connection
    published = False
    created = []
    try:
        for name in (table, *delta):
            connection.execute(f"CREATE TEMP TABLE {name} ({fields})")
            created.append(name)
        seed_query = session._compile_clause(seed, roles)
        count = connection.execute(
            seed_query.count_sql, list(seed_query.count_parameters)
        ).fetchone()[0]
        work += count
        if work > MAX_INTERMEDIATE_ROWS:
            _refuse("resource-limit")
        connection.execute(
            f"INSERT INTO {table} SELECT DISTINCT * FROM ({seed_query.sql})",
            list(seed_query.parameters),
        )
        connection.execute(f"INSERT INTO {delta[0]} SELECT * FROM {table}")
        iterations = 0
        active = 0
        while connection.execute(f"SELECT 1 FROM {delta[active]} LIMIT 1").fetchone():
            session.roles[head] = (delta[active], roles)
            query = session._compile_clause(step, roles)
            count = connection.execute(
                query.count_sql, list(query.count_parameters)
            ).fetchone()[0]
            work += count
            if work > MAX_INTERMEDIATE_ROWS:
                _refuse("resource-limit")
            other = 1 - active
            connection.execute(f"DELETE FROM {delta[other]}")
            connection.execute(
                f"INSERT INTO {delta[other]} "
                f"SELECT DISTINCT * FROM ({query.sql}) EXCEPT SELECT * FROM {table}",
                list(query.parameters),
            )
            if not connection.execute(f"SELECT 1 FROM {delta[other]} LIMIT 1").fetchone():
                break
            if iterations >= MAX_RECURSIVE_ITERATIONS:
                _refuse("resource-limit")
            connection.execute(f"INSERT INTO {table} SELECT * FROM {delta[other]}")
            iterations += 1
            active = other
        session.roles[head] = (table, roles)
        published = True
        return table, work
    finally:
        if not published:
            session.roles.pop(head, None)
        for name in reversed(created):
            if not published or name != table:
                connection.execute(f"DROP TABLE {name}")
