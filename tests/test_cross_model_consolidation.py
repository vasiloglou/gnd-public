"""Public consolidation routes against the independently frozen issue #365 sources."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from support.cli_runner import run_main

FIXTURE = (Path(__file__).resolve().parents[1] / ".gnd-planning/milestones"
           / "cross-model-consolidation/evidence/CC2/issue-365")


def finder(*args):
    return run_main(["consolidate", "candidates", *map(str, args)])


def roots():
    return FIXTURE / "A.json", FIXTURE / "B.json"


def test_all_routes_preserve_source_coordinates_and_role_bindings(tmp_path):
    a, b = roots()
    inline = tmp_path / "standalone.json"
    shutil.copyfile(FIXTURE / "union-inline.json", inline)
    reports = []
    for args in ((a, b), (b, a), (FIXTURE / "union-reference.json",), (inline,)):
        run = finder(*args, "--inventory")
        assert run.returncode == 0, run.stderr
        report = json.loads(run.stdout)
        assert report["preparation"].pop("transport_bytes") > 0
        reports.append(report)
    assert all(report == reports[0] for report in reports)
    report = reports[0]
    assert all(g["signal"] != "reading-substitution" for g in report["groups"])
    assert report["origin_table"] == json.loads((FIXTURE / "origin-table.json").read_bytes())
    assert [len(report["origin_table"][k]) for k in ("declarations", "roles", "occurrences")] == [21, 16, 7]
    group, = [g for g in report["groups"] if g["signal"] == "qualified-reading"]
    evidence = group["evidence"]
    assert evidence["document_count"] == 2
    assert [{b["role"] for b in slot["bindings"]} for slot in evidence["role_slots"]] == [
        {"winner"}, {"opponent"}, {"benchmark", "metric"}]
    assert evidence["role_slots"][0]["common_supertypes"] == evidence["role_slots"][1]["common_supertypes"]
    source_ids = {hashlib.sha256(p.read_bytes()).hexdigest(): p.stem for p in roots()}
    inventory = {(d["origin"], d["local_id"]): d["declaration"] for d in report["inventory"]}
    answers = {}
    for entry in report["origin_table"]["occurrences"]:
        origin, fact, row = entry["origin"], entry["fact"], entry["row"]
        answers[f"{source_ids[origin]}/{fact}/{row}"] = {
            "roles": inventory[origin, fact]["sample_population"][row], "span": entry["span"]}
    assert answers == json.loads((FIXTURE / "expected-source-answers.json").read_bytes())
    alpha, = [c for c in report["key_collisions"] if c["value"] == "Alpha"]
    assert len({r["root"] for r in alpha["witnesses"]}) == 2
    assert all(r["spans"] for r in alpha["witnesses"])


@pytest.mark.parametrize("change", ["swap", "omit", "duplicate", "pin", "base64", "version", "digest"])
def test_reject_corrupt_union_before_discovery(tmp_path, change):
    env = json.loads((FIXTURE / "union-inline.json").read_bytes())
    if change == "swap":
        rows = env["origin_table"]["roles"]
        rows[0]["role"], rows[1]["role"] = rows[1]["role"], rows[0]["role"]
    elif change == "omit":
        env["origin_table"]["occurrences"].pop()
    elif change == "duplicate":
        env["roots"].append(env["roots"][0])
    elif change == "pin":
        env["pins"].clear()
    elif change == "base64":
        env["roots"][0]["base64"] += "!"
    elif change == "version":
        env["version"] = True
    elif change == "digest":
        env["roots"][0]["sha256"] = "0" * 64
    path = tmp_path / "union.json"
    path.write_text(json.dumps(env))
    result = finder(path)
    assert result.returncode == 3, result.stderr
    assert result.stdout == b""


def test_missing_root_and_stale_nomination(tmp_path):
    a, b = roots()
    assert finder(a, tmp_path / "absent.json").returncode == 66
    for data in ({"version": 1, "groups": [], "model_sha256": "0" * 64},
                 {"version": 2, "groups": [], "subject": {}}):
        path = tmp_path / "nominations.json"
        path.write_text(json.dumps(data))
        result = finder(a, b, "--nominations", path)
        assert result.returncode == 3
        assert not result.stdout


def test_work_boundaries_are_independent_and_transport_invariant():
    a, b = roots()
    work = json.loads(finder(a, b).stdout)["work"]
    assert work["pairs"] and work["items"]
    for args in ((a, b), (FIXTURE / "union-inline.json",)):
        for delta_i, delta_p in ((0, 0), (1, 0), (0, 1)):
            run = finder(*args, "--max-items", work["items"] - delta_i, "--max-pairs", work["pairs"] - delta_p)
            assert run.returncode == (19 if delta_i or delta_p else 0)
            assert json.loads(run.stdout)["complete"] == (delta_i == delta_p == 0)


def driver(capsys, *args, expected=0):
    from gnd.evolve.consolidation import main

    code = main(list(map(str, args)))
    captured = capsys.readouterr()
    assert code == expected, captured.err
    return json.loads(captured.out) if captured.out else captured.err


def submit(path, proposal, action, **extra):
    data = {k: proposal[k] for k in ("head", "ledger", "subject")}
    if "group" in proposal:
        data.update({k: proposal["group"][k] for k in ("group_id", "evidence_sha256")})
    path.write_text(json.dumps({**data, "actor": "tester", "action": action, **extra}))
    return path


def test_review_directory_replays_once_across_all_forms(tmp_path, capsys):
    a, b = roots()
    args = ["--review-dir", tmp_path / "review"]
    before = {p: p.read_bytes() for p in (a, b, FIXTURE / "seed.json")}
    proposal = driver(capsys, a, b, *args)
    decision = submit(tmp_path / "choice.json", proposal, "leave")
    offer_id = proposal["group"]["group_id"]
    saved = driver(capsys, b, a, *args, "--decision", decision)
    assert saved["reason"] == "completed"
    for inputs in ((a, b), (b, a), (FIXTURE / "union-inline.json",), (FIXTURE / "union-reference.json",)):
        assert driver(capsys, *inputs, *args).get("group", {}).get("group_id") != offer_id
        replay = driver(capsys, *inputs, *args, "--decision", decision)
        assert replay["reason"] == "already-completed"
        assert replay["decision"]["id"] == saved["decision"]["id"]
    journal = json.loads((tmp_path / "review/consolidation-review.json").read_text())
    assert len(journal["decisions"]) == 1
    assert {p: p.read_bytes() for p in before} == before


def test_review_driver_refuses_missing_and_partial_inputs(tmp_path, capsys):
    a, b = roots()
    directory = tmp_path / "review"
    driver(capsys, a, tmp_path / "missing", "--review-dir", directory, expected=3)
    assert not directory.exists()
    result = driver(capsys, a, b, "--max-pairs", 0, "--review-dir", directory, expected=19)
    assert result["reason"] == "pairs-limit" and "group" not in result


def simple_sources(path):
    objects = [{"id": "name", "kind": "value", "primitive": "String"},
               {"id": "work", "kind": "entity", "reference": {"mode": "popular", "value_type": "name"}},
               {"id": "paper", "kind": "entity", "inherits_reference": True, "subtype_of": ["work"]}]
    facts = [{"id": "authored", "reading": "{Name} wrote {Work}", "roles": [
        {"role_name": "author", "object_type": "name"}, {"role_name": "work", "object_type": "work"}],
        "sample_population": [{"author": "N", "work": "essay"}, {"author": "N", "work": "book"}]},
        {"id": "typed", "reading": "{Paper} was selected", "roles": [{"role_name": "paper", "object_type": "paper"}],
         "sample_population": [{"paper": "essay"}]}]
    paths = [path / n for n in ("one.json", "two.json")]
    for i, p in enumerate(paths):
        p.write_text(json.dumps({"version": 1, "model_id": f"source-{i}", "object_types": objects, "fact_types": facts}))
    return paths


def make_mapping(path, inputs, *, restriction=None):
    report = json.loads(finder(*inputs, "--inventory").stdout)
    by_root = {}
    for d in report["origin_table"]["declarations"]:
        by_root.setdefault(d["origin"], {})[d["local_id"]] = d["alias"]
    sources = []
    for i, (_, vocab) in enumerate(sorted(by_root.items())):
        roles = {key: {"disposition": "role", "target": key} for key in ("author", "work")}
        source = {"fact": vocab["authored"], "roles": roles}
        if restriction and i == 0:
            source["restriction"] = {"role": "work", "subtype": vocab.get(restriction, restriction)}
        sources.append(source)
    mapping = {"target": "authorship", "rationale": "Both report authorship.", "sources": sources,
               "players": {"author": "person", "work": "written work"}}
    path.write_text(json.dumps({"version": 2, "subject": report["subject"], "mappings": [mapping]}))
    return path


@pytest.mark.parametrize(("restriction", "eligible"), [("paper", 1), ("missing", 0), (None, 2)])
def test_role_restrictions_and_preserved_rows(tmp_path, restriction, eligible):
    inputs = simple_sources(tmp_path)
    path = make_mapping(tmp_path / "map.json", inputs, restriction=restriction)
    run = finder(*inputs, "--mappings", path)
    assert run.returncode == 0, run.stderr
    group, = [g for g in json.loads(run.stdout)["groups"] if g["signal"] == "proposed-mapping"]
    preview = group["evidence"]
    assert len(preview["carried_facts"]) == 2
    source = next((s for s in preview["sources"] if s["restriction"]), preview["sources"][0])
    assert len(source["selected_rows"]) == eligible
    assert sorted(source["selected_rows"] + source["residual_rows"]) == [0, 1]
    assert (source["scope_status"] == "unresolved") == (restriction == "missing")


def test_named_inverse_template_preserves_non_reversed_ternary_slots(tmp_path):
    inputs = simple_sources(tmp_path)
    for i, p in enumerate(inputs):
        doc = json.loads(p.read_bytes())
        roles = [{"role_name": n, "object_type": "name"} for n in ("winner", "other", "event")]
        fact = {"id": "contest", "roles": roles, "reading": "{Name} beats {Name} at {Name}"}
        if i:
            fact["roles"] = [roles[1], roles[2], roles[0]]
            fact["reading"] = "{Name} entered {Name} against {Name}"
            fact["inverse_reading"] = "{Name:winner} beats {Name:other} at {Name:event}"
        doc["fact_types"] = [fact]
        p.write_text(json.dumps(doc))
    result = finder(*inputs)
    assert result.returncode == 0, result.stderr
    group, = [g for g in json.loads(result.stdout)["groups"] if g["signal"] == "qualified-reading"]
    sources = group["evidence"]["sources"]
    assert {s["direction"] for s in sources} == {"reading", "inverse_reading"}
    assert [[role["name"] for role in s["bindings"]] for s in sources] == [["winner", "other", "event"]] * 2


def test_empty_restriction_and_unresolved_player_approval(tmp_path, capsys):
    inputs = simple_sources(tmp_path)
    for p in inputs:
        doc = json.loads(p.read_bytes())
        doc["fact_types"][1]["sample_population"] = []
        p.write_text(json.dumps(doc))
    path = make_mapping(tmp_path / "map.json", inputs, restriction="paper")
    args = [*inputs, "--review-dir", tmp_path / "journal", "--mappings", path]
    report = json.loads(finder(*inputs, "--mappings", path).stdout)
    mapping, = [g for g in report["groups"] if g["signal"] == "proposed-mapping"]
    offer = driver(capsys, *args, "--group-id", mapping["group_id"])
    evidence = offer["group"]["evidence"]
    source, = [s for s in evidence["sources"] if s["restriction"]]
    assert source["selected_rows"] == [] and source["scope_status"] == "checked"
    assert source["residual_rows"] == [0, 1]
    decision = submit(tmp_path / "decision.json", offer, "accept-correspondence")
    driver(capsys, *args, "--decision", decision, expected=3)
    submit(decision, offer, "accept-correspondence", approved_players=evidence["players"],
           rationale="Retain source typing under the two general players.")
    assert driver(capsys, *args, "--decision", decision)["reason"] == "completed"


def test_variadic_roots_conflicting_pin_and_budgeted_incidence(tmp_path):
    a, b = roots()
    doc = json.loads(a.read_bytes())
    doc["model_id"] = "a third source"
    c = tmp_path / "C.json"
    c.write_text(json.dumps(doc))
    pin = tmp_path / "seed.json"
    shutil.copyfile(FIXTURE / "seed.json", pin)
    run = finder(c, b, a)
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    assert len(report["subject"]["roots"]) == 3
    assert report["preparation"]["logical_bytes"] == sum(p.stat().st_size for p in (a, b, c, pin))
    pin.write_bytes(pin.read_bytes() + b"\n")
    doc["includes"][0]["sha256"] = hashlib.sha256(pin.read_bytes()).hexdigest()
    c.write_text(json.dumps(doc))
    result = finder(a, b, c)
    assert result.returncode == 3 and not result.stdout


def test_root_to_seed_leave_and_reviewed_successor(tmp_path, capsys):
    a, b = roots()
    source = tmp_path / "A.json"
    shutil.copyfile(a, source)
    shutil.copyfile(FIXTURE / "seed.json", tmp_path / "seed.json")
    options = ["--review-dir", tmp_path / "review"]
    nominations = tmp_path / "nom.json"

    def nominate():
        report = json.loads(finder(source, b, "--inventory").stdout)
        ids = {row["local_id"]: row["alias"] for row in report["inventory"]}
        members = [ids["eviction"], ids["method"]]
        nomination = {"members": members, "relation": "subtype", "rationale": "The schema declares the direction.",
                      "evidence": [{"member": m, "declaration": m, "bearing": "supports"} for m in members]}
        nominations.write_text(json.dumps({"version": 2, "subject": report["subject"], "groups": [nomination]}))
        result = finder(source, b, "--nominations", nominations)
        assert result.returncode == 0, result.stderr
        return next(g for g in json.loads(result.stdout)["groups"] if g["signal"] == "nominated")

    group = nominate()
    args = [*options, "--nominations", nominations]
    offer = driver(capsys, source, b, *args, "--group-id", group["group_id"])
    decision = submit(tmp_path / "decision.json", offer, "leave")
    driver(capsys, source, b, *args, "--decision", decision)
    for name in ("union-inline.json", "union-reference.json"):
        assert driver(capsys, FIXTURE / name, *args)["group"]["signal"] != "nominated"
    doc = json.loads(source.read_bytes())
    doc["model_id"] = "grown"
    source.write_text(json.dumps(doc))
    new_group = nominate()
    assert new_group["group_id"] != group["group_id"]
    binding = driver(capsys, source, b, *args)
    assert binding["reason"] == "needs-source-binding"
    decision = submit(decision, binding, "bind-successor", predecessor=binding["removed"][0],
                      successor=binding["added"][0], rationale="Reviewed change to opaque model ID.")
    driver(capsys, source, b, *args, "--decision", decision)
    assert driver(capsys, source, b, *args)["group"]["signal"] != "nominated"
    assert driver(capsys, source, b, *args, "--group-id", new_group["group_id"])["previous_decisions"] == [
        json.loads((tmp_path / "review/consolidation-review.json").read_text())["decisions"][0]["id"]]


def test_exact_logical_and_metadata_bounds_before_discovery(monkeypatch, tmp_path):
    from gnd.evolve import consolidation_inputs

    a, b = roots()
    baseline = json.loads(finder(a, b).stdout)
    size = baseline["preparation"]["logical_bytes"]
    for limit, code in [(size, 0), (size - 1, 3)]:
        monkeypatch.setattr(consolidation_inputs, "DEFAULT_MAX_TOTAL_BYTES", limit)
        for args in ((a, b), (FIXTURE / "union-reference.json",), (FIXTURE / "union-inline.json",)):
            result = finder(*args)
            assert result.returncode == code, result.stderr
            if code:
                assert not result.stdout
    env = json.loads((FIXTURE / "union-reference.json").read_text())
    env["origin_table"]["unexpected"] = "x" * 50000
    path = tmp_path / "no-files.json"
    path.write_text(json.dumps(env))
    monkeypatch.setattr(consolidation_inputs.input_policy, "MAX_BYTES", 32768)
    run = finder(path)
    assert run.returncode == 3 and b"metadata exceeds" in run.stderr


def test_transport_budget_before_inline_decoding(monkeypatch):
    from gnd import input_policy

    path = FIXTURE / "union-inline.json"
    monkeypatch.setattr(input_policy, "MAX_BYTES_CEILING", path.stat().st_size)
    assert finder(path).returncode == 0
    monkeypatch.setattr(input_policy, "MAX_BYTES_CEILING", path.stat().st_size - 1)
    result = finder(path)
    assert result.returncode == 3 and not result.stdout


def test_seed_fact_declaration_shared_but_occurrences_remain_root_scoped(tmp_path):
    pin = json.loads((FIXTURE / "seed.json").read_bytes())
    pin["fact_types"] = [{"id": "exists", "reading": "{Method} is registered",
                          "roles": [{"role_name": "method", "object_type": "method"}],
                          "sample_population": [{"method": "M"}]}]
    seed = tmp_path / "seed.json"
    seed.write_text(json.dumps(pin))
    inputs = []
    for path in roots():
        doc = json.loads(path.read_bytes())
        doc["includes"][0]["sha256"] = hashlib.sha256(seed.read_bytes()).hexdigest()
        target = tmp_path / path.name
        target.write_text(json.dumps(doc))
        inputs.append(target)
    run = finder(*inputs, "--inventory")
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    table = report["origin_table"]
    assert len([d for d in table["declarations"] if d["local_id"] == "exists"]) == 1
    witnesses = [w for w in table["occurrences"] if w["fact"] == "exists"]
    assert {w["origin"] for w in witnesses} == set(report["subject"]["roots"])
    key, = [k for k in report["key_collisions"] if k["value"] == "M"]
    assert len(key["witnesses"]) == 2


def test_rehash_source_documents_and_reject_wrong_bytes(tmp_path):
    a, b = roots()
    args = [a, b, "--document", FIXTURE / "A.txt"]
    report = json.loads(finder(*args, "--document", FIXTURE / "B.txt").stdout)
    assert all(r["unchecked_spans"] == 0 for r in report["document_verification"])
    wrong = tmp_path / "changed.txt"
    wrong.write_bytes((FIXTURE / "B.txt").read_bytes() + b"\n")
    run = finder(*args, "--document", wrong)
    assert run.returncode == 3 and not run.stdout


def test_unrelated_two_facts_inside_one_root_are_still_found(tmp_path):
    inputs = simple_sources(tmp_path)
    doc = json.loads(inputs[0].read_bytes())
    for ident in ("archived", "catalogued"):
        doc["fact_types"].append({"id": ident, "reading": "{Name} has a receipt",
                                  "roles": [{"role_name": "key", "object_type": "name"}]})
    inputs[0].write_text(json.dumps(doc))
    result = json.loads(finder(*inputs).stdout)
    pair = {r["alias"] for r in result["origin_table"]["declarations"] if r["local_id"] in {"archived", "catalogued"}}
    assert any(set(g["members"]) == pair for g in result["groups"])


def test_replay_rejects_changes_to_prior_review(tmp_path, capsys):
    args = [*roots(), "--review-dir", tmp_path / "review"]
    offer = driver(capsys, *args)
    decision = submit(tmp_path / "leave.json", offer, "leave")
    driver(capsys, *args, "--decision", decision)
    path = tmp_path / "review/consolidation-review.json"
    state = json.loads(path.read_text())
    state["decisions"][0]["submission"]["actor"] = "somebody else"
    path.write_text(json.dumps(state))
    assert "ledger history" in driver(capsys, *args, "--decision", decision, expected=3)


def test_issue_measurements_keep_context_and_only_supported_qualifiers():
    args = ["--mappings", FIXTURE / "role-proposals.json", "--document", FIXTURE / "A.txt",
            "--document", FIXTURE / "B.txt"]
    reports = [json.loads(finder(*inputs, *args).stdout) for inputs in
               (roots(), tuple(reversed(roots())), [FIXTURE / "union-inline.json"], [FIXTURE / "union-reference.json"])]
    assert all(r["groups"] == reports[0]["groups"] for r in reports)
    proposed = {g["evidence"]["target"]: g["evidence"] for g in reports[0]["groups"] if g["signal"] == "proposed-mapping"}
    metric = proposed["measured_result"]
    assert sorted(len(s["selected_rows"]) for s in metric["sources"]) == [1, 1]
    assert {frozenset(r["target"] for r in s["role_mappings"] if r["disposition"] == "qualifier") for s in metric["sources"]} == {
        frozenset({"setting", "benchmark"}), frozenset({"metric", "benchmark"})}
    alpha, = [k for k in metric["projected_key_collisions"] if k["value"] == "Alpha"]
    assert alpha["target_role"] == "method" and len(alpha["witnesses"]) == 2
    comparison = proposed["comparison"]
    assert all(len(s["selected_rows"]) == 2 for s in comparison["sources"])
    assert {r["target"] for s in comparison["sources"] for r in s["role_mappings"] if r["disposition"] == "qualifier"} == {
        "benchmark", "metric"}


def test_role_qualifier_name_conflict_and_invalid_group_decision(tmp_path, capsys):
    inputs = simple_sources(tmp_path)
    map_path = make_mapping(tmp_path / "map.json", inputs)
    mapping = json.loads(map_path.read_text())
    mapping["mappings"][0]["sources"][0]["roles"]["work"]["disposition"] = "qualifier"
    map_path.write_text(json.dumps(mapping))
    result = finder(*inputs, "--mappings", map_path)
    assert result.returncode == 3 and b"both as general role and qualifier" in result.stderr
    args = [*inputs, "--review-dir", tmp_path / "journal"]
    offer = driver(capsys, *args)
    path = submit(tmp_path / "leave.json", offer, "leave", group_id=None)
    driver(capsys, *args, "--decision", path, expected=3)
    journal = tmp_path / "journal/consolidation-review.json"
    journal.write_text("{}")
    assert "invalid consolidation review journal" in driver(capsys, *args, expected=3)


def test_legacy_signals_include_duplicate_names_between_sources(tmp_path):
    inputs = simple_sources(tmp_path)
    report = json.loads(finder(*inputs).stdout)
    same_names = {(row["alias"], row["local_id"]) for row in report["origin_table"]["declarations"]}
    assert any(g["signal"] == "near-name" and len(g["members"]) == 2
               and all((m, "authored") in same_names for m in g["members"]) for g in report["groups"])


def test_authenticated_reference_population_is_inventoried(tmp_path):
    fixture = Path(__file__).parent / "fixtures/rof3-model-identity/models/reference"
    model = fixture / "model.orm.yaml"
    other = simple_sources(tmp_path)[0]
    run = finder(model, other)
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    ref, = report["reference_populations"]
    fact, = ref["facts"].keys()
    assert ref["facts"][fact]
    rows = [r for r in report["origin_table"]["occurrences"] if r["fact"] == fact]
    assert len(rows) == len(ref["facts"][fact]) and all(r["reference_sha256"] for r in rows)
    missing = tmp_path / "missing-reference.yaml"
    shutil.copyfile(model, missing)
    refused = finder(missing, other)
    assert refused.returncode != 0 and not refused.stdout


def test_reviewed_leave_blocks_player_mapping_across_files(tmp_path, capsys):
    inputs = simple_sources(tmp_path)
    report = json.loads(finder(*inputs, "--inventory").stdout)
    works = [c["alias"] for c in report["origin_table"]["declarations"] if c["local_id"] == "work"]
    nominations = tmp_path / "entities.json"
    nominations.write_text(json.dumps({"version": 2, "subject": report["subject"], "groups": [{
        "members": works, "relation": "uncertain", "rationale": "Origin-specific usage requires review.",
        "evidence": [{"member": m, "declaration": m, "bearing": "supports"} for m in works]}]}))
    args = [*inputs, "--review-dir", tmp_path / "journal"]
    group, = [g for g in json.loads(finder(*inputs, "--nominations", nominations).stdout)["groups"]
              if g["signal"] == "nominated"]
    offer = driver(capsys, *args, "--nominations", nominations, "--group-id", group["group_id"])
    decision = submit(tmp_path / "decision.json", offer, "leave")
    left = driver(capsys, *args, "--nominations", nominations, "--decision", decision)["decision"]
    path = make_mapping(tmp_path / "map.json", inputs)
    mapped, = [g for g in json.loads(finder(*inputs, "--mappings", path).stdout)["groups"] if g["signal"] == "proposed-mapping"]
    preview = driver(capsys, *args, "--mappings", path, "--group-id", mapped["group_id"])
    assert [row["id"] for row in preview["contrary_decisions"]] == [left["id"]]
    chosen = {"approved_players": mapped["evidence"]["players"], "rationale": "Use reviewed general participants."}
    submit(decision, preview, "accept-correspondence", **chosen)
    driver(capsys, *args, "--mappings", path, "--decision", decision, expected=3)
    submit(decision, preview, "accept-correspondence", supersedes=[left["id"]], **chosen)
    accepted = driver(capsys, *args, "--mappings", path, "--decision", decision)
    assert accepted["decision"]["submission"]["supersedes"] == [left["id"]]


def test_same_kind_ambiguous_named_forward_requires_review(tmp_path):
    a, b = simple_sources(tmp_path)
    doc = json.loads(a.read_bytes())
    doc["fact_types"] = [{"id": "opposes", "reading": "{Name:right} opposes {Name:left}",
                          "roles": [{"object_type": "name", "role_name": r} for r in ("left", "right")]}]
    a.write_text(json.dumps(doc))
    result = finder(a, b)
    assert result.returncode == 0, result.stderr
    unresolved, = json.loads(result.stdout)["unresolved_readings"]
    assert unresolved["direction"] == "reading"


def test_frozen_blind_nominations_replay_all_relations_across_forms():
    a, b = roots()
    nominations = FIXTURE.parent / "blind/trials-inline/nominations.json"
    reports = []
    for inputs in ((a, b), (b, a), (FIXTURE / "union-reference.json",), (FIXTURE / "union-inline.json",)):
        run = finder(*inputs, "--nominations", nominations, "--document", FIXTURE / "A.txt", "--document", FIXTURE / "B.txt")
        assert run.returncode == 0, run.stderr
        reports.append(json.loads(run.stdout))
    assert all(r["groups"] == reports[0]["groups"] and r["work"] == reports[0]["work"] for r in reports)
    synonyms, = [g for g in reports[0]["groups"] if g.get("assessment", {}).get("relation") == "equivalent"]
    aliases = {c["alias"]: c["local_id"] for c in reports[0]["origin_table"]["declarations"]}
    assert {aliases[m] for m in synonyms["members"]} == {"work", "paper", "publication"}
    assert all(e["member"] in synonyms["members"] for e in synonyms["assessment"]["evidence"])


def test_pin_free_union_uses_the_ordinary_verified_root_loader(tmp_path):
    import base64

    paths = simple_sources(tmp_path)
    direct = json.loads(finder(*paths).stdout)
    envelope = {"version": 2, "format": "gnd-consolidation-union", "pins": [], "origin_table": direct["origin_table"],
                "roots": [{"sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                           "base64": base64.b64encode(p.read_bytes()).decode()} for p in paths]}
    path = tmp_path / "union.json"
    path.write_text(json.dumps(envelope))
    run = finder(path)
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout)["groups"] == direct["groups"]


def test_proposed_drop_requires_a_reason_and_keeps_the_affected_role_visible(tmp_path):
    inputs = simple_sources(tmp_path)
    path = make_mapping(tmp_path / "choice.json", inputs)
    wire = json.loads(path.read_text())
    first = wire["mappings"][0]["sources"][0]
    first["roles"]["work"] = {"disposition": "drop"}
    path.write_text(json.dumps(wire))
    assert finder(*inputs, "--mappings", path).returncode == 3
    first["roles"]["work"]["rationale"] = "Review losing the authored work projection."
    path.write_text(json.dumps(wire))
    run = finder(*inputs, "--mappings", path)
    assert run.returncode == 0
    mapping, = [g for g in json.loads(run.stdout)["groups"] if g["signal"] == "proposed-mapping"]
    src, = [s for s in mapping["evidence"]["sources"] if s["fact"] == first["fact"]]
    assert src["selected_rows"] == [0, 1]
    assert next(r for r in src["role_mappings"] if r["source_role"] == "work")["disposition"] == "drop"
