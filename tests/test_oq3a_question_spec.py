"""Phase OQ3a: the question-specification skill's worked example and the completeness review.

The example is the skill's own: made-up firms, three questions, a closed list
of measures with definitions, and the same list amended. The review's rule is
tested on an unrelated model in ``test_oq2a_needs_check.py``.
"""

from __future__ import annotations

import json
from pathlib import Path

from support import oq_regression as case

from gnd import catalogue, needs

EXAMPLES = case.REPO_ROOT / "src" / "gnd" / "skills" / "gnd-question-spec" / "examples"
NEEDS = EXAMPLES / "questions.needs.yaml"
FIRST = EXAMPLES / "vocabulary.orm.yaml"
AMENDED = EXAMPLES / "vocabulary-amended.orm.yaml"
GAP = {"need": "attributable-profit", "constant": "measure", "value": "profit_attributable_to_owners",
       "object_type": "measure", "fact_type": "observation_has_measure", "role": "measure"}


def test_q1_the_worked_example_passes_the_needs_reader_and_the_catalogue_check() -> None:
    parsed = needs.load_needs(NEEDS)
    assert [need["id"] for need in parsed["needs"]] == ["total-revenue", "operating-profit", "attributable-profit"]
    for model in (FIRST, AMENDED):
        assert case.gnd("validate", model).returncode == 0
        code, report, message = catalogue.run(str(model))
        assert (code, message) == (0, None) and report["counts"] == {"pass": 1}, report
        report, code = needs.check(model, NEEDS)
        assert (code, report["counts"]) == (0, {"pass": 3}), report


def test_q2_the_review_flags_the_one_measure_the_first_list_lacks() -> None:
    result = case.gnd("needs", "review", FIRST, NEEDS)
    report = json.loads(result.stdout)
    assert result.returncode == 1 and report["outside_closed_list"] == [GAP]
    assert (report["needs"], report["constants_checked"]) == (3, 3)


def test_q2_the_review_flags_nothing_on_the_amended_list() -> None:
    result = case.gnd("needs", "review", AMENDED, NEEDS)
    assert result.returncode == 0 and json.loads(result.stdout)["outside_closed_list"] == []


def test_q2_the_regression_questions_pass_the_review_on_the_repaired_model(tmp_path: Path) -> None:
    """The fifteen needs of the regression case fix eighteen values on closed lists; the repaired model has each."""
    path = tmp_path / "needs.json"
    path.write_text(json.dumps(case.project_needs("repaired")), encoding="utf-8")
    report, code = needs.review(case.REPAIRED, path)
    assert (code, report["needs"], report["constants_checked"], report["outside_closed_list"]) == (0, 15, 18, [])


def test_q1_the_skill_page_names_each_check_and_the_example_files() -> None:
    page = (EXAMPLES.parent / "SKILL.md").read_text(encoding="utf-8")
    for text in ("gnd needs check MODEL NEEDS", "gnd catalogue check MODEL", "gnd needs review MODEL NEEDS",
                 "examples/vocabulary.orm.yaml", "examples/vocabulary-amended.orm.yaml"):
        assert text in page, text
