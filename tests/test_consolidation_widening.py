"""Publication decisions for candidate merged domains, through the public driver."""

import hashlib
import json

import pytest
from test_consolidation_publication import FIXTURE, approve_and_publish, driver, json_file, scenario


def ranking(tmp_path, capsys, configure, *, pinned=False, scalar=True, lift=False):
    base = FIXTURE.parents[1] / "CC3/scoped-constraints"
    paths = []
    for label in ("R", "S"):
        doc = json_file(base / (label + ".json"))
        fact = doc["fact_types"][0]
        if scalar:
            doc["object_types"] = [doc["object_types"][0]]
            fact["reading"] = "{Code:winner} comes before {Code:opponent}"
            for role in fact["roles"]:
                role["object_type"] = "code"
        if pinned:
            seed = tmp_path / "seed.json"
            seed.write_text(
                json.dumps({"version": 1, "object_types": doc["object_types"], "fact_types": []})
            )
            doc.update(
                version=5,
                object_types=[],
                includes=[
                    {
                        "id": "seed",
                        "path": seed.name,
                        "sha256": hashlib.sha256(seed.read_bytes()).hexdigest(),
                    }
                ],
            )
        fact["sample_population"] = [{"winner": label, "opponent": label}]
        configure(label, doc, fact)
        path = tmp_path / (label + ".json")
        path.write_text(json.dumps(doc))
        paths.append(path)
    args, choices, members = scenario(tmp_path, capsys, "scoped-constraints", use_inputs=paths)
    choices["identity_pairs"] = []
    if lift:
        choices["lift_constraints"] = [
            {
                "target": "ranking",
                "sources": [{"fact": m["fact"], "constraint_index": 0} for m in members],
                "rationale": "Apply the shared rule to the combined ranking.",
            }
        ]
    file = tmp_path / "pub-choices.json"
    file.write_text(json.dumps(choices))
    return [*args, "--publication-choices", file]


def refusal(capsys, args, destination):
    msg = driver(capsys, *args, "--destination", destination, "--preview", expected=3)
    assert not destination.exists() and "merged-population trials: " in msg, msg
    return json.loads(msg.partition("merged-population trials: ")[2])


def source_rule(**fields):
    return dict(
        source="explicit",
        status="confirmed",
        modality="alethic",
        provenance={"user_quote": "The source requires this role."},
        **fields,
    )


@pytest.mark.parametrize("family", ["mandatory", "value"])
def test_mapping_into_source_scalar_requires_scope_approval(tmp_path, capsys, family):
    def configure(label, doc, fact):
        del fact["constraints"]
        if label == "R":
            if family == "mandatory":
                fact["constraints"] = [
                    {**source_rule(type=family, role="winner"), "modality": "deontic"}
                ]
            else:
                doc["constraints"] = [
                    {
                        **source_rule(type=family, object_type="code", allowed=["R"]),
                        "modality": "deontic",
                    }
                ]

    args = ranking(tmp_path, capsys, configure)
    (trial,) = refusal(capsys, args, tmp_path / "out")["widenings"]
    assert (
        trial["verdict"] == "warning"
        and "S" in trial["offending_facts"]
        and trial["shared_players"]
    )


def test_value_on_source_role_allows_other_source_values(tmp_path, capsys):
    def configure(label, doc, fact):
        del fact["constraints"]
        if label == "R":
            doc["constraints"] = [
                source_rule(
                    type="value",
                    object_type="code",
                    role_ref={"fact_type": fact["id"], "role": "winner"},
                    allowed=["R"],
                )
            ]

    args = ranking(tmp_path, capsys, configure, pinned=True)
    preview = approve_and_publish(capsys, args, tmp_path / "out", tmp_path)
    (result,) = preview["effects"]["constraints"]
    assert result["verdict"] == "pass"


@pytest.mark.parametrize("modality,expected", [("alethic", "fail"), ("deontic", "warning")])
def test_disjunctive_trial_includes_known_empty_role(tmp_path, capsys, modality, expected):
    def configure(label, doc, fact):
        del fact["constraints"]
        if label == "R":
            doc["fact_types"].append(
                {
                    "id": "extra",
                    "reading": "{Code:x} qualifies",
                    "roles": [{"role_name": "x", "object_type": "code"}],
                    "sample_population": [],
                }
            )
            doc["constraints"] = [
                {
                    **source_rule(
                        type="mandatory-disjunctive",
                        role_refs=[
                            {"fact_type": fact["id"], "role": "winner"},
                            {"fact_type": "extra", "role": "x"},
                        ],
                    ),
                    "modality": modality,
                }
            ]

    args = ranking(tmp_path, capsys, configure, pinned=True)
    (trial,) = refusal(capsys, args, tmp_path / "out")["widenings"]
    assert trial["verdict"] == expected and "S" in trial["offending_facts"]


@pytest.mark.parametrize("violates_local", [False, True])
def test_reviewed_mandatory_lift_preserves_source_obligations(tmp_path, capsys, violates_local):
    def configure(label, doc, fact):
        fact["constraints"] = [source_rule(type="mandatory", role="winner")]
        if violates_local and label == "R":
            # S supplies the missing winner on the merged relation, but R still owes it.
            fact["sample_population"][0]["opponent"] = "S"

    args = ranking(tmp_path, capsys, configure, pinned=True, lift=True)
    dest = tmp_path / "out"
    if violates_local:
        detail = refusal(capsys, args, dest)
        assert detail["widenings"][0]["verdict"] == "pass"
        assert any(v["constraint_type"] == "subset" for v in detail["failures"])
    else:
        out = approve_and_publish(capsys, args, dest, tmp_path)
        trials = [v for v in out["effects"]["constraints"] if "reviewed_lift" in v]
        assert len(trials) == 1 and trials[0]["verdict"] == "pass"
        assert json_file(dest / "constraints.json") == out["effects"]["constraints"]


def test_vacuous_lift_refuses_publication(tmp_path, capsys):
    def configure(label, doc, fact):
        fact["reading"] = "{Method:left} precedes {Method:right}"
        for role, key in zip(fact["roles"], ("left", "right"), strict=True):
            role["role_name"] = key
        fact["sample_population"] = []

    args = ranking(tmp_path, capsys, configure, scalar=False, lift=True)
    (trial,) = refusal(capsys, args, tmp_path / "out")["widenings"]
    assert trial["verdict"] == "vacuous" and trial["reviewed_lift"]


def test_reviewed_reflexivity_preserves_first_role_domain(tmp_path, capsys):
    def configure(label, doc, fact):
        fact["constraints"][0]["variant"] = "reflexive"
        fact["sample_population"] = [
            {"winner": label, "opponent": label},
            {"winner": label, "opponent": label + "b"},
        ]

    args = ranking(tmp_path, capsys, configure, scalar=False, lift=True)
    preview = approve_and_publish(capsys, args, tmp_path / "out", tmp_path)
    (trial,) = [v for v in preview["effects"]["constraints"] if "reviewed_lift" in v]
    assert trial["verdict"] == "pass"


@pytest.mark.parametrize("outcome", ["absent", "unchecked"])
def test_lift_requires_an_actual_decisive_checker_result(tmp_path, capsys, monkeypatch, outcome):
    from gnd.evolve import publication_checks

    def configure(label, doc, fact):
        fact["constraints"][0]["modality"] = "deontic"
        fact["sample_population"] = [{"winner": label, "opponent": label + "b"}]

    args = ranking(tmp_path, capsys, configure, scalar=False, lift=True)
    dest = tmp_path / "out"
    preview = driver(capsys, *args, "--destination", dest, "--preview")
    (lifted,) = (v for v in preview["effects"]["constraints"] if "reviewed_lift" in v)
    assert lifted["verdict"] == "pass"
    check = publication_checks.check

    def partial_report(*args, **kwargs):
        report = check(*args, **kwargs)
        verdicts = []
        for v in report.verdicts:
            if v.constraint_ref != lifted["constraint_ref"]:
                verdicts.append(v)
            elif outcome == "unchecked":
                verdicts.append(v.model_copy(update={"verdict": "unchecked"}))
        return report.model_copy(update={"verdicts": verdicts})

    monkeypatch.setattr(publication_checks, "check", partial_report)
    (trial,) = refusal(capsys, args, dest)["widenings"]
    assert trial["verdict"] == "unchecked" and trial["reviewed_lift"]
