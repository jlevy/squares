// Exact check of a weight system for unit squares in a square board. PROOF.md gives the argument.
// Usage: check witness.txt [threads]
//
// The weight is spread over the cells of a grid (area) and over horizontal and vertical lines. The program shows
// that every unit square inside the board, at every position and angle, contains weight at least T.
// Lengths are in 1/G, slopes in 1/D, weights in 1/G^2, densities of cells in 1/2^24 and of lines in 1/G.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <algorithm>
#include <atomic>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
using namespace std;
using I=int64_t; using W=__int128_t; using U=uint64_t;

constexpr I G=1000000000,H=G/2,M=G*G,D=1<<24;
constexpr I MOV=D/8;               // up to this slope the boxes near a cut move with the slope
constexpr int S=30;                // fraction bits of 1/t
constexpr int FB=18;               // extra bits for the corners of a box
constexpr I FINE=I(1)<<FB;
constexpr int KB=23,MW=4;          // step of the lookup table for segments, words in a row of bits
constexpr int DEEP=66;             // depth limit
constexpr I LIMIT=40000000;        // limit on the number of boxes in one starting region

// ---- eight numbers at once -----------------------------------------------------------------------------
typedef I V8 __attribute__((vector_size(64)));
#ifdef __clang__
static inline V8 pick(V8 a,V8 m){V8 r;for(int k=0;k<8;k++)r[k]=a[m[k]];return r;}
#else
#define pick __builtin_shuffle
#endif
static inline V8 all(I x){return V8{x,x,x,x,x,x,x,x};}
static inline V8 vmin8(V8 a,V8 b){return a<b?a:b;}
static inline V8 vmax8(V8 a,V8 b){return a>b?a:b;}
static inline I least(V8 a){V8 b=vmin8(a,pick(a,V8{4,5,6,7,0,1,2,3}));return min(min(b[0],b[1]),min(b[2],b[3]));}
static inline I most(V8 a){V8 b=vmax8(a,pick(a,V8{4,5,6,7,0,1,2,3}));return max(max(b[0],b[1]),max(b[2],b[3]));}

// ---- the witness ---------------------------------------------------------------------------------------
static I N,T,target; static int nh,nk;
static vector<I> Y,K;              // heights of the lines, ends of the segments
static vector<I> rho,cum;          // density per segment, weight to the left of each knot, one row per height
static vector<int> tab;            // lookup table for seg()
static vector<U> bits;             // which segments carry weight, MW words per height
static inline int seg(I x){int j=tab[x>>KB];while(K[j+1]<=x)j++;return j;}   // K[j] <= x < K[j+1]

static inline I fdiv(W n,W d){return I(n<0?-((-n+d-1)/d):n/d);}              // rounded down
static inline I cdiv(W n,W d){return -fdiv(-n,d);}                           // rounded up
static I root(I n){I r=sqrt(double(n));while((r+1)*(r+1)<=n)++r;while(r*r>n)--r;return r;}

// ---- the area part ------------------------------------------------------------------------------------
static vector<I> dens,Fcum;        // density of the cells, one row per strip, and its integral along the strip
static I densMax,areaError;
static bool hasArea=false;

// ---- one slope -----------------------------------------------------------------------------------------
struct Dir{I t,c,s,inv;            // slope, cosine, sine, and 2^33/t rounded down
 Dir(I j=0):t(j){c=I(W(M)/root(M+I((W(M)*j*j)>>48)));s=I(W(c)*j/D);inv=j?I((W(D)<<33)/j):0;}};

// ---- an interval of slopes [a,b] -----------------------------------------------------------------------
struct Slope{
 I t[2];         // the ends
 I half[2];      // sqrt(1+t^2)/2, down
 I w[2];         // t/(2(1+sqrt(1+t^2))), down
 I tangent[2];   // a line below 1/t, down
 I secant[2];    // 1/t, up
 I nearest;      // smallest possible centre coordinate, down
 I reach;        // largest half-width of the square, up
 I cut;          // centre coordinate >= 1/2 + cut*t, down
 I square;       // (b-a)^2
 Dir dir[2];
 double c0,c1,s0,s1,t0,t1,r0,r1; // the same at the ends, for the curvature estimate
 double bend;    // size of the gap between tangent and secant, only for the choice of lines
 Slope(I a,I b):t{a,b}{
  assert(0<=a&&a<b&&b<=D);I s[2];
  for(int i=0;i<2;i++){I j=t[i];
   s[i]=root(M+I((W(M)*j*j)>>48));half[i]=s[i]/2;w[i]=I(W(G)*G*j/(2*D*W(G+s[i]+1)));
   tangent[i]=a==0?I((W(2*b-j)*D<<S)/(W(b)*b)):I((W(4)*D*t[1-i]<<S)/(W(a+b)*(a+b)));
   secant[i]=a==0?0:cdiv(W(D)<<S,j);dir[i]=Dir(j);}
  t0=double(a)/D;t1=double(b)/D;r0=sqrt(1+t0*t0);r1=sqrt(1+t1*t1);c0=1/r0;c1=1/r1;s0=t0*c0;s1=t1*c1;
  nearest=I(W(M)*(D+a)/(2*D*W(s[0]+1)));reach=cdiv(W(M)*(D+b),2*D*W(s[1]));square=(b-a)*(b-a);
  I q=s[1]+1;cut=I(W(M)*(G+q-cdiv(W(b)*G,D))/(2*W(q)*(G+q)));
  bend=a==0?1e9:double(b-a)*double(b-a)/(double(a+b)*double(a+b))*double(D)/double(a);}
};

// ---- boxes ---------------------------------------------------------------------------------------------
struct Axis{I q,z;};               // the coordinate q+z*t, in 1/(G*FINE)
struct Band{Axis a,b;};            // from a to b
struct Box{Band x,y;int depth;};
static inline I lower(Axis x,I t){return I((W(x.q)*D+W(x.z)*t)>>(24+FB));}
static inline I upper(Axis x,I t){return -I((-(W(x.q)*D+W(x.z)*t))>>(24+FB));}
static inline I coarseDown(I z){return z>>FB;}
static inline I coarseUp(I z){return -((-z)>>FB);}
static inline I curve(I beta,I square){I k=beta+G/4;return k<=0?0:I((W(k)*square+(W(1)<<50)-1)>>50);}

// ---- weight of the cells in one square -------------------------------------------------------------------
static inline I along(int a,int j,I x){return Fcum[size_t(a)*(nk+1)+j]+dens[size_t(a)*nk+j]*(x-K[j]);}
// The weight in a square is a sum over its boundary of (weight of the strip left of the edge) times (step in height).
// Every edge is walked upwards. steep: left and right edge, flat: bottom and top edge.
static void steep(I x0,I h0,I xe,I he,I t,I inv,int sign,W&sum){
 if(he<=h0)return;
 I x=x0,h=h0;int a=seg(h),j=seg(x);if(K[j]==x&&j)j--;W part=0;I f=along(a,j,x);
 while(true){I hn=min(K[a+1],he);
  if(K[j]>xe){I hk=h0+(((x0-K[j])*inv)>>33);if(hk<hn){hk=max(hk,h);I g=Fcum[size_t(a)*(nk+1)+j];part+=W(f+g)*(hk-h);x=K[j];h=hk;f=g;j--;continue;}}
  I xn=hn==he?xe:x0-(((hn-h0)*t)>>24);xn=max(min(xn,x),K[j]);part+=W(f+along(a,j,xn))*(hn-h);if(hn==he)break;
  x=xn;h=hn;a++;f=along(a,j,x);}
 if(sign>0)sum+=part;else sum-=part;}
static void flat(I x0,I h0,I xe,I he,I t,I inv,int sign,W&sum){
 if(he<=h0)return;
 I x=x0,h=h0;int a=seg(h),j=seg(x);W part=0;I f=along(a,j,x);
 while(true){I xn=min(K[j+1],xe);
  if(K[a+1]<he){I xk=x0+(((K[a+1]-h0)*inv)>>33);if(xk<xn){xk=max(xk,x);part+=W(f+along(a,j,xk))*(K[a+1]-h);x=xk;h=K[a+1];a++;f=along(a,j,x);continue;}}
  I hn=xn==xe?he:h0+(((xn-x0)*t)>>24);hn=min(max(hn,h),min(K[a+1],he));I g=along(a,j,xn);part+=W(f+g)*(hn-h);if(xn==xe)break;
  x=xn;h=hn;f=g;j++;}
 if(sign>0)sum+=part;else sum-=part;}
static I areaAt(I x,I y,const Dir&p){
 I c=p.c,s=p.s,A=(c+s)/2,B=(c-s)/2;auto in=[](I v){return min(max<I>(v,0),N-1);};
 I xb=in(x-B),hb=in(y-A),xr=in(x+A),hr=in(y-B),xl=in(x-A),hl=in(y+B),xt=in(x+B),ht=in(y+A);W sum=0;I t=p.t,v=p.inv;
 flat(xb,hb,xr,hr,t,v,1,sum);steep(xr,hr,xt,ht,t,v,1,sum);steep(xb,hb,xl,hl,t,v,-1,sum);flat(xl,hl,xt,ht,t,v,-1,sum);
 return I(sum>>25)-areaError;}

// ---- curvature of the area part ----------------------------------------------------------------------------
// Upper estimates E[0..2] such that (weight of the cells) >= (interpolation of the corner values) - E[0]-E[1]-E[2] in the box.
// The right edge is treated here. The other three edges are right edges after a quarter turn of the board.
struct Frame{I X0,X1,Y0,Y1;double q0,q1,zX,zY,dX,dY;};
static vector<double> densD;      // densities as numbers
static vector<double> localMax;   // largest density within reach of a square with its centre in the cell
static void rightEdge(const Frame&f,const Slope&p,double dt,double&EX,double&EY,double&ET,double&lo,double&hi){
 const double g=1e-9;const double dmin=(p.c1-p.s1)/2,dmax=(p.c0-p.s0)/2,emax=(p.c1+p.s1)/2;
 I Xlo=max<I>(f.X0+I(dmin*G)-3,0),Xhi=min<I>(f.X1+I(emax*G)+3,N-1),Ylo=max<I>(f.Y0-I(dmax*G)-3,0),Yhi=min<I>(f.Y1+I(emax*G)+3,N-1);
 int a0=seg(Ylo),a1=seg(Yhi),jm=seg(Xlo),jM=seg(Xhi);double up[258],down[258];for(int j=jm;j<=jM+1;j++)up[j]=down[j]=0;
 const double v2=f.zX*p.s1+f.zY+.5,vt=f.zX+f.zY*p.s1+.5,q8=dt*dt/8;double tv=0;
 const double top=double(f.X1)+p.r1*(G/2),bot=double(f.X0)+p.r0*(G/2);
 // The edge runs down to the left as the row number grows. In row a it stays between xl and xh. It passes the upper end
 // of the row between xl of this row and xh of the next row. jl and jh are the cells of xl and xh.
 auto high=[&](double y){return min(Xhi,I(top-y*(y>=0?p.t0:p.t1))+3);};
 I xh=high(double(max(K[a0],Ylo)-f.Y1));int jh=xh<0?-1:seg(xh);
 for(int a=a0;a<=a1;a++){
  double yb=double(min(K[a+1],Yhi)-f.Y0);I xl=max(Xlo,I(bot-yb*(yb>=0?p.t1:p.t0))-3);
  I xn=a<a1?high(double(K[a+1]-f.Y1)):0;int jn=jh;if(a<a1){if(xn<0)jn=-1;else while(K[jn]>xn)jn--;}
  if(xh>=xl){int jl=jh;while(K[jl]>xl)jl--;const double*r=&densD[size_t(a)*nk];
   for(int j=jl;j<=jh;j++){lo=min(lo,r[j]);hi=max(hi,r[j]);if(j>jl){double J=r[j]-r[j-1];if(J>0)up[j]=max(up[j],J);else down[j]=max(down[j],-J);}}
   if(a<a1&&xn>=xl){double P=0,M_=0;for(int j=jl;j<=jn;j++){double J=r[j+nk]-r[j];if(J>P)P=J;else if(-J>M_)M_=-J;}
    EY+=P*p.t1*f.dY*f.dY/8;double J=max(P,M_);ET+=J*(vt*vt*p.t1+vt*v2)*q8;tv+=J;}}
  xh=xn;jh=jn;}
 for(int j=jm+1;j<=jM;j++)if(up[j]>0||down[j]>0){
  double k=double(K[j]),mL=(k-double(f.X0))*g-dmin+4e-9,mR=(double(f.X1)-k)*g+emax+4e-9;if(mL<=0||mR<=0)continue;
  double m=min(min(f.dX*f.dX/8,p.s1*f.dX/4),min(mL,mR)*min(mL,mR)/2);EX+=up[j]*m/p.t0;
  double w=max(fabs(f.q0+.5-k*g),fabs(f.q1+.5-k*g)),v1=min(w*p.c0/p.t0+f.zY*p.s1+p.t1/4,vt);
  ET+=(up[j]*(v1*v1/p.t0+v1*v2)+down[j]*v2*v2*p.t1/4)*q8;tv+=max(up[j],down[j]);}
 ET+=q8*2*p.t1*tv/8;}
static void curvature(const Box&b,const Slope&p,double*E){
 E[0]=E[1]=E[2]=0;I a=p.t[0],e=p.t[1];
 I x0=min(lower(b.x.a,a),lower(b.x.a,e)),x1=max(upper(b.x.b,a),upper(b.x.b,e)),y0=min(lower(b.y.a,a),lower(b.y.a,e)),y1=max(upper(b.y.b,a),upper(b.y.b,e));
 if(!a){E[0]=4*localMax[size_t(seg(min(max<I>(y0,0),N-1)))*nk+seg(min(max<I>(x0,0),N-1))]*p.t1;return;}
 const double g=1e-9,f=1e-9/double(FINE),dx=double(max(upper(b.x.b,a)-lower(b.x.a,a),upper(b.x.b,e)-lower(b.x.a,e)))*g,dy=double(max(upper(b.y.b,a)-lower(b.y.a,a),upper(b.y.b,e)-lower(b.y.a,e)))*g;
 const double qx0=double(b.x.a.q)*f,qx1=double(b.x.b.q)*f,qy0=double(b.y.a.q)*f,qy1=double(b.y.b.q)*f,L=double(N)*g;
 const double zx=max(fabs(double(b.x.a.z)),fabs(double(b.x.b.z)))*f,zy=max(fabs(double(b.y.a.z)),fabs(double(b.y.b.z)))*f,dt=p.t1-p.t0;
 double lo=1e9,hi=0;
 rightEdge({x0,x1,y0,y1,qx0,qx1,zx,zy,dx,dy},p,dt,E[1],E[2],E[0],lo,hi);                       // right
 rightEdge({y0,y1,N-x1,N-x0,qy0,qy1,zy,zx,dy,dx},p,dt,E[2],E[1],E[0],lo,hi);                   // top
 rightEdge({N-x1,N-x0,N-y1,N-y0,L-qx1,L-qx0,zx,zy,dx,dy},p,dt,E[1],E[2],E[0],lo,hi);           // left
 rightEdge({N-y1,N-y0,x0,x1,L-qy1,L-qy0,zy,zx,dy,dx},p,dt,E[2],E[1],E[0],lo,hi);               // bottom
 E[0]+=dt*dt/8*1.4143*(zx+zy)*(hi-lo);}

// The eight corners of a box are numbered by (end of the slopes, end of x, end of y), y being the last bit.
// Chords gives lower bounds at the corners for both ends of the chord in the lines of one direction.
// Entries 0-3 are for the end in the positive direction, entries 4-7 for the other end after a reflection.
struct Chords{
 V8 q,c1,t,c2,e0,th,tl,sh,sl,X,Z,ur,vr;I xlo[2],xhi[2],zlo[2],zhi[2],qmin,qmax,from,to;bool vertical,zero;double lost;
 void set(const Band&A,const Band&B,const Slope&p,bool v){
  vertical=v;zero=!p.t[0];const Axis z[2]={B.a,B.b};from=qmin=I(1)<<62;to=qmax=-from;lost=0;
  for(int j=0;j<2;j++){
   I zu=coarseUp(z[j].z),zd=coarseDown(z[j].z),qu=coarseUp(z[j].q),qd=coarseDown(z[j].q),cp=curve(zu,p.square),cn=curve(-zd,p.square);
   lost=max(lost,double(max(cp,cn)));qmin=min(qmin,qd);qmax=max(qmax,qu);
   for(int i=0;i<2;i++){int m=2*i+j,n=m+4;I y0=lower(z[j],p.t[i]),y1=upper(z[j],p.t[i]);from=min(from,y0-p.reach);to=max(to,y1+p.reach);
    q[m]=y0;q[n]=-y1;c1[m]=p.half[i]-cp;c1[n]=p.half[i]-cn;t[m]=t[n]=p.t[i];
    c2[m]=p.w[i]-zu;c2[n]=p.w[i]+zd;e0[m]=H-qu;e0[n]=H+qd;
    th[m]=th[n]=p.tangent[i]>>S;tl[m]=tl[n]=p.tangent[i]&((I(1)<<S)-1);sh[m]=sh[n]=p.secant[i]>>S;sl[m]=sl[n]=p.secant[i]&((I(1)<<S)-1);}}
  for(int i=0;i<2;i++){
   for(int k=0;k<2;k++)for(int j=0;j<2;j++){int m=i*4+(v?2*j+k:2*k+j),r=2*i+j,l=r+4;const Axis&x=k?A.b:A.a;
    X[m]=lower(x,p.t[i]);Z[m]=upper(x,p.t[i]);ur[m]=v?l:r;vr[m]=v?r:l;}
   xlo[i]=min(X[4*i],X[4*i+3]);xhi[i]=max(X[4*i],X[4*i+3]);zlo[i]=min(Z[4*i],Z[4*i+3]);zhi[i]=max(Z[4*i],Z[4*i+3]);}}
 // Line at height y. The result is the smaller of the two cuts. which: a set bit means the first cut.
 inline V8 ends(I y,I&umin,I&umax,I&vmin,I&vmax,int&which)const{
  V8 h=V8{1,1,1,1,-1,-1,-1,-1}*y,one=c1+(((q-h)*t)>>24),e=e0+h,pos=e>=0,mh=pos?th:sh,ml=pos?tl:sl,two=c2+e*mh+((e*ml)>>S),w=one<two;
  which=0;for(int k=0;k<8;k++)which|=int(w[k]&1)<<k;
  V8 r=w?one:two,o=pick(r,V8{1,0,3,2,5,4,7,6}),mn=vmin8(r,o),mx=vmax8(r,o);int R=vertical?4:0,L=4-R;
  umin=min(xlo[0]+mn[R],xlo[1]+mn[R+2]);umax=max(xhi[0]+mx[R],xhi[1]+mx[R+2]);
  vmin=min(zlo[0]-mx[L],zlo[1]-mx[L+2]);vmax=max(zhi[0]-mn[L],zhi[1]-mn[L+2]);return r;}
};

// ---- the bound for one box -----------------------------------------------------------------------------
struct Line{int16_t h;bool vertical;};
struct Row{int h,j0,j1,j2,j3;double el,er;I vmin,vmax,umin,umax;V8 u,v;};
struct Level{V8 base;vector<Line> open;V8 area;bool known=false;};      // bound from the settled lines, and the lines that remain
struct Work{I areas=0;Level level[DEEP+4];Row rows[2048];V8 maybe[256];int nr=0,nm=0,deepest=0;double share[3],lack=0;I boxes=0;};
static vector<Line> everyLine;
constexpr double BIG=.2,SHARE=3;   // a box with a larger curvature loss is halved at once; weight of that loss in the choice of the side

// Cut the density above a level into nested blocks [l,r] of constant height d.
template<class F>static void blocks(const I*r,int a,int b,I level,F f){
 if(a>=b)return;
 int j=a;for(int i=a+1;i<b;i++)if(r[i]<r[j])j=i;I x=r[j];if(x>level)f(K[a],K[b],x-level);blocks(r,a,j,x,f);blocks(r,j+1,b,x,f);}
static inline bool fits(I d,I length){return W(d)*length<W(1)<<61;}
static inline void put(Work&w,V8&sum,V8 a){if(least(a)>=0)sum+=a;else if(most(a)>0&&w.nm<256)w.maybe[w.nm++]=a;}

// True if the box is proved. Otherwise next holds what its halves can reuse.
static bool enough(Work&w,const Box&b,const Slope&p,Level&now,Level&next){
 w.boxes++;w.nr=w.nm=0;double E[3]={0,0,0};I need=target;
 if(hasArea){curvature(b,p,E);double e=E[0]+E[1]+E[2];
  if(e>BIG){next.base=now.base;next.open=now.open;for(int d=0;d<3;d++)w.share[d]=E[d];w.lack=0;return false;}
  need+=I(e*(1+1e-9)*1e18)+1000;
  if(!now.known){now.known=true;for(int i=0;i<8;i++){const Axis&x=i&2?b.x.b:b.x.a,&y=i&1?b.y.b:b.y.a;int k=i>>2;now.area[i]=areaAt(lower(x,p.t[k]),lower(y,p.t[k]),p.dir[k]);w.areas++;}}}
 Chords C[2];C[0].set(b.x,b.y,p,false);C[1].set(b.y,b.x,p,true);
 V8 keep=now.base,sum=all(0);next.open.clear();U mask[2][MW];double bent=0;
 for(int o=0;o<2;o++){int lo=seg(min(max<I>(0,C[1-o].from-2),N-1)),hi=seg(max<I>(0,min(N-1,C[1-o].to+2)));
  for(int k=0;k<MW;k++){int l=max(lo-64*k,0),h=min(hi-64*k,63);mask[o][k]=l>h?0:((h==63?~U(0):((U(1)<<(h+1))-1))&~((U(1)<<l)-1));}}
 for(Line ln:now.open){
  const Chords&c=C[ln.vertical];int h=ln.h;I y=Y[h];if(y<c.from||y>c.to)continue;                       // out of reach
  const U*bt=&bits[size_t(h)*MW],*mk=mask[ln.vertical];U any=0;for(int k=0;k<MW;k++)any|=bt[k]&mk[k];if(!any)continue;
  if(c.zero&&(c.qmax>y+H||c.qmin<y-H)){next.open.push_back(ln);continue;}
  I umin,umax,vmin,vmax;int which;V8 r8=c.ends(y,umin,umax,vmin,vmax,which);if(umax<=vmin){next.open.push_back(ln);continue;}
  // u and v are the ends of the chord at the eight corners.
  V8 u=c.X+pick(r8,c.ur),v=c.Z-pick(r8,c.vr);bool wall=vmin<0||umax>N;
  if(wall){u=vmin8(u,all(N));v=vmax8(v,all(0));umin=least(u);umax=most(u);vmin=least(v);vmax=most(v);if(umax<=vmin){next.open.push_back(ln);continue;}}
  const I*r=&rho[size_t(h)*nk],*m=&cum[size_t(h)*(nk+1)];auto left=[&](I x,int j){return m[j]+r[j]*(x-K[j]);};  // weight left of x
  if(vmax>=umin){next.open.push_back(ln);w.rows[w.nr++]={h,-1,0,0,0,0,0,vmin,vmax,umin,umax,u,v};continue;}
  // The part from vmax to umin is covered in the whole box. Beyond it the smallest density counts.
  int j0=seg(vmin),j2=seg(umin-(umin==N)),j3=j2,jv=j0;while(K[j3+1]<umax)j3++;while(K[jv+1]<=vmax)jv++;int j1=jv-(K[jv]==vmax&&jv>j0);
  I dl=r[j0],dr=r[j2];bool uneven=false;for(int j=j0+1;j<=j1;j++){uneven|=r[j]!=dl;dl=min(dl,r[j]);}for(int j=j2+1;j<=j3;j++){uneven|=r[j]!=dr;dr=min(dr,r[j]);}
  V8 a=left(umin,j2)-left(vmax,jv)+dr*(u-umin)+dl*(vmax-v);
  if(uneven){sum+=a;next.open.push_back(ln);w.rows[w.nr++]={h,j0,j1,j2,j3,0,0,vmin,vmax,umin,umax,u,v};continue;}
  // A line is settled when a smaller box can hardly give more for it. That holds if either end uses one cut.
  int fr=c.vertical?which>>4:which&15,fl=c.vertical?which&15:which>>4;double loss=0;bool settled=!wall;
  for(int side=0;side<2&&settled;side++){int f=side?fl:fr;double gain=2*c.lost;
   if(f==0)gain+=p.bend*double(max(max(abs(H+y-c.qmin),abs(H-y+c.qmax)),max(abs(H+y-c.qmax),abs(H-y+c.qmin))));else if(f!=15)settled=false;
   if(gain>1e8)settled=false;if(!settled)break;I g=I(gain)+1;
   if(side){I e=max<I>(0,vmin-g);loss+=double(dl)*double(g)+double(left(vmin,j0)-left(e,seg(e)));}
   else{I e=min(N-1,umax+g),f0=min(N-1,umax);loss+=double(dr)*double(g)+double(left(e,seg(e))-left(f0,seg(f0)));}}
  if(settled)bent+=min(loss,1e16);
  if(settled&&loss<=2e12)keep+=a;else{sum+=a;next.open.push_back(ln);}}
 next.base=keep;sum+=keep;if(hasArea)sum+=now.area-(need-target);
#ifdef PROBE
 PROBE(b,p,sum);
#endif
 if(least(sum)>=target)return true;
 // What the uneven parts can still add.
 double more=0;
 for(int q=0;q<w.nr;q++){Row&R=w.rows[q];const I*r=&rho[size_t(R.h)*nk],*m=&cum[size_t(R.h)*(nk+1)];
  auto left=[&](I x,int j){return m[j]+r[j]*(x-K[j]);};auto low=[&](int a,int e){I z=r[a];for(int j=a+1;j<=e;j++)z=min(z,r[j]);return z;};
  if(R.j0>=0){if(R.j1>R.j0)R.el=double(left(R.vmax,R.j1)-left(R.vmin,R.j0)-low(R.j0,R.j1)*(R.vmax-R.vmin));
   if(R.j3>R.j2)R.er=double(left(R.umax,R.j3)-left(R.umin,R.j2)-low(R.j2,R.j3)*(R.umax-R.umin));more+=R.el+R.er;}
  else{R.el=double(left(R.umax,seg(R.umax-1))-left(R.vmin,seg(R.vmin)));more+=R.el;}}
 // On failure: share the uncertain weight among slope, x and y. The largest share is halved next.
 auto fail=[&](I m){
  double P[3]={bent,0,0};
  auto add=[&](V8 u,double e,I range){if(range<=0||e<=0)return;static const V8 other[3]={{4,5,6,7,0,1,2,3},{2,3,0,1,6,7,4,5},{1,0,3,2,5,4,7,6}};
   double f=e/double(range)/8;for(int d=0;d<3;d++){V8 z=u-pick(u,other[d]);z=z<0?-z:z;I t=0;for(int k=0;k<8;k++)t+=z[k];P[d]+=f*double(t);}};
  for(int q=0;q<w.nr;q++){Row&R=w.rows[q];if(R.j0>=0){add(R.v,R.el,R.vmax-R.vmin);add(R.u,R.er,R.umax-R.umin);}else{add(R.u,R.el,R.umax-R.vmin);add(R.v,R.el,R.umax-R.vmin);}}
  for(int d=1;d<3;d++){const Band&e=d==1?b.x:b.y;I lo=min(lower(e.a,p.t[0]),lower(e.a,p.t[1])); // centres too close to a wall
   if(lo<p.reach){I wide=max(upper(e.b,p.t[0])-lower(e.a,p.t[0]),upper(e.b,p.t[1])-lower(e.a,p.t[1]));
    P[0]+=double(G)*double(p.reach-p.nearest);P[d]+=double(G)*double(min(wide,p.reach-lo));}}
  for(int d=0;d<3;d++)w.share[d]=P[d]+SHARE*E[d]*1e18;
  w.lack=double(target-m);return false;};
 if(double(least(sum))+more<double(target))return fail(least(sum));
 for(int q=0;q<w.nr;q++){Row&R=w.rows[q];const I*r=&rho[size_t(R.h)*nk];
  if(R.j0>=0){
   if(R.j1>R.j0)blocks(r,R.j0,R.j1+1,*min_element(r+R.j0,r+R.j1+1),[&](I l,I e,I d){if(fits(d,R.vmax-R.vmin))put(w,sum,d*(min(e,R.vmax)-vmax8(all(l),R.v)));});
   if(R.j3>R.j2)blocks(r,R.j2,R.j3+1,*min_element(r+R.j2,r+R.j3+1),[&](I l,I e,I d){if(fits(d,R.umax-R.umin))put(w,sum,d*(vmin8(all(e),R.u)-max(l,R.umin)));});}
  else{I length=max(R.umax,R.vmax)-min(R.umin,R.vmin);
   blocks(r,seg(R.vmin),seg(R.umax-1)+1,0,[&](I l,I e,I d){if(fits(d,length))put(w,sum,d*(vmin8(all(e),R.u)-vmax8(all(l),R.v)));});}}
 // Give up early if some average over corners stays below the target with every positive part added.
 {const V8 across={7,6,5,4,3,2,1,0};V8 one=sum,two=(sum>>1)+(pick(sum,across)>>1);I avg=0;for(int k=0;k<4;k++)avg+=two[k]>>2;
  for(int j=0;j<w.nm;j++){V8 a=w.maybe[j];one+=vmax8(a,all(0));a=(a>>1)+(pick(a,across)>>1);two+=vmax8(a,all(0));avg+=max<I>((a[0]>>2)+(a[1]>>2)+(a[2]>>2)+(a[3]>>2),0);}
  if(min(least(one),min(least(two),avg)+1000)<target)return fail(least(sum));}
 I m=least(sum);
 while(m<target&&w.nm){int k=0,at=-1;for(int i=1;i<8;i++)if(sum[i]<sum[k])k=i;
  for(int j=0;j<w.nm;j++){if(sum[k]+w.maybe[j][k]<=m)continue;I a=least(sum+w.maybe[j]);if(a>m){m=a;at=j;}}
  if(at<0)break;sum+=w.maybe[at];w.maybe[at]=w.maybe[--w.nm];}
#ifdef PROBE
 PROBE(b,p,sum);
#endif
 return m>=target?true:fail(m);}

// ---- halving -------------------------------------------------------------------------------------------
// Values at the corners of half s of a box along direction d (0 slope, 1 x, 2 y).
static inline V8 part(V8 a,int d,int s){
 static const V8 L[3]={{0,1,2,3,0,1,2,3},{0,1,0,1,4,5,4,5},{0,0,2,2,4,4,6,6}},R[3]={{4,5,6,7,4,5,6,7},{2,3,2,3,6,7,6,7},{1,1,3,3,5,5,7,7}};
 static const V8 high[3]={{0,0,0,0,-1,-1,-1,-1},{0,0,-1,-1,0,0,-1,-1},{0,-1,0,-1,0,-1,0,-1}};
 V8 l=pick(a,L[d]),r=pick(a,R[d]),m=(l+r)>>1;return s?(high[d]?r:m):(high[d]?m:l);}

// Move the lower ends of a box up to the wall bound. 0: no centre is possible, 1: unchanged, 2: changed.
static int trim(Box&b,const Slope&p,bool force){
 I a=p.t[0],e=p.t[1];int res=1;
 for(Band*r:{&b.x,&b.y}){
  Axis n=r->a;if(e<=MOV){if(n.q==H*FINE)n.z=max(n.z,p.cut*FINE);}else if(!n.z&&!r->b.z)n.q=max(n.q,p.nearest*FINE);
  if((n.q!=r->a.q||n.z!=r->a.z)&&(force||(lower(n,e)-lower(r->a,e))*8>=upper(r->b,e)-lower(r->a,e))){r->a=n;res=2;}
  auto width=[&](I t){return W(r->b.q-r->a.q)*D+W(r->b.z-r->a.z)*t;};W g0=width(a),g1=width(e);
  if((g0<=0&&g1<0)||(g0<0&&g1<=0))return 0;
  if(g0<0||g1<0){r->a.z=min(r->a.z,r->b.z);res=2;assert(width(a)>=0&&width(e)>=0);}
  if(max(upper(r->b,a),upper(r->b,e))<p.nearest)return 0;}
 return res;}

// fresh: nothing is reused from a larger box.
static bool prove(Work&w,Box b,const Slope&p,bool fresh,I&left){
 int s=trim(b,p,fresh);if(!s)return true;Level&now=w.level[b.depth],&next=w.level[b.depth+1];
 if(fresh||s==2){now.base=all(0);now.open=everyLine;}
 if(s==2||b.depth==0)now.known=false;
 w.deepest=max(w.deepest,b.depth);if(enough(w,b,p,now,next))return true;
 I a=p.t[0],e=p.t[1];if(b.depth>=DEEP||e-a<=1||--left<=0)return false;
 // Which direction is halved: the largest share of the uncertain weight, or else the longest side.
 int d;const double*q=w.share;
 if(b.depth<45&&(q[0]+q[1]+q[2])*3>=w.lack)d=q[0]>=max(q[1],q[2])?0:q[1]>=q[2]?1:2;
 else{auto size=[](const Band&r){return (double(r.b.q-r.a.q)+fabs(double(r.b.z-r.a.z))/8)/double(FINE);};double wx=size(b.x),wy=size(b.y),wt=double(e-a)*G/D;
  if(a>=D/16)wt*=1+double(D)/double(4*a);
  d=wt>=max(wx,wy)?0:wx>wy?1:2;}
 V8 base=next.base;vector<Line> open=next.open;V8 area=now.area,mid=all(0);bool known=hasArea&&now.known;
 if(known){int bit=4>>d;Dir half=d==0?Dir((a+e)/2):Dir(0);Axis mx={(b.x.a.q+b.x.b.q)>>1,(b.x.a.z+b.x.b.z)>>1},my={(b.y.a.q+b.y.b.q)>>1,(b.y.a.z+b.y.b.z)>>1};
  for(int i=0;i<8;i++)if(!(i&bit)){const Axis&x=d==1?mx:i&2?b.x.b:b.x.a,&y=d==2?my:i&1?b.y.b:b.y.a;const Dir&q=d==0?half:p.dir[i>>2];mid[i]=mid[i|bit]=areaAt(lower(x,q.t),lower(y,q.t),q);w.areas++;}}
 // The halves share the exact middle, or they start afresh when the middle is rounded.
 for(int half=0;half<2;half++){Box c=b;c.depth++;next.base=part(base,d,half);next.open=open;next.known=known;if(known)for(int i=0;i<8;i++)next.area[i]=((i>>(2-d))&1)==half?area[i]:mid[i];bool ok;
  if(d==0){I m=(a+e)/2;ok=prove(w,c,half?Slope(m,e):Slope(a,m),(a+e)&1,left);}
  else{Band Box::*side=d==1?&Box::x:&Box::y;Band r=b.*side;Axis m={(r.a.q+r.b.q)>>1,(r.a.z+r.b.z)>>1};
   (half?(c.*side).a:(c.*side).b)=m;ok=prove(w,c,p,((r.a.q+r.b.q)|(r.a.z+r.b.z))&1,left);}
  if(!ok)return false;}
 return true;}

// ---- reading and covering ------------------------------------------------------------------------------
static bool readWitness(const char*name,W&cost){
 ifstream in(name);I scale;if(!(in>>scale>>N>>T>>nk>>nh)||scale!=G)return false;
 assert(N>4*G&&N<=40*G&&N%2==0&&T>0&&T<=2*G&&nh>=0&&nh<=1024&&nk>0&&nk<=64*MW);target=T*G;
 Y.resize(nh);K.resize(nk+1);for(I&x:K)if(!(in>>x))return false;for(I&x:Y)if(!(in>>x))return false;
 for(int i=0;i<nh;i++)assert(Y[i]>=0&&Y[i]<=N&&Y[i]+Y[nh-1-i]==N&&(!i||Y[i]>Y[i-1]));
 assert(K[0]==0&&K[nk]==N);for(int j=0;j<=nk;j++)assert(K[j]+K[nk-j]==N&&(!j||K[j]>K[j-1]));
 // Cells: folded table with row <= column. Lines: folded table of heights and segments.
 int hk=(nk+1)/2;dens.assign(size_t(nk)*nk,0);densD.assign(size_t(nk)*nk,0);Fcum.assign(size_t(nk)*(nk+1),0);densMax=0;
 for(int i=0;i<hk;i++)for(int j=i;j<hk;j++){I x;if(!(in>>x)||x<0||x>64*D)return false;densMax=max(densMax,x);if(x)hasArea=true;
  for(int s:{i,nk-1-i})for(int t:{j,nk-1-j}){dens[size_t(s)*nk+t]=x;dens[size_t(t)*nk+s]=x;}}
 cost=0;W cells=0;for(int i=0;i<nk;i++){W m=0;for(int j=0;j<nk;j++){I x=dens[size_t(i)*nk+j];densD[size_t(i)*nk+j]=double(x)/D;m+=W(x)*(K[j+1]-K[j]);assert(m<W(1)<<61);Fcum[size_t(i)*(nk+1)+j+1]=I(m);}cells+=m*(K[i+1]-K[i]);}
 cost+=(cells+(W(D)*G-1))/(W(D)*G);areaError=I(W(densMax)*60*G/D)+1000;
 localMax.assign(size_t(nk)*nk,0);for(int i=0;i<nk;i++)for(int j=0;j<nk;j++){double m=0;for(int p=i;p<nk&&K[p]<K[i+1]+G;p++)for(int q=j;q<nk&&K[q]<K[j+1]+G;q++)m=max(m,densD[size_t(p)*nk+q]);
   for(int p=i;p>=0&&K[p+1]>K[i]-G;p--)for(int q=0;q<nk;q++)if(K[q]<K[j+1]+G&&K[q+1]>K[j]-G)m=max(m,densD[size_t(p)*nk+q]);for(int p=i;p<nk&&K[p]<K[i+1]+G;p++)for(int q=j;q>=0&&K[q+1]>K[j]-G;q--)m=max(m,densD[size_t(p)*nk+q]);localMax[size_t(i)*nk+j]=m;}
 rho.assign(size_t(nh)*nk,0);cum.assign(size_t(nh)*(nk+1),0);bits.assign(size_t(nh)*MW,0);
 for(int i=0;i<(nh+1)/2;i++)for(int j=0;j<hk;j++){I x;if(!(in>>x)||x<0||x>100*G)return false;
  for(int s:{i,nh-1-i})for(int t:{j,nk-1-j}){rho[size_t(s)*nk+t]=x;if(x)bits[size_t(s)*MW+t/64]|=U(1)<<(t%64);}}
 string extra;if(in>>extra)return false;
 for(int i=0;i<nh;i++){W m=0;for(int j=0;j<nk;j++){W q=W(rho[size_t(i)*nk+j])*(K[j+1]-K[j]);cost+=2*((q+G-1)/G);m+=q;assert(m<W(1)<<63);cum[size_t(i)*(nk+1)+j+1]=I(m);}}
 // No sum overflows: a unit square fits in a window of side 1.415, and the weight in such a window is below 2^63.
 constexpr I R=1415*(G/1000);vector<W> best(nh);
 for(int i=0;i<nh;i++)for(int j=0,k=0;k<nk;k++){while(K[k]-K[j+1]>=R)j++;const I*m=&cum[size_t(i)*(nk+1)];best[i]=max(best[i],W(m[k+1]-m[j]));}
 W lineMost=0,areaMost=0,run=0;for(int i=0,j=0;i<nh;i++){run+=best[i];while(Y[i]-Y[j]>R)run-=best[j++];lineMost=max(lineMost,2*run);}
 areaMost=0;for(int i=0;i<nk;i++)for(int j=0;j<nk;j++){W m=0;for(int p=i;p<nk&&K[p]-K[i+1]<R;p++){int q=j;while(q<nk&&K[q]-K[j+1]<R)q++;m+=W(Fcum[size_t(p)*(nk+1)+q]-Fcum[size_t(p)*(nk+1)+j])*(K[p+1]-K[p]);}areaMost=max(areaMost,m);}
 assert(lineMost+areaMost/D+(W(1)<<60)<(W(1)<<63));
 tab.resize((N>>KB)+2);for(int i=0,j=0;i<int(tab.size());i++){while(j+1<nk&&K[j+1]<=(I(i)<<KB))j++;tab[i]=j;}
 return true;}

struct Region{Band x,y;int k;};
static vector<Region> regions; static vector<Slope> slopes;
static void cover(){
 // Lines in order of weight, and the places where an edge of an upright square passes a line or a jump of the density.
 vector<int> id;auto mass=[](int i){return cum[size_t(i)*(nk+1)+nk];};for(int i=0;i<nh;i++)if(mass(i))id.push_back(i);
 stable_sort(id.begin(),id.end(),[&](int p,int q){return mass(p)>mass(q);});vector<pair<double,I>> heavy;
 for(int i:id){everyLine.push_back({int16_t(i),false});everyLine.push_back({int16_t(i),true});for(I y:{Y[i]-H,Y[i]+H})if(H<y&&y<N/2)heavy.push_back({-double(mass(i))/1e18,y});}
 for(int j=1;j<nk;j++){double m=0;for(int i=0;i<nk;i++)m+=fabs(densD[size_t(i)*nk+j]-densD[size_t(i)*nk+j-1])*double(K[i+1]-K[i])/G;if(m>0)for(I y:{K[j]-H,K[j]+H})if(H<y&&y<N/2)heavy.push_back({-m/8,y});}
 sort(heavy.begin(),heavy.end());vector<I> every={H,N/2};for(auto&q:heavy)every.push_back(q.second);sort(every.begin(),every.end());every.erase(unique(every.begin(),every.end()),every.end());
 I gap=G;for(size_t i=0;i+1<every.size();i++){gap=min(gap,every[i+1]-every[i]);assert(every[i+1]-every[i]<9*(G/20));}  // localMax needs short pieces
 vector<I> ends={0};{I st=16;assert(4*st*G<gap*D);for(I e=st;e<=D;){ends.push_back(e);e*=e<D/8192?8:2;}assert(ends.back()==D);}
 for(size_t k=0;k+1<ends.size();k++){I s0=ends[k],s1=ends[k+1];slopes.push_back(Slope(s0,s1));vector<I> cuts=every;
  if(s1>MOV||s1*2*G>gap*D){cuts={H,N/2};for(auto&q:heavy){I y=q.second;bool ok=true;for(I z:cuts)ok&=abs(z-y)*D>=2*min(s1,MOV)*G;if(ok)cuts.push_back(y);}sort(cuts.begin(),cuts.end());}
  I lean=H+cdiv(W(s1)*G,4*D);  // beyond a cut by lean*t no steep edge meets the line of that cut
  vector<Band> bands;
  for(size_t i=0;i+1<cuts.size();i++){I x=cuts[i]*FINE,y=cuts[i+1]*FINE,h=lean*FINE;assert(x<y);
   if(s1<=MOV&&W(2*s1)*lean<=W(cuts[i+1]-cuts[i])*D)for(Band q:{Band{{x,0},{x,h}},Band{{x,h},{y,-h}},Band{{y,-h},{y,0}}})bands.push_back(q);else bands.push_back({{x,0},{y,0}});}
  assert(cuts.front()==H&&cuts.back()==N/2);for(auto&x:bands)for(auto&y:bands)regions.push_back({x,y,int(k)});}
 assert(slopes.front().t[0]==0&&slopes.back().t[1]==D);}

#ifndef NO_MAIN
int main(int c,char**v){
 if(c<2||c>3){cerr<<"usage: check witness.txt [threads]\n";return 2;}int threads=c>2?atoi(v[2]):max(1u,thread::hardware_concurrency());assert(threads>=1&&threads<=1024);
 W cost;if(!readWitness(v[1],cost)){cerr<<"cannot read the witness\n";return 2;}cover();
 atomic<size_t> next{0};atomic<bool> failed{false};mutex lock;I done=0,boxes=0;int deepest=0;vector<thread> pool;
 auto job=[&]{
  Work*w=new Work;I mine=0;
  for(size_t j;!failed&&(j=next++)<regions.size();mine++){const Region&r=regions[j];I left=LIMIT;
   if(!prove(*w,{r.x,r.y,0},slopes[r.k],true,left)){failed=true;lock_guard<mutex> l(lock);cout<<"UNDECIDED region "<<j<<endl;}}
  lock_guard<mutex> l(lock);done+=mine;boxes+=w->boxes;deepest=max(deepest,w->deepest);delete w;};
 if(threads==1)job();else for(int i=0;i<threads;i++)pool.emplace_back(job);
 for(auto&t:pool)t.join();
 if(failed)return 1;assert(done==I(regions.size()));
 cout<<"PASS side "<<N<<"/"<<G<<" T "<<T<<" weight "<<double(cost)/1e9<<" regions "<<done<<" boxes "<<boxes<<" depth "<<deepest<<endl;}
#endif
