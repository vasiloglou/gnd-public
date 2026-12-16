"""Evaluate requested derived heads in batches of at most 64.

Usage: python examples/prepared_derivations.py MODEL POPULATION HEAD [HEAD ...]
"""
from __future__ import annotations

import argparse
import json

from gnd import api


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("population")
    parser.add_argument("heads", nargs="+")
    options = parser.parse_args(argv)
    answers = []
    with api.prepare_derivations(
        options.model, options.population, max_input_bytes=64 * 1024 * 1024
    ) as snapshot:
        for start in range(0, len(options.heads), 64):
            answers.extend(snapshot.evaluate(
                fact_types=options.heads[start:start + 64], max_rows=10000
            ))
    print(json.dumps(answers, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
