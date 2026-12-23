"""Select and replay project-owned Python safety contracts on immutable Git input."""

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from check import git
from reach_evidence import Snapshot, digest, safe
from reach_changes import local_base
from reach_gate import anchor_ref, blob, checked_anchor, commit, merge_base, phase_tip, pinned_locations, run as begin_anchor

POLICY = ".devtools/python-safety.json"
PYTEST_CONFIG = ("pytest.toml", ".pytest.toml", "pytest.ini", ".pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg")
GLOBAL_INPUTS = (*PYTEST_CONFIG, "uv.lock", "requirements.txt", "requirements.lock",
                 ".python-version")
MIXED_CONFIG = {"pyproject.toml", "tox.ini", "setup.cfg"}
# Runs under the adopter's test interpreter, which may differ from the driver.
PYTEST_WORKER = r"""
import json
from pathlib import Path
import sys
import sysconfig

import pytest
from _pytest import config as pytest_config
from _pytest.config import findpaths


def read_settings(directory, names, target):
    order = getattr(findpaths, "CONFIG_LOADERS_BY_NAME", names[2:])
    target_path = directory / target
    try:
        located = findpaths.locate_config(directory, [target_path])
    except TypeError as modern_error:
        # pytest 8.0.x exposed locate_config(args); 8.1+ also takes invocation_dir.
        try:
            located = findpaths.locate_config([target_path])
        except TypeError:
            raise modern_error
    selected_path = located[1]
    selected = selected_path.relative_to(directory).as_posix() if selected_path else None
    settings = {}
    base = target_path.parent
    while base == directory or directory in base.parents:
        for name in order:
            path = base / name
            if not path.is_file():
                continue
            values = findpaths.load_config_dict_from_file(path)
            if values is not None:
                settings[path.relative_to(directory).as_posix()] = {
                    key: [getattr(value, "mode", "ini"), getattr(value, "value", value)]
                    for key, value in values.items()
                }
        if base == directory:
            break
        base = base.parent
    return {"selected": selected, "settings": settings}


def external_imports(project, watched, roots):
    names = set()
    for path, package_roots in watched.items():
        file = project / path
        file_roots = roots | {project / root for root in package_roots}
        for root in file_roots:
            try:
                parts = file.relative_to(root).with_suffix("").parts
            except ValueError:
                continue
            if parts and parts[-1] == "__init__":
                parts = parts[:-1]
            if all(part.isidentifier() for part in parts):
                names.update(".".join(parts[:length]) for length in range(1, len(parts) + 1))
    stdlib_dirs = {Path(sysconfig.get_path(key)).resolve() for key in ("stdlib", "platstdlib")}
    extension_dir = sysconfig.get_config_var("DESTSHARED")
    if extension_dir:
        stdlib_dirs.add(Path(extension_dir).resolve())
    external = []
    for name in sorted(names):
        top = name.partition(".")[0]
        if top in getattr(sys, "stdlib_module_names", ()) or top in sys.builtin_module_names:
            continue
        if not hasattr(sys, "stdlib_module_names"):
            module = sys.modules.get(top)
            spec = getattr(module, "__spec__", None)
            if getattr(spec, "origin", None) == "frozen":
                continue
            location = getattr(module, "__file__", None)
            if location:
                source = Path(location).resolve()
                if (any(root in source.parents for root in stdlib_dirs)
                        and not {"site-packages", "dist-packages"}.intersection(source.parts)):
                    continue
        module = sys.modules.get(name)
        if module is None:
            continue
        origin = getattr(module, "__file__", None)
        locations = [origin] if origin else getattr(module, "__path__", ())
        if not any(project in Path(path).resolve().parents for path in locations):
            external.append(name)
    return external


def replay(project, pinned_config, pinned_name, diagnostic, watched, args):
    determine_setup = pytest_config.determine_setup

    def candidate_setup(*args, **kwargs):
        root, inipath, *settings = determine_setup(*args, **kwargs)
        if inipath and inipath.resolve() == pinned_config.resolve():
            # Keep pytest's parsed values, but resolve relative settings from
            # the snapshot without overwriting the candidate's metadata.
            inipath = project / pinned_name
        return root, inipath, *settings

    pytest_config.determine_setup = candidate_setup
    roots = [project, project / "src"]
    sys.path[:0] = [str(root) for root in roots if root.is_dir()]
    audit_roots = {*roots, project / "lib"}

    class ImportRoots:
        def pytest_configure(self, config):
            audit_roots.update(Path(path).resolve() for path in config.getini("pythonpath"))

    status = pytest.main(["-c", str(pinned_config), "--rootdir", str(project), *args], plugins=[ImportRoots()])
    outside = external_imports(project, watched, audit_roots)
    if outside:
        diagnostic.write_text("watched project module imported outside the candidate snapshot: "
                              + ", ".join(outside), encoding="utf-8")
        return pytest.ExitCode.USAGE_ERROR
    return status


mode, *args = sys.argv[1:]
if mode == "settings":
    print(json.dumps(read_settings(Path(args[0]), json.loads(args[1]), args[2]), sort_keys=True))
else:
    project, config = map(Path, args[:2])
    config_name, diagnostic = args[2], Path(args[3])
    raise SystemExit(replay(project, config, config_name, diagnostic, json.loads(args[4]), args[5:]))
"""
CASE_FIELDS = {"id", "owner", "promise", "nodeid", "watch", "inputs", "required"}


def policy(raw):
    """Validate the entire policy before treating a missing case as a retirement."""
    if raw is None:
        return {}, [], {}
    data = json.loads(raw)
    if (not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1
            or set(data) - {"version", "contracts", "amendments", "waivers"}):
        raise ValueError("expected Python safety policy version 1")
    cases, grants = data.get("contracts"), data.get("amendments", [])
    if not isinstance(cases, list) or not isinstance(grants, list):
        raise ValueError("contracts and amendments must be arrays")
    accepted = {}
    for case in cases:
        if not isinstance(case, dict) or set(case) != CASE_FIELDS:
            raise ValueError("invalid contract fields")
        for field in ("id", "owner", "promise", "nodeid"):
            if not isinstance(case[field], str) or not case[field].strip():
                raise ValueError(f"missing contract {field}")
        if case["id"] in accepted or type(case["required"]) is not bool:
            raise ValueError(f"duplicate ID or invalid requirement: {case['id']}")
        file, _, test = case["nodeid"].partition("::")
        if not test or not safe(file).is_relative_to("tests") or Path(file).suffix != ".py":
            raise ValueError("nodeid must name an explicit pytest case under tests/")
        for field in ("watch", "inputs"):
            values = case[field]
            if (not isinstance(values, list) or not values or
                    any(str(safe(item)) != item for item in values) or len(set(values)) != len(values)):
                raise ValueError(f"{field} must list unique normalized repository-relative paths")
        if file not in case["inputs"]:
            raise ValueError("the pytest case file must be an accepted input")
        accepted[case["id"]] = case
    for grant in grants:
        if (not isinstance(grant, dict) or set(grant) != {"id", "prior", "replacement"}
                or grant["id"] not in accepted or any(
                    not isinstance(grant[field], str) or not re.fullmatch("[0-9a-f]{64}", grant[field])
                    for field in ("prior", "replacement"))):
            raise ValueError("invalid protected amendment")
    waiver_list = data.get("waivers", [])
    if not isinstance(waiver_list, list):
        raise ValueError("waivers must be an array")
    waivers = {}
    for waiver in waiver_list:
        if (not isinstance(waiver, dict) or set(waiver) != {"id", "owner", "reason", "expires"}
                or any(not isinstance(value, str) or not value.strip() for value in waiver.values())
                or waiver["id"] not in accepted or waiver["id"] in waivers):
            raise ValueError("invalid protected waiver")
        date.fromisoformat(waiver["expires"])
        waivers[waiver["id"]] = waiver
    return accepted, grants, waivers


def tree_files(repo, rev):
    files = {}
    for entry in git(repo, "ls-tree", "-rz", rev).split(b"\0"):
        if entry:
            meta, raw = entry.split(b"\t", 1)
            mode, _, oid = meta.decode().split()
            files[os.fsdecode(raw)] = (mode, oid)
    return files


def within(name, roots):
    return any(Path(name).is_relative_to(root) for root in roots)


def case_config_paths(case):
    path = Path(case["nodeid"].partition("::")[0])
    directories = (path.parent, *path.parent.parents)
    return {str(directory / name) for directory in directories for name in PYTEST_CONFIG}


def controls(case):
    path = Path(case["nodeid"].partition("::")[0])
    return {*case["inputs"], *case_config_paths(case),
            *(str(parent / "conftest.py") for parent in path.parents)}


def pytest_environment(home, scratch):
    return {"PATH": os.defpath, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            "HOME": str(home), "TMPDIR": str(scratch)}


def pytest_worker(directory):
    script = directory / "pytest-worker.py"
    script.write_text(PYTEST_WORKER, encoding="utf-8")
    return str(script)


def pytest_configuration(repo, tree, python, case):
    """Ask the selected pytest to choose and parse config for this protected test."""
    config_paths = case_config_paths(case)
    names = sorted(tree.keys() & config_paths)
    if not names:
        return {"selected": None, "settings": {}}
    with tempfile.TemporaryDirectory(prefix="python-contract-config-") as directory:
        root = Path(directory).resolve()
        for name in names:
            mode, oid = tree[name]
            if mode not in ("100644", "100755"):
                raise ValueError(f"{name}: pytest configuration must be a tracked regular file")
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git(repo, "cat-file", "blob", oid))
        test_file = case["nodeid"].partition("::")[0]
        (root / test_file).parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            [python, "-I", "-B", pytest_worker(root), "settings", str(root),
             json.dumps(PYTEST_CONFIG), test_file],
            cwd=root, env=pytest_environment(root, root), capture_output=True, text=True, timeout=10,
        )
        if result.returncode:
            raise ValueError("pytest configuration could not be read: " + (result.stderr or result.stdout).strip())
        return json.loads(result.stdout)


def case_digest(case, tree, config):
    if case is None:
        return digest(None)
    config_paths = case_config_paths(case)
    inputs = {name: tree.get(name) for name in controls(case)}
    settings = config["settings"]
    inputs.update({name: settings.get(name) for name in config_paths
                   if Path(name).name in MIXED_CONFIG and name not in case["inputs"]})
    inputs["pytest-selected-config"] = config["selected"]
    return digest([case, inputs])


def replay_config(repo, revision, area, name):
    directory = area / "protected-config"
    directory.mkdir()
    config = directory / (name or "pytest.ini")
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_bytes(blob(repo, revision, name, True) if name else b"[pytest]\n")
    return config


def optional_prior(path):
    if path is None:
        return {}, None
    data = json.loads(path.read_bytes())
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("cases"), list):
        raise ValueError("prior report is not a Python safety result")
    bindings = {row["id"]: row.get("binding") for row in data["cases"] if isinstance(row, dict) and "id" in row}
    return bindings, data.get("head") if isinstance(data.get("head"), str) else None


def restore_replay_links(project, links, case, protected):
    """Restore relative links after pinned controls are in place, before running pytest."""
    created = []
    unsupported = set()
    for name, target in links.items():
        if Path(name).parts[0] == "tests" or name in protected:
            continue
        item = project / safe(name)
        if Path(target).is_absolute() or item.exists():
            unsupported.add(name)
            continue
        item.parent.mkdir(parents=True, exist_ok=True)
        item.symlink_to(target)
        created.append((name, item))
    # Resolve only after the whole graph exists so order cannot break link chains.
    for name, item in created:
        try:
            if not item.resolve(strict=True).is_relative_to(project):
                unsupported.add(name)
        except (OSError, RuntimeError):
            unsupported.add(name)
    for name, item in created:
        if name in unsupported:
            item.unlink()
    for name in sorted(unsupported):
        if within(name, case["watch"]) or name in case["inputs"]:
            raise ValueError(f"unsupported tracked link in selected inputs: {name}")


def replay(repo, source, accepted_rev, case, controls_to_replace, product_files,
           watched_source, config_name, python, area):
    """Use base-pinned test files and configuration with candidate product bytes."""
    started = time.monotonic()
    home, scratch = area / "home", area / "tmp"
    home.mkdir()
    scratch.mkdir()
    environment = pytest_environment(home, scratch)
    args = []
    runtime = None
    try:
        runtime = subprocess.run([python, "-I", "--version"], capture_output=True, text=True,
                                 env=environment, timeout=10, check=True).stdout.strip()
        project = area / "project"
        shutil.copytree(source.root, project)
        for path in product_files:
            if Path(path).parts[0] == "tests":
                (project / safe(path)).unlink(missing_ok=True)
        for path in sorted(controls_to_replace):
            if Path(path).name in MIXED_CONFIG and path not in case["inputs"]:
                continue
            item = project / safe(path)
            item.unlink(missing_ok=True)
            if path not in controls(case):
                continue
            raw = blob(repo, accepted_rev, path, path in case["inputs"])
            if raw is not None:
                item.parent.mkdir(parents=True, exist_ok=True)
                item.write_bytes(raw)
        restore_replay_links(project, source.links, case, controls_to_replace)
        config = replay_config(repo, accepted_rev, area, config_name)
        diagnostic = area / "import-origin.txt"
        junit = area / "result.xml"
        args = [python, "-I", "-B", pytest_worker(area), "replay", str(project), str(config),
                config_name or "pytest.ini", str(diagnostic), json.dumps(watched_source), "-q", "--confcutdir", str(project),
                "--junitxml", str(junit), "--", case["nodeid"]]
        result = subprocess.run(args, cwd=project, env=environment, stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=30)
        if diagnostic.is_file():
            return {"result": "unverified", "exit": result.returncode, "runtime": runtime,
                    "command": args, "reason": diagnostic.read_text(encoding="utf-8"),
                    "duration": round(time.monotonic() - started, 6)}
        tests = ElementTree.parse(junit).findall(".//testcase")
        _, _, selector = case["nodeid"].partition("::")
        qualifier, parameters, suffix = selector.partition("[")
        expected_name = qualifier.rsplit("::", 1)[-1] + parameters + suffix
        if (len(tests) != 1 or tests[0].get("name") != expected_name
                or tests[0].find("skipped") is not None or tests[0].find("error") is not None):
            verdict = "unverified"
        elif result.returncode == 0 and tests[0].find("failure") is None:
            verdict = "satisfied"
        elif result.returncode == 1 and tests[0].find("failure") is not None:
            verdict = "violation"
        else:
            verdict = "unverified"
        return {"result": verdict, "exit": result.returncode, "runtime": runtime, "command": args,
                "collected": len(tests), "executed": int(verdict in ("satisfied", "violation")),
                "duration": round(time.monotonic() - started, 6)}
    except (OSError, ValueError, ElementTree.ParseError, subprocess.SubprocessError) as error:
        return {"result": "unverified", "exit": getattr(error, "returncode", None), "runtime": runtime,
                "command": args, "reason": str(error) or type(error).__name__, "duration": round(time.monotonic() - started, 6)}


def compare(repo, target, head, python, prior=None, inspect=False, *, phase_base=None):
    tip = commit(repo, head)
    target_rev = commit(repo, target)
    base = merge_base(repo, target_rev, tip)
    raw = blob(repo, base, POLICY)
    proposed = blob(repo, tip, POLICY)
    report = {"version": 1, "base": base, "target": target_rev, "head": tip, "selected": 0, "cases": [],
              "collected": 0, "executed": 0, "violations": 0, "unverified": 0}
    if blob(repo, target_rev, POLICY) != raw:
        return 2, report | {"status": "unverified", "reason": "target contract policy changed; reconcile with target and rerun"}
    if raw is None and proposed is None:
        return 0, report | {"status": "disabled"}
    trial = raw is None
    report["policy"] = digest((proposed if trial else raw).decode())
    before, grants, waivers = policy(proposed if trial else raw)
    after, _, _ = policy(proposed)
    old_tree, new_tree = tree_files(repo, base), tree_files(repo, tip)
    old_config = {name: pytest_configuration(repo, old_tree, python, case)
                  for name, case in before.items()}
    new_config = {name: pytest_configuration(repo, new_tree, python, after.get(name) or case)
                  for name, case in before.items()}
    if raw is not None and target_rev != base:
        target_tree = tree_files(repo, target_rev)
        if any(case_digest(case, target_tree, pytest_configuration(repo, target_tree, python, case))
               != case_digest(case, old_tree, old_config[name])
               for name, case in before.items()):
            return 2, report | {"status": "unverified", "reason": "target contract inputs changed; reconcile with target and rerun"}
    accepted_tree = new_tree if trial else old_tree
    for case in before.values():
        for name in case["inputs"]:
            if name not in accepted_tree or accepted_tree[name][0] not in ("100644", "100755"):
                raise ValueError(f"{case['id']}: accepted input must be a tracked regular file: {name}")
    changed = changed_files(old_tree, new_tree)
    phase_changed = changed_files(tree_files(repo, phase_base), new_tree) if phase_base and phase_base != base else set()
    previous, last_head = optional_prior(prior)
    report["last_observed_head"] = last_head
    runner_digest = digest(Path(__file__).read_text())
    report["runner"] = runner_digest
    status = 0
    with tempfile.TemporaryDirectory(prefix="python-contracts-") as temporary:
        area = Path(temporary).resolve()
        snapshot = None
        for name, accepted in sorted(before.items()):
            candidate = after.get(name)
            baseline_config = new_config[name] if trial else old_config[name]
            candidate_config = new_config[name]
            old_fingerprint = case_digest(
                accepted, new_tree if trial else old_tree, baseline_config
            )
            new_fingerprint = case_digest(candidate, new_tree, candidate_config)
            updated = old_fingerprint != new_fingerprint
            authorized = updated and candidate is not None and {
                "id": name, "prior": old_fingerprint, "replacement": new_fingerprint,
            } in grants
            cumulative = trial or updated or within_changes(changed, accepted)
            if not cumulative and not within_changes(phase_changed, accepted):
                continue
            pinned = candidate if authorized else accepted
            accepted_rev = tip if trial or authorized else base
            binding = digest([pinned, report["policy"], runner_digest, old_fingerprint, new_fingerprint, python,
                              {p: oid for p, oid in new_tree.items() if within(p, pinned["watch"])
                               or p in GLOBAL_INPUTS or p in case_config_paths(pinned)
                               or Path(p).name == Path(__file__).name}])
            inherited = previous.get(name)
            row = {"id": name, "owner": pinned["owner"], "promise": pinned["promise"], "required": accepted["required"],
                   "comparison": "cumulative" if cumulative else "phase-local",
                   "nodeid": pinned["nodeid"], "binding": binding, "accepted_inputs": old_fingerprint,
                   "candidate_inputs": new_fingerprint,
                   "evidence": "unavailable" if inherited is None else "matching hint" if inherited == binding else "stale",
                   "policy_change": "approved" if authorized else "unapproved" if updated else "unchanged"}
            if inspect:
                row.update(result="unverified", reason="current replay required")
            else:
                if snapshot is None:
                    snapshot = Snapshot(repo, tip, area / "candidate", [], [Path(".")])
                control_paths = controls(accepted) | (controls(candidate) if candidate is not None else set())
                directory = area / f"case-{len(report['cases'])}"
                directory.mkdir()
                approved_config = candidate_config if trial or authorized else old_config[name]
                watched_source = {}
                for tree in (old_tree, new_tree):
                    for path in tree:
                        if not path.endswith(".py") or not within(path, pinned["watch"]):
                            continue
                        package = parent = Path(path).parent
                        while package != Path(".") and (package / "__init__.py").as_posix() in tree:
                            package = package.parent
                        roots = watched_source.setdefault(path, [])
                        if package != parent and package.as_posix() not in roots:
                            roots.append(package.as_posix())
                row.update(replay(repo, snapshot, accepted_rev, pinned, control_paths, new_tree,
                                  watched_source, approved_config["selected"], python, directory))
            waiver = waivers.get(name)
            if waiver:
                row["waiver"] = waiver
                row["waiver_status"] = "active" if date.today() <= date.fromisoformat(waiver["expires"]) else "expired"
            report["cases"].append(row)
            report["collected"] += row.get("collected", 0)
            report["executed"] += row.get("executed", 0)
            report["violations"] += int(row["result"] == "violation")
            report["unverified"] += int(row["result"] == "unverified")
            if trial and row["result"] == "unverified":
                status = 2
            elif row["required"]:
                outcome = 2 if row["result"] == "unverified" else int(
                    row["result"] == "violation" and row.get("waiver_status") != "active"
                    or row["policy_change"] == "unapproved")
                status = max(status, outcome)
    report["selected"] = len(report["cases"])
    return (0 if trial and status == 1 else status), report | {"status": "trial" if trial else "enforced"}


def changed_files(before, after):
    return {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}


def within_changes(changed, case):
    return bool(changed.intersection((*GLOBAL_INPUTS, *controls(case)))) or any(
        within(path, case["watch"]) or Path(path).name == Path(__file__).name for path in changed
    )


def trustworthy_runner(repo, target, head, directory):
    """Materialize the protected commit-checks unit, or use the adoption trial tool."""
    target_rev = commit(repo, target)
    base = merge_base(repo, target_rev, commit(repo, head))
    trusted = base if blob(repo, base, POLICY) is not None else target_rev
    if blob(repo, trusted, POLICY) is None:
        return HERE / "python_contracts.py"
    unit, _ = pinned_locations(repo, trusted)
    if unit is None:
        raise ValueError("install the Python safety runner at the protected policy base")
    for filename in ("python_contracts.py", "check.py", "reach_gate.py", "reach_changes.py", "reach_evidence.py"):
        (directory / filename).write_bytes(blob(repo, trusted, f"{unit}/scripts/{filename}", True))
    return directory / "python_contracts.py"


def phase_compare(repo, target, state, python, prior, inspect):
    base = merge_base(repo, commit(repo, target), commit(repo, "HEAD"))
    current = commit(repo, "HEAD")
    if not inspect:
        staged = git(repo, "write-tree").decode().strip()
        inputs = {POLICY, *GLOBAL_INPUTS}
        for revision in (base, staged, commit(repo, target)):
            cases, _, _ = policy(blob(repo, revision, POLICY))
            for case in cases.values():
                inputs.update(controls(case))
                inputs.update(case["watch"])
        current = phase_tip(repo, blob(repo, base, ".devtools/reachability.json"), inputs)
    start = phase_base = None
    if (state.is_file() or blob(repo, base, POLICY) is not None
            or blob(repo, commit(repo, target), POLICY) is not None):
        try:
            anchor = checked_anchor(repo, state)
        except ValueError as error:
            ref = anchor_ref(repo, state)
            recorded = git(repo, "for-each-ref", "--format=%(refname)", ref).decode().splitlines()
            if not state.exists() and ref not in recorded and not git(repo, "log", "-1", "--format=%H", "HEAD", "--", ":(literal)" + state.resolve().relative_to(repo.resolve()).as_posix()):
                raise ValueError(f"{error}; if this phase predates safety adoption and never had an anchor, "
                                 "recover with begin --head ORIGINAL_ENTRY_COMMIT using the recorded phase entry, "
                                 "the same --target and --state") from error
            raise
        if anchor.get("version") != 1 or anchor.get("target") != target:
            raise ValueError("restore the recorded phase target and begin ref")
        start = commit(repo, anchor["start"])
        initial_base = merge_base(repo, start, commit(repo, anchor["target_sha"]))
        if initial_base != anchor["base"]:
            raise ValueError("the phase anchor has an inconsistent original merge base")
        phase_base = local_base(repo, start, initial_base, base)
    missing_prior = prior is not None and not prior.is_file()
    code, report = compare(repo, target, current, python, None if missing_prior else prior,
                           inspect, phase_base=phase_base)
    report.update(phase_start=start, phase_base=phase_base,
                  next_step="Use the released phase workflow to replay this phase against its protected base.",
                  checkpoint="missing" if missing_prior else "available" if prior else "unspecified")
    return code, report


def write_report(path, result):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        temp = Path(directory) / "report.json"
        temp.write_text(json.dumps(result, sort_keys=True) + "\n")
        temp.chmod(0o600)
        temp.replace(path)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("compare", "begin", "phase"):
        cmd = commands.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--repo", type=Path, default=Path.cwd())
        cmd.add_argument("--target", required=True)
        cmd.add_argument("--head", default="HEAD")
        cmd.add_argument("--python", default=sys.executable)
        cmd.add_argument("--prior", type=Path)
        cmd.add_argument("--inspect", action="store_true")
        cmd.add_argument("--trusted", action="store_true")
        cmd.add_argument("--output", type=Path)
        if name != "compare":
            cmd.add_argument("--state", type=Path, required=True)
    args = parser.parse_args(argv)
    repo = args.repo.resolve()
    python = args.python
    if os.sep in python:
        python = str(repo / python)
    else:
        python = shutil.which(python) or python
    try:
        if args.trusted:
            with tempfile.TemporaryDirectory(prefix="trusted-python-contracts-") as tmp:
                runner = trustworthy_runner(repo, args.target, args.head, Path(tmp))
                child = [sys.executable, "-I", str(runner), args.command, "--repo", str(repo),
                         "--target", args.target, "--head", args.head, "--python", python]
                if args.inspect:
                    child.append("--inspect")
                for key in ("state", "prior", "output"):
                    value = getattr(args, key, None)
                    if value is not None:
                        child.extend(("--" + key, str(repo / value)))
                return subprocess.run(child, cwd=repo, timeout=180).returncode
        if args.command == "begin":
            if merge_base(repo, commit(repo, args.head), commit(repo, "HEAD")) != commit(repo, args.head):
                raise ValueError("phase entry must be an ancestor of the current branch")
            code, result = 0, begin_anchor(repo, "begin", args.target, args.head, repo / args.state)
        elif args.command == "phase":
            code, result = phase_compare(repo, args.target, repo / args.state,
                                         python, args.prior, args.inspect)
        else:
            code, result = compare(repo, args.target, args.head, python, args.prior, args.inspect)
        if args.output:
            write_report(repo / args.output, result)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError) as error:
        code, result = 2, {"version": 1, "status": "unverified", "reason": str(error)}
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
