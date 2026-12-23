#!/usr/bin/env python3
"""Install the local Git hook, or report this checkout's hook and GND readiness."""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)

import argparse
from datetime import date, datetime, timezone
import hashlib
import json
import os
import re
import runpy
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import tomllib
from urllib.parse import unquote


UNIT = Path(__file__).resolve().parents[1]
DEFAULT = Path(".devtools/commit-checks")
ORIGIN = "skills/commit-checks"
# The Python hook shipped before launcher support. Its shebang needs an eligible python3.
LEGACY_HOOK = "1c2310bf4d5c43c9afde6e976269c9fe00a4f8ae53b845b20add413aa8023049"
RUNTIME = ("hooks/pre-commit", "hooks/dvt-python", "scripts/check.py", "scripts/install.py", "scripts/reach_changes.py",
           "scripts/reach_evidence.py", "scripts/reach_evidence.orm.json", "scripts/reach_probe.py", "scripts/reach_gate.py",
           "scripts/python_contracts.py", "scripts/governed.py", "scripts/regex_review.py")


def git(root, *args, optional=False):
    result = subprocess.run(["git", "-C", root, *args], capture_output=True)
    if optional and result.returncode == 1:
        return None
    if result.returncode:
        raise ValueError(os.fsdecode(result.stderr).strip() or f"git {args[0]} exited {result.returncode}")
    return os.fsdecode(result.stdout).removesuffix("\n")


def unit_location(root):
    """The unit location and how the project acquired it."""
    if UNIT == root / ORIGIN:
        return UNIT, "source"
    receipt = root / ".devtools-receipt.json"
    if receipt.is_file():
        for name, record in json.loads(receipt.read_bytes())["files"].items():
            if Path(record.get("origin") or ".") == Path(ORIGIN, "scripts/install.py"):
                return root / Path(name).parents[1], "sync"
    config = root / ".devtools.toml"
    if config.is_file():
        for unit in tomllib.loads(config.read_text(encoding="utf-8")).get("sync", []):
            if Path(unit.get("source") or ".") == Path(ORIGIN):
                return root / unit["dest"], "sync"
    if (root / ORIGIN / "scripts/install.py").is_file():
        return root / ORIGIN, "source"
    return root / DEFAULT, "local" if (root / DEFAULT / "scripts/install.py").is_file() else ""


def gnd_rows(root, passive=False):
    checker = Path(__file__).with_name("check.py")
    result = subprocess.run([sys.executable, "-I", checker, "--doctor-gnd", "--root", root,
                             *(["--passive"] if passive else [])],
                            capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip() or result.stdout.strip() or "GND requirements could not be inspected")
    info = json.loads(result.stdout)
    revision = info.get("revision")
    if not (info["required"] or revision):
        return []
    detail = info["detail"]
    if revision:
        observed = revision["observed"] or "unknown"
        detail += (f"; revision {revision['state']} (tested {revision['tested']}, observed {observed}, "
                   f"{revision['source']})")
    return [{"name": "GND", "ok": info["ok"], "detail": detail, "fix": info.get("fix", "")}]


def delivery_sources(origin, adoption):
    sources = {Path(name): origin / name for name in RUNTIME}
    plugin = origin.parents[1]
    manifest = Path(".claude-plugin/plugin.json")
    if adoption not in {"sync", "source"} and origin.parent.name == "skills" and (plugin / manifest).is_file():
        # These are the plugin tools that the staged and range runners need in
        # the judged tree. Never copy local settings or interpreter caches.
        package = [plugin / manifest]
        for pattern in ("skills/components/scripts/*.py", "skills/components/scripts/*.orm.json", "skills/components/references/*-rules.json",
                        "skills/workflow-routing/scripts/setup.py", "skills/workflow-routing/scripts/hook_setup.py",
                        # The routed prompt hook is verified against its sibling source (issue 240).
                        "skills/workflow-routing/scripts/prompt.py",
                        "skills/process-phase/scripts/*.py", "skills/process-phase/scripts/gates.json",
                        "skills/process-phase/references/*.md", "skills/process-phase/templates/**/*.md",
                        "skills/process-phase/templates/**/*.txt"):
            package.extend(plugin.glob(pattern))
        for src in package:
            sources[Path("plugin") / src.relative_to(plugin)] = src
    return sources


def deliver(unit, adoption):
    if unit == UNIT:
        return
    sources = delivery_sources(UNIT, adoption)
    if unit.exists():
        for name, src in sources.items():
            dest = unit / name
            if dest.resolve() != dest or not dest.is_file() or dest.read_bytes() != src.read_bytes():
                raise ValueError(f"{dest} differs from the delivered file; update the unit before installing")
        return
    unit.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=unit.parent) as temp:
        staged = Path(temp) / "unit"
        for name, src in sources.items():
            (staged / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, staged / name)
        staged.rename(unit)


def readiness_target(root, target, *, reader=git, head=None):
    """Resolve the checkout, a commit target and every merge base without fetching."""
    if head is None:
        head = reader(root, "rev-parse", "--verify", "--quiet", "HEAD", optional=True)
    if head is None:
        branch = reader(root, "symbolic-ref", "--quiet", "HEAD", optional=True)
        if not branch or target not in {"HEAD", branch, branch.removeprefix("refs/"), branch.removeprefix("refs/heads/")}:
            raise ValueError("the readiness target needs a commit or the current unborn branch")
        revision, base = None, []
    else:
        revision = reader(root, "rev-parse", "--verify", "--end-of-options", target + "^{commit}")
        base = reader(root, "merge-base", "--all", revision, "HEAD").splitlines()
    return head, revision, base


def regex_readiness(top, prefix, target, head, revision):
    """Judge the supplied target independently of either local record, without writing a tree."""
    name = str(prefix / ".devtools/regex-review.json")
    policy = revision and git(top, "--literal-pathspecs", "ls-tree", "-z", revision, "--", name)
    indexed = git(top, "-c", "core.fsmonitor=false", "--literal-pathspecs", "ls-files", "-z", "--", name)
    local = indexed or (head and git(top, "--literal-pathspecs", "ls-tree", "-z", head, "--", name))
    selection = "protected" if policy else "pending" if local else "unselected"
    result = dict(target=target, commit=revision, policy=name, selection=selection, result="unknown",
                  binding="absent")
    # A checkout cannot vouch for its own replacement checker or policy reader.
    script = UNIT / "scripts/regex_review.py"
    if UNIT.is_relative_to(top) or not script.is_file():
        key = hashlib.sha256(str(prefix).encode()).hexdigest()
        for option, record in (("--git-common-dir", "selection.json"), ("--git-dir", "binding.json")):
            folder = Path(git(top, "rev-parse", "--path-format=absolute", option))
            path = folder / "devtools/regex-review" / key / record
            if policy or local or path.exists() or path.is_symlink():
                if not UNIT.is_relative_to(top):
                    raise ValueError("restore the trusted inspector's regex_review.py")
                result["binding"] = "unknown"
                return result, "use a trusted external release for --phase-readiness"
        return result, ""

    if script.resolve() != script:
        raise ValueError("restore the trusted inspector's regex_review.py")
    reader = runpy.run_path(str(script))
    if policy:
        try:
            oid = reader["regular"](reader["entries"](top, revision, name), name)
            reader["read_policy"](reader["blob"](top, oid, name))
        except ValueError as exc:
            raise ValueError(f"repair {name} on {target}: {exc}") from exc
    _, enrollment, binding = reader["locations"](top, prefix)
    if not any(reader["present"](p) for p in (enrollment, binding)):
        if not policy and not local:
            return result, ""
    else:
        try:
            selected = reader["read_record"](enrollment)
            # resolve_target checks both complete records, including the current direct ref.
            actual = reader["resolve_target"](top, prefix, head=head, tree=None)
            if actual == revision and selected["ref"] == target:
                result["binding"] = "matched"
                return result, ""
        except ValueError:
            pass
        result["binding"] = "mismatched"
    ref = target if target.startswith(("refs/heads/", "refs/remotes/")) else "REF"
    return result, ("restore the owner's fully qualified integration ref and enrollment, then run "
                    "install.py --bind-regex-target " + shlex.quote(ref))


def managed_project(unit, top):
    """Mirror the project selection in the byte-checked shell launcher."""
    if unit.parent.name == ".devtools":
        return unit.parent.parent
    return next((path for path in unit.parents if (path / ".devtools.toml").is_file()
                 or (path / ".git").exists()), top)


def dispatch_identity(root, top, existing, checker, managed, line):
    """Recognize only known control flow. A command buried in a script proves no dispatch."""
    unit = checker.parents[1]
    unknown = dict(path="unknown", sha256="unknown", reader="unknown", reader_sha256="unknown",
                   verified=False)
    if existing.resolve() != existing or not existing.is_file() or not os.access(existing, os.X_OK):
        return unknown, "missing or non-executable hook"
    expected = (UNIT / "hooks/pre-commit").read_bytes() if managed else os.fsencode("#!/bin/sh\n" + line + "\n")
    if existing.read_bytes() != expected or (managed and managed_project(unit, top) != root):
        return unknown, "unverified hook control flow or project root"
    launcher = unit / "hooks/dvt-python"
    if (launcher.resolve() != launcher or not launcher.is_file() or not os.access(launcher, os.X_OK)
            or launcher.read_bytes() != (UNIT / "hooks/dvt-python").read_bytes()):
        return unknown, "restore the executable dvt-python launcher"
    info = dict(unknown, path=str(checker), reader=str(checker.with_name("regex_review.py")))
    hashes = {"scripts/check.py": "sha256", "scripts/regex_review.py": "reader_sha256"}
    stale = []
    for name in RUNTIME:
        if name.startswith("hooks/"):
            continue
        installed = unit / name
        if installed.resolve() != installed or not installed.is_file():
            stale.append(name)
            continue
        data = installed.read_bytes()
        if name in hashes:
            info[hashes[name]] = hashlib.sha256(data).hexdigest()
        if data != (UNIT / name).read_bytes():
            stale.append(name)
    if stale:
        return info, "missing or outdated " + ", ".join(stale)
    info["verified"] = not UNIT.is_relative_to(top)
    return info, ""


def _inspector_identity(top):
    manifest = UNIT.parents[1] / ".claude-plugin/plugin.json"
    inspector = dict(path=str(UNIT / "scripts/install.py"), provider="source", version="unknown",
                     independent=not UNIT.is_relative_to(top))
    if UNIT.parent.name == "skills" and manifest.is_file():
        info = json.loads(manifest.read_bytes())
        inspector.update(provider=info["name"], version=info["version"])
    return inspector


def _inspect_dispatch(root, target, hook, *, top, existing, checker, managed, line, adoption, strict, repair):
    """Annotate the hook and return checker identity and any repair independent of hook state."""
    hook["path"] = str(existing)
    identity, issue = dispatch_identity(root, top, existing, checker, managed, line)
    hook["dispatch"] = "unknown" if identity["path"] == "unknown" else "managed" if managed else "manual"
    hook["launcher"] = ("unknown" if hook["dispatch"] == "unknown"
                        else str(checker.parents[1] / "hooks/dvt-python"))
    python = shutil.which(os.environ.get("DVT_PYTHON", "python3"))
    if not python or not Path(python).is_absolute() or Path(python).resolve().is_relative_to(top):
        identity["verified"] = False
        repair = ". ".join(filter(None, [repair, "set DVT_PYTHON to a trusted external Python 3.11+ executable"]))
    if strict and (issue or repair):
        fixes = [repair] if repair else []
        if issue:
            if managed:
                fixes.append(update_hint(root, target, adoption))
                fixes.append("restore the complete managed unit from the trusted release")
            elif not existing.exists():
                fixes.append(hook["fix"])
            else:
                fixes.append(f"prepare the trusted unit with install.py --prepare-manual and review {existing} "
                             f"for exact dispatch: #!/bin/sh\n{line}\n")
        hook.update(state="missing" if hook["state"] == "missing" else "outdated",
                    detail=issue or repair, fix=". ".join(fixes))
    return identity, repair


def _rule_evidence(root, revision, base):
    """Read reachability and configured checks from the trusted unit without running checks."""
    script = UNIT / "scripts/check.py"
    if script.resolve() != script or not script.is_file():
        raise ValueError("restore the trusted inspector's check.py")
    tool = runpy.run_path(str(script))
    status = tool["reachability_status"](root, base, working=True)
    if status["state"] == "not_enabled" and revision:
        upgrade = Path(__file__).with_name("reach_upgrade.py")
        status["inspect"] = shlex.join([sys.executable, str(upgrade), "inspect", "--project", str(root),
                                        "--target", revision])
    scripts, selected, settings, config, _, _ = tool["requirements"](root)
    index, rules = tool["INDEX"], tool["RULES"]
    index_info = dict(configured=(scripts[index].is_file() or index in selected
                                  or settings[index].get("require_search", False)),
                      installed=scripts[index].is_file())
    rules_info = dict(configured=config.get("project_rules", False),
                      installed=scripts[rules].is_file(), result="unknown")
    return dict(index=index_info, project_rules=rules_info), status


def readiness_report(root, target, hook, *, top, existing, checker, managed, line, adoption):
    """Report dispatch evidence separately from selection and actual check results."""
    head, revision, base = readiness_target(root, target)
    regex, repair = regex_readiness(top, root.relative_to(top), target, head, revision)
    inspector = _inspector_identity(top)
    strict = regex["selection"] != "unselected" or regex["binding"] != "absent"
    identity, repair = _inspect_dispatch(root, revision or target, hook, top=top, existing=existing,
                                         checker=checker, managed=managed, line=line, adoption=adoption,
                                         strict=strict, repair=repair)
    if strict and not inspector["independent"]:
        rules = {name: dict(configured="unknown", installed="unknown", result="unknown")
                 for name in ("project_rules", "index")}
        status = dict(state="unknown", detail=repair)
    else:
        rules, status = _rule_evidence(root, revision, base)
    return dict(inspector=inspector, hook=hook, checker=identity,
                checks=dict(regex_review=regex, **rules), reachability=status)


def managed_hook_readiness(hook, legacy_works):
    """Only acknowledge a known launcher or legacy hook that can dispatch its checker."""
    shipped = UNIT / "hooks/pre-commit"
    content = hook.read_bytes()
    if hashlib.sha256(content).hexdigest() == LEGACY_HOOK:
        return legacy_works
    return content == shipped.read_bytes() and os.access(hook.with_name("dvt-python"), os.X_OK)


def update_hint(root, target, adoption):
    if adoption == "sync":
        return "refresh the synced commit-checks unit with " + shlex.join(
            ["devtools-sync", "apply", "--project", str(root)])
    if adoption == "source":
        return "restore the tracked hook and executable launcher from this release"
    upgrade = UNIT / "scripts/reach_upgrade.py"
    command = [sys.executable, str(upgrade), "inspect", "--project", str(root), "--target", target]
    return "inspect the delivered-unit upgrade with " + shlex.join(command)


def report_hook(root, hook, checker, *, top, target, passive, adoption, managed, manual, conflict,
                legacy_works):
    """Report the observed hook using the doctor or phase-entry result contract."""
    active, existing, line, outdated = conflict
    installed = managed and hook.is_file() and os.access(hook, os.X_OK) and checker.is_file()
    ok = installed and (target is None or managed_hook_readiness(hook, legacy_works))
    command = [sys.executable, str(UNIT / "scripts/install.py"), "--root", str(root)]
    detail = "active" if ok else "not installed in this clone"
    fix = shlex.join(command)
    if installed and not ok:
        detail = "installed hook uses an outdated or unavailable launcher"
        fix = update_hint(root, target, adoption)
    if active is not None:
        detail = "manual invocation present" if manual else f"existing Git hooks at {active}"
        if checker.is_file():
            fix = (f"replace the old invocation in {existing} with: {line}" if outdated
                   else f"add to {existing}: {line}")
    if ok or manual:
        fix = ""
    if target is not None:
        state = "managed" if ok else "manual" if manual else "outdated" if installed else "missing"
        hook_info = dict(state=state, detail=detail, fix=fix)
        report = readiness_report(root, target, hook_info, top=top, existing=existing, checker=checker,
                                  managed=managed, line=line, adoption=adoption)
        print(json.dumps(report))
        return int(report["hook"]["state"] not in ("managed", "manual"))
    rows = [{"name": "commit hook", "ok": ok or manual, "detail": detail, "fix": fix}] if adoption else []
    print(json.dumps(rows + gnd_rows(root, passive)))
    return 0


def manual_lines(root, top, checker, hooks):
    tail = [str(checker.relative_to(top)), "--root", str(root.relative_to(top)), "--staged"]
    launcher = hooks / "dvt-python"
    launcher_path = "./" + launcher.relative_to(top).as_posix()
    line = shlex.join([launcher_path, *tail]) + " || exit $?"
    legacy_line = shlex.join(["python3", *tail]) + " || exit $?"
    return line, legacy_line


def install(root, *, doctor=False, passive=False, after_sync=False, prepare_manual=False, target=None):
    top = Path(git(root, "rev-parse", "--show-toplevel")).resolve()
    unit, adoption = unit_location(root)
    if unit.resolve() != unit or not unit.is_relative_to(root) or unit == root:
        raise ValueError("the commit-checks unit must be a directory inside the project without symbolic links")
    hooks = unit / "hooks"
    active = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "hooks"))
    configured = git(root, "config", "--get", "core.hooksPath", optional=True)
    uses_unit = configured is not None and active.resolve() == hooks
    hook = hooks / "pre-commit"
    checker = unit / "scripts/check.py"
    launcher = hooks / "dvt-python"
    line, legacy_line = manual_lines(root, top, checker, hooks)
    existing = active / "pre-commit"
    conflict = not uses_unit and (configured is not None or (active.is_dir() and any(
        not h.name.endswith(".sample") and h.is_file() and os.access(h, os.X_OK) for h in active.iterdir())))
    body = b""
    if (conflict or target is not None) and existing.is_file() and not existing.is_symlink() and os.access(existing, os.X_OK):
        body = existing.read_bytes()
    lines = body.splitlines()
    has_legacy = conflict and checker.is_file() and os.fsencode(legacy_line) in lines
    legacy_works = False
    if has_legacy or (uses_unit and hashlib.sha256(body).hexdigest() == LEGACY_HOOK):
        python = shutil.which("python3")
        if python and not Path(python).resolve().is_relative_to(top):
            legacy_works = subprocess.run([python, "-I", "-c", "import sys; sys.exit(sys.version_info < (3, 11))"],
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10).returncode == 0
    outdated = has_legacy and not legacy_works
    manual = conflict and checker.is_file() and not outdated and (
        (os.fsencode(line) in lines and os.access(launcher, os.X_OK)) or has_legacy)
    if doctor or target is not None:
        details = (active if conflict else None, existing, line, outdated)
        return report_hook(root, hook, checker, top=top, target=target, passive=passive, adoption=adoption,
                           managed=uses_unit, manual=manual, conflict=details, legacy_works=legacy_works)
    if prepare_manual:
        deliver(unit, adoption)
        print(line)
        return 0
    if conflict:
        if manual:
            print(f"The manual invocation is present in {existing}")
        else:
            if not checker.is_file():
                print("Prepare the checker first: " + shlex.join([sys.executable, str(UNIT / "scripts/install.py"),
                      "--root", str(root), "--prepare-manual"]))
            if outdated:
                print(f"Replace the old Python invocation in {existing}:")
            else:
                print(f"Existing Git hooks at {active}. Add this line to your pre-commit hook:")
            print(line)
        if not manual and not after_sync:
            return 1
    else:
        deliver(unit, adoption)
        if not hook.is_file() or not os.access(hook, os.X_OK):
            raise ValueError(f"{hook} is missing or is not executable")
        if not uses_unit:
            git(top, "config", "--local", "core.hooksPath", hooks.relative_to(top).as_posix())
        print(f"Git commit checks installed at {hooks.relative_to(top)}")
    for row in gnd_rows(root):
        print(f"GND: {row['detail']}" + ("" if row["ok"] else f" — {row['fix']}"))
    return 0


# The public report contains only the observations below. Paths, command
# strings, configuration and Git diagnostics stay in the private context.
ACTIONS = {
    "index": ("inspect_index", "Run components Build or Update and verify the complete catalog before workflow entry."),
    "graph": ("inspect_graph", "Review graph generation in the components skill."),
    "ownership": ("review_policy", "Review the owner's policy mode and expiry."),
    "hook": ("install_hook", "Check the effective core.hooksPath and confirm the intended local binding before changing the hook."),
    "project_rules": ("review_rules", "Review the project rules setting and its reader."),
    "reachability": ("inspect_reach", "RELEASE/bin/dvt-python RELEASE/skills/commit-checks/scripts/reach_upgrade.py inspect --project PROJECT --target REF"),
    "capture": ("review_capture", "Review effective handlers and trust before changing any producer."),
    "attribution": ("inspect_coders", "Inspect the coders delivery and counted scope."),
    "comparison": ("review_trials", "Review the trial selection, limits and consent."),
}
CAPTURE_GUIDANCE = {
    "stale_reference": "Replace both paths with the selected observer and review client trust.",
    "observer_missing": "Inspect or repair the selected observer delivery.",
    "handlers_disabled": "Capture is off. Preserve the client's choice.",
}
MISSING = ("missing", "absent", "undecided")
PARTIAL = ("broken", "partial", "selected")
UNREAD = ("unknown", "unread", "undecided")
UNKNOWN = ("unknown", "unsupported", "undecided")
UNSUPPORTED_COMMAND = object()


def feature_git(root, *args, optional=False):
    """Run plumbing with no ambient repository selection, helpers, fetch or locks."""
    env = dict(PATH=os.environ.get("PATH", os.defpath), GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CONFIG_NOSYSTEM="1", GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1")
    cmd = ["git", "--no-pager", "--literal-pathspecs", "-c", "core.fsmonitor=false",
           "-c", "credential.helper=", "-C", root, *args]
    result = subprocess.run(cmd, env=env, capture_output=True, timeout=10)
    if optional and result.returncode == 1:
        return None
    if result.returncode:
        raise ValueError("invalid Git input")
    return result.stdout


def git_text(root, *args, optional=False):
    raw = feature_git(root, *args, optional=optional)
    return os.fsdecode(raw).removesuffix("\n") if raw is not None else None


def unique_fields(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate input field")
    return value


def tracked_document(root, head, name):
    entry = feature_git(root, "ls-tree", head, "--", name) if head else b""
    if not entry:
        return None
    if not entry.startswith((b"100644 blob ", b"100755 blob ")):
        raise ValueError("invalid tracked file")
    blob = entry.split(b"\t", 1)[0].split()[2]
    raw = feature_git(root, "cat-file", "blob", blob)
    document = json.loads(raw, object_pairs_hook=unique_fields)
    if not isinstance(document, dict):
        raise ValueError("invalid tracked document")
    return document, hashlib.sha256(raw).hexdigest()


def referenced_pages(catalog):
    """Read local Markdown module links, ignoring examples in code spans."""
    prose = re.sub(r"(`+).*?\1", "", catalog, flags=re.S)
    for link in re.finditer(r"\[[^\]\n]*\]\(\s*<?([^\s)>]+)", prose):
        destination = link[1].split("#", 1)[0].split("?", 1)[0]
        if not destination.startswith(("modules/", "./modules/")):
            continue
        name = unquote(destination, errors="strict")
        if ".." in Path(name).parts or "\\" in name or "\0" in name:
            raise ValueError("unsafe module link")
        if name.endswith(".md"):
            yield name


def module_pages(root, context, catalog):
    """Mirror components_index.module_inventory groups using filenames alone."""
    settings = context["index_settings"]
    package = settings.get("package_dir", "src")
    extras = settings.get("extra_source_dirs", [])
    if not isinstance(extras, list):
        raise ValueError("invalid extra source directories")
    pages = set(referenced_pages(catalog))
    private = {".claude", ".codex"}
    complete = True

    def unavailable(error):
        nonlocal complete
        complete = False

    for directory in [package, *extras]:
        if (not isinstance(directory, str) or not directory or Path(directory).is_absolute()
                or {"..", ".git"}.intersection(Path(directory).parts)):
            raise ValueError("invalid source directory")
        if private.intersection(Path(directory).parts):
            complete = False
            continue
        try:
            source = root if directory == "." else context["path"](root, directory, directory=True)
            if not source.is_dir():
                continue
            # A validated public skill link may point at a client skill tree.
            # Authority to locate a script does not extend to walking that tree.
            if private.intersection(source.resolve().relative_to(root).parts):
                complete = False
                continue
        except OSError:
            complete = False
            continue
        for parent, dirs, files in os.walk(source, onerror=unavailable):
            if private.intersection(dirs):
                complete = False
            dirs[:] = [d for d in dirs if d not in private and d not in (".git", "tests", "fixtures", "__pycache__")
                       and not d.startswith("fake_")]
            if not any(f.endswith(".py") and not f.startswith("fake_") for f in files):
                continue
            parts = Path(parent).relative_to(source).parts
            group = (parts[0] if parts else "_root") if directory == package else directory
            pages.add(f"modules/{group}.md")
    return pages, complete


def component_pages(root, context):
    path = context["path"]
    docs = path(root, context["index_settings"].get("docs_dir", "docs/components"), directory=True)
    intent = "selected" if context["index_selected"] else "undecided"
    catalog = path(docs, "COMPONENTS.md")
    graph = path(docs, "graph.md")
    graph_result = ("configured", "graph", intent) if graph.is_file() and graph.read_bytes().strip() else (
        "missing", "absent", intent)
    text = catalog.read_text(encoding="utf-8") if catalog.is_file() else ""
    names, complete = module_pages(root, context, text)
    pages = [path(docs, name) for name in names]
    if not context["index"].is_file():
        index = PARTIAL if intent == "selected" else MISSING
    elif not text.strip():
        index = ("missing", "absent", intent)
    elif not all(page.is_file() and page.read_bytes().strip() for page in pages):
        index = ("broken", "partial", intent)
    elif not complete:
        index = ("unknown", "unread", intent)
    else:
        index = ("configured", "pages", intent)
    return index, graph_result


def ownership_setup(root, head, today):
    tracked = tracked_document(root, head, ".devtools/ontology-policy.json")
    if not tracked:
        return MISSING
    policy, _ = tracked
    kind = policy.get("format")
    legacy = kind == "devtools-ontology-admission/1"
    required = ("repository",) if legacy else ("repository", "owner", "reason")
    if not all(isinstance(policy.get(key), str) and policy[key].strip() for key in required):
        raise ValueError("invalid ownership metadata")
    if kind == "devtools-ontology-policy/2":
        # A bad scope cannot supply a valid disabled choice. Check its shape
        # without starting admission or looking up any named evidence.
        for field in ("sources", "reviews"):
            if not isinstance(policy.get(field, []), list):
                raise ValueError("invalid ownership scope")
        for field in ("exclusions", "manual_sources", "authors", "reviewers"):
            if not isinstance(policy.get(field, {}), dict):
                raise ValueError("invalid ownership settings")
        paths = [*policy.get("sources", []), *policy.get("exclusions", {}), *policy.get("manual_sources", {})]
        if "mappings" in policy:
            paths.append(policy["mappings"])
        for review in policy.get("reviews", []):
            paths.append(review["record"])
            if "signature" in review:
                paths.append(review["signature"])
        if any(not isinstance(p, str) or not p.strip() or Path(p).is_absolute()
               or ".." in Path(p).parts or "\x00" in p for p in paths):
            raise ValueError("invalid ownership path")
        mode = policy.get("mode")
        if mode not in ("required", "advisory", "disabled") or "valid_until" in policy:
            raise ValueError("invalid ownership mode")
        if mode == "disabled":
            return "declined", mode, "declined"
    elif legacy or kind == "devtools-ontology-grace/1":
        mode = "legacy" if legacy else "grace"
        if not legacy or "valid_until" in policy:
            expiry = date.fromisoformat(policy["valid_until"])
            if expiry.isoformat() != policy["valid_until"]:
                raise ValueError("invalid ownership expiry")
            if expiry < today:
                return "broken", "expired", "selected"
    else:
        raise ValueError("invalid ownership format")
    return "configured", mode, "selected"


def hook_setup(root, context):
    path = context["path"]
    unit, adoption = unit_location(root)
    if context["unit"] != DEFAULT and (not adoption or adoption == "sync"):
        unit, adoption = root / context["unit"], "sync"
    intent = "selected" if adoption else "undecided"
    checker = path(root, unit.relative_to(root) / "scripts/check.py")
    launcher = path(root, unit.relative_to(root) / "hooks/dvt-python")
    configured = git_text(root, "config", "--get", "core.hooksPath", optional=True)
    common, active = context["hook_paths"]
    managed = configured is not None and active == unit / "hooks"
    if configured is None or active.is_relative_to(common):
        # Validate any explicit metadata-relative binding under Git's own
        # directory. Never make arbitrary .git components legal project paths.
        relative = "hooks" if configured is None else active.relative_to(common)
        folder = path(common, relative, directory=True)
        hook = folder / "pre-commit"
        # With global and system configuration deliberately excluded, an implicit
        # default hook cannot prove which directory Git will actually use.
        if hook.is_symlink() or (configured is None and hook.exists()):
            return "unknown", "unsupported", intent
        hook = path(folder, "pre-commit")
    elif active.is_relative_to(root) and ".." not in active.parts:
        folder = root if active == root else path(root, active.relative_to(root), directory=True)
        if not managed and (folder / "pre-commit").is_symlink():
            return "unknown", "unsupported", intent
        hook = path(folder, "pre-commit")
    else:
        return "unknown", "unsupported", intent
    if not hook.is_file():
        if configured and not managed:
            return "unknown", "unsupported", intent
        return ("broken", "partial", intent) if managed else ("missing", "absent", intent)
    body = hook.read_bytes()
    line, _ = manual_lines(root, root, checker, unit / "hooks")
    if managed:
        if body != (UNIT / "hooks/pre-commit").read_bytes():
            return "unknown", "unsupported", intent
    elif os.fsencode(line) not in body.splitlines():
        return "unknown", "unsupported", intent
    if (not os.access(hook, os.X_OK) or not checker.is_file() or not os.access(launcher, os.X_OK)
            or launcher.read_bytes() != (UNIT / "hooks/dvt-python").read_bytes()
            or managed and not managed_hook_readiness(hook, False)):
        return "broken", "partial", intent
    return "configured", "managed" if managed else "manual", intent


def reach_setup(root, context):
    status = context["reachability_status"]
    # Validate the working file independently even if a protected base wins.
    working = status(root, [], working=True)
    protected = [status(root, [base], reader=feature_git) for base in context["bases"]]
    if any(item["state"] == "enabled" for item in protected):
        return ("configured" if working["state"] == "enabled" else "broken"), "base", "selected"
    if working["state"] == "enabled":
        return "configured", "checkout", "selected"
    if working["state"] == "declined":
        return "declined", "choice", "declined"
    return MISSING


def capture_words(command, delivery_root):
    """Match the quoted home prefix lexically, only for a selected plugin under this home."""
    words = shlex.split(command)
    if "$" not in command or not delivery_root:
        return words
    home = Path(os.environ.get("HOME", ""))
    if (not home.is_absolute() or home == home.parent or ".." in home.parts
            or not delivery_root.is_relative_to(home) or re.search(r"[\\\r\n]", command)):
        return []
    # POSIX splitting alone loses the distinction between literal and double-quoted dollars.
    raw = shlex.split(command, posix=False)
    if len(raw) != len(words):
        return []
    opaque_observer = False
    for i, (token, word) in enumerate(zip(raw, words)):
        if "$" not in word:
            continue
        path_argument = i > 0 and (words[i - 1] in ("--journal", "--trace-root")
                                   or words[i + 1:i + 2] == ["hook"])
        if not path_argument or token != f'"{word}"' or not word.startswith("$HOME/"):
            # Leave opaque expressions for capture_command to classify. Do
            # not expand shell variables or interpret single-quoted dollars.
            if i > 0 and words[i + 1:i + 2] == ["hook"]:
                opaque_observer = True
                continue
            if path_argument and not opaque_observer and token in (word, f'"{word}"') and word.startswith("$"):
                continue
            return []
        suffix = word.removeprefix("$HOME/")
        if not suffix or "$" in suffix or Path(suffix).is_absolute() or ".." in Path(suffix).parts:
            return []
        words[i] = str(home / suffix)
    return words


def capture_command(handler, harness, *, effective, delivery_root=None):
    """Parse literal lifecycle arguments. Never resolve or open a command-supplied path."""
    if not isinstance(handler, dict) or type(handler.get("enabled", True)) is not bool:
        raise ValueError("invalid capture declaration")
    if effective and "observer" in handler:
        if not all(isinstance(handler.get(key), str) and Path(handler[key]).is_absolute()
                   for key in ("observer", "journal", "trace_root")):
            raise ValueError("invalid resolved observer")
        return Path(handler["observer"]), handler["journal"], handler["trace_root"], handler["enabled"]
    if handler.get("type", "command") != "command":
        return None
    command = handler.get("command", "")
    if not isinstance(command, str):
        raise ValueError("invalid handler command")
    if "usage_capture.py" not in command:
        return None
    # shlex would otherwise turn a command boundary into ordinary whitespace.
    if "\n" in command.strip() or "\r" in command.strip():
        return UNSUPPORTED_COMMAND
    try:
        words = capture_words(command, delivery_root)
    except ValueError:  # Not a simple shell word list.
        return UNSUPPORTED_COMMAND
    if not words:
        return ()
    if (not Path(words[0]).is_absolute()
            or not re.fullmatch(r"python(?:3(?:\.[0-9]+)?)?", Path(words[0]).name)
            or any(re.search(r"[\x00\r\n$\x60;|&<>*?\[\]]", word) for word in words)):
        return UNSUPPORTED_COMMAND
    args = words[1:]
    stable = args[:4] == ["-E", "-s", "-S", "-B"]
    if stable:
        args = args[4:]
        if (harness != "codex" or command != shlex.join(words) or len(args) != 8
                or args[2:5] != ["--harness", "codex", "--journal"] or args[6] != "--trace-root"):
            return UNSUPPORTED_COMMAND
    else:
        while args and args[0] in ("-I", "-B", "-u"):
            args.pop(0)
    if len(args) < 2 or args[1] != "hook" or not Path(args[0]).is_absolute():
        return UNSUPPORTED_COMMAND
    flags = {}
    options = iter(args[2:])
    for option in options:
        key, equals, value = option.partition("=")
        if key not in ("--harness", "--trace-root", "--journal"):
            return UNSUPPORTED_COMMAND
        if key in flags:
            return ()
        flags[key] = value if equals else next(options, "")
    if flags.get("--harness") != harness:
        return ()
    if any(v.startswith("~") for k, v in flags.items() if k != "--harness"):
        return UNSUPPORTED_COMMAND
    if any(not Path(v).is_absolute() or ".." in Path(v).parts for k, v in flags.items() if k != "--harness"):
        return ()
    parsed = (Path(args[0]), flags.get("--journal"), flags.get("--trace-root"), handler.get("enabled", True))
    return (*parsed, command) if stable else parsed


def stale_observer(target, context):
    delivery = context["delivery_root"]
    if (not delivery or delivery.name != context["delivery_version"]
            or delivery.parent.name != context["provider"] or not target.is_relative_to(delivery.parent)):
        return False
    parts = target.relative_to(delivery.parent).parts
    if (len(parts) != 5 or parts[1:] != ("skills", "coders", "scripts", "usage_capture.py")
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", parts[0])):
        return False
    return tuple(map(int, parts[0].split("."))) < tuple(map(int, delivery.name.split(".")))


def capture_setup(root, context, inspect_local):
    if not inspect_local:
        return UNREAD
    harness = context["harness"]
    effective = context["effective_hooks"]
    disabled = False
    linked = harness == "codex" and (root / ".git").is_file()
    if effective is not None:
        if (not isinstance(effective, dict) or type(effective.get("version")) is not int
                or effective["version"] != 1 or not isinstance(effective.get("hooks"), dict)
                or not isinstance(effective.get("session"), str) or not effective["session"].strip()):
            raise ValueError("invalid effective hooks")
        if (effective.get("checkout") != str(root) or effective.get("harness") != harness
                or effective.get("fresh", True) is not True):
            return UNREAD
        sources = [effective["hooks"]]
    else:
        names = (".codex/hooks.json",) if harness == "codex" else (
            ".claude/settings.json", ".claude/settings.local.json")
        sources = []
        for name in names:
            settings = context["read_object"](context["path"](root, name, local=True))
            if harness == "claude" and "disableAllHooks" in settings:
                disabled = settings["disableAllHooks"]
                if type(disabled) is not bool:
                    raise ValueError("invalid hook setting")
            sources.append(settings.get("hooks", {}))
    pair = []
    other = False
    for event in ("UserPromptSubmit", "Stop"):
        handlers = []
        for hooks in sources:
            groups = hooks.get(event, [])
            if not isinstance(groups, list):
                raise ValueError("invalid hook list")
            if effective is not None:
                handlers.extend(groups)
            else:
                for group in groups:
                    if not isinstance(group["hooks"], list):
                        raise ValueError("invalid handler list")
                    handlers.extend(group["hooks"])
        definitions = [capture_command(handler, harness, effective=effective is not None,
                                       delivery_root=context["delivery_root"]) for handler in handlers]
        other |= None in definitions
        pair.append([value for value in definitions if value is not None])
    if linked and (effective is None or not effective["hooks"]):
        return "unknown", "unread", "selected" if any(pair) else "undecided"
    if not any(pair):
        return UNKNOWN if other else MISSING
    if any(len(event) != 1 for event in pair):
        return PARTIAL
    if any(event[0] is UNSUPPORTED_COMMAND for event in pair):
        return "unknown", "unsupported", "selected"
    if pair[0] != pair[1] or not pair[0][0]:
        return PARTIAL
    target, _, _, enabled, *stable = pair[0][0]
    if disabled or not enabled:
        return "broken", "handlers_disabled", "selected"
    observer = context["observer"]
    if observer is None:
        if context["delivery"] == "sync":
            return PARTIAL
        return "unknown", "unread", "selected"
    if stable:
        provider = context["provider"]
        home = Path.home()
        codex = home / ".codex"
        if (context["delivery"] != "plugin" or provider not in ("dvtm", "dvtp")
                or not context["delivery_version"] or Path(os.environ.get("CODEX_HOME", codex)) != codex):
            return "unknown", "unsupported", "selected"
        scripts = Path("skills/coders/scripts/usage_capture.py")
        cache = codex / "plugins/cache/dvt" / provider / context["delivery_version"]
        launcher = home / ".local/share/dev-tools/codex-hooks" / provider / scripts
        if context["delivery_root"] != cache or observer != cache / scripts or target != launcher:
            return "unknown", "unsupported", "selected"
        # Only inspect the known installer location, never a path from a command.
        if any(path.is_symlink() for path in (launcher, *launcher.parents)) or not launcher.is_file():
            return "broken", "observer_missing", "selected"
    elif target != observer:
        evidence = "stale_reference" if stale_observer(target, context) else "unsupported"
        return "unknown", evidence, "selected"
    if not observer.is_file():
        return ("broken", "observer_missing", "selected") if context["delivery"] == "plugin" else PARTIAL
    return "configured", "handlers", "selected"


def attribution_setup(context):
    settings = context["coder_settings"]
    for field in ("tools", "exclude"):
        values = settings.get(field, [])
        if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values):
            raise ValueError("invalid coder scope")
    intent = "selected" if settings else "undecided"
    if context["delivery"] == "plugin" and not context["delivery_root"]:
        return "unknown", "unread", intent
    coder = context["coder"]
    if not coder or not coder.is_file():
        return PARTIAL if settings else MISSING
    return "configured", "tooling", intent


def local_trials(root, context, inspect_local):
    if not inspect_local:
        return UNREAD

    def config(key, default):
        name = context["pool_settings"].get(key, default)
        if Path(name).parts[:1] in ((".codex",), (".claude",)):
            raise ValueError("invalid trial settings path")
        path = context["path"](root, name, local=True)
        if key == "local_config" and path.is_file() and feature_git(root, "ls-files", "-z", "--", name):
            raise ValueError("tracked local trial settings")
        return tomllib.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

    team = config("team_config", ".devtools/coders.toml")
    local = config("local_config", ".devtools/coders.local.toml")
    if "trials" not in local:
        return MISSING
    trials = local["trials"]
    roles = team.get("roles", {}) | local.get("roles", {})
    implementer = roles.get("implementer")
    choices = roles.get("coders", [implementer] if implementer else ["codex"])
    secondary, primary = trials.get("coders", []), trials.get("primaries", ["codex"])
    if (trials.keys() - {"coders", "primaries", "every", "max_runs_per_phase"}
            or any(type(trials.get(k, 0)) is not int or trials.get(k, 0) < 0 for k in ("every", "max_runs_per_phase"))):
        raise ValueError("invalid trial settings")
    # coder_pool.resolve drops unknown role candidates. Its trial policy is strict.
    tools = ("claude", "codex", "agy", "qwen", "kimi")
    if not isinstance(choices, list) or not all(isinstance(c, str) for c in choices):
        raise ValueError("invalid coder pool")
    choices = [c for c in choices if c.partition("/")[0] in tools]
    for names in (choices, secondary, primary):
        if not isinstance(names, list):
            raise ValueError("invalid trial coders")
        for name in names:
            tool, slash, model = name.partition("/")
            if tool not in tools or slash and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]*", model):
                raise ValueError("invalid trial coder")
    if context["delivery"] == "plugin" and not context["delivery_root"]:
        return "unknown", "unread", "selected"
    if (not context["pool"] or not context["pool"].is_file() or not trials.get("max_runs_per_phase", 3)
            or not secondary or not any(c in primary or c.partition("/")[0] in primary for c in choices)):
        return PARTIAL
    return "configured", "trials", "selected"


def milestone_trials(root, context):
    """Only a unique committed active phase can supply a matched trial."""
    head = context["head"]
    if not head:
        return UNKNOWN
    folder = context["path"](root, context["planning"], directory=True).relative_to(root) / "milestones"
    names = set(os.fsdecode(feature_git(root, "ls-tree", "-rz", "--name-only", head, "--", str(folder))).split("\0"))
    pattern = re.escape(str(folder)) + r"/([a-zA-Z0-9_.-]+)/notes/(phase-[0-9]+[a-z]?)-progress\.json"
    active = []
    for name in names:
        match = re.fullmatch(pattern, name)
        if not match:
            continue
        milestone, phase = match.groups()
        home = folder / milestone
        if any(re.fullmatch(re.escape(str(home)) + rf"/[0-9]+-({phase}|close)\.md", n) for n in names):
            continue
        progress, _ = tracked_document(root, head, name)
        if progress.get("action") not in ("start", "resume", "amend"):
            continue
        approval = tracked_document(root, head, str(home / "notes" / f"{phase}-approval.json"))
        if not approval or approval[1] != progress.get("approval_sha256"):
            return UNKNOWN
        unit = dict(milestone=milestone, phase=phase, planning_dir=context["planning"])
        if not all(progress.get(k) == approval[0].get(k) == v for k, v in unit.items()):
            return UNKNOWN
        active.append(approval[0])
    if len(active) != 1:
        return UNKNOWN
    found = False
    identifiers = set()
    for wave in active[0].get("execution", {}).get("waves", []):
        primaries = {}
        for track in wave:
            if (not isinstance(track["id"], str) or not track["id"] or track["id"] in identifiers
                    or type(track["max_added"]) is not int or track["max_added"] < 1
                    or not isinstance(track["coder"], str) or not track["coder"]
                    or not all(isinstance(track[key], list) and track[key] and
                               all(isinstance(item, str) and item for item in track[key])
                               for key in ("paths", "requirements"))):
                raise ValueError("invalid trial track")
            identifiers.add(track["id"])
            if "trial_of" not in track:
                primaries[track["id"]] = track
                continue
            primary = primaries.get(track["trial_of"])
            if (not primary or primary["coder"] == track["coder"]
                    or not all(track[k] and primary[k] == track[k] for k in ("requirements", "paths", "max_added"))):
                return PARTIAL
            found = True
    return ("configured", "track", "selected") if found else MISSING


def feature_rows(root: Path, *, context: dict, inspect_local: bool) -> list[dict]:
    if context["delivery"] == "disabled":
        observations = [("inapplicable", "choice", "declined")] * len(ACTIONS)
    else:
        rules = context["config"].get("project_rules")
        if rules is None:
            project_rules = MISSING
        elif not rules:
            project_rules = ("missing", "choice", "declined")
        else:
            project_rules = ("configured", "rules", "selected") if context["rules"].is_file() else PARTIAL
        workflow = context["workflow"]
        comparison = UNKNOWN
        if workflow == "phase":
            comparison = local_trials(root, context, inspect_local)
        elif workflow == "milestone":
            comparison = milestone_trials(root, context)
        observations = [
            *component_pages(root, context), ownership_setup(root, context["head"], context["today"]),
            hook_setup(root, context), project_rules, reach_setup(root, context),
            capture_setup(root, context, inspect_local), attribution_setup(context), comparison,
        ]
    return [dict(feature=name, intent=intent, setup=setup, verification="unverified", evidence=evidence,
                 action=ACTIONS[name][0] if setup in ("missing", "broken", "unknown") else None)
            for name, (setup, evidence, intent) in zip(ACTIONS, observations, strict=True)]


class FeatureError(ValueError):
    """Only fixed, non-consumer diagnostics may cross the CLI boundary."""


def feature_report(root: Path, *, target: str, harness: str, effective_hooks: dict | None = None,
                   inspect_local: bool = False, delivery_root: Path | None = None,
                   setup_route: dict | None = None) -> dict:
    root = root.resolve()
    if not isinstance(target, str) or not target.strip() or (root / ".git").is_symlink():
        raise FeatureError("invalid project or target")
    if effective_hooks is not None and not inspect_local:
        raise FeatureError("effective hooks require local inspection")
    try:
        # Require three unambiguous absolute paths from this invocation of Git.
        query = ("rev-parse", "--path-format=absolute", "--show-toplevel", "--git-common-dir",
                 "--git-path", "hooks")
        paths = git_text(root, *query, "--verify", "--quiet", "HEAD", optional=True)
        head = None
        if paths is None:  # Unborn branch. Keep the existing symbolic-ref check.
            paths = git_text(root, *query)
        else:
            paths, head = paths.rsplit("\n", 1)
            if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", head):
                raise ValueError
        top, common, active = map(Path, paths.split("\n"))
        if (not root.is_dir() or not top.is_absolute() or top.resolve() != root
                or not common.is_absolute() or not active.is_absolute()):
            raise ValueError
    except (OSError, ValueError) as exc:
        raise FeatureError("invalid project root") from exc
    try:
        head, revision, bases = readiness_target(root, target, reader=git_text, head=head)
    except ValueError as exc:
        raise FeatureError("invalid target or checkout revision") from exc
    script = UNIT / "scripts/check.py"
    if script.resolve() != script or not script.is_file():
        raise FeatureError("invalid inspector path")
    checker = runpy.run_path(str(script))
    context = checker["feature_context"](root, harness=harness, inspect_local=inspect_local,
                                         delivery_root=delivery_root, setup_route=setup_route)
    today = datetime.now(timezone.utc).date()
    context.update(head=head, bases=bases, today=today, path=checker["project_path"],
                   read_object=checker["read_object"], reachability_status=checker["reachability_status"],
                   effective_hooks=effective_hooks, hook_paths=(common, active))
    manifest = UNIT.parents[1] / ".claude-plugin/plugin.json"
    version = None
    if UNIT.parent.name == "skills" and manifest.is_file():
        if manifest.resolve() != manifest:
            raise FeatureError("invalid inspector manifest path")
        version = checker["read_object"](manifest)["version"]
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
            raise FeatureError("invalid inspector manifest")
    return dict(version=1, as_of=today.isoformat(), harness=harness, workflow=context["workflow"],
                delivery="mixed" if context.get("mixed") else context["delivery"],
                provider=context["provider"], inspector_version=version,
                delivery_version=context["delivery_version"], head=head, target=revision, action=context["action"],
                features=feature_rows(root, context=context, inspect_local=inspect_local))


def feature_exit(report: dict) -> int:
    return int(bool(report["action"]) or any(row["setup"] in ("missing", "broken", "unknown")
                                             for row in report["features"]))


def print_features(report: dict, *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report))
        return
    print("  ".join(f"{key}={report[key] or '-'}" for key in (
        "as_of", "harness", "workflow", "delivery", "provider", "inspector_version", "delivery_version")))
    print("Local setup only. Execution, freshness and PR enforcement are unverified. "
          "Component pages show presence. Run workflow-check to verify the catalog before entry.")
    print("feature        intent     setup         verification  evidence           action")
    guidance = []
    if report["action"]:
        guidance.append("select_workflow  Review client delivery and workflow selection with a complete release.")
    for row in report["features"]:
        name, action = row["feature"], row["action"]
        print(f"{name:14} {row['intent']:10} {row['setup']:13} {row['verification']:13} "
              f"{row['evidence']:18} {action or '-'}")
        if action:
            text = ACTIONS[name][1]
            if name == "hook" and row["setup"] == "missing":
                text = "RELEASE/bin/dvt-python RELEASE/skills/commit-checks/scripts/install.py --root PROJECT"
            if name == "capture":
                text = CAPTURE_GUIDANCE.get(row["evidence"], text)
            guidance.append(f"{action}  {text}")
    for line in guidance:
        print(line)


def feature_cli(args):
    try:
        if not args.doctor:
            raise FeatureError("--features requires --doctor")
        if not args.target or not args.target.strip() or not args.harness or len(args.harness) != 1:
            raise FeatureError("--features requires --target and one --harness")
        if not args.inspect_local and (args.delivery_root is not None or args.effective_hooks_stdin):
            raise FeatureError("delivery and effective hooks require --inspect-local")
        effective = None
        if args.effective_hooks_stdin:
            effective = json.load(sys.stdin, object_pairs_hook=unique_fields)
            if not isinstance(effective, dict):
                raise FeatureError("invalid effective hooks")
        report = feature_report(args.root, target=args.target, harness=args.harness[0],
                                inspect_local=args.inspect_local, delivery_root=args.delivery_root,
                                effective_hooks=effective)
    except FeatureError as exc:
        error = str(exc)
    except json.JSONDecodeError:
        error = "invalid JSON input"
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, RuntimeError,
            OverflowError, subprocess.TimeoutExpired):
        error = "invalid feature input or unsafe path"
    else:
        print_features(report, as_json=args.json)
        return feature_exit(report)
    print("commit checks:", error, file=sys.stderr)
    return 2


def main():
    feature_options = {"--features", "--json", "--harness", "--delivery-root", "--inspect-local",
                       "--effective-hooks-stdin"}
    # Reserve existing abbreviations before the new options can shadow them.
    legacy = {"--d": "--doctor", "--h": "--help"}
    argv = sys.argv[1:]
    prefixes = {arg.partition("=")[0] for arg in argv if arg.startswith("--") and arg not in legacy}
    features = any(option.startswith(prefix) for prefix in prefixes for option in feature_options)
    if not features:
        argv = [legacy.get(arg, arg) for arg in argv]
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=not features)
    if features:
        # argparse's ordinary errors can include raw options and their values.
        parser.error = lambda message: parser.exit(2, "commit checks: invalid feature arguments\n")
    parser.add_argument("--features", action="store_true", help="report passive setup with --doctor")
    parser.add_argument("--harness", action="append", choices=("codex", "claude"))
    parser.add_argument("--inspect-local", action="store_true", help="allow project-local client and trial reads")
    parser.add_argument("--delivery-root", type=Path, help="authorized absolute plugin directory")
    parser.add_argument("--effective-hooks-stdin", action="store_true", help="read trusted effective hooks as JSON")
    parser.add_argument("--json", action="store_true", help="render the feature report as JSON")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--bind-regex-target", metavar="REF", help="pin the owner-selected integration ref for this worktree")
    mode.add_argument("--after-sync", action="store_true", help="report existing hooks without failing the sync")
    mode.add_argument("--prepare-manual", action="store_true", help="deliver the checker without changing Git configuration")
    mode.add_argument("--doctor", action="store_true", help="inspect without installing and print JSON rows")
    mode.add_argument("--phase-readiness", action="store_true", help="report effective phase checks as JSON")
    parser.add_argument("--target", help="target Git ref for --phase-readiness or --features")
    parser.add_argument("--passive", action="store_true", help="inspect without starting a custom GND command")
    args = parser.parse_args(argv)
    if args.features:
        return feature_cli(args)
    if args.harness or args.inspect_local or args.delivery_root or args.effective_hooks_stdin or args.json:
        parser.error("feature options require --features")
    if bool(args.target) != args.phase_readiness:
        parser.error("--phase-readiness requires --target REF")
    try:
        if args.bind_regex_target is not None:
            if args.passive or args.target is not None:
                parser.error("--bind-regex-target takes only --root and a fully qualified ref")
            root = args.root.resolve(strict=True)
            repo = Path(git(root, "rev-parse", "--show-toplevel")).resolve()
            unit, _ = unit_location(root)
            if unit.resolve() != unit or not unit.is_relative_to(root) or unit == root:
                raise ValueError("invalid commit-checks unit location")
            # Setup always uses the installer's own companion, even for a synced unit.
            reader = runpy.run_path(str(UNIT / "scripts/regex_review.py"))
            reader["bind_target"](repo, root.relative_to(repo), ref=args.bind_regex_target)
            return 0
        return install(args.root.resolve(), doctor=args.doctor, passive=args.passive, after_sync=args.after_sync,
                       prepare_manual=args.prepare_manual, target=args.target)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, subprocess.TimeoutExpired) as exc:
        print(f"commit checks: {exc}", file=sys.stderr)
        if args.phase_readiness:
            print("Restore readable inputs and fetch the integration ref before retrying readiness.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
