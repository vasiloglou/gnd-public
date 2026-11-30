# EP3 · Portable candidate evidence

## Provenance and obligations

The accepted EP plan and its light-panel amendment, the EP1 matrix and #304 require a named contract format that binds candidate classification during production, patching and replay. EP2 owns input acquisition. The retained absolute-v1 and portable-v1 fixtures are the controls. EP1 found that a host MIME change alters 59, 57 and 57 coordinates for versions 6, 7 and 8. The same-root and cross-root trials use a single adapter policy.

## Decisions and contract

1. For contract versions 6 through 8, the explicit value portable-v2 of prompt_format selects the portable prompt locator and a fixed candidate media table. Existing values and the omitted default preserve their historical locator and host table. The selector is included in the existing contract digest in launch, evaluation and terminal evidence. A new wire field in every leaf would duplicate that binding.
2. Use the last lowercased POSIX suffix. The table covers JSON, YAML/YML, plain text, Markdown, CSV, TSV and Python source. All other names use application/octet-stream. The bytes independently select UTF-8 or null exactly as before. The constant table is part of the v2 contract.
3. Bind classification to the validated contract in publication, base-candidate hashing, immutable snapshot validation, close and replay. A direct historical collector call uses the historical classifier. The operation must support different formats in concurrent sessions.
4. Authenticate actual clock observations. Fixed-clock comparison with all other inputs identical requires byte-identical raw trees across root and host. Changing a clock or input byte is a distinct trial and must change authenticated evidence. A retained mutation or substituted contract fails validation.

## Verification

Compare fresh sessions using every EP1 file and typed coordinate for versions 6, 7 and 8. Run under two roots and two contradictory MIME registries. Exercise upper-case and unknown suffixes and non-UTF-8 content. Verify both historical formats retain their behavior. Copy completed fixture evidence to a new root and run the actual read-only reconstruction/close route, including the historical root-dependent prompt case. A new-format contract relabel or retained-byte mutation must fail, and normal resume of a terminal run must refuse. Verify v1–5 reject the new selector. Use ordinary focused consumer tests, the project guard files, whole-project Ruff and one independent Claude Code review.

## Implementation and scope

Use the existing contract parser, candidate tree walker, SessionStore, patch application and replay verifier. Preserve default callers, worker timings, exact historical bytes and callable identities. Document the public selector and per-extension rules in the dev-session skill. No external session provider or generated PyRel revision is needed. Estimated runtime change 55–130 lines plus public tests and successor evidence for intentional reader changes.
