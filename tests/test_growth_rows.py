from copy import deepcopy

import pytest

from gnd.growth_rows import GrowthRowRepair, GrowthRowRepairFailed


def test_repair_keeps_accepted_and_unrelated_reply_content_across_sparse_attempts():
    reply = {
        "fact_types": [{"id": "measure", "rows": [{"quote": "a"}, {"quote": "?"}, {"quote": "?"}]}],
        "derived_fact_types": [{"id": "total", "rows": [{"quote": "?"}]}],
        "open_questions": [{"note": "source unclear"}],
    }
    first, second, third = "fact_types[0].rows[1]", "fact_types[0].rows[2]", "derived_fact_types[0].rows[0]"

    def gate(candidate):
        return {
            f"{kind}[0].rows[{i}]": "ambiguous"
            for kind in ("fact_types", "derived_fact_types")
            for i, row in enumerate(candidate[kind][0]["rows"])
            if row["quote"] == "?"
        }

    state = GrowthRowRepair(reply, gate)
    assert set(state.repair_request()) == {first, second, third}
    state.repair_request()[first]["row"]["quote"] = "leaked"
    assert state.repair_request()[first]["row"]["quote"] == "?"
    repaired = state.retry({second: {"quote": "c"}})
    assert repaired.accepted_reply()["fact_types"][0]["rows"] == [{"quote": "a"}, {"quote": "c"}]
    assert set(repaired.repair_request()) == {first, third}
    with pytest.raises(ValueError, match="only rejected"):
        repaired.retry({third: {"quote": "d"}, second: {"quote": "overwrite"}})
    assert repaired.retry({}) is repaired
    complete = repaired.retry({first: {"quote": "b"}, third: {"quote": "d"}})
    assert complete.repair_request() == {}
    expected = deepcopy(reply)
    expected["fact_types"][0]["rows"] = [{"quote": q} for q in "abc"]
    expected["derived_fact_types"][0]["rows"] = [{"quote": "d"}]
    assert complete.accepted_reply() == expected
    assert reply["fact_types"][0]["rows"][1] == {"quote": "?"}


def test_failed_or_regressing_gate_preserves_last_accepted_state():
    reply = {"fact_types": [{"id": "fact", "rows": [{"quote": "good"}, {"quote": "bad"}]}]}
    first, second = "fact_types[0].rows[0]", "fact_types[0].rows[1]"

    def gate(candidate):
        quote = candidate["fact_types"][0]["rows"][1]["quote"]
        if quote == "error":
            raise RuntimeError("candidate rejected")
        return {first if quote == "regression" else second: "invalid"}

    state = GrowthRowRepair(reply, gate)
    with pytest.raises(RuntimeError, match="candidate rejected"):
        state.retry({second: {"quote": "error"}})
    with pytest.raises(ValueError, match="previously accepted"):
        state.retry({second: {"quote": "regression"}})
    with pytest.raises(ValueError, match="outside"):
        GrowthRowRepair(reply, lambda _: {"fact_types[1].rows[0]": "unknown"})
    assert state.accepted_reply() == {"fact_types": [{"id": "fact", "rows": [{"quote": "good"}]}]}


def test_grower_only_receives_remaining_rejections_and_never_runs_after_acceptance():
    reply = {"fact_types": [{"id": "fact", "rows": [{"quote": "bad"}, {"quote": "ok"}, {"quote": "bad"}]}]}
    def gate(candidate):
        return {f"fact_types[0].rows[{i}]": "ambiguous" for i, row in enumerate(candidate["fact_types"][0]["rows"])
                if row["quote"] == "bad"}

    requests = []
    def grower(rejected):
        requests.append(list(rejected))
        return {next(iter(rejected)): {"quote": "fixed"}}

    state = GrowthRowRepair(reply, gate)
    assert state.repair_with(grower, max_retries=0) is state
    result = state.repair_with(grower, max_retries=4)
    assert requests == [["fact_types[0].rows[0]", "fact_types[0].rows[2]"], ["fact_types[0].rows[2]"]]
    assert result.accepted_reply()["fact_types"][0]["rows"] == [{"quote": q} for q in ("fixed", "ok", "fixed")]
    assert state.repair_with(lambda _: {}, max_retries=4) is state


def test_failure_after_partial_success_exposes_latest_gated_state():
    reply = {"fact_types": [{"id": "f", "rows": [{"quote": "?"}, {"quote": "?"}]}]}
    def gate(candidate):
        return {f"fact_types[0].rows[{i}]": "missing" for i, r in enumerate(candidate["fact_types"][0]["rows"])
                if r["quote"] == "?"}

    def repair(request):
        if len(request) == 1:
            raise OSError("grower unavailable")
        return {"fact_types[0].rows[1]": {"quote": "repaired"}}

    with pytest.raises(GrowthRowRepairFailed) as caught:
        GrowthRowRepair(reply, gate).repair_with(repair, max_retries=2)
    assert isinstance(caught.value.__cause__, OSError)
    last = caught.value.state
    assert last.accepted_reply()["fact_types"][0]["rows"] == [{"quote": "repaired"}]
    assert list(last.repair_request()) == ["fact_types[0].rows[0]"]
