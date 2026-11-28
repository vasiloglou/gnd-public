"""Runtime and source generation for opt-in, model-bound Python population rows."""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar, Generic, TypeVar

from gnd.codegen.identifiers import IdentifierError, symbol_table
from gnd.model import load_model
from gnd.model_index import ModelIndex
from gnd.model_queries import CompositePrimitive
from gnd.population import (
    MAX_POPULATION_BYTES,
    PopulationLoadError,
    _build_population,
    _parse_document_bytes,
    read_population_bytes,
)
from gnd.popvalidate import _PRIMITIVE_PREDICATES

_TYPES = {"String": "str", "Binary": "str", "Date": "str", "DateTime": "str",
          "Integer": "int", "Duration": "int", "Float": "int | float", "Number": "int | float",
          "Boolean": "bool", "Decimal": "str", "Rational": "str"}


@dataclass(frozen=True)
class OpaqueValue:
    label: str

    def __post_init__(self) -> None:
        if not isinstance(self.label, str) or not self.label:
            raise ValueError("opaque values require a nonempty label")


class TypedRow:
    _fact: ClassVar[str]
    _components: ClassVar[dict[str, type[TypedRow]]] = {}
    _allows_opaque: ClassVar[bool] = True
    _roles: ClassVar[dict[str, tuple[str, str | None]]]

    def __post_init__(self) -> None:
        for wire, (field, primitive) in self._roles.items():
            value = getattr(self, field)
            if self._allows_opaque and isinstance(value, OpaqueValue):
                continue
            if wire in self._components:
                if type(value) is not self._components[wire]:
                    raise ValueError(f"{self._fact}.{wire} requires {self._components[wire].__name__}")
                continue
            predicate = _PRIMITIVE_PREDICATES.get(primitive or "")
            if predicate is not None:
                valid = predicate(value)
            else:
                valid = isinstance(value, (str, int, float)) and (
                    not isinstance(value, float) or math.isfinite(value))
            if not valid:
                raise ValueError(f"{self._fact}.{wire} requires {primitive or 'a scalar'}")


R = TypeVar("R", bound=TypedRow)


@dataclass(frozen=True)
class TypedPopulation(Generic[R]):
    rows: tuple[R, ...]
    _document: dict[str, Any]
    warnings: tuple[Any, ...]

    def to_document(self) -> dict[str, Any]:
        return deepcopy(self._document)


def _decode(document: dict[str, Any], model_path: str | Path, digest: str,
            classes: Mapping[str, type[R]]) -> TypedPopulation[R]:
    model = load_model(model_path)
    if ModelIndex.for_model(model).digest != digest:
        raise ValueError("typed rows require regeneration for this model")
    population = _build_population(document, model=model)
    if "covers" not in document["population"]:
        raise ValueError("typed population requires explicit covers")
    rows = []
    for fact, records in population.facts.items():
        cls = classes[fact]
        for record in records:
            fields = {}
            for key, value in record.items():
                if isinstance(value, dict) and set(value) == {"$opaque"}:
                    value = OpaqueValue(value["$opaque"])
                elif key in cls._components and isinstance(value, dict):
                    component = cls._components[key]
                    value = component(**{component._roles[k][0]: v for k, v in value.items()})
                fields[cls._roles[key][0]] = value
            rows.append(cls(**fields))
    canonical = deepcopy(document)
    for key in ("facts", "instances"):
        if key in canonical:
            canonical[key] = deepcopy(getattr(population, key))
    return TypedPopulation(tuple(rows), canonical, tuple(population.warnings))


def read_typed(path: str | Path, model_path: str | Path, digest: str,
               classes: Mapping[str, type[R]]) -> TypedPopulation[R]:
    source = Path(path)
    raw = read_population_bytes(source)
    if len(raw) > MAX_POPULATION_BYTES:
        raise PopulationLoadError("population exceeds the native byte cap")
    document = _parse_document_bytes(raw, suffix=source.suffix, source=str(source))
    return _decode(document, model_path, digest, classes)


def build_typed(rows: Iterable[R], covers: Iterable[str], model_path: str | Path, digest: str,
                classes: Mapping[str, type[R]], source: str, instances=None, model_id=None,
                label=None, producer=None, format_version=None) -> TypedPopulation[R]:
    if isinstance(covers, (str, bytes)):
        raise TypeError("covers must be a sequence of fact ids")
    facts: dict[str, list[dict[str, Any]]] = {}
    has_opaque = False
    for row in rows:
        if not isinstance(row, TypedRow) or classes.get(row._fact) is not type(row):
            raise ValueError("row belongs to a different generated interface")
        record = {}
        for key, (field, _) in row._roles.items():
            value = getattr(row, field)
            if isinstance(value, OpaqueValue):
                has_opaque = True
                value = {"$opaque": value.label}
            elif key in row._components:
                value = {k: getattr(value, field_name) for k, (field_name, _) in value._roles.items()}
            record[key] = value
        facts.setdefault(row._fact, []).append(record)
    document = {"population": {"model": str(model_path), "source": source, "covers": list(covers)},
                "facts": facts}
    for key, value in (("model_id", model_id), ("producer", producer), ("label", label)):
        if value is not None:
            document["population"][key] = value
    if instances is not None:
        document["instances"] = instances
    if format_version is not None or has_opaque:
        document["format_version"] = 2 if format_version is None else format_version
    return _decode(document, model_path, digest, classes)


def render_typed_rows(model, model_path):
    index = ModelIndex.for_model(model)
    if index.digest is None:
        raise IdentifierError("typed rows require a canonical model identity")
    facts = index.role_object_types()
    symbols = symbol_table(facts, kind="fact type")
    lines = ["from __future__ import annotations", "import builtins as _b", "from collections.abc import Iterable",
             "from dataclasses import dataclass", "from pathlib import Path",
             "from typing import Any, ClassVar, TypeAlias",
             "from gnd.codegen.typed_rows import OpaqueValue as OpaqueValue, TypedPopulation, TypedRow, build_typed, read_typed", ""]
    entries = []
    value_classes = {}
    def emit_class(cls, identifier, layout, components, *, opaque):
        lines.extend(["", "@dataclass(frozen=True)", f"class {cls}(TypedRow):",
                      f"    _fact: ClassVar[_b.str] = {identifier!r}",
                      f"    _roles: ClassVar[_b.dict[_b.str, _b.tuple[_b.str, _b.str | None]]] = {layout!r}"])
        if not opaque:
            lines.append("    _allows_opaque: ClassVar[_b.bool] = False")
        if components:
            registry = ", ".join(f"{wire!r}: {value}" for wire, value in components.items())
            lines.append(f"    _components: ClassVar[_b.dict[_b.str, _b.type[TypedRow]]] = {{{registry}}}")
        for wire, (field, primitive) in layout.items():
            annotation = _TYPES.get(primitive, "str | int | float | bool")
            scalar = components.get(wire) or " | ".join("_b." + token for token in annotation.split(" | "))
            lines.append(f"    {field}: {scalar}" + (" | OpaqueValue" if opaque else ""))

    declared = {name: primitive for name in index.object_types_by_id()
                if isinstance(primitive := index.primitive(name, variant="strict"), CompositePrimitive)}
    owners = {primitive: primitive.removeprefix("Composite:") for primitive in declared.values()}
    names = symbol_table(owners.values(), kind="composite value type")
    for primitive, owner in owners.items():
        cls = "Value_" + names[owner]
        value_classes[primitive] = cls
        fields = symbol_table(dict(primitive.fields), kind=f"component of {owner}")
        layout = {key: (fields[key], scalar) for key, scalar in primitive.fields}
        emit_class(cls, owner, layout, {}, opaque=False)
    for fact, roles in facts.items():
        cls = "Row_" + symbols[fact]
        entries.append((fact, cls))
        fields = symbol_table(roles, kind=f"role of {fact}")
        layout = {key: (fields[key], index.primitive(obj, variant="strict")) for key, obj in roles.items()}
        components = {key: value_classes[primitive] for key, (_, primitive) in layout.items()
                      if primitive in value_classes}
        emit_class(cls, fact, layout, components, opaque=True)
    union = " | ".join(cls for _, cls in entries) or "TypedRow"
    registry = ", ".join(f"{fact!r}: {cls}" for fact, cls in entries)
    lines.extend(["", f"Row: TypeAlias = {union}", f"_classes: dict[str, type[Row]] = {{{registry}}}",
                  f"_model = {str(Path(model_path).absolute())!r}", f"_digest = {index.digest!r}", "",
                  "def make_population(rows: Iterable[Row], *, covers: Iterable[str],",
                  "                    model_path: str | Path = _model, source: str = 'fixture',",
                  "                    instances: dict[str, list[Any]] | None = None, model_id: str | None = None,",
                  "                    label: str | None = None, producer: str | None = None,",
                  "                    format_version: int | None = None) -> TypedPopulation[Row]:",
                  "    return build_typed(rows, covers, model_path, _digest, _classes, source,",
                  "                       instances, model_id, label, producer, format_version)", "",
                  "def read_population(path: str | Path, *, model_path: str | Path = _model) -> TypedPopulation[Row]:",
                  "    return read_typed(path, model_path, _digest, _classes)", ""])
    return "\n".join(lines)
