"""Closed extraction observations and their bindings to verified source bytes."""
from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from gnd import input_policy
from gnd.anchors import AnchorError, canonical_document_text, excerpt_matches
from gnd.artifacts import canonical_json_bytes, sha256_hex
from gnd.errors import ValidationIssue
from gnd.model_index import ModelIndex

Digest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
Text = Annotated[str, StringConstraints(pattern=r"\S")]
Index = Annotated[int, Field(ge=0)]


class _Closed(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class SourceSpan(_Closed):
    document_sha256: Digest
    start: Index
    end: Index
    excerpt_sha256: Digest


class NearestFact(_Closed):
    fact_type: Text
    reason: Text


class Observation(_Closed):
    id: Text
    span: SourceSpan
    note: Text


class UnplacedClaim(Observation):
    nearest: NearestFact | None = None

    @model_validator(mode="after")
    def _nearest_if_supplied(self):
        if "nearest" in self.model_fields_set and self.nearest is None:
            raise ValueError("nearest must be an object when present")
        return self


class StretchedRow(Observation):
    fact_type: Text
    row_index: Index
    row_sha256: Digest


class ExtractionFeedback(_Closed):
    unplaced: list[UnplacedClaim]
    stretched: list[StretchedRow]

    @model_validator(mode="after")
    def _unique_observations(self):
        ids = set()
        rows = set()
        for path, item in self.entries():
            if item.id in ids:
                raise ValueError(f"{path}.id repeats an observation ID")
            ids.add(item.id)
            if isinstance(item, StretchedRow):
                key = (item.fact_type, item.row_index)
                if key in rows:
                    raise ValueError(f"{path}.row_index repeats a marked row")
                rows.add(key)
        return self

    def entries(self) -> Iterator[tuple[str, UnplacedClaim | StretchedRow]]:
        for i, claim in enumerate(self.unplaced):
            yield f"feedback.unplaced[{i}]", claim
        for i, row in enumerate(self.stretched):
            yield f"feedback.stretched[{i}]", row


def binding_issue(feedback: ExtractionFeedback, *, model, population_bytes: bytes,
                  document_bytes: bytes, document_sha256: str) -> ValidationIssue | None:
    """Check the original row order and NFC code-point spans after outer binding."""
    def invalid(path, message):
        return ValidationIssue(path=path, message=message, rule_id="extraction:feedback-invalid")

    if not (feedback.unplaced or feedback.stretched):
        return None
    try:
        text = canonical_document_text(document_bytes)
    except AnchorError:
        return invalid("feedback", "source spans require a complete, bounded UTF-8 document")
    facts = {}
    if feedback.stretched:
        try:
            facts = input_policy.loads(population_bytes, parse_float=Decimal).get("facts", {})
        except (ValueError, UnicodeError):
            return invalid("feedback.stretched", "row references require the verified JSON population")
    fact_ids = {fact["id"] for fact in ModelIndex.for_model(model).iter_fact_types_shared()}
    checked_spans = set()
    for path, entry in feedback.entries():
        span = entry.span
        if span.document_sha256 != document_sha256:
            return invalid(path + ".span.document_sha256", "span selects a different document")
        locator = (span.start, span.end, span.excerpt_sha256)
        if locator not in checked_spans:
            if not excerpt_matches(text, *locator):
                return invalid(path + ".span", "span bounds or excerpt digest disagree with the source")
            checked_spans.add(locator)
        if isinstance(entry, UnplacedClaim):
            if entry.nearest and entry.nearest.fact_type not in fact_ids:
                return invalid(path + ".nearest.fact_type", "nearest fact type is absent")
            continue
        if entry.fact_type not in fact_ids:
            return invalid(path + ".fact_type", "marked fact type is absent")
        rows = facts.get(entry.fact_type, [])
        if entry.row_index >= len(rows):
            return invalid(path + ".row_index", "marked row is absent")
        try:
            digest = sha256_hex(canonical_json_bytes(rows[entry.row_index], exact_numbers=True))
        except (ValueError, UnicodeError):
            return invalid(path + ".row_sha256", "marked row has no canonical JSON digest")
        if digest != entry.row_sha256:
            return invalid(path + ".row_sha256", "marked row digest disagrees with the population")
    return None
