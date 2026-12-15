# The catalogue of a closed list

**Normative.** This page is the one home of how GND knows the catalogue of a
closed list, what `gnd catalogue check` reports and what `gnd extract
--value-lists` carries of it. The reader is `gnd.catalogue`.

A *closed list* is a type-wide `value` constraint on a String value type: the
values a role of that type may take. Its *catalogue* says what each value
means. A catalogue is held as fixed facts: rows of a
[reference population](population-format.md) that the model declares and pins
by digest. No model key names a catalogue. GND knows it by shape.

## The catalogue fact types

A fact type is a *catalogue fact type* of the String value type `T` when all
of these hold:

- a declared reference population owns it;
- it has exactly two roles;
- one role is played by `T`;
- the other role is named `definition`, `alias`, `exclusion` or `example`
  and is played by a String value type.

The role's name is the *field*. The order of the two roles does not matter. A
fact type of this shape that no reference population owns is an ordinary fact
type. A fact type with two field-named roles, or with none, is not a
catalogue fact type.

| Field (role name) | Printed as | Meaning | Per value |
|---|---|---|---|
| `definition` | `definition` | What the value means | exactly one |
| `alias` | `aliases` | Another wording a document may use for the value | any number |
| `exclusion` | `exclusions` | What the value does not cover | any number |
| `example` | `examples` | A wording or a case that is the value | any number |

A list is *catalogued* when its type has a `definition` catalogue fact type.
Every type-wide String list on the type shares the type's catalogue, whatever
the list's status or modality.

```yaml
object_types:
  - {id: measure, kind: value, primitive: String}
  - {id: definition_text, kind: value, primitive: String}
fact_types:
  - id: measure_has_definition
    reading: "{Measure} is defined as {DefinitionText}"
    roles:
      - {object_type: measure, role_name: measure}
      - {object_type: definition_text, role_name: definition}
reference_populations:
  - {id: catalogue, path: catalogue.pop.json, sha256: "...", fact_types: [measure_has_definition]}
```

## `gnd catalogue check MODEL`

Prints one JSON report, `gnd-catalogue-report-v1`, on standard output.

| Key | Content |
|---|---|
| `format` | `gnd-catalogue-report-v1` |
| `lists` | One entry per type-wide String list, ordered by object type and constraint |
| `counts` | The number of lists per outcome |

Each entry of `lists`:

| Key | Content |
|---|---|
| `object_type` | The String value type |
| `constraint` | The rule's `id`, or its location in the model |
| `status`, `modality` | As the rule declares them |
| `outcome` | `pass`, `fail`, `unchecked` or `no-catalogue` |
| `sources` | Field to the catalogue fact types that hold it |
| `protected` | The fields with a catalogue fact type that a `redact` declaration hides |
| `other_values` | How many allowed values of the list are not strings |
| `values` | Per allowed String value, how many texts each field with no protected fact type holds. Empty for `no-catalogue` |
| `findings` | Each with `finding` and `value` |

| Finding | Meaning |
|---|---|
| `missing-definition` | An allowed value has no definition row |
| `several-definitions` | An allowed value has two or more different definitions |
| `unlisted-value` | A catalogue row, of any field, is about a value that no type-wide list of the type allows |

| Outcome | Meaning |
|---|---|
| `pass` | Catalogued, no finding |
| `fail` | Catalogued, at least one finding |
| `unchecked` | Catalogued, no finding in what could be read, and the list could not be checked whole: a `definition` fact type is protected, or the list allows a value that is not a string |
| `no-catalogue` | The type has no `definition` catalogue fact type. Not a failure |

The report names values and counts texts. It never prints a definition, an
alias, an exclusion or an example. A catalogue fact type either of whose
roles declares `redact` is not read: its field is listed under `protected`.
It hides its own rows and no other's: a second fact type of the same field
is read and its findings are reported. While a `definition` fact type is
protected no value is reported as `missing-definition`, since its definition
may sit where it cannot be read.

| Exit | Meaning |
|---|---|
| 0 | No list has the outcome `fail` or `unchecked` |
| 1 | A list has the outcome `fail` |
| 4 | No list fails and one is `unchecked` |
| 3 | The model or a reference population is refused (shape, digest, unknown fact type) |
| 66 | A file is missing |
| 74 | An I/O error |

## What the extraction bundle carries

With `--value-lists`, the vocabulary block of `gnd extract` gains one line per
allowed value of each catalogued list, after the list lines:

```text
String catalogue for "measure" value "revenue" (status confirmed, modality alethic): definition "..."; aliases ["..."]; exclusions []; examples ["..."]
```

Every string is written as JSON, so no text can start a line or close its
quotes. Only the fields the type has a catalogue fact type for are written. A
protected field is left out, and a list whose definitions are protected has
no line. A value with no definition has `definition null`; one with several
has the list of them. Without `--value-lists` the bundle carries no catalogue
text.

Check the pairing of each value with its own definition. For example, swapping
two definitions preserves the count but changes both meanings. If a reference
population omits one definition, the check names that value under
`missing-definition` until its definition is supplied. A growth reply alone
does not supply a reference population.

## Fixed supplied facts and extraction

A fact type that a reference population owns holds supplied facts, not facts
to find in a document. In every bundle, with or without `--value-lists`:

- it is not in `header_template.covers` and is listed as not applicable in
  `applicable.json`, with the reason `reference-owned fact types are fixed
  supplied facts and are outside document extraction scope`;
- it is not in the projection schema;
- its reading stays in the verbalization, followed by the line
  `  Fixed supplied facts: not extracted from documents.`;
- the guidelines file says the same as a bullet.

This holds for every reference-owned fact type, catalogue or not.
