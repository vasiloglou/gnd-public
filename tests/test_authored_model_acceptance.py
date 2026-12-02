"""Public AC4 workload for the seven reported authored-model equivalences."""

import hashlib
import json
from collections import Counter
from copy import deepcopy
from itertools import combinations
from pathlib import Path

import pytest
from ruamel.yaml import YAML
from support.cli_runner import run_main
from test_cross_model_consolidation import driver, finder, submit

from gnd.address import positional_constraint_ref
from gnd.checker import check, structured_extension_view
from gnd.model import _derivation_atoms, load_model
from gnd.model_index import ModelIndex
from gnd.population import load_population_bytes

FIXTURE = Path(__file__).parent / "fixtures/consolidation/authored-roots"
EXPECTED = json.loads((FIXTURE / "expected.json").read_bytes())
GROUPS = EXPECTED["groups"]
ALL = tuple(GROUPS)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    return path


def route(folder, capsys, selected, order="ABC", *, fixture=FIXTURE, mapping=False):
    folder.mkdir(exist_ok=True)
    inputs = [fixture / f"{label}.yaml" for label in order]
    docs = [v for label in order for v in ("--document", fixture / f"{label}.txt")]
    query = [*inputs, *docs]
    result = finder(*query, "--inventory")
    assert result.returncode == 0, result.stderr
    inventory = json.loads(result.stdout)
    subject = inventory["subject"]
    origins = {digest(path): path.stem for path in inputs}
    coords = {
        (origins[r["origin"]], r["local_id"]): r["alias"]
        for r in inventory["origin_table"]["declarations"]
        if r["origin"] in origins
    }
    origins_by_label = {label: sha for sha, label in origins.items()}
    named_types = {
        (path.stem, obj["name"]): obj["id"]
        for path in inputs
        for obj in ModelIndex.for_model(load_model(path)).object_types_by_id().values()
    }
    members = {
        k: [coords[label, named_types[label, name]] for label, name in GROUPS[k].items()]
        for k in selected
    }
    nominations = [
        {
            "members": group,
            "relation": "equivalent",
            "rationale": f"Reviewed public analogue for {k}.",
            "evidence": [{"declaration": a, "member": a, "bearing": "supports"} for a in group],
        }
        for k, group in members.items()
    ]
    query.extend(
        [
            "--nominations",
            save(
                folder / "nominations.json",
                {"version": 2, "subject": subject, "groups": nominations},
            ),
        ]
    )

    def row(label, local):
        return {"origin": origins_by_label[label], "fact": coords[label, local], "row": 0}

    same_results = []
    if mapping:
        proposal = {
            "target": "catalogue entry",
            "rationale": "Both papers report the same listed entry.",
            "sources": [
                {
                    "fact": coords[label, "listed"],
                    "roles": {"entry": {"disposition": "role", "target": "entry"}},
                }
                for label in "AB"
            ],
            "players": {"entry": "catalogue key"},
        }
        query.extend(
            [
                "--mappings",
                save(
                    folder / "mapping.json",
                    {"version": 2, "subject": subject, "mappings": [proposal]},
                ),
            ]
        )
        same_results = [[row(label, "listed") for label in "AB"]]
    report = finder(*query)
    assert report.returncode == 0, report.stderr
    offers = [
        g
        for g in json.loads(report.stdout)["groups"]
        if g["signal"] in ("proposed-mapping", "nominated")
    ]
    assert len(offers) == len(selected) + int(mapping)
    args = [*query, "--review-dir", folder / "review"]
    driver(capsys, *args)
    pairs = (
        [
            {
                "left": {**row(a, "measurement"), "role": "work"},
                "right": {**row(b, "measurement"), "role": "work"},
                "rationale": "W1 denotes the same work.",
            }
            for a, b in combinations("ABC", 2)
        ]
        if "work" in selected
        else []
    )
    shared_names = {"work": "Scholarly Work", "backend": "Language Model"}
    choices = {
        "version": 3,
        "subject": subject,
        "identity_pairs": pairs,
        "same_results": same_results,
        "retain_source_roles": [],
        "lift_constraints": [],
        "equivalent_types": [
            {"members": group, **({"display_name": shared_names[k]} if k in shared_names else {})}
            for k, group in members.items()
        ],
    }
    opts = [
        *args,
        "--publication-choices",
        save(folder / "choices.json", choices),
        "--destination",
        folder / "out",
    ]
    error = driver(capsys, *opts, "--preview", expected=3)
    assert "current correspondence approval" in error, error
    assert not (folder / "out").exists()
    for g in offers:
        offer = driver(capsys, *args, "--group-id", g["group_id"])
        extra = (
            {"approved_players": g["evidence"]["players"]}
            if g["signal"] == "proposed-mapping"
            else {}
        )
        decision = submit(
            folder / "decision.json",
            offer,
            "accept-correspondence",
            rationale="Same source meaning.",
            **extra,
        )
        driver(capsys, *args, "--decision", decision)
    return opts, coords, members


def publish(folder, capsys, opts, monkeypatch=None):
    subject = driver(capsys, *opts, "--preview")["approval_subject"]
    auth = save(
        folder / "approval.json",
        {**subject, "actor": "fixture-reviewer", "scope": "AC4 acceptance"},
    )
    wrong = folder / "wrong"
    assert "exact" in driver(capsys, *opts[:-1], wrong, "--approve", auth, expected=3)
    assert not wrong.exists()
    driver(capsys, *opts, "--approve", auth)
    if monkeypatch:
        from gnd.evolve import publication

        rename = publication._rename_noreplace

        def interrupt(*args, **kwargs):
            rename(*args, **kwargs)
            raise OSError("AC4 interruption after rename")

        with monkeypatch.context() as m:
            m.setattr(publication, "_rename_noreplace", interrupt)
            assert "interruption" in driver(capsys, *opts, "--publish", expected=3)
    else:
        driver(capsys, *opts, "--publish")
    dest = folder / "out"
    hashes = {p.relative_to(dest).as_posix(): digest(p) for p in dest.rglob("*") if p.is_file()}
    first = driver(capsys, *opts, "--recover")
    assert first == driver(capsys, *opts, "--recover")
    assert hashes == {
        p.relative_to(dest).as_posix(): digest(p) for p in dest.rglob("*") if p.is_file()
    }
    ledger = read(folder, "review/consolidation-publications.json")
    assert list(ledger["completed"]) == [str(dest)] and not ledger["intents"]
    assert not list(folder.glob(".gnd-consolidation-stage-*"))
    save(folder / "evidence.json", {"preview": subject, "receipt": first, "artifacts": hashes})
    return dest


def read(dest, name):
    return json.loads((dest / name).read_bytes())


def assert_equivalences(dest, coords, members):
    aliases = read(dest, "origin-table.json")["aliases"]
    expected = {a: frozenset(g) for g in members.values() for a in g}
    index = ModelIndex.for_model(load_model(dest / "model.orm.json"))
    assert all(index.object_type(aliases[a]) is not None for a in expected)
    for a in coords.values():
        assert {b for b in coords.values() if aliases[a] == aliases[b]} == expected.get(a, {a})


@pytest.fixture(autouse=True)
def immutable_sources():
    before = {p: digest(p) for p in FIXTURE.iterdir() if p.is_file()}
    yield
    assert all(digest(p) == h for p, h in before.items())


@pytest.mark.parametrize("group", ALL)
def test_one_equivalence(tmp_path, capsys, group):
    opts, coords, members = route(tmp_path, capsys, [group])
    dest = publish(tmp_path, capsys, opts)
    assert_equivalences(dest, coords, members)
    save(
        tmp_path / "observations.json",
        inspect_publication(dest, coords, mapping=False, shared_work=group == "work"),
    )


def test_combined(tmp_path, capsys, monkeypatch):
    snapshots = []
    for order in ("ABC", "CBA"):
        folder = tmp_path / order
        opts, coords, members = route(folder, capsys, ALL, order, mapping=True)
        dest = publish(folder, capsys, opts, monkeypatch if order == "CBA" else None)
        assert_equivalences(dest, coords, members)
        snapshots.append(inspect_publication(dest, coords, mapping=True, shared_work=True))
        save(folder / "observations.json", snapshots[-1])
    assert snapshots[0] == snapshots[1]
    assert (
        read(tmp_path, "ABC/approval.json")["preview_sha256"]
        != read(tmp_path, "CBA/approval.json")["preview_sha256"]
    )


def population(model, facts):
    payload = {
        "population": {"model": "model.orm.json", "source": "fixture", "covers": sorted(facts)},
        "facts": facts,
    }
    return load_population_bytes(
        json.dumps(payload).encode(), source="acceptance.json", model=model
    )


def freeze(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def bag(rows):
    return Counter(tuple(sorted(row.items())) for row in rows)


def assert_recovered_rule(rule, inverse, original):
    copy = deepcopy(rule)
    for clause in (copy, *copy.get("clauses", ())):
        for _, atom, _ in _derivation_atoms(clause):
            atom["fact_type"] = inverse[atom["fact_type"]]
    assert copy == original
    return copy


def assert_witnesses(observed, expected):
    assert Counter(map(freeze, observed)) == Counter(map(freeze, expected))


def inspect_publication(dest, coords, *, mapping, shared_work):
    aliases = read(dest, "origin-table.json")["aliases"]
    origin = {digest(FIXTURE / f"{label}.yaml"): label for label in "ABC"}
    model = load_model(dest / "model.orm.json")
    index = ModelIndex.for_model(model)
    facts = read(dest, "population.json")["facts"]
    occurrences = read(dest, "occurrences.json")
    attributions = read(dest, "verbalization/attributions.json")
    wanted = []
    normalized = {}
    targets = {}
    expected_checks = []
    dest_verdicts = check(model, population(model, facts)).verdicts

    pinned = ModelIndex.for_model(load_model(FIXTURE / "seed.yaml")).object_types_by_id()

    def role_player(label, local):
        if (label, local) in coords:
            return aliases[coords[label, local]]
        assert local in pinned and index.object_type(local) == pinned[local]
        return local

    def coord(w):
        return [origin[w["origin"]], w["fact"], w["row"], w["span_index"], w["span"]]

    for sha, label in origin.items():
        source = load_model(FIXTURE / f"{label}.yaml")
        src_index = ModelIndex.for_model(source)
        names = {f["id"]: aliases[coords[label, f["id"]]] for f in src_index.iter_fact_types()}
        inverse = {v: k for k, v in names.items()}
        expect = EXPECTED["rows"][label]
        projection = read(dest, f"views/{sha}/projections.json")
        assert projection == {k: v for k, v in expect.items() if v}
        normalized[label] = {"projection": projection, "rules": {}, "answers": {}, "checks": {}}
        for f in src_index.iter_fact_types():
            local = f["id"]
            assert f["sample_population"] == expect[local]
            for loc in f["provenance"].get("sample_spans", []):
                wanted.append([label, local, loc["row"], 0, loc["span"]])
            if mapping and local == "listed":
                continue
            target = names[local]
            targets[label, local] = target
            published_fact = index.fact_type(target)
            assert [(r["role_name"], r["object_type"]) for r in published_fact["roles"]] == [
                (r["role_name"], role_player(label, r["object_type"])) for r in f["roles"]
            ]
            assert bag(facts[target]) == bag(expect[local])
            if rule := f.get("derivation_rule"):
                published = index.fact_type(target)["derivation_rule"]
                actual = assert_recovered_rule(published, inverse, rule)
                dependencies = [inverse[v] for v in published_fact.get("depends_on", [])]
                assert dependencies == f.get("depends_on", [])
                normalized[label]["rules"][local] = {"rule": actual, "depends_on": dependencies}
                if local == "rate":
                    altered = deepcopy(published)
                    altered["head"]["value"]["args"][1] += 1
                    mutated = model.model_copy(deep=True)
                    next(f for f in mutated.fact_types if f["id"] == target)["derivation_rule"] = (
                        altered
                    )
                    changed_rule_view = structured_extension_view(
                        mutated, population(mutated, facts)
                    )
                    assert bag(changed_rule_view.facts[target]) == bag(expect[local])
                    with pytest.raises(AssertionError):
                        assert_recovered_rule(altered, inverse, rule)
        for changed in (False, True):
            original = deepcopy(expect)
            merged = deepcopy(facts)
            if changed:
                merged[aliases[coords["A", "measurement"]]][0]["numerator"] = 2
                if label == "A":
                    original["measurement"][0]["numerator"] = 2
            source_ext = structured_extension_view(source, population(source, original))
            dest_ext = structured_extension_view(model, population(model, merged))
            for local in normalized[label]["rules"]:
                answers = list(map(dict, dest_ext.facts[names[local]]))
                expected = expect[local]
                if changed and label == "A" and local in ("rate", "qualifies"):
                    expected = [{"work": "W1", "value": 1}] if local == "rate" else []
                if changed and label == "A" and local == "unqualified":
                    expected = [{"work": "W1"}]
                assert (
                    bag(expected) == bag(answers) == bag(list(map(dict, source_ext.facts[local])))
                )
                normalized[label]["answers"][f"{int(changed)}/{local}"] = answers
        source_verdicts = check(source, population(source, expect)).verdicts
        checks = EXPECTED["checks"][label]
        source_checks = []
        for local, verdicts in checks.items():
            for pos, verdict in enumerate(verdicts):
                source_ref = positional_constraint_ref(local, pos)
                source_checks.append((source_ref, verdict))
                expected_checks.append((positional_constraint_ref(names[local], pos), verdict))
                normalized[label]["checks"][source_ref] = verdict
        assert Counter((v.constraint_ref, v.verdict) for v in source_verdicts) == Counter(
            source_checks
        )
        dirty = deepcopy(facts)
        dirty[names["measurement"]].append({"work": "W1", "numerator": 100, "denominator": 2})
        failed = [
            v.constraint_ref
            for v in check(model, population(model, dirty)).verdicts
            if v.verdict == "fail"
        ]
        assert positional_constraint_ref(names["measurement"], 0) in failed
    assert Counter((v.constraint_ref, v.verdict) for v in dest_verdicts) == Counter(expected_checks)
    observed = [coord(w) for w in occurrences]
    attributed = [coord(w) for row in attributions for w in row["source_occurrences"]]
    assert_witnesses(observed, wanted)
    assert_witnesses(attributed, wanted)
    incomplete = list(attributed)
    incomplete.remove(next(w for w in incomplete if w[:2] == ["B", "listed"]))
    with pytest.raises(AssertionError):
        assert_witnesses(incomplete, wanted)
    for w in occurrences:
        label = origin[w["origin"]]
        row = EXPECTED["rows"][label][w["fact"]][w["row"]]
        bindings = w["bindings"]
        assert not w["drops"]
        values = {
            b["source_role"]: facts[b["target_fact"]][b["target_row"]][b["target_role"]]
            for b in bindings
        }
        assert values == row
        if not mapping or w["fact"] != "listed":
            assert all(
                b["target_fact"] == targets[label, w["fact"]]
                and b["target_role"] == b["source_role"]
                for b in bindings
            )
    shared = [r for r in attributions if len(r["source_occurrences"]) > 1]
    target_ids = set(targets.values())
    if mapping:
        assert len(shared) == 1
        mapped = shared[0]
        assert {(origin[w["origin"]], w["fact"]) for w in mapped["source_occurrences"]} == {
            ("A", "listed"),
            ("B", "listed"),
        }
        assert (
            len(facts[mapped["target_fact"]]) == 1
            and facts[mapped["target_fact"]][0]["entry"] == "shared"
        )
        target_ids.add(mapped["target_fact"])
    else:
        assert not shared
    ids = read(dest, "identities.json")
    shared_keys = [r for r in ids.values() if r["source_value"] == "W1"]
    assert {origin[r["origin"]] for r in shared_keys} == set("ABC")
    assert len({r["identity_group"] for r in shared_keys}) == (1 if shared_work else 3)
    assert set(facts) == target_ids
    normalized["witnesses"] = sorted(observed, key=freeze)
    return normalized


def test_refusals(tmp_path, capsys):
    import shutil

    copy = tmp_path / "fixture"
    shutil.copytree(FIXTURE, copy)
    source = copy / "C.yaml"
    yaml = YAML()
    doc = yaml.load(source)
    obj = next(o for o in doc["object_types"] if o["name"] == "Percentage")
    obj["reference"]["unit"] = "fraction"
    yaml.dump(doc, source)
    before = {p: digest(p) for p in copy.iterdir() if p.is_file()}
    opts, _, _ = route(tmp_path / "units", capsys, ["percent"], fixture=copy)
    assert "matching reference" in driver(capsys, *opts, "--preview", expected=3)
    assert not opts[-1].exists()
    assert all(digest(p) == sha for p, sha in before.items())
    opts, _, _ = route(tmp_path / "identity", capsys, ["work"])
    choices = opts[opts.index("--publication-choices") + 1]
    changed = json.loads(choices.read_bytes())
    changed["identity_pairs"].pop()
    save(choices, changed)
    assert "transitive" in driver(capsys, *opts, "--preview", expected=3)
    assert not opts[-1].exists()
    # The mapped catalogue entry becomes an input to a carried fact in A.
    shutil.copyfile(FIXTURE / "C.yaml", source)
    path = copy / "A.yaml"
    doc = yaml.load(path)
    listing = next(f for f in doc["fact_types"] if f["id"] == "listed")
    carried = deepcopy(listing)
    carried.update(
        id="copied_entry",
        derivation="derived",
        derivation_rule={
            "body": [{"fact_type": "listed", "bind": {"entry": "$x"}}],
            "head": {"entry": "$x"},
        },
    )
    doc["fact_types"].append(carried)
    yaml.dump(doc, path)
    before = {p: digest(p) for p in copy.iterdir() if p.is_file()}
    opts, _, _ = route(tmp_path / "widened", capsys, ALL, fixture=copy, mapping=True)
    assert "wholly carried input listed" in driver(capsys, *opts, "--preview", expected=3)
    assert not opts[-1].exists()
    assert all(digest(p) == sha for p, sha in before.items())
    result = finder(*(FIXTURE / f"{label}.yaml" for label in "ABC"), "--max-pairs", "0")
    assert result.returncode == 19 and not json.loads(result.stdout)["complete"]


@pytest.mark.parametrize("label", "ABC")
def test_source_cli(tmp_path, label):
    model = FIXTURE / f"{label}.yaml"
    document = FIXTURE / f"{label}.txt"
    rows = EXPECTED["rows"][label]
    pop = save(
        tmp_path / "population.json",
        {
            "population": {"model": model.name, "source": "fixture", "covers": sorted(rows)},
            "facts": rows,
        },
    )
    for args in (
        ["validate", model, "--document", document, "--require-documents"],
        ["check", model, pop, "--format", "json"],
    ):
        run = run_main(list(map(str, args)))
        assert run.returncode == 0, run.stderr or run.stdout


def test_equivalent_descriptions_keep_source_scope(tmp_path, capsys):
    import shutil

    from ruamel.yaml.scalarstring import FoldedScalarString

    fixture = tmp_path / "roots"
    shutil.copytree(FIXTURE, fixture)
    yaml = YAML()
    summaries = {
        "backend-name": {"A": "Name of an agent backend.", "B": "Name of a jailbreak target."},
        "method-name": {"B": "Name of a suffix generation method."},
        "work": dict.fromkeys("ABC", "A published research work."),
        "count": {},
    }
    summaries["work"]["B"] = FoldedScalarString("A published research work.\n")
    for label in "ABC":
        path = fixture / f"{label}.yaml"
        doc = yaml.load(path)
        objects = {obj["name"]: obj for obj in doc["object_types"]}
        for group, definitions in summaries.items():
            if label in definitions:
                objects[GROUPS[group][label]]["description"] = {"summary": definitions[label]}
        yaml.dump(doc, path)

    folder = tmp_path / "publication"
    opts, _, members = route(folder, capsys, summaries, fixture=fixture)
    dest = publish(folder, capsys, opts)
    aliases = read(dest, "origin-table.json")["aliases"]
    index = ModelIndex.for_model(load_model(dest / "model.orm.json"))
    merged = (dest / "verbalization/model.txt").read_text()
    for group, group_aliases in members.items():
        description = index.object_type(aliases[group_aliases[0]])["description"]
        authored = summaries[group]
        for alias, label in zip(group_aliases, GROUPS[group], strict=True):
            definition = next(d for d in description["source_definitions"] if d["alias"] == alias)
            assert definition["description"].get("summary") == authored.get(label)
        if group == "count":
            assert description["summary"] == "Reviewed public analogue for count."
            continue
        if group == "work":
            assert description["summary"] == authored["A"]
            assert authored["A"] in merged
            continue
        assert (
            description["summary"]
            == "See the source definitions in verbalization/model.txt for this shared type."
        )
        headline = f"Description: '{description['summary']}'."
        assert headline in merged
        for label, summary in authored.items():
            origin = digest(fixture / f"{label}.yaml")
            name = GROUPS[group][label]
            attributed = f"source {origin}, declaration '{name}': Description: '{summary}'."
            assert attributed in merged
            assert summary not in description["summary"]
            own = dest / "views" / digest(fixture / f"{label}.yaml")
            assert f"Description: '{summary}'." in (own / "model.txt").read_text()
            for other in "ABC":
                view = dest / "views" / digest(fixture / f"{other}.yaml")
                published = (view / "published-model.txt").read_text()
                assert (attributed in published) == (other == label)
                if other in GROUPS[group]:
                    assert headline in published


@pytest.mark.parametrize("order", ["ABC", "CBA"])
def test_shared_entity_label_in_each_published_reading(tmp_path, capsys, order):
    opts, _, members = route(tmp_path, capsys, ["backend"], order)
    path = tmp_path / "choices.json"
    choices = json.loads(path.read_bytes())
    (group,) = choices["equivalent_types"]
    first = driver(capsys, *opts, "--preview")
    old_approval = save(
        tmp_path / "old.json",
        {**first["approval_subject"], "actor": "tester", "scope": "original label"},
    )
    # The chosen label also names a distinct type in these same facts.
    group["display_name"] = "Claim"
    save(path, choices)
    assert "exact preview" in driver(capsys, *opts, "--approve", old_approval, expected=3)
    second = driver(capsys, *opts, "--preview")
    for name in ("origin-table.json", "identities.json", "occurrences.json"):
        assert first["files"][name] == second["files"][name]
    assert "display_name_collisions" not in first["effects"]
    collisions = second["effects"]["display_name_collisions"]
    targets = json.loads(second["contents"]["model.orm.json"]["utf8"])["object_types"]
    assert collisions == {"Claim": sorted(t["id"] for t in targets if t["name"] == "Claim")}
    assert len(collisions["Claim"]) > 1
    assert (
        first["approval_subject"]["effects_sha256"] != second["approval_subject"]["effects_sha256"]
    )
    group["display_name"] = "Language Model"
    save(path, choices)
    dest = publish(tmp_path, capsys, opts)
    aliases = read(dest, "origin-table.json")["aliases"]
    (target,) = {aliases[a] for a in members["backend"]}
    obj = ModelIndex.for_model(load_model(dest / "model.orm.json")).object_type(target)
    assert obj["name"] == "Language Model"
    assert {d["name"] for d in obj["description"]["source_definitions"]} == {
        "LlmBackend",
        "LanguageModel",
    }
    merged = (dest / "verbalization/model.txt").read_text()
    for label, original in GROUPS["backend"].items():
        view = dest / "views" / digest(FIXTURE / f"{label}.yaml")
        assert f"{{{original}:backend}}" in (view / "model.txt").read_text()
        reading = "{Language Model:backend} relates {Claim:claim}"
        assert reading in merged and reading in (view / "published-model.txt").read_text()


def test_publication_name_requires_current_entity_group(tmp_path, capsys):
    opts, _, members = route(tmp_path, capsys, ["backend", "percent"])
    path = tmp_path / "choices.json"
    choices = json.loads(path.read_bytes())
    for version, groups, message in [
        (2, [members["backend"]], "display_name"),
        (3, [{"members": members["backend"]}], "display_name"),
        (3, [{"members": members["percent"], "display_name": "Quantity"}], "entity types"),
        (
            3,
            [{"members": [*members["backend"], "unknown"], "display_name": "X"}],
            "exact evidence-bearing",
        ),
        (2, choices["equivalent_types"], "member lists"),
        (3, [members["backend"]], "version 3"),
        (3, [{"members": members["backend"], "other": 1}], "version 3"),
    ]:
        save(path, {**choices, "version": version, "equivalent_types": groups})
        assert message in driver(capsys, *opts, "--preview", expected=3)
        assert not opts[-1].exists()


@pytest.mark.parametrize("label", [None, [], 1, "", " ", " x", "x ", "x:y", "x{y}", "x\ny", "\x00"])
def test_publication_refuses_malformed_display_name(tmp_path, label):
    from gnd.evolve.publication import _approval_choices

    choices = {
        "version": 3,
        "subject": {},
        "identity_pairs": [],
        "same_results": [],
        "lift_constraints": [],
        "retain_source_roles": [],
        "equivalent_types": [{"members": ["a", "b"], "display_name": label}],
    }
    with pytest.raises(ValueError, match="display_name"):
        _approval_choices(save(tmp_path / "choices.json", choices), {})


def test_many_publication_name_choices_are_bounded(tmp_path):
    from time import monotonic

    from gnd.evolve.publication import _approval_choices

    entries = [{"members": [f"a{i}", f"b{i}"], "display_name": f"Élément {i}"} for i in range(5000)]
    path = save(
        tmp_path / "choices.json",
        {
            "version": 3,
            "subject": {},
            "identity_pairs": [],
            "same_results": [],
            "lift_constraints": [],
            "retain_source_roles": [],
            "equivalent_types": entries,
        },
    )
    start = monotonic()
    assert _approval_choices(path, {})["equivalent_types"] == entries
    assert monotonic() - start < 5


def test_repeat_installed_legacy_publish_rechecks_exact_approval(tmp_path, capsys, monkeypatch):
    from gnd.evolve.publication_model import Destination

    opts, _, members = route(tmp_path, capsys, ["backend"])
    path = tmp_path / "choices.json"
    current = json.loads(path.read_bytes())
    legacy = {**current, "version": 2, "equivalent_types": [members["backend"]]}
    save(path, legacy)
    merge = Destination._merge_equivalent

    def historical_merge(self, group, **kwargs):
        return merge(self, group, replay_legacy_names=True)

    with monkeypatch.context() as patch:
        patch.setattr(Destination, "_merge_equivalent", historical_merge)
        dest = publish(tmp_path, capsys, opts)
    receipt_digest = digest(dest / "receipt.json")
    assert driver(capsys, *opts, "--publish") == {
        "reason": "already-published",
        "receipt_sha256": receipt_digest,
    }
    assert "display_name" in driver(capsys, *opts[:-1], tmp_path / "fresh", "--preview", expected=3)
    save(path, current)
    assert "different approval" in driver(capsys, *opts, "--publish", expected=3)
    assert digest(dest / "receipt.json") == receipt_digest
