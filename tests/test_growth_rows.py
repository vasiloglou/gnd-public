from copy import deepcopy

import pytest

from gnd.growth_rows import GrowthRowRepair, GrowthRowRepairFailed


def test_repair_keeps_accepted_and_unrelated_reply_content_across_sparse_attempts():
    reply = {
        "fact_types": [{"id": "measure", "rows": [{"quote": "a"}, {"quote": "?"}, {"quote": "?"}]},
                       {"id": "total", "rows": [{"quote": "?"}]}],
        "derived_fact_types": [{"id": "derived_total"}],
        "open_questions": [{"note": "source unclear"}],
    }
    first, second, third = "fact_types[0].rows[1]", "fact_types[0].rows[2]", "fact_types[1].rows[0]"

    def gate(candidate):
        return {
            f"fact_types[{index}].rows[{i}]": "ambiguous"
            for index, fact in enumerate(candidate["fact_types"])
            for i, row in enumerate(fact["rows"])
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
    expected["fact_types"][1]["rows"] = [{"quote": "d"}]
    assert complete.accepted_reply() == expected
    assert reply["fact_types"][0]["rows"][1] == {"quote": "?"}


def test_failed_or_regressing_gate_preserves_last_accepted_state():
    reply = {"fact_types": [{"id": "fact", "rows": [{"quote": "good"}, {"quote": "bad"}]}]}
    first, second = "fact_types[0].rows[0]", "fact_types[0].rows[1]"

    def gate(candidate):
        rows = candidate["fact_types"][0]["rows"]
        if len(rows) == 1:
            return {}
        quote = rows[1]["quote"]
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


def test_partial_projection_passes_the_exact_candidate_to_the_gate():
    slot = "fact_types[0].rows[1]"
    reply = {"fact_types": [{"id": "f", "rows": [{"quote": "a"}, {"quote": "?"}]}]}

    def gate(candidate):
        if len(candidate["fact_types"][0]["rows"]) < 2:
            raise RuntimeError("constraint lost its sample evidence")
        return {slot: "ambiguous"}

    state = GrowthRowRepair(reply, gate).repair_with(lambda _: {}, max_retries=1)
    with pytest.raises(RuntimeError, match="sample evidence"):
        state.accepted_reply()
    assert list(state.repair_request()) == [slot]

    def cross_row_gate(candidate):
        if len(candidate["fact_types"][0]["rows"]) < 2:
            return {"fact_types[0].rows[0]": "missing supporting row"}
        return {slot: "ambiguous"}

    with pytest.raises(ValueError, match="rejected remaining rows"):
        GrowthRowRepair(reply, cross_row_gate).accepted_reply()


def test_shared_containers_are_independent_slots():
    shared = [{"quote": "original"}]
    reply = {"fact_types": [{"id": "a", "rows": shared}, {"id": "b", "rows": shared}], "metadata": shared}
    second = "fact_types[1].rows[0]"

    def gate(candidate):
        return {second: "ambiguous"} if candidate["fact_types"][1]["rows"] == shared else {}

    state = GrowthRowRepair(reply, gate)
    projected = state.accepted_reply()
    assert projected["fact_types"][0]["rows"] == projected["metadata"] == shared
    assert not projected["fact_types"][1]["rows"]
    fixed = state.retry({second: {"quote": "repaired"}}).accepted_reply()
    assert fixed["fact_types"][0]["rows"] == fixed["metadata"] == shared
    assert fixed["fact_types"][1]["rows"] == [{"quote": "repaired"}]


@pytest.mark.parametrize(("reply", "error", "message"), [
    ({"fact_types": None}, TypeError, "must be a list"),
    ({"fact_types": [{"id": "f", "rows": None}]}, TypeError, "rows must be a list"),
    ({"fact_types": [{"rows": [{}]}]}, ValueError, "needs a fact id"),
])
def test_malformed_row_paths_report_the_invalid_field(reply, error, message):
    with pytest.raises(error, match=message):
        GrowthRowRepair(reply, lambda _: {})


def test_joint_gate_can_clear_an_unchanged_rejected_row():
    reply = {"fact_types": [{"id": "f", "rows": [{"quote": "a"}, {"quote": "a"}]}]}
    first, second = "fact_types[0].rows[0]", "fact_types[0].rows[1]"

    def gate(candidate):
        a, b = candidate["fact_types"][0]["rows"]
        return {first: "duplicate", second: "duplicate"} if a == b else {}

    state = GrowthRowRepair(reply, gate).retry({first: {"quote": "b"}})
    assert state.repair_request() == {}
    assert state.accepted_reply()["fact_types"][0]["rows"] == [{"quote": "b"}, {"quote": "a"}]


def test_repair_keeps_the_last_applicable_projection_when_rows_depend_on_a_rejected_peer():
    reply = {"fact_types": [{"id": "f", "rows": [{"q": "X?"}, {"q": "Y?"}]}]}
    def gate(candidate):
        rows = candidate["fact_types"][0]["rows"]
        has_x = any(row["q"].startswith("X") for row in rows)
        return {f"fact_types[0].rows[{i}]": "unresolved" for i, row in enumerate(rows)
                if row["q"].endswith("?") or (row["q"] == "Y" and not has_x)}

    state = GrowthRowRepair(reply, gate)
    original = state.accepted_reply()
    with pytest.raises(GrowthRowRepairFailed) as caught:
        state.repair_with(lambda _: {"fact_types[0].rows[1]": {"q": "Y"}})
    assert caught.value.state is state
    assert caught.value.state.accepted_reply() == original
    assert len(caught.value.state.repair_request()) == 2
    fixed = state.retry({"fact_types[0].rows[0]": {"q": "X"}, "fact_types[0].rows[1]": {"q": "Y"}})
    assert fixed.accepted_reply()["fact_types"][0]["rows"] == [{"q": "X"}, {"q": "Y"}]


def test_non_mapping_patch_explains_the_required_shape():
    state = GrowthRowRepair({}, lambda _: {})
    with pytest.raises(TypeError, match="patch must be a mapping"):
        state.retry([])


def test_returned_nested_rows_can_be_edited_independently():
    def gate(candidate):
        return {f"fact_types[0].rows[{i}]": "missing binding" for i, row in enumerate(candidate["fact_types"][0]["rows"])
                if not row}

    row = {"values": {"n": 7}}
    base = GrowthRowRepair({"fact_types": [{"id": "f", "rows": [{}, {}]}]}, gate)
    repaired = base.retry(dict.fromkeys(base.repair_request(), row))
    initial = GrowthRowRepair({"fact_types": [{"id": "f", "rows": [row, row]}]}, gate)
    for state in (initial, repaired):
        first, second = state.accepted_reply()["fact_types"][0]["rows"]
        first["values"]["n"] = 0
        assert second["values"]["n"] == 7
        assert state.accepted_reply()["fact_types"][0]["rows"] == [row, row]


def _measurement_model(amount_type="Number"):
    from gnd.documents import Model

    return Model(
        version=1,
        object_types=[
            {"id": "device", "kind": "value", "primitive": "String"},
            {"id": "length", "kind": "value", "primitive": amount_type},
        ],
        fact_types=[{
            "id": "reading", "roles": [
                {"role_name": "sensor", "object_type": "device"},
                {"role_name": "distance", "object_type": "length"},
            ],
        }],
    )


def test_model_repair_checks_units_and_canonical_id_on_every_attempt():
    from fractions import Fraction

    from gnd.growth_rows import SourceQuantity

    bindings = {
        "length": lambda *_: SourceQuantity(Fraction(3, 4), "m", "cm", Fraction(100)),
        "device": lambda *_: "rack|02",
    }
    valid = {"values": {"sensor": "rack|02", "distance": 75}}
    wrong = {"values": ["rack:02", 0.75]}
    reply = {"derived_fact_types": [{"id": "reading", "rows": [valid, wrong]}]}
    state = GrowthRowRepair.for_model(reply, lambda _: {}, _measurement_model(), bindings=bindings)
    slot = "derived_fact_types[0].rows[1]"
    assert set(state.repair_request()) == {slot}
    reason = state.repair_request()[slot]["reason"]
    assert "rack|02" in reason and "cm" in reason
    partial = state.retry({slot: {"values": ["rack|02", 0.75]}})
    assert "cm" in partial.repair_request()[slot]["reason"]
    assert partial.accepted_reply()["derived_fact_types"][0]["rows"] == [valid]
    with pytest.raises(ValueError, match="original fact"):
        partial.retry({slot: {"fact_type": "another", "row": valid}})
    fixed = partial.retry({slot: {"fact_type": "reading", "row": valid}})
    assert fixed.accepted_reply()["derived_fact_types"][0]["rows"] == [valid, valid]
    assert reply["derived_fact_types"][0]["rows"][1] == wrong


@pytest.mark.parametrize(("primitive", "bad", "good"), [
    ("Number", "4k", 4000), ("Integer", True, 0), ("Float", float("nan"), 1.2),
    ("Number", float("inf"), 10**500), ("Decimal", 1.25, "1.25"), ("Rational", "1/0", "1/4"),
])
def test_model_repair_uses_population_numeric_representation(primitive, bad, good):
    reply = {"fact_types": [
        {"id": "reading", "rows": [{"values": ["channel", bad]}, {"values": ["channel", good]}]},
        {"id": "new_fact", "rows": [{"values": ["unconstrained"]}]},
    ]}
    state = GrowthRowRepair.for_model(reply, lambda _: {}, _measurement_model(primitive))
    assert set(state.repair_request()) == {"fact_types[0].rows[0]"}
    accepted = state.accepted_reply()["fact_types"]
    assert accepted[0]["rows"] == [{"values": ["channel", good]}]
    assert accepted[1] == reply["fact_types"][1]


def test_model_repair_missing_evidence_and_host_drop_take_precedence():
    reply = {"fact_types": [{"id": "reading", "rows": [{"values": ["a", 1]}, {"values": ["b", 2]}]}]}
    def evidence(_, role, values, row):
        assert values[role] == "b"
    first, second = "fact_types[0].rows[0]", "fact_types[0].rows[1]"
    state = GrowthRowRepair.for_model(reply, lambda _: {first: "quote missing"}, _measurement_model(),
                                      bindings={"device": evidence})
    assert state.repair_request()[first]["reason"] == "quote missing"
    assert "lacks resolvable source evidence" in state.repair_request()[second]["reason"]


def test_model_repair_large_quantity_comparison_and_reason():
    from fractions import Fraction

    from gnd.growth_rows import SourceQuantity

    value = 10**4500
    contract = SourceQuantity(Fraction(value), "bytes", "bytes", Fraction(1))
    reply = {"fact_types": [{"id": "reading", "rows": [
        {"values": ["channel", value]}, {"values": ["channel", 0]},
    ]}]}
    state = GrowthRowRepair.for_model(reply, lambda _: {}, _measurement_model(),
                                      bindings={"length": lambda *_: contract})
    assert set(state.repair_request()) == {"fact_types[0].rows[1]"}
    assert "bytes" in state.repair_request()["fact_types[0].rows[1]"]["reason"]


@pytest.mark.parametrize("unit", ["   ", 7])
def test_source_quantity_requires_named_unit_strings(unit):
    from fractions import Fraction

    from gnd.growth_rows import SourceQuantity

    with pytest.raises(ValueError, match="named units"):
        SourceQuantity(Fraction(1), unit, "metres", Fraction(1))


def test_integer_referenced_identifier_rejects_boolean_and_repairs():
    from gnd.documents import Model

    model = Model(version=1, object_types=[
        {"id": "number", "kind": "value", "primitive": "Integer"},
        {"id": "sensor", "kind": "entity", "reference": {"mode": "popular", "value_type": "number"}},
    ], fact_types=[{"id": "online", "roles": [{"role_name": "s", "object_type": "sensor"}]}])
    reply = {"fact_types": [{"id": "online", "rows": [{"values": [True]}, {"values": [1]}]}]}
    state = GrowthRowRepair.for_model(reply, lambda _: {}, model, bindings={"sensor": lambda *_: 1})
    slot = "fact_types[0].rows[0]"
    assert set(state.repair_request()) == {slot}
    assert state.retry({slot: {"values": [1]}}).repair_request() == {}


def test_tagged_request_echo_cannot_change_fact_or_introduce_fields():
    slot = "fact_types[0].rows[0]"
    reply = {"fact_types": [{"id": "original", "rows": [{"needs_fix": True}]}]}
    def gate(candidate):
        return {slot: "repair"} if candidate["fact_types"][0]["rows"][0].get("needs_fix") else {}
    state = GrowthRowRepair(reply, gate)
    tagged = {**state.repair_request()[slot], "row": {"values": [42]}}
    with pytest.raises(ValueError, match="original fact"):
        state.retry({slot: {**tagged, "fact_type": "another"}})
    with pytest.raises(ValueError, match="unexpected fields"):
        state.retry({slot: {**tagged, "typo": 1}})
    fixed = state.retry({slot: tagged})
    assert fixed.accepted_reply()["fact_types"][0]["rows"] == [{"values": [42]}]


@pytest.mark.parametrize(("primitive", "stored", "key"), [("Decimal", "2.00", "2.0"), ("Rational", "4/2", "2/1")])
def test_numeric_identifiers_use_the_declared_numeric_identity(primitive, stored, key):
    reply = {"fact_types": [{"id": "reading", "rows": [{"values": ["channel", stored]}]}]}
    result = GrowthRowRepair.for_model(reply, lambda _: {}, _measurement_model(primitive),
                                       bindings={"length": lambda *_: key})
    assert result.repair_request() == {}


@pytest.mark.parametrize(("primitive","value","issue"), [
    ("Number", 100/3600, None), ("Float", 100/3600, None),
    ("Float", 0.0278, "convert"), ("Decimal", "0.027777777777777778", "exactly"),
    ("Integer", 0, "fractional"), ("Rational", "1/36", None),
])
def test_unit_conversion_uses_target_precision(primitive, value, issue):
    from fractions import Fraction

    from gnd.growth_rows import SourceQuantity

    reply = {"fact_types": [{"id": "reading", "rows": [{"values": ["channel", value]}]}]}
    s = GrowthRowRepair.for_model(reply, lambda _: {}, _measurement_model(primitive),
                                  bindings={"length": lambda *_: SourceQuantity(Fraction(100),"s","h",Fraction(1,3600))})
    if issue is None:
        assert not s.repair_request()
    else:
        assert issue in s.repair_request()["fact_types[0].rows[0]"]["reason"]


@pytest.mark.parametrize("partial", [{"fact_type":"another","values":[1]}, {"row":{"values":[1]},"reason":"x"}])
def test_partial_tag_cannot_fall_through_to_plain_gate(partial):
    slot = "fact_types[0].rows[0]"
    r = {"fact_types": [{"id": "reading", "rows": [{"missing": True}]}]}
    def gate(candidate):
        return {slot:"repair"} if candidate["fact_types"][0]["rows"][0].get("missing") else {}
    with pytest.raises(ValueError, match="both fact_type and row"):
        GrowthRowRepair(r, gate).retry({slot: partial})


def test_appended_row_repairs_keep_the_target_and_other_observations():
    good = {"fact_type": "reading", "values": {"sensor": "A", "distance": 5}, "quote": "A 5"}
    bad = {"fact_type": "reading", "values": {"sensor": "B", "distance": "7"}, "quote": "B 7"}
    reply = {"appended_rows": [bad, good]}
    state = GrowthRowRepair.for_model(reply, lambda _: {}, _measurement_model("Integer"))
    assert state.accepted_reply() == {"appended_rows": [good]}
    patch = state.repair_request()
    assert list(patch) == ["appended_rows[0]"]
    assert patch["appended_rows[0]"]["fact_type"] == "reading"
    patch["appended_rows[0]"]["row"]["values"]["distance"] = 7
    fixed = state.retry(patch).accepted_reply()
    assert fixed["appended_rows"] == [dict(bad, values={"sensor": "B", "distance": 7}), good]
