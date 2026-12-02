No remaining defect blocks phase close. I found three small issues, none of them blocking, plus two that predate this change. All 13 SHA-256 hashes the brief lists match, so I read the bytes it names.

I made no edits to the repository. Two side effects: running `uv run` created `.venv`, which git ignores, and my probe scripts and scratch copies are in `/private/tmp/gf4probe-scripts` and `/private/tmp/gf4probe-work`, outside the repo.

## 1. Findings

- **F1 (non-blocking), `src/gnd/extract/service.py:78` and `:84`.** When verify picks the bundle index by model digest, some unrelated files named `*.artifacts.json` still stop it:
  - a symlink, including a dangling one;
  - a symlink pointing to a directory (e.g. `bundle/dirlink.artifacts.json -> d`), which the new "skip directories" check does not catch;
  - a FIFO;
  - a file over 1 MiB.

  In each case a valid bundle fails `gnd verify` with exit 3, e.g. "index is not verifiable (artifact dirlink.artifacts.json is a symlink)". To reproduce: run `gnd extract`, add the file, run `gnd verify`. It fails safely, and refusing symlinks and oversized files matches the spec's limits. Only the symlink-to-directory case goes against what the change says it does.

- **F2 (non-blocking), `service.py:96`.** If the model is edited in place after extraction, `bundle/model.artifacts.json` still exists but records a different digest. The error then says "no extraction bundle index matches the root model sha256 (expected model.artifacts.json or a digest-matching alias)", which reads as if the file were missing. The old message giving the recorded and actual digests is gone. Exit 3 is still correct.

- **F3 (docs only), `evolution-contract.md:439`.** This line still says every other gate marks each operation `unassessed`. The no-change refusal now reports `admitted` or `refused-by-policy` per operation, and `no-change` is not listed as a possible gate in the refusal report.

- **F4 (predates this change).**
  - At `service.py:185`, the named bundle route accepts a symlink to a file inside the bundle only when the model has no includes. Include-bearing bundles still refuse such links, exactly as before GF4 (commit `275ed6b8`), so this is not a regression.
  - `narrow_proposal` raises `EvolutionError: add target … already exists` when given a no-change report from a policy-refused delete followed by a re-add. It does the same on previews that are written today.

## 2. Checked and found true

- **Tests:** all 308 tests in the three changed test files pass.
- **Refusal outcomes, including policy verdicts:** a no-change proposal run with `--operation-outcomes` writes a report with gate `no-change`, exit 3 and the original message. With `--policy additive`, a delete then re-add of the same fact type keeps both verdicts: `refused-by-policy fact_types.delete` and `admitted`. The repository's own report reader accepts the report.
- **Loader parity, include-bearing root:** absolute, relative, `./`, `sub/../` and `//` spellings verify at 0. A symlinked file, a symlinked parent directory and a copy in another directory are refused at 3, the same as the model loader.
- **Loader parity, reference-population root:** a renamed copy is accepted. A symlinked file, a copy in another directory and a tampered reference file are refused.
- **Unrelated malformed siblings:** a JSON array, a directory, duplicate keys, nesting 5,000 deep, `NaN` and non-UTF-8 bytes all leave verify at 0.
- **Missing index:** returns exit 3 with rule `extraction:binding-mismatch`.
- **Contained links on the named bundle route:** accepted for include-free bundles. Symlinks that escape the bundle are now refused, which is stricter than before and matches spec B3.
- **Standing check on pattern matching:**
  - `endswith(".artifacts.json")`, `removesuffix(".artifacts.json")` and `rel.endswith(".flat.orm.json")` each match a fixed file-name suffix, which is the right tool. I tried them with symlink, directory, FIFO and malformed-content sibling names; the only wrong result is F1.
  - The `model is None` branch is F4 and predates this change.

## 3. Not checked

- The full default test suite, lint, structure guards and regenerating the component index: not run.
- The fidelity command on bundles with symlinks: I only reached it through `_artifact_index_issue`, not the full CLI.

VERDICT: APPROVE
