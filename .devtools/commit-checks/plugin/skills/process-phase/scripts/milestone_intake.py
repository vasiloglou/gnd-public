"""Private milestone intake for an independently authenticated installed host.

Run outside Git with isolated Python. The trusted parent binds the complete
request, including mode and any current owner answer, in active-actions.json.
A comparison, an appended line and a scope marker are never launch credentials.
"""

from datetime import date, datetime, timezone
from pathlib import Path
import re
import runpy
import time
from types import SimpleNamespace


# The parent authenticates the package before loading any Python. The grant
# transaction then verifies the entire installation again on every invocation.
g = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("milestone_grants.py"))))
ORDER = ("worktree", "branch", "expires", *g.ACTIONS, "source", "reviewer", "data",
         "commands", "budget", "commit_scope")
SOURCES = ("none", "repository", "declined", "never", "local-only", "once")


def _request(tx, raw, session, stage):
    value = g.decode(raw)
    g.fields(value, "version id authority provider client milestone repo ref mode terms required answer")
    g._active_invocation(tx, value, session)
    host = tx.host
    g.require(value["provider"] == host.pins["provider"] and value["mode"] in
              ("fresh", "resume", "nested", "handoff"))
    name = value["milestone"]
    g.scope(name)
    marker = tx.state["restrictions"].get(name)
    g.require((marker is None) == (value["mode"] == "fresh" and stage != "reread"))
    terms = value["terms"]
    g.validate_terms(terms)
    g.require(value["client"] == terms["client"])
    g.denials(value["required"])
    answer = value["answer"]
    if answer is not None:
        g.marker(answer)
        if stage == "read":
            # Never show an old positive decision over an unrecorded refusal.
            g.require(answer["choice"] == "once" and answer == marker)
    if stage == "record":
        g.require(answer is not None)
    restricting = stage == "record" and answer["choice"] in ("declined", "local-only", "never")
    g.require(not tx.state.get("uncertain") and (tx.state["pending"] is None or restricting))
    repo = g.path_value(value["repo"])
    # Inspect the live checkout even for an expired proposal. Report expiry
    # separately, without changing the time check at any effect.
    router, denied = host._context(terms, repo)
    # _context verified reciprocal membership and an existing trusted topic ref.
    admin = Path(host.trees[repo]["admin"]["path"])
    g.require(value["ref"] in g.tree_map(terms["worktrees"])[repo]["refs"]
              and g.read(admin / "HEAD", 4096) == f'ref: {value["ref"]}\n'.encode())
    return value, marker, router, denied


def _location(terms, prior):
    """A known ref on a different enrolled tree is still a new pair."""
    if prior is None:
        return {"worktree", "branch"}
    approved = g.tree_map(prior["worktrees"])
    known = {ref for tree in approved.values() for ref in tree["refs"]}
    changes = set()
    for root, tree in g.tree_map(terms["worktrees"]).items():
        if root not in approved:
            changes.add("worktree")
            refs = known
        else:
            # Both sides have been independently matched against the host pins.
            refs = approved[root]["refs"]
        if set(tree["refs"]).difference(refs):
            changes.add("branch")
    if terms["expires"] > prior["expires"]:
        changes.add("expires")
    return changes


def _differences(action, requested, prior, exhausted):
    """Compare every proposed combination with whole alternatives, never column unions."""
    compare = runpy.run_path(str(Path(__file__).with_name("milestone_permissions.py")))["compare_scope"]

    def hashes(row):
        return {field: g.digest(g.canonical(value)) for field, value in row.items()}

    alternatives = tuple(map(hashes, prior))
    fields = set()
    for row in requested:
        target = hashes(row)
        candidates = alternatives
        if action == "commit":
            # A path change on an approved branch must not become a request
            # to switch to another branch that happens to allow that path.
            same = tuple(a for a in alternatives if a["branch"] == target["branch"])
            candidates = same or alternatives
        status, changed = compare(action=action, requested=target, alternatives=candidates,
                                  blocked=False, exhausted=exhausted)
        if status == "unselected":
            return {action}
        fields.update(changed)
    return fields


def _capture(host, router, request, prior):
    context = {key: request[key] for key in ("client", "repo", "milestone")}
    terms = request["terms"]
    try:
        view = g.capture_inventory(host, context, at_use=True)
        # A narrower request still inherits the main checkout's handlers.
        # Inspect the full verified registration without widening the action.
        coverage = terms
        if prior and g.tree_map(terms["worktrees"]).keys() <= g.tree_map(prior["worktrees"]).keys():
            coverage = prior
        _, projects = g.project_sources(host, coverage, Path(request["repo"]))
        *_, args = g.inspect_sources(host, router, request["client"], projects, view)
        g.capture_binding(host, terms, args)
        if host.previous and args[1] == host.previous / g.CAPTURE and not g.exists(host.previous):
            return "stale"
        if args[1] != host.plugin / g.CAPTURE or not args[-1]:
            return "changed"
    except g.CaptureIssue as issue:
        return issue.result["status"]


def _review(host, request):
    """An unavailable mandatory reviewer is a diagnostic, never a paid fallback."""
    tool = runpy.run_path(str(Path(__file__).with_name("review_tool.py")))
    try:
        for project in host.projects:
            path = project / ".devtools/review_tool.settings.json"
            raw = g.read(path) if g.exists(path) else b"{}"
            g.decode(raw, exact=False)
            settings = tool["load_settings"](path, raw=raw)
            tool["require_legacy_review"](settings)
            if project == Path(request["repo"]) and settings["reviewer"] != "auto":
                return "denied"
        adapter, checks = g.local_adapter()
        for row in request["terms"]["actions"]["review"]:
            adapter["verify_runtime"](host, row, checks)
    except tool["Stop"]:
        return "denied"
    except (OSError, ValueError, KeyError, TypeError):
        return "unavailable"


def _balances(state, prior, name):
    if not prior:
        return None, None
    # Include a prospective new scope without creating it, even temporarily.
    view = dict(state, restrictions={name: None})
    left = g.remaining(view, prior)
    expiry = datetime.fromtimestamp(prior["expires"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return dict(milestone=left["milestones"][name], cumulative=left["cumulative"]), expiry


def _standing(tx, request, denied):
    """Return usable standing terms or the reason reuse is off for this scope."""
    if tx.state["opt_out"]:
        return None, "never"
    if tx.state["revoked"]:
        return None, "revoked"
    if not tx.signed:
        return None, None
    prior = tx.proof()
    g.require(prior["client"] == request["client"])
    if time.time() >= prior["expires"]:
        return None, "expired"
    if prior != request["terms"]:
        _, existing = tx.host._context(prior)
        denied.update(existing)
    return prior, None


def _compare(tx, request, router, denied, prior, diagnostics, *, once=False):
    terms = request["terms"]
    actions = terms["actions"]
    missing = set(request["required"]) - actions.keys()
    diagnostics.update(dict.fromkeys(missing, "missing"))
    matched, changes = [], set()
    location = set() if once else _location(terms, prior)
    for action in g.ACTIONS:
        if action not in actions:
            continue
        issue = None
        if action in denied:
            issue = "denied"
        elif action == "capture":
            issue = _capture(tx.host, router, request, prior)
        elif action == "controller":
            issue = "unavailable"
        elif action in ("commit", "review"):
            if "capture" not in actions or "capture" in diagnostics:
                issue = "capture-required"
            elif action == "review":
                issue = _review(tx.host, request)
                # validate_terms checked both finite, consistent ceilings.
                # The only available route has zero incremental charge.
                if not issue and not all(level["calls"] for level in actions[action][0]["budget"].values()):
                    issue = "budget"
            elif not any(row["branch"] == request["ref"] for row in actions[action]):
                issue = "missing"
        if issue:
            diagnostics[action] = issue
            continue
        if once:
            # The parent verified these exact terms independently. Report
            # consent only, without consulting or simulating a launch ledger.
            matched.append(action)
            continue
        alternatives = prior["actions"].get(action, []) if prior else []
        exhausted = False
        if action == "review" and alternatives:
            try:
                g.launch_capacity(tx.state, prior, request["milestone"])
            except ValueError:
                exhausted = True
        delta = _differences(action, actions[action], alternatives, exhausted)
        changes.update(location | delta)
        if not location and not delta:
            if action in ("review", "commit") and "capture" not in matched:
                diagnostics[action] = "capture-required"
            else:
                matched.append(action)
    return matched, [key for key in ORDER if key in changes]


def _can_switch_to_once(marker, terms):
    """A one-time answer must respect the standing selection across all proposed actions."""
    return marker["choice"] == "standing" and set(marker["denied"]).isdisjoint(terms["actions"])


def _decision(tx, request, marker, router, denied):
    state = tx.state
    name, answer = request["milestone"], request["answer"]
    choice = marker["choice"] if marker else None
    source = "none"
    diagnostics = {}
    matched, changes = [], []
    prior = None
    inactive = None
    if time.time() >= request["terms"]["expires"]:
        diagnostics["scope"] = "expired"
    elif choice in ("never", "local-only"):
        source = choice
        diagnostics["scope"] = source
    elif choice == "once":
        source = "once"
        if answer != marker:
            diagnostics["scope"] = "owner-proof-required"
        else:
            # The parent reverified the exact original one-time instruction.
            # This path supplies no affirmative state for the dispatcher.
            matched, changes = _compare(tx, request, router, denied, None, diagnostics, once=True)
    else:
        prior, inactive = _standing(tx, request, denied)
        if marker:
            denied.update(marker["denied"])
        if marker and inactive:
            diagnostics["scope"] = inactive
            if inactive == "never":
                source = "never"
        else:
            # A distinct delegation can ask for independent consent. An
            # inactive standing grant supplies neither terms nor balances.
            matched, changes = _compare(tx, request, router, denied, prior, diagnostics)
            if matched:
                source = "declined" if choice == "declined" else "repository"
    pending = [a for a in g.ACTIONS if a in request["required"] and a not in matched]
    choices = []
    if changes:
        choices = ["local-only", "never"]
        if not inactive:
            choices.insert(0, "standing")
        if marker is None or _can_switch_to_once(marker, request["terms"]):
            choices.insert(0, "once")
    remaining, expires = _balances(state, prior, name)
    waiting = pending or changes or "scope" in diagnostics
    receipt = dict(scope=name, date=datetime.fromtimestamp(time.time(), timezone.utc).date().isoformat(),
                   source=source, actions=matched, outcome="pending" if waiting else "ready")
    return dict(receipt=receipt, questions=[changes] if changes else [], choices=choices, pending=pending,
                diagnostics=diagnostics, remaining=remaining, expires=expires, prior=prior)


def _read(raw, session, stage):
    with g.locked() as tx:
        request, marker, router, denied = _request(tx, raw, session, stage)
        result = _decision(tx, request, marker, router, denied)
        g._active_invocation(tx, request, session)
        return result


def decide(request: bytes, *, session: bytes) -> dict:
    """Read a private fresh, nested, resumed or authenticated hand-off request."""
    return _read(request, session, "read")


def record(request: bytes, *, session: bytes) -> dict:
    """Persist a scope marker, then reopen and reverify. Sign amendments separately."""
    with g.locked() as tx:
        value, marker, router, denied = _request(tx, request, session, "record")
        answer = value["answer"]
        choice, refused = answer["choice"], tuple(answer["denied"])
        selected = None
        if choice == "once":
            g.require(time.time() < value["terms"]["expires"])
            if marker and marker["choice"] != "once":
                # Do not turn an existing refusal or a lapsed standing run
                # into a fresh one-time scope by writing over its marker.
                g.require(_can_switch_to_once(marker, value["terms"]))
                prior, _ = _standing(tx, value, denied)
                g.require(prior)
        if choice == "standing" or (choice == "declined" and not marker):
            # A first partial decline also opens the other actions. It needs
            # the same live signed match for them as a standing start.
            g.require(marker is None)
            denied.update(refused)
            prior, _ = _standing(tx, value, denied)
            if prior and time.time() < value["terms"]["expires"]:
                matched, changes = _compare(tx, value, router, denied, prior, {})
                if matched and not changes and set(matched) == value["terms"]["actions"].keys() - denied:
                    selected = set(matched)
            if selected is None:
                g.require(choice == "declined")
                # No proven authority for the remainder. A later enrollment
                # must not silently turn this refusal into a positive scope.
                choice, refused = "local-only", ()
        g._active_invocation(tx, value, session)
        g.GrantStore._restrict(tx, value["milestone"], choice, refused, selected=selected)
    return _read(request, session, "reread")


def _validate_history(history, receipt, terminal):
    g.require(type(history) is bytes and type(terminal) is bytes)
    g.fields(receipt, "scope date source actions outcome")
    g.scope(receipt["scope"])
    g.require(receipt["source"] in SOURCES and receipt["outcome"] in ("ready", "pending"))
    g.denials(receipt["actions"])
    g.require(type(receipt["date"]) is str and date.fromisoformat(receipt["date"]).isoformat() == receipt["date"])
    prefix = b"dvt-decision "
    if history.rstrip().rsplit(b"\n", 1)[-1].startswith(prefix):
        g.require(terminal)
    if terminal:
        g.require(terminal.startswith(prefix) and terminal.endswith(b"\n") and terminal.count(b"\n") == 1)
        decision = g.decode(terminal[len(prefix):-1], exact=False)
        keys = "project planning_dir milestone scope plan_sha256 decision"
        g.require(decision.get("scope") in ("plan", "spec"))
        g.fields(decision, keys + (" phase spec_sha256" if decision["scope"] == "spec" else ""))
        g.require(re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", decision["project"]))
        g.path_value(decision["planning_dir"], relative=True)
        g.hex_id(decision["plan_sha256"])
        if decision["scope"] == "spec":
            g.require(re.fullmatch(r"phase-[1-9][0-9]{0,3}[a-z]?", decision["phase"]))
            g.hex_id(decision["spec_sha256"])
        g.require(decision["milestone"] == receipt["scope"] and decision["decision"] == "owner delegated (auto=true)")


def append_history(history: bytes, receipt: dict, *, terminal: bytes = b"") -> tuple[bytes, str]:
    """Return append-only bytes and their new digest. Never derive a ruling from history."""
    try:
        _validate_history(history, receipt, terminal)
    except (ValueError, TypeError, RecursionError, OverflowError):
        # Date and JSON parsing errors can quote rejected private input.
        raise ValueError(g.REFUSAL) from None
    updated = history + (b"\n" if history and not history.endswith(b"\n") else b"")
    updated += b"dvt-permission " + g.canonical(receipt) + b"\n" + terminal
    return updated, g.digest(updated)
