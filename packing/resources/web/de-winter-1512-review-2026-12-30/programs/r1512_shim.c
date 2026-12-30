/* Access to the functions of the checker of issue 1512 (s720_proof/verify.c) for
 * r1512_diff.py. Written after verify.c and the four notes under extend/ were read.
 *
 * It includes verify.c unchanged with NO_MAIN, which the file provides for, and
 * exports the names of the 1424 packet's shim:
 *
 *   t_load_any  main()'s steps for a FINITE table of mesh 24 of any side, without its
 *               demand that the side is 27 and that c = 9, for synthetic tables;
 *               returns c, or -1
 *   t_info      0: cells per side; 1: side; 2: start columns; 3: largest u; 4: SLACK;
 *               5: 1 if the eight-lane path was compiled, else 0
 *   t_ctx       prepare(): out = F0, G[0..2], V[0..2], hx, hy, ht, x, y, U; 0 if refused
 *   t_bound     out[0] what bound() returns; out[1] the paired bound; out[2] the
 *               first-order bound; out[3] lines_small alone
 *   t_tree      search() of one start box, without its stop at an unresolved box: keeps
 *               accepted leaves and refused parents at random, each with its bound;
 *               returns their number, or -1 if a box was left unresolved
 *   t_angle     angle(U): C, S, Nn, W
 *   t_pair      pairmin() on a Pair given by its ten numbers; t_pair_value its integrand
 *
 * first_tilt is set as main() sets it: 1 exactly for boxes inside the first interval
 * of u, [0, 2^(M-6)]. A box across 2^(M-6) never occurs in the search and is refused
 * here by t_ctx and t_bound (return 0, and FAIL in every field).
 *
 *   gcc -O2 -march=native [-DQ24_SCALAR] -fsanitize=signed-integer-overflow,shift \
 *       -fsanitize-undefined-trap-on-error -shared -fPIC -I SRC r1512_shim.c -o shim.so
 *
 * SRC is the directory that holds verify.c, or a mutated copy of it. */
#define NO_MAIN
#include "verify.c"

int t_load_any(const char *name) {
  char tag[16];
  long long sc;
  int qq, a;
  FILE *f = fopen(name, "r");
  if (!f || fscanf(f, "%15s %d %d %lld", tag, &a, &qq, &sc) != 4 || strcmp(tag, "FINITE") || qq != q)
    return -1;
  SH = 0;
  while (SH < 16 && sc != (long long)1 << (32 - SH)) SH++;
  if (sc != (long long)1 << (32 - SH)) return -1;
  SC = (i64)1 << 32;
  N = KK = a;
  int c = load_finite(f);
  NJ = (N + 1) / 2;
  fclose(f);
  tables();
  UMAX = isqrt2();
  fflush(stdout);
  return c;
}

i64 t_info(int k) {
#ifdef Q24_VECTOR
  const int lanes = 1;
#else
  const int lanes = 0;
#endif
  return k == 0 ? n : k == 1 ? N : k == 2 ? NJ : k == 3 ? UMAX : k == 4 ? SLACK : lanes;
}

static int set_slab(const Box *b) {
  const i64 edge_of_first = (i64)1 << (M - 6);
  if (b->U1 <= edge_of_first) { first_tilt = 1; return 1; }
  if (b->U0 >= edge_of_first) { first_tilt = 0; return 1; }
  return 0;
}

int t_ctx(const i64 *b, i64 *out) {
  Box B = {b[0], b[1], b[2], b[3], b[4], b[5]};
  Ctx k;
  if (!set_slab(&B) || !prepare(&B, &k)) return 0;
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
  if (!set_slab(&B)) return;
  out[0] = bound(&B, w, &kind);
  if (!prepare(&B, &k)) return;
  i64 ls = lines_small(&B, &k);
  out[3] = ls;
  if (ls != FAIL)
    out[1] = sat(k.F0 - SLACK + ls - hterm(k.hx, abs128(k.G[0]) + 1 + k.V[0], F) -
                 hterm(k.hy, abs128(k.G[1]) + 1 + k.V[1], F) - hterm(k.ht, abs128(k.G[2]) + 1 + k.V[2], R));
  out[2] = sat(first_order(&k, w));
}

static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

/* The start box of main(): column i, row j, cell (cx, cy), interval cu of u. */
static Box root_box(int i, int j, int cx, int cy, int cu) {
  Box b = {to64(q * i + cx) << F, to64(q * i + cx + 1) << F, to64(q * j + cy) << F, to64(q * j + cy + 1) << F,
           (i64)cu << (M - 6), min64(UMAX, to64(cu + 1) << (M - 6))};
  return b;
}

/* out: rows of 8: the box, the bound, and 1 for an accepted leaf, 0 for a refused box.
 * The loop is search() of verify.c with the record added and the stop removed. */
int t_tree(int i, int j, int cx, int cy, int cu, uint64_t seed, int rate, int cap, i64 *out) {
  rs = seed * 2654435761u + 88172645463325252ull;
  int room = 256, sp = 0, m = 0, unresolved = 0;
  Box *st = malloc(room * sizeof(Box));
  st[sp++] = root_box(i, j, cx, cy, cu);
  first_tilt = (cu == 0);
  i64 boxes = 0;
  while (sp) {
    Box b = st[--sp];
    if (outside(&b)) continue;
    i64 w[3] = {0, 0, 0};
    int kind;
    i64 lb = bound(&b, w, &kind);
    boxes++;
    if (m < cap && rnd() % (uint64_t)rate == 0) {
      i64 *o = out + 8 * m++;
      o[0] = b.X0; o[1] = b.X1; o[2] = b.Y0; o[3] = b.Y1; o[4] = b.U0; o[5] = b.U1; o[6] = lb;
      o[7] = lb > 0;
    }
    if (lb > 0) continue;
    i64 h[3] = {b.X1 - b.X0, b.Y1 - b.Y0, (2 * q) * ((b.U1 - b.U0) >> 2)}, hm = max64(h[0], max64(h[1], h[2]));
    int d = -1;
    Box u, v;
    if (hm < ((i64)1 << 14) || boxes > 4000000) { unresolved = 1; break; }
    int okd[3];
    for (int e = 0; e < 3; e++) okd[e] = h[e] >= (hm >> 11);
    if (!first_tilt && h[0] == ONE && h[1] == ONE && h[2] >= ONE / 2) d = 2;
    else if (kind) { for (int e = 0; e < 3; e++) if (okd[e] && (d < 0 || w[e] > w[d])) d = e; }
    else {
      i128 bs = 0;
      for (int e = 0; e < 3; e++) if (okd[e]) {
        halve(&b, e, &u, &v);
        i64 ww[3];
        int kk;
        i64 p = bound(&u, ww, &kk), r = bound(&v, ww, &kk);
        i128 sc = (i128)min64(p, 1) + min64(r, 1);
        if (d < 0 || sc > bs) { bs = sc; d = e; }
      }
    }
    halve(&b, d, &u, &v);
    if (sp + 2 >= room) { room *= 2; st = realloc(st, room * sizeof(Box)); }
    st[sp++] = u;
    st[sp++] = v;
  }
  free(st);
  return unresolved ? -1 : m;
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
