"""Plan ownership-checked native hook changes for the routing setup writer."""

from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import stat
import sys
import time


START = "SessionStart"
REVIEW = "Review readiness setup with workflow-routing preview before starting work."
BLOCKED = "Review the disabled or conflicting release provider before workflow entry."
UPGRADE = "Review the selected release and provider with workflow-routing preview."
PERMISSION = "Review local readiness permission for this checkout, client and release."
INHERITED = "Inspect effective session handlers before adding any capture producer."
# No repository executable or repository-supplied interpreter lookup. The trusted
# launcher supplies the external installation, including for a synced checkout.
BOOTSTRAP = """import os, runpy, sys
from pathlib import Path
try:
    cwd = Path.cwd()
    root = next(p for p in (cwd, *cwd.parents) if (p / ".git").exists())
    release = Path(os.environ["DVT_READINESS_ROOT"])
    path = release / "skills/workflow-routing/scripts/hook_setup.py"
    if not release.is_absolute() or path.resolve() != path or release.is_relative_to(root) or root.is_relative_to(release):
        raise ValueError
    runpy.run_path(str(path))["startup"](root, release, sys.argv[1])
except Exception:
    print("Review the trusted readiness release and checkout before starting work.")"""


def startup_group(client):
    command = 'exec "${DVT_PYTHON:-python3}" -I -B -c ' + shlex.quote(BOOTSTRAP) + " " + client
    return {"hooks": [{"type": "command", "command": command, "timeout": 3}]}


# Vetted whole-group fingerprints, including the client argument and timeout.
# Before changing startup_group, retain the outgoing release's exact pair here.
STARTUP_V1 = {
    "codex": "e1c0c355014559d5bbe677844cbca19a379802802b7c004e31ee6d055512066f",
    "claude": "8d08b574b0485db9c6e4100960c532b58f895cd5a3d825681ba1addfe40ea239",
}
STARTUP_HISTORY = {"0.2.24": STARTUP_V1, "0.2.25": STARTUP_V1, "0.2.26": STARTUP_V1}


def known_startup(client, release, saved):
    actual = fingerprint(saved)
    return (actual == fingerprint(startup_group(client))
            or actual == STARTUP_HISTORY.get(release, {}).get(client))


COMPANION = ".devtools/workflow-routing/prompt.py"
SKILLS_FILE = ".devtools/workflow-routing/skills.json"
RECEIPT = ".devtools/workflow-routing/hooks.json"
EVENT = "UserPromptSubmit"
GUARD = "PreToolUse"
POST_TOOL = "PostToolUse"
STOP = "Stop"
# Claude Code reports a typed /command's expansion here; Codex has no such event.
EXPAND = "UserPromptExpansion"
OBSERVER_EVENTS = (POST_TOOL, STOP, EXPAND)
DESTINATIONS = {"codex": ".codex/hooks.json", "claude": ".claude/settings.json"}
ACTIVATION = {
    "codex": "restart Codex in this checkout, then review and trust the definition in /hooks",
    "claude": "trust this checkout in Claude Code and restart the session to reload project settings",
}


def group(harness, guard_digest=None, *, observe_digest=None, matcher=None):
    command = (
        'root=$(git rev-parse --show-toplevel) || exit 0; '
        f'exec "${{DVT_PYTHON:-python3}}" -I -B "$root/{COMPANION}" {harness}'
    )
    handler = {"type": "command", "command": command, "timeout": 2}
    if observe_digest is not None:
        handler["command"] = command + f" --observe {observe_digest}"
        return {"matcher": matcher, "hooks": [handler]} if matcher is not None else {"hooks": [handler]}
    if guard_digest is None:
        return {"hooks": [handler]}
    handler["command"] = command.replace("|| exit 0", "|| exit 1") + f" --guard {guard_digest}"
    handler["onFailure"] = "block"
    return {"matcher": "apply_patch" if harness == "codex" else "Write|Edit", "hooks": [handler]}


def observer_groups(harness, digest, *, expansion=True):
    if harness not in DESTINATIONS:
        return {}
    groups = {POST_TOOL: group(harness, observe_digest=digest, matcher="*"),
              STOP: group(harness, observe_digest=digest)}
    if expansion and harness == "claude":
        groups[EXPAND] = group(harness, observe_digest=digest)
    return groups


def delivery_skills(root, routes):
    """The installed skill names: the sorted union, and each harness's own sorted list."""
    root, skills, inventory, by_harness = Path(root).resolve(), set(), None, {}
    for harness, route in routes.items():
        parent = route.directory.parent
        if route.provider:
            names = [
                entry.name for entry in (parent.iterdir() if parent.is_dir() else ())
                if not entry.is_symlink() and entry.is_dir() and (entry / "SKILL.md").is_file()
            ]
        else:
            if inventory is None:
                path = checked_path(root, ".devtools-receipt.json")
                if not path.is_file():
                    raise ValueError(".devtools-receipt.json: missing sync receipt")
                inventory = document(path.read_bytes(), ".devtools-receipt.json").get("files", {})
                if not isinstance(inventory, dict):
                    raise ValueError(".devtools-receipt.json: sync receipt has no file inventory")
            base = parent.resolve().relative_to(root)
            names = []
            for dest, record in inventory.items():
                if not isinstance(record, dict) or not isinstance(record.get("origin"), str) or not record["origin"]:
                    continue
                rel = Path(dest)
                if rel.is_absolute() or ".." in rel.parts or not rel.is_relative_to(base):
                    continue
                parts = rel.relative_to(base).parts
                if len(parts) != 2 or parts[1] != "SKILL.md":
                    continue
                if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,64}", parts[0]):
                    raise ValueError(f"{SKILLS_FILE}: invalid skill name: {parts[0]!r}")
                entry = parent / parts[0]
                if (not entry.is_symlink() and entry.is_dir()
                        and not (entry / "SKILL.md").is_symlink() and (entry / "SKILL.md").is_file()):
                    names.append(parts[0])
        for name in names:
            if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,64}", name):
                raise ValueError(f"{SKILLS_FILE}: invalid skill name: {name!r}")
            skills.add(name)
        by_harness[harness] = sorted(set(names))
    return sorted(skills), dict(sorted(by_harness.items()))


def checked_path(root, name):
    path = root / name
    if path.resolve() != path or any(
        part.is_symlink() for part in (path, *path.parents) if part != root and part.is_relative_to(root)
    ):
        raise ValueError(f"{name}: redirected routing path; restore a regular project-local file")
    return path


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON key")
        value[key] = item
    return value


def invalid_constant(_value):
    raise ValueError("non-JSON number")


def document(content, name):
    try:
        value = json.loads(content, object_pairs_hook=unique_object, parse_constant=invalid_constant)
        if isinstance(value, dict):
            return value
    except (ValueError, RecursionError):
        pass
    raise ValueError(f"{name}: expected a valid JSON object; repair the file and rerun preview")


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=True) + "\n").encode()


def known_group(harness, saved):
    if saved == group(harness):
        return True
    # Accept the prior Python command only when the receipt claims the entire
    # group and its script was a project companion or a selected plugin copy.
    try:
        command = saved["hooks"][0]["command"]
        python, isolated, no_cache, script, adapter = shlex.split(command)
    except (IndexError, KeyError, TypeError, ValueError):
        return False
    path = Path(script)
    return (
        (python, isolated, no_cache, adapter) == ("python3", "-I", "-B", harness)
        and (script == COMPANION or (
            path.is_absolute() and path.parts[-4:] == ("skills", "workflow-routing", "scripts", "prompt.py")
        ))
        and saved == {"hooks": [{"type": "command", "command": command, "timeout": 2}]}
    )


def receipt_state(value):
    if value is None:
        return
    if (not isinstance(value, dict)
            or set(value) - {"guards", "startup", "observers", "skills_sha256"} != {"config", "planning_dir", "sha256", "handlers"}
            or not isinstance(value["config"], dict) or not isinstance(value["planning_dir"], str)
            or not isinstance(value["sha256"], str) or not re.fullmatch("[a-f0-9]{64}", value["sha256"])
            or ("skills_sha256" in value and (
                not isinstance(value["skills_sha256"], str) or not re.fullmatch("[a-f0-9]{64}", value["skills_sha256"])
            ))
            or not isinstance(value["handlers"], dict) or not value["handlers"].keys() <= DESTINATIONS.keys()):
        raise ValueError(f"{RECEIPT}: invalid ownership record")
    # A companion digest alone cannot identify which of two identical
    # installations was selected. Its client binding is part of the receipt.
    config = value["config"]
    if "providers" in config:
        providers = config["providers"]
        delivery = config.get("delivery")
        if (not isinstance(providers, dict) or not isinstance(delivery, dict)
                or any(delivery.get(client) != "plugin" or provider not in ("dvtp", "dvtm")
                       for client, provider in providers.items())
                or set(value["handlers"]) != {client for client, route in delivery.items() if route != "disabled"}):
            raise ValueError(f"{RECEIPT}: invalid provider ownership record")
    if "startup" in value:
        startup = value["startup"]
        if (not isinstance(startup, dict) or startup.keys() != {"target", "releases", "groups"}
                or not isinstance(startup["target"], str) or not isinstance(startup["releases"], dict)
                or startup["releases"].keys() != value["handlers"].keys()
                or any(not isinstance(v, str) or not re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", v)
                       for v in startup["releases"].values())
                or not isinstance(startup["groups"], dict) or startup["groups"].keys() != value["handlers"].keys()
                or any(not known_startup(k, startup["releases"][k], group)
                       for k, group in startup["groups"].items())):
            raise ValueError("invalid managed startup definition")
    for harness, saved in value["handlers"].items():
        if not known_group(harness, saved):
            raise ValueError(f"{RECEIPT}: invalid managed {harness} definition")
    expected = {harness: group(harness, value["sha256"]) for harness in value["handlers"]}
    if value.get("guards", {}) != (expected if value["config"].get("write_guard") is True else {}):
        raise ValueError(f"{RECEIPT}: invalid managed write guard definition")
    if "observers" in value:
        saved_obs = value["observers"]
        harnesses = (set(value["handlers"]), {"claude"}) if "claude" in value["handlers"] else (set(value["handlers"]),)
        # A receipt from before the expansion observer keeps its two Claude groups until the next apply.
        if (not value["handlers"] or not isinstance(saved_obs, dict) or set(saved_obs) not in harnesses
                or any(saved not in (observer_groups(harness, value["sha256"]),
                                     observer_groups(harness, value["sha256"], expansion=False))
                       for harness, saved in saved_obs.items())
                or "skills_sha256" not in value):
            raise ValueError(f"{RECEIPT}: invalid managed observer definition")


def read_receipt(content, exists):
    if not exists:
        return None, None
    value = document(content, RECEIPT)
    if (set(value) not in ({"version", "current"}, {"version", "current", "previous"})
            or type(value["version"]) is not int or value["version"] != 1 or value["current"] is None):
        raise ValueError(f"{RECEIPT}: invalid ownership record")
    receipt_state(value["current"])
    receipt_state(value.get("previous"))
    return value, value["current"]


def hook_arrays(settings, name):
    hooks = settings.get("hooks", {})
    if not isinstance(hooks, dict):
        raise ValueError(f"{name}: hooks must be an object")
    for event, groups in hooks.items():
        if not isinstance(groups, list):
            raise ValueError(f"{name}: {event} must be an array")
        for item in groups:
            if (not isinstance(item, dict) or not isinstance(item.get("matcher", ""), str)
                    or not isinstance(item.get("hooks"), list)
                    or any(not isinstance(handler, dict) or not isinstance(handler.get("type"), str)
                           or (handler["type"] == "command" and not isinstance(handler.get("command"), str))
                           or ("timeout" in handler and (
                               type(handler["timeout"]) not in (int, float) or not handler["timeout"] > 0
                           ))
                           for handler in item["hooks"])):
                raise ValueError(f"{name}: malformed {event} hook definition")
    return hooks


def reserved_command(harness, event, command):
    """Use the same ownership boundaries for project, local and inherited handlers."""
    if not isinstance(command, str):
        raise ValueError(INHERITED)
    if event == START:
        return "DVT_READINESS_ROOT" in command or "workflow-routing/scripts/hook_setup.py" in command
    if event == EVENT:
        return known_group(harness, {"hooks": [{"type": "command", "command": command, "timeout": 2}]})
    if event in OBSERVER_EVENTS:
        return command.startswith(group(harness, observe_digest="")["hooks"][0]["command"])
    return event == GUARD and command.startswith(group(harness, "")["hooks"][0]["command"])


def reconcile(content, exists, harness, before, desired, event):
    name = DESTINATIONS[harness]
    settings = document(content, name) if exists else {}
    hooks = hook_arrays(settings, name)
    groups = hooks.get(event, [])
    known = [candidate for candidate in before if candidate is not None]
    matches = [index for index, item in enumerate(groups) if item in known]
    reserved = [handler["command"] for item in [*known, desired] if item is not None
                for handler in item["hooks"]]
    commands = (handler.get("command", "") for item in groups for handler in item["hooks"])
    definitions = sum(cmd in reserved or reserved_command(harness, event, cmd) for cmd in commands)
    if len(matches) > 1 or definitions != len(matches) or (not matches and None not in before):
        label = f"{event} observer" if event in OBSERVER_EVENTS else event
        raise ValueError(f"{name}: missing, duplicate, unowned or edited managed {label} handler; "
                         "restore the exact definition from the routing receipt before retrying")
    actual = groups[matches[0]] if matches else None
    if actual == desired:
        return content
    if matches:
        groups[matches[0]:matches[0] + 1] = [desired] if desired is not None else []
    else:
        groups.append(desired)
    if groups:
        hooks[event] = groups
    else:
        hooks.pop(event)
    settings["hooks"] = hooks
    return encoded(settings)


def plan(root, config, routes, original, *, doctor, startup=None):
    """Return ordinary writes plus a transition receipt for interrupted apply."""
    paths = {name: checked_path(root, name) for name in (RECEIPT, COMPANION, SKILLS_FILE)}
    before = {name: original(path) for name, path in paths.items()}
    receipt, current = read_receipt(before[RECEIPT][0], before[RECEIPT][1] is not None)
    pending = receipt is not None and "previous" in receipt
    if pending and doctor:
        raise ValueError(f"{RECEIPT}: interrupted apply; rerun apply with the same delivery options")
    previous = receipt["previous"] if pending else current
    options = [previous, current] if pending else [previous]

    sources = {(route.directory.parent / "workflow-routing/scripts/prompt.py").read_bytes()
               for route in routes.values()}
    if not routes:
        sources = {before[COMPANION][0]}
    if len(sources) != 1:
        raise ValueError(f"{COMPANION}: selected deliveries disagree; update both before applying")
    source, = sources
    # Inspect the protocol declaration without executing an adopter's delivery.
    if routes and config.get("write_guard") and source.partition(b"\n")[0].rstrip(b"\r") != b"# dev-tools write-guard-v1":
        raise ValueError("selected companion lacks write guard v1 support; update the plugin or sync delivery")
    desired = {
        "config": config,
        "planning_dir": (next(iter(routes.values())).settings["planning_dir"] if routes
                         else previous["planning_dir"] if previous else "."),
        "sha256": hashlib.sha256(source).hexdigest(),
        "handlers": {harness: group(harness) for harness in routes},
    }
    # A harness is credited only with its own delivery's skills; "skills" stays their union.
    skills_bytes = (encoded(dict(zip(("version", "skills", "harnesses"), (1, *delivery_skills(root, routes)))))
                    if routes else None)
    if skills_bytes is not None:
        desired["skills_sha256"] = hashlib.sha256(skills_bytes).hexdigest()
        desired["observers"] = {harness: observer_groups(harness, desired["sha256"]) for harness in routes}
    if config.get("write_guard"):
        desired["guards"] = {harness: group(harness, desired["sha256"]) for harness in routes}
    if previous and previous["handlers"] and routes and previous["planning_dir"] != desired["planning_dir"]:
        raise ValueError(f"{RECEIPT}: planning_dir differs from the previous routing setup")
    if startup is not None:
        desired["startup"] = startup
    elif current and "startup" in current:
        if not doctor:
            raise ValueError("review the managed startup with preview --readiness before applying")
        desired["startup"] = current["startup"]
        if any(saved != startup_group(client) for client, saved in current["startup"]["groups"].items()):
            raise ValueError(UPGRADE)
    if pending and current != desired:
        raise ValueError(f"{RECEIPT}: rerun interrupted apply with the original delivery options and bytes")

    content, mode = before[COMPANION]
    if mode is not None and hashlib.sha256(content).hexdigest() not in {
        state["sha256"] for state in options if state is not None
    }:
        raise ValueError(f"{COMPANION}: unowned or drifted companion; restore its delivered bytes before applying")
    if mode is None and doctor and routes:
        raise ValueError(f"{COMPANION}: companion is missing; rerun routing apply")
    after = {COMPANION: source}
    if skills_bytes is not None:
        after[SKILLS_FILE] = skills_bytes
    elif before[SKILLS_FILE][1] is not None:
        after[SKILLS_FILE] = before[SKILLS_FILE][0]
    for harness, name in DESTINATIONS.items():
        if harness not in desired["handlers"] and not any(
            state and harness in state["handlers"] for state in options
        ):
            continue
        paths[name] = checked_path(root, name)
        before[name] = original(paths[name])
        content, mode = before[name]
        for event, key in ((EVENT, "handlers"), (GUARD, "guards")):
            old = [state.get(key, {}).get(harness) if state else None for state in options]
            new = desired.get(key, {}).get(harness)
            if new is not None or any(item is not None for item in old):
                content = reconcile(content, mode is not None or bool(content), harness, old, new, event)
        for event in OBSERVER_EVENTS:
            old = [state.get("observers", {}).get(harness, {}).get(event) if state else None for state in options]
            new = desired.get("observers", {}).get(harness, {}).get(event)
            if new is not None or any(item is not None for item in old):
                content = reconcile(content, mode is not None or bool(content), harness, old, new, event)
        old = [state.get("startup", {}).get("groups", {}).get(harness) if state else None for state in options]
        new = desired.get("startup", {}).get("groups", {}).get(harness)
        if new or any(old):
            content = reconcile(content, True, harness, old, new, START)
        after[name] = content
    final = encoded({"version": 1, "current": desired})
    if receipt is not None and not pending and current == desired:
        final = before[RECEIPT][0]
    transition = encoded({"version": 1, "current": desired, "previous": previous})
    return paths, before, after, transition, final


def checked_file(root, name):
    """Never follow project links, including through missing or private parents."""
    path = root
    for part in Path(name).parts:
        path /= part
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            return None
        if not (stat.S_ISREG(mode) if path == root / name else stat.S_ISDIR(mode)):
            raise ValueError("unsafe readiness file")
    if path.stat().st_nlink != 1:
        raise ValueError("aliased readiness file")
    return path.read_bytes()


def tools(release):
    checked_path(release, "skills/workflow-routing/scripts/setup.py")
    checked_path(release, "skills/workflow-routing/scripts/prompt.py")
    scripts = release / "skills/commit-checks/scripts"
    for name in ("feature_choices", "audit", "install", "check"):
        checked_path(release, scripts / (name + ".py"))
    return runpy.run_path(str(scripts / "feature_choices.py"))


def identity(release, config, client, choices):
    delivery, provider, version = choices["release_identity"](release)
    if (delivery != config["delivery"][client]
            or provider != choices["ROUTING"]["plugin_owner"](config, client)):
        raise ValueError(UPGRADE)
    return dict(workflow=config["workflow"], client=client, provider=provider, delivery=delivery,
                release=version, inventory=choices["load_inventory"](release)["version"])


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def permission_path(root, client):
    # Re-creating a checkout at the same pathname does not inherit a grant.
    entry = (root / ".git").lstat()
    name = fingerprint([str(root), entry.st_dev, entry.st_ino, client]) + ".json"
    folder = Path.home() / ".local/state/dev-tools-readiness"
    if (not folder.is_absolute() or folder.resolve() != folder or folder.is_relative_to(root)
            or folder.exists() and (not folder.is_dir() or folder.stat().st_uid != os.getuid()
                                    or stat.S_IMODE(folder.stat().st_mode) != 0o700)):
        raise ValueError(PERMISSION)
    return folder / name


def binding(root, release, client):
    raw = checked_file(root, RECEIPT)
    record, state = read_receipt(raw, True)
    route = document(checked_file(root, ".devtools/workflow-routing.json"), "route")
    if state["config"] != route or "previous" in record:
        raise ValueError(REVIEW)
    if route["delivery"][client] == "disabled":
        return state, None, None
    if release.resolve() != release or release.is_relative_to(root) or root.is_relative_to(release):
        raise ValueError(UPGRADE)
    choices = tools(release)
    choices["ROUTING"]["validate_config"](route)
    expected = identity(release, route, client, choices)
    startup = state["startup"]
    if (startup["releases"][client] != expected["release"]
            or startup["groups"][client] != startup_group(client)):
        raise ValueError(UPGRADE)
    scope = fingerprint([permission_path(root, client).name, str(release), expected,
                         startup["target"], startup["groups"][client]])
    return state, scope, choices


def permission(root, release, client, decision, days, write):
    path = permission_path(root, client)
    if decision == "revoke":
        path.unlink(missing_ok=True)
        return
    if not 1 <= days <= 365:
        raise ValueError(PERMISSION)
    _, scope, _ = binding(root, release, client)
    if scope is None or path.is_symlink():
        raise ValueError(PERMISSION)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    write(path, encoded(dict(scope=scope, decision=decision, expires=int(time.time()) + days * 86400)), 0o600)


def allowed(path, scope):
    if path.is_symlink() or not path.exists():
        return None
    mode = path.lstat()
    if (not stat.S_ISREG(mode.st_mode) or mode.st_uid != os.getuid()
            or stat.S_IMODE(mode.st_mode) != 0o600 or mode.st_nlink != 1):
        return None
    try:
        auth = document(path.read_bytes(), "permission")
    except (ValueError, OSError):
        return None
    if (auth.keys() == {"scope", "decision", "expires"} and auth["scope"] == scope
            and type(auth["expires"]) is int and auth["expires"] > time.time()):
        return auth["decision"]
    return None


def effective_handlers(root, client, definitions, session, *, guard, observer=False, expansion=False):
    """Only the trusted launcher can supply the actual merged, flattened handler set."""
    raw = os.environ.get("DVT_EFFECTIVE_HANDLERS")
    if raw is None and not (root / ".git").is_file():
        return None
    view = document(raw or "{}", "effective handlers")
    if (not isinstance(session, str) or not session.strip() or type(view.get("version")) is not int
            or view["version"] != 1 or view.get("checkout") != str(root) or view.get("harness") != client
            or view.get("session") != session or view.get("definitions") != definitions
            or view.get("fresh", True) is not True or not isinstance(view.get("hooks"), dict)):
        raise ValueError(INHERITED)
    for event in (START, EVENT, *OBSERVER_EVENTS, GUARD):
        seen = view["hooks"].get(event, [])
        if not isinstance(seen, list) or any(not isinstance(item, dict) for item in seen):
            raise ValueError(INHERITED)
        # Without the observer, a launcher need not list PostToolUse; an inherited observer still fails below.
        # A launcher from before the expansion observer need not list UserPromptExpansion at all.
        if (observer or event != POST_TOOL) and event != EXPAND:
            declared = Counter(fingerprint(h) for hooks in definitions for item in hooks.get(event, [])
                               for h in item["hooks"])
            if not declared <= Counter(map(fingerprint, seen)):
                raise ValueError(INHERITED)
        # The project owns one route and startup, at most one opted-in guard, and one observer
        # only when it is on. Additional capture producers are classified separately by feature doctor.
        count = sum(reserved_command(client, event, h.get("command", "")) for h in seen)
        expected = int(observer) if event in (POST_TOOL, STOP) else 1 if event != GUARD else int(guard)
        if count > int(expansion) if event == EXPAND else count != expected:
            raise ValueError(INHERITED)
    return view


def inspect_handlers(root, client, state, session):
    names = [DESTINATIONS[client]]
    if client == "claude":
        names.append(".claude/settings.local.json")
    definitions = []
    disabled = False
    for name in names:
        raw = checked_file(root, name)
        settings = document(raw, name) if raw is not None else {}
        if client == "claude":
            disabled = settings.get("disableAllHooks", disabled)
            if type(disabled) is not bool:
                raise ValueError(REVIEW)
        definitions.append(hook_arrays(settings, name))
    if disabled:
        raise ValueError(REVIEW)
    if any(reserved_command(client, event, h.get("command", ""))
           for local in definitions[1:] for event in (START, EVENT, GUARD, *OBSERVER_EVENTS)
           for item in local.get(event, []) for h in item["hooks"]):
        raise ValueError(REVIEW)
    obs = state.get("observers", {}).get(client, {})
    for event, expected in ((START, startup_group(client)), (EVENT, group(client)),
                            (GUARD, state.get("guards", {}).get(client)),
                            *((event, obs.get(event)) for event in OBSERVER_EVENTS)):
        if expected:
            reconcile(encoded({"hooks": definitions[0]}), True, client, [expected], expected, event)
    return effective_handlers(root, client, definitions, session, guard=client in state.get("guards", {}),
                              observer=bool(obs), expansion=EXPAND in obs)


def readiness(root, release, client, session, *, explicit):
    """Return a single fixed diagnostic or silence. No setup, logging or live claims."""
    try:
        state, scope, choices = binding(root, release, client)
        if scope is None:
            return None
        decision = allowed(permission_path(root, client), scope)
        if decision == "decline":
            return "Monitoring off by local choice. Check mandatory evidence at entry." if explicit else None
        if decision != "allow":
            return PERMISSION
        config = state["config"]
        if explicit and config["delivery"][client] == "plugin":
            # Keep the selector's original provider refusal when inspection is authorized.
            names = (".codex/config.toml",) if client == "codex" else (
                ".claude/settings.json", ".claude/settings.local.json")
            try:
                for name in names:
                    checked_file(root, name)
                routing = choices["ROUTING"]
                routing["selected_provider"](root, client, routing["plugin_owner"](config, client))
            except (ValueError, OSError):
                return BLOCKED
        target = state["startup"]["target"]
        if target == "HEAD":
            return "Local-only diagnosis. Save an integration target with readiness preview."
        workflow = state["config"]["workflow"]
        report = choices["resolve"](root, workflow, client, target, release)
        if not report["acknowledged"] or report["action"]:
            return "Review release choices and installed units with feature choices preview."
        companion = checked_file(root, COMPANION)
        if (report["delivery"] == "plugin" and not checked_file(root, ".devtools/project.md")
                or hashlib.sha256(companion).hexdigest() != state["sha256"]
                or companion != Path(__file__).with_name("prompt.py").read_bytes()):
            return REVIEW
        if report["delivery"] == "sync":
            choices["ROUTING"]["sync_install"](root, client, workflow)
        effective = inspect_handlers(root, client, state, session)
        install = runpy.run_path(str(release / "skills/commit-checks/scripts/install.py"))
        facts = install["feature_report"](root, target=target, harness=client, inspect_local=True,
                                          effective_hooks=effective, delivery_root=release)
        if (facts["action"] or facts["head"] != report["head"] or facts["target"] != report["target"]
                or facts["workflow"] != workflow or facts["provider"] != report["provider"]
                or report["delivery"] == "plugin" and facts["delivery_version"] != report["release"]):
            return UPGRADE
        observed = {row["feature"]: row for row in facts["features"]}
        for row in report["features"]:
            name = row["feature"]
            if name == "comparison" or row["state"] == "inapplicable":
                continue  # A choice suffices outside active work.
            fact = observed[name]
            if row["decision"] == "enable" and fact["setup"] != "configured":
                return "Inspect " + name + " setup with feature doctor before starting work."
            if name == "capture" and row["decision"] == "decline" and fact["intent"] == "selected":
                return "Reconcile capture handlers with the saved choice."
        return None
    except Exception as error:
        return next((text for text in (UPGRADE, INHERITED, PERMISSION) if str(error) == text), REVIEW)


def startup(root, release, client):
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        raise ValueError(REVIEW)
    event = document(raw, "startup")
    cwd = Path(event["cwd"])
    if (event.get("hook_event_name") != START or not cwd.is_absolute()
            or not cwd.resolve().is_relative_to(root) or not cwd.is_dir()):
        raise ValueError(REVIEW)
    action = readiness(root, release, client, event.get("session_id"), explicit=False)
    if action:
        print(action)
