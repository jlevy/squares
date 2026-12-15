// Clean-room C++17 W1b certificate verifier for #1227 (v3, 37-cases, 11-cases).
// Reconstructs every polygon from the assigned marks alone using exact __int128 arithmetic.
// Exports regenerated Q enclosures for the 4 grid rows and corner row 6431.

#include "w1b_geom.hpp"

#include <atomic>
#include <chrono>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using namespace w1b;

static const MarkTable MARKS = MarkTable::make();

struct Assignment {
    int row_num = 0;  // 1-based line number in file
    uint32_t rmask = 0;
    uint32_t bmask = 0;
    std::array<int, 20> ridx{};
    std::array<int, 20> bidx{};
    std::array<int, 2> runused{};
    std::array<int, 2> bunused{};
    int label = -1;
};

static bool parse_assignment_line(const std::string& line, int row_num, Assignment& out) {
    std::istringstream iss(line);
    std::string mpair;
    if (!(iss >> mpair)) return false;
    auto pos = mpair.find('_');
    if (pos == std::string::npos) return false;
    out.row_num = row_num;
    out.rmask = static_cast<uint32_t>(std::stoul(mpair.substr(0, pos)));
    out.bmask = static_cast<uint32_t>(std::stoul(mpair.substr(pos + 1)));
    int rc = 0, ru = 0;
    for (int i = 0; i < 22; ++i) {
        if ((out.rmask >> i) & 1u) {
            if (rc >= 20) return false;
            out.ridx[rc++] = i;
        } else {
            if (ru >= 2) return false;
            out.runused[ru++] = i;
        }
    }
    if (rc != 20 || ru != 2) return false;
    int bu = 0;
    for (int i = 0; i < 22; ++i) {
        if (!((out.bmask >> i) & 1u)) {
            if (bu >= 2) return false;
            out.bunused[bu++] = i;
        }
    }
    if (bu != 2) return false;
    uint32_t seen = 0;
    for (int t = 0; t < 20; ++t) {
        if (!(iss >> out.bidx[t])) return false;
        if (out.bidx[t] < 0 || out.bidx[t] >= 22) return false;
        seen |= (1u << out.bidx[t]);
    }
    if (seen != out.bmask) return false;
    if (!(iss >> out.label)) out.label = -1;
    return true;
}

class GridCache {
   public:
    const Grid& get(int g) {
        std::lock_guard<std::mutex> lk(mu_);
        auto it = cache_.find(g);
        if (it != cache_.end()) return it->second;
        auto [ins, _] = cache_.emplace(g, Grid::build(g));
        return ins->second;
    }

   private:
    std::mutex mu_;
    std::map<int, Grid> cache_;
};

static GridCache GRIDS;

struct State {
    const Grid* grid = nullptr;
    Assignment asgn;
    std::array<std::vector<Poly>, 20> polys;
    // Nearby mask for sweeps (both red and blue assigned marks within 2U)
    std::array<uint32_t, 20> near_mask{};
    // Precomputed tile-bin bboxes? Computed on demand for simplicity and correctness.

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

static Poly init_tile_bin(const Grid& gr, int bin, const Assignment& asgn, int t) {
    int g = gr.g;
    int nsub = (g <= 64) ? 6 : 2;
    const Pt& pr = MARKS.red[asgn.ridx[t]];
    const Pt& pb = MARKS.blue[asgn.bidx[t]];

    // Collect nearby other selected marks (both colors) within 2U of pr or pb,
    // and nearby rival marks of the same color within sqrt(2)*U (use 1.5U for safety).
    std::vector<Pt> other_sel;
    other_sel.reserve(38);
    for (int i = 0; i < 22; ++i) {
        if (((asgn.rmask >> i) & 1u) && i != asgn.ridx[t]) {
            const Pt& q = MARKS.red[i];
            if (dist_sq_le(q, pr, 15000000) || dist_sq_le(q, pb, 15000000)) {
                other_sel.push_back(q);
            }
        }
        if (((asgn.bmask >> i) & 1u) && i != asgn.bidx[t]) {
            const Pt& q = MARKS.blue[i];
            if (dist_sq_le(q, pr, 15000000) || dist_sq_le(q, pb, 15000000)) {
                other_sel.push_back(q);
            }
        }
    }
    std::vector<Pt> rival_r, rival_b;
    for (int idx : asgn.runused) rival_r.push_back(MARKS.red[idx]);
    for (int idx : asgn.bunused) rival_b.push_back(MARKS.blue[idx]);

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
        Poly poly = box_poly(wm, BOARD - wm, wm, BOARD - wm);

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

        // Exclude other selected marks first (per PROOF.md:116)
        for (const auto& q : other_sel) {
            poly = clip_exclude_point(poly, q, e0, e1, mid);
            if (poly.empty()) break;
        }
        if (poly.empty()) continue;

        // Nearest-mark L_inf cuts for red and blue rivals
        for (const auto& q : rival_r) {
            poly = clip_nearest_mark(poly, pr, q, e0, e1);
            if (poly.empty()) break;
        }
        if (poly.empty()) continue;
        for (const auto& q : rival_b) {
            poly = clip_nearest_mark(poly, pb, q, e0, e1);
            if (poly.empty()) break;
        }
        if (!poly.empty()) {
            hull_pts.insert(hull_pts.end(), poly.v.begin(), poly.v.end());
        }
    }
    return convex_hull(hull_pts);
}

static State init_state(const Assignment& asgn, int g) {
    State st;
    st.grid = &GRIDS.get(g);
    st.asgn = asgn;
    for (int t = 0; t < 20; ++t) {
        st.polys[t].resize(g);
        for (int b = 0; b < g; ++b) {
            st.polys[t][b] = init_tile_bin(*st.grid, b, asgn, t);
        }
        uint32_t nm = 0;
        for (int j = 0; j < 20; ++j) {
            if (j == t) continue;
            if (dist_sq_le(MARKS.red[asgn.ridx[t]], MARKS.red[asgn.ridx[j]], 2 * U) &&
                dist_sq_le(MARKS.blue[asgn.bidx[t]], MARKS.blue[asgn.bidx[j]], 2 * U)) {
                nm |= (1u << j);
            }
        }
        st.near_mask[t] = nm;
    }
    return st;
}

static void reapply_wall_and_marks(State& st) {
    const Grid& gr = *st.grid;
    int g = gr.g;
    for (int t = 0; t < 20; ++t) {
        const Pt& pr = MARKS.red[st.asgn.ridx[t]];
        const Pt& pb = MARKS.blue[st.asgn.bidx[t]];
        for (int b = 0; b < g; ++b) {
            Poly& poly = st.polys[t][b];
            if (poly.empty()) continue;
            const auto& bi = gr.bins[b];
            i64 wm = bi.wall_margin;
            poly = clip_halfplane(poly, 1, 0, wm);
            poly = clip_halfplane(poly, -1, 0, -(BOARD - wm));
            poly = clip_halfplane(poly, 0, 1, wm);
            poly = clip_halfplane(poly, 0, -1, -(BOARD - wm));
            poly = clip_contains_mark(poly, pr, bi.mid, bi.mark_rad);
            poly = clip_contains_mark(poly, pb, bi.mid, bi.mark_rad);
        }
    }
}

// Fast O(g) per-bin source-projection cache for contracting target tiles against source tile j.
struct SourceCache {
    int g = 0;
    static constexpr i128 INF = (static_cast<i128>(1) << 120);
    // For each nid in [0, 4*g): best and second-best of (min_proj[bj][nid] + h_min(bj, nid))
    std::vector<i128> other_min1, other_min2;
    std::vector<int> other_arg1;
    // For each nid in [0, 4*g): best and second-best of (min_proj[bj][nid] + t1(bj, nid)) over bj containing nid
    std::vector<i128> own_min1, own_min2;
    std::vector<int> own_arg1;
    std::vector<int> active_own_nids;
    // Coincident bin rhs: for each bin b (if live in j), 8 entries (4 for e0, 4 for e1)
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

    void build(const State& st, int j) {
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
            // 1. Update other_min for all 4*g normals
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
            // 2. Update own_min and coinc_rhs for the 8 endpoint normals of bj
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

// Contract target tile i against precomputed source cache for tile j.
static bool contract_with_cache(State& st, int i, const SourceCache& sc) {
    const Grid& gr = *st.grid;
    int g = gr.g;
    int nn = 4 * g;
    bool changed = false;

    std::vector<i128> best_rhs(nn, SourceCache::INF);
    std::vector<int> touched;
    touched.reserve(nn);
    std::vector<HalfPlane> cuts;
    cuts.reserve(nn);

    auto add_cut = [&](int nid, i128 rhs) {
        if (rhs >= SourceCache::INF / 2) return;
        if (best_rhs[nid] == SourceCache::INF) touched.push_back(nid);
        if (rhs < best_rhs[nid]) best_rhs[nid] = rhs;
    };

    for (int bi = 0; bi < g; ++bi) {
        Poly& pi = st.polys[i][bi];
        if (pi.empty()) continue;
        const auto& bin = gr.bins[bi];
        touched.clear();

        // Owner = i, bj != bi (8 endpoint normals of bi)
        for (int rot = 0; rot < 4; ++rot) {
            int n0 = bin.nid0[rot];
            i128 om0 = (sc.other_arg1[n0] == bi) ? sc.other_min2[n0] : sc.other_min1[n0];
            if (om0 < SourceCache::INF / 2) add_cut(n0, om0 + bin.t1_e0);

            int n1 = bin.nid1[rot];
            i128 om1 = (sc.other_arg1[n1] == bi) ? sc.other_min2[n1] : sc.other_min1[n1];
            if (om1 < SourceCache::INF / 2) add_cut(n1, om1 + bin.t1_e1);
        }

        // Owner = j, bj != bi (over active_own_nids)
        const i128* h_row = &gr.h_min[static_cast<size_t>(bi) * g];
        for (int nid : sc.active_own_nids) {
            i128 om = (sc.own_arg1[nid] == bi) ? sc.own_min2[nid] : sc.own_min1[nid];
            if (om < SourceCache::INF / 2) {
                add_cut(nid, om + h_row[nid % g]);
            }
        }

        // Coincident bin bj == bi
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
            best_rhs[nid] = SourceCache::INF;
        }
        Poly np = clip_union(pi, cuts);
        if (np != pi) {
            pi = std::move(np);
            changed = true;
        }
    }
    return changed;
}

// Pairwise contraction uses SourceCache directly in run_sweeps and check_v3_branch.

// Guaranteed unit-chord interval [A_t, B_t] for tile t on axis ax (0=x, 1=y).
// Note A_t may exceed B_t if no single line is guaranteed; both are clamped to [0, BOARD].
static std::pair<i64, i64> tile_chord_interval(const State& st, int t, int ax) {
    const Grid& gr = *st.grid;
    i64 A = 0;
    i64 B = BOARD;
    for (int b = 0; b < gr.g; ++b) {
        const Poly& p = st.polys[t][b];
        if (p.empty()) continue;
        i64 mn = BOARD, mx = 0;
        for (const auto& v : p.v) {
            i64 c = (ax == 0) ? v.x : v.y;
            if (c < mn) mn = c;
            if (c > mx) mx = c;
        }
        i64 r = gr.bins[b].chord_rad;
        if (mx - r > A) A = mx - r;
        if (mn + r < B) B = mn + r;
    }
    if (A < 0) A = 0;
    if (A > BOARD) A = BOARD;
    if (B < 0) B = 0;
    if (B > BOARD) B = BOARD;
    return {A, B};
}

// Op 400: unit-chord sweep on both axes.
static bool op_unit_chord(State& st) {
    const Grid& gr = *st.grid;
    bool changed = false;
    for (int ax = 0; ax < 2; ++ax) {
        std::array<i64, 20> A{}, B{};
        for (int t = 0; t < 20; ++t) {
            auto [a, b] = tile_chord_interval(st, t, ax);
            A[t] = a;
            B[t] = b;
        }
        for (int s = 0; s < 20; ++s) {
            if (A[s] > B[s]) continue;
            i64 pos = A[s];
            int cnt = 0;
            uint32_t mask4 = 0;
            i64 common_b = BOARD;
            for (int t = 0; t < 20; ++t) {
                if (A[t] <= pos && pos <= B[t]) {
                    ++cnt;
                    mask4 |= (1u << t);
                    if (B[t] < common_b) common_b = B[t];
                }
            }
            if (cnt >= 5) {
                st.empty_tile0();
                return true;
            }
            if (cnt == 4) {
                i64 a = pos;
                i64 b = common_b;
                for (int k = 0; k < 20; ++k) {
                    if ((mask4 >> k) & 1u) continue;
                    for (int w = 0; w < gr.g; ++w) {
                        Poly& pk = st.polys[k][w];
                        if (pk.empty()) continue;
                        i64 r = gr.bins[w].chord_rad;
                        std::vector<HalfPlane> cuts(2);
                        if (ax == 0) {
                            cuts[0] = {-1, 0, -(a - r)};
                            cuts[1] = {1, 0, b + r};
                        } else {
                            cuts[0] = {0, -1, -(a - r)};
                            cuts[1] = {0, 1, b + r};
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

static i64 bin_chord_len(const BinInfo& bi, i64 d) {
    i64 best = bi.plateau;
    for (int k = 0; k < bi.n_test; ++k) {
        const auto& ta = bi.test[k];
        if (d >= ta.half_w) return 0;
        if (ta.cs_num > 0) {
            i64 val = static_cast<i64>(
                floor_div(static_cast<i128>(U) * (ta.half_w - d), ta.cs_num));
            if (val < best) best = val;
        }
    }
    return best < 0 ? 0 : best;
}

static i64 bin_forbidden_rad(const BinInfo& bi, i64 room) {
    if (room > bi.plateau) return -1;
    i64 rad = BOARD;
    for (int k = 0; k < bi.n_test; ++k) {
        const auto& ta = bi.test[k];
        i64 sub = static_cast<i64>(
            ceil_div(static_cast<i128>(room) * ta.cs_num, U));
        i64 r = ta.half_w - sub;
        if (r < rad) rad = r;
    }
    return rad;
}

// Op 401: variable-chord sweep on both axes.
static bool op_var_chord(State& st) {
    const Grid& gr = *st.grid;
    bool changed = false;
    for (int ax = 0; ax < 2; ++ax) {
        std::vector<i64> lines;
        lines.reserve(90);
        for (int k = 1; k < 50; ++k) lines.push_back(static_cast<i64>(k) * 1000000);
        for (int t = 0; t < 20; ++t) {
            auto [a, b] = tile_chord_interval(st, t, ax);
            if (a <= b) {
                lines.push_back(a);
                lines.push_back(b);
            }
        }
        std::sort(lines.begin(), lines.end());
        lines.erase(std::unique(lines.begin(), lines.end()), lines.end());

        // Precompute per-tile per-bin axis min/max before modifying polygons on this axis
        // (or recompute per line; note old lower bounds remain valid as outer sets shrink)
        std::array<std::vector<std::pair<i64, i64>>, 20> bounds;
        for (int t = 0; t < 20; ++t) {
            bounds[t].resize(gr.g, {BOARD + 1, -1});
            for (int w = 0; w < gr.g; ++w) {
                const Poly& p = st.polys[t][w];
                if (p.empty()) continue;
                i64 mn = BOARD, mx = 0;
                for (const auto& v : p.v) {
                    i64 c = (ax == 0) ? v.x : v.y;
                    if (c < mn) mn = c;
                    if (c > mx) mx = c;
                }
                bounds[t][w] = {mn, mx};
            }
        }

        for (i64 pos : lines) {
            std::array<i64, 20> len{};
            i64 total = 0;
            for (int t = 0; t < 20; ++t) {
                i64 mn_len = BOARD;
                bool any = false;
                for (int w = 0; w < gr.g; ++w) {
                    if (bounds[t][w].first > bounds[t][w].second) continue;
                    any = true;
                    i64 d1 = iabs64(bounds[t][w].first - pos);
                    i64 d2 = iabs64(bounds[t][w].second - pos);
                    i64 dmax = std::max(d1, d2);
                    i64 cl = bin_chord_len(gr.bins[w], dmax);
                    if (cl < mn_len) mn_len = cl;
                    if (mn_len == 0) break;
                }
                len[t] = any ? mn_len : 0;
                total += len[t];
            }
            if (total >= BOARD) {
                st.empty_tile0();
                return true;
            }
            for (int t = 0; t < 20; ++t) {
                i64 room = BOARD - (total - len[t]);
                if (room > 2 * U) continue;  // > sqrt(2)*U, cannot exceed plateau
                for (int w = 0; w < gr.g; ++w) {
                    Poly& pt = st.polys[t][w];
                    if (pt.empty()) continue;
                    i64 rad = bin_forbidden_rad(gr.bins[w], room);
                    if (rad <= 0) continue;
                    // Quick check: does polygon enter (pos - rad, pos + rad)?
                    if (bounds[t][w].second <= pos - rad || bounds[t][w].first >= pos + rad) {
                        continue;
                    }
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

// Op 404: displaced-point disjunction (COVERS.md).
static bool op_displaced(State& st) {
    const Grid& gr = *st.grid;
    bool changed = false;
    for (int color = 0; color < 2; ++color) {
        const auto& marks = (color == 0) ? MARKS.red : MARKS.blue;
        const auto& disps = (color == 0) ? MARKS.disp_red : MARKS.disp_blue;
        const auto& unused = (color == 0) ? st.asgn.runused : st.asgn.bunused;
        const Pt& u1 = marks[unused[0]];
        const Pt& u2 = marks[unused[1]];

        for (int t = 0; t < 20; ++t) {
            int midx = (color == 0) ? st.asgn.ridx[t] : st.asgn.bidx[t];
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
                // All 7 displaced points are compulsory in tile t -> exclude from all other tiles
                for (int i = 0; i < 20; ++i) {
                    if (i == t) continue;
                    // Quick distance check against tile i's assigned marks
                    const Pt& ir = MARKS.red[st.asgn.ridx[i]];
                    const Pt& ib = MARKS.blue[st.asgn.bidx[i]];
                    for (const auto& dp : disps[midx]) {
                        if (!dist_sq_le(dp, ir, 16000000) && !dist_sq_le(dp, ib, 16000000)) {
                            continue;
                        }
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

// ---------- Five-Tile Path Terminal (Paths-v2.md / PATHS.md) ----------

struct PathRec {
    int axis = 0;
    int M = 0;
    int sign = 0;
    int r = 0;
    std::array<int, 5> tiles{};
};

struct Box {
    i64 x0 = BOARD, x1 = 0, y0 = BOARD, y1 = 0;
    bool empty = true;
};

static Box poly_box_swapped(const Poly& p, int axis) {
    Box b;
    if (p.empty()) return b;
    b.empty = false;
    for (const auto& v : p.v) {
        i64 x = (axis == 0) ? v.x : v.y;
        i64 y = (axis == 0) ? v.y : v.x;
        if (x < b.x0) b.x0 = x;
        if (x > b.x1) b.x1 = x;
        if (y < b.y0) b.y0 = y;
        if (y > b.y1) b.y1 = y;
    }
    return b;
}

static void merge_box(Box& dst, const Box& src) {
    if (src.empty) return;
    if (dst.empty) {
        dst = src;
        return;
    }
    dst.x0 = std::min(dst.x0, src.x0);
    dst.x1 = std::max(dst.x1, src.x1);
    dst.y0 = std::min(dst.y0, src.y0);
    dst.y1 = std::max(dst.y1, src.y1);
}

// Step test between box u and box v along +x with max abs slope a (in 10^-4 units).
// Returns 0 = not forward, 1 = forward, 2 = forced.
static int step_status(const Box& u, const Box& v, i64 a_1e4) {
    i64 l = v.x0 - u.x1;
    i64 h = v.x1 - u.x0;
    i64 w = std::max(iabs64(v.y1 - u.y0), iabs64(u.y1 - v.y0));
    if (static_cast<i128>(10000) * l <= static_cast<i128>(a_1e4) * w) return 0;
    // Forced check: max_{t in [0, a]} (w + t*h - U*sqrt(1 + t^2)) <= 0
    if (static_cast<i128>(10000) * h >= static_cast<i128>(a_1e4) * U) {
        i128 lhs = static_cast<i128>(10000) * w + static_cast<i128>(a_1e4) * h;
        i128 rhs_sq = (static_cast<i128>(10000) * 10000 + static_cast<i128>(a_1e4) * a_1e4) *
                      static_cast<i128>(U) * U;
        if (lhs * lhs <= rhs_sq) return 2;
    } else {
        i128 lhs_sq = static_cast<i128>(w) * w + static_cast<i128>(h) * h;
        if (lhs_sq <= static_cast<i128>(U) * U) return 2;
    }
    return 1;
}

// Check range <= G(e) * U, where e = e_1e4 / 10000 and G(e) = (1 - 3e/2 - e^2/2) / (1 + e^2)^2.
static bool check_G_bound(i64 range_units, i64 e_1e4) {
    // num = 2*10^8 - 3*10^4*e - e^2  (scaled by 2 * 10^8)
    // den = 2 * (10^8 + e^2)^2 / 10^8  -> multiply both sides by 2 * (10^8 + e^2)^2
    i128 E = e_1e4;
    i128 S = 10000;
    i128 S2 = S * S;
    i128 num = 2 * S2 - 3 * S * E - E * E;
    if (num <= 0) return false;
    i128 denom_part = S2 + E * E;
    // range / U <= (num / (2 * S^2)) / (denom_part / S^2)^2 = num * S^2 / (2 * denom_part^2)
    // <=> 2 * range * denom_part^2 <= U * num * S^2
    i128 lhs = static_cast<i128>(2) * range_units * denom_part * denom_part;
    i128 rhs = static_cast<i128>(U) * num * S2;
    return lhs <= rhs;
}

static bool check_perp_chain_dfs(
    int depth,
    int target_d,
    int cur_tile,
    int final_tile,
    const Box& final_box_bin,
    i64 final_a,
    int side,  // 0 = lower wall (+y), 1 = upper wall (-y)
    uint32_t used_mask,
    i64 cur_x0,
    i64 cur_x1,
    i64 cur_e,
    const std::array<Box, 20>& tbox,
    const std::array<i64, 20>& tamax
) {
    // Check transverse distance from final_tile (in bin w) to earlier tiles <= (1/2 - a^2/4)*U
    i128 D_rhs = (static_cast<i128>(2) * 100000000 - static_cast<i128>(final_a) * final_a) * U;
    auto check_dist_to_final = [&](const Box& b) -> bool {
        i64 dist = std::max(iabs64(final_box_bin.x1 - b.x0), iabs64(b.x1 - final_box_bin.x0));
        return static_cast<i128>(4) * 100000000 * dist <= D_rhs;
    };
    auto orient_for_step = [&](const Box& b) -> Box {
        // Make longitudinal axis = direction away from wall (+y if side==0, 5U-y if side==1),
        // transverse axis = x.
        if (side == 0) return {b.y0, b.y1, b.x0, b.x1, b.empty};
        return {BOARD - b.y1, BOARD - b.y0, b.x0, b.x1, b.empty};
    };

    if (depth == target_d) {
        // Final step from cur_tile -> final_tile (using final_box_bin!)
        if (cur_e > 4400) return false;
        if (!check_G_bound(cur_x1 - cur_x0, cur_e)) return false;
        return step_status(orient_for_step(tbox[cur_tile]),
                           orient_for_step(final_box_bin),
                           std::max(tamax[cur_tile], final_a)) == 2;
    }

    for (int nxt = 0; nxt < 20; ++nxt) {
        if ((used_mask >> nxt) & 1u) continue;
        if (nxt == final_tile) continue;
        i64 ne = std::max(cur_e, tamax[nxt]);
        if (ne > 4400) continue;
        if (!check_dist_to_final(tbox[nxt])) continue;
        i64 nx0 = std::min(cur_x0, tbox[nxt].x0);
        i64 nx1 = std::max(cur_x1, tbox[nxt].x1);
        if (!check_G_bound(nx1 - nx0, ne)) continue;
        if (depth > 0) {
            if (step_status(orient_for_step(tbox[cur_tile]),
                            orient_for_step(tbox[nxt]),
                            std::max(tamax[cur_tile], tamax[nxt])) != 2) {
                continue;
            }
        }
        if (check_perp_chain_dfs(depth + 1, target_d, nxt, final_tile, final_box_bin, final_a,
                                 side, used_mask | (1u << nxt), nx0, nx1, ne, tbox, tamax)) {
            return true;
        }
    }
    return false;
}

static bool verify_paths(const State& st, const std::vector<PathRec>& paths) {
    if (st.first_empty() >= 0) return false;  // PROOF.md: empty state cannot infer a path
    if (paths.empty() || paths.size() > 2) return false;
    const Grid& gr = *st.grid;
    int g = gr.g;

    std::pair<int, int> switch_pair[2] = {{-1, -1}, {-1, -1}};
    for (size_t pi = 0; pi < paths.size(); ++pi) {
        const auto& pr = paths[pi];
        if (pr.axis != 0 && pr.axis != 1) return false;
        // Distinct 5 tiles
        uint32_t seen = 0;
        for (int k = 0; k < 5; ++k) {
            if (pr.tiles[k] < 0 || pr.tiles[k] >= 20) return false;
            if ((seen >> pr.tiles[k]) & 1u) return false;
            seen |= (1u << pr.tiles[k]);
        }

        // Compute per-tile overall box (in path frame) and max slope, plus per-bin boxes
        std::array<Box, 20> tbox;
        std::array<i64, 20> tamax{};
        std::array<std::pair<i64, i64>, 20> x_chord{};
        for (int t = 0; t < 20; ++t) {
            for (int w = 0; w < g; ++w) {
                if (st.polys[t][w].empty()) continue;
                merge_box(tbox[t], poly_box_swapped(st.polys[t][w], pr.axis));
                if (gr.bins[w].slope_1e4 > tamax[t]) tamax[t] = gr.bins[w].slope_1e4;
            }
            x_chord[t] = tile_chord_interval(st, t, pr.axis);
        }

        bool straight = (pr.M == 0 && pr.sign == 0 && pr.r == 0);
        if (straight) {
            if (paths.size() != 1) return false;
            for (int k = 0; k < 4; ++k) {
                int u = pr.tiles[k], v = pr.tiles[k + 1];
                if (step_status(tbox[u], tbox[v], std::max(tamax[u], tamax[v])) != 2) return false;
            }
            return true;
        }
        if (pr.M < 1 || pr.M > 4 || pr.r < 1 || pr.r > 4 || (pr.sign != 1 && pr.sign != -1)) {
            return false;
        }

        // Check steps
        for (int k = 0; k < 4; ++k) {
            int u = pr.tiles[k], v = pr.tiles[k + 1];
            int st_edge = step_status(tbox[u], tbox[v], std::max(tamax[u], tamax[v]));
            if (paths.size() == 1 || k != pr.r - 1) {
                if (st_edge != 2) return false;
            } else {
                if (st_edge < 1) return false;
                switch_pair[pi] = {std::min(u, v), std::max(u, v)};
            }
        }

        // Arm range bounds (including opposite switch tile in slope bound only)
        auto check_arm = [&](int lo, int hi, int opp_switch) -> bool {
            i64 y0 = BOARD, y1 = 0;
            i64 e = tamax[opp_switch];
            for (int k = lo; k < hi; ++k) {
                int t = pr.tiles[k];
                y0 = std::min(y0, tbox[t].y0);
                y1 = std::max(y1, tbox[t].y1);
                e = std::max(e, tamax[t]);
            }
            return check_G_bound(y1 - y0, e);
        };
        if (!check_arm(0, pr.r, pr.tiles[pr.r])) return false;
        if (!check_arm(pr.r, 5, pr.tiles[pr.r - 1])) return false;

        // Offset tests on both sides for every tile and every live bin
        for (int k = 0; k < 5; ++k) {
            int t = pr.tiles[k];
            for (int w = 0; w < g; ++w) {
                if (st.polys[t][w].empty()) continue;
                Box bw = poly_box_swapped(st.polys[t][w], pr.axis);
                i64 aw = gr.bins[w].slope_1e4;
                for (int side = 0; side < 2; ++side) {
                    int d = (side == 0) ? (pr.M - 1) : (4 - pr.M);
                    i64 exc = (side == 0) ? (bw.y0 - static_cast<i64>(d) * U - H)
                                          : ((BOARD - bw.y1) - static_cast<i64>(d) * U - H);
                    // Test 1: direct coordinate bound exc >= aw^2 / 4
                    if (d == 0) continue;  // wall margin H(c+s) >= 1/2 + F(z)/2 identically for |z|<=1
                    if (exc >= 0 &&
                        static_cast<i128>(4) * 100000000 * exc >=
                            static_cast<i128>(aw) * aw * U) {
                        continue;
                    }

                    // Test 2: line through centre (count >= d other tiles)
                    int cnt2 = 0;
                    for (int s = 0; s < 20; ++s) {
                        if (s == t) continue;
                        if (x_chord[s].first <= bw.x0 && bw.x1 <= x_chord[s].second) {
                            bool closer = (side == 0) ? (tbox[s].y1 <= bw.y0 - 2080000)
                                                      : (tbox[s].y0 >= bw.y1 + 2080000);
                            if (closer) ++cnt2;
                        }
                    }
                    if (cnt2 >= d) continue;

                    // Test 3: perpendicular chain of d forced steps from wall side
                    if (aw <= 4400 &&
                        check_perp_chain_dfs(0, d, -1, t, bw, aw, side, (1u << t),
                                             bw.x0, bw.x1, aw, tbox, tamax)) {
                        continue;
                    }
                    return false;
                }
            }
        }
    }

    if (paths.size() == 2) {
        if (paths[0].axis + paths[1].axis != 1) return false;
        if (switch_pair[0] != switch_pair[1]) return false;
    }
    return true;
}

// ---------- Deterministic Sweep (37-cases / 11-cases R n) ----------

static void run_sweeps(State& st, int max_sweeps) {
    if (st.first_empty() >= 0) return;
    SourceCache sc;
    for (int s = 1; s <= max_sweeps; ++s) {
        bool changed = false;
        if (op_unit_chord(st)) changed = true;
        if (st.first_empty() >= 0) return;
        if (s % 2 == 0) {
            if (op_var_chord(st)) changed = true;
            if (st.first_empty() >= 0) return;
        }
        for (int j = 0; j < 20; ++j) {
            sc.build(st, j);
            for (int i = 0; i < 20; ++i) {
                if (!((st.near_mask[j] >> i) & 1u)) continue;
                if (contract_with_cache(st, i, sc)) changed = true;
                if (st.first_empty() >= 0) return;
            }
        }
        if (s % 3 == 1) {
            if (op_displaced(st)) changed = true;
            if (st.first_empty() >= 0) return;
        }
        if (s >= 4 && !changed) break;
    }
}

static void clip_tile_axis(State& st, int tile, int axis, i64 cut, bool upper) {
    for (auto& p : st.polys[tile]) {
        if (p.empty()) continue;
        if (axis == 0) {
            p = upper ? clip_halfplane(p, 1, 0, cut) : clip_halfplane(p, -1, 0, -cut);
        } else {
            p = upper ? clip_halfplane(p, 0, 1, cut) : clip_halfplane(p, 0, -1, -cut);
        }
    }
}

static std::vector<std::pair<int, int>> compute_ordered_gaps(
    const State& st, int axis, const std::array<int, 5>& tiles,
    std::array<i64, 5>& A, std::array<i64, 5>& B
) {
    for (int k = 0; k < 5; ++k) {
        auto [a, b] = tile_chord_interval(st, tiles[k], axis);
        A[k] = a;
        B[k] = b;
    }
    std::vector<std::pair<int, int>> pairs;
    for (int ii = 0; ii < 5; ++ii) {
        for (int jj = 0; jj < 5; ++jj) {
            if (ii == jj || A[ii] <= B[jj]) continue;
            pairs.push_back({ii, jj});
        }
    }
    return pairs;
}

static void apply_gap_pair(State& st, int axis, int ti, int tj, i64 Ai, i64 Bj) {
    const Grid& gr = *st.grid;
    for (int w = 0; w < gr.g; ++w) {
        i64 r = gr.bins[w].chord_rad;
        if (!st.polys[ti][w].empty()) {
            if (axis == 0) st.polys[ti][w] = clip_halfplane(st.polys[ti][w], 1, 0, Bj + r);
            else st.polys[ti][w] = clip_halfplane(st.polys[ti][w], 0, 1, Bj + r);
        }
        if (!st.polys[tj][w].empty()) {
            if (axis == 0) st.polys[tj][w] = clip_halfplane(st.polys[tj][w], -1, 0, -(Ai - r));
            else st.polys[tj][w] = clip_halfplane(st.polys[tj][w], 0, -1, -(Ai - r));
        }
    }
}

// ---------- v3 Certificate Checker ----------

struct V3Stats {
    bool ok = false;
    bool strict_ok = false;
    bool early_empty = false;
    bool extra_sweep = false;
    int noops = 0;
    std::string err;
};

static bool check_v3_branch(State& st, const std::vector<i64>& toks, size_t& pos,
                            bool allow_split, bool allow_independent_close, V3Stats& stats) {
    if (pos >= toks.size()) {
        stats.err = "unexpected EOF waiting for target";
        return false;
    }
    i64 target = toks[pos++];
    if (target < 0 || target > 22) {
        stats.err = "invalid target " + std::to_string(target);
        return false;
    }
    // Check if already empty (valid for gap-split children where restriction emptied target)
    int emp = st.first_empty();
    if (emp >= 0) {
        if (target >= 0 && target <= 19 && emp == target) return true;
        stats.err = "state already empty on tile " + std::to_string(emp) +
                    " vs target " + std::to_string(target);
        return false;
    }

    SourceCache sc;
    int cached_j = -1;
    while (pos < toks.size()) {
        i64 cmd = toks[pos++];
        if (cmd >= 0 && cmd < 400) {
            int j = static_cast<int>(cmd / 20);
            int i = static_cast<int>(cmd % 20);
            if (i == j) {
                stats.err = "self contraction";
                return false;
            }
            if (j != cached_j) {
                sc.build(st, j);
                cached_j = j;
            }
            bool ch = contract_with_cache(st, i, sc);
            if (!ch) ++stats.noops;
        } else if (cmd == 400) {
            cached_j = -1;
            bool ch = op_unit_chord(st);
            if (!ch) ++stats.noops;
        } else if (cmd == 401) {
            cached_j = -1;
            bool ch = op_var_chord(st);
            if (!ch) ++stats.noops;
        } else if (cmd == 404) {
            cached_j = -1;
            bool ch = op_displaced(st);
            if (!ch) ++stats.noops;
        } else if (cmd == 402) {
            if (target != 20) {
                stats.err = "cmd 402 with target != 20";
                return false;
            }
            if (pos >= toks.size()) {
                stats.err = "EOF in 402";
                return false;
            }
            i64 cnt = toks[pos++];
            if (cnt != 1 && cnt != 2) {
                stats.err = "invalid path count";
                return false;
            }
            if (pos + static_cast<size_t>(cnt) * 9 > toks.size()) {
                stats.err = "truncated 402";
                return false;
            }
            std::vector<PathRec> paths(cnt);
            for (int p = 0; p < cnt; ++p) {
                paths[p].axis = static_cast<int>(toks[pos++]);
                paths[p].M = static_cast<int>(toks[pos++]);
                paths[p].sign = static_cast<int>(toks[pos++]);
                paths[p].r = static_cast<int>(toks[pos++]);
                for (int k = 0; k < 5; ++k) paths[p].tiles[k] = static_cast<int>(toks[pos++]);
            }
            if (!verify_paths(st, paths)) {
                stats.err = "path verification failed";
                return false;
            }
            return true;
        } else if (cmd == 403) {
            if (target != 21 || !allow_split) {
                stats.err = "invalid 403";
                return false;
            }
            if (pos + 3 > toks.size()) {
                stats.err = "truncated 403";
                return false;
            }
            int tile = static_cast<int>(toks[pos++]);
            int axis = static_cast<int>(toks[pos++]);
            i64 cut = toks[pos++];
            if (tile < 0 || tile >= 20 || (axis != 0 && axis != 1)) {
                stats.err = "bad 403 params";
                return false;
            }
            State lo = st;
            clip_tile_axis(lo, tile, axis, cut, false);
            if (!check_v3_branch(lo, toks, pos, false, false, stats)) return false;
            State hi = st;
            clip_tile_axis(hi, tile, axis, cut, true);
            return check_v3_branch(hi, toks, pos, false, false, stats);
        } else if (cmd == 405) {
            if (target != 22 || !allow_split) {
                stats.err = "invalid 405";
                return false;
            }
            if (pos + 6 > toks.size()) {
                stats.err = "truncated 405";
                return false;
            }
            int axis = static_cast<int>(toks[pos++]);
            std::array<int, 5> tiles{};
            uint32_t seen = 0;
            for (int k = 0; k < 5; ++k) {
                tiles[k] = static_cast<int>(toks[pos++]);
                if (tiles[k] < 0 || tiles[k] >= 20 || ((seen >> tiles[k]) & 1u)) {
                    stats.err = "bad 405 tiles";
                    return false;
                }
                seen |= (1u << tiles[k]);
            }
            if (axis != 0 && axis != 1) {
                stats.err = "bad 405 axis";
                return false;
            }
            std::array<i64, 5> A{}, B{};
            auto pairs = compute_ordered_gaps(st, axis, tiles, A, B);
            for (auto [ii, jj] : pairs) {
                State ch = st;
                apply_gap_pair(ch, axis, tiles[ii], tiles[jj], A[ii], B[jj]);
                if (!check_v3_branch(ch, toks, pos, false, false, stats)) return false;
            }
            return true;
        } else {
            stats.err = "unknown cmd " + std::to_string(cmd);
            return false;
        }

        emp = st.first_empty();
        if (emp >= 0) {
            if (target >= 0 && target <= 19) {
                if (emp == target && pos == toks.size()) return true;
                if (allow_independent_close && allow_split) {
                    // Sound root-level deduction already emptied a tile -> assignment impossible!
                    stats.early_empty = true;
                    pos = toks.size();
                    return true;
                }
                if (emp == target) return true;
                stats.err = "wrong empty tile " + std::to_string(emp) +
                            " expected " + std::to_string(target);
                return false;
            }
            if (allow_independent_close && allow_split) {
                stats.early_empty = true;
                pos = toks.size();
                return true;
            }
            stats.err = "tile emptied before terminal " + std::to_string(target);
            return false;
        }
    }
    if (allow_independent_close && allow_split && target >= 0 && target <= 19) {
        // Run up to 3 sound deterministic sweeps to close rounding-boundary slivers
        run_sweeps(st, 3);
        if (st.first_empty() >= 0) {
            stats.extra_sweep = true;
            return true;
        }
    }
    stats.err = "EOF without closing branch (target " + std::to_string(target) + ")";
    return false;
}

static V3Stats verify_v3_line(const Assignment& asgn, const std::string& proof_line,
                              bool allow_independent_close = false) {
    V3Stats stats;
    std::istringstream iss(proof_line);
    std::vector<i64> toks;
    i64 x;
    while (iss >> x) toks.push_back(x);
    if (toks.size() < 2) {
        stats.err = "empty proof";
        return stats;
    }
    int g = static_cast<int>(toks[0]);
    if (g != 32 && g != 40 && g != 64 && g != 128 && g != 240 && g != 256) {
        stats.err = "invalid v3 grid " + std::to_string(g);
        return stats;
    }
    State st = init_state(asgn, g);
    size_t pos = 1;
    if (!check_v3_branch(st, toks, pos, true, allow_independent_close, stats)) return stats;
    if (pos != toks.size()) {
        stats.err = "trailing tokens (" + std::to_string(toks.size() - pos) + ")";
        return stats;
    }
    stats.ok = true;
    stats.strict_ok = (!stats.early_empty && !stats.extra_sweep);
    return stats;
}

// ---------- 37-cases / 11-cases Symbolic Certificate Checker ----------

struct SymStats {
    bool ok = false;
    int q_count = 0;
    std::string q_export;
    std::string err;
};

static std::string serialize_q(const State& st) {
    std::ostringstream oss;
    int g = st.grid->g;
    oss << g << " 20 " << U << "\n";
    for (int t = 0; t < 20; ++t) {
        for (int b = 0; b < g; ++b) {
            const Poly& p = st.polys[t][b];
            if (p.empty()) {
                oss << "0\n";
            } else {
                i64 x0 = BOARD, x1 = 0, y0 = BOARD, y1 = 0;
                for (const auto& v : p.v) {
                    if (v.x < x0) x0 = v.x;
                    if (v.x > x1) x1 = v.x;
                    if (v.y < y0) y0 = v.y;
                    if (v.y > y1) y1 = v.y;
                }
                oss << p.v.size() << " " << x0 << " " << -x1 << " " << y0 << " " << -y1 << "\n";
            }
        }
    }
    return oss.str();
}

static void refine_double_grid(State& st) {
    int old_g = st.grid->g;
    int new_g = 2 * old_g;
    st.grid = &GRIDS.get(new_g);
    for (int t = 0; t < 20; ++t) {
        std::vector<Poly> np(new_g);
        for (int b = 0; b < old_g; ++b) {
            np[2 * b] = st.polys[t][b];
            np[2 * b + 1] = st.polys[t][b];
        }
        st.polys[t] = std::move(np);
    }
    reapply_wall_and_marks(st);
}

static void change_grid_120_to_256(State& st) {
    const Grid& old_gr = *st.grid;
    const Grid& new_gr = GRIDS.get(256);
    auto cross_rays = [](const Ray& a, const Ray& b) -> i128 {
        return static_cast<i128>(a.x) * b.y - static_cast<i128>(a.y) * b.x;
    };
    // Precompute overlap mapping: open intervals (old_lo, old_hi) and (new_lo, new_hi)
    // overlap in positive length iff cross(old_lo, new_hi) > 0 && cross(new_lo, old_hi) > 0.
    std::vector<std::vector<int>> map_bins(256);
    for (int nb = 0; nb < 256; ++nb) {
        const Ray& n0 = new_gr.bins[nb].e0;
        const Ray& n1 = new_gr.bins[nb].e1;
        for (int ob = 0; ob < old_gr.g; ++ob) {
            const Ray& o0 = old_gr.bins[ob].e0;
            const Ray& o1 = old_gr.bins[ob].e1;
            if (cross_rays(o0, n1) > 0 && cross_rays(n0, o1) > 0) {
                map_bins[nb].push_back(ob);
            }
        }
    }
    st.grid = &new_gr;
    for (int t = 0; t < 20; ++t) {
        std::vector<Poly> np(256);
        for (int nb = 0; nb < 256; ++nb) {
            std::vector<Pt> pts;
            for (int ob : map_bins[nb]) {
                const Poly& op = st.polys[t][ob];
                pts.insert(pts.end(), op.v.begin(), op.v.end());
            }
            np[nb] = convex_hull(pts);
        }
        st.polys[t] = std::move(np);
    }
    reapply_wall_and_marks(st);
}

static bool check_sym_branch(State& st, const std::vector<std::string>& toks, size_t& pos,
                             bool allow_q, SymStats& stats) {
    auto next_i64 = [&](i64& out) -> bool {
        if (pos >= toks.size()) return false;
        try {
            size_t idx = 0;
            out = std::stoll(toks[pos], &idx);
            if (idx != toks[pos].size()) return false;
        } catch (...) {
            return false;
        }
        ++pos;
        return true;
    };

    while (pos < toks.size()) {
        const std::string& op = toks[pos++];
        if (op == "R") {
            i64 n = 0;
            if (!next_i64(n) || n < 0) {
                stats.err = "bad R";
                return false;
            }
            run_sweeps(st, static_cast<int>(n));
        } else if (op == "M") {
            i64 ti = 0, axis = 0, cut = 0, n = 0;
            if (!next_i64(ti) || !next_i64(axis) || !next_i64(cut) || !next_i64(n) ||
                ti < 0 || ti >= 20 || axis < 0 || axis > 2 || n < 0) {
                stats.err = "bad M";
                return false;
            }
            if (st.first_empty() >= 0) continue;
            State s0 = st, s1 = st;
            if (axis == 0 || axis == 1) {
                clip_tile_axis(s0, static_cast<int>(ti), static_cast<int>(axis), cut, false);
                clip_tile_axis(s1, static_cast<int>(ti), static_cast<int>(axis), cut, true);
            } else {
                int g = st.grid->g;
                if (cut < 0 || cut > g) {
                    stats.err = "bad M angle cut";
                    return false;
                }
                for (int b = static_cast<int>(cut); b < g; ++b) s0.polys[ti][b].v.clear();
                for (int b = 0; b < static_cast<int>(cut); ++b) s1.polys[ti][b].v.clear();
            }
            run_sweeps(s0, static_cast<int>(n));
            run_sweeps(s1, static_cast<int>(n));
            bool e0 = (s0.first_empty() >= 0);
            bool e1 = (s1.first_empty() >= 0);
            if (e0 && e1) {
                st.empty_tile0();
            } else if (e0) {
                st = std::move(s1);
            } else if (e1) {
                st = std::move(s0);
            } else {
                int g = st.grid->g;
                for (int t = 0; t < 20; ++t) {
                    for (int b = 0; b < g; ++b) {
                        st.polys[t][b] = hull_two(s0.polys[t][b], s1.polys[t][b]);
                    }
                }
            }
        } else if (op == "A") {
            i64 ti = 0, lo = 0, hi = 0, n = 0;
            if (!next_i64(ti) || !next_i64(lo) || !next_i64(hi) || !next_i64(n) ||
                ti < 0 || ti >= 20 || lo < 0 || hi > st.grid->g || lo >= hi || n < 0) {
                stats.err = "bad A";
                return false;
            }
            if (st.first_empty() >= 0) continue;
            State cp = st;
            for (int b = 0; b < st.grid->g; ++b) {
                if (b < lo || b >= hi) cp.polys[ti][b].v.clear();
            }
            run_sweeps(cp, static_cast<int>(n));
            if (cp.first_empty() >= 0) {
                for (int b = static_cast<int>(lo); b < static_cast<int>(hi); ++b) {
                    st.polys[ti][b].v.clear();
                }
            } else {
                for (int b = static_cast<int>(lo); b < static_cast<int>(hi); ++b) {
                    st.polys[ti][b] = std::move(cp.polys[ti][b]);
                }
            }
        } else if (op == "F") {
            int g = st.grid->g;
            if (g != 64 && g != 120 && g != 128 && g != 240 && g != 256) {
                stats.err = "invalid F from grid " + std::to_string(g);
                return false;
            }
            refine_double_grid(st);
        } else if (op == "B") {
            i64 ng = 0;
            if (!next_i64(ng) || ng != 256 || st.grid->g != 120) {
                stats.err = "bad B";
                return false;
            }
            change_grid_120_to_256(st);
        } else if (op == "T") {
            i64 ti = 0, cnt = 0;
            if (!next_i64(ti) || !next_i64(cnt) || ti < 0 || ti >= 20 || cnt < 2) {
                stats.err = "bad T";
                return false;
            }
            int g = st.grid->g;
            std::vector<int> cuts;
            cuts.push_back(0);
            for (int k = 0; k < cnt - 1; ++k) {
                i64 c = 0;
                if (!next_i64(c) || c <= cuts.back() || c >= g) {
                    stats.err = "bad T cut";
                    return false;
                }
                cuts.push_back(static_cast<int>(c));
            }
            cuts.push_back(g);
            if (st.first_empty() >= 0) {
                stats.err = "T on empty state";
                return false;
            }
            for (int k = 0; k < cnt; ++k) {
                State ch = st;
                for (int b = 0; b < g; ++b) {
                    if (b < cuts[k] || b >= cuts[k + 1]) ch.polys[ti][b].v.clear();
                }
                if (!check_sym_branch(ch, toks, pos, allow_q, stats)) return false;
            }
            return true;
        } else if (op == "S") {
            i64 ti = 0, axis = 0, cut = 0;
            if (!next_i64(ti) || !next_i64(axis) || !next_i64(cut) ||
                ti < 0 || ti >= 20 || (axis != 0 && axis != 1)) {
                stats.err = "bad S";
                return false;
            }
            if (st.first_empty() >= 0) {
                stats.err = "S on empty state";
                return false;
            }
            State lo = st;
            clip_tile_axis(lo, static_cast<int>(ti), static_cast<int>(axis), cut, false);
            if (!check_sym_branch(lo, toks, pos, allow_q, stats)) return false;
            State hi = st;
            clip_tile_axis(hi, static_cast<int>(ti), static_cast<int>(axis), cut, true);
            return check_sym_branch(hi, toks, pos, allow_q, stats);
        } else if (op == "G") {
            i64 axis = 0;
            if (!next_i64(axis) || (axis != 0 && axis != 1)) {
                stats.err = "bad G axis";
                return false;
            }
            std::array<int, 5> tiles{};
            uint32_t seen = 0;
            for (int k = 0; k < 5; ++k) {
                i64 tv = 0;
                if (!next_i64(tv) || tv < 0 || tv >= 20 || ((seen >> tv) & 1u)) {
                    stats.err = "bad G tiles";
                    return false;
                }
                tiles[k] = static_cast<int>(tv);
                seen |= (1u << tv);
            }
            if (st.first_empty() >= 0) {
                stats.err = "G on empty state";
                return false;
            }
            std::array<i64, 5> A{}, B{};
            auto pairs = compute_ordered_gaps(st, static_cast<int>(axis), tiles, A, B);
            for (auto [ii, jj] : pairs) {
                State ch = st;
                apply_gap_pair(ch, static_cast<int>(axis), tiles[ii], tiles[jj], A[ii], B[jj]);
                if (!check_sym_branch(ch, toks, pos, allow_q, stats)) return false;
            }
            return true;
        } else if (op == "P") {
            i64 cnt = 0;
            if (!next_i64(cnt) || (cnt != 1 && cnt != 2)) {
                stats.err = "bad P count";
                return false;
            }
            std::vector<PathRec> paths(cnt);
            for (int p = 0; p < cnt; ++p) {
                i64 a, m, s, r;
                if (!next_i64(a) || !next_i64(m) || !next_i64(s) || !next_i64(r)) {
                    stats.err = "truncated P";
                    return false;
                }
                paths[p].axis = static_cast<int>(a);
                paths[p].M = static_cast<int>(m);
                paths[p].sign = static_cast<int>(s);
                paths[p].r = static_cast<int>(r);
                for (int k = 0; k < 5; ++k) {
                    i64 tv;
                    if (!next_i64(tv)) {
                        stats.err = "truncated P tiles";
                        return false;
                    }
                    paths[p].tiles[k] = static_cast<int>(tv);
                }
            }
            if (!verify_paths(st, paths)) {
                stats.err = "P path verification failed";
                return false;
            }
            return true;
        } else if (op == "E") {
            if (st.first_empty() < 0) {
                stats.err = "E without empty tile";
                return false;
            }
            return true;
        } else if (op == "Q") {
            if (!allow_q) {
                stats.err = "Q not allowed";
                return false;
            }
            if (st.first_empty() >= 0) {
                stats.err = "Q on empty state";
                return false;
            }
            stats.q_count += 1;
            stats.q_export = serialize_q(st);
            return true;
        } else {
            stats.err = "unknown op " + op;
            return false;
        }
    }
    stats.err = "EOF without terminal";
    return false;
}

static SymStats verify_sym_line(const Assignment& asgn, const std::string& proof_line, bool allow_q) {
    SymStats stats;
    std::istringstream iss(proof_line);
    std::vector<std::string> toks;
    std::string tok;
    while (iss >> tok) toks.push_back(tok);
    if (toks.size() < 2) {
        stats.err = "empty proof";
        return stats;
    }
    int g = std::stoi(toks[0]);
    if (g != 64 && g != 120 && g != 128 && g != 240 && g != 256) {
        stats.err = "invalid init grid " + std::to_string(g);
        return stats;
    }
    State st = init_state(asgn, g);
    size_t pos = 1;
    if (!check_sym_branch(st, toks, pos, allow_q, stats)) return stats;
    if (pos != toks.size()) {
        stats.err = "trailing tokens (" + std::to_string(toks.size() - pos) + ")";
        return stats;
    }
    stats.ok = true;
    return stats;
}

// ---------- CLI Driver ----------

static std::vector<std::string> read_lines(const std::string& path) {
    std::ifstream f(path);
    std::vector<std::string> lines;
    std::string s;
    while (std::getline(f, s)) {
        if (!s.empty() && s.back() == '\r') s.pop_back();
        lines.push_back(std::move(s));
    }
    return lines;
}

static std::unordered_map<int, int> read_case_row_map(const std::string& csv_path) {
    std::unordered_map<int, int> m;  // local 1-based line -> original row number
    auto lines = read_lines(csv_path);
    for (size_t i = 1; i < lines.size(); ++i) {
        if (lines[i].empty()) continue;
        std::istringstream iss(lines[i]);
        std::string c1, c2;
        if (std::getline(iss, c1, ',') && std::getline(iss, c2, ',')) {
            m[std::stoi(c1)] = std::stoi(c2);
        }
    }
    return m;
}

static std::unordered_set<int> read_row_filter(const std::string& path) {
    std::unordered_set<int> s;
    auto lines = read_lines(path);
    for (const auto& line : lines) {
        if (line.empty()) continue;
        // Support plain integer per line or CSV starting with integer
        size_t p = line.find(',');
        std::string first = (p == std::string::npos) ? line : line.substr(0, p);
        try {
            size_t idx = 0;
            int v = std::stoi(first, &idx);
            if (idx == first.size()) s.insert(v);
        } catch (...) {
        }
    }
    return s;
}

int main(int argc, char** argv) {
    auto t0 = std::chrono::steady_clock::now();
    std::string mode;  // "v3", "37", "11", "controls"
    std::string review_dir;
    std::string row_filter_path;
    std::string export_q_dir;
    std::string out_json;
    int threads = 8;
    int limit = -1;
    bool allow_indep = false;
    std::vector<int> explicit_rows;

    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--mode" && i + 1 < argc) mode = argv[++i];
        else if (a == "--review-dir" && i + 1 < argc) review_dir = argv[++i];
        else if (a == "--filter-rows" && i + 1 < argc) row_filter_path = argv[++i];
        else if (a == "--export-q-dir" && i + 1 < argc) export_q_dir = argv[++i];
        else if (a == "--out" && i + 1 < argc) out_json = argv[++i];
        else if (a == "--threads" && i + 1 < argc) threads = std::stoi(argv[++i]);
        else if (a == "--limit" && i + 1 < argc) limit = std::stoi(argv[++i]);
        else if (a == "--allow-independent-close") allow_indep = true;
        else if (a == "--row" && i + 1 < argc) explicit_rows.push_back(std::stoi(argv[++i]));
    }

    if (mode == "controls") {
        // 10 deliberate tamper / negative controls across v3, 37-cases, and 11-cases.
        auto v3_a = read_lines(review_dir + "/v3/assignments.txt");
        auto v3_p = read_lines(review_dir + "/v3/proofs.txt");
        auto c37_a = read_lines(review_dir + "/37-cases/assignments.txt");
        auto c37_p = read_lines(review_dir + "/37-cases/proofs.txt");
        auto c11_a = read_lines(review_dir + "/11-cases/assignments.txt");
        auto c11_p = read_lines(review_dir + "/11-cases/proofs.txt");

        struct CtrlRes {
            std::string id;
            std::string desc;
            bool refused;
            std::string err;
        };
        std::vector<CtrlRes> results;

        // C1: v3 row 1 truncated (remove last command)
        {
            Assignment asgn;
            parse_assignment_line(v3_a[0], 1, asgn);
            std::string p = v3_p[0];
            auto sp = p.rfind(' ');
            std::string bad = p.substr(0, sp);
            auto r = verify_v3_line(asgn, bad);
            results.push_back({"C1", "v3 row 1 truncated last command", !r.ok, r.err});
        }
        // C2: v3 row 1 wrong target tile
        {
            Assignment asgn;
            parse_assignment_line(v3_a[0], 1, asgn);
            std::istringstream iss(v3_p[0]);
            std::vector<i64> t;
            i64 v;
            while (iss >> v) t.push_back(v);
            t[1] = (t[1] + 1) % 20;
            std::ostringstream oss;
            for (size_t k = 0; k < t.size(); ++k) oss << (k ? " " : "") << t[k];
            auto r = verify_v3_line(asgn, oss.str());
            results.push_back({"C2", "v3 row 1 wrong target tile", !r.ok, r.err});
        }
        // C3: v3 row 1 trailing garbage token
        {
            Assignment asgn;
            parse_assignment_line(v3_a[0], 1, asgn);
            auto r = verify_v3_line(asgn, v3_p[0] + " 400");
            results.push_back({"C3", "v3 row 1 trailing token", !r.ok, r.err});
        }
        // C4: v3 row 5063 (coordinate split + paths) missing upper child
        {
            Assignment asgn;
            parse_assignment_line(v3_a[5062], 5063, asgn);
            std::string p = v3_p[5062];
            auto pos402 = p.find(" 402 ");
            std::string bad = p.substr(0, pos402);
            auto r = verify_v3_line(asgn, bad);
            results.push_back({"C4", "v3 row 5063 missing split child", !r.ok, r.err});
        }
        // C5: v3 row 5063 corrupted path tile index
        {
            Assignment asgn;
            parse_assignment_line(v3_a[5062], 5063, asgn);
            std::istringstream iss(v3_p[5062]);
            std::vector<i64> t;
            i64 v;
            while (iss >> v) t.push_back(v);
            t.back() = (t.back() + 1) % 20;
            std::ostringstream oss;
            for (size_t k = 0; k < t.size(); ++k) oss << (k ? " " : "") << t[k];
            auto r = verify_v3_line(asgn, oss.str());
            results.push_back({"C5", "v3 row 5063 corrupted path tile", !r.ok, r.err});
        }
        // C6: v3 row 5782 (gap split 405) dropped gap children
        {
            Assignment asgn;
            parse_assignment_line(v3_a[5781], 5782, asgn);
            std::string p = v3_p[5781];
            auto pos405 = p.find(" 405 ");
            std::istringstream iss(p.substr(pos405));
            std::string tok;
            std::ostringstream oss;
            oss << p.substr(0, pos405);
            for (int k = 0; k < 7 && (iss >> tok); ++k) oss << " " << tok;
            auto r = verify_v3_line(asgn, oss.str());
            results.push_back({"C6", "v3 row 5782 gap split missing children", !r.ok, r.err});
        }
        // C7: 37-cases line 3 (row 3102) claiming E prematurely (no sweeps)
        {
            Assignment asgn;
            parse_assignment_line(c37_a[2], 3102, asgn);
            auto r = verify_sym_line(asgn, "64 E", false);
            results.push_back({"C7", "37-cases row 3102 premature E", !r.ok, r.err});
        }
        // C8: 37-cases line 4 (row 3324) tampered path switch tile
        {
            Assignment asgn;
            parse_assignment_line(c37_a[3], 3324, asgn);
            std::istringstream iss(c37_p[3]);
            std::vector<std::string> t;
            std::string s;
            while (iss >> s) t.push_back(s);
            t.back() = "19";  // replace final tile with unrelated tile
            std::ostringstream oss;
            for (size_t k = 0; k < t.size(); ++k) oss << (k ? " " : "") << t[k];
            auto r = verify_sym_line(asgn, oss.str(), false);
            results.push_back({"C8", "37-cases row 3324 tampered path tile", !r.ok, r.err});
        }
        // C9: 11-cases line 10 (row 6723) Q disallowed when allow_q=false
        {
            Assignment asgn;
            parse_assignment_line(c11_a[6], 6420, asgn);  // grid row 6420 ends in Q
            auto r = verify_sym_line(asgn, "120 R 1 Q", false);
            results.push_back({"C9", "11-cases Q rejected when disallowed", !r.ok, r.err});
        }
        // C10: 11-cases invalid non-increasing T partition
        {
            Assignment asgn;
            parse_assignment_line(c11_a[3], 3385, asgn);
            auto r = verify_sym_line(asgn, "120 T 0 3 60 60 E E E", false);
            results.push_back({"C10", "11-cases non-increasing T partition", !r.ok, r.err});
        }

        int refused = 0;
        for (const auto& c : results) {
            if (c.refused) ++refused;
            std::cout << c.id << " refused=" << c.refused << " (" << c.desc << "): " << c.err << "\n";
        }
        std::cout << "CONTROLS refused=" << refused << "/" << results.size() << "\n";
        if (!out_json.empty()) {
            std::ofstream o(out_json);
            o << "{\n  \"refused\": " << refused << ",\n  \"total\": " << results.size()
              << ",\n  \"controls\": [\n";
            for (size_t i = 0; i < results.size(); ++i) {
                o << "    {\"id\": \"" << results[i].id << "\", \"desc\": \"" << results[i].desc
                  << "\", \"refused\": " << (results[i].refused ? "true" : "false")
                  << ", \"error\": \"" << results[i].err << "\"}"
                  << (i + 1 < results.size() ? "," : "") << "\n";
            }
            o << "  ]\n}\n";
        }
        return (refused == static_cast<int>(results.size())) ? 0 : 1;
    }

    std::string sub = (mode == "v3") ? "v3" : (mode == "37" ? "37-cases" : "11-cases");
    auto alines = read_lines(review_dir + "/" + sub + "/assignments.txt");
    auto plines = read_lines(review_dir + "/" + sub + "/proofs.txt");
    if (alines.size() != plines.size()) {
        std::cerr << "ERROR: line count mismatch\n";
        return 2;
    }

    std::unordered_map<int, int> local_to_orig;
    if (mode == "37" || mode == "11") {
        local_to_orig = read_case_row_map(review_dir + "/" + sub + "/cases.csv");
    }
    std::unordered_set<int> filter;
    bool use_filter = false;
    if (!row_filter_path.empty()) {
        filter = read_row_filter(row_filter_path);
        use_filter = true;
    }
    if (!explicit_rows.empty()) {
        for (int r : explicit_rows) filter.insert(r);
        use_filter = true;
    }

    struct WorkItem {
        int local_line;  // 1-based
        int orig_row;    // 1-based in 8400 list
        Assignment asgn;
        std::string proof;
    };
    std::vector<WorkItem> items;
    for (size_t i = 0; i < alines.size(); ++i) {
        if (plines[i] == "-" || plines[i].empty()) continue;
        int local = static_cast<int>(i) + 1;
        int orig = (mode == "v3") ? local : local_to_orig[local];
        if (use_filter && !filter.count(orig)) continue;
        WorkItem wi;
        wi.local_line = local;
        wi.orig_row = orig;
        if (!parse_assignment_line(alines[i], orig, wi.asgn)) {
            std::cerr << "ERROR: failed to parse assignment line " << local << "\n";
            return 2;
        }
        wi.proof = plines[i];
        items.push_back(std::move(wi));
        if (limit > 0 && static_cast<int>(items.size()) >= limit) break;
    }

    std::atomic<size_t> next_idx{0};
    std::atomic<int> passed{0};
    std::atomic<int> strict_passed{0};
    std::atomic<int> early_empty_cnt{0};
    std::atomic<int> extra_sweep_cnt{0};
    std::atomic<int> failed{0};
    std::atomic<int> total_noops{0};
    std::atomic<int> noop_rows{0};
    std::mutex out_mu;
    std::vector<std::string> failures;
    std::vector<int> q_rows;

    auto worker = [&]() {
        while (true) {
            size_t idx = next_idx.fetch_add(1);
            if (idx >= items.size()) break;
            const auto& wi = items[idx];
            if (mode == "v3") {
                auto st = verify_v3_line(wi.asgn, wi.proof, allow_indep);
                if (st.ok) {
                    passed.fetch_add(1);
                    if (st.strict_ok) strict_passed.fetch_add(1);
                    if (st.early_empty) early_empty_cnt.fetch_add(1);
                    if (st.extra_sweep) extra_sweep_cnt.fetch_add(1);
                    if (st.noops > 0) {
                        total_noops.fetch_add(st.noops);
                        noop_rows.fetch_add(1);
                    }
                } else {
                    failed.fetch_add(1);
                    std::lock_guard<std::mutex> lk(out_mu);
                    failures.push_back("row " + std::to_string(wi.orig_row) + ": " + st.err);
                }
            } else {
                bool allow_q = (mode == "11");
                auto st = verify_sym_line(wi.asgn, wi.proof, allow_q);
                if (st.ok) {
                    if (allow_q && st.q_count > 1) {
                        failed.fetch_add(1);
                        std::lock_guard<std::mutex> lk(out_mu);
                        failures.push_back("row " + std::to_string(wi.orig_row) + ": >1 Q leaves");
                        continue;
                    }
                    passed.fetch_add(1);
                    if (st.q_count == 1) {
                        std::lock_guard<std::mutex> lk(out_mu);
                        q_rows.push_back(wi.orig_row);
                        if (!export_q_dir.empty()) {
                            std::ofstream qf(export_q_dir + "/" + std::to_string(wi.orig_row) + ".txt");
                            qf << st.q_export;
                        }
                    }
                    if (mode == "11") {
                        std::lock_guard<std::mutex> lk(out_mu);
                        std::cout << "  PASS 11-cases row " << wi.orig_row
                                  << (st.q_count ? " (Q exported)" : " (closed)") << std::endl;
                    }
                } else {
                    failed.fetch_add(1);
                    std::lock_guard<std::mutex> lk(out_mu);
                    failures.push_back("row " + std::to_string(wi.orig_row) + ": " + st.err);
                }
            }
        }
    };

    int nt = std::max(1, std::min(threads, static_cast<int>(items.size())));
    std::vector<std::thread> pool;
    for (int t = 0; t < nt; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();

    auto t1 = std::chrono::steady_clock::now();
    double elapsed = std::chrono::duration<double>(t1 - t0).count();
    std::sort(q_rows.begin(), q_rows.end());

    std::cout << "MODE=" << mode << " checked=" << items.size()
              << " passed=" << passed.load()
              << " strict=" << strict_passed.load()
              << " early_empty=" << early_empty_cnt.load()
              << " extra_sweep=" << extra_sweep_cnt.load()
              << " failed=" << failed.load()
              << " noop_rows=" << noop_rows.load() << " total_noops=" << total_noops.load()
              << " elapsed=" << std::fixed << std::setprecision(3) << elapsed << "s\n";
    for (const auto& f : failures) std::cout << "  FAIL " << f << "\n";

    if (!out_json.empty()) {
        std::ofstream o(out_json);
        o << "{\n"
          << "  \"mode\": \"" << mode << "\",\n"
          << "  \"checked\": " << items.size() << ",\n"
          << "  \"passed\": " << passed.load() << ",\n"
          << "  \"strict_passed\": " << strict_passed.load() << ",\n"
          << "  \"early_empty\": " << early_empty_cnt.load() << ",\n"
          << "  \"extra_sweep\": " << extra_sweep_cnt.load() << ",\n"
          << "  \"failed\": " << failed.load() << ",\n"
          << "  \"noop_rows\": " << noop_rows.load() << ",\n"
          << "  \"total_noops\": " << total_noops.load() << ",\n"
          << "  \"q_exported_rows\": [";
        for (size_t i = 0; i < q_rows.size(); ++i) {
            o << (i ? ", " : "") << q_rows[i];
        }
        o << "],\n"
          << "  \"elapsed_sec\": " << std::fixed << std::setprecision(3) << elapsed << "\n"
          << "}\n";
    }
    return failed.load() == 0 ? 0 : 1;
}
