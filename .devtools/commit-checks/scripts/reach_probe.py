"""Execute one policy-approved Python scenario and collect file/line observations."""

import sys

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)

import atexit
from contextlib import redirect_stdout
import importlib
import inspect
import io
import json
from pathlib import Path
import runpy
import site
from _thread import get_ident


def run(request):
    root = Path.cwd().resolve()
    entry, case = request["entry"], request["case"]
    filename = str(root / entry["path"])
    tracked = {str(root / p) for p in request["paths"]} | {filename}
    hits = {p: set() for p in tracked}
    entered = False
    def trace(frame, event, arg):
        nonlocal entered
        code = frame.f_code
        if code.co_filename in tracked:
            owner = request["subject_name"]
            qualname = code.co_qualname.replace(".<locals>.", ".")
            if event == "line" and (not owner or qualname == owner or qualname.startswith(owner + ".")):
                hits[code.co_filename].add(frame.f_lineno)
            if code.co_filename == filename and event == "call" and code.co_qualname == (entry["name"] or "<module>"):
                entered = True
            return trace
        # Nested calls still reach the global tracer, even through an untracked frame.
        return None

    sys.path[:0] = [str(root / d) for d in request["dirs"]]
    output = io.StringIO()
    saved_argv = sys.argv
    sys.settrace(trace)
    try:
        with redirect_stdout(output):
            if entry["name"]:
                # CLI entry points read sys.argv and often terminate via SystemExit.
                # Ordinary function scenarios still use their Python call signature.
                cli = "argv" in case
                if cli:
                    argv = case["argv"]
                    if (not isinstance(argv, list) or not all(isinstance(a, str) for a in argv)
                            or "args" in case or "kwargs" in case):
                        raise ValueError("expected a string list for argv without args or kwargs")
                    sys.argv = [filename, *argv]
                fn = importlib.import_module(request["module"])
                for name in entry["name"].split("."):
                    fn = getattr(fn, name)
                try:
                    if inspect.iscoroutinefunction(fn):
                        import asyncio
                        value = asyncio.run(fn(*case.get("args", []), **case.get("kwargs", {})))
                    else:
                        value = fn(*case.get("args", []), **case.get("kwargs", {}))
                except SystemExit as exc:
                    if not cli:
                        raise
                    value = 0 if exc.code is None else exc.code
            else:
                sys.argv = [filename, *case.get("argv", [])]
                try:
                    runpy.run_path(filename, run_name="__main__")
                    value = 0
                except SystemExit as exc:
                    value = exc.code or 0
    finally:
        sys.settrace(None)
        sys.argv = saved_argv
    observation = {"value":value, "stdout":output.getvalue()}
    metadata = case.get("metadata")
    if metadata:
        module = sys.modules.get(request["subject_module"])
        if module is None or Path(module.__file__).resolve() != root / request["subject_path"]:
            raise ValueError("scenario must load the subject module to observe its metadata")
        value = module
        for part in request["subject_name"].split("."):
            value = getattr(value, part)
        observation["docstring"] = value.__doc__
    return {"observation":observation, "entered":entered,
            "hits":{str(Path(p).relative_to(root)):sorted(v) for p,v in hits.items()}}


def run_console(request, result_path):
    """Trace exact function entries through project shutdown callbacks."""
    root = Path.cwd().resolve()
    entry, targets = request["entry"], request["targets"]

    def key(row):
        return str(root / row["path"]), row["name"], row["first_line"]

    root_key = key(entry)
    tracked = {key(row): row["target"] for row in targets}
    modules = dict(request["modules"])
    modules.update((row["module"], row["path"]) for row in [entry, *targets])
    entered = set()
    root_entered = False
    trace_changed = False
    completed = False
    wrong_origins = set()
    thread = get_ident()

    def audit(event, _):
        nonlocal trace_changed
        if event == "sys.settrace" and get_ident() == thread:
            trace_changed = True

    def trace(frame, event, _):
        nonlocal root_entered
        if event == "call":
            code = frame.f_code
            identity = code.co_filename, code.co_qualname, code.co_firstlineno
            if identity == root_key:
                root_entered = True
            if identity in tracked:
                entered.add(tracked[identity])
            if code.co_name == "<module>":
                module_name = frame.f_globals.get("__name__")
                if module_name in modules and Path(code.co_filename).resolve() != root / modules[module_name]:
                    wrong_origins.add(module_name)
        return None

    def check_origins():
        for name, path in modules.items():
            module = sys.modules.get(name)
            origin = getattr(module, "__file__", None)
            if module is not None and (not isinstance(origin, str) or Path(origin).resolve() != root / path):
                wrong_origins.add(name)
        if wrong_origins:
            raise ValueError(f"console module resolved outside the pinned revision: {min(wrong_origins)}")

    def finish():
        if not completed:
            return
        check_origins()
        if trace_changed or sys.gettrace() is not trace or not root_entered:
            raise ValueError("console entry was not traced to completion")
        interpreter = dict(implementation=sys.implementation.name, version=sys.version, executable=sys.executable)
        result_path.write_text(json.dumps(dict(entered=sorted(entered), interpreter=interpreter)), encoding="utf-8")

    # Project callbacks registered during import or invocation run before this one.
    atexit.register(finish)
    installed = {Path(path).resolve() for path in site.getsitepackages()}
    at = next((i for i, path in enumerate(sys.path) if Path(path).resolve() in installed), len(sys.path))
    sys.path[at:at] = [str(root / directory) for directory in request["dirs"]]
    sys.argv = [request["console"], *request["argv"]]
    check_origins()
    sys.settrace(trace)
    sys.addaudithook(audit)
    module = importlib.import_module(entry["module"])
    check_origins()
    root_entered = False
    try:
        outcome = getattr(module, entry["name"])()
    except SystemExit as error:
        outcome = error.code
    completed = True
    return outcome


if __name__ == "__main__":
    request = json.load(sys.stdin)
    if sys.argv[1:2] == ["--console"]:
        sys.exit(run_console(request, Path(sys.argv[2])))
    elif sys.argv[1:] == ["--retired"]:
        entry = request["entry"]
        sys.path[:0] = [str(Path.cwd() / d) for d in request["dirs"]]
        if entry["name"]:
            try:
                module = importlib.import_module(request["module"])
            except ModuleNotFoundError as exc:
                if not (request["module"] == exc.name or request["module"].startswith(exc.name + ".")):
                    raise
                outcome = "missing module " + request["module"]
            else:
                outcome = "present" if hasattr(module,entry["name"]) else "missing callable " + entry["name"]
        else:
            outcome = "present" if Path(entry["path"]).exists() else "missing script " + entry["path"]
        print(json.dumps({"outcome":outcome}))
    else:
        print(json.dumps(run(request), allow_nan=False))
