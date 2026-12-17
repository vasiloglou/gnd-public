# Round six findings

**Keep the milestone open.** Four of six reviewers returned schema-valid opinions. Codex approved the limited measurement claims. Qwen, Gemini and GLM requested revision. GND retained three of GLM’s four declared concerns and dropped the fourth as invalid JSON. All nine retained concerns were anchored. The [scope](scope.md), [report](PANEL-REVIEW.md) and [synthesis](synthesis.json) bind this decision to one run. Claude and Kimi exited unsuccessfully and contribute no opinions.

## Blocking findings

**F1 · Recursive work and cell bounds.** Confirmed on beast-3. Gemini identified that a derived edge has a base entry even when its asserted rows are empty. A four-edge chain copied through a lower stratum had a recursive estimate of zero. PyRel and Python both returned ten rows. The compiler admitted a 50-edge copy with total work 50. The asserted-edge formula charges 130,050 for the same chain, above 100,000. See the [reproduction](follow-up.md). Restrict recursive inputs to proven asserted edges or derive conservative lower-stratum bounds. Cover semiderived inputs separately. Require regression tests before another close decision.

**F2 · Runtime and qualification.** Qwen, Gemini and GLM raised the original pin, rule matrix or both. The reviewed plan still named PyRel 1.30.1 and DuckDB 1.5.5. The measured private pair was 2.5.0 and 1.5.6. An experiment with that pair cannot establish the old pair’s qualification. Record the runtime decision before closure. The [matrix](follow-up.md) identifies completed rule combinations and known omissions.

**F3 · Five timing omissions.** GLM identified missing names in the panel packet. The raw ledgers already retain those names and preflight reasons. The post-panel audit verifies the same five exclusions and 15 measured heads at both scales. The results apply only to the latter. Include that breakdown in the next packet.

## Hardening and completeness

**F4 · Integer ranges.** Reproduced Gemini’s inverted intervals in both arithmetic directions. The joins were empty and both implementations returned empty typed relations. No wrong output was observed. Represent the empty intersection explicitly or refuse before downstream arithmetic.

**F5 · Compatibility probe.** GLM asked about the installation boundary. The separate 8.86-second compatibility exercise precedes request timing. Distribution checks in the installed worker are charged. The [timing audit](follow-up.md) excludes cold installation from the supported claim.

**F6 · Format dispatch.** Confirmed Gemini’s finding. The optimized reader handles lowercase .json. The general reader handled .JSON and .Json, producing the same enabled row on a control. Upstream intake and both readers refused duplicate keys and nonfinite numbers. No sub-five-second claim for untagged or YAML inputs.

**F7 · Lint.** Confirmed Qwen’s evidence gap. The audit includes the decision and exact baseline digests. The exception is limited to byte-identical output.

The milestone owner retains the repair and runtime decisions. Public registration and integrated testing remain under #443. This review applies only to the reviewed bytes.
