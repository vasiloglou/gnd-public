"""Authenticated phase deltas; historical source/query evidence stays immutable."""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / '.gnd-planning/milestones/pyrel-applications/evidence'
PHASES = ['PA1', 'PA2', 'PA3', 'PA4', 'PA5R']
QUERY_SUCCESSORS = [
    ROOT / '.gnd-planning/milestones/incremental-evaluation/evidence/IE3/query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-guardrails/evidence/MG2/query-successor.json',
    ROOT / '.gnd-planning/milestones/rule-check-adoption/evidence/RC2/query-successor.json',
    ROOT / '.gnd-planning/milestones/report-output-fidelity/evidence/ROF3/query-successor.json',
    ROOT / '.gnd-planning/milestones/release-0.3.0/evidence/RN0/query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-11-11-query-budget-headroom/query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-clauses/evidence/GC2/query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-clauses/evidence/GC3/query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-clauses/evidence/GC4/query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-identity/evidence/main-integration/query-successor.json',
    ROOT / '.gnd-planning/milestones/growth-round-outcomes/evidence/GO2/query-successor.json',
    ROOT / '.gnd-planning/milestones/refactoring-followups/evidence/F3/query-successor.json',
    ROOT / '.gnd-planning/milestones/duckdb-rule-checking/evidence/DB2/binding-shape-successor.json',
    ROOT / '.gnd-planning/milestones/bounded-graph-paths/evidence/GP2/query-successor.json',
    ROOT / '.gnd-planning/milestones/model-query-migration/evidence/MQ2/query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-12-02-linux-ci/admission-query-successor.json',
    ROOT / 'tests/fixtures/ontology-from-questions/successors/query-successor.json',
    ROOT / 'tests/fixtures/questions-feedback/phase-4/query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/pyrel/phase-1/query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/integration/souffle-query-successor.json',
    ROOT / 'tests/fixtures/rule_backends/phase-2/query-successor.json',
    ROOT / 'tests/fixtures/rule_backends/phase-3/query-successor.json',
]


def authenticated(name, predecessor, phase):
    data = json.loads((EVIDENCE / phase / name).read_text())
    assert data['schema_version'] == 1 and data['reason']
    assert data['predecessor'] == predecessor.relative_to(ROOT).as_posix()
    assert data['predecessor_sha256'] == hashlib.sha256(predecessor.read_bytes()).hexdigest()
    return data


def delta(rows, data):
    def counted(values):
        result = Counter()
        for row in values:
            assert len(row) == 4 and type(row[3]) is int and row[3] > 0
            key = tuple(row[:3])
            assert all(isinstance(value, str) for value in key) and key not in result
            result[key] = row[3]
        return result
    result = counted(rows)
    removed, added = counted(data['removed']), counted(data['added'])
    assert not (removed.keys() & added.keys())
    for key, count in removed.items():
        assert result[key] >= count
        result[key] -= count
        if not result[key]:
            del result[key]
    result.update(added)
    assert len(result) == data['result_distinct_rows']
    assert sum(result.values()) == data['result_occurrences']
    return [list(key) + [count] for key, count in sorted(result.items())]


def query_policy(predecessor):
    policy = json.loads(predecessor.read_text())
    paths = [EVIDENCE / phase / 'query-successor.json' for phase in PHASES] + QUERY_SUCCESSORS
    for path in paths:
        data = json.loads(path.read_text())
        assert data['schema_version'] == 1 and data['reason']
        assert data['predecessor'] == predecessor.relative_to(ROOT).as_posix()
        assert data['predecessor_sha256'] == hashlib.sha256(predecessor.read_bytes()).hexdigest()
        rows = [[r['path'], r['owner'], r['expression'], r['count']] for r in policy['rows']]
        reasons = {(r['path'], r['owner'], r['expression']): r['reason'] for r in policy['rows']}
        for row in data['added']:
            reasons[tuple(row[:3])] = data['reason']
        policy['rows'] = [dict(zip(['path', 'owner', 'expression', 'count'], row, strict=True),
                               reason=reasons[tuple(row[:3])]) for row in delta(rows, data)]
        policy['original_attribute_get_metric']['current'] = data['original_metric_current']
        predecessor = path
    return policy


#: Later authenticated dynamic-query deltas, outside the PyRel application phases.
DYNAMIC_SUCCESSORS = [
    ROOT / '.gnd-planning/maintenance/2026-10-17-main-ci-repair/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/incremental-evaluation/evidence/IE1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/incremental-evaluation/evidence/IE2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/incremental-evaluation/evidence/IE3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/incremental-evaluation/evidence/IE4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/incremental-evaluation/evidence/IE5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/IK1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/IK2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/IK4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/IK3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/IK5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/IK6/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/close/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/induced-knowledge/evidence/evolve-loading/dynamic-query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-10-27-carried-defects/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-learners/evidence/IL1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-learners/evidence/IL2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-learners/evidence/IL5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-learners/evidence/IL3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-learners/evidence/IL4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-learners/evidence/IL-close/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-import-hardening/evidence/IH0/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-import-hardening/evidence/IH1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ilp-import-hardening/evidence/IH2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/derivation-why-not/evidence/WN-merge/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/why-not-near-misses/evidence/NM1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/why-not-near-misses/evidence/NM2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/why-not-near-misses/evidence/close-followups/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-guardrails/evidence/MG1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-guardrails/evidence/MG2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-guardrails/evidence/MG3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-guardrails/evidence/MG4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-guardrails/evidence/MG5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-guardrails/evidence/close/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/composition-and-type-induction/evidence/CT2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/composition-and-type-induction/evidence/CT3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/composition-and-type-induction/evidence/CT4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/composition-and-type-induction/evidence/close/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/composition-and-type-induction/evidence/rulings/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/type-induction-skills/evidence/TS1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/type-induction-skills/evidence/TS2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-11-06-main-ci-repair/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/rule-check-adoption/evidence/RC1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/rule-check-adoption/evidence/RC2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/rule-check-adoption/evidence/RC3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/rule-check-adoption/evidence/RC4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/rule-check-adoption/evidence/RC5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/report-output-fidelity/evidence/ROF1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/report-output-fidelity/evidence/ROF2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/report-output-fidelity/evidence/ROF3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/rule-check-followups/evidence/FU5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/report-output-fidelity/evidence/ROF4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/unattended-model-growth/evidence/UG2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/unattended-model-growth/evidence/UG3a/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/unattended-model-growth/evidence/UG3b/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-composition/evidence/MC1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-composition/evidence/MC2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-composition/evidence/MC3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/release-0.3.0/evidence/RN0/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-workflows/evidence/GW0/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-workflows/evidence/GW2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-authoring/evidence/GA1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-authoring/evidence/GA2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-authoring/evidence/GA3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-clauses/evidence/GC1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-clauses/evidence/GC2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-clauses/evidence/GC3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/guarded-rule-clauses/evidence/GC4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-identity/evidence/main-integration/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-interop/evidence/LX1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-interop/evidence/LX2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-interop/evidence/LX3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-interop/evidence/LX3/review-dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-interop/evidence/LX4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-depth/evidence/LD2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/literature-depth/evidence/LD2/review-dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/pyrel-rules-coverage/evidence/RP1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/pyrel-rules-coverage/evidence/RP3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/pyrel-rules-coverage/evidence/RP4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/pyrel-rules-coverage/evidence/close/dynamic-query-successor.json',
    # AC1's delta, re-chained after pyrel-rules-coverage at the main integration (AC1's own file is history)
    ROOT / '.gnd-planning/milestones/aggregate-count-certificates/evidence/main-integration/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/growth-round-outcomes/evidence/GO2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/growth-round-outcomes/evidence/GO3-GO5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ossie-relational-bundle/evidence/OB2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ossie-relational-bundle/evidence/OB3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ossie-relational-bundle/evidence/OB4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/ossie-relational-bundle/evidence/close-followups/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/refactoring-followups/evidence/F5/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/compact-growth-context/evidence/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-document-growth/evidence/CG1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-document-growth/evidence/CG2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-document-growth/evidence/CG3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/python-snapshot-evaluation/evidence/PS1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/python-snapshot-evaluation/evidence/PS2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/python-snapshot-evaluation/evidence/PS3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/duckdb-rule-checking/evidence/DB1/query-successor.json',
    ROOT / '.gnd-planning/milestones/duckdb-rule-checking/evidence/DB1/review-query-successor.json',
    ROOT / '.gnd-planning/milestones/duckdb-rule-checking/evidence/DB2/query-successor.json',
    ROOT / '.gnd-planning/milestones/duckdb-rule-checking/evidence/DB3/disclosure-registry-successor.json',
    ROOT / '.gnd-planning/milestones/model-and-population-authoring/evidence/MA3/dynamic-reader-successor.json',
    ROOT / '.gnd-planning/milestones/model-and-population-authoring/evidence/MA4/dynamic-reader-successor.json',
    ROOT / '.gnd-planning/milestones/bounded-graph-paths/evidence/GP1/dynamic-reader-successor.json',
    ROOT / '.gnd-planning/milestones/bounded-graph-paths/evidence/GP2/dynamic-reader-successor.json',
    ROOT / '.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA1/cache-query-successor.json',
    ROOT / '.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA2/guarded-query-successor.json',
    ROOT / '.gnd-planning/milestones/input-and-evidence-portability/evidence/EP3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-query-migration/evidence/MQ2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/amie-functional-variables/evidence/AF1/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/experiment-registry/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/growth-rows/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/numeric-join/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/consolidation/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-model-consolidation/evidence/CC1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-model-consolidation/evidence/CC2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-model-consolidation/evidence/CC3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-model-consolidation/evidence/CC3/reviewed-types/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-model-consolidation/evidence/CC3/reviewed-measurements/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/cross-model-consolidation/evidence/CC3/fable-final-review/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/consolidation/widening-query-successor.json',
    ROOT / 'tests/fixtures/consolidation/reviewed-widening-query-successor.json',
    ROOT / 'tests/fixtures/consolidation/widening-coverage-query-successor.json',
    ROOT / 'tests/fixtures/consolidation/seed-scope-query-successor.json',
    ROOT / 'tests/fixtures/consolidation/merge-sanity-query-successor.json',
    ROOT / '.gnd-planning/milestones/authored-model-consolidation/evidence/AC2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/authored-model-consolidation/evidence/AC3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1/publication-query-reconciliation.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1-review/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1-subtypes/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG2-review/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG3-review/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG4-review/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/PR399/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-growth-feedback/evidence/GF1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-growth-feedback/evidence/GF3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/extraction-growth-feedback/evidence/GF4/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/model-growth-and-consolidation/evidence/MGC2/dynamic-query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-12-02-linux-ci/dynamic-query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-12-02-linux-ci/admission-dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/nested-includes/evidence/NI3/dynamic-query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-12-03-hosted-ci/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/souffle_integer/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/ontology-from-questions/successors/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/questions-feedback/phase-2/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/questions-feedback/phase-3/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/questions-feedback/phase-4/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/questions-feedback/phase-5/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/questions-feedback/phase-6/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/questions-feedback/phase-7/dynamic-query-successor.json',
    ROOT / '.gnd-planning/maintenance/2026-12-15-integrated-ci/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/prepared_derivations/phase-2/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/prepared_derivations/phase-3/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/phase-2/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-1/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-2/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-3/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-4/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-5/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-6/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-7/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/integration/pyrel-dynamic-query-successor.json',
    ROOT / 'tests/fixtures/derivation_backends/integration/souffle-dynamic-query-successor.json',
    ROOT / 'tests/fixtures/rule_backends/phase-1/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/rule_backends/phase-2/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/rule_backends/phase-3/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/recovery/issue-460-dynamic-query-successor.json',
    ROOT / 'tests/fixtures/ontology-from-questions/successors/rekey-dynamic-query-successor.json',
    ROOT / 'tests/fixtures/ontology-from-questions/successors/restructure-rows-dynamic-query-successor.json',
    ROOT / 'tests/fixtures/ontology-from-questions/successors/appended-rows-dynamic-query-successor.json',
    ROOT / 'tests/fixtures/ontology-from-questions/successors/consolidation-history-dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/trace-audit/evidence/phase-1/dynamic-query-successor.json',
    ROOT / '.gnd-planning/milestones/trace-audit/evidence/phase-2/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/runtime_gate/dynamic-query-successor.json',
    ROOT / 'tests/fixtures/runtime_gate/review-dynamic-query-successor.json',
]


def dynamic_rows(rows, predecessor):
    for phase in PHASES:
        rows = delta(rows, authenticated('dynamic-query-successor.json', predecessor, phase))
        predecessor = EVIDENCE / phase / 'dynamic-query-successor.json'
    for path in DYNAMIC_SUCCESSORS:
        data = json.loads(path.read_text())
        assert data['schema_version'] == 1 and data['reason']
        assert data['predecessor'] == predecessor.relative_to(ROOT).as_posix()
        assert data['predecessor_sha256'] == hashlib.sha256(predecessor.read_bytes()).hexdigest()
        rows = delta(rows, data)
        predecessor = path
    return rows


def rendered_bytes(expected, predecessor):
    for phase in PHASES:
        data = authenticated('pyrel-successor.json', predecessor, phase)
        assert data['before'] == expected
        expected = data['after']
        predecessor = EVIDENCE / phase / 'pyrel-successor.json'
    return expected
