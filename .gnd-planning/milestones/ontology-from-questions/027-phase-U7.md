---
milestone: ontology-from-questions
station: phase
scope: phase-U7
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "uv run gnd needs check .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/vocabulary.orm.yaml .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions.needs.yaml"
    exit: 4
  - command: "uv run gnd needs check .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/vocabulary.orm.yaml .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions-rows.needs.yaml"
    exit: 0
  - command: "uv run gnd catalogue check .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/vocabulary.orm.yaml"
    exit: 0
  - command: "uv run gnd needs review .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/vocabulary.orm.yaml .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions.needs.yaml"
    exit: 0
  - command: "uv run gnd needs check .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/model.orm.yaml .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions.needs.yaml"
    exit: 4
  - command: "uv run gnd needs check .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/model.orm.yaml .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions-rows.needs.yaml"
    exit: 0
  - command: "uv run gnd needs check .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/model.orm.yaml .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions-rows.needs.yaml --population .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/marina.pop.json"
    exit: 0
  - command: "uv run gnd validate .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/model.orm.yaml"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/README.md
    sha256: decf610b5d4780d646c9ba888ae6cbc975a14eb2b15858472035896363522778
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/agent-report.md
    sha256: 8309667f4e50d9fad07b05612b05d0918f1053a0733d296debbade45b5625adb
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/commands.log
    sha256: 5c44a2bcfda66456d03775ad84ec94a05e6c9941da9102ae526fe58ced46329e
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/marina-spec.md
    sha256: e9e34e81cbbeea55aa0de750cfe576b8b6342e44aa77ee6a7a570ea1eed5b166
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/marina.pop.json
    sha256: 9e6fe065249aaced6a13284f7de7a671bd52b8487c4ed64532be378ff31f8249
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/needs-check-faithful.json
    sha256: c15d460c0fbc0d8eb860ceec37cc8a670a3019e8cdecbcfafafcd9b2ff6744d2
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/needs-check-rows.json
    sha256: 27f61739bdea96be9b439b6f9592df6316030bf74c82b9d4fc808b4d52d6d7ae
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions-rows.needs.yaml
    sha256: 999a06ae4ede2e46c24f51708c0431fd39046bd0bad6be1235c8db626a0e9edc
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions.md
    sha256: 4b5944b200604e2515ad8743ea3381071c9032fb428fbfdf22e2bd2d3105c448
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/questions.needs.yaml
    sha256: 5f77e3ed2f831599f929f80be8cf94958909d3c8f9ce832d06f2175949dc39ae
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/readiness-faithful.json
    sha256: cd8c5987bc6ebce3f76b613b920e4261f8b1893712e11183da1aeb81a9828084
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/readiness-rows.json
    sha256: 00e11be6da940e1a314cdb0ed44e8de4e6d47d1d2c141459d2337be8155d60eb
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/references/vocabulary.catalogue.pop.json
    sha256: 25dd897c6a586ee0601985cae3f4295da03d9832e9b9fac20337ec1bf4b270ba
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/round-01.reply.json
    sha256: 20149e85f1a85b2617e4dd4f7b1cd9d2dc5abb4d7f856836af40120458214475
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/decisions.json
    sha256: 724e54ee7730e0fea0a4e3e290a31c273ba6f8d505469724cac8236b6f6211ff
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/model.confirmed.orm.json
    sha256: 8f20d1931786d32d229a39cdea64c5d0b30962165d954b4f0b35a731841e91f6
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/model.orm.yaml
    sha256: 9e3f6aece296cf1c731b7b311281088c1aac38c11dbcd0b786ef69a2519a4408
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/resolutions.json
    sha256: f23029a19e40dac9b364995bd9320d433b1bf271243b66eae1de651caee93cf1
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/run-b/run.json
    sha256: 94506a50c18ff05dad684eb8bdc705d92d86229d7d04f989be9aa118ece4b08d
  - path: .gnd-planning/milestones/ontology-from-questions/evidence/U7-run/vocabulary.orm.yaml
    sha256: 5866f6f2923283db1a2ae0f6e25adb80f7ae582342c62d1adf50a0e8fb7e906b
---

# Phase U7: one run from questions to the needs check (OQ5, as cut by amendment 6)

## Claim

A fresh agent, given four made-up questions about a marina and only the
packaged skills and the how-to, wrote a needs file and a vocabulary with a
catalogue, grew a model from a one-page specification in one round,
confirmed its rules at the checkpoint and reached a ready run. Three of the
four questions pass the needs check as the skill says to write them. The
fourth, a count, cannot pass: the check reports a computed part as
`unchecked`, so the run is ready only with a needs file that returns the
rows to count. The workflow works for questions that read stated facts. It
does not yet close for a question whose answer is computed.

No code changed. Nothing of the parked unit U6 was needed or taken.

## Gate output (verbatim)

The checks, run again by this session on the files kept in
`evidence/U7-run/` (`EVIDENCE` below), exit code first:

```
4 gnd needs check EVIDENCE/vocabulary.orm.yaml EVIDENCE/questions.needs.yaml
0 gnd needs check EVIDENCE/vocabulary.orm.yaml EVIDENCE/questions-rows.needs.yaml
0 gnd catalogue check EVIDENCE/vocabulary.orm.yaml
0 gnd needs review EVIDENCE/vocabulary.orm.yaml EVIDENCE/questions.needs.yaml
4 gnd needs check EVIDENCE/run-b/model.orm.yaml EVIDENCE/questions.needs.yaml
0 gnd needs check EVIDENCE/run-b/model.orm.yaml EVIDENCE/questions-rows.needs.yaml
0 gnd needs check EVIDENCE/run-b/model.orm.yaml EVIDENCE/questions-rows.needs.yaml --population EVIDENCE/marina.pop.json
0 gnd validate EVIDENCE/run-b/model.orm.yaml
```

The readiness report of the run with the needs file as the skill says to
write it (`readiness-faithful.json`): `"ready": false`, needs 3 passed, 1
"failed", 0 uncleared, 0 families without an outcome, checkpoint not held;
exit 1. With the workaround file (`readiness-rows.json`): `"ready": true`,
needs 4 passed; exit 0. Over the made-up population the rows are the right
answers: six lengths, six moorings with their berths, three seasonal
moorings, and four and two vessels on the two piers.

The agent ran 39 `gnd` commands (`commands.log`). The needs check on the
vocabulary took three attempts; every command of the growth passed at the
first attempt.

## Findings

Each is from the agent's report (`agent-report.md`) and none is repaired
here, under amendment 6.

| # | Finding | Kind |
|---|---|---|
| 1 | A need whose answer is computed (a count, a sum) is always `unchecked`, so `gnd needs check` exits 4 and the run is never ready. The skill says growth starts only when the three checks exit 0 and gives no way through | a gap in the product; the parked `gnd rules check` of U6 is one answer to it |
| 2 | The question-spec skill, step 7, says to write the rule "in the binding". A binding refuses `aggregate`, and the needs format page does not list it. The rule has to be a derived fact type of the model, which no page says | skill and format text |
| 3 | The readiness headline counts an unchecked need under `failed` | report wording |
| 4 | `--record-review`, `--interval`, and the shapes of the decisions and resolutions files are shown only in the replay example. The how-to gives the checkpoint and gap-report steps without their exit codes (both exit 1 when held) and names a keeps file without its format. The agent says it could not have finished without the replay script | how-to and skill text |
| 5 | Growth from a reply cannot grow the catalogue: a reply carries no reference population, so the grown model has none. No page says so | skill text, or a gap |
| 6 | The pages give no guidance for an entity the material does not name, here a mooring; the agent invented a mooring number | skill text |
| 7 | `--population` prints the rows for every parameter value; a parameter cannot be supplied | a wish |

## Boundary

- One run, one domain, four questions, one round, one agent. It is not the
  five-case proof the plan asked for (amendment 6, F3).
- The agent wrote both the specification document and the reply, so the run
  does not test growth from a document someone else wrote.
- Not exercised: a held round and a specification gap, a family of
  overlapping fact types, a keep, a decision other than confirm, a
  restructuring, extraction.
- The agent did not run the replay example; it read it.
- The working files of the run (proposal, preview, packets, records) were
  not kept. The run record names them by digest.
- No review ran on this record.

## Open questions

- **U7-Q1 (owner).** How a computed question passes the needs check:
  evaluate a need whose part is computed (a change to the check), take up
  the parked rules check, or state in the skill that such a question is
  written to return the rows. Until then a run with a computed question is
  never ready as the skill is written.
- **U7-Q2 (next milestone).** The text repairs of findings 2 to 6.
- **U7-Q3 (owner).** Whether an unchecked need should hold readiness at
  all, and whether the headline should count it apart from a failed one.
- U4-Q4 and U5-Q4 are answered in part: the run tooling and the
  specification mode were driven by a host once, on the plain path only.
