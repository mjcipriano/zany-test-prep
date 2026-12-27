"""The number tables of the reference sheets, worked out here rather than copied.

The normal curve uses ``math.erf``. The critical values of t and chi-square are found
by bisection on their tail areas, which come from the incomplete beta and gamma
functions below (the usual continued fraction and series). ``test_reference_sheets.py``
works the areas out again by adding up the density curves, and compares a set of values
with the tables of the NIST/SEMATECH e-Handbook.
"""
from __future__ import annotations

import math

# Tail areas across the top of the t and chi-square tables, and the confidence level
# that goes with each one for t.
TAILS = ["0.25", "0.20", "0.15", "0.10", "0.05", "0.025", "0.02", "0.01", "0.005",
         "0.0025", "0.001", "0.0005"]
T_ROWS = [*range(1, 31), 40, 50, 60, 80, 100, 1000, None]  # None: no limit (the normal curve)
CHI_ROWS = [*range(1, 31), 40, 50, 60, 80, 100]


def normal_left(z: float) -> float:
    """Area under the standard normal curve to the left of z."""
    return 0.5 * math.erfc(-z / math.sqrt(2))


def gamma_right(a: float, x: float) -> float:
    """Upper regularized incomplete gamma function Q(a, x)."""
    if x <= 0:
        return 1.0
    front = math.exp(a * math.log(x) - x - math.lgamma(a))
    if x < a + 1:  # series for the lower part
        term = total = 1.0 / a
        n = a
        while abs(term) > abs(total) * 1e-16:
            n += 1
            term *= x / n
            total += term
        return 1.0 - front * total
    tiny = 1e-300  # continued fraction for the upper part (Lentz)
    b = x + 1 - a
    c, d = 1 / tiny, 1 / b
    h = d
    for i in range(1, 10_000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1 / (d if abs(d) > tiny else tiny)
        c = b + an / c
        c = c if abs(c) > tiny else tiny
        step = d * c
        h *= step
        if abs(step - 1) < 1e-15:
            break
    return front * h


def beta_part(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    if x > (a + 1) / (a + b + 2):  # the fraction settles faster from the other end
        return 1.0 - beta_part(b, a, 1 - x)
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x)) / a
    tiny = 1e-300
    c, d = 1.0, 1 - (a + b) * x / (a + 1)
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 10_000):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                    -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 + num * d
            d = 1 / (d if abs(d) > tiny else tiny)
            c = 1 + num / c
            c = c if abs(c) > tiny else tiny
            step = d * c
            h *= step
        if abs(step - 1) < 1e-15:
            break
    return front * h


def t_right(t: float, df: float | None) -> float:
    """Area to the right of t (t at least 0); df None is the normal curve."""
    if df is None:
        return normal_left(-t)
    return 0.5 * beta_part(df / 2, 0.5, df / (df + t * t))


def chi_right(x: float, df: float) -> float:
    """Area to the right of x under the chi-square curve."""
    return gamma_right(df / 2, x / 2)


def _where(area, tail: float) -> float:
    """The point with `tail` area to its right."""
    low, high = 0.0, 1.0
    while area(high) > tail:
        high *= 2
    for _ in range(200):
        mid = (low + high) / 2
        if area(mid) > tail:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def t_value(tail: float, df: float | None) -> float:
    return _where(lambda t: t_right(t, df), tail)


def chi_value(tail: float, df: float) -> float:
    return _where(lambda x: chi_right(x, df), tail)


def _places(v: float, most: int) -> str:
    """At most four figures: 2.228, 12.71, 318.3 (`most` is the places of a small number)."""
    if most == 3 and v < 9.9995:
        return f"{v:.3f}"
    return f"{v:.2f}" if v < 99.995 else f"{v:.1f}"


def _lead(v: str) -> str:
    """Tables leave out the zero before the decimal point; a phone has the least room."""
    return v[1:] if v.startswith("0.") else v


def z_grid() -> dict:
    """Area to the left of z, in two halves joined: -3.4 to 3.4 by hundredths."""
    columns = [f".0{h}" for h in range(10)]
    rows = []
    for tenth in range(-34, 35):
        sign = "−" if tenth < 0 else ""
        cells = []
        for h in range(10):
            z = (abs(tenth) * 10 + h) / 100
            cells.append(_lead(f"{normal_left(-z if tenth < 0 else z):.4f}"))
        rows.append({"h": f"{sign}{abs(tenth) / 10:.1f}", "v": cells})
        if tenth == 0:  # the row for -0.0 is the other half of the curve
            rows.insert(-1, {"h": "−0.0", "v": [_lead(f"{normal_left(-h / 100):.4f}") for h in range(10)]})
    return {"type": "grid", "corner": "z", "columns": columns, "rows": rows}


def t_grid() -> dict:
    rows = [{"h": "∞" if df is None else str(df),
             "v": [_lead(_places(t_value(float(p), df), 3)) for p in TAILS]} for df in T_ROWS]
    levels = [f"{100 * (1 - 2 * float(p)):g}%" for p in TAILS]
    return {"type": "grid", "corner": "df", "columns": [_lead(p) for p in TAILS],
            "second": {"title": "C", "columns": levels}, "rows": rows}


def chi_grid(tails: list[str] = TAILS, rows: list[int] = CHI_ROWS) -> dict:
    return {"type": "grid", "corner": "df", "columns": [_lead(p) for p in tails],
            "rows": [{"h": str(df), "v": [_places(chi_value(float(p), df), 2) for p in tails]} for df in rows]}
