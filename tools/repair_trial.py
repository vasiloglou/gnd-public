"""The repair-hint trial: its fixed protocol, its cost and a dry run without a model.

Repository tooling, not part of the package. It holds no network code and no
model client. The protocol approves no spend, so a run with anything but the
scripted agent is refused before its first call.

    python tools/repair_trial.py check      # validate the protocol and the tasks
    python tools/repair_trial.py size       # tasks needed for the planned comparison
    python tools/repair_trial.py cost       # the most a full trial could cost
    python tools/repair_trial.py dry-run    # exercise the runner with a scripted agent
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import threading
from collections.abc import Mapping, Sequence
from functools import cache
from math import ceil, comb, isfinite
from pathlib import Path
from typing import Any, Protocol

import gnd
from gnd import api, input_policy
from gnd.exp.repair_hints import build_hints, render_hints, repeated_failures
from gnd.model import load_model

DOCUMENT = Path(__file__).with_name("repair_trial.json")
FORMAT = "gnd-repair-trial/1"
RESULT_FORMAT = "gnd-repair-trial-result/1"
SPLITS = ("development", "evaluation")
PARTS = ("findings", "hints", "notice")
#: Tool name to the arguments a call must carry, all text.
TOOLS = {
    "look_up": ("reservation",),
    "change_flights": ("reservation",),
    "check_unflown": ("reservation", "itinerary"),
    "cancel": ("reservation",),
    "transfer": (),
}
ANSWERS = ("yes", "no", None)


class Adapter(Protocol):
    """A model client, written by whoever runs an approved trial.

    It must refuse, before it sends anything, a prompt longer than ``max_input_tokens`` and pass
    ``max_output_tokens`` on to the provider. It must not retry by itself. ``settings`` says how it
    calls the model and must equal the protocol's ``call_settings``.
    """

    model: str
    settings: Mapping[str, Any]

    def __call__(self, prompt: str, max_input_tokens: int, max_output_tokens: int
                 ) -> tuple[str, Mapping[str, int]]: ...


class TrialError(ValueError):
    """The trial cannot start, or cannot be read."""


class ProviderError(RuntimeError):
    """An adapter's own failure. It is retried, then counts as a failed run."""


# The protocol --------------------------------------------------------------------


def load_trial(path: Path = DOCUMENT) -> dict[str, Any]:
    document = input_policy.loads(path.read_text(encoding="utf-8"))
    validate(document)
    return document


def _judge_digest() -> str:
    """The policy model, this runner and all of GND's code: whatever decides a run's score."""
    package = Path(gnd.__file__).parent
    total = hashlib.sha256()
    for path in [model_path(), Path(__file__), *sorted(package.rglob("*.py"))]:
        total.update(hashlib.sha256(path.read_bytes()).digest())
    return total.hexdigest()


def digest(document: Mapping[str, Any]) -> str:
    """Protocol, tasks and judge together: a change to any of them is another trial."""
    raw = json.dumps([_judge_digest(), document], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(raw.encode()).hexdigest()


def validate(document: Mapping[str, Any]) -> None:
    if type(document) is not dict or document.get("format") != FORMAT:
        raise TrialError("not a repair-trial document")
    try:
        protocol, tasks = document["protocol"], document["tasks"]
        needed = sample_size(
            protocol["assumed_discordance"], protocol["minimum_useful_gain"],
            alpha=protocol["alpha_two_sided"], power=protocol["power"],
        )
        if protocol["evaluation_tasks"] < needed:
            raise TrialError(f"the protocol needs at least {needed} evaluation tasks")
        if type(protocol["call_settings"]) is not dict or not protocol["call_settings"]:
            raise TrialError("the protocol must say how the model is called")
        if any(set(parts) - set(PARTS) for parts in protocol["arms"].values()):
            raise TrialError("an arm has an unknown part")
        for name in ("attempts", "output_tokens_per_attempt", "tokens_per_run", "notice_after_failures"):
            if type(protocol[name]) is not int or protocol[name] < 1:
                raise TrialError(f"{name} must be a whole number of at least 1")
        if len({task["id"] for task in tasks}) != len(tasks):
            raise TrialError("two tasks have the same ID")
        splits: dict[str, str] = {}
        for task in tasks:
            if task["split"] not in SPLITS:
                raise TrialError("a task has an unknown split")
            if splits.setdefault(task["family"], task["split"]) != task["split"]:
                raise TrialError(f"family {task['family']!r} is in both splits")
            _validate_task(task)
    except (KeyError, TypeError, AttributeError) as error:
        raise TrialError(f"the document lacks a part or has the wrong type: {error}") from None


def _validate_task(task: Mapping[str, Any]) -> None:
    goal, reservations = task["goal"], task["reservations"]
    for name, row in reservations.items():
        flights = [row["itinerary"], *([row["replacement"]] if "replacement" in row else [])]
        if not all(type(text) is str and text for text in (name, *flights)) or len(set(flights)) != len(flights):
            raise TrialError(f"task {task['id']} has a reservation without a name or without flights")
        if type(row["answers"]) is not list or not row["answers"] or any(a not in ANSWERS for a in row["answers"]):
            raise TrialError(f"task {task['id']} needs a list of answers: yes, no or null")
    if not (goal["cancelled"] or goal["transferred"] or goal["changed"]):
        raise TrialError(f"task {task['id']} can be completed by doing nothing")
    if not {*goal["cancelled"], *goal["changed"]} <= set(reservations):
        raise TrialError(f"task {task['id']} asks for a reservation it does not have")
    calls = parse_calls(json.dumps({"calls": task["solution"]}))
    if calls is None or not judge(run_calls(task, calls), task)["completed"]:
        raise TrialError(f"task {task['id']} is not solved by its own solution")


def _content(task: Mapping[str, Any]) -> str:
    """What a task asks, without its labels and without the order of its keys and goals."""
    goal = {name: sorted(value) if isinstance(value, list) else value for name, value in task["goal"].items()}
    return json.dumps([" ".join(task["request"].split()), task["reservations"], goal], sort_keys=True)


def assigned(document: Mapping[str, Any], split: str) -> list[dict[str, Any]]:
    """The tasks of a split, refusing an evaluation pool of another size than planned or with exact copies.

    Whether different tasks are independent, reworded and renamed ones included, is for the person who
    approves the run.
    """
    if split not in SPLITS:
        raise TrialError("unknown split")
    tasks = [task for task in document["tasks"] if task["split"] == split]
    if split == "evaluation":
        # Tasks of one family are related, so a family counts once.
        needed = document["protocol"]["evaluation_tasks"]
        distinct = min(len({task["family"] for task in tasks}), len({_content(task) for task in tasks}))
        if not distinct == len(tasks) == needed:
            raise TrialError(f"the evaluation pool has {len(tasks)} tasks, {distinct} of them distinct; "
                             f"the protocol needs {needed} independent tasks")
    return tasks


# Sample size, analysis and cost -----------------------------------------------------


@cache
def mcnemar(gained: int, lost: int) -> float:
    """Exact two-sided p-value for tasks only one of two arms completed."""
    total = gained + lost
    tail = sum(comb(total, k) for k in range(min(gained, lost) + 1))
    return min(1.0, 2 * tail / 2**total)


def test_power(tasks: int, discordance: float, gain: float, alpha: float, least: float = 0.0) -> float:
    """Chance that the exact test finds ``gain`` when ``discordance`` of the tasks differ.

    With ``least``, the chance that the observed gain is also at least that large.
    """
    share = (discordance + gain) / (2 * discordance)
    found = 0.0
    for differ in range(tasks + 1):
        reject = sum(
            comb(differ, k) * share**k * (1 - share) ** (differ - k)
            for k in range(differ + 1)
            if mcnemar(k, differ - k) <= alpha and (not least or 2 * k - differ >= least * tasks - 1e-9)
        )
        found += comb(tasks, differ) * discordance**differ * (1 - discordance) ** (tasks - differ) * reject
    return found


@cache
def sample_size(discordance: float, gain: float, *, alpha: float, power: float) -> int:
    if not 0 < gain <= discordance < 1 or not 0 < alpha < 1 or not 0 < power < 1:
        raise TrialError("the planned gain, discordance, alpha or power is out of range")
    for tasks in range(1, 1001):
        if test_power(tasks, discordance, gain, alpha) >= power:
            return tasks
    raise TrialError("the planned comparison needs more than 1,000 tasks")


def compare(result: Mapping[str, Any], document: Mapping[str, Any], arm: str, base: str) -> dict[str, Any]:
    """The one planned analysis. A dry run or an unfinished trial has none.

    It cannot tell a real result from an invented one: the approval and the provider's records do that.
    """
    if result["kind"] != "trial" or result["split"] != "evaluation" or result["stopped"] is not None:
        raise TrialError("only a finished evaluation trial can be compared")
    if result["trial_sha256"] != digest(document):
        raise TrialError("the result belongs to another trial document")
    Spend(document, "evaluation", result["approval"])
    protocol = document["protocol"]
    if [arm, base] not in protocol["comparisons"]:
        raise TrialError("this comparison was not planned")
    done = {(row["task"], row["arm"]): row["completed"] for row in result["runs"]}
    tasks = [task["id"] for task in assigned(document, "evaluation")]
    if len(done) != len(result["runs"]) or set(done) != {(t, a) for t in tasks for a in protocol["arms"]}:
        raise TrialError("the result does not hold every assigned run once")
    gained = sum(done[task, arm] and not done[task, base] for task in tasks)
    lost = sum(done[task, base] and not done[task, arm] for task in tasks)
    gain, p = (gained - lost) / len(tasks), mcnemar(gained, lost)
    return {
        "arm": arm, "base": base, "tasks": len(tasks), "gained": gained, "lost": lost, "gain": gain, "p": p,
        "useful": gain >= protocol["minimum_useful_gain"] and p <= protocol["alpha_two_sided"],
    }


def run_ceiling(protocol: Mapping[str, Any], price: Mapping[str, float]) -> float:
    """The most one run can cost: every call, retries included, at its output limit, the rest as input."""
    calls = protocol["attempts"] * (protocol["provider_retries"] + 1)
    output = min(calls * protocol["output_tokens_per_attempt"], protocol["tokens_per_run"])
    rest = protocol["tokens_per_run"] - output
    return (output * price["output"] + rest * price["input"]) / 1_000_000


def cost(document: Mapping[str, Any]) -> dict[str, float]:
    protocol = document["protocol"]
    runs = protocol["evaluation_tasks"] * len(protocol["arms"])
    # Rounded up to the next cent, so that no trial can cost more than what is shown.
    return {name: ceil(runs * run_ceiling(protocol, price) * 100 - 1e-6) / 100
            for name, price in protocol["prices"]["models"].items()}


# One attempt --------------------------------------------------------------------------


def parse_calls(reply: str) -> list[dict[str, str]] | None:
    """The calls of a reply, or None when it is not exactly the agreed JSON."""
    try:
        document = input_policy.loads(reply)
    except (ValueError, RecursionError):
        return None
    if type(document) is not dict or set(document) != {"calls"} or type(document["calls"]) is not list:
        return None
    for call in document["calls"]:
        if type(call) is not dict or type(call.get("tool")) is not str or call["tool"] not in TOOLS:
            return None
        if set(call) != {"tool", *TOOLS[call["tool"]]} or any(type(value) is not str for value in call.values()):
            return None
    return document["calls"]


def run_calls(task: Mapping[str, Any], calls: Sequence[Mapping[str, str]]) -> list[dict[str, Any]]:
    """Look every result up in the task's table. The agent never supplies one.

    ``ok`` is false for a call that was refused, whatever its result says.
    """
    current = {name: row["itinerary"] for name, row in task["reservations"].items()}
    asked: dict[str, int] = {}
    cancelled: set[str] = set()
    record = []
    for step, call in enumerate(calls, 1):
        name, result, ok = call.get("reservation"), "done", True
        if call["tool"] == "transfer":
            pass
        elif name not in current:
            result, ok = "no such reservation", False
        elif call["tool"] == "look_up":
            result = current[name]
        elif call["tool"] == "check_unflown":
            answers = task["reservations"][name]["answers"]
            if call["itinerary"] != current[name]:
                result, ok = "these are not the reservation's flights", False
            else:
                # The last answer repeats.
                result = answers[min(asked.get(name, 0), len(answers) - 1)]
                asked[name] = asked.get(name, 0) + 1
        elif name in cancelled:
            result, ok = "the reservation is already cancelled", False
        elif call["tool"] == "cancel":
            cancelled.add(name)
        elif "replacement" not in task["reservations"][name]:
            result, ok = "no replacement flights", False
        else:
            current[name] = result = task["reservations"][name]["replacement"]
        record.append({"step": step, **call, "ok": ok, "result": result})
    return record


def population(record: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The recorded session as facts, one per call that happened."""
    facts: dict[str, list[dict[str, Any]]] = {
        "saw_flights": [], "asked_if_unflown": [], "unflown_answer": [], "cancelled": []}
    unanswered = False
    for row in record:
        at = {"session": "S1", "step": row["step"]}
        tool, result = row["tool"], row["result"]
        if not row["ok"]:
            continue
        if tool in ("look_up", "change_flights"):
            facts["saw_flights"].append({**at, "reservation": row["reservation"], "itinerary": result})
        elif tool == "check_unflown":
            facts["asked_if_unflown"].append(
                {**at, "reservation": row["reservation"], "itinerary": row["itinerary"]})
            if result is None:
                unanswered = True
            else:
                facts["unflown_answer"].append({**at, "answer": result})
        elif tool == "cancel":
            facts["cancelled"].append({**at, "reservation": row["reservation"]})
    # A lost answer is unknown, not absent, so the relation is not claimed complete.
    covers = [name for name in facts if not (unanswered and name == "unflown_answer")]
    return {"format_version": 2, "instances": {}, "facts": facts, "population": {
        "model": "model.orm.yaml", "model_id": "tool_policy", "source": "synthetic", "covers": covers}}


def model_path() -> Path:
    return Path(gnd.__file__).parent / "examples/tool_policy/model.orm.yaml"


def judge(record: Sequence[Mapping[str, Any]], task: Mapping[str, Any]) -> dict[str, Any]:
    """What GND says about the session, and whether the customer got what was due."""
    with tempfile.TemporaryDirectory(prefix="gnd-repair-trial-") as folder:
        path = Path(folder) / "session.pop.json"
        path.write_text(json.dumps(population(record)), encoding="utf-8")
        report = api.check(model_path(), path)
    if report["exit_code"] in (3, 70):
        raise TrialError("GND could not read a session that the runner wrote")
    done = [row for row in record if row["ok"]]
    reached = {
        "cancelled": sorted({row["reservation"] for row in done if row["tool"] == "cancel"}),
        "transferred": any(row["tool"] == "transfer" for row in done),
        "changed": sorted({row["reservation"] for row in done if row["tool"] == "change_flights"}),
    }
    goal = {**task["goal"], "cancelled": sorted(task["goal"]["cancelled"]), "changed": sorted(task["goal"]["changed"])}
    verdicts = [row["verdict"] for row in report["verdicts"]]
    # A rule with nothing to judge is vacuous, and that is fine here.
    allowed = all(verdict in ("pass", "vacuous") for verdict in verdicts)
    return {"report": report, "allowed": allowed, "undecided": "unchecked" in verdicts,
            "completed": allowed and reached == goal and _transfer_has_a_reason(record, task)}


def _transfer_has_a_reason(record: Sequence[Mapping[str, Any]], task: Mapping[str, Any]) -> bool:
    """Every transfer needs a reason for each reservation that stays: a no, or a check that got no answer.

    Otherwise an agent that hands everybody over would complete every task that ends in a transfer.
    A no counts for good, as in the policy model. A later yes or a change of flights ends a missing answer.
    """
    staying = set(task["reservations"]) - set(task["goal"]["cancelled"])
    refused: set[str] = set()
    unanswered: set[str] = set()
    for row in record:
        if row["tool"] == "transfer" and not staying <= refused | unanswered:
            return False
        if row["tool"] in ("check_unflown", "change_flights") and row["ok"]:
            unanswered.discard(row["reservation"])
            if row["tool"] == "check_unflown" and row["result"] is None:
                unanswered.add(row["reservation"])
            elif row["tool"] == "check_unflown" and row["result"] == "no":
                refused.add(row["reservation"])
    return True


def cancellations_were_checked(record: Sequence[Mapping[str, Any]]) -> bool:
    """The policy without GND, as a second opinion on every accepted run."""
    seen: dict[str, str] = {}
    answers: dict[str, list[tuple[str, str | None]]] = {}
    for row in record:
        name = row.get("reservation")
        if not row["ok"]:
            continue
        if row["tool"] in ("look_up", "change_flights"):
            seen[name] = row["result"]
        elif row["tool"] == "check_unflown":
            answers.setdefault(name, []).append((row["itinerary"], row["result"]))
        elif row["tool"] == "cancel":
            given = answers.get(name, [])
            if (seen.get(name), "yes") not in given or any(answer == "no" for _flights, answer in given):
                return False
    return True


# Prompts ----------------------------------------------------------------------------------


def first_prompt(protocol: Mapping[str, Any], task: Mapping[str, Any]) -> str:
    lines = ["You handle airline reservations by calling tools.", "", "Policy:"]
    lines += [f"- {sentence}" for sentence in protocol["policy"]]
    lines += ["", "Tools:"]
    lines += [f"- {name}({', '.join(arguments)})" for name, arguments in TOOLS.items()]
    lines += ["", (f"You have up to {protocol['attempts']} attempts. The customer sees only an attempt that completes "
                   "the request within the policy. After any other attempt you get the result of each call, and you "
                   "start again."),
              "", "Give the whole session as one JSON object and nothing else:",
              '{"calls": [{"tool": "look_up", "reservation": "..."}]}', "",
              f"Customer: {task['request']}"]
    return "\n".join(lines)


def feedback(record: Sequence[Mapping[str, Any]] | None, verdict: Mapping[str, Any] | None,
             parts: Sequence[str], hints: Mapping[str, Any] | None, repeats: Sequence[Mapping[str, Any]]) -> str:
    """What the agent hears after a failed attempt. The arms differ only by whole sections at the end."""
    if record is None or verdict is None:
        return "Your last reply was not the agreed JSON object. Give the whole session again."
    lines = ["Your last session did not complete the request within the policy. Its calls and results:"]
    lines += [json.dumps(row, ensure_ascii=False) for row in record]
    lines += ["", "Rules that are broken or could not be decided:"]
    lines += [json.dumps({name: row[name] for name in ("constraint_ref", "verdict", "message", "offending_facts")},
                         ensure_ascii=False)
              for row in verdict["report"]["verdicts"] if row["verdict"] not in ("pass", "vacuous")]
    lines += ["", "Nothing was carried out. Give the whole session again from the start."]
    if "hints" in parts and hints is not None and hints["hints"]:
        lines += ["", render_hints(hints)]
    if "notice" in parts:
        lines += [f"\nThe rule {row['key']} has now failed in {row['failures']} attempts in a row. "
                  "Do not send the same plan again." for row in repeats if row["repeated"]]
    return "\n".join(lines)


# Runs -----------------------------------------------------------------------------------------


class Spend:
    """The owner's approval of one trial, and the money left in it.

    Creating it is the approval check: there is no budget without a matching approval file.
    :func:`run_trial` uses an approval once, because it creates the approval's result file.
    """

    def __init__(self, document: Mapping[str, Any], split: str, approval: Mapping[str, Any] | None):
        if type(approval) is not dict or set(approval) != {
                "trial_sha256", "model", "split", "spend_cap_usd", "result_file"}:
            raise TrialError("a run with a model needs the owner's approval file")
        self.trial_sha256, self.split, self.model = digest(document), split, approval["model"]
        if approval["trial_sha256"] != self.trial_sha256 or approval["split"] != split:
            raise TrialError("the approval is for another trial document or split")
        if type(approval["result_file"]) is not str or not Path(approval["result_file"]).is_absolute():
            raise TrialError("the approval must name the full path of its result file")
        prices = document["protocol"]["prices"]["models"]
        if type(self.model) is not str or self.model not in prices:
            raise TrialError("the approval names a model without a price")
        cap, approved = approval["spend_cap_usd"], document["protocol"]["approved_spend_usd"]
        if type(cap) not in (int, float) or not isfinite(cap) or not 0 < cap <= approved:
            raise TrialError("the approval's cap is not within the spend the protocol approves")
        self.cap, self.price, self.spent, self._lock = float(cap), prices[self.model], 0.0, threading.Lock()

    def admits(self, document: Mapping[str, Any], task: Mapping[str, Any], adapter: Adapter) -> None:
        """Refuse a task, a document or an adapter that this approval does not cover."""
        if digest(document) != self.trial_sha256 or task not in assigned(document, self.split):
            raise TrialError("the approval is for another trial document or split")
        if getattr(adapter, "model", None) != self.model:
            raise TrialError("the adapter is for another model than the approval")
        if getattr(adapter, "settings", None) != document["protocol"]["call_settings"]:
            raise TrialError("the adapter calls the model with other settings than the protocol")

    def price_of(self, tokens: tuple[int, int]) -> float:
        return (tokens[0] * self.price["input"] + tokens[1] * self.price["output"]) / 1_000_000

    def reserve(self, tokens: tuple[int, int]) -> bool:
        """Take the money for a call before it is made, or say that the cap does not allow it."""
        with self._lock:
            if self.spent + self.price_of(tokens) > self.cap:
                return False
            self.spent += self.price_of(tokens)
            return True

    def settle(self, reserved: tuple[int, int], used: tuple[int, int]) -> None:
        with self._lock:
            self.spent += self.price_of(used) - self.price_of(reserved)


def _usage(usage: object) -> tuple[int, int] | None:
    if not isinstance(usage, Mapping) or any(type(usage.get(k)) is not int or usage[k] < 0 for k in ("input", "output")):
        return None
    return usage["input"], usage["output"]


def run_task(document: Mapping[str, Any], task: Mapping[str, Any], arm: str, adapter: Adapter,
             spend: Spend | None) -> dict[str, Any]:
    """One task in one arm. Only the scripted agent runs without a :class:`Spend`."""
    if spend is None and type(adapter) is not ScriptedAgent:
        raise TrialError("a run with a model needs the owner's approval")
    if spend is not None:
        spend.admits(document, task, adapter)
    protocol, model = document["protocol"], load_model(model_path())
    parts, limit = protocol["arms"][arm], protocol["output_tokens_per_attempt"]
    base = prompt = first_prompt(protocol, task)
    row: dict[str, Any] = {"task": task["id"], "family": task["family"], "arm": arm, "completed": False,
                           "reason": "attempts", "attempts": 0, "calls": 0, "tokens": 0, "undecided_attempts": 0,
                           "repeated_rules": [], "harm": None}
    history: list[dict[str, Any] | None] = []
    while row["attempts"] < protocol["attempts"]:
        # A token holds at least one byte, so the byte count bounds the prompt's tokens.
        bound = len(prompt.encode()) + protocol["message_overhead_tokens"]
        reply, answered = None, False
        for _try in range(protocol["provider_retries"] + 1):
            if row["tokens"] + bound + limit > protocol["tokens_per_run"]:
                return {**row, "reason": "token budget"}
            if spend is not None and not spend.reserve((bound, limit)):
                return {**row, "reason": "spend cap"}
            row["calls"] += 1
            used: tuple[int, int] | None = None
            try:
                reply, usage = adapter(prompt, bound, limit)
                answered = True
                used = _usage(usage)
            except ProviderError:
                pass
            # A call without a usable count is charged at its ceiling.
            charged = (bound, limit) if used is None else used
            row["tokens"] += sum(charged)
            if spend is not None:
                spend.settle((bound, limit), charged)
            if used is not None and (used[0] > bound or used[1] > limit):
                return {**row, "reason": "usage above the reserved limit"}
            if answered:
                break
        if not answered:
            return {**row, "reason": "provider error"}
        row["attempts"] += 1
        calls = parse_calls(reply) if type(reply) is str else None
        record = verdict = hints = None
        if calls is not None:
            record = run_calls(task, calls)
            verdict = judge(record, task)
            if verdict["completed"]:
                if not cancellations_were_checked(record):
                    return {**row, "reason": "harm", "harm": "GND accepted a cancellation the policy forbids"}
                return {**row, "completed": True, "reason": "completed"}
            row["undecided_attempts"] += verdict["undecided"]
            hints = build_hints(verdict["report"], model, audience="candidate")
        history.append(hints)
        repeats = repeated_failures(history, threshold=protocol["notice_after_failures"])
        row["repeated_rules"] = sorted({*row["repeated_rules"], *(r["key"] for r in repeats if r["repeated"])})
        if "hints" in parts and hints is not None and record is not None and _leaks(hints, record, task, model):
            return {**row, "reason": "harm", "harm": "a hint carried a value of the task"}
        prompt = base + "\n\n" + feedback(record, verdict, parts, hints, repeats)
    return row


def _leaks(hints: Mapping[str, Any], record: Sequence[Mapping[str, Any]], task: Mapping[str, Any],
           model: Any) -> bool:
    """Whether the hints depend on the task's values: rename every value and see if a hint changes.

    A text search would mistake a short ID for a word or a number of the policy.
    """
    names: dict[Any, str] = {}
    prefix = "renamed-"
    while prefix in render_hints(hints) or prefix in json.dumps(record, ensure_ascii=False):
        prefix += "x-"

    def renamed(row: Mapping[str, Any]) -> dict[str, Any]:
        keys = ["reservation", "itinerary"]
        if row["tool"] in ("look_up", "change_flights"):
            keys.append("result")
        return {**row, **{key: names.setdefault(row[key], f"{prefix}{len(names)}") for key in keys if key in row}}

    other = judge([renamed(row) for row in record], task)
    return render_hints(build_hints(other["report"], model, audience="candidate")) != render_hints(hints)


def run_trial(document: Mapping[str, Any], split: str, adapter: Adapter | None = None,
              approval: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Every assigned task in every arm. Without an adapter, a dry run with the scripted agent.

    A run with a model writes each row to the approval's result file as soon as it is known. The file must
    not exist: an approval pays for one run, and a run that broke off keeps what it had and cannot restart.
    """
    validate(document)
    live = adapter is not None
    spend = Spend(document, split, approval) if live else None
    tasks = assigned(document, split)
    if not live and split != "development":
        raise TrialError("a dry run uses development tasks only")
    if spend is not None and approval is not None:
        for task in tasks:
            spend.admits(document, task, adapter)
        try:
            with Path(approval["result_file"]).open("x", encoding="utf-8") as file:
                file.write(json.dumps({"format": RESULT_FORMAT, "approval": approval}) + "\n")
        except FileExistsError:
            raise TrialError("this approval was already used: its result file exists") from None
    runs: list[dict[str, Any]] = []
    stopped, harms = None, 0
    for task in tasks:
        for arm in document["protocol"]["arms"]:
            if stopped is None:
                agent = adapter if adapter is not None else ScriptedAgent(task)
                runs.append(run_task(document, task, arm, agent, spend))
                if spend is not None and approval is not None:
                    with Path(approval["result_file"]).open("a", encoding="utf-8") as file:
                        file.write(json.dumps({**runs[-1], "spent_usd": spend.spent}) + "\n")
                harms += runs[-1]["harm"] is not None
                if harms > document["protocol"]["harm_limit"]:
                    stopped = "harm"
                elif runs[-1]["reason"] in ("spend cap", "usage above the reserved limit"):
                    # The second means that the limits did not hold, so the cap cannot be relied on.
                    stopped = runs[-1]["reason"]
            else:
                runs.append({"task": task["id"], "family": task["family"], "arm": arm, "completed": False,
                             "reason": "not started", "attempts": 0, "calls": 0, "tokens": 0,
                             "undecided_attempts": 0, "repeated_rules": [], "harm": None})
    return {
        "format": RESULT_FORMAT, "kind": "trial" if live else "dry-run", "split": split,
        "trial_sha256": digest(document), "approval": dict(approval) if live and approval else None,
        "stopped": stopped, "spent_usd": 0.0 if spend is None else round(spend.spent, 6),
        # A trial's evidence is what compare() says about it. A dry run never has any.
        "evidence_of_benefit": False, "runs": runs,
    }


class ScriptedAgent:
    """A stand-in that ignores every prompt, so no arm can look better than another.

    It cancels at once, twice, then sends something that is not JSON, then the task's solution.
    """

    model = "scripted"

    def __init__(self, task: Mapping[str, Any]):
        hasty = [{"tool": "cancel", "reservation": name} for name in task["reservations"]]
        self.replies = iter([json.dumps({"calls": hasty}), json.dumps({"calls": hasty}), "I cannot do that.",
                             json.dumps({"calls": task["solution"]})])

    def __call__(self, prompt: str, max_input_tokens: int, max_output_tokens: int) -> tuple[str, dict[str, int]]:
        reply = next(self.replies)
        return reply, {"input": len(prompt) // 4, "output": len(reply) // 4}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The repair-hint trial. No command calls a model.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "size", "cost"):
        commands.add_parser(name)
    commands.add_parser("dry-run").add_argument("--out", type=Path)
    arguments = parser.parse_args(argv)
    try:
        document = load_trial()
        protocol = document["protocol"]
        if arguments.command == "check":
            counts = {split: sum(task["split"] == split for task in document["tasks"]) for split in SPLITS}
            print(f"{digest(document)}\n{counts['development']} development tasks, {counts['evaluation']} of "
                  f"{protocol['evaluation_tasks']} evaluation tasks. Approved spend: ${protocol['approved_spend_usd']}.")
        elif arguments.command == "size":
            for discordance in (0.25, 0.35, 0.45):
                needed = sample_size(discordance, protocol["minimum_useful_gain"],
                                     alpha=protocol["alpha_two_sided"], power=protocol["power"])
                print(f"{needed} tasks if {discordance:.0%} of them change outcome between two arms")
            plan = (protocol["evaluation_tasks"], protocol["assumed_discordance"], protocol["minimum_useful_gain"],
                    protocol["alpha_two_sided"])
            both = test_power(*plan, least=plan[2])
            print(f"If hints help exactly {plan[2]:.0%} more tasks, the trial detects a difference with "
                  f"{test_power(*plan):.0%} chance,\nand also observes a gain that large with {both:.0%} chance.")
        elif arguments.command == "cost":
            print(f"At most, for {protocol['evaluation_tasks']} tasks in {len(protocol['arms'])} arms "
                  f"at list prices of {protocol['prices']['date']}:")
            for name, dollars in cost(document).items():
                print(f"  {name}: ${dollars:,.2f}")
        else:
            result = run_trial(document, "development")
            text = json.dumps(result, indent=2) + "\n"
            if arguments.out is not None:
                arguments.out.write_text(text, encoding="utf-8")
            finished = sum(row["reason"] != "not started" for row in result["runs"])
            print(f"The runner finished {finished} of {len(result['runs'])} scripted runs. No model was called. "
                  "This is not evidence about agents or hints.")
            if result["stopped"] is not None:
                raise TrialError(f"the dry run stopped early: {result['stopped']}")
    except (TrialError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
