/* verify.c  FINITE checker at resolution 1/24, adapted from asa.jp's verify_exact.c.
 * See extend/CHECK24.md and its supplements for the bounds.
 * Core argument: https://github.com/asa20261224/squares-k2-minus-9
 * Upstream 1/24 checker: https://github.com/asa20261224/squares-k2-minus-10
 * Immediate source: JoostdeWinter/square-packing, s891_s1671_proof/verify.c.
 * -DQ24_GUIDED uses optional split directions. See Replay.md.
 * Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter.
 * Original license:
 * MIT License
 * 
 * Copyright (c) 2026 asa.jp
 * 
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 * 
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 * 
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 *
 * Build with GCC for signed, arithmetic right shifts and checked overflow:
 *   gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify.c -o verify
 *   ./verify side28.txt [first_column last_column]
 *   ./verify side29.txt [first_column last_column]
 * Use -DQ24_SCALAR to force the portable scalar code even on AVX-512 machines.
 * Optional environment Q24_BUDGET=positive caps bound calls per starting box.
 * It only causes rejection, never unconditional acceptance of a region.
 *
 * Units. Length: one cell = 1/24, integers times 2^-F. Half-angle tangent u:
 * integers times 2^-M. Angle: 2^-R radians. Edge parameter in [0,1]: 2^-T.
 * Mass: 1/(576*2^32), stored times 2^-12 ("ticks").
 * A position (x, y, u) uses the lower left of the bounding box, u=tan(tilt/2).
 * With c=(1-u^2)/(1+u^2), s=2u/(1+u^2), C=24c, S=24s the vertices are
 * A1=(x,y+C), A2=(x+S,y), A3=(x+S+C,y+S), A4=(x+C,y+S+C).
 */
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
enum { q = 24, F = 48, T = 58, M = 50, R = 52, E = 12, CO = 42, GT = 34 }; /* E: ticks per mass unit (log2); CO: tan, cot; GT: d(z)/d(angle) */
#define ONE ((i64)1 << F)
#define TON ((i64)1 << T)
#define BIG ((i64)1 << 61)
#define FAIL (-((i64)1 << 62))
#define TICK ((i64)1 << E)
#define SLACK ((i64)1 << 20)  /* See CHECK24.md. */
static int n, N, KK, NJ;
static i64 SC, UMAX, budget;

static _Thread_local int first_tilt;
static i64 *g, *Pc, *Tl, *Ph; /* area density minus one, its x primitive, line density and primitive */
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
 * sq = floor(u^2 2^62), W = 2^62 + sq, Nn = 2^62 - sq.  C and S below are within 2 units of 24c and 24s. */
typedef struct { i64 U, W, Nn, C, S; } Ang;
static inline Ang angle(i64 U) {
  Ang a; i64 sq = to64(((i128)U * U) >> (2 * M - 62));
  a.U = U; a.W = ((i64)1 << 62) + sq; a.Nn = ((i64)1 << 62) - sq;
  a.C = to64((((i128)a.Nn * q) << F) / a.W);
  a.S = to64((((i128)U * (2*q)) << (62 + F - M)) / a.W);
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
 * I = int g dt, K = int t g dt, P = int G(x,y) dt with G = int_0^x g dx.
 * J, W together give a one-sided bound on the loss from grid crossings.
 * See AllTilts.md for the factors multiplying J and W. */
typedef struct { i128 I, K, P, J, W; } Edge;
typedef struct {i64 a,p;} Cell;
static Cell *cells;
#if defined(__AVX512DQ__) && defined(__AVX512CD__) && !defined(Q24_SCALAR)
#define Q24_VECTOR 1
#include <immintrin.h>
#endif
static i64 *jump[7];
static uint64_t *pairs;
static void jump_init(void) {
  /* jump[0] at grid line k and height j, then padded by 1,2,4,8,16,32 cells in both directions */
  pairs=calloc((i64)n*n*7,sizeof(*pairs));
  for(int z=0;z<7;z++){
    jump[z]=(z?jump[0]+((i64)z*n*n):calloc(7*(i64)n*n,8));
    for(int k=1;k<n;k++)for(int j=0;j<n;j++){
      int i=k*n+j;
      if(z==0){
        i64 d0=g[i]-g[i-n];
        jump[0][i]=abs64(d0);
        uint64_t m=(abs64(d0)+255)>>8;
        pairs[i]=d0>0?(m<<32):m;
      }
      else{
        int d=z<=2?1:(1<<(z-2));
        uint64_t *w=pairs+((i64)(z-1)*n+k)*n;
        uint64_t m=w[j],l=w[max64(0,j-d)],r=w[min64(n-1,j+d)];
        uint64_t up=max64(m>>32,max64(l>>32,r>>32));
        unsigned dn=max64((unsigned)m,max64((unsigned)l,(unsigned)r));
        pairs[z*n*n+i]=(up<<32)|dn;
        i64 *p=jump[z-1]+k*n;
        jump[z][i]=max64(p[j],max64(p[max64(0,j-d)],p[min64(n-1,j+d)]));
      }
    }
  }
}
/* For each grid line, first bound the possible displacement at its
   reference crossing by the smaller of the global and local angle
   estimates. Use that width for both jump lookup and angular variation.
   The scalar and eight-lane paths both round outwards. */
static inline void crossings(i64 x, i64 y, i64 dx, i64 dy, i64 rx, i64 ry, i64 step, i64 A, i128 *J, i128 *W, i64 ga, i64 dg, i64 mv, int first, i64 step1){
 const i64 full=(i64)(q*q)<<F;
 const unsigned L=1U<<22;
#ifdef Q24_VECTOR
 int up=(dg<0);
#endif
 if(dx<0){x+=dx;y+=dy;dx=-dx;dy=-dy;A=full-A;ga+=dg;dg=-dg;}
 int lo=(int)max64(1,(x-rx+ONE-1)>>F),hi=(int)min64(n-1,(x+dx+rx)>>F);
 if(lo>hi)return;
 i64 rho=(i64)(((i128)(rx+8)*step)>>(F))+128;

 i64 t=(i64)(((i128)(((i64)lo<<F)-x)*step)>>F);
 unsigned av=(unsigned)(rho>>(T-23))+3;
 av=(av+3)>>2; if(av>L)av=L;
 unsigned base=(unsigned)(((i128)(rx-mv+32)*step1)>>(F+T+1-22))+1;
 unsigned rise=(unsigned)(((i128)mv*step1)>>(F+T+1-26))+1;
 unsigned broaden=(unsigned)((2*mv)>>(F-20))+16;
 unsigned ay=(unsigned)(abs64(dy)>>(F-20))+1;
 unsigned ryo=first?1:(unsigned)(ry>>(F-22))+2;
 int g0=(int)(ga>>(F-20)),g1=(int)(dg>>(F-20));
 unsigned acon=q*((unsigned)(mv>>(F-20))+1)+q*q+2;
 int at=(int)(A>>(F-20));
#ifdef Q24_VECTOR
 if(hi-lo+1>=6){
   unsigned cap=L;
   i64 an=abs64(dy);
   /* For jumps aligned with the normal, a triangular bound
      replaces the two-sided crossing estimate when cheaper. */
   if(an>=ONE){
     uint64_t d0=(uint64_t)(((i128)(an+mv)*(rx-mv)+(i128)(dx+mv)*(ry-mv))>>(2*F-16));
     uint64_t u=(uint64_t)shup((i128)(dx+mv)*ry+(i128)mv*mv,2*F-16);
     uint64_t den=(uint64_t)(((i128)dx*(an-mv))>>(2*F-18));
     uint64_t a0=u*u+256, a1=d0*den;
     if(a0<a1)cap=(unsigned)((a0*L+a1-1)/a1);
   }
   typedef __m512i V;
   #define VQ(x) _mm512_set1_epi64((i64)(x))
   #define VA(a,b) _mm512_add_epi64((a),(b))
   #define VS(a,b) _mm512_sub_epi64((a),(b))
   #define VM(a,b) _mm512_mullo_epi64((a),(b))
   #define VL(a,k) _mm512_slli_epi64((a),(k))
   #define VR(a,k) _mm512_srai_epi64((a),(k))
   #define MINV(a,b) _mm512_min_epi64((a),(b))
   #define MAXV(a,b) _mm512_max_epi64((a),(b))
   #define ABV(a) _mm512_abs_epi64(a)
   V lane=_mm512_set_epi64(7,6,5,4,3,2,1,0);
   V tv=VA(VQ(t),VM(VQ(step),lane));
   V off=VM(VQ(n),VA(VQ(lo),lane));
   V sj=VQ(0),sw=VQ(0);
   const unsigned rr=(rise+q-1)/q;
   for(int k=lo;k<=hi;k+=8){
     V tt=VR(MINV(MAXV(tv,VQ(0)),VQ(TON)),T-22);
     V vt=VA(VQ(g0),VR(VM(VQ(g1),tt),22));
     V vel=VA(VQ(broaden),ABV(vt));
     V aw=MINV(VQ(av),VA(VQ(base+1),VR(VM(vel,VQ(rr)),24)));
     V rh=MINV(VQ(L),VL(aw,1));
     V dz=VA(VQ(ryo+40),VR(VM(rh,VQ(ay)),20));
     V pos=VA(VQ(y>>(F-22)),VR(VM(VQ(dy>>(F-20)),tt),20));
     V j=MINV(VQ(n-1),MAXV(VQ(0),VR(pos,22)));
     V fr=_mm512_and_epi64(pos,VQ(L-1));
     V z=VS(VQ(65),_mm512_lzcnt_epi64(VR(VS(dz,VQ(1)),22)));
     z=_mm512_maskz_mov_epi64(_mm512_cmple_epi64_mask(MINV(fr,VS(VQ(L),fr)),dz),z);
     V ix=VA(VA(off,j),VM(z,VQ(n*n)));
     __mmask8 active=(__mmask8)((1u<<min64(8,hi+1-k))-1);
     V raw=_mm512_mask_i32gather_epi64(VQ(0),active,_mm512_cvtepi64_epi32(ix),pairs,8);
     V jp=VR(raw,32);
     V jn=_mm512_and_epi64(raw,VQ(0xffffffff));
     V jmp=MAXV(jp,jn);
     V easy=VS(jmp,up?jn:jp);
     easy=_mm512_maskz_mov_epi64(_mm512_cmpgt_epi64_mask(aw,VQ(cap)),easy);
     jmp=VS(jmp,easy);
     V ac=ABV(VS(VQ(at),VM(VR(tt,2),VQ(q*q))));
     V coeff=MINV(VQ((i64)(q*q)<<20),VA(ac,VA(VQ(acon),VM(VR(VA(rh,VQ(7)),3),VQ(q*q)))));
     V wc=VR(VA(VM(aw,coeff),VQ((1LL<<26)-1)),26);
     sj=VA(VA(sj,VM(easy,VQ(cap))),VM(jmp,aw));sw=VA(sw,VM(jmp,wc));
     off=VA(off,VQ(n*8));tv=VA(tv,VQ(step*8));
   }
   *J+=((i128)_mm512_reduce_add_epi64(sj))<<(32+T-24-22);
   *W+=((i128)_mm512_reduce_add_epi64(sw))<<(32+T-12-24-16);
   #undef VQ
   #undef VA
   #undef VS
   #undef VM
   #undef VL
   #undef VR
   #undef MINV
   #undef MAXV
   #undef ABV
   return;
 }
#endif
 i64 sum=0; i128 weighted=0;
 for(int k=lo;k<=hi;k++){
   i64 ta=max64(0,min64(TON,t));
   unsigned tq=(unsigned)(ta>>(T-22));
   int vt=g0+(int)(((i64)g1*tq)>>22);
   unsigned vel=(unsigned)abs(vt)+broaden;
   unsigned aw=base+(unsigned)(((uint64_t)rise*vel)>>24)/q+1;
   aw=aw<av?aw:av;
   unsigned rh=2*aw; if(rh>L)rh=L;
   unsigned dz=ryo+(unsigned)(((uint64_t)rh*ay)>>20)+4;
   i64 pos=y+(i64)(((i128)ta*dy)>>T);
   int j=(int)min64(n-1,max64(0,pos>>F));
   unsigned fr=(unsigned)(pos>>(F-22))&(L-1);
   int z=(fr>dz&&fr<L-dz&&dz<L)?0:1;
   if(dz>L)z=33-__builtin_clz((dz-1)>>22);
   i64 jmp=jump[z][k*n+j];
   unsigned a=(unsigned)abs(at-(int)(tq>>2)*q*q)+acon+q*q*((rh+7)>>3);
   unsigned coeff=a>((unsigned)(q*q)<<20)?((unsigned)(q*q)<<20):a;
   sum+=jmp*aw;
   unsigned wc=(unsigned)((((uint64_t)aw*coeff)+((1ULL<<20)-1))>>20);
   weighted+=(i128)jmp*wc;
   t+=step;
 }
 *J+=((i128)sum)<<(T-22);
 *W+=weighted<<(T-22-12);
}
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
/* Very small tilt. Integrate over the path from the reference to a point in the box.
   Fast and slow below refer to the rate of change with edge parameter t.
   See SmallTilt.md for units, crossing and quadrature bounds. */
static void sharp(i64 xa, i64 ya, i64 dx, i64 dy, i64 rx, i64 ry, i64 stx, i64 sty, i64 rhx, i64 rhy, i64 A, Edge *e) {
  Dir X = direction(xa, dx, rx, stx, rhx), Y = direction(ya, dy, ry, sty, rhy);
  i64 i = xa >> F, j = ya >> F, t = 0, qt = 0, xt = xa; i128 I = 0, K = 0, P = 0, J = 0;
  i128 W=0;
  int vert=abs64(dx)<abs64(dy); i64 r=vert?rx:ry;
  /* Upward reciprocal, avoiding a division on each crossing. */
  i64 inv=to64((((i128)1<<62)+r-1)/r);
  i64 tfar=(vert?rhy:rhx)/2 + 4096;
  i64 yt=ya;
  for (;;) {
    i64 te = min64(TON, min64(X.next, Y.next));
    if (te > t) {
      i64 c = i * n + j, a = cells[c].a, dt = te - t, qe = to64(((i128)te * te) >> (T + 1)), xe = xa + to64(((i128)dx * te) >> T);
      i64 rel = ((xt + xe) >> 1), pm = cells[c].p + to64(((i128)a * rel) >> (F - E));
      I += (i128)a * dt; K += (i128)a * (qe - qt); P += (i128)pm * dt;

      /* Slow coordinate first. Average the positive part of the linear crossing envelope by its trapezoid. */
      i64 ye=ya + to64(((i128)dy*te)>>T);
      i64 d0=(vert?xt-(i<<F):yt-(j<<F)),d1=(vert?xe-(i<<F):ye-(j<<F));
      i64 u0=(vert?yt-(j<<F):xt-(i<<F)),u1=(vert?ye-(j<<F):xe-(i<<F));
      i128 jj=0;
      i64 left=min64(d0,d1), right=ONE-max64(d0,d1);
      if(left<=r+8){
        i64 m=vert?jump[0][i*n+j]:jump[0][j*n+i];
        i64 p=max64(0,r+8-d0)+max64(0,r+8-d1);
        i64 f=min64((i64)1<<32,to64(shup((i128)p*inv,31)));
        i64 a=min64(dt,to64(shup((i128)dt*f,32)));
        jj+=(i128)m*a;
      }
      if(right<=r+8){
        i64 m=vert?(i==n-1?0:jump[0][(i+1)*n+j]):(j==n-1?0:jump[0][(j+1)*n+i]);
        i64 p=max64(0,r+8-(ONE-d0))+max64(0,r+8-(ONE-d1));
        i64 f=min64((i64)1<<32,to64(shup((i128)p*inv,31)));
        i64 a=min64(dt,to64(shup((i128)dt*f,32)));
        jj+=(i128)m*a;
      }
      /* Fast coordinate next. Allow all three possible slow coordinate cells. */
      i64 u=vert?ry:rx;
      if(min64(u0,u1)<=u+8){
        i64 m=vert?jump[1][j*n+i]:jump[1][i*n+j];
        jj+=(i128)m*min64(dt,tfar);
      }
      if(max64(u0,u1)>=ONE-u-8){
        i64 m=vert?(j==n-1?0:jump[1][(j+1)*n+i]):(i==n-1?0:jump[1][(i+1)*n+j]);
        jj+=(i128)m*min64(dt,tfar);
      }
      /* Upward angular coefficient at scale 2^16, including box motion. */
      i64 coef=max64(abs64((A>>32)-(te>>(T-16))*q*q),abs64((A>>32)-(t>>(T-16))*q*q))+q*q+2+q*((max64(rx,ry)>>32)+1);
      J+=jj; W+=jj*coef;
      yt=ye;
      t = te; qt = qe; xt = xe;
    }
    if (te >= TON) break;
    if (X.next <= Y.next) { if (i + X.s < 0 || i + X.s >= n) X.next = BIG; else { i += X.s; cross(&X); } }
    else { if (j + Y.s < 0 || j + Y.s >= n) Y.next = BIG; else { j += Y.s; cross(&Y); } }
  }
  e->I = I; e->K = K; e->P = P; e->J = J; e->W = shup(W,28);
}
static void edge(i64 xa, i64 ya, i64 dx, i64 dy, i64 rx, i64 ry, i64 stx, i64 sty, i64 rhx, i64 rhy, i64 A, i64 gx, i64 gy, i64 mv, i64 ux, i64 uy, Edge *e) {
  if(!ux || !uy || (first_tilt && (min64(abs64(dx),abs64(dy)) < ONE/8 || min64(abs64(dx),abs64(dy)) < 2*max64(rx,ry)))){sharp(xa,ya,dx,dy,rx,ry,stx,sty,rhx,rhy,A,e);return;}
  i64 i = xa >> F, j = ya >> F, t = 0, qt = 0, xt = xa; i128 I = 0, K = 0, P = 0;
  const int sx=dx>0?1:-1, sy=dy>0?1:-1;
  i64 xm=xa&(ONE-1),ym=ya&(ONE-1);
  i64 tx=to64(((i128)(sx>0?ONE-xm:xm)*stx)>>F);
  i64 ty=to64(((i128)(sy>0?ONE-ym:ym)*sty)>>F);
  for (;;) {
    i64 te = min64(TON, min64(tx, ty));
    if (te > t) {
      i64 c = i * n + j, a = cells[c].a, dt = te - t, qe = to64(((i128)te * te) >> (T + 1)), xe = xa + to64(((i128)dx * te) >> T);
      i64 rel = ((xt + xe) >> 1), pm = cells[c].p + to64(((i128)a * rel) >> (F - E));
      I += (i128)a * dt; K += (i128)a * (qe - qt); P += (i128)pm * dt;
      t = te; qt = qe; xt = xe;
    }
    if (te >= TON) break;
    if (tx <= ty) { if (i + sx < 0 || i + sx >= n) tx = BIG; else { i += sx; tx+=stx; } }
    else { if (j + sy < 0 || j + sy >= n) ty = BIG; else { j += sy; ty+=sty; } }
  }
  e->I = I; e->K = K; e->P = P; e->J = 0; e->W = 0;
  crossings(xa,ya,dx,dy,rx,ry,stx,A,&e->J,&e->W,gx,-dy,mv,abs64(dx)>=abs64(dy),ux);
  crossings(ya,xa,dy,dx,ry,rx,sty,A,&e->J,&e->W,gy,dx,mv,abs64(dx)<abs64(dy),uy);
}

/* ---------------------------------------------------------------------------------------------------------------- one box */
typedef struct { i64 X0, X1, Y0, Y1, U0, U1; } Box;
typedef struct { i64 x, y, hx, hy, ht, rx, ry; Ang a, a0, a1; i128 F0, G[3], V[3]; } Ctx; /* F0 area (ticks), G gradient, sum of half-widths times V bounds the residual */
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
  i64 ss = to64(((i128)S * S) >> F), sc = to64(((i128)S * C) >> F), cc = to64(((i128)C * C) >> F), full = (i64)(q*q) << F;
  Edge e[4];
  i64 us=(S>mv && S-mv>=ONE/16)?to64(((i128)ONE<<T)/(S-mv)):0;
  i64 uc=to64(((i128)ONE<<T)/(C-mv));

  edge(x, y + C, S, -C, k->rx, k->ry, stS, stC, rxS, ryC, ss, 0, -S, mv, us, uc, &e[0]);
  edge(x + S, y, C, S, k->rx, k->ry, stC, stS, rxC, ryS, sc, C, 0, mv, uc, us, &e[1]);
  edge(x + S + C, y + S, -S, C, k->rx, k->ry, stS, stC, rxS, ryC, cc, C-S, C, mv, us, uc, &e[2]);
  edge(x + C, y + S + C, -C, -S, k->rx, k->ry, stC, stS, rxC, ryS, full-sc, -S, C-S, mv, uc, us, &e[3]);
  /* area value: sum over the edges of dy * int G dt */
  i64 dy[4] = {-C, S, C, -S}; i128 f = 0; for (int i = 0; i < 4; i++) f += ((e[i].P >> (T - 12)) * dy[i]) >> (F + 12); k->F0 = f; /* e.P has E + T fraction bits */
  i64 I[4], Kk[4], J[4], Ia = 0; for (int i = 0; i < 4; i++) { I[i] = to64(e[i].I >> (T - 20)); Kk[i] = to64(e[i].K >> (T - 20)); J[i] = to64(shup(e[i].J, T - 20)) + 1; Ia += abs64(I[i]) + 1; }
  k->G[0] = ((i128)C * (I[2] - I[0]) + (i128)S * (I[1] - I[3])) >> (F + 20 - E);
  k->G[1] = ((i128)S * (I[2] - I[0]) + (i128)C * (I[3] - I[1])) >> (F + 20 - E);
  i128 gt = (i128)ss * I[0] + (i128)sc * I[1] + (i128)cc * I[2] + (i128)(full - sc) * I[3]; i128 kk = ((i128)Kk[0] + Kk[1] + Kk[2] + Kk[3]) * (q*q);
  k->G[2] = (gt >> (F + 20 - E)) - (kk >> (20 - E));
  i64 Cu = C + mv, Su = S + mv, q1 = J[0] + J[2], q2 = J[1] + J[3];
  /* The angular variation of the reference integrals cancels
     in opposing pairs. The factor one half averages over motion. */
  i64 ib=(abs64(I[2]-I[0])+abs64(I[1]-I[3])+5)/2;
  i128 mov=(i128)(mv-8)*ib;
  k->V[0] = shup((i128)Cu * q1 + (i128)Su * q2 + mov + (i128)3*Ia, F + 20 - E) + 1;
  k->V[1] = shup((i128)Su * q1 + (i128)Cu * q2 + mov + (i128)3*Ia, F + 20 - E) + 1;
  k->V[2] = shup(e[0].W+e[1].W+e[2].W+e[3].W,T-E-12)+shup(mov*q+(i128)101*Ia,F+20-E)+4;
  return 1;
}
static inline i128 hterm(i64 h, i128 G, int bits) { return shup(G * h, bits); } /* h * G rounded up, G >= 0 */

/* ---------------------------------------------------------------------------------------------------------------- bound for small tilt
 * Consecutive lines are coupled: with w as in CORE-PROOF.md 5.4 the upper end on line a is at least Hi(w), the lower end on line b at most Lo(w).
 * Returns a lower bound (ticks) for mass_a(Hi(w)) - mass_b(Lo(w)) over w in [w0,w1]. */
typedef struct { i64 Y0, Y1, u0, u1, t1sq, S0, C1, SC0, C0, S1; } Pair; /* S0, C1, SC0: lower bounds; C0, S1: upper bounds */
static inline i64 Hi(const Pair *p, i64 w) { /* w >= BIG stands for every larger value: the limit is used */
  if (w >= BIG) return p->Y0 + p->C1;
  i64 a = max64(w + 6 * p->u0, p->Y0 + p->S0), o = w - (p->Y0 + p->SC0 - 6 * p->u1), b = p->Y0 + p->SC0;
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
  i64 wT = p->Y0 + p->SC0 - 6 * p->u1, ws = wT + to64((((i128)6 * (p->u1 - p->u0)) << 60) / (((i64)1 << 60) + p->t1sq)), m = INT64_MAX;
  /* The descending branch of Hi is floored at Y0+C1, which can
   * delay the switch by a few length units at almost zero tilt. */
  ws = max64(ws, p->Y0 + p->C1 - 6 * p->u0);
  if (p->Y1 >= wT) return FAIL;
#define TRY(W) { i64 w_ = (W); if (w_ >= w0 && w_ <= w1) { i64 v_ = (la < 0 ? 0 : philo(la, Hi(p, w_))) - (lb < 0 ? 0 : phihi(lb, Lo(p, w_))); if (v_ < m) m = v_; } }
  TRY(w0); TRY(w1); TRY(p->Y1); TRY(wT); TRY(ws); TRY(ws + 1); TRY(p->Y0 + p->S0 - 6 * p->u0); TRY(p->Y1 + p->C0);
  i64 lo = max64(w0, p->Y1), hi = min64(w1, ws + 1);
  if (lo < hi) {
    if (lb >= 0) for (i64 k = lo >> F; (k << F) <= hi; k++) TRY(k << F);
    if (la >= 0) for (i64 k = (lo + 6 * p->u0) >> F; (k << F) - 6 * p->u0 <= hi; k++) TRY((k << F) - 6 * p->u0);
  }
#undef TRY
  return m == INT64_MAX ? FAIL : m; /* INT64_MAX: empty range, cannot happen */
}
static inline i64 wlow(i64 d, const Ctx *k) { return d >= 0 ? mulcot(d, &k->a1) - 1 : k->a0.U == 0 ? -BIG : max64(-BIG, mulcot(d, &k->a0) - 1); }      /* <= d cot over the box */
static inline i64 whigh(i64 d, const Ctx *k) { return d <= 0 ? mulcot(d, &k->a1) + 2 : k->a0.U == 0 ? BIG : min64(BIG, mulcot(d, &k->a0) + 2); } /* >= d cot over the box */
static i64 lines_small(const Box *b, const Ctx *k) {
  Pair p; i64 t1 = to64(cdiv((i128)(k->a1.U << 13) << 60, k->a1.Nn - 1)); p.t1sq = to64(shup((i128)t1 * t1, 60)); p.u0 = b->U0; p.u1 = b->U1;
  p.S0 = k->a0.S - 2; p.C0 = k->a0.C + 2; p.S1 = k->a1.S + 2; p.C1 = k->a1.C - 2; p.SC0 = k->a0.S + k->a0.C - 5;
  i64 r = 0, m, wide = k->a1.S + k->a1.C + 8; if (k->a1.S > k->a1.C) wide = (i64)34 << F;
  const i64 B = (i64)q << F;
  /* lines x = 24 J: + mass of line J+1 at its upper end, - mass of line J at its lower end; w = y + C - (24J - x) cot */
  p.Y0 = b->Y0; p.Y1 = b->Y1; i64 ja = b->X0 / B, jb = (b->X1 + wide) / B;
  for (i64 j = ja; j <= jb; j++) {
    i64 lo = wlow(b->X0 - j * B, k), hi = whigh(b->X1 - j * B, k), w0 = lo <= -BIG ? -BIG : clamp(b->Y0 + p.C1 + lo), w1 = hi >= BIG ? BIG : clamp(b->Y1 + p.C0 + hi);
    m = pairmin(j + 1 <= jb && j + 1 < N ? (int)j + 1 : -1, j > ja && j < N ? (int)j : -1, w0, w1, &p); if (m == FAIL) return FAIL; r += m;
  }
  /* lines y = 24 J: + mass of line J at its right end, - mass of line J+1 at its left end; w = x + S - 24u + (24J - y) cot */
  p.Y0 = b->X0; p.Y1 = b->X1; ja = b->Y0 / B; jb = (b->Y1 + wide) / B;
  for (i64 j = ja; j <= jb; j++) {
    i64 lo = wlow(j * B - b->Y1, k), hi = whigh(j * B - b->Y0, k), w0 = lo <= -BIG ? -BIG : clamp(b->X0 + k->a0.S - 2 - 6 * b->U0 + lo), w1 = hi >= BIG ? BIG : clamp(b->X1 + k->a1.S + 2 - 6 * b->U1 + hi);
    m = pairmin(j > ja && j < N ? (int)j : -1, j + 1 <= jb && j + 1 < N ? (int)j + 1 : -1, w0, w1, &p); if (m == FAIL) return FAIL; r += m;
  }
  return r;
}

/* ---------------------------------------------------------------------------------------------------------------- first-order bound
 * An end point z of the part of a line inside Q: value z at the centre, gradient (g1 along the axis across the line, 1 along the line, gt per radian), remainder. */
typedef struct { i64 z, g1, gt, rem; } End;
typedef struct { int I, vert, opt, nu, nv; End u[2], v[2]; } Lin;
/* A lower bound on sg*mass(z(p)) only needs a lower endpoint
   estimate for sg=+1 and an upper endpoint estimate for sg=-1.
   The radius test applies to the affine endpoint shifted by -sg*rem. */
static inline int addend(const Lin *l, int sg, const End *e, const Ctx *k, i128 *val, i128 *G, i128 *err, i128 *w) {
  i64 h1 = l->vert ? k->hx : k->hy, h2 = l->vert ? k->hy : k->hx, z = e->z, m = z >> F; if (m < -PAD + 4 || m > n + PAD - 5) return 0;
  i64 D = LT(l->I, m); *val += sg > 0 ? philo(l->I, z) : -(i128)phihi(l->I, z);
  G[l->vert ? 0 : 1] += sg * (((i128)D * e->g1) >> (CO - E)); G[l->vert ? 1 : 0] += (i128)sg * D * TICK; G[2] += sg * (((i128)D * e->gt) >> (GT - E));
  i64 r1 = to64(shup((i128)abs64(e->g1) * h1, CO)), rt = to64(shup((i128)abs64(e->gt) * k->ht, GT + R - F)), r = r1 + h2 + rt + e->rem; if (r > 4 * ONE) return 0;
  i128 up = 0, dn = 0; i64 p = (m + 1) * ONE - z, c = m + 1; for (; p < r; p += ONE, c++) { i64 d = sg > 0 ? D - LT(l->I, c) : LT(l->I, c) - D; if (d > 0) up += (i128)d * min64(ONE, r - p); }
  p = z - m * ONE; c = m - 1; for (; p < r; p += ONE, c--) { i64 d = sg > 0 ? LT(l->I, c) - D : D - LT(l->I, c); if (d > 0) dn += (i128)d * min64(ONE, r - p); }
  i128 f = shup(up > dn ? up : dn, F - E), rm = shup((i128)D * e->rem, F - E) + 1; *err += f + rm;
  /* Split scores only. */
  w[l->vert?0:1]+=rm/2;
  w[2]+=rm;
  if (f > 0) { int a = l->vert ? 0 : 1; i64 rr = (r >> 20) + 1; w[a] += f * (r1 >> 20) / rr; w[1 - a] += f * (h2 >> 20) / rr; w[2] += f * (rt >> 20) / rr; }
  return 1;
}
static i128 first_order(const Ctx *k, i64 *wout) {
  if (k->a0.U < ((i64)1 << (M - 20))) return FAIL;
  const Ang *a = &k->a; const i64 B = (i64)q << F, C = a->C, S = a->S, U = a->U;
  i64 sig = to64((((i128)k->a0.U << (62 + 1 + 10)) / k->a0.W)) - 1; /* sin(smallest tilt), 2^-60, rounded down */
  i64 A = to64(cdiv((i128)k->ht << (60 - R + 30), sig)); if (A > ((i64)2 << 30)) return FAIL;   /* ht / sin, 2^-30 */
  i64 cot = to64(((i128)a->Nn << CO) / (U << 13)), tan = to64(((i128)(U << 13) << CO) / a->Nn), th = k->ht;
  i64 th2 = to64(shup((i128)th * th, 2 * R - F)) + 1, grad = (th >> (R - F + 23)) + 128; /* th^2 (2^-F); allowance for the rounding of the gradients */
  Lin L[4]; int nl = 0;
  for (int vert = 1; vert >= 0; vert--) {
    i64 o = vert ? k->x : k->y, base = vert ? k->y : k->x, h = vert ? k->hx : k->hy, e = h + to64(shup((i128)th * q, R - F)) + 8;
    i64 qh = sat(cdiv((i128)h << 60, sig)); if (qh > 64 * ONE) return FAIL; /* h / sin */
    i64 mix = to64(shup((i128)A * qh, 30)) + 1, mixt = to64(shup((i128)th * h, R - 1)) + 4;    /* ht h / sin^2 ; 2 ht h */
    for (i64 j = fdiv(o - h, B) + 1; j * B <= o + S + C + e; j++) {
      if (j < 1 || j >= N) continue;
      if (nl == 4) return FAIL;
      Lin *l = &L[nl++]; i64 d = j * B - o; l->I = (int)j; l->vert = vert; l->opt = d <= h || d >= S + C - e; l->nu = l->nv = 0; End *z;
#define COTREM(DD, EX) (12 * th2 + (EX) + to64(shup((i128)shup((i128)A * A, 30) * sat(cdiv((i128)(DD) << 60, sig)), 30)) + mix + grad)
#define TANREM(NUM, DD) (to64(shup((i128)th2 * ((to64(NUM) << 20) + to64(shup((DD), F - 22))), 21) + mixt + grad))
      i64 dcot = mulcot(d, a), dcc = mulcot(d - B, a) + to64(((i128)C * U) >> M); /* d cot ; (d - C) cot = (d - 24) cot + C u */
      if (abs64(dcot) > 64 * ONE && d <= S + e) return FAIL;
      if (abs64(dcc) > 64 * ONE && d >= C - e) return FAIL;
      if (d <= S + e && abs64(d) + h > 64 * ONE) return FAIL;
      i64 Dneg=max64(0,-d), Dp=max64(0,d-B), Dt=max64(0,d-k->a0.S+2);
      if (vert) {
        if (d <= S + e) { z = &l->v[l->nv++]; z->z = base + C - dcot; z->g1 = cot; z->gt = ((d - S) >> (F - GT)) + to64(((i128)dcot * cot) >> (F + CO - GT)); z->rem = COTREM(Dneg, 0); }
        if (d >= S - e) { z = &l->v[l->nv++]; i64 dt = multan(d - S, a); z->z = base + dt; z->g1 = -tan; z->gt = ((d - 2 * S) >> (F - GT)) + to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(0,max64(0,Dt-12*ONE)); }
        if (d <= C + e) { z = &l->u[l->nu++]; i64 dt = multan(d, a); z->z = base + C + dt; z->g1 = -tan; z->gt = ((d - S) >> (F - GT)) + to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(24,Dneg); }
        if (d >= C - e) { z = &l->u[l->nu++]; z->z = base + S + C - dcc; z->g1 = cot; z->gt = ((d - C - S) >> (F - GT)) + to64(((i128)dcc * cot) >> (F + CO - GT)); z->rem = COTREM(Dp, 0); }
      } else {
        if (d <= C + e) { z = &l->v[l->nv++]; i64 dt = multan(C - d, a); z->z = base + dt; z->g1 = tan; z->gt = ((C - d) >> (F - GT)) + to64(((i128)(dt - S) * tan) >> (F + CO - GT)); z->rem = TANREM(0,Dneg); }
        if (d >= C - e) { z = &l->v[l->nv++]; z->z = base + dcc; z->g1 = -cot; z->gt = ((2 * C - d) >> (F - GT)) - to64(((i128)dcc * cot) >> (F + CO - GT)); z->rem = COTREM(Dp, 0); }
        if (d <= S + e) { z = &l->u[l->nu++]; z->z = base + S + dcot; z->g1 = -cot; z->gt = ((C - d) >> (F - GT)) - to64(((i128)dcot * cot) >> (F + CO - GT)); z->rem = COTREM(Dneg, 0); }
        if (d >= S - e) { z = &l->u[l->nu++]; i64 dt = multan(d - S, a); z->z = base + S + C - dt; z->g1 = tan; z->gt = ((C - d + S) >> (F - GT)) - to64(((i128)dt * tan) >> (F + CO - GT)); z->rem = TANREM(0,Dt); }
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
/* Lower bound in ticks for mass minus one. */
static i64 bound(const Box *b, i64 *w, int *kind) {
  Ctx k; *kind = 0; if (!prepare(b, &k)) return FAIL;
  i128 z = first_order(&k, w); 
  if(z>0){ *kind=1;return sat(z); }
  i128 o=FAIL;
  if (k.a0.U < (3LL<<(M-6)) || z==FAIL){
    i64 ls=lines_small(b,&k);
    if (ls!=FAIL)o=k.F0-SLACK+ls-hterm(k.hx,abs128(k.G[0])+1+k.V[0],F)-hterm(k.hy,abs128(k.G[1])+1+k.V[1],F)-hterm(k.ht,abs128(k.G[2])+1+k.V[2],R);
    if(o>0)return sat(o);
  }
  if (z > o) { *kind = 1; o = z; }
  else {
    /* Branching only. Split the dimension with the highest weighted area sensitivity.
       This preserves both children and avoids six trial evaluations. */
    *kind=1;
    i64 h[3]={k.hx,k.hy,((k.ht*q)>>(R-F))};
    for(int e=0;e<3;e++){
      i128 p=abs128(k.G[e])+k.V[e];
      if(e==2)p/=q;
      w[e]=sat(shup((p+((i128)1<<43))*h[e],F));
    }
  }
  return sat(o);
}

/* ---------------------------------------------------------------------------------------------------------------- branch and bound */
static int outside(const Box *b) { Ang a = angle(b->U0); i64 w = (a.S + a.C - 5) / 2, h = (i64)(q/2) * KK * ONE; return b->X0 + w > h || b->Y0 + w > h; } /* centre beyond the quarter */
static void halve(const Box *b, int d, Box *u, Box *v) {
  *u = *v = *b; if (d == 0) u->X1 = v->X0 = (b->X0 + b->X1) >> 1; else if (d == 1) u->Y1 = v->Y0 = (b->Y0 + b->Y1) >> 1; else u->U1 = v->U0 = (b->U0 + b->U1) >> 1;
}
typedef struct { i64 boxes, leaves, special, open, low; Box bad; i64 badv; } Stat;
static void search(Box b0, Stat *s) {
  int cap = 256, sp = 0; Box *st = malloc(cap * sizeof(Box)); st[sp++] = b0;
  while (sp) {
    Box b = st[--sp]; if (outside(&b)) { s->special++; continue; }
    i64 w[3] = {0, 0, 0}; int kind; i64 lb = bound(&b, w, &kind); s->boxes++; if (lb > 0) { s->leaves++; if (lb < s->low) s->low = lb; continue; }
    i64 h[3] = {b.X1 - b.X0, b.Y1 - b.Y0, (2*q) * ((b.U1 - b.U0) >> 2)}, hm = max64(h[0], max64(h[1], h[2])); int d = -1; Box u, v;
    if (hm < ((i64)1 << 14) || (budget && s->boxes >= budget)) { s->open++; s->bad = b; s->badv = lb; break; }
    int okd[3]; for (int e = 0; e < 3; e++) okd[e] = h[e] >= (hm >> 11);
    if(!first_tilt && h[0]==ONE && h[1]==ONE && h[2]>=ONE/2) d=2;
    else if (kind) { for (int e = 0; e < 3; e++) if (okd[e] && (d < 0 || w[e] > w[d])) d = e; }
    else { i128 bs = 0; for (int e = 0; e < 3; e++) if (okd[e]) { halve(&b, e, &u, &v); i64 ww[3]; int kk; i64 p = bound(&u, ww, &kk), r = bound(&v, ww, &kk); s->boxes += 2; i128 sc = (i128)min64(p, 1) + min64(r, 1); if (d < 0 || sc > bs) { bs = sc; d = e; } } }
    halve(&b, d, &u, &v); if (sp + 2 >= cap) { cap *= 2; st = realloc(st, cap * sizeof(Box)); } st[sp++] = u; st[sp++] = v;
  }
  free(st);
}

/* ---------------------------------------------------------------------------------------------------------------- density tables */
static i64 *QA, *QL; static int mq;
static int SH; /* the scale in the file is 2^(32-SH); the entries are brought to the scale 2^32 exactly */
static i64 rd(FILE *f) { long long z; if (fscanf(f, "%lld", &z) != 1 || z < 0 || z > ((long long)1 << (36 - SH))) die("entry missing, negative or too large"); return (i64)z << SH; }
static i64 cellA(int i, int j) { int u = i < mq ? i : n - 1 - i, v = j < mq ? j : n - 1 - j; return QA[(i64)u * mq + v]; }
static i64 lineA(int I, int k) { int J = I <= N / 2 ? I : N - I, v = k < mq ? k : n - 1 - k; return QL[(i64)J * mq + v]; }
static void frac(i128 a, i128 b) { i128 w = a / b; a -= w * b; printf("%lld.", (long long)w); for (int i = 0; i < 15; i++) { a *= 10; printf("%d", (int)(a / b)); a %= b; } }
static int mass_report(i128 G, i128 U) { if (G <= 0) die("total mass is not below K^2"); int c = (int)((G - 1) / U); printf("K^2 - total mass = %lld / %lld = ", (long long)G, (long long)U); frac(G, U); printf("..., so c = %d\n", c); return c; }
static int load_finite(FILE *f) {
  n = N * q; if (n % 2) die("odd number of cells"); mq = n / 2; QA = malloc((size_t)mq * mq * 8); QL = calloc((size_t)(N / 2 + 1) * mq, 8); i128 m = 0;
  for (i64 k = 0; k < (i64)mq * mq; k++) { QA[k] = rd(f); m += (i128)4 * QA[k]; } for (int i = 0; i < mq; i++) for (int j = 0; j < i; j++) if (QA[(i64)i * mq + j] != QA[(i64)j * mq + i]) die("diagonal symmetry");
  for (int I = 1; I <= N / 2; I++) for (int v = 0; v < mq; v++) { QL[(i64)I * mq + v] = rd(f); m += (i128)(2 * I == N ? 1 : 2) * 2 * 2 * q * QL[(i64)I * mq + v]; }
  i128 U = (i128)SC * q * q; return mass_report((i128)N * N * U - m, U);
}
static void tables(void) {
  i64 m = (i64)n * n; g = malloc(m * 8); Pc = calloc((i64)n * (n + 1), 8); Tl = calloc(to64(N + 1) * (n + 2 * PAD), 8); Ph = calloc(to64(N + 1) * (n + 1), 8);
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) g[(i64)i * n + j] = cellA(i, j) - SC;
  for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) Pc[(i64)j * (n + 1) + i + 1] = Pc[(i64)j * (n + 1) + i] + g[(i64)i * n + j];
  cells=malloc((size_t)n*n*sizeof(Cell));
  for(int i=0;i<n;i++)for(int j=0;j<n;j++){
    i64 rho=g[i*n+j];cells[i*n+j]=(Cell){rho,(Pc[j*(n+1)+i]-rho*i)*TICK};
  }
  jump_init();
  free(Pc); Pc=NULL;
  for (int I = 1; I < N; I++) for (int k = 0; k < n; k++) { LT(I, k) = q * lineA(I, k); PH(I, k + 1) = PH(I, k) + LT(I, k) * TICK; }
}
static i64 isqrt2(void) { /* smallest U with (U/2^M + 1)^2 >= 2, i.e. U/2^M >= sqrt(2) - 1 = tan(45/2 degrees) */
  i64 lo = 0, hi = (i64)1 << M; while (lo < hi) { i64 mid = (lo + hi) / 2; i128 z = (i128)mid + ((i64)1 << M); if (z * z >= (i128)2 << (2 * M)) hi = mid; else lo = mid + 1; } return lo; }
#ifndef NO_MAIN
#ifdef Q24_GUIDED
#include "guidance.h"
#endif
static i64 decimal_arg(const char *s, i64 maximum) {
  if (!s || !*s) die("empty numeric argument");
  i64 r = 0;
  while (*s) {
    if (*s < '0' || *s > '9') die("non-numeric argument");
    r = r*10 + (*s++ - '0'); if (r > maximum) die("argument out of range");
  }
  return r;
}
int main(int argc, char **argv) {
  if (argc != 2 && argc != 4) die("usage: ./verify table [first_column last_column]");
  if (getenv("Q24_BUDGET")) budget=decimal_arg(getenv("Q24_BUDGET"),1000000000);
  char tag[16]; long long sc; int qq, a; FILE *f = argc > 1 ? fopen(argv[1], "r") : NULL; if (!f || fscanf(f, "%15s %d %d %lld", tag, &a, &qq, &sc) != 4 || qq != q) die("cannot read the certificate"); while (SH < 16 && sc != (long long)1 << (32 - SH)) SH++; if (sc != (long long)1 << (32 - SH)) die("scale"); SC = (i64)1 << 32;
  if (strcmp(tag, "FINITE") || (a != 28 && a != 29)) die("only FINITE with K=28 or K=29, grid 24");
  N = KK = a;
  int c = load_finite(f); NJ = (N + 1) / 2;
  if(c != 9) die("insufficient deficit");
  char credit[32];
  if (fscanf(f," %31[^\r\n]",credit) != 1 || strcmp(credit,"# GPT-6.3 Astra")) die("incorrect table credit");
  char tail; if (fscanf(f," %c",&tail) == 1 || ferror(f)) die("extra data or input error");
  fclose(f); tables(); UMAX = isqrt2();
  int c0 = argc > 3 ? (int)decimal_arg(argv[2],NJ-1) : 0, c1 = argc > 3 ? (int)decimal_arg(argv[3],NJ-1) : NJ-1;
  if (c1 < c0) die("inverted column range");
  time_t t0 = time(NULL); i64 tb = 0, tl = 0, ts = 0, open = 0, low = INT64_MAX; const int NU = 27;
#ifdef Q24_GUIDED
  if (argc != 2) die("guided run needs every column");
  begin_guide();
#endif
  for (int i = c0; i <= c1; i++) {
#ifdef Q24_GUIDED
    read_trees(NJ*q*q*NU);
#endif
#pragma omp parallel for schedule(dynamic, 8) reduction(+ : tb, tl, ts, open) reduction(min : low)
    for (int k = 0; k < NJ * q*q * NU; k++) { /* start boxes: one cell by one cell by 1/64 in u */
      int j = k / (q*q * NU), r = k % (q*q * NU), cx = r / (q * NU), cy = r / NU % q, cu = r % NU;
      Box b = {to64(q * i + cx) << F, to64(q * i + cx + 1) << F, to64(q * j + cy) << F, to64(q * j + cy + 1) << F, (i64)cu << (M - 6), min64(UMAX, to64(cu + 1) << (M - 6))};
      first_tilt = (cu==0);
      Stat s = {0, 0, 0, 0, INT64_MAX, {0, 0, 0, 0, 0, 0}, 0};
#ifdef Q24_GUIDED
      guided_search(b, &s, k);
#else
      search(b, &s);
#endif
      tb += s.boxes; tl += s.leaves; ts += s.special; open += s.open; low = min64(low, s.low);
      if (s.open) {
#pragma omp critical
        { printf("failed %d %d %d %d %d %lld %lld %lld %lld %lld %lld %lld %lld\n",
                  i,j,cx,cy,cu,(long long)s.bad.X0,(long long)s.bad.Y0,(long long)s.bad.U0,
                  (long long)s.bad.X1,(long long)s.bad.Y1,(long long)s.bad.U1,(long long)s.badv,(long long)s.boxes);
          fflush(stdout); }
      }
    }
    printf("start column %2d done: bounds %lld, accepted boxes %lld, special %lld, open %lld, %ld s\n", i, (long long)tb, (long long)tl, (long long)ts, (long long)open, (long)(time(NULL) - t0)); fflush(stdout);
  }
#ifdef Q24_GUIDED
  finish_guide();
#endif
  if (open) die("open boxes");
  printf("smallest accepted bound: %lld ticks of 1/(576*2^44)\n", (long long)low);
  if (c0 > 0 || c1 < NJ - 1) { printf("PARTIAL RUN: columns %d to %d accepted, no claim\n", c0, c1); return 0; }
  printf("PROVED: s(%d^2-%d) = s(%d) = %d\n", KK, c, KK * KK - c, KK);
  return 0;
}
#endif
