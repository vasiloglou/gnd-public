# dev-tools write-guard-v1
# dev-tools routing-providers-v1
"""Read worktree-bound context, guard native writes, and maintain the turn-route ledger."""

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
import tomllib


EVENT = "UserPromptSubmit"
GUARD = "PreToolUse"
EXPANSION = "UserPromptExpansion"
OBSERVE_EVENTS = ("PostToolUse", "Stop", EXPANSION)
TOOLS = {"codex": ("apply_patch",), "claude": ("Write", "Edit")}
LOCAL = Path(".devtools/workflow-routing")
SKILLS_FILE = LOCAL / "skills.json"
ROUTING_CONFIG = Path(".devtools/workflow-routing.json")
JOURNAL_SUBDIR = Path("dev-tools/routing")
JOURNAL_NAME = "turns.jsonl"
LOCK_NAME = "turns.lock"
MAX_TURNS = 1000
FIXED_ROUTES = frozenset({"read-only", "clarify", "none"})
# Tools a read-only turn may use that the observer cannot class as reads or writes.
OPAQUE_READS = frozenset({"Bash", "other", "Task", "Agent"})
READ_TOOLS = frozenset({
    "Read", "Grep", "Glob", "LS", "NotebookRead", "WebFetch", "WebSearch",
    "Skill", "TodoWrite", "ToolSearch", "AskUserQuestion",
})
PROVIDERS = {"phase": "dvtp", "milestone": "dvtm"}
MAX_FILE = 256 * 1024
MAX_ROADMAP_FILE = 2 * 1024 * 1024
PHASE_NUMBER = r"\d{1,4}(?:\.\d{1,4}){0,3}"
SCOPE = r"phase-[0-9]{1,4}[a-z]?"
MILESTONE = r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}"
FIELD_LINE = re.compile(r"^- \*\*(.+?):\*\*\s*(.*)$")
ROADMAP_STATUS = {
    "not_started", "context_approved", "tests_approved", "plan_approved",
    "implemented", "verified", "gaps_found", "complete",
}
UNKNOWN = ("unknown", "unknown")
SETTINGS_PATH = Path(".devtools/phase_tool.settings.json")
DEFAULT_BRANCH_PREFIX = "phase/"


def file_limit(path):
    return MAX_ROADMAP_FILE if Path(path).name == "ROADMAP.md" else MAX_FILE


def bounded_file(root, relative):
    path = root / relative
    if not path.is_relative_to(root) or path.resolve() != path or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("not a worktree file")
    limit = file_limit(relative)
    with path.open("rb") as source:
        content = source.read(limit + 1)
    if len(content) > limit:
        raise ValueError("file exceeds lookup limit")
    return content


def unique_object(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("duplicate JSON key")
    return values


def git_environment():
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1")
    return env


def git(cwd, *args):
    return subprocess.run(
        ["git", *args], cwd=cwd, env=git_environment(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        check=True, timeout=0.4,
    ).stdout


def frontmatter(content, fields):
    """Extract unambiguous flat fields from an existing workflow artifact."""
    header = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", content, re.S)
    values = {}
    if header:
        for key, value in re.findall(r"^([a-z_]+)[ \t]*:(.*)$", header[1], re.M):
            if key in fields:
                if key in values:
                    raise ValueError("conflicting front matter")
                # Keep quoted hashes in scalar values. Comments follow a complete scalar.
                value = value.removesuffix("\r")
                scalar = value.strip(" \t")
                if key in {"gate", "gates"} and scalar.startswith(("'", '"')):
                    # A quoted scalar is never a block mapping or a flow list.
                    # Keep its quotes so even an empty string stays distinct.
                    values[key] = scalar
                    continue
                single = re.fullmatch(r"'((?:[^']|'')*)'(?:[ \t]+#.*)?", scalar)
                if single:
                    scalar = single[1].replace("''", "'")
                    if key == "registered_branches":
                        # Require the entire quoted payload to decode as JSON.
                        scalar = json.dumps(scalar)
                elif key == "registered_branches":
                    # The branch decoder consumes its own JSON and trailing comment.
                    if not re.sub(r"[ \t]+#.*$", "", value).strip(" \t"):
                        scalar = ""
                elif scalar.startswith('"'):
                    quoted = re.fullmatch(r'"((?:[^"\\]|\\.)*)"(?:[ \t]+#.*)?', scalar)
                    if quoted:
                        scalar = json.loads('"' + quoted[1] + '"')
                elif key == "gates" and scalar.startswith("["):
                    # Only flat lists are supported. Preserve hashes within items.
                    # Match complete items so that an unquoted comment cannot
                    # consume the closing bracket or turn an empty list into a gate.
                    item = r""""(?:[^"\\]|\\.)+"|'(?:[^']|'')+'|[^\s,#\[\]'"]+(?:[ \t]+[^\s,#\[\]'"]+)*"""
                    if re.fullmatch(rf"\[\s*(?:{item})(?:\s*,\s*(?:{item}))*\s*,?\s*\](?:\s+#.*)?", scalar):
                        scalar = ""
                elif not scalar.startswith("'"):
                    # Retain the separator in "gate: # note" until stripping comments.
                    scalar = re.sub(r"[ \t]+#.*$", "", value).strip(" \t")
                values[key] = scalar
    return values


def phase_number(value):
    if re.fullmatch(PHASE_NUMBER, value):
        major, *suffix = map(int, value.split("."))
        return ".".join([f"{major:02d}", *map(str, suffix)])
    return ""


def branch_prefix(root, read):
    try:
        raw = read(root, SETTINGS_PATH)
    except FileNotFoundError:
        return DEFAULT_BRANCH_PREFIX
    except NotADirectoryError as error:
        raise ValueError("invalid phase_tool settings") from error
    settings = json.loads(raw.decode(), object_pairs_hook=unique_object)
    if not isinstance(settings, dict):
        raise ValueError("invalid phase_tool settings")
    prefix = settings.get("branch_prefix", DEFAULT_BRANCH_PREFIX)
    if not isinstance(prefix, str) or not prefix:
        raise ValueError("invalid branch_prefix")
    try:
        git(root, "check-ref-format", "--branch", f"{prefix}01-a")
    except (subprocess.CalledProcessError, ValueError) as error:
        raise ValueError("invalid branch_prefix") from error
    return prefix


def phase_branch_owner(branch, prefix):
    if not branch.startswith(prefix):
        return None
    head, sep, slug = branch.removeprefix(prefix).partition("-")
    if not sep or not slug:
        return None
    if not all(("a" <= ch <= "z") or ("0" <= ch <= "9") or ch == "-" for ch in slug):
        return None
    parts = head.split(".")
    if not (1 <= len(parts) <= 4) or len(parts[0]) < 2:
        return None
    if not all(part.isdecimal() for part in parts):
        return None
    return head


def phase_registrations(state, phase, prefix):
    raw = state.get("registered_branches")
    text = "" if raw is None else raw.strip()
    if not text:
        branches = {}
    else:
        branches, end = json.JSONDecoder(object_pairs_hook=unique_object).raw_decode(text)
        if not re.fullmatch(r"(?:\s+#.*)?", text[end:]):
            raise ValueError("invalid registered_branches")
        if isinstance(branches, str):
            branches = json.loads(branches, object_pairs_hook=unique_object)
        if branches is None or branches == []:
            branches = {}
        elif (
            not isinstance(branches, dict)
            or not all(
                isinstance(names, list) and all(isinstance(name, str) and name for name in names)
                for names in branches.values()
            )
        ):
            raise ValueError("invalid registered_branches")
    primary = state.get("phase_branch")
    if primary:
        owner = phase_branch_owner(primary, prefix) or phase
        if primary not in branches.setdefault(owner, []):
            branches[owner].append(primary)
    return branches


def roadmap_facts(root, planning, read=bounded_file, *, check_branch=True):
    # STATE.md owns the phase. Confirm it against the corresponding roadmap
    # block so a partial update or differently scoped state stays unknown.
    state = frontmatter(read(root, planning / "STATE.md").decode(),
                        {"current_phase", "phase_status", "phase_branch", "base_branch", "registered_branches"})
    phase = phase_number(state.get("current_phase", ""))
    status = state.get("phase_status", "")
    if phase in ("", "00") or status not in ROADMAP_STATUS:
        return UNKNOWN
    roadmap = read(root, planning / "ROADMAP.md").decode().replace("\r\n", "\n")
    sections = re.split(r"^## ", roadmap, flags=re.M)
    matches = []
    for block in sections[1:]:
        heading = re.match(rf"Phase ({PHASE_NUMBER}):[^\n]+", block)
        if heading and phase_number(heading[1]) == phase:
            statuses = []
            for line in block.splitlines():
                field = FIELD_LINE.match(line)
                if field and re.sub(r"\s*\(.*\)$", "", field.group(1)).strip() == "Status":
                    statuses.append(field.group(2).strip())
            matches.append(statuses)
    if (
        len(matches) != 1
        or len(matches[0]) != 1
        or not re.fullmatch(r"\S+", matches[0][0])
        or matches[0][0].strip("`") != status
    ):
        return UNKNOWN
    if check_branch:
        try:
            prefix = branch_prefix(root, read)
            branches = phase_registrations(state, phase, prefix)
        except ValueError:
            return UNKNOWN
        if branches:
            try:
                branch = git(root, "symbolic-ref", "--quiet", "--short", "HEAD").decode().removesuffix("\n")
            except subprocess.CalledProcessError as error:
                if error.returncode == 1:  # Detached HEAD has no branch-scoped authority.
                    return UNKNOWN
                raise
            if branch not in branches.get(phase, []):
                return UNKNOWN
    return phase, status


def milestone_facts(root, planning):
    # The record/commit contract binds a numbered record to the phase named
    # by the commit that wrote it. An ancestor or free-form ruling is ambiguous.
    head = git(root, "rev-parse", "--verify", "HEAD").decode().strip()
    if int(git(root, "cat-file", "-s", head)) > MAX_FILE:
        return UNKNOWN
    message = git(root, "cat-file", "commit", head).decode().partition("\n\n")[2]
    subject = re.match(rf"(?:feat|docs|fix|chore)\(({SCOPE})\): ", message)
    if not subject:
        return UNKNOWN
    scope = subject[1]
    prefix = re.escape((planning / "milestones").as_posix())
    pattern = rf"(?:Record: )?({prefix}/({MILESTONE})/[0-9]{{3}}-{scope}\.md)"
    matches = [match.groups() for line in message.splitlines()[1:] if (match := re.fullmatch(pattern, line))]
    if len(matches) != 1:
        return UNKNOWN
    name, milestone = matches[0]
    relative = Path(name)
    # An additional matching record written by this same commit is ambiguous.
    changed_scope = git(root, "diff-tree", "--diff-filter=A", "--root", "--no-commit-id", "--name-only",
                        "-r", head, "--",
                        f":(glob){planning / 'milestones'}/*/*-{scope}.md").decode().splitlines()
    if changed_scope != [name]:
        return UNKNOWN
    content = bounded_file(root, relative)
    if int(git(root, "cat-file", "-s", f"{head}:{name}")) != len(content):
        return UNKNOWN
    if git(root, "cat-file", "blob", f"{head}:{name}") != content:
        return UNKNOWN
    header = frontmatter(content.decode(), {"milestone", "station", "scope", "gate", "gates"})
    gate = "gate" if "gate" in header else "gates"
    if header != {"milestone": milestone, "station": scope, "scope": scope, gate: ""}:
        return UNKNOWN
    if git(root, "rev-parse", "--verify", "HEAD").decode().strip() != head:
        return UNKNOWN
    return scope, "recorded", milestone, head


# Historical completion is display-only. Read Git objects and the index without
# consulting worktree filters, hooks or a project-provided verifier.
_CLOSE_LIMIT = 8 * 1024 * 1024


def _close_git(root, *args):
    cmd = ["git", "--literal-pathspecs", "-c", "core.fsmonitor=false", "-c", "core.commitGraph=false", *args]
    env = git_environment() | {"GIT_GRAFT_FILE": os.devnull}
    with subprocess.Popen(cmd, cwd=root, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        try:
            data = process.stdout.read(_CLOSE_LIMIT + 1)
            if len(data) > _CLOSE_LIMIT or process.wait() != 0:
                raise ValueError("incomplete close lookup")
            return data
        finally:
            if process.poll() is None:
                process.kill()


def _close_history(root, subtree, head):
    later = set()
    corrections = []
    cursor = head
    merged = False
    # Most resumes are near the close. Limit older tree comparisons in that case.
    for limit in (16, 496):
        page = _close_git(root, "log", "--first-parent", "-n", str(limit), "--format=%x00%H %P",
                          "--no-show-signature", "--no-notes", "--no-decorate", "--no-color", "--no-relative",
                          "--name-status", "-z", "--no-renames", "--ignore-submodules=none", cursor, "--")
        for entry in page.strip(b"\0").split(b"\0\0"):
            header, *fields = entry.split(b"\0")
            revision, *parents = header.decode("ascii").split()
            if revision != cursor or len(parents) not in (1, 2):
                raise ValueError("incomplete or ambiguous close interval")
            cursor = parents[0]
            changes = {Path(os.fsdecode(name)): status.lstrip(b"\n")
                       for status, name in zip(fields[::2], fields[1::2], strict=True)}
            events = [p for p in changes if p.is_relative_to(subtree)]
            merged |= len(parents) == 2
            if events:
                records = [p for p in events if p.parent.parent == subtree and re.fullmatch(MILESTONE, p.parent.name)
                           and re.fullmatch(r"[0-9]{3}-close(?:-records)?\.md", p.name)]
                if len(records) != 1 or changes[records[0]] != b"A":
                    raise ValueError("newer milestone event")
                path, = records
                if path.name.endswith("-close.md"):
                    if any(not p.is_relative_to(path.parent) for p in events):
                        raise ValueError("ambiguous milestone introduction")
                    if len(parents) == 2:
                        # Use the PR tip only when the merge kept its entire milestone tree.
                        tip = parents[1]
                        if _close_git(root, "diff-tree", "--no-commit-id", "-r", tip, revision, "--", subtree):
                            raise ValueError("merge changed milestone evidence")
                        ruling = path.parent / "notes/close-ruling.md"
                        added = _close_git(root, "diff-tree", "--no-commit-id", "-r", "--diff-filter=A",
                                           "--name-only", "-z", tip, "--", path, ruling)
                        if set(added.split(b"\0")) != {bytes(path), bytes(ruling), b""}:
                            raise ValueError("merge does not introduce a procedural close")
                        revision = tip
                    return revision, path, changes, list(reversed(corrections)), later, merged
                if len(parents) != 1 or len(changes) != 1:
                    raise ValueError("correction has companion changes")
                corrections.append((revision, path))
            later.update(changes)
    raise ValueError("no recent close")


def _proof_path(name):
    if (not isinstance(name, str) or re.search(r"[\x00-\x1f\x7f\\]|^[a-zA-Z]:", name)
            or any(part.casefold() in ("", ".", "..", ".git") for part in name.split("/"))):
        raise ValueError("unsafe evidence path")
    return Path(name)


def _close_receipt(root, planning, revision, path, digest):
    binding = b"\0".join((os.fsencode(root), os.fsencode(planning), revision.encode("ascii")))
    home = Path.home()
    folder = home / ".local/state/dev-tools/close-v1"
    receipt = folder / (hashlib.sha256(binding).hexdigest() + ".json")
    try:
        info = receipt.lstat()
    except FileNotFoundError:
        return None
    if (folder.resolve() != folder or folder.is_relative_to(root) or not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.getuid() or info.st_mode & 0o077 or info.st_nlink != 1):
        raise ValueError("untrusted close receipt")
    for directory in (home, home / ".local", home / ".local/state", folder.parent, folder):
        info = directory.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & (0o077 if directory == folder else 0o022)):
            raise ValueError("untrusted state directory")
    row = json.loads(bounded_file(folder, receipt.name), object_pairs_hook=unique_object)
    if (row.keys() != {"revision", "record", "sha256", "evidence", "count"} or row["revision"] != revision
            or row["record"] != str(path) or row["sha256"] != digest or type(row["count"]) is not int
            or row["count"] < 0 or not isinstance(row["evidence"], list)):
        raise ValueError("misbound close receipt")
    paths = {_proof_path(name) for name in row["evidence"]}
    if len(paths) != len(row["evidence"]) or path in paths:
        raise ValueError("ambiguous receipt evidence")
    return paths, row["count"]


def _close_message(raw, path, scope, planning):
    _, sep, message = raw.partition(b"\n\n")
    lines = message.decode().rstrip("\n").split("\n")
    types = "docs" if scope == "close-records" else "(?:feat|docs|fix|chore)"
    if not sep or not re.fullmatch(rf"{types}\({scope}\): \S.*", lines[0]):
        raise ValueError("record subject disagrees with scope")
    prefix = re.escape((planning / "milestones").as_posix())
    trailer = re.compile(rf"{prefix}/[^/]+/[0-9]{{3}}-[^/]+\.md")
    references = [line for line in lines[1:]
                  if line.lstrip().lower().startswith("record:") or trailer.fullmatch(line.strip())]
    allowed = {"Record: " + path.as_posix()}
    if scope == "close":
        allowed.add(path.as_posix())
    trailers = message.decode().rstrip("\n").rsplit("\n\n", 1)[-1].splitlines()
    if len(references) != 1 or references[0] not in allowed or references[0] not in trailers:
        raise ValueError("missing or conflicting record reference")


def _close_scalar(value):
    if not value.isprintable():
        raise ValueError("invalid record scalar")
    if value.startswith('"'):
        scalar, end = json.JSONDecoder().raw_decode(value)
        if not isinstance(scalar, str) or not re.fullmatch(r"(?: +#.*)?", value[end:]):
            raise ValueError("invalid quoted field")
        return scalar
    if value.startswith("'"):
        match = re.fullmatch(r"'((?:''|[^'])*)'(?: +#.*)?", value)
        if not match:
            raise ValueError("invalid quoted field")
        return match[1].replace("''", "'")
    value = re.split(r" +#", value, 1)[0]
    if not value or value[0] in "&*!|>{[#" or ": " in value:
        raise ValueError("unsupported plain scalar")
    return value


def _record_pairs(block, first, second, listed):
    """Read the two-line gate and citation mappings used by the legacy format."""
    lines = block.splitlines()
    prefix = "  - " if listed else "  "
    indent = "    " if listed else "  "
    if not lines or lines[0] or (not listed and len(lines) != 3):
        raise ValueError("invalid record block")
    for left, right in zip(lines[1::2], lines[2::2], strict=True):
        key, sep, value = left.partition(": ")
        key2, sep2, value2 = right.partition(": ")
        if (key, sep, key2, sep2) != (prefix + first, ": ", indent + second, ": "):
            raise ValueError("invalid record fields")
        yield _close_scalar(value), 0 if second == "exit" and value2 == "0" else _close_scalar(value2)


def _legacy_record(root, revision, path, raw, scope, planning):
    _close_message(_close_git(root, "cat-file", "commit", revision), path, scope, planning)
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    header, sep, body = text.partition("\n---\n")
    if not header.startswith("---\n") or not sep or not body.strip():
        raise ValueError("incomplete record")
    fields = {}
    for field in re.split(r"\n(?=\S)", header[4:]):
        key, colon, value = field.partition(":")
        if not colon or key in fields:
            raise ValueError("ambiguous record mapping")
        fields[key] = value.lstrip(" ")
    listed = "gates" in fields
    gates = list(_record_pairs(fields.pop("gates" if listed else "gate"), "command", "exit", listed))
    pairs = list(_record_pairs(fields.pop("evidence"), "path", "sha256", True))
    if (set(fields) != {"scope", "station", "skill", "milestone", "date"}
            or _close_scalar(fields["milestone"]) != path.parent.name
            or any(_close_scalar(fields[k]) != scope for k in ("station", "scope"))
            or not all(_close_scalar(fields[k]).strip() for k in ("skill", "date"))):
        raise ValueError("record identity mismatch")
    citations = {_proof_path(name): sha for name, sha in pairs}
    if len(citations) != len(pairs) or any(not re.fullmatch(r"[a-f0-9]{64}", sha) for sha in citations.values()):
        raise ValueError("invalid evidence citation")
    rulings = []
    successful = False
    for command, status in gates:
        if status == 0 and command.isprintable() and command.strip() and not re.match(r"\s*ruling\s*:", command, re.I):
            successful = True
        elif status == "n/a -- ruling":
            rulings.append(command)
        else:
            raise ValueError("unsuccessful gate")
    if not successful:
        raise ValueError("missing successful command")
    return citations, rulings


def _close_workspace(root, head, directory, proof, *, legacy):
    """Check the milestone index and worktree twice against one immutable tree."""
    subtree = directory.parent
    paths = [subtree, *(p for p in proof if not p.is_relative_to(subtree))]
    raw = _close_git(root, "ls-tree", "-rlz", head, "--", *paths)
    tree = {}
    for row in raw.split(b"\0")[:-1]:
        meta, name = row.split(b"\t", 1)
        mode, _, oid, size = meta.split()
        tree[Path(os.fsdecode(name))] = (mode, oid, int(size))
    if not proof <= tree.keys():
        raise ValueError("missing close evidence")
    options = ["-c", "core.untrackedCache=false"]
    # Git may compare content for --modified. Disable every external clean driver.
    for key in _close_git(root, "config", "--null", "--name-only", "--list").split(b"\0"):
        if key.startswith(b"filter.") and key.endswith((b".clean", b".process", b".required")):
            if b"=" in key:
                raise ValueError("unsupported filter name")
            options.extend(("-c", key + (b"=false" if key.endswith(b".required") else b"=")))
    for _ in range(2):
        index = _close_git(root, *options, "ls-files", "-v", "--stage", "--others", "--modified", "--deleted",
                           "--exclude-standard", "-z", "--", *paths)
        remaining = tree.copy()
        total = 0
        for row in index.split(b"\0")[:-1]:
            meta, name = row.split(b"\t", 1)
            tag, mode, oid, stage = meta.split()
            path = Path(os.fsdecode(name))
            committed_mode, committed_oid, size = remaining.pop(path)
            if (tag, mode, oid, stage) != (b"H", committed_mode, committed_oid, b"0"):
                raise ValueError("dirty milestone index")
            info = (root / path).lstat()
            if stat.S_ISREG(info.st_mode):
                disk_mode = b"100755" if info.st_mode & stat.S_IXUSR else b"100644"
            else:
                disk_mode = b"120000" if stat.S_ISLNK(info.st_mode) else None
            if disk_mode != mode or info.st_size != size:
                raise ValueError("modified milestone file")
            if path not in proof:
                if not path.is_relative_to(directory):
                    continue
                if not legacy:
                    yield path, None
                    continue
            data = bounded_file(root, path)
            total += len(data)
            if total > _CLOSE_LIMIT:
                raise ValueError("unsupported milestone workspace")
            algorithm = "sha1" if len(oid) == 40 else "sha256"
            blob = hashlib.new(algorithm, b"blob %d\0" % len(data) + data)
            if blob.hexdigest().encode() != oid:
                raise ValueError("modified milestone file")
            yield path, data
        if remaining:
            raise ValueError("missing index entries")


def _native_signal(path, data):
    return (re.search(r"(?:^|[-_.])(?:verification|attestation|sweep|decision)(?:[-_.]|$)", path.name, re.I)
            or re.fullmatch(r"(?:close|phase-[0-9]+[a-z]?)-(?:ruling|approval|delegation)\..+", path.name, re.I)
            or re.search(rb"\bdvt-(?:close|decision|mvp|obligation|plan-review|verification|acceptance|execution|sweep)\b"
                         rb'|"(?:question_sweep|sweep|attestation|decision)"\s*:'
                         rb"|^\s*(?:question_sweep|sweep|decision|revocation|reopening)\s*:", data, re.I | re.M))


def _completion(root, planning, *, head):
    try:
        subtree = planning / "milestones"
        revision, path, changes, corrections, later, merged = _close_history(root, subtree, head)
        directory = path.parent
        plan = directory / "notes" / (directory.name + "-plan.md")
        close = commit_file(root, revision, path)
        digest = hashlib.sha256(close).hexdigest()
        receipt = _close_receipt(root, planning, revision, path, digest)
        citations = {}
        ruling = directory / "notes/close-ruling.md"
        procedural = receipt is None and changes.get(ruling) == b"A"
        if merged and not procedural:
            return None
        if receipt is None:
            citations, rulings = _legacy_record(root, revision, path, close, "close", planning)
            if procedural:
                decision = commit_file(root, revision, ruling).decode().splitlines()
                votes = [line for line in decision if line.startswith(">")]
                digests = [line for line in decision if line.startswith("Plan SHA-256")]
                plan_sha = hashlib.sha256(commit_file(root, revision, plan)).hexdigest()
                if (rulings or not decision or not decision[0].startswith("# Owner ruling on ")
                        or len(votes) != 1 or not re.fullmatch(
                            r"> Approve the procedural close(?: and merge on green checks)?", votes[0])
                        or digests != [f"Plan SHA-256 was {plan_sha}."]
                        or f"# Procedural close of {directory.name}".encode() not in close.splitlines()
                        or b"[owner ruling](notes/close-ruling.md)" not in close or plan_sha.encode() not in close
                        or {path, ruling, plan}.intersection(citations)):
                    return None
                citations[plan] = plan_sha
            elif (rulings != [f"ruling: owner approved {plan} sha256 {citations[plan]}"] or path in citations
                  or any(p != path and (p != plan or status != b"A") for p, status in changes.items()
                           if p.is_relative_to(subtree) or p in citations)):
                return None
            evidence, count, source = set(citations), "unknown", path
        else:
            evidence, count = receipt
            source = directory / "evidence/close/verification.json"
            if not {source, plan} <= evidence:
                return None
        if later.intersection(evidence) or path.name.startswith("000-"):
            return None
        result = {"state": "closed", "milestone": directory.name, "revision": revision,
                  "record": str(path.relative_to(planning)),
                  "residuals": {"count": count, "source": str(source.relative_to(planning))}}
        proof = evidence | {path}
        if procedural:
            result["basis"] = "procedural"
            proof.add(ruling)
        for index, (rev, correction) in enumerate(corrections, 1):
            if correction != path.with_name(f"{int(path.name[:3]) + index:03d}-close-records.md"):
                return None
            raw = commit_file(root, rev, correction)
            cites, rulings = _legacy_record(root, rev, correction, raw, "close-records", planning)
            if cites != {path: digest} or rulings or _native_signal(correction, raw):
                return None
            proof.add(correction)
            result["corrections"] = {"count": index, "latest": str(correction.relative_to(planning))}
        for name, data in _close_workspace(root, head, directory, proof, legacy=receipt is None and not procedural):
            if (name.parent == directory and re.match(r"[0-9]{3}-", name.name)
                    and (name.name[:3] >= path.name[:3] or name.name.endswith("-close.md"))
                    and name != path and name not in later):
                return None
            if receipt is None:
                if not procedural and (name.is_relative_to(directory / "evidence") or _native_signal(name, data)):
                    return None
                if name in citations and hashlib.sha256(data).hexdigest() != citations[name]:
                    return None
        if git(root, "rev-parse", "--verify", "HEAD").decode().strip() == head:
            return result
    except (RuntimeError, *LOOKUP_ERRORS):
        pass
    return None


def provider_active(root, harness, config):
    """Recheck project enablement locally, without loading a plugin or executing project code."""
    if config["delivery"][harness] == "sync":
        return True
    flags = {}
    if harness == "claude":
        for name in (".claude/settings.json", ".claude/settings.local.json"):
            try:
                body = bounded_file(root, name)
            except FileNotFoundError:
                continue
            entries = json.loads(body, object_pairs_hook=unique_object).get("enabledPlugins", {})
            if not isinstance(entries, dict):
                return False
            flags.update(entries)
    else:
        try:
            body = bounded_file(root, ".codex/config.toml")
        except FileNotFoundError:
            body = b""
        entries = tomllib.loads(body.decode()).get("plugins", {})
        if not isinstance(entries, dict):
            return False
        flags = {key: row.get("enabled") if isinstance(row, dict) else None for key, row in entries.items()}
    selected = {}
    for workflow, provider in (("phase", "dvtp"), ("milestone", "dvtm")):
        current, legacy = f"{provider}@dvt", f"dvt-{workflow}@dvt"
        if current in flags and legacy in flags and flags[legacy] is not False:
            return False
        if current in flags or legacy in flags:
            value = flags.get(current, flags.get(legacy))
            if type(value) is not bool:
                return False
            selected[provider] = value
    bound = config.get("providers", {}).get(harness)
    if not bound:
        # Preserve the original owner, but keep ambiguous unbound installs inert.
        if sum(selected.values()) > 1:
            return False
        bound = "dvtp" if config["workflow"] == "phase" else "dvtm"
    # Project flags are partial. A different enabled plugin cannot silence the owner.
    return selected.get(bound) is not False


def opt_in(root, harness, script, guard=False, *, observe=False):
    if script != root / LOCAL / "prompt.py":
        return None
    try:
        config = json.loads(bounded_file(root, ".devtools/workflow-routing.json"), object_pairs_hook=unique_object)
    except FileNotFoundError:
        return None
    providers = config.get("providers", {})
    if (set(config) - {"write_guard", "providers"} != {"version", "workflow", "delivery"}
            or ("write_guard" in config and config["write_guard"] is not True)
            or (guard and config.get("write_guard") is not True)
            or type(config["version"]) is not int
            or config["version"] != 1 or config["workflow"] not in ("phase", "milestone")
            or set(config["delivery"]) != {"codex", "claude"}
            or any(value not in ("disabled", "plugin", "sync") for value in config["delivery"].values())
            or config["delivery"][harness] == "disabled"
            or not isinstance(providers, dict)
            or any(config["delivery"].get(client) != "plugin" or name not in ("dvtp", "dvtm")
                   for client, name in providers.items())
            or not provider_active(root, harness, config)):
        return None
    try:
        receipt = json.loads(bounded_file(root, LOCAL / "hooks.json"), object_pairs_hook=unique_object)
    except FileNotFoundError:
        return None
    if (type(receipt.get("version")) is not int or receipt["version"] != 1
            or not isinstance(receipt.get("current"), dict)):
        return None
    digest = hashlib.sha256(bounded_file(root, script)).hexdigest()
    for binding in (receipt.get("current"), receipt.get("previous")):
        key = "guards" if guard else "observers" if observe else "handlers"
        if (binding and binding["config"] == config and binding["sha256"] == digest
                and harness in binding["handlers"] and isinstance(binding.get(key), dict) and harness in binding[key]):
            planning = Path(binding["planning_dir"])
            if not planning.is_absolute() and ".." not in planning.parts:
                return config["workflow"], planning
    return None


class Refusal(ValueError):
    """A route declaration was refused."""


def worktree_root(cwd=None):
    return Path(os.fsdecode(git(cwd or Path.cwd(), "rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve()


def journal_dir(root):
    raw = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir").rstrip(b"\n")
    return Path(os.fsdecode(raw)).resolve() / JOURNAL_SUBDIR


def worktree_hash(root):
    return hashlib.sha256(os.fsencode(Path(root).resolve())).hexdigest()[:16]


def session_hash(session_id):
    return hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:16] if isinstance(session_id, str) and session_id else None


def launcher(root, sync):
    """The declaration's interpreter, as a literal a Claude Code prefix allow rule admits."""
    if sync:
        try:
            synced = Path(root).resolve() / ".devtools/bin/dvt-python"
            info = synced.lstat()
            if (synced.resolve() == synced and stat.S_ISREG(info.st_mode)
                    and bool(info.st_mode & 0o111) and os.access(synced, os.X_OK)):
                return ".devtools/bin/dvt-python"
        except TimeoutError:
            raise
        except (OSError, RuntimeError):
            pass
    # The interpreter running this hook is 3.11 or newer; plain python3 may not be.
    exe = sys.executable
    if exe and os.path.isabs(exe) and len(exe) <= 256 and shlex.quote(exe) == exe:
        return exe
    return '"${DVT_PYTHON:-python3}"'


def directive(token, active=None, explicit=None, gate=None, python='"${DVT_PYTHON:-python3}"'):
    if explicit:
        route = explicit
    elif active:
        route = f"continue:{active} (default for follow-up; or <skill|read-only|clarify|none>)"
    else:
        route = "<skill|continue:skill|read-only|clarify|none>"
    return (f"Declare the route in every turn, including a read-only question or a short reply, "
            f"before any tool other than a read. Run: {python} .devtools/workflow-routing/prompt.py "
            f"declare --token {token} --route {route}. Gate: {gate or 'unknown'}. Routing grants no approval.")


def sanitize_tool(name):
    return (name if isinstance(name, str) and 1 <= len(name) <= 64
            and all(c.isascii() and (c.isalnum() or c in "_.:-") for c in name) else "other")


def _read_json(root, relative):
    try:
        raw = bounded_file(root, relative)
        return raw, json.loads(raw, object_pairs_hook=unique_object)
    except TimeoutError:
        raise
    except (OSError, ValueError, RecursionError):
        return None, None


def installed_skills(root, harness=None):
    """The installed skill names: one harness's own list when setup recorded it, else the union."""
    root = Path(root).resolve()
    _, config = _read_json(root, ROUTING_CONFIG)
    _, receipt = _read_json(root, LOCAL / "hooks.json")
    try:
        digest = hashlib.sha256(bounded_file(root, LOCAL / "prompt.py")).hexdigest()
    except TimeoutError:
        raise
    except (OSError, ValueError):
        return set()
    if (not isinstance(config, dict) or not isinstance(receipt, dict)
            or type(receipt.get("version")) is not int or receipt["version"] != 1
            or not isinstance(receipt.get("current"), dict)):
        return set()
    expected = {
        sha for binding in (receipt.get("current"), receipt.get("previous"))
        if isinstance(binding, dict) and binding.get("config") == config and binding.get("sha256") == digest
        and isinstance(sha := binding.get("skills_sha256"), str)
        and len(sha) == 64 and all(c in "0123456789abcdef" for c in sha)
    }
    if not expected:
        return set()
    raw, data = _read_json(root, SKILLS_FILE)
    names = lambda value: isinstance(value, list) and all(sanitize_tool(name) == name for name in value)
    if (raw is None or hashlib.sha256(raw).hexdigest() not in expected
            or not isinstance(data, dict) or set(data) - {"harnesses"} != {"version", "skills"}
            or type(data["version"]) is not int or data["version"] != 1
            or not names(data["skills"])):
        return set()
    if "harnesses" not in data:
        return set(data["skills"])
    lists = data["harnesses"]
    if (not isinstance(lists, dict) or not set(lists) <= {"claude", "codex"}
            or not all(names(value) and set(value) <= set(data["skills"]) for value in lists.values())):
        return set()
    return set(data["skills"] if harness is None else lists.get(harness, ()))


def _match_skill(root, harness, raw_skill):
    if not isinstance(raw_skill, str) or not raw_skill:
        return None
    root = Path(root).resolve()
    skills = installed_skills(root, harness)
    if raw_skill in skills:
        return raw_skill
    prefix, sep, suffix = raw_skill.partition(":")
    if sep and suffix in skills:
        _, cfg = _read_json(root, ROUTING_CONFIG)
        providers = cfg.get("providers") if isinstance(cfg, dict) and isinstance(cfg.get("providers"), dict) else {}
        if (isinstance(cfg, dict) and isinstance(cfg.get("delivery"), dict)
                and cfg["delivery"].get(harness) == "plugin"
                and prefix == (providers.get(harness) or PROVIDERS.get(cfg.get("workflow")))):
            return suffix
    return None


def resolve_skill(root, harness, raw_skill):
    return _match_skill(root, harness, raw_skill) or "other"


def _explicit_skill(root, harness, prompt):
    if not isinstance(prompt, str):
        return None
    words = prompt.split(None, 1)
    if not words or words[0][:1] not in ("/", "$"):
        return None
    return _match_skill(root, harness, words[0][1:])


READERS = frozenset({"cat", "head", "tail", "sed", "nl", "less", "more", "bat"})
SHELLS = frozenset({"bash", "sh", "zsh"})


PUNCTUATION = ";|&()<>"
SHELL_ARG_OPTIONS = frozenset({"--rcfile", "--init-file"})
_ATOMS = re.compile(r"<<<|&>>?|[<>]&|>\||<<-?|<>|>>|[<>]|&&|\|\||\|&|;;?|[&|()]")
_WORD_END = frozenset(" \t\r\n;|&()<>")


class _Script:
    """A command's text for shlex, read as a shell reads its lines.

    An unquoted, unescaped line break ends a command and reaches shlex as `;`, also
    where a comment ends at it. A backslash line continuation is dropped, a quoted line
    break stays in its word, and the body of a heredoc is skipped up to its
    delimiter line.
    """

    def __init__(self, text):
        self.text, self.at = text, 0
        self.quote, self.escaped, self.prev = None, False, ""
        self.heredocs, self.newline = [], False

    def _line_end(self):
        for delimiter, tabs in self.heredocs:
            while self.at < len(self.text):
                stop = self.text.find("\n", self.at)
                stop = len(self.text) if stop < 0 else stop + 1
                line, self.at = self.text[self.at:stop].rstrip("\n"), stop
                if (line.lstrip("\t") if tabs else line) == delimiter:
                    break
        self.heredocs, self.prev = [], ";"
        return ";"

    def _heredoc(self):
        at = self.at + 1
        tabs = self.text[at:at + 1] == "-"
        at += tabs
        while self.text[at:at + 1] in (" ", "\t"):
            at += 1
        word, quote = [], None
        while at < len(self.text):
            ch = self.text[at]
            if quote:
                quote = None if ch == quote else quote
                if quote:
                    word.append(ch)
            elif ch in "'\"":
                quote = ch
            elif ch == "\\":
                at += 1
                word.append(self.text[at:at + 1])
            elif ch in _WORD_END:
                break
            else:
                word.append(ch)
            at += 1
        if word:
            self.heredocs.append(("".join(word), tabs))

    def read(self, size=1):
        if self.newline:
            self.newline = False
            return self._line_end()
        while True:
            ch = self.text[self.at:self.at + 1]
            self.at += len(ch)
            if not ch or self.quote == "'":
                if ch == "'":
                    self.quote = None
                return ch
            if self.escaped:
                self.escaped = False
                return ch
            if ch == "\\":
                if self.text[self.at:self.at + 1] == "\n":
                    self.at += 1
                    continue
                self.escaped = True
                return ch
            if self.quote == '"':
                if ch == '"':
                    self.quote = None
                return ch
            if ch in "'\"":
                self.quote = ch
            elif ch == "\n":
                return self._line_end()
            elif (ch == "<" and self.prev != "<" and self.text[self.at:self.at + 1] == "<"
                  and self.text[self.at + 1:self.at + 2] != "<"):
                self._heredoc()
            self.prev = ch
            return ch

    def readline(self):
        stop = self.text.find("\n", self.at)
        stop = len(self.text) if stop < 0 else stop + 1
        line, self.at = self.text[self.at:stop], stop
        self.newline = line.endswith("\n")
        return line


def _split_simple(command):
    """Split a shell command into simple commands, `(` and `)` marks, and `other` marks.

    A process substitution `<(...)` or `>(...)` and a command substitution `$(...)`
    are other commands: they add an `other` mark, and the command around them goes
    on after their `)`. A redirection stays in its command as a token of its own.
    """
    lex = shlex.shlex(_Script(command), posix=True, punctuation_chars=PUNCTUATION)
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    commands, current, parens = [], [], []

    def flush():
        nonlocal current
        if current:
            commands.append(("cmd", current))
            current = []

    for tok in list(lex):
        if not tok or not all(ch in PUNCTUATION for ch in tok):
            current.append(tok)
            continue
        atoms = _ATOMS.findall(tok)
        for i, atom in enumerate(atoms):
            if atom == "(":
                substituted = i > 0 and atoms[i - 1] in ("<", ">")
                if not substituted and current and current[-1].endswith("$"):
                    substituted = True
                    current[-1] = current[-1][:-1]
                    if not current[-1]:
                        current.pop()
                if substituted:
                    commands.append(("other", None))
                    parens.append(current)
                    current = []
                else:
                    flush()
                    parens.append(None)
                commands.append(("(", None))
            elif atom == ")":
                flush()
                commands.append((")", None))
                outer = parens.pop() if parens else None
                if outer is not None:
                    current = outer
            elif "<" in atom or ">" in atom:
                if not (atom in ("<", ">") and atoms[i + 1:i + 2] == ["("]):
                    current.append(atom)
            else:
                flush()
    flush()
    return commands


def _shell_script(rest):
    """The script a `bash ... -c SCRIPT` call runs, or None when it runs no -c script.

    In a cluster of short options, `o` takes the rest of the cluster as the option's
    name, or the next argument when nothing follows it. `-n` and `-o noexec` read a
    script without running it, so they run none.
    """
    i, has_c, runs = 0, False, True
    while i < len(rest):
        arg = rest[i]
        if arg in ("-", "--"):
            i += 1
            break
        if arg.startswith("--"):
            i += 2 if arg in SHELL_ARG_OPTIONS else 1
            continue
        if arg[:1] not in "-+" or len(arg) < 2:
            break
        i += 1
        for j, ch in enumerate(arg[1:], 1):
            if ch in "oO":
                name = arg[j + 1:]
                if not name:
                    name = rest[i] if i < len(rest) else ""
                    i += 1
                if arg[0] == "-" and name == "noexec":
                    runs = False
                break
            if arg[0] == "-":
                has_c = has_c or ch == "c"
                runs = runs and ch != "n"
    return rest[i] if has_c and runs and i < len(rest) else None


def _declare_command(root, cur, args):
    """The (token, route) of this project's `prompt.py declare` call, or None for any other command."""
    launcher = Path(args[0]).name
    if not (re.fullmatch(r"python[0-9.]*|dvt-python", launcher) or args[0] in (sys.executable, "${DVT_PYTHON:-python3}")):
        return None
    at = next((i for i, arg in enumerate(args[1:], 1) if not arg.startswith("-")), None)
    if at is None or args[at + 1:at + 2] != ["declare"] or "\x00" in args[at]:
        return None
    try:
        if (cur / args[at]).resolve() != root / LOCAL / "prompt.py":
            return None
    except (OSError, ValueError, RuntimeError):
        return None
    values, rest = {}, args[at + 2:]
    while rest and rest[-1].isdigit():  # the descriptor of a redirection such as 2>&1, which the lexer splits off
        rest.pop()
    while rest:
        name, _, value = rest.pop(0).partition("=")
        if name not in ("--token", "--route") or name in values or not (value or rest):
            return None
        values[name] = value or rest.pop(0)
    return (values["--token"], values["--route"]) if len(values) == 2 else None


def _codex_skill_command(root, command, cwd=None, _depth=0, declared=None):
    """The skills a Codex shell command reads, and whether it also ran anything else.

    Returns (skills, other): the installed skills whose SKILL.md a reader opened, in
    order and once each, and True when any command other than `cd` or such a read ran.
    A command the shell lexer cannot split is all other. With declared, a list, each
    declare call of this project's companion is added to it as (token, route).
    """
    root = Path(root).resolve()
    cur = Path(cwd) if isinstance(cwd, (str, Path)) and str(cwd) else root
    try:
        items = _split_simple(command)
    except ValueError:
        return [], True
    skills, found, other, stack = None, [], False, []
    for kind, tokens in items:
        if kind == "other":
            other = True
            continue
        if kind == "(":
            stack.append(cur)
            continue
        if kind == ")":
            cur = stack.pop() if stack else cur
            continue
        args, redirect = [], None
        for tok in tokens:
            if redirect is not None:
                duplicate = redirect in (">&", "<&") and (tok.isdigit() or tok == "-")
                if ">" in redirect and not duplicate and tok != "/dev/null":
                    other = True
                redirect = None
            elif tok and all(ch in "<>|&-" for ch in tok) and ("<" in tok or ">" in tok):
                redirect = tok if tok != "<" else None
            else:
                other = other or "`" in tok or "$(" in tok
                args.append(tok)
        while args and "=" in args[0] and args[0].split("=", 1)[0].isidentifier():
            args.pop(0)
        if not args:
            continue
        prog, rest = Path(args[0]).name, args[1:]
        if prog == "cd":
            target = next((a for a in rest if a not in ("-L", "-P", "--")), None)
            try:
                if target is None:
                    cur = Path.home()
                elif target != "-" and "\x00" not in target:
                    cur = cur / (Path(target).expanduser() if target.startswith("~") else Path(target))
            except (OSError, ValueError, RuntimeError):
                pass
            continue
        if _depth == 0 and prog in SHELLS and (script := _shell_script(rest)) is not None:
            inner, inner_other = _codex_skill_command(root, script, cur, _depth=1, declared=declared)
            found.extend(s for s in inner if s not in found)
            other = other or inner_other
            continue
        if declared is not None and (call := _declare_command(root, cur, args)) is not None:
            declared.append(call)
        read = None
        if prog in READERS and not (prog == "sed" and any(
            a == "--in-place" or a.startswith("--in-place=")
            or (a.startswith("-") and not a.startswith(("--", "-e", "-f")) and "i" in a[1:])
            for a in (rest[:rest.index("--")] if "--" in rest else rest)
        )):
            for arg in rest:
                if not arg or "\x00" in arg or arg.endswith("/"):
                    continue
                try:
                    raw = Path(arg).expanduser() if arg.startswith("~/") else Path(arg)
                    path = (cur / raw).resolve()
                    if path.name != "SKILL.md" or path.parent.parent.name != "skills":
                        continue
                    if path.is_relative_to(root) and path.parent.parent != root / ".agents/skills":
                        continue
                    if not stat.S_ISREG(path.stat().st_mode):
                        continue
                except (OSError, ValueError, RuntimeError):
                    continue
                if skills is None:
                    skills = installed_skills(root, "codex")
                if path.parent.name in skills:
                    read = True
                    if path.parent.name not in found:
                        found.append(path.parent.name)
        other = other or not read
    return found, other


def _open_private(path, flags):
    if path.is_symlink():
        raise ValueError("journal path is a symlink")
    fd = os.open(path, flags | getattr(os, "O_NOFOLLOW", 0), 0o600)
    os.fchmod(fd, 0o600)
    return fd


@contextlib.contextmanager
def _journal_lock(folder):
    folder.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder.mkdir(mode=0o700, exist_ok=True)
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("journal directory is not a regular directory")
    os.chmod(folder, 0o700)
    fd = _open_private(folder / LOCK_NAME, os.O_CREAT | os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield folder / JOURNAL_NAME
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def _parse_journal(path, skipped=None):
    """Read the journal's rows. An unreadable line is skipped and counted, never fatal (close-r1 F12)."""
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError("journal is not a regular file")
    rows, bad = [], 0
    for line in path.read_bytes().splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line.decode("utf-8"), object_pairs_hook=unique_object)
        except (ValueError, RecursionError):
            row = None
        if (not isinstance(row, dict) or type(row.get("v")) is not int
                or row["v"] != 1 or not isinstance(row.get("kind"), str)):
            bad += 1
            continue
        rows.append(row)
    if skipped is not None:
        skipped.append(bad)
    return rows


def _write_rows(journal_path, rows, *, append):
    encode = lambda r: (json.dumps(r, separators=(",", ":"), ensure_ascii=True) + "\n").encode("utf-8")
    if append:
        with os.fdopen(_open_private(journal_path, os.O_CREAT | os.O_WRONLY | os.O_APPEND), "ab") as out:
            out.write(b"".join(encode(row) for row in rows))
            out.flush()
        return
    fd, tmp_name = tempfile.mkstemp(prefix=".turns.", dir=journal_path.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as out:
            out.writelines(encode(row) for row in rows)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp_name, journal_path)
    finally:
        Path(tmp_name).unlink(missing_ok=True)


def _compact_rows(rows, wt, limit=MAX_TURNS):
    indices = [i for i, r in enumerate(rows) if r.get("kind") == "receipt" and r.get("worktree") == wt]
    if len(indices) <= limit:
        return None
    cutoff, dropped, kept, state = indices[-limit], {rows[i].get("turn") for i in indices[:-limit]}, [], {}
    for i, row in enumerate(rows):
        if "worktree" in row and row["worktree"] != wt:
            kept.append(row)
            continue
        kind, sess = row["kind"], row.get("session")
        if kind == "receipt":
            state[sess] = "dropped" if i < cutoff else "kept"
            if i >= cutoff:
                kept.append(row)
        elif kind == "declare" and row.get("turn") not in dropped:
            kept.append(row)
        elif kind != "declare":
            if state.get(sess) != "dropped":
                kept.append(row)
    return kept


def verdict(turn):
    if not turn.get("has_receipt"):
        return "no-delivery"
    if not turn.get("stopped"):
        return "unsettled" if turn.get("superseded") else "open"
    if turn.get("guard_denied"):
        return "gate-skipped"
    declared, codex = turn.get("declared"), turn.get("harness") == "codex"
    tools, used, at = turn.get("tools") or [], turn.get("used") or [], turn.get("declared_at_index")
    opaque = ("Bash", "other") if codex else ()
    if declared is not None and at is not None and any(
            t not in READ_TOOLS and t not in opaque for t in tools[:at]):
        return "late-route"
    if declared is None:
        return "unrouted"
    if turn.get("explicit") and declared != turn["explicit"]:
        return "mismatch"
    pre_opaque = bool(opaque and at is not None and any(t in opaque for t in tools[:at]))
    if declared in ("read-only", "clarify"):
        # Claude cannot class a shell command or a subagent as a read either (close-r1 F7).
        own = next((i for i in range(at, len(tools)) if tools[i] == "Bash"), None) if at is not None else None
        non_read = [t for i, t in enumerate(tools) if t not in READ_TOOLS and i != own]
        if used or any(t not in OPAQUE_READS for t in non_read):
            return "mismatch"
        return "unobservable" if non_read else declared
    has_other = codex and "other" in tools
    if declared == "none":
        return "mismatch" if used else ("unobservable" if pre_opaque or has_other else "lane")
    if declared.startswith("continue:"):
        target = declared.removeprefix("continue:")
        if any(s != target for s in used):
            return "mismatch"
        if target and not used and turn.get("previous") == target and not turn.get("previous_observed", True):
            # A claim after a claim: nothing observed the skill since its last use (close-r1 F10).
            return "unobservable"
        ok = bool(target and (target in used or turn.get("previous") == target))
        if ok:
            return "unobservable" if pre_opaque or has_other else "routed"
        return "unobservable" if target and not used and has_other else "mismatch"
    ok = declared in used and all(s == declared for s in used)
    if ok:
        return "unobservable" if pre_opaque or has_other else "routed"
    return "unobservable" if not used and has_other else "mismatch"


def _active(turn):
    """The skill active after a turn, and whether a use of it was observed since its last claim."""
    if turn["used"]:
        return turn["used"][-1], True
    carried = turn.get("previous"), turn.get("previous_observed", True)
    if not turn.get("has_receipt"):
        # A turn whose prompt hook wrote no receipt keeps the active skill (close-r1 F6).
        return carried
    if not turn.get("stopped"):
        return None, False
    v = verdict(turn)
    d = turn.get("declared")
    if isinstance(d, str) and d.startswith("continue:"):
        target = d.removeprefix("continue:")
        if v == "routed" or (v == "unobservable" and target and turn.get("previous") == target):
            return target, False
        return None, False
    if d in ("read-only", "clarify", "none") and v in ("lane", "read-only", "clarify", "unobservable"):
        return carried
    return None, False


def _active_skill(turn):
    return _active(turn)[0]


def load_turns(rows, wt):
    turns, by_token, open_sess = [], {}, {}

    def make(row, has_r, prev=None, prev_observed=False):
        harness = row.get("harness", "claude")
        # Receipts written before the expansion observer carry the prompt-text guess; keep their credit.
        invoked = row.get("invoked") if has_r and harness == "claude" else None
        used = [invoked] if isinstance(invoked, str) and invoked and invoked != "other" else []
        return {
            "turn": row.get("turn") if has_r else None, "session": row.get("session"),
            "harness": harness, "worktree": row.get("worktree", wt),
            "ordinal": row.get("ordinal") if has_r else None, "workflow": row.get("workflow") if has_r else None,
            "phase": row.get("phase") if has_r else None, "gate": row.get("gate") if has_r else None,
            "previous": row["previous"] if has_r and "previous" in row else prev,
            "previous_observed": (row.get("observed", True) is not False) if has_r and "previous" in row
            else prev_observed,
            "explicit": row.get("explicit") if has_r else None, "has_receipt": has_r, "declared": None,
            "declared_at_index": None, "tools": [], "used": used, "guard_denied": False, "stopped": False,
            "superseded": False,
        }

    for row in rows:
        if "worktree" in row and row["worktree"] != wt:
            continue
        kind, sess = row["kind"], row.get("session")
        if kind == "receipt":
            prev_active = (None, False)
            if (prev := open_sess.get(sess)) is not None:
                prev["superseded"] = prev["superseded"] or (prev["has_receipt"] and not prev["stopped"])
                prev_active = _active(prev)
            turn = make(row, True, *prev_active)
            turns.append(turn)
            if turn["turn"]:
                by_token[turn["turn"]] = turn
            open_sess[sess] = turn
        elif kind == "declare":
            if (turn := by_token.get(row.get("turn"))) is not None and turn["declared"] is None:
                turn["declared"], turn["declared_at_index"] = row.get("route"), len(turn["tools"])
        elif kind == "expand":
            # The expansion follows its prompt's receipt, so it belongs to the session's open turn.
            turn, skill = open_sess.get(sess), row.get("skill")
            if (turn is not None and turn["has_receipt"] and not turn["stopped"]
                    and isinstance(skill, str) and skill != "other" and skill not in turn["used"]):
                turn["used"].append(skill)
        elif kind in ("tool", "guard", "stop"):
            turn = open_sess.get(sess)
            if kind == "stop" and turn is not None and turn["stopped"]:
                continue  # a repeated Stop with nothing after it keeps the turn settled
            if turn is None or turn["stopped"]:
                # Rows after a settled turn belong to a turn whose receipt is missing (close-r1 F6),
                # unless the Stop that ends them reports a blocked Stop hook's continuation.
                turn = make(row, False, *(_active(turn) if turn is not None else (None, False)))
                turn["after"] = open_sess.get(sess)
                turns.append(turn)
                open_sess[sess] = turn
            if kind == "stop" and turn.get("after") is not None and row.get("continued") is True:
                settled = turn["after"]
                settled["tools"] += turn["tools"]
                settled["used"] += [s for s in turn["used"] if s not in settled["used"]]
                settled["guard_denied"] = settled["guard_denied"] or turn["guard_denied"]
                turns.remove(turn)
                open_sess[sess] = settled
                continue
            if kind == "tool":
                tool, skill = row.get("tool", "other"), row.get("skill")
                turn["tools"].append(tool)
                if tool == "Skill" and isinstance(skill, str) and skill != "other" and skill not in turn["used"]:
                    turn["used"].append(skill)
            elif kind == "guard":
                turn["guard_denied"] = turn["guard_denied"] or row.get("denied") is True
            else:
                turn["stopped"] = True
    for turn in turns:
        turn.pop("after", None)
    return turns


def _record_receipt(root, harness, event, *, workflow="unknown", phase="unknown", gate="unknown"):
    sess = session_hash(event.get("session_id") if isinstance(event, dict) else None)
    if sess is None:
        return None, None, None
    root, wt = Path(root).resolve(), worktree_hash(root)
    prompt_text = event.get("prompt") if isinstance(event, dict) else None
    explicit = _explicit_skill(root, harness, prompt_text)
    # Claude Code's UserPromptExpansion observer records a typed slash load; the prompt text is not one.
    with _journal_lock(journal_dir(root)) as journal_path:
        rows = _parse_journal(journal_path) if journal_path.exists() else []
        sess_turns = [t for t in load_turns(rows, wt) if t["session"] == sess]
        used_tokens = {r.get("turn") for r in rows if r.get("kind") == "receipt"}
        token = secrets.token_hex(8)
        while token in used_tokens:
            token = secrets.token_hex(8)
        previous, observed = _active(sess_turns[-1]) if sess_turns else (None, False)
        row = {"v": 1, "kind": "receipt", "turn": token, "session": sess, "harness": harness, "worktree": wt,
               "ordinal": sum(1 for t in sess_turns if t["has_receipt"]) + 1, "workflow": workflow, "phase": phase,
               "gate": gate, "previous": previous, "observed": bool(previous and observed), "at": int(time.time())}
        if explicit is not None:
            row["explicit"] = explicit
        rows.append(row)
        compacted = _compact_rows(rows, wt)
        _write_rows(journal_path, compacted if compacted is not None else [row], append=compacted is None)
    return token, previous, explicit


def receipt(root, harness, event, *, workflow="unknown", phase="unknown", gate="unknown"):
    return _record_receipt(root, harness, event, workflow=workflow, phase=phase, gate=gate)[0]


def _append_event(root, row):
    return _append_events(root, [row])


def _append_events(root, rows, sess=None, declared=()):
    """Append one command's rows. A declaration the command carried goes first when its own run wrote none:
    Codex's workspace-write sandbox keeps .git read-only, and the observer runs outside it (close-r1 F3)."""
    root = Path(root).resolve()
    with _journal_lock(journal_dir(root)) as journal_path:
        for token, value in declared:
            try:
                route_value = _declaration(root, journal_path, token, value, sess)[1]
            except ValueError:  # a Refusal, or no journal to read
                continue
            rows = [{"v": 1, "kind": "declare", "turn": token, "route": route_value, "at": int(time.time())}, *rows]
            break
        _write_rows(journal_path, rows, append=True)
    return True


def record_observe(root, harness, event):
    sess = session_hash(event.get("session_id") if isinstance(event, dict) else None)
    name = event.get("hook_event_name") if isinstance(event, dict) else None
    if sess is None or name not in OBSERVE_EVENTS:
        return False
    if name == EXPANSION:
        # The typed record of a slash load: the command Claude Code expanded, by its resolved name.
        skill = (resolve_skill(root, harness, event.get("command_name"))
                 if harness == "claude" and event.get("expansion_type") == "slash_command" else "other")
        return skill != "other" and _append_event(root, {
            "v": 1, "kind": "expand", "session": sess, "harness": harness, "worktree": worktree_hash(root),
            "skill": skill, "at": int(time.time())})
    row = {"v": 1, "kind": "tool" if name == "PostToolUse" else "stop", "session": sess,
           "harness": harness, "worktree": worktree_hash(root), "at": int(time.time())}
    if name != "PostToolUse" and event.get("stop_hook_active") is True:
        row["continued"] = True
    if name == "PostToolUse":
        tool_name = event.get("tool_name")
        row["tool"] = "other" if harness == "codex" and tool_name == "skills.read" else sanitize_tool(tool_name)
        inputs = event.get("tool_input")
        if row["tool"] == "Skill":
            row["skill"] = resolve_skill(root, harness, inputs.get("skill") if isinstance(inputs, dict) else None)
        elif (harness == "codex" and row["tool"] == "Bash"
              and isinstance(inputs, dict) and isinstance(inputs.get("command"), str)):
            declared = []
            skills, other = _codex_skill_command(root, inputs["command"], event.get("cwd"), declared=declared)
            rows = [row]
            if skills:
                rows = ([row] if other else []) + [{**row, "tool": "Skill", "skill": skill} for skill in skills]
            if skills or declared:
                return _append_events(root, rows, sess, declared)
    return _append_event(root, row)


def record_guard(root, harness, event, *, denied=True):
    sess = session_hash(event.get("session_id") if isinstance(event, dict) else None)
    return False if sess is None else _append_event(root, {
        "v": 1, "kind": "guard", "session": sess, "harness": harness,
        "worktree": worktree_hash(root), "denied": bool(denied), "at": int(time.time()),
    })


def _normalize_route(root, harness, route_value):
    if not isinstance(route_value, str):
        return None
    if route_value in FIXED_ROUTES:
        return route_value
    if route_value.startswith("continue:"):
        skill = _match_skill(root, harness, route_value.removeprefix("continue:"))
        return f"continue:{skill}" if skill is not None else None
    return _match_skill(root, harness, route_value)


def _declaration(root, path, token, route_value, session=None):
    """The turn a declaration names and its normalized route, or a Refusal. session is the observer's
    hashed session; without it the session comes from the harness's variable in the environment."""
    if not (isinstance(token, str) and len(token) == 16 and all(c in "0123456789abcdef" for c in token)):
        raise Refusal("unknown token")
    if not isinstance(route_value, str):
        raise Refusal(f"route outside installed vocabulary: {route_value}")
    matches = [t for t in load_turns(_parse_journal(path), worktree_hash(root)) if t["turn"] == token]
    if len(matches) != 1:
        raise Refusal("unknown token")
    turn = matches[0]
    if session is None:
        env_var = {"codex": "CODEX_THREAD_ID", "claude": "CLAUDE_CODE_SESSION_ID"}.get(turn["harness"])
        session = session_hash(os.environ.get(env_var)) if env_var else None
        if session is None:
            raise Refusal("missing session")
    if turn["session"] != session:
        raise Refusal("token belongs to another session")
    normalized = _normalize_route(root, turn["harness"], route_value)
    if normalized is None:
        raise Refusal(f"route outside installed vocabulary: {route_value}")
    for flag, reason in ((turn["stopped"], "turn is already settled"), (turn["superseded"], "turn is superseded"),
                         (turn["declared"] is not None, "turn already has a declaration"),
                         (bool(turn.get("explicit")) and normalized != turn["explicit"], "route conflicts with explicit skill request")):
        if flag:
            raise Refusal(reason)
    return turn, normalized


def declare(root, token, route_value):
    """Record a route declaration. False when the journal is read-only under Codex: the declaration is
    valid, nothing is written here, and the observer records it from this command (close-r1 F3)."""
    root = Path(root).resolve()
    folder = journal_dir(root)
    if not (folder / JOURNAL_NAME).exists():
        raise Refusal("unknown token")
    try:
        with _journal_lock(folder) as locked_path:
            if not locked_path.exists():
                raise Refusal("unknown token")
            normalized = _declaration(root, locked_path, token, route_value)[1]
            _write_rows(locked_path, [{"v": 1, "kind": "declare", "turn": token, "route": normalized, "at": int(time.time())}], append=True)
    except PermissionError:
        if _declaration(root, folder / JOURNAL_NAME, token, route_value)[0]["harness"] != "codex":
            raise
        return False
    return True


def report(root, *, last=None, fmt="text"):
    if last is not None and last <= 0:
        raise ValueError("--last must be a positive integer")
    journal_path = journal_dir(Path(root).resolve()) / JOURNAL_NAME
    skipped = []
    turns = ([] if not journal_path.exists() and not journal_path.is_symlink()
             else load_turns(_parse_journal(journal_path, skipped), worktree_hash(root)))
    note = {"skipped_lines": skipped[0]} if skipped and skipped[0] else {}
    if not turns:
        if fmt == "json":
            return json.dumps({"turns": [], **note})
        return "no journal for this worktree" + (f" ({skipped[0]} unreadable journal lines skipped)" if note else "")
    summary = [{"turn": t["turn"], "harness": t["harness"], "ordinal": t["ordinal"], "workflow": t["workflow"],
                "phase": t["phase"], "gate": t["gate"], "declared": t["declared"], "used": list(t["used"]),
                "tools": list(t["tools"]), "verdict": verdict(t)} for t in (turns[-last:] if last else turns)]
    if fmt == "json":
        return json.dumps({"turns": summary, **note})
    lines = [f"{r['harness']} declared={r['declared'] or '-'} used={','.join(r['used']) or '-'} "
             f"tools={','.join(r['tools']) or '-'} verdict={r['verdict']}" for r in summary]
    if note:
        lines.append(f"{skipped[0]} unreadable journal lines skipped")
    return "\n".join(lines)


def route_cli(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    dec = sub.add_parser("declare", allow_abbrev=False)
    dec.add_argument("--token", required=True)
    dec.add_argument("--route", required=True)
    rep = sub.add_parser("report", allow_abbrev=False)
    rep.add_argument("--last", type=int, default=None)
    rep.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        root = worktree_root()
        if args.command == "declare":
            if not declare(root, args.token, args.route):
                print("route: left to the Codex observer; the journal is read-only here")
        else:
            print(report(root, last=args.last, fmt=args.format))
        return 0
    except (Refusal, ValueError, OSError, UnicodeError, RecursionError, subprocess.SubprocessError) as error:
        print(f"route: {error}", file=sys.stderr)
        return 2


def event_root(event, script, name=EVENT):
    if (not isinstance(event, dict) or event.get("hook_event_name") != name
            or not isinstance(event.get("cwd"), str)
            or (name == EVENT and not isinstance(event.get("prompt"), str))):
        return None
    cwd = Path(event["cwd"])
    if not cwd.is_absolute():
        return None
    root = Path(os.fsdecode(git(cwd, "rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve()
    return root if root / LOCAL / "prompt.py" == script else None


def _directive_fits(data, gate, python):
    """Check the 2,048-byte budget with the longest directive before any receipt is written."""
    longest = "x" * 64
    candidate = dict(data, turn="0" * 16, route=directive("0" * 16, longest, None, gate, python))
    probe = {"hookSpecificOutput": {"hookEventName": EVENT, "additionalContext": json.dumps(candidate)}}
    return len(json.dumps(probe).encode()) + 1 <= 2048


def context(event, harness, script):
    root = event_root(event, script)
    found = opt_in(root, harness, script) if root else None
    if found is None:
        return None
    workflow, planning = found
    _, config = _read_json(root, ROUTING_CONFIG)
    python = launcher(root, isinstance(config, dict) and config.get("delivery", {}).get(harness) == "sync")
    head = None
    try:
        if workflow == "milestone":
            head = git(root, "rev-parse", "--verify", "HEAD").decode().strip()
        phase, gate, *record = (roadmap_facts if workflow == "phase" else milestone_facts)(root, planning)
        if record and (record[1] != head or git(root, "rev-parse", "--verify", "HEAD").decode().strip() != head):
            phase, gate = UNKNOWN
            record = []
    except LOOKUP_ERRORS as error:
        phase, gate = UNKNOWN
        record = []
        if isinstance(error, TimeoutError):
            head = None
    completion = _completion(root, planning, head=head) if head and not record else None
    data = {"source": "dev-tools/workflow-routing", "workflow": workflow,
            "worktree": hashlib.sha256(os.fsencode(root)).hexdigest()[:16],
            "phase": phase, "gate": gate}
    if record:
        data["milestone"], data["revision"] = record
    if isinstance(event.get("session_id"), str) and event["session_id"]:
        token = active = explicit = None
        try:
            if _directive_fits(data, gate, python) and opt_in(root, harness, script, observe=True):
                token, active, explicit = _record_receipt(root, harness, event, workflow=workflow, phase=phase, gate=gate)
        except LOOKUP_ERRORS:
            token = None
        if token:
            data = dict(data, turn=token, route=directive(token, active, explicit, gate, python))
    output = {"hookEventName": EVENT, "additionalContext": json.dumps(data)}
    envelope = {"hookSpecificOutput": output}
    if completion:
        output["additionalContext"] = json.dumps(dict(data, completion=completion))
        if len(json.dumps(envelope).encode()) + 1 > 2048:
            output["additionalContext"] = json.dumps(data)
    return envelope


def observe(event, harness, script):
    name = event.get("hook_event_name") if harness in TOOLS and isinstance(event, dict) else None
    root = event_root(event, script, name) if name in OBSERVE_EVENTS else None
    if root and opt_in(root, harness, script, observe=True):
        record_observe(root, harness, event)
    return None


def commit_file(root, revision, path):
    """Read bounded regular blob bytes from a Git revision."""
    entry = git(root, "ls-tree", "-z", revision, "--", f":(literal){path.as_posix()}")
    if not entry:
        raise FileNotFoundError(path)
    if not entry.startswith((b"100644 blob ", b"100755 blob ")) or entry.count(b"\0") != 1:
        raise ValueError("expected a committed regular file")
    object_id = entry.split()[2].decode("ascii")
    if int(git(root, "cat-file", "-s", object_id)) > file_limit(path):
        raise ValueError("committed file exceeds lookup limit")
    return git(root, "cat-file", "blob", object_id)


def plan_approval_revision(root, planning, head, phase):
    """Find the start of the current approval, ignoring metadata and later lifecycle updates."""
    path = planning / "STATE.md"
    # Limit history reads on the synchronous hook. Never use a truncated
    # history as evidence that a plan was approved at its oldest revision.
    history = git(root, "log", "--first-parent", "--diff-merges=first-parent", "--root",
                  "--format=%H", "--no-patch", "--max-count=17", "--no-textconv", "-G", "^(current_phase|phase_status):",
                  head, "--", f":(literal){path.as_posix()}").decode().splitlines()
    approval = None
    for index, revision in enumerate(history):
        if index == 16:
            return None
        fields = frontmatter(commit_file(root, revision, path).decode(), {"current_phase", "phase_status"})
        if phase_number(fields.get("current_phase", "")) != phase:
            break
        status = fields.get("phase_status")
        if status == "plan_approved":
            approval = revision
        elif approval or status not in {"implemented", "verified", "complete"}:
            break
    else:
        if git(root, "rev-parse", "--is-shallow-repository").strip() == b"true":
            return None
    if not approval:
        return None

    def at_approval(checkout, relative):
        return commit_file(checkout, approval, relative)

    # The current branch was checked at HEAD. A secondary branch may have
    # been registered after the plan was approved on the primary branch.
    if roadmap_facts(root, planning, at_approval, check_branch=False) != (phase, "plan_approved"):
        return None
    return approval


def roadmap_gate(root, planning, head):
    """Bind a roadmap plan gate to the status revision, branch and plan bytes."""
    def committed(checkout, path):
        return commit_file(checkout, head, path)

    try:
        phase, status = roadmap_facts(root, planning, committed)
    except (FileNotFoundError, ValueError):
        return None
    if phase == "unknown":
        return None
    phase_dir = planning / "phases"
    plan_name = re.compile(rf"{re.escape(phase)}-[0-9]{{2}}-PLAN\.md")
    planning_files = {planning / name for name in ("STATE.md", "ROADMAP.md", "DECISIONS.md")}
    message = f"roadmap phase {phase} needs committed plan approval for this branch and plan"
    if status not in {"plan_approved", "implemented", "verified", "complete"}:
        return message, planning_files, phase
    try:
        state_path, roadmap_path = planning / "STATE.md", planning / "ROADMAP.md"
        state = frontmatter(committed(root, state_path).decode(), {"phase_branch", "base_branch", "dedup_plan_sets"})
        # roadmap_facts already checked primary and registered branches.
        if not state.get("phase_branch"):
            return message, planning_files, phase
        pointers = json.loads(state.get("dedup_plan_sets", "{}"), object_pairs_hook=unique_object)
        if not isinstance(pointers, dict):
            return message, planning_files, phase
        # A relock can reapprove an amended plan within a single commit.
        approval = head if phase in pointers else plan_approval_revision(root, planning, head, phase)
        if not approval:
            return message, planning_files, phase
        state_revision = git(root, "log", "-1", "--format=%H", head, "--",
                             f":(literal){state_path.as_posix()}").decode().strip()
        # Check the entire plan inventory, including ignored and untracked additions.
        paths = {path.relative_to(root)
                 for path in (root / phase_dir).glob(f"{phase}-*/{phase}-[0-9][0-9]-PLAN.md")}
        inventory = git(root, "ls-tree", "-r", "--name-only", "-z", approval, "--",
                        f":(literal){phase_dir.as_posix()}")
        locked = {path for raw in inventory.split(b"\0") if raw
                  and len((path := Path(os.fsdecode(raw))).relative_to(phase_dir).parts) == 2
                  and path.parent.name.startswith(f"{phase}-") and plan_name.fullmatch(path.name)}
        if (not paths or len({path.parent for path in paths}) != 1 or paths != locked
                or any(bounded_file(root, path) != committed(root, path) for path in (state_path, roadmap_path))
                or committed(root, roadmap_path) != commit_file(root, state_revision, roadmap_path)):
            return message, planning_files, phase
        files = {}
        for path in paths:
            body = committed(root, path)
            if bounded_file(root, path) != body or (approval != head and body != commit_file(root, approval, path)):
                return message, planning_files, phase
            files[path.name] = hashlib.sha256(body).hexdigest()
        if phase in pointers:
            digest = pointers[phase]
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                return message, planning_files, phase
            manifest = next(iter(paths)).parent / f"{phase}-EVIDENCE" / "dedup" / "plan-sets" / f"{digest}.json"
            raw = committed(root, manifest)
            if bounded_file(root, manifest) != raw:
                return message, planning_files, phase
            record = json.loads(raw, object_pairs_hook=unique_object)
            # Match phase_tool.plan_set_id in this standalone hook. Older approvals bind only files.
            expected = {"version": 1, "phase": phase, "files": files}
            bound = files
            if isinstance(record, dict) and "prerequisites_sha256" in record:
                selection = record["prerequisites_sha256"]
                if not isinstance(selection, str) or not re.fullmatch(r"[0-9a-f]{64}", selection):
                    return message, planning_files, phase
                expected["prerequisites_sha256"] = selection
                bound = {"files": files, "prerequisites_sha256": selection}
            if (record != expected or type(record["version"]) is not int
                    or hashlib.sha256(json.dumps(bound, sort_keys=True).encode()).hexdigest() != digest):
                return message, planning_files, phase
    except LOOKUP_ERRORS:
        return message, planning_files, phase
    return "", planning_files, phase


def milestone_gate(root, planning, head):
    """Recognize the existing revision-scoped delegated spec gate convention."""
    subject = git(root, "show", "-s", "--format=%s", head).decode().strip()
    scope = re.match(r"docs\((phase-[1-9][0-9]{0,3}[a-z]?)\): ", subject)
    if not scope:
        return None
    phase = scope[1].removeprefix("phase-")
    prefix = planning / "milestones"
    changed = git(root, "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "-z", head, "--",
                  f":(glob){prefix}/*/notes/phase-{phase}-spec.md",
                  f":(glob){prefix}/*/notes/auto-intake.md")
    directories = {Path(os.fsdecode(name)).parent for name in changed.split(b"\0") if name}
    if len(directories) != 1:
        return None
    directory, = directories
    if not re.fullmatch(MILESTONE, directory.parent.name):
        return None
    spec, intake = directory / f"phase-{phase}-spec.md", directory / "auto-intake.md"
    planning_files = {spec, intake}
    message = f"milestone phase-{phase} needs revision-bound spec approval in auto-intake.md"
    try:
        body = commit_file(root, head, spec)
        ruling = commit_file(root, head, intake)
        if (bounded_file(root, spec) == body and bounded_file(root, intake) == ruling
                and os.fsencode(intake) in changed.split(b"\0")):
            text = ruling.decode().replace("\r\n", "\n")
            headings = list(re.finditer(r"(?m)^## (.*)$", text))
            matches = [match for match in headings
                       if match[1].rstrip() == f"Phase {phase} delegated approval"]
            if len(matches) == 1:
                digest = hashlib.sha256(body).hexdigest()
                pattern = (rf"(?:(?:[A-Z][a-z]+ [0-9]{{1,2}}, [0-9]{{4}}|[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}})\. )?"
                           rf"Under (?:the owner's [^\n]*? and )?(?:auto=true|`auto=true`), "
                           rf"approve phase {phase} spec SHA-256 (?:{digest}|`{digest}`)(?:[ .].*)?")
                start = matches[0].end()
                body_start = re.match(r"(?:[ \t]*\n)*", text[start:]).end() + start
                paragraph = re.split(r"\n(?:[ \t]*\n|## )", text[body_start:], maxsplit=1)[0]
                lines = paragraph.splitlines()
                if re.fullmatch(pattern, " ".join(line.strip() for line in lines)):
                    diff = git(root, "show", "--format=", "--no-ext-diff", "--no-textconv",
                               "--unified=0", head, "--", f":(literal){intake.as_posix()}")
                    # Bind added lines by their position in the new blob. A quotation
                    # elsewhere cannot renew an unchanged delegated approval.
                    first = text.count("\n", 0, body_start) + 1
                    for hunk in re.finditer(rb"(?m)^@@ -[0-9,]+ \+([0-9]+)(?:,([0-9]+))? @@", diff):
                        offset, size = int(hunk[1]), int(hunk[2] or 1)
                        if offset <= first and first + len(lines) <= offset + size:
                            return "", planning_files, None
    except LOOKUP_ERRORS:
        pass
    return message, planning_files, None


def patch_targets(command):
    """Validate the full native patch structure before accepting any target."""
    if not isinstance(command, str) or any(ch in command for ch in ("\0", "\r")):
        raise ValueError("invalid patch")
    lines = command.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) < 3 or lines[0] != "*** Begin Patch" or lines[-1] != "*** End Patch":
        raise ValueError("invalid patch envelope")
    paths, kind, hunks, edits, moved = [], None, False, False, False
    for line in lines[1:-1]:
        header = re.fullmatch(r"\*\*\* (Add|Delete|Update) File: (.+)", line)
        if header:
            if kind == "Update" and not (edits or moved):
                raise ValueError("empty update")
            kind = header[1]
            paths.append(header[2])
            hunks = edits = moved = False
        elif kind == "Update" and not hunks and line.startswith("*** Move to: ") and not moved:
            paths.append(line.removeprefix("*** Move to: "))
            moved = True
        elif kind == "Update" and (line == "@@" or line.startswith("@@ ")):
            hunks = True
        elif kind == "Update" and hunks and (line[:1] in (" ", "+", "-") or line == "*** End of File"):
            edits = True
        elif kind != "Add" or not line.startswith("+"):
            raise ValueError("invalid patch body")
    if not paths or (kind == "Update" and not (edits or moved)):
        raise ValueError("missing patch target or update")
    return paths


def native_targets(root, event, harness):
    inputs = event["tool_input"]
    if not isinstance(inputs, dict):
        raise ValueError("missing native tool input")
    cwd = Path(event["cwd"]).resolve()
    if harness == "codex":
        if set(inputs) != {"command"} or cwd != root:
            raise ValueError("unbound patch workdir")
        names = patch_targets(inputs["command"])
    else:
        names = [inputs["file_path"]]
    targets = []
    for name in names:
        if (not isinstance(name, str) or not name or name != name.strip()
                or any(ord(char) < 32 for char in name)):
            raise ValueError("invalid destination")
        path = cwd / name
        # Normalize only the logical checkout prefix, never a link inside it.
        if not path.is_relative_to(root) and ".." not in path.parts:
            for prefix in reversed(path.parents):
                if prefix.resolve() == root:
                    path = root / path.relative_to(prefix)
                    break
        if (".." in path.parts or not path.is_relative_to(root) or path == root
                or path.resolve() != path or any(part.is_symlink() for part in (path, *path.parents)
                                                 if part.is_relative_to(root) and part != root)):
            raise ValueError("destination is outside the regular worktree")
        relative = path.relative_to(root)
        if ".git" in {part.casefold() for part in relative.parts}:
            raise ValueError("Git metadata destination")
        if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
            raise ValueError("destination is not a single regular file")
        targets.append(relative)
    return targets


def write_guard(event, harness, script):
    if not isinstance(event, dict) or event.get("tool_name") not in TOOLS[harness]:
        return None
    root = event_root(event, script, GUARD)
    found = opt_in(root, harness, script, guard=True) if root else None
    if found is None:
        return None
    workflow, planning = found
    try:
        head = git(root, "rev-parse", "--verify", "HEAD").decode().strip()
    except subprocess.CalledProcessError:
        # An unborn branch has no committed phase evidence.
        if not git(root, "for-each-ref", "--count=1", "--format=%(refname)", "refs/heads"):
            return None
        raise
    result = (roadmap_gate if workflow == "phase" else milestone_gate)(root, planning, head)
    if result is None:
        return None
    reason, planning_files, roadmap_phase = result
    if git(root, "rev-parse", "--verify", "HEAD").decode().strip() != head:
        reason = "approval revision changed during the write check; retry"
    if not reason:
        return None
    try:
        targets = native_targets(root, event, harness)
        def planning_target(path):
            if path in planning_files:
                return True
            if roadmap_phase is None or not path.is_relative_to(planning / "phases"):
                return False
            parts = path.relative_to(planning / "phases").parts
            return (len(parts) == 2 and parts[0].startswith(f"{roadmap_phase}-")
                    and re.fullmatch(rf"{re.escape(roadmap_phase)}-[\w.-]+\.md", parts[1]) is not None)

        if all(planning_target(path) for path in targets):
            return None
    except LOOKUP_ERRORS:
        reason = "cannot verify every write destination while " + reason
    if isinstance(event.get("session_id"), str) and event["session_id"]:
        try:
            if opt_in(root, harness, script, observe=True):
                record_guard(root, harness, event, denied=True)
        except LOOKUP_ERRORS:
            pass
    return {"hookSpecificOutput": {"hookEventName": GUARD, "permissionDecision": "deny",
                                   "permissionDecisionReason": "dev-tools: " + reason}}


LOOKUP_ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError, subprocess.SubprocessError)


def timeout(_signal, _frame):
    raise TimeoutError


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    if args and args[0] in ("declare", "report"):
        return route_cli(args)
    if len(args) not in (1, 3) or args[0] not in TOOLS:
        return 1
    mode = args[1] if len(args) == 3 else None
    if mode not in (None, "--guard", "--observe"):
        return 1
    guarding = mode == "--guard"
    observing = mode == "--observe"
    script = Path(__file__).resolve()
    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 1.75)
    try:
        if mode is not None and hashlib.sha256(script.read_bytes()).hexdigest() != args[2]:
            if guarding:
                raise ValueError("guard definition does not match companion")
            return 0
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            if guarding:
                print("dev-tools: write guard input exceeds 1 MiB", file=sys.stderr)
            return int(guarding)
        event = json.loads(raw, object_pairs_hook=unique_object)
        # The dedicated command cannot be mistaken for the prompt handler.
        callback = write_guard if guarding else observe if observing else context
        result = callback(event, args[0], script)
        if result is not None:
            print(json.dumps(result))
        return 0
    except LOOKUP_ERRORS:
        if guarding:
            print("dev-tools: write guard could not verify its inputs", file=sys.stderr)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    return int(guarding)


if __name__ == "__main__":
    sys.exit(main())
