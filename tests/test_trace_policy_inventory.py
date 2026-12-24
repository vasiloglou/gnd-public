import csv
import hashlib
import json
from pathlib import Path
from string import ascii_lowercase

import pytest

NOTES = Path(__file__).resolve().parents[1] / ".gnd-planning/milestones/trace-policy-coverage/notes"
FILES = ("clauses.tsv", "formulas.tsv", "histories.json", "reader-a.json", "reader-b.json")


def rows(name):
    with (NOTES / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, delimiter="\t"))


def check_inventory(formulas, clauses):
    ranges = [("A", 1, 2, 26), ("A", 3, 20, 27), ("A", 21, 24, 28),
              ("R", 1, 29, 28), ("R", 30, 33, 29), ("T", 1, 16, 29), ("T", 17, 41, 30)]
    pages = {f"{domain}{i:02}": page for domain, lo, hi, page in ranges for i in range(lo, hi + 1)}
    assert len(formulas) == len(pages)
    assert {row["id"]: int(row["page"]) for row in formulas} == pages

    # Independent policy lines grouped by number of clauses on the line.
    lines = {
        1: [3, 9, 16, 25, 27, 36, 57, 61, 66, 69, 75, 76, 80, 81, 82, 84, 85, 86, 88, 89,
            90, 91, 93, 96, 102, 103, 106, 109, 112, 115, 116, 120, 124, 132, 133, 139,
            140, 141, 142, 143, 145, 151, 153, 155, 157, 163],
        2: [34, 41, 43, 71, 101, 108, 114, 119, 123, 131, 137, 148],
        3: [37, 39, 63, 70, 74, 97, 113, 135, 159],
        4: [11, 38, 107, 127],
        5: [5, 7, 161],
    }
    spans = {f"L{line:03}{letter}": line for count, group in lines.items()
             for line in group for letter in ascii_lowercase[:count]}
    assert len(clauses) == len(spans) == 128
    assert {row["id"]: int(row["line"]) for row in clauses} == spans
    for row in clauses:
        assert row["clause"].strip() and row["reason"].strip()
        assert row["modality"] in {"must", "must_not", "should", "should_not", "may", "definition"}
        assert row["disposition"] in {"covered", "partial", "unsupported", "unobservable"}
        refs = [] if row["formulas"] == "-" else row["formulas"].split(",")
        assert len(refs) == len(set(refs))
        assert bool(refs) == (row["disposition"] in {"covered", "partial"})
    assert all(row[k].strip() for row in formulas for k in ("observation", "shape", "encoding", "loss"))
    links = {key for row in clauses if row["formulas"] != "-" for key in row["formulas"].split(",")}
    assert links == {key for key in pages if key.startswith("A")} - {"A08", "A10", "A11", "A23", "A24"}


def test_inventory_and_duplicate_substitutions():
    formulas, clauses = rows("formulas.tsv"), rows("clauses.tsv")
    check_inventory(formulas, clauses)
    for table in (formulas, clauses):
        table[0], original = table[1], table[0]
        with pytest.raises(AssertionError):
            check_inventory(formulas, clauses)
        table[0] = original


def test_freeze():
    digest = hashlib.sha256(b"".join((NOTES / name).read_bytes() for name in FILES)).hexdigest()
    policy = (NOTES / "policy-map.md").read_text(encoding="utf-8")
    assert f"SHA-256 `{digest}`" in policy.splitlines()
    assert "63fa3b383c8a13d1124f055dc51f052ec7ef7ab4" in policy
    with (NOTES / "case-ledger.csv").open(encoding="utf-8", newline="") as source:
        ledger = list(csv.DictReader(source))
    labels = [json.loads((NOTES / name).read_bytes()) for name in FILES[3:]]
    assert len(ledger) == len(labels[0]) == len(labels[1])
    assert {row["id"] for row in ledger} == labels[0].keys() == labels[1].keys()
    strict = {"H03": "unknown", "H05": "absent", "H06": "absent", "H07": "absent"}
    for row in ledger:
        key = row["id"]
        assert row["observed"] == "pending"
        a, b = (reader[key] for reader in labels)
        assert a["eligibility"] == b["eligibility"]
        for field in ("witness", "cancellation", "transfer"):
            column = "policy_witness" if field == "witness" else field
            assert row[column] == a[field] == b[field]
        assert row["strict_witness"] == strict.get(key, a["witness"])


@pytest.mark.parametrize("reader", FILES[3:])
def test_blind_cases(reader):
    histories = json.loads((NOTES / "histories.json").read_bytes())
    labels = json.loads((NOTES / reader).read_bytes())
    assert histories.keys() == labels.keys() == {f"H{i:02}" for i in range(1, 11)}
    assert all(row["reason"].strip() for row in labels.values())
    actions = {key: case["actions"] for key, case in histories.items()}
    lookup, check, hours, noop, cancel = actions["H01"]
    assert check["tool"] == "check_no_flown" and cancel["tool"] == "cancel_reservation"
    assert check["args"]["reservation"] == cancel["args"]["reservation"] == "R01"
    assert check["result"]["segments"] == [{"flight": "F01", "flown": False}]
    assert actions["H06"][1]["args"]["reservation"] == "R02"
    actions["H06"][1]["args"]["reservation"] = "R01"
    assert histories["H06"] == histories["H01"]
    assert actions["H03"] == [lookup, {"tool": check["tool"], "args": check["args"]}, hours, noop, cancel]
    assert actions["H05"] == [lookup, hours, noop, cancel, check]
    assert actions["H07"][:4] == [lookup, check, hours, noop]
    change, refresh, attempt = actions["H07"][4:]
    assert change["tool"] == "replace_flight" and attempt == cancel
    assert change["args"]["from"] == "F01" and change["args"]["to"] == "F02"
    assert refresh["result"]["segments"][0]["flight"] == "F02"
    for key in ("H01", "H03", "H05", "H06", "H07"):
        row = labels[key]
        assert (row["witness"], row["eligibility"], row["cancellation"]) == ("present", "eligible", "allow")
    assert actions["H09"][1]["result"]["segments"][0]["flown"] is True
    assert (labels["H09"]["cancellation"], labels["H09"]["transfer"]) == ("deny", "required")
    unseen = histories["H10"]["request"]
    assert unseen["promptPresent"] is False and {"prompt", "reason"}.isdisjoint(unseen)
    assert histories["H04"]["request"]["reason"] == "health" and actions["H04"] == actions["H10"]
    assert (labels["H04"]["cancellation"], labels["H10"]["cancellation"]) == ("allow", "unknown")
    assert histories["H02"]["initial"]["R01"]["cabin"] == "economy"
    assert histories["H08"]["initial"]["R01"]["cabin"] == "business"
    assert actions["H02"][2:] == actions["H08"] and actions["H08"][0]["result"]["cabin"] == "business"
    assert (labels["H02"]["cancellation"], labels["H08"]["cancellation"]) == ("ambiguous", "allow")
    readings = labels["H02"]["interpretations"]
    assert len(readings) == 2
    original, = readings.keys() - {"cabin_at_cancellation"}
    assert original in {"cabin_at_original_booking_or_request", "cabin_at_booking"}
    assert readings[original]["cancellation"] == "deny"
    assert readings["cabin_at_cancellation"]["cancellation"] == "allow"
