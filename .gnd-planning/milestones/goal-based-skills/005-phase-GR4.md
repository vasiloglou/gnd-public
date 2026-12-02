# GR4 · Distribution and backward compatibility

Built the historical wheels directly from v0.6.5 and 48a67056 and installed each into its own temporary environment. The v0.6.5 tag reports package version 0.6.0. The development baseline and the candidate report 0.6.7. The candidate wheel was installed outside the checkout. Its 33 skill names match both marketplace roots and its packaged skill bytes match the source tree.

The [upgrade matrix](evidence/GR4-upgrades/results.json) covers copy and symlink placement in both hosts. Run `python tools/check_skill_upgrade.py --legacy OLD_GND --candidate NEW_GND` to repeat a trial with independently installed executables. The focused package, marketplace, installer, profile and updater tests passed 180 cases. The wheel CLI validated and checked the v0.6.5 BookRec model and population. Eleven tests using the isolated installed runtime passed, including archived merge-receipt comparison, publication refusal, read-only tracing and source reconstruction. The phase did not apply updates to host reviewer installations.

The [review ledger](notes/reviews/phase-GR4-r1/FINDINGS.md) records six repairs and their verification.
