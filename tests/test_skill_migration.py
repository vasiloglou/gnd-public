"""Release baselines for #398. Reuse these readers on installed candidates in GR4/GR5."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

from gnd.exp.frontmatter import read_frontmatter
from tools.check_docs import Page

FIXTURES = Path(__file__).parent / "fixtures" / "skill_migration"
ROOT = Path(__file__).resolve().parents[1]


def fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def catalog(root):
    entries = {}
    for path in sorted(root.glob("*/SKILL.md")):
        metadata, _ = read_frontmatter(path)
        if metadata["name"] != path.parent.name:
            raise ValueError(f"{path}: name {metadata['name']!r} disagrees with directory")
        entries[metadata["name"]] = metadata["description"]
    return entries


class GuidePage(Page):
    """Collect content anchors and omit theme chrome and self-linked code lines."""

    def __init__(self, text):
        self.article_depth = 0
        self.code_depth = 0
        self.targets = set()
        super().__init__(text)

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        values = dict(attrs)
        if tag == "article":
            self.article_depth += 1
        if tag == "code":
            self.code_depth += 1
        target = values.get("id") or (values.get("name") if tag == "a" else None)
        if target and self.article_depth:
            code_line = self.code_depth and tag == "a" and values.get("href") == f"#{target}"
            if not code_line:
                self.targets.add(target)

    def handle_endtag(self, tag):
        if tag == "article":
            self.article_depth -= 1
        if tag == "code":
            self.code_depth -= 1


def bookmarks(site):
    if not (site / "index.html").is_file():
        raise ValueError(f"missing rendered page: {site / 'index.html'}")
    return {
        path.relative_to(site).as_posix(): sorted(GuidePage(path.read_text(encoding="utf-8")).targets)
        for path in sorted(site.rglob("*.html"))
    }


def missing(expected, actual):
    return sorted(set(expected).difference(actual))


def missing_bookmarks(expected, actual):
    gaps = []
    for page, anchors in expected.items():
        if page not in actual:
            gaps.append(page)
        else:
            gaps.extend(f"{page}#{anchor}" for anchor in missing(anchors, actual[page]))
    return gaps


def test_packaged_legacy_names_paths_and_plugin_roots():
    baseline = fixture("package.json")
    skills = ROOT / "src/gnd/skills"
    assert not missing(baseline["names"], catalog(skills))
    assert not missing(baseline["files"], (p.relative_to(skills).as_posix()
                                           for p in skills.rglob("*") if p.is_file()))
    for manifest in baseline["plugin_roots"]:
        config = json.loads((ROOT / manifest).read_text())
        assert not missing(baseline["names"], catalog(ROOT / config["skills"]))
    for path, example in baseline["helpers"].items():
        assert path in baseline["files"] and example
        assert (skills / path).is_file()


def test_scenario_inputs_and_answer_key():
    prompts = fixture("prompts.json")
    answers = fixture("answers.json")
    assert prompts.keys() == answers.keys()
    assert len(set(prompts.values())) == len(prompts)
    assert set(fixture("package.json")["names"]) == {a["legacy"] for a in answers.values()}
    for answer in answers.values():
        assert all(answer[field] for field in ("legacy", "destination", "mode", "expected", "forbidden"))
    assert all(a["revisions"] == fixture("package.json")["revisions"] for a in answers.values())
    check_modes(answers, fixture("package.json")["legacy_modes"])


def check_members(label, expected, observed):
    absent = missing(expected, observed)
    if absent:
        raise ValueError(f"{label} missing: {', '.join(absent)}")


def check_package(tree, baseline):
    skills = tree / "src/gnd/skills"
    observed_names = catalog(skills)
    observed_paths = [p.relative_to(skills).as_posix() for p in skills.rglob("*") if p.is_file()]
    for label, expected, observed in (
        ("skills", baseline["names"], observed_names),
        ("files", baseline["files"], observed_paths),
    ):
        check_members(label, expected, observed)
        check_members(f"baseline {label}", observed, expected)
    for manifest, expected_root in baseline["plugin_roots"].items():
        if json.loads((tree / manifest).read_text())["skills"] != expected_root:
            raise ValueError(f"{manifest}: wrong skill root")


def check_modes(answers, required):
    for name, modes in required.items():
        actual = [a["mode"] for a in answers.values() if a["legacy"] == name]
        check_members(name, modes, actual)


@pytest.mark.parametrize("remove", ["name", "helper"])
def test_missing_package_member_is_identified(tmp_path, remove):
    skills = tmp_path / "src/gnd/skills"
    skill = skills / "example"
    skill.mkdir(parents=True)
    entry = skill / "SKILL.md"
    entry.write_text("---\nname: example\ndescription: fixture\n---\n")
    helper = skill / "helper.py"
    helper.touch()
    baseline = {"names": ["example"], "files": ["example/SKILL.md", "example/helper.py"], "plugin_roots": {}}
    check_package(tmp_path, baseline)
    (entry if remove == "name" else helper).unlink()
    with pytest.raises(ValueError) as failure:
        check_package(tmp_path, baseline)
    assert str(failure.value) == ("skills missing: example" if remove == "name" else "files missing: example/helper.py")


def test_missing_union_branch_is_identified():
    answers = {k: a for k, a in fixture("answers.json").items() if a["mode"] != "union"}
    with pytest.raises(ValueError, match="gnd-consolidate missing: union"):
        check_modes(answers, fixture("package.json")["legacy_modes"])


def test_bookmark_reader_detects_lost_fragment_and_page(tmp_path):
    (tmp_path / "index.html").write_text(
        '<nav id="menu"></nav><article><h2 id="__kept">Section</h2>'
        '<code><a id="line1" href="#line1"></a>print(1)</code></article>'
    )
    actual = bookmarks(tmp_path)
    assert actual == {"index.html": ["__kept"]}
    expected = {"index.html": ["__kept", "lost"], "guide/index.html": []}
    assert missing_bookmarks(expected, actual) == ["index.html#lost", "guide/index.html"]


def reference_links(site):
    targets = set()
    prefix = "/vasiloglou/gnd-public/blob/main/src/gnd/skills/"
    for page in site.rglob("*.html"):
        for link in Page(page.read_text(encoding="utf-8")).links:
            url = urlsplit(link)
            path = unquote(url.path)
            if url.hostname == "github.com" and path.startswith(prefix) and url.fragment:
                targets.add(path.removeprefix(prefix) + "#" + unquote(url.fragment))
    return targets


@pytest.mark.parametrize("name", fixture("package.json")["bookmark_files"])
def test_captured_release_bookmarks(name):
    baseline = fixture("package.json")
    digest = hashlib.sha256((FIXTURES / name).read_bytes()).hexdigest()
    assert digest == baseline["bookmark_digests"][name]
    pages = fixture(name)
    assert "every-skill-by-outcome" in pages["agents/index.html"]
    assert all(len(ids) == len(set(ids)) for ids in pages.values())


def test_reference_heading_sources():
    for target, heading in fixture("reference-links.json").items():
        path, _, fragment = target.partition("#")
        assert fragment
        assert heading in (ROOT / "src/gnd/skills" / path).read_text().splitlines(), target


def check_release_tree(tree, revision):
    """Compare a checkout and its separately rendered site to the frozen baseline."""
    baseline = fixture("package.json")
    snapshots = dict(zip(baseline["revisions"], baseline["bookmark_files"], strict=True))
    check_package(tree, baseline)
    observed = bookmarks(tree / "site")
    expected = fixture(snapshots[revision])
    for label, gaps in (("release", missing_bookmarks(expected, observed)),
                        ("fixture", missing_bookmarks(observed, expected))):
        if gaps:
            raise ValueError(f"{label} missing bookmarks: {', '.join(gaps)}")
    check_members("linked reference targets", fixture("reference-links.json"), reference_links(tree / "site"))


def test_optimized_replay_rejects_missing_tree(tmp_path):
    result = subprocess.run(
        [sys.executable, "-O", __file__, str(tmp_path), fixture("package.json")["revisions"][0]],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)}, capture_output=True, text=True, check=False,
    )
    assert result.returncode != 0
    assert "skills missing: gnd-adopt" in result.stderr


class CatalogTables(Page):
    """Read the two catalog tables as rendered, preserving their columns."""

    def __init__(self, text):
        self.tables = {}
        self.headers = []
        self.cells = []
        self.cell = None
        self.code = None
        self.table = False
        super().__init__(text)

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = True
            self.headers = []
        elif self.table and tag == "tr":
            self.cells = []
        elif self.table and tag in ("td", "th"):
            self.cell = []
        elif self.cell is not None and tag == "code":
            self.code = []

    def handle_data(self, data):
        if self.code is not None:
            self.code.append(data)
        elif self.cell is not None and not self.headers:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "code" and self.code is not None:
            self.cell.append("".join(self.code))
            self.code = None
        elif self.table and tag in ("th", "td"):
            self.cells.append(self.cell)
            self.cell = None
        elif self.table and tag == "tr":
            if not self.headers:
                self.headers = ["".join(cell).strip() for cell in self.cells]
                self.tables[tuple(self.headers)] = []
            else:
                self.tables[tuple(self.headers)].append(self.cells)
        elif tag == "table":
            self.table = False


def check_candidate_site(site, installed):
    if installed.resolve().is_relative_to((site.parent / "src").resolve()):
        raise ValueError(f"Expected an installed distribution, found checkout at {installed}")
    page = CatalogTables((site / "agents/skill-migration/index.html").read_text())
    goals = page.tables[("Goal", "Entry point", "First result or decision")]
    legacy = page.tables[("Previous name", "Entry point for a new prompt")]
    goal_names = [name for row in goals for name in row[1]]
    old_names = [name for row in legacy for name in row[0]]
    previous = set(fixture("package.json")["names"])
    installed_names = set(catalog(installed))
    check_members("installed compatibility entries", previous, installed_names)
    expected_goals = (installed_names - previous) | {"gnd-export", "gnd-orm-core"}
    if sorted(goal_names) != sorted(expected_goals):
        raise ValueError(f"Goal catalog disagrees with installation: {goal_names}")
    if sorted(old_names) != sorted(previous):
        raise ValueError(f"Previous names disagree with historical catalog: {old_names}")
    for previous_names, destinations in legacy:
        check_members(f"migration targets for {previous_names}", destinations, goal_names)
    transitions = {name: destinations for names, destinations in legacy for name in names}
    for case in fixture("answers.json").values():
        target = case["destination"]
        # An ambiguous prompt can enter the router from any documented operation.
        if target in expected_goals and target != "gnd":
            check_members(f"migration from {case['legacy']}", [target], transitions[case["legacy"]])
    observed = bookmarks(site)
    for filename in fixture("package.json")["bookmark_files"]:
        if gaps := missing_bookmarks(fixture(filename), observed):
            raise ValueError(f"{filename}: missing bookmarks {gaps}")
    check_members("linked reference targets", fixture("reference-links.json"), reference_links(site))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=check_release_tree.__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument("--installed", action="store_true", help="check the rendered site against the installed distribution")
    parser.add_argument("revision", nargs="?", choices=fixture("package.json")["revisions"])
    args = parser.parse_args()
    if args.installed:
        from importlib.resources import files

        check_candidate_site(args.tree / "site", Path(str(files("gnd"))) / "skills")
    elif args.revision:
        check_release_tree(args.tree, args.revision)
    else:
        parser.error("supply a baseline revision or --installed")


@pytest.mark.parametrize(("name", "required"), [
    ("gnd-model", ("MVP-fast for a prototype slice", "verify the migration record",
                   "rai-orm-from-schema", "gnd import rai-orm")),
    ("gnd-change", ("Stop after the preview", "with owner authorization")),
    ("gnd-learn", ("compute overlap evidence", "candidate duplicates", "multi-valued groups")),
    ("gnd-build", ("Report drift and stop", "Regeneration needs its own request")),
    ("gnd-experiment", ("Exit 15 records a well-formed nonaccepted run",
                        "exits 14 for outstanding obligations", "halts at the experiment station on exit 15")),
    ("gnd-review", ("`gnd review panel`", "`gnd review panel-light --effort high`",
                    "explicitly selected `--effort medium`")),
])
def test_goal_procedure_keeps_its_operation_boundary(name, required):
    _, body = read_frontmatter(ROOT / "src/gnd/skills" / name / "SKILL.md")
    for instruction in required:
        assert instruction in body


def test_adopted_model_validation_gate(tmp_path):
    from support.cli_runner import run_main

    _, body = read_frontmatter(ROOT / "src/gnd/skills/gnd-adopt/SKILL.md")
    assert body.index("gnd validate model.orm.yaml") < body.index("uv run <skill-dir>/scripts/verify_migration.py")
    model = tmp_path / "model.orm.yaml"
    model.write_bytes((ROOT / "tests/fixtures/migration/base/v2_migration_corpus.orm.yaml").read_bytes())
    assert run_main(["validate", str(model)]).returncode == 0
    model.write_text("{}")
    assert run_main(["validate", str(model)]).returncode == 3


def test_catalog_rejects_valid_skill_in_wrong_migration_row(tmp_path):
    from markdown import markdown

    guide = (ROOT / "docs/agents/skill-migration.md").read_text()
    before, rows = guide.split("## Moving existing prompts", 1)
    rows = rows.replace("`gnd-change` for a targeted edit", "`gnd-model` for a targeted edit")
    site = tmp_path / "site"
    page = site / "agents/skill-migration/index.html"
    page.parent.mkdir(parents=True)
    page.write_text(markdown(before + rows, extensions=["tables"]))
    with pytest.raises(ValueError, match="migration from gnd-model-evolve missing: gnd-change"):
        check_candidate_site(site, ROOT / "src/gnd/skills")


def test_upgrade_skill_maps_every_legacy_entry_and_warns_only_on_direct_use():
    from markdown import markdown

    skills = ROOT / "src/gnd/skills"
    guide = (ROOT / "docs/agents/skill-migration.md").read_text()
    upgrade = (skills / "gnd-migrate/SKILL.md").read_text()
    header = ("Previous name", "Entry point for a new prompt")
    public = CatalogTables(markdown(guide, extensions=["tables"])).tables[header]
    packaged = CatalogTables(markdown(upgrade, extensions=["tables"])).tables[header]
    assert packaged == public
    legacy = set(fixture("package.json")["names"])
    assert {name for names, _ in packaged for name in names} == legacy
    deprecated = legacy - {"gnd-export", "gnd-orm-core"}
    for name in catalog(skills):
        _, body = read_frontmatter(skills / name / "SKILL.md")
        assert (f"Deprecated in GND 0.7.0: {name}." in body) == (name in deprecated)
        if name in deprecated:
            assert "Continue the requested operation" in body
            assert "references this procedure internally, omit the notice" in body
