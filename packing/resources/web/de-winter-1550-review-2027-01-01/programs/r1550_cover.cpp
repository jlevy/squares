// r1550_cover.cpp: r1537_cover.cpp of the stage 4 review of issue 1537, with one rule of its search
// changed for the stage 4 review of issue 1550. The bound for a box (eval_box and everything it calls),
// the reader, the mass check, the root boxes and the rounding are the lines of r1537_cover.cpp, unchanged.
// What differs, all of it marked "r1550":
//   * on a box whose range of slope does not reach 0, rule 1 of the choice of axis is open only to an axis
//     at most ASPECT (1024) times thinner than the widest, so that a box is not halved in two axes for ever
//     while the third stays whole;
//   * the option --aspect, which sets ASPECT;
//   * the program's name in what it prints.
// The search does not bear on soundness: every leaf is certified by eval_box alone, and the two halves
// of a box contain it. The text below is that of r1537_cover.cpp.
//
// A second decision of the two inequalities of a table of shifted directional selectors: its mass, and
// its coverage.
//
// Decided, for the table in WITNESS.json with n, side L and threshold theta:
//   mass      8 * sum of weight * (b - a) over the rows < n * theta, in exact integers;
//   coverage  every unit square with centre (x, y) in [R(t), L/2]^2 and slope t = tan(angle)
//             in (0, 1], R(t) = (1 + t) / (2 sqrt(1 + t^2)), claims weight at least theta from
//             the rows and their eight images.
// Exit 0 only if both are proved. Exit 1: not proved. Exit 2 or 3: the input or the build is refused.
//
// Written for this review from the definition of a claim (see r1537_claim.py, the point evaluator
// of the review of issue 1526, which this program is tested against) and from the derivation in
// the packet's README. It shares no code with the reporter's selector-verify. Its author had read
// the reporter's proof text and verifier, so it is not clean-room. What it shares with them is
// mathematics: the reduction of a claim to 18 directions; that a sum of bounds, each concave in
// position for a fixed slope and concave in the slope along a line, is least at a corner of a box
// whose edges are lines in the slope; that the condition at the vertical axis can be replaced by
// min(length, k * margin); and cells at small slope that follow the lines through the critical
// coordinates. What differs:
//   * arithmetic: binary64 with every operation rounded outward (the processor's rounding mode is
//     set upward once; lower bounds are computed as negated upward results), where the reporter
//     uses 128-bit integers at scale 2^40;
//   * curvature in the slope: enclosures of the exact second derivatives over the box's range of
//     slope, by interval evaluation, where the reporter uses closed constants;
//   * the 1/t terms of the steep edge normal: evaluated exactly where concave along a corner path,
//     bounded by a tangent line where convex (three tangent points offered), and given a curvature
//     penalty only where the sign is not decided; on the range that reaches t = 0 the same three
//     cases with the limit at t = 0, where the reporter uses two affine minorants;
//   * the factor k of the margin: four values offered for each piece, mixed with weights that sum
//     to at most 1, where the reporter fixes one;
//   * boxes: edges are lines in t given by their positions at the two ends of the range of slope;
//     the wall x >= R(t) is cut by the chord of R, recomputed for every box;
//   * root boxes: fans through the critical coordinates on every range of slope up to 1/8, a grid
//     of 8 by 8 above;
//   * search: all three axes are tried for every box that fails, and one chosen by the gain.
//
// Build: g++ -std=c++17 -O2 -frounding-math -ffp-contract=off -o r1537_cover r1537_cover.cpp
// Run:   r1537_cover cover WITNESS.json [--slab K] [--root I] [--at X Y T] [--max-depth N]
//                                        [--max-fail N] [--first] [--grid] [--progress]
//        r1537_cover boxes WITNESS.json < lines of ten numbers
//        r1537_cover box WITNESS.json t0 t1 xlo0 xlo1 xhi0 xhi1 ylo0 ylo1 yhi0 yhi1
//        r1537_cover selftest
// --slab, --root and --at make partial runs and say so; --first stops at the first range of slope
// that fails; --grid uses the 8 by 8 grid on every range with t0 > 0.
#include <algorithm>
#include <cfenv>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <limits>
#include <map>
#include <string>
#include <vector>

#pragma STDC FENV_ACCESS ON

static const double INF = std::numeric_limits<double>::infinity();

// ---- directed operations; the rounding mode is FE_UPWARD throughout ----------------------
static inline double addU(double a, double b) { return a + b; }
static inline double addD(double a, double b) { return -((-a) - b); }
static inline double subU(double a, double b) { return a - b; }
static inline double subD(double a, double b) { return -(b - a); }
static inline double mulU(double a, double b) { return a * b; }
static inline double mulD(double a, double b) { return -((-a) * b); }
static inline double divU(double a, double b) { return a / b; }
static inline double divD(double a, double b) { return -((-a) / b); }
static inline double sqrtU(double a) { return std::sqrt(a); }
static inline double sqrtD(double a) {
  double s = std::sqrt(a);
  if (mulU(s, s) == a && mulD(s, s) == a) return s;
  return std::nextafter(s, 0.0);
}

struct I {
  double lo, hi;
  I() : lo(0), hi(0) {}
  I(double v) : lo(v), hi(v) {}
  I(double l, double h) : lo(l), hi(h) {}
};
static inline I operator+(I a, I b) { return I(addD(a.lo, b.lo), addU(a.hi, b.hi)); }
static inline I operator-(I a, I b) { return I(subD(a.lo, b.hi), subU(a.hi, b.lo)); }
static inline I operator-(I a) { return I(-a.hi, -a.lo); }
static inline I operator*(I a, I b) {
  double l = std::min(std::min(mulD(a.lo, b.lo), mulD(a.lo, b.hi)), std::min(mulD(a.hi, b.lo), mulD(a.hi, b.hi)));
  double h = std::max(std::max(mulU(a.lo, b.lo), mulU(a.lo, b.hi)), std::max(mulU(a.hi, b.lo), mulU(a.hi, b.hi)));
  return I(l, h);
}
// division by an interval that is strictly positive
static inline I operator/(I a, I b) {
  if (!(b.lo > 0)) return I(-INF, INF);
  double l = std::min(divD(a.lo, b.lo), divD(a.lo, b.hi));
  double h = std::max(divU(a.hi, b.lo), divU(a.hi, b.hi));
  return I(l, h);
}
static inline I sqrtI(I a) { return I(sqrtD(a.lo), sqrtU(a.hi)); }
static inline I hull(I a, I b) { return I(std::min(a.lo, b.lo), std::max(a.hi, b.hi)); }

// ---- the table ---------------------------------------------------------------------------
static const int RP[14] = {8, 4, 2, 1, 1, 1, 1, -8, -4, -2, -1, -1, -1, -1};
static const int RQ[14] = {1, 1, 1, 1, 2, 4, 8, 1, 1, 1, 1, 2, 4, 8};
static const double TB[5] = {0.0, 0.125, 0.25, 0.5, 1.0};

struct Row {
  double h, a, b, w;
  bool zero;
  double B[14];         // (h q + f(v)) / p for the 14 vectors v = (p, q)
  double f1[2][4][2];   // f((1, eps t)) = c0 + c1 t on each of the four ranges of t; index 0: eps=+1, 1: eps=-1
  double f2[2][4][2];   // f((-eps t, 1)) = c0 + c1 t
};

struct Table {
  long n = 0;
  I side;
  double thetaU = 0;
  std::vector<Row> rows;  // sorted by h
  // the mass, in integers: eight images of the rows weigh 8 * msum / mden, to be compared with n * tn / td
  __int128 msum = 0, mden = 1;
  long long tn = 1, td = 1;
};

// minimal JSON reader: objects, arrays, integers, strings
struct J {
  enum { OBJ, ARR, INT, STR } kind = INT;
  long long num = 0;
  std::string str;
  std::vector<J> arr;
  std::vector<std::pair<std::string, J>> obj;
  const J* get(const char* k) const {
    const J* found = nullptr;
    for (auto& kv : obj)
      if (kv.first == k) {
        if (found) { fprintf(stderr, "duplicate key %s\n", k); exit(2); }
        found = &kv.second;
      }
    if (!found) { fprintf(stderr, "missing key %s\n", k); exit(2); }
    return found;
  }
};
static void skipws(const std::string& s, size_t& i) {
  while (i < s.size() && (s[i] == ' ' || s[i] == '\n' || s[i] == '\r' || s[i] == '\t')) i++;
}
static J parse(const std::string& s, size_t& i) {
  skipws(s, i);
  J j;
  if (i >= s.size()) { fprintf(stderr, "json: unexpected end\n"); exit(2); }
  if (s[i] == '{') {
    j.kind = J::OBJ; i++; skipws(s, i);
    if (s[i] == '}') { i++; return j; }
    for (;;) {
      skipws(s, i);
      J k = parse(s, i);
      if (k.kind != J::STR) { fprintf(stderr, "json: key\n"); exit(2); }
      skipws(s, i);
      if (s[i] != ':') { fprintf(stderr, "json: colon\n"); exit(2); }
      i++;
      j.obj.push_back({k.str, parse(s, i)});
      skipws(s, i);
      if (s[i] == ',') { i++; continue; }
      if (s[i] == '}') { i++; return j; }
      fprintf(stderr, "json: object\n"); exit(2);
    }
  }
  if (s[i] == '[') {
    j.kind = J::ARR; i++; skipws(s, i);
    if (s[i] == ']') { i++; return j; }
    for (;;) {
      j.arr.push_back(parse(s, i));
      skipws(s, i);
      if (s[i] == ',') { i++; continue; }
      if (s[i] == ']') { i++; return j; }
      fprintf(stderr, "json: array\n"); exit(2);
    }
  }
  if (s[i] == '"') {
    j.kind = J::STR; i++;
    while (i < s.size() && s[i] != '"') {
      if (s[i] == '\\') { fprintf(stderr, "json: escape not supported\n"); exit(2); }
      j.str.push_back(s[i++]);
    }
    i++;
    return j;
  }
  size_t st = i;
  if (s[i] == '-') i++;
  while (i < s.size() && s[i] >= '0' && s[i] <= '9') i++;
  if (i == st || (i < s.size() && (s[i] == '.' || s[i] == 'e' || s[i] == 'E'))) { fprintf(stderr, "json: only integers are read\n"); exit(2); }
  if (i - st > 15) { fprintf(stderr, "json: integer too long\n"); exit(2); }
  j.kind = J::INT;
  j.num = atoll(s.substr(st, i - st).c_str());
  return j;
}
static long long geti(const J& o, const char* k) {
  const J* v = o.get(k);
  if (v->kind != J::INT) { fprintf(stderr, "key %s is not an integer\n", k); exit(2); }
  return v->num;
}
static bool pow2(long long d) { return d > 0 && (d & (d - 1)) == 0 && d <= (1LL << 40); }

static Table load(const char* path) {
  FILE* f = fopen(path, "rb");
  if (!f) { fprintf(stderr, "cannot open %s\n", path); exit(2); }
  std::string s;
  char buf[65536];
  size_t k;
  while ((k = fread(buf, 1, sizeof buf, f)) > 0) s.append(buf, k);
  fclose(f);
  size_t i = 0;
  J w = parse(s, i);
  skipws(s, i);
  if (i != s.size() || w.kind != J::OBJ) { fprintf(stderr, "json: trailing data\n"); exit(2); }
  Table T;
  T.n = geti(w, "n");
  long long sn = geti(w, "side_num"), sd = geti(w, "side_den"), tn = geti(w, "threshold_num"), td = geti(w, "threshold_den");
  long long cd = geti(w, "coord_denom"), wd = geti(w, "weight_denom"), fd = geti(w, "shift_denom");
  if (!pow2(sd) || !pow2(cd) || !pow2(wd) || !pow2(fd)) {
    fprintf(stderr, "REFUSED: this checker reads only tables whose side, coordinate, weight and shift denominators are powers of two\n");
    exit(2);
  }
  if (sn <= 0 || sn >= (1LL << 40) || tn <= 0 || td <= 0 || tn >= (1LL << 20) || td >= (1LL << 20) || T.n <= 0 || T.n >= (1L << 20)) {
    fprintf(stderr, "REFUSED: header out of range\n"); exit(2);
  }
  T.tn = tn; T.td = td;
  T.mden = (__int128)wd * (__int128)cd;
  std::feclearexcept(FE_ALL_EXCEPT);
  T.side = I((double)sn / (double)sd);
  T.thetaU = divU((double)tn, (double)td);
  bool inexact_theta = std::fetestexcept(FE_INEXACT) != 0;
  (void)inexact_theta;  // thetaU is rounded up: safe
  std::feclearexcept(FE_ALL_EXCEPT);
  T.side = I((double)sn / (double)sd);
  const J* segs = w.get("segments");
  if (segs->kind != J::ARR || segs->arr.empty() || segs->arr.size() >= (1u << 16)) { fprintf(stderr, "REFUSED: no rows, or too many\n"); exit(2); }
  for (const J& sg : segs->arr) {
    if (sg.kind != J::OBJ) { fprintf(stderr, "REFUSED: row is not an object\n"); exit(2); }
    long long hn = geti(sg, "h_num"), an = geti(sg, "a_num"), bn = geti(sg, "b_num"), wn = geti(sg, "weight_num");
    const J* fp = sg.get("f_pos");
    const J* fn = sg.get("f_neg");
    if (fp->kind != J::ARR || fn->kind != J::ARR || fp->arr.size() != 7 || fn->arr.size() != 7) { fprintf(stderr, "REFUSED: shift lists\n"); exit(2); }
    long long lim = 1LL << 31;
    if (std::llabs(hn) >= lim || std::llabs(an) >= lim || std::llabs(bn) >= lim || wn < 0 || wn >= (1LL << 40) || !(an < bn)) {
      fprintf(stderr, "REFUSED: row out of range (negative weight, empty interval or large number)\n"); exit(2);
    }
    T.msum += (__int128)wn * (__int128)(bn - an);  // below 2^72 a row, 2^88 in all
    Row r;
    r.h = (double)hn / (double)cd; r.a = (double)an / (double)cd; r.b = (double)bn / (double)cd; r.w = (double)wn / (double)wd;
    double fpos[7], fneg[7];
    r.zero = true;
    for (int q = 0; q < 7; q++) {
      if (fp->arr[q].kind != J::INT || fn->arr[q].kind != J::INT) { fprintf(stderr, "REFUSED: shift value\n"); exit(2); }
      if (std::llabs(fp->arr[q].num) >= lim || std::llabs(fn->arr[q].num) >= lim) { fprintf(stderr, "REFUSED: shift value\n"); exit(2); }
      fpos[q] = (double)fp->arr[q].num / (double)fd;
      fneg[q] = (double)fn->arr[q].num / (double)fd;
      if (fp->arr[q].num != 0 || fn->arr[q].num != 0) r.zero = false;
    }
    for (int v = 0; v < 14; v++) {
      double fv = v < 7 ? fpos[v] : fneg[v - 7];
      r.B[v] = (r.h * RQ[v] + fv) / RP[v];
    }
    // values of f((1, eps t)) and f((-eps t, 1)) at t = 0, 1/8, 1/4, 1/2, 1
    double n1[2][5] = {{0, fpos[0] / 8, fpos[1] / 4, fpos[2] / 2, fpos[3]}, {0, -fneg[0] / 8, -fneg[1] / 4, -fneg[2] / 2, -fneg[3]}};
    double n2[2][5] = {{0, fneg[6] / 8, fneg[5] / 4, fneg[4] / 2, fneg[3]}, {0, fpos[6] / 8, fpos[5] / 4, fpos[4] / 2, fpos[3]}};
    for (int e = 0; e < 2; e++)
      for (int sc = 0; sc < 4; sc++) {
        double c1 = (n1[e][sc + 1] - n1[e][sc]) / (TB[sc + 1] - TB[sc]);
        r.f1[e][sc][1] = c1; r.f1[e][sc][0] = n1[e][sc] - c1 * TB[sc];
        double d1 = (n2[e][sc + 1] - n2[e][sc]) / (TB[sc + 1] - TB[sc]);
        r.f2[e][sc][1] = d1; r.f2[e][sc][0] = n2[e][sc] - d1 * TB[sc];
      }
    T.rows.push_back(r);
  }
  if (std::fetestexcept(FE_INEXACT | FE_OVERFLOW | FE_INVALID | FE_DIVBYZERO)) {
    fprintf(stderr, "REFUSED: a constant of the table is not exact in binary64\n"); exit(2);
  }
  std::sort(T.rows.begin(), T.rows.end(), [](const Row& x, const Row& y) { return x.h < y.h; });
  return T;
}

// ---- boxes -------------------------------------------------------------------------------
struct Box {
  double t0, t1;
  double x[2][2];  // x[side][node]: side 0 = low edge, 1 = high edge; node 0 = at t0, 1 = at t1
  double y[2][2];
};

static const int GSRC[8][2] = {{0, 1}, {0, 1}, {0, 1}, {0, 1}, {1, 0}, {1, 0}, {1, 0}, {1, 0}};  // which coordinate gives cx, cy
static const int GNEG[8][2] = {{0, 0}, {1, 0}, {0, 1}, {1, 1}, {0, 0}, {1, 0}, {0, 1}, {1, 1}};  // 1: L minus the coordinate
static const int GEPS[8] = {1, -1, -1, 1, -1, 1, 1, -1};

// The condition at the vertical axis, |h - cy| <= R(t), bounds no X: a tile either meets the row's height or
// not. With m = R(t) -+ (h - cy) the two margins, a piece of a shifted row is bounded by
// min(length, k(t) m+, k(t) m-) for any k(t) >= 0: where a margin is negative the tile claims nothing and the
// bound is negative, and where both are nonnegative the bound is at most the length. k is KMEET / t1 on a box
// with t0 > 0, and KMEET / t on a box that reaches t = 0, where m / t is taken as rho(t) +- Dy + M0 / t.
static const double KMEET = 1048576.0;
static const double DISCARDED = 1e300;

struct Mixed { double v[8]; int grp; };
// factors offered for the margin at the vertical axis: over t1 on a box with t0 > 0, over t on one that reaches 0
static const int NKM = 4;
static const double KM[NKM] = {KMEET, 4096.0, 256.0, 16.0};

static int sector_of(double t0, double t1) {
  for (int s = 0; s < 4; s++)
    if (TB[s] <= t0 && t1 <= TB[s + 1]) return s;
  return -1;
}

static double Rdown(double t) { return divD(addD(1.0, t), mulU(2.0, sqrtU(addU(1.0, mulU(t, t))))); }

// A lower bound for the claim of every tile of the box that lies in the domain.
// Returns DISCARDED if the box has no point of the domain.
static double eval_box(const Table& T, const Box& bx0, long* npieces = nullptr) {
  Box bx = bx0;
  const double t0 = bx.t0, t1 = bx.t1;
  if (!(t0 >= 0) || !(t1 > t0) || !(t1 <= 1.0)) return -INF;
  const int sc = sector_of(t0, t1);
  if (sc < 0) return -INF;
  // the wall: x >= R(t) and y >= R(t); R is concave, so the chord through lower bounds of R at the ends is below R
  const double w0 = Rdown(t0), w1 = Rdown(t1);
  for (int ax = 0; ax < 2; ax++) {
    double (*e)[2] = ax == 0 ? bx.x : bx.y;
    if (e[1][0] < w0 && e[1][1] < w1) return DISCARDED;
    if (w0 > e[0][0] || w1 > e[0][1]) { e[0][0] = w0; e[0][1] = w1; }
  }
  const double te[2] = {t0, t1};
  const I dtI = I(t1) - I(t0);
  const double dt = subU(t1, t0);
  const double dt2o8 = mulU(mulU(dt, dt), 0.125);
  I rI[2], RI[2], gI[2];
  for (int e = 0; e < 2; e++) {
    I t(te[e]);
    rI[e] = sqrtI(I(1.0) + t * t);
    RI[e] = (I(1.0) + t) / (I(2.0) * rI[e]);
    gI[e] = t / (I(2.0) * (I(1.0) + rI[e]));
  }
  // rho(t) = (R(t) - 1/2) / t = (1 + r - t) / (2 r (1 + r)); rho(0) = 1/2
  I rhoI[2];
  for (int e = 0; e < 2; e++) rhoI[e] = (I(1.0) + rI[e] - I(te[e])) / (I(2.0) * rI[e] * (I(1.0) + rI[e]));
  const I tT(t0, t1);
  const I rT(rI[0].lo, rI[1].hi);
  const I r3 = rT * rT * rT, r5 = r3 * rT * rT;
  const I rpp = I(1.0) / r3;  // r'' = (1 + t^2)^(-3/2)
  // tangent points for the convex 1/t terms: 1/t >= 2/p - t/p^2 for all t > 0 and any p > 0. Three are
  // offered on a box with t0 > 0 and one on a box that reaches 0; the choice among them is made per piece
  // and per corner path, and any choice is valid. tanF[0] is the tangent at t1.
  const int ntan = t0 > 0.0 ? 3 : 1;
  const double pts[3] = {t1, t0 > 0.0 ? std::sqrt(t0 * t1) : t1, t0 > 0.0 ? t0 : t1};
  I tanF[3][2];
  for (int k = 0; k < 3; k++) {
    const I tanA = I(2.0) / I(pts[k]), tanB = I(1.0) / (I(pts[k]) * I(pts[k]));
    for (int e = 0; e < 2; e++) tanF[k][e] = tanA - I(te[e]) * tanB;
  }
  const double t0cubeD = mulD(mulD(t0, t0), t0);
  // On a box that reaches t = 0 the margins are divided by t, which needs rho concave on the range: the
  // numerator of rho'' is N(t) below and its denominator is positive; N is enclosed over the range.
  bool rho_concave = false;
  if (t0 == 0.0) {
    const I t2 = tT * tT, t3 = t2 * tT, t4 = t2 * t2, t5 = t4 * tT;
    const I N = I(-2.0) * t5 + I(2.0) * t4 * rT + I(6.0) * t4 + I(4.0) * t3 + I(7.0) * t2 * rT + I(5.0) * t2 + I(9.0) * tT * rT + I(9.0) * tT -
                I(4.0) * rT - I(4.0);
    rho_concave = N.hi <= 0;
  }

  double sums[8];
  for (int c = 0; c < 8; c++) sums[c] = 0.0;
  std::vector<Mixed> mixed;
  int ngroups = 0;
  long pieces = 0;
  const I L = T.side;

  for (int g = 0; g < 8; g++) {
    const int eps = GEPS[g];
    const int ei = eps > 0 ? 0 : 1;
    I cx[4][2], cy[4][2], Dy[4];
    double cxmin = INF, cxmax = -INF, cymin = INF, cymax = -INF;
    for (int j = 0; j < 4; j++) {
      const int jx = j & 1, jy = j >> 1;
      for (int e = 0; e < 2; e++) {
        I px(bx.x[jx][e]), py(bx.y[jy][e]);
        I src[2] = {px, py};
        I a = src[GSRC[g][0]], b = src[GSRC[g][1]];
        cx[j][e] = GNEG[g][0] ? L - a : a;
        cy[j][e] = GNEG[g][1] ? L - b : b;
        cxmin = std::min(cxmin, cx[j][e].lo); cxmax = std::max(cxmax, cx[j][e].hi);
        cymin = std::min(cymin, cy[j][e].lo); cymax = std::max(cymax, cy[j][e].hi);
      }
      Dy[j] = (cy[j][1] - cy[j][0]) / dtI;
    }
    // row-independent parts
    double baseU[14][8], baseL[14][8];
    bool rays_ok = true;
    for (int v = 0; v < 14; v++) {
      const double p = RP[v], q = RQ[v];
      // |p + eps t q| + |q - eps t p| = h0 + h1 t on the range of slope; signs taken at the middle of the range
      const double tm = 0.5 * (TB[sc] + TB[sc + 1]);
      const double s1 = (p + eps * tm * q) >= 0 ? 1.0 : -1.0, s2 = (q - eps * tm * p) >= 0 ? 1.0 : -1.0;
      // checked at both ends of the box's range, rounded down: both forms are linear in t
      for (int e = 0; e < 2; e++) {
        I f1v = I(s1) * (I(p) + I((double)eps) * I(te[e]) * I(q));
        I f2v = I(s2) * (I(q) - I((double)eps) * I(te[e]) * I(p));
        if (!(f1v.lo >= 0) || !(f2v.lo >= 0)) rays_ok = false;
      }
      const double h0 = s1 * p + s2 * q, h1 = eps * (s1 * q - s2 * p);
      const double ap = std::fabs(p);
      // H'' = (h0 (2 t^2 - 1) - 3 h1 t) / (2 r^5)
      const I Hpp = (I(h0) * (I(2.0) * tT * tT - I(1.0)) - I(3.0 * h1) * tT) / (I(2.0) * r5);
      const double pen = mulU(divU(std::max(0.0, Hpp.hi), ap), dt2o8);
      const I qp(q / p);
      for (int e = 0; e < 2; e++) {
        const I He = (I(h0) + I(h1) * I(te[e])) / (I(2.0) * rI[e]) / I(ap);
        for (int j = 0; j < 4; j++) {
          const I base = cx[j][e] + cy[j][e] * qp;
          baseU[v][j * 2 + e] = subD((base + He).lo, pen);
          baseL[v][j * 2 + e] = addU((base - He).hi, pen);
        }
      }
    }
    double cfu = 0, cfl = 0;
    for (int j = 0; j < 4; j++) {
      const I a = I(2.0 * eps) * Dy[j];
      cfu = std::max(cfu, (a + rpp * I(0.5)).hi);
      cfl = std::max(cfl, (-a + rpp * I(0.5)).hi);
    }
    const double penFU = mulU(cfu, dt2o8), penFL = mulU(cfl, dt2o8);
    double flatU[8], flatL[8], axU[8], axL[8], mP[8], mM[8];
    for (int j = 0; j < 4; j++)
      for (int e = 0; e < 2; e++) {
        const int c = j * 2 + e;
        const I base = cx[j][e] + I((double)eps) * I(te[e]) * cy[j][e];
        flatU[c] = subD((base + rI[e] * I(0.5)).lo, penFU);
        flatL[c] = addU((base - rI[e] * I(0.5)).hi, penFL);
        axU[c] = (cx[j][e] + RI[e]).lo;
        axL[c] = (cx[j][e] - RI[e]).hi;
        mP[c] = (RI[e] + cy[j][e]).lo;
        mM[c] = (RI[e] - cy[j][e]).lo;
      }
    // rows near the image
    auto lo_it = std::lower_bound(T.rows.begin(), T.rows.end(), cymin - 0.72, [](const Row& r, double v) { return r.h < v; });
    for (auto it = lo_it; it != T.rows.end() && it->h <= cymax + 0.72; ++it) {
      const Row& r = *it;
      if (r.b < cxmin - 0.72 || r.a > cxmax + 0.72) continue;
      pieces++;
      const double f10 = r.f1[ei][sc][0], f11 = r.f1[ei][sc][1], f20 = r.f2[ei][sc][0], f21 = r.f2[ei][sc][1];
      I rowFlat[2], F2e[2];
      for (int e = 0; e < 2; e++) {
        rowFlat[e] = I((double)eps) * I(te[e]) * I(r.h) + I(f10) + I(f11) * I(te[e]);
        F2e[e] = I(f20) + I(f21) * I(te[e]);
      }
      // the steep normal: X in cx + D1 + D0/t +- g, with D(t) = eps (h - cy(t) + F2(t)) +- 1/2 = D0 + D1 t along
      // a corner path. D0/t is concave where D0 <= 0 and convex where D0 >= 0; each corner path is treated by
      // the sign of its own D0.
      I DU[4][2], D1[4], D0U[4];
      for (int j = 0; j < 4; j++) {
        for (int e = 0; e < 2; e++) DU[j][e] = I((double)eps) * (I(r.h) - cy[j][e] + F2e[e]) + I(0.5);
        D1[j] = I((double)eps) * (I(f21) - Dy[j]);
        D0U[j] = t0 == 0.0 ? DU[j][0] : DU[j][0] - D1[j] * I(t0);
      }
      // margins at the vertical axis on a box that reaches t = 0: M0 = m(0) at the four corners
      I M0P[4], M0M[4];
      bool mpNonPos = true, mpNonNeg = true, mmNonPos = true, mmNonNeg = true;
      if (!r.zero && t0 == 0.0)
        for (int j = 0; j < 4; j++) {
          M0P[j] = I(0.5) + cy[j][0] - I(r.h);
          M0M[j] = I(0.5) - cy[j][0] + I(r.h);
          if (!(M0P[j].hi <= 0)) mpNonPos = false;
          if (!(M0P[j].lo >= 0)) mpNonNeg = false;
          if (!(M0M[j].hi <= 0)) mmNonPos = false;
          if (!(M0M[j].lo >= 0)) mmNonNeg = false;
        }
      double lenv[8], mq[8];
      for (int j = 0; j < 4; j++) {
        // every bound but the steep normal's, at the two ends of the corner path
        double Uo[2], Lw[2];
        for (int e = 0; e < 2; e++) {
          const int c = j * 2 + e;
          double U = std::min(r.b, subD(flatU[c], rowFlat[e].hi));
          double Lo = std::max(r.a, subU(flatL[c], rowFlat[e].lo));
          if (!r.zero) {
            if (!rays_ok) { U = -INF; }
            U = std::min(U, axU[c]);
            Lo = std::max(Lo, axL[c]);
            for (int v = 0; v < 14; v++) {
              U = std::min(U, subD(baseU[v][c], r.B[v]));
              Lo = std::max(Lo, subU(baseL[v][c], r.B[v]));
            }
          }
          Uo[e] = U; Lw[e] = Lo;
        }
        // steep, upper end
        double su[2], sl[2];
        const I d0u = D0U[j], d0l = D0U[j] - I(1.0);
        if (d0u.hi <= 0) {
          for (int e = 0; e < 2; e++) {
            if (te[e] > 0) su[e] = (cx[j][e] + DU[j][e] / I(te[e]) + gI[e]).lo;
            else if (d0u.lo == 0 && d0u.hi == 0) su[e] = (cx[j][e] + D1[j]).lo;
            else su[e] = -INF;
          }
        } else if (d0u.lo >= 0) {
          double bs = -INF, bsum = -INF;
          for (int k = 0; k < ntan; k++) {
            double v[2];
            for (int e = 0; e < 2; e++) v[e] = (cx[j][e] + D1[j] + d0u * tanF[k][e] + gI[e]).lo;
            const double sc0 = std::min(std::min(Uo[0], v[0]), std::min(Uo[1], v[1])), sm = std::min(Uo[0], v[0]) + std::min(Uo[1], v[1]);
            if (k == 0 || sc0 > bs || (sc0 == bs && sm > bsum)) { bs = sc0; bsum = sm; su[0] = v[0]; su[1] = v[1]; }
          }
        } else if (t0 > 0) {
          const double pen = mulU(divU(mulU(2.0, d0u.hi), t0cubeD), dt2o8);
          for (int e = 0; e < 2; e++) su[e] = subD((cx[j][e] + DU[j][e] / I(te[e]) + gI[e]).lo, pen);
        } else {
          su[0] = su[1] = -INF;
        }
        // steep, lower end
        if (d0l.lo >= 0) {
          for (int e = 0; e < 2; e++) {
            const I DLe = DU[j][e] - I(1.0);
            if (te[e] > 0) sl[e] = (cx[j][e] + DLe / I(te[e]) - gI[e]).hi;
            else if (d0l.lo == 0 && d0l.hi == 0) sl[e] = (cx[j][e] + D1[j]).hi;
            else sl[e] = INF;
          }
        } else if (d0l.hi <= 0) {
          double bs = INF, bsum = INF;
          for (int k = 0; k < ntan; k++) {
            double v[2];
            for (int e = 0; e < 2; e++) v[e] = (cx[j][e] + D1[j] + d0l * tanF[k][e] - gI[e]).hi;
            const double sc0 = std::max(std::max(Lw[0], v[0]), std::max(Lw[1], v[1])), sm = std::max(Lw[0], v[0]) + std::max(Lw[1], v[1]);
            if (k == 0 || sc0 < bs || (sc0 == bs && sm < bsum)) { bs = sc0; bsum = sm; sl[0] = v[0]; sl[1] = v[1]; }
          }
        } else if (t0 > 0) {
          const double pen = mulU(divU(mulU(2.0, -d0l.lo), t0cubeD), dt2o8);
          for (int e = 0; e < 2; e++) sl[e] = addU((cx[j][e] + (DU[j][e] - I(1.0)) / I(te[e]) - gI[e]).hi, pen);
        } else {
          sl[0] = sl[1] = INF;
        }
        for (int e = 0; e < 2; e++) {
          const int c = j * 2 + e;
          const double U = std::min(Uo[e], su[e]);
          const double Lo = std::max(Lw[e], sl[e]);
          lenv[c] = (!(U > -INF) || !(Lo < INF)) ? -INF : subD(U, Lo);
          // the margin at the vertical axis, for a shifted row: a lower bound of min(m+, m-) on a box with
          // t0 > 0, and of min(m+, m-) / t on a box that reaches t = 0
          mq[c] = INF;
          if (!r.zero) {
            if (t0 > 0) {
              mq[c] = std::min(subD(mP[c], r.h), addD(mM[c], r.h));
            } else if (!rho_concave) {
              mq[c] = -INF;
            } else {
              // m+ / t = rho + Dy + M0P / t and m- / t = rho - Dy + M0M / t, each by the sign of M0 at the corners
              for (int sgn = 0; sgn < 2; sgn++) {
                const I M0 = sgn == 0 ? M0P[j] : M0M[j];
                const bool nonPos = sgn == 0 ? mpNonPos : mmNonPos, nonNeg = sgn == 0 ? mpNonNeg : mmNonNeg;
                const I dy = sgn == 0 ? Dy[j] : -Dy[j];
                double q;
                if (nonPos) {
                  if (te[e] > 0) q = ((sgn == 0 ? RI[e] + cy[j][e] - I(r.h) : RI[e] - cy[j][e] + I(r.h)) / I(te[e])).lo;
                  else if (M0.lo == 0 && M0.hi == 0) q = (I(0.5) + dy).lo;
                  else q = -INF;
                } else if (nonNeg) {
                  q = (rhoI[e] + dy + M0 * tanF[0][e]).lo;
                } else {
                  q = -INF;
                }
                mq[c] = std::min(mq[c], q);
              }
            }
          }
        }
      }
      // The piece's bound at the eight corners is min(length, k m) for a factor k >= 0 that is free. Where the
      // margin is negative at a corner the choice matters: a large k keeps the whole length where the row is
      // met and is very negative where it is not; a small k is the reverse. Several are offered, as
      // alternatives of one group, whose weights lam must sum to at most 1.
      bool mneg = false;
      for (int c = 0; c < 8; c++)
        if (mq[c] < 0) mneg = true;
      const int nalt = (!r.zero && mneg) ? NKM : 1;
      for (int a = 0; a < nalt; a++) {
        const double K = t0 > 0 ? KM[a] / t1 : KM[a];
        Mixed m;
        m.grp = ngroups;
        bool anyPos = false, anyNeg = false, anyBad = false, finite = true;
        double top = 0;
        for (int c = 0; c < 8; c++) {
          double val = lenv[c];
          if (!r.zero && val > -INF) val = mq[c] > -INF ? std::min(val, mulD(K, mq[c])) : -INF;
          const double wv = val > -INF ? mulD(r.w, val) : -INF;
          if (!(wv == wv)) anyBad = true;  // NaN
          m.v[c] = wv;
          if (wv > 0) anyPos = true;
          if (!(wv >= 0)) anyNeg = true;
          if (!(wv > -INF)) finite = false;
          top = std::max(top, wv);
        }
        if (anyBad || !anyPos) continue;
        // A bound that is negative at no corner is added outright, but only as the first alternative of its
        // group: a later one joins the mixed pieces instead, so that the weights of a group, those of earlier
        // alternatives included, still sum to at most 1. (With several alternatives some margin is negative
        // at a corner, which makes every alternative negative there, so this is the single-alternative case.)
        if (!anyNeg && a == 0) {
          for (int c = 0; c < 8; c++) sums[c] = addD(sums[c], m.v[c]);
          break;
        }
        if (finite && top > 1e-11) mixed.push_back(m);
      }
      ngroups++;
    }
  }
  if (npieces) *npieces = pieces;
  // Pieces of mixed sign. For any lam in [0, 1], lam * (bound of the piece) is at most what the piece truly
  // gives (which is never negative) and is concave, so any choice of the lam keeps the bound valid. They are
  // chosen by coordinate ascent on the least corner, in ordinary arithmetic; only the final sums are rounded down.
  const size_t nm = mixed.size();
  std::vector<double> lam(nm, 0.0);
  if (nm > 0) {
    std::vector<double> gsum(ngroups + 1, 0.0);  // the weights given within each group
    double base[8];
    for (int c = 0; c < 8; c++) base[c] = sums[c];
    for (int pass = 0; pass < 6; pass++) {
      bool changed = false;
      double mn = INF;
      for (int c = 0; c < 8; c++) mn = std::min(mn, base[c]);
      for (size_t k = 0; k < nm; k++) {
        const double* d = mixed[k].v;
        if (lam[k] == 0.0) {  // a piece that is not positive at a least corner cannot raise the least corner
          bool can = true;
          for (int c = 0; c < 8; c++)
            if (base[c] <= mn && !(d[c] > 0)) can = false;
          if (!can) continue;
        }
        double s0[8];
        for (int c = 0; c < 8; c++) s0[c] = base[c] - lam[k] * d[c];
        double bestl = 0.0, bestf = INF;
        for (int c = 0; c < 8; c++) bestf = std::min(bestf, s0[c]);
        // what the group leaves this piece, a little short so that the rounded sum stays at most 1
        const double others = gsum[mixed[k].grp] - lam[k];
        const double room = others > 0.0 ? std::max(0.0, (1.0 - others) - 1e-12) : 1.0;
        auto tryl = [&](double l) {
          if (l > room) l = room;
          if (!(l > 0.0) || !(l <= 1.0)) return;
          double f = INF;
          for (int c = 0; c < 8; c++) f = std::min(f, s0[c] + l * d[c]);
          if (f > bestf) { bestf = f; bestl = l; }
        };
        tryl(room);
        for (int c = 0; c < 8; c++)
          for (int c2 = c + 1; c2 < 8; c2++)
            if ((d[c] > 0) != (d[c2] > 0) && d[c] != d[c2]) tryl((s0[c2] - s0[c]) / (d[c] - d[c2]));
        if (bestl != lam[k]) {
          double cur0 = INF, cur1 = INF;
          for (int c = 0; c < 8; c++) { cur0 = std::min(cur0, base[c]); cur1 = std::min(cur1, s0[c] + bestl * d[c]); }
          if (cur1 > cur0 + 1e-15) {
            gsum[mixed[k].grp] += bestl - lam[k];
            lam[k] = bestl;
            for (int c = 0; c < 8; c++) base[c] = s0[c] + bestl * d[c];
            mn = cur1;
            changed = true;
          }
        }
      }
      if (!changed) break;
    }
    double sB[8];
    for (int c = 0; c < 8; c++) sB[c] = sums[c];
    // the weights of a group are checked to sum to at most 1 with the sum rounded up; a group that fails is left out
    std::vector<double> gchk(ngroups + 1, 0.0);
    for (size_t k = 0; k < nm; k++)
      if (lam[k] > 0.0) gchk[mixed[k].grp] = addU(gchk[mixed[k].grp], lam[k]);
    for (size_t k = 0; k < nm; k++) {
      double l = lam[k];
      if (!(l > 0.0) || !(l <= 1.0) || !(gchk[mixed[k].grp] <= 1.0)) continue;
      for (int c = 0; c < 8; c++) sB[c] = addD(sB[c], mulD(l, mixed[k].v[c]));
    }
    double curB = sB[0];
    for (int c = 1; c < 8; c++) curB = std::min(curB, sB[c]);
    // a second choice: whole pieces, each taken if it raises the least corner
    double sA[8];
    for (int c = 0; c < 8; c++) sA[c] = sums[c];
    double curA = sA[0];
    for (int c = 1; c < 8; c++) curA = std::min(curA, sA[c]);
    std::vector<char> used(nm, 0), gused(ngroups + 1, 0);
    for (int pass = 0; pass < 4; pass++) {
      bool changed = false;
      for (size_t k = 0; k < nm; k++) {
        if (used[k] || gused[mixed[k].grp]) continue;
        double nmin = INF;
        for (int c = 0; c < 8; c++) nmin = std::min(nmin, addD(sA[c], mixed[k].v[c]));
        if (nmin > curA) {
          for (int c = 0; c < 8; c++) sA[c] = addD(sA[c], mixed[k].v[c]);
          curA = nmin; used[k] = 1; gused[mixed[k].grp] = 1; changed = true;
        }
      }
      if (!changed) break;
    }
    if (!(curA == curA)) curA = -INF;
    if (!(curB == curB)) curB = -INF;
    return std::max(curA, curB);
  }
  double cur = sums[0];
  for (int c = 1; c < 8; c++) cur = std::min(cur, sums[c]);
  if (!(cur == cur)) return -INF;
  return cur;
}

// ---- the search --------------------------------------------------------------------------
struct Node { Box b; int depth; double lb; bool have; int peels; };

static bool progress = false;
static double ASPECT = 1024.0;  // r1550: see rule 1 of the choice of axis; --aspect sets it
struct Stats { long roots = 0, leaves = 0, discarded = 0, evals = 0, failed = 0; int maxdepth = 0; };

// Halve a box along one axis. Returns false if the middle of the range of slope is not a binary64 number,
// in which case the halves would not be the box's parts.
static bool split(const Box& b, int axis, Box& A, Box& B2) {
  A = b; B2 = b;
  if (axis == 2) {
    const double m = 0.5 * (b.t0 + b.t1);
    if (subU(m, b.t0) != subD(m, b.t0) || subU(b.t1, m) != subD(b.t1, m) || subU(m, b.t0) != subU(b.t1, m) || !(m > b.t0) || !(m < b.t1)) return false;
    A.t1 = m; B2.t0 = m;
    for (int s = 0; s < 2; s++) {
      // low edges rounded down, high edges rounded up: each child contains its part of the parent
      double xm = s == 0 ? mulD(0.5, addD(b.x[s][0], b.x[s][1])) : mulU(0.5, addU(b.x[s][0], b.x[s][1]));
      double ym = s == 0 ? mulD(0.5, addD(b.y[s][0], b.y[s][1])) : mulU(0.5, addU(b.y[s][0], b.y[s][1]));
      A.x[s][1] = xm; B2.x[s][0] = xm;
      A.y[s][1] = ym; B2.y[s][0] = ym;
    }
  } else {
    for (int e = 0; e < 2; e++) {
      if (axis == 0) {
        double m = 0.5 * (b.x[0][e] + b.x[1][e]);
        A.x[1][e] = m; B2.x[0][e] = m;
      } else {
        double m = 0.5 * (b.y[0][e] + b.y[1][e]);
        A.y[1][e] = m; B2.y[0][e] = m;
      }
    }
  }
  return true;
}

static void print_box(const Box& b) {
  printf("t [%.17g, %.17g] x lo (%.17g, %.17g) hi (%.17g, %.17g) y lo (%.17g, %.17g) hi (%.17g, %.17g)", b.t0, b.t1,
         b.x[0][0], b.x[0][1], b.x[1][0], b.x[1][1], b.y[0][0], b.y[0][1], b.y[1][0], b.y[1][1]);
}

static bool search(const Table& T, const std::vector<Box>& roots, int maxdepth, long maxfail, Stats& st) {
  std::vector<Node> stack;
  bool ok = true;
  long lastrep = 0;
  for (const Box& rb : roots) {
    st.roots++;
    stack.push_back({rb, 0, 0.0, false, 0});
    while (!stack.empty()) {
      Node nd = stack.back();
      stack.pop_back();
      if (!nd.have) { nd.lb = eval_box(T, nd.b); st.evals++; }
      if (progress && st.evals - lastrep >= 200000) {
        lastrep = st.evals;
        fprintf(stderr, "    progress: root %ld of %zu, evaluations %ld, certified %ld, depth %d, stack %zu\n", st.roots, roots.size(), st.evals, st.leaves, st.maxdepth, stack.size());
      }
      st.maxdepth = std::max(st.maxdepth, nd.depth);
      if (nd.lb == DISCARDED) { st.discarded++; continue; }
      if (nd.lb >= T.thetaU) { st.leaves++; continue; }
      if (nd.depth >= maxdepth) {
        st.failed++; ok = false;
        printf("  UNCOVERED depth %d bound %.12f: ", nd.depth, nd.lb);
        print_box(nd.b);
        printf("\n");
        if (st.failed >= maxfail) return false;
        continue;
      }
      // Try the three axes and choose one by the rule below. None of this bears on soundness: every leaf is
      // certified by eval_box alone, and the two halves of a box contain it.
      Box ca[3], cb[3];
      double la[3], lbv[3], worst[3], both[3];
      bool improves[3];
      int done[3] = {0, 0, 0};
      // widths in units that suit small slopes: positions and the range of slope, each over t1
      double wid[3] = {std::max(nd.b.x[1][0] - nd.b.x[0][0], nd.b.x[1][1] - nd.b.x[0][1]) / nd.b.t1,
                       std::max(nd.b.y[1][0] - nd.b.y[0][0], nd.b.y[1][1] - nd.b.y[0][1]) / nd.b.t1, (nd.b.t1 - nd.b.t0) / nd.b.t1};
      for (int ax = 0; ax < 3; ax++) {
        if (!split(nd.b, ax, ca[ax], cb[ax])) { wid[ax] = 0; la[ax] = lbv[ax] = nd.lb; improves[ax] = false; worst[ax] = both[ax] = -INF; continue; }
        la[ax] = eval_box(T, ca[ax]);
        lbv[ax] = eval_box(T, cb[ax]);
        st.evals += 2;
        improves[ax] = la[ax] > nd.lb + 1e-9 || lbv[ax] > nd.lb + 1e-9;
        // a box that reaches t = 0 looks the same at every scale: halving its range of slope is of use only
        // while the lower half's bound still rises
        if (ax == 2 && nd.b.t0 == 0.0) improves[ax] = la[ax] > nd.lb + 1e-9;
        // a bound proved for the parent holds for its children
        if (la[ax] != DISCARDED && !(la[ax] >= nd.lb)) la[ax] = nd.lb;
        if (lbv[ax] != DISCARDED && !(lbv[ax] >= nd.lb)) lbv[ax] = nd.lb;
        const double a = std::min(la[ax], T.thetaU), b = std::min(lbv[ax], T.thetaU);
        worst[ax] = std::min(a, b);
        both[ax] = a + b;
        done[ax] = (a >= T.thetaU) + (b >= T.thetaU);
      }
      if (nd.b.t0 == 0.0) wid[2] = std::max(wid[0], wid[1]);
      const double wmax = std::max(wid[0], std::max(wid[1], wid[2]));
      // The choice of axis. gain = the share of the parent's shortfall that the worse child makes up.
      //  1. an axis whose worse child makes up a tenth or more: the greatest gain;
      //  2. else an axis that certifies one child outright and leaves the other as it was (where the claim
      //     jumps, across a surface on which a shifted row starts to be met, nothing else helps), but at most
      //     three times in a row, since such a split can also lead nowhere;
      //  3. else the greatest gain among axes that are not much thinner than the widest, else the widest.
      const double shortfall = T.thetaU - nd.lb;
      double gain[3];
      for (int ax = 0; ax < 3; ax++) gain[ax] = (wid[ax] > 1e-12 && shortfall > 0) ? (worst[ax] - nd.lb) / shortfall : -INF;
      int best = -1, peels = 0;
      for (int ax = 0; ax < 3; ax++) {
        // r1550: on a box with t0 > 0, rule 1 is open only to an axis that is not more than ASPECT times
        // thinner than the widest. Without this a box can be halved in two axes for ever beside a set where
        // its bound, taken with the third axis left whole, equals the threshold (issue 1550, table for 37,
        // range [1/2, 1]). A box that reaches t = 0 is left to the rule of r1537_cover: its widths are
        // measured against t1, which its own halving drives to 0 (table for 39, range (0, 1/128]).
        if (!(gain[ax] >= 0.1) || (nd.b.t0 > 0.0 && !(wid[ax] >= wmax / ASPECT))) continue;
        if (best < 0 || gain[ax] > gain[best] + 1e-9 || (!(gain[ax] < gain[best] - 1e-9) && both[ax] > both[best])) best = ax;
      }
      if (best < 0 && nd.peels < 3) {
        for (int ax = 0; ax < 3; ax++) {
          if (done[ax] != 1 || !(wid[ax] > 1e-12)) continue;
          if (best < 0 || worst[ax] > worst[best]) best = ax;
        }
        if (best >= 0) peels = nd.peels + 1;
      }
      if (best < 0) {
        for (int ax = 0; ax < 3; ax++) {
          if (!improves[ax] || !(wid[ax] >= wmax / 64) || !(wid[ax] > 1e-12)) continue;
          if (best < 0 || gain[ax] > gain[best] + 1e-9 || (!(gain[ax] < gain[best] - 1e-9) && wid[ax] > wid[best])) best = ax;
        }
      }
      if (best < 0) {  // nothing improves: halve the widest axis; never the range of slope of a box that reaches 0
        for (int ax = 0; ax < 3; ax++) {
          if ((ax == 2 && nd.b.t0 == 0.0) || !(wid[ax] > 0)) continue;
          if (best < 0 || wid[ax] > wid[best]) best = ax;
        }
      }
      if (best < 0) {  // no axis can be halved
        st.failed++; ok = false;
        printf("  UNCOVERED (cannot be halved) depth %d bound %.12f: ", nd.depth, nd.lb);
        print_box(nd.b);
        printf("\n");
        if (st.failed >= maxfail) return false;
        continue;
      }
      stack.push_back({cb[best], nd.depth + 1, lbv[best], true, peels});
      stack.push_back({ca[best], nd.depth + 1, la[best], true, peels});
    }
  }
  return ok;
}

// ---- roots -------------------------------------------------------------------------------
struct Cell { double lo[2], hi[2]; };

// One axis of a range of slope [t0, t1]: a fan around every critical coordinate c (where an upright tile has
// a side on a row or on an image of one), c - K t <= u <= c + K t, between two side cells that reach the
// middle lines between neighbouring critical coordinates. Every edge is a line in t; the fan's edges pass
// through c at t = 0. The cells tile [1/2, L/2] at every t of the range, whatever the critical coordinates
// are: neighbouring cells share their edges as the same binary64 numbers. The choice of cells bears only on
// the amount of work: inside one cell no corner path crosses a critical coordinate when carried back to t = 0.
static std::vector<Cell> fan_cells(const Table& T, double t0, double t1) {
  const double Lh = 0.5 * T.side.hi;
  const double ratio = t0 / t1;  // 0 or 1/2 for the ranges used: exact
  std::vector<double> cs;
  for (const Row& r : T.rows)
    for (double c : {r.h - 0.5, r.h + 0.5})
      for (double u : {c, T.side.lo - c})
        if (u >= 0.5 && u <= Lh) cs.push_back(u);
  std::sort(cs.begin(), cs.end());
  cs.erase(std::unique(cs.begin(), cs.end()), cs.end());
  std::vector<Cell> out;
  if (cs.empty() || cs[0] > 0.5) cs.insert(cs.begin(), 0.5);
  const double kcap = 4.0 * t1;
  for (size_t i = 0; i < cs.size(); i++) {
    const double c = cs[i];
    const double ml = i == 0 ? 0.5 : 0.5 * (cs[i - 1] + c);
    const double mr = i + 1 == cs.size() ? Lh : 0.5 * (c + cs[i + 1]);
    const double kl = std::min(c - ml, kcap), kr = std::min(mr - c, kcap);
    const double l0 = c - kl * ratio, l1 = c - kl, r0 = c + kr * ratio, r1 = c + kr;
    if (c > ml) out.push_back({{ml, ml}, {l0, l1}});
    out.push_back({{l0, l1}, {r0, r1}});
    if (mr > c) out.push_back({{r0, r1}, {mr, mr}});
  }
  return out;
}

struct Slab { const char* name; double t0, t1; int fan; };
static const Slab SLABS[8] = {
    {"0  (0, 1/128]    fans", 0.0, 1.0 / 128, 1},       {"1  [1/128, 1/64] fans", 1.0 / 128, 1.0 / 64, 1},
    {"2  [1/64, 1/32]  fans", 1.0 / 64, 1.0 / 32, 1},   {"3  [1/32, 1/16]  fans", 1.0 / 32, 1.0 / 16, 1},
    {"4  [1/16, 1/8]   fans", 1.0 / 16, 1.0 / 8, 1},    {"5  [1/8, 1/4]    grid", 1.0 / 8, 1.0 / 4, 0},
    {"6  [1/4, 1/2]    grid", 1.0 / 4, 1.0 / 2, 0},     {"7  [1/2, 1]      grid", 1.0 / 2, 1.0, 0}};

static bool grid_only = false;

static std::vector<Box> slab_roots(const Table& T, const Slab& s) {
  std::vector<Box> out;
  std::vector<Cell> cells;
  if (s.fan && !(grid_only && s.t0 > 0)) cells = fan_cells(T, s.t0, s.t1);
  else {
    const int N = 8;
    const double Lh = T.side.hi * 0.5;  // the grid reaches L/2
    for (int i = 0; i < N; i++) {
      double a = 0.5 + (Lh - 0.5) * i / N, b = i + 1 == N ? Lh : 0.5 + (Lh - 0.5) * (i + 1) / N;
      cells.push_back({{a, a}, {b, b}});
    }
    // neighbouring cells share their edge value exactly
    for (int i = 0; i + 1 < N; i++) { cells[i].hi[0] = cells[i].hi[1] = cells[i + 1].lo[0]; }
  }
  // the cells of one axis must tile [1/2, L/2]: first edge at most 1/2, last at least L/2, neighbours sharing an edge
  bool tiles = !cells.empty() && cells.front().lo[0] <= 0.5 && cells.front().lo[1] <= 0.5 && cells.back().hi[0] >= T.side.hi * 0.5 &&
               cells.back().hi[1] >= T.side.hi * 0.5;
  for (size_t i = 0; i + 1 < cells.size(); i++)
    if (cells[i].hi[0] != cells[i + 1].lo[0] || cells[i].hi[1] != cells[i + 1].lo[1]) tiles = false;
  if (!tiles) { fprintf(stderr, "REFUSED: the root cells do not tile the axis\n"); exit(3); }
  for (const Cell& cx : cells)
    for (const Cell& cy : cells) {
      Box b;
      b.t0 = s.t0; b.t1 = s.t1;
      for (int e = 0; e < 2; e++) { b.x[0][e] = cx.lo[e]; b.x[1][e] = cx.hi[e]; b.y[0][e] = cy.lo[e]; b.y[1][e] = cy.hi[e]; }
      out.push_back(b);
    }
  return out;
}

// ---- the mass, in exact integers -----------------------------------------------------------
static std::string dec(__int128 v) {
  if (v == 0) return "0";
  bool neg = v < 0;
  if (neg) v = -v;
  std::string out;
  while (v > 0) { out.insert(out.begin(), (char)('0' + (int)(v % 10))); v /= 10; }
  return neg ? "-" + out : out;
}
// true iff 8 * msum / mden < n * tn / td. Every factor is bounded by the reader so that nothing overflows:
// 8 * msum * td < 2^111 and n * tn * mden < 2^120.
static bool mass_ok(const Table& T) {
  const __int128 lhs = 8 * T.msum * (__int128)T.td, rhs = (__int128)T.n * (__int128)T.tn * T.mden;
  __int128 num = 8 * T.msum, den = T.mden;
  while (num % 2 == 0 && den % 2 == 0) { num /= 2; den /= 2; }
  printf("mass: eight images of the rows weigh M = %s/%s; n * threshold = %ld * %lld/%lld; ", dec(num).c_str(), dec(den).c_str(), T.n, T.tn, T.td);
  printf("%s\n", lhs < rhs ? "M is below it" : "M IS NOT BELOW IT");
  return lhs < rhs;
}

// ---- self-test of the rounding ------------------------------------------------------------
static bool rounding_ok() {
  volatile double one = 1.0, tiny = 1e-30, three = 3.0;
  double a = one, b = tiny, c = three;
  bool ok = true;
  ok = ok && addU(a, b) > 1.0 && addD(a, b) == 1.0 && addD(a, -b) < 1.0 && addU(a, -b) == 1.0;
  ok = ok && subU(a, b) == 1.0 && subD(a, b) < 1.0 && subU(a, -b) > 1.0;
  ok = ok && divU(a, c) > divD(a, c) && mulU(divU(a, c), c) >= 1.0 && mulD(divD(a, c), c) <= 1.0;
  ok = ok && mulU(divD(a, c), divD(a, c)) > mulD(divD(a, c), divD(a, c));
  volatile double two = 2.0;
  double s = two;
  ok = ok && sqrtU(s) > sqrtD(s) && mulU(sqrtU(s), sqrtU(s)) >= 2.0 && mulD(sqrtD(s), sqrtD(s)) <= 2.0;
  ok = ok && sqrtD(4.0 * one) == 2.0 && sqrtU(4.0 * one) == 2.0;
  I x = I(a) / I(c);
  ok = ok && x.lo < x.hi && (x * I(c)).lo <= 1.0 && (x * I(c)).hi >= 1.0;
  ok = ok && std::fegetround() == FE_UPWARD;
  return ok;
}

int main(int argc, char** argv) {
  std::fesetround(FE_UPWARD);
  if (!rounding_ok()) { fprintf(stderr, "REFUSED: directed rounding does not behave as required on this build\n"); return 3; }
  if (argc >= 2 && !strcmp(argv[1], "selftest")) { printf("rounding self-test passed\n"); return 0; }
  if (argc < 3) { fprintf(stderr, "usage: r1550_cover cover WITNESS.json [--slab K] [--root I] [--at X Y T] [--max-depth N] [--max-fail N] [--first] [--grid] [--progress] [--aspect A]\n"); return 2; }
  Table T = load(argv[2]);
  if (!strcmp(argv[1], "box")) {
    if (argc != 13) { fprintf(stderr, "box: ten numbers\n"); return 2; }
    Box b;
    b.t0 = atof(argv[3]); b.t1 = atof(argv[4]);
    b.x[0][0] = atof(argv[5]); b.x[0][1] = atof(argv[6]); b.x[1][0] = atof(argv[7]); b.x[1][1] = atof(argv[8]);
    b.y[0][0] = atof(argv[9]); b.y[0][1] = atof(argv[10]); b.y[1][0] = atof(argv[11]); b.y[1][1] = atof(argv[12]);
    long np = 0;
    double lb = eval_box(T, b, &np);
    printf("%.15f %ld\n", lb, np);
    return 0;
  }
  if (!strcmp(argv[1], "boxes")) {  // boxes from standard input, ten numbers a line; one bound a line
    Box b;
    while (scanf("%lf %lf %lf %lf %lf %lf %lf %lf %lf %lf", &b.t0, &b.t1, &b.x[0][0], &b.x[0][1], &b.x[1][0], &b.x[1][1], &b.y[0][0],
                 &b.y[0][1], &b.y[1][0], &b.y[1][1]) == 10) {
      printf("%.15f\n", eval_box(T, b));
    }
    return 0;
  }
  if (strcmp(argv[1], "cover")) { fprintf(stderr, "unknown command\n"); return 2; }
  int only = -1, maxdepth = 90;
  long maxfail = 8;
  bool at = false, first_only = false;
  long only_root = 0;
  double atx = 0, aty = 0, att = 0;
  for (int i = 3; i < argc; i++) {
    if (!strcmp(argv[i], "--slab") && i + 1 < argc) only = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--max-depth") && i + 1 < argc) maxdepth = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--max-fail") && i + 1 < argc) maxfail = atol(argv[++i]);
    else if (!strcmp(argv[i], "--progress")) progress = true;
    else if (!strcmp(argv[i], "--aspect") && i + 1 < argc) ASPECT = atof(argv[++i]);
    else if (!strcmp(argv[i], "--grid")) grid_only = true;
    else if (!strcmp(argv[i], "--first")) first_only = true;
    else if (!strcmp(argv[i], "--root") && i + 1 < argc) only_root = atol(argv[++i]);
    else if (!strcmp(argv[i], "--at") && i + 3 < argc) { at = true; atx = atof(argv[i + 1]); aty = atof(argv[i + 2]); att = atof(argv[i + 3]); i += 3; }
    else { fprintf(stderr, "unknown argument %s\n", argv[i]); return 2; }
  }
  printf("r1550_cover: n = %ld, side = %.17g, threshold (rounded up) = %.17g, rows = %zu\n", T.n, T.side.lo, T.thetaU, T.rows.size());
  printf("domain: centre in [R(t), side/2]^2, slope t in (0, 1]; binary64, every operation rounded outward\n");
  if (!mass_ok(T)) { printf("VERDICT: REFUSED: the mass is not below n times the threshold\n"); return 1; }
  fflush(stdout);
  bool all = true;
  long tl = 0, td = 0, te = 0, tf = 0;
  int tdep = 0;
  bool at_done = false;
  for (int kk = 0; kk < 8; kk++) {
    const int k = (kk + 1) % 8;  // the ranges 1 to 7, then the range that reaches t = 0
    if (only >= 0 && k != only) continue;
    std::vector<Box> roots = slab_roots(T, SLABS[k]);
    if (at) {  // only the root boxes that hold the tile (x, y, t): a partial run, to look at one place
      if (at_done || !(att > SLABS[k].t0 || (k == 1 && att == SLABS[k].t0)) || !(att <= SLABS[k].t1)) continue;
      at_done = true;
      std::vector<Box> keep;
      const double u = (att - SLABS[k].t0) / (SLABS[k].t1 - SLABS[k].t0);
      for (const Box& b : roots) {
        const double xl = b.x[0][0] + u * (b.x[0][1] - b.x[0][0]), xh = b.x[1][0] + u * (b.x[1][1] - b.x[1][0]);
        const double yl = b.y[0][0] + u * (b.y[0][1] - b.y[0][0]), yh = b.y[1][0] + u * (b.y[1][1] - b.y[1][0]);
        if (atx >= xl - 1e-12 && atx <= xh + 1e-12 && aty >= yl - 1e-12 && aty <= yh + 1e-12) keep.push_back(b);
      }
      roots = keep;
    }
    if (only_root > 0) {  // one root box of the range, numbered as the progress lines number them: a partial run
      std::vector<Box> keep;
      if ((size_t)only_root <= roots.size()) keep.push_back(roots[only_root - 1]);
      roots = keep;
      at = true;
      for (const Box& b : roots) { printf("  root %ld: ", only_root); print_box(b); printf("\n"); }
    }
    Stats st;
    clock_t c0 = clock();
    bool ok = search(T, roots, maxdepth, maxfail, st);
    double sec = (double)(clock() - c0) / CLOCKS_PER_SEC;
    printf("  [%s] range %s | roots %ld | certified %ld | outside the wall %ld | evaluations %ld | depth %d | uncovered %ld | %.1f s\n",
           ok ? "PASS" : "FAIL", SLABS[k].name, st.roots, st.leaves, st.discarded, st.evals, st.maxdepth, st.failed, sec);
    fflush(stdout);
    all = all && ok;
    if (!ok && first_only) { printf("VERDICT: NOT PROVED: at least one box could not be certified (stopped at the first range that fails, --first)\n"); return 1; }
    tl += st.leaves; td += st.discarded; te += st.evals; tf += st.failed; tdep = std::max(tdep, st.maxdepth);
  }
  printf("total: certified %ld, outside the wall %ld, evaluations %ld, depth %d, uncovered %ld\n", tl, td, te, tdep, tf);
  if (only >= 0) printf("NOTE: one range of slope only (--slab %d); this run does not decide coverage of the whole domain\n", only);
  if (at) printf("NOTE: some root boxes only (--at or --root); this run does not decide coverage of the whole domain\n");
  if (at && all) { printf("VERDICT: the root boxes tried are covered\n"); return 0; }
  if (all && only < 0) { printf("VERDICT: HOLDS: the mass is below n times the threshold, and every tile of the domain claims at least the threshold\n"); return 0; }
  if (all) { printf("VERDICT: this range is covered\n"); return 0; }
  printf("VERDICT: NOT PROVED: at least one box could not be certified\n");
  return 1;
}
