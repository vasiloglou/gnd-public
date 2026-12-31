"""GND's installed planning reader and the contributor tooling share one catalog."""
from pathlib import Path

from scripts import components_index as index

ROOT = Path(__file__).resolve().parents[1]


def test_contributor_and_plugin_settings_agree():
    settings = index.load_settings(ROOT / ".devtools/components_index.settings.json")
    assert settings == index.load_settings(ROOT / "scripts/components_index.settings.json")
    assert settings["count_extra_dirs"]
    assert {"tools", "scripts", "examples", ".gnd-planning/maintenance"} <= set(settings["extra_source_dirs"])


def test_catalog_has_probes_for_each_counted_component():
    entries = index.read_components(ROOT)
    missing, _ = index.coverage(ROOT, entries)
    assert not missing
    modules = index.counted_modules(ROOT)
    assigned = {entry["id"] for entry in entries if any(index.covers(entry, path) for path in modules)}
    proof = index.read_proof((ROOT / index.BASE / "verification.json").read_bytes())
    assert proof is not None
    assert {case["component"] for case in proof["cases"]} == assigned
    for case in proof["cases"]:
        assert case["observed_positive"][:1] == [case["component"]]
        assert not case["observed_negative"]
