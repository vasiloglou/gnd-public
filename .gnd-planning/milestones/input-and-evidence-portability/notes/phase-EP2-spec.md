# EP2 · Bound document acquisition before parsing

Delegated approval (auto=true), 2026-11-28.

## Provenance

The EP plan §§0–10, its light-panel amendment and the predecessor F4 intake inventory assign the remaining physical-read, YAML-budget and public-error decisions to this phase. EP1 measures session output. EP3 owns the evidence format.

## Obligations

| Source | Consumer obligation | Discharge |
|---|---|---|
| F4 intake inventory, EP2 | Separate external paths, packaged resources, held descriptors, stand-alone tools and generated text. Classify actual upstream reads. | Named boundary inventory and AST census with a stated search population. |
| #302, plan §§4,9 | Bound each selected physical read before decoding, including growth after stat. | cap+1 binary acquisition, strict UTF-8 and existing universal-newline behavior. |
| F4 first-crossing order | Cap header and Markdown separately; budget event, depth and alias before constructing YAML. | Frontmatter and selected loader controls at exact and one-over limits. |
| EP1 cross-root comparison, §§5,6 | Preserve domain error and public exit boundaries and identify when error strings enter evidence. | Per-validator exception/exit table, session consumer gates. |

## Standing rules

Make acquisition total for ordinary filesystem refusal. Use the existing regular-file opener and bounded reads, and preserve callers' link policy. Bound parser work before construction and retain first-crossing error order. Keep one collection-depth rule for in-process YAML. Validate externally visible changes using public readers and their historic error forms.

## Goal

Read at most the caller's physical budget plus one byte at each changed entry. Existing valid input yields the same document. An over-budget or malformed input gets its owning validator's error or CLI band.

## Design and reuse

Consult infra.safe_filesystem, infra.input_policy, exp.frontmatter, and the F4 inventory. Use the existing UTF-8 caller convention including newline handling, and the existing domain-specific public handler. Preserve the early size check where callers observe it. For Markdown, cap the document at the existing 1 MiB and the fenced header at 256 KiB; count UTF-8 bytes and enforce depth 64 alongside the existing alias and event scan. Inventory direct and separately acquired inputs. Inspect raw/decoded, value-only and standalone producers separately. Keep standalone tools independent of gnd.

## Decisions

D1. Use physical caps for external file inputs, keep local error classes and preserve established first-refusal semantics. D2. Maintain the standalone distribution boundary and honor the generated PyRel byte contract. Name remaining dispositions and their eligibility at close. D3. Preserve case-specific resource limits. A finite shared default applies only to a reader that already used that parser budget.

## Tests

Exercise exact limit, one byte over, UTF-8 multibyte, invalid encoding, a bounded stream read, a nonregular path, aliases competing with depth and near-cap timing. Check frontmatter body preservation and the affected manifest/index readers, error classes, plus the shared project guards. Complete the boundary inventory before approving a claim about all intake.

## Scope and size

Reader acquisition, YAML preflight and error translation in the owning validator. No historical replay or generated PyRel rewrite. Estimate 100–240 runtime and 80–180 test lines.

## Approval instrument

Delegated decision selects D1–D3 and the direct and affected gate budget. Final findings must distinguish fully enumerated sources from a bounded census.
