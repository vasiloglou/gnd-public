# Models, populations, and evidence formats

GND artifacts answer different questions and have different versioned
contracts. Keep them separate even when they refer to the same model. A model
version, a report schema version, and the package version are independent
identities.

## The two starting artifacts

A **model** declares object types, fact types, constraints, provenance, and
optional operations, derivations, and fixed references. A **population**
provides instances and facts for that vocabulary and declares what it covers.
Both accept the supported YAML/JSON representation; a `.json` suffix does not
turn a file into a different semantic model.

`population.model` is a model reference label; `model_id`, when declared,
checks compatible identity. Neither means “open any path written inside this
data.” Pass the actual model explicitly to the API or command. Coverage says
which fact types the population addresses. An absent relation is not silently
equivalent to a deliberately covered empty relation.

Use complete tutorial checkpoints as starting examples. A schema fragment in
a guide illustrates one construct and is not a complete loadable model.

## Canonical references

| Artifact or concern | Authoritative reference |
|---|---|
| Model YAML/JSON, operations, derivations, temporal terms, references | [Representation format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md) |
| Shared vocabulary and project-owned rules | [Model includes (version 5)](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#model-includes-version-5) |
| Extraction and answer scores (`gnd score`) | [Scoring format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-question-rules/references/scoring-format.md) |
| Accepted population and report (`gnd accept`) | [Acceptance format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-question-rules/references/acceptance-format.md) |
| Question rules, cases and comparison reports (`gnd rules check`) | [Rules and cases format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-question-rules/references/rules-format.md) |
| Needs files, the round-trip check of a binding (`gnd needs check`) and the completeness review (`gnd needs review`) | [Needs file format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/needs-format.md) |
| The catalogue of a closed list and its check (`gnd catalogue check`) | [Catalogue format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/catalogue-format.md) |
| Decisions on the rules an unattended model proposes (`gnd ontology run decide`) | [Decisions format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/decisions-format.md) |
| The run record, status report, checkpoint packet with its family outcomes, gap report, resolutions file and readiness report of an ontology run (`gnd ontology run`, `gnd ontology gap-report`) | [Run format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-ontology/references/run-format.md) |
| The restructuring decision of the consolidation driver | [Restructuring](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-consolidate/references/restructuring.md) |
| Constraint families and checkability | [Constraint reference](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/constraint-reference.md) |
| Populations, typing, coverage and verdict bands | [Population format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/population-format.md) |
| Rule origins, proposal status and modality | [Provenance and modality](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/provenance-and-modality.md) |
| Structural model and population schemas | [Model schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/schema/orm-meta.schema.json), [population schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/schema/population.schema.json) |
| Operation invocation walk | [Steps schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/schema/steps.schema.json) and the representation format's walk contract |
| Check/report variants | [Report schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/report.schema.json) |
| Model comparison | [Diff contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/diff.reference.md), [diff schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/diff.schema.json) |
| Generated project and ownership | [Codegen contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-codegen/references/codegen-contract.md) |
| Static declarations and runnable smoke rows | [Architecture contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-codegen/references/architecture-contract.md) |
| Project agreement findings | [Conformance contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-conformance/references/conformance-contract.md) |
| Change proposals, previews and records | [Evolution contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-model-evolve/references/evolution-contract.md) |
| Recovered-code evidence | [Recovery contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-model-from-code/references/recovery-contract.md) |
| Extraction sidecars and document manifests | [Extraction contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-extract/references/extraction-contract.md), [rendering contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-render-doc/references/rendering-contract.md) |
| Anchor sidecars (versions 1 and 2) | [Anchor sidecars](anchors.md), [anchor sidecar schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/anchor-sidecar.schema.json) |
| Composition manifests and records | [Composition](composition.md), [manifest schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/composition-manifest.schema.json), [record schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/composition.schema.json) |
| Session contracts and outcomes | [Session skill](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-dev-session/SKILL.md), [v7 contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-dev-session/references/session-v7-contract.md), [v8 judgments](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-dev-session/references/judgment-contract.md) |
| Finite witnesses and bounded native bundles | [Witness contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-export/references/witness-contract.md), [export contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-export/references/export-contract.md) |
| Why-not answers | [Why-not reference](why-not.md), [why-not schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/why-not.schema.json) (`gnd-why-not/2`) |
| Which outputs carry values in each mode | [Disclosure](disclosure.md) |

Step numbers in errors start at two different values. A step with the wrong shape is
reported from 0, as in `$.steps[0]`. A wrong binding, an unknown operation or a failed
rule is reported from 1, as in `$.steps[1]`.

These links point into the repository's maintained specification and schema
sources. For a released integration, consult the same paths at the tag/commit
matching your installed package rather than assuming `main` is that version.

## Bind bytes without confusing the identities

Some identities bind normalized model/population representations; others bind
the raw file bytes. The format says which applies. Fixed-reference `sha256`
pins, for example, bind exact raw files; changing whitespace changes the pin.
Transition `model_digest` and `operations_digest` have different bases.
Obtain them from `gnd validate MODEL --trace`, rather than hashing the whole
model file and guessing.
The canonical model identity, a digest a caller can recompute without Python,
is defined in the representation format's "Model identity (canonical, versions
1 and 2)"; `gnd validate MODEL --identity` prints it and the document it hashes.
Wherever GND matches a `model_digest` you supply (a walk, a report read back, a
synth sidecar, a witness certificate), either identity is accepted, and GND
keeps writing the legacy value in its own reports; the representation
format's digest table states the rule.

An input refusal after a file change is useful information: the old evidence
described other bytes. Re-author or regenerate the appropriate dependent
artifact deliberately. Do not merely replace a digest to label old evidence
current without rerunning the step that produced it.

## Consume the right report

Check JSON, a session outcome, a conformance report, a witness certificate,
and a review synthesis are not interchangeable success records. Read the
schema version and command family first, then its findings and bindings.
Report version 15, written by `gnd check --rule-ids`, `--baseline` or
`--allow-vacuous`, is described in the [rule-check report
reference](rule-check-report.md).
Report version 18, written for a call log, is described below.
Reference-aware reports can wrap the mechanical report, while the base diff
schema has its own shape. Use the [API examples](python-api.md) for concrete
access patterns rather than reaching into private evaluator internals.

### Call logs and trace rules

A version 7 model may have `trace_rules`. They are judged over a call log, a
steps file with `steps_schema: 2`. [Audit an agent's tool
calls](../how-to/audit-tool-calls.md) shows how to write both; the
[model schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/schema/orm-meta.schema.json)
and the [call log schema](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/schema/call-log.schema.json)
have every field.

Report version 18 has two parts. `report` is the ordinary walk report, of version
7, 8 or 9. `trace` has the trace rules:

| Field under `trace` | Content |
|---|---|
| `findings` | One entry for each decided rule and call: `rule`, `about`, `verdict`, `reason_code`, `cause`, `evidence`, `missing`, `message` |
| `pending` | Rules that still wait for a result or a later call |
| `not_applicable` | Rules that say nothing about a call |

`verdict` is `pass`, `fail`, `warning` (a failed deontic rule) or `unchecked`. A
`fail` has a `cause`:

| `cause` | Meaning |
|---|---|
| `absent` | There is no such call |
| `other-object` | The call was about another object |
| `result-differs` | It returned something else |
| `stale` | A later call ended the evidence |
| `not-current` | The facts do not agree |

An `unchecked` has a `reason_code`, and `missing` says what to look up:

| `reason_code` | Meaning |
|---|---|
| `trace:missing-result` | A result field was not recorded |
| `trace:unsettled-call` | Nobody knows whether a call took effect |
| `trace:overlapping-calls` | Two calls overlapped, and their order matters |
| `trace:state-unknown` | A fact is not known |
| `trace:partial-history` | Calls may be missing from the log |
| `trace:session-aborted`, `trace:budget-exhausted` | The session stopped early |
| `trace:work-limit` | The work limit ran out |

The exit code is the first that applies: 3 refused, 1 a rule failed, 4 a rule is
`unchecked` or `pending`, 2 a state rule had nothing to judge, 0. It covers both
parts. If a state rule reads a computed relation, list that relation under
`covers` with its starting rows. Otherwise the log is refused, or the code is 4
because the rule had no rows to read.

### File-local constraint defaults

A parsed JSON or YAML model may declare `defaults.constraints` with any of `source`, `status`, `modality` and `provenance`. Absent rule fields inherit their complete values. A supplied field, including null or an invalid value, wins and is validated as supplied. Provenance mappings replace each other as a whole. Each active inline, top-level or attached rule still has to meet its own evidence policy. Rejected proposals remain explicit. Defaults apply in the declaring file before include composition. The loader retains each affected rule's original source, address and inherited field names in `model.constraint_default_origins`; errors on an affected rule also identify its inherited fields. Raw source files and include digests retain their original bytes.

The loader bounds raw input and inherited-field expansion independently. Each source may contribute up to 10 MiB of raw input and up to 10 MiB of estimated added fields. Each copied field charges its ASCII JSON value size, its key length and four bytes of mapping overhead.

### Compact clauses and generated readings

A list at a fact type’s `derivation_rule` expands to a `clauses` mapping containing that list. Each member supplies its own body and head. Ordinary clause validation and evaluation apply in order. On a fact type, `generate_reading: true` supplies the fact identifier followed by one `{object_type:role_name}` placeholder per role in declaration order. Supply either an explicit reading or the generation directive. These forms work in both JSON and YAML source files, including pinned includes.

### Typed Python populations

Run `gnd codegen MODEL --out PROJECT --typed-rows` to add a derived `typed_rows.py` beside the generated tools. Import a `Row_<fact>` class and pass its instances to `make_population(rows, covers=[...])`. Keyword roles use the same Python symbol mapping as the generated tools. The typed reader takes a population path. Both entry points accept `model_path=` to locate the bound model after moving the project. A change in model content requires regeneration. The returned bundle provides typed `rows` and a detached `to_document()` for JSON interchange. Coverage is explicit, including for empty relations. The existing constructors in `tools.py` retain their dictionary interface.

The generated default model location is captured at generation time. Use `model_path` when the model moves. For a format-version-2 opaque value, pass `OpaqueValue("label")` in a typed row. The builder selects version 2 when needed. It also accepts `instances`, `model_id`, `label`, `producer` and `format_version`. The bundle exposes native loader warnings.

### Named composite values

Declare a value object type with `components: {region: String, id: Integer}` in place of its scalar primitive. Each population role or roster entry of that type carries exactly those fields, for example `{"region":"eu","id":7}`. Supply the model when loading the population. Field names and values determine identity independently of key order. Each component uses a scalar primitive, and a declaration admits up to 64 fields. A derivation head or comparison can select a member with `{of: "$key", component: region}`. The validator checks the member name and result type against the bound variable’s object type. Under typed codegen a value object named `key` generates `Value_key(region="eu", id=7)`; supply that object to its row constructor. Ordinary entities and multi-role keys retain their existing encodings.

### Count over a finite catalog

A count aggregate may name an asserted catalog atom, for example
`domain: {fact_type: catalogue, bind: {id: $i}}`. Its bindings cover exactly
the ordinary head group variables. The catalog is a membership filter. An
out-of-catalog contribution never creates a group. Each distinct covered
catalog key yields one row, including integer zero when the body has no
matching contributions. A covered-empty catalog yields no rows. Missing
coverage or an opaque cell in the asserted dependencies withholds the count.
The domain path admits up to 10,000 catalog rows and 10,000 candidate body
bindings. With no domain declaration, only contributing groups are materialized.

### Exact numeric values

Use the opt-in `Decimal` or `Rational` primitive with quoted text.
Decimal accepts an ASCII sign, digits and an optional fractional part, such
as `"-001.2500"`. Its canonical value is `"-1.25"`. Rational accepts a
signed numerator and strictly positive denominator, such as `"-04/06"`,
which becomes `"-2/3"`. Zero becomes `"0"` or `"0/1"`. There is a
1,024-character wire limit and a 4,096-bit limit for each reduced component.
Use `{decimal: "0.1"}` and `{rational: "1/10"}` in typed terms. Each
primitive has its own identity. Native checking and generated typed rows
preserve those values. Existing Number roles continue to accept JSON numbers.

Non-integer sum, min and max retain the input primitive. An average of
Decimal or Rational inputs returns Rational. Float and Number aggregates
operate on the exact ratios of the presented integers and finite binary64
values, rounding once at the result. Contributions are distinct by the
ordered over-binding and evaluated value. Values fold in canonical token
order, so input row order cannot affect the result. These new aggregates
admit up to 10,000 candidate body bindings. The same ceiling applies to
matched intermediate joins and component products. A source relation may be
larger when the join filters it down. These aggregates require each intermediate
numerator and denominator to fit in 4,096 bits. An unavailable aggregate
emits no partial group. Native integer aggregate behavior is unchanged.

`min` and `max` also accept Date and DateTime inputs and return one of the
inputs unchanged. DateTime values are compared as instants, so the offset
matters and the text order does not. A group that mixes values with and without
a UTC offset has no result, and the derivation is reported `unchecked`. `sum`
and `avg` over a Date or a DateTime are refused when the model is validated.
The rules for every input kind, for ties and for refusals are in
[Exact aggregates in derivation bodies](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#exact-aggregates-in-derivation-bodies).

Same-kind exact operands support add, sub, mul, neg and abs. For example,
`{fn: add, args: [{rational: "1/10"}, {rational: "2/10"}]}` yields
`"3/10"`. Apply `{fn: to_binary64, args: [{decimal: "0.1"}]}`
for explicit nearest-even binary64 conversion. This conversion permits
signed underflow to zero and refuses overflow. An aggregate whose mathematical
result is exactly zero emits positive zero, including a sum over negative zero. Ordinary div retains binary64
semantics. Decimal and Rational each use their declared wire representation.
