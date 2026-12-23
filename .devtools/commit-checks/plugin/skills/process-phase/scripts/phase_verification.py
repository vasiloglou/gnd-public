"""Live finalization and public replay for selected native units.

Only installed helpers read private state. Gate commands, answers, decisions and
observations are data. The numbered record retains the public proof at its parent.
"""

import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from types import SimpleNamespace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from milestone_state import (Milestone, PHASE, Refusal, check_sections, decision_note, digest,
                                 document, encode, git, record_header, require, run_command, safe)


BAD = "BAD_VERIFICATION"
STALE = "STALE_VERIFICATION"
REVIEW = "BAD_REVIEW"
SETTINGS = ".devtools/review_tool.settings.json"
PROTECTED_SETTINGS = (SETTINGS, ".devtools/phase_tool.settings.json")
POLICIES = {"python_safety": ".devtools/python-safety.json", "reach": ".devtools/reachability.json"}


def text(value):
    return isinstance(value, str) and value.strip()


def command(value):
    return run_command(value)


def validate(receipt):
    selection = receipt["verification"]
    require(isinstance(selection, dict) and selection.keys() == {"driver", "slow"}
            and selection["driver"] in ("codex", "claude"), BAD, "select the implementation driver and slow gate")
    validate_commands(receipt["requirements"], selection["slow"])


def validate_commands(requirements, slow):
    require(isinstance(requirements, dict) and requirements and all(map(command, requirements.values())),
            BAD, "select exact focused commands, not collection alone")
    require(isinstance(slow, dict) and slow.keys() in ({"command"}, {"command", "trigger", "reason"})
            and all(map(text, slow.values())) and command(slow["command"])
            and slow["command"] not in requirements.values(), BAD, "name a separate slow run or cadence")


def installed(db, path):
    script = safe(db.tool.PLUGIN, "skills/" + path)
    require(script.is_file() and script.stat().st_size, "MISSING_HELPER", f"install {path} in this plugin")
    return script


# Keep private input off argv, out of project files and away from gate subprocesses.
# Do not import a project module named usage_accounting or look up a default journal.
PRIVATE_CHECK = """
import json, runpy, sys
from pathlib import Path
script = Path(sys.argv[1])
sys.path.insert(0, str(script.parent))
check = runpy.run_path(str(script))["check_phase"]
private = json.load(sys.stdin)
args = (Path(private['journal']), Path.cwd(), *sys.argv[2:5], private['session'])
check(*args, private['completed'], False, final=sys.argv[5])
"""


def driver_check(db, args, milestone, phase):
    code = "CAPTURE_REQUIRED"
    require(args.usage_stdin, code, "supply the completed implementation check privately with --usage-stdin")
    helper = installed(db, "coders/scripts/usage_capture.py")
    installed(db, "coders/scripts/usage_accounting.py")
    try:
        data = document(args.private_input, code)
        if (data.keys() != {"journal", "session", "completed"} or not all(map(text, data.values()))
                or not Path(data["journal"]).is_absolute() or not re.fullmatch("[a-f0-9]{64}", data["completed"])):
            raise ValueError
        mode = "governed" if db.tree(db.head, ".devtools/governed-completion.json") else "legacy"
        process = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", PRIVATE_CHECK, helper,
                                  milestone, phase, args.harness, mode], cwd=db.root, input=encode(data),
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        if process.returncode:
            raise ValueError
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        raise Refusal(code, "verify the private binding and latest completed observed driver turn, "
                      "record interruptions and re-verify gaps in a measured turn") from None


def changes(db, before, after, *, history=False):
    if history:
        # Include side history and reverts, as at an execution wave boundary.
        raw = git(db.root, "log", "--full-history", "--diff-merges=first-parent", "--no-renames",
                  "--name-only", "--format=", "-z", before + ".." + after, "--")
    else:
        raw = git(db.root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--ignore-submodules=none",
                  "--name-only", "-z", before, after, "--")
    return {p.decode() for p in raw.split(b"\0") if p}


def ancestor(db, before, after):
    return (isinstance(before, str) and re.fullmatch(r"[a-f0-9]{%d}" % len(db.head), before)
            and git(db.root, "merge-base", before, after).decode().strip() == before)


def clean(db):
    require(not git(db.root, "status", "--porcelain", "-z", "--untracked-files=all", "--ignore-submodules=none")
            and all(row.startswith(b"H ") for row in git(db.root, "ls-files", "-v", "-z").split(b"\0") if row),
            "UNCOMMITTED", "move private logs outside Git, commit only tested work and public evidence, "
            "restore hidden or dirty inputs")


def target_base(db, branch):
    require(text(branch) and not branch.startswith("-"), "BAD_BRANCH", "use the approved base branch")
    remote = "origin/" + branch
    target = remote if db.tool.git(db.root, "rev-parse", "--verify", "--quiet", remote + "^{commit}") else branch
    tip = git(db.root, "rev-parse", "--verify", "--end-of-options", target + "^{commit}").decode().strip()
    bases = git(db.root, "merge-base", "--all", tip, db.head).decode().split()
    require(len(bases) == 1, "HISTORY", "reconcile the protected base before verification")
    return target, tip, bases[0]


def begin(m, pl, receipt, args):
    db = m.git
    target_base(db, receipt["base_branch"])
    for suffix in ("SAFETY", "REACH"):
        anchor = safe(db.root, f"{m.notes}/{m.phase}-{suffix}-START.json")
        if anchor.exists():
            require(anchor.is_file() and document(anchor.read_bytes(), BAD).get("start") == db.head,
                    STALE, "restore the original phase entry and anchor")
    db.tool.phase_reach_evidence(pl, m.phase, receipt, "begin", args.safety_python, folder=db.root / m.notes)


def findings(helper, db, ledger, answer, reviewed, tested):
    code = "FINDINGS"
    rows, problems = helper["check_ledger"](db.root, ledger, True)
    try:
        declared = helper["declarations"](answer)
    except ValueError as exc:
        raise Refusal(code, str(exc)) from exc
    ids = [row.get("Id") for row in rows]
    verdict = helper["terminal_verdict"](answer)
    verdicts = {helper["terminal_verdict"](line.lstrip("# ")) for line in answer.splitlines()}
    require(not problems and verdict in helper["VERDICTS"] and len(set(ids)) == len(ids)
            and verdicts & helper["VERDICTS"] == {verdict}
            and sorted(ids) == sorted(declared)
            and (rows or verdict == "VERDICT: APPROVE") and bool(rows) != helper["says_none"](ledger),
            code, "require a terminal verdict and one closed ledger row per finding, or No findings.")
    for row in rows:
        disposition = row["Disposition"].lower()
        require(disposition != "open" and (row["Class"].lower() != "blocking" or disposition in ("fixed", "rejected"))
                and (disposition != "rejected" or row["Reproduced"].lower() == "no"),
                code, "resolve every blocking finding and give a reason for each rejection")
        if disposition == "fixed":
            repaired = row["Repaired at"].strip("` ")
            require(not repaired.startswith("-"), code, "use a repair commit or tag")
            revision = git(db.root, "rev-parse", "--verify", "--end-of-options", repaired + "^{commit}")
            repair = revision.decode().strip()
            require(reviewed != repair and ancestor(db, reviewed, repair) and ancestor(db, repair, tested),
                    code, "a repair must follow its reviewed head and be included in the later tested revision")
    return rows


def single_review(helper, run, peer, settings, raw, rendered, answer):
    """Validate the completed run and return the reviewer credited for this round."""
    name = run.get("reviewer")
    require(name in (peer, "kimi") and settings["reviewer"] in ("auto", name)
            and run.get("state") == "done" and type(run.get("exit")) is int and run["exit"] == 0
            and run.get("brief_sha256") == digest(rendered)
            and digest(answer.encode()) in (run.get("review_sha256"), run.get("sanitized_sha256")),
            REVIEW, "require a finished independent review bound to the brief and answer")
    packet_hash = run.get("packet_brief_sha256")
    if name == "kimi" or packet_hash:
        require(packet_hash == digest(raw), REVIEW, "bind the run to the exact packet brief")
    if name == "kimi":
        helper["plan_run"](run, peer, settings)
    else:
        model = settings[name + "_model"] or "codex default"
        effort = settings["codex_effort"] if name == "codex" else settings["max_review_effort"]
        require(run.get("model") == model and run.get("effort") == effort
                and (run.get("argv"), run.get("stdout")) == helper["command"](name, settings, run.get(name + "_session")),
                REVIEW, "the review run must use the configured read-only command, model and effort")
    return name


class Verification:
    """Bind both structures to their own selection, tested revision and retained artifacts."""

    def __init__(self, db, unit, approval, scope, base, folder, reviews, selection, required, files,
                 branch, anchor_prefix):
        self.db, self.unit, self.approval = db, unit, approval
        self.scope, self.base, self.folder, self.reviews = scope, base, folder, reviews
        self.selection, self.required, self.files = selection, required, files
        self.branch, self.anchor_prefix = branch, anchor_prefix
        self.path = folder + "/verification.json"
        self.receipt = folder + "/attestation.json"
        self.proof = {}
        self.prior_rounds = set()
        self.close = scope == "close"

    def read(self, path, code=BAD):
        db = self.db
        safe(db.root, path)
        data = db.read(path, code) if self.rev == db.head else db.historical(self.rev, path, code)
        require(data.strip(), code, "restore non-empty verification evidence")
        self.proof[path] = digest(data)
        return data

    def results(self, rev):
        self.rev = rev
        row = document(self.read(self.path), BAD)
        keys = {"head", "approval_sha256", "gates", "refactoring", "round", "slow"}
        require(row.keys() == (keys | {"sweep"} if self.close else keys)
                and row["approval_sha256"] == self.approval and ancestor(self.db, row["head"], rev)
                and ancestor(self.db, self.base, row["head"]), BAD, "stale selection or tested head")
        self.head = row["head"]
        gates = row["gates"]
        require(isinstance(gates, list) and all(isinstance(g, dict) and g.keys() == {"command", "exit", "output"}
                and command(g["command"]) and text(g["output"]) and type(g["exit"]) is int
                and g["exit"] == 0 for g in gates)
                and len(gates) == len(set(self.required.values()))
                and {g["command"] for g in gates} == set(self.required.values()),
                BAD, "supply one current exit 0 with output per selected command")
        slow = self.selection["slow"]
        if slow and "trigger" not in slow:
            observed = row["slow"]
            require(isinstance(observed, dict) and observed.keys() == {"command", "exit", "output"}
                    and observed["command"] == slow["command"] and text(observed["output"])
                    and type(observed["exit"]) is int and observed["exit"] == 0,
                    BAD, "the approved slow run needs output and exit 0")
        else:
            require(row["slow"] == slow, BAD, "retain the approved slow cadence")
        decision = row["refactoring"]
        if self.selection["refactoring"]:
            require(isinstance(decision, dict) and decision.keys() == {"decision", "reason"}
                    and decision["decision"] in ("executed", "none needed") and text(decision["reason"]),
                    BAD, "give the distinct refactoring decision and rationale")
        else:
            require(decision is None, BAD, "unselected refactoring must be null")
        self.row = row

    def review(self, live, panel):
        db, number = self.db, self.row["round"]
        self.close_ledgers = {}
        self.deferred = {}
        self.live_close = self.close and live
        require(type(number) is int and 0 < number <= 9999, REVIEW, "select the independent review round")
        self.read(f"{self.reviews}/{self.scope}-r{number}/brief.json", REVIEW)
        listing = git(db.root, "ls-tree", "-z", "--name-only", self.rev + ":" + self.reviews)
        rounds = {name.decode() for name in listing.split(b"\0") if name.startswith((self.scope + "-r").encode())
                  and name.rsplit(b"-r", 1)[-1].isdigit()}
        require(rounds == {f"{self.scope}-r{i}" for i in range(1, number + 1)}, REVIEW,
                "retain all rounds in order and use the latest for the tested revision")
        script = installed(db, "process-phase/scripts/review_tool.py")
        helper = runpy.run_path(str(script))
        reviewer = "claude" if self.selection["driver"] == "codex" else "codex"
        final_reviewer = reviewer
        prior = self.base
        for index in range(1, number + 1):
            prefix = f"{self.reviews}/{self.scope}-r{index}"
            latest = index == number
            if not latest:
                self.prior_rounds.add(prefix)
            try:
                prior, final_reviewer = self.review_round(helper, script, prefix, prior, reviewer, panel,
                                                          latest, live and latest)
            except Refusal:
                raise
            except Exception as exc:
                raise Refusal(REVIEW, "verify installed review settings, brief, ledger and current panel evidence") from exc
        return final_reviewer

    def review_round(self, helper, script, prefix, prior, reviewer, panel, latest, live):
        """Rebuild the reviewed inputs from Git, including each earlier repair's actual starting point."""
        db = self.db
        folder = safe(db.root, prefix)
        raw = self.read(prefix + "/brief.json", REVIEW)
        brief = document(raw, REVIEW)
        rendered = self.read(prefix + "/BRIEF.md", REVIEW)
        answer = self.read(prefix + "/review.md", REVIEW).decode()
        ledger = self.read(prefix + "/FINDINGS.md", "FINDINGS").decode()
        require(not db.tree(self.rev, prefix + "/review.log"), REVIEW, "keep private review logs out of Git")
        reviewed = brief.get("head")
        subject, base = ("close", None) if self.close else ("phase", self.base)
        require(ancestor(db, reviewed, self.rev if self.close else self.head) and ancestor(db, prior, reviewed),
                REVIEW, "retain the reviewed heads in order within the tested history")
        if latest:
            if self.close:
                require(ancestor(db, self.head, reviewed) and changes(db, self.head, reviewed) == {self.path}
                        and db.tree(reviewed, self.path) == db.tree(self.rev, self.path),
                        REVIEW, "review the current exit evidence and question sweep")
            else:
                require(reviewed == self.head, REVIEW, "review the clean tested revision")
        blobs, links, deleted = self.review_inputs(helper, prefix, base, reviewed, brief)
        require(type(brief.get("version")) is int and brief["version"] == 1 and brief.get("subject") == subject
                and "base" in brief and "base_commit" in brief and brief["base"] == brief["base_commit"] == base
                and brief.get("dirty") is False and brief.get("pr") is None and text(brief.get("question"))
                and brief.get("left_out") == brief.get("notes") == [] and text(brief.get("created"))
                and isinstance(brief.get("claims"), list) and all(map(text, brief["claims"]))
                and sorted(brief.get("deleted", [])) == sorted(deleted),
                REVIEW, "use the exact subject, approved base and clean tested revision")
        inventory = {p: dict(path=p, sha256=digest(data)) for p, data in blobs.items()}
        for path, (mode, _) in links.items():
            inventory[path]["git_mode"] = mode
        files = brief.get("files")
        require(isinstance(files, list) and len(files) == len(inventory)
                and {f["path"]: f for f in files} == inventory
                and not any(helper["looks_secret"](p) for p in inventory)
                and helper["brief_text"](db.root, folder, brief).encode() == rendered,
                REVIEW, "review the full diff and spec or all close inputs in the exact rendered brief")
        # An earlier refused attempt describes its own command. Only the latest
        # may satisfy the protected project policy and live independent gate.
        settings_at = self.rev if latest else reviewed
        source = db.historical(settings_at, SETTINGS, BAD) if db.tree(settings_at, SETTINGS) else b"{}"
        settings = helper["load_settings"](raw=source)
        require((not panel or settings["reviewer"] in ("auto", reviewer))
                and (settings["panel_policy"] == "required") == panel
                and (not live or settings == helper["load_runtime_settings"](db.root)),
                REVIEW, "resolve the project reviewer or panel selection conflict")
        superseded = None
        if not self.close and self.path in inventory:
            superseded = (self.path, inventory[self.path]["sha256"])
        if panel:
            binding = document(self.read(prefix + "/panel-round.json", REVIEW), REVIEW)
            refs = {} if self.close else {binding["ref"]: reviewed}
            require(re.fullmatch(r"[A-Za-z0-9_-]{1,100}", binding["round_id"]) and settings["panel_coordinator"],
                    REVIEW, "bind a configured panel round")
            full = helper["panel_brief"](brief, "full", refs)
            packet = helper["freeze_panel_packet"](db.root, folder, full, blobs=blobs)
            require(packet.sha256 == binding["packet_sha256"], REVIEW, "retain the exact reviewed panel packet")
        else:
            run = document(self.read(prefix + "/run.json", REVIEW), REVIEW)
            if run.get("reviewer") == "kimi":
                require(db.tree(settings_at, SETTINGS) == db.tree(self.rev, SETTINGS), REVIEW,
                        "the Kimi round requires the protected review settings")
            reviewer = single_review(helper, run, reviewer, settings, raw, rendered, answer)
        rows = findings(helper, db, ledger, answer, reviewed, self.head)
        # Replay historical attestations made before close ledgers carried stable keys.
        if self.close and rows and (self.live_close or "Key" in rows[0]):
            self.close_findings(helper, rows, reviewed)
            self.close_ledgers[prefix + "/FINDINGS.md"] = ledger.encode()
        if live and panel:
            result = helper["read_panel_gate"](settings, packet, binding["round_id"], self.selection["driver"],
                                               binding["packet_sha256"], superseded=superseded)
            require(result["answer"] == answer, REVIEW, "retain the current gate seat answer")
        elif live:
            self.status(script, prefix, superseded)
        return reviewed, reviewer

    def close_findings(self, helper, rows, reviewed):
        """Carry verified dispositions across rounds, independent of reviewer numbering."""
        seen = set()
        for row in rows:
            key = row.get("Key")
            impact = row.get("Impact")
            status = row["Disposition"].lower()
            require(text(key) and key not in seen and row.get("Criterion") in self.required
                    and text(row.get("Reproducer")) and text(row.get("Owner"))
                    and impact in ("none", "wrong-answer", "data-loss", "safety", "resource", "missing-evidence"),
                    "FINDINGS", "bind each close finding to its key, exit criterion, impact, reproducer and owner")
            seen.add(key)
            for field in ("Artifact", "Evidence"):
                path, _, sha = row.get(field, "").rpartition("@")
                safe(self.db.root, path)
                require(not helper["looks_secret"](path)
                        and digest(self.db.historical(reviewed, path, "FINDINGS")) == sha,
                        "FINDINGS", "pin the affected artifact and evidence at the reviewed revision")
            if impact != "none":
                require(row["Class"].lower() == "blocking" and status == "fixed", "FINDINGS",
                        "escalate unresolved correctness, loss, safety, resource or evidence failures")
            if status == "fixed":
                require(self.required[row["Criterion"]] in row["Notes"], "FINDINGS",
                        "cite the successful regression gate for the repaired criterion")
            previous = self.deferred.get(key)
            if (previous and impact == "none"
                    and previous["Evidence"].rpartition("@")[2] == row["Evidence"].rpartition("@")[2]):
                require(status == "deferred" and all(row.get(k) == previous[k] for k in ("Owner", "Target", "Criterion")),
                        "FINDINGS", "retain the deferral unless evidence or required impact changes")
            if status == "deferred":
                require(text(row.get("Target")), "FINDINGS", "name a follow-up target")
                self.deferred[key] = row
            else:
                self.deferred.pop(key, None)

    def review_inputs(self, helper, prefix, base, reviewed, brief):
        db = self.db
        blobs = {p: db.historical(reviewed, p, REVIEW) for p in self.files}
        if self.close:
            for path, ledger in self.close_ledgers.items():
                require(db.historical(reviewed, path, REVIEW) == ledger, REVIEW,
                        "retain prior close dispositions unchanged in the next review")
                blobs[path] = ledger
            blobs[self.path] = db.historical(reviewed, self.path, REVIEW)
            return blobs, {}, set()
        paths = changes(db, base, reviewed)
        links = helper["git_links"](db.root, reviewed, paths)
        deleted = set()
        for path in paths:
            if path in links:
                require(path not in self.files and not path.startswith((self.folder + "/", self.reviews + "/")),
                        "UNSAFE_PATH", "verification and review evidence must be ordinary tracked files")
                blobs[path] = links[path][1]
            elif db.tree(reviewed, path):
                blobs[path] = db.historical(reviewed, path, REVIEW)
            else:
                deleted.add(path)
        path = prefix + "/diff.patch"
        blobs[path] = self.read(path, REVIEW)
        # Legacy rounds retain the original unfiltered diff.
        prior = brief.get("prior_patches", ())
        require(all(p in blobs and helper["prior_patch"](prefix, p) for p in prior)
                and blobs[path] == helper["review_diff"](db.root, base, reviewed, exclude=prior),
                REVIEW, "the reviewed patch differs from the tested diff")
        return blobs, links, deleted

    def status(self, script, prefix, superseded):
        """Only the old unit verification may have been replaced after its full diff was reviewed."""
        status = subprocess.run([sys.executable, "-I", "-B", script, "status", prefix, "--format", "json"],
                                cwd=self.db.root, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        report = json.loads(status.stdout)
        pending = [(row["path"], row["state"]) for row in report["coverage"] if row["state"] != "reviewed"]
        require(status.returncode == 0 and report["ok"] is True or
                status.returncode == 1 and superseded and pending == [(self.path, "unreviewed")]
                and len(report["rounds"]) == 1 and not report["rounds"][0]["problems"],
                REVIEW, "review_tool.py status must confirm the ledger, answer and coverage")

    def policy_checks(self, policy_base, target):
        """Check committed gate selection and start bindings without executing a historical runner."""
        db, gates = self.db, {}
        for key, path in POLICIES.items():
            code = "PYTHON_SAFETY" if key == "python_safety" else "REACH_EVIDENCE"
            protected, current = db.tree(policy_base, path), db.tree(self.rev, path)
            require(not db.tree(self.base, path) or protected or current,
                    code, "restore the policy enabled at unit entry")
            if not (protected or current):
                continue
            gates[key] = 0
            suffix = "SAFETY" if key == "python_safety" else "REACH"
            anchor = f"{self.anchor_prefix}-{suffix}-START.json"
            if not protected and not db.tree(self.rev, anchor):
                continue  # Policy adoption during this unit has no entry baseline.
            raw = db.read(anchor, code) if target else db.historical(self.rev, anchor, code)
            entry = document(raw, code)
            start, upstream = entry.get("start"), entry.get("target_sha")
            targets = (target,) if target else (self.branch, "origin/" + self.branch)
            require(type(entry.get("version")) is int and entry["version"] == 1 and entry.get("target") in targets
                    and ("milestone" not in self.unit or start == self.base) and ancestor(db, start, self.head)
                    and isinstance(upstream, str) and re.fullmatch(r"[0-9a-f]{%d}" % len(db.head), upstream)
                    and git(db.root, "merge-base", "--all", start, upstream).decode().split() == [entry.get("base")],
                    code, "restore the original phase anchor and target")
        return gates

    def inspect(self, rev, policy_base, target=None):
        db = self.db
        live = target is not None
        if getattr(self, "rev", None) != rev:
            self.results(rev)
        require(ancestor(db, policy_base, self.head), BAD, "verify the recorded policy base")
        protected = {}
        for path in PROTECTED_SETTINGS:
            if live:
                db.read(path, BAD, optional=True)  # ignored local overrides also affect the installed commands
            current = db.tree(rev, path)
            for source in (policy_base, self.base):
                original = db.tree(source, path)
                require(original == current, BAD,
                        "reconcile changed protected settings with the approved base: " + path)
            if current:
                protected[path] = document(db.historical(rev, path, BAD), BAD)
        panel_policy = protected.get(SETTINGS, {}).get("panel_policy", "legacy")
        require(panel_policy in ("legacy", "required"), BAD, "restore the configured review policy")
        panel = panel_policy == "required"
        required = self.selection["review"] or panel
        reviewer = None
        if required:
            try:
                reviewer = self.review(live, panel)
            except Refusal:
                raise
            except (ValueError, KeyError, AttributeError, TypeError, OSError, IndexError) as exc:
                raise Refusal(REVIEW, "invalid independent review evidence") from exc
        else:
            require(self.row["round"] is None, REVIEW, "use null for an unselected round")
        delta = changes(db, self.head, rev, history=True)
        require(delta <= self.proof.keys() and not any(p.rpartition("/")[0] in self.prior_rounds for p in delta)
                and db.tree(self.head, self.path) != db.tree(rev, self.path),
                STALE, "only the selected verification and review may follow the tested revision")
        gates = self.policy_checks(policy_base, target)
        receipt = dict(format="phase-verification/1", **self.unit, scope=self.scope, approval_sha256=self.approval,
                       revision=rev, tested=self.head, base=self.base, policy_base=policy_base, evidence=self.proof,
                       driver=self.selection["driver"], reviewer=reviewer, panel=panel, checks=gates)
        if self.selection["capture"]:
            receipt["usage"] = "observed"
        return receipt

    def live(self, pl, args, state, nn, folder, binding):
        db = self.db
        require(args.harness == self.selection["driver"], "BAD_DRIVER", "use the approved implementation harness")
        clean(db)
        branch = state["base_branch"]
        target, tip, policy_base = target_base(db, branch)
        if not binding:
            require(policy_base == self.base, STALE, "reconcile the selected roadmap base")
        for path in PROTECTED_SETTINGS:
            require(db.tree(tip, path) == db.tree(policy_base, path), BAD,
                    "reconcile changed target settings before verification: " + path)
        for key, path in POLICIES.items():
            code = "PYTHON_SAFETY" if key == "python_safety" else "REACH_EVIDENCE"
            db.read(path, code, optional=True)
            require(db.tree(tip, path) == db.tree(policy_base, path), code, "reconcile changed target policy")
        receipt = self.inspect(db.head, policy_base, target)
        if self.selection["capture"]:
            driver_check(db, args, *(binding or ("roadmap." + nn, "phase-" + nn.split(".")[0])))
        else:
            require(not args.usage_stdin, "USAGE", "capture is not selected for this unit")
        gates = db.tool.phase_reach_evidence(pl, nn, state, "phase", args.safety_python, folder=folder)
        require(receipt["checks"] == gates and target_base(db, branch) == (target, tip, policy_base),
                STALE, "the protected base or configured checks changed during verification")
        clean(db)
        db.unchanged()
        return receipt

    def replay(self, rev, path, citations, extra=()):
        db = self.db
        parent = db.parent(rev, BAD)
        require(self.receipt in citations and self.path in citations, BAD,
                "cite committed verification.json and the live attestation in the record")
        raw = db.historical(rev, self.receipt, BAD)
        saved = document(raw, BAD)
        require(saved.get("revision") == parent and not db.tree(parent, self.receipt)
                and changes(db, parent, rev) <= {path, self.receipt, *extra},
                STALE, "commit only the attestation, ruling if applicable, and numbered record on the verified revision")
        expected = self.inspect(parent, saved.get("policy_base"))
        require(raw == encode(expected) and self.proof.keys() <= citations.keys(), BAD,
                "restore the exact public attestation and cite every retained review artifact")
        header, _, body = db.historical(rev, path, BAD).decode().replace("\r\n", "\n").partition("\n---\n")
        fields = record_header(header)
        sections = check_sections(body, self.scope)
        if self.close:
            require(sections["## Open questions"] in ("", "None."), "OPEN_QUESTIONS",
                    "resolve new questions in the reviewed sweep before closing")
        last = {g["command"]: g for g in fields.get("gates", fields.get("gate"))}
        for gate in self.row["gates"]:
            observed = last.get(gate["command"], {})
            require(observed.get("exit") == "0" and observed.get("output") == gate["output"],
                    BAD, "copy the selected gate results into the numbered record")
        slow = self.row["slow"]
        if "trigger" in slow:
            require(fields.get("slow_cadence") == [slow], BAD, "restore the selected slow cadence")
        else:
            observed = fields.get("slow_gate", [{}])[0]
            require({k: v for k, v in observed.items() if k != "note"} == dict(slow, exit="0"),
                    BAD, "restore the selected slow gate")
        require(self.row["refactoring"]["reason"] in sections["## Refactoring review"],
                BAD, "retain the separate refactoring rationale in the numbered record")
        return expected


def phase_check(m, state):
    selection = dict(state.receipt["verification"], review=True, capture=True, refactoring=True)
    return Verification(m.git, m.unit, state.approval, m.phase, state.activation, f"{m.home}/evidence/{m.phase}",
                        m.notes + "/reviews", selection, state.receipt["requirements"], [m.spec],
                        state.receipt["base_branch"], f"{m.notes}/{m.phase}")


def replay(m, state, rev, path, citations):
    check = phase_check(m, state)
    governed = m.git.tool.governed_replay(m.git.root, rev, check.branch)
    extra = [f"{m.home}/evidence/{m.phase}/completion.json"] if governed else []
    result = check.replay(rev, path, citations, extra)
    require(ancestor(m.git, state.start, check.head), BAD, "test after the latest approval checkpoint")
    return result


def question_sweep(questions, sweep):
    require(isinstance(sweep, dict) and sweep.keys() == questions, "OPEN_QUESTIONS",
            "disposition every inherited and recorded open question")
    for row in sweep.values():
        require(isinstance(row, dict) and row.keys() in ({"answer"}, {"residual", "owner"}, {"deferred", "owner", "target"})
                and all(map(text, row.values())), "OPEN_QUESTIONS",
                "give an evidenced answer, assigned residual or reason, owner and target for deferral")


def close_check(m, state, rev):
    db = m.git
    plan = m.read(rev, m.plan, BAD)
    contract = close_selection(plan, BAD)
    require(contract.keys() == {"phases", "requirements", "questions", "slow"}
            and contract["phases"][-1] == m.phase
            and isinstance(contract["questions"], list) and all(map(text, contract["questions"])),
            BAD, "name the required phases, terminal phase, questions and exit gates")
    validate_commands(contract["requirements"], contract["slow"])
    require(m.binding(rev)["plan_sha256"] == digest(plan), BAD, "restore the latest approved plan")
    inventory = m.inventory(rev)
    require(not any(name.endswith("-close.md") for name in inventory), BAD, "already closed")
    phases = [r[4:-3] for r in inventory if re.fullmatch(PHASE, r[4:-3])]
    approvals = git(db.root, "ls-tree", "-rz", "--name-only", rev, "--", ":(literal)" + m.notes)
    selected = {Path(p.decode()).name.removesuffix("-approval.json") for p in approvals.split(b"\0")
                if re.fullmatch(re.escape(m.notes) + "/" + PHASE + "-approval.json", p.decode())}
    require(contract["phases"] == phases and set(phases) == selected, BAD,
            "complete every approved milestone phase in the selected order before close")
    questions = set(contract["questions"])
    files = [m.plan]
    for name in inventory:
        scope = name[4:-3]
        path = f"{m.home}/{name}"
        files.append(path)
        if scope in phases:
            peer = Milestone(db, m.unit["planning_dir"], m.name, scope)
            proof = peer.completion()
            require(proof.details["record_sha256"] == digest(m.read(rev, path, BAD)), BAD, "stale phase record")
            core = m.contracts[rev]
            if core and scope == core["core"][-1]:
                require(proof.core == core, "DEPENDENCY", "the completed core must prove the approved dvt-mvp")
        body = m.read(rev, path, BAD).decode().replace("\r\n", "\n").partition("\n---\n")[2]
        section = check_sections(body, scope if scope in phases else "plan")["## Open questions"]
        questions.update(line.strip() for line in section.splitlines() if line.strip() not in ("", "None."))
    selection = dict(driver=state.receipt["verification"]["driver"], slow=contract["slow"],
                     review=True, refactoring=True, capture=False)
    unit = {k: v for k, v in m.unit.items() if k != "phase"}
    check = Verification(db, unit, digest(plan), "close", state.activation, m.home + "/evidence/close",
                         m.notes + "/reviews", selection, contract["requirements"], files,
                         state.receipt["base_branch"], f"{m.notes}/{m.phase}")
    check.results(rev)
    terminal = m.introduction(rev, f"{m.home}/{m.latest(rev, m.phase, 'MISSING_RECORD')}")
    require(ancestor(db, terminal, check.head) and all(p.startswith(m.home + "/") for p in
            changes(db, terminal, check.head, history=True)), STALE, "verify close after the last recorded product change")
    question_sweep(questions, check.row["sweep"])
    return check


def attest(m, state, pl, args, close, reroute):
    db = m.git
    check = close_check(m, state, db.head) if close else phase_check(m, state)
    require(db.read(check.receipt, BAD, optional=True) is None, BAD, "restore or inspect the pending attestation")
    if not close:
        check.results(db.head)
        require(ancestor(db, state.start, check.head), BAD, "test after the latest approval checkpoint")
        if "acceptance" in state.receipt:
            m.tests.perform(state, SimpleNamespace(action="verify"), reroute)
        if "execution" in state.receipt:
            require(not m.execution.pending and len(m.execution.accepted) == len(state.receipt["execution"]["waves"]),
                    "BAD_EXECUTION", "finish the approved waves before attesting")
    result = check.live(pl, args, state.receipt, m.phase, db.root / m.notes, (m.name, m.phase))
    reroute()
    m.publish_note(check.receipt, result, True, ".verification-")
    return dict(result, attestation=check.receipt, attestation_sha256=digest(encode(result)))


def close_record(m, state, *, refresh=False):
    db = m.git
    name = m.latest(db.head, "close", "MISSING_RECORD")
    path = m.home + "/" + name
    rev = m.introduction(db.head, path)
    parent = db.parent(rev, BAD)
    check = close_check(m, state, parent)
    _, citations = m.record(rev, path, "close")
    ruling = m.notes + "/close-ruling.md"
    require({ruling, *check.files} <= citations.keys(), BAD, "cite the close ruling, plan and all earlier records")
    scope = dict(check.unit, scope="close", plan_sha256=check.approval, attestation_sha256=citations.get(check.receipt))
    verdict = db.historical(rev, ruling, "BAD_APPROVAL")
    extra = {ruling}
    if verdict.rstrip().split(b"\n")[-1].startswith(b"dvt-decision "):
        row = document(verdict.rstrip().split(b"\n")[-1].removeprefix(b"dvt-decision "), "BAD_APPROVAL")
        if row.get("decision") == "delegated (auto=true) approved":
            grant = m.notes + "/close-delegation.md"
            require(grant in citations, "BAD_APPROVAL", "cite the distinct owner delegation for close")
            decision_note(db.historical(rev, grant, BAD), dict(scope, decision="owner delegated (auto=true)"))
            extra.add(grant)
            scope.update(decision=row["decision"], delegation_sha256=citations[grant])
    scope.setdefault("decision", "owner approved")
    decision_note(verdict, scope)
    result = check.replay(rev, path, citations, extra)
    for source in citations:
        require(db.read(source) == db.historical(rev, source, BAD), "BAD_RECORD", "changed close evidence")
    require(m.inventory(db.head)[-1] == name, "BAD_RECORD", "numbered records follow the close")
    sha = digest(db.read(path))
    count = sum("residual" in row for row in check.row["sweep"].values())
    receipt = dict(revision=rev, record=path, sha256=sha, evidence=list(citations), count=count)
    try:
        m.cache_close(receipt)
    except (OSError, RuntimeError, Refusal) as exc:
        if refresh:
            raise Refusal("CLOSE_CACHE", "could not publish the private close receipt") from exc
    return dict(status="closed", record=name, record_sha256=sha, verification=result)


def roadmap_selection(db, pl, nn, path, rev, *, entry=False):
    tool = db.tool
    raw = db.read(path, "VERIFICATION_REQUIRED")
    selection = document(raw, BAD)
    unit = dict(project=db.project, planning_dir=tool.PLANNING, phase=nn)
    folder = pl.phase_dir(nn)
    require(folder and len([p for p in folder.parent.glob(nn + "-*") if p.is_dir()]) == 1,
            BAD, "restore the unique phase folder")
    state = tool.parse_frontmatter(db.historical(rev, tool.PLANNING + "/STATE.md", BAD).decode())
    require((entry or state.get("phase_status") == "verified") and tool.norm_phase(state.get("current_phase")) == nn
            and state.get("phase_branch") != state.get("base_branch"), "BAD_BRANCH",
            "verify the approved phase on its registered branch")
    context = (folder / f"{nn}-CONTEXT.md").relative_to(db.root).as_posix()
    if entry:
        for name in (tool.PLANNING + "/STATE.md", tool.PLANNING + "/DECISIONS.md", context):
            db.read(name, BAD)
        dirs = git(db.root, "ls-tree", "-d", "--name-only", "-z", rev + ":" + tool.PLANNING + "/phases")
        require([d for d in dirs.decode().split("\0") if d.startswith(nn + "-")] == [folder.name]
                and db.branch == state["phase_branch"]
                and selection.get("base") == target_base(db, state["base_branch"])[2],
                BAD, "restore the approved phase folder, branch and base")
    expected = dict(unit, format="roadmap-verification/1", branch=state["phase_branch"], base_branch=state["base_branch"],
                    context_sha256=digest(db.historical(rev, context, BAD)))
    flags = {"review", "refactoring", "capture"}
    require(selection.keys() == expected.keys() | flags | {"driver", "requirements", "regression", "dec", "base"}
            and all(selection[k] == v for k, v in expected.items())
            and all(type(selection[k]) is bool for k in flags)
            and selection["driver"] in ("codex", "claude") and command(selection["regression"])
            and isinstance(selection["requirements"], dict) and selection["requirements"]
            and all(map(command, selection["requirements"].values())) and "regression" not in selection["requirements"]
            and selection["regression"] not in selection["requirements"].values()
            and len(db.history(db.head, path)) == 1 and db.historical(rev, path, BAD) == raw,
            BAD, "restore the scoped roadmap selection and final regression")
    decisions = db.historical(rev, tool.PLANNING + "/DECISIONS.md", "NEEDS_DEC")
    Milestone.owner_row(tool, decisions, selection["dec"], f"verification {nn} {digest(raw)}")
    evidence = folder.relative_to(db.root).as_posix() + f"/{nn}-EVIDENCE"
    return Verification(db, unit, digest(raw), "phase-" + nn, selection["base"], evidence,
                        evidence + "/reviews", dict(selection, slow=None),
                        dict(selection["requirements"], regression=selection["regression"]), [],
                        state["base_branch"], folder.relative_to(db.root).as_posix() + "/" + nn)


def roadmap(db, pl, args, nn, state, path):
    require(db.branch == state.get("phase_branch"), "BAD_BRANCH", "select the registered phase branch")
    for file in ("STATE.md", "ROADMAP.md", "DECISIONS.md"):
        db.read(db.tool.PLANNING + "/" + file, BAD)
    check = roadmap_selection(db, pl, nn, path, db.head)
    require(db.read(check.receipt, BAD, optional=True) is None and not db.history(db.head, check.receipt),
            BAD, "inspect the existing roadmap attestation before continuing")
    problems = db.tool.gate_problems(pl, nn, "verified")
    require(not problems, "GATE_BLOCKED", "restore native roadmap evidence: " + ", ".join(problems))
    return check, check.live(pl, args, state, nn, pl.phase_dir(nn), None)


def roadmap_replay(db, pl, nn, path):
    """Follow the original state transition, even if the project later changes settings."""
    folder = pl.phase_dir(nn).relative_to(db.root).as_posix()
    receipt = f"{folder}/{nn}-EVIDENCE/attestation.json"
    history = db.history(db.head, receipt)
    require(len(history) == 1, BAD, "retain the original roadmap attestation")
    landing = history[0]
    parent = db.parent(landing, BAD)
    check = roadmap_selection(db, pl, nn, path, parent)
    result = check.inspect(parent, check.base)
    state = db.tool.PLANNING + "/STATE.md"
    metadata = db.tool.parse_frontmatter(db.historical(landing, state, BAD).decode())
    governed = db.tool.governed_replay(db.root, landing, check.branch)
    extra = {f"{db.tool.PLANNING}/{nn}-DVT-COMPLETION.json"} if governed else set()
    require(nn in db.tool.phase_list(metadata.get("completed_phases", "")) and db.read(receipt, BAD) == encode(result)
            and changes(db, parent, landing) <= {receipt, state, *extra, db.tool.PLANNING + "/ROADMAP.md",
                                                  db.tool.PLANNING + "/REQUIREMENTS.md"},
            BAD, "commit the attestation with the verified roadmap transition")
    for source in check.proof:
        require(db.read(source, BAD) == db.historical(parent, source, BAD), BAD, "changed roadmap evidence")
    return result
