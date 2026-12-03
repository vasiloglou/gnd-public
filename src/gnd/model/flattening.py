"""Canonical re-entry bytes and provenance for a resolved model include root."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from gnd.artifacts import canonical_json_bytes, sha256_hex
from gnd.documents import Model, NestedIncludedFile
from gnd.errors import ModelLoadError, ModelValidationError, ReferenceInputError, ValidationIssue
from gnd.model import _finish_model, _model_warnings, parse_model_document
from gnd.model._documents import model_wire
from gnd.model._includes import direct_declarations
from gnd.model._validation import MAX_MODEL_BYTES


class FlatteningError(ValueError):
    """A resolved model cannot be represented within the flat wire contract."""


@dataclass(frozen=True)
class FlattenedModel:
    model_bytes: bytes
    record_bytes: bytes
    model: Model


def flatten_model(model: Model) -> FlattenedModel:
    """Serialize an include snapshot made by the model loader."""
    includes = direct_declarations(model._included)
    if not includes or includes != model.includes or model._authored_sha256 is None:
        raise FlatteningError("flattening requires a resolved include root")
    origins = [asdict(origin) for origin in sorted(model._provenance, key=lambda item: item.composed_address)]
    nested = model.version == 6
    if nested:
        from gnd.values import vocabulary_digest

        if model._composed_vocabulary_digest != vocabulary_digest(model):
            raise FlatteningError("composed model changed after resolution")
        owners = {"model": ((), model._authored_sha256, (model.source or {}).get("mode"))}
        includes = []
        for pin in model._included:
            if not isinstance(pin, NestedIncludedFile) or sha256_hex(pin.raw) != pin.sha256:
                raise FlatteningError("invalid nested dependency capture")
            mode = (pin.source or {}).get("mode")
            owners[f"includes[{pin.id}]"] = (pin.id_path, pin.sha256, mode)
            includes.append({"id": pin.id_path[-1], "id_path": list(pin.id_path),
                             "declared_path": pin.declared_path, "path": pin.path,
                             "sha256": pin.sha256, "source_mode": mode})
        for row in origins:
            if row["origin"] not in owners:
                raise FlatteningError("origin names an unknown nested dependency")
            ids, digest, mode = owners[row["origin"]]
            row.update(id_path=list(ids), owner_sha256=digest, source_mode=mode)

    wire = model_wire(model)
    wire.pop("includes")
    wire.pop("fact_type_constraints", None)
    flat_bytes = canonical_json_bytes(wire)
    if len(flat_bytes) > MAX_MODEL_BYTES:
        raise FlatteningError("flattening: flat model exceeds the model byte limit")

    try:
        reopened = _load_projection(flat_bytes, model)
    except ModelValidationError as error:
        issue = ValidationIssue(path="$", rule_id="flattening:re-entry", message="Flat model failed validation")
        raise ModelValidationError([issue, *error.issues], error.warnings) from error
    except (ModelLoadError, ReferenceInputError) as error:
        raise FlatteningError(f"flattening:re-entry: {error}") from error
    original = model.model_dump(exclude={"warnings", "includes", "fact_type_constraints"})
    if original != reopened.model_dump(exclude={"warnings"}):
        raise FlatteningError("flattening would change model values on re-entry")

    record = canonical_json_bytes({
        "format": "gnd-flattening/2" if nested else "gnd-flattening/1",
        "root_sha256": model._authored_sha256,
        "includes": includes,
        "flat_model_sha256": sha256_hex(flat_bytes),
        "origins": origins,
    })
    if len(record) > MAX_MODEL_BYTES:
        raise FlatteningError("flattening: record exceeds the model byte limit")
    return FlattenedModel(flat_bytes, record, reopened)


def _load_projection(data: bytes, root: Model) -> Model:
    document = parse_model_document(data, source="flat.orm.json")
    warnings = _model_warnings(document, root._provenance, flat_root=True)
    return _finish_model(document, _warnings=warnings)
