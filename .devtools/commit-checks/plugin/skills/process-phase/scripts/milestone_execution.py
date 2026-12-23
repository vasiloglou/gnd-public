"""Supervise opted-in native milestone waves. No provider, project launch command or ref update.

An admission is a one-use reservation. The supervisor retains the isolated commits,
review and scoped human decision, then lands the exact reviewed tree independently.
Replay follows the original commits, without consulting a later developer's accounts.
"""

from collections import Counter
import os
from pathlib import Path
import re
import runpy
import stat
import subprocess
import sys
import tempfile
from typing import TYPE_CHECKING
import unicodedata

if TYPE_CHECKING:
    from milestone_state import Refusal, digest, document, encode, git, require, safe


IDENT = r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}"
CONFIG = (".devtools/phase_tool.settings.json", ".devtools/coder_pool.settings.json",
          ".devtools/components_index.settings.json", ".devtools/rules_check.settings.json",
          ".devtools/review_tool.settings.json", ".devtools/coders_tool.settings.json",
          ".devtools/workflow-routing.json", ".devtools/commit-checks.settings.json")
# Fingerprint the complete versioned question and template, including every
# substitution site. Add a version for new wording and retain historical pins.
AUDIT_V1 = "d235511b0061fa46fbd5255ab7b45e58a0248c6ea579e7426004b493070e0675"


def sha(value):
    return digest(encode(value))


def overlaps(left, right):
    a, b = (unicodedata.normalize("NFC", item.rstrip("/")).casefold().split("/") for item in (left, right))
    return a[:len(b)] == b or b[:len(a)] == a


def names(items):
    return (isinstance(items, list) and items and all(isinstance(s, str) and s.strip() for s in items)
            and len(set(items)) == len(items))


def capacity(tracks, limits, detail=""):
    accounts = Counter((t["coder"].split("/")[0], t["account"]) for t in tracks)
    require(len(tracks) <= limits["effective_tracks"] and
            max(accounts.values()) <= limits["max_sessions_per_account"],
            "POOL_LIMIT", "exceeds effective tracks or shared tool/account capacity" + detail)


def roadmap_book(common):
    """Read the shared ownership file under the progress lock, failing closed on damage."""
    code = "BAD_EXECUTION"
    path = common / "dvt-roadmap-reservations.json"
    try:
        original = path.lstat()
        require(stat.S_ISREG(original.st_mode) and original.st_nlink == 1 and not original.st_mode & 0o022,
                code, "unsafe roadmap reservations")
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except FileNotFoundError:
        return dict(version=1, generation=0, owners={}, accepted={})
    except OSError as exc:
        raise Refusal(code, "unsafe roadmap reservations") from exc
    with os.fdopen(fd, "rb") as stream:
        meta = os.fstat(fd)
        require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and os.path.samestat(original, meta),
                code, "unsafe roadmap reservations")
        saved = document(stream.read(), code)
    require(saved.keys() == {"version", "generation", "owners", "accepted"}
            and type(saved["version"]) is int and saved["version"] == 1
            and type(saved["generation"]) is int and saved["generation"] >= 0
            and all(isinstance(saved[k], dict) for k in ("owners", "accepted")),
            code, "invalid roadmap reservations")

    def hex_id(value, pattern):
        return isinstance(value, str) and re.fullmatch(pattern, value)

    def literal(value):
        return (isinstance(value, str) and value and not re.search(r"[\x00-\x1f\\:*?\[\]]", value)
                and all(p.casefold() not in ("", ".", "..", ".git") for p in value.rstrip("/").split("/"))
                and not value.endswith("//"))

    oid = r"(?:[0-9a-f]{40}|[0-9a-f]{64})"
    attempts, decisions = set(), set()
    for key, owner in saved["owners"].items():
        require(isinstance(owner, dict)
                and {"slug", "project", "unit", "generation", "attempt", "paths", "ref", "tip", "base",
                     "checkout_id", "binding_id", "account_id", "driver", "workers", "state", "slot_id", "coordinator_pid"} <= owner.keys()
                and hex_id(owner["project"], oid) and isinstance(owner["slug"], str)
                and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", owner["slug"])
                and key == owner["project"] + "/" + owner["slug"]
                and hex_id(owner["attempt"], r"[0-9a-f]{32}") and owner["attempt"] not in attempts
                and type(owner["generation"]) is int and 0 < owner["generation"] <= saved["generation"]
                and type(owner["coordinator_pid"]) is int and 0 < owner["coordinator_pid"] < 2**31
                and type(owner["workers"]) is int and owner["workers"] > 0
                and owner["state"] in ("reserved", "active", "yielding", "held")
                and owner["driver"] in ("codex", "claude")
                and isinstance(owner["unit"], str) and re.fullmatch(r"(phase-[1-9][0-9]*|close)", owner["unit"])
                and literal(owner["ref"]) and owner["ref"].startswith("refs/heads/")
                and all(hex_id(owner[k], oid) for k in ("tip", "base"))
                and all(hex_id(owner[k], r"[0-9a-f]{64}") for k in ("checkout_id", "binding_id", "account_id"))
                and (owner["slot_id"] is None or hex_id(owner["slot_id"], r"[0-9a-f]{64}"))
                and isinstance(owner["paths"], list) and owner["paths"] and all(map(literal, owner["paths"])),
                code, "invalid roadmap owner")
        required = {"slug", "project", "unit", "generation", "attempt", "paths", "ref", "tip", "base",
                    "checkout_id", "binding_id", "account_id", "driver", "workers", "state", "slot_id", "coordinator_pid"}
        notices = owner.get("notices", [])
        require(isinstance(notices, list) and all(
            isinstance(item, list) and len(item) == 6 and hex_id(item[1], oid)
            and all(literal(value) for value in item) for item in notices),
            code, "invalid roadmap steering coordinates")
        require(owner.keys() <= required | {"receipt", "result", "reason", "notices", "dec"}
                and ("dec" not in owner or hex_id(owner["dec"], r"DEC-(?:[1-9][0-9]{3}|[0-9]{3})"))
                and (owner["state"] not in ("active", "yielding") or owner["slot_id"])
                and (owner["state"] != "yielding" or owner.get("result") in ("wait", "completed")
                     and isinstance(owner.get("reason"), str)), code, "invalid roadmap disposition")
        if "receipt" in owner:
            pin = owner["receipt"]
            require(isinstance(pin, dict) and pin.keys() == {"revision", "path", "sha256"}
                    and hex_id(pin["revision"], oid) and literal(pin["path"])
                    and hex_id(pin["sha256"], r"[0-9a-f]{64}"), code, "invalid roadmap receipt")
        if "dec" in owner:
            require(owner["dec"] not in decisions, code, "duplicate reserved decision")
            decisions.add(owner["dec"])
        attempts.add(owner["attempt"])
    for path, pin in saved["accepted"].items():
        require(literal(path) and isinstance(pin, dict) and pin.keys() == {"revision", "entry"}
                and hex_id(pin["revision"], oid) and (pin["entry"] is None or
                    isinstance(pin["entry"], list) and len(pin["entry"]) == 2
                    and pin["entry"][0] in ("100644", "100755") and hex_id(pin["entry"][1], oid)),
                code, "invalid roadmap writer revision")
    return saved


class Execution:
    def __init__(self, milestone):
        self.m, self.db = milestone, milestone.git
        self.tool, self.root = self.db.tool, self.db.root
        self.stem = f"{milestone.notes}/{milestone.phase}-wave-"
        self.key = milestone.name + "/" + milestone.phase
        self.candidate = r"[0-9a-f]{%d}" % len(self.db.head)
        self.helpers = {}
        self.artifacts = set()
        self.pending = None
        self.accepted = []
        self.previous = None

    def audit_contract(self):
        """Freeze the installed wording at admission, before a candidate exists."""
        brief = dict(subject="dedup", question="{question}", files=[dict(path="{path}", sha256="{sha256}")])
        template = self.helper("review_tool.py")["brief_text"](self.root, self.root, brief)
        return dict(version=1, question=self.tool.WAVE_AUDIT_INSTRUCTIONS, template=template)

    def helper(self, name):
        if name not in self.helpers:
            path = (safe(self.tool.PLUGIN, "skills/" + name) if "/" in name else Path(__file__).with_name(name))
            require(path.is_file() and not path.is_symlink() and path.stat().st_size,
                    "MISSING_HELPER", f"install {name} with this phase tool")
            try:
                self.helpers[name] = runpy.run_path(str(path))
            except (SystemExit, ValueError, TypeError, AttributeError) as exc:
                raise Refusal("SETTINGS", f"cannot load {name} and its project configuration") from exc
        return self.helpers[name]

    def settings(self, rev, path):
        if not self.db.tree(rev, path):
            return {}
        return document(self.db.historical(rev, path, "SETTINGS"), "SETTINGS")

    def validate(self, receipt, rev):
        code = "BAD_EXECUTION"
        contract = receipt["execution"]
        require(contract.keys() == {"base", "waves"} and isinstance(contract["base"], str)
                and re.fullmatch(self.candidate, contract["base"]) and isinstance(contract["waves"], list)
                and contract["waves"], code, "declare a full merge base and one or more waves")
        settings = self.tool.DEFAULT_SETTINGS | self.settings(rev, CONFIG[0])
        pool = self.settings(rev, CONFIG[1])
        index = self.settings(rev, CONFIG[2]).get("docs_dir", "docs/components")
        for path in (index, pool.get("team_config", ".devtools/coders.toml"),
                     pool.get("local_config", ".devtools/coders.local.toml")):
            safe(self.root, path)
        protected = [self.m.unit["planning_dir"], ".gitmodules", ".gitattributes", ".gitignore", ".devtools",
                     ".claude", ".codex", ".agents", ".devtools.toml", ".devtools-receipt.json",
                     settings["acceptance_dir"], settings["golden_dir"], pool.get("team_config", ".devtools/coders.toml"),
                     pool.get("local_config", ".devtools/coders.local.toml"),
                     index + "/decisions", index + "/receipts", index + "/overrides", index + "/rules.json",
                     index + "/layers.toml", index + "/unassigned-baseline.txt"]
        if "acceptance" in receipt:
            protected.extend([*self.m.tests.paths(receipt["acceptance"]), "pytest.ini", ".pytest.ini",
                              "pytest.toml", ".pytest.toml", "pyproject.toml", "setup.cfg", "tox.ini"])
        used = set()
        for wave in contract["waves"]:
            require(isinstance(wave, list) and wave, code, "a wave needs a nonempty track list")
            primaries, paths, trials = {}, [], set()
            for t in wave:
                keys = {"id", "role", "coder", "account", "requirements", "paths", "max_added", "search"}
                require(isinstance(t, dict) and keys <= t.keys() <= keys | {"trial_of", "rehearsal"}
                        and all(isinstance(t[k], str) and re.fullmatch(IDENT, t[k]) for k in ("id", "account", "search"))
                        and t["id"] not in used | {"combined"} and t["role"] == "phase-implementer"
                        and isinstance(t["coder"], str) and re.fullmatch(r"[a-z][a-z0-9_-]*/[\w][\w.:/-]*", t["coder"])
                        and names(t["requirements"]) and set(t["requirements"]) <= receipt["requirements"].keys()
                        and names(t["paths"]) and set(t["paths"]) <= set(receipt["paths"])
                        and type(t["max_added"]) is int and t["max_added"] > 0,
                        code, "bind each unique supervised track to approved requirements, paths and a budget")
                used.add(t["id"])
                if "trial_of" in t:
                    parent = t["trial_of"]
                    require(isinstance(parent, str) and parent in primaries and
                            all(t[k] == primaries[parent][k] for k in ("paths", "requirements", "max_added"))
                            and t["coder"] != primaries[parent]["coder"] and (parent, t["coder"]) not in trials,
                            code, "each trial needs a distinct coder and its exact primary scope")
                    trials.add((parent, t["coder"]))
                else:
                    primaries[t["id"]] = t
                    for path in t["paths"]:
                        safe(self.root, path)
                        # A project may place generated component pages under .devtools.
                        # Its settings, rules and search records stay supervisor-owned.
                        page = re.fullmatch(re.escape(index) + r"/(COMPONENTS|graph|modules/[^/]+)\.md", path)
                        require(not any(overlaps(path, other) for other in protected + paths
                                        if not (page and other == ".devtools"))
                                and not re.search(r"[*?\[\]:]", path)
                                and Path(path).name.casefold() not in ("conftest.py", ".gitattributes", ".gitignore")
                                and not self.helper("review_tool.py")["looks_secret"](path),
                                code, f"protected or overlapping write: {path}")
                        paths.append(path)
                if "rehearsal" in t:
                    r = t["rehearsal"]
                    require(isinstance(r, dict) and r.keys() == {"entry", "request", "assets", "modes", "dec"}
                            and isinstance(r["entry"], str) and isinstance(r["request"], dict) and r["request"]
                            and names(r["assets"]) and names(r["modes"]) and set(r["modes"]) == {"start", "resume"}
                            and isinstance(r["dec"], str) and self.tool.DEC_ID.fullmatch(r["dec"]),
                            code, "declare the exact request, assets, both modes and spend decision")
            rehearsals = [t["rehearsal"] for t in wave if "rehearsal" in t]
            require(len(rehearsals) <= 1, code, "separate rehearsals into distinct waves")
            for spec in rehearsals:
                entry = settings["paid_entry_points"].get(spec["entry"], {})
                for root in entry.get("paths", []) + spec["assets"]:
                    safe(self.root, root)
                    require(not any(overlaps(root, path) for path in paths),
                            "REHEARSAL", "wave writes overlap rehearsed code or assets")

    def pool(self, state, number):
        """Resolve only explicit selectors. Never persist paths, credentials or environment overrides."""
        pool = self.helper("coder_pool.py")
        self.helper("codex_gate.py")
        coders = self.helper("coders/scripts/coders_tool.py")
        tools = self.settings(self.db.head, CONFIG[5]).get("tools", coders["DEFAULT_SETTINGS"]["tools"])
        require(names(tools), "POOL_DENIED", "check the project's enabled coder tools")
        for key in ("TEAM_CONFIG", "LOCAL_CONFIG"):
            safe(self.root, pool[key])
        try:
            config = pool["load_config"](self.root)
            roles = pool["table"](config, "roles")
            parallel = pool["table"](config, "parallel")
            require(roles.get("coders") or roles.get("implementer"), "POOL_DENIED", "configure the coder explicitly")
            require(all(type(parallel.get(k, 1)) is int and parallel.get(k, 1) > 0 for k in pool["LIMITS"]),
                    "POOL_DENIED", "invalid configured pool limit")
            resolved = pool["resolve"](config, pool["detect"]())
        except SystemExit as exc:
            raise Refusal("POOL_DENIED", "invalid coder pool or local trial consent") from exc
        current = resolved["coders"]
        waves = state.receipt["execution"]["waves"]
        wave = waves[number-1]
        count = sum("trial_of" in t for group in waves[:number] for t in group)
        policy = resolved.get("trials")
        by_id = {t["id"]: t for t in wave}
        for t in wave:
            try:
                coders["parse_trailer"](t["coder"], tools)
            except ValueError as exc:
                raise Refusal("POOL_DENIED", "disabled or unknown coder") from exc
            matches = [row for row in current["pool"] if row["account"] == t["account"]
                       and f"{row['tool']}/{row['model'] or 'default'}" == t["coder"]]
            require(not current["fallback"] and len(matches) == 1 and matches[0]["risk"] == "any",
                    "POOL_DENIED", f"need an available explicit unrestricted coder and account for {t['id']}")
            if "trial_of" in t:
                primary = by_id[t["trial_of"]]["coder"]
                eligible = coders["trial_candidates"]
                require(policy and count <= policy["max_runs_per_phase"]
                        and t["coder"] in eligible(policy, t["id"], primary, True),
                        "TRIAL_DENIED", "need local trial selection, eligible primary and remaining phase capacity")
        capacity(wave, current)
        return {key: current[key] for key in ("effective_tracks", "max_sessions_per_account")}

    def decision(self, rev, dec, marker):
        return digest(self.m.decision_row(rev, dec, marker).encode())

    def search(self, rev, approval, track):
        code = "BAD_SEARCH"
        index = self.helper("components/scripts/components_index.py")
        folder = self.settings(approval, CONFIG[2]).get("docs_dir", "docs/components")
        inputs = {}

        def record(kind, key):
            require(isinstance(key, str) and re.fullmatch(IDENT, key), code, "invalid component search ID")
            path = f"{folder}/{kind}/{key}.json"
            data = self.m.read(rev, path, code)
            require(data == self.m.read(approval, path, code), code, "restore the approved search evidence")
            row = document(data, code)
            require(self.tool.receipt_version_one(row) and row.get("id") == key, code, "wrong search record")
            try:
                index["validate_search_record"](kind, key, row)
            except (ValueError, KeyError, TypeError) as exc:
                raise Refusal(code, "invalid search evidence") from exc
            inputs[path] = digest(data)
            return row

        decision = record("decisions", track["search"])
        require(set(track["paths"]) <= set(decision["files"]) and names(decision["receipts"]),
                code, "the search decision must cover the whole assignment")
        for rid in decision["receipts"]:
            row = record("receipts", rid)
            require(row["query"].strip() and git(self.root, "merge-base", row["head"], approval).decode().strip()
                    == row["head"], code, "search must precede approval in the same project")
            if row.get("ontology"):
                require(index["ontology_receipt_current"](self.root, rev, row["head"],
                                                          folder + "/COMPONENTS.md", row["ontology"]),
                        code, "stale ontology search binding")
            for path in track["paths"]:
                require(self.db.tree(rev, path) or path not in row["modules"],
                        code, "new module already observed in the search receipt")
        return inputs

    def rehearsal(self, state, rev, number, track, preview=False):
        spec = track["rehearsal"]
        config = self.settings(rev, CONFIG[0]).get("paid_entry_points", {}).get(spec["entry"])
        require(config and set(spec["modes"]) <= config["modes"].keys()
                and len(spec["assets"]) >= config["min_assets"], "REHEARSAL", "check entry, modes and asset minimum")
        roots = set(config["paths"] + spec["assets"])
        for path in roots:
            safe(self.root, path)
        files = self.helper_tests["snapshot"](self.db, rev, roots, rev == self.db.head)
        require(all(any(self.helper_tests["covered"](p, [path]) for p in files) for path in roots)
                and all(path in files for path in spec["assets"]), "REHEARSAL", "commit the code and each asset")
        request = dict(self.m.unit, approval_sha256=state.approval, checkpoint_sha256=state.checkpoint,
                       wave=number, track=track["id"], coder=track["coder"], account=track["account"],
                       step="implement", config_sha256=sha(config), files=files, **spec)
        path = f"{self.stem}{number}-rehearsal.json"
        marker = f"wave-spend {self.key} {number} {sha(request)}"
        if preview:
            return dict(path=path, request=request, marker=marker)
        proof = document(self.m.read(rev, path, "REHEARSAL"), "REHEARSAL")
        output = proof.get("output")
        require(isinstance(output, str) and output.strip() and
                encode(proof) == encode(dict(request, exit=0, output=output)),
                "REHEARSAL", "need one successful no-cost observation for these exact inputs and both modes")
        return dict(receipt=sha(proof), marker=marker, authority=self.decision(rev, spec["dec"], marker))

    @property
    def helper_tests(self):
        if "snapshots" not in self.helpers:
            self.helpers["snapshots"] = self.m.companion("milestone_tests.py")
        return self.helpers["snapshots"]

    def lock(self, state, rev):
        if "acceptance" not in state.receipt:
            return None
        tests = self.m.tests
        previous, lock = tests.history(rev)
        require(previous, "MISSING_LOCK", "commit the initial test lock first")
        tests.check_lock(rev, state, lock, tests.inputs(state, rev, live=rev == self.db.head))
        return previous

    def inputs(self, state, number, rev):
        """Bind the original approval commit, immutable inputs and each scoped handoff."""
        approval = self.db.history(rev, self.m.approval)[-1]
        paths = list(CONFIG)
        paths.append(self.settings(approval, CONFIG[1]).get("team_config", ".devtools/coders.toml"))
        for path in paths:
            safe(self.root, path)
            require(self.db.tree(approval, path) == self.db.tree(rev, path),
                    "BAD_EXECUTION", "approved project checks or team configuration changed")
            if rev == self.db.head:
                self.db.read(path, optional=True)
        evidence = {}
        for t in state.receipt["execution"]["waves"][number-1]:
            row = dict(search=self.search(rev, approval, t))
            if "rehearsal" in t:
                row["rehearsal"] = self.rehearsal(state, rev, number, t)
            evidence[t["id"]] = row
        return dict(approval_commit=approval, evidence=evidence, lock_sha256=self.lock(state, rev))

    def admission(self, state, number, rev, driver, limits, audit):
        tracks = state.receipt["execution"]["waves"][number-1]
        require(sha(audit) == AUDIT_V1, "BAD_AUDIT", "unknown or altered audit version, question or template")
        require(state.status == "active" and driver in ("claude", "codex") and isinstance(limits, dict)
                and limits.keys() == {"effective_tracks", "max_sessions_per_account"}
                and all(type(n) is int and n > 0 for n in limits.values()),
                "BAD_EXECUTION", "invalid wave admission or capacity")
        capacity(tracks, limits)
        other = "claude" if driver == "codex" else "codex"
        require(all(t["coder"].split("/")[0] != other for t in tracks),
                "POOL_DENIED", "reserve the other harness for the independent audit")
        contract = state.receipt["execution"]
        require(git(self.root, "merge-base", contract["base"], state.start).decode().strip() == contract["base"],
                "BAD_EXECUTION", "invalid execution merge base")
        row = dict(self.m.unit, format="milestone-wave/2", audit=audit, wave=number, head=rev, driver=driver,
                   branch=state.receipt["branch"], checkpoint_sha256=state.checkpoint,
                   approval_sha256=state.approval, previous=self.previous, limits=limits,
                   inputs=self.inputs(state, number, rev))
        return dict(row, assignments={t["id"]: dict(track=t, sha256=sha([row, t])) for t in tracks})

    def project_checks(self, base, candidate, run):
        """Run installed checks on raw Git blobs in a disposable index. Never follow a script override."""
        cfg = self.settings(base, CONFIG[2])
        directory = cfg.get("docs_dir", "docs/components")
        catalog, rules = directory + "/COMPONENTS.md", directory + "/rules.json"
        configured = self.settings(base, CONFIG[0]).get("components_catalog", catalog)
        selected = cfg.get("require_search") or any(self.db.tree(rev, path)
                                                   for rev in (base, candidate) for path in (catalog, configured))
        has_rules = bool(self.db.tree(base, rules))
        if not selected and not has_rules:
            return []
        checks = ["components"] if selected else []
        if has_rules:
            checks.append("rules")
        if not run:
            return checks
        self.helper("components/scripts/components_index.py")
        options = self.settings(base, CONFIG[3])
        require(not set(options) - {"gnd_command"} and options.get("gnd_command", "gnd") == "gnd",
                "PROJECT_CHECK", "cannot execute project command overrides in a candidate check")
        for path in (directory, cfg.get("package_dir", "src"), *cfg.get("extra_source_dirs", [])):
            safe(self.root, path)
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp).resolve()
            fmt = "sha1" if len(base) == 40 else "sha256"
            git(tree, "init", "-q", "--template=", "--object-format=" + fmt)
            objects = git(self.root, "rev-parse", "--path-format=absolute", "--git-path", "objects")
            (tree / ".git/objects/info/alternates").write_bytes(objects)
            (tree / ".git/HEAD").write_text(candidate + "\n")
            git(tree, "read-tree", candidate)
            self.helper_tests["materialize"](self.root, candidate, tree)
            commands = []
            if selected:
                commands.append(("components_index.py", "--no-cache", "changed", "--base", base))
            if has_rules:
                commands.append(("rules_check.py", "check", "--base", base, "--require"))
            for script, *args in commands:
                path = safe(self.tool.PLUGIN, "skills/components/scripts/" + script)
                require(path.is_file(), "MISSING_HELPER", f"missing {script}")
                result = subprocess.run([sys.executable, "-I", "-B", path, "--root", tree, *args],
                                        cwd=tree, env=dict(os.environ, XDG_CACHE_HOME=tmp, GIT_NO_REPLACE_OBJECTS="1"),
                                        capture_output=True, timeout=120)
                require(result.returncode == 0, "PROJECT_CHECK", f"{script} exited {result.returncode} on {candidate}")
        return checks

    def changed(self, base, candidate):
        records = git(self.root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--text",
                      "--ignore-submodules=none", "--numstat", "-z", base, candidate, "--")
        counts = {}
        for record in filter(None, records.split(b"\0")):
            count, _, path = record.split(b"\t", 2)
            require(count.isdigit(), "SCOPE", "binary changes have no line budget")
            counts[path.decode()] = int(count)
        return counts

    def inspect(self, base, candidate, key, rows, run):
        require(isinstance(candidate, str) and re.fullmatch(self.candidate, candidate)
                and git(self.root, "rev-parse", "--verify", candidate + "^{commit}").decode().strip() == candidate
                and self.db.parent(candidate, "BAD_CANDIDATE") == base,
                "BAD_CANDIDATE", "retain single-commit candidates directly on the committed admission")
        if key != "combined":
            message = git(self.root, "show", "-s", "--format=%B", candidate).decode().splitlines()
            require([s for s in message if s.startswith("dvt-track ")] == ["dvt-track " + rows[0]["sha256"]],
                    "BAD_CANDIDATE", f"wrong assignment for {key}")
        counts = self.changed(base, candidate)
        added = sum(counts.values())
        paths = {path for a in rows for path in a["track"]["paths"]}
        budget = sum(a["track"]["max_added"] for a in rows)
        problems = self.helper("codex_gate.py")["scope_violations"](counts, added, paths, budget, literal=True)
        require(counts and not problems, "SCOPE", ", ".join(problems) or "empty candidate")
        files, inventory = {}, []
        for path in sorted(counts):
            self.db.tree(base, path)
            entry = self.db.tree(candidate, path)
            files[path] = b" ".join(entry).decode() if entry else None
            definitions = {"<module>" if path.endswith(".py") else "<file>": [1]}
            if entry:
                raw = self.db.historical(candidate, path, "BAD_CANDIDATE")
                require(b"\0" not in raw, "SCOPE", "binary changes have no line budget")
                if path.endswith(".py"):
                    try:
                        definitions.update(self.tool.audit_definitions(raw))
                    except (SyntaxError, ValueError) as exc:
                        raise Refusal("BAD_CANDIDATE", f"cannot inventory {path}") from exc
            for symbol, lines in definitions.items():
                for line in lines:
                    unit = dict(track=key, candidate=candidate, path=path, symbol=symbol, line=line)
                    inventory.append(dict(unit, id=sha(unit)[:24]))
        return dict(files=files, added=added, checks=self.project_checks(base, candidate, run)), inventory

    def packet(self, admitted, base, tracks, candidate, adopt, run):
        assignments = admitted["assignments"]
        require(isinstance(tracks, dict) and tracks.keys() == assignments.keys(),
                "BAD_CANDIDATE", "supply exactly one result per assignment")
        chosen = [key for key, row in assignments.items() if "trial_of" not in row["track"]]
        if adopt is not None:
            require(isinstance(adopt, str) and adopt in assignments and "trial_of" in assignments[adopt]["track"],
                    "BAD_CANDIDATE", "adopt only an explicitly selected trial")
            chosen.remove(assignments[adopt]["track"]["trial_of"])
            chosen.append(adopt)
        inventory, results, combined = [], {}, {}
        for key in sorted(assignments):
            results[key], items = self.inspect(base, tracks[key], key, [assignments[key]], run)
            inventory.extend(items)
            if key in chosen:
                combined.update(results[key]["files"])
        results["combined"], items = self.inspect(base, candidate, "combined", [assignments[k] for k in chosen], run)
        require(results["combined"]["files"] == combined, "BAD_CANDIDATE",
                "integration must contain exactly the chosen reviewed changes")
        # Every reviewed commit, including the unselected side of a trial, must
        # travel with the branch. Never embed raw source or commit data in a packet.
        retain = list(dict.fromkeys([tracks[name] for name in sorted(tracks)] + [candidate]))
        value = dict(self.m.unit, wave=admitted["wave"], admission_sha256=sha(admitted), base=base, retain=retain,
                     driver=admitted["driver"], candidate=candidate, tracks=tracks, adopt=adopt,
                     results=results, inventory=inventory + items)
        return dict(value, packet_sha256=sha(value))

    def review(self, rev, admitted, base, run):
        """Verify the installed dedup brief and independent answer over every candidate, including integration."""
        folder = self.stem + str(admitted["wave"])
        proof = {}
        code = "BAD_AUDIT"

        def read(name):
            path = f"{folder}/{name}"
            data = self.m.read(rev, path, code)
            proof[path] = digest(data)
            return data

        raw = read("packet.json")
        saved = document(raw, code)
        packet = self.packet(admitted, base, saved.get("tracks"), saved.get("candidate"), saved.get("adopt"), run)
        require(encode(saved) == encode(packet), code, "audit packet differs from the actual candidates")
        audit = admitted["audit"]
        brief = document(read("review/brief.json"), code)
        reviewer = "claude" if admitted["driver"] == "codex" else "codex"
        file = dict(path=folder + "/packet.json", sha256=digest(raw))
        # The brief was made on the admitted branch, never on a worker tip.
        tips = git(self.root, "rev-list", "--first-parent", base + ".." + rev).decode().splitlines()
        require(type(brief.get("version")) is int and brief["version"] == 1 and brief.get("subject") == "dedup"
                and brief.get("head") in [base, *tips]
                and brief.get("question") == audit["question"] and brief.get("files") == [file]
                and all(brief.get(k) == [] for k in ("claims", "deleted", "left_out", "notes"))
                and all(brief.get(k) is None for k in ("base", "base_commit", "pr"))
                and all(row["track"]["coder"].split("/")[0] != reviewer for row in admitted["assignments"].values()),
                code, "need the exact audit brief and an independent reviewer")
        rendered = read("review/BRIEF.md")
        require(audit["template"].format(question=audit["question"], **file).encode() == rendered,
                code, "wrong audit brief")
        if self.settings(base, CONFIG[4]).get("panel_policy") == "required":
            helper = self.helper("review_tool.py")
            home = self.root / folder / "review"
            binding = document(read("review/panel-round.json"), code)
            try:
                settings = helper["load_runtime_settings"](self.root)
                frozen = helper["panel_caller_packet"](self.root, home, brief, "full")
                gate = helper["read_panel_gate"](settings, frozen, binding["round_id"],
                                                admitted["driver"], binding["packet_sha256"])
                answer = gate["answer"].encode()
            except (helper["Stop"], KeyError, ValueError) as exc:
                raise Refusal(code, "need verified coordinator-backed review evidence") from exc
        else:
            run_data = document(read("review/run.json"), code)
            answer = read("review/review.md")
            require(run_data.get("reviewer") == reviewer and run_data.get("state") == "done"
                    and type(run_data.get("exit")) is int and run_data["exit"] == 0
                    and run_data.get("brief_sha256") == digest(rendered)
                    and run_data.get("review_sha256") == digest(answer), code, "missing or stale independent review")
        try:
            value = self.tool.audit_answer(answer.decode(), lambda text: document(text.encode(), code))
            rows = value["rows"]
            require(value["packet_sha256"] in (packet["packet_sha256"], digest(raw)) and isinstance(rows, list)
                    and len(rows) == len(packet["inventory"]), code, "wrong audit packet or coverage")
            verdicts = {row["id"]: row for row in rows}

            def judge(unit, row):
                require(row["verdict"] not in ("duplicate", "parallel path"), code, "unresolved duplicate or parallel path")
                self.tool.audit_verdict(self.tool.Planning(self.root), unit, unit, row, unit["id"], {}, [])

            for item in packet["inventory"]:
                row = verdicts[item["id"]]
                judge(item, row)
                if item["symbol"] == "<file>":
                    require(isinstance(row["definitions"], list), code, "list additional definitions")
                    for entry in row["definitions"]:
                        data = self.db.historical(item["candidate"], item["path"], code)
                        require(isinstance(entry["symbol"], str) and entry["symbol"].strip()
                                and type(entry["line"]) is int and 0 < entry["line"] <= len(data.splitlines()),
                                code, "invalid definition in audit")
                        judge(dict(item, line=entry["line"]), entry)
        except Refusal:
            raise
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            raise Refusal(code, "missing or invalid independent audit finding") from exc
        marker = f"wave-adopt {self.key} {admitted['wave']} {sha([packet, proof, digest(answer)])}"
        return packet, proof, marker

    def boundary(self, old, new, state=None):
        """Only supervisor evidence may intervene. A reverted product commit also needs admission."""
        if old is None:
            # Include the start commit itself. A checkpoint is not an authorization
            # for additional product changes in that commit or just before it.
            old = self.db.history(state.activation, self.m.approval)[-1]
        if old == new:
            return
        require(git(self.root, "merge-base", old, new).decode().strip() == old,
                "BAD_EXECUTION", "broken wave predecessor")
        prefix = self.m.unit["planning_dir"] + "/"
        # Inspect every intervening commit, including side histories whose
        # changes disappeared from a merge's first-parent diff.
        changed = git(self.root, "log", "--full-history", "--diff-merges=first-parent", "--no-renames",
                      "--name-only", "--format=", "-z", old + ".." + new, "--")
        moved = {os.fsdecode(p) for p in changed.split(b"\0") if p and not os.fsdecode(p).startswith(prefix)}
        if moved and state and "acceptance" in state.receipt:
            # The test writer works after start. The separate lock gate checks
            # these exact roots, both before admission and at completion.
            contract = state.receipt["acceptance"]
            roots = self.m.tests.paths(contract)
            moved = {p for p in moved if not self.helper_tests["covered"](p, roots)
                     or p in state.receipt["paths"]}
        if moved and state:
            approval = self.db.history(new, self.m.approval)[-1]
            prior = document(self.db.historical(old, self.m.approval, "BAD_EXECUTION"), "BAD_EXECUTION")
            offset = len(prior.get("execution", {}).get("waves", []))
            for group in state.receipt["execution"]["waves"][offset:]:
                for track in group:
                    for path in self.search(new, approval, track):
                        if (not self.db.tree(old, path) and len(self.db.history(new, path)) == 1
                                and self.db.tree(new, path)[0] == b"100644"):
                            moved.discard(path)
        require(not moved, "BAD_EXECUTION", "unadmitted changes between reviewed waves")

    def integration(self, rev, admitted, base, dec, run):
        """Verify the reviewed landing tree and its complete, portable Git ancestry."""
        parents = git(self.root, "rev-list", "--parents", "-1", rev).decode().split()[1:]
        require(parents, "BAD_CANDIDATE", "missing landing parent")
        before = parents[0]
        self.boundary(base, before)
        packet, proof, marker = self.review(before, admitted, base, run)
        decision = self.decision(before, dec, marker)
        require(parents[1:] == packet["retain"], "BAD_CANDIDATE",
                "use the decision tip as first parent and exactly the reviewed retain list as remaining parents")
        expected = packet["results"]["combined"]["files"]
        require(self.changed(before, rev).keys() == expected.keys()
                and all(self.db.tree(rev, p) == self.db.tree(packet["candidate"], p) for p in expected),
                "BAD_CANDIDATE", "land exactly the independently reviewed candidate in its own commit")
        self.artifacts.update(proof)
        return dict(self.m.unit, wave=admitted["wave"], head=rev, base=base, candidate=packet["candidate"],
                    tracks=packet["tracks"], admission_sha256=sha(admitted), packet_sha256=packet["packet_sha256"],
                    dec=dec, decision_sha256=decision, marker=marker, proof=proof)

    def note(self, rev, path):
        history = self.db.history(rev, path)
        if rev == self.db.head:
            raw = self.db.read(path, "BAD_EXECUTION", optional=True)
            require(bool(history) == bool(raw), "BAD_EXECUTION", f"missing wave receipt: {path}")
        if not history:
            return None
        require(len(history) == 1, "BAD_EXECUTION", "retain the original wave receipt")
        commit = history[0]
        parent = self.db.parent(commit, "BAD_EXECUTION")
        require(set(self.changed(parent, commit)) == {path} and not self.db.tree(parent, path),
                "BAD_EXECUTION", "commit each wave receipt separately")
        self.artifacts.add(path)
        data = self.m.read(rev, path, "BAD_EXECUTION")
        value = document(data, "BAD_EXECUTION")
        require(data == encode(value) and value.get("head") == parent, "BAD_EXECUTION", "wrong receipt parent")
        return commit, value

    def retain(self, landing, rev):
        for path in self.artifacts:
            require(self.db.tree(rev, path) == self.db.tree(landing, path) == self.db.tree(self.db.head, path)
                    and self.db.history(landing, path) == self.db.history(self.db.head, path)
                    and self.db.read(path) == self.m.read(rev, path, "BAD_EXECUTION"),
                    "BAD_EXECUTION", f"changed wave evidence: {path}")

    def frontier(self, state, rev, *, evidence=None, landing=None):
        """Reconstruct the accepted prefix from Git, never from a cursor or the developer's journal."""
        waves = state.receipt["execution"]["waves"]
        last, approval = None, None
        for number in range(1, len(waves) + 1):
            prefix = self.stem + str(number)
            start, end = prefix + "-start.json", prefix + "-accepted.json"
            admitted = self.note(rev, start)
            accepted = self.note(rev, end)
            if not admitted:
                require(not accepted, "BAD_EXECUTION", "missing predecessor admission")
                continue
            require(number == len(self.accepted) + 1 and not self.pending, "BAD_EXECUTION", "broken wave order")
            base, row = admitted
            original = self.m.state(row["head"])
            require("execution" in original.receipt and len(original.receipt["execution"]["waves"]) >= number,
                    "BAD_EXECUTION", "the active approval did not declare this wave")
            expected = self.admission(original, number, row["head"], row.get("driver"), row.get("limits"),
                                      row.get("audit"))
            require(encode(expected) == encode(row), "BAD_EXECUTION", "changed or foreign admission")
            self.boundary(last, row["head"], original)
            approval = original.approval
            for t in waves[number-1]:
                if "rehearsal" in t:
                    path = prefix + "-rehearsal.json"
                    approved = row["inputs"]["evidence"][t["id"]]["rehearsal"]
                    require(self.m.read(rev, path, "REHEARSAL") == self.m.read(row["head"], path, "REHEARSAL")
                            and self.decision(rev, t["rehearsal"]["dec"], approved["marker"]) == approved["authority"],
                            "REHEARSAL", "restore the exact rehearsal and its decision")
                    self.artifacts.add(path)
            if not accepted:
                require(approval == state.approval, "BAD_EXECUTION", "finish the admitted wave before amendment")
                self.pending = (row, base, original)
                continue
            last, receipt = accepted
            actual = self.integration(receipt["head"], row, base, receipt.get("dec"), False)
            at_landing = self.m.state(receipt["head"])
            require(encode(actual) == encode(receipt) and at_landing.approval == approval
                    and at_landing.status == "active" and self.lock(at_landing, receipt["head"]) == row["inputs"]["lock_sha256"],
                    "BAD_EXECUTION", "changed or foreign acceptance")
            for path, checksum in actual["proof"].items():
                require(digest(self.m.read(rev, path, "BAD_EXECUTION")) == checksum,
                        "BAD_EXECUTION", "changed audit evidence")
            require(self.decision(rev, actual["dec"], actual["marker"]) == actual["decision_sha256"],
                    "BAD_EXECUTION", "retain the reviewed adoption decision")
            if evidence is not None:
                require({start, end} <= evidence.keys(), "BAD_RECORD", "cite each wave admission and acceptance")
            self.accepted.append(actual["candidate"])
            self.previous = sha(actual)
        if last and not self.pending:
            self.boundary(last, rev, state)
            require(len(self.accepted) < len(waves) or state.keeps(approval), "BAD_EXECUTION",
                    "append an approved gap wave or explicitly clarify the unchanged execution scope")
            if rev == self.db.head:
                self.helper_tests["snapshot"](self.db, rev, set(state.receipt["paths"]), True)
        if self.pending:
            row, base, original = self.pending
            changes = self.changed(base, rev)
            product = {path for path in changes if not path.startswith(self.m.unit["planning_dir"] + "/")}
            if product:
                packet = document(self.m.read(rev, self.stem + str(row["wave"]) + "/packet.json",
                                              "BAD_EXECUTION"), "BAD_EXECUTION")
                candidate = packet.get("candidate")
                require(isinstance(candidate, str) and re.fullmatch(self.candidate, candidate)
                        and product == self.changed(base, candidate).keys()
                        and all(self.db.tree(rev, p) == self.db.tree(candidate, p) for p in product),
                        "BAD_CANDIDATE", "unreviewed changes on the phase branch")
            require(self.inputs(original, row["wave"], rev) == row["inputs"],
                    "BAD_EXECUTION", "active wave inputs changed")
        if evidence is not None:
            require(len(self.accepted) == len(waves) and state.keeps(approval),
                    "BAD_EXECUTION", "finish all waves under the latest approval")
            self.retain(landing, rev)
            if landing != rev:
                require(not self.changed(rev, landing), "BAD_EXECUTION", "squashed execution differs")
        return dict(accepted=self.accepted, pending=self.pending[0]["wave"] if self.pending else None)

    def reservations(self):
        common = git(self.root, "rev-parse", "--path-format=absolute", "--git-common-dir")
        path = safe(Path(os.fsdecode(common.rstrip(b"\n"))).resolve(), "dvt-milestone-waves.json")
        if not path.exists():
            return path, {}
        require(path.is_file() and path.stat().st_nlink == 1, "UNSAFE_PATH", "invalid wave reservations")
        raw = path.read_bytes()
        saved = document(raw, "BAD_EXECUTION")
        require(raw == encode(saved), "BAD_EXECUTION", "restore the original local reservations")
        for key, entry in saved.items():
            require(isinstance(entry, dict) and isinstance(entry.get("admission"), dict)
                    and entry.keys() in ({"admission"}, {"admission", "accepted", "path", "dec"},
                                         {"admission", "accepted", "path", "dec", "receipt"}),
                    "BAD_EXECUTION", "invalid local reservation")
            row = entry["admission"]
            unit = {field: row.get(field) for field in self.m.unit}
            require(key == sha([unit, row.get("wave")]) and isinstance(row.get("assignments"), dict)
                    and row["assignments"] and isinstance(row.get("branch"), str),
                    "BAD_EXECUTION", "wrong local wave identity")
            if "receipt" in entry:
                receipt = entry["receipt"]
                require(isinstance(receipt, dict) and sha(receipt) == entry["accepted"]
                        and receipt.get("admission_sha256") == sha(row) and receipt.get("dec") == entry["dec"]
                        and receipt.get("wave") == row["wave"] and all(receipt.get(k) == v for k, v in unit.items()),
                        "BAD_EXECUTION", "restore the original local acceptance and reservation")
        return path, saved

    def key_for(self, number):
        return sha([self.m.unit, number])

    def released(self, entry):
        """A missing branch alone never releases capacity or authorizes another dispatch."""
        if "accepted" not in entry:
            return False
        path, row = entry["path"], entry["admission"]
        safe(self.root, path)
        branch = "refs/heads/" + row["branch"]
        if self.db.tree(self.db.head, path):
            tip = self.db.head
        else:
            refs = git(self.root, "for-each-ref", "--format=%(refname)%09%(objectname)", "refs/heads/")
            tip = dict(line.split("\t") for line in refs.decode().splitlines()).get(branch)
        if not tip:
            # Only capacity accounting can use the local copy after deletion
            # and pruning. Replay and recovery still verify the actual history.
            return "receipt" in entry
        if not self.db.tree(tip, path):
            return False
        raw = self.db.historical(tip, path, "BAD_EXECUTION")
        return digest(raw) == entry["accepted"] and document(raw, "BAD_EXECUTION").get("admission_sha256") == sha(row)

    def occupied(self, reservations, number, wave, limits):
        others, owners = [], []
        for key, value in reservations.items():
            if key == self.key_for(number) or self.released(value):
                continue
            row = value["admission"]
            owners.append(f"{row['milestone']}/{row['phase']} wave {row['wave']} on {row['branch']}")
            others.extend(a["track"] for a in row["assignments"].values())
        common = Path(os.fsdecode(git(self.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()))
        book = roadmap_book(common)
        for path, pin in book["accepted"].items():
            if any(overlaps(p, path) for track in wave for p in track["paths"]):
                merged = git(self.root, "merge-base", self.db.head, pin["revision"]).decode().strip()
                entry = self.db.tree(self.db.head, path)
                actual = [word.decode() for word in entry] if entry else None
                target = safe(self.root, path)
                require(merged == pin["revision"] and actual == pin["entry"], "POOL_LIMIT",
                        "refresh the checkout to the accepted roadmap writer")
                if entry:
                    require(target.is_file() and target.stat().st_nlink == 1
                            and bool(target.stat().st_mode & stat.S_IXUSR) == (entry[0] == b"100755")
                            and target.read_bytes() == self.db.historical(self.db.head, path, "POOL_LIMIT"),
                            "POOL_LIMIT", "restore the accepted roadmap bytes")
                else:
                    require(not target.exists(), "POOL_LIMIT", "restore the accepted roadmap deletion")
        roadmap = book["owners"].values()
        combined = len(others) + len(roadmap) + len(wave)
        others = [dict(t, account=sha(t["account"])) for t in others]
        wave = [dict(t, account=sha(t["account"])) for t in wave]
        for owner in roadmap:
            require(owner["project"] == self.db.project and owner["slug"] != self.m.name
                    and owner["ref"] != "refs/heads/" + self.db.branch and owner["checkout_id"] != sha(str(self.root))
                    and combined <= owner["workers"], "POOL_LIMIT", "roadmap milestone or capacity reserved")
            others.append(dict(paths=owner["paths"], coder=owner["driver"], account=owner["account_id"]))
        detail = ". Restore and resume the reserved work on " + ", ".join(owners) if owners else ""
        require(not any(overlaps(a, b) for t in others for a in t["paths"] for entry in wave for b in entry["paths"]),
                "POOL_LIMIT", "a reserved wave already owns this path" + detail)
        capacity(others + wave, limits, detail)

    def publish(self, reservations, path, row):
        """Reserve under the common Git lock before returning a single dispatch to the supervisor."""
        target, _ = self.reservations()
        ignored = subprocess.run(["git", "check-ignore", "-q", "--", path], cwd=self.root, timeout=30)
        require(ignored.returncode == 1, "UNTRACKABLE", "wave receipts must be trackable")
        self.db.unchanged()
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            temp = Path(stream.name)
            stream.write(encode(reservations))
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.replace(temp, target)
        finally:
            temp.unlink(missing_ok=True)
        self.m.publish_note(path, row, True, ".wave-")

    def resume(self, state, driver):
        if not self.pending:
            return
        row, base, _ = self.pending
        number = row["wave"]
        require(driver == row["driver"], "BAD_EXECUTION", "resume with the admitted driver")
        _, reservations = self.reservations()
        require(encode(reservations.get(self.key_for(number), {}).get("admission")) == encode(row),
                "BAD_EXECUTION", "recover the original checkout and reservation before resuming")
        limits = self.pool(state, number)
        self.occupied(reservations, number, state.receipt["execution"]["waves"][number-1], limits)
        return dict(base=base, assignments=row["assignments"], dispatch=False, **limits)

    def perform(self, state, args, reroute):
        number, action, rev = args.wave, args.action, self.db.head
        contract = state.receipt["execution"]
        require(number == len(self.accepted) + 1 and 1 <= number <= len(contract["waves"]),
                "WAVE_ORDER", "use the first unaccepted wave")
        wave = contract["waves"][number-1]
        branch = "refs/heads/" + state.receipt["base_branch"]
        require(git(self.root, "merge-base", "--all", branch, state.start).decode().splitlines() == [contract["base"]],
                "BAD_EXECUTION", "wrong native merge base")
        self.helper_tests["snapshot"](self.db, rev, set(state.receipt["paths"]), True)
        prefix = self.stem + str(number)
        key = self.key_for(number)
        if action in ("wave-start", "wave-rehearse"):
            _, reservations = self.reservations()
            require(not self.pending and key not in reservations, "WAVE_ORDER", "already reserved, do not redispatch")
            limits = self.pool(state, number)
            self.occupied(reservations, number, wave, limits)
            if not self.accepted:
                self.boundary(None, rev, state)
            if action == "wave-rehearse":
                track = next((t for t in wave if "rehearsal" in t), None)
                require(track, "REHEARSAL", "no selected rehearsal")
                return self.rehearsal(state, rev, number, track, True)
            row = self.admission(state, number, rev, args.harness, limits, self.audit_contract())
            path = prefix + "-start.json"
            reservations[key] = dict(admission=row)
            reroute()
            require(self.pool(state, number) == limits, "STALE", "pool changed during admission")
            self.publish(reservations, path, row)
            return dict(path=path, dispatch=True, assignments=row["assignments"], **limits)
        if not self.pending and action == "wave-resume":
            # The reservation is durable before publication. Recover the exact bytes,
            # never a second dispatch, if interrupted between the two writes.
            _, reservations = self.reservations()
            require(key in reservations and "accepted" not in reservations[key],
                    "WAVE_ORDER", "no active reservation to resume")
            limits = self.pool(state, number)
            self.occupied(reservations, number, wave, limits)
            saved = reservations[key]["admission"]
            original = self.admission(state, number, rev, args.harness, saved.get("limits"), saved.get("audit"))
            require(encode(saved) == encode(original), "BAD_EXECUTION", "restore the original admission inputs")
            return dict(path=prefix + "-start.json", restore=encode(saved).decode(), dispatch=False)
        require(self.pending, "WAVE_ORDER", "no active reservation to resume")
        current = self.resume(state, args.harness)
        row, base, _ = self.pending
        _, reservations = self.reservations()
        saved = reservations[key]
        if "accepted" in saved:
            require(action == "wave-resume", "WAVE_ORDER", "recover the original acceptance via wave-resume")
            value = self.integration(rev, row, base, saved["dec"], False)
            require(sha(value) == saved["accepted"], "BAD_EXECUTION", "restore the exact accepted tip")
            return dict(path=prefix + "-accepted.json", restore=encode(value).decode(), dispatch=False)
        if action == "wave-resume":
            return current
        if action == "wave-audit":
            tracks = {}
            for pair in args.track:
                name, sep, commit = pair.partition("=")
                require(sep and name not in tracks, "BAD_CANDIDATE", "use one ID=COMMIT for each track")
                tracks[name] = commit
            packet = self.packet(row, base, tracks, args.candidate, args.adopt, True)
            return dict(folder=prefix, packet=packet, question=row["audit"]["question"])
        if action == "wave-review":
            _, _, marker = self.review(rev, row, base, True)
            return dict(marker=marker)
        value = self.integration(rev, row, base, args.dec, True)
        self.retain(rev, rev)
        require(value["decision_sha256"] == self.decision(rev, args.dec, value["marker"]),
                "NEEDS_DEC", "retain the exact decision")
        path = prefix + "-accepted.json"
        saved.update(accepted=sha(value), path=path, dec=args.dec, receipt=value)
        reroute()
        self.publish(reservations, path, value)
        return dict(path=path, candidate=value["candidate"], tracks=value["tracks"])
