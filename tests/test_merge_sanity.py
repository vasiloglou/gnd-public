"""Exercise lazy evidence tracing at the installed skill's public entry point."""

import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
from decimal import Decimal
from importlib.resources import files

import pytest
from test_consolidation_publication import (
    FIXTURE,
    approve_and_publish,
    issue_review,
    json_file,
    scenario,
)


def trace(dest, binding, *options, customer=False):
    script = files("gnd").joinpath("skills/gnd-merge-sanity/scripts/trace_row.py")
    run = subprocess.run(
        [
            sys.executable,
            script,
            dest,
            binding["target_fact"],
            str(binding["target_row"]),
            *options,
        ],
        capture_output=True,
        env={**os.environ, "GND_DISCLOSURE": "customer" if customer else "internal"},
        check=False,
    )
    return run.returncode, json.loads(run.stdout)


def test_trace_published_row_and_detect_a_bad_merge(tmp_path, capsys):
    dest = tmp_path / "published"
    approve_and_publish(capsys, issue_review(tmp_path, capsys), dest, tmp_path)
    entry, binding = next(
        (entry, binding)
        for entry in json_file(dest / "occurrences.json")
        for binding in entry["bindings"]
        if entry["span"] and not binding.get("identity") and not binding.get("source_membership")
    )
    originals = ("--source", FIXTURE / "A.json", "--source", FIXTURE / "B.json")
    documents = ("--document", FIXTURE / "A.txt", "--document", FIXTURE / "B.txt")
    def published_files():
        return {p.relative_to(dest): p.read_bytes() for p in dest.rglob("*") if p.is_file()}

    before = published_files()
    code, result = trace(dest, binding, *originals, *documents)
    assert published_files() == before
    assert code == 0, result
    assert result["evidence"]
    for witness in result["evidence"]:
        assert witness["association"] == "role-binding"
        assert witness["source_row_checked"]
        assert witness["original"] == witness["reconstructed"]
        assert (
            hashlib.sha256(witness["excerpt"].encode()).hexdigest()
            == witness["span"]["excerpt_sha256"]
        )
    assert not result["exceptions"]
    code, partial = trace(dest, binding, "--limit", "1")
    assert code == 0 and len(partial["evidence"]) == 1
    assert not partial["evidence"][0]["source_row_checked"]
    assert "excerpt" not in partial["evidence"][0]
    code, redacted = trace(dest, binding, customer=True)
    assert code == 3 and "customer" in redacted["reason"] and "target" not in redacted

    # Simulate a publication whose recorded bytes are authentic but whose mapped value is wrong.
    path = dest / "population.json"
    pop = json_file(path)
    target = pop["facts"][binding["target_fact"]][binding["target_row"]]
    key = binding["target_role"]
    target[key] = (
        target[key] + 1 if isinstance(target[key], (int, float)) else target[key] + "-other"
    )
    path.write_text(json.dumps(pop))
    code, corrupt = trace(dest, binding, *originals)
    assert code == 3 and "digest mismatch" in corrupt["reason"]
    receipt_path = dest / "receipt.json"
    receipt = json_file(receipt_path)
    receipt["files"]["population.json"] = hashlib.sha256(path.read_bytes()).hexdigest()
    receipt_path.write_text(json.dumps(receipt))
    code, stale = trace(dest, binding, "--receipt-sha256", result["receipt_sha256"])
    assert code == 3 and "revision" in stale["reason"]
    code, conflict = trace(dest, binding, *originals)
    assert code == 2, conflict
    witness = next(w for w in conflict["exceptions"] if w["origin"] == entry["origin"])
    assert (witness["fact"], witness["row"]) == (entry["fact"], entry["row"])
    role = binding["source_role"]
    assert witness["original"][role] != witness["reconstructed"][role] == target[key]


def test_trace_follows_all_pages_and_verifies_original_citation(tmp_path, capsys):
    dest = tmp_path / "published"
    approve_and_publish(capsys, issue_review(tmp_path, capsys), dest, tmp_path)
    attr_path = dest / "verbalization/attributions.json"
    attrs = json_file(attr_path)
    shared = next(a for a in attrs if len(a["source_occurrences"]) > 1)
    options = ("--source", FIXTURE / "A.json", "--source", FIXTURE / "B.json")
    witnesses = []
    offset = 0
    while offset is not None:
        code, page = trace(dest, shared, *options, "--offset", str(offset), "--limit", "1")
        assert code == 0, page
        witnesses.extend(page["evidence"])
        offset = page["next_offset"]
    assert [(w["origin"], w["fact"], w["row"], w["span_index"]) for w in witnesses] == [
        (w["origin"], w["fact"], w["row"], w["span_index"]) for w in shared["source_occurrences"]
    ]

    # Substitute another genuine passage in both published lineage records.
    # Only the original model can tell these otherwise consistent records are wrong.
    occurrence_path = dest / "occurrences.json"
    occurrences = json_file(occurrence_path)
    witness = shared["source_occurrences"][0]
    original = next(
        e
        for e in occurrences
        if all(e[k] == witness[k] for k in ("origin", "fact", "row", "span_index"))
    )
    different = next(
        e["span"]
        for e in occurrences
        if e["origin"] == original["origin"] and e["span"] and e["span"] != original["span"]
    )
    witness["span"] = original["span"] = different
    receipt_path = dest / "receipt.json"
    receipt = json_file(receipt_path)
    for path, data in [(attr_path, attrs), (occurrence_path, occurrences)]:
        path.write_text(json.dumps(data))
        receipt["files"][path.relative_to(dest).as_posix()] = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
    receipt_path.write_text(json.dumps(receipt))
    code, invalid = trace(dest, shared, *options)
    assert code == 3 and "original row locator" in invalid["reason"]


def test_trace_published_fractional_measurement(tmp_path, capsys):
    fixture = FIXTURE.parents[1] / "CC3/equal-percentage"
    shutil.copy(fixture / "seed.json", tmp_path)
    inputs = []
    for name in ("P.json", "Q.json"):
        source = json_file(fixture / name)
        percentage = next(obj for obj in source["object_types"] if obj["id"] == "percentage")
        percentage["primitive"] = "Float"
        source["fact_types"][0]["sample_population"][0]["value"] = 82.78
        path = tmp_path / name
        path.write_text(json.dumps(source))
        inputs.append(path)
    args, choices, _ = scenario(tmp_path, capsys, "equal-percentage", use_inputs=inputs)
    keyfile = tmp_path / "keys.json"
    keyfile.write_text(json.dumps(choices))
    dest = tmp_path / "published"
    approve_and_publish(capsys, [*args, "--publication-choices", keyfile], dest, tmp_path)
    binding = next(
        binding
        for entry in json_file(dest / "occurrences.json")
        for binding in entry["bindings"]
        if binding["source_role"] == "value"
    )
    code, result = trace(dest, binding, "--source", inputs[0], "--source", inputs[1])
    assert code == 0, result
    assert all(w["original"]["value"] == 82.78 for w in result["evidence"])


@pytest.mark.parametrize(
    ("left", "right", "equal"),
    [
        (Decimal("60.00"), 60, True),
        (Decimal("1e-5"), 0.00001, True),
        (Decimal("82.78000000000000000000000000001"), 82.78, False),
        (Decimal("9007199254740993.0"), 9007199254740992, False),
        (Decimal("1.0"), True, False),
        (Decimal("1.0"), "1.0", False),
        ({"parts": [Decimal("0.1")]}, {"parts": [0.1]}, True),
    ],
)
def test_trace_wire_value_identity(left, right, equal):
    script = files("gnd").joinpath("skills/gnd-merge-sanity/scripts/trace_row.py")
    key = runpy.run_path(str(script))["_wire_key"]
    assert (key(left) == key(right)) == equal
