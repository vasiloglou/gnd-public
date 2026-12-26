---
hide:
  - toc
---

<div class="hero" markdown>
<p class="eyebrow">GND · Get Nick Done · agent skills + Python</p>

# Build agentic data apps that check themselves.

<p class="lineage">Inspired by the success of <a href="https://github.com/gsd-build/get-shit-done">GSD (Get Shit Done)</a> for traditional software development, GND is its lighter sibling, built specifically for agentic data apps.</p>

<p class="lead">Describe your domain once as an executable ontology: an ORM model of facts, rules and constraints. Your agent answers with structured plans and facts instead of prose, and GND verifies them against the model and reports exactly which rule failed.</p>

[Build with your agent](agents/index.md){ .md-button .md-button--primary }
[Run a check in 60 seconds](quickstart.md){ .md-button }

</div>

<figure class="hero-media">
--8<-- "docs/assets/hero.svg"
<figcaption class="caption">You ask for a payment. The agent answers with a plan: operations over the model, not prose. GND checks the plan, names the precondition that failed, and the agent resubmits a plan that passes. <a href="agents/plans.md">Run this example yourself →</a> · <a href="tutorials/course-planner.md">Build an app like it, with real recorded sessions →</a></figcaption>
</figure>

## Share and reuse ontologies with Apache Ossie

GND imports and exports Apache Ossie ontology files. Start a GND model
from an ontology your team already uses, or share your GND model's business
concepts and relationships with another team or tool. An export also
describes the tables that hold the model's facts, or the tables you already
built.

[See what GND carries across](explanation/ossie.md) ·
[Try it with the refunds model](how-to/share-an-ossie-ontology.md) ·
[Describe your delivered tables](how-to/describe-delivered-tables-for-ossie.md)

## How it works

<div class="steps" markdown>
<div markdown>
<p class="number">01 / ONTOLOGY</p>

**State the rules once.** Write them as an ORM model, `model.orm.yaml`. An agent
drafts it with you through Halpin's conceptual schema design procedure, and every
rule reads back as a sentence you can confirm.
</div>
<div markdown>
<p class="number">02 / STRUCTURED OUTPUT</p>

**The agent answers in facts.** It replies with populations and operation plans,
such as `approve_expense(41, approver=alice)` or `recommendation(ada, river)`, never paragraphs
you have to trust.
</div>
<div markdown>
<p class="number">03 / VERIFY AND FEED BACK</p>

**GND decides.** `gnd check` evaluates every constraint: pass, a failed rule with the
offending facts, a warning, or *cannot decide*. Closed feedback goes back to the agent;
no answer key leaks.
</div>
</div>

Because the checker is deterministic, **a cheaper model is safe to try**: a wrong plan
is rejected and retried inside a bounded session, never trusted. In our
[recorded sessions](agents/recorded-sessions.md) on one task, a 4B model that never
succeeded on its first try was still accepted in two of three bounded sessions, and the
checker confirmed the failure when a 3B model did not converge, so you know the final
state either way. Claude Code, Codex, any
declared command or any OpenAI-compatible endpoint can be the agent
([sessions](agents/dev-session.md)).

### The loop, step by step

1. **Write the rules** in plain English, in a file such as `rules.md`.
2. **Model them.** `/gnd:gnd-model-from-text rules.md` reads each rule, asks
   when a rule could mean two things, and validates the model.
3. **Set up the bot.** Any model behind a command can answer; the
   [plan apps](tutorials/course-planner.md) show the interface, and
   `/gnd:gnd-codegen` builds a project for your own model.
4. **Ask the bot** a question in your own words.
5. **It proposes a plan**: named operation steps, not prose.
6. **GND checks the plan** against every rule, state by state, and names the
   rule that fails and the facts that break it.
7. **Execute or repair.** An accepted plan runs. A refused plan goes back to
   the bot with the feedback, and it tries again.
8. **Change a rule.** `/gnd:gnd-model-evolve` edits the model; the next plan is
   checked against the new rule.

### Quickstart

In Claude Code, install the plugin:

```text
/plugin marketplace add vasiloglou/gnd-public
/plugin install gnd@gnd-marketplace
```

Then follow the [course planner tutorial](tutorials/course-planner.md). It uses
recorded sessions of Claude Code and of small models, so you see what each one
actually did. PyRel is optional: GND's own checker needs nothing else. If your
data lives in Snowflake, see [what PyRel is](explanation/what-is-pyrel.md): you
can prototype the same rules locally on DuckDB; Snowflake execution is not yet
supported by gnd export.

### Learn by building

| Kind | Pages |
|---|---|
| Tutorials | [Build a course planner](tutorials/course-planner.md), [Refill prescriptions on a schedule](tutorials/clinic-refills.md) |
| How-to guides | [Access requests](how-to/access-requests.md), [Trip budget](how-to/trip-budget.md), [Rent schedule](how-to/lease-schedule.md), [Recorded model runs](how-to/model-runs.md) |
| Explanation | [What PyRel is, and when you need it](explanation/what-is-pyrel.md), [How a rule becomes a PyRel check](explanation/rules-as-pyrel.md) |

## One model in the middle

<div class="orm-teaser" markdown>
<div class="orm-teaser__figure">
--8<-- "docs/assets/orm-d2-exclusion.svg"
</div>
<div markdown>

GND's intermediate representation is **Object-Role Modeling (ORM 2)**, Terry Halpin's
fact-based conceptual modeling method. Every requirement becomes an elementary fact
type with explicit constraints, and each constraint reads back as a plain sentence a
domain expert can confirm. The diagram says *no reader is recommended a book they
already rated*. GND's checker, synthetic data, code generation and exports all read
that same model.

[Learn the notation](concepts.md) · [ORM Foundation](https://www.orm.net/) ·
[ORM 2 graphical notation](https://www.orm.net/pdf/ORM2.pdf)
</div>
</div>

<figure class="wide-figure">
--8<-- "docs/assets/orm-d7-intermediate-representation.svg"
</figure>

!!! tip "Coming from GSD?"

    GND keeps [GSD](https://github.com/gsd-build/get-shit-done)'s discipline (plan,
    execute, verify, record) and its skills-in-your-agent packaging. It replaces the
    requirements document with an executable model, so a phase is done when the
    model's checker says so. Already have a GSD project? The `gnd-adopt` skill migrates
    your `.planning/` requirements into a GND model, with every requirement accounted
    for. [Adopt a GSD project →](guides/evolution-and-recovery.md#adopt-a-gsd-project)

## GND is skills plus Python code

The **skills** tell a coding agent what to produce: a model, a population, a plan, a
session contract, an evolution proposal. The **Python runtime** checks what it
produced. The skills follow the [Agent Skills](https://agentskills.io/) format and
install into both agents:

<p class="pills"><span>Claude Code</span><span>Codex</span><span>Agent Skills format</span><span>Python ≥ 3.11</span></p>

```sh
uv tool install get-nick-done==0.7.1
uv tool update-shell
```

Open a new shell, then choose the [Claude Code plugin, Codex plugin, or direct
skill installation](installation.md). The guide also covers installation with pip.

| Ask your agent to… | Skill | It produces | GND checks it with |
|---|---|---|---|
| [Model a domain by dialogue](agents/model-from-text.md) | `gnd-model-from-text` | `model.orm.yaml` + verbalization | `gnd validate` |
| [Propose a plan](agents/plans.md) | your application's skill | `steps.json` | `gnd check --pre --steps` |
| [Work until the checker accepts](agents/dev-session.md) | `gnd-dev-session` | attempts under a session contract | `gnd exp run` |
| [Generate the project](agents/codegen-conformance.md) | `gnd-codegen` | derived tools + your extension | `gnd conformance` |
| [Change a rule](agents/evolve.md) | `gnd-model-evolve` | a reviewed proposal | `gnd evolve preview` / `apply` |
| [Read or write documents](agents/documents.md) | `gnd-extract`, `gnd-render-doc` | facts with a digest-bound sidecar | `gnd verify`, `gnd doccheck` |
| [Export or get a review](agents/export-and-review.md) | `gnd-export`, `gnd-review-panel` | Soufflé, Lean, witnesses, a panel review | `gnd replay`, `gnd review finalize` |

## What GND catches

<div class="gallery gallery--3" markdown>
<article markdown>
<p class="number">PLANS</p>

### A step was skipped

The agent tries to pay a draft expense. `reimburse_expense` fails its precondition
`pre_submitted`; the agent adds the missing steps.

[Check an agent's plan →](agents/plans.md)
</article>
<article markdown>
<p class="number">SIDE EFFECTS</p>

### Every fact legal, the walk is not

An approval also flipped a bystander expense to *rejected*. No snapshot check can see
it; the frame check fails the walk.

[The frame check →](guides/data-and-transitions.md#check-a-plan-and-its-side-effects)
</article>
<article markdown>
<p class="number">HARD RULES AND ADVICE</p>

### Already read

A recommender suggests a book Ada rated. `unread_only` fails and names the pair; a
genre mismatch is only a warning.

[BookRec, chapter 2 →](bookrec/02-facts.md)
</article>
<article markdown>
<p class="number">THE LOOP</p>

### Attempt 1 red, attempt 2 accepted

A session contract, closed answer-free feedback, and explicit outcomes: accepted,
stagnation, oscillation, budget exhausted.

[Drive an agent →](agents/dev-session.md)
</article>
<article markdown>
<p class="number">RULE CHANGES</p>

### Legal yesterday, illegal today

The same output, two model versions: an advisory rule promoted to a hard one rejects
yesterday's recommendations, with a blast-radius preview first.

[BookRec, chapter 6 →](bookrec/06-evolution.md)
</article>
<article markdown>
<p class="number">DERIVATIONS</p>

### Did it recommend everything eligible?

Derived fact types with stratified negation. GND names the eligible pair the
application missed, and the claimed pair it should not have made.

[Derivations →](guides/data-and-transitions.md)
</article>
<article markdown>
<p class="number">TEST THE TESTER</p>

### Measure the verifier itself

`gnd synth` generates conforming, boundary and violating populations; `gnd measure`
reports false-pass and false-fail rates per constraint.

[Synthetic data →](guides/synthetic-data.md)
</article>
<article markdown>
<p class="number">DOCUMENTS</p>

### Facts in, facts out

Render a document from facts with planted distractors, one of them instruction-shaped,
then extract the facts back and check both directions.

[Documents →](agents/documents.md)
</article>
<article markdown>
<p class="number">ENGINES</p>

### Three engines, one model

Trace vulnerable dependencies in Soufflé, prove a finite policy in Lean, and audit
approvals with PyRel.

[Verify at scale →](runtimes/scenario.md)
</article>
</div>

[See every capability in the tour →](tour.md)

## Verify at the scale you need

<div class="runtimes" markdown>
<div markdown>
**GND engine** *(default)*

Lightweight, portable native Python. No database, no service, and three-valued
verdicts: *unknown* never becomes *yes* or *no*.
</div>
<div markdown>
**Soufflé**

`gnd export souffle` writes a standalone Datalog program for recursive impact
analysis at scale. [Tutorial](runtimes/souffle.md)
</div>
<div markdown>
**Lean**

`gnd export lean` writes finite definitions and explicitly unproved obligations;
prove them, find a counterexample, or prove that a decision matches its rule.
[Tutorial](runtimes/lean.md)
</div>
<div markdown>
**PyRel** *(optional)*

`gnd export pyrel` writes a standalone PyRel program that runs locally on DuckDB.
Snowflake execution is not yet supported by gnd export.
[Tutorial](runtimes/pyrel.md)
</div>
</div>

## Choose your path

| You want to… | Start here |
|---|---|
| Understand the ontology, facts and constraints | [ORM: the executable ontology](concepts.md) |
| See a useful failure in a few commands | [Run a check in 60 seconds](quickstart.md) |
| Build with Claude Code or Codex | [Work with an agent](agents/index.md) |
| See every feature with an example | [Capabilities tour](tour.md) |
| Add checks to existing Python code | [Python API](reference/python-api.md) |
| Check, audit or stop an agent's tool calls | [Guard an airline agent](tutorials/guard-an-airline-agent.md) |
| Find out whether a feature fits your problem | [Supported capabilities](reference/capabilities.md) |
| Improve GND itself | [Contributor guide](development/index.md) |

<p class="caption">A passing check means the supplied facts satisfy the modeled rules. GND verifies the output, never the producer; you still choose the rules and establish that the facts describe the world. Public builds report assurance as <code>unavailable</code>. The core checker runs locally and the tutorials need no model-provider key. Native Soufflé, Lean and PyRel execution are optional and have their own prerequisites; Snowflake execution is not yet supported by gnd export.</p>
