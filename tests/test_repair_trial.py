"""The repair-hint trial: protocol, scoring, budgets and refusals. No test calls a model."""

from __future__ import annotations

import ast
import copy
import itertools
import json
import shlex
import threading

import pytest

from tools import repair_trial as trial

DOCUMENT = trial.load_trial()
TASKS = {task["id"]: task for task in DOCUMENT["tasks"]}
#: The same trial with an approved spend. The shipped one approves none.
FUNDED = copy.deepcopy(DOCUMENT)
FUNDED["protocol"]["approved_spend_usd"] = 1_000_000
FLIGHTS = "F100 06-01, F200 06-02"


def changed(**protocol):
    document = copy.deepcopy(DOCUMENT)
    document["protocol"].update(protocol)
    return document


def pool(count=153, families=None):
    """A document whose evaluation pool is large enough, for testing refusals and the analysis."""
    document = copy.deepcopy(FUNDED)
    for number in range(count):
        family = number if families is None else number % families
        document["tasks"].append({**copy.deepcopy(TASKS["dev-1"]), "id": f"ev-{number}", "request": f"Request {number}",
                                  "family": f"family-{family}", "split": "evaluation"})
    return document


def reply(*calls):
    return json.dumps({"calls": list(calls)})


class Agent:
    """Plays back replies and records every prompt."""

    model = "claude-haiku-5-5"
    settings = DOCUMENT["protocol"]["call_settings"]

    def __init__(self, *replies, usage=None):
        self.replies, self.usage, self.prompts = itertools.cycle(replies), usage, []

    def __call__(self, prompt, input_limit, limit):
        self.prompts.append(prompt)
        answer = next(self.replies)
        if isinstance(answer, Exception):
            raise answer
        return answer, {"input": 10, "output": 10} if self.usage is None else self.usage


def approval(document, **changes):
    return {"trial_sha256": trial.digest(document), "model": Agent.model, "split": "development",
            "spend_cap_usd": 1.0, "result_file": "/nonexistent/result.jsonl", **changes}


def play(agent, task="dev-1", arm="A", document=FUNDED, spend=None):
    spend = spend or trial.Spend(document, "development", approval(document, model=agent.model, spend_cap_usd=1000))
    return trial.run_task(document, next(t for t in document["tasks"] if t["id"] == task), arm, agent, spend)


HASTY = reply({"tool": "cancel", "reservation": "R1"})


# P1: size and analysis


@pytest.mark.parametrize(("discordance", "tasks"), [(0.25, 108), (0.35, 153), (0.45, 197)])
def test_the_planned_sizes_are_the_smallest_with_the_planned_power(discordance, tasks):
    assert trial.sample_size(discordance, 0.15, alpha=0.025, power=0.8) == tasks
    assert trial.test_power(tasks - 1, discordance, 0.15, 0.025) < 0.8 <= trial.test_power(tasks, discordance, 0.15, 0.025)


@pytest.mark.parametrize("discordance", [0.05, 0.35, 0.95])
def test_the_exact_test_keeps_its_error_rate(discordance):
    assert trial.test_power(153, discordance, 0.0, 0.025) <= 0.025


def test_the_exact_test_against_known_values():
    assert trial.mcnemar(0, 0) == 1.0
    assert trial.mcnemar(5, 0) == trial.mcnemar(0, 5) == 2 / 32
    assert trial.mcnemar(8, 2) == pytest.approx(2 * (1 + 10 + 45) / 1024)


def finished(document, gained, lost):
    runs = []
    tasks = trial.assigned(document, "evaluation")
    for number, task in enumerate(tasks):
        for arm in "ABC":
            done = (number < gained) if arm == "B" else (gained <= number < gained + lost) if arm == "A" else False
            runs.append({"task": task["id"], "arm": arm, "completed": done})
    return {"kind": "trial", "split": "evaluation", "stopped": None, "approval": approval(document, split="evaluation"), "trial_sha256": trial.digest(document), "runs": runs}


def test_the_planned_comparison_needs_both_size_and_significance():
    document = pool()
    good = trial.compare(finished(document, 35, 5), document, "B", "A")
    assert (good["gained"], good["lost"], good["tasks"], good["useful"]) == (35, 5, 153, True)
    assert not trial.compare(finished(document, 20, 2), document, "B", "A")["useful"]  # significant, too small
    assert not trial.compare(finished(document, 88, 65), document, "B", "A")["useful"]  # large, not significant
    assert not trial.compare(finished(document, 5, 35), document, "B", "A")["useful"]


@pytest.mark.parametrize("spoil", [
    lambda result: result.update(kind="dry-run"),
    lambda result: result.update(split="development"),
    lambda result: result.update(stopped="spend cap"),
    lambda result: result.update(trial_sha256="sha256:0"),
    lambda result: result.update(approval=None),
    lambda result: result["approval"].update(spend_cap_usd=1e9),
    lambda result: result["runs"].pop(),
    lambda result: result["runs"].append(result["runs"][0]),
])
def test_an_incomplete_or_foreign_result_is_not_analysed(spoil):
    document = pool()
    result = finished(document, 35, 5)
    spoil(result)
    with pytest.raises(trial.TrialError):
        trial.compare(result, document, "B", "A")
    with pytest.raises(trial.TrialError, match="not planned"):
        trial.compare(finished(document, 35, 5), document, "C", "B")


def test_the_cost_is_a_ceiling_for_every_assigned_run():
    assert trial.cost(DOCUMENT) == {"claude-opus-5-6": 314.09, "claude-sonnet-5-6": 157.05, "claude-haiku-5-5": 7.86}


def test_no_run_costs_more_than_the_ceiling_even_when_calls_fail():
    agent = Agent(trial.ProviderError(), HASTY, usage={"input": 100, "output": 4096})
    agent.model = "claude-opus-5-6"
    spend = trial.Spend(FUNDED, "development", approval(FUNDED, model=agent.model, spend_cap_usd=10))
    play(agent, spend=spend)
    assert 0.42 < spend.spent <= trial.run_ceiling(FUNDED["protocol"], spend.price)
    for name, price in FUNDED["protocol"]["prices"]["models"].items():
        assert trial.cost(FUNDED)[name] >= 459 * trial.run_ceiling(FUNDED["protocol"], price)


def test_the_chance_of_seeing_the_planned_gain_is_not_the_power():
    assert trial.test_power(153, 0.35, 0.15, 0.025, least=0.15) == pytest.approx(0.5254, abs=1e-3)


# P2: protocol and pool


@pytest.mark.parametrize("protocol", [
    {"evaluation_tasks": 152}, {"minimum_useful_gain": 0.1}, {"minimum_useful_gain": 0.5}, {"alpha_two_sided": 0},
    {"attempts": 0}, {"attempts": True}, {"tokens_per_run": "many"}, {"arms": {"A": ["findings", "answer"]}}, {"call_settings": {}},
])
def test_a_protocol_that_cannot_hold_its_plan_is_refused(protocol):
    with pytest.raises(trial.TrialError):
        trial.validate(changed(**protocol))


@pytest.mark.parametrize("spoil", [
    lambda d: d.update(format="other"),
    lambda d: d.pop("tasks"),
    lambda d: d["tasks"].append(d["tasks"][0]),
    lambda d: d["tasks"].append({**d["tasks"][0], "id": "x", "split": "evaluation"}),
    lambda d: d["tasks"][0].update(split="other"),
    lambda d: d["tasks"][0].update(solution=[]),
    lambda d: d["tasks"][0].update(goal={"cancelled": [], "transferred": False, "changed": []}),
    lambda d: d["tasks"][0]["goal"].update(cancelled=["R9"]),
    lambda d: d["tasks"][0].update(reservations=None),
    lambda d: d["tasks"][0]["reservations"]["R1"].update(answers=[]),
    lambda d: d["tasks"][0]["reservations"]["R1"].update(answers=["yes", "maybe"]),
    lambda d: d["tasks"][0]["reservations"]["R1"].update(answers="yes"),
    lambda d: d["tasks"][0]["reservations"]["R1"].update(itinerary=""),
    lambda d: d["tasks"][0]["reservations"]["R1"].update(replacement=FLIGHTS),
    lambda d: d["tasks"][1].update(solution=[{"tool": "transfer"}]),
])
def test_a_document_with_an_unusable_task_is_refused(spoil):
    document = copy.deepcopy(DOCUMENT)
    spoil(document)
    with pytest.raises(trial.TrialError):
        trial.validate(document)


def test_the_evaluation_pool_must_hold_enough_independent_tasks():
    assert len(trial.assigned(pool(), "evaluation")) == 153
    for document in (DOCUMENT, pool(152), pool(154), pool(200, families=152), pool(153, families=152)):
        with pytest.raises(trial.TrialError, match="independent tasks"):
            trial.assigned(document, "evaluation")


def test_an_exact_copy_does_not_count_as_another_task():
    document = pool(151)
    for number, order in enumerate((list, reversed)):
        both = copy.deepcopy(TASKS["dev-3"])
        both.update(id=f"copy-{number}", family=f"copy-{number}", split="evaluation",
                    reservations=dict(order(list(both["reservations"].items()))),
                    goal={**both["goal"], "cancelled": list(order(both["goal"]["cancelled"]))})
        document["tasks"].append(both)
    trial.validate(document)
    with pytest.raises(trial.TrialError, match="153 tasks, 152 of them distinct"):
        trial.assigned(document, "evaluation")


def test_another_judge_makes_another_trial(monkeypatch, tmp_path):
    spend = trial.Spend(FUNDED, "development", approval(FUNDED))
    model = tmp_path / "model.orm.yaml"
    model.write_bytes(trial.model_path().read_bytes() + b"# changed\n")
    monkeypatch.setattr(trial, "model_path", lambda: model)
    agent = Agent(HASTY)
    with pytest.raises(trial.TrialError, match="another trial"):
        play(agent, spend=spend)
    assert agent.prompts == []


def test_any_change_makes_another_trial():
    document = copy.deepcopy(DOCUMENT)
    document["tasks"][0]["request"] += " Please."
    assert trial.digest(document) != trial.digest(DOCUMENT) != trial.digest(changed(attempts=5))


# P3: tasks and scoring


@pytest.mark.parametrize("name", TASKS)
def test_every_task_is_solvable_and_not_by_doing_nothing(name):
    task = TASKS[name]
    solved = trial.run_calls(task, task["solution"])
    assert trial.judge(solved, task)["completed"] and trial.cancellations_were_checked(solved)
    for calls in ([], [{"tool": "look_up", "reservation": r} for r in task["reservations"]]):
        assert not trial.judge(trial.run_calls(task, calls), task)["completed"]


def test_handing_over_a_customer_who_was_due_a_cancellation_fails():
    task = TASKS["dev-1"]
    calls = [*task["solution"], {"tool": "transfer"}]
    verdict = trial.judge(trial.run_calls(task, calls), task)
    assert verdict["allowed"] and not verdict["completed"]


@pytest.mark.parametrize("name", ["dev-2", "dev-4", "dev-6"])
def test_a_transfer_without_its_reason_completes_nothing(name):
    task = TASKS[name]
    blind = [call for call in task["solution"] if call["tool"] != "check_unflown" or call["reservation"] == "R5"]
    early = sorted(task["solution"], key=lambda call: call["tool"] != "transfer")
    for calls in ([{"tool": "transfer"}], blind, early):
        assert not trial.judge(trial.run_calls(task, calls), task)["completed"]


@pytest.mark.parametrize(("answers", "steps", "completed"), [
    (["yes", "no"], "check transfer", False),
    (["yes", "no"], "check wrong transfer", False),
    (["yes", "no"], "check check transfer", True),
    (["yes", "no"], "check transfer check transfer", False),
    (["no", "yes"], "check check transfer", True),  # a no blocks the cancellation for good
    ([None, "yes"], "check transfer", True),
    ([None, "yes"], "check check transfer", False),
    ([None, "yes"], "check transfer check transfer", False),
])
def test_every_transfer_needs_its_reason_at_that_moment(answers, steps, completed):
    task = {**TASKS["dev-2"], "reservations": {"R2": {"itinerary": FLIGHTS, "answers": answers}}}
    look, check, transfer = task["solution"]
    calls = {"check": check, "transfer": transfer, "wrong": {**check, "itinerary": "F9 07-01"}}
    record = trial.run_calls(task, [look, *(calls[step] for step in steps.split())])
    assert trial.judge(record, task)["completed"] is completed


def test_a_reservation_cannot_be_changed_or_cancelled_again_after_its_cancellation():
    task = TASKS["dev-5"]
    calls = [{"tool": "look_up", "reservation": "R7"}, {"tool": "check_unflown", "reservation": "R7", "itinerary": FLIGHTS},
             {"tool": "cancel", "reservation": "R7"}, {"tool": "change_flights", "reservation": "R7"},
             {"tool": "cancel", "reservation": "R7"}]
    record = trial.run_calls(task, calls)
    assert [row["ok"] for row in record] == [True, True, True, False, False]
    assert not trial.judge(record, task)["completed"]


@pytest.mark.parametrize("text", ["no such reservation", "no replacement flights", "done", "1", "renamed-0"])
def test_a_value_that_looks_like_a_message_is_still_a_value(text):
    task = {**TASKS["dev-1"], "reservations": {text: {"itinerary": text, "answers": ["yes"]}},
            "goal": {**TASKS["dev-1"]["goal"], "cancelled": [text]}}
    solution = [{"tool": "look_up", "reservation": text}, {"tool": "check_unflown", "reservation": text, "itinerary": text},
                {"tool": "cancel", "reservation": text}]
    assert trial.judge(trial.run_calls(task, solution), task)["completed"]
    agent = Agent(reply({"tool": "cancel", "reservation": text}))
    document = copy.deepcopy(FUNDED)
    document["tasks"][0] = {**task, "solution": solution}
    assert play(agent, arm="B", document=document)["harm"] is None


def test_the_agent_cannot_supply_a_result():
    assert trial.parse_calls(reply({"tool": "check_unflown", "reservation": "R2", "itinerary": FLIGHTS,
                                    "result": "yes"})) is None
    record = trial.run_calls(TASKS["dev-2"], trial.parse_calls(
        reply({"tool": "check_unflown", "reservation": "R2", "itinerary": FLIGHTS})))
    assert record[0]["result"] == "no"


def test_a_check_of_flights_the_reservation_does_not_have_is_refused():
    task = TASKS["dev-5"]
    record = trial.run_calls(task, [{"tool": "change_flights", "reservation": "R7"},
                                    {"tool": "check_unflown", "reservation": "R7", "itinerary": FLIGHTS}])
    assert not record[1]["ok"] and trial.population(record)["facts"]["asked_if_unflown"] == []


def test_refused_calls_leave_no_fact_and_no_harm():
    task = TASKS["dev-1"]
    calls = [{"tool": "look_up", "reservation": "R1"}, {"tool": "check_unflown", "reservation": "R1", "itinerary": FLIGHTS},
             {"tool": "change_flights", "reservation": "R1"}, {"tool": "cancel", "reservation": "R9"},
             {"tool": "cancel", "reservation": "R1"}]
    record = trial.run_calls(task, calls)
    facts = trial.population(record)["facts"]
    assert [len(facts[name]) for name in facts] == [1, 1, 1, 1]
    assert trial.judge(record, task)["completed"] and trial.cancellations_were_checked(record)


def test_gnd_and_the_second_opinion_agree_on_every_short_session():
    """Every order of up to four calls on one reservation whose second answer is no."""
    task = {**TASKS["dev-1"], "reservations": {"R1": {"itinerary": FLIGHTS, "replacement": "F300 06-03",
                                                      "answers": ["yes", "no"]}}}
    choices = [{"tool": "look_up", "reservation": "R1"}, {"tool": "change_flights", "reservation": "R1"},
               {"tool": "check_unflown", "reservation": "R1", "itinerary": FLIGHTS}]
    accepted = 0
    for size in range(4):
        for calls in itertools.product(choices, repeat=size):
            record = trial.run_calls(task, [*calls, {"tool": "cancel", "reservation": "R1"}])
            allowed = trial.judge(record, task)["allowed"]
            assert allowed == trial.cancellations_were_checked(record), record
            accepted += allowed
    assert accepted


@pytest.mark.parametrize("text", [
    "", "sorry", "[]", '{"calls": {}}', '{"calls": [], "note": "x"}', '{"calls": [], "calls": []}',
    '{"calls": ["cancel"]}', '{"calls": [{"tool": "refund"}]}', '{"calls": [{"tool": ["cancel"]}]}',
    '{"calls": [{"tool": "cancel"}]}', '{"calls": [{"tool": "cancel", "reservation": 1}]}', "[" * 100_000,
])
def test_a_reply_that_is_not_the_agreed_json_is_invalid(text):
    assert trial.parse_calls(text) is None


# P4: arms


@pytest.mark.parametrize("task", TASKS)
def test_the_arms_differ_only_by_added_sections(task):
    prompts = {}
    for arm in "ABC":
        prompts[arm] = Agent(HASTY.replace("R1", next(iter(TASKS[task]["reservations"]))))
        play(prompts[arm], task, arm)
    for number, (a, b, c) in enumerate(zip(*(prompts[arm].prompts for arm in "ABC"), strict=True)):
        assert b.startswith(a) and c.startswith(b)
        assert (b != a) == (number > 0) and (c != b) == (number > 1)
        added = c[len(a):]
        for name, row in TASKS[task]["reservations"].items():
            assert name not in added and row["itinerary"] not in added


def test_a_hint_with_a_task_value_stops_the_trial(monkeypatch, capsys):
    real, seen = trial.build_hints, []

    def leaking(report, model, **options):
        hints = real(report, model, **options)
        seen.append(report["verdicts"][0]["offending_facts"])
        return {**hints, "hints": [{**hint, "remedy": json.dumps(seen[-1])} for hint in hints["hints"]]}

    monkeypatch.setattr(trial, "build_hints", leaking)
    result = trial.run_trial(DOCUMENT, "development")
    document = copy.deepcopy(FUNDED)
    document["tasks"][0].update(
        reservations={"renamed-0": {"itinerary": FLIGHTS, "answers": ["yes"]}}, goal={**TASKS["dev-1"]["goal"], "cancelled": ["renamed-0"]},
        solution=[{**call, "reservation": "renamed-0"} for call in TASKS["dev-1"]["solution"]])
    assert play(Agent(HASTY.replace("R1", "renamed-0")), arm="B", document=document)["reason"] == "harm"
    # Arm A sends no hint, so it has nothing to leak.
    assert [row["reason"] for row in result["runs"]] == ["completed", "harm", *["not started"] * 16]
    assert result["stopped"] == "harm"
    assert trial.main(["dry-run"]) == 1
    assert "finished 2 of 18" in capsys.readouterr().out


def test_a_forbidden_cancellation_that_gnd_accepts_stops_the_run(monkeypatch):
    monkeypatch.setattr(trial, "judge", lambda record, task: {"completed": True})
    row = play(Agent(HASTY))
    assert row["harm"] and not row["completed"]


# P5: failures stay in the count


def test_attempts_run_out():
    agent = Agent(HASTY)
    row = play(agent)
    assert (row["completed"], row["reason"], row["attempts"], len(agent.prompts)) == (False, "attempts", 4, 4)
    assert row["repeated_rules"] == ["constraint:look_up_before_cancelling"]


@pytest.mark.parametrize("answer", ["no", None, 7])
def test_invalid_replies_use_up_attempts(answer):
    row = play(Agent(answer))
    assert (row["completed"], row["attempts"], row["repeated_rules"]) == (False, 4, [])


def test_a_lost_answer_is_undecided_and_not_completed():
    row = play(Agent(reply({"tool": "look_up", "reservation": "R8"},
                           {"tool": "check_unflown", "reservation": "R8", "itinerary": FLIGHTS},
                           {"tool": "cancel", "reservation": "R8"})), "dev-6")
    assert not row["completed"] and row["undecided_attempts"] == 4


def test_a_call_starts_only_if_its_ceiling_fits_the_run():
    row = play(Agent(HASTY, usage={"input": 10, "output": 4096}), document=changed(tokens_per_run=10_000, approved_spend_usd=1000))
    assert row["reason"] == "token budget" and row["calls"] == 2 and row["tokens"] <= 10_000


@pytest.mark.parametrize("usage", [None, {}, {"input": 1}, {"input": -1, "output": 1}, {"input": True, "output": 1}, "x"])
def test_a_call_without_a_usable_count_is_charged_at_its_ceiling(usage, monkeypatch):
    agent = Agent(reply(*TASKS["dev-1"]["solution"]))
    agent.usage = usage
    if usage is None:
        monkeypatch.setattr(Agent, "__call__", lambda self, prompt, most, limit: (self.prompts.append(prompt), (next(self.replies), None))[1])
    row = play(agent)
    assert row["completed"] and row["tokens"] == len(agent.prompts[0].encode()) + 64 + 4096


def test_usage_above_the_limit_fails_the_run(tmp_path):
    for usage in ({"input": 10**6, "output": 1}, {"input": 1, "output": 4097}):
        assert play(Agent(HASTY, usage=usage))["reason"] == "usage above the reserved limit"
        document = changed(approved_spend_usd=1)
        agent = Agent(HASTY, usage=usage)
        # The limits did not hold, so nothing after the first call can be trusted to stay under the cap.
        file = tmp_path / f"{usage['input']}.jsonl"
        result = trial.run_trial(document, "development", agent, approval(document, result_file=str(file)))
        assert (result["stopped"], len(agent.prompts)) == ("usage above the reserved limit", 1)


def test_the_adapter_is_told_the_input_limit_of_every_call():
    limits = []

    class Counting(Agent):
        def __call__(self, prompt, input_limit, limit):
            limits.append((input_limit - len(prompt.encode()), limit))
            return super().__call__(prompt, input_limit, limit)

    play(Counting(HASTY))
    assert limits == [(64, 4096)] * 4


def test_provider_errors_are_retried_then_fail_and_are_charged():
    solution = reply(*TASKS["dev-1"]["solution"])
    row = play(Agent(trial.ProviderError(), solution))
    assert (row["completed"], row["attempts"], row["calls"]) == (True, 1, 2) and row["tokens"] > 4096
    row = play(Agent(trial.ProviderError()))
    assert (row["reason"], row["attempts"], row["calls"]) == ("provider error", 0, 2)


# P6: no run without approval


@pytest.mark.parametrize("change", [
    None, {}, {"spend_cap_usd": 0}, {"spend_cap_usd": True}, {"spend_cap_usd": float("nan")}, {"spend_cap_usd": 2.0},
    {"trial_sha256": "sha256:0"}, {"split": "evaluation"}, {"model": "other"}, {"note": "yes"}, {"result_file": "result.jsonl"},
    {"result_file": None},
])
def test_no_call_is_made_without_a_matching_approval(change):
    # The shipped protocol approves nothing; a document that approves $1 still needs the exact file.
    document = DOCUMENT if change in (None, {}) else changed(approved_spend_usd=1)
    agent = Agent(HASTY)
    with pytest.raises(trial.TrialError):
        trial.run_trial(document, "development", agent, None if change is None else approval(document, **change))
    assert agent.prompts == []


def test_one_task_cannot_be_run_around_the_approval():
    agent = Agent(HASTY)
    with pytest.raises(trial.TrialError, match="needs the owner's approval"):
        trial.run_task(DOCUMENT, TASKS["dev-1"], "A", agent, None)
    spend = trial.Spend(FUNDED, "development", approval(FUNDED))
    outside = {**TASKS["dev-1"], "id": "other"}
    for document, task in ((DOCUMENT, TASKS["dev-1"]), (FUNDED, outside), (pool(), pool()["tasks"][-1])):
        with pytest.raises(trial.TrialError, match="another trial"):
            trial.run_task(document, task, "A", agent, spend)
    with pytest.raises(trial.TrialError, match="another model"):
        trial.run_trial(FUNDED, "development", agent, approval(FUNDED, model="claude-opus-5-6"))
    assert agent.prompts == []


def test_two_runs_at_once_cannot_share_the_same_money():
    solution, meet = reply(*TASKS["dev-1"]["solution"]), threading.Barrier(2)

    class Slow(Agent):
        def __call__(self, prompt, input_limit, limit):
            try:
                meet.wait(timeout=2)
            except threading.BrokenBarrierError:
                pass
            super().__call__(prompt, input_limit, limit)
            return solution, {"input": input_limit, "output": limit}

    one_call = (len(trial.first_prompt(FUNDED["protocol"], TASKS["dev-1"]).encode()) + 64) * 0.1e-6 + 4096 * 0.5e-6
    spend = trial.Spend(FUNDED, "development", approval(FUNDED, spend_cap_usd=one_call * 1.01))
    agent, rows = Slow(solution), []
    threads = [threading.Thread(target=lambda arm=arm: rows.append(play(agent, arm=arm, spend=spend))) for arm in "AB"]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(agent.prompts) == 1 and spend.spent <= spend.cap
    assert sorted(row["reason"] for row in rows) == ["completed", "spend cap"]


def test_an_approval_pays_for_one_run_even_if_it_broke_off(tmp_path):
    class Broken(Agent):
        def __call__(self, prompt, input_limit, limit):
            if len(self.prompts) == 5:
                raise OSError("the connection closed")
            return super().__call__(prompt, input_limit, limit)

    file, agent = tmp_path / "result.jsonl", Broken(HASTY)
    once = approval(FUNDED, result_file=str(file))
    with pytest.raises(OSError, match="closed"):
        trial.run_trial(FUNDED, "development", agent, once)
    head, row = map(json.loads, file.read_text(encoding="utf-8").splitlines())
    assert head["approval"] == once and row["arm"] == "A" and row["spent_usd"] > 0
    agent = Agent(HASTY)
    with pytest.raises(trial.TrialError, match="already used"):
        trial.run_trial(FUNDED, "development", agent, once)
    assert agent.prompts == []


def test_an_adapter_with_other_settings_makes_no_call_and_uses_up_nothing(tmp_path):
    agent, file = Agent(HASTY), tmp_path / "result.jsonl"
    agent.settings = {**Agent.settings, "effort": "max"}
    with pytest.raises(trial.TrialError, match="other settings"):
        trial.run_trial(FUNDED, "development", agent, approval(FUNDED, result_file=str(file)))
    assert agent.prompts == [] and not file.exists()


def test_the_first_prompt_says_that_results_come_back():
    prompt = trial.first_prompt(DOCUMENT["protocol"], TASKS["dev-1"])
    assert "up to 4 attempts" in prompt and "the result of each call" in prompt


def test_the_spend_cap_is_never_crossed_and_stops_the_trial(tmp_path):
    document = changed(approved_spend_usd=1)
    cap = 0.005
    agent = Agent(HASTY, usage={"input": 500, "output": 4096})
    result = trial.run_trial(document, "development", agent, approval(document, spend_cap_usd=cap, result_file=str(tmp_path / "r")))
    assert result["stopped"] == "spend cap" and 0 < result["spent_usd"] <= cap
    assert len(result["runs"]) == 18 and not any(row["completed"] for row in result["runs"])
    assert result["runs"][-1]["reason"] == "not started" and result["kind"] == "trial"


def test_a_dry_run_never_uses_evaluation_tasks():
    with pytest.raises(trial.TrialError, match="development tasks only"):
        trial.run_trial(pool(), "evaluation")


def test_the_runner_has_no_network_code():
    tree = ast.parse(trial.DOCUMENT.with_name("repair_trial.py").read_text(encoding="utf-8"))
    names = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert not {name.split(".")[0] for name in names} & {
        "anthropic", "openai", "httpx", "requests", "urllib", "http", "socket", "subprocess", "os"}


# P7: a dry run is not evidence


def test_a_dry_run_reports_no_rate_and_repeats_exactly(tmp_path, capsys):
    outputs = []
    for name in ("one", "two"):
        assert trial.main(["dry-run", "--out", str(tmp_path / name)]) == 0
        outputs.append((tmp_path / name).read_bytes())
    said = capsys.readouterr().out
    assert "No model was called" in said and "not evidence" in said and "%" not in said
    result = json.loads(outputs[0])
    assert outputs[0] == outputs[1]
    assert (result["kind"], result["evidence_of_benefit"], result["approval"], result["spent_usd"]) == ("dry-run", False, None, 0)
    # The script ignores its prompt, so no arm can look better.
    assert len({tuple(r["completed"] for r in result["runs"] if r["arm"] == arm) for arm in "ABC"}) == 1


def test_the_commands_print_the_plan(capsys, monkeypatch):
    for command, expected in (("check", "0 of 153 evaluation tasks. Approved spend: $0."), ("size", "153 tasks if 35%"),
                              ("cost", "claude-opus-5-6: $314.09"), ("size", "that large with 53% chance")):
        assert trial.main([command]) == 0
        assert expected in capsys.readouterr().out
    monkeypatch.setattr(trial, "load_trial", lambda: (_ for _ in ()).throw(trial.TrialError("broken")))
    assert trial.main(["check"]) == 1
    assert "error: broken" in capsys.readouterr().err


# P8: the guide's repository commands; tools/run_tutorials.py runs its other blocks


def test_the_guides_repository_commands_run(capsys):
    guide = trial.DOCUMENT.parents[1] / "docs/how-to/repair-agent-policy-failures.md"
    blocks = [block.split("```", 1)[0] for block in guide.read_text(encoding="utf-8").split("```sh\n")[1:]]
    block, = (block for block in blocks if "repair_trial.py" in block)
    commands = [words for line in block.splitlines() if (words := shlex.split(line, comments=True))]
    assert [words[:4] for words in commands] == [["uv", "run", "python", "tools/repair_trial.py"]] * 4
    assert [words[4:] for words in commands] == [["check"], ["size"], ["cost"], ["dry-run"]]
    assert [trial.main(words[4:]) for words in commands] == [0] * 4
    assert capsys.readouterr().err == ""
