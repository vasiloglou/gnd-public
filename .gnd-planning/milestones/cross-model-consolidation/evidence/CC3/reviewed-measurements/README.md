# Reviewed measurements and provenance

This separate acceptance case uses the same A.txt and B.txt bytes as the [previous type case](../reviewed-types/README.md). The approved source signatures couple the subject with its context. A reports an EvictionMethod, whole-number percentage, benchmark and setting. B reports a Model, whole-number percentage, metric and benchmark. The equal scores of 90 describe separate observations. A's zero-shot condition belongs only to A. The prior contribution-type and comparison decisions apply in this case.

The source definitions support one Benchmark domain of evaluation-suite names and one Percentage domain of integer percentages. Both mappings preserve the supplied values and units. The review confers no cross-source identity on result events. [Source citations](nominations.json) · [Exact choices](choices.json) · [Frozen schema expectations](expected-schema.json).

The two source models add nine explicit membership rows from four statements already present in the documents. Each membership cites the exact sentence that names the individual and type. The proposed deontic note rule cites its verbatim source sentence in the archived report, with the artifact path, commit, document digest and offsets. [Corrected A](A.json) · [Corrected B](B.json) · [Frozen answers](expected-answers.json).

The owner requested this separately labeled trial on November 30. Under the existing CC3 delegation, the expectations were frozen before publication. The blind reader receives the actual measurement decision and destination approval together with the input documents and official source and merged renderings. The answer key and earlier review verdicts are withheld.

## Publication and verification

The measurement decision declines the proposed common Method role and explicitly approves the complete source roles in its `approved_source_players` field. The destination approval binds the decision ID, both scalar equivalence decisions and the resulting file inventory. The two 90-percent readings retain their own subjects and qualifiers. [Decision ledger](decision-ledger.json) · [Exact destination approval](destination-approval.json) · [Published receipt](publication-receipt.json) · [Measured output](publication-result.json).

Run the acceptance case from the repository root.

```sh
python -m pytest -q tests/test_consolidation_measurement_review.py
```

The tests validate the typed source and destination roles, reconstruct all sixteen source rows from the published facts, verify their physical source excerpts, and compare both direct input orders and both union encodings. They also exercise incomplete signatures, incompatible scalar representations and mixed-kind nominations. The consolidation and query-policy selection passed 172 tests, and the packaged skill suite passed 59.

## Independent verdict

A fresh Claude Sonnet 4.6 session at high effort found all five review decisions implemented. It identified the exact measurement decision in the supplied ledger and supported both source signatures, both scalar equivalences, all seven original observations, all nine directly cited memberships and the proposed note rule. It reported zero contradictions and zero unsupported additions. [Blind verdict](blind-review/review.md) · [Submitted bytes and digests](blind-review/basis.json) · [Run metadata](blind-review/run.json).

The reader recorded one low-severity modeling distinction. The merged Benchmark description preserves the definition of a named evaluation suite. It supplies no independently checkable constraint that every possible string names a real suite. The sources provide no authoritative roster against which to enforce that claim. The reader also left subtype disjointness for Alpha and Theta undetermined. The documents support each individual's named memberships and shared catalogue key, and supply no disjointness rule. These boundaries apply to this trial.
