"""Acceptance evidence for native milestones and roadmap prototypes.

Only --run-pytest executes project tests. Build each run from raw Git objects.
Ordinary verification checks the recorded observations without executing them.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import site
import stat
import subprocess
import sys
import sysconfig
import tempfile
import tomllib
from typing import TYPE_CHECKING
import unittest

if TYPE_CHECKING:  # The installed sibling supplies these via run_path, without a sys.path search.
    from milestone_state import decision_note, digest, document, encode, git, require, safe


class Outcomes:
    """Collect call exceptions after pytest's unittest adapter and the final reports for all stages."""

    def __init__(self, roadmap=None):
        self.roadmap = roadmap
        self.selected = []
        self.calls = {}
        self.reports = {}
        self.errors = []
        self.exceptions = {}

    def pytest_configure(self, config):
        """Do not let project addopts expand the authorized node before collection."""
        if self.roadmap:
            phase, node = self.roadmap
            if config.getoption("--phase") != phase or config.args != [node]:
                raise ValueError("expected only the authorized roadmap prototype case")

    def pytest_load_initial_conftests(self, early_config):
        root = Path.cwd()
        if (early_config.inipath and root not in early_config.inipath.parents
                or any(not Path(p).resolve().is_relative_to(root) for p in early_config.getini("pythonpath"))):
            raise ValueError("keep pytest configuration and pythonpath inside the project")

    def pytest_collection_finish(self, session):
        self.selected = [item.nodeid for item in session.items]
        if self.roadmap and self.selected and self.selected != [self.roadmap[1].removeprefix("./")]:
            raise ValueError("select one exact roadmap prototype node, including its parameter")
        self.roots = [str(session.config.rootpath)]
        for key, default in (("phase_planning_dir", ".planning"), ("phase_acceptance_dir", "tests/acceptance")):
            try:
                value = session.config.getini(key)
            except ValueError:
                # Project-owned --phase selectors may not register the plugin's ini keys.
                if not self.roadmap or key in session.config.inicfg:
                    raise
                value = default
            self.roots.append(value)

    def pytest_deselected(self, items):
        if items:
            self.errors.append("deselection")

    def pytest_collectreport(self, report):
        if not report.passed:
            self.errors.append("collection")

    def pytest_runtest_makereport(self, item, call):
        yield
        if call.when != "call":
            return
        message = kind = None
        if call.excinfo:
            error = call.excinfo.value
            # unittest also reports setUp/tearDown exceptions during pytest's call.
            if isinstance(getattr(item, "instance", None), unittest.TestCase):
                method = getattr(item.obj, "__code__", None)
                if not any(entry.frame.code.raw is method for entry in call.excinfo.traceback):
                    self.errors.append("failure outside test method")
            if isinstance(error, AssertionError):
                kind = "AssertionError"
            elif isinstance(error, ImportError):
                kind = "ModuleNotFoundError" if isinstance(error, ModuleNotFoundError) else "ImportError"
            elif isinstance(error, SystemExit) and error.code == 2:
                kind = "SystemExit"
            elif isinstance(error, subprocess.CalledProcessError) and error.returncode == 2:
                kind = "CalledProcessError"
            else:
                self.errors.append("unexpected exception")
            message = str(error).partition("\n")[0]
        self.calls[item.nodeid] = message
        self.exceptions[item.nodeid] = kind

    def pytest_runtest_logreport(self, report):
        if hasattr(report, "wasxfail"):
            self.errors.append("xfail")
        row = dict(when=report.when, outcome=report.outcome, duration_ns=round(report.duration * 1e9))
        if report.when == "call":
            row["exception"] = self.exceptions.get(report.nodeid)
        self.reports.setdefault(report.nodeid, []).append(row)


# No inherited PYTHONPATH, editable-install .pth hooks, user site, pytest options
# or plugin autoload. Only the trusted interpreter's libraries and this tree.
RUNNER = """
import json, runpy, sys
from pathlib import Path
sys.path.extend(json.loads(sys.argv[1]))
import pytest
roadmap = sys.argv[-2:] if sys.argv[-3] == "--phase" else None
observer = runpy.run_path(sys.argv[2])["Outcomes"](roadmap)
pytest.hookimpl(hookwrapper=True)(type(observer).pytest_runtest_makereport)
pytest.hookimpl(tryfirst=True)(type(observer).pytest_load_initial_conftests)
root = Path.cwd()
if roadmap and (root / "src").is_dir():
    sys.path.insert(0, str(root / "src"))
sys.path.insert(0, str(root))
exit_code = pytest.main(sys.argv[3:], plugins=[observer])
sources = set()
for module in list(sys.modules.values()):
    path = getattr(module, "__file__", None)
    if isinstance(path, str) and root in Path(path).parents:
        sources.add(Path(path).relative_to(root).as_posix())
result = dict(vars(observer), imports=sorted(sources), python=sys.version.split()[0], pytest=pytest.__version__)
print("\\ndvt-outcomes " + json.dumps(result))
sys.exit(exit_code)
"""


def materialize(root, rev, target, *, prototype_base=None, protected=()):
    """Copy regular blobs only. Never invoke checkout filters, export substitutions or symlinks."""
    rows = git(root, "ls-tree", "-rz", rev).split(b"\0")
    # Only a roadmap wave with a pinned base may omit inherited links. Compare
    # complete records (mode, object id and path) before writing any files.
    inherited = set()
    if prototype_base:
        base = git(root, "ls-tree", "-rz", prototype_base).split(b"\0")
        inherited = {r for r in base if r.startswith(b"120000 ")}
        require(inherited == {r for r in rows if r.startswith(b"120000 ")},
                "UNSAFE_PATH", "prototype changed tracked links")
    pending = []
    for row in filter(None, rows):
        meta, name = row.split(b"\t", 1)
        mode, kind, oid = meta.split()
        path = safe(target, os.fsdecode(name))
        if row in inherited:
            rel = path.relative_to(target)
            require(rel.suffix.lower() not in {".py", ".pyc", ".pyd", ".so"}
                    and rel.name not in {"pytest.ini", ".pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg"}
                    and not any(rel.is_relative_to(p) or Path(p).is_relative_to(rel) for p in protected),
                    "UNSAFE_PATH", f"linked prototype input: {rel}")
            continue
        require(kind == b"blob" and mode in (b"100644", b"100755"),
                "UNSAFE_PATH", "pytest snapshot requires regular tracked files")
        pending.append((path, mode, oid))
    for start in range(0, len(pending), 128):
        batch = pending[start:start + 128]
        data = git(root, "cat-file", "--batch", data=b"".join(oid + b"\n" for _, _, oid in batch))
        offset = 0
        for path, mode, oid in batch:
            end = data.index(b"\n", offset)
            actual, kind, size = data[offset:end].split()
            require(actual == oid and kind == b"blob", "HISTORY", "missing snapshot blob")
            offset = end + 1
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as stream:
                stream.write(data[offset:offset + int(size)])
            path.chmod(int(mode, 8) & 0o777)
            offset += int(size) + 1


def interpreter_libraries(root):
    """Keep interpreter site directories in order without running .pth hooks in the child."""
    libraries = list(dict.fromkeys(sysconfig.get_path(key) for key in ("purelib", "platlib")))
    # uv run --with adds its package overlay after the interpreter's own site.
    start = next((i + 1 for i, path in enumerate(sys.path) if path in libraries), len(sys.path))
    # The user site can itself add more site directories via .pth files.
    user_site = os.path.abspath(site.getusersitepackages())
    stop = sys.path.index(user_site) if user_site in sys.path else None
    user = Path(user_site).resolve()
    inherited = {Path(p).resolve() for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p}
    for entry in sys.path[start:stop]:
        path = Path(entry)
        if not path.is_absolute() or path.name not in ("site-packages", "dist-packages"):
            continue
        directory = path.resolve()
        if (directory.name != path.name or directory.is_relative_to(root) or directory.is_relative_to(user)
                or directory in inherited or not directory.is_dir()):
            continue
        if str(directory) not in libraries:
            libraries.append(str(directory))
    return libraries


def execute(root, rev, unit, contract, directory):
    return observe_pytest(root, rev, unit["planning_dir"], contract["acceptance_dir"],
                          "--milestone", unit["milestone"] + "/" + unit["phase"], "./" + directory)


def observe_pytest(root, rev, planning, acceptance, *selection, check_snapshot=None,
                   prototype_base=None, protected=()):
    """Run the explicit selection in a temporary copy of the committed candidate."""
    libraries = interpreter_libraries(root)
    command = [sys.executable, "-I", "-S", "-B", "-c", RUNNER, json.dumps(libraries), __file__,
               "-p", "no:cacheprovider", "--confcutdir=.", *selection]
    with tempfile.TemporaryDirectory(prefix="dvt-pytest-") as scratch:
        project = Path(scratch).resolve() / "project"
        project.mkdir()
        if prototype_base:
            require(selection[:1] == ("--phase",), "UNSAFE_PATH", "expected a roadmap prototype")
        materialize(root, rev, project, prototype_base=prototype_base, protected=("tests", acceptance, *protected))
        if check_snapshot:
            check_snapshot(project)
        env = dict(PATH=os.defpath, HOME=scratch, TMPDIR=scratch, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        done = subprocess.run(command, cwd=project, env=env, capture_output=True)
    reason = f"pytest exited {done.returncode}. Need the exact selected calls and expected outcomes"
    output = done.stdout.rpartition(b"\ndvt-outcomes ")[2]
    require(output, "TEST_OUTCOME", reason)
    observed = document(output, "TEST_OUTCOME")
    require(not observed.get("errors")
            and observed.get("roots") == [str(project), planning, acceptance],
            "TEST_OUTCOME", reason + ". " + ", ".join(sorted(set(observed.get("errors", [])))))
    return dict(exit=done.returncode, selected=observed["selected"], calls=observed["calls"],
                execution={k: observed[k] for k in ("python", "pytest", "reports", "imports")})


def check_reports(proof, cases, color, code):
    """Check both fresh and saved observations against the exact approved calls."""
    reason = f"pytest exited {proof.get('exit')}. Need the exact selected calls and expected outcomes"
    expected = {node: case["red"] if color == "red" else None for node, case in cases.items()}
    run = proof.get("execution")
    nodes = proof.get("selected")
    require(isinstance(run, dict) and run.keys() == {"python", "pytest", "reports", "imports", "tree"}
            and all(isinstance(run[k], str) and run[k] for k in ("python", "pytest"))
            and isinstance(run["imports"], (list, dict))
            and all(node.partition("::")[0] in run["imports"] for node in cases)
            and isinstance(nodes, list) and all(isinstance(n, str) for n in nodes) and sorted(nodes) == sorted(cases)
            and type(proof.get("exit")) is int and proof["exit"] == (1 if color == "red" else 0)
            and proof.get("calls") == expected and isinstance(run["reports"], dict)
            and run["reports"].keys() == cases.keys(), code, reason)
    for node, rows in run["reports"].items():
        require(isinstance(rows, list) and len(rows) == 3, code, reason)
        for when, row in zip(("setup", "call", "teardown"), rows):
            failed = when == "call" and expected[node] is not None
            fields = {"when", "outcome", "duration_ns"}
            if when == "call":
                fields.add("exception")
            require(isinstance(row, dict) and row.keys() == fields and row["when"] == when
                    and type(row.get("duration_ns")) is int and row["duration_ns"] >= 0
                    and row.get("outcome") == ("failed" if failed else "passed"), code, reason)
            if when == "call":
                allowed = ("AssertionError", "ImportError", "ModuleNotFoundError", "SystemExit", "CalledProcessError")
                require(row["exception"] in (allowed if failed else (None,)), code, reason)


def covered(path, roots):
    return any(path == prefix or path.startswith(prefix + "/") for prefix in roots)


def snapshot(checkout, rev, roots, live):
    """Enumerate Git membership, including modes. Check the index and actual directory entries too."""
    root = checkout.root
    paths = [":(literal)" + name for name in sorted(roots)]
    rows = git(root, "ls-tree", "-r", "-z", rev, "--", *paths).split(b"\0")
    files = {}
    for row in filter(None, rows):
        meta, name = row.split(b"\t", 1)
        mode, kind, oid = meta.split()
        path = name.decode()
        require(kind == b"blob" and mode in (b"100644", b"100755") and covered(path, roots),
                "UNSAFE_PATH", f"expected a regular tracked input: {path}")
        files[path] = mode.decode() + " " + oid.decode()
        checkout.trees[rev, path] = mode, oid
    if live:
        check_live(checkout, rev, roots, files)
    return files


def check_live(checkout, rev, roots, files, omit=()):
    """Check the index and live inputs apart from exact, separately approved peer files."""
    root = checkout.root
    paths = [":(literal)" + name for name in sorted(roots)]
    paths.extend(":(exclude,literal)" + name for name in sorted(omit))
    files = {name: entry for name, entry in files.items() if name not in omit}
    stage = git(root, "ls-files", "-z", "--stage", "--", *paths)
    require(stage == b"".join(f"{files[name]} 0\t{name}\0".encode() for name in sorted(files)),
            "UNCOMMITTED", "commit or restore the selected index entries")
    seen = set()
    pending = [name for name in roots if not covered(name, roots - {name})]
    while pending:
        name = pending.pop()
        path = safe(root, name)
        if not path.exists():
            continue
        if path.is_dir():
            members = list(path.iterdir())
            require(members or path.name == "__pycache__", "UNCOMMITTED", f"empty untracked directory: {name}")
            pending.extend(name + "/" + child.name for child in members)
            continue
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                "UNSAFE_PATH", f"expected a single ordinary file: {name}")
        if name in omit:
            continue
        if name not in files and path.parent.name == "__pycache__" and path.suffix == ".pyc":
            continue
        require(name in files, "UNCOMMITTED", f"untracked acceptance input: {name}")
        mode, oid = files[name].split()
        data = path.read_bytes()
        blob = hashlib.new("sha1" if len(oid) == 40 else "sha256", b"blob %d\0" % len(data) + data)
        require(bool(info.st_mode & stat.S_IXUSR) == (mode == "100755") and
                (blob.hexdigest() == oid or checkout.crlf_checkout(name, checkout.historical(rev, name, "BAD_LOCK"), data)),
                "UNCOMMITTED", f"commit or restore {name}")
        seen.add(name)
    require(seen == files.keys(), "UNCOMMITTED", "restore missing acceptance inputs")


class Acceptance:
    def __init__(self, milestone):
        self.m = milestone
        self.db = milestone.git
        self.tool = self.db.tool
        self.root = self.db.root
        stem = f"{milestone.notes}/{milestone.phase}-"
        self.red, self.green = stem + "red.json", stem + "green.json"
        self.lock, self.ruling = stem + "testlock.json", stem + "tests.md"
        self.key = f"{milestone.name}/{milestone.phase}"
        self.snapshots = {}
        self.verified = {}

    def directory(self, contract):
        return contract["acceptance_dir"] + "/milestones/" + self.key

    def paths(self, contract):
        return {self.directory(contract), *contract["fixtures"], *contract["goldens"],
                self.lock, self.red, self.ruling, self.green}

    def validate(self, receipt):
        """Require a literal specification of the selected cases and their expected failure messages."""
        contract = receipt["acceptance"]
        code = "BAD_ACCEPTANCE"
        require(contract.keys() == {"cases", "base", "fixtures", "goldens", "acceptance_dir", "golden_dir"}
                and isinstance(contract["base"], str)
                and re.fullmatch("[0-9a-f]{%d}" % len(self.db.head), contract["base"]),
                code, "bind the complete acceptance contract and native base commit")
        paths = [contract["acceptance_dir"], contract["golden_dir"], self.m.unit["planning_dir"]]
        for name in paths:
            safe(self.root, name)
            require("::" not in name, code, "use literal test roots")
        require(not any(covered(name, paths[:i] + paths[i + 1:]) for i, name in enumerate(paths)),
                code, "planning, acceptance and golden roots must be separate")
        for key in ("fixtures", "goldens"):
            entries = contract[key]
            require(isinstance(entries, list) and all(isinstance(p, str) for p in entries)
                    and len(set(entries)) == len(entries), code, "list unique " + key)
            for path in entries:
                safe(self.root, path)
                if key == "goldens":
                    require(path.startswith(contract["golden_dir"] + "/"), code, "name each golden under golden_dir")
                else:
                    require(not covered(path, paths) and not any(covered(p, [path]) for p in paths),
                            code, "declare external fixtures separately from managed roots")
        cases = contract["cases"]
        require(isinstance(cases, dict) and cases, code, "select the exact pytest node IDs")
        for node, case in cases.items():
            file, _, test = node.partition("::")
            safe(self.root, file)
            require(file.startswith(self.directory(contract) + "/") and file.endswith(".py") and test
                    and isinstance(case, dict) and case.keys() == {"requirement", "red"}
                    and isinstance(case["requirement"], str) and case["requirement"] in receipt["requirements"]
                    and (case["red"] is None or isinstance(case["red"], str) and case["red"].strip()
                         and len(case["red"].splitlines()) == 1), code, f"invalid selected case: {node}")
        require(any(case["red"] for case in cases.values()), code, "at least one selected assertion must fail red")

    def required_files(self, contract, files):
        require(all(any(covered(p, [path]) for p in files) for path in contract["fixtures"])
                and all(p in files for p in contract["goldens"])
                and all(node.partition("::")[0] in files for node in contract["cases"]),
                "BAD_ACCEPTANCE", "commit all selected cases, declared fixtures and golden files")

    def frozen_files(self, rev, contract, files, frozen):
        """Pin only pytest's table in a mixed project file unless explicitly locked as data."""
        locked = {p: v for p, v in files.items() if covered(p, frozen)}
        config = "pyproject.toml"
        if config in locked and config not in contract["fixtures"]:
            data = self.db.historical(rev, config, "BAD_ACCEPTANCE")
            try:
                tool = tomllib.loads(data.decode()).get("tool", {})
                if isinstance(tool, dict) and "pytest" in tool:
                    locked[config] = "pytest-sha256 " + digest(encode(tool["pytest"]))
                else:
                    del locked[config]
            except (ValueError, TypeError):
                # Keep the entire file pinned for malformed TOML or non-JSON settings.
                pass
        return locked

    def inputs(self, state, rev, *, live=False):
        """Separate frozen tests and fixtures from the product snapshot bound by a single execution."""
        receipt = state.receipt
        contract = receipt["acceptance"]
        directory = self.directory(contract)
        golden = contract["golden_dir"]
        frozen = {directory, *contract["fixtures"], *contract["goldens"]}
        product = set(receipt["paths"])
        # Root selection and inherited fixtures/configuration affect the same cases.
        frozen.update(["pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml", "phase_selection.py"])
        if not any(self.db.tree(rev, name) for name in ("pytest.ini", ".pytest.ini")):
            frozen.update(["pyproject.toml", "tox.ini", "setup.cfg"])
        frozen.update((ancestor / "conftest.py").as_posix() for ancestor in Path(directory).parents)
        settings = ".devtools/phase_tool.settings.json"
        roots = frozen | product | {golden, settings}
        key = (rev, frozenset(roots))
        if key not in self.snapshots:
            files = snapshot(self.db, rev, roots, False)
            base = contract["base"]
            require(git(self.root, "merge-base", base, state.start).decode().strip() == base,
                    "BAD_ACCEPTANCE", "base must precede the native phase")
            original = snapshot(self.db, base, {golden}, False)
            other = {p for p in files.keys() | original.keys()
                     if covered(p, [golden]) and p not in contract["goldens"]}
            changed = {p for p in other if files.get(p) != original.get(p)}
            candidates = other if live else changed
            peers = self.m.other_goldens(rev, receipt, candidates) if candidates else set()
            require(changed <= peers, "GOLDENS_CHANGED", "declare each changed golden in the spec")
            self.snapshots[key] = files, {p for p in peers if not covered(p, frozen | product)}
        files, omit = self.snapshots[key]
        if live:
            check_live(self.db, rev, roots, files, omit)
        values = dict(self.tool.DEFAULT_SETTINGS)
        if settings in files:
            values.update(document(self.db.historical(rev, settings, "BAD_ACCEPTANCE"), "BAD_ACCEPTANCE"))
        require(values["planning_dir"] == self.m.unit["planning_dir"]
                and all(values[k] == contract[k] for k in ("acceptance_dir", "golden_dir")),
                "BAD_ACCEPTANCE", "commit the approved planning, acceptance and golden roots")
        return dict(files=self.frozen_files(rev, contract, files, frozen),
                    product={p: v for p, v in files.items() if covered(p, product)})

    def binding(self, state, rev, previous, inputs):
        return dict(self.m.unit, format="milestone-pytest/2", approval_sha256=state.approval,
                    checkpoint_sha256=state.checkpoint, head=rev, lock_sha256=previous, **inputs)

    def run_tests(self, state, rev, color, *, live):
        contract = state.receipt["acceptance"]
        result = execute(self.root, rev, self.m.unit, contract, self.directory(contract))
        run = result["execution"]
        run["tree"] = git(self.root, "rev-parse", rev + "^{tree}").decode().strip()
        check_reports(result, contract["cases"], color, "TEST_OUTCOME")
        # Include local Python dependencies even when the author omitted a product path.
        names = set(run["imports"])
        run["imports"] = snapshot(self.db, rev, names, live)
        require(names == run["imports"].keys(), "TEST_OUTCOME", "commit the imported project modules")
        return result

    def check_proof(self, state, rev, color, previous, inputs, *, live=False):
        """Validate observed stages at the original, publication and verification revisions."""
        path = self.red if color == "red" else self.green
        raw = self.m.read(rev, path, "MISSING_" + color.upper())
        code = "STALE_PROOF"
        reason = f"need a fresh {color} run on these committed inputs"
        commit = self.db.history(rev, path)[-1]
        head = self.db.parent(commit, code)
        note = document(raw, code)
        stamp = note.pop("execution_sha256", None)
        binding = self.binding(state, head, previous, inputs)
        require(stamp == digest(encode(note)) and raw == encode(dict(note, execution_sha256=stamp))
                and note.keys() == binding.keys() | {"execution", "exit", "selected", "calls"}
                and all(note[k] == v for k, v in binding.items())
                and self.m.matches_previous(head, self.lock, previous)
                and self.m.matches_previous(head, self.m.progress, state.checkpoint)
                and self.m.matches_previous(head, self.m.approval, state.approval)
                and self.inputs(state, head) == inputs and self.inputs(state, commit) == inputs, code, reason)
        check_reports(note, state.receipt["acceptance"]["cases"], color, code)
        run = note["execution"]
        imports = run["imports"]
        require(run["tree"] == git(self.root, "rev-parse", head + "^{tree}").decode().strip()
                and isinstance(imports, dict) and imports, code, reason)
        for name in imports:
            safe(self.root, name)
        for revision in {head, commit, rev}:
            require(snapshot(self.db, revision, set(imports), live and revision == rev) == imports, code, reason)
        self.verified[color] = note
        return digest(raw)

    def replay(self, state):
        """Only the caller's explicit --run-pytest may repeat the selected red and green."""
        for color in ("red", "green"):
            note = self.verified[color]
            fresh = self.run_tests(state, note["head"], color, live=False)["execution"]
            saved = note["execution"]
            require(fresh["imports"] == saved["imports"]
                    and all(rows[1]["exception"] == saved["reports"][node][1]["exception"]
                            for node, rows in fresh["reports"].items()),
                    "TEST_OUTCOME", f"{color} replay differs from recorded execution")
        return ["red", "green"]

    def decision(self, rev, state, red, previous, dec):
        raw = self.m.read(rev, self.ruling, "MISSING_RULING")
        decisions = ("owner approved",) if previous else ("owner approved", state.receipt["decision"])
        decision_note(raw, dict(self.m.unit, scope="testlock", approval_sha256=state.approval,
                                red_sha256=red, previous=previous, dec=dec), decisions=decisions)
        return digest(raw)

    def dec_row(self, rev, dec, previous, red):
        return self.m.decision_row(rev, dec, f"relock {self.key} {previous} {red}")

    def proposal(self, state, rev, previous, dec, inputs):
        self.required_files(state.receipt["acceptance"], inputs["files"])
        red = self.check_proof(state, rev, "red", previous, inputs, live=rev == self.db.head)
        ruling = self.decision(rev, state, red, previous, dec)
        row = self.dec_row(rev, dec, previous, red) if previous else None
        return dict(self.m.unit, format="milestone-testlock/1", previous=previous, dec=dec, decision_row=row,
                    approval_sha256=state.approval, ruling_sha256=ruling, red_sha256=red, files=inputs["files"])

    def history(self, rev):
        """Validate every lock at its creation, including the old and new sides of every DEC."""
        previous = lock = None
        decisions = set()
        for commit in self.db.history(rev, self.lock):
            parent = self.db.parent(commit, "BAD_LOCK")
            data = self.db.historical(commit, self.lock, "BAD_LOCK")
            lock = document(data, "BAD_LOCK")
            dec = lock.get("dec")
            require(lock.get("previous") == previous and self.m.matches_previous(parent, self.lock, previous)
                    and all(lock.get(k) == v for k, v in self.m.unit.items())
                    and (isinstance(dec, str) and dec not in decisions if previous else dec is None),
                    "BAD_LOCK", "invalid unit, previous lock or replacement decision")
            state = self.m.state(parent)
            require(state.status == "active" and "acceptance" in state.receipt,
                    "BAD_LOCK", "lock requires an active approved acceptance contract")
            inputs = self.inputs(state, parent)
            proposal = self.proposal(state, parent, previous, dec, inputs)
            require(data == encode(proposal) and self.inputs(state, commit) == inputs
                    and all(self.db.tree(parent, p) == self.db.tree(commit, p)
                            for p in (self.red, self.ruling, self.m.approval, self.m.progress)),
                    "BAD_LOCK", "the committed lock differs from its approved inputs")
            if previous:
                decisions.add(dec)
                for revision in {commit, rev, self.db.head}:
                    require(self.dec_row(revision, dec, previous, lock["red_sha256"]) == lock["decision_row"],
                            "NEEDS_DEC", "preserve each committed re-lock decision")
            previous = digest(data)
        if rev == self.db.head:
            raw = self.db.read(self.lock, "BAD_LOCK", optional=True)
            require(previous == (digest(raw) if raw else None), "BAD_LOCK", "inconsistent lock history")
        return previous, lock

    def check_lock(self, rev, state, lock, inputs):
        require(lock and state.keeps(lock["approval_sha256"]) and lock["files"] == inputs["files"]
                and digest(self.m.read(rev, self.red, "MISSING_RED")) == lock["red_sha256"]
                and digest(self.m.read(rev, self.ruling, "MISSING_RULING")) == lock["ruling_sha256"],
                "LOCK_DRIFT", "restore locked tests, fixtures, goldens and approvals or obtain a human DEC")

    def complete(self, state, rev, landing, evidence):
        """Replay at the record and retain the lock. Later unrelated product changes are allowed."""
        paths = {self.lock, self.red, self.ruling, self.green}
        require(paths <= evidence.keys(), "BAD_RECORD", "cite the test lock, ruling, red and focused green")
        require(all(self.db.history(self.db.head, p) == self.db.history(landing, p) for p in paths),
                "BAD_RECORD", "changed acceptance history after completion")
        previous, lock = self.history(rev)
        require(lock, "MISSING_LOCK", "no committed test lock")
        inputs = self.inputs(state, rev)
        self.check_lock(rev, state, lock, inputs)
        self.check_proof(state, rev, "green", previous, inputs)
        if landing != rev:
            require(inputs == self.inputs(state, landing), "HISTORY", "squash changed acceptance inputs")
        # Shared fixtures, settings and goldens belong to the historical run. The
        # unit's own test directory remains frozen alongside the four cited notes.
        directory = self.directory(state.receipt["acceptance"])
        private = {p: v for p, v in lock["files"].items() if covered(p, [directory])}
        require(snapshot(self.db, self.db.head, {directory}, True) == private,
                "LOCK_DRIFT", "restore the recorded unit's tests and helpers")

    def perform(self, state, args, reroute):
        action = args.action
        rev = self.db.head
        # Check the local base while the phase is active. Once landed, the branch
        # can point at the record itself. Replay uses the approved commit alone.
        contract = state.receipt["acceptance"]
        branch = state.receipt["base_branch"]
        base = git(self.root, "merge-base", "--all", "refs/heads/" + branch, state.start)
        require(base.decode().splitlines() == [contract["base"]], "BAD_ACCEPTANCE", "wrong native merge base")
        require(all(contract[k] == self.tool.SETTINGS[k] for k in ("acceptance_dir", "golden_dir")),
                "BAD_ACCEPTANCE", "configured acceptance and golden roots differ from approval")
        previous, lock = self.history(rev)
        if action == "lock":
            require(not previous, "LOCK_EXISTS", "use relock with a separate human ruling and DEC")
        elif action != "red":
            require(previous, "MISSING_LOCK", "commit the initial test lock first")
        inputs = self.inputs(state, rev, live=True)
        if action in ("green", "verify", "check-lock"):
            self.check_lock(rev, state, lock, inputs)
            if action == "check-lock":
                return dict(lock_sha256=previous)
            if action == "verify":
                green = self.check_proof(state, rev, "green", previous, inputs, live=True)
                return dict(lock_sha256=previous, green_sha256=green)
        if action == "red":
            self.required_files(contract, inputs["files"])
        path = {"red": self.red, "green": self.green}.get(action, self.lock)
        create = self.db.read(path, optional=True) is None
        if create:
            ignored = subprocess.run(["git", "check-ignore", "-q", "--", path], cwd=self.root, timeout=30)
            require(ignored.returncode == 1, "UNTRACKABLE", f"cannot track {path}")
        if action in ("red", "green"):
            value = self.binding(state, rev, previous, inputs)
            value.update(self.run_tests(state, rev, action, live=True))
            value["execution_sha256"] = digest(encode(value))
            result = {action + "_sha256": digest(encode(value)), "selected": value["selected"],
                      "calls": value["calls"], "exit": value["exit"]}
        else:
            value = self.proposal(state, rev, previous, args.dec, inputs)
            result = dict(lock_sha256=digest(encode(value)))
        reroute()
        require(self.inputs(state, rev, live=True) == inputs, "STALE", "acceptance inputs changed during the check")
        self.m.publish_note(path, value, create)
        return dict(result, path=path)
