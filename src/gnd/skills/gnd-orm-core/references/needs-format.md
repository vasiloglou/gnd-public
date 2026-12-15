# Needs file format (`gnd-needs-v1`)

A needs file lists what a set of questions asks of one model. Each need names
its parts and gives a *binding*: a derivation body over the model that returns
the need's rows. `gnd needs check MODEL NEEDS` tests every binding against
made-up populations. A pass gives evidence about storing inputs. It does
not establish that the question's answer is right. This page is the
normative home of the format and of the check's outcomes.

A needs file is untrusted input. It is YAML or JSON of at most `1048576`
bytes, without aliases. An explicit YAML string such as `!!str 007` means
the same as `"007"`, including in a key. Unknown tags, duplicate keys after
conversion and unknown keys are refused. A refused file makes the command
exit 3.

## The file

```yaml
format: gnd-needs-v1
needs:
  - id: overdue-loans
    question: Which books does a member have on loan, and when are they due?
    parts:
      - {name: member, kind: entity, parameter: true}
      - {name: book, kind: entity}
      - {name: due, kind: value, primitive: Date}
    constants: {term: short}
    grain: loan
    rows_per_instance: many
    binding:
      body:
        - {fact_type: loan_by_member, bind: {loan: "$l", member: "$member"}}
        - {fact_type: loan_of_book, bind: {loan: "$l", book: "$book"}}
        - {fact_type: loan_due_on, bind: {loan: "$l", due: "$due"}}
        - {fact_type: loan_has_term, bind: {loan: "$l", term: "$term"}}
      head: {member: "$member", book: "$book", due: "$due"}
```

| Key | Required | Meaning |
|---|---|---|
| `format` | yes | The text `gnd-needs-v1` |
| `needs` | yes | 1 to `128` needs |

Each need:

| Key | Required | Meaning |
|---|---|---|
| `id` | yes | A name, unique in the file |
| `question` | no | The question in words; not read by the check |
| `parts` | yes | 1 to `32` parts: what a row of the answer consists of |
| `constants` | no | The question's givens, by name: values the question fixes, such as the measure it asks about |
| `grain` | yes | A name for what one row is about. Two needs with different grains mean different things |
| `rows_per_instance` | yes | `1` or `many`: how many rows one instance of the need yields |
| `binding` | yes | How this model answers the need |

Each part:

| Key | Required | Meaning |
|---|---|---|
| `name` | yes | Unique in the need. Part names are the file's vocabulary: one name means one thing in every need, and two names mean two things |
| `kind` | yes | `entity` or `value` |
| `primitive` | no | For a value part, the primitive its values have |
| `parameter` | no | `true` when the question supplies the part; default `false` |

A text is at most `512` characters and is text that UTF-8 can write. A
constant or a term is a text or an integer of at most `256` bits. A constant is a value: a text that starts with `$` is refused there.

## The binding

A binding is one derivation clause, or `clauses` holding 1 to `8` of them. A
clause has the keys of a structured derivation rule in
[representation-format.md](representation-format.md#orm--derived-fact-types):

| Key | Required | Meaning |
|---|---|---|
| `body` | yes | 1 to `32` atoms. An atom has `fact_type` and `bind`, which gives 1 to `16` roles a term each |
| `negate` | no | Atoms that must have no match |
| `where` | no | Comparisons, each with `operator`, `left` and `right` |
| `head` | yes | The roles of a returned row and the term each takes. Every clause has the same head roles |

Beside its clause or `clauses` a binding may have:

| Key | Meaning |
|---|---|
| `constants` | Values this model needs to fix the need's meaning, by name. They are the binding's own: another model may need none. A name appears in the need's `constants` or here, not both |
| `part_roles` | For a part whose head role has another name: part name to head role |
| `head_types` | For a head role that no body variable fills, or that the clauses fill with different types of which none is a supertype of the others: head role to object type |

A term that starts with `$` is a variable. A variable named after a constant
stands for that constant's value, so `$term` above reads `short`. Any other
term is a literal.

A part is *held* by the head role of its name, or by the role `part_roles`
gives. It is *bound* when, in some clause, that head role takes a variable of
the clause's body. A head role that holds no part must take a literal or a
variable of the clause's body; otherwise the file is refused.

## The check

`gnd needs check MODEL NEEDS [--population POPULATION]` writes one JSON report
to standard output. For each need it reads the binding, then evaluates it over
made-up populations with the derivation evaluator, and names one outcome.

| Outcome | Meaning |
|---|---|
| `pass` | No failure was found |
| `part-not-bound` | A part is not bound |
| `join-not-connected` | The atoms of a clause's body fall into groups that share no variable. A constant joins nothing |
| `neighbour-matched` | An instance of another need changes this need's rows |
| `instances-cross-joined` | Two instances that share one part return rows that neither returns alone, or lose some |
| `kind-mismatch` | A part is bound in a role played by a type of the other kind, or of another primitive |
| `unchecked` | No failure was found and some population could not be evaluated |

When several failures apply, `outcome` is the first in the order of the table
and `also` lists the rest.

### Made-up populations

A *true instance* of a clause is its body with a fresh value for every
variable. A value is typed by the object type that plays the role; a type with
a value constraint takes an allowed value. Rational witnesses use fraction
text, Float and Number use JSON numbers, and Duration uses whole days.
An atom over a fact type that a reference population owns takes a row
from its pinned population. The evaluator retains that ownership.

For structured derived and semiderived facts, the check unfolds a single
positive derivation clause into stored atoms.
Local variables are private to each invocation. Repeated head positions
must agree, even through nested calls. Conflicting assignments leave the
probe `unchecked`. So do multiple alternatives, a derived `where`, or a
computed head (including functions and aggregates), even when another atom
binds the same variable. A derived `negate` is supported only when the
binding projects the entire single atom, its positive witness supplies
all required fact types and the evaluator verifies the projected witness.
Otherwise it leaves the probe `unchecked`. The original rule still governs
the rows reported over a supplied population.

The evaluator applies the binding's own `negate` and `where` to the
made-up values. When a true instance returns no row the
need is `unchecked`. A binding that reads a role declaring `redact` is
protected. Its probe is never built, compared or evaluated in either
disclosure mode, and it is no other need's neighbour. A literal in a
derived head supplies the value of the variable it fills. A constrained
type gives a second instance an allowed value the first does not have
for that type, where there is one. An instance is
made consistent with the model's alethic uniqueness constraints before it is
used.

A *neighbour* of a need is another need of the file that shares a fact type
with it and either has another `grain`, or holds a part of another name in a
role where this need holds one. Needs that differ only in a question constant
are not neighbours: the constant tells them apart. The neighbour's instance is
its own body joined with this need's body on the fact types both use. Where the
two disagree the neighbour's binding wins, except that the instance answers
this need's question constants. It shares this need's parameters, and its
entity parts unless the neighbour holds only parts of other names in the same
place, and has its own values elsewhere. A binding constant acts exactly
like an inline literal at each occurrence.
Equal literals in separate positions do not join those positions. The
order in which parts are written does not matter. Adding it to the true instance must
leave the rows as they were. A neighbour's instance that the model's alethic
uniqueness constraints rule out beside the true instance is not built.

*Two instances sharing a part* are built for each bound part in turn. Where an
alethic uniqueness constraint of the model ties a row of the second instance
to the first, the second takes the first's values. Deontic constraints are not
applied, because data may break them. The rows of both together must be the
rows of each alone. For a need with `rows_per_instance: 1` and one parameter,
a second instance sharing that parameter is the same instance and is not
built; a true instance of such a need must return one row.

For a binding with `clauses`, each clause must return a row from its own true
instance; a clause that returns none leaves the need `unchecked`. One instance
that satisfies every clause must
return no more rows than one clause's instance does. The clauses share the
need's parameters and entity parts. Variables for a shared part stay equal.
If its head literals disagree, they stay distinct and the check does not
choose one of them for the shared variable. Each later clause is laid
over the body so far: as many of its atoms as can be are taken to be atoms
already there, by making their terms equal in both directions, and the
others are added. Two atoms with different literals in one role stay two
facts. Where alethic uniqueness makes such an instance impossible the clauses
exclude each other and nothing is checked. A surplus is reported as
`neighbour-matched`.

For neighbours and for clauses, repeated uses of a fact type are paired
one to one. The check tries every equally large fit within its budget.
Incompatible assignments cannot supply evidence of a mismatch. A proven
failure stands even if a later probe is incomplete.

Two independent lists joined through one part can produce a many-to-many
result. The check flags the extra combinations even when the question
intends every pair. Name each part consistently across needs and give
different meanings different names. Use `part_roles` to preserve the mapping
when a part name differs from a model role.

All needs of a file are read against the model before any is checked.
Includes keep their pins and ownership. An unattended model must supply
a citable source passage for the temporary binding. Only passages from
documents the root declares qualify. Without one, the file is refused at
the affected need. A head variable that no body atom of its own clause binds refuses the file, unless
no clause binds the part it holds: that need is `part-not-bound`.

### Limits

One need is evaluated over at most `256` made-up populations and one file over
at most `1024`. Past a population limit the remaining checks are `unchecked`.
Before evaluation, the checker verifies that a body unfolds to at most `256` atoms.
The size check counts all alternative bodies of a derived rule together,
including repeated atoms. Two alternatives of `128` stored atoms each meet
the limit but still leave the probe `unchecked`. Two of `129` exceed it.
A longer unfolding or a rule that leads back to itself refuses the file.
Each need has separate budgets for fitting
reference rows, pairing neighbours and fitting clauses together. Each
budget allows `100000` steps. Exhausting the
budget before completion leaves an explicit `unchecked` reason. Separate
evaluations of individual clauses count toward both population limits.

### The report (`gnd-needs-report-v1`)

```json
{"format": "gnd-needs-report-v1", "model_id": "urn:example:lending",
 "counts": {"pass": 1},
 "needs": [{"id": "overdue-loans", "outcome": "pass", "also": [], "findings": [], "unchecked": []}]}
```

Each finding has an `outcome` and a `detail` sentence. `unchecked` lists what
could not be evaluated and why. With `--population` each need also has
`population_rows`: `status`, and when the status is `complete` the `count`
and the `rows` the binding returns over that population. The population is
admitted as `gnd check` admits it: one that the model refuses, or that
supplies facts a reference population owns, refuses the run. A binding that
reads a role declaring `redact` has the status `protected` and no rows, in
every disclosure mode.

| Exit | Meaning |
|---|---|
| 0 | Every need passes |
| 1 | At least one need fails |
| 3 | The model, the needs file or the population is refused, or a binding names a fact type, role or object type the model lacks, or the model's validator refuses a binding |
| 4 | No need fails and at least one is `unchecked` |
| 66 | A file is missing |
| 74 | A file cannot be read |

## The completeness review (`gnd-needs-review-v1`)

`gnd needs review MODEL NEEDS` writes one JSON report to standard output. It
reads each value a need fixes: a constant of the need, a constant of its
binding, and a value written in place of a variable in a body or negated atom.
Each is read with the role its binding gives it. The closed lists of a role are
the value constraints on its object type, on each supertype of it, on the value
type that identifies it, and on the role itself. They are read wherever the
model declares them, at model level or inside a fact type. A value that any one
of those lists does not allow is an item. A value in a role with no closed list
is not read. A value and a listed value are equal when both are texts and the
same, both are truth values and the same, or both are numbers of the same
amount, however each is written.

The report's keys:

- `format`: the text `gnd-needs-review-v1`;
- `needs`: the number of needs read;
- `constants_checked`: the number of distinct fixed values that fell on a
  closed list. Within one need, a value is counted once for each object type,
  however many times the need fixes it;
- `outside_closed_list`: the items, in the order of the file. Each holds
  `need`, `constant` (its name, or null for a value written in the binding),
  `value`, `object_type`, `fact_type` and `role`.

It exits 0 with no item, 1 with one or more, 3 for a refused model or needs
file, 66 for a missing file and 74 for an I/O error. It evaluates nothing and
reads no population: a reference population the model pins is not opened, so
the review runs before the catalogue is complete.
