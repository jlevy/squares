"""R1 of review lane r1297: is a source's `T` the record's `s(11)`?

Clean-room, written before any file of the reviewed source was opened. The record's
number is `T = (6u + 4) / (1 + 2u - u^2)` with `u` the root in `(9/25, 37/100)` of
`5u^8 - 10u^7 - 2u^6 + 14u^5 + 12u^4 - 6u^3 + 2u^2 + 2u - 1` (`T-060`).

`record()` recomputes the minimal polynomial of `T` from that alone, by a resultant, and
holds it against the published degree-8 polynomial. `same_number(spec)` decides whether a
transcribed definition is the same real number, exactly:

- `{"kind": "poly", "coeffs": [...], "interval": ["a", "b"]}`: the root of an integer
  polynomial (highest degree first) in a closed rational interval. Accepted when the
  record's minimal polynomial divides the polynomial, the polynomial has exactly one root
  in the interval, and the record's polynomial has one there too.
- `{"kind": "rational-function", "gen_coeffs": [...], "gen_interval": ["a", "b"],
  "num": "...", "den": "..."}`: `num(g) / den(g)` for `g` the root of `gen_coeffs` in the
  interval, the two expressions being polynomials in `g` written in SymPy syntax. Accepted
  when the generator has one root in its interval, `den` does not vanish there, the
  value is a root of the record's polynomial (the generator's irreducible factor divides
  the record's polynomial evaluated at `num/den` and cleared of denominators), and a
  rational enclosure of the value lies inside `T_INTERVAL`, which holds one root of the
  record's polynomial.

Nothing here reads digits to decide equality. Usage, from `packing/`:

    uv run --frozen --all-extras --group dev python \
        resources/web/wand125-1297-review-2026-12-16/programs/r1297_endpoint.py SPEC.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import sympy as sp

U_POLY = (5, -10, -2, 14, 12, -6, 2, 2, -1)
U_INTERVAL = ("9/25", "37/100")
S_PUBLISHED = (1, -20, 178, -842, 1923, -496, -6754, 12420, -6865)
T_INTERVAL = ("3877/1000", "3878/1000")

x, g = sp.symbols("x g")


def poly_of(coeffs: Any, symbol: sp.Symbol) -> sp.Poly:
    return sp.Poly([sp.Integer(int(c)) for c in coeffs], symbol, domain="ZZ")


def roots_in(poly: sp.Poly, lo: sp.Rational, hi: sp.Rational) -> int:
    """Distinct real roots of `poly` in the closed interval, by Sturm counts."""
    square_free = sp.Poly(sp.sqf_part(poly.as_expr()), *poly.gens, domain="QQ")
    return int(square_free.count_roots(lo, hi))


def record() -> dict[str, Any]:
    """The record's `T`, from the `u` polynomial and the closed form alone."""
    u_poly = poly_of(U_POLY, g)
    lo, hi = sp.Rational(U_INTERVAL[0]), sp.Rational(U_INTERVAL[1])
    relation = sp.Poly((1 + 2 * g - g**2) * x - (6 * g + 4), g, x, domain="ZZ")
    resultant = sp.Poly(sp.resultant(u_poly.as_expr(), relation.as_expr(), g), x, domain="ZZ")
    factors = [sp.Poly(f, x, domain="ZZ") for f, _ in sp.factor_list(resultant.as_expr())[1]]
    t_lo, t_hi = sp.Rational(T_INTERVAL[0]), sp.Rational(T_INTERVAL[1])
    holding = [f for f in factors if roots_in(f, t_lo, t_hi)]
    published = poly_of(S_PUBLISHED, x)
    negated = sp.Poly(-published.as_expr(), x, domain="ZZ")
    minimal = holding[0] if len(holding) == 1 else None
    value = None
    if minimal is not None:
        located = [r for r in sp.real_roots(minimal) if t_lo <= r <= t_hi]
        value = sp.N(located[0], 60) if len(located) == 1 else None
    return {
        "u_roots_in_interval": roots_in(u_poly, lo, hi),
        "u_irreducible": bool(u_poly.is_irreducible),
        "resultant_degree": int(resultant.degree()),
        "factor_degrees": sorted(int(f.degree()) for f in factors),
        "factors_with_root_in_T_interval": len(holding),
        "minimal_polynomial": [int(c) for c in minimal.all_coeffs()] if minimal else None,
        "equals_published": bool(minimal is not None and minimal in (published, negated)),
        "published_irreducible": bool(published.is_irreducible),
        "published_real_roots": roots_in(published, sp.Rational(-100), sp.Rational(100)),
        "published_roots_in_T_interval": roots_in(published, t_lo, t_hi),
        "T_60_digits": str(value) if value is not None else None,
    }


def _same_poly(spec: dict[str, Any]) -> dict[str, Any]:
    published = poly_of(S_PUBLISHED, x)
    source = poly_of(spec["coeffs"], x)
    lo, hi = sp.Rational(spec["interval"][0]), sp.Rational(spec["interval"][1])
    remainder = sp.rem(source.as_expr(), published.as_expr(), x)
    divides = sp.simplify(remainder) == 0
    source_roots = roots_in(source, lo, hi)
    record_roots = roots_in(published, lo, hi)
    return {
        "record_polynomial_divides_source": bool(divides),
        "source_roots_in_interval": source_roots,
        "record_roots_in_interval": record_roots,
        "same_number": bool(divides and source_roots == 1 and record_roots == 1),
    }


def _same_rational_function(spec: dict[str, Any]) -> dict[str, Any]:
    published = poly_of(S_PUBLISHED, x)
    generator = poly_of(spec["gen_coeffs"], g)
    lo, hi = sp.Rational(spec["gen_interval"][0]), sp.Rational(spec["gen_interval"][1])
    names = {"g": g}
    num = sp.Poly(sp.sympify(spec["num"], locals=names), g, domain="QQ")
    den = sp.Poly(sp.sympify(spec["den"], locals=names), g, domain="QQ")
    generator_roots = roots_in(generator, lo, hi)
    out: dict[str, Any] = {"generator_roots_in_interval": generator_roots}
    if generator_roots != 1:
        return {**out, "same_number": False}
    # The generator's own irreducible factor at this root, so a common factor with the
    # denominator is a zero denominator and nothing else.
    factor = next(
        sp.Poly(f, g, domain="QQ")
        for f, _ in sp.factor_list(generator.as_expr())[1]
        if roots_in(sp.Poly(f, g, domain="QQ"), lo, hi)
    )
    if sp.rem(den.as_expr(), factor.as_expr(), g) == 0:
        return {**out, "denominator_vanishes": True, "same_number": False}
    # num(g)/den(g) is a root of `published` iff published(num/den) * den^8 vanishes at g,
    # iff the generator's irreducible factor divides that polynomial.
    degree = int(published.degree())
    lifted = sum(
        sp.Integer(int(c)) * num.as_expr() ** (degree - i) * den.as_expr() ** i
        for i, c in enumerate(S_PUBLISHED)
    )
    is_root = sp.rem(sp.expand(lifted), factor.as_expr(), g) == 0
    out["value_is_a_root_of_record_polynomial"] = bool(is_root)
    if not is_root:
        return {**out, "same_number": False}
    # Which root: the value is a root of the record's polynomial, and the record's T is
    # the only root in T_INTERVAL (checked), so the value is T iff it lies there. Enclose
    # num/den over a shrinking isolating interval of the generator until the enclosure is
    # inside T_INTERVAL or disjoint from it.
    t_lo, t_hi = sp.Rational(T_INTERVAL[0]), sp.Rational(T_INTERVAL[1])
    if roots_in(published, t_lo, t_hi) != 1:
        return {**out, "same_number": False, "undecided": True}
    for _ in range(400):
        mid = (lo + hi) / 2
        if roots_in(factor, lo, mid) == 1:
            hi = mid
        else:
            lo = mid
        value_lo, value_hi = _enclose(num, den, lo, hi)
        if value_lo is None or value_hi is None:
            continue
        inside = bool(t_lo < value_lo and value_hi < t_hi)
        outside = bool(value_hi < t_lo or t_hi < value_lo)
        if inside or outside:
            out["enclosure"] = [str(value_lo), str(value_hi)]
            out["enclosure_inside_T_interval"] = inside
            return {**out, "same_number": inside}
    return {**out, "same_number": False, "undecided": True}


def _range(poly: sp.Poly, lo: sp.Rational, hi: sp.Rational) -> tuple[sp.Rational, sp.Rational]:
    """A rational enclosure of `poly` over `[lo, hi]`, by Horner in interval arithmetic."""
    a, b = sp.Integer(0), sp.Integer(0)
    for c in poly.all_coeffs():
        products = [a * lo, a * hi, b * lo, b * hi]
        a, b = min(products) + c, max(products) + c
    return sp.Rational(a), sp.Rational(b)


def _enclose(
    num: sp.Poly, den: sp.Poly, lo: sp.Rational, hi: sp.Rational
) -> tuple[sp.Rational | None, sp.Rational | None]:
    n_lo, n_hi = _range(num, lo, hi)
    d_lo, d_hi = _range(den, lo, hi)
    if d_lo <= 0 <= d_hi:
        return None, None
    quotients = [n_lo / d_lo, n_lo / d_hi, n_hi / d_lo, n_hi / d_hi]
    return min(quotients), max(quotients)


def same_number(spec: dict[str, Any]) -> dict[str, Any]:
    if spec["kind"] == "poly":
        return _same_poly(spec)
    if spec["kind"] == "rational-function":
        return _same_rational_function(spec)
    msg = f"unknown kind {spec['kind']!r}"
    raise ValueError(msg)


def main(argv: list[str]) -> int:
    report: dict[str, Any] = {"record": record()}
    ok = bool(report["record"]["equals_published"])
    for path in argv:
        specs = json.loads(Path(path).read_text(encoding="utf-8"))
        for spec in specs:
            verdict = same_number(spec)
            expected = spec.get("expect", True)
            report.setdefault("specs", []).append(
                {"id": spec.get("id"), "expect": expected, **verdict}
            )
            ok = ok and verdict["same_number"] == expected
    report["ok"] = ok
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
