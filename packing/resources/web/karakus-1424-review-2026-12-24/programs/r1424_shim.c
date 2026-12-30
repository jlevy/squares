/* Access to the functions of the verifier of issue 1424 for r1424_diff.py. Written after
 * PROOF.md, cover.h, verify.c, probe.c, verify.py and audit.py of the folder were read.
 *
 * It includes the folder's verify.c unchanged (which includes cover.h) with its `main`
 * renamed, as the folder's probe.c includes cover.h, and exports:
 *
 *   t_load      the folder's init(): header, entries, mass with c = 8, tables, UMAX
 *   t_load_any  the same steps without init()'s demand that c = 8, for synthetic tables;
 *               the header must still name the board and the mesh of the build
 *   t_info      0: cells per side; 1: side; 2: start columns; 3: largest u; 4: the
 *               subtraction SLACK; 5: cells per coordinate unit; 6: roots; 7: ALTERNATE
 *   t_ctx       prepare(): out = F0, G[0..2], V[0..2], hx, hy, ht, x, y, U; 0 if refused
 *   t_bound     out[0] what verify.c's trial() returns, out[1] the paired bound,
 *               out[2] the first-order bound, out[3] lines_small alone
 *   t_tree      verify.c's search of one root, without its exit on an unresolved box:
 *               keeps accepted leaves and refused parents at random, each with its
 *               bound; returns their number, or -1 if a box was left unresolved
 *   t_angle     angle(U): C, S
 *   t_pair      pairmin() on a Pair given by its ten numbers, and its integrand
 *
 *   gcc -O2 -DBOARD=20 -DALTERNATE=0 -fsanitize=signed-integer-overflow,shift \
 *       -fsanitize-undefined-trap-on-error -shared -fPIC -I SRC r1424_shim.c -o shim.so
 *
 * SRC is the directory that holds verify.c and cover.h, or a mutated copy of both. */
#define main r1424_verify_main
#include "verify.c"
#undef main

int t_load(const char *name) {
  init(name);
  fflush(stdout);
  return 8;
}

int t_load_any(const char *name) {
  FILE *f = fopen(name, "rb");
  char tag[16];
  int k0, q0;
  long long scale;
  if (!f || fscanf(f, "%15s %d %d %lld", tag, &k0, &q0, &scale) != 4 || strcmp(tag, "FINITE") ||
      k0 != KK || q0 != q || scale != SC)
    return -1;
  int c = load_finite(f);
  fclose(f);
  tables();
  UMAX = isqrt2();
  fflush(stdout);
  return c;
}

i64 t_info(int k) {
  return k == 0 ? n : k == 1 ? N : k == 2 ? NJ : k == 3 ? UMAX : k == 4 ? SLACK : k == 5 ? SUBCELLS :
         k == 6 ? ROOTS : ALTERNATE;
}

int t_ctx(const i64 *b, i64 *out) {
  Box B = {b[0], b[1], b[2], b[3], b[4], b[5]};
  Ctx k;
  if (!prepare(&B, &k)) return 0;
  out[0] = sat(k.F0);
  for (int e = 0; e < 3; e++) { out[1 + e] = sat(k.G[e]); out[4 + e] = sat(k.V[e]); }
  out[7] = k.hx; out[8] = k.hy; out[9] = k.ht; out[10] = k.x; out[11] = k.y; out[12] = k.a.U;
  return 1;
}

void t_bound(const i64 *b, i64 *out) {
  Box B = {b[0], b[1], b[2], b[3], b[4], b[5]};
  Ctx k;
  i64 w[3] = {0, 0, 0};
  int kind;
  out[0] = out[1] = out[2] = out[3] = FAIL;
  out[0] = trial(&B, w, &kind);
  if (!prepare(&B, &k)) return;
  out[1] = paired(&B, &k);
  out[2] = sat(first_order(&k, w));
  out[3] = lines_small(&B, &k);
}

static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

/* out: rows of 8: the box, the bound, and 1 for an accepted leaf, 0 for a refused box */
int t_tree(int id, uint64_t seed, int rate, int cap, i64 *out) {
  rs = seed * 2654435761u + 88172645463325252ull;
  Box pending[160];
  int sp = 0, m = 0;
  pending[sp++] = root(id);
  while (sp) {
    Box b = pending[--sp];
    if (outside(&b)) continue;
    i64 w[3] = {0, 0, 0};
    int kind;
    i64 lb = trial(&b, w, &kind);
    if (m < cap && rnd() % (uint64_t)rate == 0) {
      i64 *o = out + 8 * m++;
      o[0] = b.X0; o[1] = b.X1; o[2] = b.Y0; o[3] = b.Y1; o[4] = b.U0; o[5] = b.U1; o[6] = lb;
      o[7] = lb > 0;
    }
    if (lb > 0) continue;
    i64 h[3] = {b.X1 - b.X0, b.Y1 - b.Y0, 24 * ((b.U1 - b.U0) >> 2)};
    i64 largest = max64(h[0], max64(h[1], h[2]));
    if (largest < ((i64)1 << 14) || sp + 2 > 160) return -1;
    if (ALTERNATE) w[2] += w[2] / 2; else w[2] *= 2;
    const i64 *score = kind ? w : h;
    int d = -1;
    for (int e = 0; e < 3; e++)
      if (h[e] >= (largest >> 2) && (d < 0 || score[e] > score[d])) d = e;
    if (d < 0) return -1;
    halve(&b, d, &pending[sp + 1], &pending[sp]);
    sp += 2;
  }
  return m;
}

void t_angle(i64 U, i64 *out) { Ang a = angle(U); out[0] = a.C; out[1] = a.S; out[2] = a.Nn; out[3] = a.W; }

/* v: Y0, Y1, u0, u1, t1sq, S0, C1, SC0, C0, S1 */
static Pair pair_of(const i64 *v) {
  Pair p = {v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9]};
  return p;
}
i64 t_pair(int la, int lb, i64 w0, i64 w1, const i64 *v) {
  Pair p = pair_of(v);
  return pairmin(la, lb, w0, w1, &p);
}
i64 t_pair_value(int la, int lb, i64 w, const i64 *v) {
  Pair p = pair_of(v);
  return (la < 0 ? 0 : philo(la, Hi(&p, w))) - (lb < 0 ? 0 : phihi(lb, Lo(&p, w)));
}
