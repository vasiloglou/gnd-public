"""Replay the approved measurement signatures and verify their published source evidence."""

import hashlib
import json
from pathlib import Path

import pytest
from test_consolidation_publication import (
    approve_and_publish,
    assert_reviewed_files,
    json_file,
    publication_routes,
)
from test_cross_model_consolidation import FIXTURE, driver, finder, submit

from gnd.model import load_model
from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles

CASE = FIXTURE.parents[1] / "CC3/reviewed-measurements"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def test_reviewed_measurements_preserve_source_semantics_and_direct_provenance(tmp_path, capsys):
    inputs = [CASE / "A.json", CASE / "B.json"]
    labels = {sha(p.read_bytes()): p.stem for p in inputs}
    documents = {
        sha(p.with_suffix(".txt").read_bytes()): p.with_suffix(".txt").read_text() for p in inputs
    }
    options = [
        "--nominations",
        CASE / "nominations.json",
        "--mappings",
        CASE / "role-proposals.json",
        "--document",
        CASE / "A.txt",
        "--document",
        CASE / "B.txt",
    ]
    report = json.loads(finder(*inputs, *options).stdout)
    options.extend(["--review-dir", tmp_path / "review"])
    decisions = {}
    for group in report["groups"]:
        if group["signal"] not in ("nominated", "proposed-mapping"):
            continue
        offer = driver(capsys, *inputs, *options, "--group-id", group["group_id"])
        proposal = tmp_path / "decision.json"
        if group["signal"] == "nominated":
            submit(
                proposal, offer, "accept-correspondence", rationale=group["assessment"]["rationale"]
            )
        else:
            source_players = {
                s["fact"]: {r["source_role"]: r["player"] for r in s["role_mappings"]}
                for s in group["evidence"]["sources"]
            }
            if group["evidence"]["target"] == "measured_result":
                incomplete = {
                    fact: {k: v for k, v in roles.items() if k != "method"}
                    for fact, roles in source_players.items()
                }
                submit(
                    proposal,
                    offer,
                    "leave",
                    approved_source_players=incomplete,
                    rationale="Review each measurement signature.",
                )
                assert "bind every source fact, role and player" in driver(
                    capsys, *inputs, *options, "--decision", proposal, expected=3
                )
            submit(
                proposal,
                offer,
                "leave",
                approved_source_players=source_players,
                rationale="Approve each complete source signature, including its qualifiers.",
            )
        row = driver(capsys, *inputs, *options, "--decision", proposal)["decision"]
        decisions[row["id"]] = row
    choices = json_file(CASE / "choices.json")
    work, benchmark, percentage = choices["equivalent_types"]
    choices.update(version=3, equivalent_types=[
        {"members": work, "display_name": "Paper"}, {"members": benchmark}, {"members": percentage}
    ])
    choice_path = tmp_path / "reviewed-choices.json"
    choice_path.write_text(json.dumps(choices))
    options += ["--publication-choices", choice_path]
    reviewed_files = json_file(CASE / "publication-receipt.json")["files"]
    # These descriptions and their rendered views changed since the archived publication.
    reviewed_files.update(
        json_file(
            Path(__file__).parent
            / "fixtures/consolidation/reviewed-measurements-description-digests.json"
        )
    )
    route_inventories = []
    for i, route in enumerate(publication_routes(tmp_path, inputs)):
        out = tmp_path / str(i)
        preview = approve_and_publish(capsys, [*route, *options], out, tmp_path)
        assert_reviewed_files(preview, reviewed_files)
        route_inventories.append(preview["files"])
    assert all(files == route_inventories[0] for files in route_inventories)

    receipt = json_file(out / "receipt.json")
    assert set(receipt["approval"]["decisions"]) == set(decisions)
    (measurement,) = [
        r for r in decisions.values() if r["group"]["evidence"].get("target") == "measured_result"
    ]
    retained = json_file(out / "reviewed-proposal.json")["effects"]["retained_source_roles"]
    (approved,) = [r for r in retained if r["decision"] == measurement["id"]]
    assert (
        approved["approved_source_players"] == measurement["submission"]["approved_source_players"]
    )

    table = json_file(out / "origin-table.json")
    aliases = table["aliases"]
    schema = json_file(CASE / "expected-schema.json")
    index = ModelIndex.for_model(load_model(out / "model.orm.json"))
    source_aliases = {
        (labels[r["origin"]], r["local_id"]): r["alias"]
        for r in table["sources"]["declarations"]
        if r["origin"] in labels
    }
    for local, expected in schema["shared_values"].items():
        (shared,) = {aliases[source_aliases[label, local]] for label in labels.values()}
        obj = index.object_type(shared)
        assert (obj["name"], obj["primitive"]) == (expected["name"], expected["primitive"])
    for label, signature in schema["measurements"].items():
        fact_alias = source_aliases[label, "metric"]
        fact = index.fact_type(aliases[fact_alias])
        slots = {r["role_name"]: r["object_type"] for r in ordered_declared_roles(fact)}
        assert {
            role: index.object_type(type_id)["name"] for role, type_id in slots.items()
        } == signature
        assert {
            role: aliases[a] for role, a in approved["approved_source_players"][fact_alias].items()
        } == slots
    assert aliases[source_aliases["A", "metric"]] != aliases[source_aliases["B", "metric"]]

    observed = {}
    for occurrence in json_file(out / "occurrences.json"):
        label = labels[occurrence["origin"]]
        key = f"{label}/{occurrence['fact']}/{occurrence['row']}"
        span = occurrence["span"]
        excerpt = documents[span["document_sha256"]][span["start"] : span["end"]]
        assert sha(excerpt.encode()) == span["excerpt_sha256"]
        assert key not in observed
        values = {}
        for binding in occurrence["bindings"]:
            fact = index.fact_type(binding["target_fact"])
            row = binding["target_row"]
            assert {"row": row, "span": span} in fact["provenance"]["sample_spans"]
            values[binding["source_role"]] = fact["sample_population"][row][binding["target_role"]]
        if occurrence["fact"].startswith("declared_"):
            assert values["member"] in excerpt
            assert "achieves" not in excerpt
        observed[key] = {"span": span, "roles": values}
    expected = json_file(CASE / "expected-answers.json")
    assert observed == expected
    assert sum("/declared_" in key for key in observed) == schema["direct_memberships"]
    old = json_file(CASE.parent / "corrected-prose/expected-source-answers.json")
    assert len(old) == schema["core_observations"] and {k: observed[k] for k in old} == old
    (rule,) = index.fact_type(aliases[source_aliases["A", "logged"]])["constraints"]
    assert (
        rule["source"] == "imported"
        and rule["status"] == "proposed"
        and rule["modality"] == "deontic"
    )
    pr = rule["provenance"]
    (span,) = pr["spans"]
    assert (
        documents[span["document_sha256"]][span["start"] : span["end"]]
        == pr["anchor"]
        == schema["registered_note_rule"]["anchor"]
    )
    assert sha(Path(pr["artifact"]).read_bytes()) == pr["sha256"] == span["document_sha256"]


@pytest.mark.parametrize("mutate", ["mixed", "subtype"])
def test_value_nominations_require_homogeneous_equivalence(mutate, tmp_path):
    inputs = [CASE / "A.json", CASE / "B.json"]
    from jsonschema import Draft202012Validator

    from gnd.evolve.nominations import nomination_schema

    inventory = json.loads(finder(*inputs, "--inventory").stdout)
    validator = Draft202012Validator(nomination_schema(inventory))
    data = json_file(CASE / "nominations.json")
    assert validator.is_valid(data)
    group = data["groups"][-1]
    if mutate == "mixed":
        other = data["groups"][0]
        group["members"][0], group["evidence"][0] = other["members"][0], other["evidence"][0]
    else:
        group["relation"] = "subtype"
    data["groups"] = [group]
    assert not validator.is_valid(data)
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data))
    result = finder(
        *inputs, "--nominations", path, "--document", CASE / "A.txt", "--document", CASE / "B.txt"
    )
    assert result.returncode and b"eligible value equivalence" in result.stderr


def test_scalar_merger_rejects_different_representations():
    from gnd.evolve.consolidation_inputs import load_bundle
    from gnd.evolve.publication_model import Destination

    bundle = load_bundle([CASE / "A.json", CASE / "B.json"])
    members = [
        source.aliases[name]
        for source, name in zip(bundle.sources, ("percentage", "benchmark"), strict=True)
    ]
    with pytest.raises(ValueError, match="matching reference and declaration semantics"):
        Destination(bundle, {}, [{"members": members}])


def test_signature_approval_includes_a_role_missing_from_the_mapping(tmp_path, capsys):
    inputs = [CASE / "A.json", CASE / "B.json"]
    mapping = json_file(CASE / "role-proposals.json")
    (measure,) = [m for m in mapping["mappings"] if m["target"] == "measured_result"]
    mapping["mappings"] = [measure]
    (entry,) = [s for s in measure["sources"] if "setting" in s["roles"]]
    del entry["roles"]["setting"]
    del measure["players"]["setting"]
    path = tmp_path / "omitted.json"
    path.write_text(json.dumps(mapping))
    opts = [
        "--mappings",
        path,
        "--review-dir",
        tmp_path / "review",
        "--document",
        CASE / "A.txt",
        "--document",
        CASE / "B.txt",
    ]
    groups = json.loads(finder(*inputs, "--mappings", path).stdout)["groups"]
    (group,) = [g for g in groups if g["signal"] == "proposed-mapping"]
    offer = driver(capsys, *inputs, *opts, "--group-id", group["group_id"])
    signatures = {
        s["fact"]: {r["source_role"]: r["player"] for r in s["role_mappings"]}
        for s in group["evidence"]["sources"]
    }
    path = submit(
        tmp_path / "decision.json",
        offer,
        "leave",
        approved_source_players=signatures,
        rationale="Keep native signatures.",
    )
    assert "bind every source fact" in driver(
        capsys, *inputs, *opts, "--decision", path, expected=3
    )
