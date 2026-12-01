"""Run the development smoke tests, changed tests and changed components' tests."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import components_index

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ("tests/test_checker_families.py", "tests/test_pull_request_policy.py")


def git_paths(*args):
    output = subprocess.check_output(["git", *args], cwd=ROOT)
    return {os.fsdecode(path) for path in output.split(b"\0") if path}


def selected_tests(changed, components):
    tests = set(SMOKE)
    for name in changed:
        path = Path(name)
        if (path.parts[0] == "tests" and "fixtures" not in path.parts
                and (path.match("test_*.py") or path.match("*_test.py"))
                and (ROOT / path).is_file()):
            tests.add(name)
        for component in components:
            if components_index.covers(component, name):
                tests.update(components_index.values(component, "tests"))
    return sorted(tests)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--list", action="store_true", help="print selected paths and exit")
    parser.add_argument("tests", nargs="*", help="additional pytest paths or node IDs")
    args = parser.parse_args()
    base = subprocess.check_output(["git", "merge-base", args.base, "HEAD"], cwd=ROOT,
                                   text=True).strip()
    changed = git_paths("diff", "--no-renames", "--name-only", "-z", base, "--")
    changed.update(git_paths("ls-files", "--others", "--exclude-standard", "-z"))
    tests = sorted(set(selected_tests(changed, components_index.read_components(ROOT))) | set(args.tests))
    print("\n".join(tests), flush=True)
    if args.list:
        return 0
    return subprocess.call([sys.executable, "-m", "pytest", "-q", "--tb=short", "--", *tests],
                           cwd=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
