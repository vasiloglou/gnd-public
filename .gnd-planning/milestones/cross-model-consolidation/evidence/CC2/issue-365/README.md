# Issue #365 input controls

A and B are independently valid v5 unattended models. They share the exact seed bytes. Each model passes `gnd validate` with its own document and `--require-documents`. Both use local fact IDs `beats` and `metric`, and both use the literal Alpha. The seed owns Method. A carries an additional note fact with a constraint and a located row.

The source-answer file was authored from the texts and original role assignments. The origin table was separately enumerated from source coordinates before running a union loader. Its 21 declarations include the two shared seed declarations exactly once. Its 16 role positions preserve the order of both method roles. Seven occurrence rows include all four comparisons, both measurements and the note. The reference and inline envelopes carry identical tables.

Before CC2, the separate invocation exits 64 on the second path, and the inline invocation exits 3 because the single-model parser rejects the envelope. The expected result is complete discovery, exit 0 on each, with identical qualified origins and discoveries.
