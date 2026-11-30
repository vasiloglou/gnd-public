# Nomination evidence controls

The expected outcomes in [expectations.json](expectations.json) were frozen against plan `abc6dff3` before implementing its revised evidence rules. [model.json](model.json) has two different bindings sharing one physical span in [source.txt](source.txt). The first citation in [nominations.json](nominations.json) relates to Firing through the fact’s cycle role. The other fact, trains, has only an Operator role.

`gnd validate model.json` exited 0. On the pre-gate CC1 working copy, `gnd consolidate candidates model.json --nominations nominations.json --document source.txt` returned 64 (expected 0). Replacing that first citation with a declaration-only citation to trains and omitting the document returned 0 (expected 3). These are pre-implementation observations.

The adjacent [single-model controls](../compatibility.json) come from `tests/test_consolidation_loop.py::workspace` on the integration baseline `bee0334e57ee2210c82d4cc86feeaa19e3d63891`. They retain the public finder report, stdout and stderr digests on complete and zero-item scans, Python report, growth-view digest and driver leave/retry identities. The three baseline suites (source-to-theory examples, consolidation candidates and consolidation loop) returned `82 passed in 13.86s`.
