# YAML Representation Format

The schema spec for `model.orm.yaml` — the single interchange format every GND skill and the `gnd` runtime library read and write. Every other reference in this skill cites this file for YAML shape. Load when emitting, validating, or interpreting any part of the YAML.

Grounded in Halpin's ORM 2 vocabulary — the goal is models a Halpin-trained reader recognises as orthodox.

**Normative machine spec:** [`orm-meta.schema.json`](orm-meta.schema.json) in this skill's references directory is the normative Draft 2020-12 meta-schema. The prose in this file is explanatory; where prose and schema disagree, the schema wins. The `gnd` package vendors a byte-identical copy (`src/gnd/schema/orm-meta.schema.json`) guarded by a sync test — edit the canonical copy here and regenerate the vendored one.

The inline `anchored` family uses the common constraint fields plus an optional declared `role` and optional role-specific `recognise` list. Its matching and sidecar contract live in [constraint-reference.md#source-anchoring-v70](constraint-reference.md#source-anchoring-v70).

## Top-level structure

```yaml
version: 1                                    # mandatory; first field. 1 through 6 (calendar terms, references and includes below).

model_id: urn:example:movies@3                # optional; stable opaque identifier for this model

source:                                       # how the model was derived; metadata for audit
  kind: text-conversation                     # text-conversation | codebase | sql | ddl-file | csv
  session_id: csdp_2026_05_14_movies          # optional dialogue identifier (text-conversation)
  artifacts:                                  # optional pointers to user-provided files
    - "user-prompt.md"
  started_at: "2026-05-14T10:00:00Z"
  confidence: standard                        # standard | low
  mode: guided                                # guided | mvp-fast | one-shot | unattended (see "Unattended source")

object_types:                                 # list of entity / value types
  - …

fact_types:                                   # list of fact types with their inline constraints
  - …

constraints:                                  # model-level (cross-fact-type or object-type-scope) constraints
  - …

operations:                                   # v2–v5: named state transitions; requires version 2, 3, 4 or 5
  - …

rejected_proposals:                           # constraints the user rejected; preserved so future runs don't re-propose
  - …

deontic_notes:                                # optional textual notes that don't fit any constraint type
  - text: "…"
    rationale: "…"
```

**`model_id` (optional):** a stable identifier for this model — any non-empty string; a URN, a slug, or a slug plus a version are all fine. Its one purpose is the population header cross-check: a population file may restate the same value under `population.model_id`, and when both are present and **differ**, the population was written for a different model and is rejected at load with exit 3. When the model declares one and the population omits it, the cross-check is skipped with a **warning** and acceptance is not withheld. When neither declares one, there is no check.

It is **optional for backward compatibility** — models authored before the field existed keep validating unchanged, and no tool requires it. It is **compared as an opaque string and never dereferenced**: nothing resolves it to a path, opens it, parses it as a URN, or normalises it, so two ids differing only in case or a trailing slash are different ids. If you change a model in a way that invalidates existing populations, bump the `model_id`; formatting-only edits should leave it alone (the field is deliberately not a content hash, which would be brittle across cosmetic changes). See [population-format.md](population-format.md) for the population side.

**`source.kind` values in GND today:** the text authoring skill (`gnd-model-from-text`) produces `kind: text-conversation`; conservative static recovery from an explicitly selected repository produces `kind: codebase`. `codebase` is the model's coarse origin only. The selected `source`, `test`, `docs`, `config`, and `schema` roots, exclusions, exact path census, evidence locators, ambiguities, and unmodeled frontier live in the sibling `model.recovery.json` report rather than being collapsed into `source`. The `sql`, `ddl-file`, and `csv` kinds and their specific fields (`dialect`, `connection_id`, `scope`, `introspected_at`) remain reserved.

### Codebase recovery provenance

Recovery does not add a constraint provenance source. The source values and their machine rules remain those in [provenance-and-modality.md](provenance-and-modality.md). Within a `source.kind: codebase` model:

- `explicit` is reserved for a mechanically declarative static invariant with digest-bound repository evidence.
- Test, fixture, or example observations use `sample`; semantic interpretation from names, prose, or structure uses `llm-inferred`. Both remain `proposed` and `deontic` until owner review, and neither is promoted from repetition or apparent sample saturation.
- An owner confirmation is recorded as a new `user-supplied`, `confirmed` constraint tied to the prior proposal identity in `model.recovery.json`. The original proposal retains its source and evidence there; rejected proposals are likewise retained instead of disappearing.

Every modeled object type, fact type, role, and constraint, plus every proposal, must resolve to concrete digest-bound evidence in that report. This mapping records what the selected static inputs support; it is not a claim that the repository was fully modeled.

**Two design rules govern every YAML:**

1. **Single source of truth per construct.** Every fact type has exactly one entry in `fact_types`; every constraint exactly one entry (inline or top-level by the scope rule below). No duplication.
2. **Constraint scope decides placement.** Constraints scoped to a single fact type live inline in `fact_types[].constraints`. Constraints that span fact types or are scoped to an object type live top-level in `constraints`.

| Constraint type | Scope | Placement |
|---|---|---|
| `uniqueness` (internal UC) | One fact type | inline |
| `mandatory` (single role) | One fact type | inline |
| `value` (role-scope) | One fact type | inline |
| `ring` | One fact type | inline |
| `frequency` scope=internal | One fact type | inline |
| `value-comparison` (intra-fact-type) | One fact type | inline |
| `uniqueness` scope=external | Multiple fact types | top-level |
| `mandatory-disjunctive` | Multiple fact types | top-level |
| `value` (object-type-scope) | Object type | top-level |
| `value` (role-scope hybrid: `object_type` is a primitive + `role_ref` narrows to a specific role) | One specific role of one fact type | top-level (kept with the other range proposals for grouping) |
| `subset`, `equality`, `exclusion`, `exclusive-or` | Multiple fact types | top-level |
| `frequency` scope=external | Multiple fact types | top-level |
| `value-comparison` (cross-fact-type) | Multiple fact types | top-level |
| `cardinality` (object or role) | Object type / role | top-level |
| `subtype-partition` | Object type | top-level |
| `textual` | Anywhere | top-level |

## Object types

```yaml
object_types:
  # Entity type with popular reference (single identifying value type)
  - id: customer
    name: Customer
    kind: entity
    reference:
      mode: popular                           # popular | unit-based | general | external
      value_type: customer_id                 # id of a value-kind object_type
    independent: false                        # "!" marker — instances may exist without playing roles

  # Entity type with unit-based reference
  - id: height
    name: Height
    kind: entity
    reference:
      mode: unit-based
      unit: cm                                # the unit string Halpin shows in the diagram
      measure_type: Length                    # the measurement category

  # Entity type with general reference (referenced by an injective binary)
  - id: book
    name: Book
    kind: entity
    reference:
      mode: general
      value_type: isbn

  # Entity type identified externally (composite identifier)
  - id: enrolment
    name: Enrolment
    kind: entity
    reference:
      mode: external                          # the external UC lives in top-level constraints

  # Value type (self-identifying primitive)
  - id: customer_id
    name: CustomerId
    kind: value
    primitive: Integer                        # String | Integer | Float | Number | Date | DateTime | Boolean | Binary | Duration
    # For Number with scale > 0:
    # primitive: Number
    # precision: 10
    # scale: 2

  # Subtype with derivation rule
  - id: male_person
    name: MalePerson
    kind: entity
    subtype_of: [person]                      # list — multi-supertype allowed
    inherits_reference: true                  # true = dashed arrow (inherits supertype's identifier); false = solid arrow (own identifier)
    derivation: derived                       # asserted | derived | semiderived
    derivation_rule: "Each MalePerson is a Person who is of Gender 'M'."
    storage: computed                         # stored | computed (default)
```

### Field-level rules

- **`id`**: required, lowercase, snake_case, unique across `object_types` and `fact_types` (enforced by `semantic:id-unique`). Used by fact types and constraints to reference this object type.
- **`name`**: PascalCase, the user-facing name. Shown in verbalizations.
- **`kind`**: required.
- **`reference`**: required for `kind: entity` unless the entity is a subtype (subtypes may inherit their supertype's reference). Absent for `kind: value`. The four `mode` values map directly to Halpin's reference-mode notations:
  - `popular` — Halpin's `Country(.code)` shorthand for an injective binary fact type with a primitive value type.
  - `unit-based` — `Height(cm:)` / `Salary(USD: Money)`. Carries `unit` and `measure_type`.
  - `general` — `Book(ISBN)`. Carries `value_type` only.
  - `external` — composite identifier; the actual external UC lives in top-level `constraints` and is cross-checked by `semantic:external-ref-uc`.
  - `value_type` must resolve to a value-kind object type (`semantic:reference-value-type`).
- **`primitive`**: required for `kind: value`. One of `String | Integer | Decimal | Rational | Float | Number | Date | DateTime | Boolean | Binary | Duration`. `Decimal` and `Rational` are exact and carried as quoted text. For `Number` with non-zero scale, record `precision` and `scale`.
- **`independent`**: optional, default `false`. `true` means the object type's instances may exist without playing any elementary fact roles (Halpin's `!` marker).
- **`subtype_of`**: optional list. Empty / absent means the object type is not a subtype. Targets must resolve (`semantic:subtype-ref`).
- **`inherits_reference`**: required when `subtype_of` is non-empty. Maps to Halpin's solid (false) vs dashed (true) subtype arrow.
- **`derivation`**: optional, defaults to `asserted`. When `derived` or `semiderived`, `derivation_rule` is required. On an **object type** the rule is always an **opaque string** — no GND tool interprets or executes it, and the checker reports derivation-dependent constraints as `unchecked`. A *structured* rule on an object type is refused (`semantic:derivation-structured-on-object-type`): derived subtypes and computed rosters are out of scope in this version. Fact types are different — see [ORM++ — derived fact types](#orm--derived-fact-types).
- **`storage`**: optional, defaults to `computed` for derived. Set to `stored` for materialized derivations (Halpin's `**`/`++` notation).
- **`description`**: optional JSON object explaining what one instance of the object type is. GND renders it and never interprets it; no checker, synthesis or projection reads it.
  - **A description must not restate a constraint.** Descriptions are never checked, so a rule written there ("a refund is at most 500") is not enforced, and nothing reports when it disagrees with the model's real constraints. It is also rendered into the constraint-blind extraction vocabulary, where it would hand an extractor the rule that vocabulary leaves out. State each rule as a constraint, and keep the description to what one instance is.
  - Core keys, each a non-empty string of at most 4,096 characters: `summary` (required: what one instance is), `row` (what one fact or record about an instance means), `source` (where the knowledge came from) and `notes` (anything else a reader should know).
  - Any other key is an **extra**: any JSON value, carried unchanged in the model, in the verbalization's `canonical=` field, in `gnd diff` annotations and on the evolve `annotation` surface, and never rendered as prose. A misspelled optional core key (say `note`) is therefore an extra and is silently not rendered; a misspelled `summary` still fails, because `summary` is required.
  - A value with no JSON form is refused at layer 1 (exit 3): a YAML timestamp or date anywhere in the object, and NaN or infinity anywhere in it. Quote such values to keep them as strings.
  - Containers nest at most **64 levels** inside a description, the description object itself being level 1; a deeper one is refused at layer 1 (exit 3, `jsonschema:maxDepth`). JSON and YAML model files stop earlier, at whole-document depth 64. `gnd evolve` proposals cap their own JSON at depth 64 and carry an object type a few levels down, so a description in roughly the deepest five levels that validates may still be refused by an evolve proposal.
  - Rendering: the model verbalization appends the present core keys to the object type's sentence (`Description:`, `Row:`, `Source:`, `Notes:`), and the constraint-blind extraction vocabulary emits one indented line per present core key, both escaped and untruncated. Generated tool docstrings append ` — <summary>` to each role line whose object type has a description. Core keys always render in the order `summary`, `row`, `source`, `notes`.
  - The whole object, extras included, is included in the full model digest but excluded from source-anchor vocabulary digests. A sidecar therefore stays bound when only a description changes, and the vocabulary digest does not identify the rendered vocabulary text.

## Fact types

```yaml
fact_types:
  # Binary, functional (1:n via uniqueness on one role)
  - id: customer_has_email
    reading: "{Customer} has email {EmailAddress}"
    inverse_reading: "is email of"             # optional; corresponds to Halpin's reverse reading
    redact: true                                # optional shorthand: redact every role in reports
    roles:
      - object_type: customer                 # references object_types[].id
        role_name: customer
      - object_type: email_address
        role_name: email
        redact: true                            # optional: redact only this role in reports
    constraints:
      - type: uniqueness
        roles: [customer]
        preferred: false
        source: explicit
        status: confirmed
        modality: alethic                     # REQUIRED on every active constraint — see below
        provenance: { csdp_step: 4, dialogue_turn: 12, user_quote: "One email per customer." }
      - type: mandatory
        role: customer
        source: explicit
        status: confirmed
        modality: alethic
        provenance: { csdp_step: 5, dialogue_turn: 13, user_quote: "Every customer has an email." }

  # Binary m:n (spanning uniqueness)
  - id: order_item_tagged_with
    reading: "{OrderItem} tagged with {Tag}"
    roles:
      - { object_type: order_item, role_name: orderItem }
      - { object_type: tag, role_name: tag }
    constraints:
      - type: uniqueness
        roles: [orderItem, tag]               # spanning UC — neither alone unique
        preferred: true
        source: explicit
        status: confirmed
        modality: alethic
        provenance: { csdp_step: 4, dialogue_turn: 20, user_quote: "A tag applies to an item once." }

  # Objectified binary
  - id: student_enrolled_in_course
    reading: "{Student} enrolled in {Course}"
    roles:
      - { object_type: student, role_name: student }
      - { object_type: course, role_name: course }
    objectified_as: enrolment                 # references object_types[].id (entity, reference.mode: external)
    objectification_independent: true         # Halpin's "!" — Enrolment may exist before grades recorded

  # Self-referential — distinct role names disambiguate
  - id: person_parent_of_person
    reading: "{Person} is parent of {Person}"
    roles:
      - { object_type: person, role_name: parent }
      - { object_type: person, role_name: child }
    constraints:
      - type: ring
        variant: acyclic
        source: common-sense
        status: proposed
        modality: deontic                     # unconfirmed common-sense defaults deontic (D-03)
        rationale: "Parenthood is acyclic by structural assumption."
        provenance: { library_entry: ring-parent-of, matched_pattern: "self-referential parent/child roles" }

  # Unary
  - id: person_smokes
    reading: "{Person} smokes"
    arity: 1                                  # explicit; default = len(roles)
    roles:
      - { object_type: person, role_name: person }

  # Ternary with functional dependency
  - id: person_played_sport_for_country
    reading: "{Person} played {Sport} for {Country}"
    roles:
      - { object_type: person, role_name: person }
      - { object_type: sport, role_name: sport }
      - { object_type: country, role_name: country }
    constraints:
      - type: uniqueness
        roles: [person, sport]                # functional: each (person, sport) → exactly one country
        source: explicit
        status: confirmed
        modality: alethic
        provenance: { csdp_step: 4, dialogue_turn: 30, user_quote: "One country per person per sport." }

  # Derived fact type
  - id: person_speaks_n_languages
    reading: "{Person} speaks {NrLanguages} languages"
    roles:
      - { object_type: person, role_name: person }
      - { object_type: nr_languages, role_name: nrLanguages }
    derivation: derived
    derivation_rule: "For each Person, nrLanguages = count(languageSpoken)."
    storage: computed
```

### Field-level rules

- **`id`**: required, lowercase, snake_case, unique (shared id space with object types — `semantic:id-unique`). Used by cross-fact-type role references in top-level constraints.
- **`reading`**: required. Halpin-style mixfix template. Object placeholders `{Type}` or `{Type:role}` map to roles by position; placeholder count must equal `len(roles)`, and each label before an optional `:role` suffix must match that role's object-type `id` or `name`. Matching case-folds and removes non-alphanumeric separators, so `{EmailAddress}` matches `email_address` while swapped or unrelated labels fail (`semantic:reading-placeholders`). When the placeholders match the roles in a different order, the diagnostic suggests a role order using the declared role names. For example, if the roles are `total` and `start`, a reading of `"{Date:start} has total {Integer:total}"` calls for `start` followed by `total`.
- **`inverse_reading`**: optional. The reverse-direction reading; Halpin notates these with `/` separators in the diagram.
- **`redact`**: optional boolean on a fact type. `true` selects every declared
  role of that fact type for report redaction; absent and `false` select none.
  Under `GND_DISCLOSURE=customer` the selected roles stay redacted and
  `--unredacted` is refused; under `internal` they are shown.
- **`depends_on`**: optional unique list of declared fact-type ids. It names upstream fact types for the requested occurrence-admission projection. An upstream and downstream occurrence connect only when they share a canonical identifying value in compatible reference roles; cycles are legal. This declaration is included in the full model digest but excluded from source-anchor vocabulary digests, which describe document-recognition vocabulary rather than admission policy.
- **`roles`**: required, ordered list. Order corresponds to placeholder order in `reading`.
  - **`object_type`**: required, must reference an existing `object_types[].id` (`semantic:role-ref`).
  - **`role_name`**: **required on every role** (GND divergence from the source spec's "optional unless ambiguous") — cross-references and the checker key on it. Role names must be **distinct within a fact type**, whatever the roles' object types (`semantic:role-names-distinct`) — the population loader compares a fact's supplied keys against the fact type's declared role-name set, so two roles sharing one name would shrink that set and make a fact filling only one of them structurally conformant.
  - **`redact`**: optional boolean. `true` selects this role for report
    redaction; absent and `false` select none. A role-level `false` never
    overrides a fact-type `true`. Redundant fact-type and role declarations are
    retained as declarations while their effective role coordinates are
    deduplicated.
- **`arity`**: optional. Defaults to `len(roles)`. Setting it explicitly is a cross-check that the reading and roles agree.
- **`objectified_as`**: optional. References an `object_types[].id`. The referenced object type should be an entity with `reference.mode: external`.
- **`objectification_independent`**: optional, default `false`. Maps to Halpin's `!` on the objectification.
- **`derivation` / `derivation_rule` / `storage`**: a fact-type rule takes **either** an opaque string (never interpreted, exactly as before) **or** the structured object arm. The structured arm, its named refusals, its stratification and its verify-the-claim stance have one normative home: [ORM++ — derived fact types](#orm--derived-fact-types).
- **`sample_population`**: optional array of role_name-keyed fact instances confirmed by the user (text-first extension, see below).
- **`constraints`**: optional list. Only constraint types from the inline set in the placement table above. Cross-fact-type constraints belong top-level.

### Self-referential and same-type fact types

Whenever the same object type appears in two or more roles of a single fact type, the (always-required) `role_name` values must be semantically distinct — `parent`/`child`, `manager`/`employee`, `stock1`/`stock2` — never mechanical duplicates. The role names disambiguate the roles in:

- The `reading` template (placeholder positions must agree with role order).
- Constraint `roles:` lists.
- Cross-fact-type role references.
- Checker output and population files (facts are keyed by role_name).

## Constraints — top-level (cross-fact-type and object-type scope)

```yaml
constraints:
  # External uniqueness (composite identifier across binary fact types)
  - type: uniqueness
    scope: external
    role_refs:
      # Reference the country and code roles so the SHARED State entity is the
      # anchor role of both fact types — the checker joins on shared anchor
      # object types; disjoint anchors would make the join undefined (unchecked).
      - { fact_type: state_in_country, role: country }
      - { fact_type: state_has_code, role: code }
    preferred: true                           # double-bar — this composite is the entity's preferred identifier
    source: explicit
    status: confirmed
    modality: alethic
    provenance: { csdp_step: 4, dialogue_turn: 22, user_quote: "Country plus state code identifies a state." }

  # Mandatory-disjunctive (inclusive-or)
  - type: mandatory-disjunctive
    role_refs:
      - { fact_type: visitor_has_passport, role: visitor }
      - { fact_type: visitor_has_license, role: visitor }
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Visitors must present at least one identity document."
    provenance: { library_entry: identity-document-required, matched_pattern: "visitor identity alternatives" }

  # Object-type value constraint (enumeration)
  - type: value
    object_type: gender
    allowed: ['M', 'F']
    source: explicit
    status: confirmed
    modality: alethic
    provenance: { csdp_step: 6, dialogue_turn: 25, user_quote: "Gender is recorded as M or F." }

  # Object-type value constraint (single range)
  - type: value
    object_type: age
    range:
      min: 0
      min_inclusive: true
      max_inclusive: false                    # max omitted → open-ended above
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Ages are non-negative."
    provenance: { library_entry: non-negative-age, matched_pattern: "Age value type" }

  # Object-type value constraint (multiple disjoint ranges)
  - type: value
    object_type: latitude_offset
    ranges:                                   # list form for multiple disjoint ranges
      - { min: -100, max: -20, min_inclusive: true, max_inclusive: true }
      - { min:   40, max: 100, min_inclusive: true, max_inclusive: true }
    source: user-supplied
    status: confirmed
    modality: alethic
    provenance: { added_at_step: 7d }

  # Role-scope value constraint (hybrid `object_type` + `role_ref` form)
  # Use when a generic primitive value type (e.g., Integer) appears in multiple
  # roles that each want different bounds. The `object_type` names the primitive
  # being constrained; `role_ref` narrows the scope to a specific role.
  - type: value
    object_type: integer                      # the primitive being constrained
    role_ref: { fact_type: inventory_quantity_on_hand, role: quantityOnHand }
    range: { min: 0, min_inclusive: true }
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Quantities on hand are non-negative."
    provenance: { library_entry: non-negative-count, matched_pattern: "quantityOnHand role" }

  # Subset
  - type: subset
    subset_role_seq:
      - { fact_type: person_smokes, role: person }
    superset_role_seq:
      - { fact_type: person_is_cancer_prone, role: person }
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Smoking implies cancer risk."
    provenance: { library_entry: smoking-cancer-risk, matched_pattern: "smoker and cancer-prone roles" }

  # Equality
  - type: equality
    role_seq_a:
      - { fact_type: patient_has_systolic_bp, role: patient }
    role_seq_b:
      - { fact_type: patient_has_diastolic_bp, role: patient }
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Blood-pressure readings come in pairs."
    provenance: { library_entry: paired-blood-pressure, matched_pattern: "systolic/diastolic role pair" }

  # Exclusion
  - type: exclusion
    role_seq_a:
      - { fact_type: person_is_married, role: person }
    role_seq_b:
      - { fact_type: person_is_widowed, role: person }
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Marital statuses are mutually exclusive."
    provenance: { library_entry: exclusive-marital-status, matched_pattern: "married/widowed role pair" }

  # Exclusive-or — partition over a population (inclusive-or + exclusion)
  - type: exclusive-or
    role_seqs:
      - [{ fact_type: academic_is_male, role: academic }]
      - [{ fact_type: academic_is_female, role: academic }]
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Recorded as exactly one of the two."
    provenance: { library_entry: binary-recorded-gender, matched_pattern: "male/female classification roles" }

  # External frequency
  - type: frequency
    scope: external
    role_refs:
      - { fact_type: student_enrolled_in_course, role: student }
      - { fact_type: student_enrolled_in_course, role: course }
    bound: { min: 1, max: 2 }
    source: user-supplied
    status: confirmed
    modality: alethic
    provenance: { added_at_step: 7d }

  # Value-comparison across fact types
  - type: value-comparison
    operator: ">="                            # < | <= | = | >= | > | !=
    role_a: { fact_type: project_ended, role: date }
    role_b: { fact_type: project_started, role: date }
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Projects end no earlier than they start."
    provenance: { library_entry: ordered-start-end, matched_pattern: "project start/end date roles" }

  # Object cardinality
  - type: cardinality
    scope: object
    object_type: president
    bound: { min: 1, max: 1 }
    source: user-supplied
    status: confirmed
    modality: alethic
    provenance: { added_at_step: 7d }

  # Role cardinality
  - type: cardinality
    scope: role
    role_ref: { fact_type: politician_is_president, role: politician }
    bound: { max: 1 }
    source: user-supplied
    status: confirmed
    modality: alethic
    provenance: { added_at_step: 7d }

  # Subtype partition (xor + exhaustive)
  - type: subtype-partition
    supertype: product
    subtypes: [physical_product, digital_product, subscription_product]
    exclusive: true
    exhaustive: true
    source: common-sense
    status: proposed
    modality: deontic
    rationale: "Product categories partition the catalog."
    provenance: { library_entry: product-category-partition, matched_pattern: "catalog product subtypes" }

  # Textual constraint (catch-all)
  - type: textual
    expression: "Each Employee who has Rank 'NonExec' uses at most one CompanyCar."
    formal_language: natural                  # natural | forml2
    formal_expression: null                   # optional FORML 2 syntax if available
    source: user-supplied
    status: confirmed
    modality: alethic
    provenance: { added_at_step: 7d }
```

### Cross-fact-type role references

The `{ fact_type: <id>, role: <role_name> }` tuple is the canonical cross-reference. Both fields are required. The combination must resolve — `semantic:cross-ref` checks that the referenced `fact_type.id` exists and that one of its roles has the matching `role_name`.

For self-referential or multi-occurrence fact types where the role name disambiguates two roles of the same object type, the role reference must use the disambiguating name (not the object-type name).

For reference identity in model and extraction rendering, GND first resolves
direct identities. For a composite identity it selects an anchored external
uniqueness marked `preferred`, `confirmed`, and `alethic` when one is present.
Ties compare the sorted `(fact_type, role)` pairs, then the original sequence,
in Unicode code-point order. Components are emitted in their declared order.
Without a qualifying declaration, the first anchored external uniqueness remains
the fallback. An unresolvable selected key is reported as unmatchable.
Relational key placement has its own
[requirements](#relational-mapping-rmap).

## Guarded constraints

`guarded` is GND's top-level conditional constraint family. Its `antecedent`
is a non-empty conjunction of positive atoms. Every atom binds exactly the
roles declared by its fact type; a bind value is either a scalar literal or a
`$`-prefixed variable. The four single consequents are `atom`, which
requires a fact, `comparison`, which compares terms, `absence`, which
requires an absent fact, and `exists`, which requires a joint witness for a
conjunction of atoms. A consequent can also use `any_of` over single
consequents. An exists-only
variable must occur in a positive exists atom. Every `exists.where` variable
must be bound by an antecedent or positive exists atom, and comparison operands
must have compatible resolved primitive types.

```yaml
- id: policy_limit_travel
  type: guarded
  modality: alethic
  source: explicit
  status: confirmed
  antecedent:
    - fact_type: expense_in_category
      bind: {expense: $e, category: "travel"}
    - fact_type: expense_has_amount
      bind: {expense: $e, amount: $a}
  consequent:
    comparison: {operator: "<=", left: $a, right: 2000}
```

The `atom` and `absence` consequent values use the same `{fact_type, bind}`
shape as each antecedent item. The comparison's `left` and `right` fields use
the recursive exact term shape defined under ORM++ derivations; atom bindings
remain scalar literals or variables. An `exists` consequent is an object with
non-empty `atoms` and optional non-empty `where`, whose items reuse the atom
and exact term-comparison shapes.

### Antecedent filters

A guarded rule can add non-empty `negate` and `where` lists alongside
`antecedent`. A negative entry is an atom. A where entry is a term comparison.
Every filter variable must be bound by a positive antecedent atom. A negative
atom with no variables tests the same existence condition for each binding.

A matching negative atom or a false where comparison excludes the binding.
A negative absence test requires a covered asserted or fully derived
relation, or an available calculated semiderived relation. A fully derived
relation uses its claimed rows, with consistency evaluated separately.
An uncovered or unavailable negative relation and an unavailable comparison
leave the binding unresolved unless another filter definitely excludes it.
An unresolved binding makes the guard unchecked. When every positive binding
is definitely excluded, the guard is vacuous. Existing positive-join vacuity
and positive-only disconnection checks apply before the filters.
A guarded rule has no output relation and adds no derivation dependency edge.
Relations read by the guard still have to satisfy the derivation stratification
rules that apply to their own definitions.


### Membership comparisons

Use `in` or `not in` with a term on the left and a list of 1 to 1,024 literals
on the right. The operators are available in a guarded comparison, an
existential `where` filter, and a derivation `where` filter.

```yaml
comparison: {operator: in, left: $status, right: ["A", "S"]}
```

All members must belong to one domain compatible with the left term. Integer
and floating-point spellings share exact numeric identity. Boolean values
remain distinct from numbers. Use `{date: YYYY-MM-DD}` for a calendar date
and `{duration_days: N}` for a duration. Those domains are distinct from
ordinary strings and numbers. Variables and functions may occur in the left
term, while list entries are literals. Duplicate members produce a warning.

`in` holds when the left value belongs to the list. `not in` holds when it
belongs to the same domain and is absent from the list. An unavailable or
incompatible left value leaves the comparison unknown. Existing value
comparisons and dynamic rule operators retain their respective operator sets.

Evaluation enumerates the antecedent's variable bindings. A literal must match
by scalar identity; a variable repeated within one atom or across atoms must
carry the same identity at every site. Multi-atom antecedents are joined by
shared variables using indexed joins. Their atom graph must be one connected
component; a disconnected graph is never cross-joined and reports `unchecked`
with reason `join-disconnected`. If any antecedent fact type is empty, the
constraint is `vacuous`. If all antecedent fact types are populated but no
binding matches, the constraint is a decided `pass` whose message says
`bindings=0`. Consequent evaluation, including literal interpretation and
undecidability, is per produced binding: with zero bindings no operand is
interpreted, so this decided pass takes precedence over consequent-level
`unchecked` outcomes.

For each binding, an `atom` consequent holds when a matching grounded fact is
present, and an `absence` consequent holds when none is present. Both use the
population as a closed world regardless of `covers`; this intentionally differs
from the coverage-omission rule for mandatory constraints. An `exists`
consequent first passes when there are zero antecedent bindings. Otherwise,
every exists relation must be listed in the source population's `covers`; an
omitted relation makes the result `unchecked`, never an assumed empty relation.
This includes a `semiderived` relation. To read its calculated rows without
claiming any, put the `exists` in an [`any_of`](#disjunctive-consequents).
Each antecedent binding must have one joint assignment satisfying every exists
atom and every `where` comparison. Disconnected exists components are
conjunctions evaluated under the named work ceiling, not refused as
`join-disconnected`. A reached candidate whose exact term is undefined makes
the whole result `unchecked`, even if another candidate satisfies the clause.
If no undefined term is reached, missing witnesses are reported using only
the antecedent binding variables.

A `comparison` consequent resolves variables from the binding, interprets a
literal in the opposite variable's resolved primitive domain, and uses the
checker's normal typed comparison semantics. A pair that cannot be ordered
reports `unchecked` with `values-not-comparable`; a literal whose borrowed
primitive cannot be resolved reports `unchecked` with
`literal-type-ambiguous`.

Any undecidable binding makes the whole guarded constraint `unchecked` and
takes precedence over otherwise violating bindings. Otherwise, violating
bindings produce `fail` for an alethic constraint or `warning` for a deontic
constraint; each is emitted as an ordered object in `offending_facts`, keyed by
the model's `$`-spelled variable names in first-introduction order. With no
violations the verdict is `pass`. Every non-vacuous guarded verdict message
includes the binding count.

### Disjunctive consequents

`any_of` is an ordered list of at least two alternatives. Each entry is one
`atom`, `comparison`, `absence` or `exists` consequent. Every alternative
reads the same antecedent binding. An existential alternative has its own
local variables and conditions. An alternative cannot read a sibling's local
variables. Nested disjunctions are invalid.

```yaml
consequent:
  any_of:
    - comparison: {operator: "=", left: $status, right: "D"}
    - exists:
        atoms:
          - fact_type: order_has_status
            bind: {order: $order, status: "P"}
          - fact_type: order_has_carrier_confirmation
            bind: {order: $order}
```

For a surviving antecedent binding, any true alternative satisfies the
rule. With no true alternative, an unknown alternative makes the binding
undecidable. If every alternative is false, the binding violates the rule.
Within an existential alternative, an undefined term reached in a local
candidate leaves that alternative unknown even when another candidate is
a witness. A true sibling can still satisfy the disjunction. Work exhaustion
makes the rule unchecked with `guarded-disjunction-work-limit`. If work
completes and any binding is undecidable, the rule is unchecked with
`guarded-disjunction-undecidable`. Unavailable semiderived inputs make the
affected alternative unknown. Available semiderived relations supply their
calculated rows to the disjunction.

A decided violation uses the ordinary offending bindings. With
`gnd check --guarded-diagnostics`, each offending binding also lists the
failed alternatives in declaration order, including any individually
unmatched existential atoms.


## Provenance and modality — every constraint carries

Every **active** constraint entry — inline or top-level — carries the same metadata fields. The `provenance` block's shape varies by `source`.

```yaml
- type: <constraint-type>
  # constraint-specific fields …
  source: explicit                            # explicit | sample | common-sense | llm-inferred | user-supplied | imported
  status: confirmed                           # proposed | confirmed
  modality: alethic                           # alethic | deontic — REQUIRED, never defaulted
  rationale: "Free-text explanation."         # optional for explicit; required for non-explicit sources
  provenance: { … }                           # source-specific structured pointer
```

**`modality` is REQUIRED on every active constraint.** This is a deliberate GND divergence from the source spec, which defaulted `modality: alethic` when omitted. In GND an omitted modality is a schema validation error — a model that doesn't say whether a constraint hard-fails (alethic) or warns (deontic) is ill-formed. Authoring-time *defaults by source* (which modality the authoring skill should **write**) are governed by the D-03 policy in [provenance-and-modality.md](provenance-and-modality.md) — that document is the single normative statement of the source taxonomy, the per-source provenance block shapes, and the modality-defaulting policy. The semantic validator warns (`semantic:modality-policy`) when an unconfirmed `llm-inferred` or `common-sense` constraint carries `modality: alethic`.

The only exception is `rejected_proposals`: entries there are archived proposals, not active constraints, and are schema-light — `modality` is NOT required on them.

Per-source provenance block shapes (summarized; normative statement in [provenance-and-modality.md](provenance-and-modality.md)):

- **`explicit`** — a `provenance` block is required. In text-conversation models it carries `csdp_step`, `dialogue_turn`, and (recommended) `user_quote`. The schema-recovery block shapes (`table`, `column`, `constraint_type`, `fk`, `check_expression`) are reserved for the Phase 4 recovery skill.
- **`sample`** — `rationale` and `provenance` required (e.g. sample size, observed values). Sample-derived constraints in text-first models stay `proposed` until user confirmation — Halpin populations are too small to auto-confirm.
- **`common-sense`** — `rationale` required (restating the matched library pattern in user-facing language); `provenance` carries `library_entry`, `matched_pattern`, `assumptions`.
- **`llm-inferred`** — `rationale` AND `provenance.rationale_world_fact` (non-empty) required. Without the world-fact citation the proposal is rejected at emission time.
- **`user-supplied`** — a `provenance` block is required (e.g. `added_at_step`, optional `user_note` / `user_quote`).
- **`imported`** (v2) — a claim carried in from another framework's artifact. `provenance` requires `framework`, `artifact`, `commit`, `sha256` and a verbatim `anchor`, and `reviewed_in` in addition once `status: confirmed`. The same block, and the same requirement, applies to an operation and to each of its obligations.

The `type`/`source`/`status`/`modality`/`rationale`/`provenance` block above is shared: an operation's preconditions and dynamic rules carry exactly these fields under exactly these per-source rules (`$defs/provenance_policy` in the meta-schema, referenced from both places rather than copied).

## Text-first extensions (text-conversation source.kind)

When `source.kind: text-conversation` — the kind GND's authoring skill produces — `provenance` blocks may include fields that trace each construct back to a dialogue turn:

```yaml
provenance:
  csdp_step: 1                                # which CSDP step emitted this (0-7, plus 7a-7f)
  dialogue_turn: 4                            # turn number in the conversation
  user_quote: "Each Movie has one canonical title in our catalog."   # the user's actual words
```

The `user_quote` field is recommended for `source: explicit` and `source: user-supplied` constraints; it makes the YAML auditable in dialogue terms.

Fact types in text-first YAMLs may also carry a `sample_population:` array — Halpin-style sample fact instances confirmed by the user at CSDP Step 1:

```yaml
fact_types:
  - id: person_born_in_country
    reading: "{Person} was born in {Country}"
    roles: [{ object_type: person, role_name: person }, { object_type: country, role_name: country }]
    sample_population:                        # 5-20 sample facts; keys are role names
      - { person: "John", country: "Australia" }
      - { person: "Mary", country: "Greece" }
    provenance: { csdp_step: 1, dialogue_turn: 4 }
```

The sample_population is rendered in the verbalization (see [verbalization-patterns.md](verbalization-patterns.md)) but is *not* used to auto-confirm sample-derived constraints — they stay `proposed` until user confirmation.

Note that `sample_population` (authoring-time examples embedded in the model) is distinct from a **population file** (a standalone document checked against the model) — the latter is specified in [population-format.md](population-format.md).

## Unattended source

A model authored with no human in the loop declares it, and then every claim it makes cites the
text it came from. This section is the rule family's one normative home; `gnd validate` enforces
it (`semantic:unattended-u1` … `-u8`, all errors) only when `source.mode` is `unattended`. Every
other model validates as before: the schema admits `provenance.spans` on an `induced` constraint
(whose provenance is otherwise closed), and outside this mode U7 refuses the key, so such a model
still exits 3.

```yaml
source:
  kind: prose
  mode: unattended
  reviewer: none                              # required: nobody confirmed anything
  documents:                                  # required, at least one
    - { sha256: <SHA-256 of the raw file bytes>, label: report.txt }
object_types:
  - id: customer
    # …
    provenance:
      spans: [{ document_sha256: <declared>, start: 120, end: 129, excerpt_sha256: <…> }]
```

A **span** is `{document_sha256, start, end, excerpt_sha256}` and nothing else (`$defs.source_span`).
`start` and `end` count **code points** of the NFC normalization of the document's strict UTF-8
decoding, as anchors do; `excerpt_sha256` is the SHA-256 of the UTF-8 encoding of that slice;
`0 ≤ start < end`; `document_sha256` names a declared document.

| Rule | Refused |
|---|---|
| U1 | `reviewer` absent or not `none`; `documents` absent, empty, or an entry that is not `{sha256, label}`; a root that includes a reviewed model and holds nothing of its own may omit `documents` (below) |
| U2 | any constraint, operation or obligation with `status: confirmed` |
| U3 | any constraint with `source: explicit` or `user-supplied` (also refused by U2 and the status/source rule) |
| U4 | an object type or fact type without a non-empty `provenance.spans` |
| U5 | a constraint without a non-empty `provenance.spans`, for every source except `common-sense`, which keeps its required `library_entry`, and `induced`, which cites its population evidence in its required `provenance.induction` block (spans either does carry are checked by U7) |
| U6 | `provenance.sample_spans` (a list of `{row, span}`) that does not name every `sample_population` row index exactly once, or names a row that does not exist |
| U7 | a span that is malformed, has `start ≥ end`, or names an undeclared document |
| U8 | an `alethic` constraint whose source is `sample`, `llm-inferred`, `common-sense` or `induced` |

`gnd validate MODEL --document PATH` (repeatable, optional) re-hashes every span over each supplied
document: a document whose SHA-256 is not declared (`unattended:document-undeclared`), a span whose
`end` is past the document (`unattended:span-out-of-range`) or whose excerpt digest differs
(`unattended:excerpt-mismatch`) exits 3. A model without the mode declares no document, so any
`--document` is undeclared. A document that is not strict UTF-8 (`unattended:document-unreadable`) or
exceeds 10 MiB exits 3; a missing path exits 66 and an unreadable one 74. Documents are read only
after the model validates, so an invalid model reports its own issues first. Spans over a declared
document that was not supplied are not re-hashed, and are counted. Messages carry paths, digests and
offsets, never document text.

The walk visits the spans of object types, fact types, constraints and sample rows; spans that an
operation or an obligation carries are neither checked by U7 nor counted. Each span the walk visits
counts as re-hashed or unchecked:

| Span | Counted as |
|---|---|
| its document was supplied and decoded, and its shape is valid (it then matches, mismatches or runs out of range) | re-hashed |
| its document is declared but was not supplied | unchecked |
| its document was supplied but is not strict UTF-8 (the run already exits 3) | unchecked |
| it is not a mapping, is malformed, or names an undeclared document (U7 refuses the model first) | unchecked |

When some span is unchecked, the run carries one entry, path `$.source.documents`, rule
`unattended:spans-unchecked`, message `N of M source spans were not re-hashed; supply every declared
document with --document`. It is a warning: the exit stays 0, or stays 3 when another issue is
present. `--require-documents` makes the same entry an error and the run exits 3; the entry is listed
after the walk's other issues. With the flag and no `--document`, every span is unchecked. Without
the flag and without `--document`, nothing is counted and the output is unchanged. The flag is a
no-op for a model without the mode, and is not combined with `--identity` (exit 64).

### An unattended root that includes a reviewed model

A version-5 root with `source.mode: unattended` may include a model that is not itself
unattended ([Model includes](#model-includes-version-5)), such as an owner-reviewed vocabulary.
The root's `source` governs, and U1 reads it as above. An element whose origin is an include keeps
its own `source`, `status` and `modality`:

- U2 to U6 ask nothing of it.
- U8 applies unless it is `confirmed`: an unconfirmed `sample`, `llm-inferred`, `common-sense` or
  `induced` claim stays refused as `alethic`, in whichever file it sits.
- A span it carries is the root's claim only when its `document_sha256` names a document the root
  declares. Such a span is checked by U7, re-hashed by `--document` and counted by
  `--require-documents`, as a root span is. Any other span it carries is read by no rule and is
  neither re-hashed nor counted.

Everything the root owns keeps every rule, including a constraint it attaches to an included fact
type through `fact_type_constraints`, and its operations and obligations (an include cannot declare
those). Diagnostics on included elements, the span walk's included, carry the `includes[ID]:`
prefix.

Such a root may wait for its first document. U1 does not require `documents` (absent or `[]`) while
the root declares at least one include and nothing of its own: no object type, fact type,
constraint (an attached one included), deontic note, operation, rejected proposal or reference
population, and no other section beside `version`, `model_id`, `source` and `includes`.
`reviewer: none` is still required. `gnd evolve` reads such a root, and the first round's
`source-document` add declares the first document, creating the list when it is absent. Once the
root owns one element, U1 is as above. An unattended model without includes always declares a
document.

What makes an included element exempt is the root's pin: the root names each include by id, path
and SHA-256, the owner authors the root, and a growth round cannot change a pin. GND checks the bytes
against the pin, and that the file is a standalone-valid model; it cannot check who wrote or
reviewed them. A host that can write both the root and an include can therefore carry any claim
through the include, `confirmed` and `alethic` ones included. That is a limit, not a control.

To show what each include carries, the text output of `gnd validate` on such a root prints one line
per include, in declaration order, after any warnings and before `OK:`:

```text
INCLUDE <id> sha256=<pin>: <n> object types, <n> fact types, <n> sample rows, <n> constraints (<n> confirmed, <n> alethic, <n> explicit or user-supplied), <n> deontic notes
```

The counts are what the included file declares; they list no element. The JSON payload of
`gnd validate` does not carry these lines (its variant is frozen); a reader of JSON sees the
`includes[ID]:` prefix on each issue's path. `gnd check` and `gnd judgments check` print no such
line: their reports bind the include set already, by the composed `model_digest` and by the root's
SHA-256.

## `rejected_proposals` — kept so future runs don't re-propose

Same shape as a regular constraint, but with `status: rejected` and two added fields. Schema-light: `modality` is not required (archived proposals, not active constraints).

```yaml
rejected_proposals:
  - type: ring
    fact_type: order_precedes_order
    variant: acyclic
    source: common-sense
    status: rejected
    rationale: "Library entry: precedes-acyclic."
    provenance: { library_entry: ring-precedes-acyclic, matched_pattern: "self-referential predecessor roles" }
    rejection_reason: "Domain explicitly allows reissues that point back to predecessors."
    rejected_at: "2026-05-04"
```

A future authoring run on the same domain reads `rejected_proposals` first and excludes those proposals from re-emission. The exclusion match is `(type, fact_type or object_type, variant or roles)` — exact rematch, not fuzzy.

## ORM+ v2 — operations

Version 2 adds exactly one optional top-level section, `operations:`, and changes nothing else. It exists so the conceptual model can also be the *requirements* document: an operation is a named state transition, and a feature is an operation.

**Version rule.** `version:` accepts `1`, `2`, `3`, `4` or `5`. A document carrying `operations:` MUST declare version 2, 3, 4 or 5 (a root `if/then` in the meta-schema; violating it is exit 3). Version 3 adds calendar terms; version 4 adds the reference populations described below. A `version: 2` document that declares no operations is behaviourally a v1 document — and every consumer feature-detects on `model.operations` being non-empty, never on `model.version`, so it stays one. Migration from v1 is: change `version: 1` to `version: 2`. Nothing else.

**Default snapshot mode ignores operations entirely.** `gnd check` over a population reads object types, fact types and constraints, exactly as it did before v2 existed. A v2 model's operations produce no verdict, no coverage entry, and no change to any exit band. Transition checking is a separate CLI arm. Explicit `--compiled-operations` snapshot activation is defined under [Compiled obligations](#compiled-obligations).

### The construct

```yaml
version: 2
operations:
  - id: <identifier>                # joins the ONE id namespace (below)
    reading: "…{Type}…{Type:param}…"
    parameters:                     # at least one; names distinct
      - { name: <identifier>, object_type: <object-type-id> }
    preconditions:                  # optional; conjunctive POSITIVE atoms only
      - id: <identifier>
        require: [ { fact_type: <id>, bind: { <role>: "$param" | <literal> } } ]
        source: … ; status: … ; modality: …          # all three REQUIRED
        provenance: { … }                            # per-source, as for constraints
    effects:                        # at least one; each exactly one of the three
      - create:  { object_type: <id>, param: <parameter-name> }
      - assert:  { fact_type: <id>, bind: { … } }    # EVERY role bound
      - retract: { fact_type: <id>, bind: { … } }    # omitted role = wildcard
    dynamic_rules:                  # optional; old-versus-new value comparison
      - id: <identifier>
        subject: { fact_type: <id>, value_role: <role>, bind: { … } }
        op: "<" | "<=" | "=" | ">=" | ">" | "!="     # new op old
        source: … ; status: … ; modality: …          # all three REQUIRED
    frame: { modality: alethic | deontic }           # REQUIRED, never defaulted
    source: … ; status: …           # the operation's own provenance; NO modality
    provenance: { … }
```

**Atoms are positive and conjunctive, and that is the whole language.** There is no negation, no comparison, no arithmetic, no aggregation and no disjunction. A `bind` value is either a literal scalar or `$param`, a reference to a declared parameter. Constraints that need more than this — a value-conditioned precondition like `amount <= limit`, or an absence precondition like "not already submitted" — cannot be written **as an operation precondition**; that is a stated limitation of this grammar, not an oversight. From v3 they have a home as top-level [`guarded` constraints](#guarded-constraints), whose consequent may be a comparison or an absence and which `gnd check` evaluates mechanically. Two caveats a reader reaching for that home needs: a guarded constraint states what must hold of a **population**, not what must hold before a step; and its absence consequent must be **ground**, so "no fact of this type mentions this subject, whatever its other roles hold" is still not expressible — carry the existence claim in its own fact type instead. Before v3 such rules remained advisory `textual` constraints, which is what earlier revisions of this paragraph said.

**A dynamic rule compares values, not text.** `Decimal` and `Rational` compare as numbers, however they are written: `10` is more than `2`, and `+01.50` equals `1.5`. `DateTime` compares by instant for `<`, `<=`, `>=` and `>`, and by its text for `=` and `!=`, as constraints do. A date-time with an offset and one without have no order: an ordered rule about the two is `unchecked`, with the reason `values-not-comparable`. Text and booleans compare as before: text by its characters, and `true` is more than `false`.

**Modality lives on obligations, never on the operation.** Each precondition, each dynamic rule, and the frame carries its own REQUIRED `modality`, because that is where a verdict attaches. The operation itself carries `source`, `status` and `provenance` but no modality: there is no such thing as "this operation failed", only "this obligation of this operation failed". An omitted `frame` block, or an omitted `modality` on any obligation, is a layer-1 rejection at exit 3 — the same never-defaulted rule [provenance-and-modality.md](provenance-and-modality.md) states for constraints.

**The frame grades per FACT TYPE.** A fact type touched in a walk only by operations declaring `frame: { modality: alethic }` has its undeclared deltas graded alethic; a fact type touched by any operation declaring `frame: { modality: deontic }` has them graded deontic, and the report names the responsible operation. There is no walk-level downgrade.

### Effect atomicity — why there is no `replace`

**A step's effects apply as a SET, and the intermediate invariant is checked afterwards.** No invariant is evaluated between two effects of one step. **Written order is not semantic**, and the equation below decides every case where two effects overlap. An earlier revision of this file stated an ordering rule that contradicted the equation and produced the opposite verdict on the same walk; the equation is the one normative account, and it lives here.

**The transition equation.** "As a set" decides nothing on its own, so the rule is stated in full:

1. **Every `retract` selector evaluates against S(i-1)**, never against a partially updated state, so effects within one step cannot observe each other and the order they are written in does not matter.
2. **All retracts apply before all asserts.** A fact both retracted and asserted in one step is therefore **PRESENT** in S(i) — which is exactly what makes retract+assert a replace, and why no `replace` primitive exists.
3. **Duplicate asserts and duplicate retracts collapse.** Asserting one ground fact twice yields one fact; two retracts selecting the same fact remove it once. Neither is an error.
4. **`create` mints nothing on its own** — it names an object type and a parameter, and the value comes from the step's bindings like every other parameter. Two creates of one object type in a single step must carry distinct values, and freshness is judged against S(i-1) **together with the step's own earlier creates**.
5. **No step aborts.** A failed precondition is reported and the step's effects still apply, so one pass reports every finding a walk contains and the computed final state corresponds to the trace as logged. The cost is real and stated: a computed state can contain a fact a precondition declared unreachable. `gnd check` audits a log; it does not execute a program and has nothing to roll back.

The consequence is the reason no `replace` primitive exists: a `retract` and an `assert` over the same fact type *within one step* already is a replace. Retracting `expense_has_status(expense=$e)` and asserting `expense_has_status(expense=$e, status="submitted")` in the same step never leaves the mandatory `expense` role unfilled, because there is no point at which the invariant is checked and only the retract has happened.

This rule was implicit before, and a reviewer reading the specification's own worked example — which retracted with no compensating assert — concluded the language was broken when only the example was. Hence the pin below.

### The worked example (pinned)

These bytes are the `operations:` section of `tests/fixtures/models/v2_worked_example.orm.yaml`, and `tests/test_model_v2.py` fails if the two ever differ or if `gnd validate` stops exiting 0 on that fixture. A specification example that cannot drift from the implemented language is worth more than a specification example that reads well.

```yaml
operations:
  - id: submit_expense_to_workday
    reading: "{Expense} is submitted to Workday as {WorkdaySubmission}"
    parameters:
      - { name: expense,    object_type: expense }
      - { name: submission, object_type: workday_submission }
      - { name: chain,      object_type: approval_chain }
    preconditions:                      # conjunctive POSITIVE atoms only
      - id: pre_approved
        require:
          - { fact_type: expense_has_status,
              bind: { expense: "$expense", status: "approved" } }   # literal binding OK
        modality: alethic
        source: explicit
        status: confirmed
        provenance: { csdp_step: 7, dialogue_turn: 44,
                      user_quote: "Nothing reaches Workday before approval." }
    effects:                            # applied as a SET, then the invariant is checked
      - create: { object_type: workday_submission, param: submission }  # caller mints the id
      - assert: { fact_type: expense_submitted_to_workday,              # every role ground
                  bind: { expense: "$expense", submission: "$submission" } }
      - retract: { fact_type: expense_has_status,                       # wildcards allowed
                   bind: { expense: "$expense" } }
      - assert:  { fact_type: expense_has_status,                       # the compensating
                   bind: { expense: "$expense", status: "submitted" } } # half of the replace
    dynamic_rules:                      # old-vs-new functional value comparison
      - id: status_must_change          # the subject must be a fact type THIS
        subject: { fact_type: expense_has_status,    # operation touches, or the
                   value_role: status,               # rule can never fire and
                   bind: { expense: "$expense" } }   # op-dynamic-untouched warns
        op: "!="                        # new op old; in < <= = >= > !=
        modality: deontic
        source: user-supplied
        status: confirmed
        provenance: { added_at_step: 7d }
    frame: { modality: deontic }        # REQUIRED, never defaulted. Grading is per FACT
                                        # TYPE: this operation's deontic frame makes the
                                        # fact types IT touches deontic, and never
                                        # downgrades another operation's alethic ones.
    source: explicit
    status: confirmed
    provenance: { csdp_step: 7, dialogue_turn: 44 }
```

Note `chain`: it is declared as a parameter even though the reading does not mention it, because the dynamic rule binds `$chain`. An operation reading is a sentence, not a role tuple — see the placeholder rule below.

### One id namespace

Object type ids, fact type ids, operation ids, and the OPTIONAL `id:` a constraint may now carry all live in **one** namespace, checked by `semantic:id-unique`. A duplicate across any two of them is exit 3.

```yaml
constraints:
  - id: one_email_per_customer          # optional, but stable
    type: uniqueness
    scope: external
    role_refs: [ … ]
    source: explicit
    status: confirmed
    modality: alethic
    provenance: { … }
```

Constraint ids are optional so no existing model breaks. A constraint without one is still addressable by position, and `gnd coverage` reports a positional address as **unstable** — position changes whenever a constraint is inserted above it, so a `covers:` entry naming one is a claim about a moving target.

### The `operations` reading rule

An operation's `reading` is a stakeholder sentence, not a verbalization of its complete parameter tuple. `semantic:op-reading-placeholders` therefore requires that every `{…}` placeholder resolve to exactly one declared parameter, and that no parameter be claimed twice — but it does NOT require that every parameter appear. This is deliberately weaker than the fact-type rule (`semantic:reading-placeholders`, a strict bijection with the role list), because a fact type's reading verbalizes the whole fact and an operation's does not.

A placeholder may name a parameter by the parameter's own name, by its object type's id, or by that object type's `name`; `{Type:param}` disambiguates when two parameters share an object type, exactly as `{Type:role}` does for fact types. **Both halves of the qualified form are checked**: `{Wrong:note}` is rejected even though `note` is a parameter, because a type label that does not name that parameter's object type is a claim about a different parameter, not a comment.

Resolution is by index, not by scanning the parameter list per placeholder. A model under the 10 MB input cap can declare tens of thousands of parameters and as many placeholders, and the scan made that document quadratic to load.

### What `population._model_digest` covers (A8)

`gnd.population._model_digest` is `sha256(repr(model.model_dump(exclude=MODEL_DIGEST_EXCLUDED_FIELDS)))` over the **loaded model object**, not over the YAML bytes. Two fields are excluded, and the exclusion set is a named constant in `gnd/population.py` so this statement and the code cannot drift:

| Field | Excluded because |
|---|---|
| `warnings` | Validation OUTPUT, attached after layer 2 ran. No checker verdict depends on it. |
| `operations` | **Default snapshot checking never reads it.** This digest's contract is "everything layer 2 validated *and the checker reads*", and a section outside that contract does not belong in it. |

Everything else — `version`, `model_id`, `source`, `object_types`, `fact_types`, `constraints`, `rejected_proposals`, `deontic_notes` — is covered, including nested content, so mutating a model in place after loading invalidates any population's validation marker against it.

Three consequences, each intended:

- **A v1 model's digest is unchanged by the existence of v2.** Adding `operations` to the loaded model without excluding it here would have changed the digest of every model ever authored, and every committed sidecar that records one.
- **Editing an operation does not invalidate a population.** Correct, because that population was never checked against the operation: default snapshot mode ignored it. Opted-in operation checks must be rerun when the operations change. A population and an operation make claims about different things.
- **A transition run needs a different claim over different bytes** — "these steps were authored against these operations" — and Phase 2's `steps.json` carries its own `operations_digest` for it, under the same exit-3 mismatch guard, rather than overloading this one.

Separately, the digest is *excluded from a report's constraint verdicts*, so "a v2 model with operations produces a byte-identical snapshot `CheckReport` to the same model with `operations` stripped" holds for default checking: nothing inside that default verdict body varies with it.

It is no longer private, though. `src/gnd/report.schema.json` has four closed arms. Report `schema_version` 3 and 4 are frozen and forbid `model_digest` — a report written before model binding existed must keep the bytes it was written with. Versions 5 and 6 require it: `gnd.transition.model_digest` over the loaded model, emitted immediately after `model` in every version 5 or 6 payload. A `validate` payload and any `check`/`verify` payload emitted before the model loads stay on a frozen version and carry none. One published identity, in one place, so a consumer never has to decide which of two spellings it is looking at.

The reason is that a path is a coordinate, not an identity. Two different models can occupy one path over time, and one model can be read from two paths, so a report naming only `model` cannot answer "which model produced this". A digest can, and a consumer comparing digests can refuse evidence about the wrong model instead of quietly aggregating it.

### Model identity (canonical, versions 1 and 2)

**This subsection is the one normative home of the canonical model identity.**
`gnd.values.model_identity` implements it and `gnd validate MODEL --identity`
prints it; everything else cites this text.

The `model_digest` above is a digest of Python's `repr`, which a caller outside
Python cannot recompute. The **model identity** is a digest a caller can
recompute: `sha256` over a canonical JSON document, written `sha256:<64 lowercase hex>`.

1. **The document.** The *loaded* model — defaults filled in, exactly as
   `gnd validate MODEL --identity` prints it on its second line — not the
   YAML or JSON bytes. For a model **without** reference populations
   (`reference_populations` absent or `[]`) it is **version 2**:
   `{"identity_version": 2, "model": M}`, where `M` is the loaded model with
   `warnings`, `operations` and `reference_populations` removed. A model
   **with** reference populations has **version 1** only:
   `{"identity_version": 1, "model": M1, "reference_populations": R}`, where
   `M1` is the loaded model with `warnings` and `reference_populations`
   removed (its `operations` are kept) and `R` is the declarations, each
   with its `fact_types` sorted, sorted by `id`. A model has exactly one of
   the two versions.
2. **The bytes.** UTF-8. Objects with their keys sorted by Unicode code
   point; `,` and `:` as separators, with no whitespace anywhere; one `\n`
   at the end. Strings are escaped as JSON requires and nothing more: `"` as
   `\"`, `\` as `\\`, U+0008, U+0009, U+000A, U+000C and U+000D as `\b`,
   `\t`, `\n`, `\f`, `\r`, the other characters below U+0020 as `\u00XX`
   with lowercase hex; every other character, non-ASCII included, is written
   literally. Integers are written in decimal. A number that is not an
   integer in the model is written in the shortest decimal form that reads
   back as the same IEEE 754 double, always with a fraction or an exponent:
   `1.0`, `200.0`, `-0.0`, `2.5`, `0.30000000000000004`; scientific form,
   when the decimal exponent is below -4 or at least 16, with a signed
   exponent of at least two digits: `1e+16`, `1e-05`, `5e-324`.
   `1` and `1.0` are different values and give different identities.
   `true`, `false` and `null` as such. These are exactly the bytes every
   other canonical digest in GND uses (`operations_digest`, the recorded
   `*_sha256` values).
3. **Dates and times.** A date, time or datetime *value* — what an unquoted
   YAML timestamp loads as — is written as text, spelled exactly: a date as
   `YYYY-MM-DD`; a time as `HH:MM:SS`; a datetime as the date, `T`, then the
   time. Microseconds, when not zero, follow the seconds as `.` and exactly
   six digits (`10:20:30.500000`). An offset, when the value has one, follows
   as `+HH:MM` or `-HH:MM`, UTC as `+00:00` (never `Z`); a value without an
   offset has none. A *quoted* value is a string and is written as written,
   so quoting a date (`"2025-01-01"`) gives the same identity, but quoting
   `2025-01-01T00:00:00Z` does not: unquoted, it is written
   `2025-01-01T00:00:00+00:00`.
4. **What it does not cover.** Version 2 leaves out `operations`, which
   `operations_digest` binds, so a model whose only change is its operations
   keeps its version-2 identity; version 1 covers them.
5. **Refusals.** A model that has no canonical document is refused with
   `model:identity-unrepresentable`, never coerced: a string that is not
   valid Unicode (a lone surrogate written as a JSON escape), a mapping key
   that is not a string, a value outside strings, numbers, booleans, null,
   dates, lists and mappings, or nesting deeper than the writer can follow.
   `gnd validate --identity` exits 3 on one. A verifier that meets a refusal
   matches such a model by its legacy `model_digest` only, and never reports
   the refusal as a mismatch.
6. **The legacy identity is unchanged.** `model_digest` (`legacy-repr`) is
   still what reports, `validate --trace` and generated plans carry. A
   supplied pin (a steps file, a sidecar, a certificate) may name either
   identity; see "Three digests, three bases" for where each is accepted.
7. **Test vectors** (`tests/fixtures/rof3-model-identity/`, which also holds
   each document):

   | model | version | identity |
   |---|---|---|
   | `plain-small` | 2 | `sha256:e4c1249e78ed5bf7ea57517fb93dd19adde1281de10207d7d4cabd70e7707a90` |
   | `floats` (`1.0`, `200.0`) | 2 | `sha256:66b5ae67550f2df0664b6afb1d31265c675bc86d16ebff041823873eeedf1e59` |
   | `reference` | 1 | `sha256:fab46dd5bddbf385c6984f5c445240b9308de53d3749fb54fe9e8a356961cc3b` |

To recompute one: `gnd validate MODEL --identity | sed -n 2p | shasum -a 256`
prints the hex on line 1.

## ORM++ — derived fact types

**This section is the one normative home for structured derivation rules.** The
loader implements it (`semantic:derivation-*` in `src/gnd/model/_validation.py`); the plan
and the skills cite it; nothing restates it.

An **asserted** fact type holds what somebody claimed. A **derived** fact type
holds what *follows* from other facts. Before v5.0 the model could only
*mention* a derivation — `derivation_rule` was an opaque string no tool ever
interpreted, and it still may be. v5.0 adds a second, machine-shaped arm.

### The two arms

`derivation_rule` takes **either** a string **or** an object:

- **string** — the pre-v5 opaque form. Never interpreted, never executed. Its
  meaning is unchanged, and a rule needing something the object arm has no
  syntax for (disjunction, window functions, or unsupported aggregate forms)
  stays a string and stays
  opaque. This is the honest outcome, not a silent one.
- **object** — the structured form below.

```yaml
- id: book_is_eligible
  reading: "{Book} is eligible for {Person}"
  roles:
    - { object_type: book, role_name: book }
    - { object_type: person, role_name: person }
  derivation: derived            # or semiderived
  storage: computed              # a structured rule computes; `stored` contradicts it
  derivation_rule:
    body:                        # conjunction of POSITIVE atoms
      - { fact_type: person_likes_genre, bind: { person: "$p", genre: "$g" } }
      - { fact_type: book_has_genre, bind: { book: "$b", genre: "$g" } }
      - { fact_type: book_has_score, bind: { book: "$b", score: "$score" } }
    negate:                      # optional; negation as failure
      - { fact_type: book_flagged, bind: { book: "$b" } }
    where:                       # optional; exact comparisons
      - { operator: ">=", left: { fn: abs, args: ["$score"] }, right: 1 }
    head:                        # this fact type's OWN declared roles
      book: "$b"
      person: "$p"
```

`body`, `negate`, `where`, and `head` are the base keys; Phase 4 also admits
`aggregate` as described below. Atoms reuse the same
shape guarded constraints use, and variables the same `$name` spelling — there
is no second atom language and no second variable notation. A `where` item has
`operator`, `left`, and `right`; the operator is one of `<`, `<=`, `=`, `>=`,
`>`, or `!=`.

From v7.0, a structured rule may instead declare nonempty `clauses`. Each
clause has a nonempty positive `body`, optional `negate` and `where`, and a
head. There are two exclusive spellings: one root `head` shared by all clauses,
or a `head` in every clause. A per-clause head may use different terms but
must cover the same declared roles and bind each variable in its own positive
body. Root `body` and `negate` cannot accompany `clauses`, and mixed head
placement is refused. Root `where` and `aggregate`, when present, apply to
each clause independently. The legacy single-clause object is unchanged.
Every clause projects separately; its canonical tuples are then unioned.

The recursive term shape is shared by derivation `where` operands, derivation
head values, and guarded-comparison operands. A term is a scalar literal, a
`$variable`, or `{fn: <name>, args: [...]}`. The closed function table has two
tiers. The **exact tier** (Phase 3): `add(a,b)`, `sub(a,b)`, `mul(a,b)`,
`neg(a)`, `abs(a)`, and `mod(a,b)`, evaluated with exact rational arithmetic
internally. `mod(a,b)` is floor-mod, defined as `a - b * floor(a / b)`, so
`mod(-1,30) = 29` and `mod(1,-30) = -29`. The **float tier** (Phase 5):
`div(a,b)`, `sqrt(a)`, `round(a,digits)`, `floor(a)`, `ceil(a)`, and
`haversine(lat1,lon1,lat2,lon2)`, evaluated with IEEE-754 binary64 semantics.
`haversine` uses mean earth radius 6371.0088 km and returns kilometres.
Booleans are never numeric.

A function-valued head must be statically Integer-valued **or** wrapped in an
outer `round(term, digits)` call; `floor` and `ceil` are the one exception,
because their range is always exactly Integer-representable and may bind a
head directly with no `round` wrapper. `round`'s stored value is the binary64
nearest the rounded decimal — correctly rounded, ties to even. A float head is
carried as an ordinary binary64 scalar, identity-tokened the same way any other
number is. `round` does not produce a `Decimal` or `Rational` value: those two
primitives are opt-in wire scalars of their own, carried as quoted text, and a
role declares them.

Every function has a named undefined case rather than an exception or a
silent value: `mod` by zero (`term:mod-zero`), `div` by zero
(`term:div-zero`), `sqrt` of a negative operand (`term:sqrt-negative`), a
`haversine` coordinate outside `[-90,90]`/`[-180,180]`
(`term:haversine-coordinate-range`), an exact value past the evaluator's
node/width budget (`term:exact-value-too-wide`), and a value that would
overflow binary64 during a float-tier conversion or arithmetic step
(`term:float-overflow`). Each reports the relation `unchecked` with the exact
reason and binding, never a crash, a null, or a silently fabricated value.

### Exact aggregates in derivation bodies

A structured derivation may additionally carry one `aggregate` object:

```yaml
aggregate: { fn: sum, of: "$rb", over: ["$sample"], as: "$sum" }
```

`fn` is one of `count`, `sum`, `min`, `max`, or `avg`; `of` is the same exact
term language; `over` is a non-empty, ordered list of positive body variables;
and `as` is a fresh result variable. The group key is exactly the set of
positive variables read by the head other than `as`. A contribution is distinct
by the ordered `over` binding paired with its evaluated `of` value. Thus two
different `over` bindings with equal values both contribute, while duplicate
proof paths for one pair do not.

Only non-empty body groups exist, unless a `count` declares a `domain` atom:
then every domain member has a group, and a member with no contribution
counts 0. `count` is Integer and accepts any scalar `of`. The other functions
accept these input kinds:

| Input kind of `of` | `sum` | `min`, `max` | `avg` |
|---|---|---|---|
| Integer | Integer | Integer | exact rational, see below |
| Decimal, Rational | the input kind | the input kind | Rational |
| Float, Number | the input kind | the input kind | Float for Float, otherwise Number |
| Date, DateTime | refused | the input kind | refused |

Any other input kind, and `sum` or `avg` over a Date or a DateTime, is refused
at validation (`semantic:aggregate-input-type`).

An Integer `avg` is an exact rational, usable directly in a post-aggregate
`where` comparison, and admitted into a head only through an outer
`round(term, digits)` call (Phase 5) — a bare Integer `avg` result in any head
shape, wrapped or not, is refused (`semantic:aggregate-head-needs-round`).
Float and Number aggregates operate on the exact ratios of the presented
values and round once at the result. Decimal, Rational, Float and Number
aggregates admit up to 10,000 candidate body bindings and require each
intermediate numerator and denominator to fit in 4,096 bits.

`min` and `max` over a Date compare calendar days. Over a DateTime they compare
instants, not text: `2026-10-21T07:45:00+00:00` is later than
`2026-10-21T08:30:00+01:00`. The result is one of the inputs, with its text
unchanged, and a head binds it only to a role of the same primitive
(`semantic:derivation-head-term-type`). When several inputs of a group denote the same instant, the result
is the one whose text sorts first by code point, so row order cannot change it.
A group that holds both a value with a UTC offset and a value without one has
no order: the relation is unavailable with reason `aggregate:mixed-offset`,
reported `unchecked`.

Runtime order is body join, negation, aggregate, `where`, head, then relation
publication. An unavailable `of` makes the whole relation unavailable; it
never drops only that group.

The normative aggregate order is:

1. Join positive body atoms over asserted-plus-computed facts.
2. Apply the rule's negated atoms to those bindings.
3. Evaluate `of` exactly and read the ordered `over` tuple for each survivor.
4. Form each group key from the variables read by the head other than `as`.
5. Within each group, deduplicate by `(ordered over tuple, evaluated of value)`.
6. Apply the named aggregate to those distinct contributions.
7. Bind `as`, retain only group variables plus `as`, then evaluate post-aggregate
   `where` comparisons in written order.
8. Evaluate the head and publish the relation once.

To filter inputs before aggregation, use two rules. For example, to sum only
positive samples, derive `positive_sample` with the original body and a
`where` comparison of `$rb > 0`, without an aggregate. Its head must carry
`$sample`, `$rb` and any group variables. In the second rule, bind those
variables from `positive_sample` and apply the `sum` above. A `where` in
the second rule can test `$sum` and the group variables.

For example, two samples with equal resource-block values still add twice when
their `over` sample identities differ. A non-injective `of` such as
`mod($rb, 2)` likewise retains two different sample identities even if both
evaluate to zero; duplicate proof paths for one sample/value pair add once.
An empty body produces no group and never a fabricated `count: 0` row, unless
the `count` declares a `domain`. To
describe scenarios with no samples without one, derive a lower-stratum
`scenario_has_sample` relation from observations, then derive
`zero_sample_scenario` from a catalog body with `negate` on
`scenario_has_sample`.

`mod(x,0)` makes the entire derived relation unavailable with
`term:mod-zero`; it never drops one row or substitutes null. Every upper
stratum and consumer is also `unchecked`. The evaluator caps a term at 256
nodes, depth 32, and 65,536 numerator or denominator bits. Structural cap
violations are model refusals; an evaluated value over the bit cap is
`term:exact-value-too-wide`.

### What is refused, and why

**The object arm is CLOSED in the meta-schema**, because a published schema
must not accept what the product refuses: third parties author models against
this file, and a rule it calls valid must be one GND loads. An unknown key, a
missing `body` or `head`, and a malformed term are refused
at layer 1 — and the loader **enriches that `oneOf` failure with the offending
key**, so the message still names the construct rather than reporting only that
the value matched neither arm.

The layer-2 rules own everything a schema cannot express — safety, range
restriction, type compatibility, acyclicity — and run in a fixed **precedence:
reference errors, then shape errors, then graph errors**, so a document
carrying two defects reports the one that explains the other first. Those of
them that duplicate a schema check remain as **defense in depth** for callers
that build a document in process and never pass layer 1.

| rule id | refuses |
|---|---|
| `semantic:derivation-term-ref` | an atom naming an undeclared fact type, or a role its fact type does not declare — head roles included |
| `semantic:derivation-rule-shape` | an unadmitted key (including `sum` and `or`), a missing/empty/non-list body, a non-mapping atom or comparison, a non-mapping or empty head, a rule on `derivation: asserted`, `storage: stored`, or a fact type with no roles |
| `semantic:aggregate-shape` | a malformed aggregate object, `over`, result variable, or value term |
| `semantic:aggregate-function` | an aggregate function outside the closed `count`, `sum`, `min`, `max`, and `avg` set |
| `semantic:aggregate-of-unbound` | an `of` term that reads a variable not bound by the positive body |
| `semantic:aggregate-over-unbound` | an `over` variable not bound by the positive body |
| `semantic:aggregate-over-duplicate` | a duplicate variable in the ordered `over` contribution identity |
| `semantic:aggregate-as-not-fresh` | an `as` result variable already used by the body, `over`, or `of` term |
| `semantic:aggregate-input-type` | an input to `sum` or `avg` that is not Integer, Decimal, Rational, Float or Number, or an input to `min` or `max` that is none of those and not Date or DateTime |
| `semantic:aggregate-where-scope` | a post-aggregate comparison reading outside the group key and aggregate result |
| `semantic:aggregate-head-scope` | a head term reading outside the group key and aggregate result, including an unbound group variable |
| `semantic:aggregate-head-needs-round` | an Integer `avg` result read by a head term whose outer function is not `round` — bare or nested alike |
| `semantic:derivation-structured-on-object-type` | a structured rule on an **object type** — derived subtypes and computed rosters are out of scope in this version |
| `semantic:derivation-role-claim` | an atom omitting a declared role of its fact type |
| `semantic:derivation-head-role-claim` | a head omitting a declared role of the fact type it derives |
| `semantic:term-function-name` | an unknown function, from either tier |
| `semantic:term-function-arity` | a function with the wrong arity, or `round`'s digit argument not statically Integer |
| `semantic:term-argument-type` | a nonnumeric function argument |
| `semantic:term-non-finite-number` | a non-finite numeric literal that evaluation cannot represent |
| `semantic:term-node-budget` | a recursive term exceeding the fixed node budget |
| `semantic:term-depth-budget` | a recursive term exceeding the fixed depth budget |
| `semantic:term-shape` | a term mapping outside the closed `{fn,args}` shape |
| `semantic:term-unbound` | a nested head variable not bound by the positive body |
| `semantic:derivation-head-term-type` | a head term incompatible with its declared role |
| `semantic:derivation-head-needs-round` | a non-Integer computed head whose outer function is an **exact-tier** function (add/sub/mul/neg/abs/mod) and is not `round` |
| `semantic:derivation-float-head-unquantized` | a non-Integer computed head whose outer function is a **float-tier** function (div/sqrt/floor/ceil/haversine) and is not `round` — `floor`/`ceil` are exempt, since their range is always Integer |
| `semantic:derivation-term-unbound` | an unbound `where` variable |
| `semantic:term-comparison-type` | incompatible `where` comparison operands |
| `semantic:derivation-head-unbound` | **range restriction**: a head variable no positive body atom binds |
| `semantic:derivation-negate-unbound` | **safety**: a negated variable no positive body atom binds |
| `semantic:derivation-body-component-unused` | a connected body component binding no head variable |
| `semantic:derivation-term-type` | a variable joining roles whose object types share no ancestor — the same compatibility predicate `semantic:op-term-type-compat` uses |
| `semantic:derivation-opaque-dependency` | a structured rule reading a fact type whose derivation is an opaque string |
| `semantic:derivation-unstratified` | a negative or aggregate dependency edge inside an SCC; the finding names that edge and cycle |
| `semantic:derivation-recursive-value-invention` | a computed function-valued head inside a positive recursive SCC |
| `semantic:derivation-effect-on-derived` | an operation effect asserting or retracting a structured `derived` fact type — a fully derived extension is a computed view, never operation-owned state |
| `semantic:derivation-effect-on-semiderived` | an operation effect asserting or retracting a structured `semiderived` fact type — Phase 2 preserves authored surplus but does not let an operation mutate that claim surface |
| `semantic:derivation-dynamic-dependency-incomplete` | a structured extension whose transitive asserted dependency closure cannot be classified completely — selective refresh fails closed rather than guessing |

### Disconnected bodies are legal — deliberately

A guarded *antecedent* refuses disconnection at evaluation time
(`join-disconnected`), because a disconnected antecedent is almost always an
authoring slip. A rule *body* is different: "a minor person and a flagged book"
is a genuine cross product and a genuine business rule, and the head's own arity
is what makes it well-formed. What is refused is weaker and more precise — every
component must **feed the head**. A component whose variables never reach the
head is an "if anything exists anywhere" guard, not part of the derived fact.

### Structured derivations during transitions

For each structured fact type, GND follows positive and negated rule
dependencies transitively to asserted leaves. A complete extension is
**static** when no operation can touch a leaf and **dynamic** otherwise. An
incomplete closure is refused before evaluation. Effects may name neither a
structured `derived` nor a structured `semiderived` fact type.

A transition's durable state remains asserted facts only. Let `A(i)` be that
durable state and `E(i)` the computed structured view. Initial `E(0)` is
computed once. For each step `i`, this order is normative:

1. evaluate preconditions against `A(i-1) + E(i-1)`;
2. apply effects to produce `A(i)` and grade asserted-subject dynamic rules;
3. select every dynamic head whose complete asserted dependency closure
   intersects the operation's touched set;
4. refresh exactly those heads in dependency order, retaining every other row
   from `E(i-1)`, to produce `E(i)`;
5. report the identity-set delta `E(i-1) -> E(i)` as per-step
   `derived_changes`;
6. grade structured-subject dynamic rules only when their dependency closure
   was touched and their grounded old/new subject differs;
7. re-load and check the synthetic intermediate `A(i) + E(i)` without treating
   its computed rows as a claimed extension; and
8. retain only `A(i)` as durable state for the next step.

Static heads are never refreshed. A later step reads the prior step's refreshed
view. Plan-mode `computed_post` contains ordinary asserted facts plus preserved
authored semiderived surplus, never generated derived rows. A declared post's
dynamic derivation claims are compared with the extension computed from the
validated asserted final state, so changing only the declared post's dependency
cannot self-justify its claim. Static post claims retain their independent
snapshot behavior.

Before evaluation, every selected or read dynamic head and every asserted leaf
in its transitive closure must appear in the supplied populations' `covers`.
An incomplete cover is refused as `transition:dynamic-derivation-coverage`.

The cost is stated rather than hidden: such a rule's computed extension is the
product of its component sizes, and the bound is over **intermediate component
joins**, not over the projected output.

### Scalar and tuple identity

Evaluation uses the `gnd-identity-json/1` identity codec. This table is the one
normative definition; implementations and independent oracles cite it rather
than restating it.

| Declared primitive | Admitted runtime value | Canonical token payload |
|---|---|---|
| `String` | `str` | `["string", value]` |
| `Integer` | `int`, excluding booleans | `["number", [numerator, denominator]]` |
| `Float` | finite integer or float, excluding booleans | the same reduced numeric payload |
| `Number` | finite integer or float, excluding booleans | the same reduced numeric payload |
| `Date` | validated ISO date string | `["string", value]` |
| `DateTime` | validated ISO datetime string | `["string", value]` |
| `Boolean` | boolean | `["boolean", value]` |
| `Binary` | validated string | `["string", value]` |

The denominator is positive and the fraction is reduced. A float contributes
its exact `as_integer_ratio()` value, so `1`, `1.0`, and positive or negative
zero share numeric identity while `true` remains distinct from `1`. The token
is UTF-8 JSON with `ensure_ascii=false` and separators `(',', ':')`. Tuple
identity is the ordered JSON array of scalar token payloads. Rows sort by those
UTF-8 bytes, which makes projection deduplication and witnesses independent of
Python hash order. Null, NaN, and infinities are not population scalars and
have no token.

### Stratification

Edges run **body/negate → head** and retain their positive, negative, or
aggregate polarity per clause. The graph is condensed into strongly connected
components (SCCs). A positive SCC is admitted, including a self-loop. A
negative or aggregate edge within its own SCC is refused as unstratified;
those edges may read only a completed lower SCC. SCCs are evaluated dependency
first, with stable fact-type-id ties. Inside a positive SCC, computed relations
start empty and all clauses repeatedly read the preceding complete relation
snapshot. Newly projected canonical tuples are unioned until no tuple is added:
this is the least fixpoint. Every head variable is bound by its own positive
body, and recursive computed head functions are refused, keeping the active
domain finite. An upper SCC reads the completed lower extension, never its
supplied claim.

Negation is **negation as failure** under the absolute closed world this
document already describes for the guarded family's `absence` consequent.

### Evaluation and claim comparison

> **The checker verifies a claimed derived extension. It does not become a
> generator.**

A population's rows for a structured derived fact type are a **claim**. The
checker first freezes asserted relations, evaluates structured rules in the
dependency-first order above, and never publishes the computed relations.
Positive atoms use identity joins; disconnected body components form their
declared product; safe negated atoms use closed-world non-existence; the head
projects in declared role order and deduplicates by tuple identity.

Every structured extension is computed even when its fact type is absent from
`population.covers`, because a higher stratum can still read it. Higher rules
always read computed lower structured extensions, for both `derived` and
`semiderived`; a claimed surplus never feeds an upper rule.

Comparison is one alethic obligation per fact type:

| Kind and coverage | Required relation | Result |
|---|---|---|
| listed `derived` | claimed set equals computed set | missing rows are `derived-extension-incomplete`; surplus rows are `derived-extension-unsound` |
| listed `semiderived` | computed set is a subset of the claim | missing rows are incomplete; claimed surplus is legal |
| unlisted structured rule | no claim was made | `unchecked`, reason `derivation-not-covered` |
| listed opaque string rule in a mixed structured model | no extension can be computed | `unchecked`, reason `derivation-rule-opaque` |

#### Opaque cells in structured derivations (v7.0 Phase 4)

A loader-admitted version-2 opaque cell denotes an unknown value of its role's
declared primitive. Its label is an explanation, never a scalar identity or an
equality key. The evaluator retains its source coordinate internally as a
finite wildcard. It computes two relations in each SCC of the stratification
above: **must** tuples proved by definite evidence, and **may** patterns that
can match some admitted completion. Definite membership takes priority over
possible membership. A tuple outside all may patterns is **out**; a tuple in
may but not must is **unknown**. The same SCC loop grows both relations to a
fixpoint. No scalar is invented to stand in for the unread cell.

A positive join involving a wildcard may provide a possible proof, but never a
definite equality proof. A negated lower relation is definite only when its
possible relation has no compatible tuple; it is possibly satisfied when its
definite relation has no matching tuple. An uncertain aggregate contribution,
group key, comparison operand, or computed head remains possible rather than
becoming a definite scalar. An exact term failure remains a distinct
unavailability reason.

For a covered `derived` head, a definite unclaimed tuple is incomplete, a
claimed tuple outside may is unsound, and a claimed unknown tuple is
`derived-extension-unresolved`. For `semiderived`, definite missing tuples are
incomplete and out surplus is legal; the owner-approved Phase 4 contract still
reports a claimed unknown tuple as unresolved. One verdict may carry definite
incomplete, definite unsound, and unresolved findings in that order. A verdict
with a definite finding is `fail`; unresolved alone is `unchecked` with reason
`derived-unknown`. Unknown tuples with no claim create no finding. A definite
failure takes band 1 before any unresolved band 4 result.

The exact unresolved finding and reason are emitted only by an
admission-requested schema-10 check. No-admission schema 7/9 retains its
coarse `opaque-value` projection. A constraint that actually depends on an
unknown derived row is unchecked unless a definite failure already decides
it. A grounded walk precondition with possible-only membership is unchecked
with `derived-unknown`; audit effects still apply, and dynamic refresh carries
the possible relation to the next step.

Coverage dispatches before rule-arm dispatch. Empty computed plus empty listed
claim is `pass`, never `vacuous`. A row can carry both findings, always
incomplete before unsound, but remains one obligation. Alethic failure selects
band 1; an unchecked derivation selects band 4 unless band 1 already wins.

Constraints run exactly once, after every extension and comparison, in their
original model order. They read a separately allocated view: listed structured
`derived` fact types expose their claims; unlisted structured `derived` fact
types expose an empty relation; structured `semiderived` fact types expose the
computed relation. Opaque and asserted fact types retain their population rows.
Thus a bad derived claim remains visible to constraints, while an unlisted
stored row and a legal semiderived surplus cannot satisfy one.

## Walks — `steps.json` and transition evaluation

A model's operations describe what MAY happen. A **walk** claims what DID: an ordered list of
operation invocations that carried a population from a pre-state to a post-state.

    gnd check MODEL --pre PRE --steps STEPS.json --post POST

This is the one normative account of the format and the evaluation. The schema lives beside this
file as `steps.schema.json`, vendored byte-identically into `src/gnd/schema/`.

### The document

```json
{ "steps_schema": 1,
  "model": "model.orm.yaml",
  "model_digest": "sha256:…",
  "operations_digest": "sha256:…",
  "pre_digest": "sha256:…",
  "steps": [ { "op": "approve_expense",
               "bindings": { "expense": 41, "approver": "alice" } } ] }
```

Step identity is the **1-based index**. Bindings supply **exactly** the operation's declared
parameters — no more, no fewer — and each value is type-checked against its parameter's object
type by the same predicate table that decides whether a value may sit in a population. One type
discipline: a walk cannot bind a value the checker would refuse in the data.

### Three digests, three bases, and why they differ

| field | basis | reason |
|---|---|---|
| `model_digest` | the loaded model object, as `population._model_digest` computes it. A supplied `model_digest` may name either identity: this legacy value or the model's canonical model identity (below) | the same function a population's validation marker uses, so a population and a walk agree by construction about what "this model" means |
| `operations_digest` | canonical JSON over the raw `operations` section, before compilation | `model_digest` deliberately EXCLUDES operations (A8), so it cannot carry the claim "these steps were authored against THESE operations". A model can be identical in every other respect while its operations changed under a walk's feet |
| `pre_digest` (optional) | sha256 over the pre-population FILE BYTES | provenance, not equivalence: the question is whether this is the artifact the walk was written against, and for that question "you reformatted the file" is a legitimate no |

A fourth value, the canonical **model identity**, is defined in "Model identity (canonical,
versions 1 and 2)" above: reproducible by a caller, and printed by `gnd validate MODEL --identity`.

**Either identity is accepted wherever GND matches a model identity someone supplied**: a walk's
`model_digest`, the `model_digest` of a check, verify or admission report read back (coverage,
session replay), a synth sidecar's bare-hex `model_digest` (`gnd measure`) and a witness
certificate's `binding.model_digest` (`gnd replay`, where every other binding field stays
exact). A value that is neither is refused with the same message as before, naming the legacy
value. A reference-bearing model has one identity: its legacy value is its version-1 canonical
identity. GND itself keeps writing the legacy value as every report's own `model_digest`; a walk
report's `transition.model_digest` echoes the pin as the steps supplied it. Generated Pyrel plans are the exception: they accept
only the legacy value they were generated with. This is the acceptance rule's one home;
`gnd.values.model_identity_matches` implements it.

**No one should compute these by hand.** `gnd validate MODEL --trace` prints the first two, and a
`pre_digest` mismatch prints the value the tool computed, so repairing a pin is copy-paste.

`operations_digest` is `[]`'s digest for a v1 document, for an absent section and for an empty
one — all three mean "this model declares no operations". It canonicalizes dates to ISO text
(so a date in a provenance note cannot make the digest raise, and quoting style does not change
the value) and REFUSES anything outside that closed set with
`transition:operations-digest-unrepresentable` rather than crashing.

### Evaluation order (normative)

1. Load the model, load both populations, read and layer-1 validate the walk.
2. Verify `model_digest`, `operations_digest`, and `pre_digest` if present.
3. Validate the walk against the model: every `op` names a declared operation, every step binds
   exactly the declared parameters, every value matches its parameter's primitive.
4. **The frame-coverage gate.** Compute the touched union — every fact type any `assert` or
   `retract` of any operation in the walk names. A `create` contributes none: it names an object
   type, not a fact type. A pre- or post-population whose `covers` omits any of that union is
   REFUSED, never silently degraded.
5. **The structured-derivation coverage gate.** Every selected/read dynamic
   head and every asserted leaf in its complete transitive closure must be
   covered by the supplied populations.
6. Pre-state snapshot check, plus compiled obligations that do not depend on a
   later dynamic refresh.
7. Per step, apply the exact `A(i)` / `E(i)` order in “Structured derivations
   during transitions” above.
8. The frame check.
9. Declared-post snapshot check, replacing dynamic claims with comparison
   against the computed final asserted state.

**Steps 1 through 5 are the only ones that can refuse.** Exit 3 means the walk was refused BEFORE
evaluation began; anything discovered later is a verdict. An intermediate state that cannot be
re-loaded — for any reason, the 10 MB cap included — is `unchecked` at band 4, because it was not
found illegal, it was not examined.

### The frame check, and what it does not claim

Grading is **per fact type, never per walk**. A fact type touched only by alethic-framed operations
grades alethic: an undeclared delta on it is a hard failure. One touched by ANY deontic-framed
operation grades deontic, and the report names the operations whose declaration bought the
leniency. Grading is total because `frame` is required on every operation and never defaulted.

The comparison is declared-post against computed-final, per touched fact type, in both directions
(`undeclared-assert`, `undeclared-retract`). Fact equality is the checker's identity key over the
role map; the comparison is over SETS after that collapse, so a population carrying one ground fact
twice is not a delta; a fact type id is taken literally and `covers` names do not expand through
the subtype hierarchy.

**The comparison universe is the touched union only, and that is a stated soundness limit.** A
declared post differing on a fact type no operation in the walk names produces NO verdict, in
either direction. The frame check answers *"did the declared operations do anything they did not
declare"*, not *"did anything at all change"*. Step 8 still catches such a delta if it violates a
constraint — as a constraint violation, never as a frame finding.

### Compiled obligations

Some preconditions imply something durable. "Reimbursing requires the expense to have reached
Workday" plus "reimbursing records that it was reimbursed" gives *every reimbursed expense was
submitted* — a claim about data at rest, checkable with no walk at all. Deriving it is what
compilation means, and `gnd validate --trace` reports what compiled and what did not.

Only one shape compiles: a **literal-free, single-atom precondition sharing at least one parameter
with an asserted fact type**, where **exactly one operation in the model asserts that fact type**.
The second condition is what makes the claim follow: it generalizes over facts of the asserted
type, which is only sound if this operation is the only way such facts arise. Everything else is
retained as `transition-only` with the reason — retained is not skipped, it is evaluated per step
in the ordinary way.

Compiled obligations are evaluated against the PRE-state, for every operation the model declares
rather than only those a given walk uses: the claim is about the population, not about the walk.
They live in memory, never on `Model.constraints`, never in YAML, and never on the operation dicts
themselves — writing them there would move `operations_digest`, which is taken over exactly that
section.

### Opt-in compiled snapshot checks

`api.check(..., compiled_operations=True)` and `gnd check ... --compiled-operations`
evaluate compiler-eligible standing role-projection subsets without a walk. The
flag also applies to `--populations DIR --format json`. The caller asserts that
these operational implications are standing obligations of this population;
GND does not infer its operational provenance. Defaults continue to exclude
operations, and generated obligations stay outside authored `Model.constraints`.

Every eligible entry is evaluated against the normal effective constraint view:
semiderived relations use computed extensions, while derived relations use
covered claims whose derivation consistency is checked separately. Dynamic-derived
entries are instantaneous implications here; they do not establish dynamic step
rules or belong to walk agreement where the walk excludes them. Missing coverage,
unavailable/possible-only derived inputs or opaque participants produce explicit
unchecked results. Covered empty antecedents are vacuous. Matching uses typed
identity and every shared role pair. A global ceiling of 100,000 projected
role-cell visits yields unchecked `compiled-obligation-work-limit` on exhaustion.
Unknown participants are conservatively unchecked even when some known rows match.

Reports identify each generated obligation by its full compiler source locator,
with `constraint_type: compiled-subset`; messages name operation and precondition.
Alethic violations fail, deontic violations warn, and existing band precedence
applies. Single and batch reports use the same failure identifiers and counts.
Opted-in reports do not inherit proof-backed assurance from ordinary snapshots.
Occurrence admission (`--admission` / `admission=True`) and transition arguments
cannot be combined with this mode; they are explicitly refused.

Transition-only preconditions, dynamic step rules, effects, frame conditions and
intermediate-state constraints still require a walk. A snapshot result cannot
replace full-walk correctness, and `validate --trace` describes compiler
eligibility, not an assertion that default snapshots evaluate operations.

## Validation — two layers

A model is validated by `gnd.model.load_model()` in two deterministic layers. Both emit the same error-record shape (`json_path`-style location, message, `rule_id`).

### Layer 1 — structural (jsonschema, Draft 2020-12)

The normative meta-schema ([`orm-meta.schema.json`](orm-meta.schema.json)) enforces: required fields, enums (`source`, `status`, `modality`, ring `variant`, reference `mode`, `primitive`), the oneOf-discriminated per-family constraint shapes, per-source provenance if/then requirements, typo catching via `unevaluatedProperties: false`, and **required `modality` on every active constraint**.

### Layer 2 — semantic (plain Python; rules jsonschema cannot express)

| rule_id | Severity | Enforces |
|---|---|---|
| `semantic:id-unique` | error | ids unique across object_types + fact_types + operations + the optional `id:` a constraint carries — ONE namespace |
| `semantic:role-ref` | error | `roles[].object_type` resolves |
| `semantic:cross-ref` | error | every `{fact_type, role}` reference resolves to a declared fact type and role_name |
| `semantic:role-seq-arity` | error | a set-comparison constraint (`subset`, `equality`, `exclusion`, `exclusive-or`) compares role sequences of equal length — compatibility presupposes equal arity |
| `semantic:role-seq-type-compat` | error | at every position, the compared roles are played by compatible object types (same type, or types sharing a common supertype) |
| `semantic:disjunctive-subject-type` | error | single-role mandatory-disjunctive and exclusive-or constraints reference one declaration-order-neutral subject object type |
| `semantic:join-anchor-ambiguous` | error | inferred cross-fact joins do not have multiple candidate anchor roles of the same object type |
| `semantic:reading-placeholders` | error | `{Type}` placeholder count equals `len(roles)`, and normalized labels identify the roles' object types in declared order |
| `semantic:fact-type-arity` | error | an explicit fact-type `arity` equals the number of declared roles |
| `semantic:role-names-distinct` | error | every role of a fact type carries a distinct role_name, whatever its object type — a shared name shrinks the fact type's declared role set, so a fact filling only one of the two colliding roles would be structurally conformant |
| `semantic:subtype-ref` | error | `subtype_of` targets resolve |
| `semantic:external-ref-uc` | error | `reference.mode: external` implies a top-level external UC whose role_refs' fact types all play a role of the entity |
| `semantic:reference-value-type` | error | `reference.value_type` resolves to a value-kind object type |
| `semantic:value-range-type` | error | value-range endpoints match the constrained object type's resolved primitive |
| `semantic:value-range-order` | error | each fully bounded numeric, string, Date, or DateTime range has `min <= max` after temporal normalization |
| `semantic:count-bound-order` | error | frequency and cardinality count intervals have `min <= max` |
| `semantic:status-source` | error | explicit/user-supplied ⇒ confirmed; status `rejected` only in rejected_proposals. Applies to every provenance-bearing element — constraints, v2 operations, and each operation obligation |
| `semantic:string-ref` | error | WR-01: every plain-string reference resolves — inline `roles`/`role` against the host fact type, `object_type`/`supertype`/`subtypes[]`/`objectified_as` against declared object-type ids, and inline value-comparison operands |
| `semantic:ring-binary` | error | a `ring` constraint's host fact type is binary with both roles played by compatible object types (Halpin's ring precondition) |
| `semantic:partition-asserts-nothing` | error | a `subtype-partition` sets `exclusive: true`, `exhaustive: true`, or both — an ORM 2 partition is the conjunction of subtype exclusion and subtype totality (Halpin 2e §6.5) and has exactly the three readings [constraint-reference.md](constraint-reference.md) lists; a constraint with neither flag asserts nothing and cannot be satisfied or violated |
| `semantic:modality-policy` | warning | D-03: llm-inferred/common-sense + proposed + alethic ⇒ warn (deontic until user-confirmed) |
| `semantic:textual-alethic` | warning | D-20: a `textual` constraint carrying `modality: alethic` makes the model permanently indeterminate — see [provenance-and-modality.md](provenance-and-modality.md) |
| `semantic:op-param-ref` | error | every operation parameter's `object_type` resolves |
| `semantic:op-param-names-distinct` | error | no operation declares one parameter name twice |
| `semantic:op-reading-placeholders` | error | every `{…}` in an operation reading resolves to exactly one unclaimed parameter — a subset rule, not the fact-type bijection |
| `semantic:op-atom-ref` | error | every atom's `fact_type` resolves, and every `bind` key (plus a dynamic rule's `value_role`) names a role of it |
| `semantic:op-term-ref` | error | every `$var` — in a precondition, an effect, or a dynamic subject — names a declared parameter of its own operation |
| `semantic:op-term-type-compat` | error | a parameter bound to a role can play it (same compatibility predicate as `semantic:ring-binary`) |
| `semantic:op-effect-ground` | error | an `assert` effect binds EVERY declared role of its fact type; `retract` may still wildcard |
| `semantic:op-create-param` | error | `create.param` is a declared parameter of that parameter's own type, created once, and not referenced by any precondition |
| `semantic:op-create-ref-mode` | error | `create` targets an entity type that resolves to an identifying value type — reference mode `popular` or `general`, its own or inherited through `inherits_reference` — since nothing else has a caller-suppliable identifier |
| `semantic:op-obligation-ids-distinct` | error | precondition and dynamic-rule ids are distinct within one operation |
| `semantic:imported-provenance` | error | an `imported` claim's `framework`, `artifact`, `commit`, `sha256` and `anchor` are present and non-blank |
| `semantic:imported-confirmed-reviewed` | error | an `imported` claim with `status: confirmed` names a non-blank `reviewed_in` |
| `semantic:op-dynamic-functional` | warning | a dynamic rule's subject is not proven functional by an internal uniqueness constraint over its non-value roles — the rule will evaluate `unchecked` |
| `semantic:op-dynamic-untouched` | warning | a dynamic rule's subject is a fact type NO effect of its own operation touches, so the rule can never fire — the evaluator judges only transitions a step actually makes, and reports nothing for such a rule |
| `semantic:op-modality-policy` | warning | D-03 extended to operation obligations: llm-inferred/common-sense + proposed + alethic ⇒ warn |
| `semantic:guarded-term-ref` | error | every guarded atom's `fact_type` resolves, and every `bind` key names a declared role of that fact type |
| `semantic:guarded-role-claim` | error | every guarded atom binds exactly the roles declared by its fact type; missing roles are refused |
| `semantic:guarded-filter-unbound` | error | every variable in a guarded antecedent filter (`where`) is positively bound |
| `semantic:guarded-consequent-ground` | error | every `$`-variable in an atom, absence, or comparison consequent is introduced by an antecedent bind |
| `semantic:guarded-comparison-type` | error | guarded comparison operands have compatible primitive types after variable-role and literal resolution |
| `semantic:guarded-exists-range` | error | variables nested in exists.where exact functions are antecedent-bound or bound by a positive exists atom |
| `semantic:guarded-exists-where-bound` | error | every exists.where variable is bound by the antecedent or a positive exists atom |
| `semantic:guarded-exists-where-type` | error | exists.where operands have compatible resolved primitive types |
| `semantic:derivation-term-ref` | error | every structured derivation atom names a declared fact type and only roles that fact type declares, head roles included |
| `semantic:derivation-rule-shape` | error | the structured rule admits only `body`, `negate`, `aggregate`, `where` and `head`, with a non-empty list body of mapping atoms, mapping comparisons, and a non-empty mapping head, on a `derived`/`semiderived` fact type that declares roles and does not claim `storage: stored` |
| `semantic:aggregate-shape` | error | an aggregate has the closed object shape, a non-empty ordered `over`, and variable-shaped `over` and `as` entries |
| `semantic:aggregate-function` | error | aggregate functions come from the closed `count`, `sum`, `min`, `max`, and `avg` table |
| `semantic:aggregate-of-unbound` | error | every variable read by the aggregate `of` term is positively bound |
| `semantic:aggregate-over-unbound` | error | every aggregate `over` variable is positively bound |
| `semantic:aggregate-over-duplicate` | error | aggregate `over` variables are unique while retaining their declared order |
| `semantic:aggregate-as-not-fresh` | error | the aggregate `as` variable is fresh with respect to the body, `over`, and `of` term |
| `semantic:aggregate-input-type` | error | `sum` and `avg` receive Integer, Decimal, Rational, Float or Number inputs; `min` and `max` also receive Date and DateTime inputs; `count` accepts any admitted scalar |
| `semantic:aggregate-where-scope` | error | post-aggregate comparisons read only group variables and the aggregate result |
| `semantic:aggregate-head-scope` | error | aggregate heads read only positively bound group variables and the aggregate result |
| `semantic:aggregate-head-needs-round` | error | an Integer `avg` result reaches a head only through an outer `round(term, digits)` call |
| `semantic:derivation-structured-on-object-type` | error | a structured rule on an object type is refused: derived subtypes and computed rosters are out of scope in this version |
| `semantic:derivation-role-claim` | error | every structured derivation atom binds every role its fact type declares |
| `semantic:derivation-head-role-claim` | error | the head binds every role of the fact type it derives |
| `semantic:term-function-name` | error | exact functions come from the closed table |
| `semantic:term-function-arity` | error | every exact function uses its declared arity |
| `semantic:term-argument-type` | error | exact functions receive numeric arguments |
| `semantic:term-non-finite-number` | error | every exact numeric literal is finite |
| `semantic:term-node-budget` | error | recursive terms stay within the fixed node budget |
| `semantic:term-depth-budget` | error | recursive terms stay within the fixed depth budget |
| `semantic:term-shape` | error | every term mapping has exactly the closed `{fn,args}` shape |
| `semantic:term-unbound` | error | every nested head variable is positively bound |
| `semantic:derivation-head-term-type` | error | every head term matches its declared role |
| `semantic:derivation-head-needs-round` | error | an exact-tier computed head is Integer-valued or wrapped in `round` |
| `semantic:derivation-float-head-unquantized` | error | a float-tier computed head is `round`-wrapped, or is `floor`/`ceil` (always Integer-valued) |
| `semantic:derivation-term-unbound` | error | every `where` variable is positively bound |
| `semantic:membership-list` | error | the right side of a membership comparison is a non-empty, homogeneous list of literals compatible with the left term |
| `semantic:membership-duplicate` | warning | a membership list contains no duplicate values |
| `semantic:term-comparison-type` | error | both `where` operands have compatible types |
| `semantic:derivation-head-unbound` | error | range restriction: every head variable is bound by a positive body atom |
| `semantic:derivation-negate-unbound` | error | safety: every negated variable is bound by a positive body atom |
| `semantic:derivation-body-component-unused` | error | every connected component of the body binds at least one head variable |
| `semantic:derivation-term-type` | error | a variable may not join roles whose object types share no ancestor closure |
| `semantic:derivation-opaque-dependency` | error | a structured rule may not read a fact type whose derivation is an opaque string |
| `semantic:derivation-unstratified` | error | negative and aggregate edges do not occur inside their own SCC |
| `semantic:derivation-recursive-value-invention` | error | a positive recursive head does not compute a new value |
| `semantic:derivation-effect-on-derived` | error | operation effects may not assert or retract a structured `derived` fact type; fully derived facts are computed views |
| `semantic:derivation-effect-on-semiderived` | error | operation effects may not assert or retract a structured `semiderived` fact type; authored surplus survives but is not operation-owned state |
| `semantic:derivation-dynamic-dependency-incomplete` | error | a dynamic extension's transitive positive-or-negated asserted dependency closure must be complete before selective refresh is admitted |
| `semantic:anchored-invalid` | error | an inline anchor selects a declared role, and each role recogniser fits that role's resolved primitive |
| `semantic:induced-provenance` | error | an `induced` claim's induction block is consistent: support numerator ≤ denominator, listed examples ≤ numerator, counterexamples ≤ denominator − numerator, no id in both lists, and no whitespace in a token, id, ref or digest |
| `semantic:induced-confirmed-reviewed` | error | an `induced` claim with `status: confirmed` names a non-blank `reviewed_in` |
| `semantic:unattended-u1` | error | under `source.mode: unattended` only: header: `reviewer: none` and at least one `{sha256, label}` document ("Unattended source") |
| `semantic:unattended-u2` | error | under `source.mode: unattended` only: no `confirmed` constraint, operation or obligation ("Unattended source") |
| `semantic:unattended-u3` | error | under `source.mode: unattended` only: no `explicit` or `user-supplied` constraint ("Unattended source") |
| `semantic:unattended-u4` | error | under `source.mode: unattended` only: every object type and fact type cites a span ("Unattended source") |
| `semantic:unattended-u5` | error | under `source.mode: unattended` only: every constraint except `common-sense` and `induced` cites a span ("Unattended source") |
| `semantic:unattended-u6` | error | under `source.mode: unattended` only: every sample row cites a span ("Unattended source") |
| `semantic:unattended-u7` | error | under `source.mode: unattended` only: every span is well formed and names a declared document ("Unattended source") |
| `semantic:unattended-u8` | error | under `source.mode: unattended` only: no `alethic` constraint from `sample`, `llm-inferred`, `common-sense` or `induced` ("Unattended source") |
| `semantic:guarded-literal-domain-work-limit` | warning | guarded literal domain validation finished within its work limit |
| `semantic:guarded-literal-outside-domain` | warning | a guarded literal lies inside the value domain its compared role declares |

Errors abort the load with a pointed message naming the offending element; warnings ride on the loaded model and are printed by `gnd validate` (exit 0 when only warnings exist).

The table lists every entry of `gnd.model._SEMANTIC_RULES`, in registration order. Adding a rule without adding a row here leaves the normative reference describing a loader that no longer exists — the failure mode phase 01.1 was created to remove.

## What this format does NOT capture in v1

- **Multi-language readings.** English only.
- **Visual / layout metadata.** No coordinates, colors, diagram positions. The YAML is the conceptual model, not a diagram.
- **Opaque multi-rule derivation chain validation.** For *opaque string* rules,
  chain consistency is not validated and derivation-dependent constraints are
  reported `unchecked`. Structured fact-type rules are chain-validated at load
  and their extensions are evaluated and compared as defined above.
- **FORML 2 parsing.** Textual constraints are stored verbatim; no formal-language interpretation. The checker reports `textual` constraints as `unchecked`.

These are documented gaps, not bugs.

---
*Adapted from the rai-agent-skills ORM skills (branch an-orm-skill).*


## Calendar-day terms (v7.1)

Model `version: 3` opts into `primitive: Duration` and temporal guarded
comparison operands. Versions 1 and 2 refuse these constructs; version 3
retains the version-2 operations grammar. Duration is an integer calendar-day
count from 0 through 1,000,000 inclusive. Booleans, floating point values and
strings are invalid. Duration and Integer are distinct domains: Duration roles
may compare with Duration roles or tagged Duration literals, but cannot unify
with Integer roles or accept numeric arithmetic.

The exact literals are `{"duration_days": 2}` and `{"date": "2024-02-29"}`.
No extra keys are admitted. Dates must be real Gregorian days in the exact
YYYY-MM-DD format, years 0001 through 9999. The only functions are
`{"fn": "date_add", "args": ["$day", {"duration_days": 2}]}` and
`{"fn": "date_sub", "args": ["$day", "$allowance"]}`. Both have type
Date × Duration → Date. They advance or retreat integral calendar days,
including leap days and zero; they define no timezone, timestamp, month,
business-day or Date-minus-Date arithmetic.

Tags and date functions are admitted only in guarded consequent comparison
operands. Derivation heads/filters, operation bindings and guarded exists
filters refuse them. Duration value ranges use untagged integer endpoints in
the declared Duration domain. All terms retain the shared depth-32 and
256-node budgets. Each guarded constraint evaluates at most 10,000 temporal
function applications using a streaming join. Empty antecedents remain vacuous;
only reached operands are evaluated.

A reached opaque operand yields `term:opaque-date-operand`; an unrepresentable
result date yields `term:date-out-of-range`; exceeding the application budget
yields `term:temporal-work-limit`. These are unchecked findings, with existing
alethic/deontic band precedence and unknown precedence inside a constraint.
Malformed input dates or durations fail validation instead.

Temporal ordinary checks and transitions select report version 11, with the
fixed version-9 keys and no admission field. Temporal admission is refused
at exit 3. Synth, measure, codegen, conformance, diff, extraction, document
checking and the existing PyRel exporter refuse temporal models at exit 3
before publishing output. Model validation, population loading and ordinary
check/transition support this fragment; no new assurance is claimed.


## Fixed reference populations (version 4)

A version-4 or version-5 model may declare fixed input populations alongside candidate facts:

```yaml
reference_populations:
  - id: catalog
    path: references/catalog.pop.json
    sha256: <64 lowercase hexadecimal digits of the exact file bytes>
    fact_types: [catalog_pair]
```

Each declaration has exactly these four fields. IDs are unique, nonempty and at
most 128 characters. Ownership is disjoint across declarations and covers only
existing base fact types. Candidate populations cannot mention owned fact types,
even with an empty list. Operations may read them but cannot assert or retract
them. References use ordinary population formats 1/2 and assert only their owned
fact types; they cannot include further references.

Paths are confined POSIX relative paths beneath the explicit model parent, with
no symlink in the root, ancestors or leaf. At most 32 files, 32 MiB in total,
10 MiB per input, 32 path components and 4096 path characters are admitted.
The combined view admits at most 100000 asserted rows and 100000 instance entries,
counted separately; reference container depth is at most 64. Reached attempted
combined join work is capped at 100000 before materialization and deduplication.
Input refusal is band 3; exceeded evaluation work is unchecked, band 4 unless
an independent definite violation establishes band 1.

Model and reference bytes bind once per invocation. A loaded model retains its
context; `load_model_bytes` requires `bind_references(model, root=...)` and an
explicit matching `references=` context at use. The combined view supplies fixed
facts to constraints and derivations. Candidate counts and admission contain
only candidate occurrences. Reference-bearing reports use the closed version-12
wrapper with a binding roster and asserted occurrence origins; embedded reports
retain their existing mechanical version. Reference identity binds normalized
model content plus sorted declarations, including path, ownership and expected
raw hash. `model_id` remains a separate opaque identifier. Versions 1–3 reject
this field; a feature-free version 4 retains the ordinary wire and behavior.

Check, composition, witness, batch, transition and diff consume bound references. Synth, codegen and
older session contracts refuse reference-bearing inputs before publishing
artifacts or invoking an adapter. Conformance can report changed model identity;
it never regenerates code. Extraction projects candidate-owned fact types only.

## Repair annotations

Every constraint may carry `owner: candidate | reference | host` and an optional
unique `allowed_fixes` list drawn from `add-fact`, `replace-fact`, `delete-fact`
and `replace-artifact` (at most four). Missing owner means candidate. These
annotations describe repair responsibility; they do not change evaluation,
modality, provenance, coverage floors or acceptance. Verbalization preserves
them as metadata and does not invent a rule. Session behavior lives in
[the v7 contract](../../gnd-dev-session/references/session-v7-contract.md).

For explicitly selected saved opinion evidence, see the [judgment contract](../../gnd-dev-session/references/judgment-contract.md).


## Model includes (version 5)

A project model can include a tool's shared vocabulary without copying its
object types, fact types or constraints. This section is the normative home
for version-5 model composition; workflow notes and how-to pages cite it.

```yaml
version: 5
includes:
  - id: components
    path: vocab/components-v1.orm.yaml
    sha256: <64 lowercase hexadecimal digits of the exact file bytes>
fact_type_constraints:
  - fact_type: component_imports_component
    constraints:
      - id: no_import_loops
        type: ring
        variant: acyclic
        source: user-supplied
        status: confirmed
        modality: alethic
        provenance: {user_quote: "No component may import itself, directly or indirectly."}
```

`includes` is a nonempty list of at most eight entries. Each entry has exactly
`id`, `path` and `sha256`. Its id is a unique string of 1–128 characters;
its digest is 64 lowercase hexadecimal characters. Include-bearing models
use version 5 and may omit `object_types` and `fact_types`. An include-free
version-5 model has version-4 semantics and identities that also cover its
version. Earlier model versions remain admitted under their existing rules.

Each path is confined POSIX relative to the explicit model parent/root:
at most 32 nonempty components and 4,096 characters, no absolute path,
dot/parent component, backslash, NUL or drive prefix. Neither the root nor
any included path ancestor or leaf may be a symlink. Each included file
is a regular file read with a 10 MiB cap; the entire included set is at
most 32 MiB. Hashes cover raw bytes, including whitespace and final newlines.

An included file is a standalone-valid model at version 1–4, declaring its
object types and fact types and optionally constraints and deontic notes.
It cannot declare `includes`, `reference_populations`, `operations`,
`rejected_proposals` or `fact_type_constraints`, even as empty lists. Its
source mode cannot be `unattended`; an unattended root may include it, and
[Unattended source](#unattended-source) says what its rules ask of the
included elements. Nesting is not admitted. The includer's
version, model id and source govern composition; each included file's
version, model id and source are retained privately as origin metadata.

Composition retains the includer's own elements first, in authored order,
then appends each include's object types, fact types, constraints and notes
in declaration order. All ids of object types, fact types, operations and
active named constraints share one namespace: a duplicate refuses, never
overrides. Anonymous constraints are tracked by structural address.

`fact_type_constraints` is available only with includes. It is a nonempty
list of mappings with exactly `fact_type` and `constraints`; the target is
a nonempty fact-type id and constraints is a nonempty list of ordinary
inline constraints. The target must originate in an include. These owned
constraints append after the target's included inline constraints. They
remain project-owned; they are not vocabulary overrides. Existing top-level
constraint kinds remain top-level. Own operations, derivations, subtypes
and reference declarations resolve against the full composition.

Resolution runs in this order, each stage across all includes before the next:

1. Parse the including bytes with the existing suffix-sensitive parser.
2. Validate declarations, then the includer's structural schema.
3. Validate every confined path.
4. Read every included file, enforcing per-file and set caps.
5. Verify every raw digest; never parse mismatched bytes.
6. Parse every included file with its declared suffix (`.json` is strict JSON).
7. Refuse forbidden sections and unattended included sources.
8. Validate every included document standalone.
9. Merge, resolve attachment targets, then check the shared id namespace.
10. Validate composed structure and semantics, remap issues/warnings, construct
    the model, validate reference declarations and compile obligations.
11. Bind reference populations under the same retained root.

Include refusals are `ModelValidationError` issues in input band 3. Reasons:
`include:declaration`, `include:path`, `include:unreadable`, `include:size`,
`include:hash-mismatch`, `include:parse`, `include:forbidden-section`,
`include:invalid-included-model`, `include:unknown-target`, `include:collision`.
A document whose nested containers cannot be safely copied refuses
`include:declaration`; direct composer callers receive the same issue band.
They identify declarations or structural addresses without population values.
Diagnostics inside included elements use `includes[ID]:<original address>`.
The deepest origin wins: an owned inline attachment on an included host
reports its authored `$.fact_type_constraints[i].constraints[j]` address.
Warnings use the same origin mapping; ValidationIssue gains no new field.

`load_model(path)` resolves includes. The explicit rooted bytes entry point
is `load_model_bytes_composed(data, *, source, root)`. Unrooted
`load_model_bytes` refuses any `includes` key with `include:unresolved`,
even if malformed; orphan `fact_type_constraints` refuses
`include:declaration`. Unsupported consumers refuse declared includes or
attachments with `include:unsupported-route` before loading, copying,
performing model-identity/currency work or publishing a partial model.
The bounded reader may still produce its internal intake snapshot hash. A
refused closed-format batch report computes its authentic captured-byte
digest only as refusal metadata after detection; it never evaluates or
claims currency for that composition. Portable standalone skill scripts
have their own nonzero refusal and direct callers to `gnd validate`.

CLI routes that resolve an include root (every other route refuses it as
above):

| Route | What it binds |
|---|---|
| `gnd validate`, `gnd check` | the composed model; `model_digest` is its composed identity |
| `gnd extract` (non-temporal models), `gnd verify` | the root's sha256 and each pin, through the extraction flattening record below |
| `gnd compose` | the composed model, with stale pins refused before population input |
| `gnd flatten` | writes the flat model and its flattening record (below) for any include root, temporal or not |
| `gnd export pyrel` (default, `--rules duckdb`, `--rules lqp`) | exports the flat model and records the flattening record's SHA-256 and each pin ([PyRel page](https://github.com/vasiloglou/gnd-public/blob/main/docs/runtimes/pyrel.md)); the default mode still refuses temporal models |
| `gnd judgments check` | receipts bind the root file's sha256 (`subject.model_sha256`), which commits to every include's pin; references bind under `--reference-root` as for any model. An include refusal reports `reason: "binding"` with the include code as `message` |
| `gnd coverage` | the composed model |
| `gnd discover` | the composed model; its proposals keep the authored root and attach constraints to included fact types |
| `gnd evolve` (preview, apply, finalize) | the authored root as the candidate; included elements are read-only and owned constraints attach to included fact types (the gnd-model-evolve evolution contract, "Shared vocabulary evolution") |

An include path that cannot be encoded as UTF-8 is refused `include:path`
with the other path checks, on every route.

`load_model_bytes_composed(..., bind_references=False)` composes and
authenticates the includes without binding references, for a caller that
binds them under another root.

Existing identity functions cover the loaded composition and its authored
include/attachment declarations, with their existing field exclusions.
Include paths therefore participate in identity. The model dump and identity
functions exclude private origin metadata. Empty include/attachment fields are omitted from
both model dump entry points, preserving include-free serializations.
A raw includer hash commits to the pinned bytes but cannot prove their
presence or validity: any positive freshness/publication claim additionally
requires verification of the included bytes in that same invocation.

### Extraction flattening record

Path-based `gnd extract` supports a resolved include-bearing root when the
effective model is eligible for extraction. It publishes
`<stem>.flat.orm.json` and `<stem>.flattening.json` alongside the ordinary
bundle. The artifact index binds both file digests and names them in a
`flattening` object with keys `flat_model` and `record`. The `model.sha256`
field still identifies the authored root. Include-free bundles omit the
two files and the `flattening` object. Bundle publication refuses output
destinations that overlap the bound root, include or reference files.

The flat model is canonical JSON. For an unattended root with reviewed
includes, in-process validation of the flat model uses the origins from the
pin-checked root and preserves the unattended include rules above. This applies
to `flatten`, `extract`, extraction verification, all three PyRel export
modes, and rooted witness and replay. Direct intake of a standalone flat file
applies the ordinary model rules. If a file fails a rule that can depend on reviewed-include provenance,
the refusal includes `unattended:flat-without-root` and directs the caller
to load the authored root if the file came from seeded flattening.
Structural validation precedes this diagnostic. The flat bytes and record
are output artifacts. The root's include pins are the authority for exemptions.
A validation failure during re-entry of an authenticated projection is reported
as `flattening:re-entry` by `flatten`, `extract`, and PyRel export, with exit 3.
Resolved elements keep their order and identities, with project-owned
attachments materialized as inline constraints. The wire omits the consumed
include and attachment declarations, load-time warnings, and the usual
empty or null re-entry defaults. Reference declarations retain their
authored-root coordinate for later path-based binding. Each published
flattening artifact has a 10 MiB limit.

`gnd flatten MODEL --out DIR` writes the same two files for any include
root, temporal or not, without the bundle or its index: both files or
neither, never over an existing file (exit 11). Reference paths in the flat
model stay relative to the authored root's directory, so a flat model
written into another directory binds its references only where those paths
resolve; the command says so on standard error. `gnd extract` keeps
refusing temporal models and, for a temporal include root, names this
command.

The canonical JSON record has `format: "gnd-flattening/1"`,
`root_sha256`, an `includes` array of `{id, path, sha256}` entries in pin
order, `flat_model_sha256`, and `origins`. Each origin has `origin`,
`original_address`, `composed_address`, and nullable `element_id`.
The source is `model` for root-owned elements and `includes[ID]` for an
imported element. Origins are sorted by the composed address string in Unicode code-point order. An anonymous
constraint has a null ID. A root attachment retains its authored
`fact_type_constraints` address and identifies its inline address in the
flat model.

For an extraction handoff, `gnd verify` checks the index against the root
bytes, resolves and authenticates the include pins, then checks the flat
model and record against re-derived bytes. It also re-derives the shape-only
projection schema and compares its JSON content before accepting the
sidecar. The command uses the resolved model snapshot for verification. A missing binding, changed coordinate, or
a pair of forged artifacts with mutually consistent digests refuses in input
band 3. The root and its includes are required to establish current binding.

## Model includes (version 6)

A version-6 paper can import a cluster that imports an area that imports a vocabulary. Use the same three-field include declaration as version 5. Each path is relative to the declaring file's directory. Hash the exact authored bytes of the child. A v6 document may import standalone v1–6 vocabularies and eligible v5 or v6 include-bearing layers. A v5 layer still imports only standalone v1–4 vocabularies. Imported documents must omit operations, rejected proposals and reference populations. At every depth an imported source with unattended mode refuses. An unattended outer root uses the ordinary unattended-root rules.

Sibling include ids are unique within the declaring file. The full sequence of ids identifies an edge. All model declaration ids share the composed namespace. Own declarations precede each child subtree in authored order. An intermediate can use inherited declarations and attach constraints to inherited facts. The original constraints come first, then attachments from the innermost layer out to the paper.

Confined paths use the v5 path rules at each edge. Reaching an ancestor path refuses with `include:cycle`. A repeated file or hard-linked dependency refuses with `include:shared-dependency`. Distinct copies with equal bytes remain subject to ordinary declaration collisions. The limits per resolution are eight edges on a path, eight children per layer, 64 visited edges, 10 MiB per included file and 32 MiB of included bytes in total. The root is separately subject to the model input cap.

Resolve sibling sets breadth-first in authored order. Check paths, read bounded bytes and verify every sibling digest before parsing those siblings. Validate the complete subtree before incorporating its declarations into its parent. A stale descendant pin reports `include:hash-mismatch` with the full sequence of include ids.

The rooted consumers listed for v5 also authenticate the v6 tree. The same closed-format consumers keep their refusal. A v6 re-pin operation in an evolution proposal refuses before mutation. To revise the tree, edit authored pins from the changed leaf outward.

A v6 include root writes `gnd-flattening/2`. The flat model keeps version 6. The record binds the raw root hash, the flat model hash and every authenticated edge in breadth-first order. Each edge gives its local `id`, ordered `id_path`, file-local `declared_path`, root-relative `path`, raw `sha256` and `source_mode`. Each origin gives the declaring `id_path`, `owner_sha256` and `source_mode` alongside its original and composed addresses. The root has an empty id path. A missing source mode is null. A version-5 root still writes the original record.

Saved v6 evolution snapshots carry the full id path, root-relative path, digest and authenticated content. Historical reads require the exact complete closure. Publication still authenticates the live candidate. Consolidation retains descendant file bytes and their relative paths when packaging the result.

## Trace rules and results (version 7)

Version 7 adds rules over several calls. It has no `includes` and no `reference_populations`. Only `gnd validate`, `gnd check` and `gnd.trace` read it. Every other command refuses it with `trace:unsupported-reader`, so use version 7 only when the user needs a trace rule, and say which commands stop working.

An operation may declare what its tool returns, and may have no effects:

```yaml
- id: check_flown
  parameters: [{name: reservation, object_type: reservation}]
  results:
    - {name: flight, object_type: flight}
    - {name: flown, object_type: flown}      # `nullable: true` allows null, `many: true` makes a list
  effects: []
```

`trace_rules` is a top-level list. Each rule has `id`, `type`, `when: {op: ...}`, `modality`, `source`, `status` and `provenance`, like other rules.

| `type` | Its own keys | Meaning |
|---|---|---|
| `requires-earlier` | `earlier` (`op`, `match`, optional `result` and `current`), `invalidated_by` | The call needs this earlier call about the same thing. In place of the two keys, `any_of` lists two or more alternatives, each with its own `earlier` and `invalidated_by`; one is enough |
| `forbids-earlier` | `earlier` (`op`, `match`, optional `result`) | The call is refused after such an earlier call or answer about the same thing. Nothing lifts it: it has no `current` and no `invalidated_by` |
| `requires-later` | `later` (`op`, `match`, optional `result`), `released_by` | A call that succeeds needs this later call |
| `result-matches-state` | `current` | What the call returned must agree with the facts before it |

In `match` and `result` a value is a literal or `$parameter` of the call under `when`. `$result.field` is allowed only under `current`. There it names a field of the earlier call, or of the call itself in `result-matches-state`. `invalidated_by` and `released_by` are required and may be `[]`. Ask the user which calls end the evidence; an empty list that should not be empty gives a wrong pass. A `forbids-earlier` rule fails on one certain match. Without one, it passes only when every earlier call is ruled out; an answer that was not recorded, or a call without a known outcome, then gives `unchecked`. Trace rules cannot count, add or measure time.

Under `result` a field may also be compared: `{bags: {operator: "<=", right: $bags}}` means that the answer is at most the argument. The answer is on the left. The operators are `!=`, `<`, `<=`, `>` and `>=`; a plain value means equal. Both sides must be numbers (`Integer`, `Float`, `Number`), or have the same primitive: `Decimal`, `Rational`, `Date`, `DateTime`, or with `!=` any other. Other types are refused with `trace:incomparable-types`, and a literal of the wrong kind with `trace:value-type`. These operators compare values, so two date-times that name one moment are not `!=`; a plain value compares date-times as text. A null answer, and two date-times of which only one has an offset, give `unchecked` with `trace:not-comparable`. A list field takes only `{empty: true}` or `{empty: false}`.

The rules are judged over a call log (`steps_schema: 2`) with `gnd check MODEL --pre POP --steps LOG`. `gnd validate MODEL --trace` prints the digests that the log needs and every rule as a sentence.

## Relational mapping (Rmap)

`gnd.rmap.map_model(model)` maps a loaded model to a relational schema by
Halpin's relational mapping procedure. The schema holds tables, typed columns
with nullability, a primary key, unique keys and ordered foreign keys, plus a
list of what it could not place, each with a closed reason.
`gnd.rmap.dispositions(model, schema)` returns exactly one row for every fact
type and every constraint, saying where it is carried or why it is not. The
mapping never refuses a model the loader admits. This section is the rules'
only home. The worked corpus is `tests/fixtures/rmap`.

**Which uniqueness counts.** Only uniqueness constraints that are both
`confirmed` and `alethic` place fact types and form keys. Any other
uniqueness is listed with `uniqueness-not-confirmed`, and its fact type is
placed as if that constraint were absent. A fact type's **effective
uniqueness set** is built in three steps:
1. Take its counting internal uniqueness constraints.
2. If there are none, use one implied uniqueness spanning all roles, since a
   fact is recorded once.
3. Drop any uniqueness whose roles strictly include another's; it is
   recorded as `implied`.

Uniqueness constraints over the same roles form one key. That key is
preferred if any of them is, and they all get the same disposition.

**Placement.** Each fact type is placed by the first rule that applies.

| Rule | Applies when | Result |
|---|---|---|
| 0 | `derivation: derived` with `storage` absent or `computed` | Not placed: `derived-computed`, and its constraints too |
| 1 | A binary between an entity and the value type of its `popular` or `general` reference, with a single-role uniqueness on the value role | The entity's key column (`key`). It adds no column. |
| 2 | Named by the external uniqueness that composes an entity's identification | Key columns of that entity's table (`key`) |
| 3 | `objectified_as: O` | O's table. Its roles are matched to O's identifying components by the object type that plays them; matched roles are O's key (`key`), and any other role becomes a column. If O's identification cannot be resolved, O is keyed by the fact type's own primary uniqueness, and that key is O's key wherever O is referenced; the identification fact types are then placed by the later rules. |
| 4 | Unary | A `Boolean` column named after the fact type, in its player's table. It is non-null, or nullable when absorbed from a subtype. |
| 5 | A single-role uniqueness on role *r* | Columns in the table of *r*'s player (`columns`). The other roles become columns. |
| 6 | Otherwise | A table named after the fact type (`table`), with one column or column group per role, keyed by its primary uniqueness |

**Choosing r for a 1:1 (rule 5).** When more than one role has a single-role
uniqueness, *r* is the one confirmed alethic mandatory role, if exactly one
exists. Otherwise the variant decides:
- `HALPIN` takes the role whose player id sorts first, then the earlier role
  position.
- `ALTERNATE` takes the role whose player plays more roles with a single-role
  uniqueness (rule-0 fact types excluded), then the player id, then the
  position.

**Which object types get a table.**
- **An entity:** when a rule 1, 2, 3, 4 or 5 placement lands on it, or when
  it is `independent`.
- **A value type:** when it is the player of *r* in a rule-5 placement.
- **Subtypes.** Under `HALPIN`, a subtype with `inherits_reference: true` is
  absorbed: its placements land in its root supertype's table, and their
  columns are always nullable. Under `ALTERNATE`, such a subtype gets its own
  table, keyed by the inherited key. That key is also a foreign key to its
  first supertype's table, which therefore always gets a table.
- **Otherwise there is no table.** A role played by an object type without a
  table becomes plain value columns, with no foreign key. A role played by
  an object type that has a table, value types included, is a foreign key
  to it.

**Keys and columns.**

| Identification | Key columns |
|---|---|
| Value type | One column named after the value type id. Its origin is `("reference", id)`. |
| `popular` or `general` reference | One column named after the reference value type id |
| `unit-based` reference | `<id>_value`, typed `Number`. This is recognised before the general identification lookup, which does not resolve unit-based references. |
| Composite | The **identifying** external uniqueness: `confirmed`, `alethic` and `preferred`, over binaries whose other roles are all played by the entity, each of them functional on the entity (a confirmed alethic uniqueness on the entity's role alone). If several qualify, the one with the smallest sorted role references wins, then the smaller `role_refs` sequence; declaration order never decides. An external uniqueness that references a rule-0 fact type identifies nothing. One column per component, in `role_refs` order. A value component is named after its role. An entity component is a group named `<role>_<key>`. Either kind is a foreign key when its player has a table. A composite inside a composite is not resolved. |
| Inherited | A subtype with `inherits_reference: true` and no identification of its own is identified as its first supertype is, composite included. |
| Unresolvable | The object type is listed as `identification-unmatchable`, and so is every fact type placed in it or needing its key, along with their constraints. |

- **Primary key.** Rule 6 uses the `preferred` uniqueness if one exists.
  Otherwise it uses the smallest one, with ties broken by the sorted
  positions of its roles; declaration order never decides.
- **Unique keys.** Every other effective uniqueness is a `unique_keys`
  entry over its columns. This includes the uniqueness constraints of an
  objectified fact type that are narrower than the key.
- **External uniqueness.** An external uniqueness over the same roles as an
  entity's identifying one is that entity's `primary_key`, whatever its
  `role_refs` order. Any other is a `unique_keys` entry when all its columns
  lie in one table. It is `spans-tables` when they do not. When a referenced
  fact type is unmapped, the uniqueness takes that fact type's reason. Its
  columns are in table order, each once. A unary role is held by its table's
  key columns, not by the `Boolean` column.
- **One key per column set.** Uniqueness constraints over the same set of
  columns share one key and one disposition. A set equal to the primary
  key's is the `primary_key`.
- **Order.** Unique keys are ordered by the positions of their columns in
  the table.
- **Column names.** A role played by a value type gives a column named after
  the role. A role played by an object type with key columns *k₁…kₙ* gives
  the columns `<role>_<kᵢ>`.
- **Column order.** Key columns come first. After them come placed columns,
  by fact type id and then role position. An own table follows role order.
  A name already taken in a table gets `_2`, `_3` and so on, in that order.
- **Datatypes.** A column's `datatype` is its value type's resolved
  primitive.
- **Foreign keys** point at the target's primary key. They are named
  `<from>__<to>`, then `__2` and so on, counted per pair, in column order.
  A name is unique in the whole schema: tables are named in sorted order,
  and a name already taken by another pair takes the next number.

**Nullability.**
- Key columns are never null.
- Every column of a rule-6 table, and every rule-3 column, is non-null,
  because a fact fills all its roles.
- A rule-5 column is nullable unless a confirmed alethic mandatory covers *r*
  and *r*'s player is not absorbed. That mandatory is then carried as
  `not_null`.
- **Not carried relationally** (`not-relational`, detail `mandatory`): any
  other mandatory.
- **Also `not-relational`, with their type as detail:** frequency, ring,
  subset, equality, exclusion, exclusive-or, mandatory-disjunctive, value,
  value-comparison, cardinality, subtype-partition, textual, guarded and
  anchored constraints.

**Disposition forms.**

| Form | Meaning |
|---|---|
| `table` | A rule-6 fact type |
| `columns` | A fact type that adds columns to an existing table |
| `key` | A fact type that supplies key columns (rules 1 to 3) |
| `placement` | The uniqueness that placed a rule-5 fact type |
| `primary_key` | The uniqueness that is a key, or a uniqueness or mandatory on an identifying fact type |
| `unique_key` | A uniqueness kept as a unique key |
| `implied` | A uniqueness dropped from the effective set, or one on a unary |
| `not_null` | A mandatory carried as non-null columns |

Unmapped rows and dispositions are sorted by kind and then id, with ids
compared as strings. The mapping depends only on the model's content. It
does not depend on its path, or on the order of object types, fact types or
constraints. The answer format the corpus uses is
`tests/fixtures/rmap/answers/README.md`.

## Ossie interchange

`gnd export ossie MODEL --out FILE` projects a standalone GND model to an
Apache Ossie ontology document, version `0.3.0.dev0`, using the
`ontology/ontology.json` schema from commit
`ee89dbdc2844d8b7d293ed42c8613928bb99505f`. The optional parser oracle comes
from `apache/ossie-converters` at
`83ddc294c8840f5f497a2bdbec2348a128fc2254`. YAML is the default and uses 1.1-compatible scalar spelling. Select
`--format json` for canonical JSON. The source loader refuses include-bearing
models with `include:unsupported-route` before resolving their dependencies.

| Source | Core projection |
|---|---|
| Object types and subtypes | EntityType or ValueType concepts, with subtype parents in `extends`. Safe unique names are preserved. Other names get deterministic ID-based aliases. |
| Value primitives | The corresponding Ossie built-in, with Number projected as Decimal and Duration as Integer. The sidecar retains those source types and Binary. |
| Popular and general references | A generated binary OneToOne relationship and an `identify_by` entry. |
| Unit-based references | A generated OneToOne relationship to `Decimal` and an `identify_by` entry. The source unit and measure type are retained in the sidecar. |
| External references | `identify_by` on functional binary relationships sharing the first-role entity. Unsupported reference details travel in the sidecar. |
| Inheriting subtypes with several supertypes | The first declared supertype's exported identifier, with its ordered components. The relationship names must resolve to those of the selected parent. |
| Fact types and readings | One relationship under its first-role concept. The forward placeholders bind by source role position. Explicit inverse qualifiers bind by role name. A bare binary inverse reverses the bindings. Additional roles have explicit names. |
| Confirmed alethic internal uniqueness | OneToOne for both directions of a binary. ManyToOne for an n−1 determinant, with the dependent role last. Reading bindings retain source order even when declaration roles move. |
| Reviewed constraints and derivations | `requires` and `derived_by` at the scope described below. |
| Other source rules, provenance, modality and operations | The source values travel in the sidecar. |

In an ontology with inheriting multi-parent subtypes, generated identifier
names avoid authored relationship names throughout the ontology so local
relationships cannot shadow inherited identifiers.
A subtype with a single unit-based parent can inherit that parent's
generated identifier.

The formula projection supports confirmed alethic rules in these shapes.
Players are String value types without subtype or supertype links, with
an Integer value type in the compared role for the integer guard.
A binary relationship can require an integer second-role value to be at
most a literal, or forbid a self-link between two roles of the same type.
Unary relations over the same object type support subset, equality and
exclusion, with both equality directions published as one group. A
String value concept can declare a finite enum of representable string
literals. Ontology scope can limit the cardinality of a named object type.
A derived binary can use one clause with a positive chain of two asserted binaries where
the first last-role binding is the second first-role binding and the
derived endpoints match the projected role order.

The loss report marks those formula pointers with `requires` and reason
`formula`. The sidecar retains their original GND syntax and policy
metadata. Frequency retains its GND semantics in the sidecar because GND
counts repeated rows and Ossie relationships use sets. Mandatory rules
also stay in the sidecar because GND can report vacuity for an empty
covered relationship. Other unverified rule shapes take the extension
disposition as a complete group.

The report at `FILE.loss.json` (overridable with `--loss-report`) uses
`gnd-ossie-loss/1`. Each RFC 6901 pointer, including the root and containers,
has one disposition and a reason from the packaged schema. A `native`
row describes a core projection. An `extension` row carries GND-specific
shape or value. A `refused` row names an omitted element. Nonempty population
subtrees are refused as `population:out-of-scope`. The report and sidecar
omit the refused values. A successful export may contain refusals in the
report. `--strict` rejects an export with any refusal before publication.

A `redact` declaration on a fact type or a role does not change the export.
It withholds population values from reports, and an export carries no
population. The readings, constraints and provenance text of a redacted fact
type are written like any other, in every disclosure mode. When the model
declares `redact`, the command prints one note on standard error with the
number of fact types that declare it. The note names no fact type and no
value, and the exit code stays 0.

The `FILE.gnd.json` sidecar uses `gnd-ossie-sidecar/1`. Both metadata files
contain the model's canonical `model_identity` and the bare hexadecimal
SHA-256 of the exact ontology bytes, `document_sha256`. Sidecar `elements`
groups original source pointers by their nearest element ID. The empty
group key means document scope. The entries are `object` and `array` shape
markers, `copy` entries with an Ossie pointer in `from`, and `literal`
entries with a source `value`. Literal entries preserve exact spelling
where the core projection uses a different representation.

The command stages all outputs, then publishes the report and sidecar
before the ontology, which is the completion marker. Publication is
create-once. A synchronous failure rolls back the invocation's published
entries. An interruption before the ontology appears can leave uncommitted
companions. Exit codes are 0 on success, 3 on input or strict-policy refusal,
11 on output collision, 64 on a usage error, 66 on missing input, 70 on an
internal rendering failure and 74 on an I/O refusal.

### Semantic model and mapping

By default the export also writes Ossie's relational layer, in the run's
format (`yaml` or `json`):

| File | Content |
|---|---|
| `FILE.semantic_model.<format>` | An Ossie core-spec semantic model: the tables of the [relational mapping](#relational-mapping-rmap), under the `HALPIN` variant |
| `FILE.mapping.<format>` | An Ossie mapping document, under the pinned `ontology/mapping.json`, from the ontology's concepts and relationships to the semantic model's datasets and fields |

`--ontology-only` writes neither, and the run is then the three-file run in
every respect. The ontology, sidecar and loss report have the same bytes
either way. The five files are one create-once group, published in the
order loss report, sidecar, semantic model, mapping, ontology; a collision on
any of the five paths exits 11 and publishes nothing. `--max-output-bytes`
bounds each of the five. The pinned core-spec requires at least one
dataset, so a model that maps to no table gets no semantic model and no
mapping: the run writes the other three files, says so on standard error
and exits 0.

**The semantic model.** Its `name` is the ontology's `name` followed by
`_relational`.

| Rmap | Semantic model |
|---|---|
| Table | One dataset, in table order. `name` and `source` are the table name. A `GND` extension holds `{"source_kind":"logical"}`: the name is one GND chose, not a table that exists. |
| Column | One field, in column order: `name` is the column name and `expression.sql` is that name, quoted. |
| Primary key, unique keys | `primary_key` and `unique_keys` |
| Foreign key | One relationship, in table order and then foreign-key order: `from` is the table that holds the key, `to` the table it references, with `from_columns` and `to_columns` in key order |

- **Datatypes.** String, Integer, Float, Boolean, Date and DateTime map to
  themselves, and Number to Decimal. Binary and Duration map to `Opaque`,
  with the primitive in a `GND` extension on the field as
  `{"gnd_primitive": …}`. A column with no primitive has no `datatype`.
- **Identifiers in expressions** are written quoted, in Ossie's normalized
  form, with an embedded quote doubled. A **regular** identifier, one that
  can be written without quotes, is uppercased: `"CUSTOMER"."EMAIL"` names
  field `email` of dataset `customer`. Ossie compares a regular identifier
  by its uppercased form, so the quoted form names the same field and never
  reads as a keyword. Any other name is written exactly as given, which is
  the only form Ossie matches it by: `"uni.student"."NR"`. A name is regular
  unless it is empty, starts with an ASCII digit, holds white space or an
  ASCII punctuation character other than `$` and `_`, or is the word `not`
  or `select` in any case. That is the class of the pinned Ossie validator.
  Uppercasing follows the Unicode tables of the Python that runs the export.
  A reader on other tables can uppercase a non-ASCII letter differently and
  then does not match that name; a name of ASCII characters is exact.
- **No population.** No file of the relational layer holds a row, a model
  identity or a digest, except the mapping's extension below.

**The mapping.** Its `name` is the ontology's `name` followed by `_mapping`.
`ontology_ref` and `semantic_model_ref` each carry the referenced document's
`name` and an `iri` of `./` and that file's name, so the three files resolve
from one directory. The file name is percent-encoded, every character
outside the unreserved set, so a `#`, `?` or `%` in it stays part of the name. Concept mappings follow the ontology's component order,
and a concept appears only when it has an object mapping or a link mapping.

- **Object mappings.** An entity type with a table of its own gets one,
  over that table's key columns. With a one-relationship identifier it is
  one `expression`. With a composite identifier it is `referent_mappings`,
  one per relationship of the ontology's `identify_by`, in that order; each
  takes its columns by the identifying fact type, never by position. A
  value component is an `expression`. An entity component nests that
  entity's own referent mappings, down to the `gnd_reference` relationship of
  a simple identifier. A value type never gets an object mapping.
- **Link mappings.** Every fact type the Rmap carries gets one tree, under
  the concept that owns its relationship, in that concept's relationship
  order. The tree has one node per role, in the relationship's role order.
  Each node maps the objects of its role from the columns that hold the
  role, and the last node names the relationship. Every node below the root
  names its `concept`. Trees are not shared between fact types. The
  generated `gnd_reference` relationship has no fact type and no tree.
  A tree nests one level per role, so a fact type with more than 32 roles
  has no tree; it keeps its table and is listed as `arity-over-limit`.
- **NULL.** A NULL in a mapping expression yields no object and so no link.
  Ossie does not define this; it is GND's reading. A unary fact type is a
  Boolean flag, so its tree is one root node whose expressions are
  `CASE WHEN <flag> THEN <key column> END`.
- **Absorbed subtypes.** A subtype absorbed into its supertype's table has
  no object mapping, because no column says which rows are its own. Its
  fact types are still link-mapped, rooted at the supertype table's key.

**The `GND` extension.** The mapping carries one custom extension with
`vendor_name: GND`. Its `data` is canonical JSON, without the trailing
newline, under the schema id `gnd-ossie-relational/1`:

| Member | Value |
|---|---|
| `model_identity` | The model's canonical identity. It changes with a `sample_population`; nothing else in the two files does. |
| `ontology_sha256`, `semantic_model_sha256` | The bare hexadecimal SHA-256 of the exact ontology and semantic-model bytes of the same run |
| `rmap_variant` | `halpin` |
| `dispositions` | Every row of the Rmap's one walk: each fact type and each constraint, with `carried_as` or a `reason` |
| `concepts` | Entity concepts with a table and no object mapping, each with a reason: `subtype-absorbed` or `identification-differs` |
| `unmapped_links` | Present only when not empty: carried fact types with no link mapping, each with the reason `identification-differs` or `arity-over-limit` |

`identification-differs` means the ontology does not identify an object type
the way its key columns do, so no object mapping for it can be written. An
objectification keyed by its own fact type is one example. A projected
unit-based identifier uses an expression over the unit-based key column.
For simple logical keys, the ontology and Rmap must agree on both the key
kind and the reference target before the mapping emits an expression.
Every fact type the Rmap carries is therefore either named by exactly one
link tree or listed in `unmapped_links`, with one of those two reasons. `--strict` does not refuse any of
these: they are listed, not refused.

### Physical binding

`--physical-binding FILE` makes the semantic model describe tables the caller
delivers, and maps the ontology onto those tables. The built-in relational
mapping is then not run. The ontology, sidecar and loss report are the bytes
of a run without the flag. The flag cannot be combined with
`--ontology-only` (exit 64), and a missing file exits 66.

The file is JSON, at most 10 MiB, under the schema `gnd-physical-binding/1`.
The packaged schema `gnd/schema/physical-binding.schema.json` defines its
members and is closed at every level; this section states only what the
members mean.

**Tables.** This part uses only the binding.

| Binding | Semantic model |
|---|---|
| A table | One dataset, in sorted table-name order. `name` and `source` are the table name as written, which may be schema-qualified. Its `GND` extension is `{"source_kind":"physical"}`. |
| A column | One field, in the binding's own column order |
| `sql_type` | `datatype`, through the map below. The raw text is kept on the field as `{"sql_type": …}`. |
| `primary_key`, `unique_keys` | The dataset's keys, as given |
| `references` | The columns of one table whose `references` name the same table and column list are **one** foreign key, and one relationship. They pair with the referenced columns in the table's column order. A table's foreign keys are ordered by their first column, and named by the relational mapping's rule. |

Names are written as given, and quoted in expressions like any other: a
regular identifier uppercased, any other name, such as the schema-qualified
`fin.refunds`, as given. Two tables, or two columns of one table, that Ossie
reads as one identifier are refused: two regular identifiers equal after
uppercasing, such as `cust` and `Cust`. Two names that are not regular and
differ only in case, such as `fin.cust` and `FIN.CUST`, are two tables.

**SQL types.** A type is words of letters, digits and underscores separated
by spaces, with at most one parenthesized list of unsigned integers after a
word; a word after the list needs its space too. Its name is
the words, casefolded and joined by one space. The map is closed:

| Ossie data type | Names |
|---|---|
| `String` | `char`, `character`, `varchar`, `character varying`, `nchar`, `nvarchar`, `text`, `string`, `uuid` |
| `Integer` | `smallint`, `integer`, `int`, `bigint`, `tinyint`, `int2`, `int4`, `int8`, `serial`, `bigserial`, `long`, `short`, `byte` |
| `Decimal` | `numeric`, `decimal`, `dec`, `number` |
| `Float` | `real`, `float`, `float4`, `float8`, `double`, `double precision` |
| `Boolean` | `boolean`, `bool` |
| `Date` | `date` |
| `Time` | `time`, `time without time zone` |
| `DateTime` | `timestamp`, `timestamp without time zone`, `timestamp_ntz`, `datetime` |
| `DateTimeTz` | `timestamp with time zone`, `timestamptz`, `timestamp_ltz` |
| `Opaque` | `bytea`, `binary`, `varbinary`, `blob`, `json`, `jsonb` |

Any other type leaves `datatype` absent. It is never a refusal.

**Roles.** `roles` gives, for a fact type and a role, the ordered columns
that hold the role.

- **Names.** Fact type ids, object type ids, table names and column names
  match exactly. A role name matches after Unicode compatibility
  normalization (form KC), casefolding, and dropping every character that is
  not a letter or a digit. This is its own rule, not the near-miss
  normalization of the why-not report.
- **A column** is written `{table, column}`, or as the string `table.column`.
  The string is looked up among the declared tables and columns and never
  split, because a table name can contain a dot.
- **A role played by a value type** has one column. **A role played by an
  entity type** has one column per part of that entity's identifier, in the
  ontology's `identify_by` order, an entity part expanded in turn. An
  identifier that nests more than 8 entities deep is not followed: that
  entity is treated as one the ontology does not identify, so a fact type
  through it is listed as `identification-differs` and its column count is
  not checked.
- **A bound fact type** has every role bound. With all its columns in one
  table it gets a link mapping, as under the built-in mapping. Across
  tables, it is listed as `spans-tables`.
- **`extension_roles`** has the same shape and is checked the same way. It
  produces no link mapping; its entries are listed in the extension.
- **Surrogate keys.** A role held only through a generated id has no column
  with the entity's identifying values, so it cannot be bound. Leave that
  fact type out of `roles`; it is then listed as `unbound`. Its foreign key
  still becomes a relationship.

**Targets** are optional. `{kind: identifier, object_type}` on every column of
a table's primary key makes the table the object type's home; the object
type then gets an object mapping over that key, when the key is exactly the
columns its identifier is bound to there. `{kind: role, fact_type, role}`
and `{kind: reference, object_type}` add nothing: they only have to agree
with `roles`.

**The listing.** The mapping's extension has no `rmap_variant` on a binding
run. It gains `binding_sha256`, the bare hexadecimal SHA-256 of the binding
file, and `extension_roles`, the resolved entries as
`{fact_type, role, table, columns}`.

| Element | Disposition |
|---|---|
| A fact type bound in `roles`, in one table | `columns`, the table, then its roles' columns in role order, each once |
| A fact type bound across tables | `spans-tables` |
| A fact type bound only in `extension_roles` | `extension-role` |
| Any other fact type | `unbound` |
| A confirmed alethic uniqueness whose roles are bound in one table | `primary_key` when its columns are the table's primary key; `unique_key` when they are one of its unique keys; otherwise `not-in-binding`. An external uniqueness is placed by the columns of the roles it names, also when one of their fact types spans tables; across tables it is `spans-tables`. |
| Any other uniqueness | `uniqueness-not-confirmed` |
| A constraint of a fact type that is not carried | that fact type's reason |
| Every other constraint | `not-relational`. A binding carries no nullability, so this includes `mandatory`. |

When a table has no `unique_keys` member, each such uniqueness that is not
the primary key becomes a unique key of the table, one per column set. When
the member is present, nothing is added.

**Refusals.** A refused binding exits 3 with its rule id on standard error
and publishes nothing. The checks run in this one order, and within a rule
the first violation in sorted order is reported:

| Step | Rule ids |
|---|---|
| The file | `binding:not-a-file`, `binding:size`, `binding:syntax` (not JSON, a non-finite number, nesting past the limit, a duplicate member, an integer too long to read, a string that is not Unicode text) |
| The document | `binding:schema`, with the RFC 6901 pointer of the first violation in sorted pointer order |
| The model's own refusals | unchanged |
| Names | `binding:name-collision`, `binding:unknown-table`, `binding:unknown-column`, `binding:ambiguous-column`, `binding:unknown-fact-type`, `binding:role-name` (a role name with no letter or digit, or two that normalize alike, in the model or the binding), `binding:unknown-role`, `binding:unknown-object-type` |
| Contradictions | `binding:reference-group` (a foreign key with a different number of columns than it references), `binding:reference-not-a-key` (the referenced columns are not the target's primary key or a declared unique key, as a sequence), `binding:partial-fact-type`, `binding:role-arity`, `binding:target-mismatch`, `binding:key-role` (a key column of a home table holds a role that is neither played by the home object type nor part of its identifier), `binding:incompatible-keys` (one column holds two object types that are unrelated, neither a subtype of the other nor part of the other's identifier) |
| `--strict`, then size, then collision | unchanged |

### Import a pinned ontology

`gnd import ossie FILE --out MODEL` accepts an Ossie ontology in JSON or
YAML. If `FILE.gnd.json` is present, the reader verifies the exact ontology
SHA-256 and restores GND source pointers. It checks an adjacent
`FILE.loss.json` against the sidecar when that report is present. Import
always compares the restored identity with the sidecar's source identity.
A mismatch is a refusal when the accompanying report claims a lossless
export. When import proceeds, `source_identity_verified` states whether
the restored identity matched. Keep the ontology and sidecar together when you need a GND round trip.
Exported omissions remain omissions on import.

Without a sidecar, import admits the supported declarations of a foreign
ontology. It uses deterministic GND IDs, direct references through a
single supported identifying link, subtype links and first readings that
bind every role of a supported relationship. Unsupported composite identifiers
are recorded as refusals. Root entities that need one of those identifiers
and relationships that refer to those entities are omitted. Formulas,
mappings and additional readings receive per-pointer refusals. The exact
pinned Flights example carries verifiable Apache Ossie provenance for its
projected multiplicities. Multiplicity declarations from unversioned
foreign inputs are reported as refusals.

The reader validates with vendored schemas and caps each input file at 10
MiB unless `--max-input-bytes N` sets another bound. The bound applies to the
read and the parse of the ontology, the sidecar and the loss report, and twice
N bounds the import loss report it writes. The restored model keeps its fixed
10 MiB cap (`ossie-import:model-size`). Export caps each artifact it writes at
10 MiB unless `--max-output-bytes N` sets another bound. An artifact above the
bound refuses the whole export with `ossie:output-size`, exit 3, and nothing
is written: no file is truncated. Either N is a whole number of bytes from 1
to 268435456 (256 MiB); any other value is a usage error, exit 64, before any
input is read. The import command
publishes a JSON model and `MODEL.loss.json` together, or uses the report
path given by `--loss-report`. The report names its source digest and
available source model identity, and records one disposition per tracked
pointer. Exit 3 gives a value-free `ossie-import:<rule>` refusal. Exit 11
indicates an output collision.

### The import loss report

The import report uses `gnd-ossie-import-loss/1`. It is a different document
from the export report, which uses `gnd-ossie-loss/1`, and it is not checked
against the packaged export report schema. Its members are:

| Member | Value |
|---|---|
| `schema` | `gnd-ossie-import-loss/1` |
| `document_sha256` | The bare hexadecimal SHA-256 of the exact ontology bytes that were read. |
| `source_model_identity` | The sidecar's `model_identity`, or `null` for an ontology without a sidecar. |
| `source_identity_verified` | `true` when the restored model's identity equals `source_model_identity`, otherwise `false`. It is `false` without a sidecar. |
| `dispositions` | One row per tracked pointer, each with `pointer`, `disposition` and `reason`. |

With a sidecar and an adjacent export report, the rows are the export
report's rows, unchanged, and their pointers address the GND source. With a
sidecar and no report, every restored source pointer has the disposition
`extension` and the reason `gnd-source`. Without a sidecar, the pointers
address the ontology document, and each row is one of these:

| Disposition | Reason | Meaning |
|---|---|---|
| `native` | `projection` | The import read this node into the model. |
| `refused` | `foreign:unsupported` | The import omitted this node. |
| `refused` | `foreign:decimal-domain` | A value concept extends the built-in Decimal. The link is omitted. |

### Import refusal rules

An import that is refused prints one line, `ossie-import:<rule>`, on standard
error and writes nothing. The line never contains a value from the input. The
exit code is 3, except for `output-exists`, which exits 11. These are all the
rules. A caller may branch on them.

| Rule | The import refuses when |
|---|---|
| `input` | The ontology file is missing, is not a regular file or cannot be read. |
| `input-size` | The ontology file is larger than 10 MiB. |
| `syntax` | The ontology is not JSON or YAML that the input policy admits, or it holds text that UTF-8 cannot encode. |
| `schema` | The ontology does not validate against the pinned Ossie ontology schema. |
| `concept-name` | Two concepts share a name, or a concept uses the name of a built-in type. |
| `relationship-name` | Two relationships of one concept share a name. |
| `reference` | An `extends` parent or a role concept is not declared, or an `identify_by` entry names no relationship of the concept or its ancestors. |
| `cycle` | The `extends` links form a cycle. |
| `reference-budget` | Resolving `identify_by` entries through the `extends` links exceeds the work limit. |
| `sidecar-input` | The sidecar exists and is not a regular file or cannot be read. |
| `sidecar-input-size` | The sidecar is larger than 10 MiB. |
| `sidecar-syntax` | The sidecar is not JSON that the input policy admits. |
| `sidecar-header` | The sidecar does not have exactly the four members `schema`, `model_identity`, `document_sha256` and `elements`, its schema name is not `gnd-ossie-sidecar/1`, or an identity or digest is malformed. |
| `binding` | The sidecar's `document_sha256` is not the digest of the ontology bytes. |
| `sidecar-entry` | An `elements` group or entry has the wrong shape, an entry has an unknown `kind` or extra members, or a `copy` entry points at a value that is not a scalar. |
| `sidecar-pointer` | A source pointer is malformed, too deep, repeated or has no parent entry, the array indices under one entry are not consecutive from 0, a scalar entry has children, the root entry is missing, or a `copy` entry points at nothing in the ontology. |
| `report-input` | The adjacent export report exists and is not a regular file or cannot be read. |
| `report-input-size` | The adjacent export report is larger than 10 MiB. |
| `report-syntax` | The adjacent export report is not JSON that the input policy admits. |
| `report-schema` | The adjacent export report does not validate against the packaged `gnd-ossie-loss/1` schema. |
| `report-binding` | The report's `model_identity` or `document_sha256` differs from the sidecar's. |
| `report-pointer` | The report repeats a pointer, omits a restored pointer, marks a restored pointer as refused or an absent one as kept, or holds a refused pointer whose parent does not account for it. |
| `foreign-empty` | An ontology without a sidecar yields no object type that the import supports. |
| `model` | The restored or projected document cannot be serialized, or GND does not admit it as a model. |
| `model-size` | The restored or projected model reaches 10 MiB. |
| `model-identity` | The restored model's identity cannot be computed, or it differs from the sidecar's while the adjacent report records no refusal. |
| `loss-size` | The import report would exceed 20 MiB. |
| `output-exists` | An output path already exists. Exit 11. |
| `output` | The model and report cannot be published for another reason. |

A relationship of a foreign ontology whose first reading does not bind each
role once is not a refusal of the import. The relationship is omitted and its
pointers are reported as `foreign:unsupported`.

### Named composite value types

For a value type, `components` can replace `primitive`. It maps one to 64 unique component identifiers to scalar primitives. A population that supplies the corresponding model represents a value by a closed mapping with all declared scalar fields. Key order does not affect value identity. A bound variable can supply a named member to an exact term using `{of: "$variable", component: field_name}`. Model validation resolves the field and its primitive before evaluation.
