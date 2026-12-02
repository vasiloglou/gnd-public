# Review: phase GF5, round 2 (`06d047ef` → `8ded3a4b`)

All four named files match the SHA-256 values in the brief, so this review reads the bytes the brief names. The working tree is clean apart from the untracked review directory.

GF5's earlier findings F1–F3 are closed: I reproduced each repair against the bytes. One acceptance gap from the phase plan is still open, so the verdict is CHANGES_REQUESTED.

## 1. Findings

**F1. Nothing fails when the paragraph's three actions are removed (completeness; I treat it as the outstanding acceptance blocker)**
- **Where:** `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md:353` and `tests/test_unattended_growth_guidance.py:284-289`.
- **What is wrong:** The plan's GF5 entry (`notes/extraction-growth-feedback-plan.md:52`) says: "Omission of any of the three actions fails the documentation check." No test in the repository does this.
  - The drift guard only checks the commands and options that are present.
  - Its non-vacuity asserts mention the `evolve preview` and `validate` invocations, not the extraction invocation or the paragraph.
- **Observable consequence:** A later edit can delete the report hand-back, the cadence or the extraction step and every test stays green.
- **Reproduce:**
  1. In a scratch copy of the repository, replace line 353 with `Consolidate when convenient.`.
  2. Run `test_unattended_growth_guidance.py`, `test_packaged_skills.py`, `test_disclosure_docs.py`, `test_vg5_seeded_growth_example.py` and `test_vg2_evolve_sources.py`: **130 passed**.
  3. Separately, change `` `gnd extract MODEL --out DIR --value-lists` `` to `` `gnd extract MODEL --out DIR` ``: `_drift` returns `[]`.
- **Caveat:** Spec acceptance item 1 phrases this as a reading check. If the owner reads "documentation check" as a manual reading, this drops to hardening. That decision is the owner's.

**F2. Two recorded digests can't be reproduced, and the verify inputs aren't recorded (hardening)**
- **Where:** `evidence/GF5/walkthrough.json:207` and `:218`; verify records at `:204-228`.
- **What is wrong:**
  - The artifact index embeds the absolute model path in two places, `header_template.model` and `model.path`. The walkthrough doesn't record that path, so `index_sha256` depends on bytes nobody can rebuild.
  - The verify entries don't name the population or sidecar that was checked.
  - They also leave out the deontic warning that verify actually reports.
- **Observable consequence:** I rebuilt the GF1 unattended fixture exactly as `tests/test_extract_value_lists.py:102-120` does.
  - These match the walkthrough: `model_sha256` (`cc8c0317…`), both `projection_sha256` values (`a7678080…` and `b463cf12…`), and the vocabulary line. The line appears once in the disclosed verbalization and not at all in the blind one.
  - The index digests don't match: mine were `6db9b8b2…` and `a7c3a5b2…`, against the recorded `9d6bd68e…` and `709e3ecd…`. The only difference in the index is the absolute path.
- **Reproduce:**
  1. Run `gnd extract grown.orm.yaml --out D [--value-lists]` from any other directory.
  2. To get verify to run at all I had to supply an absolute-path population header and `--artifacts DIR`. With those, both modes give exit 0, `EXTRACTION: state=ran`, the literal `positive` retained, and `[warning] … violated: 'positive'`.
- **Suggested fix:** Record the model path (or a digest of the index with the path normalized), the population and sidecar digests, and the warning count.

**F3. The applied paragraph differs from the approved text, and nothing records why (completeness, process)**
- **Where:** `unattended-growth.md:353` compared with `phase-GF5-spec.md:7` and `:25`.
- **What happened:** The delegated approval covers the spec at `02126c53…` (commit `6b62d9c5`), whose last sentence is "Select `--value-lists` when…". The shipped sentence now reads "build its bundle with `gnd extract MODEL --out DIR --value-lists`".
  - The change was needed: running `_drift` on the base `06d047ef` text returns `['--value-lists: unknown option --value-lists']`. That is the drift failure, and the head text fixes it.
  - Neither the spec nor the walkthrough records the deviation.
- **Observable consequence:** Someone auditing the approval against the shipped bytes finds text no one approved.

**Pre-existing, outside this diff (style/hardening):** The drift guard reports the legal argparse form `--out=DIR` as an unknown option. It also skips any invocation that has a prefix, for example `uv run gnd extract … --value-listz`, which returns `[]`. The reference uses neither form today.

## 2. What I checked and found true

- **The drift test now covers the extraction invocation (earlier F1 closed).**
  - At head, `_invocations` yields `gnd extract MODEL --out DIR --value-lists`, which resolves to the `("extract",)` parser (`--out`, `--value-lists`, `--guidelines`).
  - These mutations are each reported: `--value-list`, `--outdir`, `gnd extrakt`, `--kinds-report`.
  - The base text failed the guard; the head text passes.
- **Blind and disclosed bundle and verify measurements are recorded (earlier F2 closed),** with the reproducibility gaps described in F2 above.
- **The distinct-template witnesses are exact (earlier F3 closed).**
  - I ran a fresh `gnd consolidate candidates` on `tests/fixtures/kind-growth-feedback/grown.orm.json`. Its members, `distinct_templates`, witnesses and `evidence_sha256` equal `consolidation_observed`, and the evidence digests don't depend on the file path.
  - Adding three repeats of `fd` leaves the counts at `[2, 1]`.
- **The selected reference is the only copy.** It is a single tracked file under `src/gnd/skills/…`, with no twins to diverge. Read alone, the paragraph names both reports, who receives them and when, the host's interval, the earlier triggers and the extraction command.
- **The diff stays in scope:** one paragraph plus walkthrough evidence; #398 is untouched.
- **Tests:** the unattended-growth, packaged-skills, extract value-lists, extraction-feedback, kind-growth, VG5, VG2, disclosure-docs and disclosure-mode tests ran to **293 passed**.
- **Standing check (code fitted to its examples):** the diff adds no code. Its only test coverage comes from the drift guard, which predates the diff.
  - I tried its `_CODE_SPAN`, `_FENCE` and whitespace-split matchers on: a span wrapped across a line (`gnd extract\nMODEL …`), which was correctly accepted; doubled spaces; `--out=DIR`, which was wrongly rejected; and the `uv run` prefix, which was wrongly ignored.
  - The two wrong results are the pre-existing items above, not new findings.

## 3. What I could not check

- **The earlier round's finding text.** There is no `phase-GF5-r1` directory, so I inferred F1–F3 from the claim wording.
- **The exact recorded `index_sha256` values,** because the author's absolute model path isn't recorded (see F2).
- **The author's actual verify inputs.** I reconstructed an equivalent population and sidecar.
- **Side effects of running things:** tests and probes ran with a virtual environment and scratch files under `/tmp/gf5r2-*`, outside the repository. The repository tree is unchanged.

VERDICT: CHANGES_REQUESTED
