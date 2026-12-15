"""One guarded reader for the small data files GND takes from a host or an agent.

A needs file, a decisions file and their like are untrusted input: each is
read under a byte cap, through the guarded reader of model files (strict
JSON for a ``.json`` source, else YAML behind the alias and event guard),
and handed on as plain built-in data. This reader does not expand the
authoring keys a model file may carry.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

__all__ = ["DataFileError", "load_model_file", "parse_data", "parse_failures", "plain", "read_data_file"]


class DataFileError(ValueError):
    """A data file that is too large or is not a YAML or JSON document this reader accepts."""


def plain(value: Any) -> Any:
    """VALUE as plain data: the YAML reader's own scalar and container classes become the built-in ones.

    An anchored or specially written integer is an integer, an anchored
    boolean is a boolean. A value of any other class is left as it is and is
    refused where it is read.
    """
    from collections.abc import Mapping

    from ruamel.yaml.scalarbool import ScalarBoolean

    if isinstance(value, ScalarBoolean):
        return bool(value)
    if value is None or isinstance(value, bool):
        return value
    for kind in (int, float, str):
        if isinstance(value, kind):
            return kind(value)
    if isinstance(value, Mapping):
        return {plain(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    return value


def parse_failures() -> tuple[type[BaseException], ...]:
    """The ways the guarded reader, or a YAML tag's constructor under it, can fail on bytes it does not accept."""
    from ruamel.yaml.error import YAMLError

    return (YAMLError, ArithmeticError, AssertionError, AttributeError, LookupError, TypeError, ValueError, RecursionError)


def parse_data(data: bytes, *, source: str | Path, max_bytes: int) -> Any:
    """The document in DATA as plain data; raises DataFileError."""
    from gnd.errors import ModelLoadError
    from gnd.model._parsing import _parse_model_document

    if len(data) > max_bytes:
        raise DataFileError(f"larger than {max_bytes} bytes")
    try:
        return plain(_parse_model_document(data, source=Path(source)))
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


def read_data_file(path: str | Path, *, max_bytes: int) -> Any:
    """The document at PATH as plain data, read under MAX_BYTES; raises DataFileError.

    A missing file raises FileNotFoundError and an unreadable one OSError, as
    the bounded reader does.
    """
    from gnd.safefs import read_bytes_bounded

    try:
        data = read_bytes_bounded(path, max_bytes=max_bytes)
    except ValueError as error:
        raise DataFileError(f"larger than {max_bytes} bytes") from error
    return parse_data(data, source=path, max_bytes=max_bytes)
