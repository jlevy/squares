/* Access to the functions of asa.jp's checker (exact/verify_exact.c at c3938276, the
 * program the review of issue 1405 audited) under the names of r1424_shim.c, so that
 * r1424_diff.py can put the two checkers side by side on one measure. Written after
 * both programs were read. It includes verify_exact.c unchanged with NO_MAIN, as the
 * source's own exact/test_exact.c does, and sets the globals that file's main() sets
 * for a FINITE table. The mesh of this checker is 12 and is not a parameter.
 *
 *   gcc -O2 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
 *       -shared -fPIC -I ASA/exact r1424_shim_asa.c -o shim_asa.so */
#define NO_MAIN
#include "verify_exact.c"

int t_load_any(const char *name) {
  char tag[16];
  long long sc;
  int qq, a;
  FILE *f = fopen(name, "r");
  if (!f || fscanf(f, "%15s %d %d %lld", tag, &a, &qq, &sc) != 4 || strcmp(tag, "FINITE") || qq != q)
    return -1;
  SC = sc;
  finite = 1;
  N = KK = a;
  int c = load_finite(f);
  NJ = (N + 1) / 2;
  fclose(f);
  tables();
  UMAX = isqrt2();
  fflush(stdout);
  return c;
}
int t_load(const char *name) { return t_load_any(name); }

i64 t_info(int k) {
  return k == 0 ? n : k == 1 ? N : k == 2 ? NJ : k == 3 ? UMAX : k == 4 ? SLACK : k == 5 ? 1 :
         k == 6 ? (i64)NJ * NJ * 144 * 27 : 0;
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
  out[0] = bound(&B, w, &kind);
  if (!prepare(&B, &k)) return;
  i64 ls = lines_small(&B, &k);
  out[3] = ls;
  if (ls != FAIL)
    out[1] = sat(k.F0 - SLACK + ls - hterm(k.hx, abs128(k.G[0]) + 1 + k.V[0], F) -
                 hterm(k.hy, abs128(k.G[1]) + 1 + k.V[1], F) - hterm(k.ht, abs128(k.G[2]) + 1 + k.V[2], R));
  out[2] = sat(first_order(&k, w));
}
