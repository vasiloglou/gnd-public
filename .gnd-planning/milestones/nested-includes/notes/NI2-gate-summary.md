# NI2 verification

The rooted validation command resolves the approved four-layer corpus. The staged tree gate is restricted to validation while downstream wire formats are adapted in NI3. The two schema copies agree. The single-layer v5 algorithm and wire controls remain in place.

## Measurements

Processes ran on macOS using the worktree's locked environment. Each measurement includes Python and CLI startup. The 30-second threshold was set before implementation. The wide shape visits 64 edges. The depth-eight shapes carry one or three 8 MiB child files.

```text
depth-eight-one-leaf 0.963 seconds, 151044096 bytes process peak RSS
depth-eight-three-leaves 1.177 seconds, 170213376 bytes process peak RSS
wide-64 1.558 seconds, 102334464 bytes process peak RSS
```

Re-run with the worktree Python and evidence/NI2/measure.py. The boundary tests separately check exact per-file and aggregate caps and their first excess.

## Independent review and refactoring

Claude Code reviewed the implementation at 3863df48 and the first repairs at 71e0a906. Both rounds requested changes. The ledgers in notes/reviews/phase-NI2-r1 and phase-NI2-r2 record the findings and dispositions. The final virtual-source and collision diagnostics repairs were subsequently exercised by focused tests. Neither reviewer issued an approval over those later bytes.

The resolver reuses the bounded reader, declaration parser, element walk and merge. It keeps the v5 entry path separate to preserve legacy refusal order. Source labels on byte buffers remain diagnostic. Real input files retain descriptor identity checks. The existing timing control now measures thread CPU time to exclude scheduling delays and keeps its original input sizes, thresholds and quadratic mutant. The final component index reported zero fixes and zero warnings.

## Gate history

An initial affected run failed the existing wall-clock ratio. Measuring the merge thread eliminated scheduler delay from that test. An early installer check launched a globally installed GND that differed from the checkout. Its idempotence regression passed with the branch console script on PATH. The broader affected selection exposed a schema inventory assertion still frozen at version 5. The assertion now pins versions 1 through 6 and continues to require byte-identical schema copies.

The whole-repository Ruff output has the exact 16 diagnostics accepted by the owner. The executable milestone gate compares a multiset of complete diagnostics with the SHA-256-pinned reference. A temporary extra finding caused exit 1 in a negative control.

The affected run returned `1253 passed, 4 deselected in 492.00s (0:08:12)`. The structural selector returned `889 passed, 2 deselected in 478.18s (0:07:58)`. The focused tree, v5 compatibility and schema tests returned `216 passed in 61.47s (0:01:01)`. The final tree-only suite including the collision-message regression returned `22 passed in 3.60s`. The milestone lint gate returned `16 findings, 0 outside the milestone baseline`.
