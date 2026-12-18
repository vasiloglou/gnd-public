# Translation failures · pyrel

The owner prioritizes correctness over coverage. This is a caller procedure for the coding assistant running the translation. It does not enable public registration, change the API or send anything to an external service.

## Stop and report

1. Use the selected backend explicitly. Use the prepared snapshot's `evaluate` method for an exception on backend refusal. Catch `BackendRefused` at the task boundary, record its backend and safe reason and stop the affected task. If using `evaluate_result`, handle a refused status in exactly the same way. Never retry through Python, emit a partial translation, or report refusal as zero matches.
2. For a successful envelope, require a complete item for each required answer. An unavailable, protected or output-limited item never establishes an empty relation. If completeness is required, stop the task and preserve the original status. Do not relax disclosure or limits. Only a complete relation with zero rows answers the question with an empty set.
3. Ask the coding assistant running the translation for a supported equivalent or a verified extension. Give the backend, safe reason, intended rule semantics, and an authorized, minimal synthetic example. If the cause is unclear, say so. Do not forward private rows, hidden counts, original files, engine text or credentials. Use the current task conversation. No automatic network callback.
4. Before accepting an extension, compare typed outputs with hand-checked examples and an independent reference. Exercise missing coverage, empty inputs, duplicates, bounds and a neighboring unsupported case. Preserve the refusal whenever the proof is incomplete.

## Verified example

An empty covered Integer relation joins an input containing 7 on a shared variable before adding 1. Python completes with an empty relation. The range proof cannot admit the join. The interval proof treats an empty side as [0, 0]. Test empty on either side and both sides, including negative, zero and positive controls, before expanding support.

The supervisor used temporary private registration on beast-3, replaced the Python evaluator with a failing spy, and exercised both entry points. These are observations for the tested inputs only.

    pyrel copied unsupported-feature BackendRefused / no rows / no Python fallback

- src/gnd/prepared_derivations.py · SHA-256 8488ac4f85c502c4efdb336b2550116e997ad2644d83e9ec163e133b8baa95de
- src/gnd/derivation_backend_pyrel.py · SHA-256 b1bf56933fb5ffe0db1b5f207a05e8bae4dee955e97563847db4e18104a6c82a
