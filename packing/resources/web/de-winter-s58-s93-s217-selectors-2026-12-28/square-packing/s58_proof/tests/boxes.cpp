// Tests of verify.cpp. What a square claims is computed here with separate code, straight from the definition in Step 2 of PROOF.md.
//
//   g++ -O3 -march=native -std=c++17 boxes.cpp -o boxes -lpthread
//   ./boxes ../data58.txt ../tree58.bin 4        (4 = number of threads)
//
// Test 1  The directions of Lemma 2 are enough: the claims do not change when 20,000 further directions are tested.
// Test 2  The boxes leave no gap: random positions and slopes always lie in one of the last boxes.
// Test 3  The bound is a lower bound: at random positions in random boxes the claim is never below the bound of verify.cpp.
// Test 4  Damage is noticed: without one row of the table, or with a slightly larger threshold, the check fails.
#define main verify_main
#include "../verify.cpp"
#undef main
#include <random>
#include <string>

typedef long double Real;  // 64 bits: for slopes near 0 the claims divide by t
static mt19937_64 dice(20261228);
static Real rnd(Real a, Real b) { return a + (b - a) * ((dice() >> 11) * 0x1p-53); }

// ---------------------------------------------------------------- the table, read once more
struct Row { Real h, a, b, w, f[14]; string text; };
static vector<Row> table_;
static vector<string> head;  // the four lines above the rows
static string foot;
static Real side_, theta_;

static void readRows(const char* name) {
    FILE* in = fopen(name, "r"); char buffer[1 << 16]; vector<string> all;
    while (fgets(buffer, sizeof buffer, in)) all.push_back(buffer);
    fclose(in);
    auto numbers = [](const string& s) { vector<Real> v; const char* p = s.c_str(); char* e; for (;;) { Real x = strtold(p, &e); if (e == p) break; v.push_back(x); p = e; } return v; };
    head.assign(all.begin(), all.begin() + 4);
    const auto first = numbers(all[0]), hs = numbers(all[1]), xs = numbers(all[2]); const int rows = (int)numbers(all[3])[0];
    side_ = first[0]; const Real u = first[1], w = first[4];
    for (int i = 0; i < rows; i++) {
        const auto v = numbers(all[4 + i]); Row r; r.text = all[4 + i];
        r.h = hs[(int)v[0]] / u; r.a = xs[(int)v[1]] / u; r.b = xs[(int)v[1] + 1] / u; r.w = v[2] / w;
        for (int j = 0; j < 14; j++) r.f[j] = v[3 + j] / 128;
        table_.push_back(r);
    }
    foot = all[4 + rows]; const auto t = numbers(foot); theta_ = t[1] / t[2];
}

// ---------------------------------------------------------------- the definition
static const Real VX[9] = {1, 8, 4, 2, 1, 1, 1, 1, 0}, VY[9] = {0, 1, 1, 1, 1, 2, 4, 8, 1};
// f(v) for v = (p,q), q >= 0: prescribed on the 14 vectors, 0 on the axes, linear in between
static Real shiftAt(const Real* f, Real p, Real q) {
    const Real* g = p >= 0 ? f : f + 7; p = fabs(p);
    for (int i = 0; i < 8; i++) {
        const Real det = VX[i] * VY[i + 1] - VY[i] * VX[i + 1], c = (p * VY[i + 1] - q * VX[i + 1]) / det, d = (VX[i] * q - VY[i] * p) / det;
        if (c >= -1e-13 && d >= -1e-13) return (i ? c * g[i - 1] : 0) + (i < 7 ? d * g[i] : 0);
    }
    return NAN;
}
struct Square { Real x, y, ux, uy; };  // centre and direction (ux,uy) of a side
// The X with |X p + h q + f(p,q) - (x p + y q)| <= half width, for one direction (p,q)
static void cut(const Square& s, const Row& r, Real p, Real q, Real f, Real& lo, Real& hi) {
    const Real half = (fabs(p * s.ux + q * s.uy) + fabs(q * s.ux - p * s.uy)) / 2, rest = r.h * q + f - s.x * p - s.y * q;
    if (fabs(p) < 1e-15) { if (fabs(rest) > half) hi = -INFINITY; return; }
    Real a = (-half - rest) / p, b = (half - rest) / p; if (a > b) swap(a, b);
    lo = max(lo, a); hi = min(hi, b);
}
static void claimedPart(const Square& s, const Row& r, Real& lo, Real& hi, int extra = 0) {
    lo = r.a; hi = r.b;
    cut(s, r, 1, 0, 0, lo, hi); cut(s, r, 0, 1, 0, lo, hi);
    for (int i = 0; i < 7; i++) { cut(s, r, VX[i + 1], VY[i + 1], r.f[i], lo, hi); cut(s, r, -VX[i + 1], VY[i + 1], r.f[7 + i], lo, hi); }
    for (int i = 0; i < 2; i++) { Real p = i ? -s.uy : s.ux, q = i ? s.ux : s.uy; if (q < 0) { p = -p; q = -q; } cut(s, r, p, q, shiftAt(r.f, p, q), lo, hi); }
    for (int i = 1; i < extra; i++) { const Real c = acos((Real)-1) * i / extra; cut(s, r, cos(c), sin(c), shiftAt(r.f, cos(c), sin(c)), lo, hi); }
}
static Square image(Square s, int g) {
    if (g & 4) { swap(s.x, s.y); swap(s.ux, s.uy); }
    if (g & 1) { s.x = side_ - s.x; s.ux = -s.ux; }
    if (g & 2) { s.y = side_ - s.y; s.uy = -s.uy; }
    return s;
}
static Real claim(Real x, Real y, Real t) {
    const Real r = sqrt(1 + t * t); Real sum = 0;
    for (int g = 0; g < 8; g++) {
        const Square s = image({x, y, 1 / r, t / r}, g); const Real reach = (fabs(s.ux) + fabs(s.uy)) / 2;
        for (const Row& c : table_) {
            if (fabs(c.h - s.y) > reach || c.a > s.x + reach || c.b < s.x - reach) continue;
            Real lo, hi; claimedPart(s, c, lo, hi); if (hi > lo) sum += c.w * (hi - lo);
        }
    }
    return sum;
}

// ---------------------------------------------------------------- the boxes
static vector<vector<Box>> lastOf;  // last boxes of every starting box
static bool readTree(const char* name) {
    vector<int> mark; FILE* in = fopen(name, "rb"); for (int c; (c = fgetc(in)) != EOF;) for (int i = 0; i < 8; i += 2) mark.push_back(c >> i & 3); fclose(in);
    size_t at = 0;
    for (const Box& s : start) { vector<Box> todo = {s}, out; while (!todo.empty()) { Box b = todo.back(), p, q; todo.pop_back(); if (at >= mark.size()) return false; const int m = mark[at++]; if (m == 3) out.push_back(b); else { if (!halve(b, m, p, q)) return false; todo.push_back(q); todo.push_back(p); } } lastOf.push_back(out); }
    return mark.size() - at < 4;
}
static const Real E = (Real)1 / ONE;
static bool part(const Chart& c, Real x, Real t, Real& l) {  // x = (1-l)(a0+b0 t) + l(a1+b1 t)
    const Real a = (c.a0 + c.b0 * t) * E, b = (c.a1 + c.b1 * t) * E; if (b - a < 1e-15) { l = 0; return fabs(x - a) < 1e-12; } l = (x - a) / (b - a); return l > -1e-9 && l < 1 + 1e-9;
}
static bool covered(Real x, Real y, Real t) {
    const Real s = 1e-9;
    for (size_t i = 0; i < start.size(); i++) {
        const Box& b = start[i]; Real l, m; if (t < b.t0 * E || t > b.t1 * E || !part(chart[b.cx], x, t, l) || !part(chart[b.cy], y, t, m)) continue;
        for (const Box& q : lastOf[i]) if (t >= q.t0 * E && t <= q.t1 * E && l >= q.x0 * E - s && l <= q.x1 * E + s && m >= q.y0 * E - s && m <= q.y1 * E + s) return true;
    }
    return false;
}
static Real boundOf(const Box& b, Int W) {  // the largest threshold for which verify.cpp accepts the box
    Int lo = 0, hi = W << 28; while (hi - lo > W >> 12) { need = (lo + hi) / 2; if (enough(b)) lo = need; else hi = need; } return lo / (Real)W / (1 << 26);
}

int main(int argc, char** argv) {
    int n, rows; Int tn, td, W; Big mass; bool good = true; const int threads = argc > 3 ? atoi(argv[3]) : 2;
    readRows(argv[1]);
    if (!readTable(argv[1], n, tn, td, W, mass, rows) || !makeStart() || !readTree(argv[2])) { printf("the files cannot be read\n"); return 1; }
    size_t N = 0; for (auto& v : lastOf) N += v.size();

    // Test 1
    Real worst = 0; int used = 0;
    for (int i = 0; i < 4000; i++) {
        const Real t = i % 3 ? rnd(0, 1) : pow(10, rnd(-5, 0)), r = sqrt(1 + t * t); const Row& c = table_[dice() % rows]; const Square s = image({c.a + rnd(-.7, .7), c.h + rnd(-.7, .7), 1 / r, t / r}, 0);
        const Square q = i % 2 ? s : Square{s.x, s.y, -s.ux, s.uy}; Real a, b, a2, b2; claimedPart(q, c, a, b); if (b <= a) continue; claimedPart(q, c, a2, b2, 20000); worst = max(worst, max(a2 - a, b - b2)); used++;
    }
    printf("1. %d claims with 20,000 further directions: largest change %.1e  %s\n", used, (double)worst, worst < 1e-9 ? "ok" : "WRONG"); good &= worst < 1e-9; fflush(stdout);

    // Test 2
    vector<Real> special; for (const Chart& c : chart) if (c.near) special.push_back(c.critical / (Real)U);
    int gaps = 0; const int tries = 200000;
    for (int i = 0; i < tries; i++) {
        const Real t = i % 4 == 0 ? pow(10, rnd(-11, -2.1)) : i % 4 == 1 ? 1 / 128. * (1 + rnd(-1, 1) * pow(10, rnd(-9, 0)) * .5) : rnd(1e-9, 1), R = (1 + t) / (2 * sqrt(1 + t * t)); Real p[2];
        for (Real& v : p) { const int c = dice() % 4; v = c == 0 ? R + pow(10, rnd(-12, -1)) : c == 1 ? special[dice() % special.size()] + rnd(-3, 3) * t : rnd(R, side_ / 2); v = min(side_ / 2, max(R, v)); }
        if (!covered(p[0], p[1], t)) { gaps++; if (gaps < 5) printf("   not covered: %.12Lf %.12Lf %.3Le\n", p[0], p[1], t); }
    }
    printf("2. %d random positions in %zu boxes: %d outside all boxes  %s\n", tries, N, gaps, gaps ? "WRONG" : "ok"); good &= !gaps; fflush(stdout);

    // Test 3
    vector<const Box*> all, tiny, wall; for (auto& v : lastOf) for (auto& b : v) { all.push_back(&b); if (b.t1 <= ONE / 128) tiny.push_back(&b); if ((b.x0 == 0 && !chart[b.cx].critical) || (b.y0 == 0 && !chart[b.cy].critical)) wall.push_back(&b); }
    Real over = -INFINITY, mean = 0, least = INFINITY; const int boxes = 6000; long points = 0;
    for (int i = 0; i < boxes; i++) {
        const auto& v = i % 4 == 0 ? tiny : i % 4 == 1 ? wall : all; const Box& b = *v[dice() % v.size()]; const Real bound = boundOf(b, W); Real lowest = INFINITY;
        for (int j = 0; j < 20; j++) {
            auto pick = [&](Int a, Int c, int bit) { return j < 8 ? (j >> bit & 1 ? c * E : a * E) : rnd(a * E, c * E); };
            const Real l = pick(b.x0, b.x1, 0), m = pick(b.y0, b.y1, 1); Real t = pick(b.t0, b.t1, 2); if (t <= 0) t = b.t1 * E * 1e-4L;
            const Chart &cx = chart[b.cx], &cy = chart[b.cy];
            const Real x = ((1 - l) * (cx.a0 + cx.b0 * t) + l * (cx.a1 + cx.b1 * t)) * E, y = ((1 - m) * (cy.a0 + cy.b0 * t) + m * (cy.a1 + cy.b1 * t)) * E;
            lowest = min(lowest, claim(x, y, t)); points++;
        }
        over = max(over, bound - lowest); mean += (lowest - bound) / boxes; least = min(least, lowest);
    }
    printf("3. %ld positions in %d boxes: bound minus claim at most %.1e, on average %.1e, least claim %.6f (threshold %.6f)  %s\n", points, boxes, (double)over, (double)-mean, (double)least, (double)theta_, over < 1e-9 && least >= theta_ ? "ok" : "WRONG"); good &= over < 1e-9 && least >= theta_; fflush(stdout);

    // Test 4
    vector<const Box*> mixed = all; shuffle(mixed.begin(), mixed.end(), dice);
    auto firstFailure = [&](const char* file, Int number, Int over_) -> size_t {
        lines.clear(); endAt.clear(); pieceEnd.clear(); int n2, r2; Int a, b, w; Big m; if (!readTable(file, n2, a, b, w, m, r2)) return 0; need = (Int)divUp((Big)w * number, over_) << 26;
        atomic<size_t> next(0), found(mixed.size()); vector<thread> pool; for (int i = 0; i < threads; i++) pool.emplace_back([&] { for (size_t q; (q = next++) < found;) { size_t c = 0; if (!enoughOrHalve(*mixed[q], 12, 0, c)) { size_t f = found; while (q < f && !found.compare_exchange_weak(f, q)) {} } } }); for (thread& t : pool) t.join(); return found + 1; };
    size_t most = 0, unseen = 0; const int damaged = 40; const string temp = string(argv[1]) + ".damaged";
    for (int i = 0; i < damaged; i++) {
        int out; do out = dice() % rows; while (8 * table_[out].w * (table_[out].b - table_[out].a) < .02);  // a row with some weight
        FILE* o = fopen(temp.c_str(), "w"); for (int j = 0; j < 3; j++) fputs(head[j].c_str(), o); fprintf(o, "%d\n", rows - 1); for (int j = 0; j < rows; j++) if (j != out) fputs(table_[j].text.c_str(), o); fputs(foot.c_str(), o); fclose(o);
        const size_t f = firstFailure(temp.c_str(), tn, td); if (f > mixed.size()) unseen++; else most = max(most, f);
    }
    remove(temp.c_str()); const size_t up = firstFailure(argv[1], tn + td / 2000, td);
    printf("4. %d tables with one row left out: %zu pass, the others fail after at most %zu boxes. Threshold + 0.0005: %s  %s\n", damaged, unseen, most, up > mixed.size() ? "passes" : "fails", unseen || up > mixed.size() ? "WRONG" : "ok"); good &= !unseen && up <= mixed.size();
    printf(good ? "passed\n" : "FAILED\n"); return !good;
}
