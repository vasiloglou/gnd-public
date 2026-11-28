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
          "Boolean": "bool"}


class TypedRow:
    _fact: ClassVar[str]
    _roles: ClassVar[dict[str, tuple[str, str | None]]]

    def __post_init__(self) -> None:
        for wire, (field, primitive) in self._roles.items():
            value = getattr(self, field)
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
            rows.append(cls(**{cls._roles[key][0]: value for key, value in record.items()}))
    return TypedPopulation(tuple(rows), deepcopy(document))


def read_typed(path: str | Path, model_path: str | Path, digest: str,
               classes: Mapping[str, type[R]]) -> TypedPopulation[R]:
    source = Path(path)
    raw = read_population_bytes(source)
    if len(raw) > MAX_POPULATION_BYTES:
        raise PopulationLoadError("population exceeds the native byte cap")
    document = _parse_document_bytes(raw, suffix=source.suffix, source=str(source))
    return _decode(document, model_path, digest, classes)


def build_typed(rows: Iterable[R], covers: Iterable[str], model_path: str | Path, digest: str,
                classes: Mapping[str, type[R]], source: str) -> TypedPopulation[R]:
    if isinstance(covers, (str, bytes)):
        raise TypeError("covers must be a sequence of fact ids")
    facts: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        if not isinstance(row, TypedRow) or classes.get(row._fact) is not type(row):
            raise ValueError("row belongs to a different generated interface")
        facts.setdefault(row._fact, []).append({key: getattr(row, field)
                                               for key, (field, _) in row._roles.items()})
    document = {"population": {"model": str(model_path), "source": source, "covers": list(covers)},
                "facts": facts}
    return _decode(document, model_path, digest, classes)


def render_typed_rows(model, model_path):
    index = ModelIndex.for_model(model)
    if index.digest is None:
        raise IdentifierError("typed rows require a canonical model identity")
    facts = index.role_object_types()
    symbols = symbol_table(facts, kind="fact type")
    lines = ["from __future__ import annotations", "from collections.abc import Iterable",
             "from dataclasses import dataclass", "from pathlib import Path",
             "from typing import ClassVar, TypeAlias",
             "from gnd.codegen.typed_rows import TypedPopulation, TypedRow, build_typed, read_typed", ""]
    entries = []
    for fact, roles in facts.items():
        cls = "Row_" + symbols[fact]
        entries.append((fact, cls))
        fields = symbol_table(roles, kind=f"role of {fact}")
        layout = {key: (fields[key], index.primitive(obj, variant="strict")) for key, obj in roles.items()}
        lines.extend(["", "@dataclass(frozen=True)", f"class {cls}(TypedRow):",
                      f"    _fact: ClassVar[str] = {fact!r}",
                      f"    _roles: ClassVar[dict[str, tuple[str, str | None]]] = {layout!r}"])
        for name, primitive in layout.values():
            lines.append(f"    {name}: {_TYPES.get(primitive, 'str | int | float | bool')}")
    union = " | ".join(cls for _, cls in entries) or "TypedRow"
    registry = ", ".join(f"{fact!r}: {cls}" for fact, cls in entries)
    lines.extend(["", f"Row: TypeAlias = {union}", f"_classes: dict[str, type[Row]] = {{{registry}}}",
                  f"_model = {str(model_path)!r}", f"_digest = {index.digest!r}", "",
                  "def make_population(rows: Iterable[Row], *, covers: Iterable[str],",
                  "                    model_path: str | Path = _model, source: str = 'fixture') -> TypedPopulation[Row]:",
                  "    return build_typed(rows, covers, model_path, _digest, _classes, source)", "",
                  "def read_population(path: str | Path, *, model_path: str | Path = _model) -> TypedPopulation[Row]:",
                  "    return read_typed(path, model_path, _digest, _classes)", ""])
    return "\n".join(lines)
