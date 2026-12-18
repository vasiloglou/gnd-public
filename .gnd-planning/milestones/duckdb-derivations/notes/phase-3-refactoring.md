# Phase 3 refactoring review

The first recursion helper imported its adapter for SQL type and column helpers. Both RF1 and RF8 flagged the cycle. The adapter now supplies the required values. Preserve the existing layer direction, including for lazy imports. Keep recursive delta management local to its module. The session owns successful tables, and an aborted recursive step must release its accumulator and all deltas before reuse.

The compiler checks type identity before parameter binding. String equality and inequality now cover the same-primitive operands in either order. Preserve unsupported mixed types. The original numeric-only filter refused 19 legal joins at both scales. The benchmark separates native collection and decoding from Python validation. Keep this instrumentation out of the normal query path.
