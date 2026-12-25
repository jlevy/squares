// chk43.cc : separate checker of refutation logs for "43 disjoint closed unit squares in [0,7]^2 with 45 marks, two of them vacant".
// Written from the mathematics of PROOF43.md (sections 2 - 7), not from ck.cc: no code of ck.cc is used. Differences on purpose: lengths in 1e-8 (the engine: 1e-6),
// end normals in lowest terms (length <= 2^13), plain loops, bins treated pair by pair, every plane of a forbidden region is kept.
// The log only says WHAT to look at (split here, use that pair, that strip, that closure); a wrong or incomplete log can only make the check fail.
//   usage: chk43 MARKS LOG [I M DEPTH]     prints one line "REFUTED V1 V2 | ..." and ends 0, or "FAIL ..." and ends 1.
//   With I M DEPTH only the subtrees number I mod M at that depth are checked (and the trunk); the line then begins with "PART I/M/DEPTH subtrees n skipped k".
// Exactness: every number compared is an integer below 2^53 held in a double (coordinates <= 7e8 < 2^30, normals <= 2^14), or a 64 / 128 bit integer.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <vector>
#include <array>
#include <memory>
#include <algorithm>
#include <stdexcept>
#include <ctime>
typedef long long ll; typedef __int128 LL; typedef uint64_t Set;
static const ll ONE = 100000000, SIDE = 7 * ONE; static const int NB = 64, ND = 256, NT = 45, LINE = 7;
static void must(bool ok, const char* why) { if (!ok) throw std::runtime_error(why); }
struct V { ll x, y; };
static bool operator==(V a, V b) { return a.x == b.x && a.y == b.y; }
static ll floorDiv(LL a, LL b) { LL q = a / b; if (a % b != 0 && (a < 0) != (b < 0)) --q; return (ll)q; }       // floor, b > 0
static ll dot(V a, V b) { return a.x * b.x + a.y * b.y; }
static ll crs(V a, V b) { return a.x * b.y - a.y * b.x; }
static bool has(Set s, int i) { return s >> i & 1; }
typedef std::vector<V> Poly;                       // the convex hull of these points, counter-clockwise (one or two points allowed); empty: no centre possible

// ---------- turns: tan(turn/2) in [k/64, (k+1)/64] is bin k; direction d = k + 64 a is the normal at the lower end of bin k turned by a quarter turns ----------
static V dir[ND]; static ll len[ND]; static double gx[ND], gy[ND]; static double dsup[NB][ND]; static ll half_[NB][2], sup_[NB][ND], hh[NB], hs[NB], wall[NB];
static int ix(int k, int e, int a) { return (k + e + 64 * a) & 255; }            // end e of the wedge of bin k turned by a quarter turns
static void geometry() {
    for (int k = 0; k < NB; k++) { V v = {4096 - k * k, 128 * k}; for (int a = 0; a < 4; a++) { dir[k + 64 * a] = v; len[k + 64 * a] = 4096 + k * k; v = {-v.y, v.x}; } }
    for (int d = 0; d < ND; d++) { must(dot(dir[d], dir[d]) == len[d] * len[d], "length"); gx[d] = (double)dir[d].x; gy[d] = (double)dir[d].y; }
    must((LL)(2 * 20710678LL + ONE) * (2 * 20710678LL + ONE) <= (LL)2 * ONE * ONE, "sqrt 2");
    for (int k = 0; k < NB; k++) {
        ll q = 2 * k + 1; V mid = {16384 - q * q, 256 * q}; ll ml = 16384 + q * q; must(dot(mid, mid) == ml * ml, "middle");
        for (int e = 0; e < 2; e++) half_[k][e] = floorDiv((LL)(ONE / 2) * dot(dir[ix(k, e, 0)], mid), ml);            // (1/2) n.mu with the unit vector mu, rounded down
        for (int e = 0; e < 2; e++) {
            int j = k + e; V t = {4096 - j * j, 128 * j}; ll tl = 4096 + j * j;
            for (int d = 0; d < ND; d++) {                                  // half-width of the tile in direction d (times its length), least over the bin, rounded down
                ll s = floorDiv((LL)(ONE / 2) * (std::llabs(dot(dir[d], t)) + std::llabs(crs(dir[d], t))), tl); sup_[k][d] = e ? std::min(sup_[k][d], s) : s;
            }
            LL w = t.x + t.y; ll h = floorDiv((LL)ONE * ((LL)tl * tl + w * tl - w * w), (LL)2 * tl * tl); hh[k] = e ? std::min(hh[k], h) : h;     // (1 + w - w^2)/2, w = cos + sin
        }
        ll a = 64 + k, b = 65 + k; if (a * a <= 8192 && b * b >= 8192) hh[k] = std::min(hh[k], 20710678LL);          // the bin of 45 degrees: w = sqrt 2
        for (int d = 0; d < ND; d++) dsup[k][d] = (double)sup_[k][d];
        hs[k] = hh[k] / 100 * 100 - 100; must(hs[k] > 0, "chord"); wall[k] = floorDiv(sup_[k][0], len[0]);
    }
}
// ---------- polygons ----------
static const double FAR = 9e15;                                                      // "no condition": larger than every product below
static void hull(Poly& q) {
    std::sort(q.begin(), q.end(), [](V a, V b) { return a.x < b.x || (a.x == b.x && a.y < b.y); }); q.erase(std::unique(q.begin(), q.end()), q.end());
    size_t n = q.size(); if (n < 3) return;
    static thread_local Poly h; h.clear();
    for (int pass = 0; pass < 2; pass++) {
        size_t base = h.size();
        for (size_t i = 0; i < n; i++) {
            V p = pass ? q[n - 1 - i] : q[i];
            while (h.size() >= base + 2 && crs({h.back().x - h[h.size() - 2].x, h.back().y - h[h.size() - 2].y}, {p.x - h.back().x, p.y - h.back().y}) <= 0) h.pop_back();
            h.push_back(p);
        }
        h.pop_back();
    }
    q = h;
}
static void onSegment(V a, V b, ll n, ll m, Poly& out) {      // integer corners of the unit cell that holds a + (n/m)(b - a)
    LL X = (LL)(b.x - a.x) * n, Y = (LL)(b.y - a.y) * n; ll x = a.x + floorDiv(X, m), y = a.y + floorDiv(Y, m); bool fx = X % m != 0, fy = Y % m != 0;
    out.push_back({x, y}); if (fx) out.push_back({x + 1, y}); if (fy) out.push_back({x, y + 1}); if (fx && fy) out.push_back({x + 1, y + 1});
}
struct Region { int n = 0; double a[ND + 8], b[ND + 8], c[ND + 8]; void add(V g, ll lim) { a[n] = (double)g.x; b[n] = (double)g.y; c[n] = (double)lim; n++; } };   // OPEN set: all a x + b y < c
static ll nTest = 0, nCut = 0, nPlane = 0;
// p := hull of p minus the region. If a point x of p violates plane j, then x is in the part of p with plane j violated; its corners are corners of p outside the
// region and points of edges on plane j, and such a point lies between the first exit of the edge from the region and the outer corner.
static bool removeRegion(const Region& r, Poly& p) {
    size_t m = p.size(); static thread_local std::vector<char> in; in.resize(m); size_t k = 0; int last = 0; nTest++;
    for (size_t i = 0; i < m; i++) {
        double x = (double)p[i].x, y = (double)p[i].y; if (r.n && r.a[last] * x + r.b[last] * y >= r.c[last]) { in[i] = 0; continue; }     // the plane that kept the corner before
        ll hit = -1;                                                                                                                  // some plane with a x + b y >= c, if there is one
        #pragma omp simd reduction(max:hit)
        for (ll j = 0; j < r.n; j++) { ll v = r.a[j] * x + r.b[j] * y >= r.c[j] ? j : -1; hit = v > hit ? v : hit; }
        in[i] = hit < 0; k += in[i]; if (hit >= 0) last = (int)hit;
    }
    if (k == 0 || r.n == 0) return false;
    if (k == m) { p.clear(); return true; }
    nCut++; nPlane += r.n;
    static thread_local Poly q; q.clear();
    for (size_t i = 0; i < m; i++) {
        if (!in[i]) q.push_back(p[i]);
        size_t j = (i + 1) % m; if (in[i] == in[j]) continue;
        V a = in[i] ? p[i] : p[j], b = in[i] ? p[j] : p[i]; ll n = 1, d = 1;
        double ax = (double)a.x, ay = (double)a.y, bx = (double)b.x, by = (double)b.y, quo[ND + 8], least = 2;
        #pragma omp simd reduction(min:least)
        for (int z = 0; z < r.n; z++) {                                    // plane z is met at the part u / (u + w) of the way, u = c - a.x.. > 0, w = its excess at b
            double u = r.c[z] - r.a[z] * ax - r.b[z] * ay, w = r.a[z] * bx + r.b[z] * by - r.c[z], t = w >= 0 ? u / (u + w) : 2; quo[z] = t; least = t < least ? t : least;
        }
        for (int z = 0; z < r.n; z++) if (quo[z] <= least * (1 + 1e-9) && quo[z] < 1.5) {
            ll u = (ll)(r.c[z] - r.a[z] * ax - r.b[z] * ay), v = u + (ll)(r.a[z] * bx + r.b[z] * by - r.c[z]); if ((LL)u * d < (LL)n * v) { n = u; d = v; }
        }
        if (n < d) onSegment(a, b, n, d, q);
    }
    hull(q); if (q.size() == p.size() && std::equal(q.begin(), q.end(), p.begin())) return false;
    p = q; return true;
}
static bool keep(Poly& p, int ax, bool low, ll v) {             // p := hull of the part with coordinate <= v (low) or >= v
    auto f = [&](V a) { ll c = ax ? a.y : a.x; return low ? c - v : v - c; };
    size_t m = p.size(); bool any = false; for (V a : p) any |= f(a) > 0; if (!any) return false;
    static thread_local Poly q; q.clear();
    for (size_t i = 0; i < m; i++) {
        V a = p[i], b = p[(i + 1) % m]; ll fa = f(a), fb = f(b); if (fa <= 0) q.push_back(a);
        if (fa < 0 && fb > 0) onSegment(a, b, -fa, fb - fa, q); if (fa > 0 && fb < 0) onSegment(b, a, -fb, fa - fb, q);
    }
    hull(q); p = q; return true;
}
// ---------- tiles ----------
static V mark[NT]; static Set present = 0; static std::vector<Region> rules[NT][NB];
struct Tile { Poly p[NB]; ll id = 0; }; static ll nextId = 1;
typedef std::shared_ptr<Tile> TP; typedef std::array<TP, NT> State;
static Tile& edit(State& s, int i) { must(has(present, i), "vacant tile"); if (s[i].use_count() > 1) s[i] = std::make_shared<Tile>(*s[i]); s[i]->id = nextId++; return *s[i]; }
static void makeRules() {
    for (int i = 0; i < NT; i++) if (has(present, i)) for (int k = 0; k < NB; k++) {
        auto& L = rules[i][k]; V M = mark[i];
        for (int a = 0; a < 4; a++) { Region r; for (int e = 0; e < 2; e++) { int d = ix(k, e, a); r.add(dir[d], dot(dir[d], M) - ONE / 2 * len[d]); } L.push_back(r); }              // own mark in the tile
        for (int j = 0; j < NT; j++) if (j != i) {
            V Z = mark[j]; V s = {Z.x - M.x, Z.y - M.y}; if ((LL)4 * dot(s, s) > (LL)9 * ONE * ONE) continue;                                // farther marks are left out (always allowed)
            if (has(present, j)) { Region r; for (int a = 0; a < 4; a++) for (int e = 0; e < 2; e++) { int d = ix(k, e, a); r.add(dir[d], dot(dir[d], Z) + half_[k][e]); } L.push_back(r); }   // Z is not in the tile
            for (int a = 0; a < 4; a++) {                                                                                                    // Z is not strictly nearer than M
                if (dot(dir[ix(k, 0, a)], s) <= 0 || dot(dir[ix(k, 1, a)], s) <= 0) continue;
                Region r; for (int e = 0; e < 2; e++) for (int b = 1; b < 4; b++) { V A = dir[ix(k, e, a)], C = dir[ix(k, e, (a + b) % 4)]; r.add({C.x - A.x, C.y - A.y}, dot(C, Z) - dot(A, M)); }
                L.push_back(r);
            }
        }
    }
}
static bool marksPass(int i, int k, Poly& p) { bool any = false; for (auto& r : rules[i][k]) { if (p.empty()) break; any |= removeRegion(r, p); } return any; }
static State begin() {
    State s; const ll R = 70710679;                                                  // >= 1e8 / sqrt 2: a mark of the tile is that near to its centre
    for (int i = 0; i < NT; i++) if (has(present, i)) {
        s[i] = std::make_shared<Tile>(); s[i]->id = nextId++; V M = mark[i];
        for (int k = 0; k < NB; k++) {
            ll x0 = std::max(M.x - R, wall[k]), x1 = std::min(M.x + R, SIDE - wall[k]), y0 = std::max(M.y - R, wall[k]), y1 = std::min(M.y + R, SIDE - wall[k]); if (x0 > x1 || y0 > y1) continue;
            Poly& p = s[i]->p[k]; p = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; hull(p); for (int z = 0; z < 6 && marksPass(i, k, p); z++) {}
        }
    }
    return s;
}
// ---------- two tiles ----------
struct Source { ll id = -1; bool any; double own[2][ND], below[NB + 1][ND], above[NB + 1][ND], m[NB][ND]; };
// m[w][d] = least d.z over the centres z of the source in bin w (FAR if none). own[e][d]: m + (1/2) d.mu for the bin w that has d as its end e (each d ends exactly two bins).
// below[u][d] / above[u][d] = least m[w][d] + sup_w(d) over the bins w < u / w >= u
static const Source& source(const Tile& t) {
    static Source c[4]; static int next = 0; for (auto& s : c) if (s.id == t.id) return s;
    Source& s = c[next]; next = (next + 1) & 3; s.id = t.id;
    s.any = false;
    for (int w = 0; w < NB; w++) { s.any |= !t.p[w].empty(); double* m = s.m[w]; for (int d = 0; d < ND; d++) m[d] = FAR;
        for (V z : t.p[w]) { double x = (double)z.x, y = (double)z.y; for (int d = 0; d < ND; d++) { double v = gx[d] * x + gy[d] * y; m[d] = v < m[d] ? v : m[d]; } } }
    for (int e = 0; e < 2; e++) for (int d = 0; d < ND; d++) { int w = (d - e) & 63; double v = s.m[w][d]; s.own[e][d] = v < FAR ? v + (double)half_[w][e] : FAR; }
    for (int d = 0; d < ND; d++) s.below[0][d] = s.above[NB][d] = FAR;
    for (int w = 0; w < NB; w++) for (int d = 0; d < ND; d++) { double v = s.m[w][d] < FAR ? s.m[w][d] + dsup[w][d] : FAR, o = s.below[w][d]; s.below[w + 1][d] = v < o ? v : o; }
    for (int w = NB - 1; w >= 0; w--) for (int d = 0; d < ND; d++) { double v = s.m[w][d] < FAR ? s.m[w][d] + dsup[w][d] : FAR, o = s.above[w + 1][d]; s.above[w][d] = v < o ? v : o; }
    return s;
}
// centres x of a target with turn in bin u for which the two closed tiles meet, whatever the bin w and the centre z of the source: no side normal of either can separate them
static void forbidden(const Source& s, int u, Region& r) {
    double* lim = r.c; const double *o0 = s.own[0], *o1 = s.own[1], *su = dsup[u]; r.n = ND;
    for (int d = 0; d < ND; d++) { double v = o0[d] < o1[d] ? o0[d] : o1[d]; lim[d] = v < FAR ? v + su[d] : FAR; }        // normals of the source, bin w: d.x < d.z + (1/2) d.mu_w + sup_u(d)
    for (int a = 0; a < 4; a++) for (int e = 0; e < 2; e++) {
        int d = ix(u, e, a);
        double v = s.own[1 - e][d], g = std::min(s.below[u][d], s.above[u + 1][d]), z = s.m[u][d];                         // here one of the two bins is u itself: only the other one counts
        v = v < FAR ? v + su[d] : FAR; if (g < FAR) v = std::min(v, g + (double)half_[u][e]);                              // normals of the target, bins w /= u: d.x < d.z + sup_w(d) + (1/2) d.mu_u
        if (z < FAR) v = std::min(v, z + (double)(2 * half_[u][e]));                                                       // same bin: both half-widths are >= 1/2
        lim[d] = v;
    }
}
static void usePair(State& s, int j, int i, Set bins) {
    must(i != j && has(present, i) && has(present, j), "pair"); const Source& c = source(*s[j]); Tile& t = edit(s, i); static Region r; for (int d = 0; d < ND; d++) { r.a[d] = gx[d]; r.b[d] = gy[d]; }
    if (!c.any) { for (auto& p : t.p) p.clear(); return; }                               // the source has no possible centre at all: nothing is left to refute
    for (int u = 0; u < NB; u++) if (has(bins, u) && !t.p[u].empty()) { forbidden(c, u, r); removeRegion(r, t.p[u]); }
}
// ---------- chords: on the line at coordinate v the tile has a chord >= 1 for certain when lo <= v <= hi ----------
static void reach(const Tile& t, int ax, ll& lo, ll& hi) {
    lo = -SIDE; hi = 2 * SIDE;
    for (int k = 0; k < NB; k++) for (V a : t.p[k]) { ll c = ax ? a.y : a.x; lo = std::max(lo, c - hh[k]); hi = std::min(hi, c + hh[k]); }
}
static void common(const State& s, int ax, Set g, int want, ll& lo, ll& hi) {
    must(__builtin_popcountll(g) == want && (g & ~present) == 0, "group of tiles"); lo = -SIDE; hi = 2 * SIDE;
    for (int i = 0; i < NT; i++) if (has(g, i)) { ll a, b; reach(*s[i], ax, a, b); lo = std::max(lo, a); hi = std::min(hi, b); }
}
static void useStrip(State& s, int ax, int i, Set six) {        // six tiles have such chords on all lines lo .. hi: tile i has none there
    must(!has(six, i), "strip"); ll lo, hi; common(s, ax, six, LINE - 1, lo, hi); must(lo <= hi, "no common line"); Tile& t = edit(s, i);
    for (int k = 0; k < NB; k++) if (!t.p[k].empty()) {
        ll a = lo - hh[k], b = hi + hh[k], l = 2 * SIDE, r = -SIDE; for (V p : t.p[k]) { ll c = ax ? p.y : p.x; l = std::min(l, c); r = std::max(r, c); }
        if (l > a) keep(t.p[k], ax, false, b); else if (r < b) keep(t.p[k], ax, true, a);
    }
}
// ---------- the tree ----------
static std::vector<int32_t> T; static size_t at = 0; static ll nPair = 0, nStrip = 0, nClose = 0, nSplit = 0; static int deepest = 0;
static Set twoWords(size_t p) { return (Set)(uint32_t)T.at(p) | (Set)(uint32_t)T.at(p + 1) << 32; }
static void part(State& s, int i, int ax, ll v, int which) {    // which 0 / 1: x <= v / x >= v ; 2 / 3 / 4: low / high / central with the bin's own width hs
    Tile& t = edit(s, i);
    for (int k = 0; k < NB; k++) if (!t.p[k].empty()) {
        Poly& p = t.p[k]; bool c = false;
        if (which == 0) c = keep(p, ax, true, v); if (which == 1) c = keep(p, ax, false, v); if (which == 2) c = keep(p, ax, true, v - hs[k]); if (which == 3) c = keep(p, ax, false, v + hs[k]);
        if (which == 4) { c = keep(p, ax, false, v - hs[k]); if (!p.empty()) c |= keep(p, ax, true, v + hs[k]); }
        if (c && !p.empty()) marksPass(i, k, p);
    }
}
static int partI = 0, partM = 1, partD = 0; static ll nSub = 0, nSkip = 0;
static void stepOver() {
    for (;;) {
        int op = T.at(at) >> 24;
        if (op == 1) at += 3; else if (op == 2) at += 5; else if (op == 3) { at += 1; return; } else if (op == 4) { at += 4; return; }
        else if (op == 5) { at += 2; stepOver(); stepOver(); return; } else if (op == 6) { at += 2; stepOver(); stepOver(); } else must(false, "unknown token");
    }
}
static void check(State s, int depth) {
    if (partM > 1 && depth == partD && nSub++ % partM != partI) { nSkip++; stepOver(); return; }
    deepest = std::max(deepest, depth); must(depth < 2000, "depth");
    for (;;) {
        int t = T.at(at), op = t >> 24, a = (t >> 16) & 255, i = t & 255; must(i < NT, "tile number");
        if (op == 1) { must(a < NT, "tile number"); usePair(s, a, i, twoWords(at + 1)); at += 3; nPair++; }
        else if (op == 2) { must(a < 2, "axis"); useStrip(s, a, i, twoWords(at + 3)); at += 5; nStrip++; }
        else if (op == 3) { at += 1; must(has(present, i), "vacant tile"); for (auto& p : s[i]->p) must(p.empty(), "tile still has a centre"); nClose++; return; }
        else if (op == 4) { must(a < 2, "axis"); ll v = (ll)T.at(at + 1) * 100 + 50, lo, hi; common(s, a, twoWords(at + 2), LINE, lo, hi); must(lo <= v && v <= hi, "not seven chords"); at += 4; nClose++; return; }
        else if (op == 5) { must(a < 2, "axis"); ll v = (ll)T.at(at + 1) * 100; at += 2; nSplit++; State c = s; part(c, i, a, v, 0); check(std::move(c), depth + 1); part(s, i, a, v, 1); check(std::move(s), depth + 1); return; }
        else if (op == 6) { must(a < 2, "axis"); ll v = (ll)T.at(at + 1) * 100; at += 2; nSplit++; { State c = s; part(c, i, a, v, 2); check(std::move(c), depth + 1); } { State c = s; part(c, i, a, v, 3); check(std::move(c), depth + 1); } part(s, i, a, v, 4); }
        else must(false, "unknown token");
    }
}
int main(int argc, char** argv) {
    int v[2] = {-1, -1};
    try {
        must(argc == 3 || argc == 6, "usage: chk43 MARKS LOG [I M DEPTH]"); if (argc == 6) { partI = atoi(argv[3]); partM = atoi(argv[4]); partD = atoi(argv[5]); must(0 <= partI && partI < partM && partM <= 64 && partD >= 1, "part"); } double t0 = (double)clock() / CLOCKS_PER_SEC;
        FILE* f = fopen(argv[1], "r"); must(f, "marks file"); for (auto& m : mark) { must(fscanf(f, "%lld %lld", &m.x, &m.y) == 2, "marks"); m.x *= 100; m.y *= 100; must(0 < m.x && m.x < SIDE && 0 < m.y && m.y < SIDE, "mark outside"); }
        ll extra; must(fscanf(f, "%lld", &extra) != 1, "too many marks"); fclose(f); for (int i = 0; i < NT; i++) for (int j = 0; j < i; j++) must(!(mark[i] == mark[j]), "marks equal");
        f = fopen(argv[2], "rb"); must(f, "log file"); int32_t head[4]; must(fread(head, 4, 4, f) == 4 && head[0] == 0x4c343301 && head[3] > 0, "log head"); T.resize(head[3]); must(fread(T.data(), 4, T.size(), f) == T.size() && fgetc(f) == EOF, "log length"); fclose(f);
        v[0] = head[1]; v[1] = head[2]; must(0 <= v[0] && v[0] < v[1] && v[1] < NT, "vacant pair"); present = ((Set)1 << NT) - 1; present &= ~((Set)1 << v[0]); present &= ~((Set)1 << v[1]);
        geometry(); makeRules(); State s = begin();
        if (T.at(0) >> 24 == 7) {                               // mirror x -> 7 - x: allowed when it maps the marks and the vacant pair to themselves; then one tile on the axis has x <= 7/2
            int i = T[0] & 255; must(i < NT && has(present, i) && 2 * mark[i].x == SIDE, "mirror tile"); at = 1;
            for (int p = 0; p < NT; p++) { V m = {SIDE - mark[p].x, mark[p].y}; int q = 0; while (q < NT && !(mark[q] == m)) q++; must(q < NT && has(present, p) == has(present, q), "mirror"); }
            part(s, i, 0, SIDE / 2, 0);
        }
        check(std::move(s), 0); must(at == T.size(), "words after the end");
        if (partM > 1) printf("PART %d/%d/%d subtrees %lld skipped %lld ", partI, partM, partD, nSub, nSkip);
        printf("REFUTED %d %d | closures %lld splits %lld pairs %lld strips %lld depth %d | polygons tested %lld cut %lld planes %lld | words %zu sec %.2f\n", v[0], v[1], nClose, nSplit, nPair, nStrip, deepest, nTest, nCut, nPlane, T.size(), (double)clock() / CLOCKS_PER_SEC - t0);
        return 0;
    } catch (const std::exception& e) { printf("FAIL %d %d at word %zu of %zu: %s | closures %lld pairs %lld\n", v[0], v[1], at, T.size(), e.what(), nClose, nPair); return 1; }
}
