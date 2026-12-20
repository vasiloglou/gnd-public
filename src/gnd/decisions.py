"""The confirmation gate: an owner's decisions on the rules an unattended root proposes.

``decide`` reads a ``gnd-decisions-v1`` file and applies it to an unattended
root. A confirmed rule moves, with the elements it needs, to a reviewed model
file that the root includes by pin; a kept rule stays proposed and its reason
is logged; a rejected rule is removed. Nothing is written unless the new root
and the new reviewed file compose and validate. The normative home is
``decisions-format.md`` in the gnd-orm-core references.

The decisions file and the decision log are untrusted input: each is read
under a byte cap by ``gnd.datafile`` and checked key by key.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Final

from gnd import model_queries, safefs
from gnd.artifacts import ArtifactError, ArtifactIdentityError
from gnd.artifacts import sha256_hex as _sha
from gnd.datafile import DataFileError, parse_data, plain, read_data_file
from gnd.model._parsing import MAX_MODEL_BYTES
from gnd.model_queries import named_elements

__all__ = [
    "DECISIONS_FORMAT",
    "INCLUDE_ID",
    "LOG_FORMAT",
    "MAX_BYTES",
    "MAX_DECISIONS",
    "REPORT_FORMAT",
    "DecisionsError",
    "decide",
    "load_decisions",
    "named_fact_types",
    "parse_decisions",
    "pending_rules",
    "proposal_ids",
    "reviewed_paths",
    "root_changes",
    "run",
]

DECISIONS_FORMAT: Final = "gnd-decisions-v1"
LOG_FORMAT: Final = "gnd-decision-log-v1"
REPORT_FORMAT: Final = "gnd-decide-report-v1"
INCLUDE_ID: Final = "confirmed"
MAX_BYTES: Final = 1024 * 1024
MAX_LOG_BYTES: Final = 8 * MAX_BYTES
_LIMITS: Final = (MAX_LOG_BYTES, MAX_MODEL_BYTES, MAX_MODEL_BYTES)
_HEADER: Final = 1024
_BACKUP_LIMIT: Final = sum(_LIMITS) + _HEADER
_RESTORE: Final = ("restore the root, reviewed file and decision log from the same known checkpoint "
                   "and set aside the recovery file before retrying")
MAX_DECISIONS: Final = 1000
MAX_TEXT: Final = 2000
DECISIONS: Final = ("confirm", "keep", "reject")
MODALITIES: Final = ("alethic", "deontic")

#: The fields of a rule that say who claims it and why, not what it claims.
_CLAIM_FIELDS: Final = frozenset({"source", "status", "modality", "rationale", "provenance"})
_MODEL_SUFFIXES: Final = (".orm.yaml", ".orm.yml", ".orm.json", ".yaml", ".yml", ".json")
_HEX: Final = frozenset("0123456789abcdef")
_FACT_TYPES: Final = "fact_types"
_OBJECT_TYPES: Final = "object_types"


class DecisionsError(ValueError):
    """A decisions file, a decision log or a root this tool refuses; ``path`` locates it."""

    def __init__(self, path: str, message: str) -> None:
        super().__init__(f"{path}: {message}")
        self.path = path


# --- the files -------------------------------------------------------------

def _mapping(value: Any, path: str, required: tuple[str, ...], optional: tuple[str, ...] = ()) -> dict[str, Any]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise DecisionsError(path, "not a mapping with string keys")
    missing = [key for key in required if key not in value]
    unknown = sorted(set(value) - set(required) - set(optional))
    if missing:
        raise DecisionsError(path, f"lacks {missing[0]}")
    if unknown:
        raise DecisionsError(path, f"has the unknown key {unknown[0]!r}"[:200])
    return value


def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_TEXT:
        raise DecisionsError(path, f"not a non-empty string of at most {MAX_TEXT} characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise DecisionsError(path, "not text that UTF-8 can carry") from error
    return value


def _digest(value: Any, path: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or not set(value) <= _HEX:
        raise DecisionsError(path, "not a SHA-256 in lowercase hexadecimal")
    return value


def _choice(value: Any, path: str, allowed: tuple[str, ...]) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise DecisionsError(path, "not one of " + ", ".join(allowed))
    return value


def parse_decisions(document: Any) -> dict[str, Any]:
    """The decisions in DOCUMENT, checked; raises DecisionsError."""
    document = _mapping(document, "$", ("format", "root_sha256", "decisions"))
    if document["format"] != DECISIONS_FORMAT:
        raise DecisionsError("$.format", f"not {DECISIONS_FORMAT}")
    entries = document["decisions"]
    if not isinstance(entries, list) or not entries or len(entries) > MAX_DECISIONS:
        raise DecisionsError("$.decisions", f"not a list of 1 to {MAX_DECISIONS} decisions")
    decisions = []
    for position, entry in enumerate(entries):
        path = f"$.decisions[{position}]"
        entry = _mapping(entry, path, ("decision",), ("proposal", "rule", "modality", "reason"))
        decision = _choice(entry["decision"], f"{path}.decision", DECISIONS)
        if ("proposal" in entry) == ("rule" in entry):
            raise DecisionsError(path, "names its rule by exactly one of proposal and rule")
        parsed: dict[str, Any] = {"decision": decision}
        if "proposal" in entry:
            parsed["proposal"] = _text(entry["proposal"], f"{path}.proposal")
        else:
            locator = entry["rule"]
            if not isinstance(locator, dict) or not locator or not all(isinstance(key, str) for key in locator):
                raise DecisionsError(f"{path}.rule", "not a non-empty mapping with string keys")
            if _CLAIM_FIELDS & set(locator):
                raise DecisionsError(f"{path}.rule", "names a rule by what it claims, not by its source or status")
            parsed["rule"] = locator
        if (decision == "confirm") != ("modality" in entry):
            raise DecisionsError(path, "a confirm decision, and no other, gives a modality")
        if decision == "confirm":
            parsed["modality"] = _choice(entry["modality"], f"{path}.modality", MODALITIES)
        if decision == "keep" and "reason" not in entry:
            raise DecisionsError(path, "a keep decision gives a reason")
        if "reason" in entry:
            if decision == "confirm":
                raise DecisionsError(path, "a confirm decision gives no reason")
            parsed["reason"] = _text(entry["reason"], f"{path}.reason")
        decisions.append(parsed)
    return {"root_sha256": _digest(document["root_sha256"], "$.root_sha256"), "decisions": decisions}


def load_decisions(path: str | Path) -> dict[str, Any]:
    """The decisions file at PATH, read under the size cap; raises DecisionsError."""
    try:
        return parse_decisions(read_data_file(path, max_bytes=MAX_BYTES))
    except DataFileError as error:
        raise DecisionsError("$", str(error)) from error


def _parse_log(document: Any) -> dict[str, Any]:
    document = _mapping(document, "$", ("format", "include", "checkpoints"))
    if document["format"] != LOG_FORMAT:
        raise DecisionsError("$.format", f"not {LOG_FORMAT}")
    include = _mapping(document["include"], "$.include", ("id", "path"))
    _text(include["id"], "$.include.id")
    _text(include["path"], "$.include.path")
    if not isinstance(document["checkpoints"], list) or len(document["checkpoints"]) > MAX_DECISIONS:
        raise DecisionsError("$.checkpoints", "not a list of checkpoints")
    for position, checkpoint in enumerate(document["checkpoints"]):
        path = f"$.checkpoints[{position}]"
        checkpoint = _mapping(checkpoint, path, ("checkpoint", "root_before", "root_after", "reviewed_sha256", "decisions"))
        if type(checkpoint["checkpoint"]) is not int or checkpoint["checkpoint"] != position + 1:
            raise DecisionsError(f"{path}.checkpoint", "not numbered from 1 in order")
        for key in ("root_before", "root_after", "reviewed_sha256"):
            _digest(checkpoint[key], f"{path}.{key}")
        if not isinstance(checkpoint["decisions"], list) or not 1 <= len(checkpoint["decisions"]) <= MAX_DECISIONS:
            raise DecisionsError(f"{path}.decisions", f"not a list of 1 to {MAX_DECISIONS} decisions")
        for index, entry in enumerate(checkpoint["decisions"]):
            where = f"{path}.decisions[{index}]"
            entry = _mapping(entry, where, ("proposal", "host", "decision", "rule"), ("modality", "reason"))
            _text(entry["proposal"], f"{where}.proposal")
            _text(entry["host"], f"{where}.host")
            decision = _choice(entry["decision"], f"{where}.decision", DECISIONS)
            if not isinstance(entry["rule"], dict) or not entry["rule"]:
                raise DecisionsError(f"{where}.rule", "not a non-empty mapping")
            if (decision == "confirm") != ("modality" in entry) or (decision == "keep") > ("reason" in entry):
                raise DecisionsError(where, "a confirm gives a modality and a keep a reason")
            if "modality" in entry:
                _choice(entry["modality"], f"{where}.modality", MODALITIES)
            if "reason" in entry:
                _text(entry["reason"], f"{where}.reason")
    return document


# --- the root's rules ------------------------------------------------------

@dataclass
class _Rule:
    """One rule the root owns: where it sits and what it claims."""

    host: str                 # "model" for a top-level rule, else the fact type it is on
    place: str                # "top", "inline" or "attached"
    holder: list[Any]         # the list of the root document that holds it
    rule: dict[str, Any]
    proposal: str = ""

    @property
    def identity(self) -> str:
        """What the rule claims and where, as one comparable text."""
        return _key({"host": self.host, "rule": _claim(self.rule)})


def _key(value: Any) -> str:
    """VALUE as canonical JSON text: equal texts are equal data, and a boolean is never a number."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def _section(document: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """The entries the authored root document itself holds under KEY: what the root owns, not what it includes."""
    held = document.get(key)
    return [item for item in held if isinstance(item, dict)] if isinstance(held, list) else []


def _claim(rule: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in rule.items() if key not in _CLAIM_FIELDS}


def _own_rules(document: dict[str, Any]) -> list[_Rule]:
    """Every rule the root document owns, in document order, each with its proposal id.

    Two rules that claim the same thing on one host are one proposal: a
    decision on it decides both.
    """
    found: list[_Rule] = []
    for holder in (*_section(document, _FACT_TYPES), *_section(document, "fact_type_constraints")):
        if "model" in (holder.get("id"), holder.get("fact_type")) and holder.get("constraints"):
            # `host: model` is how this format names the model's own rules, in the file and in the log.
            raise DecisionsError("$.fact_types", "a fact type named 'model' holds rules, and this format names the "
                                                 "model's own rules by that word; rename the fact type")
    for fact_type in _section(document, _FACT_TYPES):
        if isinstance(fact_type.get("constraints"), list):
            found += [_Rule(str(fact_type.get("id")), "inline", fact_type["constraints"], rule)
                      for rule in fact_type["constraints"] if isinstance(rule, dict)]
    if isinstance(document.get("constraints"), list):
        found += [_Rule("model", "top", document["constraints"], rule)
                  for rule in document["constraints"] if isinstance(rule, dict)]
    for attachment in _section(document, "fact_type_constraints"):
        if isinstance(attachment.get("constraints"), list):
            found += [_Rule(str(attachment.get("fact_type")), "attached", attachment["constraints"], rule)
                      for rule in attachment["constraints"] if isinstance(rule, dict)]
    for entry in found:
        if isinstance(entry.rule.get("id"), str) and entry.rule["id"]:
            entry.proposal = entry.rule["id"]
        else:
            entry.proposal = "rule-" + hashlib.sha256(entry.identity.encode("utf-8", "surrogatepass")).hexdigest()[:16]
    return found


def _proposed(document: dict[str, Any]) -> dict[str, list[_Rule]]:
    """The root's proposed rules by proposal id, in document order."""
    grouped: dict[str, list[_Rule]] = {}
    for entry in _own_rules(document):
        if entry.rule.get("status") == "proposed":
            grouped.setdefault(entry.proposal, []).append(entry)
    return grouped


def _standing_keeps(log: dict[str, Any] | None) -> dict[str, str]:
    """Proposal id to the identity of the claim that was kept, for each proposal whose latest logged decision is keep."""
    latest: dict[str, dict[str, Any]] = {}
    for checkpoint in (log or {}).get("checkpoints", []):
        for entry in checkpoint["decisions"]:
            latest[entry["proposal"]] = entry
    return {proposal: _key({"host": entry["host"], "rule": entry["rule"]})
            for proposal, entry in latest.items() if entry["decision"] == "keep"}


def _pending(grouped: dict[str, list[_Rule]], kept: dict[str, str]) -> list[_Rule]:
    """One rule per proposal that awaits a decision: a keep stands only for the claim it was given for."""
    return [entries[0] for proposal, entries in grouped.items() if kept.get(proposal) != entries[0].identity]


def _described(entry: _Rule) -> dict[str, Any]:
    return {"proposal": entry.proposal, "host": entry.host, "rule": _claim(entry.rule),
            "modality": entry.rule.get("modality"), "source": entry.rule.get("source")}


# --- reading the root ------------------------------------------------------

def reviewed_paths(root: str | Path) -> tuple[Path, Path]:
    """Where the reviewed model file and the decision log of ROOT live: beside it, named after it."""
    root = Path(root)
    name = root.name
    for suffix in _MODEL_SUFFIXES:
        if name.endswith(suffix) and len(name) > len(suffix):
            name = name[: -len(suffix)]
            break
    return root.with_name(f"{name}.confirmed.orm.json"), root.with_name(f"{name}.decisions.json")


@dataclass
class _State:
    """The root as read: its bytes, its authored document, the composed model and its log."""

    data: bytes
    document: dict[str, Any]
    model: Any
    log: dict[str, Any] | None      # without a last checkpoint that did not finish
    log_bytes: bytes | None
    unfinished: dict[str, Any] | None


def _read_leaf(path: Path, limit: int) -> bytes | None:
    """Read a bounded regular sibling without following a link, distinguishing absence."""
    try:
        path.lstat()
    except FileNotFoundError:
        return None
    if path.is_symlink():
        raise DecisionsError(path.name, f"is a symbolic link; {_RESTORE}")
    try:
        return safefs.artifact_read_regular_bounded(path.parent, path.name, max_bytes=limit)[0]
    except ArtifactIdentityError as error:
        raise safefs.InstallError(f"{path.name} changed during the read; {_RESTORE}") from error
    except ArtifactError as error:
        if isinstance(error.__cause__, OSError):
            raise OSError(f"cannot read {path.name}; {_RESTORE}") from error
        raise DecisionsError(path.name, f"expected a regular file of at most {limit} bytes; {_RESTORE}") from error


def _read_state(root: Path, *, prior: tuple[bytes | None, ...] | None = None) -> _State:
    from gnd.datafile import load_model_file
    from gnd.errors import ModelLoadError, ModelValidationError
    from gnd.model._parsing import parse_model_document

    reviewed_path, log_path = reviewed_paths(root)
    if prior is None:
        data = _read_leaf(root, MAX_MODEL_BYTES)
        if data is None:
            raise FileNotFoundError(root)
        if reviewed_path.is_symlink():
            raise DecisionsError(reviewed_path.name, f"is a symbolic link; {_RESTORE}")
        log_bytes = _read_leaf(log_path, MAX_LOG_BYTES)
    else:
        log_bytes, held, data = prior
        if data is None:
            raise DecisionsError("recovery", "missing original root")
    document = _authored(data, root, parse_model_document)
    source = document.get("source") if isinstance(document, dict) else None
    if not isinstance(source, dict) or source.get("mode") != "unattended":
        raise DecisionsError("$.source.mode", "the root is not an unattended model; only an unattended root's rules await confirmation")
    log, unfinished = None, None
    if log_bytes is not None:
        log = _parsed_log(log_bytes, log_path)
        if log["include"] != {"id": INCLUDE_ID, "path": reviewed_path.name}:
            raise DecisionsError("decision log", f"{log_path.name} is not the log of this root's reviewed file")
        last = log["checkpoints"][-1] if log["checkpoints"] else None
        if last is not None and last["root_before"] == _sha(data) != last["root_after"]:
            # The log is written first: a checkpoint whose root never arrived did not happen.
            unfinished, log = last, {**log, "checkpoints": log["checkpoints"][:-1]}
    if prior is not None:
        # Recompose the original with exactly the include its own pin names.
        declared = document.get("includes", [])
        if not isinstance(declared, list):
            raise DecisionsError("recovery", "invalid original includes")
        pin = _own_include(document, reviewed_path, log)
        if pin is not None and (held is None or pin["sha256"] != _sha(held)):
            raise DecisionsError("recovery", "original pin mismatch")
        model = _validate_staged(root, document, pin, held)
        return _State(data, document, model, log, log_bytes, unfinished)
    try:
        model = load_model_file(root)  # the root as it stands must compose and validate
    except (ModelLoadError, ModelValidationError) as error:
        if unfinished is None:
            raise
        raise DecisionsError("decision log", f"checkpoint {unfinished['checkpoint']} did not finish, or the root was put back "
                             f"to before it: put {reviewed_path.name} back to the bytes the root pins, then decide again or {_RESTORE}") from error
    return _State(data, document, model, log, log_bytes, unfinished)


def _authored(data: bytes, root: Path, parse: Any) -> Any:
    """The root document as written, as plain data; bytes the reader cannot parse raise ModelLoadError."""
    from gnd.datafile import parse_failures
    from gnd.errors import ModelLoadError

    try:
        return plain(copy.deepcopy(parse(data, source=root)))
    except parse_failures() as error:
        raise ModelLoadError("not a model file this reader accepts") from error


def _parsed_log(data: bytes, path: Path) -> dict[str, Any]:
    try:
        return _parse_log(parse_data(data, source=path, max_bytes=MAX_LOG_BYTES))
    except DataFileError as error:
        raise DecisionsError("decision log", str(error)) from error


def _own_include(document: dict[str, Any], reviewed: Path, log: dict[str, Any] | None) -> dict[str, Any] | None:
    """The root's include of the reviewed file, checked against the log; None when there is none yet."""
    declared = [entry for entry in document.get("includes") or [] if isinstance(entry, dict) and entry.get("id") == INCLUDE_ID]
    checkpoints = (log or {}).get("checkpoints", [])
    if len(declared) > 1:
        raise DecisionsError("$.includes", "duplicate reviewed include")
    if not declared:
        if checkpoints:
            raise DecisionsError("$.includes", f"the decision log records a reviewed file and the root includes none as {INCLUDE_ID!r}")
        return None
    (include,) = declared
    # Only the latest checkpoint's file is this tool's: an earlier one would lose what was confirmed since.
    if not checkpoints or include.get("path") != reviewed.name or include.get("sha256") != checkpoints[-1]["reviewed_sha256"]:
        raise DecisionsError("$.includes", f"the include {INCLUDE_ID!r} is not the reviewed file of the decision log's latest "
                             "checkpoint; it is not overwritten")
    return include


def proposal_ids(root: str | Path) -> list[dict[str, Any]]:
    """Every proposal the root at ROOT owns, standing keeps included."""
    return [_described(entries[0]) for entries in _proposed(_read_state(Path(root)).document).values()]


def root_changes(root: str | Path) -> list[tuple[str, str]]:
    """The root digests each finished checkpoint of ROOT's decision log led from and to, in order.

    The log is read as ``decide`` reads it: with the root and its reviewed
    file, so a log of another root or reviewed file is refused. A root with
    no log, or one that is not unattended, has had no decision.
    """
    root = Path(root)
    _reviewed, log_path = reviewed_paths(root)
    if log_path.is_symlink():
        raise DecisionsError(log_path.name, "is a symbolic link; the log is a plain file")
    if not log_path.exists():
        return []
    state = _read_state(root)
    log = state.log
    _own_include(state.document, _reviewed, log)
    return [(entry["root_before"], entry["root_after"]) for entry in (log or {}).get("checkpoints", [])]


def pending_rules(root: str | Path) -> list[dict[str, Any]]:
    """The proposals of the root at ROOT that await a decision: those without a standing keep."""
    state = _read_state(Path(root))
    return [_described(entry) for entry in _pending(_proposed(state.document), _standing_keeps(state.log))]


# --- what a confirmed rule takes with it -----------------------------------

# The walk that reads which elements a rule or a derivation names lives with the model's
# queries; the names below are the same objects.
_named = named_elements
named_fact_types = model_queries.named_fact_types


def _closure(model: Any, document: dict[str, Any], fact_types: set[str],
             object_types: set[str]) -> tuple[set[str], set[str]]:
    """The root's own elements that FACT_TYPES and OBJECT_TYPES need to stand alone.

    A fixed point over what an element reads, asked of the model's index: a
    fact type its role players, the type that objectifies it and the fact
    types its derivation reads or it depends on; an object type its reference
    value type and its supertypes. Elements the root document does not hold
    are left out: they are in an include already.
    """
    from gnd.model_index import ModelIndex

    index = ModelIndex.for_model(model)
    players = index.role_object_types()
    value_types = index.reference_value_types()
    own_facts = {str(item.get("id")) for item in _section(document, _FACT_TYPES)}
    own_objects = {str(item.get("id")) for item in _section(document, _OBJECT_TYPES)}
    facts, objects = fact_types & own_facts, object_types & own_objects
    pending_facts, pending_objects = sorted(facts), sorted(objects)
    while pending_facts or pending_objects:
        if pending_facts:
            name = pending_facts.pop()
            declared = {key: value for key, value in (index.fact_type(name) or {}).items() if key != "constraints"}
            needed_objects = set(players.get(name, {}).values()) | set(_named(declared, _OBJECT_TYPES))
            needed_facts = set(_named(declared, _FACT_TYPES))
        else:
            name = pending_objects.pop()
            needed_objects = set(index.supertype_closure(name)) - {name}
            if value_types.get(name):
                needed_objects.add(str(value_types[name]))
            needed_facts = set()
        for needed in sorted(needed_objects & own_objects - objects):
            objects.add(needed)
            pending_objects.append(needed)
        for needed in sorted(needed_facts & own_facts - facts):
            facts.add(needed)
            pending_facts.append(needed)
    return facts, objects


def _check_external_keys(model, document, moving, grouped, chosen, active):
    """An external entity needs its identifying rule in the same reviewed include."""
    from gnd.refscheme import anchors_on

    keys = {proposal: entries[0].rule["role_refs"] for proposal, entries in grouped.items()
            if entries[0].place == "top" and entries[0].rule.get("type") == "uniqueness"
            and entries[0].rule.get("scope") == "external"}
    if not keys:
        return
    for obj in _section(document, _OBJECT_TYPES):
        if (obj.get("reference") or {}).get("mode") != "external":
            continue
        oid = obj["id"]
        actions = {chosen.get(key, {}).get("decision") for key, refs in keys.items() if anchors_on(refs, oid, model)}
        if actions and (actions == {"reject"} or (oid in moving and "confirm" not in actions)):
            hint = (" To reverse a rekey, preview a rekey decision with undo_proposal_id before confirming."
                    if oid in active else "")
            raise DecisionsError("$.decisions", f"{oid} needs an external identifier. Confirm it with dependent "
                                 f"rules or defer those confirmations.{hint}")


def _confirmed(rule: dict[str, Any], modality: str, proposal: str, checkpoint: int) -> dict[str, Any]:
    provenance: dict[str, Any] = {"added_at_step": f"checkpoint-{checkpoint}", "proposal": proposal}
    spans = rule["provenance"].get("spans") if isinstance(rule.get("provenance"), dict) else None
    if spans:
        provenance["spans"] = spans
    return {**_claim(rule), "source": "user-supplied", "status": "confirmed", "modality": modality,
            **({"rationale": rule["rationale"]} if "rationale" in rule else {}), "provenance": provenance}


def _matching(locator: dict[str, Any], grouped: dict[str, list[_Rule]], path: str) -> str:
    wanted = {key: _key(value) for key, value in locator.items() if key != "host"}
    matches = [proposal for proposal, entries in grouped.items()
               if ("host" not in locator or locator["host"] == entries[0].host)
               and all(key in entries[0].rule and _key(entries[0].rule[key]) == value for key, value in wanted.items())]
    if len(matches) != 1:
        raise DecisionsError(path, f"matches {len(matches)} proposals of the root, not one")
    return matches[0]


def _bytes(document: dict[str, Any], what: str, *, readable: bool = False) -> bytes:
    """DOCUMENT as JSON bytes; a value JSON or UTF-8 cannot carry is refused before anything is written."""
    try:
        text = (json.dumps(document, ensure_ascii=False, indent=1, sort_keys=True, allow_nan=False) if readable else
                json.dumps(document, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
        return (text + "\n").encode("utf-8")
    except (TypeError, ValueError) as error:  # UnicodeEncodeError is a ValueError
        raise DecisionsError(what, "holds a value that JSON in UTF-8 cannot carry") from error


# --- decide ----------------------------------------------------------------

_Write = tuple[Path, bytes, bytes | None]


def _prepare(root: Path, parsed: dict[str, Any], state: _State, held: bytes | None) -> tuple[list[_Write], dict[str, Any]]:
    """Check a legacy unfinished tail before allowing a retry to replace it."""
    last = state.unfinished
    if last is not None:
        # A manually restored pin can make an older checkpoint loadable
        # again. Reproduce the exact tail, including the claim and its host,
        # before accepting another decision in its place.
        entries = [{key: value for key, value in row.items() if key not in ("host", "rule")}
                   for row in last["decisions"]]
        previous = parse_decisions({"format": DECISIONS_FORMAT, "root_sha256": last["root_before"], "decisions": entries})
        prior = replace(state, document=copy.deepcopy(state.document), unfinished=None)
        initial = not state.log["checkpoints"]
        expected, _ = _derive(root, previous, prior, None if initial else held)
        if state.log_bytes != expected[0][1] or (initial and held is not None and held != expected[1][1]):
            raise DecisionsError("decision log", f"unverified interrupted checkpoint; {_RESTORE}")
    return _derive(root, parsed, state, held)


def _derive(root: Path, parsed: dict[str, Any], state: _State, held: bytes | None) -> tuple[list[_Write], dict[str, Any]]:
    """Derive the exact three outputs from one validated snapshot, also on restart."""
    document, log = state.document, state.log
    if parsed["root_sha256"] != _sha(state.data):
        raise DecisionsError("$.root_sha256", "the decisions were taken on other bytes than the root now holds")
    reviewed_path, log_path = reviewed_paths(root)
    include = _own_include(document, reviewed_path, log)
    checkpoint = len((log or {}).get("checkpoints", [])) + 1

    grouped = _proposed(document)
    kept = _standing_keeps(log)
    pending_before = len(_pending(grouped, kept))
    chosen: dict[str, dict[str, Any]] = {}
    for position, decision in enumerate(parsed["decisions"]):
        path = f"$.decisions[{position}]"
        if "proposal" in decision:
            if decision["proposal"] not in grouped:
                raise DecisionsError(f"{path}.proposal", "names no proposed rule of the root")
            proposal = decision["proposal"]
        else:
            proposal = _matching(decision["rule"], grouped, f"{path}.rule")
        if proposal in chosen:
            raise DecisionsError(path, "decides a rule that an earlier decision of this file decides")
        chosen[proposal] = decision

    # The reviewed file as it stands, or a new one.
    if include is None:
        if held is not None and state.unfinished is None:
            raise DecisionsError(reviewed_path.name, "exists and this root's decision log does not record it; it is not overwritten")
        reviewed: dict[str, Any] = {"version": 4}
        if isinstance(document.get("model_id"), str):
            reviewed["model_id"] = f"{document['model_id']}:confirmed"
        reviewed.update({"source": {"kind": "prose", "mode": "confirmed-rules", "reviewer": "owner"},
                         _OBJECT_TYPES: [], _FACT_TYPES: []})
    else:
        if held is None or _sha(held) != include["sha256"]:
            raise DecisionsError("$.includes", "the reviewed file does not match the root's pin")
        reviewed = parse_data(held, source=reviewed_path, max_bytes=MAX_MODEL_BYTES)
        if not isinstance(reviewed, dict):
            raise DecisionsError("$.includes", "the reviewed file is not a model document")
    reviewed_facts = {str(item.get("id")): item for item in _section(reviewed, _FACT_TYPES)}

    move_facts: set[str] = set()
    move_objects: set[str] = set()
    confirmed: list[tuple[_Rule, dict[str, Any]]] = []
    logged = []
    for proposal, decision in chosen.items():
        entry = grouped[proposal][0]
        claim = _claim(entry.rule)
        record = {"proposal": proposal, "host": entry.host, "decision": decision["decision"], "rule": claim}
        if decision["decision"] == "confirm":
            record["modality"] = decision["modality"]
            if entry.place == "attached" and entry.host not in reviewed_facts:
                raise DecisionsError("$.decisions", f"the rule {proposal} is attached to a fact type of an include this tool does not write")
            if entry.place == "inline":
                move_facts.add(entry.host)
            move_facts |= set(_named(claim, _FACT_TYPES))
            move_objects |= set(_named(claim, _OBJECT_TYPES))
            confirmed.append((entry, _confirmed(entry.rule, decision["modality"], proposal, checkpoint)))
        elif "reason" in decision:
            record["reason"] = decision["reason"]
        logged.append(record)
    move_facts, move_objects = _closure(state.model, document, move_facts, move_objects)

    from gnd.evolve.consolidation import journal_entries
    from gnd.evolve.rekey import active_rekeys, check_rekeyed_samples

    try:
        journal = journal_entries(root)
    except (ValueError, ArtifactError) as error:
        raise DecisionsError("consolidation journal", "restore the journal and matching evolution records") from error
    _check_external_keys(state.model, document, move_objects, grouped, chosen, active_rekeys(journal))

    # Take the decided rules out of the root, then move the elements.
    for proposal, decision in chosen.items():
        if decision["decision"] in ("confirm", "reject"):
            for entry in grouped[proposal]:
                entry.holder[:] = [rule for rule in entry.holder if rule is not entry.rule]
    attachments = [item for item in _section(document, "fact_type_constraints") if item.get("constraints")]
    for key, moving in ((_FACT_TYPES, move_facts), (_OBJECT_TYPES, move_objects)):
        staying = []
        for item in _section(document, key):
            if str(item.get("id")) not in moving:
                staying.append(item)
                continue
            moved = dict(item)
            if key == _FACT_TYPES:
                left = moved.pop("constraints", None) or []
                if left:  # proposed rules nobody confirmed stay the root's own, attached to the moved fact type
                    attachments.append({"fact_type": moved["id"], "constraints": left})
                reviewed_facts[str(moved["id"])] = moved
            reviewed.setdefault(key, []).append(moved)
        document[key] = staying
    for entry, rule in confirmed:
        if entry.place == "top":
            reviewed.setdefault("constraints", []).append(rule)
        else:
            reviewed_facts[entry.host].setdefault("constraints", []).append(rule)
    for fact_type in _section(document, _FACT_TYPES):
        if fact_type.get("constraints") == []:
            del fact_type["constraints"]
    for key, value in (("constraints", document.get("constraints")), ("fact_type_constraints", attachments)):
        if value:
            document[key] = value
        else:
            document.pop(key, None)

    if not confirmed and include is None:
        raise DecisionsError("$.decisions", "no rule is confirmed and no reviewed file exists yet; a first checkpoint confirms at least one rule")
    # A keep or rejection changes no reviewed declaration. Preserve even a
    # noncanonical encoding so the existing pin stays exact.
    reviewed_bytes = held if not confirmed and held is not None else _bytes(reviewed, reviewed_path.name)
    pin = {"id": INCLUDE_ID, "path": reviewed_path.name, "sha256": _sha(reviewed_bytes)}
    document["includes"] = ([*(document.get("includes") or []), pin] if include is None else
                            [pin if entry is include else entry for entry in document["includes"]])
    if isinstance(document.get("version"), int) and document["version"] < 5:
        document["version"] = 5
    changed = any(decision["decision"] != "keep" for decision in chosen.values())
    new_root = _bytes(document, root.name) if changed else state.data  # a checkpoint of keeps alone leaves the root's bytes

    candidate = _validate_staged(root, document, pin, reviewed_bytes)
    try:
        check_rekeyed_samples(candidate, journal)
    except ValueError as error:
        raise DecisionsError("$.decisions", str(error)) from error

    now_kept = {**kept, **{proposal: grouped[proposal][0].identity for proposal, decision in chosen.items()
                           if decision["decision"] == "keep"}}
    new_log = {"format": LOG_FORMAT, "include": {"id": INCLUDE_ID, "path": reviewed_path.name},
               "checkpoints": [*(log or {}).get("checkpoints", []),
                               {"checkpoint": checkpoint, "root_before": _sha(state.data), "root_after": _sha(new_root),
                                "reviewed_sha256": pin["sha256"], "decisions": logged}]}
    log_bytes = _bytes(new_log, log_path.name, readable=True)
    if len(log_bytes) > MAX_LOG_BYTES:
        raise DecisionsError("decision log", f"would grow past {MAX_LOG_BYTES} bytes")
    _parsed_log(log_bytes, log_path)  # what is written is what the reader takes
    writes = [(log_path, log_bytes, state.log_bytes), (reviewed_path, reviewed_bytes, held), (root, new_root, state.data)]
    return writes, {
        "format": REPORT_FORMAT,
        "checkpoint": checkpoint,
        "pending_before": pending_before,
        "pending_after": len(_pending(_proposed(document), now_kept)),
        "decisions": [{key: value for key, value in record.items() if key != "rule"} for record in logged],
        "moved": {"fact_types": sorted(move_facts), "object_types": sorted(move_objects)},
        "reviewed": {"path": reviewed_path.name, "sha256": pin["sha256"],
                     "confirmed_rules": len(_reviewed_rules(reviewed))},
        "root": {"sha256_before": _sha(state.data), "sha256_after": _sha(new_root)},
        "log": log_path.name,
    }


def _reviewed_rules(reviewed: dict[str, Any]) -> list[dict[str, Any]]:
    rules = list(reviewed.get("constraints") or [])
    for fact_type in _section(reviewed, _FACT_TYPES):
        rules += fact_type.get("constraints") or []
    return [rule for rule in rules if isinstance(rule, dict) and rule.get("status") == "confirmed"]


def _validate_staged(root: Path, document: dict[str, Any], pin: dict[str, Any] | None, reviewed_bytes: bytes | None) -> Any:
    """Compose the new root with the new reviewed file under staging names beside the root; raise what the loader raises.

    Every other include and every reference file is read where it is, by the
    path the root gives it. The staged root differs from the one to be
    written in the staging name of its reviewed file and in nothing else.
    """
    import secrets

    from gnd.datafile import load_model_file

    prefix = f".decide-staging-{secrets.token_hex(8)}-"
    staged_root = root.with_name(prefix + "root.orm.json")
    files = []
    staged = document
    if pin is not None:
        staged_reviewed = root.with_name(prefix + "reviewed.orm.json")
        files.append((staged_reviewed, reviewed_bytes))
        staged = {**document, "includes": [{**entry, "path": staged_reviewed.name} if entry is pin else entry
                                           for entry in document["includes"]]}
    files.append((staged_root, _bytes(staged, root.name)))
    created: list[tuple[Path, bytes]] = []
    try:
        for path, data in files:
            # Publish only complete bytes at a fresh name. The publisher
            # owns cleanup of its private scratch file on a failed write.
            try:
                safefs.artifact_publish_leaf_atomic(path.parent, path.name, data)
            except ArtifactError as error:
                raise safefs.InstallError("cannot safely stage a decision") from error
            created.append((path, data))
        return load_model_file(staged_root)
    finally:
        for path, data in created:
            _remove(path, data)


def _backup(writes: list[_Write]) -> bytes:
    """One bounded sibling. Its header describes three raw preimages in publication order.

    Save the original bytes even for the root. They let a retry reproduce the
    report after the last replacement without deciding anything a second time.
    """
    header = {"sizes": [len(old) if old is not None else None for _, _, old in writes],
              "before": [_sha(old) if old is not None else None for _, _, old in writes],
              "after": [_sha(new) for _, new, _ in writes],
              "root": _sha(writes[-1][0].name.encode("utf-8"))}
    return _bytes(header, "recovery") + b"".join(old for _, _, old in writes if old is not None)


def _original(saved: bytes, digest: str) -> tuple[bytes | None, ...]:
    """Read only fixed slots. No name or replacement content comes from the backup."""
    stream = io.BytesIO(saved)
    header = _mapping(parse_data(stream.readline(_HEADER), source="header.json", max_bytes=_HEADER),
                      "recovery", ("sizes", "before", "after", "root"))
    sizes = header["sizes"]
    if not isinstance(sizes, list) or len(sizes) != len(_LIMITS):
        raise DecisionsError("recovery", "expected three files")
    prior = []
    for size, limit in zip(sizes, _LIMITS, strict=True):
        if size is not None and (type(size) is not int or not 0 < size <= limit):
            raise DecisionsError("recovery", "invalid size")
        prior.append(None if size is None else stream.read(size))
    if (stream.read(1) or prior[-1] is None or _sha(prior[-1]) != digest
            or header["before"] != [_sha(old) if old is not None else None for old in prior]):
        raise DecisionsError("recovery", "invalid preimage")
    return tuple(prior)


def _resume(root: Path, parsed: dict[str, Any], saved: bytes) -> tuple[list[_Write], dict[str, Any]]:
    """Accept only an exact prefix of the transition the caller authorized."""
    from gnd.errors import ModelLoadError, ModelValidationError, PopulationLoadError

    try:
        prior = _original(saved, parsed["root_sha256"])
        state = _read_state(root, prior=prior)
        writes, report = _prepare(root, parsed, state, prior[1])
        if saved != _backup(writes):
            raise DecisionsError("recovery", "checkpoint differs")
        pending = False
        remaining = []
        for (path, new, old), limit in zip(writes, _LIMITS, strict=True):
            actual = _read_leaf(path, limit)
            if actual != new or pending:
                if actual != old:
                    raise DecisionsError("recovery", "unknown bytes or order")
                pending = True
            remaining.append((path, new, actual))
        return remaining, report
    except (ValueError, ModelLoadError, ModelValidationError, PopulationLoadError) as error:
        raise DecisionsError("recovery", f"cannot verify interrupted decision; {_RESTORE}") from error


def decide(root: str | Path, decisions: str | Path) -> dict[str, Any]:
    """Apply a validated decision, or finish its interrupted publication with the same input."""
    root = Path(root)
    parsed = load_decisions(decisions)
    backup = root.with_name(f".{root.name}.decide")
    saved = _read_leaf(backup, _BACKUP_LIMIT)
    if saved is None:
        state = _read_state(root)
        held = _read_leaf(reviewed_paths(root)[0], MAX_MODEL_BYTES)
        writes, report = _prepare(root, parsed, state, held)
        record = _backup(writes)
    else:
        writes, report = _resume(root, parsed, saved)
        record = saved
    try:
        _publish([(backup, record, saved), *writes])
        _remove(backup, record)
    except (safefs.InstallError, OSError) as error:
        raise safefs.InstallError(f"checkpoint publication interrupted; retry the same decisions or {_RESTORE}") from error
    return report


def _remove(path: Path, data: bytes) -> None:
    """Withdraw only a still-identical regular file, including during rollback."""
    try:
        current, snapshot = safefs.artifact_read_regular_bounded(path.parent, path.name, max_bytes=len(data))
        if data != current:
            raise safefs.InstallError(f"{path.name} changed during publication; {_RESTORE}")
        safefs.artifact_remove_regular_if_unchanged(path.parent, path.name, expected=snapshot)
    except ArtifactError as error:
        raise safefs.InstallError(f"cannot safely remove {path.name}; {_RESTORE}") from error


def _check_current(current: dict[Path, bytes | None]) -> None:
    for path, data in current.items():
        try:
            if _read_leaf(path, len(data) if data is not None else 0) == data:
                continue
        except DecisionsError:
            pass
        raise safefs.InstallError(f"{path.name} changed during publication; {_RESTORE}")


def _publish(writes: list[_Write]) -> None:
    """Preflight the entire checkpoint and recheck it across each guarded write."""
    from gnd.safefs import LeafIdentity, atomic_write

    def identity(data: bytes | None) -> LeafIdentity:
        return LeafIdentity(kind="absent") if data is None else LeafIdentity(kind="file", sha256=_sha(data))

    current = {path: old for path, _, old in writes}
    done: list[_Write] = []
    try:
        for path, new, old in writes:
            if new != old:
                _check_current(current)
                atomic_write(path.parent, path.name, new, expected=identity(old))
                done.append((path, new, old))
                current[path] = new
        _check_current(current)
    except BaseException:
        for path, new, old in reversed(done):
            if old is not None:
                atomic_write(path.parent, path.name, old, expected=identity(new))
            else:
                _remove(path, new)
        raise


def run(root: str | Path, decisions: str | Path) -> tuple[int, dict[str, Any] | None, str | None]:
    """``decide`` for a command: the exit code, and the report or the reason there is none."""
    from ruamel.yaml.error import YAMLError

    from gnd.errors import (
        ModelLoadError,
        ModelValidationError,
        PopulationLoadError,
        ReferenceInputError,
    )
    from gnd.exits import EXIT_ILL_FORMED, EXIT_IO, EXIT_NO_INPUT
    from gnd.safefs import InstallError

    try:
        return 0, decide(root, decisions), None
    except FileNotFoundError as error:
        return EXIT_NO_INPUT, None, str(error)
    except DecisionsError as error:
        return EXIT_ILL_FORMED, None, f"decisions refused: {error}"
    except ModelValidationError as error:
        return EXIT_ILL_FORMED, None, ("the root, or the root these decisions would give, is not a valid model: "
                                       + ", ".join(sorted({issue.rule_id for issue in error.issues})))
    except (ModelLoadError, PopulationLoadError, ReferenceInputError, YAMLError, json.JSONDecodeError, UnicodeDecodeError):
        return EXIT_ILL_FORMED, None, "could not load the root, its includes or its references"
    except (OSError, InstallError) as error:  # a file that changed while deciding is refused by the writer
        return EXIT_IO, None, str(error)
