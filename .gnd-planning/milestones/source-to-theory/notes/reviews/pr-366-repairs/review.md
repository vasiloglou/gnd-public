All nine files match the SHA-256 values in the brief, and HEAD is `4df6ee05c1f3`. I found four defects in the repair delta (two worth fixing, one unconfirmed, one minor) and request changes.

## 1. Findings

**F1 — `.gnd-planning/milestones/source-to-theory/st2/read_packet.py:58–59`: one malformed stdout line now crashes the reader before any receipt is written.**
- **What's wrong:** the line filter changed from `line.startswith("{")` to `line.strip()`. Now every non-blank stdout line goes to `json.loads`, and every parsed value is assumed to be an object whose `item` is also an object.
- **Consequence:** a single non-JSON line, a valid JSON value that isn't an object, or `"item": null` raises a raw `JSONDecodeError` or `AttributeError`. For the non-JSON line and `"item": null` cases this happens before `receipt.json` is written. The `result.stderr` diagnostic is thrown away in every case. The old filter skipped the non-JSON and non-object lines.
- **Reproduce:** I called `run_session` with `subprocess.run` replaced by a stub that writes `response.txt` and returns exit code 0:

  | stdout content | Result | `receipt.json` written? |
  |---|---|---|
  | `WARNING: config deprecated` + agent_message + turn.completed | `JSONDecodeError: Expecting value` | no |
  | `{"type":"item.completed","item":null}` + agent_message + turn.completed | `AttributeError: 'NoneType' object has no attribute 'get'` | no |
  | `[]` + agent_message + turn.completed | `AttributeError: 'list' object has no attribute 'get'` | yes |

- **Expected:** a `RuntimeError` naming the bad trace line, after the receipt is written. A malformed trace should be rejected, but as a recorded, diagnosable failure. I don't know whether Codex ever writes non-JSON lines to stdout under `--json`.

**F2 — `read_packet.py:72`: the allowlist may name the wrong item type (unconfirmed).**
- **What's wrong:** the allowed reader item types are `{"agent_message", "reasoning", "plan_update"}`. My understanding is that Codex `exec --json` reports a plan as a `todo_list` item, and that `plan_update` is not an item type. The run's `--disable` flags don't turn off the plan tool. A non-fatal `error` item is also rejected as tool use.
- **Consequence:** `{"type":"item.completed","item":{"type":"todo_list"}}` produces `RuntimeError: unexpected tool use in reader trace`. If `todo_list` is the real name, the `plan_update` allowance never matches anything. A reader that makes a plan and nothing else would then be called a tool user. The same misleading message would appear for a non-fatal error item.
- **Not confirmed:** `strings` on the installed `codex-cli 0.172.0` binary didn't show either name. Every saved receipt contains only `agent_message`. This is the one finding I couldn't confirm.

**F3 — the repaired source-mode rule contradicts the ST2 evidence and reproduction steps, and the README doesn't say so.**
- **Where:** `src/gnd/skills/gnd-authoring/SKILL.md:42` together with `.gnd-planning/milestones/source-to-theory/st2/README.md:3,11–16`.
- **What's wrong:**
  - The guide now says that authoring from a document with no human reviewer must use `source.mode: unattended`. It reserves `one-shot` for "an explicitly human-reviewed exercise".
  - Every ST2 model is model-authored with no human reviewer: `walkthrough/`, `final/baseline`, `final/compact`, and `repair/{baseline,baseline-v1,baseline-corrected,compact,compact-corrected}`. All of them still declare `mode: one-shot` with no `source.documents`. Only `repair/author` is unattended.
  - `README.md:3` still presents the walkthrough as the output of "the installed guide". The reproduction step runs `gnd validate model.json` without `--document … --require-documents`.
  - The edited guide bytes no longer match `verification/install-proof.json`:

    | Skill file | Hash in install-proof | Hash now |
    |---|---|---|
    | `gnd-authoring/SKILL.md` | `2872b58f…` | `7d021af0…` |
    | `gnd-model-from-text/SKILL.md` | `1c1efc59…` | `15b7e6fb…` |

  - The README was edited in this same delta (the added tool-requirements paragraph) but says none of this.
- **Consequence:** someone using the walkthrough as the worked example of the guide copies the mode the repaired guide now forbids. Building a wheel "with `uv build --wheel`" as the README offers produces skill bytes that differ from the proof it cites.
- **Fix:** either say in the README that the walkthrough and ST2 models predate the rule and were made under the old guide bytes (137ee025), or regenerate them under the new rule.
- **How checked:** by reading the files and hashing them.

**F4 (low) — `read_packet.py:75–81`: a trace with two turns is accepted.**
- **What's wrong:** completeness only checks that the last event is `turn.completed` and that some `agent_message` exists somewhere.
- **Reproduce:** `turn.completed`, then agent_message, then `turn.completed` is accepted.
- **Consequence:** small, since `codex exec` runs one turn. The check doesn't establish the single turn it implies.

## 2. What I checked and found true

- **Tests run:**
  - The three affected files (`repair/test_reader.py`, `tests/test_packaged_skills.py`, `tests/test_doctor_uninstall.py`): 151 passed.
  - `tests/test_public_agents_skill_table.py`: passes.
  - `tests/test_induce_skill.py::test_t13_no_frozen_skill_differs_from_the_is1_base` fails, naming `gnd-update-review-panel`. This delta doesn't touch that skill, so the failure comes from earlier work, not this change.
- **Matchers I tried with inputs the fixtures lack:**
  - The `line.strip()` filter: a non-JSON line, a JSON array line, and `"item": null` all fail (F1). Leading-space JSON lines are covered by the fixtures and parse correctly.
  - The allowlist: `todo_list` and an `error` item (F2).
  - The completeness check: a trace with an `item.started` agent_message but no `item.completed` is rejected (correct); the multi-turn trace is accepted (F4).
  - Nothing else in the delta adds a regex, split or slice.
- **Failure handling:** `turn.failed` or `error` events are now caught even when the exit code is 0. An empty `response.txt` and a missing `turn.completed` are rejected. All of these get a receipt first.
- **Inventory pins:**
  - All four new `components/references/*.json` files and `dev-handoff/references/handoff.orm.json` exist, and their `.claude`/`.codex` copies are byte-identical. They arrived with the main merge (#368).
  - `EXPECTED_SKILL_FILE_COUNT = 76` agrees with the packaged tree; only the comments changed.
  - The AGENTS.md table now sorts `gnd-adopt` before `gnd-authoring`, still matches the packaged skills, and has no `CLAUDE.md` copy to keep in sync.
- **Routing text:**
  - The gnd-model-from-text routing line moved next to the summary, and the link-edge test passes.
  - The skill's Unattended section agrees with the new authoring wording.
  - The authoring guide's validation step already requires `--document … --require-documents` for unattended models.

## 3. What I couldn't check

- I didn't run live Codex sessions, because they cost account usage and the brief said read-only. So I couldn't see the real event stream, which leaves F2's item name unconfirmed.
- I didn't run `gnd validate` on the ST2 models under the new rule, or rebuild the wheel to compare against install-proof.
- **Side effects of my test runs:** `uv run` created `.venv/` at the repository root, and the edge-case probes wrote scratch directories under the system temp folder. No tracked files changed.

VERDICT: CHANGES_REQUESTED
