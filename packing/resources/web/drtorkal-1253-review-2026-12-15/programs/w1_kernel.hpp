#pragma once
// Clean-room C++17 exact __int128 / outward-integer polygon propagation kernel
// for W1 independent validation of issue #1253 (s(17) = Bidwell's side).
// Written purely from the mathematical specifications in global/cover.md,
// sieve/README.md, capture/README.md, and regions/README.md.

#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <limits>
#include <utility>
#include <vector>

namespace w1 {

using i64 = std::int64_t;
using i128 = __int128_t;

inline i128 abs128(i128 v) { return v < 0 ? -v : v; }

// Exact mathematical floor(a / b) for b > 0.
inline i128 floor_div(i128 a, i128 b) {
    assert(b > 0);
    i128 q = a / b;
    i128 r = a % b;
    if (r < 0) --q;
    return q;
}

// Exact mathematical ceil(a / b) for b > 0.
inline i128 ceil_div(i128 a, i128 b) {
    assert(b > 0);
    i128 q = a / b;
    i128 r = a % b;
    if (r > 0) ++q;
    return q;
}

// Truncate exact rational a / b toward zero for b > 0.
inline i128 trunc_div(i128 a, i128 b) {
    assert(b > 0);
    return a / b;
}

struct Pt {
    i64 x;
    i64 y;
    bool operator==(const Pt& o) const { return x == o.x && y == o.y; }
    bool operator!=(const Pt& o) const { return !(*this == o); }
    bool operator<(const Pt& o) const { return x < o.x || (x == o.x && y < o.y); }
};

using Poly = std::vector<Pt>;

inline i128 cross(const Pt& o, const Pt& a, const Pt& b) {
    return static_cast<i128>(a.x - o.x) * static_cast<i128>(b.y - o.y) -
           static_cast<i128>(a.y - o.y) * static_cast<i128>(b.x - o.x);
}

// Exact CCW convex hull of integer points. Handles 0, 1, 2, and collinear point sets.
inline Poly convex_hull(std::vector<Pt> pts) {
    if (pts.empty()) return {};
    std::sort(pts.begin(), pts.end());
    pts.erase(std::unique(pts.begin(), pts.end()), pts.end());
    if (pts.size() <= 2) return pts;

    std::vector<Pt> lo;
    lo.reserve(pts.size());
    for (const Pt& p : pts) {
        while (lo.size() >= 2 && cross(lo[lo.size() - 2], lo.back(), p) <= 0) {
            lo.pop_back();
        }
        lo.push_back(p);
    }

    std::vector<Pt> hi;
    hi.reserve(pts.size());
    for (std::size_t k = pts.size(); k-- > 0;) {
        const Pt& p = pts[k];
        while (hi.size() >= 2 && cross(hi[hi.size() - 2], hi.back(), p) <= 0) {
            hi.pop_back();
        }
        hi.push_back(p);
    }

    lo.pop_back();
    hi.pop_back();
    lo.insert(lo.end(), hi.begin(), hi.end());
    return lo;
}

// Half-plane cut: a * x + b * y <= c.
struct Cut {
    i64 a;
    i64 b;
    i128 c;
};

// Outward-rounded convex enclosure of P \cap (\bigcup_l H_l).
// Proof of soundness: every extreme point of P \cap H_l is either an active vertex
// of P, or a crossing on an edge of P. Edges with two active endpoints lie wholly
// in conv(active vertices). On an edge (p active, q inactive), the union of all
// cuts retaining p reaches its maximum parameter lambda* = num/den in [0, 1);
// enclosing p + lambda*(q - p) in its 1x1 integer unit box puts every edge crossing
// inside conv(pts).
inline Poly clip_union(const Poly& poly, const std::vector<Cut>& raw_cuts) {
    if (poly.empty() || raw_cuts.empty()) return {};
    const std::size_t n = poly.size();

    // Filter cuts: early-return poly if any cut covers all of poly; drop misses.
    std::vector<Cut> cuts;
    cuts.reserve(raw_cuts.size());
    for (const Cut& cut : raw_cuts) {
        i128 mn = std::numeric_limits<i128>::max();
        i128 mx = std::numeric_limits<i128>::min();
        for (const Pt& v : poly) {
            i128 val = static_cast<i128>(cut.a) * v.x + static_cast<i128>(cut.b) * v.y;
            if (val < mn) mn = val;
            if (val > mx) mx = val;
        }
        if (mx <= cut.c) return poly;  // Whole polygon satisfies this cut.
        if (mn <= cut.c) cuts.push_back(cut);
    }
    if (cuts.empty()) return {};

    // Determine active vertices.
    std::vector<uint8_t> active(n, 0);
    std::vector<Pt> out_pts;
    out_pts.reserve(n * 5);
    bool any_active = false;
    for (std::size_t i = 0; i < n; ++i) {
        const Pt& v = poly[i];
        for (const Cut& cut : cuts) {
            i128 val = static_cast<i128>(cut.a) * v.x + static_cast<i128>(cut.b) * v.y;
            if (val <= cut.c) {
                active[i] = 1;
                any_active = true;
                out_pts.push_back(v);
                break;
            }
        }
    }
    if (!any_active) return {};
    if (n == 1) return poly;

    const std::size_t num_edges = (n == 2) ? 1 : n;
    for (std::size_t e = 0; e < num_edges; ++e) {
        const std::size_t i = e;
        const std::size_t j = (e + 1) % n;
        if (active[i] == active[j]) continue;

        const Pt& p = active[i] ? poly[i] : poly[j];
        const Pt& q = active[i] ? poly[j] : poly[i];

        i128 best_num = 0;
        i128 best_den = 1;
        for (const Cut& cut : cuts) {
            i128 fp = static_cast<i128>(cut.a) * p.x + static_cast<i128>(cut.b) * p.y;
            if (fp > cut.c) continue;
            i128 fq = static_cast<i128>(cut.a) * q.x + static_cast<i128>(cut.b) * q.y;
            assert(fq > cut.c);
            i128 num = cut.c - fp;  // >= 0
            i128 den = fq - fp;     // > num >= 0
            if (num * best_den > best_num * den) {
                best_num = num;
                best_den = den;
            }
        }
        if (best_num > 0) {
            i128 dx = static_cast<i128>(q.x - p.x);
            i128 dy = static_cast<i128>(q.y - p.y);
            i128 num_x = static_cast<i128>(p.x) * best_den + best_num * dx;
            i128 num_y = static_cast<i128>(p.y) * best_den + best_num * dy;
            i64 x0 = static_cast<i64>(floor_div(num_x, best_den));
            i64 x1 = static_cast<i64>(ceil_div(num_x, best_den));
            i64 y0 = static_cast<i64>(floor_div(num_y, best_den));
            i64 y1 = static_cast<i64>(ceil_div(num_y, best_den));
            out_pts.push_back({x0, y0});
            if (x1 != x0) out_pts.push_back({x1, y0});
            if (y1 != y0) out_pts.push_back({x0, y1});
            if (x1 != x0 && y1 != y0) out_pts.push_back({x1, y1});
        }
    }

    return convex_hull(std::move(out_pts));
}

// Single half-plane clip: a * x + b * y <= c.
inline Poly clip_halfplane(const Poly& poly, i64 a, i64 b, i128 c) {
    if (poly.empty()) return {};
    std::vector<Cut> one(1, Cut{a, b, c});
    return clip_union(poly, one);
}

// Clip polygon to axis-aligned closed box [xlo, xhi] x [ylo, yhi].
inline Poly clip_box(Poly poly, i64 xlo, i64 xhi, i64 ylo, i64 yhi) {
    if (xlo > xhi || ylo > yhi) return {};
    poly = clip_halfplane(poly, 1, 0, xhi);
    poly = clip_halfplane(poly, -1, 0, -static_cast<i128>(xlo));
    poly = clip_halfplane(poly, 0, 1, yhi);
    poly = clip_halfplane(poly, 0, -1, -static_cast<i128>(ylo));
    return poly;
}

struct BBox {
    i64 xmin, xmax, ymin, ymax;
};

inline BBox poly_bbox(const Poly& p) {
    assert(!p.empty());
    BBox b{p[0].x, p[0].x, p[0].y, p[0].y};
    for (std::size_t i = 1; i < p.size(); ++i) {
        if (p[i].x < b.xmin) b.xmin = p[i].x;
        if (p[i].x > b.xmax) b.xmax = p[i].x;
        if (p[i].y < b.ymin) b.ymin = p[i].y;
        if (p[i].y > b.ymax) b.ymax = p[i].y;
    }
    return b;
}

inline i128 max_dot(const Poly& poly, i64 ux, i64 uy) {
    assert(!poly.empty());
    i128 best = static_cast<i128>(ux) * poly[0].x + static_cast<i128>(uy) * poly[0].y;
    for (std::size_t i = 1; i < poly.size(); ++i) {
        i128 v = static_cast<i128>(ux) * poly[i].x + static_cast<i128>(uy) * poly[i].y;
        if (v > best) best = v;
    }
    return best;
}

// Exact truncated unit vector for theta = 2*atan(a/T) on direction grid 1/N.
// Component error is strictly < 1/N.
inline Pt trunc_dir(i64 a, i64 T, i64 N) {
    i128 t2 = static_cast<i128>(T) * T;
    i128 a2 = static_cast<i128>(a) * a;
    i128 den = t2 + a2;
    i128 cx = trunc_div(static_cast<i128>(N) * (t2 - a2), den);
    i128 sy = trunc_div(static_cast<i128>(N) * (static_cast<i128>(2) * T * a), den);
    return {static_cast<i64>(cx), static_cast<i64>(sy)};
}

// Exact floor of R * min_{t in [a0, a1]} (|cos(theta)| + |sin(theta)|) / 2.
// Valid for all [a0, a1] subset [-T, T].
inline i64 wall_halfwidth_int(i64 a0, i64 a1, i64 R, i64 T) {
    assert(a0 <= a1);
    if (a0 <= 0 && 0 <= a1) {
        return R / 2;  // exact global minimum h(0) = 1/2
    }
    auto hw = [&](i64 a) -> i64 {
        i128 t2 = static_cast<i128>(T) * T;
        i128 a2 = static_cast<i128>(a) * a;
        i128 num = static_cast<i128>(R) * (abs128(t2 - a2) + static_cast<i128>(2) * T * abs128(a));
        i128 den = static_cast<i128>(2) * (t2 + a2);
        return static_cast<i64>(floor_div(num, den));
    };
    return std::min(hw(a0), hw(a1));
}

// Exact rational K(t1, t2) = (1 + |cos(alpha-beta)| + |sin(alpha-beta)|) / 2,
// floored to direction units 1/N.
inline i64 exact_K_floor_n(i64 t1, i64 t2, i64 T, i64 N) {
    i128 t2_sq = static_cast<i128>(T) * T;
    i128 a1_sq = static_cast<i128>(t1) * t1;
    i128 a2_sq = static_cast<i128>(t2) * t2;
    i128 d1 = t2_sq + a1_sq;
    i128 d2 = t2_sq + a2_sq;
    i128 c1 = t2_sq - a1_sq;
    i128 s1 = static_cast<i128>(2) * T * t1;
    i128 c2 = t2_sq - a2_sq;
    i128 s2 = static_cast<i128>(2) * T * t2;
    i128 num_cos = c1 * c2 + s1 * s2;
    i128 num_sin = s1 * c2 - c1 * s2;
    i128 d12 = d1 * d2;
    i128 num = static_cast<i128>(N) * (d12 + abs128(num_cos) + abs128(num_sin));
    i128 den = static_cast<i128>(2) * d12;
    return static_cast<i64>(floor_div(num, den));
}

inline bool exact_cos_nonneg(i64 t1, i64 t2, i64 T) {
    i128 t2_sq = static_cast<i128>(T) * T;
    i128 c1 = t2_sq - static_cast<i128>(t1) * t1;
    i128 s1 = static_cast<i128>(2) * T * t1;
    i128 c2 = t2_sq - static_cast<i128>(t2) * t2;
    i128 s2 = static_cast<i128>(2) * T * t2;
    return (c1 * c2 + s1 * s2) >= 0;
}

// Compute safe integer lower bound cost_n (in units 1/N) for owner interval [a1, b1]
// evaluated at endpoint ep1 in {a1, b1}, against partner interval [a2, b2].
// Returns cost_n such that u_trunc(ep1) . (q - p) >= cost_n / N for all feasible
// pairs separated by a normal of the owner (after accounting for arc loss and
// normal truncation error trunc_margin >= ceil(2 * max_coord_span)).
inline i64 endpoint_cost_n(i64 a1, i64 b1, i64 ep1, i64 a2, i64 b2,
                           i64 T, i64 N, i64 trunc_margin) {
    assert(a1 <= b1 && a2 <= b2);
    assert(ep1 == a1 || ep1 == b1);
    const i128 w = static_cast<i128>(b1 - a1);
    const i128 t2 = static_cast<i128>(T) * T;
    const i128 u_den = t2 + static_cast<i128>(a1) * b1;
    assert(u_den > 0);  // Always true for intervals of angular length < pi.

    // Check disjoint interiors AND acute relative angles (stays in one quadrant).
    bool disjoint_acute = (b1 <= a2 || b2 <= a1);
    if (disjoint_acute) {
        if (!exact_cos_nonneg(a1, a2, T) || !exact_cos_nonneg(a1, b2, T) ||
            !exact_cos_nonneg(b1, a2, T) || !exact_cos_nonneg(b1, b2, T)) {
            disjoint_acute = false;
        }
    }

    i64 k_lo;
    i128 arc_div;
    if (disjoint_acute) {
        i64 k0 = exact_K_floor_n(ep1, a2, T, N);
        i64 k1 = exact_K_floor_n(ep1, b2, T, N);
        k_lo = std::max(N, std::min(k0, k1));
        arc_div = 4;  // Arc loss is (1 - cos(Delta/2))/2 <= u^2 / 4.
    } else {
        k_lo = N;
        arc_div = 2;  // Fallback K >= 1: arc loss is 1 - cos(Delta/2) <= u^2 / 2.
    }

    // Exact ceil(N * T^2 * w^2 / (arc_div * (T^2 + a1*b1)^2)).
    i128 loss_num = static_cast<i128>(N) * t2 * w * w;
    i128 loss_den = arc_div * u_den * u_den;
    i64 arc_loss = static_cast<i64>(ceil_div(loss_num, loss_den));

    return k_lo - arc_loss - trunc_margin;
}

// ============================================================================
// General adaptive Domain = list of (angle interval [a, b], convex polygon).
// ============================================================================

struct Bin {
    i64 a;
    i64 b;
    Poly poly;
};

using Domain = std::vector<Bin>;

struct AdaptiveParams {
    i64 R = 100000;
    i64 N = 1000000;
    i64 T = 32768;
    i64 trunc_margin = 12;   // >= ceil(2 * S)
    bool has_walls = true;
    i64 wall_min = 0;        // Container [wall_min, wall_max]^2 in 1/R units
    i64 wall_max = 467600;
    i64 dist_skip = 142000;  // > sqrt(2) * R; safe skip when separated by > sqrt(2)
};

inline BBox domain_bbox(const Domain& d) {
    assert(!d.empty());
    BBox b = poly_bbox(d[0].poly);
    for (std::size_t i = 1; i < d.size(); ++i) {
        BBox bi = poly_bbox(d[i].poly);
        if (bi.xmin < b.xmin) b.xmin = bi.xmin;
        if (bi.xmax > b.xmax) b.xmax = bi.xmax;
        if (bi.ymin < b.ymin) b.ymin = bi.ymin;
        if (bi.ymax > b.ymax) b.ymax = bi.ymax;
    }
    return b;
}

inline Poly clip_to_walls(const Poly& poly, i64 a, i64 b, const AdaptiveParams& P) {
    if (!P.has_walls || poly.empty()) return poly;
    i64 h = wall_halfwidth_int(a, b, P.R, P.T);
    return clip_box(poly, P.wall_min + h, P.wall_max - h, P.wall_min + h, P.wall_max - h);
}

// Precompute 8 signed endpoint normals (4 for a, 4 for b) of a bin.
inline std::array<Pt, 8> bin_normals(i64 a, i64 b, i64 T, i64 N) {
    Pt ua = trunc_dir(a, T, N);
    Pt ub = trunc_dir(b, T, N);
    return {
        Pt{ua.x, ua.y},  Pt{-ua.y, ua.x},  Pt{-ua.x, -ua.y},  Pt{ua.y, -ua.x},
        Pt{ub.x, ub.y},  Pt{-ub.y, ub.x},  Pt{-ub.x, -ub.y},  Pt{ub.y, -ub.x},
    };
}

// Restrict target domain `tgt` using partner domain `prt`.
// Returns true if `tgt` changed.
inline bool propagate_pair(Domain& tgt, const Domain& prt, const AdaptiveParams& P) {
    if (tgt.empty() || prt.empty()) return false;
    BBox bt = domain_bbox(tgt);
    BBox bp = domain_bbox(prt);
    if (bt.xmin - bp.xmax > P.dist_skip || bp.xmin - bt.xmax > P.dist_skip ||
        bt.ymin - bp.ymax > P.dist_skip || bp.ymin - bt.ymax > P.dist_skip) {
        return false;
    }

    // Precompute partner endpoint normals and partner max_dot on its own normals.
    const std::size_t np = prt.size();
    std::vector<std::array<Pt, 8>> prt_norms(np);
    std::vector<std::array<i128, 8>> prt_own_h(np);
    for (std::size_t j = 0; j < np; ++j) {
        prt_norms[j] = bin_normals(prt[j].a, prt[j].b, P.T, P.N);
        for (int k = 0; k < 8; ++k) {
            prt_own_h[j][k] = max_dot(prt[j].poly, prt_norms[j][k].x, prt_norms[j][k].y);
        }
    }

    bool changed = false;
    Domain next_tgt;
    next_tgt.reserve(tgt.size());

    std::vector<Cut> cuts;
    cuts.reserve(8 + 8 * np);

    for (const Bin& tb : tgt) {
        auto tn = bin_normals(tb.a, tb.b, P.T, P.N);
        std::array<i128, 8> own_rhs;
        own_rhs.fill(std::numeric_limits<i128>::min());

        cuts.clear();
        bool covers_all = false;

        // Precompute target min/max dot on its own 8 normals.
        std::array<i128, 8> tgt_own_max;
        std::array<i128, 8> tgt_own_min;
        for (int k = 0; k < 8; ++k) {
            tgt_own_max[k] = max_dot(tb.poly, tn[k].x, tn[k].y);
            tgt_own_min[k] = -max_dot(tb.poly, -tn[k].x, -tn[k].y);
        }

        for (std::size_t j = 0; j < np; ++j) {
            const Bin& pb = prt[j];

            // Case 1: target owns the normal (endpoints tb.a and tb.b).
            i128 c_a = static_cast<i128>(P.R) *
                       endpoint_cost_n(tb.a, tb.b, tb.a, pb.a, pb.b, P.T, P.N, P.trunc_margin);
            i128 c_b = static_cast<i128>(P.R) *
                       endpoint_cost_n(tb.a, tb.b, tb.b, pb.a, pb.b, P.T, P.N, P.trunc_margin);
            for (int k = 0; k < 4; ++k) {
                i128 rhs = max_dot(pb.poly, tn[k].x, tn[k].y) - c_a;
                if (rhs > own_rhs[k]) own_rhs[k] = rhs;
                if (tgt_own_max[k] <= rhs) { covers_all = true; break; }
            }
            if (covers_all) break;
            for (int k = 4; k < 8; ++k) {
                i128 rhs = max_dot(pb.poly, tn[k].x, tn[k].y) - c_b;
                if (rhs > own_rhs[k]) own_rhs[k] = rhs;
                if (tgt_own_max[k] <= rhs) { covers_all = true; break; }
            }
            if (covers_all) break;

            // Case 2: partner owns the normal (endpoints pb.a and pb.b).
            i128 pc_a = static_cast<i128>(P.R) *
                        endpoint_cost_n(pb.a, pb.b, pb.a, tb.a, tb.b, P.T, P.N, P.trunc_margin);
            i128 pc_b = static_cast<i128>(P.R) *
                        endpoint_cost_n(pb.a, pb.b, pb.b, tb.a, tb.b, P.T, P.N, P.trunc_margin);
            for (int k = 0; k < 8; ++k) {
                const Pt& u = prt_norms[j][k];
                i128 rhs = prt_own_h[j][k] - (k < 4 ? pc_a : pc_b);
                i128 t_max = max_dot(tb.poly, u.x, u.y);
                if (t_max <= rhs) { covers_all = true; break; }
                i128 t_min = -max_dot(tb.poly, -u.x, -u.y);
                if (t_min <= rhs) {
                    cuts.push_back({u.x, u.y, rhs});
                }
            }
            if (covers_all) break;
        }

        if (covers_all) {
            next_tgt.push_back(tb);
            continue;
        }

        for (int k = 0; k < 8; ++k) {
            if (tgt_own_min[k] <= own_rhs[k]) {
                cuts.push_back({tn[k].x, tn[k].y, own_rhs[k]});
            }
        }

        Poly clipped = clip_union(tb.poly, cuts);
        if (clipped != tb.poly) changed = true;
        if (!clipped.empty()) {
            next_tgt.push_back({tb.a, tb.b, std::move(clipped)});
        }
    }

    if (changed) tgt = std::move(next_tgt);
    return changed;
}

// Run up to max_sweeps propagation sweeps over all ordered pairs.
// Uses per-pair version tracking to avoid redundant calls when neither square
// changed since the previous check (bit-identical to full sweeps).
// Returns true if ANY domain became empty (excluded!).
inline bool propagate_all(std::vector<Domain>& doms, const AdaptiveParams& P,
                          int max_sweeps, int* sweeps_used = nullptr) {
    const std::size_t m = doms.size();
    std::vector<int> ver(m, 1);
    std::vector<int> seen_i(m * m, 0);
    std::vector<int> seen_j(m * m, 0);
    for (int sw = 0; sw < max_sweeps; ++sw) {
        if (sweeps_used) ++(*sweeps_used);
        bool any_changed = false;
        for (std::size_t i = 0; i < m; ++i) {
            if (doms[i].empty()) return true;
            for (std::size_t j = 0; j < m; ++j) {
                if (i == j) continue;
                const std::size_t idx = i * m + j;
                if (seen_i[idx] == ver[i] && seen_j[idx] == ver[j]) continue;
                seen_i[idx] = ver[i];
                seen_j[idx] = ver[j];
                if (propagate_pair(doms[i], doms[j], P)) {
                    ++ver[i];
                    seen_i[idx] = ver[i];
                    any_changed = true;
                    if (doms[i].empty()) return true;
                }
            }
        }
        if (!any_changed) return false;
    }
    return false;
}

// Bisect all bins of width > min_width for squares with <= max_bins live bins.
// Re-clips to container walls. Returns true if any domain becomes empty.
inline bool bisect_angles(std::vector<Domain>& doms, const AdaptiveParams& P,
                          std::size_t max_bins, i64 min_width = 2) {
    for (Domain& d : doms) {
        if (d.empty()) return true;
        if (d.size() > max_bins) continue;
        Domain next_d;
        next_d.reserve(d.size() * 2);
        for (const Bin& b : d) {
            if (b.b - b.a > min_width) {
                i64 mid = static_cast<i64>(floor_div(static_cast<i128>(b.a) + b.b, 2));
                Poly p0 = clip_to_walls(b.poly, b.a, mid, P);
                if (!p0.empty()) next_d.push_back({b.a, mid, std::move(p0)});
                Poly p1 = clip_to_walls(b.poly, mid, b.b, P);
                if (!p1.empty()) next_d.push_back({mid, b.b, std::move(p1)});
            } else {
                next_d.push_back(b);
            }
        }
        d = std::move(next_d);
        if (d.empty()) return true;
    }
    return false;
}

// Split domain `sq` on position coordinate (axis 0=x, 1=y) at `cut`:
// side 0 keeps coord <= cut; side 1 keeps coord >= cut.
inline bool split_position(std::vector<Domain>& doms, std::size_t sq, int axis, i64 cut, int side) {
    Domain next_d;
    next_d.reserve(doms[sq].size());
    i64 a = (axis == 0) ? (side == 0 ? 1 : -1) : 0;
    i64 b = (axis == 1) ? (side == 0 ? 1 : -1) : 0;
    i128 c = (side == 0) ? static_cast<i128>(cut) : -static_cast<i128>(cut);
    for (const Bin& bin : doms[sq]) {
        Poly p = clip_halfplane(bin.poly, a, b, c);
        if (!p.empty()) next_d.push_back({bin.a, bin.b, std::move(p)});
    }
    doms[sq] = std::move(next_d);
    return doms[sq].empty();
}

// Split domain `sq` on angle parameter at `cut`:
// side 0 keeps real theta <= cut (clips straddlers [a, b] to [a, cut]);
// side 1 keeps real theta >= cut (clips straddlers [a, b] to [cut, b]).
// Sound because [a, b] = [a, cut] U [cut, b] for any straddler, and endpoint-touching
// intervals [a, cut] / [cut, b] survive on their respective closed sides.
inline bool split_angle(std::vector<Domain>& doms, std::size_t sq, i64 cut, int side,
                        const AdaptiveParams& P) {
    Domain next_d;
    next_d.reserve(doms[sq].size());
    for (const Bin& bin : doms[sq]) {
        if (side == 0) {
            if (bin.a < cut) {
                i64 nb = std::min(bin.b, cut);
                Poly p = clip_to_walls(bin.poly, bin.a, nb, P);
                if (!p.empty()) next_d.push_back({bin.a, nb, std::move(p)});
            } else if (bin.a == cut && bin.b == cut) {
                next_d.push_back(bin);
            }
        } else {
            if (bin.b > cut) {
                i64 na = std::max(bin.a, cut);
                Poly p = clip_to_walls(bin.poly, na, bin.b, P);
                if (!p.empty()) next_d.push_back({na, bin.b, std::move(p)});
            } else if (bin.a == cut && bin.b == cut) {
                next_d.push_back(bin);
            }
        }
    }
    doms[sq] = std::move(next_d);
    return doms[sq].empty();
}

// ============================================================================
// Fast Uniform-Grid Sieve Engine (precomputed nested grids K=8,16,32,64,128).
// Shares the exact same clip_union / convex_hull / endpoint_cost_n kernel!
// ============================================================================

struct UniformGrid {
    int K = 0;
    i64 R = 20000;
    i64 N = 26000;
    i64 T = 1000000;
    i64 trunc_margin = 10;
    std::vector<i64> bp;          // size K + 1, bp[0] = 0, bp[K] = T
    std::vector<Pt> dirs;         // size 4 * K signed normals
    std::vector<i64> wall_hw;     // size K: floor(R * h_min) per bin
    // cost_rn[(b_own * 2 + ep_side) * K + b_part]
    std::vector<i128> cost_rn;

    static UniformGrid build(int K_, i64 R_, i64 N_, i64 T_, i64 trunc_margin_,
                             const std::vector<i64>& master_bp128) {
        assert(128 % K_ == 0);
        UniformGrid g;
        g.K = K_;
        g.R = R_;
        g.N = N_;
        g.T = T_;
        g.trunc_margin = trunc_margin_;
        const int step = 128 / K_;
        g.bp.resize(K_ + 1);
        for (int i = 0; i <= K_; ++i) {
            g.bp[i] = master_bp128[i * step];
            if (i > 0) assert(g.bp[i] > g.bp[i - 1]);
        }
        assert(g.bp[0] == 0 && g.bp[K_] == T_);

        g.dirs.resize(4 * K_);
        for (int e = 0; e < K_; ++e) {
            Pt u = trunc_dir(g.bp[e], T_, N_);
            g.dirs[0 * K_ + e] = {u.x, u.y};
            g.dirs[1 * K_ + e] = {-u.y, u.x};
            g.dirs[2 * K_ + e] = {-u.x, -u.y};
            g.dirs[3 * K_ + e] = {u.y, -u.x};
        }

        g.wall_hw.resize(K_);
        for (int b = 0; b < K_; ++b) {
            g.wall_hw[b] = wall_halfwidth_int(g.bp[b], g.bp[b + 1], R_, T_);
        }

        g.cost_rn.resize(static_cast<std::size_t>(2 * K_) * K_);
        for (int b1 = 0; b1 < K_; ++b1) {
            for (int side = 0; side < 2; ++side) {
                i64 ep = (side == 0) ? g.bp[b1] : g.bp[b1 + 1];
                for (int b2 = 0; b2 < K_; ++b2) {
                    i64 cn = endpoint_cost_n(g.bp[b1], g.bp[b1 + 1], ep,
                                             g.bp[b2], g.bp[b2 + 1],
                                             T_, N_, trunc_margin_);
                    g.cost_rn[(b1 * 2 + side) * K_ + b2] = static_cast<i128>(R_) * cn;
                }
            }
        }
        return g;
    }
};

struct UniformSquare {
    std::vector<Poly> polys;           // size K (empty poly => dead bin)
    std::vector<std::vector<i128>> h;  // h[b][d] = max_dot(polys[b], dirs[d])
    std::vector<uint8_t> dirty;        // size K
    BBox bbox{0, 0, 0, 0};
    bool bbox_dirty = true;
    int live_count = 0;

    void init(const UniformGrid& g, const Poly& base_cell, i64 half_side_r) {
        const int K = g.K;
        polys.resize(K);
        h.assign(K, std::vector<i128>(4 * K, 0));
        dirty.assign(K, 1);
        live_count = 0;
        for (int b = 0; b < K; ++b) {
            i64 lim = half_side_r - g.wall_hw[b];
            polys[b] = clip_box(base_cell, -lim, lim, -lim, lim);
            if (!polys[b].empty()) ++live_count;
        }
        bbox_dirty = true;
    }

    void ensure_bbox() {
        if (!bbox_dirty) return;
        bool first = true;
        for (const Poly& p : polys) {
            if (p.empty()) continue;
            BBox bi = poly_bbox(p);
            if (first) {
                bbox = bi;
                first = false;
            } else {
                if (bi.xmin < bbox.xmin) bbox.xmin = bi.xmin;
                if (bi.xmax > bbox.xmax) bbox.xmax = bi.xmax;
                if (bi.ymin < bbox.ymin) bbox.ymin = bi.ymin;
                if (bi.ymax > bbox.ymax) bbox.ymax = bi.ymax;
            }
        }
        bbox_dirty = false;
    }

    void ensure_cache(const UniformGrid& g) {
        const int K = g.K;
        const int D = 4 * K;
        for (int b = 0; b < K; ++b) {
            if (polys[b].empty() || !dirty[b]) continue;
            auto& hb = h[b];
            for (int d = 0; d < D; ++d) {
                hb[d] = max_dot(polys[b], g.dirs[d].x, g.dirs[d].y);
            }
            dirty[b] = 0;
        }
    }
};

// Propagate uniform-grid state of M squares for up to max_sweeps.
// Returns true if any square becomes empty (excluded!).
inline bool propagate_uniform(std::vector<UniformSquare>& sqs, const UniformGrid& g,
                              int max_sweeps) {
    const int K = g.K;
    const int D = 4 * K;
    const i64 dist_skip = (g.R * 142) / 100;  // 1.42 * R > sqrt(2) * R
    const std::size_t M = sqs.size();

    // Scratch arrays reused across calls.
    std::vector<i128> prt_own_h(D);
    std::vector<int> prt_own_b(D);
    std::vector<Cut> cuts;
    cuts.reserve(D);

    for (int sw = 0; sw < max_sweeps; ++sw) {
        bool any_changed = false;
        for (std::size_t j = 0; j < M; ++j) {
            if (sqs[j].live_count == 0) return true;
            sqs[j].ensure_bbox();
            sqs[j].ensure_cache(g);

            // Precompute, for each endpoint direction d = q*K + e, which partner bins
            // own it: bin e (left endpoint) and bin (e - 1 + K) % K (right endpoint).
            // Actually, we need max over live partner bins owning d of (h[b][d] - cost(b, side, b_tgt)),
            // which depends on b_tgt! Still, only 2 bins (b_left = e, b_right = (e-1+K)%K) own d!
            for (std::size_t i = 0; i < M; ++i) {
                if (i == j) continue;
                if (sqs[i].live_count == 0) return true;
                sqs[i].ensure_bbox();
                const BBox& bi = sqs[i].bbox;
                const BBox& bj = sqs[j].bbox;
                if (bi.xmin - bj.xmax > dist_skip || bj.xmin - bi.xmax > dist_skip ||
                    bi.ymin - bj.ymax > dist_skip || bj.ymin - bi.ymax > dist_skip) {
                    continue;
                }
                sqs[i].ensure_cache(g);

                // For each live bin b1 of target i:
                for (int b1 = 0; b1 < K; ++b1) {
                    if (sqs[i].polys[b1].empty()) continue;
                    const auto& hi = sqs[i].h[b1];

                    cuts.clear();
                    bool covers_all = false;

                    // 1) Target i owns its 8 endpoint directions:
                    //    left endpoint:  d = q*K + b1        (side = 0)
                    //    right endpoint: d = (q*K + b1 + 1) % D (side = 1)
                    for (int side = 0; side < 2 && !covers_all; ++side) {
                        const i128* cost_row = &g.cost_rn[(b1 * 2 + side) * K];
                        for (int q = 0; q < 4; ++q) {
                            int d = (q * K + b1 + side) % D;
                            i128 best_rhs = std::numeric_limits<i128>::min();
                            for (int b2 = 0; b2 < K; ++b2) {
                                if (sqs[j].polys[b2].empty()) continue;
                                i128 rhs = sqs[j].h[b2][d] - cost_row[b2];
                                if (rhs > best_rhs) best_rhs = rhs;
                            }
                            if (hi[d] <= best_rhs) { covers_all = true; break; }
                            int opp = (d + 2 * K) % D;
                            if (-hi[opp] <= best_rhs) {
                                cuts.push_back({g.dirs[d].x, g.dirs[d].y, best_rhs});
                            }
                        }
                    }
                    if (covers_all) continue;

                    // 2) Partner j owns direction d = q*K + e.
                    //    Partner bin b_L = e has d as its left endpoint (side = 0).
                    //    Partner bin b_R = (e + K - 1) % K has d as its right endpoint (side = 1).
                    for (int e = 0; e < K && !covers_all; ++e) {
                        int bL = e;
                        int bR = (e == 0) ? (K - 1) : (e - 1);
                        bool liveL = !sqs[j].polys[bL].empty();
                        bool liveR = !sqs[j].polys[bR].empty();
                        if (!liveL && !liveR) continue;
                        i128 cL = liveL ? g.cost_rn[(bL * 2 + 0) * K + b1] : 0;
                        i128 cR = liveR ? g.cost_rn[(bR * 2 + 1) * K + b1] : 0;
                        for (int q = 0; q < 4; ++q) {
                            int d = q * K + e;
                            i128 best_rhs = std::numeric_limits<i128>::min();
                            if (liveL) {
                                i128 rhs = sqs[j].h[bL][d] - cL;
                                if (rhs > best_rhs) best_rhs = rhs;
                            }
                            if (liveR) {
                                i128 rhs = sqs[j].h[bR][d] - cR;
                                if (rhs > best_rhs) best_rhs = rhs;
                            }
                            if (hi[d] <= best_rhs) { covers_all = true; break; }
                            int opp = (d + 2 * K) % D;
                            if (-hi[opp] <= best_rhs) {
                                cuts.push_back({g.dirs[d].x, g.dirs[d].y, best_rhs});
                            }
                        }
                    }
                    if (covers_all) continue;

                    Poly clipped = clip_union(sqs[i].polys[b1], cuts);
                    if (clipped != sqs[i].polys[b1]) {
                        any_changed = true;
                        sqs[i].polys[b1] = std::move(clipped);
                        sqs[i].dirty[b1] = 1;
                        sqs[i].bbox_dirty = true;
                        if (sqs[i].polys[b1].empty()) {
                            --sqs[i].live_count;
                            if (sqs[i].live_count == 0) return true;
                        }
                    }
                }
            }
        }
        if (!any_changed) return false;
    }
    return false;
}

}  // namespace w1
