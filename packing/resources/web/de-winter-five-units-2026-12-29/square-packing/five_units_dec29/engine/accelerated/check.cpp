// Adapted from ../smallhigh/speedup/batch_split.cpp by OpenAI ChatGPT and Codex.
// Batch reader. One immutable grid per process. See NOTES.md.
#define main one_tree
#include "../smallhigh/speedup/split.cpp"
#undef main
#include "spatial.h"
#include "group.h"

// Each call starts at the top of a complete tree. On failure, restore
// the incoming radii and retry that entire root with the archived path.
static bool cover_root(Box root) {
  const auto original = angles;
  if (!strip_mode) {
    for (auto &row : angles) {
      // t = H/(C+E), u >= max(0,t-num/(2AQ)). See NOTES.md.
      I t = I(W(AQ)*row.H/(row.C+row.E));
      W den = W(2)*AQ*AQ + W(t)*std::max(I(0),2*t-row.num);
      row.num = I((W(2)*AQ*AQ*row.num+den-1)/den);
    }
    directions.resize(angles.size());
    select_direction(0);
    if (periodic_cover::cover(root)) return true;
    std::cerr << "Retrying a full root with the original traversal.\n";
    angles = original;
    directions.clear();
    nodes = leaves = clips = changes = 0;
    maxdepth = 0;
    least = std::numeric_limits<I>::max();
  }
  directions.resize(angles.size());
  select_direction(0);
  return decide(root, all_rectangles, 0, 0);
}

// Keep the integer checker's original grid checks.
static bool grid_input(std::istream &in) {
  int k;
  in >> k;
  if (!in || k <= 0 || k > 400000)
    return false;
  rs.resize(k);
  W total = 0;
  for (auto &r : rs) {
    in >> r.x0 >> r.y0 >> r.x1 >> r.y1 >> r.X0 >> r.Y0 >> r.X1 >> r.Y1 >> r.den >> r.m;
    if (!in || r.X0 < 0 || r.Y0 < 0 || r.X1 > 12 * G || r.Y1 > 12 * G ||
        !(r.X0 <= r.x0 && r.x0 < r.x1 && r.x1 <= r.X1) ||
        !(r.Y0 <= r.y0 && r.y0 < r.y1 && r.y1 <= r.Y1) || r.den <= 0 || r.m < 0 || r.m > 4 * M)
      return false;
    // Bound all products, including the area * density conversion and the sum of affine supports.
    W rect2 = W(2) * (r.X1 - r.X0) * (r.Y1 - r.Y0);
    if (rect2 <= 0 || rect2 >= ((W(1) << 126) + r.den - 1) / r.den ||
        ((rect2 * r.den) / (W(2) * G * G / (M / DS))) > W(5) * M)
      return false;
    r.inner = area_mass(W(2) * (r.x1-r.x0) * (r.y1-r.y0), r);
    total += r.m;
  }
  if (total > 400 * M)
    return false;
  all_rectangles.reserve(k);
  for (int i = 0; i < k; i++)
    all_rectangles.emplace_back(i);
  return true;
}

// Read one complete angle tree. No direction-dependent result is reused
// across roots, even if the same grid and root index occur twice.
static bool run_tree(std::istream &dir, int index) {
  angles.clear();
  directions.clear();
  nodes = leaves = clips = changes = 0;
  maxdepth = 0;
  least = std::numeric_limits<I>::max();
  int N;
  dir >> N;
  if (!dir || N < 1 || N > 200000)
    return false;
  Box root;
  for (int a = 0; a < N; ++a) {
    I Twhole, Trem;
    Box b;
    dir >> C >> H >> E >> Twhole >> Trem >> b.x0 >> b.y0 >> b.x1 >> b.y1;
    if (!dir || C <= 0 || H < 0 || E <= 0 || C > E || H > E || E > 10000000000000LL || Twhole < 0 ||
        Twhole > G || Trem < 0 || Trem >= E)
      return false;

    I num;
    dir >> num;
    if (!dir || num <= 0 || num > AQ / 20 || Twhole != G / 2 || Trem != 0 ||
        ab(W(C) * C + W(H) * H - W(E) * E) != 0)
      return false;

    int start, count;
    dir >> start >> count;
    if (!dir || start <= a || count < 0 || count > 3 || start > N - count || b.x0 < 0 ||
        b.x0 > b.x1 || b.x1 > 12 * G || b.y0 < 0 || b.y0 > b.y1 || b.y1 > 12 * G)
      return false;
    angles.push_back({C, H, E, num, b.x0, b.y0, b.x1, start, count, b.y1});
    if (a == 0)
      root = b;
  }
  if (!cover_root(root))
    return false;
  std::cout << "PASS " << index << " " << nodes << " " << leaves << " " << clips << " "
            << maxdepth << " " << least << " " << changes << "\n";
  return true;
}

#ifndef PACKED_ANGLES
int main(int argc, char **argv) {
  if (argc != 5 || std::string(argv[1]) != "--batch")
    return one_tree(argc, argv);
  strip_mode = std::string(argv[4]) == "strip";
  if (!strip_mode && std::string(argv[4]) != "full")
    return 2;
  cap = 30000000;
  std::ifstream grid(argv[2]), stream(argv[3]);
  if (!grid_input(grid))
    return 2;
  int count;
  if (!(stream >> count) || count < 1 || count > 168)
    return 2;
  for (int i = 0; i < count; i++)
    if (!run_tree(stream, i))
      return 1;
  std::string extra;
  if (stream >> extra)
    return 2;
  return 0;
}
#endif
