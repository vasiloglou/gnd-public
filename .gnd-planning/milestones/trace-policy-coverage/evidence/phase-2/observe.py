"""Write observed.json: every case's expected and actual verdicts, and the gap counts. Run from the repository root."""
import collections, json, pathlib, sys, tempfile
sys.path.insert(0, "tests")
import test_trace_policy_baseline as t

rows = []
with tempfile.TemporaryDirectory() as folder:
    for case in [*t.CASES["cases"], *t.CASES["histories"]]:
        facts = ({**t.CASES["base"], **case["facts"]} if "facts" in case else
                 t.history_rows(t.HISTORIES[case["history"]], case.get("cabin") == "original"))
        seen = t.run(pathlib.Path(folder), facts, case.get("uncovered", ()))
        rows.append({"id": case["id"], "expected": {"fail": case["fails"], "unchecked": case.get("unchecked", [])},
                     "actual": {kind: t.grouped(seen, kind) for kind in ("fail", "unchecked", "vacuous")},
                     "gap": case.get("gap")})
agree = sum(r["expected"] == {k: r["actual"][k] for k in ("fail", "unchecked")} for r in rows)
gaps = dict(collections.Counter(r["gap"] for r in rows if r["gap"]))
out = pathlib.Path(__file__).with_name("observed.json")
out.write_text('{"agree": %d, "cases": %d, "gaps": %s, "rows": [\n%s\n]}\n' % (
    agree, len(rows), json.dumps(gaps), ",\n".join(json.dumps(r) for r in rows)))
print(agree, "of", len(rows), "agree;", gaps)
