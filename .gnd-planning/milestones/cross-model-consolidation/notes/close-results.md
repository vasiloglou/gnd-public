# Consolidation milestone results for #365 and #372

## Discovery and input parity

CC1 added a shared declaration inventory and citation checks to the single-model nomination workflow. In the final nine blind trials, each of four positive runs recovered all three expected synonym pairs. Each of five controls avoided false equivalence. Earlier unsuccessful trials remain in the ledger. The original single-root discovery and decision fields matched the frozen compatibility snapshot. [CC1 record](../008-phase-CC1.md).

CC2 compared A+B, B+A, a union referencing the original files, and a union carrying their bytes inline. All four recovered the independently frozen origins, role bindings and source occurrences. An explicit origin table makes this a reversible union. A flat concatenation that discards origins cannot reproduce that provenance. The twelve valid blind runs comprise five document-backed positives, two held-out model-only positives and five negative controls. Two additional attempts timed out. The tests exercised exact byte limits, stable leave decisions under reviewed source replacement, and separate individuals with coincident keys. [CC2 record](../010-phase-CC2.md).

## Publication and fidelity

For the original #365 case, each of the four routes required its own publication approval. Ordinary validation with both source documents succeeded on all four destinations. An independent evaluator followed the named roles into published facts and recovered all four comparisons, both measurements and the constrained note. It detected a deliberately reversed target comparison. B supplied no zero-shot condition. The original blind reader found that B's model asserted memberships that B's prose did not state. The label-swapped control detected both incorrect attributions. [Publication receipts and answers](../evidence/CC3/route-evidence.json) · [Original blind evidence](../evidence/CC3/fidelity/README.md).

| Separately frozen case | What the blind reader established | Evidentiary boundary |
| --- | --- | --- |
| Corrected prose | Recovered all seven observations from the corrected texts. | The result still raised questions about Work, Publication and Paper equivalence and the shared Method roles. |
| Reviewed contribution and comparison types | Supported the explicit Work/Publication/Paper equivalence and the separate, narrower A and B comparison signatures. | No contribution instances occur in this fixture. Measurement roles, shared scalar types and citation concerns remained open in this trial. |
| Reviewed measurement roles and provenance | Supported all five decisions, all seven original observations, nine directly cited memberships and the proposed deontic note rule. Reported zero contradictions and zero unsupported additions. | A reports Alpha at 90 percent on Bench1 under zero-shot. B reports Alpha at 90 percent Recall on Bench2. The two results retain distinct identities. |

The last case reused the reviewed-type case's document bytes. Its four encodings produced identical proposed model files with route-specific approvals. The reader saw the actual measurement approval along with both source renderings and the merged rendering. Neither source enumerates a complete benchmark roster or states whether Method subtypes are disjoint. Bench1 and Bench2 are attested names. Alpha and Theta each retain every attested membership. [Corrected prose](../evidence/CC3/fidelity/README.md) · [Reviewed types](../evidence/CC3/reviewed-types/README.md) · [Reviewed measurements](../evidence/CC3/reviewed-measurements/README.md) · [Source-text limits](source-text-limits.md).

## Publication controls

The public-driver tests exercise distinct equal-valued measurements, inverse comparisons with two original witnesses, and three occurrences with different setting evidence. Separate controls cover restricted and complete authorship views, approved role loss, mandatory participation, seed-attached rules and deontic warnings. Publication tests exercise omitted or stale approval, conflicting leaves, existing destinations, interruption before and after rename, and recovery. The first Fable audit requested changes. Its sixteen findings and the corresponding repairs or scope decisions are preserved individually. [Phase specification](phase-CC3-spec.md) · [First Fable review disposition](../evidence/CC3/fable-review/disposition.md).

## Reproduction on GND 0.6.0

Running the following from the repository root exercised the ordinary multi-input finder on the original issue fixture. In both separate-file orders and with each union as the sole model argument, the mapped scan completed with 755 charged items and 19 pairs. All four original publications recorded the same model SHA-256, `60f219a05d2bdd06fd600c613df6fb8e7232f5fa50442418c80d712ada756334`. Their distinct destination approvals and receipts appear in the [route record](../evidence/CC3/route-evidence.json).

```sh
fixture=.gnd-planning/milestones/cross-model-consolidation/evidence/CC2/issue-365
gnd consolidate candidates "$fixture/A.json" "$fixture/B.json" --document "$fixture/A.txt" --document "$fixture/B.txt" --mappings "$fixture/role-proposals.json"
python -m pytest -q tests/test_consolidation_publication.py tests/test_consolidation_measurement_review.py
```

## Issue disposition submitted for independent close review

For **#372**, the blind discovery trials demonstrate recovery of the Work, Publication and Paper synonym group. The broader Work control includes books and records a directional relationship. The remaining negative controls exercise overlap, a homonym, a non-transitive chain and insufficient evidence. A single-root replay reproduced the prior discovery and decision fields. Recall over the reporter’s entire corpus is unknown. [CC1 trials](../evidence/CC1/blind-runs.json) · [CC2 trials](../evidence/CC2/blind/results.json).

For **#365**, the public two-document replay demonstrates origin-preserving consolidation and recovery of the supplied source answers across both direct input orders and both lossless union encodings. Prose fidelity of the original B input retains the reader’s membership finding. The separately reviewed measurement case supplies the narrower positive result described above. These dispositions apply to the topic branch. GitHub issue resolution and release publication are separate actions.

## Independent CC3 diff review and final checks

Fable 5.2 high returned **not ready to close** on the full change through `1d7557a2`. The repair at `24926b11` binds the blind outputs to replay checks and refuses source rules that would acquire another source’s population. In a bounded follow-up Fable found no new code blocker and required the post-repair results. The four cases and the positive scope control passed in the 46-test focused suite. The required regression selection reported **1 failed, 1032 passed, 2 deselected in 177.08s (0:02:57)**. Only the accepted historical reference-link failure occurred. All fourteen lint findings and the complete layer inventory matched the starting baseline. Two additional failures in a separate expanded selection were reproduced on the starting commit. [CC3 ruling](../012-phase-CC3.md) · [Exact checks](../evidence/CC3/verification.json) · [Independent repair review](../evidence/CC3/fable-final-review/repair-review.md).
