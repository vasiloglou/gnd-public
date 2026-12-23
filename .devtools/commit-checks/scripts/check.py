"""Check the Git index before a commit or replay every commit in BASE..TIP."""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import shutil
import stat
import subprocess
import tempfile
import tomllib
from urllib.parse import urlsplit

GND_REVISION = "a3d23770ee9cff395b18614345e26040d0ffb7bf"
GND_URL = "https://github.com/vasiloglou/gnd-public"
INSTALL = f'uv tool install "get-nick-done[synth] @ git+{GND_URL}@{GND_REVISION}"'
INDEX = "skills/components/scripts/components_index.py"
RULES = "skills/components/scripts/rules_check.py"
PHASE = "skills/phase/process-phase/scripts/phase_tool.py"
SETTINGS = ".devtools/commit-checks.settings.json"
OVERRIDES = ".devtools/commit-overrides"
SCOPE_APPROVAL = "DEVTOOLS_COMPONENT_SCOPE_APPROVAL"
REACH_POLICY = ".devtools/reachability.json"
REACH_PREFERENCE = ".devtools/reach-upgrade.json"
UNIT = "skills/commit-checks"
CODERS = "skills/coders/scripts/coders_tool.py"
OBSERVER = "skills/coders/scripts/usage_capture.py"
POOL = "skills/phase/process-phase/scripts/coder_pool.py"


def inside(root, name):
    path = root / name
    if Path(name).is_absolute() or ".." in Path(name).parts or not path.resolve().is_relative_to(root):
        raise ValueError(f"path leaves checkout: {name!r}")
    return path


def read_object(path):
    if not path.exists():
        return {}
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def git(root, *args, env=None, data=None, optional=False):
    proc = subprocess.run(["git", "-C", str(root), *args], env=env, input=data, capture_output=True)
    if optional and proc.returncode == 1:
        return b""
    if proc.returncode:
        diagnostic = proc.stderr or (proc.stdout if args[0] == "merge-tree" else b"")
        raise ValueError(f"git {args[0]}: {os.fsdecode(diagnostic).strip()}")
    return proc.stdout


def skill_target(root, link):
    """Resolve a skill directory link without probing a target outside the checkout."""
    target = link.readlink()
    if target.is_absolute():
        return target.relative_to(root)
    # Only leading parents can be cancelled safely. A preceding directory
    # inside the target might itself be a link.
    parent = link.parent.relative_to(root)
    parts = target.parts
    while parts and parts[0] == "..":
        if not parent.parts:
            raise ValueError("unsafe skill link")
        parent, parts = parent.parent, parts[1:]
    return parent.joinpath(*parts)


def feature_path(root, name, *, directory=False, local=False, skill_links=False):
    """Validate each component before looking below it, including missing leaves."""
    relative = Path(name)
    if not relative.parts or relative.is_absolute() or ".." in relative.parts or ".git" in relative.parts:
        raise ValueError("unsafe feature path")
    if not local and (relative.as_posix() == ".devtools/coders.local.toml" or
                      relative.parts[0] in (".codex", ".claude") and relative.parts[1:2] != ("skills",)):
        raise ValueError("private feature path")
    path = root
    for depth, component in enumerate(relative.parts, 1):
        path /= component
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            break
        if (skill_links and stat.S_ISLNK(mode) and depth in (2, 3)
                and relative.parts[0] in (".agents", ".claude", ".codex")
                and relative.parts[1] == "skills" and (directory or depth < len(relative.parts))):
            # A single link may share the whole tree or one skill. Revalidate
            # from the root with private paths and further links forbidden.
            target = skill_target(root, path)
            feature_path(root, target, directory=True)
            feature_path(root, target.joinpath(*relative.parts[depth:]), directory=directory)
            break
        expected = stat.S_ISDIR if directory or path != root / relative else stat.S_ISREG
        if not expected(mode):
            raise ValueError("unsafe feature path")
    return root / relative


def project_path(root, name, **options):
    """Allow the shared skills convention only inside the inspected checkout."""
    return feature_path(root, name, skill_links=True, **options)


def feature_sources(root):
    """Validate both mappings, even when a receipt would hide an unsafe config entry."""
    config = feature_path(root, ".devtools.toml")
    entries = tomllib.loads(config.read_text(encoding="utf-8")).get("sync", []) if config.exists() else []
    receipt = feature_path(root, ".devtools-receipt.json")
    files = read_object(receipt)["files"] if receipt.exists() else {}
    if not isinstance(entries, list) or not isinstance(files, dict):
        raise ValueError("invalid sync mapping")
    origins = []
    for item in entries:
        for key in ("source", "dest"):
            name = item[key]
            if not isinstance(name, str) or not name or Path(name).is_absolute() or ".." in Path(name).parts:
                raise ValueError("invalid sync destination")
        if not isinstance(item.get("exclude", []), list) or not isinstance(item.get("settings", {}), dict):
            raise ValueError("invalid sync settings")
        origins.append((str(Path(item["source"])), item["dest"]))
    for dest, item in files.items():
        origin = item.get("origin", "")
        if (not dest or Path(dest).is_absolute() or ".." in Path(dest).parts or not isinstance(origin, str)
                or Path(origin).is_absolute() or ".." in Path(origin).parts
                or "sha256" in item and not re.fullmatch("[0-9a-f]{64}", item["sha256"])
                or "mode" in item and not re.fullmatch("0o[0-7]{3,4}", item["mode"])):
            raise ValueError("invalid sync receipt")
        if origin:
            origins.append((origin, dest))
    return origins


def feature_context(root: Path, *, harness: str, inspect_local: bool = False,
                    delivery_root: Path | None = None, setup_route: dict | None = None) -> dict:
    """Resolve public intent first. A setup projection cannot authorize local inspection."""
    if setup_route is not None and inspect_local:
        raise ValueError("setup requires public facts")
    if harness not in ("codex", "claude"):
        raise ValueError("invalid harness")
    if delivery_root is not None and (not inspect_local or not delivery_root.is_absolute()
                                      or delivery_root.resolve() != delivery_root or not delivery_root.is_dir()):
        raise ValueError("invalid delivery root")
    origins = feature_sources(root)
    for name in (".devtools/workflow-routing.json", ".devtools/workflow-routing/hooks.json",
                 ".devtools/phase_tool.settings.json", REACH_PREFERENCE, REACH_POLICY):
        feature_path(root, name)
    reader = routing_reader(passive_root=root)
    route = dict(workflow="unknown", provider=None, delivery="unknown", action=None,
                 delivery_version=None, delivery_root=None, harness=harness)
    native = {match[1] for src, _ in origins
              if (match := re.fullmatch(r"skills/(phase|milestone)/process-phase(/SKILL.md)?", src))}
    if native:
        route["delivery"] = "sync"
    elif feature_path(root, UNIT + "/scripts/install.py").is_file():
        route["delivery"] = "source"
    if reader:
        try:
            saved = (reader["saved_route"](root)[0] if setup_route is None
                     else reader["validate_config"](setup_route))
            if saved:
                route["delivery"] = saved["delivery"][harness]
                route["mixed"] = set(saved["delivery"].values()) == {"plugin", "sync"}
                if route["delivery"] == "disabled":
                    return dict(route, workflow=saved["workflow"])
            else:
                planning = read_object(root / ".devtools/phase_tool.settings.json").get("planning_dir", ".planning")
                folder = feature_path(root, planning, directory=True)
                for name in ("ROADMAP.md", "STATE.md", "phases", "milestones"):
                    feature_path(folder, name, directory=name in ("phases", "milestones"))
            route["workflow"] = reader["project_workflow"](root, saved) or "unknown"
            if inspect_local and route["delivery"] in ("plugin", "unknown"):
                names = (".codex/config.toml",) if harness == "codex" else (
                    ".claude/settings.json", ".claude/settings.local.json")
                for name in names:
                    feature_path(root, name, local=True)
                flags = reader["provider_settings"](root, harness)
                bound = saved.get("providers", {}).get(harness) if saved else None
                selected = reader["selected_provider"](root, harness, bound,
                                                       legacy=reader["plugin_owner"](saved, harness))
                if flags.get(selected):
                    route.update(provider=selected, delivery="plugin")
        except reader["Conflict"]:
            route["action"] = "select_workflow"
    elif len(native) == 1 and not (root / ".devtools/workflow-routing.json").exists():
        route["workflow"] = next(iter(native))
    else:
        route["action"] = "select_workflow"

    if route["delivery"] == "sync":
        prefix = (".agents/skills", ".codex/skills") if harness == "codex" else (".claude/skills",)
        destinations = {Path(dest) if src.endswith("/SKILL.md") else Path(dest) / "SKILL.md"
                        for src, dest in origins if re.fullmatch(r"skills/(phase|milestone)/process-phase(/SKILL.md)?", src)
                        and any(Path(dest).is_relative_to(p) for p in prefix)}
        if len(destinations) != 1 or not project_path(root, next(iter(destinations))).is_file():
            route["action"] = "select_workflow"
    if route["delivery"] == "plugin" and delivery_root is not None:
        manifest = feature_path(delivery_root, ".claude-plugin/plugin.json")
        if manifest.is_file():
            info = read_object(manifest)
            if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", info["version"]):
                raise ValueError("invalid delivery manifest")
            if route["provider"] and reader["verified_provider"](info) == route["provider"]:
                route.update(delivery_root=delivery_root, delivery_version=info["version"])
    if (route["delivery"] == "unknown" or route["workflow"] == "unknown"
            or route["delivery"] == "plugin" and not route["provider"]):
        route["action"] = "select_workflow"

    scripts, chosen, settings, config, _, _ = requirements(root, route=route)
    if route["delivery_root"]:
        for origin in (CODERS, OBSERVER):
            scripts[origin] = feature_path(delivery_root, origin)
        scripts[POOL] = feature_path(delivery_root, "skills/process-phase/scripts/coder_pool.py")
    for key in (CODERS, POOL):
        if key not in settings:
            settings[key] = read_object(feature_path(root, ".devtools/" + Path(key).with_suffix(".settings.json").name))
    return dict(route, index=scripts[INDEX], rules=scripts[RULES], index_settings=settings[INDEX],
                index_selected=INDEX in chosen or bool(settings[INDEX]), config=config, pool=scripts.get(POOL),
                pool_settings=settings[POOL], coder=scripts.get(CODERS), coder_settings=settings[CODERS],
                observer=scripts.get(OBSERVER), planning=settings[PHASE].get("planning_dir", ".planning"))


def routing_reader(*, passive_root=None):
    """Use our own resolver, never Python selected by the snapshot being judged."""
    unit = Path(__file__).resolve().parents[1]
    source = unit.parent / "workflow-routing/scripts/setup.py"
    bundled = unit / "plugin/skills/workflow-routing/scripts/setup.py"

    def available(script):
        if passive_root is not None and (script.resolve() != script or not script.with_name("hook_setup.py").is_file()):
            return False
        return script.is_file()

    # A relocated inspector may have a sibling resolver outside the inspected checkout.
    external = passive_root is not None and not source.is_relative_to(passive_root)
    if (unit.parent.name == "skills" or external) and available(source):
        return runpy.run_path(str(source))
    if available(bundled):
        return runpy.run_path(str(bundled))
    return None


def project_route(root):
    reader = routing_reader()
    if reader:
        return reader["project_route"](root)
    unit = Path(__file__).resolve().parents[1]
    manifest = unit / "plugin/.claude-plugin/plugin.json"
    if manifest.is_file() and read_object(manifest).get("name") in ("dvtp", "dvtm"):
        raise ValueError("commit checks: missing bundled workflow resolver")
    # Individually synchronized checkers have only their native tools.
    return None, set()


def locations(root, *, route=None):
    """Find installed tools from the sync map, plugin settings or conventional destinations."""
    sources = {INDEX: "scripts/components_index.py", RULES: ".claude/skills/components/scripts/rules_check.py",
               PHASE: ".claude/skills/process-phase/scripts/phase_tool.py"}
    locate = inside if route is None else project_path
    if route is not None:
        if route["delivery"] == "source":
            sources.update({key: key for key in (INDEX, RULES, PHASE)})
        if route["delivery"] in ("source", "sync"):
            sources.update({key: key for key in (CODERS, OBSERVER, POOL)})
    selected = set()
    initial = {}

    def other_client(dest):
        if route is None or route["delivery"] != "sync":
            return False
        other = (".claude/skills",) if route["harness"] == "codex" else (".agents/skills", ".codex/skills")
        return any(Path(dest).is_relative_to(prefix) for prefix in other)

    unit = Path(".devtools/commit-checks")
    config = locate(root, ".devtools.toml")
    if config.is_file():
        for entry in tomllib.loads(config.read_text(encoding="utf-8")).get("sync", []):
            src = Path(entry["source"])
            if route is not None and other_client(entry["dest"]):
                continue
            if str(src) == UNIT:
                unit = Path(entry["dest"])
            for origin in sources:
                path = Path(origin)
                if not path.is_relative_to(src):
                    continue
                relative = path.relative_to(src)
                if str(relative) in entry.get("exclude", []):
                    continue
                dest = Path(entry["dest"]) / relative
                sources[origin] = dest.as_posix()
                selected.add(origin)
                key = path.with_suffix(".settings.json").name if src == path else relative.with_suffix(".settings.json").as_posix()
                initial[origin] = entry.get("settings", {}).get(key, {})
    receipt = read_object(locate(root, ".devtools-receipt.json")).get("files", {})
    for dest, entry in receipt.items():
        origin = entry.get("origin")
        if other_client(dest):
            continue
        if origin == UNIT + "/scripts/check.py":
            unit = Path(dest).parents[1]
        if origin in sources:
            sources[origin] = dest
            selected.add(origin)
    plugin_config = locate(root, ".devtools/components_index.settings.json")
    bundle = inside(root, unit / "plugin") if route is None else root / unit / "plugin"
    bundled = locate(root, unit / "plugin/.claude-plugin/plugin.json").is_file()
    if route is None:
        workflow, providers = project_route(root)
    else:
        workflow = route["workflow"]
        providers = {route["provider"]} if route["provider"] else set()

    def plugin_at(script):
        if len(script.parents) <= 3:
            return False
        if route is None:
            return (script.parents[3] / ".claude-plugin/plugin.json").is_file()
        if (not script.parents[3].is_relative_to(root)
                or script.parents[3] in (root / ".claude", root / ".codex", root / ".agents")):
            return False
        manifest = script.parents[3] / ".claude-plugin/plugin.json"
        return locate(root, manifest.relative_to(root)).is_file()

    equipment = bundle if bundled else None
    def default_catalog():
        name = "docs/components/COMPONENTS.md"
        return (root / name if route is None else locate(root, name)).is_file()

    if INDEX not in selected and (plugin_config.is_file() or (bundled and default_catalog())):
        label = read_object(plugin_config).get("script_path")
        # A plugin's script_path is a display label; its original cache location
        # may not exist on this machine. Prefer a versioned project copy if named.
        relative = label and not Path(label).is_absolute() and not label.startswith("${CLAUDE_PLUGIN_ROOT}/")
        if relative and (locate(root, label).is_file() or not bundled):
            sources[INDEX] = label
        elif bundled:
            sources[INDEX] = (bundle.relative_to(root) / INDEX).as_posix()
        index_path = locate(root, sources[INDEX])
        if plugin_at(index_path):
            equipment = index_path.parents[3]
    if equipment:
        manifest = locate(root, equipment.relative_to(root) / ".claude-plugin/plugin.json")
        name = read_object(manifest).get("name")
        name = {"dvt-phase": "dvtp", "dvt-milestone": "dvtm"}.get(name, name)
        if providers and name not in providers and bundled and equipment != bundle:
            # A script_path display label can still name a previous provider.
            equipment = bundle
            name = read_object(bundle / ".claude-plugin/plugin.json").get("name")
            sources[INDEX] = str((bundle / INDEX).relative_to(root))
        if providers and name not in providers and route is not None:
            route["action"] = "select_workflow"
        elif providers and name not in providers:
            raise ValueError(f"commit checks: wrong provider {name}; use {', '.join(sorted(providers))}")
        if RULES not in selected and not locate(root, sources[RULES]).is_file():
            sources[RULES] = str((equipment / RULES).relative_to(root))
        # Native sync destinations and their adjacent settings take precedence.
        if PHASE not in selected and not locate(root, sources[PHASE]).is_file():
            workflow = workflow or {"dvtp": "phase", "dvtm": "milestone"}.get(name)
            if workflow == "phase":
                sources[PHASE] = str((equipment / "skills/process-phase/scripts/phase_tool.py").relative_to(root))
                selected.add(PHASE)
    conventional = ".claude/skills/components/scripts/components_index.py"
    if INDEX not in selected and not locate(root, sources[INDEX]).is_file() and locate(root, conventional).is_file():
        sources[INDEX] = conventional
    if route is not None:
        route["unit"] = unit
        for key in (CODERS, OBSERVER, POOL):
            if route["delivery"] == "sync" and key not in selected:
                sources.pop(key)
    scripts = {key: locate(root, value) for key, value in sources.items()}

    def settings(key):
        project = locate(root, ".devtools/" + scripts[key].with_suffix(".settings.json").name)
        if key == OBSERVER:
            return {}
        if key == PHASE and workflow == "milestone":
            # Override evidence lives in the project planning folder even when
            # the roadmap tool, branch checks and paid entry points are inactive.
            values = read_object(project)
            return {"planning_dir": values["planning_dir"]} if "planning_dir" in values else {}
        adjacent = locate(root, str(scripts[key].with_suffix(".settings.json").relative_to(root)))
        script = scripts[key]
        plugin = plugin_at(script)
        if script.is_file() or key in selected:
            candidate = project if plugin or route and route["delivery"] == "source" else adjacent
            if candidate.is_file():
                return read_object(candidate)
        else:
            for candidate in (adjacent, project):
                if candidate.is_file():
                    return read_object(candidate)
        return initial.get(key, {})
    resolved = {key: settings(key) for key in scripts}
    if workflow == "milestone":
        scripts[PHASE] = None
    return scripts, selected, resolved


def requirements(root, *, route=None):
    scripts, selected, settings = locations(root, route=route)
    config = read_object(inside(root, SETTINGS) if route is None else feature_path(root, SETTINGS))
    flags = (("require_search", settings[INDEX]), ("phase_branch_check", settings[PHASE]), ("project_rules", config))
    for key, source in flags:
        if type(source.get(key, False)) is not bool:
            raise ValueError(f"{key} must be true or false")
    required = any(source.get(key) for key, source in flags) or bool(settings[PHASE].get("paid_entry_points"))
    command = shlex.split(settings[RULES].get("gnd_command", "gnd"))
    if not command:
        raise ValueError("gnd_command needs an executable")
    return scripts, selected, settings, config, required, command


# Run metadata inspection in the selected installation, isolated from the project.
# Match the entry script to the installed distribution's RECORD before using PEP 610.
GND_METADATA = """
import base64
import hashlib
import json
import sys
import sysconfig
from importlib.metadata import distribution
from pathlib import Path

dist = distribution("get-nick-done")
script = Path(sys.argv[1] or (Path(sysconfig.get_path("scripts")) / "gnd")).resolve()
for entry in dist.files or ():
    if entry.name != script.name or entry.locate().resolve() != script:
        continue
    digest = base64.urlsafe_b64encode(hashlib.sha256(script.read_bytes()).digest()).rstrip(b"=").decode()
    if entry.hash is not None and entry.hash.mode == "sha256" and entry.hash.value == digest:
        print(dist.read_text("direct_url.json") or "{}")
    break
"""


def public_gnd_source(value):
    """Match the public repository across the ordinary Git HTTPS and SSH spellings."""
    if not isinstance(value, str):
        return False
    value = re.sub(r"^(git@github\.com):", r"ssh://\1/", value, flags=re.I)
    url = urlsplit(value.removeprefix("git+"))
    return (url.scheme in {"https", "ssh", "git"} and url.hostname == "github.com"
            and url.path.rstrip("/").casefold().removesuffix(".git") == "/vasiloglou/gnd-public")


def gnd_revision(root, command, env, passive):
    """Resolve the selected entry point's VCS provenance, when it is observable."""
    result = {"state": "unknown", "tested": GND_REVISION, "observed": None, "source": "unverified installation"}
    if passive and command != ["gnd"]:
        result["source"] = "passive inspection"
        return result
    try:
        executable = shutil.which(command[0], path=env.get("PATH"))
        if not executable:
            result["source"] = "configured executable unavailable"
            return result
        if len(command) == 1:
            wrapper = Path(executable).resolve()
            # Console scripts have a direct interpreter shebang. Arbitrary wrappers
            # cannot identify their own environment by a candidate Python on PATH.
            with wrapper.open("rb") as stream:
                first = os.fsdecode(stream.readline(4096)).strip()
            if not first.startswith("#!"):
                result["source"] = "no direct Python console-script shebang"
                return result
            python = Path(first[2:])
            if not python.is_absolute() or not re.fullmatch(r"python(?:[0-9.]+)?", python.name):
                result["source"] = "opaque launcher or indirect interpreter"
                return result
            argv = [str(python), "-I", "-c", GND_METADATA, str(wrapper)]
        elif (len(command) == 4 and Path(command[0]).name == "uvx"
              and command[1] == "--from" and command[3] == "gnd"):
            argv = [executable, "--from", command[2], "python", "-I", "-c", GND_METADATA, ""]
        else:
            result["source"] = "custom command has no supported provenance probe"
            return result
        done = subprocess.run(argv, cwd=root, env=env, capture_output=True, timeout=30)
        if done.returncode or not done.stdout.strip():
            result["source"] = "selected entry script could not be matched to installed distribution metadata"
            return result
        metadata = json.loads(done.stdout)
        vcs = metadata.get("vcs_info", {})
        commit = vcs.get("commit_id")
        if (vcs.get("vcs") == "git" and isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit)
                and public_gnd_source(metadata.get("url"))):
            result.update(state="match" if commit == GND_REVISION else "mismatch", observed=commit,
                          source="installed distribution direct_url.json")
        else:
            result["source"] = "no Git revision from the public GND repository in installation metadata"
    except (OSError, ValueError, AttributeError, subprocess.TimeoutExpired):
        pass
    return result


def readiness(root, required, command, env, passive=False, *, provenance=False):
    if not (required or provenance):
        return {"required": False}
    result = {"required": required, "ok": False, "fix": INSTALL}
    if provenance:
        result["revision"] = gnd_revision(root, command, env, passive)
    if passive and command != ["gnd"]:
        result["detail"] = "custom GND command configured; run the installer with --doctor to check its version"
        return result
    try:
        done = subprocess.run([*command, "--version"], cwd=root, env=env, capture_output=True, timeout=30)
        stdout = os.fsdecode(done.stdout).strip()
        version = re.fullmatch(r"gnd\s+(\d+)\.(\d+)\.(\d+)((?:a|b|rc)\d+)?(\.post\d+)?(\.dev\d+)?"
                               r"(?:\+[a-z0-9]+(?:[._-][a-z0-9]+)*)?", stdout, re.I)
        if version and done.returncode == 0:
            release = tuple(map(int, version.groups()[:3]))
            pre, post, dev = version.groups()[3:]
            result["ok"] = release > (0, 6, 0) or (release == (0, 6, 0) and not pre and (not dev or bool(post)))
        diagnostic = "\n".join(filter(None, (stdout, os.fsdecode(done.stderr).strip())))
        result["detail"] = stdout if result["ok"] else f"GND 0.6.0 or later required: {diagnostic or 'no version'} (exit {done.returncode})"
    except (OSError, subprocess.TimeoutExpired) as exc:
        result["detail"] = f"GND unavailable: {exc}"
    return result


def reachability_status(root, revisions, *, working=False, reader=git):
    """Report whether the checked snapshots select reachability and why."""
    preference = None
    for revision in revisions:
        if reader is git:
            entry = reader(root, "ls-tree", revision, "--", REACH_POLICY)
        else:
            # Keep passive reads in the caller's isolated environment, even on a policy miss.
            listing = reader(root, "ls-tree", "-z", revision, "--", REACH_POLICY, REACH_PREFERENCE)
            entries = {}
            for row in listing.split(b"\0"):
                if row:
                    meta, name = row.split(b"\t", 1)
                    entries[os.fsdecode(name)] = meta
            entry = entries.get(REACH_POLICY)
            preference = entries.get(REACH_PREFERENCE)
        if entry:
            if reader is not git and not entry.startswith((b"100644 blob ", b"100755 blob ")):
                raise ValueError("invalid reachability policy file")
            raw = (reader(root, "show", f"{revision}:./{REACH_POLICY}") if reader is git
                   else reader(root, "cat-file", "blob", entry.split()[2]))
            policy = json.loads(raw)
            if not isinstance(policy, dict) or policy.get("version") != 1:
                raise ValueError(f"{revision}:{REACH_POLICY}: expected version 1 policy")
            return {"state": "enabled", "source": revision,
                    "detail": f"reachability: enabled in {revision}"}
    if working and inside(root, REACH_POLICY).exists():
        data = read_object(inside(root, REACH_POLICY))
        if data.get("version") != 1:
            raise ValueError(f"{REACH_POLICY}: expected version 1 policy")
        return {"state": "enabled", "source": REACH_POLICY, "detail": "reachability: enabled in checkout"}
    if working:
        choice = read_object(inside(root, REACH_PREFERENCE))
    elif reader is not git:
        if preference and not preference.startswith((b"100644 blob ", b"100755 blob ")):
            raise ValueError("invalid reachability preference file")
        choice = json.loads(reader(root, "cat-file", "blob", preference.split()[2])) if preference else {}
    elif revisions and git(root, "ls-tree", revisions[-1], "--", REACH_PREFERENCE):
        choice = json.loads(git(root, "show", f"{revisions[-1]}:./{REACH_PREFERENCE}"))
    else:
        choice = {}
    if not isinstance(choice, dict) or type(choice.get("declined", False)) is not bool:
        raise ValueError(f"{REACH_PREFERENCE}: expected boolean project choices")
    if choice.get("declined"):
        return {"state": "declined", "source": REACH_PREFERENCE, "detail": "reachability: declined"}
    return {"state": "not_enabled", "source": None, "detail": f"reachability: not enabled (no {REACH_POLICY})"}


def run_check(root, env, label, argv):
    print(f"{label}: {shlex.join([str(arg) for arg in argv])}", flush=True)
    try:
        done = subprocess.run(argv, cwd=root, env=env, capture_output=True)
    except OSError as exc:
        print(f"{label} could not run: {exc}")
        return 2
    output = os.fsdecode(done.stdout + done.stderr).strip()
    if output:
        print(output)
    print(f"{label} exited {done.returncode}")
    return done.returncode if done.returncode in (0, 1) else 2


def command_overrides(root, paths, phase, planning):
    records = {}
    targets = {p for p in paths if Path(p).parent != Path(OVERRIDES)}
    register = inside(root, str(planning / "DECISIONS.md"))
    for name in sorted(set(paths) - targets):
        path = inside(root, name)
        if not path.is_file() or path.suffix != ".json":
            continue
        if path.is_symlink():
            raise ValueError(f"{name}: the override must be a regular file in this commit")
        row = read_object(path)
        command, files, reason = row.get("command"), row.get("files"), row.get("reason")
        if (not isinstance(command, str) or not command.strip() or not isinstance(files, list)
                or not all(isinstance(f, str) for f in files) or not files or set(files) != targets
                or not isinstance(reason, str) or not reason.strip() or row.get("version", 1) != 1):
            raise ValueError(f"{name}: override needs command, all affected files and a reason")
        decision = row.get("decision", "")
        if phase or register.exists() or (root / planning / "STATE.md").is_file():
            known = re.findall(r"^\|\s*(DEC-(?:[1-9][0-9]{3}|[0-9]{3}))\s*\|", register.read_text() if register.is_file() else "", re.M)
            if known.count(decision) != 1:
                raise ValueError(f"{name}: override needs an existing decision id in {planning}/DECISIONS.md")
        records[command] = f"override {name}: {command}: {reason} {decision}".rstrip()
    return records


DECISIONS = ".devtools/gnd-decisions"


def replay_decision(root, env, checker, path, data):
    """Change only the input, then only the model, in disposable project copies."""
    source, _, function = data["consumer"].partition(":")
    target = inside(root, source)
    if target.resolve() != target or not target.is_file() or not function.isidentifier() or not source.endswith(".py"):
        raise ValueError(f"{path}: missing consumer {data['consumer']}")
    (fact, allowed), = data["when"].items()
    if type(allowed) is not bool or data["rule"]["id"] != path.stem:
        raise ValueError(f"{path}: invalid decision")
    op, atom = next(iter(data["rule"]["consequent"].items()))
    inverse = {"absence": "atom", "atom": "absence"}[op]
    # Use a fresh interpreter for every case so imports and cached answers cannot leak.
    invoke = """
import json, runpy, sys
directory, source, function, name, fact, raw = sys.argv[1:]
sys.path.insert(0, directory)
import rules_check
calls = []
judge = rules_check.decide
def observe(rule, **inputs):
    verdict = judge(rule, **inputs)
    calls.append((rule, inputs, verdict))
    return verdict
rules_check.decide = observe
value = json.loads(raw)
answer = runpy.run_path(source)[function](value)
print(json.dumps([answer, (name, {fact: value}, answer) in calls]))
"""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        model = work / path.relative_to(root)
        model.parent.mkdir(parents=True)
        shutil.copyfile(path, model)
        (work / source).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(target, work / source)
        settings = inside(root, ".devtools/rules_check.settings.json")
        if settings.is_file():
            shutil.copyfile(settings, work / ".devtools/rules_check.settings.json")
        for case, value, expected in (("original", allowed, True), ("changed input", not allowed, False),
                                      ("changed model", allowed, False)):
            if case == "changed model":
                data["rule"]["consequent"] = {inverse: atom}
                model.write_text(json.dumps(data))
            done = subprocess.run([sys.executable, "-I", "-B", "-c", invoke, checker.parent, source,
                                   function, path.stem, fact, json.dumps(value)], cwd=work, env=env, capture_output=True,
                                  text=True, timeout=30)
            if done.returncode or done.stdout.strip() != json.dumps([expected, True]):
                print(f"{path.stem}: {case} expected GND verdict {expected} for {fact}={value}", done.stderr[-400:])
                return False
    return True


def boolean_consumers(source, name):
    """Inventory the single-input Python predicates supported by adoption, without importing them."""
    import ast

    def dict_call(node):
        return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict"

    body = ast.parse(source, filename=name).body
    tables = {}
    for node in body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and (isinstance(node.value, ast.Dict) or dict_call(node.value)):
            for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                if isinstance(target, ast.Name):
                    tables[target.id] = node.value

    def predicate(fn):
        if isinstance(fn.returns, ast.Name) and fn.returns.id == "bool":
            return True
        argument, = fn.args.posonlyargs + fn.args.args
        # Follow returned locals through assignments, including aliases and branch results.
        assigned = {}
        results = []
        pending = list(fn.body)
        while pending:
            node = pending.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            pending.extend(ast.iter_child_nodes(node))
            if isinstance(node, ast.Return):
                results.append(node.value)
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                    if isinstance(target, ast.Name):
                        assigned.setdefault(target.id, []).append(node.value)

        seen = set()

        def lookup(table, *, pairs=False):
            if isinstance(table, ast.Dict):
                results.extend(table.values)
            elif pairs and isinstance(table, (ast.List, ast.Tuple)):
                for pair in table.elts:
                    if isinstance(pair, (ast.List, ast.Tuple)) and len(pair.elts) == 2:
                        results.append(pair.elts[1])
            elif dict_call(table):
                for arg in table.args:
                    lookup(arg, pairs=True)
                for keyword in table.keywords:
                    if keyword.arg is None:
                        lookup(keyword.value)
                    else:
                        results.append(keyword.value)
            elif isinstance(table, ast.Name) and (table.id, pairs) not in seen:
                seen.add((table.id, pairs))
                if table.id in assigned:
                    for definition in assigned[table.id]:
                        lookup(definition, pairs=pairs)
                elif table.id in tables and table.id != argument.arg:
                    lookup(tables[table.id])

        while results:
            value = results.pop()
            if isinstance(value, ast.Name):
                if value.id == argument.arg and isinstance(argument.annotation, ast.Name) and argument.annotation.id == "bool":
                    return True
                results.extend(assigned.pop(value.id, ()))
            elif isinstance(value, ast.Subscript):
                lookup(value.value)
            elif isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute) and value.func.attr == "get":
                lookup(value.func.value)
            elif isinstance(value, ast.IfExp):
                results.extend((value.body, value.orelse))
            elif isinstance(value, ast.BoolOp):
                results.extend(value.values)
            elif (isinstance(value, ast.Compare)
                  or isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.Not)
                  or isinstance(value, ast.Constant) and type(value.value) is bool
                  or isinstance(value, ast.Call) and isinstance(value.func, ast.Name)
                  and value.func.id in {"bool", "all", "any", "decide"}):
                return True
        return False

    found = {}
    for fn in body:
        if not isinstance(fn, ast.FunctionDef) or len(fn.args.posonlyargs + fn.args.args) != 1:
            continue
        if ast.get_docstring(fn) is not None:
            fn.body.pop(0)
        if predicate(fn):
            # Changing a policy table can change the answer without editing the function.
            dependencies = {n.id: ast.dump(tables[n.id]) for n in ast.walk(fn)
                            if isinstance(n, ast.Name) and n.id in tables}
            found[f"{name}:{fn.name}"] = ast.dump(fn), dependencies
    return found


def changed_consumers(root, env, parent, paths, scripts):
    changed = set()
    for name in paths:
        path = Path(name)
        if (path.suffix != ".py" or path.name.startswith("test_") or "tests" in path.parts
                or name.startswith((".devtools/commit-checks/", ".claude/skills/", ".agents/skills/", ".codex/skills/"))
                or root / path in scripts.values() or not inside(root, name).is_file()):
            continue
        current = boolean_consumers((root / path).read_bytes(), name)
        if current:
            before = git(root, "ls-tree", "-z", parent, "--", ":(literal)" + name, env=env)
            previous = {}
            if before:
                try:
                    previous = boolean_consumers(git(root, "show", f"{parent}:./{name}", env=env), name)
                except SyntaxError:
                    pass  # A syntax repair makes all current predicates newly observable.
            changed.update(key for key in current if current[key] != previous.get(key))
    return changed


def check_decisions(root, env, parent, paths, scripts):
    evidence = ".devtools/gnd-repair.json"
    folder = inside(root, DECISIONS)
    selection = ".devtools/gnd-adoption.json"
    if selection not in paths and read_object(inside(root, selection)) == {"version": 1, "mode": "legacy"}:
        return 0
    missing = changed_consumers(root, env, parent, paths, scripts)
    shipped = Path(__file__).resolve().parents[2] / "components/scripts/rules_check.py"
    checker = shipped if shipped.is_file() else scripts[RULES]
    command = [sys.executable, "-I", checker, "--root", root, "check"]
    if evidence in paths and inside(root, evidence).is_file():
        status = run_check(root, env, "GND repair", [*command, "--repair-evidence", evidence])
        if status:
            return status
    for name in paths:
        if name.startswith(DECISIONS + "/") and name.endswith(".json") and not inside(root, name).is_file():
            print(f"decision_uses_model: missing rule {name}")
            return 1
    rows, modeled = [], []
    for path in sorted(folder.glob("*.json")):
        if path.resolve() != path:
            raise ValueError(f"unsafe decision path: {path}")
        data = read_object(path)
        if str(path.relative_to(root)) not in paths and data["consumer"].partition(":")[0] not in paths:
            continue
        missing.discard(data["consumer"])
        row = dict(outcome="change", decision=path.stem)
        rows.append(row)
        if replay_decision(root, env, checker, path, data):
            modeled.append(row)
    rows.extend(dict(outcome="change", decision=consumer) for consumer in sorted(missing))
    if not rows:
        return 0
    facts = dict(selected_outcome=[dict(outcome="change")], edge_scan=[dict(outcome="change")],
                 proposed_edge=[], failed_omission=[], approved_constraint=[], implemented_decision=rows,
                 modeled_decision=modeled)
    with tempfile.TemporaryDirectory() as tmp:
        population = Path(tmp) / "decisions.json"
        population.write_text(json.dumps(dict(facts=facts)))
        return run_check(root, env, "GND decisions", [*command, "--prerequisites", population])


def check_view(root, env, parent, paths, staged, sha, merge):
    scripts, selected, settings, config, required, gnd = requirements(root)
    ready = readiness(root, required, gnd, env)
    status = 0
    if required and not ready["ok"]:
        print(f"required GND check could not run: {ready['detail']}\n{ready['fix']}")
        status = 2
    index, rules, phase = (scripts[k] for k in (INDEX, RULES, PHASE))
    status = max(status, check_decisions(root, env, parent, paths, scripts))
    docs_dir = settings[INDEX].get("docs_dir", "docs/components")
    catalog = inside(root, str(Path(docs_dir) / "COMPONENTS.md"))
    planning = Path(settings[PHASE].get("planning_dir", ".planning"))
    state = inside(root, str(planning / "STATE.md"))
    search = settings[INDEX].get("require_search", False)
    if index.is_file():
        if not catalog.is_file():
            print("component catalog missing from the judged tree; stage the catalog and its generated pages")
            print("changed files:", ", ".join(sorted(paths)))
            status = max(status, 1)
        else:
            changed = [sys.executable, "-I", index, "--root", root, "changed"]
            index_args = ["--base", parent, "--strict"]
            # Earlier installed indexes combine this judgment with working-tree search,
            # and compare the scope file with HEAD only. Pass what this copy understands.
            wanted = (["--index-only"] if search else []) + (["--scope-from-index"] if staged else [])
            if wanted:
                help_text = subprocess.run([*changed, "--help"], cwd=root, env=env, capture_output=True)
                index_args += [flag for flag in wanted
                               if help_text.returncode == 0 and flag.encode() in help_text.stdout]
            status = max(status, run_check(root, env, "component index", [*changed, *index_args]))
        if search:
            view = ["--staged"] if staged else ["--range", parent + ".." + sha]
            if merge:
                # A revision range ending at a merge also includes the side history.
                # Its immutable checkout and first parent define this single comparison.
                view = ["--base", parent]
            status = max(status, run_check(root, env, "component search",
                         [sys.executable, "-I", index, "--root", root, "changed", *view]))
    elif INDEX in selected or search or catalog.is_file():
        print(f"required component index could not run: {index.relative_to(root)} missing from the judged tree")
        print("changed files:", ", ".join(sorted(paths)))
        status = 2
    else:
        print("skip: component index not installed")
    if required and not rules.is_file():
        print(f"required rule checker could not run: {rules.relative_to(root)} missing")
        status = 2
    elif config.get("project_rules"):
        status = max(status, run_check(root, env, "project rules",
                     [sys.executable, "-I", rules, "--root", root, "check", "--require", "--base", parent]))
    elif not rules.is_file():
        print("skip: project rule checker not installed")
    else:
        print("skip: project rules are not configured (project_rules is unset or false)")
    branch = settings[PHASE].get("phase_branch_check", False)
    if branch and not phase.is_file():
        print(f"required phase tool could not run: {phase.relative_to(root)} missing")
        status = 2
    elif staged and branch and state.is_file():
        # status observes the real clone's local heads imported into this private index view.
        proc = subprocess.run([sys.executable, "-I", phase, "--root", root, "--format", "json", "status"],
                              cwd=root, env=env, capture_output=True)
        envelope = json.loads(proc.stdout) if proc.stdout else {}
        report = envelope.get("data", {})
        if proc.returncode or "branch_check_error" in report or "branch_issues" not in report:
            print("branch check could not run:", report.get("branch_check_error", envelope.get("error", os.fsdecode(proc.stderr))))
            status = 2
        elif report["branch_issues"]:
            print("branch findings:", json.dumps(report["branch_issues"]))
            status = max(status, 1)
    elif phase is None or not phase.is_file():
        print("skip: phase branch checker not installed")
    commands = config.get("commands", {})
    if not isinstance(commands, dict):
        raise ValueError(f"{SETTINGS}: commands must map names to argument lists")
    roadmap = phase is not None and (phase.is_file() or PHASE in selected)
    overrides = command_overrides(root, paths, roadmap, planning)
    command_env = dict(env, DVT_COMMIT_CHECK_VIEW="staged" if staged else "range",
                       DVT_COMMIT_CHECK_TIP=parent if staged else sha)
    for name, argv in commands.items():
        if not name.strip() or not isinstance(argv, list) or not argv or not all(isinstance(arg, str) for arg in argv):
            raise ValueError(f"{SETTINGS}: command {name!r} needs a nonempty argument list")
        result = run_check(root, command_env, name, argv)
        if result == 1 and name in overrides:
            print(overrides[name])
        else:
            status = max(status, result)
    return status


def governed(root, action, *args, others=()):
    """Run the installed verifier before any checkout-provided commands."""
    helper = Path(__file__).resolve().with_name("governed.py")
    if not helper.is_file():
        if any(git(root, "ls-tree", rev, "--", ".devtools/governed-completion.json") for rev in (*args, *others)):
            print("restore the governed completion reader", file=sys.stderr)
            return 1
        return 0
    reader = runpy.run_path(str(helper))
    try:
        reader[action](root, *args, **({"staged": True, "others": others} if action == "judge" else {}))
    except reader["ERRORS"] as error:
        print(reader["diagnostic"](error), file=sys.stderr)
        return 1
    return 0


def regex_selected(repo, prefix, *, tree, head, target):
    """Only absence at every authority permits a legacy delivery without the reader."""
    revisions = [tree, head]
    if target is None:
        key = hashlib.sha256(str(prefix).encode()).hexdigest()
        for option, filename in (("--git-common-dir", "selection.json"), ("--git-dir", "binding.json")):
            directory = git(repo, "rev-parse", "--path-format=absolute", option).removesuffix(b"\n")
            record = Path(os.fsdecode(directory)) / "devtools/regex-review" / key / filename
            try:
                record.lstat()
            except FileNotFoundError:
                continue
            return True
    else:
        bases = git(repo, "merge-base", "--all", target, head, optional=True)
        revisions.extend([target, *bases.decode().split()])
    policy = str(prefix / ".devtools/regex-review.json")
    return any(rev and git(repo, "--literal-pathspecs", "ls-tree", "-z", rev, "--", policy)
               for rev in dict.fromkeys(revisions))


def regex_status(repo, prefix, *, tree, head, target, parents) -> int:
    """Judge the frozen tree before any checkout-provided commands."""
    companion = Path(__file__).resolve().with_name("regex_review.py")
    try:
        if companion.is_symlink() or not companion.is_file():
            if regex_selected(repo, prefix, tree=tree, head=head, target=target):
                raise ValueError(f"restore {companion.name} from the trusted release")
            print("regex review unselected")
            status = 0
        else:
            reader = runpy.run_path(str(companion))
            if target is not None:
                status = reader["compare"](repo, prefix, target=target, tip=head, tree=tree)
            else:
                selected = reader["resolve_target"](repo, prefix, head=head, tree=tree)
                if selected is None:
                    print("regex review unselected locally")
                    status = 0
                elif not head:
                    raise ValueError("fetch protected history before reviewing an unborn branch")
                else:
                    status = reader["staged_compare"](repo, prefix, target=selected, head=head,
                                                      tree=tree, parents=parents)
        if type(status) is not int or status not in (0, 1):
            raise ValueError("invalid evaluator result")
    except (Exception, SystemExit) as exc:
        # A broken standalone evaluator must not suppress independent checks.
        print(f"regex review exited 2: {companion.name}: {exc}. Restore inputs, fetch history "
              "and refresh with install.py --bind-regex-target REF.", flush=True)
        return 2
    print(f"regex review exited {status}", flush=True)
    return status


def snapshot(repo, prefix, temp, env, staged, sha, parent, merge):
    root = temp / "checkout"
    status = 0
    head = parent
    root.mkdir()
    object_format = git(repo, "rev-parse", "--show-object-format").decode().strip()
    git(root, "init", "-q", "--template=", "--object-format=" + object_format, env=env)
    objects = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects").rstrip(b"\n")
    (root / ".git/objects/info/alternates").write_bytes(objects + b"\n")
    if not parent:
        empty = git(root, "mktree", env=env, data=b"").decode().strip()
        parent = git(root, "commit-tree", empty, "-m", "empty comparison base", env=env).decode().strip()
    if staged:
        index = Path(os.fsdecode(git(repo, "rev-parse", "--path-format=absolute", "--git-path", "index").rstrip(b"\n")))
        private = temp / "source-index"
        if index.exists():
            shutil.copyfile(index, private)
        try:
            tree = git(repo, "write-tree", env=dict(os.environ, GIT_INDEX_FILE=str(private))).decode().strip()
        except ValueError as exc:
            raise ValueError(f"repair the selected index and resolve conflicts: {exc}") from exc
        heads = Path(os.fsdecode(git(repo, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD").rstrip(b"\n")))
        if heads.is_symlink() or (heads.exists() and not heads.is_file()):
            raise ValueError("restore regular merge metadata")
        others = os.fsdecode(heads.read_bytes()).splitlines() if heads.exists() else []
        if heads.exists() and (not others or not head):
            raise ValueError("restore merge metadata and HEAD")
        for ref in others:
            if len(ref) != len(head) or not re.fullmatch(r"[a-f0-9]+", ref):
                raise ValueError("restore valid merge parents")
            try:
                kind = git(repo, "cat-file", "-t", ref)
            except ValueError as exc:
                raise ValueError(f"fetch missing merge parent {ref}") from exc
            if kind != b"commit\n":
                raise ValueError(f"restore merge parent {ref} as a commit")
        status = regex_status(repo, prefix, tree=tree, head=head, target=None, parents=others)
        if governed(root, "judge", parent, tree, others=others):
            return max(status, 1)
        refs = git(repo, "for-each-ref", "--format=update %(refname) %(objectname)", "refs/heads")
        git(root, "update-ref", "--no-deref", "HEAD", parent, env=env)
        if refs:
            git(root, "update-ref", "--stdin", env=env, data=refs)
            symbolic = subprocess.run(["git", "-C", repo, "symbolic-ref", "-q", "HEAD"], capture_output=True)
            if not symbolic.returncode:
                git(root, "symbolic-ref", "HEAD", symbolic.stdout.decode().strip(), env=env)
    else:
        tree = sha
        git(root, "update-ref", "--no-deref", "HEAD", sha, env=env)
    git(root, "read-tree", "--reset", "-u", tree, env=env)
    # Only an owner approval from outside the checkout follows it: the clone's local
    # configuration, and for a committed range the CI job's repository variable. The
    # reader still verifies the scope, rulings and inventory against the isolated tree.
    key = "devtools.componentScopeApproval"
    approvals = subprocess.run(["git", "-C", repo, "config", "--local", "--no-includes", "-z", "--get-all", key],
                               env=env, capture_output=True)
    values = approvals.stdout.split(b"\0")[:-1]
    variable = b"" if staged else os.fsencode(env.get(SCOPE_APPROVAL, ""))
    if variable and variable not in values:  # A different value conflicts, and the reader refuses both.
        values.append(variable)
    for approval in values:
        git(root, "config", "--local", "--add", key, os.fsdecode(approval), env=env)
    project = inside(root, prefix)
    if not project.is_dir():
        print(f"skip: project {prefix} absent from this revision")
        return status
    names = git(project, "diff", "--relative", "--cached", "--no-renames", "--name-only", "-z", parent, "--", ".", env=env)
    paths = [os.fsdecode(n) for n in names.split(b"\0") if n]
    if staged:
        # A newly generated rule can still be untracked when its consumer is staged.
        live = repo / prefix
        for rule in inside(live, DECISIONS).glob("*.json"):
            if rule.resolve() != rule or (project / rule.relative_to(live)).exists():
                continue
            if read_object(rule).get("consumer", "").partition(":")[0] in paths:
                print(f"decision_uses_model: stage {rule.relative_to(live)} with its consumer")
                return max(status, 1)
    return max(status, check_view(project, env, parent, paths, staged, sha, merge))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--staged", action="store_true")
    group.add_argument("--range", dest="revisions", metavar="BASE..TIP")
    group.add_argument("--doctor-gnd", action="store_true")
    parser.add_argument("--passive", action="store_true")
    parser.add_argument("--safety-python", default=sys.executable)
    args = parser.parse_args()
    try:
        repo = Path(os.fsdecode(git(args.root, "rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve()
        prefix = args.root.resolve().relative_to(repo)
        env = os.environ.copy()
        for key in git(repo, "rev-parse", "--local-env-vars").decode().splitlines():
            env.pop(key, None)
        env.update(GIT_AUTHOR_NAME="commit checks", GIT_AUTHOR_EMAIL="checks@invalid",
                   GIT_COMMITTER_NAME="commit checks", GIT_COMMITTER_EMAIL="checks@invalid", PYTHONDONTWRITEBYTECODE="1")
        if args.doctor_gnd:
            _, _, settings, _, required, command = requirements(repo / prefix)
            provenance = required or "gnd_command" in settings[RULES]
            print(json.dumps(readiness(repo / prefix, required, command, env, args.passive,
                                       provenance=provenance)))
            return 0
        if args.staged:
            head = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "--quiet", "HEAD"],
                                  capture_output=True)
            if head.returncode not in (0, 1):
                raise ValueError("could not resolve HEAD")
            comparisons = [("", head.stdout.decode().strip(), False)]
        else:
            refs = args.revisions.split("..")
            if len(refs) != 2 or "..." in args.revisions or not all(refs):
                raise ValueError("expected --range BASE..TIP")
            start, stop = [git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
                           for ref in refs]
            history = git(repo, "rev-list", "--reverse", "--topo-order", "--parents", start + ".." + stop)
            comparisons = [(row[0], row[1] if len(row) > 1 else "", len(row) > 2) for row in
                           (line.split() for line in history.decode().splitlines())]
        status = 0
        if args.revisions:
            status = regex_status(repo, prefix, tree=stop, head=stop, target=start, parents=())
            if governed(repo, "replay_range", start, stop):
                return max(status, 1)
            gate = Path(__file__).with_name("reach_gate.py")
            common = git(repo,"merge-base","--all",start,stop).decode().split()
            if not common:
                raise ValueError("reachability comparison needs a common ancestor")
            report = reachability_status(repo, [*common, stop])
            if report["state"] == "enabled":
                if not gate.is_file():
                    raise ValueError("enabled reachability policy requires the commit-checks gate companion")
                status = max(status, run_check(repo,env,"cumulative reachability",
                                   [sys.executable,"-I",gate,"pr","--target",start,"--head",stop,"--summary"]))
            else:
                print(report["detail"])
            safety = ".devtools/python-safety.json"
            if any(git(repo,"ls-tree",ref,"--",safety) for ref in [*common,start,stop]):
                runner = Path(__file__).with_name("python_contracts.py")
                if not runner.is_file():
                    raise ValueError("enabled Python safety policy needs the commit-checks runner")
                status = max(status, run_check(repo,env,"cumulative Python safety",
                    [sys.executable,"-I",runner,"compare","--repo",repo,"--target",start,
                     "--head",stop,"--python",args.safety_python,"--trusted"]))
        for sha, parent, merge in comparisons:
            print("checking", sha or "staged tree", flush=True)
            with tempfile.TemporaryDirectory(prefix="commit-checks-") as directory:
                status = max(status, snapshot(repo, prefix, Path(directory).resolve(), env, args.staged, sha, parent, merge))
        return status
    except (OSError, ValueError, TypeError, KeyError, AttributeError, SyntaxError, subprocess.TimeoutExpired) as exc:
        print(f"commit checks could not run: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
