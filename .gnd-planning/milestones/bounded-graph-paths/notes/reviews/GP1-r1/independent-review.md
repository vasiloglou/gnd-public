I found one real problem: `count_simple_paths` refuses bad input in a different order than the spec sets. The count, scalar identity, deterministic witness and work budget all held on every check I ran. Every file in the brief matched its SHA-256, and HEAD is `82ff9e4b5fea`.

## 1. Findings

**F1: a duplicate edge ID is refused before a later malformed edge, a bad scalar or a bad `terminal_edges` collection.** (`src/gnd/graphs.py:112-128`)
- **What is wrong:** spec revision 2 sets the refusal order as "invalid collection/edge shape or identity next, duplicates before counting". The code checks each row's shape, its scalars and duplicate IDs together, one row at a time. It also doesn't check that `terminal_edges` is a collection until every ordinary edge has been read.
- **Consequence:** a caller gets `duplicate-edge-id` for input whose shape or identity is also invalid, so the error doesn't name the higher-priority problem. Run with `.venv/bin/python -I`:
  - `count_simple_paths([("a",1,2),("a",1,2)], 1, 2, terminal_edges="x")` gives `duplicate-edge-id`; it should give `invalid-edge-collection`.
  - `count_simple_paths([("a",1,2),("a",1,2),("b",1)], 1, 2)` gives `duplicate-edge-id`; it should give `invalid-edge`.
  - `count_simple_paths([("a",1,2),("a",1,2),("b",1,float("nan"))], 1, 2)` gives `duplicate-edge-id`; it should give `invalid-scalar`.
- **Fix:** check both collections and every row's shape and scalars first, then look for duplicates. No test pins this ordering today. If the owner reads the spec's order as advisory, this drops to a documentation clarification.

**F2 (style, no consequence on native input): `graph_scalar` accepts `str` subclasses.** (`src/gnd/graphs.py:94`)
- It uses `isinstance(value, str)`, while `bool`, `int` and `float` use exact type checks.
- A subclass that overrides `__lt__` reverses the witness order: with IDs `S("a")` and `S("b")`, the result is `['b']`.
- The docstring promises "a native scalar", so `type(value) is str` would make the code match it.

## 2. What I checked and found true

- **Brute-force oracle:** I wrote my own model of the spec independently and ran 3,000 random small directed graphs through both. The graphs had cycles, parallel edges, self-loops and terminal edges, with mixed bool, int, float, large-int, text and non-ASCII IDs. Nodes included `0` and `False`, which are distinct. Hop limits ran from 0 to 6, and edge order was shuffled each time. In every case the count, the witness and `work_used` matched exactly. One unit less of work always gave `indeterminate` with a null count and a null witness.
- **Witness:** it is the shortest path, then the lexicographically smallest under the order Boolean, then number, then text. It is the same however the input is ordered: I tried a `set` of edges, a reversed list and a generator. Text orders by Unicode code point: `'Z' < '\uffff' < '\U00010000'`.
- **Scalar identity:**
  - Numbers compare by exact value: `2**53+1` and `float(2**53)` are two different IDs.
  - `2**53` and `2**53` as a float are refused as duplicates, and so are `0` and `-0.0`.
  - `True` and `1` are different nodes and different IDs.
  - Lone surrogates, NaN, `2**4096` and strings over 4,096 characters are refused with `invalid-scalar`.
- **Hops:** `max_hops` counts the terminal edge. A terminal self-loop when source equals target counts once at one hop. A 64-edge chain gives exact count 1 with work 64, and a target 65 edges away gives 0. Zero hops gives exact 0 with work 0. The traversal never holds more than `max_hops` frames.
- **Limits:**
  - 16,384 edges are accepted and 16,385 are refused with `edge-input-limit`; terminal edges count toward the total.
  - About 17 MB of ID payload is refused.
  - A bad limit is refused before a bad source.
- **Code fitted to its examples:** the change adds no regular expression, string split or slice over structured text. The one new matcher is `graph_scalar`, which I tried with the inputs above, including non-ASCII text, astral characters, surrogates, large integers, `-0.0` and a `str` subclass. Only the subclass case went wrong (F2). A new local helper is justified, because `graphs.py` must import nothing from `gnd`.
- **Docs:** the contract added to `docs/reference/python-api.md` matches the behavior.
- **Tests:** `tests/test_bounded_graph_paths_phase1.py` passes (5 tests). Its brute-force oracle is a real independent check.

## 3. What I couldn't check

- I didn't re-run `tests/test_derivation_rule.py` or the dynamic-reader successor gate. I took `focused.txt` (152 passed) as the recorded result and didn't reproduce it.
- I didn't measure performance beyond the 45-second limit per check, and I ran no attack simulations, as the brief asked.

VERDICT: CHANGES_REQUESTED
