"""One guarded reader for the small data files GND takes from a host or an agent.

A needs file, a decisions file and their like are untrusted input: each is
read under a byte cap, through the guarded reader of model files (strict
JSON for a ``.json`` source, else YAML behind the alias and event guard),
and handed on as plain built-in data. This reader does not expand the
authoring keys a model file may carry.
"""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML

__all__ = ["DataFileError", "candidate_text", "load_model_file", "parse_data", "parse_failures", "plain", "read_data_file"]


class DataFileError(ValueError):
    """A data file that is too large or is not a YAML or JSON document this reader accepts."""


def _kept(character: str) -> str:
    """``character`` as YAML keeps it inside a double-quoted JSON string."""
    if character == " " or character.isprintable():
        return character
    code = ord(character)
    return f"\\u{code:04x}" if code < 0x10000 else f"\\U{code:08x}"


def candidate_text(document: dict[str, Any]) -> str:
    """JSON is a YAML subset; the shipped proposal fixtures carry the same form.

    A valid YAML model may hold values JSON cannot spell, such as an unquoted
    date; such a document is written as block YAML instead, which evolve parses
    back to the same values its replay produces (review R7).

    A character YAML does not keep raw (a control, NEL, DEL, a line separator,
    a byte-order mark) is written as an escape, so evolve reads the constant
    discover checked (IK5-Q4)."""
    try:
        text = json.dumps(document, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        return "".join(_kept(character) for character in text) + "\n"
    except (TypeError, ValueError):
        # ValueError: a non-finite float, which YAML spells .inf or .nan (IKE-Q1).
        stream = io.StringIO()
        yaml = YAML(typ="safe")
        yaml.default_flow_style = False
        yaml.width = 4096
        # The emitter writes NEL and line separators raw, which its reader then
        # folds; ASCII-only output escapes them (IK5-Q4).
        yaml.allow_unicode = False
        # No anchors: an aliased node would load as an anchored scalar subclass,
        # which the model loader rightly refuses for exact integers.
        yaml.representer.ignore_aliases = lambda *_: True
        yaml.dump(document, stream)
        return stream.getvalue()


def plain(value: Any, *, explicit_strings: bool = False) -> Any:
    """VALUE as plain data: the YAML reader's own scalar and container classes become the built-in ones.

    An anchored or specially written integer is an integer, an anchored
    boolean is a boolean. With explicit_strings, normalize !!str on keys
    and values, refusing collisions and unsupported tags. Other callers
    retain their original scalar and key policies.
    """
    from collections.abc import Mapping

    from ruamel.yaml.comments import CommentedOrderedMap, TaggedScalar
    from ruamel.yaml.scalarbool import ScalarBoolean

    if explicit_strings:
        if isinstance(value, TaggedScalar) and value.tag.value == "tag:yaml.org,2002:str":
            return str(value.value)
        if getattr(getattr(value, "tag", None), "value", None) or isinstance(value, CommentedOrderedMap):
            raise DataFileError("unsupported YAML tag")

    if isinstance(value, ScalarBoolean):
        return bool(value)
    if value is None or isinstance(value, bool):
        return value
    for kind in (int, float, str):
        if isinstance(value, kind):
            return kind(value)
    if isinstance(value, Mapping):
        result = {}
        for key, item in value.items():
            normalized = plain(key, explicit_strings=explicit_strings)
            if explicit_strings and normalized in result:
                raise DataFileError("duplicate key after scalar conversion")
            result[normalized] = plain(item, explicit_strings=explicit_strings)
        return result
    if isinstance(value, (list, tuple)):
        return [plain(item, explicit_strings=explicit_strings) for item in value]
    return value


def parse_failures() -> tuple[type[BaseException], ...]:
    """The ways the guarded reader, or a YAML tag's constructor under it, can fail on bytes it does not accept."""
    from ruamel.yaml.error import YAMLError

    return (YAMLError, ArithmeticError, AssertionError, AttributeError, LookupError, TypeError, ValueError, RecursionError)


def parse_data(data: bytes, *, source: str | Path, max_bytes: int, explicit_strings: bool = False) -> Any:
    """The document in DATA as plain data; raises DataFileError."""
    from gnd.errors import ModelLoadError
    from gnd.model._parsing import _parse_model_document

    if len(data) > max_bytes:
        raise DataFileError(f"larger than {max_bytes} bytes")
    try:
        return plain(_parse_model_document(data, source=Path(source)), explicit_strings=explicit_strings)
    except (ModelLoadError, *parse_failures()) as error:
        raise DataFileError("not a YAML or JSON document this reader accepts") from error


def load_model_file(path: str | Path) -> Any:
    """The model at PATH, composed and validated; bytes the reader cannot parse raise ModelLoadError, never another class.

    The loader's own refusals and a missing or unreadable file pass through
    as they are.
    """
    from gnd.errors import (
        ModelLoadError,
        ModelValidationError,
        PopulationLoadError,
        ReferenceInputError,
    )
    from gnd.model import load_model

    try:
        return load_model(path)
    except (ModelLoadError, ModelValidationError, PopulationLoadError, ReferenceInputError, OSError):
        raise
    except parse_failures() as error:
        raise ModelLoadError("not a model file this reader accepts") from error


def read_data_file(path: str | Path, *, max_bytes: int, explicit_strings: bool = False) -> Any:
    """The document at PATH as plain data, read under MAX_BYTES; raises DataFileError.

    A missing file raises FileNotFoundError and an unreadable one OSError, as
    the bounded reader does.
    """
    from gnd.safefs import read_bytes_bounded

    try:
        data = read_bytes_bounded(path, max_bytes=max_bytes)
    except ValueError as error:
        raise DataFileError(f"larger than {max_bytes} bytes") from error
    return parse_data(data, source=path, max_bytes=max_bytes, explicit_strings=explicit_strings)
