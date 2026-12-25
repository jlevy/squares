// ck.cc : marks + vacancies + chord branching for n = N - NV unit squares in a square of side U/10^6 (here 43 = 45 - 2).
// Derived from J. de Winter's check.cc (jlevy/squares, s31_chords_dec20, MIT licence, PROOF.md there), by the Opus 5.6 seat of team 2.
// Changes: any mark list, side and chord number CH (CH closed chords of length >= CL do not fit in the open line of length U when
// CH*CL >= U); the starting polygons are computed HERE per class (own mark, nearest mark, foreign marks: function start()) instead of
// being read from a table; the same three static rules may be applied again to polygons that have shrunk; classes come from the
// symmetries of the marks; a witness mode (a real packing must never lose its true centres) is a control.
// All decisions are integer; floating point only chooses lines and splits.
#include <algorithm>
#include <array>
#include <sys/resource.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <stdexcept>
#include <memory>
#include <set>
#include <utility>
#if defined(__AVX512F__) && defined(__AVX512DQ__) && !defined(SCALAR)
#include <immintrin.h>
#define FAST 1
#endif
using namespace std;
using ll=long long; using bits=uint64_t; using wide=__int128;
#ifndef SIDE
#define SIDE 6950000
#endif
#ifndef NM
#define NM 45
#endif
#ifndef NVAC
#define NVAC 2
#endif
#ifndef CHORDS
#define CHORDS 7
#endif
constexpr int U=SIDE,D=1000000,N=NM,NV=NVAC,CH=CHORDS;
#ifndef CLEN
#define CLEN ((U+CH-1)/CH<D?(U+CH-1)/CH:D)      // least chord length that counts, in 1e-6: CH*CL >= U
#endif
constexpr int CL=CLEN; static_assert(ll(CH)*CL>=U && CL<=D);
#ifndef BINS
#define BINS 64
#endif
constexpr int B=BINS,R=4*B; static_assert(B>=8 && B<=128 && B%2==0);
constexpr ll INF=1LL<<56;
#define each(j,b) for(bits loop_##j=(b),j;loop_##j&&((j=__builtin_ctzll(loop_##j)),true);loop_##j&=loop_##j-1)
constexpr bits bit(int i){return bits(1)<<i;}
using kbits=unsigned __int128;                                  // sets of angle bins
constexpr kbits kbit(int i){return kbits(1)<<i;}
inline int kfirst(kbits b){return uint64_t(b)?__builtin_ctzll(uint64_t(b)):64+__builtin_ctzll(uint64_t(b>>64));}
inline int kcount(kbits b){return __builtin_popcountll(uint64_t(b))+__builtin_popcountll(uint64_t(b>>64));}
#define eachk(j,b) for(kbits loop_##j=(b);loop_##j;loop_##j&=loop_##j-1)if(const int j=kfirst(loop_##j);true)
constexpr bits ALL=(N==64)?~bits(0):bit(N)-1;
struct Pt{int x,y; bool operator<(Pt b)const{return x==b.x?y<b.y:x<b.x;} bool operator==(Pt b)const{return x==b.x&&y==b.y;}};
ll det(Pt a,Pt b){return ll(a.x)*b.y-ll(a.y)*b.x;}
Pt operator-(Pt a,Pt b){return {a.x-b.x,a.y-b.y};}
ll dot(Pt a,Pt b){return ll(a.x)*b.x+ll(a.y)*b.y;}
using Poly=vector<Pt>;
struct HP{Pt a;ll c;};
struct Box{int x0,x1,y0,y1;};
void need(bool b,const char*s){if(!b)throw runtime_error(s);}
Box bbox(const Poly&p){
 int l=U+1,r=-1,b=U+1,t=-1;
 for(Pt v:p){l=min(l,v.x);r=max(r,v.x);b=min(b,v.y);t=max(t,v.y);}
 return {l,r,b,t};
}
void hull(Poly& p,Poly& q){
 sort(q.begin(),q.end());q.erase(unique(q.begin(),q.end()),q.end());
 if(q.size()<3){p.assign(q.begin(),q.end());return;}
 p.clear();
 auto put=[&](Pt x,int at){int n=p.size();while(n>at&&det(p[n-1]-p[n-2],x-p[n-1])<=0)--n;
 p.resize(n);p.push_back(x);};
 for(Pt v:q)put(v,1);
 int s=p.size();
 for(int j=int(q.size())-2;j>=0;j--)put(q[j],s);
 p.pop_back();
}
Poly tmp;
void crossing(Pt a,Pt b,ll u,ll v){          // outward enclosure of a + u/v (b-a)
 auto part=[&](int x,int y){
  wide num=wide(y-x)*u; int off=int(num/v); ll rem=ll(num%v);
  return pair<int,int>{x+off-(rem<0),x+off+(rem>0)};
 };
 auto [x,X]=part(a.x,b.x);auto [y,Y]=part(a.y,b.y);
 tmp.push_back({x,y});if(x<X)tmp.push_back({X,y});
 if(y<Y){tmp.push_back({x,Y});if(x<X)tmp.push_back({X,Y});}
}
bool crop(Poly&p,int a,int val) {            // a: 0 x<=val, 1 x>=val, 2 y<=val, 3 y>=val
 auto f=[&](Pt x){int c=(a&2)?x.y:x.x; return (a&1)?val-c:c-val;};
 if(p.empty()||none_of(p.begin(),p.end(),[&](Pt x){return f(x)>0;}))return false;
 tmp.clear();Pt z=p.back();int v=f(z);
 for(Pt q:p){
  int w=f(q);if(w<=0)tmp.push_back(q);
  if(w>0&&v<0)crossing(q,z,w,w-v);
  if(w<0&&v>0)crossing(z,q,v,v-w);
  v=w;z=q;
 }
 hull(p,tmp);return true;
}
Pt norm[R],mark[N];alignas(64) ll nx[R],ny[R];int h[B],radiusMin[B];
ll lam[B][R],mid[B][2],len[R];
bits nearBy[N];
struct Frame{Pt v;int den;};
Frame frame(int k,int g){return {{g*g-k*k,2*k*g},g*g+k*k};}
#ifndef QQ
#define QQ 1024
#endif
constexpr int Q=QQ; constexpr ll Q2=ll(Q)*Q; int sg[B+1];       // bin k = tangents of the half angle in [sg[k]/Q, sg[k+1]/Q]; Q <= 1024
static_assert(Q>=B && Q<=1024);
void geom(){
 if(const char*g=getenv("GRID")){ifstream f(g);for(int&x:sg)need(bool(f>>x),"grid file");int z;need(!(f>>z),"grid file too long");}
 else{need(Q%B==0,"uniform grid");for(int k=0;k<=B;k++)sg[k]=k*(Q/B);}
 need(sg[0]==0&&sg[B]==Q,"grid ends");for(int k=0;k<B;k++)need(sg[k]<sg[k+1],"grid order");
 for(int i=0;i<B;i++){
  auto [z,d]=frame(sg[i],Q);
  for(int j=i;j<R;j+=B){norm[j]=z;nx[j]=z.x;ny[j]=z.y;len[j]=d;z={-z.y,z.x};}
 }
 for(int k=0;k<B;k++){
  auto m=frame(sg[k]+sg[k+1],2*Q); auto l=frame(sg[k],Q),r=frame(sg[k+1],Q);
  // half-width on which the chord is >= CL: w/2 - (CL/D) s c, with w = c+s, 2sc = w^2-1. It is concave in w, and decreasing for w >= 1 when
  // CL >= D/2 (derivative 1/2 - CL w/D < 0): take the end with the larger w, or w = sqrt 2 in the bin of pi/4.
  auto depth=[](Frame a){wide w=a.v.x+a.v.y,b=a.den; wide num=wide(D)*w*b-wide(CL)*(w*w-b*b); return int(num/(2*b*b));};
  h[k]=min(depth(l),depth(r));
  if(ll(Q+sg[k])*(Q+sg[k])<=2*Q2&&ll(Q+sg[k+1])*(Q+sg[k+1])>=2*Q2)h[k]=min(h[k],707106-(CL+1)/2);
  for(int d=0;d<R;d++){
   auto support=[&](Frame a){return ll(wide(D/2)*(abs(dot(a.v,norm[d]))+abs(det(a.v,norm[d])))/a.den);};
   lam[k][d]=min(support(l),support(r));
  }
  radiusMin[k]=int(lam[k][0]/Q2);
  for(int j=0;j<2;j++)mid[k][j]=ll(wide(dot(m.v,norm[k+j]))*(D/2)/m.den);
 }
 for(int k=0;k<B;k++){h[k]-=1;radiusMin[k]-=1;for(int d=0;d<R;d++)lam[k][d]-=len[d];for(int j=0;j<2;j++)mid[k][j]-=len[k+j];}
}
struct Tile{
 kbits live=0; array<Poly,B> p; Box bounds[B],total; int l[2],r[2];
 void refresh(){
  live=0;total={U+1,-1,U+1,-1};
  l[0]=l[1]=-U;r[0]=r[1]=2*U;
  for(int k=0;k<B;k++)if(!p[k].empty()){
   live|=kbit(k);auto q=bounds[k]=bbox(p[k]);
   total.x0=min(total.x0,q.x0);total.x1=max(total.x1,q.x1);
   total.y0=min(total.y0,q.y0);total.y1=max(total.y1,q.y1);
   l[0]=max(l[0],q.x1-h[k]);r[0]=min(r[0],q.x0+h[k]);
   l[1]=max(l[1],q.y1-h[k]);r[1]=min(r[1],q.y0+h[k]);
  }
 }
};
using State=array<Tile*,N>;
Tile initial[N];
ll sources=0,updates=0,pairsN=0,changes=0,shavings=0,bands=0,emptyN=0,nodes=0,failed=0,leaves=0,statics=0;
// Forbidden region is the OPEN intersection dot(a,p) < c. Vertices on the boundary survive.
struct Ban{
 alignas(64) ll ax[R+8],ay[R+8],ac[R+8];int n=0;ll lim[4];
 void put(Pt a,ll c){ax[n]=a.x;ay[n]=a.y;ac[n++]=c;}
 bool possible(Box t)const{
  return t.x0*Q2<lim[0]&&-t.x1*Q2<lim[2]&&t.y0*Q2<lim[1]&&-t.y1*Q2<lim[3];
 }
};
// first exit of the segment from a (inside) to b (outside): the least z/(w+z) over the planes with w = a_j.b - c_j > 0, z = c_j - a_j.a > 0, exactly.
#ifndef MG0
#define MG0 0
#endif
ll margin=MG0*Q2;                                   // scheduling only: cuts whose deepest vertex is less deep than margin/Q^2 are left out
bool removeOpen(const ll*ax,const ll*ay,const ll*ac,int n,const Poly&p,Poly &out,ll mg=0){
 ll deepest=0;
  int cnt=p.size();if(cnt>2048)throw runtime_error("polygon limit");
  bool bad[2048];int ng=0,last=0;
  for(int i=0;i<cnt;i++){
   bool b=true;auto v=p[i];
   if(ax[last]*v.x+ay[last]*v.y>=ac[last])b=false;
   else{
#ifdef FAST
    __m512i X=_mm512_set1_epi64(v.x),Y=_mm512_set1_epi64(v.y);
    __m512i far=_mm512_set1_epi64(-INF);
    for(int j=0;j<n;j+=8){
     __m512i s=_mm512_sub_epi64(_mm512_add_epi64(_mm512_mul_epi32(_mm512_load_si512(ax+j),X),_mm512_mul_epi32(_mm512_load_si512(ay+j),Y)),_mm512_load_si512(ac+j));
     __mmask8 k=j+8>n?(1u<<(n-j))-1:255; unsigned m=_mm512_mask_cmpge_epi64_mask(k,s,_mm512_setzero_si512());
     if(m){last=j+__builtin_ctz(m);b=false;break;}
     far=_mm512_mask_max_epi64(far,k,far,s);
    }
    if(b)deepest=min(deepest,(ll)_mm512_reduce_max_epi64(far));
#else
    ll far=-INF; for(int j=0;j<n;j++){ll s=ax[j]*v.x+ay[j]*v.y-ac[j]; if(s>=0){last=j;b=false;break;} far=max(far,s);}
    if(b)deepest=min(deepest,far);
#endif
   }
   bad[i]=b;ng+=b;
  }
  if(!ng)return false;
  if(ng==cnt){out.clear();return true;}
  if(deepest>-mg)return false;
  tmp.clear();
  for(int j=cnt-1,i=0;i<cnt;j=i++){
   if(!bad[i])tmp.push_back(p[i]);
   if(bad[i]!=bad[j]){
    Pt a=p[i],b=p[j];if(bad[j])swap(a,b);
    ll u=1,v=1;
    auto exact=[&](int q){ll w=ax[q]*b.x+ay[q]*b.y-ac[q];if(w<=0)return; ll z=ac[q]-ax[q]*a.x-ay[q]*a.y; if(wide(z)*v<wide(u)*(w+z)){u=z;v=w+z;}};
#ifdef FAST
    // doubles hold w and z exactly (below 2^53), a quotient errs by less than 2^-52 of itself: the exact least one is within the factor 1+1e-12
    alignas(64) double rr[R+8]; __m512d mn=_mm512_set1_pd(2.),two=mn;
    __m512i AX=_mm512_set1_epi64(a.x),AY=_mm512_set1_epi64(a.y),BX=_mm512_set1_epi64(b.x),BY=_mm512_set1_epi64(b.y);
    for(int q=0;q<n;q+=8){
     __m512i x=_mm512_load_si512(ax+q),y=_mm512_load_si512(ay+q),c=_mm512_load_si512(ac+q);
     __m512i w=_mm512_sub_epi64(_mm512_add_epi64(_mm512_mul_epi32(x,BX),_mm512_mul_epi32(y,BY)),c),z=_mm512_sub_epi64(c,_mm512_add_epi64(_mm512_mul_epi32(x,AX),_mm512_mul_epi32(y,AY)));
     __mmask8 m=_mm512_cmpgt_epi64_mask(w,_mm512_setzero_si512()); if(q+8>n)m&=(1u<<(n-q))-1;
     __m512d e=_mm512_mask_div_pd(two,m,_mm512_cvtepi64_pd(z),_mm512_cvtepi64_pd(_mm512_add_epi64(w,z)));
     _mm512_store_pd(rr+q,e);mn=_mm512_min_pd(mn,e);
    }
    double lim=_mm512_reduce_min_pd(mn)*(1+1e-12); __m512d L=_mm512_set1_pd(lim);
    if(lim<1.5)for(int q=0;q<n;q+=8){unsigned m=_mm512_cmp_pd_mask(_mm512_load_pd(rr+q),L,_CMP_LE_OQ);for(;m;m&=m-1)exact(q+__builtin_ctz(m));}
#else
    for(int q=0;q<n;q++)exact(q);
#endif
    if(u<v)crossing(a,b,u,v);
   }
  }
  hull(out,tmp);return true;
}
// Static rules of one class. rules[i][k] = list of open forbidden regions for the centre of tile i with orientation in bin k.
struct Rule{alignas(64) ll ax[8],ay[8],ac[8];int n=0; void put(Pt a,ll c){ax[n]=a.x;ay[n]=a.y;ac[n++]=c;}};
vector<Rule> rules[N][B];
bool applyStatic(int i,int k,Poly&p,int rounds){
 static Poly out; bool any=false;
 for(int z=0;z<rounds&&!p.empty();z++){
  bool diff=false;
  for(auto&r:rules[i][k]){ if(p.empty())break; if(removeOpen(r.ax,r.ay,r.ac,r.n,p,out)&&out!=p){p.swap(out);diff=any=true;} }
  if(!diff)break;
 }
 return any;
}
void start(bits mask){
 for(int i=0;i<N;i++){
  Tile&t=initial[i]; for(auto&p:t.p)p.clear();
  if(!(mask&bit(i))){t.refresh();continue;}
  Pt M=mark[i];
  for(int k=0;k<B;k++){
   auto&L=rules[i][k];L.clear();
   auto dir=[&](int a,int e){return (k+e+a*B)%R;};     // endpoint e = 0, 1 of the normal turned by a quarters
   for(int a=0;a<4;a++){                               // own mark: |n.(p-M)| <= D/2 for the true normal n
    Rule r; for(int e=0;e<2;e++){int d=dir(a,e);r.put(norm[d],dot(norm[d],M)-ll(D/2+1)*len[d]);} L.push_back(r);
   }
   for(int j=0;j<N;j++)if(j!=i){
    Pt Z=mark[j]; if(dot(Z-M,Z-M)>2*ll(D)*D+4*ll(D))continue;       // farther marks give nothing
    if(mask&bit(j)){                                   // Z lies in another closed tile: it is not in this one
     Rule r; for(int a=0;a<4;a++)for(int e=0;e<2;e++){int d=dir(a,e);r.put(norm[d],dot(norm[d],Z)+mid[k][e]);} L.push_back(r);
    }
    for(int a=0;a<4;a++){                              // nearest mark in the tile's own maximum norm
     bool ok=true;for(int e=0;e<2;e++)ok&=dot(norm[dir(a,e)],Z-M)>0; if(!ok)continue;
     Rule r; for(int e=0;e<2;e++)for(int b=1;b<4;b++){Pt A=norm[dir(a,e)],C=norm[dir((a+b)%4,e)]; r.put({C.x-A.x,C.y-A.y},dot(C,Z)-dot(A,M)-len[dir(a,e)]-len[dir((a+b)%4,e)]);} L.push_back(r);
    }
   }
   int w=radiusMin[k],g=707107; int x0=max(M.x-g,w),x1=min(M.x+g,U-w),y0=max(M.y-g,w),y1=min(M.y+g,U-w);
   Poly&p=t.p[k]; if(x0>x1||y0>y1)continue;
   tmp={{x0,y0},{x1,y0},{x1,y1},{x0,y1}};hull(p,tmp);
   applyStatic(i,k,p,6);
  }
  t.refresh();
 }
}
// R4 of the arc-pair rule. A and T are lower bounds over all live bins of the source; C is the extra bound for a shared bin.
struct Arcs{
 Ban bans[B];kbits ready; const Tile *source;
 alignas(64) ll A[R],T[R]; ll C[B][8]; kbits active[B][4];
 void coarse() {
  int stack[R],sz=0; kbits keep[4]={};
  for(int k=0;k<B;k++)for(int a=0;a<4;a++)active[k][a]=kbit(k)|kbit((k+1)%B);
  for(int c=0;c<R;c++)if(T[c]<INF){
   while(sz>=2){
    int a=stack[sz-2],b=stack[sz-1]; if(c-a>=B)break;
    ll delta=det(norm[a],norm[c]);
    if(wide(delta)*(T[b]-1)<wide(det(norm[a],norm[b]))*T[c]+wide(det(norm[b],norm[c]))*T[a])break;
    --sz; for(int z=a;z<c;z++)active[z%B][b/B]|=kbit(b%B);
   }
   stack[sz++]=c;
  }
  for(int i=0;i<sz;i++){int d=stack[i];keep[d/B]|=kbit(d%B);}
  for(int k=0;k<B;k++)for(int a=0;a<4;a++)active[k][a]|=keep[a];
 }
 void start(const Tile& t){
  source=&t;ready=0;sources++; fill_n(A,R,INF);fill_n(T,R,INF);
  eachk(u,t.live){
   const auto& p=t.p[u]; alignas(64) ll m[R];fill_n(m,R,INF);
   for(auto z:p){
#ifdef FAST
    __m512i X=_mm512_set1_epi64(z.x),Y=_mm512_set1_epi64(z.y); static_assert(R%8==0);
    for(int d=0;d<R;d+=8)_mm512_store_si512(m+d,_mm512_min_epi64(_mm512_load_si512(m+d),_mm512_add_epi64(_mm512_mul_epi32(_mm512_load_si512(nx+d),X),_mm512_mul_epi32(_mm512_load_si512(ny+d),Y))));
#else
    for(int d=0;d<R;d++)m[d]=min(m[d],nx[d]*z.x+ny[d]*z.y);
#endif
   }
   for(int d=0;d<R;d++)A[d]=min(A[d],m[d]+lam[u][d]);
   for(int a=0;a<8;a++){int d=(u+(a&1)+(a/2)*B)%R; ll y=mid[u][a&1];T[d]=min(T[d],m[d]+y);C[u][a]=m[d]+2*y;}
  }
 }
 void make(int k){
  auto& v=bans[k];v.n=0;ready|=kbit(k);
  ll lim[R];for(int d=0;d<R;d++)lim[d]=T[d]+lam[k][d];
  for(int a=0;a<8;a++){
   int d=(k+(a&1)+(a/2)*B)%R; lim[d]=min(lim[d],A[d]+mid[k][a&1]);
   if(source->live&kbit(k))lim[d]=min(lim[d],C[k][a]);
  }
  for(int a=0;a<4;a++)v.lim[a]=lim[a*B];
  #ifdef PLAIN
  for(int d=0;d<R;d++)if(lim[d]<INF)v.put(norm[d],lim[d]);
  #else
  for(int a=0;a<4;a++)eachk(i,active[k][a]){int d=a*B+i;v.put(norm[d],lim[d]);}
  #endif
 }
} arcs;
struct Cut{int j,a,v;};
struct Layer{
 State t;Tile storage[N];bits changed;
 void start(State base){t=base;changed=0;}
 Tile& edit(int i){if(!(changed&bit(i))){storage[i]=*t[i];t[i]=&storage[i];changed|=bit(i);}return *t[i];}
 bool cut(Cut c,int b){
  auto [i,a,v]=c;Tile &w=edit(i); bool diff=false;
  eachk(k,w.live){ if(crop(w.p[k],a+b,v)){diff=true; if(!w.p[k].empty())applyStatic(i,k,w.p[k],1);} }
  w.refresh();return diff;
 }
};
Layer space[130];bits mask;
vector<int> LG;
inline void lgM(bits m){LG.push_back(int(uint32_t(m)));LG.push_back(int(uint32_t(m>>32)));}
bits BM=0;inline void lgP(int j,int i){LG.push_back(1<<24|j<<16|i);lgM(BM);}
inline void lgC(int ax,int i,int lo,int hi,bits m){LG.push_back(2<<24|ax<<16|i);LG.push_back(lo);LG.push_back(hi);lgM(m);}
inline void lgX(int i){BM=~bits(0);for(int z=0;z<2;z++)each(j,nearBy[i]&mask)lgP(int(j),i);BM=0;LG.push_back(3<<24|i);}
inline void lgV(int ax,int v,bits m){LG.push_back(4<<24|ax<<16);LG.push_back(v);lgM(m);}
inline void lgS(int op,int i,int ax,int v){LG.push_back(op<<24|ax<<16|i);LG.push_back(v);}
// witness control: true centres and bins (closed bins, so up to two) of a real packing
bool witness=false; double wx[N],wy[N]; kbits wb[N];
bool holds(const Tile&t,int i){
 bool ok=false;
 eachk(k,t.live)if(wb[i]&kbit(k)){
  const Poly&p=t.p[k]; bool in=true; int n=p.size();
  if(n<3){ in=false; for(auto q:p)in|=hypot(q.x-wx[i],q.y-wy[i])<2; if(n==2&&!in){double L=hypot(p[1].x-p[0].x,p[1].y-p[0].y); double c=((p[1].x-p[0].x)*(wy[i]-p[0].y)-(p[1].y-p[0].y)*(wx[i]-p[0].x))/max(1.,L); in=fabs(c)<2;} }
  else for(int j=0;j<n&&in;j++){Pt a=p[j],b=p[(j+1)%n]; double c=(double(b.x)-a.x)*(wy[i]-a.y)-(double(b.y)-a.y)*(wx[i]-a.x); if(c<-1e-3*hypot(b.x-a.x,b.y-a.y)-1e-3)in=false;}
  ok|=in;
 }
 return ok;
}
bool holdsAll(const State&s){ if(!witness)return false; each(i,mask)if(!holds(*s[i],i))return false; return true; }

// Sweep open intervals; ends before starts at a tie. CH-1 forced chords forbid the open strip for any other tile.
bool cap(Layer&s,bits&todo){
 for(int axis=0;axis<2;axis++){
  int ev[2*N+2],n=0;
  each(i,mask){ Tile &t=*s.t[i];if(t.l[axis]<t.r[axis]){ ev[n++]=2*t.l[axis]+1;ev[n++]=2*t.r[axis]; } }
  if(n<2*(CH-1))continue;
  sort(ev,ev+n);int count=0;
  for(int z=0;z<n;z++){
   if(!(ev[z]&1)){count--;continue;}
   if(++count>=CH){bands++;
    int at=(ev[z]-1)/2;if(ev[z]<0)at=-((1-ev[z])/2); bits in=0;int c=0; each(i,mask)if(c<CH&&s.t[i]->l[axis]<=at&&s.t[i]->r[axis]>at){in|=bit(i);c++;}
    if(c<CH)throw runtime_error("log: seven not found"); lgV(axis,at,in); return true;}
   if(count!=CH-1||z+1==n)continue;
   int lo=(ev[z]-1)/2,hi=ev[z+1]/2; if(ev[z]<0)lo=-((1-ev[z])/2);
   if(hi<=lo)continue;
   bits six=0;int cs=0; each(i,mask)if(cs<CH-1&&s.t[i]->l[axis]<=lo&&s.t[i]->r[axis]>=hi){six|=bit(i);cs++;}
   each(i,mask){
    auto&t=*s.t[i];
    if(t.l[axis]<=lo&&t.r[axis]>=hi)continue;
    int a=2*axis;
    if((axis?t.total.y1:t.total.x1)<=lo-D/2||(axis?t.total.y0:t.total.x0)>=hi+D/2)continue;
    bool diff=false;
    eachk(k,t.live){
     auto r=t.bounds[k];int low=axis?r.y0:r.x0,high=axis?r.y1:r.x1;
     int c=lo-h[k],d=hi+h[k];
     if(low>=d||high<=c)continue;
     if(low>c&&high<d){s.edit(i).p[k].clear();diff=true;}
     else if(low>c){crop(s.edit(i).p[k],a+1,d);diff=true;}
     else if(high<d){crop(s.edit(i).p[k],a,c);diff=true;}
    }
    if(diff){
     Tile&r=*s.t[i];r.refresh();todo|=bit(i);shavings++;lgC(axis,i,lo,hi,six);
     if(!r.live){emptyN++;lgX(i);return true;}
    }
   }
  }
 }
 return false;
}
int rounds=4,rootRounds=16,searchMode=0,passThreshold=3000,restatic=1;
inline bool big(Box a,Box b,int tol){return b.x0-a.x0>=tol||b.y0-a.y0>=tol||a.x1-b.x1>=tol||a.y1-b.y1>=tol;}
bool normalReduce(Layer& s,bits todo,int runs){
 if(cap(s,todo))return true;
 static Poly out;
 for(int k=0;k<runs&&todo;k++){
  bits next=0; int tol=(passThreshold&&runs==rootRounds)?350:passThreshold;
  for( ;todo; ){
   int j=__builtin_ctzll(todo);todo&=todo-1;
   Tile& from=*s.t[j]; arcs.start(from);
   #ifndef PLAIN
   arcs.coarse();
   #endif
   each(i,nearBy[j]&mask){
    auto&t=*s.t[i];auto bb=t.total,ff=from.total;
    if(bb.x0>=ff.x1+1414214||bb.x1<=ff.x0-1414214||bb.y0>=ff.y1+1414214||bb.y1<=ff.y0-1414214)continue;
    bool diff=false,major=false; pairsN++; BM=0;
    eachk(u,t.live){
     if(!(arcs.ready&kbit(u)))arcs.make(u);
     auto &ban=arcs.bans[u]; if(!ban.possible(t.bounds[u]))continue;
     updates++;
     if(removeOpen(ban.ax,ban.ay,ban.ac,ban.n,t.p[u],out,runs==rootRounds?0:margin)&&out!=t.p[u]){
      if(restatic&&!out.empty()){statics++;applyStatic(i,u,out,1);}
      if(!major&&(out.empty()||big(t.bounds[u],bbox(out),tol)))major=true;
      s.edit(i).p[u]=out;diff=true;BM|=bit(u);
     }
    }
    if(diff){
     auto&newt=*s.t[i];newt.refresh();changes++;static_assert(B==64&&sizeof(bits)==8);BM|=~bits(newt.live);lgP(j,i);
     if(!newt.live){emptyN++;lgX(i);return true;}
     if((major||passThreshold==0)&&!(todo&bit(i)))next|=bit(i);
    }
   }
  }
  todo=next;
  if(cap(s,todo))return true;
 }
 return false;
}
bool reduce_(Layer& s,bits todo,int runs){
 if(runs==rootRounds||!(searchMode&1024))return normalReduce(s,todo,runs);
 ll weight[N]={};
 if(cap(s,todo))return true;
 static Poly out;
 each(i,todo)weight[i]=200000;
 for(int k=0;k<runs*(N/5)&&todo;k++){
   int j=__builtin_ctzll(todo);
   each(i,todo)if(weight[i]>weight[j])j=i;
   todo^=bit(j);weight[j]=0;
   Tile& from=*s.t[j]; arcs.start(from);
   #ifndef PLAIN
   arcs.coarse();
   #endif
   each(i,nearBy[j]&mask){
    auto&t=*s.t[i];auto bb=t.total,ff=from.total;
    if(bb.x0>=ff.x1+1414214||bb.x1<=ff.x0-1414214||bb.y0>=ff.y1+1414214||bb.y1<=ff.y0-1414214)continue;
    bool diff=false;ll score=0; pairsN++; BM=0;
    eachk(u,t.live){
     if(!(arcs.ready&kbit(u)))arcs.make(u);
     auto &ban=arcs.bans[u]; if(!ban.possible(t.bounds[u]))continue;
     updates++;
     if(removeOpen(ban.ax,ban.ay,ban.ac,ban.n,t.p[u],out,runs==rootRounds?0:margin)&&out!=t.p[u]){
      if(restatic&&!out.empty()){statics++;applyStatic(i,u,out,1);}
      if(out.empty())score+=60000;
      else{ auto b=bbox(out),a=t.bounds[u]; score+=b.x0-a.x0+a.x1-b.x1+b.y0-a.y0+a.y1-b.y1; }
      s.edit(i).p[u]=out;diff=true;BM|=bit(u);
     }
    }
    if(diff){
     auto&newt=*s.t[i];newt.refresh();changes++;static_assert(B==64&&sizeof(bits)==8);BM|=~bits(newt.live);lgP(j,i);
     if(!newt.live){emptyN++;lgX(i);return true;}
     int extra=kcount(newt.live);
     weight[i]+=score/max(1,extra);
     if(weight[i]>=passThreshold)todo|=bit(i);
    }
   }
   if((k%5==4||!todo)&&cap(s,todo))return true;
 }
 return cap(s,todo);
}
bool reduce(Layer& s,bits todo,int runs){
 bool w=holdsAll(s.t); bool r=reduce_(s,todo,runs);
 if(w&&(r||!holdsAll(s.t)))throw runtime_error("WITNESS LOST in reduce");
 return r;
}
ll bisections=0,emptySide=0,centralEmpty=0,instant=0,lines=0;
int stop=1000000000; double penalty=.10,tcap=1e9; clock_t T0;
long long full=0,stalled=0,sides=0,peakd=0;
struct Need{double val;int i;};
struct Target{Need rank[CH]{};int axis=-1,v=0;double loss=1e6;};
Target linePick(const Layer&s){
 Target best;
 for(int ax=0;ax<2;ax++){
  int xl[N],xr[N];static double weight[N][B];double total[N];
  each(i,mask){
   auto&t=*s.t[i];auto r=t.total;
   xl[i]=(ax?r.y0:r.x0)-D/2;xr[i]=(ax?r.y1:r.x1)+D/2; double m=0;
   eachk(k,t.live){ auto r=t.bounds[k];double a=(r.x1-r.x0+1000.)*(r.y1-r.y0+1000.); weight[i][k]=(searchMode&1)?1:a; m+=weight[i][k]; }
   total[i]=1./m;
  }
  auto test=[&](int v){
   if(v<=0||v>=U)return;
   Need q[CH];for(auto&c:q)c={2.,-1};
   each(i,mask){
    if(xl[i]>=v||xr[i]<=v)continue;
    auto&t=*s.t[i];double cost=0;
    if(t.l[ax]>=v||t.r[ax]<=v){
     bool hasLeft=false,hasRight=false;
     eachk(k,t.live){
      auto r=t.bounds[k]; int l=ax?r.y0:r.x0,u=ax?r.y1:r.x1;
      hasLeft|=u>v-h[k]+1;hasRight|=l<v+h[k]-1;
      int gaps=max(0,v-h[k]+1-l)+max(0,u-v-h[k]+1);
      cost+=weight[i][k]*min(1.,double(gaps)/(u-l+1));
     }
     cost*=total[i];
     if(searchMode&2048){if(!hasLeft||!hasRight||cost>.97)continue;}
     if(searchMode&32){double gap=double(max(0,t.l[ax]+1-v)+max(0,v+1-t.r[ax]))/D;cost=.35*cost+.65*gap;}
     if(searchMode&64){double excess=max(0,t.l[ax]+1-v)+max(0,v+1-t.r[ax]);double span=(ax?t.total.y1-t.total.y0:t.total.x1-t.total.x0);cost=.3*cost+.7*min(1.0,excess/(span+5000));}
     cost+=penalty;
    }
    if(cost<q[CH-1].val){int a=CH-1;while(a&&cost<q[a-1].val){q[a]=q[a-1];--a;} q[a]={cost,int(i)};}
   }
   if(q[CH-1].i<0)return;
   double loss=0;for(auto&r:q)loss+=r.val;
   if(searchMode&128)loss+=q[CH-1].val;
   if(loss<best.loss&&q[CH-1].val<.99+penalty){best.axis=ax;best.v=v;best.loss=loss;copy_n(q,CH,best.rank);}
  };
  for(int z=D/2;z<=U-D/2;z+=100000)test(z);
  each(i,mask){test(s.t[i]->l[ax]+1);test(s.t[i]->r[ax]-1);}
  if(best.axis==ax){
   int v=best.v;for(int z=-8;z<=8;z++)test(v+z*8000);
   v=best.v;for(int z=-4;z<=4;z++)test(v+z*1000);
  }
 }
 return best;
}
bool bandCut(Layer& ch,int i,int axis,int v,int side){
 auto&t=ch.edit(i); bool changed=false;
 eachk(k,t.live){
  int a=v-h[k]+1,b=v+h[k]-1; bool c=false;
  if(side<=0)c|=crop(t.p[k],axis*2+(side==0),a);
  if(side>=0)c|=crop(t.p[k],axis*2+(side==1),b);
  if(c&&!t.p[k].empty())applyStatic(i,k,t.p[k],1);
  changed|=c;
 }
 t.refresh();return changed;
}
double lineMax=4.0,splitLoss=2.45,reLoss=1.45,prog=0; int depthMax=120,splitDepth=10;   // scheduling choices only; prog = share of the tree closed
int partI=0,partM=1,partD=0; ll splitN=0,skippedN=0;
void search(int d,double share){
 if(partM>1&&d==partD){ ll id=splitN++; if(id%partM!=partI){skippedN++;leaves++;if(holdsAll(space[d].t))throw runtime_error("witness in a skipped part");return;} }
 double left=share; struct Out{double&l;~Out(){if(stop!=0)prog+=l;}}out_{left};
 if(nodes>=stop||(nodes%16==0&&double(clock()-T0)/CLOCKS_PER_SEC>tcap)){stalled++;stop=0;return;}
 auto& par=space[d];nodes++;peakd=max(peakd,ll(d));
 bool w=holdsAll(par.t); ll full0=full,leaf0=leaves;
 if(w&&d==0)puts("witness inside at the root");
 if(d>=depthMax){failed++;leaves++;stop=0;return;}
 if(d>0&&(searchMode&16)&&(d%3==0)){ if(reduce(par,mask,5)){leaves++;return;} }
 Target tar=linePick(par);
 if(tar.axis<0||tar.loss>reLoss){
  if(reduce(par,mask,6)){leaves++;return;}
  tar=linePick(par);
 }
 if(d>=7&&(searchMode&256)){ if(reduce(par,mask,12)){leaves++;return;} tar=linePick(par); }
 if((searchMode&512)&&(d>=splitDepth||tar.axis<0||tar.loss>splitLoss)){
  double highest=0;int best=-1,kind=-1,v=0;
  each(i,mask){
    auto&t=*par.t[i];
    for(int ax=0;ax<2;ax++){
     int l=ax?t.total.y0:t.total.x0,u=ax?t.total.y1:t.total.x1; double score=(u-l);
     if(score>highest){highest=score;best=i;kind=ax*2;v=(l+u)/2;}
    }
  }
  if(best>=0&&highest>1000){
   bisections++; bool wchild=false; lgS(5,best,kind>>1,v);
   for(int b=0;b<2;b++){
    auto&ch=space[d+1];ch.start(par.t);ch.cut({best,kind,v},b);
    if(witness&&w&&!holdsAll(ch.t)){if(b==1&&stop!=0&&!wchild)throw runtime_error("WITNESS in no half");continue;} wchild=true;
    if(!ch.t[best]->live){instant++;leaves++;lgX(best);continue;}
    if(reduce(ch,bit(best),rounds)){leaves++;continue;}
    left-=share/2; search(d+1,share/2); if(stop==0)return;
   }
   if(w)throw runtime_error("WITNESS LOST in a bisection");
   return;
  }
 }
 if(tar.axis<0||tar.loss>lineMax){failed++;leaves++;stop=0;return;}
 lines++;
 bits touched=0; (void)full0;(void)leaf0; int un=0; for(auto&q:tar.rank)un+=q.val!=0; double part=share/(2*un+1);
 for(int c=0;c<CH;c++){
   int i=tar.rank[(searchMode&4)?CH-1-c:c].i;
   if(tar.rank[(searchMode&4)?CH-1-c:c].val==0){
    if(!(par.t[i]->l[tar.axis]<tar.v&&tar.v<par.t[i]->r[tar.axis]))throw runtime_error("unforced tile");
    continue;
   }
   lgS(6,i,tar.axis,tar.v);
   for(int side:{-1,1}){
    auto&ch=space[d+1];ch.start(par.t);
    bool changed=bandCut(ch,i,tar.axis,tar.v,side);
    if(witness&&w&&!holdsAll(ch.t))continue;
    if(!ch.t[i]->live){emptySide++;leaves++;lgX(i);continue;}
    sides++;
    if(reduce(ch,touched|bit(i),rounds)){leaves++;continue;}
    if(!changed&&!touched){failed++;leaves++;stop=0;return;}
    left-=part; search(d+1,part); if(stop==0)return;
   }
   if(bandCut(par,i,tar.axis,tar.v,0))touched|=bit(i);
   if(!par.t[i]->live){centralEmpty++;leaves++;lgX(i);if(w)throw runtime_error("WITNESS LOST in a line");return;}
   if((searchMode&8)&&touched){ if(reduce(par,touched,2)){leaves++;return;} touched=0; }
 }
 bits group=0;
 for(auto r:tar.rank){
  if(r.i<0||!(mask&bit(r.i))||(group&bit(r.i)))throw runtime_error("invalid band group");
  group|=bit(r.i);
  const Tile&t=*par.t[r.i];
  if(!t.live||t.l[tar.axis]>=tar.v||t.r[tar.axis]<=tar.v)throw runtime_error("invalid band");
 }
 full++; lgV(tar.axis,tar.v,group); if(w)throw runtime_error("WITNESS LOST in a full line");
}
// ---- slicing: keep only what a closure depends on. A step that writes tile i is kept only if tile i is needed later; a split whose child does not need the split tile is replaced by that child.
struct Sl{vector<int> out;bits need=0;array<bits,N> cov{};};bool trim=false;           // out is kept REVERSED token groups: built from the back
size_t LP=0; ll rawP=0,keepP=0,rawX=0,keepX=0;
bits rdM(size_t p){return bits(uint32_t(LG[p]))|bits(uint32_t(LG[p+1]))<<32;}
void app(vector<int>&a,const vector<int>&b){a.insert(a.end(),b.begin(),b.end());}
void meet(Sl&r,const Sl&x){each(i,x.need)r.cov[i]&=x.cov[i];}      // used after r.cov was filled with ones
Sl sliceStream(){
 vector<size_t> ops; Sl r;
 for(;;){
  int t=LG.at(LP),op=t>>24,ax=(t>>16)&255,i=t&255;
  if(op==1){ops.push_back(LP);LP+=3;rawP++;continue;}
  if(op==2){ops.push_back(LP);LP+=5;continue;}
  if(op==7){ops.push_back(LP);LP+=1;continue;}
  if(op==3){r.out={t};r.need=bit(i);LP+=1;rawX++;break;}
  if(op==4){r.out={t,LG[LP+1],LG[LP+2],LG[LP+3]};r.need=rdM(LP+2);LP+=4;rawX++;break;}
  if(op==5){int v=LG[LP+1];LP+=2; Sl a=sliceStream(),b=sliceStream();
   if(!(a.need&bit(i))){r=move(a);} else if(!(b.need&bit(i))){r=move(b);} else {r.out={t,v};r.cov.fill(~bits(0));app(r.out,a.out);app(r.out,b.out);r.need=a.need|b.need;meet(r,a);meet(r,b);} break;}
  if(op==6){int v=LG[LP+1];LP+=2; Sl a=sliceStream(),b=sliceStream(),c=sliceStream(); (void)ax;
   if(!(c.need&bit(i))){r=move(c);} else if(!(a.need&bit(i))){r=move(a);} else if(!(b.need&bit(i))){r=move(b);}
   else {r.out={t,v};r.cov.fill(~bits(0));app(r.out,a.out);app(r.out,b.out);app(r.out,c.out);r.need=a.need|b.need|c.need;meet(r,a);meet(r,b);meet(r,c);} break;}
  throw runtime_error("log token");
 }
 vector<int> pre; vector<size_t> kept;
 for(size_t q=ops.size();q-->0;){ size_t p=ops[q];int t=LG[p],op=t>>24,i=t&255; if(!(r.need&bit(i)))continue; int j=(t>>16)&255; if(trim&&op==1&&(r.cov[i]&bit(j)))continue; kept.push_back(p);
  if(op==1){r.cov[i]|=bit(j);r.need|=bit(j);r.cov[j]=0;} if(op==2){bits g=rdM(p+3);r.need|=g;each(z,g)r.cov[z]=0;} }
 for(size_t q=kept.size();q-->0;){ size_t p=kept[q];int op=LG[p]>>24; for(int z=0;z<(op==2?5:op==1?3:1);z++)pre.push_back(LG[p+z]); }
 app(pre,r.out);r.out=move(pre);return r;
}
int symPerm[8][N],nsym=0;
void symmetries(){
 for(int q=0;q<8;q++){
  bool ok=true;
  for(int i=0;i<N&&ok;i++){
   Pt p=mark[i]; if(q&4)swap(p.x,p.y); if(q&1)p.x=U-p.x; if(q&2)p.y=U-p.y;
   int j=0;while(j<N&&!(mark[j]==p))j++; if(j==N)ok=false;else symPerm[nsym][i]=j;
  }
  if(ok)nsym++;
 }
}
// usage: ck MARKS(file: x y per line, 1e-6, corner origin) V1 .. VNV | child root nodeLimit mode penalty threshold restatic secondsCap [witness file]
int main(int argc,char**argv) try {
 need(argc>=2+NV+8,"usage");
 {ifstream f(argv[1]);for(auto&m:mark){need(bool(f>>m.x>>m.y),"marks");need(0<m.x&&m.x<U&&0<m.y&&m.y<U,"mark outside");}int z;need(!(f>>z),"extra marks");}
 geom();symmetries();
 mask=ALL; int V[NV]; for(int i=0;i<NV;i++){V[i]=stoi(argv[2+i]);need(V[i]>=0&&V[i]<N&&(mask&bit(V[i])),"vacancy");mask^=bit(V[i]);}
 char**a=argv+2+NV; rounds=stoi(a[0]);rootRounds=stoi(a[1]);stop=stoi(a[2]);searchMode=stoi(a[3]);penalty=stoi(a[4])/1000.;passThreshold=stoi(a[5]);restatic=stoi(a[6]);tcap=stod(a[7]);
 need(penalty>0&&penalty<=.5&&passThreshold>=0&&rounds>=1&&rounds<=100&&rootRounds>=1&&rootRounds<=100,"settings");
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j){auto d=mark[i]-mark[j]; if(dot(d,d)<=ll(2350000)*2350000)nearBy[i]|=bit(j);}
 if(argc>2+NV+8){witness=true;ifstream f(argv[2+NV+8]);each(i,mask){double x,y,t;int j;need(bool(f>>j>>x>>y>>t)&&j==int(i),"witness row");wx[i]=x*1e6;wy[i]=y*1e6;wb[i]=0;for(int k=0;k<B;k++)if(t>=double(sg[k])/Q-1e-12&&t<=double(sg[k+1])/Q+1e-12)wb[i]|=kbit(k);}}
 reLoss=(searchMode&1024)?1.90:1.45;
 if(const char*g=getenv("PART")){need(sscanf(g,"%d/%d/%d",&partI,&partM,&partD)==3&&partM>=1&&partI>=0&&partI<partM&&partD>=1,"PART");}
 if(getenv("MG"))margin=atoll(getenv("MG"))*Q2;
 if(getenv("LM"))splitLoss=atof(getenv("LM")); if(getenv("LD"))splitDepth=atoi(getenv("LD")); if(getenv("RL"))reLoss=atof(getenv("RL"));
 T0=clock();
 start(mask);
 State initialSet;for(int i=0;i<N;i++)initialSet[i]=&initial[i];
 if(witness)need(holdsAll(initialSet),"WITNESS LOST at the start");
 auto&s=space[0];s.start(initialSet);
 bool dead=false; each(i,mask)if(!initial[i].live)dead=true;
 int cut=-1;                                   // a class fixed by the mirror x -> U-x: one tile on the axis has x <= U/2
 if(!witness)for(int q=0;q<nsym&&cut<0;q++){
  bits im=0;each(i,mask)im|=bit(symPerm[q][i]); if(im!=mask)continue; bool mir=true;
  for(int i=0;i<N;i++)mir&=mark[symPerm[q][i]].y==mark[i].y&&mark[symPerm[q][i]].x==U-mark[i].x; if(!mir)continue;
  int bestd=1<<30; each(i,mask)if(symPerm[q][i]==int(i)){int d=abs(mark[i].y-U/2);if(d<bestd){bestd=d;cut=i;}}
 }
 if(cut>=0&&!dead){LG.push_back(7<<24|cut);s.cut({cut,0,U/2},0);}
 if(dead)each(i,mask)if(!initial[i].live){lgX(i);break;}
 double sec00=double(clock()-T0)/CLOCKS_PER_SEC;
 bool done=dead; if(dead)emptyN++; else done=reduce(s,mask,rootRounds);
 double sec0=double(clock()-T0)/CLOCKS_PER_SEC;
 if(!done)search(0,1.0);else{leaves++;prog=1;}
 double sec=double(clock()-T0)/CLOCKS_PER_SEC;
 bool success=!failed&&!stalled;
 if(success&&(leaves+full!=1+bisections+sides+emptySide||leaves!=emptyN+bands+centralEmpty+instant+emptySide+skippedN))throw runtime_error("unbalanced proof tree");
 if(success)if(const char*g=getenv("LOG")){
  LP=0;Sl r=sliceStream(); if(LP!=LG.size())throw runtime_error("log: rest");
  for(size_t p=0;p<r.out.size();){int op=r.out[p]>>24; if(op==1)keepP++; if(op==3||op==4)keepX++; p+=op==1?3:op==2?5:op==4?4:op==5||op==6?2:1;}
  FILE*f=fopen(g,"wbx"); if(!f)throw runtime_error("log file"); int head[4]={0x4c343301,V[0],V[1],int(r.out.size())}; fwrite(head,4,4,f);fwrite(r.out.data(),4,r.out.size(),f);fclose(f);
  if(getenv("TRIM")){trim=true;LP=0;ll a=rawP,b=rawX;Sl r2=sliceStream();rawP=a;rawX=b;ll kp=0; for(size_t p=0;p<r2.out.size();){int op=r2.out[p]>>24;kp+=op==1;p+=op==1?3:op==2?5:op==4?4:op==5||op==6?2:1;}
   FILE*f=fopen((string(g)+".t").c_str(),"wbx");if(!f)throw runtime_error("log file");head[3]=r2.out.size();fwrite(head,4,4,f);fwrite(r2.out.data(),4,r2.out.size(),f);fclose(f);printf("TRIM words %zu pairs %lld\n",r2.out.size(),kp);}
  if(const char*q=getenv("RAW")){FILE*f=fopen(q,"wbx");head[3]=LG.size();fwrite(head,4,4,f);fwrite(LG.data(),4,LG.size(),f);fclose(f);}
  printf("LOG raw words %zu pairs %lld closures %lld | sliced words %zu pairs %lld closures %lld\n",LG.size(),rawP,rawX,r.out.size(),keepP,keepX);
 }
 struct rusage usage{};getrusage(RUSAGE_SELF,&usage);
 if(partM>1)printf("PART %d/%d/%d %s splits %lld skipped %lld ",partI,partM,partD,success?"closed":"open",splitN,skippedN);
 printf("%s",partM>1?"class":success?"EMPTY":"OPEN");for(int i=0;i<NV;i++)printf(" %d",V[i]);
 printf(" | prog %.5f nodes %lld ends %lld full %lld sides %lld lines %lld bis %lld depth %lld failed %lld stalled %lld | cut %d start %.2f root %.2f sec %.2f src %lld rss %ld\n",
  prog,nodes,leaves+full,full,sides,lines,bisections,peakd,failed,stalled,cut,sec00,sec0,sec,sources,usage.ru_maxrss);
 return success?0:1;
} catch(const exception&e){printf("ERROR %s\n",e.what());return 3;}
