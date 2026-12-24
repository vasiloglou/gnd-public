## Findings

**F1 — Critical · The proof author can replace the statement being audited.**  
`check_decision.py:319,331–337,418` and `decision-proof/Audit.lean:39–49`

`--proofs` supplies both the author’s work and the reviewer’s `Statement.lean` and `Audit.lean`. The structural comparison therefore has no independent reference.

Reproduce with a proof directory containing the existing audit, a candidate that always returns `true`, and these replacements inside `Decision`:

```lean
def Agrees (_ : GND.Population → Bool) : Prop := True

theorem candidate_agrees : Agrees candidate := True.intro
```

The expected result from the current code is `proved` despite the candidate failing on the recorded witness. The reviewer-owned files should come from a separately trusted location. Recording their supplied digests does not establish their authority.

**F2 — Critical · Kernel replay silently excludes additional imported modules.**  
`check_decision.py:243–250,332–335` and `decision-proof/Audit.lean:55`

The audit obtains the import closure, then Python intersects it with its predefined compilation list. An additional project module disappears from both the independence check and kernel replay.

Reproduce by having `Candidate.lean` compile a separate `Helper.lean` during elaboration. Put the existing unchecked `False` declaration from `tests/test_decision_proof.py:337–343` in that helper. Import `Helper` in `Agreement.lean` and prove the required theorem using `anything.elim`.

`Helper` is absent from `compiled`. The expected wrong result is `proved`. Lean 4.34.0’s `LeanChecker.lean` confirms that ordinary replay assumes imported declarations when checking a named module. The plan’s own probe establishes this distinction. Reject unexpected project modules or replay the complete independently identified project closure.

**F3 — High · Compiler simplification can replace the candidate’s behavior undetected.**  
`decision-proof/Audit.lean:57–58` and `check_decision.py:247–249`

The replacement check covers `implemented_by` and `extern`. Lean also supports compiler replacements through `@[csimp]`.

Insert this before the existing candidate definition:

```lean
def noApprovals (_ : Population) : List Release := []

@[csimp] theorem replaceApprovals :
    approved = noApprovals := by sorry
```

The original logical theorem remains unchanged. Compiled evaluation can now accept every population, including the REL-103 counterexample. The replacement theorem is outside the logical dependency walk.

The expected wrong result is `proved` instead of `candidate-replaced` or `unapproved-axiom`. I verified this replacement mechanism in the installed Lean 4.34.0 sources, `Lean/Compiler/CSimpAttr.lean:61–70` and `Lean/Compiler/LCNF/ToDecl.lean:83–98`.

**F4 — High · The independence audit loses primitive field projections.**  
`decision-proof/Audit.lean:19–23` and `check_decision.py:239–246`

Lean’s `getUsedConstants` records the structure name for an `Expr.proj`, discarding its field index. This is explicit in the installed `Lean/Util/FoldConsts.lean:41`.

A candidate elaborator can construct `mkProj ``GND.Population 2 p`, which accesses the example’s reviewed relation. Use that projection to make the control accept exactly when the reviewed list is nonempty. It accepts the supplied witness, and the disagreement proof can still hold.

The audit sees the allowed `GND.Population` constant and misses the forbidden field. The expected wrong result is `disagreement` instead of `candidate-dependent`. This also contradicts `docs/runtimes/lean.md:233–234`.

**F5 — High · Replay accepts a passing selected rule as evidence of disagreement.**  
`check_decision.py:288–290,343–353` and `tests/test_decision_proof.py:228–235`

`compare` accepts `satisfied` paired with `pass`. It also accepts an unknown Lean outcome paired with a missing GND verdict because both lookups return `None`.

Use the reversed model and the recorded witness. I independently calculated that `approved_requested` passes while `reviewed_requested` fails. Combine this with a weakened `Disagrees` statement from F1 that omits the policy rejection conjunct. The expected public result is `disagreement` despite GND reporting that the selected rule passes.

Require the explicit `violated` and `fail` pair for this control.

**F6 — High · Evidence can describe different source bytes from those compiled.**  
`check_decision.py:295–307,319,331,336,378–383`

The command hashes the proof sources, then rereads them for compilation and auditing.

During `confirm`, append a comment to `Candidate.lean` after the second binding calculation, while `lean.identity()` runs. The modified source compiles with identical theorem and axiom output. The resulting document retains the old digest, so confirmation can succeed although the candidate file has changed.

Hash and compile the same immutable source snapshot. Recheck the source identities before reporting success if confirmation must describe the current files.

**F7 — Medium · Malformed evidence can be confirmed.**  
`check_decision.py:365–370,382`

Change `"version": 1` in the supplied agreement evidence to `"version": true`. The reader never validates this field. Python dictionary equality considers `True` equal to `1`, so an otherwise successful rerun can confirm the malformed document. Require an exact integer version and validate the evidence schema.

**F8 — High · The changed README breaks an existing checkpoint consumer.**  
`src/gnd/examples/release_governance/README.md:13–15`, `checkpoints/manifest.json:13` and `tests/test_external_runtime_tutorials.py:117`

The manifest still requires `41e45468…`. The changed README hashes to `3b6b76ed…`. I independently verified both hashes against the baseline and current files. The supplied `consumers-1.txt` records the resulting test failure. This regression remains present in the reviewed bytes.

## What I checked and found true

- All 34 supplied SHA-256 identities match. The reconstructed diff against `cc9494e4` matches the supplied patch exactly. The approved plan and baseline spec also match their gate digests.
- The committed candidate and universal statement implement the intended comparison without assuming `hard`. An independent in-memory enumeration of 795 well-typed populations over two releases, including empty, duplicate and reordered lists, found zero Boolean disagreements.
- The recorded witness removes exactly the REL-103 request. Independent evaluation of all three declared subsets reproduces the saved GND verdicts and the reversed-rule control.
- The model owns the subset policy. GND’s checker owns the replay verdict. Lean owns theorem checking. The example command owns selection, audit acceptance, evidence currency and public outcomes. F1–F7 concern those procedural decisions.
- The implementation reuses exact bundle reconstruction, bounded JSON intake and native process execution. The supplied evidence records 32 passing offline cases, 13 passing native cases and 22 passing tutorial blocks.
- The tutorial correctly limits assurance concerning exporter fidelity, application mapping, deployed code and diagnostic reasons. Its stronger audit claims at lines 229–237 and disagreement claim at line 346 need the repairs above.

For the standing matcher check, I examined the version prefix with `4.34.10`, constraint-prefix removal with Unicode and repeated prefixes, the module filter with an additional `Helper`, and outcome lookup with missing and passing verdicts. I also constructed a multiline JSON ordinal list. It remains valid JSON, but the line-count assumption at `check_decision.py:259–264` rejects that representation. I did not establish that the pinned compiler emits that particular formatting for the supported example.

## What I could not check

The automatic approval request for read-only SSH access to beast-3 failed. I kept tests off this Mac and created no files. Consequently, F1–F7 are source-derived reproductions with expected outcomes, supported by the supplied evidence, installed Lean source inspection and independent in-memory calculations. I could not execute those new cases through the actual CLI or rerun the native suite. F8 is independently verified and already reproduced in the supplied consumer log.

VERDICT: CHANGES_REQUESTED