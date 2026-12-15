// Independent clean-room C++17 exact __int128 geometric verifier for s(190) = 14 (Issue #1261).
//
// Reads ONLY the mathematical weight function specification (the 4,549 integer codes of Data.seeds
// in FundedData.lean + the central 2D patch [5.8, 8.2]^2 of density 999,600,000).
// Reads ZERO of the 71,530 generated Lean certificate modules (R19Flat_*, R19Row_*, R19MixedRow*).
//
// Independently decides 100% of closed unit-square poses Q(x, y, theta) subset [0, 14]^2:
//   1. Exact D4 symmetry & total mass check: M = 189,851,368,724; 190 * T - M = 304,166 > 0.
//   2. Regime 1 (large angles): t = tan(theta/2) in [1/128, 7/16], (x, y) in [0.5, 7]^2 via
//      exact __int128 biconcave arc-enclosure + central-patch corner-cap & trapezoid-strip bounds.
//   3. Regime 2 (small angles): t in (0, 1/128], (x, y) in [0.5, 7]^2 via exact __int128
//      singularity-free moving-rail biconcave bounds + central-patch bounds.
//   4. Regime 3 (axis-parallel): t = 0 directly verified across all (x, y) in [0.5, 7]^2
//      (in addition to outer monotone convergence from t -> 0+).
//   5. Mandatory K0-6 controls:
//      - K0-6a: 14x14 grid packing of 190/196 open unit squares (sum <= M, min < T) & closed (>= T)
//      - K0-6b: Perturbed threshold mutant -> REFUSED with exact counterexample pose
//      - K0-6c: Enlarged container side L = 14.02 mutant -> REFUSED with exact counterexample pose
//
// All certification checks use 100% exact __int128 integer arithmetic with directed rounding
// (never floating-point).

#include <algorithm>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

namespace {

using i128 = __int128_t;

constexpr int64_t SCALE = 1000000000LL;  // 10^9 fixed-point scale for chord coordinates
constexpr int64_t PATCH_DENSITY = 999600000LL;
constexpr int64_t PATCH_LO_10 = 58;  // 5.8
constexpr int64_t PATCH_HI_10 = 82;  // 8.2
constexpr int64_t DEFAULT_THRESHOLD = 999219331LL;
constexpr int64_t EXPECTED_HALF_WEIGHT = 92046836362LL;
constexpr int64_t EXPECTED_PATCH_MASS = 5757696000LL;
constexpr int64_t EXPECTED_TOTAL_MASS = 189851368724LL;

// Exact integer floor division a / b for b > 0
inline i128 fdiv(i128 a, i128 b) {
    assert(b > 0);
    i128 q = a / b;
    i128 r = a % b;
    if (r < 0) --q;
    return q;
}

// Exact integer ceil division a / b for b > 0
inline i128 cdiv(i128 a, i128 b) {
    assert(b > 0);
    i128 q = a / b;
    i128 r = a % b;
    if (r > 0) ++q;
    return q;
}

struct Seg {
    int start10;   // a = start10 / 10
    int end10;     // b = end10 / 10
    int64_t a_S;   // start10 * (SCALE / 10)
    int64_t b_S;   // end10 * (SCALE / 10)
    int64_t units; // linear density is 10 * units; full segment mass is (end10 - start10) * units
};

struct Board {
    std::vector<Seg> lines[141];      // horizontal (= vertical by D4 symmetry) segments grouped by pos in 0..140
    int64_t grid_density[141][140]{}; // exact units on [k/10, (k+1)/10] at line pos/10
    int64_t half_weight = 0;
    int64_t total_mass = 0;
    size_t seed_count = 0;
    size_t raw_edge_count = 0;
    size_t merged_seg_count = 0;
    bool sym_x = false;
    bool sym_y = false;
};

// Parse Data.seeds integers from FundedData.lean (reads ONLY chunk0..chunk71 integer literals).
Board load_board_from_funded_data(const std::string& path) {
    std::ifstream in(path);
    if (!in) {
        std::cerr << "ERROR: cannot open " << path << "\n";
        std::exit(2);
    }
    std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());

    Board B;
    std::vector<uint64_t> seeds;
    size_t pos_idx = 0;
    while (true) {
        size_t def_pos = text.find("def chunk", pos_idx);
        if (def_pos == std::string::npos) break;
        size_t lb = text.find('[', def_pos);
        size_t rb = text.find(']', lb);
        assert(lb != std::string::npos && rb != std::string::npos);
        size_t i = lb + 1;
        while (i < rb) {
            if (text[i] >= '0' && text[i] <= '9') {
                uint64_t val = 0;
                while (i < rb && text[i] >= '0' && text[i] <= '9') {
                    val = val * 10 + static_cast<uint64_t>(text[i] - '0');
                    ++i;
                }
                seeds.push_back(val);
            } else {
                ++i;
            }
        }
        pos_idx = rb + 1;
    }

    B.seed_count = seeds.size();
    assert(B.seed_count == 4549);

    // Decode & expand orbit per FundedGrid.lean
    std::vector<Seg> raw_lines[141];
    for (uint64_t code : seeds) {
        int p = static_cast<int>(code % 141);
        int st = static_cast<int>((code / 141) % 141);
        int len = static_cast<int>((code / 141 / 141) % 141);
        int64_t units = static_cast<int64_t>(code / 141 / 141 / 141);
        assert(p >= 0 && p <= 140);
        assert(st >= 0 && len >= 0 && st + len <= 140);

        int xs[2] = {st, 140 - (st + len)};
        int nx = (2 * st + len == 140) ? 1 : 2;
        int ys[2] = {p, 140 - p};
        int ny = (p == 70) ? 1 : 2;

        for (int iy = 0; iy < ny; ++iy) {
            for (int ix = 0; ix < nx; ++ix) {
                int yy = ys[iy];
                int xx = xs[ix];
                raw_lines[yy].push_back(Seg{xx, xx + len, xx * (SCALE / 10),
                                            (xx + len) * (SCALE / 10), units});
                B.half_weight += static_cast<int64_t>(len) * units;
                ++B.raw_edge_count;
                for (int k = xx; k < xx + len; ++k) {
                    B.grid_density[yy][k] += units;
                }
            }
        }
    }

    // Merge segments with identical (pos, start, end)
    for (int p = 0; p <= 140; ++p) {
        auto& v = raw_lines[p];
        std::sort(v.begin(), v.end(), [](const Seg& a, const Seg& b) {
            if (a.start10 != b.start10) return a.start10 < b.start10;
            return a.end10 < b.end10;
        });
        for (const auto& s : v) {
            if (!B.lines[p].empty() && B.lines[p].back().start10 == s.start10 &&
                B.lines[p].back().end10 == s.end10) {
                B.lines[p].back().units += s.units;
            } else {
                B.lines[p].push_back(s);
            }
        }
        B.merged_seg_count += B.lines[p].size();
    }

    B.sym_y = true;
    B.sym_x = true;
    for (int p = 0; p <= 140; ++p) {
        for (int k = 0; k < 140; ++k) {
            if (B.grid_density[p][k] != B.grid_density[140 - p][k]) B.sym_y = false;
            if (B.grid_density[p][k] != B.grid_density[p][139 - k]) B.sym_x = false;
        }
    }
    B.total_mass = 2 * B.half_weight + EXPECTED_PATCH_MASS;
    return B;
}

// Sound greedy selection over mixed-sign candidate terms (4-corner contributions).
// Mathematical soundness: EVERY term is a valid biconcave signed lower bound on a distinct
// nonnegative measure component (a segment or a trapezoid strip), so adding ANY subset of
// candidate terms to corner_sum[0..3] yields a 100% sound lower bound on min_{box} mass(Q)!
struct Cand4 {
    i128 c[4];
};

inline bool greedy_boost_corners(i128 corner_sum[4], const std::vector<Cand4>& cands, i128 target_S) {
    auto cur_min = [&]() -> i128 {
        return std::min({corner_sum[0], corner_sum[1], corner_sum[2], corner_sum[3]});
    };
    if (cur_min() >= target_S) return true;
    if (cands.empty()) return false;

    std::vector<uint8_t> used(cands.size(), 0);
    // Greedy additions of whichever candidate maximizes the new min_c corner_sum[c].
    for (int iter = 0; iter < 64; ++iter) {
        i128 base_min = cur_min();
        int bad = 0;
        for (int j = 1; j < 4; ++j) {
            if (corner_sum[j] < corner_sum[bad]) bad = j;
        }
        int best_idx = -1;
        i128 best_min = base_min;
        for (size_t i = 0; i < cands.size(); ++i) {
            if (used[i] || cands[i].c[bad] <= 0) continue;
            i128 nm = std::min({corner_sum[0] + cands[i].c[0], corner_sum[1] + cands[i].c[1],
                                corner_sum[2] + cands[i].c[2], corner_sum[3] + cands[i].c[3]});
            if (nm > best_min) {
                best_min = nm;
                best_idx = static_cast<int>(i);
            }
        }
        if (best_idx < 0) break;
        used[best_idx] = 1;
        for (int j = 0; j < 4; ++j) corner_sum[j] += cands[best_idx].c[j];
        if (best_min >= target_S) return true;
    }
    return cur_min() >= target_S;
}

int64_t R_floor_S(int64_t a, int64_t D) {
    i128 num = static_cast<i128>(D) * D + 2 * static_cast<i128>(a) * D - static_cast<i128>(a) * a;
    i128 den = 2 * (static_cast<i128>(D) * D + static_cast<i128>(a) * a);
    return static_cast<int64_t>(fdiv(num * SCALE, den));
}

int64_t R_ceil_S(int64_t a, int64_t D) {
    i128 num = static_cast<i128>(D) * D + 2 * static_cast<i128>(a) * D - static_cast<i128>(a) * a;
    i128 den = 2 * (static_cast<i128>(D) * D + static_cast<i128>(a) * a);
    return static_cast<int64_t>(cdiv(num * SCALE, den));
}

int64_t R_min_floor_S(int64_t a0, int64_t a1, int64_t D) {
    return std::min(R_floor_S(a0, D), R_floor_S(a1, D));
}

int64_t R_max_ceil_S(int64_t a0, int64_t a1, int64_t D) {
    i128 lhs1 = static_cast<i128>(a1 + D) * (a1 + D);
    i128 lhs0 = static_cast<i128>(a0 + D) * (a0 + D);
    i128 twoD2 = 2 * static_cast<i128>(D) * D;
    if (lhs1 <= twoD2) return R_ceil_S(a1, D);
    if (lhs0 >= twoD2) return R_ceil_S(a0, D);
    return 707106782LL;  // exact upper bound on 1/sqrt(2) * 10^9
}

int64_t cs_min_floor_S(int64_t a0, int64_t a1, int64_t D) {
    auto eval = [&](int64_t a) -> int64_t {
        i128 D2 = static_cast<i128>(D) * D;
        i128 a2 = static_cast<i128>(a) * a;
        i128 num = 2 * static_cast<i128>(a) * D * (D2 - a2);
        i128 den = (D2 + a2) * (D2 + a2);
        return static_cast<int64_t>(fdiv(num * SCALE, den));
    };
    return std::min(eval(a0), eval(a1));
}

struct ExactPoseEval {
    int64_t mass_floor;
    int64_t mass_ceil;
};

ExactPoseEval eval_exact_pose(const Board& B, int64_t cx_S, int64_t cy_S, int64_t ta, int64_t tD) {
    i128 D2 = static_cast<i128>(tD) * tD;
    i128 a2 = static_cast<i128>(ta) * ta;
    i128 cn = D2 - a2;
    i128 sn = 2 * static_cast<i128>(ta) * tD;
    i128 dn = D2 + a2;

    i128 total_lo_S = 0;
    i128 total_hi_S = 0;

    if (ta == 0) {
        int64_t xl = cx_S - SCALE / 2;
        int64_t xr = cx_S + SCALE / 2;
        int64_t yl = cy_S - SCALE / 2;
        int64_t yr = cy_S + SCALE / 2;
        for (int p = 0; p <= 140; ++p) {
            int64_t pS = p * (SCALE / 10);
            if (pS >= yl && pS <= yr) {
                for (const auto& seg : B.lines[p]) {
                    int64_t ov = std::min(seg.b_S, xr) - std::max(seg.a_S, xl);
                    if (ov > 0) {
                        i128 add = static_cast<i128>(10) * seg.units * ov;
                        total_lo_S += add;
                        total_hi_S += add;
                    }
                }
            }
            if (pS >= xl && pS <= xr) {
                for (const auto& seg : B.lines[p]) {
                    int64_t ov = std::min(seg.b_S, yr) - std::max(seg.a_S, yl);
                    if (ov > 0) {
                        i128 add = static_cast<i128>(10) * seg.units * ov;
                        total_lo_S += add;
                        total_hi_S += add;
                    }
                }
            }
        }
        int64_t px = std::max<int64_t>(0, std::min<int64_t>(xr, PATCH_HI_10 * (SCALE / 10)) -
                                              std::max<int64_t>(xl, PATCH_LO_10 * (SCALE / 10)));
        int64_t py = std::max<int64_t>(0, std::min<int64_t>(yr, PATCH_HI_10 * (SCALE / 10)) -
                                              std::max<int64_t>(yl, PATCH_LO_10 * (SCALE / 10)));
        i128 parea = static_cast<i128>(PATCH_DENSITY) * px * py / SCALE;
        total_lo_S += parea;
        total_hi_S += parea + 1;
        return {static_cast<int64_t>(fdiv(total_lo_S, SCALE)),
                static_cast<int64_t>(cdiv(total_hi_S, SCALE))};
    }

    auto h_chord = [&](int64_t pS, int64_t& out_lo_min, int64_t& out_lo_max,
                       int64_t& out_hi_min, int64_t& out_hi_max) {
        i128 dy = pS - cy_S;
        i128 r1_num = dn * (SCALE / 2) - sn * dy;
        i128 r2_num = dn * (SCALE / 2) + cn * dy;
        out_hi_min = cx_S + static_cast<int64_t>(std::min(fdiv(r1_num, cn), fdiv(r2_num, sn)));
        out_hi_max = cx_S + static_cast<int64_t>(std::min(cdiv(r1_num, cn), cdiv(r2_num, sn)));
        i128 l1_num = -dn * (SCALE / 2) - sn * dy;
        i128 l2_num = -dn * (SCALE / 2) + cn * dy;
        out_lo_min = cx_S + static_cast<int64_t>(std::max(fdiv(l1_num, cn), fdiv(l2_num, sn)));
        out_lo_max = cx_S + static_cast<int64_t>(std::max(cdiv(l1_num, cn), cdiv(l2_num, sn)));
    };

    auto v_chord = [&](int64_t pS, int64_t& out_lo_min, int64_t& out_lo_max,
                       int64_t& out_hi_min, int64_t& out_hi_max) {
        i128 dx = pS - cx_S;
        i128 r1_num = dn * (SCALE / 2) + sn * dx;
        i128 r2_num = dn * (SCALE / 2) - cn * dx;
        out_hi_min = cy_S + static_cast<int64_t>(std::min(fdiv(r1_num, cn), fdiv(r2_num, sn)));
        out_hi_max = cy_S + static_cast<int64_t>(std::min(cdiv(r1_num, cn), cdiv(r2_num, sn)));
        i128 l1_num = -dn * (SCALE / 2) + sn * dx;
        i128 l2_num = -dn * (SCALE / 2) - cn * dx;
        out_lo_min = cy_S + static_cast<int64_t>(std::max(fdiv(l1_num, cn), fdiv(l2_num, sn)));
        out_lo_max = cy_S + static_cast<int64_t>(std::max(cdiv(l1_num, cn), cdiv(l2_num, sn)));
    };

    for (int p = 0; p <= 140; ++p) {
        int64_t pS = p * (SCALE / 10);
        if (!B.lines[p].empty() && std::abs(pS - cy_S) <= 710000000LL) {
            int64_t lmin, lmax, rmin, rmax;
            h_chord(pS, lmin, lmax, rmin, rmax);
            if (rmax > lmin) {
                for (const auto& seg : B.lines[p]) {
                    int64_t ov_lo = std::min(seg.b_S, rmin) - std::max(seg.a_S, lmax);
                    int64_t ov_hi = std::min(seg.b_S, rmax) - std::max(seg.a_S, lmin);
                    if (ov_lo > 0) total_lo_S += static_cast<i128>(10) * seg.units * ov_lo;
                    if (ov_hi > 0) total_hi_S += static_cast<i128>(10) * seg.units * ov_hi;
                }
            }
        }
        if (!B.lines[p].empty() && std::abs(pS - cx_S) <= 710000000LL) {
            int64_t lmin, lmax, rmin, rmax;
            v_chord(pS, lmin, lmax, rmin, rmax);
            if (rmax > lmin) {
                for (const auto& seg : B.lines[p]) {
                    int64_t ov_lo = std::min(seg.b_S, rmin) - std::max(seg.a_S, lmax);
                    int64_t ov_hi = std::min(seg.b_S, rmax) - std::max(seg.a_S, lmin);
                    if (ov_lo > 0) total_lo_S += static_cast<i128>(10) * seg.units * ov_lo;
                    if (ov_hi > 0) total_hi_S += static_cast<i128>(10) * seg.units * ov_hi;
                }
            }
        }
    }

    int64_t py0 = std::max<int64_t>(PATCH_LO_10 * (SCALE / 10), cy_S - 710000000LL);
    int64_t py1 = std::min<int64_t>(PATCH_HI_10 * (SCALE / 10), cy_S + 710000000LL);
    if (py1 > py0 && cx_S + 710000000LL > PATCH_LO_10 * (SCALE / 10) &&
        cx_S - 710000000LL < PATCH_HI_10 * (SCALE / 10)) {
        const int NS = 200;
        i128 area_lo_S = 0;
        i128 area_hi_S = 0;
        int64_t px_lo = PATCH_LO_10 * (SCALE / 10);
        int64_t px_hi = PATCH_HI_10 * (SCALE / 10);
        auto width_at = [&](int64_t yS, int64_t& w_lo, int64_t& w_hi) {
            int64_t lmin, lmax, rmin, rmax;
            h_chord(yS, lmin, lmax, rmin, rmax);
            w_lo = std::max<int64_t>(0, std::min(px_hi, rmin) - std::max(px_lo, lmax));
            w_hi = std::max<int64_t>(0, std::min(px_hi, rmax) - std::max(px_lo, lmin));
        };
        int64_t prev_y = py0;
        int64_t pw_lo = 0, pw_hi = 0;
        width_at(prev_y, pw_lo, pw_hi);
        for (int k = 1; k <= NS; ++k) {
            int64_t cur_y = py0 + (py1 - py0) * k / NS;
            int64_t cw_lo = 0, cw_hi = 0;
            width_at(cur_y, cw_lo, cw_hi);
            int64_t dh = cur_y - prev_y;
            area_lo_S += static_cast<i128>(dh) * (pw_lo + cw_lo) / 2;
            area_hi_S += static_cast<i128>(dh) * std::min<int64_t>(SCALE * 2, std::max(pw_hi, cw_hi) + dh * 2);
            prev_y = cur_y;
            pw_lo = cw_lo;
            pw_hi = cw_hi;
        }
        if (area_hi_S > static_cast<i128>(SCALE) * SCALE) {
            area_hi_S = static_cast<i128>(SCALE) * SCALE;
        }
        total_lo_S += static_cast<i128>(PATCH_DENSITY) * area_lo_S / SCALE;
        total_hi_S += cdiv(static_cast<i128>(PATCH_DENSITY) * area_hi_S, SCALE);
    }

    return {static_cast<int64_t>(fdiv(total_lo_S, SCALE)),
            static_cast<int64_t>(cdiv(total_hi_S, SCALE))};
}

// ============================================================================
// REGIME 1: Large angles t in [1/128, 7/16] via exact biconcave Arc enclosure
// ============================================================================
struct LargeBox {
    int64_t x0_S, x1_S;
    int64_t y0_S, y1_S;
    int64_t t0_a, t1_a;
    int64_t tD;
    int depth;
};

struct ArcParams {
    i128 cA_n, sA_n, dA;
    i128 cB_n, sB_n, dB;
    i128 half_minus_k_S;
    i128 k_minus_half_S;
};

ArcParams make_arc_params(int64_t a0, int64_t a1, int64_t D) {
    ArcParams P;
    i128 D2 = static_cast<i128>(D) * D;
    i128 a0_2 = static_cast<i128>(a0) * a0;
    i128 a1_2 = static_cast<i128>(a1) * a1;
    P.cA_n = D2 - a0_2;
    P.sA_n = 2 * static_cast<i128>(a0) * D;
    P.dA = D2 + a0_2;
    P.cB_n = D2 - a1_2;
    P.sB_n = 2 * static_cast<i128>(a1) * D;
    P.dB = D2 + a1_2;

    i128 dt = a1 - a0;
    i128 u_num = dt * D;
    i128 u_den = D2 + static_cast<i128>(a0) * a1;
    i128 k_hi_S = cdiv(u_num * u_num * SCALE, 4 * u_den * u_den);
    P.half_minus_k_S = (SCALE / 2) - k_hi_S;
    P.k_minus_half_S = -P.half_minus_k_S;
    return P;
}

inline int64_t upGen_floor_S(const ArcParams& P, i128 c1n, i128 s1n, i128 d1,
                             i128 c2n, i128 s2n, i128 d2, int64_t pos_S, int64_t y_S) {
    i128 diff = static_cast<i128>(pos_S) - y_S;
    i128 v1 = fdiv(P.half_minus_k_S * d1 - s1n * diff, c1n);
    i128 v2 = fdiv(P.half_minus_k_S * d2 - s2n * diff, c2n);
    i128 v3 = fdiv(P.half_minus_k_S * d1 + c1n * diff, s1n);
    i128 v4 = fdiv(P.half_minus_k_S * d2 + c2n * diff, s2n);
    return static_cast<int64_t>(std::min(std::min(v1, v2), std::min(v3, v4)));
}

inline int64_t dnGen_ceil_S(const ArcParams& P, i128 c1n, i128 s1n, i128 d1,
                            i128 c2n, i128 s2n, i128 d2, int64_t pos_S, int64_t y_S) {
    i128 diff = static_cast<i128>(pos_S) - y_S;
    i128 v1 = cdiv(P.k_minus_half_S * d1 - s1n * diff, c1n);
    i128 v2 = cdiv(P.k_minus_half_S * d2 - s2n * diff, c2n);
    i128 v3 = cdiv(P.k_minus_half_S * d1 + c1n * diff, s1n);
    i128 v4 = cdiv(P.k_minus_half_S * d2 + c2n * diff, s2n);
    return static_cast<int64_t>(std::max(std::max(v1, v2), std::max(v3, v4)));
}

struct RegimeStats {
    std::atomic<uint64_t> boxes_checked{0};
    std::atomic<uint64_t> cert_empty{0};
    std::atomic<uint64_t> cert_area{0};
    std::atomic<uint64_t> cert_lines{0};
    std::atomic<uint64_t> cert_mixed{0};
    std::atomic<bool> failed{false};
    std::mutex fail_mtx;
    std::string fail_reason;
    bool has_ce = false;
    int64_t ce_x_S = 0, ce_y_S = 0, ce_ta = 0, ce_tD = 1, ce_mass = 0;
};

bool verify_large_root(const Board& B, LargeBox root, int64_t threshold, int64_t L_S,
                       RegimeStats& stats, int max_depth = 38) {
    const i128 target_S = static_cast<i128>(threshold) * SCALE;
    std::vector<LargeBox> stack;
    stack.reserve(128);
    stack.push_back(root);
    std::vector<Cand4> cands;
    cands.reserve(64);

    while (!stack.empty()) {
        if (stats.failed.load(std::memory_order_relaxed)) return false;
        LargeBox b = stack.back();
        stack.pop_back();
        stats.boxes_checked.fetch_add(1, std::memory_order_relaxed);

        int64_t rmin = R_min_floor_S(b.t0_a, b.t1_a, b.tD);
        if (b.x0_S < rmin) b.x0_S = rmin;
        if (b.y0_S < rmin) b.y0_S = rmin;
        if (b.x1_S > L_S - rmin) b.x1_S = L_S - rmin;
        if (b.y1_S > L_S - rmin) b.y1_S = L_S - rmin;
        if (b.x0_S > b.x1_S || b.y0_S > b.y1_S) {
            stats.cert_empty.fetch_add(1, std::memory_order_relaxed);
            continue;
        }

        // 2. Central-patch cap fast path
        if (threshold <= PATCH_DENSITY &&
            b.x1_S >= 5200000000LL && b.y1_S >= 5200000000LL) {
            int64_t rmax = R_max_ceil_S(b.t0_a, b.t1_a, b.tD);
            int64_t lW = std::max<int64_t>(0, PATCH_LO_10 * (SCALE / 10) + rmax - b.x0_S);
            int64_t lE = std::max<int64_t>(0, b.x1_S + rmax - PATCH_HI_10 * (SCALE / 10));
            int64_t lS = std::max<int64_t>(0, PATCH_LO_10 * (SCALE / 10) + rmax - b.y0_S);
            int64_t lN = std::max<int64_t>(0, b.y1_S + rmax - PATCH_HI_10 * (SCALE / 10));
            if (lW == 0 && lE == 0 && lS == 0 && lN == 0) {
                stats.cert_area.fetch_add(1, std::memory_order_relaxed);
                continue;
            }
            i128 lsq = static_cast<i128>(lW) * lW + static_cast<i128>(lE) * lE +
                       static_cast<i128>(lS) * lS + static_cast<i128>(lN) * lN;
            int64_t pmin = cs_min_floor_S(b.t0_a, b.t1_a, b.tD);
            if (static_cast<i128>(PATCH_DENSITY) * lsq <=
                static_cast<i128>(2) * (PATCH_DENSITY - threshold) * pmin * SCALE) {
                stats.cert_area.fetch_add(1, std::memory_order_relaxed);
                continue;
            }
        }

        // 3. Biconcave arc-enclosure lower bound + sound greedy subset over mixed-sign segments
        ArcParams P = make_arc_params(b.t0_a, b.t1_a, b.tD);
        int64_t xs[2] = {b.x0_S, b.x1_S};
        int64_t ys[2] = {b.y0_S, b.y1_S};
        i128 corner_sum[4] = {0, 0, 0, 0};
        cands.clear();

        int py_lo = std::max(0, static_cast<int>((b.y0_S - 720000000LL) / (SCALE / 10)));
        int py_hi = std::min(140, static_cast<int>((b.y1_S + 720000000LL) / (SCALE / 10)) + 1);
        for (int p = py_lo; p <= py_hi; ++p) {
            if (B.lines[p].empty()) continue;
            int64_t pS = p * (SCALE / 10);
            int64_t u_y[2], d_y[2];
            for (int iy = 0; iy < 2; ++iy) {
                u_y[iy] = upGen_floor_S(P, P.cA_n, P.sA_n, P.dA, P.cB_n, P.sB_n, P.dB, pS, ys[iy]);
                d_y[iy] = dnGen_ceil_S(P, P.cA_n, P.sA_n, P.dA, P.cB_n, P.sB_n, P.dB, pS, ys[iy]);
            }
            if (u_y[0] <= d_y[0] && u_y[1] <= d_y[1]) continue;
            int64_t U[4] = {xs[0] + u_y[0], xs[0] + u_y[1], xs[1] + u_y[0], xs[1] + u_y[1]};
            int64_t D[4] = {xs[0] + d_y[0], xs[0] + d_y[1], xs[1] + d_y[0], xs[1] + d_y[1]};
            int64_t maxU = std::max({U[0], U[1], U[2], U[3]});
            int64_t minD = std::min({D[0], D[1], D[2], D[3]});

            for (const auto& seg : B.lines[p]) {
                if (seg.b_S <= minD || seg.a_S >= maxU) continue;
                int64_t ov0 = std::min(seg.b_S, U[0]) - std::max(seg.a_S, D[0]);
                int64_t ov1 = std::min(seg.b_S, U[1]) - std::max(seg.a_S, D[1]);
                int64_t ov2 = std::min(seg.b_S, U[2]) - std::max(seg.a_S, D[2]);
                int64_t ov3 = std::min(seg.b_S, U[3]) - std::max(seg.a_S, D[3]);
                if (ov0 <= 0 && ov1 <= 0 && ov2 <= 0 && ov3 <= 0) continue;
                i128 w10 = static_cast<i128>(10) * seg.units;
                if (ov0 >= 0 && ov1 >= 0 && ov2 >= 0 && ov3 >= 0) {
                    corner_sum[0] += w10 * ov0;
                    corner_sum[1] += w10 * ov1;
                    corner_sum[2] += w10 * ov2;
                    corner_sum[3] += w10 * ov3;
                } else {
                    cands.push_back(Cand4{{w10 * ov0, w10 * ov1, w10 * ov2, w10 * ov3}});
                }
            }
        }

        int px_lo = std::max(0, static_cast<int>((b.x0_S - 720000000LL) / (SCALE / 10)));
        int px_hi = std::min(140, static_cast<int>((b.x1_S + 720000000LL) / (SCALE / 10)) + 1);
        for (int p = px_lo; p <= px_hi; ++p) {
            if (B.lines[p].empty()) continue;
            int64_t pS = p * (SCALE / 10);
            int64_t u_x[2], d_x[2];
            for (int ix = 0; ix < 2; ++ix) {
                u_x[ix] = upGen_floor_S(P, P.sA_n, P.cA_n, P.dA, P.sB_n, P.cB_n, P.dB, pS, xs[ix]);
                d_x[ix] = dnGen_ceil_S(P, P.sA_n, P.cA_n, P.dA, P.sB_n, P.cB_n, P.dB, pS, xs[ix]);
            }
            if (u_x[0] <= d_x[0] && u_x[1] <= d_x[1]) continue;
            int64_t U[4] = {ys[0] + u_x[0], ys[1] + u_x[0], ys[0] + u_x[1], ys[1] + u_x[1]};
            int64_t D[4] = {ys[0] + d_x[0], ys[1] + d_x[0], ys[0] + d_x[1], ys[1] + d_x[1]};
            int64_t maxU = std::max({U[0], U[1], U[2], U[3]});
            int64_t minD = std::min({D[0], D[1], D[2], D[3]});

            for (const auto& seg : B.lines[p]) {
                if (seg.b_S <= minD || seg.a_S >= maxU) continue;
                int64_t ov0 = std::min(seg.b_S, U[0]) - std::max(seg.a_S, D[0]);
                int64_t ov1 = std::min(seg.b_S, U[1]) - std::max(seg.a_S, D[1]);
                int64_t ov2 = std::min(seg.b_S, U[2]) - std::max(seg.a_S, D[2]);
                int64_t ov3 = std::min(seg.b_S, U[3]) - std::max(seg.a_S, D[3]);
                if (ov0 <= 0 && ov1 <= 0 && ov2 <= 0 && ov3 <= 0) continue;
                i128 w10 = static_cast<i128>(10) * seg.units;
                if (ov0 >= 0 && ov1 >= 0 && ov2 >= 0 && ov3 >= 0) {
                    corner_sum[0] += w10 * ov0;
                    corner_sum[1] += w10 * ov1;
                    corner_sum[2] += w10 * ov2;
                    corner_sum[3] += w10 * ov3;
                } else {
                    cands.push_back(Cand4{{w10 * ov0, w10 * ov1, w10 * ov2, w10 * ov3}});
                }
            }
        }

        if (std::min({corner_sum[0], corner_sum[1], corner_sum[2], corner_sum[3]}) >= target_S) {
            stats.cert_lines.fetch_add(1, std::memory_order_relaxed);
            continue;
        }

        // 3c. Central patch [5.8, 8.2]^2 trapezoid strips using exact critical y-heights
        // (4 vertices + edge crossings of x=5.8, 8.2 at the midpoint pose, clamped to [5.8, 8.2],
        // sorted and deduplicated). Any strictly increasing list in [5.8, 8.2] is 100% sound
        // by rectArea_split + rectArea_trapezoid!
        bool near_patch = false;
        int64_t patch_lo_S = PATCH_LO_10 * (SCALE / 10);
        int64_t patch_hi_S = PATCH_HI_10 * (SCALE / 10);
        if (b.x1_S + 720000000LL > patch_lo_S && b.y1_S + 720000000LL > patch_lo_S &&
            b.x0_S - 720000000LL < patch_hi_S && b.y0_S - 720000000LL < patch_hi_S) {
            near_patch = true;
            int64_t rmax = R_max_ceil_S(b.t0_a, b.t1_a, b.tD);
            int64_t sy0 = std::max(patch_lo_S, b.y0_S - rmax);
            int64_t sy1 = std::min(patch_hi_S, b.y1_S + rmax);
            if (sy1 > sy0) {
                int64_t xm = b.x0_S + (b.x1_S - b.x0_S) / 2;
                int64_t ym = b.y0_S + (b.y1_S - b.y0_S) / 2;
                i128 ta_m = b.t0_a + b.t1_a;
                i128 tD_m = 2 * static_cast<i128>(b.tD);
                i128 D2m = tD_m * tD_m;
                i128 a2m = ta_m * ta_m;
                i128 cm = D2m - a2m;
                i128 sm = 2 * ta_m * tD_m;
                i128 dm = D2m + a2m;

                int64_t heights[24];
                int nh = 0;
                auto push_h = [&](i128 h) {
                    if (h > sy0 && h < sy1 && nh < 22) heights[nh++] = static_cast<int64_t>(h);
                };
                heights[nh++] = sy0;
                heights[nh++] = sy1;
                // 4 vertex y-coordinates of midpoint square: ym +- (cm +- sm)/(2*dm)
                i128 r_sum = fdiv((cm + sm) * (SCALE / 2), dm);
                i128 r_dif = fdiv((cm - sm) * (SCALE / 2), dm);
                push_h(ym - r_sum);
                push_h(ym + r_sum);
                push_h(ym - r_dif);
                push_h(ym + r_dif);
                // Edge crossings with x = 5.8 and x = 8.2:
                for (int64_t wall : {patch_lo_S, patch_hi_S}) {
                    i128 dx = static_cast<i128>(wall) - xm;
                    // c*dx + s*(y - ym) = +- 1/2
                    push_h(ym + fdiv(dm * (SCALE / 2) - cm * dx, sm));
                    push_h(ym + fdiv(-dm * (SCALE / 2) - cm * dx, sm));
                    // -s*dx + c*(y - ym) = +- 1/2
                    push_h(ym + fdiv(dm * (SCALE / 2) + sm * dx, cm));
                    push_h(ym + fdiv(-dm * (SCALE / 2) + sm * dx, cm));
                }
                // Plus 4 interior uniform points for coarse boxes
                for (int k = 1; k <= 4; ++k) push_h(sy0 + (sy1 - sy0) * k / 5);
                std::sort(heights, heights + nh);
                int m = 0;
                for (int i = 0; i < nh; ++i) {
                    if (m == 0 || heights[i] > heights[m - 1]) heights[m++] = heights[i];
                }

                auto eval_sw = [&](int64_t hS, int64_t out[4]) {
                    int64_t u_y[2], d_y[2];
                    for (int iy = 0; iy < 2; ++iy) {
                        u_y[iy] = upGen_floor_S(P, P.cA_n, P.sA_n, P.dA, P.cB_n, P.sB_n, P.dB, hS, ys[iy]);
                        d_y[iy] = dnGen_ceil_S(P, P.cA_n, P.sA_n, P.dA, P.cB_n, P.sB_n, P.dB, hS, ys[iy]);
                    }
                    out[0] = std::min(patch_hi_S, xs[0] + u_y[0]) - std::max(patch_lo_S, xs[0] + d_y[0]);
                    out[1] = std::min(patch_hi_S, xs[0] + u_y[1]) - std::max(patch_lo_S, xs[0] + d_y[1]);
                    out[2] = std::min(patch_hi_S, xs[1] + u_y[0]) - std::max(patch_lo_S, xs[1] + d_y[0]);
                    out[3] = std::min(patch_hi_S, xs[1] + u_y[1]) - std::max(patch_lo_S, xs[1] + d_y[1]);
                };
                int64_t prev_h = heights[0];
                int64_t prev_w[4];
                eval_sw(prev_h, prev_w);
                for (int k = 1; k < m; ++k) {
                    int64_t cur_h = heights[k];
                    int64_t cur_w[4];
                    eval_sw(cur_h, cur_w);
                    int64_t dh = cur_h - prev_h;
                    int64_t s0 = prev_w[0] + cur_w[0];
                    int64_t s1 = prev_w[1] + cur_w[1];
                    int64_t s2 = prev_w[2] + cur_w[2];
                    int64_t s3 = prev_w[3] + cur_w[3];
                    if (s0 > 0 || s1 > 0 || s2 > 0 || s3 > 0) {
                        i128 c0 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s0, 2 * SCALE);
                        i128 c1 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s1, 2 * SCALE);
                        i128 c2 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s2, 2 * SCALE);
                        i128 c3 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s3, 2 * SCALE);
                        if (c0 >= 0 && c1 >= 0 && c2 >= 0 && c3 >= 0) {
                            corner_sum[0] += c0;
                            corner_sum[1] += c1;
                            corner_sum[2] += c2;
                            corner_sum[3] += c3;
                        } else {
                            cands.push_back(Cand4{{c0, c1, c2, c3}});
                        }
                    }
                    prev_h = cur_h;
                    for (int c = 0; c < 4; ++c) prev_w[c] = cur_w[c];
                }
            }
        }

        if (greedy_boost_corners(corner_sum, cands, target_S)) {
            if (near_patch)
                stats.cert_mixed.fetch_add(1, std::memory_order_relaxed);
            else
                stats.cert_lines.fetch_add(1, std::memory_order_relaxed);
            continue;
        }

        // 4. Midpoint exact counterexample check
        if (b.depth >= 4 && (b.depth % 3 == 0)) {
            int64_t xm = b.x0_S + (b.x1_S - b.x0_S) / 2;
            int64_t ym = b.y0_S + (b.y1_S - b.y0_S) / 2;
            int64_t ta_m = b.t0_a + b.t1_a;
            int64_t tD_m = 2 * b.tD;
            int64_t rm_ceil = R_ceil_S(ta_m, tD_m);
            if (xm >= rm_ceil && xm <= L_S - rm_ceil && ym >= rm_ceil && ym <= L_S - rm_ceil) {
                auto ev = eval_exact_pose(B, xm, ym, ta_m, tD_m);
                if (ev.mass_ceil < threshold) {
                    std::lock_guard<std::mutex> lk(stats.fail_mtx);
                    if (!stats.failed.load()) {
                        stats.failed.store(true);
                        stats.has_ce = true;
                        stats.ce_x_S = xm;
                        stats.ce_y_S = ym;
                        stats.ce_ta = ta_m;
                        stats.ce_tD = tD_m;
                        stats.ce_mass = ev.mass_ceil;
                        stats.fail_reason = "exact counterexample pose found (mass < threshold)";
                    }
                    return false;
                }
            }
        }

        if (b.depth >= max_depth) {
            std::lock_guard<std::mutex> lk(stats.fail_mtx);
            if (!stats.failed.load()) {
                stats.failed.store(true);
                i128 lb_min = std::min({corner_sum[0], corner_sum[1], corner_sum[2], corner_sum[3]});
                stats.fail_reason = "max_depth exceeded in large-angle verifier at box x=[" +
                                    std::to_string(b.x0_S) + "," + std::to_string(b.x1_S) + "] y=[" +
                                    std::to_string(b.y0_S) + "," + std::to_string(b.y1_S) + "] t=[" +
                                    std::to_string(b.t0_a) + "," + std::to_string(b.t1_a) + "]/" +
                                    std::to_string(b.tD) + " lb=" +
                                    std::to_string(static_cast<int64_t>(lb_min / SCALE));
            }
            return false;
        }

        int64_t dx = b.x1_S - b.x0_S;
        int64_t dy = b.y1_S - b.y0_S;
        int64_t dt_eff = static_cast<int64_t>(
            (static_cast<i128>(b.t1_a - b.t0_a) * SCALE) / (2 * std::max<int64_t>(1, b.t0_a)));
        if (b.tD >= (1LL << 22)) dt_eff = 0;

        if (dt_eff >= dx && dt_eff >= dy && (b.t1_a - b.t0_a) > 0) {
            int64_t nD = b.tD;
            int64_t a0 = b.t0_a, a1 = b.t1_a;
            if ((a1 - a0) % 2 != 0) {
                nD *= 2;
                a0 *= 2;
                a1 *= 2;
            }
            int64_t am = (a0 + a1) / 2;
            stack.push_back(LargeBox{b.x0_S, b.x1_S, b.y0_S, b.y1_S, a0, am, nD, b.depth + 1});
            stack.push_back(LargeBox{b.x0_S, b.x1_S, b.y0_S, b.y1_S, am, a1, nD, b.depth + 1});
        } else if (dx >= dy && dx > 1) {
            int64_t xm = b.x0_S + dx / 2;
            stack.push_back(LargeBox{b.x0_S, xm, b.y0_S, b.y1_S, b.t0_a, b.t1_a, b.tD, b.depth + 1});
            stack.push_back(LargeBox{xm, b.x1_S, b.y0_S, b.y1_S, b.t0_a, b.t1_a, b.tD, b.depth + 1});
        } else if (dy > 1) {
            int64_t ym = b.y0_S + dy / 2;
            stack.push_back(LargeBox{b.x0_S, b.x1_S, b.y0_S, ym, b.t0_a, b.t1_a, b.tD, b.depth + 1});
            stack.push_back(LargeBox{b.x0_S, b.x1_S, ym, b.y1_S, b.t0_a, b.t1_a, b.tD, b.depth + 1});
        } else {
            std::lock_guard<std::mutex> lk(stats.fail_mtx);
            if (!stats.failed.load()) {
                stats.failed.store(true);
                stats.fail_reason = "box collapsed to point without certification";
            }
            return false;
        }
    }
    return true;
}

// ============================================================================
// REGIME 2: Small angles t in (0, 1/128] via exact singularity-free moving rails
// ============================================================================
struct Rail {
    int64_t base_S;
    int64_t slope_n;  // rational slope = slope_n / RAIL_D
};
constexpr int64_t RAIL_D = 83886080;  // 5 * 2^24: exact 0.2-grid cones + fine wall slopes

struct SmallBox {
    Rail xL, xR;
    Rail yL, yR;
    int64_t t0_a, t1_a;
    int64_t tD;
    int depth;
};

// Exact sharp lower bound on (R(t) - 0.5)/t = (1 - t)/(1 + t^2) on t in (0, t1]:
// Since (1 - t)/(1 + t^2) is strictly decreasing on [0, 1], its exact infimum on (0, t1]
// is (1 - t1)/(1 + t1^2) = (D^2 - t1*D)/(D^2 + t1^2)!
inline int64_t exact_wall_slope_n(int64_t t1_a, int64_t tD) {
    i128 D = tD;
    i128 D2 = D * D;
    i128 a = t1_a;
    return static_cast<int64_t>(fdiv(static_cast<i128>(RAIL_D) * (D2 - a * D), D2 + a * a));
}

inline bool moving_hRight_floor_S(int64_t x0_S, int64_t alpha_n, int64_t y0_S, int64_t beta_n,
                                  int64_t p_S, int64_t t0_a, int64_t t1_a, int64_t tD,
                                  int64_t& out_S) {
    i128 delta_S = static_cast<i128>(p_S) - y0_S;
    i128 half_S = SCALE / 2;
    i128 shift_S = half_S + delta_S;

    if (shift_S < 0 && t0_a == 0) return false;

    i128 D = tD;
    i128 D2 = D * D;
    i128 t0 = t0_a;
    i128 t1 = t1_a;
    i128 t0_2 = t0 * t0;
    i128 t1_2 = t1 * t1;

    i128 at_lo = (alpha_n >= 0) ? fdiv(static_cast<i128>(alpha_n) * SCALE * t0, RAIL_D * D)
                                : fdiv(static_cast<i128>(alpha_n) * SCALE * t1, RAIL_D * D);

    i128 num_u = half_S * (D2 + t0_2) * RAIL_D;
    if (delta_S >= 0) num_u -= 2 * delta_S * t1 * D * RAIL_D;
    else num_u -= 2 * delta_S * t0 * D * RAIL_D;
    if (beta_n >= 0) num_u += 2 * static_cast<i128>(beta_n) * SCALE * t0_2;
    else num_u += 2 * static_cast<i128>(beta_n) * SCALE * t1_2;
    i128 den_u = (num_u >= 0) ? ((D2 - t0_2) * RAIL_D) : ((D2 - t1_2) * RAIL_D);
    i128 u_lb = x0_S + at_lo + fdiv(num_u, den_u);

    i128 v_term1 = (shift_S >= 0) ? fdiv(shift_S * D, 2 * t1) : fdiv(shift_S * D, 2 * t0);
    i128 rem_S = half_S - delta_S;
    i128 v_term2_num = (rem_S >= 0) ? (rem_S * t0 * D * RAIL_D) : (rem_S * t1 * D * RAIL_D);
    if (beta_n >= 0) v_term2_num -= static_cast<i128>(beta_n) * SCALE * (D2 - t0_2);
    else v_term2_num -= static_cast<i128>(beta_n) * SCALE * (D2 - t1_2);
    i128 v_term2 = fdiv(v_term2_num, 2 * D2 * RAIL_D);
    i128 v_lb = x0_S + at_lo + v_term1 + v_term2;

    out_S = static_cast<int64_t>(std::min(u_lb, v_lb));
    return true;
}

inline bool moving_hLeft_ceil_S(int64_t x0_S, int64_t alpha_n, int64_t y0_S, int64_t beta_n,
                                int64_t p_S, int64_t t0_a, int64_t t1_a, int64_t tD,
                                int64_t& out_S) {
    i128 delta_S = static_cast<i128>(p_S) - y0_S;
    i128 half_S = SCALE / 2;
    i128 shift_S = half_S - delta_S;

    if (shift_S < 0 && t0_a == 0) return false;

    i128 D = tD;
    i128 D2 = D * D;
    i128 t0 = t0_a;
    i128 t1 = t1_a;
    i128 t0_2 = t0 * t0;
    i128 t1_2 = t1 * t1;

    i128 at_hi = (alpha_n >= 0) ? cdiv(static_cast<i128>(alpha_n) * SCALE * t1, RAIL_D * D)
                                : cdiv(static_cast<i128>(alpha_n) * SCALE * t0, RAIL_D * D);

    i128 num_u = -half_S * (D2 + t0_2) * RAIL_D;
    if (delta_S >= 0) num_u -= 2 * delta_S * t0 * D * RAIL_D;
    else num_u -= 2 * delta_S * t1 * D * RAIL_D;
    if (beta_n >= 0) num_u += 2 * static_cast<i128>(beta_n) * SCALE * t1_2;
    else num_u += 2 * static_cast<i128>(beta_n) * SCALE * t0_2;
    i128 den_u = (num_u >= 0) ? ((D2 - t1_2) * RAIL_D) : ((D2 - t0_2) * RAIL_D);
    i128 u_ub = x0_S + at_hi + cdiv(num_u, den_u);

    i128 v_term1 = (shift_S >= 0) ? cdiv(-shift_S * D, 2 * t1) : cdiv(-shift_S * D, 2 * t0);
    i128 sum_S = half_S + delta_S;
    i128 v_term2_num = (sum_S >= 0) ? (-sum_S * t0 * D * RAIL_D) : (-sum_S * t1 * D * RAIL_D);
    if (beta_n >= 0) v_term2_num -= static_cast<i128>(beta_n) * SCALE * (D2 - t1_2);
    else v_term2_num -= static_cast<i128>(beta_n) * SCALE * (D2 - t0_2);
    i128 v_term2 = cdiv(v_term2_num, 2 * D2 * RAIL_D);
    i128 v_ub = x0_S + at_hi + v_term1 + v_term2;

    out_S = static_cast<int64_t>(std::max(u_ub, v_ub));
    return true;
}

inline bool moving_vHigh_floor_S(int64_t x0_S, int64_t alpha_n, int64_t y0_S, int64_t beta_n,
                                 int64_t p_S, int64_t t0_a, int64_t t1_a, int64_t tD,
                                 int64_t& out_S) {
    return moving_hRight_floor_S(y0_S, beta_n, -x0_S, -alpha_n, -p_S, t0_a, t1_a, tD, out_S);
}

inline bool moving_vLow_ceil_S(int64_t x0_S, int64_t alpha_n, int64_t y0_S, int64_t beta_n,
                               int64_t p_S, int64_t t0_a, int64_t t1_a, int64_t tD,
                               int64_t& out_S) {
    return moving_hLeft_ceil_S(y0_S, beta_n, -x0_S, -alpha_n, -p_S, t0_a, t1_a, tD, out_S);
}

bool cert_small_box(const Board& B, const SmallBox& b, int64_t threshold, bool& used_mixed,
                    int64_t& out_min_lb) {
    used_mixed = false;
    const i128 target_S = static_cast<i128>(threshold) * SCALE;

    int64_t rmax = R_max_ceil_S(b.t0_a, b.t1_a, b.tD);
    auto rail_min = [&](const Rail& r) -> int64_t {
        i128 dt = (r.slope_n >= 0) ? b.t0_a : b.t1_a;
        return r.base_S + static_cast<int64_t>(fdiv(static_cast<i128>(r.slope_n) * SCALE * dt,
                                                    static_cast<i128>(RAIL_D) * b.tD));
    };
    auto rail_max = [&](const Rail& r) -> int64_t {
        i128 dt = (r.slope_n >= 0) ? b.t1_a : b.t0_a;
        return r.base_S + static_cast<int64_t>(cdiv(static_cast<i128>(r.slope_n) * SCALE * dt,
                                                    static_cast<i128>(RAIL_D) * b.tD));
    };
    int64_t xmin = rail_min(b.xL), xmax = rail_max(b.xR);
    int64_t ymin = rail_min(b.yL), ymax = rail_max(b.yR);
    int64_t patch_lo_S = PATCH_LO_10 * (SCALE / 10);
    int64_t patch_hi_S = PATCH_HI_10 * (SCALE / 10);

    if (threshold <= PATCH_DENSITY && xmin - rmax >= patch_lo_S && xmax + rmax <= patch_hi_S &&
        ymin - rmax >= patch_lo_S && ymax + rmax <= patch_hi_S) {
        out_min_lb = PATCH_DENSITY;
        return true;
    }

    if (threshold <= PATCH_DENSITY && b.t0_a > 0 && xmax >= 5200000000LL && ymax >= 5200000000LL) {
        int64_t lW = std::max<int64_t>(0, patch_lo_S + rmax - xmin);
        int64_t lE = std::max<int64_t>(0, xmax + rmax - patch_hi_S);
        int64_t lS = std::max<int64_t>(0, patch_lo_S + rmax - ymin);
        int64_t lN = std::max<int64_t>(0, ymax + rmax - patch_hi_S);
        i128 lsq = static_cast<i128>(lW) * lW + static_cast<i128>(lE) * lE +
                   static_cast<i128>(lS) * lS + static_cast<i128>(lN) * lN;
        int64_t pmin = cs_min_floor_S(b.t0_a, b.t1_a, b.tD);
        if (static_cast<i128>(PATCH_DENSITY) * lsq <=
            static_cast<i128>(2) * (PATCH_DENSITY - threshold) * pmin * SCALE) {
            out_min_lb = threshold;
            return true;
        }
    }

    Rail xr[2] = {b.xL, b.xR};
    Rail yr[2] = {b.yL, b.yR};
    i128 corner_sum[4] = {0, 0, 0, 0};
    std::vector<Cand4> cands;
    cands.reserve(64);

    int py_lo = std::max(0, static_cast<int>((ymin - 520000000LL) / (SCALE / 10)));
    int py_hi = std::min(140, static_cast<int>((ymax + 520000000LL) / (SCALE / 10)) + 1);
    for (int p = py_lo; p <= py_hi; ++p) {
        if (B.lines[p].empty()) continue;
        int64_t pS = p * (SCALE / 10);
        int64_t U[4], D[4];
        bool ok = true;
        for (int ix = 0; ix < 2 && ok; ++ix) {
            for (int iy = 0; iy < 2 && ok; ++iy) {
                int c = 2 * ix + iy;
                if (!moving_hRight_floor_S(xr[ix].base_S, xr[ix].slope_n, yr[iy].base_S,
                                           yr[iy].slope_n, pS, b.t0_a, b.t1_a, b.tD, U[c]) ||
                    !moving_hLeft_ceil_S(xr[ix].base_S, xr[ix].slope_n, yr[iy].base_S,
                                         yr[iy].slope_n, pS, b.t0_a, b.t1_a, b.tD, D[c])) {
                    ok = false;
                }
            }
        }
        if (!ok) continue;
        if (U[0] <= D[0] && U[1] <= D[1] && U[2] <= D[2] && U[3] <= D[3]) continue;
        int64_t maxU = std::max({U[0], U[1], U[2], U[3]});
        int64_t minD = std::min({D[0], D[1], D[2], D[3]});
        for (const auto& seg : B.lines[p]) {
            if (seg.b_S <= minD || seg.a_S >= maxU) continue;
            int64_t ov0 = std::min(seg.b_S, U[0]) - std::max(seg.a_S, D[0]);
            int64_t ov1 = std::min(seg.b_S, U[1]) - std::max(seg.a_S, D[1]);
            int64_t ov2 = std::min(seg.b_S, U[2]) - std::max(seg.a_S, D[2]);
            int64_t ov3 = std::min(seg.b_S, U[3]) - std::max(seg.a_S, D[3]);
            if (ov0 <= 0 && ov1 <= 0 && ov2 <= 0 && ov3 <= 0) continue;
            i128 w10 = static_cast<i128>(10) * seg.units;
            if (ov0 >= 0 && ov1 >= 0 && ov2 >= 0 && ov3 >= 0) {
                corner_sum[0] += w10 * ov0;
                corner_sum[1] += w10 * ov1;
                corner_sum[2] += w10 * ov2;
                corner_sum[3] += w10 * ov3;
            } else {
                cands.push_back(Cand4{{w10 * ov0, w10 * ov1, w10 * ov2, w10 * ov3}});
            }
        }
    }

    int px_lo = std::max(0, static_cast<int>((xmin - 520000000LL) / (SCALE / 10)));
    int px_hi = std::min(140, static_cast<int>((xmax + 520000000LL) / (SCALE / 10)) + 1);
    for (int p = px_lo; p <= px_hi; ++p) {
        if (B.lines[p].empty()) continue;
        int64_t pS = p * (SCALE / 10);
        int64_t U[4], D[4];
        bool ok = true;
        for (int ix = 0; ix < 2 && ok; ++ix) {
            for (int iy = 0; iy < 2 && ok; ++iy) {
                int c = 2 * ix + iy;
                if (!moving_vHigh_floor_S(xr[ix].base_S, xr[ix].slope_n, yr[iy].base_S,
                                          yr[iy].slope_n, pS, b.t0_a, b.t1_a, b.tD, U[c]) ||
                    !moving_vLow_ceil_S(xr[ix].base_S, xr[ix].slope_n, yr[iy].base_S,
                                        yr[iy].slope_n, pS, b.t0_a, b.t1_a, b.tD, D[c])) {
                    ok = false;
                }
            }
        }
        if (!ok) continue;
        if (U[0] <= D[0] && U[1] <= D[1] && U[2] <= D[2] && U[3] <= D[3]) continue;
        int64_t maxU = std::max({U[0], U[1], U[2], U[3]});
        int64_t minD = std::min({D[0], D[1], D[2], D[3]});
        for (const auto& seg : B.lines[p]) {
            if (seg.b_S <= minD || seg.a_S >= maxU) continue;
            int64_t ov0 = std::min(seg.b_S, U[0]) - std::max(seg.a_S, D[0]);
            int64_t ov1 = std::min(seg.b_S, U[1]) - std::max(seg.a_S, D[1]);
            int64_t ov2 = std::min(seg.b_S, U[2]) - std::max(seg.a_S, D[2]);
            int64_t ov3 = std::min(seg.b_S, U[3]) - std::max(seg.a_S, D[3]);
            if (ov0 <= 0 && ov1 <= 0 && ov2 <= 0 && ov3 <= 0) continue;
            i128 w10 = static_cast<i128>(10) * seg.units;
            if (ov0 >= 0 && ov1 >= 0 && ov2 >= 0 && ov3 >= 0) {
                corner_sum[0] += w10 * ov0;
                corner_sum[1] += w10 * ov1;
                corner_sum[2] += w10 * ov2;
                corner_sum[3] += w10 * ov3;
            } else {
                cands.push_back(Cand4{{w10 * ov0, w10 * ov1, w10 * ov2, w10 * ov3}});
            }
        }
    }

    if (std::min({corner_sum[0], corner_sum[1], corner_sum[2], corner_sum[3]}) >= target_S) {
        out_min_lb = static_cast<int64_t>(
            std::min({corner_sum[0], corner_sum[1], corner_sum[2], corner_sum[3]}) / SCALE);
        return true;
    }

    bool near_patch = false;
    if (xmax + 520000000LL > patch_lo_S && ymax + 520000000LL > patch_lo_S &&
        xmin - 520000000LL < patch_hi_S && ymin - 520000000LL < patch_hi_S) {
        near_patch = true;
        int64_t sy0 = (b.t0_a > 0) ? std::max(patch_lo_S, ymin - rmax)
                                   : std::max(patch_lo_S, std::max(b.yL.base_S, b.yR.base_S) - SCALE / 2);
        int64_t sy1 = (b.t0_a > 0) ? std::min(patch_hi_S, ymax + rmax)
                                   : std::min(patch_hi_S, std::min(b.yL.base_S, b.yR.base_S) + SCALE / 2);
        if (sy1 > sy0) {
            int64_t xm = xmin + (xmax - xmin) / 2;
            int64_t ym = ymin + (ymax - ymin) / 2;
            i128 ta_m = b.t0_a + b.t1_a;
            i128 tD_m = 2 * static_cast<i128>(b.tD);
            i128 D2m = tD_m * tD_m;
            i128 a2m = ta_m * ta_m;
            i128 cm = D2m - a2m;
            i128 sm = 2 * ta_m * tD_m;
            i128 dm = D2m + a2m;

            int64_t heights[40];
            int nh = 0;
            auto push_h = [&](i128 h) {
                if (h > sy0 && h < sy1 && nh < 38) heights[nh++] = static_cast<int64_t>(h);
            };
            heights[nh++] = sy0;
            heights[nh++] = sy1;
            int64_t t1_S = static_cast<int64_t>(cdiv(static_cast<i128>(b.t1_a) * SCALE, b.tD));
            push_h(static_cast<i128>(ymax) - SCALE / 2);
            push_h(static_cast<i128>(ymax) - SCALE / 2 + 2 * t1_S);
            push_h(static_cast<i128>(ymax) - SCALE / 2 + 4 * t1_S);
            push_h(static_cast<i128>(ymin) + SCALE / 2);
            push_h(static_cast<i128>(ymin) + SCALE / 2 - 2 * t1_S);
            push_h(static_cast<i128>(ymin) + SCALE / 2 - 4 * t1_S);
            i128 r_sum = fdiv((cm + sm) * (SCALE / 2), dm);
            i128 r_dif = fdiv((cm - sm) * (SCALE / 2), dm);
            push_h(ym - r_sum);
            push_h(ym + r_sum);
            push_h(ym - r_dif);
            push_h(ym + r_dif);
            if (sm > 0) {
                for (int64_t wall : {patch_lo_S, patch_hi_S}) {
                    i128 dx = static_cast<i128>(wall) - xm;
                    push_h(ym + fdiv(dm * (SCALE / 2) - cm * dx, sm));
                    push_h(ym + fdiv(-dm * (SCALE / 2) - cm * dx, sm));
                    push_h(ym + fdiv(dm * (SCALE / 2) + sm * dx, cm));
                    push_h(ym + fdiv(-dm * (SCALE / 2) + sm * dx, cm));
                }
            }
            for (int k = 1; k <= 6; ++k) push_h(sy0 + (sy1 - sy0) * k / 7);
            std::sort(heights, heights + nh);
            int m = 0;
            for (int i = 0; i < nh; ++i) {
                if (m == 0 || heights[i] > heights[m - 1]) heights[m++] = heights[i];
            }

            auto eval_sw = [&](int64_t hS, int64_t out[4]) -> bool {
                for (int ix = 0; ix < 2; ++ix) {
                    for (int iy = 0; iy < 2; ++iy) {
                        int c = 2 * ix + iy;
                        int64_t u, d;
                        if (!moving_hRight_floor_S(xr[ix].base_S, xr[ix].slope_n, yr[iy].base_S,
                                                   yr[iy].slope_n, hS, b.t0_a, b.t1_a, b.tD, u) ||
                            !moving_hLeft_ceil_S(xr[ix].base_S, xr[ix].slope_n, yr[iy].base_S,
                                                 yr[iy].slope_n, hS, b.t0_a, b.t1_a, b.tD, d)) {
                            return false;
                        }
                        out[c] = std::min(patch_hi_S, u) - std::max(patch_lo_S, d);
                    }
                }
                return true;
            };
            int64_t prev_h = heights[0];
            int64_t prev_w[4];
            bool prev_ok = eval_sw(prev_h, prev_w);
            for (int k = 1; k < m; ++k) {
                int64_t cur_h = heights[k];
                int64_t cur_w[4];
                bool cur_ok = eval_sw(cur_h, cur_w);
                if (prev_ok && cur_ok) {
                    int64_t dh = cur_h - prev_h;
                    int64_t s0 = prev_w[0] + cur_w[0];
                    int64_t s1 = prev_w[1] + cur_w[1];
                    int64_t s2 = prev_w[2] + cur_w[2];
                    int64_t s3 = prev_w[3] + cur_w[3];
                    if (s0 > 0 || s1 > 0 || s2 > 0 || s3 > 0) {
                        i128 c0 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s0, 2 * SCALE);
                        i128 c1 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s1, 2 * SCALE);
                        i128 c2 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s2, 2 * SCALE);
                        i128 c3 = fdiv(static_cast<i128>(PATCH_DENSITY) * dh * s3, 2 * SCALE);
                        if (c0 >= 0 && c1 >= 0 && c2 >= 0 && c3 >= 0) {
                            corner_sum[0] += c0;
                            corner_sum[1] += c1;
                            corner_sum[2] += c2;
                            corner_sum[3] += c3;
                        } else {
                            cands.push_back(Cand4{{c0, c1, c2, c3}});
                        }
                    }
                }
                prev_h = cur_h;
                prev_ok = cur_ok;
                for (int c = 0; c < 4; ++c) prev_w[c] = cur_w[c];
            }
        }
    }

    bool ok = greedy_boost_corners(corner_sum, cands, target_S);
    out_min_lb = static_cast<int64_t>(
        std::min({corner_sum[0], corner_sum[1], corner_sum[2], corner_sum[3]}) / SCALE);
    if (ok && near_patch) used_mixed = true;
    return ok;
}

bool verify_small_cell(const Board& B, int ix, int iy, int64_t threshold, int64_t L_S,
                       RegimeStats& stats, int max_depth = 34) {
    struct AxisBand {
        Rail lo, hi;
    };
    const int64_t CONE_W = 2 * RAIL_D;
    auto make_bands = [&](int idx) -> std::vector<AxisBand> {
        int64_t a = idx * (SCALE / 10);
        int64_t b = (idx + 1) * (SCALE / 10);
        int64_t left_lo_slope = (idx == 5 && L_S == 14 * SCALE) ? exact_wall_slope_n(1, 128) : 0;
        const int64_t ONE = RAIL_D;
        const int64_t STEP = RAIL_D / 5;  // exact 0.2
        std::vector<AxisBand> res;
        // Left cone [left_lo_slope, 1.0] split on exact 0.2 grid
        for (int k = 0; k < 5; ++k) {
            int64_t s0 = std::max(left_lo_slope, k * STEP);
            int64_t s1 = (k + 1) * STEP;
            if (s0 < s1) res.push_back(AxisBand{Rail{a, s0}, Rail{a, s1}});
        }
        res.push_back(AxisBand{Rail{a, std::max(left_lo_slope, ONE)}, Rail{a, CONE_W}});
        res.push_back(AxisBand{Rail{a, CONE_W}, Rail{b, -CONE_W}});
        res.push_back(AxisBand{Rail{b, -CONE_W}, Rail{b, -ONE}});
        // Right cone [-1.0, 0.0] split on exact 0.2 grid
        for (int k = -5; k < 0; ++k) {
            res.push_back(AxisBand{Rail{b, k * STEP}, Rail{b, (k + 1) * STEP}});
        }
        return res;
    };

    auto xbands = make_bands(ix);
    auto ybands = make_bands(iy);

    std::vector<SmallBox> stack;
    for (const auto& xb : xbands) {
        for (const auto& yb : ybands) {
            stack.push_back(SmallBox{xb.lo, xb.hi, yb.lo, yb.hi, 0, 1, 128, 0});
        }
    }

    while (!stack.empty()) {
        if (stats.failed.load(std::memory_order_relaxed)) return false;
        SmallBox b = stack.back();
        stack.pop_back();
        stats.boxes_checked.fetch_add(1, std::memory_order_relaxed);

        // Dynamic wall-feasibility tightening for wall cells (base == 0.5) as t1 shrinks!
        if (L_S == 14 * SCALE) {
            int64_t ws = exact_wall_slope_n(b.t1_a, b.tD);
            if (b.xL.base_S == SCALE / 2 && b.xL.slope_n < ws) b.xL.slope_n = ws;
            if (b.yL.base_S == SCALE / 2 && b.yL.slope_n < ws) b.yL.slope_n = ws;
            // If wall clip inverted a cone (xL > xR), it's infeasible / empty!
            if (b.xL.base_S == b.xR.base_S && b.xL.slope_n > b.xR.slope_n) {
                stats.cert_empty.fetch_add(1, std::memory_order_relaxed);
                continue;
            }
            if (b.yL.base_S == b.yR.base_S && b.yL.slope_n > b.yR.slope_n) {
                stats.cert_empty.fetch_add(1, std::memory_order_relaxed);
                continue;
            }
        }

        bool used_mixed = false;
        int64_t lb = 0;
        if (cert_small_box(B, b, threshold, used_mixed, lb)) {
            if (used_mixed)
                stats.cert_mixed.fetch_add(1, std::memory_order_relaxed);
            else
                stats.cert_lines.fetch_add(1, std::memory_order_relaxed);
            continue;
        }

        // Midpoint counterexample check for mutants:
        if (b.depth >= 3 && (b.depth % 3 == 0)) {
            int64_t ta_m = b.t0_a + b.t1_a;
            int64_t tD_m = 2 * b.tD;
            auto eval_rail = [&](const Rail& r) -> int64_t {
                return r.base_S + static_cast<int64_t>(fdiv(static_cast<i128>(r.slope_n) * SCALE * ta_m,
                                                            static_cast<i128>(RAIL_D) * tD_m));
            };
            int64_t xm = (eval_rail(b.xL) + eval_rail(b.xR)) / 2;
            int64_t ym = (eval_rail(b.yL) + eval_rail(b.yR)) / 2;
            int64_t rm_ceil = R_ceil_S(ta_m, tD_m);
            if (xm >= rm_ceil && xm <= L_S - rm_ceil && ym >= rm_ceil && ym <= L_S - rm_ceil) {
                auto ev = eval_exact_pose(B, xm, ym, ta_m, tD_m);
                if (ev.mass_ceil < threshold) {
                    std::lock_guard<std::mutex> lk(stats.fail_mtx);
                    if (!stats.failed.load()) {
                        stats.failed.store(true);
                        stats.has_ce = true;
                        stats.ce_x_S = xm;
                        stats.ce_y_S = ym;
                        stats.ce_ta = ta_m;
                        stats.ce_tD = tD_m;
                        stats.ce_mass = ev.mass_ceil;
                        stats.fail_reason = "exact counterexample pose found in small-angle regime";
                    }
                    return false;
                }
            }
        }

        if (b.depth >= max_depth) {
            std::lock_guard<std::mutex> lk(stats.fail_mtx);
            if (!stats.failed.load()) {
                stats.failed.store(true);
                stats.fail_reason = "max_depth exceeded in small-angle cell (" +
                                    std::to_string(ix) + "," + std::to_string(iy) + ") t=[" +
                                    std::to_string(b.t0_a) + "," + std::to_string(b.t1_a) + "]/" +
                                    std::to_string(b.tD) + " lb=" + std::to_string(lb);
            }
            return false;
        }

        int64_t x_base_span = b.xR.base_S - b.xL.base_S;
        int64_t y_base_span = b.yR.base_S - b.yL.base_S;
        int64_t x_slope_span = (x_base_span == 0) ? (b.xR.slope_n - b.xL.slope_n) : 0;
        int64_t y_slope_span = (y_base_span == 0) ? (b.yR.slope_n - b.yL.slope_n) : 0;

        // In the v-face formula, chord endpoint depends on slope beta with O(1) coefficient 1/2
        // (independent of t!), so effective cone width is (slope_span / RAIL_D) * 0.5 * SCALE!
        int64_t wx = (x_base_span > 0)
                         ? x_base_span
                         : static_cast<int64_t>((static_cast<i128>(x_slope_span) * (SCALE / 20)) / RAIL_D);
        int64_t wy = (y_base_span > 0)
                         ? y_base_span
                         : static_cast<int64_t>((static_cast<i128>(y_slope_span) * (SCALE / 20)) / RAIL_D);
        int64_t wt = static_cast<int64_t>((static_cast<i128>(b.t1_a - b.t0_a) * SCALE * 64) / b.tD);
        if (b.tD >= (1LL << 22)) wt = 0;

        bool did_split = false;
        if (x_slope_span >= 4 && wx >= wy && wx >= wt) {
            int64_t sm = b.xL.slope_n + x_slope_span / 2;
            stack.push_back(SmallBox{b.xL, Rail{b.xL.base_S, sm}, b.yL, b.yR, b.t0_a, b.t1_a, b.tD, b.depth + 1});
            stack.push_back(SmallBox{Rail{b.xL.base_S, sm}, b.xR, b.yL, b.yR, b.t0_a, b.t1_a, b.tD, b.depth + 1});
            did_split = true;
        } else if (y_slope_span >= 4 && wy >= wx && wy >= wt) {
            int64_t sm = b.yL.slope_n + y_slope_span / 2;
            stack.push_back(SmallBox{b.xL, b.xR, b.yL, Rail{b.yL.base_S, sm}, b.t0_a, b.t1_a, b.tD, b.depth + 1});
            stack.push_back(SmallBox{b.xL, b.xR, Rail{b.yL.base_S, sm}, b.yR, b.t0_a, b.t1_a, b.tD, b.depth + 1});
            did_split = true;
        } else if (x_base_span > 1 && wx >= wy && wx >= wt) {
            int64_t bm = b.xL.base_S + x_base_span / 2;
            int64_t sm = (b.xL.slope_n + b.xR.slope_n) / 2;
            auto eval_at = [&](const Rail& r, int64_t ta) -> i128 {
                return static_cast<i128>(r.base_S) * RAIL_D * b.tD +
                       static_cast<i128>(r.slope_n) * SCALE * ta;
            };
            Rail mid{bm, sm};
            if (eval_at(b.xL, b.t0_a) <= eval_at(mid, b.t0_a) &&
                eval_at(mid, b.t0_a) <= eval_at(b.xR, b.t0_a) &&
                eval_at(b.xL, b.t1_a) <= eval_at(mid, b.t1_a) &&
                eval_at(mid, b.t1_a) <= eval_at(b.xR, b.t1_a)) {
                stack.push_back(SmallBox{b.xL, mid, b.yL, b.yR, b.t0_a, b.t1_a, b.tD, b.depth + 1});
                stack.push_back(SmallBox{mid, b.xR, b.yL, b.yR, b.t0_a, b.t1_a, b.tD, b.depth + 1});
                did_split = true;
            }
        } else if (y_base_span > 1 && wy >= wt) {
            int64_t bm = b.yL.base_S + y_base_span / 2;
            int64_t sm = (b.yL.slope_n + b.yR.slope_n) / 2;
            auto eval_at = [&](const Rail& r, int64_t ta) -> i128 {
                return static_cast<i128>(r.base_S) * RAIL_D * b.tD +
                       static_cast<i128>(r.slope_n) * SCALE * ta;
            };
            Rail mid{bm, sm};
            if (eval_at(b.yL, b.t0_a) <= eval_at(mid, b.t0_a) &&
                eval_at(mid, b.t0_a) <= eval_at(b.yR, b.t0_a) &&
                eval_at(b.yL, b.t1_a) <= eval_at(mid, b.t1_a) &&
                eval_at(mid, b.t1_a) <= eval_at(b.yR, b.t1_a)) {
                stack.push_back(SmallBox{b.xL, b.xR, b.yL, mid, b.t0_a, b.t1_a, b.tD, b.depth + 1});
                stack.push_back(SmallBox{b.xL, b.xR, mid, b.yR, b.t0_a, b.t1_a, b.tD, b.depth + 1});
                did_split = true;
            }
        }

        if (!did_split) {
            int64_t nD = b.tD;
            int64_t a0 = b.t0_a, a1 = b.t1_a;
            if ((a1 - a0) % 2 != 0) {
                nD *= 2;
                a0 *= 2;
                a1 *= 2;
            }
            int64_t am = (a0 + a1) / 2;
            if (am == a0 || am == a1 || nD > (1LL << 24)) {
                std::lock_guard<std::mutex> lk(stats.fail_mtx);
                if (!stats.failed.load()) {
                    stats.failed.store(true);
                    stats.fail_reason = "small-angle t-split exhausted at (" +
                                        std::to_string(ix) + "," + std::to_string(iy) + ")";
                }
                return false;
            }
            stack.push_back(SmallBox{b.xL, b.xR, b.yL, b.yR, a0, am, nD, b.depth + 1});
            stack.push_back(SmallBox{b.xL, b.xR, b.yL, b.yR, am, a1, nD, b.depth + 1});
        }
    }
    return true;
}

struct AxisZeroResult {
    bool passed = true;
    int64_t min_mass = INT64_MAX;
    int min_ix = -1, min_iy = -1;
};

AxisZeroResult verify_axis_parallel_t0(const Board& B, int64_t threshold) {
    AxisZeroResult res;
    for (int ix = 5; ix <= 69; ++ix) {
        for (int iy = 5; iy <= 69; ++iy) {
            for (int dx = 0; dx <= 1; ++dx) {
                for (int dy = 0; dy <= 1; ++dy) {
                    int cx = ix + dx;
                    int cy = iy + dy;
                    int64_t m = 0;
                    for (int p = iy - 4; p <= iy + 5; ++p) {
                        for (int k = cx - 5; k < cx + 5; ++k) m += B.grid_density[p][k];
                    }
                    for (int p = ix - 4; p <= ix + 5; ++p) {
                        for (int k = cy - 5; k < cy + 5; ++k) m += B.grid_density[p][k];
                    }
                    int ox = std::max(0, std::min(cx + 5, 82) - std::max(cx - 5, 58));
                    int oy = std::max(0, std::min(cy + 5, 82) - std::max(cy - 5, 58));
                    m += static_cast<int64_t>(PATCH_DENSITY) * ox * oy / 100;
                    if (m < res.min_mass) {
                        res.min_mass = m;
                        res.min_ix = ix;
                        res.min_iy = iy;
                    }
                    if (m < threshold) res.passed = false;
                }
            }
        }
    }
    return res;
}

}  // namespace

int main(int argc, char** argv) {
    std::string data_path;
    std::string out_path;
    int threads = 8;
    bool run_controls = true;
    bool run_large = true;

    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--data-lean" && i + 1 < argc) data_path = argv[++i];
        else if (a == "--out" && i + 1 < argc) out_path = argv[++i];
        else if (a == "--threads" && i + 1 < argc) threads = std::stoi(argv[++i]);
        else if (a == "--no-controls") run_controls = false;
        else if (a == "--only-small") { run_large = false; run_controls = false; }
    }
    if (data_path.empty()) {
        std::cerr << "Usage: r1261_verify_s190 --data-lean <FundedData.lean> [--threads 8] [--out <json>]\n";
        return 2;
    }

    auto t_start = std::chrono::steady_clock::now();
    Board B = load_board_from_funded_data(data_path);

    bool mass_ok = (B.half_weight == EXPECTED_HALF_WEIGHT) &&
                   (B.total_mass == EXPECTED_TOTAL_MASS) &&
                   B.sym_x && B.sym_y &&
                   (190LL * DEFAULT_THRESHOLD > B.total_mass);
    assert(mass_ok);

    // 1. Direct exact t = 0 check
    auto t0_res = verify_axis_parallel_t0(B, DEFAULT_THRESHOLD);

    // 2. Regime 2 FIRST (fast diagnostic!): Small angles t in (0, 1/128] across all 65*65 = 4,225 cells
    std::vector<std::pair<int, int>> small_cells;
    for (int ix = 5; ix <= 69; ++ix) {
        for (int iy = 5; iy <= 69; ++iy) {
            small_cells.emplace_back(ix, iy);
        }
    }
    auto t_r2_start = std::chrono::steady_clock::now();
    RegimeStats r2_stats;
    std::atomic<size_t> r2_idx{0};
    {
        std::vector<std::thread> pool;
        for (int w = 0; w < threads; ++w) {
            pool.emplace_back([&]() {
                while (!r2_stats.failed.load(std::memory_order_relaxed)) {
                    size_t i = r2_idx.fetch_add(1, std::memory_order_relaxed);
                    if (i >= small_cells.size()) break;
                    verify_small_cell(B, small_cells[i].first, small_cells[i].second,
                                      DEFAULT_THRESHOLD, 14 * SCALE, r2_stats);
                }
            });
        }
        for (auto& th : pool) th.join();
    }
    auto t_r2_end = std::chrono::steady_clock::now();
    double r2_sec = std::chrono::duration<double>(t_r2_end - t_r2_start).count();
    bool r2_ok = !r2_stats.failed.load();

    // 3. Regime 1: Large angles t in [1/128, 7/16] across all 65*65*4 = 16,900 roots
    std::vector<LargeBox> large_roots;
    const int64_t t_bounds[5] = {1, 8, 16, 32, 56};
    for (int ix = 5; ix <= 69; ++ix) {
        for (int iy = 5; iy <= 69; ++iy) {
            for (int it = 0; it < 4; ++it) {
                large_roots.push_back(LargeBox{
                    ix * (SCALE / 10), (ix + 1) * (SCALE / 10),
                    iy * (SCALE / 10), (iy + 1) * (SCALE / 10),
                    t_bounds[it], t_bounds[it + 1], 128, 0});
            }
        }
    }

    auto t_r1_start = std::chrono::steady_clock::now();
    RegimeStats r1_stats;
    std::atomic<size_t> r1_idx{0};
    if (run_large) {
        std::vector<std::thread> pool;
        for (int w = 0; w < threads; ++w) {
            pool.emplace_back([&]() {
                while (!r1_stats.failed.load(std::memory_order_relaxed)) {
                    size_t i = r1_idx.fetch_add(1, std::memory_order_relaxed);
                    if (i >= large_roots.size()) break;
                    verify_large_root(B, large_roots[i], DEFAULT_THRESHOLD, 14 * SCALE, r1_stats);
                }
            });
        }
        for (auto& th : pool) th.join();
    }
    auto t_r1_end = std::chrono::steady_clock::now();
    double r1_sec = std::chrono::duration<double>(t_r1_end - t_r1_start).count();
    bool r1_ok = !r1_stats.failed.load();

    // 4. Controls K0-6a, K0-6b, K0-6c
    bool k6a_ok = false, k6b_ok = false, k6c_ok = false;
    int64_t k6a_open_sum = 0, k6a_open_min = INT64_MAX, k6a_closed_min = INT64_MAX;
    int k6a_open_below_T = 0;
    int64_t k6b_ce_mass = 0, k6c_ce_mass = 0;
    std::string k6b_pose, k6c_pose;

    if (run_controls) {
        // K0-6a: 14x14 grid open vs closed squares
        for (int i = 0; i < 14; ++i) {
            for (int j = 0; j < 14; ++j) {
                int64_t mo = 0, mc = 0;
                for (int p = 10 * j + 1; p < 10 * j + 10; ++p)
                    for (int k = 10 * i; k < 10 * i + 10; ++k) mo += B.grid_density[p][k];
                for (int p = 10 * i + 1; p < 10 * i + 10; ++p)
                    for (int k = 10 * j; k < 10 * j + 10; ++k) mo += B.grid_density[p][k];
                for (int p = 10 * j; p <= 10 * j + 10; ++p)
                    for (int k = 10 * i; k < 10 * i + 10; ++k) mc += B.grid_density[p][k];
                for (int p = 10 * i; p <= 10 * i + 10; ++p)
                    for (int k = 10 * j; k < 10 * j + 10; ++k) mc += B.grid_density[p][k];
                int ox = std::max(0, std::min(10 * (i + 1), 82) - std::max(10 * i, 58));
                int oy = std::max(0, std::min(10 * (j + 1), 82) - std::max(10 * j, 58));
                int64_t mp = static_cast<int64_t>(PATCH_DENSITY) * ox * oy / 100;
                mo += mp;
                mc += mp;
                k6a_open_sum += mo;
                if (mo < k6a_open_min) k6a_open_min = mo;
                if (mc < k6a_closed_min) k6a_closed_min = mc;
                if (mo < DEFAULT_THRESHOLD) ++k6a_open_below_T;
            }
        }
        k6a_ok = (k6a_open_sum <= B.total_mass) && (k6a_open_min < DEFAULT_THRESHOLD) &&
                 (k6a_closed_min >= DEFAULT_THRESHOLD);

        // K0-6b: Perturbed threshold mutant: T' = 999,700,000 (> patch density 999,600,000)
        RegimeStats m1_stats;
        verify_large_root(B, LargeBox{65 * (SCALE / 10), 66 * (SCALE / 10),
                                      65 * (SCALE / 10), 66 * (SCALE / 10), 1, 8, 128, 0},
                          999700000LL, 14 * SCALE, m1_stats);
        k6b_ok = m1_stats.failed.load() && m1_stats.has_ce && (m1_stats.ce_mass < 999700000LL);
        k6b_ce_mass = m1_stats.ce_mass;
        k6b_pose = "[" + std::to_string(m1_stats.ce_x_S) + "/1e9, " +
                   std::to_string(m1_stats.ce_y_S) + "/1e9, " +
                   std::to_string(m1_stats.ce_ta) + "/" + std::to_string(m1_stats.ce_tD) + "]";

        // K0-6c: Enlarged container side mutant: L = 14.02, small-angle cell ix=135 (x in [13.5, 13.6])
        // with t in [1/1024, 1/256] (feasible in [0, 14.02]^2 since R(t) <= 0.504, 14.02 - 0.504 = 13.516!)
        RegimeStats m2_stats;
        verify_large_root(B, LargeBox{13505000000LL, 13515000000LL,
                                      510000000LL, 550000000LL, 1, 4, 1024, 0},
                          DEFAULT_THRESHOLD, 14020000000LL, m2_stats);
        k6c_ok = m2_stats.failed.load() && m2_stats.has_ce && (m2_stats.ce_mass < DEFAULT_THRESHOLD);
        k6c_ce_mass = m2_stats.ce_mass;
        k6c_pose = "[" + std::to_string(m2_stats.ce_x_S) + "/1e9, " +
                   std::to_string(m2_stats.ce_y_S) + "/1e9, " +
                   std::to_string(m2_stats.ce_ta) + "/" + std::to_string(m2_stats.ce_tD) + "]";
    }

    auto t_end = std::chrono::steady_clock::now();
    double total_sec = std::chrono::duration<double>(t_end - t_start).count();
    bool all_ok = mass_ok && t0_res.passed && run_large && r1_ok && r2_ok &&
                  (!run_controls || (k6a_ok && k6b_ok && k6c_ok));

    std::ostringstream oss;
    oss << "{\n"
        << "  \"verdict_s190_eq_14_independently_decided\": " << (all_ok ? "true" : "false") << ",\n"
        << "  \"wall_seconds\": " << total_sec << ",\n"
        << "  \"threads\": " << threads << ",\n"
        << "  \"measure\": {\n"
        << "    \"seed_count\": " << B.seed_count << ",\n"
        << "    \"expanded_h_edges\": " << B.raw_edge_count << ",\n"
        << "    \"merged_h_segments\": " << B.merged_seg_count << ",\n"
        << "    \"half_weight\": " << B.half_weight << ",\n"
        << "    \"patch_mass\": " << EXPECTED_PATCH_MASS << ",\n"
        << "    \"total_mass\": " << B.total_mass << ",\n"
        << "    \"threshold\": " << DEFAULT_THRESHOLD << ",\n"
        << "    \"exclusion_margin_190T_minus_M\": " << (190LL * DEFAULT_THRESHOLD - B.total_mass) << ",\n"
        << "    \"exact_mirror_sym_x\": " << (B.sym_x ? "true" : "false") << ",\n"
        << "    \"exact_mirror_sym_y\": " << (B.sym_y ? "true" : "false") << "\n"
        << "  },\n"
        << "  \"regime3_axis_parallel_t0\": {\n"
        << "    \"passed\": " << (t0_res.passed ? "true" : "false") << ",\n"
        << "    \"cells_checked\": 4225,\n"
        << "    \"min_open_limit_mass\": " << t0_res.min_mass << ",\n"
        << "    \"min_cell\": [" << t0_res.min_ix << ", " << t0_res.min_iy << "]\n"
        << "  },\n"
        << "  \"regime2_small_angles_0_to_1_128\": {\n"
        << "    \"passed\": " << (r2_ok ? "true" : "false") << ",\n"
        << "    \"wall_seconds\": " << r2_sec << ",\n"
        << "    \"cells\": " << small_cells.size() << ",\n"
        << "    \"boxes_checked\": " << r2_stats.boxes_checked.load() << ",\n"
        << "    \"cert_empty\": " << r2_stats.cert_empty.load() << ",\n"
        << "    \"cert_lines\": " << r2_stats.cert_lines.load() << ",\n"
        << "    \"cert_mixed\": " << r2_stats.cert_mixed.load() << ",\n"
        << "    \"fail_reason\": \"" << r2_stats.fail_reason << "\"\n"
        << "  },\n"
        << "  \"regime1_large_angles_1_128_to_7_16\": {\n"
        << "    \"passed\": " << (r1_ok ? "true" : "false") << ",\n"
        << "    \"wall_seconds\": " << r1_sec << ",\n"
        << "    \"roots\": " << large_roots.size() << ",\n"
        << "    \"boxes_checked\": " << r1_stats.boxes_checked.load() << ",\n"
        << "    \"cert_empty\": " << r1_stats.cert_empty.load() << ",\n"
        << "    \"cert_area\": " << r1_stats.cert_area.load() << ",\n"
        << "    \"cert_lines\": " << r1_stats.cert_lines.load() << ",\n"
        << "    \"cert_mixed\": " << r1_stats.cert_mixed.load() << ",\n"
        << "    \"fail_reason\": \"" << r1_stats.fail_reason << "\"\n"
        << "  },\n"
        << "  \"controls_K0_6\": {\n"
        << "    \"K0-6a_grid_consistency\": {\n"
        << "      \"passed\": " << (k6a_ok ? "true" : "false") << ",\n"
        << "      \"open_196_sum\": " << k6a_open_sum << ",\n"
        << "      \"open_min\": " << k6a_open_min << ",\n"
        << "      \"open_below_T_count\": " << k6a_open_below_T << ",\n"
        << "      \"closed_min\": " << k6a_closed_min << "\n"
        << "    },\n"
        << "    \"K0-6b_threshold_mutant\": {\n"
        << "      \"passed\": " << (k6b_ok ? "true" : "false") << ",\n"
        << "      \"mutant_threshold\": 999700000,\n"
        << "      \"counterexample_mass\": " << k6b_ce_mass << ",\n"
        << "      \"counterexample_pose\": \"" << k6b_pose << "\"\n"
        << "    },\n"
        << "    \"K0-6c_enlarged_side_14_02_mutant\": {\n"
        << "      \"passed\": " << (k6c_ok ? "true" : "false") << ",\n"
        << "      \"mutant_side\": \"14.02\",\n"
        << "      \"counterexample_mass\": " << k6c_ce_mass << ",\n"
        << "      \"counterexample_pose\": \"" << k6c_pose << "\"\n"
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
