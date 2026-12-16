// r1309_nine_check.cpp: clean-room decision of the side-nine charge certificate of issue 1309.
//
// Written from the prose of papers/six-deletions-from-a-square-grid.tex (section 7) and the
// README of verification/external/six-deletions at the pinned commit, before any program of
// the source was opened.  C++17, 64-bit and 128-bit integers only, no floating point.
//
// Claim decided: every closed unit square contained in [0,9]^2 is paid at least T by the
// charge system (line masses of nine/lines.txt with their transpose, and the eight images
// of every selector of nine/selectors.txt), and 75*T exceeds the total cost.
//
// This program builds its own box cover.  It reads no cover from the source.
//
//   usage: r1309_nine_check DIR PART NPARTS [--T n] [--scale-lines num den] [--cell cx cy]
//                           [--max-nodes n] [--dump FILE EVERY] [--kt num den] [--skip-budget]
//
// --skip-budget exists for the self-test on synthetic uniform lines, whose cost exceeds any budget.
// DIR holds lines.txt and selectors.txt.  Root cells with index (80*cx + cy) % NPARTS == PART
// are decided.  Exit status 0 only when the budget holds and no box is left undecided.

#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <utility>
#include <vector>

typedef long long i64;
typedef __int128 i128;

static const i64 G = 1000000000LL;      // mass units per unit of mass, and the data's length scale
static const i64 ONE = G * 65536;       // coordinate units per unit length
static const i64 D = 1LL << 24;         // slope denominator: a slope is j / D
static const i64 MESH = ONE / 20;       // the twentieth grid
static const int NROW = 181, NCOL = 180;
static const int ZN[7] = {-20, -7, -2, 0, 2, 7, 20};  // selector knots, times 20
static const i64 BIG = 1LL << 60;
static const i64 RMAX = 46341LL * (ONE / 65536) + 1;  // above sqrt(2)/2 in coordinate units

static i128 fdiv(i128 a, i128 b) {  // floor of a / b for b > 0
    i128 q = a / b;
    if (a % b != 0 && a < 0) --q;
    return q;
}
static i128 cdiv(i128 a, i128 b) { return -fdiv(-a, b); }

static i64 isqrt_floor(i64 n) {  // Newton from above, integers only; n < 2^50
    if (n < 2) return n;
    i64 x = 1LL << 26;
    for (;;) {
        i64 y = (x + n / x) / 2;
        if (y >= x) break;
        x = y;
    }
    while (x * x > n) --x;
    while ((x + 1) * (x + 1) <= n) ++x;
    return x;
}
static i64 isqrt_ceil(i64 n) {
    i64 r = isqrt_floor(n);
    return r * r == n ? r : r + 1;
}

// Quantities of one slope j / D, each rounded the safe way.
struct Slope {
    i64 j;
    i64 sHalf;    // floor of ONE * sqrt(1 + t^2) / 2
    i64 phiHalf;  // floor of ONE * t / (2 (1 + sqrt(1 + t^2)))
    i64 rLo;      // floor of ONE * (1 + t) / (2 sqrt(1 + t^2)), the half-span of the tile
    i64 fs, cs;   // floor and ceiling of D * sqrt(1 + t^2)
};
static Slope slope(i64 j) {
    Slope s;
    s.j = j;
    s.fs = isqrt_floor(D * D + j * j);
    s.cs = isqrt_ceil(D * D + j * j);
    s.sHalf = (i64)fdiv((i128)ONE * s.fs, 2 * D);
    s.phiHalf = (i64)fdiv((i128)ONE * j, 2 * (D + s.cs));
    s.rLo = (i64)fdiv((i128)ONE * (D + j), 2 * (i128)s.cs);
    return s;
}

struct Layer {
    i64 l, r, d;  // coordinate ends and mass per twentieth
};
struct Sel {
    i64 w;
    i64 A[7], B[7];      // q(1, z) and q(-z, 1) at the seven knots, coordinate units
    i64 A20[7], B20[7];  // the same times 20
};

static std::vector<Layer> layers[NROW];
static std::vector<Sel> sels;
static i64 rowmass[NROW][NCOL];

static void decompose(int row, int lo, int hi, i64 base) {
    if (lo >= hi) return;
    i64 m = rowmass[row][lo];
    for (int j = lo; j < hi; ++j) m = std::min(m, rowmass[row][j]);
    if (m > base) layers[row].push_back({lo * MESH, hi * MESH, m - base});
    int start = lo;
    for (int j = lo; j <= hi; ++j) {
        if (j == hi || rowmass[row][j] == m) {
            decompose(row, start, j, m);
            start = j + 1;
        }
    }
}

struct End {
    i64 a, b;  // an affine function of the slope, by its values at the two slope ends
};
struct Box {
    End xl, xh, yl, yh;
    i64 ja, jb;
};

struct Stats {
    long long nodes = 0, leaves = 0, empties = 0, undecided = 0, maxdepth = 0, selleaves = 0;
    i64 minslack = -1;
};
static Stats st;
static i64 T = 997400000;
static int MAXDEPTH = 80;
static long long MAXNODES = -1;
static i64 KT_NUM = 1, KT_DEN = 1;
static FILE *dumpf = nullptr;
static long long dumpEvery = 0;

struct Cut {
    i64 Pa, Pb, Qa, Qb;  // lower bounds of U(h - c) and U(c - h) at the two slope ends
    bool ok;
};

// Affine lower bound of N(t) / t on the slope interval, N affine with end values Na, Nb.
static bool recip(i128 Na, i128 Nb, i64 ja, i64 jb, i128 &La, i128 &Lb) {
    i128 X = Na * jb - Nb * ja;  // the sign of N at slope zero
    if (X >= 0) {                // convex: a tangent, at the midpoint or at the upper end
        if (ja == 0) {
            La = fdiv((Na + Nb) * D, jb);
            Lb = fdiv(Nb * D, jb);
        } else {
            i128 sj = ja + jb;
            La = fdiv(((Na + Nb) * sj + 2 * X) * D, sj * sj);
            Lb = fdiv(((Na + Nb) * sj - 2 * X) * D, sj * sj);
        }
        return true;
    }
    if (ja == 0) return false;  // unbounded below at slope zero: the line is not used
    La = fdiv(Na * D, ja);      // concave: the secant
    Lb = fdiv(Nb * D, jb);
    return true;
}

static Cut cut(i64 h, End c, const Slope &sa, const Slope &sb) {
    Cut k;
    k.ok = false;
    i128 dj = sb.j - sa.j;
    i128 quad = (i128)ONE * dj * dj, lin = (i128)4 * D * (c.b - c.a) * dj, den = (i128)16 * D * D;
    i128 pen1 = std::max<i128>(0, cdiv(quad + lin, den));
    i128 pen3 = std::max<i128>(0, cdiv(quad - lin, den));
    i128 l1a = sa.sHalf + fdiv((i128)(c.a - h) * sa.j, D) - pen1;
    i128 l1b = sb.sHalf + fdiv((i128)(c.b - h) * sb.j, D) - pen1;
    i128 l3a = sa.sHalf + fdiv((i128)(h - c.a) * sa.j, D) - pen3;
    i128 l3b = sb.sHalf + fdiv((i128)(h - c.b) * sb.j, D) - pen3;
    i128 l2a, l2b, l4a, l4b;
    if (!recip((i128)ONE / 2 + h - c.a, (i128)ONE / 2 + h - c.b, sa.j, sb.j, l2a, l2b)) return k;
    if (!recip((i128)ONE / 2 - h + c.a, (i128)ONE / 2 - h + c.b, sa.j, sb.j, l4a, l4b)) return k;
    l2a += sa.phiHalf;
    l2b += sb.phiHalf;
    l4a += sa.phiHalf;
    l4b += sb.phiHalf;
    i128 pa = std::min(l1a, l2a), pb = std::min(l1b, l2b), qa = std::min(l3a, l4a), qb = std::min(l3b, l4b);
    if (pa < -BIG || pb < -BIG || qa < -BIG || qb < -BIG) return k;
    k.Pa = (i64)std::min<i128>(pa, BIG);
    k.Pb = (i64)std::min<i128>(pb, BIG);
    k.Qa = (i64)std::min<i128>(qa, BIG);
    k.Qb = (i64)std::min<i128>(qb, BIG);
    k.ok = true;
    return k;
}

// Lower bound of the line payment on the box, as min over the eight vertices of sum d * W.
static i128 lineBound(const Box &b, i64 x0, i64 x1, i64 y0, i64 y1, const Slope &sa, const Slope &sb) {
    i128 S[8];
    for (int v = 0; v < 8; ++v) S[v] = 0;
    std::vector<std::array<i128, 8>> mixed;
    for (int orient = 0; orient < 2; ++orient) {
        // orient 0: horizontal lines, normal coordinate y, tangential x.  orient 1: the transpose.
        End nl = orient == 0 ? b.yl : b.xl, nh = orient == 0 ? b.yh : b.xh;
        End tl = orient == 0 ? b.xl : b.yl, th = orient == 0 ? b.xh : b.yh;
        i64 n0 = orient == 0 ? y0 : x0, n1 = orient == 0 ? y1 : x1;
        i64 t0 = orient == 0 ? x0 : y0, t1 = orient == 0 ? x1 : y1;
        i64 ilo = std::max<i64>(0, (i64)cdiv(n0 - RMAX, MESH)), ihi = std::min<i64>(NROW - 1, (i64)fdiv(n1 + RMAX, MESH));
        for (i64 i = ilo; i <= ihi; ++i) {
            if (layers[i].empty()) continue;
            i64 h = i * MESH;
            Cut c[2] = {cut(h, nl, sa, sb), cut(h, nh, sa, sb)};
            if (!c[0].ok || !c[1].ok) continue;
            // chord ends at the eight vertices: vertex = 4 * x corner + 2 * y corner + slope end
            i64 lo[8], hi[8];
            for (int tc = 0; tc < 2; ++tc)
                for (int nc = 0; nc < 2; ++nc)
                    for (int e = 0; e < 2; ++e) {
                        i64 tv = e == 0 ? (tc == 0 ? tl.a : th.a) : (tc == 0 ? tl.b : th.b);
                        i64 P = e == 0 ? c[nc].Pa : c[nc].Pb, Q = e == 0 ? c[nc].Qa : c[nc].Qb;
                        int v = orient == 0 ? 4 * tc + 2 * nc + e : 4 * nc + 2 * tc + e;
                        if (orient == 0) {  // chord [x - U(-d), x + U(d)]
                            hi[v] = tv + P;
                            lo[v] = tv - Q;
                        } else {  // chord [y - U(d), y + U(-d)]
                            hi[v] = tv + Q;
                            lo[v] = tv - P;
                        }
                    }
            for (const Layer &ly : layers[i]) {
                if (ly.r <= t0 - RMAX || ly.l >= t1 + RMAX) continue;
                std::array<i128, 8> w;
                bool anyneg = false, anypos = false;
                for (int v = 0; v < 8; ++v) {
                    i64 ov = std::min(ly.r, hi[v]) - std::max(ly.l, lo[v]);
                    if (ov < 0) anyneg = true;
                    if (ov > 0) anypos = true;
                    w[v] = (i128)ov * ly.d;
                }
                if (!anypos) continue;
                if (!anyneg) {
                    for (int v = 0; v < 8; ++v) S[v] += w[v];
                } else {
                    mixed.push_back(w);
                }
            }
        }
    }
    // Terms negative at some vertex: keep one only when it raises the least of the eight sums.
    for (int pass = 0; pass < 2; ++pass) {
        std::vector<std::array<i128, 8>> rest;
        for (const auto &w : mixed) {
            i128 cur = S[0], nxt = S[0] + w[0];
            for (int v = 1; v < 8; ++v) {
                cur = std::min(cur, S[v]);
                nxt = std::min(nxt, S[v] + w[v]);
            }
            if (nxt > cur) {
                for (int v = 0; v < 8; ++v) S[v] += w[v];
            } else {
                rest.push_back(w);
            }
        }
        mixed.swap(rest);
    }
    i128 m = S[0];
    for (int v = 1; v < 8; ++v) m = std::min(m, S[v]);
    return m;
}

// Selector test on the box: 1 pays every pose of the box, -1 pays none, 0 undecided.
struct KnotBox {
    i64 aMin[7], aMax[7], bMin[7], bMax[7];  // 20 * projected centre, extrema over the box
    i64 rLo[7], rHi[7];                      // 20 * radius: least and an upper bound of the greatest
};
static int selTest(const Sel &s, const KnotBox &kb, i64 x0, i64 x1, i64 y0, i64 y1, const Slope &sa, const Slope &sb) {
    bool pass = true;
    for (int k = 0; k < 7; ++k) {
        if (s.A20[k] > kb.aMax[k] + kb.rHi[k] || s.A20[k] < kb.aMin[k] - kb.rHi[k]) return -1;
        if (s.B20[k] > kb.bMax[k] + kb.rHi[k] || s.B20[k] < kb.bMin[k] - kb.rHi[k]) return -1;
        if (s.A20[k] - kb.aMin[k] > kb.rLo[k] || kb.aMax[k] - s.A20[k] > kb.rLo[k]) pass = false;
        if (s.B20[k] - kb.bMin[k] > kb.rLo[k] || kb.bMax[k] - s.B20[k] > kb.rLo[k]) pass = false;
    }
    if (!pass) return 0;
    // The moving direction z = t, at both slope ends, against the constant radius sqrt(1 + a^2) / 2.
    for (int e = 0; e < 2; ++e) {
        i64 j = e == 0 ? sa.j : sb.j;
        int k = 20 * j <= 2 * D ? 3 : (20 * j <= 7 * D ? 4 : 5);
        i128 dz = ZN[k + 1] - ZN[k];
        i128 off = (i128)20 * j - (i128)ZN[k] * D;
        i128 numA = (i128)s.A[k] * D * dz + (i128)(s.A[k + 1] - s.A[k]) * off;
        i128 numB = (i128)s.B[k] * D * dz + (i128)(s.B[k + 1] - s.B[k]) * off;
        i128 r = (i128)sa.sHalf * D * dz;
        i128 aMin = ((i128)x0 * D + (i128)j * y0) * dz, aMax = ((i128)x1 * D + (i128)j * y1) * dz;
        i128 bMin = ((i128)y0 * D - (i128)j * x1) * dz, bMax = ((i128)y1 * D - (i128)j * x0) * dz;
        if (numA - aMin > r || aMax - numA > r) return 0;
        if (numB - bMin > r || bMax - numB > r) return 0;
    }
    return 1;
}

static KnotBox knotBox(i64 x0, i64 x1, i64 y0, i64 y1, const Slope &sa, const Slope &sb) {
    KnotBox kb;
    for (int k = 0; k < 7; ++k) {
        i64 z = ZN[k];
        kb.aMin[k] = 20 * x0 + z * (z >= 0 ? y0 : y1);
        kb.aMax[k] = 20 * x1 + z * (z >= 0 ? y1 : y0);
        kb.bMin[k] = 20 * y0 - z * (z >= 0 ? x1 : x0);
        kb.bMax[k] = 20 * y1 - z * (z >= 0 ? x0 : x1);
        // 20 * rho(z, t) = ONE * (20 D + z j + |z D - 20 j|) / (2 * D * sqrt(1 + t^2))
        i128 na = (i128)20 * D + z * sa.j + (z * D >= 20 * sa.j ? z * D - 20 * sa.j : 20 * sa.j - z * D);
        i128 nb = (i128)20 * D + z * sb.j + (z * D >= 20 * sb.j ? z * D - 20 * sb.j : 20 * sb.j - z * D);
        i128 lo = std::min(fdiv((i128)ONE * na, 2 * (i128)sa.cs), fdiv((i128)ONE * nb, 2 * (i128)sb.cs));
        if (z * D >= 20 * sa.j && z * D <= 20 * sb.j) lo = std::min<i128>(lo, (i128)20 * sa.sHalf);
        kb.rLo[k] = (i64)lo;
        kb.rHi[k] = (i64)cdiv((i128)ONE * std::max(na, nb), 2 * (i128)sa.fs);
    }
    return kb;
}

static i64 interp(End e, i64 ja, i64 jb, i64 jm, bool up) {
    i128 num = (i128)e.a * (jb - jm) + (i128)e.b * (jm - ja);
    return (i64)(up ? cdiv(num, jb - ja) : fdiv(num, jb - ja));
}

static void solve(Box b, std::vector<int> cand, i64 credit, int depth) {
    if (MAXNODES >= 0 && st.nodes >= MAXNODES) {
        ++st.undecided;
        return;
    }
    ++st.nodes;
    st.maxdepth = std::max<long long>(st.maxdepth, depth);
    Slope sa = slope(b.ja), sb = slope(b.jb);
    // Containment: a contained tile has x, y at least its half-span, which is concave in the slope,
    // so at least the affine function through the two end values rounded down.
    bool mixedClip = false;
    for (End *e : {&b.xl, &b.yl}) {
        if (sa.rLo >= e->a && sb.rLo >= e->b) {
            *e = {sa.rLo, sb.rLo};
        } else if (sa.rLo > e->a || sb.rLo > e->b) {
            mixedClip = true;
        }
    }
    auto emptyRange = [&](End lo, End hi) {
        return (hi.a < lo.a && hi.b < lo.b) || (hi.a < sa.rLo && hi.b < sb.rLo);
    };
    if (emptyRange(b.xl, b.xh) || emptyRange(b.yl, b.yh)) {
        ++st.empties;
        return;
    }
    // A range inverted at one slope end is empty from where its ends cross.  Raising the upper
    // end there to the lower one gives a larger box, all of whose vertices are admissible.
    for (auto r : {std::make_pair(&b.xl, &b.xh), std::make_pair(&b.yl, &b.yh)}) {
        if (r.second->a < r.first->a) r.second->a = r.first->a;
        if (r.second->b < r.first->b) r.second->b = r.first->b;
    }
    i64 x0 = std::min(b.xl.a, b.xl.b), x1 = std::max(b.xh.a, b.xh.b);
    i64 y0 = std::min(b.yl.a, b.yl.b), y1 = std::max(b.yh.a, b.yh.b);
    KnotBox kb = knotBox(x0, x1, y0, y1, sa, sb);
    std::vector<int> rest;
    rest.reserve(cand.size());
    for (int id : cand) {
        int r = selTest(sels[id], kb, x0, x1, y0, y1, sa, sb);
        if (r > 0) {
            credit += sels[id].w;
        } else if (r == 0) {
            rest.push_back(id);
        }
    }
    i128 need = (i128)(T - credit) * ONE;
    i128 got = 0;
    bool passed = need <= 0;
    if (!passed) {
        got = 20 * lineBound(b, x0, x1, y0, y1, sa, sb);
        passed = got >= need;
    }
    if (passed) {
        ++st.leaves;
        if (credit > 0) ++st.selleaves;
        i64 lineUnits = need <= 0 && got == 0 ? 0 : (i64)fdiv(got, ONE);
        i64 slack = need <= 0 && got == 0 ? credit - T : lineUnits + credit - T;
        if (st.minslack < 0 || slack < st.minslack) st.minslack = slack;
        if (dumpf && st.leaves % dumpEvery == 0) {
            std::fprintf(dumpf, "%lld %lld %lld %lld %lld %lld %lld %lld %lld %lld %lld %lld\n", b.xl.a, b.xl.b,
                         b.xh.a, b.xh.b, b.yl.a, b.yl.b, b.yh.a, b.yh.b, b.ja, b.jb, lineUnits, credit);
        }
        return;
    }
    // Which way to cut is a matter of speed only.  A range whose width changes with the slope sweeps
    // the chord ends along the lines by the rate of that change, so the rate counts as a width.
    auto width = [&](End lo, End hi) {
        i64 wa = hi.a - lo.a, wb = hi.b - lo.b;
        i128 rate = (i128)(wb >= wa ? wb - wa : wa - wb) * D / (b.jb - b.ja);
        return (i64)std::min<i128>(BIG, std::max<i128>(std::max(wa, wb), rate));
    };
    i64 wx = width(b.xl, b.xh), wy = width(b.yl, b.yh);
    i128 wt = (i128)(b.jb - b.ja) * (ONE / D);
    // Cut the splittable dimension of greatest weight; a forced slope cut comes first.
    bool canT = b.jb - b.ja >= 2;
    bool canX = std::max(b.xh.a - b.xl.a, b.xh.b - b.xl.b) >= 2, canY = std::max(b.yh.a - b.yl.a, b.yh.b - b.yl.b) >= 2;
    i128 scoreT = canT ? wt * KT_NUM : -1, scoreX = canX ? (i128)wx * KT_DEN : -1, scoreY = canY ? (i128)wy * KT_DEN : -1;
    int dim;  // 0 slope, 1 x, 2 y
    if (canT && mixedClip) {
        dim = 0;
    } else if (scoreT < 0 && scoreX < 0 && scoreY < 0) {
        ++st.undecided;
        return;
    } else if (scoreT >= scoreX && scoreT >= scoreY) {
        dim = 0;
    } else {
        dim = scoreX >= scoreY ? 1 : 2;
    }
    if (depth >= MAXDEPTH) {
        ++st.undecided;
        return;
    }
    Box c1 = b, c2 = b;
    if (dim == 0) {
        i64 jm = (b.ja + b.jb) / 2;
        c1.jb = jm;
        c2.ja = jm;
        c1.xl.b = c2.xl.a = interp(b.xl, b.ja, b.jb, jm, false);
        c1.yl.b = c2.yl.a = interp(b.yl, b.ja, b.jb, jm, false);
        c1.xh.b = c2.xh.a = interp(b.xh, b.ja, b.jb, jm, true);
        c1.yh.b = c2.yh.a = interp(b.yh, b.ja, b.jb, jm, true);
    } else if (dim == 1) {
        c1.xh = {(i64)cdiv((i128)b.xl.a + b.xh.a, 2), (i64)cdiv((i128)b.xl.b + b.xh.b, 2)};
        c2.xl = {(i64)fdiv((i128)b.xl.a + b.xh.a, 2), (i64)fdiv((i128)b.xl.b + b.xh.b, 2)};
    } else {
        c1.yh = {(i64)cdiv((i128)b.yl.a + b.yh.a, 2), (i64)cdiv((i128)b.yl.b + b.yh.b, 2)};
        c2.yl = {(i64)fdiv((i128)b.yl.a + b.yh.a, 2), (i64)fdiv((i128)b.yl.b + b.yh.b, 2)};
    }
    solve(c1, rest, credit, depth + 1);
    solve(c2, std::move(rest), credit, depth + 1);
}

static void die(const std::string &m) {
    std::fprintf(stderr, "FAIL %s\n", m.c_str());
    std::exit(2);
}

int main(int argc, char **argv) {
    if (argc < 4) die("usage");
    std::string dir = argv[1];
    int part = std::atoi(argv[2]), nparts = std::atoi(argv[3]);
    i64 scaleNum = 1, scaleDen = 1;
    int onlyCx = -1, onlyCy = -1;
    bool skipBudget = false;
    for (int i = 4; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--T" && i + 1 < argc) {
            T = std::atoll(argv[++i]);
        } else if (a == "--scale-lines" && i + 2 < argc) {
            scaleNum = std::atoll(argv[++i]);
            scaleDen = std::atoll(argv[++i]);
        } else if (a == "--cell" && i + 2 < argc) {
            onlyCx = std::atoi(argv[++i]);
            onlyCy = std::atoi(argv[++i]);
        } else if (a == "--max-nodes" && i + 1 < argc) {
            MAXNODES = std::atoll(argv[++i]);
        } else if (a == "--dump" && i + 2 < argc) {
            dumpf = std::fopen(argv[++i], "w");
            dumpEvery = std::atoll(argv[++i]);
            if (!dumpf || dumpEvery < 1) die("dump");
        } else if (a == "--skip-budget") {
            skipBudget = true;
        } else if (a == "--kt" && i + 2 < argc) {
            KT_NUM = std::atoll(argv[++i]);
            KT_DEN = std::atoll(argv[++i]);
        } else {
            die("argument " + a);
        }
    }
    // Lines.
    {
        std::ifstream f(dir + "/lines.txt");
        if (!f) die("lines.txt");
        for (int i = 0; i < NROW; ++i)
            for (int j = 0; j < NCOL; ++j) {
                i64 v;
                if (!(f >> v)) die("lines.txt short");
                if (v < 0) die("negative line mass");
                rowmass[i][j] = v * scaleNum / scaleDen;
            }
        i64 extra;
        if (f >> extra) die("lines.txt long");
    }
    i128 lineCost = 0;
    for (int i = 0; i < NROW; ++i)
        for (int j = 0; j < NCOL; ++j) {
            if (rowmass[i][j] != rowmass[NROW - 1 - i][j] || rowmass[i][j] != rowmass[i][NCOL - 1 - j]) die("line symmetry");
            lineCost += 2 * (i128)rowmass[i][j];
        }
    long long nlayers = 0;
    for (int i = 0; i < NROW; ++i) {
        decompose(i, 0, NCOL, 0);
        std::vector<i64> sum(NCOL, 0);
        for (const Layer &ly : layers[i])
            for (i64 j = ly.l / MESH; j < ly.r / MESH; ++j) sum[j] += ly.d;
        for (int j = 0; j < NCOL; ++j)
            if (sum[j] != rowmass[i][j]) die("layer decomposition");
        nlayers += (long long)layers[i].size();
    }
    // Selectors: the eight images of every seed, as words in the reflection R (x to 9 - x) and the transpose.
    i128 selCost = 0;
    long long nseeds = 0;
    unsigned long long imagesDigest = 0;  // order-free, for comparison with the probe's own images
    {
        std::ifstream f(dir + "/selectors.txt");
        if (!f) die("selectors.txt");
        long long count;
        if (!(f >> count)) die("selector count");
        for (long long n = 0; n < count; ++n) {
            Sel s;
            i64 v[13];
            for (int k = 0; k < 13; ++k)
                if (!(f >> v[k])) die("selectors.txt short");
            if (v[0] < 0) die("negative selector weight");
            s.w = v[0];
            for (int k = 0; k < 6; ++k) {
                s.A[k] = v[1 + k] * 65536;
                s.B[k] = v[7 + k] * 65536;
            }
            s.A[6] = s.B[0];
            s.B[6] = -s.A[0];
            auto reflect = [](const Sel &q) {  // A'(z) = 9 - A(-z), B'(z) = B(-z) - 9 z
                Sel r = q;
                for (int k = 0; k < 7; ++k) {
                    r.A[k] = 9 * ONE - q.A[6 - k];
                    r.B[k] = q.B[6 - k] - 9 * (ONE / 20) * ZN[k];
                }
                return r;
            };
            auto transpose = [](const Sel &q) {  // A'(z) = B(-z), B'(z) = A(-z)
                Sel r = q;
                for (int k = 0; k < 7; ++k) {
                    r.A[k] = q.B[6 - k];
                    r.B[k] = q.A[6 - k];
                }
                return r;
            };
            Sel img[8];
            img[0] = s;
            img[1] = reflect(s);
            img[2] = transpose(s);
            img[3] = reflect(img[2]);
            img[4] = transpose(img[1]);
            img[5] = reflect(img[4]);
            img[6] = transpose(img[3]);
            img[7] = reflect(img[6]);
            for (Sel &q : img) {
                if (q.A[6] != q.B[0] || q.B[6] != -q.A[0]) die("selector image not consistent");
                for (int k = 0; k < 7; ++k) {
                    q.A20[k] = 20 * q.A[k];
                    q.B20[k] = 20 * q.B[k];
                }
                unsigned long long hsh = (unsigned long long)q.w;
                for (int k = 0; k < 7; ++k) hsh = hsh * 1000003ULL + (unsigned long long)q.A[k];
                for (int k = 0; k < 7; ++k) hsh = hsh * 1000003ULL + (unsigned long long)q.B[k];
                imagesDigest += hsh;
                sels.push_back(q);
                selCost += q.w;
            }
            ++nseeds;
        }
        i64 extra;
        if (f >> extra) die("selectors.txt long");
    }
    i128 total = lineCost + selCost;
    i128 margin = (i128)75 * T - total;
    std::printf("lines_cost %lld\nselectors_cost %lld\ntotal_cost %lld\nthreshold %lld\nmargin_75T_minus_M %lld\n",
                (long long)lineCost, (long long)selCost, (long long)total, (long long)T, (long long)margin);
    std::printf("seeds %lld\nselectors %zu\nlayers %lld\nimages_digest %llu\n", nseeds, sels.size(), nlayers, imagesDigest);
    if (margin <= 0 && !skipBudget) die("budget");
    // The cover: centres in [1/2, 9/2]^2 by cells of one twentieth, slopes in [0, 1].
    static const i64 BANDS[8] = {0, D / 64, D / 32, D / 16, D / 8, D / 4, D / 2, D};
    long long roots = 0, cells = 0;
    for (int cx = 0; cx < 80; ++cx)
        for (int cy = 0; cy < 80; ++cy) {
            if ((cx * 80 + cy) % nparts != part) continue;
            if (onlyCx >= 0 && (cx != onlyCx || cy != onlyCy)) continue;
            ++cells;
            i64 px = ONE / 2 + cx * MESH, py = ONE / 2 + cy * MESH;
            std::vector<int> cand;
            for (int id = 0; id < (int)sels.size(); ++id) {
                const Sel &s = sels[id];
                if (s.A[3] < px - RMAX || s.A[3] > px + MESH + RMAX) continue;
                if (s.B[3] < py - RMAX || s.B[3] > py + MESH + RMAX) continue;
                cand.push_back(id);
            }
            for (int band = 0; band < 7; ++band) {
                i64 ja = BANDS[band], jb = BANDS[band + 1];
                if (band == 0) {
                    // Nine boxes: each coordinate range [p, p + 1/20] is cut at p + t/2 and p + 1/20 - t/2.
                    i64 half = (i64)fdiv((i128)ONE * jb, 2 * D);
                    if ((i128)half * 2 * D != (i128)ONE * jb || 2 * half > MESH) die("first band");
                    End ex[4] = {{px, px}, {px, px + half}, {px + MESH, px + MESH - half}, {px + MESH, px + MESH}};
                    End ey[4] = {{py, py}, {py, py + half}, {py + MESH, py + MESH - half}, {py + MESH, py + MESH}};
                    for (int u = 0; u < 3; ++u)
                        for (int v = 0; v < 3; ++v) {
                            ++roots;
                            solve({ex[u], ex[u + 1], ey[v], ey[v + 1], ja, jb}, cand, 0, 0);
                        }
                } else {
                    ++roots;
                    solve({{px, px}, {px + MESH, px + MESH}, {py, py}, {py + MESH, py + MESH}, ja, jb}, cand, 0, 0);
                }
            }
        }
    if (dumpf) std::fclose(dumpf);
    std::printf("part %d of %d\ncells %lld\nroots %lld\nnodes %lld\npaid_leaves %lld\nempty %lld\nundecided %lld\n", part,
                nparts, cells, roots, st.nodes, st.leaves, st.empties, st.undecided);
    std::printf("leaves_with_selector_credit %lld\nmax_depth %lld\nleast_slack %lld\n", st.selleaves, st.maxdepth,
                (long long)st.minslack);
    if (st.undecided != 0) {
        std::printf("RESULT UNDECIDED\n");
        return 1;
    }
    std::printf("RESULT PASS\n");
    return 0;
}
