# Phase 6 · Gemini repair review

[Brief](brief.json), [patch](diff.json), [response](review.md). The reviewer
inspected all 3872 lines of
`cd1c285184badfa16531f7589d1dcc1857f1a60d21b5ced90182b8ea1cc7a15b`.
It confirmed the earlier repairs, the native decisions, typed membership,
multiplicity, historical attachments and budgets. No execution.

1. Reproduced. Invalid selected key structures could exit 0 on empty
   data or 1 on missing coverage. Resolve the required neighbor types
   and reject cycles before row-dependent evaluation. Both now exit 3.
2. Not reproduced. The real needs reader already rejects an empty list
   with exit 3. No change to the contract for a hypothetical parser.
3. Reproduced stale attribution using a simulated equal metadata stamp.
   An exact root-byte recheck now detects the changed input, exiting 74.
   Edits reverted entirely between reads cannot be excluded.

One seat, five then three findings. One blocker and one hardening repair
in round two. Lazy neighbor resolution, the empty basis check and stamp
logic predated the preceding repair (0/3 caused by it). Review budget
reached. Final patch
`c653635133cfcb1b37eea475d51a62020952c0f1958f2956b4e97b1145fc622c`
has focused controls and local verification after review.
