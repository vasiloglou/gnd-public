"""Ask GND before each tool call, and run the tool only on a clear yes.

``preview`` judges one proposed call. ``dispatch`` writes the call to a journal,
runs the tool once and records what happened. Every answer except ``allow``
means that the tool does not run.

The gate holds no policy logic. The checker of milestone 21 judges; it is
reached in one place, ``_Checker``. That checker is not part of this revision,
so ``Gate.open`` refuses every session and nothing can run.

The decision table is in section 2 of the runtime-monitor plan.
"""
from __future__ import annotations

import math
import os
import re
import stat
import threading
import time
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, field
from importlib.util import find_spec
from pathlib import Path
from typing import Any, Literal, NoReturn
from weakref import WeakKeyDictionary

from gnd import artifacts, input_policy

__all__ = ["CheckerUnavailable", "Decision", "Gate", "GateError", "GateSettings", "Outcome", "Permit", "ToolRefused"]


class GateError(Exception):
    """The host asked for something the gate refuses. ``cause`` is one word or a rule ID."""

    def __init__(self, cause: str, message: str) -> None:
        self.cause = cause
        super().__init__(f"{cause}: {message}")


class CheckerUnavailable(GateError):
    """This revision of GND has no evaluator for trace rules."""


class ToolRefused(Exception):
    """Raise this in a tool to say: nothing happened, and nothing will happen later."""


# --- the one connection to the checker ------------------------------------------ #


@dataclass(frozen=True, slots=True)
class _Rule:
    type: str | None
    modality: str | None


@dataclass(frozen=True, slots=True)
class _Operation:
    effects: bool
    preconditions: bool


class _Checker:
    """Everything the gate needs from milestone 21. Not available in this revision."""

    def __init__(self, policy: Any, population: Any) -> None:
        raise CheckerUnavailable("checker-unavailable", "this revision of GND cannot judge trace rules")

    def header(self) -> dict[str, str]:
        """The fixed fields of a call log: ``model`` and the four digests."""
        raise NotImplementedError

    def roster(self) -> tuple[dict[str, _Rule], dict[str, _Operation]]:
        """Every trace rule and every operation of the model, by ID."""
        raise NotImplementedError

    def fact_count(self) -> int:
        raise NotImplementedError

    def log_digest(self, events: list[dict[str, Any]]) -> str:
        raise NotImplementedError

    def judge(self, log: dict[str, Any], proposed: dict[str, Any] | None, max_work: int) -> dict[str, Any]:
        """Report 18 for this log and the proposed call."""
        raise NotImplementedError


# --- settings and answers --------------------------------------------------------- #


@dataclass(frozen=True)
class GateSettings:
    """What the host program states about its tools, and the limits of a check.

    ``read_only`` names tools that change nothing. ``audit_after`` maps a rule to
    the read-only tools that may run before that rule can be judged. The default
    limits are provisional until the real checker has been timed.
    """

    read_only: frozenset[str] = frozenset()
    audit_after: Mapping[str, frozenset[str]] = field(default_factory=dict)
    max_work: int = 1_000_000
    max_calls: int = 200
    max_facts: int = 5_000
    check_deadline: float = 5.0

    def __post_init__(self) -> None:
        def names(value: Any, what: str) -> frozenset[str]:
            if isinstance(value, (str, bytes, Mapping)):
                raise TypeError(f"{what} must be a collection of names")
            found = frozenset(value)
            if not all(type(name) is str and name for name in found):
                raise TypeError(f"{what} must hold non-empty names")
            return found

        if not isinstance(self.audit_after, Mapping):
            raise TypeError("audit_after must map a rule to tool names")
        names(self.audit_after.keys(), "audit_after")
        object.__setattr__(self, "read_only", names(self.read_only, "read_only"))
        object.__setattr__(self, "audit_after",
                           {rule: names(tools, "audit_after") for rule, tools in self.audit_after.items()})
        for name in ("max_work", "max_calls", "max_facts"):
            if type(getattr(self, name)) is not int or getattr(self, name) < 1:
                raise ValueError(f"{name} must be a positive whole number")
        if type(self.check_deadline) not in (int, float) or not (
                math.isfinite(self.check_deadline) and self.check_deadline > 0):
            raise ValueError("check_deadline must be a positive number of seconds")

    def _document(self) -> dict[str, Any]:
        return {"read_only": sorted(self.read_only),
                "audit_after": {rule: sorted(self.audit_after[rule]) for rule in sorted(self.audit_after)},
                "max_work": self.max_work, "max_calls": self.max_calls, "max_facts": self.max_facts,
                "check_deadline": float(self.check_deadline)}


class Permit:
    """Permission for one call, once. Only ``Gate.preview`` makes one that works.
    It carries nothing and cannot be saved, copied or sent."""

    __slots__ = ("__weakref__",)

    def __new__(cls) -> NoReturn:
        raise TypeError("a Permit comes from Gate.preview")

    def __reduce_ex__(self, protocol: Any) -> Any:
        raise TypeError("a Permit cannot be copied or saved")


class _NoTruthValue:
    def __bool__(self) -> bool:
        raise TypeError("compare .decision or .status; this object has no truth value")


@dataclass(frozen=True)
class Decision(_NoTruthValue):
    """The answer to one proposed call. It names rules, calls and fields, never values."""

    decision: Literal["allow", "block", "undecided"]
    reason: str
    rules: tuple[str, ...] = ()
    missing: tuple[Mapping[str, str], ...] = ()
    warnings: tuple[str, ...] = ()
    audit_after: tuple[str, ...] = ()
    cause: str | None = None
    detail: str | None = None
    revision: str | None = None
    permit: Permit | None = field(default=None, repr=False)


@dataclass(frozen=True)
class Outcome(_NoTruthValue):
    """What ``dispatch`` did. ``started`` says whether the tool ran.

    ``recorded`` is False when the outcome could not be written. The call then
    stays open until ``Gate.recover``.
    """

    started: bool
    reason: str | None = None
    status: Literal["succeeded", "failed", "unknown"] | None = None
    result: Any = field(default=None, repr=False)
    error: BaseException | None = None
    recorded: bool = False
    fails: tuple[str, ...] = ()


# --- the journal --------------------------------------------------------------- #

_ENTRY = re.compile(r"[0-9]{6}\.json")
_STAGED = re.compile(r"\.gnd-staging-[0-9]{6}\.json-[0-9a-f]{16}")
_LOCK, _ATTEMPTS = "lock", "attempts"
_OWNER_ONLY = 0o600
_MAX_ENTRY_BYTES = 16 * 1024 * 1024


class _Taken(Exception):
    """Another caller wrote this position first."""


class _Journal:
    """One folder, one file for each entry. An entry holds the digest of the entry
    before it. Creating the next file is what decides a race."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.entries: list[dict[str, Any]] = []
        self.head = "sha256:" + "0" * 64

    @staticmethod
    def supported() -> bool:
        return hasattr(os, "getuid") and find_spec("fcntl") is not None

    @staticmethod
    def name(position: int) -> str:
        return f"{position:06d}.json"

    def prepare(self) -> None:
        self.folder.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.folder.mkdir(mode=0o700)
        except FileExistsError:
            pass
        found = self.folder.lstat()
        if not stat.S_ISDIR(found.st_mode) or stat.S_IMODE(found.st_mode) & 0o077 or found.st_uid != os.getuid():
            raise GateError("journal-refused", "the session folder must be a folder that only its owner can open")

    def verify_names(self) -> None:
        """Refuse a gap and any file the gate did not write."""
        positions = []
        for entry in os.scandir(self.folder):
            regular = entry.is_file(follow_symlinks=False)
            if regular and _ENTRY.fullmatch(entry.name):
                positions.append(int(entry.name[:6]))
            elif regular and (entry.name == _LOCK or _STAGED.fullmatch(entry.name)):
                continue  # a staged file was left by a crash; nobody reads it
            elif not (entry.name == _ATTEMPTS and entry.is_dir(follow_symlinks=False)):
                raise GateError("journal-refused", "the session folder holds something the gate did not write")
        if sorted(positions) != list(range(len(positions))):
            raise GateError("journal-refused", "an entry is missing from the journal")

    def refresh(self) -> None:
        """Read entries that another gate object or process added."""
        while True:
            position = len(self.entries)
            try:
                handle = os.open(self.folder / self.name(position), os.O_RDONLY | os.O_NOFOLLOW)
            except FileNotFoundError:
                return
            with os.fdopen(handle, "rb") as stream:
                data = stream.read(_MAX_ENTRY_BYTES + 1)
            self._accept(self._parse(position, data), data)

    def _parse(self, position: int, data: bytes) -> dict[str, Any]:
        try:
            entry = _thaw(data) if len(data) <= _MAX_ENTRY_BYTES else None
            intact = (isinstance(entry, dict) and artifacts.canonical_json_bytes(entry) == data
                      and entry["position"] == position and entry["previous"] == self.head
                      and (entry["kind"] == "open") == (position == 0))
        except (ValueError, KeyError, RecursionError):
            intact = False
        if not intact:
            raise GateError("journal-refused", f"entry {position} was changed or does not belong here")
        return entry

    def _accept(self, entry: dict[str, Any], data: bytes) -> None:
        self.entries.append(entry)
        self.head = "sha256:" + artifacts.sha256_hex(data)

    def append(self, kind: str, **content: Any) -> None:
        position = len(self.entries)
        data = artifacts.canonical_json_bytes(
            {"position": position, "previous": self.head, "kind": kind, **content})
        if position > 999_999:
            raise OSError("the journal is full")
        entry = self._parse(position, data)  # before writing: an entry nobody can read would end the session
        try:
            artifacts.publish_leaf_atomic(self.folder, self.name(position), data, mode=_OWNER_ONLY)
        except artifacts.ArtifactError as error:
            if isinstance(error.__cause__, FileExistsError):
                raise _Taken from error
            raise OSError(str(error)) from error
        self._accept(entry, data)

    @contextmanager
    def exclusive(self) -> Iterator[bool]:
        """Hold the session's lock file. Yields False at once if someone else does.
        The system frees the lock when the process ends."""
        from fcntl import LOCK_EX, LOCK_NB, flock

        handle = os.open(self.folder / _LOCK, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, _OWNER_ONLY)
        try:
            try:
                flock(handle, LOCK_EX | LOCK_NB)
            except BlockingIOError:
                yield False
            else:
                yield True
        finally:
            os.close(handle)

    def note_attempt(self, answer: Decision, op: str | None) -> None:
        """Keep a blocked request, without its values. The decision stands if this fails."""
        document = {"revision": answer.revision, "op": op, "decision": answer.decision, "reason": answer.reason,
                    "rules": list(answer.rules), "cause": answer.cause}
        try:
            (self.folder / _ATTEMPTS).mkdir(mode=0o700, exist_ok=True)
            artifacts.publish_leaf_atomic(
                self.folder, f"{_ATTEMPTS}/{len(self.entries):06d}-{os.urandom(8).hex()}.json",
                artifacts.canonical_json_bytes(document), mode=_OWNER_ONLY)
        except (OSError, artifacts.ArtifactError):
            pass

    # what the entries say

    def events(self) -> list[dict[str, Any]]:
        return [entry["event"] for entry in self.entries if "event" in entry]

    def statuses(self) -> dict[str, str]:
        """``running``, ``succeeded``, ``failed`` or ``unknown`` for each call ID."""
        found: dict[str, str] = {}
        for event in self.events():
            if event["event"] == "call":
                found[event["call_id"]] = "running"
            elif event["event"] == "outcome":
                found[event["call_id"]] = event["status"]
        return found

    def operation_of(self, call_id: str) -> str:
        return next(e["op"] for e in self.events() if e["event"] == "call" and e["call_id"] == call_id)

    def end(self) -> dict[str, Any] | None:
        return next((entry for entry in self.entries if entry["kind"] == "end"), None)


# --- from a report to a decision ---------------------------------------------- #

_UNDECIDED_REASONS = frozenset({
    "trace:missing-result", "trace:unsettled-call", "trace:overlapping-calls", "trace:state-unknown",
    "trace:partial-history", "trace:work-limit"})
_STEP_KINDS = frozenset({
    "precondition", "create-freshness", "retract-target", "assert-redundant", "dynamic-rule",
    "compiled-subset", "frame-delta", "intermediate-unloadable"})
_WALK_REPORTS = frozenset({7, 8, 9, 11})
_VERDICTS = {"alethic": frozenset({"pass", "vacuous", "fail", "unchecked"}),
             "deontic": frozenset({"pass", "vacuous", "fail", "unchecked", "warning"})}


class _NotUnderstood(Exception):
    """The report is incomplete or says something the gate does not know."""


class _Refused(Exception):
    """The checker refused its input."""

    def __init__(self, issues: list[dict[str, Any]]) -> None:
        self.issues = issues
        self.cause, self.detail = str(issues[0]["rule_id"]), str(issues[0]["message"])
        super().__init__(self.cause)


@dataclass
class _Reading:
    """What one report says about one call, sorted by what it means for the decision."""

    earlier: list[str] = field(default_factory=list)
    fails: list[str] = field(default_factory=list)
    unchecked: list[str] = field(default_factory=list)
    waiting: list[str] = field(default_factory=list)
    audited: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    holds: list[str] = field(default_factory=list)
    missing: list[dict[str, str]] = field(default_factory=list)
    applied: bool = False
    limit: bool = False

    def take(self, name: str, modality: Any, verdict: Any) -> None:
        if verdict not in _VERDICTS.get(modality, ()):
            raise _NotUnderstood
        if modality == "deontic":
            if verdict not in ("pass", "vacuous"):
                self.warnings.append(name)
        elif verdict == "vacuous":
            return
        else:
            self.applied = True
            {"pass": self.holds, "fail": self.fails, "unchecked": self.unchecked}[verdict].append(name)


def _checked(report: Any, header: Mapping[str, str], digest: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """The trace half and the walk, if this is a complete report about this very log."""
    if report["schema_version"] != 18:
        raise _NotUnderstood
    if report["exit_code"] == 3 and report["issues"]:
        raise _Refused(report["issues"])
    trace, inner = report["trace"], report["report"]
    if inner["schema_version"] not in _WALK_REPORTS or trace["history"] != "complete" or trace["log_digest"] != digest:
        raise _NotUnderstood
    if any(trace[name] != header[name] for name in ("model_digest", "operations_digest", "trace_rules_digest")):
        raise _NotUnderstood
    return trace, inner["transition"]


def _broken(trace: Mapping[str, Any]) -> list[tuple[str, str]]:
    """Every (call, rule) where a mandatory trace rule fails."""
    found = []
    for row in trace["findings"]:
        if row["verdict"] not in _VERDICTS.get(row["modality"], ()):
            raise _NotUnderstood
        if row["modality"] == "alethic" and row["verdict"] == "fail":
            found.append((row["about"], row["rule"]))
    return found


def _read(trace: Mapping[str, Any], walk: Mapping[str, Any], call: Mapping[str, Any], operation: _Operation,
          rules: Mapping[str, _Rule], audit: Mapping[str, frozenset[str]]) -> _Reading:
    """Sort everything the report says about the proposed call.

    Raises ``_NotUnderstood`` or an ordinary lookup error when anything is
    missing; the caller treats both as a failed check.
    """
    reading, call_id = _Reading(), call["call_id"]
    reading.earlier = [rule for about, rule in _broken(trace) if about != call_id]

    # Trace rules: each one exactly once for this call.
    seen = [rule for row in trace["not_applicable"] if row["about"] == call_id for rule in row["rules"]]
    for row in trace["findings"]:
        if row["verdict"] == "unchecked":
            if row["reason_code"] not in _UNDECIDED_REASONS:
                raise _NotUnderstood
            reading.limit |= row["reason_code"] == "trace:work-limit"
        if row["about"] != call_id:
            continue
        rule = rules[row["rule"]]
        if row["modality"] != rule.modality and rule.modality is not None:
            raise _NotUnderstood
        reading.take(row["rule"], row["modality"], row["verdict"])
        if row["modality"] == "alethic" and row["verdict"] == "unchecked":
            reading.missing += [dict(item) for item in row["missing"]]
        seen.append(row["rule"])
    for row in trace["pending"]:
        if row["about"] != call_id:
            continue
        name, rule = row["rule"], rules[row["rule"]]
        seen.append(name)
        if rule.modality == "deontic":
            reading.warnings.append(name)
            continue
        reading.applied = True
        if call["op"] in audit.get(name, ()):
            reading.audited.append(name)
        elif rule.type != "requires-later" or rule.modality != "alethic":
            reading.waiting.append(name)
    if sorted(seen) != sorted(rules):
        raise _NotUnderstood

    # The state walk: everything it says about the step of this call.
    row, = (row for row in trace["calls"] if row["call_id"] == call_id)
    if row["status"] != "proposed" or row["operation"] != call["op"] or row["start_state"] not in ("known", "unknown"):
        raise _NotUnderstood
    steps, snapshot = walk["steps"], walk["pre_snapshot"]["verdicts"]
    reading.earlier += _failing_entries(walk["pre_snapshot_verdicts"])
    number = row["step"]
    earlier_steps = steps if number is None else steps[:number - 1]
    for step in earlier_steps:
        reading.earlier += _failing_entries(step["verdicts"])
        snapshot = step["intermediate"]["verdicts"]
    before = {rule["constraint_ref"]: rule for rule in snapshot}
    reading.earlier += [name for name, rule in before.items()
                        if rule["modality"] == "alethic" and rule["verdict"] == "fail"]
    if row["start_state"] == "unknown":
        if operation.effects or operation.preconditions:
            reading.unchecked.append("state")
        return reading
    step = steps[number - 1]
    if number < 1 or step["index"] != number or step["operation"] != call["op"]:
        raise _NotUnderstood
    reading.applied |= operation.preconditions
    for entry in step["verdicts"]:
        if entry["kind"] not in _STEP_KINDS:
            raise _NotUnderstood
        reading.take(_entry_name(entry), entry["modality"], entry["verdict"])
    if operation.effects:
        after = {rule["constraint_ref"]: rule for rule in step["intermediate"]["verdicts"]}
        unloaded = any(entry["kind"] == "intermediate-unloadable" for entry in step["verdicts"])
        if before.keys() - after.keys() and not unloaded:
            raise _NotUnderstood
        for name, rule in after.items():
            reading.take(name, rule["modality"], rule["verdict"])
    return reading


def _entry_name(entry: Mapping[str, Any]) -> str:
    return str(entry["obligation"] or entry["kind"])


def _failing_entries(entries: list[dict[str, Any]]) -> list[str]:
    return [_entry_name(entry) for entry in entries if entry["modality"] == "alethic" and entry["verdict"] == "fail"]


# --- the gate ------------------------------------------------------------------- #


@dataclass
class _Grant:
    call: bytes
    answer: Decision
    used: bool = False


def _thaw(data: bytes) -> Any:
    return input_policy.loads(data.decode("utf-8"))


def _freeze(call: Any) -> bytes | None:
    """The canonical bytes of a well-formed call, or None. Never raises for bad input."""
    try:
        if type(call) is not dict or call.keys() != {"call_id", "op", "bindings"}:
            return None
        call_id, op, bindings = call["call_id"], call["op"], call["bindings"]
        if type(call_id) is not str or not 0 < len(call_id) <= 200 or type(op) is not str or type(bindings) is not dict:
            return None
        bindings = dict(bindings)
        if not all(type(key) is str and type(value) in (str, int, float, bool) for key, value in bindings.items()):
            return None
        frozen = artifacts.canonical_json_bytes({"call_id": call_id, "op": op, "bindings": bindings})
        _thaw(frozen)
        return frozen
    except (ValueError, TypeError, KeyError, RuntimeError):
        return None


class Gate:
    """One session. Open it with ``Gate.open``; several objects and processes may share a folder."""

    def __init__(self, journal: _Journal, checker: _Checker, session: str, settings: GateSettings) -> None:
        self._journal, self._checker, self._session, self._settings = journal, checker, session, settings
        self._rules, self._operations = checker.roster()
        self._header = {"steps_schema": 2, **checker.header(), "session_id": session, "history": "complete"}
        self._mutex = threading.RLock()
        self._grants: WeakKeyDictionary[Permit, _Grant] = WeakKeyDictionary()

    @classmethod
    def open(cls, folder: str | os.PathLike[str], policy: Any, population: Any, *, session: str,
             settings: GateSettings | None = None) -> Gate:
        """Start a session, or continue one with the same model, facts and settings."""
        settings = GateSettings() if settings is None else settings
        if type(session) is not str or not 0 < len(session) <= 200:
            raise GateError("session", "a session needs a name of 1 to 200 characters")
        if not _Journal.supported():
            raise GateError("platform", "the gate needs file locks, which this system does not have")
        checker = _Checker(policy, population)
        gate = cls(_Journal(Path(folder).absolute()), checker, session, settings)
        gate._refuse_settings()
        if checker.fact_count() > settings.max_facts:
            raise GateError("max_facts", "the starting facts are more than the gate may check")
        try:
            _checked(gate._judge([], None)[0], gate._header, checker.log_digest([]))
        except _Refused as refusal:
            raise GateError(refusal.cause, refusal.detail) from None
        except Exception as error:
            raise GateError("check-failed", "the checker did not accept the empty session") from error
        journal, first = gate._journal, {"format": 1, "log": gate._header, "settings": settings._document()}
        try:
            journal.prepare()
            with journal.exclusive() as free:  # a running call elsewhere does not stop a second reader
                journal.verify_names()
                journal.refresh()
                if not journal.entries:
                    if not free:
                        raise GateError("busy", "another process is creating this session")
                    journal.append("open", **first)
        except _Taken:
            journal.refresh()
        except OSError as error:
            raise GateError("journal-refused", "the session folder cannot be used") from error
        if {key: journal.entries[0].get(key) for key in first} != first:
            raise GateError("journal-refused", "the session belongs to another session name, model, "
                                               "set of starting facts or settings")
        return gate

    def _refuse_settings(self) -> None:
        settings, operations = self._settings, self._operations
        for name in sorted(settings.read_only):
            if name not in operations:
                raise GateError("settings", f"read_only names '{name}', which is no operation of the model")
            if operations[name].effects:
                raise GateError("settings", f"read_only names '{name}', which declares effects")
        for rule, tools in settings.audit_after.items():
            if rule not in self._rules:
                raise GateError("settings", f"audit_after names '{rule}', which is no trace rule of the model")
            if not tools <= settings.read_only:
                raise GateError("settings", f"audit_after may name only read_only tools for '{rule}'")

    # judging

    def _writes(self, op: str) -> bool:
        return op not in self._settings.read_only

    def _judge(self, events: list[dict[str, Any]], proposed: dict[str, Any] | None) -> tuple[Any, bool]:
        """A report, and whether it came in time."""
        started = time.monotonic()
        report = self._checker.judge(deepcopy({**self._header, "events": events}), deepcopy(proposed),
                                     self._settings.max_work)
        return report, time.monotonic() - started <= self._settings.check_deadline

    def preview(self, call: Any) -> Decision:
        """Judge one call ``{call_id, op, bindings}``. Changes nothing in the history."""
        with self._mutex:
            frozen = _freeze(call)
            proposed = None if frozen is None else _thaw(frozen)
            answer = self._decide(proposed)
            if answer.decision == "allow":
                permit = object.__new__(Permit)
                self._grants[permit] = _Grant(frozen, answer)
                return Decision(**{**vars(answer), "permit": permit})
            known = proposed is not None and proposed["op"] in self._operations
            if answer.reason != "journal-refused":
                self._journal.note_attempt(answer, proposed["op"] if known else None)
            return answer

    def _decide(self, call: dict[str, Any] | None) -> Decision:
        """The decision table, first matching row first."""
        journal = self._journal

        def no(decision: str, reason: str, rules: list[str] | None = None, **more: Any) -> Decision:
            return Decision(decision, reason, tuple(dict.fromkeys(rules or ())), revision=journal.head, **more)

        try:
            journal.refresh()
        except (GateError, OSError):
            return no("block", "journal-refused")
        if journal.end() is not None:
            return no("block", "session-ended")
        statuses = journal.statuses()
        if "running" in statuses.values():
            return no("block", "call-open")
        if call is None or call["op"] not in self._operations or call["call_id"] in statuses:
            return no("block", "invalid-request")

        writes, reading, failure, detail = self._writes(call["op"]), None, None, None
        if len(statuses) >= self._settings.max_calls:
            failure = "max_calls"
        else:
            events = journal.events()
            try:
                report, in_time = self._judge(events, call)
                trace, walk = _checked(report, self._header, self._checker.log_digest(events))
                reading = _read(trace, walk, call, self._operations[call["op"]], self._rules,
                                self._settings.audit_after)
                failure = "work-limit" if reading.limit else None if in_time else "deadline"
            except _Refused as refusal:
                if all(str(issue["path"]).split(".")[:2] == ["$", "proposed"] for issue in refusal.issues) \
                        and refusal.cause != "trace:precondition-inputs-uncovered":
                    return no("block", "invalid-request", cause=refusal.cause, detail=refusal.detail)
                failure, detail = refusal.cause, refusal.detail
            except Exception as error:  # noqa: BLE001 - any failure of the check means: not judged
                failure = "not-understood" if isinstance(error, (_NotUnderstood, LookupError, TypeError, ValueError)) \
                    else "checker-error"
        if writes and any(status == "unknown" and self._writes(journal.operation_of(call_id))
                          for call_id, status in statuses.items()):
            return no("block", "unresolved-write")
        if writes and reading is not None and reading.earlier:
            return no("block", "earlier-violation", reading.earlier)
        if failure == "trace:precondition-inputs-uncovered":
            return no("undecided", "missing-evidence", cause=failure, detail=detail)
        if failure is not None or reading is None:
            return no("undecided", "check-failed", cause=failure, detail=detail)
        warnings = tuple(dict.fromkeys(reading.warnings))
        if reading.fails:
            return no("block", "rule-failed", reading.fails, warnings=warnings)
        if reading.unchecked:
            return no("undecided", "missing-evidence", reading.unchecked, missing=tuple(reading.missing), warnings=warnings)
        if reading.waiting:
            return no("undecided", "needs-result", reading.waiting, warnings=warnings)
        reason = "audit-after" if reading.audited else "rules-hold" if reading.applied else "no-rule-applies"
        return Decision("allow", reason, tuple(dict.fromkeys(reading.holds)), warnings=warnings,
                        audit_after=tuple(reading.audited), revision=journal.head)

    # running

    def dispatch(self, permit: Permit, call: Any, tool: Callable[[dict[str, Any]], Any]) -> Outcome:
        """Use the permit: write the call down, run ``tool(bindings)`` once, record the outcome."""
        journal = self._journal
        with self._mutex:
            grant = self._grants.get(permit) if type(permit) is Permit else None
            if grant is None:
                return Outcome(False, "foreign")
            if _freeze(call) != grant.call:
                return Outcome(False, "altered")
            if grant.used:
                return Outcome(False, "used")
            grant.used = True
        frozen = _thaw(grant.call)
        try:
            with journal.exclusive() as free:
                if not free:
                    return Outcome(False, "stale")
                with self._mutex:
                    journal.refresh()
                    if journal.head != grant.answer.revision:
                        return Outcome(False, "stale")
                    journal.append("call", event={"event": "call", **frozen}, reason=grant.answer.reason,
                                   holds=list(grant.answer.rules), warnings=list(grant.answer.warnings),
                                   audit_after=list(grant.answer.audit_after))
                return self._run(frozen, tool)
        except _Taken:
            return Outcome(False, "stale")
        except (GateError, OSError):
            return Outcome(False, "journal-refused")

    def _run(self, call: dict[str, Any], tool: Callable[[dict[str, Any]], Any]) -> Outcome:
        result, error, fatal = None, None, None
        try:
            result = tool(call["bindings"])
            status = "succeeded"
        except ToolRefused as refusal:
            status, error = "failed", refusal
        except Exception as problem:  # noqa: BLE001 - an unexpected error may hide an effect
            status, error = "unknown", problem
        except BaseException as problem:  # noqa: BLE001 - recorded, then raised again
            status, fatal = "unknown", problem
        event: dict[str, Any] = {"event": "outcome", "call_id": call["call_id"], "status": status}
        with self._mutex:
            fails: tuple[str, ...] = ()
            if status == "succeeded":
                event["result"] = {} if result is None else result
            try:
                fails = self._accepted(event, call["call_id"])
            except Exception as problem:  # noqa: BLE001 - what cannot be recorded as it is, is unknown
                if status == "succeeded":
                    status, error = "unknown", problem
                    event = {"event": "outcome", "call_id": call["call_id"], "status": status}
            recorded = True
            try:
                self._journal.append("outcome", event=event, source="tool", fails=list(fails))
            except (_Taken, GateError, OSError):
                recorded = False
        if fatal is not None:
            raise fatal
        return Outcome(True, None, status, result, error, recorded, fails)

    def _accepted(self, event: dict[str, Any], call_id: str) -> tuple[str, ...]:
        """Check that the log may take this event. Returns the rules that fail for the call."""
        data = artifacts.canonical_json_bytes(event)
        if len(data) > _MAX_ENTRY_BYTES // 2 or _thaw(data) != event:
            raise ValueError("the result is not plain JSON, or it is too large to keep")
        events = [*self._journal.events(), event]
        trace, _ = _checked(self._judge(events, None)[0], self._header, self._checker.log_digest(events))
        return tuple(dict.fromkeys(rule for about, rule in _broken(trace) if about == call_id))

    # host actions

    @contextmanager
    def _host_action(self) -> Iterator[None]:
        """Only while no call runs. Turns storage trouble into ``GateError``."""
        try:
            with self._mutex, self._journal.exclusive() as free:
                if not free:
                    raise GateError("busy", "a call is running, or another process is changing this session")
                self._journal.refresh()
                yield
        except _Taken as error:
            raise GateError("busy", "another process changed this session") from error
        except OSError as error:
            raise GateError("journal-refused", "the entry could not be written") from error

    def recover(self, call_id: str, *, source: str) -> None:
        """Record ``unknown`` for a call that a crash left open. This does not settle it."""
        with self._host_action():
            if self._journal.statuses().get(call_id) != "running":
                raise GateError("not-open", "this call is not open")
            self._journal.append("outcome", source=self._source(source),
                                 event={"event": "outcome", "call_id": call_id, "status": "unknown"})

    def reconcile(self, call_id: str, outcome: Literal["succeeded", "failed"], result: Mapping[str, Any] | None = None,
                  *, source: str) -> None:
        """Settle an unknown outcome, once. ``source`` says how the host knows."""
        if outcome not in ("succeeded", "failed") or (outcome == "failed" and result is not None):
            raise GateError("outcome", "an outcome is 'succeeded' with an optional result, or 'failed' without one")
        event: dict[str, Any] = {"event": "outcome", "call_id": call_id, "status": outcome}
        if outcome == "succeeded":
            event["result"] = {} if result is None else deepcopy(dict(result))
        with self._host_action():
            source = self._source(source)
            status = self._journal.statuses().get(call_id)
            if any(entry["kind"] == "settled" and artifacts.canonical_json_bytes(entry["event"])
                   == artifacts.canonical_json_bytes(event) for entry in self._journal.entries):
                return
            if status != "unknown":
                raise GateError("not-unknown", "only a call with an unknown outcome can be settled, and only once")
            try:
                self._accepted(event, call_id)
            except _Refused as refusal:
                raise GateError(refusal.cause, refusal.detail) from None
            except Exception as error:
                raise GateError("check-failed", "the outcome could not be checked") from error
            self._journal.append("settled", event=event, source=source)

    def finish(self, status: Literal["completed", "aborted", "budget-exhausted"]) -> dict[str, Any]:
        """End the session and report what was broken or left open."""
        if status not in ("completed", "aborted", "budget-exhausted"):
            raise GateError("status", "a session ends as completed, aborted or budget-exhausted")
        with self._host_action():
            journal, ended = self._journal, self._journal.end()
            if ended is not None:
                if ended["event"]["session"] != status:
                    raise GateError("session-ended", "the session already ended in another way")
                return deepcopy(ended["report"])
            statuses = journal.statuses()
            if "running" in statuses.values():
                raise GateError("call-open", "recover the open call first")
            unresolved = [call_id for call_id, found in statuses.items()
                          if found == "unknown" and self._writes(journal.operation_of(call_id))]
            if unresolved and status == "completed":
                raise GateError("unresolved-write", "settle every write before completing the session")
            event = {"event": "end", "session": status}
            report = {"session": status, "unresolved": unresolved, "judged": False, "fails": [], "unchecked": []}
            try:
                events = [*journal.events(), event]
                trace, _ = _checked(self._judge(events, None)[0], self._header, self._checker.log_digest(events))
                report["fails"] = [{"call_id": about, "rule": rule} for about, rule in _broken(trace)]
                report["unchecked"] = [{"call_id": row["about"], "rule": row["rule"]} for row in trace["findings"]
                                       if row["modality"] == "alethic" and row["verdict"] == "unchecked"]
                report["judged"] = True
            except Exception as error:
                if status == "completed":
                    raise GateError("check-failed", "the session could not be judged") from error
            journal.append("end", event=event, report=report)
            return deepcopy(report)

    @staticmethod
    def _source(source: Any) -> str:
        if type(source) is not str or not source.strip():
            raise GateError("source", "say who or what established this")
        return source

    def log(self) -> dict[str, Any]:
        """The history as a call log for ``gnd check``."""
        with self._mutex:
            self._journal.refresh()
            return deepcopy({**self._header, "events": self._journal.events()})
