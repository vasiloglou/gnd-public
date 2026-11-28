All six files match the SHA-256 values in the brief. I changed nothing in the repository; the only file I wrote is my scratch plan file outside it.

**Answer to the question:** the selected read most likely to lose an input class when routed is the **ordered declared roles** read, `ft.get('roles') or []` (61 sites). `src/gnd/universe.py:19` (`_fact_type_roles(doc)`) is the clearest case: it reads a raw, unvalidated document and filters `isinstance(role, dict)`, so it expects malformed rows. The test never feeds it a roles value that is truthy but not a list, so a helper that drops those values still passes.

## Findings

**F1 — `tests/test_model_query_migration.py:61-66`**
- **What's wrong:** the ordered-roles controls only use a list, `{}`, `None` and `[]`. A mutant helper that returns the value only when it is a non-empty list, and otherwise a new `[]`, passes every control (I ran it).
- **Consequence:** the original passes tuples, dicts and strings through unchanged. The mutant turns all three into `[]`:
  - `{"roles": ({"role_name": "r"},)}` → original returns the tuple, mutant returns `[]`
  - `{"roles": {"r": {}}}` → original returns the dict, mutant returns `[]`
  - `{"roles": "ab"}` → original returns `"ab"`, mutant returns `[]`
- **Who is affected:** a route that coerces or type-checks would change what raw-document callers like `universe.py:19` see, and would turn a later crash on malformed input into silent emptiness. A helper that returns `list(roles)` would also break identity for tuples without being caught.
- **Reproduce:** run the test's own control loop against the mutant, then call both on the three inputs above.

**F2 — `tests/test_model_query_migration.py:85-86`**
- **What's wrong:** the fixture is `Z/1, A/2, Z/3`. The two Z rows are already ascending by content, so a sort keyed on canonical JSON content gives the same `[2, 1, 3]` as the stable sort by id.
- **Consequence:** the boundary text promises "stable tie order", and that is not pinned for `model_verbalization.py:690`. The note claims every listed wrong implementation changes a result; this one does not.
- **Reproduce:** reverse the fixture to `Z/3, A/2, Z/1`. The stable sort gives `[2, 3, 1]`; the content-sort mutant gives `[2, 1, 3]`.

## What I checked and found true
- **Counts:** the TSV has 351 rows over 287 distinct (path, owner, expression) keys. The candidates are 61 + 3 + 2 + 1 = 67. This matches `baseline.json` and the note.
- **Lookup precision:** every candidate row is selected by path, line, column and the unparsed expression, and owner is asserted. `inventory.py:182` asserts the per-row count.
- **IR fact map** (`correspondence.py:675`, `temporal_guarded.py:61`): the z/a/z fixture rejects first-wins, sorted keys and positional variants.
- **Required reference facts** (3 sites): the controls pin `KeyError('fact_types')`, identity and `None` passthrough.
- **Classifier near-misses:** reads with a different fallback (`or ()`, `or [{}]`), a different receiver (`constraint`, `(ft or {})`) or the infrastructure layer (`anchors.py:251`) are correctly left unrouted.
- **Matchers tried (standing check):**
  - `classify`'s literal `expr == "declaration['fact_types']"` and the `ROLE_VARIABLES` receiver-name test. These are AST-based, not regex, but they are name-literal: a reference read spelled `ref['fact_types']` would be retained, not lost. I did not run this one; it is style, not a finding.
  - The ordered-roles predicate, run with tuple, dict and str inputs (F1).
  - The verbalization sort, run with the reversed duplicate fixture (F2).

## What I could not check
- Whether validated models can actually carry non-list roles at the checking/lanes sites. I only read 6 of the 61 sites.
- I did not run the pytest file or rerun `inventory.py`, because the brief limits me to two small probes.

VERDICT: CHANGES_REQUESTED
