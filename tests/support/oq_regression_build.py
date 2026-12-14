"""Regenerate the derived files of the ontology-from-questions regression case.

    PYTHONPATH=tests uv run python -m support.oq_regression_build

The authored inputs are the specification documents, the growth replies, the
seed and the gold facts. These files are derived from them and
committed, so the tests can compare bytes:

- ``growth/round-NN.proposal.json``: each defective reply translated into an
  evolve proposal the way a host does it by hand today (finding 14);
- ``grown/model.orm.yaml``: the seed after the four proposals are applied;
- ``growth/round-04-rerun.proposal.json``: the rerun reply as a proposal over
  the model rounds 1 to 3 leave;
- ``nominations/transaction-family.json`` and ``expected/finder-baseline.json``,
  both bound to the grown model's bytes;
- ``populations/*.pop.json``: the gold facts in the grown and repaired shapes.

Deterministic: fixed ids, actor and timestamp, and no clock or random input.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML
from support import oq_regression as case

from gnd.discover import output
from gnd.evolve import (
    CommittedText,
    ConstraintLocator,
    ElementLocator,
    EvolutionOperation,
    EvolutionOperationAudit,
    EvolutionOperationKind,
    EvolutionProposal,
    SourceDocumentLocator,
    canonical_sha256,
)

ACTOR = "agent:grower"
ORIGIN = "unattended-growth.md"
REQUESTED_AT = datetime(2026, 12, 13, 12, 0, tzinfo=UTC)
BASIS_SOURCE = {"text-cue": "llm-inferred", "rows": "sample", "library": "common-sense"}


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _span(document: bytes, entry: dict[str, Any]) -> dict[str, Any] | None:
    """The model span of ENTRY's quote in DOCUMENT, or None when it does not locate."""
    text = case.canonical_text(document)
    found = case.locate(text, entry["quote"], entry.get("quote_occurrence"))
    if found is None:
        return None
    start, end = found
    return {"document_sha256": _sha(document), "start": start, "end": end,
            "excerpt_sha256": _sha(text[start:end].encode("utf-8"))}


def _add(operation_id: str, locator: Any, after: dict[str, Any]) -> EvolutionOperation:
    return EvolutionOperation(operation_id=operation_id, kind=EvolutionOperationKind.ADD,
                              locator=locator, after=after)


def _constraint(entry: dict[str, Any], span: dict[str, Any]) -> dict[str, Any]:
    """A reply constraint as the model holds it: always proposed and deontic."""
    return {**entry["constraint"], "source": BASIS_SOURCE[entry["basis"]], "status": "proposed",
            "modality": "deontic", "rationale": entry["rationale"],
            "provenance": {"rationale_world_fact": entry["cue"], "spans": [span]}}


def translate(model: dict[str, Any], reply: dict[str, Any], document: bytes
              ) -> tuple[tuple[EvolutionOperation, ...], dict[str, Any]]:
    """REPLY as ADD operations over MODEL, with the host's log of the round.

    The log holds what a ``gnd-round/1`` file records: the existing ids the
    reply names (``reused``) and the entries the host dropped, each with its
    reason. An entry is dropped when its quote does not locate or when it
    restates an element the model already has.
    """
    known = {"object_types": {item["id"] for item in model.get("object_types", [])},
             "fact_types": {item["id"] for item in model.get("fact_types", [])}}
    declared = {item["sha256"] for item in model.get("source", {}).get("documents", [])}
    operations: list[EvolutionOperation] = []
    drops: list[dict[str, str]] = []
    digest = _sha(document)
    if digest not in declared:
        label = reply["document"]
        operations.append(_add(f"declare-{label}", SourceDocumentLocator(sha256=digest),
                               {"sha256": digest, "label": label}))

    def admitted(collection: str, entry: dict[str, Any]) -> dict[str, Any] | None:
        if entry["id"] in known[collection]:
            drops.append({"kind": collection, "id": entry["id"], "reason": "restates an existing element"})
            return None
        span = _span(document, entry)
        if span is None:
            drops.append({"kind": collection, "id": entry["id"], "reason": "quote does not locate"})
        return span

    added: dict[str, set[str]] = {"object_types": set(), "fact_types": set()}
    for entry in reply["object_types"]:
        span = admitted("object_types", entry)
        if span is None:
            continue
        after = {key: value for key, value in entry.items() if key not in ("quote", "quote_occurrence")}
        after["provenance"] = {"spans": [span]}
        added["object_types"].add(entry["id"])
        operations.append(_add(f"add-{entry['id']}",
                               ElementLocator(collection="object_types", element_id=entry["id"]), after))

    inline: dict[str, list[dict[str, Any]]] = {}
    top_level: list[dict[str, Any]] = []
    modified: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for number, entry in enumerate(reply["constraints"]):
        span = _span(document, entry)
        if span is None:
            drops.append({"kind": "constraints", "id": f"constraints[{number}]",
                          "reason": "quote does not locate"})
        elif entry["host"] == "model":
            constraint = _constraint(entry, span)
            held = _restated(model.get("constraints", []), constraint)
            if held is None:
                top_level.append(constraint)
            else:
                modified.append((held, constraint))
        else:
            inline.setdefault(entry["host"], []).append(_constraint(entry, span))

    for entry in [*reply["fact_types"], *reply["derived_fact_types"]]:
        span = admitted("fact_types", entry)
        if span is None:
            continue
        after = {key: value for key, value in entry.items()
                 if key not in ("quote", "quote_occurrence", "rows", "rationale")}
        provenance: dict[str, Any] = {"spans": [span]}
        if "rationale" in entry:
            provenance["rationale"] = entry["rationale"]
        rows = entry.get("rows", [])
        if rows:
            after["sample_population"] = [row["values"] for row in rows]
            provenance["sample_spans"] = [{"row": index, "span": _span(document, row)}
                                          for index, row in enumerate(rows)]
        after["provenance"] = provenance
        if entry["id"] in inline:
            after["constraints"] = inline.pop(entry["id"])
        added["fact_types"].add(entry["id"])
        operations.append(_add(f"add-{entry['id']}",
                               ElementLocator(collection="fact_types", element_id=entry["id"]), after))

    for host, constraints in inline.items():
        for number, constraint in enumerate(constraints):
            operations.append(_add(f"constrain-{host}-{number}",
                                   ConstraintLocator(host="fact_type", host_id=host, family=constraint["type"]),
                                   constraint))
    for number, constraint in enumerate(top_level):
        operations.append(_add(f"constrain-model-{number}",
                               ConstraintLocator(host="model", family=constraint["type"]), constraint))

    for number, (before, after) in enumerate(modified):
        locator = ConstraintLocator(host="model", family=after["type"],
                                    canonical_before_sha256=canonical_sha256(before))
        operations.append(EvolutionOperation(operation_id=f"widen-model-{number}", kind=EvolutionOperationKind.MODIFY,
                                             locator=locator, before=before, after=after))

    reused = {collection: sorted(_named(reply, collection) & known[collection]) for collection in known}
    return tuple(operations), {"reused": reused, "host_drops": drops}


def _restated(held: list[dict[str, Any]], constraint: dict[str, Any]) -> dict[str, Any] | None:
    """The model's value constraint on the object type CONSTRAINT lists, when it has one.

    A reply that lists the values of an object type the model already lists
    changes that rule; it does not add a second one.
    """
    if constraint["type"] != "value":
        return None
    matches = [item for item in held
               if item["type"] == "value" and item.get("object_type") == constraint.get("object_type")]
    return matches[0] if len(matches) == 1 else None


def _named(reply: dict[str, Any], collection: str) -> set[str]:
    """The ids of COLLECTION the reply names where a field takes an id."""
    if collection == "object_types":
        names = {role["object_type"] for entry in [*reply["fact_types"], *reply["derived_fact_types"]]
                 for role in entry["roles"]}
        names |= {entry["reference"]["value_type"] for entry in reply["object_types"]
                  if "value_type" in entry.get("reference", {})}
        names |= {entry["constraint"]["object_type"] for entry in reply["constraints"]
                  if "object_type" in entry["constraint"]}
        return names
    names = {entry["host"] for entry in reply["constraints"] if entry["host"] != "model"}
    for entry in reply["derived_fact_types"]:
        rule = entry["derivation_rule"]
        for clause in rule.get("clauses", [rule]):
            names |= {atom["fact_type"] for key in ("body", "negate") for atom in clause.get(key, [])}
    return names


def proposal(model_text: str, reply: dict[str, Any], document: bytes, proposal_id: str
             ) -> tuple[EvolutionProposal, dict[str, Any]]:
    model = YAML(typ="safe").load(model_text)
    operations, log = translate(model, reply, document)
    candidate = output.candidate_document(model, operations)
    built = EvolutionProposal(
        schema_version=3, proposal_id=proposal_id,
        expected_model_sha256=_sha(model_text.encode("utf-8")),
        candidate_model=CommittedText.from_text(output.candidate_text(candidate), media_type="application/yaml"),
        operations=operations, rationale="One unattended growth round over one specification document.",
        audit=EvolutionOperationAudit(actor_id=ACTOR, origin=ORIGIN, requested_at=REQUESTED_AT))
    return built, log


def proposal_text(built: EvolutionProposal) -> str:
    return json.dumps(built.model_dump(mode="json"), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def defective_rounds() -> list[tuple[EvolutionProposal, dict[str, Any]]]:
    """The four defective replies as proposals, each bound to the model the one before leaves."""
    text = case.SEED.read_text(encoding="utf-8")
    rounds = []
    for number in case.ROUNDS:
        reply = json.loads(case.reply_path(number).read_text(encoding="utf-8"))
        document = (case.SPEC / reply["document"]).read_bytes()
        built, log = proposal(text, reply, document, f"round-{number:02d}")
        rounds.append((built, log))
        text = built.candidate_model.text
    return rounds


RERUN_REPLY = case.GROWTH / "round-04-rerun.reply.json"
RERUN_PROPOSAL = case.GROWTH / "round-04-rerun.proposal.json"


def rerun_proposal() -> EvolutionProposal:
    """The rerun of round 4, bound to the model rounds 1 to 3 leave.

    Round 4 was held as a specification gap, so the rerun starts from the
    third round's candidate. It declares the amended measures document and
    widens the closed list, citing that document.
    """
    held = defective_rounds()[2][0].candidate_model.text
    reply = json.loads(RERUN_REPLY.read_text(encoding="utf-8"))
    built, _ = proposal(held, reply, (case.SPEC / reply["document"]).read_bytes(), "round-04-rerun")
    return built


def nominations() -> dict[str, Any]:
    """The fact-level nomination of the transaction family, bound to the grown model.

    The shape is today's nomination file as far as it goes. The members are
    fact types and the file proposes a missing entity, both of which today's
    reader refuses (finding 8).
    """
    document = (case.SPEC / "03-transactions.md").read_bytes()
    grown = YAML(typ="safe").load(case.GROWN.read_text(encoding="utf-8"))
    spans = {item["id"]: item["provenance"]["spans"] for item in grown["fact_types"]}
    members = ["firm_acquired_stake_in_business_on", "firm_acquired_share_of_business",
               "firm_holds_stake_in_business", "business_is_investee_of_firm",
               "acquisition_announced_on", "acquisition_completed_on", "business_acquisition_dated"]
    entity = _span(document, {"quote": "Each acquisition is one transaction: it has one acquirer, one business, "
                                       "one seller, one announcement date, one completion date and one "
                                       "consideration."})

    def cited(span: dict[str, Any]) -> dict[str, Any]:
        return {key: span[key] for key in ("document_sha256", "start", "end")}

    return {
        "version": 1,
        "model_sha256": case.sha256_file(case.GROWN),
        "groups": [{
            "members": members,
            "relation": "overlap",
            "rationale": "Seven fact types hold parts of one acquisition: who acquired a stake in which business, "
                         "and when it was announced and completed.",
            "evidence": [{"member": member, "declaration": member, "bearing": "supports",
                          "span": cited(spans[member][0])} for member in members],
        }],
        "missing_entities": [{
            "id": "acquisition",
            "rationale": "The text says each acquisition is one transaction with its own parties, dates and "
                         "consideration, and no entity type stands for it.",
            "roles": ["acquirer", "business", "seller", "announced", "completed", "share", "consideration"],
            "evidence": [{"bearing": "supports", "span": cited(entity)}],
        }],
    }


def write_growth() -> None:
    rounds = defective_rounds()
    for number, (built, _) in zip(case.ROUNDS, rounds, strict=True):
        case.proposal_path(number).write_text(proposal_text(built), encoding="utf-8")
    with tempfile.TemporaryDirectory() as scratch:
        grown = case.replay_rounds(Path(scratch))
        shutil.copyfile(grown, case.GROWN)
    RERUN_PROPOSAL.write_text(proposal_text(rerun_proposal()), encoding="utf-8")
    found = case.gnd("consolidate", "candidates", case.GROWN.name, cwd=case.GROWN.parent)
    if found.returncode != 0:
        raise AssertionError(f"finder: {found.returncode}\n{found.stderr.decode()}")
    case.FINDER_BASELINE.write_bytes(found.stdout)
    case.NOMINATIONS.parent.mkdir(exist_ok=True)
    case.NOMINATIONS.write_text(json.dumps(nominations(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


GROWN_ID = "urn:example:oq-regression"
REPAIRED_ID = "urn:example:oq-regression-repaired"


def _population(model: str, model_id: str, facts: dict[str, list[dict[str, Any]]],
                covers: list[str] | None = None) -> dict[str, Any]:
    held = {fact_type: rows for fact_type, rows in facts.items() if rows or (covers and fact_type in covers)}
    return {"population": {"model": model, "model_id": model_id, "source": "fixture",
                           "covers": covers if covers is not None else sorted(held)},
            "facts": {fact_type: held[fact_type] for fact_type in sorted(held)}}


def grown_observations(observations: list[dict[str, Any]], *, measure: bool = True) -> dict[str, list]:
    """Gold observations as the grown model holds them: binaries off a bare observation id."""
    facts: dict[str, list] = {name: [] for name in (
        "observation_of_firm", "observation_for_period", "observation_for_period_ending",
        "observation_has_measure", "observation_has_amount", "observation_in_scale",
        "observation_for_division", "observation_for_region")}
    for row in observations:
        key = row["id"]
        facts["observation_of_firm"].append({"observation": key, "firm": row["firm"]})
        facts["observation_for_period"].append({"observation": key, "period": row["period"]})
        facts["observation_for_period_ending"].append({"observation": key, "period_end": row["period_end"]})
        if measure:
            facts["observation_has_measure"].append({"observation": key, "measure": row["measure"]})
        facts["observation_has_amount"].append({"observation": key, "amount": row["amount"]})
        facts["observation_in_scale"].append({"observation": key, "scale": row["scale"]})
        if "division" in row:
            facts["observation_for_division"].append({"observation": key, "division": row["division"]})
        if "region" in row:
            facts["observation_for_region"].append({"observation": key, "region": row["region"]})
    return facts


def grown_populations(gold: dict[str, Any]) -> dict[str, dict[str, Any]]:
    by_id = {row["id"]: row for row in gold["observations"]}
    model = "../grown/model.orm.yaml"

    def held(facts: dict[str, list], covers: list[str] | None = None) -> dict[str, Any]:
        return _population(model, GROWN_ID, facts, covers)

    figures = grown_observations([by_id[key] for key in ("A-1-Q3", "A-4-ALL", "A-5-ALL", "A-6-N", "A-6-S")])
    alderbrook = [row for row in gold["acquisitions"] if row["id"] in ("A-7", "A-8")]
    acquisitions = {
        "firm_acquired_stake_in_business_on": [
            {"firm": row["acquirer"], "business": row["business"], "date": row["completed"]} for row in alderbrook],
        "business_acquisition_consideration": [
            {"business": row["business"], "amount": row["consideration"]} for row in alderbrook],
    }
    retail = grown_observations([by_id["A-4-ALL"], by_id["B-4"]])
    retail["division_of_firm"] = [{"division": row["division"], "firm": row["firm"]}
                                  for row in (by_id["A-4-ALL"], by_id["B-4"])]
    attributable = by_id["C-6"]
    profit = {"firm_reports_profit_attributable_to_owners": [
        {"firm": attributable["firm"], "period": attributable["period"], "amount": attributable["amount"]}]}
    revenue_totals = [row for row in gold["observations"]
                      if row["measure"] == "revenue" and row["scope"] == "company"]
    periods = {name: rows for name, rows in grown_observations(revenue_totals).items()
               if name in ("observation_of_firm", "observation_for_period", "observation_for_period_ending")}
    unlisted = dict(by_id["B-1-Q3"], id="B-9", measure="gross_bookings")
    bookings = grown_observations([unlisted])
    no_measure = grown_observations([by_id["A-1-Q3"]])
    for name, rows in grown_observations([dict(by_id["B-1-Q3"], id="B-9")], measure=False).items():
        no_measure[name] += rows
    return {"figures-grown": held(figures), "acquisitions-grown": held(acquisitions),
            "retail-grown": held(retail), "profit-grown": held(profit), "periods-grown": held(periods),
            "gross-bookings": held(bookings), "no-measure": held(no_measure)}


def repaired_population(gold: dict[str, Any]) -> dict[str, Any]:
    """The gold facts in the repaired model's shape, with the claims of its derived fact types."""
    names = ("observation_reported_in", "observation_on_line", "document_published_at", "observation_of_firm",
             "observation_for_period", "observation_for_period_ending", "observation_has_measure",
             "observation_has_scope", "observation_has_amount", "observation_in_scale",
             "observation_for_division", "observation_for_region", "division_of_firm", "division_has_name",
             "firm_has_trading_name", "firm_has_former_name", "business_has_registry_number",
             "business_registry_number_figure",
             "firm_has_no_non_controlling_interests_for", "acquisition_by_firm", "acquisition_of_business",
             "acquisition_from_seller", "acquisition_announced_on", "acquisition_completed_on",
             "acquisition_has_consideration", "acquisition_consideration_in_scale", "acquisition_has_share",
             "acquisition_states_share", "firm_reported_period_ending", "firm_has_later_reported_period",
             "firm_latest_reported_period")
    facts: dict[str, list] = {name: [] for name in names}

    def division(firm: str, name: str) -> str:
        return f"{firm} / {name}"

    for label, report in gold["reports"].items():
        facts["document_published_at"].append({"document": label, "published_at": report["published_at"]})
    for row in gold["divisions"]:
        key = division(row["firm"], row["name"])
        facts["division_of_firm"].append({"division": key, "firm": row["firm"]})
        facts["division_has_name"].append({"division": key, "name": row["name"]})
    reported: set[tuple[str, str, str]] = set()
    for row in gold["observations"]:
        key = row["id"]
        facts["observation_reported_in"].append({"observation": key, "document": row["report"]})
        facts["observation_on_line"].append({"observation": key, "line_ref": row["line_ref"]})
        facts["observation_of_firm"].append({"observation": key, "firm": row["firm"]})
        facts["observation_for_period"].append({"observation": key, "period": row["period"]})
        facts["observation_for_period_ending"].append({"observation": key, "period_end": row["period_end"]})
        facts["observation_has_measure"].append({"observation": key, "measure": row["measure"]})
        facts["observation_has_scope"].append({"observation": key, "scope": row["scope"]})
        facts["observation_has_amount"].append({"observation": key, "amount": row["amount"]})
        facts["observation_in_scale"].append({"observation": key, "scale": row["scale"]})
        if "division" in row:
            facts["observation_for_division"].append(
                {"observation": key, "division": division(row["firm"], row["division"])})
        if "region" in row:
            facts["observation_for_region"].append({"observation": key, "region": row["region"]})
        reported.add((row["firm"], row["period"], row["period_end"]))
    for row in gold["names"]:
        role = f"{row['kind']}_name"
        facts[f"firm_has_{role}"].append({"firm": row["firm"], role: row["name"]})
    for row in gold["registry_numbers"]:
        held = {"business": row["business"], "registry_number": row["number"]}
        facts["business_has_registry_number"].append(held)
        facts["business_registry_number_figure"].append(dict(held))
    for row in gold["statements"]:
        facts["firm_has_no_non_controlling_interests_for"].append({"firm": row["firm"], "period": row["period"]})
    for row in gold["acquisitions"]:
        key = row["id"]
        facts["acquisition_by_firm"].append({"acquisition": key, "acquirer": row["acquirer"]})
        facts["acquisition_of_business"].append({"acquisition": key, "business": row["business"]})
        facts["acquisition_from_seller"].append({"acquisition": key, "seller": row["seller"]})
        facts["acquisition_announced_on"].append({"acquisition": key, "date": row["announced"]})
        facts["acquisition_completed_on"].append({"acquisition": key, "date": row["completed"]})
        facts["acquisition_has_consideration"].append({"acquisition": key, "amount": row["consideration"]})
        facts["acquisition_consideration_in_scale"].append({"acquisition": key, "scale": row["scale"]})
        if row["share_percent"] is not None:
            facts["acquisition_has_share"].append({"acquisition": key, "share": row["share_percent"]})
            facts["acquisition_states_share"].append({"acquisition": key})
    for firm, period, end in sorted(reported):
        facts["firm_reported_period_ending"].append({"firm": firm, "period": period, "period_end": end})
        later = any(other_firm == firm and other_end > end for other_firm, _, other_end in reported)
        facts["firm_has_later_reported_period" if later else "firm_latest_reported_period"].append(
            {"firm": firm, "period": period})
    return _population("../repaired/model.orm.yaml", REPAIRED_ID, facts)


def write_populations() -> None:
    gold = case.load_yaml(case.EXPECTED / "facts.yaml")
    populations = grown_populations(gold)
    populations["repaired"] = repaired_population(gold)
    for name, document in populations.items():
        path = case.POPULATIONS / f"{name}.pop.json"
        path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    write_growth()
    write_populations()
    for number, (_, log) in zip(case.ROUNDS, defective_rounds(), strict=True):
        print(f"round {number}: reused {log['reused']} dropped {log['host_drops']}")


if __name__ == "__main__":
    main()
