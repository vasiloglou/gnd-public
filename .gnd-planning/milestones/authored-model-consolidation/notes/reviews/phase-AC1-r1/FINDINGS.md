# AC1 independent review disposition

Claude Opus requested changes. The reviewer verified all eleven named file digests, legal integer spellings and the citation-preserving YAML merge.

| ID | Class | Reproduction and disposition |
|---|---|---|
| F1 | Completeness | Reproduced in the code-only review clone. Both digest-pinned snapshots are included with the milestone change. The retained-origin suite passes 78 cases in the actual worktree. The unrelated source-to-theory broken link also fails on ec8bf7bc. |
| F2 | Hardening | Reproduced on ec8bf7bc and the AC1 tree. Ordinary model inventory accepts an empty span mapping, negative offsets and an extra locator key. The published U6/U7 validation contract applies to unattended mode. The reference now scopes the document guarantee accordingly. Stricter ordinary-model intake would change existing JSON behavior and is deferred to a separately scoped compatibility decision. |

The review covered the diff before this documentation clarification. No additional reviewer round ran.
