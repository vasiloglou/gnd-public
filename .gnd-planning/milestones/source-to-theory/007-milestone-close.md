# Single-document GND authoring milestone closed

**Owner ruling.** “Review PR #366, fix any findings, then merge it and close the single-document gnd-authoring milestone.” The owner selected Claude Code for the PR and the light panel for close. Both required phases completed. ST3 was retired in the approved plan. This is the repository milestone record; GitHub PR #366 had no assigned GitHub milestone.

| Phase | Decision and evidence |
|---|---|
| ST1 | [Gate](001-plan-gate.md) and [completed record](002-phase-ST1.md). Synthetic fixtures established substantive, negative, warning and unavailable-evidence controls. |
| ST2 | [Gate](003-phase-ST2-gate.md), [initial failed structural control](004-phase-ST2.md), [review and repairs](005-phase-ST2-repair.md), [owner-authorized conditional close](006-phase-ST2-close.md). The retained pair preserves all 24 source-backed rows, both nonempty derivations, 18 behavioral probes, 16 truth-table verdicts and the new-poster controls. Its full rendering saves 97 of 4,043 tokens. |

The [amended plan](notes/source-to-theory-plan.md) has SHA-256 bbfa177c8a0fc0e8828df6a53d13b0c56236b25861986dd4e2e51faa757812e8. The [evidence manifest](notes/close-review/evidence-manifest.json) has SHA-256 94df4aaf0202dba2b3ce97324e91652a3c7b1ab912a248cbe3dd455feb5df4e2.

## Independent reviews and disposition

The [PR reviewer](notes/reviews/pr-366-r1/FINDINGS.md) identified machine-only one-shot use, late routing, insufficient reader-trace validation and documentation issues. Commit 4df6ee05 repairs those findings and the stale integration inventory. The [repair reviewer](notes/reviews/pr-366-repairs/FINDINGS.md) then found malformed traces losing their receipt, confusing item classification, ambiguous historical instructions and multi-turn acceptance. Commit d6e6990f addresses these with deterministic regression evidence. The follow-up reviewer did not review that last commit.

The [light panel](notes/close-review/PANEL-REVIEW.md) reached quorum four of six, with two block and two revise recommendations on the proposed close bytes. Its [disposition and question sweep](notes/close-review/disposition.md) records all ten agreed concerns, six divergent concerns, actions, subsequent evidence and remaining limits. The milestone close is the owner's requested decision after repairs. It is distinct from panel approval.

## Verification at merge

- `uv build --wheel --offline -o /private/tmp/gnd-366-wheel` exited 0 in the integration checkout. The final wheel digest is 375b2080f0ffa500049e9d3317355ab21dc44f42e9358adaeebcb8be91706f8a. Installing into a fresh environment, then running `gnd install --project` and `gnd doctor --project` in an empty project, exited 0 and reported 76 current resources per runtime. Both runtime copies matched the revised guides.
- `python -m pytest -q tests/test_public_agents_skill_table.py tests/test_source_to_theory_examples.py .gnd-planning/milestones/source-to-theory/st2/repair/test_reader.py tests/test_packaged_skills.py tests/test_doctor_uninstall.py tests/test_install.py --tb=short` exited 0, **282 passed** on the combined tree. Targeted lint on the changed reader host and regression cases exited 0.
- The final installed renderer reproduced all five archived sealed packets and both retained roster arms. The ten archived inputs matched the installed reader prompt and their individual source, schema and rows. The original 10/10 keyed result retains its false-flag qualifications. No new live accuracy estimate was obtained.
- Both final-arm replays of `probes.py`, `truth_table.py` and `poster_probe.py` matched their stored JSON. The uncued author's unattended example passed `gnd validate model.json --document source.txt --require-documents` and `gnd check model.json population.json --format json` with the final wheel. The one-shot walkthrough and structural controls are historical fixtures.
- The project retains the phase-specific inherited exceptions documented in the ST2 record. This close claims the affected suites and comparisons above. It establishes neither a full-suite pass nor performance on new papers.

## Product boundary

The shipped guide formalizes one document, compares its full verbalization with the source and tests simplification against the reviewed example. The host supplies fresh model contexts. Cross-document growth and evolution belong to the existing skills. The standalone skill introduces no provider dependency. The two-paper and conference replay questions retired with ST3. No additional work is assigned within this milestone.
