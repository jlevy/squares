// Adapted from upstream/coverage.cpp by Hakan Karakuş and Joost de Winter.
// Changes by OpenAI ChatGPT/Codex: dyadic shortcut for one active cut,
// lattice octagon integration, projection pruning, square-root cache and scheduling.
// See the accompanying proof and the original source and licenses.
// Based on gram.cpp by Joost de Winter. Floating point guides proposals and pruning.
// Every accepted mass bound is proved with integer comparisons and areas.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <string>
#include <vector>
using I = std::int64_t;
using W = __int128_t;
constexpr I G = I(1) << 30, U = I(1) << 24, M = U * U, DS = I(1) << 32;
struct P {
  I x, y;
};
struct Rect {
  I x0, y0, x1, y1, X0, Y0, X1, Y1, den, m;
};
struct Box {
  I x0, y0, x1, y1;
};
int cursor = 0;
I C, H, E;
double c, s, side;
std::vector<Rect> rs;
long long nodes = 0, clips = 0, leaves = 0, cap = 3000000;
I least = std::numeric_limits<I>::max();
int maxdepth = 0;
W cross(P a, P b, P d) { return W(b.x - a.x) * (d.y - a.y) - W(b.y - a.y) * (d.x - a.x); }
W ab(W a) { return a < 0 ? -a : a; }
I isqrt(I x) {
  I y = std::sqrt(double(x));
  while (W(y) * y > x)
    y--;
  while (W(y + 1) * (y + 1) <= x)
    y++;
  return y;
}
constexpr I AQ = 10000000;
std::array<W, 4> nx, ny;

W ocap;
I a0, b0, e0, f0;
bool enclosed(const Rect &r, const Box &p) {
  I l = r.X0 - p.x1, t = r.X1 - p.x0, d = r.Y0 - p.y1, h = r.Y1 - p.y0;
  if (l < -G || t > G || d < -G || h > G)
    return false;
  I a = a0, b = b0, e = e0, f = f0;
  constexpr I K = (G / 2 - 4) * G;
  I u = std::max(-a * l - b * d, a * t + b * h);
  I v = std::max(b * t - a * d, -b * l + a * h);
  if (u > K || v > K)
    return false;
  return u + std::max(f * t - e * d, e * h - f * l) <= K &&
         v + std::max(-e * l - f * d, e * t + f * h) <= K;
}
I area_mass(W area2, const Rect &r) {
  // area2 uses units G^-2, den uses units DS^-1. All factors are nonnegative.
  return (I)((area2 * W(r.den)) / (W(2) * G * G / (M / DS)));
}
// Green's theorem over a lattice octagon. Each side adds the integral of
// clamp(x-left,0,width) dy. Use the upward orientation to compute its magnitude.
struct Edge {
  I x0, y0, x1, y1, lo, hi;
  int sign;
};
std::array<Edge, 8> edges;
void fill_edges(I num) {
  P vertices[8];
  // The four axis tips and the four bisectors of the inner polygon
  // are shrunk and truncated to integer coordinates. Explicitly check
  // feasibility, so the rounding direction is immaterial.
  I h = G / 2 - 2;
  for (int j = 0; j < 2; j++) {
    W k = j ? W(E) * (AQ + num) : E;
    W f = j ? W(h) * AQ : h;
    I x = I(f * (C - j * H) / k);
    I y = I(f * (H + j * C) / k);
    for (int r = 0; r < 4; r++) {
      auto v = P{x, y};
      for (int i = 0; i < 4; i++)
        if (ab(nx[i] * x + ny[i] * y) > ocap)
          std::abort();
      vertices[2 * r + j] = v;
      x = -v.y;
      y = v.x;
    }
  }
  for (int j = 0; j < 8; j++) {
    P p = vertices[j], q = vertices[(j + 1) % 8];
    // Every nonincident vertex is strictly to the left. Thus the
    // directed sides trace the convex hull once, counterclockwise.
    for (int a = 2; a < 8; ++a)
      if (cross(p, q, vertices[(j + a) % 8]) <= 0)
        std::abort();
    int sign = 1;
    if (p.y > q.y) {
      std::swap(p, q);
      sign = -1;
    }
    if (q.y - p.y > G || ab(W(q.x) - p.x) > G)
      std::abort();
    edges[j] = {p.x, p.y, q.x, q.y, std::min(p.x, q.x), std::max(p.x, q.x), sign};
  }
}
I green_clip(const Rect &r, I px, I py) {
  I x0 = r.x0 - px, y0 = r.y0 - py, x1 = r.x1 - px, y1 = r.y1 - py;
  W sum = 0;
  for (const auto &e : edges) {
    if (e.hi <= x0 || y0 >= e.y1 || y1 <= e.y0)
      continue;
    I a = std::max(y0, e.y0), b = std::min(y1, e.y1);
    if (a >= b)
      continue;
    if (e.lo >= x1) {
      sum += W(2) * e.sign * (b - a) * (x1 - x0);
      continue;
    }
    I dy = e.y1 - e.y0, dx = e.x1 - e.x0;
    auto add = [&](I edge, int sign) {
      if (edge >= e.hi)
        return;
      // z and w are horizontal distances from the chosen boundary,
      // multiplied by dy. If they straddle zero, integrate a triangle.
      // Otherwise integrate a trapezoid. Round each signed term down.
      W z = W(e.x0 - edge) * dy + W(dx) * (a - e.y0), w = z + W(dx) * (b - a);
      if (z <= 0 && w <= 0)
        return;
      W num = (w + z) * (b - a), den = dy;
      if (z < 0 || w < 0) {
        W u = std::max(w, z);
        num = u * u;
        den *= std::abs(dx);
      }
      sum += sign == 1 ? num / den : -(num + den - 1) / den;
    };
    add(x0, e.sign);
    add(x1, -e.sign);
  }
  if (sum > W(2) * (x1 - x0) * (y1 - y0))
    std::abort();
  return sum > 0 ? area_mass(sum, r) : 0;
}
// Fixed-point short cut for a cell meeting at most one side.
// The integer a,b approximate G*(cos,sin), and e,f approximate
// (num/AQ)*G*(cos,sin), each component to within 1/2.
I nearest(W x, W den) { return I((x + den / 2) / den); }

// Twice the area of a w by h cell lying below an affine cut.
// At the minimizing corner the slack is z. The increases along
// the two edges are X = A*w and Y = B*h. Integrate the positive
// part of z - A*x - B*y by inclusion-exclusion and round down.
W twice(I w, I h, I A, I B, I z) {
  if (z <= 0)
    return 0;
  I X = A * w, Y = B * h;
  if (z >= X + Y)
    return W(2) * w * h;
  if (A == 0)
    return (W(2) * w * z) / B;
  if (B == 0)
    return (W(2) * h * z) / A;
  auto sq = [](I v) -> W { return v > 0 ? W(v) * v : 0; };
  return (sq(z) - sq(z - X) - sq(z - Y)) / (W(A) * B);
}
I short_clip(const Rect &r, I px, I py) {
  const I l = r.x0 - px, t = r.x1 - px, d = r.y0 - py, h = r.y1 - py;
  if (l < -2 * G || t > 2 * G || d < -2 * G || h > 2 * G)
    return green_clip(r, px, py);
  // For each of the eight supporting planes the combined
  // coefficient error contributes at most |x|+|y| <= 4G.
  constexpr I K = (G / 2 - 4) * G;
  I a = a0, b = b0, e = e0, f = f0;
  I u0 = a * l + b * d, u1 = a * t + b * h, v0 = b * (-t) + a * d, v1 = b * (-l) + a * h;
  if (u0 >= K || u1 <= -K || v0 >= K || v1 <= -K)
    return 0;
  // Extremes of the linear forms that enter inside absolute values.
  I U = e * l + f * d, V = e * t + f * h, P = e * d - f * t, Q = e * h - f * l;
  I rU = K - std::max(-U, V), rV = K - std::max(-P, Q);
  int cuts = (u1 > rV) + (u0 < -rV) + (v1 > rU) + (v0 < -rU);
  if (!cuts)
    return area_mass(W(2) * (t - l) * (h - d), r);
  if (cuts > 1)
    return green_clip(r, px, py);
  I A, B;
  if (u1 > rV || u0 < -rV) {
    if (P < 0 && Q > 0)
      return green_clip(r, px, py);
    int s = u1 > rV ? 1 : -1;
    A = s * a + (P >= 0 ? -f : f);
    B = s * b + (P >= 0 ? e : -e);
  } else {
    if (U < 0 && V > 0)
      return green_clip(r, px, py);
    int s = v1 > rU ? 1 : -1;
    A = -s * b + (U >= 0 ? e : -e);
    B = s * a + (U >= 0 ? f : -f);
  }
  I z = K - (A * (A >= 0 ? l : t) + B * (B >= 0 ? d : h));
  return area_mass(twice(t - l, h - d, std::abs(A), std::abs(B), z), r);
}

struct CacheEntry {
  I px = 0, py = 0, value = 0;
  int rid = -1;
  int at = -1;
};
constexpr unsigned cache_size = 1u << 13;
static std::vector<CacheEntry> cache(cache_size);
static std::uint64_t mix(std::uint64_t x) {
  x ^= x >> 30;
  x *= 0xbf58476d1ce4e5b9ULL;
  x ^= x >> 27;
  x *= 0x94d049bb133111ebULL;
  return x ^ (x >> 31);
}
I mass(int id, const Rect &r, I px, I py) {
  auto key = mix(std::uint64_t(px) * 19379771ULL ^ std::uint64_t(py) * 736859ULL ^
                 std::uint64_t(id) * 863891151ULL);
  auto &ent = cache[key & (cache_size - 1)];
  if (ent.at == cursor && ent.rid == id && ent.px == px && ent.py == py)
    return ent.value;
  I val = short_clip(r, px, py);
  I root = val ? isqrt(val) : 0;
  ent = {px, py, root, id, cursor};
  return root;
}
// Sum rank-one forms v v^t, with v the rounded-down square roots of
// three vertex masses. The support at z/q is a rigorous affine minorant.
// Floating point only selects candidates for z.
struct Triangle {
  I m[3][3] = {};
  void accumulate(I a, I b, I c) {
    if (!a || !b || !c)
      return;
    m[0][0] += a * a;
    m[0][1] += a * b;
    m[0][2] += a * c;
    m[1][1] += b * b;
    m[1][2] += b * c;
    m[2][2] += c * c;
  }
  I bound(I wanted) {
    if (wanted <= 0)
      return 0;
    if (std::min({m[0][0], m[1][1], m[2][2]}) < wanted)
      return 0;
    m[1][0] = m[0][1];
    m[2][0] = m[0][2];
    m[2][1] = m[1][2];
    I best = 0;
    constexpr I q = 65536;
    auto test = [&](double s, double t) {
      if (!std::isfinite(s) || !std::isfinite(t) || s < -.001 || t < -.001 || s + t > 1.001)
        return;
      I u = std::clamp<I>(std::llround(s * q), 0, q),
        v = std::clamp<I>(std::llround(t * q), 0, q - u);
      I z[3] = {q - u - v, u, v};
      W g[3] = {};
      for (int r = 0; r < 3; r++)
        for (int j = 0; j < 3; j++)
          g[r] += W(m[r][j]) * z[j];
      W h = 2 * W(q) * std::min({g[0], g[1], g[2]}) - W(z[0]) * g[0] - W(z[1]) * g[1] -
            W(z[2]) * g[2];
      if (h > 0)
        best = std::max(best, I(h / (W(q) * q)));
    };
    test(1. / 3, 1. / 3);
    if (best >= wanted)
      return best;
    const I a = m[1][1] - 2 * m[0][1] + m[0][0], c = m[2][2] - 2 * m[0][2] + m[0][0],
            b = m[1][2] - m[0][1] - m[0][2] + m[0][0];
    const I d = m[0][0] - m[0][1], e = m[0][0] - m[0][2];
    long double det = (long double)a * c - (long double)b * b;
    if (det > 0)
      test(double(((long double)d * c - (long double)e * b) / det),
           double(((long double)e * a - (long double)d * b) / det));
    if (best >= wanted)
      return best;
    if (a > 0)
      test(std::clamp(double(d) / a, 0., 1.), 0);
    if (c > 0)
      test(0, std::clamp(double(e) / c, 0., 1.));
    I a12 = m[2][2] - 2 * m[1][2] + m[1][1];
    double t = a12 > 0 ? std::clamp(double(m[1][1] - m[1][2]) / a12, 0., 1.) : 0;
    test(1 - t, t);
    return best;
  }
};

struct Header {
  I C, H, E, num, lo, bottom, hi;
  int start, count;
  I top;
};
bool strip_mode = false;
std::vector<Header> angles;
std::vector<int> all_rectangles;
void select_direction(int a) {
  cursor = a;
  auto d = angles.at(a);
  C = d.C;
  H = d.H;
  E = d.E;
  I num = d.num;
  a0 = nearest(W(G) * C, E);
  b0 = nearest(W(G) * H, E);
  e0 = nearest(W(G) * C * num, W(E) * AQ);
  f0 = nearest(W(G) * H * num, W(E) * AQ);
  c = double(C) / E;
  s = double(H) / E;
  side = G / 2 - 3;
  // The intersection of |u| + num/AQ |v| <= 1/2 and its transpose.
  // Conservative broad-phase rejections may discard mass only.
  nx = {W(AQ) * C - W(num) * H, W(AQ) * C + W(num) * H, -W(AQ) * H + W(num) * C,
        -W(AQ) * H - W(num) * C};
  ny = {W(AQ) * H + W(num) * C, W(AQ) * H - W(num) * C, W(AQ) * C + W(num) * H,
        W(AQ) * C - W(num) * H};
  ocap = W(E) * AQ * (G / 2);
  fill_edges(num);
}
long long changes = 0;

// A parent rectangle known to be enclosed stays enclosed under refinement.
// For every unresolved box, either try all relevant angular children, or
// split its center interval. Both triangles of a diagonal must pass.

bool decide(Box b, const std::vector<int> &src, I inherited, int depth) {
  if (++nodes > cap || depth > 94)
    return false;
  maxdepth = std::max(maxdepth, depth);
  I full = inherited;
  double xspread = 0, yspread = 0;
  Triangle tri[4];
  std::vector<int> rem;
  rem.reserve(src.size());
  I ps[4][2] = {{b.x0, b.y0}, {b.x1, b.y0}, {b.x0, b.y1}, {b.x1, b.y1}};
  // An overly aggressive exclusion can only remove nonnegative mass.
  const double radius = (c + s) * side + 8 + double(G) * angles[cursor].num / AQ;
  const double pad = 16;
  double xmin = b.x0 - radius - pad, xmax = b.x1 + radius + pad, ymin = b.y0 - radius - pad,
         ymax = b.y1 + radius + pad;
  for (int id : src) {
    const Rect &r = rs[id];
    if (r.X1 < xmin || r.X0 > xmax || r.Y1 < ymin || r.Y0 > ymax)
      continue;
    if (b.x1 - b.x0 <= G && b.y1 - b.y0 <= G) {
      const I l = r.X0 - b.x1, t = r.X1 - b.x0, d = r.Y0 - b.y1, h = r.Y1 - b.y0;
      const I K = (G / 2 + 8 + G * angles[cursor].num / AQ) * G;
      if (l > G || t < -G || d > G || h < -G)
        continue;
      if (l >= -2 * G && t <= 2 * G && d >= -2 * G && h <= 2 * G &&
          (a0 * l + b0 * d > K || a0 * t + b0 * h < -K || -b0 * t + a0 * d > K ||
           -b0 * l + a0 * h < -K))
        continue;
    }
    if (enclosed(r, b)) {
      full += r.m;
      continue;
    }
    rem.push_back(id);
    if (b.x1 - b.x0 > G / 8 || b.y1 - b.y0 > G / 8)
      continue;
    I v[4] = {};
    int present = 0;
    for (int j = 0; j < 4; j++) {
      I val = mass(id, r, ps[j][0], ps[j][1]);
      clips++;
      if (val > 0) {
        v[j] = val;
        present++;
      }
    }
    xspread += (double)(v[0] - v[1]) * (v[0] - v[1]) + (double)(v[2] - v[3]) * (v[2] - v[3]);
    yspread += (double)(v[0] - v[2]) * (v[0] - v[2]) + (double)(v[1] - v[3]) * (v[1] - v[3]);
    if (present < 3)
      continue;
    tri[0].accumulate(v[0], v[1], v[3]);
    tri[1].accumulate(v[0], v[2], v[3]);
    tri[2].accumulate(v[0], v[1], v[2]);
    tri[3].accumulate(v[1], v[2], v[3]);
  }
  I bound = full;
  if (bound < M) {
    for (int j : {0, 2}) {
      I a = tri[j].bound(M - full);
      if (a + full < M)
        continue;
      I d = tri[j + 1].bound(M - full);
      bound = std::max(bound, full + std::min(a, d));
      if (bound >= M)
        break;
    }
  }
  if (bound >= M) {
    leaves++;
    least = std::min(least, bound);
    return true;
  }
  const int here = cursor;
  const Header d = angles.at(here);
  // For a thin boundary strip split the long coordinate first.
  // This choice changes only which complete partition we try next.
  I span = strip_mode ? std::max(b.x1 - b.x0, b.y1 - b.y0) : std::min(b.x1 - b.x0, b.y1 - b.y0);
  if (d.count && span <= d.num * G * 4 / AQ) {
    changes++;
    for (int j = d.start; j < d.start + d.count; j++) {
      Box r = b;
      r.x0 = std::max(r.x0, angles.at(j).lo);
      r.y0 = std::max(r.y0, angles.at(j).bottom);
      r.x1 = std::min(r.x1, angles.at(j).hi);
      if (strip_mode)
        r.y1 = std::min(r.y1, angles.at(j).top);
      if (r.x1 < r.x0 || r.y1 < r.y0)
        continue;
      select_direction(j);
      if (!decide(r, rem, full, depth + 1))
        return false;
    }
    select_direction(here);
    return true;
  }
  if (std::max(b.x1 - b.x0, b.y1 - b.y0) <= 1) {
    std::cerr << "unresolved angle " << cursor << " " << b.x0 << " " << b.y0 << " bound " << bound
              << "\n";
    return false;
  }
  Box u = b, v = b;
  I w = b.x1 - b.x0, h = b.y1 - b.y0;
  bool byx = w >= h;
  if (std::max(w, h) < G / 7 && std::min(w, h) > 1 && w < 64 * h && h < 64 * w &&
      xspread + yspread > 0)
    byx = xspread > yspread;
  if (byx) {
    I k = b.x0 + (b.x1 - b.x0) / 2;
    u.x1 = k;
    v.x0 = k;
  } else {
    I k = b.y0 + (b.y1 - b.y0) / 2;
    u.y1 = k;
    v.y0 = k;
  }
  return decide(u, rem, full, depth + 1) && decide(v, rem, full, depth + 1);
}
int main(int argc, char **argv) {
  strip_mode = argc == 5 && std::string(argv[4]) == "strip";
  if (argc != 4 && !strip_mode)
    return 2;
  std::ifstream in(argv[1]), dir(argv[2]);
  cap = std::atoll(argv[3]);
  int k;
  in >> k;
  if (!in || k <= 0 || k > 400000)
    return 2;
  rs.resize(k);
  W total = 0;
  for (auto &r : rs) {
    in >> r.x0 >> r.y0 >> r.x1 >> r.y1 >> r.X0 >> r.Y0 >> r.X1 >> r.Y1 >> r.den >> r.m;
    if (!in || r.X0 < 0 || r.Y0 < 0 || r.X1 > 12 * G || r.Y1 > 12 * G ||
        !(r.X0 <= r.x0 && r.x0 < r.x1 && r.x1 <= r.X1) ||
        !(r.Y0 <= r.y0 && r.y0 < r.y1 && r.y1 <= r.Y1) || r.den <= 0 || r.m < 0 || r.m > 4 * M)
      return 2;
    // Bound all products, including the area * density conversion and the sum of affine supports.
    W rect2 = W(2) * (r.X1 - r.X0) * (r.Y1 - r.Y0);
    if (rect2 <= 0 || rect2 >= ((W(1) << 126) + r.den - 1) / r.den ||
        ((rect2 * r.den) / (W(2) * G * G / (M / DS))) > W(5) * M)
      return 2;
    total += r.m;
  }
  if (total > 400 * M)
    return 2;
  int N;
  dir >> N;
  if (!dir || N < 1 || N > 200000)
    return 2;
  Box root;
  for (int a = 0; a < N; ++a) {
    I Twhole, Trem;
    Box b;
    dir >> C >> H >> E >> Twhole >> Trem >> b.x0 >> b.y0 >> b.x1 >> b.y1;
    if (!dir || C <= 0 || H < 0 || E <= 0 || C > E || H > E || E > 10000000000000LL || Twhole < 0 ||
        Twhole > G || Trem < 0 || Trem >= E)
      return 2;

    I num;
    dir >> num;
    if (!dir || num <= 0 || num > AQ / 20 || Twhole != G / 2 || Trem != 0 ||
        ab(W(C) * C + W(H) * H - W(E) * E) != 0)
      return 2;

    int start, count;
    dir >> start >> count;
    if (!dir || start <= a || count < 0 || count > 3 || start > N - count || b.x0 < 0 ||
        b.x0 > b.x1 || b.x1 > 12 * G || b.y0 < 0 || b.y0 > b.y1 || b.y1 > 12 * G)
      return 2;
    angles.push_back({C, H, E, num, b.x0, b.y0, b.x1, start, count, b.y1});
    if (a == 0)
      root = b;
  }
  all_rectangles.resize(k);
  std::iota(all_rectangles.begin(), all_rectangles.end(), 0);
  select_direction(0);
  bool ok = decide(root, all_rectangles, 0, 0);
  std::cout << (ok ? "PASS" : "UNDECIDED") << " " << nodes << " " << leaves << " " << clips << " "
            << maxdepth << " " << (ok ? least : 0) << " " << changes << "\n";
  return ok ? 0 : 1;
}
