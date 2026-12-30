// GPT-6.3 Astra under the direction of Joost de Winter.
// Diagnostic only. Direct vertical integration, without the proof checker's
// enclosure code, its precomputed data structures or the numerical optimizer.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <vector>
#include <string>
using namespace std;
constexpr int q=24;
int k, n;
double dens[710][710], pre[710][710], lineval[30][710], sumline[30][710];
struct Point { double x, y; };
struct Trial { double x,y,u; };
double primitive(int j,double y){
 int i=int(y);
 return sumline[j][i]+(y-i)*lineval[j][i];
}
double edge(Point a,Point b){
 double x=b.x-a.x, y=b.y-a.y, total=0;
 int i=int(a.x),j=int(a.y),ix=x>0?1:-1,iy=y>0?1:-1;
 double rx=1/abs(x),ry=1/abs(y),tx=(ix>0?i+1-a.x:a.x-i)*rx,ty=(iy>0?j+1-a.y:a.y-j)*ry;
 double t=0;
 for(;;){
  double next=min({1.,tx,ty});
  double h=a.y+(next+t)*.5*y;
  total+=(next-t)*(pre[i][j]+(h-j)*dens[i][j]);
  if(next>=1)break;
  if(tx<=ty){i+=ix;tx+=rx;}else{j+=iy;ty+=ry;}
  t=next;
 }
 return -total*x;
}
double mass(const Trial &a){
 double c=q*(1-a.u*a.u)/(1+a.u*a.u),s=2*q*a.u/(1+a.u*a.u);
 Point v[4]={{a.x,a.y+c},{a.x+s,a.y},{a.x+s+c,a.y+s},{a.x+c,a.y+s+c}};
 double m=0;
 for(int i=0;i<4;i++)m+=edge(v[i],v[(i+1)%4]);
 for(int z=0;z<2;z++){
  double lo=v[0].x,hi=v[0].x;
  for(auto p:v){lo=min(lo,p.x);hi=max(hi,p.x);}
  for(int j=int(lo/q)+1;j*q<hi;j++){
   double mn=1e9,mx=-1e9;
   for(int i=0;i<4;i++){
    Point p=v[i],r=v[(i+1)%4];
    if(min(p.x,r.x)<=j*q && j*q<=max(p.x,r.x)){
     double y=p.y+(r.y-p.y)*((j*q-p.x)/(r.x-p.x));
     mn=min(mn,y);mx=max(mx,y);
    }
   }
   if(mn>mx)abort();
   m+=q*(primitive(j,mx)-primitive(j,mn));
  }
  for(auto &p:v)swap(p.x,p.y);
 }
 return m/(q*q);
}
int main(int argc,char **argv){
 if(argc!=2)return 2;
 ifstream in(argv[1]);string tag;int grid;long long scale;
 if(!(in>>tag>>k>>grid>>scale)||tag!="FINITE"||(k!=28&&k!=29)||grid!=q||scale!=4294967296LL)return 2;
 n=q*k;
 for(int i=0;i<n/2;i++)for(int j=0;j<n/2;j++){
  long long w;if(!(in>>w))return 2;
  for(int x:{i,n-1-i})for(int y:{j,n-1-j})dens[x][y]=double(w)/scale;
 }
 for(int j=1;j<=k/2;j++)for(int i=0;i<n/2;i++){
  long long w;if(!(in>>w))return 2;
  for(int l:{j,k-j})for(int t:{i,n-1-i})lineval[l][t]=double(w)/scale;
 }
 for(int i=0;i<n;i++)for(int j=0;j<n;j++)pre[i][j+1]=pre[i][j]+dens[i][j];
 for(int i=1;i<k;i++)for(int j=0;j<n;j++)sumline[i][j+1]=sumline[i][j]+lineval[i][j];
 mt19937_64 gen(20261229+k);
 auto uni=[&](){return double(gen()>>11)*0x1p-53;};
 auto clip=[](Trial a){
  a.u=clamp(a.u,0x1p-20,sqrt(2.)-1.);
  a.x=clamp(a.x,0x1p-34,n*.5);
  a.y=clamp(a.y,0x1p-34,n*.5);
  return a;
 };
 cout<<setprecision(17);
 for(int i=0;i<50000;i++){
  double u=(i%4)?uni()*(sqrt(2.)-1.):exp2(-20*uni());
  auto coord=[&](){
   double x=uni()*n*.5;
   switch(gen()%6){
    case 0:return round(x);
    case 1:return round(x/q)*q;
    case 2:return round(x/q)*q+q*u*(uni()-.5);
    case 3:return double(gen()%2)*n*.5;
    default:return x;
   }
  };
  Trial a=clip({coord(),coord(),u});
  double best=mass(a);
  for(int j=0;j<52;j++){
   double w=1.6*exp2(-.37*j);
   double dx=(2*uni()-1)*w,dy=(2*uni()-1)*w,du=(2*uni()-1)*w/(2*q);
   for(double s:{1.,-1.}){
    auto b=clip({a.x+s*dx,a.y+s*dy,a.u+s*du});
    double v=mass(b);
    if(v<best){best=v;a=b;break;}
   }
  }
  cout<<a.x<<" "<<a.y<<" "<<a.u<<" "<<best<<"\n";
 }
}
