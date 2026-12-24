"""Build a review-bound architecture snapshot from component facts and Git."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import subprocess
import sys
from contextlib import contextmanager
from functools import lru_cache
from tempfile import NamedTemporaryFile, TemporaryDirectory


FORMAT = "devtools-ontology/1"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encode(data: object) -> bytes:
    return (json.dumps(data, sort_keys=True, ensure_ascii=True, indent=2) + "\n").encode()


@lru_cache(maxsize=1)
def git_environment() -> dict[str, str]:
    local = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True).split()
    return {key: value for key, value in os.environ.items() if key not in local}


def git(root: Path, *args: str, selected_index: bool = False) -> bytes:
    env = dict(git_environment(), GIT_CONFIG_GLOBAL=os.devnull)
    if selected_index and "GIT_INDEX_FILE" in os.environ:
        env["GIT_INDEX_FILE"] = os.environ["GIT_INDEX_FILE"]
    return subprocess.check_output(["git", "-C", str(root), *args], env=env)


def relative_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or str(path) != value:
        raise ValueError(f"invalid repository path: {value!r}")
    return path


def build_inventory(root: Path, revision: str, prefixes: list[str], owners: dict, manual: dict) -> dict:
    scope = [relative_path(prefix) for prefix in prefixes]
    entries = git(root, "ls-tree", "-rz", "--full-tree", revision)
    inventory = {}
    matched = set()
    for entry in entries.rstrip(b"\0").split(b"\0") if entries else ():
        metadata, name = entry.split(b"\t", 1)
        mode, _, blob = metadata.decode().split()
        path = relative_path(os.fsdecode(name))
        selected = {prefix for prefix in scope if path.is_relative_to(prefix)}
        matched.update(selected)
        components = owners.get(str(path), [])
        row = {"disposition": "outside_scope"}
        if components:
            row["components"] = components
        if selected:
            row.update(disposition="unsupported", object=blob)
            if mode in {"100644", "100755"}:
                raw = git(root, "cat-file", "blob", blob)
                row["sha256"] = digest(raw)
                row["lines"] = len(raw.splitlines())
                if str(path) in manual:
                    row.update(disposition="indexed", coverage="reviewed manual", components=[manual[str(path)]])
                elif path.suffix == ".py":
                    row["disposition"] = "indexed" if components else "unresolved"
                    row["components"] = components
        inventory[str(path)] = row
    if set(scope) - matched - {PurePosixPath(".")}:
        raise ValueError("a source scope prefix has no paths in the selected Git tree")
    if owners.keys() - inventory.keys():
        raise ValueError("component facts name paths absent from the selected Git tree")
    return inventory


def mapping_state(mapping: dict, components: set[str], inventory: dict,
                  reviews: dict[str, bytes]) -> str:
    for field in ("id", "author", "reviewer", "ruling", "assertion", "responsibility", "review_sha256"):
        if not isinstance(mapping[field], str) or not mapping[field].strip():
            raise ValueError(f"mapping {field} must be a nonblank string")
    for field in ("id", "responsibility"):
        if mapping[field] != mapping[field].strip():
            raise ValueError(f"mapping {field} must not have surrounding whitespace")
    if mapping["review_sha256"] not in reviews:
        raise ValueError("the referenced review artifact is missing or changed")
    if mapping.get("disposition", "accepted") not in ("accepted", "withdrawn"):
        raise ValueError("unknown mapping disposition")
    reviewer = mapping["reviewer"]
    if reviewer.strip() == mapping["author"].strip():
        raise ValueError("accepted mappings require a distinct reviewer")
    names = mapping["components"]
    if not isinstance(names, list) or not all(isinstance(name, str) and name for name in names):
        raise ValueError("mapping components must be a list of component IDs")
    endpoints = set(names)
    relation = mapping["relation"]
    if relation == "owns":
        if len(mapping["components"]) != 1 or not mapping["responsibility"]:
            raise ValueError("ownership requires one component and a responsibility ID")
    elif relation != "delegates" or len(mapping["components"]) != 2 or len(endpoints) != 2:
        raise ValueError("delegation requires two distinct ordered component endpoints")
    evidence = mapping["evidence"]
    if not endpoints or not evidence:
        raise ValueError("accepted mappings require component endpoints and source evidence")
    current = endpoints <= components
    for locator in evidence:
        path = str(relative_path(locator["path"]))
        start, end = locator["start"], locator["end"]
        sha256 = locator["sha256"]
        if not (type(start) is int and type(end) is int and 1 <= start <= end):
            raise ValueError(f"invalid source locator: {path}")
        if len(sha256) != 64 or any(digit not in "0123456789abcdef" for digit in sha256):
            raise ValueError(f"invalid evidence digest: {path}")
        source = inventory.get(path, {})
        indexed_owners = set(source.get("components", []))
        if (source.get("sha256") != sha256 or source.get("disposition") != "indexed"
                or (indexed_owners and not endpoints & indexed_owners)):
            current = False
        elif end > source["lines"]:
            raise ValueError(f"source locator exceeds file length: {path}")
    return "active" if current else "stale"


def snapshot(root: Path, facts_bytes: bytes, mappings: list, prefixes: list,
             previous: dict | None, reviews: dict[str, bytes], *, maintenance: bool = False,
             manual: dict | None = None) -> dict:
    facts = json.loads(facts_bytes)
    revision = git(root, "rev-parse", "HEAD").decode().strip()
    if git(root, "status", "--porcelain", "--untracked-files=no"):
        raise ValueError("selected Git checkout has tracked changes")
    if facts["format"] != "devtools-facts/1" or facts["revision"] != revision:
        raise ValueError("component facts must describe the selected HEAD revision")

    rows = facts["facts"]
    listed = {row["component"] for row in rows["component_is_listed"]}
    retired = {row["component"] for row in rows.get("component_has_status", [])
               if row["status"] in {"deprecated", "duplicate-of"}}
    components = listed - retired
    owners = {}
    for row in rows["component_has_module"]:
        if row["component"] not in listed:
            raise ValueError("component module fact has an unknown endpoint")
        owners.setdefault(row["path"], set()).add(row["component"])
    owners = {path: sorted(names) for path, names in owners.items()}
    inventory = build_inventory(root, revision, prefixes, owners, manual or {})

    if previous is not None:
        if not isinstance(previous, dict) or previous.get("format") != FORMAT:
            raise ValueError("unsupported previous snapshot format")
        if previous["scope"] != sorted(set(prefixes)):
            raise ValueError("previous snapshot uses a different scope")
        prior_revision = previous["revision"]
        if not isinstance(prior_revision, str) or len(prior_revision) != len(revision) or any(
            digit not in "0123456789abcdef" for digit in prior_revision
        ):
            raise ValueError("invalid previous snapshot revision")
        git(root, "merge-base", "--is-ancestor", prior_revision, revision)
    if not isinstance(mappings, list):
        raise ValueError("mappings must be a list")
    previous = previous or {"mappings": {}, "history": []}
    last = previous["mappings"]
    history = {encode(item): item for item in previous["history"]}
    accepted = {}
    moves = renamed_paths(root, previous["revision"], revision) if maintenance and last else {}
    for mapping in mappings:
        state = mapping_state(mapping, components, inventory, reviews)
        identifier = mapping["id"]
        if identifier in accepted:
            raise ValueError(f"duplicate mapping ID: {identifier}")
        prior = last.get(identifier)
        changed = prior is None or prior["mapping"] != mapping
        withdrawal = mapping.get("disposition") == "withdrawn"
        moved = changed and prior is not None and mechanical_move(prior["mapping"], mapping, moves)
        if changed and not moved:
            rulings = [item["mapping"] for item in history.values()]
            if prior:
                rulings.append(prior["mapping"])
            if any(item["id"] == identifier and item["ruling"] == mapping["ruling"]
                   for item in rulings):
                raise ValueError(f"changed or superseded mapping needs a new review ruling: {identifier}")
            if maintenance:
                if prior and prior["mapping"]["review_sha256"] == mapping["review_sha256"]:
                    raise ValueError(f"semantic change needs a new review artifact: {identifier}")
                check_mapping_review(mapping, reviews[mapping["review_sha256"]])
            if state == "stale" and not withdrawal:
                raise ValueError(f"new mapping has an unknown endpoint or stale evidence: {identifier}")
        if withdrawal and changed:
            fields = {"disposition", "reviewer", "ruling", "review_sha256"}
            old = prior["mapping"] if prior else {}
            if (not maintenance or not prior or
                    {key: value for key, value in old.items() if key not in fields} !=
                    {key: value for key, value in mapping.items() if key not in fields}):
                raise ValueError(f"withdrawal must preserve the preceding assertion: {identifier}")
        accepted[identifier] = {"state": "withdrawn" if withdrawal else state, "mapping": mapping}
    for identifier, row in last.items():
        if identifier not in accepted:
            accepted[identifier] = row if row["state"] == "withdrawn" else {"state": "stale", "mapping": row["mapping"]}
        if accepted[identifier] != row:
            history[encode(row)] = row
    return {
        "format": FORMAT,
        "revision": revision,
        "tree": git(root, "rev-parse", f"{revision}^{{tree}}").decode().strip(),
        "facts_sha256": digest(facts_bytes),
        "scope": sorted(set(prefixes)),
        "inventory": inventory,
        "structure": facts,
        "mappings": accepted,
        "history": [history[key] for key in sorted(history)],
    }


def check_mapping_review(mapping: dict, raw: bytes) -> None:
    reviewed = {key: value for key, value in mapping.items() if key != "review_sha256"}
    expected = {
        "format": "devtools-ontology-review/1",
        "mapping_sha256": digest(encode(reviewed)),
        "author": mapping["author"],
        "reviewer": mapping["reviewer"],
        "ruling": mapping["ruling"],
        "disposition": mapping.get("disposition", "accepted"),
    }
    if json.loads(raw) != expected:
        raise ValueError(f"ruling does not bind the selected mapping: {mapping['id']}")


def renamed_paths(root: Path, old: str, new: str) -> dict[str, str]:
    fields = iter(git(root, "diff", "--name-status", "-z", "-M100%", old, new).split(b"\0")[:-1])
    moves = {}
    for status in fields:
        path = os.fsdecode(next(fields))
        if status.startswith((b"R", b"C")):
            target = os.fsdecode(next(fields))
            if status == b"R100":
                moves[path] = target
    return moves


def mechanical_move(old: dict, new: dict, moves: dict[str, str]) -> bool:
    if not moves:
        return False
    updated = [{**locator, "path": moves.get(locator["path"], locator["path"])} for locator in old["evidence"]]
    return old["evidence"] != updated and {**old, "evidence": updated} == new


@contextmanager
def selected_checkout(root: Path, staged: bool, base: str | None):
    """Materialize a clean, isolated checkout of the staged index or committed tip."""
    if not staged and base is None:
        yield root
        return
    head = git(root, "rev-parse", "--verify", "HEAD").decode().strip()
    if base:
        git(root, "merge-base", "--is-ancestor", base, head)
    selected_tree = git(root, "write-tree", selected_index=True).decode().strip() if staged else None
    env = dict(git_environment(), GIT_CONFIG_GLOBAL=os.devnull)
    with TemporaryDirectory(prefix="ontology-view-") as folder:
        checkout = Path(folder).resolve()
        subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", "--",
                        str(root), str(checkout)], env=env, check=True)
        revision = head
        if selected_tree:
            env.update(GIT_AUTHOR_DATE="2000-01-01T00:00:00Z", GIT_COMMITTER_DATE="2000-01-01T00:00:00Z")
            revision = subprocess.check_output(
                ["git", "-C", str(checkout), "-c", "user.name=dev-tools view",
                 "-c", "user.email=ontology@dev-tools.invalid", "commit-tree", selected_tree,
                 "-p", head, "-m", "Staged ontology source view"],
                env=env, text=True,
            ).strip()
        subprocess.run(["git", "-C", str(checkout), "-c", f"core.hooksPath={os.devnull}",
                        "checkout", "--quiet", "--detach", revision], env=env, check=True)
        yield checkout


def view_bytes(root: Path, path: Path) -> bytes:
    relative = relative_path(path.as_posix())
    name = root / relative
    if any(part.is_symlink() for part in (name, *name.parents) if part.is_relative_to(root)):
        raise ValueError(f"selected view file must not be a symlink: {relative}")
    return name.read_bytes()


def previous_snapshot(root: Path, path: Path, maintenance: bool) -> bytes:
    if not maintenance:
        return path.read_bytes()
    source = path.resolve()
    admin = Path(os.fsdecode(git(root, "rev-parse", "--absolute-git-dir").rstrip(b"\n"))) / "dvt-ontology"
    if source.parent == admin.resolve():
        match = re.fullmatch(r"snapshot-([a-f0-9]{64})\.json", source.name)
        raw = source.read_bytes()
        if not match or digest(raw) != match[1]:
            raise ValueError("invalid content-addressed prior ontology snapshot")
        return raw
    if source.is_relative_to(root):
        name = source.relative_to(root).as_posix()
        header = git(root, "--literal-pathspecs", "ls-tree", "HEAD", "--", name)
        if not header.startswith((b"100644 blob ", b"100755 blob ")):
            raise ValueError("an in-repository preceding snapshot must be tracked at HEAD")
        return git(root, "show", f"HEAD:{name}")
    return source.read_bytes()


def check_consultation(root: Path, data: bytes, prior_bytes: bytes) -> None:
    row = json.loads(data)
    head = row.get("head")
    if (row.get("version") != 1 or not isinstance(head, str) or len(head) not in (40, 64)
            or any(ch not in "0123456789abcdef" for ch in head)
            or not isinstance(row.get("hits"), list) or not isinstance(row.get("query"), str)
            or not row["query"].strip()):
        raise ValueError("invalid consultation receipt")
    git(root, "merge-base", "--is-ancestor", head, "HEAD")
    if "ontology" in row:
        binding = row["ontology"]
        prior = json.loads(prior_bytes)
        if (not isinstance(binding, dict) or binding.get("sha256") != digest(prior_bytes)
                or prior.get("revision") != head):
            raise ValueError("consultation refers to a different ontology snapshot")


def check_current(result: dict) -> None:
    states = {row["state"] for row in result["mappings"].values()}
    if "stale" in states:
        raise ValueError("stale reviewed mappings prevent verified publication")
    dispositions = {row["disposition"] for row in result["inventory"].values()}
    if "unresolved" in dispositions or ("indexed" in dispositions and "active" not in states):
        raise ValueError("unresolved source or missing mappings prevent verified publication")


def publish(path: Path, data: bytes) -> None:
    stream = NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Git checkout for the fact revision")
    producer = parser.add_mutually_exclusive_group(required=True)
    producer.add_argument("--facts", type=Path, help="components_index.py facts --modules JSON")
    producer.add_argument("--exporter", type=Path, help="component index script for the selected Git view")
    parser.add_argument("--mappings", type=Path, required=True, help="JSON list of reviewed mappings")
    parser.add_argument("--source", action="append", required=True, help="Git-relative source path or directory")
    parser.add_argument("--previous", type=Path, help="previous snapshot to reconcile")
    parser.add_argument("--review", type=Path, action="append", default=[],
                        help="review artifact referenced by mapping digest")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check-only", action="store_true", help="report the verified view without publishing it")
    parser.add_argument("--consultation", type=Path, help="repository-relative search receipt for maintenance")
    views = parser.add_mutually_exclusive_group()
    views.add_argument("--staged", action="store_true", help="verify the Git index in an isolated checkout")
    views.add_argument("--hook-view", action="store_true",
                       help="verify the staged or committed view supplied by commit checks")
    views.add_argument("--range-base", help="verify the committed tip against a preceding snapshot revision")
    parser.add_argument("--require-current", action="store_true",
                        help="refuse publication while any mapping has lost its reviewed evidence")
    args = parser.parse_args()
    maintenance = args.staged or args.hook_view or args.range_base is not None
    if args.check_only == (args.output is not None):
        parser.error("choose one of --output or --check-only")
    if args.range_base == "":
        parser.error("--range-base needs a Git revision")
    if (args.staged or args.hook_view) and not args.check_only:
        parser.error("staged and hook views only support --check-only")
    if maintenance and not all((args.exporter, args.previous, args.consultation)):
        parser.error("selected-view maintenance requires --exporter, --previous and --consultation")

    try:
        if args.output and args.output.is_symlink():
            raise ValueError("snapshot output must not be a symlink")
        if args.output and args.output.exists() and (
            args.previous is None or args.previous.resolve() != args.output.resolve()
        ):
            raise ValueError("replacing a snapshot requires passing it as --previous")
        root = args.root.resolve()
        prior_bytes = previous_snapshot(root, args.previous, maintenance) if args.previous else None
        previous = json.loads(prior_bytes) if prior_bytes is not None else None
        staged = args.staged
        base_arg = args.range_base
        if args.hook_view:
            hook_view = os.environ.get("DVT_COMMIT_CHECK_VIEW")
            hook_tip = os.environ.get("DVT_COMMIT_CHECK_TIP")
            if hook_view not in ("staged", "range") or hook_tip != git(root, "rev-parse", "HEAD").decode().strip():
                raise ValueError("hook view requires the commit check's selected view and tip")
            staged = hook_view == "staged"
            if not staged:
                base_arg = previous["revision"]
        if args.consultation and not maintenance:
            raise ValueError("--consultation requires a maintenance view")
        if base_arg:
            base = git(root, "rev-parse", "--verify", "--end-of-options", base_arg + "^{commit}").decode().strip()
            if not isinstance(previous, dict) or previous.get("revision") != base:
                raise ValueError("range base must match the preceding snapshot revision")
        else:
            base = None
        with selected_checkout(root, staged, base) as view:
            if maintenance:
                check_consultation(view, view_bytes(view, args.consultation), prior_bytes)
            if args.facts:
                facts_bytes = args.facts.read_bytes()
            else:
                exporter = args.exporter.resolve()
                if maintenance and exporter.is_relative_to(root):
                    exporter = view / exporter.relative_to(root)
                facts_bytes = subprocess.check_output(
                    [sys.executable, str(exporter), "--root", str(view), "facts", "--modules"],
                    cwd=view, env=git_environment(),
                )
            read = (lambda path: view_bytes(view, path)) if maintenance else Path.read_bytes
            reviews = {digest(raw): raw for raw in map(read, args.review)}
            result = snapshot(view, facts_bytes, json.loads(read(args.mappings)),
                              args.source, previous, reviews, maintenance=maintenance)
            if maintenance or args.require_current or args.check_only:
                check_current(result)
            data = encode(result)
            if args.check_only:
                result_view = "staged" if staged else "range" if base else "committed"
                print(json.dumps({"view": result_view, "base": previous["revision"] if previous else None,
                                  "revision": result["revision"], "tree": result["tree"],
                                  "snapshot_sha256": digest(data)}))
            else:
                publish(args.output, data)
    except (AttributeError, OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"ontology snapshot: {exc}\n")


if __name__ == "__main__":
    main()
