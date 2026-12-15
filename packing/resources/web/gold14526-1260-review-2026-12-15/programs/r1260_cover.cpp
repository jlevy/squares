// Clean-room C++17 exact __int128 whole-board rectangle-measure verifier for #1260.
// Written strictly blind BEFORE downloading or inspecting squares28-proof.zip or any producer code.
//
// Mathematical basis:
// Given a D4-invariant rectangle measure on [0, L]^2 with total mass < N:
// Every unit square in [0, L]^2 has a D4 image with center (cx, cy) in [L/2, L - h(t)]^2
// and half-angle tangent t = tan(theta/2) in [0, sqrt(2) - 1].
// For a pose box B = [X0, X1] x [Y0, Y1] x [T0, T1] (coordinates in units of Sx,
// tangents in units of St = 10^9):
// 1. Choose integers cn > 0, sn >= 0 with cn^2 + sn^2 >= D^2 (D = 2^22).
//    Then u_hat = (cn, sn) / sqrt(cn^2 + sn^2), v_hat = (-sn, cn) / sqrt(cn^2 + sn^2)
//    form an exact orthonormal frame with angle theta_hat.
// 2. Exact upper bound on sin|theta - theta_hat| over [T0, T1] from the two endpoints
//    T0, T1 using exact __int128 rational arithmetic (no float trig).
// 3. Exact lower-bound rotated rectangle K(B) = { |U_tilde| <= Hu, |V_tilde| <= Hv }
//    provably satisfies K(B) subseteq T(cx, cy, t) for ALL (cx, cy, t) in B.
// 4. For each axis-aligned rectangle R = [Xa, Xb] x [Yc, Yd]:
//    area(R cap K) >= max(0, area(R) - sum_{j=1..4} area(R \ P_j)),
//    where each half-plane loss is bounded strictly ABOVE in exact __int128 arithmetic.
// 5. Rectangles completely inside K(B) are banked permanently into guaranteed_mass for all
//    descendants of B; rectangles outside the outer envelope of B are pruned from active.
// 6. All bit-widths are asserted at startup so signed __int128 overflow is impossible.

#include <algorithm>
#include <atomic>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <thread>
#include <vector>

using i64 = std::int64_t;
using i128 = __int128_t;

static constexpr i64 ST = 1000000000LL;        // 10^9 tangent scale
static constexpr i64 T_MAX_COVER = 414213563LL; // (10^9 + 414213563)^2 > 2 * 10^18
static constexpr i64 D_TRIG = (1LL << 22);     // 4,194,304
static constexpr int K_SHIFT = 30;
static constexpr i64 K_FRAC = (1LL << K_SHIFT); // 2^30

static inline i128 abs128(i128 x) { return x < 0 ? -x : x; }

static inline i128 ceil_div128(i128 a, i128 b) {
    // Requires a >= 0, b > 0.
    return (a + b - 1) / b;
}

static inline i64 ceil_shift_k(i128 x) {
    // Requires x >= 0. Returns ceil(x / 2^30).
    return static_cast<i64>((x + (static_cast<i128>(K_FRAC) - 1)) >> K_SHIFT);
}

static inline i64 ceil_shift_2k2(i128 x) {
    // Requires x >= 0. Returns ceil(x / (2 * 2^60)).
    constexpr int sh = 2 * K_SHIFT + 1;
    const i128 mask = (static_cast<i128>(1) << sh) - 1;
    return static_cast<i64>((x + mask) >> sh);
}

static inline i64 floor_shift_k2(i128 x) {
    // Requires x >= 0. Returns floor(x / 2^60).
    constexpr int sh = 2 * K_SHIFT;
    return static_cast<i64>(x >> sh);
}

static inline i64 floor_shift_2k2(i128 x) {
    // Requires x >= 0. Returns floor(x / (2 * 2^60)).
    constexpr int sh = 2 * K_SHIFT + 1;
    return static_cast<i64>(x >> sh);
}

struct Rect {
    i64 x0, y0, x1, y1;
    i64 mass;
};

struct AngleFrame {
    i64 t0, t1;
    i64 cn, sn;       // cn^2 + sn^2 >= D_TRIG^2
    i64 c_max, s_max; // upper bounds on D_TRIG * cos(theta), D_TRIG * sin(theta)
    i64 e_half;       // upper bound on (1/2) * max|sin(theta - theta_hat)| * D_TRIG * Sx
    i64 h_min;        // lower bound on h(t0) * Sx
    i64 h_max;        // upper bound on h(t1) * Sx
};

static AngleFrame make_angle_frame(i64 t0, i64 t1, i64 Sx) {
    AngleFrame f{};
    f.t0 = t0;
    f.t1 = t1;

    // Propose cn, sn from midpoint tangent (float used ONLY to propose integer cn, sn;
    // soundness is verified purely in exact __int128 below!).
    const double tm = 0.5 * (static_cast<double>(t0) + static_cast<double>(t1)) / static_cast<double>(ST);
    const double den = 1.0 + tm * tm;
    const double cm = (1.0 - tm * tm) / den;
    const double sm = (2.0 * tm) / den;
    i64 cn = static_cast<i64>(std::llround(cm * static_cast<double>(D_TRIG)));
    i64 sn = static_cast<i64>(std::llround(sm * static_cast<double>(D_TRIG)));
    if (cn < 1) cn = 1;
    if (sn < 0) sn = 0;
    while (static_cast<i128>(cn) * cn + static_cast<i128>(sn) * sn <
           static_cast<i128>(D_TRIG) * D_TRIG) {
        ++cn;
    }
    f.cn = cn;
    f.sn = sn;

    const i128 st2 = static_cast<i128>(ST) * ST;
    const i128 d0 = st2 + static_cast<i128>(t0) * t0;
    const i128 d1 = st2 + static_cast<i128>(t1) * t1;
    const i128 c0_num = st2 - static_cast<i128>(t0) * t0;
    const i128 s0_num = 2 * static_cast<i128>(ST) * t0;
    const i128 c1_num = st2 - static_cast<i128>(t1) * t1;
    const i128 s1_num = 2 * static_cast<i128>(ST) * t1;

    f.c_max = static_cast<i64>(ceil_div128(static_cast<i128>(D_TRIG) * c0_num, d0));
    f.s_max = static_cast<i64>(ceil_div128(static_cast<i128>(D_TRIG) * s1_num, d1));

    // Exact upper bound on (1/2) * |sin(theta_k - theta_hat)| * D_TRIG * Sx
    const i128 err0 = abs128(s0_num * cn - c0_num * sn);
    const i128 err1 = abs128(s1_num * cn - c1_num * sn);
    const i128 e0 = ceil_div128(err0 * Sx, 2 * d0);
    const i128 e1 = ceil_div128(err1 * Sx, 2 * d1);
    f.e_half = static_cast<i64>(e0 > e1 ? e0 : e1);

    // Exact bounds on h(t) = (1 + 2t - t^2) / (2 * (1 + t^2))
    const i128 h0_num = st2 + 2 * static_cast<i128>(ST) * t0 - static_cast<i128>(t0) * t0;
    const i128 h1_num = st2 + 2 * static_cast<i128>(ST) * t1 - static_cast<i128>(t1) * t1;
    f.h_min = static_cast<i64>((h0_num * Sx) / (2 * d0));
    f.h_max = static_cast<i64>(ceil_div128(h1_num * Sx, 2 * d1));
    return f;
}

// Exact upper bound on mass lost from rectangle with mass m due to half-plane excess s > 0,
// horizontal linear span A >= 0, vertical linear span B >= 0.
// Returns m if s >= A + B (entire rectangle excluded).
static inline i64 halfplane_loss_ub(i64 m, i64 s, i64 A, i64 B) {
    if (s <= 0) return 0;
    const i64 AB = A + B;
    if (s >= AB) return m;
    const i64 p = A < B ? A : B;
    const i64 q = A < B ? B : A;
    if (p == 0) {
        // Axis-parallel case: loss = m * s / q
        const i64 w = static_cast<i64>(ceil_div128(static_cast<i128>(s) * K_FRAC, q));
        const i64 loss = ceil_shift_k(static_cast<i128>(m) * w);
        return loss > m ? m : loss;
    }
    if (s <= p) {
        // Corner triangle: loss = m * s^2 / (2 A B)
        const i64 u = static_cast<i64>(ceil_div128(static_cast<i128>(s) * K_FRAC, A));
        const i64 v = static_cast<i64>(ceil_div128(static_cast<i128>(s) * K_FRAC, B));
        const i128 uv = static_cast<i128>(u) * v;
        const i64 loss = ceil_shift_2k2(static_cast<i128>(m) * uv);
        return loss > m ? m : loss;
    }
    if (s <= q) {
        // Trapezoid: loss = m * (2s - p) / (2q)
        const i128 num = static_cast<i128>(2 * s - p) * K_FRAC;
        const i64 w = static_cast<i64>(ceil_div128(num, static_cast<i128>(2) * q));
        const i64 loss = ceil_shift_k(static_cast<i128>(m) * w);
        return loss > m ? m : loss;
    }
    // Opposite corner remains: r = AB - s in (0, p), keep >= m * r^2 / (2 A B)
    const i64 r = AB - s;
    const i64 u_lo = static_cast<i64>((static_cast<i128>(r) * K_FRAC) / A);
    const i64 v_lo = static_cast<i64>((static_cast<i128>(r) * K_FRAC) / B);
    const i128 uv = static_cast<i128>(u_lo) * v_lo;
    const i64 keep = floor_shift_2k2(static_cast<i128>(m) * uv);
    return keep >= m ? 0 : (m - keep);
}

struct EvalResult {
    i64 lb;
    i64 newly_banked;
};

// Evaluate exact lower bound for pose box [x0, x1] x [y0, y1] under angle frame f.
// Also populates next_active with rectangles that overlap the outer envelope of B and were NOT banked.
static EvalResult eval_box(
    const std::vector<Rect>& rects,
    const std::vector<int>& active,
    std::vector<int>& next_active,
    i64 x0, i64 x1, i64 y0, i64 y1,
    const AngleFrame& f,
    i64 Sx,
    i64 banked_mass,
    i64 unit_mass
) {
    const i64 xmid = x0 + (x1 - x0) / 2;
    const i64 ymid = y0 + (y1 - y0) / 2;
    const i64 rx = std::max(x1 - xmid, xmid - x0);
    const i64 ry = std::max(y1 - ymid, ymid - y0);

    const i128 half_ds = (static_cast<i128>(D_TRIG) * Sx) / 2;
    const i128 hu128 = half_ds - static_cast<i128>(rx) * f.c_max
                               - static_cast<i128>(ry) * f.s_max - f.e_half;
    const i128 hv128 = half_ds - static_cast<i128>(rx) * f.s_max
                               - static_cast<i128>(ry) * f.c_max - f.e_half;

    const i64 env_x0 = x0 - f.h_max;
    const i64 env_x1 = x1 + f.h_max;
    const i64 env_y0 = y0 - f.h_max;
    const i64 env_y1 = y1 + f.h_max;

    next_active.clear();
    if (hu128 <= 0 || hv128 <= 0) {
        for (int idx : active) {
            const Rect& r = rects[idx];
            if (r.x1 > env_x0 && r.x0 < env_x1 && r.y1 > env_y0 && r.y0 < env_y1) {
                next_active.push_back(idx);
            }
        }
        return {banked_mass, 0};
    }

    const i64 Hu = static_cast<i64>(hu128);
    const i64 Hv = static_cast<i64>(hv128);
    const i64 cn = f.cn;
    const i64 sn = f.sn;

    // Exact outer AABB of K(B): since K(B) = {|U_tilde| <= Hu, |V_tilde| <= Hv},
    // its exact half-extents are (Hu*cn + Hv*sn)/(cn^2 + sn^2) and (Hu*sn + Hv*cn)/(cn^2 + sn^2).
    // Clipping any rectangle R to R' = R cap AABB(K) preserves R cap K identically and makes
    // the 4 half-plane cut regions pairwise disjoint (zero union-bound double-counting!).
    const i128 norm2 = static_cast<i128>(cn) * cn + static_cast<i128>(sn) * sn;
    const i64 k_rx = static_cast<i64>(ceil_div128(
        static_cast<i128>(Hu) * cn + static_cast<i128>(Hv) * sn, norm2));
    const i64 k_ry = static_cast<i64>(ceil_div128(
        static_cast<i128>(Hu) * sn + static_cast<i128>(Hv) * cn, norm2));
    const i64 kx0 = xmid - k_rx;
    const i64 kx1 = xmid + k_rx;
    const i64 ky0 = ymid - k_ry;
    const i64 ky1 = ymid + k_ry;

    i64 total = banked_mass;
    i64 newly_banked = 0;

    for (int idx : active) {
        const Rect& r = rects[idx];
        if (r.x1 <= env_x0 || r.x0 >= env_x1 || r.y1 <= env_y0 || r.y0 >= env_y1) {
            continue;
        }
        const i64 dx0 = r.x0 - xmid;
        const i64 dx1 = r.x1 - xmid;
        const i64 dy0 = r.y0 - ymid;
        const i64 dy1 = r.y1 - ymid;

        const i64 u_max = dx1 * cn + dy1 * sn;
        const i64 u_min = dx0 * cn + dy0 * sn;
        const i64 v_max = -dx0 * sn + dy1 * cn;
        const i64 v_min = -dx1 * sn + dy0 * cn;

        const i64 s1_raw = u_max - Hu;
        const i64 s2_raw = -u_min - Hu;
        const i64 s3_raw = v_max - Hv;
        const i64 s4_raw = -v_min - Hv;

        if (s1_raw <= 0 && s2_raw <= 0 && s3_raw <= 0 && s4_raw <= 0) {
            // Entire rectangle is inside K(B) -> guaranteed inside every T in B!
            total += r.mass;
            newly_banked += r.mass;
            if (total >= unit_mass) {
                return {total, newly_banked};
            }
            continue;
        }

        // Still active for potential descendants
        next_active.push_back(idx);

        // Clip r to AABB(K(B)) to eliminate corner double-counting
        const i64 cx0 = r.x0 > kx0 ? r.x0 : kx0;
        const i64 cx1 = r.x1 < kx1 ? r.x1 : kx1;
        const i64 cy0 = r.y0 > ky0 ? r.y0 : ky0;
        const i64 cy1 = r.y1 < ky1 ? r.y1 : ky1;
        if (cx1 <= cx0 || cy1 <= cy0) continue;

        i64 m_eff = r.mass;
        if (cx0 != r.x0 || cx1 != r.x1 || cy0 != r.y0 || cy1 != r.y1) {
            const i64 fx = static_cast<i64>((static_cast<i128>(cx1 - cx0) * K_FRAC) / (r.x1 - r.x0));
            const i64 fy = static_cast<i64>((static_cast<i128>(cy1 - cy0) * K_FRAC) / (r.y1 - r.y0));
            m_eff = floor_shift_k2(static_cast<i128>(r.mass) * (static_cast<i128>(fx) * fy));
            if (m_eff <= 0) continue;
        }

        const i64 cdx0 = cx0 - xmid;
        const i64 cdx1 = cx1 - xmid;
        const i64 cdy0 = cy0 - ymid;
        const i64 cdy1 = cy1 - ymid;

        const i64 s1 = (cdx1 * cn + cdy1 * sn) - Hu;
        const i64 s2 = -(cdx0 * cn + cdy0 * sn) - Hu;
        const i64 s3 = (-cdx0 * sn + cdy1 * cn) - Hv;
        const i64 s4 = -(-cdx1 * sn + cdy0 * cn) - Hv;

        const i64 cw = cx1 - cx0;
        const i64 ch = cy1 - cy0;
        const i64 Au = cw * cn;
        const i64 Bu = ch * sn;
        if (s1 >= Au + Bu || s2 >= Au + Bu) continue;
        const i64 Av = cw * sn;
        const i64 Bv = ch * cn;
        if (s3 >= Av + Bv || s4 >= Av + Bv) continue;

        i64 loss = 0;
        if (s1 > 0) {
            loss += halfplane_loss_ub(m_eff, s1, Au, Bu);
            if (loss >= m_eff) continue;
        }
        if (s2 > 0) {
            loss += halfplane_loss_ub(m_eff, s2, Au, Bu);
            if (loss >= m_eff) continue;
        }
        if (s3 > 0) {
            loss += halfplane_loss_ub(m_eff, s3, Av, Bv);
            if (loss >= m_eff) continue;
        }
        if (s4 > 0) {
            loss += halfplane_loss_ub(m_eff, s4, Av, Bv);
            if (loss >= m_eff) continue;
        }
        total += (m_eff - loss);
        if (total >= unit_mass) {
            return {total, newly_banked};
        }
    }
    return {total, newly_banked};
}

struct Stats {
    i64 nodes = 0;
    i64 leaves = 0;
    i64 pruned_infeasible = 0;
    i64 angle_splits = 0;
    i64 max_depth = 0;
    bool failed = false;
    i64 fail_x0 = 0, fail_x1 = 0, fail_y0 = 0, fail_y1 = 0, fail_t0 = 0, fail_t1 = 0;
    i64 fail_lb = 0;
};

static constexpr int MAX_DEPTH = 48;

static void search_box(
    const std::vector<Rect>& rects,
    const std::vector<int>& active,
    i64 x0, i64 x1, i64 y0, i64 y1,
    const AngleFrame& f,
    i64 L_int,
    i64 Sx,
    i64 banked_mass,
    i64 unit_mass,
    int depth,
    i64 node_cap,
    Stats& st,
    std::atomic<bool>& abort_flag,
    std::vector<std::vector<int>>& scratch
) {
    if (abort_flag.load(std::memory_order_relaxed)) return;

    // Exact feasibility clip against L - h(t0)
    const i64 lim = L_int - f.h_min;
    if (x0 > lim || y0 > lim) {
        st.pruned_infeasible++;
        return;
    }
    if (x1 > lim) x1 = lim;
    if (y1 > lim) y1 = lim;

    st.nodes++;
    if (depth > st.max_depth) st.max_depth = depth;
    if (node_cap > 0 && st.nodes > node_cap) {
        st.failed = true;
        st.fail_x0 = x0; st.fail_x1 = x1; st.fail_y0 = y0; st.fail_y1 = y1;
        st.fail_t0 = f.t0; st.fail_t1 = f.t1; st.fail_lb = banked_mass;
        abort_flag.store(true, std::memory_order_relaxed);
        return;
    }

    if (static_cast<int>(scratch.size()) <= depth) {
        scratch.resize(depth + 1);
    }
    std::vector<int>& next_active = scratch[depth];
    const EvalResult res = eval_box(
        rects, active, next_active, x0, x1, y0, y1, f, Sx, banked_mass, unit_mass
    );
    if (res.lb >= unit_mass) {
        st.leaves++;
        return;
    }

    const i64 dx = x1 - x0;
    const i64 dy = y1 - y0;
    const i64 dt = f.t1 - f.t0;
    if (depth >= MAX_DEPTH || (dx <= 1 && dy <= 1 && dt <= 1)) {
        st.failed = true;
        st.fail_x0 = x0; st.fail_x1 = x1; st.fail_y0 = y0; st.fail_y1 = y1;
        st.fail_t0 = f.t0; st.fail_t1 = f.t1; st.fail_lb = res.lb;
        abort_flag.store(true, std::memory_order_relaxed);
        return;
    }

    const i64 new_banked = banked_mass + res.newly_banked;

    // Choose split axis by largest shrinkage contribution:
    // dx/2 vs dy/2 vs angle shrinkage ~ 2 * e_half / D_TRIG
    const i64 ang_span = (2 * f.e_half) / D_TRIG;
    if (dt > 1 && ang_span > dx && ang_span > dy) {
        st.angle_splits++;
        const i64 tm = f.t0 + dt / 2;
        const AngleFrame f_lo = make_angle_frame(f.t0, tm, Sx);
        const AngleFrame f_hi = make_angle_frame(tm, f.t1, Sx);
        // Must copy next_active because child calls reuse scratch[depth+1], NOT scratch[depth]!
        // Actually scratch[depth] is untouched by depth+1, so passing next_active directly is safe!
        search_box(rects, next_active, x0, x1, y0, y1, f_lo, L_int, Sx, new_banked, unit_mass,
                   depth + 1, node_cap, st, abort_flag, scratch);
        if (!abort_flag.load(std::memory_order_relaxed)) {
            search_box(rects, next_active, x0, x1, y0, y1, f_hi, L_int, Sx, new_banked, unit_mass,
                       depth + 1, node_cap, st, abort_flag, scratch);
        }
    } else if (dx >= dy) {
        const i64 xm = x0 + dx / 2;
        search_box(rects, next_active, x0, xm, y0, y1, f, L_int, Sx, new_banked, unit_mass,
                   depth + 1, node_cap, st, abort_flag, scratch);
        if (!abort_flag.load(std::memory_order_relaxed)) {
            search_box(rects, next_active, xm, x1, y0, y1, f, L_int, Sx, new_banked, unit_mass,
                       depth + 1, node_cap, st, abort_flag, scratch);
        }
    } else {
        const i64 ym = y0 + dy / 2;
        search_box(rects, next_active, x0, x1, y0, ym, f, L_int, Sx, new_banked, unit_mass,
                   depth + 1, node_cap, st, abort_flag, scratch);
        if (!abort_flag.load(std::memory_order_relaxed)) {
            search_box(rects, next_active, x0, x1, ym, y1, f, L_int, Sx, new_banked, unit_mass,
                       depth + 1, node_cap, st, abort_flag, scratch);
        }
    }
}

int main(int argc, char** argv) {
    // Usage:
    //   r1260_cover <input_file> [--threads J] [--intervals M] [--node-cap C] [--eval-box x0 x1 y0 y1 t0 t1]
    if (argc < 2) {
        std::cerr << "Usage: r1260_cover <input_file> [--threads J] [--intervals M] [--node-cap C]\n";
        return 2;
    }
    const std::string input_path = argv[1];
    int n_threads = 4;
    int n_intervals = 96;
    i64 node_cap = 0;
    bool eval_mode = false;
    i64 ex0 = 0, ex1 = 0, ey0 = 0, ey1 = 0, et0 = 0, et1 = 0;

    for (int i = 2; i < argc; ++i) {
        if (std::strcmp(argv[i], "--threads") == 0 && i + 1 < argc) {
            n_threads = std::atoi(argv[++i]);
        } else if (std::strcmp(argv[i], "--intervals") == 0 && i + 1 < argc) {
            n_intervals = std::atoi(argv[++i]);
        } else if (std::strcmp(argv[i], "--node-cap") == 0 && i + 1 < argc) {
            node_cap = std::atoll(argv[++i]);
        } else if (std::strcmp(argv[i], "--eval-box") == 0 && i + 6 < argc) {
            eval_mode = true;
            ex0 = std::atoll(argv[++i]);
            ex1 = std::atoll(argv[++i]);
            ey0 = std::atoll(argv[++i]);
            ey1 = std::atoll(argv[++i]);
            et0 = std::atoll(argv[++i]);
            et1 = std::atoll(argv[++i]);
        }
    }

    std::ifstream fin(input_path);
    if (!fin) {
        std::cerr << "ERROR: cannot open " << input_path << "\n";
        return 2;
    }

    i64 L_int = 0, Sx = 0, unit_mass = 0;
    int n_rects = 0;
    if (!(fin >> L_int >> Sx >> unit_mass >> n_rects)) {
        std::cerr << "ERROR: bad header\n";
        return 2;
    }

    // Strict overflow guards (compile-time & startup guarantees for __int128 safety)
    if (L_int <= 0 || L_int > (1LL << 34)) {
        std::cerr << "ERROR: L_int out of safe range (<= 2^34)\n";
        return 2;
    }
    if (Sx <= 0 || (Sx % 2) != 0 || Sx > (1LL << 33)) {
        std::cerr << "ERROR: Sx must be positive even and <= 2^33\n";
        return 2;
    }
    if (unit_mass <= 0 || unit_mass > (1LL << 52)) {
        std::cerr << "ERROR: unit_mass out of safe range (<= 2^52)\n";
        return 2;
    }

    std::vector<Rect> rects;
    rects.reserve(n_rects);
    i128 mass_sum = 0;
    for (int i = 0; i < n_rects; ++i) {
        Rect r{};
        if (!(fin >> r.x0 >> r.y0 >> r.x1 >> r.y1 >> r.mass)) {
            std::cerr << "ERROR: truncated rect list at " << i << "\n";
            return 2;
        }
        if (r.x1 <= r.x0 || r.y1 <= r.y0 || r.mass <= 0 ||
            r.x0 < 0 || r.y0 < 0 || r.x1 > L_int || r.y1 > L_int) {
            std::cerr << "ERROR: invalid rect at " << i << "\n";
            return 2;
        }
        mass_sum += r.mass;
        rects.push_back(r);
    }
    if (mass_sum > (static_cast<i128>(1) << 56)) {
        std::cerr << "ERROR: total mass exceeds safe 56-bit guard\n";
        return 2;
    }

    // Verify exact angle-cover premise: (ST + T_MAX_COVER)^2 >= 2 * ST^2
    const i128 lhs = static_cast<i128>(ST + T_MAX_COVER) * (ST + T_MAX_COVER);
    const i128 rhs = static_cast<i128>(2) * ST * ST;
    if (lhs < rhs) {
        std::cerr << "ERROR: T_MAX_COVER does not cover sqrt(2) - 1\n";
        return 2;
    }

    if (eval_mode) {
        std::vector<int> all(n_rects);
        for (int i = 0; i < n_rects; ++i) all[i] = i;
        std::vector<int> next_active;
        AngleFrame f = make_angle_frame(et0, et1, Sx);
        EvalResult res = eval_box(rects, all, next_active, ex0, ex1, ey0, ey1, f, Sx, 0, INT64_MAX);
        std::cout << "{\"lb\":" << res.lb << ",\"unit_mass\":" << unit_mass
                  << ",\"lb_float\":" << (static_cast<double>(res.lb) / static_cast<double>(unit_mass))
                  << "}\n";
        return 0;
    }

    if (n_threads < 1) n_threads = 1;
    if (n_intervals < 1) n_intervals = 1;

    // Partition [0, T_MAX_COVER] into n_intervals contiguous closed intervals
    std::vector<std::pair<i64, i64>> intervals;
    intervals.reserve(n_intervals);
    for (int k = 0; k < n_intervals; ++k) {
        const i64 t0 = (static_cast<i128>(k) * T_MAX_COVER) / n_intervals;
        const i64 t1 = (static_cast<i128>(k + 1) * T_MAX_COVER) / n_intervals;
        intervals.emplace_back(t0, t1);
    }

    std::atomic<int> next_job{0};
    std::atomic<bool> abort_flag{false};
    std::vector<Stats> thread_stats(n_threads);
    std::vector<std::thread> workers;

    const i64 x_lo = L_int / 2; // floor(L/2) <= L/2, conservative!

    for (int tid = 0; tid < n_threads; ++tid) {
        workers.emplace_back([&, tid]() {
            Stats& st = thread_stats[tid];
            std::vector<int> root_active(n_rects);
            for (int i = 0; i < n_rects; ++i) root_active[i] = i;
            std::vector<std::vector<int>> scratch;
            scratch.reserve(MAX_DEPTH + 2);

            while (true) {
                if (abort_flag.load(std::memory_order_relaxed)) break;
                const int j = next_job.fetch_add(1);
                if (j >= n_intervals) break;
                const auto [t0, t1] = intervals[j];
                const AngleFrame f = make_angle_frame(t0, t1, Sx);
                const i64 x_hi = L_int - f.h_min;
                if (x_lo > x_hi) {
                    st.pruned_infeasible++;
                    continue;
                }
                search_box(rects, root_active, x_lo, x_hi, x_lo, x_hi, f,
                           L_int, Sx, 0, unit_mass, 0, node_cap, st, abort_flag, scratch);
            }
        });
    }

    for (auto& th : workers) th.join();

    Stats tot{};
    for (const auto& st : thread_stats) {
        tot.nodes += st.nodes;
        tot.leaves += st.leaves;
        tot.pruned_infeasible += st.pruned_infeasible;
        tot.angle_splits += st.angle_splits;
        if (st.max_depth > tot.max_depth) tot.max_depth = st.max_depth;
        if (st.failed && !tot.failed) {
            tot.failed = true;
            tot.fail_x0 = st.fail_x0; tot.fail_x1 = st.fail_x1;
            tot.fail_y0 = st.fail_y0; tot.fail_y1 = st.fail_y1;
            tot.fail_t0 = st.fail_t0; tot.fail_t1 = st.fail_t1;
            tot.fail_lb = st.fail_lb;
        }
    }

    std::cout << "{\n"
              << "  \"status\": \"" << (tot.failed ? "FAIL" : "PASS") << "\",\n"
              << "  \"intervals\": " << n_intervals << ",\n"
              << "  \"threads\": " << n_threads << ",\n"
              << "  \"rects\": " << n_rects << ",\n"
              << "  \"L_int\": " << L_int << ",\n"
              << "  \"Sx\": " << Sx << ",\n"
              << "  \"unit_mass\": " << unit_mass << ",\n"
              << "  \"nodes\": " << tot.nodes << ",\n"
              << "  \"leaves\": " << tot.leaves << ",\n"
              << "  \"pruned_infeasible\": " << tot.pruned_infeasible << ",\n"
              << "  \"angle_splits\": " << tot.angle_splits << ",\n"
              << "  \"max_depth\": " << tot.max_depth;
    if (tot.failed) {
        std::cout << ",\n  \"failure\": {\"x0\":" << tot.fail_x0
                  << ",\"x1\":" << tot.fail_x1
                  << ",\"y0\":" << tot.fail_y0
                  << ",\"y1\":" << tot.fail_y1
                  << ",\"t0\":" << tot.fail_t0
                  << ",\"t1\":" << tot.fail_t1
                  << ",\"lb\":" << tot.fail_lb
                  << ",\"lb_float\":" << (static_cast<double>(tot.fail_lb) / static_cast<double>(unit_mass))
                  << "}";
    }
    std::cout << "\n}\n";
    return tot.failed ? 1 : 0;
}
