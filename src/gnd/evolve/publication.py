"""Prepare, approve and atomically publish one exact reviewed consolidation destination."""

import base64
import os
import stat
import uuid
from fcntl import LOCK_EX, flock

from gnd import input_policy
from gnd.artifacts import (
    ArtifactError,
    canonical_json_bytes,
    inventory_tree,
    is_sha256_hex,
    publish_directory_once,
    publish_leaf_atomic,
    read_regular_bounded_at,
    sha256_hex,
)
from gnd.evolve.consolidation_inputs import digest, envelope_at, load_bundle
from gnd.evolve.cross_candidates import discover_bundle, load_nominations
from gnd.evolve.cross_mappings import read_mappings
from gnd.evolve.cross_review import (
    _CAP,
    _JOURNAL,
    _claims,
    source_player_signatures,
    verified_history,
)
from gnd.evolve.nominations import _verify_documents, located_spans, read_input
from gnd.evolve.publication_checks import validate_destination
from gnd.evolve.publication_model import Destination
from gnd.evolve.service import _missing_artifact
from gnd.model import load_model
from gnd.model._paths import retained_root
from gnd.safefs import _rename_noreplace

_PUBLICATION = "consolidation-publications.json"


def _load(fd, name):
    raw, stamp = read_regular_bounded_at(fd, name, max_bytes=_CAP)
    return input_policy.loads(raw, max_bytes=_CAP), stamp


def _publication_state(fd, ledger):
    try:
        state, stamp = _load(fd, _PUBLICATION)
    except (OSError, ArtifactError) as error:
        if not _missing_artifact(error):
            raise
        return {
            "version": 1,
            "ledger": ledger,
            "approvals": {},
            "intents": {},
            "completed": {},
        }, None
    if (
        not isinstance(state, dict)
        or set(state) != {"version", "ledger", "approvals", "intents", "completed"}
        or state["version"] != 1
        or state["ledger"] != ledger
        or not all(isinstance(state[k], dict) for k in ("approvals", "intents", "completed"))
    ):
        raise ValueError("invalid publication journal")
    for intent in (*state["intents"].values(), *state["completed"].values()):
        if not isinstance(intent, dict) or set(intent) != {
            "stage",
            "preview_sha256",
            "receipt_sha256",
        }:
            raise ValueError("invalid publication intent")
        stage = intent["stage"]
        if not isinstance(stage, str) or not stage.startswith(".gnd-consolidation-stage-"):
            raise ValueError("invalid publication staging name")
        suffix = stage.removeprefix(".gnd-consolidation-stage-")
        if len(suffix) != 32 or any(c not in "0123456789abcdef" for c in suffix):
            raise ValueError("invalid publication staging identifier")
        if not all(is_sha256_hex(intent[k]) for k in ("preview_sha256", "receipt_sha256")):
            raise ValueError("invalid publication intent digests")
    return state, stamp


def _approval_choices(path, subject):
    if not path:
        return {"identity_pairs": [], "same_results": [], "lift_constraints": []}
    raw, _ = read_input(path, input_policy.MAX_BYTES)
    data = input_policy.loads(raw)
    fields = ("identity_pairs", "same_results", "lift_constraints")
    if isinstance(data, dict) and data.get("version") in (2, 3):
        fields += ("equivalent_types", "retain_source_roles")
    if (
        not isinstance(data, dict)
        or set(data) != {"version", "subject", *fields}
        or type(data["version"]) is not int
        or data["version"] not in (1, 2, 3)
        or data["subject"] != subject
        or not all(isinstance(data[k], list) for k in fields)
    ):
        raise ValueError("publication choices require the current source set and decision lists")
    for entry in data.get("equivalent_types", []):
        if data["version"] == 2:
            if not isinstance(entry, list):
                raise ValueError("version 2 equivalent_types entries must be member lists")
            continue
        if not isinstance(entry, dict) or set(entry) not in (
            {"members"},
            {"members", "display_name"},
        ):
            raise ValueError(
                "version 3 equivalent_types entries require members and optional display_name"
            )
        if "display_name" in entry:
            name = entry["display_name"]
            if (
                not isinstance(name, str)
                or not name
                or name != name.strip()
                or not name.isprintable()
                or any(ch in name for ch in "{}:")
            ):
                raise ValueError(
                    "display_name must be printable, trimmed reading text without braces or a colon"
                )
    return {k: data[k] for k in fields}


def _type_equivalences(report, choices):
    equivalences = []
    used_members = set()
    for entry in choices.get("equivalent_types", []):
        members = entry["members"] if isinstance(entry, dict) else entry
        if (
            not isinstance(members, list)
            or len(members) < 2
            or not all(isinstance(m, str) for m in members)
            or len(set(members)) != len(members)
            or used_members.intersection(members)
        ):
            raise ValueError("equivalence requires disjoint, explicitly reviewed groups")
        matches = [
            g
            for g in report["groups"]
            if g.get("assessment", {}).get("relation") == "equivalent"
            and set(g["members"]) == set(members)
        ]
        if len(matches) != 1:
            raise ValueError("equivalence requires an exact evidence-bearing nomination")
        (group,) = matches
        if isinstance(entry, dict) and "display_name" in entry:
            group = {**group, "display_name": entry["display_name"]}
        equivalences.append(group)
        used_members.update(members)
    return equivalences


def _accepted(report, journal, bundle, choices):
    history = journal["decisions"]
    verified_history(journal)
    if journal["subject"] != report["subject"]:
        raise ValueError("review ledger does not bind the current sources")
    superseded = {ref for row in history for ref in row["submission"].get("supersedes", [])}
    active = [row for row in history if row["id"] not in superseded and "group" in row]
    groups = [g for g in report["groups"] if g["signal"] == "proposed-mapping"]
    if not groups and not choices.get("equivalent_types"):
        raise ValueError(
            "publication needs reviewed source role correspondences or type equivalences"
        )
    aliases = {
        r["alias"]: [journal["lineage"].get(r["origin"], r["origin"]), r["kind"], r["local_id"]]
        for r in bundle.table["declarations"]
    }
    retained = choices.get("retain_source_roles", [])
    if (
        not all(isinstance(k, str) for k in retained)
        or len(set(retained)) != len(retained)
        or not set(retained) <= {g["group_id"] for g in groups}
    ):
        raise ValueError("retaining source roles requires distinct current fact mappings")
    equivalences = _type_equivalences(report, choices)
    relevant = []
    retained_decisions = []
    for g in [*groups, *equivalences]:
        _, claim = _claims(aliases, g)
        decisions = [r for r in active if r["claim"] == claim]
        if g["group_id"] in retained:
            if len(decisions) != 1 or decisions[0]["submission"]["action"] != "leave":
                raise ValueError("retaining source roles requires a current leave on the mapping")
            relevant.append(decisions[0]["id"])
            retained_decisions.append(
                {
                    "members": g["members"],
                    "group_id": g["group_id"],
                    "decision": decisions[0]["id"],
                    "rationale": decisions[0]["submission"].get("rationale"),
                    **(
                        {"approved_source_players": source_player_signatures(g, bundle)}
                        if "approved_source_players" in decisions[0]["submission"]
                        else {}
                    ),
                }
            )
            continue
        accepted = [r for r in decisions if r["submission"]["action"] == "accept-correspondence"]
        if len(accepted) != 1:
            raise ValueError("a selected source mapping requires current correspondence approval")
        relevant.append(accepted[0]["id"])
        comparisons = [
            set(g["members"]),
            *(set(v) for v in g["evidence"].get("source_players", {}).values()),
        ]
        comparable = [{tuple(aliases[m]) for m in members} for members in comparisons]
        known = {digest(a) for a in accepted[0].get("contrary_assessments", [])}
        if any(
            group.get("assessment")
            and group["assessment"]["relation"] != "equivalent"
            and any(len(m.intersection(group["members"])) >= 2 for m in comparisons)
            and digest(group["assessment"]) not in known
            for group in report["groups"]
        ):
            raise ValueError(
                "new contrary entity evidence requires a fresh correspondence decision"
            )
        for row in active:
            contrary_type = row["group"].get("assessment", {}).get("relation")
            if (
                row["submission"]["action"] == "leave"
                or (g in equivalences and contrary_type and contrary_type != "equivalent")
            ) and any(len(s.intersection(map(tuple, row["members"]))) >= 2 for s in comparable):
                raise ValueError(
                    "a current leave or contrary type decision conflicts with the selected publication"
                )
    selected = [g for g in groups if g["group_id"] not in retained]
    if any(
        set(r["members"]).intersection(g["members"]) for r in retained_decisions for g in selected
    ):
        raise ValueError("retained source roles conflict with a selected fact mapping")
    return selected, equivalences, retained_decisions, sorted(relevant)


def _prepare(paths, envelope, args, journal, destination, directory, *, installed_choices=None):
    bundle = load_bundle(paths, envelope)
    claims = load_nominations(args.nominations, bundle) if args.nominations else []
    mappings = read_mappings(args.mappings, bundle) if args.mappings else []
    report = discover_bundle(
        bundle,
        nominations=claims,
        mappings=mappings,
        document_paths=args.document,
        max_items=args.max_items,
        max_pairs=args.max_pairs,
    )
    if not report["complete"]:
        raise ValueError("a partial discovery cannot authorize a publication")
    if any(
        row["missing_documents"] or row["unchecked_spans"]
        for row in report["document_verification"]
    ):
        raise ValueError("publication requires every declared source document and occurrence")
    required = []
    for source in bundle.sources:
        for _, rule, _ in source.index.iter_constraints_shared():
            spans, _ = located_spans(rule.get("provenance"))
            required.extend(spans)
    for declaration in bundle.declarations.values():
        spans, _ = located_spans(declaration.get("provenance"))
        required.extend(spans)
    required.extend(o["span"] for o in bundle.table["occurrences"] if o["span"])
    _verify_documents(
        {(s["document_sha256"], s["start"], s["end"], s["excerpt_sha256"]) for s in required},
        args.document,
    )
    choices = _approval_choices(args.publication_choices, bundle.identity)
    groups, equivalents, retained, approvals = _accepted(report, journal, bundle, choices)
    mapped = {alias for group in groups for alias in group["members"]}
    builder = Destination(
        bundle, choices, equivalents, mapped_fact_aliases=mapped,
        replay_legacy_names=choices == installed_choices
        and all(isinstance(entry, list) for entry in choices.get("equivalent_types", [])),
    )
    files = builder.build(groups)
    verdicts = validate_destination(builder, files, args.document, directory)
    effects = {
        "mappings": builder.audit,
        **({"retained_source_roles": retained} if retained else {}),
        "source_modes": {s.sha256: (s.model.source or {}).get("mode") for s in bundle.sources},
        "source_documents": {
            s.sha256: (s.model.source or {}).get("documents", []) for s in bundle.sources
        },
        "textual_fidelity": "requires-independent-reader"
        if required or args.document
        else "unassessed-model-only",
        "occurrences": len(builder.occurrences),
        "identity_pairs": choices["identity_pairs"],
        "same_results": choices["same_results"],
        "drops": [
            {k: o[k] for k in ("origin", "fact", "row", "span_index", "drops")}
            for o in builder.occurrences
            if o["drops"]
        ],
        "constraints": verdicts,
        "carried_or_projected_facts": sorted(builder.facts),
    }
    chosen_names = {group["display_name"]: [] for group in equivalents if "display_name" in group}
    if chosen_names:
        for target, obj in sorted(builder.objects.items()):
            if obj["name"] in chosen_names:
                chosen_names[obj["name"]].append(target)
        collisions = {name: targets for name, targets in chosen_names.items() if len(targets) > 1}
        if collisions:
            effects["display_name_collisions"] = collisions
    files["reviewed-proposal.json"] = canonical_json_bytes(
        {
            "subject": bundle.identity,
            "decisions": approvals,
            "choices": choices,
            "effects": effects,
        },
        exact_numbers=True,
    )
    inventory = {name: sha256_hex(data) for name, data in files.items()}
    if envelope is not None:
        route = {"union_sha256": envelope.sha256}
    else:
        route = {
            "root_order": [read_input(path, input_policy.MAX_BYTES)[1].sha256 for path in paths]
        }
        if sorted(route["root_order"]) != bundle.identity["roots"]:
            raise ValueError("a root changed while preparing the preview")
    subject = {
        "version": 1,
        "ledger": journal["ledger"],
        "subject": bundle.identity,
        "route": route,
        "destination": str(destination),
        "decisions": approvals,
        "choices": choices,
        "effects_sha256": digest(effects),
        "files_sha256": digest(inventory),
    }
    approval = {**subject, "preview_sha256": digest(subject)}
    return {
        "reason": "needs-publication-approval",
        "approval_subject": approval,
        "effects": effects,
        "files": inventory,
    }, files


def _inspect(path, intent):
    raw, _ = read_input(path / "receipt.json", input_policy.MAX_BYTES)
    if sha256_hex(raw) != intent["receipt_sha256"]:
        raise ValueError("existing destination receipt differs from the publication intent")
    receipt = input_policy.loads(raw)
    expected = {**receipt["files"], "receipt.json": intent["receipt_sha256"]}
    inventory = inventory_tree(path)
    if (
        any(f.executable for f in inventory.files)
        or {f.path: f.sha256 for f in inventory.files} != expected
    ):
        raise ValueError("publication tree differs from the committed receipt")
    return receipt


def publication_step(paths, envelope, args):
    if not args.review_dir or not args.destination or not args.destination.name:
        raise ValueError("publication requires a review directory and a fresh named destination")
    directory = args.review_dir.absolute()
    destination = args.destination.absolute()
    if (
        ".." in destination.parts
        or destination == directory
        or destination in directory.parents
        or directory in destination.parents
        or any(destination == p.absolute() or destination in p.absolute().parents for p in paths)
    ):
        raise ValueError("destination aliases a source or the review directory")
    with retained_root(directory) as fd, retained_root(destination.parent) as parent_fd:
        flock(fd, LOCK_EX)
        if args.preview or args.approve:
            return _locked(paths, envelope, args, fd, parent_fd, directory, destination)
        lock = ".gnd-consolidation-lock-" + sha256_hex(os.fsencode(destination.name))
        lockfd = os.open(lock, os.O_RDONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600, dir_fd=parent_fd)
        try:
            if not stat.S_ISREG(os.fstat(lockfd).st_mode):
                raise ValueError("publication lock must be a regular file")
            flock(lockfd, LOCK_EX)
            return _locked(paths, envelope, args, fd, parent_fd, directory, destination)
        finally:
            os.close(lockfd)


def _locked(paths, envelope, args, fd, parent_fd, directory, destination):
    journal, _ = _load(fd, _JOURNAL)
    state, stamp = _publication_state(fd, journal["ledger"])
    identity = os.fstat(fd)
    dest_key = str(destination)

    def save():
        nonlocal stamp
        payload = canonical_json_bytes(state, exact_numbers=True)
        if len(payload) > _CAP:
            raise ValueError("publication journal exceeds its byte limit")
        stamp = publish_leaf_atomic(
            directory,
            _PUBLICATION,
            payload,
            expected=stamp,
            expected_root=(identity.st_dev, identity.st_ino),
        )

    intent = state["intents"].get(dest_key) or state["completed"].get(dest_key)
    present = os.path.lexists(destination)
    if present:
        if not intent or not (args.recover or args.publish):
            raise ValueError("publication requires a fresh destination")
        receipt = _inspect(destination, intent)
        if args.publish:
            preview, _ = _prepare(
                paths, envelope, args, journal, destination, directory,
                installed_choices=receipt["approval"]["choices"],
            )
            key = preview["approval_subject"]["preview_sha256"]
            if (
                key != intent["preview_sha256"]
                or state["approvals"].get(key) != receipt["approval"]
            ):
                raise ValueError("the published receipt belongs to a different approval")
        if dest_key in state["intents"]:
            os.fsync(parent_fd)
            state["completed"][dest_key] = state["intents"].pop(dest_key)
            save()
        return {"reason": "already-published", "receipt_sha256": intent["receipt_sha256"]}
    if dest_key in state["completed"]:
        raise ValueError("the recorded destination has disappeared")
    if args.recover and not intent:
        raise ValueError("no durable publication intent for this destination")
    preview, files = _prepare(paths, envelope, args, journal, destination, directory)
    expected = preview["approval_subject"]
    key = expected["preview_sha256"]
    if args.preview:
        contents = {}
        for name, raw in files.items():
            try:
                contents[name] = {"utf8": raw.decode("utf-8")}
            except UnicodeDecodeError:
                contents[name] = {"base64": base64.b64encode(raw).decode("ascii")}
        return {**preview, "contents": contents}
    if args.approve:
        raw, _ = read_input(args.approve, input_policy.MAX_BYTES)
        approval = input_policy.loads(raw)
        if (
            not isinstance(approval, dict)
            or set(approval) != expected.keys() | {"actor", "scope"}
            or any(approval[k] != v for k, v in expected.items())
            or not all(
                isinstance(approval[k], str) and approval[k].strip() for k in ("actor", "scope")
            )
        ):
            raise ValueError("approval requires this exact preview, destination, actor and scope")
        if key in state["approvals"] and state["approvals"][key] != approval:
            raise ValueError("the preview already has a different recorded approval")
        state["approvals"][key] = approval
        save()
        return {"reason": "approved-publication", "preview_sha256": key}
    approval = state["approvals"].get(key)
    if not approval:
        raise ValueError("no current approval for this exact route and destination preview")
    receipt = {"approval": approval, "files": preview["files"]}
    files["receipt.json"] = canonical_json_bytes(receipt, exact_numbers=True)
    receipt_sha = sha256_hex(files["receipt.json"])
    if intent and intent["receipt_sha256"] != receipt_sha:
        if args.recover:
            raise ValueError("withdrawn intent requires publishing the newly approved preview")
        # Only the explicit publish of a newly approved, fresh destination can
        # replace an unpublished intent. Its previous stage stays isolated.
        intent = None
    if not intent:
        intent = {
            "receipt_sha256": receipt_sha,
            "preview_sha256": key,
            "stage": ".gnd-consolidation-stage-" + uuid.uuid4().hex,
        }
        state["intents"][dest_key] = intent
        save()
    stage = destination.parent / intent["stage"]
    if os.path.lexists(stage) and not os.path.lexists(stage / "receipt.json"):
        # A writer may have stopped before installing its final marker. Never
        # remove a directory whose creation cannot be authenticated on restart.
        intent["stage"] = ".gnd-consolidation-stage-" + uuid.uuid4().hex
        save()
        stage = destination.parent / intent["stage"]
    if os.path.lexists(stage):
        _inspect(stage, intent)
    else:
        parent = os.fstat(parent_fd)
        publish_directory_once(
            destination.parent,
            stage.name,
            files,
            manifest_name="receipt.json",
            private=True,
            expected_root=(parent.st_dev, parent.st_ino),
        )
    _inspect(stage, intent)
    load_model(stage / "model.orm.json")
    # A root, transport, pin, review sidecar or document can change while the
    # tree is staged. Recompute its approval immediately before visibility.
    current_envelope = envelope_at(paths[0]) if envelope is not None else None
    current, _ = _prepare(paths, current_envelope, args, journal, destination, directory)
    if current["approval_subject"] != expected:
        raise ValueError("inputs changed during publication")
    if not os.path.samestat(
        os.stat(destination.parent, follow_symlinks=False), os.fstat(parent_fd)
    ):
        raise ValueError("publication parent changed while staging")
    _rename_noreplace(parent_fd, stage.name, parent_fd, destination.name)
    os.fsync(parent_fd)
    state["completed"][dest_key] = state["intents"].pop(dest_key)
    save()
    return {"reason": "published", "destination": dest_key, "receipt_sha256": receipt_sha}
