# Input boundaries and portable session evidence

The owner selected the light GND panel on November 28. Its plan review and the delegated execution decision are recorded in the [plan gate](../002-plan-gate.md).

Complete the outstanding reader policies in #302 and demonstrate which session evidence a caller can reproduce from the same experiment under two roots in #304. Closure requires per-reader decisions and reproducible evidence with a changed-input control.

## 0. Binding design rules

Bound the physical read before decode, retain first-crossing refusal order, and bind historical evidence to the format that produced it. Apply the [project rules](../../../../.codex/skills/process-phase/references/project.md) to each phase.

## 1. Scope, sources and authority

[#302](https://github.com/vasiloglou/gnd-public/issues/302), [#304](https://github.com/vasiloglou/gnd-public/issues/304) carry forward the [refactoring close](../../refactoring-followups/012-milestone-close.md) and [plan amendments](../../refactoring-followups/notes/refactoring-followups-plan.md#delegated-close-amendment--r4-2026-11-25). [F4’s intake inventory](../../refactoring-followups/notes/F4-intake-inventory.md) names readers and owners. [F5](../../refactoring-followups/007-phase-F5.md) established prompt portability for v6–v8. Its result covers the three prompt hashes and contract bytes. The owner requested planning on November 28. Plan and phase decisions below are proposed.

## 2. Proposed contract

Give external inputs explicit budgets and predictable caller errors. Use a versioned, host-independent candidate media policy for new portable evidence. Enumerate every persisted digest and its inputs before defining parity. Document inherently run-specific observations separately and seek a ruling for any exception.

## 3. Dependencies and homes

EP1 supplies the field inventory for EP3. EP2 can proceed independently after a reader is selected. EP3 tests the session consumer against the EP2 intake rulings it uses. Reuse infra.input_policy, infra.artifacts, exp.session_evidence and exp.session_replay.

## 4. Phase obligations and exit criteria

| Phase | Obligation and source | Deliverable and gate |
|---|---|---|
| EP1 | F4 MIME and F5 portable prompt residual | Characterize root and host dependence independently. Retain a field-by-field comparison and a changed-byte control. |
| EP2 | F4 intake inventory and #302 | Classify every external JSON/YAML entry, physical read, parser cap and validator refusal contract. Implement missing approved protections. Test byte, event, depth and alias limits where applicable, including competing failures. Distinguish packaged resources and standalone readers. Give each residual an owner and trigger. |
| EP3 | F4 candidate MIME and F5 evidence/replay | Implement the approved format, deterministic media fallback and complete evidence comparison. Exercise fresh runs and relocated replay for supported portable versions. Require the same portable identities for equivalent inputs and an observable refusal or identity change for altered inputs. |

First draft spec: [EP1](phase-EP1-spec.md).

## 5. Documentation and compatibility

EP2 owns reader budgets and public error behavior. EP3 owns the portable profile, replay instructions and legacy wire examples. Keep the historical absolute and portable-v1 interpretations readable.

## 6. Risks and controls

A normalizer can erase the defect. Compute independent expectations from input bytes, preserve unmodified wire records, and vary one factor per comparison. The frontmatter reader already has some limits. Measure both the whole document and its header.

## 7. Outside scope

Changing generated PyRel bytes, global validator replacement, live provider runs and rebuilding historical evidence.

## 8. Execution and review

After instrument selection, record the project plan review and owner gate against the reviewed revision. Each phase needs a spec gate, focused tests, independent diff review, refactoring review and phase record. Use the project guard selection and whole-repository Ruff for code changes. At close, reconcile each issue with the phase evidence and record review and owner disposition separately. A remaining criterion keeps its issue open.

## 9. Verification and closure

EP1 retains the comparison matrix and legacy controls. EP2 records each reader’s cap, exact-limit and one-over results, public exception and first failure. EP3 records all digest comparisons across roots, versions, host tables and one-byte mutations, plus legacy replay and terminal refusal. Use the existing refactoring input/session tests and each affected reader’s public tests under the default lane.

## 10. Decisions for the owner

Approve EP1’s comparison population first. EP2 needs owner decisions on budgets and per-validator compatibility. EP3 needs a version selector, deterministic MIME mapping and explicit treatment of runtime-only fields before changing wire bytes.

## Delegated plan amendment · 2026-11-28

The [light-panel report](plan-review-r1.md) covers the first revision. The following criteria govern execution.

- EP1 changes one factor at a time, including root, host MIME table, filename extension, contract bytes, candidate bytes and clock observations. The same external policy, executable and inputs serve both roots. Enumerate persisted file and field coordinates from raw records against an independently defined expected population. Preserve null and absent distinctly. A missing field must fail even when removed on both sides. Identify unexercised record branches.
- EP2 measures bytes acquired before decode, uses a bounded read or equivalent descriptor policy, and tests the exact cap, one over, and first competing refusal. Distinguish local public error messages from text retained in session evidence. Any exception needs a consumer, trigger and open disposition.
- EP3 distinguishes fresh input changes from altered retained evidence. The former changes identity, the latter requires refusal. Recheck historical absolute, historical portable-v1 and the new explicit profile at the same root, after relocation, after relabelling, and after tampering. Use the recorded contract and version to select semantics. Keep runtime observations authenticated at their actual measured values. Session wire bytes and generated PyRel files have separate producers.
- The catalog IDs in §3 refer to gnd.input_policy, gnd.artifacts, gnd.exp.session_records, gnd.exp.session_store and gnd.exp.session_replay. No module move is required.


## Close amendment · 2026-11-28

The [close panel](close-review-r1.md) identified a stale status header. The initial plan at f5777c384576feca4866363a14a3bd8f979e8c803b139e089755f6657e749bf8 said: “Draft for owner review, 2026-11-28. The plan review has not run because no panel was selected for these new milestones.” The [plan review](plan-review-r1.md) and [gate](../002-plan-gate.md) superseded that status. The reviewed close input was the subsequent amended plan at 5a1fe01d1db3e329c226c52bb9f972d3c56d65c262c29576588f226a41f7563d. The close record identifies the final wording and dispositions.
