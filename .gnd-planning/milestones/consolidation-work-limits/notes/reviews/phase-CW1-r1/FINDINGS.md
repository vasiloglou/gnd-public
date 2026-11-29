# CW1 findings

Claude Code approved the 22 named review inputs in d003c307.

| Finding | Reproduced | Class | Disposition |
|---|---|---|---|
| F1. Streaming a large report takes longer than constructing one large output string | Yes, the reviewer directly timed 108 MB of identical output | Hardening | Retain the bounded-memory emission selected at the plan gate. The JSON byte controls pass. Either strategy can leave an interrupted operating-system write incomplete. |
| F2. A cumulative partial report lacks prior journal charges | Yes, a scan following one completed decision can start with zero allowance | Completeness | Include the limits, completed charges and allowance available at scan start in partial decision-driver JSON. Stderr now identifies both the current scan and completed decisions. Tests verify the exact zero frontier, resumed decision and both budget reasons. |
