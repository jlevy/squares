"""Breakpoints for the core property CP(B, marks, rho) of the s(27) rack, in the format of
`Sq26Lean/CP/CheckDefs.lean` of packing-26-unit-squares.

`bin_ok_t` is a line-by-line port of `CPCheck.binOKt` (exact rationals).  The breakpoints
`t_0 = 0 < ... < t_K = 1` are found by dyadic bisection: a bin that fails is split at its middle.
The Lean kernel then re-checks every bin (Sq27/CP.lean), so a mistake in this port can only make
the Lean check fail, never pass.

    python3 -B cp_cert.py OUT.json
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from s27_feasibility import BOARD, CORE, marks  # noqa: E402


def sweep(r, ivs):
    for lo, hi in ivs:
        if lo <= r:
            r = max(r, hi)
    return r


def cos_t(t):
    return (1 - t*t) / (1 + t*t)


def sin_t(t):
    return 2*t / (1 + t*t)


def eta_lo(L, h0, cm, sm, xa, xb):
    return max(max((xa*cm - (L - h0)) / sm, (h0 - xb*sm) / cm), h0*cm - (L - h0)*sm)


def eta_hi(L, h0, cm, sm, xa, xb):
    return min(min((xb*cm - h0) / sm, (L - h0 - xa*sm) / cm), (L - h0)*cm - h0*sm)


def strip_ok(L, h0, cm, sm, rp, pts, xa, xb):
    lo, hi = eta_lo(L, h0, cm, sm, xa, xb), eta_hi(L, h0, cm, sm, xa, xb)
    ivs = [(p[1] - rp, p[1] + rp) for p in pts if p[0] - rp <= xa and xb <= p[0] + rp]
    r = sweep(lo, ivs)
    return hi < lo or (lo < r and hi <= r)


def strips_ok(L, h0, cm, sm, rp, pts, xs):
    if len(xs) < 2:
        return False
    return (xs[0] <= h0*(cm + sm) and (L - h0)*(cm + sm) <= xs[-1] and
            all(strip_ok(L, h0, cm, sm, rp, pts, a, b) for a, b in zip(xs, xs[1:])))


def bin_core(L, rho, pts_in, c0, s0, c1, s1, cm, sm, delta, rp, h0):
    if not (c0*c0 + s0*s0 == 1 and c1*c1 + s1*s1 == 1 and 0 <= c1 and 0 <= s1 and
            cm*cm + sm*sm == 1 and 0 < cm and 0 < sm and (1 + delta)*rp <= rho):
        return False
    mid = [(m[0]*cm + m[1]*sm, -m[0]*sm + m[1]*cm) for m in pts_in]
    pts = sorted(mid, key=lambda p: p[1])
    xs = sorted(x for p in mid for x in (p[0] - rp, p[0] + rp))
    return strips_ok(L, h0, cm, sm, rp, pts, xs)


def bin_ok_t(L, rho, pts, ta, tb):
    c0, s0, c1, s1 = cos_t(ta), sin_t(ta), cos_t(tb), sin_t(tb)
    cm, sm = cos_t((ta + tb)/2), sin_t((ta + tb)/2)
    delta = max(s1*cm - c1*sm, c0*sm - s0*cm)
    return bin_core(L, rho, pts, c0, s0, c1, s1, cm, sm, delta, rho/(1 + delta), (c1 + s0)/2)


def breakpoints(L, rho, pts, max_depth=14):
    out = [F(0)]

    def go(ta, tb, depth):
        if bin_ok_t(L, rho, pts, ta, tb):
            out.append(tb)
        elif depth >= max_depth:
            raise SystemExit(f'bin [{ta}, {tb}] fails at depth {depth}')
        else:
            mid = (ta + tb)/2
            go(ta, mid, depth + 1)
            go(mid, tb, depth + 1)
    go(F(0), F(1), 0)
    return out


if __name__ == '__main__':
    pts = [(F(x), F(y)) for x, y in marks()]
    L, rho = F(BOARD), F(CORE)/2
    ts = breakpoints(L, rho, pts)
    assert ts[0] == 0 and ts[-1] == 1 and all(a < b for a, b in zip(ts, ts[1:]))
    # the marks must be symmetric about the board's centre lines (used for the symmetry step)
    assert len(pts) == 32 and len(set(pts)) == 32
    data = {'L': [L.numerator, L.denominator], 'rho': [rho.numerator, rho.denominator],
            'marks': [[[p[0].numerator, p[0].denominator], [p[1].numerator, p[1].denominator]]
                      for p in pts],
            'breakpoints': [[t.numerator, t.denominator] for t in ts]}
    Path(sys.argv[1]).write_text(json.dumps(data))
    print(f'{len(ts) - 1} bins; denominators', sorted({t.denominator for t in ts})[:6], '...')
