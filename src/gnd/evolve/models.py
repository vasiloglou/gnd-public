"""Closed evidence models for staged ORM evolution."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from enum import StrEnum
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Annotated, Any, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationError,
    field_validator,
    model_serializer,
    model_validator,
)

from gnd import input_policy as _rf7_input

LEGACY_EVOLUTION_SCHEMA_VERSION = 1
#: /2 the locator wire, /3 the tracked-roster wire (v5.1 Phase 3, D-P3.4). A
#: linked project is identified by the leaves the CALLER listed. Read
#: compatibility is total; only STARTING or FINISHING is version-restricted.
LOCATOR_EVOLUTION_SCHEMA_VERSION = 2
EVOLUTION_SCHEMA_VERSION = 3
EVOLUTION_SCHEMA_VERSIONS = (1, 2, 3)

#: The stable name a finalization refusal carries when the pending state
#: predates the roster wire, so a caller branches on the rule, not a substring.
EVOLUTION_READ_ONLY_PENDING = "evolution:old-pending-read-only"

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
StableId = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$",
    ),
]
Sha256String = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
_CONFORMANCE_EXIT_PRECEDENCE = {0: 0, 13: 1, 3: 2, 66: 3, 74: 4}


class _FrozenDict(dict[str, Any]):
    """A JSON mapping that serializes normally but rejects every mutation."""

    @staticmethod
    def _immutable(*_args: Any, **_kwargs: Any) -> None:
        raise TypeError("evolution evidence is recursively immutable")

    __setitem__ = _immutable
    __delitem__ = _immutable
    clear = _immutable
    pop = _immutable
    popitem = _immutable
    setdefault = _immutable
    update = _immutable


def _freeze_json(value: Any) -> Any:
    if isinstance(value, dict):
        return _FrozenDict({str(key): _freeze_json(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze_json(item) for item in value)
    return value


def _canonical_json(value: Any) -> str:
    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json")
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def conformance_payload_sha256(value: Any) -> str:
    rendered = json.dumps(
        value,
        indent=2,
        ensure_ascii=False,
        sort_keys=True,
        allow_nan=False,
    )
    return hashlib.sha256(rendered.encode("utf-8")).hexdigest()


class _ClosedFrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def _version_validation_error(model_name: str, version: Any) -> ValidationError:
    return ValidationError.from_exception_data(
        model_name,
        [
            {
                "type": "literal_error",
                "loc": ("schema_version",),
                "input": version,
                "ctx": {
                    "expected": ", ".join(map(str, EVOLUTION_SCHEMA_VERSIONS))
                },
            }
        ],
    )


def _json_document(value: str | bytes | bytearray) -> Any:
    if isinstance(value, bytearray):
        value = bytes(value)
    return _rf7_input.loads(value)


def _relative_posix(value: Any, field: str) -> str:
    """The one spelling rule for every caller-supplied relative path here:
    shared by the project locator and by each roster leaf, so a path one would
    refuse cannot be admissible to the other; and decidable from the STRING
    with no filesystem access, which is what lets a hostile roster be rejected
    before anything is opened."""

    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a nonempty relative path")
    if "\x00" in value:
        raise ValueError(f"{field} contains a NUL byte")
    if value != value.strip() or "\\" in value:
        raise ValueError(f"{field} must use normalized POSIX spelling")
    posix, windows = PurePosixPath(value), PureWindowsPath(value)
    if (
        posix.is_absolute()
        or windows.is_absolute()
        or bool(posix.root)
        or bool(windows.root)
        or bool(windows.drive)
        or value.startswith(("/", "\\"))
    ):
        raise ValueError(f"{field} must be relative")
    if any(part in {"", ".", ".."} for part in posix.parts) or ".." in windows.parts:
        raise ValueError(f"{field} contains a parent or non-normal component")
    if not posix.parts or value != PurePosixPath(*posix.parts).as_posix():
        raise ValueError(f"{field} must use normalized POSIX spelling")
    return value


class ProjectLocator(_ClosedFrozenModel):
    """One lexical project coordinate relative to the trusted allowed root."""

    base: Literal["allowed-project-root"]
    path: str

    @field_validator("path")
    @classmethod
    def _normalized_relative_posix_path(cls, value: str) -> str:
        return _relative_posix(value, "project locator path")


class TrackedRoster(_ClosedFrozenModel):
    """The leaves a caller declares this project to consist of.

    ``gnd`` never derives these paths and never consults Git; it reads only what
    it is handed and has no opinion about anything absent from it (r2 R5). An
    EMPTY roster is legal and explicit -- a narrower claim than the whole tree,
    not a missing field.
    """

    schema_version: Literal[1] = 1
    paths: tuple[str, ...] = ()

    @field_validator("paths")
    @classmethod
    def _sorted_unique_leaves(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        for path in value:
            _relative_posix(path, "tracked roster path")
        if len(set(value)) != len(value):
            raise ValueError("tracked roster paths must be unique")
        if list(value) != sorted(value):
            raise ValueError("tracked roster paths must be sorted")
        return value


class CommittedText(_ClosedFrozenModel):
    """Exact UTF-8 text bytes together with their media type and identity."""

    media_type: NonEmptyString
    encoding: Literal["utf-8"] = "utf-8"
    text: str
    sha256: Sha256String

    @classmethod
    def from_text(cls, text: str, *, media_type: str) -> CommittedText:
        return cls(
            media_type=media_type,
            encoding="utf-8",
            text=text,
            sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        )

    @model_validator(mode="after")
    def _digest_matches(self) -> CommittedText:
        actual = hashlib.sha256(self.text.encode(self.encoding)).hexdigest()
        if actual != self.sha256:
            raise ValueError(f"text digest mismatch: declared {self.sha256}, computed {actual}")
        return self


class EvolutionOperationKind(StrEnum):
    ADD = "add"
    MODIFY = "modify"
    RENAME = "rename"
    DELETE = "delete"
    REPIN_INCLUDE = "repin-include"


class IncludeLocator(_ClosedFrozenModel):
    locator_kind: Literal["include"] = "include"
    include_id: str = Field(strict=True, min_length=1, max_length=128)

    def reference(self) -> str:
        return f"includes[{json.dumps(self.include_id, ensure_ascii=True)}]"


def _include_declaration(value: Any) -> None:
    from gnd.errors import ModelValidationError
    from gnd.model._includes import parse_declarations

    try:
        parse_declarations({"version": 5, "includes": [value]})
    except ModelValidationError as error:
        raise ValueError("invalid include declaration") from error


class IncludeSnapshot(_ClosedFrozenModel):
    id: str = Field(strict=True, min_length=1, max_length=128)
    path: str
    sha256: Sha256String
    content: CommittedText

    @model_validator(mode="after")
    def _bound(self) -> IncludeSnapshot:
        _include_declaration({"id": self.id, "path": self.path, "sha256": self.sha256})
        if self.sha256 != self.content.sha256:
            raise ValueError("include snapshot does not match its declaration")
        return self


class NestedIncludeSnapshot(_ClosedFrozenModel):
    id_path: tuple[str, ...] = Field(min_length=1, max_length=8)
    path: str
    sha256: Sha256String
    content: CommittedText

    @model_validator(mode="after")
    def _bound(self) -> NestedIncludeSnapshot:
        if any(not 1 <= len(part) <= 128 for part in self.id_path) or self.sha256 != self.content.sha256:
            raise ValueError("invalid nested include snapshot")
        return self


def nested_snapshot_bytes(snapshots):
    from gnd.model._validation import MAX_MODEL_BYTES

    if len(snapshots) > 64:
        raise ValueError('too many nested snapshots')
    result = {}
    remaining = 32 * 1024 * 1024
    for row in snapshots:
        if not isinstance(row, NestedIncludeSnapshot):
            raise TypeError('invalid nested snapshot')
        limit = min(MAX_MODEL_BYTES, remaining)
        if len(row.content.text) > limit:
            raise ValueError('nested snapshots exceed the captured byte limit')
        raw = row.content.text.encode('utf-8')
        if len(raw) > limit:
            raise ValueError('nested snapshots exceed the captured byte limit')
        remaining -= len(raw)
        key = json.dumps(row.id_path, ensure_ascii=True, separators=(',', ':'))
        if key in result:
            raise ValueError('duplicate nested snapshot')
        result[key] = raw
    return result


def verify_nested_snapshots(document, snapshots):
    from gnd.model._includes import compose

    history = nested_snapshot_bytes(snapshots)
    _, _, pins = compose(document, descriptor=None, source='model.orm.yaml', historical=history)
    if [(p.id_path, p.path, p.sha256) for p in pins] != [(s.id_path, s.path, s.sha256) for s in snapshots]:
        raise ValueError('captures differ from the declared nested closure')


class ElementLocator(_ClosedFrozenModel):
    """One top-level, id-addressed model element.

    ``operations`` joins the collection literal for ORM+ v2. It is admitted so
    that a purely ADDITIVE operation delta — the shape of ordinary feature work
    after adoption — has a tool that owns it; every other operation delta is
    refused by the service's gate, not by this literal."""

    locator_kind: Literal["element"] = "element"
    collection: Literal["object_types", "fact_types", "operations"]
    element_id: NonEmptyString

    def reference(self) -> str:
        return f"{self.collection}[{self.element_id}]"


class RoleLocator(_ClosedFrozenModel):
    locator_kind: Literal["role"] = "role"
    fact_type_id: NonEmptyString
    role_name: NonEmptyString

    def reference(self) -> str:
        return f"fact_types[{self.fact_type_id}].roles[{self.role_name}]"


class ConstraintLocator(_ClosedFrozenModel):
    locator_kind: Literal["constraint"] = "constraint"
    host: Literal["model", "fact_type", "included_fact_type"]
    host_id: NonEmptyString | None = None
    family: NonEmptyString
    canonical_before_sha256: Sha256String | None = None
    duplicate_occurrence: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def _host_identity_is_complete(self) -> ConstraintLocator:
        if self.host != "model" and self.host_id is None:
            raise ValueError("fact_type constraint locators require host_id")
        if self.host == "model" and self.host_id is not None:
            raise ValueError("model constraint locators cannot carry host_id")
        return self

    def reference(self) -> str:
        host = ("model" if self.host == "model" else
                f"{'fact_type_constraints' if self.host == 'included_fact_type' else 'fact_types'}[{self.host_id}]")
        identity = self.canonical_before_sha256 or "new"
        return f"{host}.constraints[{self.family}:{identity}:{self.duplicate_occurrence}]"


class ModelIdentityLocator(_ClosedFrozenModel):
    """The atomic top-level ``version``/``model_id`` identity pair."""

    locator_kind: Literal["model-identity"] = "model-identity"

    def reference(self) -> str:
        return "model.identity"


class SourceDocumentLocator(_ClosedFrozenModel):
    """One declared ``source.documents`` entry of an unattended model, by its digest (UG3).

    Admitted in proposal ``schema_version`` 3 only: the v1 and v2 graphs are
    frozen, so a v1 or v2 proposal that carries it is refused when it is read."""

    locator_kind: Literal["source-document"] = "source-document"
    sha256: Sha256String

    def reference(self) -> str:
        return f"source.documents[{self.sha256}]"


StableLocator = ElementLocator | RoleLocator | ConstraintLocator | ModelIdentityLocator | SourceDocumentLocator | IncludeLocator

_SOURCE_DOCUMENT_KEYS = frozenset({"sha256", "label"})


def _refuse_source_documents_before_v3(
    schema_version: int, operations: tuple[Any, ...], label: str
) -> None:
    """UG3-D10 (a): the v1 and v2 graphs are frozen, so every reader of an outer
    document that carries operations (a proposal, a record) refuses the locator
    below version 3 when it is read, before any version gate (exit 3)."""
    if schema_version != EVOLUTION_SCHEMA_VERSION and any(
        isinstance(item.locator, SourceDocumentLocator) for item in operations
    ):
        raise ValueError(
            f"source-document operations require {label} schema_version {EVOLUTION_SCHEMA_VERSION}"
        )
    if schema_version != EVOLUTION_SCHEMA_VERSION and any(
        isinstance(item.locator, IncludeLocator)
        or isinstance(item.locator, ConstraintLocator) and item.locator.host == "included_fact_type"
        for item in operations
    ):
        raise ValueError(f"include operations require {label} schema_version {EVOLUTION_SCHEMA_VERSION}")


class EvolutionOperation(_ClosedFrozenModel):
    operation_id: StableId
    kind: EvolutionOperationKind
    locator: StableLocator
    before: dict[str, Any] | None = None
    after: dict[str, Any] | None = None
    before_sha256: Sha256String | None = None
    after_sha256: Sha256String | None = None

    @field_validator("before", "after")
    @classmethod
    def _freeze_values(cls, value: dict[str, Any] | None) -> dict[str, Any] | None:
        return _freeze_json(value) if value is not None else None

    @model_validator(mode="after")
    def _shape_and_digests(self) -> EvolutionOperation:
        if self.kind is EvolutionOperationKind.ADD:
            if self.before is not None or self.after is None:
                raise ValueError("add operations require after and forbid before")
        elif self.kind is EvolutionOperationKind.DELETE:
            if self.before is None or self.after is not None:
                raise ValueError("delete operations require before and forbid after")
        elif self.before is None or self.after is None:
            raise ValueError(f"{self.kind.value} operations require before and after")

        actual_before = canonical_sha256(self.before) if self.before is not None else None
        actual_after = canonical_sha256(self.after) if self.after is not None else None
        if self.before_sha256 is not None and self.before_sha256 != actual_before:
            raise ValueError("before_sha256 does not identify before")
        if self.after_sha256 is not None and self.after_sha256 != actual_after:
            raise ValueError("after_sha256 does not identify after")
        object.__setattr__(self, "before_sha256", actual_before)
        object.__setattr__(self, "after_sha256", actual_after)

        if isinstance(self.locator, IncludeLocator):
            if self.kind is not EvolutionOperationKind.REPIN_INCLUDE:
                raise ValueError("include locators require repin-include")
            for value in (self.before, self.after):
                _include_declaration(value)
                if value["id"] != self.locator.include_id:
                    raise ValueError("include declaration id differs from locator")
            if self.before == self.after:
                raise ValueError("repin-include must change path or sha256")
        elif self.kind is EvolutionOperationKind.REPIN_INCLUDE:
            raise ValueError("repin-include requires an include locator")
        elif isinstance(self.locator, ElementLocator):
            if self.before is not None and self.before.get("id") != self.locator.element_id:
                raise ValueError("before id must match the stable element locator")
            if self.kind is EvolutionOperationKind.RENAME:
                if not isinstance(self.after.get("id"), str) or self.after["id"] == self.locator.element_id:
                    raise ValueError("rename after must carry a distinct stable id")
            elif self.after is not None and self.after.get("id") != self.locator.element_id:
                raise ValueError("after id must match the stable element locator")
        elif isinstance(self.locator, RoleLocator):
            if self.before is not None and self.before.get("role_name") != self.locator.role_name:
                raise ValueError("before role_name must match the stable role locator")
            if self.kind is EvolutionOperationKind.RENAME:
                if not isinstance(self.after.get("role_name"), str) or self.after["role_name"] == self.locator.role_name:
                    raise ValueError("rename after must carry a distinct role_name")
            elif self.after is not None and self.after.get("role_name") != self.locator.role_name:
                raise ValueError("after role_name must match the stable role locator")
        elif isinstance(self.locator, ModelIdentityLocator):
            if self.kind is not EvolutionOperationKind.MODIFY:
                raise ValueError("model identity operations must use modify")
            identity_keys = {"version", "model_id"}
            if set(self.before or {}) != identity_keys or set(self.after or {}) != identity_keys:
                raise ValueError(
                    "model identity before and after must contain exactly version and model_id"
                )
        elif isinstance(self.locator, SourceDocumentLocator):
            if self.kind is EvolutionOperationKind.RENAME:
                raise ValueError("source documents cannot be renamed; change the label with modify")
            for value in (self.before, self.after):
                if value is None:
                    continue
                if set(value) != _SOURCE_DOCUMENT_KEYS:
                    raise ValueError("a source document value is exactly {sha256, label}")
                if value["sha256"] != self.locator.sha256:
                    raise ValueError("a source document value's sha256 must match the stable locator")
                label = value["label"]
                if not isinstance(label, str) or not label.strip():
                    raise ValueError("a source document label is a non-blank string")
        else:
            if self.kind is EvolutionOperationKind.RENAME:
                raise ValueError("constraints cannot be renamed because they have no stable id")
            if self.before is None:
                if self.locator.canonical_before_sha256 is not None:
                    raise ValueError("new constraint locators cannot claim a before identity")
            elif self.locator.canonical_before_sha256 != actual_before:
                raise ValueError("constraint locator does not bind the canonical before value")
            value = self.after if self.after is not None else self.before
            if value is not None and value.get("type") != self.locator.family:
                raise ValueError("constraint family must match the stable locator")
        return self

    def reference(self) -> str:
        return self.locator.reference()


def breaking_operations(operations) -> bool:
    return any(item.kind in {EvolutionOperationKind.RENAME, EvolutionOperationKind.DELETE,
                            EvolutionOperationKind.REPIN_INCLUDE} for item in operations)


class EvolutionOperationAudit(_ClosedFrozenModel):
    """Who requested an operation; never a constraint provenance source."""

    actor_id: NonEmptyString
    origin: NonEmptyString
    requested_at: datetime

    @field_validator("requested_at")
    @classmethod
    def _timezone_required(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("requested_at must be timezone-aware")
        return value


def _unsafe_project_path(value: str) -> str | None:
    posix = PurePosixPath(value)
    windows = PureWindowsPath(value)
    if ".." in posix.parts or ".." in windows.parts:
        return "parent traversal is forbidden"
    if windows.drive and not windows.is_absolute():
        return "drive-relative paths are forbidden"
    if re.match(r"^[A-Za-z]:", value) and not windows.is_absolute():
        return "drive-relative paths are forbidden"
    return None


class ArtifactLocator(_ClosedFrozenModel):
    """A digest-bound, explicitly supplied downstream artifact reference."""

    locator_kind: Literal["artifact"] = "artifact"
    artifact_id: StableId
    artifact_kind: Literal[
        "population",
        "provenance",
        "verbalization",
        "generated-code",
        "extension-code",
        "documentation",
        "supplied-artifact",
    ]
    path: NonEmptyString
    sha256: Sha256String
    references: tuple[NonEmptyString, ...] = Field(min_length=1)

    @field_validator("path")
    @classmethod
    def _relative_path_only(cls, value: str) -> str:
        issue = _unsafe_project_path(value)
        if issue:
            raise ValueError(issue)
        if "\x00" in value:
            raise ValueError("NUL bytes are forbidden in artifact paths")
        if PurePosixPath(value).is_absolute() or PureWindowsPath(value).is_absolute():
            raise ValueError("artifact paths must be relative")
        return value

    @model_validator(mode="after")
    def _references_are_stable(self) -> ArtifactLocator:
        if tuple(sorted(set(self.references))) != self.references:
            raise ValueError("artifact references must be unique and sorted")
        return self

    def reference(self) -> str:
        return f"artifacts[{self.artifact_id}]"


class _LinkedProjectV1(_ClosedFrozenModel):
    project_id: StableId
    root: Path
    expected_tree_sha256: Sha256String

    @field_validator("root")
    @classmethod
    def _safe_root(cls, value: Path) -> Path:
        issue = _unsafe_project_path(str(value))
        if issue:
            raise ValueError(issue)
        return value


class _LinkedProjectV2(_ClosedFrozenModel):
    project_id: StableId
    locator: ProjectLocator
    expected_tree_sha256: Sha256String


class _LinkedProjectV3(_ClosedFrozenModel):
    project_id: StableId
    locator: ProjectLocator
    tracked_roster: TrackedRoster
    expected_tracked_tree_sha256: Sha256String


def _refuse_cross_version_project(project: Any, version: int, label: str) -> None:
    """A project must carry exactly the shape its ENVELOPE declares: one class
    reads three wires by holding either coordinate and either identity, and that
    must not become a way to smuggle a v3 roster into a v1 document."""

    if version == LEGACY_EVOLUTION_SCHEMA_VERSION:
        if project.root is None or project.locator is not None:
            raise ValueError(f"version 1 {label}s require root")
    elif project.locator is None or project.root is not None:
        raise ValueError(f"version {version} {label}s require locator")
    if (version == EVOLUTION_SCHEMA_VERSION) != (project.tracked_roster is not None):
        raise ValueError(f"version {version} {label}s carry the wrong tree identity")


def _refuse_foreign_keys(document: Any, carried: frozenset[str], label: str) -> None:
    """A key outside the SELECTED version's set is refused in the RAW document,
    NULL INCLUDED: a serializer drops a null before the self-binding identity is
    recomputed, so two byte-distinct documents would otherwise hash as one."""

    if isinstance(document, dict) and (stray := set(document) - carried):
        raise ValueError(f"{label} cannot carry {sorted(stray)}")


class LinkedProject(_ClosedFrozenModel):
    """Normalized linked-project view preserving its selected wire coordinate."""

    project_id: StableId
    expected_tree_sha256: Sha256String | None = None
    root: Path | None = None
    locator: ProjectLocator | None = None
    tracked_roster: TrackedRoster | None = None
    expected_tracked_tree_sha256: Sha256String | None = None

    @field_validator("root")
    @classmethod
    def _safe_root(cls, value: Path | None) -> Path | None:
        if value is not None and (issue := _unsafe_project_path(str(value))):
            raise ValueError(issue)
        return value

    @model_validator(mode="after")
    def _one_coordinate(self) -> LinkedProject:
        if (self.root is None) == (self.locator is None):
            raise ValueError("linked project requires exactly one coordinate")
        tracked = self.tracked_roster is not None
        if tracked != (self.expected_tracked_tree_sha256 is not None):
            raise ValueError("a tracked roster and its expected identity travel together")
        if tracked == (self.expected_tree_sha256 is not None):
            raise ValueError("linked project requires exactly one tree identity")
        return self

    @model_serializer(mode="wrap")
    def _serialize_selected_coordinate(self, handler):
        document = handler(self)
        document.pop("root" if self.root is None else "locator")
        for key in (
            ("tracked_roster", "expected_tracked_tree_sha256")
            if self.tracked_roster is None
            else ("expected_tree_sha256",)
        ):
            document.pop(key)
        return document


class NarrowedFrom(_ClosedFrozenModel):
    """GO3 (#227): the proposal a narrowed proposal was cut from, by id and sha256."""

    proposal_id: StableId
    proposal_sha256: Sha256String


class _EvolutionProposalV1(_ClosedFrozenModel):
    schema_version: Literal[LEGACY_EVOLUTION_SCHEMA_VERSION] = (
        LEGACY_EVOLUTION_SCHEMA_VERSION
    )
    proposal_id: StableId
    expected_model_sha256: Sha256String
    candidate_model: CommittedText
    operations: tuple[EvolutionOperation, ...] = Field(min_length=1)
    rationale: NonEmptyString
    audit: EvolutionOperationAudit
    linked_projects: tuple[_LinkedProjectV1, ...] = ()
    artifacts: tuple[ArtifactLocator, ...] = ()
    narrowed_from: NarrowedFrom | None = None


class _EvolutionProposalV2(_ClosedFrozenModel):
    schema_version: Literal[LOCATOR_EVOLUTION_SCHEMA_VERSION] = LOCATOR_EVOLUTION_SCHEMA_VERSION
    proposal_id: StableId
    expected_model_sha256: Sha256String
    candidate_model: CommittedText
    operations: tuple[EvolutionOperation, ...] = Field(min_length=1)
    rationale: NonEmptyString
    audit: EvolutionOperationAudit
    linked_projects: tuple[_LinkedProjectV2, ...] = ()
    artifacts: tuple[ArtifactLocator, ...] = ()
    narrowed_from: NarrowedFrom | None = None


class RoundDocument(_ClosedFrozenModel):
    """A growth round's file relative to the model, confined to the workspace at read time."""

    path: str = Field(min_length=1)
    sha256: Sha256String

    @field_validator("path")
    @classmethod
    def _model_relative(cls, value: str) -> str:
        if "\x00" in value or PurePosixPath(value).root or PureWindowsPath(value).anchor:
            raise ValueError("round document must be relative to the model")
        return value


class _EvolutionProposalV3(_EvolutionProposalV2):
    sample_document: RoundDocument | None = None
    schema_version: Literal[EVOLUTION_SCHEMA_VERSION] = EVOLUTION_SCHEMA_VERSION
    linked_projects: tuple[_LinkedProjectV3, ...] = ()


class EvolutionProposal(_ClosedFrozenModel):
    sample_document: RoundDocument | None = None
    schema_version: Literal[1, 2, 3] = EVOLUTION_SCHEMA_VERSION
    proposal_id: StableId
    expected_model_sha256: Sha256String
    candidate_model: CommittedText
    operations: tuple[EvolutionOperation, ...] = Field(min_length=1)
    rationale: NonEmptyString
    audit: EvolutionOperationAudit
    linked_projects: tuple[LinkedProject, ...] = ()
    artifacts: tuple[ArtifactLocator, ...] = ()
    #: GO3: set only on a narrowed proposal and omitted from the document when
    #: unset, so every other proposal keeps its bytes and ``proposal_sha256``.
    narrowed_from: NarrowedFrom | None = None

    @classmethod
    def model_validate(cls, obj: Any, *args: Any, **kwargs: Any) -> Self:
        if isinstance(obj, cls):
            return obj
        version = obj.get("schema_version") if isinstance(obj, dict) else None
        if version == LEGACY_EVOLUTION_SCHEMA_VERSION:
            reader: type[_ClosedFrozenModel] = _EvolutionProposalV1
        elif version == LOCATOR_EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionProposalV2
        elif version == EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionProposalV3
        else:
            raise _version_validation_error(cls.__name__, version)
        parsed = reader.model_validate(obj, *args, **kwargs)
        return super().model_validate(parsed.model_dump(mode="python"))

    @classmethod
    def model_validate_json(
        cls, json_data: str | bytes | bytearray, *args: Any, **kwargs: Any
    ) -> Self:
        return cls.model_validate(_json_document(json_data), *args, **kwargs)

    @model_serializer(mode="wrap")
    def _serialize_wire_version(self, handler):
        document = handler(self)
        if self.sample_document is None:
            document.pop("sample_document", None)
        if self.narrowed_from is None:
            document.pop("narrowed_from", None)
        for project in document["linked_projects"]:
            if self.schema_version == LEGACY_EVOLUTION_SCHEMA_VERSION:
                project.pop("locator", None)
            else:
                project.pop("root", None)
        return document

    @model_validator(mode="after")
    def _identities_are_unique(self) -> EvolutionProposal:
        operation_ids = [item.operation_id for item in self.operations]
        if len(set(operation_ids)) != len(operation_ids):
            raise ValueError("operation_id values must be unique")
        project_ids = [item.project_id for item in self.linked_projects]
        if len(set(project_ids)) != len(project_ids):
            raise ValueError("linked project_id values must be unique")
        coordinates = [
            str(item.root) if item.root is not None else item.locator.path
            for item in self.linked_projects
        ]
        if len(set(coordinates)) != len(coordinates):
            raise ValueError("linked project coordinates must be unique")
        for project in self.linked_projects:
            _refuse_cross_version_project(project, self.schema_version, "linked project")
        artifact_ids = [item.artifact_id for item in self.artifacts]
        if len(set(artifact_ids)) != len(artifact_ids):
            raise ValueError("artifact_id values must be unique")
        artifact_paths = [item.path for item in self.artifacts]
        if len(set(artifact_paths)) != len(artifact_paths):
            raise ValueError("artifact paths must be unique")
        return self

    @model_validator(mode="after")
    def _source_documents_need_version_3(self) -> EvolutionProposal:
        if self.sample_document is not None and self.schema_version != EVOLUTION_SCHEMA_VERSION:
            raise ValueError("round documents require a version 3 proposal")
        _refuse_source_documents_before_v3(self.schema_version, self.operations, "proposal")
        return self

    @property
    def proposal_sha256(self) -> str:
        return canonical_sha256(self)


class ValidationFinding(_ClosedFrozenModel):
    path: str
    message: str
    rule_id: str
    severity: Literal["error", "warning"]


class ValidationEvidence(_ClosedFrozenModel):
    valid: Literal[True] = True
    warnings: tuple[ValidationFinding, ...]
    model_sha256: Sha256String


class BlastRadiusEntry(_ClosedFrozenModel):
    surface: Literal[
        "model",
        "object-type",
        "fact-type",
        "reading",
        "role",
        "constraint",
        "identifier-reference",
        "population",
        "provenance",
        "verbalization",
        "supplied-artifact",
        # ORM+ v2. An added operation is a real, id-addressed model surface; it
        # would otherwise appear in the radius only as a change to the whole
        # `model` entry, which names nothing a reviewer can act on.
        "operation",
        # IK1. An object-type description: rendered, never interpreted, so a
        # change to it is reviewable apart from the object type's semantics.
        "annotation",
    ]
    reference: NonEmptyString
    change: Literal["added", "modified", "deleted", "affected"]
    operation_ids: tuple[StableId, ...] = Field(min_length=1)
    before_sha256: Sha256String | None = None
    after_sha256: Sha256String | None = None

    @model_validator(mode="after")
    def _identity_shape_matches_change(self) -> BlastRadiusEntry:
        if tuple(sorted(set(self.operation_ids))) != self.operation_ids:
            raise ValueError("blast-radius operation_ids must be unique and sorted")
        if self.change == "added" and (
            self.before_sha256 is not None or self.after_sha256 is None
        ):
            raise ValueError("added blast-radius entries require only an after identity")
        if self.change == "deleted" and (
            self.before_sha256 is None or self.after_sha256 is not None
        ):
            raise ValueError("deleted blast-radius entries require only a before identity")
        if self.change == "modified" and (
            self.before_sha256 is None
            or self.after_sha256 is None
            or self.before_sha256 == self.after_sha256
        ):
            raise ValueError("modified blast-radius entries require distinct identities")
        if self.change == "affected" and (
            self.before_sha256 is None or self.after_sha256 is None
        ):
            raise ValueError("affected blast-radius entries require both identities")
        return self


class BlastRadiusReport(_ClosedFrozenModel):
    schema_version: Literal[1] = 1
    proposal_sha256: Sha256String
    before_model_sha256: Sha256String
    candidate_model_sha256: Sha256String
    entries: tuple[BlastRadiusEntry, ...] = Field(min_length=1)
    report_sha256: Sha256String

    @model_validator(mode="after")
    def _report_is_ordered_and_bound(self) -> BlastRadiusReport:
        ordered = tuple(sorted(self.entries, key=lambda item: (item.reference, item.surface)))
        if ordered != self.entries:
            raise ValueError("blast-radius entries must be sorted by stable reference")
        references = [item.reference for item in self.entries]
        if len(set(references)) != len(references):
            raise ValueError("each blast-radius reference must appear exactly once")
        body = self.model_dump(mode="json", exclude={"report_sha256"})
        if canonical_sha256(body) != self.report_sha256:
            raise ValueError("report_sha256 does not bind the blast-radius report")
        return self


class ReadingCollision(_ClosedFrozenModel):
    reading: str
    players: tuple[StableId, ...]
    members: tuple[StableId, ...]
    added: tuple[StableId, ...]
    prior_groups: tuple[tuple[StableId, ...], ...]


class _EvolutionPreviewV1(_ClosedFrozenModel):
    schema_version: Literal[LEGACY_EVOLUTION_SCHEMA_VERSION] = (
        LEGACY_EVOLUTION_SCHEMA_VERSION
    )
    proposal: _EvolutionProposalV1
    proposal_sha256: Sha256String
    before_model: CommittedText
    candidate_model: CommittedText
    verbalization: CommittedText
    validation: ValidationEvidence
    affected_references: tuple[NonEmptyString, ...]
    breaking: bool
    blast_radius: BlastRadiusReport
    accepted_blast_radius_sha256: Sha256String | None = None
    preview_sha256: Sha256String


class _EvolutionPreviewV2(_ClosedFrozenModel):
    schema_version: Literal[LOCATOR_EVOLUTION_SCHEMA_VERSION] = LOCATOR_EVOLUTION_SCHEMA_VERSION
    proposal: _EvolutionProposalV2
    proposal_sha256: Sha256String
    before_model: CommittedText
    candidate_model: CommittedText
    verbalization: CommittedText
    validation: ValidationEvidence
    affected_references: tuple[NonEmptyString, ...]
    breaking: bool
    blast_radius: BlastRadiusReport
    accepted_blast_radius_sha256: Sha256String | None = None
    preview_sha256: Sha256String


#: The matrix cells `gnd evolve preview --policy additive` can refuse (MG2).
#: One closed spelling, shared by the preview document, the policy walk and
#: the contract table; a cell outside it fails to read.
PolicyCell = Literal[
    "object_types.modify",
    "object_types.rename",
    "object_types.delete",
    "fact_types.modify",
    "fact_types.rename",
    "fact_types.delete",
    "role.add",
    "role.modify",
    "role.rename",
    "role.delete",
    "constraint.populated.add",
    "constraint.populated.modify",
    "model_identity.modify",
    "source_document.modify",
    "source_document.delete",
    "include.repin-include",
]

#: The four optional preview fields the additive policy writes. They are
#: omitted from the serialized document when unset, so a preview made without
#: `--policy` keeps the bytes and `preview_sha256` it had before the policy
#: existed; `accepted_blast_radius_sha256` keeps writing `null` as before.
_POLICY_FIELDS = ("policy", "populated_args", "populated", "policy_issues")

#: Every optional preview field omitted when unset: the policy's four, the
#: shape report's one (MG3) and the population check's one (UG2), under the
#: same rule.
_OPTIONAL_PREVIEW_FIELDS = (*_POLICY_FIELDS, "kind_report", "reading_collisions", "shape_matches", "population_check",
                            "before_includes", "candidate_includes", "operation_outcomes")


class EvolutionPolicyGapError(Exception):
    """A locator kind the additive policy has no rule for (UG3, exit 3 by type).

    Fail closed: an unknown kind is refused, never admitted. It carries the
    kind word only, never operator text. The locator union is closed, so this
    is reachable only through ``model_construct``."""

    def __init__(self, locator_kind: str) -> None:
        super().__init__(f"the additive policy has no rule for locator kind {locator_kind!r}")
        self.locator_kind = locator_kind


class PolicyIssue(_ClosedFrozenModel):
    """One operation the additive policy refused, by index, locator and cell.

    `detail` names ids, key names and the verdict word only; it never carries a
    constraint or sample value, so the preview stays value-free."""

    operation_index: int = Field(ge=0)
    operation_id: StableId
    reference: NonEmptyString
    cell: PolicyCell
    detail: NonEmptyString


#: GO2 (#227): what one preview says about each operation of a proposal. The
#: evolution contract's preview section is the home of these words.
OperationVerdict = Literal[
    "admitted",
    "refused-by-policy",
    "refused-by-validation",
    "refused-by-d12",
    "dropped-with",
    "unassessed",
]
#: The preview's gates in the order it runs them (GO2). An outcome row names
#: the ones that did not run over its operation.
OutcomeGate = Literal[
    "current-model",
    "include-ownership",
    "operations-gate",
    "candidate-validation",
    "semantic-validation",
    "replay-equality",
    "d12",
    "policy",
]
OUTCOME_GATES: tuple[str, ...] = OutcomeGate.__args__  # type: ignore[attr-defined]


class OperationOutcome(_ClosedFrozenModel):
    """One operation's outcome (GO2). ``detail`` names ids, rule ids and verdict
    words only, as `PolicyIssue.detail` does, so a preview stays value-free."""

    operation_index: int = Field(ge=0)
    operation_id: StableId
    reference: NonEmptyString
    verdict: OperationVerdict
    detail: str = Field(default="", max_length=512)
    gates_not_run: tuple[OutcomeGate, ...] = ()

    @model_validator(mode="after")
    def _gates_match_verdict(self) -> OperationOutcome:
        if (self.verdict == "unassessed") != bool(self.gates_not_run):
            raise ValueError("gates_not_run is set exactly when the verdict is unassessed")
        if list(self.gates_not_run) != sorted(set(self.gates_not_run), key=OUTCOME_GATES.index):
            raise ValueError("gates_not_run must be unique and in gate order")
        return self


def _outcomes_cover(outcomes: tuple[OperationOutcome, ...], operations: tuple[Any, ...] | None) -> None:
    """Rows are the operations in order: one row each, with its id and reference."""
    if [row.operation_index for row in outcomes] != list(range(len(outcomes))):
        raise ValueError("operation_outcomes must hold one row per operation, in order")
    if operations is None:
        return
    if len(outcomes) != len(operations):
        raise ValueError("operation_outcomes must hold one row per operation, in order")
    for row, operation in zip(outcomes, operations, strict=True):
        if (row.operation_id, row.reference) != (operation.operation_id, operation.locator.reference()):
            raise ValueError("operation_outcomes names an operation the proposal does not carry")


class OutcomeRefusal(_ClosedFrozenModel):
    """The refusal that stopped a preview (GO2): its gate, its exit and its
    message exactly as `gnd evolve preview` printed it."""

    gate: OutcomeGate | Literal["no-change"]
    exit: int = Field(ge=1, le=255)
    message: NonEmptyString


class EvolutionOutcomeReport(_ClosedFrozenModel):
    """GO2: the outcome of every operation of a proposal no preview was written
    for. Its own type, so `apply` refuses it where a preview is due."""

    schema_version: Literal[1] = 1
    kind: Literal["evolution-outcome-report"] = "evolution-outcome-report"
    proposal_id: StableId
    proposal_sha256: Sha256String
    before_model: CommittedText
    refusal: OutcomeRefusal
    operation_outcomes: tuple[OperationOutcome, ...]

    @model_validator(mode="after")
    def _rows_in_order(self) -> EvolutionOutcomeReport:
        _outcomes_cover(self.operation_outcomes, None)
        return self


def read_evolution_outcome_report_document(document: Any) -> EvolutionOutcomeReport:
    """The closed reader of an outcome report: any other JSON is a named refusal."""
    return EvolutionOutcomeReport.model_validate(document)


#: The population check's outcome per constraint operation (UG2). The checker's
#: five verdict words, spelled as `gnd.checker` spells them, plus three of the
#: check's own: a populated subject with no fact in the population, a subject
#: with sample rows in the current model, and a verdict that could not be
#: located (a defect guard). Only `pass` clears a refusal.
PopulationOutcome = Literal[
    "pass",
    "fail",
    "warning",
    "unchecked",
    "vacuous",
    "uncovered",
    "sample-rows",
    "not-located",
]


class PopulationAdmission(_ClosedFrozenModel):
    """One populated-constraint operation the supplied population cleared (UG2)."""

    operation_index: int = Field(ge=0)
    reference: NonEmptyString
    outcome: Literal["pass"]


class PopulationCheckRecord(_ClosedFrozenModel):
    """What a `--check-population` admission rested on: digests and ids only (UG2).

    No path, no count and no population value; `admitted` is in operation order.
    """

    sha256: Sha256String
    model_id: NonEmptyString
    admitted: tuple[PopulationAdmission, ...]

    @model_validator(mode="after")
    def _admitted_in_order(self) -> PopulationCheckRecord:
        indexes = [row.operation_index for row in self.admitted]
        if indexes != sorted(set(indexes)):
            raise ValueError("population_check.admitted must be unique and in operation order")
        return self


class ShapeMember(_ClosedFrozenModel):
    """One fact type in a shape group: its id and readings (MG3)."""

    fact_type: StableId
    reading: NonEmptyString
    inverse_reading: str | None = None


class ShapeAdded(ShapeMember):
    """A fact type the proposal adds, with the operation that adds it."""

    operation_index: int = Field(ge=0)


class ShapeReference(_ClosedFrozenModel):
    """How one entity role player is identified, from ``reference_identity``."""

    object_type: StableId
    identity: Literal["direct", "composite", "unmatchable"]
    value_type: StableId | None = None

    @model_validator(mode="after")
    def _value_type_only_for_direct(self) -> ShapeReference:
        if (self.identity == "direct") != (self.value_type is not None):
            raise ValueError("a shape reference carries value_type exactly when identity is direct")
        return self


class ShapeGroup(_ClosedFrozenModel):
    """Every fact type sharing one role-player signature with an added one.

    Advice, never a verdict (MG-R4). Each added fact type's candidates are the
    group's other members, so the report is linear in the model, not
    quadratic in the group."""

    signature: tuple[StableId, ...]
    references: tuple[ShapeReference, ...]
    added: tuple[ShapeAdded, ...] = Field(min_length=1)
    existing: tuple[ShapeMember, ...]


def _check_shape_matches(groups: tuple[ShapeGroup, ...], proposal: EvolutionProposal) -> None:
    adds = {
        position: operation.locator.element_id
        for position, operation in enumerate(proposal.operations)
        if operation.kind is EvolutionOperationKind.ADD
        and isinstance(operation.locator, ElementLocator)
        and operation.locator.collection == "fact_types"
    }
    firsts = [group.added[0].operation_index for group in groups]
    if firsts != sorted(set(firsts)):
        raise ValueError("shape_matches groups must be in order of their first added operation")
    signatures = [group.signature for group in groups]
    if len(set(signatures)) != len(signatures):
        raise ValueError("shape_matches holds one group per signature")
    seen: set[int] = set()
    for group in groups:
        if tuple(sorted(group.signature)) != group.signature:
            raise ValueError("shape_matches signature must be sorted")
        positions = [member.operation_index for member in group.added]
        if positions != sorted(set(positions)):
            raise ValueError("shape_matches added members must be unique and in operation order")
        for member in group.added:
            if adds.get(member.operation_index) != member.fact_type:
                raise ValueError("shape_matches names an operation that does not add that fact type")
            seen.add(member.operation_index)
        existing = [member.fact_type for member in group.existing]
        if existing != sorted(set(existing)):
            raise ValueError("shape_matches existing members must be unique and sorted")
        names = [reference.object_type for reference in group.references]
        if names != sorted(set(names)) or not set(names) <= set(group.signature):
            raise ValueError("shape_matches references must be unique, sorted and role players")
    if not seen <= set(adds):
        raise ValueError("shape_matches names an operation that adds no fact type")


class KindWork(_ClosedFrozenModel):
    declarations: int = Field(ge=0)
    bindings: int = Field(ge=0)
    comparisons: int = Field(ge=0)


class KindEntity(_ClosedFrozenModel):
    id: StableId
    added: bool
    new_supertypes: tuple[StableId, ...]
    sample_source: Literal["proposed", "candidate-including-retained"]
    distinct_references: int = Field(ge=0)
    unresolved_bindings: int = Field(ge=0)
    evidence_grade: Literal["incomplete", "insufficient", "unresolved", "multiple", "singleton", "exact", "modifier"]
    singleton_reference: str | None


class KindAlternative(_ClosedFrozenModel):
    added: StableId
    existing: StableId
    signals: tuple[Literal["near-name", "whole-token-suffix", "unit", "counted-noun"], ...]


class KindReport(_ClosedFrozenModel):
    version: Literal[1]
    complete: bool
    limit: int = Field(ge=0)
    work: KindWork
    entities: tuple[KindEntity, ...]
    alternatives: tuple[KindAlternative, ...]


class SubstitutionWork(KindWork):
    substitutions: int = Field(ge=0)


class FactMatch(_ClosedFrozenModel):
    candidate_fact: StableId | None
    candidate_reading_and_players_match: bool
    added: StableId
    existing: StableId
    reading: str
    substitutions: dict[StableId, StableId]

    @field_validator("substitutions")
    @classmethod
    def _freeze_substitutions(cls, value):
        return _freeze_json(value)


class KindReportV2(KindReport):
    version: Literal[2]
    work: SubstitutionWork
    fact_matches: tuple[FactMatch, ...]


class SeedLocator(_ClosedFrozenModel):
    path: NonEmptyString
    sha256: Sha256String


    @field_validator("path")
    @classmethod
    def _seed_relative(cls, value):
        return _relative_posix(value, "seed model path")


class KindCitation(_ClosedFrozenModel):
    snapshot_sha256: Sha256String
    object_id: StableId
    origin: NonEmptyString
    fields: tuple[str, ...]


class KindPurpose(_ClosedFrozenModel):
    reference_mode: Literal["popular"]
    value_type: StableId
    row_meaning: NonEmptyString


class SeedFinding(_ClosedFrozenModel):
    seed_kind: StableId
    grown_kind: StableId
    seed_uses: int = Field(ge=0)
    grown_uses: int = Field(ge=0)
    seed_fact_ids: tuple[StableId, ...]
    grown_fact_ids: tuple[StableId, ...]
    basis: KindPurpose
    seed_declaration: KindCitation
    grown_declaration: KindCitation


class SeedReuse(_ClosedFrozenModel):
    status: Literal["complete", "incomplete", "unavailable"]
    reason: Literal["seed-not-supplied", "seed-lineage-mismatch", "kind-limit"] | None
    seed: SeedLocator | None
    findings: tuple[SeedFinding, ...]


class KindReportV3(KindReportV2):
    version: Literal[3]
    seed_reuse: SeedReuse


class _EvolutionPreviewV3(_EvolutionPreviewV2):
    kind_report: KindReportV3 | KindReportV2 | KindReport | None = None
    reading_collisions: tuple[ReadingCollision, ...] | None = None
    schema_version: Literal[EVOLUTION_SCHEMA_VERSION] = EVOLUTION_SCHEMA_VERSION
    proposal: _EvolutionProposalV3
    policy: Literal["additive"] | None = None
    populated_args: tuple[NonEmptyString, ...] | None = None
    populated: tuple[NonEmptyString, ...] | None = None
    policy_issues: tuple[PolicyIssue, ...] | None = None
    shape_matches: tuple[ShapeGroup, ...] | None = None
    population_check: PopulationCheckRecord | None = None
    before_includes: tuple[IncludeSnapshot | NestedIncludeSnapshot, ...] | None = None
    candidate_includes: tuple[IncludeSnapshot | NestedIncludeSnapshot, ...] | None = None
    operation_outcomes: tuple[OperationOutcome, ...] | None = None


class EvolutionPreview(_ClosedFrozenModel):
    schema_version: Literal[1, 2, 3] = LEGACY_EVOLUTION_SCHEMA_VERSION
    proposal: EvolutionProposal
    proposal_sha256: Sha256String
    before_model: CommittedText
    candidate_model: CommittedText
    verbalization: CommittedText
    validation: ValidationEvidence
    kind_report: KindReportV3 | KindReportV2 | KindReport | None = None
    reading_collisions: tuple[ReadingCollision, ...] | None = None
    affected_references: tuple[NonEmptyString, ...]
    breaking: bool
    blast_radius: BlastRadiusReport
    accepted_blast_radius_sha256: Sha256String | None = None
    policy: Literal["additive"] | None = None
    populated_args: tuple[NonEmptyString, ...] | None = None
    populated: tuple[NonEmptyString, ...] | None = None
    policy_issues: tuple[PolicyIssue, ...] | None = None
    shape_matches: tuple[ShapeGroup, ...] | None = None
    population_check: PopulationCheckRecord | None = None
    before_includes: tuple[IncludeSnapshot | NestedIncludeSnapshot, ...] | None = None
    candidate_includes: tuple[IncludeSnapshot | NestedIncludeSnapshot, ...] | None = None
    operation_outcomes: tuple[OperationOutcome, ...] | None = None
    preview_sha256: Sha256String

    @classmethod
    def model_validate(cls, obj: Any, *args: Any, **kwargs: Any) -> Self:
        if isinstance(obj, cls):
            return obj
        version = obj.get("schema_version") if isinstance(obj, dict) else None
        if version == LEGACY_EVOLUTION_SCHEMA_VERSION:
            reader: type[_ClosedFrozenModel] = _EvolutionPreviewV1
        elif version == LOCATOR_EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionPreviewV2
        elif version == EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionPreviewV3
        else:
            raise _version_validation_error(cls.__name__, version)
        parsed = reader.model_validate(obj, *args, **kwargs)
        normalized = parsed.model_dump(mode="python")
        normalized["proposal"] = EvolutionProposal.model_validate(normalized["proposal"])
        return super().model_validate(normalized)

    @classmethod
    def model_validate_json(
        cls, json_data: str | bytes | bytearray, *args: Any, **kwargs: Any
    ) -> Self:
        return cls.model_validate(_json_document(json_data), *args, **kwargs)

    @model_serializer(mode="wrap")
    def _serialize_wire_version(self, handler):
        document = handler(self)
        document["proposal"] = self.proposal.model_dump(mode="json")
        # Unset policy fields are omitted, not written as null: the digest at
        # `_bindings_match` is recomputed from this serializer, so the written
        # bytes and the bound digest agree, and a policy-free preview keeps
        # the bytes it had before the fields existed (MG-R1).
        for key in _OPTIONAL_PREVIEW_FIELDS:
            if document.get(key) is None:
                document.pop(key, None)
        return document

    @model_validator(mode="after")
    def _bindings_match(self) -> EvolutionPreview:
        if self.proposal.schema_version != self.schema_version:
            raise ValueError("preview and proposal versions must match")
        if (self.before_includes is None) != (self.candidate_includes is None):
            raise ValueError("before and candidate include snapshots are set together")
        if self.before_includes is not None:
            from gnd.model import parse_model_document
            from gnd.model._includes import parse_declarations

            if self.schema_version != EVOLUTION_SCHEMA_VERSION:
                raise ValueError("include snapshots require the current preview version")
            for blob, snapshots in ((self.before_model, self.before_includes),
                                    (self.candidate_model, self.candidate_includes)):
                try:
                    document = parse_model_document(blob.text.encode("utf-8"), source="model.orm.yaml")
                    if document.get("version") == 6:
                        verify_nested_snapshots(document, snapshots)
                        continue
                    entries = parse_declarations(document)
                except Exception as error:
                    raise ValueError("invalid include snapshot declarations") from error
                if any(not isinstance(s, IncludeSnapshot) for s in snapshots) or [(s.id, s.path, s.sha256) for s in snapshots] != [
                        (entry['id'], entry['path'], entry['sha256']) for entry in entries]:
                    raise ValueError("include snapshots differ from authored declarations")
        policy_values = (self.policy, self.populated_args, self.populated, self.policy_issues)
        if any(value is None for value in policy_values) and any(
            value is not None for value in policy_values
        ):
            raise ValueError("policy, populated_args, populated and policy_issues are set together")
        if self.policy is not None:
            for name, value in (("populated_args", self.populated_args), ("populated", self.populated)):
                if tuple(sorted(set(value))) != value:
                    raise ValueError(f"{name} must be unique and sorted")
            if not set(self.populated_args) <= set(self.populated):
                raise ValueError("populated_args must be a subset of populated")
        if self.shape_matches is not None:
            _check_shape_matches(self.shape_matches, self.proposal)
        if self.operation_outcomes is not None:
            if self.schema_version != EVOLUTION_SCHEMA_VERSION:
                raise ValueError("operation_outcomes require the current preview version")
            _outcomes_cover(self.operation_outcomes, self.proposal.operations)
        if self.population_check is not None:
            if self.policy is None:
                raise ValueError("population_check requires policy")
            operations = self.proposal.operations
            for row in self.population_check.admitted:
                if row.operation_index >= len(operations) or (
                    operations[row.operation_index].reference() != row.reference
                ):
                    raise ValueError("population_check names an operation the proposal does not carry")
        if self.proposal_sha256 != self.proposal.proposal_sha256:
            raise ValueError("proposal_sha256 does not bind proposal")
        if self.candidate_model != self.proposal.candidate_model:
            raise ValueError("preview candidate differs from proposal candidate")
        if self.before_model.sha256 != self.proposal.expected_model_sha256:
            raise ValueError("preview before model differs from expected model identity")
        if tuple(sorted(set(self.affected_references))) != self.affected_references:
            raise ValueError("affected_references must be unique and sorted")
        expected_breaking = breaking_operations(self.proposal.operations)
        if self.breaking != expected_breaking:
            raise ValueError("breaking flag does not match proposal operations")
        if self.blast_radius.proposal_sha256 != self.proposal_sha256:
            raise ValueError("blast radius does not bind the proposal")
        if self.blast_radius.before_model_sha256 != self.before_model.sha256:
            raise ValueError("blast radius does not bind the before model")
        if self.blast_radius.candidate_model_sha256 != self.candidate_model.sha256:
            raise ValueError("blast radius does not bind the candidate model")
        if (
            self.accepted_blast_radius_sha256 is not None
            and self.accepted_blast_radius_sha256 != self.blast_radius.report_sha256
        ):
            raise ValueError("accepted blast radius does not match this preview")
        body = self.model_dump(mode="json", exclude={"preview_sha256"})
        if canonical_sha256(body) != self.preview_sha256:
            raise ValueError("preview_sha256 does not bind preview")
        return self


class _EvolutionIntentV1(_ClosedFrozenModel):
    schema_version: Literal[LEGACY_EVOLUTION_SCHEMA_VERSION] = (
        LEGACY_EVOLUTION_SCHEMA_VERSION
    )
    proposal_sha256: Sha256String
    preview_sha256: Sha256String
    expected_model_sha256: Sha256String
    candidate_model_sha256: Sha256String
    verbalization_sha256: Sha256String
    verbalization_before_kind: Literal["absent", "file"]
    verbalization_before_sha256: Sha256String | None = None
    blast_radius_sha256: Sha256String
    accepted_blast_radius_sha256: Sha256String | None = None
    linked_projects: tuple[_LinkedProjectV1, ...] = ()
    model_commit_point: Literal["model-cas"] = "model-cas"
    transaction_scope: Literal["single-leaf CAS; no multi-file atomicity"] = (
        "single-leaf CAS; no multi-file atomicity"
    )


class _EvolutionIntentV2(_ClosedFrozenModel):
    schema_version: Literal[LOCATOR_EVOLUTION_SCHEMA_VERSION] = LOCATOR_EVOLUTION_SCHEMA_VERSION
    proposal_sha256: Sha256String
    preview_sha256: Sha256String
    expected_model_sha256: Sha256String
    candidate_model_sha256: Sha256String
    verbalization_sha256: Sha256String
    verbalization_before_kind: Literal["absent", "file"]
    verbalization_before_sha256: Sha256String | None = None
    blast_radius_sha256: Sha256String
    accepted_blast_radius_sha256: Sha256String | None = None
    linked_projects: tuple[_LinkedProjectV2, ...] = ()
    model_commit_point: Literal["model-cas"] = "model-cas"
    transaction_scope: Literal["single-leaf CAS; no multi-file atomicity"] = (
        "single-leaf CAS; no multi-file atomicity"
    )


class _EvolutionIntentV3(_EvolutionIntentV2):
    schema_version: Literal[EVOLUTION_SCHEMA_VERSION] = EVOLUTION_SCHEMA_VERSION
    linked_projects: tuple[_LinkedProjectV3, ...] = ()


class EvolutionIntent(_ClosedFrozenModel):
    """Normalized staged intent selected by its enclosing schema version."""

    schema_version: Literal[1, 2, 3] = LEGACY_EVOLUTION_SCHEMA_VERSION
    proposal_sha256: Sha256String
    preview_sha256: Sha256String
    expected_model_sha256: Sha256String
    candidate_model_sha256: Sha256String
    verbalization_sha256: Sha256String
    verbalization_before_kind: Literal["absent", "file"]
    verbalization_before_sha256: Sha256String | None = None
    blast_radius_sha256: Sha256String
    accepted_blast_radius_sha256: Sha256String | None = None
    linked_projects: tuple[LinkedProject, ...] = ()
    model_commit_point: Literal["model-cas"] = "model-cas"
    transaction_scope: Literal["single-leaf CAS; no multi-file atomicity"] = (
        "single-leaf CAS; no multi-file atomicity"
    )

    @classmethod
    def model_validate(cls, obj: Any, *args: Any, **kwargs: Any) -> Self:
        if isinstance(obj, cls):
            return obj
        version = obj.get("schema_version") if isinstance(obj, dict) else None
        if version == LEGACY_EVOLUTION_SCHEMA_VERSION:
            reader: type[_ClosedFrozenModel] = _EvolutionIntentV1
        elif version == LOCATOR_EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionIntentV2
        elif version == EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionIntentV3
        else:
            raise _version_validation_error(cls.__name__, version)
        parsed = reader.model_validate(obj, *args, **kwargs)
        return super().model_validate(parsed.model_dump(mode="python"))

    @classmethod
    def model_validate_json(
        cls, json_data: str | bytes | bytearray, *args: Any, **kwargs: Any
    ) -> Self:
        return cls.model_validate(_json_document(json_data), *args, **kwargs)

    @model_serializer(mode="wrap")
    def _serialize_wire_version(self, handler):
        document = handler(self)
        for project in document["linked_projects"]:
            if self.schema_version == LEGACY_EVOLUTION_SCHEMA_VERSION:
                project.pop("locator", None)
            else:
                project.pop("root", None)
        return document

    @model_validator(mode="after")
    def _coordinate_version_matches(self) -> EvolutionIntent:
        for project in self.linked_projects:
            _refuse_cross_version_project(project, self.schema_version, "intent linked project")
        if self.verbalization_before_kind == "absent":
            if self.verbalization_before_sha256 is not None:
                raise ValueError("absent verbalization cannot have a digest")
        elif self.verbalization_before_sha256 is None:
            raise ValueError("existing verbalization requires a digest")
        return self


class EvolutionFinalizationState(_ClosedFrozenModel):
    """Durable identity required to finish exact post-CAS leaves."""

    schema_version: Literal[1, 2, 3] = LEGACY_EVOLUTION_SCHEMA_VERSION
    state: Literal["pending-finalization"] = "pending-finalization"
    proposal_id: StableId
    proposal_sha256: Sha256String
    preview_sha256: Sha256String
    intent_sha256: Sha256String
    old_model_sha256: Sha256String
    new_model_sha256: Sha256String
    verbalization_sha256: Sha256String
    verbalization_before_kind: Literal["absent", "file"]
    verbalization_before_sha256: Sha256String | None = None
    linked_projects: tuple[LinkedProject, ...] | None = None
    state_identity_sha256: Sha256String

    @model_serializer(mode="wrap")
    def _serialize_wire_version(self, handler):
        document = handler(self)
        if self.linked_projects is None:
            document.pop("linked_projects")
        return document

    @model_validator(mode="after")
    def _state_is_bound(self) -> EvolutionFinalizationState:
        # Only a version 3 state carries its projects, INSIDE its own identity:
        # that is what makes a clean clone finishable (IF-P3-6, D-P3.5).
        if (self.schema_version == EVOLUTION_SCHEMA_VERSION) != (
            self.linked_projects is not None
        ):
            raise ValueError("only a version 3 finalization state carries linked projects")
        for project in self.linked_projects or ():
            _refuse_cross_version_project(project, self.schema_version, "pending linked project")
        if self.verbalization_before_kind == "absent":
            if self.verbalization_before_sha256 is not None:
                raise ValueError("absent verbalization cannot have a digest")
        elif self.verbalization_before_sha256 is None:
            raise ValueError("existing verbalization requires a digest")
        body = self.model_dump(mode="json", exclude={"state_identity_sha256"})
        if canonical_sha256(body) != self.state_identity_sha256:
            raise ValueError("state_identity_sha256 does not bind finalization state")
        return self


class CASEvidence(_ClosedFrozenModel):
    expected_model_sha256: Sha256String
    observed_model_sha256: Sha256String
    commit_point: Literal["model-cas"] = "model-cas"
    published: bool
    conflict: str | None = None


class _LinkedProjectConformanceBase(_ClosedFrozenModel):
    project_id: NonEmptyString
    expected_tree_sha256: Sha256String | None = None
    before_tree_sha256: Sha256String | None = None
    after_tree_sha256: Sha256String | None = None
    tracked_roster: TrackedRoster | None = None
    expected_tracked_tree_sha256: Sha256String | None = None
    before_tracked_tree_sha256: Sha256String | None = None
    after_tracked_tree_sha256: Sha256String | None = None
    payload: dict[str, Any]
    payload_sha256: Sha256String
    exit_code: Literal[0, 3, 13, 66, 74]

    @field_validator("payload")
    @classmethod
    def _freeze_payload(cls, value: dict[str, Any]) -> dict[str, Any]:
        return _freeze_json(value)

    @model_validator(mode="after")
    def _payload_binding(self) -> LinkedProjectConformance:
        if conformance_payload_sha256(self.payload) != self.payload_sha256:
            raise ValueError("payload_sha256 does not bind raw conformance payload")
        whole = (self.expected_tree_sha256, self.before_tree_sha256, self.after_tree_sha256)
        tracked = (
            self.expected_tracked_tree_sha256,
            self.before_tracked_tree_sha256,
            self.after_tracked_tree_sha256,
        )
        chosen = tracked if self.tracked_roster is not None else whole
        other = whole if self.tracked_roster is not None else tracked
        if any(value is None for value in chosen) or any(
            value is not None for value in other
        ):
            raise ValueError("linked conformance requires exactly one observation triple")
        if len(set(chosen)) != 1:
            raise ValueError(
                "linked conformance requires expected, before, and after tree equality"
            )
        return self


class _LinkedProjectConformanceV1(_LinkedProjectConformanceBase):
    root: Path
    expected_tree_sha256: Sha256String
    before_tree_sha256: Sha256String
    after_tree_sha256: Sha256String


class _LinkedProjectConformanceV2(_LinkedProjectConformanceV1):
    root: None = None
    locator: ProjectLocator


class _LinkedProjectConformanceV3(_LinkedProjectConformanceBase):
    locator: ProjectLocator
    tracked_roster: TrackedRoster
    expected_tracked_tree_sha256: Sha256String
    before_tracked_tree_sha256: Sha256String
    after_tracked_tree_sha256: Sha256String


class LinkedProjectConformance(_LinkedProjectConformanceBase):
    """Normalized conformance leaf; its caller owns the wire-version choice."""

    root: Path | None = None
    locator: ProjectLocator | None = None

    @model_validator(mode="after")
    def _one_coordinate(self) -> LinkedProjectConformance:
        if (self.root is None) == (self.locator is None):
            raise ValueError("linked conformance requires exactly one coordinate")
        return self

    @model_serializer(mode="wrap")
    def _serialize_selected_coordinate(self, handler):
        document = handler(self)
        document.pop("root" if self.root is None else "locator")
        for key in (
            ("expected_", "before_", "after_")
            if self.tracked_roster is not None
            else ("expected_tracked_", "before_tracked_", "after_tracked_")
        ):
            document.pop(f"{key}tree_sha256")
        if self.tracked_roster is None:
            document.pop("tracked_roster")
        return document


class AffectedCodeEvidence(_ClosedFrozenModel):
    ordered_references: tuple[NonEmptyString, ...]
    generated_code_written: Literal[False] = False
    extension_code_written: Literal[False] = False
    blast_radius: tuple[NonEmptyString, ...] = ()


class _EvolutionRecordBase(_ClosedFrozenModel):
    proposal_id: StableId
    proposal_sha256: Sha256String
    preview_sha256: Sha256String
    intent_sha256: Sha256String
    old_model_sha256: Sha256String
    new_model_sha256: Sha256String
    blast_radius_sha256: Sha256String
    accepted_blast_radius_sha256: Sha256String | None
    finalization_state_sha256: Sha256String
    operations: tuple[EvolutionOperation, ...]
    rationale: NonEmptyString
    audit: EvolutionOperationAudit
    validation: ValidationEvidence
    cas: CASEvidence
    affected_code: AffectedCodeEvidence
    conformance_exit_code: Literal[0, 3, 13, 66, 74]
    published_with_drift: bool
    model_commit_point: Literal["model-cas"] = "model-cas"
    transaction_scope: Literal["single-leaf CAS; no multi-file atomicity"] = (
        "single-leaf CAS; no multi-file atomicity"
    )
    record_identity_sha256: Sha256String

    @model_validator(mode="after")
    def _derived_conformance_fields(self) -> Self:
        linked = tuple(getattr(self, "linked_conformance", ()))
        aggregate = max(
            (item.exit_code for item in linked),
            default=0,
            key=lambda code: _CONFORMANCE_EXIT_PRECEDENCE[code],
        )
        if self.conformance_exit_code != aggregate:
            raise ValueError(
                "conformance_exit_code does not match linked conformance precedence"
            )
        if self.published_with_drift is not (aggregate == 13):
            raise ValueError(
                "published_with_drift does not match the aggregate conformance exit"
            )
        return self


class _EvolutionRecordV1(_EvolutionRecordBase):
    schema_version: Literal[LEGACY_EVOLUTION_SCHEMA_VERSION] = (
        LEGACY_EVOLUTION_SCHEMA_VERSION
    )
    linked_conformance: tuple[_LinkedProjectConformanceV1, ...]


class _EvolutionRecordV2(_EvolutionRecordBase):
    schema_version: Literal[LOCATOR_EVOLUTION_SCHEMA_VERSION] = LOCATOR_EVOLUTION_SCHEMA_VERSION
    linked_conformance: tuple[_LinkedProjectConformanceV2, ...]


class _EvolutionRecordV3(_EvolutionRecordBase):
    schema_version: Literal[EVOLUTION_SCHEMA_VERSION] = EVOLUTION_SCHEMA_VERSION
    linked_conformance: tuple[_LinkedProjectConformanceV3, ...]


class EvolutionRecord(_EvolutionRecordBase):
    schema_version: Literal[1, 2, 3] = LEGACY_EVOLUTION_SCHEMA_VERSION
    linked_conformance: tuple[LinkedProjectConformance, ...]

    @classmethod
    def model_validate(cls, obj: Any, *args: Any, **kwargs: Any) -> Self:
        if isinstance(obj, cls):
            return obj
        version = obj.get("schema_version") if isinstance(obj, dict) else None
        if version == LEGACY_EVOLUTION_SCHEMA_VERSION:
            reader: type[_EvolutionRecordBase] = _EvolutionRecordV1
        elif version == LOCATOR_EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionRecordV2
        elif version == EVOLUTION_SCHEMA_VERSION:
            reader = _EvolutionRecordV3
        else:
            raise _version_validation_error(cls.__name__, version)
        parsed = reader.model_validate(obj, *args, **kwargs)
        for leaf in obj.get("linked_conformance") or ():
            read_linked_project_conformance_document(leaf, envelope_version=version)
        return super().model_validate(parsed.model_dump(mode="python"))

    @classmethod
    def model_validate_json(
        cls, json_data: str | bytes | bytearray, *args: Any, **kwargs: Any
    ) -> Self:
        return cls.model_validate(_json_document(json_data), *args, **kwargs)

    @model_serializer(mode="wrap")
    def _serialize_wire_version(self, handler):
        document = handler(self)
        for conformance in document["linked_conformance"]:
            if self.schema_version == LEGACY_EVOLUTION_SCHEMA_VERSION:
                conformance.pop("locator", None)
            else:
                conformance.pop("root", None)
        return document

    @model_validator(mode="after")
    def _record_binding(self) -> EvolutionRecord:
        _refuse_source_documents_before_v3(self.schema_version, self.operations, "record")
        for conformance in self.linked_conformance:
            _refuse_cross_version_project(conformance, self.schema_version, "conformance leaf")
        body = self.model_dump(mode="json", exclude={"record_identity_sha256"})
        if canonical_sha256(body) != self.record_identity_sha256:
            raise ValueError("record_identity_sha256 does not bind record")
        if self.old_model_sha256 != self.cas.expected_model_sha256:
            raise ValueError("CAS expected identity differs from old model identity")
        if self.new_model_sha256 != self.cas.observed_model_sha256:
            raise ValueError("CAS observed identity differs from new model identity")
        breaking = breaking_operations(self.operations)
        if breaking and self.accepted_blast_radius_sha256 != self.blast_radius_sha256:
            raise ValueError("breaking records require the exact accepted blast radius")
        if (
            self.accepted_blast_radius_sha256 is not None
            and self.accepted_blast_radius_sha256 != self.blast_radius_sha256
        ):
            raise ValueError("record acceptance differs from its blast-radius identity")
        return self


def read_evolution_proposal_document(document: Any) -> EvolutionProposal:
    """Read one proposal after selecting its closed wire graph by envelope version."""

    return EvolutionProposal.model_validate(document)


def read_evolution_preview_document(document: Any) -> EvolutionPreview:
    """Read one preview after selecting its closed wire graph by envelope version."""

    return EvolutionPreview.model_validate(document)


def read_evolution_intent_document(document: Any) -> EvolutionIntent:
    """Read one staged intent through its explicit enclosing version."""

    return EvolutionIntent.model_validate(document)


def read_evolution_finalization_state_document(
    document: Any,
) -> EvolutionFinalizationState:
    """Read one pending-finalization claim through its closed envelope."""

    version = document.get("schema_version") if isinstance(document, dict) else None
    if version not in EVOLUTION_SCHEMA_VERSIONS:
        raise _version_validation_error(EvolutionFinalizationState.__name__, version)
    fields = frozenset(EvolutionFinalizationState.model_fields)
    fields -= frozenset() if version == EVOLUTION_SCHEMA_VERSION else {"linked_projects"}
    _refuse_foreign_keys(document, fields, f"a version {version} pending state")
    for project in document.get("linked_projects") or ():
        _refuse_foreign_keys(project, frozenset(_LinkedProjectV3.model_fields), "a v3 project")
    return EvolutionFinalizationState.model_validate(document)


def read_evolution_record_document(document: Any) -> EvolutionRecord:
    """Read one record after selecting its nested conformance graph by version."""

    return EvolutionRecord.model_validate(document)


def read_linked_project_conformance_document(
    document: Any,
    *,
    envelope_version: int,
) -> LinkedProjectConformance:
    """Read a standalone leaf using only its caller-supplied envelope version."""

    if envelope_version == LEGACY_EVOLUTION_SCHEMA_VERSION:
        reader: type[_LinkedProjectConformanceBase] = _LinkedProjectConformanceV1
    elif envelope_version == LOCATOR_EVOLUTION_SCHEMA_VERSION:
        reader = _LinkedProjectConformanceV2
    elif envelope_version == EVOLUTION_SCHEMA_VERSION:
        reader = _LinkedProjectConformanceV3
    else:
        raise _version_validation_error(
            LinkedProjectConformance.__name__, envelope_version
        )
    required = frozenset(n for n, f in reader.model_fields.items() if f.is_required())
    parsed = reader.model_validate(document)
    _refuse_foreign_keys(document, required, f"a version {envelope_version} conformance leaf")
    return LinkedProjectConformance.model_validate(parsed.model_dump(mode="python"))


__all__ = [
    "EVOLUTION_READ_ONLY_PENDING",
    "EVOLUTION_SCHEMA_VERSION",
    "LEGACY_EVOLUTION_SCHEMA_VERSION",
    "LOCATOR_EVOLUTION_SCHEMA_VERSION",
    "AffectedCodeEvidence",
    "ArtifactLocator",
    "BlastRadiusEntry",
    "BlastRadiusReport",
    "CASEvidence",
    "CommittedText",
    "ConstraintLocator",
    "ElementLocator",
    "EvolutionFinalizationState",
    "EvolutionIntent",
    "EvolutionOperation",
    "EvolutionOperationAudit",
    "EvolutionOperationKind",
    "EvolutionOutcomeReport",
    "EvolutionPolicyGapError",
    "EvolutionPreview",
    "EvolutionProposal",
    "EvolutionRecord",
    "LinkedProject",
    "LinkedProjectConformance",
    "ModelIdentityLocator",
    "NarrowedFrom",
    "OperationOutcome",
    "OutcomeRefusal",
    "PolicyIssue",
    "ProjectLocator",
    "RoleLocator",
    "ShapeAdded",
    "ShapeGroup",
    "ShapeMember",
    "ShapeReference",
    "SourceDocumentLocator",
    "StableLocator",
    "TrackedRoster",
    "ValidationEvidence",
    "ValidationFinding",
    "canonical_sha256",
    "conformance_payload_sha256",
    "read_evolution_finalization_state_document",
    "read_evolution_intent_document",
    "read_evolution_outcome_report_document",
    "read_evolution_preview_document",
    "read_evolution_proposal_document",
    "read_evolution_record_document",
    "read_linked_project_conformance_document",
]
