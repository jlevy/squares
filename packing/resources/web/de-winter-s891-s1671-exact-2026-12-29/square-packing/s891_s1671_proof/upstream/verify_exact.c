/* verify_exact.c -- exact checker for covering-measure certificates. Integer arithmetic only: the program contains no floating-point operation.
 *
 *   gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify_exact.c -o verify_exact
 *   ./verify_exact cert.txt [first_column last_column]
 *
 * It reads both certificate formats ("COVER": one pattern of nm rows for every K >= 2nm+2, "FINITE": one K up to 45) and proves mu(Q) >= 1 for every closed unit
 * square Q in (0,K)^2. Every rounding is directed to the safe side; the few places where a rounded value stands for an exact one are listed in
 * PROOF.md, section 5, with their error bounds. With the two -fsanitize options the program stops if any signed integer operation overflows,
 * so a completed run also shows that no operation overflowed.
 *
 * Units.  length: 1 cell = 1/q (q = 24), stored as integers times 2^-F.   half-angle tangent u = tan(tilt/2): integers times 2^-M.
 *         angle: 2^-R radian.   edge parameter in [0,1]: 2^-T.   mass: 1/(q^2*2^32), stored times 2^-12 ("ticks").
 * A position is (x, y, u): (x,y) = lower left corner of the bounding box, u = tan(tilt/2).
 * With c = (1-u^2)/(1+u^2), s = 2u/(1+u^2), C = q c, S = q s the vertices are
 *         A1 = (x, y+C)   A2 = (x+S, y)   A3 = (x+S+C, y+S)   A4 = (x+C, y+S+C).                                                             */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _OPENMP
#include <omp.h>
#endif
#include <time.h>
typedef int64_t i64;
typedef __int128 i128;
#ifndef Q
#define Q 24 /* cells per unit length */
#endif
enum { q = Q, F = 48, T = 58, M = 50, R = 52, E = 12, CO = 42, GT = 34, QU = Q / 4 }; /* QU: q u in cells, for u in units 2^-M, is QU * u in units 2^-F */  /* E: ticks per mass unit (log2); CO: tan, cot; GT: d(z)/d(angle) */
#define ONE ((i64)1 << F)
#define TON ((i64)1 << T)
#define BIG ((i64)1 << 61)
#define FAIL (-((i64)1 << 62))
#define TICK ((i64)1 << E)
#define SLACK ((i64)64 << E) /* 64 mass units: covers all rounding of the area and line evaluation, see PROOF.md 5.6 */

static int n, N, nm, KK, finite, NJ; /* n cells per side, N blocks per side of the table; nm: rows of unit cells of the pattern (COVER) */
static i64 SC, UMAX, LU[64], LD[64], LDM; /* scale; largest u; lemma region of row j: u <= LU[j], offset <= LD[j]; LDM: largest LD */
static i64 *g, *Pc, *JL, *JR, *JB, *JT, *Tl, *Ph; /* area density - 1; its cumulative sum in x; jumps; line density per cell; its cumulative sum */
#define PAD (4 * q)
#define LT(I, k) Tl[to64(I) * (n + 2 * PAD) + (k) + PAD]
#define PH(I, k) Ph[to64(I) * (n + 1) + (k)]

static void die(const char *m) { printf("REJECTED: %s\n", m); exit(1); }
/* conversion that stops the program if the value does not fit */
static inline i64 to64(i128 a) { if (a != (i128)(i64)a) __builtin_trap(); return (i64)a; }
static inline i64 min64(i64 a, i64 b) { return a < b ? a : b; }
static inline i64 max64(i64 a, i64 b) { return a > b ? a : b; }
static inline i64 abs64(i64 a) { return a < 0 ? -a : a; }
static inline i128 abs128(i128 a) { return a < 0 ? -a : a; }
static inline i128 shup(i128 a, int k) { return (a + (((i128)1 << k) - 1)) >> k; } /* ceil(a / 2^k); a >> k is the floor */
static inline i128 fdiv(i128 a, i64 b) { i128 r = a / b; return (a % b != 0 && a < 0) ? r - 1 : r; } /* floor, b > 0 */
static inline i128 cdiv(i128 a, i64 b) { i128 r = a / b; return (a % b != 0 && a > 0) ? r + 1 : r; } /* ceil,  b > 0 */
static inline i64 clamp(i64 a) { return a > BIG ? BIG : a < -BIG ? -BIG : a; }
static inline i64 sat(i128 a) { return a > BIG ? BIG : a < -BIG ? -BIG : (i64)a; }

/* ---------------------------------------------------------------------------------------------------------------- functions of u
 * sq = floor(u^2 2^62), W = 2^62 + sq, Nn = 2^62 - sq.  C and S below are within 2 units of q c and q s. */
typedef struct { i64 U, W, Nn, C, S; } Ang;
static inline Ang angle(i64 U) {
  Ang a; i64 sq = to64(((i128)U * U) >> (2 * M - 62));
  a.U = U; a.W = ((i64)1 << 62) + sq; a.Nn = ((i64)1 << 62) - sq;
  a.C = to64((((i128)a.Nn * q) << F) / a.W);
  a.S = to64((((i128)U * (2 * q)) << (62 + F - M)) / a.W);
  return a;
}
static inline i64 mulcot(i64 d, const Ang *a) { return sat(fdiv((i128)d * a->Nn, a->U << 13)); } /* d cot(tilt), floor; needs U > 0 */
static inline i64 multan(i64 d, const Ang *a) { return to64(fdiv((i128)d * (a->U << 13), a->Nn)); } /* d tan(tilt), floor */

/* ---------------------------------------------------------------------------------------------------------------- line mass
 * mass (in ticks) of the line I below height z; rounded down / up */
static inline i64 philo(int I, i64 z) { if (z <= 0) return 0; i64 k = z >> F; if (k >= n) return PH(I, n); return PH(I, k) + to64(((i128)LT(I, k) * (z & (ONE - 1))) >> (F - E)); }
static inline i64 phihi(int I, i64 z) { if (z <= 0) return 0; i64 k = z >> F; if (k >= n) return PH(I, n); return PH(I, k) + to64(shup((i128)LT(I, k) * (z & (ONE - 1)), F - E)); }

/* ---------------------------------------------------------------------------------------------------------------- area part: one edge
 * Edge from (xa,ya) by (dx,dy), parameter t in [0,1].  g = area density - 1.
 * I = int g dt,  K = int t g dt,  P = int G(x,y) dt with G = int_0^x g dx,  J >= int (largest change of g under a shift by (rx,ry)) dt. */
typedef struct { i128 I, K, P, J; } Edge;
typedef struct { i64 next, near, leave, step, rho; int s; } Dir; /* times: next grid line reached; within r of it; no longer within r of the previous one */
static inline Dir direction(i64 a, i64 d, i64 r, i64 step, i64 rho) {
  Dir D; i64 k = a >> F, ad = abs64(d), dn = d > 0 ? ((k + 1) << F) - a : a - (k << F);
  D.s = d > 0 ? 1 : -1; D.step = step; D.rho = rho;
  D.next = sat(((i128)dn << T) / ad);
  D.near = dn <= r ? 0 : sat(((i128)(dn - r) << T) / ad) - 64;
  i64 back = r - (ONE - dn); D.leave = back < 0 ? -1 : sat(((i128)back << T) / ad) + 64;
  return D;
}
static inline void cross(Dir *D) { D->leave = D->next + D->rho; D->next = min64(BIG, D->next + D->step); D->near = D->next - D->rho; }
static void edge(i64 xa, i64 ya, i64 dx, i64 dy, i64 rx, i64 ry, i64 stx, i64 sty, i64 rhx, i64 rhy, Edge *e) {
  Dir X = direction(xa, dx, rx, stx, rhx), Y = direction(ya, dy, ry, sty, rhy);
  i64 i = xa >> F, j = ya >> F, t = 0, qt = 0, xt = xa; i128 I = 0, K = 0, P = 0, J = 0;
  for (;;) {
    i64 te = min64(TON, min64(X.next, Y.next));
    if (te > t) {
      i64 c = i * n + j, a = g[c], dt = te - t, qe = to64(((i128)te * te) >> (T + 1)), xe = xa + to64(((i128)dx * te) >> T);
      i64 rel = ((xt + xe) >> 1) - (i << F), pm = Pc[j * (n + 1) + i] * TICK + to64(((i128)a * rel) >> (F - E)), l;
      I += (i128)a * dt; K += (i128)a * (qe - qt); P += (i128)pm * dt;
      i64 jp = X.s > 0 ? JL[c] : JR[c], jn = X.s > 0 ? JR[c] : JL[c];
      l = min64(te, X.leave) - t; if (l > 0) J += (i128)jp * l;
      l = te - max64(t, X.near); if (l > 0) J += (i128)jn * l;
      jp = Y.s > 0 ? JB[c] : JT[c]; jn = Y.s > 0 ? JT[c] : JB[c];
      l = min64(te, Y.leave) - t; if (l > 0) J += (i128)jp * l;
      l = te - max64(t, Y.near); if (l > 0) J += (i128)jn * l;
      t = te; qt = qe; xt = xe;
    }
    if (te >= TON) break;
    if (X.next <= Y.next) { if (i + X.s < 0 || i + X.s >= n) X.next = BIG; else { i += X.s; cross(&X); } }
    else { if (j + Y.s < 0 || j + Y.s >= n) Y.next = BIG; else { j += Y.s; cross(&Y); } }
  }
  e->I = I; e->K = K; e->P = P; e->J = J;
}

/* ---------------------------------------------------------------------------------------------------------------- one box */
typedef struct { i64 X0, X1, Y0, Y1, U0, U1; } Box;
typedef struct { i64 x, y, hx, hy, ht, rx, ry; Ang a, a0, a1; i128 F0, G[3], V[3]; } Ctx; /* F0 >= .. : area value (ticks); G gradient; V its variation */
static int prepare(const Box *b, Ctx *k) {
  k->x = (b->X0 + b->X1) >> 1; k->y = (b->Y0 + b->Y1) >> 1; i64 U = (b->U0 + b->U1) >> 1; if (U == 0) U = 1;
  k->hx = max64(b->X1 - k->x, k->x - b->X0); k->hy = max64(b->Y1 - k->y, k->y - b->Y0); i64 hu = max64(b->U1 - U, U - b->U0);
  k->a = angle(U); k->a0 = angle(b->U0); k->a1 = angle(b->U1);
  k->ht = to64(cdiv((i128)hu << (62 + 1 + R - M), k->a0.W)); /* |angle - angle(U)| <= 2 hu / (1 + u0^2) */
  i64 mv = to64(shup((i128)k->ht * q, R - F)) + 8; k->rx = k->hx + mv; k->ry = k->hy + mv; if (k->rx >= ONE || k->ry >= ONE) return 0;
  i64 C = k->a.C, S = k->a.S, x = k->x, y = k->y;
  if (S == 0) return 0;
  i64 stS = sat(((i128)ONE << T) / S), stC = sat(((i128)ONE << T) / C);
  i64 rxS = sat(((i128)k->rx << T) / S) + 64, rxC = sat(((i128)k->rx << T) / C) + 64, ryS = sat(((i128)k->ry << T) / S) + 64, ryC = sat(((i128)k->ry << T) / C) + 64;
  Edge e[4];
  edge(x, y + C, S, -C, k->rx, k->ry, stS, stC, rxS, ryC, &e[0]);
  edge(x + S, y, C, S, k->rx, k->ry, stC, stS, rxC, ryS, &e[1]);
  edge(x + S + C, y + S, -S, C, k->rx, k->ry, stS, stC, rxS, ryC, &e[2]);
  edge(x + C, y + S + C, -C, -S, k->rx, k->ry, stC, stS, rxC, ryS, &e[3]);
  /* area value: sum over the edges of dy * int G dt */
  i64 dy[4] = {-C, S, C, -S}; i128 f = 0; for (int i = 0; i < 4; i++) f += ((e[i].P >> (T - 12)) * dy[i]) >> (F + 12); k->F0 = f; /* e.P has E + T fraction bits */
  i64 I[4], Kk[4], J[4], Ia = 0; for (int i = 0; i < 4; i++) { I[i] = to64(e[i].I >> (T - 20)); Kk[i] = to64(e[i].K >> (T - 20)); J[i] = to64(shup(e[i].J, T - 20)) + 1; Ia += abs64(I[i]) + 1; }
  k->G[0] = ((i128)C * (I[2] - I[0]) + (i128)S * (I[1] - I[3])) >> (F + 20 - E);
  k->G[1] = ((i128)S * (I[2] - I[0]) + (i128)C * (I[3] - I[1])) >> (F + 20 - E);
  i64 ss = to64(((i128)S * S) >> F), sc = to64(((i128)S * C) >> F), cc = to64(((i128)C * C) >> F), full = (i64)(q * q) << F;
  i128 gt = (i128)ss * I[0] + (i128)sc * I[1] + (i128)cc * I[2] + (i128)(full - sc) * I[3]; i128 kk = ((i128)Kk[0] + Kk[1] + Kk[2] + Kk[3]) * (q * q);
  k->G[2] = (gt >> (F + 20 - E)) - (kk >> (20 - E));
  i64 Cu = C + mv, Su = S + mv, q1 = J[0] + J[2], q2 = J[1] + J[3];
  k->V[0] = shup((i128)Cu * q1 + (i128)Su * q2 + (i128)mv * Ia, F + 20 - E) + 1;
  k->V[1] = shup((i128)Su * q1 + (i128)Cu * q2 + (i128)mv * Ia, F + 20 - E) + 1;
  k->V[2] = shup((((i128)q1 + q2) << F) * (q * q) + (i128)mv * q * Ia, F + 20 - E) + 1;
  return 1;
}
static inline i128 hterm(i64 h, i128 G, int bits) { return shup(G * h, bits); } /* h * G rounded up, G >= 0 */

/* ---------------------------------------------------------------------------------------------------------------- bound for small tilt
 * Consecutive lines are coupled: with w as in PROOF.md 5.4 the upper end on line a is at least Hi(w), the lower end on line b at most Lo(w).
 * Returns a lower bound (ticks) for mass_a(Hi(w)) - mass_b(Lo(w)) over w in [w0,w1]. */
typedef struct { i64 Y0, Y1, u0, u1, t1sq, S0, C1, SC0, C0, S1; } Pair; /* S0, C1, SC0: lower bounds; C0, S1: upper bounds */
static inline i64 Hi(const Pair *p, i64 w) { /* w >= BIG stands for every larger value: the limit is used */
  if (w >= BIG) return p->Y0 + p->C1;
  i64 a = max64(w + QU * p->u0, p->Y0 + p->S0), o = w - (p->Y0 + p->SC0 - QU * p->u1), b = p->Y0 + p->SC0;
  if (o > 0) { i128 z = (i128)b - shup((i128)o * p->t1sq, 60); b = z < p->Y0 + p->C1 ? p->Y0 + p->C1 : (i64)z; }
  return min64(a, b);
}
static inline i64 Lo(const Pair *p, i64 w) { /* w <= -BIG stands for every smaller value */
  if (w <= -BIG) return p->Y1 + p->S1;
  i64 a = min64(w, p->Y1 + p->C0), o = p->Y1 - w, b = p->Y1; if (o > 0) { i128 z = (i128)b + shup((i128)o * p->t1sq, 60); b = z > p->Y1 + p->S1 ? p->Y1 + p->S1 : (i64)z; }
  return max64(a, b);
}
static i64 pairmin(int la, int lb, i64 w0, i64 w1, const Pair *p) {
  if (la < 0 && lb < 0) return 0;
  i64 wT = p->Y0 + p->SC0 - QU * p->u1, ws = wT + to64((((i128)QU * (p->u1 - p->u0)) << 60) / (((i64)1 << 60) + p->t1sq)), m = INT64_MAX;
  if (p->Y1 >= wT) return FAIL;
#define TRY(W) { i64 w_ = (W); if (w_ >= w0 && w_ <= w1) { i64 v_ = (la < 0 ? 0 : philo(la, Hi(p, w_))) - (lb < 0 ? 0 : phihi(lb, Lo(p, w_))); if (v_ < m) m = v_; } }
  TRY(w0); TRY(w1); TRY(p->Y1); TRY(wT); TRY(ws); TRY(ws + 1); TRY(p->Y0 + p->S0 - QU * p->u0); TRY(p->Y1 + p->C0);
  i64 lo = max64(w0, p->Y1), hi = min64(w1, ws + 1);
  if (lo < hi) {
    if (lb >= 0) for (i64 k = lo >> F; (k << F) <= hi; k++) TRY(k << F);
    if (la >= 0) for (i64 k = (lo + QU * p->u0) >> F; (k << F) - QU * p->u0 <= hi; k++) TRY((k << F) - QU * p->u0);
  }
#undef TRY
  return m == INT64_MAX ? FAIL : m; /* INT64_MAX: empty range, cannot happen */
}
static inline i64 wlow(i64 d, const Ctx *k) { return d >= 0 ? mulcot(d, &k->a1) - 1 : k->a0.U == 0 ? -BIG : max64(-BIG, mulcot(d, &k->a0) - 1); }      /* <= d cot over the box */
static inline i64 whigh(i64 d, const Ctx *k) { return d <= 0 ? mulcot(d, &k->a1) + 2 : k->a0.U == 0 ? BIG : min64(BIG, mulcot(d, &k->a0) + 2); } /* >= d cot over the box */
static i64 lines_small(const Box *b, const Ctx *k) {
  Pair p; i64 t1 = to64(cdiv((i128)(k->a1.U << 13) << 60, k->a1.Nn - 1)); p.t1sq = to64(shup((i128)t1 * t1, 60)); p.u0 = b->U0; p.u1 = b->U1;
  p.S0 = k->a0.S - 2; p.C0 = k->a0.C + 2; p.S1 = k->a1.S + 2; p.C1 = k->a1.C - 2; p.SC0 = k->a0.S + k->a0.C - 5;
  i64 r = 0, m, wide = k->a1.S + k->a1.C + 8; if (k->a1.S > k->a1.C) wide = (i64)(17 * q / 12) << F;
  const i64 B = (i64)q << F;
  /* lines x = q J: + mass of line J+1 at its upper end, - mass of line J at its lower end; w = y + C - (qJ - x) cot */
  p.Y0 = b->Y0; p.Y1 = b->Y1; i64 ja = b->X0 / B, jb = (b->X1 + wide) / B;
  for (i64 j = ja; j <= jb; j++) {
    i64 lo = wlow(b->X0 - j * B, k), hi = whigh(b->X1 - j * B, k), w0 = lo <= -BIG ? -BIG : clamp(b->Y0 + p.C1 + lo), w1 = hi >= BIG ? BIG : clamp(b->Y1 + p.C0 + hi);
    m = pairmin(j + 1 <= jb && j + 1 < N ? (int)j + 1 : -1, j > ja && j < N ? (int)j : -1, w0, w1, &p); if (m == FAIL) return FAIL; r += m;
  }
  /* lines y = q J: + mass of line J at its right end, - mass of line J+1 at its left end; w = x + S - q u + (qJ - y) cot */
  p.Y0 = b->X0; p.Y1 = b->X1; ja = b->Y0 / B; jb = (b->Y1 + wide) / B;
  for (i64 j = ja; j <= jb; j++) {
    i64 lo = wlow(j * B - b->Y1, k), hi = whigh(j * B - b->Y0, k), w0 = lo <= -BIG ? -BIG : clamp(b->X0 + k->a0.S - 2 - QU * b->U0 + lo), w1 = hi >= BIG ? BIG : clamp(b->X1 + k->a1.S + 2 - QU * b->U1 + hi);
    m = pairmin(j > ja && j < N ? (int)j : -1, j + 1 <= jb && j + 1 < N ? (int)j + 1 : -1, w0, w1, &p); if (m == FAIL) return FAIL; r += m;
  }
  return r;
}

/* ---------------------------------------------------------------------------------------------------------------- first-order bound
 * An end point z of the part of a line inside Q: value z at the centre, gradient (g1 along the axis across the line, 1 along the line, gt per radian), remainder. */
typedef struct { i64 z, g1, gt, rem; } End;
typedef struct { int I, vert, opt, nu, nv; End u[2], v[2]; } Lin;
/* adds sg * mass(z(p)) to the running first-order bound */
static inline int addend(const Lin *l, int sg, const End *e, const Ctx *k, i128 *val, i128 *G, i128 *err, i128 *w) {
  i64 h1 = l->vert ? k->hx : k->hy, h2 = l->vert ? k->hy : k->hx, z = e->z, m = z >> F; if (m < -PAD + 4 || m > n + PAD - 5) return 0;
  i64 D = LT(l->I, m); *val += sg > 0 ? philo(l->I, z) : -(i128)phihi(l->I, z);
  G[l->vert ? 0 : 1] += sg * (((i128)D * e->g1) >> (CO - E)); G[l->vert ? 1 : 0] += (i128)sg * D * TICK; G[2] += sg * (((i128)D * e->gt) >> (GT - E));
  i64 r1 = to64(shup((i128)abs64(e->g1) * h1, CO)), rt = to64(shup((i128)abs64(e->gt) * k->ht, GT + R - F)), r = r1 + h2 + rt + e->rem; if (r > 4 * ONE) return 0;
  i128 up = 0, dn = 0; i64 p = (m + 1) * ONE - z, c = m + 1; for (; p < r; p += ONE, c++) { i64 d = sg > 0 ? D - LT(l->I, c) : LT(l->I, c) - D; if (d > 0) up += (i128)d * min64(ONE, r - p); }
  p = z - m * ONE; c = m - 1; for (; p < r; p += ONE, c--) { i64 d = sg > 0 ? LT(l->I, c) - D : D - LT(l->I, c); if (d > 0) dn += (i128)d * min64(ONE, r - p); }
  i128 f = shup(up > dn ? up : dn, F - E), rm = shup((i128)D * e->rem, F - E) + 1; *err += f + rm;
  if (f > 0) { int a = l->vert ? 0 : 1; i64 rr = (r >> 20) + 1; w[a] += f * (r1 >> 20) / rr; w[1 - a] += f * (h2 >> 20) / rr; w[2] += f * (rt >> 20) / rr; }
  return 1;
}
static i128 first_order(const Ctx *k, i64 *wout) {
  if (k->a0.U < ((i64)1 << (M - 20))) return FAIL;
  const Ang *a = &k->a; const i64 B = (i64)q << F, C = a->C, S = a->S, U = a->U, FAR = (i64)(64 * q / 12) << F;
  i64 sig = to64((((i128)k->a0.U << (62 + 1 + 10)) / k->a0.W)) - 1; /* sin(smallest tilt), 2^-60, rounded down */
  i64 A = to64(cdiv((i128)k->ht << (60 - R + 30), sig)); if (A > ((i64)2 << 30)) return FAIL;   /* ht / sin, 2^-30 */
  i64 cot = to64(((i128)a->Nn << CO) / (U << 13)), tan = to64(((i128)(U << 13) << CO) / a->Nn), th = k->ht;
  i64 th2 = to64(shup((i128)th * th, 2 * R - F)) + 1, grad = (th >> (R - F + 24)) + 64; /* th^2 (2^-F); allowance for the rounding of the gradients */
  Lin L[4]; int nl = 0;
  for (int vert = 1; vert >= 0; vert--) {
    i64 o = vert ? k->x : k->y, base = vert ? k->y : k->x, h = vert ? k->hx : k->hy, e = h + to64(shup((i128)th * q, R - F)) + 8;
    i64 qh = sat(cdiv((i128)h << 60, sig)); if (qh > FAR) return FAIL; /* h / sin */
    i64 mix = to64(shup((i128)A * qh, 30)) + 1, mixt = to64(shup((i128)th * h, R - 1)) + 4;    /* ht h / sin^2 ; 2 ht h */
    for (i64 j = fdiv(o - h, B) + 1; j * B <= o + S + C + e; j++) {
      if (j < 1 || j >= N) continue; if (nl == 4) return FAIL;
      Lin *l = &L[nl++]; i64 d = j * B - o; l->I = (int)j; l->vert = vert; l->opt = d <= h || d >= S + C - e; l->nu = l->nv = 0; End *z;
#define COTREM(DD, EX) (q / 2 * th2 + (EX) + to64(shup((i128)shup((i128)A * A, 30) * sat(cdiv((i128)(DD) << 60, sig)), 30)) + mix + grad)
#define TANREM(NUM, DD) (to64(shup((i128)th2 * ((to64(NUM) << 20) + to64(shup((DD), F - 22))), 21) + mixt + grad))
      i64 dcot = mulcot(d, a), dcc = mulcot(d - B, a) + to64(((i128)C * U) >> M); /* d cot ; (d - C) cot = (d - q) cot + C u */
      if (abs64(dcot) > FAR && d <= S + e) return FAIL; if (abs64(dcc) > FAR && d >= C - e) return FAIL;
      i64 Da = abs64(d) + h, Dc = abs64(d - C) + e, Ds = abs64(d - S) + e; if ((d <= S + e && Da > FAR)) return FAIL;
      if (vert) {
        if (d <= S + e) { z = &l->v[l->nv++]; z->z = base + C - dcot; z->g1 = cot; z->gt = ((d - S) >> (F - GT)) + to64(((i128)dcot * cot) >> (F + CO - GT)); z->rem = COTREM(Da, 0); }
        if (d >= S - e) { z = &l->v[l->nv++]; i64 dt = multan(d - S, a); z->z = base + dt; z->g1 = -tan; z->gt = ((d - 2 * S) >> (F - GT)) + to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(63 * q / 12, Da); }
        if (d <= C + e) { z = &l->u[l->nu++]; i64 dt = multan(d, a); z->z = base + C + dt; z->g1 = -tan; z->gt = ((d - S) >> (F - GT)) + to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(q, Da); }
        if (d >= C - e) { z = &l->u[l->nu++]; z->z = base + S + C - dcc; z->g1 = cot; z->gt = ((d - C - S) >> (F - GT)) + to64(((i128)dcc * cot) >> (F + CO - GT)); z->rem = COTREM(Dc, to64(shup((i128)A * (q / 2 * (i128)(th >> (R - F)) + q / 2), 30)) + 1); }
      } else {
        if (d <= C + e) { z = &l->v[l->nv++]; i64 dt = multan(C - d, a); z->z = base + dt; z->g1 = tan; z->gt = ((C - d) >> (F - GT)) + to64(((i128)(dt - S) * tan) >> (F + CO - GT)); z->rem = TANREM(44 * q / 12 + 1, Dc); }
        if (d >= C - e) { z = &l->v[l->nv++]; z->z = base + dcc; z->g1 = -cot; z->gt = ((2 * C - d) >> (F - GT)) - to64(((i128)dcc * cot) >> (F + CO - GT)); z->rem = COTREM(Dc, to64(shup((i128)A * (q / 2 * (i128)(th >> (R - F)) + q / 2), 30)) + 1); }
        if (d <= S + e) { z = &l->u[l->nu++]; z->z = base + S + dcot; z->g1 = -cot; z->gt = ((C - d) >> (F - GT)) - to64(((i128)dcot * cot) >> (F + CO - GT)); z->rem = COTREM(Da, 0); }
        if (d >= S - e) { z = &l->u[l->nu++]; i64 dt = multan(d - S, a); z->z = base + S + C - dt; z->g1 = tan; z->gt = ((C - d + S) >> (F - GT)) - to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(30 * q / 12 + 1, Ds); }
      }
    }
  }
  i128 base = k->F0 - SLACK - hterm(k->hx, k->V[0], F) - hterm(k->hy, k->V[1], F) - hterm(k->ht, k->V[2], R), best = FAIL;
  int any = 0; for (int i = 0; i < nl; i++) any |= L[i].opt;
  for (int inc = 0; inc <= any; inc++) { /* lines that miss some of the squares may be left out or used */
    int id[4], m = 0, nc = 1; for (int i = 0; i < nl; i++) if (!L[i].opt || inc) { id[m++] = i; nc *= L[i].nu * L[i].nv; }
    i128 mn = (i128)1 << 100, ww[3] = {0, 0, 0}; int ok = 1;
    for (int c = 0; c < nc && ok; c++) { /* every choice of the expressions for the end points */
      int r = c; i128 G[3] = {k->G[0], k->G[1], k->G[2]}, val = 0, err = 0, w[3] = {0, 0, 0};
      for (int i = 0; i < m && ok; i++) { const Lin *l = &L[id[i]]; int iu = r % l->nu; r /= l->nu; int iv = r % l->nv; r /= l->nv; ok = addend(l, 1, &l->u[iu], k, &val, G, &err, w) && addend(l, -1, &l->v[iv], k, &val, G, &err, w); }
      if (!ok) break;
      i128 a0 = hterm(k->hx, abs128(G[0]) + 1, F), a1 = hterm(k->hy, abs128(G[1]) + 1, F), a2 = hterm(k->ht, abs128(G[2]) + 1, R), lb = base + val - err - a0 - a1 - a2;
      if (lb < mn) { mn = lb; ww[0] = w[0] + a0; ww[1] = w[1] + a1; ww[2] = w[2] + a2; }
    }
    if (ok && mn > best) { best = mn; wout[0] = sat(ww[0] + hterm(k->hx, k->V[0], F)); wout[1] = sat(ww[1] + hterm(k->hy, k->V[1], F)); wout[2] = sat(ww[2] + hterm(k->ht, k->V[2], R)); }
  }
  return best;
}
/* lower bound (ticks) for mu(Q) - 1 on the box; kind = 1 if the first-order bound is the better one */
static i64 bound(const Box *b, i64 *w, int *kind) {
  Ctx k; *kind = 0; if (!prepare(b, &k)) return FAIL;
  i64 ls = lines_small(b, &k); i128 o = FAIL;
  if (ls != FAIL) o = k.F0 - SLACK + ls - hterm(k.hx, abs128(k.G[0]) + 1 + k.V[0], F) - hterm(k.hy, abs128(k.G[1]) + 1 + k.V[1], F) - hterm(k.ht, abs128(k.G[2]) + 1 + k.V[2], R);
  if (o > 0) return sat(o);
  i128 z = first_order(&k, w); if (z > o) { *kind = 1; o = z; }
  return sat(o);
}

/* ---------------------------------------------------------------------------------------------------------------- branch and bound */
static int near_wall(i64 lo, i64 hi, i64 u1) { const i64 B = (i64)q << F; i64 j = (lo + LDM) / B; return j < nm && u1 <= LU[j] && lo >= j * B - LD[j] && hi <= j * B + LD[j]; }
static int settled(const Box *b) { /* region of the edge lemma, or every cell that Q can meet has density >= 1 */
  if (finite) return 0; i64 wall = (to64(q * nm - 1)) << F;
  if (b->X0 < wall && b->Y0 < wall) return 0;
  if ((b->X0 >= wall && near_wall(b->Y0, b->Y1, b->U1)) || (b->Y0 >= wall && near_wall(b->X0, b->X1, b->U1))) return 1;
  i64 i0 = b->X0 >> F, i1 = min64(n - 1, (b->X1 >> F) + 17 * q / 12), j0 = b->Y0 >> F, j1 = min64(n - 1, (b->Y1 >> F) + 17 * q / 12);
  for (i64 i = i0; i <= i1; i++) for (i64 j = j0; j <= j1; j++) if (g[i * n + j] < 0) return 0;
  return 1;
}
static int outside(const Box *b) { if (!finite) return 0; Ang a = angle(b->U0); i64 w = (a.S + a.C - 5) / 2, h = (i64)(q / 2) * KK * ONE; return b->X0 + w > h || b->Y0 + w > h; } /* centre beyond the quarter */
static void halve(const Box *b, int d, Box *u, Box *v) {
  *u = *v = *b; if (d == 0) u->X1 = v->X0 = (b->X0 + b->X1) >> 1; else if (d == 1) u->Y1 = v->Y0 = (b->Y0 + b->Y1) >> 1; else u->U1 = v->U0 = (b->U0 + b->U1) >> 1;
}
typedef struct { i64 boxes, leaves, special, open, low; Box bad; i64 badv; } Stat;
static void search(Box b0, Stat *s) {
  int cap = 256, sp = 0; Box *st = malloc(cap * sizeof(Box)); st[sp++] = b0;
  while (sp) {
    Box b = st[--sp]; if (outside(&b) || settled(&b)) { s->special++; continue; }
    i64 w[3] = {0, 0, 0}; int kind; i64 lb = bound(&b, w, &kind); s->boxes++; if (lb > 0) { s->leaves++; if (lb < s->low) s->low = lb; continue; }
    i64 h[3] = {b.X1 - b.X0, b.Y1 - b.Y0, 2 * q * ((b.U1 - b.U0) >> 2)}, hm = max64(h[0], max64(h[1], h[2])); int d = -1; Box u, v;
    if (hm < ((i64)1 << 14) || s->open > 20) { s->open++; s->bad = b; s->badv = lb; continue; }
    int okd[3]; for (int e = 0; e < 3; e++) okd[e] = h[e] >= (hm >> 11);
    if (kind) { for (int e = 0; e < 3; e++) if (okd[e] && (d < 0 || w[e] > w[d])) d = e; }
    else { i128 bs = 0; for (int e = 0; e < 3; e++) if (okd[e]) { halve(&b, e, &u, &v); i64 ww[3]; int kk; i64 p = bound(&u, ww, &kk), r = bound(&v, ww, &kk); s->boxes += 2; i128 sc = (i128)min64(p, 1) + min64(r, 1); if (d < 0 || sc > bs) { bs = sc; d = e; } } }
    halve(&b, d, &u, &v); if (sp + 2 >= cap) { cap *= 2; st = realloc(st, cap * sizeof(Box)); } st[sp++] = u; st[sp++] = v;
  }
  free(st);
}

/* ---------------------------------------------------------------------------------------------------------------- certificate */
static i64 *blk, *lin; /* COVER: blocks (a,b,u,v), line x = a over row b */
#define BK(a, b, u, v) blk[(((to64(a) * (nm + 1) + (b)) * q + (u)) * q + (v))]
#define LN(a, b, v) lin[(to64(a) * (nm + 1) + (b)) * q + (v)]
static i64 *QA, *QL; static int mq;
static inline int cp(int i) { return i < nm ? i : nm; }
static int SH; /* the scale in the file is 2^(32-SH); the entries are brought to the scale 2^32 exactly */
static i64 rd(FILE *f) { long long z; if (fscanf(f, "%lld", &z) != 1 || z < 0 || z > ((long long)1 << (36 - SH))) die("entry missing, negative or too large"); return (i64)z << SH; }
static i64 cellA(int i, int j) { if (!finite) return BK(cp(i / q), cp(j / q), i % q, j % q); int u = i < mq ? i : n - 1 - i, v = j < mq ? j : n - 1 - j; return QA[(i64)u * mq + v]; }
static i64 lineA(int I, int k) { if (!finite) return LN(cp(I), cp(k / q), k % q); int J = I <= N / 2 ? I : N - I, v = k < mq ? k : n - 1 - k; return QL[(i64)J * mq + v]; }
static void frac(i128 a, i128 b) { i128 w = a / b; a -= w * b; printf("%lld.", (long long)w); for (int i = 0; i < 15; i++) { a *= 10; printf("%d", (int)(a / b)); a %= b; } }
static int mass_report(i128 G, i128 U) { if (G <= 0) die("total mass is not below K^2"); int c = (int)((G - 1) / U); printf("K^2 - total mass = %lld / %lld = ", (long long)G, (long long)U); frac(G, U); printf("..., so c = %d\n", c); return c; }
static int load_cover(FILE *f) {
  int nb = nm + 1; blk = calloc((size_t)nb * nb * q * q, 8); lin = calloc((size_t)nb * nb * q, 8); char tag[16];
  for (int a = 0; a <= nm; a++) for (int b = 0; b <= a; b++) { int x, y; if (fscanf(f, "%15s %d %d", tag, &x, &y) != 3 || x != a || y != b) die("block order");
    for (int u = 0; u < q; u++) for (int v = 0; v < q; v++) { i64 z = rd(f); if (a == b && v < u && z != BK(a, b, v, u)) die("diagonal symmetry"); BK(a, b, u, v) = z; if (a != b) BK(b, a, v, u) = z; }
    for (int v = 0; v < q; v++) LN(a, b, v) = rd(f);
    for (int v = 0; v < q; v++) { i64 z = rd(f); if (a == b) { if (z != LN(a, b, v)) die("diagonal symmetry of lines"); } else LN(b, a, v) = z; } }
  for (int b = 0; b <= nm; b++) for (int v = 0; v < q; v++) { if (LN(0, b, v)) die("line on the wall"); if (LN(b, nm, v) != LN(b, nm, q - 1 - v)) die("mirror symmetry of lines"); for (int u = 0; u < q; u++) if (BK(nm, b, u, v) != BK(nm, b, q - 1 - u, v)) die("mirror symmetry"); }
  for (int u = 0; u < q; u++) { for (int v = 0; v < q; v++) if (BK(nm, nm, u, v) != SC) die("centre"); if (LN(nm, nm, u)) die("centre line"); }
  i128 U = (i128)SC * q * q, G = 0; int K0 = 2 * nm + 2;
  for (int K = K0; K < K0 + 4; K++) { i128 m = 0; /* mass added up block by block for four values of K; a polynomial of degree <= 2 in K */
    for (int i = 0; i < K; i++) for (int j = 0; j < K; j++) { int a = cp(i < K - 1 - i ? i : K - 1 - i), b = cp(j < K - 1 - j ? j : K - 1 - j); for (int u = 0; u < q; u++) for (int v = 0; v < q; v++) m += BK(a, b, u, v); }
    for (int I = 1; I < K; I++) for (int j = 0; j < K; j++) { int a = cp(I < K - I ? I : K - I), b = cp(j < K - 1 - j ? j : K - 1 - j); for (int v = 0; v < q; v++) m += (i128)2 * q * LN(a, b, v); }
    i128 d = (i128)K * K * U - m; if (K == K0) G = d; else if (d != G) die("K^2 - mass depends on K"); }
  int c = mass_report(G, U);
  /* row equalities and hypotheses (C1)-(C4) of the edge lemma, all in integers */
  i128 kap[64]; i64 sg[64], Bm[65], Tm[65], Sm[65]; for (int j = 0; j <= nm; j++) { Bm[j] = SC; Tm[j] = Sm[j] = 0; if (j < nm) { kap[j] = (i128)1 << 100; sg[j] = SC / 2; } } /* Bm, Tm, Sm: largest densities of row j and of the line y = j */
#define SLN(j, x) ((j) >= nm || (j) < 1 ? 0 : LN(j, nm, x))
  for (int j = 0; j < nm; j++) { i128 s = 0, be = 0; for (int u = 0; u < q; u++) { for (int v = 0; v < q; v++) { s += BK(nm, j, u, v); Bm[j] = max64(Bm[j], BK(nm, j, u, v)); } s += (i128)q * (LN(nm, j, u) + SLN(j + 1, u)); Tm[j] = max64(Tm[j], LN(nm, j, u)); Sm[j] = max64(Sm[j], SLN(j, u)); }
    if (s != U) die("row equality"); i64 dT = LN(nm, j + 1, 0) - LN(nm, j, 0); for (int u = 0; u < q; u++) be += BK(nm, j + 1, u, 0) - BK(nm, j, u, 0); if (be + (i128)q * dT < 0) die("(C1)");
    for (int k = 0; k < q; k++) { i128 r = 0; for (int m = 0; m < q; m++) r += (i128)(2 * m + 1) * (BK(nm, j + 1, (k + m) % q, 0) - BK(nm, j, (k + m) % q, 0)); r += k ? (i128)2 * q * (q - k) * dT : -(i128)2 * q * q * LN(nm, j, 0);
      i128 a = (i128)q * q * SLN(j + 1, (k + q - 1) % q), b = (i128)q * q * SLN(j + 1, k), m1 = a > b ? -a : -b, m2 = a < b ? a - 2 * b : b - 2 * a; r += m1 < m2 ? m1 : m2; if (r < kap[j]) kap[j] = r; } /* unit 1/(2 q^2 SC) */
    if (j >= 1) for (int x = 0; x < q; x++) sg[j] = min64(sg[j], SLN(j, x) - SLN(j + 1, x));
    for (int v = 0; v < q; v++) if (BK(nm - 1, j, q - 1, v) < BK(nm, j, 0, v)) die("last cell column before the strip (area)"); if (j >= 1 && LN(j, nm - 1, q - 1) < SLN(j, 0)) die("last cell column before the strip (line)"); }
  for (int u = 0; u < q; u++) if (BK(nm, nm - 1, u, q - 1) < SC) die("layer next to the centre"); if (BK(nm - 1, nm - 1, q - 1, q - 1) < SC) die("layer corner"); for (int j = 0; j < nm; j++) if (kap[j] <= 0 || sg[j] <= 0) die("(C2) or (C3)");
  /* (C4) for every row, with t1 = 2^-p, tan t1 <= t1 (1 + 2^-20) =: ta / 2^(p+20); B = Bj/SC and so on.  Row 0 has no offset below 0, so (C3) is not needed there */
  int lo = 99, hi = 0; LDM = 0;
  for (int j = 0; j < nm; j++) { const i128 K = kap[j], Sg = sg[j], Bj = max64(Bm[j], Bm[j + 1]), Tj = max64(Tm[j], Tm[j + 1]), Sj = max64(Sm[j], Sm[j + 1]); int p; /* the lemma for row j uses rows j, j+1 and the lines y = j, j+1 only */
    for (p = 10; p < 24; p++) { i128 ta = (1 << 20) + 1, D = (i128)1 << (p + 20); int ok = (8 * Bj + 3 * Tj + SC) * 2 * q * q * ta <= K * D && 4 * (2 * Bj + Tj + Sj) * ta <= Sg * D;
      ok = ok && ta * (100 * q) * (Sg + Bj + 2 * (Tj + Sj + SC)) <= 99 * Sg * D && (2 * Bj + 2 * Tj + Sj + SC) * 2 * (ta + (1 << 20)) <= Sg * D; if (ok) break; }
    if (p == 24) die("(C4)"); LU[j] = (i64)1 << (M - p - 1); LD[j] = (i64)q << (F - p); LDM = max64(LDM, LD[j]); lo = p < lo ? p : lo; hi = p > hi ? p : hi; }
  printf("strip rows exact, (C1)-(C4) hold in every row; edge lemma used for tilt and offset up to 2^-%d ... 2^-%d, depending on the row\n", hi, lo); return c;
}
static int load_finite(FILE *f) {
  n = N * q; if (n % 2) die("odd number of cells"); mq = n / 2; QA = malloc((size_t)mq * mq * 8); QL = calloc((size_t)(N / 2 + 1) * mq, 8); i128 m = 0;
  for (i64 k = 0; k < (i64)mq * mq; k++) { QA[k] = rd(f); m += (i128)4 * QA[k]; } for (int i = 0; i < mq; i++) for (int j = 0; j < i; j++) if (QA[(i64)i * mq + j] != QA[(i64)j * mq + i]) die("diagonal symmetry");
  for (int I = 1; I <= N / 2; I++) for (int v = 0; v < mq; v++) { QL[(i64)I * mq + v] = rd(f); m += (i128)(2 * I == N ? 1 : 2) * 2 * 2 * q * QL[(i64)I * mq + v]; }
  i128 U = (i128)SC * q * q; return mass_report((i128)N * N * U - m, U);
}
static void tables(void) {
  i64 m = (i64)n * n; g = malloc(m * 8); Pc = calloc((i64)n * (n + 1), 8); JL = calloc(m, 8); JR = calloc(m, 8); JB = calloc(m, 8); JT = calloc(m, 8); Tl = calloc(to64(N + 1) * (n + 2 * PAD), 8); Ph = calloc(to64(N + 1) * (n + 1), 8);
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) g[(i64)i * n + j] = cellA(i, j) - SC;
  for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) Pc[(i64)j * (n + 1) + i + 1] = Pc[(i64)j * (n + 1) + i] + g[(i64)i * n + j];
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) for (int e = -1; e <= 1; e++) { i64 c = (i64)i * n + j, a = g[c];
    if (j + e >= 0 && j + e < n) { if (i > 0) JL[c] = max64(JL[c], abs64(g[c - n + e] - a)); if (i < n - 1) JR[c] = max64(JR[c], abs64(g[c + n + e] - a)); }
    if (i + e >= 0 && i + e < n) { if (j > 0) JB[c] = max64(JB[c], abs64(g[c + (i64)e * n - 1] - a)); if (j < n - 1) JT[c] = max64(JT[c], abs64(g[c + (i64)e * n + 1] - a)); } }
  for (int I = 1; I < N; I++) for (int k = 0; k < n; k++) { LT(I, k) = q * lineA(I, k); PH(I, k + 1) = PH(I, k) + LT(I, k) * TICK; }
}
static i64 isqrt2(void) { /* smallest U with (U/2^M + 1)^2 >= 2, i.e. U/2^M >= sqrt(2) - 1 = tan(45/2 degrees) */
  i64 lo = 0, hi = (i64)1 << M; while (lo < hi) { i64 mid = (lo + hi) / 2; i128 z = (i128)mid + ((i64)1 << M); if (z * z >= (i128)2 << (2 * M)) hi = mid; else lo = mid + 1; } return lo; }
#ifndef NO_MAIN
int main(int argc, char **argv) {
  char tag[16]; long long sc; int qq, a; FILE *f = argc > 1 ? fopen(argv[1], "r") : NULL; if (!f || fscanf(f, "%15s %d %d %lld", tag, &a, &qq, &sc) != 4 || qq != q) die("cannot read the certificate"); while (SH < 16 && sc != (long long)1 << (32 - SH)) SH++; if (sc != (long long)1 << (32 - SH)) die("scale"); SC = (i64)1 << 32;
  int c; if (!strcmp(tag, "COVER")) { nm = a; if (nm < 2 || nm > 40) die("number of rows"); N = nm + 4; n = N * q; c = load_cover(f); NJ = nm + 1; } else if (!strcmp(tag, "FINITE")) { finite = 1; N = KK = a; if (N < 6 || N > 45) die("K"); c = load_finite(f); NJ = (N + 1) / 2; } else die("format");
  fclose(f); tables(); UMAX = isqrt2(); int c0 = argc > 3 ? atoi(argv[2]) : 0, c1 = argc > 3 ? atoi(argv[3]) : NJ - 1; time_t t0 = time(NULL); i64 tb = 0, tl = 0, ts = 0, open = 0, low = INT64_MAX; const int NU = 27;
  for (int i = c0; i <= c1; i++) {
#pragma omp parallel for schedule(dynamic, 8) reduction(+ : tb, tl, ts, open) reduction(min : low)
    for (int k = 0; k < NJ * q * q * NU; k++) { /* start boxes: one cell by one cell by 1/64 in u */
      int j = k / (q * q * NU), r = k % (q * q * NU), cx = r / (q * NU), cy = r / NU % q, cu = r % NU; if (!finite && i == nm && j == nm) continue;
      Box b = {to64(q * i + cx) << F, to64(q * i + cx + 1) << F, to64(q * j + cy) << F, to64(q * j + cy + 1) << F, (i64)cu << (M - 6), min64(UMAX, to64(cu + 1) << (M - 6))};
      Stat s = {0, 0, 0, 0, INT64_MAX, {0, 0, 0, 0, 0, 0}, 0}; search(b, &s); tb += s.boxes; tl += s.leaves; ts += s.special; open += s.open; low = min64(low, s.low);
      if (s.open) {
#pragma omp critical
        { printf("  open: x = %lld, y = %lld (2^-%d cell), u = %lld (2^-%d), bound %lld\n", (long long)s.bad.X0, (long long)s.bad.Y0, F, (long long)s.bad.U0, M, (long long)s.badv); fflush(stdout); }
      }
    }
    printf("start column %2d done: bounds %lld, accepted boxes %lld, special %lld, open %lld, %ld s\n", i, (long long)tb, (long long)tl, (long long)ts, (long long)open, (long)(time(NULL) - t0)); fflush(stdout);
  }
  if (open) die("open boxes"); printf("smallest accepted bound: %lld ticks of 1/(%d*2^44)\n", (long long)low, q * q);
  if (c0 > 0 || c1 < NJ - 1) { printf("PARTIAL RUN: columns %d to %d accepted, no claim\n", c0, c1); return 0; }
  if (finite) printf("PROVED: s(%d^2-%d) = s(%d) = %d\n", KK, c, KK * KK - c, KK); else printf("PROVED: s(K^2-%d) = K for every integer K >= %d\n", c, 2 * nm + 2);
  return 0;
}
#endif
