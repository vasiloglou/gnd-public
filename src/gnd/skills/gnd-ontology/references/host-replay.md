# Replaying a host checkpoint

The host owns durable evidence and authorization. This example operates on the host's already verified data in memory. Each item in the ordered inputs is a (document ID, content digest) pair. The completed prefix is the order recorded after committed rounds. Compare both ID and bytes. Before calling, reconcile any interrupted application against the journal. Supply a resulting model digest only after confirming the completed apply or reviewed keep in that journal. Record the reviewed count and verified digest together.

```python
def next_round(inputs, completed, *, model_digest, recorded_digest, reviewed_count,
               pending, shared_players, excess_entities, excess_reviewed, interval=10):
    count = len(completed)
    if interval < 1 or not 0 <= reviewed_count <= count:
        raise ValueError("invalid review interval or count")
    if tuple(inputs[:count]) != tuple(completed) or model_digest != recorded_digest:
        return "reconcile", None
    since_review = count - reviewed_count
    if since_review > interval:
        return "incomplete", None
    new_signal = shared_players or (excess_entities and not excess_reviewed)
    if pending or since_review == interval or (since_review and new_signal):
        return "review", None
    if count == len(inputs):
        return ("review" if since_review else "verify"), None
    return "grow", inputs[count]
```

A declined apply keeps the checkpoint pending. A separately recorded decision to keep the existing declarations finishes it. The caller commits each completed round once by binding advancement to the expected input prefix and digest. A retry reads that evidence before acting. Use current-round shape evidence for shared players. Store excess_reviewed when a completed review examined the current excess of entity types over fact types. Clear it when a committed round no longer has excess entities. A later crossing then triggers a fresh review. A persistent reviewed excess leaves the ordinary cadence and other triggers active. Review the final partial interval before freezing it. For a run starting at count zero with no training inputs, verification requires an independently reviewed starting root.

## Measuring held-out reuse

Use source document digests as support identifiers. The support map includes only verified training evidence at the frozen model revision, including evidence for seed declarations where available. Supply all grown fact IDs, even those with no known supporting document. Pass rows only after the extraction and sidecar have verified against that same frozen model. Validate the held-out digest before running extraction as well.

```python
def reuse_counts(grown_ids, support, rows, *, training_digests, held_out_digest):
    if held_out_digest in training_digests:
        raise ValueError("held-out document occurred in training")
    grown = set(grown_ids)
    shared = sum(len(training_digests.intersection(support.get(fact, ()))) >= 2 for fact in grown)
    total_rows = sum(len(values) for values in rows.values())
    reused_rows = sum(len(values) for fact, values in rows.items()
                      if training_digests.intersection(support.get(fact, ())))
    return (shared, len(grown)), (reused_rows, total_rows)
```

Keep the numerator and denominator even when reporting a percentage. A denominator of zero makes that percentage unavailable.
