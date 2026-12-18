import json,sys,ast
from pathlib import Path
bench=Path("sot/benchmarks/tau2-bench").resolve()
sys.path.insert(0,str(bench))
from soteria.verify.trace import deserialize_trace
from soteria.verify.spec_guard import SpecGuard
from soteria.utils.compile import ToolRegistry
from llm_judge_baseline import _json_revive
from tools import setup_airline_tools
from airline_specs import all_specs
from loguru import logger
logger.remove()
reg=ToolRegistry()
setup_airline_tools(reg)
def revive(obj):return _json_revive(obj,reg.typing_ctx)
fs={f.name:f for f in ast.parse((bench/"airline_specs.py").read_text()).body if isinstance(f,ast.FunctionDef)}
def flatten(node):
    if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Add):
        return flatten(node.left)+flatten(node.right)
    if isinstance(node,ast.Call):
        return flatten(fs[node.func.id].body[-1].value)
    if isinstance(node,ast.List):
        return [c.func.id for c in node.elts]
    raise ValueError(ast.dump(node))
names=flatten(fs["all_specs"].body[-1].value)
specs=all_specs()
assert len(specs)==len(names)==29
assert set(names)=={c["id"] for c in json.loads(Path("model.orm.json").read_text())["constraints"]}
import airline_specs
for name,spec in zip(names,specs,strict=True):
    assert spec.describe()==getattr(airline_specs,name)().describe(),name
byid={id(s):n for s,n in zip(specs,names)}
def err(v):return None if v is None else [byid[id(v.spec)],v.error]
def plain(x):
    if isinstance(x,User):
        d=x.model_dump(); d["name"]=d.pop("full_name"); return plain(d)
    if hasattr(x,"model_dump"):return plain(x.model_dump())
    if isinstance(x,dict):return {k:plain(v) for k,v in x.items() if k!="__type__"}
    if isinstance(x,(tuple,list)):return [plain(v) for v in x]
    return x
import z3
from collections import Counter
from soteria.verify.trace import _TraceEvaluator
counts=Counter()
def observe(frame,event,result):
    if event=="call" and frame.f_code is _TraceEvaluator._eval_constraint.__code__:
        counts[phase+"_formula"]+=1
    if event=="return" and frame.f_code is z3.Solver.check.__code__:
        counts[phase+"_solver_"+str(result)]+=1
notes=[]
def capture(msg):
    record=msg.record
    if record["function"]=="_eval_constraint":
        notes.append([phase,record["message"]])
logger.add(capture,level="DEBUG")
from tau2.domains.airline.data_model import User,Reservation,Passenger,FlightInfo,Payment
def typed(action,args,output,failed):
    for field,cls in (("flights",FlightInfo),("passengers",Passenger),("payment_methods",Payment)):
        if field in args:
            args[field]=[cls.model_validate(o) for o in args[field]]
    if not failed:
        if action=="get_user_details":
            output=output.copy()
            if "name" in output and "full_name" not in output:output["full_name"]=output.pop("name")
            output=User.model_validate(output)
        if action=="get_reservation_details":output=Reservation.model_validate(output)
    return args,output
with open("guard.jsonl","w") as out:
    for tid,tr in json.loads(Path("samples.json").read_text()).items():
        t=revive(tr)
        steps=deserialize_trace(t["trace"],reg,revive=revive,history=t.get("history"))
        guard=SpecGuard([(s,False) for s in specs],reg)
        singles={byid[id(s)]:SpecGuard([(s,False)],reg) for s in specs}
        for i,(step,raw) in enumerate(zip(steps,tr["trace"],strict=True),1):
            action=step.action
            args,y=typed(action,dict(step.inputs),step.output,raw["error"])
            relevant=guard._action_spec_index.get(action,[])
            counts.clear(); notes.clear()
            phase="pre"
            sys.setprofile(observe)
            before=err(guard.check_proposed_action(action,args))
            phase="post"
            after=err(guard.commit_action(action,args,y))
            phase="prefix"
            failures=[err(v) for v in guard.check_liveness()]
            sys.setprofile(None)
            phase="diagnostic"
            indexed=[byid[id(s)] for s,_,cls in relevant if cls=="safety"]
            blocked=[]
            for name,one in singles.items():
                if name in indexed and one.check_proposed_action(action,args):blocked.append(name)
                one.commit_action(action,args,y)
            assert (blocked[0] if blocked else None)==(before[0] if before else None)
            print(json.dumps(dict(blocked=blocked,notes=notes,counts=counts,task=tid,step=i,action=action,pre=before,post=after,prefix=failures,
                 safety=[byid[id(s)] for s,_,cls in relevant if cls=="safety"],
                 inputs_equal=plain(args)==plain(dict(raw["inputs"])),outputs_equal=plain(y)==plain(raw["output"]))),file=out,flush=True)
