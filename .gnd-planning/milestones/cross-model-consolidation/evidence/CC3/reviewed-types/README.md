# Reviewed entity and comparison types

This case reuses the exact A and B models, documents, fact-role proposals, individual key choices and seven frozen observations from the corrected case. It changes only the semantic decisions. The requested scope is whether three contribution names denote the same type and which participants a comparison may accept. [Source fixture](../corrected-prose/README.md).

Under the owner's delegated CC3 review on November 30, the three names denote one type in these catalogues. A defines Work and B defines Publication or Paper using the same contribution and catalogue criterion. All three declarations use the same pinned key type. The decision authorizes no individual contribution identifications. [Evidence-bearing nomination](nominations.json).

A comparison may come from A with an EvictionMethod winner and EvictionMethod opponent on a Benchmark, or from B with an EnsembleStrategy winner and LearningMethod opponent on a Metric. Retain the two typed facts. The observed overlap for Theta does not license mixed pairs or reverse B's winner and opponent. A generic Method by itself is insufficient in either fact. The measurement and note decisions are unchanged. [Publication choices](choices.json).

The owner requested a separate acceptance case and fresh blind review. The case and its expectations were frozen before the destination was built. The reader receives source material, public renderings and the review decisions as evidence. The expected answers, test assertions and past verdicts are withheld. [Frozen expectations](expectations.json).

## Reproduction

From the repository root, exercise all four routes using the ordinary review and publication driver.

```sh
python -m pytest -q tests/test_consolidation_publication.py -k reviewed_type_case
```

The test follows source aliases into the validated destination, inspects every comparison role, compares the seven observations with the frozen answers and checks refusals when a decision is missing. Each of the four routes requires its own approval. [Actual decision ledger](decision-ledger.json) · [Receipt for the submitted blind-review run](publication-receipt.json).

## Independent verdict

A fresh Claude Sonnet 4.6 session at high effort reviewed the source and destination renderings with tools disabled. It supported the three-way **type** equivalence, both comparison signatures and all seven observations. It reported no contradiction. With zero contribution instances, population agreement gives no independent evidence that the names denote the same class in these catalogues. That judgment rests on the definitions, identification criteria and recorded review. The decision joined zero individuals. [Reader verdict](blind-review/review.md) · [Exact input manifest](blind-review/basis.json) · [Run metadata](blind-review/run.json).

The reader flagged the absence of standalone membership facts for several comparison participants. GND also observes membership through a typed role. A direct query against the submitted destination recovers Alpha, Eta, Gamma and Theta as EvictionMethods, Delta and Theta as EnsembleStrategies, and Beta and Kappa as LearningMethods. The reader's observation about the provenance of Alpha's explicit membership facts stands: those cite measurement sentences although each source has a more direct membership statement. The reader could not establish subtype disjointness from the texts. [Measured type extensions and comparison signatures](publication-result.json).

The measurement remained a separate concern. Its shared Method role permits future instances beyond A's EvictionMethod and B's Model. The actual ledger records Method as an approved player for that measurement. The blind packet supplied the mapping and retained-comparison decision but omitted the measurement approval submission, so the reader could not verify that distinction. The reader also questioned the cross-source Benchmark and Percentage choices and the rationale recorded for the note constraint. This verdict applies to the separate type case. [Decision ledger](decision-ledger.json) · [Submitted material](blind-review/request.txt).
