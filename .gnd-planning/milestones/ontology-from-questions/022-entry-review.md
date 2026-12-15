---
milestone: ontology-from-questions
station: entry-review
scope: entry-U3-needs-r3
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py --tb=short"
    exit: 0
  - command: "uv run ruff check src/gnd/needs.py tests/test_oq2a_needs_check.py"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/entry-U3-needs-r3/review.md
    sha256: aea8938c3de66c0d0745fb6acac26e440498c7663045122140502a927be82869
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/entry-U3-needs-r3/FINDINGS.md
    sha256: 4bd70331c57bbf2a94e55373a0ed9cf24b9483a1ee374bf5fc7147779e70fb98
  - path: src/gnd/needs.py
    sha256: 46eeaad6785c433a6a8108f6f9368979c7a8dd5d4f7b003005323e9df854a379
  - path: tests/test_oq2a_needs_check.py
    sha256: 1ff152b275aaea78e2ce0bdcae505f7bfc01fdf9aeb4b660d6727c5beb94c252
  - path: src/gnd/skills/gnd-orm-core/references/needs-format.md
    sha256: 43410dfecb46a4676deeeb819fbb79d6e3f58268309a711b41b7a1b3cd70df99
---

# Entry review before unit U3: the needs module, third round

## Claim

One Codex round read the needs module as it stood after the second review
(amendment 5, E4). It asked for changes and gave 24 findings: 17 about the
product, 7 about tests. Twelve product findings were blocking and are fixed,
each with a test that failed first. Five product findings and six test
findings are deferred with a named question. One test finding is met in
part. The table is in `notes/reviews/entry-U3-needs-r3/FINDINGS.md`.

What changed in the check: a protected need is no longer anyone's neighbour;
made-up values are taken per object type; clauses fit together by
unification and share the need's parameters and entity parts; each clause of
several must return a row of its own; a part an aggregate fills stays
computed; a neighbour that alethic uniqueness rules out is not judged;
reference fitting and head-type inference no longer read the order or
spelling of what the binding writes; the reader and the population read
refuse what they cannot take instead of raising. The reference page says so.

## Gate output (verbatim)

```
$ uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py --tb=short
160 passed
$ uv run ruff check src/gnd/needs.py tests/test_oq2a_needs_check.py
All checks passed!
```

On the reviewed bytes the new tests gave `19 failed, 5 passed` (the head-type
test's first model was invalid and was corrected; on the reviewed bytes it
then gives exit 1 in two clause orders and exit 3 in four).

## Boundary

- The repaired bytes have had no review. No fourth round over this module
  unless the owner asks.
- Deferred findings stand on the reviewer's reproduction; they were not
  reproduced here.
- The guard list was not run for this round on its own. The working tree
  already holds unit U3's changes; the list runs once with U3's gates and
  covers both.
- The two gates of unit U2 (grown: ledger outcomes; repaired: 15 passes) are
  among the tests above and still hold.

## Open questions

- E-Q1: order-dependence of the neighbour join where a fact type repeats, and
  the different treatment of an inline literal and a binding constant
  (findings 6 and 7). Owner: the final close, or a follow-up.
- E-Q2: unfolding of derived fact types loses equal head positions and can
  capture a caller's variable named like an internal one (finding 14).
- E-Q3: made-up values for Rational, Float, Number and Duration (finding 16;
  was U2-Q4). Until then such a need is `unchecked`.
- E-Q4: explicitly tagged YAML strings are refused (finding 17).
- E-Q5: seven tests that accept more than they should (findings 18 to 24).
- R2-Q3 stays the owner's: keep the made-up-instance method or replace it.
  This round is further evidence for that question: three rounds have each
  found wrong results in it.
