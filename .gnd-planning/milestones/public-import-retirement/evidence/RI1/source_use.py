"""Run inside the archived audit tree to count source and test use separately."""

import json
import runpy
from collections import Counter
from pathlib import Path

audit = runpy.run_path(".gnd-planning/milestones/refactoring-followups/evidence/F7/audit.py")
names = [old for old, *_ in audit["inventory"]()]
uses, _ = audit["usage"](set(names))
counts = Counter()
for name in names:
    paths = [Path(path) for path in uses[name]]
    source = any(path.is_relative_to("src/gnd") for path in paths)
    tests = any(path.is_relative_to("tests") for path in paths)
    category = {
        (True, True): "both",
        (True, False): "source_only",
        (False, True): "tests_only",
        (False, False): "neither",
    }
    counts[category[source, tests]] += 1
print(json.dumps(counts, indent=2))
