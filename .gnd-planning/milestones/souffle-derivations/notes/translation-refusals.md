# Translation failures · souffle

The owner prioritizes correctness over coverage. This is a caller procedure for the coding assistant running the translation. It does not enable public registration, change the API or send anything to an external service.

## Stop and report

1. Use the selected backend explicitly. Use the prepared snapshot's `evaluate` method for an exception on backend refusal. Catch `BackendRefused` at the task boundary, record its backend and safe reason and stop the affected task. If using `evaluate_result`, handle a refused status in exactly the same way. Never retry through Python, emit a partial translation, or report refusal as zero matches.
2. For a successful envelope, require a complete item for each required answer. An unavailable, protected or output-limited item never establishes an empty relation. If completeness is required, stop the task and preserve the original status. Do not relax disclosure or limits. Only a complete relation with zero rows answers the question with an empty set.
3. Ask the coding assistant running the translation for a supported equivalent or a verified extension. Give the backend, safe reason, intended rule semantics, and an authorized, minimal synthetic example. If the cause is unclear, say so. Do not forward private rows, hidden counts, original files, engine text or credentials. Use the current task conversation. No automatic network callback.
4. Before accepting an extension, compare typed outputs with hand-checked examples and an independent reference. Exercise missing coverage, empty inputs, duplicates, bounds and a neighboring unsupported case. Preserve the refusal whenever the proof is incomplete.

## Verified example

A grouped count has no explicit domain. Its body joins an archive and filters its String ID by equality. One archive row and 9,000 archive rows must trigger the same eligibility decision. Both requests stop without output. At 9,000 rows the work limit masks the unsupported operand. This is an open reason-precedence defect. Check filter eligibility before computing the work bound.

The supervisor used temporary private registration on beast-3, replaced the Python evaluator with a failing spy, and exercised both entry points. These are observations for the tested inputs only.

    count 1 souffle q_aggregate_00 unsupported-feature BackendRefused / no rows / no Python fallback
    count 9000 souffle q_aggregate_00 resource-limit BackendRefused / no rows / no Python fallback

- src/gnd/prepared_derivations.py · SHA-256 8488ac4f85c502c4efdb336b2550116e997ad2644d83e9ec163e133b8baa95de
- src/gnd/derivation_backend_souffle.py · SHA-256 1b80f47a45fa9f9b94570341be62dca3dd4a94a3aef34c05259145da685952e2
