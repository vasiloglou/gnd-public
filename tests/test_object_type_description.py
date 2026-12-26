"""IK1: optional object-type descriptions (induced-knowledge milestone).

Spec: .gnd-planning/milestones/induced-knowledge/notes/phase-IK1-spec.md. Test
ids T1-T14 are that spec's section 8; IK1-D6 is its gate amendment (section 12).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML
from support.cli_runner import run_main
from support.recorded_version import tree_as_recorded

REPO_ROOT = Path(__file__).resolve().parent.parent
MODELS = REPO_ROOT / "tests" / "fixtures" / "models"
LIBRARY = MODELS / "library.orm.yaml"
BASELINE = REPO_ROOT / "tests" / "fixtures" / "induced_knowledge" / "ik1-baseline.json"
# Issue 172: the version rows 4 and 5 of the baseline were recorded at.
IK1_RECORDED_AT = "0.3.0"
EVOLUTION_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "phase4_reference" / "evolution.json"
L = 4096
MARKER = "ZZ-EXTRA-MARKER-7f3a"
HOSTILE = "'" + "'''" + "\n" + " " + "\\"


def _library_document() -> dict[str, Any]:
    return YAML(typ="safe").load(LIBRARY.read_text(encoding="utf-8"))


def _write_model(tmp_path: Path, description: Any, *, name: str = "model.orm.yaml") -> Path:
    """The library fixture with ``description`` on its first object type.

    JSON is a YAML subset, so the model is written as JSON and every value is
    exactly the Python value given.
    """
    document = _library_document()
    document["object_types"][0]["description"] = description
    path = tmp_path / name
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    return path


def _write_yaml_description(tmp_path: Path, line: str) -> Path:
    """Insert one raw YAML ``description:`` line, for values JSON cannot spell."""
    lines = LIBRARY.read_text(encoding="utf-8").splitlines(keepends=True)
    index = next(i for i, text in enumerate(lines) if text.strip() == "name: Borrower")
    lines.insert(index + 1, f"    {line}\n")
    path = tmp_path / "raw.orm.yaml"
    path.write_text("".join(lines), encoding="utf-8")
    return path


def _validate_exit(path: Path, capsys: pytest.CaptureFixture[str]) -> int:
    from gnd.cli import main

    code = main(["validate", str(path)])
    capsys.readouterr()
    return code


# --- T1 schema twins ---------------------------------------------------------


def test_t1_description_defs_exist_in_both_schema_twins() -> None:
    for path in (
        REPO_ROOT / "src" / "gnd" / "schema" / "orm-meta.schema.json",
        REPO_ROOT / "src" / "gnd" / "skills" / "gnd-orm-core" / "references" / "orm-meta.schema.json",
    ):
        schema = json.loads(path.read_text(encoding="utf-8"))
        description = schema["$defs"]["object_type"]["properties"]["description"]
        assert description["required"] == ["summary"]
        assert set(description["properties"]) == {"summary", "row", "source", "notes"}
        assert schema["$defs"]["description_text"]["maxLength"] == L
        assert "description_extra" in schema["$defs"]


# --- T2 boundary exits -------------------------------------------------------


EVERY_JSON_EXTRA = {
    "summary": "s",
    "text": "t",
    "number": 1.5,
    "integer": 7,
    "flag": False,
    "nothing": None,
    "list": [1, "two", None, {"three": [3]}],
    "nested": {"a": {"b": [True]}},
}


@pytest.mark.parametrize(
    "description",
    [
        {"summary": "x"},
        {key: "y" * L for key in ("summary", "row", "source", "notes")},
        EVERY_JSON_EXTRA,
    ],
    ids=["summary-of-one", "all-core-at-cap", "extras-of-every-json-type"],
)
def test_t2_accepted_descriptions_exit_0(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], description: Any
) -> None:
    assert _validate_exit(_write_model(tmp_path, description), capsys) == 0


@pytest.mark.parametrize(
    "description",
    [
        "A string description (the r3 form).",
        {},
        {"row": "no summary"},
        {"summary": ""},
        {"summary": 3},
        {"summary": "s", "notes": "n" * (L + 1)},
    ],
    ids=["string", "empty-object", "missing-summary", "empty-summary", "non-string-summary", "notes-over-cap"],
)
def test_t2_refused_descriptions_exit_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], description: Any
) -> None:
    assert _validate_exit(_write_model(tmp_path, description), capsys) == 3


@pytest.mark.parametrize(
    "line",
    [
        "description: {summary: s, when: 2026-10-24T10:00:00Z}",
        "description: {summary: s, deep: {a: [1, 2026-10-24]}}",
        "description: {summary: s, n: .nan}",
        "description: {summary: s, deep: [.inf]}",
        "description: {summary: s, n: -.inf}",
        'description: {summary: "a\\uD800b"}',
        'description: {summary: s, deep: ["\\uDFFF"]}',
        "description: {summary: s, flag: &f true}",
    ],
    ids=["timestamp", "nested-date", "nan", "nested-inf", "negative-inf",
         "lone-surrogate", "nested-lone-surrogate", "anchored-boolean"],
)
def test_t2_ik1_d6_values_without_a_json_form_exit_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], line: str
) -> None:
    # IK1-D6 (owner, 2026-10-24): exit 3, as for any typed field at B.
    assert _validate_exit(_write_yaml_description(tmp_path, line), capsys) == 3


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("description: {summary: s, n: 0x10}", 16),
        ("description: {summary: s, n: &a 5}", 5),
        ("description: {summary: s, f: true}", True),
    ],
    ids=["hex-integer", "anchored-integer", "plain-boolean"],
)
def test_t2_ik1_d6_screen_keeps_yaml_scalars_with_a_json_form(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], line: str, expected: Any
) -> None:
    from gnd.model import load_model

    path = _write_yaml_description(tmp_path, line)
    assert _validate_exit(path, capsys) == 0
    value = next(v for k, v in load_model(path).object_types[0]["description"].items() if k != "summary")
    assert value == expected and json.dumps(value) == json.dumps(expected)


def test_t2_non_finite_numbers_outside_descriptions_are_unchanged(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The IK1-D6 screen is scoped to descriptions; elsewhere B's behaviour holds.
    from gnd.model._validation import _layer1_structural

    document = _library_document()
    document["object_types"][0]["precision"] = float("nan")
    assert [issue.rule_id for issue in _layer1_structural(document)] == ["jsonschema:type"]
    assert "non-finite" not in _layer1_structural(document)[0].message


# --- T3-T6, T14 renderers ----------------------------------------------------


def _renders(path: Path) -> tuple[str, str, str]:
    from gnd.codegen.docstrings import tool_docstring
    from gnd.model import load_model
    from gnd.model_verbalization import render_model_verbalization
    from gnd.vocabulary import render_verbalization

    model = load_model(path)
    fact_types = [
        fact
        for fact in model.fact_types
        if any(role.get("object_type") == "borrower" for role in fact.get("roles") or [])
    ]
    docstrings = "\n".join(tool_docstring(model, fact) for fact in fact_types)
    return render_model_verbalization(path), render_verbalization(model), docstrings


def _borrower_sentence(verbalization: str) -> str:
    """The prose part of the borrower line, before its machine fields."""
    line = next(text for text in verbalization.splitlines() if text.startswith("[object-type:borrower]"))
    return line.split(" reference=", 1)[0].split(" canonical=", 1)[0]


@pytest.mark.parametrize(
    "text",
    ["p" * L, ("'\n " * L)[:L]],
    ids=["plain-at-cap", "escapable-at-cap"],
)
def test_t3_core_keys_render_in_full(tmp_path: Path, text: str) -> None:
    from gnd.verbalize import neutralize_text

    description = {key: text for key in ("summary", "row", "source", "notes")}
    verbalization, vocabulary, docstrings = _renders(_write_model(tmp_path, description))
    escaped = neutralize_text(text)
    sentence = _borrower_sentence(verbalization)
    for label in ("Description", "Row", "Source", "Notes"):
        assert f" {label}: '{escaped}'." in sentence
        assert f"  {label}: '{escaped}'" in vocabulary
    assert f" — {escaped}" in docstrings
    for rendered in (sentence, vocabulary, docstrings):
        assert "more characters)" not in rendered


DISTINCT = {"summary": "S-mark", "row": "R-mark", "source": "SRC-mark", "notes": "N-mark"}


def test_t3_core_keys_render_in_one_fixed_order(tmp_path: Path) -> None:
    # Review R4: one DESCRIPTION_CORE_KEYS order for every renderer.
    shuffled = {key: DISTINCT[key] for key in ("notes", "source", "row", "summary")}
    verbalization, vocabulary, _ = _renders(_write_model(tmp_path, shuffled))
    assert _borrower_sentence(verbalization).endswith(
        " Description: 'S-mark'. Row: 'R-mark'. Source: 'SRC-mark'. Notes: 'N-mark'."
    )
    lines = vocabulary.splitlines()
    first = lines.index("  Description: 'S-mark'")
    assert lines[first : first + 4] == [
        "  Description: 'S-mark'", "  Row: 'R-mark'", "  Source: 'SRC-mark'", "  Notes: 'N-mark'"
    ]


def test_t4_docstrings_render_summary_only(tmp_path: Path) -> None:
    # Review R5: the other core keys stay out of code.
    _, _, docstrings = _renders(_write_model(tmp_path, DISTINCT))
    assert " — S-mark" in docstrings
    for mark in ("R-mark", "SRC-mark", "N-mark"):
        assert mark not in docstrings


def test_t4_codegen_docstring_carries_summary_inside_delimiter(tmp_path: Path) -> None:
    from gnd.cli import main

    model = _write_model(tmp_path, {"summary": "Holds a library card."})
    out = tmp_path / "project"
    assert main(["codegen", "--out", str(out), str(model)]) == 0
    tools = next(out.rglob("tools.py")).read_text(encoding="utf-8")
    docstring = re.search(r"'''(.*?)'''", tools[tools.index("Borrower (String) — Holds") - 400 :], re.DOTALL)
    assert docstring is not None
    assert "Borrower (String) — Holds a library card." in docstring.group(1)


def test_t5_hostile_core_value_cannot_break_delimiters_or_forge_lines(tmp_path: Path) -> None:
    hostile = (HOSTILE * L)[:L]
    description = {"summary": hostile, "notes": hostile}
    plain_verbalization, plain_vocabulary, plain_docstrings = _renders(
        _write_model(tmp_path, {"summary": "s", "notes": "n"}, name="plain.orm.yaml")
    )
    verbalization, vocabulary, docstrings = _renders(_write_model(tmp_path, description))
    # Line structure is the renderer's: the hostile value adds no line.
    assert len(verbalization.splitlines()) == len(plain_verbalization.splitlines())
    assert len(vocabulary.splitlines()) == len(plain_vocabulary.splitlines())
    assert len(docstrings.splitlines()) == len(plain_docstrings.splitlines())
    assert "'''" not in docstrings
    for rendered in (verbalization, vocabulary, docstrings):
        assert " " not in rendered
    # Every quote the value contributed is escaped, so only the renderer's own
    # delimiters remain unescaped in the borrower sentence.
    sentence = _borrower_sentence(verbalization)
    assert len(re.findall(r"(?<!\\)'", sentence.replace("\\\\", ""))) == 4


def test_t6_vocabulary_has_core_key_lines_and_stays_constraint_blind(tmp_path: Path) -> None:
    from gnd.model import load_model
    from gnd.vocabulary import render_verbalization

    path = _write_model(tmp_path, {"summary": "A card holder.", "source": "Branch intake form."})
    text = render_verbalization(load_model(path))
    block = text.split("=== Object Types ===\n", 1)[1].split("\n\n", 1)[0].splitlines()
    borrower = next(i for i, line in enumerate(block) if line.startswith("Borrower "))
    assert block[borrower + 1 : borrower + 3] == ["  Description: 'A card holder.'", "  Source: 'Branch intake form.'"]
    # Non-regression guards only (spec T6): the projection is unchanged by a
    # description and inside its allowlist, and an added constraint still
    # leaves the vocabulary text unchanged.
    from gnd.extract.projection import audit_allowlist, project

    schema = project(load_model(path))
    assert audit_allowlist(schema) == []
    assert schema == project(load_model(LIBRARY))
    document = json.loads(path.read_text(encoding="utf-8"))
    document["fact_types"][0].setdefault("constraints", []).append(
        {"type": "mandatory", "role": document["fact_types"][0]["roles"][0]["role_name"],
         "source": "explicit", "status": "confirmed", "modality": "alethic",
         "provenance": {"user_quote": "Injected."}}
    )
    constrained = tmp_path / "constrained.orm.yaml"
    constrained.write_text(json.dumps(document), encoding="utf-8")
    assert render_verbalization(load_model(constrained)) == text


def test_t14_extras_are_carried_but_never_rendered_as_prose(tmp_path: Path) -> None:
    from gnd.model import load_model

    path = _write_model(tmp_path, {"summary": "s", "marker": MARKER, "nested": {"m": [MARKER]}})
    verbalization, vocabulary, docstrings = _renders(path)
    assert MARKER not in _borrower_sentence(verbalization)
    assert MARKER not in vocabulary
    assert MARKER not in docstrings
    line = next(text for text in verbalization.splitlines() if text.startswith("[object-type:borrower]"))
    assert MARKER in line.split(" canonical=", 1)[1]
    loaded = load_model(path).object_types[0]["description"]
    assert loaded["marker"] == MARKER and loaded["nested"] == {"m": [MARKER]}


# --- T13 neutralizer identity ------------------------------------------------


@pytest.mark.parametrize(
    "value",
    ["", "plain", "it's", "a\\b", "line\nbreak", "\r\t\x00\x1f\x7f\x85", "  ", "x" * 512, "'" * 300, "y" * 5000, 42, None],
)
def test_t13_neutralize_is_capped_neutralize_text(value: Any) -> None:
    from gnd.verbalize import MAX_RENDERED_VALUE_CHARS, _neutralize, neutralize_text

    full = neutralize_text(value)
    expected = full
    if len(full) > MAX_RENDERED_VALUE_CHARS:
        expected = f"{full[:MAX_RENDERED_VALUE_CHARS]}… (+{len(full) - MAX_RENDERED_VALUE_CHARS} more characters)"
    assert _neutralize(value) == expected


# --- T8, T10, T11 diff and digest --------------------------------------------


def _diff(tmp_path: Path, before: Any, after: Any, *extra: str) -> tuple[int, dict[str, Any]]:
    left = _write_model(tmp_path, before, name="left.orm.yaml") if before is not None else LIBRARY
    right = _write_model(tmp_path, after, name="right.orm.yaml") if after is not None else LIBRARY
    process = subprocess.run(
        [sys.executable, "-m", "gnd", "diff", "--format", "json", *extra, str(left), str(right)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONHASHSEED": "0"},
        check=False,
    )
    return process.returncode, json.loads(process.stdout)


def _diff_schema() -> dict[str, Any]:
    return json.loads((REPO_ROOT / "src" / "gnd" / "diff.schema.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("before", "after"),
    [
        (None, {"summary": "added"}),
        ({"summary": "old"}, {"summary": "new"}),
        ({"summary": "removed"}, None),
        ({"summary": "same", "extra": 1}, {"summary": "same", "extra": 2}),
    ],
    ids=["add", "change", "remove", "extra-only"],
)
def test_t8_description_only_diff_is_v2_with_one_annotation(tmp_path: Path, before: Any, after: Any) -> None:
    identical_exit, identical = _diff(tmp_path, None, None)
    assert identical["schema_version"] == "gnd-diff/1"
    assert "annotations" not in identical
    code, payload = _diff(tmp_path, before, after)
    assert code == identical_exit
    assert payload["schema_version"] == "gnd-diff/2"
    assert payload["annotations"] == [{"object_type": "borrower", "before": before, "after": after}]
    Draft202012Validator(_diff_schema()).validate(payload)
    # Applied redaction (the default mode) passes annotations through unedited.
    assert {key: value for key, value in payload.items() if key not in {"schema_version", "annotations", "model_a_digest", "model_b_digest"}} == {
        key: value for key, value in identical.items() if key not in {"schema_version", "model_a_digest", "model_b_digest"}
    }


def test_t8_annotations_survive_active_applied_redaction(tmp_path: Path) -> None:
    # Review R6: the library fixture declares no redaction, so an active policy
    # is needed for the applied-mode pass-through to be exercised.
    def write(description: Any, name: str) -> Path:
        document = _library_document()
        document["fact_types"][0]["redact"] = True
        if description is not None:
            document["object_types"][0]["description"] = description
        path = tmp_path / name
        path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
        return path

    before, after = {"summary": "old", "x": [1]}, {"summary": "new", "x": [2]}
    left, right = write(before, "left.orm.yaml"), write(after, "right.orm.yaml")
    for extra in ((), ("--unredacted",)):
        process = subprocess.run(
            [sys.executable, "-m", "gnd", "diff", "--format", "json", *extra, str(left), str(right)],
            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
        )
        payload = json.loads(process.stdout)
        assert payload["annotations"] == [{"object_type": "borrower", "before": before, "after": after}]


def test_t8_diff_schema_refuses_mismatched_version_and_annotations() -> None:
    validator = Draft202012Validator(_diff_schema())
    process = subprocess.run(
        [sys.executable, "-m", "gnd", "diff", "--format", "json", str(LIBRARY), str(LIBRARY)],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    v1 = json.loads(process.stdout)
    annotation = [{"object_type": "borrower", "before": None, "after": {"summary": "s"}}]
    assert validator.is_valid(v1)
    assert not validator.is_valid({**v1, "schema_version": "gnd-diff/2"})
    assert not validator.is_valid({**v1, "annotations": annotation})
    assert not validator.is_valid({**v1, "schema_version": "gnd-diff/2", "annotations": []})
    assert validator.is_valid({**v1, "schema_version": "gnd-diff/2", "annotations": annotation})


def test_t10_embedded_diff_schema_matches_its_source() -> None:
    report = json.loads((REPO_ROOT / "src" / "gnd" / "report.schema.json").read_text(encoding="utf-8"))
    embedded = report["$defs"]["diff_reference_report"]
    source = _diff_schema()
    strip = lambda schema: {key: value for key, value in schema.items() if key not in {"$id", "title"}}
    assert strip(embedded) == strip(source)
    payload = {
        "schema_version": "gnd-diff/2", "command": "diff",
        "model_a_digest": "sha256:" + "0" * 64, "model_b_digest": "sha256:" + "1" * 64,
        "vocabulary_digest": "2" * 64, "seed": 0, "assurance": "none",
        "entailment": [], "populations": [], "not_derivable": [],
        "annotations": [{"object_type": "borrower", "before": {"summary": "a"}, "after": None}],
    }
    Draft202012Validator(embedded).validate(payload)


def test_t11_vocabulary_digest_ignores_descriptions(tmp_path: Path) -> None:
    from gnd.anchors import vocabulary_digest
    from gnd.extract.anchors import vocabulary_digest as extract_vocabulary_digest
    from gnd.model import load_model

    # Intended consequence (D11): the digest no longer identifies the rendered
    # vocabulary text, so an extraction sidecar stays bound when only a
    # description changes.
    plain = vocabulary_digest(load_model(LIBRARY))
    described = load_model(_write_model(tmp_path, {"summary": "s", "extra": {"x": [1]}}))
    assert vocabulary_digest(described) == plain
    assert extract_vocabulary_digest(described) == plain
    document = _library_document()
    document["object_types"][0]["name"] = "Renamed"
    renamed = tmp_path / "renamed.orm.yaml"
    renamed.write_text(json.dumps(document), encoding="utf-8")
    assert vocabulary_digest(load_model(renamed)) != plain


# --- T12 RF1 mutation anchor -------------------------------------------------


def test_t12_diff_schema_mutation_anchor_still_matches_once() -> None:
    mutations = json.loads((REPO_ROOT / "tests" / "fixtures" / "rf1-pins" / "mutations.json").read_text(encoding="utf-8"))
    row = next(item for item in mutations["rows"] if item["id"] == "M-SEM-diff-schema")
    source = (REPO_ROOT / row["file"]).read_text(encoding="utf-8")
    assert source.count(row["old"]) == 1


# --- T9 evolve surface -------------------------------------------------------


def _evolution_preview(tmp_path: Path, describe: bool) -> dict[str, Any]:
    from gnd.artifacts import sha256_hex
    from gnd.cli import main
    from gnd.evolve import (
        CommittedText,
        ElementLocator,
        EvolutionOperation,
        EvolutionOperationAudit,
        EvolutionOperationKind,
        EvolutionProposal,
    )

    fixture = json.loads(EVOLUTION_FIXTURE.read_text(encoding="utf-8"))
    case = next(row for row in fixture["cases"] if row["name"] == "evolution-safe-additive")
    before_text = case["inputs"]["before_model"]["text"]
    before = json.loads(before_text)
    candidate = json.loads(before_text)
    target = candidate["object_types"][0]
    if describe:
        target["description"] = {"summary": "One unit of tracked work.", "origin": "fixture"}
    else:
        target["name"] = "Task"
    candidate_text = json.dumps(candidate, separators=(",", ":"), ensure_ascii=False) + "\n"
    workspace = tmp_path.resolve() / "workspace"
    workspace.mkdir()
    model = workspace / "model.orm.yaml"
    model.write_text(before_text, encoding="utf-8")
    proposal = EvolutionProposal(
        proposal_id="proposal-description",
        expected_model_sha256=sha256_hex(before_text.encode("utf-8")),
        candidate_model=CommittedText.from_text(candidate_text, media_type="application/yaml"),
        operations=(
            EvolutionOperation(
                operation_id="modify-work-item",
                kind=EvolutionOperationKind.MODIFY,
                locator=ElementLocator(collection="object_types", element_id=target["id"]),
                before=before["object_types"][0],
                after=target,
            ),
        ),
        rationale="Describe what one work item is.",
        audit=EvolutionOperationAudit(
            actor_id="owner:fixture",
            origin="ik1-test",
            requested_at=datetime(2026, 10, 24, 12, 0, tzinfo=UTC),
        ),
    )
    proposal_path = workspace / "proposal.json"
    proposal_path.write_text(
        json.dumps(proposal.model_dump(mode="json"), indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    preview = workspace / "review" / "preview.json"
    argv = [
        "evolve", "preview", str(model), str(proposal_path),
        "--workspace", str(workspace), "--records", str(workspace / "records"),
        "--out", str(preview), "--format", "json",
    ]
    assert main(argv) == 0
    return json.loads(preview.read_text(encoding="utf-8"))


def _entries(preview: Any) -> list[dict[str, Any]]:
    found = []
    pending = [preview]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            if "surface" in value and "reference" in value:
                found.append(value)
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
    return found


def test_t9_description_change_is_an_annotation_surface(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from gnd.evolve.models import BlastRadiusEntry

    preview = _evolution_preview(tmp_path, describe=True)
    capsys.readouterr()
    annotations = [entry for entry in _entries(preview) if entry["surface"] == "annotation"]
    assert [entry["reference"] for entry in annotations] == ["object_types[work_item].description"]
    assert annotations[0]["change"] == "added"
    BlastRadiusEntry.model_validate(annotations[0])


def test_t9_model_without_descriptions_lists_no_annotation_surface(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    preview = _evolution_preview(tmp_path, describe=False)
    capsys.readouterr()
    assert _entries(preview)
    assert not [entry for entry in _entries(preview) if entry["surface"] == "annotation"]


# --- T7 base-commit byte identity --------------------------------------------


def _run(argv: list[str]) -> tuple[int, bytes]:
    env = {**os.environ, "PYTHONHASHSEED": "0", "SOURCE_DATE_EPOCH": "0"}
    process = subprocess.run(argv, cwd=REPO_ROOT, env=env, capture_output=True, check=False)
    return process.returncode, process.stdout


def _sha(data: bytes) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()


def _capture(stem: str) -> dict[str, str]:
    """Rows 1-6 of the IK1 spec section 6 table, normalized as declared."""
    fixture = f"tests/fixtures/models/{stem}.orm.yaml"
    gnd = [sys.executable, "-m", "gnd"]
    rows: dict[str, str] = {}
    rows["1"] = _sha(_run([sys.executable, "-c", "from gnd.model_verbalization import render_model_verbalization as r; import sys; sys.stdout.write(r(sys.argv[1]))", fixture])[1])
    rows["2"] = _sha(_run([sys.executable, "-c", "from gnd.model import load_model; from gnd.vocabulary import render_verbalization as r; import sys; sys.stdout.write(r(load_model(sys.argv[1])))", fixture])[1])
    with tempfile.TemporaryDirectory() as raw:
        temp = str(Path(raw).resolve())
        assert _run([*gnd, "extract", "--out", f"{temp}/x", fixture])[0] == 0
        rows["3"] = _sha((Path(temp) / "x" / f"{stem}.projection.schema.json").read_bytes())
        assert _run([*gnd, "codegen", "--out", f"{temp}/p", fixture])[0] == 0
        code, out = _run([*gnd, "conformance", "--format", "json", fixture, f"{temp}/p"])
        assert code == 0
        # Issue 172: rows 4 and 5 were recorded at IK1_RECORDED_AT. The manifest carries the
        # version and the digest of a file that carries it, and the conformance payload cites
        # the same file, so the project and the payload are taken as written at that version.
        project = Path(temp) / "p"
        tree = {path.relative_to(project).as_posix(): path.read_bytes()
                for path in sorted(project.rglob("*")) if path.is_file()}
        tree = tree_as_recorded({**tree, "<conformance stdout>": out}, IK1_RECORDED_AT)
        rows["4"] = _sha(tree[".gnd-codegen.json"].replace(temp.encode(), b"<T>"))
        out = tree["<conformance stdout>"]
        out = re.sub(rb'("gnd_version"\s*:\s*)"[^"]*"', rb'\1"<V>"', out.replace(temp.encode(), b"<T>"))
        rows["5"] = _sha(out)
    rows["6"] = _sha(_run([*gnd, "diff", "--format", "json", fixture, fixture])[1])
    return rows


@pytest.mark.parametrize("stem", ["full_vocabulary", "library", "keywords", "v2_worked_example"])
def test_t7_outputs_without_descriptions_equal_the_base_commit(stem: str) -> None:
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    assert baseline["base_commit"] == "1d6eee0"
    assert _capture(stem) == baseline["sha256"][stem]


def test_t7_evolve_preview_equals_the_base_commit(tmp_path: Path) -> None:
    sys.path.insert(0, str(REPO_ROOT / "tests"))
    import test_model_evolution as evolution

    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    temp = tmp_path.resolve()
    paths = evolution._write_cli_workspace(temp, case_name="evolution-safe-additive")
    code, _ = _run([sys.executable, "-m", "gnd", *evolution._preview_argv(paths)])
    assert code == 0
    data = Path(paths["preview"]).read_bytes().replace(str(temp).encode(), b"<T>")
    assert _sha(data) == baseline["sha256"]["evolve_preview"]


# ---- IK1-Q1: owner amendment, 2026-10-24 -------------------------------------
# Containers nest at most 64 levels inside a description; the description
# object itself is level 1. Both file readers enforce whole-document depth
# before structural validation, so exercise these two contracts separately.


def _nested(levels: int, *, container: str = "dict") -> Any:
    inner: Any = "leaf"
    for _ in range(levels):
        inner = {"x": inner} if container == "dict" else [inner]
    return inner


def _nested_description(levels: int, *, container: str = "dict") -> dict[str, Any]:
    """A description whose deepest container sits at ``levels``."""
    return {"summary": "Deep.", "extra": _nested(levels - 1, container=container)}


def _validate_yaml(tmp_path: Path, document: dict[str, Any]) -> tuple[int, str]:
    import io

    stream = io.StringIO()
    yaml = YAML(typ="safe")
    yaml.default_flow_style = False
    yaml.dump(document, stream)
    path = tmp_path / "model.orm.yaml"
    path.write_text(stream.getvalue(), encoding="utf-8")
    result = run_main(["validate", str(path)])
    return result.returncode, (result.stdout + result.stderr).decode("utf-8")


def _described(description: Any) -> dict[str, Any]:
    document = _library_document()
    document["object_types"][0]["description"] = description
    return document


@pytest.mark.parametrize("container", ["dict", "list"])
@pytest.mark.parametrize("depth", [64, 65])
def test_q1_description_depth_boundary(container: str, depth: int) -> None:
    from gnd.model._validation import _layer1_structural

    issues = _layer1_structural(_described(_nested_description(depth, container=container)))
    assert [issue.rule_id for issue in issues] == ([] if depth == 64 else ["jsonschema:maxDepth"])


def test_q1_yaml_depth_is_checked_before_descriptions(tmp_path: Path) -> None:
    code, out = _validate_yaml(tmp_path, _described(_nested_description(200)))
    assert code == 3 and "YAML depth cap exceeded" in out, out


def test_q1_description_cap_applies_only_inside_descriptions(tmp_path: Path) -> None:
    from gnd.model._validation import _layer1_structural

    document = _library_document()
    document["object_types"][0]["provenance"] = {"deep": _nested(70)}
    assert _layer1_structural(document) == []
    code, out = _validate_yaml(tmp_path, document)
    assert code == 3 and "YAML depth cap exceeded" in out, out


# --------------------------------------------------------------------------- #
# Operations in a diff (issue 490)
# --------------------------------------------------------------------------- #

_SAID = {"source": "explicit", "status": "confirmed", "provenance": {"csdp_step": 7, "user_quote": "Needs a permit."}}


def _operation(name: str = "record", **change: object) -> dict:
    return {"id": name, "reading": "{Token} is recorded", "parameters": [{"name": "x", "object_type": "token"}],
            "preconditions": [{"id": "pre_permitted", "modality": "alethic",
                               "require": [{"fact_type": "permitted", "bind": {"value": "$x"}}], **_SAID}],
            "effects": [{"assert": {"fact_type": "recorded", "bind": {"value": "$x"}}}],
            "frame": {"modality": "alethic"}, **_SAID, **change}


def _operating(tmp_path: Path, name: str, operations: list[dict]) -> Path:
    fact = lambda fact_id: {"id": fact_id, "reading": "{Token} is " + fact_id,
                            "roles": [{"object_type": "token", "role_name": "value"}]}
    path = tmp_path / name
    path.write_text(json.dumps({
        "version": 2, "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
        "object_types": [{"id": "token", "name": "Token", "kind": "value", "primitive": "String"}],
        "fact_types": [fact("recorded"), fact("permitted")], "operations": operations}), encoding="utf-8")
    return path


def _changes(tmp_path: Path, before: list[dict], after: list[dict]) -> list[tuple]:
    from gnd import api
    from gnd.model import load_model
    from gnd.transition import operations_digest

    left, right = _operating(tmp_path, "a.orm.json", before), _operating(tmp_path, "b.orm.json", after)
    report = api.diff(left, right)
    rows = [(row["operation"], row["part"], row["id"], row["change"]) for row in report.get("operations", ())]
    # The report is silent exactly when the two sections have one digest.
    same = operations_digest(load_model(left).operations) == operations_digest(load_model(right).operations)
    assert same == (not rows)
    assert ("operations" in report) == bool(rows)
    return rows


def _weaker() -> dict:
    operation = _operation()
    operation["preconditions"][0]["modality"] = "deontic"
    return operation


def _second(name: str = "pre_other") -> dict:
    return {**_operation()["preconditions"][0], "id": name}


@pytest.mark.parametrize(("before", "after", "expected"), [
    ([_operation()], [_operation()], []),
    ([_operation()], [_weaker()], [("record", "preconditions", "pre_permitted", "changed")]),
    ([_operation()], [_operation(), _operation("erase")], [("erase", None, None, "added")]),
    ([_operation(), _operation("erase")], [_operation()], [("erase", None, None, "removed")]),
    ([_operation(), _operation("erase")], [_operation("erase"), _operation()], [(None, None, None, "reordered")]),
    ([_operation()], [_operation(effects=[{"retract": {"fact_type": "recorded", "bind": {"value": "$x"}}}])],
     [("record", "effects", None, "changed")]),
    ([_operation()], [_operation(rationale="Asked for by audit.")], [("record", "rationale", None, "added")]),
    ([_operation(preconditions=[_second(), _second("pre_permitted")])],
     [_operation(preconditions=[_second("pre_permitted"), _second("pre_new")])],
     [("record", "preconditions", "pre_other", "removed"), ("record", "preconditions", "pre_new", "added")]),
    ([_operation(preconditions=[_second(), _second("pre_permitted")])],
     [_operation(preconditions=[_second("pre_permitted"), _second()])],
     [("record", "preconditions", None, "reordered")]),
    ([_operation(preconditions=[])], [_operation()], [("record", "preconditions", "pre_permitted", "added")]),
    ([_operation()], [{k: v for k, v in _operation().items() if k != "preconditions"}],
     [("record", "preconditions", "pre_permitted", "removed")]),
    ([_operation(preconditions=[])], [{k: v for k, v in _operation().items() if k != "preconditions"}],
     [("record", "preconditions", None, "removed")]),
], ids=["same", "weakened rule", "added", "removed", "order of operations", "part without ids", "new part",
        "rules added and removed", "order of rules", "first rule of an empty list",
        "whole list removed", "empty list removed"])
def test_a_diff_names_what_changed_in_the_operations(tmp_path: Path, before, after, expected) -> None:
    assert _changes(tmp_path, before, after) == expected


def test_a_diff_without_operations_keeps_its_bytes(tmp_path: Path) -> None:
    from gnd import api

    assert "operations" not in api.diff(LIBRARY, LIBRARY)


def test_a_date_in_an_operation_is_compared_as_the_digest_spells_it(tmp_path: Path) -> None:
    """YAML reads an unquoted date as a date. The comparison must not depend on that."""
    document = json.loads(_operating(tmp_path, "a.orm.json", [_operation()]).read_text(encoding="utf-8"))
    document["operations"][0]["provenance"]["user_quote"] = "DATE"
    path = tmp_path / "dated.orm.yaml"
    # JSON is YAML, and without its quotes the value is a YAML date.
    path.write_text(json.dumps(document).replace('"DATE"', "2026-01-02"), encoding="utf-8")
    from gnd.diff import operation_changes
    from gnd.model import load_model

    # The whole command still fails on such a model for another reason, as it did before, so this
    # asks the comparison itself.
    model = load_model(path)
    assert operation_changes(model, model) == []


def test_a_population_name_cannot_forge_a_line(tmp_path: Path) -> None:
    model = _operating(tmp_path, "a.orm.json", [_operation()])
    folder = tmp_path / "populations"
    folder.mkdir()
    name = 'x\nOPERATION "imaginary" removed\nx.json'
    (folder / name).write_text(json.dumps({
        "population": {"model": "a.orm.json", "source": "fixture", "covers": ["recorded", "permitted"]},
        "facts": {"recorded": [], "permitted": []}}), encoding="utf-8")
    process = subprocess.run([sys.executable, "-m", "gnd", "diff", str(model), str(model), "--populations", str(folder)],
                             cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    assert process.returncode == 0, process.stderr
    assert [line for line in process.stdout.splitlines() if line.startswith("OPERATION")] == []
    # A name that only looks like the escaped one stays distinct.
    assert sum(line.startswith('POPULATION "x\\nOPERATION') for line in process.stdout.splitlines()) == 1


def test_the_text_of_a_diff_shows_the_change(tmp_path: Path) -> None:
    left, right = _operating(tmp_path, "a.orm.json", [_operation()]), _operating(tmp_path, "b.orm.json", [_weaker()])
    process = subprocess.run([sys.executable, "-m", "gnd", "diff", str(left), str(right)],
                             cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    assert process.returncode == 0
    assert 'OPERATION "record" "preconditions" "pre_permitted" changed' in process.stdout.splitlines()
