# GR2 · Knowledge workflows and the goal router

Status — owner-decided (2026-12-01).

## Provenance

The approved goal-based-skills plan, particularly §§4, 6, 9 and 11, governs GR2. The legacy contract and prompt corpus from GR1 supply the comparison set. This specification requires a completed GR1 record before implementation.

## Obligations

| Plan source | Result | Verification |
|---|---|---|
| F1, F2 | Discover routes by source and outcome from descriptions | Present the affected labelled GR1 prompts without their answer key |
| F3, F5, GF5 | Act on shape and kind reports, review early or at the document limit and resume exactly once | Replay both early triggers, tenth-document boundary, pending and reviewed outcomes |
| F4, F7 | Distinguish standalone authored claims, growth samples and fixed-root extraction | Use an authored computed claim, a located sample and a held-out extraction with the verified header |
| F6 | Distinguish within-root review, independent roots, a union file and a published receipt | Check the operands, selected operation and allowed effects for each |
| §11 | Preserve existing callers and handoff boundaries during the staged migration | Compare old and canonical entries, including ambiguous and declined requests |

## Standing rules

Parse the existing ORM, report and population formats through their established readers. Keep checkpoint instructions in the ontology procedure and reference that procedure from redirects. Exercise an ambiguous input and both sides of each branch. This phase introduces agent procedures and test fixtures. It adds no runtime input reader, public CLI, new refusal order or untrusted scanning algorithm.

## Goal

A user can formalize one document, grow a shared ontology, populate a fixed model, or check a previously published merge from the catalog descriptions. The router asks for the missing distinction before performing any consequential action.

## Design

Add canonical skills gnd, gnd-formalize, gnd-ontology, gnd-populate and gnd-merge under src/gnd/skills. Preserve documented helper and schema paths. Reuse the existing authoring/review, unattended-growth, single-model consolidation, extraction, rendering, cross-model publication and receipt-tracing contracts. Keep each mode's normative procedure in one place. If its old entry still serves another mode, retain a working route to both destinations. The router names the working legacy entry for software and modeling operations until GR3 adds their canonical destinations.

Within ontology growth, the host records ordered input IDs and digests, checkpoint model digest, reviewed document count and pending decision. Use the approved ten-document default and existing early triggers. Pause after due work until a reviewed applied change or reviewed keep decision. Check the host evidence on resume. With held-out inputs disjoint from training, run the existing extraction and verification path against the frozen root. Report exact counts and an unavailable ratio for a zero denominator.

Populate supports forward extraction with the bound sidecar and reverse rendering with its manifest and doccheck. Merge supports preview, explicitly authorized publication, recovery and read-only tracing of selected premises. Formalize retains independent source comparison before any optional compression. Keep the legacy check-only operation callable without starting publication.

## Decisions

D1. Approve the five-entry scope and the staged router fallback. D2. Approve using the existing host evidence for checkpoint replay and CLI verification for held-out output. The owner approved both decisions on 2026-12-01 in response to the GR2 specification (o). The approved pre-decision bytes had SHA-256 5a7fbf115c1f033fdcf0cfe1004b6f72617b1c2530b5e4e6b6c038ec29b42946.

## Tests

Run affected package, routing, growth, extraction and merge tests plus the new replay cases. Expect pytest exit 0. Require an exact destination and permitted operation for each in-scope labelled prompt on both supported hosts, recording responses separately from static catalog checks. Compare a default checkpoint, both early triggers, pending review, a declined apply, a reviewed keep, and repeated resume. A skipped checkpoint must surface as incomplete. Check mixed and empty held-out measurements and reject training/held-out overlap. Check both multi-root and single union-envelope input, and confirm receipt-only inspection leaves the destination unchanged. Inspect the installed catalogs again in GR4.

## Boundaries and size

GR3 owns the remaining canonical skills, GR4 verifies upgrades, and GR5 owns the public site migration. Estimate five compact discovery entries, focused edits to shared references, and roughly 150–300 lines of fixture and replay checks. Track actual changes in the phase record.

## Approval instrument

The owner gates this prose specification after GR1 close. Plan review opinions apply to the earlier plan bytes.
