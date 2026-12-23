#!/usr/bin/env python3
"""Check a coding round's changed paths and added-line budget.

``--ignore`` names paths the supervisor writes itself during a round (briefs, run logs);
they are neither checked against the allowlist nor counted.
"""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)


import argparse
import fnmatch
import json
import os
import runpy
import stat
import subprocess
import tempfile
from pathlib import Path


def git_environment():
    """Suppress optional writes and diff's separate stat-cache refresh in every child."""
    slot = int(os.environ.get("GIT_CONFIG_COUNT") or 0)
    return {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_COUNT": str(slot + 1),
            f"GIT_CONFIG_KEY_{slot}": "diff.autoRefreshIndex", f"GIT_CONFIG_VALUE_{slot}": "false"}


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, env=git_environment()).stdout


def read_object(path):
    if not path.is_file():
        return {}
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def base_file(root, path, revision, read=False):
    """Look up a project-relative file in the round's base, including a nested project."""
    if not path.is_relative_to(root):
        return None
    blob = revision + ":./" + path.relative_to(root).as_posix()
    command = ["git", *(["show", blob] if read else ["cat-file", "-e", blob])]
    done = subprocess.run(command, cwd=root, capture_output=True, env=git_environment())
    return done.stdout if done.returncode == 0 else None


def project_checks(checkout, revision):
    """Find installed tools and their project-local configuration, including relocated syncs."""
    script = Path(__file__).resolve().with_name("phase_tool.py")
    phase = runpy.run_path(Path(__file__).resolve().with_name("phase_tool.py")) if script.is_file() else {}
    root = checkout
    if phase:
        nearest = phase["find_root"](None)
        if (nearest / phase["PLANNING"]).is_dir():
            root = nearest
    pl = phase["Planning"](root) if phase else None
    plugin = phase.get("PLUGIN")
    companion = script.parent.parent.parent / "components/scripts"
    index = companion / "components_index.py"
    rules = phase["trial_checker"](pl) if phase else companion / "rules_check.py"
    if not plugin:
        default = root / "scripts/components_index.py"
        if default.is_file() or base_file(root, default, revision) is not None:
            index = default
        for dest, record in read_object(root / ".devtools-receipt.json").get("files", {}).items():
            if isinstance(record, dict) and record.get("origin") == "skills/components/scripts/components_index.py":
                index = (root / dest).resolve()
                if not index.is_relative_to(root):
                    raise ValueError("sync receipt locates the component index outside the project")
                break
    rules_config = checkout / ".devtools/rules_check.settings.json" if plugin else rules.with_suffix(".settings.json")
    override = read_object(rules_config).get("index_script")
    if override:
        index = root / override
    bundled_index = plugin and index.is_relative_to(plugin)
    index_config = checkout / ".devtools/components_index.settings.json" if bundled_index else index.with_suffix(".settings.json")
    settings = read_object(index_config)
    folder = root / settings.get("docs_dir", "docs/components")
    catalog = folder / "COMPONENTS.md"
    configured = root / phase.get("SETTINGS", {}).get("components_catalog", "docs/components/COMPONENTS.md")
    commands = []
    old_config = base_file(checkout, index_config, revision, read=True)
    old_settings = json.loads(old_config) if old_config is not None else {}
    old_folder = root / old_settings.get("docs_dir", "docs/components")
    if (catalog.is_file() or configured.is_file() or settings.get("require_search")
            or base_file(root, old_folder / "COMPONENTS.md", revision) is not None):
        if configured.is_file() and configured != catalog and not catalog.is_file():
            raise ValueError(f"component catalog {configured} differs from the index setting docs_dir ({folder})")
        label = "components and required search" if settings.get("require_search") else "components"
        commands.append((label, [index, "--root", str(root), "--no-cache", "changed", "--base", revision]))
    if (folder / "rules.json").is_file() or base_file(root, old_folder / "rules.json", revision) is not None:
        commands.append(("project rules", [rules, "--root", str(root), "check", "--base", revision]))
    if not commands:
        return root, [], None
    log = None
    if pl and (pl.dir / "STATE.md").is_file():
        if phase["SETTINGS_ERROR"]:
            raise ValueError(phase["SETTINGS_ERROR"])
        nn = phase["norm_phase"](pl.state().get("current_phase", ""))
        directory = pl.phase_dir(nn)
        if directory is None:
            selected = pl.phase(nn)
            if not selected:
                raise ValueError(f"could not identify the evidence directory for active phase {nn}")
            directory = pl.dir / "phases" / (nn + "-" + (selected["slug"] or "phase"))
        log = directory / (nn + "-EVIDENCE") / "round-checks.log"
        if not log.is_relative_to(root) or log.resolve() != log:
            raise ValueError("round check log must stay inside the active phase evidence directory")
    return root, commands, log


def run_project_checks(root, revision, commands, log, scope_code):
    outcomes = [f"scope exited {scope_code}"]
    codes = [scope_code]
    # A checker's optional cache and Python import cache must not alter the round under review.
    with tempfile.TemporaryDirectory() as cache:
        env = dict(git_environment(), XDG_CACHE_HOME=cache, PYTHONDONTWRITEBYTECODE="1")
        for label, argv in commands:
            script, *args = argv
            done = subprocess.run([sys.executable, str(script), *args], cwd=root, env=env, capture_output=True)
            output = os.fsdecode(done.stdout + done.stderr).rstrip()
            if done.returncode and output:
                print(output)
            skip = next((line for line in output.splitlines() if line.startswith("skip:")), "")
            outcome = f"{label} exited {done.returncode}"
            outcomes.append(outcome + (f" ({skip})" if skip else ""))
            codes.append(done.returncode if done.returncode >= 0 else 1)
    summary = f"round checks against {revision} | " + " | ".join(outcomes)
    print(summary)
    if log:
        log.parent.mkdir(parents=True, exist_ok=True)
        if log.resolve() != log:
            raise ValueError("round check log must stay inside the active phase evidence directory")
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0) | os.O_NONBLOCK
        with os.fdopen(os.open(log, flags, 0o644), "a", encoding="utf-8") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("round check log must be a regular file with a single link")
            stream.write(summary + "\n")
    return max(codes)


def scope_violations(paths, added, allow, max_added, *, literal=False):
    """Judge both working rounds and committed candidates. Native assignments use exact paths."""
    violations = ["outside allowlist: " + p for p in sorted(paths)
                  if not (p in allow if literal else any(fnmatch.fnmatch(p, pattern) for pattern in allow))]
    if added > max_added:
        violations.append("added %d lines exceeds max-added %d" % (added, max_added))
    return violations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow", action="append", required=True)
    parser.add_argument("--max-added", type=int, required=True)
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("--ignore", action="append", default=[])
    parser.add_argument("--json", action="store_true", help="emit counts and violations for the round ledger")
    args = parser.parse_args()
    root = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    # A private trial measures the coder's scope without adding evidence to its patch.
    if not args.json:
        revision = git("rev-parse", "--verify", args.base + "^{commit}").decode().strip()
        project, commands, log = project_checks(root, revision)
        if log:
            args.ignore.append(log.relative_to(root).as_posix())

    paths, added, counts = set(), 0, {}
    # Disable rename folding so each changed path is checked independently.
    records = iter(git("-C", str(root), "diff", "--numstat", "-z", "--no-renames", args.base, "--").split(b"\0"))
    for record in records:
        if not record:
            continue
        count, _, path = record.split(b"\t", 2)
        name = os.fsdecode(path)
        paths.add(name)
        counts[name] = 0 if count == b"-" else int(count)
        added += counts[name]
    for raw in git("-C", str(root), "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
        if raw:
            path = os.fsdecode(raw)
            paths.add(path)
            counts[path] = len((root / path).read_bytes().splitlines())
            added += counts[path]
    for path in [p for p in paths if any(fnmatch.fnmatch(p, pattern) for pattern in args.ignore)]:
        paths.discard(path)
        added -= counts[path]
    violations = scope_violations(paths, added, args.allow, args.max_added)
    if args.json:
        print(json.dumps(dict(files=len(paths), added=added, violations=violations)))
        return int(bool(violations))
    if violations:
        print("\n".join(violations))
    else:
        print("ok %d files, %d added" % (len(paths), added))
    scope_code = int(bool(violations))
    return run_project_checks(project, revision, commands, log, scope_code) if commands else scope_code


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"codex_gate.py: {exc}", file=sys.stderr)
        raise SystemExit(2)
