"""Extract bounded Python source facts for a root-local GND reachability query."""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)

import ast
import builtins
from collections import Counter, defaultdict
import hashlib
from importlib.metadata import EntryPoint
import importlib.util
import importlib.machinery
import posixpath
import sysconfig
import json
from pathlib import Path
import tempfile
import tomllib


MODEL = Path(__file__).with_suffix(".orm.json")
UNKNOWN = ("unknown",)
CONTEXT_LIMIT = 1000
OUTPUT_LIMIT = 10000
ANALYSIS_ERRORS = (ValueError, TypeError, KeyError, SyntaxError, RuntimeError, OSError, ImportError, RecursionError)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def site(path, node):
    return f"{path}:{node.lineno}:{node.col_offset}-{node.end_lineno}:{node.end_col_offset}"


def relative(path):
    path = Path(path)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"expected checkout-relative path: {path}")
    return path


def sources(root, dirs):
    data = {}
    for directory in dirs:
        base = root / directory
        if not base.is_dir():
            raise ValueError(f"missing source directory: {directory}")
        for path in sorted(base.rglob("*.py")):
            if not path.resolve().is_relative_to(root):
                raise ValueError(f"source escapes checkout: {path}")
            data[path.relative_to(root)] = path.read_bytes()
    return data


def snapshot(data):
    manifest = {str(path): digest(raw) for path, raw in data.items()}
    return digest(json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def path_expr(node, env):
    if isinstance(node, ast.Name):
        return env.get(node.id, UNKNOWN)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        base = path_expr(node.left, env)
        if base[0] == "path" and isinstance(node.right, ast.Constant) and isinstance(node.right.value, str):
            joined = posixpath.normpath(posixpath.join(base[1], node.right.value))
            if not joined.startswith(("/", "../")) and joined != "..":
                return ("path", joined)
    if isinstance(node, ast.Attribute) and node.attr == "parent":
        base = path_expr(node.value, env)
        if base[0] == "path" and base[1] != ".":
            return ("path", str(Path(base[1]).parent))
    if isinstance(node, ast.Call):
        fn = node.func
        if isinstance(fn, ast.Attribute) and fn.attr == "resolve" and not node.args:
            return path_expr(fn.value, env)
        if isinstance(fn, ast.Name) and env.get(fn.id) == ("symbol", "pathlib:Path") and len(node.args) == 1:
            return path_expr(node.args[0], env)
    return UNKNOWN

def writes(suite):
    names = set()
    for stmt in suite:
        for part in ast.walk(stmt):
            if isinstance(part, ast.Name) and isinstance(part.ctx, (ast.Store, ast.Del)):
                names.add(part.id)
            elif isinstance(part, (ast.ExceptHandler, ast.FunctionDef, ast.AsyncFunctionDef,
                                   ast.ClassDef, ast.MatchAs, ast.MatchStar)) and part.name:
                names.add(part.name)
            elif isinstance(part, ast.MatchMapping) and part.rest:
                names.add(part.rest)
            elif isinstance(part, ast.alias):
                names.add(part.asname or part.name.split(".")[0])
    return names


class Index:
    def __init__(self, data, dirs):
        self.modules, self.paths, self.functions, self.classes = {}, {}, {}, {}
        self.names = defaultdict(dict)
        self.import_sites = {}
        self.cached = {}

        for path, raw in data.items():
            roots = [d for d in dirs if path.is_relative_to(d)]
            if len(roots) != 1:
                raise ValueError(f"overlapping source directories at {path}")
            parts = list(path.relative_to(roots[0]).with_suffix("").parts)
            initializer = parts[-1] == "__init__"
            if initializer:
                parts.pop()
            mod = ".".join(parts)
            if mod in self.modules:
                raise ValueError(f"ambiguous module: {path}")
            tree = ast.parse(raw, filename=str(path))
            self.modules[mod] = path, tree
            self.paths[str(path)] = mod

            names = self.names[mod]
            names["__file__"] = ("path", str(path))
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    key = f"{mod}:{node.name}"
                    if isinstance(node, ast.FunctionDef) and len(node.decorator_list) == 1:
                        deco = node.decorator_list[0]
                        direct = isinstance(deco, ast.Name) and names.get(deco.id) == ("symbol", "functools:cache")
                        qualified = (isinstance(deco, ast.Attribute) and deco.attr == "cache" and
                                     isinstance(deco.value, ast.Name) and names.get(deco.value.id) == ("module", "functools"))
                        if direct or qualified:
                            self.cached[key] = site(path, deco)
                    names[node.name] = ("definition", key)
                    table = self.classes if isinstance(node, ast.ClassDef) else self.functions
                    if key in self.classes or key in self.functions:
                        raise AnalysisLimit("ambiguous_definitions", "snapshot", f"multiple definitions of {key}")
                    table[key] = node
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            names[target.id] = path_expr(node.value, names)
                if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With,
                                     ast.AsyncWith, ast.Match)):
                    # Functions read these globals after initialization. A binding
                    # indexed before a compound statement may have been replaced.
                    names.update(dict.fromkeys(writes([node]), UNKNOWN))
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    self.bind_import(mod, node, names)
                    for alias in node.names:
                        local = alias.asname or alias.name.split(".")[0]
                        self.import_sites[mod, local] = site(path, node)

        if "functools" in self.modules:
            self.cached.clear()  # A checkout-local module can shadow the standard library.
        self.forwarders = forwarding_wrappers(self)

    def bind_import(self, mod, node, env):
        package = mod if self.modules[mod][0].stem == "__init__" else mod.rpartition(".")[0]
        if isinstance(node, ast.ImportFrom):
            prefix = importlib.util.resolve_name("." * node.level + (node.module or ""), package)
            for alias in node.names:
                env[alias.asname or alias.name] = ("symbol", f"{prefix}:{alias.name}")
        else:
            for alias in node.names:
                name = alias.asname or alias.name.split(".")[0]
                env[name] = ("module", alias.name if alias.asname else name)

    def import_chain(self, mod, name, value):
        spans = []
        seen = set()
        while (mod, name) in self.import_sites and (mod, name) not in seen and self.names[mod].get(name) == value:
            seen.add((mod, name))
            spans.append(self.import_sites[mod, name])
            if value[0] != "symbol":
                break
            mod, name = value[1].split(":", 1)
            value = self.names.get(mod, {}).get(name)
        return spans

    def positional_fields(self, key):
        """Recognize the generated positional initializer when field order is unambiguous."""
        cls = self.classes[key]
        mod = key.split(":")[0]
        names = self.names[mod]
        if cls.bases or cls.keywords or len(cls.decorator_list) != 1:
            return None

        def qualified(node):
            if isinstance(node, ast.Name):
                return self.resolve(names.get(node.id, UNKNOWN))
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                imported = names.get(node.value.id, UNKNOWN)
                if imported[0] == "module":
                    return ("symbol", imported[1] + ":" + node.attr)
            return UNKNOWN

        decorator = cls.decorator_list[0]
        if isinstance(decorator, ast.Call):
            if decorator.args or any(kw.arg != "frozen" or not isinstance(kw.value, ast.Constant)
                                     or type(kw.value.value) != bool for kw in decorator.keywords):
                return None
            decorator = decorator.func
        if qualified(decorator) != ("symbol", "dataclasses:dataclass"):
            return None
        fields = []
        for member in cls.body:
            if isinstance(member, ast.Pass) or (isinstance(member, ast.Expr) and isinstance(member.value, ast.Constant)):
                continue
            if not isinstance(member, ast.AnnAssign) or not isinstance(member.target, ast.Name) or member.value:
                return None
            annotation = member.annotation
            if isinstance(annotation, ast.Subscript):
                annotation = annotation.value
            ordinary = isinstance(annotation, ast.Name) and annotation.id not in names and annotation.id in {
                "int", "float", "str", "bool", "object", "bytes", "tuple", "dict", "list", "set"}
            if not ordinary and qualified(annotation) not in {("symbol", "typing:Callable"), ("symbol", "collections.abc:Callable")}:
                return None
            fields.append((member.target.id, site(self.modules[mod][0], member)))
        if len(dict(fields)) != len(fields):
            return None
        return fields

    def resolve(self, val, initializing=None):
        seen = set()
        while val[0] == "symbol" and val not in seen:
            seen.add(val)
            mod, name = val[1].split(":", 1)
            fallback = ("module", f"{mod}.{name}") if f"{mod}.{name}" in self.modules else val
            if initializing and mod in initializing:
                val = initializing[mod].get(name, UNKNOWN)
            else:
                val = self.names.get(mod, {}).get(name, fallback)
        # Extraction carries callable values through assignments and parameters.
        # A later rebinding of their original name cannot change their identity.
        if val[0] == "definition" and initializing is None:
            return ("symbol", val[1])
        return val


def suite_without_docstring(body):
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        if isinstance(body[0].value.value, str):
            return body[1:]
    return body


def wrapper_guard(test, keywords_name, supplied):
    if isinstance(test, ast.Constant) and (test.value is None or type(test.value) is bool):
        return bool(test.value)
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        answer = wrapper_guard(test.operand, keywords_name, supplied)
        return None if answer is None else not answer
    if (isinstance(test, ast.Call) and isinstance(test.func, ast.Attribute)
            and isinstance(test.func.value, ast.Name) and test.func.value.id == keywords_name
            and test.func.attr == "get" and not test.keywords and len(test.args) in (1, 2)
            and isinstance(test.args[0], ast.Constant) and isinstance(test.args[0].value, str)):
        default = test.args[1] if len(test.args) == 2 else ast.Constant(None)
        if isinstance(default, ast.Constant) and (default.value is None or type(default.value) is bool):
            return None if supplied is None else supplied.get(test.args[0].value, bool(default.value))
    raise ValueError("unmodeled wrapper guard")


def forwarding_paths(body, captured, args_name, kwargs_name, supplied, *, validate=False, guards=()):
    """Collect the guarded calls made by a small, side-effect-free wrapper suite."""
    for position, stmt in enumerate(body):
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.If):
            guard = wrapper_guard(stmt.test, kwargs_name, supplied)
            branches = (stmt.body, stmt.orelse) if validate or guard is None else (stmt.body if guard else stmt.orelse,)
            return [edge for branch in branches
                    for edge in forwarding_paths(branch + body[position + 1:], captured, args_name, kwargs_name,
                                                 supplied, validate=validate, guards=(*guards, stmt.test))]
        if isinstance(stmt, ast.Return):
            node = stmt.value
            if node is None or isinstance(node, ast.Constant):
                return []
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == captured
                    and len(node.args) == len(node.keywords) == 1 and isinstance(node.args[0], ast.Starred)
                    and isinstance(node.args[0].value, ast.Name) and node.args[0].value.id == args_name
                    and node.keywords[0].arg is None and isinstance(node.keywords[0].value, ast.Name)
                    and node.keywords[0].value.id == kwargs_name):
                return [(*guards, node)]
        raise ValueError("unmodeled forwarding wrapper")
    return []


def stable_binding(tree, name):
    """Return the single module-level statement that can bind a name."""
    match = None
    for stmt in tree.body:
        names = writes([stmt])
        if "*" in names:
            return None
        if name in names:
            if match is not None:
                return None
            match = stmt
    return match


def wraps_metadata(index, mod, tree, expression, captured, before):
    if ("functools" in index.modules or not isinstance(expression, ast.Call)
            or expression.keywords or len(expression.args) != 1 or not isinstance(expression.args[0], ast.Name)
            or expression.args[0].id != captured):
        return False
    callee = expression.func
    if isinstance(callee, ast.Name):
        name, expected = callee.id, ("symbol", "functools:wraps")
    elif isinstance(callee, ast.Attribute) and callee.attr == "wraps" and isinstance(callee.value, ast.Name):
        name, expected = callee.value.id, ("module", "functools")
    else:
        return False
    binding = stable_binding(tree, name)
    return (isinstance(binding, (ast.Import, ast.ImportFrom)) and binding.lineno < before
            and name != captured and index.names[mod].get(name) == expected)


def wrapper_shape(index, mod, tree, factory, application):
    names = factory.args
    parameters = names.posonlyargs + names.args
    if (factory.decorator_list or len(parameters) != 1 or names.vararg or names.kwarg or names.kwonlyargs
            or names.defaults or factory.returns or parameters[0].annotation):
        return None
    captured = parameters[0].arg
    body = suite_without_docstring(factory.body)
    if (len(body) != 2 or not isinstance(body[0], ast.FunctionDef) or not isinstance(body[1], ast.Return)
            or not isinstance(body[1].value, ast.Name) or body[1].value.id != body[0].name):
        return None
    wrapper = body[0]
    formals = wrapper.args
    if (wrapper.name == captured or wrapper.returns or not formals.vararg or not formals.kwarg
            or formals.posonlyargs or formals.args or formals.kwonlyargs
            or formals.vararg.annotation or formals.kwarg.annotation
            or captured in {formals.vararg.arg, formals.kwarg.arg}):
        return None
    decorators = wrapper.decorator_list
    if decorators and (len(decorators) != 1
                       or not wraps_metadata(index, mod, tree, decorators[0], captured, application.lineno)
                       or any(isinstance(part, ast.Name) and part.id == wrapper.name for part in ast.walk(decorators[0]))):
        return None
    body = suite_without_docstring(wrapper.body)
    if sum(isinstance(part, ast.If) for stmt in body for part in ast.walk(stmt)) > 4:
        return None
    params = captured, formals.vararg.arg, formals.kwarg.arg
    try:
        forwarding_paths(body, *params, None, validate=True)
    except ValueError:
        return None
    return body, params


def forwarding_wrappers(index):
    wrappers = {}
    for key, definition in index.functions.items():
        if not isinstance(definition, ast.FunctionDef) or len(definition.decorator_list) != 1:
            continue
        application = definition.decorator_list[0]
        if not isinstance(application, ast.Name):
            continue
        mod = key.split(":", 1)[0]
        path, tree = index.modules[mod]
        factory = stable_binding(tree, application.id)
        if not isinstance(factory, ast.FunctionDef) or factory.lineno >= definition.lineno:
            continue
        shape = wrapper_shape(index, mod, tree, factory, application)
        if shape is not None:
            wrappers[key] = path, application, *shape
    return wrappers


def missing_forwarded_arguments(definition, positional_count, provided_keywords):
    formals = definition.args
    positional = formals.posonlyargs + formals.args
    required = {param.arg for param in positional[:len(positional) - len(formals.defaults)]}
    required.update(param.arg for param, default in zip(formals.kwonlyargs, formals.kw_defaults) if default is None)
    received = {param.arg for param in positional[:positional_count]} | set(provided_keywords)
    return bool(required - received)


def forwarding_sites(wrapper, supplied):
    path, application, body, params = wrapper
    choices = forwarding_paths(body, *params, supplied)
    if not choices:
        return []
    return [site(path, part) for part in (application, *choices[0])]


ARGV_STATE = "<console argv>"
IMPORTLIB_STATE = "<literal import loader>"


def lose_argv(env):
    if ARGV_STATE in env:
        env[ARGV_STATE] = UNKNOWN


def shadow_marker(module):
    return "<literal module shadow " + module + ">"


def stale_module_arguments(env, values):
    for value in values:
        if value[0] == "module":
            env[IMPORTLIB_STATE] = UNKNOWN
        elif value[0] == "literal-module":
            env[shadow_marker(value[1])] = UNKNOWN


def frame_bindings(body, env):
    """Invalidate special facts affected by visible writes to global aliases."""
    names = writes(body)
    globals_written = {name for statement in body for part in ast.walk(statement)
                       if isinstance(part, ast.Global) for name in part.names} & names
    for name in globals_written:
        binding = env.get(name, UNKNOWN)
        if binding == ("module", "sys"):
            lose_argv(env)
            env[IMPORTLIB_STATE] = UNKNOWN
        if binding in {("module", "importlib"), ("symbol", "importlib:import_module")}:
            env[IMPORTLIB_STATE] = UNKNOWN
    if ARGV_STATE in env:
        # An unassigned local cannot read the corresponding module global.
        env.update(dict.fromkeys(names - globals_written, UNKNOWN))


def integer_literal(node):
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub)
            and isinstance(node.operand, ast.Constant) and type(node.operand.value) is int):
        return -node.operand.value
    raise ValueError("not a literal integer")


def argv_test(test, env):
    """Evaluate only direct literal comparisons of a known argument vector."""
    known = env.get(ARGV_STATE, UNKNOWN)
    if (known == UNKNOWN or not isinstance(test, ast.Compare) or len(test.ops) != 1
            or not isinstance(test.ops[0], (ast.Eq, ast.NotEq))):
        return None
    for indexed, literal in ((test.left, test.comparators[0]), (test.comparators[0], test.left)):
        attr = indexed.value if isinstance(indexed, ast.Subscript) else None
        if (not isinstance(attr, ast.Attribute) or attr.attr != "argv"
                or not isinstance(attr.value, ast.Name) or env.get(attr.value.id) != ("module", "sys")):
            continue
        index = indexed.slice
        try:
            if isinstance(index, ast.Slice):
                if not isinstance(literal, ast.List) or any(
                        not isinstance(item, ast.Constant) or not isinstance(item.value, str)
                        for item in literal.elts):
                    return None
                bounds = [integer_literal(part) if part is not None else None
                          for part in (index.lower, index.upper, index.step)]
                actual = known[1][slice(*bounds)]
                expected = tuple(item.value for item in literal.elts)
            else:
                if not isinstance(literal, ast.Constant) or not isinstance(literal.value, str):
                    return None
                actual, expected = known[1][integer_literal(index)], literal.value
        except (IndexError, ValueError):
            return None
        equal = actual == expected
        return not equal if isinstance(test.ops[0], ast.NotEq) else equal
    return None


def import_state(env):
    return {key: value for key, value in env.items() if key.startswith(("<imported ", "<literal module shadow ")) or key in {ARGV_STATE, IMPORTLIB_STATE}}


class PendingCall(Exception):
    """Suspend this analysis until the callee's import effects are available."""


class Extraction:
    def __init__(self, index, loaders):
        self.idx, self.loaders = index, loaders
        self.completed = {}
        self.active = set()
        self.contexts, self.owners = {}, {}
        self.circular = set()
        self.field_origins = {}
        self.edges = {}
        self.gaps = defaultdict(set)
        self.deferred_calls = defaultdict(set)
        self.evaluated = set()
        self.skipped = set()
        self.loop_exits = []
        self.field_calls, self.field_bindings = set(), set()
        self.conditions, self.field_conditions = [], {}

    def edge(self, owner, target, locations):
        self.edges[owner, locations[-1], target] = tuple(dict.fromkeys(self.conditions + locations))

    def gap(self, owner, location, reason):
        self.gaps[owner, location].add(reason)

    def context(self, binding, location=None):
        owner = binding[0]
        if binding not in self.contexts:
            if len(self.contexts) >= CONTEXT_LIMIT:
                raise context_limit(self.contexts, owner, location)
            node = owner if owner.endswith(":<script>") else f"@call{len(self.contexts)}"
            self.contexts[binding] = node
            self.owners[node] = owner
            if node != owner:
                # Project to a terminal definition for public queries and registry rules.
                # Only the invocation node has outgoing implementation edges.
                self.edges[node, "", owner] = ()
        return self.contexts[binding]

    def call(self, owner, env, args=(), globals_at_call=(), location=None):
        while args and args[-1] == UNKNOWN:
            args = args[:-1]
        binding = owner, args, globals_at_call, tuple(sorted(import_state(env).items()))
        node = self.context(binding, location)
        if binding in self.completed:
            env.update(self.completed[binding])
        elif binding not in self.active:
            raise PendingCall(binding)
        return node

    def execute(self, owner, env):
        binding = owner, (), (), tuple(sorted(import_state(env).items()))
        # Evaluate callees before resuming the caller at its import or call.
        # Completed summaries make a replay idempotent; the explicit stack
        # keeps the analysis depth independent of Python's recursion limit.
        stack = [binding]
        while stack:
            current = stack[-1]
            self.active.add(current)
            try:
                self.completed[current] = self.visit(current)
            except PendingCall as pending:
                stack.append(pending.args[0])
            else:
                self.active.remove(current)
                stack.pop()
        env.update(self.completed[binding])
        return self.context(binding)

    def call_globals(self, owner, mod, env):
        if not self.owners[owner].endswith((":<module>", ":<script>")):
            return self.globals_at_call
        namespace = env if self.enclosing_globals is None else self.enclosing_globals
        state = import_state(namespace)
        names = tuple(sorted((k, v) for k, v in namespace.items() if k not in state))
        return self.globals_at_call + ((mod, names),)

    def load_indexed(self, owner, mod, imported, env, loc):
        """Schedule the initializers for an import in package order."""
        suspended = self.call_globals(owner, mod, env)
        parts = imported.split(".")
        active = [namespace for namespace, _ in suspended]
        for depth in range(1, len(parts) + 1):
            origin = ".".join(parts[:depth])
            if origin not in self.idx.modules:
                continue
            marker = "<imported " + origin + ">"
            if origin in active:
                self.circular.update(active[active.index(origin):])
            elif marker not in env:
                target = self.call(origin + ":<module>", env, globals_at_call=suspended, location=loc)
                self.edge(owner, target, [loc])
            elif env.get(marker) == UNKNOWN:
                self.gap(owner, loc, "conditional import cache state")
            env[marker] = ("loaded",)

    def console_entry(self, root, loaded):
        """Give a wrapped entry its own invocation node before following its body."""
        definition = self.idx.functions[root]
        wrapper = self.idx.forwarders.get(root)
        if wrapper is None:
            return self.execute(root, loaded)
        entry = self.context((root, ("<decorated console>",), (), ()))
        self.edges.pop((entry, "", root))
        locations = forwarding_sites(wrapper, {})
        if locations:
            if missing_forwarded_arguments(definition, 0, ()):
                self.gap(entry, locations[-1], "unmodeled argument binding")
            else:
                self.edge(entry, self.execute(root, loaded), locations)
        return entry

    def analyze(self, root, argv=None, console=False):
        loaded = {} if argv is None else {ARGV_STATE: ("argv", tuple(argv))}
        initializers = []
        # A function entry presupposes import-time execution of its package and module.
        root_mod, kind = root.split(":", 1)
        parts = [] if kind == "<script>" else root_mod.split(".")
        for i in range(1, len(parts) + 1):
            mod = ".".join(parts[:i])
            if mod in self.idx.modules:
                initial = mod + ":<module>"
                # Entry selection establishes initialization even for an empty file.
                source = self.idx.modules[root_mod][0]
                anchor = site(source, self.idx.functions[root])
                marker = "<imported " + mod + ">"
                if marker not in loaded:
                    initializers.append((self.execute(initial, loaded), anchor))
                    loaded[marker] = ("loaded",)
        self.entry = self.console_entry(root, loaded) if console else self.execute(root, loaded)
        for initial, anchor in initializers:
            self.edge(self.entry, initial, [anchor])
        # The worklist explores alternative import paths without a process-wide
        # sys.modules. If a cycle has competing first-import contexts, do not
        # combine their initializer witnesses as though both executions occurred.
        for mod in self.circular:
            target = mod + ":<module>"
            nodes = {node for node, definition in self.owners.items() if definition == target}
            if len(nodes) > 1:
                path, tree = self.idx.modules[mod]
                for node in nodes:
                    self.gap(node, site(path, tree.body[0]), "ambiguous first import in cycle")
                self.edges = {edge: sites for edge, sites in self.edges.items()
                              if edge[0] not in nodes or edge[1] == ""}
                self.field_calls = {row for row in self.field_calls if row[0] not in nodes}

    def visit(self, binding):
        owner, args, self.globals_at_call, loaded = binding
        self.initializing = {module: dict(names) for module, names in self.globals_at_call}
        invocation = self.context(binding)
        self.conditions = []
        self.loop_exits = []
        self.return_caches = []
        self.enclosing_globals = None
        self.evaluated.clear()
        self.skipped.clear()
        mod, name = owner.split(":", 1)
        path, tree = self.idx.modules[mod]
        env = self.initializing.get(mod, self.idx.names[mod]).copy()
        env["__file__"] = ("path", str(path))
        if name in ("<module>", "<script>"):
            env = {"__file__": ("path", str(path))}
            body = tree.body
        else:
            fn = self.idx.functions[owner]
            params = [p.arg for p in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs]
            env.update({p.arg: UNKNOWN for p in ast.walk(fn.args) if isinstance(p, ast.arg)})
            env.update(zip(params, args))
            body = fn.body
        env.update(loaded)
        if name not in ("<module>", "<script>"):
            frame_bindings(body, env)
        if owner in self.idx.cached:
            self.conditions.append(self.idx.cached[owner])
        fallthrough = True
        for i, stmt in enumerate(body):
            if (self.statement(invocation, mod, stmt, env) is False
                    or isinstance(stmt, (ast.Return, ast.Raise))):
                fallthrough = False
                self.skipped.update(body[i + 1:])
                break
        if owner in self.idx.cached:
            self.conditions.pop()
        # Check independently against the syntax tree for each execution owner.
        # Definition bodies belong to later calls. A script main guard selects one branch.
        pending = list(body)
        while pending:
            part = pending.pop()
            if part in self.skipped:
                continue
            if isinstance(part, ast.Call) and (invocation, site(path, part)) not in self.evaluated:
                raise ValueError(f"missing call disposition: {owner} {site(path, part)}")
            if isinstance(part, (ast.FunctionDef, ast.AsyncFunctionDef)):
                pending.extend(part.decorator_list + part.args.defaults + [d for d in part.args.kw_defaults if d])
                for annotation in [part.returns, *(a.annotation for a in ast.walk(part.args) if isinstance(a, ast.arg))]:
                    if annotation is not None:
                        pending.append(annotation)
            elif isinstance(part, ast.Lambda):
                pending.extend(part.args.defaults + [d for d in part.args.kw_defaults if d])
            elif isinstance(part, ast.If) and ast.unparse(part.test) in ("__name__ == '__main__'", "'__main__' == __name__"):
                pending.extend(part.body if name == "<script>" else part.orelse)
            else:
                pending.extend(ast.iter_child_nodes(part))

        cache = import_state(env)
        if self.return_caches:
            exits = self.return_caches + ([cache.copy()] if fallthrough else [])
            self.merge_exits(cache, exits)
        return cache

    def statement(self, owner, mod, node, env):
        path = self.idx.modules[mod][0]
        loc = site(path, node)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # Decorators, defaults and class bodies execute when the definition is bound.
            if isinstance(node, ast.ClassDef):
                outer = self.enclosing_globals
                self.enclosing_globals = env if outer is None else outer
                local = self.enclosing_globals.copy()
                for n in node.body:
                    if isinstance(n, ast.AnnAssign) and not n.value:
                        self.expr(owner, mod, n.annotation, local)
                        continue
                    self.statement(owner, mod, n, local)
                env.update(import_state(local))
                self.enclosing_globals = outer
            expressions = list(node.decorator_list)
            if isinstance(node, ast.ClassDef):
                expressions += node.bases + [kw.value for kw in node.keywords]
            else:
                expressions += node.args.defaults + [d for d in node.args.kw_defaults if d]
            for expr in expressions:
                self.expr(owner, mod, expr, env)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for annotation in [node.returns, *(a.annotation for a in ast.walk(node.args) if isinstance(a, ast.arg))]:
                    if annotation is not None:
                        self.expr(owner, mod, annotation, env)
            key = f"{mod}:{node.name}"
            modeled_wrapper = key in self.idx.forwarders and self.idx.functions.get(key) is node
            if modeled_wrapper:
                application = node.decorator_list[0]
                self.edge(owner, f"{mod}:{application.id}", [site(path, application)])
            elif node.decorator_list:
                lose_argv(env)
                self.gap(owner, loc, "definition-time decorator dispatch")
            if isinstance(node, ast.ClassDef) and (node.bases or node.keywords):
                lose_argv(env)
            if self.enclosing_globals is None and self.owners[owner].endswith((":<module>", ":<script>")):
                env[node.name] = ("definition", f"{mod}:{node.name}")
            else:
                env[node.name] = UNKNOWN
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imported_names = {}
            self.idx.bind_import(mod, node, imported_names)
            for alias in node.names:
                local = alias.asname or alias.name.split(".")[0]
                val = imported_names[local]
                if isinstance(node, ast.Import):
                    imported = alias.name
                else:
                    imported, member = val[1].split(":")
                    submodule = f"{imported}.{member}"
                    if self.idx.names.get(imported, {}).get(member) in (None, val) and submodule in self.idx.modules:
                        imported = submodule
                        val = ("module", submodule)
                self.load_indexed(owner, mod, imported, env, loc)
                if val == ("symbol", "sys:argv"):
                    lose_argv(env)
                if val[0] == "symbol" and val[1] in {"sys:modules", "sys:path", "sys:meta_path", "sys:path_hooks"}:
                    env[IMPORTLIB_STATE] = UNKNOWN
                env[local] = val
            return
        if isinstance(node, (ast.With, ast.AsyncWith)):
            lose_argv(env)
            self.gap(owner, loc, "implicit context manager entry and exit")
            for item in node.items:
                self.expr(owner, mod, item.context_expr, env)
                self.conditions.append(site(path, item.context_expr))
                if item.optional_vars:
                    self.bind_with_target(owner, mod, item.optional_vars, env)
            for child in node.body:
                self.statement(owner, mod, child, env)
            del self.conditions[-len(node.items):]
            return
        if isinstance(node, ast.Try):
            lose_argv(env)
            return self.try_statement(owner, mod, node, env)
        if isinstance(node, ast.Match):
            lose_argv(env)
            self.expr(owner, mod, node.subject, env)
            original = env.copy()
            for case in node.cases:
                local = original.copy()
                pattern = site(path, case.pattern)
                self.gap(owner, pattern, "possible pattern dispatch")
                for part in ast.walk(case.pattern):
                    if isinstance(part, (ast.MatchAs, ast.MatchStar)) and part.name:
                        local[part.name] = UNKNOWN
                    elif isinstance(part, ast.MatchMapping) and part.rest:
                        local[part.rest] = UNKNOWN
                self.conditions.append(pattern)
                if case.guard:
                    self.expr(owner, mod, case.guard, local)
                    guard_site = site(path, case.guard)
                    self.gap(owner, guard_site, "conditional truth test")
                    self.conditions.append(guard_site)
                for child in case.body:
                    self.statement(owner, mod, child, local)
                if case.guard:
                    self.conditions.pop()
                self.conditions.pop()
                for name, value in local.items():
                    if original.get(name) != value:
                        env[name] = UNKNOWN
            return
        if isinstance(node, ast.If):
            guard = ast.unparse(node.test)
            if guard in ("__name__ == '__main__'", "'__main__' == __name__"):
                branches = [node.body if self.owners[owner].endswith(":<script>") else node.orelse]
            else:
                selected = argv_test(node.test, env)
                if selected is None:
                    self.expr(owner, mod, node.test, env)
                    lose_argv(env)
                    self.gap(owner, loc, "conditional truth test")
                    branches = [node.body, node.orelse]
                else:
                    branches = [node.body if selected else node.orelse]
                    self.skipped.update(node.orelse if selected else node.body)
            self.conditions.append(site(path, node.test))
            exits = []
            for branch in branches:
                local = env.copy()
                if self.suite(owner, mod, branch, local):
                    exits.append(local)
            self.conditions.pop()
            self.merge_exits(env, exits)
            return bool(exits)
        if self.literal_loop(node):
            return self.for_statement(owner, mod, node, env)
        if isinstance(node, (ast.Break, ast.Continue)) and self.loop_exits and self.loop_exits[-1]:
            breaks, continues = self.loop_exits[-1]
            (breaks if isinstance(node, ast.Break) else continues).append(env.copy())
            return False
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            env[node.targets[0].id] = self.expr(owner, mod, node.value, env)
            return
        if not isinstance(node, (ast.Expr, ast.Return, ast.Pass, ast.Raise)):
            lose_argv(env)
            self.gap(owner, loc, "unsupported statement " + type(node).__name__)
        nested_loop = isinstance(node, (ast.For, ast.AsyncFor, ast.While))
        if nested_loop:
            lose_argv(env)
            self.loop_exits.append(None)
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.expr):
                self.expr(owner, mod, child, env)
            elif isinstance(child, ast.stmt):
                self.statement(owner, mod, child, env.copy())
            elif isinstance(child, ast.ExceptHandler):
                local = env.copy()
                if child.type:
                    self.expr(owner, mod, child.type, env)
                if child.name:
                    local[child.name] = UNKNOWN
                for stmt in child.body:
                    self.statement(owner, mod, stmt, local)

        if isinstance(node, ast.Return):
            self.return_caches.append(import_state(env))
        if nested_loop:
            self.loop_exits.pop()

    @staticmethod
    def merge_exits(env, exits):
        for name in set().union(env, *exits):
            values = {local.get(name, UNKNOWN) for local in exits}
            env[name] = values.pop() if len(values) == 1 else UNKNOWN

    def for_statement(self, owner, mod, node, env):
        # Evaluate iterable expressions before binding the loop target.
        items = []
        pending = list(reversed(node.iter.elts))
        while pending:
            item = pending.pop()
            if isinstance(item, ast.Starred) and isinstance(item.value, (ast.Tuple, ast.List)):
                pending.extend(reversed(item.value.elts))
            else:
                items.append((isinstance(item, ast.Starred), self.expr(owner, mod, item, env)))
        breaks, continues = [], []
        self.loop_exits.append((breaks, continues))
        exhausted = True
        if not items:
            self.skipped.update(node.body)
        for starred, item in items:
            next_iteration = []
            if starred:
                # An unpacking may contribute zero or many items. Join the
                # zero-item path and widen loop-carried values before one visit.
                next_iteration.append(env.copy())
                env.update(dict.fromkeys(writes(node.body), UNKNOWN))
                self.gap(owner, site(self.idx.modules[mod][0], node.iter), "unknown unpacked loop items")
            env[node.target.id] = UNKNOWN if starred else item
            continues.clear()
            if self.suite(owner, mod, node.body, env):
                next_iteration.append(env.copy())
            next_iteration.extend(continues)
            if not next_iteration:
                exhausted = False
                break
            self.merge_exits(env, next_iteration)
        self.loop_exits.pop()
        if not exhausted:
            self.skipped.update(node.orelse)
        elif self.suite(owner, mod, node.orelse, env):
            breaks.append(env.copy())
        self.merge_exits(env, breaks)
        return bool(breaks)

    @staticmethod
    def literal_loop(node):
        return (isinstance(node, ast.For) and isinstance(node.target, ast.Name)
                and isinstance(node.iter, (ast.Tuple, ast.List)))

    def suite(self, owner, mod, stmts, local):
        continues = True
        for i, stmt in enumerate(stmts):
            if isinstance(stmt, (ast.Return, ast.Raise, ast.Break, ast.Continue)):
                continues = False
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                fn = stmt.value.func
                if isinstance(fn, ast.Name):
                    val = self.idx.resolve(local.get(fn.id, UNKNOWN), self.initializing)
                    callee = self.idx.functions.get(val[1]) if val[0] in ("definition", "symbol") else None
                    if (isinstance(callee, ast.FunctionDef) and not callee.decorator_list
                            and isinstance(callee.body[-1], ast.Raise)
                            and not any(isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom))
                                        for n in ast.walk(callee))):
                        continues = False
            if self.statement(owner, mod, stmt, local) is False:
                continues = False
            if not continues:
                self.skipped.update(stmts[i + 1:])
                return False
            # Conditional and unsupported stores cannot preserve a stale binding.
            if not isinstance(stmt, (ast.Try, ast.If, ast.Import, ast.ImportFrom, ast.FunctionDef,
                                     ast.AsyncFunctionDef, ast.ClassDef)) and not (
                    isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name)) and not self.literal_loop(stmt):
                local.update(dict.fromkeys(writes([stmt]), UNKNOWN))
        return True

    def try_statement(self, owner, mod, node, env):
        # An exception may interrupt the suite between any two bindings.
        self.gap(owner, site(self.idx.modules[mod][0], node), "possible exception flow")
        interrupted = env | dict.fromkeys(writes(node.body), UNKNOWN)
        # A finally suite can change bindings on a pending break or continue,
        # or replace the transfer entirely.
        transfers = (self.loop_exits[-1] if self.loop_exits and node.finalbody else None) or ()
        if node.finalbody:
            transfers = (*transfers, self.return_caches)
        start = [len(paths) for paths in transfers]
        normal = env.copy()
        body_continues = self.suite(owner, mod, node.body, normal)
        if not body_continues:
            self.skipped.update(node.orelse)
        exits = [normal] if body_continues and self.suite(owner, mod, node.orelse, normal) else []
        for handler in node.handlers:
            local = interrupted.copy()
            if handler.type:
                self.expr(owner, mod, handler.type, local)
            if handler.name:
                local[handler.name] = UNKNOWN
            if self.suite(owner, mod, handler.body, local):
                if handler.name:
                    local[handler.name] = UNKNOWN  # Python clears the exception alias.
                exits.append(local)
        env.update({name: UNKNOWN for name in interrupted.keys() - env.keys()})
        self.merge_exits(env, exits)
        if node.finalbody:
            # Cleanup also sees exceptional transfers from handlers and else.
            cleanup = interrupted | dict.fromkeys(writes([*node.handlers, *node.orelse]), UNKNOWN)
            end = [len(paths) for paths in transfers]
            before_cleanup = import_state(cleanup)
            cleanup_continues = self.suite(owner, mod, node.finalbody, cleanup)
            if not cleanup_continues:
                exits.clear()
            final_values = {name: cleanup.get(name, UNKNOWN) for name in writes(node.finalbody)}
            final_values.update({k: v for k, v in import_state(cleanup).items()
                                 if before_cleanup.get(k) != v})
            for paths, first, last in zip(transfers, start, end):
                if cleanup_continues:
                    for state in paths[first:last]:
                        state.update(final_values)
                else:
                    del paths[first:last]
            if exits:
                env.update(final_values)
        if not exits:
            env.update(dict.fromkeys(env, UNKNOWN))
        return bool(exits)

    def bind_with_target(self, owner, mod, target, env):
        # The binding receives the entry protocol's result. Assignment targets
        # such as slots[index()] can evaluate further expressions of their own.
        if isinstance(target, ast.Name):
            env[target.id] = UNKNOWN
        elif isinstance(target, (ast.Tuple, ast.List)):
            for element in target.elts:
                self.bind_with_target(owner, mod, element, env)
        elif isinstance(target, ast.Starred):
            self.bind_with_target(owner, mod, target.value, env)
        else:
            self.expr(owner, mod, target, env)

    def expr(self, owner, mod, node, env):
        path = self.idx.modules[mod][0]
        loc = site(path, node)
        if isinstance(node, ast.Name):
            return self.idx.resolve(env.get(node.id, UNKNOWN), self.initializing)
        if isinstance(node, ast.Constant):
            return UNKNOWN
        if isinstance(node, ast.IfExp):
            self.expr(owner, mod, node.test, env)
            guard = site(path, node.test)
            lose_argv(env)
            self.gap(owner, guard, "conditional truth test")
            self.conditions.append(guard)
            self.expr(owner, mod, node.body, env)
            self.expr(owner, mod, node.orelse, env)
            self.conditions.pop()
            return UNKNOWN
        if isinstance(node, (ast.GeneratorExp, ast.ListComp, ast.DictComp, ast.SetComp)):
            # The outer iterable is evaluated immediately. Remaining calls may depend
            # on iteration, local bindings, filters, and later generator consumption.
            first = node.generators[0].iter
            self.expr(owner, mod, first, env)
            lose_argv(env)
            self.gap(owner, loc, "unmodeled comprehension iteration")
            eager = set(ast.walk(first))
            for inner in ast.walk(node):
                if inner not in eager and isinstance(inner, ast.Call):
                    inner_site = site(path, inner)
                    self.evaluated.add((owner, inner_site))
                    self.gap(owner, inner_site, "call depends on comprehension iteration")
            return UNKNOWN
        if isinstance(node, ast.Lambda):
            for default in node.args.defaults + [d for d in node.args.kw_defaults if d]:
                self.expr(owner, mod, default, env)
            return UNKNOWN
        if isinstance(node, ast.Attribute):
            recv = self.expr(owner, mod, node.value, env)
            if recv == ("module", "sys"):
                if node.attr in {"argv", "__dict__"}:
                    lose_argv(env)
                if node.attr in {"modules", "path", "meta_path", "path_hooks", "__dict__"}:
                    env[IMPORTLIB_STATE] = UNKNOWN
            if recv == ("module", "importlib") and (
                    node.attr == "__dict__" or node.attr == "import_module" and not isinstance(node.ctx, ast.Load)):
                env[IMPORTLIB_STATE] = UNKNOWN
            if recv[0] == "literal-module":
                return self.literal_member(recv, node, env)
            if recv[0] == "instance":
                for field, value, declaration in recv[2]:
                    if field == node.attr:
                        return ("field", value, recv[1], declaration)
            if recv[0] == "module":
                if not isinstance(node.ctx, ast.Load):
                    env[IMPORTLIB_STATE] = UNKNOWN
                return self.idx.resolve(("symbol", recv[1] + ":" + node.attr), self.initializing)
            lose_argv(env)
            self.gap(owner, loc, "possible implicit attribute dispatch")
            return path_expr(node, env)
        if isinstance(node, ast.Call):
            return self._call_expr(owner, mod, node, env, loc)
        if not isinstance(node, (ast.Tuple, ast.List, ast.Dict)):
            lose_argv(env)
            self.gap(owner, loc, "possible implicit " + type(node).__name__ + " dispatch")
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.expr):
                value = self.expr(owner, mod, child, env)
                if isinstance(node, (ast.Tuple, ast.List, ast.Dict, ast.Set)):
                    stale_module_arguments(env, (value,))
        return path_expr(node, env)


    def _call_expr(self, owner, mod, node, env, loc):
        self.evaluated.add((owner, loc))
        target = self.expr(owner, mod, node.func, env)
        values = tuple(self.expr(owner, mod, arg, env) for arg in node.args)
        keywords = {kw.arg: self.expr(owner, mod, kw.value, env) for kw in node.keywords}
        proof = [loc]
        field_call = target[0] == "field"
        if field_call:
            proof = [*target[2:], loc]
            target = target[1]
        if target[0] == "literal-import-member":
            proof = [target[2], loc]
            target = target[1]
        key = target[1] if target[0] in ("definition", "symbol") else None
        if (key == "importlib:import_module" and "importlib" not in self.idx.modules
                and IMPORTLIB_STATE not in env):
            return self.literal_import(owner, mod, node, env, loc)
        if key in self.idx.functions:
            definition = self.idx.functions[key]
            cache_site = self.idx.cached.get(key)
            wrapper = self.idx.forwarders.get(key)
            if (definition.decorator_list and not cache_site and wrapper is None) or isinstance(definition, ast.AsyncFunctionDef) or any(
                    isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(definition)):
                lose_argv(env)
                self.deferred_calls[key].add((owner, loc))
                self.gap(owner, loc, "decorated or deferred callable")
                return UNKNOWN
            forwarded = []
            if wrapper is not None:
                supplied = {kw.arg: bool(kw.value.value) if isinstance(kw.value, ast.Constant)
                            and (kw.value.value is None or type(kw.value.value) is bool) else None
                            for kw in node.keywords}
                forwarded = forwarding_sites(wrapper, None if None in supplied else supplied)
                if not forwarded:
                    return UNKNOWN
            positional = definition.args.posonlyargs + definition.args.args
            formals = [a.arg for a in positional + definition.args.kwonlyargs]
            if (any(isinstance(a, ast.Starred) for a in node.args) or len(values) > len(positional)
                or any(k not in formals[len(values):] or k in {a.arg for a in definition.args.posonlyargs}
                       for k in keywords)):
                stale_module_arguments(env, (*values, *keywords.values()))
                self.gap(owner, loc, "unmodeled argument binding")
                if wrapper is not None:
                    return UNKNOWN
                arguments = ()
            else:
                if wrapper is not None and missing_forwarded_arguments(definition, len(values), keywords):
                    self.gap(owner, loc, "unmodeled argument binding")
                    return UNKNOWN
                arguments = values + tuple(keywords.get(k, UNKNOWN) for k in formals[len(values):])
            # During initialization a queued invocation must read the bindings
            # at this call site, including through calls into another module.
            dest = self.call(key, env, arguments, self.call_globals(owner, mod, env), location=loc)
            if field_call:
                creation, declaration, invocation = proof
                # Keep a field join specific to its construction and call arguments.
                origin = creation, dest
                binding = self.field_origins.setdefault(origin, f"@field{len(self.field_origins)}")
                self.field_calls.add((owner, invocation, binding, declaration))
                self.field_conditions[owner, invocation, binding, declaration] = tuple(self.conditions + forwarded + ([cache_site] if cache_site else []) + proof)
                self.field_bindings.add((binding, declaration, dest))
            else:
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                    proof = self.idx.import_chain(mod, name, env.get(name)) + proof
                self.edge(owner, dest, forwarded + ([cache_site] if cache_site else []) + proof)
        elif key in self.idx.classes:
            lose_argv(env)
            fields = self.idx.positional_fields(key)
            if fields is not None and not node.keywords and len(fields) == len(values):
                return ("instance", loc, tuple((name, value, span) for (name, span), value in zip(fields, values)))
            self.gap(owner, loc, "unmodeled constructor")
        if key == "runpy:run_path" or key in self.loaders:
            pos, execute, declaration = self.loaders.get(key, (0, True, None))
            if len(values) > pos and values[pos][0] == "path":
                file = values[pos][1]
                self.edge(owner, "file:" + file, [*([declaration] if declaration else []), loc])
                self.edge(owner, "load:" + file, [*([declaration] if declaration else []), loc])
                if execute and file in self.idx.paths:
                    dest = self.idx.paths[file] + ":<module>"
                    self.edge(owner, self.call(dest, env, location=loc), [*([declaration] if declaration else []), loc])
                elif execute:
                    self.gap(owner, loc, "loader target outside indexed sources")
            else:
                self.gap(owner, loc, "unresolved loader argument")
        elif key in self.idx.functions or key in self.idx.classes:
            return UNKNOWN
        elif isinstance(node.func, ast.Attribute) and node.func.attr == "is_file":
            base = path_expr(node.func.value, env)
            if base[0] == "path":
                self.edge(owner, "file:" + base[1], [loc])
            else:
                self.gap(owner, loc, "unknown receiver")
        elif isinstance(node.func, ast.Name) and node.func.id == "str" and node.func.id not in env and len(values) == 1 and values[0][0] == "path":
            return values[0]
        elif key == "builtins:getattr" or (isinstance(node.func, ast.Name) and node.func.id == "getattr"
                                            and "getattr" not in env):
            lose_argv(env)
            stale_module_arguments(env, (*values, *keywords.values()))
            self.gap(owner, loc, "dynamic getattr")
        else:
            lose_argv(env)
            stale_module_arguments(env, (*values, *keywords.values()))
            self.gap(owner, loc, f"external call {key}" if key else "unresolved call")
        return path_expr(node, env)

    def literal_member(self, module, node, env):
        marker = shadow_marker(module[1])
        if not isinstance(node.ctx, ast.Load) or node.attr == "__dict__":
            env[marker] = UNKNOWN
        if marker in env or IMPORTLIB_STATE in env:
            return UNKNOWN
        resolved = self.idx.resolve(("symbol", module[1] + ":" + node.attr), self.initializing)
        return ("literal-import-member", resolved, module[2])

    def literal_import(self, owner, mod, node, env, loc):
        if (len(node.args) == 1 and not node.keywords and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)):
            name = node.args[0].value
            if name in self.idx.modules and all(part.isidentifier() for part in name.split(".")):
                self.load_indexed(owner, mod, name, env, loc)
                return ("literal-module", name, loc)
        lose_argv(env)
        self.gap(owner, loc, "unresolved literal importlib.import_module target")
        return UNKNOWN


class AnalysisLimit(ValueError):
    def __init__(self, code, scope, message, *, limit=None):
        super().__init__(message)
        self.code, self.scope, self.limit = code, scope, limit


def context_limit(contexts, owner, location):
    contributors = Counter(binding[0] for binding in contexts)
    entries = sorted(contributors.items(), key=lambda item: (-item[1], item[0]))[:10]
    attempted = {"owner": owner}
    if location is not None:
        attempted["site"] = location
    limit = dict(ceiling=CONTEXT_LIMIT, contexts=len(contexts), next=attempted,
                 contributors=[dict(owner=name, count=count) for name, count in entries])
    return AnalysisLimit("context_limit", "subject", f"analysis context limit reached while scheduling {owner}",
                         limit=limit)


def output_limit(extension, completed):
    relation = extension["fact_type"]
    limit = dict(relation=relation, bound=OUTPUT_LIMIT,
                 completed_relation_rows={name: len(rows) for name, rows in completed.items()})
    if isinstance(extension.get("rows"), list):
        limit["relation_rows"] = len(extension["rows"])
    return AnalysisLimit("output_limit", "subject", f"{relation}: output-limit", limit=limit)


def certify(api, model, population, targets, directory):
    """Recompute and kernel-replay positive rows against this exact population."""
    proofs = []
    for offset in range(0, len(targets), 64):
        batch = targets[offset:offset + 64]
        request = directory / "proof-targets.json"
        request.write_text(json.dumps({"version": 1, "targets": batch}))
        result = api.witness(model, population, request)
        if result["exit_code"] or len(result["results"]) != len(batch):
            raise ValueError("witness production refused")
        certificate = result["certificate"]
        path = directory / "proof.json"
        path.write_text(json.dumps(certificate))
        replay = api.replay(model, population, path)
        if replay["exit_code"] or len(replay["results"]) != len(batch):
            raise ValueError("kernel replay refused")
        nodes = {n["id"]: n for n in certificate["nodes"]}
        for target, row in zip(batch, replay["results"]):
            root = nodes.get(row["root"], {})
            if (row["status"] != "proved" or row["target"] != target
                    or any(root.get(k) != v for k, v in target.items())):
                raise ValueError("certificate root does not prove requested target")
        proofs.append(certificate)
    return proofs


def proof_target(relation, values):
    return {"fact_type": relation, "tuple": [{"primitive": "String", "value": value} for value in values]}


def infer(extraction, registries, reverse_target=None, audit=None):
    from gnd import api

    edges = extraction.edges
    facts = {
        "entry": [{"owner": extraction.entry}],
        "calls": [dict(owner=o, site=s, target=t) for o, s, t in edges],
        "gap": [dict(owner=o, site=s) for o, s in extraction.gaps],
        "field_call": [dict(owner=o, site=s, creation=c, field=f) for o,s,c,f in extraction.field_calls],
        "field_binding": [dict(creation=c, field=f, target=t) for c,f,t in extraction.field_bindings],
        "registry": [dict(register=r, read=q, handler=h) for r, q, h in registries],
    }
    pop = {"format_version": 2, "instances": {}, "facts": facts,
           "population": {"model_id": "urn:dev-tools:python-reach:1", "model": MODEL.name,
                          "source": "tool-output", "covers": list(facts)}}
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        population = directory / "source.pop.json"
        population.write_text(json.dumps(pop))
        relations = ["reachable", "retained"]
        if reverse_target is None:
            relations.append("reachable_gap")
        check = api.check_with_extensions(MODEL, population, fact_types=relations, max_rows=OUTPUT_LIMIT)
        rows = {}
        for ext in check["extensions"]:
            if ext["status"] == "output-limit":
                raise output_limit(ext, rows)
            if ext["status"] != "complete":
                raise ValueError(f"{ext['fact_type']}: {ext['status']}")
            rows[ext["fact_type"]] = ext["rows"]
        if set(rows) != set(relations) or check.get("exit_code", 0):
            raise ValueError("incomplete GND extensions")
        owners = {r["owner"] for r in rows["reachable"]}
        retained = rows["retained"]
        if reverse_target is None:
            reached = sorted(owner for owner in owners if not owner.startswith("@call"))
            gap_sites = {r["site"] for r in rows["reachable_gap"]}
            gaps = {(node, loc) for node, loc in extraction.gaps
                    if loc in gap_sites and extraction.owners.get(node, node) in owners}
        else:
            # reachable_gap(site) joins reachable(owner) with gap(owner, site).
            # Filter the source rows by their exact invocation before projecting.
            gaps = {(node, loc) for node, loc in extraction.gaps if node in owners}
            retained = [r for r in retained if r["handler"] == reverse_target]
            wanted = {reverse_target}
            if reverse_target.startswith("file:"):
                wanted.add("load:" + reverse_target[5:])
            for row in retained:
                wanted.update((row["register"], row["read"]))
            reached = sorted(owners & wanted)
        if audit is not None:
            targets = [proof_target("reachable", [owner]) for owner in reached]
            targets.extend(proof_target("retained", [r[k] for k in ("register", "read", "handler")]) for r in retained)
            audit.append(dict(population=digest(population.read_bytes()), targets=targets,
                              certificates=certify(api, MODEL, population, targets, directory)))
        if not reached:
            return {}, gaps, retained
        request = directory / "targets.json"
        request.write_text(json.dumps({"version": 1, "targets": [
            {"fact_type": "reachable", "tuple": [{"primitive": "String", "value": t}]} for t in reached]}))
        proof = api.witness(MODEL, population, request)
        if proof["exit_code"] or len(proof["results"]) != len(reached):
            raise ValueError("incomplete GND witness")
        nodes = {n["id"]: n for n in proof["certificate"]["nodes"]}
        paths = {}
        for target, result in zip(reached, proof["results"]):
            if result["status"] != "proved":
                raise ValueError(f"missing proof for {target}")
            stack = [result["root"]]
            sites = []
            while stack:
                node = nodes[stack.pop()]
                if node["kind"] == "base" and node["fact_type"] == "calls":
                    sites.extend(edges[tuple(v["value"] for v in node["tuple"])])
                if node["kind"] == "base" and node["fact_type"] == "field_call":
                    field = tuple(v["value"] for v in node["tuple"])
                    sites.extend(extraction.field_conditions[field])
                stack.extend(reversed(node.get("premises", [])))
            paths[target] = list(dict.fromkeys(sites))
        return paths, gaps, retained


def direct_body(fn):
    return fn.body[1:] if ast.get_docstring(fn) is not None else fn.body


def sole_parameter(fn):
    args = fn.args
    positional = args.posonlyargs + args.args
    if len(positional) == 1 and not (args.kwonlyargs or args.vararg or args.kwarg or args.defaults):
        return positional[0].arg
    return None


def registry_subscript(node):
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
        return node.value.id, node.slice
    return None


def decorator_store(factory):
    """Recognize a simple named decorator factory that stores and returns its handler."""
    if factory.decorator_list or not sole_parameter(factory):
        return None
    body = direct_body(factory)
    if len(body) != 2 or not isinstance(body[0], ast.FunctionDef) or not isinstance(body[1], ast.Return):
        return None
    decorate, result = body
    if decorate.decorator_list or not isinstance(result.value, ast.Name) or result.value.id != decorate.name:
        return None
    handler = sole_parameter(decorate)
    inner = direct_body(decorate)
    if not handler or len(inner) != 2 or not isinstance(inner[0], ast.Assign) or not isinstance(inner[1], ast.Return):
        return None
    write, returned = inner
    if len(write.targets) != 1 or not all(isinstance(n, ast.Name) and n.id == handler
                                         for n in (write.value, returned.value)):
        return None
    target = registry_subscript(write.targets[0])
    if (target and target[0] not in (sole_parameter(factory), handler)
            and isinstance(target[1], ast.Name) and target[1].id == sole_parameter(factory)):
        return target[0], write.targets[0]
    return None


def assigned_tables(tree, bindings):
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target, value = node.targets[0], node.value
        elif isinstance(node, ast.AnnAssign):
            target, value = node.target, node.value
        else:
            continue
        if not isinstance(target, ast.Name) or bindings[target.id] != 1 or not isinstance(value, ast.Dict):
            continue
        keys = [key.value for key in value.keys if isinstance(key, ast.Constant) and isinstance(key.value, str)]
        if len(keys) == len(value.keys) == len(set(keys)):
            yield target.id, value, keys


def imported_modules(expression, bindings):
    """Module qualifiers written in source, including dotted and renamed imports."""
    if isinstance(expression, ast.Name):
        return bindings.get(expression.id, ())
    if isinstance(expression, ast.Attribute):
        return tuple(f"{module}.{expression.attr}" for module in imported_modules(expression.value, bindings))
    return ()


def exported_registry_names(idx):
    """References through other modules that may expose a registry or its factory."""
    exposed = defaultdict(set)
    for mod, (_, tree) in idx.modules.items():
        bindings = defaultdict(set)
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            aliases = {}
            idx.bind_import(mod, node, aliases)
            for alias, (kind, identifier) in aliases.items():
                if kind == "module":
                    bindings[alias].add(identifier)
                else:
                    namespace, name = identifier.split(":", 1)
                    exposed[namespace].add(name)
                    if f"{namespace}.{name}" in idx.modules:
                        bindings[alias].add(f"{namespace}.{name}")
        qualifiers = {node.value for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute):
                for namespace in imported_modules(node.value, bindings):
                    exposed[namespace].add("*" if node.attr == "__dict__" else node.attr)
            if isinstance(node, (ast.Name, ast.Attribute)) and node not in qualifiers:
                for namespace in imported_modules(node, bindings):
                    if namespace in idx.modules:
                        exposed[namespace].add("*")
    return exposed


def other_table_writes(tree, supported):
    """Treat table escapes and writes beyond the recognized subscript stores as ambiguous."""
    accesses = {node.value for node in ast.walk(tree) if registry_subscript(node)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node not in accesses:
            yield node.id
        if isinstance(node, ast.Subscript) and isinstance(node.ctx, (ast.Store, ast.Del)) and node not in supported:
            target = registry_subscript(node)
            if target:
                yield target[0]


def decorator_registrations(direct, factories):
    """Recognize the module-level decorator uses whose factory call is declared."""
    for name, fn in direct.items():
        if len(fn.decorator_list) != 1:
            continue
        dec = fn.decorator_list[0]
        if (not isinstance(dec, ast.Call) or not isinstance(dec.func, ast.Name) or dec.keywords
                or len(dec.args) != 1 or not isinstance(dec.args[0], ast.Constant)
                or not isinstance(dec.args[0].value, str)):
            continue
        factory = factories.get(dec.func.id)
        if factory and direct[dec.func.id].lineno < dec.lineno:
            yield name, dec, factory[0], dec.args[0].value


def module_registrations(idx):
    """Source-validated literal table cells and decorator applications in module initialization."""
    exposed = exported_registry_names(idx)
    for mod, (path, tree) in idx.modules.items():
        bindings = Counter(name for stmt in tree.body for name in writes([stmt]))
        direct = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                  and bindings[node.name] == 1}
        factories = {name: match for name, node in direct.items() if isinstance(node, ast.FunctionDef)
                     and (match := decorator_store(node))}
        uses = list(decorator_registrations(direct, factories))
        supported_calls = {dec.func for _, dec, _, _ in uses}
        mutations = set(other_table_writes(tree, {store for _, store in factories.values()})) | exposed[mod]
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in factories:
                if node not in supported_calls:
                    mutations.add(factories[node.id][0])
        mutations.update(table for name, (table, _) in factories.items() if name in exposed[mod])
        if "*" in exposed[mod]:
            continue
        tables = {name: (node, keys) for name, node, keys in assigned_tables(tree, bindings) if name not in mutations}
        for table, (values, keys) in tables.items():
            for key, value in zip(keys, values.values):
                fn = direct.get(value.id) if isinstance(value, ast.Name) else None
                if fn and fn.lineno < values.lineno and not fn.decorator_list:
                    yield (f"{mod}:<module>", site(path, value), f"{mod}:{table}", f"{mod}:{fn.name}"), key
        for name, dec, table, key in uses:
            if table in tables and tables[table][0].lineno < dec.lineno:
                yield (f"{mod}:<module>", site(path, dec), f"{mod}:{table}", f"{mod}:{name}"), key


def unambiguous_registrations(idx):
    rows = list(module_registrations(idx))
    counts = Counter((record[2], key) for record, key in rows)
    return {record: key for record, key in rows if counts[record[2], key] == 1}


def table_reads(idx, fn):
    """Exact direct subscript calls on a module-level name, with the literal key if available."""
    definition = idx.functions.get(fn)
    if definition is None:
        return
    mod = fn.split(":")[0]
    path = idx.modules[mod][0]
    local = writes(definition.body) | {arg.arg for arg in ast.walk(definition.args) if isinstance(arg, ast.arg)}
    for node in ast.walk(definition):
        if not isinstance(node, ast.Call):
            continue
        table = registry_subscript(node.func)
        if table is None or table[0] in local:
            continue
        name, subscript = table
        if isinstance(subscript, ast.Constant) and not isinstance(subscript.value, str):
            continue
        yield f"{mod}:{name}", site(path, node), subscript.value if isinstance(subscript, ast.Constant) else None


def dispatch_gap_groups(gaps):
    """Count distinct root, owner, site and reason rows, ordered by frequency."""
    rows = {(row["root"], row["owner"], row["site"], row["reason"]) for row in gaps}
    grouped = defaultdict(Counter)
    for _, _, location, reason in rows:
        kind = "external call" if reason.startswith("external call ") else reason
        grouped[kind][location] += 1
    return sorted((dict(kind=kind, count=sum(sites.values()),
                        sites=[dict(site=location, count=count) for location, count in
                               sorted(sites.items(), key=lambda row: (-row[1], row[0]))])
                   for kind, sites in grouped.items()), key=lambda row: (-row["count"], row["kind"]))


def dispatch_context(idx, registrations, gaps):
    """Suggest v1 context only when a reachable lookup has a matching static registration."""
    groups = dispatch_gap_groups(gaps)
    by_registry = defaultdict(list)
    for (fn, location, registry, handler), key in registrations.items():
        by_registry[registry].append((fn, location, handler, key))
    reads = {(owner, loc): (registry, key) for owner in {row["owner"] for row in gaps}
             for registry, loc, key in table_reads(idx, owner) if registry in by_registry}
    suggestions = []
    for root, owner, location in sorted({(row["root"], row["owner"], row["site"]) for row in gaps}):
        if (owner, location) not in reads:
            continue
        registry, selected = reads[owner, location]
        for registration, span, handler, key in by_registry[registry]:
            if selected is not None and selected != key:
                continue
            context = dict(version=1, declarations=[
                dict(operation="register", callable=registration, site=span, registry=registry, handler=handler),
                dict(operation="read", callable=owner, site=location, registry=registry),
            ])
            suggestions.append(dict(root=root, owner=owner, site=location, handler=handler, key=key, context=context))
    return dict(unique_gaps=sum(row["count"] for row in groups), groups=groups, suggestions=suggestions)


SAFETY_TEMPORARY = "temporary-publication-leak"

SAFETY_DECODE = "escaping-json-decode"

def safety_nodes(function):
    """Index lexical parents without crossing into a nested definition."""
    parents = {}
    pending = [function]
    while pending:
        parent = pending.pop()
        for child in ast.iter_child_nodes(parent):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            parents[child] = parent
            pending.append(child)
    return parents

def protected_tries(node, parents):
    """Yield handlers covering this site, from the innermost out."""
    while node in parents:
        parent = parents[node]
        if isinstance(parent, ast.Try) and node in parent.body:
            yield parent
        node = parent

def safety_name(node, names):
    if isinstance(node, ast.Name):
        binding = names.get(node.id, ("builtin", node.id))
        return binding[1] if binding[0] in ("builtin", "module", "symbol") else ""
    if isinstance(node, ast.Attribute):
        qualifier = safety_name(node.value, names)
        if qualifier.split(":")[0].split(".")[0] in {"json", "os", "pathlib", "contextlib"}:
            return f"{qualifier.replace(':', '.')}:{node.attr}"
    return ""

def matches_handler(handler, names, types):
    if handler.type is None:
        return True
    alternatives = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
    return any(safety_name(item, names) in types for item in alternatives)

def possibly_reraises_json(statement, names, classes):
    if not isinstance(statement, ast.Raise):
        return False
    call = statement.exc
    if not isinstance(call, ast.Call):
        return True
    target = safety_name(call.func, names)
    builtin = getattr(builtins, target, None)
    if isinstance(builtin, type) and issubclass(builtin, BaseException):
        return False
    if isinstance(call.func, ast.Name):
        binding = names.get(call.func.id, UNKNOWN)
        if binding[0] == "definition" and binding[1] in classes:
            definition = classes[binding[1]]
            if len(definition.bases) == 1:
                ancestor = getattr(builtins, safety_name(definition.bases[0], names), None)
                if isinstance(ancestor, type) and issubclass(ancestor, BaseException):
                    return False
    return True

def decode_handled(node, parents, names, classes):
    types = {"json:JSONDecodeError", "json.decoder:JSONDecodeError", "ValueError", "Exception", "BaseException"}
    for block in protected_tries(node, parents):
        for handler in block.handlers:
            if matches_handler(handler, names, types):
                body = ast.Module(body=handler.body, type_ignores=[])
                if not any(possibly_reraises_json(statement, names, classes)
                           for statement in safety_nodes(body)):
                    return True
                break
    return False

def matches_temporary_name(node, aliases, names):
    if isinstance(node, ast.Name):
        return node.id in aliases
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return node.attr == "name" and (node.value.id, "name") in aliases
    return (
        isinstance(node, ast.Call)
        and safety_name(node.func, names) == "pathlib:Path"
        and len(node.args) == 1
        and matches_temporary_name(node.args[0], aliases, names)
    )

def temporary_aliases(handle, parents, acquire, names):
    aliases = {(handle, "name")}
    assignments = sorted(
        (node for node in parents if isinstance(node, (ast.Assign, ast.AnnAssign)) and
         (node.lineno, node.col_offset) > (acquire.lineno, acquire.col_offset)),
        key=lambda node: (node.lineno, node.col_offset),
    )
    for node in assignments:
        if matches_temporary_name(node.value, aliases, names):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            aliases.update(target.id for target in targets if isinstance(target, ast.Name))
    return aliases

class UnresolvedCleanup(ValueError):
    """The suppress arguments may fail before cleanup starts."""


BOUND = ("bound",)


def merge_bindings(paths):
    """A name must exist on every path. Its value may differ across paths."""
    result = {}
    for key in set.intersection(*(set(path) for path in paths)):
        values = {path[key] for path in paths}
        result[key] = values.pop() if len(values) == 1 else BOUND
    return result


def assigned_names(target):
    if isinstance(target, ast.Name):
        yield target.id
    elif isinstance(target, (ast.Tuple, ast.List)):
        for item in target.elts:
            yield from assigned_names(item)
    elif isinstance(target, ast.Starred):
        yield from assigned_names(target.value)


def interrupted_bindings(env, statements):
    """A failed reassignment can change identity, but deletion can unbind a name."""
    affected = writes(statements)
    removed = set()
    for statement in statements:
        for node in ast.walk(statement):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Del):
                removed.add(node.id)
            if isinstance(node, ast.ExceptHandler) and node.name:
                removed.add(node.name)
    return {key: BOUND if key in affected else value for key, value in env.items() if key not in removed}


def expression_writes(node):
    """Walrus targets in the evaluated header, stopping at separately evaluated suites."""
    pending = list(ast.iter_child_nodes(node))
    while pending:
        item = pending.pop()
        if isinstance(item, (ast.stmt, ast.ExceptHandler, ast.withitem, ast.match_case)):
            continue
        if isinstance(item, ast.NamedExpr):
            yield item.target.id
        if isinstance(item, ast.Lambda):
            pending.append(item.args)  # Defaults execute now. The lambda body has its own scope.
        else:
            pending.extend(ast.iter_child_nodes(item))


def possible_module_bindings(tree, name, package):
    """Collect lexical module writes, including conditional ones, without entering inner scopes."""
    possible = set()
    stars = set()
    pending = list(tree.body)
    while pending:
        node = pending.pop()
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            possible.add(node.name)
            possible.update(expression_writes(node))
            continue
        if isinstance(node, ast.ImportFrom):
            try:
                origin = importlib.util.resolve_name("." * node.level + (node.module or ""), package)
            except ImportError:
                continue
            for item in node.names:
                if item.name == "*":
                    stars.add(origin)
                elif origin != name or (item.asname and item.asname != item.name):
                    possible.add(item.asname or item.name)
            continue
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            possible.add(node.id)
        elif isinstance(node, ast.alias):
            possible.add(node.asname or node.name.split(".")[0])
        elif isinstance(node, (ast.MatchAs, ast.MatchStar, ast.ExceptHandler)) and node.name:
            possible.add(node.name)
        elif isinstance(node, ast.MatchMapping) and node.rest:
            possible.add(node.rest)
        pending.extend(ast.iter_child_nodes(node))
    return possible, stars


def forget_assignment_expressions(env, node):
    """Evaluation may replace an existing binding, including on a short-circuited path."""
    targets = expression_writes(node)
    if isinstance(node, ast.NamedExpr):
        targets = (node.target.id, *targets)
    for name in targets:
        if name in env:
            env[name] = BOUND


class CleanupBindings:
    """Definite bindings on completion and at entry to each suppress call."""

    def __init__(self, index):
        self.index = index
        self.cache = {}
        self.active = set()
        self.possible = {}
        self.at = {}

    def namespace(self, name):
        if name in self.cache:
            return self.cache[name]
        if name in self.active:
            return {}, set()
        self.active.add(name)
        try:
            result = self.read_namespace(name)
        finally:
            self.active.remove(name)
        self.cache[name] = result
        return result

    def read_namespace(self, name):
        root = name.split(".")[0]
        if name in self.index.modules:
            path, tree = self.index.modules[name]
        elif root in self.index.modules or root not in sys.stdlib_module_names:
            return {}, set()
        else:
            # multiprocessing builds its API from the interpreter's default
            # context at import time. It has no static table of those attributes.
            if name == "multiprocessing":
                import multiprocessing
            loaded = sys.modules.get(name)
            if loaded is not None:
                members = {key: (("module", value.__name__) if isinstance(value, type(sys)) else BOUND)
                           for key, value in vars(loaded).items()}
                public = vars(loaded).get("__all__", [k for k in members if not k.startswith("_")])
                return members, set(public)
            base = Path(sysconfig.get_path("stdlib")).joinpath(*name.split("."))
            path = base.with_suffix(".py")
            if not path.is_file():
                path = base / "__init__.py"
            if not path.is_file():
                exports = set(native_stdlib_exports(name))
                return dict.fromkeys(exports, BOUND), exports
            tree = ast.parse(path.read_bytes())
        package = name if path.stem == "__init__" else name.rpartition(".")[0]
        self.possible[name] = possible_module_bindings(tree, name, package)
        members = self.suite(tree.body, {}, package)
        public = {k for k in members if isinstance(k, str) and not k.startswith("_")}
        if "__all__" in members:
            export_list = members["__all__"]
            public = set(export_list[1]) if export_list[0] == "exports" else set()
        return members, public.intersection(members)

    def suite(self, body, initial, package, observe=False):
        env = initial.copy()
        for node in body:
            forget_assignment_expressions(env, node)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                env[node.name] = BOUND
            elif isinstance(node, ast.Import):
                for item in node.names:
                    top = item.name.split(".")[0]
                    env[item.asname or top] = ("module", item.name if item.asname else top)
                    parts = item.name.split(".")
                    for i in range(2, len(parts) + 1):
                        env[("imported", ".".join(parts[:i]))] = BOUND
            elif isinstance(node, ast.ImportFrom):
                try:
                    origin = importlib.util.resolve_name("." * node.level + (node.module or ""), package)
                except ImportError:
                    continue
                parts = origin.split(".")
                for length in range(2, len(parts) + 1):
                    env[("imported", ".".join(parts[:length]))] = BOUND
                for item in node.names:
                    if item.name == "*":
                        members, public = self.namespace(origin)
                        env.update({key: members[key] for key in public})
                    else:
                        env[item.asname or item.name] = ("symbol", origin + ":" + item.name)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in targets:
                    if (isinstance(target, ast.Subscript) and isinstance(target.value, ast.Attribute)
                            and target.value.attr == "modules" and isinstance(target.value.value, ast.Name)
                            and env.get(target.value.value.id) == ("module", "sys")
                            and isinstance(target.slice, ast.Name) and target.slice.id == "__name__"
                            and isinstance(node.value, ast.Name)):
                        replacement = env.get(node.value.id, UNKNOWN)
                        if replacement[0] == "module":
                            env = self.namespace(replacement[1])[0].copy()
                    else:
                        value = BOUND
                        if isinstance(target, ast.Name) and target.id == "__all__" and isinstance(node.value, (ast.Tuple, ast.List)):
                            if all(isinstance(item, ast.Constant) and isinstance(item.value, str) for item in node.value.elts):
                                value = ("exports", tuple(item.value for item in node.value.elts))
                        for key in assigned_names(target):
                            env[key] = value
            elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
                if node.target.id in env:
                    env[node.target.id] = BOUND
            elif (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                    and isinstance(node.value.func, ast.Attribute) and isinstance(node.value.func.value, ast.Name)
                    and node.value.func.value.id == "__all__" and "__all__" in env):
                env["__all__"] = BOUND
            elif isinstance(node, ast.Delete):
                for target in node.targets:
                    for key in assigned_names(target):
                        env.pop(key, None)
            elif isinstance(node, ast.If):
                paths = [self.suite(branch, env, package, observe) for branch in (node.body, node.orelse)]
                env = merge_bindings(paths)
            elif isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
                # At a later iteration any earlier body write may have occurred.
                repeated = interrupted_bindings(env, node.body)
                if isinstance(node, (ast.For, ast.AsyncFor)):
                    repeated.update(dict.fromkeys(assigned_names(node.target), BOUND))
                self.suite(node.body, repeated, package, observe)
                exit_state = interrupted_bindings(env, [node])
                self.suite(node.orelse, exit_state, package, observe)
                env = exit_state
            elif isinstance(node, ast.Match):
                unmatched = env.copy()
                paths = []
                for case in node.cases:
                    matched = unmatched.copy()
                    matched.update(dict.fromkeys(writes([case.pattern]), BOUND))
                    if case.guard:
                        forget_assignment_expressions(matched, case.guard)
                    paths.append(self.suite(case.body, matched, package, observe))
                    # Captures may already have run when a pattern or its guard fails.
                    changes = [case.pattern] + ([case.guard] if case.guard is not None else [])
                    unmatched = interrupted_bindings(unmatched, changes)
                env = merge_bindings([unmatched, *paths])
            elif isinstance(node, (ast.Try, ast.TryStar)):
                interrupted = interrupted_bindings(env, node.body)
                normal = self.suite(node.body, env, package, observe)
                exits = [self.suite(node.orelse, normal, package, observe)]
                for handler in node.handlers:
                    if handler.type:
                        forget_assignment_expressions(interrupted, handler.type)
                    start = (interrupted_bindings(interrupted, node.handlers) if isinstance(node, ast.TryStar)
                             else interrupted.copy())
                    if handler.name:
                        start[handler.name] = BOUND
                    end = self.suite(handler.body, start, package, observe)
                    end.pop(handler.name, None)
                    exits.append(end)
                normal = merge_bindings(exits)
                if node.finalbody and observe:
                    # A pending exception reaches finally before later assignments.
                    interrupted = interrupted_bindings(env, [*node.body, *node.handlers, *node.orelse])
                    self.suite(node.finalbody, interrupted, package, True)
                env = self.suite(node.finalbody, normal, package)
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                inside = env.copy()
                for item in node.items:
                    forget_assignment_expressions(inside, item.context_expr)
                    if observe:
                        self.at[item.context_expr] = inside.copy()
                    if item.optional_vars:
                        inside.update(dict.fromkeys(assigned_names(item.optional_vars), BOUND))
                end = self.suite(node.body, inside, package, observe)
                # __exit__ can suppress an exception anywhere in the body.
                invalid = writes(node.body)
                env = {k:v for k,v in merge_bindings([inside, end]).items() if k not in invalid}
            else:
                for key in writes([node]):
                    env.pop(key, None)
        return env

    def possible_attribute(self, owner, member, seen, *, via_star=False):
        if owner in seen:
            return True
        members, _ = self.namespace(owner)
        names, stars = self.possible.get(owner, ((), ()))
        if member in names:
            return True
        for source in stars:
            exports, public = self.namespace(source)
            if exports.get(member) in (("module", owner + "." + member), ("symbol", owner + ":" + member)):
                continue
            if member in public:
                return True
            explicit = exports.get("__all__")
            if explicit and explicit[0] == "exports" and member not in explicit[1]:
                continue
            if explicit and (explicit[0] == "exports" or "__getattr__" in exports
                             or "__getattr__" in self.possible.get(source, ((), ()))[0]):
                # An explicit export list uses attribute lookup, including __getattr__.
                return True
            if member.startswith("_") and not explicit:
                continue
            if (not exports and source not in self.possible and source.split(".")[0] not in sys.stdlib_module_names):
                return True
            if self.possible_attribute(source, member, seen | {owner}, via_star=True):
                return True
        # A plain star import enumerates the module dictionary, without invoking __getattr__.
        return (not via_star and "__getattr__" in names
                and ("imported", owner + "." + member) not in members)

    def package_attribute(self, owner, member, allow_submodule):
        members, _ = self.namespace(owner)
        binding = members.get(member)
        child = owner + "." + member
        if binding == ("symbol", owner + ":" + member):
            return ("module", child)
        if binding is not None:
            return binding
        if (allow_submodule or ("imported", child) in members) and not self.possible_attribute(owner, member, set()):
            return ("module", child)
        return UNKNOWN

    def ready(self, arg, env):
        if isinstance(arg, ast.Name):
            return (arg.id not in self.captured_writes and
                    (arg.id in env or (arg.id not in self.locals and hasattr(builtins, arg.id))))
        if isinstance(arg, ast.Tuple):
            return all(self.ready(item, env) for item in arg.elts)
        if isinstance(arg, ast.Attribute):
            parts = []
            while isinstance(arg, ast.Attribute):
                parts.append(arg.attr)
                arg = arg.value
            binding = (env.get(arg.id, UNKNOWN) if isinstance(arg, ast.Name)
                       and arg.id not in self.captured_writes else UNKNOWN)
            for attr in reversed(parts):
                seen = set()
                while binding[0] == "symbol" and binding not in seen:
                    seen.add(binding)
                    owner, member = binding[1].split(":")
                    binding = self.package_attribute(owner, member, True)
                if binding[0] != "module":
                    return False
                module = binding[1]
                child = module + "." + attr
                binding = self.package_attribute(module, attr, ("imported", child) in env)
            return binding != UNKNOWN
        return isinstance(arg, ast.Constant)


def native_stdlib_exports(name):
    if name not in sys.stdlib_module_names:
        return ()
    spec = importlib.util.find_spec(name)
    if spec is None:
        return ()
    native_dir = sysconfig.get_config_var("DESTSHARED") or Path(sys.base_prefix) / "DLLs"
    if spec.origin != "built-in" and not (
            isinstance(spec.loader, importlib.machinery.ExtensionFileLoader)
            and Path(spec.origin).resolve().parent == Path(native_dir).resolve()):
        return ()
    try:
        module = importlib.import_module(name)
    except ImportError:
        return ()
    return vars(module).get("__all__", [key for key in vars(module) if not key.startswith("_")])


def temporary_cleanup(body, aliases, names, bindings):
    # Only skip statements known to fall through without changing a cleanup alias.
    for statement in body:
        if isinstance(statement, ast.Pass):
            continue
        if (isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name)
                and (statement.value is None or isinstance(statement.value, ast.Constant)) and statement.target.id not in aliases
                and (statement.target.id, "name") not in aliases):
            continue
        if (isinstance(statement, ast.Assign) and isinstance(statement.value, ast.Constant)
                and all(isinstance(t, ast.Name) and t.id not in aliases
                        and (t.id, "name") not in aliases for t in statement.targets)):
            continue
        break
    else:
        return False
    if isinstance(statement, ast.Try):
        return temporary_cleanup(statement.body, aliases, names, bindings)
    if isinstance(statement, ast.With) and len(statement.items) == 1:
        context = statement.items[0].context_expr
        if not isinstance(context, ast.Call) or safety_name(context.func, names) != "contextlib:suppress" or context.keywords:
            return False
        if not temporary_cleanup(statement.body, aliases, names, bindings):
            return False
        if context not in bindings.at or not all(bindings.ready(arg, bindings.at[context]) for arg in context.args):
            raise UnresolvedCleanup("suppress arguments may fail before temporary cleanup")
        return True
    if isinstance(statement, ast.If):
        test = statement.test
        return (
            isinstance(test, ast.Compare) and len(test.ops) == 1
            and isinstance(test.ops[0], ast.IsNot)
            and isinstance(test.comparators[0], ast.Constant)
            and test.comparators[0].value is None
            and matches_temporary_name(test.left, aliases, names)
            and temporary_cleanup(statement.body, aliases, names, bindings)
        )
    if not isinstance(statement, ast.Expr) or not isinstance(statement.value, ast.Call):
        return False
    call = statement.value
    if safety_name(call.func, names) in ("os:unlink", "os:remove") and call.args:
        return matches_temporary_name(call.args[0], aliases, names)
    return (isinstance(call.func, ast.Attribute) and call.func.attr == "unlink"
            and matches_temporary_name(call.func.value, aliases, names))

def temporary_protected(node, parents, aliases, names, types, bindings):
    exception_reaches_parent = True
    while node in parents:
        parent = parents[node]
        if isinstance(parent, (ast.With, ast.AsyncWith)):
            exception_reaches_parent = False
        elif isinstance(parent, ast.Try) and node in parent.body:
            if temporary_cleanup(parent.finalbody, aliases, names, bindings):
                return True
            # An unmodeled inner handler can intercept part of the failure set.
            # Its enclosing finally still runs, but an outer except need not.
            if exception_reaches_parent:
                for handler in parent.handlers:
                    if matches_handler(handler, names, types) and temporary_cleanup(handler.body, aliases, names, bindings):
                        return True
                    first = handler.body[0]
                    if not isinstance(first, ast.Raise) or first.exc is not None:
                        exception_reaches_parent = False
                        break
        node = parent
    return False

def temporary_source(call):
    if call.args:
        return call.args[0]
    return next((kw.value for kw in call.keywords if kw.arg == "src"), None)

def unmodeled_temporary_use(function, acquire, parents, handle, aliases, names):
    for node in ast.walk(function):
        if not isinstance(node, (ast.Name, ast.Attribute)) or not isinstance(node.ctx, ast.Load):
            continue
        if (node.lineno, node.col_offset) <= (acquire.lineno, acquire.col_offset):
            continue
        is_handle = isinstance(node, ast.Name) and node.id == handle
        if not is_handle and not matches_temporary_name(node, aliases, names):
            continue
        parent = parents.get(node)
        if parent is None:
            return True  # The name is captured inside an unevaluated nested scope.
        if is_handle and isinstance(parent, ast.Attribute):
            if parent.attr == "name":
                continue
            invocation = parents.get(parent)
            if (parent.attr in ("write", "writelines", "flush", "fileno", "close")
                    and isinstance(invocation, ast.Call) and invocation.func is parent):
                continue
            return True
        if isinstance(parent, (ast.Assign, ast.AnnAssign)):
            targets = parent.targets if isinstance(parent, ast.Assign) else [parent.target]
            if not is_handle and parent.value is node and all(isinstance(t, ast.Name) for t in targets):
                continue
            return True
        if not is_handle and isinstance(parent, (ast.Return, ast.Compare, ast.keyword, ast.Attribute)):
            continue
        if isinstance(parent, ast.Call):
            if is_handle and safety_name(parent.func, names) != "json:dump":
                return True
            continue
        return True
    return False

def temporary_effect(function, acquire, parents, external, names, bindings):
    if any(kw.arg is None for kw in acquire.keywords) or any(isinstance(arg, ast.Starred) for arg in acquire.args):
        return None, "temporary deletion options are supplied through dynamic arguments"
    positional_delete = acquire.args[7] if len(acquire.args) > 7 else None
    delete = next((kw.value for kw in acquire.keywords if kw.arg == "delete"), positional_delete)
    if delete is None or isinstance(delete, ast.Constant) and bool(delete.value):
        return None, None
    if not isinstance(delete, ast.Constant):
        return None, "temporary deletion mode is dynamic"
    owner = parents.get(acquire)
    if not isinstance(owner, ast.withitem) or not isinstance(owner.optional_vars, ast.Name):
        return None, "temporary ownership binding is unsupported"
    handle = owner.optional_vars.id
    aliases = temporary_aliases(handle, parents, acquire, names)
    unsupported = unmodeled_temporary_use(function, acquire, parents, handle, aliases, names)
    replacements = []
    for call, name in external.items():
        if name in ("os:replace", "os:rename"):
            if matches_temporary_name(temporary_source(call), aliases, names):
                replacements.append(call)
        elif name in ("<dynamic>", "<local>") or name not in {
                "json:dump", "os:unlink", "os:remove", "pathlib:Path", "tempfile:NamedTemporaryFile"}:
            receiver = call.func.value if isinstance(call.func, ast.Attribute) else None
            if (any(matches_temporary_name(arg, aliases, names) for arg in
                    [*call.args, *(kw.value for kw in call.keywords)])
                    or matches_temporary_name(receiver, aliases, names)
                    and call.func.attr not in ("unlink",)):
                return None, "temporary name passed to a publisher with unknown ownership"
    if unsupported:
        return None, "temporary name used through an unsupported ownership expression"
    if not replacements:
        return None, None
    broad = {"Exception", "BaseException"}
    io_errors = broad | {"OSError"}
    operations = dict.fromkeys(replacements, io_errors)
    for call in parents:
        if not isinstance(call, ast.Call) or (call.lineno, call.col_offset) <= (acquire.lineno, acquire.col_offset):
            continue
        method = call.func
        if (isinstance(method, ast.Attribute) and isinstance(method.value, ast.Name)
                and method.value.id == handle and method.attr in {"write", "writelines", "flush", "fileno", "close"}):
            operations[call] = io_errors
    for call, name in external.items():
        if name == "json:dump" and len(call.args) >= 2:
            stream = call.args[1]
            if isinstance(stream, ast.Name) and stream.id == handle:
                operations[call] = broad
    effect = gap = None
    for call, types in operations.items():
        try:
            protected = temporary_protected(call, parents, aliases, names, types, bindings)
        except UnresolvedCleanup as error:
            gap = str(error)
        else:
            if not protected and effect is None:
                effect = call
    return effect, gap


def known_builtin_boundary(call, names):
    if not isinstance(call.func, ast.Name) or call.func.id in names:
        return False
    target = getattr(builtins, call.func.id, None)
    return target is print or isinstance(target, type) and issubclass(target, BaseException)

def safety_report(args, root, dirs, revision, idx):
    if (not args["entry"] or any(args[key] for key in ("script", "console", "context", "target"))
            or args["profile"] != "selected"):
        raise ValueError("safety requires explicit --entry and supports --source-dir only")
    findings, unresolved = [], []
    bindings = CleanupBindings(idx)
    for entry in dict.fromkeys(args["entry"]):
        if entry not in idx.functions:
            raise ValueError(f"unknown root: {entry}")
        extraction = Extraction(idx, {})
        extraction.analyze(entry)
        edges = defaultdict(list)
        for caller, loc, callee in extraction.edges:
            if loc and extraction.owners.get(callee) in idx.functions:
                edges[caller].append((loc, callee))
        pending = [(extraction.entry, (), False)]
        seen = set()
        while pending:
            context, prefix, handled = pending.pop()
            if (context, handled) in seen:
                continue
            seen.add((context, handled))
            owner = extraction.owners[context]
            mod = owner.split(":", 1)[0]
            path = idx.modules[mod][0]
            parents = safety_nodes(idx.functions[owner])
            names = dict(idx.names[mod])
            function = idx.functions[owner]
            globals_at_entry = bindings.namespace(mod)[0]
            argspec = function.args
            parameters = [*argspec.posonlyargs, *argspec.args, *argspec.kwonlyargs, argspec.vararg, argspec.kwarg]
            bindings.locals = writes(function.body) | {p.arg for p in parameters if p is not None}
            # Nested functions can change a captured binding between two observed statements.
            bindings.captured_writes = set()
            for scope in ast.walk(function):
                if scope is function or not isinstance(scope, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                captured = {key for decl in ast.walk(scope) if isinstance(decl, (ast.Nonlocal, ast.Global))
                            for key in decl.names}
                bindings.captured_writes.update(captured.intersection(writes(scope.body)))
            local = {k:v for k,v in globals_at_entry.items() if k not in bindings.locals}
            local.update({p.arg: BOUND for p in parameters if p is not None})
            bindings.suite(function.body, local, mod if path.stem == "__init__" else mod.rpartition(".")[0], True)
            names.update(dict.fromkeys(bindings.locals, UNKNOWN))
            cleanup_names = {k:v for k,v in names.items() if k in globals_at_entry or k in bindings.locals}
            for key, value in list(cleanup_names.items()):
                if value[0] in ("module", "symbol") and value[1].split(":")[0].split(".")[0] in idx.modules:
                    cleanup_names[key] = UNKNOWN
            calls = {site(path, node): node for node in parents if isinstance(node, ast.Call)}
            external = {}
            for loc, call in calls.items():
                reasons = extraction.gaps.get((context, loc), set())
                if isinstance(reasons, str):
                    reasons = {reasons}
                external_reasons = sorted(reason.removeprefix("external call ")
                                          for reason in reasons if reason.startswith("external call "))
                if external_reasons:
                    external[call] = external_reasons[0]
                elif reasons and not known_builtin_boundary(call, names):
                    external[call] = "<dynamic>"
                    if not handled and not decode_handled(call, parents, names, idx.classes):
                        unresolved.append(dict(rules=[SAFETY_DECODE], root=entry, site=loc,
                                               reason="; ".join(sorted(reasons))))
            for loc, _ in edges[context]:
                if loc in calls and calls[loc] not in external:
                    external[calls[loc]] = "<local>"
            for call, name in external.items():
                loc = site(path, call)
                if name == "json:loads" and not handled and not decode_handled(call, parents, names, idx.classes):
                    findings.append(dict(rule=SAFETY_DECODE, root=entry, site=loc, path=[*prefix, loc]))
                elif name == "tempfile:NamedTemporaryFile":
                    effect, gap = temporary_effect(function, call, parents, external, cleanup_names, bindings)
                    if gap:
                        unresolved.append(dict(rules=[SAFETY_TEMPORARY], root=entry, site=loc, reason=gap))
                    if effect:
                        findings.append(dict(rule=SAFETY_TEMPORARY, root=entry, site=loc,
                                             path=[*prefix, loc, site(path, effect)]))
            for loc, callee in sorted(edges[context], reverse=True):
                if loc in calls:
                    caught = handled or decode_handled(calls[loc], parents, names, idx.classes)
                    pending.append((callee, (*prefix, loc), caught))
    if snapshot(sources(root, dirs)) != revision:
        raise ValueError("source snapshot changed during query")
    return dict(version=1, status="complete", advisory=True, snapshot=revision,
                findings=findings, unresolved=unresolved)


def declarations(context, idx, registrations=()):
    grouped = defaultdict(lambda: defaultdict(list))
    loaders = {}
    for d in context.get("declarations", []):
        if not isinstance(d, dict):
            raise ValueError("each declaration must be an object")
        op = d.get("operation")
        # A declaration must identify a real source span in this checkout.
        expected = {"operation", "callable", "site"} | ({"path_parameter", "executes_python"} if op == "loader"
                    else {"registry", "handler"} if op == "register" else {"registry"})
        if set(d) != expected or not all(isinstance(d[key], str) for key in ("operation", "callable", "site")):
            raise ValueError(f"invalid fields for {op} declaration")
        fn, location = d["callable"], d["site"]
        if op == "register" and fn.endswith(":<module>"):
            if (fn, location, d["registry"], d["handler"]) not in registrations:
                raise ValueError(f"unsupported module registration for {fn} at {location}")
            grouped[d["registry"]][op].append(d)
            continue
        if fn not in idx.functions or location not in {
            site(idx.modules[fn.split(":")[0]][0], n) for n in ast.walk(idx.functions[fn]) if getattr(n, "end_lineno", None)
        }:
            raise ValueError(f"invalid declaration for {fn} at {location}")
        if op == "loader":
            pos, executes = d["path_parameter"], d["executes_python"]
            if type(pos) != int or pos < 0 or type(executes) != bool or fn in loaders:
                raise ValueError(f"invalid loader declaration for {fn}")
            loaders[fn] = pos, executes, location
        elif op in ("register", "read"):
            if op == "register":
                mod = fn.split(":")[0]
                nodes = [n for n in ast.walk(idx.functions[fn]) if getattr(n, "end_lineno", None)
                         and site(idx.modules[mod][0], n) == location]
                local = {n.arg for n in ast.walk(idx.functions[fn].args) if isinstance(n, ast.arg)}
                local.update(n.id for n in ast.walk(idx.functions[fn]) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
                values = []
                for expr in nodes:
                    if isinstance(expr, (ast.Assign, ast.AnnAssign)):
                        values.append(expr.value)
                    call = expr.value if isinstance(expr, ast.Expr) else expr
                    if isinstance(call, ast.Call):
                        values.extend(call.args + [kw.value for kw in call.keywords])
                references = {idx.resolve(idx.names[mod].get(n.id, UNKNOWN)) for n in values
                              if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in local}
                if d["handler"] not in idx.functions or ("symbol", d["handler"]) not in references:
                    raise ValueError(f"declared handler is unsupported at {location}")
            grouped[d["registry"]][op].append(d)
        else:
            raise ValueError(f"unknown declaration operation: {op}")
    pairs = {}
    for registry, group in grouped.items():
        for register in group["register"]:
            source, handler, span = register["callable"], register["handler"], register["site"]
            for read in group["read"]:
                target, read_span = read["callable"], read["site"]
                if source.endswith(":<module>"):
                    key = registrations[source, span, registry, handler]
                    if not any(loc == read_span and table == registry and selected in (None, key)
                               for table, loc, selected in table_reads(idx, target)):
                        raise ValueError(f"unsupported read of {registry} at {read_span}")
                pairs[source, target, handler] = [span, read_span]
    return pairs, loaders


def console_argv(argv):
    if not isinstance(argv, list) or any(not isinstance(arg, str) or "\0" in arg for arg in argv):
        raise ValueError("argv must contain strings without NUL")
    return argv


def console_scenario(scenario):
    """Validate the shared console observation scenario."""
    required = {"version", "console", "argv", "targets", "expect_exit"}
    if not isinstance(scenario, dict) or not required <= scenario.keys() <= required | {"expect_stdout"}:
        raise ValueError("expected a console scenario with version, console, argv, targets and expect_exit")
    if type(scenario["version"]) is not int or scenario["version"] != 1:
        raise ValueError("expected console scenario version 1")
    if not isinstance(scenario["console"], str) or not scenario["console"]:
        raise ValueError("console must be a nonempty command name")
    console_argv(scenario["argv"])
    targets = scenario["targets"]
    if (not isinstance(targets, list) or not targets
            or any(not isinstance(target, str) or not target for target in targets)
            or len(set(targets)) != len(targets)):
        raise ValueError("targets must contain unique target names")
    code = scenario["expect_exit"]
    if type(code) is not int or not 0 <= code <= 255:
        raise ValueError("expect_exit must be an integer from 0 to 255")
    if "expect_stdout" in scenario and not isinstance(scenario["expect_stdout"], str):
        raise ValueError("expect_stdout must be a string")
    return scenario


def console_definition(index, target):
    """Describe a synchronous definition and its corresponding trace identity."""
    definition = index.functions.get(target)
    if not isinstance(definition, ast.FunctionDef):
        raise ValueError(f"unknown or unsupported synchronous function: {target}")
    module, name = target.split(":")
    path = str(index.modules[module][0])
    first_line = min([definition.lineno, *(item.lineno for item in definition.decorator_list)])
    return dict(target=target, module=module, name=name, path=path,
                line=definition.lineno, first_line=first_line)


def console_entries(root):
    """Read the project script mapping and the bytes that define it."""
    metadata = root / "pyproject.toml"
    raw = metadata.read_bytes() if metadata.is_file() else b""
    return raw, tomllib.loads(raw.decode()).get("project", {}).get("scripts", {})


def console_target(name, entries):
    """Resolve a console script to an indexed module-level function."""
    ep = EntryPoint(name=name, value=entries[name], group="console_scripts")
    if not ep.attr or "." in ep.attr:
        raise ValueError(f"console {name} requires a module-level function: {ep.value}")
    return f"{ep.module}:{ep.attr}"


def static_identity(args, scenario, argv, revision, dirs, index):
    identity = dict(snapshot=revision, source_dirs=list(map(str, dirs)))
    if "revision" in args:
        identity["revision"] = args["revision"]
    if argv is not None:
        identity.update(console=args["console"][0], argv=argv)
    if scenario is not None:
        names = (console_definition(index, name) for name in scenario["targets"])
        targets = [{key: row[key] for key in ("target", "path", "line")} for row in names]
        scenario_bytes = json.dumps(scenario, sort_keys=True, separators=(",", ":")).encode()
        identity.update(targets=targets, scenario_digest=digest(scenario_bytes),
                        query_mode=args["mode"], target_filter=args["target"])
    return identity


def analysis_failure(args, error, identity=None, *, code="infrastructure"):
    failure = dict(version=1, status="incomplete", scope=args.get("report_root", args["root"]),
                   reason=str(error), failure_version=1, code=getattr(error, "code", code),
                   failure_scope=getattr(error, "scope", "query"))
    if identity is not None:
        failure.update(identity)
    limit = getattr(error, "limit", None)
    if limit is not None and (args.get("explain_limits") or "scenario" in args):
        failure["limit"] = limit
    return failure


def report(args):
    argv = None
    try:
        scenario = console_scenario(args["scenario"]) if "scenario" in args else None
        if scenario is not None:
            argv = scenario["argv"]
            args = args | {"console": [scenario["console"]], "argv": argv}
        elif "argv" in args:
            argv = console_argv(args["argv"])
    except ValueError as error:
        return analysis_failure(args, error, code="invalid_input")
    root = Path(args["root"])
    dirs = [relative(d) for d in args["source_dir"]] or [Path("src") if (root / "src").is_dir() else Path(".")]
    data = sources(root, dirs)
    revision = snapshot(data)
    idx = Index(data, dirs)
    if args["mode"] == "safety":
        return safety_report(args, root, dirs, revision, idx)
    metadata = root / "pyproject.toml"
    pyproject, consoles = console_entries(root)
    raw = (root / args["context"]).read_bytes() if args["context"] else b'{"version":1}'
    ctx = json.loads(raw)
    if not isinstance(ctx, dict) or any(not isinstance(ctx.get(k, []), list) for k in ("profiles", "declarations", "observations")):
        raise ValueError("invalid context structure")
    if ctx.get("version") != 1 or set(ctx) - {"version", "profiles", "declarations", "observations"}:
        raise ValueError("unsupported context")
    suggest = args.get("suggest_context", False)
    needs_module_spans = any(isinstance(row, dict) and str(row.get("callable", "")).endswith(":<module>")
                             for row in ctx.get("declarations", []))
    registrations = unambiguous_registrations(idx) if suggest or needs_module_spans else {}
    registries, loaders = declarations(ctx, idx, registrations)
    selected = [(fn, fn) for fn in args["entry"]]
    for path in args["script"]:
        name = str(relative(path))
        selected.append(("script:" + name, idx.paths[name] + ":<script>"))
    for name in args["console"] or ([] if selected else sorted(consoles)):
        selected.append(("console:" + name, console_target(name, consoles)))
    if not selected:
        raise ValueError("no entry points selected or discovered")
    profiles = [(args["profile"], selected)]
    seen_profiles = {args["profile"]}
    for profile in ctx.get("profiles", []):
        if set(profile) != {"name", "entries"} or profile["name"] in seen_profiles or not isinstance(profile["entries"], list):
            raise ValueError("duplicate or invalid profile")
        seen_profiles.add(profile["name"])
        profiles.append((profile["name"], [(fn, fn) for fn in profile["entries"]]))
    observed = set()
    for row in ctx.get("observations", []):
        if set(row) != {"snapshot", "definition"} or row["snapshot"] != revision or row["definition"] not in idx.functions:
            raise ValueError("observation does not match the source snapshot or definition")
        observed.add(row["definition"])
    target = args["target"]
    if args["mode"] == "reverse" and not target:
        raise ValueError("reverse requires --target")
    if target and target not in idx.functions and not (
            target.startswith("file:") and target[5:] in idx.paths or
            target.endswith(":<module>") and target.split(":")[0] in idx.modules):
        raise AnalysisLimit("unsupported_target", "subject", f"unknown target: {target}")
    identity = static_identity(args, scenario, argv, revision, dirs, idx)
    audit = [] if args.get("verify_proofs") else None
    results, gaps, roots = [], [], []
    unproved = []
    cache_sites = set(idx.cached.values())
    primary, other, retained_set = set(), set(), set()
    for profile, entries in profiles:
        for label, entry in dict.fromkeys(entries):
            if entry not in idx.functions and not (label.startswith("script:") and entry.endswith(":<script>")):
                raise ValueError(f"unknown root: {entry}")
            extraction = Extraction(idx, loaders)
            invocation = [label.removeprefix("console:"), *argv] if argv is not None and label.startswith("console:") else None
            try:
                extraction.analyze(entry, argv=invocation, console=label.startswith("console:"))
                paths, unresolved, retained = infer(
                    extraction, registries, target if args["mode"] == "reverse" else None, audit)
            except ANALYSIS_ERRORS as error:
                if scenario is None and not args.get("explain_limits"):
                    raise
                return analysis_failure(args, error, identity)
            reached_gap_sites = {(extraction.owners.get(node, node), loc) for node, loc in unresolved}
            retained = [row for row in retained if not row["register"].endswith(":<module>")
                        or (row["read"], registries[row["register"], row["read"], row["handler"]][1]) in reached_gap_sites]
            selected_profile = profile == args["profile"]
            (primary if selected_profile else other).update(paths)
            if not selected_profile:
                other.update(r["handler"] for r in retained)
                continue
            origin = "pyproject.toml" if label.startswith("console:") else label.removeprefix("script:") if label.startswith("script:") else "explicit"
            roots.append({"root": label, "entry": entry, "profile": profile, "origin": origin})
            visible_gaps = {(extraction.owners.get(node, node), loc, reason)
                            for node, loc in unresolved for reason in extraction.gaps[node, loc]}
            for owner, loc, reason in sorted(visible_gaps):
                gaps.append(dict(root=label, owner=owner, site=loc, reason=reason))
            initial_results = len(results)
            for dest, locations in paths.items():
                loaded = dest.startswith("load:")
                if loaded:
                    dest = "file:" + dest[5:]
                if not target or dest == target:
                    relation = "loads-file" if loaded else "requires-file" if dest.startswith("file:") else "reachable"
                    declared = [location for _, _, location in loaders.values() if location in locations]
                    miss_sites = [span for span in locations if span in cache_sites]
                    results.append(dict(root=label, target=dest, relationship=relation, sites=locations,
                                        **({"cache_miss_sites": miss_sites} if miss_sites else {}),
                                        evidence="declared" if declared else "inferred", declarations=declared))
            for r in retained:
                register, read, handler = (r[k] for k in ("register", "read", "handler"))
                retained_set.add(handler)
                if not target or handler == target:
                    results.append(dict(root=label, target=handler, relationship="conditionally-retained", evidence="declared",
                                        sites=paths[register] + paths[read], declarations=registries[register, read, handler]))
            if args["mode"] == "reverse" and len(results) == initial_results:
                # Keep the invocation identity until after the reachability filter.
                linked = {(extraction.owners[node], loc) for node, loc in
                          unresolved.intersection(extraction.deferred_calls.get(target, ()))}
                reason = "only general gaps" if visible_gaps else "no modeled path"
                unproved.append(dict(root=label, target=target, gap_count=len(visible_gaps),
                                     reason="target-linked gap" if linked else reason,
                                     target_gaps=[dict(owner=owner, site=loc, reason="decorated or deferred callable")
                                                  for owner, loc in sorted(linked)]))
    out = dict(version=1, status="complete", model=digest(MODEL.read_bytes()),
               extractor=digest(Path(__file__).read_bytes()), context=digest(raw), metadata=digest(pyproject),
               roots=roots, results=results, gaps=gaps, **identity)
    if suggest:
        out["dispatch_context"] = dispatch_context(idx, registrations, gaps)
    if audit is not None:
        out["proofs"] = audit
    if args["mode"] == "reverse":
        out["unproved"] = unproved
    if args["mode"] == "candidates":
        inventory = set(idx.functions) | {"file:" + path for path in idx.paths}
        for path, mod in idx.paths.items():
            dest = "file:" + path
            for scope in [primary, other]:
                if any(k.startswith(mod + ":") for k in scope):
                    scope.add(dest)
            if any(k.startswith(mod + ":") for k in observed):
                observed.add(dest)
            if any(k.startswith(mod + ":") for k in retained_set):
                retained_set.add(dest)
        groups = {}
        for dest in sorted(inventory):
            if dest in primary:
                status = "reachable"
            elif dest in retained_set:
                status = "conditionally-retained"
            elif dest in observed:
                status = "observed-only"
            elif dest in other:
                status = "other-profile-only"
            elif gaps:
                status = "gap-qualified"
            else:
                status = "outside modeled paths"
            groups[dest] = status
        out["advisory"] = True
        out["candidates"] = groups
    if (metadata.read_bytes() if metadata.is_file() else b"") != pyproject or (
            args["context"] and (root / args["context"]).read_bytes() != raw):
        raise ValueError("entry metadata or context changed during query")
    if snapshot(sources(root, dirs)) != revision:
        raise ValueError("source snapshot changed during query")
    return out


if __name__ == "__main__":
    args = json.load(sys.stdin)
    try:
        result = report(args)
    except ANALYSIS_ERRORS as error:
        result = analysis_failure(args, error)
    print(json.dumps(result, sort_keys=True))
    sys.exit(2 if result["status"] == "incomplete" else 0)
