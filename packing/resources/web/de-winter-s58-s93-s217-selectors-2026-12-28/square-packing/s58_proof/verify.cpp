// Exact check that n unit squares do not fit in a square of side below k.
// Whole numbers only. The steps are those of PROOF.md.
//
//   g++ -O3 -march=native -std=c++17 verify.cpp -o verify -lpthread
//   ./verify data58.txt tree58.bin 8        (8 = number of threads)
//
// Lengths, slopes and shifts are integers in units of 2^-40. "Low" and "up" say in which direction a number is rounded.
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <thread>
#include <vector>
using namespace std;
typedef long long Int;
typedef __int128 Big;

static const Int ONE = 1LL << 40;
// Directions (a,b): both axes at the ends and the seven vectors of Step 1 in between.
static const int A[9] = {1, 8, 4, 2, 1, 1, 1, 1, 0};
static const int B[9] = {0, 1, 1, 1, 1, 2, 4, 8, 1};
static const int LOG_A[9] = {0, 3, 2, 1, 0, 0, 0, 0, 0};
static const int LENGTH[9] = {0, 571, 292, 159, 100, 159, 292, 571, 0};  // 100 sqrt((a^2+b^2)/2), rounded up

static Big divLow(Big a, Big b) { if (b < 0) { a = -a; b = -b; } Big q = a / b; return q * b > a ? q - 1 : q; }
static Big divUp(Big a, Big b) { return -divLow(-a, b); }
static Big unit(Big a) { return a >> 40; }  // division by 2^40, low
static Big rootLow(Big n) { Big r = (Big)__builtin_sqrtl((long double)n); while (r * r > n) r--; while ((r + 1) * (r + 1) <= n) r++; return r; }

// ---------------------------------------------------------------- the table (Step 3)
struct Piece { Int from, to, w; };  // weight w per unit of length on [from,to]
struct Shift {                 // one shift on one line, with the pieces that use it
    bool zero;                 // f = 0
    Int F[2][9];               // 128 f:  F[0] at the vectors (a,b),  F[1] at (-a,b)
    Int G[2][9];               // f/a in units 2^-40
    vector<Int> weight;        // weight per piece of the grid, 0 where the shift is not used
    vector<Piece> pieces;      // the same weight written as a sum of constants on intervals
    Int first, last;           // all pieces lie in [first,last]
};
struct Line { int number; Int height; vector<Shift> shifts; };
static int K, U;               // side of the board, positions in the table are multiples of 1/U
static vector<int> pieceEnd;   // ends of the pieces, in units 1/U
static vector<Int> endAt;      // the same in units 2^-40, rounded down
static vector<Line> lines;
static Int need;               // the threshold

// ---------------------------------------------------------------- charts and boxes (Steps 5 and 6)
struct Chart { Int a0, b0, a1, b1; bool near; int critical; };  // (1-l)(a0+b0 t) + l(a1+b1 t); near: around a critical number
struct Box { int cx, cy; Int x0, x1, y0, y1, t0, t1; };
static vector<Chart> chart;
static vector<Box> start;

static Int Rlow(Int t) { return (Int)((Big)(ONE + t) * ONE / (2 * (rootLow((Big)ONE * ONE + (Big)t * t) + 1))); }

// Eight numbers, one for each corner of a box: half[e] belongs to the slope T[e], and in it bit 0 = x part, bit 1 = y part.
typedef Int Four __attribute__((vector_size(32)));
struct Eight {
    Four half[2];
    Int& operator[](int p) { return ((Int*)half)[p]; }
    Int operator[](int p) const { return ((const Int*)half)[p]; }
};
static inline Eight each(Int a, Int b) { return Eight{{Four{a, a, a, a}, Four{b, b, b, b}}}; }  // a for the slope T[0], b for T[1]
static inline Eight ends(const Int* a) { return each(a[0], a[1]); }
static inline Eight operator+(const Eight& a, const Eight& b) { return Eight{{a.half[0] + b.half[0], a.half[1] + b.half[1]}}; }
static inline Eight operator-(const Eight& a, const Eight& b) { return Eight{{a.half[0] - b.half[0], a.half[1] - b.half[1]}}; }
static inline Eight operator+(const Eight& a, Int b) { return Eight{{a.half[0] + b, a.half[1] + b}}; }
static inline Eight operator-(const Eight& a, Int b) { return a + (-b); }
static inline Eight operator-(const Eight& a) { return Eight{{-a.half[0], -a.half[1]}}; }
static inline Eight operator*(const Eight& a, Int b) { return Eight{{a.half[0] * b, a.half[1] * b}}; }
static inline Eight operator>>(const Eight& a, int b) { return Eight{{a.half[0] >> b, a.half[1] >> b}}; }
static inline Eight smaller(const Eight& a, const Eight& b) { return Eight{{a.half[0] < b.half[0] ? a.half[0] : b.half[0], a.half[1] < b.half[1] ? a.half[1] : b.half[1]}}; }
static inline Eight larger(const Eight& a, const Eight& b) { return Eight{{a.half[0] > b.half[0] ? a.half[0] : b.half[0], a.half[1] > b.half[1] ? a.half[1] : b.half[1]}}; }
static inline Int least(const Eight& a) { Int m = a[0]; for (int p = 1; p < 8; p++) m = min(m, a[p]); return m; }
static inline Int most(const Eight& a) { return -least(-a); }
static inline Int sum(const Eight& a) { const Four h = a.half[0] + a.half[1]; return h[0] + h[1] + h[2] + h[3]; }

// True if the bound of Step 5 or 6 shows that every tile in the box claims at least the threshold.
static bool enough(const Box& b) {
    const Chart &cx = chart[b.cx], &cy = chart[b.cy];
    const Int T[2] = {b.t0, b.t1}, delta = b.t1 - b.t0;
    const bool small = b.t0 == 0;  // Step 6

    // The cones that contain the directions (1,t) and (t,1) for the whole range of slopes.
    int flat = 0, steep = 0;
    while (flat < 7 && B[flat + 1] * ONE <= T[0] * A[flat + 1]) flat++;
    while (steep < 7 && B[steep + 1] * T[1] <= A[steep + 1] * ONE) steep++;
    if (B[flat] * ONE > T[0] * A[flat] || B[flat + 1] * ONE < T[1] * A[flat + 1]) return false;
    if (A[steep] * ONE < T[1] * B[steep] || A[steep + 1] * ONE > T[0] * B[steep + 1]) return false;
    if (small && (steep != 7 || T[1] > ONE / 128 || T[1] < ONE >> 16)) return false;
    const int logarithm[5] = {0, 0, 1, 0, 2};  // the determinants below are 1, 2 or 4
    const int flatLog = 7 + logarithm[A[flat] * B[flat + 1] - B[flat] * A[flat + 1]], steepLog = 7 + logarithm[A[steep] * B[steep + 1] - B[steep] * A[steep + 1]];

    // For both ends of the range of slopes: r = sqrt(1+t^2), R, the half widths H/a, and the numbers with which the shift
    // is computed: f(1,t) = (F[flat] f1 + F[flat+1] f2) / 2^flatLog, and f(t,1)/t in the same way with s1 and s2.
    Int r[2], Rl[2], Ru[2], H[2][2][9], f1[2], f2[2], s1[2], s2[2], inverse[2] = {0, 0}, half[2] = {0, 0}, guard[2] = {0, 0}, rUp = 0;
    for (int e = 0; e < 2; e++) {
        const Int t = T[e]; const Big n = (Big)ONE * ONE + (Big)t * t;
        r[e] = (Int)rootLow(n); rUp = (Big)r[e] * r[e] == n ? r[e] : r[e] + 1;
        Rl[e] = (Int)divLow((Big)(ONE + t) * ONE, 2 * (Big)rUp); Ru[e] = (Int)divUp((Big)(ONE + t) * ONE, 2 * (Big)r[e]);
        for (int i = 1; i <= 7; i++) {
            const Int a = A[i], c = B[i], p = c * ONE - a * t, q = a * ONE - c * t, p0 = c * ONE - a * T[0], q0 = a * ONE - c * T[0];
            if ((p0 < 0 && p > 0) || (p0 > 0 && p < 0) || (q0 < 0 && q > 0) || (q0 > 0 && q < 0)) return false;  // b-at and a-bt keep their signs
            H[e][0][i] = (Int)divLow((Big)(a * ONE + c * t + abs(p)) * ONE, 2 * a * (Big)rUp);
            H[e][1][i] = (Int)divLow((Big)(c * ONE + a * t + abs(q)) * ONE, 2 * a * (Big)rUp);
        }
        f1[e] = B[flat + 1] * ONE - A[flat + 1] * t; f2[e] = A[flat] * t - B[flat] * ONE;
        if (small) { s1[e] = ONE; s2[e] = 0; continue; }  // f(t,1)/t = f(1,8)
        inverse[e] = (Int)((Big)ONE * ONE / t); half[e] = (Int)((Big)r[e] * ONE / (2 * (Big)t)); guard[e] = 16 * (inverse[e] >> 40) + 64;
        s1[e] = B[steep + 1] * ONE - A[steep + 1] * inverse[e]; s2[e] = A[steep] * inverse[e] - B[steep] * ONE;
    }

    // Corrections of Step 5. bow: the factor delta^2 / (4 t0^3) for the directions (+-t,1).
    const Big delta2 = divUp((Big)delta * delta, ONE), bend = min((Big)2 * T[1], (Big)ONE * 65 / 100 + 1);
    Int listLoss[9];
    for (int i = 1; i <= 7; i++) listLoss[i] = (Int)divUp(divUp(delta2 * bend, ONE) * LENGTH[i], (Big)800 * A[i]) + 42;
    const Int bow = small ? 0 : (Int)divUp(divUp(divUp((Big)delta * ONE, T[0]) * delta, T[0]) * ONE, (Big)4 * T[0]);
    const Int steepness = small ? 16 : max((Int)64, (16 * ONE + T[1] - 1) / T[1]);  // the constant C of Step 5
    auto loss = [&](Int a) { return a <= 0 ? 0 : (Int)((Big)a * bow >> 40) + 3; };

    // The corners: centre (X,Y), its value at t = 0 and its slope. Errors stay below 4 units.
    Eight X, Y, X0, Y0, Xs, Ys;
    for (int p = 0; p < 8; p++) {
        const Int l = p & 1 ? b.x1 : b.x0, m = p & 2 ? b.y1 : b.y0, t = T[p >> 2];
        X0[p] = (Int)unit((Big)(ONE - l) * cx.a0 + (Big)l * cx.a1); Xs[p] = (Int)unit((Big)(ONE - l) * cx.b0 + (Big)l * cx.b1); X[p] = X0[p] + (Int)unit((Big)Xs[p] * t);
        Y0[p] = (Int)unit((Big)(ONE - m) * cy.a0 + (Big)m * cy.a1); Ys[p] = (Int)unit((Big)(ONE - m) * cy.b0 + (Big)m * cy.b1); Y[p] = Y0[p] + (Int)unit((Big)Ys[p] * t);
    }

    Eight total = each(0, 0);
    const Int side = K * ONE, middle = side / 2, reach = max(Ru[0], Ru[1]) + 8, FAR = 1LL << 56;
    for (int g = 0; g < 8; g++) {  // the eight images of the tile
        const bool swapped = g & 4, flipped = g & 2;
        const Chart& cv = swapped ? cx : cy;
        Eight u = swapped ? Y : X, v = swapped ? X : Y, v0 = swapped ? X0 : Y0, vs = swapped ? Xs : Ys;  // centre (u,v)
        if (g & 1) u = -u + side;
        if (flipped) { v = -v + side; v0 = -v0 + side; vs = -vs; }
        const int kind = (swapped + (g & 1) + flipped) & 1;  // 0: normals (1,t),(-t,1);  1: normals (-1,t),(t,1)
        const int qFlat = kind, qSteep = 1 - kind;           // 0: direction (a,b), 1: direction (-a,b)
        const Int uMin = least(u), uMax = most(u), vMin = least(v), vMax = most(v), v0Min = least(v0), v0Max = most(v0);
        if (vMin - reach > middle || uMin - reach > middle) continue;
        const Int flatLoss = (Int)divUp(delta2 * (ONE / 2 + 2 * (Big)max(abs(cv.b0), abs(cv.b1))), (Big)8 * ONE) + 20;
        const int critical = cv.near ? (flipped ? K * U - cv.critical : cv.critical) : 0;
        Eight vOver = each(0, 0);  // v/t
        if (!small) for (int p = 0; p < 8; p++) vOver[p] = (Int)unit((Big)v[p] * inverse[p >> 2]);

        for (const Line& line : lines) {
            const Int h = line.height;
            if (h < vMin - reach || h > vMax + reach) continue;
            enum { INSIDE, TOP, BOTTOM } place = INSIDE;  // Step 6 only
            if (small) {
                if (cv.near) {
                    const int twice = 2 * (line.number - critical);
                    if (twice == U) place = TOP; else if (twice == -U) place = BOTTOM; else if (twice > U || twice < -U) continue;
                } else if (h - v0Min > ONE / 2 + 4 || h - v0Max < -ONE / 2 - 4) continue;
            }

            // Right and left ends of Step 4 without the shift, for the directions (+-1,t), (+-t,1) and the 14 vectors.
            const Eight d = -v + h; Eight dt, flatRight, flatLeft, steepRight, steepLeft, right1[8], right2[8], left1[8], left2[8], meets;
            for (int p = 0; p < 8; p++) dt[p] = (Int)unit((Big)d[p] * T[p >> 2]);
            const Eight mFlat = qFlat ? dt : -dt, r2 = ends(r) >> 1;
            flatRight = mFlat + r2 - flatLoss; flatLeft = mFlat - r2 + flatLoss;
            if (!small) {
                Eight over; for (int p = 0; p < 8; p++) over[p] = (Int)unit((Big)h * inverse[p >> 2]) - vOver[p];
                const Eight m = qSteep ? over : -over; steepRight = m + ends(half) - ends(guard); steepLeft = m - ends(half) + ends(guard);
                meets = ends(Rl) - larger(d, -d) - 8;
            } else if (place == INSIDE) {
                for (int p = 0; p < 8; p++) {
                    const Int d0 = qSteep ? h - v0[p] : v0[p] - h, m = qSteep ? -vs[p] : vs[p];
                    steepRight[p] = m + (Int)divLow((Big)(ONE / 2 + d0 - 4) * ONE, T[1]) - 16; steepLeft[p] = m - (Int)divLow((Big)(ONE / 2 - d0 - 4) * ONE, T[1]) + 16;
                }
                meets = each(0, 0);
            } else {
                const Eight m = qSteep ? -vs : vs, rest = each(0, (T[1] - (T[1] >> 16) - 1) / 4 - 2);  // below (r-1)/(2t)
                const bool rightEnd = !qSteep == (place == TOP);
                steepRight = rightEnd ? m + rest - 16 : each(FAR, FAR); steepLeft = rightEnd ? each(-FAR, -FAR) : m - rest + 16;
                meets = each(ONE / 2 - 9, ONE / 2 - 9 - (65 * T[1] >> 8)) + (place == TOP ? vs : -vs);  // R - |d| divided by t
            }
            for (int i = 1; i <= 7; i++) {
                const Eight m1 = (-d * B[i]) >> LOG_A[i], m2 = (d * B[i]) >> LOG_A[i], h1 = each(H[0][kind][i], H[1][kind][i]), h2 = each(H[0][1 - kind][i], H[1][1 - kind][i]);
                right1[i] = m1 + h1 - listLoss[i]; right2[i] = m2 + h2 - listLoss[i]; left1[i] = m1 + 1 - h1 + listLoss[i]; left2[i] = m2 + 1 - h2 + listLoss[i];
            }
            const bool crosses = least(meets) >= 0;  // the line meets the tile in the whole box
            const Eight cap = meets * steepness;
            const Int plus = h - v0Min + rUp / 2 + 10, minus = v0Max - h + rUp / 2 + 10;

            for (const Shift& s : line.shifts) {
                if (s.first > uMax + reach || s.last < uMin - reach) continue;
                const Int *ff = s.F[qFlat], *fs = s.F[qSteep];
                Int fFlat[2], fSteep[2];
                for (int e = 0; e < 2; e++) { fFlat[e] = (ff[flat] * f1[e] + ff[flat + 1] * f2[e]) >> flatLog; fSteep[e] = (fs[steep] * s1[e] + fs[steep + 1] * s2[e]) >> steepLog; }
                const Int f0 = (fs[steep + 1] * A[steep] - fs[steep] * A[steep + 1]) * (ONE >> steepLog);  // f(t,1) continued to t = 0
                const Int lossPlus = loss(plus + f0), lossMinus = loss(minus - f0);
                const Eight a = ends(fFlat), c = ends(fSteep);
                Eight right = smaller(ends(Rl), smaller(flatRight + (qFlat ? a : -a), steepRight + (qSteep ? c : -c) - (qSteep ? lossPlus : lossMinus)));
                Eight left = larger(-ends(Ru), larger(flatLeft + (qFlat ? a : -a), steepLeft + (qSteep ? c : -c) + (qSteep ? lossMinus : lossPlus)));
                if (!s.zero) for (int i = 1; i <= 7; i++) {
                    right = smaller(right, smaller(right1[i] - s.G[0][i], right2[i] + s.G[1][i]));
                    left = larger(left, larger(left1[i] - s.G[0][i], left2[i] + s.G[1][i]));
                }
                const Eight lo = left + u + 8, hi = right + u - 8;
                if (least(smaller(hi, -lo + middle)) < -4 * ONE) continue;  // 0 is used for the whole box; keeps the numbers below small
                for (const Piece& c : s.pieces) {
                    Eight l = smaller(hi, each(c.to, c.to)) - larger(lo, each(c.from, c.from)) - 2;
                    if (!s.zero && !crosses) l = smaller(l, cap);
                    if (sum(l) <= 0) continue;  // 0 is used for the whole box
                    for (int p = 0; p < 8; p++) total[p] += (l[p] >> 14) * c.w;  // no overflow: see Step 7
                }
            }
        }
    }
    return least(total) >= need;
}

static bool halve(const Box& b, int direction, Box& p, Box& q) {
    p = q = b;
    Int *end = direction == 0 ? &p.x1 : direction == 1 ? &p.y1 : &p.t1, *begin = direction == 0 ? &q.x0 : direction == 1 ? &q.y0 : &q.t0;
    if (*end - *begin < 8192) return false;  // no part of a box is shorter than 2^-28
    const Int mid = *begin + (*end - *begin) / 2;
    *end = *begin = mid;
    return true;
}
static bool enoughOrHalve(const Box& b, int left, int direction, size_t& count) {
    count++;
    if (enough(b)) return true;
    Box p, q;
    if (!left || !halve(b, direction, p, q)) return false;
    return enoughOrHalve(p, left - 1, (direction + 1) % 3, count) && enoughOrHalve(q, left - 1, (direction + 1) % 3, count);
}

// ---------------------------------------------------------------- reading the table
static bool readTable(const char* name, int& n, Int& tn, Int& td, Int& W, Big& mass, int& rows) {
    FILE* in = fopen(name, "r"); int nh, ns;
    if (!in || fscanf(in, "%d %d %d %d %lld", &K, &U, &nh, &ns, &W) != 5 || U % 2 || K < 2 || K > 16 || W <= 0 || W > 1 << 26) return false;
    vector<int> heights(nh); for (int& v : heights) if (fscanf(in, "%d", &v) != 1) return false;
    pieceEnd.resize(ns + 1); for (int& v : pieceEnd) if (fscanf(in, "%d", &v) != 1) return false;
    if (pieceEnd[0] != 0 || 2 * pieceEnd[ns] != K * U) return false;
    for (int i = 0; i < ns; i++) if (pieceEnd[i] >= pieceEnd[i + 1]) return false;
    for (int i = 0; i < nh; i++) if (heights[i] <= 0 || 2 * heights[i] > K * U || (i && heights[i] <= heights[i - 1])) return false;
    for (int v : pieceEnd) endAt.push_back((Int)((Big)v * ONE / U));
    for (int v : heights) lines.push_back({v, (Int)((Big)v * ONE / U), {}});
    if (fscanf(in, "%d", &rows) != 1) return false;
    mass = 0;
    for (int i = 0; i < rows; i++) {
        int line, piece, f[14]; Int w;
        if (fscanf(in, "%d %d %lld", &line, &piece, &w) != 3) return false;
        for (int& v : f) if (fscanf(in, "%d", &v) != 1 || abs(v) > 256) return false;  // |f| <= 2
        if (line < 0 || line >= nh || piece < 0 || piece >= ns || w <= 0) return false;
        mass += (Big)8 * w * (pieceEnd[piece + 1] - pieceEnd[piece]);  // in units W/U
        Shift s; s.zero = true; memset(s.F, 0, sizeof s.F); memset(s.G, 0, sizeof s.G); s.weight.assign(ns, 0);
        for (int q = 0; q < 14; q++) { const int i = q % 7 + 1; s.F[q / 7][i] = f[q]; s.G[q / 7][i] = f[q] * (ONE / 128) >> LOG_A[i]; if (f[q]) s.zero = false; }
        Shift* at = nullptr;
        for (Shift& o : lines[line].shifts) if (!memcmp(o.F, s.F, sizeof s.F)) at = &o;
        if (!at) { lines[line].shifts.push_back(s); at = &lines[line].shifts.back(); }
        at->weight[piece] += w;
    }
    if (fscanf(in, "%d %lld %lld", &n, &tn, &td) != 3 || tn <= 0 || td <= 0 || mass >= (Big)256 * W * U) return false;
    fclose(in);
    for (Line& l : lines) for (Shift& s : l.shifts) {  // write the weight as a sum of constants on intervals
        vector<Int> w = s.weight;
        for (;;) {
            int j = 0; while (j < ns && !w[j]) j++;
            if (j == ns) break;
            int e = j; Int m = w[j]; while (e < ns && w[e]) m = min(m, w[e++]);
            if (m > 8 * W) return false;
            s.pieces.push_back({endAt[j], endAt[e], m});
            for (int q = j; q < e; q++) w[q] -= m;
        }
        s.first = s.pieces[0].from; s.last = s.first;
        for (const Piece& c : s.pieces) { s.first = min(s.first, c.from); s.last = max(s.last, c.to); }
    }
    return true;
}

// ---------------------------------------------------------------- starting boxes (Steps 5 and 6)
static Int slope20(double t) { return (Int)llround(t * 1048576) * (ONE >> 20); }
// A line a + b t below R on [t0,t1]. R is concave, so the ends decide.
static bool wall(Int t0, Int t1, Int& a, Int& b) {
    const Big r0 = t0 ? Rlow(t0) : ONE / 2, r1 = Rlow(t1);
    b = (Int)divLow((r1 - r0) * ONE, t1 - t0) - 1; a = t0 ? (Int)(r0 - divUp((Big)b * t0, ONE)) - 2 : ONE / 2;
    return a + divUp((Big)b * t0, ONE) <= r0 && a + divUp((Big)b * t1, ONE) <= r1;
}
static bool makeStart() {
    const Int tau = ONE / 128, middle = (Int)K * ONE / 2;
    vector<Int> t; for (double s = 1. / 128; s < 1 - 1e-12; s *= 1.12) t.push_back(slope20(s));
    const Int marks[4] = {ONE / 8, ONE / 4, ONE / 2, ONE};
    for (Int m : marks) t.push_back(m);
    sort(t.begin(), t.end());
    vector<Int> cut;
    for (Int s : t) {
        const bool m = find(marks, marks + 4, s) != marks + 4;
        if (cut.empty() || (s - cut.back()) * 50 > s || m) { if (!cut.empty() && m && (s - cut.back()) * 50 < s) cut.back() = s; else cut.push_back(s); }
    }
    if (cut[0] != tau || cut.back() != ONE) return false;
    for (size_t i = 0; i + 1 < cut.size(); i++) {  // slopes from 1/128 to 1
        Int a, b; if (cut[i + 1] <= cut[i] || !wall(cut[i], cut[i + 1], a, b)) return false;
        chart.push_back({a, b, middle, 0, false, 0}); const int c = chart.size() - 1;
        for (Int u = 0; u < 8; u++) for (Int v = 0; v < 8; v++) start.push_back({c, c, u * (ONE / 8), (u + 1) * (ONE / 8), v * (ONE / 8), (v + 1) * (ONE / 8), cut[i], cut[i + 1]});
    }
    vector<int> crit = {U / 2, K * U / 2};  // critical numbers
    auto add = [&](int v) { for (int s : {-1, 1}) for (int c : {v + s * U / 2, K * U - v - s * U / 2}) if (2 * c >= U && 2 * c <= K * U) crit.push_back(c); };
    for (const Line& l : lines) add(l.number);
    for (int v : pieceEnd) add(v);
    sort(crit.begin(), crit.end()); crit.erase(unique(crit.begin(), crit.end()), crit.end());
    vector<Int> small = {0, ONE / 4096};
    for (int i = 1; i <= 20; i++) small.push_back(i == 20 ? tau : slope20(exp(log(1. / 4096) + (log(1. / 128) - log(1. / 4096)) * i / 20)));
    for (size_t i = 0; i + 1 < small.size(); i++) if (small[i] >= small[i + 1]) return false;
    for (size_t q = 0; q < small.size(); q++) {  // next to the wall in short ranges of slopes, elsewhere (0,1/128] in one piece
        const bool whole = q + 1 == small.size(); const Int t0 = whole ? 0 : small[q], t1 = whole ? tau : small[q + 1];
        Int a, b; if (!wall(t0, t1, a, b)) return false;
        const int first = chart.size();
        for (size_t i = 0; i < crit.size(); i++) {
            const Int c = (Int)((Big)crit[i] * ONE / U); const bool w = 2 * crit[i] == U;
            chart.push_back({w ? a : c, w ? b : -2 * ONE, c, 2 * crit[i] == K * U ? 0 : 2 * ONE, true, crit[i]});
            if (i + 1 < crit.size()) { const Int d = (Int)((Big)crit[i + 1] * ONE / U); if (d - c < 4 * tau) return false; chart.push_back({c, 2 * ONE, d, -2 * ONE, false, 0}); }
        }
        const int last = chart.size();
        for (int p = first; p < last; p++) for (int r = first; r < last; r++) if ((p == first || r == first) != whole) start.push_back({p, r, 0, ONE, 0, ONE, t0, t1});
    }
    return true;
}

int main(int argc, char** argv) {
    if (argc < 4) { printf("verify table tree threads\n"); return 1; }
    int n, rows; Int tn, td, W; Big mass;
    if (!readTable(argv[1], n, tn, td, W, mass, rows)) { printf("the table cannot be read\n"); return 1; }
    need = (Int)divUp((Big)W * tn, td) << 26;
    const bool below = mass * td < (Big)n * W * tn * U;
    printf("side %d, %d rows, total weight %.9f, threshold %.9f, quotient %.9f is %s %d\n", K, rows, (double)mass / U / W, (double)tn / td, (double)mass / U / W * td / tn, below ? "below" : "NOT below", n);
    if (!below) return 2;
    if (!makeStart()) { printf("the starting boxes cannot be made\n"); return 3; }

    vector<Box> last;  // Step 7
    {
        vector<unsigned char> mark; FILE* in = fopen(argv[2], "rb"); if (!in) { printf("no tree\n"); return 4; }
        for (int c; (c = fgetc(in)) != EOF;) for (int i = 0; i < 4; i++) mark.push_back(c >> 2 * i & 3);
        fclose(in);
        size_t at = 0; vector<Box> todo;
        for (const Box& s : start) for (todo = {s}; !todo.empty();) {
            const Box b = todo.back(); todo.pop_back(); Box p, q;
            if (at >= mark.size()) { printf("the tree is too short\n"); return 4; }
            const int m = mark[at++];
            if (m == 3) last.push_back(b); else { if (!halve(b, m, p, q)) { printf("a box is too small\n"); return 4; } todo.push_back(q); todo.push_back(p); }
        }
        if (mark.size() - at > 3) { printf("the tree is too long\n"); return 4; }
    }
    printf("%zu starting boxes, %zu last boxes\n", start.size(), last.size()); fflush(stdout);

    const auto begin = chrono::steady_clock::now();
    atomic<size_t> next(0), failed(0), more(0); vector<thread> pool; const size_t N = last.size();
    for (int i = 0; i < max(1, atoi(argv[3])); i++) pool.emplace_back([&] {
        for (size_t q; (q = next++) < N;) { size_t count = 0; if (!enoughOrHalve(last[q], 12, 0, count)) failed++; more += count - 1; }
    });
    for (thread& t : pool) t.join();
    printf("%zu boxes tested, %zu more after halving, %zu failed, %.0f s\n", N, (size_t)more, (size_t)failed, chrono::duration<double>(chrono::steady_clock::now() - begin).count());
    if (failed) { printf("NOT PROVED\n"); return 5; }
    printf("PROVED: %d unit squares do not fit in a square of side below %d\n", n, K);
    return 0;
}
