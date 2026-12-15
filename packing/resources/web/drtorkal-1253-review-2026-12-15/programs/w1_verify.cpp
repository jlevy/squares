// Clean-room C++17 independent 5-stage verifier for issue #1253 (W1 addendum).
// Independently decides:
//   1. six:      6-center exclusions (omitted 0, 1, 3) at side 1.767 + NC1 at 1.768
//   2. uniform:  8,206 canonical occupancy masks at side 4.676 + NC3 at side 5.0
//   3. adaptive: surviving non-Bidwell masks + all 5 submission adaptive masks + NC2 (Bidwell mask)
//   4. capture:  Bidwell mask 7-split capture (< 0.14950) + NC4 (tampered reference)
//   5. reduce:   local region reductions (17, 16, wide) + NC5 (enlarged side 4.690)
//
// Written purely from the mathematical specifications (global/cover.md, sieve/README.md,
// capture/README.md, regions/README.md). Zero producer code copied.

#include "w1_kernel.hpp"

#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

namespace {

using namespace w1;

// ============================================================================
// Reference centers from regions/README.md (exact units of 10^-5).
// ============================================================================

struct RefCenter {
    const char* name;
    i64 x;
    i64 y;
};

constexpr std::array<RefCenter, 17> kRef17 = {{
    {"SW",  50000,  50000},
    {"SE", 417553,  50000},
    {"U",  150000,  50000},
    {"O",  317553,  50000},
    {"V",   50000, 150000},
    {"W",  417553, 150000},
    {"NW",  50000, 417553},
    {"NE", 417553, 417553},
    {"A",   70420, 270420},
    {"B",  143604, 338804},
    {"C",  155674, 211294},
    {"D",  228858, 279678},
    {"E",  229529, 142668},
    {"F",  302713, 211052},
    {"P",  234732, 417553},
    {"G",  324507, 337249},
    {"Q",  417553, 261346},
}};

int ref_index(const std::string& nm) {
    for (int i = 0; i < 17; ++i) {
        if (nm == kRef17[i].name) return i;
    }
    assert(false && "unknown reference label");
    return -1;
}

// ============================================================================
// Geometry helpers: 7 inner cells and 16 outer cells.
// ============================================================================

Poly make_rect(i64 x0, i64 y0, i64 x1, i64 y1) {
    return convex_hull({{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}});
}

Poly rot90_ccw_centered(const Poly& p) {
    std::vector<Pt> out;
    out.reserve(p.size());
    for (const Pt& v : p) out.push_back({-v.y, v.x});
    return convex_hull(std::move(out));
}

Poly shift_poly(const Poly& p, i64 dx, i64 dy) {
    Poly out;
    out.reserve(p.size());
    for (const Pt& v : p) out.push_back({v.x + dx, v.y + dy});
    return out;
}

Poly reflect_desc_diag_box(const Poly& p, i64 S) {
    std::vector<Pt> out;
    out.reserve(p.size());
    for (const Pt& v : p) out.push_back({S - v.y, S - v.x});
    return convex_hull(std::move(out));
}

// Build 7 inner cells in centered coordinates [-D, D]^2 at scale R.
std::array<Poly, 7> make_inner7_centered(i64 R, i64 D_r) {
    assert(R % 1000 == 0);
    i64 c44 = (44 * R) / 100;
    i64 c375 = (375 * R) / 1000;
    i64 c30 = (30 * R) / 100;
    return {{
        convex_hull({{0, c44}, {c375, c30}, {c375, -c30}, {0, -c44}, {-c375, -c30}, {-c375, c30}}),
        convex_hull({{c375, c30}, {D_r, c44}, {D_r, -c44}, {c375, -c30}}),
        convex_hull({{-c375, c30}, {-D_r, c44}, {-D_r, -c44}, {-c375, -c30}}),
        convex_hull({{0, D_r}, {D_r, D_r}, {D_r, c44}, {c375, c30}, {0, c44}}),
        convex_hull({{0, D_r}, {-D_r, D_r}, {-D_r, c44}, {-c375, c30}, {0, c44}}),
        convex_hull({{0, -D_r}, {D_r, -D_r}, {D_r, -c44}, {c375, -c30}, {0, -c44}}),
        convex_hull({{0, -D_r}, {-D_r, -D_r}, {-D_r, -c44}, {-c375, -c30}, {0, -c44}}),
    }};
}

// Build all 23 cells (0..15 outer, 16..22 inner) in centered coordinates for box side S_r.
std::array<Poly, 23> make_23_cells_centered(i64 R, i64 S_r) {
    assert(S_r % 2 == 0 && R % 1000 == 0);
    const i64 M_r = S_r / 2;
    const i64 A_r = (135 * R) / 100;
    const i64 B_r = (1455 * R) / 1000;
    const i64 E_r = M_r - A_r;  // corner inner boundary (0.988 * R at S=4.676)
    const i64 D_r = M_r - B_r;  // inner square half-side (0.883 * R at S=4.676)

    // Side strip dividers at -E_r/3 and +E_r/3, rounded outward.
    const i64 neg_div_fl = static_cast<i64>(floor_div(-static_cast<i128>(E_r), 3));
    const i64 neg_div_ce = static_cast<i64>(ceil_div(-static_cast<i128>(E_r), 3));
    const i64 pos_div_fl = static_cast<i64>(floor_div(static_cast<i128>(E_r), 3));
    const i64 pos_div_ce = static_cast<i64>(ceil_div(static_cast<i128>(E_r), 3));

    std::array<Poly, 4> base = {{
        make_rect(-M_r, -M_r, -E_r, -E_r),
        make_rect(-E_r, -M_r, neg_div_ce, -D_r),
        make_rect(neg_div_fl, -M_r, pos_div_ce, -D_r),
        make_rect(pos_div_fl, -M_r, E_r, -D_r),
    }};

    std::array<Poly, 23> cells;
    for (int k = 0; k < 4; ++k) {
        for (int r = 0; r < 4; ++r) {
            Poly p = base[r];
            for (int t = 0; t < k; ++t) p = rot90_ccw_centered(p);
            cells[k * 4 + r] = std::move(p);
        }
    }
    auto inn = make_inner7_centered(R, D_r);
    for (int j = 0; j < 7; ++j) cells[16 + j] = std::move(inn[j]);
    return cells;
}

// ============================================================================
// Independent 8,206-mask canonical orbit enumerator (global/cover.md).
// ============================================================================

struct MaskRec {
    uint32_t outer;  // 16-bit occupancy (bit i = cell i occupied)
    uint32_t inner;  // 7-bit occupancy (bit j = inner cell j occupied)
    std::string outer_str;
    std::string inner_str;
    int m;           // number of inner centers (1..5)
};

std::vector<MaskRec> enumerate_8206_masks() {
    // Inner cell coordinates for V4 reflections:
    // 0:(0,0), 1:(1,0), 2:(-1,0), 3:(1,1), 4:(-1,1), 5:(1,-1), 6:(-1,-1)
    const std::array<std::pair<int, int>, 7> icoord = {{
        {0, 0}, {1, 0}, {-1, 0}, {1, 1}, {-1, 1}, {1, -1}, {-1, -1}
    }};
    auto find_inner = [&](int x, int y) -> int {
        for (int j = 0; j < 7; ++j) {
            if (icoord[j].first == x && icoord[j].second == y) return j;
        }
        assert(false);
        return -1;
    };

    // V4 actions on (outer_idx, inner_idx):
    // 0: id, 1: flip_x (i -> (4-i)%16, (-x,y)), 2: flip_y (i -> (12-i)%16, (x,-y)),
    // 3: rot180 (i -> (8+i)%16, (-x,-y)).
    auto v4_outer = [](int g, int i) -> int {
        switch (g) {
            case 0: return i;
            case 1: return (4 - i + 16) % 16;
            case 2: return (12 - i + 16) % 16;
            default: return (8 + i) % 16;
        }
    };
    auto v4_inner = [&](int g, int j) -> int {
        auto [x, y] = icoord[j];
        if (g == 1) return find_inner(-x, y);
        if (g == 2) return find_inner(x, -y);
        if (g == 3) return find_inner(-x, -y);
        return j;
    };

    std::vector<MaskRec> out;
    out.reserve(8206);

    // Helper: generate combinations of k items from 0..n-1 in lexicographic order.
    auto gen_combs = [](int n, int k) -> std::vector<std::vector<int>> {
        std::vector<std::vector<int>> res;
        if (k == 0) { res.push_back({}); return res; }
        std::vector<int> c(k);
        for (int i = 0; i < k; ++i) c[i] = i;
        while (true) {
            res.push_back(c);
            int idx = k - 1;
            while (idx >= 0 && c[idx] == n - k + idx) --idx;
            if (idx < 0) break;
            ++c[idx];
            for (int j = idx + 1; j < k; ++j) c[j] = c[j - 1] + 1;
        }
        return res;
    };

    for (int m = 1; m <= 5; ++m) {
        auto hole_sets = gen_combs(16, m - 1);
        auto inn_sets = gen_combs(7, m);

        for (const auto& holes : hole_sets) {
            // Canonicalize holes under full D4: i -> (4*t + s*i) mod 16.
            bool is_min = true;
            for (int t = 0; t < 4 && is_min; ++t) {
                for (int s : {1, -1}) {
                    std::vector<int> img;
                    img.reserve(holes.size());
                    for (int h : holes) img.push_back(((4 * t + s * h) % 16 + 16) % 16);
                    std::sort(img.begin(), img.end());
                    if (img < holes) { is_min = false; break; }
                }
            }
            if (!is_min) continue;

            // Find V4 stabilizer of `holes`.
            std::vector<int> stab;
            for (int g = 0; g < 4; ++g) {
                std::vector<int> img;
                img.reserve(holes.size());
                for (int h : holes) img.push_back(v4_outer(g, h));
                std::sort(img.begin(), img.end());
                if (img == holes) stab.push_back(g);
            }

            uint32_t omask = (1u << 16) - 1u;
            for (int h : holes) omask &= ~(1u << h);
            std::string ostr(16, '1');
            for (int h : holes) ostr[h] = '0';

            for (const auto& inn : inn_sets) {
                bool inn_min = true;
                for (int g : stab) {
                    std::vector<int> img;
                    img.reserve(inn.size());
                    for (int j : inn) img.push_back(v4_inner(g, j));
                    std::sort(img.begin(), img.end());
                    if (img < inn) { inn_min = false; break; }
                }
                if (!inn_min) continue;

                uint32_t imask = 0;
                std::string istr(7, '0');
                for (int j : inn) { imask |= (1u << j); istr[j] = '1'; }
                out.push_back({omask, imask, ostr, istr, m});
            }
        }
    }
    return out;
}

// ============================================================================
// Stage 1: Six-center exclusion (global/cover.md).
// ============================================================================

struct SixCaseResult {
    int omitted;
    i64 side_r;
    bool excluded;
    int nodes;
    int max_depth;
    double wall_s;
};

SixCaseResult run_six_case(int omitted, i64 D_r, int max_depth, int max_nodes) {
    auto t0 = std::chrono::steady_clock::now();
    AdaptiveParams P;
    P.R = 100000;
    P.N = 1000000;
    P.T = 32768;
    P.trunc_margin = 12;
    P.has_walls = false;
    P.dist_skip = 142000;

    auto inner7 = make_inner7_centered(P.R, D_r);
    std::vector<Domain> init_doms;
    init_doms.reserve(6);
    for (int c = 0; c < 7; ++c) {
        if (c == omitted) continue;
        Domain d;
        const int nbins = 16;
        const i64 w = P.T / nbins;
        for (int k = 0; k < nbins; ++k) {
            d.push_back({k * w, (k + 1) * w, inner7[c]});
        }
        init_doms.push_back(std::move(d));
    }

    int nodes = 0;
    int reached_depth = 0;
    bool hit_limit = false;

    auto dfs = [&](auto& self, std::vector<Domain> doms, int depth) -> bool {
        ++nodes;
        if (depth > reached_depth) reached_depth = depth;
        if (nodes > max_nodes) { hit_limit = true; return false; }

        if (propagate_all(doms, P, 10)) return true;

        // Refine angles whenever a square has <= 24 live bins (down to width 8),
        // so that near the 0.00077 gap at 45 deg angle discretization is sharp.
        if (depth >= 1) {
            if (bisect_angles(doms, P, 24, 8)) return true;
            if (propagate_all(doms, P, 8)) return true;
        }
        if (depth >= max_depth) { hit_limit = true; return false; }

        // Pick widest position coordinate, and also track widest angle span.
        std::size_t best_sq = 0;
        int best_ax = 0;
        i64 best_w = -1;
        i64 best_mid = 0;
        std::size_t best_ang_sq = 0;
        i64 best_ang_w = -1;
        i64 best_ang_mid = 0;
        for (std::size_t i = 0; i < doms.size(); ++i) {
            BBox b = domain_bbox(doms[i]);
            i64 wx = b.xmax - b.xmin;
            i64 wy = b.ymax - b.ymin;
            if (wx > best_w) {
                best_w = wx; best_sq = i; best_ax = 0;
                best_mid = static_cast<i64>(floor_div(static_cast<i128>(b.xmin) + b.xmax, 2));
            }
            if (wy > best_w) {
                best_w = wy; best_sq = i; best_ax = 1;
                best_mid = static_cast<i64>(floor_div(static_cast<i128>(b.ymin) + b.ymax, 2));
            }
            i64 amin = doms[i][0].a, amax = doms[i][0].b;
            for (const Bin& bin : doms[i]) {
                if (bin.a < amin) amin = bin.a;
                if (bin.b > amax) amax = bin.b;
            }
            i64 aw = amax - amin;
            if (aw > best_ang_w) {
                best_ang_w = aw;
                best_ang_sq = i;
                best_ang_mid = static_cast<i64>(floor_div(static_cast<i128>(amin) + amax, 2));
            }
        }
        bool do_angle = (best_w < 12000 && best_ang_w > 64) || (best_w <= 1 && best_ang_w > 8);
        if (!do_angle && best_w <= 1) return false;

        for (int side = 0; side < 2; ++side) {
            auto child = doms;
            bool empty = do_angle
                ? split_angle(child, best_ang_sq, best_ang_mid, side, P)
                : split_position(child, best_sq, best_ax, best_mid, side);
            if (empty) {
                ++nodes;
                continue;
            }
            if (!self(self, std::move(child), depth + 1)) return false;
        }
        return true;
    };

    bool excluded = dfs(dfs, std::move(init_doms), 0) && !hit_limit;
    double wall_s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return {omitted, 2 * D_r, excluded, nodes, reached_depth, wall_s};
}

// ============================================================================
// Stage 2: Uniform multi-resolution sieve (8,206 masks).
// ============================================================================

struct UniformResult {
    std::string status;  // "K8", "K16", "K32", "K64", "tree", "forward"
    int nodes = 0;
};

// Build 129-point equal-angle nested breakpoints on [0, T].
std::vector<i64> build_master_bp128(i64 T) {
    const double pi = std::acos(-1.0);
    std::vector<i64> bp(129);
    bp[0] = 0;
    for (int k = 1; k < 128; ++k) {
        double theta = (pi / 2.0) * (static_cast<double>(k) / 128.0);
        bp[k] = static_cast<i64>(std::llround(static_cast<double>(T) * std::tan(theta / 2.0)));
        assert(bp[k] > bp[k - 1]);
    }
    bp[128] = T;
    assert(bp[128] > bp[127]);
    return bp;
}

struct UniformBundle {
    i64 R = 20000;
    i64 N = 26000;
    i64 T = 1000000;
    i64 S_r = 93520;  // 4.676 * 20000
    std::array<Poly, 23> cells;
    UniformGrid g8, g16, g32, g64, g128;

    static UniformBundle create(i64 S_r_, i64 trunc_margin_) {
        UniformBundle B;
        B.S_r = S_r_;
        B.cells = make_23_cells_centered(B.R, B.S_r);
        auto bp128 = build_master_bp128(B.T);
        B.g8   = UniformGrid::build(8,   B.R, B.N, B.T, trunc_margin_, bp128);
        B.g16  = UniformGrid::build(16,  B.R, B.N, B.T, trunc_margin_, bp128);
        B.g32  = UniformGrid::build(32,  B.R, B.N, B.T, trunc_margin_, bp128);
        B.g64  = UniformGrid::build(64,  B.R, B.N, B.T, trunc_margin_, bp128);
        B.g128 = UniformGrid::build(128, B.R, B.N, B.T, trunc_margin_, bp128);
        return B;
    }
};

// Refine UniformSquare state from K to 2*K (exact nested child inheritance + wall clip).
std::vector<UniformSquare> refine_uniform_2x(const std::vector<UniformSquare>& cur,
                                             const UniformGrid& g_fine, i64 half_side_r) {
    const int Kf = g_fine.K;
    const int Kc = Kf / 2;
    std::vector<UniformSquare> out(cur.size());
    for (std::size_t s = 0; s < cur.size(); ++s) {
        out[s].polys.resize(Kf);
        out[s].h.assign(Kf, std::vector<i128>(4 * Kf, 0));
        out[s].dirty.assign(Kf, 1);
        out[s].live_count = 0;
        for (int bc = 0; bc < Kc; ++bc) {
            if (cur[s].polys[bc].empty()) continue;
            for (int sub = 0; sub < 2; ++sub) {
                int bf = 2 * bc + sub;
                i64 lim = half_side_r - g_fine.wall_hw[bf];
                out[s].polys[bf] = clip_box(cur[s].polys[bc], -lim, lim, -lim, lim);
                if (!out[s].polys[bf].empty()) ++out[s].live_count;
            }
        }
        out[s].bbox_dirty = true;
    }
    return out;
}

UniformResult eval_uniform_mask(const MaskRec& mask, const UniformBundle& B, int tree_max_depth = 10) {
    const i64 half_side_r = B.S_r / 2;
    std::vector<int> active_cells;
    active_cells.reserve(17);
    for (int i = 0; i < 16; ++i) {
        if ((mask.outer >> i) & 1u) active_cells.push_back(i);
    }
    for (int j = 0; j < 7; ++j) {
        if ((mask.inner >> j) & 1u) active_cells.push_back(16 + j);
    }
    assert(active_cells.size() == 17);

    auto init_state = [&](const UniformGrid& g) {
        std::vector<UniformSquare> st(17);
        for (int s = 0; s < 17; ++s) {
            st[s].init(g, B.cells[active_cells[s]], half_side_r);
        }
        return st;
    };

    // Pass 1: K=8
    auto st8 = init_state(B.g8);
    if (propagate_uniform(st8, B.g8, 6)) return {"K8", 0};

    // Pass 2: K=16 (inherit polygons from K=8 — sound because K=16 refines K=8)
    auto st16 = refine_uniform_2x(st8, B.g16, half_side_r);
    if (propagate_uniform(st16, B.g16, 8)) return {"K16", 0};

    // Pass 3: K=32
    auto st32 = refine_uniform_2x(st16, B.g32, half_side_r);
    if (propagate_uniform(st32, B.g32, 12)) return {"K32", 0};

    // Pass 4: K=64
    auto st64 = refine_uniform_2x(st32, B.g64, half_side_r);
    if (propagate_uniform(st64, B.g64, 16)) return {"K64", 0};

    // Pass 5: Position tree restarted from full cells (exact sieve/README.md protocol).
    int nodes = 0;
    auto dfs = [&](auto& self, std::vector<UniformSquare> st, int depth, int cur_K) -> bool {
        ++nodes;
        const UniformGrid* gp = &B.g16;
        int target_K = 16;
        int sweeps = 8;
        if (depth >= 10) { target_K = 128; gp = &B.g128; sweeps = 14; }
        else if (depth >= 6) { target_K = 64; gp = &B.g64; sweeps = 12; }
        else if (depth >= 2) { target_K = 32; gp = &B.g32; sweeps = 10; }

        while (cur_K < target_K) {
            if (cur_K == 16) { st = refine_uniform_2x(st, B.g32, half_side_r); cur_K = 32; }
            else if (cur_K == 32) { st = refine_uniform_2x(st, B.g64, half_side_r); cur_K = 64; }
            else if (cur_K == 64) { st = refine_uniform_2x(st, B.g128, half_side_r); cur_K = 128; }
        }
        if (propagate_uniform(st, *gp, sweeps)) return true;
        if (depth >= tree_max_depth) return false;

        // Pick square & coordinate with widest bounding box.
        std::size_t best_sq = 0;
        int best_ax = 0;
        i64 best_w = -1;
        i64 best_mid = 0;
        for (std::size_t s = 0; s < 17; ++s) {
            st[s].ensure_bbox();
            i64 wx = st[s].bbox.xmax - st[s].bbox.xmin;
            i64 wy = st[s].bbox.ymax - st[s].bbox.ymin;
            if (wx > best_w) {
                best_w = wx; best_sq = s; best_ax = 0;
                best_mid = static_cast<i64>(floor_div(static_cast<i128>(st[s].bbox.xmin) + st[s].bbox.xmax, 2));
            }
            if (wy > best_w) {
                best_w = wy; best_sq = s; best_ax = 1;
                best_mid = static_cast<i64>(floor_div(static_cast<i128>(st[s].bbox.ymin) + st[s].bbox.ymax, 2));
            }
        }
        if (best_w <= 1) return false;

        for (int side = 0; side < 2; ++side) {
            auto child = st;
            i64 a = (best_ax == 0) ? (side == 0 ? 1 : -1) : 0;
            i64 b = (best_ax == 1) ? (side == 0 ? 1 : -1) : 0;
            i128 c = (side == 0) ? static_cast<i128>(best_mid) : -static_cast<i128>(best_mid);
            child[best_sq].live_count = 0;
            for (int kb = 0; kb < cur_K; ++kb) {
                if (child[best_sq].polys[kb].empty()) continue;
                child[best_sq].polys[kb] = clip_halfplane(child[best_sq].polys[kb], a, b, c);
                child[best_sq].dirty[kb] = 1;
                if (!child[best_sq].polys[kb].empty()) ++child[best_sq].live_count;
            }
            child[best_sq].bbox_dirty = true;
            if (child[best_sq].live_count == 0) {
                ++nodes;
                continue;
            }
            if (!self(self, std::move(child), depth + 1, cur_K)) return false;
        }
        return true;
    };

    auto tree_init = init_state(B.g16);
    if (dfs(dfs, std::move(tree_init), 0, 16)) {
        return {"tree", nodes};
    }
    return {"forward", nodes};
}

// ============================================================================
// Stage 3: Adaptive branch-and-bound (sieve/README.md).
// ============================================================================

struct AdaptiveResult {
    std::string outer_str;
    std::string inner_str;
    bool excluded;
    int nodes;
    int max_depth;
    double wall_s;
};

AdaptiveResult run_adaptive_mask(const std::string& outer_str, const std::string& inner_str,
                                 i64 S_r = 467600, int max_depth = 22, int max_nodes = 4000) {
    auto t0 = std::chrono::steady_clock::now();
    AdaptiveParams P;
    P.R = 100000;
    P.N = 1000000;
    P.T = 32768;
    P.trunc_margin = (2 * S_r + P.R - 1) / P.R + 2;
    P.has_walls = true;
    P.wall_min = 0;
    P.wall_max = S_r;
    P.dist_skip = 142000;

    auto cells_c = make_23_cells_centered(P.R, S_r);
    const i64 M_r = S_r / 2;

    std::vector<int> active_cells;
    for (int i = 0; i < 16; ++i) if (outer_str[i] == '1') active_cells.push_back(i);
    for (int j = 0; j < 7; ++j) if (inner_str[j] == '1') active_cells.push_back(16 + j);
    assert(active_cells.size() == 17);

    std::vector<Domain> init_doms(17);
    const i64 init_w = P.T / 8;
    for (int s = 0; s < 17; ++s) {
        Poly cell = shift_poly(cells_c[active_cells[s]], M_r, M_r);
        for (int k = 0; k < 8; ++k) {
            i64 a = k * init_w;
            i64 b = (k + 1) * init_w;
            Poly p = clip_to_walls(cell, a, b, P);
            if (!p.empty()) init_doms[s].push_back({a, b, std::move(p)});
        }
    }

    int nodes = 0;
    int reached_depth = 0;
    bool hit_limit = false;

    auto run_stages = [&](std::vector<Domain>& doms, int nstages) -> bool {
        for (int st = 0; st < nstages; ++st) {
            if (propagate_all(doms, P, 8)) return true;
            if (bisect_angles(doms, P, 16, 2)) return true;
        }
        if (propagate_all(doms, P, 8)) return true;
        return false;
    };

    auto dfs = [&](auto& self, std::vector<Domain> doms, int depth) -> bool {
        ++nodes;
        if (depth > reached_depth) reached_depth = depth;
        if (nodes > max_nodes) { hit_limit = true; return false; }

        int nstages = (depth == 0) ? 3 : 1;
        if (run_stages(doms, nstages)) return true;
        if (depth >= max_depth) { hit_limit = true; return false; }

        // Clean-room branching heuristic:
        // First localize wide position spans (prioritizing inner cells); once position
        // boxes tighten below 0.25 units, branch on the tilted/interior square with the
        // largest live angular measure, splitting at its median live bin boundary so
        // every split strictly halves live bins (never landing in an empty gap).
        std::size_t best_pos_sq = 0;
        int best_pos_ax = 0;
        i64 best_pos_w = -1;
        i64 best_pos_mid = 0;

        std::size_t best_ang_sq = 0;
        i64 best_ang_score = -1;
        i64 best_ang_mid = 0;

        for (std::size_t s = 0; s < 17; ++s) {
            BBox b = domain_bbox(doms[s]);
            i64 wx = b.xmax - b.xmin;
            i64 wy = b.ymax - b.ymin;
            bool is_inner = (active_cells[s] >= 16);
            bool is_corner = (active_cells[s] < 16 && (active_cells[s] % 4 == 0));
            i64 cx = (b.xmin + b.xmax) / 2;
            i64 cy = (b.ymin + b.ymax) / 2;
            bool away_from_wall = (cx > 65000 && cx < S_r - 65000 && cy > 65000 && cy < S_r - 65000);

            i64 pos_bonus = is_inner ? 15000 : 0;
            if (wx + pos_bonus > best_pos_w) {
                best_pos_w = wx + pos_bonus;
                best_pos_sq = s;
                best_pos_ax = 0;
                best_pos_mid = static_cast<i64>(floor_div(static_cast<i128>(b.xmin) + b.xmax, 2));
            }
            if (wy + pos_bonus > best_pos_w) {
                best_pos_w = wy + pos_bonus;
                best_pos_sq = s;
                best_pos_ax = 1;
                best_pos_mid = static_cast<i64>(floor_div(static_cast<i128>(b.ymin) + b.ymax, 2));
            }

            i64 live_aw = 0;
            for (const Bin& bin : doms[s]) live_aw += (bin.b - bin.a);
            if (live_aw > 32) {
                i64 weight = is_inner ? 6 : (away_from_wall ? 5 : (is_corner ? 1 : 2));
                i64 score = live_aw * weight;
                if (score > best_ang_score) {
                    best_ang_score = score;
                    best_ang_sq = s;
                    if (doms[s].size() >= 2) {
                        best_ang_mid = doms[s][doms[s].size() / 2].a;
                    } else {
                        best_ang_mid = static_cast<i64>(
                            floor_div(static_cast<i128>(doms[s][0].a) + doms[s][0].b, 2));
                    }
                }
            }
        }

        BBox bsel = domain_bbox(doms[best_pos_sq]);
        i64 raw_pos_w = (best_pos_ax == 0) ? (bsel.xmax - bsel.xmin) : (bsel.ymax - bsel.ymin);

        bool do_angle = (raw_pos_w < 25000 && best_ang_score > 0);
        if (!do_angle && raw_pos_w <= 1) {
            if (best_ang_score > 0) do_angle = true;
            else return false;
        }

        for (int side = 0; side < 2; ++side) {
            auto child = doms;
            bool empty = do_angle
                ? split_angle(child, best_ang_sq, best_ang_mid, side, P)
                : split_position(child, best_pos_sq, best_pos_ax, best_pos_mid, side);
            if (empty) {
                ++nodes;
                continue;
            }
            if (!self(self, std::move(child), depth + 1)) return false;
        }
        return true;
    };

    bool excluded = dfs(dfs, std::move(init_doms), 0) && !hit_limit;
    double wall_s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return {outer_str, inner_str, excluded, nodes, reached_depth, wall_s};
}

// ============================================================================
// Stage 4: Capture of Bidwell mask (capture/README.md).
// ============================================================================

struct CaptureLeaf {
    std::string path;
    bool empty;
    i64 max_err;  // in 1/100000 units (0 if empty)
};

struct CaptureResult {
    bool passed;
    int empty_leaves;
    int captured_leaves;
    int failed_leaves;
    i64 max_captured_err;
    int covered_words_128;
    std::vector<CaptureLeaf> leaves;
    double wall_s;
};

CaptureResult run_capture(i64 err_cap = 14950, int tamper_sq = -1, i64 tamper_dy = 0) {
    auto t0 = std::chrono::steady_clock::now();
    AdaptiveParams P;
    P.R = 100000;
    P.N = 1000000;
    P.T = 32768;
    P.trunc_margin = 12;
    P.has_walls = true;
    P.wall_min = 0;
    P.wall_max = 467600;
    P.dist_skip = 142000;

    const i64 S_r = 467600;
    const i64 M_r = S_r / 2;
    auto cells_c = make_23_cells_centered(P.R, S_r);

    // Exact reflected cell assignment from capture/README.md lines 62-66:
    // Outer after reflection (canonical i -> reflected (8-i)%16):
    //   0:SW, 1:U, 2:E, 3:O, 4:SE, 5:W, 6:Q, 8:NE, 9:G, 10:P, 11:B, 12:NW, 13:A, 15:V
    // Inner before reflection (canonical inner id):
    //   2:D, 3:C, 5:F
    struct Assign { const char* name; int canonical_cell; };
    const std::array<Assign, 17> assign = {{
        {"SW", (8 - 0 + 16) % 16},
        {"U",  (8 - 1 + 16) % 16},
        {"E",  (8 - 2 + 16) % 16},
        {"O",  (8 - 3 + 16) % 16},
        {"SE", (8 - 4 + 16) % 16},
        {"W",  (8 - 5 + 16) % 16},
        {"Q",  (8 - 6 + 16) % 16},
        {"NE", (8 - 8 + 16) % 16},
        {"G",  (8 - 9 + 16) % 16},
        {"P",  (8 - 10 + 16) % 16},
        {"B",  (8 - 11 + 16) % 16},
        {"NW", (8 - 12 + 16) % 16},
        {"A",  (8 - 13 + 16) % 16},
        {"V",  (8 - 15 + 16) % 16},
        {"D",  16 + 2},
        {"C",  16 + 3},
        {"F",  16 + 5},
    }};

    // Verify canonical cells match outer holes 1 & 10 and inner 2, 3, 5!
    {
        uint32_t om = 0, im = 0;
        for (const auto& a : assign) {
            if (a.canonical_cell < 16) om |= (1u << a.canonical_cell);
            else im |= (1u << (a.canonical_cell - 16));
        }
        uint32_t exp_o = ((1u << 16) - 1u) & ~(1u << 1) & ~(1u << 10);
        uint32_t exp_i = (1u << 2) | (1u << 3) | (1u << 5);
        assert(om == exp_o && im == exp_i);
    }

    // Build initial domains indexed by kRef17 order (0..16).
    std::vector<Domain> init_doms(17);
    const i64 init_w = P.T / 8;
    for (const auto& a : assign) {
        int idx = ref_index(a.name);
        Poly cell_box = shift_poly(cells_c[a.canonical_cell], M_r, M_r);
        Poly cell_refl = reflect_desc_diag_box(cell_box, S_r);
        for (int k = 0; k < 8; ++k) {
            i64 lo = k * init_w;
            i64 hi = (k + 1) * init_w;
            Poly p = clip_to_walls(cell_refl, lo, hi, P);
            if (!p.empty()) init_doms[idx].push_back({lo, hi, std::move(p)});
        }
    }

    // Build reference array (optionally tampered for NC4).
    std::array<Pt, 17> refs;
    for (int i = 0; i < 17; ++i) {
        refs[i] = {kRef17[i].x, kRef17[i].y};
        if (i == tamper_sq) refs[i].y += tamper_dy;
    }

    // Fixed 7-split plan from capture/README.md lines 142-150.
    struct PlanStep { const char* name; int axis; i64 cut; };  // axis: 0=x, 1=y, 2=angle
    const std::array<PlanStep, 7> plan = {{
        {"B",  1, 358000},
        {"A",  0,  80000},
        {"W",  0, 386000},
        {"SW", 1,  64500},
        {"G",  2,  14336},
        {"F",  2,  13312},
        {"D",  2,  14336},
    }};

    auto run_stages = [&](std::vector<Domain>& doms, int nstages) -> bool {
        for (int st = 0; st < nstages; ++st) {
            if (propagate_all(doms, P, 6)) return true;
            if (bisect_angles(doms, P, 24, 2)) return true;
        }
        if (propagate_all(doms, P, 6)) return true;
        return false;
    };

    auto max_ref_error = [&](const std::vector<Domain>& doms) -> i64 {
        i64 err = 0;
        for (int i = 0; i < 17; ++i) {
            BBox b = domain_bbox(doms[i]);
            i64 ex = std::max(std::abs(b.xmin - refs[i].x), std::abs(b.xmax - refs[i].x));
            i64 ey = std::max(std::abs(b.ymin - refs[i].y), std::abs(b.ymax - refs[i].y));
            err = std::max(err, std::max(ex, ey));
        }
        return err;
    };

    CaptureResult res{};
    res.max_captured_err = 0;

    auto dfs = [&](auto& self, std::vector<Domain> doms, int depth, const std::string& path) -> void {
        int nstages = (depth == 0) ? 4 : (depth == 7 ? 6 : 1);
        if (run_stages(doms, nstages)) {
            res.leaves.push_back({path, true, 0});
            ++res.empty_leaves;
            return;
        }
        if (depth == 7) {
            i64 err = max_ref_error(doms);
            res.leaves.push_back({path, false, err});
            if (err <= err_cap) {
                ++res.captured_leaves;
                if (err > res.max_captured_err) res.max_captured_err = err;
            } else {
                ++res.failed_leaves;
            }
            return;
        }
        int sq = ref_index(plan[depth].name);
        int ax = plan[depth].axis;
        i64 cut = plan[depth].cut;
        for (int side = 0; side < 2; ++side) {
            auto child = doms;
            bool empty = (ax == 2)
                ? split_angle(child, sq, cut, side, P)
                : split_position(child, sq, ax, cut, side);
            std::string cpath = path + (side == 0 ? '0' : '1');
            if (empty) {
                res.leaves.push_back({cpath, true, 0});
                ++res.empty_leaves;
            } else {
                self(self, std::move(child), depth + 1, cpath);
            }
        }
    };

    dfs(dfs, std::move(init_doms), 0, "");

    // Verify exact prefix-free cover of all 128 depth-7 binary words.
    int covered = 0;
    for (int w = 0; w < 128; ++w) {
        std::string ws(7, '0');
        for (int b = 0; b < 7; ++b) ws[b] = ((w >> (6 - b)) & 1) ? '1' : '0';
        int matches = 0;
        for (const auto& lf : res.leaves) {
            if (ws.compare(0, lf.path.size(), lf.path) == 0) ++matches;
        }
        if (matches == 1) ++covered;
    }
    res.covered_words_128 = covered;
    res.passed = (covered == 128) && (res.failed_leaves == 0) && (res.captured_leaves > 0);
    res.wall_s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return res;
}

// ============================================================================
// Stage 5: Local region reductions (17, 16, wide) (regions/README.md).
// ============================================================================

struct BoxRow {
    std::string name;
    i64 xmin, xmax, ymin, ymax, amin, amax;
};

struct ReduceResult {
    std::string mode;
    i64 S_r;
    i64 radius_r;
    int sweeps;
    int empty_branches;
    int surviving_branches;
    std::vector<std::string> surviving_paths;
    std::vector<BoxRow> boxes;
    i64 max_coord_err;
    double wall_s;
};

ReduceResult run_reduce(const std::string& mode, i64 S_override = -1) {
    auto t0 = std::chrono::steady_clock::now();
    const bool is_16 = (mode == "16");
    const bool is_wide = (mode == "wide");
    const bool is_nc5 = (S_override > 0);

    AdaptiveParams P;
    P.R = 100000;
    P.N = 1000000;
    P.T = 32768;
    P.wall_min = 0;
    P.wall_max = is_nc5 ? S_override : (is_wide ? 467600 : 467560);
    P.trunc_margin = (2 * P.wall_max + P.R - 1) / P.R + 2;
    P.has_walls = true;
    P.dist_skip = 142000;

    const i64 radius_r = is_16 ? 10000 : 15000;
    const std::size_t max_bins = is_nc5 ? 24 : (is_wide ? 70 : 36);
    const int final_stages = is_nc5 ? 5 : (is_wide ? 13 : 8);

    // Active squares (omit O in mode 16).
    std::vector<int> active_refs;
    for (int i = 0; i < 17; ++i) {
        if (is_16 && std::string(kRef17[i].name) == "O") continue;
        active_refs.push_back(i);
    }
    const std::size_t M = active_refs.size();

    auto local_idx = [&](const std::string& nm) -> std::size_t {
        for (std::size_t k = 0; k < M; ++k) {
            if (nm == kRef17[active_refs[k]].name) return k;
        }
        assert(false);
        return 0;
    };

    // Build initial domains per regions/README.md line 32-34:
    // A..F: [0, 32768], G: [-32768, 0], others: [-14336, 14336], width 1024.
    std::vector<Domain> init_doms(M);
    for (std::size_t k = 0; k < M; ++k) {
        const auto& rc = kRef17[active_refs[k]];
        std::string nm(rc.name);
        i64 alo = -14336, ahi = 14336;
        if (nm == "A" || nm == "B" || nm == "C" || nm == "D" || nm == "E" || nm == "F") {
            alo = 0; ahi = 32768;
        } else if (nm == "G") {
            alo = -32768; ahi = 0;
        }
        Poly rbox = make_rect(rc.x - radius_r, rc.y - radius_r, rc.x + radius_r, rc.y + radius_r);
        for (i64 a = alo; a < ahi; a += 1024) {
            i64 b = a + 1024;
            Poly p = clip_to_walls(rbox, a, b, P);
            if (!p.empty()) init_doms[k].push_back({a, b, std::move(p)});
        }
    }

    struct SplitSpec { const char* name; i64 cut; };
    std::vector<SplitSpec> splits;
    if (is_16) {
        splits = {{"F", 13312}};
    } else {
        splits = {{"F", 13312}, {"G", -13312}, {"D", 14336}};
    }

    ReduceResult res{};
    res.mode = mode;
    res.S_r = P.wall_max;
    res.radius_r = radius_r;

    // Union of all surviving leaves (if > 1 survives, still soundly enclosed!).
    std::vector<BoxRow> accum(M);
    bool has_accum = false;

    auto run_stages = [&](std::vector<Domain>& doms, int nstages) -> bool {
        for (int st = 0; st < nstages; ++st) {
            if (propagate_all(doms, P, 8, &res.sweeps)) return true;
            if (bisect_angles(doms, P, max_bins, 2)) return true;
        }
        if (propagate_all(doms, P, 12, &res.sweeps)) return true;
        return false;
    };

    auto dfs = [&](auto& self, std::vector<Domain> doms, std::size_t depth, const std::string& path) -> void {
        int nstages = (depth == splits.size()) ? final_stages : 2;
        if (run_stages(doms, nstages)) {
            ++res.empty_branches;
            return;
        }
        if (depth == splits.size()) {
            ++res.surviving_branches;
            res.surviving_paths.push_back(path);
            for (std::size_t k = 0; k < M; ++k) {
                BBox b = domain_bbox(doms[k]);
                i64 amin = doms[k][0].a, amax = doms[k][0].b;
                for (const Bin& bin : doms[k]) {
                    if (bin.a < amin) amin = bin.a;
                    if (bin.b > amax) amax = bin.b;
                }
                if (!has_accum) {
                    accum[k] = {kRef17[active_refs[k]].name, b.xmin, b.xmax, b.ymin, b.ymax, amin, amax};
                } else {
                    accum[k].xmin = std::min(accum[k].xmin, b.xmin);
                    accum[k].xmax = std::max(accum[k].xmax, b.xmax);
                    accum[k].ymin = std::min(accum[k].ymin, b.ymin);
                    accum[k].ymax = std::max(accum[k].ymax, b.ymax);
                    accum[k].amin = std::min(accum[k].amin, amin);
                    accum[k].amax = std::max(accum[k].amax, amax);
                }
            }
            has_accum = true;
            return;
        }
        std::size_t sq = local_idx(splits[depth].name);
        i64 cut = splits[depth].cut;
        for (int side = 0; side < 2; ++side) {
            auto child = doms;
            if (split_angle(child, sq, cut, side, P)) {
                ++res.empty_branches;
                continue;
            }
            self(self, std::move(child), depth + 1, path + (side == 0 ? '0' : '1'));
        }
    };

    dfs(dfs, std::move(init_doms), 0, "");

    if (has_accum) {
        res.boxes = accum;
        res.max_coord_err = 0;
        for (std::size_t k = 0; k < M; ++k) {
            const auto& rc = kRef17[active_refs[k]];
            i64 ex = std::max(std::abs(accum[k].xmin - rc.x), std::abs(accum[k].xmax - rc.x));
            i64 ey = std::max(std::abs(accum[k].ymin - rc.y), std::abs(accum[k].ymax - rc.y));
            res.max_coord_err = std::max(res.max_coord_err, std::max(ex, ey));
        }
    }
    res.wall_s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return res;
}

void write_boxes_file(const std::string& path, const std::vector<BoxRow>& rows) {
    std::ofstream ofs(path);
    assert(ofs.good());
    for (const auto& r : rows) {
        ofs << r.name << ' ' << r.xmin << ' ' << r.xmax << ' '
            << r.ymin << ' ' << r.ymax << ' ' << r.amin << ' ' << r.amax << '\n';
    }
}

}  // namespace

int main(int argc, char** argv) {
    std::cout << std::unitbuf;
    std::string stage = "all";
    std::string out_dir = ".";
    int threads = 8;

    for (int i = 1; i < argc; ++i) {
        std::string arg(argv[i]);
        if (arg == "--stage" && i + 1 < argc) stage = argv[++i];
        else if (arg == "--out-dir" && i + 1 < argc) out_dir = argv[++i];
        else if (arg == "--threads" && i + 1 < argc) threads = std::stoi(argv[++i]);
        else {
            std::cerr << "Usage: " << argv[0]
                      << " [--stage all|six|uniform|adaptive|capture|reduce|ubsan-smoke]"
                      << " [--out-dir DIR] [--threads N]\n";
            return 2;
        }
    }

    auto t_global = std::chrono::steady_clock::now();

    if (stage == "ubsan-smoke") {
        std::cout << "[ubsan-smoke] Testing all 5 clean-room stages under sanitizers...\n";
        auto s0 = run_six_case(0, 88350, 12, 500);
        assert(s0.excluded);
        std::cout << "  six omitted-0: excluded=" << s0.excluded << " nodes=" << s0.nodes << "\n";

        auto masks = enumerate_8206_masks();
        assert(masks.size() == 8206);
        auto ub = UniformBundle::create(93520, 10);
        int exc_cnt = 0;
        for (int idx : {0, 1, 2, 10, 50, 200, 1000, 4000, 8000}) {
            auto ur = eval_uniform_mask(masks[idx], ub, 6);
            if (ur.status != "forward") ++exc_cnt;
        }
        std::cout << "  uniform sample (9 masks incl. tree mask 0): excluded=" << exc_cnt << "/9\n";
        assert(exc_cnt == 9);

        auto ad0 = run_adaptive_mask("1011101111111111", "0110010", 467600, 18, 2000);
        assert(ad0.excluded);
        std::cout << "  adaptive mask 1: excluded=" << ad0.excluded << " nodes=" << ad0.nodes << "\n";

        auto cap = run_capture();
        assert(cap.passed);
        std::cout << "  capture: empty=" << cap.empty_leaves
                  << " captured=" << cap.captured_leaves
                  << " max_err=" << cap.max_captured_err << "\n";

        auto red16 = run_reduce("16");
        assert(red16.surviving_branches == 1);
        std::cout << "  reduce 16: sweeps=" << red16.sweeps
                  << " surviving=" << red16.surviving_branches
                  << " max_err=" << red16.max_coord_err << "\n";

        std::cout << "[ubsan-smoke] ALL PASSED with zero UB!\n";
        return 0;
    }

    std::ostringstream json;
    json << std::fixed << std::setprecision(4);
    json << "{\n";
    bool first_json_field = true;
    auto comma = [&]() {
        if (!first_json_field) json << ",\n";
        first_json_field = false;
    };

    // ------------------------------------------------------------------------
    // Stage 1: six
    // ------------------------------------------------------------------------
    if (stage == "all" || stage == "six") {
        std::cout << "=== Stage 1: six (6-center exclusions) ===\n";
        auto r0 = run_six_case(0, 88350, 32, 20000);
        auto r1 = run_six_case(1, 88350, 32, 20000);
        auto r3 = run_six_case(3, 88350, 32, 20000);
        // NC1: feasible side 1.768 (D = 0.8840), omitted 1 MUST remain unresolved!
        auto nc1 = run_six_case(1, 88400, 14, 1000);

        std::cout << "  omitted 0 (1.767): excluded=" << r0.excluded << " nodes=" << r0.nodes
                  << " depth=" << r0.max_depth << " wall=" << r0.wall_s << "s\n";
        std::cout << "  omitted 1 (1.767): excluded=" << r1.excluded << " nodes=" << r1.nodes
                  << " depth=" << r1.max_depth << " wall=" << r1.wall_s << "s\n";
        std::cout << "  omitted 3 (1.767): excluded=" << r3.excluded << " nodes=" << r3.nodes
                  << " depth=" << r3.max_depth << " wall=" << r3.wall_s << "s\n";
        std::cout << "  NC1 omitted 1 (1.768): excluded=" << nc1.excluded
                  << " (expected 0!) nodes=" << nc1.nodes << " wall=" << nc1.wall_s << "s\n";

        bool six_ok = r0.excluded && r1.excluded && r3.excluded && (!nc1.excluded);
        assert(six_ok);

        comma();
        json << "  \"six\": {\n"
             << "    \"all_three_excluded\": " << (r0.excluded && r1.excluded && r3.excluded ? "true" : "false") << ",\n"
             << "    \"omitted_0\": {\"excluded\": " << (r0.excluded ? "true" : "false") << ", \"nodes\": " << r0.nodes << ", \"max_depth\": " << r0.max_depth << ", \"wall_s\": " << r0.wall_s << "},\n"
             << "    \"omitted_1\": {\"excluded\": " << (r1.excluded ? "true" : "false") << ", \"nodes\": " << r1.nodes << ", \"max_depth\": " << r1.max_depth << ", \"wall_s\": " << r1.wall_s << "},\n"
             << "    \"omitted_3\": {\"excluded\": " << (r3.excluded ? "true" : "false") << ", \"nodes\": " << r3.nodes << ", \"max_depth\": " << r3.max_depth << ", \"wall_s\": " << r3.wall_s << "},\n"
             << "    \"total_nodes\": " << (r0.nodes + r1.nodes + r3.nodes) << ",\n"
             << "    \"nc1_side_1768_refused_exclusion\": " << (!nc1.excluded ? "true" : "false") << ",\n"
             << "    \"nc1_nodes\": " << nc1.nodes << "\n"
             << "  }";
    }

    // ------------------------------------------------------------------------
    // Stage 2: uniform (8,206 masks)
    // ------------------------------------------------------------------------
    std::vector<MaskRec> forwarded_masks;
    if (stage == "all" || stage == "uniform") {
        std::cout << "=== Stage 2: uniform (8,206 canonical masks, " << threads << " threads) ===\n";
        auto t0 = std::chrono::steady_clock::now();
        auto masks = enumerate_8206_masks();
        assert(masks.size() == 8206);
        std::array<int, 6> by_m{};
        for (const auto& mk : masks) by_m[mk.m]++;
        assert(by_m[1] == 3 && by_m[2] == 54 && by_m[3] == 599 && by_m[4] == 2589 && by_m[5] == 4961);

        auto ub = UniformBundle::create(93520, 10);  // 4.676 * 20000
        std::vector<UniformResult> results(masks.size());
        std::atomic<std::size_t> next_idx{0};

        auto worker = [&]() {
            while (true) {
                std::size_t idx = next_idx.fetch_add(1);
                if (idx >= masks.size()) break;
                results[idx] = eval_uniform_mask(masks[idx], ub, 10);
            }
        };

        std::vector<std::thread> pool;
        int nthr = std::max(1, threads);
        for (int t = 0; t < nthr; ++t) pool.emplace_back(worker);
        for (auto& th : pool) th.join();

        std::map<std::string, int> counts;
        int tree_nodes_total = 0;
        for (std::size_t i = 0; i < masks.size(); ++i) {
            counts[results[i].status]++;
            tree_nodes_total += results[i].nodes;
            if (results[i].status == "forward") {
                forwarded_masks.push_back(masks[i]);
            }
        }
        double wall_s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

        // NC3: mask 0 (1111111111111111 1000000, excluded at 4.676) MUST NOT be excluded at S = 5.0!
        auto ub_5 = UniformBundle::create(100000, 12);  // 5.0 * 20000
        auto nc3 = eval_uniform_mask(masks[0], ub_5, 4);
        bool nc3_ok = (nc3.status == "forward");
        assert(nc3_ok);

        std::cout << "  K8=" << counts["K8"] << " K16=" << counts["K16"]
                  << " K32=" << counts["K32"] << " K64=" << counts["K64"]
                  << " tree=" << counts["tree"] << " (nodes=" << tree_nodes_total << ")"
                  << " forward=" << counts["forward"]
                  << " wall=" << wall_s << "s\n";
        for (const auto& fm : forwarded_masks) {
            std::cout << "    forwarded: " << fm.outer_str << " " << fm.inner_str << "\n";
        }
        std::cout << "  NC3 mask0 at S=5.0: status=" << nc3.status << " (expected forward!)\n";

        comma();
        json << "  \"uniform\": {\n"
             << "    \"total_masks\": " << masks.size() << ",\n"
             << "    \"counts\": {"
             << "\"K8\": " << counts["K8"] << ", "
             << "\"K16\": " << counts["K16"] << ", "
             << "\"K32\": " << counts["K32"] << ", "
             << "\"K64\": " << counts["K64"] << ", "
             << "\"tree\": " << counts["tree"] << ", "
             << "\"forward\": " << counts["forward"] << "},\n"
             << "    \"tree_nodes_total\": " << tree_nodes_total << ",\n"
             << "    \"forwarded_masks\": [";
        for (std::size_t i = 0; i < forwarded_masks.size(); ++i) {
            if (i > 0) json << ", ";
            json << "\"" << forwarded_masks[i].outer_str << " " << forwarded_masks[i].inner_str << "\"";
        }
        json << "],\n"
             << "    \"wall_s\": " << wall_s << ",\n"
             << "    \"nc3_side_5_0_refused_exclusion\": " << (nc3_ok ? "true" : "false") << "\n"
             << "  }";
    }

    // ------------------------------------------------------------------------
    // Stage 3: adaptive
    // ------------------------------------------------------------------------
    if (stage == "all" || stage == "adaptive") {
        std::cout << "=== Stage 3: adaptive (forwarded non-Bidwell masks + all 5 submission masks) ===\n";
        const std::string bidwell_o = "1011111111011111";
        const std::string bidwell_i = "0011010";

        // Always include the 5 submission-forwarded masks plus any additional Stage-2 survivors.
        std::vector<std::pair<std::string, std::string>> to_check = {
            {"1011101111111111", "0110010"},
            {"1011110111111111", "0110010"},
            {"1011111111101111", "0011010"},
            {"1101111111011111", "0100101"},
            {"1011110111011111", "0111010"},
        };
        bool bidwell_seen_in_forwarded = false;
        for (const auto& fm : forwarded_masks) {
            if (fm.outer_str == bidwell_o && fm.inner_str == bidwell_i) {
                bidwell_seen_in_forwarded = true;
                continue;
            }
            std::pair<std::string, std::string> p{fm.outer_str, fm.inner_str};
            if (std::find(to_check.begin(), to_check.end(), p) == to_check.end()) {
                to_check.push_back(p);
            }
        }
        if (stage == "all") {
            assert(bidwell_seen_in_forwarded && "Bidwell mask MUST survive uniform sieve!");
        }

        auto t0 = std::chrono::steady_clock::now();
        std::vector<AdaptiveResult> ares(to_check.size());
        std::vector<std::thread> pool;
        for (std::size_t idx = 0; idx < to_check.size(); ++idx) {
            pool.emplace_back([&, idx]() {
                ares[idx] = run_adaptive_mask(to_check[idx].first, to_check[idx].second, 467600, 32, 20000);
            });
        }
        for (auto& th : pool) th.join();
        double wall_s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

        bool all_excluded = true;
        int total_nodes = 0;
        for (const auto& r : ares) {
            std::cout << "  " << r.outer_str << " " << r.inner_str
                      << ": excluded=" << r.excluded << " nodes=" << r.nodes
                      << " depth=" << r.max_depth << " wall=" << r.wall_s << "s\n";
            if (!r.excluded) all_excluded = false;
            total_nodes += r.nodes;
        }

        // NC2: Bidwell mask itself MUST NOT be excluded by adaptive!
        auto nc2 = run_adaptive_mask(bidwell_o, bidwell_i, 467600, 10, 400);
        bool nc2_ok = (!nc2.excluded);
        std::cout << "  NC2 Bidwell mask: excluded=" << nc2.excluded
                  << " (expected 0!) nodes=" << nc2.nodes << " wall=" << nc2.wall_s << "s\n";

        assert(all_excluded);
        assert(nc2_ok);

        comma();
        json << "  \"adaptive\": {\n"
             << "    \"masks_checked\": " << ares.size() << ",\n"
             << "    \"all_non_bidwell_excluded\": " << (all_excluded ? "true" : "false") << ",\n"
             << "    \"total_nodes\": " << total_nodes << ",\n"
             << "    \"wall_s\": " << wall_s << ",\n"
             << "    \"results\": [\n";
        for (std::size_t i = 0; i < ares.size(); ++i) {
            const auto& r = ares[i];
            json << "      {\"mask\": \"" << r.outer_str << " " << r.inner_str
                 << "\", \"excluded\": " << (r.excluded ? "true" : "false")
                 << ", \"nodes\": " << r.nodes
                 << ", \"max_depth\": " << r.max_depth
                 << ", \"wall_s\": " << r.wall_s << "}"
                 << (i + 1 < ares.size() ? ",\n" : "\n");
        }
        json << "    ],\n"
             << "    \"nc2_bidwell_mask_refused_exclusion\": " << (nc2_ok ? "true" : "false") << ",\n"
             << "    \"nc2_nodes\": " << nc2.nodes << "\n"
             << "  }";
    }

    // ------------------------------------------------------------------------
    // Stage 4: capture
    // ------------------------------------------------------------------------
    if (stage == "all" || stage == "capture") {
        std::cout << "=== Stage 4: capture (Bidwell mask 7-split capture) ===\n";
        auto cap = run_capture(14950);
        std::cout << "  passed=" << cap.passed
                  << " empty=" << cap.empty_leaves
                  << " captured=" << cap.captured_leaves
                  << " failed=" << cap.failed_leaves
                  << " max_err=" << cap.max_captured_err << "/100000"
                  << " words_covered=" << cap.covered_words_128 << "/128"
                  << " wall=" << cap.wall_s << "s\n";
        for (const auto& lf : cap.leaves) {
            if (!lf.empty) {
                std::cout << "    captured leaf " << lf.path << ": err=" << lf.max_err << "/100000\n";
            }
        }

        // NC4a: tightened threshold 10000 (0.10 < 0.12796) MUST fail capture!
        auto nc4a = run_capture(10000);
        // NC4b: tampered reference center B.y += 16000 (+0.16 > 0.14950) MUST fail capture!
        auto nc4b = run_capture(14950, ref_index("B"), 16000);
        std::cout << "  NC4a cap=0.10: passed=" << nc4a.passed << " (expected 0!)\n";
        std::cout << "  NC4b tamper B.y+0.16: passed=" << nc4b.passed
                  << " (expected 0!) failed_leaves=" << nc4b.failed_leaves << "\n";

        assert(cap.passed);
        assert(!nc4a.passed && !nc4b.passed);

        comma();
        json << "  \"capture\": {\n"
             << "    \"passed\": " << (cap.passed ? "true" : "false") << ",\n"
             << "    \"empty_leaves\": " << cap.empty_leaves << ",\n"
             << "    \"captured_leaves\": " << cap.captured_leaves << ",\n"
             << "    \"failed_leaves\": " << cap.failed_leaves << ",\n"
             << "    \"max_captured_err_1e5\": " << cap.max_captured_err << ",\n"
             << "    \"covered_words_128\": " << cap.covered_words_128 << ",\n"
             << "    \"wall_s\": " << cap.wall_s << ",\n"
             << "    \"captured_detail\": [";
        bool fc = true;
        for (const auto& lf : cap.leaves) {
            if (lf.empty) continue;
            if (!fc) json << ", ";
            fc = false;
            json << "{\"path\": \"" << lf.path << "\", \"max_err_1e5\": " << lf.max_err << "}";
        }
        json << "],\n"
             << "    \"nc4a_tight_cap_010_refused\": " << (!nc4a.passed ? "true" : "false") << ",\n"
             << "    \"nc4b_tampered_ref_B_refused\": " << (!nc4b.passed ? "true" : "false") << "\n"
             << "  }";
    }

    // ------------------------------------------------------------------------
    // Stage 5: reduce (17, 16, wide + NC5 at 4.690)
    // ------------------------------------------------------------------------
    if (stage == "all" || stage == "reduce") {
        std::cout << "=== Stage 5: reduce (modes 17, 16, wide + NC5 at 4.690, parallel) ===\n";
        ReduceResult r17, r16, rw, nc5;
        std::thread t1([&]() { r17 = run_reduce("17"); });
        std::thread t2([&]() { r16 = run_reduce("16"); });
        std::thread t3([&]() { rw  = run_reduce("wide"); });
        std::thread t4([&]() { nc5 = run_reduce("wide", 469000); });
        t1.join(); t2.join(); t3.join(); t4.join();

        write_boxes_file(out_dir + "/w1_boxes17.txt", r17.boxes);
        write_boxes_file(out_dir + "/w1_boxes16.txt", r16.boxes);
        write_boxes_file(out_dir + "/w1_boxeswide.txt", rw.boxes);
        write_boxes_file(out_dir + "/w1_boxes_nc5_4690.txt", nc5.boxes);

        auto print_red = [](const ReduceResult& r) {
            std::cout << "  mode=" << r.mode << " S=" << r.S_r
                      << " sweeps=" << r.sweeps
                      << " empty=" << r.empty_branches
                      << " surviving=" << r.surviving_branches << " [";
            for (std::size_t i = 0; i < r.surviving_paths.size(); ++i) {
                if (i) std::cout << ",";
                std::cout << r.surviving_paths[i];
            }
            std::cout << "] max_err=" << r.max_coord_err << "/100000"
                      << " wall=" << r.wall_s << "s\n";
        };
        print_red(r17);
        print_red(r16);
        print_red(rw);
        print_red(nc5);

        assert(r17.surviving_branches == 1 && r17.surviving_paths[0] == "010");
        assert(r16.surviving_branches == 1 && r16.surviving_paths[0] == "0");
        assert(rw.surviving_branches  == 1 && rw.surviving_paths[0]  == "010");

        auto emit_red = [&](const char* key, const ReduceResult& r) {
            json << "    \"" << key << "\": {"
                 << "\"S_1e5\": " << r.S_r
                 << ", \"sweeps\": " << r.sweeps
                 << ", \"empty_branches\": " << r.empty_branches
                 << ", \"surviving_branches\": " << r.surviving_branches
                 << ", \"surviving_paths\": [";
            for (std::size_t i = 0; i < r.surviving_paths.size(); ++i) {
                if (i) json << ", ";
                json << "\"" << r.surviving_paths[i] << "\"";
            }
            json << "], \"max_coord_err_1e5\": " << r.max_coord_err
                 << ", \"wall_s\": " << r.wall_s << "}";
        };

        comma();
        json << "  \"reduce\": {\n";
        emit_red("mode_17", r17); json << ",\n";
        emit_red("mode_16", r16); json << ",\n";
        emit_red("mode_wide", rw); json << ",\n";
        emit_red("nc5_side_4690", nc5); json << "\n";
        json << "  }";
    }

    double total_wall = std::chrono::duration<double>(std::chrono::steady_clock::now() - t_global).count();
    comma();
    json << "  \"total_wall_s\": " << total_wall << "\n}\n";

    std::string receipt_path = out_dir + "/w1_cpp_receipt.json";
    std::ofstream ofs(receipt_path);
    ofs << json.str();
    std::cout << "=== DONE in " << total_wall << "s. Receipt written to " << receipt_path << " ===\n";
    return 0;
}
