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


def issue_review(tmp_path, capsys):
    review = tmp_path / "decisions"
    args = [
        *roots(),
        "--review-dir",
        review,
        "--mappings",
        FIXTURE / "role-proposals.json",
        "--document",
        FIXTURE / "A.txt",
        "--document",
        FIXTURE / "B.txt",
    ]
    report = json.loads(finder(*roots(), *args[4:]).stdout)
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
    sources = {p.stem: hashlib.sha256(p.read_bytes()).hexdigest() for p in roots()}
    aliases = {
        (d["origin"], d["local_id"]): d["alias"] for d in report["origin_table"]["declarations"]
    }

    def witness(label, fact, row, role):
        return {
            "origin": sources[label],
            "fact": aliases[sources[label], fact],
            "row": row,
            "role": role,
        }

    # Approve Alpha and Theta across the two original reports individually.
    pairs = [
        (witness("A", "beats", 0, "winner"), witness("B", "metric", 0, "method")),
        (witness("A", "beats", 0, "opponent"), witness("B", "beats", 1, "winner")),
    ]
    choices = {
        "version": 1,
        "subject": report["subject"],
        "identity_pairs": [
            {
                "left": left,
                "right": right,
                "rationale": "Reviewed matching Method keys across the fixture reports.",
            }
            for left, right in pairs
        ],
        "same_results": [],
        "lift_constraints": [],
    }
    file = tmp_path / "issue-keys.json"
    file.write_text(json.dumps(choices))
    return [*args, "--publication-choices", file]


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
    receipt = (dest / "receipt.json").read_bytes()
    driver(capsys, *args, "--destination", dest, "--recover")
    assert (dest / "receipt.json").read_bytes() == receipt


def project_issue_answers(dest):
    """Follow target fact/row/role bindings. Source copies cannot answer this oracle."""
    model = json_file(dest / "model.orm.json")
    facts = {f["id"]: f for f in model["fact_types"]}
    sources = {hashlib.sha256(p.read_bytes()).hexdigest(): p.stem for p in roots()}
    translations = json_file(dest / "identities.json")
    observed = {}
    for occurrence in json_file(dest / "occurrences.json"):
        origin = occurrence["origin"]
        values = {}
        for binding in occurrence["bindings"]:
            row = facts[binding["target_fact"]]["sample_population"][binding["target_row"]]
            if binding.get("result_role"):
                assert row[binding["result_role"]] == occurrence["result"]
            value = row[binding["target_role"]]
            if binding.get("identity"):
                entry = translations[binding["identity"]]
                assert entry["origin"] == origin and entry["target_value"] == value
                value = entry["source_value"]
            values[binding["source_role"]] = value
        observed[f"{sources[origin]}/{occurrence['fact']}/{occurrence['row']}"] = {
            "roles": values,
            "span": occurrence["span"],
        }
    return observed


def scenario(tmp_path, capsys, folder, *, use_inputs=None):
    import itertools

    names = {
        "inverse": ["I", "J"],
        "equal-percentage": ["P", "Q"],
        "settings": ["K", "L", "M"],
        "scoped-constraints": ["R", "S"],
    }[folder]
    base = FIXTURE.parents[1] / "CC3" / folder
    inputs = use_inputs or [base / (n + ".json") for n in names]
    report = json.loads(finder(*inputs, "--inventory").stdout)
    source_alias = {(d["origin"], d["local_id"]): d["alias"] for d in report["inventory"]}
    members, players, witnesses = [], {}, {}
    for path in inputs:
        src = json_file(path)
        origin = hashlib.sha256(path.read_bytes()).hexdigest()
        (fact,) = src["fact_types"]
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
    args = [*inputs, "--review-dir", tmp_path / "review", "--mappings", mapfile]
    for name in names:
        if (base / (name + ".txt")).exists():
            args.extend(["--document", base / (name + ".txt")])
    q = finder(*inputs, "--mappings", mapfile)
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
    assert "source_witnesses" in error and '"verdict":"fail"' in error
    assert not dest.exists()


def test_every_route_needs_a_destination_approval(tmp_path, capsys):
    a, b, *opts = issue_review(tmp_path, capsys)
    routes = [[a, b], [b, a], [FIXTURE / "union-reference.json"], [FIXTURE / "union-inline.json"]]
    approvals = []
    for i, route in enumerate(routes):
        dest = tmp_path / str(i)
        args = [*route, *opts, "--destination", dest]
        preview = driver(capsys, *args, "--preview")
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


@pytest.mark.parametrize("interruption", ["before-rename", "after-rename", "completion-write"])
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

        m.setattr(publication, "_rename_noreplace", interrupted_rename)
        m.setattr(publication, "publish_leaf_atomic", interrupted_save)
        assert "interruption" in driver(capsys, *options, "--publish", expected=3)
    assert dest.exists() == (interruption != "before-rename")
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


def test_restricted_authorship_recovers_broader_view(tmp_path, capsys):
    inputs = simple_sources(tmp_path)
    for p in inputs:
        doc = json_file(p)
        # Distinct source keys allow separate authorship without an identity choice.
        for fact in doc["fact_types"]:
            for row in fact["sample_population"]:
                for role in row:
                    row[role] = p.stem + "-" + row[role]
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
    assert len([o for o in occurrences if o["fact"] == "authored" and not o["result"]]) == 1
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


def test_source_attached_seed_rule_does_not_constrain_other_root(tmp_path, capsys):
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
