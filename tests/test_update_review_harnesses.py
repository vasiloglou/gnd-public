from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any, NamedTuple

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py"
)


@pytest.fixture
def updater() -> ModuleType:
    spec = importlib.util.spec_from_file_location("gnd_update_harnesses_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    original = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = original
    return module


def _write_qwen_settings(
    path: Path,
    *,
    model: str = "qwen3.6-plus",
    base_url: str = "https://openrouter.ai/api/v1",
    env_key: str = "OPENROUTER_API_KEY",
    duplicate: bool = False,
) -> None:
    route = {
        "id": "qwen/qwen3.8-max",
        "baseUrl": base_url,
        "envKey": env_key,
    }
    document = {
        "env": {"preserved": "reference-only"},
        "model": {"name": model, "reasoningEffort": "xhigh"},
        "modelProviders": {"openai": [route, *([route] if duplicate else [])]},
    }
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def test_updater_roster_is_the_panel_roster(updater: ModuleType) -> None:
    assert [(item.reviewer, item.command, item.npm_package) for item in updater.HARNESSES] == [
        ("claude", "claude", "@anthropic-ai/claude-code"),
        ("codex", "codex", "@openai/codex"),
        ("qwen", "qwen", "@qwen-code/qwen-code"),
        ("gemini", "gemini", "@google/gemini-cli"),
        ("kimi", "kimi", "@moonshot-ai/kimi-code"),
    ]


def test_npm_source_requires_the_resolved_command_to_live_inside_its_package(
    updater: ModuleType,
    tmp_path: Path,
) -> None:
    npm_root = tmp_path / "node_modules"
    package_root = npm_root / "@vendor" / "tool"
    package_root.mkdir(parents=True)
    owned = package_root / "cli.js"
    owned.write_text("#!/bin/sh\n", encoding="utf-8")
    owned.chmod(0o755)
    link = tmp_path / "bin" / "tool"
    link.parent.mkdir()
    link.symlink_to(owned)
    shadow = tmp_path / "shadow" / "tool"
    shadow.parent.mkdir()
    shadow.write_text("#!/bin/sh\n", encoding="utf-8")
    shadow.chmod(0o755)

    assert updater._npm_owns_command(npm_root, "@vendor/tool", str(link)) is True
    assert updater._npm_owns_command(npm_root, "@vendor/tool", str(shadow)) is False


@pytest.mark.parametrize("mode", ["--check", "--apply"])
def test_preflight_refuses_an_unknown_source(
    updater: ModuleType,
    mode: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    snapshot = {
        item.reviewer: {"source": "npm", "current": True}
        for item in updater.HARNESSES
    }
    snapshot["qwen"] = {"source": "unsupported", "error": "shadow executable"}

    monkeypatch.setattr(updater.shutil, "which", lambda command: "/bin/npm")
    monkeypatch.setattr(updater, "_text", lambda *_args, **_kwargs: str(tmp_path))
    monkeypatch.setattr(updater, "_npm_inventory", lambda _npm: {})
    monkeypatch.setattr(updater, "_snapshot", lambda *_args: snapshot)

    def forbidden_apply(*_args: Any) -> None:
        pytest.fail("an update ran after preflight refusal")

    monkeypatch.setattr(updater, "_apply", forbidden_apply)

    assert updater.main([mode]) == 1
    payload = json.loads(capsys.readouterr().out)
    _assert_failure(payload, "preflight refused before making changes", attempted=False)
    assert "qwen: shadow executable" in payload["error"]


def test_apply_updates_npm_once_and_preserves_native_kimi(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    before = {
        item.reviewer: {"source": "native" if item.reviewer == "kimi" else "npm"}
        for item in updater.HARNESSES
    }
    calls: list[tuple[tuple[str, ...], bytes | None]] = []
    selected: list[bool] = []

    def fake_run(
        argv: tuple[str, ...],
        *,
        timeout: float,
        input_bytes: bytes | None = None,
    ) -> subprocess.CompletedProcess[bytes]:
        assert timeout == 600.0
        calls.append((tuple(argv), input_bytes))
        return subprocess.CompletedProcess(argv, 0, stdout=b"", stderr=b"")

    monkeypatch.setattr(updater, "_run", fake_run)
    monkeypatch.setattr(updater, "_https_bytes", lambda _url: b"verified-by-vendor-installer")
    monkeypatch.setattr(updater.shutil, "which", lambda command: "/bin/bash" if command == "bash" else None)
    monkeypatch.setattr(
        updater,
        "_select_qwen_openrouter",
        lambda: selected.append(True),
    )

    updater._apply(
        "/bin/npm",
        before,
        expected_installer_sha256=hashlib.sha256(b"verified-by-vendor-installer").hexdigest(),
    )

    assert calls == [
        (
            (
                "/bin/npm",
                "install",
                "-g",
                "@anthropic-ai/claude-code@latest",
                "@openai/codex@latest",
                "@qwen-code/qwen-code@latest",
                "@google/gemini-cli@latest",
            ),
            None,
        ),
        (("/bin/bash",), b"verified-by-vendor-installer"),
    ]
    assert selected == [True]


def _installer_spy(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    payload: bytes = b"vendor-installer-body",
) -> list[tuple[tuple[str, ...], bytes | None]]:





    executed: list[tuple[tuple[str, ...], bytes | None]] = []

    def fake_run(
        argv: tuple[str, ...],
        *,
        timeout: float,
        input_bytes: bytes | None = None,
    ) -> subprocess.CompletedProcess[bytes]:
        executed.append((tuple(argv), input_bytes))
        return subprocess.CompletedProcess(argv, 0, stdout=b"", stderr=b"")

    monkeypatch.setattr(updater, "_run", fake_run)
    monkeypatch.setattr(updater, "_https_bytes", lambda _url: payload)
    monkeypatch.setattr(
        updater.shutil, "which", lambda command: "/bin/bash" if command == "bash" else None
    )
    return executed


def test_an_unpinned_installer_is_refused_and_never_reaches_bash(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:





    executed = _installer_spy(updater, monkeypatch)
    monkeypatch.setattr(updater, "NATIVE_KIMI_INSTALLER_SHA256", None)

    with pytest.raises(updater.UpdateError, match="no reviewed sha256 is pinned"):
        updater._install_native_kimi(expected_sha256=None)

    assert executed == [], "an unpinned installer must never be executed"


def test_a_mismatched_installer_digest_is_refused_and_never_reaches_bash(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:

    executed = _installer_spy(updater, monkeypatch, payload=b"upstream-changed-this")
    reviewed = hashlib.sha256(b"the-body-that-was-reviewed").hexdigest()
    monkeypatch.setattr(updater, "NATIVE_KIMI_INSTALLER_SHA256", reviewed)

    with pytest.raises(updater.UpdateError, match="digest mismatch"):
        updater._install_native_kimi(expected_sha256=None)

    assert executed == [], "a digest mismatch must never be executed"


def test_the_reviewed_digest_is_what_permits_execution(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:






    payload = b"vendor-installer-body"
    executed = _installer_spy(updater, monkeypatch, payload=payload)
    monkeypatch.setattr(
        updater, "NATIVE_KIMI_INSTALLER_SHA256", hashlib.sha256(payload).hexdigest()
    )

    updater._install_native_kimi(expected_sha256=None)

    assert executed == [(("/bin/bash",), payload)]


def test_a_per_run_digest_is_accepted_in_any_case_and_a_malformed_one_is_refused(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = b"vendor-installer-body"
    executed = _installer_spy(updater, monkeypatch, payload=payload)
    monkeypatch.setattr(updater, "NATIVE_KIMI_INSTALLER_SHA256", None)

                                                                                
    updater._install_native_kimi(expected_sha256=hashlib.sha256(payload).hexdigest().upper())
    assert executed == [(("/bin/bash",), payload)]

                                                                          
    executed.clear()
    for malformed in ("", "deadbeef", "z" * 64, hashlib.sha256(payload).hexdigest() + "0"):
        with pytest.raises(updater.UpdateError, match="64-character hex sha256"):
            updater._install_native_kimi(expected_sha256=malformed)
    assert executed == [], "a malformed digest must never be executed"


def test_an_unpinned_installer_aborts_apply_before_npm_touches_anything(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:







    executed = _installer_spy(updater, monkeypatch)
    monkeypatch.setattr(updater, "NATIVE_KIMI_INSTALLER_SHA256", None)
    selected: list[bool] = []
    monkeypatch.setattr(updater, "_select_qwen_openrouter", lambda: selected.append(True))

    before = {
        item.reviewer: {"source": "native" if item.reviewer == "kimi" else "npm"}
        for item in updater.HARNESSES
    }

    with pytest.raises(updater.UpdateError, match="no reviewed sha256 is pinned"):
        updater._apply("/bin/npm", before)

    assert executed == [], "npm must not run when the installer digest is unreviewed"
    assert selected == [], "the qwen route must not be touched either"


def test_check_mode_reports_the_installer_digest_without_executing_it(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:

    payload = b"vendor-installer-body"
    executed = _installer_spy(updater, monkeypatch, payload=payload)
    monkeypatch.setattr(updater, "NATIVE_KIMI_INSTALLER_SHA256", None)

    status = updater._installer_pin_status()

    assert status["observed_sha256"] == hashlib.sha256(payload).hexdigest()
    assert status["pinned"] is False
    assert status["apply_would_execute"] is False
    assert executed == [], "--check must never execute the installer"


def test_qwen_route_must_be_unique_and_exactly_openrouter(
    updater: ModuleType,
    tmp_path: Path,
) -> None:
    settings = tmp_path / "settings.json"
    _write_qwen_settings(settings, base_url="https://dashscope.aliyuncs.com/v1")
    with pytest.raises(updater.UpdateError, match="must use https://openrouter.ai/api/v1"):
        updater._qwen_openrouter_status(settings)

    _write_qwen_settings(settings, env_key="DASHSCOPE_API_KEY")
    with pytest.raises(updater.UpdateError, match="OPENROUTER_API_KEY"):
        updater._qwen_openrouter_status(settings)

    _write_qwen_settings(settings, duplicate=True)
    with pytest.raises(updater.UpdateError, match="exactly one"):
        updater._qwen_openrouter_status(settings)


def test_qwen_openrouter_selection_is_atomic_and_preserves_other_settings(
    updater: ModuleType,
    tmp_path: Path,
) -> None:
    settings = tmp_path / "settings.json"
    _write_qwen_settings(settings)
    settings.chmod(0o640)

    assert updater._select_qwen_openrouter(settings) is True

    document = json.loads(settings.read_text(encoding="utf-8"))
    assert document["model"] == {
        "name": "qwen/qwen3.8-max",
        "reasoningEffort": "xhigh",
        "baseUrl": "https://openrouter.ai/api/v1",
    }
    assert document["env"] == {"preserved": "reference-only"}
    assert settings.stat().st_mode & 0o777 == 0o640
    assert updater._qwen_openrouter_status(settings) == {
        "active": True,
        "base_url": "https://openrouter.ai/api/v1",
        "env_key": "OPENROUTER_API_KEY",
        "model": "qwen/qwen3.8-max",
        "provider": "openrouter",
        "settings_path": str(settings),
    }
    assert updater._select_qwen_openrouter(settings) is False


def test_https_fetch_uses_curl_and_rejects_an_off_domain_redirect(
    updater: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, ...]] = []

    monkeypatch.setattr(updater.shutil, "which", lambda command: "/usr/bin/curl")

    def fake_run(
        argv: tuple[str, ...],
        *,
        timeout: float,
        input_bytes: bytes | None = None,
    ) -> subprocess.CompletedProcess[bytes]:
        assert timeout == 45.0
        assert input_bytes is None
        calls.append(tuple(argv))
        return subprocess.CompletedProcess(
            argv,
            0,
            stdout=b"0.36.1\n",
            stderr=b"https://cdn.kimi.com/kimi-code/latest",
        )

    monkeypatch.setattr(updater, "_run", fake_run)

    assert updater._https_bytes(updater.NATIVE_KIMI_LATEST) == b"0.36.1\n"
    assert calls[0][0:2] == ("/usr/bin/curl", "-q")
    assert "=https" in calls[0]
    assert calls[0][-1] == updater.NATIVE_KIMI_LATEST

    monkeypatch.setattr(
        updater,
        "_run",
        lambda *_args, **_kwargs: subprocess.CompletedProcess(
            (), 0, stdout=b"malicious", stderr=b"https://example.com/payload"
        ),
    )
    with pytest.raises(updater.UpdateError, match="outside its official hosts"):
        updater._https_bytes(updater.NATIVE_KIMI_INSTALLER)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("2.1.233 (Claude Code)", "2.1.233"),
        ("codex-cli 0.147.0", "0.147.0"),
        ("CLI/v1.2.3/linux", "1.2.3"),
        ("tool (V1.2.3-rc.4+build-5.01)", "1.2.3-rc.4+build-5.01"),
        ("tool v1.2.3. Runtime 4.5.6", "1.2.3"),
        ("kimi 1.2.3\r\nRuntime 2.3.4", "1.2.3"),
        ("kimi 1.2.3\r+build.5", None),
        ("kimi 1.2.3\x9b36m+build.5\x9b0m", "1.2.3+build.5"),
        ("tool 1.2.3rc1", None),
        ("tool 1.2.3_beta", None),
        ("tool 1.2.3.preview (runtime 4.5.6)", None),
        ("tool 1.2.3+build.7_extra", None),
        ("tool 1.2.3+build+more", None),
        ("tool 1.2.3-", None),
        ("tool release1.2.3 (runtime 4.5.6)", None),
        ("tool bad_v1.2.3", None),
        ("tool .1.2.3", None),
        ("tool 1.2.3\x1b[2K+hidden", None),
        ("tool 1.2.3\x1b[36", None),
        ("tool 1.2.3\x1b[32m_dirty\x1b[0m", None),
        ("tool 1.2.3-rc.\x1b[38;5;123m1+\x1b[mfoo.007", "1.2.3-rc.1+foo.007"),
        ("tool 1.\x1b[38:2::10:20:30m2.3\x1b[0m", "1.2.3"),
        ("some-cli-1.2.3-rc.1+build.5", "1.2.3-rc.1+build.5"),
        ("tool 2.1.0-rc..1", None),
        ("tool 2.1.0+abc..1", None),
        ("tool 2.1.0-rc.+build", None),
        ("tool 2.1.0+.build", None),
        ("no semantic version", None),
    ],
)
def test_command_versions_are_normalized_without_vendor_specific_parsing(
    updater: ModuleType,
    raw: str,
    expected: str | None,
) -> None:
    assert updater._normalized_version(raw) == expected


@pytest.mark.parametrize(
    "version",
    ["1.2.3", "1.2.3-rc.1", "1.2.3+build.5", "1.2.3-rc.1+build.5",
     "10.20.30-beta-2.7+linux-x86.001", "2.1.0--.1+001.-.12"],
)
def test_complete_version_in_native_endpoint_and_banner(
    updater: ModuleType, monkeypatch: pytest.MonkeyPatch, version: str,
) -> None:
    monkeypatch.setattr(updater, "_https_bytes", lambda _: (version + "\n").encode("ascii"))
    assert updater._native_kimi_latest() == version
    assert updater._normalized_version(f"kimi {version} (native)") == version
    assert updater._normalized_version(f"Version {version}. Runtime 9.8.7.") == version
    monkeypatch.setattr(updater, "_https_bytes", lambda _: f"{version}.".encode("ascii"))
    with pytest.raises(updater.UpdateError, match="invalid version"):
        updater._native_kimi_latest()


@pytest.mark.parametrize(
    "payload", [b"\xff", b"no version", b"1.2.3 extra", b"1.2.3-rc.1+", b"1.2.3+abc..1"],
)
def test_invalid_native_version(
    updater: ModuleType, monkeypatch: pytest.MonkeyPatch, payload: bytes,
) -> None:
    monkeypatch.setattr(updater, "_https_bytes", lambda _: payload)
    with pytest.raises(updater.UpdateError):
        updater._native_kimi_latest()


@pytest.mark.parametrize("source", ["npm", "native"])
@pytest.mark.parametrize(
    ("advertised", "current"),
    [("1.2.3-rc.1+build.5", True), ("1.2.3-rc.1+build.6", False),
     ("1.2.3-rc.2+build.5", False), ("1.2.3-rc.1+Build.5", False),
     ("1.2.3-rc.1", False)],
)
def test_snapshot_compares_complete_build_identity(
    updater: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    source: str, advertised: str, current: bool,
) -> None:
    installed = "1.2.3-rc.1+build.5"
    banner = f"kimi {installed}"
    kimi = next(h for h in updater.HARNESSES if h.reviewer == "kimi")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    root = tmp_path / "node_modules"
    executable = (root / kimi.npm_package / "cli" if source == "npm"
                  else tmp_path / ".kimi-code" / "bin" / "kimi")
    executable.parent.mkdir(parents=True)
    executable.touch()
    monkeypatch.setattr(updater.shutil, "which", lambda cmd: str(executable) if cmd == "kimi" else None)
    monkeypatch.setattr(updater, "_command_version", lambda _: banner)
    monkeypatch.setattr(updater, "_https_bytes", lambda _: advertised.encode("ascii"))
    monkeypatch.setattr(updater, "_text", lambda _: json.dumps(advertised))
    inventory = {kimi.npm_package: installed} if source == "npm" else {}
    entry = updater._snapshot("npm", root, inventory)["kimi"]
    assert (entry["source"], entry["installed"], entry["command_version"],
            entry["latest"], entry["current"]) == (source, installed, banner, advertised, current)
    if source == "native":
        assert entry["version_status"] == ("current" if current else "mismatch")


@pytest.mark.parametrize("banner_version", ["1.2.3-rc.1+build.5", "1.2.3-rc.1+Build.5"])
def test_npm_unadvertised_build_is_not_confirmed_current(
    updater: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, banner_version: str,
) -> None:
    version = "1.2.3-rc.1"
    package = "@moonshot-ai/kimi-code"
    executable = tmp_path / package / "cli"
    executable.parent.mkdir(parents=True)
    executable.touch()
    monkeypatch.setattr(updater.shutil, "which", lambda cmd: str(executable) if cmd == "kimi" else None)
    monkeypatch.setattr(updater, "_command_version", lambda _: f"kimi {banner_version}")
    monkeypatch.setattr(updater, "_text", lambda _: json.dumps(version))
    entry = updater._snapshot("npm", tmp_path, {package: version})["kimi"]
    assert entry["installed"] == entry["latest"] == version
    assert entry["command_version"] == f"kimi {banner_version}"
    assert entry["current"] is False


class _Observation(NamedTuple):
    installed: str
    banner: str
    registry: str
    reviewer: str = "kimi"
    peer_latest: str = "1.0.0"
    route_active: bool = True
    registry_after: str | None = None
    unchanged: bool = False
    native: bool = False
    failure: str | None = None


_RC = "1.2.3-rc.1"
_BUILD = _RC + "+build.5"
_INPUTS = {
    "N01": _Observation(_BUILD, f"kimi {_BUILD}", _RC),
    "N02": _Observation(_BUILD, f"kimi {_BUILD}", _BUILD),
    "N03": _Observation(_BUILD, f"kimi {_BUILD}", _RC + "+build.6"),
    "N04": _Observation(_BUILD, f"kimi {_BUILD}", "1.2.4"),
    "N05": _Observation("10.20.30+Linux-x86.001", "Gemini CLI 10.20.30+Linux-x86.001 (arm64)",
                        "10.20.30", "gemini", peer_latest="2.0.0"),
    "N06": _Observation(_BUILD, f"kimi {_BUILD}", _RC + "+Build.5"),
    "N07": _Observation(_BUILD, f"kimi {_RC}+different", _RC),
    "N08": _Observation(_RC, f"kimi {_BUILD}", _RC),
    "N09": _Observation(_BUILD, f"kimi {_BUILD}", "1.2.3", peer_latest="2.0.0"),
    "N10": _Observation("3.2.1", "qwen 3.2.1", "3.2.1", "qwen", route_active=False),
    "N11": _Observation("1.2.3+arm.2", "kimi 1.2.3+arm.2", "1.2.3", registry_after="1.2.3+arm.2"),
    "N12": _Observation("1.2.3", "kimi 1.2.3", "1.2.4", unchanged=True),
    "N13": _Observation("1.2.3+build.5", "version unavailable", "1.2.3"),
    "N14": _Observation("1.2.3", "kimi 1.2.3", "1.2.3+build.5"),
    "N15": _Observation("1.2.3+build.5", "kimi 1.2.3", "1.2.3", unchanged=True),
    "N16": _Observation(_BUILD, f"kimi {_BUILD}", "1.2.3", peer_latest="2.0.0", failure="npm"),
    "N17": _Observation("1.0.0", "codex 1.0.0", "2.0.0", "codex", native=True, failure="native"),
}
_INSTALLER = b"inert test bytes"
_KIMI = "@moonshot-ai/kimi-code@latest"
_CODEX = "@openai/codex@latest"
_KIMI_INSTALL = (("/bin/npm", "install", "-g", _KIMI), None)


def _offline_panel(
    updater: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, sample: _Observation,
) -> tuple[list[Any], list[dict[str, tuple[str, str, str]]]]:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    settings = updater._qwen_settings_path()
    settings.parent.mkdir()
    _write_qwen_settings(settings)
    select = updater._select_qwen_openrouter
    if sample.route_active:
        select()
    commands = {"npm": "/bin/npm", "bash": "/bin/bash"}
    installed, versions, banners = {}, {}, {}
    events: list[Any] = []
    reads: list[dict[str, tuple[str, str, str]]] = []
    packages = {h.reviewer: h.npm_package for h in updater.HARNESSES}
    for harness in updater.HARNESSES:
        name = harness.reviewer
        executable = tmp_path / harness.npm_package / "cli"
        if sample.native and name == "kimi":
            executable = tmp_path / ".kimi-code" / "bin" / "kimi"
        executable.parent.mkdir(parents=True)
        executable.touch()
        commands[harness.command] = str(executable)
        installed[name] = versions[name] = "1.0.0"
        banners[name] = f"{name} 1.0.0"
    versions["codex"] = sample.peer_latest
    target = sample.reviewer
    installed[target] = sample.installed
    banners[target] = sample.banner
    versions[target] = sample.registry

    def npm_text(argv):
        if argv == ("/bin/npm", "root", "-g"):
            return str(tmp_path)
        assert argv == ("/bin/npm", "ls", "-g", "--depth=0", "--json")
        events.append("inventory")
        if reads and sample.failure == "refresh":
            raise updater.UpdateError("inventory refresh failed")
        if reads and sample.failure == "malformed":
            return '{"dependencies":[]}'
        if reads and sample.registry_after:
            versions[target] = sample.registry_after
        dependencies = {
            pkg: {"version": installed[name]} for name, pkg in packages.items()
            if not (sample.native and name == "kimi")
        }
        if reads and sample.failure == "source":
            del dependencies[packages[target]]
        reads.append({name: (installed[name], banners[name], versions[name]) for name in packages})
        return json.dumps({"dependencies": dependencies})

    def install(argv, **kwargs):
        events.append((argv, kwargs["input"]))
        if argv == ("/bin/bash",):
            if sample.failure == "native":
                return subprocess.CompletedProcess(argv, 1, b"", b"native installer failed")
            return subprocess.CompletedProcess(argv, 0, b"", b"")
        assert argv[:3] == ("/bin/npm", "install", "-g")
        for arg in argv[3:]:
            name = by_argument[arg]
            if not sample.unchanged:
                installed[name] = banners[name] = versions[name]
            if sample.failure == "npm":
                return subprocess.CompletedProcess(argv, 1, b"", b"npm transaction failed.")
        return subprocess.CompletedProcess(argv, 0, b"", b"")

    def route():
        events.append("route")
        if sample.failure == "route":
            raise updater.UpdateError("route selection failed")
        return select()

    def fetch(url):
        if url == updater.NATIVE_KIMI_LATEST:
            return b"1.0.0"
        assert url == updater.NATIVE_KIMI_INSTALLER
        events.append("pin")
        return _INSTALLER

    by_argument = {pkg + "@latest": name for name, pkg in packages.items()}
    by_path = {commands[h.command]: h.reviewer for h in updater.HARNESSES}
    by_package = {pkg: name for name, pkg in packages.items()}
    digest = hashlib.sha256(_INSTALLER).hexdigest() if sample.failure != "pin" else "0" * 64
    monkeypatch.setattr(updater, "NATIVE_KIMI_INSTALLER_SHA256", digest)
    monkeypatch.setattr(updater.shutil, "which", commands.get)
    monkeypatch.setattr(updater, "_text", npm_text)
    monkeypatch.setattr(updater, "_npm_latest", lambda _, package: versions[by_package[package]])
    monkeypatch.setattr(updater, "_command_version", lambda path: banners[by_path[path]])
    monkeypatch.setattr(updater, "_https_bytes", fetch)
    monkeypatch.setattr(updater, "_select_qwen_openrouter", route)
    monkeypatch.setattr(updater.subprocess, "run", install)
    return events, reads


def _assert_failure(report: dict[str, Any], cause: str, *, attempted: bool = True) -> None:
    assert set(report) == {"schema_version", "error"} and report["schema_version"] == 1
    assert cause in report["error"]
    assert ("may have changed" in report["error"]) is attempted
    assert ("--check" in report["error"]) is attempted
    if attempted:
        assert "before making changes" not in report["error"]


@pytest.mark.parametrize("mode", ["check", "apply"])
@pytest.mark.parametrize(
    ("case", "status", "current", "packages", "after", "all_current", "apply_exit"),
    [
        ("N01", "build-unverified", False, (), "build-unverified", False, 1),
        ("N02", "current", True, (), "current", True, 0),
        ("N03", "mismatch", False, (_KIMI,), "current", True, 0),
        ("N04", "mismatch", False, (_KIMI,), "current", True, 0),
        ("N05", "build-unverified", False, (_CODEX,), "build-unverified", False, 1),
        ("N06", "mismatch", False, (_KIMI,), "current", True, 0),
        ("N07", "mismatch", False, (_KIMI,), "current", True, 0),
        ("N08", "mismatch", False, (_KIMI,), "current", True, 0),
        ("N09", "mismatch", False, (_CODEX, _KIMI), "current", True, 0),
        ("N10", "current", False, (), "current", True, 0),
        ("N11", "build-unverified", False, (), "current", True, 0),
        ("N12", "mismatch", False, (_KIMI,), "mismatch", False, 1),
        ("N13", "mismatch", False, (_KIMI,), "current", True, 0),
        ("N14", "mismatch", False, (_KIMI,), "current", True, 0),
        ("N15", "mismatch", False, (_KIMI,), "mismatch", False, 1),
        ("N16", "mismatch", False, (_CODEX, _KIMI), None, None, 1),
        ("N17", "mismatch", False, (_CODEX,), None, None, 1),
    ],
)
def test_npm_check_and_apply_build_identity(
    updater, monkeypatch, tmp_path, capsys, mode, case, status, current, packages, after,
    all_current, apply_exit,
):
    sample = _INPUTS[case]
    events, reads = _offline_panel(updater, monkeypatch, tmp_path, sample)
    applying = mode == "apply"
    exit_code = updater.main([f"--{mode}"])
    report = json.loads(capsys.readouterr().out)
    expected: list[Any] = ["inventory", "pin"] if sample.native else ["inventory"]
    if applying and packages:
        expected.append((("/bin/npm", "install", "-g", *packages), None))
    if applying and sample.native:
        expected.append((("/bin/bash",), _INSTALLER))
    if applying and after is not None:
        expected.extend(["route", "inventory"])
    assert exit_code == (apply_exit if applying else 0)
    if applying and after is None:
        cause = "native installer failed" if sample.native else "npm transaction failed."
        _assert_failure(report, cause + "\n")
        assert events == expected
        return

    assert events == expected
    assert report["schema_version"] == 1 and report["mode"] == mode
    target = sample.reviewer
    if not applying:
        assert report["after"] == report["before"]
        assert report["all_current"] is current
        if sample.native:
            assert report["native_kimi_installer"]["matches_pin"] is True
    else:
        assert report["all_current"] is all_current
    for phase, observed in (("before", reads[0]), ("after", reads[-1])):
        snapshot = report[phase]
        final = applying and phase == "after"
        assert snapshot.keys() == observed.keys()
        assert snapshot[target]["version_status"] == (after if final else status)
        assert snapshot[target]["current"] is (all_current if final else current)
        for name, values in observed.items():
            entry = snapshot[name]
            assert entry["source"] == ("native" if sample.native and name == "kimi" else "npm")
            assert (entry["installed"], entry["command_version"], entry["latest"]) == values
            if name != target:
                stale = name == "codex" and sample.peer_latest != "1.0.0" and not final
                assert entry["current"] is not stale
                assert entry["version_status"] == ("mismatch" if stale else "current")
        assert snapshot["qwen"]["openrouter_route"]["active"] is (final or sample.route_active)
        entry = snapshot[target]
        if entry["version_status"] == "build-unverified":
            assert "npm" in entry["reason"] and "build" in entry["reason"]
            assert "without" in entry["reason"] or "omitted" in entry["reason"]
        if case in {"N13", "N15"} and not entry["current"]:
            assert "executable" in entry["reason"] and "build" in entry["reason"]
    if applying and not all_current:
        assert target in report["error"] and "below" not in report["error"]
        assert report["after"][target].get("reason", "mismatch") in report["error"]
        assert "--check" not in report["error"]
    else:
        assert "error" not in report


@pytest.mark.parametrize(
    ("sample", "cause", "actions", "attempted"),
    [
        (_INPUTS["N10"]._replace(failure="route"), "route selection failed", ["route"], True),
        (_INPUTS["N04"]._replace(failure="route", route_active=False), "route selection failed",
         [_KIMI_INSTALL, "route"], True),
        (_INPUTS["N04"]._replace(failure="refresh"), "inventory refresh failed",
         [_KIMI_INSTALL, "route", "inventory"], True),
        (_INPUTS["N04"]._replace(failure="malformed"), "dependencies must be a JSON object",
         [_KIMI_INSTALL, "route", "inventory"], True),
        (_INPUTS["N04"]._replace(failure="source"), "kimi: resolved executable is not owned",
         [_KIMI_INSTALL, "route", "inventory"], True),
        (_INPUTS["N02"]._replace(failure="refresh"), "inventory refresh failed",
         ["route", "inventory"], False),
        (_INPUTS["N17"]._replace(failure="pin"), "digest mismatch", ["pin"], False),
    ],
)
def test_apply_failure_warns_only_after_attempted_changes(
    updater, monkeypatch, tmp_path, capsys, sample, cause, actions, attempted,
):
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    assert updater.main(["--apply"]) == 1
    _assert_failure(json.loads(capsys.readouterr().out), cause, attempted=attempted)
    assert events == ["inventory", *actions]


@pytest.mark.parametrize(("mode", "exit_code"), [("check", 0), ("apply", 1)])
def test_sentence_period_does_not_trigger_an_npm_reinstall(
    updater, monkeypatch, tmp_path, capsys, mode, exit_code,
):
    sample = _Observation("2.1.0+abc.1", "Claude Code version 2.1.0+abc.1.", "2.1.0", "claude")
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    assert updater.main([f"--{mode}"]) == exit_code
    report = json.loads(capsys.readouterr().out)
    assert events == (["inventory"] if mode == "check" else ["inventory", "route", "inventory"])
    for phase in ("before", "after"):
        entry = report[phase]["claude"]
        assert entry["command_version"] == sample.banner
        assert entry["version_status"] == "build-unverified" and entry["current"] is False


@pytest.mark.parametrize(
    ("sample", "package"),
    [
        (_Observation("1.2.3", "Claude Code 1.2.3.4", "1.2.3", "claude"),
         "@anthropic-ai/claude-code@latest"),
        (_Observation("2.0.0+b5", "gemini 2.0.0+b5_dirty", "2.0.0", "gemini"),
         "@google/gemini-cli@latest"),
    ],
)
def test_apply_repairs_incomplete_banner_matches(
    updater, monkeypatch, tmp_path, capsys, sample, package,
):
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    assert updater.main(["--apply"]) == 0
    report = json.loads(capsys.readouterr().out)
    before = report["before"][sample.reviewer]
    assert before["version_status"] == "mismatch" and before["current"] is False
    assert (before["installed"], before["command_version"], before["latest"]) == (
        sample.installed, sample.banner, sample.registry,
    )
    install = (("/bin/npm", "install", "-g", package), None)
    assert events == ["inventory", install, "route", "inventory"]
    after = report["after"][sample.reviewer]
    assert after["installed"] == after["command_version"] == after["latest"] == sample.registry
    assert after["version_status"] == "current" and after["current"] is True


def test_ineffective_install_explains_inventory_and_executable_disagreement(
    updater, monkeypatch, tmp_path, capsys,
):
    sample = _Observation("1.2.3+B", "claude 1.2.3+b", "1.2.3", "claude", unchanged=True)
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    assert updater.main(["--apply"]) == 1
    report = json.loads(capsys.readouterr().out)
    install = (("/bin/npm", "install", "-g", "@anthropic-ai/claude-code@latest"), None)
    assert events == ["inventory", install, "route", "inventory"]
    entry = report["after"]["claude"]
    assert entry["version_status"] == "mismatch" and entry["current"] is False
    assert all(word in entry["reason"] for word in ("mismatch", "inventory", "executable"))
    assert "claude" in report["error"] and entry["reason"] in report["error"]


@pytest.mark.parametrize("mode", ["check", "apply"])
@pytest.mark.parametrize(
    ("reviewer", "banner", "version", "source"),
    [
        ("kimi", "Node v20.1.0 kimi 1.2.3", "1.2.3", "npm"),
        ("kimi", "Built 2024.01.02 kimi 1.2.3", "1.2.3", "npm"),
        ("kimi", "kimi 1.2.3 Node v20.1.0", "1.2.3", "npm"),
        ("kimi", "sdk 8.2.3 Kimi - 2.3.4", "2.3.4", "npm"),
        ("claude", "2.3.4 (Claude Code)", "2.3.4", "npm"),
        ("codex", "codex 2.0.0 kimi 1.2.3", "2.0.0", "npm"),
        ("kimi", "codex 2.0.0 kimi 1.2.3", "1.2.3", "npm"),
        ("gemini", "Runtime 3.2.1 gemini 1.2.3 Node v20.1.0", "1.2.3", "npm"),
        ("kimi", "Node v20.1.0 kimi 1.0.0", "1.0.0", "native"),
        ("kimi", "kimi.exe-1.2.3", "1.2.3", "npm"),
        ("kimi", "kimi.exe_1.2.3-rc.1\x1b[36m+build.5\x1b[0m", _BUILD, "npm"),
    ],
)
def test_banner_identifies_the_current_tool(
    updater, monkeypatch, tmp_path, capsys, mode, reviewer, banner, version, source,
):
    sample = _Observation(version, banner, version, reviewer, native=source == "native")
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    expected: list[Any] = ["inventory", "pin"] if sample.native else ["inventory"]
    if mode == "apply":
        if sample.native:
            expected.append((("/bin/bash",), _INSTALLER))
        expected.extend(["route", "inventory"])
    for _ in range(2 if mode == "apply" else 1):
        events.clear()
        assert updater.main([f"--{mode}"]) == 0
        report = json.loads(capsys.readouterr().out)
        assert events == expected
        assert report["before"] == report["after"]
        entry = report["before"][reviewer]
        assert (entry["source"], entry["installed"], entry["command_version"], entry["latest"]) == (
            source, version, banner, version,
        )
        assert entry["version_status"] == "current"
        assert entry["current"] is report["all_current"] is True


@pytest.mark.parametrize("mode", ["check", "apply"])
@pytest.mark.parametrize(
    ("sample", "status", "repair"),
    [
        (_Observation("1.2.3", "kimi 1.2.3\x1b[36m+build.5\x1b[0m", "1.2.3"),
         "mismatch", True),
        (_Observation("1.2.3+build.5", "kimi 1.2.3+build.5\x1b[36m.7\x1b[0m", "1.2.3+build.5"),
         "mismatch", True),
        (_Observation("1.2.3+build.5", "kimi 1.2.3+build.5\x1b[36m.7\x1b[0m", "1.2.3"),
         "mismatch", True),
        (_Observation("1.2.3+build.5", "kimi 1.2.3+bu\x1b[1;36mild.5\x1b[m", "1.2.3"),
         "build-unverified", False),
        (_Observation("1.2.3", "kimi \x1b[32m1.2.3\x1b[0m", "1.2.3"), "current", False),
        (_Observation(_BUILD, "kimi 1.2.3-rc.\x1b[38;2;1;2;3m1+build\x1b[0m.5", _BUILD),
         "current", False),
        (_Observation("1.0.0", "gemini-1.0.0", "1.0.0", "gemini"), "current", False),
        (_Observation("1.2.3", "kimi_1.2.3", "1.2.3"), "current", False),
        pytest.param(_Observation("20.1.0", "Node v20.1.0 kimi 1.2.3", "20.1.0"),
                     "mismatch", True, id="inventory-matches-runtime"),
        pytest.param(_Observation("1.2.3", "kimi 1.2.3 kimi 1.2.4", "1.2.3"),
                     "mismatch", True, id="conflicting-targets"),
        pytest.param(_Observation("20.1.0", "Node v20.1.0 kimi 1.2.3.4", "20.1.0"),
                     "mismatch", True, id="malformed-target-after-runtime"),
        pytest.param(_Observation("1.2.3", "kimi.exe-1.2.3.4", "1.2.3"),
                     "mismatch", True, id="four-part-after-dotted-label"),
        pytest.param(_Observation("1.2.3", "kimi.exe1.2.3", "1.2.3"),
                     "mismatch", True, id="unsupported-dotted-join"),
    ],
)
def test_banner_styling_and_delimiters_preserve_complete_identity(
    updater, monkeypatch, tmp_path, capsys, mode, sample, status, repair,
):
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample._replace(unchanged=True))
    applying = mode == "apply"
    assert updater.main([f"--{mode}"]) == int(applying and status != "current")
    report = json.loads(capsys.readouterr().out)
    expected = [_KIMI_INSTALL] if repair else []
    assert events == (["inventory", *expected, "route", "inventory"] if applying else ["inventory"])
    assert report["before"] == report["after"]
    entry = report["before"][sample.reviewer]
    assert (entry["installed"], entry["command_version"], entry["latest"]) == (
        sample.installed, sample.banner, sample.registry,
    )
    assert entry["version_status"] == status
    assert entry["current"] is report["all_current"] is (status == "current")


@pytest.mark.parametrize("mode", ["check", "apply"])
@pytest.mark.parametrize(
    ("installed", "banner", "registry"),
    [
        ("2.3.4", "Kimi version unavailable (runtime 2.3.4)", "2.3.4"),
        ("2.3.4", "sdk 2.3.4 Kimi unavailable", "2.3.4"),
        ("2.3.4", "sdk 2.3.4 kimi-1.2", "2.3.4"),
        ("1.2.3", "kimi release1.2.3", "1.2.3"),
        ("1.2.3", "kimi 1.2.3\x1b[2D+build.5", "1.2.3"),
        ("1.2.3", "kimi 1.2.3\u2060+linux.5", "1.2.3"),
        ("1.2.3+linux", "kimi 1.2.3+linux\u200b.5", "1.2.3"),
        ("1.2.3+linux.5", "kimi 1.2.3+lin\u2060ux.5", "1.2.3+linux.5"),
    ],
)
def test_unreadable_banner_explains_why_a_repair_is_needed(
    updater, monkeypatch, tmp_path, capsys, mode, installed, banner, registry,
):
    sample = _Observation(installed, banner, registry, unchanged=True)
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    applying = mode == "apply"
    assert updater.main([f"--{mode}"]) == int(applying)
    report = json.loads(capsys.readouterr().out)
    expected = ["inventory", _KIMI_INSTALL, "route", "inventory"] if applying else ["inventory"]
    assert events == expected
    assert report["before"] == report["after"]
    entry = report["after"]["kimi"]
    assert (entry["installed"], entry["command_version"], entry["latest"]) == (
        installed, banner, registry,
    )
    assert entry["version_status"] == "mismatch"
    assert entry["current"] is report["all_current"] is False
    reason = entry["reason"]
    assert "executable" in reason and "version" in reason
    assert any(word in reason for word in ("read", "parse", "recogniz", "valid"))
    if applying:
        assert reason in report["error"]


@pytest.mark.parametrize(("release", "different"), [("1.1.0", True), ("1.0.0", False)])
def test_missing_build_confirmation_does_not_hide_a_release_mismatch(
    updater, monkeypatch, tmp_path, capsys, release, different,
):
    sample = _Observation("1.0.0+b1", f"codex {release}", release, "codex", unchanged=True)
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    assert updater.main(["--apply"]) == 1
    report = json.loads(capsys.readouterr().out)
    install = (("/bin/npm", "install", "-g", _CODEX), None)
    assert events == ["inventory", install, "route", "inventory"]
    reason = report["after"]["codex"]["reason"]
    assert "build" in reason and "confirm" in reason and "executable" in reason
    assert ("release" in reason and ("differ" in reason or "mismatch" in reason)) is different
    assert reason in report["error"]


def test_qwen_rewrite_preserves_an_unrelated_escaped_surrogate_after_install(
    updater, monkeypatch, tmp_path, capsys,
):
    sample = _INPUTS["N04"]._replace(route_active=False)
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    settings = updater._qwen_settings_path()
    original = json.loads(settings.read_bytes())
    original["unrelated"] = "keep\ud800"
    settings.write_text(json.dumps(original, ensure_ascii=True), encoding="ascii")
    assert updater.main(["--apply"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert events == ["inventory", _KIMI_INSTALL, "route", "inventory"]
    assert report["after"]["qwen"]["openrouter_route"]["active"] is True
    assert json.loads(settings.read_text(encoding="utf-8"))["unrelated"] == original["unrelated"]
    assert not list(settings.parent.glob(".settings.gnd-*"))


def test_qwen_serialization_failure_after_install_preserves_settings_and_warns(
    updater, monkeypatch, tmp_path, capsys,
):
    sample = _INPUTS["N04"]._replace(route_active=False)
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    settings = updater._qwen_settings_path()
    original = settings.read_bytes()
    dump = json.dump

    def fail_settings_dump(document, stream, **kwargs):
        if Path(stream.name).parent == settings.parent:
            stream.write("{")
            raise ValueError("settings serialization failed")
        return dump(document, stream, **kwargs)

    monkeypatch.setattr(updater.json, "dump", fail_settings_dump)
    assert updater.main(["--apply"]) == 1
    _assert_failure(json.loads(capsys.readouterr().out), "settings serialization failed")
    assert events == ["inventory", _KIMI_INSTALL, "route"]
    assert settings.read_bytes() == original
    assert not list(settings.parent.glob(".settings.gnd-*"))


def test_refresh_failure_warns_when_qwen_route_changed_since_preflight(
    updater, monkeypatch, tmp_path, capsys,
):
    sample = _INPUTS["N02"]._replace(failure="refresh")
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    select = updater._select_qwen_openrouter

    def deactivate_then_select():
        assert updater._qwen_openrouter_status()["active"] is True
        _write_qwen_settings(updater._qwen_settings_path())
        return select()

    monkeypatch.setattr(updater, "_select_qwen_openrouter", deactivate_then_select)
    assert updater.main(["--apply"]) == 1
    _assert_failure(json.loads(capsys.readouterr().out), "inventory refresh failed")
    assert events == ["inventory", "route", "inventory"]
    assert updater._qwen_openrouter_status()["active"] is True


def test_unverified_qwen_build_keeps_its_reason_after_route_selection(
    updater, monkeypatch, tmp_path, capsys,
):
    sample = _Observation(_BUILD, f"qwen {_BUILD}", _RC, "qwen", route_active=False)
    events, _ = _offline_panel(updater, monkeypatch, tmp_path, sample)
    assert updater.main(["--apply"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert events == ["inventory", "route", "inventory"]
    for phase, active in (("before", False), ("after", True)):
        qwen = report[phase]["qwen"]
        assert qwen["version_status"] == "build-unverified" and qwen["current"] is False
        assert qwen["openrouter_route"]["active"] is active
        assert "npm" in qwen["reason"] and "build" in qwen["reason"]
        assert ("route is inactive" in qwen["reason"]) is not active
    assert "qwen" in report["error"] and report["after"]["qwen"]["reason"] in report["error"]


def test_verification_error_explains_each_unresolved_reviewer(
    updater, monkeypatch, tmp_path, capsys,
):
    sample = _INPUTS["N05"]._replace(unchanged=True)
    _offline_panel(updater, monkeypatch, tmp_path, sample)
    assert updater.main(["--apply"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert "codex" in report["error"] and "mismatch" in report["error"]
    assert "gemini" in report["error"] and report["after"]["gemini"]["reason"] in report["error"]


def test_large_build_identity_is_bounded(tmp_path: Path) -> None:
    probe = """
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import update_harnesses as updater

root = Path(sys.argv[2])
package = updater.HARNESSES[0].npm_package
cli = root / package / "cli"
cli.parent.mkdir(parents=True)
cli.touch()
updater.shutil.which = lambda command: str(cli) if command == "claude" else None
version = "1.2.3+" + "a" * (64 * 1024)
updater._command_version = lambda _: version
for latest, expected in [("1.2.3", "build-unverified"), (version, "current"),
                         (version[:-1] + "b", "mismatch")]:
    updater._npm_latest = lambda *_: latest
    entry = updater._snapshot("npm", root, {package: version})["claude"]
    assert entry["version_status"] == expected
assert updater._normalized_version("1.2.3+" + "x." * 32768 + ".tail") is None
assert updater._normalized_version("9" * 65536 + ".2.3_dirty 4.5.6") is None
"""
    subprocess.run([sys.executable, "-IB", "-c", probe, str(SCRIPT.parent), str(tmp_path)],
                   timeout=5, check=True)
