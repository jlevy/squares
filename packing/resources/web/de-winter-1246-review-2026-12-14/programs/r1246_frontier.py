"""Clean-room exact frontier comparator against main's packing/frontier/n-*.md records.

Written blind in Commit 2 before downloading or reading SquarePacking-LowerBounds.zip.
Compares exact rational lower-bound claims against main's verified_lower_bound,
reported_lower_bound, and verified_upper_bound using exact Fraction, exact quadratic-surd
a + b*sqrt(c) comparison, and rigorous decimal-interval bounds where a lane prints only
a truncated/rounded decimal.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from r1246_exact import parse_exact_rational

_SQRT_SIMPLE_RE = re.compile(
    r"^\s*(?:([+-]?\d+(?:/\d+)?)\s*([+-])\s*)?"
    r"(?:(\d+(?:/\d+)?)\s*\*?\s*)?sqrt\(\s*(\d+(?:/\d+)?)\s*\)"
    r"(?:\s*/\s*(\d+))?\s*$"
)
_DEC_TRUNC_RE = re.compile(r"^(\d+)\.(\d+)(?:…|\.\.\.)?$")


def _squarefree_part(n: int) -> tuple[int, int]:
    """Return (s, sf) with n = s^2 * sf and sf squarefree."""
    if n < 0:
        raise ValueError(f"negative radicand {n}")
    if n == 0:
        return 0, 0
    s = 1
    sf = n
    d = 2
    while d * d <= sf:
        while sf % (d * d) == 0:
            s *= d
            sf //= d * d
        d += 1 if d == 2 else 2
    return s, sf


@dataclass(frozen=True)
class ExactSurd:
    """Exact real number a + b * sqrt(c) with a, b in Q and c >= 0 squarefree integer."""

    a: Fraction
    b: Fraction
    c: int

    def compare_fraction(self, x: Fraction) -> int:
        """Return -1 if self < x, 0 if self == x, +1 if self > x."""
        rhs = x - self.a
        if self.b == 0 or self.c == 0:
            res = -1 if rhs > 0 else (1 if rhs < 0 else 0)
        elif self.b > 0 and rhs <= 0:
            res = 1
        elif self.b < 0 and rhs >= 0:
            res = -1
        else:
            lhs_sq = self.b * self.b * self.c
            rhs_sq = rhs * rhs
            raw = -1 if lhs_sq < rhs_sq else (1 if lhs_sq > rhs_sq else 0)
            res = raw if self.b > 0 else -raw
        return res


def parse_exact_surd(expr: str) -> ExactSurd | None:
    """Parse rational or a +/- (p/q)*sqrt(r) form into ExactSurd, else None."""
    s = expr.strip().replace("√", "sqrt")
    try:
        q = parse_exact_rational(s)
        return ExactSurd(q, Fraction(0), 0)
    except ValueError:
        pass

    m = _SQRT_SIMPLE_RE.match(s)
    if not m:
        return None
    a_s, sign_s, coeff_s, rad_s, div_s = m.groups()
    a = parse_exact_rational(a_s) if a_s else Fraction(0)
    sign = -1 if sign_s == "-" else 1
    coeff = parse_exact_rational(coeff_s) if coeff_s else Fraction(1)
    if div_s:
        coeff = coeff / int(div_s)
    rad = parse_exact_rational(rad_s)
    # sqrt(num/den) = sqrt(num*den) / den
    num_prod = rad.numerator * rad.denominator
    sq, sf = _squarefree_part(num_prod)
    b = sign * coeff * Fraction(sq, rad.denominator)
    return ExactSurd(a, b, sf)


def _strip_bound_exact(n: int) -> ExactSurd:
    """Karakuş T-083 strip bound: 1/2 + sqrt(n - floor(sqrt(n)) + 1/4)."""
    k = math.isqrt(n)
    rad = Fraction(n - k, 1) + Fraction(1, 4)
    num_prod = rad.numerator * rad.denominator
    sq, sf = _squarefree_part(num_prod)
    return ExactSurd(Fraction(1, 2), Fraction(sq, rad.denominator), sf)


def parse_lane_bound(
    n: int, lane: dict[str, Any] | None
) -> tuple[ExactSurd | None, tuple[Fraction, Fraction] | None, str]:
    """Return (exact_surd, rigorous_interval, raw_display) for a frontier lane."""
    if not lane:
        return None, None, ""
    ef = lane.get("exact_form")
    val = lane.get("value")
    raw = str(ef) if ef is not None else (str(val) if val is not None else "")
    surd: ExactSurd | None = None
    iv: tuple[Fraction, Fraction] | None = None
    disp = raw

    if ef is not None:
        ef_s = str(ef).strip()
        disp = ef_s
        surd = parse_exact_surd(ef_s)
        if surd is None and (
            "1/2 + sqrt(n - floor(sqrt(n)) + 1/4)" in ef_s or "1/2 + √(" in ef_s
        ):
            surd = _strip_bound_exact(n)

    if surd is None and val is not None:
        vs = str(val).strip()
        disp = vs
        try:
            q = parse_exact_rational(vs)
            m = _DEC_TRUNC_RE.match(vs)
            if m and ef is None:
                ulp = Fraction(1, 10 ** len(m.group(2)))
                iv = (q - ulp, q + ulp)
            else:
                surd = ExactSurd(q, Fraction(0), 0)
        except ValueError:
            m = _DEC_TRUNC_RE.match(vs)
            if m:
                d = len(m.group(2))
                base = Fraction(int(m.group(1) + m.group(2)), 10**d)
                iv = (base, base + Fraction(1, 10**d))

    return surd, iv, disp


def compare_claim_to_lane(
    claim: Fraction,
    surd: ExactSurd | None,
    interval: tuple[Fraction, Fraction] | None,
) -> tuple[str, float | None]:
    """Compare claim against a lane bound."""
    if surd is not None:
        cmp_val = surd.compare_fraction(claim)
        lane_approx = float(surd.a) + float(surd.b) * math.sqrt(surd.c)
        rel = (
            "strictly_above"
            if cmp_val < 0
            else ("equal" if cmp_val == 0 else "strictly_below")
        )
        return rel, (0.0 if cmp_val == 0 else float(claim) - lane_approx)
    if interval is not None:
        lo, hi = interval
        diff = float(claim) - float((lo + hi) / 2)
        rel = (
            "strictly_above"
            if claim > hi
            else ("strictly_below" if claim < lo else "undecided")
        )
        return rel, diff
    return "missing", None


def load_frontier_case(frontier_dir: Path, n: int) -> dict[str, Any]:
    """Read YAML frontmatter from packing/frontier/n-NNN.md."""
    p = frontier_dir / f"n-{n:03d}.md"
    text = p.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"missing frontmatter in {p}")
    end = text.index("\n---\n", 4)
    doc = yaml.safe_load(text[4:end])
    return dict(doc["packing"])


def compare_claims_against_frontier(
    frontier_dir: Path,
    claims: dict[int, Fraction],
) -> dict[str, Any]:
    """Compare a mapping {n: exact Fraction lower bound} against all lanes on main."""
    rows: list[dict[str, Any]] = []
    counts = {
        "total": len(claims),
        "strictly_above_verified": 0,
        "equal_verified": 0,
        "strictly_below_verified": 0,
        "undecided_verified": 0,
        "strictly_above_reported": 0,
        "equal_reported": 0,
        "strictly_below_reported": 0,
        "undecided_reported": 0,
        "strictly_above_both": 0,
        "below_verified_upper": 0,
        "violates_verified_upper": 0,
        "closed_cases_claimed": 0,
    }

    for n in sorted(claims):
        claim = claims[n]
        case = load_frontier_case(frontier_dir, n)
        status = str(case.get("status", "unknown"))
        if status == "closed":
            counts["closed_cases_claimed"] += 1

        vl_surd, vl_iv, vl_raw = parse_lane_bound(n, case.get("verified_lower_bound"))
        rl_surd, rl_iv, rl_raw = parse_lane_bound(n, case.get("reported_lower_bound"))
        vu_surd, vu_iv, vu_raw = parse_lane_bound(n, case.get("verified_upper_bound"))

        vl_rel, vl_diff = compare_claim_to_lane(claim, vl_surd, vl_iv)
        rl_rel, rl_diff = compare_claim_to_lane(claim, rl_surd, rl_iv)
        vu_rel, vu_diff = compare_claim_to_lane(claim, vu_surd, vu_iv)

        if vl_rel == "strictly_above":
            counts["strictly_above_verified"] += 1
        elif vl_rel == "equal":
            counts["equal_verified"] += 1
        elif vl_rel == "strictly_below":
            counts["strictly_below_verified"] += 1
        else:
            counts["undecided_verified"] += 1

        if rl_rel == "strictly_above":
            counts["strictly_above_reported"] += 1
        elif rl_rel == "equal":
            counts["equal_reported"] += 1
        elif rl_rel == "strictly_below":
            counts["strictly_below_reported"] += 1
        else:
            counts["undecided_reported"] += 1

        if vl_rel == "strictly_above" and rl_rel == "strictly_above":
            counts["strictly_above_both"] += 1

        if vu_rel == "strictly_below":
            counts["below_verified_upper"] += 1
        elif vu_rel in ("equal", "strictly_above"):
            counts["violates_verified_upper"] += 1

        rl_note = str((case.get("reported_lower_bound") or {}).get("note", ""))
        vl_ev = list((case.get("verified_lower_bound") or {}).get("evidence", []))
        rl_ev = list((case.get("reported_lower_bound") or {}).get("evidence", []))

        rows.append(
            {
                "n": n,
                "status_on_main": status,
                "claim": str(claim),
                "claim_float": float(claim),
                "verified_lower_raw": vl_raw,
                "verified_lower_rel": vl_rel,
                "gain_over_verified": vl_diff,
                "verified_lower_evidence": vl_ev,
                "reported_lower_raw": rl_raw,
                "reported_lower_rel": rl_rel,
                "gain_over_reported": rl_diff,
                "reported_lower_evidence": rl_ev,
                "reported_lower_note_prefix": rl_note[:120],
                "verified_upper_raw": vu_raw,
                "verified_upper_rel": vu_rel,
                "margin_below_upper": (-vu_diff) if vu_diff is not None else None,
            }
        )

    return {"summary": counts, "rows": rows}
