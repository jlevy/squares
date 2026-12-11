"""Lane r1185, written AFTER the checker freeze and after the source's programs were read.

    python3 -I r1185_post.py FIELD.json SLIT_CERTIFICATE.json --out OUT.json [--samples 200]

Three things, none of which is part of the frozen decision:

1. Field identity. The source's slit step builds its final density in the order its
   program states (cut each listed row at the seams, move the pieces, scale, and only then
   take the eight images on the larger board). This lane's decision took the eight images
   first and cut afterwards. The two are compared exactly, rectangle by rectangle, so the
   measure this lane decided is the measure the source's last step is about. The
   certificate's scale and side are compared with the lane's kappa and T2.

2. Control K2b. The cover rule the source states for its lists of tangent intervals
   (interval (k, j) spans [83(2j-1)/(400k), 83(2j+1)/(400k)]; sorted, each must start at or
   below the running right end, which starts at 0; the final right end r must satisfy
   r^2 + 2r >= 1) is re-implemented here from that statement and applied to the lists in
   the certificate, unmodified and with one interval removed (first, an interior one, the
   last), each list. This says the rule notices a hole. It does not re-run the source's
   kernel on any interval.

3. An exact sample. Unit squares at random rational poses (a third astride a strip, a
   third touching a wall, a third anywhere) with their exact captures under the decided
   measure, in rational arithmetic with no use of the lane's floating-point kernel.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1185_common as rc  # noqa: E402
import r1185_decide as rd  # noqa: E402

Key = tuple[F, F, F, F]


def source_order(field: rc.Field, side2: F, sigma: F, scale: F) -> dict[Key, F]:
    """Cut the listed rows, move, scale; then the eight images on the board of side side2."""
    side1 = field.side
    cuts = [sigma, side1 - sigma]
    step = (side2 - side1) / len(cuts)
    zones = [(a, b, i * step) for i, (a, b) in enumerate(zip([F(0), *cuts], [*cuts, side1], strict=True))]

    def cut1(a: F, b: F) -> list[tuple[F, F]]:
        return [(max(a, lo) + d, min(b, hi) + d) for lo, hi, d in zones if max(lo, a) < min(hi, b)]

    merged: dict[Key, F] = {}
    for x0, y0, x1, y1, mass in field.rows:
        dens = scale * mass / ((x1 - x0) * (y1 - y0)) / 8
        for a0, a1 in cut1(x0, x1):
            for b0, b1 in cut1(y0, y1):
                for p0, q0, p1, q1 in ((a0, b0, a1, b1), (b0, a0, b1, a1)):
                    for u0, u1 in ((p0, p1), (side2 - p1, side2 - p0)):
                        for v0, v1 in ((q0, q1), (side2 - q1, side2 - q0)):
                            key = (u0, v0, u1, v1)
                            merged[key] = merged.get(key, F(0)) + dens
    return merged


def cover_refusal(pairs: list[tuple[int, int]]) -> str | None:
    """None when the list passes the stated cover rule, else the reason it is refused."""
    if not pairs or len(pairs) != len(set(pairs)):
        return "empty or repeated"
    spans = []
    for k, j in pairs:
        lo = F(83 * (2 * j - 1), 400 * k)
        if not (k > 0 and 0 <= j <= k and (lo < 0 or lo * lo + 2 * lo < 1)):
            return f"interval ({k}, {j}) is not a supported one"
        spans.append((lo, F(83 * (2 * j + 1), 400 * k)))
    right = F(0)
    for a, b in sorted(spans):
        if a > right:
            return f"gap between {float(right):.9f} and {float(a):.9f}"
        right = max(right, b)
    if right * right + 2 * right < 1:
        return f"stops at {float(right):.9f}, below sqrt 2 - 1"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("field")
    ap.add_argument("certificate")
    ap.add_argument("--total-below", default="1/1000000000")
    ap.add_argument("--samples", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1185)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    field = rc.load_field(args.field)
    cert = json.loads(Path(args.certificate).read_text())
    spec = cert["spec"]
    n = field.n
    sigma, side2, scale = F(spec["seam"]), F(spec["side"]), F(spec["scale"])
    width = (side2 - field.side) / 2
    total = n - F(args.total_below)
    mu, kappa = rd.build_mu(field, sigma, width, total, F(1), F(0))
    out: dict[str, object] = {"program": "r1185_post.py", "written": "after the checker freeze and after the source's programs were read", "n": n, "field_sha256": field.raw_sha256, "certificate_sha256": rc.sha256_file(args.certificate)}

    mine: dict[Key, F] = {}
    for x0, y0, x1, y1, dens in mu.rects:
        mine[(x0, y0, x1, y1)] = mine.get((x0, y0, x1, y1), F(0)) + dens
    theirs = source_order(field, side2, sigma, scale)
    identity = {
        "certificate_n_is_field_n": int(cert["n"]) == n == int(spec["n"]),
        "certificate_side_is_spec_side": F(cert["side"]) == side2,
        "side_is_T1_plus_2w": mu.side == side2,
        "scale_is_kappa": scale == kappa,
        "scale_at_least_1": scale >= 1,
        "scaled_total_below_n": scale * field.declared_total < n,
        "scaled_total_is_n_minus_1e-9": scale * field.declared_total == total,
        "rectangles_this_lane": len(mine),
        "rectangles_source_order": len(theirs),
        "same_rectangles_same_densities": mine == theirs,
    }
    identity["ok"] = all(v is True for v in identity.values() if isinstance(v, bool))
    out["field_identity"] = identity
    print("identity", identity["ok"], len(mine), len(theirs), flush=True)

    k2b: dict[str, object] = {}
    all_ok = True
    for label, raw in cert["intervals"].items():
        pairs = sorted((int(k), int(j)) for k, j in raw)
        order = sorted(pairs, key=lambda p: F(83 * (2 * p[1] - 1), 400 * p[0]))
        row: dict[str, object] = {"intervals": len(pairs), "by_k": {str(k): sum(1 for p in pairs if p[0] == k) for k in sorted({p[0] for p in pairs})}, "unmodified_refusal": cover_refusal(pairs)}
        removed = {}
        for name, victim in (("first", order[0]), ("interior", order[len(order) // 2]), ("last", order[-1])):
            removed[name] = {"interval": list(victim), "refusal": cover_refusal([p for p in pairs if p != victim])}
        row["one_removed"] = removed
        row["pass"] = row["unmodified_refusal"] is None and all(v["refusal"] is not None for v in removed.values())
        all_ok = all_ok and bool(row["pass"])
        k2b[label] = row
        print("K2b", label, row["pass"], row["by_k"], {k: v["refusal"] for k, v in removed.items()}, flush=True)
    out["K2b"] = {"kind": "must-refuse", "lists": k2b, "pass": all_ok}

    rng = random.Random(args.seed)
    strips = rc.slit_strips(field.side, sigma, width)
    fold = F(41421356, 10**8)
    rows = []
    least: tuple[F, dict[str, object]] | None = None
    below = 0
    for q in range(args.samples):
        t = F(rng.randrange(0, 10**6 + 1), 10**6) * fold
        r = rc.rho(t)
        lo, hi = r, mu.side - r
        kind = ("strip", "wall", "anywhere")[q % 3]

        def anywhere() -> F:
            return lo + (hi - lo) * F(rng.randrange(0, 10**6 + 1), 10**6)

        x, y = anywhere(), anywhere()
        if kind == "strip":
            a, b = strips[rng.randrange(len(strips))]
            x = min(hi, max(lo, (a + b) / 2 + (2 * F(rng.randrange(0, 10**6 + 1), 10**6) - 1) * r))
        elif kind == "wall":
            x = hi if rng.random() < 0.5 else lo
        if rng.random() < 0.5:
            x, y = y, x
        if not rc.inside_board(F(1), t, x, y, F(0), mu.side):
            raise SystemExit("a sampled square is not inside the board")
        value = rc.capture(mu.rects, F(1), t, x, y)
        below += value < 1
        row = {"kind": kind, "tangent": rc.tok(t), "centre": [rc.tok(x), rc.tok(y)], "capture": float(value)}
        rows.append(row)
        if least is None or value < least[0]:
            least = (value, row)
    out["exact_sample"] = {"seed": args.seed, "squares": len(rows), "below_1": below, "least": None if least is None else least[1], "least_by_kind": {k: min(r["capture"] for r in rows if r["kind"] == k) for k in ("strip", "wall", "anywhere") if any(r["kind"] == k for r in rows)}, "pass": below == 0}
    print("sample", len(rows), below, None if least is None else float(least[0]), flush=True)
    rc.dump(out, args.out)
    ok = identity["ok"] and all_ok and below == 0
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
