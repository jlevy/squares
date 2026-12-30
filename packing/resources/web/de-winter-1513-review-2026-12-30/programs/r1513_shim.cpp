// Test shim around the area engine's clipping primitives, by lane-r1513 (controls E2).
//
// It includes the source's engine/smallhigh/speedup/split.cpp unchanged (or a mutated
// copy), with its main renamed, and calls three of its functions on cases read from
// standard input: short_clip, green_clip and enclosed. It decides nothing; r1513_clip.py
// compares what it prints with exact rational geometry.
//
// Build: g++ -O2 -std=c++17 -DSPLIT_PATH='"/path/to/split.cpp"' r1513_shim.cpp -o shim
// Input, one case a line: C H E num  x0 y0 x1 y1  px py  bw bh
// Output, one line a case: short_clip green_clip enclosed inner
#define main engine_main
#include SPLIT_PATH
#undef main

int main() {
  I c0, h0, e1, num, x0, y0, x1, y1, px, py, bw, bh;
  while (std::cin >> c0 >> h0 >> e1 >> num >> x0 >> y0 >> x1 >> y1 >> px >> py >> bw >> bh) {
    angles.clear();
    directions.clear();
    angles.push_back({c0, h0, e1, num, 0, 0, 0, 1, 0, 0});
    directions.resize(1);
    select_direction(0);
    Rect r{x0, y0, x1, y1, x0, y0, x1, y1, DS, 0, 0};
    r.inner = area_mass(W(2) * (x1 - x0) * (y1 - y0), r);
    I shortcut = short_clip(r, px, py);
    I green = green_clip<W>(r, px, py);
    bool inside = enclosed(r, Box{px, py, px + bw, py + bh});
    std::cout << shortcut << " " << green << " " << (inside ? 1 : 0) << " " << r.inner << "\n";
  }
  return 0;
}
