// Clean-room independent octagon box-decider for Stage 4 review of issue #1134.
// Uses 4-corner affine Brunn-Minkowski lower bounds (no Gram matrix, no triangle
// barycentric search) with exact 128-bit integer containment and area certification.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <vector>

using i64 = std::int64_t;
using i128 = __int128_t;

static constexpr i64 G = i64(1) << 30;
static constexpr i64 M = i64(1) << 48;
static constexpr i64 DS = i64(1) << 32;
static constexpr i64 AQ = 10000000;
static constexpr i128 AREA_DIV = (i128(2) * G * G) / (M / DS); // 2^45 exactly

struct Pt {
    i64 x, y;
    bool operator<(const Pt& o) const { return x != o.x ? x < o.x : y < o.y; }
    bool operator==(const Pt& o) const { return x == o.x && y == o.y; }
};

struct Rect {
    i64 ix0, iy0, ix1, iy1; // inward-rounded [ceil, floor]
    i64 ox0, oy0, ox1, oy1; // outward-rounded [floor, ceil]
    i64 den;                // floor(density * DS)
    i64 mass;               // floor(weight * M)
};

struct Box {
    i64 x0, y0, x1, y1;
};

static inline i128 abs128(i128 v) { return v < 0 ? -v : v; }

static inline i128 cross128(Pt a, Pt b, Pt c) {
    return i128(b.x - a.x) * (c.y - a.y) - i128(b.y - a.y) * (c.x - a.x);
}

static inline i64 floor_sqrt64(i64 x) {
    if (x <= 0) return 0;
    i64 r = static_cast<i64>(std::sqrt(static_cast<long double>(x)));
    while (i128(r) * r > x) --r;
    while (i128(r + 1) * (r + 1) <= x) ++r;
    return r;
}

struct Octagon {
    std::array<i128, 4> nx{}, ny{};
    std::array<double, 4> fnx{}, fny{};
    i128 cap = 0;
    double half_extent_bound = 0.0;

    bool init(i64 C, i64 H, i64 E, i64 num) {
        if (C <= 0 || H < 0 || E <= 0 || C > E || H > E || E > 10000000000000LL) return false;
        if (num <= 0 || num > AQ / 20) return false;
        if (i128(C) * C + i128(H) * H != i128(E) * E) return false;
        nx = {i128(AQ) * C - i128(num) * H, i128(AQ) * C + i128(num) * H,
              -i128(AQ) * H + i128(num) * C, -i128(AQ) * H - i128(num) * C};
        ny = {i128(AQ) * H + i128(num) * C, i128(AQ) * H - i128(num) * C,
              i128(AQ) * C + i128(num) * H, i128(AQ) * C - i128(num) * H};
        cap = i128(E) * AQ * (G / 2);
        const double denom = double(E) * double(AQ);
        for (int k = 0; k < 4; ++k) {
            fnx[k] = double(nx[k]) / denom;
            fny[k] = double(ny[k]) / denom;
        }
        half_extent_bound = ((double(C) + double(H)) / double(E)) * (double(G) / 2.0) + 16.0;
        return true;
    }

    bool encloses_rect_over_box(const Rect& r, const Box& b) const {
        const i64 xl = r.ox0 - b.x1;
        const i64 xh = r.ox1 - b.x0;
        const i64 yl = r.oy0 - b.y1;
        const i64 yh = r.oy1 - b.y0;
        for (int k = 0; k < 4; ++k) {
            const i128 ux = nx[k], uy = ny[k];
            const i128 lo = ux * (ux >= 0 ? xl : xh) + uy * (uy >= 0 ? yl : yh);
            const i128 hi = ux * (ux >= 0 ? xh : xl) + uy * (uy >= 0 ? yh : yl);
            if (lo < -cap || hi > cap) return false;
        }
        return true;
    }

    bool point_inside(const Rect& r, i64 px, i64 py, Pt v) const {
        if (v.x < r.ix0 || v.x > r.ix1 || v.y < r.iy0 || v.y > r.iy1) return false;
        const i64 dx = v.x - px;
        const i64 dy = v.y - py;
        for (int k = 0; k < 4; ++k) {
            if (abs128(nx[k] * dx + ny[k] * dy) > cap) return false;
        }
        return true;
    }

    i64 certified_point_mass(const Rect& r, i64 px, i64 py) const {
        if (encloses_rect_over_box(r, Box{px, py, px, py})) return r.mass;
        const double x0 = double(r.ix0 - px) + 2.0;
        const double y0 = double(r.iy0 - py) + 2.0;
        const double x1 = double(r.ix1 - px) - 2.0;
        const double y1 = double(r.iy1 - py) - 2.0;
        if (x0 >= x1 || y0 >= y1) return 0;

        struct Dp { double x, y; };
        Dp poly[20] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}};
        Dp next_poly[20];
        int len = 4;
        const double limit = double(G) / 2.0 - 3.0;

        for (int k = 0; k < 4; ++k) {
            for (int sign : {1, -1}) {
                if (len < 3) return 0;
                const double ax = sign * fnx[k];
                const double ay = sign * fny[k];
                int nlen = 0;
                Dp prev = poly[len - 1];
                double pa = prev.x * ax + prev.y * ay - limit;
                for (int i = 0; i < len; ++i) {
                    Dp cur = poly[i];
                    double ca = cur.x * ax + cur.y * ay - limit;
                    if ((pa <= 0.0) != (ca <= 0.0)) {
                        const double t = pa / (pa - ca);
                        next_poly[nlen++] = {prev.x + t * (cur.x - prev.x),
                                             prev.y + t * (cur.y - prev.y)};
                    }
                    if (ca <= 0.0) next_poly[nlen++] = cur;
                    prev = cur;
                    pa = ca;
                }
                len = nlen;
                for (int i = 0; i < len; ++i) poly[i] = next_poly[i];
            }
        }
        if (len < 3) return 0;

        Pt pts[20];
        int n = 0;
        for (int i = 0; i < len; ++i) {
            Pt cand{px + std::llround(poly[i].x), py + std::llround(poly[i].y)};
            if (point_inside(r, px, py, cand)) pts[n++] = cand;
        }
        if (n < 3) return 0;

        std::sort(pts, pts + n);
        n = int(std::unique(pts, pts + n) - pts);
        if (n < 3) return 0;

        Pt hull[40];
        int h = 0;
        for (int i = 0; i < n; ++i) {
            while (h >= 2 && cross128(hull[h - 2], hull[h - 1], pts[i]) <= 0) --h;
            hull[h++] = pts[i];
        }
        for (int i = n - 2, base = h + 1; i >= 0; --i) {
            while (h >= base && cross128(hull[h - 2], hull[h - 1], pts[i]) <= 0) --h;
            hull[h++] = pts[i];
        }
        i128 area2 = 0;
        for (int i = 1; i + 1 < h - 1; ++i) {
            area2 += cross128(hull[0], hull[i], hull[i + 1]);
        }
        if (area2 <= 0) return 0;
        return i64((area2 * i128(r.den)) / AREA_DIV);
    }
};

struct Decider {
    std::vector<Rect> rects;
    Octagon oct;
    i64 node_cap = 2200000;
    i64 nodes = 0;
    i64 leaves = 0;
    int max_depth = 0;
    i64 least_bound = std::numeric_limits<i64>::max();

    bool check_box(Box b, const std::vector<int>& active, i64 inherited, int depth) {
        if (++nodes > node_cap || depth > 65) return false;
        if (depth > max_depth) max_depth = depth;

        i64 full = inherited;
        // 4-corner affine Brunn-Minkowski lower bound:
        // For each rectangle present at all 4 corners with v_j = floor(sqrt(mass_j)),
        // choose a = floor((v0+v1+v2+v3)/4); since (sum lambda_j v_j)^2 >= sum lambda_j (2 a v_j - a^2),
        // summing over rectangles gives an exact integer lower bound min_j corner_total[j].
        i128 corner_total[4] = {0, 0, 0, 0};
        std::vector<int> remaining;
        remaining.reserve(active.size());

        const i64 corners[4][2] = {{b.x0, b.y0}, {b.x1, b.y0}, {b.x0, b.y1}, {b.x1, b.y1}};
        const double rad = oct.half_extent_bound;
        const double xmin = double(b.x0) - rad;
        const double xmax = double(b.x1) + rad;
        const double ymin = double(b.y0) - rad;
        const double ymax = double(b.y1) + rad;

        const bool eval_corners = (b.x1 - b.x0 <= G / 2) && (b.y1 - b.y0 <= G / 2);

        for (int id : active) {
            const Rect& r = rects[id];
            if (double(r.ox1) < xmin || double(r.ox0) > xmax ||
                double(r.oy1) < ymin || double(r.oy0) > ymax) {
                continue;
            }
            if (oct.encloses_rect_over_box(r, b)) {
                full += r.mass;
                continue;
            }
            remaining.push_back(id);
            if (!eval_corners) continue;

            i64 v[4] = {0, 0, 0, 0};
            bool all_pos = true;
            for (int j = 0; j < 4; ++j) {
                const i64 pm = oct.certified_point_mass(r, corners[j][0], corners[j][1]);
                if (pm <= 0) {
                    all_pos = false;
                    break;
                }
                v[j] = floor_sqrt64(pm);
                if (v[j] <= 0) {
                    all_pos = false;
                    break;
                }
            }
            if (!all_pos) continue;

            const i128 a = (i128(v[0]) + v[1] + v[2] + v[3]) / 4;
            const i128 a2 = a * a;
            for (int j = 0; j < 4; ++j) {
                corner_total[j] += 2 * a * v[j] - a2;
            }
        }

        i128 min_affine = corner_total[0];
        for (int j = 1; j < 4; ++j) {
            if (corner_total[j] < min_affine) min_affine = corner_total[j];
        }
        const i128 box_bound = i128(full) + (min_affine > 0 ? min_affine : i128(0));
        if (box_bound >= M) {
            ++leaves;
            const i64 clamped = box_bound > std::numeric_limits<i64>::max()
                                    ? std::numeric_limits<i64>::max()
                                    : i64(box_bound);
            if (clamped < least_bound) least_bound = clamped;
            return true;
        }
        if (std::max(b.x1 - b.x0, b.y1 - b.y0) <= 1) return false;

        Box left = b, right = b;
        if (b.x1 - b.x0 >= b.y1 - b.y0) {
            const i64 mid = b.x0 + (b.x1 - b.x0) / 2;
            left.x1 = mid;
            right.x0 = mid;
        } else {
            const i64 mid = b.y0 + (b.y1 - b.y0) / 2;
            left.y1 = mid;
            right.y0 = mid;
        }
        return check_box(left, remaining, full, depth + 1) &&
               check_box(right, remaining, full, depth + 1);
    }
};

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::ifstream in(argv[1]);
    int k = 0;
    in >> k;
    if (!in || k <= 0 || k > 400000) return 2;

    Decider dec;
    dec.rects.resize(size_t(k));
    i128 total_mass = 0;
    for (auto& r : dec.rects) {
        in >> r.ix0 >> r.iy0 >> r.ix1 >> r.iy1 >> r.ox0 >> r.oy0 >> r.ox1 >> r.oy1 >> r.den >> r.mass;
        if (!in || r.ox0 < 0 || r.oy0 < 0 || r.ox1 > 20 * G || r.oy1 > 20 * G ||
            r.ox0 > r.ox1 || r.oy0 > r.oy1 || r.den < 0 || r.mass < 0 || r.mass > 4 * M) {
            return 2;
        }
        const i128 rect2 = i128(2) * (r.ox1 - r.ox0) * (r.oy1 - r.oy0);
        if (rect2 > 0 && r.den > 0 && rect2 > (i128(1) << 126) / r.den) return 2;
        if ((rect2 * r.den) / AREA_DIV > i128(5) * M) return 2;
        total_mass += r.mass;
        if (total_mass > i128(400) * M) return 2;
    }

    std::vector<int> all_ids(static_cast<size_t>(k));
    for (int i = 0; i < k; ++i) all_ids[size_t(i)] = i;

    i64 C, H, E, tw, tr, num;
    Box b{};
    while (std::cin >> C >> H >> E >> tw >> tr >> b.x0 >> b.y0 >> b.x1 >> b.y1 >> num) {
        if (tw != G / 2 || tr != 0 || b.x0 > b.x1 || b.y0 > b.y1) return 2;
        if (!dec.oct.init(C, H, E, num)) return 2;
        dec.nodes = 0;
        dec.leaves = 0;
        dec.max_depth = 0;
        dec.least_bound = std::numeric_limits<i64>::max();
        const bool ok = dec.check_box(b, all_ids, 0, 0);
        std::cout << (ok ? "PASS" : "UNDECIDED") << " " << dec.nodes << " " << dec.leaves << " "
                  << dec.max_depth << " " << (ok ? dec.least_bound : 0) << "\n";
    }
    return 0;
}
