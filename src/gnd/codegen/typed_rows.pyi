from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar, Generic, TypeVar

@dataclass(frozen=True)
class OpaqueValue:
    label: str

class TypedRow:
    _fact: ClassVar[str]
    _roles: ClassVar[dict[str, tuple[str, str | None]]]
    _components: ClassVar[dict[str, type[TypedRow]]]
    _allows_opaque: ClassVar[bool]
    def __post_init__(self) -> None: ...

_R = TypeVar("_R", bound=TypedRow)

@dataclass(frozen=True)
class TypedPopulation(Generic[_R]):
    rows: tuple[_R, ...]
    _document: dict[str, Any]
    warnings: tuple[Any, ...]
    def to_document(self) -> dict[str, Any]: ...

def read_typed(path: str | Path, model_path: str | Path, digest: str,
               classes: Mapping[str, type[_R]]) -> TypedPopulation[_R]: ...
def build_typed(rows: Iterable[_R], covers: Iterable[str], model_path: str | Path, digest: str,
                classes: Mapping[str, type[_R]], source: str,
                instances: dict[str, list[Any]] | None = ..., model_id: str | None = ...,
                label: str | None = ..., producer: str | None = ...,
                format_version: int | None = ...) -> TypedPopulation[_R]: ...
def render_typed_rows(model: Any, model_path: str | Path) -> str: ...
