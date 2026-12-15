"""One policy walk for document-extraction fact-type scope."""

from __future__ import annotations

from gnd.documents import Model, structured_derivation_ids
from gnd.model_queries import reference_fact_ids

__all__ = [
    "REFERENCE_OWNED_INAPPLICABLE_REASON",
    "STRUCTURED_DERIVATION_INAPPLICABLE_REASON",
    "fact_type_scope",
    "reference_owned_ids",
]

STRUCTURED_DERIVATION_INAPPLICABLE_REASON = (
    "structured-derived fact types are computed from asserted facts "
    "and are outside document extraction scope"
)

REFERENCE_OWNED_INAPPLICABLE_REASON = (
    "reference-owned fact types are fixed supplied facts "
    "and are outside document extraction scope"
)


def reference_owned_ids(model: Model) -> frozenset[str]:
    """The fact types a declared reference population owns."""
    return frozenset(
        str(fact_type_id)
        for declaration in model.reference_populations or ()
        for fact_type_id in reference_fact_ids(declaration)
    )


def fact_type_scope(model: Model) -> dict[str, str | None]:
    """Classify every fact type once; ``None`` means document-extractable."""
    structured = set(structured_derivation_ids(model))
    owned = reference_owned_ids(model)
    return {
        fact_type_id: (
            STRUCTURED_DERIVATION_INAPPLICABLE_REASON
            if fact_type_id in structured
            else REFERENCE_OWNED_INAPPLICABLE_REASON
            if fact_type_id in owned
            else None
        )
        for fact_type in model.fact_types
        for fact_type_id in [str(fact_type.get("id"))]
    }
