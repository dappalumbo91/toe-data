"""Exact fractions from printed text.

The value is read from the characters the source printed. Digit-group spaces
are removed. Nothing is rounded. A print with "..." is a truncated exact value
and has no single fraction; it is reported as such and not guessed.
"""

from __future__ import annotations

import re
from fractions import Fraction

_SUPERSCRIPT = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
_NUMBER = re.compile(r"(?<![\w.^])([-+]?)(\d{1,3}(?: \d{3})+|\d+)(\.\d+(?: \d+)*)?")
_E_EXP = re.compile(r"\s*[eE]\s*([-+]?\d+)\b")
_TIMES_EXP = re.compile(r"(?:×|\*|\bx)\s*10\s*\^\s*\(?([-+]?\d+)\)?")
_SUP_EXP = re.compile(r"10([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)")

OK = "ok"
TRUNCATED = "printed_truncated"
NO_NUMBER = "no_number"
EMPTY = "empty"
STATUSES = frozenset({OK, TRUNCATED, NO_NUMBER, EMPTY, "parse_mismatch"})


def _normalize(text: str) -> str:
    t = text.replace("−", "-").replace("\u2009", " ").replace("\u00a0", " ").replace("_", "")
    t = _SUP_EXP.sub(lambda m: "10^" + m.group(1).translate(_SUPERSCRIPT), t)
    return t.strip()


def parse_printed(text: str | None) -> tuple[Fraction | None, str]:
    """Return (central value as an exact Fraction, status).

    Accepted forms: "7294.299 541 71", "6.644 657 3450 e-27", "879.4 ± 0.6 s",
    "(25.47 ± 0.29) × 10^-6", "1165920705(148) × 10^-12", "> 2.4 × 10^34 yr",
    "299_792_458", "a/b".
    """
    if text is None or not str(text).strip():
        return None, EMPTY
    t = _normalize(str(text))
    if "..." in t or "…" in t:
        return None, TRUNCATED
    frac = re.fullmatch(r"\s*([-+]?\d+)\s*/\s*(\d+)\s*", t)
    if frac:
        return Fraction(int(frac.group(1)), int(frac.group(2))), OK
    m = _NUMBER.search(t)
    if not m:
        return None, NO_NUMBER
    sign, whole, dec = m.group(1), m.group(2), m.group(3) or ""
    digits = (whole + dec).replace(" ", "")
    value = Fraction(digits)
    if sign == "-":
        value = -value
    rest = t[m.end():]
    exp = None
    em = _E_EXP.match(rest)
    if em:
        exp = int(em.group(1))
    else:
        tm = _TIMES_EXP.search(rest)
        if tm:
            exp = int(tm.group(1))
    if exp is not None:
        value *= Fraction(10) ** exp
    return value, OK


def as_text(value: Fraction | None) -> str | None:
    return None if value is None else str(value)


def agrees(value: Fraction, real: float, rel: float = 1e-12) -> bool:
    if real == 0:
        return value == 0
    return abs(float(value) - real) <= rel * abs(real)
