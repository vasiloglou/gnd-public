"""Native milestone progress for phase_tool. Only transitions write a checkpoint.

An explicit committed ruling binds the unit and maps obligations to gate commands.
Read commands as data. Only a numbered record can establish completion.
"""

import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import runpy
import shlex
import stat
import subprocess
import tempfile
import textwrap
from typing import NamedTuple


PHASE = r"phase-([1-9][0-9]{0,3})([a-z]?)"
NAME = r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}"
RECORD = r"([0-9]{3})-([A-Za-z0-9_.-]+)\.md"
LEGACY_PIN = re.compile(rb"(?:\A|(?<=[\r\n]))(dvt-legacy-base [ \t]*\{[^\r\n]*)(?:\r\n?|\n|\Z)")
SHA = r"[0-9a-f]{64}"
DECISIONS = ("owner approved", "delegated (auto=true) approved")
ACTIONS = {"start": ("ready", "active"), "pause": ("active", "paused"),
           "resume": ("paused", "active"), "amend": ("amendment_pending", "active")}
TEST_WRITES = {"red", "lock", "relock", "green"}
TEST_ACTIONS = TEST_WRITES | {"check-lock", "verify"}
WAVE_WRITES = {"wave-start", "wave-accept"}
ATTEST = {"attest", "attest-close"}
WRITES = ACTIONS.keys() | TEST_WRITES | WAVE_WRITES | ATTEST


class Refusal(ValueError):
    """Domain error returned in the phase tool's envelope."""


class State(NamedTuple):
    binding: dict
    receipt: dict
    approval: str
    status: str
    checkpoint: str | None
    start: str | None
    activation: str | None
    clarified: frozenset[str]

    def keeps(self, approval):
        """Only a chain of explicit, scope-preserving clarifications carries an earlier ruling."""
        return self.approval == approval or approval in self.clarified


class Completion(NamedTuple):
    state: State
    details: dict
    artifacts: frozenset[str]
    prerequisites: dict
    core: dict | None


def require(condition, code, message):
    if not condition:
        raise Refusal(code, message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def document(data, code):
    try:
        value = json.loads(data.decode(), object_pairs_hook=unique)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise Refusal(code, f"invalid JSON: {exc}") from exc
    require(isinstance(value, dict), code, "expected a JSON object")
    return value


def declaration(data, label, code, *, optional=False, prose=False):
    """Only physical Markdown line endings delimit JSON, even inside a Unicode document."""
    # Keep the prose keyword for spec callers. The same grammar applies to all documents.
    # The phase tool supplies its scanner. Standalone readers load it once on first use.
    global _declaration_lines
    if "_declaration_lines" not in globals():
        _declaration_lines = Milestone.companion("phase_tool.py")["_declaration_lines"]
    lines = _declaration_lines(data, label)
    if optional and not lines:
        return None
    require(len(lines) == 1 and lines[0].startswith(label + " "), code, f"bind exactly one {label} line")
    try:
        return document(lines[0][len(label)+1:].encode(), code)
    except Refusal as exc:
        raise Refusal(code, f"invalid {label}: {exc.args[1]}") from exc


PREMISE = "BAD_PREMISE"


def premise_claims(data):
    """Select just the existing behavior this gate relies on."""
    decision = declaration(data, "dvt-premises", PREMISE, optional=True)
    if decision is None:
        return {}
    claims, depends = decision.get("claims"), decision.get("depends")
    require(decision.keys() == {"claims", "depends"} and isinstance(claims, dict)
            and isinstance(depends, list) and all(isinstance(k, str) and k in claims for k in depends)
            and len(set(depends)) == len(depends), PREMISE, "invalid or duplicate premise dependencies")
    for key, row in claims.items():
        require(re.fullmatch(NAME, key) and isinstance(row, dict)
                and isinstance(row.get("statement"), str) and row["statement"].strip(),
                PREMISE, "expected a premise ID and a nonempty statement")
        if row.get("kind") == "assumption":
            require(row.keys() == {"kind", "statement"}, PREMISE, f"invalid assumption for premise {key}")
        else:
            require(row.keys() == {"kind", "statement", "input", "command", "observation", "expected"}
                    and row["kind"] == "measured" and isinstance(row["input"], dict)
                    and all(isinstance(row[k], str) and row[k].strip() for k in ("command", "expected", "observation"))
                    and re.fullmatch(NAME, row["observation"]), PREMISE, f"invalid measured premise {key}")
    for key in depends:
        require(claims[key]["kind"] == "measured", PREMISE, f"premise {key} depends on an assumption")
    return {key: claims[key] for key in depends}


def premise_asset(root, asset, read):
    """Use the approval's Git snapshot for a spec and regular project files for a roadmap."""
    require(isinstance(asset, dict) and asset.keys() == {"path", "sha256"}
            and isinstance(asset["sha256"], str) and re.fullmatch(SHA, asset["sha256"]),
            PREMISE, "expected a premise asset path and SHA-256")
    name = asset["path"]
    if read is None:
        path = safe(root, name)
        require(path.is_file() and path.stat().st_nlink == 1, PREMISE, f"missing or unsafe premise file {name}")
        content = path.read_bytes()
    else:
        literal_path(root, name)
        content = read(name)
    require(digest(content) == asset["sha256"], PREMISE, f"changed premise asset {name}")
    return content


def premise_revision(asset, root, rev):
    commit = asset["revision"]
    require(asset.keys() == {"revision"} and isinstance(commit, str)
            and re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", commit)
            and git(root, "merge-base", commit, rev).decode().strip() == commit,
            PREMISE, "premise needs a full commit in the project history at this decision")


def premise_observation(key, claim, row):
    require(isinstance(row, dict)
            and row.keys() == {"claim", "statement", "command", "input", "actual", "authorized", "artifact"}
            and row["claim"] == key and row["authorized"] is True
            and all(row[k] == claim[k] for k in ("statement", "command", "input"))
            and row["actual"] == claim["expected"], PREMISE, f"missing or mismatched authorized observation for {key}")


def premise_binding(root, decision, proof, *, history, read=None):
    """Bind only selected claims and observations. Commands in notes are inert strings."""
    claims = premise_claims(decision)
    if not claims:
        return None
    if isinstance(proof, Path):  # A roadmap can leave unrelated proof work in draft.
        proof = proof.read_bytes() if proof.is_file() else b""
    observations = declaration(proof, "dvt-observations", PREMISE, optional=True) or {}
    require(all(re.fullmatch(NAME, name) for name in observations), PREMISE, "invalid observation ID")
    selected = {}
    for key, claim in claims.items():
        row = observations.get(claim["observation"])
        premise_observation(key, claim, row)
        try:
            if "revision" in claim["input"]:
                premise_revision(claim["input"], *history)
            else:
                premise_asset(root, claim["input"], read)
            content = premise_asset(root, row["artifact"], read)
            require(content == row["actual"].encode(), PREMISE, "artifact differs from the actual result")
        except (OSError, ValueError) as exc:
            reason = exc.args[1] if isinstance(exc, Refusal) else str(exc)
            raise Refusal(PREMISE, f"premise {key}: {reason}") from exc
        selected[key] = dict(claim=claim, observation=row)
    return digest(encode(selected))


def _pin_only(old, project):
    """Remove just the pin and, for an unterminated last line, its required separator."""
    pin = LEGACY_PIN.search(project)
    if not pin:
        return False
    before, after = project[:pin.start()], project[pin.end():]
    if before + after == old:
        return not (before.endswith(b"\r") and after.startswith(b"\n"))
    return (bool(old) and not after and not old.endswith((b"\r", b"\n")) and before.startswith(old)
            and before[len(old):] in (b"\r", b"\n", b"\r\n"))


def close_selection(plan, code):
    contract = declaration(plan, "dvt-close", code)
    phases = contract.get("phases")
    require(isinstance(phases, list) and phases and all(isinstance(p, str) and re.fullmatch(PHASE, p) for p in phases)
            and len(set(phases)) == len(phases), code, "name unique required phase IDs in dvt-close order")
    return contract


def core_contract(plan, phase):
    mvp = declaration(plan, "dvt-mvp", "BAD_PLAN", optional=True)
    if mvp is None:
        return None
    phases = close_selection(plan, "BAD_PLAN")["phases"]
    core = mvp.get("core")
    fields = {"outcome", "requirement", "command", "expected", "checkpoint"}
    require(mvp.keys() == fields | {"version", "core"} and type(mvp["version"]) is int and mvp["version"] == 1
            and all(isinstance(mvp[k], str) and mvp[k].strip() for k in fields)
            and re.fullmatch(r"[a-zA-Z0-9]+(?:[_.-][a-zA-Z0-9]+)*", mvp["requirement"])
            and mvp["command"] == mvp["command"].strip() and run_command(mvp["command"]),
            "BAD_PLAN", "bind dvt-mvp version 1, outcome, requirement, command, expected result and checkpoint")
    require(isinstance(core, list) and core and core == phases[:len(core)],
            "BAD_PLAN", "dvt-mvp core must be a nonempty prefix of dvt-close phases")
    require(phase is None or phase in phases, "BAD_PLAN", f"{phase} is not selected by dvt-close")
    return mvp


def verify_core(mvp, phase, receipt, proofs):
    """Walk only verified dependency edges of this approval, starting at the consumer."""
    if mvp is None:
        return
    core = mvp["core"]
    if phase not in core:
        terminal = proofs.get(core[-1])
        require(terminal is not None and terminal.core == mvp,
                "DEPENDENCY", f"need verified core proof for {core[-1]} under this dvt-mvp declaration")
        return
    if phase == core[-1]:
        require(receipt["requirements"].get(mvp["requirement"]) == mvp["command"],
                "COVERAGE", "bind the exact dvt-mvp core requirement and command")
    for prior in reversed(core[:core.index(phase)]):
        require(prior in receipt["dependencies"] and prior in proofs,
                "DEPENDENCY", f"{phase} requires core dependency {prior}")
        phase, receipt = prior, proofs[prior].state.receipt


def literal_path(root, name):
    require(isinstance(name, str) and not re.search(r"[\x00-\x1f\\]", name) and not PureWindowsPath(name).drive
            and all(p.casefold() not in ("", ".", "..", ".git") for p in name.split("/")),
            "UNSAFE_PATH", f"expected a literal project-relative path: {name!r}")
    return root / name


def safe(root, name):
    """Use literal repository paths for Git and the filesystem, including evidence."""
    path = literal_path(root, name)
    try:
        literal = path.resolve() == path and not path.is_symlink()
    except (OSError, RuntimeError):
        literal = False
    require(literal, "UNSAFE_PATH", f"redirected path: {name}")
    return path


def git(root, *args, data=None):
    result = subprocess.run(["git", "--no-replace-objects", *args], cwd=root, input=data,
                            capture_output=True, timeout=30)
    require(result.returncode == 0, "HISTORY", f"cannot verify Git {args[0]} in this checkout")
    return result.stdout


def route(pl, args, tool, workflow="milestone"):
    """Use the invoking installation's existing provider and workflow checks."""
    root = pl.root
    preview = workflow == "phase" and getattr(args, "cmd", None) == "wave-exposure"
    read_git = tool._exposure_git if preview else git
    require(root == tool.PROJECT_ROOT and not any(os.environ.get(k) for k in
            ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
             "GIT_LITERAL_PATHSPECS", "GIT_ICASE_PATHSPECS", "GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS"))
            and Path(os.fsdecode(read_git(root, "rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve() == root,
            "BAD_PROJECT", "run from the selected Git worktree without Git path overrides")
    safe(root, tool.PLANNING)
    require(not re.search(r"[:*?\[\]]", tool.PLANNING), "UNSAFE_PATH", "expected a literal planning directory")
    require(tool.PLUGIN is not None or preview, "WORKFLOW", "use the selected command from an installed plugin")
    for name in (".devtools/phase_tool.settings.json", ".devtools/workflow-routing.json",
                 ".devtools/workflow-routing/hooks.json", ".devtools-receipt.json", ".devtools.toml"):
        path = safe(root, name)
        require(not path.exists() or path.is_file(), "WORKFLOW", f"expected file: {name}")
    if tool.SETTINGS_FILE.is_file():
        document(tool.SETTINGS_FILE.read_bytes(), "SETTINGS")
    require(tool.load_settings() == tool.SETTINGS, "STALE", "phase settings changed during the check")
    script = (safe(tool.PLUGIN, "skills/workflow-routing/scripts/setup.py") if tool.PLUGIN
              else tool._exposure_sync_router(root, args.harness, safe))
    require(script.is_file(), "WORKFLOW", "missing workflow routing companion")
    routing = runpy.run_path(str(script))
    try:
        clients = tool._exposure_clients(root, args.harness, routing, safe) if preview else [args.harness]
        for client in clients:
            routing["resolve_workflow"](root, plugin=tool.PLUGIN, harness=client, requested=workflow)
        _, state = routing["saved_route"](root)
        if state and state["planning_dir"] != tool.PLANNING:
            raise ValueError("planning_dir conflicts with the routing receipt")
    except (OSError, ValueError) as exc:
        raise Refusal("WORKFLOW", str(exc)) from exc


class Checkout:
    """One Git snapshot with byte checks independent of filters or assume-unchanged."""

    def __init__(self, root, tool, *, revision=None):
        self.root = root
        self.tool = tool
        self.live = revision is None
        self.head = revision or git(root, "rev-parse", "--verify", "HEAD").decode().strip()
        roots = git(root, "rev-list", "--max-parents=0", self.head).decode().splitlines()
        require(len(roots) == 1 and git(root, "rev-parse", "--is-shallow-repository").strip() == b"false",
                "HISTORY", "need complete Git history with a single project root")
        self.project = roots[0]
        self.branch = git(root, "branch", "--show-current").decode().strip()
        require(not self.live or self.branch, "BAD_BRANCH", "detached HEAD cannot own a milestone phase")
        self.files = {}
        self.trees = {}
        self.blobs = {}
        self.changes = {}
        self.completed = {}
        self.visiting = set()
        self.inventories = {}
        self.plan_reviews = {}
        self.prerequisite_snapshots = set()
        self.judged_prerequisites = set()

    def history(self, rev, path):
        """Follow the branch that introduced the file through ordinary merges."""
        key = (rev, path)
        if key not in self.changes:
            self.changes[key] = git(self.root, "log", "--full-history", "--simplify-merges", "--no-renames",
                                    "--reverse", "--topo-order", "--format=%H", rev, "--",
                                    ":(literal)" + path).decode().splitlines()
        return self.changes[key]

    def parent(self, rev, code):
        parents = git(self.root, "rev-list", "--parents", "-1", rev).decode().split()[1:]
        require(len(parents) == 1, code, "expected a distinct commit on the phase branch")
        return parents[0]

    def tree(self, rev, path):
        key = (rev, path)
        if key not in self.trees:
            row = git(self.root, "ls-tree", "-z", rev, "--", ":(literal)" + path)
            if not row:
                self.trees[key] = None
                return None
            meta, _, name = row[:-1].partition(b"\t")
            mode, kind, oid = meta.split()
            require(kind == b"blob" and mode in (b"100644", b"100755") and name == os.fsencode(path),
                    "UNSAFE_PATH", f"expected ordinary tracked file: {path}")
            self.trees[key] = (mode, oid)
        return self.trees[key]

    def historical(self, rev, path, code):
        entry = self.tree(rev, path)
        require(entry, code, f"{path} missing at the cited revision")
        if entry[1] not in self.blobs:
            self.blobs[entry[1]] = git(self.root, "cat-file", "blob", entry[1])
        return self.blobs[entry[1]]

    def read(self, path, code="BAD_RECORD", optional=False):
        if not self.live:
            if optional and not self.tree(self.head, path):
                return None
            return self.historical(self.head, path, code)
        if path in self.files:
            return self.files[path]
        source = safe(self.root, path)
        entry = self.tree(self.head, path)
        stage = git(self.root, "ls-files", "--stage", "-z", "--", ":(literal)" + path)
        if not entry and not source.exists() and not stage:
            require(optional, code, f"missing committed {path}")
            self.files[path] = None
            return None
        if source.exists():
            info = source.lstat()
            if info.st_nlink == 2 and re.fullmatch(PHASE + r"-progress\.json", source.name):
                for other in source.parent.glob(".progress-*"):
                    sibling = other.relative_to(self.root).as_posix()
                    if (re.fullmatch(r"\.progress-[a-z0-9_]+", other.name)
                            and os.path.samestat(info, other.lstat()) and stat.S_ISREG(info.st_mode)
                            and not self.tree(self.head, sibling)
                            and not git(self.root, "ls-files", "-z", "--", ":(literal)" + sibling)):
                        raise Refusal("UNSAFE_PATH", f"possible interrupted publication of {path}: {other.name}. "
                                      "Stop writers. Verify both regular files have the same device and inode, "
                                      "link count 2 and an untracked temp. Preserve the checkpoint, unlink only "
                                      "the verified temp and retry status.")
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                    "UNSAFE_PATH", f"expected a single ordinary file: {path}")
        require(entry and source.is_file() and stage == b" ".join((*entry, b"0\t" + os.fsencode(path) + b"\0")),
                "UNCOMMITTED", f"commit or restore {path} before continuing")
        data = self.historical(self.head, path, code)
        work = source.read_bytes()
        require(work == data or self.crlf_checkout(path, data, work), "UNCOMMITTED", f"commit or restore {path}")
        require(data.strip(), code, f"empty input: {path}")
        self.files[path] = data
        return data

    def crlf_checkout(self, path, data, work):
        """Only the exact LF to CRLF expansion, without running Git filters."""
        if b"\0" in data or b"\r" in data or work != data.replace(b"\n", b"\r\n"):
            return False
        fields = git(self.root, "check-attr", "-z", "text", "eol", "crlf", "filter", "ident",
                     "working-tree-encoding", "--", path).split(b"\0")
        text, eol, legacy, *transforms = fields[2::3]
        if (text not in (b"set", b"auto", b"unspecified") or legacy != b"unspecified"
                or any(v not in (b"unset", b"unspecified") for v in transforms)):
            return False
        if eol != b"unspecified":
            return eol == b"crlf"
        auto = git(self.root, "config", "--default", "false", "--get", "core.autocrlf").strip().lower()
        if auto in (b"true", b"yes", b"on", b"1"):
            return True
        setting = git(self.root, "config", "--default", "native", "--get", "core.eol").strip().lower()
        return (auto != b"input" and text != b"unspecified"
                and (setting == b"crlf" or setting == b"native" and os.linesep == "\r\n"))

    def unchanged(self):
        old, self.files = self.files, {}
        for path, data in old.items():
            require(self.read(path, optional=data is None) == data, "STALE", f"{path} changed during the check")
        require(self.head == git(self.root, "rev-parse", "HEAD").decode().strip()
                and self.branch == git(self.root, "branch", "--show-current").decode().strip(),
                "STALE", "the branch or revision changed during the check")

    def publish_note(self, path, value, create, prefix, milestone=None):
        target = safe(self.root, path)
        stream = tempfile.NamedTemporaryFile(dir=target.parent, prefix=prefix, delete=False)
        temp = Path(stream.name)
        identity = os.fstat(stream.fileno())
        try:
            with stream:
                stream.write(encode(value))
                stream.flush()
                os.fsync(stream.fileno())
            self.unchanged()
            if milestone is not None:
                require(milestone.inventory(self.head) == milestone.inventory(self.head, refresh=True),
                        "STALE", "numbered record inventory changed")
            require(os.path.samestat(identity, temp.lstat()) and temp.stat().st_nlink == 1,
                    "UNSAFE_PATH", "checkpoint temp changed before publication")
            if create:
                os.link(temp, target)
            else:
                os.replace(temp, target)
                temp = None
        finally:
            if temp is not None:
                try:
                    if os.path.samestat(identity, temp.lstat()):
                        temp.unlink()
                except FileNotFoundError:
                    pass


def scalar(text):
    """Read one plain, single-quoted or JSON string, with an optional comment."""
    if text.startswith('"'):
        try:
            value, end = json.JSONDecoder().raw_decode(text)
        except ValueError as exc:
            raise Refusal("BAD_RECORD", "invalid quoted record field") from exc
        require(re.fullmatch(r"(?: +#.*)?", text[end:]), "BAD_RECORD", "unexpected text after quote")
        return value
    if text.startswith("'"):
        match = re.fullmatch(r"'((?:''|[^'])*)'(?: +#.*)?", text)
        require(match, "BAD_RECORD", "invalid single-quoted field")
        return match[1].replace("''", "'")
    text = re.split(r" +#", text, 1)[0]
    require(text and text[0] not in "&*!|>{[#" and ": " not in text, "BAD_RECORD", "quote this record field")
    return text


def record_header(header):
    """Parse the record's two levels of block mappings and lists. No YAML coercion."""
    fields = {}
    containers = {"gate", "gates", "slow_gate", "slow_cadence", "evidence"}
    lines = header.split("\n")[1:]
    section = None
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        index += 1
        if not line or line.lstrip().startswith("#"):
            continue
        field = re.fullmatch(r"( *)(- )?([A-Za-z_][A-Za-z0-9_.-]*):(?: +(.+))?", line)
        require(field, "BAD_RECORD", "unsupported record field")
        indent, item, key, value = field.groups()
        if not indent:
            require(not item and key not in fields, "BAD_RECORD", f"duplicate or misplaced record field: {key}")
            section = key
            if key in containers:
                require(not value or value.startswith("#"), "BAD_RECORD", f"use a block for {key}")
                fields[key] = [] if key in ("gates", "evidence") else [{}]
                continue
            row = fields
        else:
            listed = section in ("gates", "evidence")
            require(section in containers and (listed or not item)
                    and len(indent) == (4 if listed and not item else 2), "BAD_RECORD", "invalid record indentation")
            if item:
                fields[section].append({})
            require(fields[section], "BAD_RECORD", f"missing list item in {section}")
            row = fields[section][-1]
        require(value and key not in row, "BAD_RECORD", f"missing or duplicate record value: {key}")
        if key in ("note", "output", "reason", "trigger") and re.fullmatch(r"[>|][+-]?(?: +#.*)?", value):
            start = index
            prefix = indent + ("    " if item else "  ")
            while index < len(lines) and (not lines[index].strip() or lines[index].startswith(prefix)):
                index += 1
            value = textwrap.dedent("\n".join(lines[start:index])).strip("\n")
            require(value.strip(), "BAD_RECORD", f"empty {key} block")
            row[key] = value
        else:
            if key == "exit" and not re.fullmatch(r"(?:0|[1-9][0-9]*)(?: +#.*)?", value):
                require(scalar(value) == "n/a -- ruling", "BAD_RECORD", "expected a numeric exit or ruling")
            row[key] = scalar(value)
    return fields


def _record_lines(body):
    """Yield visible physical lines, indenting nonblank captured output."""
    fence = None
    for line in body.split("\n"):
        marker = line.lstrip(" ")
        fence_indent = len(line) - len(marker) <= 3
        if fence:
            if fence_indent and marker.startswith(fence) and not marker.rstrip(" ").strip(fence[0]):
                fence = None
            elif line.strip():
                yield "    " + line
        elif fence_indent and marker.startswith(("```", "~~~")):
            fence = marker[:len(marker) - len(marker.lstrip(marker[0]))]
        else:
            yield line
    require(not fence, "BAD_RECORD", "unterminated output fence")


def check_sections(body, scope):
    sections = ["# Claim", "## Gate output (verbatim)", "## Boundary", "## Open questions"]
    if scope != "plan":
        sections.append("## Refactoring review")
    occurrences = {title: [] for title in sections}
    lines = None
    for line in _record_lines(body):
        if line.startswith("#"):
            lines = None
            for title in sections:
                if line == title or line.startswith(title + " "):
                    lines = []
                    occurrences[title].append(lines)
                    break
        elif lines is not None:
            lines.append(line)
    content = {}
    for title, matches in occurrences.items():
        value = "\n".join(matches[0]).strip() if len(matches) == 1 else ""
        require(len(matches) == 1 and (value or title == "## Open questions"),
                "BAD_RECORD", f"missing or ambiguous record section: {title}")
        content[title] = value
    return content


def run_command(value):
    """Recognize explicit collection options in quoted or compound commands. Never execute them."""
    if not isinstance(value, str) or not value.strip() or re.search(r"[\0\r\n]", value):
        return False
    words = shlex.shlex(value, posix=True, punctuation_chars=True)
    words.whitespace_split = True
    words.commenters = ""
    try:
        return not any(word in ("--co", "--collect-only", "--collectonly") for word in words)
    except ValueError:
        return False


def record_fields(raw, name, scope):
    """Recognize the block form of milestone-record-format.md and the phase extensions."""
    header, sep, body = raw.decode().removeprefix("\ufeff").replace("\r\n", "\n").partition("\n---\n")
    require(header.startswith("---\n") and sep and body.strip(), "BAD_RECORD", "missing record header or body")
    check_sections(body, scope)
    fields = record_header(header)
    require(fields.get("milestone") == name and fields.get("scope") == fields.get("station") == scope
            and fields.get("date") and fields.get("skill") and fields.get("evidence"),
            "BAD_RECORD", f"missing or conflicting record identity or evidence for {name}/{scope}")
    evidence = {}
    for row in fields["evidence"]:
        require(row.keys() == {"path", "sha256"} and re.fullmatch(SHA, row["sha256"]) and row["path"] not in evidence,
                "BAD_RECORD", "expected unique evidence paths with SHA-256")
        evidence[row["path"]] = row["sha256"]
    require(("gate" in fields) != ("gates" in fields), "BAD_RECORD", "use exactly one gate or gates block")
    rows = fields.get("gate") or fields.get("gates")
    require(rows, "BAD_RECORD", "missing gate command")
    if scope != "plan":
        require(("slow_gate" in fields) != ("slow_cadence" in fields),
                "BAD_RECORD", "a phase requires exactly one slow_gate or slow_cadence")
        if "slow_cadence" in fields:
            cadence = fields["slow_cadence"][0]
            require(cadence.keys() == {"command", "trigger", "reason"} and all(s.strip() for s in cadence.values()),
                    "BAD_RECORD", "expected slow cadence command, trigger and reason")
        else:
            slow = fields["slow_gate"][0]
            require(slow.get("exit") == "0" and run_command(slow.get("command")),
                    "BAD_RECORD", "slow gate must run and exit 0")
    for gate in rows + fields.get("slow_gate", []):
        require({"command", "exit"} <= gate.keys() <= {"command", "exit", "output", "note"}
                and gate["command"].strip() and (scope == "plan" or
                ("output" in gate and gate["exit"].isdigit())), "BAD_RECORD", "invalid gate command, exit or output")
    return [(row["command"], row["exit"]) for row in rows], evidence


def decision_note(raw, expected, *, decisions=None):
    """Only a final, explicit machine decision can bind the surrounding native note."""
    last = raw.rstrip().split(b"\n")[-1]
    prefix = b"dvt-decision "
    verdict = document(last[len(prefix):], "BAD_APPROVAL") if last.startswith(prefix) else {}
    if decisions is not None:
        require(verdict.get("decision") in decisions, "BAD_APPROVAL", "re-locks always require a separate human ruling")
        expected = dict(expected, decision=verdict["decision"])
    require(verdict == expected,
            "BAD_APPROVAL", "need an exact dvt-decision for this scope and revision; obtain explicit adoption of prior notes")


def verification():
    return Milestone.companion("phase_verification.py", record_header=record_header,
                               check_sections=check_sections, Milestone=Milestone, PHASE=PHASE,
                               run_command=run_command, close_selection=close_selection)


def roadmap(pl, args, tool, nn, state, path, replay):
    try:
        if replay:
            return verification()["roadmap_replay"](Checkout(pl.root, tool), pl, nn, path)
        require(args.harness, "BAD_DRIVER", "provide --harness for the approved verification contract")
        route(pl, args, tool, "phase")
        db = Checkout(pl.root, tool)
        check, result = verification()["roadmap"](db, pl, args, nn, state, path)
        route(pl, args, tool, "phase")
        db.publish_note(check.receipt, result, True, ".verification-")
        return result
    except Refusal as exc:
        raise tool.ToolError(*exc.args) from exc


class Milestone:
    def __init__(self, checkout, planning, name, phase):
        self.git, self.name, self.phase = checkout, name, phase
        self.home = f"{planning}/milestones/{name}"
        self.notes = f"{self.home}/notes"
        self.project = f"{planning}/PROJECT.md"
        self.plan = f"{self.notes}/{name}-plan.md"
        self.spec = f"{self.notes}/{phase}-spec.md"
        self.ruling = f"{self.notes}/{phase}-ruling.md"
        self.intake = f"{self.notes}/auto-intake.md"
        self.approval = f"{self.notes}/{phase}-approval.json"
        self.progress = f"{self.notes}/{phase}-progress.json"
        number, suffix = re.fullmatch(PHASE, phase).groups()
        self.target = f"{name}/phase-{int(number):02d}{suffix}"
        safe(checkout.root, self.notes)
        self.unit = dict(project=checkout.project, planning_dir=planning, milestone=name, phase=phase)
        self.prerequisites = {}
        self.contracts = {}
        self.legacy_base = None
        self.legacy_reviews = set()
        self.review_report = {}
        self._tests = None
        self._execution = None

    @staticmethod
    def companion(name, **extra):
        script = Path(__file__).with_name(name)
        require(not script.is_symlink() and script.is_file() and script.stat().st_size,
                "MISSING_HELPER", f"install {name} beside milestone_state.py")
        shared = dict(require=require, digest=digest, encode=encode, document=document,
                      safe=safe, git=git, decision_note=decision_note, Refusal=Refusal, **extra)
        return runpy.run_path(str(script), init_globals=shared)

    @property
    def execution(self):
        if self._execution is None:
            self._execution = self.companion("milestone_execution.py")["Execution"](self)
        return self._execution

    @property
    def tests(self):
        """Load only the selected installation's helper, sharing this run's refusal type and Git API."""
        if self._tests is None:
            self._tests = self.companion("milestone_tests.py")["Acceptance"](self)
        return self._tests

    def read(self, rev, path, code):
        if rev == self.git.head:
            return self.git.read(path, code)
        safe(self.git.root, path)
        data = self.git.historical(rev, path, code)
        require(data.strip(), code, f"empty input: {path}")
        return data

    def decision_row(self, rev, dec, marker):
        """Return the unique human ruling for this exact re-lock, spend or adoption."""
        register = self.read(rev, self.unit["planning_dir"] + "/DECISIONS.md", "NEEDS_DEC")
        return self.owner_row(self.git.tool, register, dec, marker)

    @staticmethod
    def owner_row(tool, register, dec, marker):
        code = "NEEDS_DEC"
        require(isinstance(dec, str) and tool.DEC_ID.fullmatch(dec), code, "expected DEC-NNN")
        rows = [line for line in register.decode().splitlines() if tool.DEC_ROW.findall(line) == [dec]]
        cells = [s.strip() for s in tool.decision_cells(rows[0])] if len(rows) == 1 else []
        require(len(cells) == 6 and cells[1] and cells[2] == marker and cells[3]
                and cells[4:] == ["owner approved", ""], code, f"need one human-approved {dec} row for {marker}")
        return rows[0]

    def legacy(self, rev, record, *, optional=False):
        """Verify the first committed pin and the unchanged pair, including during replay."""
        code = "LEGACY"
        if self.legacy_base is None:
            original = None
            for change in self.git.history(self.git.head, self.project):
                data = self.git.historical(change, self.project, code) if self.git.tree(change, self.project) else b""
                pin = declaration(data, "dvt-legacy-base", code, optional=True)
                if pin is None and original is None:
                    continue
                require(pin is not None and pin.keys() == {"commit"} and isinstance(pin["commit"], str)
                        and re.fullmatch(r"[0-9a-f]{%d}" % len(self.git.head), pin["commit"]),
                        code, "preserve one full dvt-legacy-base commit ID")
                line = LEGACY_PIN.search(data).group(1)
                if original is None:
                    base = pin["commit"]
                    self.ancestor(base, self.git.parent(change, code))
                    original = line
                require(line == original, code, "the original dvt-legacy-base pin changed")
            if not original and optional:
                return False
            require(original, code, "missing dvt-mvp and no committed legacy pin")
            self.legacy_base = base
        base = self.legacy_base
        project = self.read(rev, self.project, code)
        if declaration(project, "dvt-legacy-base", code, optional=True) is None:
            self.ancestor(rev, base)
        else:
            self.ancestor(base, rev)
        pair = (self.plan, f"{self.home}/{record}")
        unchanged = (all(self.git.tree(rev, p) == self.git.tree(base, p) for p in pair)
                     and record == self.latest(base, "plan", code))
        require(unchanged or optional, code, "only the unchanged legacy plan and ruling at the pin may omit dvt-mvp")
        return unchanged

    def plan_review(self, revision, path, live):
        """Verify the ruling at introduction. Later evidence cannot backfill it."""
        db = self.git
        key = revision, path
        if db.plan_reviews.get(key) or not live and key in db.plan_reviews:
            return
        script = safe(db.tool.PLUGIN, "skills/process-phase/scripts/review_tool.py")
        require(script.is_file(), "MISSING_HELPER", "install review_tool.py for plan review")
        helper = runpy.run_path(str(script))
        ruling = self.read(revision, path, "BAD_RECORD")
        problem = helper["plan_approval"](db.root, db.root / self.plan, revision, live, ruling,
                                          crlf=db.crlf_checkout, report=self.review_report)
        require(not problem, "PLAN_REVIEW", problem)
        db.plan_reviews[key] = live

    def ancestor(self, before, after):
        message = "the legacy pin must establish pre-upgrade ancestry"
        try:
            common = git(self.git.root, "merge-base", before, after).decode().strip()
        except Refusal as exc:
            raise Refusal("LEGACY", message) from exc
        require(common == before, "LEGACY", message)

    def prerequisite_policy(self, rev):
        """Follow plan rulings in order. Only the first ruling reads a project default."""
        db = self.git
        policy = None
        required = False
        for name in self.inventory(rev):
            if name[4:] != "plan.md":
                continue
            gate = self.introduction(rev, f"{self.home}/{name}")
            plan = db.historical(gate, self.plan, "NO_PLAN")
            selected = db.tool.prerequisite_selection(plan)
            if required and selected is None:
                raise ValueError("restore the approved prerequisite selection")
            if policy is None:
                policy, saved = db.tool.adoption_setting(db.root, gate)
                if saved is None and "adoption" not in (selected or {}):
                    policy = "legacy"  # Retain plans approved under the former default.
            policy = db.tool.adoption_policy(selected, policy)
            required = selected is not None
        return policy, required

    def plan_prerequisites(self, plan, gate, rev):
        """The plan ruling retains the declaration, input tree and transitive evidence digests."""
        db = self.git
        try:
            policy, selected = self.prerequisite_policy(gate)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            raise Refusal("BAD_PREREQUISITE", f"{self.plan}: {exc}") from exc
        if not selected:
            return
        snapshots = [gate, rev]
        if db.live and rev == db.head:
            snapshots.append(None)
        identity = digest(plan)
        for snapshot in snapshots:
            approval = snapshot == gate
            key = (identity, snapshot, approval)
            if key in db.prerequisite_snapshots:
                continue
            try:
                db.tool.check_prerequisites(db.root, plan, revision=snapshot, verified=db.judged_prerequisites,
                                            approval=approval, policy=policy)
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                raise Refusal("BAD_PREREQUISITE", f"{self.plan}: {exc}") from exc
            db.prerequisite_snapshots.add(key)

    def binding(self, rev, *, replay=False):
        project = self.read(rev, self.project, "NO_PROJECT")
        plan = self.read(rev, self.plan, "NO_PLAN")
        record = self.latest(rev, "plan", "MISSING_PLAN_GATE")
        path = f"{self.home}/{record}"
        revision = self.introduction(rev, path)
        gates, citations = self.record(revision, path, "plan")
        expected = f"{self.plan} sha256 {digest(plan)}"
        require(len(gates) == 1 and gates[0][0] in {
            f"ruling: {who} {decision} {expected}" for who in ("owner", "delegated (auto=true)")
            for decision in ("approved", "amended")}
            and gates[0][1] == "n/a -- ruling" and citations.get(self.plan) == digest(plan),
            "PLAN_GATE", "the latest plan ruling must approve the current plan path and SHA-256")
        if gates[0][0].startswith("ruling: delegated "):
            decision_note(self.read(revision, self.intake, "BAD_APPROVAL"),
                          dict(project=self.git.project, planning_dir=self.unit["planning_dir"], milestone=self.name,
                               scope="plan", plan_sha256=digest(plan), decision="owner delegated (auto=true)"))
        self.plan_prerequisites(plan, revision, rev)
        self.contracts[rev] = core_contract(plan, None if replay else self.phase)
        if self.legacy(rev, record, optional=self.contracts[rev] is not None):
            self.legacy_reviews.add(rev)
        else:
            self.plan_review(revision, path, self.git.live and rev == self.git.head)
        return dict(**self.unit, project_sha256=digest(project), plan_sha256=digest(plan),
                    plan_record=record, plan_record_sha256=digest(self.read(rev, path, "BAD_RECORD")))

    def inventory(self, rev, *, refresh=False):
        """Check landing order on the base. Follow individual records through merges separately."""
        key = self.home, rev
        if not refresh and key in self.git.inventories:
            return self.git.inventories[key]
        pattern = f":(glob){self.home}/[0-9]*-*.md"
        history = git(self.git.root, "log", "--first-parent", "--reverse", "--no-renames", "--format=",
                      "--name-only", "-z", rev, "--", pattern)
        names = [Path(os.fsdecode(p)).name for p in history.split(b"\0") if p]
        require(all(re.fullmatch(RECORD, p) and not p.startswith("000-") for p in names)
                and len({p[:3] for p in names}) == len(names) and names == sorted(names),
                "BAD_RECORD", "invalid, duplicate, rewritten or out-of-order numbered record")
        if self.git.live and rev == self.git.head:
            folder = safe(self.git.root, self.home)
            current = sorted(p.name for p in folder.glob("[0-9]*-*.md"))
            staged = git(self.git.root, "ls-files", "-z", "--", pattern)
            require(names == current == [Path(os.fsdecode(p)).name for p in staged.split(b"\0") if p],
                    "UNCOMMITTED", "commit or restore the numbered records")
            for name in names:
                self.git.read(f"{self.home}/{name}")
        self.git.inventories[key] = names
        return names

    def latest(self, rev, scope, code):
        matches = [r for r in self.inventory(rev) if r[4:] == scope + ".md"]
        require(matches, code, f"missing committed NNN-{scope}.md")
        require(scope == "plan" or len(matches) == 1, "BAD_RECORD", "completion requires a single phase record")
        return matches[-1]

    def introduction(self, rev, path):
        revisions = self.git.history(rev, path)
        require(len(revisions) == 1, "BAD_RECORD", f"expected one committed record: {path}")
        return revisions[0]

    def cache_close(self, receipt):
        root = self.git.root
        for path in (receipt["record"], *receipt["evidence"]):
            literal_path(root, path)
        home = Path.home()
        folder = home / ".local/state/dev-tools/close-v1"
        require(os.name == "posix" and folder.resolve() == folder and not folder.is_relative_to(root),
                "CLOSE_CACHE", "use an unlinked private state directory outside the worktree")
        for directory in (home, home / ".local", home / ".local/state", folder.parent, folder):
            if directory != home:
                directory.mkdir(mode=0o700, exist_ok=True)
            info = directory.lstat()
            mask = 0o077 if directory == folder else 0o022
            require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid() and not info.st_mode & mask,
                    "CLOSE_CACHE", f"untrusted state directory: {directory}")
        planning = self.unit["planning_dir"]
        binding = b"\0".join((os.fsencode(root), os.fsencode(planning), receipt["revision"].encode("ascii")))
        with tempfile.TemporaryDirectory(dir=folder) as staging:
            staged = Path(staging) / "receipt.json"
            staged.write_bytes(encode(receipt))
            staged.chmod(0o600)
            staged.replace(folder / (digest(binding) + ".json"))

    def record(self, revision, path, scope):
        gates, citations = record_fields(self.read(revision, path, "BAD_RECORD"), self.name, scope)
        for source, sha in citations.items():
            data = self.read(revision, source, "BAD_RECORD")
            require(digest(data) == sha, "BAD_RECORD", f"stale citation: {source}")
        return gates, citations

    def original(self, landing, path, sha):
        """A squash may retain the bytes but lose the parents. Require the actual proof."""
        parent = self.git.parent(landing, "HISTORY")
        if self.git.tree(parent, self.progress):
            require(self.git.tree(parent, self.progress) == self.git.tree(landing, self.progress),
                    "BAD_RECORD", "commit the active checkpoint before the record")
            return landing
        pin = f"{self.notes}/{self.phase}-origin.json"
        message = (f"missing original checkpoint history. Restore the original commits for this project and commit "
                   f"the verified original record revision in {pin}. Without them keep the original protocol.")
        raw = self.git.read(pin, "HISTORY", optional=True)
        require(raw, "HISTORY", message)
        origin = document(raw, "HISTORY")
        rev = origin.get("revision")
        require(isinstance(rev, str) and re.fullmatch(f"[0-9a-f]{{{len(self.git.head)}}}", rev)
                and origin == dict(**self.unit, format="milestone-origin/1", record_sha256=sha, revision=rev)
                and rev != landing, "HISTORY", message)
        try:
            roots = git(self.git.root, "rev-list", "--max-parents=0", rev).decode().splitlines()
            require(roots == [self.git.project] and self.git.history(rev, path) == [rev]
                    and self.git.tree(rev, path) == self.git.tree(landing, path)
                    and self.git.tree(self.git.parent(rev, "HISTORY"), self.progress) == self.git.tree(rev, self.progress)
                    and self.git.tree(rev, self.progress), "HISTORY", message)
        except Refusal as exc:
            raise Refusal("HISTORY", message) from exc
        return rev

    def completion(self):
        """Replay the same proof for a requested phase and each of its prerequisites."""
        require(self.target not in self.git.visiting, "DEPENDENCY", f"cyclic dependency: {self.phase}")
        if self.target in self.git.completed:
            return self.git.completed[self.target]
        self.git.visiting.add(self.target)
        name = self.latest(self.git.head, self.phase, "MISSING_RECORD")
        path = f"{self.home}/{name}"
        sha = digest(self.git.read(path))
        landing = self.introduction(self.git.head, path)
        rev = self.original(landing, path, sha)
        require(self.latest(rev, self.phase, "BAD_RECORD") == name, "BAD_RECORD", "ambiguous original record")
        gates, evidence = self.record(rev, path, self.phase)
        outputs = [p for p in evidence if p.startswith(f"{self.home}/evidence/{self.phase}/")]
        require({self.spec, self.approval, self.progress} <= evidence.keys() and outputs,
                "BAD_RECORD", "cite the spec, approval, checkpoint and retained phase output")
        state = self.state(rev)
        observed = dict(gates)  # Ordered attempts. The last observation of each selected command decides.
        selected = state.receipt["requirements"].values()
        require(state.status == "active" and all(observed.get(cmd) == "0" for cmd in selected),
                "BAD_RECORD", "need the active approved phase and the latest exit 0 for every selected command")
        require(all(not self.git.tree(state.start, p) or self.git.tree(state.start, p)[1] != self.git.tree(rev, p)[1]
                    for p in outputs), "BAD_RECORD", "retain fresh phase output after start or amendment")
        # Later plan gates and project edits do not change the original approval.
        retained = set(evidence) | {self.ruling, f"{self.home}/{state.binding['plan_record']}"}
        if state.receipt["delegation_sha256"]:
            retained.add(self.intake)
        if rev != landing:
            inputs = retained | {self.plan, self.project}
            require(all(self.git.tree(rev, p) == self.git.tree(landing, p) for p in inputs),
                    "HISTORY", "squashed artifacts differ from the original record revision")
        if self.intake in retained:
            original = self.git.historical(rev, self.intake, "BAD_RECORD")
            current = self.git.read(self.intake)
            require(current == original or current.startswith(original if original.endswith(b"\n") else original + b"\n"),
                    "BAD_RECORD", "preserve the original intake and append later entries")
        retained -= {self.plan, self.project, self.intake}
        for source in retained:
            require(self.git.read(source) == self.git.historical(rev, source, "BAD_RECORD")
                    and self.git.tree(landing, source) == self.git.tree(self.git.head, source),
                    "BAD_RECORD", f"changed phase evidence: {source}")
        for source in (self.progress, self.approval):
            require(self.git.history(self.git.head, source) == self.git.history(landing, source),
                    "BAD_RECORD", f"changed phase history after completion: {source}")
        if "acceptance" in state.receipt:
            self.tests.complete(state, rev, landing, evidence)
        result = dict(status="complete", record=name, record_sha256=sha, record_revision=rev)
        if "execution" in state.receipt:
            result.update(self.execution.frontier(state, rev, evidence=evidence, landing=landing))
            retained.update(self.execution.artifacts)
        if "verification" in state.receipt:
            result["verification"] = verification()["replay"](self, state, rev, path, evidence)
        self.git.visiting.remove(self.target)
        for proof in self.prerequisites.values():
            retained.update(proof.artifacts)
        self.git.completed[self.target] = Completion(state, result, frozenset(retained | {path}),
                                                     self.prerequisites, self.contracts[rev])
        return self.git.completed[self.target]

    def coverage(self, rev, receipt, spec):
        obligations, requirements = receipt["obligations"], receipt["requirements"]
        require(isinstance(obligations, dict) and obligations and isinstance(requirements, dict) and requirements,
                "COVERAGE", "map every obligation to one or more named requirements")
        mentioned = set(re.findall(r"[a-zA-Z0-9]+(?:[_.-][a-zA-Z0-9]+)*", spec))
        covered = set()
        for key, ids in obligations.items():
            require(key in mentioned and isinstance(ids, list) and ids
                    and all(isinstance(i, str) and i in requirements for i in ids) and len(set(ids)) == len(ids),
                    "COVERAGE", f"invalid or unmapped obligation: {key}")
            covered.update(ids)
        require(covered == requirements.keys(), "COVERAGE", "every requirement needs an obligation")
        commands = {line.strip(" \t") for line in spec.replace("\r\n", "\n").split("\n")}
        for key, command in requirements.items():
            require(key in mentioned and isinstance(command, str) and command.strip()
                    and command in commands and not re.search(r"[\x00\r\n]", command),
                    "COVERAGE", f"missing spec requirement or exact command line: {key}")
        paths = receipt["paths"]
        require(isinstance(paths, list) and paths, "COVERAGE", "declare the phase's affected paths")
        for path in paths:
            # These names select Git paths for branch checks. A committed product
            # link can be named here, never followed as evidence or a wave write.
            leaf = literal_path(self.git.root, path)
            if "verification" in receipt and leaf.parent.resolve() == leaf.parent and leaf.is_symlink():
                row = git(self.git.root, "ls-tree", "-z", self.git.head, "--", ":(literal)" + path)
                require(row.startswith(b"120000 blob ") and row.endswith(b"\t" + os.fsencode(path) + b"\0"),
                        "UNSAFE_PATH", "expected a committed product link")
            else:
                safe(self.git.root, path)
        deps = receipt["dependencies"]
        require(isinstance(deps, dict), "DEPENDENCY", "expected phase to record digest mapping")
        proofs = {}
        for phase, sha in deps.items():
            require(re.fullmatch(PHASE, phase) and phase != self.phase,
                    "DEPENDENCY", f"invalid or cyclic dependency: {phase}")
            prior = Milestone(self.git, self.unit["planning_dir"], self.name, phase)
            require(prior.target not in self.git.visiting, "DEPENDENCY", f"cyclic dependency: {phase}")
            record = self.latest(rev, phase, "DEPENDENCY")
            path = f"{self.home}/{record}"
            data = self.read(rev, path, "DEPENDENCY")
            require(digest(data) == sha and self.git.read(path) == data,
                    "DEPENDENCY", f"unverified dependency: {phase}")
            proof = prior.completion()
            introduction = self.introduction(rev, path)
            origins = (proof.details["record_revision"], self.introduction(self.git.head, path))
            require(introduction != rev and introduction in origins,
                    "DEPENDENCY", f"approval must follow the verified record for {phase}")
            for source in proof.artifacts:
                require(self.git.tree(rev, source) == self.git.tree(self.git.head, source),
                        "BAD_RECORD", f"changed prerequisite evidence at the cited revision: {source}")
            proofs[phase] = proof
            proofs.update(proof.prerequisites)
        verify_core(self.contracts[rev], self.phase, receipt, proofs)
        self.prerequisites.update(proofs)

    def approval_at(self, rev):
        """Validate a receipt against the plan gate, ruling and dependencies then present."""
        raw = self.read(rev, self.approval, "MISSING_APPROVAL")
        receipt = document(raw, "BAD_APPROVAL")
        spec = self.read(rev, self.spec, "NO_SPEC")
        ruling = self.read(rev, self.ruling, "BAD_APPROVAL")
        require(receipt.get("project") == self.git.project, "BAD_APPROVAL", "wrong project for this approval")
        binding = self.binding(rev)
        version = "milestone-phase/2" if "verification" in receipt else "milestone-phase/1"
        expected = dict(binding, format=version, spec_sha256=digest(spec), ruling_sha256=digest(ruling))
        if rev in self.legacy_reviews and receipt.get("project_sha256") != binding["project_sha256"]:
            # Only an existing receipt can retain the project digest from before the pin.
            base = self.legacy_base
            old = self.read(base, self.project, "LEGACY")
            project = self.read(rev, self.project, "LEGACY")
            require(self.git.tree(rev, self.approval) == self.git.tree(base, self.approval)
                    and _pin_only(old, project),
                    "BAD_APPROVAL", "only the legacy pin may change the approved project")
            expected["project_sha256"] = digest(old)
        keys = expected.keys() | {"branch", "base_branch", "decision", "delegation_sha256", "hook_exception",
                                  "previous", "dependencies", "paths", "obligations", "requirements"}
        for field in ("acceptance", "execution", "verification"):
            label, code = "dvt-" + field, "BAD_" + field.upper()
            selection = declaration(spec, label, code, optional=True, prose=True)
            if field in receipt or selection is not None:
                require(selection is not None and encode(selection) == encode(receipt.get(field)),
                        code, f"bind exactly one {label} line in the spec and the approval")
                keys.add(field)
        require(receipt.keys() == keys and all(receipt[k] == v for k, v in expected.items()),
                "BAD_APPROVAL", "wrong unit or stale plan, spec or ruling")
        require(receipt["decision"] in DECISIONS and receipt["hook_exception"] in (None, "owner approved"),
                "BAD_APPROVAL", "require an explicit owner or delegated approval and a separate owner hook decision")
        scope = dict(self.unit, scope="spec", plan_sha256=binding["plan_sha256"], spec_sha256=digest(spec))
        if receipt["decision"] == "owner approved":
            require(receipt["delegation_sha256"] is None, "BAD_APPROVAL", "unexpected delegation")
        else:
            intake = self.read(rev, self.intake, "BAD_APPROVAL")
            require(receipt["delegation_sha256"] == digest(intake), "BAD_APPROVAL", "missing or stale delegation")
            decision_note(intake, dict(scope, decision="owner delegated (auto=true)"))
        decision_note(ruling, dict(scope, decision=receipt["decision"], hook_exception=receipt["hook_exception"],
                                   delegation_sha256=receipt["delegation_sha256"]))
        require(all(isinstance(receipt[k], str) and receipt[k].strip() for k in ("branch", "base_branch"))
                and receipt["branch"] != receipt["base_branch"], "BAD_BRANCH", "expected distinct topic and base branches")
        self.coverage(rev, receipt, spec.decode())
        def evidence(path):
            if rev == self.git.head:
                return self.git.read(path, PREMISE)
            return self.git.historical(rev, path, PREMISE)

        premise_binding(self.git.root, spec, spec, history=(self.git.root, rev), read=evidence)
        if "verification" in receipt:
            verification()["validate"](receipt)
        if "acceptance" in receipt:
            self.tests.validate(receipt)
        if "execution" in receipt:
            self.execution.validate(receipt, rev)
        return binding, receipt, digest(raw)

    def approval_history(self, revision):
        """Validate the approval chain independently of later execution checkpoints."""
        binding, receipt, latest = self.approval_at(revision)
        previous, versions = None, {}
        clarified = set()
        for rev in self.git.history(revision, self.approval):
            _, row, sha = self.approval_at(rev)
            parent = self.git.parent(rev, "BAD_APPROVAL")
            require(row["previous"] == previous and sha not in versions
                    and self.matches_previous(parent, self.approval, previous)
                    and all(row[k] == receipt[k] for k in ("branch", "base_branch")),
                    "BAD_APPROVAL", "approval history must retain the unit and cite the previous receipt")
            if previous:
                old = versions[previous]
                if "verification" in old:
                    require(old["verification"] == row.get("verification"), "VERIFICATION_REQUIRED",
                            "keep the approved verification contract through amendments")
                if "execution" in old:
                    past = old["execution"]
                    require("execution" in row and row["execution"]["base"] == past["base"]
                            and encode(row["execution"]["waves"][:len(past["waves"])]) == encode(past["waves"]),
                            "BAD_EXECUTION", "preserve approved waves and append a new wave for a gap")
                    spec = self.read(rev, self.spec, "NO_SPEC")
                    if spec.rstrip().split(b"\n")[-1] == b"dvt-clarification " + previous.encode():
                        renewed = ("previous", "spec_sha256", "ruling_sha256", "delegation_sha256")
                        require(encode(old | {k: row[k] for k in renewed}) == encode(row),
                                "BAD_EXECUTION", "changed scope requires a gap, not a clarification")
                        clarified.add(previous)
                    else:
                        clarified.clear()
                if "acceptance" in old:
                    require("acceptance" in row and old["acceptance"]["cases"].keys() <= row["acceptance"]["cases"].keys(),
                            "BAD_ACCEPTANCE", "amendments must retain the acceptance gate and selected cases")
                require(all(all(i in row["obligations"].get(key, []) for i in ids)
                            for key, ids in old["obligations"].items())
                        and all(row["requirements"].get(k) == v for k, v in old["requirements"].items())
                        and all(row["dependencies"].get(k) == v for k, v in old["dependencies"].items())
                        and all(p in row["paths"] for p in old["paths"]),
                        "BAD_APPROVAL", "amendments must retain earlier obligations, gates, dependencies and paths")
            previous = sha
            versions[sha] = row
        require(previous == latest, "BAD_APPROVAL", "approval not in the current history")
        return binding, receipt, latest, versions, clarified

    def state(self, revision):
        binding, receipt, latest, versions, clarified = self.approval_history(revision)
        status, checkpoint, start, activation = self.checkpoint(revision, versions, latest)
        return State(binding, receipt, latest, status, checkpoint, start, activation, frozenset(clarified))

    def matches_previous(self, parent, path, previous):
        if not self.git.tree(parent, path):
            return previous is None
        return digest(self.git.historical(parent, path, "HISTORY")) == previous

    def other_goldens(self, rev, receipt, paths):
        """Account only for exact declarations approved for other units on this topic."""
        planning = self.unit["planning_dir"]
        prefix = planning + "/milestones/"
        pattern = re.escape(prefix) + rf"({NAME})/notes/({PHASE})-approval\.json"
        entries = git(self.git.root, "ls-tree", "-rz", "--name-only", rev, "--", ":(literal)" + prefix)
        approved = set()
        for raw in entries.split(b"\0"):
            path = os.fsdecode(raw)
            match = re.fullmatch(pattern, path)
            if not match or path == self.approval:
                continue
            try:
                candidate = document(self.git.historical(rev, path, "BAD_APPROVAL"), "BAD_APPROVAL")
            except Refusal:
                continue
            contract = candidate.get("acceptance")
            if (not isinstance(contract, dict) or not isinstance(contract.get("goldens"), list)
                    or not any(p in contract["goldens"] for p in paths)
                    or any(candidate.get(k) != receipt[k] for k in ("branch", "base_branch"))
                    or any(contract.get(k) != receipt["acceptance"][k] for k in ("base", "golden_dir"))):
                continue
            try:
                peer = Milestone(self.git, planning, match[1], match[2])
                records = [r for r in peer.inventory(rev) if r[4:] == peer.phase + ".md"]
                at = peer.introduction(rev, f"{peer.home}/{records[0]}") if records else rev
                _, bound, _ = peer.approval_at(at)
            except Refusal:
                # An unverified sibling cannot account for a changed golden.
                continue
            if bound == candidate:
                # A completed peer only accounts for the bytes it landed.
                approved.update(p for p in contract["goldens"] if p in paths and
                                (not records or self.git.tree(at, p) == self.git.tree(rev, p)))
        return approved

    def checkpoint(self, revision, versions, latest):
        data = (self.git.read(self.progress, "BAD_PROGRESS", optional=True) if revision == self.git.head else
                self.read(revision, self.progress, "BAD_PROGRESS"))
        previous, active, status, start, activation = None, None, "ready", None, None
        for rev in self.git.history(revision, self.progress):
            raw = self.git.historical(rev, self.progress, "BAD_PROGRESS")
            row = document(raw, "BAD_PROGRESS")
            parent = self.git.parent(rev, "BAD_PROGRESS")
            _, _, approval = self.approval_at(parent)
            action = row.get("action")
            require(approval in versions and isinstance(action, str) and action in ACTIONS and
                    self.matches_previous(parent, self.progress, previous) and
                    row == dict(**self.unit, action=action, previous=previous, head=parent, approval_sha256=approval)
                    and raw == encode(row), "BAD_PROGRESS", "checkpoint has stale or foreign inputs")
            if active and approval != active:
                status = "amendment_pending"
            expected, status_after = ACTIONS[action]
            require(expected == status, "BAD_PROGRESS", "checkpoint history contains an invalid transition")
            if action in ("start", "amend"):
                start = rev
            if action == "start":
                activation = parent
            previous, active, status = digest(raw), approval, status_after
        require(previous == (digest(data) if data else None), "BAD_PROGRESS", "missing checkpoint history")
        if active and latest != active:
            status = "amendment_pending"
        return status, previous, start, activation

    def branches(self, pl, tool, receipt, judge):
        base, branch = receipt["base_branch"], receipt["branch"]
        tips = tool.local_branch_tips(pl, base)
        require(tips.get(branch) == self.git.head, "BAD_BRANCH", "the registered branch moved")
        if not judge:
            return
        paths = {":(literal)" + p for p in [*receipt["paths"], self.spec, self.approval, self.progress,
                                            f"{self.notes}/{self.phase}-ruling.md", f"{self.home}/evidence/{self.phase}"]}
        if "acceptance" in receipt:
            paths.update(":(literal)" + p for p in self.tests.paths(receipt["acceptance"]))
        paths.add(f":(glob){self.home}/[0-9]*-{self.phase}.md")
        facts = tool.scan_branch_paths(pl, self.target, tips, base, {branch}, set(), paths)
        findings = tool.judge_phase_facts(pl, facts, family="branches")
        if findings:
            raise tool.ToolError("UNREGISTERED_BRANCH", f"unregistered local work for {self.target}",
                                 "reconcile local work with the approved branch", data={"issues": findings})

    def publish(self, checkpoint):
        """Serialize cooperating writers and replace only after rechecking the snapshot."""
        self.publish_note(self.progress, checkpoint, checkpoint["previous"] is None, ".progress-")

    def publish_note(self, path, value, create, prefix=".acceptance-"):
        self.git.publish_note(path, value, create, prefix, self)


def observe(pl, args, tool):
    refresh = args.action == "refresh-close"
    head = git(pl.root, "rev-parse", "--verify", "HEAD").decode().strip() if refresh else None
    checkout = Checkout(pl.root, tool, revision=head)
    milestone = Milestone(checkout, tool.PLANNING, args.name, args.phase)
    if refresh:
        name = milestone.latest(head, "close", "MISSING_RECORD")
        rev = milestone.introduction(head, f"{milestone.home}/{name}")
        checkout = Checkout(pl.root, tool, revision=rev)
        milestone = Milestone(checkout, tool.PLANNING, args.name, args.phase)
    records = milestone.inventory(checkout.head)
    result = dict(target=milestone.target, head=checkout.head, branch=checkout.branch)
    if args.action == "setup":
        return dict(result, **milestone.binding(checkout.head), status="plan_approved",
                    legacy=milestone.contracts[checkout.head] is None,
                    legacy_plan_review=checkout.head in milestone.legacy_reviews,
                    plan_review=milestone.review_report or None)
    recorded = any(r[4:] == args.phase + ".md" for r in records)
    if recorded:
        # The latest ruling must still be valid. Membership belongs to the record's own plan.
        milestone.binding(checkout.head, replay=True)
        proof = milestone.completion()
        state = proof.state
        result.update(proof.details)
    else:
        state = milestone.state(checkout.head)
        require(args.action != "complete", "MISSING_RECORD", f"missing committed NNN-{args.phase}.md")
        result.update(status=state.status)
    receipt, latest, previous = state.receipt, state.approval, state.checkpoint
    if milestone.contracts[result.get("record_revision", checkout.head)] is None:
        result["legacy"] = True
    if not recorded or args.action == "branch" or args.action in ACTIONS:
        require(checkout.branch == receipt["branch"], "BAD_BRANCH", "use the approved local topic branch")
    result.update(state.binding, spec_sha256=receipt["spec_sha256"], approval_sha256=latest,
                  checkpoint=milestone.progress, checkpoint_sha256=previous, decision=receipt["decision"],
                  obligations=receipt["obligations"], requirements=receipt["requirements"],
                  dependencies=receipt["dependencies"], paths=receipt["paths"], base_branch=receipt["base_branch"])
    if "acceptance" in receipt:
        result["acceptance"] = receipt["acceptance"]
    if "verification" in receipt and not recorded:
        result.update(verification=receipt["verification"], review_base=state.activation)
    if args.action in ("start", "resume", "amend", "wave-start", "wave-resume", "wave-accept",
                       "verify", "attest", "complete"):
        tool.require_current_index(pl, milestone.target)
    if args.action in ("start", "resume", "amend", "wave-start", "wave-resume", "attest"):
        tool.governed_phase(pl, args, "confirm" if args.action == "attest" else "enter",
                            args.phase, receipt["base_branch"], args.name)
    wave = args.action.startswith("wave-")
    if "execution" in receipt:
        result["execution"] = receipt["execution"]
        if not recorded:
            result.update(milestone.execution.frontier(state, checkout.head))
    if wave:
        require("execution" in receipt, "BAD_EXECUTION", "the approved spec did not select execution")
        require(not recorded and state.status == "active" and not any(r.endswith("-close.md") for r in records),
                "INVALID_TRANSITION", "waves need the active approved unit before close")
    if args.action in TEST_ACTIONS:
        require("acceptance" in receipt, "BAD_ACCEPTANCE", "the approved spec did not select locked tests")
        require(not recorded and state.status == "active", "INVALID_TRANSITION", "need an active milestone phase")
    result["token"] = digest(encode(result))
    verify_close = args.action in ("close", "refresh-close")
    if args.action in ATTEST or verify_close:
        close = args.action != "attest"
        require("verification" in receipt and recorded == close, "VERIFICATION_REQUIRED",
                "attest an active version 2 phase or use its completed terminal phase for close")
        if verify_close:
            return verification()["close_record"](milestone, state, refresh=refresh)
        require(args.expect == result["token"], "STALE", "use --expect with the current status token")
        require(state.status == "active" and not any(r.endswith("-close.md") for r in records),
                "INVALID_TRANSITION", "attest before recording completion or close")
        require(checkout.branch == receipt["branch"], "BAD_BRANCH", "use the approved local topic branch")
        milestone.branches(pl, tool, receipt, tool.SETTINGS["phase_branch_check"])
        return verification()["attest"](milestone, state, pl, args, close, lambda: route(pl, args, tool))
    if args.action in WRITES:
        require(args.expect == result["token"], "STALE", "use --expect with the current status token")
        expected = ACTIONS[args.action][0] if args.action in ACTIONS else "active"
        require(result["status"] == expected and not any(r.endswith("-close.md") for r in records),
                "INVALID_TRANSITION", f"cannot {args.action} from {result['status']} or after close")
        if previous is None:
            ignored = subprocess.run(["git", "check-ignore", "-q", "--", milestone.progress],
                                     cwd=pl.root, capture_output=True, timeout=30)
            require(ignored.returncode == 1, "UNTRACKABLE", "the phase checkpoint must be trackable by Git")
    judge = tool.SETTINGS["phase_branch_check"] and args.action not in ("status", "pause")
    if not recorded or args.action == "branch":
        milestone.branches(pl, tool, receipt, judge)
    if wave:
        if args.action in ("wave-start", "wave-resume"):
            require(safe(tool.PLUGIN, "skills/commit-checks/scripts/install.py").is_file(),
                    "MISSING_HELPER", "install the commit checks inspector")
            code, _ = tool.phase_readiness(pl, receipt)
            require(not code or code == 1 and receipt["hook_exception"] == "owner approved",
                    "HOOK_REQUIRED", "restore the required commit checks before work")
        details = milestone.execution.perform(state, args, lambda: route(pl, args, tool))
        result.pop("token")
        return dict(result, **details)
    if args.action == "resume" and "execution" in receipt:
        milestone.execution.resume(state, args.harness)
    if args.action in TEST_ACTIONS:
        details = milestone.tests.perform(state, args, lambda: route(pl, args, tool))
        if args.action == "verify" and args.run_pytest:
            details["replayed"] = milestone.tests.replay(state)
        result.pop("token")
        return dict(result, **details)
    if args.action == "complete" and args.run_pytest:
        require("acceptance" in receipt, "BAD_ACCEPTANCE", "the approved spec did not select locked tests")
        result["replayed"] = milestone.tests.replay(state)
    if args.action not in ACTIONS:
        return result

    if args.action != "pause":
        for script in ("commit-checks/scripts/install.py", "components/scripts/ontology_admission.py",
                       "components/scripts/components_index.py"):
            require(safe(tool.PLUGIN, "skills/" + script).is_file(), "MISSING_HELPER", f"missing {script}")
        code, readiness = tool.phase_readiness(pl, receipt)
        if code == 2:
            raise tool.ToolError("READINESS_ERROR", readiness["error"], exit_code=2)
        if code and receipt["hook_exception"] != "owner approved":
            raise tool.ToolError("HOOK_REQUIRED", "install commit checks or record a phase-scoped owner exception",
                                 data={"readiness": readiness})
        result.update(readiness=readiness, readiness_exit=code, hook_exception=receipt["hook_exception"])
        if args.action == "start":
            require("verification" in receipt, "VERIFICATION_REQUIRED",
                    "new starts require milestone-phase/2 and an approved dvt-verification selection")
            require(receipt["verification"]["driver"] == args.harness, "BAD_DRIVER",
                    "start with the approved implementation harness")
        # The approved spec already exists. Confirm that artifact before changing progress.
        tool.require_ontology_start(pl, "phase", milestone.target)
        selector, delivery = pl.ontology_confirmation
        tool.ontology_call(pl, "confirm", *selector, "--artifact", milestone.spec, delivery=delivery)
        pl.ontology_confirmation = None
        if args.action == "start":
            verification()["begin"](milestone, pl, receipt, args)
    change = dict(**milestone.unit, head=checkout.head, previous=previous, approval_sha256=latest, action=args.action)
    route(pl, args, tool)
    milestone.publish(change)
    result.update(status=ACTIONS[args.action][1], checkpoint_sha256=digest(encode(change)))
    result.pop("token")
    return result


def run(pl, args, tool):
    """Check or advance exactly the requested milestone unit."""
    try:
        require(re.fullmatch(NAME, args.name) and re.fullmatch(PHASE, args.phase), "BAD_UNIT",
                "use one milestone slug and its canonical phase-N")
        route(pl, args, tool)
        require(not args.usage_stdin or args.action == "attest" or
                (args.action in ("start", "resume", "amend", "wave-start", "wave-resume")
                 and tool.git(pl.root, "ls-tree", "HEAD", "--", ".devtools/governed-completion.json")),
                "USAGE", "--usage-stdin applies to governed entry or attest only")
        require(not args.safety_python or args.action in ATTEST | {"start"},
                "USAGE", "--safety-python applies to start and live attestation only")
        require(args.action in ("verify", "complete") or args.run_pytest == (args.action in ("red", "green")),
                "USAGE", "--run-pytest is required for red and green and optional for verify and complete")
        require((args.dec is not None) == (args.action in ("relock", "wave-accept")),
                "USAGE", "relock and wave-accept require --dec DEC-NNN")
        require((args.wave is not None) == args.action.startswith("wave-")
                and (args.action == "wave-audit" or args.candidate is args.adopt is None and not args.track),
                "USAGE", "supply --wave W for wave actions and candidate selectors only for wave-audit")
        if args.action not in WRITES:
            require(args.expect is None, "USAGE", "--expect applies to transitions only")
            return observe(pl, args, tool)
        common = git(pl.root, "rev-parse", "--path-format=absolute", "--git-common-dir")
        lock = Path(os.fsdecode(common.rstrip(b"\n"))) / "dvt-milestone-progress.lock"
        with tool.registration_lock(lock, "BAD_PROGRESS"), tool.ontology_workflow_lock(pl, "init"):
            return observe(pl, args, tool)
    except Refusal as exc:
        raise tool.ToolError(*exc.args) from exc
    except RecursionError as exc:
        raise tool.ToolError("DEPENDENCY", "dependency chain too deep to verify") from exc
    except (OSError, UnicodeError, ValueError, subprocess.SubprocessError) as exc:
        raise tool.ToolError("BAD_PROGRESS", str(exc)) from exc
