/* Adapted for 316 tiles on rational boards by OpenAI ChatGPT.
 * This is a modification of Hakan Karakus, square-packing, revision
 * 182e923753df4b49286f67a5726b23400e8812ce, external/eight-deletions.
 * Our changes cover board spacing, exact mass, grid traversal, and line bounds.
 * See NOTE.md and the bundled licenses and acknowledgments. */
/* The earlier verifier handled eight deletions on sides 19 through 21. Based on Joost de Winter's s476_proof/src/cover.h
 * at 97b89e9a519832ac046898290b77a35e8565c92a (MIT). See README.md.
 * The position unit below is still 1/12 of a tile. Each fine cell now spans rho/4 coordinate units.
 * See the verification note for the changes to geometric estimates and rounding.
 * Adapted from asa.jp, verify_exact.c, revision c393827610a703c1f017c534c4a9905e49971070.
 * Copyright (c) 2026 asa.jp. MIT license, see licenses/asa-MIT.txt.
 * Use the overflow traps in verify.py. See NOTE.md for the changes.
 *
 * Units.  length: 1 coordinate unit = 1/12, stored as integers times 2^-F.   half-angle tangent u = tan(tilt/2): integers times 2^-M.
 *         angle: 2^-R radian.   edge parameter in [0,1]: 2^-T.   mass: 1/(144*2^32), stored times 2^-12 ("ticks").
 * A position is (x, y, u): (x,y) = lower left corner of the bounding box, u = tan(tilt/2).
 * With c = (1-u^2)/(1+u^2), s = 2u/(1+u^2), C = 12c, S = 12s the vertices are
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
_Static_assert((-3 >> 1)==-2, "arithmetic shift required");
#define BOARD 18
#ifndef GAP
#define GAP 10
#endif
_Static_assert(GAP > 0 && GAP <= 32, "out of range");
enum { SCALE=32768, NUM=SCALE-GAP, CELL_BITS=2, SUBCELLS=4,
       TIME_PAD=256, CLEARANCE=17 };
enum { q = 12 * SUBCELLS, F = 48, FC = F-CELL_BITS, T = 58, M = 50, R = 52, E = 12, CO = 42, GT = 34 }; /* E: ticks per mass unit (log2); CO: tan, cot; GT: d(z)/d(angle) */
#define ONE ((i64)1 << F)
#define LINE ((i64)(12*NUM) << (F-15))
#define SHORT ((i64)(12*GAP) << (F-15))
#define STEP ((i64)NUM << (FC-15)) /* coordinate length of one density cell */
#define TON ((i64)1 << T)
#define BIG ((i64)1 << 61)
#define FAIL (-((i64)1 << 62))
#define TICK ((i64)1 << E)
#ifndef ALTERNATE
#define ALTERNATE 0
#endif
#define SLACK ((i64)(ALTERNATE ? 8192 : 512) << E) /* rounding budget in ticks */

enum { N=BOARD, KK=N, n=N*q, NJ=9, AXIS=12*NJ,
       ALT_END=103, NU=ALTERNATE?31:27,
       COLUMN = NJ*144*NU, ROOTS = NJ*COLUMN };
_Static_assert(AXIS >= 6*(N-1) && ALT_END >= 6*(N-1), "incomplete position range");
static const i64 SC=(i64)1<<32;
static i64 UMAX;
static i64 *g, *Pc, *JL, *JR, *JB, *JT, *Tl, *Ph; /* area density - 1; its cumulative sum in x; jumps; line density per cell; its cumulative sum */
#define PAD 40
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
 * sq = floor(u^2 2^62), W = 2^62 + sq, Nn = 2^62 - sq.  C and S below are within 2 units of 12c and 12s. */
typedef struct { i64 U, W, Nn, C, S; } Ang;
static inline Ang angle(i64 U) {
  Ang a; i64 sq = to64(((i128)U * U) >> (2 * M - 62));
  a.U = U; a.W = ((i64)1 << 62) + sq; a.Nn = ((i64)1 << 62) - sq;
  a.C = to64((((i128)a.Nn * 12) << F) / a.W);
  a.S = to64((((i128)U * 24) << (62 + F - M)) / a.W);
  return a;
}
static inline i64 mulcot(i64 d, const Ang *a) { return sat(fdiv((i128)d * a->Nn, a->U << 13)); } /* d cot(tilt), floor; needs U > 0 */
static inline i64 multan(i64 d, const Ang *a) { return to64(fdiv((i128)d * (a->U << 13), a->Nn)); } /* d tan(tilt), floor */

/* ---------------------------------------------------------------------------------------------------------------- line mass
 * mass (in ticks) of the line I below height z; rounded down / up */
/* PH contains unscaled sums of cell slopes. */
static inline i64 philo(int I,i64 z) {
  if(z<=0)return 0;
  i64 k=min64(n,z/STEP);i128 h=(i128)PH(I,k)*STEP;
  if(k<n)h+=(i128)LT(I,k)*(z-k*STEP);
  return to64(h>>(F-E));
}
static inline i64 phihi(int I,i64 z) {
  if(z<=0)return 0;
  i64 k=min64(n,z/STEP);i128 h=(i128)PH(I,k)*STEP;
  if(k<n)h+=(i128)LT(I,k)*(z-k*STEP);
  return to64(shup(h,F-E));
}
/* ---------------------------------------------------------------------------------------------------------------- area part: one edge
 * Edge from (xa,ya) by (dx,dy), parameter t in [0,1].  g = area density - 1.
 * I = int g dt,  K = int t g dt,  P = int G(x,y) dt with G = int_0^x g dx,  J and A bound integrated changes along the interpolation, unweighted and angular. See NOTE.md. */
typedef struct { i128 I, K, P, J, A; } Edge;
typedef struct { i64 next, near, leave, step, rho; int s; } Dir; /* times: next grid line reached; within r of it; no longer within r of the previous one */
static inline Dir direction(i64 a, i64 d, i64 r, i64 step, i64 rho) {
  Dir D; i64 k = a / STEP, ad = abs64(d), dn = d > 0 ? ((k + 1) * STEP) - a : a - (k * STEP);
  D.s = d > 0 ? 1 : -1; D.step = step; D.rho = rho;
  /* When the step did not saturate, multiplication is at most one unit low.
     The comparison restores the exact original first crossing time. */
  if(step < BIG) {
    i64 z=to64(((i128)dn*step)/STEP);
    D.next=z+((i128)(z+1)*ad<=((i128)dn<<T));
    D.near=D.next-rho;
    D.leave=D.next-step+rho;
    return D;
  }
  D.next = sat(((i128)dn << T) / ad);
  D.near = dn <= r ? 0 : sat(((i128)(dn - r) << T) / ad) - TIME_PAD;
  i64 back = r - (STEP - dn); D.leave = back < 0 ? -1 : sat(((i128)back << T) / ad) + TIME_PAD;
  return D;
}
static inline void cross(Dir *D) { D->leave = D->next + D->rho; D->next = min64(BIG, D->next + D->step); D->near = D->next - D->rho; }
static inline i64 radius(i64 r,i64 step,i64 ad) {
  return TIME_PAD+(step<BIG?to64(((i128)r*step)/STEP):sat(((i128)r<<T)/ad));
}
typedef struct {i64 a,p,jl,jr,jb,jt;} Cell;
static Cell field[n*n];
/* The preceding and following grid lines. At a crossing, the following
   line becomes the preceding one. Both sides feed the SAME maximum.
   The associated angular maximum is scaled by 256. */
typedef struct {i64 pre, post, total, bA, eA, sumA;} Jump;
static inline void carry(Jump *a) {
  a->total+=a->pre;
  a->pre=a->post;
  a->post=0;
  a->sumA+=a->bA;
  a->bA=a->eA;
  a->eA=0;
}
static inline void offer(i64 *m,i64 *w,i64 jump,i64 dist){
  *m=max64(*m,jump);
  *w=max64(*w,jump*dist);
}
static void edge(i64 xa, i64 ya, i64 dx, i64 dy, i64 rx, i64 ry, i64 stx, i64 sty, i64 rhx, i64 rhy, i64 theta, i64 allowance, Edge *e) {
  Dir X = direction(xa, dx, rx, stx, rhx), Y = direction(ya, dy, ry, sty, rhy);
  i64 i = xa / STEP, j = ya / STEP, t = 0, qt = 0, xt = xa; i128 I = 0, K = 0, P = 0;
  Jump jx={0},jy={0};
  for (;;) {
    i64 te = min64(TON, min64(X.next, Y.next));
    if (te > t) {
      const Cell *cell=&field[i*n+j];
      i64 a = cell->a, dt = te - t, qe = to64(((i128)te * te) >> (T + 1)), xe = xa + to64(((i128)dx * te) >> T);
      i64 rel = ((xt + xe) >> 1) - (i * STEP), pm = cell->p + to64(((i128)a * rel) >> (F - E));
      I += (i128)a * dt; K += (i128)a * (qe - qt); P += (i128)pm * dt;

      i64 dist = min64(256, allowance+max64(theta-(t>>(T-8)),(te>>(T-8))-theta));
      if(t<X.leave) offer(&jx.pre,&jx.bA,X.s>0?cell->jl:cell->jr,dist);
      if(te>X.near) offer(&jx.post,&jx.eA,X.s>0?cell->jr:cell->jl,dist);
      if(t<Y.leave) offer(&jy.pre,&jy.bA,Y.s>0?cell->jb:cell->jt,dist);
      if(te>Y.near) offer(&jy.post,&jy.eA,Y.s>0?cell->jt:cell->jb,dist);
      t = te; qt = qe; xt = xe;
    }
    if (te >= TON) break;
    if (X.next <= Y.next) {
      if (i + X.s < 0 || i + X.s >= n) X.next = BIG;
      else { i += X.s; cross(&X); carry(&jx); }
    } else {
      if (j + Y.s < 0 || j + Y.s >= n) Y.next = BIG;
      else { j += Y.s; cross(&Y); carry(&jy); }
    }
  }
  /* End grid lines and the last crossed line */
  carry(&jx);carry(&jy);carry(&jx);carry(&jy);
  /* At each interpolation time, only one side of each crossing can
     contribute. Integrate the linear displacement cap from 0 to 1. */
  i64 cx=min64(TON,(rhx+1)>>1),cy=min64(TON,(rhy+1)>>1);
  e->I=I; e->K=K; e->P=P;
  e->J=(i128)jx.total*cx+(i128)jy.total*cy;
  e->A=shup((i128)jx.sumA*cx+(i128)jy.sumA*cy,8);
}

/* ---------------------------------------------------------------------------------------------------------------- one box */
typedef struct { i64 X0, X1, Y0, Y1, U0, U1; } Box;
typedef struct { i64 x, y, hx, hy, ht, rx, ry; Ang a, a0, a1; i128 F0, G[3], V[3]; } Ctx; /* F0 >= .. : area value (ticks); G gradient; V its variation */
static int prepare(const Box *b, Ctx *k) {
  k->x = (b->X0 + b->X1) >> 1; k->y = (b->Y0 + b->Y1) >> 1; i64 U = (b->U0 + b->U1) >> 1; if (U == 0) U = 1;
  k->hx = max64(b->X1 - k->x, k->x - b->X0); k->hy = max64(b->Y1 - k->y, k->y - b->Y0); i64 hu = max64(b->U1 - U, U - b->U0);
  k->a = angle(U); k->a0 = angle(b->U0); k->a1 = angle(b->U1);
  k->ht = to64(cdiv((i128)hu << (62 + 1 + R - M), k->a0.W)); /* |angle - angle(U)| <= 2 hu / (1 + u0^2) */
  i64 mv = to64(shup((i128)k->ht * 12, R - F)) + 8; k->rx = k->hx + mv+8; k->ry = k->hy + mv+8; if (k->rx >= STEP || k->ry >= STEP) return 0;
  i64 C = k->a.C, S = k->a.S, x = k->x, y = k->y;
  if (S == 0) return 0;
  i64 stS = sat(((i128)STEP << T) / S), stC = sat(((i128)STEP << T) / C);
  i64 ss = to64(((i128)S * S) >> F), sc = to64(((i128)S * C) >> F), cc = to64(((i128)C * C) >> F), full = (i64)144 << F;
  /* Angular changes for the three possible vertex speed bounds.
     Include 16 coordinate units for the rounded reference edge. */
  i64 aC = min64(mv+8, to64(shup((i128)(C+mv+8)*k->ht,R))+16);
  i64 aS = min64(mv+8, to64(shup((i128)(S+mv+8)*k->ht,R))+16);
  i64 aD = min64(mv+8, to64(shup((i128)(max64(S,abs64(C-S))+2*mv+8)*k->ht,R))+16);
  Edge e[4];
  i64 allowance=3+(k->ht>>(R-8));
#define EDGE(num,X,Y,dx,dy,ax,ay,sx,sy,A) do { \
    i64 rx=k->hx+(ax),ry=k->hy+(ay); \
    i64 rhx=radius(rx,sx,abs64(dx)),rhy=radius(ry,sy,abs64(dy)); \
    edge(X,Y,dx,dy,rx,ry,sx,sy,rhx,rhy,(A)/(full>>8),allowance,&e[num]); \
  } while(0)
  EDGE(0,x,y+C,S,-C,aC,aS,stS,stC,ss);
  EDGE(1,x+S,y,C,S,aC,aC,stC,stS,sc);
  EDGE(2,x+S+C,y+S,-S,C,aD,aC,stS,stC,cc);
  EDGE(3,x+C,y+S+C,-C,-S,aS,aD,stC,stS,full-sc);
#undef EDGE
  /* area value: sum over the edges of dy * int G dt */
  i64 dy[4] = {-C, S, C, -S}; i128 f = 0; for (int i = 0; i < 4; i++) f += ((e[i].P >> (T - 12)) * dy[i]) >> (F + 12); k->F0 = f; /* e.P has E + T fraction bits */
  i64 I[4], Kk[4], J[4], Ia = 0; for (int i = 0; i < 4; i++) { I[i] = to64(e[i].I >> (T - 20)); Kk[i] = to64(e[i].K >> (T - 20)); J[i] = to64(shup(e[i].J, T - 20)) + 1; Ia += abs64(I[i]) + 1; }
  k->G[0] = ((i128)C * (I[2] - I[0]) + (i128)S * (I[1] - I[3])) >> (F + 20 - E);
  k->G[1] = ((i128)S * (I[2] - I[0]) + (i128)C * (I[3] - I[1])) >> (F + 20 - E);
  i128 gt = (i128)ss * I[0] + (i128)sc * I[1] + (i128)cc * I[2] + (i128)(full - sc) * I[3]; i128 kk = ((i128)Kk[0] + Kk[1] + Kk[2] + Kk[3]) * 144;
  k->G[2] = (gt >> (F + 20 - E)) - (kk >> (20 - E));
  i64 Cu = C + mv, Su = S + mv, q1 = J[0] + J[2], q2 = J[1] + J[3];
  k->V[0] = shup((i128)Cu * q1 + (i128)Su * q2 + (i128)mv * Ia, F + 20 - E) + 1;
  k->V[1] = shup((i128)Su * q1 + (i128)Cu * q2 + (i128)mv * Ia, F + 20 - E) + 1;
  i128 qa=4;
  for(int z=0;z<4;z++)qa+=shup(e[z].A,T-20);
  k->V[2] = shup((qa << F) * 144 + (i128)mv * 12 * Ia, F + 20 - E) + 1;
  return 1;
}
static inline i128 hterm(i64 h, i128 G, int bits) { return shup(G * h, bits); } /* h * G rounded up, G >= 0 */

/* Direct interval bounds on chords. This replaces the original paired
 * endpoint argument. A board grid narrower than a tile allows work all
 * the way to zero angle without taking any cotangent at zero. */
static inline i64 cotupper(i64 d, const Ang *low) {
  if(d<=0) return 0;
  if(!low->U) return BIG;
  return mulcot(d,low)+2;
}
static inline i64 ta_upper(i64 d, const Ang *high) {
  return d<=0 ? 0 : multan(d,high)+2;
}
static i64 chord_sum(const Box *b, const Ctx *k) {
  const Ang *low=&k->a0, *high=&k->a1;
  const i64 cl=high->C-2, ch=low->C+2, sl=low->S-2;
  const i64 span=low->C+low->S-5;
  i64 total=0;
  for(int vertical=0;vertical<2;vertical++){
    i64 a0=vertical?b->X0:b->Y0, a1=vertical?b->X1:b->Y1;
    i64 h0=vertical?b->Y0:b->X0, h1=vertical?b->Y1:b->X1;
    for(int j=(int)(a1/LINE)+1;j<N && j*LINE<a0+span;j++){
      const i64 d0=j*LINE-a1, d1=j*LINE-a0;
      const i64 p=mulcot(d0,high)-2, r=cotupper(d1-cl,low);
      i64 lo,hi;
      if(vertical) {
        lo=max64(ch-p,ta_upper(d1-sl,high));
        hi=min64(cl+multan(d0,low)-2,span-r);
      } else {
        lo=max64(ta_upper(ch-d0,high),r);
        hi=min64(sl+p,span-ta_upper(d1-sl,high));
      }
      if(h1+lo<h0+hi)
        total+=max64(0,philo(j,h0+hi)-phihi(j,h1+lo));
    }
  }
  return total;
}

/* ---------------------------------------------------------------------------------------------------------------- first-order bound
 * An end point z of the part of a line inside Q: value z at the centre, gradient (g1 along the axis across the line, 1 along the line, gt per radian), remainder. */
typedef struct { i64 z, g1, gt, rem; } End;
typedef struct { int I, vert, opt, nu, nv; End u[2], v[2]; } Lin;
/* adds sg * mass(z(p)) to the running first-order bound */
static inline int addend(const Lin *l, int sg, const End *e, const Ctx *k, i128 *val, i128 *G, i128 *err, i128 *w) {
  i64 h1 = l->vert ? k->hx : k->hy, h2 = l->vert ? k->hy : k->hx, z = e->z, m = to64(fdiv(z, STEP)); if (m < -PAD + CLEARANCE || m >= n + PAD - CLEARANCE) return 0;
  i64 D = LT(l->I, m); *val += sg > 0 ? philo(l->I, z) : -(i128)phihi(l->I, z);
  G[l->vert ? 0 : 1] += sg * (((i128)D * e->g1) >> (CO - E)); G[l->vert ? 1 : 0] += (i128)sg * D * TICK; G[2] += sg * (((i128)D * e->gt) >> (GT - E));
  i64 r1 = to64(shup((i128)abs64(e->g1) * h1, CO)), rt = to64(shup((i128)abs64(e->gt) * k->ht, GT + R - F)), r = r1 + h2 + rt + e->rem; if (r > 4 * ONE) return 0;
  i128 up = 0, dn = 0; i64 p = (m + 1) * STEP - z, c = m + 1; for (; p < r; p += STEP, c++) { i64 d = sg > 0 ? D - LT(l->I, c) : LT(l->I, c) - D; if (d > 0) up += (i128)d * min64(STEP, r - p); }
  p = z - m * STEP; c = m - 1; for (; p < r; p += STEP, c--) { i64 d = sg > 0 ? LT(l->I, c) - D : D - LT(l->I, c); if (d > 0) dn += (i128)d * min64(STEP, r - p); }
  i128 f = shup(up > dn ? up : dn, F - E), rm = shup((i128)D * e->rem, F - E) + 1; *err += f + rm;
  if (f > 0) { int a = l->vert ? 0 : 1; i64 rr = (r >> 20) + 1; w[a] += f * (r1 >> 20) / rr; w[1 - a] += f * (h2 >> 20) / rr; w[2] += f * (rt >> 20) / rr; }
  return 1;
}
static i128 first_order(const Ctx *k, i64 *wout) {
  if (k->a0.U < ((i64)1 << (M - 20))) return FAIL;
  const Ang *a = &k->a; const i64 B = LINE, C = a->C, S = a->S, U = a->U;
  i64 sig = to64((((i128)k->a0.U << (62 + 1 + 10)) / k->a0.W)) - 1; /* sin(smallest tilt), 2^-60, rounded down */
  i64 A = to64(cdiv((i128)k->ht << (60 - R + 30), sig)); if (A > ((i64)2 << 30)) return FAIL;   /* ht / sin, 2^-30 */
  i64 cot = to64(((i128)a->Nn << CO) / (U << 13)), tan = to64(((i128)(U << 13) << CO) / a->Nn), th = k->ht;
  i64 th2 = to64(shup((i128)th * th, 2 * R - F)) + 1, grad = (th >> (R - F + 24)) + 64; /* th^2 (2^-F); allowance for the rounding of the gradients */
  Lin L[4]; int nl = 0;
  for (int vert = 1; vert >= 0; vert--) {
    i64 o = vert ? k->x : k->y, base = vert ? k->y : k->x, h = vert ? k->hx : k->hy, e = h + to64(shup((i128)th * 12, R - F)) + 8;
    i64 qh = sat(cdiv((i128)h << 60, sig)); if (qh > 64 * ONE) return FAIL; /* h / sin */
    i64 mix = to64(shup((i128)A * qh, 30)) + 1, mixt = to64(shup((i128)th * h, R - 1)) + 4;    /* ht h / sin^2 ; 2 ht h */
    for (i64 j = fdiv(o - h, B) + 1; j * B <= o + S + C + e; j++) {
      if (j < 1 || j >= N) continue; if (nl == 4) return FAIL;
      Lin *l = &L[nl++]; i64 d = j * B - o; l->I = (int)j; l->vert = vert; l->opt = d <= h || d >= S + C - e; l->nu = l->nv = 0; End *z;
#define COTREM(DD, EX) (6 * th2 + (EX) + to64(shup((i128)shup((i128)A * A, 30) * sat(cdiv((i128)(DD) << 60, sig)), 30)) + mix + grad)
#define TANREM(NUM, DD) (to64(shup((i128)th2 * ((to64(NUM) << 20) + to64(shup((DD), F - 22))), 21) + mixt + grad))
      i64 dcot = mulcot(d, a), dcc = mulcot(d - 12*ONE, a) + to64(((i128)C * U) >> M); /* d cot ; (d - C) cot = (d - 12) cot + C u */
      if (abs64(dcot) > 64 * ONE && d <= S + e) return FAIL; if (abs64(dcc) > 64 * ONE && d >= C - e) return FAIL;
      i64 Da = abs64(d) + h, Dc = abs64(d - C) + e, Ds = abs64(d - S) + e; if ((d <= S + e && Da > 64 * ONE)) return FAIL;
      if (vert) {
        if (d <= S + e) { z = &l->v[l->nv++]; z->z = base + C - dcot; z->g1 = cot; z->gt = ((d - S) >> (F - GT)) + to64(((i128)dcot * cot) >> (F + CO - GT)); z->rem = COTREM(Da, 0); }
        if (d >= S - e) { z = &l->v[l->nv++]; i64 dt = multan(d - S, a); z->z = base + dt; z->g1 = -tan; z->gt = ((d - 2 * S) >> (F - GT)) + to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(63, Da); }
        if (d <= C + e) { z = &l->u[l->nu++]; i64 dt = multan(d, a); z->z = base + C + dt; z->g1 = -tan; z->gt = ((d - S) >> (F - GT)) + to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(12, Da); }
        if (d >= C - e) { z = &l->u[l->nu++]; z->z = base + S + C - dcc; z->g1 = cot; z->gt = ((d - C - S) >> (F - GT)) + to64(((i128)dcc * cot) >> (F + CO - GT)); z->rem = COTREM(Dc, to64(shup((i128)A * (6 * (i128)(th >> (R - F)) + 6), 30)) + 1); }
      } else {
        if (d <= C + e) { z = &l->v[l->nv++]; i64 dt = multan(C - d, a); z->z = base + dt; z->g1 = tan; z->gt = ((C - d) >> (F - GT)) + to64(((i128)(dt - S) * tan) >> (F + CO - GT)); z->rem = TANREM(44, Dc); }
        if (d >= C - e) { z = &l->v[l->nv++]; z->z = base + dcc; z->g1 = -cot; z->gt = ((2 * C - d) >> (F - GT)) - to64(((i128)dcc * cot) >> (F + CO - GT)); z->rem = COTREM(Dc, to64(shup((i128)A * (6 * (i128)(th >> (R - F)) + 6), 30)) + 1); }
        if (d <= S + e) { z = &l->u[l->nu++]; z->z = base + S + dcot; z->g1 = -cot; z->gt = ((C - d) >> (F - GT)) - to64(((i128)dcot * cot) >> (F + CO - GT)); z->rem = COTREM(Da, 0); }
        if (d >= S - e) { z = &l->u[l->nu++]; i64 dt = multan(d - S, a); z->z = base + S + C - dt; z->g1 = tan; z->gt = ((C - d + S) >> (F - GT)) - to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(30, Ds); }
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
/* Add independently bounded chords to the area estimate. */

static i64 direct(const Box *b, const Ctx *k) {
  i64 ls=chord_sum(b,k);
  if(!ls) return FAIL;
  return sat(k->F0-SLACK+ls
    -hterm(k->hx,abs128(k->G[0])+1+k->V[0],F)
    -hterm(k->hy,abs128(k->G[1])+1+k->V[1],F)
    -hterm(k->ht,abs128(k->G[2])+1+k->V[2],R));
}

static int outside(const Box *b) { Ang a = angle(b->U0); i64 w = (a.S + a.C - 5) / 2, h = (KK/2)*LINE; return b->X0 + w > h || b->Y0 + w > h; } /* centre beyond the quarter */
static void halve(const Box *b, int d, Box *u, Box *v) {
  *u = *v = *b; if (d == 0) u->X1 = v->X0 = (b->X0 + b->X1) >> 1; else if (d == 1) u->Y1 = v->Y0 = (b->Y0 + b->Y1) >> 1; else u->U1 = v->U0 = (b->U0 + b->U1) >> 1;
}
/* Input checks, mass and expansion of the finite table. */
static i64 *QA, *QL; static int mq;
static i64 rd(FILE *f) { long long z; if (fscanf(f, "%lld", &z) != 1 || z < 0 || z > ((long long)1 << 35)) die("entry missing, negative or too large"); return z; }
static i64 cellA(int i, int j) { int u = i < mq ? i : n - 1 - i, v = j < mq ? j : n - 1 - j; return QA[(i64)u * mq + v]; }
static i64 lineA(int I, int k) { int J = I <= N / 2 ? I : N - I, v = k < mq ? k : n - 1 - k; return QL[(i64)J * mq + v]; }
static void frac(i128 a, i128 b) { i128 w = a / b; a -= w * b; printf("%lld.", (long long)w); for (int i = 0; i < 15; i++) { a *= 10; printf("%d", (int)(a / b)); a %= b; } }
static int mass_report(i128 G,i128 U) {
  i128 mass=(i128)N*N*U-G;
  if(mass>=316*U)die("mass must be strictly below 316");
  printf("Board %d/%d, mass ",18*NUM,SCALE); frac(mass,U); puts("...");
  return 1;
}
static int load_finite(FILE *f) {
  mq = n / 2; QA = malloc((size_t)mq * mq * 8); QL = calloc((size_t)(N / 2 + 1) * mq, 8); i128 m = 0;
  if(!QA||!QL)die("allocation");
  for (i64 k = 0; k < (i64)mq * mq; k++) { QA[k] = rd(f); m += (i128)4 * NUM * NUM * QA[k]; } for (int i = 0; i < mq; i++) for (int j = 0; j < i; j++) if (QA[(i64)i * mq + j] != QA[(i64)j * mq + i]) die("diagonal symmetry");
  for (int I = 1; I <= N / 2; I++) for (int v = 0; v < mq; v++) { QL[(i64)I * mq + v] = rd(f); m += (i128)(2 * I == N ? 1 : 2) * 2 * 2 * q * NUM * SCALE * QL[(i64)I * mq + v]; }
  i128 U = (i128)SC * q * q * SCALE * SCALE; return mass_report((i128)N * N * U - m, U);
}
static void tables(void) {
  i64 m = (i64)n * n; g = malloc(m * 8); Pc = calloc((i64)n * (n + 1), 8); JL = calloc(m, 8); JR = calloc(m, 8); JB = calloc(m, 8); JT = calloc(m, 8); Tl = calloc(to64(N + 1) * (n + 2 * PAD), 8); Ph = calloc(to64(N + 1) * (n + 1), 8);
  if(!g||!Pc||!JL||!JR||!JB||!JT||!Tl||!Ph)die("allocation");
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) g[(i64)i * n + j] = cellA(i, j) - SC;
  for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) Pc[(i64)j * (n + 1) + i + 1] = Pc[(i64)j * (n + 1) + i] + g[(i64)i * n + j];
  /* Each side pays the full direct jump and at least half the jump
     to either diagonal neighbour on that side. */
  for(int i=0;i<n;i++)for(int j=0;j<n;j++){
    i64 id=i*n+j;

    for (int side=0;side<4;side++){
      int di=(side==1)-(side==0),dj=(side==3)-(side==2),u=i+di,v=j+dj;
      if(u<0||u>=n||v<0||v>=n)continue;
      i64 x=abs64(g[id]-g[u*n+v]);
      for(int q0=-1;q0<=1;q0+=2){
        int p0=u+dj*q0,p1=v+di*q0;
        if(p0>=0&&p0<n&&p1>=0&&p1<n)
          x=max64(x,(abs64(g[id]-g[p0*n+p1])+1)/2);
      }
      (side==0?JL:side==1?JR:side==2?JB:JT)[id]=x;
    }
    field[id]=(Cell){g[id],to64(((i128)Pc[j*(n+1)+i]*STEP)>>(F-E)),JL[id],JR[id],JB[id],JT[id]};
  }
  for (int I = 1; I < N; I++) for (int k = 0; k < n; k++) { LT(I, k) = 12 * lineA(I, k); PH(I, k + 1) = PH(I, k) + LT(I, k); }
}
static i64 isqrt2(void) { /* smallest U with (U/2^M + 1)^2 >= 2, i.e. U/2^M >= sqrt(2) - 1 = tan(45/2 degrees) */
  i64 lo = 0, hi = (i64)1 << M; while (lo < hi) { i64 mid = (lo + hi) / 2; i128 z = (i128)mid + ((i64)1 << M); if (z * z >= (i128)2 << (2 * M)) hi = mid; else lo = mid + 1; } return lo; }

static void init(const char *file) {
  FILE *f=fopen(file,"rb");
  char tag[16],extra;
  int k0,q0;
  long long scale; int gap;
  if (!f || fscanf(f,"%15s %d %d %lld %d",tag,&k0,&q0,&scale,&gap)!=5 || gap!=GAP ||
      strcmp(tag,"SHRINK") || k0!=KK || q0!=q || scale!=SC)
    die("wrong certificate type, board, mesh or scale");
  if (!load_finite(f)) die("board mass check failed");
  if (fscanf(f," %c",&extra)!=EOF || ferror(f)) die("extra data or read error");
  fclose(f);
  tables();
  UMAX=isqrt2();
  if (UMAX<=((i64)26<<(M-6)) || UMAX>((i64)27<<(M-6))) die("angle coverage");
}

/* Column-major order follows the reference. All AXIS x AXIS x NU boxes
   are regenerated from indices. No spatial or angle endpoints are imported. */
static Box root(int id) {
  int i=id/COLUMN, j=(id/(144*NU))%NJ;
  int x=12*i+(id/(12*NU))%12, y=12*j+(id/NU)%12, u=id%NU;
#if ALTERNATE
  /* The bounding-box starts are at most 6*(N-1) in twelfths. */
  const i128 D=(i128)ALT_END*ONE;
  Box b={to64(x*D/AXIS),to64((x+1)*D/AXIS),to64(y*D/AXIS),to64((y+1)*D/AXIS),
         u*UMAX/NU,(u+1)*UMAX/NU};
#else
  Box b={(i64)x<<F,(i64)(x+1)<<F,(i64)y<<F,(i64)(y+1)<<F,
         (i64)u<<(M-6),min64(UMAX,(i64)(u+1)<<(M-6))};
#endif
  return b;
}
