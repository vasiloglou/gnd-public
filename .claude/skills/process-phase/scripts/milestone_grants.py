"""Private, installed-only milestone grants and owner-signed capture path repair.

Start this helper with a trusted absolute Python 3.11+ and -I -S -B. The account,
runtime, installation and initial pins must be authenticated independently. Only
prepare, inspect and capture-preview produce private output. See the milestone guide for setup.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import shlex
import stat
import subprocess
import sys
import time
import tomllib
from types import SimpleNamespace


LIMIT = 1 << 20
STATE_LIMIT = 4 * LIMIT
MAX_INT = (1 << 63) - 1
REFUSAL = "milestone grant refused"
NAMESPACE = "dev-tools-milestone-grant"
REPAIR_NAMESPACE = "dev-tools-capture-repair"
CAPTURE = "skills/coders/scripts/usage_capture.py"
EVENTS = ("UserPromptSubmit", "Stop")
FLAGS = ("-E", "-s", "-S", "-B")
ACTIONS = {
    "capture": "source data",
    "setup": "source data commands",
    "controller": "source data commands budget",
    "review": "reviewer data budget",
    "commit": "branch commit_scope",
}
ROUTER = "skills/workflow-routing/scripts/setup.py"
MANIFEST = ".claude-plugin/plugin.json"
ENTRIES = {f"skills/{entry}/scripts/milestone_grants.py"
           for entry in ("process-milestone-phase", "process-phase")}
COUNTERS = ("calls", "micro_usd")
CLOSED = {"once", "never", "local-only"}
EMERGENCY = b"revoked\n"


def require(condition):
    if not condition:
        raise ValueError(REFUSAL)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def decode(raw, limit=LIMIT, *, exact=True):
    require(type(raw) is bytes and len(raw) <= limit)
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(type(value) is dict and (not exact or canonical(value) == raw))
    return value


def fields(value, keys):
    require(type(value) is dict and value.keys() == set(keys.split()))


def number(value, minimum=0, maximum=MAX_INT):
    require(type(value) is int and minimum <= value <= maximum)


def version(value):
    number(value["version"], 1, 1)


def hex_id(value):
    require(type(value) is str and re.fullmatch("[a-f0-9]{64}", value))


def text(value, limit=256):
    require(type(value) is str and 0 < len(value) <= limit and value.isprintable()
            and value == value.strip() and not set("*?[]\\").intersection(value))
    return value


def name(value):
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./:@+-]*", text(value)))


def scope(value):
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,127}", text(value)))


def items(values, *, empty=False, distinct=True):
    require(type(values) is list and int(not empty) <= len(values) <= 128)
    if distinct:
        require(len({canonical(value) for value in values}) == len(values))
    return values


def denials(values):
    require(all(value in ACTIONS for value in items(values, empty=True)))
    return set(values)


def path_value(value, *, relative=False):
    path = Path(text(value, 4096))
    require(path.is_absolute() != relative and path.anchor != "//" and path.parts
            and ".." not in path.parts and str(path) == value and path != Path("/"))
    if relative:
        require(all(part.casefold() != ".git" for part in path.parts))
    return path


def identity(value):
    fields(value, "path device inode")
    number(value["device"], maximum=2**64 - 1)
    number(value["inode"], 1, 2**64 - 1)
    return path_value(value["path"])


def tree_map(values):
    trees = {}
    admins = set()
    for tree in items(values):
        fields(tree, "root admin refs")
        root, admin = identity(tree["root"]), identity(tree["admin"])
        require(root not in trees and admin not in admins)
        trees[root] = tree
        admins.add(admin)
        for ref in items(tree["refs"]):
            require(re.fullmatch(r"refs/heads/[A-Za-z0-9][A-Za-z0-9_./-]*", text(ref))
                    and ref.casefold() not in ("refs/heads/main", "refs/heads/master", "refs/heads/head")
                    and ".." not in ref and not ref.endswith(".")
                    and all(part and not part.startswith(".") and not part.endswith(".lock")
                            for part in ref.split("/")))
    return trees


def executable(value):
    fields(value, "path sha256")
    hex_id(value["sha256"])
    return path_value(value["path"])


def counts(value):
    fields(value, "calls micro_usd")
    for key in COUNTERS:
        number(value[key])


def validate_terms(terms):
    """Validate every alternative, including those unrelated to the current request."""
    fields(terms, "client worktrees expires actions")
    require(terms["client"] in ("codex", "claude"))
    number(terms["expires"], 1, 253402300799)
    trees = tree_map(terms["worktrees"])
    refs = {ref for tree in trees.values() for ref in tree["refs"]}
    actions = terms["actions"]
    require(type(actions) is dict and actions and actions.keys() <= ACTIONS.keys())
    ceiling = None
    for action, rows in actions.items():
        for row in items(rows):
            fields(row, ACTIONS[action])
            if "source" in row:
                fields(row["source"], "kind executable")
                name(row["source"]["kind"])
                executable(row["source"]["executable"])
            if "data" in row:
                data = row["data"]
                fields(data, "read send private_paths retention_days")
                number(data["retention_days"], 0, 36500)
                for label in items(data["read"]) + items(data["send"], empty=True):
                    name(label)
                require(set(data["send"]) <= set(data["read"]))
                for value in items(data["private_paths"], empty=True):
                    path_value(value)
            if "commands" in row:
                for command in items(row["commands"]):
                    fields(command, "executable argv")
                    executable(command["executable"])
                    for arg in items(command["argv"], empty=True, distinct=False):
                        text(arg, 4096)
            if "reviewer" in row:
                reviewer = row["reviewer"]
                fields(reviewer, "route recipient model effort subjects")
                for key in ("route", "recipient", "model", "effort"):
                    name(reviewer[key])
                for subject in items(reviewer["subjects"]):
                    name(subject)
            if "commit_scope" in row:
                commit = row["commit_scope"]
                fields(commit, "operation paths")
                require(row["branch"] in refs and commit["operation"] == "commit")
                for value in items(commit["paths"]):
                    require(not value.startswith((":", "-")))
                    path_value(value, relative=True)
            if "budget" in row:
                budget = row["budget"]
                fields(budget, "milestone cumulative")
                for level in budget.values():
                    counts(level)
                require(all(budget["milestone"][k] <= budget["cumulative"][k] for k in COUNTERS))
                require(ceiling is None or budget == ceiling)
                ceiling = budget
    return ceiling


# Trust is rooted in protected ancestors. No path supplied by a project is an
# executable or a store location. Reject links before opening even a read-only file.
def safe_mode(info, *, private=False, directory=False):
    require(info.st_uid == os.getuid() or (not private and info.st_uid == 0))
    require(not info.st_mode & (0o077 if private else 0o022))
    require(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
    if not directory:
        require(info.st_nlink == 1 or (not private and info.st_uid == 0))


def directory(path, *, private=False):
    require(path.is_absolute() and ".." not in path.parts and path.resolve(strict=True) == path)
    for parent in path.parents:
        info = parent.lstat()
        if info.st_uid == 0 and info.st_mode & stat.S_ISVTX and stat.S_ISDIR(info.st_mode):
            continue  # A system sticky temp directory may hold an owner-only subtree.
        safe_mode(info, directory=True)
    info = path.lstat()
    safe_mode(info, directory=True, private=private)
    return info


def exists(path):
    try:
        path.lstat()
        return True
    except FileNotFoundError:
        return False


def outside_git(path):
    for parent in (path, *path.parents):
        require(parent.name.casefold() != ".git" and not exists(parent / ".git")
                and not (exists(parent / "HEAD") and
                         (exists(parent / "objects") or exists(parent / "commondir"))))


def separate(path, roots):
    for root in roots:
        require(not path.is_relative_to(root) and not root.is_relative_to(path))


@contextlib.contextmanager
def reader(path, *, private=False, checked_parent=False):
    if not checked_parent:
        directory(path.parent)
    before = path.lstat()
    safe_mode(before, private=private)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        safe_mode(info, private=private)
        require(os.path.samestat(before, info))
        yield stream
        after = os.fstat(fd)
        require(info.st_ctime_ns == after.st_ctime_ns and os.path.samestat(info, path.lstat()))


def read(path, limit=LIMIT, *, private=False):
    with reader(path, private=private) as stream:
        raw = stream.read(limit + 1)
        require(len(raw) <= limit)
        return raw


def pinned_binary(pin, forbidden):
    path = executable(pin)
    separate(path, forbidden)
    outside_git(path.parent)
    with reader(path) as stream:
        require(os.access(path, os.X_OK) and not os.fstat(stream.fileno()).st_mode & 0o6000)
        require(hashlib.file_digest(stream, "sha256").hexdigest() == pin["sha256"])
    return str(path)


def cache_marker(path):
    """Only plain, non-executable, empty or timestamp files can be transient."""
    with reader(path, checked_parent=True) as stream:
        info = os.fstat(stream.fileno())
        require(info.st_nlink == 1 and not info.st_mode & 0o7111)
        require(re.fullmatch(rb"(?:[0-9]{1,16}|[0-9]{4}-[0-9]{2}-[0-9]{2}T"
                             rb"[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,9})?Z)?\n?", stream.read(64)))


def installation_payload(root, expected=None):
    """Use the same narrow cache exclusions for provisioning and verification."""
    directory(root)
    outside_git(root)
    payload = {}

    def visit(parent):
        for path in parent.iterdir():
            # Never adopt compiled Python, even under a pre-existing pin or on
            # a case-insensitive volume. Empty cache directories count too.
            name = path.name.casefold()
            require(name != "__pycache__" and not name.endswith((".pyc", ".pyo")))
            info = path.lstat()
            if path == root / ".in_use":
                safe_mode(info, directory=True)
                for marker in path.iterdir():
                    require(re.fullmatch("[1-9][0-9]{0,9}", marker.name))
                    cache_marker(marker)
            elif path == root / ".orphaned_at":
                cache_marker(path)
            elif stat.S_ISDIR(info.st_mode):
                safe_mode(info, directory=True)
                visit(path)
            else:
                key = path.relative_to(root).as_posix()
                require((expected is None or key in expected) and info.st_nlink == 1)
                with reader(path, checked_parent=True) as stream:
                    payload[key] = hashlib.file_digest(stream, "sha256").hexdigest()

    visit(root)
    return payload


def installation(pin, provider, forbidden):
    """Authenticate the complete installation before loading its resolver."""
    fields(pin, "root payload")
    root = path_value(pin["root"])
    separate(root, forbidden)
    script = Path(__file__)
    require(script.is_absolute() and script.relative_to(root).as_posix() in ENTRIES)
    payload = pin["payload"]
    required = ENTRIES | {MANIFEST, ROUTER, "skills/workflow-routing/scripts/hook_setup.py", "bin/dvt-python"}
    require(type(payload) is dict and required <= payload.keys() and len(payload) <= 4096)
    require(len({payload[path] for path in ENTRIES}) == 1)
    require(installation_payload(root, payload) == payload)
    manifest = decode(read(root / MANIFEST), exact=False)
    require(manifest["name"] == provider and re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])
            and manifest["repository"] == "https://github.com/vasiloglou/dev-tools")
    return root


def run(argv, data=b"", *, reject=False, cwd="/", git=None):
    # No Git discovery in the caller's cwd, agent socket, forwarded configuration,
    # executable overrides, Python paths or shell. Children never receive a tty.
    env = dict(PATH="/usr/bin:/bin", LC_ALL="C", HOME="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL="/dev/null", GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    if git is not None:
        require(Path(git).name == "git")
        env.update(PATH=f"{Path(git).parent}:/usr/bin:/bin", GIT_NO_REPLACE_OBJECTS="1", GIT_ALLOW_PROTOCOL="")
    done = subprocess.run(argv, cwd=cwd, env=env, input=data, capture_output=True, timeout=30)
    require(done.returncode > 0 if reject else done.returncode == 0)
    return done.stdout


def live_identity(pin):
    path = identity(pin)
    info = directory(path)
    require(info.st_uid == os.getuid() and (info.st_dev, info.st_ino) == (pin["device"], pin["inode"]))
    return path


def git_config(git, common):
    """Feed bytes to Git's parser. Never execute Git in or against the checkout."""
    require(not exists(common / "commondir") and not exists(common / "config.worktree"))
    directory(common / "objects")
    directory(common / "refs")
    read(common / "HEAD", 4096)
    config = read(common / "config")
    parse = [git, "config", "--no-includes", "--null", "--file", "-"]
    raw = run([*parse, "--list"], config)
    seen = set()
    for entry in raw.split(b"\0"):
        key, _, value = entry.partition(b"\n")
        key = key.lower()
        require(not key.startswith((b"include.", b"includeif.", b"extensions."))
                and key != b"core.worktree")
        if key in (b"core.bare", b"core.repositoryformatversion"):
            require(key not in seen)
            seen.add(key)
        if key == b"core.repositoryformatversion":
            require(value == b"0")
    if b"core.bare" in seen:
        # Git distinguishes explicit empty (false) from an implicit switch (true).
        require(run([*parse, "--type=bool", "--get-all", "core.bare"], config) == b"false\0")


def membership(tree, common):
    root = live_identity(tree["root"])
    admin = live_identity(tree["admin"])
    if admin == common:
        require(root / ".git" == common)
    else:
        require(admin.parent == common / "worktrees")
        require(read(root / ".git") == b"gitdir: " + os.fsencode(admin) + b"\n")
        require(read(admin / "gitdir") == os.fsencode(root / ".git") + b"\n")
        require(read(admin / "commondir") in (b"../..\n", os.fsencode(common) + b"\n"))
    require(not exists(admin / "config.worktree"))
    return admin


def attached(git, common, admin, approved):
    """Support the files ref backend. A symbolic but unborn branch is insufficient."""
    head = read(admin / "HEAD", 4096)
    ref, = [r for r in approved if head == f"ref: {r}\n".encode()]
    run([git, "check-ref-format", ref])
    loose = common / ref
    if exists(loose):
        oid = read(loose, 128).removesuffix(b"\n")
    else:
        packed = read(common / "packed-refs")
        oid, = [line[:40] for line in packed.splitlines() if line[40:] == b" " + ref.encode()]
    require(re.fullmatch(b"[0-9a-f]{40}", oid) and int(oid, 16) != 0)
    return ref


def local_denials(root):
    policy = root / ".devtools/milestone-grants.json"
    require(policy.resolve() == policy)
    if not exists(policy):
        return set()
    local = decode(read(policy), exact=False)
    fields(local, "version denied")
    version(local)
    return denials(local["denied"])


def route(router, plugin, provider, root, client, *, repairing=False):
    """Use only the pinned resolver's data reader. Do not invoke its setup CLI."""
    config = ".devtools/workflow-routing.json"
    for relative in (config, ".devtools/workflow-routing/hooks.json", ".devtools-receipt.json",
                     ".devtools.toml", ".codex/config.toml", ".claude/settings.json", ".claude/settings.local.json"):
        path = root / relative
        require(path.resolve() == path)
        if exists(path):
            if repairing and relative.startswith(f".{client}/"):
                client_settings(path, client, provider, toml=relative == ".codex/config.toml")
            else:
                read(path)  # Require bounded regular inputs even for optional settings.
    saved = decode(read(root / config), exact=False)
    require(saved["workflow"] == "milestone" and saved["delivery"][client] == "plugin"
            and saved["providers"][client] == provider)
    require(router["resolve_workflow"](root, plugin=plugin, harness=client, requested="milestone") == "milestone")


@contextlib.contextmanager
def temporary(parent, value):
    path = parent / (".pending-" + secrets.token_hex(32))
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(value)
            stream.flush()
            os.fsync(stream.fileno())
        yield path
    finally:
        path.unlink(missing_ok=True)


def signature_bytes(value):
    require(type(value) is str and len(value) <= 16384)
    require(re.fullmatch(r"-----BEGIN SSH SIGNATURE-----\n[A-Za-z0-9+/=\n]+\n-----END SSH SIGNATURE-----\n", value))
    return value.encode("ascii")


class Host:
    """Single independently provisioned account and clone, with no discovery fallback."""

    def __init__(self, state: Path, witness: Path):
        self.state = state
        self.witness = witness
        self.ready = state / "ready.json"
        # Owner-protected and backed up independently of *both* store directories.
        self.hold = state.parent / ".devtools-grant-hold"
        pins = decode(read(state / "host.json", private=True))
        fields(pins, "version principal signers_sha256 git verifier clone provider installation worktrees denied"
               + (" previous_root" if "previous_root" in pins else ""))
        version(pins)
        require(pins["provider"] in ("dvtm", "dvtp"))
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.@+-]{0,127}", pins["principal"]))
        hex_id(pins["signers_sha256"])
        executable(pins["git"])
        executable(pins["verifier"])
        self.denied = denials(pins["denied"])
        self.pins = pins
        self.common = identity(pins["clone"])
        require(self.common.name == ".git")
        self.trees = tree_map(pins["worktrees"])
        for root, tree in self.trees.items():
            admin = Path(tree["admin"]["path"])
            if root == self.common.parent:
                require(admin == self.common)
            else:
                require(admin.parent == self.common / "worktrees")
        self.private = (state, witness, self.hold)
        self.projects = {self.common.parent, *self.trees}
        for root in self.projects:
            separate(root, self.private)
            separate(root, self.projects - {root})
        self.plugin = installation(pins["installation"], pins["provider"], (*self.private, *self.projects))
        self.forbidden = (*self.private, *self.projects, self.plugin)
        self.binding = dict(clone=pins["clone"], provider=pins["provider"],
                            installation_sha256=digest(canonical(pins["installation"])),
                            authority_sha256=digest(canonical({k: pins[k] for k in
                                ("principal", "signers_sha256", "git", "verifier")})))
        self.previous = None
        if "previous_root" in pins:
            self.previous = path_value(pins["previous_root"])
            separate(self.previous, self.forbidden)

    def moved_binding(self):
        """Reconstruct the old binding using only the fully authenticated current payload."""
        require(self.previous is not None)
        original = dict(self.pins["installation"], root=str(self.previous))
        return dict(self.binding, installation_sha256=digest(canonical(original)))

    def emergency(self, hold=None):
        """Keep any earlier intent and invalidate readiness independently of the hold."""
        try:
            publish(self.hold, EMERGENCY + (hold or b"").removeprefix(EMERGENCY))
        finally:
            self.ready.unlink(missing_ok=True)
            sync_dir(self.state)

    def signer(self):
        signers = self.state / "allowed_signers"
        raw = read(signers, private=True)
        require(digest(raw) == self.pins["signers_sha256"])
        # Exact, unique principals and plain keys only. Reject lists, patterns,
        # certificate authorities and options, even on another principal's row.
        principals = set()
        for line in raw.decode().splitlines():
            principal, algorithm, key, *_ = line.split()
            require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.@+-]{0,127}", principal)
                    and principal not in principals and algorithm == "ssh-ed25519"
                    and re.fullmatch(r"[A-Za-z0-9+/=]+", key))
            principals.add(principal)
        require(self.pins["principal"] in principals)
        return pinned_binary(self.pins["verifier"], self.forbidden), signers

    def verify(self, document, signature):
        self.verify_signature(document, signature, NAMESPACE)

    def verify_signature(self, document, signature, namespace):
        verifier, signers = self.signer()
        with temporary(self.state, signature_bytes(signature)) as path:
            command = [verifier, "-Y", "verify", "-I", self.pins["principal"], "-f", str(signers),
                       "-n", namespace, "-s", str(path)]
            run(command, document)
            # A pinned program that silently succeeds on all input is unusable.
            run(command, document + b"\n", reject=True)

    def producers(self, terms):
        binaries = {}
        private_paths = set()
        for rows in terms["actions"].values():
            for row in rows:
                sources = [row["source"]] if "source" in row else []
                for source in sources + row.get("commands", []):
                    pin = source["executable"]
                    if pin["path"] not in binaries:
                        # A command may name the already verified installed launcher.
                        pinned_binary(pin, (*self.private, *self.projects))
                        binaries[pin["path"]] = pin
                    require(binaries[pin["path"]] == pin)
                private_paths.update(row.get("data", {}).get("private_paths", []))
        for value in private_paths:
            path = Path(value)
            separate(path, self.forbidden)
            directory(path.parent)
            info = path.lstat()
            is_dir = stat.S_ISDIR(info.st_mode)
            safe_mode(info, directory=is_dir, private=True)
            outside_git(path if is_dir else path.parent)

    def live(self, terms, repo=None, action=None, *, repairing=False):
        """Check all identities and sources, and the current tree's exact attached pair at use."""
        require(time.time() < terms["expires"] and action not in self.denied)
        router, denied = self._context(terms, repo, action, repairing=repairing)
        require(not denied.intersection(terms["actions"] if repo is None else {action}))
        return router, denied

    def _context(self, terms, repo=None, action=None, *, repairing=False):
        """Collect restrictions even on trees outside a narrower intake request."""
        trees = tree_map(terms["worktrees"])
        require(repo is None or (isinstance(repo, Path) and repo in trees))
        router = runpy.run_path(str(self.plugin / ROUTER))
        git = pinned_binary(self.pins["git"], self.forbidden)
        if sys.platform == "darwin":
            # The Xcode dispatcher can select a different tool without changing bytes.
            require(not os.path.samefile(git, "/usr/bin/git"))
        common = live_identity(self.pins["clone"])
        git_config(git, common)
        self.producers(terms)
        denied = self.denied | local_denials(common.parent)
        for root, tree in trees.items():
            allowed = self.trees[root]
            require(tree["root"] == allowed["root"] and tree["admin"] == allowed["admin"]
                    and set(tree["refs"]) <= set(allowed["refs"]))
            admin = membership(tree, common)
            route(router, self.plugin, self.pins["provider"], root, terms["client"], repairing=repairing)
            denied.update(local_denials(root))
            if repo == root or (repairing and terms["client"] == "codex"):
                ref = attached(git, common, admin, tree["refs"])
                if action == "commit":
                    require(any(row["branch"] == ref for row in terms["actions"][action]))
        if repairing and terms["client"] == "codex" and common.parent not in trees:
            route(router, self.plugin, self.pins["provider"], common.parent, "codex", repairing=True)
        return router, denied


def proposal(raw):
    value = decode(raw)
    fields(value, "version lineage generation prior_revision operation challenge challenge_expires "
                  "clone provider installation_sha256 authority_sha256 host_sha256 prior_sha256 "
                  "uncertain restore terms")
    version(value)
    for key in ("lineage", "challenge", "installation_sha256", "authority_sha256", "host_sha256", "prior_sha256"):
        hex_id(value[key])
    number(value["generation"], 1)
    number(value["prior_revision"])
    identity(value["clone"])
    require(value["operation"] in ("initial", "amend", "recover") and value["provider"] in ("dvtm", "dvtp"))
    if value["operation"] != "recover":
        require((value["generation"] == 1) == (value["operation"] == "initial"))
    require(type(value["uncertain"]) is bool)
    if value["restore"] not in (None, "@repository"):
        scope(value["restore"])
    validate_terms(value["terms"])
    number(value["challenge_expires"], 1, value["terms"]["expires"])
    return value


def marker(row, *, stored=False):
    fields(row, "choice denied")
    choice = row["choice"]
    require(choice in CLOSED | {"standing", "declined"})
    denied = denials(row["denied"])
    if stored and choice == "standing":
        # Intake can narrow a standing scope. Incoming standing answers
        # still require an empty denial list.
        require(denied < ACTIONS.keys())
        return
    require((choice == "declined") == bool(denied))


def validate_ledger(state, host):
    """Check structure even for inspection, negative transitions and recovery."""
    keys = "version lineage revision generation grant revoked pending restrictions opt_out spent"
    for optional in ("entries", "reservations"):
        if optional in state:
            require(state["revision"] and state["grant"])
            keys += " " + optional
    number(state["revision"])
    fields(state, keys + (" clone uncertain" if state["revision"] else ""))
    version(state)
    hex_id(state["lineage"])
    number(state["generation"], 0, state["revision"])
    require(type(state["revoked"]) is bool and type(state["opt_out"]) is bool)
    if state["revision"]:
        identity(state["clone"])
        require(state["clone"] == host.pins["clone"] and type(state["uncertain"]) is bool)
    else:
        require(not state["revoked"] and not state["opt_out"] and state["pending"] is None
                and not state["restrictions"] and not state["spent"]["milestones"])
    restrictions = state["restrictions"]
    require(type(restrictions) is dict and len(restrictions) <= 4096)
    for milestone, row in restrictions.items():
        scope(milestone)
        marker(row, stored=True)
    spent = state["spent"]
    fields(spent, "cumulative milestones")
    counts(spent["cumulative"])
    require(type(spent["milestones"]) is dict and spent["milestones"].keys() <= restrictions.keys())
    for balance in spent["milestones"].values():
        counts(balance)
    for key in COUNTERS:
        require(sum(row[key] for row in spent["milestones"].values()) == spent["cumulative"][key])
    entries = state.get("entries", [])
    require(type(entries) is list and len(entries) == len(set(entries)))
    for entry in entries:
        hex_id(entry)
    reservations = state.get("reservations", {})
    require(type(reservations) is dict)
    totals = {}
    for identifier, reservation in reservations.items():
        hex_id(identifier)
        fields(reservation, "action milestone request_sha256 micro_usd")
        hex_id(reservation["request_sha256"])
        number(reservation["micro_usd"])
        milestone = reservation["milestone"]
        require(milestone in restrictions)
        if reservation["action"] == "commit":
            require(reservation["micro_usd"] == 0)
        else:
            require(reservation["action"] == "review")
            total = totals.setdefault(milestone, dict.fromkeys(COUNTERS, 0))
            total["calls"] += 1
            total["micro_usd"] += reservation["micro_usd"]
            require(all(total[k] <= spent["milestones"][milestone][k] for k in COUNTERS))
    pending = state["pending"]
    if pending is not None:
        fields(pending, "sha256 challenge operation expires prior_revision")
        hex_id(pending["sha256"])
        hex_id(pending["challenge"])
        number(pending["expires"], 1, 253402300799)
        number(pending["prior_revision"])
        require(pending["prior_revision"] == state["revision"] - 1 and pending["operation"] == operation(state))
    grant = state["grant"]
    if grant is None:
        require(state["generation"] == 0 and not spent["milestones"])
        return None
    fields(grant, "document signature")
    signature_bytes(grant["signature"])
    signed = proposal(grant["document"].encode())
    require(signed["clone"] == state["clone"] and signed["lineage"] == state["lineage"]
            and signed["generation"] == state["generation"] and signed["prior_revision"] + 2 <= state["revision"]
            and (state["revoked"] or signed["uncertain"] == state["uncertain"]))
    return signed


def operation(state):
    if state["revoked"]:
        return "recover"
    return "initial" if state["grant"] is None else "amend"


def remaining(state, terms):
    budget = validate_terms(terms) if terms else None

    def balance(level, spent):
        if not budget or state.get("uncertain"):
            return dict.fromkeys(COUNTERS, 0)
        return {key: max(0, budget[level][key] - spent.get(key, 0)) for key in COUNTERS}

    spent = state["spent"]
    return dict(cumulative=balance("cumulative", spent["cumulative"]),
                milestones={key: balance("milestone", spent["milestones"].get(key, {}))
                            for key in state["restrictions"]})


def launch_capacity(state, terms, milestone):
    """Require a call at both levels and distinguish an exact balance from an overrun."""
    require(not state.get("uncertain"))
    budget = validate_terms(terms)
    spent = state["spent"]
    local = spent["milestones"].get(milestone, dict.fromkeys(COUNTERS, 0))
    balances = []
    for level, row in (("milestone", local), ("cumulative", spent["cumulative"])):
        require(row["calls"] < budget[level]["calls"] and row["micro_usd"] <= budget[level]["micro_usd"])
        balances.append(budget[level]["micro_usd"] - row["micro_usd"])
    return min(balances)


def sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publish(path, data):
    with temporary(path.parent, data) as pending:
        os.replace(pending, path)
        sync_dir(path.parent)


def head(raw, revision):
    return dict(version=1, revision=revision, sha256=digest(raw))


def close_scopes(state):
    """A missing decision may have applied to any scope or the entire clone."""
    state.update(revoked=True, pending=None, uncertain=True, opt_out=True)
    for row in state["restrictions"].values():
        row.update(choice="local-only", denied=[])


class Transaction:
    """Require a positive publication record as well as matching ledger and witness."""

    def __init__(self, host, recovery, hold, ready):
        self.host = host
        self.ledger = host.state / "ledger.json"
        self.witness = host.witness / "head.json"
        self.intent = host.witness / "publishing.json"
        raw = read(self.ledger, STATE_LIMIT, private=True)
        self.state = decode(raw, STATE_LIMIT)
        self.signed = validate_ledger(self.state, host)
        self.prior = head(raw, self.state["revision"])
        self.anchor = decode(read(self.witness, private=True))
        fields(self.anchor, "version revision sha256")
        version(self.anchor)
        number(self.anchor["revision"])
        hex_id(self.anchor["sha256"])
        publishing = exists(self.intent)
        if hold is None and not publishing and ready == canonical(self.prior):
            require(self.anchor == self.prior)
            return
        require(recovery)
        emergency = hold is not None and hold.startswith(EMERGENCY)
        if publishing:
            raw_intent = read(self.intent, private=True)
        if publishing and not (emergency and self.anchor == self.prior):
            require(hold is not None and hold.removeprefix(EMERGENCY) == raw_intent)
            intent = decode(raw_intent)
            fields(intent, "before after")
            for fingerprint in intent.values():
                hex_id(fingerprint)
            if intent["after"] == digest(canonical(self.prior)):
                # Both independent copies cover the new ledger, even if the
                # witness rename failed. All restrictive changes survived.
                require(self.anchor == self.prior or intent["before"] == digest(canonical(self.anchor)))
                if emergency or ready != raw_intent:
                    close_scopes(self.state)
                else:
                    self.state.update(revoked=True, uncertain=True, pending=None)
                return
            require(intent["before"] == digest(canonical(self.anchor)))
        # A matching *old* pair proves no more than a safe starting point for
        # recovery. Only a fresh signature can lift the resulting restrictions.
        require(self.anchor == self.prior)
        close_scopes(self.state)

    def save(self):
        state = self.state
        state["revision"] += 1
        state["clone"] = self.host.pins["clone"]
        state.setdefault("uncertain", False)
        validate_ledger(state, self.host)
        raw = canonical(state)
        require(len(raw) <= STATE_LIMIT)
        following = canonical(head(raw, state["revision"]))
        # Finish a corroborated rename, then retire the previous intent while
        # still held. A second fault cannot pair an old intent with a new hold.
        if self.anchor != self.prior:
            publish(self.witness, canonical(self.prior))
        if exists(self.intent):
            self.intent.unlink()
            sync_dir(self.host.witness)
        intent = canonical(dict(before=digest(canonical(self.prior)), after=digest(following)))
        # Invalidate the positive record before touching the independent hold.
        # Only a durable new ledger and head can make this revision ready.
        try:
            publish(self.host.ready, intent)
        except OSError:
            self.host.emergency()
            raise
        publish(self.host.hold, intent)
        publish(self.intent, intent)
        publish(self.ledger, raw)
        publish(self.witness, following)
        try:
            self.intent.unlink()
            sync_dir(self.host.witness)
            self.host.hold.unlink()
            sync_dir(self.host.hold.parent)
            publish(self.host.ready, following)
        except OSError:
            # Neither failed cleanup nor an ambiguous final rename is success.
            self.host.emergency()
            raise

    def proof(self):
        require(self.signed)
        binding = self.host.binding
        if self.signed["installation_sha256"] != binding["installation_sha256"]:
            binding = self.host.moved_binding()
        require(all(self.signed[key] == value for key, value in binding.items()))
        grant = self.state["grant"]
        self.host.verify(grant["document"].encode(), grant["signature"])
        return self.signed["terms"]

    def eligible(self, repo, client, milestone, action, *, repairing=False, dispatch=False):
        """Always apply both the signed terms and the live restrictions under the same lock."""
        scope(milestone)
        row = self.state["restrictions"][milestone]
        require(not self.state["revoked"] and not self.state["opt_out"] and row["choice"] not in CLOSED
                and action in ACTIONS and action not in row["denied"])
        terms = self.proof()
        require(terms["client"] == client and action in terms["actions"] and isinstance(repo, Path))
        router, denied = self.host.live(terms, repo, action, repairing=repairing)
        denied.update(row["denied"])
        if repairing:
            require("setup" not in denied)
        if action in ("controller", "review") and not dispatch and launch_capacity(self.state, terms, milestone) == 0:
            # check() returns the whole action, without selecting a request.
            # Every alternative it exposes must qualify for zero provider cost.
            require(action == "review")
            adapter, checks = local_adapter()
            for approved in terms["actions"][action]:
                adapter["verify_runtime"](self.host, approved, checks)
        require(time.time() < terms["expires"])
        return terms, router, denied

    def reserve(self, request, terms, maximum):
        """Irrevocably spend before a launch. Never hand out a dispatch credential."""
        state = self.state
        require(not state["uncertain"] and state["pending"] is None)
        number(maximum)
        key, milestone, action = request["id"], request["milestone"], request["action"]
        hex_id(key)
        receipts = state.setdefault("reservations", {})
        require(key not in receipts)
        if action == "review":
            require(maximum <= launch_capacity(state, terms, milestone))
            spent = state["spent"]
            local = spent["milestones"].setdefault(milestone, dict.fromkeys(COUNTERS, 0))
            for row in (local, spent["cumulative"]):
                row["calls"] += 1
                row["micro_usd"] += maximum
        else:
            require(action == "commit" and maximum == 0)
        receipts[key] = dict(action=action, milestone=milestone, micro_usd=maximum,
                             request_sha256=digest(canonical(request)))
        self.save()


@contextlib.contextmanager
def locked(mode="read"):
    """Resolve no host paths at import time. Filter all boundary failures here."""
    try:
        require(os.name == "posix" and sys.version_info >= (3, 11) and sys.flags.isolated
                and sys.flags.no_site and sys.flags.dont_write_bytecode and os.getuid() == os.geteuid())
        import fcntl
        import pwd

        home = path_value(pwd.getpwuid(os.getuid()).pw_dir)
        require(directory(home).st_uid == os.getuid())
        state, witness = home / ".devtools-grants", home / ".devtools-grant-witness"
        info = directory(state, private=True)
        outside_git(state)
        fd = os.open(state, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            require(os.path.samestat(info, os.fstat(fd)) and os.path.samestat(info, state.lstat()))
            host = Host(state, witness)
            hold = read(host.hold, private=True) if exists(host.hold) else None
            ready = read(host.ready, private=True) if exists(host.ready) else None
            if mode == "inspect" and (hold is not None or ready is None):
                yield None
                return
            try:
                require(not os.path.samestat(info, directory(witness, private=True)))
                outside_git(witness)
                tx = Transaction(host, mode in ("recover", "revoke"), hold, ready)
            except (ValueError, OSError, KeyError, TypeError, AttributeError, RecursionError):
                # Only verified roots and an authenticated installation reach
                # here. Never copy suspect fields into a response or new ledger.
                if mode in ("revoke", "restrict"):
                    host.emergency(hold)
                if mode != "revoke":
                    raise
                tx = None
            if tx is not None:
                tx.lock_info = info
            yield tx
        finally:
            os.close(fd)
    except Exception:
        raise ValueError(REFUSAL) from None


def pending_for(document, signed):
    return dict(sha256=digest(document), challenge=signed["challenge"], operation=signed["operation"],
                expires=signed["challenge_expires"], prior_revision=signed["prior_revision"])


class GrantStore:
    """Owner administration, comparison and separately authenticated synchronous actions."""

    def prepare(self, terms: dict, *, recovery: bool = False, restore: str | None = None) -> bytes:
        with locked("recover" if recovery else "read") as tx:
            state, host = tx.state, tx.host
            require(recovery is state["revoked"])
            if restore == "@repository":
                require(state["opt_out"])
            elif restore is not None:
                scope(restore)
                require(not state["opt_out"] and (restore in state["restrictions"] or state.get("uncertain")))
            validate_terms(terms)
            host.signer()
            host.live(terms)
            signed = dict(version=1, **host.binding, lineage=state["lineage"], generation=state["generation"] + 1,
                          operation=operation(state), prior_revision=state["revision"], prior_sha256=tx.prior["sha256"],
                          host_sha256=digest(canonical(host.pins)), uncertain=state.get("uncertain", False),
                          challenge=secrets.token_hex(32), challenge_expires=min(int(time.time()) + 600, terms["expires"]),
                          restore=restore, terms=terms)
            document = canonical(signed)
            proposal(document)
            state["pending"] = pending_for(document, signed)
            tx.save()
            return document

    def apply(self, document: bytes, signature: bytes) -> None:
        with locked() as tx:
            state, host = tx.state, tx.host
            signed = proposal(document)
            require(state["pending"] == pending_for(document, signed)
                    and signed["lineage"] == state["lineage"] and signed["generation"] == state["generation"] + 1
                    and signed["host_sha256"] == digest(canonical(host.pins))
                    and all(signed[key] == value for key, value in host.binding.items())
                    and signed["uncertain"] == state["uncertain"] and time.time() < signed["challenge_expires"])
            proof = signature.decode("ascii")
            host.verify(document, proof)
            host.live(signed["terms"])
            require(time.time() < signed["challenge_expires"])
            state.update(generation=signed["generation"], pending=None, revoked=False,
                         grant=dict(document=document.decode(), signature=proof))
            restore = signed["restore"]
            if restore == "@repository":
                state["opt_out"] = False
            elif restore is not None:
                state["restrictions"][restore] = dict(choice="standing", denied=[])
            tx.save()

    def inspect(self) -> dict:
        with locked("inspect") as tx:
            if tx is None:
                return dict(active=False, revoked=True, uncertain=True, held=True)
            state = tx.state
            terms = tx.signed["terms"] if tx.signed else None
            active = False
            if terms and not state["revoked"] and not state["opt_out"]:
                try:
                    tx.proof()
                    active = time.time() < terms["expires"]
                except (OSError, ValueError, subprocess.SubprocessError):
                    pass
            return dict(active=active, terms=terms, remaining=remaining(state, terms),
                        principal=tx.host.pins["principal"], provider=tx.host.pins["provider"],
                        clone=tx.host.pins["clone"], pending=state["pending"],
                        expires=terms["expires"] if terms else None, denied=sorted(tx.host.denied),
                        **{key: state.get(key, False) for key in ("generation", "revision", "revoked", "opt_out",
                                                               "restrictions", "spent", "uncertain")})

    def revoke(self, *, uncertain: bool = False) -> None:
        with locked("revoke") as tx:
            if tx is None:
                return  # The independent emergency denial is durable.
            tx.state.update(revoked=True, pending=None)
            if uncertain:
                close_scopes(tx.state)
            tx.save()

    def restrict(self, milestone: str, choice: str, denied: tuple[str, ...] = ()) -> None:
        """Trusted intake binds the delegation and stable scope. Resume only calls check."""
        with locked("read" if choice == "standing" else "restrict") as tx:
            self._restrict(tx, milestone, choice, denied)

    @staticmethod
    def _restrict(tx, milestone, choice, denied, *, selected=None):
        """Publish while the caller still holds the lock used to check the decision."""
        scope(milestone)
        require(type(denied) is tuple)
        row = dict(choice=choice, denied=list(denied))
        marker(row)
        state = tx.state
        old = state["restrictions"].get(milestone)
        if selected is not None:
            # Persist exclusions even for actions absent from today's grant.
            # An ordinary amendment must never opt this milestone into them.
            require(old is None and choice in ("standing", "declined")
                    and selected and selected <= ACTIONS.keys() - set(denied))
            row["denied"] = sorted(ACTIONS.keys() - selected)
        if choice == "standing":
            require(old is None and not state["opt_out"] and not state["revoked"] and not state.get("uncertain"))
            require(time.time() < tx.proof()["expires"])
        elif choice == "declined":
            if old:
                require(old["choice"] not in CLOSED)
                row["denied"] = sorted(set(denied).union(old["denied"]))
            elif state.get("uncertain"):
                # A partial decline would implicitly open the other actions
                # on a scope whose first restrictive marker may be missing.
                row = dict(choice="local-only", denied=[])
        elif choice == "never":
            state["opt_out"] = True
        elif old and old["choice"] in CLOSED:
            require(choice == old["choice"] or choice == "local-only")
        state["restrictions"][milestone] = row
        state["pending"] = None
        tx.save()

    def check(self, *, repo: Path, client: str, milestone: str, action: str) -> dict:
        """Return private terms for comparison only. The caller must recheck at each effect."""
        with locked() as tx:
            return tx.eligible(repo, client, milestone, action)[0]

    def observe_entry(self, request: bytes, *, session: bytes) -> dict:
        """Corroborate the open turn before work. A completed observation cannot backfill entry."""
        with locked() as tx:
            value = decode(request)
            require(value["action"] == "capture" and value["inputs"] == {})
            _, fingerprint = action_context(tx, value, session, entering=True)
            entries = tx.state.setdefault("entries", [])
            require(fingerprint not in entries)
            entries.append(fingerprint)
            tx.save()
            return dict(action="capture", decision="observed")

    def dispatch(self, request: bytes, *, session: bytes, expected=None, response=None) -> dict:
        """Only a trusted parent may submit a currently bound private request."""
        with locked() as tx:
            value = decode(request)
            action = value["action"]
            require(action in ("review", "commit") and expected in (None, action))
            terms, _ = action_context(tx, value, session)
            if action == "review":
                require(type(response) is io.BytesIO and not response.closed
                        and not response.tell() and not response.getvalue())
                return dispatch_review(tx, value, terms, session, response)
            require(response is None)
            return dispatch_commit(tx, value, terms, session)


class CaptureIssue(Exception):
    """A non-editable preview. Only fixed labels may cross the CLI boundary."""

    def __init__(self, status, action="inspect-client"):
        self.result = dict(status=status, next=action, proposal=None)


def client_settings(path, client, provider, *, toml=False):
    """Read one protected client input. Invalid syntax is distinct from a disabled provider."""
    with reader(path) as stream:
        info = os.fstat(stream.fileno())
        require(info.st_nlink == 1 and not info.st_mode & 0o7111)
        raw = stream.read(LIMIT + 1)
    try:
        require(len(raw) <= LIMIT)
        if toml:
            settings = tomllib.loads(raw.decode("utf-8"))
        else:
            settings = decode(raw, exact=False)
            canonical(settings)  # Also reject non-finite numbers and unpaired surrogates.
    except (ValueError, RecursionError):
        raise CaptureIssue("unsupported") from None
    if any(event in settings for event in EVENTS):
        raise CaptureIssue("unsupported")  # Bare event maps are not settings objects.
    if client == "codex":
        features = settings.get("features", {})
        require(type(features) is dict and all(features.get(k, True) is True for k in ("hooks", "codex_hooks")))
        if toml and "hooks" in settings:
            raise CaptureIssue("unsupported")
        plugins = settings.get("plugins", {})
        require(type(plugins) is dict)
        for key in provider_keys(provider, plugins):
            require(type(plugins[key]) is dict and plugins[key].get("enabled") is True)
    else:
        plugins = settings.get("enabledPlugins", {})
        require(type(plugins) is dict and all(plugins[key] is True for key in provider_keys(provider, plugins)))
        require(settings.get("disableAllHooks", False) is False and settings.get("allowManagedHooksOnly", False) is False)
    return info, raw, settings


def provider_keys(provider, plugins):
    current = provider + "@dvt"
    legacy = "dvt-" + ("milestone" if provider == "dvtm" else "phase") + "@dvt"
    return {current} if current in plugins else {legacy}.intersection(plugins)


def capture_inventory(host, request, *, at_use=False):
    path = host.state / (f"capture-{digest(canonical(request))}.json" if at_use else "capture-inventory.json")
    if not exists(path):
        raise CaptureIssue("incomplete")
    view = decode(read(path, private=True))
    if view.keys() != {"version", "request", "complete", "quiescent", "sources", "controllers", "unrelated"}:
        raise CaptureIssue("incomplete")
    version(view)
    if (view["request"] != request or view["complete"] is not True or view["quiescent"] is not True
            or type(view["sources"]) is not dict
            or view["sources"].keys() != {"project", "user", "managed", "plugin", "parent", "other"}):
        raise CaptureIssue("incomplete")
    seen = set()
    for paths in view["sources"].values():
        for value in items(paths, empty=True):
            source = path_value(value)
            require(source not in seen)
            separate(source, host.private)
            seen.add(source)
    require(len(seen) <= 128)
    for fingerprint in items(view["unrelated"], empty=True):
        hex_id(fingerprint)
    for controller in items(view["controllers"], empty=True):
        fields(controller, "kind client authorized id")
        text(controller["id"])
        if (controller["kind"] != "stream" or controller["client"] != request["client"]
                or controller["authorized"] is not True):
            raise CaptureIssue("unknown")
    return view


def project_sources(host, terms, repo):
    """Require positive coverage of every registered inheritor, even outside the invoking tree."""
    if terms["client"] == "claude":
        roots = {repo}
        relative = (".claude/settings.json", ".claude/settings.local.json")
    else:
        trees = tree_map(terms["worktrees"])
        roots = {host.common.parent, *trees}
        admins = {Path(tree["admin"]["path"]) for tree in trees.values()} - {host.common}
        registry = host.common / "worktrees"
        registered = set()
        if exists(registry):
            directory(registry)
            for entry in registry.iterdir():
                if entry not in admins:
                    raise CaptureIssue("incomplete")
                registered.add(entry)
        if registered != admins or roots != host.projects:
            raise CaptureIssue("incomplete")
        relative = (".codex/hooks.json",)
    paths = {root / name for root in roots for name in relative}
    for path in paths:
        require(path.resolve() == path)
    return roots, {path for path in paths if exists(path)}


# Match at the cursor so an operator, expansion or unmatched quote cannot be
# skipped. Adjacent literal parts include the apostrophe spelling from shlex.join.
LITERAL_PART = re.compile(r"""[ \t]+|'[^']*'|"[^"\\$`!]*"|[A-Za-z0-9_@%+=:,./\x80-\U0010ffff-]+""")


def literal_command(command):
    """Read literal POSIX words only. No escape processing or shell evaluation."""
    if not command.replace("\t", " ").isprintable():
        raise CaptureIssue("unknown")
    argv, word = [], []
    pos = 0
    while pos < len(command):
        match = LITERAL_PART.match(command, pos)
        if not match:
            raise CaptureIssue("unknown")
        part = match.group()
        pos = match.end()
        if part[0] in " \t":
            if word:
                argv.append("".join(word))
                word = []
        else:
            word.append(part[1:-1] if part[0] in "'\"" else part)
    if word:
        argv.append("".join(word))
    if not argv or not argv[0]:
        raise CaptureIssue("unknown")
    return argv


def capture_command(argv):
    try:
        python, *args = argv
        flagged = tuple(args[:len(FLAGS)]) == FLAGS
        if flagged:
            args = args[len(FLAGS):]
        script, verb, harness, client, journal_flag, journal, trace_flag, trace = args
        require((verb, harness, journal_flag, trace_flag) == ("hook", "--harness", "--journal", "--trace-root"))
        require(client in ("codex", "claude") and path_value(script).name == "usage_capture.py")
        return path_value(python), Path(script), client, path_value(journal), path_value(trace), flagged
    except ValueError:
        raise CaptureIssue("unknown") from None


def check_unrelated(group):
    """An owner fingerprint covers the whole group, including every command."""
    matcher = group.get("matcher", "")
    if group.keys() - {"hooks", "matcher"} or type(matcher) is not str or not matcher.isprintable():
        raise CaptureIssue("unsupported")
    for handler in group["hooks"]:
        timeout = handler.get("timeout", 1)
        if (handler.keys() - {"type", "command", "timeout"}
                or type(timeout) is not int or not 0 < timeout <= MAX_INT):
            raise CaptureIssue("unsupported")
        argv = literal_command(handler["command"])
        # Even quoted arguments can be input to a second shell. Discard
        # remaining quote boundaries for detection only, never for execution.
        literal = " ".join(argv).casefold().replace("'", "").replace('"', "")
        if ("usage_capture" in literal or re.search(r"[$`\\]|[<>]\(", literal)
                or all(token in literal for token in ("hook", "--harness", "--journal"))):
            raise CaptureIssue("unknown")
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.+-]*", argv[0]):
            try:
                path_value(argv[0])
            except ValueError:
                raise CaptureIssue("unknown") from None


def capture_handlers(settings, routing, unrelated, companion):
    """Recognize exact managed groups, independently inspected groups and native producers."""
    hooks = settings.get("hooks", {})
    if type(hooks) is not dict:
        raise CaptureIssue("unsupported")
    for event, groups in hooks.items():
        if type(groups) is not list:
            raise CaptureIssue("unsupported")
        for group in groups:
            if event in routing and canonical(group) == canonical(routing[event]):
                # A checkout can copy the command. Check the actual companion too.
                path, expected = companion
                require(digest(read(path)) == expected)
                continue
            if (type(group) is not dict or type(group.get("hooks")) is not list or not group["hooks"]
                    or any(type(h) is not dict or h.get("type") != "command" or type(h.get("command")) is not str
                           for h in group["hooks"])):
                raise CaptureIssue("unsupported")
            if digest(canonical(group)) in unrelated:
                check_unrelated(group)
                continue
            if (event not in EVENTS or group.keys() != {"hooks"} or len(group["hooks"]) != 1
                    or group["hooks"][0].keys() != {"type", "command"}):
                raise CaptureIssue("unsupported")
            handler = group["hooks"][0]
            yield event, handler, capture_command(literal_command(handler["command"]))


def capture_pair(found, controllers):
    if len(controllers) > 1 or (controllers and found) or len({event for event, *_ in found}) != len(found):
        raise CaptureIssue("duplicate", "choose-one-producer")
    if controllers:
        raise CaptureIssue("controller", "verify-controller")
    if not found:
        raise CaptureIssue("missing")
    if len(found) != 2:
        raise CaptureIssue("incomplete-pair")
    (event, source, first, args), (other_event, other, second, other_args) = found
    if source != other or args != other_args:
        raise CaptureIssue("mixed-pair")
    return source, {event: first, other_event: second}, args


def file_identity(path, info):
    return dict(path=str(path), device=info.st_dev, inode=info.st_ino)


def inspect_sources(host, router, client, projects, view):
    if set(map(Path, view["sources"]["project"])) != projects:
        raise CaptureIssue("incomplete")
    hooks = router["routing_hooks"]()
    payload = host.pins["installation"]["payload"]
    companion = payload["skills/workflow-routing/scripts/prompt.py"]
    routing = {hooks["EVENT"]: hooks["group"](client), hooks["GUARD"]: hooks["group"](client, companion),
               **hooks["observer_groups"](client, companion)}
    sources, loaded, found = {}, {}, []
    identities = set()
    main = host.common.parent / ".codex/hooks.json"
    local = Path(view["request"]["repo"]) / ".codex/hooks.json"
    for origin, paths in view["sources"].items():
        # Inspect main first, independently of the owner's inventory order.
        for value in sorted(paths, key=lambda value: value != str(main)):
            path = Path(value)
            if origin != "project":
                separate(path, host.projects)
            if not exists(path):
                raise CaptureIssue("incomplete")
            info, raw, settings = client_settings(path, client, host.pins["provider"])
            key = info.st_dev, info.st_ino
            require(key not in identities)
            identities.add(key)
            sources[value] = dict(file_identity(path, info), sha256=digest(raw))
            # Bind every inventoried preimage. A sibling's local handlers can
            # conflict only when main supplies a producer that it inherits.
            if (client == "codex" and origin == "project" and path not in (main, local)
                    and main not in loaded):
                continue
            managed = {}
            script = None
            if path in projects and path == path.parents[1] / hooks["DESTINATIONS"][client]:
                managed = routing
                require(info.st_uid == os.getuid())
                script = (path.parents[1] / hooks["COMPANION"], companion)
            for event, handler, args in capture_handlers(settings, managed, view["unrelated"], script):
                loaded[path] = (info, raw, settings)
                found.append((event, path, handler, args))
    source, handlers, args = capture_pair(found, view["controllers"])
    info, raw, settings = loaded[source]
    return sources, source, info, raw, settings, handlers, args


def capture_binding(host, terms, args):
    python, script, client, journal, traces, _flagged = args
    payload = host.pins["installation"]["payload"]
    require({CAPTURE, "skills/coders/scripts/usage_accounting.py"} <= payload.keys())
    # The running, independently authenticated isolated Python supplies the version
    # check. Never launch an executable merely because it was found in settings.
    matches = [row for row in terms["actions"]["capture"]
               if row["source"]["kind"] == "native" and row["source"]["executable"]["path"] == str(python)
               and row["data"]["private_paths"] == [str(journal), str(traces)]
               and row["data"]["read"] == ["usage"] and not row["data"]["send"]]
    if (len(matches) != 1 or python != Path(sys.executable).resolve(strict=True) or client != terms["client"]
            or not journal.is_file() or not traces.is_dir()):
        raise CaptureIssue("changed", "review-scope")
    try:
        directory(journal.parent, private=True)
    except ValueError:
        raise CaptureIssue("journal-directory-not-private", "review-journal-permissions") from None
    separate(journal, (traces,))
    return matches[0]


def replacement_command(host, terms, args):
    capture_binding(host, terms, args)
    python, script, client, journal, traces, _flagged = args
    current = host.plugin / CAPTURE
    if script == current:
        raise CaptureIssue("current", "verify-client-trust")
    if (host.previous is None or script != host.previous / CAPTURE or host.previous.resolve() != host.previous
            or exists(host.previous)):
        raise CaptureIssue("changed", "review-scope")
    return shlex.join([str(python), *FLAGS, str(current), "hook", "--harness", client,
                       "--journal", str(journal), "--trace-root", str(traces)])


def replace_commands(raw, settings, handlers, command):
    """Patch just the two string tokens, preserving even unrelated numeric spellings and escapes."""
    strings = iter(re.finditer(rb'"(?:[^"\\]|\\.)*"', raw))
    spans = []

    def visit(value):
        if isinstance(value, dict):
            for key, child in value.items():
                next(strings)  # key, in the insertion order retained by the JSON decoder
                if key == "command" and any(value is handler for handler in handlers):
                    token = next(strings)
                    require(json.loads(token.group()) == child)
                    spans.append(token.span())
                    value[key] = command
                else:
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
        elif isinstance(value, str):
            next(strings)

    visit(settings)
    require(len(spans) == 2 and next(strings, None) is None)
    for start, end in reversed(spans):
        raw = raw[:start] + canonical(command) + raw[end:]
    require(canonical(decode(raw, exact=False)) == canonical(settings))
    return raw


def capture_plan(tx, request, issued):
    """Derive the complete private proposal and proposed file from live inputs only."""
    fields(request, "repo client milestone")
    repo, client = path_value(request["repo"]), request["client"]
    host = tx.host
    terms, router, denied = tx.eligible(repo, client, request["milestone"], "capture", repairing=True)
    view = capture_inventory(host, request)
    roots, projects = project_sources(host, terms, repo)
    sources, source, info, raw, settings, handlers, args = inspect_sources(host, router, client, projects, view)
    local = repo / (".codex/hooks.json" if client == "codex" else ".claude/settings.local.json")
    inherited = client == "codex" and source == host.common.parent / ".codex/hooks.json"
    if not inherited and source != local:
        raise CaptureIssue("foreign")
    require(info.st_uid == os.getuid())
    affected = []
    for root in sorted(roots if inherited else {repo}):
        status = directory(root)
        require(status.st_uid == os.getuid())
        affected.append(file_identity(root, status))
    new = replacement_command(host, terms, args)
    require(tx.signed["installation_sha256"] == host.moved_binding()["installation_sha256"])
    if inherited and host.common.parent not in tree_map(terms["worktrees"]):
        raise CaptureIssue("incomplete")
    number(issued, 1)
    expires = min(issued + 300, terms["expires"])
    require(issued <= time.time() < expires)
    plan = dict(version=1, request=request, inventory=view, sources=sources,
                reason="installation-moved", trust="reload-and-review", stale_path=str(args[1]),
                source=file_identity(source, info), old={event: h["command"] for event, h in handlers.items()},
                new=dict.fromkeys(EVENTS, new), affected=affected, host_sha256=digest(canonical(host.pins)),
                ledger_sha256=tx.prior["sha256"], denied=sorted(denied), issued_at=issued, expires=expires)
    require(len(canonical(plan)) <= LIMIT)
    return plan, replace_commands(raw, settings, handlers.values(), new)


def capture_preview(request: dict) -> dict:
    """Private owner output. No grant update, challenge or project write."""
    with locked() as tx:
        try:
            plan, _ = capture_plan(tx, request, int(time.time()))
        except CaptureIssue as issue:
            return issue.result
        return dict(status="stale", next="review-exact-edit", proposal=plan)


def refresh_capture(tx, *, published=False):
    """Reopen the complete authenticated state without dropping or recursively taking its lock."""
    host = tx.host
    require(os.path.samestat(tx.lock_info, directory(host.state, private=True)))
    directory(host.witness, private=True)
    outside_git(host.state)
    outside_git(host.witness)
    fresh = Host(host.state, host.witness)
    require(fresh.pins == host.pins and not exists(fresh.hold))
    current = Transaction(fresh, False, None, read(fresh.ready, private=True))
    expected = head(canonical(tx.state), tx.state["revision"]) if published else tx.prior
    require(current.prior == expected)
    current.lock_info = tx.lock_info
    return current


def publish_capture(tx, plan, data):
    """Serialize cooperating writers. The owner must also exclude clients and other writers."""
    path = Path(plan["source"]["path"])
    parent = directory(path.parent)
    require(parent.st_uid == os.getuid())
    fd = os.open(path.parent, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        require(os.path.samestat(parent, os.fstat(fd)))
        with temporary(path.parent, data) as pending:
            current = refresh_capture(tx)
            live, expected = capture_plan(current, plan["request"], plan["issued_at"])
            require(canonical(live) == canonical(plan) and expected == data)
            require(read(pending, private=True) == data and os.path.samestat(parent, directory(path.parent)))
            with reader(path) as stream:
                info = os.fstat(stream.fileno())
                require(file_identity(path, info) == plan["source"] and info.st_uid == os.getuid()
                        and info.st_nlink == 1 and digest(stream.read(LIMIT + 1)) == plan["sources"][str(path)]["sha256"])
            require(plan["issued_at"] <= time.time() < plan["expires"])
            os.replace(pending.name, path.name, src_dir_fd=fd, dst_dir_fd=fd)
            os.fsync(fd)
        require(read(path, private=True) == data and path.lstat().st_ino != info.st_ino)
    finally:
        os.close(fd)


def capture_apply(request: dict, approval: dict) -> dict:
    """Consume a signed preimage by replacing its inode. Never update or extend a grant."""
    with locked() as tx:
        fields(approval, "document signature")
        document = approval["document"].encode()
        signed = decode(document)
        number(signed["issued_at"], 1)
        require(signed["issued_at"] <= time.time() < signed["issued_at"] + 300)
        tx.host.verify_signature(document, approval["signature"], REPAIR_NAMESPACE)
        plan, data = capture_plan(tx, request, signed["issued_at"])
        require(canonical(plan) == document)
        publish_capture(tx, plan, data)
        try:
            capture_plan(refresh_capture(tx), request, plan["issued_at"])
        except CaptureIssue as issue:
            require(issue.result["status"] == "current")
        else:
            raise ValueError(REFUSAL)
        return dict(status="repaired", next="reload-and-review")


# This is an in-process interface for the trusted launcher, never a grant CLI
# accepting a proof, account path, executable or pending command from a project.
def invocation(tx, request, session):
    fields(request, "version action repo client milestone id authority approved inputs driver")
    proof = _active_invocation(tx, request, session)
    require(not tx.state["uncertain"] and tx.state["pending"] is None)
    return proof


def _active_invocation(tx, request, session):
    """Authenticate the exact private envelope after its caller checks the schema."""
    outside_git(Path.cwd())
    version(request)
    hex_id(request["id"])
    require(type(session) is bytes and len(session) == 32 and request["authority"] == digest(session))
    proof = decode(read(tx.host.state / "active-actions.json", private=True))
    fields(proof, "version uid parent session_sha256 client milestone generation lineage issued_at expires requests")
    version(proof)
    for key in ("uid", "parent", "generation", "issued_at", "expires"):
        number(proof[key])
    require(proof["uid"] == os.getuid() and proof["parent"] == os.getppid() and proof["parent"] > 1
            and proof["session_sha256"] == request["authority"]
            and all(proof[k] == request[k] for k in ("client", "milestone"))
            and all(proof[k] == tx.state[k] for k in ("generation", "lineage"))
            and proof["issued_at"] <= time.time() < proof["expires"] <= proof["issued_at"] + 300)
    for fingerprint in items(proof["requests"]):
        hex_id(fingerprint)
    require(digest(canonical(request)) in proof["requests"])
    return proof


ENTRY_CHECK = """
import json, runpy, sys
from pathlib import Path
script = Path(sys.argv[1])
sys.path.insert(0, str(script.parent))
check = runpy.run_path(str(script))["check_phase"]
private = json.load(sys.stdin)
if check(Path(private["journal"]), Path.cwd(), *sys.argv[2:], private["session"], None, False, current_turn=private["turn"]) != private["completed"]:
    raise ValueError("wrong driver entry")
"""


def driver_observation(tx, request, terms, router, entering):
    """Inspect the single producer and use the installed live journal checks, never a receipt alone."""
    host = tx.host
    repo = path_value(request["repo"])
    context = {key: request[key] for key in ("client", "repo", "milestone")}
    driver = request["driver"]
    fields(driver, "phase session entry")
    require(re.fullmatch(r"phase-[0-9]+[a-z]?", driver["phase"]))
    text(driver["session"])
    hex_id(driver["entry"])
    view = capture_inventory(host, context, at_use=True)
    _, projects = project_sources(host, terms, repo)
    sources, *_, args = inspect_sources(host, router, request["client"], projects, view)
    binding = capture_binding(host, terms, args)
    python, script, client, journal, traces, flagged = args
    require(script == host.plugin / CAPTURE and flagged)
    fingerprint = digest(canonical(dict(scope=context, driver=driver, source=binding, sources=sources,
                                        inventory=view, lineage=tx.state["lineage"])))
    if entering:
        require(canonical(binding) == canonical(request["approved"]))
        check = ENTRY_CHECK
    else:
        require(fingerprint in tx.state.get("entries", []))
        verification = host.plugin / "skills/process-phase/scripts/phase_verification.py"
        check = runpy.run_path(str(verification))["PRIVATE_CHECK"]
    private = dict(journal=str(journal), session=driver["session"], completed=driver["entry"])
    if entering:
        private["turn"] = os.environ.get("DVT_CURRENT_TURN", "")
    data = canonical(private)
    run([str(python), "-I", "-S", "-B", "-c", check, str(script), request["milestone"], driver["phase"],
         client, *([] if entering else ["legacy"])], data, cwd=repo, git=host.pins["git"]["path"])
    return fingerprint


def action_context(tx, request, session, *, entering=False, reserved=False):
    """Require one exact alternative and a current, independent delegation and driver."""
    invocation(tx, request, session)
    repo = path_value(request["repo"])
    client, milestone, action = (request[key] for key in ("client", "milestone", "action"))
    terms, router, denied = tx.eligible(repo, client, milestone, action, dispatch=True)
    require("capture" not in denied and "capture" in terms["actions"])
    require(any(canonical(request["approved"]) == canonical(row) for row in terms["actions"][action]))
    receipts = tx.state.get("reservations", {})
    if reserved:
        require(receipts[request["id"]]["request_sha256"] == digest(canonical(request)))
    else:
        require(request["id"] not in receipts)
    fingerprint = driver_observation(tx, request, terms, router, entering)
    require(time.time() < terms["expires"])
    invocation(tx, request, session)
    return terms, fingerprint


def verified_action(tx, request, session):
    fresh = refresh_capture(tx, published=True)
    action_context(fresh, request, session, reserved=True)
    return fresh


def local_adapter():
    """Load the offline adapter only after verifying the installation and current grant."""
    checks = SimpleNamespace(directory=directory, fields=fields, path_value=path_value, require=require,
                             canonical=canonical, digest=digest, version=version, decode=decode, read=read,
                             exists=exists, items=items, number=number, executable=executable, reader=reader,
                             safe_mode=safe_mode, pinned_binary=pinned_binary, separate=separate, outside_git=outside_git)
    return runpy.run_path(str(Path(__file__).with_name("local_review.py"))), checks


def dispatch_review(tx, request, terms, session, response):
    adapter, checks = local_adapter()
    tool = runpy.run_path(str(Path(__file__).with_name("review_tool.py")))
    packet = tool["local_packet"](tx.host, request, checks)
    require(len(packet) <= adapter["INPUT_LIMIT"])
    adapter["verify_runtime"](tx.host, request["approved"], checks)
    tx.reserve(request, terms, 0)

    def recheck():
        fresh = verified_action(tx, request, session)
        require(tool["local_packet"](fresh.host, request, checks) == packet)
        invocation(fresh, request, session)
        require(time.time() < terms["expires"])

    answer = tool["dispatch_local"](adapter, tx.host, request, checks, packet, recheck)
    require(tool["local_packet"](tx.host, request, checks) == packet)
    response.write(answer)
    return dict(action="review", decision="completed")


def commit_hooks(host, repo, git, inputs):
    """The private request pins the effective hooks and local Git configuration, never a bypass."""
    raw = read(host.common / "config")
    require(digest(raw) == inputs["config_sha256"])
    config = run([git, "config", "--no-includes", "--null", "--file", "-", "--list"], raw)
    # The action supports ordinary files repositories. Do not execute checkout
    # filters, fsmonitors, credential helpers or other configured commands.
    supported = {b"core.repositoryformatversion", b"core.filemode", b"core.bare", b"core.logallrefupdates",
                 b"core.ignorecase", b"core.precomposeunicode", b"core.hookspath", b"user.name", b"user.email"}
    seen = set()
    for field in config.removesuffix(b"\0").split(b"\0"):
        key = field.partition(b"\n")[0].lower()
        require(key in supported or re.fullmatch(rb"(?:remote\.[^.]+\.(?:url|fetch)|branch\..+\.(?:remote|merge))", key))
        require(key not in seen)
        seen.add(key)
    hooks = path_value(run([git, "-C", str(repo), "rev-parse", "--path-format=absolute", "--git-path",
                            "hooks"]).decode().removesuffix("\n"))
    directory(hooks)
    require(hooks == host.common / "hooks" or hooks.is_relative_to(repo))
    approved = inputs["hooks"]
    require(type(approved) is dict and "pre-commit" in approved
            and approved.keys() <= {"pre-commit", "prepare-commit-msg", "commit-msg", "dvt-python"})
    active = {}
    for path in hooks.iterdir():
        require(not path.is_symlink())
        if path.is_file() and os.access(path, os.X_OK) and not path.name.endswith(".sample"):
            require(path.name in approved and path == executable(approved[path.name]))
            active[path.name] = dict(path=str(path), sha256=digest(read(path)))
    require(active == approved)


def commit_scope(host, request, *, after=False):
    repo, inputs, row = path_value(request["repo"]), request["inputs"], request["approved"]
    fields(inputs, "parent tree message hooks config_sha256")
    git = pinned_binary(host.pins["git"], host.forbidden)
    admin = membership(host.trees[repo], live_identity(host.pins["clone"]))
    attached(git, host.common, admin, [row["branch"]])
    safe_mode((admin / "index").lstat())
    for name in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-apply", "rebase-merge",
                 "sequencer", "index.lock", "HEAD.lock"):
        require(not exists(admin / name))
    for key in ("parent", "tree"):
        require(re.fullmatch("[a-f0-9]{40}", inputs[key]))
    message = inputs["message"].encode()
    require(0 < len(message) <= 65536 and b"\0" not in message and message.endswith(b"\n"))
    commit_hooks(host, repo, git, inputs)
    command = [git, "--no-replace-objects", "-C", str(repo)]
    require(run([*command, "symbolic-ref", "HEAD"]) == row["branch"].encode() + b"\n")
    parent = inputs["parent"]
    if after:
        commit = run([*command, "cat-file", "commit", "HEAD"])
        headers, _, body = commit.partition(b"\n\n")
        require(headers.splitlines()[:2] == [b"tree " + inputs["tree"].encode(), b"parent " + parent.encode()]
                and headers.count(b"\nparent ") == 1 and body == message)
    else:
        require(run([*command, "rev-parse", "--verify", "HEAD^{commit}"]) == parent.encode() + b"\n")
    require(run([*command, "write-tree"]) == inputs["tree"].encode() + b"\n")
    paths = run([*command, "diff-tree", "--no-commit-id", "--no-renames", "-r", "--name-only", "-z",
                 parent, inputs["tree"], "--"])
    require(paths and paths.endswith(b"\0") and
            sorted(paths[:-1].split(b"\0")) == sorted(p.encode() for p in row["commit_scope"]["paths"]))
    return command, message


def dispatch_commit(tx, request, terms, session):
    """Use ordinary Git commit, including the configured checks. Never try to roll back a moved ref."""
    repo, inputs = path_value(request["repo"]), request["inputs"]
    command, message = commit_scope(tx.host, request)
    coder = tx.host.plugin / "skills/coders/scripts/coders_tool.py"
    check = [str(Path(sys.executable).resolve()), "-I", "-S", "-B", str(coder), "check", "--base", inputs["parent"]]
    with temporary(tx.host.state, message) as file:
        run([*check, "--pending", str(file)], cwd=repo, git=command[0])
    tx.reserve(request, terms, 0)
    fresh = verified_action(tx, request, session)
    require(commit_scope(fresh.host, request) == (command, message))
    invocation(fresh, request, session)
    require(time.time() < terms["expires"])
    try:
        run([*command, "commit", "--cleanup=verbatim", "--file=-"], message, git=command[0])
    except (OSError, ValueError, subprocess.SubprocessError):
        # A hook refusal with the original tip and index is distinct from an
        # ambiguous publication. Even a clean refusal consumes this request.
        try:
            commit_scope(fresh.host, request)
        except Exception:
            return dict(action="commit", decision="uncertain")
        raise
    try:
        commit_scope(fresh.host, request, after=True)
        run(check, cwd=repo, git=command[0])
    except Exception:
        return dict(action="commit", decision="uncertain")
    return dict(action="commit", decision="completed")


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        store = GrantStore()
        if args == ["--help"]:
            print("usage: milestone_grants.py prepare [--recovery] [--restore SCOPE] | apply | inspect | revoke [--uncertain]")
            print("       milestone_grants.py capture-preview | capture-apply")
            print("Private owner commands. Read canonical terms or a document/signature object on stdin.")
        elif args == ["capture-preview"]:
            sys.stdout.buffer.write(canonical(capture_preview(decode(sys.stdin.buffer.read(LIMIT + 1)))))
        elif args == ["capture-apply"]:
            proof = decode(sys.stdin.buffer.read(STATE_LIMIT + 1), STATE_LIMIT)
            fields(proof, "request document signature")
            request = proof.pop("request")
            sys.stdout.buffer.write(canonical(capture_apply(request, proof)))
        elif args == ["inspect"]:
            sys.stdout.buffer.write(canonical(store.inspect()))
        elif args in (["revoke"], ["revoke", "--uncertain"]):
            store.revoke(uncertain=len(args) == 2)
        elif args == ["apply"]:
            request = decode(sys.stdin.buffer.read(STATE_LIMIT + 1), STATE_LIMIT)
            fields(request, "document signature")
            require(request["document"] and request["signature"])
            store.apply(request["document"].encode(), request["signature"].encode())
        elif args[:1] == ["prepare"]:
            recovery = args[1:2] == ["--recovery"]
            extra = args[2 if recovery else 1:]
            require(not extra or (len(extra) == 2 and extra[0] == "--restore"))
            terms = decode(sys.stdin.buffer.read(LIMIT + 1))
            sys.stdout.buffer.write(store.prepare(terms, recovery=recovery, restore=extra[1] if extra else None))
        else:
            raise ValueError(REFUSAL)
        return 0
    except Exception:
        print(REFUSAL, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
