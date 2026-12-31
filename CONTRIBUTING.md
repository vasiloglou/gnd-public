# Contributing

Work from this repository alone with Python >=3.11 and uv 0.10.10:

```sh
uv sync --locked --group dev
uv run gnd install --symlink --project --force
uv run gnd doctor --project
uv run pytest -q tests/test_release_examples.py tests/test_contributor_preparation.py tests/test_review_credential_launcher.py
```

Tracked installer links have no local receipt in a fresh clone. Adopt them once
with --force; never overwrite modified links or maintain them manually. Both
.codex and .claude roots contain the packaged links and real development-skill
twins. Regenerate packaged links through gnd install, keep real twins identical.
Ordinary development uses this checkout's editable package. Final acceptance
will additionally exercise the exact installed candidate in a fresh target-only
tree, with actual module/tool/link paths recorded.

On pushes to `main`, four Linux runners share the default pytest suite. To
reproduce one runner, use `uv run python -m pytest -p scripts.ci_shards --ci-shard 1`
with a shard number from 1 through 4. Use `uv run pytest` for the whole suite.
Pytest applies the usual markers before assigning whole modules to runners.
The scheduling weights in `scripts/ci_module_seconds.json` sum the slow cases
from two Ubuntu `--durations=20` reports (repair commits `e124ca53` and
`45aeddfe`), averaging repeat observations of the same case and phase. The repository
scan uses its 11-second measurement after removing the repeated work.
Every collected module also receives a weight based on its test count.

Complete timings are opt-in. Linux pushes retain four phase captures and one
unsharded default collection reference from shard 1, bound to revision, run and
attempt. Capture variables are scoped to each pytest step. Legacy weights remain
additive. Refreshed module totals replace estimates only for matching node
multisets. New or changed selections use 0.2 seconds per item.

Refresh requires a reference captured at the repository root with the exact command
`uv run python -m pytest -p scripts.ci_shards --collect-only -qq` and no
`PYTEST_ADDOPTS`. The plugin marks this invocation as the default collection.
The second `q` keeps large parameter values out of the job log. The JSON
capture still records every selected test's full node ID.
References collected with extra paths or filter overrides remain diagnostic data
for replay and compare. They cannot authorize a default refresh.
For manual capture, scope `GND_CI_CAPTURE`, `GND_CI_REVISION` and a unique
`GND_CI_RUN` to that command. Run a complete unsharded execution the same way,
using `-q` in place of `--collect-only -qq`, to obtain phase data.

Pin the baseline weights before training. Set TRAIN_SHA, TRAIN_RUN, TRAIN_ATTEMPT
and their EVAL equivalents to exact retained revisions, run IDs and attempts.
Training and evaluation must share a revision and Linux/Python profile for replay.
Use fresh download directories so attempts cannot mix.
```sh
cp scripts/ci_module_seconds.json /tmp/ci-baseline.json
gh run download "$TRAIN_RUN" --pattern "ci-phases-${TRAIN_SHA}-${TRAIN_RUN}-${TRAIN_ATTEMPT}-*" --dir /tmp/ci-train
gh run download "$TRAIN_RUN" --name "ci-collection-${TRAIN_SHA}-${TRAIN_RUN}-${TRAIN_ATTEMPT}" --dir /tmp/ci-train
gh run download "$EVAL_RUN" --pattern "ci-phases-${EVAL_SHA}-${EVAL_RUN}-${EVAL_ATTEMPT}-*" --dir /tmp/ci-eval
gh run download "$EVAL_RUN" --name "ci-collection-${EVAL_SHA}-${EVAL_RUN}-${EVAL_ATTEMPT}" --dir /tmp/ci-eval
uv run python -m scripts.ci_shards refresh --collection /tmp/ci-train/ci-default.json --captures /tmp/ci-train/*/*.json --output /tmp/ci-candidate.json
uv run python -m scripts.ci_shards replay --collection /tmp/ci-eval/ci-default.json --captures /tmp/ci-eval/*/*.json --baseline /tmp/ci-baseline.json --candidate /tmp/ci-candidate.json
uv run python -m scripts.ci_shards compare --collection /tmp/ci-train/ci-default.json --captures /tmp/ci-train/*/*.json --other-collection /tmp/ci-eval/ci-default.json --other /tmp/ci-eval/*/*.json
```
Each capture group must contain all four shards from one run and attempt, or one
complete unsharded execution. Refresh validates exact membership and multiplicity,
applicable phases and finite nonnegative durations before atomic replacement.
Refresh and replay reject failed exit status or any failed phase. An empty shard
may exit 5. A refused refresh preserves the destination. Top-20 logs cannot refresh
weights. Replay scores both schedules on common independent evaluation costs.
Neither version-1 baseline nor candidate weights may come from that evaluation run.

Compare requires distinct runs and checks actual node, occurrence and phase
outcomes, including failures, skips, xfails and xpasses. A second reference supplied
with `--other-collection` binds candidate captures to their own revision. Both
references must have the same profile and node membership with multiplicity.
Before using comparisons across revisions as hosted evidence, separately inspect
`git diff BASE_SHA CANDIDATE_SHA` and confirm only scheduling changed.
Equal collection membership alone does not establish unchanged test behavior.
Without the second reference, revision identity remains strict.
Python callers can pass decoded JSON to `refresh`, `replay` and
`compare(reference, baseline_captures, candidate_captures, other_reference=None)`.
Keep current weights until an independent replay qualifies a scheduling PR.
Replay predicts phase loads. Hosted elapsed time, total compute and queue delay
require separate measurement. These tools establish no hosted speedup.

Use [start-milestone](.codex/skills/start-milestone/SKILL.md) to prepare or resume
a milestone plan and its first draft phase spec in `.gnd-planning`. It checks
obligation ownership, dependencies and implementability before execution; it does
not approve the plan or run phases.

Use [process-milestone](.codex/skills/process-milestone/SKILL.md) to execute or
resume a whole named milestone through `process-phase` and its close gates.
`process-milestone pyrel-applications auto=true` explicitly delegates approval
rulings for that milestone; required reviews and verification still run, and
merge/publication/certification keep their separate authorization.

Numbered work follows the full [process-phase](.codex/skills/process-phase/SKILL.md)
protocol: spec, owner gate, implementation, independent review, refactoring review,
record and explicit-path commit. The [sample spec](docs/development/examples/phase-spec.md)
and [sample record](docs/development/examples/phase-record.md) are non-authoritative
exercises. Source-owned runtime units await explicit handoff; changes here do not
silently transfer authority. Phase 3 final acceptance is pending.

During development, run `uv run python scripts/test_affected.py` from your branch.
It compares committed, staged, unstaged and untracked changes against the merge
base with `origin/main`. It runs the smoke checks, changed test modules and the
tests listed for changed components. Use `--list` to preview the selection.
For shared fixtures, CLI behavior and other indirect effects, append relevant
test paths or node IDs. The default pytest lane exclusions apply.

Pull requests run the selector on Linux and macOS. Each push to main runs the
full default suite once on Linux, with the platform-sensitive subset on macOS.
These regression checks run even when only dev-tools changes.

The development workflow skips the package build and installation tests when
every changed path belongs to dev-tools. It checks the previous sync receipt,
the `.devtools/` directory and sync metadata, and DVT entries in the Claude
Code and Codex settings. It compares a PR with its merge base and a push with
the previous tip. Mixed changes, unknown paths and unavailable comparisons
run distribution checks on both platforms. Release builds are unaffected.

Each wheel job uses two pytest workers from the locked `acceptance`
group. Each worker verifies the retained candidate and has its own checkout,
home and virtual environments. An installed test family stays in one process.
Use the focused command between edits and let the integrated workflow collect
the full-suite result.

For a focused development run of all saved judgments, distribute independent
cases across two workers. Each case keeps its own temporary directory. The
installed-wheel jobs already distribute whole families across workers.

```sh
uv run --locked --group acceptance pytest -n 2 --dist=load --maxschedchunk=1 -q tests/test_public_v71_full_judgments.py
```

Historical broad,
provider/native and certification lanes require separate selection. Never source
repository .env files; optional live review needs trusted credentials and explicit
selection. [Bootstrap history](docs/development/bootstrap.md) is historical;
the old original-definition accounting runner is not release acceptance under r3.
See [release preparation](docs/releasing.md) and [security reporting](SECURITY.md).

## Owner-controlled contributions

Contributions are by invitation. Only collaborators approved by `vasiloglou`
receive write access. Public availability permits reading and forking; it does
not grant permission to modify this repository.

For all changes, including owner and coding-agent changes, use a topic branch and
submit a pull request. Never push directly to main, force-push it, or delete it. Resolve
review conversations before merging. `.github/CODEOWNERS` names `vasiloglou` for
all files.

While `vasiloglou` is the only collaborator, branch protection requires PRs with
zero required approving reviews. GitHub prohibits authors from approving their
own PRs, so the owner's explicit merge decision is the acceptance step. Coding
agents may merge only with the owner's explicit authorization. Protection applies
to administrators too, with no PR bypass. Cloud CI is not currently a required
status check; run the focused checks applicable to a change and record results.

Before granting another account write access, enable one required approving
review and required code-owner review. Its PRs will then require `vasiloglou`'s
recorded approval. PRs authored by `vasiloglou` will need another authorized code
owner, or work must be authored through a separately controlled contributor/bot
identity so `vasiloglou` can approve. Never create a shared reviewer identity or
approve a PR through a token belonging to its author.

For a public repository, use the collaborators-only interaction limit to prevent
outside PRs, issues and comments. GitHub limits this setting to six months; renew
it before its reported expiration. It cannot be enabled while the repository is
private. Check the live settings before claiming restrictions are enforced.

## Refactoring dependencies and compatibility

The measured layer map is [tools/gnd_layers.json](tools/gnd_layers.json).
Errors and schemas have infrastructure homes; documents, values and universe
serve model data and lookup; extensions compute facts below checker and
applicability. Registry descriptors live in branches. Runtime graph checks count
lazy and literal dynamic imports as well as top-level imports. Add every new
module to the map, preserve the clean-layer ratchet, and do not grow allowances.

Old module names retain explicit aliases in the
[shim inventory](.gnd-planning/milestones/code-refactoring/notes/shim-inventory.md).
Patch the defining module for moved algorithms and the actual public lookup seam
for consumer wrappers. Move tests pin alias identity and source-scan coverage;
retirement follows the approved plan's RF-D5 gate. Current source changes make
old release evidence unavailable until its separately selected controls run.

Peripheral dependency homes are public filesystem seams in safefs, the bounded
runner in process, trusted adapters in agents, and the independent synth oracle
package. Assurance follows _wire, core, inheritance, claims, evidence dependency
order; transport carries receipts. Payload assembly lives in payloads, and
export/witness services own their thin API wrappers. Old imports remain aliases.

### Model query and constraint family homes

Use gnd.model_index.ModelIndex.for_model(model) for detached model queries. Each
request keys a bounded snapshot cache by current full model content, with unsafe
canonical shapes bypassing the cache. Keep the existing strict/truthy primitive
policy explicit. Raw serialization and deliberately retained domain traversal
sites are individually listed in the RF6 query policy; additions need a reason
and a current behavior control.

Constraint adaptation, evaluation, witness projection, presentation, scope and
shape selection use gnd.constraint_families.FAMILIES. Keep shared refusal and
vacuity precedence outside family-specific algorithms. The production branch
evidence registry remains a separate inventory. Preserve every historical import
shim until a separately approved retirement after the first release following RF6.

When changing skill discovery, update the [goal-based catalog and migration table](docs/agents/skill-migration.md). Verify the wheel and both marketplace manifests against the same inventory.
