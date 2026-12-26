"""Operation results and trace rules, model version 7.

Every reader refuses such a model by default: ``_finish_model`` ends in
``refuse_traced``. The callers that support trace rules take the loaded
``TraceModel`` from the exception. ``trace-interface.md`` of milestone 21 is
the contract; ``representation-format.md`` documents the format.
"""
from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from copy import deepcopy
from typing import Any

from gnd import artifacts
from gnd.atoms import atom_bind
from gnd.errors import TraceModelUnsupportedError, ValidationIssue
from gnd.values import canonical

TRACE_VERSION = 7
#: The primitives whose values have an order, by the values they can be compared with.
ORDERED = {"Integer": "number", "Float": "number", "Number": "number", "Decimal": "decimal", "Rational": "rational",
           "Date": "date", "DateTime": "date-time"}


class TraceModel:
    """A loaded model together with its trace rules. Deliberately not a ``Model``:
    a tool that takes a ``Model`` would ignore the rules."""

    __slots__ = ("_model", "_rules")

    def __init__(self, model: Any, rules: list[dict[str, Any]]) -> None:
        self._model = model
        self._rules = rules

    @property
    def model_id(self) -> str | None:
        return self._model.model_id

    @property
    def version(self) -> int:
        return self._model.version

    @property
    def trace_rules(self) -> list[dict[str, Any]]:
        """A copy of the rules, as authored."""
        return deepcopy(self._rules)

    @property
    def declared_operations(self) -> list[dict[str, Any]]:
        """``id`` of every operation, and whether it declares ``effects`` and ``preconditions``.

        Not named ``operations``: no attribute of ``Model`` may be readable here."""
        return [{"id": str(operation["id"]),
                 "effects": bool(operation.get("effects")),
                 "preconditions": bool(operation.get("preconditions"))}
                for operation in self._model.operations]

    def __repr__(self) -> str:
        return f"TraceModel(model_id={self.model_id!r}, version={self.version}, trace_rules={len(self._rules)})"


def trace_rules_digest(rules: list[dict[str, Any]] | None) -> str:
    """The digest of exactly the ``trace_rules`` section, like ``operations_digest``."""
    text = artifacts.canonical_json_text(canonical(rules or [], "$.trace_rules"))
    return "sha256:" + artifacts.sha256_hex(text.encode("utf-8"))


def _refusal(document: Mapping[str, Any]) -> ValidationIssue | None:
    rules = document.get("trace_rules")
    if rules:
        first = rules[0].get("id") if isinstance(rules, list) and isinstance(rules[0], dict) else None
        path, what = f"$.trace_rules[id={first}]", f"trace rule '{first}'"
    else:
        operations = document.get("operations")
        returning = [op.get("id") for op in (operations if isinstance(operations, list) else [])
                     if isinstance(op, dict) and "results" in op]
        if returning:
            path = f"$.operations[id={returning[0]}].results"
            what = f"the results of operation '{returning[0]}'"
        elif document.get("version") == TRACE_VERSION:
            path, what = "$.version", "model version 7"
        else:
            return None
    return ValidationIssue(
        path=path, rule_id="trace:unsupported-reader",
        message=(f"this command does not support trace rules and would drop {what}; "
                 "only gnd validate, gnd check and gnd.trace read this model"))


def refuse_trace_document(document: Any) -> None:
    """Refuse a parsed model document that needs trace support. For tools that
    parse a model themselves instead of calling ``load_model``."""
    issue = _refusal(document) if isinstance(document, Mapping) else None
    if issue is not None:
        raise TraceModelUnsupportedError(issue)


def untraced_fields(document: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key != "trace_rules"}


def refuse_traced(document: Mapping[str, Any], model: Any) -> Any:
    """``model``, unless the document needs trace support."""
    issue = _refusal(document)
    if issue is not None:
        raise TraceModelUnsupportedError(issue, TraceModel(model, list(document.get("trace_rules") or [])))
    return model


def rule_sentence(rule: Mapping[str, Any]) -> str:
    """One trace rule in words. Names and literals come from the rule as authored."""
    trigger = f"'{rule['when']['op']}'"

    def term(value: Any, source: str) -> str:
        found = variable(value)
        if found is None:
            return json.dumps(value, ensure_ascii=False)
        kind, name = found
        return f"the {name} that {source} returned" if kind == "result" else f"the {name} of that {trigger}"

    def call(part: Mapping[str, Any], *, returns: str = "that returned") -> str:
        text = f"'{part['op']}' with " + " and ".join(
            f"{name} = {term(value, '')}" for name, value in part["match"].items())
        results = [f"{name} = {term(value, '')}" if not isinstance(value, dict)
                   else f"{name} {value['operator']} {term(value['right'], '')}" if "operator" in value
                   else f"{'an empty' if value['empty'] else 'a non-empty'} {name}"
                   for name, value in (part.get("result") or {}).items()]
        return text + (f" {returns} " + " and ".join(results) if results else "")

    def facts(atoms: list[dict[str, Any]], source: str) -> str:
        return " and ".join(f"{atom['fact_type']}({', '.join(f'{role} = {term(value, source)}' for role, value in atom['bind'].items())})"
                            for atom in atoms)

    def ends(parts: list[dict[str, Any]], none: str, some: str) -> str:
        return f" {some}: a later successful " + ", or a later successful ".join(map(call, parts)) + "." if parts else f" {none}"

    chosen = " and ".join(f"{name} = {term(value, '')}" for name, value in (rule["when"].get("match") or {}).items())
    each = trigger + (f" with {chosen}" if chosen else "")
    if rule["type"] == "requires-earlier":
        def needs(body: Mapping[str, Any]) -> str:
            part = body["earlier"]
            still = f", and this must hold when {trigger} is sent: {facts(part['current'], 'it')}" if "current" in part else ""
            return (f"an earlier successful {call(part)}{still}."
                    + ends(body["invalidated_by"], "No later call ends this evidence.", "This ends the evidence"))
        if "any_of" in rule:
            return f"Each {each} needs one of these. " + " ".join(
                f"({number}) {needs(body)}" for number, body in enumerate(rule["any_of"], start=1))
        return f"Each {each} needs {needs(rule)}"
    if rule["type"] == "forbids-earlier":
        return f"No {each} may come after a successful {call(rule['earlier'])}. No later call lifts this."
    if rule["type"] == "requires-later":
        return (f"Each {each} that succeeds needs a successful {call(rule['later'])}, sent after that {trigger} has finished."
                + ends(rule["released_by"], "Nothing else ends this duty.", "This also ends the duty"))
    return f"The result of each {each} must agree with the state before it: {facts(rule['current'], 'it')}."


# --- semantic checks --------------------------------------------------------- #


def result_fields(operation: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(field["name"]): field for field in operation.get("results") or []}


def variable(term: Any) -> tuple[str, str] | None:
    """``("result", name)`` for ``$result.name``, ``("parameter", name)`` for
    ``$name``, and None for a literal."""
    if not isinstance(term, str) or not term.startswith("$"):
        return None
    name = term[1:]
    return ("result", name[len("result."):]) if name.startswith("result.") else ("parameter", name)


class _Checker:
    """One pass over the results and rules of a document that passed layer 1."""

    def __init__(self, doc: Mapping[str, Any]) -> None:
        from gnd.model._validation import _primitive_maps, _supertype_parents

        self.doc = doc
        self.issues: list[ValidationIssue] = []
        self.operations = {str(op["id"]): op for op in doc.get("operations") or []}
        self.fact_types = {str(ft["id"]): ft for ft in doc.get("fact_types") or []}
        self.roles, self.primitives = _primitive_maps(dict(doc))
        self.parents = _supertype_parents(dict(doc))
        self.object_types = {str(ot["id"]) for ot in doc.get("object_types") or []}

    def add(self, path: str, rule_id: str, message: str) -> None:
        self.issues.append(ValidationIssue(path=path, message=message, rule_id=rule_id))

    def run(self) -> list[ValidationIssue]:
        for op_id, operation in self.operations.items():
            seen: set[str] = set()
            for index, field in enumerate(operation.get("results") or []):
                path = f"$.operations[id={op_id}].results[{index}]"
                if field["name"] in seen:
                    self.add(path, "trace:duplicate-field", f"result field '{field['name']}' is declared twice")
                seen.add(field["name"])
                if field["object_type"] not in self.object_types:
                    self.add(path, "trace:unknown-type",
                             f"result field '{field['name']}' names undeclared object type '{field['object_type']}'")
        for rule in self.doc.get("trace_rules") or []:
            self.rule(f"$.trace_rules[id={rule['id']}]", rule)
        self.issues.extend(_shared_rules(self.doc))
        return self.issues

    def operation(self, path: str, op_id: str) -> dict[str, Any] | None:
        operation = self.operations.get(op_id)
        if operation is None:
            self.add(f"{path}.op", "trace:unknown-operation", f"'{op_id}' is not an operation of this model")
        return operation

    def rule(self, path: str, rule: dict[str, Any]) -> None:
        when = rule["when"]
        trigger = self.operation(f"{path}.when", when["op"])
        self.match(f"{path}.when.match", when.get("match") or {}, trigger, None)
        for where, body in [(path, rule), *((f"{path}.any_of[{index}]", body)
                                            for index, body in enumerate(rule.get("any_of") or []))]:
            for key in ("earlier", "later"):
                if key in body:
                    self.call(f"{where}.{key}", body[key], trigger)
            for key in ("invalidated_by", "released_by"):
                for index, call in enumerate(body.get(key) or []):
                    self.call(f"{where}.{key}[{index}]", call, trigger)
        if "current" in rule:
            self.state(f"{path}.current", rule["current"], trigger, trigger)

    def call(self, path: str, call: dict[str, Any], trigger: dict[str, Any] | None) -> None:
        operation = self.operation(path, call["op"])
        self.match(f"{path}.match", call["match"], operation, trigger)
        fields = result_fields(operation) if operation is not None else {}
        for name, term in (call.get("result") or {}).items():
            where = f"{path}.result.{name}"
            if operation is None:
                continue
            if name not in fields:
                self.add(where, "trace:unknown-field", f"'{name}' is not a result field of '{call['op']}'")
                continue
            field, emptiness = fields[name], isinstance(term, dict) and "empty" in term
            if emptiness != bool(field.get("many")):
                self.add(where, "trace:value-type",
                         f"'{name}' is a list, so only {{empty: true}} or {{empty: false}} applies" if not emptiness
                         else f"'{name}' is a single value and cannot be empty")
            elif isinstance(term, dict) and not emptiness:
                self.comparison(where, term, field["object_type"], trigger)
            elif not emptiness:
                self.term(where, term, field["object_type"], trigger, None)
        if "current" in call:
            self.state(f"{path}.current", call["current"], trigger, operation)

    def comparison(self, path: str, term: dict[str, Any], given: str, trigger: dict[str, Any] | None) -> None:
        """Both sides must be of one kind, and that kind must have an order unless the operator is ``!=``."""
        from gnd.popvalidate import accepts_population_scalar

        right, found, kinds = term["right"], variable(term["right"]), [given]
        if found is not None:
            self.term(f"{path}.right", right, given, trigger, None)
            if found[0] == "result" or trigger is None or found[1] not in _parameters(trigger):
                return  # reported there
            kinds.append(_parameters(trigger)[found[1]])
        if not self.object_types.issuperset(kinds):
            return  # reported where the type is declared
        primitives = [self.primitives.get(kind) for kind in kinds]
        order = ORDERED.get(str(primitives[0]))
        if len({ORDERED.get(str(primitive), primitive) for primitive in primitives}) > 1 or (
                order is None and term["operator"] != "!="):
            self.add(path, "trace:incomparable-types", f"'{term['operator']}' cannot compare "
                     + " and ".join(f"'{kind}' ({primitive or 'no primitive'})" for kind, primitive in zip(kinds, primitives, strict=True)))
        elif found is None and order is None:
            self.term(f"{path}.right", right, given, trigger, None)
        elif found is None and not any(accepts_population_scalar(primitive, right)
                                       for primitive, kind in ORDERED.items() if kind == order):
            self.add(f"{path}.right", "trace:value-type", f"this literal is not a {order}")

    def match(self, path: str, match: dict[str, Any], operation: dict[str, Any] | None,
              trigger: dict[str, Any] | None) -> None:
        """``trigger`` None means literals only, or an unknown trigger that is already reported."""
        if operation is None:
            return
        parameters = _parameters(operation)
        for name, term in match.items():
            where = f"{path}.{name}"
            if name not in parameters:
                self.add(where, "trace:unknown-parameter", f"'{name}' is not a parameter of '{operation['id']}'")
            elif path.endswith(".when.match") and variable(term) is not None:
                self.add(where, "trace:value-place", "the trigger is selected by literals only")
            else:
                self.term(where, term, parameters[name], trigger, None)

    def state(self, path: str, atoms: list[dict[str, Any]], trigger: dict[str, Any] | None,
              source: dict[str, Any] | None) -> None:
        for index, atom in enumerate(atoms):
            fact_type = str(atom["fact_type"])
            declared = self.fact_types.get(fact_type)
            if declared is None:
                self.add(f"{path}[{index}].fact_type", "trace:unknown-fact", f"unknown fact type '{fact_type}'")
                continue
            if declared.get("derivation", "base") != "base":
                self.add(f"{path}[{index}].fact_type", "trace:derived-fact",
                         f"'{fact_type}' is computed; name the facts it is computed from")
                continue
            for role, term in atom_bind(atom).items():
                where = f"{path}[{index}].bind.{role}"
                if role not in self.roles.get(fact_type, {}):
                    self.add(where, "trace:unknown-fact", f"'{role}' is not a role of '{fact_type}'")
                else:
                    self.term(where, term, self.roles[fact_type][role], trigger, source, current=True)

    def term(self, path: str, term: Any, wanted: str, trigger: dict[str, Any] | None,
             source: dict[str, Any] | None, *, current: bool = False) -> None:
        """One value in a place played by object type ``wanted``. ``source`` is
        the operation whose results ``$result.name`` may name here, under ``current`` only."""
        found = variable(term)
        if found is None:
            from gnd.popvalidate import accepts_population_scalar

            primitive = self.primitives.get(wanted)
            if primitive is not None and (primitive.startswith("Composite:") or not accepts_population_scalar(primitive, term)):
                self.add(path, "trace:value-type", f"this literal is not a value of '{wanted}' ({primitive})")
            return
        kind, name = found
        if kind == "result":
            if not current:
                self.add(path, "trace:value-place", "$result.name is allowed under current only")
                return
            if source is None:
                return
            field = result_fields(source).get(name)
            if field is None:
                self.add(path, "trace:unknown-field", f"'{name}' is not a result field of '{source['id']}'")
                return
            if field.get("many"):
                self.add(path, "trace:value-type", f"'{name}' is a list and cannot fill one role")
                return
            given = field["object_type"]
        else:
            if trigger is None:
                return
            parameters = _parameters(trigger)
            if name not in parameters:
                self.add(path, "trace:unknown-parameter", f"'${name}' is not a parameter of '{trigger['id']}'")
                return
            given = parameters[name]
        if not self.compatible(given, wanted):
            self.add(path, "trace:value-type", f"'{term}' has type '{given}', but this place takes '{wanted}'")

    def compatible(self, given: str, wanted: str) -> bool:
        from gnd.model._validation import _ancestor_closure

        if given not in self.object_types or wanted not in self.object_types:
            return True  # reported where the type is declared
        return bool(_ancestor_closure(given, self.parents) & _ancestor_closure(wanted, self.parents))


def _parameters(operation: dict[str, Any]) -> dict[str, str]:
    from gnd.model._validation import _operation_parameters

    return _operation_parameters(operation)


def _shared_rules(doc: Mapping[str, Any]) -> Iterator[ValidationIssue]:
    """The ID, status and modality rules that every rule in a model follows,
    applied to the trace rules by placing them where constraints stand."""
    from gnd.model import _validation as shared

    rules = doc.get("trace_rules") or []
    own = list(doc.get("constraints") or [])
    for check, constraints in ((shared._rule_id_unique, own + rules), (shared._rule_status_source, rules),
                               (shared._rule_imported_provenance, rules),
                               (shared._rule_imported_confirmed_reviewed, rules),
                               (shared._rule_modality_policy, rules)):
        offset = len(constraints) - len(rules)
        places = [(f"$.constraints[{offset + index}]", f"$.trace_rules[id={rule['id']}]")
                  for index, rule in enumerate(rules)]
        document = dict(doc) if check is shared._rule_id_unique else {}
        for issue in check({**document, "constraints": constraints}):
            for borrowed, own_path in places:
                if issue.path.startswith(borrowed):
                    rest = issue.path[len(borrowed):].removesuffix(".id")
                    yield issue.model_copy(update={"path": own_path + rest})


def trace_issues(doc: Mapping[str, Any]) -> list[ValidationIssue]:
    """Semantic issues of the version 7 sections; empty for any other document."""
    if doc.get("version") != TRACE_VERSION:
        return []
    return _Checker(doc).run()
