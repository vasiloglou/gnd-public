# 020 -- push ruling (owner, 2026-12-14)

Owner ruling, given in chat on 2026-12-14. Asked whether to push, the owner
chose "Scan, then push". Told that pushing the whole branch would make this
milestone's specs, reviews and evidence public, the owner chose "Code only".

This ruling replaces, for this one push only, the standing rule "Local branch
only. Never push". The standing ruling that specs, reviews and evidence stay
private is unchanged.

## What is pushed

- Branch `ontology-from-questions-code`, built from `origin/main` (85316da0).
  It is one commit holding this branch's product, test and fixture changes,
  with nothing under `.gnd-planning/`.
- This branch, `ontology-from-questions`, stays local and is not pushed.
- No pull request is opened. Merge, publication and certification still each
  need their own owner request.

## Scan before the push

- All 33 commits on this branch since `origin/main`, every added line and every
  commit message, were checked against the tickers, filing accession numbers
  and question ids taken from the private project, the project's name and URN
  prefix, home paths, the owner's addresses and secret patterns. There were no
  hits. A false positive on a one-letter ticker was set aside.
- An 8-word overlap check against the private ontology and requirement text
  found only generic modelling vocabulary.
- The code-only diff was scanned again in the same way, with no hits.

## Changes needed to rebase onto main

`origin/main` had moved 107 commits past this branch's base. There were three
conflicts:

- `dev/components/COMPONENTS.md` and `dev/components/graph.md`: generated. They
  were regenerated with the component index writer, which adds
  `check.needs_round_trip` to main's newer lists.
- `tests/support/pyrel_application_successors.py`: main had added the
  `souffle_integer` successor. This milestone's successor inventory now
  follows it in the chain and was regenerated against it. It still has the
  same 181 added rows and none removed, and its reason is unchanged.
