// Clean-room C++17 exact __int128 weighted-area / point+segment+rectangle
// measure-cover verifier framework for Issue #1261 (s(190) = 14).
//
// Written and frozen BEFORE cloning or inspecting any file of
// pj-mathematician/square-packing-proofs@3a9d064145b0b6581220d46845547bed0fd43ee0.
//
// Mathematics:
//   Let mu be a finite nonnegative Borel measure on [0, L]^2 consisting of:
//     - point atoms (x_i, y_i) of integer weight w_i > 0,
//     - axis-parallel line segments of integer linear density w_i > 0,
//     - axis-parallel rectangles [x0, x1] x [y0, y1] of integer area density w_i > 0.
//   If every closed unit square Q(cx, cy, theta) subset [0, L]^2 satisfies mu(Q) >= T
//   and n * T > mu([0, L]^2) = M, then no packing of n unit squares with pairwise
//   disjoint interiors fits in [0, s]^2 for any s < L: rescaling [0, s]^2 by L/s > 1
//   turns the n open unit squares into n pairwise disjoint open squares of side L/s > 1
//   in (0, L)^2, each containing a closed unit square Q_i subset [0, L]^2; pairwise
//   disjointness of the Q_i gives n * T <= sum mu(Q_i) <= M, contradiction.
//
// Exact arithmetic:
//   Orientation theta in [0, pi/2] is parameterized rationally via t = tan(theta/2) in [0, 1]:
//     cos(theta) = (1 - t^2) / (1 + t^2),  sin(theta) = 2t / (1 + t^2).
//   Every pose box [alpha0, alpha1] x [beta0, beta1] x [t0, t1] subset [0, 1]^3 maps to
//   valid poses in [0, L]^2 via cx = R(t) + alpha * (L - 2*R(t)), cy = R(t) + beta * (L - 2*R(t)),
//   where R(t) = (cos(theta) + sin(theta)) / 2.
//   All lower bounds and counterexample evaluations use exact __int128 rationals.

#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {

using i128 = __int128_t;

i128 abs128(i128 x) { return x < 0 ? -x : x; }

i128 gcd128(i128 a, i128 b) {
    a = abs128(a);
    b = abs128(b);
    while (b != 0) {
        i128 t = a % b;
        a = b;
        b = t;
    }
    return a == 0 ? 1 : a;
}

std::string to_string128(i128 x) {
    if (x == 0) return "0";
    bool neg = x < 0;
    if (neg) x = -x;
    std::string s;
    while (x > 0) {
        s.push_back(static_cast<char>('0' + static_cast<int>(x % 10)));
        x /= 10;
    }
    if (neg) s.push_back('-');
    std::reverse(s.begin(), s.end());
    return s;
}

struct Rat {
    i128 p = 0;
    i128 q = 1;  // always > 0

    Rat() = default;
    Rat(i128 num, i128 den = 1) {
        assert(den != 0);
        if (den < 0) {
            num = -num;
            den = -den;
        }
        i128 g = gcd128(num, den);
        p = num / g;
        q = den / g;
    }

    static Rat from_i64(int64_t num, int64_t den = 1) { return Rat(num, den); }

    Rat operator-() const { return Rat(-p, q); }
    Rat operator+(const Rat& o) const {
        i128 g = gcd128(q, o.q);
        return Rat(p * (o.q / g) + o.p * (q / g), (q / g) * o.q);
    }
    Rat operator-(const Rat& o) const {
        i128 g = gcd128(q, o.q);
        return Rat(p * (o.q / g) - o.p * (q / g), (q / g) * o.q);
    }
    Rat operator*(const Rat& o) const {
        i128 g1 = gcd128(p, o.q);
        i128 g2 = gcd128(o.p, q);
        return Rat((p / g1) * (o.p / g2), (q / g2) * (o.q / g1));
    }
    Rat operator/(const Rat& o) const {
        assert(o.p != 0);
        return (*this) * Rat(o.q, o.p);
    }

    bool operator==(const Rat& o) const { return p == o.p && q == o.q; }
    bool operator<(const Rat& o) const { return p * o.q < o.p * q; }
    bool operator<=(const Rat& o) const { return p * o.q <= o.p * q; }
    bool operator>(const Rat& o) const { return o < *this; }
    bool operator>=(const Rat& o) const { return o <= *this; }

    Rat abs() const { return p < 0 ? Rat(-p, q) : *this; }

    // Exact sound downward rounding: returns k/D <= *this
    Rat floor_to(i128 D) const {
        i128 num = p * D;
        i128 k = num / q;
        if (num < 0 && (num % q) != 0) --k;
        return Rat(k, D);
    }

    // Exact sound upward rounding: returns k/D >= *this
    Rat ceil_to(i128 D) const {
        i128 num = p * D;
        i128 k = num / q;
        if (num > 0 && (num % q) != 0) ++k;
        return Rat(k, D);
    }

    std::string str() const {
        if (q == 1) return to_string128(p);
        return to_string128(p) + "/" + to_string128(q);
    }
};

struct Iv {
    Rat lo, hi;
    Iv(Rat a, Rat b) : lo(a), hi(b) { assert(lo <= hi); }
    explicit Iv(Rat a) : lo(a), hi(a) {}

    Iv operator+(const Iv& o) const { return Iv(lo + o.lo, hi + o.hi); }
    Iv operator-(const Iv& o) const { return Iv(lo - o.hi, hi - o.lo); }
    Iv operator*(const Iv& o) const {
        Rat p1 = lo * o.lo, p2 = lo * o.hi, p3 = hi * o.lo, p4 = hi * o.hi;
        return Iv(std::min({p1, p2, p3, p4}), std::max({p1, p2, p3, p4}));
    }
    Rat max_abs() const { return std::max(lo.abs(), hi.abs()); }
};

struct Atom {
    Rat x, y;
    i128 weight;
};

struct Segment {
    bool horizontal;  // true: y = pos, x in [a, b]; false: x = pos, y in [a, b]
    Rat pos, a, b;
    i128 density;  // linear weight density
};

struct Rect {
    Rat x0, x1, y0, y1;
    i128 density;  // area weight density
};

struct MeasureSpec {
    int n = 0;
    Rat L = Rat(1, 1);
    Rat threshold = Rat(0, 1);
    Rat declared_total_mass = Rat(0, 1);
    bool use_d4_symmetry = true;  // if true, checks t in [0, 1] only up to pi/4? No: default [0, 1] covers [0, pi/2]
    std::vector<Atom> atoms;
    std::vector<Segment> segments;
    std::vector<Rect> rects;

    Rat compute_total_mass() const {
        Rat m(0, 1);
        for (const auto& a : atoms) {
            if (Rat(0) <= a.x && a.x <= L && Rat(0) <= a.y && a.y <= L) {
                m = m + Rat(a.weight, 1);
            }
        }
        for (const auto& s : segments) {
            m = m + Rat(s.density, 1) * (s.b - s.a);
        }
        for (const auto& r : rects) {
            m = m + Rat(r.density, 1) * (r.x1 - r.x0) * (r.y1 - r.y0);
        }
        return m;
    }
};

Rat cos_t(const Rat& t) {
    Rat t2 = t * t;
    return (Rat(1) - t2) / (Rat(1) + t2);
}

Rat sin_t(const Rat& t) {
    Rat t2 = t * t;
    return (Rat(2) * t) / (Rat(1) + t2);
}

Rat half_extent_t(const Rat& t) { return (cos_t(t) + sin_t(t)) * Rat(1, 2); }

// Exact polygon clipping of an axis-aligned rectangle against a half-plane a*x + b*y <= rhs.
struct Pt {
    Rat x, y;
};

std::vector<Pt> clip_halfplane(const std::vector<Pt>& poly, const Rat& a, const Rat& b,
                               const Rat& rhs) {
    if (poly.empty()) return {};
    std::vector<Pt> out;
    size_t m = poly.size();
    for (size_t i = 0; i < m; ++i) {
        const Pt& P = poly[i];
        const Pt& Q = poly[(i + 1) % m];
        Rat vP = a * P.x + b * P.y - rhs;
        Rat vQ = a * Q.x + b * Q.y - rhs;
        bool inP = vP <= Rat(0);
        bool inQ = vQ <= Rat(0);
        if (inP && inQ) {
            out.push_back(Q);
        } else if (inP && !inQ) {
            Rat lam = vP / (vP - vQ);
            out.push_back(Pt{P.x + (Q.x - P.x) * lam, P.y + (Q.y - P.y) * lam});
        } else if (!inP && inQ) {
            Rat lam = vP / (vP - vQ);
            out.push_back(Pt{P.x + (Q.x - P.x) * lam, P.y + (Q.y - P.y) * lam});
            out.push_back(Q);
        }
    }
    return out;
}

Rat polygon_area(const std::vector<Pt>& poly) {
    if (poly.size() < 3) return Rat(0);
    Rat sum(0);
    size_t m = poly.size();
    for (size_t i = 0; i < m; ++i) {
        const Pt& P = poly[i];
        const Pt& Q = poly[(i + 1) % m];
        sum = sum + (P.x * Q.y - Q.x * P.y);
    }
    return sum.abs() * Rat(1, 2);
}

// Exact length of intersection of segment with closed square Q(cx, cy, c, s, half_side h).
Rat segment_in_square_len(const Segment& seg, const Rat& cx, const Rat& cy, const Rat& c,
                          const Rat& s, const Rat& h) {
    if (h < Rat(0)) return Rat(0);
    // Parameterize segment as (x(tau), y(tau)), tau in [a, b]:
    // horizontal: x = tau, y = pos => dx = tau - cx, dy = pos - cy
    // vertical:   x = pos, y = tau => dx = pos - cx, dy = tau - cy
    Rat lo = seg.a;
    Rat hi = seg.b;
    auto constrain = [&](const Rat& coeff, const Rat& const_term, const Rat& bound) -> bool {
        // -bound <= coeff * tau + const_term <= bound
        if (coeff == Rat(0)) {
            return const_term.abs() <= bound;
        }
        Rat r1 = (-bound - const_term) / coeff;
        Rat r2 = (bound - const_term) / coeff;
        if (r1 > r2) std::swap(r1, r2);
        if (r1 > lo) lo = r1;
        if (r2 < hi) hi = r2;
        return lo <= hi;
    };

    if (seg.horizontal) {
        Rat dy = seg.pos - cy;
        // u = c * tau + (-c * cx + s * dy)
        if (!constrain(c, -c * cx + s * dy, h)) return Rat(0);
        // v = -s * tau + (s * cx + c * dy)
        if (!constrain(-s, s * cx + c * dy, h)) return Rat(0);
    } else {
        Rat dx = seg.pos - cx;
        // u = s * tau + (c * dx - s * cy)
        if (!constrain(s, c * dx - s * cy, h)) return Rat(0);
        // v = c * tau + (-s * dx - c * cy)
        if (!constrain(c, -s * dx - c * cy, h)) return Rat(0);
    }
    return hi > lo ? (hi - lo) : Rat(0);
}

Rat rect_in_square_area(const Rect& r, const Rat& cx, const Rat& cy, const Rat& c, const Rat& s,
                        const Rat& h) {
    if (h <= Rat(0)) return Rat(0);
    std::vector<Pt> poly = {{r.x0, r.y0}, {r.x1, r.y0}, {r.x1, r.y1}, {r.x0, r.y1}};
    // c*(x - cx) + s*(y - cy) <= h  <=>  c*x + s*y <= h + c*cx + s*cy
    poly = clip_halfplane(poly, c, s, h + c * cx + s * cy);
    poly = clip_halfplane(poly, -c, -s, h - c * cx - s * cy);
    // -s*(x - cx) + c*(y - cy) <= h <=> -s*x + c*y <= h - s*cx + c*cy
    poly = clip_halfplane(poly, -s, c, h - s * cx + c * cy);
    poly = clip_halfplane(poly, s, -c, h + s * cx - c * cy);
    return polygon_area(poly);
}

// Exact mass of a closed (or open, if strict_open=true) unit square at exact pose (cx, cy, t).
Rat exact_pose_mass(const MeasureSpec& spec, const Rat& cx, const Rat& cy, const Rat& t,
                    bool strict_open = false) {
    Rat c = cos_t(t);
    Rat s = sin_t(t);
    Rat h(1, 2);
    Rat total(0);
    for (const auto& a : spec.atoms) {
        Rat dx = a.x - cx;
        Rat dy = a.y - cy;
        Rat u = (c * dx + s * dy).abs();
        Rat v = (-s * dx + c * dy).abs();
        bool inside = strict_open ? (u < h && v < h) : (u <= h && v <= h);
        if (inside) total = total + Rat(a.weight, 1);
    }
    for (const auto& seg : spec.segments) {
        if (strict_open) {
            // Open square misses a boundary line segment if the segment lies on a boundary edge,
            // i.e., if the orthogonal distance from center to the line equals 1/2.
            // For axis-aligned open square (t=0), horizontal seg at y=cy+-1/2 or vertical at x=cx+-1/2 gives 0.
            if (t == Rat(0)) {
                if (seg.horizontal && (seg.pos - cy).abs() == h) continue;
                if (!seg.horizontal && (seg.pos - cx).abs() == h) continue;
            }
        }
        total = total + Rat(seg.density, 1) * segment_in_square_len(seg, cx, cy, c, s, h);
    }
    for (const auto& r : spec.rects) {
        total = total + Rat(r.density, 1) * rect_in_square_area(r, cx, cy, c, s, h);
    }
    return total;
}

struct PoseBox {
    Rat a0, a1;  // normalized alpha in [0, 1]
    Rat b0, b1;  // normalized beta in [0, 1]
    Rat t0, t1;  // t = tan(theta/2) in [0, 1]
    int depth = 0;
};

struct VerifyResult {
    bool accepted = false;
    bool global_margin_ok = false;
    Rat computed_total_mass;
    uint64_t boxes_checked = 0;
    uint64_t boxes_certified = 0;
    bool has_counterexample = false;
    Rat ce_cx, ce_cy, ce_t, ce_mass;
    std::string reason;
};

// Exact guaranteed lower bound on mu(Q(alpha, beta, t)) for ALL (alpha, beta, t) in box.
Rat box_mass_lower_bound(const MeasureSpec& spec, const PoseBox& box) {
    Rat c_lo = cos_t(box.t1);
    Rat c_hi = cos_t(box.t0);
    Rat s_lo = sin_t(box.t0);
    Rat s_hi = sin_t(box.t1);

    // Exact range of R(t) on [t0, t1]: R(t) is unimodal with max at sqrt(2)-1 (~0.41421356).
    // Sound outer enclosure of R(t):
    //   R_lo = min(R(t0), R(t1)) (exact minimum since R is concave/unimodal on [0, 1])
    //   R_hi = (c_hi + s_hi) / 2 (sound upper bound, tight as t1-t0 -> 0)
    Rat R0 = half_extent_t(box.t0);
    Rat R1 = half_extent_t(box.t1);
    Rat R_lo = std::min(R0, R1);
    Rat R_hi = (c_hi + s_hi) * Rat(1, 2);
    // Also R(t) <= 1/sqrt(2) < 70710679/100000000 is true, and R_hi <= (c_hi+s_hi)/2 is exact sound.
    if (R_hi * Rat(2) > spec.L) {
        // Sound clamp if L >= sqrt(2): for small boxes R_hi <= L/2.
    }

    Iv iv_c(c_lo, c_hi);
    Iv iv_s(s_lo, s_hi);
    Iv iv_R(R_lo, R_hi);
    Iv iv_alpha(box.a0, box.a1);
    Iv iv_beta(box.b0, box.b1);

    // cx = R + alpha * (L - 2*R) = alpha * L + (1 - 2*alpha) * R
    Iv iv_1m2a(Rat(1) - Rat(2) * box.a1, Rat(1) - Rat(2) * box.a0);
    Iv iv_1m2b(Rat(1) - Rat(2) * box.b1, Rat(1) - Rat(2) * box.b0);
    Iv iv_cx = Iv(box.a0 * spec.L, box.a1 * spec.L) + iv_1m2a * iv_R;
    Iv iv_cy = Iv(box.b0 * spec.L, box.b1 * spec.L) + iv_1m2b * iv_R;

    Rat lb(0);

    // 1. Atoms: check exact interval containment (with special algebraic identity if atom is center (L/2, L/2)).
    Rat half(1, 2);
    for (const auto& atom : spec.atoms) {
        bool guaranteed = false;
        // Special exact check when atom == (L/2, L/2) and L == 2:
        // 1 - cx = (1 - 2*alpha)*(1 - R), so |u| <= (1 - R)*(c + s) = 2*R*(1 - R) <= 1/2 always!
        if (spec.L == Rat(2) && atom.x == Rat(1) && atom.y == Rat(1)) {
            guaranteed = true;
        } else {
            Iv dx = Iv(atom.x) - iv_cx;
            Iv dy = Iv(atom.y) - iv_cy;
            Iv u = iv_c * dx + iv_s * dy;
            Iv v = (Iv(Rat(0)) - iv_s) * dx + iv_c * dy;
            if (u.max_abs() <= half && v.max_abs() <= half) {
                guaranteed = true;
            }
        }
        if (guaranteed) lb = lb + Rat(atom.weight, 1);
    }

    // 2. Segments & rectangles: exact Minkowski-shrunk inner closed square Q_in subset Q(pose)
    // for EVERY pose in the box. Sound outward rounding of (iv_cx, iv_cy) and downward rounding
    // of h_in keeps denominators bounded in __int128 without weakening mathematical soundness.
    if (!spec.segments.empty() || !spec.rects.empty()) {
        const i128 D = 4096;
        Rat cx_lo = iv_cx.lo.floor_to(D);
        Rat cx_hi = iv_cx.hi.ceil_to(D);
        Rat cy_lo = iv_cy.lo.floor_to(D);
        Rat cy_hi = iv_cy.hi.ceil_to(D);
        Rat xm = (cx_lo + cx_hi) * Rat(1, 2);
        Rat ym = (cy_lo + cy_hi) * Rat(1, 2);
        Rat dx_half = (cx_hi - cx_lo) * Rat(1, 2);
        Rat dy_half = (cy_hi - cy_lo) * Rat(1, 2);

        Rat tm = ((box.t0 + box.t1) * Rat(1, 2)).floor_to(256);
        if (tm < box.t0) tm = box.t0;
        if (tm > box.t1) tm = box.t1;
        Rat cm = cos_t(tm);
        Rat sm = sin_t(tm);

        // Exact max |sin(theta - theta_m)| on [t0, t1] occurs at endpoints:
        Rat dsin1 = (sin_t(box.t1) * cm - cos_t(box.t1) * sm).abs();
        Rat dsin0 = (sm * cos_t(box.t0) - cm * sin_t(box.t0)).abs();
        Rat dsin = std::max(dsin0, dsin1).ceil_to(D);

        Rat shift = std::max(c_hi.ceil_to(D) * dx_half + s_hi.ceil_to(D) * dy_half,
                             s_hi.ceil_to(D) * dx_half + c_hi.ceil_to(D) * dy_half)
                        .ceil_to(D);
        Rat numer = half - shift;
        if (numer > Rat(0)) {
            Rat h_in = (numer / (Rat(1) + dsin)).floor_to(D);
            if (h_in > Rat(0)) {
                for (const auto& seg : spec.segments) {
                    lb = lb + Rat(seg.density, 1) *
                                  segment_in_square_len(seg, xm, ym, cm, sm, h_in);
                }
                for (const auto& r : spec.rects) {
                    lb = lb + Rat(r.density, 1) * rect_in_square_area(r, xm, ym, cm, sm, h_in);
                }
            }
        }
    }

    return lb;
}

VerifyResult verify_cover(const MeasureSpec& spec, uint64_t max_boxes = 200000, int max_depth = 30) {
    VerifyResult res;
    res.computed_total_mass = spec.compute_total_mass();
    res.global_margin_ok = (Rat(spec.n, 1) * spec.threshold > res.computed_total_mass);
    if (!res.global_margin_ok) {
        res.accepted = false;
        res.reason = "global exclusion margin failed: n * T <= computed_total_mass";
        return res;
    }

    // Cover t in [0, 1] (theta in [0, pi/2], covering ALL orientations of a square by 90-deg symmetry).
    std::vector<PoseBox> stack;
    stack.push_back(PoseBox{Rat(0), Rat(1), Rat(0), Rat(1), Rat(0), Rat(1), 0});

    while (!stack.empty()) {
        PoseBox b = stack.back();
        stack.pop_back();
        ++res.boxes_checked;

        Rat lb = box_mass_lower_bound(spec, b);
        if (lb >= spec.threshold) {
            ++res.boxes_certified;
            continue;
        }

        // Check midpoint exact pose for immediate counterexample refutation:
        Rat tm = (b.t0 + b.t1) * Rat(1, 2);
        Rat Rm = half_extent_t(tm);
        Rat am = (b.a0 + b.a1) * Rat(1, 2);
        Rat bm = (b.b0 + b.b1) * Rat(1, 2);
        Rat cxm = Rm + am * (spec.L - Rat(2) * Rm);
        Rat cym = Rm + bm * (spec.L - Rat(2) * Rm);
        Rat exact_m = exact_pose_mass(spec, cxm, cym, tm, false);
        if (exact_m < spec.threshold) {
            res.accepted = false;
            res.has_counterexample = true;
            res.ce_cx = cxm;
            res.ce_cy = cym;
            res.ce_t = tm;
            res.ce_mass = exact_m;
            res.reason = "counterexample pose found with exact mass < threshold";
            return res;
        }

        if (b.depth >= max_depth || res.boxes_checked >= max_boxes) {
            res.accepted = false;
            res.reason = "box or depth budget exceeded without full certification";
            return res;
        }

        // Split along widest axis (alpha, beta, or t)
        Rat wa = b.a1 - b.a0;
        Rat wb = b.b1 - b.b0;
        Rat wt = b.t1 - b.t0;
        if (wa >= wb && wa >= wt) {
            stack.push_back(PoseBox{b.a0, am, b.b0, b.b1, b.t0, b.t1, b.depth + 1});
            stack.push_back(PoseBox{am, b.a1, b.b0, b.b1, b.t0, b.t1, b.depth + 1});
        } else if (wb >= wa && wb >= wt) {
            stack.push_back(PoseBox{b.a0, b.a1, b.b0, bm, b.t0, b.t1, b.depth + 1});
            stack.push_back(PoseBox{b.a0, b.a1, bm, b.b1, b.t0, b.t1, b.depth + 1});
        } else {
            stack.push_back(PoseBox{b.a0, b.a1, b.b0, b.b1, b.t0, tm, b.depth + 1});
            stack.push_back(PoseBox{b.a0, b.a1, b.b0, b.b1, tm, b.t1, b.depth + 1});
        }
    }

    res.accepted = true;
    res.reason = "100% of closed unit-square poses in [0, L]^2 certified >= threshold";
    return res;
}

int run_selftest(const std::string& out_path) {
    // K0-4a: Toy exact theorem s(2) = 2 via single atom at (1, 1) in [0, 2]^2
    MeasureSpec s2_valid;
    s2_valid.n = 2;
    s2_valid.L = Rat(2);
    s2_valid.threshold = Rat(1);
    s2_valid.declared_total_mass = Rat(1);
    s2_valid.atoms.push_back(Atom{Rat(1), Rat(1), 1});
    auto r4a = verify_cover(s2_valid);
    // Check open grid squares (0,1)^2 and (1,2)^2 capture mass 0 < T
    Rat open_q1 = exact_pose_mass(s2_valid, Rat(1, 2), Rat(1, 2), Rat(0), true);
    Rat open_q2 = exact_pose_mass(s2_valid, Rat(3, 2), Rat(3, 2), Rat(0), true);
    bool ok4a = r4a.accepted && (open_q1 == Rat(0)) && (open_q2 == Rat(0));

    // K0-4b: Raise threshold T from 1 to 2 -> MUST REFUSE
    MeasureSpec s2_bad_T = s2_valid;
    s2_bad_T.threshold = Rat(2);
    // Still has n*T = 4 > 1, so refusal must come from pose counterexample!
    auto r4b = verify_cover(s2_bad_T);
    bool ok4b = (!r4b.accepted) && r4b.has_counterexample && (r4b.ce_mass < s2_bad_T.threshold);

    // K0-4c: Enlarge side L from 2 to 2 + 1/100 = 201/100 -> MUST REFUSE with counterexample
    MeasureSpec s2_bad_L = s2_valid;
    s2_bad_L.L = Rat(201, 100);
    auto r4c = verify_cover(s2_bad_L);
    bool ok4c = (!r4c.accepted) && r4c.has_counterexample && (r4c.ce_mass == Rat(0));

    // K0-4d: Mixed 1D segment + 2D rectangle measure on [0, 2]^2:
    //   Take uniform area density 100 on [0, 2]^2 (total mass 400; every unit square captures exact area 1 -> mass 100)
    //   plus horizontal segment y = 1, x in [0, 2] of density 10 (total mass 20).
    //   Total mass M = 420. Every closed unit square captures >= 100 (from area).
    //   Test valid threshold T = 100 with n = 5 (5*100 = 500 > 420 -> valid exclusion of 5 squares in [0, 2]^2!)
    //   and mutant threshold T = 101 (since a square centered at (1/2, 1/2) at t=0 has segment overlap length 1?
    //   Wait: at t=0, [0,1]^2 covers [0,1]x{1} of length 1 (mass 110); a tilted square at center (1/2, 1/2)
    //   or in [0, 2.5]^2 with center (1/2, 1/2) misses y=1 completely -> mass 100 < 101!)
    MeasureSpec mixed_valid;
    mixed_valid.n = 6;
    mixed_valid.L = Rat(2);
    mixed_valid.threshold = Rat(75);  // 6*75 = 450 > 420; every unit square has area 1 -> mass >= 100 > 75
    mixed_valid.declared_total_mass = Rat(420);
    // Split [0,2]^2 into two rectangles so every pose exercises exact polygon clipping across x=1:
    mixed_valid.rects.push_back(Rect{Rat(0), Rat(1), Rat(0), Rat(2), 100});
    mixed_valid.rects.push_back(Rect{Rat(1), Rat(2), Rat(0), Rat(2), 100});
    mixed_valid.segments.push_back(Segment{true, Rat(1), Rat(0), Rat(2), 10});
    auto r4d_valid = verify_cover(mixed_valid, 200000, 30);

    // Mutant: enlarge side to L = 3 with rects still only on [0, 2]^2 -> square near [2, 3]^2 has mass < 75
    MeasureSpec mixed_mutant = mixed_valid;
    mixed_mutant.L = Rat(3);
    auto r4d_mutant = verify_cover(mixed_mutant, 200000, 30);
    bool ok4d = r4d_valid.accepted && (!r4d_mutant.accepted) && r4d_mutant.has_counterexample;

    bool all_ok = ok4a && ok4b && ok4c && ok4d;

    std::ostringstream oss;
    oss << "{\n"
        << "  \"all_passed\": " << (all_ok ? "true" : "false") << ",\n"
        << "  \"controls\": {\n"
        << "    \"K0-4a\": {\n"
        << "      \"expected\": \"ACCEPTED\",\n"
        << "      \"passed\": " << (ok4a ? "true" : "false") << ",\n"
        << "      \"boxes_checked\": " << r4a.boxes_checked << ",\n"
        << "      \"open_grid_mass_q1\": \"" << open_q1.str() << "\",\n"
        << "      \"open_grid_mass_q2\": \"" << open_q2.str() << "\"\n"
        << "    },\n"
        << "    \"K0-4b\": {\n"
        << "      \"expected\": \"REFUSED\",\n"
        << "      \"passed\": " << (ok4b ? "true" : "false") << ",\n"
        << "      \"boxes_checked\": " << r4b.boxes_checked << ",\n"
        << "      \"counterexample_mass\": \"" << r4b.ce_mass.str() << "\"\n"
        << "    },\n"
        << "    \"K0-4c\": {\n"
        << "      \"expected\": \"REFUSED\",\n"
        << "      \"passed\": " << (ok4c ? "true" : "false") << ",\n"
        << "      \"boxes_checked\": " << r4c.boxes_checked << ",\n"
        << "      \"counterexample_pose\": [\"" << r4c.ce_cx.str() << "\", \"" << r4c.ce_cy.str()
        << "\", \"" << r4c.ce_t.str() << "\"],\n"
        << "      \"counterexample_mass\": \"" << r4c.ce_mass.str() << "\"\n"
        << "    },\n"
        << "    \"K0-4d\": {\n"
        << "      \"expected\": \"ACCEPTED_VALID_REFUSED_MUTANT\",\n"
        << "      \"passed\": " << (ok4d ? "true" : "false") << ",\n"
        << "      \"valid_boxes_checked\": " << r4d_valid.boxes_checked << ",\n"
        << "      \"mutant_boxes_checked\": " << r4d_mutant.boxes_checked << ",\n"
        << "      \"mutant_counterexample_mass\": \"" << r4d_mutant.ce_mass.str() << "\"\n"
        << "    }\n"
        << "  }\n"
        << "}\n";

    std::string out_str = oss.str();
    if (!out_path.empty()) {
        std::ofstream f(out_path);
        f << out_str;
    }
    std::cout << out_str;
    return all_ok ? 0 : 1;
}

}  // namespace

int main(int argc, char** argv) {
    std::string mode = (argc >= 2) ? argv[1] : "selftest";
    std::string out_path;
    for (int i = 2; i < argc; ++i) {
        if (std::string(argv[i]) == "--out" && i + 1 < argc) {
            out_path = argv[++i];
        }
    }
    if (mode == "selftest") {
        return run_selftest(out_path);
    }
    std::cerr << "Unknown mode: " << mode << "\n";
    return 2;
}
