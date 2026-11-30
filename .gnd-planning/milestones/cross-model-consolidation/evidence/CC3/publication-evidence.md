# Original issue publication

The [role proposals](../CC2/issue-365/role-proposals.json) bind every mapped source role. The [individual choices](issue-key-choices.json) explicitly identify Alpha with Alpha and Theta with Theta in the reviewed common Method scheme. Each pair points to an actual source fact, row and role. Omitting this record causes each route to refuse the equal target keys.

From the repository root, run the integration exercise with the ordinary decision driver, including the withheld approval and the independent target-row evaluator.

```sh
python -m pytest -q tests/test_consolidation_publication.py -k every_route_needs_a_destination_approval
```

The [route record](route-evidence.json) contains the four exact approval and destination receipts, file digests, independently reconstructed answers and CLI validation results. Each of the four output models was checked with both original source documents. The [blind comparison](fidelity/README.md) records the separate judgments on the original text and the label-swapped control.

The owner retained the original fixture and authorized a separate corrected trial. Its seven projected observations match the frozen answers. The independent reader confirmed the observations and raised outstanding questions about the role and entity types. [Corrected trial and interpretation](fidelity/README.md#corrected-prose-replay).

Fable 5.2 high requested changes to the first implementation. Its original verdict, the repairs made in response and the outstanding limitations are recorded separately. [Phase diff review](fable-review/review.md) · [Disposition](fable-review/disposition.md).
