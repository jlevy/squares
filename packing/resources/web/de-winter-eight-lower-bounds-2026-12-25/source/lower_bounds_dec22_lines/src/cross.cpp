// Exact check of a symmetric line measure on a square board (general heights and knots).
// Interpolation lemma, box recursion and rounding follow charges.cpp of Joost de Winter's
// 18 December 2026 package (JoostdeWinter/square-packing, lower_bounds_dec18, MIT licence).
// Change: the heights and knots are free lists read from the witness instead of a regular grid.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using I=int64_t; using W=__int128_t;
constexpr I G=1000000000,H=G/2,M=G*G,D=1<<24;
static I N; static int tiles; static vector<I> Y,K,cuts,slopes; // heights, knots, centre cuts, slope cuts
struct Line{I l,r,w;}; struct Axis{I q,z;}; struct Band{Axis a,b;}; struct Box{Band x,y;I a,b;int depth;}; struct Atom{W v[8];};
static vector<vector<Line>> lines;
static I fdiv(W n,I d){assert(d>0);return I(n<0?-((-n+d-1)/d):n/d);}
static I cdiv(W n,I d){return -fdiv(-n,d);}
static I sqroot(I n){I r=sqrt(double(n));while((r+1)*(r+1)<=n)++r;while(r*r>n)--r;return r;}
static I down(I n){return n>=0?n/D:-((-n+D-1)/D);}
static I low(Axis x,I t){return x.q+down(x.z*t);}
static I high(Axis x,I t){return x.q-down(-x.z*t);}
static Axis neg(Axis x){return{-x.q,-x.z};}
struct Params{I t[2],s[2],w[2],f[2],r[2],R[2],delta;
 Params(I a,I b):t{a,b},delta(b-a){for(int i=0;i<2;++i){I j=t[i];
  s[i]=sqroot(M+I((W(M)*j*j)>>48));
  w[i]=I(W(G)*G*j/(2*D*(G+s[i]+1)));
  f[i]=a==0?I((W(2*b-j)*G*D)/(W(b)*b)):I((W(4)*G*D*t[1-i])/(W(a+b)*(a+b)));
  r[i]=I((W(G)*G*(D+j))/(2*D*(s[i]+1)));
  R[i]=cdiv(W(G)*G*(D+j),2*D*s[i]);}}};
static I right(const Params&p,Axis y,I h,int i){I t=p.t[i],z=H+h-y.q;
 I A=p.s[i]/2+down((low(y,t)-h)*t)-I((W(max<I>(y.z+G/4,0))*p.delta*p.delta+(W(1)<<50)-1)>>50);
 assert(z>=0||p.t[0]>0);
 I B=p.w[i]-y.z+(z>=0?I(W(z)*p.f[i]/G):fdiv(W(z)*D,t));
 return min(A,B);}
struct Sums{W total[8]={};vector<Atom> maybe;
 void put(const Atom&a){bool pos=false,ne=false;for(int k=0;k<8;k++){pos|=a.v[k]>0;ne|=a.v[k]<0;}
  if(!ne){for(int k=0;k<8;k++)total[k]+=a.v[k];}else if(pos)maybe.push_back(a);}
 W lower(W target){W m=*min_element(total,total+8);
  while(m<target&&!maybe.empty()){int k=min_element(total,total+8)-total,at=-1;
   for(int j=0;j<int(maybe.size());j++){auto&e=maybe[j];if(total[k]+e.v[k]<=m)continue;W a=total[0]+e.v[0];for(int l=1;l<8;l++)a=min(a,total[l]+e.v[l]);if(a>m){m=a;at=j;}}
   if(at<0)break;for(int k2=0;k2<8;k2++)total[k2]+=maybe[at].v[k2];maybe[at]=maybe.back();maybe.pop_back();}
  return m;}};
struct Range{Axis a[2];I lo,hi;Range(Band b,const Params&p):a{b.a,b.b}{lo=min(low(b.a,p.t[0]),low(b.a,p.t[1]));hi=max(high(b.b,p.t[0]),high(b.b,p.t[1]));}};
struct Chord{I u[8],v[8],umax,vmin;
 bool build(const Params&p,const Range&x,const Range&y,I h,bool vert){
  if(!p.t[0]&&(max(y.a[0].q,y.a[1].q)>h+H||min(y.a[0].q,y.a[1].q)<h-H))return false;
  umax=-G*100;vmin=G*100;bool any=false;
  for(int i=0;i<2;i++)for(int j=0;j<2;j++){Axis Z=y.a[j];I a=right(p,Z,h,i),b=right(p,neg(Z),-h,i);if(vert)swap(a,b);
   for(int k=0;k<2;k++){int m=i*4+(vert?2*j+k:2*k+j);u[m]=low(x.a[k],p.t[i])+a;v[m]=high(x.a[k],p.t[i])-b;umax=max(umax,u[m]);vmin=min(vmin,v[m]);any|=u[m]>v[m];}}
  return any;}};
static void scan(Sums&sum,const Params&p,const Range&x,const Range&y,bool vert){
 int h=lower_bound(Y.begin(),Y.end(),y.lo-p.R[1])-Y.begin();
 for(;h<int(Y.size())&&Y[h]<=y.hi+p.R[1];h++){if(lines[h].empty())continue;Chord c{};if(!c.build(p,x,y,Y[h],vert))continue;
  for(auto&r:lines[h]){if(r.l>=c.umax)break;if(r.r<=c.vmin)continue;Atom a;for(int k=0;k<8;k++)a.v[k]=W(min(r.r,c.u[k])-max(r.l,c.v[k]))*r.w;sum.put(a);}}}
constexpr I MOV=D/8;
static I nodes,nodecap=20000000;static Sums scratch;static W least;
static bool check(const Box&b,I T,int&maxd,const Params&p){nodes++;maxd=max(maxd,b.depth);Range x(b.x,p),y(b.y,p);
 for(Band u:{b.x,b.y})for(I t:{b.a,b.b})assert((u.b.q-u.a.q)*D+(u.b.z-u.a.z)*t>=0);
 if(x.hi<p.r[0]||y.hi<p.r[0])return true; // no centre this close to a wall
 Sums&s=scratch;for(W&v:s.total)v=0;s.maybe.clear();scan(s,p,x,y,false);scan(s,p,y,x,true);
 return s.lower(W(T)*G)>=W(T)*G;}
static I width(Band b){return b.b.q-b.a.q+abs(b.b.z-b.a.z)/8;}
static Box worst;
static bool prove(Box b,I T,int&md){Params p(b.a,b.b);
 if(b.b<=MOV){I s=p.s[1]+1;I cut=I(W(G)*G*(G+s-cdiv(b.b*G,D))/(2*W(s)*(G+s)));
  for(Band*r:{&b.x,&b.y}){if(r->a.q==H)r->a.z=max(r->a.z,cut);if(r->a.q==r->b.q&&r->a.z>r->b.z)return true;}
 }else for(Band*r:{&b.x,&b.y})if(!r->a.z&&!r->b.z){r->a.q=max(r->a.q,p.r[0]);if(r->a.q>r->b.q)return true;}
 // A band that starts on the wall can lose its lower part only while its ends stay ordered.
 for(Band*r:{&b.x,&b.y})for(I t:{b.a,b.b})if((r->b.q-r->a.q)*D+(r->b.z-r->a.z)*t<0){
   if((r->b.q-r->a.q)*D+(r->b.z-r->a.z)*b.a<0&&(r->b.q-r->a.q)*D+(r->b.z-r->a.z)*b.b<0)return true;
   r->a.z=min(r->a.z,r->b.z);}
 if(check(b,T,md,p))return true;
 if(b.depth>=60||b.b-b.a<=1||nodes>=nodecap){worst=b;return false;}
 Box c=b;b.depth++;c.depth++;I wx=width(b.x),wy=width(b.y),wt=(b.b-b.a)*G/D;if(b.a>=D/16)wt+=wt*D/(4*b.a);
 if(wt>=max(wx,wy))c.a=b.b=(b.a+b.b)/2;
 else{Band&a=wx>wy?b.x:b.y,&z=wx>wy?c.x:c.y;Axis mid={(a.a.q+a.b.q)/2,(a.a.z+a.b.z)/2};a.b=z.a=mid;}
 return prove(b,T,md)&&prove(c,T,md);}
static vector<Band> bands(int i,bool sm){I x=cuts[i],y=cuts[i+1];if(!sm)return{{{x,0},{y,0}}};return{{{x,0},{x,H}},{{x,H},{y,-H}},{{y,-H},{y,0}}};}
static bool root(int x,int y,int k,I T,int&md){I a=slopes[k],b=slopes[k+1];auto mv=[&](int i){return b<=MOV&&b*G<=(cuts[i+1]-cuts[i])*D;};
 for(auto X:bands(x,mv(x)))for(auto Z:bands(y,mv(y)))if(!prove({X,Z,a,b,0},T,md))return false;return true;}
static void add(vector<Line>&o,const vector<I>&r,int a,int b,I level){if(a>=b)return;int j=min_element(r.begin()+a,r.begin()+b)-r.begin();I x=r[j];if(x>level)o.push_back({K[a],K[b],x-level});add(o,r,a,j,x);add(o,r,j+1,b,x);}
int main(int c,char**v){if(c<4)return 2;ifstream in(v[1]);int off=stoi(v[2]),str=stoi(v[3]);bool diag=c>4;I NC=c>5?stoll(v[5]):400000;assert(str>=1&&off>=0&&off<str);
 int nh,nk;I T,scale;if(!(in>>tiles>>scale>>N>>T>>nh>>nk)||scale!=G)return 2;assert(tiles>1&&tiles<=400&&N>4*G&&N<=20*G&&N%2==0&&T>0&&T<=2*G&&nh>0&&nh<2000&&nk>0&&nk<2000);
 Y.resize(nh);K.resize(nk+1);for(I&x:Y)if(!(in>>x))return 2;for(I&x:K)if(!(in>>x))return 2;
 for(int i=0;i<nh;i++){assert(Y[i]>=0&&Y[i]<=N&&Y[i]+Y[nh-1-i]==N);if(i)assert(Y[i]>Y[i-1]);}
 assert(K[0]==0&&K[nk]==N);for(int j=0;j<nk;j++)assert(K[j]<K[j+1]);for(int j=0;j<=nk;j++)assert(K[j]+K[nk-j]==N);
 // folded table: rows i<(nh+1)/2, columns j<(nk+1)/2, density in 1/G per unit length
 int a=(nh+1)/2,b=(nk+1)/2;vector<vector<I>> w(nh,vector<I>(nk));
 for(int i=0;i<a;i++)for(int j=0;j<b;j++){I x;if(!(in>>x)||x<0||x>100*G)return 2;for(int s:{i,nh-1-i})for(int t:{j,nk-1-j})w[s][t]=x;}
 string extra;if(in>>extra)return 2;
 W cost=0;for(int i=0;i<nh;i++)for(int j=0;j<nk;j++)cost+=2*cdiv(W(w[i][j])*(K[j+1]-K[j]),G); // horizontal lines and their transpose
 W margin=W(tiles)*T-cost;assert(cost>0&&margin>0);
 lines.resize(nh);cuts={H,N/2};
 for(int i=0;i<nh;i++){auto&o=lines[i];add(o,w[i],0,nk,0);sort(o.begin(),o.end(),[](auto&p,auto&q){return p.l<q.l||(p.l==q.l&&p.r<q.r);});
  vector<I> rec(nk);for(auto&e:o)for(int j=0;j<nk;j++)if(K[j]>=e.l&&K[j]<e.r)rec[j]+=e.w;assert(rec==w[i]);
  if(!o.empty())for(I y:{Y[i]-H,Y[i]+H})if(H<=y&&y<=N/2)cuts.push_back(y);}
 // One partition of the centre range per slope interval. Any partition is valid. The first interval uses every
 // line position, the later ones keep the heaviest lines whose cuts lie at least the largest slope apart.
 sort(cuts.begin(),cuts.end());cuts.erase(unique(cuts.begin(),cuts.end()),cuts.end());
 I gap=G;for(size_t i=0;i+1<cuts.size();i++)gap=min(gap,cuts[i+1]-cuts[i]);
 I st=D/16;while(st*G>gap*D)st/=2;assert(st>=16);slopes={0};for(I t=st;t<=D;t*=2)slopes.push_back(t);assert(slopes.back()==D);
 vector<pair<W,I>> heavy;for(int i=0;i<nh;i++){W m=0;for(int j=0;j<nk;j++)m+=W(w[i][j])*(K[j+1]-K[j]);if(m>0)for(I y:{Y[i]-H,Y[i]+H})if(H<y&&y<N/2)heavy.push_back({-m,y});}
 sort(heavy.begin(),heavy.end());
 int S=slopes.size()-1;I total=0,roots=0,id=0;int md=0,cnt=0,fails=0;vector<I> all=cuts;
 for(int k=0;k<S;k++){
  if(k>0){I need=min<I>(slopes[k+1],D/8);cuts={H,N/2};for(auto&q:heavy){bool ok=true;for(I c:cuts)ok&=abs(c-q.second)*D>=need*G;if(ok)cuts.push_back(q.second);}sort(cuts.begin(),cuts.end());}
  assert(cuts.front()==H&&cuts.back()==N/2);for(size_t i=0;i+1<cuts.size();i++)assert(cuts[i]<cuts[i+1]);
  int n=cuts.size()-1;roots+=I(n)*n;
  for(int x=0;x<n;x++)for(int y=0;y<n;y++){if((id++)%str!=off)continue;nodes=0;if(diag)nodecap=NC;
   if(!root(x,y,k,T,md)){fails++;double t=double(worst.a+worst.b)/2/D,cx=(double(worst.x.a.q+worst.x.b.q)+(worst.x.a.z+worst.x.b.z)*t)/2/G,cy=(double(worst.y.a.q+worst.y.b.q)+(worst.y.a.z+worst.y.b.z)*t)/2/G;
    cout<<"UNDECIDED "<<x<<" "<<y<<" "<<k<<" "<<cx<<" "<<cy<<" "<<t<<" nodes "<<nodes<<endl;if(!diag)return 1;}
   total+=nodes;cnt++;}}
 if(fails)return 1;
 cout<<"PASS n "<<tiles<<" side "<<N<<"/"<<G<<" part "<<off<<"/"<<str<<" margin "<<I(margin)<<" roots "<<cnt<<" of "<<roots<<" nodes "<<total<<" depth "<<md<<" CPU "<<double(clock())/CLOCKS_PER_SEC<<endl;}
