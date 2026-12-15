// Clean-room exact __int128 2D polygon and separation geometry kernel for #1227 W1b.
// Written solely from the mathematical specifications (v3/PROOF.md, 37-cases/PROOF.md,
// 11-cases/PROOF.md, COVERS.md, Paths-v2.md, PATHS.md). Zero third-party code.

#pragma once

#include <algorithm>
#include <array>
#include <cstdint>
#include <limits>
#include <numeric>
#include <utility>
#include <vector>

namespace w1b {

using i64 = int64_t;
using i128 = __int128_t;

static constexpr i64 U = 10000000;        // 1 board unit = 10^7 units
static constexpr i64 H = U / 2;           // 5,000,000
static constexpr i64 BOARD = 5 * U;       // 50,000,000
static constexpr i64 DIAG_RAD = 2071067;  // floor(U*(sqrt(2)-1)/2)
static constexpr i64 DIAG_HW = 7071067;   // floor(H*sqrt(2))
static constexpr i64 DIAG_CS = 5000000;   // U*(1/2)

struct Pt {
    i64 x = 0;
    i64 y = 0;
    bool operator==(const Pt& o) const { return x == o.x && y == o.y; }
    bool operator!=(const Pt& o) const { return !(*this == o); }
    bool operator<(const Pt& o) const { return x != o.x ? x < o.x : y < o.y; }
};

struct HalfPlane {
    i64 nx = 0;
    i64 ny = 0;
    i128 rhs = 0;  // nx * x + ny * y >= rhs
};

struct Poly {
    std::vector<Pt> v;
    bool empty() const { return v.empty(); }
    bool operator==(const Poly& o) const { return v == o.v; }
    bool operator!=(const Poly& o) const { return v != o.v; }
};

static inline i128 floor_div(i128 a, i128 d) {
    // d > 0 required
    if (a >= 0) return a / d;
    return -((-a + d - 1) / d);
}

static inline i128 ceil_div(i128 a, i128 d) {
    // d > 0 required
    if (a >= 0) return (a + d - 1) / d;
    return -((-a) / d);
}

static inline i64 iabs64(i64 v) { return v < 0 ? -v : v; }

static inline i128 cross(const Pt& o, const Pt& a, const Pt& b) {
    return static_cast<i128>(a.x - o.x) * (b.y - o.y) -
           static_cast<i128>(a.y - o.y) * (b.x - o.x);
}

static inline Poly convex_hull(std::vector<Pt>& pts) {
    Poly out;
    if (pts.empty()) return out;
    std::sort(pts.begin(), pts.end());
    pts.erase(std::unique(pts.begin(), pts.end()), pts.end());
    if (pts.size() <= 2) {
        out.v = pts;
        return out;
    }
    std::vector<Pt> h;
    h.reserve(pts.size() + 1);
    for (const auto& p : pts) {
        while (h.size() >= 2 && cross(h[h.size() - 2], h.back(), p) <= 0) h.pop_back();
        h.push_back(p);
    }
    size_t lower = h.size();
    for (int i = static_cast<int>(pts.size()) - 2; i >= 0; --i) {
        const auto& p = pts[i];
        while (h.size() > lower && cross(h[h.size() - 2], h.back(), p) <= 0) h.pop_back();
        h.push_back(p);
    }
    h.pop_back();
    out.v = std::move(h);
    return out;
}

static inline void push_box_corners(std::vector<Pt>& pts, i64 x0, i64 x1, i64 y0, i64 y1) {
    pts.push_back({x0, y0});
    if (x1 != x0) pts.push_back({x1, y0});
    if (y1 != y0) pts.push_back({x0, y1});
    if (x1 != x0 && y1 != y0) pts.push_back({x1, y1});
}

// Sound outer clip of a convex polygon by a single closed half-plane nx*x + ny*y >= rhs.
static inline Poly clip_halfplane(const Poly& poly, i64 nx, i64 ny, i128 rhs) {
    if (poly.empty()) return {};
    const size_t n = poly.v.size();
    std::vector<i128> val(n);
    bool all_in = true, any_in = false;
    for (size_t i = 0; i < n; ++i) {
        val[i] = static_cast<i128>(nx) * poly.v[i].x + static_cast<i128>(ny) * poly.v[i].y - rhs;
        if (val[i] >= 0) any_in = true;
        else all_in = false;
    }
    if (!any_in) return {};
    if (all_in) return poly;

    std::vector<Pt> pts;
    pts.reserve(n + 8);
    for (size_t i = 0; i < n; ++i) {
        if (val[i] >= 0) pts.push_back(poly.v[i]);
    }
    size_t edge_cnt = (n == 2) ? 1 : n;
    for (size_t i = 0; i < edge_cnt; ++i) {
        size_t j = (i + 1) % n;
        if ((val[i] >= 0) == (val[j] >= 0)) continue;
        size_t bad = (val[i] < 0) ? i : j;
        size_t good = (val[i] < 0) ? j : i;
        i128 f = -val[bad];
        i128 t = val[good];
        if (t == 0) continue;  // crossing is at good, already retained
        i128 den = f + t;
        i128 dx = static_cast<i128>(poly.v[good].x) - poly.v[bad].x;
        i128 dy = static_cast<i128>(poly.v[good].y) - poly.v[bad].y;
        i64 x0 = poly.v[bad].x + static_cast<i64>(floor_div(f * dx, den));
        i64 x1 = poly.v[bad].x + static_cast<i64>(ceil_div(f * dx, den));
        i64 y0 = poly.v[bad].y + static_cast<i64>(floor_div(f * dy, den));
        i64 y1 = poly.v[bad].y + static_cast<i64>(ceil_div(f * dy, den));
        push_box_corners(pts, x0, x1, y0, y1);
    }
    return convex_hull(pts);
}

// Sound outer clip of a convex polygon by the UNION of closed half-planes.
static inline Poly clip_union(const Poly& poly, const std::vector<HalfPlane>& cuts) {
    if (poly.empty() || cuts.empty()) return {};
    const size_t n = poly.v.size();
    const size_t m = cuts.size();
    std::vector<uint8_t> ok(n, 0);
    bool all_in = true, any_in = false;
    for (size_t i = 0; i < n; ++i) {
        for (size_t c = 0; c < m; ++c) {
            i128 v = static_cast<i128>(cuts[c].nx) * poly.v[i].x +
                     static_cast<i128>(cuts[c].ny) * poly.v[i].y - cuts[c].rhs;
            if (v >= 0) {
                ok[i] = 1;
                break;
            }
        }
        if (ok[i]) any_in = true;
        else all_in = false;
    }
    if (!any_in) return {};
    if (all_in) return poly;

    std::vector<Pt> pts;
    pts.reserve(n + 16);
    for (size_t i = 0; i < n; ++i) {
        if (ok[i]) pts.push_back(poly.v[i]);
    }
    size_t edge_cnt = (n == 2) ? 1 : n;
    for (size_t i = 0; i < edge_cnt; ++i) {
        size_t j = (i + 1) % n;
        if (ok[i] == ok[j]) continue;
        size_t bad = ok[i] ? j : i;
        size_t good = ok[i] ? i : j;
        bool found = false;
        i128 best_f = 0, best_t = 0;
        for (size_t c = 0; c < m; ++c) {
            i128 vg = static_cast<i128>(cuts[c].nx) * poly.v[good].x +
                      static_cast<i128>(cuts[c].ny) * poly.v[good].y - cuts[c].rhs;
            if (vg <= 0) continue;  // t <= 0 -> either rejected or crossing at good
            i128 vb = static_cast<i128>(cuts[c].nx) * poly.v[bad].x +
                      static_cast<i128>(cuts[c].ny) * poly.v[bad].y - cuts[c].rhs;
            // vb < 0 because ok[bad] == 0
            i128 f = -vb;
            i128 t = vg;
            if (!found || f * best_t < best_f * t) {
                found = true;
                best_f = f;
                best_t = t;
            }
        }
        if (found) {
            i128 den = best_f + best_t;
            i128 dx = static_cast<i128>(poly.v[good].x) - poly.v[bad].x;
            i128 dy = static_cast<i128>(poly.v[good].y) - poly.v[bad].y;
            i64 x0 = poly.v[bad].x + static_cast<i64>(floor_div(best_f * dx, den));
            i64 x1 = poly.v[bad].x + static_cast<i64>(ceil_div(best_f * dx, den));
            i64 y0 = poly.v[bad].y + static_cast<i64>(floor_div(best_f * dy, den));
            i64 y1 = poly.v[bad].y + static_cast<i64>(ceil_div(best_f * dy, den));
            push_box_corners(pts, x0, x1, y0, y1);
        }
    }
    return convex_hull(pts);
}

static inline Poly hull_two(const Poly& a, const Poly& b) {
    if (a.empty()) return b;
    if (b.empty()) return a;
    std::vector<Pt> pts;
    pts.reserve(a.v.size() + b.v.size());
    pts.insert(pts.end(), a.v.begin(), a.v.end());
    pts.insert(pts.end(), b.v.begin(), b.v.end());
    return convex_hull(pts);
}

static inline Poly box_poly(i64 x0, i64 x1, i64 y0, i64 y1) {
    if (x0 > x1 || y0 > y1) return {};
    std::vector<Pt> pts;
    push_box_corners(pts, x0, x1, y0, y1);
    return convex_hull(pts);
}

struct Ray {
    i64 x = 1;
    i64 y = 0;
    i64 d = 1;  // exact length sqrt(x^2 + y^2) = d
};

static inline Ray rot_ray(const Ray& r, int rot) {
    switch (rot & 3) {
        case 0: return r;
        case 1: return {-r.y, r.x, r.d};
        case 2: return {-r.x, -r.y, r.d};
        default: return {r.y, -r.x, r.d};
    }
}

static inline Ray ray_from_t(i64 p, i64 q) {
    // t = p / q in [0, 1], exact unit ray (q^2 - p^2, 2pq) / (q^2 + p^2)
    i64 g = std::gcd(p, q);
    p /= g;
    q /= g;
    i64 rx = q * q - p * p;
    i64 ry = 2 * p * q;
    i64 rd = q * q + p * p;
    i64 rg = std::gcd(std::gcd(rx, ry), rd);
    return {rx / rg, ry / rg, rd / rg};
}

// Piecewise-linear map f(u) for nonuniform grids 120, 240, 480.
// Input u = num / den in [0, 1]. Output exact reduced fraction (p, q).
static inline std::pair<i64, i64> map_nonuniform_t(i64 num, i64 den) {
    bool mirror = (2 * num > den);
    i64 x_num = mirror ? (den - num) : num;
    // Scale to common denominator 6 * den so 1/6 and 1/3 are integers:
    // X = 6 * x_num, D = 6 * den; breakpoints at den and 2*den.
    i64 X = 6 * x_num;
    i64 out_num = X;  // (1/4) * X/D = X / (4D)
    if (X > den) out_num += (X - den);
    if (X > 2 * den) out_num += 7 * (X - 2 * den);
    i64 out_den = 4 * 6 * den;
    if (mirror) out_num = out_den - out_num;
    i64 g = std::gcd(out_num, out_den);
    return {out_num / g, out_den / g};
}

static inline bool is_nonuniform_grid(int g) {
    return g == 120 || g == 240 || g == 480;
}

static inline Ray grid_ray(int g, i64 num, i64 den) {
    if (is_nonuniform_grid(g)) {
        auto [p, q] = map_nonuniform_t(num, den);
        return ray_from_t(p, q);
    }
    return ray_from_t(num, den);
}

struct TestAngle {
    i64 half_w = 0;  // floor(H*(c+s))
    i64 cs_num = 0;  // ceil(U*c*s)
};

struct BinInfo {
    Ray e0, e1, mid;
    i64 wall_margin = 0;
    i64 mark_rad = 0;      // ceil(H * max_e(|e.mid| + |e_perp.mid|) / e.d)
    i64 chord_rad = 0;     // lower bound on r = H(c+s) - Ucs
    i64 plateau = 0;       // lower bound on U / max(c, s)
    i64 slope_1e4 = 0;     // upper bound on abs slope rel to nearer axis in 10^-4 units
    bool crosses_diag = false;
    int n_test = 2;
    TestAngle test[3];
    // Global normal IDs for the 8 signed endpoint normals of this bin:
    // rot 0..3 of e0 -> nid0[rot], rot 0..3 of e1 -> nid1[rot].
    int nid0[4]{0, 0, 0, 0};
    int nid1[4]{0, 0, 0, 0};
    // Exact lower-bounded own-face separation terms for each of the 8 endpoints:
    // t1_self0[rot] = floor(H * (mid_rot . e0_rot) / mid.d)
    // t2_coinc0[rot] = floor(2*H * (mid_rot . e0_rot) / mid.d)
    i128 t1_e0 = 0, t1_e1 = 0;
    i128 t2_coinc_e0 = 0, t2_coinc_e1 = 0;
};

struct Grid {
    int g = 0;
    bool nonuniform = false;
    std::vector<Ray> endpoints;  // size g + 1, endpoints[0]=(1,0), endpoints[g]=(0,1)
    std::vector<Ray> normals;    // size 4 * g: nid = rot * g + k for k in [0, g)
    std::vector<BinInfo> bins;   // size g
    // Precomputed h_min[b * (4*g) + nid] = min_{e in {e0, e1}(b)} floor(H*(|e.n| + |e_perp.n|)/e.d)
    // Note: h(e, rot(n)) == h(e, n) for all 4 rotations! So we only need g entries per bin!
    std::vector<i128> h_min;  // size g * g, indexed by b * g + (nid % g)

    static int make_nid(int g, int k, int rot) {
        if (k == g) {
            k = 0;
            rot = (rot + 1) & 3;
        }
        return (rot & 3) * g + k;
    }

    static i128 support_floor(const Ray& v, const Ray& n) {
        i128 d1 = static_cast<i128>(v.x) * n.x + static_cast<i128>(v.y) * n.y;
        i128 d2 = static_cast<i128>(-v.y) * n.x + static_cast<i128>(v.x) * n.y;
        if (d1 < 0) d1 = -d1;
        if (d2 < 0) d2 = -d2;
        return floor_div(static_cast<i128>(H) * (d1 + d2), v.d);
    }

    static i64 ray_chord_rad(const Ray& e) {
        i128 num = static_cast<i128>(H) * (e.x + e.y) * e.d -
                   static_cast<i128>(U) * e.x * e.y;
        i128 den = static_cast<i128>(e.d) * e.d;
        return static_cast<i64>(floor_div(num, den));
    }

    static TestAngle ray_test_angle(const Ray& e) {
        TestAngle ta;
        ta.half_w = static_cast<i64>(floor_div(static_cast<i128>(H) * (e.x + e.y), e.d));
        ta.cs_num = static_cast<i64>(
            ceil_div(static_cast<i128>(U) * e.x * e.y, static_cast<i128>(e.d) * e.d));
        return ta;
    }

    static i64 ray_plateau(const Ray& e) {
        i64 mx = std::max(e.x, e.y);
        return static_cast<i64>(floor_div(static_cast<i128>(U) * e.d, mx));
    }

    static Grid build(int g_) {
        Grid gr;
        gr.g = g_;
        gr.nonuniform = is_nonuniform_grid(g_);
        gr.endpoints.resize(g_ + 1);
        for (int k = 0; k <= g_; ++k) {
            gr.endpoints[k] = grid_ray(g_, k, g_);
        }
        gr.normals.resize(4 * g_);
        for (int rot = 0; rot < 4; ++rot) {
            for (int k = 0; k < g_; ++k) {
                gr.normals[rot * g_ + k] = rot_ray(gr.endpoints[k], rot);
            }
        }
        gr.bins.resize(g_);
        for (int k = 0; k < g_; ++k) {
            BinInfo& bi = gr.bins[k];
            bi.e0 = gr.endpoints[k];
            bi.e1 = gr.endpoints[k + 1];
            bi.mid = grid_ray(g_, 2 * k + 1, 2 * g_);
            i64 w0 = static_cast<i64>(floor_div(static_cast<i128>(H) * (bi.e0.x + bi.e0.y), bi.e0.d));
            i64 w1 = static_cast<i64>(floor_div(static_cast<i128>(H) * (bi.e1.x + bi.e1.y), bi.e1.d));
            bi.wall_margin = std::min(w0, w1);

            auto sup_ceil = [](const Ray& e, const Ray& m) -> i64 {
                i128 d1 = static_cast<i128>(e.x) * m.x + static_cast<i128>(e.y) * m.y;
                i128 d2 = static_cast<i128>(-e.y) * m.x + static_cast<i128>(e.x) * m.y;
                if (d1 < 0) d1 = -d1;
                if (d2 < 0) d2 = -d2;
                return static_cast<i64>(ceil_div(static_cast<i128>(H) * (d1 + d2), e.d));
            };
            bi.mark_rad = std::max(sup_ceil(bi.e0, bi.mid), sup_ceil(bi.e1, bi.mid));
            bi.crosses_diag = (bi.e0.x > bi.e0.y && bi.e1.x < bi.e1.y);
            bi.chord_rad = std::min(ray_chord_rad(bi.e0), ray_chord_rad(bi.e1));
            if (bi.crosses_diag) bi.chord_rad = std::min(bi.chord_rad, DIAG_RAD);
            bi.plateau = std::min(ray_plateau(bi.e0), ray_plateau(bi.e1));
            bi.test[0] = ray_test_angle(bi.e0);
            bi.test[1] = ray_test_angle(bi.e1);
            bi.n_test = 2;
            if (bi.crosses_diag) {
                bi.test[2] = {DIAG_HW, DIAG_CS};
                bi.n_test = 3;
            }
            if (bi.crosses_diag) {
                bi.slope_1e4 = 10000;
            } else if (bi.e1.x >= bi.e1.y) {
                bi.slope_1e4 = static_cast<i64>(ceil_div(static_cast<i128>(10000) * bi.e1.y, bi.e1.x));
            } else {
                bi.slope_1e4 = static_cast<i64>(ceil_div(static_cast<i128>(10000) * bi.e0.x, bi.e0.y));
            }
            for (int rot = 0; rot < 4; ++rot) {
                bi.nid0[rot] = make_nid(g_, k, rot);
                bi.nid1[rot] = make_nid(g_, k + 1, rot);
            }
            i128 dot0 = static_cast<i128>(bi.mid.x) * bi.e0.x + static_cast<i128>(bi.mid.y) * bi.e0.y;
            i128 dot1 = static_cast<i128>(bi.mid.x) * bi.e1.x + static_cast<i128>(bi.mid.y) * bi.e1.y;
            bi.t1_e0 = floor_div(static_cast<i128>(H) * dot0, bi.mid.d);
            bi.t1_e1 = floor_div(static_cast<i128>(H) * dot1, bi.mid.d);
            bi.t2_coinc_e0 = floor_div(static_cast<i128>(U) * dot0, bi.mid.d);
            bi.t2_coinc_e1 = floor_div(static_cast<i128>(U) * dot1, bi.mid.d);
        }
        gr.h_min.resize(static_cast<size_t>(g_) * g_);
        for (int b = 0; b < g_; ++b) {
            const auto& bi = gr.bins[b];
            for (int k = 0; k < g_; ++k) {
                const Ray& n = gr.endpoints[k];
                gr.h_min[static_cast<size_t>(b) * g_ + k] =
                    std::min(support_floor(bi.e0, n), support_floor(bi.e1, n));
            }
        }
        return gr;
    }
};

struct MarkTable {
    std::array<Pt, 22> red;
    std::array<Pt, 22> blue;
    // Displaced points for marks 0, 1, 20, 21 (7 each) in both colors.
    std::array<std::vector<Pt>, 22> disp_red;
    std::array<std::vector<Pt>, 22> disp_blue;

    static MarkTable make() {
        MarkTable mt;
        std::vector<Pt> pts;
        const i64 ys[5] = {9000000, 17000000, 25000000, 33000000, 41000000};
        for (int r = 0; r < 5; ++r) {
            if (r % 2 == 0) {
                for (int k = 1; k <= 4; ++k) pts.push_back({k * U, ys[r]});
            } else {
                for (int k = 0; k < 5; ++k) pts.push_back({H + k * U, ys[r]});
            }
        }
        std::sort(pts.begin(), pts.end());
        for (int i = 0; i < 22; ++i) {
            mt.red[i] = pts[i];
            mt.blue[i] = {BOARD - pts[i].y, pts[i].x};
        }
        const std::array<Pt, 7> m0 = {{
            {10000000, 17000000},
            {9500000, 16500000},
            {9500000, 17500000},
            {9000000, 16000000},
            {9000000, 18000000},
            {6215000, 15785000},
            {6215000, 18215000},
        }};
        for (const auto& p : m0) {
            mt.disp_red[0].push_back(p);
            mt.disp_red[1].push_back({p.x, BOARD - p.y});
            mt.disp_red[20].push_back({BOARD - p.x, p.y});
            mt.disp_red[21].push_back({BOARD - p.x, BOARD - p.y});
        }
        for (int idx : {0, 1, 20, 21}) {
            for (const auto& p : mt.disp_red[idx]) {
                mt.disp_blue[idx].push_back({BOARD - p.y, p.x});
            }
        }
        return mt;
    }
};

// Clip polygon so it contains point p in the enclosing square of a bin/subinterval.
static inline Poly clip_contains_mark(const Poly& poly, const Pt& p, const Ray& mid, i64 mark_rad) {
    if (poly.empty()) return {};
    Ray mp = rot_ray(mid, 1);
    i128 d1 = static_cast<i128>(mid.x) * p.x + static_cast<i128>(mid.y) * p.y;
    i128 d2 = static_cast<i128>(mp.x) * p.x + static_cast<i128>(mp.y) * p.y;
    Poly cur = clip_halfplane(poly, mid.x, mid.y, d1 - mark_rad);
    cur = clip_halfplane(cur, -mid.x, -mid.y, -d1 - mark_rad);
    cur = clip_halfplane(cur, mp.x, mp.y, d2 - mark_rad);
    cur = clip_halfplane(cur, -mp.x, -mp.y, -d2 - mark_rad);
    return cur;
}

// Point exclusion: q lies strictly outside tile in subinterval (e0, e1, mid).
static inline Poly clip_exclude_point(const Poly& poly, const Pt& q,
                                      const Ray& e0, const Ray& e1, const Ray& mid) {
    if (poly.empty()) return {};
    i128 dot0 = static_cast<i128>(mid.x) * e0.x + static_cast<i128>(mid.y) * e0.y;
    i128 dot1 = static_cast<i128>(mid.x) * e1.x + static_cast<i128>(mid.y) * e1.y;
    i128 t0 = floor_div(static_cast<i128>(H) * dot0, mid.d);
    i128 t1 = floor_div(static_cast<i128>(H) * dot1, mid.d);
    std::vector<HalfPlane> cuts;
    cuts.reserve(8);
    for (int rot = 0; rot < 4; ++rot) {
        Ray n0 = rot_ray(e0, rot);
        Ray n1 = rot_ray(e1, rot);
        cuts.push_back({n0.x, n0.y, static_cast<i128>(n0.x) * q.x + static_cast<i128>(n0.y) * q.y + t0});
        cuts.push_back({n1.x, n1.y, static_cast<i128>(n1.x) * q.x + static_cast<i128>(n1.y) * q.y + t1});
    }
    return clip_union(poly, cuts);
}

// Nearest-mark L_inf cut: p is at least as close to centre x as rival q in tile frame.
static inline Poly clip_nearest_mark(const Poly& poly, const Pt& p, const Pt& q,
                                     const Ray& e0, const Ray& e1) {
    if (poly.empty()) return {};
    std::vector<Pt> hull_pts;
    for (int rv = 0; rv < 4; ++rv) {
        Ray v0 = rot_ray(e0, rv);
        Ray v1 = rot_ray(e1, rv);
        // Check w == v sign: v . (q - p) >= 0 at least at one endpoint
        i128 s0 = static_cast<i128>(v0.x) * (q.x - p.x) + static_cast<i128>(v0.y) * (q.y - p.y);
        i128 s1 = static_cast<i128>(v1.x) * (q.x - p.x) + static_cast<i128>(v1.y) * (q.y - p.y);
        if (s0 < 0 && s1 < 0) continue;
        Poly br = poly;
        for (int rw = 0; rw < 4; ++rw) {
            if (rw == rv) continue;
            Ray w0 = rot_ray(e0, rw);
            Ray w1 = rot_ray(e1, rw);
            std::vector<HalfPlane> cuts(2);
            cuts[0] = {w0.x - v0.x, w0.y - v0.y,
                       static_cast<i128>(w0.x) * p.x + static_cast<i128>(w0.y) * p.y -
                       static_cast<i128>(v0.x) * q.x - static_cast<i128>(v0.y) * q.y};
            cuts[1] = {w1.x - v1.x, w1.y - v1.y,
                       static_cast<i128>(w1.x) * p.x + static_cast<i128>(w1.y) * p.y -
                       static_cast<i128>(v1.x) * q.x - static_cast<i128>(v1.y) * q.y};
            br = clip_union(br, cuts);
            if (br.empty()) break;
        }
        if (!br.empty()) {
            hull_pts.insert(hull_pts.end(), br.v.begin(), br.v.end());
        }
    }
    return convex_hull(hull_pts);
}

static inline bool dist_sq_le(const Pt& a, const Pt& b, i64 lim) {
    i128 dx = static_cast<i128>(a.x) - b.x;
    i128 dy = static_cast<i128>(a.y) - b.y;
    return dx * dx + dy * dy <= static_cast<i128>(lim) * lim;
}

}  // namespace w1b
