"""Compare one milestone action with complete alternatives without granting permission.

The caller verifies the context and supplies separate digests for the normalized
fields. Only fixed result labels and field names leave this module.
"""

_FIELDS = {
    "capture": ("source", "data"),
    "setup": ("source", "data", "commands"),
    "controller": ("source", "data", "commands", "budget"),
    "review": ("reviewer", "data", "budget"),
    "commit": ("branch", "commit_scope"),
}
_MAX_ALTERNATIVES = 128
_INVALID = "invalid scope comparison"


def _validate_row(row: dict[str, str], fields: tuple[str, ...]) -> None:
    """Check the exact keys and lowercase SHA-256 format before any lookup."""
    if type(row) is not dict or len(row) != len(fields):
        raise ValueError(_INVALID)
    for key, value in row.items():
        if (
            type(key) is not str
            or key not in fields
            or type(value) is not str
            or len(value) != 64
            or any(char not in "0123456789abcdef" for char in value)
        ):
            raise ValueError(_INVALID)


def compare_scope(
    *,
    action: str,
    requested: dict[str, str] | None,
    alternatives: tuple[dict[str, str], ...],
    blocked: bool,
    exhausted: bool,
) -> tuple[str, tuple[str, ...]]:
    """Report eligibility or the ordered differences from one nearest alternative.

    Each alternative stands alone. The caller must bind any amendment to the
    entire request, even when only one field differs.
    """
    if (
        type(action) is not str
        or action not in _FIELDS
        or type(blocked) is not bool
        or type(exhausted) is not bool
        or type(alternatives) is not tuple
        or len(alternatives) > _MAX_ALTERNATIVES
    ):
        raise ValueError(_INVALID)

    fields = _FIELDS[action]
    if exhausted and "budget" not in fields:
        raise ValueError(_INVALID)
    if requested is not None:
        _validate_row(requested, fields)
    for row in alternatives:
        _validate_row(row, fields)

    if requested is None:
        return "omitted", ()
    if blocked:
        return "blocked", ()
    if not alternatives:
        return "unselected", ()

    # Rank by distance, then by field positions in the action's schema.
    differences = (
        tuple(i for i, field in enumerate(fields) if requested[field] != row[field])
        for row in alternatives
    )
    nearest = min(differences, key=lambda positions: (len(positions), positions))

    # The current balance cannot affect which set of terms is nearest.
    changed = tuple(
        field for i, field in enumerate(fields)
        if i in nearest or (exhausted and field == "budget")
    )
    return ("changed", changed) if changed else ("matched", ())
