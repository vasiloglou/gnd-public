# Close review decisions · 2026-12-13

The [full GND report](close-panel-r1.md) covers the three files in the
[pinned request](close-request-r1.json) at `4acf3992`. All three digests
matched before and after review. GND 0.7.2 accepted five of the six
responses. The project minimum is four. Gemini exited nonzero and
contributes no opinion. The launcher enforced the 600-second reviewer
and 900-second overall limits. Finalization validated all four concerns
and their evidence. None was classified as blocking.

| Round | Opinions | Concerns per reviewer | From prior repairs | Blocking | Highest severity |
|---|---|---|---|---|---|
| 1 | 3 approve, 2 revise | Claude 2, Codex 0, Qwen 0, Kimi 0, GLM 2 | 0 of 4 | 0 of 4 | medium |

The [synthesis](close-synthesis-r1.json) keeps the four recommendations
distinct. These decisions and the supplemental checks below follow the
panel. The reviewed artifacts remain unchanged. There is no product
repair to send back, so the second close round is unused.

## Claude · candidate cases

Accepted. The five rows of [the original test](https://github.com/vasiloglou/gnd-public/blob/b5d35ff547bbe3961835b5de809cda1a534d2110/tests/test_update_review_harnesses.py#L492)
use Kimi inventory `1.2.3-rc.1+linux.5`. Codex needs an update in
every row. The [approved cases](phase-1-cases/README.md) separate
the version comparison from the mixed batch, with different build labels.

| Original row | Kimi observation | Equivalent decision in the new corpus | Actual batch in the original test | Apply exit |
|---|---|---|---|---|
| 1 | Registry omits the agreed build | N01, with mixed work in N05 | Codex | 1 |
| 2 | Inventory, banner and registry match | N02, with current peers excluded in N05 | Codex | 0 |
| 3 | Registry advertises `+linux.6` | N03, with two-package batching in N09 | Codex and Kimi | 0 |
| 4 | Registry advertises the final `1.2.3` release | N09, with a different newer release in N04 | Codex and Kimi | 0 |
| 5 | Banner reports `+different` while registry omits the build | N07, with two-package batching in N09 | Codex and Kimi | 0 |

To check the exact combinations as well, I exported the candidate test file
unchanged from `b5d35ff5` and the final updater from `bac7493b` into a
temporary directory, preserving both repository-relative paths. The
project environment ran the following command there, with exit 0.

    python -B -m pytest -q -p no:cacheprovider tests/test_update_review_harnesses.py::test_npm_check_and_apply_build_identity --tb=short

The [verbatim result](../evidence/close/pr431-run.txt) belongs to the
final updater. SHA-256 of the original test file is
`37deb80d1bb6b713842fef2dee642d2fec94c2f9e228356cf10b9d43b3944de8`.
The updater digest is
`e8b98fd605860de7e1cd954dfa5bec33bb4ce2a7dd8aae8113f627a29844752c`.

The earlier 30-of-34 comparison of the candidate updater against our
new cases was exploratory. The final [observations](../evidence/close/observations.json)
and the tests above support acceptance. No previous PR test result
counts toward this milestone.

## Claude · release ordering

Accepted. The comparison tests equality. A different release selects
`@latest` even if that version precedes the installed release. An
additional offline probe with local `2.0.0` and advertised `1.2.4` matched
N04 in both modes. Check did nothing to the installation. Apply selected
Kimi and the simulated installation of `1.2.4` then verified successfully.

## GLM · final review coverage

Accepted as a limitation in the [delegated ruling](../003-milestone-close.md#review-coverage).
The third review covered `bd38793b`. The final version reader and catalog
in `bac7493b` are outside DVTM phase review coverage. Claude considered the
partition equivalent in the close materials. GLM independently verified
the shipped digests and requested an explicit decision about coverage.
The phase status still exits 1. The owner delegated this close decision.
The owner has made no merge decision.

## GLM · operator follow-ups

Accepted for tracking. The following two entries belong to the review-panel
updater maintainer. They record the observed behavior and name the work
that will resolve each limitation. The proposed guide addition travels
with the banner change, leaving the tested guide unchanged in this phase.

### 430-COLOR

For the next banner-reader update, test ANSI escapes immediately around a
valid version and describe the supported format in maintenance guide §1.
Forced color can hide the token, cause a mismatch and make npm reinstall
an otherwise matching package. Disable forced color for version output.

### 430-INTERRUPT

At the next CLI cancellation review, decide how to preserve signal
cancellation and whether to emit a structured warning for partial changes.
Ctrl-C can leave no JSON after an installation starts. Run `--check` again
before attempting another update.
