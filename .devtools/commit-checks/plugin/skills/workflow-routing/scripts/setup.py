"""Preview, install and inspect dev-tools workflow routing for one Git worktree."""

import argparse
import difflib
from functools import lru_cache
import hashlib
import json
import os
import re
import runpy
import stat
import subprocess
import sys
import tempfile
import tomllib

if sys.version_info < (3, 11):
    sys.stderr.write("workflow routing needs Python 3.11 or newer; use the delivered dvt-python launcher.\n")
    raise SystemExit(2)

from pathlib import Path
from typing import NamedTuple

SETTINGS = ".devtools/workflow-routing.json"
WRITE_GUARD = "write_guard"
POLICY = ".devtools/project.md"
NAMESPACES = {"phase": "dvtp", "milestone": "dvtm"}
PHASE_ENTRIES = {"phase": "process-roadmap-phase", "milestone": "process-milestone-phase"}
DISCOVERY = {"codex": (".agents/skills", ".codex/skills"), "claude": (".claude/skills",)}
DELIVERY = ("plugin", "sync", "disabled")
ROUTE_SKILLS = {
    "phase": ("process-phase", "workflow-routing", "route-roadmap-phase"),
    "milestone": ("process-phase", "workflow-routing", "start-milestone", "process-milestone"),
}
MIN_ROUTING_VERSION = (0, 1, 90)
# The builder pins this scalar. Installed setup must check it without importing the repository.
ROADMAP_TOOLS = "84760aa22d65f163f069d30eebba6db36b7203ad975e3617bf868c153a1ca75c"
INTAKE_TOOLS = ('Read Grep Glob Bash("${CLAUDE_PLUGIN_ROOT}/bin/dvt-python" '
                '"${CLAUDE_PLUGIN_ROOT}/skills/workflow-routing/scripts/setup.py" '
                'inspect --project * --harness claude --phase *)')
# Match phase_tool.PHASE_HEADING even on split installs without the phase tool.
PHASE_HEADING = re.compile(r"^## Phase (\d+(?:\.\d+)*): (.+?)\s*$", re.M)
PHASE_DELIVERY_PATHS = {"skill_roots", "agents_dir", "process_skill", "capabilities_script"}
PHASE_SHARED_PATHS = {"planning_dir", "acceptance_dir", "golden_dir", "components_catalog", "capabilities_target"}

BEGIN = b"<!-- dev-tools workflow routing -->"
END = b"<!-- /dev-tools workflow routing -->"
TRIAL = (
    "Register every proposed trial with `trial --new` as described in the "
    "process-phase trials reference."
)
GIT = ("git", "rev-parse", "--show-toplevel")
READER = """
import json, runpy, sys
module = runpy.run_path(sys.argv[1], run_name="_dvt_routing_reader")
loader = module.get("load_runtime_settings", module["load_settings"])
print(json.dumps([loader(), str(module["SETTINGS_FILE"])]))
"""


class Conflict(ValueError):
    """A selected route needs adopter action."""


class InvalidInput(ValueError):
    """An unsafe path or invalid settings document was supplied."""


class Route(NamedTuple):
    directory: Path
    policy: Path
    settings: dict
    source: str
    provider: str | None


def repository(path):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    proc = subprocess.run(GIT, cwd=path, env=env, capture_output=True, text=True)
    if proc.returncode:
        raise InvalidInput("choose an existing Git worktree")
    root = Path(proc.stdout.strip()).resolve()
    if Path.cwd().resolve() != root:
        active = subprocess.run(GIT, env=env, capture_output=True, text=True)
        if not active.returncode and Path(active.stdout.strip()).resolve() != root:
            raise Conflict("the project differs from the active Git worktree")
    return root


def inside(root, path):
    candidate = root / path
    resolved = candidate.resolve()
    if not resolved.is_relative_to(root):
        raise InvalidInput(f"path escapes its delivery root: {candidate}")
    return resolved


@lru_cache(maxsize=1)
def hook_code(script, source):
    """Reuse only the trusted implementation. Source bytes are part of the key."""
    api = runpy.run_path(str(script))
    if script.is_symlink() or script.read_bytes() != source:
        raise Conflict("routing installation changed while loading hooks")
    return api


def routing_hooks():
    script = Path(__file__).resolve().with_name("hook_setup.py")
    if script.is_symlink() or not script.is_file():
        raise Conflict("missing or redirected hook_setup.py in the routing installation")
    return hook_code(script, script.read_bytes())


def read_object(path):
    hooks = routing_hooks()
    try:
        return hooks["document"](path.read_bytes(), str(path))
    except (OSError, UnicodeError, ValueError) as error:
        raise InvalidInput(f"cannot read {path}: {type(error).__name__}") from error


def read_config(root):
    path = inside(root, SETTINGS)
    if not path.exists():
        return None
    return validate_config(read_object(path))


def validate_config(value):
    routes = value.get("delivery")
    providers = value.get("providers", {})
    if (set(value) - {WRITE_GUARD, "providers"} != {"version", "workflow", "delivery"}
            or (WRITE_GUARD in value and value[WRITE_GUARD] is not True)
            or type(value["version"]) is not int
            or value["version"] != 1 or value["workflow"] not in tuple(NAMESPACES)
            or not isinstance(routes, dict) or set(routes) != set(DISCOVERY)
            or any(item not in DELIVERY for item in routes.values())
            or not isinstance(providers, dict)
            or any(routes.get(client) != "plugin" or name not in NAMESPACES.values()
                   for client, name in providers.items())):
        raise InvalidInput(f"invalid workflow routing schema: {SETTINGS}")
    return value


def provider_settings(root, harness):
    """Read project enablement only. A downloaded copy says nothing about enablement."""
    flags = {}
    if harness == "claude":
        for name in (".claude/settings.json", ".claude/settings.local.json"):
            path = inside(root, name)
            if path.is_file():
                entries = read_object(path).get("enabledPlugins", {})
                if not isinstance(entries, dict):
                    raise InvalidInput(f"{name}: expected enabledPlugins object")
                flags.update(entries)
    else:
        path = inside(root, ".codex/config.toml")
        if path.is_file():
            try:
                with path.open("rb") as stream:
                    entries = tomllib.load(stream).get("plugins", {})
            except (tomllib.TOMLDecodeError, UnicodeError) as error:
                raise InvalidInput("cannot read .codex/config.toml") from error
            if not isinstance(entries, dict):
                raise InvalidInput("expected a Codex plugins table")
            flags = {key: row.get("enabled") if isinstance(row, dict) else None
                     for key, row in entries.items()}
    selected = {}
    for workflow, provider in NAMESPACES.items():
        current, legacy = f"{provider}@dvt", f"dvt-{workflow}@dvt"
        for key in (current, legacy):
            if key not in flags:
                continue
            # An upgrade may leave an explicitly disabled old spelling behind.
            if key == legacy and current in flags and flags[key] is False:
                continue
            if type(flags[key]) is not bool or provider in selected:
                raise InvalidInput(f"{harness}: invalid or duplicate provider setting for {key}")
            selected[provider] = flags[key]
    return selected


def gsd_archive(directory):
    """Recognize only GSD's versioned snapshots and archived phase folders."""
    if directory.is_symlink():
        return False
    entries = list(directory.iterdir())
    for entry in entries:
        if entry.is_symlink():
            return False
        if entry.is_file() and re.fullmatch(r"v\d+(?:\.\d+)*-(?:ROADMAP|REQUIREMENTS|MILESTONE-AUDIT)\.md", entry.name):
            continue
        if not entry.is_dir() or not re.fullmatch(r"v\d+(?:\.\d+)*-phases", entry.name):
            return False
        # Even a version-shaped name can belong to a live milestone with
        # notes or numbered records. Only numbered phase directories fit here.
        phases = list(entry.iterdir())
        if not phases or any(p.is_symlink() or not p.is_dir() or not re.fullmatch(r"\d+(?:\.\d+)*-.+", p.name)
                             for p in phases):
            return False
    return bool(entries)


def saved_route(root, *, editing=False, replacing=False):
    """Return the effective config and the state authorized to change it during a retry."""
    config = read_config(root)
    hooks = routing_hooks()
    receipt = inside(root, hooks["RECEIPT"])
    if not receipt.is_file():
        return config, None
    try:
        record, state = hooks["read_receipt"](receipt.read_bytes(), True)
    except ValueError as error:
        raise Conflict(str(error)) from error
    saved = validate_config(state["config"])
    if "previous" in record:
        if not editing:
            raise Conflict("workflow routing receipt conflicts with settings after interrupted apply; retry apply")
        prior = record["previous"]
        old = validate_config(prior["config"]) if prior else None
        if old and any(old["delivery"][client] == saved["delivery"][client] == "plugin"
                       and plugin_owner(old, client) != plugin_owner(saved, client) for client in DISCOVERY):
            if not replacing or config not in (old, saved):
                raise Conflict("interrupted provider change; retry with the original --replace-provider request")
            # Even after the settings write, only the previous binding can authorize this retry.
            return old, prior
        # Settings can already have switched. The old installation still owns
        # retirement until the final receipt replaces the transition.
        if config == old:
            return config, prior
        state = prior
    if config and config != saved:
        raise Conflict("workflow routing receipt conflicts with settings; reconcile routing first")
    return saved, state


def plugin_owner(config, client):
    """Before per-client bindings, only the workflow's original provider could install a route."""
    if config and config["delivery"][client] == "plugin":
        return config.get("providers", {}).get(client, NAMESPACES[config["workflow"]])
    return None


def selected_provider(root, client, bound, provider=None, *, legacy=None):
    flags = provider_settings(root, client)
    if flags.get(provider) is False:
        raise Conflict(f"{client}: provider {provider} is disabled")
    enabled = {name for name, value in flags.items() if value}
    if not bound and len(enabled) > 1:
        raise Conflict(f"{client}: multiple enabled providers; bind dvtp or dvtm with --{client}-provider")
    # Project settings are partial. They can disable the owner, never transfer its route.
    bound = bound or legacy or next(iter(enabled), None)
    if flags.get(bound) is False:
        raise Conflict(f"{client}: selected provider {bound} is not enabled")
    if provider and bound and provider != bound:
        raise Conflict(f"{client}: wrong provider {provider}; use the selected provider {bound}")
    return bound or provider


def project_route(root, *, harness=None, provider=None):
    """Return the saved or historical workflow and the selected providers, before defaults."""
    root = root.resolve()
    config, _ = saved_route(root)
    if harness is not None and harness not in DISCOVERY:
        raise InvalidInput("unknown workflow harness")
    providers = set()
    for client in (harness,) if harness else DISCOVERY:
        delivery = config["delivery"][client] if config else "plugin"
        if delivery != "plugin":
            if harness and (delivery == "disabled" or provider is not None):
                raise Conflict(f"{client}: plugin delivery is {delivery}")
            continue
        bound = config.get("providers", {}).get(client) if config else None
        selected = selected_provider(root, client, bound, provider if harness else None,
                                     legacy=plugin_owner(config, client))
        if selected:
            providers.add(selected)
    return project_workflow(root, config), providers


def project_workflow(root, config):
    """Honor the native sync sources and saved workflow before looking for unbound history."""

    # Only native workflow entries establish a sync choice. Both workflows
    # can legitimately sync the same review helper and component scripts.
    origins = set()
    receipt = inside(root, ".devtools-receipt.json")
    if receipt.is_file():
        files = read_object(receipt).get("files", {})
        if not isinstance(files, dict) or any(not isinstance(item, dict)
                                              or not isinstance(item.get("origin", ""), str)
                                              for item in files.values()):
            raise InvalidInput("invalid sync receipt")
        origins.update(item.get("origin") for item in files.values())
    sync = inside(root, ".devtools.toml")
    if sync.is_file():
        with sync.open("rb") as stream:
            mapping = tomllib.load(stream).get("sync", [])
        if not isinstance(mapping, list) or any(not isinstance(entry, dict)
                                                or not isinstance(entry.get("source"), str) for entry in mapping):
            raise InvalidInput("invalid sync source mapping")
        origins.update(str(Path(entry["source"])) for entry in mapping)
    modes = {mode for mode in NAMESPACES if origins & {
        f"skills/{mode}/process-phase", f"skills/{mode}/process-phase/SKILL.md"}}
    if "skills/phase/process-phase/scripts/phase_tool.py" in origins:
        modes.add("phase")
    if config:
        modes.add(config["workflow"])
    if len(modes) > 1:
        raise Conflict("conflicting phase and milestone deliveries; reconcile the workflow and sync receipt")
    if modes:
        return modes.pop()

    planning = ".planning"
    settings = inside(root, ".devtools/phase_tool.settings.json")
    if settings.is_file():
        planning = read_object(settings).get("planning_dir", planning)
    if not isinstance(planning, str) or not planning:
        raise InvalidInput("invalid planning_dir")
    folder = inside(root, planning)
    roadmap = inside(root, folder / "ROADMAP.md")
    # Milestone projects can also have a ROADMAP.md listing milestones.
    if ((folder / "STATE.md").is_file() or (folder / "phases").is_dir()
            or (roadmap.is_file() and PHASE_HEADING.search(roadmap.read_text(encoding="utf-8")))):
        modes.add("phase")
    milestones = folder / "milestones"
    if milestones.is_dir() and ("phase" not in modes or not gsd_archive(milestones)):
        modes.add("milestone")
    if len(modes) > 1:
        raise Conflict("ambiguous phase and milestone histories; bind the project's workflow first")
    return next(iter(modes), None)


def verified_provider(document):
    """Check the installation identity independently of the project's workflow."""
    version = document.get("version")
    parsed = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version) if isinstance(version, str) else None
    if (document.get("name") in NAMESPACES.values()
            and document.get("repository") == "https://github.com/vasiloglou/dev-tools"
            and parsed and tuple(map(int, parsed.groups())) >= MIN_ROUTING_VERSION):
        return document["name"]
    return None


def resolve_workflow(root, *, plugin=None, harness=None, requested=None):
    """Resolve an invocation without installing, converting or writing anything."""
    provider = None
    if plugin is not None:
        provider = verified_provider(read_object(inside(plugin.resolve(), ".claude-plugin/plugin.json")))
        if not provider:
            raise InvalidInput("unrecognized or obsolete workflow provider")
    mode, providers = project_route(root, harness=harness, provider=provider)
    if provider and providers and provider not in providers:
        raise Conflict(f"wrong provider {provider}; use the selected provider {', '.join(sorted(providers))}")
    if requested is not None and requested not in NAMESPACES:
        raise InvalidInput("expected phase or milestone")
    if mode and requested and requested != mode:
        raise Conflict(f"requested {requested} conflicts with the existing {mode} workflow")
    if mode or requested:
        return mode or requested
    if not provider and len(providers) == 1:
        provider, = providers
    for workflow, name in NAMESPACES.items():
        if name == provider:
            return workflow
    raise Conflict("choose phase or milestone; no unambiguous workflow default")


def provider_replacement(root, args, active, state, routes):
    """A binding change is one explicit transfer, independent of delivery and guard changes."""
    if len(args.replace_provider) != 1:
        raise InvalidInput("replace one client provider at a time")
    client, old, new = args.replace_provider[0]
    if client not in DISCOVERY or old not in NAMESPACES.values() or new not in NAMESPACES.values():
        raise InvalidInput("--replace-provider needs codex or claude and two names from dvtp and dvtm")
    if old == new:
        raise Conflict("choose distinct providers for replacement; omit --replace-provider for an update")
    owner = plugin_owner(active, client)
    if not owner:
        raise Conflict(f"{client}: provider replacement needs an active plugin route")
    if owner != old:
        raise Conflict(f"{client}: expected {old}, but the saved provider is {owner}; inspect the binding")
    if routes != active["delivery"]:
        raise Conflict("change delivery separately from provider replacement")
    if args.write_guard is not None and args.write_guard != active.get(WRITE_GUARD, False):
        raise Conflict("change the write guard separately from provider replacement")
    if (not state or state["config"] != active
            or set(state["handlers"]) != {name for name, delivery in routes.items() if delivery != "disabled"}):
        raise Conflict(f"{client}: restore the matching routing ownership receipt before replacement")
    if getattr(args, f"{client}_provider") not in (None, new):
        raise Conflict(f"{client}: provider choice conflicts with replacement")
    flags = provider_settings(root, client)
    if new not in flags and any(flags.values()):
        raise Conflict(f"{client}: replacement provider {new} is not enabled in project settings")
    return client, new


def chosen_config(root, args, previous, state):
    mode = project_workflow(root, previous)
    # A receipt still constrains the workflow and provider if the opt-in
    # disappears. It cannot re-enable a client or guard on its own.
    active = previous if (root / SETTINGS).is_file() else None
    if args.action == "doctor":
        if active is None:
            raise Conflict("workflow routing has not been set up in this worktree")
        return active
    if mode and mode != args.workflow:
        raise Conflict(f"requested {args.workflow} conflicts with the existing {mode} workflow")
    routes = {
        name: getattr(args, name) or (active["delivery"][name] if active else "disabled")
        for name in DISCOVERY
    }
    replacement = provider_replacement(root, args, active, state, routes) if args.replace_provider else None
    if not active and all(value == "disabled" for value in routes.values()):
        raise Conflict("select at least one active harness")
    config = {"version": 1, "workflow": args.workflow, "delivery": routes}
    for client, delivery in routes.items():
        choice = getattr(args, f"{client}_provider", None)
        if delivery != "plugin":
            if choice:
                raise InvalidInput(f"{client}: provider supplied for {delivery} delivery")
            continue
        owner = plugin_owner(previous, client)
        if replacement and client == replacement[0]:
            config.setdefault("providers", {})[client] = replacement[1]
            continue
        if choice and owner and choice != owner:
            raise Conflict(f"{client}: provider conflicts with the saved binding {owner}")
        bound = (previous or {}).get("providers", {}).get(client)
        if bound or choice:
            config.setdefault("providers", {})[client] = bound or choice
    guard = args.write_guard if args.write_guard is not None else (active or {}).get(WRITE_GUARD)
    if guard:
        config[WRITE_GUARD] = True
    return config


def plugin_install(root, harness, workflow, requested, *, bound=None, legacy=None, diagnostics=None, inputs=None):
    invoking = None
    if harness == "claude" and os.environ.get("CLAUDE_PLUGIN_ROOT"):
        calling_plugin = Path(os.environ["CLAUDE_PLUGIN_ROOT"]).resolve()
        if Path(__file__).resolve() == calling_plugin / "skills/workflow-routing/scripts/setup.py":
            invoking = calling_plugin
    if requested and invoking and requested.resolve() != invoking:
        raise Conflict(f"{harness}: explicit root conflicts with the invoking plugin")
    if not requested and invoking is None:
        raise Conflict(f"{harness}: supply --{harness}-plugin-root for the installed workflow")
    installed = requested.resolve() if requested else invoking
    directory = installed / "skills/process-phase"
    if inputs is not None:
        remember_delivery(inputs, installed, directory, workflow, harness, plugin=True)
    manifest = inside(installed, ".claude-plugin/plugin.json")
    if manifest != installed / ".claude-plugin/plugin.json":
        raise InvalidInput(f"{harness}: redirected plugin manifest")
    try:
        document = read_object(manifest)
    except InvalidInput as error:
        raise Conflict(f"{harness}: cannot read the selected plugin manifest") from error
    version = document.get("version", "")
    if document.get("name") in ("dvt-phase", "dvt-milestone"):
        raise Conflict(f"{harness}: obsolete plugin {document['name']}; install {NAMESPACES[workflow]}@dvt first")
    provider = verified_provider(document)
    if not provider:
        raise Conflict(f"{harness}: incompatible or obsolete plugin at {manifest}")
    selected_provider(root, harness, bound, provider, legacy=legacy)
    check_launcher(installed, "bin/dvt-python", harness)
    for relative in route_files(workflow, harness, plugin=True):
        expected = directory.parent / relative
        path = inside(installed, expected)
        if path != expected:
            raise InvalidInput(f"{harness}: redirected plugin file: {relative}")
        if not path.is_file() or not path.stat().st_size:
            raise Conflict(f"{harness}: plugin delivery is incomplete: {relative}")
        if path.name == "SKILL.md":
            check_plugin_skill(path, provider, harness)
        if path.name == "openai.yaml":
            name = path.parent.parent.name
            implicit = name == "route-roadmap-phase" or (name == "process-phase" and provider == "dvtm")
            if path.read_text().split() != ["policy:", "allow_implicit_invocation:", str(implicit).lower()]:
                raise Conflict(f"{harness}: incompatible invocation policy: {relative}")
        if path.name == "routing-planning-root.md" and path.read_text().strip() != ".planning":
            raise Conflict(f"{harness}: incompatible plugin planning_dir: {relative}")
    print(f"{harness}: plugin {provider} {version} ({'explicit' if requested else 'invoking root'})",
          file=diagnostics)
    return installed, directory, inside(root, POLICY), provider


def check_launcher(root, relative, harness):
    launcher = inside(root, relative)
    if (launcher != root / relative or not launcher.is_file() or not launcher.stat().st_size
            or not os.access(launcher, os.X_OK)):
        raise Conflict(f"{harness}: missing or unusable launcher: {relative}")
    return launcher


def header_scalar(value):
    """Use the builder's one-line scalar grammar, including comments outside quotes."""
    if value.startswith(("'", '"')):
        match = re.fullmatch(r"""('(?:[^']|'')+'|"(?:[^"\\]|\\.)+")(?: +#.*)?""", value)
        if not match:
            raise ValueError("invalid quoted scalar")
        return json.loads(match[1]) if value.startswith('"') else match[1][1:-1].replace("''", "'")
    value = re.sub(r" +#.*", "", value)
    if (not value or value[0] in "#&*!|>{[%,@`]}" or ": " in value or value.endswith(":")
            or value.startswith(("- ", "? "))):
        raise ValueError("expected a simple scalar")
    return value


def routing_fields(header):
    """Read the builder's closed subset for routed entries. None allows list grants."""
    fields = {}
    lines = []
    for line in header.splitlines():
        if "\t" in line:
            raise ValueError("tab in header")
        if line.strip() and not line.lstrip(" ").startswith("#"):
            lines.append(line.rstrip(" "))
    lines.reverse()
    while lines:
        match = re.fullmatch(r"([a-z][a-z-]*) *: +(.*)", lines.pop())
        if not match or match[1] in fields:
            raise ValueError("ambiguous field")
        key, raw = match.groups()
        value = re.sub(r"(?:^| +)#.*", "", raw)
        if key == "description" and re.fullmatch(r"[>|][+-]?", value):
            if not lines or not lines[-1].startswith(" "):
                raise ValueError("missing description")
            indent = re.match(" +", lines[-1])[0]
            while lines and lines[-1].startswith(indent):
                lines.pop()
        elif key == "disable-model-invocation":
            if value not in ("true", "false"):
                raise ValueError("expected a boolean")
        elif key in ("name", "description", "argument-hint", "allowed-tools"):
            value = header_scalar(raw)
        else:
            raise ValueError("unexpected field")
        fields[key] = value
    return fields


def valid_invocation(fields, name, provider):
    explicit = name in ("workflow-routing", PHASE_ENTRIES["phase"]) or (
        name == "process-phase" and provider == "dvtp")
    if (fields.get("disable-model-invocation", "false") == "true") != explicit:
        return False
    tools = fields.get("allowed-tools")
    if name == PHASE_ENTRIES["phase"]:
        return tools is not None and hashlib.sha256(tools.encode()).hexdigest() == ROADMAP_TOOLS
    if name == "route-roadmap-phase":
        return tools == INTAKE_TOOLS
    return tools is None


def check_plugin_skill(path, provider, harness):
    """A renamed manifest cannot turn another installation's entries into this provider's."""
    name = path.parent.name
    text = path.read_text(encoding="utf-8")
    header, _, body = text.removeprefix("---\n").partition("\n---\n")
    identity = f"{harness}: provider or skill identity mismatch: {name}/SKILL.md"
    if not text.startswith("---\n") or not body.lstrip().startswith(f"> **Installed from the `{provider}` plugin.**"):
        raise Conflict(identity)
    try:
        fields = routing_fields(header)
        if not valid_invocation(fields, name, provider):
            raise ValueError("unexpected grant or invocation control")
    except ValueError as error:
        raise Conflict(f"{harness}: incompatible invocation policy: {name}/SKILL.md") from error
    if fields.get("name") != name or "description" not in fields:
        raise Conflict(identity)
    if name == "process-phase" and any(
        f"`{provider}:{entry}`" not in body for entry in PHASE_ENTRIES.values()
    ):
        raise Conflict(f"{harness}: incompatible provider links in process-phase")


def sync_install(root, harness, workflow, *, inputs=None):
    receipt = inside(root, ".devtools-receipt.json")
    if not receipt.is_file():
        raise Conflict(f"{harness}: sync delivery is missing; apply dev-tools sync first")
    files = read_object(receipt).get("files", {})
    if not isinstance(files, dict):
        raise Conflict(f"{harness}: sync receipt has no file inventory")
    origin = f"skills/{workflow}/process-phase/SKILL.md"
    candidates = [
        Path(path).parent for path, record in files.items()
        if isinstance(record, dict) and record.get("origin") == origin
        and any(Path(path).is_relative_to(prefix) for prefix in DISCOVERY[harness])
    ]
    if len(candidates) != 1:
        raise Conflict(f"{harness}: expected one synced {workflow} workflow; reconcile the sync receipt")
    skill = inside(root, candidates[0])
    if inputs is not None:
        remember_delivery(inputs, root, skill, workflow, harness, plugin=False)
    launcher = check_launcher(root, ".devtools/bin/dvt-python", harness)
    record = files.get(".devtools/bin/dvt-python")
    if (not isinstance(record, dict) or record.get("origin") != "devtools/dvt-python"
            or record.get("sha256") != hashlib.sha256(launcher.read_bytes()).hexdigest()):
        raise Conflict(f"{harness}: synced dvt-python differs from its receipt; apply dev-tools sync")
    for relative in route_files(workflow, harness):
        delivered = candidates[0].parent / relative
        path = inside(root, delivered)
        record = files.get(delivered.as_posix())
        if (not path.is_file() or not isinstance(record, dict)
                or record.get("origin") != route_origin(workflow, relative)
                or hashlib.sha256(path.read_bytes()).hexdigest() != record.get("sha256")):
            raise Conflict(f"{harness}: synced delivery differs from its receipt: {delivered}; apply dev-tools sync")
    policy = skill / "references/project.md"
    if not policy.exists():
        policy = root / POLICY
    return root, skill, inside(root, policy)


def route_files(workflow, harness, *, plugin=False):
    yield from (f"{name}/SKILL.md" for name in ROUTE_SKILLS[workflow])
    yield from (f"workflow-routing/scripts/{name}.py" for name in ("setup", "hook_setup", "prompt"))
    yield "process-phase/scripts/review_tool.py"
    if plugin:
        entry = PHASE_ENTRIES[workflow]
        yield f"{entry}/SKILL.md"
        if harness == "codex":
            yield "process-phase/agents/openai.yaml"
        if workflow == "milestone":
            yield f"{entry}/references/routing-planning-root.md"
            yield f"{entry}/scripts/review_tool.py"
        else:
            yield f"{entry}/scripts/phase_tool.py"
            yield f"{entry}/scripts/gates.json"
            if harness == "codex":
                yield f"{entry}/agents/openai.yaml"
    if workflow == "milestone":
        yield "process-phase/references/routing-planning-root.md"
    else:
        yield "process-phase/scripts/phase_tool.py"
        yield "process-phase/scripts/gates.json"
        if harness == "codex":
            if not plugin:
                yield "process-phase/agents/openai.yaml"
            yield "route-roadmap-phase/agents/openai.yaml"


def route_origin(workflow, path):
    skill = path.split("/", 1)[0]
    return f"skills/{workflow}/{path}" if skill in {"process-phase", "start-milestone", "process-milestone"} else f"skills/{path}"


def read_runtime_settings(root, script):
    try:
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-c", READER, str(script)],
            cwd=root, capture_output=True, text=True, timeout=15,
        )
        if result.returncode:
            raise ValueError
        values, source = json.loads(result.stdout)
        if not isinstance(values, dict) or not isinstance(source, str):
            raise ValueError
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        raise Conflict(f"cannot determine effective settings from {script}") from error
    return values, source


def runtime_settings(root, skill_root, artifact, workflow):
    review_script = inside(artifact, skill_root / "scripts/review_tool.py")
    review, review_source = read_runtime_settings(root, review_script)
    shared = {f"review.{key}": value for key, value in review.items()}
    sources = [review_source]
    if workflow == "phase":
        phase_script = inside(artifact, skill_root / "scripts/phase_tool.py")
        settings, source = read_runtime_settings(root, phase_script)
        sources.append(source)
        # A synced phase reader matches changed rule paths literally against
        # process_skill. A missing, aliased or absolute path silently skips them.
        if artifact == root and settings["process_skill"] != skill_root.relative_to(root).as_posix():
            raise Conflict(f"process_skill in {source} must match the synced process-phase directory")
        for key in PHASE_DELIVERY_PATHS:
            value = settings[key]
            paths = value if isinstance(value, list) else [value]
            for path in filter(None, paths):
                inside(root, path)
        for key, value in settings.items():
            if key in PHASE_SHARED_PATHS:
                shared[key] = str(inside(root, value).relative_to(root))
            elif key not in PHASE_DELIVERY_PATHS:
                shared[key] = value
    else:
        marker = inside(artifact, skill_root / "references/routing-planning-root.md")
        root_name = marker.read_text(encoding="utf-8").strip()
        if not root_name:
            raise Conflict(f"empty planning_dir marker: {marker}")
        shared["planning_dir"] = str(inside(root, root_name).relative_to(root))
    return shared, ", ".join(sources)


def plugin_route(root, config, previous, harness, requested, action, *, inputs=None):
    """Validate the selected provider before saving a binding supported by its companion."""
    workflow = config["workflow"]
    bound = config.get("providers", {}).get(harness)
    installation = plugin_install(
        root, harness, workflow, requested, bound=bound, legacy=plugin_owner(previous, harness),
        diagnostics=sys.stderr if action == "inspect" else None, inputs=inputs,
    )
    _, directory, _, provider = installation
    companion = directory.parent / "workflow-routing/scripts/prompt.py"
    if b"# dev-tools routing-providers-v1" in companion.read_bytes().splitlines()[:2]:
        if action in ("preview", "apply"):
            config.setdefault("providers", {})[harness] = provider
    elif bound or provider != NAMESPACES[workflow]:
        # Old single-provider companions reject a config with extra keys.
        raise Conflict(f"{harness}: update the companion for provider binding support")
    return installation


def active_routes(root, config, args, previous, *, inputs=None):
    routes = {}
    workflow = config["workflow"]
    inspecting = args.action == "inspect"
    entry = Path(__file__).resolve()
    clients = (args.harness,) if inspecting else DISCOVERY
    for harness in clients:
        delivery = config["delivery"][harness]
        requested = getattr(args, f"{harness}_plugin_root", None)
        if requested and delivery != "plugin":
            raise InvalidInput(f"{harness}: plugin root supplied for {delivery} delivery")
        if delivery == "disabled":
            continue
        if delivery == "plugin":
            artifact, directory, policy, provider = plugin_route(
                root, config, previous, harness, entry.parents[3] if inspecting else requested, args.action,
                inputs=inputs,
            )
            names = set(ROUTE_SKILLS["phase"] + ROUTE_SKILLS["milestone"]) | set(PHASE_ENTRIES.values())
        else:
            provider = None
            artifact, directory, policy = sync_install(root, harness, workflow, inputs=inputs)
            names = ROUTE_SKILLS[workflow]
        if inspecting and entry != directory.parent / "workflow-routing/scripts/setup.py":
            raise Conflict("invoke inspection through the selected workflow-routing script")
        for prefix in DISCOVERY[harness]:
            for name in names:
                other = root / prefix / name / "SKILL.md"
                local = directory.parent / name / "SKILL.md"
                if other.is_file() and (delivery == "plugin" or other.resolve() != local.resolve()):
                    raise Conflict(f"{harness}: competing local workflow skill in {prefix}/{name}")
        if not inside(artifact, directory / "SKILL.md").is_file() or not policy.is_file():
            raise Conflict(f"{harness}: workflow skill or project policy is missing")
        settings, source = runtime_settings(root, directory, artifact, workflow)
        routes[harness] = Route(directory, policy, settings, source, provider)
    if len(routes) == 2:
        codex, claude = routes["codex"], routes["claude"]
        if codex.policy != claude.policy:
            raise Conflict("project policy paths differ between Codex and Claude Code")
        differing = sorted(key for key in codex.settings.keys() | claude.settings.keys()
                           if codex.settings.get(key) != claude.settings.get(key))
        if differing:
            raise Conflict(f"effective settings differ ({', '.join(differing)}): {codex.source} and {claude.source}")
    return routes


UNSELECTED = "the invoking setup script is not a selected installation; run setup from the active delivery"


def check_retirement(root, previous, client, entry):
    """A disappearing route has no target locator. Verify its old delivery through the caller."""
    workflow = previous["workflow"]
    if previous["delivery"][client] == "sync":
        _, directory, _ = sync_install(root, client, workflow)
        if entry != directory.parent / "workflow-routing/scripts/setup.py":
            raise Conflict(UNSELECTED)
    else:
        installed = entry.parents[3]
        if (entry != installed / "skills/workflow-routing/scripts/setup.py"
                or not (installed / ".claude-plugin/plugin.json").is_file()):
            raise Conflict(UNSELECTED)
        plugin_install(root, client, workflow, installed, bound=previous.get("providers", {}).get(client),
                       legacy=plugin_owner(previous, client))


def check_invoking_plugin(root, previous, config, routes, args, changed, hooks):
    entry = Path(__file__).resolve()
    selected = {client for client, route in routes.items()
                if entry == route.directory.parent / "workflow-routing/scripts/setup.py"}
    if args.readiness and args.sync_root and entry == args.sync_root.resolve() / "skills/workflow-routing/scripts/setup.py":
        selected.update(client for client, route in routes.items() if not route.provider)
    if args.replace_provider and args.replace_provider[0][0] not in selected:
        raise Conflict("run setup from the replacement installation for the selected client")
    old = previous["delivery"] if previous else {}
    retired = {client for client, delivery in old.items()
               if delivery != "disabled" and delivery != config["delivery"][client]}
    for client in sorted(retired):
        check_retirement(root, previous, client, entry)
    if not retired and not selected:
        # A source checkout can exercise the initial read-only preview.
        if args.action == "preview" and not previous and not (entry.parents[3] / ".claude-plugin/plugin.json").exists():
            return
        if not routes and (args.action == "doctor" or not changed):
            return
        raise Conflict(UNSELECTED)
    if args.action == "doctor":
        return
    # Replacing a shared companion or guard also affects retained clients.
    # Require explicit selection of each other delivery on that invocation.
    for client in routes.keys() - selected:
        delivery = config["delivery"][client]
        if (old.get(client) == delivery and getattr(args, client) != delivery
                and (hooks["COMPANION"] in changed or hooks["DESTINATIONS"][client] in changed)):
            raise Conflict(f"{client}: select --{client} {delivery} to update its routing hooks")


def original(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise InvalidInput(f"unsafe routing file: {path.name}")
    try:
        return path.read_bytes(), stat.S_IMODE(path.stat().st_mode)
    except FileNotFoundError:
        return b"", None


def remember_inputs(inputs, base, names):
    """Keep the first bytes, mode and resolved destination of each read-only planner input."""
    for name in names:
        path = base / name
        if path not in inputs:
            resolved = inside(base, path)
            inputs[path] = (resolved, original(resolved))


def remember_delivery(inputs, artifact, directory, workflow, harness, *, plugin):
    skills = directory.parent
    files = [skills / relative for relative in route_files(workflow, harness, plugin=plugin)]
    if plugin:
        files.extend([artifact / ".claude-plugin/plugin.json", artifact / "bin/dvt-python"])
    else:
        files.extend([artifact / ".devtools/bin/dvt-python", directory / "references/project.md",
                      directory / "scripts/review_tool.settings.json"])
        if workflow == "phase":
            files.append(directory / "scripts/phase_tool.settings.json")
    remember_inputs(inputs, artifact, files)


def recheck_inputs(root, inputs):
    for path, (resolved, before) in inputs.items():
        if path.resolve() != resolved or original(resolved) != before:
            name = path.relative_to(root) if path.is_relative_to(root) else path.name
            raise Conflict(f"file changed during apply: {name}; rerun preview")


def instruction_lines(content, *, imports=False):
    """Yield original offsets, lines and block starts outside Markdown code."""
    fence = None
    comment = False
    offset = 0
    # Track content indentation and marker type for list and quote containers.
    containers = []
    empty_item = None
    paragraph = False
    quote = re.compile(rb" {0,3}> ?")
    bullet = re.compile(rb" {0,3}(?:[-+*]|[0-9]{1,9}[.)])(?= |$)")
    interrupting_item = re.compile(rb" {0,3}(?:[-+*]|0{0,8}1[.)]) +\S")
    heading = re.compile(rb" {0,3}#{1,6}(?: |$)")
    opener = re.compile(rb" {0,3}(`{3,}(?!`)(?=[^`]*$)|~{3,})")
    thematic = re.compile(rb" {0,3}([-*_])(?: *\1){2,} *")
    for line in content.splitlines(keepends=True):
        ordinary = line.rstrip(b"\r\n").expandtabs(4)
        lazy = False
        for depth, (width, kind) in enumerate(containers):
            if width is None and (prefix := quote.match(ordinary)):
                ordinary = ordinary[prefix.end():]
            elif width and (ordinary.startswith(b" " * width) if ordinary.strip() else depth != empty_item):
                ordinary = ordinary[width:]
            else:
                # A paragraph can continue without the container prefix unless
                # the new line interrupts it with a different block.
                item = bullet.match(ordinary)
                sibling = item and item[0][-1:] == kind
                if paragraph and ordinary.strip() and not (
                    quote.match(ordinary) or sibling or interrupting_item.match(ordinary)
                    or heading.match(ordinary) or thematic.fullmatch(ordinary)
                    or opener.match(ordinary) or re.match(rb" {0,3}<!--", ordinary)
                ):
                    if item:
                        # A different marker may continue the same paragraph
                        # without carrying the old indentation into later blocks.
                        del containers[depth:]
                    lazy = True
                    break
                # A fence cannot outlive its list item or blockquote. Blank
                # lines continue list items but need a marker inside quotes.
                del containers[depth:]
                comment = False
                fence = None
                paragraph = False
                break
        # Only the first continuation of an empty item must be nonblank.
        empty_item = None
        if fence is None and not comment:
            # Thematic breaks take precedence over list markers at every depth.
            while not thematic.fullmatch(ordinary):
                if prefix := quote.match(ordinary):
                    containers.append((None, b">"))
                    ordinary = ordinary[prefix.end():]
                elif prefix := bullet.match(ordinary):
                    if paragraph and not interrupting_item.match(ordinary):
                        break
                    rest = ordinary[prefix.end():]
                    if not rest.strip():
                        empty_item = len(containers)
                    spaces = len(rest) - len(rest.lstrip(b" "))
                    # An empty item or indented code uses one column of padding.
                    padding = spaces if rest.strip() and spaces <= 4 else 1
                    containers.append((prefix.end() + padding, prefix[0][-1:]))
                    ordinary = rest[padding:]
                else:
                    break
                paragraph = False
        # HTML comments end paragraphs in both files. Only the routing
        # writer needs the original opening line to recognize its delimiters.
        if fence is None and (comment or re.match(rb" {0,3}<!--", ordinary)):
            if not imports and not comment:
                yield offset, line, True
            end = ordinary.find(b"-->")
            comment = end < 0
            paragraph = False
            if comment:
                offset += len(line)
                continue
            # The tail is inline text, never a new block opener.
            tail = ordinary[end + 3:]
            if imports and tail.strip():
                yield offset, tail + b"\n", True
            offset += len(line)
            continue
        if fence is not None:
            closing = ordinary.strip(b" ")
            if (not ordinary.startswith(b"    ") and len(closing) >= len(fence)
                    and not closing.strip(fence[:1])):
                fence = None
        elif marker := opener.match(ordinary):
            fence = marker[1]
            paragraph = False
        elif paragraph or not ordinary.startswith((b"    ", b"\t")):
            underline = paragraph and not lazy and re.fullmatch(rb" {0,3}(?:=+|-+) *", ordinary)
            boundary = (not ordinary.strip() or heading.match(ordinary)
                        or thematic.fullmatch(ordinary) or underline)
            yield offset, ordinary + b"\n" if imports else line, not paragraph or bool(boundary)
            paragraph = not boundary
        offset += len(line)
    if comment:
        raise Conflict("close the HTML comment before applying routing guidance")
    if fence is not None:
        raise Conflict("close the Markdown code fence before applying routing guidance")


def section_offsets(agents):
    boundaries = []
    for offset, line, _ in instruction_lines(agents):
        label = line.strip()
        if label.startswith((b"<!-- dev-tools workflow routing", b"<!-- /dev-tools workflow routing")):
            if label not in (BEGIN, END):
                raise Conflict("malformed routing delimiter in AGENTS.md")
            boundaries.append((label, offset + line.index(label)))
    if not boundaries:
        return None
    if [label for label, _ in boundaries] != [BEGIN, END]:
        raise Conflict("malformed, duplicate or out-of-order routing sections in AGENTS.md")
    return boundaries[0][1], boundaries[1][1] + len(END)


def claude_imports(content):
    # A code span may continue on a following line within the same paragraph.
    visible_lines = bytearray()
    for _, raw, block_start in instruction_lines(content, imports=True):
        if block_start:
            visible_lines.extend(b"\n\n")
        visible_lines.extend(raw)
    # Definitions can precede a paragraph but cannot interrupt one. Consume
    # only complete definitions, including a destination or title on the next line.
    reference = re.compile(
        rb""" {0,3}\[(?!\s*\])(?:[^\[\]\\]|\\.){1,999}\]: *(?:\n *)?"""
        rb"""(?:<(?:[^<>\\\n]|\\.)*>|[^\s<>]+)"""
        rb"""(?s:(?:(?: +| *\n *)(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|\((?:[^()\\]|\\.)*\)))?) *(?:\n|$)""")
    for line in re.split(rb"\n[ ]*\n", bytes(visible_lines)):
        line = line.lstrip(b"\n")
        pos = 0
        while definition := reference.match(line, pos):
            pos = definition.end()
        line = line[pos:]
        # Pair maximal runs of equal length. Shorter runs are code content.
        spans = list(re.finditer(rb"`+", line))
        following = {}
        pairs = {}
        for mark in reversed(spans):
            width = len(mark[0])
            before = mark.start()
            while before and line[before-1:before] == b"\\":
                before -= 1
            # Outside a span a backslash escapes only the first backtick.
            # Inside it, every backslash is literal, including before a closer.
            escaped = (mark.start() - before) % 2
            if width - escaped in following:
                pairs[mark.start() + escaped] = following[width - escaped]
            following[width] = mark.end()
        visible, start = [], 0
        # Consume the first opener, so backticks in a comment and comment
        # markers in a code span cannot hide later imports.
        for token in re.finditer(rb"<!--|`+", line):
            opening = token.start()
            if opening < start:
                continue
            if token[0] == b"<!--":
                before = opening
                while before and line[before-1:before] == b"\\":
                    before -= 1
                if (opening - before) % 2:
                    continue
                end = line.find(b"-->", token.start() + 2)
                if end < 0:
                    continue
                end += 3
            else:
                end = pairs.get(opening) or pairs.get(opening + 1)
                if end is None:
                    continue
            visible.append(line[start:opening])
            start = end
        line = b" ".join([*visible, line[start:]])
        yield from re.finditer(rb"(?<![\w@/(])@(?:\./)?AGENTS\.md(?=$|\s|`)", line)


OLD_GND_FIRST = ("Use GND first unless the project selects Legacy. For a fast-lane fix changing a rule or constraint, "
             "run `phase_tool.py adoption --fast-lane ID --permit first|extend|new` with one action. "
             "Follow the returned skill for that decision only. Prove one example and a refusal. "
             "Skip this for purely procedural edits.")


PRIOR_GND_FIRST = ("Use GND first unless the project selects Legacy. For a fast-lane Boolean decision run "
             "`phase_tool.py adoption --fast-lane ID --permit first|extend|new --rule ID FILE.py:FUNCTION FACT=true|false` "
             "with one action and the required value. Follow the returned skill and stage the rule with its consumer. "
             "For other decisions follow GND-first in components/references/rules.md. Skip procedural edits.")


GND_FIRST = ("Use GND first unless the project selects Legacy. Before coding, declare each changed business "
             "decision and consumer or explain why the work is procedural. For fast-lane Boolean decisions run "
             "`phase_tool.py adoption --fast-lane ID --permit first|extend|new --rule ID FILE.py:FUNCTION FACT=true|false` "
             "with one action. Follow the returned skill. Before finishing, check the diff for undeclared decisions "
             "and repeat the command with --verify in isolation. See GND-first in components/references/rules.md.")


def render_guidance(root, config, routes, agents, claude, *, legacy=False):
    section = section_offsets(agents)
    begin, end = section or (len(agents), len(agents))
    outside = agents[:begin] + agents[end:]
    if not routes:
        # An existing Claude import may belong to the adopter.
        return outside, claude
    workflow = config["workflow"]
    lines = [
        "Use the route for the current harness. Open the owning skill before gathering task evidence "
        "or taking workflow actions. Read the installed owning skill in its own tool call and wait for the result. "
        "Read the entire skill, then follow its procedure and the repository policy.",
        "Read each authoritative file in a separate tool call from its exact path. This includes project policy, "
        "plans, specs, approval records, current state and user-supplied local inputs. Use the native file reader "
        "or a standalone command such as `cat PATH` and wait for the result before acting or answering. "
        "Give a workflow's prescribed inspection or status command its own call too. Keep these calls separate "
        "from discovery, searches, pipelines, conditionals and other commands. "
        "Use the same direct reads when answering read-only questions.",
    ]
    for harness, route in routes.items():
        if route.provider:
            execution = "process-phase" if legacy else PHASE_ENTRIES[workflow]
            skill = lambda name: f"`{route.provider}:{name}`"
        else:
            execution = "process-phase"
            skill = lambda name: f"`{route.directory.parent.relative_to(root) / name / 'SKILL.md'}`"
        line = f"- {harness}:"
        if workflow == "phase":
            line += f" If the owner explicitly invokes {skill(execution)}, open it first and follow its gates."
            line += f" For requests to start, resume or advance a roadmap phase, open {skill('route-roadmap-phase')} for read-only intake."
        else:
            line += (f" For milestone planning or resumption of a plan, open {skill('start-milestone')}. "
                     f"For a named milestone run, open {skill('process-milestone')}. "
                     f"For a numbered phase, open {skill(execution)}.")
        line += (f" For issue triage, PR review and hand-off, open {skill('handle-issue')}, "
                 f"{skill('review-pr')} and {skill('dev-handoff')} respectively "
                 f"when installed. For takeover, open {skill('dev-takeover')} when installed. "
                 f"Follow `{route.policy.relative_to(root)}`.")
        lines.append(line)
    lines.append(GND_FIRST)
    lines.append("Follow applicable subtree instructions and project lanes. Explicit read-only requests "
                 "for current repository or phase facts can be answered directly from the relevant files.")
    if workflow == "phase":
        lines.append(TRIAL)
    block = BEGIN + b"\n" + "\n".join(lines).encode() + b"\n" + END
    if workflow == "phase" and any(
        TRIAL.encode() in b" ".join(b" ".join(line for _, line, _ in instruction_lines(doc, imports=is_claude)).split())
        for doc, is_claude in ((outside, False), (claude, True))
    ):
        block = block.replace((TRIAL + "\n").encode(), b"")
    if section:
        agents = agents[:begin] + block + agents[end:]
    else:
        agents += (b"" if not agents else b"\n" if agents.endswith(b"\n") else b"\n\n") + block + b"\n"
    imports = list(claude_imports(claude))
    if len(imports) > 1:
        raise Conflict("ambiguous AGENTS.md imports in CLAUDE.md")
    if not imports:
        claude += (b"" if not claude else b"\n" if claude.endswith(b"\n") else b"\n\n") + b"@AGENTS.md\n"
    return agents, claude


def check_prior_guidance(root, previous, routes, before, proposed, pending):
    """Recognize the original workflow-only instructions and the bound canonical entries."""
    agents = before["AGENTS.md"][0]
    if pending and agents == proposed:
        return
    prior = {client: route._replace(provider=plugin_owner(previous, client))
             for client, route in routes.items()}
    for legacy in (False, True) if "providers" not in previous else (False,):
        expected, _ = render_guidance(root, previous, prior, agents, before["CLAUDE.md"][0], legacy=legacy)
        # Provider changes also accept the exact managed block shipped before GND-first.
        if agents in (expected, expected.replace(GND_FIRST.encode(), PRIOR_GND_FIRST.encode(), 1),
                      expected.replace(GND_FIRST.encode(), OLD_GND_FIRST.encode(), 1),
                      expected.replace((GND_FIRST + "\n").encode(), b"", 1)):
            return
    raise Conflict("AGENTS.md: restore the previous managed guidance before changing providers")


def atomic_write(path, content, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(content)
            if mode is None:
                mask = os.umask(0o077)
                os.umask(mask)
                mode = 0o644 & ~mask
            os.fchmod(out.fileno(), mode)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


OFFER = ("Review optional setup with preview --readiness for feature choices, component scope and catalog, "
         "graph, ownership, commit hook, CI, capture and trials.")
GUIDE = (
    "Approval updates routing guidance, its receipt, companion and managed handlers only.",
    "SessionStart needs a trusted external release, separate local permission and verified client firing.",
    "Guided actions below need independent approval. No trial, producer, CI or Git hook will be installed.",
    "Scope source roots in components_index.settings.json. Review the component catalog and graph, "
    "then run components_index.py --check --strict. Starter coverage is unverified.",
    "Choose ownership policy, project rules and reachability with the owner. Inspect the protected target.",
    "Review install.py --doctor before commit hook setup. Preserve custom wiring. Configure CI to run "
    "check.py --range against the integration base on pull requests.",
    "Review attribution and capture with coders. Inspect effective submit and stop producers before adding "
    "either. Leave trials off until separately authorized.",
    "Resolve blocked choices and acknowledge each selected release with feature_choices.py preview and apply.",
)
CHOICES = ".devtools/feature-choices.json"


def readiness_plan(root, args, config, routes, inputs, hooks):
    if not args.readiness:
        if any(value is not None for value in (args.target, args.approve, args.sync_root)):
            raise InvalidInput("use --readiness for approval, integration target and sync release")
        return None, None
    if args.action == "apply" and not args.approve or args.action == "preview" and args.approve:
        raise Conflict("preview --readiness first, then apply with --approve TOKEN")
    if bool(args.sync_root) != ("sync" in config["delivery"].values()):
        raise Conflict("select enabled clients and supply --sync-root for sync delivery only")
    content, mode = inputs[root / hooks["RECEIPT"]][1]
    _, current = hooks["read_receipt"](content, mode is not None)
    saved = (current or {}).get("startup", {})
    target = args.target if args.target is not None else saved.get("target", "HEAD")
    startup = dict(target=target, releases={}, groups={})
    remember_inputs(inputs, root, [CHOICES, ".devtools/commit-checks.settings.json", ".devtools/ontology-policy.json",
                                  ".devtools/reachability.json", ".devtools/reach-upgrade.json",
                                  ".devtools/components_index.settings.json", ".devtools/coders_tool.settings.json"])
    # Run only the invoking release's readers. Other selected roots are data.
    invoking = Path(__file__).resolve().parents[3]
    if invoking.is_relative_to(root) or root.is_relative_to(invoking):
        raise Conflict("invoke readiness from a trusted external release")
    choices = hooks["tools"](invoking)
    audit = choices["AUDIT"]
    try:
        audit["validate_target"](target)
        audit["metadata"](root)
        revisions = [audit["revision"](root, ref) for ref in ("HEAD", target)]
    except (ValueError, OSError) as error:
        raise Conflict("verify the checkout and select one existing integration target") from error
    preview = args.action == "preview"
    observations = {}
    doctor = runpy.run_path(str(invoking / "skills/commit-checks/scripts/install.py"))
    if preview:
        print(*GUIDE, sep="\n")
        print("Integration target", target if target != "HEAD" else "unset, local-only HEAD diagnosis")
        if (root / ".git").is_file():
            print(hooks["INHERITED"])
    for client, route in routes.items():
        release = route.directory.parents[1] if route.provider else choices["absolute"](args.sync_root)
        if release.is_relative_to(root) or root.is_relative_to(release):
            raise Conflict("select a trusted external release")
        scope = hooks["identity"](release, config, client, choices)
        startup["releases"][client] = scope["release"]
        startup["groups"][client] = hooks["startup_group"](client)
        remember_inputs(inputs, release, [choices["INVENTORY"], "skills/workflow-routing/scripts/hook_setup.py",
                                          ".claude-plugin/plugin.json" if route.provider else "devtools/PLUGIN_VERSION"])
        remember_inputs(inputs, release, ["skills/commit-checks/scripts/" + name + ".py"
                                           for name in ("feature_choices", "audit", "install", "check")])
        if ((release / "skills/workflow-routing/scripts/hook_setup.py").read_bytes()
                != Path(__file__).with_name("hook_setup.py").read_bytes()):
            raise Conflict("update both releases before registering SessionStart")
        if preview:
            print(client, scope["workflow"], scope["delivery"], scope["provider"] or "source", scope["release"])
        # Compare the same public facts before, during and after a recoverable
        # routing update. An intermediate receipt is not a different proposal.
        try:
            report = choices["resolve"](root, args.workflow, client, target, release, setup_route=config)
            facts = doctor["feature_report"](root, target=target, harness=client, setup_route=config)
            observations[client] = [report, facts["features"], facts["action"]]
        except (ValueError, KeyError, TypeError, OSError):
            observations[client] = None
            if preview:
                print("  Blocked. Inspect project choices and feature doctor after routing.")
            continue
        if preview:
            status = {row["feature"]: row["setup"] for row in facts["features"]}
            for row in report["features"]:
                print(" ", row["feature"], row["decision"] or "undecided", row["state"],
                      "setup", status[row["feature"]])
            if report["action"]:
                print("  Blocked until reconciled.", report["action"])
    return startup, [revisions, observations]


def approve_readiness(args, paths, before, after, inputs, revisions, transition, hooks):
    """Bind exact byte images. A retry permits only the approved old, pending or final image."""
    digest = hooks["fingerprint"]

    def image(data, mode):
        return digest([hashlib.sha256(data).hexdigest(), mode])

    fixed = {str(path): [str(dest), image(*prior)] for path, (dest, prior) in inputs.items()
             if path not in paths.values()}
    names = sorted(after)
    initial = [image(*before[name]) for name in names]
    # Atomic writes preserve existing permissions. New files take the current umask.
    mask = os.umask(0o077)
    os.umask(mask)
    modes = {name: before[name][1] if before[name][1] is not None else 0o644 & ~mask for name in names}
    final = [image(after[name], modes[name]) for name in names]
    original_images = args.approve.split(".")[1:] if args.approve else initial
    key = digest([str(args.project.resolve()), fixed, revisions, names, original_images, final])
    token = ".".join([key, *original_images])
    if args.action == "preview":
        print("Approval token", token)
        return
    if token != args.approve or len(original_images) != len(names):
        raise Conflict("stale readiness preview, review again")
    for index, name in enumerate(names):
        if initial[index] not in (original_images[index], final[index]):
            if name != hooks["RECEIPT"] or initial[index] != image(transition, modes[name]):
                raise Conflict("stale readiness preview, review again")


def index_warning(root, release, workflow, client, config):
    """Inspect the selected components delivery without changing the selector's exit."""
    origin = "skills/components/scripts/components_index.py"
    try:
        reader = release / origin
        if not (release / ".claude-plugin/plugin.json").is_file() or (
                config and config["delivery"].get(client) == "sync"):
            receipt = read_object(inside(root, ".devtools-receipt.json"))["files"]
            paths = [key for key, row in receipt.items() if row.get("origin") == origin]
            if len(paths) != 1:
                raise InvalidInput("select exactly one synced components reader")
            candidate = root / paths[0]
            if (candidate != inside(root, candidate) or not candidate.is_file()
                    or candidate.read_bytes() != reader.read_bytes()
                    or hashlib.sha256(candidate.read_bytes()).hexdigest() != receipt[paths[0]]["sha256"]):
                raise InvalidInput("restore the synced components reader")
            settings = candidate.with_suffix(".settings.json")
            row = receipt.get(settings.relative_to(root).as_posix())
            if row is not None or settings.exists() or settings.is_symlink():
                if (settings != inside(root, settings) or not row or row.get("origin") != "settings"
                        or hashlib.sha256(settings.read_bytes()).hexdigest() != row["sha256"]):
                    raise InvalidInput("restore the synced components settings")
            # The relocated reader also loads routing code. Check that code against
            # the invoking release before using the project's copy for inspection.
            for filename in ("setup.py", "hook_setup.py"):
                source = "skills/workflow-routing/scripts/" + filename
                routes = [key for key, item in receipt.items() if item.get("origin") == source]
                if len(routes) != 1:
                    raise InvalidInput(f"select exactly one synced {filename}")
                local = root / routes[0]
                if (local != inside(root, local) or not local.is_file()
                        or local.read_bytes() != (release / source).read_bytes()):
                    raise InvalidInput(f"restore the synced {filename}")
            reader = candidate
        if reader != reader.resolve() or not reader.is_file():
            raise InvalidInput("restore the installed components reader")
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(reader), "--root", str(root),
             "workflow-check", "--workflow", workflow, "--target", "search"],
            cwd=root, capture_output=True, timeout=60,
            env={key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
        )
        if result.returncode:
            request = json.loads(result.stdout)
            warning = f'{request["catalog"] or origin}: {request["cause"]}. {request["recovery"]}'
        else:
            return
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired) as error:
        warning = f"{origin}: cannot inspect the component index ({error}). Verify the selected delivery."
    print(json.dumps(warning, ensure_ascii=True)[1:-1], file=sys.stderr)


def explicit_entry(root, release, client, requested):
    """Preserve the exact workflow selector on stdout. Never arm implementation."""
    hooks = routing_hooks()
    try:
        for name in (SETTINGS, hooks["RECEIPT"], ".devtools.toml", ".devtools-receipt.json"):
            hooks["checked_file"](root, name)
    except ValueError as error:
        raise Conflict(hooks["REVIEW"]) from error
    config, state = saved_route(root)
    if state and state.get("startup") and client:
        mode = config["workflow"]
        if (requested and requested != mode) or config["delivery"][client] == "disabled":
            raise Conflict("check requested workflow and enabled client")
        if release.is_relative_to(root):
            raise Conflict("use the selected external readiness release for explicit entry")
        if project_workflow(root, config) != mode:
            raise Conflict("reconcile the saved workflow before entry")
        try:
            hooks["identity"](release, config, client, hooks["tools"](release))
        except (ValueError, OSError, KeyError, TypeError):
            raise Conflict(hooks["UPGRADE"]) from None
        action = hooks["readiness"](root, release, client, os.environ.get("DVT_READINESS_SESSION"), explicit=True)
        if action == hooks["BLOCKED"]:
            raise Conflict(action)
        if action:
            print(action, file=sys.stderr)
        index_warning(root, release, mode, client, config)
        return mode
    if (client and (not config or config["delivery"][client] == "sync")
            and (release / "devtools/PLUGIN_VERSION").is_file()
            and not (release / ".claude-plugin/plugin.json").exists()):
        if config:
            mode = resolve_workflow(root, harness=client, requested=requested)
        else:
            # A source checkout has no plugin identity. Verify the selected
            # client's actual synced workflow before using its release notice.
            mode = project_workflow(root, None)
            if not mode:
                raise Conflict("select a synced workflow before entry")
            sync_install(root, client, mode)
            if requested and requested != mode:
                raise Conflict(f"requested {requested} conflicts with the existing {mode} workflow")
    else:
        mode = resolve_workflow(root, plugin=release, harness=client, requested=requested)
    if client:
        try:
            raw = hooks["checked_file"](root, CHOICES)
            if raw is not None:
                choices = hooks["tools"](release)
                acks = choices["validate"](raw)["acknowledgements"]
                if not config:
                    delivery, provider, _ = choices["release_identity"](release)
                    config = dict(workflow=mode, delivery={client: delivery}, providers={client: provider})
                expected = hooks["identity"](release, config, client, choices)
                if any(row["client"] == client and row["workflow"] == mode and row != expected for row in acks):
                    print(hooks["UPGRADE"], file=sys.stderr)
        except (ValueError, OSError, KeyError, TypeError):
            print(hooks["UPGRADE"], file=sys.stderr)
    index_warning(root, release, mode, client, config)
    return mode


def configure(root, args):
    paths = {name: inside(root, name) for name in ("AGENTS.md", "CLAUDE.md", SETTINGS)}
    for name, path in paths.items():
        if path != root / name:
            raise InvalidInput(f"refusing linked instruction or opt-in path: {name}")
    before = {name: original(path) for name, path in paths.items()}
    hooks = routing_hooks()
    inputs = {} if args.action == "apply" or args.readiness else None
    if inputs is not None:
        remember_inputs(inputs, root, [hooks["RECEIPT"], hooks["COMPANION"], hooks["SKILLS_FILE"], POLICY,
                                       ".devtools.toml", ".devtools-receipt.json",
                                       ".devtools/phase_tool.settings.json", ".devtools/review_tool.settings.json"])
    previous, state = saved_route(root, editing=args.action != "doctor", replacing=bool(args.replace_provider))
    if inputs is not None:
        for client, files in (("codex", [".codex/config.toml"]),
                              ("claude", [".claude/settings.json", ".claude/settings.local.json"])):
            if getattr(args, client) == "plugin" or plugin_owner(previous, client):
                remember_inputs(inputs, root, files)
    config = chosen_config(root, args, previous, state)
    routes = active_routes(root, config, args, previous, inputs=inputs)
    agents, claude = render_guidance(root, config, routes, before["AGENTS.md"][0], before["CLAUDE.md"][0])
    if args.action == "preview":
        print(OFFER)
        print("GND-first includes the fast lane. To override the default, run phase_tool.py adoption --preview "
              "incremental, --preview native or --preview legacy.")
    try:
        startup, revisions = readiness_plan(root, args, config, routes, inputs, hooks)
        locations, observed, changes, transition, final = hooks["plan"](
            root, config, routes, original, doctor=args.action == "doctor", startup=startup,
        )
    except (TypeError, KeyError) as error:
        raise Conflict("invalid readiness inputs, review the delivery and project settings") from error
    except ValueError as error:
        raise Conflict(str(error)) from error
    receipt = hooks["RECEIPT"]
    paths.update(locations)
    before.update(observed)
    if args.replace_provider:
        if before[hooks["COMPANION"]][1] is None:
            raise Conflict("routing companion is missing; restore the recorded version before replacement")
        check_prior_guidance(root, previous, routes, before, agents,
                             "previous" in hooks["document"](before[receipt][0], receipt))
    after = {"AGENTS.md": agents, "CLAUDE.md": claude, **changes,
             SETTINGS: (json.dumps(config, indent=2, sort_keys=True) + "\n").encode(),
             receipt: final}
    if startup and before[SETTINGS][1] is not None and read_config(root) == config:
        # Governed projects bind the exact route blob, including formatting.
        after[SETTINGS] = before[SETTINGS][0]
    changed = [(name, content) for name, content in after.items() if content != before[name][0]]
    check_invoking_plugin(root, state["config"] if state else previous, config, routes, args,
                          {name for name, _ in changed}, hooks)
    if args.action == "doctor":
        if changed:
            name, _ = changed[0]
            raise Conflict(f"routing setup needs reconciliation in {name}; rerun preview and apply")
        for harness, route in routes.items():
            parts = ["UserPromptSubmit"]
            if config.get(WRITE_GUARD):
                parts.append("PreToolUse")
            parts.append("PostToolUse/Stop observer")
            events = ", ".join(parts[:-1]) + " and " + parts[-1]
            print(f"{harness}: policy {route.policy.relative_to(root)}; {events} configured, "
                  f"execution and trust unverified. To activate, {hooks['ACTIVATION'][harness]}.")
        state = "configured" if routes else "disabled for both harnesses"
        print(f"{config['workflow']} routing is {state}")
        return
    if startup:
        approve_readiness(args, paths, before, after, inputs, revisions, transition, hooks)
    if args.action == "apply":
        if repository(args.project) != root:
            raise Conflict("project worktree changed during apply; rerun preview")
        recheck_inputs(root, inputs)
        for name, path in paths.items():
            if path.resolve() != path or original(path) != before[name]:
                raise Conflict(f"file changed during apply: {name}; rerun preview")
        if final != before[receipt][0] and transition != before[receipt][0]:
            # Record the transfer before changing any guidance so a retry can prove both identities.
            offset = 0 if args.replace_provider else sum(name in ("AGENTS.md", "CLAUDE.md") for name, _ in changed)
            changed.insert(offset, (receipt, transition))
    for name, content in changed:
        if args.action == "preview":
            if startup and name in hooks["DESTINATIONS"].values():
                print("Update managed handlers in", name, "and preserve unrelated settings")
                continue
            previous = before[name][0].decode("utf-8", errors="backslashreplace").splitlines()
            proposed = content.decode("utf-8", errors="backslashreplace").splitlines()
            for line in difflib.unified_diff(previous, proposed, f"a/{name}", f"b/{name}", n=0):
                print(line, end="" if line.endswith("\n") else "\n")
            continue
        if name in locations:
            try:
                hooks["checked_path"](root, name)
            except ValueError as error:
                raise Conflict(str(error)) from error
        if original(paths[name]) != before[name]:
            raise Conflict(f"file changed during apply: {name}; rerun preview")
        print(f"update {name}")
        atomic_write(paths[name], content, before[name][1])
        if name == receipt and content == transition:
            before[name] = original(paths[name])


def inspect_route(root, args):
    config, state = saved_route(root)
    if (not config or not (root / SETTINGS).is_file() or config["workflow"] != "phase"
            or config["delivery"][args.harness] == "disabled"):
        raise Conflict("roadmap routing is not enabled for this harness")
    project_workflow(root, config)
    route = active_routes(root, config, args, config)[args.harness]
    if state and route.settings["planning_dir"] != state["planning_dir"]:
        raise Conflict("planning_dir differs from the workflow routing receipt")
    phase_args = [sys.executable, "-I", "-B", str(route.directory / "scripts/phase_tool.py")]
    state = phase_read(root, phase_args, "status", "--phase", args.phase)
    phase = state.get("current_phase")
    if not phase or phase == "00":
        raise Conflict("no applicable roadmap phase could be resolved")
    phase_read(root, phase_args, "roadmap", "get", phase)
    skill = f"{route.provider}:{PHASE_ENTRIES['phase']}" if route.provider else "process-phase"
    print(json.dumps({"skill": skill, "phase": state["current_phase"], "next_step": state["next_step"],
                      "continuation": f"Owner invokes {skill} explicitly"}))


def phase_read(root, launcher, *arguments):
    outcome = subprocess.run(
        [*launcher, *arguments, "--format", "json"],
        cwd=root, capture_output=True, text=True, timeout=15,
        env={key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
    )
    try:
        reply = json.loads(outcome.stdout)
    except ValueError as error:
        raise Conflict("the roadmap reader failed; verify the delivered workflow and Python launcher") from error
    if outcome.returncode or not isinstance(reply, dict) or not reply.get("ok") or not isinstance(reply.get("data"), dict):
        raise Conflict("no applicable roadmap phase could be resolved")
    return reply["data"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.set_defaults(replace_provider=None, readiness=False, target=None, approve=None, sync_root=None)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("preview", "apply", "doctor", "inspect", "resolve", "permission"):
        sub = actions.add_parser(action, allow_abbrev=False)
        sub.add_argument("--project", required=True, type=Path)
        if action in ("preview", "apply"):
            sub.add_argument("--readiness", action="store_true")
            sub.add_argument("--target")
            sub.add_argument("--sync-root", type=Path)
            sub.add_argument("--approve")
            sub.add_argument("--workflow", choices=NAMESPACES, required=True)
            sub.add_argument("--replace-provider", nargs=3, metavar=("CLIENT", "OLD", "NEW"), action="append",
                             help="replace a saved plugin binding for codex or claude, keeping the workflow")
            sub.add_argument("--write-guard", action=argparse.BooleanOptionalAction, default=None,
                             help="register the narrow native write guard for enabled harnesses")
            for harness in DISCOVERY:
                sub.add_argument(f"--{harness}", choices=DELIVERY)
                sub.add_argument(f"--{harness}-provider", choices=tuple(NAMESPACES.values()),
                                 help="bind this client explicitly when both plugins are enabled")
        if action == "permission":
            sub.add_argument("--harness", choices=DISCOVERY, required=True)
            sub.add_argument("--decision", choices=("allow", "decline", "revoke"), required=True)
            sub.add_argument("--days", type=int, default=30)
        elif action == "resolve":
            sub.add_argument("--harness", choices=DISCOVERY, required=True)
            sub.add_argument("--requested", choices=NAMESPACES)
        elif action == "inspect":
            sub.add_argument("--harness", choices=DISCOVERY, required=True)
            sub.add_argument("--phase", required=True)
        else:
            for harness in DISCOVERY:
                sub.add_argument(f"--{harness}-plugin-root", type=Path)
    args = parser.parse_args(argv)
    try:
        root = repository(args.project)
        release = Path(__file__).resolve().parents[3]
        if args.action == "permission":
            hooks = routing_hooks()
            try:
                hooks["permission"](root, release, args.harness, args.decision, args.days, atomic_write)
            except (ValueError, TypeError, KeyError, OSError) as error:
                action = hooks["UPGRADE"] if str(error) == hooks["UPGRADE"] else hooks["PERMISSION"]
                raise Conflict(action) from None
            print("Local monitoring permission updated. Activation remains unverified.")
            return 0
        if args.action == "resolve":
            print(explicit_entry(root, release, args.harness, args.requested))
            return 0
        (inspect_route if args.action == "inspect" else configure)(root, args)
    except Conflict as error:
        print(error, file=sys.stderr)
        return 1
    except (InvalidInput, OSError, RuntimeError, subprocess.TimeoutExpired, tomllib.TOMLDecodeError, UnicodeError) as error:
        print(f"routing setup: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
