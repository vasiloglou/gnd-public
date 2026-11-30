"""All inputs in these tests are development examples, including the registry draws."""
import copy
import json
import sqlite3
from collections import Counter

import pytest

import release_gate as gate
from numeric_certificate import reference


def numeric_example():
    facts = {"l": [{"k": 10, "y": 2}, {"k": 11, "y": 3}, {"k": 12, "y": 7}],
             "r": [{"k": 12, "x": 8}, {"k": 10, "x": 2}, {"k": 11, "x": 4}]}
    replay = copy.deepcopy(facts)
    replay["l"].append({"k": 13, "y": 1})
    replay["r"].append({"k": 13, "x": 1})
    high = copy.deepcopy(replay)
    high["l"][0]["y"] += 1
    return reference(facts, {"valid": replay, "low": replay, "high": high}, None, ("l", "k", "y", "r", "k", ["x"]), fact_order=["l", "r"])


def test_reference_pairs_by_key_and_replays_direct_on_no_fit():
    cert = numeric_example()
    assert cert["discovery"]["status"] == "no-fit"
    assert cert["discovery"]["direct"] == [[0, "<="]]
    assert cert["discovery"]["references"] == [["ft0#0", "ft1#1"], ["ft0#1", "ft1#2"], ["ft0#2", "ft1#0"]]
    assert cert["replay"]["checks"][-1]["offending_keys"] == [10]


def test_design():
    assert Counter(gate.roster().values()) == {"numeric": 212, "feature": 10, "refusal": 4}


def draw(path, identities):
    certs = {}
    control = numeric_example()

    def generate(case, kind, a, b):
        cert = control
        if kind == "refusal":
            cert = {"discovery": {"status": "refused", "reason": case.removeprefix("refusal-"), "rules": []},
                    "replay": {"checks": []}}
        elif kind == "feature":
            cert = {"discovery": {"case": case, "outcomes": {"demo": True}},
                    "replay": {"case": case, "outcomes": {"demo": True}}}
        certs[case] = cert
        return {"certificate": gate.digest(cert), "input": gate.digest(a), "replay": gate.digest(b)}

    freeze = gate.freeze(path, identities)
    packet = gate.draw(path, freeze, generate)
    receipt = {"decision": "approved", "manifest_sha256": gate.digest(packet),
               "registry": packet["registry"], "owner_record": "development-only fake approval"}
    (path.parent / "approvals" / (gate.digest(packet) + ".json")).write_text(json.dumps(receipt))
    return packet, certs


@pytest.fixture
def setup(tmp_path):
    path = tmp_path / "development.sqlite"
    approvals = tmp_path / "approvals"
    approvals.mkdir()
    gate.initialize(path, approvals=approvals, exposed_seeds=[1], exposed_inputs=[gate.digest(1)])
    identities = {k: gate.digest(k) for k in gate.IDENTITIES}
    return path, identities


def collect(path, packet, lane, certs, edit=None):
    key = gate.digest(packet)
    for case, row in packet["cases"].items():
        for stage, field in (("discovery", "input"), ("replay", "replay")):
            record = {"supervisor": "normal", "exit": 0, "input": row[field],
                      "semantic": copy.deepcopy(certs[case][stage])}
            if edit:
                edit(case, stage, record)
            gate.observe(path, key, lane, case, stage, record)


def test_order_signature_freeze_and_single_use(setup):
    path, identities = setup
    with pytest.raises(ValueError, match="missing freeze"):
        gate.draw(path, "premature", lambda *args: pytest.fail("drew before freeze"))
    packet, certs = draw(path, identities)
    key = gate.digest(packet)
    for sign, installed in (("r5", identities), (key, dict(identities, distribution=gate.digest("other")))):
        with pytest.raises(ValueError):
            gate.reserve(path, packet, installed=installed, signed_digest=sign)
    gate.reserve(path, packet, installed=identities, signed_digest=key)
    with pytest.raises(ValueError, match="already reserved"):
        gate.reserve(path, packet, installed=identities, signed_digest=key)
    with pytest.raises(ValueError, match="before replay"):
        gate.observe(path, key, "NJ3", next(iter(certs)), "replay", {})
    with pytest.raises(ValueError, match="NJ3 unsealed"):
        gate.observe(path, key, "NJ4", next(iter(certs)), "discovery", {})
    with pytest.raises(ValueError, match="outstanding"):
        gate.freeze(path, identities)
    gate.seal(path, key, "NJ3", {}, installed=identities)
    with pytest.raises(sqlite3.IntegrityError):
        gate.draw(path, gate.freeze(path, identities), lambda *args: {
            "input": gate.digest(1), "replay": gate.digest(9), "certificate": gate.digest(8)})


def test_sticky_mismatch_audit_and_missing_evidence(setup):
    path, identities = setup
    packet, certs = draw(path, identities)
    key = gate.reserve(path, packet, signed_digest=gate.digest(packet), installed=identities)
    wrong, capped, stale, incomplete = list(certs)[:4]

    def damage(case, stage, record):
        if case == wrong and stage == "replay":
            record["semantic"]["checks"][-1]["offending_keys"] = [11]
        if case == capped:
            record["supervisor"] = "timeout"
        if case == stale:
            record["input"] = "stale"
        if case == incomplete and stage == "discovery":
            record["semantic"] = {"status": "incomplete"}
        if case.startswith("refusal-") and stage == "discovery":
            record["semantic"]["rules"] = ["unwanted"]

    collect(path, packet, "NJ3", certs, damage)
    grade = gate.seal(path, key, "NJ3", certs, installed=identities)
    assert grade["decision"] == "fail" and wrong + "/replay/checks" in grade["fail"]
    assert capped + "/discovery/completion" in grade["incomplete"]
    assert stale + "/discovery/evidence" in grade["incomplete"]
    assert incomplete + "/discovery/search" in grade["incomplete"]
    assert "refusal-constant-target/discovery/rules" in grade["fail"]
    assert gate.audit(path, key, "NJ3", certs, installed=identities) == grade
    with pytest.raises(ValueError, match="sealed"):
        gate.observe(path, key, "NJ3", wrong, "replay", {})
    rebuilt = dict(identities, distribution=gate.digest("rebuilt"))
    packet, certs = draw(path, rebuilt)
    key = gate.reserve(path, packet, installed=rebuilt, signed_digest=gate.digest(packet))
    collect(path, packet, "NJ3", certs)
    assert gate.seal(path, key, "NJ3", certs, installed=rebuilt)["decision"] == "fail"


def test_complete_lanes_and_same_case_installed_mismatch(setup):
    path, identities = setup
    packet, certs = draw(path, identities)
    key = gate.reserve(path, packet, installed=identities, signed_digest=gate.digest(packet))
    collect(path, packet, "NJ3", certs, lambda case, stage, row: row.update(elapsed=999))
    assert gate.seal(path, key, "NJ3", certs, installed=identities)["decision"] == "pass"
    wide = next(k for k in certs if k.startswith("wide-"))

    def missed_role(case, stage, row):
        if case == wide and stage == "discovery":
            row["semantic"]["coordinates"][1].pop()
    collect(path, packet, "NJ4", certs, missed_role)
    grade = gate.seal(path, key, "NJ4", certs, installed=identities)
    assert grade["fail"] == [wide + "/discovery/coordinates"]


def test_reserved_peer_cannot_be_cherry_picked_or_signed_by_caller(setup):
    path, identity = setup
    p1, _ = draw(path, identity)
    p2, _ = draw(path, identity)
    k1, k2 = gate.digest(p1), gate.digest(p2)
    approval = path.parent / "approvals" / (k1 + ".json")
    receipt = approval.read_bytes()
    approval.unlink()
    with pytest.raises(FileNotFoundError):
        gate.reserve(path, p1, signed_digest=k1, installed=identity)
    approval.write_bytes(receipt)
    gate.reserve(path, p1, signed_digest=k1, installed=identity)
    with pytest.raises(ValueError, match="outstanding"):
        gate.reserve(path, p2, signed_digest=k2, installed=identity)
    assert gate.seal(path, k1, "NJ3", {}, installed=identity)["decision"] == "incomplete"
    with pytest.raises(ValueError, match="new freeze"):
        gate.reserve(path, p2, signed_digest=k2, installed=identity)


def test_oracle_separates_selected_facts_from_replay_bindings():
    facts = {"l": [{"k": k, "y": k} for k in (1, 2, 3)],
             "r": [{"k": k, "x": k, "flag": False, "n": 0} for k in (1, 2, 3)]}
    facts["r"].extend([dict(facts["r"][0], n=1), dict(facts["r"][0])])
    args = ("l", "k", "y", "r", "k", ["x"])
    cert = reference(facts, {"valid": facts}, [1], args, fact_order=["other", "r", "l"], guards=["flag"])
    assert cert["discovery"]["support"] == 3 and cert["discovery"]["references"][0] == ["ft2#0", "ft1#0"]
    assert cert["replay"]["checks"][0]["binding_count"] == 4
    facts["r"][-1]["flag"] = True
    refused = reference(facts, {}, None, args, fact_order=["r", "l"], guards=["flag"])
    assert refused["discovery"]["reason"] == "conflicting-projection"


@pytest.mark.parametrize(("field", "value"), [
    ("status", "no-fit"), ("coefficients", [0, 1]), ("support", 1), ("direct", []), ("references", []),
    ("rules", []),
])
def test_complete_output_cannot_omit_or_change_a_required_answer(field, value):
    expected = {"status": "fit", "coefficients": [1, 0], "support": 4, "direct": [[0, "="]],
                "references": [["ft0#0", "ft1#0"]], "rules": [["=", [1, 0]]]}
    for actual in (dict(expected, **{field: value}), {k: v for k, v in expected.items() if k != field}):
        issues = {"fail": [], "incomplete": []}
        gate._compare("dev", "discovery", expected, {"input": "x", "supervisor": "normal", "exit": 0,
                      "semantic": actual}, "x", issues)
        assert issues == {"fail": ["dev/discovery/" + field], "incomplete": []}
