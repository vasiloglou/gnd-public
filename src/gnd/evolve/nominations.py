"""Model-bound entity assessments shared by the candidate finder and decision driver."""

from collections import defaultdict, deque
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from gnd import input_policy
from gnd.anchors import canonical_document_text, excerpt_matches
from gnd.artifacts import (
    ArtifactError,
    ArtifactSizeError,
    canonical_json_bytes,
    is_sha256_hex,
    read_regular_bounded,
    sha256_hex,
)
from gnd.model._unattended import _is_int
from gnd.model_index import ModelIndex
from gnd.universe import _scope_fact_types


class _Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


Text = Annotated[str, Field(min_length=1)]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Span(_Record):
    document_sha256: Digest
    start: int = Field(ge=0)
    end: int = Field(gt=0)


class Citation(_Record):
    member: Text
    declaration: Text
    bearing: Literal["supports", "conflicts"]
    span: Span | None = None


class Passage(_Record):
    bearing: Literal["supports", "conflicts"]
    span: Span


class MissingEntity(_Record):
    """A reviewer's proposal that the model lacks an entity type, with the passages that say so."""

    id: Text
    rationale: Text
    roles: list[Text] = Field(min_length=1)
    evidence: list[Passage] = Field(min_length=1)


class Assessment(_Record):
    members: list[Text] = Field(min_length=2)
    relation: Literal["equivalent", "subtype", "overlap", "distinct", "uncertain"]
    rationale: Text
    evidence: list[Citation] = Field(min_length=2)


def _digest(value):
    return sha256_hex(canonical_json_bytes(value, exact_numbers=True))


def read_input(path, max_bytes):
    file = Path(path).absolute()
    try:
        return read_regular_bounded(file.parent, file.name, max_bytes=max_bytes)
    except ArtifactSizeError as error:
        raise ValueError('input exceeds byte limit') from error
    except ArtifactError as error:
        if isinstance(error.__cause__, FileNotFoundError):
            raise error.__cause__ from error
        raise


def read_nomination_file(path, model_sha256):
    """The groups and the missing-entity proposals of a nomination file bound to MODEL_SHA256."""
    raw, _ = read_input(path, input_policy.MAX_BYTES)
    data = input_policy.loads(raw)
    required = {"version", "model_sha256", "groups"}
    if (not isinstance(data, dict) or not required <= set(data) <= required | {"missing_entities"}
            or type(data["version"]) is not int or data["version"] != 1
            or not isinstance(data["groups"], list)
            or not isinstance(data.get("missing_entities", []), list)):
        raise ValueError("invalid nomination envelope")
    if not is_sha256_hex(data["model_sha256"]):
        raise ValueError("invalid nomination model digest")
    if data["model_sha256"] != model_sha256:
        raise ValueError("stale nomination model digest")
    return data["groups"], data.get("missing_entities", [])


def read_nominations(path, model_sha256):
    return read_nomination_file(path, model_sha256)[0]


KEEPS_FORMAT = "gnd-finder-keeps-v1"
MAX_KEEPS = 4096


def read_keeps(path):
    """The reviewed keeps of a ``gnd-finder-keeps-v1`` file: group id, evidence digest and reason."""
    raw, _ = read_input(path, input_policy.MAX_BYTES)
    data = input_policy.loads(raw)
    if (not isinstance(data, dict) or set(data) != {"format", "keeps"} or data["format"] != KEEPS_FORMAT
            or not isinstance(data["keeps"], list) or len(data["keeps"]) > MAX_KEEPS):
        raise ValueError("invalid keeps envelope")
    keeps = []
    for entry in data["keeps"]:
        if (not isinstance(entry, dict) or set(entry) != {"group_id", "evidence_sha256", "reason"}
                or not is_sha256_hex(entry["group_id"]) or not is_sha256_hex(entry["evidence_sha256"])
                or not isinstance(entry["reason"], str) or not entry["reason"].strip()):
            raise ValueError("invalid keep: a keep has a group_id, an evidence_sha256 and a reason")
        _writable(entry["reason"], "a keep")
        keeps.append(dict(entry))
    if len({keep["group_id"] for keep in keeps}) != len(keeps):
        raise ValueError("invalid keeps: a group is kept once")
    return keeps


def located_spans(provenance, charge=None):
    """Read model locators without assuming arbitrary authored metadata is well formed."""
    if not isinstance(provenance, dict):
        return [], []
    spans = provenance.get("spans")
    rows = provenance.get("sample_spans")
    spans = spans if isinstance(spans, list) else []
    rows = rows if isinstance(rows, list) else []
    if charge:
        charge("items", len(spans) + len(rows))

    def located(span):
        keys = ("document_sha256", "start", "end", "excerpt_sha256")
        if (isinstance(span, dict) and is_sha256_hex(span.get("document_sha256"))
                and is_sha256_hex(span.get("excerpt_sha256"))
                and _is_int(span.get("start")) and _is_int(span.get("end"))
                and 0 <= span["start"] < span["end"]):
            return {key: span[key] for key in keys}
        return None

    return (sorted((s for v in spans if (s := located(v))), key=canonical_json_bytes),
            [(entry["row"], s) for entry in rows if isinstance(entry, dict)
             and _is_int(entry.get("row")) and (s := located(entry.get("span")))])


def _locators(declaration):
    """Index physical locations once and retain every distinct attached row binding."""
    by_location = defaultdict(lambda: defaultdict(set))
    spans, located_rows = located_spans(declaration.get("provenance"))

    def attach(span, binding=None):
        loc = (span["document_sha256"], span["start"], span["end"])
        bindings = by_location[loc][span["excerpt_sha256"]]
        if binding is not None:
            bindings.add(_digest(binding))

    for span in spans:
        attach(span)
    rows = declaration.get("sample_population") or []
    for i, span in located_rows:
        if 0 <= i < len(rows):
            attach(span, rows[i])
    return by_location


def _descendant_witnesses(children, ancestor, allowance):
    """Compute one compact deterministic proof per reachable member for this role player."""
    root = _digest([ancestor])
    proofs = {ancestor: (0, root)}
    pending = deque([ancestor])
    while pending:
        parent = pending.popleft()
        for child in sorted(children.get(parent, ())):
            allowance[0] -= 1
            if allowance[0] < 0:
                raise ValueError("nomination subtype evidence exceeds admission limit")
            if child not in proofs:
                depth, parent_proof = proofs[parent]
                proofs[child] = (depth + 1, _digest([child, parent, parent_proof]))
                pending.append(child)
    return proofs


def _connection(member, key, objects, roles, children, paths, allowance):
    if member == key:
        return {"self": member}
    if member not in objects:
        # A fact type is cited by its own passages or by those of a type that plays one of its roles.
        played = sorted(role for role, player in roles.get(member, {}).items() if player == key)
        if not played:
            raise ValueError("cited declaration has no structural connection to member")
        return {"role_player": {"roles": played}}
    if key in objects and member in (objects[key].get("subtype_of") or ()):
        return {"subtype": [key, member]}
    if key in objects and key in (objects[member].get("subtype_of") or ()):
        return {"subtype": [member, key]}
    supported = {}
    for role, player in roles.get(key, {}).items():
        if player == member:
            supported[role] = {"player": player}
            continue
        if player not in paths:
            paths[player] = _descendant_witnesses(children, player, allowance)
        if member in paths[player]:
            depth, proof = paths[player][member]
            supported[role] = {"player": player, "hops": depth, "subtype_path_sha256": proof}
    if not supported:
        raise ValueError("cited declaration has no structural connection to member")
    return {"roles": supported}


def _schema_digest(declaration):
    schema = {k: v for k, v in declaration.items() if k not in {"sample_population", "provenance"}}
    for field in ("constraints", "subtype_of"):
        if isinstance(schema.get(field), list):
            schema[field] = sorted(schema[field], key=lambda v: canonical_json_bytes(v, exact_numbers=True))
    return _digest(schema)


def _verify_documents(required, document_paths):
    if not required:
        return
    unresolved = defaultdict(list)
    for digest, start, end, excerpt in required:
        unresolved[digest].append((start, end, excerpt))
    for path in document_paths:
        raw, stamp = read_input(path, input_policy.MAX_BYTES)
        matches = unresolved.pop(stamp.sha256, ())
        if matches:
            text = canonical_document_text(raw)
            for start, end, excerpt in matches:
                if not excerpt_matches(text, start, end, excerpt):
                    raise ValueError("cited document excerpt differs from the model")
    if unresolved:
        digest = min(unresolved)
        if not document_paths:
            raise FileNotFoundError(f"cited document is missing: {digest}")
        raise ValueError(f"cited document digest unavailable: {digest}")


def citation_resolver(model, required, allowance):
    """Bind individual citations to this verified source and share its declaration indexes."""
    index = ModelIndex.for_model(model)
    objects = index.object_types_by_id()
    declarations = {**objects, **{f["id"]: f for f in index.iter_fact_types_shared()}}
    roles = index.role_object_types()
    schemas, spans, paths = {}, {}, {}
    inherited = index.subtype_children()
    # Mandatory structural verification precedes user-selected discovery limits.
    # Reuse the ordinary scan ceiling and charge the visited edges to the report.
    global_rules = defaultdict(set)
    for _, rule, host in index.iter_constraints_shared():
        if host is None:
            targets = set(_scope_fact_types(rule, rule["type"], model, None))
            targets.update(rule.get("subtypes", ()))
            targets.update((rule.get("object_type"), rule.get("supertype")))
            rule_digest = _schema_digest(rule)
            for target in targets - {None}:
                global_rules[target].add(rule_digest)

    def semantic_schema(key):
        if key not in schemas:
            keys = {key, *roles.get(key, {}).values()}
            context = []
            for ident in sorted(keys):
                declaration = declarations[ident]
                row = {"schema": _schema_digest(declaration), "rules": sorted(global_rules[ident])}
                if ident in objects:
                    row["primitive"] = index.primitive(ident, variant="strict")
                    value_type = (declaration.get("reference") or {}).get("value_type")
                    if value_type in objects:
                        row["key_schema"] = _schema_digest(objects[value_type])
                context.append(row)
            schemas[key] = _digest(context)
        return schemas[key]

    def resolve(citation):
        key = citation.declaration
        if key not in declarations:
            raise ValueError("unknown cited declaration")
        entry = citation.model_dump(exclude_none=True)
        entry["declaration_sha256"] = semantic_schema(key)
        entry["member_schema_sha256"] = semantic_schema(citation.member)
        entry["connection"] = _connection(citation.member, key, objects, roles, inherited, paths, allowance)
        if citation.span:
            if key not in spans:
                spans[key] = _locators(declarations[key])
            loc = citation.span
            location = (loc.document_sha256, loc.start, loc.end)
            hits = spans[key].get(location, {})
            if len(hits) != 1 or loc.end <= loc.start:
                raise ValueError("unresolved or ambiguous cited span")
            excerpt, bindings = next(iter(hits.items()))
            entry.update(excerpt_sha256=excerpt, binding_digests=sorted(bindings))
            required.add((*location, excerpt))
        return entry

    return resolve


def resolve_groups(groups, objects, foreign, resolve, *, allow_value_equivalence=False, facts=frozenset()):
    """FACTS, when given, are the fact type ids a group may name instead of object types."""
    assessed = set()
    result = []
    for data in groups:
        try:
            group = Assessment.model_validate(data)
        except ValidationError as error:
            fields = ", ".join(".".join(map(str, e["loc"])) for e in error.errors(include_input=False)[:4])
            raise ValueError(f"invalid nomination group or citation fields: {fields}") from error
        members = frozenset(group.members)
        of_facts = bool(members) and not members & objects.keys() and members <= facts
        if (len(members) != len(group.members) or members in assessed
                or (len(members) != 2 and group.relation != "equivalent" and not of_facts)
                or (of_facts and group.relation == "subtype")):
            raise ValueError("duplicate or invalid nomination members")
        if of_facts:
            kinds = {"entity"}
        elif members - objects.keys():
            raise ValueError("unknown nominated object")
        else:
            kinds = {objects[m].get("kind") for m in members}
        if kinds != {"entity"}:
            if not allow_value_equivalence:
                raise ValueError("a nominated member is not an entity")
            if kinds != {"value"} or group.relation != "equivalent":
                raise ValueError("a nominated member is not an entity or an eligible value equivalence")
        if members <= foreign:
            raise ValueError("nomination requires a root-owned declaration" if allow_value_equivalence
                             else "nomination requires a root-owned entity")
        if {cite.member for cite in group.evidence} != members or not group.rationale.strip():
            raise ValueError("nomination requires a reason and evidence for every member")
        assessed.add(members)
        resolved = {}
        for citation in group.evidence:
            entry = resolve(citation)
            encoded = canonical_json_bytes(entry)
            if encoded in resolved:
                raise ValueError("duplicate nomination citation")
            resolved[encoded] = entry
        ordered = group.members if group.relation == "subtype" else sorted(members)
        claim = {"relation": group.relation, "members": ordered,
                 "evidence": [resolved[k] for k in sorted(resolved)]}
        result.append((claim, group.rationale))
    return sorted(result, key=lambda entry: sorted(entry[0]["members"]))


def resolve_assessments(model, groups, document_paths, admission_limit):
    """Check all member and locator structure before reading the cited documents."""
    if not groups:
        return [], 0
    required = set()
    allowance = [admission_limit]
    resolver = citation_resolver(model, required, allowance)
    objects = ModelIndex.for_model(model).object_types_by_id()
    foreign = {r.element_id for r in model._provenance if r.origin != "model"}
    facts = frozenset(ModelIndex.for_model(model).role_object_types())
    claims = resolve_groups(groups, objects, foreign, resolver, facts=facts)
    _verify_documents(sorted(required), tuple(document_paths))
    return claims, admission_limit - allowance[0]


def _id_of(element):
    return element.get("id") if isinstance(element, dict) else getattr(element, "id", None)


def _writable(text, what):
    """Refuse TEXT the finder could not write out again: its output is UTF-8."""
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(f"{what} holds text that UTF-8 cannot write") from None


def resolve_missing_entities(model, proposals, document_paths):
    """Check each missing-entity proposal and locate its passages in the given documents.

    The id must be new to the model, a role is named once, and every span must
    lie inside a document of DOCUMENT_PATHS with that digest. The result
    carries each passage's excerpt digest.
    """
    if not proposals:
        return []
    index = ModelIndex.for_model(model)
    # One id namespace holds object types, fact types, operations and the ids constraints carry.
    taken = {*index.object_types_by_id(), *(row.get("id") for row in index.iter_fact_types_shared()),
             *(rule.get("id") for _ref, rule, _host in index.iter_constraints_shared()),
             *(_id_of(operation) for operation in getattr(model, "operations", None) or ())}
    texts = {}
    for path in document_paths:
        raw, stamp = read_input(path, input_policy.MAX_BYTES)
        texts[stamp.sha256] = canonical_document_text(raw)
    seen = set()
    result = []
    for data in proposals:
        try:
            proposal = MissingEntity.model_validate(data)
        except ValidationError as error:
            fields = ", ".join(".".join(map(str, e["loc"])) for e in error.errors(include_input=False)[:4])
            raise ValueError(f"invalid missing-entity proposal fields: {fields}") from error
        if proposal.id in taken or proposal.id in seen:
            raise ValueError("a missing-entity proposal names an id the model or the file already has")
        if len(set(proposal.roles)) != len(proposal.roles) or not proposal.rationale.strip():
            raise ValueError("a missing-entity proposal needs a reason and names each role once")
        if proposal.id != proposal.id.strip() or any(not role.strip() for role in proposal.roles):
            raise ValueError("a missing-entity proposal's id and roles are names, not blank or padded text")
        for text in (proposal.id, proposal.rationale, *proposal.roles):
            _writable(text, "a missing-entity proposal")
        seen.add(proposal.id)
        passages = {}
        for passage in proposal.evidence:
            span = passage.span
            text = texts.get(span.document_sha256)
            if text is None:
                if not document_paths:
                    raise FileNotFoundError(f"cited document is missing: {span.document_sha256}")
                raise ValueError(f"cited document digest unavailable: {span.document_sha256}")
            if not span.start < span.end <= len(text):
                raise ValueError("a missing-entity passage does not locate in its document")
            entry = {"bearing": passage.bearing,
                     "span": {**span.model_dump(), "excerpt_sha256": sha256_hex(text[span.start:span.end].encode("utf-8"))}}
            passages[canonical_json_bytes(entry)] = entry
        result.append({"id": proposal.id, "rationale": proposal.rationale, "roles": list(proposal.roles),
                       "evidence": [passages[key] for key in sorted(passages)]})
    return result


def nomination_schema(inventory):
    """Build a host-side output schema from the public finder inventory and v1 input types."""
    group = Assessment.model_json_schema()
    definitions = group.pop("$defs")
    eligible = inventory["eligible_nomination_members"]
    allowed = sorted({*eligible["root"], *eligible["read_only"]})
    if allowed:
        group["properties"]["members"]["items"]["enum"] = allowed
        definitions["Citation"]["properties"]["member"]["enum"] = allowed
    # A selector belongs to its declaration, including when another declaration
    # participates in the same passage. Declaration-only evidence remains valid.
    location_options = [{"properties": {"span": {"type": "null"}}}]
    for row in inventory["inventory"]:
        selectors = {}
        if inventory.get("schema_version") == 2:
            key = row["alias"]
            spans, occurrences = located_spans(row["declaration"].get("provenance"))
            samples = [span for _, span in occurrences]
        else:
            key, spans = row["id"], row["spans"]
            samples = ((entry["span"] for entry in row["sample_locators"])
                   if "sample_locators" in row else row["sample_spans"].values())
        for span in (*spans, *samples):
            selector = {field: span[field] for field in ("document_sha256", "start", "end")}
            selectors[canonical_json_bytes(selector)] = selector
        if selectors:
            location_options.append({"required": ["span"], "properties": {
                "declaration": {"const": key},
                "span": {"enum": [selectors[k] for k in sorted(selectors)]}}})
    definitions["Citation"]["anyOf"] = location_options
    if inventory.get("schema_version") == 2:
        values = [row["alias"] for row in inventory["inventory"]
                  if row["kind"] == "object" and row["declaration"]["kind"] == "value"]
        if values:
            group["allOf"] = [{"if": {"properties": {"members": {"contains": {"enum": values}}}},
                               "then": {"properties": {"members": {"items": {"enum": values}},
                                                       "relation": {"const": "equivalent"}}}}]
    multi = inventory.get("schema_version") == 2
    facts = [] if multi else sorted(row["id"] for row in inventory["inventory"] if row["kind"] == "fact")
    own_facts = [] if multi else [row["id"] for row in inventory["inventory"]
                                  if row["kind"] == "fact" and row["root_owned"]]
    entity_group = bool(eligible["root"]) and len(allowed) >= 2
    fact_group = bool(own_facts) and len(facts) >= 2
    if fact_group:
        # A group names object types, or fact types with any relation but subtype; never both.
        of_facts = {"properties": {"members": {"items": {"enum": facts}},
                                   "relation": {"enum": ["equivalent", "overlap", "distinct", "uncertain"]}}}
        of_objects = {"properties": {"members": {"items": {"enum": allowed}}}}
        group["properties"]["members"]["items"].pop("enum", None)
        definitions["Citation"]["properties"]["member"]["enum"] = sorted({*allowed, *facts})
        group["anyOf"] = [of_facts, *([of_objects] if entity_group else [])]
    groups = {"type": "array", "items": group}
    if not entity_group and not fact_group:
        groups["maxItems"] = 0
    extra = {}
    if not multi:
        entity = MissingEntity.model_json_schema()
        for name, definition in entity.pop("$defs").items():
            definitions.setdefault(name, definition)
        extra = {"missing_entities": {"type": "array", "items": entity}}
    binding = "subject" if multi else "model_sha256"
    return {
        "$defs": definitions,
        "type": "object",
        "additionalProperties": False,
        "required": ["version", binding, "groups"],
        "properties": {"version": {"const": 2 if multi else 1}, binding: {"const": inventory[binding]},
                       "groups": groups, **extra},
    }
