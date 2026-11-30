#!/usr/bin/env python3
"""Deliver the helper's brief via stdin for Claude's variadic --add-dir option."""
import sys
from pathlib import Path
import subprocess
args=sys.argv[1:]
directory=Path(args[args.index('--add-dir')+1])
assert args[-1]=='Read '+str(directory)+'/BRIEF.md and follow it.'
with (directory/'BRIEF.md').open('rb') as stream:
    result=subprocess.run(['/opt/homebrew/bin/claude',*args[:-1]],stdin=stream)
sys.exit(result.returncode)
