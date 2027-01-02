// r1550_driver.cpp: two uses of the author's verify.cpp (issue 1550, folder lower_bounds_jan01) without its
// main and without a tree file. Written for the stage 4 review of issue 1550.
//
// The author's file is included as it is, with its main renamed, the way his own tests/boxes.cpp includes it:
//
//   g++ -O2 -std=c++17 -DVERIFY_CPP='"/path/to/lower_bounds_jan01/verify.cpp"' r1550_driver.cpp -o r1550_driver -lpthread
//
// Every function called below (readTable, makeStart, enough, halve, enoughOrHalve) is the author's, unchanged.
//
//   r1550_driver dump TABLE.dat
//       prints SIDE, U, the charts and the starting boxes that makeStart builds, as integers in units of
//       2^-40, for r1550_startcover.py to check that they cover the domain. Decides nothing.
//
//   r1550_driver search TABLE.dat DEPTH
//       the author's test enough() on every starting box, halving a box that fails in the fixed order x, y, t
//       (his enoughOrHalve, with DEPTH in place of 12) and reading no tree. It prints PROVED only if the mass
//       is below n times the threshold and every starting box is certified; otherwise it names the first
//       starting box that was not. One thread. The two lines that set the threshold and compare the mass are
//       copied from the author's main, which cannot be called.
//       It uses the author's bound, so it is not an independent check of that bound: it shows what the bound
//       decides on a table for which no tree exists (a changed side, a changed height). Halving in a fixed
//       order needs far more boxes than the author's trees, so a whole table takes long.
//
//   r1550_driver widths TABLE.dat TREE
//       replays the author's tree as his main does and prints the number of last boxes, the deepest
//       halving, and the least part of a chart that a last box spans, for the boxes whose slopes start
//       at 0 (Step 6) and for the others. Decides nothing; it measures how far the trees stay from the
//       least part (2^-28) that the program allows.
//
//   r1550_driver at TABLE.dat DEPTH X Y T
//       the same, on the starting boxes that hold the tile with centre (X, Y) and slope T only (binary64
//       is used to pick them, with a tolerance that can only add boxes). A partial run, and it says so:
//       it is for a tile at which another program has found the claim below the threshold.
#define main author_main
#include VERIFY_CPP
#undef main

int main(int argc, char** argv) {
    if (argc < 3) { printf("r1550_driver dump TABLE | search TABLE DEPTH\n"); return 1; }
    int n, rows; Int tn, td, W; Big mass;
    if (!readTable(argv[2], n, tn, td, W, mass, rows)) { printf("the table cannot be read\n"); return 1; }
    need = (Int)divUp((Big)W * tn, td) << 24;                     // as in the author's main
    const bool below = mass * td < (Big)n * W * tn * U;           // as in the author's main
    if (!strcmp(argv[1], "dump")) {
        if (!makeStart()) { printf("the starting boxes cannot be made\n"); return 3; }
        printf("SIDE %d U %d ONE %lld charts %zu boxes %zu\n", SIDE, U, (long long)ONE, chart.size(), start.size());
        for (size_t i = 0; i < chart.size(); i++) {
            const Chart& c = chart[i];
            printf("C %zu %lld %lld %lld %lld %d %d\n", i, (long long)c.a0, (long long)c.b0, (long long)c.a1, (long long)c.b1, (int)c.near, c.critical);
        }
        for (const Box& b : start)
            printf("B %d %d %lld %lld %lld %lld %lld %lld\n", b.cx, b.cy, (long long)b.x0, (long long)b.x1, (long long)b.y0, (long long)b.y1, (long long)b.t0, (long long)b.t1);
        return 0;
    }
    if (!strcmp(argv[1], "widths")) {  // the tree replayed as in the author's main; the least part of a last box
        if (argc < 4 || !makeStart()) { printf("no tree named, or the starting boxes cannot be made\n"); return 3; }
        std::vector<unsigned char> mark; FILE* in = fopen(argv[3], "rb"); if (!in) { printf("no tree\n"); return 4; }
        for (int c; (c = fgetc(in)) != EOF;) for (int i = 0; i < 4; i++) mark.push_back(c >> 2 * i & 3);
        fclose(in);
        size_t at = 0, last = 0, lastSmall = 0; std::vector<Box> todo; int deepest = 0;
        Int least[2][3]; for (auto& row : least) for (Int& v : row) v = ONE;   // [slope range starts at 0][x, y, t]
        std::vector<int> depth;
        for (const Box& s0 : start) for (todo = {s0}, depth = {0}; !todo.empty();) {
            const Box b = todo.back(); todo.pop_back(); const int dp = depth.back(); depth.pop_back(); Box p, q;
            if (at >= mark.size()) { printf("the tree is too short\n"); return 4; }
            const int m = mark[at++];
            if (m == 3) {
                last++; const int k = b.t0 == 0; lastSmall += k; deepest = std::max(deepest, dp);
                least[k][0] = std::min(least[k][0], b.x1 - b.x0); least[k][1] = std::min(least[k][1], b.y1 - b.y0); least[k][2] = std::min(least[k][2], b.t1 - b.t0);
            } else { if (!halve(b, m, p, q)) { printf("a box is too small\n"); return 4; } todo.push_back(q); todo.push_back(p); depth.push_back(dp + 1); depth.push_back(dp + 1); }
        }
        printf("side %d/%d: %zu last boxes, %zu of them with slopes from 0; deepest %d halvings\n", SIDE, U, last, lastSmall, deepest);
        for (int k = 0; k < 2; k++)
            printf("  %s: least part in x 2^%.0f, in y 2^%.0f of a chart; least range of slopes %.3e\n", k ? "slopes from 0    " : "slopes above 0   ",
                   log2((double)least[k][0] / ONE), log2((double)least[k][1] / ONE), (double)least[k][2] / ONE);
        return 0;
    }
    const bool at = !strcmp(argv[1], "at");
    if ((strcmp(argv[1], "search") && !at) || argc < (at ? 7 : 4)) { printf("unknown command\n"); return 1; }
    const int depth = atoi(argv[3]);
    const double ax = at ? atof(argv[4]) : 0, ay = at ? atof(argv[5]) : 0, att = at ? atof(argv[6]) : 0;
    printf("r1550_driver search: side %d/%d, %d rows, n %d, threshold %lld/%lld, mass %s n times the threshold, depth %d\n", SIDE, U, rows, n, (long long)tn, (long long)td, below ? "below" : "NOT below", depth);
    if (!below) { printf("NOT PROVED: the mass\n"); return 2; }
    if (!makeStart()) { printf("the starting boxes cannot be made\n"); return 3; }
    size_t total = 0, failed = 0, first = 0;
    size_t tried = 0;
    for (size_t q = 0; q < start.size(); q++) {
        size_t count = 0;
        if (at) {  // keep only the starting boxes that hold the tile
            const Box& b = start[q]; const double one = (double)ONE, e = 1e-9;
            if (att < b.t0 / one - e || att > b.t1 / one + e) continue;
            bool in = true;
            for (int k = 0; k < 2 && in; k++) {
                const Chart& c = chart[k ? b.cy : b.cx]; const double v = k ? ay : ax, l0 = (k ? b.y0 : b.x0) / one, l1 = (k ? b.y1 : b.x1) / one;
                const double p0 = c.a0 / one + c.b0 / one * att, p1 = c.a1 / one + c.b1 / one * att;
                const double lo = (1 - l0) * p0 + l0 * p1, hi = (1 - l1) * p0 + l1 * p1;
                if (v < lo - e || v > hi + e) in = false;
            }
            if (!in) continue;
        }
        tried++;
        if (!enoughOrHalve(start[q], depth, 0, count)) { if (!failed) first = q; failed++; }
        total += count;
        if (failed) break;  // one starting box that is not certified decides the run
    }
    printf("%zu starting boxes, %zu of them tried, %zu boxes tested\n", start.size(), tried, total);
    if (at) printf("NOTE: only the starting boxes that hold the tile (%.12f, %.12f, %.12f); this run does not decide the table\n", ax, ay, att);
    if (at && !tried) { printf("NOT PROVED: no starting box holds the tile\n"); return 6; }
    if (failed) {
        const Box& b = start[first]; const Chart &cx = chart[b.cx], &cy = chart[b.cy];
        printf("NOT PROVED: starting box %zu is not certified to depth %d: slopes [%.9f, %.9f], x chart (%.9f + %.3f t, %.9f + %.3f t) part [%.4f, %.4f], y chart (%.9f + %.3f t, %.9f + %.3f t) part [%.4f, %.4f]\n",
               first, depth, (double)b.t0 / ONE, (double)b.t1 / ONE, (double)cx.a0 / ONE, (double)cx.b0 / ONE, (double)cx.a1 / ONE, (double)cx.b1 / ONE, (double)b.x0 / ONE, (double)b.x1 / ONE,
               (double)cy.a0 / ONE, (double)cy.b0 / ONE, (double)cy.a1 / ONE, (double)cy.b1 / ONE, (double)b.y0 / ONE, (double)b.y1 / ONE);
        return 5;
    }
    if (at) { printf("the starting boxes tried are certified\n"); return 0; }
    printf("PROVED without a tree: %d unit squares do not fit in a square of side below %d/%d\n", n, SIDE, U);
    return 0;
}
