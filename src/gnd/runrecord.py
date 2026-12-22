"""The record of an ontology run: its documents, its rounds and its checkpoints.

A run grows one model over an ordered list of documents, one growth round a
document. The run record (``gnd-run-v1``) is a JSON file beside the model
that holds what no other artifact does: the documents in order with their
digests, each round with the model digest it left, the rounds held for a
specification gap, and the checkpoints that were reviewed. ``status`` reads
it and says what the run owes next, by the rule the ``gnd-ontology`` skill
states. ``checkpoint`` writes the packet a reviewer reads. The normative home
of the formats is ``run-format.md`` in the gnd-ontology references.

The record is untrusted input: it is read under a byte cap and checked key by
key, and every path in it stays inside the record's directory.
"""

from __future__ import annotations

import json
from collections import defaultdict, deque
from pathlib import Path, PurePosixPath
from typing import Any, Final

from gnd.artifacts import canonical_json_bytes
from gnd.artifacts import sha256_hex as _sha
from gnd.datafile import DataFileError, parse_data

__all__ = [
    "DEFAULT_INTERVAL",
    "MAX_BYTES",
    "MAX_DOCUMENTS",
    "PACKET_FORMAT",
    "RUN_FORMAT",
    "STATUS_FORMAT",
    "RunError",
    "add_round",
    "checkpoint",
    "init",
    "load_run",
    "parse_run",
    "run_command",
    "status",
]

RUN_FORMAT: Final = "gnd-run-v1"
STATUS_FORMAT: Final = "gnd-run-status-v1"
PACKET_FORMAT: Final = "gnd-checkpoint-packet-v1"
READINESS_FORMAT: Final = "gnd-readiness-v1"
#: The finder signals that mark a family: fact types that overlap by structure, or that a reviewer nominated.
FAMILY_SIGNALS: Final = ("role-players", "contained-parts", "nominated")
MAX_BYTES: Final = 4 * 1_048_576
MAX_DOCUMENTS: Final = 4096
MAX_TEXT: Final = 4096
DEFAULT_INTERVAL: Final = 10
OUTCOMES: Final = ("applied", "held")
_HEX: Final = frozenset("0123456789abcdef")


class RunError(ValueError):
    """A run record, or a step on one, that is refused."""


def _fail(path: str, problem: str) -> RunError:
    return RunError(f"{path}: {problem}")


def _mapping(value: Any, path: str, required: tuple[str, ...], optional: tuple[str, ...] = ()) -> dict[str, Any]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise _fail(path, "must be a mapping")
    missing = [key for key in required if key not in value]
    unknown = sorted(set(value) - set(required) - set(optional))
    if missing or unknown:
        raise _fail(path, f"lacks {', '.join(missing)}" if missing else f"has unknown keys {', '.join(unknown)}")
    return value


def _text(value: Any, path: str, most: int = MAX_TEXT) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > most:
        raise _fail(path, f"must be a non-empty text of at most {most} characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise _fail(path, "must be text that UTF-8 can write") from None
    return value


def _digest(value: Any, path: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or not set(value) <= _HEX:
        raise _fail(path, "must be a SHA-256 digest in lower-case hex")
    return value


def _relative(value: Any, path: str) -> str:
    """A path inside the record's directory, written with forward slashes."""
    text = _text(value, path, 1024)
    pure = PurePosixPath(text)
    if pure.is_absolute() or "\\" in text or any(part in ("..", "") for part in pure.parts) or not pure.parts:
        raise _fail(path, "must be a relative path inside the run's directory")
    return text


def _whole(value: Any, path: str, least: int = 0, most: int = 1_000_000) -> int:
    if type(value) is not int or not least <= value <= most:
        raise _fail(path, f"must be a whole number from {least} to {most}")
    return value


def _sequence(value: Any, path: str, most: int) -> list[Any]:
    if not isinstance(value, list) or len(value) > most:
        raise _fail(path, f"must be a list of at most {most} entries")
    return value


def _ids(value: Any, path: str) -> list[str]:
    return [_text(item, f"{path}[{number}]", 256) for number, item in enumerate(_sequence(value, path, MAX_DOCUMENTS))]


def _span(value: Any, path: str) -> dict[str, Any]:
    span = _mapping(value, path, ("document_sha256", "start", "end", "excerpt_sha256"))
    _digest(span["document_sha256"], f"{path}.document_sha256")
    _digest(span["excerpt_sha256"], f"{path}.excerpt_sha256")
    start = _whole(span["start"], f"{path}.start", 0, 2**40)
    _whole(span["end"], f"{path}.end", start + 1, 2**40)
    return dict(span)


def parse_run(document: Any) -> dict[str, Any]:
    """DOCUMENT as a checked run record; raises RunError naming the first key it refuses."""
    root = _mapping(document, "run", ("format", "model", "interval", "documents", "rounds", "checkpoints"),
                    ("needs", "document_type"))
    if root["format"] != RUN_FORMAT:
        raise _fail("run.format", f"expected {RUN_FORMAT!r}")
    model = _mapping(root["model"], "run.model", ("path", "sha256_at_init"), ("rekey_history",))
    run: dict[str, Any] = {
        "format": RUN_FORMAT,
        "model": {"path": _relative(model["path"], "run.model.path"),
                  "sha256_at_init": _digest(model["sha256_at_init"], "run.model.sha256_at_init")},
        "interval": _whole(root["interval"], "run.interval", 1, MAX_DOCUMENTS),
        "needs": _relative(root["needs"], "run.needs") if root.get("needs") is not None else None,
        "document_type": _text(root["document_type"], "run.document_type", 256)
        if root.get("document_type") is not None else None,
        "documents": [], "rounds": [], "checkpoints": []}
    if "rekey_history" in model:
        history = _sequence(model["rekey_history"], "run.model.rekey_history", MAX_DOCUMENTS)
        run["model"]["rekey_history"] = [_digest(item, "run.model.rekey_history") for item in history]
    seen: set[str] = set()
    for number, entry in enumerate(_sequence(root["documents"], "run.documents", MAX_DOCUMENTS)):
        path = f"run.documents[{number}]"
        row = _mapping(entry, path, ("id", "path", "sha256"), ("amends",))
        identifier = _text(row["id"], f"{path}.id", 512)
        if identifier in seen:
            raise _fail(f"{path}.id", "repeats an earlier document")
        amends = row.get("amends")
        if amends is not None and _text(amends, f"{path}.amends", 512) not in seen:
            raise _fail(f"{path}.amends", "names no earlier document")
        seen.add(identifier)
        run["documents"].append({"id": identifier, "path": _relative(row["path"], f"{path}.path"),
                                 "sha256": _digest(row["sha256"], f"{path}.sha256"), "amends": amends})
    if not run["documents"]:
        raise _fail("run.documents", "a run has at least one document")
    rounds: set[str] = set()
    applied: set[str] = set()
    waiting: set[str] = set()
    for number, entry in enumerate(_sequence(root["rounds"], "run.rounds", MAX_DOCUMENTS)):
        path = f"run.rounds[{number}]"
        row = _mapping(entry, path, ("round", "document", "reply_sha256", "outcome", "model_sha256", "reused",
                                     "host_drops", "open_questions", "excess_entities"),
                       ("specification_gap", "rerun_of"))
        identifier = _text(row["round"], f"{path}.round", 256)
        if identifier in rounds:
            raise _fail(f"{path}.round", "repeats an earlier round")
        if _text(row["document"], f"{path}.document", 512) not in seen:
            raise _fail(f"{path}.document", "names no document of the run")
        if not isinstance(row["outcome"], str) or row["outcome"] not in OUTCOMES:
            raise _fail(f"{path}.outcome", f"must be one of {', '.join(OUTCOMES)}")
        if not isinstance(row["excess_entities"], bool):
            raise _fail(f"{path}.excess_entities", "must be true or false")
        held = row["outcome"] == "held"
        if held != ("specification_gap" in row):
            raise _fail(path, "a held round, and only a held round, has a specification_gap")
        if not held:
            if row["document"] in applied:
                raise _fail(f"{path}.document", "already has an applied round: a document is counted once")
            applied.add(row["document"])
        rerun_of = row.get("rerun_of")
        if rerun_of is not None:
            # A rerun answers one earlier held round that no other round has answered.
            if held or _text(rerun_of, f"{path}.rerun_of", 256) not in waiting:
                raise _fail(f"{path}.rerun_of", "names no earlier held round that still waits, or is on a held round")
            waiting.discard(rerun_of)
        if held:
            waiting.add(identifier)
        reused = _mapping(row["reused"], f"{path}.reused", ("object_types", "fact_types"))
        drops = []
        for index, drop in enumerate(_sequence(row["host_drops"], f"{path}.host_drops", MAX_DOCUMENTS)):
            there = f"{path}.host_drops[{index}]"
            item = _mapping(drop, there, ("kind", "id", "reason"))
            drops.append({key: _text(item[key], f"{there}.{key}") for key in ("kind", "id", "reason")})
        questions = []
        for index, question in enumerate(_sequence(row["open_questions"], f"{path}.open_questions", MAX_DOCUMENTS)):
            there = f"{path}.open_questions[{index}]"
            item = _mapping(question, there, ("note", "quote"), ("step",))
            questions.append({"note": _text(item["note"], f"{there}.note"), "quote": _text(item["quote"], f"{there}.quote"),
                              **({"step": _whole(item["step"], f"{there}.step", 0, 99)} if "step" in item else {})})
        parsed = {"round": identifier, "document": row["document"],
                  "reply_sha256": _digest(row["reply_sha256"], f"{path}.reply_sha256"), "outcome": row["outcome"],
                  "model_sha256": _digest(row["model_sha256"], f"{path}.model_sha256"),
                  "reused": {key: _ids(reused[key], f"{path}.reused.{key}") for key in ("object_types", "fact_types")},
                  "host_drops": drops, "open_questions": questions, "excess_entities": row["excess_entities"]}
        if held:
            gap = _mapping(row["specification_gap"], f"{path}.specification_gap", ("note", "span"))
            parsed["specification_gap"] = {"note": _text(gap["note"], f"{path}.specification_gap.note"),
                                           "span": _span(gap["span"], f"{path}.specification_gap.span")}
        if rerun_of is not None:
            parsed["rerun_of"] = rerun_of
        rounds.add(identifier)
        run["rounds"].append(parsed)
    for number, entry in enumerate(_sequence(root["checkpoints"], "run.checkpoints", MAX_DOCUMENTS)):
        path = f"run.checkpoints[{number}]"
        row = _mapping(entry, path, ("documents_reviewed", "model_sha256", "excess_entities"))
        if not isinstance(row["excess_entities"], bool):
            raise _fail(f"{path}.excess_entities", "must be true or false")
        reviewed = _whole(row["documents_reviewed"], f"{path}.documents_reviewed", 0, MAX_DOCUMENTS)
        if reviewed > len(applied) or (run["checkpoints"] and reviewed < run["checkpoints"][-1]["documents_reviewed"]):
            raise _fail(f"{path}.documents_reviewed", "counts more documents than have an applied round, or fewer "
                                                      "than an earlier review")
        run["checkpoints"].append({
            "documents_reviewed": reviewed,
            "model_sha256": _digest(row["model_sha256"], f"{path}.model_sha256"),
            "excess_entities": row["excess_entities"]})
    return run


def _read(path: Path, most: int = MAX_BYTES) -> bytes:
    """The bytes of the regular file at PATH, at most MOST of them; a symbolic link is refused."""
    from gnd.artifacts import ArtifactError, ArtifactSizeError, read_regular_bounded

    file = path.absolute()
    try:
        raw, _ = read_regular_bounded(file.parent, file.name, max_bytes=most)
    except ArtifactSizeError:
        raise RunError(f"{path}: exceeds {most} bytes") from None
    except ArtifactError as error:
        if isinstance(error.__cause__, FileNotFoundError):
            raise error.__cause__ from None
        raise RunError(f"{path}: {error}") from None
    return raw


def load_run(path: str | Path) -> tuple[dict[str, Any], bytes]:
    """The checked run record at PATH and its bytes."""
    raw = _read(Path(path))
    try:
        document = parse_data(raw, source=path, max_bytes=MAX_BYTES)
    except DataFileError as error:
        raise RunError(str(error)) from None
    return parse_run(document), raw


def _bytes(run: dict[str, Any]) -> bytes:
    return (json.dumps(run, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _write(path: Path, new: bytes, old: bytes | None) -> None:
    """Write the record whole, and only where the file still holds the bytes that were read."""
    from gnd.safefs import LeafIdentity, atomic_write

    if len(new) > MAX_BYTES:
        raise RunError(f"the record would exceed {MAX_BYTES} bytes; it is left as it was")
    expected = LeafIdentity(kind="absent") if old is None else LeafIdentity(kind="file", sha256=_sha(old))
    atomic_write(path.parent, path.name, new, expected=expected)


def _inside(base: Path, relative: str) -> Path:
    """The file RELATIVE names under BASE; a symbolic link at any step from BASE down is refused."""
    path = base
    for part in PurePosixPath(relative).parts:
        path = path / part
        if path.is_symlink():
            raise RunError(f"{relative}: {part} is a symbolic link; a run's files are plain files in its directory")
    return path


def _named_inside(base: Path, given: str | Path, what: str) -> str:
    """GIVEN as a path relative to BASE, in the record's form; a file outside BASE is refused."""
    try:
        relative = Path(given).absolute().relative_to(base.absolute())
    except ValueError:
        raise RunError(f"{what} {given} is outside the run's directory {base}") from None
    _inside(base, relative.as_posix())
    return relative.as_posix()


def init(run_path: str | Path, *, model: str | Path, documents: list[str | Path], interval: int = DEFAULT_INTERVAL,
         needs: str | Path | None = None, document_type: str | None = None) -> dict[str, Any]:
    """Write a new run record at RUN_PATH for MODEL over DOCUMENTS, in order."""
    path = Path(run_path)
    base = path.absolute().parent
    rows = []
    for document in documents:
        relative = _named_inside(base, document, "document")
        rows.append({"id": Path(document).name, "path": relative, "sha256": _sha(_read(Path(document), 16 * MAX_BYTES)),
                     "amends": None})
    record = {"format": RUN_FORMAT,
              "model": {"path": _named_inside(base, model, "model"),
                        "sha256_at_init": _sha(_read(Path(model), 16 * MAX_BYTES))},
              "interval": interval, "documents": rows, "rounds": [], "checkpoints": [],
              **({"needs": _named_inside(base, needs, "needs file")} if needs is not None else {}),
              **({"document_type": document_type} if document_type is not None else {})}
    if needs is not None:
        _read(Path(needs))
    run = parse_run(record)
    _write(path, _bytes(run), None)
    return run


def _model_digest(base: Path, run: dict[str, Any]) -> str:
    return _sha(_read(_inside(base, run["model"]["path"]), 16 * MAX_BYTES))


def _require_complete_decision(base: Path, run: dict[str, Any], digest: str) -> None:
    from gnd.decision_log import DecisionsError, require_complete

    try:
        require_complete(_inside(base, run["model"]["path"]), digest)
    except (DecisionsError, OSError) as error:
        raise RunError(f"decision recovery required: {error}") from error


def _followed(base: Path, run: dict[str, Any], start: str, *, journal=None) -> list[str]:
    """START and each digest the root's decision log and consolidation journal lead to from it, in order.

    A decide or a consolidation decision changes the root between rounds, and
    the root's own verified decision log and its consolidation journal say
    from which digest to which. A log that does not read, or is not this
    root's, accounts for nothing.
    """
    from gnd import decisions

    reached = [start]
    try:
        decisions_log = decisions.root_changes(_inside(base, run["model"]["path"]))
    except (decisions.DecisionsError, RunError, OSError):
        decisions_log = []
    if journal is None:
        journal = _journal(base, run)
    # An undo can restore earlier bytes. Never replay a transition preceding
    # that undo, even when a held round starts us in the middle of the cycle.
    # If both logs leave the same digest, the reversible journal steps come
    # first: a decision advances the reviewed include and cannot be undone.
    streams = ([(row["model_sha256"], row["after"]) for row in journal], decisions_log)
    following = [defaultdict(deque) for _ in streams]
    positions = [0 for _ in streams]
    for stream, changes in zip(following, streams):
        for position, (before, after) in enumerate(changes):
            if before != after:
                stream[before].append((position, after))
    while True:
        for index, stream in enumerate(following):
            choices = stream.get(reached[-1])
            while choices and choices[0][0] < positions[index]:
                choices.popleft()
            if choices:
                position, after = choices.popleft()
                positions[index] = position + 1
                reached.append(after)
                break
        else:
            return reached


def _journal(base: Path, run: dict[str, Any], *, pin: bool = False) -> list[dict[str, Any]]:
    """Verify the journal, including rekeys preceding the most recent recorded round."""
    from gnd.artifacts import ArtifactError
    from gnd.evolve.service import journal_entries

    try:
        entries = journal_entries(_inside(base, run["model"]["path"]))
    except (ValueError, OSError, ArtifactError) as error:
        raise RunError("restore the consolidation journal and its matching evolution records") from error
    # A later round anchors its own model digest. Keep the rekey history it
    # relied on so deleting the journal cannot silently erase those checks.
    history = [_sha(canonical_json_bytes(entry)) for entry in entries if entry["action"] == "rekey"]
    expected = run["model"].get("rekey_history", [])
    if len(history) < len(expected) or any(a != b for a, b in zip(expected, history)):
        raise RunError("restore the recorded rekey history and its matching evolution records")
    if pin and history:
        run["model"]["rekey_history"] = history
    return entries


def _families(model: Any, finder: dict[str, Any], journal: list[dict[str, Any]], reached: set[str]) -> dict[str, Any]:
    """One outcome for each family of overlapping fact types: consolidated, tied by a rule, or kept with a reason.

    A family is a group of fact types the finder reports by structure or by
    nomination, wherever its members are declared. A confirmed rule that
    names two or more of its members ties it. So does a derivation rule of
    one member that reads another: the two overlap because one is computed
    from the other, and the rule says how. What a rule names is read under
    the keys the validator resolves as fact type names, so a quote or a
    value that spells a member's id ties nothing. A keep with the group's
    present evidence keeps it. A completed consolidation of a family is
    listed from the journal when it led to a digest in REACHED, the digests
    this run accounts for, and the finder no longer reports the group. A
    family with none of these is listed without an outcome.
    """
    from gnd.model_index import ModelIndex
    from gnd.model_queries import named_fact_types

    index = ModelIndex.for_model(model)
    present = {group["group_id"] for group in (*finder["groups"], *finder.get("kept", ()))}
    rows: list[dict[str, Any]] = []
    for entry in journal:
        group = entry.get("group")
        if (isinstance(group, dict) and group.get("kind") == "fact" and group.get("signal") in FAMILY_SIGNALS
                and entry["after"] in reached and entry["group_id"] not in present):
            rows.append({"group_id": entry["group_id"], "signal": group["signal"], "members": group.get("members"),
                         "outcome": "consolidated", "into": group.get("into"), "decision": entry["id"]})
    # Only active members have a current declaration. Match the exact composed
    # address so a constraint or object with the same id cannot supply its owner.
    origins = {entry.composed_address: entry.origin for entry in model._provenance if entry.origin != "model"}
    owners = {str(fact["id"]): origins.get(f"$.fact_types[{position}]", "root")
              for position, fact in enumerate(index.iter_fact_types_shared())}

    def ownership(group):
        return {member: owners[member] for member in group["members"]}

    for keep in finder.get("kept", ()):
        if keep.get("kind") == "fact" and keep.get("signal") in FAMILY_SIGNALS:
            rows.append({"group_id": keep["group_id"], "signal": keep["signal"], "members": keep["members"],
                         "outcome": "kept with a reason", "reason": keep["reason"], "owners": ownership(keep)})
    derived = {str(fact.get("id")): {key: value for key, value in fact.items() if key != "constraints"}
               for fact in index.iter_fact_types_shared()}
    constraints = list(index.iter_constraints_shared())
    for group in finder["groups"]:
        if group["kind"] != "fact" or group["signal"] not in FAMILY_SIGNALS:
            continue
        members = frozenset(group["members"])
        row: dict[str, Any] = {"group_id": group["group_id"], "evidence_sha256": group["evidence_sha256"],
                               "signal": group["signal"], "members": group["members"], "outcome": None,
                               "owners": ownership(group)}
        for reference, rule, host in constraints:
            named = (named_fact_types(rule) | ({str(host.get("id"))} if host is not None else set())) & members
            if rule.get("status") == "confirmed" and len(named) >= 2:
                row.update(outcome="tied by a rule", rule={"constraint": reference, "type": rule.get("type"),
                                                           "names": sorted(named)})
                break
        else:
            for member in sorted(members):
                read = (named_fact_types(derived.get(member)) & members) - {member}
                if read:
                    row.update(outcome="tied by a rule", rule={"derivation_of": member, "names": sorted({member, *read})})
                    break
        if group.get("keep_stale"):
            row["keep_stale"] = True
        rows.append(row)
    return {"families": rows, "without_outcome": sum(1 for row in rows if row["outcome"] is None)}


def _recorded_path(base: Path, run: dict[str, Any], *, journal) -> list[str]:
    """Follow the changes since the last growth. Held rounds never change the root."""
    digest = next((row["model_sha256"] for row in reversed(run["rounds"]) if row["outcome"] == "applied"),
                  run["model"]["sha256_at_init"])
    return _followed(base, run, digest, journal=journal)


def _check_history(run, journal, reached, *, candidate=()):
    """A missing decision-log link must not turn a historical prefix into a live root."""
    known = set(reached)
    for row in reversed(run["rounds"]):
        if row["outcome"] == "applied":
            break
        if row["model_sha256"] not in known:
            raise RunError("restore the changes leading to the held round and reconcile")
    if run["checkpoints"]:
        last = run["checkpoints"][-1]
        if last["documents_reviewed"] == len(_completed(run)) and last["model_sha256"] not in known:
            raise RunError("restore the changes leading to the recorded review and reconcile")
    # An applied proposal can bridge the old and new roots before its round
    # is recorded. Once this path touches the journal it must reach its end.
    known.update(candidate)
    if journal and journal[-1]["after"] not in known and any(row["after"] in known for row in journal):
        raise RunError("restore the changes leading to the latest consolidation and reconcile")


def _check_round_source(document, digest):
    """Match the declared file and every added citation to the run's document."""
    from gnd.evolve.models import (
        ElementLocator,
        EvolutionOperationKind,
        read_evolution_proposal_document,
    )

    try:
        proposal = read_evolution_proposal_document(document)
    except ValueError:
        raise RunError("proposal refused: invalid sample document proposal") from None
    sample = proposal.sample_document
    if sample is not None and sample.sha256 != digest:
        raise RunError("the proposal's sample document differs from the document the run recorded")
    for op in proposal.operations:
        if (op.kind is not EvolutionOperationKind.MODIFY or not isinstance(op.locator, ElementLocator)
                or op.locator.collection != "fact_types"):
            continue
        before, after = op.before, op.after
        if not isinstance(before, dict) or not isinstance(after, dict) or sample is None:
            raise RunError("the fact change lacks its sample document")
        prior = before.get("sample_population", [])
        provenance = after.get("provenance")
        spans = provenance.get("sample_spans") if isinstance(provenance, dict) else None
        if not isinstance(prior, (list, tuple)) or not isinstance(spans, (list, tuple)) or len(spans) <= len(prior):
            raise RunError("the fact change lacks its sample document citations")
        added = (_mapping(item, "citation", ("row", "span")) for item in spans[len(prior):])
        if any(_span(item["span"], "citation.span")["document_sha256"] != digest for item in added):
            raise RunError("the appended citations differ from the run's sample document")


def _applied_by(base: Path, run: dict[str, Any], proposal: str | Path | None, round_id: str, now: str, *,
                reached: list[str], journal, document_sha256: str, appending: bool) -> None:
    """Refuse an applied round the record cannot tie to the model as it is.

    The round's PROPOSAL must start from a digest the record accounts for and
    end at NOW, directly or through recorded decisions. A reply alone never
    explains a changed model.
    """
    if proposal is None:
        raise RunError("an applied round names its proposal with --proposal")
    try:
        document = parse_data(_read(Path(proposal), 16 * MAX_BYTES), source=proposal, max_bytes=16 * MAX_BYTES)
    except DataFileError as error:
        raise RunError(f"proposal refused: {error}") from None
    candidate = document.get("candidate_model") if isinstance(document, dict) else None
    if not isinstance(candidate, dict) or not all(isinstance(value, str) for value in (
            document.get("proposal_id"), document.get("expected_model_sha256"), candidate.get("sha256"))):
        raise RunError("proposal refused: it is not an evolution proposal")
    if document["proposal_id"] != round_id:
        raise RunError(f"the proposal is {document['proposal_id']}, not the round {round_id}")
    if appending or document.get("sample_document") is not None:
        _check_round_source(document, document_sha256)
    if document["expected_model_sha256"] != reached[-1]:
        raise RunError("the proposal does not start from the model the run recorded: reconcile first")
    # An older writer may already have grown from a pre-confirmation backup.
    _require_complete_decision(base, run, document["expected_model_sha256"])
    applied = _followed(base, run, candidate["sha256"], journal=journal)
    _check_history(run, journal, reached, candidate=applied)
    if now != applied[-1]:
        raise RunError("the model is not the one the proposal makes: apply the proposal, or reconcile")


def add_round(run_path: str | Path, *, reply: str | Path, round_id: str, proposal: str | Path | None = None,
              round_file: str | Path | None = None,
              rerun_of: str | None = None, amended_document: str | Path | None = None,
              amends: str | None = None) -> dict[str, Any]:
    """Record one round of the run from its REPLY; returns the round as recorded."""
    from gnd.discover import from_reply
    from gnd.evolve.summary import RoundFileError, read_round_file

    path = Path(run_path)
    base = path.absolute().parent
    run, raw = load_run(path)
    try:
        parsed, reply_sha = from_reply.read_reply(reply)
    except from_reply.ReplyError as error:
        raise RunError(f"reply refused: {error}") from None
    if (amended_document is None) != (amends is None):
        raise RunError("--amended-document and --amends are given together")
    if amended_document is not None:
        if amends not in {row["id"] for row in run["documents"]}:
            raise RunError(f"--amends names no document of the run: {amends}")
        run["documents"].append({"id": Path(amended_document).name,
                                 "path": _named_inside(base, amended_document, "document"),
                                 "sha256": _sha(_read(Path(amended_document), 16 * MAX_BYTES)), "amends": amends})
        run = parse_run(run)
    by_id = {row["id"]: row for row in run["documents"]}
    document = by_id.get(parsed["document"])
    if document is None:
        raise RunError(f"the reply is about {parsed['document']}, which is no document of the run")
    document_bytes = _read(_inside(base, document["path"]), 16 * MAX_BYTES)
    if _sha(document_bytes) != document["sha256"]:
        raise RunError(f"document {document['id']} no longer has the digest the run recorded")
    if any(entry["round"] == round_id for entry in run["rounds"]):
        raise RunError(f"round {round_id} is already recorded")
    applied = {entry["document"] for entry in run["rounds"] if entry["outcome"] == "applied"}
    if document["id"] in applied:
        raise RunError(f"document {document['id']} already has an applied round: a document is counted once")
    held = {entry["round"] for entry in run["rounds"] if entry["outcome"] == "held"}
    cleared = {entry["rerun_of"] for entry in run["rounds"] if "rerun_of" in entry}
    if rerun_of is not None and (rerun_of not in held or rerun_of in cleared):
        raise RunError(f"--rerun-of names no held round that still waits: {rerun_of}")
    waiting = [entry["round"] for entry in run["rounds"] if entry["outcome"] == "held" and entry["round"] not in cleared
               and entry["document"] == document["id"]]
    if waiting and rerun_of not in waiting:
        # Another reply about a document whose round is held is that round's rerun, and is recorded as one.
        raise RunError(f"document {document['id']} has a held round that waits: record this round with "
                       f"--rerun-of {waiting[0]}")
    try:
        gap = from_reply.gap_of(parsed, document_bytes)
    except from_reply.ReplyError as error:
        raise RunError(f"reply refused: {error}") from None
    now = _model_digest(base, run)
    _require_complete_decision(base, run, now)
    journal = _journal(base, run, pin=True)
    reached = _recorded_path(base, run, journal=journal)
    if gap is None:
        _applied_by(base, run, proposal, round_id, now, reached=reached, journal=journal,
                    document_sha256=document["sha256"], appending=bool(parsed["appended_rows"]))
    elif proposal is not None:
        raise RunError("a held round has no proposal")
    else:
        _check_history(run, journal, reached)
    from gnd.datafile import load_model_file
    from gnd.evolve.consolidation_history import check_rekeyed_samples

    model = load_model_file(_inside(base, run["model"]["path"]))
    try:
        check_rekeyed_samples(model, journal)
    except ValueError as error:
        raise RunError(str(error)) from error
    counts = _signals(model, run, [])
    entry: dict[str, Any] = {"round": round_id, "document": document["id"], "reply_sha256": reply_sha,
                             "outcome": "held" if gap is not None else "applied", "model_sha256": now,
                             "reused": {"object_types": [], "fact_types": []}, "host_drops": [],
                             "excess_entities": counts["entity_types"] > counts["fact_types"],
                             "open_questions": [{key: question[key] for key in ("note", "quote", "step") if key in question}
                                                for question in parsed["open_questions"]]}
    if gap is not None:
        if now != reached[-1]:
            raise RunError("a held round leaves the model as it was, and the model's digest has moved")
        if rerun_of is not None:
            raise RunError("a rerun that declares a gap is a new held round: give no --rerun-of")
        entry["specification_gap"] = gap
    if rerun_of is not None:
        entry["rerun_of"] = rerun_of
    if round_file is not None:
        try:
            logged = read_round_file(round_file)
        except RoundFileError as error:
            raise RunError(str(error)) from None
        if logged.round != round_id or logged.document != document["id"]:
            raise RunError("the round file is of another round or document")
        for item in logged.reused:
            entry["reused"][item.collection].append(item.id)
        entry["host_drops"] = [{"kind": drop.kind, "id": drop.id, "reason": drop.reason} for drop in logged.host_drops]
    run["rounds"].append(entry)
    _write(path, _bytes(parse_run(run)), raw)
    return entry


def _completed(run: dict[str, Any]) -> list[str]:
    """The documents with an applied round, in the order of their rounds."""
    return [entry["document"] for entry in run["rounds"] if entry["outcome"] == "applied"]


def _waiting(run: dict[str, Any]) -> list[dict[str, Any]]:
    """The held rounds no later round reruns."""
    cleared = {entry["rerun_of"] for entry in run["rounds"] if "rerun_of" in entry}
    return [entry for entry in run["rounds"] if entry["outcome"] == "held" and entry["round"] not in cleared]


def _signals(model: Any, run: dict[str, Any], since: list[str]) -> dict[str, Any]:
    """The two early-review signals of MODEL: shared role players among the fact types of the
    documents in SINCE, and more entity types than fact types."""
    from gnd.evolve.nominations import located_spans
    from gnd.model_index import ModelIndex
    from gnd.refscheme import fact_type_signatures

    index = ModelIndex.for_model(model)
    digests = {row["sha256"] for row in run["documents"] if row["id"] in since}
    signatures = fact_type_signatures(index)
    by_signature: dict[tuple[str, ...], list[str]] = {}
    for identifier, signature in sorted(signatures.items()):
        by_signature.setdefault(signature, []).append(identifier)
    recent = set()
    for fact_type in index.iter_fact_types_shared():
        spans, _ = located_spans(fact_type.get("provenance"))
        if any(span["document_sha256"] in digests for span in spans):
            recent.add(str(fact_type.get("id")))
    shared = sorted(member for members in by_signature.values() if len(members) > 1 and recent & set(members)
                    for member in members)
    entities = sum(1 for row in index.object_types_by_id().values() if row.get("kind") == "entity")
    return {"shared_role_players": shared, "entity_types": entities, "fact_types": len(signatures)}


def status(run_path: str | Path) -> dict[str, Any]:
    """What the run at RUN_PATH has done and what it owes next (``gnd-run-status-v1``)."""
    from gnd.datafile import load_model_file
    from gnd.evolve.consolidation_history import check_rekeyed_samples

    path = Path(run_path)
    base = path.absolute().parent
    run, raw = load_run(path)
    now = _model_digest(base, run)
    journal_issue = None
    try:
        journal = _journal(base, run)
    except RunError as error:
        journal, journal_issue = [], str(error)
    reached = _recorded_path(base, run, journal=journal)
    recorded = reached[-1]
    if not journal_issue:
        try:
            _require_complete_decision(base, run, now)
            _check_history(run, journal, reached)
        except RunError as error:
            journal_issue = str(error)
    completed = _completed(run)
    reviewed = run["checkpoints"][-1]["documents_reviewed"] if run["checkpoints"] else 0
    since = completed[reviewed:]
    waiting = _waiting(run)
    remaining = [row["id"] for row in run["documents"] if row["id"] not in completed]
    report: dict[str, Any] = {
        "format": STATUS_FORMAT, "run_sha256": _sha(raw),
        "model": {"path": run["model"]["path"], "sha256": now, "recorded_sha256": recorded},
        "documents": [{"id": row["id"], "sha256": row["sha256"], "amends": row["amends"],
                       "completed": row["id"] in completed} for row in run["documents"]],
        "rounds": [{key: entry[key] for key in ("round", "document", "outcome", "model_sha256", "rerun_of",
                                                "specification_gap") if key in entry} for entry in run["rounds"]],
        "interval": run["interval"], "documents_completed": len(completed), "documents_reviewed": reviewed,
        "held_rounds": [entry["round"] for entry in waiting], "due": []}
    if journal_issue:
        report["journal_issue"] = journal_issue
    if now != recorded or journal_issue:
        report["next"] = "reconcile"
        return report
    model = load_model_file(_inside(base, run["model"]["path"]))
    signals = _signals(model, run, since)
    excess = signals["entity_types"] > signals["fact_types"]
    # A reviewed imbalance satisfies the signal only while it lasts: a round since the review that
    # left the counts level re-arms it.
    since_rounds = [entry for entry in run["rounds"] if entry["outcome"] == "applied"][reviewed:]
    excess_reviewed = (bool(run["checkpoints"]) and run["checkpoints"][-1]["excess_entities"]
                       and all(entry["excess_entities"] for entry in since_rounds))
    report["signals"] = {**signals, "excess_entities": excess}
    due = []
    if len(since) >= run["interval"]:
        due.append("interval")
    if since and signals["shared_role_players"]:
        due.append("shared-role-players")
    if since and excess and not excess_reviewed:
        due.append("excess-entities")
    pending = [row for row in remaining if not any(entry["document"] == row for entry in waiting)]
    if since and not pending and not waiting:
        due.append("end-of-documents")
    # An older run may have recorded a clear review before growth checked component coverage.
    try:
        check_rekeyed_samples(model, journal)
    except ValueError as error:
        due.append("incomplete-identifier")
        report["identifier_issue"] = str(error)
    report["due"] = due
    if len(since) > run["interval"]:
        report["next"] = "incomplete"
    elif due:
        report["next"] = "review"
    elif waiting:
        report["next"] = "held"
    elif not pending:
        report["next"] = "verify"
    else:
        report["next"] = "grow"
        report["next_document"] = pending[0]
    return report


def checkpoint(run_path: str | Path, *, resolutions: str | Path | None = None, population: str | Path | None = None,
               keeps: str | Path | None = None, nominations: str | Path | None = None,
               documents: list[str | Path] | tuple[str | Path, ...] = (),
               record_review: bool = False) -> tuple[dict[str, Any], bool, Any]:
    """The checkpoint packet of the run, whether the checkpoint is held, and the step that records the review.

    The caller publishes the packet first and then calls the step (None
    without RECORD_REVIEW), so a packet that could not be written leaves the
    review outstanding.

    The packet holds what is due and why, the finder's output over the whole
    composed vocabulary (with NOMINATIONS and their DOCUMENTS when given),
    the gap report, the rules that await a decision and an outcome for each
    family of overlapping fact types. The checkpoint is held while the gap
    report has an uncleared item, a family has no outcome or a re-keyed
    sample lacks a complete identifier. With
    RECORD_REVIEW a checkpoint that is not held is written to the record as
    reviewed.
    """
    from gnd import decisions, gapreport
    from gnd.datafile import load_model_file
    from gnd.evolve.candidates import discover_candidates
    from gnd.evolve.nominations import read_keeps, read_nomination_file

    path = Path(run_path)
    base = path.absolute().parent
    run, raw = load_run(path)
    state = status(path)
    if state["next"] == "reconcile":
        if "journal_issue" in state:
            raise RunError(state["journal_issue"])
        raise RunError("the model's digest is not the one the run recorded: reconcile before a checkpoint")
    root = _inside(base, run["model"]["path"])
    model = load_model_file(root)
    try:
        kept = read_keeps(keeps) if keeps is not None else None
    except ValueError as error:
        raise RunError(f"keeps file refused: {error}") from None
    options: dict[str, Any] = {}
    if documents and nominations is None:
        raise RunError("--document requires a nominations file")
    try:
        if nominations is not None:
            options["nominations"], options["missing_entities"] = read_nomination_file(nominations, state["model"]["sha256"])
            options["document_paths"] = tuple(documents)
        # A checkpoint reviews overlap wherever it is declared: a group whose members all moved to an include is still one.
        finder = discover_candidates(model, keeps=kept, owned_only=False, **options)
    except FileNotFoundError:
        raise
    except ValueError as error:
        raise RunError(f"nominations refused: {error}") from None
    report = gapreport.report(run, base, run_sha256=_sha(raw), read=_read, inside=lambda name: _inside(base, name),
                              resolutions=resolutions, population=population)
    # Only an unattended root proposes rules for a decision; a reviewed model has none pending.
    source = model.source if isinstance(model.source, dict) else {}
    try:
        pending = decisions.pending_rules(root) if source.get("mode") == "unattended" else []
    except decisions.DecisionsError as error:
        raise RunError(f"the rules awaiting a decision could not be read: {error}") from None
    accounted = [run["model"]["sha256_at_init"], *(entry["model_sha256"] for entry in run["rounds"])]
    journal = _journal(base, run, pin=record_review)
    reached = {digest for start in accounted for digest in _followed(base, run, start, journal=journal)}
    families = _families(model, finder, journal, reached)
    held = "identifier_issue" in state or report["uncleared"] > 0 or families["without_outcome"] > 0
    packet = {"format": PACKET_FORMAT, "run_sha256": _sha(raw), "model_sha256": state["model"]["sha256"],
              "due": {"next": state["next"], "reasons": state["due"], "held_rounds": state["held_rounds"]},
              "finder": finder, "gap_report": report, "pending_rules": pending, **families, "held": held}
    if "identifier_issue" in state:
        packet["due"]["identifier_issue"] = state["identifier_issue"]
    record = None
    if record_review:
        if held:
            raise RunError(state.get("identifier_issue", "a held checkpoint is not recorded as reviewed"))
        run["checkpoints"].append({"documents_reviewed": state["documents_completed"],
                                   "model_sha256": state["model"]["sha256"],
                                   "excess_entities": state["signals"]["excess_entities"]})
        reviewed = _bytes(parse_run(run))
        if len(reviewed) > MAX_BYTES:
            raise RunError(f"the record would exceed {MAX_BYTES} bytes; it is left as it was")

        def record() -> None:
            _write(path, reviewed, raw)
    return packet, held, record


def _kind_grades(paths: list[str | Path] | tuple[str | Path, ...]) -> list[dict[str, Any]]:
    """The entity types each given kind report grades, with the grade: a preview's ``kind_report`` or a bare report."""
    graded = []
    for given in paths:
        try:
            document = parse_data(_read(Path(given), 16 * MAX_BYTES), source=given, max_bytes=16 * MAX_BYTES)
        except DataFileError as error:
            raise RunError(f"{Path(given).name} does not read: {error}") from None
        held = document.get("kind_report", document) if isinstance(document, dict) else None
        entities = held.get("entities") if isinstance(held, dict) else None
        if not isinstance(entities, list):
            raise RunError(f"{Path(given).name} holds no kind report")
        for number, entity in enumerate(entities):
            row = _mapping(entity, f"{Path(given).name}.entities[{number}]", ("id", "evidence_grade"),
                           tuple(key for key in entity if key not in ("id", "evidence_grade")) if isinstance(entity, dict) else ())
            graded.append({"report": Path(given).name, "id": _text(row["id"], "id"),
                           "evidence_grade": _text(row["evidence_grade"], "evidence_grade")})
    return graded


def readiness(run_path: str | Path, *, resolutions: str | Path | None = None, population: str | Path | None = None,
              keeps: str | Path | None = None, nominations: str | Path | None = None,
              documents: list[str | Path] | tuple[str | Path, ...] = (),
              kind_reports: list[str | Path] | tuple[str | Path, ...] = (),
              scores: str | Path | None = None,
              ) -> tuple[dict[str, Any], bool]:
    """The readiness report of the run (``gnd-readiness-v1``), and whether the run is ready.

    The headline is what the questions need: the result of the round-trip
    check for each need, the gap report's uncleared count, the families
    without an outcome and whether the checkpoint is held. A run is ready
    when every need passes and the checkpoint is not held. How many documents
    cite a fact type and how a kind report grades an entity type say nothing
    about the questions; they are diagnostics.
    """
    from gnd import acceptance, score_policy, scoring
    from gnd import needs as needs_module
    from gnd.datafile import load_model_file
    from gnd.evolve.nominations import located_spans
    from gnd.model_index import ModelIndex

    path = Path(run_path)
    base = path.absolute().parent
    run, raw = load_run(path)
    root = _inside(base, run["model"]["path"])
    attached = None
    if scores is not None:
        try:
            count, digest = 0, None
            if run["needs"] is not None:
                need_path = _inside(base, run["needs"])
                data = _read(need_path, needs_module.MAX_BYTES)
                digest = _sha(data)
                declared = parse_data(data, source=need_path, max_bytes=needs_module.MAX_BYTES, explicit_strings=True)
                count = len(needs_module.parse_needs(declared)["needs"])
            attached = scoring.attachment(scores, _model_digest(base, run),
                                          scoring.context_digest(load_model_file(root)), digest, count)
        except ValueError:
            raise RunError("invalid or mismatched score attachment") from None
    packet, held, _ = checkpoint(path, resolutions=resolutions, population=population, keeps=keeps,
                                 nominations=nominations, documents=documents)
    results: list[dict[str, Any]] = []
    if run["needs"] is not None:
        try:
            checked, _code = needs_module.check(root, _inside(base, run["needs"]))
        except needs_module.NeedsError as error:
            raise RunError(f"needs file refused: {error}") from None
        results = [{"need": item["id"], "outcome": item["outcome"]} for item in checked["needs"]]
    passed = sum(1 for item in results if item["outcome"] == "pass")
    unchecked = sum(1 for item in results if item["outcome"] == "unchecked")
    try:
        ready = score_policy.readiness(results, held)
    except acceptance.Withheld:
        raise RunError("readiness policy unavailable") from None
    loaded = load_model_file(root)
    index = ModelIndex.for_model(loaded)
    declared = {row["sha256"] for row in run["documents"]}
    cited = []
    for fact_type in index.iter_fact_types_shared():
        spans, _ = located_spans(fact_type.get("provenance"))
        cited.append(len({span["document_sha256"] for span in spans} & declared))
    report = {
        "format": READINESS_FORMAT, "run_sha256": packet["run_sha256"], "model_sha256": packet["model_sha256"],
        "ready": ready,
        "headline": {"needs": {"status": "checked" if run["needs"] is not None else "no needs file",
                               "passed": passed, "failed": len(results) - passed, "total": len(results),
                               "unchecked": unchecked},
                     "uncleared": packet["gap_report"]["uncleared"],
                     "families_without_outcome": packet["without_outcome"], "checkpoint_held": held},
        "needs": results,
        "diagnostics": {
            "document_support": {"fact_types": len(cited), "cited_by_two_documents": sum(1 for count in cited if count >= 2),
                                 "cited_by_no_document": sum(1 for count in cited if count == 0)},
            "kind_grades": _kind_grades(kind_reports)}}
    if attached is not None:
        # The checkpoint and round-trip check each read their own inputs.
        # Recheck the run's named snapshots after both have completed.
        if (packet["run_sha256"] != _sha(raw) or _read(path) != raw
                or packet["model_sha256"] != attached["inputs"]["model"]
                or _model_digest(base, run) != packet["model_sha256"]
                or scoring.context_digest(loaded) != attached["inputs"]["context"]
                or (digest is not None and (len(results) != count or _sha(_read(need_path, needs_module.MAX_BYTES)) != digest))):
            raise RunError("run changed during score verification")
        report["scores"] = attached
    return report, ready


def run_command(action: str, **arguments: Any) -> tuple[int, dict[str, Any] | None, str]:
    """One ``gnd ontology run`` action for a command: (exit code, report or None, message)."""
    from pydantic import ValidationError
    from ruamel.yaml.error import YAMLError

    from gnd import gapreport
    from gnd.errors import ModelLoadError, ModelValidationError, ReferenceInputError
    from gnd.safefs import InstallError

    try:
        if action == "init":
            run = init(arguments.pop("run"), **arguments)
            return 0, {"format": STATUS_FORMAT, "documents": len(run["documents"]), "model": run["model"]}, ""
        if action == "round":
            return 0, add_round(arguments.pop("run"), **arguments), ""
        if action == "status":
            return 0, status(arguments["run"]), ""
        if action == "gap-report":
            record = Path(arguments.pop("run"))
            run, raw = load_run(record)
            folder = record.absolute().parent
            report = gapreport.report(run, folder, run_sha256=_sha(raw), read=_read,
                                      inside=lambda name: _inside(folder, name), **arguments)
            return (1 if report["uncleared"] else 0), report, ""
        if action == "checkpoint":
            out, record_path = Path(arguments.pop("out")), Path(arguments.pop("run"))
            _distinct_output(record_path, out, [arguments.get(key) for key in ("resolutions", "population", "keeps", "nominations")]
                             + list(arguments.get("documents") or ()))
            packet, held, record = checkpoint(record_path, **arguments)
            _write_output(out, _bytes(packet))
            if record is not None:
                record()
            summary = {"format": PACKET_FORMAT, "packet": str(out), "held": held, "due": packet["due"],
                       "uncleared": packet["gap_report"]["uncleared"],
                       "uncleared_items": gapreport.uncleared_items(packet["gap_report"]),
                       "pending_rules": len(packet["pending_rules"]), "finder_groups": len(packet["finder"]["groups"]),
                       "families": len(packet["families"]), "families_without_outcome": packet["without_outcome"]}
            return (1 if held else 0), summary, ""
        if action == "readiness":
            report, ready = readiness(arguments.pop("run"), **arguments)
            return (0 if ready else 1), report, ""
    except FileNotFoundError as error:
        return 66, None, f"run {action} refused: {error}"
    except ModelValidationError as error:
        rules = ", ".join(sorted({issue.rule_id for issue in error.issues}))
        return 3, None, f"run {action} refused: the model is not valid: {rules}"
    except (RunError, gapreport.GapReportError, DataFileError, ModelLoadError, ReferenceInputError, ValidationError,
            YAMLError, UnicodeDecodeError) as error:
        return 3, None, f"run {action} refused: {error}"
    except (OSError, InstallError) as error:
        return 74, None, f"run {action} could not read or write: {error}"
    raise ValueError(f"unsupported run action: {action}")


def _distinct_output(record_path: Path, out: Path, given: list[Any]) -> None:
    """Refuse an output path that names the run record, a file the record names, or an input of the command."""
    run, _ = load_run(record_path)
    base = record_path.absolute().parent
    named = [run["model"]["path"], *(row["path"] for row in run["documents"]),
             *([run["needs"]] if run["needs"] is not None else [])]
    inputs = [record_path, *(base.joinpath(*PurePosixPath(name).parts) for name in named),
              *(Path(path) for path in given if path is not None)]
    target = out.absolute()
    for source in inputs:
        if target == source.absolute() or (out.exists() and source.exists() and out.samefile(source)):
            raise RunError(f"--out names {source.name}, which the run reads")


def _write_output(path: Path, data: bytes) -> None:
    if path.is_symlink():
        raise PermissionError(f"refusing to write through symbolic link {path}")
    path.write_bytes(data)
