"""Review staged or cumulative Python regex calls against a protected target."""

import ast
from collections import Counter, defaultdict
from functools import cache
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import symtable
import sys
import tempfile
import tokenize
from typing import NamedTuple


POLICY = ".devtools/regex-review.json"
FLAGS_SLOT = {"compile": 2, "match": 3, "fullmatch": 3, "search": 3, "findall": 3,
              "finditer": 3, "split": 4, "sub": 5, "subn": 5}


class Pending(NamedTuple):
    repo: Path
    objects: str


def git(repo, *args, optional=False):
    env = None
    if isinstance(repo, Pending):
        env = dict(os.environ, GIT_OBJECT_DIRECTORY=repo.objects,
                   GIT_AUTHOR_NAME="commit checks", GIT_AUTHOR_EMAIL="checks@invalid",
                   GIT_COMMITTER_NAME="commit checks", GIT_COMMITTER_EMAIL="checks@invalid")
        repo = repo.repo
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True, env=env)
    if optional and result.returncode == 1:
        return None
    if result.returncode:
        raise ValueError(f"git {args[0]} failed: {os.fsdecode(result.stderr).strip()}")
    return result.stdout


def staged_compare(repo, prefix, *, target, head, tree, parents):
    """Keep the synthetic tip private, including for pending octopus merges."""
    objects = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects")
    with tempfile.TemporaryDirectory(prefix="regex-review-") as directory:
        info = Path(directory) / "info"
        info.mkdir()
        (info / "alternates").write_bytes(objects)
        view = Pending(repo, directory)
        args = [arg for parent in (head, *parents) for arg in ("-p", parent)]
        tip = git(view, "commit-tree", tree, *args, "-m", "staged comparison").decode().strip()
        return compare(view, prefix, target=target, tip=tip, tree=tree)


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON key")
    return fields


def locations(repo, prefix):
    key = hashlib.sha256(str(prefix).encode()).hexdigest()
    directory = Path("devtools/regex-review") / key
    paths = [git(repo, "rev-parse", "--path-format=absolute", option).removesuffix(b"\n")
             for option in ("--git-common-dir", "--git-dir")]
    common, local = (Path(os.fsdecode(path)).resolve(strict=True) for path in paths)
    return common, common / directory / "selection.json", local / directory / "binding.json"


def target_record(repo, common, prefix, ref):
    if not isinstance(ref, str) or not ref.startswith(("refs/heads/", "refs/remotes/")):
        raise ValueError("choose a fully qualified integration ref")
    git(repo, "check-ref-format", ref)
    if (git(repo, "symbolic-ref", "-q", ref, optional=True) is not None
            or git(repo, "symbolic-ref", "-q", "HEAD", optional=True) == os.fsencode(ref) + b"\n"):
        raise ValueError("choose a direct ref other than the current branch")
    commit = git(repo, "show-ref", "--verify", "--hash", ref).decode().strip()
    if git(repo, "cat-file", "-t", commit) != b"commit\n":
        raise ValueError(f"{ref} must name a commit")
    return dict(version=1, repository=str(common), prefix=str(prefix), ref=ref, commit=commit)


def read_record(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or invalid {path.name}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    except ValueError as exc:
        raise ValueError(f"invalid {path.name}: {exc}") from exc
    if not isinstance(value, dict) or type(value.get("version")) is not int:
        raise ValueError(f"invalid {path.name}")
    return value


def present(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def bind_target(repo, prefix, *, ref):
    common, selection, binding = locations(repo, prefix)
    record = target_record(repo, common, prefix, ref)
    if present(selection) and read_record(selection).get("ref") != ref:
        raise ValueError("remove the existing enrollment before changing the selected ref")
    for path in (selection, binding):
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as scratch:
            staged = Path(scratch) / path.name
            staged.write_text(json.dumps(record) + "\n", encoding="utf-8")
            staged.replace(path)
    print(f"Bound regex review to {ref} at {record['commit']}")


def resolve_target(repo, prefix, *, head, tree):
    common, selection, binding = locations(repo, prefix)
    if not any(present(path) for path in (selection, binding)):
        name = (prefix / POLICY).as_posix()
        if any(rev and git(repo, "--literal-pathspecs", "ls-tree", "-z", rev, "--", name)
               for rev in (head, tree)):
            raise ValueError(f"{POLICY} needs a trusted target")
        return None
    selected = read_record(selection)
    current = target_record(repo, common, prefix, selected.get("ref"))
    if selected != current or read_record(binding) != current:
        raise ValueError("stale or mismatched regex target binding")
    return current["commit"]


def read_policy(data: bytes) -> dict:
    policy = json.loads(data.decode("utf-8"), object_pairs_hook=unique_fields)
    if (not isinstance(policy, dict) or set(policy) != {"version", "roots", "inventory", "decisions"}
            or type(policy["version"]) is not int or policy["version"] != 1):
        raise ValueError(f"{POLICY} needs a version 1 policy")
    for field in ("roots", "inventory"):
        paths = policy[field]
        if not isinstance(paths, list) or not paths:
            raise ValueError(f"{POLICY} needs {field}")
        for name in paths:
            if field == "roots" and name == ".":
                continue
            if (not isinstance(name, str) or not name.strip() or "\\" in name or "\0" in name
                    or any(part in {"", ".", ".."} for part in name.split("/"))):
                raise ValueError(f"invalid path in {POLICY} {field}")
        if len(set(paths)) != len(paths):
            raise ValueError(f"duplicate path in {POLICY} {field}")
    if not isinstance(policy["decisions"], list):
        raise ValueError("decisions must be a list")
    seen = set()
    for row in policy["decisions"]:
        validate_decision(row, policy["roots"])
        key = identity(row)
        if key in seen:
            raise ValueError("duplicate decision")
        seen.add(key)
    return policy


def validate_decision(row, roots):
    fields = {"path", "symbol", "operation", "pattern", "flags", "max_count", "owner", "rationale", "review"}
    if not isinstance(row, dict) or set(row) != fields:
        raise ValueError("invalid decision fields")
    for name in fields - {"pattern", "flags", "max_count"}:
        if not isinstance(row[name], str) or not row[name].strip():
            raise ValueError(f"invalid decision {name}")
    path = row["path"]
    if (not path.endswith(".py") or "\\" in path or "\0" in path
            or any(part in {"", ".", ".."} for part in path.split("/"))
            or not any(root == "." or path.startswith(root + "/") for root in roots)):
        raise ValueError("invalid decision path")
    if row["symbol"] != "<module>" and any(
            not part.isidentifier() and part not in {"<lambda>", "<comp>"}
            for part in row["symbol"].split(".")):
        raise ValueError("invalid qualified symbol")
    if row["operation"] not in FLAGS_SLOT:
        raise ValueError("unsupported decision operation")
    if type(row["max_count"]) is not int or row["max_count"] < 1:
        raise ValueError("invalid max_count")
    pattern, flags = row["pattern"], row["flags"]
    if (not isinstance(flags, dict) or set(flags) != {"int"}
            or type(flags["int"]) is not int or flags["int"] < 0):
        raise ValueError("invalid flags")
    if not isinstance(pattern, dict) or len(pattern) != 1:
        raise ValueError("expected one literal pattern")
    kind, value = next(iter(pattern.items()))
    if not isinstance(value, str) or kind not in ("bytes", "str"):
        raise ValueError("invalid pattern literal")
    if kind == "bytes" and (len(value) % 2 or any(c not in "0123456789abcdef" for c in value)):
        raise ValueError("invalid pattern hex")


def identity(row):
    pattern, flags = row["pattern"], row["flags"]
    if isinstance(pattern, dict):
        kind, value = next(iter(pattern.items()))
        pattern = (kind, bytes.fromhex(value) if kind == "bytes" else value)
        flags = ("int", flags["int"])
    return (row["path"], row["symbol"], row["operation"], pattern, flags, row.get("uncertain", False))


# Bindings are sets of possible imports. None denotes a non-import or absent binding.
FLAGS = {"NOFLAG": 0, "T": 1, "TEMPLATE": 1, "I": 2, "IGNORECASE": 2, "L": 4, "LOCALE": 4,
         "M": 8, "MULTILINE": 8, "S": 16, "DOTALL": 16, "U": 32, "UNICODE": 32,
         "X": 64, "VERBOSE": 64, "DEBUG": 128, "A": 256, "ASCII": 256}
UNKNOWN = frozenset({None})


def resolved(node, bindings):
    if isinstance(node, ast.Name):
        return bindings.get(node.id, UNKNOWN)
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return {node.attr if name == "re" else None for name in bindings.get(node.value.id, UNKNOWN)}
    return UNKNOWN


def argument_key(node, *, kind, bindings) -> tuple:
    if node is None and kind == "flags":
        return ("int", 0)
    if isinstance(node, ast.Constant):
        value = node.value
        if kind == "pattern" and type(value) in (str, bytes):
            return (type(value).__name__, value)
        if kind == "flags" and type(value) is int and value >= 0:
            return ("int", value)
    if kind == "flags":
        values = {FLAGS.get(name) for name in resolved(node, bindings)}
        if len(values) == 1 and None not in values:
            return ("int", values.pop())
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            left, right = (argument_key(part, kind=kind, bindings=bindings) for part in (node.left, node.right))
            if left[0] == right[0] == "int":
                return ("int", left[1] | right[1])
    return ("unresolved", ast.dump(node) if node is not None else "missing")


def arguments(node, operation):
    """Select argument expressions before evaluating any of their bindings."""
    keywords = {item.arg: item.value for item in node.keywords}
    slot = FLAGS_SLOT[operation] - 1
    positional = node.args
    pattern = positional[0] if positional else keywords.get("pattern")
    if (pattern is None or None in keywords or len(keywords) != len(node.keywords)
            or any(isinstance(arg, ast.Starred) for arg in positional)
            or positional and "pattern" in keywords or len(positional) > slot and "flags" in keywords):
        return ("unresolved", tuple(ast.dump(arg) for arg in [*positional, *node.keywords])), None
    flags = positional[slot] if len(positional) > slot else keywords.get("flags")
    return argument_key(pattern, kind="pattern", bindings={}), flags


_COMPS = {ast.ListComp: "listcomp", ast.SetComp: "setcomp",
          ast.DictComp: "dictcomp", ast.GeneratorExp: "genexpr"}


def _target_names(target):
    if isinstance(target, ast.Name):
        yield target.id
    elif isinstance(target, ast.Starred):
        yield from _target_names(target.value)
    elif isinstance(target, (ast.List, ast.Tuple)):
        for item in target.elts:
            yield from _target_names(item)


def _children(table):
    # Generic declarations and deferred annotations introduce compiler scopes
    # between a definition and its lexical parent.
    for child in table.get_children():
        if child.get_type() in ("function", "class"):
            yield child
        else:
            yield from _children(child)


class _Scope:
    """A lexical owner, distinct even for two definitions with the same name."""

    def __init__(self, node, tables, parent=None):
        self.node = node
        self.tables = tables
        self.module = parent.module if parent else self
        self.outer = parent
        while self.outer and isinstance(self.outer.node, ast.ClassDef):
            self.outer = self.outer.outer
        self.private = parent.private if parent else ""
        if isinstance(node, ast.ClassDef):
            self.private = node.name.lstrip("_")
        self.targets = None
        self.parameters = {self.spelling(param.name) for param in getattr(node, "type_params", ())}
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            args = node.args
            self.parameters.update(self.spelling(arg.arg) for arg in (
                *args.posonlyargs, *args.args, *args.kwonlyargs, args.vararg, args.kwarg) if arg)
        self.ambiguous = len(tables) != 1
        self.writes = defaultdict(list)
        self.imports = set()
        self.children = defaultdict(list)
        for table in tables:
            for child in _children(table):
                key = child.get_type(), child.get_lineno(), child.get_name()
                self.children[key].append(child)
        self.names = ()
        if parent:
            name = "<comp>" if type(node) in _COMPS else getattr(node, "name", "<lambda>")
            self.names = (*parent.names, name)

    def spelling(self, name):
        # symtable uses the class-mangled spelling even in method bodies.
        if self.private and name.startswith("__") and not name.endswith("__"):
            return "_" + self.private + name
        return name

    def child(self, node, line):
        kind = "class" if isinstance(node, ast.ClassDef) else "function"
        name = _COMPS.get(type(node), getattr(node, "name", "lambda"))
        tables = self.children.get((kind, line, name), ())
        # PEP 709 leaves the target lexical even when there is no child
        # table. Nested lambdas then appear directly under our table.
        inline = type(node) in (ast.ListComp, ast.SetComp, ast.DictComp) and sys.version_info >= (3, 12)
        child = _Scope(node, self.tables if inline else tables, self)
        if type(node) in _COMPS:
            child.targets = {child.spelling(name) for g in node.generators for name in _target_names(g.target)}
        return child

    def owners(self, name):
        if self is self.module:
            return {self}
        if self.targets is not None:
            # A walrus in a comprehension binds in the containing scope.
            return {self} if name in self.targets else self.outer.owners(name)
        # Even when two lambdas share a line, each AST identifies its own
        # parameters. Never lend a sibling an outer binding through one.
        if name in self.parameters:
            return {self}
        owners = set()
        for table in self.tables:
            try:
                symbol = table.lookup(name)
            except KeyError:
                # An inlined child or a deferred annotation can be the only
                # reference to this spelling.
                owners.update(self.outer.owners(name))
                continue
            if symbol.is_global():
                owners.add(self.module)
            elif symbol.is_free() or symbol.is_nonlocal():
                owners.update(self.outer.owners(name))
            else:
                owners.add(self)
        return owners or {self, *self.outer.owners(name)}


class _Syntax(ast.NodeVisitor):
    """Both passes use the same lexical boundaries and store sites."""

    def block(self, nodes):
        for node in nodes:
            if node is not None:
                self.visit(node)

    def visit_Import(self, node):
        for item in node.names:
            module = item.name if item.asname else item.name.partition(".")[0]
            self.bind(item, item.asname or module, "re" if module == "re" else None)

    def visit_ImportFrom(self, node):
        for item in node.names:
            if item.name != "*":
                supported = not node.level and node.module == "re" and (item.name in FLAGS_SLOT or item.name in FLAGS)
                self.bind(item, item.asname or item.name, item.name if supported else None)

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.bind(node, node.id)

    def visit_MatchAs(self, node):
        self.generic_visit(node)
        if node.name:
            self.bind(node, node.name)

    visit_MatchStar = visit_MatchAs

    def visit_MatchMapping(self, node):
        self.generic_visit(node)
        if node.rest:
            self.bind(node, node.rest)

    def visit_ExceptHandler(self, node):
        if node.type:
            self.visit(node.type)
        if node.name:
            self.bind(node, node.name)
        self.block(node.body)

    def visit_AnnAssign(self, node):
        if node.value:
            self.visit(node.value)
        if node.value or not isinstance(node.target, ast.Name):
            self.visit(node.target)
        self.annotation(node.annotation)

    def annotation(self, node):
        self.visit(node)

    def visit_arguments(self, node):
        self.block([*node.defaults, *node.kw_defaults])
        for arg in (*node.args, *node.posonlyargs, node.vararg, *node.kwonlyargs, node.kwarg):
            if arg and arg.annotation:
                self.visit(arg.annotation)

    def visit_FunctionDef(self, node):
        self.block(node.decorator_list)
        self.block(getattr(node, "type_params", ()))
        self.visit(node.args)
        if node.returns:
            self.visit(node.returns)
        self.bind(node, node.name)
        self.nested(node, node.body)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self.block(node.decorator_list)
        self.block(getattr(node, "type_params", ()))
        self.block([*node.bases, *node.keywords])
        self.nested(node, node.body)
        self.bind(node, node.name)

    def visit_Lambda(self, node):
        self.visit(node.args)
        self.nested(node, [node.body])

    def visit_ListComp(self, node):
        first, *rest = node.generators
        self.visit(first.iter)
        body = [first.target, *first.ifs]
        for generator in rest:
            body.extend([generator.iter, generator.target, *generator.ifs])
        body.extend([node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt])
        self.nested(node, body)

    visit_DictComp = visit_SetComp = visit_GeneratorExp = visit_ListComp


class _Index(_Syntax):
    """Index imports and the set of bindings each subtree can write."""

    def __init__(self, tree, table, lines):
        self.scope = _Scope(tree, [table])
        self.scopes = {tree: self.scope}
        self.lines = lines
        self.effects = {}
        self.external = {}
        self.changed = set()
        self.visit(tree)

    def visit(self, node):
        parent, self.changed = self.changed, set()
        super().visit(node)
        if self.changed:
            self.effects[node] = self.changed
            parent.update(self.changed)
        self.changed = parent

    def bind(self, node, name, value=None):
        name = self.scope.spelling(name)
        for owner in self.scope.owners(name):
            owner.writes[name].append((node, self.scope, value))
            if value is not None:
                owner.imports.add(name)
            self.changed.add((owner, name, value))

    def nested(self, node, body):
        parent = self.scope
        self.scope = self.scopes[node] = parent.child(node, self.lines.get(node, node.lineno))
        enclosing, self.changed = self.changed, set()
        self.block(body)
        self.external[node] = {key for key in self.changed if key[0] is not self.scope}
        enclosing.update(self.external[node])
        self.changed = enclosing
        self.scope = parent


class _Reader(_Syntax):
    """Classify calls once, retaining definite writes only within their suite."""

    def __init__(self, index, path):
        self.index = index
        self.path = path
        self.scope = index.scope
        self.known = {}
        self.rows = []
        self.deferred = set()

    def get(self, name, default):
        # Mapping interface for resolved() and argument_key().
        values = set()
        name = self.scope.spelling(name)
        owners = self.scope.owners(name)
        for owner in owners:
            key = owner, name
            if isinstance(owner.node, ast.ClassDef) and key not in self.known:
                # LOAD_NAME falls back to globals before a class-local store.
                key = owner.module, name
            values.update(self.known.get(key, default))
        if self.scope.ambiguous or len(owners) > 1:
            values.add(None)
        return values

    def bind(self, node, name, value=None):
        name = self.scope.spelling(name)
        for owner in self.scope.owners(name):
            key = owner, name
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Del) and isinstance(owner.node, ast.ClassDef):
                self.known.pop(key, None)
            else:
                self.known[key] = {value}

    def invalidate(self, writes):
        # Only the incoming binding and imports in this region can reach
        # its suites. An unrelated later import cannot supply an earlier call.
        for owner, name, value in writes:
            key = owner, name
            values = self.known.get(key, UNKNOWN) | {None, value}
            if isinstance(owner.node, ast.ClassDef):
                values = values | self.known.get((owner.module, name), UNKNOWN)
            self.known[key] = values

    def delayed(self, node):
        owner = self.scope.outer
        while owner:
            for name in owner.imports:
                for site, origin, value in owner.writes[name]:
                    if origin is owner and (site.lineno, site.col_offset) <= (node.lineno, node.col_offset):
                        continue
                    if self.known.get((owner, name)) != {value}:
                        self.invalidate([(owner, name, value)])
            owner = owner.outer

    def nested(self, node, body):
        parent, outer = self.scope, self.known
        self.scope = self.index.scopes[node]
        self.known = outer.copy()
        external = self.index.external[node]
        if self.scope.targets is not None:
            # The iterable may be empty, or the body may run repeatedly.
            self.invalidate(external)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.GeneratorExp)):
            # A delayed read can see a later store or a write from another
            # scope. Keep a stable import definite, even across many closures.
            self.delayed(node)
            self.deferred.update(external)
        self.block(body)
        self.deferred = {write for write in self.deferred if write[0] is not self.scope}
        self.scope, self.known = parent, outer
        self.invalidate(external)

    def visit_Assign(self, node):
        self.visit(node.value)
        self.block(node.targets)

    def visit_NamedExpr(self, node):
        self.visit(node.value)
        self.visit(node.target)

    def visit_AugAssign(self, node):
        if isinstance(node.target, ast.Name):
            self.visit_NamedExpr(node)
        else:
            self.visit(node.target)
            self.visit(node.value)

    def annotation(self, node):
        # Function-local variable annotations never assign a value.
        if isinstance(self.scope.node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            self.suite([node])
        else:
            self.visit(node)

    def visit_Dict(self, node):
        for key, value in zip(node.keys, node.values):
            self.block([key, value])

    def suite(self, nodes):
        saved = self.known
        self.known = saved.copy()
        self.block(nodes)
        self.known = saved

    def optional(self, nodes):
        self.suite(nodes)
        for node in nodes:
            self.invalidate(self.index.effects.get(node, ()))

    def visit_BoolOp(self, node):
        self.visit(node.values[0])
        self.optional(node.values[1:])

    def visit_Compare(self, node):
        self.visit(node.left)
        self.visit(node.comparators[0])
        self.optional(node.comparators[1:])

    def visit_Assert(self, node):
        self.visit(node.test)
        if node.msg:
            self.optional([node.msg])

    def visit_IfExp(self, node):
        self.visit(node.test)
        self.invalidate(self.index.effects.get(node, ()))
        self.suite([node.body])
        self.suite([node.orelse])

    def visit_If(self, node):
        self.invalidate(self.index.effects.get(node, ()))
        self.suite([node.test])
        self.suite(node.body)
        self.suite(node.orelse)

    visit_While = visit_If

    def visit_For(self, node):
        self.invalidate(self.index.effects.get(node, ()))
        self.suite([node.iter])
        self.suite([node.target, *node.body])
        self.suite(node.orelse)

    visit_AsyncFor = visit_For

    def visit_With(self, node):
        self.invalidate(self.index.effects.get(node, ()))
        self.suite([*node.items, *node.body])

    visit_AsyncWith = visit_With

    def visit_Try(self, node):
        self.invalidate(self.index.effects.get(node, ()))
        self.suite(node.body)
        for handler in node.handlers:
            self.suite([handler])
        self.suite(node.orelse)
        self.suite(node.finalbody)

    visit_TryStar = visit_Try

    def visit_Match(self, node):
        self.invalidate(self.index.effects.get(node, ()))
        self.suite([node.subject])
        for case in node.cases:
            self.suite([case])

    def visit_Call(self, node):
        self.classify(node)
        # A call can run a delayed writer after a fresh replacement. No
        # inference about which function was called or whether it returned.
        self.invalidate((owner, name, value) for owner, name, value in self.deferred
                        if self.known.get((owner, name)) != {value})

    def classify(self, node):
        names = resolved(node.func, self)
        selected = {op: arguments(node, op) for op in sorted(names & FLAGS_SLOT.keys())}
        if not selected:
            return self.generic_visit(node)
        # The callable is already loaded. Resolve each flag at its own
        # argument position, before any subsequent argument can rebind it.
        self.visit(node.func)
        flag_nodes = {flags for _, flags in selected.values()}
        flag_keys = {None: ("int", 0)}
        for expr in [*node.args, *(item.value for item in node.keywords)]:
            if expr in flag_nodes:
                flag_keys[expr] = argument_key(expr, kind="flags", bindings=self)
            self.visit(expr)
        for operation, (pattern, flags) in selected.items():
            self.rows.append(dict(path=self.path, symbol=".".join(self.scope.names) or "<module>", operation=operation,
                                  pattern=pattern, flags=flag_keys[flags], uncertain=len(names) > 1,
                                  line=node.lineno, column=node.col_offset))
            if len(names) > 1:
                alias = node.func.id if isinstance(node.func, ast.Name) else node.func.value.id
                self.rows[-1]["reason"] = f"{alias} may be unbound or rebound. Use a dedicated import alias."


def _resolve(tree, path, source, lines):
    table = symtable.symtable(source, path, "exec")
    reader = _Reader(_Index(tree, table, lines), path)
    reader.visit(tree)
    return reader.rows


def resolve_calls(tree, *, path):
    """Resolve a supplied AST, preserving its original byte coordinates."""
    # The AST-only interface has no source for symtable. Match each original
    # scope to its structural counterpart in the rendered source. Never pair
    # symbol table siblings by their enumeration order.
    source = ast.unparse(tree)
    rendered = ast.parse(source, filename=path)
    lines = {}

    def align(original, copy):
        if type(original) is not type(copy):
            return
        if hasattr(copy, "lineno"):
            lines[original] = copy.lineno
        for field, value in ast.iter_fields(original):
            other = getattr(copy, field, None)
            if isinstance(value, ast.AST):
                align(value, other)
            elif isinstance(value, list) and isinstance(other, list):
                for item, peer in zip(value, other):
                    if isinstance(item, ast.AST):
                        align(item, peer)

    align(tree, rendered)
    return _resolve(tree, path, source, lines)


def calls(path: str, data: bytes) -> list[dict]:
    encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
    source = data.decode(encoding).replace("\r\n", "\n").replace("\r", "\n")
    tree = ast.parse(source, filename=path)
    rows = _resolve(tree, path, source, {})
    lines = source.split("\n")
    for row in rows:
        line = lines[row["line"] - 1].encode()
        row["column"] = 1 + len(line[:row["column"]].decode())
    return rows


def increases(before, after, *, decisions):
    approvals = {identity(row): row for row in decisions}
    baseline = Counter(map(identity, before))
    totals = Counter(map(identity, after))
    seen = Counter()
    for row in sorted(after, key=lambda item: (item["path"], item["line"], item["column"])):
        key = identity(row)
        seen[key] += 1
        if seen[key] > baseline[key]:
            decision = approvals.get(key, {})
            review = decision.get("review") if seen[key] <= decision.get("max_count", 0) else None
            yield dict(row, ordinal=seen[key], total=totals[key]), review


def findings(before, after, *, decisions) -> list[dict]:
    return [row for row, review in increases(before, after, decisions=decisions) if not review]


def entries(repo, rev, *paths, recursive=False):
    result = {}
    args = ("-rzt",) if recursive else ("-z",)
    for row in git(repo, "--literal-pathspecs", "ls-tree", *args, rev, "--", *paths).split(b"\0"):
        if row:
            metadata, raw = row.split(b"\t", 1)
            mode, _, oid = metadata.decode().split()
            result[os.fsdecode(raw)] = mode, oid
    return result


def regular(files, name):
    entry = files.get(name)
    if not entry or entry[0] not in ("100644", "100755"):
        raise ValueError(f"restore regular file {name}")
    return entry[1]


def blob(repo, oid, name):
    try:
        return git(repo, "cat-file", "blob", oid)
    except ValueError as exc:
        raise ValueError(f"fetch missing blob for {name}: {exc}") from exc


def scan(repo, prefix, rev, policy):
    files = entries(repo, rev, *([str(prefix)] if prefix.parts else []), recursive=True)
    rows = []
    for root in policy["roots"]:
        directory = prefix / root
        for part in (directory, *directory.parents):
            if str(part) in files and files[str(part)][0] != "040000":
                raise ValueError(f"restore tree at {part}")
    for name in policy["inventory"]:
        blob(repo, regular(files, str(prefix / name)), name)
    for path, (mode, oid) in files.items():
        # Recursive ls-tree with -t also emits the ancestors of a nested prefix.
        if mode == "040000":
            continue
        name = Path(path).relative_to(prefix)
        if not any(name.is_relative_to(root) for root in policy["roots"]):
            continue
        if mode == "160000":
            raise ValueError(f"cannot review gitlink {path}")
        if path.endswith(".py"):
            data = blob(repo, regular(files, path), path)
            try:
                rows.extend(calls(str(name), data))
            except (ValueError, LookupError, SyntaxError, RecursionError) as exc:
                raise ValueError(f"repair Python source {name}: {exc}") from exc
    return rows


@cache
def inventory_entry(repo, rev, path):
    entry = entries(repo, rev, path).get(path)
    if entry and entry[0] != "160000":
        try:
            git(repo, "cat-file", "-e", entry[1])
        except ValueError as exc:
            raise ValueError(f"fetch missing inventory object for {path}") from exc
    return entry


def ancestry(repo, *revisions):
    history = git(repo, "rev-list", "--topo-order", "--parents", *revisions)
    for row in history.decode().splitlines():
        commit, *parents = row.split()
        yield commit, parents


def historical_entry(repo, bases, *, path):
    """Return the last shared inventory value or mark incomparable changes."""
    values = {inventory_entry(repo, rev, path) for rev in bases}
    if len(values) == 1:
        return values.pop()
    # Children precede their parents. Once a change survives, none of its
    # ancestors can survive, even along a different branch of the graph.
    superseded = set()
    surviving = set()
    for commit, parents in ancestry(repo, *bases):
        if commit not in superseded:
            value = inventory_entry(repo, commit, path)
            if not parents and value is None:
                continue
            if parents and all(inventory_entry(repo, p, path) == value for p in parents):
                continue
            surviving.add(value)
        superseded.update(parents)
    return surviving.pop() if len(surviving) == 1 else Ellipsis


def merge_bases(repo, target, commit):
    result = git(repo, "merge-base", "--all", target, commit, optional=True)
    return result.decode().split() if result else []


def inventory_events(repo, *, target, tip, base, paths) -> list[dict]:
    events = {path: dict(path=path, changed=False, history=False, uncertain=set()) for path in paths}
    for path in paths:
        events[path]["changed"] = inventory_entry(repo, base, path) != inventory_entry(repo, tip, path)
    for commit, parents in ancestry(repo, tip, "^" + target):
        bases = parents
        if len(parents) > 1:
            bases = merge_bases(repo, target, commit)
        for path, event in events.items():
            previous = historical_entry(repo, bases, path=path) if bases else None
            current = inventory_entry(repo, commit, path)
            if previous is Ellipsis:
                event["uncertain"].update(bases)
            elif previous != current:
                event["history"] = True
    return list(events.values())


def compare(repo, prefix, *, target, tip, tree) -> int:
    name = str(prefix / POLICY)
    bases = merge_bases(repo, target, tip)
    policies = {rev: entries(repo, rev, name) for rev in dict.fromkeys([target, *bases, tree])}
    if len(bases) != 1:
        if not any(policies.values()) and not isinstance(repo, Pending):
            print("regex review unselected")
            return 0
        raise ValueError("fetch history and reconcile to obtain one merge base")
    base = bases[0]
    if not policies[base] and not policies[target]:
        print("regex review pending" if policies[tree] else "regex review unselected")
        return 0
    if git(repo, "rev-parse", "--is-shallow-repository").strip() == b"true":
        raise ValueError("fetch complete protected history")
    if (not policies[base] or not policies[target]
            or regular(policies[base], name) != regular(policies[target], name)):
        raise ValueError(f"reconcile {POLICY} with the integration target")
    try:
        policy = read_policy(blob(repo, regular(policies[target], name), name))
    except ValueError as exc:
        raise ValueError(f"repair {POLICY}: {exc}") from exc
    before = scan(repo, prefix, base, policy)
    after = scan(repo, prefix, tree, policy)
    paths = {str(prefix / path): path for path in policy["inventory"]}
    for event in inventory_events(repo, target=target, tip=tip, base=base, paths=paths):
        path = event["path"]
        labels = []
        if event["changed"]:
            labels.append("changed")
        if event["history"]:
            labels.append("history")
        if event["uncertain"]:
            labels.append("uncertain bases " + " ".join(sorted(event["uncertain"])))
        if labels:
            print(f"regex inventory {', '.join(labels)}: {paths[path]}")
    status = 0
    for row, review in increases(before, after, decisions=policy["decisions"]):
        labels = []
        if review:
            labels.append("covered by " + review)
        else:
            status = 1
        if "unresolved" in (row["pattern"][0], row["flags"][0]):
            labels.append("unresolved")
        if row["uncertain"]:
            labels.append("uncertain — " + row["reason"])
        print(f"{row['path']}:{row['line']}:{row['column']} {row['symbol']} {row['operation']} "
              f"occurrence {row['ordinal']} of {row['total']}", *labels)
    return status
