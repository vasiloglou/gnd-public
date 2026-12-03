# NI4 · Worked example and author guidance

Draft dependent on NI3 closure. The approved plan, the issue addendum, the NI1 source inventory and NI3's record contract supply the requirements. This phase changes example files, author documentation and tests. It does not change the format.

## Deliverables

Ship a small four-file example under examples/layered-vocabularies. The paper, cluster, area and general vocabulary each contribute named declarations. The general vocabulary owns a binary citation fact. The area can remain a v5 authoring file with its original standalone-vocabulary pin. The two higher layers use v6. A paper can mention an inherited concept directly. The example must validate and flatten with the installed CLI from a scratch directory. It must be possible to identify which layer authored each example declaration by reading the sidecar.

The walk-through shows two paper roots consuming a common subtree in one directory and a paper in a disjoint directory using a byte-identical copy. Show the root-relative and declaring-file-relative paths. Use a concrete edit to the general vocabulary, show the stale-pin refusal, update the pins from the leaf outward and validate again. Preserve the original files in this demonstration by working in a fresh temporary directory. Show that importing the flattened projection refuses when it contains a forbidden section. Bind the authored layer and its descendants instead. Explain the supported use of an unattended root and the restriction on importing unattended work. Link to the normative representation reference, the CLI guide and the ordinary evolution guidance.

## Exit checks

The independent expected outcomes are in evidence/NI4/expected.json. Compare the CLI statuses and the v6 record fields with those outcomes. Run the documented commands from a clean temporary copy. Keep the original input files byte-identical. The demonstration should require only the installed GND command and a Python standard library. Verify the linked guidance exists. Run affected tests, the structural guards and the milestone Ruff gate. Use the selected Claude Code phase review, one round with up to one confirmation for a material repair. Milestone closure uses a separate full panel and measured evidence from all four phases.
