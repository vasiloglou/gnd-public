# NI3 acceptance inputs

Use the unchanged four-file NI2 corpus. The expected record fields come from reading the authored JSON and hashing each file. Run `python check_record.py RECORD FLAT_MODEL` after flattening the paper. The check independently verifies the file hashes, edge identity arrays and all three attachment owners.

For replay, move the vocabulary and area into a child directory before capture and update each authored relative path and digest. Remove the child directory only in a temporary test copy. The complete saved closure must reopen successfully. Dropping one edge or replacing one edge's bytes must refuse. Repeat with sibling branches that reuse an edge id. Distinct complete paths must select distinct captures.

For live binding, append JSON whitespace to a vocabulary in the temporary copy. The outer paper stays unchanged. Validation and publishing consumers must refuse the stale pin. Update hashes from the innermost layer outward and repeat. Hashes change along the edited chain, the flattened declarations remain the same, and their addresses stay stable. A separate unedited sibling retains its raw hash.

For a v5 control use the existing NI1 pinned wire test. The expected bytes of its flat model and sidecar predate NI2.
