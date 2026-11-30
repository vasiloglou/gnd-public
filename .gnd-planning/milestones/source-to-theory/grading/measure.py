"""Reproduce ST1 full-schema and population token counts with o200k_base."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import tiktoken

base = Path(__file__).resolve().parents[1] / "corpus"
encoding = tiktoken.get_encoding("o200k_base")
summaries = {}
for case, model, pop in [("a","model","population"), ("a","compact","compact-population"),
                         ("a","lifted","compact-population"), ("c","model","population"),
                         ("c","compact","population")]:
    reports = {}
    for view, args in [
        ("schema", ["model", model + ".yaml"]),
        ("rows", ["population", model + ".yaml", pop + ".yaml", "--format","jsonl"]),
    ]:
        output = subprocess.check_output([sys.argv[1], "verbalize", *args], cwd=base / case)
        reports[view] = {"sha256": hashlib.sha256(output).hexdigest(),
                         "tokens": len(encoding.encode_ordinary(output.decode()))}
    summaries[case + "/" + model] = reports
print(json.dumps(summaries, indent=2))
