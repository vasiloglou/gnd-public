---
milestone: trace-tool-integration
station: follow-up
scope: export-pyrel-follow-up
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q --tb=short tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py"
    exit: 0
    output: "301 passed in 35.91s"
  - command: "uv run pytest -q --tb=short tests/test_exp_session_e2e.py"
    exit: 0
    output: "44 passed in 35.91s"
  - command: "uv run pytest -q --tb=short tests/test_release_docs.py tests/test_disclosure_docs.py tests/test_documentation_tutorials.py -k \"trace-compatibility or not learning_path\""
    exit: 0
    output: "99 passed, 21 deselected in 35.92s"
  - command: "uv run --group docs zensical build --strict && uv run python tools/check_docs.py site"
    exit: 0
    output: "22059 local links/assets/anchors checked"
  - command: "uv run python scripts/test_affected.py --base 524e35ca"
    exit: 0
    output: "334 passed in 35.68s"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. None names a file changed here."
  - command: "uv run python .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py"
    exit: 0
    output: "96 samples match the table"
evidence:
  - path: .gnd-planning/milestones/trace-tool-integration/005-milestone-close.md
    sha256: 37d2ff49c639507ec6d62c3cdafdc3e0500c3b9e12a01a16719a3eb0b109062f
  - path: .gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md
    sha256: b90040028eb60905f4a1996cabf3c0e0b20110505fd6592e10175272f517a4c0
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py
    sha256: 1b0636efb25bdc27f73ae00888b7cf3d5facbc9fc57aa1bc49212857b2c0e1f7
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json
    sha256: e419b4455cbe7cf5648092709ed39b680aef8e0e982e9e7b5f92eca4582094fe
  - path: tests/fixtures/trace-compatibility/consumers.json
    sha256: d8b538a2b0cfff98129500c04835281ba5bf75b3f8f8097aae7811fb0e5ecabe
  - path: tests/fixtures/trace-compatibility/v1/pending.json
    sha256: 45278291dd2177001cfe8aea62f9f9cf000f4831202afd3951f2bfe9d817b371
  - path: tests/test_trace_tool_compatibility.py
    sha256: 0428b67d21a7cc84ea8780e971f00bd5b0c0570982479c1511377867b2cf22aa
  - path: docs/reference/trace-compatibility.md
    sha256: 276df382542651eb43e953d371fc4240905190bcfb89261ef19d4f0e194d43fb
---

# Claim

The compatibility rows, samples, contract and guide describe `gnd export pyrel` after the fix for issue 489 (6ef2673b), on the integration branch at 524e35ca. The gates below exited 0, except `ruff` on the 116 known findings.

The [close record](005-milestone-close.md) stays as it was. It cites the earlier bytes of these files, which are at be8362c5.

| Before | After |
|---|---|
| Rows `export-pyrel` A and B: exit 0, program written | Exit 3 with the loader's message, no file |
| The exported program carries and admits an unknown rule | The export refuses. A program with the rule written into its embedded model, as an older export would hold it, still admits it |
| Gap G1 pending | Closed for the export and removed from `pending.json`. The `export-pyrel` refusal of real trace rules is still owed |
| Guide: "One command to watch" | Guide: what to do with programs exported by GND 0.7.8 or earlier |

No other row changed. The guide also credits the Soteria paper and code, at the owner's request.

## Gate output (verbatim)

    $ uv run pytest -q --tb=short tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py
    301 passed in 35.91s
    exit 0

    $ uv run pytest -q --tb=short tests/test_exp_session_e2e.py
    44 passed in 35.91s
    exit 0

    $ uv run pytest -q --tb=short tests/test_release_docs.py tests/test_disclosure_docs.py tests/test_documentation_tutorials.py -k "trace-compatibility or not learning_path"
    99 passed, 21 deselected in 35.92s
    exit 0

    $ uv run --group docs zensical build --strict && uv run python tools/check_docs.py site
    22059 local links/assets/anchors checked
    exit 0

    $ uv run python scripts/test_affected.py --base 524e35ca
    334 passed in 35.68s
    exit 0

    $ uv run ruff check
    Found 116 errors. None names a file changed here.
    exit 1

    $ uv run python .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py
    96 samples match the table
    exit 0

## Boundary -- what this result did NOT establish

- No reviewer has read this change.
- The other tutorial pages and the guard list were not rerun here, apart from the disclosure page check and the link guard. No source changed in this follow-up.
- The older program was made by editing a new one. No program written by 0.7.8 was kept or run, and PyRel was not run.
- The released 0.7.8 still has the defect. The guide says so.

## Open questions

- Should an exported program refuse unknown keys itself? Nobody owns this. The guide tells users to export again.

## Refactoring review

None needed: expectations, one test and prose changed.
