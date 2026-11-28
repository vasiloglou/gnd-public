"""Render a GND model as a pinned Ossie ontology and bound interchange metadata."""

from __future__ import annotations

import hashlib
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from graphlib import CycleError, TopologicalSorter
from importlib.resources import files
from io import StringIO
from pathlib import Path

from jsonschema import Draft202012Validator
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

from gnd.artifacts import canonical_json_bytes, json_pointer
from gnd.export.ossie_formulas import ProjectedRelation, place_formulas
from gnd.export.ossie_relational import (
    OntologyView,
    build_mapping,
    build_semantic_model,
    validate_relational,
)
from gnd.export.physical_binding import BindingError, Bound, bind, read_binding
from gnd.input_policy import MAX_BYTES_CEILING, guard_yaml, loads, require_byte_bound
from gnd.model import (
    MAX_MODEL_BYTES,
    iter_derivation_clauses,
    json_document,
    load_model_bytes,
    parse_model_document,
)
from gnd.model._documents import ModelValueError
from gnd.model._includes import guard_document
from gnd.model_index import ModelIndex
from gnd.rmap import RmapVariant, dispositions, is_confirmed_alethic, map_model
from gnd.safefs import NotRegularFileError, open_regular
from gnd.terms import guarded_clause_refusal, where_uses_membership
from gnd.values import ModelIdentityError, model_identity

_VERSION = "0.3.0.dev0"
_BUILTINS = frozenset(
    {"Any", "Boolean", "Date", "DateTime", "Decimal", "Float", "Integer", "String"}
)
_ALIAS = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_PLACEHOLDER = re.compile(r"\{([^{}]+)\}")
_NATIVE_LITERAL = ("native", "projected-with-source-spelling", None)
_POPULATION_REFUSAL = "population:out-of-scope"
#: Largest size of each written artifact unless the caller raises it (OB1). Equal to
#: ``input_policy.MAX_BYTES`` today but deliberately not an alias of that input cap.
DEFAULT_MAX_OUTPUT_BYTES = 10 * 1024 * 1024
MAX_OUTPUT_BYTES_CEILING = MAX_BYTES_CEILING


class OssieInputError(ValueError):
    """The source cannot be exported with the selected policy."""


#: What :func:`render_ossie` raises for a refused input, besides the model's own errors.
INPUT_REFUSALS = (OssieInputError, BindingError)


@dataclass(frozen=True)
class OssieArtifacts:
    document: bytes
    sidecar: bytes
    loss_report: bytes
    #: How many fact types declare ``redact``, on the fact type or on a role. The
    #: export carries their readings, constraints and provenance text unchanged
    #: (issue 169); the command says so with this count and no name or value.
    redacted_fact_types: int = 0
    #: The Ossie semantic model and mapping (OB3), or ``None`` for an ontology-only run.
    semantic_model: bytes | None = None
    mapping: bytes | None = None


@lru_cache(maxsize=1)
def _schema() -> Draft202012Validator:
    resource = files("gnd").joinpath("schema", "ossie", "ontology.json")
    return Draft202012Validator(loads(resource.read_bytes()))


def _read_model(path: Path):
    try:
        descriptor = open_regular(path)
    except NotRegularFileError as error:
        raise OssieInputError("model path is not a regular file") from error
    with open(descriptor, "rb") as stream:
        raw = stream.read(MAX_MODEL_BYTES + 1)
    try:
        if path.suffix != ".json":
            guard_yaml(raw, max_bytes=MAX_MODEL_BYTES)
        doc = parse_model_document(raw, source=path)
    except (YAMLError, ValueError, RecursionError, OverflowError) as error:
        raise OssieInputError("invalid model syntax or input limit exceeded") from error
    guard_document(doc, "export.ossie")
    model = load_model_bytes(raw, source=path)
    try:
        return json_document(doc), model
    except ModelValueError as error:
        raise OssieInputError(str(error)) from error


def _names(objects):
    counts = Counter(obj.get("name", oid) for oid, obj in objects.items())
    names = {
        oid: name
        for oid, obj in objects.items()
        if (name := obj.get("name", oid)) not in _BUILTINS
        and counts[name] == 1
        and _ALIAS.fullmatch(name)
    }
    used = set(names.values()) | _BUILTINS
    for oid in objects:
        if oid not in names:
            alias = f"gnd_{oid}"
            while alias in used:
                alias = "_" + alias
            names[oid] = alias
            used.add(alias)
    return names


def _pointers(*path) -> str:
    return json_pointer(path)


def _copy(target):
    return "native", "projection", target


def _role_order(fact, role_types):
    roles = tuple(role_types)
    determinant_constraints = defaultdict(list)
    for i, constraint in enumerate(fact.get("constraints", ())):
        if (
            constraint["type"] == "uniqueness"
            and constraint.get("scope", "internal") == "internal"
            and is_confirmed_alethic(constraint)
        ):
            determinant_constraints[frozenset(ModelIndex.constraint_roles(constraint))].append(i)
    if len(roles) < 2:
        return roles, None, ()
    if len(roles) == 2 and all(frozenset({role}) in determinant_constraints for role in roles):
        return (
            roles,
            "OneToOne",
            tuple(i for role in roles for i in determinant_constraints[frozenset({role})]),
        )
    role_set = frozenset(roles)
    by_omitted = {
        next(iter(role_set - determinant)): indexes
        for determinant, indexes in determinant_constraints.items()
        if len(determinant) == len(roles) - 1 and determinant <= role_set
    }
    for omitted in reversed(roles):
        if selected := by_omitted.get(omitted):
            prefix = tuple(role for role in roles if role != omitted)
            return (*prefix, omitted), "ManyToOne", selected
    return roles, None, ()


def _verbalizes(fact, role_tokens, role_types):
    roles = list(role_types)
    forward = iter(roles)
    readings = [_PLACEHOLDER.sub(lambda _match: role_tokens[next(forward)], fact["reading"])]
    inverse = fact.get("inverse_reading")
    if not inverse:
        return readings, False
    matches = list(_PLACEHOLDER.finditer(inverse))
    if not matches and len(roles) == 2:
        return [*readings, f"{role_tokens[roles[1]]} {inverse} {role_tokens[roles[0]]}"], True
    inverse_roles = [match[1].partition(":")[2].strip() for match in matches]
    if len(inverse_roles) == len(roles) and set(inverse_roles) == set(roles):
        readings.append(
            _PLACEHOLDER.sub(lambda match: role_tokens[match[1].partition(":")[2].strip()], inverse)
        )
        return readings, True
    return readings, False


def _relationship(fact, names, order, role_types):
    by_role = {role: names[object_type] for role, object_type in role_types.items()}
    first, *additional = order
    roles = [{"concept": by_role[role], "name": role} for role in additional]
    tokens = {first: "{" + by_role[first] + "}"}
    tokens.update({role: f"{{{by_role[role]}:{role}}}" for role in additional})
    readings, inverse = _verbalizes(fact, tokens, role_types)
    result = {"name": fact["id"], "verbalizes": readings}
    if roles:
        result["roles"] = roles
    return result, inverse


def _add_references(objects, components, names, functional_links, constraints, mapped, indexes, identification):
    # A subtype resolves identifiers through its own relationships first.
    # Keep authored relationship names available throughout a multi-parent ontology.
    default_key = "gnd_reference"
    if any(obj.get("inherits_reference") and len(obj.get("subtype_of") or ()) > 1
           for obj in objects.values()):
        authored_names = {rel["name"] for component in components.values()
                          for rel in component.get("relationships", ())}
        while default_key in authored_names:
            default_key = "_" + default_key

    # Pre-index composite UC candidates by their shared identifying entity.
    composite = {}
    for i, constraint in enumerate(constraints):
        if (
            constraint.get("type") != "uniqueness"
            or constraint.get("scope") != "external"
            or not is_confirmed_alethic(constraint)
        ):
            continue
        links = []
        entity = None
        for ref in constraint.get("role_refs", ()):
            fact_id = ref["fact_type"]
            link = functional_links.get(fact_id)
            if link is None:
                break
            owner, dependent_role = link
            if dependent_role != ref["role"]:
                break
            if entity is not None and owner != entity:
                break
            entity = owner
            links.append(fact_id)
        else:
            if entity is not None and links:
                priority = bool(constraint.get("preferred"))
                previous = composite.get(entity)
                if previous is None or (priority and not previous[0]):
                    composite[entity] = (priority, i, links)

    for oid, obj in objects.items():
        ref = obj.get("reference") or {}
        component = components[oid]
        mode = ref.get("mode")
        path = ("object_types", indexes[oid], "reference")
        if mode in {"popular", "general", "unit-based"}:
            unit_based = mode == "unit-based"
            value_type = ref.get("value_type")
            rels = component.setdefault("relationships", [])
            used = {r["name"] for r in rels}
            key = default_key
            while key in used:
                key = "_" + key
            rels.append(
                {
                    "name": key,
                    "roles": [{"concept": "Decimal" if unit_based else names[value_type]}],
                    "verbalizes": [
                        f"{{{names[oid]}}} is identified by {{{'Decimal' if unit_based else names[value_type]}}}"
                    ],
                    "multiplicity": "OneToOne",
                }
            )
            component["identify_by"] = [key]
            identifier = ("unit", oid) if unit_based else ("direct", value_type)
            identification[oid] = ("simple", (key, *identifier))
            mapped[path] = _NATIVE_LITERAL
            if not unit_based:
                mapped[(*path, "value_type")] = _NATIVE_LITERAL
        elif mode == "external" and oid in composite:
            _, index, links = composite[oid]
            component["identify_by"] = links
            identification[oid] = ("composite", tuple(links))
            mapped[path] = _NATIVE_LITERAL
            mapped[("constraints", index)] = _NATIVE_LITERAL


def _inherit_identifiers(objects, components, indexes, mapped, identification):
    parents = {oid: tuple(obj.get("subtype_of") or ()) for oid, obj in objects.items()}
    try:
        order = list(TopologicalSorter(parents).static_order())
    except CycleError as error:
        raise OssieInputError("ossie:cyclic-subtypes") from error
    for oid in order:
        declared = parents[oid]
        if not objects[oid].get("inherits_reference") or not declared:
            continue
        parent = parents[oid][0]
        if parent not in identification:
            continue
        parent_identifier = identification[parent]
        if len(declared) == 1 and parent_identifier[0] != "simple":
            continue
        child = components[oid]
        inherited = components[parent]["identify_by"]
        own_names = {relationship["name"] for relationship in child.get("relationships", ())}
        if inherited and not child.get("identify_by") and own_names.isdisjoint(inherited):
            child["identify_by"] = list(inherited)
            identification[oid] = parent_identifier
            mapped[("object_types", indexes[oid], "inherits_reference")] = _NATIVE_LITERAL


def _ontology(document, model):
    ontology, mapped, _view = _project(document, model)
    return ontology, mapped


def _project(document, model):
    """The ontology, its loss dispositions, and the view the relational mapping reads."""
    index = ModelIndex.for_model(model)
    objects = index.object_types_by_id()
    # Role name -> object type per fact type, in declared role order.
    role_types_by_fact = index.role_object_types()
    fact_types = list(index.iter_fact_types())
    names = _names(objects)
    if not names:
        raise OssieInputError("an Ossie ontology requires at least one concept")
    indexes = {obj["id"]: i for i, obj in enumerate(document.get("object_types", ()))}
    components = {}
    mapped = {}
    for oid, i in indexes.items():
        obj = objects[oid]
        component = {
            "concept": names[oid],
            "type": "EntityType" if obj["kind"] == "entity" else "ValueType",
        }
        source = ("object_types", i)
        target = ("ontology", i)
        mapped[source] = _NATIVE_LITERAL
        mapped[(*source, "kind")] = _NATIVE_LITERAL
        if names[oid] == obj.get("name"):
            mapped[(*source, "name")] = _copy((*target, "concept"))
        parents = obj.get("subtype_of") or ()
        if parents:
            component["extends"] = [names[parent] for parent in parents]
            mapped[(*source, "subtype_of")] = _NATIVE_LITERAL
            for index in range(len(parents)):
                mapped[(*source, "subtype_of", index)] = _NATIVE_LITERAL
        primitive = obj.get("primitive")
        if primitive and not parents:
            base = {"Duration": "Integer", "Number": "Decimal"}.get(primitive, primitive)
            if base in _BUILTINS:
                component["extends"] = [base]
                if primitive == base:
                    mapped[(*source, "primitive")] = _copy((*target, "extends", 0))
        if obj.get("description"):
            component["description"] = obj["description"]["summary"]
            mapped[(*source, "description", "summary")] = _copy((*target, "description"))
        components[oid] = component

    functional_links = {}
    projected_relations = {}
    identification = {}
    relations = {}
    for i, fact in enumerate(fact_types):
        role_types = role_types_by_fact[fact["id"]]
        order, multiplicity, constraints = _role_order(fact, role_types)
        owner = role_types[order[0]]
        relationship, inverse = _relationship(fact, names, order, role_types)
        if multiplicity:
            relationship["multiplicity"] = multiplicity
        rels = components[owner].setdefault("relationships", [])
        target = ("ontology", indexes[owner], "relationships", len(rels))
        rels.append(relationship)
        projected_relations[fact["id"]] = ProjectedRelation(
            names[owner],
            tuple(role_types),
            order,
            dict(role_types),
            relationship,
        )
        relations[fact["id"]] = (owner, tuple(order), dict(role_types))
        source = ("fact_types", i)
        for path in (source, (*source, "reading"), (*source, "roles")):
            mapped[path] = _NATIVE_LITERAL
        mapped[(*source, "id")] = _copy((*target, "name"))
        if inverse:
            mapped[(*source, "inverse_reading")] = _NATIVE_LITERAL
        role_positions = {role: index for index, role in enumerate(order)}
        for j, role_name in enumerate(role_types):
            projected_index = role_positions[role_name]
            path = (*source, "roles", j)
            mapped[path] = _NATIVE_LITERAL
            mapped[(*path, "object_type")] = _NATIVE_LITERAL
            if projected_index:
                mapped[(*path, "role_name")] = _copy(
                    (*target, "roles", projected_index - 1, "name")
                )
        for j in constraints:
            cpath = (*source, "constraints", j)
            constraint = fact["constraints"][j]
            for path in (cpath, (*cpath, "type"), (*cpath, "roles"), (*cpath, "scope")):
                mapped[path] = _NATIVE_LITERAL
            for k in range(len(ModelIndex.constraint_roles(constraint))):
                mapped[(*cpath, "roles", k)] = _NATIVE_LITERAL
        if len(order) == 2 and multiplicity:
            functional_links[fact["id"]] = (owner, order[1])
    _add_references(
        objects,
        components,
        names,
        functional_links,
        document.get("constraints", ()),
        mapped,
        indexes,
        identification,
    )

    _inherit_identifiers(objects, components, indexes, mapped, identification)

    ontology = {
        "version": _VERSION,
        "name": document.get("model_id") or "gnd_model",
        "ontology": list(components.values()),
    }
    if document.get("model_id"):
        mapped[("model_id",)] = _copy(("name",))
    place_formulas(document, ontology, components, projected_relations, mapped, fact_types)
    view = OntologyView(
        name=ontology["name"],
        concepts={oid: names[oid] for oid in components},
        kinds={oid: objects[oid]["kind"] for oid in components},
        identification=identification,
        relations=relations,
    )
    return ontology, mapped, view


def _metadata(document, mapped):
    rows = []
    elements = defaultdict(dict)
    refused = False

    def visit(value, path=(), owner="", refusal=False, formula=False):
        nonlocal refused
        population = path == ("reference_populations",) or (
            len(path) == 3 and path[0] == "fact_types" and path[2] == "sample_population"
        )
        refusal = refusal or (population and bool(value))
        if isinstance(value, dict) and isinstance(value.get("id"), str):
            owner = value["id"]
        pointer = _pointers(*path)
        children = (
            value.items()
            if isinstance(value, dict)
            else enumerate(value)
            if isinstance(value, list)
            else ()
        )
        if refusal:
            refused = True
            disposition, reason = "refused", _POPULATION_REFUSAL
        else:
            fallback = (
                ("requires", "formula", None) if formula else ("extension", "gnd-source", None)
            )
            disposition, reason, target = mapped.get(path, fallback)
            if isinstance(value, dict):
                entry = {"kind": "object"}
            elif isinstance(value, list):
                entry = {"kind": "array"}
            elif target is not None:
                entry = {"kind": "copy", "from": _pointers(*target)}
            else:
                entry = {"kind": "literal", "value": value}
            elements[owner][pointer] = entry
        rows.append({"pointer": pointer, "disposition": disposition, "reason": reason})
        for key, child in children:
            visit(child, (*path, key), owner, refusal, disposition == "requires")

    visit(document)
    return rows, dict(elements), refused


def _encode(document, output_format: str) -> bytes:
    """One Ossie document in the run's format; every exported document uses this."""
    if output_format == "json":
        return canonical_json_bytes(document)
    if output_format == "yaml":
        yaml = YAML(typ="safe", pure=True)
        yaml.version = (1, 1)
        yaml.default_flow_style = False
        yaml.sort_base_mapping_type_on_output = False
        stream = StringIO()
        yaml.dump(document, stream)
        return stream.getvalue().encode("utf-8")
    raise OssieInputError("unsupported Ossie output format")


#: RFC 3986 section 2.3: the characters a URI reference may carry unencoded anywhere.
_UNRESERVED = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")


def _relative_iri(file_name: str) -> str:
    """A sibling file as a relative reference: every UTF-8 byte outside the unreserved
    set is percent-encoded, so `#`, `?`, `%` and `/` stay part of the name. Written
    here, not with urllib, which this package does not import outside its adapters."""
    encoded = "".join(
        chr(byte) if byte in _UNRESERVED else f"%{byte:02X}"
        for byte in file_name.encode("utf-8", "surrogateescape")
    )
    return "./" + encoded


def _relational(
    model, view, data: bytes, identity: str, *, output_format: str, document_name: str, bound: Bound | None,
):
    """The semantic model and mapping for the ontology bytes ``data`` (OB3).

    From the built-in Rmap, or from ``bound``, a resolved physical binding (OB4): the
    Rmap is then not run.
    """
    schema = map_model(model, variant=RmapVariant.HALPIN) if bound is None else bound.schema  # D5
    if any(isinstance(column.datatype, str) and column.datatype.startswith("Composite:")
           for table in schema.tables for column in table.columns):
        raise OssieInputError("relational Ossie export does not support named composite columns")
    if not schema.tables:
        # The pinned core-spec requires at least one dataset. A model that maps to no
        # table has no relational files; the run then writes the ontology's three.
        return None, None
    semantic_name = f"{view.name}_relational"
    semantic_file = f"{document_name}.semantic_model.{output_format}"
    semantic = build_semantic_model(schema, semantic_name, physical=None if bound is None else bound.fields)
    semantic_bytes = _encode(semantic, output_format)
    mapping = build_mapping(
        schema,
        dispositions(model, schema),
        view,
        name=f"{view.name}_mapping",
        ontology_iri=_relative_iri(document_name),
        semantic_model_name=semantic_name,
        semantic_model_iri=_relative_iri(semantic_file),
        bindings={
            "model_identity": identity,
            "ontology_sha256": hashlib.sha256(data).hexdigest(),
            "semantic_model_sha256": hashlib.sha256(semantic_bytes).hexdigest(),
        },
        extra=None if bound is None else bound.extension,
    )
    validate_relational(semantic, mapping)
    return semantic_bytes, _encode(mapping, output_format)


def render_ossie(
    model_path: Path,
    *,
    output_format: str,
    strict: bool = False,
    max_output_bytes: int = DEFAULT_MAX_OUTPUT_BYTES,
    relational: bool = True,
    document_name: str | None = None,
    physical_binding: Path | None = None,
) -> OssieArtifacts:
    """Render the deterministic artifacts of one bounded, admitted model read.

    The ontology, its sidecar and its loss report always. With ``relational``, also
    the semantic model and the mapping; ``document_name`` is the file name the
    ontology will have, which the mapping's references are built from (default
    ``ontology.<format>``).

    Every artifact must fit in ``max_output_bytes``; otherwise the whole export is
    refused with ``ossie:output-size`` and nothing is returned to publish.
    """
    require_byte_bound("max_output_bytes", max_output_bytes)
    if physical_binding is not None and not relational:
        raise ValueError("a physical binding needs the relational files")
    # The binding's syntax and schema need no model, so they are judged first.
    binding = None if physical_binding is None else read_binding(physical_binding)
    document, model = _read_model(model_path)
    ontology, mapped, view = _project(document, model)
    _schema().validate(ontology)
    # Its names and contradictions need the model and the ontology view, and are
    # judged before the strict refusals below.
    bound = None if binding is None else bind(model, view, binding)
    incompatible = {}
    for index, constraint in enumerate(document.get("constraints", ())):
        reason = guarded_clause_refusal(constraint)
        if reason is not None:
            incompatible[("constraints", index)] = reason
    for index, fact in enumerate(ModelIndex(None, document).iter_fact_types_shared()):
        if any(
            where_uses_membership(clause.get("where"))
            for clause in iter_derivation_clauses(fact.get("derivation_rule"))
        ):
            incompatible[("fact_types", index, "derivation_rule")] = "membership-unsupported"
    mapped.update((path, ("extension", reason, None)) for path, reason in incompatible.items())
    rows, elements, refused = _metadata(document, mapped)
    if strict and refused:
        raise OssieInputError(_POPULATION_REFUSAL)
    if strict and incompatible:
        raise OssieInputError(next(iter(incompatible.values())))
    data = _encode(ontology, output_format)
    try:
        identity = model_identity(model)
        binding = {"model_identity": identity, "document_sha256": hashlib.sha256(data).hexdigest()}
        report = canonical_json_bytes(
            {"schema": "gnd-ossie-loss/1", **binding, "dispositions": rows}
        )
        sidecar = canonical_json_bytes(
            {"schema": "gnd-ossie-sidecar/1", **binding, "elements": elements}
        )
    except (ModelIdentityError, UnicodeEncodeError, ValueError) as error:
        raise OssieInputError("model has no encodable interchange identity") from error
    semantic_model = mapping = None
    if relational:
        semantic_model, mapping = _relational(
            model, view, data, identity,
            output_format=output_format, document_name=document_name or f"ontology.{output_format}",
            bound=bound,
        )
    artifacts = (data, sidecar, report, semantic_model, mapping)
    if max(len(artifact) for artifact in artifacts if artifact is not None) > max_output_bytes:
        raise OssieInputError("ossie:output-size")
    from gnd.redaction import RedactionPolicy

    declared = {row.fact_type for row in RedactionPolicy.from_model(model).declarations}
    return OssieArtifacts(data, sidecar, report, len(declared), semantic_model, mapping)
