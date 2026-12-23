"""Collect and verify revision-bound Python reachability evidence."""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)

import argparse
import ast
import base64
import hashlib
import importlib.util
import tomllib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

CONSOLE_WINDOW = "project-import-call-and-registered-shutdown-callbacks"

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from check import git
from reach_changes import classify_changes, paired_paths


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def safe(path):
    if not isinstance(path, str) or not path or Path(path).is_absolute() or ".." in Path(path).parts:
        raise ValueError(f"expected a repository-relative path: {path!r}")
    return Path(path)


def worker_path():
    for candidate in [HERE.parents[1] / "components/scripts/python_reach.py",
                      HERE.parent / "plugin/skills/components/scripts/python_reach.py",
                      HERE.parents[2] / "scripts/python_reach.py"]:
        if candidate.is_file() and candidate.with_suffix(".orm.json").is_file():
            return candidate
    raise ValueError("install the Python reachability worker and model beside the trusted tools")


def module_name(path, dirs):
    roots = [Path(d) for d in dirs if Path(path).is_relative_to(d)]
    if len(roots) != 1:
        raise ValueError(f"expected exactly one analysis source directory for {path}")
    parts = list(Path(path).relative_to(roots[0]).with_suffix("").parts)
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


class Snapshot:
    def __init__(self, repo, rev, dest, dirs, runtime_inputs):
        self.root, self.dirs = dest, dirs
        self._trees = {}
        dest.mkdir()
        files, modes, links = {}, {}, {}
        tree = git(repo, "rev-parse", "--verify", "--end-of-options", rev + "^{tree}").decode().strip()
        for entry in git(repo, "ls-tree", "-rz", tree).split(b"\0"):
            if entry:
                meta, name = entry.split(b"\t", 1)
                mode, _, oid = meta.split()
                if mode in (b"100644", b"100755"):
                    files[os.fsdecode(name)] = oid.decode()
                    modes[os.fsdecode(name)] = int(mode, 8) & 0o777
                elif mode == b"120000":
                    links[os.fsdecode(name)] = oid.decode()
        self.sources = {p:oid for p,oid in files.items() if p.endswith(".py")
                        and any(Path(p).is_relative_to(d) for d in dirs)}
        def runtime_path(p):
            return any(Path(p).is_relative_to(item) for item in runtime_inputs)
        selected = {p:oid for p,oid in files.items() if p in self.sources or runtime_path(p) or p == "pyproject.toml"}
        self.links = {p:os.fsdecode(git(repo,"cat-file","blob",oid)) for p,oid in links.items() if runtime_path(p)}
        self.binding = digest([{p:(oid,modes[p]) for p,oid in selected.items()}, self.links])
        data = git(repo, "cat-file", "--batch", data="".join(o + "\n" for o in selected.values()).encode())
        offset = 0
        for path, oid in selected.items():
            end = data.index(b"\n", offset)
            actual, kind, size = data[offset:end].split()
            if actual.decode() != oid or kind != b"blob":
                raise ValueError(f"missing Git blob: {path}")
            item = dest / safe(path)
            item.parent.mkdir(exist_ok=True, parents=True)
            offset = end + 1
            item.write_bytes(data[offset:offset + int(size)])
            item.chmod(modes[path])
            offset += int(size) + 1

    def runtime_copy(self, dest):
        shutil.copytree(self.root,dest)
        for path, link in self.links.items():
            item = dest / safe(path)
            target = (item.parent / link).resolve()
            if Path(link).is_absolute() or not target.is_relative_to(dest) or not target.is_file():
                raise ValueError(f"runtime input link needs a selected in-project file: {path}")
            item.parent.mkdir(parents=True,exist_ok=True)
            item.symlink_to(link)

    def tree(self, path):
        if path not in self._trees:
            self._trees[path] = ast.parse((self.root / safe(path)).read_bytes(), filename=path)
        return self._trees[path]

    def definition(self, entry):
        path = entry["path"]
        if path not in self.sources:
            return None
        if not entry["name"]:
            return self.sources[path]
        for n in self.tree(path).body:
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name == entry["name"]:
                return ast.dump(n)
        return None

    def resolve(self, entry):
        return self.definition(entry) is not None


def python_for_gnd():
    executable = shutil.which("gnd")
    if executable:
        python = Path(executable).resolve().with_name("python")
        if python.is_file():
            return str(python)
    return sys.executable


def execute(python, script, request, cwd, *flags):
    proc = subprocess.run([python, "-I", "-B", str(script), *flags], input=json.dumps(request),
                          text=True, capture_output=True, cwd=cwd, timeout=120)
    try:
        result = json.loads(proc.stdout)
    except ValueError:
        raise ValueError(f"{script.name} exited {proc.returncode}: {proc.stderr[-600:]}") from None
    if proc.returncode and result.get("status") != "incomplete":
        raise ValueError(f"{script.name} exited {proc.returncode}: {result}")
    return result


def query(worker, snap, entry, target):
    name = entry["name"]
    args = dict(root=str(snap.root), source_dir=snap.dirs, mode="reverse", profile="evidence",
                context=None, target=target, console=[], verify_proofs=True,
                script=[] if name else [entry["path"]],
                entry=[module_name(entry["path"], snap.dirs) + ":" + name] if name else [])
    result = execute(python_for_gnd(), worker, args, snap.root)
    if result["status"] == "complete":
        if "proofs" not in result:
            raise ValueError("trusted analyzer did not verify certificates")
        return dict(code="proved" if result["results"] else "unproved", rows=result["results"],
                    gaps=result["unproved"], proofs=result["proofs"])
    if result.get("failure_version") == 1 and result.get("code") in {"unsupported_target","context_limit","output_limit","ambiguous_definitions"}:
        return {k:result[k] for k in ("code", "reason", "failure_scope")}
    raise ValueError(f"analyzer refused {target}: {result.get('reason')}")


def readiness(worker, root):
    d = root / "control"
    d.mkdir()
    (d / "positive.py").write_text("def leaf(): return 1\ndef entry(): return leaf()\n")
    class Control:
        dirs = ["."]
    view = Control()
    view.root = d
    result = query(worker, view, {"path":"positive.py","name":"entry"}, "positive:leaf")
    if result["code"] != "proved" or not result["proofs"][0]["certificates"]:
        raise ValueError("positive engine control refused")


def changed_calls(row, snap, old):
    """Identify calls on added lines absent from the corresponding old function."""
    if row["kind"] != "growth":
        return []
    path = row["path"]
    lines = {a["line"] for a in row["anchors"]}
    tree = snap.tree(path)
    def calls(node):
        return [n for n in ast.walk(node) if isinstance(n, ast.Call)]
    former = set()
    if path in old.sources:
        def walk_defs(node, prefix):
            for child in ast.iter_child_nodes(node):
                nested = prefix
                if isinstance(child, (ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                    nested = ".".join(filter(None,(prefix,child.name)))
                    if nested == row["name"]:
                        former.update(ast.dump(n.func) for n in calls(child))
                walk_defs(child,nested)
        walk_defs(old.tree(path), "")
    imports = {}
    mod = module_name(path,snap.dirs)
    package = mod if Path(path).name == "__init__.py" else mod.rpartition(".")[0]
    def gather(node, prefix):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            prefix = ".".join(filter(None,(prefix,node.name)))
            if prefix != row["name"] and not row["name"].startswith(prefix + "."):
                return
        if isinstance(node,ast.ImportFrom):
            module = node.module or ""
            if node.level:
                module = importlib.util.resolve_name("." * node.level + module,package)
            for part in node.names:
                imports.setdefault(part.asname or part.name,set()).add(module + ":" + part.name)
        elif isinstance(node,ast.Import):
            for part in node.names:
                bound = part.asname or part.name.split(".")[0]
                imports.setdefault(bound,set()).add(part.name if part.asname else bound)
        for child in ast.iter_child_nodes(node):
            gather(child,prefix)
    gather(tree,"")
    modules = {module_name(p,snap.dirs) for p in snap.sources}
    out = []
    for n in calls(tree):
        if ast.dump(n.func) in former or not any(n.lineno <= line <= n.end_lineno for line in lines):
            continue
        label = ast.unparse(n.func)
        parts = label.split(".")
        bindings = imports.get(parts[0],set())
        target = "unresolved:" + label
        if not bindings and isinstance(n.func,ast.Name):
            target = mod + ":" + label
        elif len(bindings) == 1 and all(part.isidentifier() for part in parts):
            qualified = next(iter(bindings)).replace(":",".")
            expanded = ".".join([qualified,*parts[1:]])
            candidates = [m for m in modules if expanded.startswith(m + ".")]
            if candidates:
                module = max(candidates,key=len)
                target = module + ":" + expanded[len(module)+1:]
        out.append((target, [n.lineno,n.end_lineno,n.col_offset,n.end_col_offset]))
    return out


def run_case(snap, entry, case, row):
    if not isinstance(case, dict) or "expect" not in case:
        raise ValueError("supply a replay scenario with an expected public outcome")
    if not snap.resolve(entry):
        raise ValueError(f"unresolved behavioral entry {entry}")
    req = dict(entry=entry, case=case, dirs=snap.dirs, paths=[row["path"]], subject_path=row["path"],
               subject_name=row["name"], subject_module=module_name(row["path"],snap.dirs), module=module_name(entry["path"],snap.dirs))
    with tempfile.TemporaryDirectory() as temporary:
        runtime = Path(temporary).resolve() / "source"
        snap.runtime_copy(runtime)
        result = execute(sys.executable, HERE / "reach_probe.py", req, runtime)
    observed = result["observation"]
    if (not result["entered"] or digest(observed["value"]) != digest(case["expect"])
            or "stdout" in case and observed["stdout"] != case["stdout"]):
        raise ValueError("named entry, trace control or expected public outcome failed")
    return result


def load_worker(path):
    """Load the trusted source worker without importing GND."""
    spec = importlib.util.spec_from_file_location("trusted_reach", path)
    reach = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reach)
    return reach


def judge(req):
    from gnd import api
    worker = Path(req["worker"])
    reach = load_worker(worker)
    model = HERE / "reach_evidence.orm.json"
    data = req["facts"]
    pop = dict(format_version=2, instances={}, facts=data, population=dict(
        model_id="urn:dev-tools:evidence:1", model=model.name, source="tool-output", covers=list(data)))
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        p = d / "verified.json"
        p.write_text(json.dumps(pop))
        result = api.check_with_extensions(model,p,fact_types=["required","satisfied"],max_rows=10000)
        ext = {e["fact_type"]:e["rows"] for e in result["extensions"] if e["status"] == "complete"}
        if result.get("exit_code", 0) or set(ext) != {"required","satisfied"}:
            raise ValueError("policy extensions incomplete")
        if sorted(ext["required"], key=lambda x:x["id"]) != sorted(data["obligation"],key=lambda x:x["id"]):
            raise ValueError("policy obligation enumeration mismatch")
        targets = [reach.proof_target("satisfied",[r["id"],r["root"]]) for r in ext["satisfied"]]
        proofs = reach.certify(api, model,p,targets,d)
        missing = [r for r in ext["required"] if r not in ext["satisfied"]]
        why = None
        if missing:
            row = missing[0]
            q = d / "why.json"
            q.write_text(json.dumps({"version":1,"targets":[reach.proof_target("satisfied",[row["id"],row["root"]])]}))
            try:
                why = api.why_not(model,p,"satisfied",row_path=q)
            except ValueError as error:
                why = {"status":"unavailable","reason":str(error)}
        return dict(missing=missing, certificates=proofs, diagnostic=why)


def replacement_anchored(old, new, before, after):
    if not new.resolve(after):
        return False
    previous_paths = {dest:path for path,dest in paired_paths(old.sources,new.sources).items() if dest}
    previous = dict(after,path=previous_paths.get(after["path"],after["path"]))
    if old.definition(previous) != new.definition(after):
        return True
    def consoles(snap):
        config = snap.root / "pyproject.toml"
        return tomllib.loads(config.read_text()).get("project",{}).get("scripts",{}) if config.exists() else {}
    old_target = module_name(before["path"],old.dirs) + ":" + before["name"]
    new_target = module_name(after["path"],new.dirs) + ":" + after["name"]
    def matches(value,target):
        return isinstance(value,str) and value.partition("[")[0].replace(" ","") == target
    return any(matches(value,old_target) and matches(consoles(new).get(k),new_target) for k,value in consoles(old).items())


def verify(repo, base, head, policy, *, evidence=None, local_only=False, policy_base=None, transitions_only=False):
    if policy.get("version") != 1 or policy.get("runtime") is not True:
        raise ValueError("version 1 base policy must enable controlled runtime verification")
    roots, dirs = policy["roots"], policy["source_dirs"]
    if not isinstance(roots,dict) or not roots or not isinstance(dirs,list) or not dirs:
        raise ValueError("configure at least one logical root and source directory")
    dirs = [str(safe(d)) for d in dirs]
    allowed = {"version","roots","source_dirs","threshold","include","exclude","runtime","runtime_inputs"}
    if set(policy) - allowed:
        raise ValueError(f"unknown reachability settings: {sorted(set(policy)-allowed)}")
    if evidence is None:
        evidence = {"version":1,"rows":{}}
    if not isinstance(evidence,dict) or evidence.get("version") != 1 or not isinstance(evidence.get("rows"),dict):
        raise ValueError("expected version 1 evidence with keyed rows")
    for transition in evidence.get("transitions",{}).values():
        for stage in (transition,transition.get("phase_base",{})):
            if not isinstance(stage,dict) or ("retired" in stage and "replacement" in stage):
                raise ValueError("a root transition must select a single replacement or retirement")
    classifier = {k:policy[k] for k in ("include","exclude","threshold") if k in policy}
    if not isinstance(evidence.get("transitions",{}),dict) or any(not isinstance(t,dict) for t in evidence.get("transitions",{}).values()):
        raise ValueError("root transitions must be objects keyed by logical root")
    if any(not isinstance(item,dict) for item in evidence["rows"].values()):
        raise ValueError("evidence rows must be objects keyed by obligation ID")
    classifier.setdefault("include", dirs)
    subjects = [] if transitions_only else classify_changes(repo,base,head,policy=classifier,
                                                           declared_removals=evidence.get("removals",[]))
    if local_only:
        subjects = [r for r in subjects if r["side"] == "base"]
    worker = worker_path()
    bindings = [hashlib.sha256(p.read_bytes()).hexdigest() for p in
                (worker,worker.with_suffix(".orm.json"),HERE / "reach_evidence.orm.json",Path(__file__), HERE/"reach_probe.py")]
    facts = {k:[] for k in ("obligation","disposition","witness","fallback","bounded","observed","covered")}
    reports, errors, growth_seen = [], [], set()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp).resolve()
        readiness(worker,d)
        inputs = [str(safe(p)) for p in policy.get("runtime_inputs",[])]
        old = Snapshot(repo,base,d/"base",dirs,inputs)
        new = Snapshot(repo,head,d/"head",dirs,inputs)
        origin = Snapshot(repo,policy_base,d/"policy-base",dirs,inputs) if policy_base and policy_base != base else old
        scope_key = digest([policy,bindings,old.binding,new.binding])
        def relocate(entry, left, right):
            mapped = paired_paths(left.sources,right.sources).get(entry["path"])
            moved = dict(entry,path=mapped) if mapped else None
            return moved if moved and right.resolve(moved) else None
        history = None
        if old is not origin and any(relocate(entry,origin,old) != entry for entry in roots.values()):
            transitions = {}
            for logical, transition in evidence.get("transitions",{}).items():
                prior = transition.get("phase_base",{})
                transitions[logical] = {"replacement":prior} if "path" in prior else prior
            history = verify(repo,policy_base,base,policy,evidence=dict(version=1,rows=evidence["rows"],
                             transitions=transitions),transitions_only=True)
            if not history["ok"]:
                return history
        cache = {}
        def investigate(snap, entry, target):
            k = (snap.root,entry["path"],entry["name"],target)
            if k not in cache:
                cache[k] = query(worker,snap,entry,target)
            return cache[k]
        for logical, configured in sorted(roots.items()):
            if not origin.resolve(configured):
                raise ValueError(f"missing mandatory base root {logical}: {configured}")
            transition = evidence.get("transitions",{}).get(logical,{})
            base_entry = relocate(configured, origin, old) if old is not origin else configured
            previously_retired = False
            if base_entry is None:
                prior = transition["phase_base"]
                if "retired" in prior:
                    previously_retired = True
                    base_entry = prior["retired"]["control"]
                    transition = dict(transition,retired=prior["retired"])
                else:
                    base_entry = prior if "path" in prior else prior["replacement"]
            head_entry = None if previously_retired else relocate(base_entry,old,new)
            work = list(subjects)
            if not previously_retired and (head_entry is None or head_entry != base_entry):
                subject = {"kind":"root_transition","side":"base","path":base_entry["path"],
                           "name":base_entry["name"],"span":[1,1],"anchors":[]}
                work.append(subject)
                replacement = transition.get("replacement")
                if head_entry is None and replacement and replacement_anchored(old,new,base_entry,replacement):
                    head_entry = replacement
            for row in work:
                side = row["side"]
                snap = old if side == "base" else new
                entry = None if previously_retired else (base_entry if side == "base" else head_entry)
                mod = module_name(row["path"],dirs)
                target = mod + ":" + row["name"] if row["name"] else "file:" + row["path"]
                rels = [("subject",target,row["span"])]
                rels += [("dependency",t,span) for t,span in changed_calls(row,snap,old)]
                subject_key = digest(row)
                for relation, dest, span in rels:
                    key = digest([scope_key,logical,row,relation,dest,span,base_entry,head_entry])
                    fact = {"id":key,"root":logical}
                    facts["obligation"].append(fact)
                    info = dict(id=key,logical_root=logical,subject=row,relationship=relation,
                                target=dest,scope=scope_key,source_span=span,comparison=[base,head])
                    reports.append(info)
                    record = evidence["rows"].get(key,{})
                    if isinstance(record.get("disposition"),str) and record["disposition"].strip():
                        facts["disposition"].append(fact)
                    try:
                        if entry:
                            result = investigate(snap,entry,dest)
                        else:
                            if not transition.get("retired"):
                                raise ValueError("supply an explicit root replacement or retirement")
                            result = {"code":"retired_root"}
                        info["static"] = result
                        code = result["code"]
                        if code in ("unsupported_target","context_limit","output_limit"):
                            info["enclosing"] = investigate(snap,entry,mod+":<module>")
                        if code == "ambiguous_definitions" and side == "head":
                            prior = investigate(old,base_entry,module_name(base_entry["path"],dirs)+":<module>")
                            info["new_head_limitation"] = prior["code"] != code
                        route = {"proved":"witness","unproved":"fallback","unsupported_target":"bounded",
                                 "context_limit":"bounded","output_limit":"bounded","ambiguous_definitions":"bounded","retired_root":"bounded"}[code]
                        facts[route].append(fact)
                        if not record:
                            raise ValueError("supply a disposition and replay scenario")
                        if side == "base":
                            info["base"] = run_case(old,base_entry,record.get("base"),row)
                        case = record.get("head")
                        if head_entry:
                            run = run_case(new,head_entry,case,row)
                        else:
                            retirement = transition.get("retired",{})
                            control = retirement.get("control")
                            if not control or not retirement.get("reason") or new.resolve(configured if previously_retired else base_entry):
                                raise ValueError("retirement requires an absent old entry, reason and independent head control")
                            run = run_case(new,control,case,row)
                            expectation = retirement.get("expected")
                            observed = retired_outcome(new,configured if previously_retired else base_entry)
                            if observed == "present" or not expectation or expectation != observed:
                                raise ValueError(f"expected specific retirement outcome; observed {observed}")
                            info["retirement"] = observed
                        info["head"] = run
                        if side == "base":
                            points = info["base"]["hits"].get(row["path"], [])
                            info["base_span_observed"] = (any(a["line"] in points for a in row["anchors"])
                                if row["kind"] == "removed_lines" else any(span[0] <= n <= span[1] for n in points))
                        facts["observed"].append(fact)
                        if row["kind"] == "growth":
                            focus = record.get("focus")
                            if focus:
                                run = run_case(new,focus["entry"],focus["head"],row)
                                info["focus"] = run
                            reached = set(run["hits"].get(row["path"],[]))
                            exec_lines = {a["line"] for a in row["anchors"]}
                            if reached & exec_lines or literal_covers(new,row,record,run):
                                growth_seen.add(subject_key)
                        if row["kind"] != "growth":
                            facts["covered"].append(fact)
                    except (ValueError, TypeError, KeyError, OSError, subprocess.TimeoutExpired) as error:
                        errors.append({"id":key,"subject":row["path"],"reason":str(error)})
        for info in reports:
            if info["subject"]["kind"] == "growth":
                if digest(info["subject"]) in growth_seen:
                    facts["covered"].append({"id":info["id"],"root":info["logical_root"]})
                else:
                    errors.append({"id":info["id"],"reason":"head replay must hit a changed statement or verify changed metadata"})
        decision = execute(python_for_gnd(),Path(__file__),{"worker":str(worker),"facts":facts},d,"--judge")
        return dict(version=1,ok=not errors and not decision["missing"],obligations=(history["obligations"] if history else []) + reports,errors=errors,
                    missing=decision["missing"],policy_proofs=(history["policy_proofs"] if history else []) + decision["certificates"],diagnostic=decision["diagnostic"])


def retired_outcome(snap, entry):
    req = dict(module=module_name(entry["path"],snap.dirs), entry=entry, dirs=snap.dirs)
    with tempfile.TemporaryDirectory() as temp:
        runtime = Path(temp).resolve() / "source"
        snap.runtime_copy(runtime)
        return execute(sys.executable,HERE/"reach_probe.py",req,runtime,"--retired")["outcome"]


def literal_covers(snap,row,record,run):
    case = record.get("focus",{}).get("head",record.get("head",{}))
    hits = set(run["hits"].get(row["path"],[]))
    for node in ast.walk(snap.tree(row["path"])):
        if isinstance(node,ast.Constant) and isinstance(node.value,str):
            lines = {a["line"] for a in row["anchors"]}
            if lines and all(node.lineno <= n <= node.end_lineno for n in lines):
                owner_hit = any(a["span"][0] in hits for a in row["anchors"])
                if owner_hit and case.get("expect") == node.value:
                    return True
    expected = case.get("metadata",{})
    if "docstring" not in expected or run["observation"].get("docstring") != expected["docstring"]:
        return False
    for node in ast.walk(snap.tree(row["path"])):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.lineno == row["span"][0]:
            first = node.body[0]
            return (isinstance(first,ast.Expr) and isinstance(first.value,ast.Constant)
                    and all(first.lineno <= a["line"] <= first.end_lineno for a in row["anchors"]))
    return False


def observe_console(repo, *, trusted_base, revision, scenario):
    """Observe one explicitly authorized console invocation at a pinned revision."""
    from reach_gate import POLICY, blob, commit

    report = dict(version=1, status="incomplete", scope="main-process-main-thread",
                  trace_window=CONSOLE_WINDOW, targets=[])
    try:
        worker = load_worker(worker_path())
        case = worker.console_scenario(scenario)
        report["targets"] = [dict(target=target, observation="unknown") for target in case["targets"]]
        base, head = commit(repo, trusted_base), commit(repo, revision)
        policy_bytes = blob(repo, base, POLICY, required=True)
        policy = json.loads(policy_bytes)
        if not isinstance(policy, dict) or policy.get("version") != 1 or policy.get("runtime") is not True:
            raise ValueError("version 1 trusted base policy must enable runtime observation")
        dirs, roots = policy["source_dirs"], policy["roots"]
        inputs = policy.get("runtime_inputs", [])
        if (not isinstance(dirs, list) or not dirs or not isinstance(roots, dict)
                or not roots or not isinstance(inputs, list)):
            raise ValueError("trusted policy needs source directories, roots and a list of runtime inputs")
        dirs = [safe(directory) for directory in dirs]
        inputs = [safe(item) for item in inputs]
        console = case["console"]
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve()
            old = Snapshot(repo, base, directory / "base", dirs, ())
            selected = Snapshot(repo, head, directory / "revision", dirs, inputs)
            old_sources = worker.sources(old.root, dirs)
            new_sources = worker.sources(selected.root, dirs)
            old_entry = worker.console_definition(
                worker.Index(old_sources, dirs), worker.console_target(console, worker.console_entries(old.root)[1]))
            index = worker.Index(new_sources, dirs)
            entry = worker.console_definition(index, worker.console_target(console, worker.console_entries(selected.root)[1]))
            authorized = dict(path=old_entry["path"], name=old_entry["name"])
            if authorized not in roots.values() or (entry["target"], entry["path"]) != (
                    old_entry["target"], old_entry["path"]):
                raise ValueError("console entry must match the same configured root in both revisions")
            targets = [worker.console_definition(index, target) for target in case["targets"]]
            source_dirs = [str(path) for path in dirs]
            report.update(trusted_base=base, revision=head, policy_digest=hashlib.sha256(policy_bytes).hexdigest(),
                          snapshot=worker.snapshot(new_sources), runtime_snapshot=selected.binding,
                          scenario_digest=digest(case), source_dirs=source_dirs, console=console, argv=case["argv"])
            for row, identity in zip(report["targets"], targets):
                row.update(path=identity["path"], line=identity["line"])
            runtime = directory / "runtime"
            selected.runtime_copy(runtime)
            reply = directory / "observation.json"
            modules = {name: str(path) for name, (path, _) in index.modules.items()
                       if name.split(".", 1)[0] not in sys.stdlib_module_names}
            request = dict(entry=entry, targets=targets, dirs=source_dirs, console=console,
                           argv=case["argv"], modules=modules)
            result = subprocess.run(
                [sys.executable, "-I", "-B", str(HERE / "reach_probe.py"), "--console", str(reply)],
                input=json.dumps(request).encode(), capture_output=True,
                cwd=runtime, timeout=120,
            )
            if not reply.is_file() or result.returncode < 0:
                detail = result.stderr.decode("utf-8", errors="replace").strip().splitlines()
                reason = detail[-1] if detail else f"exit {result.returncode}"
                raise ValueError(f"console probe did not complete: {reason}")
            try:
                stdout = result.stdout.decode("utf-8")
            except UnicodeDecodeError:
                stdout = None
                report["stdout_base64"] = base64.b64encode(result.stdout).decode("ascii")
            observation = json.loads(reply.read_bytes())
            interpreter, entries = observation["interpreter"], observation["entered"]
            if (not isinstance(interpreter, dict) or set(interpreter) != {"implementation", "version", "executable"}
                    or not all(isinstance(value, str) for value in interpreter.values())
                    or not isinstance(entries, list) or any(item not in case["targets"] for item in entries)):
                raise ValueError("invalid console probe reply")
            report.update(status="complete", interpreter=interpreter, exit=result.returncode, stdout=stdout)
            for row in report["targets"]:
                row["observation"] = "entered" if row["target"] in entries else "unseen"
            matches = result.returncode == case["expect_exit"] and (
                "expect_stdout" not in case or stdout == case["expect_stdout"])
            report["outcome_matches"] = matches
            return report, 0 if matches else 1
    except (ValueError, TypeError, KeyError, OSError, SyntaxError, AttributeError, RecursionError,
            subprocess.TimeoutExpired) as error:
        report["reason"] = str(error)
        return report, 2


def console_cli(argv):
    """Run the opt-in observation command without changing the gate CLI."""
    parser = argparse.ArgumentParser(description=observe_console.__doc__)
    parser.add_argument("--trusted-base", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--scenario", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        case = json.loads(args.scenario.read_bytes())
    except (ValueError, OSError) as error:
        report, code = dict(version=1, status="incomplete", scope="main-process-main-thread",
                            trace_window=CONSOLE_WINDOW, reason=str(error), targets=[]), 2
    else:
        report, code = observe_console(Path.cwd(), trusted_base=args.trusted_base, revision=args.revision,
                                       scenario=case)
    print(json.dumps(report, sort_keys=True))
    return code


def joined_target_ids(report):
    """Return ordered definition identities without their lane-specific verdicts."""
    rows = report["targets"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("a joined report needs target identities")
    ids = [(row["target"], row["path"], row["line"]) for row in rows]
    if (any(not isinstance(name, str) or not name or not isinstance(path, str) or not path
            or type(line) is not int or line < 1 for name, path, line in ids)
            or len({name for name, _, _ in ids}) != len(ids)):
        raise ValueError("invalid or repeated target identity")
    return {name: (path, line) for name, path, line in ids}


JOIN_TEXT_KEYS = ("revision", "snapshot", "console", "scenario_digest")
JOIN_LIST_KEYS = ("source_dirs", "argv")
JOIN_KEYS = JOIN_TEXT_KEYS + JOIN_LIST_KEYS


def console_binding_available(report, key):
    value = report.get(key)
    if key in JOIN_TEXT_KEYS:
        return isinstance(value, str) and bool(value)
    return isinstance(value, list) and all(isinstance(part, str) for part in value)


def unbound_console_report(report):
    if report["status"] != "incomplete":
        return False
    if not all(console_binding_available(report, key) for key in JOIN_KEYS):
        return True
    try:
        joined_target_ids(report)
    except (ValueError, TypeError, KeyError):
        return True
    return False


def console_lane_details(observed, analyzed):
    return {
        "runtime": {key: observed[key] for key in ("status", "scope", "trace_window", "trusted_base", "policy_digest",
                                                    "runtime_snapshot", "interpreter", "exit", "stdout", "code",
                                                    "stdout_base64", "outcome_matches", "reason") if key in observed},
        "static": {key: analyzed[key] for key in ("status", "context", "metadata", "model", "extractor",
                                                  "failure_version", "failure_scope", "code", "reason",
                                                  "limit") if key in analyzed},
    }


def join_console(observed, analyzed):
    """Reconcile reports of the same pinned invocation without rerunning either lane."""
    if not all(isinstance(report, dict) and report.get("version") == 1
               and report.get("status") in {"complete", "incomplete"} for report in (observed, analyzed)):
        raise ValueError("expected version 1 console reports")
    if observed["status"] == "complete" and type(observed.get("outcome_matches")) is not bool:
        raise ValueError("complete runtime report must include a boolean outcome_matches")
    details = console_lane_details(observed, analyzed)
    unbound = [lane for lane, report in (("runtime", observed), ("static", analyzed))
               if unbound_console_report(report)]
    if unbound:
        for lane, source in (("runtime", observed), ("static", analyzed)):
            details[lane].update({key: source[key] for key in (*JOIN_KEYS, "targets", "results", "gaps")
                                  if key in source})
        reason = "invocation binding unavailable for " + " and ".join(unbound)
        return dict(version=1, status="incomplete", reason=reason, targets=[], **details), 2
    for key in JOIN_KEYS:
        if not console_binding_available(observed, key) or observed[key] != analyzed.get(key):
            raise ValueError(f"console reports differ or are missing the binding: {key}")
    if analyzed.get("query_mode") != "forward" or "target_filter" not in analyzed or analyzed["target_filter"] is not None:
        raise ValueError("the static report must cover the unfiltered forward scenario")
    if joined_target_ids(observed) != joined_target_ids(analyzed):
        raise ValueError("console reports differ in target identities")

    rows = []
    static_complete = analyzed["status"] == "complete"
    root = "console:" + observed["console"]
    for row in observed["targets"]:
        observation = row["observation"]
        permitted = {"entered", "unseen"} if observed["status"] == "complete" else {"unknown"}
        if observation not in permitted:
            raise ValueError("runtime verdict contradicts its report status")
        target = row["target"]
        evidence = []
        if static_complete:
            evidence = [result for result in analyzed["results"]
                        if result["root"] == root and result["target"] == target]
            relationships = {result["relationship"] for result in evidence}
            if "reachable" in relationships:
                status = "possible"
            elif "conditionally-retained" in relationships:
                status = "conditionally-retained"
            else:
                status = "unresolved" if analyzed["gaps"] else "no-modeled-path"
        else:
            status = "unknown"
        rows.append({**row, "static": status, "witnesses": evidence})

    complete = static_complete and observed["status"] == "complete"
    report = dict(version=1, status="complete" if complete else "incomplete", targets=rows, **details)
    report.update({key: observed[key] for key in JOIN_KEYS})
    return report, (2 if not complete else 1 if observed.get("outcome_matches") is False else 0)


def join_console_cli(argv):
    parser = argparse.ArgumentParser(description=join_console.__doc__)
    parser.add_argument("--observed", required=True, type=Path)
    parser.add_argument("--analyzed", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        report, code = join_console(json.loads(args.observed.read_bytes()), json.loads(args.analyzed.read_bytes()))
    except (OSError, ValueError, TypeError, KeyError) as error:
        report, code = dict(version=1, status="incomplete", reason=str(error), targets=[]), 2
    print(json.dumps(report, sort_keys=True))
    return code


if __name__ == "__main__":
    if sys.argv[1:2] == ["--join-console"]:
        sys.exit(join_console_cli(sys.argv[2:]))
    elif sys.argv[1:2] == ["--observe-console"]:
        sys.exit(console_cli(sys.argv[2:]))
    elif sys.argv[1:] == ["--gate-input"]:
        try:
            request = json.load(sys.stdin)
            request["repo"] = Path(request["repo"])
            print(json.dumps(verify(**request)))
        except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired) as exc:
            sys.exit(f"evidence input refused: {exc}")
    elif sys.argv[1:] == ["--judge"]:
        print(json.dumps(judge(json.load(sys.stdin))))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("base")
        parser.add_argument("head")
        parser.add_argument("--policy",required=True,type=Path)
        parser.add_argument("--evidence",type=Path)
        args = parser.parse_args()
        try:
            out = verify(Path.cwd(),args.base,args.head,json.loads(args.policy.read_bytes()),
                         evidence=json.loads(args.evidence.read_bytes()) if args.evidence else None)
            print(json.dumps(out,sort_keys=True))
            sys.exit(0 if out["ok"] else 1)
        except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired) as exc:
            parser.exit(2,f"reach evidence refused: {exc}\n")
