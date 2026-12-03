"""Milestone-only gate for the owner's exact inherited Ruff findings."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess
import sys


def main():
    baseline = Path(__file__).with_name("baseline-ruff.txt").read_bytes()
    if sha256(baseline).hexdigest() != "82a2e925c25a9f3727dd50d582306cdaa19c9d4e738114ebe56bb7ce3577a78e":
        sys.exit("Authorized baseline differs from the NI1 gate record")
    rows = baseline.decode().splitlines()
    allowed = Counter(rows[:16])
    root = Path(__file__).resolve().parents[5]
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--output-format", "concise",
         "--no-fix", "--no-show-fixes", "--quiet", "."],
        cwd=root, stdout=subprocess.PIPE, text=True, check=False,
    )
    if result.returncode not in (0, 1):
        sys.exit(result.returncode)
    actual = Counter(result.stdout.splitlines())
    if result.returncode and not actual:
        sys.exit("Ruff failed without reporting diagnostics")
    extra = actual - allowed
    for row in extra.elements():
        print(row)
    print(f"{sum(actual.values())} findings, {sum(extra.values())} outside the milestone baseline")
    return int(bool(extra))


if __name__ == "__main__":
    sys.exit(main())
