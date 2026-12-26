// Test of the program itself: the bound of a box is compared with the exact weight of random squares in that box.
// Usage: probe witness.txt [share of the boxes, one in ...]
#include <cstdint>
#include <random>
template<class B,class P,class V>void probe(const B&,const P&,V);
#define PROBE probe
#define NO_MAIN
#include "../src/check.cpp"
static mt19937_64 rng(20261222);static I every=200,tests=0,seen=0;static double worst=1e9,closest=1e9;
// Weight of the closed square with centre (x,y) and slope t, in units of G^2.
static double weight(long double x,long double y,long double t){
 long double s=sqrtl(1+t*t),sum=0;
 for(int o=0;o<2;o++){long double cx=o?y:x,cy=o?x:y,sl=o?-t:t;
  for(int h=0;h<nh;h++){long double d=Y[h]-cy,lo=-1e30L,hi=1e30L; // |a c+d s'|<=1/2 and |-a s'+d c|<=1/2 with c=1/s, s'=sl/s
   long double c=1/s,k=sl/s,half=H;
   lo=(-half-d*k)/c;hi=(half-d*k)/c;
   if(k==0){if(fabsl(d)>half)continue;}else{long double p=(d*c-half)/k,q=(d*c+half)/k;lo=max(lo,min(p,q));hi=min(hi,max(p,q));}
   if(lo>=hi)continue;long double a=max<long double>(0,cx+lo),b=min<long double>(N,cx+hi);
   for(int j=0;j<nk;j++){long double l=max<long double>(a,K[j]),r=min<long double>(b,K[j+1]);if(l<r)sum+=(r-l)*rho[size_t(h)*nk+j];}}}
 return double(sum/1e18L);}
template<class B,class P,class V>void probe(const B&b,const P&p,V sum){
 if(seen++%every)return;uniform_real_distribution<double> un(0,1);
 for(int q=0;q<6;q++){long double f[3];for(auto&z:f){double g=un(rng);z=q<2?(long double)g:g<.4?0:g<.8?1:un(rng);}
  if(f[0]==0&&!p.t[0])f[0]=1e-3L; // slope zero follows by a limit
  long double t=(p.t[0]+f[0]*(p.t[1]-p.t[0]))/(long double)D;auto at=[&](const Band&r,long double g){long double lo=(r.a.q+r.a.z*t)/FINE,hi=(r.b.q+r.b.z*t)/FINE;return lo+g*(hi-lo);};
  long double bound=0;for(int k=0;k<8;k++)bound+=(k&4?f[0]:1-f[0])*(k&2?f[1]:1-f[1])*(k&1?f[2]:1-f[2])*(long double)sum[k];
  double w=weight(at(b.x,f[1]),at(b.y,f[2]),t),gap=w-double(bound/1e18L);tests++;worst=min(worst,gap);if(w<closest)closest=w;
  if(gap<-1e-12){cout<<"WRONG BOUND gap "<<gap<<" depth "<<b.depth<<" slopes "<<p.t[0]<<" "<<p.t[1]<<endl;exit(1);}}}
int main(int c,char**v){if(c<2)return 2;if(c>2)every=atoll(v[2]);W margin;if(!readWitness(v[1],margin))return 2;cover();Work*w=new Work;I n=0;
 for(size_t j=0;j<regions.size();j+=1+rng()%5){I left=LIMIT;assert(prove(*w,{regions[j].x,regions[j].y,0},slopes[regions[j].k],true,left));n++;}
 cout<<"n "<<tiles<<": "<<n<<" regions, "<<tests<<" random squares, smallest weight minus bound "<<worst<<endl;}
