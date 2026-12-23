"""Run cumulative PR and phase-local reachability evidence checks."""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0,str(HERE))
from check import git
from reach_changes import local_base

POLICY = ".devtools/reachability.json"
DEFAULT_EVIDENCE = ".devtools/reach-evidence.json"


def commit(repo, ref):
    return git(repo,"rev-parse","--verify","--end-of-options",ref+"^{commit}").decode().strip()


def merge_base(repo, left, right):
    bases = git(repo,"merge-base","--all",left,right).decode().split()
    if len(bases) != 1:
        raise ValueError("one merge base is required; reconcile target history and retry")
    return bases[0]


def blob(repo, rev, path, required=False):
    p = Path(path)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise ValueError(f"expected repository-relative artifact: {path}")
    rows = git(repo,"ls-tree","-z",rev,"--",":(literal)"+p.as_posix()).split(b"\0")
    if not rows[0]:
        if required:
            raise ValueError(f"missing required artifact {rev}:{path}")
        return None
    mode, kind, oid = rows[0].split(b"\t",1)[0].split()
    if kind != b"blob" or mode not in (b"100644",b"100755"):
        raise ValueError(f"expected a tracked regular file at {rev}:{path}")
    return git(repo,"cat-file","blob",oid.decode())


def phase_tip(repo, raw, additional_inputs=()):
    """Freeze staged source, policy, receipts and behavioral inputs."""
    staged_tree = git(repo,"write-tree").decode().strip()
    config = json.loads(raw or blob(repo,staged_tree,POLICY) or b"{}")
    inputs = [Path(p) for p in config.get("runtime_inputs",[])]
    inputs.extend(Path(p) for p in additional_inputs)
    controls = {POLICY,config.get("evidence_path",DEFAULT_EVIDENCE),"pyproject.toml"}
    dirty = git(repo,"diff","--name-only","-z") + git(repo,"ls-files","--others","--exclude-standard","-z")
    affected = sorted({os.fsdecode(n) for n in dirty.split(b"\0") if n and
                       (n.endswith(b".py") or os.fsdecode(n) in controls or
                        any(Path(os.fsdecode(n)).is_relative_to(item) for item in inputs))})
    if affected:
        raise ValueError("stage proposed evidence inputs: " + ", ".join(affected))
    parent = commit(repo,"HEAD")
    tree = git(repo,"write-tree").decode().strip()
    if tree == git(repo,"rev-parse",parent+"^{tree}").decode().strip():
        return parent
    env = dict(os.environ,GIT_AUTHOR_NAME="phase gate",GIT_COMMITTER_NAME="phase gate",
               GIT_AUTHOR_EMAIL="gate@invalid",GIT_COMMITTER_EMAIL="gate@invalid")
    return git(repo,"commit-tree",tree,"-p",parent,"-m","staged phase snapshot",env=env).decode().strip()


def pinned_locations(repo, revision):
    """Return the actual committed unit and worker used by the verifier."""
    config = tomllib.loads((blob(repo,revision,".devtools.toml") or b"").decode())
    units = [".devtools/commit-checks", "skills/commit-checks"]
    workers = ["skills/components/scripts/python_reach.py","scripts/python_reach.py"]
    for item in config.get("sync",[]):
        if Path(item["source"]) == Path("skills/commit-checks"):
            units.insert(0,item["dest"])
        if Path(item["source"]) == Path("skills/components/scripts/python_reach.py"):
            workers.insert(0,item["dest"])
    unit = next((u for u in units if blob(repo,revision,u+"/scripts/reach_evidence.py") is not None), None)
    if unit:
        workers.insert(0,unit+"/plugin/skills/components/scripts/python_reach.py")
    worker = next((p for p in workers if blob(repo,revision,p) is not None),None)
    return unit, worker


def pinned_verifier(repo, revision, temp):
    unit, worker = pinned_locations(repo, revision)
    if not unit:
        raise ValueError("enabled policy needs a trusted verifier committed at its base")
    if not worker:
        raise ValueError("install the reachability worker at the policy revision")
    folder = temp/"skills/commit-checks/scripts"
    folder.mkdir(parents=True)
    for name in ["check.py","reach_changes.py","reach_evidence.py","reach_probe.py","reach_evidence.orm.json"]:
        data = blob(repo,revision,unit+"/scripts/"+name,True)
        if (name == "reach_changes.py" and os.environ.get("DVT_REACH_PROPERTY_FIX") == "1"
                and hashlib.sha256(data).hexdigest() == "064fc5643c49a5b548e4374755903a227dea045486a9ce018c3c2b754b747503"):
            # The policy, worker and evidence reader still come from the original base.
            data = (HERE/name).read_bytes()
            if hashlib.sha256(data).hexdigest() != "dc8b93f32f1b79a7023ad20e072f6519e97f7858091ad879f76381d52d60905c":
                raise ValueError("unrecognized property classifier upgrade")
        if (name == "reach_probe.py" and os.environ.get("DVT_REACH_SELECTIVE_TRACE") == "1"
                and hashlib.sha256(data).hexdigest() in {
                    "02880bbafa56941e788f67c0b6409911c87431b4afbab20b2f9ad9773f697f0c",
                    "891dba99388419dd6670796715392ef29ecf20a59440e920312cbf072fb0e16a"}):
            data = (HERE/name).read_bytes()
            if hashlib.sha256(data).hexdigest() != "686f3cd791fffb403c28e5882c119eb18c7a73a13c8ea8df9341dc8b9acb3005":
                raise ValueError("unrecognized selective probe upgrade")
        (folder/name).write_bytes(data)
    analysis = temp/"skills/components/scripts"
    analysis.mkdir(parents=True)
    for ext in [".py",".orm.json"]:
        filename = str(Path(worker).with_suffix(ext))
        (analysis/Path(filename).name).write_bytes(blob(repo,revision,filename,True))
    return folder/"reach_evidence.py"


def compare(repo, program, base, head, policy, evidence, **options):
    payload = dict(repo=str(repo),base=base,head=head,policy=policy,evidence=evidence,**options)
    done = subprocess.run([sys.executable,"-I",str(program),"--gate-input"],input=json.dumps(payload),
                          text=True,capture_output=True)
    if done.returncode:
        raise ValueError(f"reachability verifier refused: {done.stderr.strip()}")
    return json.loads(done.stdout)


def anchor_ref(repo, path):
    relative = path.resolve().relative_to(repo.resolve()).as_posix()
    identity = hashlib.sha256(relative.encode()).hexdigest()
    return "refs/devtools/reach-start/" + identity


def checked_anchor(repo, path):
    ref = anchor_ref(repo,path)
    retained = subprocess.run(["git","-C",str(repo),"rev-parse","--verify","--quiet",ref],capture_output=True)
    if retained.returncode:
        raise ValueError(f"restore the original begin ref {ref} from the originating checkout")
    original = git(repo,"cat-file","blob",ref)
    if not path.is_file() or path.read_bytes() != original:
        raise ValueError("phase start differs from its recorded begin; restore the original anchor")
    return json.loads(original)


def run(repo, mode, target, head, state_path):
    target_sha = commit(repo,target)
    tip = commit(repo,head)
    base = merge_base(repo,target_sha,tip)
    raw = blob(repo,base,POLICY)
    proposed = blob(repo,tip,POLICY)
    if raw is None and proposed is None and mode != "begin" and not (mode=="phase" and (repo/POLICY).exists()):
        return {"status":"disabled","ok":True}
    if mode == "begin":
        state = {"version":1,"target":target,"target_sha":target_sha,"base":base,"start":tip}
        if state_path.is_file():
            recorded = checked_anchor(repo,state_path)
            if recorded["target"] != target:
                raise ValueError("phase already began against a different target")
            return recorded
        relative = state_path.resolve().relative_to(repo.resolve()).as_posix()
        if git(repo,"log","-1","--format=%H","HEAD","--",":(literal)"+relative):
            raise ValueError("this phase already has a recorded start; restore its original anchor and begin ref")
        state_path.parent.mkdir(parents=True,exist_ok=True)
        raw_state = json.dumps(state,sort_keys=True).encode()
        ref = anchor_ref(repo,state_path)
        stored = git(repo,"hash-object","-w","--stdin",data=raw_state).decode().strip()
        git(repo,"update-ref",ref,stored,"0"*len(stored))
        with state_path.open("xb") as f:
            f.write(raw_state)
        return state
    if mode == "phase":
        tip = phase_tip(repo, raw)
        proposed = blob(repo,tip,POLICY)
    if raw is None and proposed is None:
        return {"ok":True,"status":"disabled"}
    trial = raw is None
    cfg = json.loads(proposed if trial else raw)
    evidence_path = cfg.pop("evidence_path",DEFAULT_EVIDENCE)
    receipt = blob(repo,tip,evidence_path)
    evidence = json.loads(receipt) if receipt is not None else None
    result = dict(merge_base=base,head=tip,target=target_sha,policy_change=raw!=proposed,
                  status="adoption-trial" if trial else "enforced")
    with tempfile.TemporaryDirectory() as tmp:
        # New adopters exercise the proposed installation before the first enforced revision.
        program = pinned_verifier(repo,tip if trial else base,Path(tmp))
        cumulative = compare(repo,program,base,tip,cfg,evidence)
        result["cumulative"] = cumulative
        ok = cumulative["ok"]
        if mode == "phase" and trial and not state_path.is_file():
            result["local"] = {"status":"policy introduced during phase; no prior baseline"}
        elif mode == "phase":
            if not state_path.is_file():
                raise ValueError("missing phase start; restore the original anchor and begin ref from the originating checkout")
            state = checked_anchor(repo,state_path)
            if state["target"] != target or state["version"] != 1:
                raise ValueError("phase target differs from the start record")
            start = commit(repo,state["start"])
            if merge_base(repo,start,commit(repo,state["target_sha"])) != state["base"]:
                raise ValueError("phase start record has an inconsistent upstream base")
            local = local_base(repo,start,state["base"],base)
            result["phase_start"], result["local_base"] = start, local
            if local != base:
                local_evidence = dict(evidence, removals=evidence.get("local_removals",[])) if evidence else None
                result["local"] = compare(repo,program,local,tip,cfg,local_evidence,local_only=True,policy_base=base)
                ok = ok and result["local"]["ok"]
            else:
                result["local"] = {"ok":ok,"covered_by":"cumulative"}
        result.update(ok=True if trial else ok, evidence_ok=ok)
        if mode == "phase":
            result["head_tree"] = git(repo,"rev-parse",tip+"^{tree}").decode().strip()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["begin","phase","pr"])
    parser.add_argument("--repo",type=Path,default=Path.cwd())
    parser.add_argument("--target",required=True)
    parser.add_argument("--head",default="HEAD")
    parser.add_argument("--summary",action="store_true")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--state",type=Path)
    args = parser.parse_args()
    if args.mode != "pr" and args.state is None:
        parser.error("phase and begin need --state")
    try:
        repo = args.repo.resolve()
        result = run(repo,args.mode,args.target,args.head,repo/args.state if args.state else None)
        if args.output:
            if args.mode == "phase" and "head_tree" in result:
                ref = anchor_ref(repo,repo/args.state).replace("/reach-start/", "/reach-report/")
                git(repo,"update-ref",ref,result["head"])
                result["head_ref"] = ref
            args.output.parent.mkdir(parents=True,exist_ok=True)
            temporary = None
            try:
                with tempfile.NamedTemporaryFile("w",dir=args.output.parent,delete=False) as out:
                    temporary = Path(out.name)
                    json.dump(result,out,sort_keys=True)
                os.replace(temporary,args.output)
                temporary = None
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
        if args.summary and "cumulative" in result:
            for key in ("cumulative","local"):
                if key in result and "obligations" in result[key]:
                    report = result[key]
                    print(f"{result['status']} {key}: {len(report['obligations'])} obligations, {len(report['missing'])} missing")
                    for row in report["errors"]:
                        print(row["id"],row.get("subject",""),row["reason"])
        else:
            print(json.dumps(result,sort_keys=True))
        return 0 if result.get("ok",True) else 1
    except (ValueError,KeyError,OSError,TypeError,AttributeError) as err:
        print(f"reach gate refused: {err}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
