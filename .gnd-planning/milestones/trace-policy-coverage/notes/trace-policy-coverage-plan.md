# Policy coverage and replay cases

Approved with three amendments · December 21, 2026 · [Milestone 19](https://github.com/vasiloglou/gnd-public/milestone/19) · [First phase](phase-1-spec.md). The owner accepted the four-reviewer advisory panel for the plan gate. Phase specs require separate approval. Amended December 23, 2026 under the owner's delegation (`auto=true`): documentation is required for close, and the published and registered rule counts are mapped. [Ruling](../002-plan-gate.md).

Measure how much of the Airline policy GND can express today. Classify 98 benchmark rules and label replay cases independently. Completion requires evidence for each criterion below or an explicit owner disposition of a conditional stop, followed by separate close review and ruling.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks where applicable. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this proposal. Issue, suggested next steps and paper Appendix C.2. Use the [Airline policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md) at 63fa3b3. Gemini 4 Neon and Claude Fable 5.2 reviewed the research inputs independently. Their suggestions carry no ruling over these bytes.

## 2. Proposed contract

Produce two inventories with a many-to-many mapping. Give each printed formula a domain and ordinal, required observations, temporal shape, minimum existing encoding, loss and evidence. Give each normative clause its own source span, status, modality, provenance and coverage disposition. Record unsupported and unobservable cases separately. Count formulas once even when they have several tags. Count clauses independently.

The paper prints 24 Airline formulas. Soteria's code at 63fa3b3 registers 29 rules, and the archived experiments used those 29. [formula-rules.tsv](formula-rules.tsv) maps the two sets. Cite an archived result as evidence for a formula only through that map.

Use a cancellation pair with identical eligibility and final state. Change only the key of the earlier successful flown check. Also reverse the order, omit its result, change the itinerary and test a flown segment requiring transfer. Compare a fresh lookup after upgrading to business with the original booking. Appendix B.5.1 criticizes this workaround while C.2.1 rule 2 appears to admit the later cabin. Keep both interpretations visible until ruled on.

## 3. Dependencies and artifact homes

No predecessor. Reuse the [#425 Airline archive at 6ebb5a2d](https://github.com/vasiloglou/gnd-public/tree/6ebb5a2dbb60e19b0fefcbcb5a51850cbe72a04d/reports/airline-425-452) from [PR #456](https://github.com/vasiloglou/gnd-public/pull/456). Extract only policy references and case histories for labeling. Keep archived verdicts, diagnostic fields, suggestive case names and reported answers out of both readers’ inputs.

Baseline at c8223fcb. Reuse semantics.transitions in src/gnd/transition.py and measure.coverage in src/gnd/coverage.py. The existing walk checks intermediate states. A coverage report cannot establish that a later operation used a particular observation. Component ownership is advisory and unverified. Recheck the defining code before implementation. Keep phase evidence under this milestone and regression fixtures with their consuming tests.

## 4. Obligations and phase ownership

Each row implements the section 1 source through the contract in section 2. Phase numbers are local and sequential.

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Inventory and independent labels | Create notes/policy-map.md and a machine-readable case inventory. Freeze labels from the policy before running either checker. Record the second reader’s disagreements. | C1 · Reconcile 24 Airline, 33 Retail and 41 Toolathlon entries with the PDF. Every Airline clause has a disposition. Detect a duplicate ordinal and a missing span even when totals agree. Give each reader only the policy and neutral histories. Retain both independent labels, disagreements and unresolved cabin interpretations. Record the inventory SHA-256 before consulting either checker or archived verdicts. |
| 2 · Current GND baseline | Try all 24 Airline formulas with existing state facts and operations. Compare each supported encoding with positive and negative histories. Quantify observations or expressiveness still missing. | C2 · Verify the unchanged C1 digest before comparison. Run every §2 variant, including a successful check on the wrong reservation and the cabin-upgrade pair. For each, report expected and observed results or identify a specific gap. Publish replay inputs, exact commands, expected and actual verdicts, unresolved labels and a count by gap. Document when observation facts alone suffice. Pass only demonstrated gaps to the audit plan. Ship the §5 documentation and run its commands. |

## 5. Documentation and compatibility

The milestone cannot close without its public documentation. Phase 2 ships:

- a how-to guide on encoding tool-call policies in GND, with a packaged example whose commands run under the tutorial test;
- the list of Airline clauses GND cannot check, with the reason for each, on that page or one it links to;
- reference updates wherever phase 2 finds the current text wrong or silent.

Page homes and checks follow [documentation.md](../../../../docs/development/documentation.md). The coordinating session owns the shared docs navigation and the [series roadmap](../../../PROJECT.md#trace-policies-and-runtime-enforcement--december-13-2026); the close record lists the entries it needs. Verify generated discovery links and packaged examples if touched.

## 6. Risks and controls

Keep ambiguous labels out of accuracy denominators and report their count. Record a decision or retain both branches. This is framework work. A census of experiment claims cannot establish runtime behavior. Use observations at the actual boundary.

## 7. Exclusions

Grammar changes, live agents, runtime enforcement, the Lean proof in #452 and benchmark claims.

## 8. Execution and approval

Approvals for this milestone are delegated (`auto=true`, December 23, 2026). Pushing, pull requests, merging, publication and certification are not. The close uses the maintained panel at its light setting. Each phase requires a separate spec ruling, private token capture and completed-run check, focused tests, independent diff review with an unseen legal input, refactoring review and a record. Use a topic branch and PR. Publication, certification and merge remain separate decisions.

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies against its section 4 criterion. Run `uv run python -m pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py` for existing consumers plus `uv run python scripts/test_affected.py`. These regressions alone cannot demonstrate new behavior. Pin new test selectors and budgets at the relevant spec gate. Close requires the whole evidence table, residual owners and a question sweep.

The local baseline below binds the existing GND coverage inputs. Phase 1 inventories policy evidence without changing an executable decision. No other milestone is required.

dvt-prerequisites {"version":1,"outcome":"Inventory independently labeled Airline histories for replay with existing GND consumers","input":{"revision":"904750a7b7f37c469f4251eed79c14c57eb4893c","path":"tests/fixtures/coverage/mixed/inputs","sha256":"04ae94fec3cbfe2852a8aba6226f69e6ed7a1986bf9fa3fd8e0415993b7ef76c"},"command":"uv run python -m pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py","edges":[],"adoption":{"mode":"incremental","decisions":[],"consumer":"measure.coverage and semantics.transitions (unchanged)","application":"none"}}

dvt-close {"phases":["phase-1","phase-2"],"questions":["Should cancellation eligibility use original or current cabin after an upgrade?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Owner decision pending

Should cancellation eligibility use original or current cabin after an upgrade? Record the answer before relying on it. No open question or authority transfers from another milestone.
