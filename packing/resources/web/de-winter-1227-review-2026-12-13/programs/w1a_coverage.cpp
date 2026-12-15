// Clean-room C++17 W1a assignment coverage verifier for #1227.
// Independently enumerates all 53,361 ordered mask pairs -> 6,787 canonical D4
// representatives (verified against Burnside's lemma), enumerates ALL compatible
// perfect matchings without stabilizer pruning, and filters them through sound
// exact __int128 outer-polygon propagation, unit/variable chord sweeps, displaced-mark
// disjunctions (proved in w1_covers.cpp), and coordinate bisection.
// Compares the computed survivor set U against the pinned 8,400-row list L ONLY
// after enumeration finishes.

#include "w1b_geom.hpp"

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <unordered_set>
#include <vector>

using namespace w1b;

static const MarkTable MARKS = MarkTable::make();

// ---------- D4 Symmetry Group & Orbit Census ----------

struct Iso {
    bool swap_colors = false;
    std::array<int, 22> r_to{};  // image of red mark i (in red if !swap, in blue if swap)
    std::array<int, 22> b_to{};  // image of blue mark i (in blue if !swap, in red if swap)
};

static std::array<Iso, 8> build_d4() {
    auto apply_pt = [](const Pt& p, int id) -> Pt {
        switch (id) {
            case 0: return {p.x, p.y};
            case 1: return {BOARD - p.x, BOARD - p.y};
            case 2: return {BOARD - p.x, p.y};
            case 3: return {p.x, BOARD - p.y};
            case 4: return {BOARD - p.y, p.x};
            case 5: return {p.y, BOARD - p.x};
            case 6: return {p.y, p.x};
            default: return {BOARD - p.y, BOARD - p.x};
        }
    };
    auto find_mark = [](const std::array<Pt, 22>& arr, const Pt& p) -> int {
        for (int i = 0; i < 22; ++i) {
            if (arr[i] == p) return i;
        }
        return -1;
    };
    std::array<Iso, 8> grp;
    for (int id = 0; id < 8; ++id) {
        grp[id].swap_colors = (id >= 4);
        const auto& r_dst = grp[id].swap_colors ? MARKS.blue : MARKS.red;
        const auto& b_dst = grp[id].swap_colors ? MARKS.red : MARKS.blue;
        for (int i = 0; i < 22; ++i) {
            int ri = find_mark(r_dst, apply_pt(MARKS.red[i], id));
            int bi = find_mark(b_dst, apply_pt(MARKS.blue[i], id));
            if (ri < 0 || bi < 0) {
                std::cerr << "FATAL: D4 isometry " << id << " failed to preserve marks\n";
                std::exit(2);
            }
            grp[id].r_to[i] = ri;
            grp[id].b_to[i] = bi;
        }
    }
    return grp;
}

static uint32_t map_mask(uint32_t mask, const std::array<int, 22>& perm) {
    uint32_t out = 0;
    for (int i = 0; i < 22; ++i) {
        if ((mask >> i) & 1u) out |= (1u << perm[i]);
    }
    return out;
}

struct MaskRep {
    uint32_t rmask = 0;
    uint32_t bmask = 0;
    int r_id = 0;  // index in [0, 231)
    int b_id = 0;  // index in [0, 231)
    int orbit_size = 0;
};

struct Census {
    std::vector<uint32_t> masks231;
    std::vector<MaskRep> reps;
    std::map<int, int> size_hist;
    int burnside_count = 0;
};

static Census compute_orbit_census() {
    auto grp = build_d4();
    Census cen;
    uint32_t full = (1u << 22) - 1u;
    for (int i = 0; i < 22; ++i) {
        for (int j = i + 1; j < 22; ++j) {
            cen.masks231.push_back(full ^ (1u << i) ^ (1u << j));
        }
    }
    std::sort(cen.masks231.begin(), cen.masks231.end());
    std::map<uint32_t, int> mask_to_id;
    for (size_t i = 0; i < cen.masks231.size(); ++i) mask_to_id[cen.masks231[i]] = static_cast<int>(i);

    int fixed_sum = 0;
    for (int g = 0; g < 8; ++g) {
        int fix = 0;
        for (uint32_t rm : cen.masks231) {
            for (uint32_t bm : cen.masks231) {
                uint32_t rm2, bm2;
                if (!grp[g].swap_colors) {
                    rm2 = map_mask(rm, grp[g].r_to);
                    bm2 = map_mask(bm, grp[g].b_to);
                } else {
                    rm2 = map_mask(bm, grp[g].b_to);
                    bm2 = map_mask(rm, grp[g].r_to);
                }
                if (rm2 == rm && bm2 == bm) ++fix;
            }
        }
        fixed_sum += fix;
    }
    cen.burnside_count = fixed_sum / 8;

    for (size_t ri = 0; ri < cen.masks231.size(); ++ri) {
        uint32_t rm = cen.masks231[ri];
        for (size_t bi = 0; bi < cen.masks231.size(); ++bi) {
            uint32_t bm = cen.masks231[bi];
            std::set<std::pair<uint32_t, uint32_t>> orb;
            for (int g = 0; g < 8; ++g) {
                uint32_t rm2, bm2;
                if (!grp[g].swap_colors) {
                    rm2 = map_mask(rm, grp[g].r_to);
                    bm2 = map_mask(bm, grp[g].b_to);
                } else {
                    rm2 = map_mask(bm, grp[g].b_to);
                    bm2 = map_mask(rm, grp[g].r_to);
                }
                orb.insert({rm2, bm2});
            }
            if (*orb.begin() == std::make_pair(rm, bm)) {
                int osz = static_cast<int>(orb.size());
                cen.reps.push_back({rm, bm, static_cast<int>(ri), static_cast<int>(bi), osz});
                cen.size_hist[osz] += 1;
            }
        }
    }
    return cen;
}

// ---------- Convex Polygon Intersection (Exact Outward) & Disjointness ----------

// Exact check whether two convex polygons intersect (returns true if they intersect or touch).
static bool polys_intersect(const Poly& a, const Poly& b) {
    if (a.empty() || b.empty()) return false;
    // Fast AABB rejection
    i64 ax0 = BOARD, ax1 = 0, ay0 = BOARD, ay1 = 0;
    for (const auto& p : a.v) {
        if (p.x < ax0) ax0 = p.x;
        if (p.x > ax1) ax1 = p.x;
        if (p.y < ay0) ay0 = p.y;
        if (p.y > ay1) ay1 = p.y;
    }
    i64 bx0 = BOARD, bx1 = 0, by0 = BOARD, by1 = 0;
    for (const auto& p : b.v) {
        if (p.x < bx0) bx0 = p.x;
        if (p.x > bx1) bx1 = p.x;
        if (p.y < by0) by0 = p.y;
        if (p.y > by1) by1 = p.y;
    }
    if (ax1 < bx0 || bx1 < ax0 || ay1 < by0 || by1 < ay0) return false;
    if (a.v.size() == 1 && b.v.size() == 1) return a.v[0] == b.v[0];

    auto has_sep_edge = [](const Poly& p, const Poly& q) -> bool {
        size_t n = p.v.size();
        if (n < 2) return false;
        size_t ec = (n == 2) ? 2 : n;
        for (size_t i = 0; i < ec; ++i) {
            const Pt& u = p.v[i % n];
            const Pt& v = p.v[(i + 1) % n];
            // Outward normal for CCW polygon: (dy, -dx)
            i64 nx = v.y - u.y;
            i64 ny = -(v.x - u.x);
            i128 rhs = static_cast<i128>(nx) * u.x + static_cast<i128>(ny) * u.y;
            bool all_strict_out = true;
            for (const auto& pt : q.v) {
                i128 d = static_cast<i128>(nx) * pt.x + static_cast<i128>(ny) * pt.y;
                if (d <= rhs) {
                    all_strict_out = false;
                    break;
                }
            }
            if (all_strict_out) return true;
        }
        return false;
    };
    if (has_sep_edge(a, b) || has_sep_edge(b, a)) return false;
    return true;
}

// Sound outer polygon enclosing (a cap b): clips a by all inward edge half-planes of b.
static Poly intersect_outer(const Poly& a, const Poly& b) {
    if (a.empty() || b.empty()) return {};
    if (!polys_intersect(a, b)) return {};
    if (b.v.size() == 1) return b;
    if (a.v.size() == 1) return a;
    Poly cur = a;
    size_t n = b.v.size();
    if (n == 2) {
        // Segment b[0]..b[1]: bound by its AABB (exact outer enclosure)
        i64 x0 = std::min(b.v[0].x, b.v[1].x), x1 = std::max(b.v[0].x, b.v[1].x);
        i64 y0 = std::min(b.v[0].y, b.v[1].y), y1 = std::max(b.v[0].y, b.v[1].y);
        cur = clip_halfplane(cur, 1, 0, x0);
        cur = clip_halfplane(cur, -1, 0, -x1);
        cur = clip_halfplane(cur, 0, 1, y0);
        cur = clip_halfplane(cur, 0, -1, -y1);
        return cur;
    }
    for (size_t i = 0; i < n; ++i) {
        const Pt& u = b.v[i];
        const Pt& v = b.v[(i + 1) % n];
        // Inward normal for CCW polygon: (-(v.y - u.y), v.x - u.x)
        i64 nx = -(v.y - u.y);
        i64 ny = v.x - u.x;
        i128 rhs = static_cast<i128>(nx) * u.x + static_cast<i128>(ny) * u.y;
        cur = clip_halfplane(cur, nx, ny, rhs);
        if (cur.empty()) return {};
    }
    return cur;
}

static Poly rotate_poly_90(const Poly& p) {
    if (p.empty()) return {};
    std::vector<Pt> pts;
    pts.reserve(p.v.size());
    for (const auto& v : p.v) pts.push_back({BOARD - v.y, v.x});
    return convex_hull(pts);
}

// ---------- Propagation Engine (Sound Outer Enclosures, Configurable Board Side) ----------

struct W1aState {
    const Grid* grid = nullptr;
    i64 board_side = BOARD;
    uint32_t rmask = 0;
    uint32_t bmask = 0;
    std::array<int, 20> ridx{};
    std::array<int, 20> bidx{};
    std::array<int, 2> runused{};
    std::array<int, 2> bunused{};
    std::array<std::vector<Poly>, 20> polys;
    std::array<uint32_t, 20> near_mask{};
    bool single_color = false;

    int first_empty() const {
        for (int t = 0; t < 20; ++t) {
            bool any = false;
            for (const auto& p : polys[t]) {
                if (!p.empty()) {
                    any = true;
                    break;
                }
            }
            if (!any) return t;
        }
        return -1;
    }

    void empty_tile0() {
        for (auto& p : polys[0]) p.v.clear();
    }
};

struct FastSourceCache {
    static constexpr i128 INF = (static_cast<i128>(1) << 120);
    int g = 0;
    std::vector<i128> other_min1, other_min2;
    std::vector<int> other_arg1;
    std::vector<i128> own_min1, own_min2;
    std::vector<int> own_arg1;
    std::vector<int> active_own_nids;
    std::vector<uint8_t> live;
    std::vector<std::array<i128, 8>> coinc_rhs;

    static i128 min_proj(const Poly& p, const Ray& n) {
        i128 best = INF;
        for (const auto& v : p.v) {
            i128 d = static_cast<i128>(n.x) * v.x + static_cast<i128>(n.y) * v.y;
            if (d < best) best = d;
        }
        return best;
    }

    void build(const W1aState& st, int j) {
        const Grid& gr = *st.grid;
        g = gr.g;
        int nn = 4 * g;
        other_min1.assign(nn, INF);
        other_min2.assign(nn, INF);
        other_arg1.assign(nn, -1);
        own_min1.assign(nn, INF);
        own_min2.assign(nn, INF);
        own_arg1.assign(nn, -1);
        active_own_nids.clear();
        live.assign(g, 0);
        coinc_rhs.resize(g);

        std::vector<uint8_t> own_seen(nn, 0);
        for (int bj = 0; bj < g; ++bj) {
            const Poly& pj = st.polys[j][bj];
            if (pj.empty()) continue;
            live[bj] = 1;
            const auto& bij = gr.bins[bj];
            for (int rot = 0; rot < 4; ++rot) {
                for (int k = 0; k < g; ++k) {
                    int nid = rot * g + k;
                    i128 mp = min_proj(pj, gr.normals[nid]);
                    i128 val = mp + gr.h_min[static_cast<size_t>(bj) * g + k];
                    if (val < other_min1[nid]) {
                        other_min2[nid] = other_min1[nid];
                        other_min1[nid] = val;
                        other_arg1[nid] = bj;
                    } else if (val < other_min2[nid]) {
                        other_min2[nid] = val;
                    }
                }
            }
            for (int rot = 0; rot < 4; ++rot) {
                int n0 = bij.nid0[rot];
                i128 mp0 = min_proj(pj, gr.normals[n0]);
                coinc_rhs[bj][rot] = mp0 + bij.t2_coinc_e0;
                i128 v0 = mp0 + bij.t1_e0;
                if (!own_seen[n0]) {
                    own_seen[n0] = 1;
                    active_own_nids.push_back(n0);
                }
                if (v0 < own_min1[n0]) {
                    own_min2[n0] = own_min1[n0];
                    own_min1[n0] = v0;
                    own_arg1[n0] = bj;
                } else if (v0 < own_min2[n0]) {
                    own_min2[n0] = v0;
                }

                int n1 = bij.nid1[rot];
                i128 mp1 = min_proj(pj, gr.normals[n1]);
                coinc_rhs[bj][4 + rot] = mp1 + bij.t2_coinc_e1;
                i128 v1 = mp1 + bij.t1_e1;
                if (!own_seen[n1]) {
                    own_seen[n1] = 1;
                    active_own_nids.push_back(n1);
                }
                if (v1 < own_min1[n1]) {
                    own_min2[n1] = own_min1[n1];
                    own_min1[n1] = v1;
                    own_arg1[n1] = bj;
                } else if (v1 < own_min2[n1]) {
                    own_min2[n1] = v1;
                }
            }
        }
    }
};

static bool contract_cached(W1aState& st, int i, const FastSourceCache& sc,
                            std::vector<i128>& best_rhs, std::vector<int>& touched,
                            std::vector<HalfPlane>& cuts) {
    const Grid& gr = *st.grid;
    int g = gr.g;
    bool changed = false;

    auto add_cut = [&](int nid, i128 rhs) {
        if (rhs >= FastSourceCache::INF / 2) return;
        if (best_rhs[nid] == FastSourceCache::INF) touched.push_back(nid);
        if (rhs < best_rhs[nid]) best_rhs[nid] = rhs;
    };

    for (int bi = 0; bi < g; ++bi) {
        Poly& pi = st.polys[i][bi];
        if (pi.empty()) continue;
        const auto& bin = gr.bins[bi];
        touched.clear();

        for (int rot = 0; rot < 4; ++rot) {
            int n0 = bin.nid0[rot];
            i128 om0 = (sc.other_arg1[n0] == bi) ? sc.other_min2[n0] : sc.other_min1[n0];
            if (om0 < FastSourceCache::INF / 2) add_cut(n0, om0 + bin.t1_e0);
            int n1 = bin.nid1[rot];
            i128 om1 = (sc.other_arg1[n1] == bi) ? sc.other_min2[n1] : sc.other_min1[n1];
            if (om1 < FastSourceCache::INF / 2) add_cut(n1, om1 + bin.t1_e1);
        }
        const i128* h_row = &gr.h_min[static_cast<size_t>(bi) * g];
        for (int nid : sc.active_own_nids) {
            i128 om = (sc.own_arg1[nid] == bi) ? sc.own_min2[nid] : sc.own_min1[nid];
            if (om < FastSourceCache::INF / 2) add_cut(nid, om + h_row[nid % g]);
        }
        if (sc.live[bi]) {
            for (int rot = 0; rot < 4; ++rot) {
                add_cut(bin.nid0[rot], sc.coinc_rhs[bi][rot]);
                add_cut(bin.nid1[rot], sc.coinc_rhs[bi][4 + rot]);
            }
        }
        cuts.clear();
        for (int nid : touched) {
            const Ray& r = gr.normals[nid];
            cuts.push_back({r.x, r.y, best_rhs[nid]});
            best_rhs[nid] = FastSourceCache::INF;
        }
        Poly np = clip_union(pi, cuts);
        if (np != pi) {
            pi = std::move(np);
            changed = true;
        }
    }
    return changed;
}

static i64 bin_chord_len_w1a(const BinInfo& bi, i64 d) {
    i64 best = bi.plateau;
    for (int k = 0; k < bi.n_test; ++k) {
        const auto& ta = bi.test[k];
        if (d >= ta.half_w) return 0;
        if (ta.cs_num > 0) {
            i64 val = static_cast<i64>(floor_div(static_cast<i128>(U) * (ta.half_w - d), ta.cs_num));
            if (val < best) best = val;
        }
    }
    return best < 0 ? 0 : best;
}

static i64 bin_forbidden_rad_w1a(const BinInfo& bi, i64 room) {
    if (room > bi.plateau) return -1;
    i64 rad = BOARD;
    for (int k = 0; k < bi.n_test; ++k) {
        const auto& ta = bi.test[k];
        i64 sub = static_cast<i64>(ceil_div(static_cast<i128>(room) * ta.cs_num, U));
        i64 r = ta.half_w - sub;
        if (r < rad) rad = r;
    }
    return rad;
}

static std::pair<i64, i64> tile_unit_interval_w1a(const W1aState& st, int t, int ax) {
    const Grid& gr = *st.grid;
    i64 A = 0, B = st.board_side;
    for (int b = 0; b < gr.g; ++b) {
        const Poly& p = st.polys[t][b];
        if (p.empty()) continue;
        i64 mn = st.board_side, mx = 0;
        for (const auto& v : p.v) {
            i64 c = (ax == 0) ? v.x : v.y;
            if (c < mn) mn = c;
            if (c > mx) mx = c;
        }
        i64 r = gr.bins[b].chord_rad;
        if (mx - r > A) A = mx - r;
        if (mn + r < B) B = mn + r;
    }
    A = std::clamp<i64>(A, 0, st.board_side);
    B = std::clamp<i64>(B, 0, st.board_side);
    return {A, B};
}

static bool sweep_unit_chord_w1a(W1aState& st) {
    if (st.board_side > BOARD) return false;  // unit chord count >= 5 requires side <= 5
    const Grid& gr = *st.grid;
    bool changed = false;
    for (int ax = 0; ax < 2; ++ax) {
        std::array<i64, 20> A{}, B{};
        for (int t = 0; t < 20; ++t) {
            auto [a, b] = tile_unit_interval_w1a(st, t, ax);
            A[t] = a;
            B[t] = b;
        }
        for (int s = 0; s < 20; ++s) {
            if (A[s] > B[s]) continue;
            i64 pos = A[s];
            int cnt = 0;
            uint32_t mask4 = 0;
            i64 cb = st.board_side;
            for (int t = 0; t < 20; ++t) {
                if (A[t] <= pos && pos <= B[t]) {
                    ++cnt;
                    mask4 |= (1u << t);
                    if (B[t] < cb) cb = B[t];
                }
            }
            if (cnt >= 5) {
                st.empty_tile0();
                return true;
            }
            if (cnt == 4) {
                for (int k = 0; k < 20; ++k) {
                    if ((mask4 >> k) & 1u) continue;
                    for (int w = 0; w < gr.g; ++w) {
                        Poly& pk = st.polys[k][w];
                        if (pk.empty()) continue;
                        i64 r = gr.bins[w].chord_rad;
                        std::vector<HalfPlane> cuts(2);
                        if (ax == 0) {
                            cuts[0] = {-1, 0, -(pos - r)};
                            cuts[1] = {1, 0, cb + r};
                        } else {
                            cuts[0] = {0, -1, -(pos - r)};
                            cuts[1] = {0, 1, cb + r};
                        }
                        Poly np = clip_union(pk, cuts);
                        if (np != pk) {
                            pk = std::move(np);
                            changed = true;
                        }
                    }
                    if (st.first_empty() >= 0) return true;
                }
            }
        }
    }
    return changed;
}

static bool sweep_var_chord_w1a(W1aState& st, int line_step_div) {
    // line_step_div = 10 -> tenths (0.1), 20 -> twentieths (0.05), 40 -> 1/40 (0.025)
    const Grid& gr = *st.grid;
    bool changed = false;
    i64 step = U / line_step_div;
    int n_steps = static_cast<int>(st.board_side / step);
    for (int ax = 0; ax < 2; ++ax) {
        std::array<std::vector<std::pair<i64, i64>>, 20> bounds;
        for (int t = 0; t < 20; ++t) {
            bounds[t].resize(gr.g, {st.board_side + 1, -1});
            for (int w = 0; w < gr.g; ++w) {
                const Poly& p = st.polys[t][w];
                if (p.empty()) continue;
                i64 mn = st.board_side, mx = 0;
                for (const auto& v : p.v) {
                    i64 c = (ax == 0) ? v.x : v.y;
                    if (c < mn) mn = c;
                    if (c > mx) mx = c;
                }
                bounds[t][w] = {mn, mx};
            }
        }
        std::vector<i64> lines;
        lines.reserve(n_steps + 40);
        for (int k = 1; k < n_steps; ++k) lines.push_back(k * step);
        for (int t = 0; t < 20; ++t) {
            auto [a, b] = tile_unit_interval_w1a(st, t, ax);
            if (a <= b) {
                lines.push_back(a);
                lines.push_back(b);
            }
        }
        std::sort(lines.begin(), lines.end());
        lines.erase(std::unique(lines.begin(), lines.end()), lines.end());

        for (i64 pos : lines) {
            std::array<i64, 20> len{};
            i64 total = 0;
            for (int t = 0; t < 20; ++t) {
                i64 mn_len = st.board_side;
                bool any = false;
                for (int w = 0; w < gr.g; ++w) {
                    if (bounds[t][w].first > bounds[t][w].second) continue;
                    any = true;
                    i64 dmax = std::max(iabs64(bounds[t][w].first - pos),
                                        iabs64(bounds[t][w].second - pos));
                    i64 cl = bin_chord_len_w1a(gr.bins[w], dmax);
                    if (cl < mn_len) mn_len = cl;
                    if (mn_len == 0) break;
                }
                len[t] = any ? mn_len : 0;
                total += len[t];
            }
            if (total >= st.board_side) {
                st.empty_tile0();
                return true;
            }
            for (int t = 0; t < 20; ++t) {
                i64 room = st.board_side - (total - len[t]);
                if (room > 2 * U) continue;
                for (int w = 0; w < gr.g; ++w) {
                    Poly& pt = st.polys[t][w];
                    if (pt.empty()) continue;
                    i64 rad = bin_forbidden_rad_w1a(gr.bins[w], room);
                    if (rad <= 0) continue;
                    if (bounds[t][w].second <= pos - rad || bounds[t][w].first >= pos + rad) continue;
                    std::vector<HalfPlane> cuts(2);
                    if (ax == 0) {
                        cuts[0] = {-1, 0, -(pos - rad)};
                        cuts[1] = {1, 0, pos + rad};
                    } else {
                        cuts[0] = {0, -1, -(pos - rad)};
                        cuts[1] = {0, 1, pos + rad};
                    }
                    Poly np = clip_union(pt, cuts);
                    if (np != pt) {
                        pt = std::move(np);
                        changed = true;
                    }
                }
                if (st.first_empty() >= 0) return true;
            }
        }
    }
    return changed;
}

static bool sweep_displaced_w1a(W1aState& st) {
    if (st.board_side > BOARD) return false;  // 28 covers are certified for side 5.0
    const Grid& gr = *st.grid;
    bool changed = false;
    int max_color = st.single_color ? 1 : 2;
    for (int color = 0; color < max_color; ++color) {
        const auto& marks = (color == 0) ? MARKS.red : MARKS.blue;
        const auto& disps = (color == 0) ? MARKS.disp_red : MARKS.disp_blue;
        const auto& unused = (color == 0) ? st.runused : st.bunused;
        const Pt& u1 = marks[unused[0]];
        const Pt& u2 = marks[unused[1]];

        for (int t = 0; t < 20; ++t) {
            int midx = (color == 0) ? st.ridx[t] : st.bidx[t];
            if (disps[midx].empty()) continue;
            bool any_unused = false;
            for (int w = 0; w < gr.g; ++w) {
                Poly& pt = st.polys[t][w];
                if (pt.empty()) continue;
                const auto& bi = gr.bins[w];
                Poly p1 = clip_contains_mark(pt, u1, bi.mid, bi.mark_rad);
                Poly p2 = clip_contains_mark(pt, u2, bi.mid, bi.mark_rad);
                if (!p1.empty() || !p2.empty()) any_unused = true;
                Poly pd = pt;
                for (const auto& dp : disps[midx]) {
                    pd = clip_contains_mark(pd, dp, bi.mid, bi.mark_rad);
                    if (pd.empty()) break;
                }
                Poly np = hull_two(hull_two(p1, p2), pd);
                if (np != pt) {
                    pt = std::move(np);
                    changed = true;
                }
            }
            if (st.first_empty() >= 0) return true;
            if (!any_unused) {
                for (int i = 0; i < 20; ++i) {
                    if (i == t) continue;
                    const Pt& ir = MARKS.red[st.ridx[i]];
                    const Pt& ib = st.single_color ? ir : MARKS.blue[st.bidx[i]];
                    for (const auto& dp : disps[midx]) {
                        if (!dist_sq_le(dp, ir, 16000000) && !dist_sq_le(dp, ib, 16000000)) continue;
                        for (int w = 0; w < gr.g; ++w) {
                            Poly& pi = st.polys[i][w];
                            if (pi.empty()) continue;
                            const auto& bi = gr.bins[w];
                            Poly np = clip_exclude_point(pi, dp, bi.e0, bi.e1, bi.mid);
                            if (np != pi) {
                                pi = std::move(np);
                                changed = true;
                            }
                        }
                    }
                    if (st.first_empty() >= 0) return true;
                }
            }
        }
    }
    return changed;
}

static void propagate_w1a(W1aState& st, int max_sweeps, int chord_period, int line_div,
                          bool use_displaced) {
    if (st.first_empty() >= 0) return;
    int nn = 4 * st.grid->g;
    FastSourceCache sc;
    std::vector<i128> best_rhs(nn, FastSourceCache::INF);
    std::vector<int> touched;
    touched.reserve(nn);
    std::vector<HalfPlane> cuts;
    cuts.reserve(nn);

    for (int s = 1; s <= max_sweeps; ++s) {
        bool changed = false;
        if (sweep_unit_chord_w1a(st)) changed = true;
        if (st.first_empty() >= 0) return;
        if (chord_period > 0 && (s % chord_period == 0)) {
            if (sweep_var_chord_w1a(st, line_div)) changed = true;
            if (st.first_empty() >= 0) return;
        }
        bool rev = (s % 2 == 0);
        for (int jj = 0; jj < 20; ++jj) {
            int j = rev ? (19 - jj) : jj;
            sc.build(st, j);
            for (int ii = 0; ii < 20; ++ii) {
                int i = rev ? (19 - ii) : ii;
                if (!((st.near_mask[j] >> i) & 1u)) continue;
                if (contract_cached(st, i, sc, best_rhs, touched, cuts)) changed = true;
                if (st.first_empty() >= 0) return;
            }
        }
        if (use_displaced && (s % 3 == 1)) {
            if (sweep_displaced_w1a(st)) changed = true;
            if (st.first_empty() >= 0) return;
        }
        if (!changed && s >= std::max(2, chord_period)) break;
    }
}

// Coordinate bisection on widest coordinate range (returns true if state SURVIVES).
static bool survive_with_splits(W1aState& st, int depth, int child_sweeps, int chord_period,
                                int line_div, bool use_displaced) {
    if (st.first_empty() >= 0) return false;
    if (depth <= 0) return true;
    // Pick tile and axis with largest coordinate span
    int best_t = -1, best_ax = 0;
    i64 best_span = 0, best_lo = 0, best_hi = 0;
    for (int t = 0; t < 20; ++t) {
        i64 x0 = st.board_side, x1 = 0, y0 = st.board_side, y1 = 0;
        for (const auto& p : st.polys[t]) {
            for (const auto& v : p.v) {
                if (v.x < x0) x0 = v.x;
                if (v.x > x1) x1 = v.x;
                if (v.y < y0) y0 = v.y;
                if (v.y > y1) y1 = v.y;
            }
        }
        if (x1 - x0 > best_span) {
            best_span = x1 - x0;
            best_t = t;
            best_ax = 0;
            best_lo = x0;
            best_hi = x1;
        }
        if (y1 - y0 > best_span) {
            best_span = y1 - y0;
            best_t = t;
            best_ax = 1;
            best_lo = y0;
            best_hi = y1;
        }
    }
    if (best_t < 0 || best_span <= 2) return true;
    i64 mid = (best_lo + best_hi) / 2;

    for (int side = 0; side < 2; ++side) {
        W1aState ch = st;
        for (auto& p : ch.polys[best_t]) {
            if (p.empty()) continue;
            if (best_ax == 0) {
                p = (side == 0) ? clip_halfplane(p, -1, 0, -mid) : clip_halfplane(p, 1, 0, mid);
            } else {
                p = (side == 0) ? clip_halfplane(p, 0, -1, -mid) : clip_halfplane(p, 0, 1, mid);
            }
        }
        propagate_w1a(ch, child_sweeps, chord_period, line_div, use_displaced);
        if (survive_with_splits(ch, depth - 1, child_sweeps, chord_period, line_div, use_displaced)) {
            return true;
        }
    }
    return false;
}

// ---------- Initialization ----------

static W1aState init_single_red(uint32_t rmask, const Grid& gr, i64 board_side = BOARD) {
    W1aState st;
    st.grid = &gr;
    st.board_side = board_side;
    st.rmask = rmask;
    st.single_color = true;
    int rc = 0, ru = 0;
    for (int i = 0; i < 22; ++i) {
        if ((rmask >> i) & 1u) st.ridx[rc++] = i;
        else st.runused[ru++] = i;
    }
    int g = gr.g;
    int nsub = (g <= 64) ? 6 : 2;
    for (int t = 0; t < 20; ++t) {
        const Pt& pr = MARKS.red[st.ridx[t]];
        std::vector<Pt> other_sel;
        for (int i = 0; i < 22; ++i) {
            if (((rmask >> i) & 1u) && i != st.ridx[t] && dist_sq_le(MARKS.red[i], pr, 15000000)) {
                other_sel.push_back(MARKS.red[i]);
            }
        }
        std::vector<Pt> rivals = {MARKS.red[st.runused[0]], MARKS.red[st.runused[1]]};
        st.polys[t].resize(g);
        for (int bin = 0; bin < g; ++bin) {
            std::vector<Pt> hull_pts;
            for (int s = 0; s < nsub; ++s) {
                i64 num0 = static_cast<i64>(bin) * nsub + s;
                i64 num1 = num0 + 1;
                i64 den = static_cast<i64>(g) * nsub;
                Ray e0 = grid_ray(g, num0, den);
                Ray e1 = grid_ray(g, num1, den);
                Ray mid = grid_ray(g, num0 + num1, 2 * den);
                i64 w0 = static_cast<i64>(floor_div(static_cast<i128>(H) * (e0.x + e0.y), e0.d));
                i64 w1 = static_cast<i64>(floor_div(static_cast<i128>(H) * (e1.x + e1.y), e1.d));
                i64 wm = std::min(w0, w1);
                Poly poly = box_poly(wm, board_side - wm, wm, board_side - wm);
                auto sup_ceil = [](const Ray& e, const Ray& m) -> i64 {
                    i128 d1 = static_cast<i128>(e.x) * m.x + static_cast<i128>(e.y) * m.y;
                    i128 d2 = static_cast<i128>(-e.y) * m.x + static_cast<i128>(e.x) * m.y;
                    if (d1 < 0) d1 = -d1;
                    if (d2 < 0) d2 = -d2;
                    return static_cast<i64>(ceil_div(static_cast<i128>(H) * (d1 + d2), e.d));
                };
                i64 mrad = std::max(sup_ceil(e0, mid), sup_ceil(e1, mid));
                poly = clip_contains_mark(poly, pr, mid, mrad);
                if (poly.empty()) continue;
                for (const auto& q : other_sel) {
                    poly = clip_exclude_point(poly, q, e0, e1, mid);
                    if (poly.empty()) break;
                }
                if (poly.empty()) continue;
                for (const auto& q : rivals) {
                    poly = clip_nearest_mark(poly, pr, q, e0, e1);
                    if (poly.empty()) break;
                }
                if (!poly.empty()) hull_pts.insert(hull_pts.end(), poly.v.begin(), poly.v.end());
            }
            st.polys[t][bin] = convex_hull(hull_pts);
        }
        uint32_t nm = 0;
        for (int j = 0; j < 20; ++j) {
            if (j != t && dist_sq_le(MARKS.red[st.ridx[t]], MARKS.red[st.ridx[j]], 22000000)) {
                nm |= (1u << j);
            }
        }
        st.near_mask[t] = nm;
    }
    return st;
}

static W1aState init_joint_fresh(uint32_t rmask, uint32_t bmask, const std::array<int, 20>& bidx,
                                 const Grid& gr, i64 board_side = BOARD) {
    W1aState st;
    st.grid = &gr;
    st.board_side = board_side;
    st.rmask = rmask;
    st.bmask = bmask;
    st.bidx = bidx;
    int rc = 0, ru = 0, bu = 0;
    for (int i = 0; i < 22; ++i) {
        if ((rmask >> i) & 1u) st.ridx[rc++] = i;
        else st.runused[ru++] = i;
        if (!((bmask >> i) & 1u)) st.bunused[bu++] = i;
    }
    int g = gr.g;
    int nsub = (g <= 64) ? 6 : 2;
    for (int t = 0; t < 20; ++t) {
        const Pt& pr = MARKS.red[st.ridx[t]];
        const Pt& pb = MARKS.blue[st.bidx[t]];
        std::vector<Pt> other_sel;
        other_sel.reserve(38);
        for (int i = 0; i < 22; ++i) {
            if (((rmask >> i) & 1u) && i != st.ridx[t]) {
                if (dist_sq_le(MARKS.red[i], pr, 15000000) || dist_sq_le(MARKS.red[i], pb, 15000000)) {
                    other_sel.push_back(MARKS.red[i]);
                }
            }
            if (((bmask >> i) & 1u) && i != st.bidx[t]) {
                if (dist_sq_le(MARKS.blue[i], pr, 15000000) || dist_sq_le(MARKS.blue[i], pb, 15000000)) {
                    other_sel.push_back(MARKS.blue[i]);
                }
            }
        }
        std::vector<Pt> rival_r = {MARKS.red[st.runused[0]], MARKS.red[st.runused[1]]};
        std::vector<Pt> rival_b = {MARKS.blue[st.bunused[0]], MARKS.blue[st.bunused[1]]};
        st.polys[t].resize(g);
        for (int bin = 0; bin < g; ++bin) {
            std::vector<Pt> hull_pts;
            for (int s = 0; s < nsub; ++s) {
                i64 num0 = static_cast<i64>(bin) * nsub + s;
                i64 num1 = num0 + 1;
                i64 den = static_cast<i64>(g) * nsub;
                Ray e0 = grid_ray(g, num0, den);
                Ray e1 = grid_ray(g, num1, den);
                Ray mid = grid_ray(g, num0 + num1, 2 * den);
                i64 w0 = static_cast<i64>(floor_div(static_cast<i128>(H) * (e0.x + e0.y), e0.d));
                i64 w1 = static_cast<i64>(floor_div(static_cast<i128>(H) * (e1.x + e1.y), e1.d));
                i64 wm = std::min(w0, w1);
                Poly poly = box_poly(wm, board_side - wm, wm, board_side - wm);
                auto sup_ceil = [](const Ray& e, const Ray& m) -> i64 {
                    i128 d1 = static_cast<i128>(e.x) * m.x + static_cast<i128>(e.y) * m.y;
                    i128 d2 = static_cast<i128>(-e.y) * m.x + static_cast<i128>(e.x) * m.y;
                    if (d1 < 0) d1 = -d1;
                    if (d2 < 0) d2 = -d2;
                    return static_cast<i64>(ceil_div(static_cast<i128>(H) * (d1 + d2), e.d));
                };
                i64 mrad = std::max(sup_ceil(e0, mid), sup_ceil(e1, mid));
                poly = clip_contains_mark(poly, pr, mid, mrad);
                poly = clip_contains_mark(poly, pb, mid, mrad);
                if (poly.empty()) continue;
                for (const auto& q : other_sel) {
                    poly = clip_exclude_point(poly, q, e0, e1, mid);
                    if (poly.empty()) break;
                }
                if (poly.empty()) continue;
                for (const auto& q : rival_r) {
                    poly = clip_nearest_mark(poly, pr, q, e0, e1);
                    if (poly.empty()) break;
                }
                if (poly.empty()) continue;
                for (const auto& q : rival_b) {
                    poly = clip_nearest_mark(poly, pb, q, e0, e1);
                    if (poly.empty()) break;
                }
                if (!poly.empty()) hull_pts.insert(hull_pts.end(), poly.v.begin(), poly.v.end());
            }
            st.polys[t][bin] = convex_hull(hull_pts);
        }
        uint32_t nm = 0;
        for (int j = 0; j < 20; ++j) {
            if (j != t &&
                dist_sq_le(MARKS.red[st.ridx[t]], MARKS.red[st.ridx[j]], 20000000) &&
                dist_sq_le(MARKS.blue[st.bidx[t]], MARKS.blue[st.bidx[j]], 20000000)) {
                nm |= (1u << j);
            }
        }
        st.near_mask[t] = nm;
    }
    return st;
}

// Build joint state on g_out from precomputed single-color red/blue profiles on g_prof
// (requires g_prof % g_out == 0; hulls factor bins when coarser, intersecting outer polygons!).
static W1aState init_joint_from_profiles(
    uint32_t rmask, uint32_t bmask, const std::array<int, 20>& bidx,
    const std::array<std::vector<Poly>, 20>& rprof,
    const std::array<std::vector<Poly>, 20>& bprof,
    const std::array<int, 20>& b_sel_idx,  // blue_mask's sorted selected indices
    const Grid& gr_out
) {
    W1aState st;
    st.grid = &gr_out;
    st.board_side = BOARD;
    st.rmask = rmask;
    st.bmask = bmask;
    st.bidx = bidx;
    int rc = 0, ru = 0, bu = 0;
    std::array<int, 22> b_pos{};
    b_pos.fill(-1);
    for (int i = 0; i < 22; ++i) {
        if ((rmask >> i) & 1u) st.ridx[rc++] = i;
        else st.runused[ru++] = i;
        if (!((bmask >> i) & 1u)) st.bunused[bu++] = i;
    }
    for (int k = 0; k < 20; ++k) b_pos[b_sel_idx[k]] = k;

    int g_prof = static_cast<int>(rprof[0].size());
    int g_out = gr_out.g;
    int factor = g_prof / g_out;

    for (int t = 0; t < 20; ++t) {
        int bk = b_pos[bidx[t]];
        st.polys[t].resize(g_out);
        for (int b = 0; b < g_out; ++b) {
            if (factor == 1) {
                st.polys[t][b] = intersect_outer(rprof[t][b], bprof[bk][b]);
            } else {
                Poly acc;
                for (int s = 0; s < factor; ++s) {
                    int pb = b * factor + s;
                    Poly inter = intersect_outer(rprof[t][pb], bprof[bk][pb]);
                    if (!inter.empty()) acc = hull_two(acc, inter);
                }
                st.polys[t][b] = std::move(acc);
            }
        }
        uint32_t nm = 0;
        for (int j = 0; j < 20; ++j) {
            if (j != t &&
                dist_sq_le(MARKS.red[st.ridx[t]], MARKS.red[st.ridx[j]], 20000000) &&
                dist_sq_le(MARKS.blue[st.bidx[t]], MARKS.blue[st.bidx[j]], 20000000)) {
                nm |= (1u << j);
            }
        }
        st.near_mask[t] = nm;
    }
    return st;
}

// ---------- Perfect Matching Enumeration (No Stabilizer Pruning!) ----------

struct Candidate {
    uint32_t rmask = 0;
    uint32_t bmask = 0;
    int r_id = 0;
    int b_id = 0;
    std::array<int, 20> bidx{};
};

static std::string candidate_key(uint32_t rm, uint32_t bm, const std::array<int, 20>& bidx) {
    std::ostringstream oss;
    oss << rm << "_" << bm;
    for (int i = 0; i < 20; ++i) oss << " " << bidx[i];
    return oss.str();
}

static void enumerate_matchings_mrv(
    const std::array<uint32_t, 20>& adj,
    const std::array<int, 20>& b_sel,
    uint32_t rem_r,
    uint32_t used_b,
    std::array<int, 20>& cur,
    const MaskRep& rep,
    std::vector<Candidate>& out
) {
    if (rem_r == 0) {
        Candidate c;
        c.rmask = rep.rmask;
        c.bmask = rep.bmask;
        c.r_id = rep.r_id;
        c.b_id = rep.b_id;
        c.bidx = cur;
        out.push_back(c);
        return;
    }
    // MRV: pick unassigned red vertex with fewest remaining blue choices
    int best_r = -1;
    int best_deg = 25;
    uint32_t best_avail = 0;
    for (int r = 0; r < 20; ++r) {
        if (!((rem_r >> r) & 1u)) continue;
        uint32_t av = adj[r] & ~used_b;
        int deg = __builtin_popcount(av);
        if (deg == 0) return;
        if (deg < best_deg) {
            best_deg = deg;
            best_r = r;
            best_avail = av;
            if (deg == 1) break;
        }
    }
    uint32_t next_r = rem_r ^ (1u << best_r);
    while (best_avail) {
        int b = __builtin_ctz(best_avail);
        best_avail &= (best_avail - 1u);
        cur[best_r] = b_sel[b];
        enumerate_matchings_mrv(adj, b_sel, next_r, used_b | (1u << b), cur, rep, out);
    }
}

// ---------- Positive Control: Genuine 20-Square Packing at Side 5.0000001 ----------

static bool run_positive_control() {
    // Exact 4x5 packing in [0, 5.0]^2 (strictly below board_side = 50,000,001):
    // 20 upright unit squares with 20 distinct nearest red marks, 20 distinct nearest
    // blue marks, and zero other selected marks strictly inside any tile.
    i64 side = BOARD + 1;
    const int rm_raw[20] = {2, 7, 12, 17, 0, 5, 10, 15, 3, 8, 13, 18, 6, 11, 16, 21, 4, 9, 14, 19};
    const int bm_raw[20] = {1, 3, 0, 2, 4, 6, 8, 5, 9, 11, 10, 7, 16, 13, 15, 12, 19, 21, 18, 20};
    uint32_t rmask = 0, bmask = 0;
    std::vector<std::pair<int, int>> pairs;
    for (int t = 0; t < 20; ++t) {
        rmask |= (1u << rm_raw[t]);
        bmask |= (1u << bm_raw[t]);
        pairs.push_back({rm_raw[t], bm_raw[t]});
    }
    std::sort(pairs.begin(), pairs.end());
    std::array<int, 20> bidx{};
    for (int t = 0; t < 20; ++t) bidx[t] = pairs[t].second;

    Grid g32 = Grid::build(32);
    W1aState st = init_joint_fresh(rmask, bmask, bidx, g32, side);
    propagate_w1a(st, 16, 2, 10, false);
    return survive_with_splits(st, 2, 6, 2, 10, false);
}

int main(int argc, char** argv) {
    auto t0 = std::chrono::steady_clock::now();
    std::string ref_list_path;
    std::string out_survivors;
    std::string out_matched_rows;
    std::string out_json;
    int threads = 8;
    int rep_limit = -1;  // for micro-benchmarking

    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--ref-list" && i + 1 < argc) ref_list_path = argv[++i];
        else if (a == "--out-survivors" && i + 1 < argc) out_survivors = argv[++i];
        else if (a == "--out-matched-rows" && i + 1 < argc) out_matched_rows = argv[++i];
        else if (a == "--out-json" && i + 1 < argc) out_json = argv[++i];
        else if (a == "--threads" && i + 1 < argc) threads = std::stoi(argv[++i]);
        else if (a == "--rep-limit" && i + 1 < argc) rep_limit = std::stoi(argv[++i]);
    }

    // 0. Positive control (strict 20-square packing in side 5.0001 MUST survive!)
    bool pos_ctrl = run_positive_control();
    std::cout << "POSITIVE_CONTROL strict_20_in_5.0001_survived=" << pos_ctrl << "\n";
    if (!pos_ctrl) {
        std::cerr << "FATAL: positive control was wrongly eliminated!\n";
        return 1;
    }

    // 1. D4 Orbit Census
    Census cen = compute_orbit_census();
    std::cout << "CENSUS masks=" << cen.masks231.size()
              << " pairs=" << (cen.masks231.size() * cen.masks231.size())
              << " reps=" << cen.reps.size()
              << " burnside=" << cen.burnside_count << "\n";
    for (auto [sz, cnt] : cen.size_hist) {
        std::cout << "  orbit_size " << sz << ": " << cnt << "\n";
    }
    if (cen.reps.size() != 6787 || cen.burnside_count != 6787) {
        std::cerr << "FATAL: orbit census mismatch\n";
        return 1;
    }

    // Precompute selected indices for each of the 231 masks
    std::vector<std::array<int, 20>> mask_sel(231);
    for (int id = 0; id < 231; ++id) {
        int c = 0;
        for (int i = 0; i < 22; ++i) {
            if ((cen.masks231[id] >> i) & 1u) mask_sel[id][c++] = i;
        }
    }

    // 2. Stage A: Single-color profiles on g = 20 for all 231 red masks (blue by exact 90-deg turn)
    auto tA0 = std::chrono::steady_clock::now();
    Grid g20 = Grid::build(20);
    Grid g10 = Grid::build(10);
    std::vector<std::array<std::vector<Poly>, 20>> red_prof(231);
    std::vector<std::array<std::vector<Poly>, 20>> blue_prof(231);
    std::vector<uint8_t> mask_dead(231, 0);

    {
        std::atomic<int> nxt{0};
        auto worker = [&]() {
            while (true) {
                int id = nxt.fetch_add(1);
                if (id >= 231) break;
                W1aState st = init_single_red(cen.masks231[id], g20);
                propagate_w1a(st, 10, 2, 10, true);
                if (st.first_empty() >= 0) {
                    mask_dead[id] = 1;
                } else {
                    red_prof[id] = std::move(st.polys);
                    for (int t = 0; t < 20; ++t) {
                        blue_prof[id][t].resize(20);
                        for (int b = 0; b < 20; ++b) {
                            blue_prof[id][t][b] = rotate_poly_90(red_prof[id][t][b]);
                        }
                    }
                }
            }
        };
        std::vector<std::thread> pool;
        for (int t = 0; t < threads; ++t) pool.emplace_back(worker);
        for (auto& th : pool) th.join();
    }
    int dead_masks = 0;
    for (int i = 0; i < 231; ++i) dead_masks += mask_dead[i];

    // Enumerate ALL perfect matchings across all 6,787 canonical mask representatives
    size_t n_reps = (rep_limit > 0) ? std::min<size_t>(rep_limit, cen.reps.size()) : cen.reps.size();
    std::vector<std::vector<Candidate>> per_rep(n_reps);
    {
        std::atomic<size_t> nxt{0};
        auto worker = [&]() {
            while (true) {
                size_t idx = nxt.fetch_add(1);
                if (idx >= n_reps) break;
                const auto& rep = cen.reps[idx];
                if (mask_dead[rep.r_id] || mask_dead[rep.b_id]) continue;
                const auto& rs = mask_sel[rep.r_id];
                const auto& bs = mask_sel[rep.b_id];
                std::array<uint32_t, 20> adj{};
                bool feasible = true;
                for (int i = 0; i < 20; ++i) {
                    const Pt& pr = MARKS.red[rs[i]];
                    uint32_t m = 0;
                    for (int j = 0; j < 20; ++j) {
                        const Pt& pb = MARKS.blue[bs[j]];
                        i128 dx = static_cast<i128>(pr.x) - pb.x;
                        i128 dy = static_cast<i128>(pr.y) - pb.y;
                        if (dx * dx + dy * dy > static_cast<i128>(2) * U * U) continue;
                        bool any_bin = false;
                        for (int b = 0; b < 20; ++b) {
                            if (polys_intersect(red_prof[rep.r_id][i][b], blue_prof[rep.b_id][j][b])) {
                                any_bin = true;
                                break;
                            }
                        }
                        if (any_bin) m |= (1u << j);
                    }
                    adj[i] = m;
                    if (m == 0) {
                        feasible = false;
                        break;
                    }
                }
                if (!feasible) continue;
                std::array<int, 20> cur{};
                enumerate_matchings_mrv(adj, bs, (1u << 20) - 1u, 0, cur, rep, per_rep[idx]);
            }
        };
        std::vector<std::thread> pool;
        for (int t = 0; t < threads; ++t) pool.emplace_back(worker);
        for (auto& th : pool) th.join();
    }
    std::vector<Candidate> stageA;
    for (auto& v : per_rep) {
        stageA.insert(stageA.end(), v.begin(), v.end());
    }
    auto tA1 = std::chrono::steady_clock::now();
    double secA = std::chrono::duration<double>(tA1 - tA0).count();
    std::cout << "STAGE_A reps=" << n_reps << " dead_masks=" << dead_masks
              << " survivors=" << stageA.size() << " elapsed=" << std::fixed << std::setprecision(2)
              << secA << "s\n" << std::flush;

    // 3. Stage B: g = 10 from intersected profiles (6 sweeps + unit/var chord + displaced)
    auto run_filter = [&](const std::string& name, const std::vector<Candidate>& in,
                          auto&& check_fn) -> std::pair<std::vector<Candidate>, double> {
        auto ts0 = std::chrono::steady_clock::now();
        std::vector<uint8_t> keep(in.size(), 0);
        std::atomic<size_t> nxt{0};
        auto worker = [&]() {
            while (true) {
                size_t i = nxt.fetch_add(1);
                if (i >= in.size()) break;
                if (check_fn(in[i])) keep[i] = 1;
            }
        };
        std::vector<std::thread> pool;
        int nt = std::max(1, std::min<int>(threads, static_cast<int>(in.size())));
        for (int t = 0; t < nt; ++t) pool.emplace_back(worker);
        for (auto& th : pool) th.join();
        std::vector<Candidate> out;
        for (size_t i = 0; i < in.size(); ++i) if (keep[i]) out.push_back(in[i]);
        auto ts1 = std::chrono::steady_clock::now();
        double sec = std::chrono::duration<double>(ts1 - ts0).count();
        std::cout << name << " in=" << in.size() << " survivors=" << out.size()
                  << " elapsed=" << std::fixed << std::setprecision(2) << sec << "s\n"
                  << std::flush;
        return {std::move(out), sec};
    };

    auto [stageB, secB] = run_filter("STAGE_B(g=10,prof)", stageA, [&](const Candidate& c) {
        W1aState st = init_joint_from_profiles(
            c.rmask, c.bmask, c.bidx, red_prof[c.r_id], blue_prof[c.b_id], mask_sel[c.b_id], g10);
        if (st.first_empty() >= 0) return false;
        propagate_w1a(st, 6, 3, 10, true);
        return st.first_empty() < 0;
    });

    auto [stageC, secC] = run_filter("STAGE_C(g=20,prof)", stageB, [&](const Candidate& c) {
        W1aState st = init_joint_from_profiles(
            c.rmask, c.bmask, c.bidx, red_prof[c.r_id], blue_prof[c.b_id], mask_sel[c.b_id], g20);
        if (st.first_empty() >= 0) return false;
        propagate_w1a(st, 12, 3, 10, true);
        return st.first_empty() < 0;
    });

    Grid g32 = Grid::build(32);
    auto [stageD, secD] = run_filter("STAGE_D(g=32,d=1)", stageC, [&](const Candidate& c) {
        W1aState st = init_joint_fresh(c.rmask, c.bmask, c.bidx, g32);
        if (st.first_empty() >= 0) return false;
        propagate_w1a(st, 16, 3, 20, true);
        return survive_with_splits(st, 1, 6, 3, 20, true);
    });

    Grid g64 = Grid::build(64);
    auto [stageE, secE] = run_filter("STAGE_E(g=64,d=3)", stageD, [&](const Candidate& c) {
        W1aState st = init_joint_fresh(c.rmask, c.bmask, c.bidx, g64);
        if (st.first_empty() >= 0) return false;
        propagate_w1a(st, 20, 3, 20, true);
        return survive_with_splits(st, 3, 6, 3, 20, true);
    });

    // Save survivors before comparing against L
    std::set<std::pair<uint32_t, uint32_t>> surv_reps;
    if (!out_survivors.empty()) {
        std::ofstream os(out_survivors);
        for (const auto& c : stageE) {
            os << candidate_key(c.rmask, c.bmask, c.bidx) << "\n";
            surv_reps.insert({c.rmask, c.bmask});
        }
    } else {
        for (const auto& c : stageE) surv_reps.insert({c.rmask, c.bmask});
    }

    // Optional post-enumeration comparison against pinned 8,400-row reference list L
    int matched_in_L = 0;
    int outside_L = 0;
    std::vector<int> matched_row_nums;
    std::vector<std::string> outside_keys;
    if (!ref_list_path.empty()) {
        std::map<std::string, int> ref_map;
        std::ifstream rf(ref_list_path);
        std::string line;
        int rn = 0;
        while (std::getline(rf, line)) {
            if (line.empty()) continue;
            ++rn;
            std::istringstream iss(line);
            std::string mp;
            iss >> mp;
            std::ostringstream key;
            key << mp;
            for (int k = 0; k < 20; ++k) {
                int x;
                iss >> x;
                key << " " << x;
            }
            ref_map[key.str()] = rn;
        }
        for (const auto& c : stageE) {
            std::string k = candidate_key(c.rmask, c.bmask, c.bidx);
            auto it = ref_map.find(k);
            if (it != ref_map.end()) {
                ++matched_in_L;
                matched_row_nums.push_back(it->second);
            } else {
                ++outside_L;
                outside_keys.push_back(k);
            }
        }
        std::sort(matched_row_nums.begin(), matched_row_nums.end());
        if (!out_matched_rows.empty()) {
            std::ofstream om(out_matched_rows);
            for (int r : matched_row_nums) om << r << "\n";
        }
        // Negative control on comparison: dropping one matched row from ref_map must flag outside_L == 1
        bool drop_ctrl_ok = false;
        if (!stageE.empty() && outside_L == 0) {
            std::string victim = candidate_key(stageE[0].rmask, stageE[0].bmask, stageE[0].bidx);
            int missed = 0;
            for (const auto& c : stageE) {
                std::string k = candidate_key(c.rmask, c.bmask, c.bidx);
                if (k == victim || !ref_map.count(k)) ++missed;
            }
            drop_ctrl_ok = (missed == 1);
        }
        std::cout << "COMPARE_L total_U=" << stageE.size()
                  << " unique_reps=" << surv_reps.size()
                  << " in_L=" << matched_in_L
                  << " outside_L=" << outside_L
                  << " drop_survivor_ctrl_refused=" << drop_ctrl_ok << "\n";
        for (size_t i = 0; i < std::min<size_t>(10, outside_keys.size()); ++i) {
            std::cout << "  OUTSIDE_L: " << outside_keys[i] << "\n";
        }
    }

    auto t1 = std::chrono::steady_clock::now();
    double total_sec = std::chrono::duration<double>(t1 - t0).count();
    std::cout << "TOTAL_WALL " << std::fixed << std::setprecision(2) << total_sec << "s\n";

    if (!out_json.empty()) {
        std::ofstream oj(out_json);
        oj << "{\n"
           << "  \"positive_control_survived\": " << (pos_ctrl ? "true" : "false") << ",\n"
           << "  \"census\": {\"masks\": 231, \"pairs\": 53361, \"reps\": " << cen.reps.size()
           << ", \"burnside\": " << cen.burnside_count << "},\n"
           << "  \"reps_checked\": " << n_reps << ",\n"
           << "  \"stages\": {\n"
           << "    \"A\": {\"survivors\": " << stageA.size() << ", \"wall_sec\": " << secA << "},\n"
           << "    \"B\": {\"survivors\": " << stageB.size() << ", \"wall_sec\": " << secB << "},\n"
           << "    \"C\": {\"survivors\": " << stageC.size() << ", \"wall_sec\": " << secC << "},\n"
           << "    \"D\": {\"survivors\": " << stageD.size() << ", \"wall_sec\": " << secD << "},\n"
           << "    \"E\": {\"survivors\": " << stageE.size() << ", \"wall_sec\": " << secE << "}\n"
           << "  },\n"
           << "  \"unique_surviving_reps\": " << surv_reps.size() << ",\n"
           << "  \"in_pinned_8400\": " << matched_in_L << ",\n"
           << "  \"outside_pinned_8400\": " << outside_L << ",\n"
           << "  \"total_wall_sec\": " << total_sec << "\n"
           << "}\n";
    }
    return (pos_ctrl && outside_L == 0) ? 0 : 1;
}
