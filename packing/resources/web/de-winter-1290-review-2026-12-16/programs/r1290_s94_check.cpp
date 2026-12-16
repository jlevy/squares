// r1290_s94_check.cpp -- clean-room checker for the n = 94 charge certificate.
//
// Written by review lane r1290 from s94_proof/NOTE.tex and s94_proof/FORMAT.md at
// JoostdeWinter/square-packing@9547af042c557afe7f5e7bd24967bef62097a892, before the
// lane opened check.py or any other program of the source.  It reads the five
// certificate files and recomputes every payment in exact integer arithmetic
// (__int128).  It shares the theorem and the data format with the source's checker and
// no code.
//
// Usage: r1290_s94_check CERT_DIR PART NPARTS [--trace I J K] [--scale-lines NUM DEN]
//        [--threshold T]
// Root rows of cover.txt with (row index mod NPARTS) == PART are checked; the order and
// completeness of all 10,125 rows are checked by every part.  Prints one JSON line.
// Exit status 0 only if every checked root passes and the budget inequality holds.
//
// The two mutation flags exist for the negative controls: --scale-lines multiplies
// every line weight by NUM/DEN (rounded down) and --threshold replaces T.

#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
#include <cmath>

typedef __int128 i128;
typedef long long ll;

static const ll G = 1000000000LL, D = 16777216LL, E = G / 10, H = G / 2;
static const int K7[7] = {-20, -7, -2, 0, 2, 7, 20};

[[noreturn]] static void fail(const std::string& why) {
  std::printf("{\"result\": \"FAIL\", \"reason\": \"%s\"}\n", why.c_str());
  std::exit(1);
}
static void need(bool ok, const char* why) {
  if (!ok) fail(why);
}

static inline i128 fl_div(i128 a, i128 b) {  // floor(a / b), b > 0
  i128 q = a / b, r = a % b;
  return (r != 0 && r < 0) ? q - 1 : q;
}
static inline i128 cl_div(i128 a, i128 b) { return -fl_div(-a, b); }

static i128 isqrt128(i128 n) {
  if (n <= 0) return 0;
  i128 x = (i128)std::sqrt((long double)n);
  while (x * x > n) --x;
  while ((x + 1) * (x + 1) <= n) ++x;
  return x;
}

static std::unordered_map<ll, ll> s_cache;
static ll S(ll j) {  // floor(G * sqrt(1 + (j/D)^2))
  auto it = s_cache.find(j);
  if (it != s_cache.end()) return it->second;
  i128 n = (i128)G * G * ((i128)D * D + (i128)j * j);
  ll v = (ll)fl_div(isqrt128(n), D);
  s_cache[j] = v;
  return v;
}

struct Layer {
  ll l, r;
  i128 w;
};
struct Rail {
  ll q, z;
};
struct Band {
  Rail lo, hi;
};
struct Copy {
  ll w;
  ll q1[7], q2[7];  // G q'(1, k/20) and G q'(-k/20, 1) for k in K7
};
struct Pt {
  int u, v;
  ll w;
};

static ll T_thr = 0;
static std::vector<std::vector<ll>> lines_w;        // 101 x 100
static std::vector<std::vector<Layer>> row_layers;  // 101
static std::vector<Pt> pt_copies;
static std::vector<Copy> sel_copies;
static ll ticks[6];

// statistics
static long long n_leaves = 0, n_empty = 0, n_sel_leaves = 0, max_depth = 0, n_nodes = 0;
static i128 min_slack = -1;
static bool trace = false;

static void decompose(const std::vector<ll>& row, int l, int r, ll base, std::vector<Layer>& out) {
  if (l >= r) return;
  int m = l;
  for (int i = l + 1; i < r; ++i)
    if (row[i] < row[m]) m = i;
  ll h = row[m];
  if (h > base) out.push_back({(ll)l * E, (ll)r * E, (i128)10 * (h - base)});
  decompose(row, l, m, h, out);
  decompose(row, m + 1, r, h, out);
}

static int kidx(int k) {
  for (int i = 0; i < 7; ++i)
    if (K7[i] == k) return i;
  fail("bad knot");
}

// Q of the stored selector at a normal (i, j) with |i| = 20 or |j| = 20.
static ll qbase(const ll* q1, const ll* q2, int i, int j) {
  if (i == 20) {
    if (j == 20) return q2[0];  // q1(1) = q2(-1)
    return q1[kidx(j)];
  }
  if (i == -20) return -qbase(q1, q2, 20, -j);
  if (j == 20) {  // normal (-k, 20) with k = -i; k = 20 is i = -20, handled above
    return q2[kidx(-i)];
  }
  if (j == -20) return -qbase(q1, q2, -i, 20);
  fail("normal off the chart boundary");
}

static ll rail_floor(const Rail& r, ll t) { return (ll)fl_div((i128)r.q * D + (i128)r.z * t, D); }
static ll rail_ceil(const Rail& r, ll t) { return (ll)cl_div((i128)r.q * D + (i128)r.z * t, D); }

// Lower coefficient for U at slope endpoint j on a normal rail (e, z); FORMAT.md section 4.
static i128 Ucoef(i128 e, i128 z, ll j, ll a, ll b) {
  i128 zq = z + G / 4;
  if (zq < 0) zq = 0;
  i128 loss = cl_div(zq * (i128)(b - a) * (b - a), (i128)4 * D * D);
  i128 A = fl_div(S(j), 2) + fl_div((e * D + z * j) * j, (i128)D * D) - loss;
  i128 c = H - e;
  i128 M = a > 0 ? (i128)a + b : (i128)2 * b;
  i128 R;
  if (c >= 0) {
    R = fl_div((i128)4 * c * D * (M - j), M * M);
  } else {
    need(j > 0, "negative c at slope zero");
    R = fl_div(c * D, j);
  }
  i128 B = -z + R + fl_div((i128)G * G * j, (i128)2 * D * ((i128)G + S(j) + 1));
  return A < B ? A : B;
}

static bool clip(Band& bd, ll a, ll b) {  // returns true if the band is empty
  if (b > D / 16) {
    need(bd.lo.z == 0 && bd.hi.z == 0, "moving rail above slope 1/16");
    ll wall = (ll)fl_div((i128)G * G * (D + a), (i128)2 * D * (S(a) + 1));
    if (wall > bd.lo.q) bd.lo.q = wall;
    if (bd.lo.q > bd.hi.q) return true;
  } else {
    i128 Sp = S(b) + 1;
    if (bd.lo.q == H) {
      i128 zz = fl_div((i128)G * G * ((i128)G + Sp - cl_div((i128)G * b, D)), (i128)2 * Sp * ((i128)G + Sp));
      if (zz > bd.lo.z) bd.lo.z = (ll)zz;
    }
    if (bd.lo.q == bd.hi.q && bd.lo.z > bd.hi.z) return true;
  }
  return false;
}

static void order_check(const Band& bd, ll a, ll b) {
  for (ll t : {a, b}) {
    i128 v = (i128)(bd.hi.q - bd.lo.q) * D + (i128)(bd.hi.z - bd.lo.z) * t;
    need(v >= 0, "rails out of order");
  }
}

static void leaf(const Band& bx, const Band& by, ll a, ll b, ll P) {
  ++n_leaves;
  ll xlo = std::min(rail_floor(bx.lo, a), rail_floor(bx.lo, b));
  ll xhi = std::max(rail_ceil(bx.hi, a), rail_ceil(bx.hi, b));
  ll ylo = std::min(rail_floor(by.lo, a), rail_floor(by.lo, b));
  ll yhi = std::max(rail_ceil(by.hi, a), rail_ceil(by.hi, b));
  ll reach = (ll)cl_div((i128)G * G * (D + b), (i128)2 * D * S(b));
  const ll sl[2] = {a, b};
  i128 sum[8];
  for (int i = 0; i < 8; ++i) sum[i] = 0;
  std::vector<std::array<i128, 8>> mixed;
  const Rail* xr[2] = {&bx.lo, &bx.hi};
  const Rail* yr[2] = {&by.lo, &by.hi};
  for (int orient = 0; orient < 2; ++orient) {
    const Rail** nr = orient == 0 ? yr : xr;  // normal rails
    const Rail** tr = orient == 0 ? xr : yr;  // tangential rails
    ll nlo = orient == 0 ? ylo : xlo, nhi = orient == 0 ? yhi : xhi;
    // tangential rail values at both slope endpoints
    ll tf[2][2], tc[2][2];  // [rail][slope]
    for (int r = 0; r < 2; ++r)
      for (int s = 0; s < 2; ++s) {
        tf[r][s] = rail_floor(*tr[r], sl[s]);
        tc[r][s] = rail_ceil(*tr[r], sl[s]);
      }
    for (int i = 0; i <= 100; ++i) {
      ll h = (ll)i * E;
      if (h < nlo - reach || h > nhi + reach) continue;
      if (a == 0) {
        if (std::llabs(nr[0]->q - h) > H || std::llabs(nr[1]->q - h) > H) continue;
      }
      const std::vector<Layer>& L = row_layers[i];
      if (L.empty()) continue;
      i128 Up[2][2], Um[2][2];  // [normal rail][slope]
      for (int r = 0; r < 2; ++r)
        for (int s = 0; s < 2; ++s) {
          i128 e = nr[r]->q - h, z = nr[r]->z;
          Up[r][s] = Ucoef(e, z, sl[s], a, b);
          Um[r][s] = Ucoef(-e, -z, sl[s], a, b);
        }
      i128 W[8], V[8];
      i128 maxW = 0, minV = 0;
      for (int s = 0; s < 2; ++s)
        for (int y = 0; y < 2; ++y)
          for (int x = 0; x < 2; ++x) {
            int idx = s * 4 + y * 2 + x;
            if (orient == 0) {  // horizontal: tangential x, normal y
              W[idx] = tf[x][s] + Up[y][s];
              V[idx] = tc[x][s] - Um[y][s];
            } else {  // vertical: tangential y, normal x
              W[idx] = tf[y][s] + Um[x][s];
              V[idx] = tc[y][s] - Up[x][s];
            }
            if (idx == 0 || W[idx] > maxW) maxW = W[idx];
            if (idx == 0 || V[idx] < minV) minV = V[idx];
          }
      for (const Layer& ly : L) {
        if ((i128)ly.l >= maxW || (i128)ly.r <= minV) continue;  // every entry <= 0
        std::array<i128, 8> vec;
        bool anyneg = false, anypos = false;
        for (int idx = 0; idx < 8; ++idx) {
          i128 hi = (i128)ly.r < W[idx] ? (i128)ly.r : W[idx];
          i128 lo = (i128)ly.l > V[idx] ? (i128)ly.l : V[idx];
          vec[idx] = ly.w * (hi - lo);
          if (vec[idx] < 0) anyneg = true;
          if (vec[idx] > 0) anypos = true;
        }
        if (!anyneg) {
          for (int idx = 0; idx < 8; ++idx) sum[idx] += vec[idx];
        } else if (anypos) {
          mixed.push_back(vec);
        }
      }
    }
  }
  auto vmin = [](const i128* s) {
    i128 m = s[0];
    for (int i = 1; i < 8; ++i)
      if (s[i] < m) m = s[i];
    return m;
  };
  i128 target = (i128)(T_thr - P) * G;
  i128 cur = vmin(sum);
  while (cur < target && !mixed.empty()) {
    int best = -1;
    i128 bestmin = cur;
    for (size_t m = 0; m < mixed.size(); ++m) {
      i128 nm = sum[0] + mixed[m][0];
      for (int i = 1; i < 8; ++i) {
        i128 v = sum[i] + mixed[m][i];
        if (v < nm) nm = v;
      }
      if (nm > bestmin) {
        bestmin = nm;
        best = (int)m;
      }
    }
    if (best < 0) break;
    for (int i = 0; i < 8; ++i) sum[i] += mixed[best][i];
    mixed[best] = mixed.back();
    mixed.pop_back();
    cur = bestmin;
  }
  i128 Lc = fl_div(cur, G);
  i128 F = 0;
  long long passing = 0;
  if (P + Lc < T_thr) {
    ++n_sel_leaves;
    // twelve fixed normals: admissible interval for 20 Q'
    i128 lo12[12], hi12[12];
    const ll cx[2] = {xlo, xhi}, cy[2] = {ylo, yhi};
    for (int c = 0; c < 2; ++c)
      for (int m = 0; m < 6; ++m) {
        int k = K7[m];
        i128 r = -1;
        for (int s = 0; s < 2; ++s) {
          ll j = sl[s];
          i128 ab = (i128)k * D - (i128)20 * j;
          if (ab < 0) ab = -ab;
          i128 v = fl_div((i128)G * G * ((i128)20 * D + (i128)k * j + ab), (i128)2 * D * (S(j) + 1));
          if (r < 0 || v < r) r = v;
        }
        if ((i128)20 * a <= (i128)k * D && (i128)k * D <= (i128)20 * b) {
          i128 cap = (i128)20 * fl_div(S(a), 2);
          if (cap < r) r = cap;
        }
        ll u = c == 0 ? 20 : -k, v = c == 0 ? k : 20;
        i128 mn = 0, mx = 0;
        bool first = true;
        for (int ix = 0; ix < 2; ++ix)
          for (int iy = 0; iy < 2; ++iy) {
            i128 val = (i128)u * cx[ix] + (i128)v * cy[iy];
            if (first || val < mn) mn = val;
            if (first || val > mx) mx = val;
            first = false;
          }
        lo12[c * 6 + m] = mx - r;
        hi12[c * 6 + m] = mn + r;
      }
    // tests at z = a/D and z = b/D, both charts
    i128 Fr = fl_div(S(a), 2);
    int seg[2];
    i128 zden[2], zlo[2][2], zhi[2][2];  // [slope][chart]
    for (int s = 0; s < 2; ++s) {
      ll j = sl[s];
      int m = 3;  // K7[3] = 0
      while (m < 5 && (i128)20 * j > (i128)K7[m + 1] * D) ++m;
      seg[s] = m;
      i128 dk = K7[m + 1] - K7[m];
      zden[s] = dk * D;
      for (int c = 0; c < 2; ++c) {
        i128 mn = 0, mx = 0;
        bool first = true;
        for (int ix = 0; ix < 2; ++ix)
          for (int iy = 0; iy < 2; ++iy) {
            // chart 1: den x + dk j y ; chart 2: den y - dk j x
            i128 val = c == 0 ? zden[s] * cx[ix] + dk * j * cy[iy] : zden[s] * cy[iy] - dk * j * cx[ix];
            if (first || val < mn) mn = val;
            if (first || val > mx) mx = val;
            first = false;
          }
        zlo[s][c] = mx - Fr * zden[s];
        zhi[s][c] = mn + Fr * zden[s];
      }
    }
    static const int order12[12] = {3, 9, 0, 6, 5, 11, 1, 2, 4, 7, 8, 10};
    for (const Copy& cp : sel_copies) {
      bool ok = true;
      for (int t = 0; t < 12 && ok; ++t) {
        int id = order12[t];
        i128 q = (i128)20 * (id < 6 ? cp.q1[id] : cp.q2[id - 6]);
        if (q < lo12[id] || q > hi12[id]) ok = false;
      }
      for (int s = 0; s < 2 && ok; ++s) {
        ll j = sl[s];
        int m = seg[s];
        i128 off = (i128)20 * j - (i128)K7[m] * D;
        for (int c = 0; c < 2 && ok; ++c) {
          const ll* qq = c == 0 ? cp.q1 : cp.q2;
          i128 num = (i128)qq[m] * zden[s] + (i128)(qq[m + 1] - qq[m]) * off;
          if (num < zlo[s][c] || num > zhi[s][c]) ok = false;
        }
      }
      if (ok) {
        F += cp.w;
        ++passing;
      }
    }
  }
  i128 slack = (i128)P + Lc + F - T_thr;
  if (trace)
    std::printf("TRACE leaf a=%lld b=%lld x=%lld,%lld,%lld,%lld y=%lld,%lld,%lld,%lld P=%lld L=%lld F=%lld copies=%lld total=%lld\n",
                a, b, bx.lo.q, bx.lo.z, bx.hi.q, bx.hi.z, by.lo.q, by.lo.z, by.hi.q, by.hi.z, P, (ll)Lc, (ll)F, passing,
                (ll)((i128)P + Lc + F));
  if (slack < 0) {
    char buf[256];
    std::snprintf(buf, sizeof buf, "payment below T at a leaf: a=%lld b=%lld x=[%lld,%lld] y=[%lld,%lld] short by %lld", a, b,
                  xlo, xhi, ylo, yhi, (ll)(-slack));
    fail(buf);
  }
  if (min_slack < 0 || slack < min_slack) min_slack = slack;
}

static void node(const std::string& tr, size_t& pos, Band bx, Band by, ll a, ll b, int depth, ll P) {
  need(depth <= 52, "depth above 52");
  need(pos < tr.size(), "missing symbol");
  if (depth > max_depth) max_depth = depth;
  ++n_nodes;
  bool ex = clip(bx, a, b);
  bool ey = clip(by, a, b);
  char c = tr[pos++];
  if (ex || ey) {
    need(c == '-', "empty region without the empty marker");
    ++n_empty;
    if (trace) std::printf("TRACE empty a=%lld b=%lld xlo=%lld xhi=%lld ylo=%lld yhi=%lld\n", a, b, bx.lo.q, bx.hi.q, by.lo.q, by.hi.q);
    return;
  }
  need(c != '-', "empty marker on a nonempty region");
  order_check(bx, a, b);
  order_check(by, a, b);
  if (c == '.') {
    leaf(bx, by, a, b, P);
  } else if (c == 'T') {
    ll m = (ll)fl_div((i128)a + b, 2);
    need(a < m && m < b, "slope split too fine");
    node(tr, pos, bx, by, a, m, depth + 1, P);
    node(tr, pos, bx, by, m, b, depth + 1, P);
  } else if (c == 'X' || c == 'Y') {
    Band& bd = c == 'X' ? bx : by;
    Rail cut;
    cut.q = (ll)fl_div((i128)bd.lo.q + bd.hi.q, 2);
    cut.z = (bd.lo.z + bd.hi.z) / 2;  // truncation toward zero
    Band lower = bd, upper = bd;
    lower.hi = cut;
    upper.lo = cut;
    if (c == 'X') {
      node(tr, pos, lower, by, a, b, depth + 1, P);
      node(tr, pos, upper, by, a, b, depth + 1, P);
    } else {
      node(tr, pos, bx, lower, a, b, depth + 1, P);
      node(tr, pos, bx, upper, a, b, depth + 1, P);
    }
  } else {
    fail("unknown tree symbol");
  }
}

static bool parse_ll(const std::string& s, ll& out) {
  if (s.empty()) return false;
  size_t i = 0;
  if (s[0] == '-') i = 1;
  if (i >= s.size() || s.size() > 19) return false;
  for (size_t k = i; k < s.size(); ++k)
    if (s[k] < '0' || s[k] > '9') return false;
  out = std::strtoll(s.c_str(), nullptr, 10);
  return true;
}

static std::vector<std::vector<std::string>> read_records(const std::string& path) {
  std::ifstream f(path);
  if (!f) fail("cannot open " + path);
  std::vector<std::vector<std::string>> out;
  std::string line;
  while (std::getline(f, line)) {
    if (!line.empty() && line.back() == '\r') line.pop_back();
    std::istringstream is(line);
    std::vector<std::string> rec;
    std::string tok;
    while (is >> tok) rec.push_back(tok);
    out.push_back(rec);
  }
  return out;
}

int main(int argc, char** argv) {
  if (argc < 4) {
    std::fprintf(stderr, "usage: %s CERT_DIR PART NPARTS [--trace I J K] [--scale-lines NUM DEN] [--threshold T]\n", argv[0]);
    return 2;
  }
  std::string dir = argv[1];
  int part = std::atoi(argv[2]), nparts = std::atoi(argv[3]);
  int ti = -1, tj = -1, tk = -1;
  ll sc_num = 1, sc_den = 1, thr_override = -1;
  for (int i = 4; i < argc; ++i) {
    if (!std::strcmp(argv[i], "--trace") && i + 3 < argc) {
      ti = std::atoi(argv[i + 1]);
      tj = std::atoi(argv[i + 2]);
      tk = std::atoi(argv[i + 3]);
      i += 3;
    } else if (!std::strcmp(argv[i], "--scale-lines") && i + 2 < argc) {
      sc_num = std::atoll(argv[i + 1]);
      sc_den = std::atoll(argv[i + 2]);
      i += 2;
    } else if (!std::strcmp(argv[i], "--threshold") && i + 1 < argc) {
      thr_override = std::atoll(argv[i + 1]);
      i += 1;
    } else {
      std::fprintf(stderr, "bad argument %s\n", argv[i]);
      return 2;
    }
  }

  // claim.txt
  {
    std::ifstream f(dir + "/claim.txt");
    if (!f) fail("cannot open claim.txt");
    std::string l1, l2, l3, extra;
    std::getline(f, l1);
    std::getline(f, l2);
    std::getline(f, l3);
    for (std::string* s : {&l1, &l2, &l3})
      if (!s->empty() && s->back() == '\r') s->pop_back();
    need(l1 == "s(94) = 10", "claim line");
    need(l2 == "10", "coverage side");
    while (std::getline(f, extra)) need(extra.find_first_not_of(" \t\r") == std::string::npos, "extra claim record");
    std::istringstream is(l3);
    std::string tok;
    int cnt = 0;
    while (is >> tok) {
      need(cnt < 6, "too many slope breaks");
      ll p, q = 1;
      size_t sl = tok.find('/');
      if (sl == std::string::npos) {
        need(parse_ll(tok, p), "slope break");
      } else {
        need(parse_ll(tok.substr(0, sl), p) && parse_ll(tok.substr(sl + 1), q) && q > 0, "slope break");
      }
      need(((i128)p * D) % q == 0, "slope break off the tick grid");
      ticks[cnt++] = (ll)((i128)p * D / q);
    }
    need(cnt == 6, "six slope breaks");
    need(ticks[0] == 0 && ticks[1] == D / 16 && ticks[5] == D, "slope break ends");
    for (int i = 0; i < 5; ++i) need(ticks[i] < ticks[i + 1], "slope breaks increasing");
  }
  // lines.txt
  i128 sum_lines = 0;
  {
    auto recs = read_records(dir + "/lines.txt");
    while (!recs.empty() && recs.back().empty()) recs.pop_back();
    need(recs.size() == 101, "101 line rows");
    lines_w.assign(101, std::vector<ll>(100));
    for (int i = 0; i < 101; ++i) {
      need(recs[i].size() == 100, "100 weights in a line row");
      for (int j = 0; j < 100; ++j) {
        ll v;
        need(parse_ll(recs[i][j], v) && v >= 0, "line weight");
        v = (ll)((i128)v * sc_num / sc_den);
        lines_w[i][j] = v;
        sum_lines += v;
      }
    }
    for (int i = 0; i < 101; ++i)
      for (int j = 0; j < 100; ++j) {
        need(lines_w[i][j] == lines_w[100 - i][j], "row reversal symmetry");
        need(lines_w[i][j] == lines_w[i][99 - j], "column reversal symmetry");
      }
    row_layers.resize(101);
    for (int i = 0; i < 101; ++i) {
      decompose(lines_w[i], 0, 100, 0, row_layers[i]);
      std::stable_sort(row_layers[i].begin(), row_layers[i].end(), [](const Layer& x, const Layer& y) { return x.l < y.l; });
      // the layers must add up to the row
      std::vector<i128> acc(100, 0);
      for (const Layer& ly : row_layers[i])
        for (ll c = ly.l / E; c < ly.r / E; ++c) acc[c] += ly.w;
      for (int j = 0; j < 100; ++j) need(acc[j] == (i128)10 * lines_w[i][j], "layers do not rebuild the row");
    }
  }
  // points.txt
  i128 sum_points = 0;
  {
    auto recs = read_records(dir + "/points.txt");
    while (!recs.empty() && recs.back().empty()) recs.pop_back();
    need(!recs.empty() && recs[0].size() == 2, "points header");
    ll cnt;
    need(parse_ll(recs[0][0], cnt) && parse_ll(recs[0][1], T_thr) && T_thr > 0 && cnt >= 0, "points header values");
    need((ll)recs.size() == cnt + 1, "point count");
    for (ll r = 1; r <= cnt; ++r) {
      need(recs[r].size() == 3, "point record");
      ll i, j, w;
      need(parse_ll(recs[r][0], i) && parse_ll(recs[r][1], j) && parse_ll(recs[r][2], w), "point fields");
      need(0 <= i && i <= j && j <= 100 && w >= 0, "point range");
      sum_points += w;
      for (int sw = 0; sw < 2; ++sw)
        for (int rx = 0; rx < 2; ++rx)
          for (int ry = 0; ry < 2; ++ry) {
            int u = (int)(sw ? j : i), v = (int)(sw ? i : j);
            if (rx) u = 200 - u;
            if (ry) v = 200 - v;
            pt_copies.push_back({u, v, w});
          }
    }
  }
  // selectors.txt
  i128 sum_sel = 0;
  {
    auto recs = read_records(dir + "/selectors.txt");
    while (!recs.empty() && recs.back().empty()) recs.pop_back();
    need(!recs.empty() && recs[0].size() == 1, "selector header");
    ll cnt;
    need(parse_ll(recs[0][0], cnt) && cnt >= 0, "selector count");
    need((ll)recs.size() == cnt + 1, "selector rows");
    for (ll r = 1; r <= cnt; ++r) {
      need(recs[r].size() == 13, "selector record");
      ll w, q1[6], q2[6];
      need(parse_ll(recs[r][0], w) && w >= 0, "selector weight");
      for (int m = 0; m < 6; ++m) {
        need(parse_ll(recs[r][1 + m], q1[m]) && parse_ll(recs[r][7 + m], q2[m]), "selector value");
        need(std::llabs(q1[m]) < (ll)4e15 && std::llabs(q2[m]) < (ll)4e15, "selector value range");
      }
      sum_sel += w;
      for (int sw = 0; sw < 2; ++sw)
        for (int rx = 0; rx < 2; ++rx)
          for (int ry = 0; ry < 2; ++ry) {
            Copy cp;
            cp.w = w;
            for (int c = 0; c < 2; ++c)
              for (int m = 0; m < 7; ++m) {
                int k = K7[m];
                int u = c == 0 ? 20 : -k, v = c == 0 ? k : 20;
                int i = rx ? -u : u, j = ry ? -v : v;
                if (sw) std::swap(i, j);
                ll val = qbase(q1, q2, i, j) + (G / 2) * ((rx ? u : 0) + (ry ? v : 0));
                (c == 0 ? cp.q1 : cp.q2)[m] = val;
              }
            // the completed final knots must agree with the chart identities
            need(cp.q1[6] == cp.q2[0] && cp.q2[6] == -cp.q1[0], "image breaks the chart identities");
            sel_copies.push_back(cp);
          }
    }
  }
  if (thr_override > 0) T_thr = thr_override;
  i128 C = 2 * sum_lines + 8 * sum_points + 8 * sum_sel;
  i128 margin = (i128)94 * T_thr - C;
  need(margin > 0, "budget: C is not below 94 T");

  // cover.txt
  std::ifstream f(dir + "/cover.txt");
  if (!f) fail("cannot open cover.txt");
  std::string line;
  long long row = 0, checked = 0;
  for (int i = 5; i <= 49; ++i)
    for (int j = 5; j <= 49; ++j)
      for (int k = 0; k <= 4; ++k) {
        need((bool)std::getline(f, line), "missing root row");
        if (!line.empty() && line.back() == '\r') line.pop_back();
        std::istringstream is(line);
        ll ri, rj, rk;
        std::string tree, extra, s1, s2, s3;
        need((bool)(is >> s1 >> s2 >> s3 >> tree), "root record");
        need(!(is >> extra), "extra field in a root record");
        need(parse_ll(s1, ri) && parse_ll(s2, rj) && parse_ll(s3, rk), "root indices");
        need(ri == i && rj == j && rk == k, "root order");
        bool mine = (row % nparts) == part;
        if (ti >= 0) mine = (i == ti && j == tj && k == tk);
        ++row;
        if (!mine) continue;
        trace = ti >= 0;
        ++checked;
        ll P = 0;
        for (const Pt& p : pt_copies) {
          ll dx = 1 + std::llabs((ll)p.u - 2 * i - 1), dy = 1 + std::llabs((ll)p.v - 2 * j - 1);
          if (dx * dx + dy * dy <= 100) P += p.w;
        }
        ll a = ticks[k], b = ticks[k + 1];
        size_t pos = 0;
        ll qx = (ll)i * E, qy = (ll)j * E;
        if (k == 0) {
          Rail rx[4] = {{qx, 0}, {qx, H}, {qx + E, -H}, {qx + E, 0}};
          Rail ry[4] = {{qy, 0}, {qy, H}, {qy + E, -H}, {qy + E, 0}};
          for (int xb = 0; xb < 3; ++xb)
            for (int yb = 0; yb < 3; ++yb) {
              Band bx = {rx[xb], rx[xb + 1]}, by = {ry[yb], ry[yb + 1]};
              node(tree, pos, bx, by, a, b, 0, P);
            }
        } else {
          Band bx = {{qx, 0}, {qx + E, 0}}, by = {{qy, 0}, {qy + E, 0}};
          node(tree, pos, bx, by, a, b, 0, P);
        }
        need(pos == tree.size(), "unread tree symbols");
      }
  while (std::getline(f, line)) need(line.find_first_not_of(" \t\r") == std::string::npos, "extra root row");
  need(row == 10125, "root count");
  std::printf(
      "{\"result\": \"PASS\", \"part\": %d, \"nparts\": %d, \"rows\": %lld, \"roots_checked\": %lld, \"T\": %lld, "
      "\"C\": %lld, \"margin\": %lld, \"paid_leaves\": %lld, \"empty_markers\": %lld, \"nodes\": %lld, "
      "\"max_depth\": %lld, \"leaves_using_selectors\": %lld, \"min_leaf_slack\": %lld, \"point_copies\": %zu, "
      "\"selector_copies\": %zu}\n",
      part, nparts, row, checked, T_thr, (ll)C, (ll)margin, n_leaves, n_empty, n_nodes, max_depth, n_sel_leaves,
      (ll)min_slack, pt_copies.size(), sel_copies.size());
  return 0;
}
