"""Exercise project-scope upgrades using two installed gnd executables."""

import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def snapshot(roots):
    """Track link identity and timestamps, including the receipt and nested files."""
    return {
        path: (path.lstat().st_mtime_ns, path.readlink() if path.is_symlink() else None)
        for root in roots for path in root.rglob("*")
        if path.is_file() or path.is_symlink()
    }


def trial(legacy, candidate, project, mode):
    env = {**os.environ, "HOME": str(project.parent), "CODEX_HOME": str(project.parent / ".codex")}
    for key in ("PYTHONPATH", "VIRTUAL_ENV", "PYTHONHOME"):
        env.pop(key, None)

    def run(binary, *args):
        result = subprocess.run([binary, *args], cwd=project, env=env, capture_output=True, text=True)
        assert result.returncode == 0, (args, result.stdout, result.stderr)
        return result

    roots = [project / host / "skills" for host in (".claude", ".codex")]
    install = ["install", "--project"]
    if mode == "symlink":
        install.append("--symlink")
    run(legacy, *install)
    assert all(len(list(root.glob("*/SKILL.md"))) == 22 for root in roots)
    other = roots[0] / "local-note"
    other.write_text("unmanaged")
    legacy_skill = roots[0] / "gnd-model-from-text"
    if mode == "copy":
        entry = legacy_skill / "SKILL.md"
        original = entry.read_bytes()
        edited = original + b"\nLocal note\n"
        entry.write_bytes(edited)
        run(candidate, *install)
        assert entry.read_bytes() == edited
        entry.write_bytes(original)
    else:
        target = legacy_skill.readlink()
        local = project.parent / "local-skill"
        local.mkdir()
        (local / "SKILL.md").write_text("local override")
        legacy_skill.unlink()
        legacy_skill.symlink_to(local)
        run(candidate, *install)
        assert legacy_skill.resolve() == local
        assert (local / "SKILL.md").read_text() == "local override"
        legacy_skill.unlink()
        legacy_skill.symlink_to(target)

    run(candidate, *install)
    current = snapshot(roots)
    run(candidate, *install)
    assert snapshot(roots) == current
    run(candidate, "doctor", "--project")
    inventories = [{p.parent.name for p in root.glob("*/SKILL.md")} for root in roots]
    assert inventories[0] == inventories[1] and len(inventories[0]) == 33
    run(candidate, "uninstall", "--project")
    assert other.read_text() == "unmanaged"
    assert all(not list(root.glob("*/SKILL.md")) for root in roots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    for mode in ("copy", "symlink"):
        with TemporaryDirectory() as scratch:
            project = Path(scratch) / "project"
            project.mkdir()
            trial(args.legacy.resolve(), args.candidate.resolve(), project, mode)
            print(f"{mode}: upgraded both hosts and preserved local files")


if __name__ == "__main__":
    main()
