// Search for the division into boxes (not needed for the check). Floating point.
//
//   g++ -O3 -march=native -ffp-contract=off -std=c++17 find_tree.cpp -o find_tree -lpthread
//   TREE=tree58.bin ./find_tree data58.txt threads threshold
//
// With COLLECT=1 and a file name as fifth argument it lists places where a tile claims less than the threshold.
// Lower bound for the weight claimed by every tilted unit square inside the open square (0,k)^2, weights on directional selectors.
// Usage: cover data.txt threads [threshold]      data: see conv.py
// Method: boxes in (lx,ly,t), t = tan(angle) in (0,1]; the ends of every claimed interval are, up to a stated correction, concave (right end) and convex (left end)
// in each of the three variables separately, so the lower bound built from them is smallest at one of the 8 corners of a box.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <vector>
#include <algorithm>
#include <thread>
#include <atomic>
#include <mutex>
#include <chrono>
#include <array>
#include <string>
using namespace std; typedef double D; typedef D V __attribute__((vector_size(64))); typedef long long L;
static inline V vmin(V a,V b){return a<b?a:b;} static inline V vmax(V a,V b){return a>b?a:b;} static inline V S(D x){return V{x,x,x,x,x,x,x,x};}
static inline bool any(__typeof__(V{}<V{}) a){for(int i=0;i<8;i++)if(a[i])return true;return false;}
static inline D sum(V a){D s=0;for(int i=0;i<8;i++)s+=a[i];return s;} static inline D mn(V a){D s=a[0];for(int i=1;i<8;i++)s=min(s,a[i]);return s;} static inline D mx(V a){D s=a[0];for(int i=1;i<8;i++)s=max(s,a[i]);return s;}
static const int NR=7; static const D RA[NR]={8,4,2,1,1,1,1},RB[NR]={1,1,1,1,2,4,8}; // rays (a,b) from flat to steep
struct Sg{int j;D w;}; struct Ly{D a,b,w;}; struct FT{bool zero;D G[2][NR+2];vector<Sg> s;vector<Ly> y;D a0,b0,W;}; struct Rw{int hi;D h;vector<FT> f;};
static int K,U; static vector<int> XBi; static vector<D> XB; static vector<Rw> rows; static D theta; static D dens;
struct Chart{D a0,b0,a1,b1;bool near;int ai;}; // coordinate = (1-l)(a0+b0 t)+l(a1+b1 t); near: a0=a1=ai/U
struct Box{int cx,cy;D x0,x1,y0,y1,t0,t1;};
static vector<Chart> ch;
struct TC{V t,sq,R;V H[2][NR];V fa,fb,sa,sb;int fc,sc;D ef,er[NR];D pq[2];}; // constants of the two turns
static void cone(D a,D b,int c,D&al,D&be){D p0=c?RA[c-1]:1,p1=c?RB[c-1]:0,q0=c<NR?RA[c]:0,q1=c<NR?RB[c]:1,det=p0*q1-p1*q0;al=(a*q1-b*q0)/det;be=(p0*b-p1*a)/det;}
// A box hands on to its two halves only the pieces that are partly claimed in it. Pieces claimed over their full length at all 8 corners are so in the
// whole box and go into a constant. Leaving a piece out can only lower the sum.
struct Act{int g;const Rw*rw;const FT*f;int s0,s1;};struct Lst{vector<Act> a;vector<Ly> s;D base=0;};
static D bound(const Box&B,D*ls,const Lst*in,Lst&out){const Chart&cx=ch[B.cx],&cy=ch[B.cy];TC c;D te[2]={B.t0,B.t1},d=B.t1-B.t0;V lx={B.x0,B.x1,B.x0,B.x1,B.x0,B.x1,B.x0,B.x1},ly={B.y0,B.y0,B.y1,B.y1,B.y0,B.y0,B.y1,B.y1};c.t=V{te[0],te[0],te[0],te[0],te[1],te[1],te[1],te[1]};
 D tm=(B.t0+B.t1)/2;int fc=0;while(fc<NR&&RB[fc]<tm*RA[fc])fc++;int sc=0;while(sc<NR&&RB[sc]*tm<RA[sc])sc++;c.fc=fc;c.sc=sc;
 for(int e=0;e<2;e++){D t=te[e],q=sqrt(1+t*t);D al,be,al2,be2;cone(1,t,fc,al,be);cone(t,1,sc,al2,be2);for(int i=0;i<4;i++){int p=4*e+i;c.sq[p]=q/2;c.R[p]=(1+t)/(2*q);c.fa[p]=al;c.fb[p]=be;c.sa[p]=al2;c.sb[p]=be2;for(int r=0;r<NR;r++){D a=RA[r],b=RB[r];c.H[0][r][p]=(fabs(a+b*t)+fabs(b-a*t))/(2*q*a);c.H[1][r][p]=(fabs(b+a*t)+fabs(a-b*t))/(2*q*a);}}}
 D bmax=max(fabs(cy.b0),fabs(cy.b1)),bmx=max(fabs(cx.b0),fabs(cx.b1));D mt=min(2*B.t1,.65);for(int r=0;r<NR;r++)c.er[r]=d*d/8*mt*sqrt((RA[r]*RA[r]+RB[r]*RB[r])/2)/RA[r];
 V X0=(1-lx)*(cx.a0+cx.b0*c.t)+lx*(cx.a1+cx.b1*c.t),Y0=(1-ly)*(cy.a0+cy.b0*c.t)+ly*(cy.a1+cy.b1*c.t);
 V Xa=(1-lx)*cx.a0+lx*cx.a1,Xb=(1-lx)*cx.b0+lx*cx.b1,Ya=(1-ly)*cy.a0+ly*cy.a1,Yb=(1-ly)*cy.b0+ly*cy.b1; // value at t=0 and slope
 bool z=B.t0==0;out.a.clear();out.s.clear();out.base=in?in->base:0;V acc=S(out.base);size_t ip=0;ls[0]=ls[1]=ls[2]=0;D hk=K/2.;D invt1=1/B.t1;V gg=z?V{0,0,0,0,c.sq[4]-.5,c.sq[4]-.5,c.sq[4]-.5,c.sq[4]-.5}*invt1:S(0);D s1=c.sq[4];
 for(int g=0;g<8;g++){size_t i0=ip;if(in){while(ip<in->a.size()&&in->a[ip].g==g)ip++;if(ip==i0)continue;}
  V X=X0,Y=Y0,xa=Xa,ya=Ya,yb=Yb;int type=0;D bs=bmax;const Chart*cr=&cy;bool fl=false;if(g&4){X=Y0;Y=X0;ya=Xa;yb=Xb;type^=1;bs=bmx;cr=&cx;}if(g&1){X=K-X;type^=1;}if(g&2){Y=K-Y;ya=K-ya;yb=-yb;type^=1;fl=true;}
  D ymin=mn(Y),ymax=mx(Y),xmin=mn(X),xmax=mx(X),Rm=max(c.R[0],c.R[4]);if(ymin-Rm>hk||xmin-Rm>hk)continue;
  const V*H1=c.H[type],*H2=c.H[1-type];D ef=d*d/8*(.5+2*bs);int fq=type,sq=1-type; // the flat normal lies in quadrant fq (0: first), the steep one in quadrant sq
  D sf=fq==0?-1:1,ss=sq==0?-1:1;D yan=mn(ya),yax=mx(ya);int ali=0;if(z&&cr->near)ali=fl?K*U-cr->ai:cr->ai;
  D h=0;V dh=S(0),met=S(0),fbase=S(0);int st=0;
  auto row=[&](const Rw&rw)->bool{h=rw.h;if(h<ymin-Rm-1e-9||h>ymax+Rm+1e-9)return false;dh=h-Y;met=c.R-(dh>0?dh:-dh);
   st=0;if(z){if(cr->near){int q=2*(rw.hi-ali);if(q==U)st=1;else if(q==-U)st=2;else if(q>U||q<-U)return false;}else{D m=h-(yan+yax)/2;if(m>.5||m<-.5)return false;}}
   if(z){if(st==0)met=S(1e3);else{D r=(c.R[4]-.5)*invt1;V mm=V{.5,.5,.5,.5,r,r,r,r};met=st==1?mm+yb:mm-yb;}}
   // concave in each variable: if it is not negative at the corners, the line meets the tile everywhere in the box
   if(mn(met)>=0)met=S(1e3);else met*=z?16:max(64.,16*invt1);
   fbase=sf*dh*c.t; // flat: centre = sf*(dh t + f)
return true;};
  auto fun=[&](const Rw&rw,const FT&f,const Ly*p0,const Ly*p1){if(f.a0>xmax+Rm||f.b0<xmin-Rm)return;V sv1=S(1e9),sv2=S(-1e9);D se1=0,se2=0;
    const D*F1=f.G[0],*F2=f.G[1];V hi=c.R,lo=-c.R;
    {const D*G=f.G[fq];V m=fbase+sf*(G[fc]*c.fa+G[fc+1]*c.fb);hi=vmin(hi,m+c.sq-ef);lo=vmax(lo,m-c.sq+ef);}
    {const D*G=f.G[sq];if(!z){V ph=G[sc]*c.sa+G[sc+1]*c.sb;V m=ss*(dh+ph)/c.t,w=c.sq/c.t;// second differences: 2 (A+sq)/t^3
       D p=ph[0]-(ph[4]-ph[0])/d*B.t0;D A1=ss>0?p+h-yan:-p-h+yax,A2=ss>0?-p-h+yax:p+h-yan;D k3=d*d/4/(B.t0*B.t0*B.t0);D e1=max(0.,A1+s1)*k3,e2=max(0.,A2+s1)*k3;sv1=m+w-e1;sv2=m-w+e2;se1=e1;se2=e2;hi=vmin(hi,sv1);lo=vmax(lo,sv2);}
      else{D q=G[sc+1]*c.sb[4]*invt1; // t<=1/8: f(t,1)=t F(1,8); here sc=NR: cone between (1,8) and the axis: value = al*F(1,8)
       q=(G[sc]*c.sa[4]+G[sc+1]*c.sb[4])*invt1;V m=ss*(q-yb);if(st==0){hi=vmin(hi,m+(.5+ss*(h-ya))*invt1);lo=vmax(lo,m-(.5-ss*(h-ya))*invt1);}
       else{bool top=st==1;if((ss<0)==top)hi=vmin(hi,m+gg);else lo=vmax(lo,m-gg);}}}
    if(!f.zero)for(int r=0;r<NR;r++){D ia=1/RA[r],e=c.er[r];V m1=-(dh*RB[r]+F1[r+1])*ia,m2=(dh*RB[r]+F2[r+1])*ia;hi=vmin(hi,vmin(m1+H1[r],m2+H2[r])-e);lo=vmax(lo,vmax(m1-H1[r],m2-H2[r])+e);}
    if(!z){D e=0;if(se1>1e-7&&any(hi>=sv1))e+=se1;if(se2>1e-7&&any(lo<=sv2))e+=se2;ls[2]+=min(e,.3)*f.W*.5;}
    hi+=X;lo+=X;D rg=.5*(mx(hi)-mn(hi)+mx(lo)-mn(lo))+se1+se2+2*ef+2*c.er[6]+1e-9;int s0=out.s.size();for(const Ly*p=p0;p<p1;p++){const Ly&s=*p;V l=vmin(hi,S(s.b))-vmax(lo,S(s.a));if(!f.zero)l=vmin(l,met);D a=mn(l);if(a>=s.b-s.a){D q=s.w*(s.b-s.a);out.base+=q;acc+=S(q);continue;}D b=mx(l);if(z?(s.a<=xmax+Rm&&s.b>=xmin-Rm):b>-rg)out.s.push_back(s);D sm=sum(l);if(sm>0)acc+=s.w*l;if(a<0){if(b>0){D sev=s.w*min(b,-a),dx=fabs(l[1]+l[3]+l[5]+l[7]-l[0]-l[2]-l[4]-l[6]),dy=fabs(l[2]+l[3]+l[6]+l[7]-l[0]-l[1]-l[4]-l[5]),dt=fabs(l[4]+l[5]+l[6]+l[7]-l[0]-l[1]-l[2]-l[3]);if(g&4)swap(dx,dy),swap(dx,dy);D q=sev/(dx+dy+dt+1e-300);ls[0]+=q*dx;ls[1]+=q*dy;ls[2]+=q*dt;}}}
   if((int)out.s.size()>s0)out.a.push_back({g,&rw,&f,s0,(int)out.s.size()});};
  if(!in){for(auto&rw:rows)if(row(rw))for(auto&f:rw.f)fun(rw,f,f.y.data(),f.y.data()+f.y.size());}
  else{const Rw*last=0;bool ok=false;for(size_t i=i0;i<ip;i++){const Act&A=in->a[i];if(A.rw!=last){last=A.rw;ok=row(*A.rw);}if(ok)fun(*A.rw,*A.f,in->s.data()+A.s0,in->s.data()+A.s1);}}}
 return mn(acc);}
static atomic<L> nbox(0),nfail(0);static mutex mu;static int maxd=60;static FILE*bad=0;static D minb=1e18;
static D direct(D x,D y,D t){D s=0,q=sqrt(1+t*t),c=1/q,sn=t/q;for(int g=0;g<8;g++){D X=x,Y=y,C=c,Sn=sn;if(g&4){swap(X,Y);swap(C,Sn);}if(g&1){X=K-X;swap(C,Sn);}if(g&2){Y=K-Y;swap(C,Sn);}D R=(c+sn)/2;if(X-R>K/2.||Y-R>K/2.)continue;for(auto&rw:rows){D dh=rw.h-Y;if(fabs(dh)>R)continue;for(auto&f:rw.f){if(f.a0>X+R||f.b0<X-R)continue;D hi=R,lo=-R;auto con=[&](D a,D b,D F,D H,int qd){D m=qd?(dh*b+F)/a:-(dh*b+F)/a;hi=min(hi,m+H/a);lo=max(lo,m-H/a);};if(!f.zero)for(int r=0;r<7;r++){D a=RA[r],b=RB[r];con(a,b,f.G[0][r+1],(fabs(a*C+b*Sn)+fabs(-a*Sn+b*C))/2,0);con(a,b,f.G[1][r+1],(fabs(-a*C+b*Sn)+fabs(a*Sn+b*C))/2,1);}int k=0;while(k<7&&RB[k]*C<Sn*RA[k])k++;D al,be;cone(C,Sn,k,al,be);con(C,Sn,f.G[0][k]*al+f.G[0][k+1]*be,.5,0);k=0;while(k<7&&RB[k]*Sn<C*RA[k])k++;cone(Sn,C,k,al,be);con(Sn,C,f.G[1][k]*al+f.G[1][k+1]*be,.5,1);for(auto&sg:f.y)s+=sg.w*max(0.,min(hi+X,sg.b)-max(lo+X,sg.a));}}}return s;}
static bool collect=false;static vector<array<D,3>> seen;
static D OUTW=atof(getenv("OUT")?getenv("OUT"):"0");
static D ow(D t){return OUTW*(t>.0079?2.1*t*t:7*t*t);} // the wall of a range of slopes is a chord under R, so the gap grows with t^2
static void descend(D&X,D&Y,D&t,D&v,int rp=0){unsigned long long g=(unsigned long long)(X*1e9)*2654435761ULL+(unsigned long long)(t*1e12)+7+rp*1000003ULL;auto U=[&]{g^=g<<13;g^=g>>7;g^=g<<17;return (g>>11)*0x1p-53;};D sx=min(.02,2*t+1e-7),st=min(.03,.3*t);if(rp&1){sx*=.02;st*=.02;}if(rp&2){sx*=.1;st*=.1;}for(int i=0;i<250;i++){D t1=min(1.,max(1e-6,t+st*(2*U()-1))),r=(1+t1)/(2*sqrt(1+t1*t1));D x=min(K/2.,max(r-ow(t1),X+(t<.02?(t1-t)*0:0)+sx*(2*U()-1))),y=min(K/2.,max(r-ow(t1),Y+sx*(2*U()-1)));D w=direct(x,y,t1);if(w<v){v=w;X=x;Y=y;t=t1;}else{sx*=.975;st*=.975;}}}
static atomic<L> nviol(0);static L budget=1LL<<60;static D lowest=1e18;
static void where(const Box&B,D&X,D&Y,D&t){const Chart&cx=ch[B.cx],&cy=ch[B.cy];t=(B.t0+B.t1)/2;D x=(B.x0+B.x1)/2,y=(B.y0+B.y1)/2;X=(1-x)*(cx.a0+cx.b0*t)+x*(cx.a1+cx.b1*t);Y=(1-y)*(cy.a0+cy.b0*t)+y*(cy.a1+cy.b1*t);}
static L maxviol=2000;static double tlimit=1e18;static chrono::steady_clock::time_point TT0;static atomic<bool> stopall(false);
static atomic<L> ndrop(0);
static bool wt=false;
static void rec(const Box&B,int dep,L&cnt,string&tr,const Lst*in,Lst*pool){cnt++;if(stopall)return;if(collect&&dep>=3&&nviol>0){D X,Y,t;where(B,X,Y,t);D r=t<.05?max(.002,.3*t):.015;size_t n=seen.size();bool nr=false;for(size_t i=0;i<n&&!nr;i++)if(fabs(seen[i][0]-X)<r&&fabs(seen[i][1]-Y)<r&&fabs(seen[i][2]-t)<(t<.05?max(1e-6,.3*t):.03))nr=true;if(nr){ndrop++;return;}}if((cnt&1023)==0&&chrono::duration<D>(chrono::steady_clock::now()-TT0).count()>tlimit){stopall=true;nfail++;return;}D ls[3];D b=bound(B,ls,in,pool[dep]);if(b>=theta){if(wt)tr.push_back(3);return;}if(dep%5==4||dep>=maxd){D X,Y,t;where(B,X,Y,t);D v=direct(X,Y,t);D v2=v;if(collect&&dep>=maxd&&v>=theta)v=min(v,b);if(v<theta||dep>=maxd){D X0=X,Y0=Y,t00=t;if(collect&&t>1e-7){D xx=X,yy=Y,tt=t,v3=v2;for(int rp=0;rp<4;rp++){D x1=X,y1=Y,t1=t,v4=v2;descend(x1,y1,t1,v4,rp);if(v4<v3){v3=v4;xx=x1;yy=y1;tt=t1;}}if(v3<theta){v=v3;X=xx;Y=yy;t=tt;}}lock_guard<mutex> l(mu);if(collect&&v<theta){seen.push_back({X,Y,t});seen.push_back({X0,Y0,t00});}(v<theta?nviol:nfail)++;if(nviol>maxviol)stopall=true;lowest=min(lowest,v);if(bad){fprintf(bad,"%.12g %.12g %.12g %.9g\n",X,Y,t,v/theta);fflush(bad);}return;}}
 if(cnt>budget){nfail++;return;}
 const Chart&cx=ch[B.cx],&cy=ch[B.cy];Box P=B,Q=B;int d;D tot=ls[0]+ls[1]+ls[2];if(tot>1e-12*theta){d=ls[0]>=ls[1]&&ls[0]>=ls[2]?0:ls[1]>=ls[2]?1:2;}else{D ex=(cx.a1-cx.a0+(cx.b1-cx.b0)*B.t1)*(B.x1-B.x0),ey=(cy.a1-cy.a0+(cy.b1-cy.b0)*B.t1)*(B.y1-B.y0),et=.8*(B.t1-B.t0);d=et>=ex&&et>=ey?2:ex>=ey?0:1;}
 if(d==2){P.t1=Q.t0=(B.t0+B.t1)/2;}else if(d==0){P.x1=Q.x0=(B.x0+B.x1)/2;}else{P.y1=Q.y0=(B.y0+B.y1)/2;}if(wt)tr.push_back(d);rec(P,dep+1,cnt,tr,&pool[dep],pool);rec(Q,dep+1,cnt,tr,&pool[dep],pool);}
int main(int c,char**a){FILE*h=fopen(a[1],"r");int nt=atoi(a[2]),nh,ns,nc;L W;if(fscanf(h,"%d %d %d %d %lld",&K,&U,&nh,&ns,&W)!=5)return 1;vector<int> HT(nh);for(auto&v:HT)if(fscanf(h,"%d",&v)!=1)return 1;XBi.resize(ns+1);for(auto&v:XBi)if(fscanf(h,"%d",&v)!=1)return 1;for(int v:XBi)XB.push_back((D)v/U);if(fscanf(h,"%d",&nc)!=1)return 1;rows.resize(nh);for(int i=0;i<nh;i++){rows[i].hi=HT[i];rows[i].h=(D)HT[i]/U;}
 __int128 mass=0;for(int i=0;i<nc;i++){int r,j,F[14];L w;if(fscanf(h,"%d %d %lld",&r,&j,&w)!=3)return 1;for(int q=0;q<14;q++)if(fscanf(h,"%d",&F[q])!=1)return 1;if(r<0||r>=nh||j<0||j>=ns||w<=0)return 2;mass+=(__int128)8*w*(XBi[j+1]-XBi[j]);FT f;memset(f.G,0,sizeof f.G);f.zero=true;for(int q=0;q<7;q++){f.G[0][q+1]=F[q]/128.;f.G[1][q+1]=F[7+q]/128.;if(F[q]||F[7+q])f.zero=false;}FT*at=0;for(auto&o:rows[r].f)if(!memcmp(o.G,f.G,sizeof f.G))at=&o;if(!at){f.s.clear();rows[r].f.push_back(f);at=&rows[r].f.back();}at->s.push_back({j,(D)w});}
 for(auto&r:rows)for(auto&f:r.f){sort(f.s.begin(),f.s.end(),[](const Sg&a,const Sg&b){return a.j<b.j;});f.W=0;for(auto&g:f.s)f.W=max(f.W,g.w);f.a0=XB[f.s[0].j];f.b0=XB[f.s.back().j+1];vector<D> w(ns,0);for(auto&g:f.s)w[g.j]+=g.w;for(;;){int j=0;while(j<ns&&w[j]<=0)j++;if(j==ns)break;int e=j;D m=w[j];while(e<ns&&w[e]>0){m=min(m,w[e]);e++;}f.y.push_back({XB[j],XB[e],m});for(int q=j;q<e;q++)w[q]-=m;}}
 fclose(h);D M=(D)mass/U;theta=c>3?atof(a[3])*W:(D)W;if(c>4)maxd=atoi(a[4]);if(c>5&&a[5][0]!='-')bad=fopen(a[5],"w");if(c>6)budget=atoll(a[6]);if(c>7)maxviol=atoll(a[7]);if(c>8)tlimit=atof(a[8]);if(getenv("COLLECT")){collect=true;seen.reserve(100000);}printf("board %d, %d columns, mass %.9f (unit = %lld), threshold %.6f, %.6f tiles excluded above\n",K,nc,M/W,W,theta/W,M/theta);
 // charts
 const D tau=1./128,MM=2;ch.clear();vector<Box> tasks;vector<D> tb;for(D t=tau;t<1-1e-12;t*=1.12)tb.push_back(t);for(D t:{.125,.25,.5,1.})tb.push_back(t);for(auto&t:tb)t=round(t*1048576)/1048576;sort(tb.begin(),tb.end());{vector<D> r;for(D t:tb)if(r.empty()||t-r.back()>.02*t||t==.125||t==.25||t==.5||t==1){if(!r.empty()&&(t==.125||t==.25||t==.5||t==1)&&t-r.back()<.02*t)r.back()=t;else r.push_back(t);}tb=r;}
 auto Rf=[](D t){return (1+t)/(2*sqrt(1+t*t));};
 for(size_t i=0;i+1<tb.size();i++){D t0=tb[i],t1=tb[i+1],r0=Rf(t0)-1e-12,r1=Rf(t1)-1e-12,sl=(r1-r0)/(t1-t0);ch.push_back({r0-sl*t0,sl,K/2.,0,false,0});int q=ch.size()-1;for(int u=0;u<8;u++)for(int v=0;v<8;v++)tasks.push_back({q,q,u/8.,(u+1)/8.,v/8.,(v+1)/8.,t0,t1});}
 {vector<int> A;auto add=[&](int v){if(2*v>=U&&v<=K*U/2)A.push_back(v);};if(U%2){printf("U must be even\n");return 3;}for(int v:HT)for(int s:{-1,1}){int q=v+s*U/2;add(q);add(K*U-q);}for(int v:XBi)for(int s:{-1,1}){int q=v+s*U/2;add(q);add(K*U-q);}add(U/2);add(K*U/2);sort(A.begin(),A.end());A.erase(unique(A.begin(),A.end()),A.end());vector<D> ts={0.,1./4096};for(int i=1;i<=20;i++)ts.push_back(i==20?tau:round(1048576*exp(log(1./4096)+(log(tau)-log(1./4096))*i/20))/1048576);int nch=0;
  for(size_t q=0;q<ts.size();q++){bool all=q+1==ts.size();D t0=all?0:ts[q],t1=all?tau:ts[q+1];int f=ch.size();D r0=Rf(t0)-(t0>0?1e-12:0),r1=Rf(t1)-1e-12,rho=(r1-r0)/(t1-t0),al=t0>0?r0-rho*t0:.5;for(size_t i=0;i<A.size();i++){D v=(D)A[i]/U;bool wall=A[i]*2==U;D b0=wall?rho:-MM,b1=A[i]*2==K*U?0:MM;ch.push_back({wall?al:v,b0,v,b1,true,A[i]});if(i+1<A.size()){D w=(D)A[i+1]/U;if(w-v<2*MM*tau){printf("charts overlap\n");return 4;}ch.push_back({v,MM,w,-MM,false,0});}}int e=ch.size();nch=e-f;for(int p=f;p<e;p++)for(int r=f;r<e;r++){bool w=p==f||r==f;if(w!=all)tasks.push_back({p,r,0,1,0,1,t0,t1});}}printf("%zu places where edges meet lines, %d charts\n",A.size(),nch);}
 printf("%zu starting boxes\n",tasks.size());fflush(stdout);vector<size_t> perm(tasks.size());for(size_t i=0;i<perm.size();i++)perm[i]=i;{unsigned long long g=getenv("SEED")?atoll(getenv("SEED")):(unsigned long long)chrono::system_clock::now().time_since_epoch().count();g=g*0x9E3779B97F4A7C15ULL+12345;for(size_t i=perm.size();i>1;i--){g^=g<<13;g^=g>>7;g^=g<<17;swap(perm[i-1],perm[g%i]);}}auto T0=chrono::steady_clock::now();TT0=T0;atomic<size_t> nx(0);atomic<size_t> done(0);vector<thread> th;vector<L> per(tasks.size());vector<string> tr(tasks.size());wt=getenv("TREE")!=0;for(int i=0;i<nt;i++)th.emplace_back([&]{vector<Lst> pool(maxd+3);for(;;){size_t q=nx+=1;q--;size_t N=tasks.size();if(q>=N)break;size_t id=perm[q];L n=0;rec(tasks[id],0,n,tr[id],nullptr,pool.data());nbox+=n;per[id]=n;size_t dn=++done;if(dn%2000==0){lock_guard<mutex> l(mu);printf("  %zu/%zu boxes %lld open %lld  %.0f s\n",dn,N,(L)nbox,(L)nfail+(L)nviol,chrono::duration<D>(chrono::steady_clock::now()-T0).count());fflush(stdout);}}});for(auto&t:th)t.join();
 if(wt){FILE*o=fopen(getenv("TREE"),"wb");unsigned char b=0;int q=0;L tot=0;for(auto&x:tr)for(char ch0:x){b|=(ch0&3)<<(2*q);if(++q==4){fputc(b,o);b=0;q=0;}tot++;}if(q)fputc(b,o);fclose(o);printf("tree: %lld marks\n",tot);}
 L sm=0;for(size_t i=0;i<tasks.size();i++)if(tasks[i].t1<=tau)sm+=per[i];printf("boxes %lld (small turns %lld), open %lld, violations %lld (least %.6f), %.1f s\n%s\n",(L)nbox,sm,(L)nfail,(L)nviol,nviol?lowest/theta:0.,chrono::duration<D>(chrono::steady_clock::now()-T0).count(),nfail+nviol||stopall?"NOT PROVED":"PROVED: every tilted unit square claims at least the threshold");return nfail+nviol||stopall?5:0;}
