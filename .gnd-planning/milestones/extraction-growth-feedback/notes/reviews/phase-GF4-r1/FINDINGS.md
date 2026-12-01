# GF4 round 1 dispositions

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Missing-match reason lost the original index name | yes | blocking | fixed | 00291b4c | Reproduced the previously omitted LX4 temporal interop regression. The refusal now names the expected index while allowing digest-selected aliases. |
| F2 | No-change refusal omitted the requested operation report | yes | blocking | fixed | 00291b4c | Added the four-type regression. Policy decisions are shared with ordinary previews. The overall refusal records gate no-change. |
| F3 | Include-bearing root used a different path policy from load_model | yes | blocking | fixed | 00291b4c | Composed and reference roots are loaded through the existing path-aware loader and the retained authored digest must match. The LX1 suite checks ordinary relocated roots and the loader restriction. |
| F4 | Named bundle readers rejected a contained same-byte link | yes | hardening | fixed | 00291b4c | Reproduced on a contained applicability artifact. The named route resolves within the bundle and reads through bounded descriptors. Outside-bundle links remain outside the accepted boundary. |
| F5 | Unrelated directory or malformed record stopped digest lookup | yes | hardening | fixed | 00291b4c | Added both ordinary sibling cases to a valid bundle. Invalid records cannot supply a digest match. Read limits, ambiguity refusal and no-follow verification remain in force. |

The original affected selection missed the LX4 temporal case. Added it explicitly to the repair and integrated runs. The reviewer also observed two diagnostics on its base archive and its reviewed tree.
