# The phase spec note

**What step 1 produces**, at `notes/phase-N-spec.md`. This is the artifact the
owner gates on and the reviewers read; it is also the design record the phase
record later cites. Written to be *scannable* — a reader looking for the exact
signature of one function should find it without reading prose.

## Required sections, in order

### 1. Status line

One line, stating exactly where the spec is: `awaiting owner review`,
`owner-decided (<date>)`, or `implementable once <the named thing> is signed
off`. A spec whose status a reader must infer is one an agent can start coding
against by accident.

### 2. Provenance

Where this spec derives from, by name and by revision — which plan section, which
prior phase records, which review rounds have run over which bytes. If a review
ran, state the reviewed digest and say plainly whether the current bytes are that
artifact. **Repaired bytes carry no review opinion of their own** and the spec
says so rather than implying the review covered them.

Mark applied changes at their site with a short tag (`(r1)` for a first review
round, `(o)` for an owner decision, and so on) so a later reader can tell a
reviewed sentence from an unreviewed one.

### 3. Obligations — the step 0 harvest

The table produced at step 0, inline. Every row from every source that assigns
this phase an obligation: the criteria, the residual, the section 9 row, the
ledger rows, the pin sites, the register classes, the inherited boundaries.

Each row names **where it is discharged in this spec**. A row with no discharge
column is an open item, not a completed harvest.

### 4. The standing rules, bound to this phase

Each of the plan's section 0 rules and the project's standing design rules
(`references/project.md`), bound to this phase's work **by name** — the
specific function, layer or document the rule constrains here, and the test
that shows it — or argued inapplicable in one sentence. See
[`standing-rules.md`](standing-rules.md).

Record the baseline, affected paths and owner-selected decision IDs here.
For each, bind the first public result and checkpoint, sole rule owner, reuse
choice and evidence, typed reader and consumer (including any reader audit),
and planned input and model variations. Name the independent expected results,
refusal and bypass control in §8. Scope any external predicate and its owner
ruling before implementation. Use the six duties in [standing rules](standing-rules.md).

### 5. Goal

One paragraph, in the vocabulary of the gate that will judge it. Exit codes and
bands, never adjectives: "exits 0", not "passes".

### 6. Design

In a project with a component index, open with a reuse table, one row per
capability the phase builds: the capability in plain words, the searches run
(`components_index.py search <words>`, twice with different words, plus the
`git grep` when the search missed), what was found, and the decision: `reuse`,
`adapt`, or `new` with the reason nothing existing fits. New code beside a
`canonical` component needs that reason on the page.

Module by module. For each: the path, an honest line estimate, and the **exact**
surface — function signatures with keyword-only markers where they matter, schema
fragments as literal JSON, enum members spelled the way the schema spells them.

> A spelling that differs between the schema and the implementation is a
> *silent* defect, not a loud one: it presents as a legitimate failure verdict on
> input that satisfies the rule. Write both spellings in the spec so the
> divergence is visible on the page.

Where the phase adds semantics, state the **normative order** and state which
document is its one home. Two homes disagreeing is a defect, not an ambiguity —
if the phase's work makes a second home diverge, one of them yields in this
phase and the spec names which.

#### Existing behavior the decision needs

Ask what would change the design if it proved false. Record one line per
declaration in the spec. Replace the placeholders with the full commit ID
and the SHA-256 of the retained output. Here only the listing matters.

```text
dvt-premises {"claims":{"hidden":{"kind":"measured","statement":"The scanner skips dot files.","observation":"visible","input":{"revision":"<commit>"},"command":"scan frozen","expected":"a.txt\nb.csv\n"},"csv":{"kind":"assumption","statement":"CSV may need quoting."}},"depends":["hidden"]}
dvt-observations {"visible":{"claim":"hidden","statement":"The scanner skips dot files.","input":{"revision":"<commit>"},"command":"scan frozen","actual":"a.txt\nb.csv\n","authorized":true,"artifact":{"path":"listing.txt","sha256":"<digest>"}}}
```

Use exactly these fields. IDs are case-sensitive, start with an ASCII
letter or digit and contain up to 64 letters, digits, underscores or
hyphens. Use unique JSON keys and list each required claim once in
`depends`. Only a measured claim may appear there. If the implementation
filters names itself, explain why, mark the prediction as an assumption
and use `"depends":[]`. An independent design may omit the declarations.
Put intended future behavior in the tests.

Use a full lowercase Git commit ID reachable at the decision or substitute
`{"path":"scanner.py","sha256":"<digest>"}` for both input objects.
Use lowercase 64-digit SHA-256 hex and literal, repository-relative paths
to regular files. Commit the inputs and output before approval. Match the
claim ID, statement, command and input exactly. Strings must be nonblank.
The actual result must equal the expected string and the output file's
UTF-8 bytes, including any final newline. JSON formatting is immaterial.

Reuse an authorized observation on the same input, including an expected
negative result. An unexpected result stays in the evidence. If proof is
missing, name the smallest authorized probe or explain how the changed
design removes the need. Only the affected decision waits. The owner
judges relevance and authority. Native approval verifies the declared
links and file bytes without running the command. The spec digest binds
both lines. Earlier rulings replay at their own commits.

### 7. Decisions

A numbered table (D1, D2, …) of everything the owner must rule on: the ledger
rows harvested at step 0, plus any question the design surfaced. Each row:
the question, the readings that disagree, and **what each reading costs** — most
usefully, whether they differ on the *exit code* rather than only on wording.

At first write every row is open. After step 2 each carries a ruling with an
owner mark and a date. A decision whose justification later proves wrong is
**re-argued on its real cost**, not quietly kept because the conclusion was
convenient.

### 8. Tests

The list, each entry naming the file, the case, and the **expected exit**. Every
criterion harvested at step 0 maps to at least one entry; every entry maps back.

Two rules the list is checked against before the spec is submitted:

- **Every declared branch has a case that can fail it.** Walk the branch table,
  not the code. This is the protocol's defining defect class.
- **Coverage is counted per branch, not per class.** A class whose second half
  is unreachable with the chosen fixtures is half-covered — and reachability
  is a property of the fixture, so closing it may mean editing the fixtures
  themselves.

### 9. Out of scope for this phase

Short, explicit, and separate from the plan's milestone-wide section 7. This is
what a reviewer must not ask for, and what the record's boundary section will
later repeat.

### 10. Size

Under `## 10. Size`, give one added-line estimate before approval.
Write it outside code fences. Use the same heading level for all numbered
sections. The reader takes the outermost numbered headings as sections.
If the spec opens with its only level-one heading, a number alone or
before a spaced dash identifies the document, as in `# 01 — Reader Spec`.
Without `.` or `)`, only an unpadded section number from 1 to 11 followed
by a label such as `9 Scope` sets the section level there.
Deeper headings stay inside §10 until the next heading at its level or above.
Use integer [low, high] ranges independent of time budgets and coding caps.
For example,

```text
dvt-estimate {"source":[20,40],"tests":[10,30],"fixtures":[2000,2700],"generated":[0,0]}
```

Omit an unknown category. Zero means you expect no additions. Freeze
the spec in the native approval chain or retain an explicit prose ruling
in `notes/phase-N-gate.md`. In prose, use the actual authorized decision
on a line just before the bound inputs. Use the literal heading below,
lowercase SHA-256 digests and the actual filenames.

```text
Owner approved the spec and estimates on these bytes.

## Bound inputs (SHA-256)

    PLAN_SHA256  NAME-plan.md
    SPEC_SHA256  phase-N-spec.md
```

For a delegated approval within the grant, use
`Delegated (auto=true) approved the spec and estimates on these bytes.`
For retained dated rulings the reader also recognizes an earlier line
beginning `YYYY-MM-DD · delegated approval (auto=true)` followed by a
comma or period. The last nonblank line before the bound inputs must then
be exactly one of these three lines, with no other suffix.

```text
Adopt §7, the verification scope and estimates on these bytes.
Adopt §7, the verification scope and estimates on these bytes. Continue with the failing cases.
Adopt §7, the verification scope and estimates on these bytes. Continue with the failing cases after measured entry.
```

Retain the delegation and the plan gate. This binds a cost comparison only.
Preserve previous approvals on amendments. Record a 3× result as an open
question, as for every result strictly above twice a positive upper estimate.

### 11. Approval instrument

Which instrument the owner gates on: this prose, or a fixture corpus authored
first. If a corpus, this section names its path, its entry-point README, and the
fact that the answer key is **split out** from the entry point — otherwise no
later independence pass is possible, because the blind reader can see the
answers.

## Sections that appear once the phase is running

These are appended during step 3. After approval the spec is append-only — a
reviewed sentence is not rewritten in place — with four exceptions that change
**at their own site**, because that is where a reader looks for them:

- the **status line** (section 1), replaced outright with the current state and
  its date;
- a **decision row's ruling** (section 7), written into the row with the owner
  mark and date;
- an **owner amendment** to an approved gate or requirement;
- a **correction to an argument** that a reproduced review finding refuted
  ([`review-and-record.md`](review-and-record.md)).

Each carries its provenance tag (section 2) and a date. An amendment, a
correction and a ruling that replaces an earlier ruling keep the prior wording
beside the new. Everything else — findings, experiments,
measurements, refuted premises — is appended in the sections below.

### Implementation findings, recorded as they were found

Lane by lane, including the findings that refute this spec. A finding discovered
and then quietly designed around is indistinguishable from one never found.

### An experiment, recorded before it runs

Any measurement the phase performs — a scaling sweep, an independence pass, a
false-pass approximation — is designed and written down **before** it runs:
what it measures, what it cannot measure, where it is graded, its liveness
proofs (an instrument that cannot score both ends is vacuous), and its stated
limits.

Recording the limits afterwards is how a good number gets read as more than it
is. Recording them first is what lets a good number be reported honestly.

> A ceiling changed *after* seeing a measurement is exactly when a reader should
> be suspicious. If it must change, the arithmetic goes in the record rather than
> the change going in quietly — and the new ceiling is described as what it is,
> usually a calibrated assumption rather than a consequence of a general law.

For projects with `require_search` enabled, name the recorded search receipt ids beside each capability in the reuse table. The spec remains a human-readable record of the decision.
