---
milestone: ontology-from-questions
station: phase
scope: phase-U5
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "uv run pytest -q tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_oq3c_restructure.py tests/test_oq2a_needs_check.py tests/test_oq1a_finder.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq2c_decisions.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py"
    exit: 0
  - command: "uv run python scripts/components_index.py --check"
    exit: 0
  - command: "uv run python scripts/components_index.py changed --base HEAD"
    exit: 0
  - command: "uv run ruff check <the changed Python files>"
    exit: 0
  - command: "python src/gnd/skills/gnd-ontology/examples/specification_replay.py"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-U5-spec.md
    sha256: 26394c1251f7e60c09da946cc8169d0bd30a916bf79441b4bfdf5749ebca7483
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U5-r1/BRIEF.md
    sha256: c498dd33a91f0f014c1b8e87daa44ec60a741245b670fe6a6ff394304fec22fe
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U5-r1/FINDINGS.md
    sha256: 66b00e92dc1e2d1e8b09435b070505fc0cdea396295d74d4735a1d920912715c
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U5-r1/diff.patch
    sha256: 88d05ca3befa04cea3a16c20bf1cda23130ca49f3c2beb1ce7df51917b78d281
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U5-r1/review.md
    sha256: 2d0c04a6a95bbe2105f8c72bca7d2abe2666246449fbc018f80764898c3afe20
  - path: AGENTS.md
    sha256: 4ce641f97a95a29cacdc1caf4adcac336722bbfe12738e508e89046e1039075a
  - path: dev/components/COMPONENTS.md
    sha256: 37f3f8ff81ba405aaa8686cee72673e94003b96e63fec92d011210de80794aa0
  - path: dev/components/graph.md
    sha256: 77c7c878ba8a5221c0a6b61f73eddeeb5b161f79cb64eda3025e7e0e4504ef5a
  - path: dev/components/modules/_root.md
    sha256: 72d1e8765a6a50e8829ab1005eacfe0d0daf0d7c2da88dcd411cf8d9324b2044
  - path: dev/components/modules/commands.md
    sha256: 177269f17e71adf518721a1d82753fe4fbcb97c1ac6d504cce2d71a466b8c744
  - path: dev/components/modules/evolve.md
    sha256: ff8b4efae86e6d60bb3c66476f0a51783defad40eedacbfbdf67873133402b18
  - path: dev/components/modules/skills.md
    sha256: 56b7f08d9b194ccd9e68d3ae6834523c75dc6eea5e20174b4e2ed89c3b2f7284
  - path: docs/agents/index.md
    sha256: 2d7f1d51b57ee1d1dc198ad128e4eca5da1e6190e27b6c367e0a3a5628e0784b
  - path: docs/how-to/build-a-model-from-questions.md
    sha256: 6af4f8809222d09013343c9ff13f7c45eb89ba17f4a0992c6318e6919ec2376e
  - path: docs/reference/disclosure.md
    sha256: 4990b173c023e37112e36914fd88179cdd74298575be8184c26555b6629c486c
  - path: docs/reference/formats.md
    sha256: 8311850eb150bcad4c2f7780cfd7f3f8fabaf97e0752e0f242e887671731c5dc
  - path: src/gnd/commands/checking.py
    sha256: 014990d65290ec91dc9e10eadb30fbe0b621e4c28369718b2f1ddffa5dfbca5b
  - path: src/gnd/commands/ontology.py
    sha256: 80177470f91db5bd416042a249143e30da573209fb890d5badc626437c3dd42f
  - path: src/gnd/decisions.py
    sha256: b5528a37f852b85dc30cad6f6df20a6deb8ffaeb68dabfa3db1e798a0b1b976e
  - path: src/gnd/disclosure.py
    sha256: 804fab69c77409fa79f4a7377ce0ed5084543710ec2f800dcf4062480e4407f8
  - path: src/gnd/evolve/candidates.py
    sha256: fe5b611c2302ba4db7d7e6c5511c713cbeb8a6a9905b4a806fa1f90e9c3555fd
  - path: src/gnd/evolve/consolidation.py
    sha256: db8e82437eb720a44df285e218d839156eff7825941bc3f433961e4fb2c2b5e1
  - path: src/gnd/evolve/restructure.py
    sha256: 5b50073a70c8c152adf45120e718a227569fd9afbd38cee1fc6a003530c22292
  - path: src/gnd/model_queries.py
    sha256: 0caa8a3082e1c1efbe9b82d02c2c778e38a3e6b43ab29cc90aba7a7c27ca3512
  - path: src/gnd/needs.py
    sha256: a95ad9b95c9b979a7c9519279e7d5cd3336e2ff646314aa10be92d9e5c748e8a
  - path: src/gnd/runrecord.py
    sha256: 1311b245528f8600e0634782722e95050e80ccfddc1bab98c7e53314e7afc2ff
  - path: src/gnd/skills/gnd-consolidate/SKILL.md
    sha256: 91c3dcfd383eb34da11d02c0aeeb429ba51266675aaec7994194746726bbddb4
  - path: src/gnd/skills/gnd-consolidate/references/nominations.md
    sha256: 9c9c1b595da8c3f501e1ff95b830f194b38f1cb1ebd2e6f30aa4ff173ed692d0
  - path: src/gnd/skills/gnd-consolidate/references/restructuring.md
    sha256: 3a5cf057f38c34b199f6de90e4554fe46c19e1b1ba6c009a4e97717d968c4454
  - path: src/gnd/skills/gnd-ontology/SKILL.md
    sha256: 5580732e0f896da34662bbb9103bfb6ea7a9734fe3e6155af26165a17d020a53
  - path: src/gnd/skills/gnd-ontology/examples/specification_replay.py
    sha256: 81da5fb4602490ae58f88a63dba072f8be99efa511c7493789a2e2a74ebd13aa
  - path: src/gnd/skills/gnd-ontology/references/run-format.md
    sha256: e6964720a3bfd72a6a45a0a7352687ad65bb59082774b1f1df1eb33ab4cb50d3
  - path: src/gnd/skills/gnd-orm-core/SKILL.md
    sha256: f7cc3091a125baf5e2a350a96776acd15711a2e9e87d19f624c8f1eb17dc2cce
  - path: src/gnd/skills/gnd-orm-core/references/needs-format.md
    sha256: 9dee6b32b7adbad6d7accc90b5c2d20dfefe862a327df9ef7693e20cb4b24df8
  - path: src/gnd/skills/gnd-question-spec/SKILL.md
    sha256: 2427a77bdf6399910cff026f731bc471fafffbbbdb982257e84d5d7810d1a6e7
  - path: src/gnd/skills/gnd-question-spec/examples/questions.needs.yaml
    sha256: 808eecfc2d0aacf06e328aaa709954e343eb304e6b7be18e67d1a3f2364079e4
  - path: src/gnd/skills/gnd-question-spec/examples/references/vocabulary-amended.catalogue.pop.json
    sha256: 443fd9a727c114c8e0dc7544d15dd1177ce0904fc6fdbd4dbe6c3ff4250a9135
  - path: src/gnd/skills/gnd-question-spec/examples/references/vocabulary.catalogue.pop.json
    sha256: 3ea0a56d23a662b89fb11ef3d5df3eaa4c984f8a8c587dfcc88225eec344cbad
  - path: src/gnd/skills/gnd-question-spec/examples/vocabulary-amended.orm.yaml
    sha256: 765c2e979cd617a27f47d364355c25dccf76e3b14a434c72d57c54a58164f003
  - path: src/gnd/skills/gnd-question-spec/examples/vocabulary.orm.yaml
    sha256: 428a43c04e7cdc9d9f0f5de50efc0aaa0e01654ea72fc21b33cba268ba31b3a5
  - path: tests/fixtures/ontology-from-questions/regression/decisions/restructuring.body.json
    sha256: 0d811d00cb7fb8ba0c1c26bafc04e428de24d334bdb7a42e4a4da7118ac2fdee
  - path: tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml
    sha256: 77aaa869371a624d524bfff879c504805312554a41c9445b597a6bf885f15144
  - path: tests/fixtures/ontology-from-questions/regression/nominations/transaction-family-full.json
    sha256: 0828c5278fe0da80121ebeccff95681be4b160e7fb407425d6cacf6bccffdcc4
  - path: tests/fixtures/ontology-from-questions/successors/dynamic-query-successor.json
    sha256: 9a1d7e1d100282f3381b62214a3edb9618fadb51752c2140bcb0563c7a8e7a2e
  - path: tests/fixtures/ontology-from-questions/successors/query-successor.json
    sha256: 1fe65d3e453993a0a9cd863130aa282a7f7435212453557d38020553f5b015c4
  - path: tests/support/oq_run.py
    sha256: 3084d563670a7996f633df30ffd1ab2a0345b5c23632d37ce82ef449eaa1fcce
  - path: tests/test_disclosure_mode.py
    sha256: 9e6e433c98e4687f30d0b73a4b7f4c233a8d4dbe21ed8ae6cd3ea59abd5668a9
  - path: tests/test_doctor_uninstall.py
    sha256: cc98f1dc0f9f27cf77d0c385c4092d80b084d4ff84582a09fed7f2499a234977
  - path: tests/test_oq1a_finder.py
    sha256: 7cefd6221f24d3538001119e862f19532b4521e3fe49a06a359e36d0da67e55f
  - path: tests/test_oq1d_run.py
    sha256: 1ba8546b38f4dbecf6d8c0c92268034e545b39692ba7e9bb26d766df91928972
  - path: tests/test_oq2a_needs_check.py
    sha256: 243f5a09fb52a0ed466d85dccaf76e8e0a02745dca05c5bf5066ec76851f3fce
  - path: tests/test_oq2b_gap_report.py
    sha256: aa440f3d983b949c278727a08ce740a772687f1d166dfbbe99a35d77a98db639
  - path: tests/test_oq3a_question_spec.py
    sha256: b7cb9d24e1e4b7090ecbff1335e1d7a3e08432ecd89e22b0c151fa61d9154db6
  - path: tests/test_oq3b_specification_mode.py
    sha256: a82e4ab961a09c729119d431a3a6cd91f639befaa4a1db3238f908344115270b
  - path: tests/test_oq3c_restructure.py
    sha256: 4cad331df005cf773a1a245db5357f91c598ddc0c6b486bec7ea8baa758e88d3
  - path: tests/test_packaged_skills.py
    sha256: a3243ec92728c58e71c42d22bab3cbf922783e39b61cf9316d9e1bd8d20fee08
  - path: tests/test_rf1_cli_pins.py
    sha256: 692aa93e46826eb7773bfd482c234be874ecc7888edf5ad60d1eaef64f2f8680
  - path: tests/test_rf5_commands.py
    sha256: 7229443c9880f72e42fc65b3011ae16603a35bf9c3ef3cbe0f1758e43b4a1f59
  - path: tests/test_rf7_structure.py
    sha256: 37e2f1b951d2c1487efef86f8be658d759d1baa635d419bb5355663cacb21ecb
  - path: tools/gnd_layers.json
    sha256: 67ed1199a757265fa0738bc90b8e73bc0c404370e11feaf912b678e802daed64
  - path: zensical.toml
    sha256: a90edc59b844abaa49a83bf687878e3c59613bde21b6f41be7015abc79edbe80
---

# Phase U5: specification mode (OQ3a, OQ3b, OQ3c)

## Claim

Unit U5 is implemented against its spec (`notes/phase-U5-spec.md`, delegated
ruling of 2026-12-14). Its plan gates pass on the regression case, and the
same rules are tested on made-up material that shares nothing with it.

**The question specification (OQ3a).** A new packaged skill,
`gnd-question-spec`, turns questions into a needs file and a vocabulary model
with closed lists and a definition for each value. A new command, `gnd needs
review MODEL NEEDS`, lists each value a need fixes that a closed list of its
role does not allow (`gnd-needs-review-v1`). On the skill's worked example it
exits 1 with one item on the first vocabulary and 0 on the amended one. It
evaluates nothing and opens no population.

**Restructuring (OQ3c).** The single-model consolidation driver has a fifth
action, `restructure`. A reviewer's decision states the entity type to
introduce, the fact types to add, remove and rewire, and the rules; the
driver builds the proposal, previews it with `--preview-only`, and applies it
only with the digest the preview printed. On the grown model of the
regression case, the ledger's restructuring introduces the acquisition entity
type, the needs that were bound to the old shape are bound to the new one,
and two purchases by one firm are told apart. The refusals are listed in
`restructuring.md`.

**Family outcomes and readiness (OQ3b).** The checkpoint packet gives each
family of overlapping fact types one outcome: consolidated, tied by a rule,
kept with a reason, or none. A packet is held while a family has none. A new
command, `gnd ontology run readiness`, prints `gnd-readiness-v1`: how many
needs pass the round-trip check, how many gap-report items are uncleared, how
many families lack an outcome and whether the checkpoint is held. Document
support and kind grades are listed as diagnostics and decide nothing. On the
regression case the grown run is not ready (3 of 15 needs pass, six families
without an outcome), and the repaired run with its resolutions and keeps is
ready (15 of 15). The gnd-ontology skill has a specification mode with six
design checks, each with its command, and a replay example that runs the
whole procedure on made-up material and exits 0.

**What differs from the spec or the ledger, and why.**

- The repaired run needs three keeps to be ready. Before the review the
  ledger expected no family without an outcome there; that was wrong. Once
  the rules are confirmed the fact types are in the reviewed include, and the
  checkpoint now reads the whole vocabulary: five families, two tied by a
  derivation rule and three pairs a reviewer keeps with a reason. The ledger
  states the five and the reasons (review findings 2 and 3).
- A derivation rule that reads another member ties a family, as well as a
  confirmed rule that references two members. The spec named the confirmed
  rule only.
- The restructure body carries model-level rules (`constraints`) and other
  object types, since the rule that identifies the new entity type is a
  model-level rule over two added fact types.
- A nominated group of fact types allows `restructure` as well as `leave`.
- After the ledger's restructuring the grown run has four families, two of
  them among the new fact types. `consolidated` is tested on the grown run
  and the other two outcomes on the repaired run (delegated decision 5).
- A restructuring always needs the accepted digest, also when the evolution
  service would not class its operations as breaking (review finding 6).
- `gnd needs check` now binds a root that owns no fact type and includes its
  vocabulary, which is what a root looks like after `decide`.
- The walk that finds what a rule references moved from `gnd.decisions` to
  `gnd.model_queries` (`named_fact_types`, `named_object_types`), so the
  lanes layer can use it. `gnd.decisions.named_fact_types` stays as an alias.
- The how-to and the replay grow the model from an empty unattended root and
  a document that states the vocabulary in words. The first draft said to
  seed the run with the vocabulary model, which the first round refuses
  (review findings 16 and 17).

**Size.** About 3,450 hand-written lines against an estimate of 3,000 and a
stop line of 6,000: source 1,110, tests 1,250, made-up fixtures and examples
760, pages 330. About 900 of them answer the review.

**Component decisions.** The index proposed overlaps for the new functions;
each was read and rejected as a different capability. One entry was added,
`skills.specification_replay`; `src/gnd/evolve/restructure.py` joined
`evolve.consolidation`; the reference walk is recorded under
`model.reference_resolution`. Reused: `gnd.model.load_model_bytes_composed`,
`gnd.evolve.service.EvolutionService`, `gnd.evolve.nominations`,
`gnd.gapreport`, `gnd.needs.check` and `ModelIndex`. Two entries are listed
for a reread and were reread without a change of text: `infra.disclosure`
(two value-free commands were added to its table) and `subsystem.check`.

**Review.** One Codex round (`notes/reviews/phase-U5-r1/`), verdict
CHANGES_REQUESTED with 18 findings: 9 High, 8 Medium and 1 Low. All 18 were
acted on in this unit: 17 are defects fixed with a test each or a corrected
page, and 1 is a ledger row and a test that could pass with the rule broken,
rewritten. Two more defects were found here while fixing and are listed in
`FINDINGS.md` with the 18. The fixes were written before their tests, so no
new test was seen to fail first; each uses the reviewer's input or one of its
class. The review started while the affected-tests run on the same bytes was
still going; that run then passed. All gates were run again after the fixes,
and the reviewer did not read the fixes.

## Gate output (verbatim)

```
$ uv run pytest -q tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_oq3c_restructure.py tests/test_oq2a_needs_check.py tests/test_oq1a_finder.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq2c_decisions.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
1599 passed, 2 deselected
$ uv run python scripts/test_affected.py
3521 passed, 5 deselected
$ uv run python scripts/components_index.py --check
(no output, exit 0)
$ uv run python scripts/components_index.py changed --base HEAD
changed against HEAD (f969ea7): 62 file(s) differ; 0 to fix, 0 warning(s), 2 to reread, 1 of them subsystem(s)
$ uv run ruff check <the changed Python files>
All checks passed!
$ python src/gnd/skills/gnd-ontology/examples/specification_replay.py
exit 0, "ready": true
```

The first command is the unit's test modules and the guard list in one run,
after the review fixes. One verb line of the component index was edited after
the affected-tests run started; the two index commands were run after it.

## Boundary

- Nothing was pushed, and no pull request was opened. The work is one commit
  on the local branch `ontology-from-questions`.
- No live model call was made. The replies are committed fixtures.
- All fixture and example material is made up: firms and figures in the
  skill's example, a tool-hire shop in the replay, parcels and dispatches in
  the restructuring tests.
- No test reads a file under the planning folder.
- A restructuring moves no rows. A member that holds sample rows, is
  computed, or is read by a confirmed rule is refused; the reviewer changes
  the model first. It confirms nothing: every rule it adds awaits a decision.
- The checkpoint reports a family whose members are all in pinned includes,
  and nothing here can consolidate it; it is tied by a rule or kept.
- The readiness report says whether the needs pass their round-trip check
  and the checkpoint is clear. It does not say the answers are right on real
  data; no population is required.
- `gnd needs review` reads closed lists only. A value in a role with no list
  is not read.
- The full default suite was not run; the affected tests were.

## Open questions

- **U5-Q1 (owner).** The repaired run is ready only with three keeps whose
  reasons were written here (two dates of one acquisition, its share and its
  consideration, a registry number stated twice). Are those the reasons a
  reviewer would give, or should one of the pairs be consolidated in the
  repaired replies instead?
- **U5-Q2 (owner).** A restructuring refuses a member that a confirmed rule
  reads, so a reviewer first withdraws or re-decides that rule. The
  alternative is to carry the rule over as proposed. Refusing is the
  narrower contract; is it the wanted one?
- **U5-Q3 (U6 or later).** In an unattended root where no declaration the
  check can see cites a passage, the needs check's probe has none to cite and
  is refused. The regression and replay runs are not affected: their fact
  types keep their passages in the reviewed include. No test covers the bare
  case.
- **U5-Q4 (U7).** The specification mode has been driven by tests and the
  replay only. The live run of U7 is its first use by a host.
- **U5-Q5 (owner).** A family whose members are all in a pinned include can
  only be tied or kept from the including root. Should the packet say which
  file owns the members, so the reviewer knows where a consolidation would
  have to happen?
- U4-Q3 stays open: no fixture runs `gnd evolve from-reply` on a root with
  an included vocabulary.
