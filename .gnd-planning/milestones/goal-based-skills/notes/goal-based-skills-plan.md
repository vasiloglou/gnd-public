# Goal-based skills · issue 398

Revised after full panel round 1. Awaiting owner gate. The owner selected a full phased migration and compatibility until explicit retirement on 2026-12-01. Five of six reviewers completed the [advisory review](../evidence/plan-review-r1/PANEL-REVIEW.md) of the [original plan](../evidence/plan-review-r1/reviewed-plan.md). Their opinions apply to that revision.

## 0. Design rules

Use the project standing rules for total readers, bounded work, refusal order, shared policy, one normative home and measured behavior. Use parsed frontmatter, JSON manifests and rendered HTML for catalog and link checks. Exercise both sides of every split route.

## 1. Sources and scope

[Issue 398](https://github.com/vasiloglou/gnd-public/issues/398) reports F1–F12 against v0.6.5. Development baseline 48a6705606107cb9e826bff7dda1bd8209710087 ships 22 skill directories. Its marketplace page advertises 16 workflows. The extraction-growth-feedback milestone, especially GF5 and its close, already added a consolidation and extraction handoff. Preserve that guidance and its feedback paths. The issue's 87% held-out result motivates the workflow. A framework catalog needs routing and installed-artifact evidence; a domain experiment census measures a different outcome.

## 2. Product contract

The gnd skill routes by source and desired output. A focused request enters its selected operation directly. A request with insufficient context gets the shortest question distinguishing the destinations. Multi-step routes respect the existing handoff and authorization rules. Existing commands, exit bands, schemas, receipts, helper invocations and public deep links are compatibility inputs. Package the old skill names for at least the migration release and retain them until a separate owner retirement decision.

## 3. Dependencies and homes

GR1 freezes the old interface. GR2 and GR3 consume that baseline. GR4 verifies the combined package and GR5 verifies the installed catalog against the locally rendered public site. Use src/gnd/skills for public skill discovery, the existing install.skill_lifecycle component for placement and receipt checks, and the Zensical navigation for public pages. Keep release publication separately selectable.

## 4. Deliverables and ownership

| Phase | Sources | Required result |
|---|---|---|
| GR1 | All 22 entries, issue inventory, released helper and page surfaces | Legacy scenarios and inventory with one or more explicit destinations and expected effects per old entry. See the [first phase spec](phase-GR1-spec.md). |
| GR2 | F1–F7, GF5 | Add gnd, gnd-formalize, gnd-ontology, gnd-populate and gnd-merge. Separate author claims, located growth samples and verified fixed-model extraction. Make checkpoint review, held-out extraction, and receipt-based merge checking visible. |
| GR3 | F5, F7–F10, F12 | Add gnd-model, gnd-change, gnd-learn, gnd-build, gnd-experiment and gnd-review. Retain gnd-export and the reference library. Align model modes, provenance, schema import handoff, GSD adoption validation, session exits and review effort with their command contracts. Give shared process rules and reviewer profiles one home. |
| GR4 | F1, F6, F9, migration | Stage canonical and legacy names in both marketplace candidates and the wheel. Keep split entries context-sensitive. Move maintainer procedure to repository tooling, retaining old invocation guidance and compatible documented helper paths. Regenerate repository discovery links with the installer. |
| GR5 | F1–F12, especially F11 | Update public catalog, workflow guides, growth how-to, installation, marketplace, navigation, README and contributor references. Publish the old-to-new table, split examples and retirement policy. Check the built pages and anchors. |

## 5. Compatibility

Treat a focused legacy task as a contract about side effects. For example, conformance alone checks an existing project, receipt checking inspects a published merge, and the light panel selects its original effort/command. Keep old installed scripts executable and schemas consumable at their prior paths. Keep document URLs and anchors usable from existing bookmarks. Verify fresh install and upgrades from v0.6.5 and the current baseline in copy and symlink modes.

## 6. Risks and controls

A surviving directory can conceal a broken redirect or missing helper. Execute old invocations in an isolated installed tree. Check both legacy and canonical routes on the same inputs. Exercise checkpoint pause, resume and outstanding review. Count shared fact types over grown fact types and held-out rows in previously supported types over held-out rows, reporting numerator, denominator and an unavailable ratio for zero denominators. Keep held-out material out of growth. A scheduled checkpoint with no justified merge can finish with its reviewed disposition.

## 7. Scope limits

The deliverable is one migration-ready release candidate. Release tagging, package publication, merging, certification, changes to modeling semantics and skill retirement require separate decisions.

## 8. Execution and review

Use the repository plan panel with an explicitly selected instrument. Record the digest, findings, resolutions and owner ruling in 001-plan-gate.md. Each numbered phase follows process-phase with a concrete spec, owner gate, implementation, focused checks, independent diff review, refactoring review and phase record. Use a topic branch and PR. The milestone close requires its own panel and record.

## 9. Verification

| Phase | Evidence |
|---|---|
| GR1 | Test the captured inventory against the pinned tree. Detect a missing name, helper, route branch or page target in independent negative controls. |
| GR2 | Route representative prompts from descriptions alone. Grow across the default ten-document checkpoint, review earlier trigger and overdue cases, resume, populate an unseen document against the fixed root, then verify. Exercise receipt-only checking separately from publication. |
| GR3 | Test source-specific routing and effects for GSD adoption, schema import, conformance only, light/full review and bounded experiment outcomes. |
| GR4 | Build and install the candidate wheel outside the checkout. Check both manifests, both placement modes, doctor, repeat install, protected local edits and uninstall against real legacy layouts. |
| GR5 | Run the full default pytest suite and uv run --group docs zensical build --strict. Inspect built pages, old anchors, skill mappings, plugin descriptions and published examples. Keep measured discovery outcomes distinct from mechanically validated links. |

## 10. Decisions

The owner chose coordinated phased delivery and continued support pending explicit retirement. Default execution uses owner gates for each phase. Record the selected plan reviewer and the decisions over reviewed bytes in the plan gate.

## 11. Round 1 acceptance amendments

These gates govern the earlier phase outlines. GR1 freezes one labelled case per canonical outcome, old mode, earlier trigger and ambiguous split. Keep answers separate from the description-only evaluation input. With both old and new names installed, require the expected operation for every case on each supported host. Record host, input catalog, output and disposition. An ambiguous request gets one question distinguishing the remaining choices and causes zero writes. Exercise a full route where the owner declines apply or publication, then separately grants it. A partial phase keeps the old procedure available until all its destinations exist.

At the tenth completed document, or earlier on a documented trigger, the ontology host records the ordered document IDs, model digest, last reviewed count and pending disposition in its run evidence. A due checkpoint pauses additional growth. Attempting to pass it records incomplete status. A reviewed apply or reviewed decision to keep all candidates resumes at the next document exactly once. Replay each transition with fixed host inputs. Freeze the checkpoint model and verify that held-out content digests are disjoint from training inputs. Require successful verification with the existing sidecar and exact expected numerator and denominator for both measures on a constructed mixed fixture. Include an empty fixture with an unavailable ratio. Report observed field ratios without imposing the conference experiment's 87% result on unrelated corpora.

GR4 compares each legacy operation's artifact shape, exit band, receipt and side effects against released fixtures, including failure and existing-state cases. Replay released model, population and merge receipt examples in the installed candidate. Exercise historical host checkpoint records only where the baseline actually defines them. Inspect installer receipt ownership, user edits and idempotence after both upgrades. Keep the maintainer legacy directory and documented helper entry even after moving the full procedure. Keep helpers at a single defining home with callable compatibility paths. Deprecation belongs in the catalog and migration guide. Verify both marketplace candidate trees independently and the wheel outside the checkout. Require unique skill names and exact equality to the union of the 22 baseline names and the new canonical names. GR1 records any unmatched old mode as blocking retirement of its procedure.

GR5 keeps old pages at their URLs and preserves heading IDs explicitly wherever headings change. Compare every GR1 URL/fragment with candidate HTML, including changes from the reported release to the current baseline. Require zero missing targets. Use the installed catalog for the documentation drift check. A failed mandatory gate holds dependent phases and release readiness until repaired or explicitly amended by the owner.

| Issue finding | Owning gate |
|---|---|
| F1 | GR2/3 labelled descriptions distinguish goals. GR4 repeats with aliases installed. |
| F2 | GR2 sends existing-model corpus growth to ontology and targeted edits to change once GR3 lands. |
| F3 | GR2 replays grow, fill, scheduled reviewed consolidation, and verify. |
| F4 | GR2 tests extraction headers, authored claims and located samples in their own workflows. |
| F5 | GR2 covers semantic shape and consolidation decisions. GR3 routes evidence-based judgements to learn. |
| F6 | GR2 checks union input, publication approval and existing-receipt checks separately. |
| F7 | GR2 covers unattended provenance. GR3 verifies interactive mode defaults and links the source taxonomy. |
| F8 | GR3 tests adoption, validate, recovery provenance, standalone stations and experiment exits. |
| F9 | GR3 verifies panel profiles. GR4 checks maintainer compatibility and discovery. |
| F10 | GR3 removes repeated normative passages and verifies links to their shared homes. |
| F11 | GR4 provides installed inventories. GR5 updates the pages and tests catalog parity. |
| F12 | GR3 tests the external schema handoff and import route. GR5 documents it. |
