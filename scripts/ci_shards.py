"""Partition the default Linux CI collection after pytest applies its normal selectors."""

import argparse
import json
import math
import os
import platform
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import pytest

SHARDS = 4
# The two Ubuntu runs averaged 0.21 and 0.27 seconds per item, including long cases.
TYPICAL_SECONDS = 0.2
TIMINGS = Path(__file__).with_name("ci_module_seconds.json")
# Full unsharded captures repeat long node IDs in collection, selection and three phases.
MAX_BYTES = 128 * 1024 * 1024
# Print module counts only. Parametrized node IDs can span megabytes in CI logs.
DEFAULT_COLLECTION_ARGS = ("-p", "scripts.ci_shards", "--collect-only", "-qq")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _seconds(value):
    try:
        valid = type(value) in (int, float) and math.isfinite(value) and value >= 0
    except OverflowError:
        valid = False
    _require(valid, "duration must be finite and nonnegative")
    return value


def _object(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def read_json(path):
    """Read one bounded JSON object; reject duplicate keys and nonfinite constants."""
    with Path(path).open("rb") as stream:
        payload = stream.read(MAX_BYTES + 1)
    _require(len(payload) <= MAX_BYTES, "JSON exceeds size limit")
    try:
        result = json.loads(payload, object_pairs_hook=_object,
                            parse_constant=lambda value: _require(False, "nonfinite JSON"))
    except (RecursionError, UnicodeError, ValueError) as error:
        raise ValueError("invalid JSON document") from error
    _require(isinstance(result, dict), "expected a JSON object")
    return result


def _atomic_json(path, data):
    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).encode() + b"\n"
    _require(len(payload) <= MAX_BYTES, "JSON exceeds size limit")
    path = Path(path)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _groups(selection):
    _require(isinstance(selection, list), "selection must be a list")
    groups, owners = defaultdict(list), {}
    for row in selection:
        _require(isinstance(row, list) and len(row) == 2
                 and all(isinstance(value, str) and value for value in row),
                 "invalid node/module pair")
        node, module = row
        _require(owners.setdefault(node, module) == module, "node has conflicting modules")
        groups[module].append(node)
    return groups


def _identity(data):
    _require(isinstance(data, dict) and type(data.get("version")) is int
             and data["version"] == 1, "unsupported timing format")
    _require(all(isinstance(data.get(key), str) and data[key]
                 for key in ("revision", "run", "profile")), "missing run identity")


def _validate_timings(timings):
    _require(isinstance(timings, dict), "timings must be an object")
    if "version" not in timings:
        for path, seconds in timings.items():
            _require(isinstance(path, str) and path, "invalid module")
            _seconds(seconds)
        return False
    _identity(timings)
    _require(set(timings) == {"version", "revision", "run", "profile", "modules"}
             and isinstance(timings["modules"], dict), "invalid module timings")
    owners = {}
    for path, entry in timings["modules"].items():
        _require(isinstance(path, str) and path and isinstance(entry, dict)
                 and set(entry) == {"nodes", "seconds"}, "invalid module timing")
        _require(isinstance(entry["nodes"], list) and entry["nodes"]
                 and all(isinstance(node, str) and node for node in entry["nodes"]),
                 "invalid module membership")
        for node in entry["nodes"]:
            _require(owners.setdefault(node, path) == path, "node has conflicting modules")
        _seconds(entry["seconds"])
    return True


def module_weights(counts, timings, selection=None):
    """Legacy costs stay additive; complete costs replace estimates only on exact membership."""
    _require(isinstance(counts, dict)
             and all(isinstance(path, str) and path and type(count) is int and count > 0
                     for path, count in counts.items()), "invalid module counts")
    complete = _validate_timings(timings)
    groups = _groups(selection) if selection is not None else {}
    if selection is not None:
        _require({path: len(nodes) for path, nodes in groups.items()} == dict(counts),
                 "selection/count mismatch")
    weights = {}
    for path, count in counts.items():
        weight = TYPICAL_SECONDS * _seconds(count)
        if not complete:
            weight += timings.get(path, 0)
        else:
            entry = timings["modules"].get(path)
            if entry is not None and Counter(entry["nodes"]) == Counter(groups.get(path, [])):
                weight = entry["seconds"]
        weights[path] = _seconds(weight)
    return weights


def pytest_addoption(parser):
    parser.addoption("--ci-shard", type=int, choices=range(1, SHARDS + 1))


def module_shards(counts, slow_seconds, selection=None):
    """Schedule heavier modules first and keep each module's fixtures on one runner."""
    loads = [0.0] * SHARDS
    assignments = {}
    weights = module_weights(counts, slow_seconds, selection)
    for path in sorted(weights, key=lambda path: (-weights[path], path)):
        runner = min(range(SHARDS), key=loads.__getitem__)
        assignments[path] = runner + 1
        loads[runner] = _seconds(loads[runner] + weights[path])
    return assignments


def pytest_configure(config):
    path = os.environ.get("GND_CI_CAPTURE")
    if path:
        identity = {key: os.environ.get(f"GND_CI_{key.upper()}", "")
                    for key in ("revision", "run")}
        if not all(identity.values()):
            raise pytest.UsageError("GND_CI_CAPTURE needs GND_CI_REVISION and GND_CI_RUN")
        capture = _Capture(config, path, identity)
        config._ci_capture = capture
        config.pluginmanager.register(capture)


class _Capture:
    def __init__(self, config, path, identity):
        self.path = path
        self.index = -1
        self.data = dict(version=1, **identity,
                         profile=f"{platform.system()}-{platform.machine()}-{platform.python_version()}",
                         shard=config.getoption("--ci-shard"),
                         collection_only=config.option.collectonly, exitstatus=None,
                         collection=[], selected=[], phases=[])
        # Only the fixed invocation at the repository root establishes the default.
        self.data["default_collection"] = (
            tuple(config.invocation_params.args) == DEFAULT_COLLECTION_ARGS
            and config.invocation_params.dir == config.rootpath == Path(__file__).resolve().parents[1]
            and not os.environ.get("PYTEST_ADDOPTS"))

    def pytest_collection_finish(self, session):
        self.data["selected"] = [
            [item.nodeid, item.path.relative_to(session.config.rootpath).as_posix()]
            for item in session.items]

    def pytest_runtest_logstart(self, nodeid, location):
        self.index += 1

    def pytest_runtest_logreport(self, report):
        self.data["phases"].append({"index": self.index, "nodeid": report.nodeid,
                                        "when": report.when, "outcome": report.outcome,
                                        "xfail": getattr(report, "wasxfail", None),
                                        "duration": report.duration})

    def pytest_sessionfinish(self, session, exitstatus):
        self.data["exitstatus"] = int(exitstatus)
        _atomic_json(self.path, self.data)


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    shard = config.getoption("--ci-shard")
    capture = config.__dict__.get("_ci_capture")
    if shard is None and capture is None:
        return
    paths = [item.path.relative_to(config.rootpath).as_posix() for item in items]
    timings = read_json(TIMINGS) if shard is not None else {}
    selection = ([[item.nodeid, path] for path, item in zip(paths, items, strict=True)]
                 if capture is not None or "version" in timings else None)
    if capture is not None:
        capture.data["collection"] = selection
    if shard is None:
        return
    assignments = module_shards(Counter(paths), timings, selection)
    selected, deselected = [], []
    for path, item in zip(paths, items, strict=True):
        if assignments[path] == shard:
            selected.append(item)
        else:
            deselected.append(item)
    items[:] = selected
    config.hook.pytest_deselected(items=deselected)


def _capture_header(data):
    _identity(data)
    _require(set(data) - {"default_collection"} == {
        "version", "revision", "run", "profile", "shard",
        "collection_only", "exitstatus", "collection", "selected", "phases"},
        "invalid capture fields")
    _require(type(data.get("default_collection", False)) is bool,
             "invalid default collection marker")
    _require(data["shard"] is None or
             (type(data["shard"]) is int and 1 <= data["shard"] <= SHARDS), "invalid shard")
    _require(type(data["collection_only"]) is bool
             and type(data["exitstatus"]) is int
             and data["exitstatus"] in (0, 1, 5), "incomplete capture")
    _require(isinstance(data["phases"], list), "invalid phases")
    _groups(data["collection"])
    return _groups(data["selected"])


def summarize(reference, captures):
    """Validate collection, partition and applicable phases before producing any weights."""
    _capture_header(reference)
    _require(reference["collection_only"] and reference["shard"] is None
             and reference["exitstatus"] == 0 and not reference["phases"]
             and reference["selected"] == reference["collection"]
             and reference["collection"], "expected complete unsharded collection reference")
    _require(isinstance(captures, list) and len(captures) in (1, SHARDS),
             "provide one unsharded capture or all four shards")
    membership, owners, shards, runs = Counter(), {}, [], set()
    for capture in captures:
        groups = _capture_header(capture)
        _require(not capture["collection_only"]
                 and all(capture[key] == reference[key] for key in ("revision", "profile"))
                 and capture["collection"] == reference["collection"], "capture identity mismatch")
        _require(capture["exitstatus"] != 5 or not capture["selected"], "unexecuted selection")
        shards.append(capture["shard"])
        runs.add(capture["run"])
        for module in groups:
            _require(module not in owners, "module split or repeated across shards")
            owners[module] = capture["shard"]
        _require(capture["selected"] == [row for row in reference["collection"] if row[1] in groups],
                 "membership order or multiplicity mismatch")
        membership.update(map(tuple, capture["selected"]))
    _require((shards == [None] or (len(shards) == SHARDS
                                  and set(shards) == set(range(1, SHARDS + 1))))
             and len(runs) == 1, "captures must be from one complete run")
    _require(membership == Counter(map(tuple, reference["collection"])), "incomplete partition")
    durations, outcomes = defaultdict(list), Counter()
    for capture in captures:
        phases = defaultdict(list)
        for row in capture["phases"]:
            _require(isinstance(row, dict)
                     and set(row) == {"index", "nodeid", "when", "outcome", "xfail", "duration"},
                     "invalid phase row")
            index = row["index"]
            _require(type(index) is int and 0 <= index < len(capture["selected"]),
                     "unexpected phase membership")
            _require(row["nodeid"] == capture["selected"][index][0]
                     and row["when"] in ("setup", "call", "teardown")
                     and row["outcome"] in ("passed", "failed", "skipped")
                     and (row["xfail"] is None or isinstance(row["xfail"], str)),
                     "invalid phase outcome")
            _seconds(row["duration"])
            phases[index].append(row)
        occurrences = Counter()
        for index, (node, module) in enumerate(capture["selected"]):
            rows = phases[index]
            expected = ["setup", "call", "teardown"] if (
                rows and rows[0]["outcome"] == "passed") else ["setup", "teardown"]
            _require([row["when"] for row in rows] == expected, "missing or repeated phase")
            occurrences[node] += 1
            for row in rows:
                durations[module].append(row["duration"])
                outcomes[node, occurrences[node], row["when"], row["outcome"], row["xfail"]] += 1
    try:
        modules = {path: {"nodes": sorted(nodes), "seconds": _seconds(math.fsum(durations[path]))}
                   for path, nodes in _groups(reference["collection"]).items()}
    except OverflowError as error:
        raise ValueError("module duration overflow") from error
    return {"version": 1, "revision": reference["revision"], "run": next(iter(runs)),
                "profile": reference["profile"], "modules": modules}, outcomes


def _successful(captures):
    _require(all((capture["exitstatus"] == 0
                  or (capture["exitstatus"] == 5 and not capture["selected"]))
                 and all(row["outcome"] != "failed" for row in capture["phases"])
                 for capture in captures), "failed runs cannot supply timing weights")


def refresh(reference, captures, destination):
    timings, _ = summarize(reference, captures)
    _require(reference.get("default_collection") is True,
             "refresh requires the captured default collection")
    _successful(captures)
    _atomic_json(destination, timings)
    return timings


def schedule_loads(assignments, costs):
    """Score any assignment on the same external measured costs."""
    _require(isinstance(assignments, dict) and isinstance(costs, dict),
             "assignments and costs must be objects")
    _require(set(assignments) == set(costs), "assignment/cost mismatch")
    loads = [[] for _ in range(SHARDS)]
    for path, shard in assignments.items():
        _require(type(shard) is int and 1 <= shard <= SHARDS, "invalid shard")
        loads[shard - 1].append(_seconds(costs[path]))
    try:
        return [_seconds(math.fsum(values)) for values in loads]
    except OverflowError as error:
        raise ValueError("shard duration overflow") from error


def replay(reference, captures, baseline, candidate):
    measured, _ = summarize(reference, captures)
    _successful(captures)
    for name, timings in (("baseline", baseline), ("candidate", candidate)):
        complete = _validate_timings(timings)
        _require(complete or name == "baseline", "replay requires complete candidate timings")
        if complete:
            _require(all(timings[key] == measured[key] for key in ("revision", "profile"))
                     and timings["run"] != measured["run"],
                     "use an independent matching evaluation run")
            _require({path: Counter(entry["nodes"]) for path, entry in timings["modules"].items()}
                     == {path: Counter(entry["nodes"]) for path, entry in measured["modules"].items()},
                     "training/evaluation selection mismatch")
    counts = {path: len(entry["nodes"]) for path, entry in measured["modules"].items()}
    costs = {path: entry["seconds"] for path, entry in measured["modules"].items()}
    return {name: schedule_loads(module_shards(counts, timings, reference["collection"]), costs)
            for name, timings in (("baseline", baseline), ("candidate", candidate))}


def compare(reference, baseline, candidate, other_reference=None):
    """Require equality by node occurrence and phase, including skip/xfail/error outcomes."""
    other_reference = reference if other_reference is None else other_reference
    first, before = summarize(reference, baseline)
    second, after = summarize(other_reference, candidate)
    _require(first["run"] != second["run"], "compare requires distinct runs")
    _require(first["profile"] == second["profile"]
             and Counter(map(tuple, reference["collection"]))
             == Counter(map(tuple, other_reference["collection"])),
             "comparison profile or membership differs")
    _require(before == after, "node/phase outcomes differ")
    _require(any(capture["exitstatus"] == 1 for capture in baseline)
             == any(capture["exitstatus"] == 1 for capture in candidate),
             "session failure status differs")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("refresh", "replay", "compare"):
        sub = commands.add_parser(command)
        sub.add_argument("--collection", required=True)
        sub.add_argument("--captures", nargs="+", required=True)
        if command == "refresh":
            sub.add_argument("--output", required=True)
        elif command == "replay":
            sub.add_argument("--baseline", required=True)
            sub.add_argument("--candidate", required=True)
        else:
            sub.add_argument("--other", nargs="+", required=True)
            sub.add_argument("--other-collection")
    args = parser.parse_args()
    try:
        _require(len(args.captures) in (1, SHARDS), "expected one or four captures")
        if args.command == "compare":
            _require(len(args.other) in (1, SHARDS), "expected one or four comparison captures")
        reference = read_json(args.collection)
        captures = [read_json(path) for path in args.captures]
        if args.command == "refresh":
            result = {"modules": len(refresh(reference, captures, args.output)["modules"])}
        elif args.command == "replay":
            result = replay(reference, captures, read_json(args.baseline), read_json(args.candidate))
        else:
            result = {"outcomes_equal": compare(
                reference, captures, [read_json(path) for path in args.other],
                read_json(args.other_collection) if args.other_collection is not None else None)}
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
