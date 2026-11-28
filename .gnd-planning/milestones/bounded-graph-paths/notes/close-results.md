# Native graph results

On the bounded-graph-paths topic branch, the raw counter (82ff9e4b, review fix 630834d1) and public snapshot implementation (d02d48df) are exercised together by evidence/integrated/replay.py. From the repo root run the repository Python interpreter on that file. Python 3.14.3, GND 0.5.2. The replay compares every raw result field with gnd.api.graph_paths, checks coverage separately, reverses the physical row order, and checks the ordinary native derivation. The model SHA-256 is ff7789844b66f650074f90cfcdf8bea620a5094448df543a4dbfa7eb7f7bde9f and the population SHA-256 is 76bc8ccd084651f35322c592ca602f2f63cce6801c3c988e85a5af6b191ff91c. Both files are in tests/fixtures/bounded-graph. The issue text and original reproduction are pinned in evidence/issue-335.json.

| Case | Count | Example | Work |
|---|---:|---|---:|
| Diamond, 1 to 4, two hops | 2 | a,c | 4 |
| Same graph, at most one hop | 0 | none | 2 |
| Two hops but budget three | indeterminate | none | 3 |
| Terminal return to start | 2 | a,c,z | 6 |
| Absent target | 0 | none | 4 |
| Covered empty | 0 | none | 0 |
| Uncovered relation | indeterminate | none | unavailable |

The ordinary checker passes exactly one claimed reachability tuple for endpoints (1,4); the path operation counts the two different edge sequences. Mutating the recursive definition to add an aggregate still fails native validation with semantic:derivation-unstratified. The snapshot fixture adds a String ID role to distinguish parallel edge rows. Count identity is by ordinary vertex-simple prefix plus at most one final terminal step, including source-target self-loops. The independent edge-permutation oracle compares both counts and shortest sequences for 20 target/length combinations. The GP1 tests also check three mixed identifier domains, exact and one-short operation budgets, duplicate IDs across both relation kinds, maximum edge count, cumulative byte cap and bad inputs. GP2 validates matching model identity and content, compatible role types, omitted versus covered-empty data and opaque values.

GP1 focused command is pytest -q tests/test_bounded_graph_paths_phase1.py tests/test_derivation_rule.py; 154 passed after review. The GP1 shared checks passed 1025, two deselected. The GP2 focused selection (snapshot, GP1 and both public API suites) passed 43. Verbatim output is retained under evidence/GP1 and evidence/GP2. Tests select the repository's default marker expression, which omits optional external and slow gates. Under customer mode or model protection the API returns withheld with null coverage, count, work and example. A native graph result is not a derivation certificate. No external engine, release, merge or unbounded enumeration is claimed.

GP2 shared verification passed 881 tests, identified the missing public disclosure registry row and deselected two optional tests. After its repair the disclosure, documentation and graph selection passed all 78 tests. The final model-bound cycle, terminal self-loop, incompatible terminal type and breadth-wise independent oracle are checked in. The raw focused results and replay script remain available under evidence. Native inputs lacking coverage or with an opaque bound cell return no result even when a different known path exists.
