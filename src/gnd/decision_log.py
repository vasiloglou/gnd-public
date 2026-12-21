"""Read the decision log shared by confirmation, growth and run recovery."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from gnd import safefs
from gnd.artifacts import ArtifactError, ArtifactIdentityError
from gnd.datafile import DataFileError, parse_data

INCLUDE_ID: Final = "confirmed"
LOG_FORMAT: Final = "gnd-decision-log-v1"
MAX_BYTES: Final = 1024 * 1024
MAX_LOG_BYTES: Final = 8 * MAX_BYTES
_RESTORE: Final = ("restore the root, reviewed file and decision log from the same known checkpoint "
                   "and set aside the recovery file before retrying")
MAX_DECISIONS: Final = 1000
MAX_TEXT: Final = 2000
DECISIONS: Final = ("confirm", "keep", "reject")
MODALITIES: Final = ("alethic", "deontic")
_MODEL_SUFFIXES: Final = (".orm.yaml", ".orm.yml", ".orm.json", ".yaml", ".yml", ".json")
_HEX: Final = frozenset("0123456789abcdef")


class DecisionsError(ValueError):
    """A decisions file, a decision log or a root this tool refuses; ``path`` locates it."""

    def __init__(self, path: str, message: str) -> None:
        super().__init__(f"{path}: {message}")
        self.path = path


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


def reviewed_paths(root: str | Path) -> tuple[Path, Path]:
    """Where the reviewed model file and the decision log of ROOT live: beside it, named after it."""
    root = Path(root)
    name = root.name
    for suffix in _MODEL_SUFFIXES:
        if name.endswith(suffix) and len(name) > len(suffix):
            name = name[: -len(suffix)]
            break
    return root.with_name(f"{name}.confirmed.orm.json"), root.with_name(f"{name}.decisions.json")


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


def _parsed_log(data: bytes, path: Path) -> dict[str, Any]:
    try:
        return _parse_log(parse_data(data, source=path, max_bytes=MAX_LOG_BYTES))
    except DataFileError as error:
        raise DecisionsError("decision log", str(error)) from error


def recovery_path(root: Path) -> Path:
    """The temporary backup kept until all three checkpoint writes finish."""
    return root.with_name(f".{root.name}.decide")


def unfinished(checkpoint: dict[str, Any], digest: str) -> bool:
    """A keep-only checkpoint leaves the same bytes and is already complete."""
    return checkpoint["root_before"] == digest != checkpoint["root_after"]


def require_complete(root: Path, digest: str, *, candidate: str | None = None) -> None:
    """Refuse growth from or into a state indistinguishable from an unfinished decision."""
    backup = recovery_path(root)
    try:
        backup.lstat()
    except FileNotFoundError:
        pass
    else:
        raise DecisionsError(backup.name, "reconcile before growth: retry decide with the same decisions file")

    reviewed, path = reviewed_paths(root)
    try:
        data = _read_leaf(path, MAX_LOG_BYTES)
        if data is None:
            return
        log = _parsed_log(data, path)
    except DecisionsError:
        # An unreadable or foreign log cannot establish a decision for this run.
        return
    except safefs.InstallError as error:
        raise DecisionsError(path.name, "decision log changed during the read: reconcile before growth") from error
    if log["include"] != {"id": INCLUDE_ID, "path": reviewed.name}:
        return
    for checkpoint in reversed(log["checkpoints"]):
        if unfinished(checkpoint, digest):
            raise DecisionsError(path.name, f"reconcile before growth: checkpoint {checkpoint['checkpoint']} did not "
                                 "finish or the root was restored. Retry decide with the same decisions file "
                                 "or restore the root, reviewed file and decision log together")
    if candidate is not None:
        for checkpoint in reversed(log["checkpoints"]):
            if unfinished(checkpoint, candidate):
                raise DecisionsError(path.name, f"candidate would recreate the model before checkpoint "
                                     f"{checkpoint['checkpoint']} and look like a rollback. Revise the proposal")
