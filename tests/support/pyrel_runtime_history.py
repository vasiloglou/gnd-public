"""Compare standalone exports to captures from before MA4 added composite refusal."""
import subprocess
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = "src/gnd/export/pyrel_runtime.py"
MA4 = "d36b3cb62439619ecaee4967f079f090104751a0"


@cache
def runtime_at(revision: str) -> str:
    return subprocess.check_output(["git", "show", f"{revision}:{RUNTIME}"], cwd=ROOT).decode("utf-8")


def before_composite_refusal(program: str) -> str:
    """Rewind only MA4's exact embedded runtime. All other output bytes stay under test."""
    runtime = runtime_at(MA4)
    assert program.count(runtime) == 1, "standalone program must embed the exact MA4 runtime once"
    return program.replace(runtime, runtime_at(f"{MA4}^"), 1)
