"""Shared input shapes and temporary model declarations for needs and question rules."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from gnd.datafile import candidate_text
from gnd.model import (
    MAX_MODEL_BYTES,
    Model,
    json_document,
    load_model_bytes,
    load_model_bytes_composed,
    parse_model_document,
)
from gnd.model_index import ModelIndex
from gnd.safefs import read_bytes_bounded

MAX_TEXT = 512
MAX_INTEGER_BITS = 256


class ShapeError(ValueError):
    """An input file this reader refuses, with the JSON path of the fault."""

    def __init__(self, path: str, message: str):
        super().__init__(f"{path}: {message}")
        self.path = path
        self.message = message


# --- Reader ---

def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value or len(value) > MAX_TEXT:
        raise ShapeError(path, f"expected a nonempty string of at most {MAX_TEXT} characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ShapeError(path, "expected text that UTF-8 can write") from error
    return value


def _mapping(value: Any, path: str, allowed: tuple[str, ...], required: tuple[str, ...] = ()) -> dict:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ShapeError(path, "expected a mapping with string keys")
    unknown = sorted(set(value) - set(allowed))
    if unknown:
        raise ShapeError(path, f"unknown key {unknown[0]!r}")
    for key in required:
        if key not in value:
            raise ShapeError(path, f"missing key {key!r}")
    return value


def _sequence(value: Any, path: str, most: int, least: int = 1) -> list:
    if not isinstance(value, list) or not least <= len(value) <= most:
        raise ShapeError(path, f"expected a list of {least} to {most} items")
    return value


class TemporaryDeclarations:
    """Recompose the authored root only. Included declarations retain their own origins."""

    def __init__(self, path: str | Path, model: Model):
        self.path = Path(path).absolute()
        index = ModelIndex.for_model(model)
        self.taken = set(index.role_object_types()) | set(index.object_types_by_id())
        self.taken.update(str(c["id"]) for _, c, _ in index.iter_constraints_shared() if c.get("id"))
        self.composed = bool(model.includes or model.reference_populations)
        self.render = candidate_text if model.includes and self.path.suffix != ".json" else json.dumps
        if model.includes:
            data = read_bytes_bounded(path, max_bytes=MAX_MODEL_BYTES)
            self.root = json_document(parse_model_document(data, source=path), refuse=False)
        else:
            self.root = model.model_dump(mode="json", exclude_none=True, exclude_unset=True, exclude={"warnings"})

    def load(self, facts: list[dict], objects: tuple | list = ()) -> Model:
        document = {**self.root, "fact_types": [*(self.root.get("fact_types") or ()), *facts]}
        if objects:
            document["object_types"] = [*(self.root.get("object_types") or ()), *objects]
        data = self.render(document).encode()
        if self.composed:
            return load_model_bytes_composed(data, source=self.path, root=self.path.parent)
        return load_model_bytes(data, source=self.path.with_suffix(".json"))
