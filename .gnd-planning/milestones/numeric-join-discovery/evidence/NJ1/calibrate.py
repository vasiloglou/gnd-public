"""NJ1 cold A/A on macOS. Run from repo root with the project Python."""

import argparse
import ctypes
import errno
import hashlib
import json
import os
import platform
import signal
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

from fixtures import add_replay, fixture, replicas, seed_for
from frozen_runtime import identity, stage

HERE = Path(__file__).resolve().parent
WALL_NS = 30_000_000_000
RSS_LIMIT = 512 * 1024**2


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, data):
    with path.open("x") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def usage(lib, pid):
    """Read all live descendants through libproc. Disappearing PIDs are normal."""
    pending = [pid]
    seen = set()
    total = 0
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        task = ctypes.create_string_buffer(96)  # Darwin proc_taskinfo
        n = lib.proc_pidinfo(current, 4, 0, task, len(task))
        if n == 0 and ctypes.get_errno() == errno.ESRCH:
            continue
        if n != len(task):
            raise OSError(ctypes.get_errno(), "proc_pidinfo")
        total += int.from_bytes(task.raw[8:16], sys.byteorder)
        children = (ctypes.c_int * 256)()
        count = lib.proc_listchildpids(current, children, ctypes.sizeof(children))
        if count < 0 and ctypes.get_errno() == errno.ESRCH:
            continue
        if count < 0 or count >= len(children):
            raise OSError(ctypes.get_errno(), "incomplete process tree")
        pending.extend(children[:count])
    return total


def attempt(lib, input_path, cert, command):
    with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
        start = time.monotonic_ns()
        proc = subprocess.Popen(
            [*command, str(input_path), "policy"],
            stdout=output,
            stderr=errors,
            start_new_session=True,
        )
        peak = 0
        reason = None
        try:
            while True:
                pid, status, used = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    elapsed = time.monotonic_ns() - start
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    peak = max(peak, used.ru_maxrss)  # bytes on Darwin
                    break
                rss = usage(lib, proc.pid)
                peak = max(peak, rss)
                age = time.monotonic_ns() - start
                if reason is None and (age >= WALL_NS or rss > RSS_LIMIT):
                    if age >= WALL_NS and rss > RSS_LIMIT:
                        reason = "ambiguous-cap"
                    else:
                        reason = "memory" if rss > RSS_LIMIT else "wall"
                    os.killpg(proc.pid, signal.SIGKILL)
                time.sleep(0.005)
        finally:
            if proc.returncode is None:
                proc.kill()
                proc.wait()
        record = dict(wall_ns=elapsed, peak_bytes=peak, exit=proc.returncode)
        if reason:
            return dict(record, status=reason, monitor_stop=reason)
        if proc.returncode:
            errors.seek(0)
            return dict(record, status="crash", error=errors.read().decode()[-1200:])
        output.seek(0)
        answer = json.load(output)
        sparse = answer["sparse"]
        correct = (
            sparse["complete"] is True
            and sparse["coefficients"] == cert["coefficients"]
            and answer["support"] == cert["support"]
            and answer["direct"] == cert["direct"]
            and answer["replay"] == cert["replay"]
        )
        if sparse["path"] != "enumerate":
            correct &= (sparse["rank"], sparse["augmented_rank"]) == (
                cert["rank"],
                cert["augmented_rank"],
            )
        # A post-exit high-water breach without an observed kill is invalid evidence.
        status = "complete" if correct else "wrong"
        if peak > RSS_LIMIT or elapsed > WALL_NS:
            status = "unattributed-limit"
        return dict(record, status=status, answer=answer)


def grade(attempts, mandatory):
    if len(attempts) != 10 or {(x["pair"], x["lane"]) for x in attempts} != {
        (p, l) for p in range(5) for l in "AB"
    }:
        return dict(status="invalid")
    for row in attempts:
        status = row["status"]
        if status in ("memory", "wall"):
            if (
                row.get("exit") != -signal.SIGKILL
                or row.get("monitor_stop") != status
                or type(row.get("peak_bytes")) is not int
                or type(row.get("wall_ns")) is not int
                or min(row["wall_ns"], row["peak_bytes"]) <= 0
                or (status == "memory" and row["peak_bytes"] <= RSS_LIMIT)
                or (status == "wall" and row["wall_ns"] < WALL_NS)
            ):
                return dict(status="invalid")
    statuses = {x["status"] for x in attempts}
    if statuses != {"complete"}:
        allowed = {"complete", "wall", "memory"}
        return dict(status="unavailable" if not mandatory and statuses <= allowed else "failed")
    a, b = [
        statistics.median([x["wall_ns"] for x in attempts if x["lane"] == lane]) for lane in "AB"
    ]
    # All medians in ns are integer observations (odd sample size).
    limit20 = max(500_000_000, min(a, b))
    diff20 = 20 * abs(a - b)
    return dict(
        status="pass" if diff20 <= limit20 else "failed",
        a_ns=a,
        b_ns=b,
        normalized=diff20 / limit20,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", help="new calibration seed namespace and output name")
    parser.add_argument("--runtime", type=Path, required=True)
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("this monitor requires Darwin libproc")
    out = HERE / args.series
    out.mkdir()
    lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    assert usage(lib, os.getpid()) > 0
    roster = []
    certificates = {}
    with tempfile.TemporaryDirectory(prefix="nj1-inputs-") as temp:
        descriptor, command = stage(args.runtime, Path(temp) / "runtime")
        for group, shape, width, count, rep in replicas():
            name = f"{group}-{shape}-{width}-{count}-{rep}"
            seed = seed_for(args.series, name)
            replay_seed = seed_for(args.series + "-replay", name)
            data, cert = fixture(shape, width, count, seed)
            add_replay(data, cert, replay_seed)
            raw = json.dumps(data, separators=(",", ":")).encode()
            (Path(temp) / name).write_bytes(raw)
            roster.append(
                dict(
                    id=name,
                    group=group,
                    mandatory=group in ("narrow", "wide"),
                    shape=shape,
                    width=width,
                    keys=count,
                    seed=seed,
                    replay_seed=replay_seed,
                    input_sha256=digest(raw),
                )
            )
            certificates[name] = cert
        assert Counter(r["group"] for r in roster) == dict(
            narrow=80, wide=80, decision=40, descriptive=12
        )
        write(out / "certificates.json", certificates)
        files = [HERE / n for n in ("fixtures.py", "calibrate.py", "frozen_runtime.py")]
        files += [args.runtime / "runtime.json", args.runtime / "runtime.zip"]
        files.append(Path("uv.lock"))
        write(
            out / "manifest.json",
            dict(
                replicas=roster,
                python=sys.version,
                platform=platform.platform(),
                python_sha256=digest(Path(sys.executable).read_bytes()),
                git_head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                sources={
                    str(f.relative_to(Path.cwd()) if f.is_absolute() else f): digest(f.read_bytes())
                    for f in files
                },
                certificate_sha256=digest((out / "certificates.json").read_bytes()),
                runtime=args.runtime.relative_to(Path.cwd()).as_posix()
                if args.runtime.is_absolute()
                else args.runtime.as_posix(),
                comparator_policy_sha256=identity(descriptor),
                method="policy",
                row_order="first occurrence on left",
                prefix=8,
                order=["AB", "BA", "AB", "BA", "AB"],
                caps=dict(wall_ns=WALL_NS, rss_bytes=RSS_LIMIT),
                monitor_interval_ms=5,
                schedule="serial, one cold interpreter per lane; no overlapping replicas",
                boundaries="mandatory; NJ2 materializes IDs when routing predicate exists",
            ),
        )
        scores = {}
        with (out / "attempts.jsonl").open("x", buffering=1) as stream:
            for r in roster:
                records = []
                for p in range(5):
                    for lane in "AB" if p % 2 == 0 else "BA":
                        row = attempt(lib, Path(temp) / r["id"], certificates[r["id"]], command)
                        row.update(id=r["id"], pair=p, lane=lane)
                        stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                        records.append(row)
                scores[r["id"]] = grade(records, r["mandatory"])
                print(r["id"], scores[r["id"]]["status"], flush=True)
        write(out / "scores.json", scores)
        counts = Counter(s["status"] for s in scores.values())
        print(dict(counts))
        return int(any(s not in ("pass", "unavailable") for s in counts))


if __name__ == "__main__":
    sys.exit(main())
