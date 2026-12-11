"""Compile Integer predicates against closed, token-encoded Soufflé relations."""

from collections import defaultdict, deque

from gnd.model import iter_derivation_clauses
from gnd.model_index import ModelIndex
from gnd.terms import analyze_term, is_function_term, variable_name

MIN_INTEGER = -(1 << 63)
MAX_INTEGER = (1 << 63) - 1


class UnsupportedInteger(ValueError):
    """A valid comparison outside the representable fragment."""


class WorkLimit(ValueError):
    """Integer-filter compilation exhausted the existing emission budget."""


class IntegerFilters:
    """Propagate closed column ranges, then emit linear-size numeric expressions."""

    def __init__(self, model, roles, rows, remaining):
        self.visits = 0
        self.remaining = remaining
        self.roles = roles
        self.bounds = {}
        successors = defaultdict(set)
        for fid, values in rows.items():
            for row in values:
                for role, value in row.items():
                    self.charge()
                    if type(value) is int:
                        self.extend((fid, role), (value, value))

        for fact in ModelIndex.for_model(model).iter_fact_types_shared():
            for clause in iter_derivation_clauses(fact.get("derivation_rule")):
                sources = self.bindings(clause)
                aggregate = clause.get("aggregate")
                for role, term in clause["head"].items():
                    self.charge()
                    target = (fact["id"], role)
                    if aggregate and term == aggregate["as"]:
                        self.extend(target, (0, MAX_INTEGER))
                    elif type(term) is int:
                        self.extend(target, (term, term))
                    elif variable_name(term):
                        # Any positive occurrence bounds the value of a joined variable.
                        successors[sources[term]].add(target)
        pending = deque(self.bounds)
        queued = set(pending)
        while pending:
            source = pending.popleft()
            queued.remove(source)
            for target in sorted(successors.get(source, ())):
                self.charge()
                if self.extend(target, self.bounds[source]) and target not in queued:
                    queued.add(target)
                    pending.append(target)

    def charge(self, units=1):
        self.visits += units
        if self.visits > self.remaining:
            raise WorkLimit

    def extend(self, column, interval):
        old = self.bounds.get(column)
        new = interval if old is None else (min(old[0], interval[0]), max(old[1], interval[1]))
        self.bounds[column] = new
        return new != old

    def bindings(self, clause):
        columns = {}
        for atom in clause["body"]:
            for role, term in atom["bind"].items():
                self.charge()
                if variable_name(term):
                    columns.setdefault(term, (atom["fact_type"], role))
        return columns

    def compile(self, clause, variables):
        sources = self.bindings(clause)
        role_types = {fid: dict(self.roles[fid]) for fid, _ in set(sources.values())}
        types = {variable_name(v): role_types[fid][role] for v, (fid, role) in sources.items()}
        statements = []
        symbols = {}

        def assign(expression):
            name = f"N{len(statements)}"
            statements.append(f"{name} = {expression}")
            return name

        def operand(term):
            self.charge()
            if variable_name(term):
                column = sources[term]
                # With no seed or producing count, this column's relation is empty.
                lo, hi = self.bounds.get(column, (0, 0))
                if term not in symbols:
                    token = variables[term]
                    symbols[term] = assign(f"to_number(substr({token}, 2, strlen({token}) - 4))")
                name = symbols[term]
            elif type(term) is int:
                lo = hi = term
                name = str(term)
            elif is_function_term(term) and term["fn"] in {"add", "sub", "abs", "neg"}:
                fn = term["fn"]
                left, a, b = operand(term["args"][0])
                if fn in {"add", "sub"}:
                    right, c, d = operand(term["args"][1])
                    if fn == "add":
                        lo, hi = a + c, b + d
                        name = assign(f"({left} + {right})")
                    else:
                        lo, hi = a - d, b - c
                        name = assign(f"({left} - {right})")
                elif fn == "neg":
                    lo, hi = -b, -a
                    name = assign(f"(0 - {left})")
                else:
                    lo = 0 if a <= 0 <= b else min(abs(a), abs(b))
                    hi = max(abs(a), abs(b))
                    name = assign(f"max({left}, (0 - {left}))")
            else:
                raise UnsupportedInteger
            if lo < MIN_INTEGER or hi > MAX_INTEGER:
                raise UnsupportedInteger
            return name, lo, hi

        for comparison in clause["where"]:
            operator = comparison["operator"]
            if operator not in {"=", "!=", "<", "<=", ">", ">="}:
                raise UnsupportedInteger
            names = []
            for term in (comparison["left"], comparison["right"]):
                analysis = analyze_term(term, types)
                self.charge(analysis.nodes)
                if analysis.issue or analysis.primitive != "Integer":
                    raise UnsupportedInteger
                names.append(operand(term)[0])
            statements.append(f"{names[0]} {operator} {names[1]}")
        return statements
