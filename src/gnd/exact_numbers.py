"""Bounded, canonical text for model-declared decimal and rational scalars."""
from __future__ import annotations

import re
from fractions import Fraction

KINDS = frozenset({"Decimal", "Rational"})
BINARY_KINDS = frozenset({"Float", "Number"})
EXTENDED_AGGREGATES = KINDS | BINARY_KINDS
MAX_CHARS = 1024
MAX_BITS = 4096
_DECIMAL = re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?")
_RATIONAL = re.compile(r"([+-]?[0-9]+)/([0-9]+)")


class ExactScalar(str):
    """Canonical JSON text carrying its declared type during native evaluation."""

    __slots__ = ()
    primitive: str

    def ratio(self) -> Fraction:
        return Fraction(str(self))


class DecimalScalar(ExactScalar):
    __slots__ = ()
    primitive = "Decimal"


class RationalScalar(ExactScalar):
    __slots__ = ()
    primitive = "Rational"


def bounded(value: Fraction) -> bool:
    return max(value.numerator.bit_length(), value.denominator.bit_length()) <= MAX_BITS


def encode(kind: str, value: Fraction) -> ExactScalar:
    if not bounded(value):
        raise ValueError("exact scalar exceeds the bit limit")
    if kind == "Rational":
        text = f"{value.numerator}/{value.denominator}"
        cls = RationalScalar
    elif kind == "Decimal":
        denominator = value.denominator
        twos = (denominator & -denominator).bit_length() - 1
        denominator >>= twos
        fives = 0
        while denominator % 5 == 0:
            denominator //= 5
            fives += 1
        if denominator != 1:
            raise ValueError("fraction has no finite decimal expansion")
        scale = max(twos, fives)
        if scale > MAX_CHARS:
            raise ValueError("decimal exceeds the wire limit")
        coefficient = abs(value.numerator) * 2 ** (scale - twos) * 5 ** (scale - fives)
        digits = str(coefficient).zfill(scale + 1)
        text = ("-" if value < 0 else "") + (digits[:-scale] + "." + digits[-scale:] if scale else digits)
        cls = DecimalScalar
    else:
        raise ValueError("unknown exact primitive")
    if len(text) > MAX_CHARS:
        raise ValueError("exact scalar exceeds the wire limit")
    return cls(text)


def parse(kind: str, text: object) -> ExactScalar:
    if not isinstance(text, str) or not 1 <= len(text) <= MAX_CHARS:
        raise ValueError("expected bounded exact numeric text")
    if kind == "Decimal" and _DECIMAL.fullmatch(text):
        return encode(kind, Fraction(text))
    if kind == "Rational" and (parts := _RATIONAL.fullmatch(text)):
        numerator, denominator = map(int, parts.groups())
        if denominator:
            return encode(kind, Fraction(numerator, denominator))
    raise ValueError("invalid exact numeric text")


def valid(kind: str, text: object) -> bool:
    try:
        parse(kind, text)
    except ValueError:
        return False
    return True


def normalized(kind: str | None, value: object) -> object:
    """The one spelling of a decimal or rational text; any other value as it is.

    Invalid text stays too: the validator of the reader reports where it is."""
    if kind not in KINDS or not isinstance(value, str):
        return value
    try:
        return str(parse(str(kind), value))
    except ValueError:
        return value


def literal(term: object) -> str | None:
    if isinstance(term, dict) and len(term) == 1:
        return {"decimal": "Decimal", "rational": "Rational"}.get(next(iter(term)))
    return None
