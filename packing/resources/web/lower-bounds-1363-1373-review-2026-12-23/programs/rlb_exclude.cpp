// rlb_exclude.cpp -- exact-integer exclusion engine of review lane lane-rlb (think-ofdu).
//
// Clean-room: written from the two issues, the sources' prose and their mark
// coordinates, before any program of either source was opened.
//
// Statement decided for one class. Board [-H, H]^2. Marks m_0..m_{M-1}; a set U of
// left-over marks; the others are assigned. EXCLUDED means: there are no closed unit
// tiles T_i, one per assigned mark, inside the closed board, with pairwise disjoint
// interiors, such that
//   (i)   m_i is in T_i;
//   (ii)  no other assigned mark is strictly inside T_i;
//   (iii) no mark is nearer the centre of T_i than m_i, in the maximum norm of T_i's
//         own axes.
// OPEN means the engine stopped at a cap; it proves nothing.
//
// Only relaxations of these constraints are used. Centres are kept, per assigned mark
// and per closed angle interval a of a grid on the quarter turn, as a convex lattice
// polygon P[i][a] that contains every centre the tile may have at an angle of a. A
// polygon may be cut only by the rule "intersect with a union of closed half-planes, one
// of which every admissible centre satisfies, and take the convex hull of what is left,
// rounded outward to the lattice".
//
// Geometry used (each proved by hand in the review):
//  Rays.   t = k/Q gives the direction (Q^2-k^2, 2Qk) of angle 2 atan t and integer
//          length Q^2+k^2. The grid is 49 integers from 0 to Q; with the four quarter
//          turns it gives 4K signed rays. A ray is incident to interval a when it is one
//          of a's two end directions up to a quarter turn.
//  Cone.   If n = lam g + mu g' with lam, mu >= 0 lies between adjacent rays g, g', then
//          gamma (lam|g| + mu|g'|) <= |n| <= lam|g| + mu|g'|, gamma = cos(half angle).
//          Here gamma is replaced by the rational 1 - sin^2(half angle) <= gamma.
//  Pair.   Tiles i, j at angles in a, b with disjoint interiors: some signed ray g
//          incident to a or to b has  g.(x_i - x_j) >= W(a,g) + W(b,g),  where W(c,g) is
//          gamma_c |g|/2 if g is incident to c and otherwise the lesser of the two
//          half-widths of a unit tile in direction g at c's end orientations.
//
// Arithmetic: signed 64-bit lattice coordinates and 128-bit products; every bound is
// rounded in the direction that keeps more centres. No floating point.
//
// Input (stdin):  M HALF  /  M lines "x y" (lattice units, UNIT per tile side)  /
//                 then one class per line: "u i_1 ... i_u".
// Output: one line per class: the indices, EXCLUDED or OPEN, nodes, maximum depth.

#include <algorithm>
#include <ctime>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

typedef long long i64;
typedef __int128 i128;

static const int K = 48;
static const int R = 4 * K;
static const i64 Q = 1000;
static const i64 UNIT = 4000000;
static const i64 GRID[K + 1] = {0,   16,  33,  49,  66,  82,  98,  115, 132, 148, 165, 182, 199,
                                216, 233, 250, 268, 286, 303, 321, 339, 358, 376, 395, 414, 434,
                                453, 473, 493, 514, 535, 556, 577, 599, 622, 645, 668, 692, 717,
                                742, 767, 794, 821, 848, 877, 906, 937, 968, 1000};
static const i64 INF = (i64)4e18;
static const int MAXM = 64;

struct Pt {
    i64 x, y;
};
struct HP {  // a x + b y >= c
    i64 a, b, c;
};
typedef std::vector<Pt> Poly;

static i64 RX[R], RY[R], RLEN[R];
static i64 W[K][R];     // W(a, g_r), rounded down
static bool INC[K][R];  // ray r incident to interval a
static i64 WALLOFF[K];  // lower bound of (cos+sin)/2 * UNIT on interval a
static i64 REACH;       // ceil(sqrt(2)/2 * UNIT)
static i64 TOUCH;       // ceil(sqrt(2) * UNIT)

static int M;
static i64 HALF;
static Pt MARK[MAXM];

static long NODE_CAP = 2000;
static int DEPTH_CAP = 60;
static double CLASS_SECONDS = 1e18;
static int MAX_PASSES = 200;
static i64 MARGIN_DIV = 2000;

static i64 floordiv(i128 a, i128 b) {  // b > 0
    i128 q = a / b;
    if ((a % b != 0) && (a < 0)) q -= 1;
    return (i64)q;
}
static i64 ceildiv(i128 a, i128 b) { return -floordiv(-a, b); }
static i64 iabs(i64 v) { return v < 0 ? -v : v; }

static void die(const char* msg) {
    std::fprintf(stderr, "rlb_exclude: %s\n", msg);
    std::exit(2);
}

static void setup() {
    for (int k = 0; k < K; ++k)
        if (!(GRID[k] < GRID[k + 1])) die("grid not increasing");
    if (GRID[0] != 0 || GRID[K] != Q) die("grid ends");
    for (int r = 0; r < R; ++r) {
        int q = r / K, k = r % K;
        i64 x = Q * Q - GRID[k] * GRID[k], y = 2 * Q * GRID[k];
        for (int j = 0; j < q; ++j) {
            i64 t = x;
            x = -y;
            y = t;
        }
        RX[r] = x;
        RY[r] = y;
        RLEN[r] = Q * Q + GRID[k] * GRID[k];
        if ((i128)x * x + (i128)y * y != (i128)RLEN[r] * RLEN[r]) die("ray length");
    }
    for (int a = 0; a < K; ++a) {
        int r0 = a, r1 = a + 1;  // r1 == K is the first ray turned by a quarter
        // sin^2(half angle) = (|g||g'| - g.g') / (2|g||g'|) = N / D
        i128 dot = (i128)RX[r0] * RX[r1] + (i128)RY[r0] * RY[r1];
        i128 cross = (i128)RX[r0] * RY[r1] - (i128)RY[r0] * RX[r1];
        if (dot <= 0 || cross <= 0) die("adjacent rays");
        i128 D = 2 * (i128)RLEN[r0] * RLEN[r1];
        i128 N = (i128)RLEN[r0] * RLEN[r1] - dot;
        if (N < 0 || N >= D) die("gamma");
        for (int r = 0; r < R; ++r) {
            int k = r % K;
            INC[a][r] = (k == a) || (k == (a + 1) % K);
            if (INC[a][r]) {
                // floor( (D-N)/D * |g| * UNIT / 2 )
                W[a][r] = floordiv((D - N) * RLEN[r] * UNIT, 2 * D);
            } else {
                i64 best = INF;
                for (int e = r0; e <= r1; ++e) {
                    i128 p1 = (i128)RX[r] * RX[e] + (i128)RY[r] * RY[e];
                    i128 p2 = -(i128)RX[r] * RY[e] + (i128)RY[r] * RX[e];
                    if (p1 < 0) p1 = -p1;
                    if (p2 < 0) p2 = -p2;
                    i64 w = floordiv((p1 + p2) * UNIT, 2 * (i128)RLEN[e]);
                    if (w < best) best = w;
                }
                W[a][r] = best;
            }
        }
        // (cos + sin)/2 at the two ends, the lesser, rounded down
        i64 off = INF;
        for (int e = r0; e <= r1; ++e) {
            i64 w = floordiv((i128)(RX[e] + RY[e]) * UNIT, 2 * (i128)RLEN[e]);
            if (w < off) off = w;
        }
        WALLOFF[a] = off;
    }
    // 70711/100000 > sqrt(2)/2 and 141422/100000 > sqrt(2)
    if (!((i128)70711 * 70711 * 2 > (i128)100000 * 100000)) die("sqrt bound");
    if (!((i128)141422 * 141422 > 2 * (i128)100000 * 100000)) die("sqrt bound");
    REACH = ceildiv((i128)70711 * UNIT, 100000);
    TOUCH = ceildiv((i128)141422 * UNIT, 100000);
}

// ------------------------------------------------------------------ polygons

static i128 cross3(const Pt& o, const Pt& a, const Pt& b) {
    return (i128)(a.x - o.x) * (b.y - o.y) - (i128)(a.y - o.y) * (b.x - o.x);
}

static void hull(Poly& pts) {
    std::sort(pts.begin(), pts.end(), [](const Pt& p, const Pt& q) { return p.x < q.x || (p.x == q.x && p.y < q.y); });
    pts.erase(std::unique(pts.begin(), pts.end(), [](const Pt& p, const Pt& q) { return p.x == q.x && p.y == q.y; }),
              pts.end());
    int n = (int)pts.size();
    if (n < 3) return;
    Poly h(2 * n);
    int k = 0;
    for (int i = 0; i < n; ++i) {
        while (k >= 2 && cross3(h[k - 2], h[k - 1], pts[i]) <= 0) --k;
        h[k++] = pts[i];
    }
    for (int i = n - 2, t = k + 1; i >= 0; --i) {
        while (k >= t && cross3(h[k - 2], h[k - 1], pts[i]) <= 0) --k;
        h[k++] = pts[i];
    }
    h.resize(k - 1);
    pts.swap(h);
}

static inline i64 val(const HP& h, const Pt& p) { return h.a * p.x + h.b * p.y - h.c; }

// Convex hull, rounded outward, of poly intersected with the union of the half-planes.
// Returns true if any vertex was rejected.
static bool clip_union(Poly& poly, const HP* hp, int nh, int* hint) {
    int n = (int)poly.size();
    if (n == 0) return false;
    static thread_local std::vector<char> acc;
    acc.assign(n, 0);
    int rejected = 0;
    for (int i = 0; i < n; ++i) {
        bool ok = false;
        if (hint && *hint >= 0 && *hint < nh && val(hp[*hint], poly[i]) >= 0) ok = true;
        for (int h = 0; h < nh && !ok; ++h)
            if (val(hp[h], poly[i]) >= 0) {
                ok = true;
                if (hint) *hint = h;
            }
        acc[i] = ok;
        if (!ok) ++rejected;
    }
    if (rejected == 0) return false;
    if (rejected == n) {
        poly.clear();
        return true;
    }
    i64 lox = INF, hix = -INF, loy = INF, hiy = -INF;
    for (const Pt& p : poly) {
        lox = std::min(lox, p.x);
        hix = std::max(hix, p.x);
        loy = std::min(loy, p.y);
        hiy = std::max(hiy, p.y);
    }
    Poly out;
    for (int i = 0; i < n; ++i)
        if (acc[i]) out.push_back(poly[i]);
    int edges = (n == 2) ? 1 : n;
    for (int i = 0; i < edges; ++i) {
        int j = (i + 1) % n;
        if (acc[i] == acc[j]) continue;
        const Pt& v = acc[i] ? poly[i] : poly[j];
        const Pt& w = acc[i] ? poly[j] : poly[i];
        // furthest crossing from v: t = fv / (fv - fw), fv >= 0 > fw
        i64 bn = -1, bd = 1;
        for (int h = 0; h < nh; ++h) {
            i64 fv = val(hp[h], v);
            if (fv < 0) continue;
            i64 fw = val(hp[h], w);  // < 0 because w is rejected by every half-plane
            i64 den = fv - fw;
            if (bn < 0 || (i128)fv * bd > (i128)bn * den) {
                bn = fv;
                bd = den;
            }
        }
        i128 px = (i128)v.x * bd + (i128)bn * (w.x - v.x);
        i128 py = (i128)v.y * bd + (i128)bn * (w.y - v.y);
        i64 fx = std::max(lox, floordiv(px, bd)), cx = std::min(hix, ceildiv(px, bd));
        i64 fy = std::max(loy, floordiv(py, bd)), cy = std::min(hiy, ceildiv(py, bd));
        out.push_back({fx, fy});
        out.push_back({fx, cy});
        out.push_back({cx, fy});
        out.push_back({cx, cy});
    }
    hull(out);
    poly.swap(out);
    return true;
}

// ------------------------------------------------------------------ search state

struct State {
    Poly P[MAXM][K];
    int ver[MAXM];
    i64 lox[MAXM], hix[MAXM], loy[MAXM], hiy[MAXM];
    bool alive[MAXM];
    int live[MAXM];
};

static bool ASSIGNED[MAXM];
static long nodes_used;
static int depth_max;
static std::clock_t class_start;
static bool timed_out;

static bool refresh_box(State& s, int i) {
    i64 lx = INF, hx = -INF, ly = INF, hy = -INF;
    for (int a = 0; a < K; ++a)
        for (const Pt& p : s.P[i][a]) {
            lx = std::min(lx, p.x);
            hx = std::max(hx, p.x);
            ly = std::min(ly, p.y);
            hy = std::max(hy, p.y);
        }
    s.lox[i] = lx;
    s.hix[i] = hx;
    s.loy[i] = ly;
    s.hiy[i] = hy;
    s.alive[i] = lx <= hx;
    return s.alive[i];
}

static void initial(State& s) {
    HP hp[16];
    for (int i = 0; i < M; ++i) {
        s.ver[i] = 1;
        if (!ASSIGNED[i]) {
            for (int a = 0; a < K; ++a) s.P[i][a].clear();
            s.alive[i] = false;
            continue;
        }
        const Pt m = MARK[i];
        for (int a = 0; a < K; ++a) {
            i64 lim = HALF - WALLOFF[a];
            i64 x0 = std::max(m.x - REACH, -lim), x1 = std::min(m.x + REACH, lim);
            i64 y0 = std::max(m.y - REACH, -lim), y1 = std::min(m.y + REACH, lim);
            Poly& p = s.P[i][a];
            p.clear();
            if (x0 > x1 || y0 > y1) continue;
            p = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}};
            hull(p);
            // (i) own mark inside: for each signed normal family, at one end at least
            for (int q = 0; q < 4 && !p.empty(); ++q) {
                for (int e = 0; e < 2; ++e) {
                    int r = (q * K + a + e) % R;
                    i128 c = (i128)RX[r] * m.x + (i128)RY[r] * m.y - (i128)RLEN[r] * (UNIT / 2);
                    hp[e] = {RX[r], RY[r], (i64)c};
                }
                clip_union(p, hp, 2, nullptr);
            }
            for (int j = 0; j < M && !p.empty(); ++j) {
                if (j == i) continue;
                const Pt o = MARK[j];
                if (iabs(o.x - m.x) > 2 * REACH || iabs(o.y - m.y) > 2 * REACH) continue;
                if (ASSIGNED[j]) {
                    // (ii) o not strictly inside: some signed end ray g has g.(o - x) >= W
                    int nh = 0;
                    for (int q = 0; q < 4; ++q)
                        for (int e = 0; e < 2; ++e) {
                            int r = (q * K + a + e) % R;
                            i128 c = (i128)W[a][r] - ((i128)RX[r] * o.x + (i128)RY[r] * o.y);
                            hp[nh++] = {-RX[r], -RY[r], (i64)c};
                        }
                    clip_union(p, hp, nh, nullptr);
                } else {
                    // (iii) o not nearer than m, for each signed normal family
                    for (int q = 0; q < 4 && !p.empty(); ++q) {
                        int r0 = (q * K + a) % R, r1 = (q * K + a + 1) % R;
                        bool free_alt = false;
                        for (int r : {r0, r1})
                            if ((i128)RX[r] * (m.x - o.x) + (i128)RY[r] * (m.y - o.y) <= 0) free_alt = true;
                        if (free_alt) continue;
                        int nh = 0;
                        for (int r : {r0, r1})
                            for (int jj = 1; jj < 4; ++jj) {
                                int rj = (r + jj * K) % R;
                                // (g - J^j g).x >= g.m - (J^j g).o
                                i128 c = (i128)RX[r] * m.x + (i128)RY[r] * m.y - ((i128)RX[rj] * o.x + (i128)RY[rj] * o.y);
                                hp[nh++] = {RX[r] - RX[rj], RY[r] - RY[rj], (i64)c};
                            }
                        clip_union(p, hp, nh, nullptr);
                    }
                }
            }
        }
        refresh_box(s, i);
        s.live[i] = 0;
        for (int a = 0; a < K; ++a) s.live[i] += !s.P[i][a].empty();
    }
}

static i64 E[MAXM][R], F[MAXM][R];
static int table_ver[MAXM];

static void source_tables(const State& s, int j) {
    for (int r = 0; r < R; ++r) {
        E[j][r] = INF;
        F[j][r] = INF;
    }
    for (int b = 0; b < K; ++b) {
        const Poly& p = s.P[j][b];
        if (p.empty()) continue;
        for (int r = 0; r < R; ++r) {
            i64 mn = INF;
            for (const Pt& y : p) {
                i64 d = RX[r] * y.x + RY[r] * y.y;
                if (d < mn) mn = d;
            }
            i64 v = mn + W[b][r];
            if (v < F[j][r]) F[j][r] = v;
            if (INC[b][r] && v < E[j][r]) E[j][r] = v;
        }
    }
    table_ver[j] = s.ver[j];
}

// Returns false when some assigned tile has lost every polygon. `changed` is the one
// tile whose polygons were just cut (a child node), or -1 for all tiles (a root).
static bool propagate(State& s, int changed) {
    static bool need[MAXM][MAXM];  // need[i][j]: target i must be revised against source j
    static int hint_ray[MAXM][MAXM][K];
    static int ray_of[R];
    static HP hp[R];
    if (changed < 0) std::memset(hint_ray, -1, sizeof hint_ray);
    for (int i = 0; i < M; ++i) {
        table_ver[i] = 0;
        for (int j = 0; j < M; ++j) need[i][j] = (changed < 0 || j == changed) && i != j;
    }
    for (int i = 0; i < M; ++i)
        if (ASSIGNED[i] && !s.alive[i]) return false;
    const i64 margin = UNIT / MARGIN_DIV;
    for (int pass = 0; pass < MAX_PASSES; ++pass) {
        bool any = false;
        for (int j = 0; j < M; ++j) {
            if (!ASSIGNED[j]) continue;
            for (int i = 0; i < M; ++i) {
                if (!need[i][j] || !ASSIGNED[i]) continue;
                need[i][j] = false;
                if (s.lox[i] - s.hix[j] > TOUCH || s.lox[j] - s.hix[i] > TOUCH || s.loy[i] - s.hiy[j] > TOUCH ||
                    s.loy[j] - s.hiy[i] > TOUCH)
                    continue;
                if (table_ver[j] != s.ver[j]) source_tables(s, j);
                bool cut = false;
                for (int a = 0; a < K; ++a) {
                    Poly& p = s.P[i][a];
                    if (p.empty()) continue;
                    // Cheap test first: the ray that accepted this polygon last time.
                    int hr = hint_ray[i][j][a];
                    if (hr >= 0) {
                        i64 t = INC[a][hr] ? F[j][hr] : E[j][hr];
                        if (t < INF) {
                            i64 c = t + W[a][hr];
                            bool all = true;
                            for (const Pt& v : p)
                                if (RX[hr] * v.x + RY[hr] * v.y < c) {
                                    all = false;
                                    break;
                                }
                            if (all) continue;
                        }
                    }
                    int nh = 0;
                    for (int r = 0; r < R; ++r) {
                        i64 t = INC[a][r] ? F[j][r] : E[j][r];
                        if (t >= INF) continue;
                        ray_of[nh] = r;
                        hp[nh++] = {RX[r], RY[r], t + W[a][r]};
                    }
                    if (nh == 0) {
                        p.clear();
                        cut = true;
                        continue;
                    }
                    int h = -1;
                    if (clip_union(p, hp, nh, &h)) cut = true;
                    hint_ray[i][j][a] = h >= 0 ? ray_of[h] : -1;
                }
                if (!cut) continue;
                i64 ox0 = s.lox[i], ox1 = s.hix[i], oy0 = s.loy[i], oy1 = s.hiy[i];
                if (!refresh_box(s, i)) return false;
                s.ver[i] += 1;
                // A cut is chased through the other tiles only when it moved the tile's
                // box by the margin or emptied an interval; smaller cuts are kept and
                // are seen the next time the tile is used as a source.
                bool big = s.lox[i] - ox0 >= margin || ox1 - s.hix[i] >= margin || s.loy[i] - oy0 >= margin ||
                           oy1 - s.hiy[i] >= margin;
                int live = 0;
                for (int a = 0; a < K; ++a) live += !s.P[i][a].empty();
                if (live != s.live[i]) big = true;
                s.live[i] = live;
                if (big) {
                    any = true;
                    for (int t = 0; t < M; ++t)
                        if (t != i) need[t][i] = true;
                }
            }
        }
        if (!any) break;
    }
    return true;
}

static bool search(State& s, int depth, int changed) {  // true: excluded
    ++nodes_used;
    if (depth > depth_max) depth_max = depth;
    if (!propagate(s, changed)) return true;
    if (nodes_used >= NODE_CAP || depth >= DEPTH_CAP) return false;
    if ((double)(std::clock() - class_start) / CLOCKS_PER_SEC > CLASS_SECONDS) {
        timed_out = true;
        return false;
    }
    // split the widest coordinate of any tile at its integer midpoint; both halves closed
    int bi = -1, axis = 0;
    i64 best = 0;
    for (int i = 0; i < M; ++i) {
        if (!ASSIGNED[i]) continue;
        i64 wx = s.hix[i] - s.lox[i], wy = s.hiy[i] - s.loy[i];
        if (wx > best) {
            best = wx;
            bi = i;
            axis = 0;
        }
        if (wy > best) {
            best = wy;
            bi = i;
            axis = 1;
        }
    }
    if (bi < 0 || best < 2) return false;
    i64 mid = axis == 0 ? floordiv((i128)s.lox[bi] + s.hix[bi], 2) : floordiv((i128)s.loy[bi] + s.hiy[bi], 2);
    for (int side = 0; side < 2; ++side) {
        State* c = new State(s);
        HP h = axis == 0 ? (side == 0 ? HP{-1, 0, -mid} : HP{1, 0, mid}) : (side == 0 ? HP{0, -1, -mid} : HP{0, 1, mid});
        for (int a = 0; a < K; ++a) clip_union(c->P[bi][a], &h, 1, nullptr);
        c->ver[bi] += 1;
        bool dead = !refresh_box(*c, bi);
        bool closed = dead || search(*c, depth + 1, bi);
        delete c;
        if (!closed) return false;
    }
    return true;
}

int main(int argc, char** argv) {
    for (int i = 1; i + 1 < argc; i += 2) {
        if (!std::strcmp(argv[i], "--nodes")) NODE_CAP = std::atol(argv[i + 1]);
        else if (!std::strcmp(argv[i], "--depth")) DEPTH_CAP = std::atoi(argv[i + 1]);
        else if (!std::strcmp(argv[i], "--class-seconds")) CLASS_SECONDS = std::atof(argv[i + 1]);
        else if (!std::strcmp(argv[i], "--passes")) MAX_PASSES = std::atoi(argv[i + 1]);
        else if (!std::strcmp(argv[i], "--margin-div")) MARGIN_DIV = std::atol(argv[i + 1]);
        else die("unknown option");
    }
    setup();
    if (std::scanf("%d %lld", &M, &HALF) != 2 || M < 1 || M > MAXM) die("header");
    if (HALF <= 0 || HALF > 8 * UNIT) die("board too large for the stated integer ranges");
    for (int i = 0; i < M; ++i) {
        if (std::scanf("%lld %lld", &MARK[i].x, &MARK[i].y) != 2) die("mark");
        if (iabs(MARK[i].x) > HALF || iabs(MARK[i].y) > HALF) die("mark outside the board");
    }
    int u;
    State* root = new State();
    while (std::scanf("%d", &u) == 1) {
        if (u < 0 || u >= M) die("class size");
        std::vector<int> idx(u);
        for (int i = 0; i < M; ++i) ASSIGNED[i] = true;
        for (int t = 0; t < u; ++t) {
            if (std::scanf("%d", &idx[t]) != 1 || idx[t] < 0 || idx[t] >= M || !ASSIGNED[idx[t]]) die("class index");
            ASSIGNED[idx[t]] = false;
        }
        nodes_used = 0;
        depth_max = 0;
        timed_out = false;
        class_start = std::clock();
        initial(*root);
        bool dead = false;
        for (int i = 0; i < M; ++i)
            if (ASSIGNED[i] && !root->alive[i]) dead = true;
        bool excluded = dead ? (nodes_used = 1, true) : search(*root, 0, -1);
        double secs = (double)(std::clock() - class_start) / CLOCKS_PER_SEC;
        for (int t = 0; t < u; ++t) std::printf("%d ", idx[t]);
        std::printf("%s %ld %d %.2f%s\n", excluded ? "EXCLUDED" : "OPEN", nodes_used, depth_max, secs,
                    timed_out ? " time" : "");
        std::fflush(stdout);
    }
    delete root;
    return 0;
}
