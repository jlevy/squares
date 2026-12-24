/* Access to the bounds of the "faster check" of issue 1416 for r1405_diff.py, the
 * differential test of the 1405 lane. Written after the folder's PROOF.md, src/cover.h
 * and src/replay.c were read.
 *
 * It includes the folder's src/replay.c unchanged (which includes src/cover.h), as the
 * folder's own src/probe.c does, and exports the four functions the test calls, under
 * the names asa.jp's harness exact/test_exact.c uses:
 *
 *   t_load      the folder's init() on the table, and its read_guide() on the file named
 *               by the environment variable R1416_GUIDE
 *   t_info      2: the number of start columns; 3: the largest u
 *   t_bound     out[1] the paired-line bound, out[2] the first-order bound, out[0] the
 *               larger; each with the folder's revised area term
 *   t_accepted  walks the guide's tree of one root and keeps leaves at random, each
 *               with the bound the replay computes for it; -1 if a leaf is not positive
 *
 *   gcc -O2 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
 *       -shared -fPIC -I SRC/s476_proof/src r1416_fast_shim.c -o fast_shim.so
 */
#define TEST_ONLY
#include "replay.c"

static unsigned char *guide_data;
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

int t_load(const char *name) {
  init(name);
  const char *guide = getenv("R1416_GUIDE");
  if (!guide) return -1;
  guide_data = read_guide(guide);
  fflush(stdout);
  return 8;
}

i64 t_info(int k) { return k == 2 ? NJ : k == 3 ? UMAX : 0; }

void t_bound(const i64 *b, i64 *out) {
  Box B = {b[0], b[1], b[2], b[3], b[4], b[5]};
  Ctx k;
  out[0] = out[1] = out[2] = FAIL;
  if (!prepare(&B, &k)) return;
  i64 w[3] = {0, 0, 0};
  out[1] = paired(&B, &k);
  out[2] = sat(first_order(&k, w));
  out[0] = max64(out[1], out[2]);
}

int t_accepted(int i, int j, int r, uint64_t seed, int rate, int cap, i64 *out) {
  rs = seed * 2654435761u + 88172645463325252ull;
  int id = i * COLUMN + j * 144 * NU + r, m = 0, sp = 0;
  const unsigned char *p = line[id], *end = line[id + 1] - 1;
  Box pending[160];
  pending[sp++] = root(id);
  while (sp) {
    if (p >= end) return -2;
    Box b = pending[--sp];
    unsigned char op = *p++;
    if (op == 'x' || op == 'y' || op == 'u') {
      if (sp + 2 > 160) return -2;
      halve(&b, op == 'x' ? 0 : op == 'y' ? 1 : 2, &pending[sp + 1], &pending[sp]);
      sp += 2;
    } else if (op == 'T' || op == 'P') {
      Ctx k;
      if (!prepare(&b, &k)) return -1;
      i64 w[3] = {0, 0, 0};
      i64 v = op == 'T' ? sat(first_order(&k, w)) : paired(&b, &k);
      if (v <= 0) return -1;
      if (m < cap && rnd() % (uint64_t)rate == 0) {
        i64 *o = out + 7 * m++;
        o[0] = b.X0; o[1] = b.X1; o[2] = b.Y0; o[3] = b.Y1; o[4] = b.U0; o[5] = b.U1; o[6] = v;
      }
    } else if (op != 'Q') return -2;
  }
  return m;
}
