"""Partition the default Linux CI collection after pytest applies its normal selectors."""

import json
from collections import Counter
from pathlib import Path

import pytest

SHARDS = 4
# The two Ubuntu runs averaged 0.21 and 0.27 seconds per item, including long cases.
TYPICAL_SECONDS = 0.2
TIMINGS = Path(__file__).with_name("ci_module_seconds.json")


def pytest_addoption(parser):
    parser.addoption("--ci-shard", type=int, choices=range(1, SHARDS + 1))


def module_shards(counts, slow_seconds):
    """Schedule heavier modules first and keep each module's fixtures on one runner."""
    loads = [0.0] * SHARDS
    assignments = {}
    weights = {path: TYPICAL_SECONDS * count + slow_seconds.get(path, 0)
               for path, count in counts.items()}
    for path in sorted(weights, key=lambda path: (-weights[path], path)):
        runner = min(range(SHARDS), key=loads.__getitem__)
        assignments[path] = runner + 1
        loads[runner] += weights[path]
    return assignments


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    shard = config.getoption("--ci-shard")
    if shard is None:
        return
    paths = [item.path.relative_to(config.rootpath).as_posix() for item in items]
    assignments = module_shards(Counter(paths), json.loads(TIMINGS.read_text()))
    selected, deselected = [], []
    for path, item in zip(paths, items, strict=True):
        if assignments[path] == shard:
            selected.append(item)
        else:
            deselected.append(item)
    items[:] = selected
    config.hook.pytest_deselected(items=deselected)
