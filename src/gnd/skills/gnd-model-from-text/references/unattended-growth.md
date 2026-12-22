# Unattended growth: CSDP steps 3 to 7 without a user, one document at a time

Load this when a host pipeline grows one model over many documents with no person to
answer ([SKILL.md](../SKILL.md), "Unattended mode"). The skill's Steps 3 to 7 are written
as questions to a user. This file says what an unattended host does at each of them. The
rules the validator enforces (`semantic:unattended-u1` to `-u8`, span units, refusals) stay
in [representation-format.md](../../gnd-orm-core/references/representation-format.md#unattended-source);
nothing here relaxes them.

A host that stops after Steps 1 and 2 produces a model of elementary facts and nothing
else: every value type a `String`, no subtypes, no uniqueness or mandatory rule, and entity
types that are kinds of one another modelled apart, so a fact about an insurer never joins
with a fact about a party. The rest of this file is what prevents that.

## Ground rules

- **Evidence licenses a proposal; it never confirms one.** Every constraint is `proposed` and
  `deontic`. No `explicit` or `user-supplied` source (U3), no `alethic` for `sample`,
  `llm-inferred` or `common-sense` (U8). Nobody reviewed anything.
- **Every proposal cites a span.** The reply carries a verbatim `quote`; the host locates it
  and computes the span (see [the reply shape](#the-reply-shape)). A quote that is absent or
  ambiguous drops the proposal; offsets are never guessed.
- **A cue is a reason to propose, not proof.** Read the sentence. "The insurer must notify the
  broker within 30 days" is a duty a party may breach, and a recorded breach is still a valid
  fact. It is not a rule that every insurer has a notification fact. Say so in `rationale`
  or leave the proposal out, and put the doubt in `open_questions`.
- **Read the model before proposing.** Reuse existing object type and fact type ids. A new
  element that restates an existing one is the failure this file exists to prevent.
- **Never emit an inferred operation.** Operations are commitments about side effects; an
  unattended host does not guess them.

## Current model in the growth prompt

Start a round with `gnd verbalize model MODEL --for-growth` or
`gnd.api.verbalize_model(MODEL, for_growth=True)`. Both supply the same complete
inventory of the validated model, including IDs from verified includes. Name
existing elements by those IDs. The compact form omits provenance, samples and
rationale. Consult the full model for the evidence or meaning of a constraint
before deciding that two constraints are equivalent.

If the view exceeds the prompt budget, retain it in the host and give the
agent excerpts on demand. Label every excerpt with the full view's SHA-256
and whether it is partial. The agent chooses its searches: after a reading
misses, try a synonym, inspect a role player's facts, follow a subtype or
reference, or widen to the complete inventory. Record the queries, candidates
shown and inspected IDs in order. At the budget limit, defer an unresolved
claim in the round's open questions. Before proposing a new element, check
the complete inventory for its shape and assess the matching readings against
the occurrence. Any number of missing shortlist entries alone is
insufficient evidence of novelty. A shape match prompts a reading and
role-direction check; it establishes no equivalence on its own.

For each decision retain the document digest, exact occurrence and evidence
binding each named role, the decision (reuse, propose new, or defer), and the
reason. Replay the saved excerpts and decisions. Bind the proposal's
`expected_model_sha256` to the exact root bytes read for the round. Those bytes
pin the included files; GND authenticates the files when loading the root.
Reload and verify before applying through the ordinary evolution gates. A view
digest is a prompt cache key: evidence-only edits can leave it unchanged.
The packaged `examples/seeded_growth/README.md` walks through a missed search
and a second route to an included fact.

### Growth view v1

Hash the UTF-8 encoding of the returned string, including its single final LF.
V1 is compact JSON, with sorted keys, no extra whitespace, unescaped Unicode
and no normalization of model strings. It preserves stable IDs, excludes
filesystem paths, and uses these arrays:

- `object_types` is sorted by ID. Records carry ID and kind, plus authored name,
  primitive, precision, scale, reference scheme, inherited-reference flag, derivation,
  storage and independence when present.
- `subtypes` lists direct `[subtype, supertype]` pairs in endpoint order.
- `fact_types` is sorted by ID. Each record has its primary reading, authored
  inverse reading and objectification target when present, derivation status
  (default `asserted`), authored storage and objectification independence, and ordered `[role_name, object_type]` pairs.
- `constraints` is sorted by the canonical JSON of each signature, preserving
  multiplicity. Every record identifies its type and host (fact ID or JSON
  null for a model-level constraint), plus its authored ID when present.
  Authored lifecycle status and modality are preserved. Rejected constraints are marked `archived: true`. Other absent fields are omitted.

Uniqueness, mandatory, disjunctive mandatory, anchored and frequency signatures
retain their role operands and authored scope, preferred flag, recognizers or
bounds. Ring retains its variant. Subset, equality, exclusion and exclusive-or
keep the named operand sides and ordered sequences. Value, value-comparison,
cardinality and subtype-partition keep their declared targets, comparison
operators, domain values/ranges, bounds or partition flags. Guarded signatures
identify participating atoms by location, fact ID and role names; textual
signatures identify the language when declared. Rule bodies, free-text
expressions, operations and sample populations belong to the full model.
The signature is for finding candidates; interpreting an entire rule requires
the full model. Redacted models can still expose vocabulary and declared domain
values. Handle the view as model data.

## What one round is

One round is one document, in four moves.

1. **Steps 1 and 2** for the new document: elementary facts, object types, fact types, sample
   rows, each citing a span.
   For an entity re-keyed during consolidation, use the reviewed instance
   key in every role. Check that the cited passage supports the same
   instance and that the model supplies every component of its identifier.
   A shared name alone cannot establish this. If the evidence points to a
   new instance, submit the [located appends](../../gnd-model-evolve/references/evolution-contract.md#additive-policy)
   for all existing root-owned component facts together with the new
   observation in one additive proposal. Defer the row when the evidence
   is incomplete or a pinned component requires a separate amendment.
   `gnd evolve from-reply` refuses an incomplete identifier before it writes
   the proposal or round file. Defer subtype links involving a re-keyed
   entity for separate review. If the journal or an evolution record is
   missing, restore the original evidence before retrying the round.
2. **Steps 3 to 6 on the round's new types and facts only.** Walk the evidence tables below
   for the fact types and object types this round introduces. Do not revisit earlier rounds
   here; that is the consolidation round.
3. **Emit the reply** ([shape](#the-reply-shape)), and have the host write the candidate model
   and a proposal. When the round's document is new to the model, the proposal opens with one
   `source-document` `add` (the SHA-256 of the document's raw bytes and a label), before the
   elements whose spans cite it. Declare each document once: a document already in
   `source.documents` is not declared again, and a digest declared twice makes a later change
   to it ambiguous. The operation's rules are in the
   [evolution contract](../../gnd-model-evolve/references/evolution-contract.md#stable-locators). (Before the operation existed the host edited
   `source.documents` by hand before the round; a declaration that appears in the candidate
   with no operation is still refused.)
4. **Gate.** `gnd validate MODEL --document DOC ... --require-documents`, supplying every declared
   document, so a span left unchecked fails the round instead of passing silently (the counts
   are in [representation-format.md](../../gnd-orm-core/references/representation-format.md#unattended-source)).
   Then `gnd evolve preview --policy additive --shape-report`, adding `--check-population FILE`
   when the round adds a constraint on a fact type that already holds facts
   ([below](#constraints-on-fact-types-that-already-hold-facts)), then `apply` repeating
   `--policy additive` and any `--populated` and `--check-population` options. `--shape-report`
   is a preview option only; `apply` rejects it (exit 64). The shape report is advice: for each added fact type it lists existing fact types
   over the same role players. Deciding that two readings mean the same thing is the host's
   ([acting on a shape match](#acting-on-a-shape-match)).
   To log the round, `gnd evolve summary ROUND_FILE --proposal P --preview V --record D` prints
   what it reused, dropped, proposed, admitted and added (the fields are the evolution
   contract's "Round summary").

### Repairing rejected rows

When a growth reply has both accepted and rejected rows, keep the original round
and its source/model digests. Use the packaged host helper on the complete reply:

```python
from gnd.growth_rows import GrowthRowRepair

state = GrowthRowRepair.for_model(reply, gate_rows, before_model, bindings=source_bindings)
state = state.repair_with(grower.repair_rows, max_retries=retry_limit)
apply_checked_reply(state.accepted_reply())
```

Use this model-aware path for hosts that accept population rows on fact types
already declared in the validated before-model. Those fact IDs determine the
role layouts and numeric population wire types, including exact Decimal and
Rational encodings. The host gate owns validation of new fact declarations
and their sample populations. A newly proposed fact may reference existing
role players while introducing its own role layout.
For units and identifiers, pass a mapping from role-player object type ID to a
source resolver. The resolver receives the fact ID, role name, complete role
values and row. Resolve the host-located quote in the pinned document. Return
the canonical scalar key in its population wire type for an identifier, or a `gnd.growth_rows.SourceQuantity`
for a measurement. Its four arguments are the exact source value (a
`fractions.Fraction`), source unit, stored unit, and exact multiplicative scale.
For example, 0.5 metres in a centimetre role uses
`SourceQuantity(Fraction(1, 2), "m", "cm", Fraction(100))`. Derive scale and
identity conventions from the source format and schema. For Number and Float,
integral converted quantities retain exact integer identity. Fractional results
round once to the nearest binary64 value. Integer, Decimal and Rational use
exact conversion. When their wire type cannot represent a result, defer the
row or revise the source contract using the source’s stated precision. Return `None` if a
registered binding lacks evidence. The grower receives all failed role checks
for its slot. Without source bindings, numeric representation checks still run.
Hosts that already perform these checks inside their own gate may continue
using `GrowthRowRepair(reply, gate_rows)`.

The host supplies the callbacks in this example. `gate_rows` runs the
ordinary gates on an isolated candidate against the same pinned inputs each
time. After successful validation it returns a mapping from each dropped row's
original location (e.g. `fact_types[1].rows[2]` or `appended_rows[2]`) to its reason. A failure of
the whole candidate or a non-row rejection belongs to the outer host loop and
must raise. An empty mapping means the gate accepted every row.

Ask the grower for a JSON object mapping rejected locations to corrected row
objects. A tagged replacement carries `fact_type` and `row` and may echo the request’s
`reason` field. The fields `fact_type` and `row` are reserved for tagged replacements and must appear together. The tag must match the rejected slot. Each slot retains its original fact and role contract. An omitted slot
keeps its row contents. The gate reassesses every row in the candidate,
including unchanged rows affected by a correction elsewhere.

An out-of-scope patch or a recheck that would reject an already accepted row
stops the loop. Before advancing to a partially repaired state, the host gate
also checks that its accepted rows can stand without the unresolved rows.
During `repair_with`, a `GrowthRowRepairFailed` exception carries
the last full candidate and its row decisions in `.state` and the original
error in `.__cause__`.
Direct calls to `retry` and `accepted_reply` propagate gate exceptions.

On budget exhaustion, log the remaining `repair_request()` entries as unresolved.
If removing those rows invalidates the remaining candidate, `accepted_reply()`
raises. The host retains the unresolved rows for further repair. This can
happen on the initial candidate before any repair has succeeded.
Apply the accumulated accepted reply through the ordinary gates with the
source/model digest checks and the host's treatment of reused population rows.

### Acting on a shape match

For each existing fact type the report names beside an added one, the host does one of three
things and logs which:

- **Reuse the existing id.** The two readings say the same thing: drop the added fact type,
  name the existing id wherever a field took the added one, and put observations for a
  root-owned fact type in `appended_rows`. Keep observations for a pinned include in
  `open_questions` ([the reply shape](#the-reply-shape)).
- **Keep both, with the reason.** The readings differ ("is returned via" is not "arrives via"):
  say why in the added fact type's `provenance.rationale`.
- **Keep both, and record the doubt** in `open_questions`, for the consolidation round to
  settle.

Never merge, rename or delete in the round. A merge is a rename or delete of something that
exists, so it belongs to the consolidation round's reviewed proposal.

**Constraints travel with their fact type.** Under `--policy additive` a new constraint over a
fact type that already holds facts is refused (`constraint.populated.add`, exit 3) unless a
clean population clears it ([below](#constraints-on-fact-types-that-already-hold-facts)), and a
fact type the same proposal adds is never populated. So propose a fact type's uniqueness, mandatory,
value and ring constraints in the round that adds it, before its facts are extracted. A
constraint that spans fact types, or a `value` constraint on an object type, is populated if
**any** fact type it touches is, so without that population it is admitted only when every one
of them is new or empty.
A population held outside the model (extracted facts in a separate file) is invisible to the
policy unless the host passes `--populated FACT_TYPE` for it; leave that out and the policy
admits constraints it should have refused. The policy protects the facts it can see, and only
those. The cells are in the
[evolution contract](../../gnd-model-evolve/references/evolution-contract.md#additive-policy).

## Starting from a reviewed vocabulary

A growth run can start from a vocabulary an owner has already reviewed, without restating its claims
as unreviewed. Put the reviewed model in its own file (version 1 to 4, not unattended) and make the
growth root a version-5 model with `source.mode: unattended` and `reviewer: none` that includes it by
id, path and SHA-256. The root needs no document of its own while it holds nothing but the include;
the first round declares one with a `source-document` add.

What the rules ask of each side is stated once, in
[Unattended source](../../gnd-orm-core/references/representation-format.md#an-unattended-root-that-includes-a-reviewed-model):
the included elements keep their own source, status and modality; everything a round adds is the
root's and keeps every rule. A round may add object types, fact types and constraints, and may attach
constraints to an included fact type (`fact_type_constraints`); it cannot change, rename or delete an
included element, and it cannot re-pin an include. `gnd validate` prints one `INCLUDE` line per
include, naming what it carries. The new constraint's source follows
[Evolve admission (D-12)](../../gnd-orm-core/references/provenance-and-modality.md#evolve-admission-d-12).

The packaged example `src/gnd/examples/seeded_growth/` runs the whole path: a seed, an empty root,
two rounds, then `gnd validate`, `gnd check` and `gnd judgments check`.

Pass the authored root to `gnd flatten`, `gnd extract`, or any PyRel export
mode so GND can check the include pins. If direct use of a written flat file
reports `unattended:flat-without-root`, retry with the authored root.
See the [flattening contract](../../gnd-orm-core/references/representation-format.md#extraction-flattening-record).

When the vocabulary cannot be included (it is unattended itself, or nests includes), carry its claims
into the root as `imported`, `proposed` and `deontic`, with the vocabulary file as the root's first
document and a span on each element. Inside the growth model those claims then read as unreviewed.

## Evidence for Steps 3 to 7

For each step: the text that licenses a proposal, what to propose, and what does not license
one. `basis` is how the host sets `source`: `text-cue` is `llm-inferred` with
`rationale_world_fact` restating the cue, `rows` is `sample`, `library` is `common-sense`
citing `library_entry`. Library-basis constraints need no span (U5) but may carry one.

### Step 3: combine entity types; derived or constrained

| Evidence | Propose | Not evidence |
|---|---|---|
| A definition equating two names: "the Insured (the Policyholder)", "X means Y", "also called" | Do not create two types. Use one id and put the other name in `description`. | Two names that merely co-occur in a sentence |
| Two types already in the model that the no-overlap test (below) flags | A consolidation proposal ([below](#the-consolidation-round)), never an in-round merge | |
| A defined term computed from other facts: "an eligible policy is one that is in force and unclaimed" | A structured derived fact type, only if the rule grammar in `representation-format.md` can express it. Arithmetic and aggregation are in that grammar: see [Exact aggregates in derivation bodies](../../gnd-orm-core/references/representation-format.md#exact-aggregates-in-derivation-bodies) | A rule the grammar cannot express: record it in `open_questions`; do not write an opaque rule |

### Step 4: uniqueness and arity

| Cue in the text | Proposal | Basis |
|---|---|---|
| "the sole", "exactly one", "a single", "only one", "at most one" | `uniqueness` on the role of the thing that has one | `text-cue` |
| "each X has one Y" with sample rows showing no repeats | same, if the text states it; if only the rows show it | `text-cue`, else `rows` |
| Plural or open phrasing: "one or more", "any number of", "each of the", "may have several" | none; this is evidence against | |

Choose the constrained role from the sentence: in "each policy has exactly one expiry date" the
unique role is the policy's. Then run the arity checks below on any fact type with three or
more roles.

### Step 5: mandatory roles

| Cue | Proposal | Basis |
|---|---|---|
| "each X must have Y", "every X has Y", "X shall be", "exactly one" (also unique) | `mandatory` on X's role | `text-cue` |
| "may", "if any", "where applicable", "optionally", "at its option" | none | |
| A duty of a party rather than a property of the record | see [ground rules](#ground-rules) | |

### Step 6: value, set-comparison, ring and subtyping

**6a. Typed primitives.** Declare a value type with the narrowest primitive the text supports,
not `String`: an ISO date (`2025-12-31`) is `Date` (sample values must be `YYYY-MM-DD`); a
date and time is `DateTime`; a length of time in days, months or years is `Duration` (the
calendar-day fragment, model version 3: [calendar-day terms](../../gnd-orm-core/references/representation-format.md#calendar-day-terms-v71));
an amount of money is `Decimal`, written as quoted text, so that sums stay exact; a percentage
is `Decimal`, `Number` or `Float`. A text that gives a date in prose
("1 March 2024") the host cannot normalise reliably stays `String` with the doubt in
`open_questions`. Then name the value type so the typed library fires: `Money` or `Amount`,
`Percentage`, `Duration`, `Date` and the rest match by name, and each hit is a
`common-sense` proposal ([constraint-inference.md](../../gnd-orm-core/references/constraint-inference.md)).
A `String` value type that already exists is not retyped in a round: changing a primitive is a
non-additive edit, so queue it for the consolidation round.

**6b. Ring patterns** for a binary fact type whose two roles have the same player: the ring
library, basis `library`.

**6c. Value constraints.**

| Cue | Proposal |
|---|---|
| A closed list: "one of", "either A or B", "means (a), (b) or (c)", "only the following", "is limited to" | `value` with `allowed`, on the value type, basis `text-cue` |
| An open list: "such as", "including", "e.g.", "for example", "and the like" | none |
| A numeric bound stated in the text: "not less than 10", "up to 30 days" | `value` with `range`, `text-cue` |

Propose the enumeration in the round that introduces the value type; against an existing
populated one it is refused (the constraint ranges over every fact type the value type plays in).

**Enumeration or subtype.** A closed list of categories that carry no roles of their own is an
enumeration (`value` with `allowed`). A category whose instances play roles the others do not
is a subtype. When in doubt, take the enumeration: it can be promoted to subtypes in a
consolidation round, and a wrong subtype cannot be taken back additively.

**6d. Subtypes.** The text licenses a subtype link when a defined term names a kind of another:
"X, as the insurer", "an Insurer is a Party that…", "the insuring party (the Insurer)". Apply the
role-based test in [csdp-workflow.md](csdp-workflow.md) ("Subtype check"): does the subtype
play a role the supertype does not? If not, it is a role or a value of the supertype. A link is
recorded as `subtype_of` and `inherits_reference` on the subtype's object type, with the
defining sentence appended to that object type's `provenance.spans` and the doubt in
`provenance.rationale`. **A subtype link is structural: it has no `status` or `modality`, so it
cannot be kept `proposed` the way a constraint is.** Its only controls are the span, the
`rationale`, and the fact that a link over existing entity types is applied through the
consolidation round, where an owner sees a preview. In a round, link only a subtype that is new
in the same round.

**Subtype completeness.** Declare it with a `subtype-partition` constraint only when the text
states it: "exactly one of" or "is either" gives `exclusive` and `exhaustive`; "may also be"
gives neither and no constraint; "or other kinds" says not exhaustive. A partition with neither
flag asserts nothing and fails validation. Because the constraint ranges over the supertype and
every subtype, it is refused additively when any of them already plays a role in a populated
fact type.

### Step 7: other constraints, modality, commit, validate

| Cue | Constraint family |
|---|---|
| "only if", "unless", "before", "no later than", a stated order of two dates | `value-comparison`, or a `subset` between two roles when one fact presupposes another |
| "at least two", "no more than three" per entity | `frequency` |
| "a P is never also a Q" | `exclusion` |

All `proposed` and `deontic`; Step 7a to 7e collapse to nothing (nobody to review). Step 7f runs
as written, with `gnd validate --document` as the gate. Rejected proposals go to
`rejected_proposals` so the next round does not re-propose them.

## The consolidation round

After each round, pass the shape and kind reports from `gnd evolve preview --shape-report --kind-report` back to the grower before it drafts the next proposal. The host follows the [ontology checkpoint and resume rules](../../gnd-ontology/SKILL.md#document-rounds) for the scheduled interval and earlier triggers. After consolidation, [populate the fixed model](../../gnd-populate/SKILL.md) from the source documents using the gnd-extract contract. When the extractor should see labelled vocabulary, build its bundle with `gnd extract MODEL --out DIR --value-lists`.

When the owner selects consolidation, use the [consolidation skill](../../gnd-consolidate/SKILL.md).
Both workflows use the declaration inventory and [nominations format](../../gnd-consolidate/references/nominations.md).
Run `gnd consolidate candidates MODEL --inventory` and prepare the cited assessments.
Submit them with `gnd consolidate candidates MODEL --nominations FILE --document FILE`
and `python -m gnd.evolve.consolidation MODEL --nominations FILE --document FILE`.
Repeat the document option for each cited source.
Keep pinned seed entities read-only. Retain the source-text check for each growth proposal.

A consolidation round is Step 3's combining of entity types and Step 6's subtypes, run over
every object type and fact type, using the checks below. It produces a **proposal for review,
not an auto-applied change**:

- **`--policy additive` does not admit it.** A new supertype alone is an added object type and
  is admitted, but it adds nothing until the existing entity types point at it, and adding
  `subtype_of` or `inherits_reference` to an existing object type is an `object_types.modify`
  outside the admitted keys (`description`, `provenance.rationale`). It is refused whether or
  not the fact types are populated. Nothing existing is renamed, so "adds meaning without
  renaming anything" is true of the result and not of what the policy can admit.
- **Run the consolidation preview without `--policy additive`.** Adding subtype links is a
  `modify`, which needs no breaking acceptance but carries a digest-bound blast radius.
  Merging two names into one is a rename or delete, which is breaking: the owner must accept the
  exact report digest ([gnd-model-evolve](../../gnd-model-evolve/SKILL.md)). A host stops at the
  written preview and hands it over, unless the owner has delegated that apply in terms.
- A subtype partition over populated fact types is a non-additive constraint too; propose it in
  the same consolidation proposal.

## Checks for a model built from many documents

Adapted from RelationalAI's `rai-ontology-design` skill (rai-agent-skills). Apply them in the
round to new types and in the consolidation round to all of them. Each ends in a proposal or
an `open_questions` entry, never in a silent edit.

| Check | Test | If it fails |
|---|---|---|
| **No overlap** | Two object types whose instances are always the same set: every A is a B and every B is an A (same reference, same roles in the same kinds of facts) | They are one type. Consolidate. Two names for one entity set is not two types |
| **Not a property group** | An entity type that only bundles values of another, has no identity of its own and is referenced by nothing else | Make its values roles of the parent. Exception: it is shared by several parents or has its own lifecycle (an address two customers share) |
| **Hidden intermediate type** | Several fact types hang off one entity with the same join to another entity, and each carries a different attribute of that other entity ("policy has broker name", "policy has broker city") | The other entity is missing. Add it and move the attributes to it |
| **Subtype completeness** | A set of subtypes of one supertype | Declare it exclusive, exhaustive or a partition, per the evidence above, or declare none |
| **Subtype or subset constraint** | The filtered set has roles or reference of its own | Subtype. If it is only a condition on the supertype with no roles of its own, use a constraint and no new type. A set reused in three or more places is worth naming |
| **Irreducibility** | A fact type of three or more roles that can be said as two independent facts without losing information ("Supplier supplies Part in Quantity", where supply and quantity do not depend on each other) | Split it |
| **Minimum key span** | In an n-ary fact type, the smallest unique role set spans at least n-1 roles; a single role alone determining the rest means the fact is compound | Split it |
| **Enumeration or subtype** | Closed list of categories | See [6c](#step-6-value-set-comparison-ring-and-subtyping) |

Irreducibility and minimum key span apply to the round's new fact types of three or more
roles, in the round. The other checks need the whole model and run in the consolidation round.

## The reply shape

A host's request must ask for every part below. A reply covering fact types only is the
failure this file exists to prevent. The reply is a proposal the host translates, with no
offsets and no provenance fields of the model's. `gnd evolve from-reply MODEL REPLY --document
FILE --proposal-id ID --actor NAME --at TIME --out PROPOSAL [--round-file FILE]` performs the
translation this section describes and writes the additive proposal and the round file; a host
may still do its own. A refusal exits `3` and writes no proposal. If only drops remain after processing
appended rows, a requested round file still records their reasons. It refuses a reply whose
model would not validate and one the additive policy would refuse, naming the operations, so a
proposal it writes is one `gnd evolve preview --policy additive` admits. The model is read with
its includes. `--out` and `--round-file` may not name each other or an input.

A reply carries only what the document adds. An object type or fact type the model already has,
its own or included, is named by its id wherever a field takes an id and is never repeated in
`object_types` or `fact_types`. Use the top-level `appended_rows` list for new observations
of existing root-owned facts. In this example the model already holds `party` and
`policy_has_holder`, so the reply names them and repeats neither.

```json
{
  "document": "policy.txt",
  "object_types": [
    {"id": "policy", "name": "Policy", "kind": "entity",
     "reference": {"mode": "popular", "value_type": "policy_no"}, "quote": "Policy P-17"},
    {"id": "insurer", "name": "Insurer", "kind": "entity", "quote": "An insurer is a kind of party"}
  ],
  "fact_types": [
    {"id": "policy_expires_on_expiry_date", "reading": "{Policy} expires on {ExpiryDate}",
     "roles": [{"object_type": "policy", "role_name": "policy"},
               {"object_type": "expiry_date", "role_name": "expiry_date"}],
     "quote": "Policy P-17 expires on 2025-12-31",
     "rows": [{"values": {"policy": "P-17", "expiry_date": "2025-12-31"},
               "quote": "Policy P-17 expires on 2025-12-31"}]}
  ],
  "appended_rows": [
    {"fact_type": "policy_has_holder", "values": {"policy": "P-17", "holder": "Acme"},
     "quote": "Acme holds policy P-17"}
  ],
  "subtype_links": [
    {"subtype": "insurer", "supertype": "party", "inherits_reference": true,
     "quote": "An insurer is a kind of party", "rationale": "A defined term naming a kind of party."}
  ],
  "constraints": [
    {"host": "policy_expires_on_expiry_date", "basis": "text-cue",
     "constraint": {"type": "uniqueness", "roles": ["policy"]},
     "cue": "exactly one", "quote": "Each policy has exactly one expiry date",
     "rationale": "The text gives each policy one expiry date."},
    {"host": "policy_has_holder", "basis": "text-cue",
     "constraint": {"type": "mandatory", "role": "policy"},
     "cue": "Every policy has", "quote": "Every policy has a holder",
     "rationale": "The text gives every policy a holder."}
  ],
  "derived_fact_types": [
    {"id": "policy_is_dated", "reading": "{Policy} is dated",
     "roles": [{"object_type": "policy", "role_name": "policy"}],
     "derivation": "derived", "storage": "computed",
     "derivation_rule": {
       "body": [{"fact_type": "policy_expires_on_expiry_date", "bind": {"policy": "$p", "expiry_date": "$d"}}],
       "head": {"policy": "$p"}},
     "quote": "A dated policy is a policy that has an expiry date",
     "rationale": "A defined term computed from a fact the model already holds."}
  ],
  "open_questions": [
    {"step": 6, "note": "The text gives a limit in prose that was not typed.", "quote": "within the notice period"}
  ]
}
```

| Field | Rule |
|---|---|
| `quote` | A verbatim excerpt of the document. The host searches the NFC text; no match, or more than one without a `quote_occurrence` (0-based), drops the entry and logs it |
| `object_types`, `fact_types` | New elements only, in the model's own element shapes; `quote` becomes `provenance.spans`. An element the model already has, its own or included, is named by its id where a field takes an id and is not repeated here; the host drops a repeated one and logs it. A subtype link or a rule on an element that belongs to an include is dropped and logged too: the root attaches rules to an included fact type under `fact_type_constraints`, which a reply does not write |
| `rows` | Rows for a new fact type only, one entry per sample row. Each `quote` supplies one `sample_spans` entry. The host logs unlocated rows as `rows` drops and numbers the remaining rows from 0. |
| `appended_rows` | For an existing root-owned fact type, give its id as `fact_type`, a `values` mapping keyed by role name, a verbatim `quote` and optionally `quote_occurrence`. Include every supported owner row for new instances. Keep observations for a pinned include in `open_questions`. |
| `subtype_links` | Sets `subtype_of` and `inherits_reference` on the subtype, appends the span to its `provenance.spans`, puts `rationale` in `provenance.rationale` |
| `constraints` | `host` is a fact type id, or `model` for a top-level constraint. `constraint` is the constraint body as the [constraint reference](../../gnd-orm-core/references/constraint-reference.md) gives it, without `source`, `status`, `modality` or `provenance`. The host writes those: `text-cue` is `llm-inferred` with `rationale_world_fact` set to `cue`, `rows` is `sample`, `library` is `common-sense` with `provenance.library_entry` set to the entry's `library_entry` field, which a `library` entry must carry and no other may; always `proposed` and `deontic`. A rule whose `host` names no fact type of the root is dropped and logged |
| `derived_fact_types` | The model's fact type shape with `derivation: derived`, `storage: computed` and a structured `derivation_rule`, the object form that `representation-format.md` defines under derived fact types. `quote` is the sentence that defines the term and becomes `provenance.spans`; `rationale` goes to `provenance.rationale`. No `rows`: its facts follow from the rule, so it holds no sample. A rule the grammar cannot express is an `open_questions` entry, never a string rule |
| `open_questions` | Anything the evidence does not settle. Not written to the model; kept in the host's log for the owner |
| `specification_gap` | Optional. An object with `note`, `quote` and an optional `quote_occurrence`: the document depends on something the documents so far do not state, so the round cannot be modelled. The quote must locate. The translation then writes no proposal and reports the round as held; nothing else of the reply is applied. The run resumes with a rerun once an amended document closes the gap ([run format](../../gnd-ontology/references/run-format.md)) |

`from-reply` groups accepted observations into one MODIFY per fact type in the
round proposal. It preserves earlier rows and citations. It logs each rejected
observation as an `appended_rows` drop with the fact id, the zero-based index in
the reply list and the reason, including the failed rule when applicable.
If the host id plus index exceeds 256 characters, the log uses
`appended_rows[index]`, `rows[index]` or `constraints[index]` and includes
the full host id in the reason. A requested
round file must fit in 1 MiB and have at most 4096 drops. If the log exceeds
these limits, split the reply before applying any changes.
An absent or ambiguous quote, a repeated citation or a conflicting value
does not discard the other supported rows. The host checks citations and
checks new and appended observations together. A new declaration can supply
examples without covering every related fact. The host checks their values.
Relational rules require coverage when an append affects them. Keep competing examples for
review when a proposed rule on a new fact cannot identify which observation
is wrong. They may reveal a need to change the identifier. An append requires each affected
rule to pass. If an earlier sample already witnesses a missing participant, the
drop reason identifies that gap.
Values use their declared types, so equivalent Decimal spellings denote one
value. Repeated observations still require separate citations.
The host tries to retain the most observations and favors earlier observations
when alternatives tie. It checks each candidate against the same admission rules.
If conflicts require more than 128 trials, the host stops before writing a
proposal. Resolve conflicting observations and retry the same document. Review the drops before recording
the round. Keep the document inside the evolution workspace so additive
preview and apply can reread it without a separate `--sample-document` option.
Use the document registered for this round. Recording checks its digest
against both the proposal and each new sample citation.

## Constraints on fact types that already hold facts

The procedure above prevents this by proposing constraints with the fact type. For a constraint
the text reveals only later, pass the population to the policy: `gnd evolve preview --policy
additive --check-population FILE`, and `apply` with the same options. The policy admits a new
constraint, or a change to one whose differing keys all strengthen, weaken or are admitted, when it is `proposed` and `deontic`, `FILE`
holds facts for every populated fact type it ranges over and none of them has sample rows, and
the constraint's own verdict over `FILE` is `pass`. The admission holds relative to `FILE`: the
constraint stays `proposed` and `deontic`, so it is advisory if a later population breaks it.
The rules are in the [evolution contract](../../gnd-model-evolve/references/evolution-contract.md#population-check). Anything else (a constraint
the population violates, or one over a fact type with sample rows) goes through a reviewed
non-additive proposal (`gnd evolve preview` without `--policy`).

---
*Checks adapted from the rai-agent-skills ORM skills (branch an-orm-skill) and `rai-ontology-design`.*

During preview, add `--kind-report` to inspect sample scope and candidate existing kinds. If CoffeeBench is the one observed reference and the source describes an individual benchmark, record CoffeeBench as a row of Benchmark and cite the passage. Keep a legitimate subtype such as ClinicalBenchmark when the source declares a distinct eligibility rule and provides several separate benchmark references. Record the passage and reason beside the decision. A shared suffix or a singleton in a small sample alone cannot settle that choice.

For a seed-reuse comparison, add `--seed-model PATH --seed-sha256 HEX` to `--kind-report`. Keep the original seed and pinned includes available beneath the workspace for preview and apply. The report compares each seed entity used by zero or one candidate fact types against grown entities used by at least two. Each fact counts once per kind. Inspect the cited declarations for the same direct popular reference value type and matching normalized row description. The report marks missing or incompatible seed provenance unavailable and unfinished work incomplete. A match asks the grower to reconsider the next proposal.


The kind report's fact matches show existing readings that would have the same role players after substituting candidate kinds. Compare the meanings in the source. A customer collecting an order and a customer preparing an order can justify two distinct relations with the same players. Retain both when the text supports the distinction. Record the evidence and inspect the report's completeness before treating the search as exhaustive.

Check candidate_fact and candidate_reading_and_players_match before interpreting a base reading as a live alternative. A null candidate ID marks a removed preimage, including a deletion followed by reuse of its ID.
