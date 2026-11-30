"""Durable, source-set-scoped review of immutable consolidation inputs."""

import os
import uuid
from fcntl import LOCK_EX, flock
from pathlib import Path

from gnd import input_policy
from gnd.artifacts import (
    ArtifactError,
    canonical_json_bytes,
    publish_leaf_atomic,
    read_regular_bounded_at,
)
from gnd.evolve.consolidation_inputs import digest
from gnd.evolve.cross_candidates import discover_bundle, load_nominations
from gnd.evolve.cross_mappings import read_mappings
from gnd.model._paths import retained_root
from gnd.model_queries import ordered_declared_roles

_CAP = 64 * 1024 * 1024
_JOURNAL = "consolidation-review.json"


def source_player_signatures(group, bundle):
    """Read the full signatures even if the proposed mapping omitted a source role."""
    sources = {source.sha256: source for source in bundle.sources}
    result = {}
    for entry in group["evidence"]["sources"]:
        fact = entry["fact"]
        aliases = sources[entry["origin"]].aliases
        result[fact] = {r["role_name"]: aliases[r["object_type"]]
                        for r in ordered_declared_roles(bundle.declarations[fact])}
    return result


def _claims(aliases, group):
    members = sorted(aliases[m] for m in group["members"])
    if "assessment" in group:
        assessment = group["assessment"]
        citations = [{**c, "member": aliases[c["member"]], "declaration": aliases[c["declaration"]]}
                     for c in assessment["evidence"]]
        direction = aliases[assessment["members"][0]] if assessment["relation"] == "subtype" else None
        evidence = [assessment["relation"], direction, sorted(citations, key=digest)]
    elif group["signal"] == "proposed-mapping":
        data = group["evidence"]
        sources = []
        for row in data["sources"]:
            restriction = row["restriction"]
            if restriction:
                restriction = {**restriction, "subtype": aliases.get(restriction["subtype"], restriction["subtype"])}
            sources.append({"fact": aliases[row["fact"]], "schema": row["source_schema_sha256"],
                            "rows": row["source_rows_sha256"], "selected": row["selected_rows"],
                            "residual": row["residual_rows"], "restriction": restriction,
                            "scope": row["scope_status"],
                            "bindings": [{**r, "player": aliases[r["player"]]} for r in row["role_mappings"]]})
        evidence = [data["target"], sorted(sources, key=digest),
                    {key: aliases.get(player, player) for key, player in data["players"].items()}]
    elif isinstance(group["evidence"], list):
        evidence = []
        for item in group["evidence"]:
            record = {**item, "id": aliases[item["id"]]}
            if "role_players" in item:
                record["role_players"] = [aliases[p] for p in item["role_players"]]
                record["player_spans"] = sorted(
                    [[aliases[p], spans] for p, spans in item["player_spans"].items()], key=digest)
            if "observations" in item:
                record["observations"] = sorted(
                    [{**r, "fact": aliases[r["fact"]]} for r in item["observations"]], key=digest)
            evidence.append(record)
        evidence.sort(key=digest)
    else:
        sources = group["evidence"].get("sources", [])
        evidence = [[aliases[w["fact"]], w["reading"], w["direction"], w["documents"],
                     [[r["name"], aliases[r["player"]]] for r in w["bindings"]]]
                    for w in sources]
        evidence = sorted(evidence, key=digest)
    return members, digest([members, group["signal"], evidence])


def verified_history(state):
    """Check the structure and complete digest chain before consuming decisions."""
    head = digest([])
    for row in state["decisions"]:
        if (not isinstance(row, dict) or not isinstance(row.get("submission"), dict)
                or not isinstance(row.get("work"), dict) or set(row["work"]) != {"items", "pairs"}
                or not all(type(n) is int and n >= 0 for n in row["work"].values())
                or not {"head", "ledger", "action"} <= row["submission"].keys() or "id" not in row):
            raise ValueError("malformed decision in consolidation review journal")
        recorded = row["submission"]
        if recorded["head"] != head or recorded["ledger"] != state["ledger"] or digest(recorded) != row["id"]:
            raise ValueError("recorded decision or predecessor differs from its bound ledger history")
        head = digest(row)
    if state["head"] != head:
        raise ValueError("recorded ledger head differs from its decision history")
    return head


def _review(bundle, state, decision, *, nominations, mappings, document_paths, minimum_score,
            max_decisions, max_items, max_pairs, group_id):
    if decision is not None and not isinstance(decision, dict):
        raise ValueError("a review decision must be a JSON object")
    subject = bundle.identity
    roots = set(subject["roots"])
    ledger = state["ledger"]
    prior = state["decisions"]
    head = verified_history(state)
    if decision is not None:
        if (decision.get("ledger") != ledger or decision.get("subject") != subject
                or not isinstance(decision.get("actor"), str) or not decision["actor"].strip()):
            raise ValueError("review requires this ledger, its exact source set and a named actor")
        decision_id = digest(decision)
        for recorded in prior:
            if recorded["id"] == decision_id:
                return {"reason": "already-completed", "decision": recorded}
        if decision.get("head") != head:
            raise ValueError("stale review ledger position")
    context = {"ledger": ledger, "head": head, "subject": subject}
    spent = {k: sum(row["work"][k] for row in prior) for k in ("items", "pairs")}
    limits = {"items": max_items, "pairs": max_pairs}
    available = {k: max(0, limit - spent[k]) for k, limit in limits.items()}
    budget = {"limit": limits, "completed": spent, "available_at_start": available}
    previous = set(state["subject"]["roots"])
    if state["subject"]["pins"] != subject["pins"]:
        raise ValueError("the ledger belongs to a different pinned seed set")
    if len(prior) >= max_decisions:
        return {**context, "reason": "decision-limit", "completed": len(prior)}
    if previous != roots:
        before, after = sorted(previous - roots), sorted(roots - previous)
        if len(before) != 1 or len(after) != 1:
            raise ValueError("bind successor changes one root at a time; use a new review directory for a new source set")
        proposal = {**context, "reason": "needs-source-binding", "previous_subject": state["subject"],
                    "removed": before, "added": after}
        if decision is None:
            return proposal
        if (decision.get("action") != "bind-successor" or len(before) != 1 or len(after) != 1
                or decision.get("predecessor") != before[0] or decision.get("successor") != after[0]
                or not isinstance(decision.get("rationale"), str) or not decision["rationale"].strip()
                or set(decision) != {"actor", "ledger", "subject", "head", "action", "predecessor",
                                     "successor", "rationale"}):
            raise ValueError("review a single explicit source replacement in the existing ledger")
        if after[0] in state["lineage"] and state["lineage"][after[0]] != state["lineage"][before[0]]:
            raise ValueError("source successor already belongs to a recorded lineage")
        state["lineage"][after[0]] = state["lineage"][before[0]]
        state["subject"] = subject
        entry = {"id": decision_id, "submission": decision, "work": {"items": 0, "pairs": 0}}
        prior.append(entry)
        return {"reason": "completed", "decision": entry}
    report = discover_bundle(bundle, nominations=nominations, mappings=mappings, document_paths=document_paths,
                             max_items=available["items"], max_pairs=available["pairs"])
    if not report["complete"]:
        return {**context, "reason": report["reason"], "work": report["work"], "budget": budget}
    superseded = {key for row in prior for key in row["submission"].get("supersedes", [])}
    active = [row for row in prior if row["id"] not in superseded and "claim" in row]
    handled = {row["claim"] for row in active}
    requested = decision.get("group_id") if decision else group_id
    if decision and group_id and requested != group_id:
        raise ValueError("selected group differs from the decision")
    aliases = {r["alias"]: [state["lineage"].get(r["origin"], r["origin"]), r["kind"], r["local_id"]]
               for r in bundle.table["declarations"]}
    for group in report["groups"]:
        if group["score"] < minimum_score or (requested and requested != group["group_id"]):
            continue
        members, claim = _claims(aliases, group)
        if requested or claim not in handled:
            break
    else:
        if decision:
            raise ValueError("decision names no eligible current group")
        return {**context, "reason": "no-eligible-group", "work": report["work"]}
    comparisons = [set(group["members"])]
    if group["signal"] == "proposed-mapping":
        comparisons.extend(set(players) for players in group["evidence"]["source_players"].values())
    endpoints = [{tuple(aliases[a]) for a in members} for members in comparisons]
    conflicts = [row for row in active if row["submission"]["action"] == "leave"
                 and any(len(pair.intersection(map(tuple, row["members"]))) >= 2 for pair in endpoints)]
    related = [g["assessment"] for g in report["groups"] if g.get("assessment")
               and any(len(pair.intersection(g["members"])) >= 2 for pair in comparisons)
               and g["assessment"]["relation"] != "equivalent" and g["group_id"] != group["group_id"]]
    review = {**context, "reason": "needs-decision", "group": group, "work": report["work"],
              "contrary_decisions": conflicts, "contrary_assessments": related,
              "previous_decisions": [row["id"] for row in active if row["claim"] == claim]}
    if decision is None:
        return review
    fields = {"actor", "ledger", "subject", "head", "group_id", "evidence_sha256", "action"}
    optional = {"supersedes", "rationale", "approved_players", "approved_source_players"}
    action = decision.get("action")
    if (set(decision) - optional != fields or action not in ("leave", "accept-correspondence")
            or decision["group_id"] != group["group_id"] or decision["evidence_sha256"] != group["evidence_sha256"]):
        raise ValueError("decision must bind a current group and its exact evidence")
    refs = decision.get("supersedes", [])
    if not isinstance(refs, list) or any(not isinstance(ref, str) for ref in refs) or len(refs) != len(set(refs)):
        raise ValueError("invalid supersession decision list")
    if "rationale" in decision and (not isinstance(decision["rationale"], str) or not decision["rationale"].strip()):
        raise ValueError("a rationale must be nonempty text")
    if "approved_source_players" in decision:
        if action != "leave" or group["signal"] != "proposed-mapping" or not decision.get("rationale"):
            raise ValueError("source signature approval requires a reason for retaining a fact mapping's source roles")
        if decision["approved_source_players"] != source_player_signatures(group, bundle):
            raise ValueError("source signature approval must bind every source fact, role and player exactly")
    if action == "accept-correspondence" and group["signal"] == "proposed-mapping":
        unresolved = group["evidence"]["unresolved"]
        if any(row["reason"] != "player-approval" for row in unresolved):
            raise ValueError("unresolved source roles or restrictions prevent correspondence approval")
        if any(t not in group["evidence"]["players"] for t in group["evidence"]["source_players"]):
            raise ValueError("every target role requires a specified player")
        if unresolved and (decision.get("approved_players") != group["evidence"]["players"] or not decision.get("rationale")):
            raise ValueError("new or incompatible role players require explicit review and rationale")
    elif "approved_players" in decision:
        raise ValueError("player approval requires a proposed mapping")
    if action == "leave":
        accepted = {row["id"] for row in active if row["claim"] == claim
                    and row["submission"]["action"] == "accept-correspondence"}
        if set(refs) != accepted or claim in handled and not accepted:
            raise ValueError("reversing a correspondence requires its exact supersession")
        if refs and not decision.get("rationale"):
            raise ValueError("a superseding leave requires a reason")
    elif set(refs) != {row["id"] for row in conflicts} or claim in handled and not refs:
        raise ValueError("correspondence requires explicit supersession of contrary leaves")
    if (refs or related) and action != "leave" and not str(decision.get("rationale") or "").strip():
        raise ValueError("contrary evidence requires a supersession rationale")
    entry = {"id": decision_id, "claim": claim, "members": members, "group": group,
             "submission": decision, "contrary_assessments": related, "work": report["work"]}
    prior.append(entry)
    return {"reason": "completed", "decision": entry}


def step_bundle(paths, envelope, review_dir, *, nominations_path, mappings_path=None, decision=None, group_id=None,
                document_paths=(), minimum_score=0, max_decisions=100, max_items, max_pairs):
    from gnd.evolve.consolidation_inputs import load_bundle
    from gnd.evolve.service import _missing_artifact

    if not review_dir or min(max_decisions, max_items, max_pairs, minimum_score) < 0 or minimum_score > 100:
        raise ValueError("multiple sources require --review-dir DIR and valid review limits")
    directory = Path(review_dir).absolute()
    bundle = load_bundle(paths, envelope)
    nominations = load_nominations(nominations_path, bundle) if nominations_path else []
    mappings = read_mappings(mappings_path, bundle) if mappings_path else []
    directory.mkdir(mode=0o700, exist_ok=True)
    with retained_root(directory) as fd:
        flock(fd, LOCK_EX)
        stat = os.fstat(fd)
        try:
            raw, stamp = read_regular_bounded_at(fd, _JOURNAL, max_bytes=_CAP)
        except (ArtifactError, FileNotFoundError) as error:
            if not _missing_artifact(error):
                raise
            stamp = None
            state = {"version": 2, "ledger": uuid.uuid4().hex, "subject": bundle.identity,
                     "lineage": {s.sha256: s.sha256 for s in bundle.sources}, "decisions": [], "head": digest([])}
        else:
            state = input_policy.loads(raw, max_bytes=_CAP)
            required = {"version", "subject", "ledger", "lineage", "decisions", "head"}
            if (not isinstance(state, dict) or set(state) != required or state["version"] != 2
                    or not isinstance(state["subject"], dict) or set(state["subject"]) != {"roots", "pins", "origin_sha256"}
                    or not isinstance(state["lineage"], dict) or not isinstance(state["decisions"], list)):
                raise ValueError("invalid consolidation review journal")
        result = _review(bundle, state, decision, nominations=nominations, mappings=mappings, document_paths=document_paths,
                         minimum_score=minimum_score, max_decisions=max_decisions, max_items=max_items,
                         max_pairs=max_pairs, group_id=group_id)
        if result["reason"] == "completed":
            state["head"] = digest(result["decision"])
        if stamp is None or result["reason"] == "completed":
            payload = canonical_json_bytes(state, exact_numbers=True)
            if len(payload) > _CAP:
                raise ValueError("review journal exceeds its byte limit")
            publish_leaf_atomic(directory, _JOURNAL, payload, expected=stamp, expected_root=(stat.st_dev, stat.st_ino))
        return result
