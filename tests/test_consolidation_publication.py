"""Independent source projections from a published ORM root and its binding records."""

import hashlib
import json

import pytest
from test_cross_model_consolidation import (
    FIXTURE,
    driver,
    finder,
    make_mapping,
    roots,
    simple_sources,
    submit,
)


def json_file(path):
    return json.loads(path.read_bytes())


def assert_reviewed_files(preview, reviewed):
    # A fresh ledger assigns new decision IDs in its proposal. All other files,
    # including the official renderings and the origin tables, must match exactly.
    assert preview["files"].keys() == reviewed.keys()
    for name, expected in reviewed.items():
        if name != "reviewed-proposal.json":
            assert preview["files"][name] == expected, name
    proposal = json.loads(preview["contents"]["reviewed-proposal.json"]["utf8"])
    assert proposal["decisions"] == preview["approval_subject"]["decisions"]


def issue_review(tmp_path, capsys, fixture=FIXTURE):
    inputs = [fixture / "A.json", fixture / "B.json"]
    review = tmp_path / "decisions"
    args = [
        *inputs,
        "--review-dir",
        review,
        "--mappings",
        fixture / "role-proposals.json",
        "--document",
        fixture / "A.txt",
        "--document",
        fixture / "B.txt",
    ]
    report = json.loads(finder(*inputs, *args[4:]).stdout)
    for group in report["groups"]:
        if group["signal"] != "proposed-mapping":
            continue
        offer = driver(capsys, *args, "--group-id", group["group_id"])
        choices = {
            "approved_players": group["evidence"]["players"],
            "rationale": "Reviewed scoped source projections.",
        }
        decision = submit(tmp_path / "decision.json", offer, "accept-correspondence", **choices)
        driver(capsys, *args, "--decision", decision)
    keyfile = (
        fixture / "key-choices.json"
        if fixture != FIXTURE
        else FIXTURE.parents[1] / "CC3/issue-key-choices.json"
    )
    return [*args, "--publication-choices", keyfile]


def test_published_issue_rows_reconstruct_every_named_role(tmp_path, capsys):
    dest = tmp_path / "consolidated"
    args = issue_review(tmp_path, capsys)
    preview = driver(capsys, *args, "--destination", dest, "--preview")
    assert not dest.exists()
    auth = tmp_path / "approval.json"
    auth.write_text(
        json.dumps(
            {
                **preview["approval_subject"],
                "actor": "fixture-reviewer",
                "scope": "issue-365 fixture publication",
            }
        )
    )
    driver(capsys, *args, "--destination", dest, "--approve", auth)
    assert not dest.exists()
    driver(capsys, *args, "--destination", dest, "--publish")
    assert project_issue_answers(dest) == json_file(FIXTURE / "expected-source-answers.json")
    assert dest.stat().st_mode & 0o077 == 0
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-m",
            "gnd",
            "validate",
            str(dest / "model.orm.json"),
            "--document",
            str(FIXTURE / "A.txt"),
            "--document",
            str(FIXTURE / "B.txt"),
            "--require-documents",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    receipt = (dest / "receipt.json").read_bytes()
    driver(capsys, *args, "--destination", dest, "--recover")
    assert (dest / "receipt.json").read_bytes() == receipt


def project_issue_answers(dest, inputs=None):
    """Follow target fact/row/role bindings. Source copies cannot answer this oracle."""
    model = json_file(dest / "model.orm.json")
    facts = {f["id"]: f for f in model["fact_types"]}
    sources = {hashlib.sha256(p.read_bytes()).hexdigest(): p.stem for p in (inputs or roots())}
    translations = json_file(dest / "identities.json")
    observed = {}
    expected_role = {"score": "percentage"}
    for occurrence in json_file(dest / "occurrences.json"):
        origin = occurrence["origin"]
        values = {}
        for binding in occurrence["bindings"]:
            row = facts[binding["target_fact"]]["sample_population"][binding["target_row"]]
            if binding.get("result_role"):
                assert row[binding["result_role"]] == occurrence["result"]
            assert binding["target_role"] == expected_role.get(
                binding["source_role"], binding["source_role"]
            )
            physical = facts[binding["target_fact"]]["provenance"]["sample_spans"]
            assert any(
                s["row"] == binding["target_row"] and s["span"] == occurrence["span"]
                for s in physical
            )
            value = row[binding["target_role"]]
            if binding.get("identity"):
                entry = translations[binding["identity"]]
                assert entry["origin"] == origin and entry["target_value"] == value
                value = entry["source_value"]
            values[binding["source_role"]] = value
        key = f"{sources[origin]}/{occurrence['fact']}/{occurrence['row']}"
        assert key not in observed and occurrence["span_index"] == 0
        observed[key] = {
            "roles": values,
            "span": occurrence["span"],
        }
    return observed


def scenario(tmp_path, capsys, folder, *, use_inputs=None, additional_roots=()):
    import itertools

    names = {
        "inverse": ["I", "J"],
        "equal-percentage": ["P", "Q"],
        "settings": ["K", "L", "M"],
        "scoped-constraints": ["R", "S"],
    }[folder]
    base = FIXTURE.parents[1] / "CC3" / folder
    inputs = use_inputs or [base / (n + ".json") for n in names]
    roots = [*inputs, *additional_roots]
    report = json.loads(finder(*roots, "--inventory").stdout)
    source_alias = {(d["origin"], d["local_id"]): d["alias"] for d in report["inventory"]}
    members, players, witnesses = [], {}, {}
    for path in inputs:
        src = json_file(path)
        origin = hashlib.sha256(path.read_bytes()).hexdigest()
        fact = src["fact_types"][0]  # The mapped fact precedes any auxiliary domain facts.
        member = source_alias[origin, fact["id"]]
        roles = {}
        for r in fact["roles"]:
            role = r["role_name"]
            player = source_alias.get((origin, r["object_type"])) or next(
                d["alias"]
                for d in report["inventory"]
                if d["local_id"] == r["object_type"] and not d["root_owned"]
            )
            players.setdefault(role, player)
            roles[role] = {
                "target": role,
                "disposition": "qualifier"
                if role in ("setting", "metric", "benchmark")
                else "role",
            }
            if role in ("winner", "opponent", "method"):
                val = fact["sample_population"][0][role]
                witnesses.setdefault(val, []).append(
                    {"origin": origin, "fact": member, "row": 0, "role": role}
                )
        members.append({"fact": member, "roles": roles})
    mapping = {
        "target": "ranking" if folder in ("inverse", "scoped-constraints") else "measurement",
        "players": players,
        "sources": members,
        "rationale": "Recover each named source role.",
    }
    mapfile = tmp_path / "mapping.json"
    mapfile.write_text(
        json.dumps({"version": 2, "subject": report["subject"], "mappings": [mapping]})
    )
    args = [*roots, "--review-dir", tmp_path / "review", "--mappings", mapfile]
    for name in names:
        if (base / (name + ".txt")).exists():
            args.extend(["--document", base / (name + ".txt")])
    q = finder(*roots, "--mappings", mapfile)
    (group,) = [g for g in json.loads(q.stdout)["groups"] if g["signal"] == "proposed-mapping"]
    offer = driver(capsys, *args, "--group-id", group["group_id"])
    decision = submit(
        tmp_path / "choice.json",
        offer,
        "accept-correspondence",
        approved_players=players,
        rationale="Reviewed role types and general players on the fixture.",
    )
    driver(capsys, *args, "--decision", decision)
    choices = {
        "version": 1,
        "subject": report["subject"],
        "identity_pairs": [
            {
                "left": a,
                "right": b,
                "rationale": "Both sources identify the same fixture participant.",
            }
            for occurrences in witnesses.values()
            for a, b in itertools.combinations(occurrences, 2)
        ],
        "same_results": [],
        "lift_constraints": [],
    }
    if folder == "inverse":
        choices["same_results"] = [
            [
                {"origin": hashlib.sha256(p.read_bytes()).hexdigest(), "fact": m["fact"], "row": 0}
                for p, m in zip(inputs, members, strict=True)
            ]
        ]
    return args, choices, members


def approve_and_publish(capsys, args, dest, tmp_path):
    preview = driver(capsys, *args, "--destination", dest, "--preview")
    file = tmp_path / "approve.json"
    file.write_text(
        json.dumps(
            {
                **preview["approval_subject"],
                "actor": "fixture reviewer",
                "scope": "local integration probe",
            }
        )
    )
    driver(capsys, *args, "--destination", dest, "--approve", file)
    driver(capsys, *args, "--destination", dest, "--publish")
    return preview


def test_distinct_measurements_and_inverse_multiplicity(tmp_path, capsys):
    for case, count in [("equal-percentage", 2), ("settings", 3), ("inverse", 1)]:
        work = tmp_path / case
        work.mkdir()
        args, choices, _ = scenario(work, capsys, case)
        file = work / "identifications.json"
        file.write_text(json.dumps(choices))
        dest = work / "out"
        approve_and_publish(capsys, [*args, "--publication-choices", file], dest, work)
        occurrences = json_file(dest / "occurrences.json")
        assert len({r["result"] for r in occurrences}) == count
        assert len(
            {
                (r["span"]["document_sha256"], r["span"]["start"], r["span"]["end"])
                for r in occurrences
            }
        ) == len(occurrences)
        expected = json_file(FIXTURE.parents[1] / "CC3" / case / "expected.json")
        original = {row["span"]["document_sha256"]: row["roles"] for row in expected["projected"]}
        facts = {f["id"]: f for f in json_file(dest / "model.orm.json")["fact_types"]}
        for occurrence in occurrences:
            observed = {}
            for b in occurrence["bindings"]:
                row = facts[b["target_fact"]]["sample_population"][b["target_row"]]
                assert row[b["result_role"]] == occurrence["result"]
                observed[b["source_role"]] = row[b["target_role"]]
            assert observed == original[occurrence["span"]["document_sha256"]]


def test_unconditional_asymmetric_lift_refuses_opposite_sources(tmp_path, capsys):
    args, choices, members = scenario(tmp_path, capsys, "scoped-constraints")
    choices["lift_constraints"] = [
        {
            "target": "ranking",
            "sources": [{"fact": m["fact"], "constraint_index": 0} for m in members],
            "rationale": "Test the proposed wider scope against both opposing source rows.",
        }
    ]
    file = tmp_path / "choices.json"
    file.write_text(json.dumps(choices))
    dest = tmp_path / "out"
    error = driver(
        capsys, *args, "--publication-choices", file, "--destination", dest, "--preview", expected=3
    )
    detail = json.loads(error.partition("merged-population trials: ")[2])
    (trial,) = detail["widenings"]
    assert trial["verdict"] == "fail" and trial["offending_facts"]
    assert trial["reviewed_lift"] == choices["lift_constraints"][0]["sources"]
    assert not dest.exists()


def test_every_route_needs_a_destination_approval(tmp_path, capsys):
    a, b, *opts = issue_review(tmp_path, capsys)
    routes = [[a, b], [b, a], [FIXTURE / "union-reference.json"], [FIXTURE / "union-inline.json"]]
    approvals = []
    reviewed = json_file(FIXTURE.parents[1] / "CC3/route-evidence.json")["routes"]
    for i, route in enumerate(routes):
        dest = tmp_path / str(i)
        args = [*route, *opts, "--destination", dest]
        preview = driver(capsys, *args, "--preview")
        assert_reviewed_files(preview, reviewed[i]["files"])
        auth = tmp_path / f"approve-{i}.json"
        auth.write_text(
            json.dumps({**preview["approval_subject"], "actor": "reviewer", "scope": "route test"})
        )
        if i:
            assert "exact" in driver(capsys, *args, "--approve", approvals[0], expected=3)
        assert "approval" in driver(capsys, *args, "--publish", expected=3)
        assert not dest.exists()
        approvals.append(auth)
        driver(capsys, *args, "--approve", auth)
    for i, route in enumerate(routes):
        dest = tmp_path / str(i)
        driver(capsys, *route, *opts, "--destination", dest, "--publish")
        assert project_issue_answers(dest) == json_file(FIXTURE / "expected-source-answers.json")
    assert len({json_file(p)["files_sha256"] for p in approvals}) == 1
    assert len({json_file(p)["preview_sha256"] for p in approvals}) == 4
    assert "different approval" in driver(
        capsys, b, a, *opts, "--destination", tmp_path / "0", "--publish", expected=3
    )
    assert "review-dir" in driver(
        capsys, a, "--destination", tmp_path / "one", "--publish", expected=3
    )


@pytest.mark.parametrize(
    "interruption", ["partial-stage", "before-rename", "after-rename", "completion-write"]
)
def test_recover_only_exact_atomic_publication(tmp_path, capsys, monkeypatch, interruption):
    from gnd.evolve import publication

    args = issue_review(tmp_path, capsys)
    dest = tmp_path / "dest"
    options = [*args, "--destination", dest]
    subject = driver(capsys, *options, "--preview")["approval_subject"]
    approval = tmp_path / "approve.json"
    approval.write_text(json.dumps({**subject, "actor": "R", "scope": "crash probe"}))
    driver(capsys, *options, "--approve", approval)

    def fail():
        raise OSError("injected interruption")

    with monkeypatch.context() as m:
        rename = publication._rename_noreplace
        save = publication.publish_leaf_atomic

        def interrupted_rename(*args, **kwargs):
            assert not dest.exists()
            if interruption == "before-rename":
                fail()
            rename(*args, **kwargs)
            if interruption == "after-rename":
                fail()

        def interrupted_save(directory, name, payload, **kwargs):
            if interruption == "completion-write" and json.loads(payload)["completed"]:
                fail()
            return save(directory, name, payload, **kwargs)

        if interruption == "partial-stage":

            def interrupt_stage(parent, name, files, **kwargs):
                stage = parent / name
                stage.mkdir(mode=0o700)
                (stage / "model.orm.json").write_bytes(files["model.orm.json"])
                fail()

            m.setattr(publication, "publish_directory_once", interrupt_stage)
        m.setattr(publication, "_rename_noreplace", interrupted_rename)
        m.setattr(publication, "publish_leaf_atomic", interrupted_save)
        assert "interruption" in driver(capsys, *options, "--publish", expected=3)
    assert dest.exists() == (interruption in ("after-rename", "completion-write"))
    if dest.exists():
        assert project_issue_answers(dest) == json_file(FIXTURE / "expected-source-answers.json")
    driver(capsys, *options, "--recover")
    driver(capsys, *options, "--recover")
    ledger = json_file(tmp_path / "decisions/consolidation-publications.json")
    assert list(ledger["completed"]) == [str(dest)] and not ledger["intents"]
    assert project_issue_answers(dest) == json_file(FIXTURE / "expected-source-answers.json")


def test_superseding_leave_withdraws_pending_publication(tmp_path, capsys):
    args = issue_review(tmp_path, capsys)
    dest = tmp_path / "out"
    preview = driver(capsys, *args, "--destination", dest, "--preview")
    auth = tmp_path / "approval.json"
    auth.write_text(
        json.dumps({**preview["approval_subject"], "actor": "R", "scope": "before leave"})
    )
    driver(capsys, *args, "--destination", dest, "--approve", auth)
    entry = json_file(tmp_path / "decisions/consolidation-review.json")["decisions"][0]
    review_args = args[: args.index("--publication-choices")]
    offer = driver(capsys, *review_args, "--group-id", entry["group"]["group_id"])
    choice = submit(
        tmp_path / "leave.json",
        offer,
        "leave",
        supersedes=[entry["id"]],
        rationale="Keep these reports separate.",
    )
    driver(capsys, *review_args, "--decision", choice)
    assert "approval" in driver(capsys, *args, "--destination", dest, "--publish", expected=3)
    assert not dest.exists()


@pytest.mark.parametrize("modality", ["alethic", "deontic"])
def test_lifted_uniqueness_and_deontic_evidence(tmp_path, capsys, modality):
    base = FIXTURE.parents[1] / "CC3/scoped-constraints"
    paths = []
    for name in ("R", "S"):
        src = json_file(base / (name + ".json"))
        (fact,) = src["fact_types"]
        (rule,) = fact["constraints"]
        rule.pop("variant")
        rule.update(type="uniqueness", roles=["winner"], modality=modality)
        fact["sample_population"] = [{"winner": "A", "opponent": name}]
        path = tmp_path / (name + ".json")
        path.write_text(json.dumps(src))
        paths.append(path)
    args, choices, members = scenario(tmp_path, capsys, "scoped-constraints", use_inputs=paths)
    choices["lift_constraints"] = [
        {
            "target": "ranking",
            "sources": [{"fact": m["fact"], "constraint_index": 0} for m in members],
            "rationale": "Check the wider uniqueness claim.",
        }
    ]
    f = tmp_path / "choice-pub.json"
    f.write_text(json.dumps(choices))
    opts = [*args, "--publication-choices", f]
    dest = tmp_path / "out"
    if modality == "alethic":
        assert "source_witnesses" in driver(
            capsys, *opts, "--destination", dest, "--preview", expected=3
        )
    else:
        preview = approve_and_publish(capsys, opts, dest, tmp_path)
        assert any(
            r["modality"] == "deontic" and r["verdict"] == "warning"
            for r in preview["effects"]["constraints"]
        )


def test_changed_target_value_breaks_independent_oracle(tmp_path, capsys):
    args = issue_review(tmp_path, capsys)
    dest = tmp_path / "out"
    approve_and_publish(capsys, args, dest, tmp_path)
    model = json_file(dest / "model.orm.json")
    row = next(
        row
        for fact in model["fact_types"]
        for row in fact.get("sample_population", [])
        if "winner" in row
    )
    row["winner"], row["opponent"] = row["opponent"], row["winner"]
    (dest / "model.orm.json").write_text(json.dumps(model))
    with pytest.raises(AssertionError):
        assert project_issue_answers(dest) == json_file(FIXTURE / "expected-source-answers.json")
    assert "differs" in driver(capsys, *args, "--destination", dest, "--recover", expected=3)


def decide_mapping(capsys, inputs, opts, work):
    report = json.loads(finder(*inputs, "--mappings", opts[opts.index("--mappings") + 1]).stdout)
    for group in report["groups"]:
        if group["signal"] == "proposed-mapping":
            offer = driver(capsys, *inputs, *opts, "--group-id", group["group_id"])
            decision = submit(
                work / "decision.json",
                offer,
                "accept-correspondence",
                approved_players=group["evidence"]["players"],
                rationale="Reviewed each named binding against its source.",
            )
            driver(capsys, *inputs, *opts, "--decision", decision)


@pytest.mark.parametrize("protected", [False, True])
def test_restricted_authorship_recovers_broader_view(tmp_path, capsys, protected):
    inputs = simple_sources(tmp_path)
    for p in inputs:
        doc = json_file(p)
        # Distinct source keys allow separate authorship without an identity choice.
        for fact in doc["fact_types"]:
            for row in fact["sample_population"]:
                for role in row:
                    row[role] = p.stem + "-" + row[role]
        authored = doc["fact_types"][0]
        essay, book = authored["sample_population"]
        authored["sample_population"] = [essay, book, {**essay, "author": "coauthor"}, book.copy()]
        if protected:
            key = key_constraint(type="uniqueness", roles=["author", "work"])
            authored["constraints"] = [{**key, "modality": "deontic"}]
        p.write_text(json.dumps(doc))
    path = make_mapping(tmp_path / "map.json", inputs, restriction="paper")
    opts = ["--review-dir", tmp_path / "review", "--mappings", path]
    decide_mapping(capsys, inputs, opts, tmp_path)
    dest = tmp_path / "out"
    approve_and_publish(capsys, [*inputs, *opts], dest, tmp_path)
    for p in inputs:
        origin = hashlib.sha256(p.read_bytes()).hexdigest()
        projection = json_file(dest / "views" / origin / "projections.json")
        assert projection == {f["id"]: f["sample_population"] for f in json_file(p)["fact_types"]}
    occurrences = json_file(dest / "occurrences.json")
    residuals = sorted(
        (o for o in occurrences if o["fact"] == "authored" and not o["result"]),
        key=lambda o: o["row"],
    )
    assert [o["row"] for o in residuals] == [1, 3]
    expected_targets = [1, 3] if protected else [0, 1]
    assert [{b["target_row"] for b in o["bindings"]} for o in residuals] == [
        {i} for i in expected_targets
    ]
    target = residuals[0]["bindings"][0]["target_fact"]
    attributions = json_file(dest / "verbalization/attributions.json")
    for original, published in zip(residuals, expected_targets, strict=True):
        (entry,) = [
            a for a in attributions if a["target_fact"] == target and a["target_row"] == published
        ]
        assert [(o["origin"], o["row"]) for o in entry["source_occurrences"]] == [
            (original["origin"], original["row"])
        ]
    checks = json_file(dest / "constraints.json")
    assert [v["verdict"] for v in checks if v["constraint_type"] == "uniqueness"] == (
        ["warning", "warning"] if protected else []
    )
    assert (
        len({b["target_fact"] for o in occurrences if o["fact"] == "typed" for b in o["bindings"]})
        == 2
    )


def test_unlicensed_equal_keys_refuse_all_routes(tmp_path, capsys):
    a, b, *opts = issue_review(tmp_path, capsys)
    opts = opts[: opts.index("--publication-choices")]
    for route in [
        (a, b),
        (b, a),
        (FIXTURE / "union-reference.json",),
        (FIXTURE / "union-inline.json",),
    ]:
        error = driver(
            capsys, *route, *opts, "--destination", tmp_path / "blocked", "--preview", expected=3
        )
        assert "explicit identity approval" in error
        assert all(hashlib.sha256(p.read_bytes()).hexdigest() in error for p in (a, b))
    assert not (tmp_path / "decisions/consolidation-publications.json").exists()


def test_approved_drop_accounts_for_remaining_qualifiers(tmp_path, capsys):
    inputs = roots()
    original = issue_review(tmp_path, capsys)
    mapping = json_file(FIXTURE / "role-proposals.json")
    changed = next(
        g for g in mapping["mappings"] if any("setting" in m["roles"] for m in g["sources"])
    )
    member = next(m for m in changed["sources"] if "setting" in m["roles"])
    member["roles"]["setting"] = {
        "disposition": "drop",
        "rationale": "Cannot recover the original evaluation setting.",
    }
    del changed["players"]["setting"]
    path = tmp_path / "drop.json"
    path.write_text(json.dumps(mapping))
    opts = [
        "--review-dir",
        tmp_path / "drop-review",
        "--mappings",
        path,
        "--document",
        FIXTURE / "A.txt",
        "--document",
        FIXTURE / "B.txt",
    ]
    decide_mapping(capsys, inputs, opts, tmp_path)
    dest = tmp_path / "drop-out"
    preview = approve_and_publish(
        capsys, [*inputs, *opts, "--publication-choices", original[-1]], dest, tmp_path
    )
    (loss,) = preview["effects"]["drops"]
    assert loss["drops"][0]["role"] == "setting"
    view = dest / "views" / loss["origin"]
    assert "setting" not in json_file(view / "projections.json")["metric"][0]
    assert any("Bench1" in r["sentence"] for r in json_file(view / "population.json"))
    assert json_file(view / "approved-losses.json")


@pytest.mark.parametrize("paper_authors", [0, 1, 2])
def test_mandatory_and_unique_paper_authorship_stays_source_scoped(tmp_path, capsys, paper_authors):
    inputs = simple_sources(tmp_path)

    def rule(**fields):
        return {
            **fields,
            "source": "explicit",
            "status": "confirmed",
            "modality": "alethic",
            "provenance": {"user_quote": "Every Paper has exactly one author."},
        }

    a, b = map(json_file, inputs)
    authored, typed = a["fact_types"]
    authored["roles"][1]["object_type"] = "paper"
    authored["reading"] = "{Name} wrote {Paper}"
    authored["constraints"] = [
        rule(type="mandatory", role="work"),
        rule(type="uniqueness", roles=["work"]),
    ]
    authored["sample_population"] = [
        {"author": "A" + str(i), "work": "P"} for i in range(paper_authors)
    ]
    typed["sample_population"] = [{"paper": "P"}]
    broad, member = b["fact_types"]
    broad["sample_population"] = [
        {"author": "B", "work": "BP"},
        {"author": "B1", "work": "book"},
        {"author": "B2", "work": "book"},
    ]
    member["sample_population"] = [{"paper": "BP"}]
    b["fact_types"].append(
        {
            "id": "catalog",
            "reading": "{Work} is catalogued",
            "roles": [{"object_type": "work", "role_name": "work"}],
            "sample_population": [{"work": "authorless book"}, {"work": "book"}],
        }
    )
    for p, doc in zip(inputs, [a, b], strict=True):
        p.write_text(json.dumps(doc))
    mapping = make_mapping(tmp_path / "map.json", inputs)
    data = json_file(mapping)
    inventory = json.loads(finder(*inputs, "--inventory").stdout)["inventory"]
    broot = hashlib.sha256(inputs[1].read_bytes()).hexdigest()
    broader = {d["local_id"]: d["alias"] for d in inventory if d["origin"] == broot}
    match = next(s for s in data["mappings"][0]["sources"] if s["fact"] == broader["authored"])
    match["restriction"] = {"role": "work", "subtype": broader["paper"]}
    data["mappings"][0]["players"]["work"] = broader["work"]
    mapping.write_text(json.dumps(data))
    opts = ["--review-dir", tmp_path / "review", "--mappings", mapping]
    decide_mapping(capsys, inputs, opts, tmp_path)
    dest = tmp_path / "out"
    if paper_authors == 1:
        approve_and_publish(capsys, [*inputs, *opts], dest, tmp_path)
        rows = json_file(dest / "views" / broot / "projections.json")
        assert rows["typed"] == [{"paper": "BP"}] and {"work": "authorless book"} in rows["catalog"]
        assert len([r for r in rows["authored"] if r["work"] == "book"]) == 2
    else:
        error = driver(capsys, *inputs, *opts, "--destination", dest, "--preview", expected=3)
        assert "source_witnesses" in error and '"verdict":"fail"' in error


def test_unchecked_scoped_text_rule_prevents_publication(tmp_path, capsys):
    base = FIXTURE.parents[1] / "CC3/scoped-constraints"
    paths = []
    for label in ("R", "S"):
        source = json_file(base / (label + ".json"))
        if label == "R":
            source["constraints"] = [
                {
                    "type": "textual",
                    "expression": "Every result receives independent verification.",
                    "formal_language": "natural",
                    "formal_expression": None,
                    "source": "explicit",
                    "status": "confirmed",
                    "modality": "alethic",
                    "provenance": {"user_quote": "Every result receives independent verification."},
                }
            ]
        path = tmp_path / (label + ".json")
        path.write_text(json.dumps(source))
        paths.append(path)
    args, choices, _ = scenario(tmp_path, capsys, "scoped-constraints", use_inputs=paths)
    file = tmp_path / "keys.json"
    file.write_text(json.dumps(choices))
    error = driver(
        capsys,
        *args,
        "--publication-choices",
        file,
        "--destination",
        tmp_path / "no-output",
        "--preview",
        expected=3,
    )
    assert '"verdict":"unchecked"' in error


@pytest.mark.parametrize("seed_mandatory", [False, True])
def test_source_attached_seed_rule_does_not_constrain_other_root(tmp_path, capsys, seed_mandatory):
    # Each source adds an obligation to the same pinned fact in its own scope.
    base = FIXTURE.parents[1] / "CC3/scoped-constraints"
    seed = {
        "version": 1,
        "object_types": [{"id": "label", "kind": "value", "primitive": "String"}],
        "fact_types": [
            {
                "id": "catalog",
                "reading": "{Label} is catalogued",
                "roles": [{"role_name": "label", "object_type": "label"}],
                "sample_population": [{"label": "entry"}],
            }
        ],
    }
    if seed_mandatory:
        seed["fact_types"][0]["constraints"] = [
            {
                "type": "mandatory",
                "role": "label",
                "modality": "alethic",
                "source": "explicit",
                "status": "confirmed",
                "provenance": {"user_quote": "Every label is catalogued."},
            }
        ]
    path = tmp_path / "seed.json"
    path.write_text(json.dumps(seed))
    pin = hashlib.sha256(path.read_bytes()).hexdigest()
    inputs = []
    for label in ("R", "S"):
        src = json_file(base / (label + ".json"))
        src.update(version=5, includes=[{"id": "seed", "path": "seed.json", "sha256": pin}])
        if label == "R":
            src["fact_type_constraints"] = [
                {
                    "fact_type": "catalog",
                    "constraints": [
                        {
                            "type": "uniqueness",
                            "roles": ["label"],
                            "source": "explicit",
                            "status": "confirmed",
                            "modality": "alethic",
                            "provenance": {"user_quote": "This catalogue reports distinct labels."},
                        }
                    ],
                }
            ]
        file = tmp_path / (label + ".json")
        file.write_text(json.dumps(src))
        inputs.append(file)
    args, choices, _ = scenario(tmp_path, capsys, "scoped-constraints", use_inputs=inputs)
    keyfile = tmp_path / "keys.json"
    keyfile.write_text(json.dumps(choices))
    dest = tmp_path / "out"
    approve_and_publish(capsys, [*args, "--publication-choices", keyfile], dest, tmp_path)
    targets = json_file(dest / "origin-table.json")["scoped_seed_facts"]
    assert len(targets) == 2
    facts = {f["id"]: f for f in json_file(dest / "model.orm.json")["fact_types"]}
    for p in inputs:
        origin = hashlib.sha256(p.read_bytes()).hexdigest()
        target = next(t["target"] for t in targets if t["origin"] == origin)
        assert bool(facts[target].get("constraints")) == (p.stem == "R")
        assert json_file(dest / "views" / origin / "projections.json")["catalog"] == [
            {"label": "entry"}
        ]
    assert (dest / "pins" / (pin + ".json")).read_bytes() == path.read_bytes()


def test_reference_population_is_projected_from_published_rows(tmp_path, capsys):
    from pathlib import Path

    ref = Path(__file__).parent / "fixtures/rof3-model-identity/models/reference/model.orm.yaml"
    inputs = simple_sources(tmp_path)
    # Two independently scoped authored facts supply the reviewed mapping. The
    # third root supplies a guarded catalogue with a real pinned population.
    for path in inputs:
        doc = json_file(path)
        for f in doc["fact_types"]:
            for row in f["sample_population"]:
                for key in row:
                    row[key] = path.stem + "-" + row[key]
        path.write_text(json.dumps(doc))
    mapfile = make_mapping(tmp_path / "mapping.json", inputs)
    report = json.loads(finder(*inputs, ref, "--inventory").stdout)
    mapping = json_file(mapfile)
    mapping["subject"] = report["subject"]
    mapfile.write_text(json.dumps(mapping))
    opts = ["--review-dir", tmp_path / "review", "--mappings", mapfile]
    decide_mapping(capsys, [*inputs, ref], opts, tmp_path)
    dest = tmp_path / "out"
    approve_and_publish(capsys, [*inputs, ref, *opts], dest, tmp_path)
    published = json_file(dest / "model.orm.json")
    (owner,) = published["reference_populations"]
    (fixed,) = owner["fact_types"]
    assert fixed not in json_file(dest / "population.json")["facts"]
    assert hashlib.sha256((dest / owner["path"]).read_bytes()).hexdigest() == owner["sha256"]
    view = dest / "views" / hashlib.sha256(ref.read_bytes()).hexdigest()
    rows = json_file(view / "projections.json")["dispatch_catalog_allows"]
    frozen = json_file(ref.parent / "references/catalog.pop.json")["facts"][
        "dispatch_catalog_allows"
    ]
    assert rows == frozen
    assert len([r for r in json_file(view / "population.json") if r.get("reference")]) == len(
        frozen
    )


def test_qualifier_provenance_only_cites_documents_with_that_qualifier(tmp_path, capsys):
    args = issue_review(tmp_path, capsys)
    dest = tmp_path / "out"
    approve_and_publish(capsys, args, dest, tmp_path)
    facts = {f["id"]: f for f in json_file(dest / "model.orm.json")["fact_types"]}
    by_source = {
        hashlib.sha256(p.read_bytes()).hexdigest(): hashlib.sha256(
            p.with_suffix(".txt").read_bytes()
        ).hexdigest()
        for p in roots()
    }
    for mapping in json_file(dest / "mappings.json"):
        for role, fact in mapping["qualifier_facts"].items():
            expected = {
                by_source[e["origin"]]
                for e in mapping["source_bindings"]
                if any(
                    b["disposition"] == "qualifier" and b["target"] == role
                    for b in e["role_mappings"]
                )
            }
            observed = {s["document_sha256"] for s in facts[fact]["provenance"]["spans"]}
            assert observed == expected


def test_modified_source_constraint_invalidates_approval(tmp_path, capsys):
    import shutil

    a, b = roots()
    dest = tmp_path / "out"
    args = issue_review(tmp_path, capsys)
    subject = driver(capsys, *args, "--destination", dest, "--preview")["approval_subject"]
    auth = tmp_path / "authorized.json"
    auth.write_text(json.dumps({**subject, "actor": "R", "scope": "exact previous roots"}))
    driver(capsys, *args, "--destination", dest, "--approve", auth)
    src = json_file(a)
    src["fact_types"][-1]["constraints"][0]["modality"] = "deontic"
    changed = tmp_path / a.name
    changed.write_text(json.dumps(src))
    shutil.copyfile(FIXTURE / "seed.json", tmp_path / "seed.json")
    error = driver(capsys, changed, b, *args[2:], "--destination", dest, "--publish", expected=3)
    assert error and not dest.exists()
    assert not json_file(tmp_path / "decisions/consolidation-publications.json")["completed"]


def test_document_changed_while_staging_blocks_rename_and_recovers(tmp_path, capsys, monkeypatch):
    from gnd.evolve import publication

    args = issue_review(tmp_path, capsys)
    source = FIXTURE / "A.txt"
    copy = tmp_path / "A.txt"
    copy.write_bytes(source.read_bytes())
    args[args.index(source)] = copy
    dest = tmp_path / "out"
    options = [*args, "--destination", dest]
    preview = driver(capsys, *options, "--preview")
    signed = tmp_path / "signed.json"
    signed.write_text(
        json.dumps({**preview["approval_subject"], "actor": "fixture", "scope": "document check"})
    )
    driver(capsys, *options, "--approve", signed)
    with monkeypatch.context() as m:
        write = publication.publish_directory_once

        def change_document(*args, **kwargs):
            inventory = write(*args, **kwargs)
            copy.write_bytes(b"The document changed after approval.")
            return inventory

        m.setattr(publication, "publish_directory_once", change_document)
        driver(capsys, *options, "--publish", expected=3)
    assert not dest.exists()
    driver(capsys, *options, "--recover", expected=3)
    copy.write_bytes(source.read_bytes())
    driver(capsys, *options, "--recover")
    assert project_issue_answers(dest) == json_file(FIXTURE / "expected-source-answers.json")


def test_preview_is_inspectable_without_creating_the_destination_lock(tmp_path, capsys):
    args = issue_review(tmp_path, capsys)
    preview = driver(capsys, *args, "--destination", tmp_path / "preview-only", "--preview")
    assert set(preview["contents"]) == set(preview["files"])
    for name, payload in preview["contents"].items():
        assert hashlib.sha256(payload["utf8"].encode()).hexdigest() == preview["files"][name]
    assert not list(tmp_path.glob(".gnd-consolidation-lock-*"))
    assert "source_membership" in preview["contents"]["occurrences.json"]["utf8"]
    assert len([name for name in preview["files"] if name.endswith("/published-model.txt")]) == 2


def test_fresh_approval_replaces_unpublished_stale_intent(tmp_path, capsys, monkeypatch):
    from gnd.evolve import publication

    a, b, *opts = issue_review(tmp_path, capsys)
    dest = tmp_path / "result"

    def approve(route):
        args = [*route, *opts, "--destination", dest]
        subject = driver(capsys, *args, "--preview")["approval_subject"]
        file = tmp_path / "approval.json"
        file.write_text(json.dumps({**subject, "actor": "R", "scope": "destination restart"}))
        driver(capsys, *args, "--approve", file)
        return args

    first = approve([a, b])

    def stop(*_):
        raise OSError("stop before rename")

    with monkeypatch.context() as m:
        m.setattr(publication, "_rename_noreplace", stop)
        assert "before rename" in driver(capsys, *first, "--publish", expected=3)
    second = approve([b, a])
    driver(capsys, *second, "--publish")
    receipt = json_file(dest / "receipt.json")
    assert receipt["approval"]["route"]["root_order"] == [
        hashlib.sha256(p.read_bytes()).hexdigest() for p in [b, a]
    ]
    journal = json_file(tmp_path / "decisions/consolidation-publications.json")
    assert not journal["intents"] and list(journal["completed"]) == [str(dest)]


def test_refuse_drop_when_rule_requires_the_carried_fact(tmp_path, capsys):
    base = FIXTURE.parents[1] / "CC3/scoped-constraints"
    inputs = [base / "R.json", base / "S.json"]
    _, choices, _ = scenario(tmp_path, capsys, "scoped-constraints")
    path = tmp_path / "mapping.json"
    data = json_file(path)
    for m in data["mappings"][0]["sources"]:
        m["roles"]["opponent"] = {"disposition": "drop", "rationale": "Remove the opponent role."}
    del data["mappings"][0]["players"]["opponent"]
    path.write_text(json.dumps(data))
    opts = ["--mappings", path, "--review-dir", tmp_path / "fresh-review"]
    decide_mapping(capsys, inputs, opts, tmp_path)
    keyfile = tmp_path / "keys.json"
    keyfile.write_text(json.dumps(choices))
    assert "protected source constraint" in driver(
        capsys,
        *inputs,
        *opts,
        "--publication-choices",
        keyfile,
        "--destination",
        tmp_path / "blocked",
        "--preview",
        expected=3,
    )


def test_partial_identity_chain_never_unites_three_sources(tmp_path, capsys):
    args, choices, _ = scenario(tmp_path, capsys, "settings")
    assert len(choices["identity_pairs"]) == 3
    choices["identity_pairs"].pop()
    keyfile = tmp_path / "unproven.json"
    keyfile.write_text(json.dumps(choices))
    assert "transitive" in driver(
        capsys,
        *args,
        "--publication-choices",
        keyfile,
        "--destination",
        tmp_path / "refused",
        "--preview",
        expected=3,
    )


def test_output_never_replaces_an_existing_destination_or_source(tmp_path, capsys):
    args = issue_review(tmp_path, capsys)
    existing = tmp_path / "existing"
    existing.mkdir()
    (existing / "user-file").write_text("kept")
    assert "fresh destination" in driver(
        capsys, *args, "--destination", existing, "--publish", expected=3
    )
    assert (existing / "user-file").read_text() == "kept"
    assert "aliases a source" in driver(
        capsys, *args, "--destination", roots()[0], "--preview", expected=3
    )


@pytest.mark.parametrize("folder", ["inverse", "settings", "equal-percentage"])
def test_control_outputs_agree_on_both_orders_and_union_encodings(tmp_path, capsys, folder):
    args, choices, _ = scenario(tmp_path, capsys, folder)
    start = args.index("--review-dir")
    inputs, opts = args[:start], args[start:]
    decisions = tmp_path / "keys.json"
    decisions.write_text(json.dumps(choices))
    inventories = []
    for i, route in enumerate(publication_routes(tmp_path, inputs)):
        dest = tmp_path / f"destination-{i}"
        preview = approve_and_publish(
            capsys, [*route, *opts, "--publication-choices", decisions], dest, tmp_path
        )
        inventories.append(preview["files"])
    assert all(inventory == inventories[0] for inventory in inventories)


def publication_routes(tmp_path, inputs):
    import base64
    import shutil

    discovered = json.loads(finder(*inputs, "--inventory").stdout)
    envelope = {
        "format": "gnd-consolidation-union",
        "version": 2,
        "roots": [],
        "pins": [],
        "origin_table": discovered["origin_table"],
    }
    pins = {p.parent / e["path"] for p in inputs for e in json_file(p).get("includes", [])}
    for name, paths in [("roots", inputs), ("pins", sorted(pins))]:
        for p in paths:
            shutil.copyfile(p, tmp_path / p.name)
            envelope[name].append(
                {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "path": p.name}
            )
    reference = tmp_path / "ref.json"
    reference.write_text(json.dumps(envelope))
    for row in envelope["roots"] + envelope["pins"]:
        row["base64"] = base64.b64encode((tmp_path / row.pop("path")).read_bytes()).decode()
    inline = tmp_path / "inline.json"
    inline.write_text(json.dumps(envelope))
    return inputs, list(reversed(inputs)), [reference], [inline]


def test_corrected_prose_fixture_keeps_original_observations_and_type_witnesses(tmp_path, capsys):
    fixture = FIXTURE.parents[1] / "CC3/corrected-prose"
    args = issue_review(tmp_path, capsys, fixture)
    dest = tmp_path / "out"
    approve_and_publish(capsys, args, dest, tmp_path)
    basis = json_file(fixture.parent / "fidelity/corrected-prose/basis.json")
    for name in ("model.txt", "population.json", "attributions.json"):
        assert (
            hashlib.sha256((dest / "verbalization" / name).read_bytes()).hexdigest()
            == (basis["inputs"]["merged " + name])
        )
    observed = project_issue_answers(dest, args[:2])
    assert observed == json_file(fixture / "expected-source-answers.json")
    assert {k: v["roles"] for k, v in observed.items()} == {
        k: v["roles"] for k, v in json_file(FIXTURE / "expected-source-answers.json").items()
    }
    for p in args[:2]:
        root = hashlib.sha256(p.read_bytes()).hexdigest()
        target_view = (dest / "views" / root / "published-model.txt").read_text()
        assert ("EnsembleStrategy" if p.stem == "B" else "EvictionMethod") in target_view
        assert ("zero-shot" in target_view) == (p.stem == "A")


def test_mixed_source_provenance_refuses_a_uniform_destination(tmp_path):
    from gnd.evolve.consolidation_inputs import load_bundle
    from gnd.evolve.publication_model import Destination

    a, b = roots()
    other = json_file(b)
    del other["source"]
    (tmp_path / "seed.json").write_bytes((b.parent / "seed.json").read_bytes())
    second = tmp_path / "other.json"
    second.write_text(json.dumps(other))
    with pytest.raises(ValueError, match="mixed source modes"):
        Destination(load_bundle([a, second]), {})


def test_reviewed_type_case_merges_only_contribution_types_and_preserves_comparison_roles(
    tmp_path, capsys
):
    from pathlib import Path

    from gnd.model import load_model
    from gnd.model_index import ModelIndex
    from gnd.model_queries import ordered_declared_roles

    src = FIXTURE.parents[1] / "CC3/corrected-prose"
    case = src.with_name("reviewed-types")
    inputs = [src / "A.json", src / "B.json"]
    choices = json_file(case / "choices.json")
    expected = json_file(case / "expectations.json")
    opts = [
        "--mappings",
        src / "role-proposals.json",
        "--nominations",
        case / "nominations.json",
        "--document",
        src / "A.txt",
        "--document",
        src / "B.txt",
    ]
    args = [*inputs, *opts, "--review-dir", tmp_path / "decisions"]
    output = tmp_path / "out"
    migrated = {**choices, "version": 3, "equivalent_types": [
        {"members": choices["equivalent_types"][0], "display_name": "Work"}
    ]}
    choice_path = tmp_path / "reviewed-choices.json"
    choice_path.write_text(json.dumps(migrated))
    pub = [*args, "--publication-choices", choice_path]
    proofs = []
    groups = json.loads(finder(*inputs, *opts).stdout)["groups"]
    chosen = sorted(
        (g for g in groups if g["signal"] in {"nominated", "proposed-mapping"}),
        key=lambda g: (g["signal"] == "nominated", g["group_id"] in choices["retain_source_roles"]),
    )
    for group in chosen:
        retained = group["group_id"] in choices["retain_source_roles"]
        if retained:
            # Submit the other fact decision first so this is the outstanding leave.
            before = driver(capsys, *pub, "--destination", output, "--preview", expected=3)
            assert "requires a current leave" in before
        if group["signal"] == "nominated":
            assert "approval" in driver(
                capsys, *pub, "--destination", output, "--preview", expected=3
            )
        offer = driver(capsys, *args, "--group-id", group["group_id"])
        fields = {"rationale": "Reviewed the cited type definition and source role signatures."}
        if group["signal"] == "proposed-mapping" and not retained:
            fields["approved_players"] = group["evidence"]["players"]
        decision = submit(
            tmp_path / "decision.json",
            offer,
            "leave" if retained else "accept-correspondence",
            **fields,
        )
        proofs.append(driver(capsys, *args, "--decision", decision)["decision"]["id"])

    preview = approve_and_publish(capsys, pub, output, tmp_path)
    # The archived receipt predates the source-scoped equivalent-type descriptions.

    updated = (
        Path(__file__).parent / "fixtures/consolidation/reviewed-types-description-digests.json"
    )
    assert_reviewed_files(
        preview, json_file(case / "publication-receipt.json")["files"] | json_file(updated)
    )
    assert set(preview["approval_subject"]["decisions"]) == set(proofs)
    for i, route in enumerate(publication_routes(tmp_path, inputs)[1:]):
        other = approve_and_publish(
            capsys, [*route, *pub[len(inputs) :]], tmp_path / f"route-{i}", tmp_path
        )
        assert other["files"] == preview["files"]
    # A smaller subset of a reviewed group has no independent acceptance.
    partial = {**choices, "equivalent_types": [choices["equivalent_types"][0][:2]]}
    bad = tmp_path / "partial.json"
    bad.write_text(json.dumps(partial))
    assert "exact evidence-bearing nomination" in driver(
        capsys,
        *args,
        "--publication-choices",
        bad,
        "--destination",
        tmp_path / "partial",
        "--preview",
        expected=3,
    )
    model = ModelIndex.for_model(load_model(output / "model.orm.json"))
    table = json_file(output / "origin-table.json")
    sources = {hashlib.sha256(p.read_bytes()).hexdigest(): p.stem for p in inputs}
    aliases = {
        f"{sources[r['origin']]}/{r['local_id']}": r["alias"]
        for r in table["sources"]["declarations"]
        if r["origin"] in sources
    }
    targets = {table["aliases"][aliases[name]] for name in expected["equivalence"][0]}
    assert len(targets) == 1
    obj = model.object_type(targets.pop())
    assert {r["name"] for r in obj["description"]["source_definitions"]} == {
        "Work",
        "Publication",
        "Paper",
    }
    assert not any(
        r["scheme"] in choices["equivalent_types"][0]
        for r in json_file(output / "identities.json").values()
    )

    signatures = {}
    for fact in model.iter_fact_types():
        slots = {
            r["role_name"]: model.object_type(r["object_type"])["name"]
            for r in ordered_declared_roles(fact)
        }
        if {"winner", "opponent"} <= slots.keys():
            assert fact["id"] in table["aliases"].values()
            (origin,) = [
                name for name, alias in aliases.items() if table["aliases"][alias] == fact["id"]
            ]
            source, _ = origin.split("/", 1)
            signatures[source] = slots
    assert signatures == {
        r["source"]: {
            "winner": r["winner"],
            "opponent": r["opponent"],
            r["qualifier"].lower(): r["qualifier"],
        }
        for r in expected["allowed_comparisons"]
    }
    assert project_issue_answers(output, inputs) == json_file(src / "expected-source-answers.json")


@pytest.mark.parametrize(
    ("change", "refusal"), [("key", "matching reference"), ("mandatory", "constrained source fact")]
)
def test_entity_equivalence_refuses_a_key_or_constraint_scope_change(tmp_path, change, refusal):
    from gnd.evolve.consolidation_inputs import load_bundle
    from gnd.evolve.publication_model import Destination

    src = FIXTURE.parents[1] / "CC3/corrected-prose"
    (tmp_path / "seed.json").write_bytes((src / "seed.json").read_bytes())
    doc = json_file(src / "B.json")
    del doc["source"]
    paper = next(o for o in doc["object_types"] if o["id"] == "paper")
    if change == "key":
        paper["reference"]["value_type"] = next(
            o["id"] for o in doc["object_types"] if o.get("name") == "Metric"
        )
    else:
        doc["fact_types"].append(
            {
                "id": "catalogued",
                "reading": "{Paper} is catalogued",
                "roles": [{"role_name": "paper", "object_type": "paper"}],
                "constraints": [
                    {
                        "type": "mandatory",
                        "role": "paper",
                        "modality": "alethic",
                        "status": "confirmed",
                        "source": "explicit",
                        "provenance": {"user_quote": "Every Paper is catalogued."},
                    }
                ],
            }
        )
    (tmp_path / "B.json").write_text(json.dumps(doc))
    first = json_file(src / "A.json")
    del first["source"]
    (tmp_path / "A.json").write_text(json.dumps(first))
    bundle = load_bundle([tmp_path / "A.json", tmp_path / "B.json"])
    members = [
        r["alias"]
        for r in bundle.table["declarations"]
        if r["local_id"] in {"work", "paper", "publication"}
    ]
    with pytest.raises(ValueError, match=refusal):
        Destination(bundle, {}, [{"members": members}])


@pytest.mark.parametrize("modality", ["alethic", "deontic"])
@pytest.mark.parametrize("covered", [False, True])
def test_root_mandatory_over_shared_player_requires_source_scope(
    tmp_path, capsys, modality, covered
):
    base = FIXTURE.parents[1] / "CC3/scoped-constraints"
    seed = {"version": 1, "object_types": json_file(base / "R.json")["object_types"]}
    seed_path = tmp_path / "seed.json"
    seed_path.write_text(json.dumps({**seed, "fact_types": []}))
    pin = hashlib.sha256(seed_path.read_bytes()).hexdigest()
    inputs = []
    for label in ("R", "S"):
        source = json_file(base / (label + ".json"))
        source.update(
            version=5,
            object_types=[],
            includes=[{"id": "seed", "path": "seed.json", "sha256": pin}],
        )
        fact = source["fact_types"][0]
        fact.pop("constraints", None)
        if label == "R":
            fact["constraints"] = [
                {
                    "type": "mandatory",
                    "role": role,
                    "source": "explicit",
                    "status": "confirmed",
                    "modality": modality,
                    "provenance": {"user_quote": "Every method participates on both sides."},
                }
                for role in ("winner", "opponent")
            ]
            fact["sample_population"] = [{"winner": "Alpha", "opponent": "Alpha"}]
            if covered:
                fact["sample_population"].append({"winner": "Beta", "opponent": "Beta"})
        else:
            fact["sample_population"] = [{"winner": "Beta", "opponent": "Beta"}]
        path = tmp_path / (label + ".json")
        path.write_text(json.dumps(source))
        inputs.append(path)
    args, choices, members = scenario(tmp_path, capsys, "scoped-constraints", use_inputs=inputs)
    choices["identity_pairs"] = []
    if covered:
        left, right = [
            {
                "origin": hashlib.sha256(path.read_bytes()).hexdigest(),
                "fact": member["fact"],
                "row": row,
                "role": "winner",
            }
            for path, member, row in zip(inputs, members, (1, 0), strict=True)
        ]
        choices["identity_pairs"].append(
            {"left": left, "right": right, "rationale": "The two Beta records denote one method."}
        )
    choices_path = tmp_path / "choices.json"
    choices_path.write_text(json.dumps(choices))
    dest = tmp_path / "out"
    error = driver(
        capsys,
        *args,
        "--publication-choices",
        choices_path,
        "--destination",
        dest,
        "--preview",
        expected=3,
    )
    _, marker, payload = error.partition("merged-population trials: ")
    assert marker
    trials = json.loads(payload)["widenings"]
    assert len(trials) == len({trial["constraint_ref"] for trial in trials}) == 2
    expected = "pass" if covered else {"alethic": "fail", "deontic": "warning"}[modality]
    for trial in trials:
        assert trial["constraint_type"] == "mandatory" and trial["modality"] == modality
        assert trial["source_root"] == hashlib.sha256(inputs[0].read_bytes()).hexdigest()
        assert trial["verdict"] == expected
        if not covered:
            assert trial["offending_facts"] == ["Beta"]
    assert not dest.exists()


def test_mutated_included_vocabulary_refuses_verbalization():
    from gnd.model import load_model
    from gnd.verbalize_population import PopulationVerbalizationError, validate_model_object

    model = load_model(FIXTURE / "A.json")
    validate_model_object(model)
    model.fact_types[0]["reading"] += " changed"
    with pytest.raises(PopulationVerbalizationError, match="verified vocabulary"):
        validate_model_object(model)


def test_publication_refuses_destination_with_linked_parent(tmp_path, capsys):
    args = issue_review(tmp_path, capsys)
    parent = tmp_path / "parent"
    parent.mkdir()
    link = tmp_path / "alias"
    link.symlink_to(parent, target_is_directory=True)
    error = driver(capsys, *args, "--destination", link / "out", "--preview", expected=3)
    assert error and not list(parent.iterdir())


def carried_key_sources(tmp_path, suffix, *, entity=True, rules=(), root_rule=None):
    from ruamel.yaml import YAML

    inputs = []
    for label in ("A", "B"):
        objects = [{"id": "code", "kind": "value", "name": "Code", "primitive": "String"}]
        player = "code"
        if not entity:
            objects[0]["reference"] = {
                "mode": "unit-based",
                "unit": "minutes",
                "measure_type": "duration",
            }
        if entity:
            objects.append(
                {
                    "id": "item",
                    "kind": "entity",
                    "name": "Item",
                    "reference": {"mode": "popular", "value_type": "code"},
                }
            )
            player = "item"
        row = {"item": label, "category": "X", "value": "one"}
        roles = [
            {"role_name": key, "object_type": player if key == "item" else "code"} for key in row
        ]
        fact = {
            "id": "assignment",
            "roles": roles,
            "reading": "{Item:item} has {Code:category} of {Code:value}"
            if entity
            else "{Code:item} has {Code:category} of {Code:value}",
            "sample_population": [row],
        }
        model = {"version": 1, "model_id": label, "object_types": objects, "fact_types": [fact]}
        if label == "A":
            fact["constraints"] = list(rules)
            if root_rule:
                model["constraints"] = [root_rule]
        path = tmp_path / f"{label}.{suffix}"
        if suffix == "yaml":
            YAML().dump(model, path)
        else:
            path.write_text(json.dumps(model))
        inputs.append(path)
    return inputs


def key_constraint(**fields):
    return dict(
        modality="alethic",
        status="confirmed",
        source="explicit",
        provenance={"user_quote": "The source states the rule."},
        **fields,
    )


def reviewed_key_args(tmp_path, capsys, inputs, names, mapping=None):
    report = json.loads(finder(*inputs, "--inventory").stdout)
    declarations = report["origin_table"]["declarations"]
    members = [[d["alias"] for d in declarations if d["local_id"] == name] for name in names]
    nominations = tmp_path / "nom.json"
    nominations.write_text(
        json.dumps(
            {
                "version": 2,
                "subject": report["subject"],
                "groups": [
                    {
                        "relation": "equivalent",
                        "members": pair,
                        "rationale": "The two declarations agree.",
                        "evidence": [
                            {"member": a, "declaration": a, "bearing": "supports"} for a in pair
                        ],
                    }
                    for pair in members
                ],
            }
        )
    )
    opts = ["--nominations", nominations]
    if mapping:
        opts.extend(["--mappings", mapping])
    groups = json.loads(finder(*inputs, *opts).stdout)["groups"]
    args = [*inputs, "--review-dir", tmp_path / "review", *opts]
    if mapping:
        decide_mapping(capsys, inputs, args[len(inputs) :], tmp_path)
    for group in groups:
        if group["signal"] == "nominated":
            offer = driver(capsys, *args, "--group-id", group["group_id"])
            decision = submit(
                tmp_path / "decision.json",
                offer,
                "accept-correspondence",
                rationale="Reviewed matching source declarations.",
            )
            driver(capsys, *args, "--decision", decision)
    choices = tmp_path / "choices.json"
    choices.write_text(
        json.dumps(
            {
                "version": 2,
                "subject": report["subject"],
                "identity_pairs": [],
                "same_results": [],
                "lift_constraints": [],
                "retain_source_roles": [],
                "equivalent_types": members,
            }
        )
    )
    return [*args, "--publication-choices", choices]


@pytest.mark.parametrize(
    ("suffix", "entity", "key"),
    [
        ("json", True, []),
        ("json", True, ["item"]),
        ("yaml", False, ["item", "category"]),
    ],
)
def test_carried_key_after_reviewed_equivalence(tmp_path, capsys, suffix, entity, key):
    from gnd.checker import check
    from gnd.model import load_model
    from gnd.population import load_population_bytes

    rules = [key_constraint(type="uniqueness", roles=key)] if key else []
    inputs = carried_key_sources(tmp_path, suffix, entity=entity, rules=rules)
    args = reviewed_key_args(tmp_path, capsys, inputs, ("code", "item") if entity else ("code",))
    out = tmp_path / "out"
    approve_and_publish(capsys, args, out, tmp_path)
    for path in inputs:
        origin = hashlib.sha256(path.read_bytes()).hexdigest()
        assert json_file(out / "views" / origin / "projections.json")["assignment"] == [
            {"item": path.stem, "category": "X", "value": "one"}
        ]
    if not key:
        return
    model = load_model(out / "model.orm.json")
    population = json_file(out / "population.json")
    (fact,) = (f for f in model.fact_types if f.get("constraints"))
    assert fact["constraints"][0]["roles"] == key
    rows = population["facts"][fact["id"]]

    def verdict():
        pop = load_population_bytes(json.dumps(population).encode(), source="pop.json", model=model)
        (result,) = check(model, pop).verdicts
        return result.verdict

    assert verdict() == "pass"
    if len(key) == 2:
        rows.append(dict(rows[0], category="Y"))
        assert verdict() == "pass"
    rows.append(dict(rows[0], value="two"))
    assert verdict() == "fail"


@pytest.mark.parametrize(
    "case", ["mandatory-first", "mandatory-last", "external", "range", "units", "collision"]
)
def test_carried_key_rejects_unsafe_equivalence(tmp_path, capsys, case):
    unique = key_constraint(type="uniqueness", roles=["item"])
    rules = [unique]
    root_rule = None
    refusal = "constrained source fact"
    if case.startswith("mandatory-"):
        mandatory = key_constraint(type="mandatory", role="item")
        rules = [mandatory, unique] if case == "mandatory-first" else [unique, mandatory]
    elif case == "external":
        root_rule = key_constraint(
            type="uniqueness",
            scope="external",
            role_refs=[{"fact_type": fact, "role": "item"} for fact in ("assignment", "other")],
        )
    elif case == "range":
        root_rule = key_constraint(type="value", object_type="code", allowed=["A", "one", "X"])
    entity = case not in {"range", "units"}
    inputs = carried_key_sources(tmp_path, "json", entity=entity, rules=rules, root_rule=root_rule)
    if case == "external":
        model = json_file(inputs[0])
        model["object_types"].append(
            {"id": "score", "kind": "value", "primitive": "String", "name": "Score"}
        )
        model["fact_types"][0]["roles"][2]["object_type"] = "score"
        model["fact_types"][0]["reading"] = "{Item:item} has {Code:category} of {Score:value}"
        model["fact_types"].append(
            {
                "id": "other",
                "reading": "{Item} qualifies",
                "roles": [{"role_name": "item", "object_type": "item"}],
            }
        )
        inputs[0].write_text(json.dumps(model))
    if case in {"units", "collision"}:
        model = json_file(inputs[1])
        if case == "units":
            model["object_types"][0]["reference"] = {
                "mode": "unit-based",
                "unit": "seconds",
                "measure_type": "duration",
            }
            refusal = "matching reference and declaration semantics"
        else:
            model["fact_types"][0]["sample_population"][0]["item"] = "A"
            refusal = "explicit identity approval"
        inputs[1].write_text(json.dumps(model))
    args = reviewed_key_args(tmp_path, capsys, inputs, ("code", "item") if entity else ("code",))
    out = tmp_path / "out"
    assert refusal in driver(capsys, *args, "--destination", out, "--preview", expected=3)
    assert not out.exists()


def test_carried_key_excludes_mapped_fact_even_if_mapping_is_selected_later(tmp_path):
    from gnd.evolve.consolidation_inputs import load_bundle
    from gnd.evolve.publication_model import Destination

    inputs = carried_key_sources(
        tmp_path, "json", entity=False, rules=[key_constraint(type="uniqueness", roles=["item"])]
    )
    bundle = load_bundle(inputs)
    members = [s.aliases["code"] for s in bundle.sources]
    group = {
        "group_id": "reviewed-code",
        "members": members,
        "assessment": {"rationale": "Same code type."},
    }
    source_a = next(
        s for s in bundle.sources if s.sha256 == hashlib.sha256(inputs[0].read_bytes()).hexdigest()
    )
    alias = source_a.aliases["assignment"]
    with pytest.raises(ValueError, match="constrained source fact"):
        Destination(bundle, {}, [group], mapped_fact_aliases=[alias])
    dest = Destination(bundle, {}, [group])
    with pytest.raises(ValueError, match="constrained source fact"):
        dest.build([{"members": [alias]}])


@pytest.mark.parametrize(("restricted", "on_mapping"), [(False, True), (True, True), (True, False)])
def test_carried_key_with_reviewed_mapping(tmp_path, capsys, restricted, on_mapping):
    inputs = simple_sources(tmp_path)
    for path in inputs:
        doc = json_file(path)
        for fact in doc["fact_types"]:
            for row in fact["sample_population"]:
                for role in row:
                    row[role] = path.stem + row[role]
        if path == inputs[0]:
            rule = key_constraint(type="uniqueness", roles=["work"])
            if on_mapping:
                doc["fact_types"][0]["constraints"] = [rule]
            else:
                doc["fact_types"].append(
                    {
                        "id": "catalog",
                        "roles": [{"role_name": "work", "object_type": "name"}],
                        "reading": "{Name} is catalogued",
                        "constraints": [rule],
                        "sample_population": [{"work": "catalogue entry"}],
                    }
                )
        path.write_text(json.dumps(doc))
    mapping = make_mapping(
        tmp_path / "map.json", inputs, restriction="paper" if restricted else None
    )
    args = reviewed_key_args(tmp_path, capsys, inputs, ("name",), mapping=mapping)
    out = tmp_path / "out"
    if on_mapping:
        assert "constrained source fact" in driver(
            capsys, *args, "--destination", out, "--preview", expected=3
        )
        assert not out.exists()
    else:
        approve_and_publish(capsys, args, out, tmp_path)


@pytest.mark.parametrize("include_seed", [False, True, "nested"])
def test_publication_keeps_review_notes_in_source_views(tmp_path, capsys, include_seed):
    inputs = carried_key_sources(tmp_path, "json")
    shared = {"text": "Check units.", "rationale": "Quoted in the seed."}
    pin = tmp_path / "seed.json"
    pin.write_text(
        json.dumps({"version": 1, "object_types": [], "fact_types": [], "deontic_notes": [shared]})
    )
    pin_sha = hashlib.sha256(pin.read_bytes()).hexdigest()
    edge = {"id": "base", "path": pin.name, "sha256": pin_sha}
    if include_seed == "nested":
        directory = tmp_path.joinpath(*(["d"] * 31))
        directory.mkdir(parents=True)
        child = directory / "Source0.json"
        child.write_bytes(pin.read_bytes())
        middle = directory / "higher.JSON"
        middle.write_text("---\n" + json.dumps({"version": 5, "includes": [{**edge, "path": child.name}]}))
        edge = {"id": "base", "path": middle.relative_to(tmp_path).as_posix(),
                "sha256": hashlib.sha256(middle.read_bytes()).hexdigest()}
    expected = {}
    for path in inputs:
        root = json_file(path)
        own = [{"text": path.stem}, shared, shared] if path == inputs[0] else []
        root["deontic_notes"] = own
        if include_seed:
            root.update(version=6 if include_seed == "nested" else 5, includes=[edge])
        path.write_text(json.dumps(root))
        origin = hashlib.sha256(path.read_bytes()).hexdigest()
        expected[origin] = [
            {"owner_sha256": origin, "address": f"$.deontic_notes[{i}]", "note": note}
            for i, note in enumerate(own)
        ]
        if include_seed:
            expected[origin].append(
                {"owner_sha256": pin_sha, "address": "$.deontic_notes[0]", "note": shared}
            )
    args = reviewed_key_args(tmp_path, capsys, inputs, ("code", "item"))
    out = tmp_path / "out"
    preview = approve_and_publish(capsys, args, out, tmp_path)
    assert "deontic_notes" not in json_file(out / "model.orm.json")
    receipt = json_file(out / "receipt.json")
    for origin, notes in expected.items():
        name = f"views/{origin}/deontic-notes.json"
        if not notes:
            assert name not in preview["files"]
            continue
        assert json_file(out / name) == notes
        assert preview["files"][name] == receipt["files"][name]
    driver(capsys, *args, "--destination", out, "--recover")
    first_origin = next(iter(expected))
    (out / "views" / first_origin / "deontic-notes.json").write_text("[]")
    assert "differs" in driver(capsys, *args, "--destination", out, "--recover", expected=3)
