"""Publication decisions for candidate merged domains, through the public driver."""

import hashlib
import json

import pytest
from test_consolidation_publication import FIXTURE, approve_and_publish, driver, json_file, scenario


def ranking(
    tmp_path,
    capsys,
    configure,
    *,
    pinned=False,
    scalar=True,
    lift=False,
    third_player=None,
    seed_document=None,
):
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
                json.dumps(
                    seed_document
                    or {"version": 1, "object_types": doc["object_types"], "fact_types": []}
                )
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
    additional = []
    if third_player:
        third = tmp_path / "T.json"
        doc["model_id"] = "T"
        doc["object_types"] = [{"id": "other", "kind": "value", "primitive": "String"}]
        doc["fact_types"] = [
            {
                "id": "listed",
                "reading": "{" + third_player.title() + "} is listed",
                "roles": [{"role_name": "item", "object_type": third_player}],
                "sample_population": [{"item": "T"}],
            }
        ]
        third.write_text(json.dumps(doc))
        additional.append(third)
    args, choices, members = scenario(
        tmp_path, capsys, "scoped-constraints", use_inputs=paths, additional_roots=additional
    )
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
def test_mapping_into_source_scalar_refuses_unapproved_widening(tmp_path, capsys, family):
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


@pytest.mark.parametrize("all_empty", [False, True])
@pytest.mark.parametrize("modality,expected", [("alethic", "fail"), ("deontic", "warning")])
def test_disjunctive_trial_includes_known_empty_role(
    tmp_path, capsys, modality, expected, all_empty
):
    def configure(label, doc, fact):
        del fact["constraints"]
        if all_empty:
            for role, name in zip(fact["roles"], ["left", "right"], strict=True):
                role["role_name"] = name
            fact["reading"] = "{Code:left} precedes {Code:right}"
            fact["sample_population"] = [] if label == "R" else [{"left": "S", "right": "S"}]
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
                            {"fact_type": fact["id"], "role": fact["roles"][0]["role_name"]},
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


def test_omitted_source_relation_keeps_coverage_unknown(tmp_path, capsys):
    def configure(label, doc, fact):
        del fact["constraints"]
        if label == "S":
            fact["sample_population"] = [{"winner": "S", "opponent": "Sb"}]
            doc["fact_types"].append(
                {
                    "id": "extra",
                    "reading": "{Code:x} qualifies",
                    "roles": [{"role_name": "x", "object_type": "code"}],
                }
            )
            doc["constraints"] = [
                source_rule(
                    type="mandatory-disjunctive",
                    role_refs=[
                        {"fact_type": fact["id"], "role": "winner"},
                        {"fact_type": "extra", "role": "x"},
                    ],
                )
            ]

    args = ranking(tmp_path, capsys, configure)
    dest = tmp_path / "out"
    out = approve_and_publish(capsys, args, dest, tmp_path)
    (result,) = out["effects"]["constraints"]
    assert result["verdict"] == "vacuous" and "coverage" in result["message"].lower()
    model = json_file(dest / "model.orm.json")
    extra = next(f["id"] for f in model["fact_types"] if f["reading"].endswith(" qualifies"))
    assert extra not in json_file(dest / "population.json")["population"]["covers"]


@pytest.mark.parametrize("third_player", ["other", "code"])
def test_mandatory_lift_has_only_the_signed_source_domains(tmp_path, capsys, third_player):
    def configure(label, doc, fact):
        fact["constraints"] = [source_rule(type="mandatory", role="winner")]

    args = ranking(tmp_path, capsys, configure, pinned=True, lift=True, third_player=third_player)
    dest = tmp_path / "out"
    if third_player == "other":
        approve_and_publish(capsys, args, dest, tmp_path)
    else:
        (trial,) = refusal(capsys, args, dest)["widenings"]
        assert trial["shared_players"] == ["code"] and trial["verdict"] == "fail"


@pytest.mark.parametrize("declared_empty", [True, False])
def test_one_sided_lift_distinguishes_empty_from_unreported(tmp_path, capsys, declared_empty):
    def configure(label, doc, fact):
        fact["reading"] = "{Method:left} precedes {Method:right}"
        for role, name in zip(fact["roles"], ("left", "right"), strict=True):
            role["role_name"] = name
        if label == "R":
            fact["sample_population"] = [{"left": "A", "right": "B"}]
        elif declared_empty:
            fact["sample_population"] = []
        else:
            del fact["sample_population"]

    args = ranking(tmp_path, capsys, configure, scalar=False, lift=True)
    dest = tmp_path / "out"
    if declared_empty:
        preview = approve_and_publish(capsys, args, dest, tmp_path)
        (trial,) = [v for v in preview["effects"]["constraints"] if "reviewed_lift" in v]
        assert trial["verdict"] == "pass"
    else:
        (trial,) = refusal(capsys, args, dest)["widenings"]
        assert trial["verdict"] == "unchecked" and len(trial["uncovered_sources"]) == 1


@pytest.mark.parametrize("inline", [True, False], ids=["inline", "top-level"])
@pytest.mark.parametrize("modality,expected", [("alethic", "pass"), ("deontic", "warning")])
@pytest.mark.parametrize("introduce_type", [True, False], ids=["widened", "original-domain"])
def test_seed_rule_has_one_trial_only_when_mapping_changes_domain(
    tmp_path, capsys, inline, modality, expected, introduce_type
):
    code = {"id": "code", "name": "Code", "kind": "value", "primitive": "String"}
    catalog = {
        "id": "catalog",
        "reading": "{Code:code} is catalogued",
        "roles": [{"role_name": "code", "object_type": "code"}],
        "sample_population": [{"code": "R"}],
    }
    seed = {"version": 1, "object_types": [code], "fact_types": [catalog]}
    if modality == "alethic":
        catalog["sample_population"].append({"code": "S"})
    if inline:
        catalog["constraints"] = [
            {**source_rule(type="mandatory", role="code"), "modality": modality}
        ]
    else:
        seed["fact_types"].append(
            {
                "id": "tagged",
                "reading": "{Code:code} is tagged",
                "roles": catalog["roles"],
                "sample_population": [],
            }
        )
        seed["constraints"] = [
            {
                **source_rule(
                    type="mandatory-disjunctive",
                    role_refs=[{"fact_type": f, "role": "code"} for f in ("catalog", "tagged")],
                ),
                "modality": modality,
            }
        ]

    def configure(label, doc, fact):
        del fact["constraints"]
        if label == "S" and introduce_type:
            doc["object_types"] = [{**code, "name": "Local", "id": "local"}]
            fact["reading"] = "{Local:winner} precedes {Local:opponent}"
            for role in fact["roles"]:
                role["object_type"] = "local"

    args = ranking(tmp_path, capsys, configure, pinned=True, seed_document=seed)
    dest = tmp_path / "out"
    if introduce_type:
        (trial,) = refusal(capsys, args, dest)["widenings"]
        assert (
            trial["source_seed"]
            == hashlib.sha256((tmp_path / "seed.json").read_bytes()).hexdigest()
        )
        assert trial["contributing_roots"] == [
            hashlib.sha256((tmp_path / "S.json").read_bytes()).hexdigest()
        ]
        assert trial["shared_players"] == ["code"] and trial["verdict"] == expected
    else:
        preview = approve_and_publish(capsys, args, dest, tmp_path)
        (result,) = preview["effects"]["constraints"]
        assert result["verdict"] == expected
        assert not json_file(dest / "model.orm.json").get("constraints")
        if not inline:
            origins = json_file(dest / "constraint-origins.json")
            assert len(origins) == 2 and all("retained_include" in row for row in origins)


@pytest.mark.parametrize("declares_empty", [False, True])
@pytest.mark.parametrize("shares_qualifier", [True, False])
def test_partial_mapping_retains_observations_and_truthful_coverage(
    tmp_path, capsys, declares_empty, shares_qualifier
):
    def configure(label, doc, fact):
        del fact["constraints"]
        qualifier = "metric" if label == "S" or shares_qualifier else "benchmark"
        fact["reading"] = "{Method:left} precedes {Method:right} by {Code:" + qualifier + "}"
        for role, key in zip(fact["roles"], ("left", "right"), strict=True):
            role["role_name"] = key
        fact["roles"].append({"role_name": qualifier, "object_type": "code"})
        if label == "S":
            fact["sample_population"] = [{"left": "A", "right": "B", "metric": "score"}]
        elif declares_empty:
            fact["sample_population"] = []
        else:
            del fact["sample_population"]

    args = ranking(tmp_path, capsys, configure, scalar=False)
    dest = tmp_path / "out"
    out = approve_and_publish(capsys, args, dest, tmp_path)
    (mapping,) = json_file(dest / "mappings.json")
    population = json_file(dest / "population.json")
    metric = mapping["qualifier_facts"]["metric"]
    for relation in (mapping["target"], metric):
        assert len(population["facts"][relation]) == 1
        assert (relation in population["population"]["covers"]) == (
            declares_empty or (relation == metric and not shares_qualifier)
        )
    assert json.loads(out["contents"]["population.json"]["utf8"]) == population


def test_unreported_required_fact_cannot_supply_a_failure_witness(tmp_path, capsys):
    def configure(label, doc, fact):
        fact["reading"] = "{Code:left} precedes {Code:right}"
        for role, key in zip(fact["roles"], ("left", "right"), strict=True):
            role["role_name"] = key
        fact["constraints"] = [source_rule(type="mandatory", role="left")]
        if label == "R":
            fact["sample_population"] = [{"left": "R", "right": "R"}]
        else:
            del fact["sample_population"]
            doc["fact_types"].append(
                {
                    "id": "extra",
                    "reading": "{Code:x} qualifies",
                    "roles": [{"role_name": "x", "object_type": "code"}],
                    "sample_population": [{"x": "S2"}],
                }
            )

    args = ranking(tmp_path, capsys, configure, pinned=True, lift=True)
    detail = refusal(capsys, args, tmp_path / "out")
    (trial,) = detail["widenings"]
    assert trial["verdict"] == "unchecked" and len(trial["uncovered_sources"]) == 1
    assert all(v["verdict"] == "unchecked" and not v["offending_facts"] for v in detail["failures"])


def test_seed_scope_trials_follow_induced_entity_subtypes(tmp_path, capsys):
    base = json_file(FIXTURE.parents[1] / "CC3/scoped-constraints/R.json")
    seed = {
        "version": 1,
        "object_types": base["object_types"],
        "fact_types": [
            {
                "id": "catalog",
                "reading": "{Method:item} is catalogued",
                "roles": [{"role_name": "item", "object_type": "method"}],
                "sample_population": [],
                "constraints": [source_rule(type="mandatory", role="item")],
            }
        ],
    }

    def configure(label, doc, fact):
        del fact["constraints"]
        if label == "S":
            doc["object_types"] = [
                {
                    "id": "entrant",
                    "name": "Entrant",
                    "kind": "entity",
                    "reference": {"mode": "popular", "value_type": "code"},
                }
            ]
            fact["reading"] = "{Entrant:winner} precedes {Entrant:opponent}"
            for role in fact["roles"]:
                role["object_type"] = "entrant"

    args = ranking(tmp_path, capsys, configure, pinned=True, scalar=False, seed_document=seed)
    (trial,) = refusal(capsys, args, tmp_path / "out")["widenings"]
    assert trial["shared_players"] == ["method"]
    assert trial["contributing_roots"] == [
        hashlib.sha256((tmp_path / "S.json").read_bytes()).hexdigest()
    ]
    assert trial["verdict"] == "fail"


def test_seed_rule_checks_a_separately_owned_reference_population(tmp_path, capsys):
    seed = {
        "version": 1,
        "object_types": [{"id": "code", "name": "Code", "kind": "value", "primitive": "String"}],
        "fact_types": [
            {
                "id": "catalog",
                "reading": "{Code:item} is catalogued",
                "roles": [{"role_name": "item", "object_type": "code"}],
            }
        ],
        "constraints": [
            source_rule(
                type="value",
                object_type="code",
                role_ref={"fact_type": "catalog", "role": "item"},
                allowed=["valid"],
            )
        ],
    }

    def configure(label, doc, fact):
        del fact["constraints"]
        if label == "S":
            path = tmp_path / "catalog.json"
            path.write_text(
                json.dumps(
                    {
                        "population": {
                            "model": "S.json",
                            "model_id": doc["model_id"],
                            "source": "fixture",
                            "covers": ["catalog"],
                        },
                        "facts": {"catalog": [{"item": "invalid"}]},
                    }
                )
            )
            doc["reference_populations"] = [
                {
                    "id": "fixed",
                    "path": path.name,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "fact_types": ["catalog"],
                }
            ]

    args = ranking(tmp_path, capsys, configure, pinned=True, seed_document=seed)
    error = driver(capsys, *args, "--destination", tmp_path / "out", "--preview", expected=3)
    assert "invalid" in error and '"verdict":"fail"' in error
