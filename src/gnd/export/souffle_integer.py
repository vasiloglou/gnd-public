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


def filter_shape_supported(clause, roles=None):
    """Check operand and operator forms before input or join work is charged.

    With roles, also check the body's actual primitive bindings. Native range
    propagation remains in IntegerFilters.compile and retains its work budget.
    """
    types = {}
    if roles is not None:
        bindings = defaultdict(set)
        for atom in clause.get("body", ()):
            for role, value in atom["bind"].items():
                name = variable_name(value)
                if name:
                    bindings[name].add(dict(roles[atom["fact_type"]])[role])
        types = {name: next(iter(kinds)) for name, kinds in bindings.items()
                 if len(kinds) == 1}

    def operand_supported(value):
        if variable_name(value):
            return roles is None or types.get(variable_name(value)) == "Integer"
        if isinstance(value, int) and not isinstance(value, bool):
            return MIN_INTEGER <= value <= MAX_INTEGER
        if not is_function_term(value) or value["fn"] not in {"add", "sub", "abs", "neg"}:
            return False
        expected = 2 if value["fn"] in {"add", "sub"} else 1
        return (type(value["args"]) is list and len(value["args"]) == expected
                and all(operand_supported(arg) for arg in value["args"]))

    def constant_interval(value):
        if isinstance(value, int) and not isinstance(value, bool):
            return (int(value), int(value))
        if not is_function_term(value):
            return None
        bounds = [constant_interval(arg) for arg in value["args"]]
        if any(bound is False for bound in bounds):
            return False
        if any(bound is None for bound in bounds):
            return None
        left = bounds[0]
        if value["fn"] == "add":
            right = bounds[1]
            result = (left[0] + right[0], left[1] + right[1])
        elif value["fn"] == "sub":
            right = bounds[1]
            result = (left[0] - right[1], left[1] - right[0])
        elif value["fn"] == "neg":
            result = (-left[1], -left[0])
        else:
            result = (0 if left[0] <= 0 <= left[1] else min(map(abs, left)),
                      max(map(abs, left)))
        return result if MIN_INTEGER <= result[0] and result[1] <= MAX_INTEGER else False

    for comparison in clause.get("where", ()):
        if comparison["operator"] not in {"=", "!=", "<", "<=", ">", ">="}:
            return False
        for value in (comparison["left"], comparison["right"]):
            if not operand_supported(value):
                return False
            interval = constant_interval(value)
            if interval is False:
                return False
            if roles is not None:
                analysis = analyze_term(value, types)
                if analysis.issue or analysis.primitive != "Integer":
                    return False
    return True


class IntegerFilters:
    """Propagate closed column ranges, then emit linear-size numeric expressions."""

    def __init__(self, model, roles, rows, remaining):
        self.visits = 0
        self.remaining = remaining
        self.roles = {fid: dict(columns) for fid, columns in roles.items()}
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
                        for source in sources[term]:
                            self.charge()
                            successors[source].add(target)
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
        columns = defaultdict(list)
        for atom in clause["body"]:
            for role, term in atom["bind"].items():
                self.charge()
                if variable_name(term):
                    columns[term].append((atom["fact_type"], role))
        return columns

    def compile(self, clause, variables):
        sources = self.bindings(clause)
        types = {}
        intervals = {}
        for variable, columns in sources.items():
            kinds = set()
            interval = None
            for fid, role in columns:
                self.charge()
                kinds.add(self.roles[fid][role])
                candidate = self.bounds.get((fid, role))
                if candidate:
                    interval = candidate if interval is None else (
                        min(interval[0], candidate[0]), max(interval[1], candidate[1])
                    )
            if len(kinds) == 1:
                types[variable_name(variable)] = kinds.pop()
            intervals[variable] = interval or (0, 0)
        statements = []
        symbols = {}

        def assign(expression):
            name = f"N{len(statements)}"
            statements.append(f"{name} = {expression}")
            return name

        def operand(term):
            self.charge()
            cost = 1
            if variable_name(term):
                lo, hi = intervals[term]
                if term not in symbols:
                    token = variables[term]
                    symbols[term] = assign(f"to_number(substr({token}, 2, strlen({token}) - 4))")
                name = symbols[term]
            elif type(term) is int:
                lo = hi = term
                name = str(term)
            elif is_function_term(term) and term["fn"] in {"add", "sub", "abs", "neg"}:
                fn = term["fn"]
                left, a, b, left_cost = operand(term["args"][0])
                # Native optimizer rewrites nested arithmetic under interacting
                # bounds. Bound expansion at every emitted operation.
                cost += 2 * left_cost
                if fn in {"add", "sub"}:
                    right, c, d, right_cost = operand(term["args"][1])
                    cost += 2 * right_cost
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
                    if a >= 0:
                        name = left
                        cost = left_cost
                    elif b <= 0:
                        name = assign(f"(0 - {left})")
                    else:
                        # Native alias expansion duplicates a mixed-sign operand.
                        # Account conservatively for expansion in the optimizer too.
                        cost = 1 + 4 * left_cost
                        name = assign(f"max({left}, (0 - {left}))")
            else:
                raise UnsupportedInteger
            if lo < MIN_INTEGER or hi > MAX_INTEGER:
                raise UnsupportedInteger
            self.charge(cost)
            return name, lo, hi, cost

        # Semi-naive evaluation may specialize a recursive rule for each body
        # occurrence. The body length bounds that multiplicity without an SCC pass.
        rule_copies = len(clause["body"])
        expanded_clause_size = 0
        for comparison in clause["where"]:
            operator = comparison["operator"]
            if operator not in {"=", "!=", "<", "<=", ">", ">="}:
                raise UnsupportedInteger
            names = []
            comparison_size = 1
            for term in (comparison["left"], comparison["right"]):
                analysis = analyze_term(term, types)
                self.charge(analysis.nodes)
                if analysis.issue or analysis.primitive != "Integer":
                    raise UnsupportedInteger
                name, _, _, size = operand(term)
                names.append(name)
                comparison_size += size
            # Soufflé equality is unification and may create a cyclic alias
            # when one side is computed from the other. Both sides are numbers.
            operators = ("<=", ">=") if operator == "=" else (operator,)
            # Bound interactions between expanded constraints. Pay the increment
            # of the square at each step so a large clause is refused early.
            added = len(operators) * comparison_size
            self.charge(rule_copies * added * (2 * expanded_clause_size + added))
            expanded_clause_size += added
            statements.extend(f"{names[0]} {op} {names[1]}" for op in operators)
        return statements
