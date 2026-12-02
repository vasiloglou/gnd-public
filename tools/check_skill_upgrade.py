"""Exercise project-scope upgrades using two installed gnd executables."""

import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def snapshot(roots):
    """Track file timestamps and link identities, including the receipts."""
    return {
        path: (path.lstat().st_mtime_ns, path.readlink() if path.is_symlink() else None)
        for root in roots for path in root.rglob("*")
        if path.is_file() or path.is_symlink()
    }


def owned(root):
    return set(json.loads((root / ".gnd-install.json").read_text())["skills"])


def installed(root):
    return {p.parent.name for p in root.glob("*/SKILL.md")}


def trial(legacy, candidate, project, mode):
    env = {**os.environ, "HOME": str(project.parent), "CODEX_HOME": str(project.parent / ".codex")}
    for key in ("PYTHONPATH", "VIRTUAL_ENV", "PYTHONHOME"):
        env.pop(key, None)

    def run(binary, *args, exits=(0,)):
        result = subprocess.run([binary, *args], cwd=project, env=env, capture_output=True, text=True)
        if result.returncode not in exits:
            raise ValueError(f"{args} exited {result.returncode}: {result.stdout}{result.stderr}")
        return result.returncode

    roots = [project / host / "skills" for host in (".claude", ".codex")]
    install = ["install", "--project"]
    if mode == "symlink":
        install.append("--symlink")

    run(candidate, *install)
    candidate_names = installed(roots[0])
    if not candidate_names or any(owned(root) != candidate_names for root in roots):
        raise ValueError("Fresh candidate inventory disagrees with receipts")
    run(candidate, "uninstall", "--project")
    run(legacy, *install)
    legacy_names = installed(roots[0])
    if not legacy_names or not legacy_names <= candidate_names:
        raise ValueError(f"Missing legacy skills: {legacy_names - candidate_names}")
    if any(owned(root) != legacy_names or installed(root) != legacy_names for root in roots):
        raise ValueError("Legacy inventories disagree with receipts")

    entries = [root / "gnd-model-from-text" for root in roots]
    originals = {}
    for root, entry in zip(roots, entries, strict=True):
        external = root / "local-only"
        external.mkdir()
        (external / "SKILL.md").write_text("owner-authored skill")
        if mode == "copy":
            originals[entry] = (entry / "SKILL.md").read_bytes()
        else:
            originals[entry] = entry.readlink()

    def edit(entry):
        if mode == "symlink":
            local = entry.parent.parent / "private-copy"
            local.mkdir(exist_ok=True)
            entry.unlink()
            entry.symlink_to(local)
        (entry / "SKILL.md").write_text("local edit")

    def check_edits():
        for entry in entries:
            if (entry / "SKILL.md").read_text() != "local edit":
                raise ValueError(f"Local edit lost at {entry}")
            if mode == "symlink" and entry.resolve() != (entry.parent.parent / "private-copy").resolve():
                raise ValueError(f"Link target replaced at {entry}")

    for entry in entries:
        edit(entry)
    run(candidate, *install)
    check_edits()
    for entry in entries:
        if mode == "copy":
            (entry / "SKILL.md").write_bytes(originals[entry])
        else:
            entry.unlink()
            entry.symlink_to(originals[entry])
    run(candidate, *install)
    for root in roots:
        if owned(root) != candidate_names or installed(root) != candidate_names | {"local-only"}:
            raise ValueError(f"Upgraded receipt or inventory mismatch at {root}")
    before = snapshot(roots)
    run(candidate, *install)
    if snapshot(roots) != before:
        raise ValueError("A repeated install rewrote files")
    run(candidate, "doctor", "--project")

    for entry in entries:
        edit(entry)
    kept = run(candidate, "uninstall", "--project", exits=(10,))
    check_edits()
    for root in roots:
        if installed(root) != {"local-only", "gnd-model-from-text"}:
            raise ValueError(f"Unexpected remaining skills at {root}")
        if (root / "local-only/SKILL.md").read_text() != "owner-authored skill":
            raise ValueError(f"Unmanaged content changed at {root}")
        if owned(root) != candidate_names:
            raise ValueError(f"Partial uninstall lost its receipt at {root}")
    # The fixture owner removes the edited entry only after verifying preservation.
    for entry in entries:
        if mode == "symlink":
            entry.unlink()
        else:
            (entry / "SKILL.md").unlink()
    run(candidate, "uninstall", "--project")
    if any((root / ".gnd-install.json").exists() or installed(root) != {"local-only"} for root in roots):
        raise ValueError("Clean uninstall left owned entries or removed unrelated files")
    return {"mode": mode, "legacy_skills": len(legacy_names), "candidate_skills": len(candidate_names),
            "install_with_edit": 0, "repeated_install_writes": 0, "uninstall_with_edit": kept,
            "hosts": ["claude", "codex"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    results = []
    for mode in ("copy", "symlink"):
        with TemporaryDirectory() as scratch:
            project = Path(scratch) / "project"
            project.mkdir()
            results.append(trial(args.legacy.resolve(), args.candidate.resolve(), project, mode))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
