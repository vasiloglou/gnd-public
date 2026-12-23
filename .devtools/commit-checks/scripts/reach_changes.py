"""Classify immutable Python changes for the reachability evidence gate."""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)

import argparse
import ast
from collections import Counter, defaultdict
from fnmatch import fnmatchcase
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import tokenize

from check import git


DEFINITIONS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def local_base(repo, start, original_target, current_base):
    """Carry the start snapshot forward across an upstream merge or rebase."""
    for arg in (start, original_target, current_base):
        if not re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", arg):
            raise ValueError("phase endpoints require full commit IDs")
    if git(repo, "merge-base", "--all", original_target, start).decode().split() != [original_target]:
        raise ValueError("phase start does not descend from recorded upstream base")
    if original_target == current_base:
        return start
    if git(repo, "merge-base", "--all", original_target, current_base).decode().split() != [original_target]:
        raise ValueError("upstream history changed; re-establish phase attribution")
    return git(repo, "merge-tree", "--write-tree", "--merge-base=" + original_target,
               start, current_base).decode().strip()


def inventory(repo, revision):
    tree = git(repo, "rev-parse", "--verify", "--end-of-options", revision + "^{tree}").decode().strip()
    files = {}
    for entry in git(repo, "ls-tree", "-rz", tree).split(b"\0"):
        if entry:
            header, path = entry.split(b"\t", 1)
            mode, _, blob = header.split()
            if mode in (b"100644", b"100755") and path.endswith(b".py"):
                files[os.fsdecode(path)] = blob.decode()
    return files


def scope(policy):
    if not isinstance(policy, dict) or set(policy) - {"threshold", "include", "exclude"}:
        raise ValueError("expected classifier policy object with threshold, include or exclude")
    threshold = policy.get("threshold", 30)
    if type(threshold) is not int or threshold <= 0:
        raise ValueError("threshold must be a positive integer")
    include, exclude = policy.get("include", ["."]), policy.get("exclude", [])
    for field in (include, exclude):
        if not isinstance(field, list) or any(not isinstance(x, str) or not x
                or PurePosixPath(x).is_absolute() or ".." in PurePosixPath(x).parts for x in field):
            raise ValueError("include and exclude must contain repository-relative paths")
    if not include:
        raise ValueError("empty source scope")
    patterns = {str(PurePosixPath(g)) for g in exclude}
    patterns.update(g[3:] for g in tuple(patterns) if g.startswith("**/"))
    def selected(path):
        return (any(PurePosixPath(path).is_relative_to(d) for d in include)
                and not any(fnmatchcase(str(part), g.rstrip("/"))
                            for g in patterns for part in (PurePosixPath(path), *PurePosixPath(path).parents)))
    return threshold, selected


def changes(repo, old, new):
    lines = [set(), set()]
    if old == new:
        return lines
    patch = git(repo, "diff", "--no-color", "--text", "--no-ext-diff", "--no-textconv", "--diff-algorithm=myers",
                "--no-indent-heuristic", "--unified=0", "--inter-hunk-context=0", old, new)
    for hunk in re.finditer(rb"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", patch, re.M):
        for side in (0, 1):
            start, count = hunk.groups()[2 * side:2 * side + 2]
            lines[side].update(range(int(start), int(start) + int(count or 1)))
    return lines


class Source:
    def __init__(self, repo, blob, path):
        data = git(repo, "cat-file", "blob", blob)
        if re.search(rb"\r(?!\n)", data):
            raise ValueError(f"{path}: bare CR line endings cannot be anchored to Git hunks")
        self.tree = ast.parse(data, filename=path)
        self.defs = {}
        self.statements = {}
        self.signatures = set()
        self.code = set()
        self.length = len(data.splitlines())
        for t in tokenize.tokenize(io.BytesIO(data).readline):
            if (t.type in (tokenize.NAME, tokenize.NUMBER, tokenize.OP, tokenize.STRING)
                    or tokenize.tok_name[t.type].startswith(("FSTRING_", "TSTRING_"))):
                self.code.update(n for n, part in enumerate(t.string.split('\n'), t.start[0]) if part.strip())
        self.visit(self.tree, "")

    def visit(self, node, owner, previous=None):
        if isinstance(node, DEFINITIONS):
            owner = ".".join(filter(None, (owner, node.name)))
            # Only an adjacent property/setter pair in a class shares a Python name.
            if (isinstance(previous, ast.FunctionDef) and isinstance(node, ast.FunctionDef)
                    and self.defs.get(owner) is previous
                    and [ast.unparse(d) for d in previous.decorator_list] == ["property"]
                    and [ast.unparse(d) for d in node.decorator_list] == [node.name + ".setter"]):
                owner += ".setter"
            if owner in self.defs:
                raise ValueError(f"ambiguous definition: {owner}")
            self.defs[owner] = node
            first = min([node.lineno] + [d.lineno for d in node.decorator_list])
            self.signatures.update(range(first, node.body[0].lineno))
        elif isinstance(node, ast.stmt):
            for n in range(node.lineno, node.end_lineno + 1):
                self.statements[n] = (owner, node)
        sibling = None
        for child in ast.iter_child_nodes(node):
            self.visit(child, owner, sibling)
            if isinstance(node, ast.ClassDef):
                sibling = child

    def anchors(self, changed, surviving):
        by_owner = defaultdict(list)
        for n in sorted((changed & self.code) - self.signatures):
            owner, stmt = self.statements.get(n, ("", None))
            while owner and owner not in surviving:
                owner = owner.rpartition(".")[0]
            if owner and isinstance(self.defs[owner], FUNCTIONS):
                by_owner[owner].append(dict(line=n, span=[stmt.lineno, stmt.end_lineno], construct=type(stmt).__name__))
        return by_owner


def arms(definition):
    found = defaultdict(list)
    def visit(node, parent):
        groups = []
        if isinstance(node, (ast.If, ast.While, ast.For, ast.AsyncFor)):
            expr = getattr(node, "test", None) or node.iter
            key = (type(node).__name__, ast.dump(expr))
            groups = [(key + (field,), getattr(node, field)) for field in ("body", "orelse")]
        elif isinstance(node, ast.Match):
            groups = [(("case", ast.dump(node.subject), ast.dump(c.pattern), ast.dump(c.guard) if c.guard else ""), c.body)
                      for c in node.cases]
        elif isinstance(node, (ast.Try, ast.TryStar)):
            groups = [((type(node).__name__, field), getattr(node, field)) for field in ("body", "orelse", "finalbody")]
            groups += [(("except", ast.dump(h.type) if h.type else "*"), h.body) for h in node.handlers]
        if groups:
            for key, body in groups:
                if body:
                    path = parent + (key,)
                    found[path].append([body[0].lineno, body[-1].end_lineno])
                    for item in body:
                        visit(item, path)
        elif not isinstance(node, DEFINITIONS):
            for child in ast.iter_child_nodes(node):
                visit(child, parent)
    for stmt in definition.body:
        visit(stmt, ())
    return found


def paired_paths(old, new):
    """Map old paths to identical paths, unique exact renames or absence."""
    gone, arrived = old.keys() - new.keys(), new.keys() - old.keys()
    counts = Counter(old[p] for p in gone)
    destinations = defaultdict(list)
    for p in arrived:
        destinations[new[p]].append(p)
    paired = {p: p for p in old.keys() & new.keys()}
    for path in gone:
        matches = destinations[old[path]]
        paired[path] = matches[0] if counts[old[path]] == 1 and len(matches) == 1 else None
    return paired


def root_paths(repo, base, head, roots):
    """Return path-level observations; symbol resolution belongs to the verifier."""
    old, new = inventory(repo, base), inventory(repo, head)
    paired = paired_paths(old, new)
    return [{"root": root, "base_path": path, "base_blob": old.get(path),
             "head_path": paired.get(path), "head_blob": new.get(paired.get(path))}
            for root, path in sorted(roots.items())]


def classify_changes(repo, base, head, *, policy, declared_removals=()):
    threshold, selected = scope(policy)
    old, new = inventory(repo, base), inventory(repo, head)
    for directory in policy.get("include", []):
        if directory != "." and not any(PurePosixPath(p).is_relative_to(directory) for p in old.keys() | new.keys()):
            raise ValueError(f"include directory has no Python sources at either endpoint: {directory}")
    paired = paired_paths(old, new)
    rows, matched = [], set()
    declarations = list(declared_removals)
    for path, blob in sorted(old.items()):
        if not selected(path):
            continue
        after = paired[path]
        newblob = new.get(after) if after and selected(after) else None
        if blob == newblob:
            continue
        before = Source(repo, blob, path)
        later = Source(repo, newblob, after) if newblob else None
        removed, added = changes(repo, blob, newblob) if later else (set(range(1, before.length + 1)), set())
        def emit(kind, name, span, anchors=(), additions=0, removals=0):
            growth = kind == "growth"
            rows.append(dict(kind=kind, side="head" if growth else "base", path=after if growth else path,
                             name=name, span=span, old_blob=blob, new_blob=newblob,
                             anchors=list(anchors), added=additions, removed=removals))
        surviving = {n for n in before.defs if later and n in later.defs
                     and type(before.defs[n]) is type(later.defs[n])}
        left = before.anchors(removed, surviving)
        right = later.anchors(added, surviving) if later else {}
        if not later:
            emit("deleted_module", "", [1, max(1, before.length)])
        for name, node in before.defs.items():
            span = [node.lineno, node.end_lineno]
            if name not in surviving:
                emit("deleted_definition", name, span)
            elif isinstance(node, FUNCTIONS):
                additions, removals = right[name], left[name]
                current = later.defs[name]
                if len(additions) >= threshold:
                    emit("growth", name, [current.lineno, current.end_lineno], additions, len(additions), len(removals))
                if len(removals) >= threshold:
                    emit("removed_lines", name, span, removals, len(additions), len(removals))
                if ast.dump(node) == ast.dump(current):
                    continue
                old_arms, new_arms = arms(node), arms(current)
                for key, spans in old_arms.items():
                    if len(spans) != 1 or len(new_arms[key]) != 1:
                        for arm in spans:
                            emit("removed_arm", name, arm)
        for i, declaration in enumerate(declarations):
            if declaration["path"] == path:
                start, end = declaration["span"]
                if 1 <= start <= end <= before.length and (overlap := sorted(n for n in removed & before.code if start <= n <= end)):
                    for owner in sorted({max((name for name, node in before.defs.items()
                                              if node.lineno <= n <= node.end_lineno), key=len, default="")
                                         for n in overlap}):
                        emit("declared_removal", owner, [start, end])
                    matched.add(i)
    if len(matched) != len(declarations):
        raise ValueError("declared removal does not overlap removed in-scope base source")
    return sorted(rows, key=lambda r: (r["side"], r["path"], r["name"], r["span"], r["kind"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("--policy", type=json.loads, default={})
    parser.add_argument("--declared-removals", type=json.loads, default=[])
    args = parser.parse_args()
    try:
        print(json.dumps(classify_changes(Path.cwd(), args.base, args.head, policy=args.policy,
                                          declared_removals=args.declared_removals), sort_keys=True))
    except (OSError, SyntaxError, ValueError, KeyError, TypeError, tokenize.TokenError) as exc:
        parser.exit(2, f"{exc}\n")
