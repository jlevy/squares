// Clean-room exact integer moving-frame polynomial cover verifier for #1227 (W3 / W1b).
// Proves every closed unit square in [0, 5]^2 with positive wall clearance contains at least
// one mark across all orientations theta in [0, pi/2] (t = tan(theta/2) in [0, 1]).
// Uses signed __int128 exact polynomial arithmetic; zero floating point.

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

using i128 = __int128_t;
using i64 = int64_t;

static constexpr i64 U = 1000000;      // 1 board unit = 10^6 micro-units
static constexpr i64 H = U / 2;        // 500,000
static constexpr i64 BOARD = 5 * U;    // 5,000,000

struct Poly2 {
    i128 c[3]{0, 0, 0};
};

struct Poly4 {
    i128 c[5]{0, 0, 0, 0, 0};
};

static inline Poly2 operator+(const Poly2& a, const Poly2& b) {
    return {{a.c[0] + b.c[0], a.c[1] + b.c[1], a.c[2] + b.c[2]}};
}
static inline Poly2 operator-(const Poly2& a, const Poly2& b) {
    return {{a.c[0] - b.c[0], a.c[1] - b.c[1], a.c[2] - b.c[2]}};
}
static inline Poly2 scale(const Poly2& a, i128 s) {
    return {{a.c[0] * s, a.c[1] * s, a.c[2] * s}};
}
static inline Poly4 mul(const Poly2& a, const Poly2& b) {
    Poly4 r;
    for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) {
            r.c[i + j] += a.c[i] * b.c[j];
        }
    }
    return r;
}
static inline Poly4 operator+(const Poly4& a, const Poly4& b) {
    Poly4 r;
    for (int i = 0; i < 5; ++i) r.c[i] = a.c[i] + b.c[i];
    return r;
}
static inline Poly4 operator-(const Poly4& a, const Poly4& b) {
    Poly4 r;
    for (int i = 0; i < 5; ++i) r.c[i] = a.c[i] - b.c[i];
    return r;
}
static inline Poly4 scale(const Poly4& a, i128 s) {
    Poly4 r;
    for (int i = 0; i < 5; ++i) r.c[i] = a.c[i] * s;
    return r;
}

// Certified P(w) <= Q(w) for all w >= 0 (and at w -> +inf by continuity).
static inline bool le2(const Poly2& p, const Poly2& q) {
    return p.c[0] <= q.c[0] && p.c[1] <= q.c[1] && p.c[2] <= q.c[2];
}
static inline bool le4(const Poly4& p, const Poly4& q) {
    for (int i = 0; i < 5; ++i) {
        if (p.c[i] > q.c[i]) return false;
    }
    return true;
}

struct Cell {
    Poly2 l, r, g, h;
};

struct Point {
    i64 x, y;
};

struct CoverResult {
    bool covered = false;
    int intervals = 0;
    int max_depth = 0;
};

// Prove coverage on t in [a/d, b/d] using moving-frame polynomial subtraction.
static bool check_interval(
    const std::vector<Point>& marks,
    i64 tile_half,
    i64 board_side,
    i64 a,
    i64 b,
    i64 d,
    int depth,
    int max_depth_limit,
    int max_cells,
    CoverResult& stats
) {
    // t = (a + b*w) / (d + d*w), w >= 0
    // C = d^2(1+w)^2 - (a+bw)^2
    // S = 2 d (1+w)(a+bw)
    // D = d^2(1+w)^2 + (a+bw)^2
    i128 d2 = static_cast<i128>(d) * d;
    i128 aa = static_cast<i128>(a) * a;
    i128 ab = static_cast<i128>(a) * b;
    i128 bb = static_cast<i128>(b) * b;

    Poly2 C{{d2 - aa, 2 * (d2 - ab), d2 - bb}};
    Poly2 S{{2 * static_cast<i128>(d) * a, 2 * static_cast<i128>(d) * (a + b),
             2 * static_cast<i128>(d) * b}};
    Poly2 D{{d2 + aa, 2 * (d2 + ab), d2 + bb}};
    Poly2 CS = C + S;
    Poly2 HD = scale(D, tile_half);

    // Precompute board bounds (numerators over D^2)
    Poly4 DD = mul(D, D);
    Poly4 CSD = mul(CS, D);
    Poly4 CS2 = mul(CS, CS);
    Poly4 x_lo = scale(CSD, tile_half);
    Poly4 x_hi = scale(DD, board_side) - x_lo;
    Poly4 u_lo = scale(CS2, tile_half);
    Poly4 u_hi = scale(CSD, board_side) - u_lo;
    Poly4 v_lo = u_lo - scale(mul(D, S), board_side);
    Poly4 v_hi = scale(mul(D, C), board_side) - u_lo;

    auto discardable = [&](const Cell& c) -> bool {
        if (le2(c.r, c.l) || le2(c.h, c.g)) return true;
        // u, v separation from board box
        if (le4(mul(D, c.r), u_lo) || le4(u_hi, mul(D, c.l))) return true;
        if (le4(mul(D, c.h), v_lo) || le4(v_hi, mul(D, c.g))) return true;
        // x, y separation from board box: x = (Cu - Sv)/D, y = (Su + Cv)/D
        Poly4 x_max = mul(C, c.r) - mul(S, c.g);
        if (le4(x_max, x_lo)) return true;
        Poly4 x_min = mul(C, c.l) - mul(S, c.h);
        if (le4(x_hi, x_min)) return true;
        Poly4 y_max = mul(S, c.r) + mul(C, c.h);
        if (le4(y_max, x_lo)) return true;
        Poly4 y_min = mul(S, c.l) + mul(C, c.g);
        if (le4(x_hi, y_min)) return true;
        return false;
    };

    i128 init_bound = 2 * static_cast<i128>(board_side);
    Poly2 posB = scale(D, init_bound);
    Poly2 negB = scale(D, -init_bound);
    std::vector<Cell> cells;
    cells.push_back({negB, posB, negB, posB});

    bool overflowed = false;
    for (const auto& m : marks) {
        Poly2 um = scale(C, m.x) + scale(S, m.y);
        Poly2 vm = scale(C, m.y) - scale(S, m.x);
        Poly2 L = um - HD;
        Poly2 R = um + HD;
        Poly2 B = vm - HD;
        Poly2 T = vm + HD;

        std::vector<Cell> next;
        next.reserve(cells.size() * 2);
        for (const auto& c : cells) {
            if (le2(c.r, L) || le2(R, c.l) || le2(c.h, B) || le2(T, c.g)) {
                next.push_back(c);
                continue;
            }
            // Left piece: [c.l, L] x [c.g, c.h]
            {
                Cell p{c.l, L, c.g, c.h};
                if (!discardable(p)) next.push_back(p);
            }
            // Right piece: [R, c.r] x [c.g, c.h]
            {
                Cell p{R, c.r, c.g, c.h};
                if (!discardable(p)) next.push_back(p);
            }
            // Middle strip [ml, mr] strictly encloses [c.l, c.r] cap [L, R]
            Poly2 ml = le2(c.l, L) ? L : c.l;
            Poly2 mr = le2(R, c.r) ? R : c.r;
            // Bottom piece: [ml, mr] x [c.g, B]
            {
                Cell p{ml, mr, c.g, B};
                if (!discardable(p)) next.push_back(p);
            }
            // Top piece: [ml, mr] x [T, c.h]
            {
                Cell p{ml, mr, T, c.h};
                if (!discardable(p)) next.push_back(p);
            }
            if (static_cast<int>(next.size()) > max_cells) {
                overflowed = true;
                break;
            }
        }
        if (overflowed) break;
        cells.swap(next);
        if (cells.empty()) break;
    }

    if (!overflowed && cells.empty()) {
        stats.intervals += 1;
        stats.max_depth = std::max(stats.max_depth, depth);
        return true;
    }
    if (depth >= max_depth_limit) {
        return false;
    }
    i64 mid_a = 2 * a;
    i64 mid_b = 2 * b;
    i64 mid_m = a + b;
    i64 mid_d = 2 * d;
    return check_interval(marks, tile_half, board_side, mid_a, mid_m, mid_d, depth + 1,
                          max_depth_limit, max_cells, stats) &&
           check_interval(marks, tile_half, board_side, mid_m, mid_b, mid_d, depth + 1,
                          max_depth_limit, max_cells, stats);
}

static CoverResult prove_cover(
    const std::vector<Point>& marks,
    i64 tile_half = H,
    i64 board_side = BOARD,
    int max_depth = 12,
    int max_cells = 400
) {
    CoverResult res;
    res.covered = check_interval(marks, tile_half, board_side, 0, 1, 1, 0,
                                 max_depth, max_cells, res);
    return res;
}

static std::vector<Point> base_red_marks() {
    std::vector<Point> pts;
    const i64 ys[5] = {900000, 1700000, 2500000, 3300000, 4100000};
    for (int row = 0; row < 5; ++row) {
        if (row % 2 == 0) {
            for (int k = 1; k <= 4; ++k) pts.push_back({k * U, ys[row]});
        } else {
            for (int k = 0; k < 5; ++k) pts.push_back({500000 + k * U, ys[row]});
        }
    }
    std::sort(pts.begin(), pts.end(), [](const Point& a, const Point& b) {
        return a.x != b.x ? a.x < b.x : a.y < b.y;
    });
    return pts;
}

static std::vector<Point> quarter_turn(const std::vector<Point>& pts) {
    std::vector<Point> out;
    out.reserve(pts.size());
    for (const auto& p : pts) out.push_back({BOARD - p.y, p.x});
    return out;
}

struct Displacement {
    int idx;
    Point pt;
};

static std::vector<Displacement> w1_displacements() {
    // 7 moves of mark 0 (500000, 1700000), mirrored to marks 1, 20, 21.
    const std::array<Point, 7> m0 = {{
        {1000000, 1700000},
        {950000, 1650000},
        {950000, 1750000},
        {900000, 1600000},
        {900000, 1800000},
        {621500, 1578500},
        {621500, 1821500},
    }};
    std::vector<Displacement> out;
    for (const auto& p : m0) out.push_back({0, p});
    for (const auto& p : m0) out.push_back({1, {p.x, BOARD - p.y}});
    for (const auto& p : m0) out.push_back({20, {BOARD - p.x, p.y}});
    for (const auto& p : m0) out.push_back({21, {BOARD - p.x, BOARD - p.y}});
    return out;
}

int main(int argc, char** argv) {
    auto t0 = std::chrono::steady_clock::now();
    std::string data_dir;
    std::string out_json;
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--data-dir" && i + 1 < argc) data_dir = argv[++i];
        else if (arg == "--out" && i + 1 < argc) out_json = argv[++i];
    }

    auto red = base_red_marks();
    auto blue = quarter_turn(red);

    // 1. Base cover (red and directly blue as cross-check)
    auto base_red = prove_cover(red);
    auto base_blue = prove_cover(blue);
    std::cout << "BASE red=" << base_red.covered << " intervals=" << base_red.intervals
              << " depth=" << base_red.max_depth << "\n";
    std::cout << "BASE blue=" << base_blue.covered << " intervals=" << base_blue.intervals
              << " depth=" << base_blue.max_depth << "\n";

    // 2. All 28 W1 displaced covers (red + direct blue cross-check)
    auto disps = w1_displacements();
    int disp_pass = 0;
    int disp_blue_pass = 0;
    int disp_max_depth = 0;
    for (const auto& d : disps) {
        auto pts = red;
        pts[d.idx] = d.pt;
        auto r = prove_cover(pts);
        if (r.covered) ++disp_pass;
        disp_max_depth = std::max(disp_max_depth, r.max_depth);
        auto rb = prove_cover(quarter_turn(pts));
        if (rb.covered) ++disp_blue_pass;
    }
    std::cout << "DISPLACED_28 red=" << disp_pass << "/" << disps.size()
              << " blue=" << disp_blue_pass << "/" << disps.size()
              << " max_depth=" << disp_max_depth << "\n";

    // 3. Negative controls: 22 single-mark deletions, shrunk tile (999/1000), enlarged board (5001/1000)
    int del_refused = 0;
    for (int i = 0; i < 22; ++i) {
        std::vector<Point> pts;
        for (int j = 0; j < 22; ++j) if (j != i) pts.push_back(red[j]);
        auto r = prove_cover(pts, H, BOARD, 10, 400);
        if (!r.covered) ++del_refused;
    }
    auto nc_shrunk = prove_cover(red, 499500, BOARD, 10, 400);
    auto nc_board = prove_cover(red, H, 5001000, 10, 400);
    auto nc_moved = [&]() {
        auto pts = red;
        // Move mark (2.0, 0.9) to (2.2, 0.9)
        for (auto& p : pts) if (p.x == 2000000 && p.y == 900000) p.x = 2200000;
        return prove_cover(pts, H, BOARD, 10, 400);
    }();
    std::cout << "CONTROLS deletions_refused=" << del_refused << "/22"
              << " shrunk_refused=" << (!nc_shrunk.covered)
              << " enlarged_board_refused=" << (!nc_board.covered)
              << " bad_move_refused=" << (!nc_moved.covered) << "\n";

    // 4. Optional W3 full auxiliary covers (141 sets from s20_proof/data/)
    int aux_total = 0;
    int aux_pass = 0;
    int aux_blue_pass = 0;
    int aux_max_depth = 0;
    if (!data_dir.empty()) {
        // moves.txt: base + 68 single-mark moves
        {
            std::ifstream f(data_dir + "/moves.txt");
            if (!f) {
                std::cerr << "ERROR: cannot open " << data_dir << "/moves.txt\n";
                return 2;
            }
            int n_base = 0;
            i64 side = 0;
            f >> n_base >> side;
            std::vector<Point> base_pts(n_base);
            std::vector<std::vector<Point>> moves(n_base);
            for (int i = 0; i < n_base; ++i) {
                int cnt = 0;
                f >> base_pts[i].x >> base_pts[i].y >> cnt;
                for (int j = 0; j < cnt; ++j) {
                    Point mp;
                    f >> mp.x >> mp.y;
                    moves[i].push_back(mp);
                }
            }
            // Base set itself (1) + all moves (68) = 69 sets
            auto check_aux = [&](const std::vector<Point>& pts) {
                ++aux_total;
                auto r = prove_cover(pts, H, side, 14, 2000);
                if (r.covered) ++aux_pass;
                aux_max_depth = std::max(aux_max_depth, r.max_depth);
                auto rb = prove_cover(quarter_turn(pts), H, side, 14, 2000);
                if (rb.covered) ++aux_blue_pass;
            };
            check_aux(base_pts);
            for (int i = 0; i < n_base; ++i) {
                for (const auto& mp : moves[i]) {
                    auto pts = base_pts;
                    pts[i] = mp;
                    check_aux(pts);
                }
            }
        }
        // racks6, racks14, racks50, racks500 (72 sets)
        for (const char* name : {"racks6.txt", "racks14.txt", "racks50.txt", "racks500.txt"}) {
            std::ifstream f(data_dir + "/" + name);
            if (!f) {
                std::cerr << "ERROR: cannot open " << data_dir << "/" << name << "\n";
                return 2;
            }
            i64 side = 0;
            int n_sets = 0;
            f >> side >> n_sets;
            for (int s = 0; s < n_sets; ++s) {
                int k = 0;
                f >> k;
                std::vector<Point> pts(k);
                for (int i = 0; i < k; ++i) f >> pts[i].x >> pts[i].y;
                ++aux_total;
                auto r = prove_cover(pts, H, side, 14, 2000);
                if (r.covered) ++aux_pass;
                aux_max_depth = std::max(aux_max_depth, r.max_depth);
                auto rb = prove_cover(quarter_turn(pts), H, side, 14, 2000);
                if (rb.covered) ++aux_blue_pass;
            }
        }
        std::cout << "AUXILIARY_141 red=" << aux_pass << "/" << aux_total
                  << " blue=" << aux_blue_pass << "/" << aux_total
                  << " max_depth=" << aux_max_depth << "\n";
    }

    auto t1 = std::chrono::steady_clock::now();
    double elapsed = std::chrono::duration<double>(t1 - t0).count();
    std::cout << "ELAPSED " << std::fixed << std::setprecision(3) << elapsed << " s\n";

    bool all_ok = base_red.covered && base_blue.covered &&
                  disp_pass == static_cast<int>(disps.size()) &&
                  disp_blue_pass == static_cast<int>(disps.size()) &&
                  del_refused == 22 && !nc_shrunk.covered && !nc_board.covered &&
                  !nc_moved.covered &&
                  aux_pass == aux_total && aux_blue_pass == aux_total;

    if (!out_json.empty()) {
        std::ofstream o(out_json);
        o << "{\n"
          << "  \"all_ok\": " << (all_ok ? "true" : "false") << ",\n"
          << "  \"base_red\": {\"covered\": " << (base_red.covered ? "true" : "false")
          << ", \"intervals\": " << base_red.intervals
          << ", \"max_depth\": " << base_red.max_depth << "},\n"
          << "  \"base_blue\": {\"covered\": " << (base_blue.covered ? "true" : "false")
          << ", \"intervals\": " << base_blue.intervals
          << ", \"max_depth\": " << base_blue.max_depth << "},\n"
          << "  \"displaced_28\": {\"red_passed\": " << disp_pass
          << ", \"blue_passed\": " << disp_blue_pass
          << ", \"total\": " << disps.size()
          << ", \"max_depth\": " << disp_max_depth << "},\n"
          << "  \"auxiliary_141\": {\"red_passed\": " << aux_pass
          << ", \"blue_passed\": " << aux_blue_pass
          << ", \"total\": " << aux_total
          << ", \"max_depth\": " << aux_max_depth << "},\n"
          << "  \"controls\": {\"single_mark_deletions_refused\": " << del_refused
          << ", \"single_mark_deletions_total\": 22"
          << ", \"shrunk_tile_refused\": " << (!nc_shrunk.covered ? "true" : "false")
          << ", \"enlarged_board_refused\": " << (!nc_board.covered ? "true" : "false")
          << ", \"bad_move_refused\": " << (!nc_moved.covered ? "true" : "false") << "},\n"
          << "  \"elapsed_sec\": " << std::fixed << std::setprecision(3) << elapsed << "\n"
          << "}\n";
    }

    return all_ok ? 0 : 1;
}
