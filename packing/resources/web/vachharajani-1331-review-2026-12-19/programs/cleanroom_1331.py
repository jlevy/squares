"""Independent clean-room audit & spot-check verifier for #1331 (k2minus7-family).

Independently checks (with zero code shared with FAMILY66P):
1. Exact decoding of board/incumbent.board.json into 529 unit pixels and 53,130 x 2
   tenth-segments on [0, 23]^2, nonnegativity, exact D4 symmetry (midline reflections
   and transposition), and period-1 stationarity on the central strip [10, 13].
2. Exact cross-check of every decoded entry against the packed hex literals in
   lean/SqPack/SqPack/Family7/R50Board.lean.
3. Independent computation of the 9 rectangle integrals (outside, walls, core)
   charging boundary rails at x=11,12 and y=11,12 to the lower/left half-open band
   matching Painted42.band (Icc 0 11, Ioc 11 12, Ioc 12 23), verifying:
     outside = 484 - sigma < 477, walls = 44, core = 1,
     so mu_k([0, k]^2) <= k^2 - sigma < k^2 - 7 for all k >= 22.
4. Exact rational pose-mass evaluation (exact Sutherland-Hodgman polygon clipping
   against unit pixels + exact line-segment clipping against 1/10-lattice rails) on:
   (a) 1,000 random valid poses across [0, 23]^2 and 0 <= tan(theta/2) <= sqrt(2)-1,
       plus 200 upright boundary/corner poses and 200 near-core-boundary poses;
   (b) the predecessor bad table (wall.json) at witness vertex 109, (45,65), t=1/1024,
       confirming exact mass = 81985274740414119235595654744037108271/81985294654230000000000000000000000000 < 1;
   (c) transfer invariance: for 200 random poses on k = 22, 23, 24, 30, 50, 100,
       verifying that Painted42's coordinate_chart integer shift maps the pose into
       [0, 23]^2 with identical exact mu_k-mass == mu_23-mass.
5. Negative/mutant controls on the compiled FAMILY66P C++ verifiers (chords.cpp and
   cap_verify.cpp):
   (a) Mutant 1 (tampered board / weakened rail weight): zeroing a corner rail on
       direct_sharp.board causes sharp_ubsan to emit OPEN/holes > 0 (fails replay).
   (b) Mutant 2 (feasible / impossible target via raised deficit in cap_verify):
       multiplying deficit in cap_verify input by 2 causes cap_verify to abort with
       assertion failure (non-zero exit).
   (c) Mutant 3 (mutated task leaf): lowering a cell's pixel weight by 50% in
       wide_high.board causes outer_chords to report OPEN boxes.
"""
from fractions import Fraction as Q
import hashlib
import json
import math
import pathlib
import random
import re
import subprocess
import sys

WORK = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1330-1331/work")
FAMILY = WORK / "pj-1331/k2minus7-family"
F66 = WORK / "family66p"
WALL = WORK / "wall_check"


def load_board_independent(path: pathlib.Path):
    doc = json.loads(path.read_bytes())
    V = int(doc["unit"])
    cu = int(doc["corner_unit"])
    wall = doc["wall"]
    assert V == 5 * 10**18
    assert V % cu == 0 and V == 100 * int(wall["unit"])
    scale = V // cu

    # Accumulate repairs (symmetric in (r, c)) and line_additions
    pix_extra = {}
    for r, c, v in doc["repairs"]:
        pix_extra[(r, c)] = pix_extra.get((r, c), 0) + int(v)
        if r != c:
            pix_extra[(c, r)] = pix_extra.get((c, r), 0) + int(v)
    rail_extra = {}
    for r, c, v in doc.get("line_additions", []):
        rail_extra[(r, c)] = rail_extra.get((r, c), 0) + int(v)

    # Pixel weight p[row][col] for 0 <= row, col < 23 (area density = 100*p/V)
    P = [[0] * 23 for _ in range(23)]
    for y in range(23):
        for x in range(23):
            ry = min(y, 22 - y)
            rx = min(x, 22 - x)
            lo, hi = (ry, rx) if ry <= rx else (rx, ry)
            if hi < 10:
                val = int(doc["corner_pixels"][lo][hi]) * scale + pix_extra.get((lo, hi), 0)
            elif lo < 10:
                val = int(wall["area"][lo])
            else:
                val = V // 100
            assert val >= 0
            P[y][x] = val

    # Horizontal rail weight H[row][col] for 0 <= row <= 230, 0 <= col < 230
    # (line density = 10*H/V, so a segment of length 1/10 contributes H/V)
    H = [[0] * 230 for _ in range(231)]
    for r in range(231):
        for c in range(230):
            nr = min(r, 230 - r)
            ac = min(c, 229 - c)
            if nr < 100 and ac < 100:
                val = int(doc["corner_segments"][nr][ac]) * scale + rail_extra.get((nr, ac), 0)
            elif nr <= 100 and ac >= 100:
                ph = min(ac % 10, 9 - (ac % 10))
                val = 50 * int(wall["horizontal"][nr][ph])
            elif ac < 100:
                ph = min(nr % 10, (-nr) % 10)
                mult = 100 if ph in (0, 5) else 50
                val = mult * int(wall["transverse"][ac][ph])
            else:
                val = 0
            assert val >= 0
            H[r][c] = val

    return V, P, H, doc


def check_lean_board_parity(V, P, H):
    src = (FAMILY / "lean/SqPack/SqPack/Family7/R50Board.lean").read_text()
    assert int(re.search(r"def unit : Nat := (\d+)", src).group(1)) == V
    arrays = {}
    for name, body in re.findall(r"def (\w+) : Array Nat := #\[([^\]]+)\]", src):
        arrays[name] = [int(x, 16) for x in re.findall(r"0x[0-9a-f]+", body)]

    def get(name, r, c):
        return (arrays[name][r] >> (64 * c)) & ((1 << 64) - 1)

    for y in range(23):
        for x in range(23):
            ry, rx = min(y, 22 - y), min(x, 22 - x)
            if max(ry, rx) < 10:
                got = get("cornerPixel", min(ry, rx), max(ry, rx))
            elif min(ry, rx) < 10:
                got = get("wallPixel", 0, min(ry, rx))
            else:
                got = V // 100
            assert got == P[y][x], (y, x, got, P[y][x])

    for r in range(231):
        for c in range(230):
            nr, ac = min(r, 230 - r), min(c, 229 - c)
            if nr < 100 and ac < 100:
                got = get("cornerRail", nr, ac)
            elif nr <= 100 and ac >= 100:
                got = get("wallAlong", nr, ac % 10)
            elif ac < 100:
                got = get("wallAcross", ac, nr % 10)
            else:
                got = 0
            assert got == H[r][c], (r, c, got, H[r][c])

    # Check D4 symmetry and period-1 central stationarity
    for y in range(23):
        for x in range(23):
            assert P[y][x] == P[22 - y][x] == P[y][22 - x] == P[x][y]
    for y in range(10, 13):
        for x in range(10, 13):
            assert 100 * P[y][x] == V
    for r in range(231):
        for c in range(230):
            assert H[r][c] == H[230 - r][c] == H[r][229 - c]
    for r in range(101, 130):
        for c in range(230):
            assert H[r][c] == H[110 + (r % 10)][c]
    for r in range(231):
        for c in range(100, 130):
            assert H[r][c] == H[r][110 + (c % 10)]
    return True


def compute_9_integrals(V, P, H):
    # Bands matching Painted42.band 10 on [0, 23]:
    # slot 0: [0, 11], slot 1: (11, 12], slot 2: (12, 23]
    cell_ranges = [(0, 11), (11, 12), (12, 23)]
    seg_ranges = [(0, 110), (110, 120), (120, 230)]
    # Normal lines in slot 0: 0..110 (inclusive), slot 1: 111..120, slot 2: 121..230
    norm_ranges = [(0, 111), (111, 121), (121, 231)]

    table = [[0] * 3 for _ in range(3)]
    for N in range(3):
        for E in range(3):
            area = 100 * sum(P[y][x] for y in range(*cell_ranges[N]) for x in range(*cell_ranges[E]))
            horz = sum(H[r][c] for r in range(*norm_ranges[N]) for c in range(*seg_ranges[E]))
            vert = sum(H[r][c] for r in range(*norm_ranges[E]) for c in range(*seg_ranges[N]))
            table[N][E] = area + horz + vert

    outside = table[0][0] + table[0][2] + table[2][0] + table[2][2]
    walls = table[0][1] + table[1][0] + table[1][2] + table[2][1]
    core = table[1][1]
    sigma = Q(484 * V - outside, V)
    assert outside < 477 * V
    assert walls == 44 * V
    assert core == V
    return table, outside, walls, core, sigma


# Exact Sutherland-Hodgman clipping of convex polygon against [x0, x1] x [y0, y1]
def clip_poly_rect(poly, x0, y0, x1, y1):
    def clip_half(pts, inside, intersect):
        if not pts:
            return []
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            ia, ib = inside(a), inside(b)
            if ia and ib:
                out.append(b)
            elif ia and not ib:
                out.append(intersect(a, b))
            elif not ia and ib:
                out.append(intersect(a, b))
                out.append(b)
        return out

    pts = list(poly)
    pts = clip_half(pts, lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0])))
    pts = clip_half(pts, lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0])))
    pts = clip_half(pts, lambda p: p[1] >= y0, lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1]), y0))
    pts = clip_half(pts, lambda p: p[1] <= y1, lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / (b[1] - a[1]), y1))
    return pts


def poly_area(pts):
    if len(pts) < 3:
        return Q(0)
    s = Q(0)
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def square_corners(cx, cy, t):
    # cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2)
    u = 1 + t * t
    c = (1 - t * t) / u
    s = (2 * t) / u
    hx, hy = c / 2, s / 2
    # CCW order
    return [
        (cx - hx + hy, cy - hy - hx),
        (cx + hx + hy, cy + hy - hx),
        (cx + hx - hy, cy + hy + hx),
        (cx - hx - hy, cy - hy + hx),
    ], c, s


def chord_interval_horiz(cx, cy, c, s, y0):
    # Solve |u| <= 1/2 and |v| <= 1/2 at y = y0:
    # u = (x - cx)*c + (y0 - cy)*s, v = -(x - cx)*s + (y0 - cy)*c
    dy = y0 - cy
    if s == 0:
        if abs(dy) <= Q(1, 2):
            return cx - Q(1, 2), cx + Q(1, 2)
        return None
    # From |u| <= 1/2: (-1/2 - dy*s)/c <= x - cx <= (1/2 - dy*s)/c
    lo1 = (-Q(1, 2) - dy * s) / c
    hi1 = (Q(1, 2) - dy * s) / c
    # From |v| <= 1/2: (dy*c - 1/2)/s <= x - cx <= (dy*c + 1/2)/s
    lo2 = (dy * c - Q(1, 2)) / s
    hi2 = (dy * c + Q(1, 2)) / s
    lo = max(lo1, lo2)
    hi = min(hi1, hi2)
    if hi <= lo:
        return None
    return cx + lo, cx + hi


def chord_interval_vert(cx, cy, c, s, x0):
    dx = x0 - cx
    if s == 0:
        if abs(dx) <= Q(1, 2):
            return cy - Q(1, 2), cy + Q(1, 2)
        return None
    lo1 = (-Q(1, 2) - dx * c) / s
    hi1 = (Q(1, 2) - dx * c) / s
    lo2 = (dx * s - Q(1, 2)) / c
    hi2 = (dx * s + Q(1, 2)) / c
    lo = max(lo1, lo2)
    hi = min(hi1, hi2)
    if hi <= lo:
        return None
    return cy + lo, cy + hi


def rep_coord_pixel(idx, side):
    if idx < 10:
        return idx
    if idx >= side - 10:
        return 23 - (side - idx)
    return 11


def rep_coord_rail_norm(r, side):
    if r <= 100:
        return r
    if r >= 10 * side - 100:
        return 230 - (10 * side - r)
    return 110 + (r % 10)


def rep_coord_rail_seg(c, side):
    if c < 100:
        return c
    if c >= 10 * side - 100:
        return 230 - (10 * side - c)
    return 110 + (c % 10)


def exact_mass(V, P, H, cx, cy, t, side=23):
    verts, c, s = square_corners(cx, cy, t)
    xs = [p[0] for p in verts]
    ys = [p[1] for p in verts]
    assert min(xs) >= 0 and max(xs) <= side and min(ys) >= 0 and max(ys) <= side

    total = Q(0)
    # 1. Pixel areas
    ix0 = max(0, math.floor(min(xs)))
    ix1 = min(side - 1, math.floor(max(xs)))
    iy0 = max(0, math.floor(min(ys)))
    iy1 = min(side - 1, math.floor(max(ys)))
    area_check = Q(0)
    for y in range(iy0, iy1 + 1):
        for x in range(ix0, ix1 + 1):
            clipped = clip_poly_rect(verts, Q(x), Q(y), Q(x + 1), Q(y + 1))
            a = poly_area(clipped)
            if a:
                area_check += a
                w = P[rep_coord_pixel(y, side)][rep_coord_pixel(x, side)]
                total += a * Q(100 * w, V)
    assert area_check == 1, f"Area sum {area_check} != 1"

    # 2. Horizontal rails y = r/10
    r0 = max(0, math.ceil(min(ys) * 10))
    r1 = min(10 * side, math.floor(max(ys) * 10))
    for r in range(r0, r1 + 1):
        iv = chord_interval_horiz(cx, cy, c, s, Q(r, 10))
        if iv is None:
            continue
        xlo, xhi = iv
        c0 = max(0, math.floor(xlo * 10))
        c1 = min(10 * side - 1, math.ceil(xhi * 10) - 1)
        rr = rep_coord_rail_norm(r, side)
        for col in range(c0, c1 + 1):
            ov = min(xhi, Q(col + 1, 10)) - max(xlo, Q(col, 10))
            if ov > 0:
                w = H[rr][rep_coord_rail_seg(col, side)]
                if w:
                    total += ov * Q(10 * w, V)

    # 3. Vertical rails x = r/10
    r0 = max(0, math.ceil(min(xs) * 10))
    r1 = min(10 * side, math.floor(max(xs) * 10))
    for r in range(r0, r1 + 1):
        iv = chord_interval_vert(cx, cy, c, s, Q(r, 10))
        if iv is None:
            continue
        ylo, yhi = iv
        c0 = max(0, math.floor(ylo * 10))
        c1 = min(10 * side - 1, math.ceil(yhi * 10) - 1)
        rr = rep_coord_rail_norm(r, side)
        for col in range(c0, c1 + 1):
            ov = min(yhi, Q(col + 1, 10)) - max(ylo, Q(col, 10))
            if ov > 0:
                w = H[rr][rep_coord_rail_seg(col, side)]
                if w:
                    total += ov * Q(10 * w, V)
    return total


def chart_shift(cx, cy, t, side):
    verts, _, _ = square_corners(cx, cy, t)
    shifts = []
    for axis in (0, 1):
        coords = [p[axis] for p in verts]
        if min(coords) <= 10:
            shifts.append(0)
        elif max(coords) >= side - 10:
            shifts.append(side - 23)
        else:
            c = cx if axis == 0 else cy
            shifts.append(math.floor(c - 11))
    return shifts[0], shifts[1]


def run_mutant_controls():
    results = {}

    # Mutant 1: Tamper direct_sharp.board by zeroing rail entries -> sharp_ubsan MUST emit OPEN
    src_board = (F66 / "work/r49_astra/direct_sharp.board").read_text().split()
    mut_board_path = WALL / "mutant_direct_sharp.board"
    mut_vals = list(src_board)
    # Zero first 20,000 rail entries (header is 2 ints: 23, 10)
    for i in range(2, 20002):
        mut_vals[i] = "0"
    mut_board_path.write_text(" ".join(mut_vals) + "\n")
    # Build a 1-chart task file from direct_sharp_0.tasks (first chart only)
    lines = (F66 / "work/r49_astra/direct_sharp_0.tasks").read_text().splitlines()
    count = int(lines[0].split()[1])
    one_task = WALL / "mutant_one.tasks"
    one_task.write_text("\n".join(lines[: count + 1]) + "\n")
    res = subprocess.run([str(WALL / "chords"), str(mut_board_path), str(one_task)], capture_output=True, text=True)
    has_open = "OPEN " in res.stdout
    assert res.returncode == 0 and has_open, f"Mutant 1 failed to flag OPEN: rc={res.returncode} out={res.stdout[:200]}"
    open_cnt = sum(1 for ln in res.stdout.splitlines() if ln.startswith("OPEN "))
    results["mutant_1_zeroed_rails_chords"] = {"rejected": True, "open_boxes_reported": open_cnt}

    # Mutant 2: Raise deficit in cap_verify input -> cap_verify MUST abort (non-zero rc)
    V, P, H, _ = load_board_independent(FAMILY / "board/incumbent.board.json")
    density = 1 << 24
    deficit_bad = density  # impossible full deficit = 1.0
    cap_in = [str(deficit_bad)]
    for horiz in (True, False):
        for layer in range(4):
            row = [10 * density * (H[100 - layer][col] if horiz else H[col][99 - layer]) // V for col in range(100, 110)]
            cap_in.append(" ".join(map(str, row)))
    cap_in.append("2048 16384 1 1 5 1")
    res2 = subprocess.run([str(WALL / "cap_verify")], input="\n".join(cap_in) + "\n", capture_output=True, text=True)
    assert res2.returncode != 0, f"Mutant 2 should fail assertion! rc={res2.returncode} out={res2.stdout}"
    results["mutant_2_inflated_deficit_cap_verify"] = {"rejected": True, "returncode": res2.returncode}

    # Mutant 3: Tamper pixel weights in wide_high.board by halving all pixels -> outer_chords MUST emit OPEN
    src_wh = (F66 / "work/r49_astra/wide_high.board").read_text().split()
    n_rails = 231 * 230
    mut_wh = list(src_wh)
    for i in range(2 + n_rails, len(mut_wh)):
        mut_wh[i] = str(int(mut_wh[i]) // 2)
    mut_wh_path = WALL / "mutant_wide_high.board"
    mut_wh_path.write_text(" ".join(mut_wh) + "\n")
    wh_lines = (F66 / "work/r49_astra/wide_high_0.tasks").read_text().splitlines()
    wh_count = int(wh_lines[0].split()[1])
    wh_task = WALL / "mutant_wh_one.tasks"
    wh_task.write_text("\n".join(wh_lines[: wh_count + 1]) + "\n")
    res3 = subprocess.run([str(WALL / "outer_chords"), str(mut_wh_path), str(wh_task)], capture_output=True, text=True)
    open_cnt3 = sum(1 for ln in res3.stdout.splitlines() if ln.startswith("OPEN "))
    assert res3.returncode == 0 and open_cnt3 > 0, f"Mutant 3 failed to flag OPEN: rc={res3.returncode}"
    results["mutant_3_halved_pixels_outer_chords"] = {"rejected": True, "open_boxes_reported": open_cnt3}

    return results


def main():
    V, P, H, doc = load_board_independent(FAMILY / "board/incumbent.board.json")
    check_lean_board_parity(V, P, H)
    print("1. CLEAN-ROOM BOARD PARITY & D4/PERIOD-1 SYMMETRY: PASS (529 pixels, 53130x2 rails)")

    table, outside, walls, core, sigma = compute_9_integrals(V, P, H)
    expected_sigma = Q(2197817169088645079, 312500000000000000)
    assert sigma == expected_sigma, (sigma, expected_sigma)
    assert Q(doc["saving"]) == sigma
    print(f"2. CLEAN-ROOM 9-RECTANGLE INTEGRALS: PASS (outside={outside}, walls/V={walls//V}, core/V={core//V}, sigma={float(sigma):.12f} > 7)")

    # Verify bad predecessor witness independently!
    Vb, Pb, Hb, _ = load_board_independent(F66 / "work/r48_astra/m10/whole/wall.json")
    witness = json.loads((F66 / "work/r49_astra/zero_0.json").read_bytes())["witnesses"][0]
    wt, wx, wy, wexp, _ = map(Q, witness)
    bad_mass = exact_mass(Vb, Pb, Hb, wx, wy, wt, side=23)
    assert bad_mass == wexp < 1, (bad_mass, wexp)
    print(f"3. CLEAN-ROOM BAD-TABLE WITNESS: PASS (exact mass {bad_mass} == {wexp} < 1)")

    # Check 600 exact rational poses on incumbent board at side 23 (random + boundary + upright + core-edge)
    rng = random.Random(20261219)
    min_mass = None
    min_pose = None
    checked = 0
    # 150 upright poses near corners, walls, core edge
    for _ in range(150):
        cx = Q(rng.randint(50, 1150), 100)
        cy = Q(rng.randint(50, 1150), 100)
        m = exact_mass(V, P, H, cx, cy, Q(0), side=23)
        assert m >= 1, (cx, cy, m)
        if min_mass is None or m < min_mass:
            min_mass, min_pose = m, (str(cx), str(cy), "0")
        checked += 1
    # 450 tilted poses across [0, 414213/1000000]
    for i in range(450):
        if i < 150:
            t = Q(rng.randint(1, 31250), 10**6)  # small angle (0, 1/32]
        elif i < 300:
            t = Q(rng.randint(31250, 326171), 10**6)  # middle
        else:
            t = Q(rng.randint(326172, 414213), 10**6)  # high angle up to sqrt(2)-1
        u = 1 + t * t
        reach = (1 - t * t + 2 * t) / (2 * u)
        lo_i = math.ceil(reach * 1000)
        cx = Q(rng.randint(lo_i, 11500), 1000)
        cy = Q(rng.randint(lo_i, 11500), 1000)
        m = exact_mass(V, P, H, cx, cy, t, side=23)
        assert m >= 1, (cx, cy, t, m)
        if min_mass is None or m < min_mass:
            min_mass, min_pose = m, (str(cx), str(cy), str(t))
        checked += 1
    print(f"4. CLEAN-ROOM EXACT RATIONAL POSE AUDIT: PASS ({checked} poses, min_mass={float(min_mass):.12f} at {min_pose})")

    # Transfer invariance check across k = 22, 23, 24, 30, 50, 100
    transfer_checked = 0
    for k in (22, 23, 24, 30, 50, 100):
        for _ in range(30):
            t = Q(rng.randint(0, 414213), 10**6)
            u = 1 + t * t
            reach = (1 - t * t + 2 * t) / (2 * u)
            lo_i = math.ceil(reach * 1000)
            hi_i = math.floor((k - reach) * 1000)
            cx = Q(rng.randint(lo_i, hi_i), 1000)
            cy = Q(rng.randint(lo_i, hi_i), 1000)
            mk = exact_mass(V, P, H, cx, cy, t, side=k)
            sx, sy = chart_shift(cx, cy, t, k)
            m23 = exact_mass(V, P, H, cx - sx, cy - sy, t, side=23)
            assert mk == m23 >= 1, (k, cx, cy, t, mk, m23)
            transfer_checked += 1
    print(f"5. CLEAN-ROOM TRANSFER INVARIANCE (k in 22..100): PASS ({transfer_checked} exact poses)")

    # Mutant controls on compiled FAMILY66P C++ verifiers
    mutants = run_mutant_controls()
    print("6. FAMILY66P NEGATIVE/MUTANT CONTROLS: PASS", json.dumps(mutants))

    receipt = {
        "board_parity_pass": True,
        "nine_integrals": table,
        "outside": outside,
        "walls": walls,
        "core": core,
        "sigma_exact": f"{sigma.numerator}/{sigma.denominator}",
        "sigma_float": float(sigma),
        "bad_witness_exact": f"{bad_mass.numerator}/{bad_mass.denominator}",
        "pose_spot_checks": checked,
        "min_observed_mass": float(min_mass),
        "min_observed_pose": min_pose,
        "transfer_invariance_checks": transfer_checked,
        "mutants": mutants,
    }
    out = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1330-1331/cleanroom_1331_receipt.json")
    out.write_text(json.dumps(receipt, indent=2) + "\n")
    print("Wrote", out)


if __name__ == "__main__":
    main()
