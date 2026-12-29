// Outer bounds for the centres of unit squares: one convex polygon of at most eight corners per angle interval.
#pragma once
#include "simd.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <new>
#include <stdexcept>
#include <string>
#include <vector>
typedef uint64_t U; typedef double D;
static inline void insist(bool b,const char*m){if(!b)throw std::runtime_error(m);}
#ifndef KBINS
#define KBINS 160
#endif
#ifndef BK
#define BK 16
#endif
#ifndef TOLK
#ifdef SHARP
#define TOLK 1e-6f
#else
#define TOLK 3e-4f
#endif
#endif
constexpr int N=45,K=KBINS,NB=K/16,B=4,NF=4*K,QC=K/B,NC=4*QC,MAXAGE=200;
constexpr int MAXDIR=1408;                 // more than 4(K+NB+1)+16, the largest possible number of directions
constexpr U ALL=(U(1)<<N)-1;
constexpr float INF=1e9f;
constexpr float EPS=1e-6f;                 // a corner counts as excluded only below -EPS, so that corners lying on a cut stay
constexpr D HALF=3.46335;                  // half of the board side 6.9267
constexpr D OWN=0.494301;                  // covering radius of the marks
constexpr D DRIFT=1.6e-7;                  // rounding error of one new polygon corner, per coordinate
constexpr float SNAP=6.1e-8f;              // corners this close are stored once
#ifndef SHARP
constexpr D RHO=MAXAGE*DRIFT;              // bound for the drift of a polygon corner, per coordinate
constexpr float SLACK=float(4*RHO+5e-6);   // drift of source and receiver, and rounding of the gaps
#else                                      // for tests only: hardly any allowance, so that a wrong step shows
constexpr D RHO=0;
constexpr float SLACK=2e-6f;
#endif
static_assert(4*(K+NB+1)+16<=MAXDIR,"directions");
static_assert(K%32==0,"half of the coarse directions fills whole vectors");
#if KBINS==160
constexpr int SLOPE[K/8+1]={0,5364,11656,18668,26524,35392,45424,56720,69320,83196,98244,114296,131112,148392,165808,183028,199772,215892,231428,246664,262144};
#elif KBINS==192
constexpr int SLOPE[K/8+1]={0,8580,17180,25820,34512,43280,52144,61124,70240,79520,88984,98664,108584,118776,129276,140120,151348,163012,175160,187848,201152,215136,229896,245524,262144};
#elif KBINS==320
constexpr int SLOPE[K/8+1]={0,2680,5364,8508,11656,15160,18668,22596,26524,30956,35392,40408,45424,51072,56720,63020,69320,76256,83196,90720,98244,106268,114296,122704,131112,139752,148392,157100,165808,174416,183028,191400,199772,207832,215892,223660,231428,239044,246664,254404,262144};
#elif KBINS==640
constexpr int SLOPE[K/8+1]={0,1340,2680,4020,5364,6936,8508,10080,11656,13408,15160,16912,18668,20632,22596,24560,26524,28740,30956,33172,35392,37900,40408,42916,45424,48248,51072,53896,56720,59868,63020,66168,69320,72788,76256,79724,83196,86956,90720,94480,98244,102256,106268,110280,114296,118500,122704,126908,131112,135432,139752,144072,148392,152744,157100,161452,165808,170112,174416,178720,183028,187212,191400,195584,199772,203800,207832,211860,215892,219776,223660,227544,231428,235236,239044,242852,246664,250532,254404,258272,262144};
#endif
static inline float dn(D x){float f=float(x);return (D)f>x?std::nextafterf(f,-2e9f):f;} // round down
// ---------------------------------------------------------------- tables
static D FXD[NF+1],FYD[NF+1],LEN[K+1],CW[K];               // fine directions (1,s), (s,1) and their quarter turns; cosine of half a bin
static float LAM[2][K+1];                                  // position of a direction inside its octant, increasing and affine
static float RLAM[2][K+1][BK+1];                           // 1/(LAM[e+d]-LAM[e])
alignas(64) static float UX[K+16],UY[K+16];                // unit vectors of the grid angles
alignas(64) static float CX[NC],CY[NC],WC[K][NC/2];        // every fourth direction; half widths there, smallest over the bin
alignas(64) static float GX[QC][32],GY[QC][32],WG[K][32];  // the five fine directions of a block of four bins, for the four quarter turns
alignas(64) static float WT[K+1][K];                       // half width of a square in bin k (second index) along fine direction j, smallest over the bin
alignas(64) static float OX[8][K],OY[8][K],OR[8][K];       // side directions of bin k: four at its lower end, four at its upper end; reduced half side
alignas(64) static float OWA[2][K],FRA[2][K],OPA[2][K];    // bounds of the conditions on one square, both ends of the bin
static D MX[N],MY[N]; static std::vector<int> NEAR[N],CLOSE[N]; static U CLOSESET[N];
static float WALLW[K];
struct alignas(16) Order{unsigned char i[16];};
static Order ORDER[9][256];static unsigned char RUNF[9][256],RUNL[9][256],LEFT[9][256];static bool ONERUN[9][256];
static D halfwidth(D x,D y,int k){ // of a square with angle in bin k along (x,y), times the length of (x,y)
    D m=1e9;
    for(int e=k;e<=k+1;e++){D l=LEN[e],u=FXD[e]/l,v=FYD[e]/l;m=std::min(m,0.5*(std::fabs(x*u+y*v)+std::fabs(x*v-y*u)));}
    return m;
}
static void setup(const std::vector<std::pair<D,D>>&marks){
    insist(marks.size()==N,"marks");
    for(int j=0;j<=K;j++){
        int r=std::min(j,K-j),a=r/B,t=r%B,s=SLOPE[a];
        if(t){insist((SLOPE[a+1]-SLOPE[a])%B==0,"mesh");s+=t*((SLOPE[a+1]-SLOPE[a])/B);}
        D x=1,y=s/262144.0;if(j>K/2)std::swap(x,y);
        for(int m=0;m<4;m++){int q=j+m*K;if(q<=NF){FXD[q]=x;FYD[q]=y;}D z=x;x=-y;y=z;}
        LEN[j]=std::sqrt(FXD[j]*FXD[j]+FYD[j]*FYD[j]);
        LAM[0][j]=float(FYD[j]);LAM[1][j]=float(-FXD[j]);
        UX[j]=float(FXD[j]/LEN[j]);UY[j]=float(FYD[j]/LEN[j]);
    }
    for(int o=0;o<2;o++)for(int j=o*K/2;j<(o+1)*K/2;j++)for(int d=1;d<=BK&&j+d<=(o+1)*K/2;d++)RLAM[o][j][d]=1/(LAM[o][j+d]-LAM[o][j]);
    for(int k=0;k<K;k++){
        D c=(FXD[k]*FXD[k+1]+FYD[k]*FYD[k+1])/(LEN[k]*LEN[k+1]);
        insist(c>0.9998&&c<1&&FXD[k]*FYD[k+1]-FYD[k]*FXD[k+1]>0,"bin width");
        CW[k]=std::sqrt((1+c)/2)-1e-12;
        for(int t=0;t<8;t++){int j=k+(t>>2)+(t&3)*K;OX[t][k]=float(FXD[j%NF]);OY[t][k]=float(FYD[j%NF]);OR[t][k]=dn(0.5*LEN[k+(t>>2)]*CW[k]);}
        for(int a=0;a<2;a++){
            D n1=(std::fabs(FXD[k+a])+std::fabs(FYD[k+a]))*(RHO+2e-7)+2e-6;
            OWA[a][k]=-dn(-OWN*LEN[k+a]-n1);FRA[a][k]=dn(0.5*LEN[k+a]*CW[k]-n1);OPA[a][k]=-dn(-2*n1);
        }
        WALLW[k]=dn(0.5*std::min((FXD[k]+FYD[k])/LEN[k],(FXD[k+1]+FYD[k+1])/LEN[k+1])-1e-12);
    }
    for(int c=0;c<NC;c++){CX[c]=float(FXD[c*B]);CY[c]=float(FYD[c*B]);}
    auto width=[&](int k,int j){ // direction j as seen from a square in bin k
        int q=j%K;D l=LEN[q];
        if(q==k||q==(k+1)%K)return 0.5*l*CW[k];
        return halfwidth(FXD[j],FYD[j],k)-1e-12;
    };
    for(int k=0;k<K;k++)for(int c=0;c<NC/2;c++)WC[k][c]=dn(width(k,c*B));
    for(int j=0;j<=K;j++)for(int k=0;k<K;k++)WT[j][k]=dn(width(k,j%K));
    for(int q=0;q<QC;q++)for(int m=0;m<4;m++)for(int r=0;r<8;r++){
        int j=(q*B+m*K+std::min(r,B))%NF;GX[q][8*m+r]=float(FXD[j]);GY[q][8*m+r]=float(FYD[j]);
    }
    for(int k=0;k<K;k++)for(int m=0;m<4;m++)for(int r=0;r<8;r++)WG[k][8*m+r]=dn(width(k,(k/B*B+m*K+std::min(r,B))%NF));
    for(int i=0;i<N;i++){MX[i]=marks[i].first;MY[i]=marks[i].second;}
    for(int i=0;i<N;i++){
        auto d2=[&](int j){D x=MX[i]-MX[j],y=MY[i]-MY[j];return x*x+y*y;};
        NEAR[i].clear();CLOSE[i].clear();CLOSESET[i]=0;
        for(int j=0;j<N;j++)if(j!=i&&d2(j)<=8)NEAR[i].push_back(j);
        std::sort(NEAR[i].begin(),NEAR[i].end(),[&](int a,int b){return d2(a)!=d2(b)?d2(a)<d2(b):a<b;});
        for(int j:NEAR[i])if(d2(j)<=2){CLOSE[i].push_back(j);CLOSESET[i]|=U(1)<<j;}
    }
    // how to write a polygon with n corners whose corners in "bad" (one cyclic run f..l) are replaced by two new ones
    for(int n=3;n<=8;n++)for(int bad=1;bad<(1<<n)-1;bad++){
        const int full=(1<<n)-1,prev=((bad<<1)|(bad>>(n-1)))&full,next=((bad>>1)|(bad<<(n-1)))&full,st=bad&~prev,en=bad&~next;
        ONERUN[n][bad]=!(st&(st-1));
        const int f=__builtin_ctz(st),l=__builtin_ctz(en),left=n-__builtin_popcount(bad);
        RUNF[n][bad]=(unsigned char)f;RUNL[n][bad]=(unsigned char)l;LEFT[n][bad]=(unsigned char)left;
        for(int i=0;i<8;i++){
            int v=i==0?16:i<=left?(l+i)%n:18;
            ORDER[n][bad].i[i]=(unsigned char)v;ORDER[n][bad].i[8+i]=(unsigned char)(v<16?v+8:v+1);
        }
    }
}
// ---------------------------------------------------------------- domains
struct alignas(64) Sq{
    float z[K][16];       // corners relative to the mark: eight x, eight y; unused places repeat the last corner
    float low[NC];        // smallest (projection - half width) in the coarse directions, possibly out of date
    float area[K];
    uint8_t n[K],age[K];
    uint16_t live[NB],dirty[NB];
    float lx,hx,ly,hy;D tot;int count;
    bool haslow;int ref;
    bool empty()const{unsigned a=0;for(auto l:live)a|=l;return !a;}
    void kill(int k){live[k>>4]&=uint16_t(~(1u<<(k&15)));}
};
static std::vector<Sq*> freeSq;
static Sq* newSq(){
    if(freeSq.empty()){Sq*p=(Sq*)::operator new(sizeof(Sq)*64,std::align_val_t(64));for(int i=0;i<64;i++)freeSq.push_back(p+i);}
    Sq*s=freeSq.back();freeSq.pop_back();return s;
}
static inline void drop(Sq*s){if(s&&--s->ref==0)freeSq.push_back(s);}
struct Board{
    Sq*p[N];D news[N];
    Board(){for(int i=0;i<N;i++){p[i]=nullptr;news[i]=0;}}
    Board(const Board&o){std::memcpy(p,o.p,sizeof p);std::memcpy(news,o.news,sizeof news);for(auto q:p)if(q)q->ref++;}
    Board&operator=(const Board&o)=delete;
    ~Board(){for(auto q:p)drop(q);}
    Sq&edit(int i){Sq*s=p[i];if(s->ref>1){Sq*t=newSq();std::memcpy((void*)t,s,sizeof(Sq));t->ref=1;s->ref--;p[i]=t;}return *p[i];}
    void set(int i,Sq*s){drop(p[i]);p[i]=s;}
};
template<class T>static inline void bins(const Sq&s,T f){for(int w=0;w<NB;w++)for(unsigned u=s.live[w];u;u&=u-1)f(16*w+__builtin_ctz(u));}
static uint64_t nmessages; static int maxAge;                // for information only
static void box(Sq&s){
    F lo=set1(INF),hi=set1(-INF);D a=0;int c=0;
    bins(s,[&](int k){F z=load(s.z[k]);lo=min_(lo,z);hi=max_(hi,z);a+=s.area[k];c++;});
    alignas(64) float l[16],h[16];store(l,lo);store(h,hi);
    s.lx=s.ly=INF;s.hx=s.hy=-INF;
    for(int i=0;i<8;i++){s.lx=std::min(s.lx,l[i]);s.hx=std::max(s.hx,h[i]);s.ly=std::min(s.ly,l[8+i]);s.hy=std::max(s.hy,h[8+i]);}
    s.tot=a;s.count=c;
}
// Nine corners x,y in order (counterclockwise): store eight by prolonging the two neighbours of one edge i-j until they
// meet in u. Every stored corner is within r per coordinate of the exact corner that it stands for. The tests below
// hold for all exact corners within that distance: i and j lie inside h-u-o, and h and o remain convex corners. So the
// polygon with u contains the exact nine-corner polygon, and u stands for itself.
static bool reduce9(const D*x,const D*y,int age,float*out){
    const D r=(age+1)*DRIFT;
    D best=1e9;float qx=0,qy=0;int at=-1;
    auto len=[](D a,D b){return std::sqrt(a*a+b*b);};
    for(int i=0;i<9;i++){
        const int h=(i+8)%9,j=(i+1)%9,o=(i+2)%9,hh=(i+7)%9,oo=(i+3)%9;
        const D px=x[i]-x[h],py=y[i]-y[h],ex=x[j]-x[i],ey=y[j]-y[i],rx=x[o]-x[j],ry=y[o]-y[j],lp=len(px,py),lr=len(rx,ry);
        if(lp<1e-5||lr<1e-5)continue;
        const D c=(px*ry-py*rx)/(lp*lr),d=(px*rx+py*ry)/(lp*lr); // sine and cosine of the angle between the neighbours
        if(c<1e-3)continue;
        D s1=5*r,s2=5*r,ux=0,uy=0,al=0;                          // both lines move outwards by s1 and s2
        for(int round=0;round<3;round++){
            al=((ex*ry-ey*rx)/lr+s2-s1*d)/c;
            ux=x[i]+(al*px+s1*py)/lp;uy=y[i]+(al*py-s1*px)/lp;
            s1=r*(2.9*len(ux-x[h],uy-y[h])/lp+1.5)+2e-7;s2=r*(2.9*len(ux-x[o],uy-y[o])/lr+1.5)+2e-7;
        }
        if(al<0||al>4*lp)continue;
        const float fx=float(ux),fy=float(uy);ux=fx;uy=fy;
        const D add=(ux-x[i])*ey-(uy-y[i])*ex;                   // twice the added area
        if(!(add<best))continue;
        const D lu=len(ux-x[h],uy-y[h]),lv=len(ux-x[o],uy-y[o]);
        if(!((uy-y[h])*px-(ux-x[h])*py<=-(r*(2.829*lu+1.415*lp)+4*r*r+1e-12)))continue;   // i inside, seen from h
        if(!((uy-y[o])*rx-(ux-x[o])*ry<=-(r*(2.829*lv+1.415*lr)+4*r*r+1e-12)))continue;   // j inside, seen from o
        auto corner=[&](int a,int b,D cx,D cy,bool before){      // a-b-u or u-b-a turns left at b
            D dx=x[b]-x[a],dy=y[b]-y[a],fx=cx-x[b],fy=cy-y[b];
            const D t=before?dx*fy-dy*fx:fx*dy-fy*dx;
            return t>=(4*r+1e-7)*(len(dx,dy)+len(fx,fy))+4*r*r+1e-12;
        };
        if(!corner(hh,h,ux,uy,true)||!corner(oo,o,ux,uy,false))continue;
        best=add;qx=fx;qy=fy;at=i;
    }
    if(at<0)return false;
    int n=0;
    for(int i=0;i<9;i++){
        if(i==at){out[n]=qx;out[8+n++]=qy;}
        else if(i!=(at+1)%9){out[n]=float(x[i]);out[8+n++]=float(y[i]);}
    }
    return true;
}
static float area2(const float*z,int n){float r=0;for(int i=1;i+1<n;i++)r+=(z[i]-z[0])*(z[9+i]-z[8])-(z[8+i]-z[8])*(z[i+1]-z[0]);return r;}
// Sixteen angles at once. X,Y: corners (NV places), Bd[v]: angles for which corner v is out of reach of every half
// plane of the union. each(step) calls step(nx,ny,bound) for all half planes. The run of excluded corners is replaced
// by the first points of the two adjacent edges that a half plane reaches. Returns the changed angles.
// X,Y are relative to the mark of the square itself, the half planes are given for X+ox, Y+oy.
template<int NV,class Each>static unsigned shorten(Sq&s,int k0,const F*X,const F*Y,const unsigned*Bd,unsigned todo,F ox,F oy,float keep,Each each){
    unsigned S[NV],T[NV],acc=0,two=0;
    for(int v=0;v<NV;v++){S[v]=Bd[v]&~Bd[v?v-1:NV-1];T[v]=Bd[v]&~Bd[v+1<NV?v+1:0];two|=acc&S[v];acc|=S[v];}
    todo&=~two;                                  // two separate runs: keep the old polygon
    for(int t=0;t<16;t++)if(s.age[k0+t]>=MAXAGE&&(todo>>t&1))todo&=~(1u<<t);
    if(!todo)return 0;
    const F zero=set1(0),one=set1(1),tiny=set1(1e-7f);
    F ax=zero,ay=zero,bx=zero,by=zero,px=zero,py=zero,qx=zero,qy=zero;   // a -> b behind the run, p -> q before it
    for(int v=0;v<NV;v++){
        const int w=v+1<NV?v+1:0,u=v?v-1:NV-1;
        ax=blend(T[v],ax,X[v]);ay=blend(T[v],ay,Y[v]);bx=blend(T[v],bx,X[w]);by=blend(T[v],by,Y[w]);
        px=blend(S[v],px,X[v]);py=blend(S[v],py,Y[v]);qx=blend(S[v],qx,X[u]);qy=blend(S[v],qy,Y[u]);
    }
    // c = a+t1(b-a) and d = p+t2(q-p) start at the good corners and move back whenever a half plane contains them
    const F ex=bx-ax,ey=by-ay,fx=qx-px,fy=qy-py;
    F t1=one,t2=one,cx=bx,cy=by,dx=qx,dy=qy;         // relative to the own mark
    F ux=cx+ox,uy=cy+oy,wx=dx+ox,wy=dy+oy;           // the same points for the tests
    each([&](F nx,F ny,F th){
        const F g=fma_(nx,ux,fms_(ny,uy,th)),h=fma_(nx,wx,fms_(ny,wy,th));
        if(!(ge(max_(g,h),tiny)&todo))return;
        const unsigned m=ge(g,tiny)&todo,n=ge(h,tiny)&todo;
        if(m){const F ga=fma_(nx,ax+ox,fms_(ny,ay+oy,th));t1=blend(m,t1,t1*(ga/(ga-g)));cx=blend(m,cx,fma_(t1,ex,ax));cy=blend(m,cy,fma_(t1,ey,ay));ux=cx+ox;uy=cy+oy;}
        if(n){const F gp=fma_(nx,px+ox,fms_(ny,py+oy,th));t2=blend(n,t2,t2*(gp/(gp-h)));dx=blend(n,dx,fma_(t2,fx,px));dy=blend(n,dy,fma_(t2,fy,py));wx=dx+ox;wy=dy+oy;}
    });
    // areas of the new polygons
    F sum=zero,vx=X[0]-ax,vy=Y[0]-ay;
    const F x0=vx,y0=vy;
    for(int v=0;v<NV;v++){
        const int w=v+1<NV?v+1:0;
        const F wx=w?X[w]-ax:x0,wy=w?Y[w]-ay:y0;
        const unsigned m=~(Bd[v]|Bd[w])&0xffff;
        sum=blend(m,sum,sum+fms_(vx,wy,vy*wx));vx=wx;vy=wy;
    }
    {const F rx=dx-ax,ry=dy-ay,sx=cx-ax,sy=cy-ay,tx=qx-ax,ty=qy-ay;
     sum=sum+fms_(tx,ry,ty*rx)+fms_(rx,sy,ry*sx)+fms_(sx,ey,sy*ex);}
    const F old=load(s.area+k0);
    unsigned ok=~ge(sum,old*set1(keep))&todo;
    if(!ok)return 0;
    // new corners that coincide with a good one are not stored twice
    const F snap=set1(SNAP);
    const unsigned da=ge(snap,max_(abs_(cx-bx),abs_(cy-by)))&ok,db=ge(snap,max_(abs_(dx-qx),abs_(dy-qy)))&ok;
    alignas(64) float r[4][16],ar[16];
    store(r[0],cx);store(r[1],cy);store(r[2],dx);store(r[3],dy);store(ar,sum);
    unsigned done=0;
    for(unsigned u=ok;u;u&=u-1){
        const int t=__builtin_ctz(u),k=k0+t,n=s.n[k];
        unsigned bad=0;for(int v=0;v<n;v++)bad|=((Bd[v]>>t)&1)<<v;
        const float q[4]={r[0][t],r[1][t],r[2][t],r[3][t]};
        const int left=LEFT[n][bad],m=left+2;
        if(((da|db)>>t&1)||m>8){
            const float*z=s.z[k];const int l=RUNL[n][bad];const bool a=da>>t&1,b=db>>t&1;
            D x[9],y[9];int c=0;
            if(!a){x[c]=q[0];y[c++]=q[1];}
            for(int i=1;i<=left;i++){const int v=(l+i)%n;x[c]=z[v];y[c++]=z[8+v];}
            if(!b){x[c]=q[2];y[c++]=q[3];}
            alignas(64) float o[16];
            if(c<3)continue;
            if(c==9){if(!reduce9(x,y,s.age[k],o))continue;c=8;}
            else for(int i=0;i<8;i++){o[i]=float(x[std::min(i,c-1)]);o[8+i]=float(y[std::min(i,c-1)]);}
            const float g=area2(o,c);if(!(g<s.area[k]*keep))continue;
            std::memcpy(s.z[k],o,64);s.n[k]=uint8_t(c);s.area[k]=g;
        }else{
            store(s.z[k],rebuild(s.z[k],ORDER[n][bad].i,q));s.n[k]=uint8_t(m);s.area[k]=ar[t];
        }
        s.age[k]++;if(s.age[k]>maxAge)maxAge=s.age[k];
        done|=1u<<t;
    }
    return done;
}
template<int NV>static inline void corners(const Sq&s,int k0,F*X,F*Y){
    F a[16];for(int t=0;t<16;t++)a[t]=load(s.z[k0+t]);
    transpose(a);for(int v=0;v<NV;v++){X[v]=a[v];Y[v]=a[8+v];}
}
static inline int most(const Sq&s,int k0,unsigned bits){int m=5;for(unsigned u=bits;u;u&=u-1)m=std::max(m,int(s.n[k0+__builtin_ctz(u)]));return m;}
// ---------------------------------------------------------------- conditions on one square alone
// Gives the corners of block k0 that violate condition r. Conditions 0..3: the own mark is within OWN along a side
// direction. For every close mark: if it belongs to another square it lies outside this square (one condition),
// otherwise it is not nearer than the own mark (four conditions, one per signed side direction).
struct Close{D x,y;bool used;};
template<int NV>static bool single(Sq&s,int k0,unsigned bits,const Close*cl,int ncl,int rounds,float keep,unsigned&gone){
    const F zero=set1(0),low=set1(-EPS);
    F X[8],Y[8];
    bool any=false;gone=0;
    while(rounds--){
        corners<NV>(s,k0,X,Y);
        F P[NV][4];                           // projections on the side directions 0, 1 at both ends
        for(int v=0;v<NV;v++)for(int a=0;a<2;a++)for(int m=0;m<2;m++)P[v][2*a+m]=fma_(load(OX[4*a+m]+k0),X[v],load(OY[4*a+m]+k0)*Y[v]);
        // first look at everything, then cut with the violated conditions one after the other
        unsigned char list[4+4*32];int nl=0;
        const F w0=load(OWA[0]+k0),w1=load(OWA[1]+k0),f0=load(FRA[0]+k0),f1=load(FRA[1]+k0),o0=load(OPA[0]+k0),o1=load(OPA[1]+k0);
        for(int m=0;m<4;m++){
            unsigned bad=0;
            for(int v=0;v<NV;v++){const F p=P[v][m&1],q=P[v][2+(m&1)];bad|=~ge(m<2?max_(w0-p,w1-q):max_(w0+p,w1+q),low);}
            if(bad&bits)list[nl++]=(unsigned char)m;
        }
        for(int c=0;c<ncl;c++){
            const F gx=set1(float(cl[c].x)),gy=set1(float(cl[c].y));
            F q[4];for(int a=0;a<2;a++)for(int m=0;m<2;m++)q[2*a+m]=fma_(load(OX[4*a+m]+k0),gx,load(OY[4*a+m]+k0)*gy);
            unsigned bad[4]={0,0,0,0};
            for(int v=0;v<NV;v++){
                const F n0=max_(abs_(P[v][0]-q[0]),abs_(P[v][1]-q[1])),n1=max_(abs_(P[v][2]-q[2]),abs_(P[v][3]-q[3]));
                if(cl[c].used)bad[0]|=~ge(max_(n0-f0,n1-f1),low);
                else for(int m=0;m<4;m++){const F p=P[v][m&1],r=P[v][2+(m&1)];bad[m]|=~ge(m<2?max_(n0+o0-p,n1+o1-r):max_(n0+o0+p,n1+o1+r),low);}
            }
            for(int m=0;m<(cl[c].used?1:4);m++)if(bad[m]&bits)list[nl++]=(unsigned char)(4+4*c+m);
        }
        if(!nl)break;
        bool change=false;
        for(int h=0;h<nl;h++){
            if(h)corners<NV>(s,k0,X,Y);
            const int r=list[h];F nx[8],ny[8],th[8];int nh=0;
            if(r<4)for(int a=0;a<2;a++){nx[nh]=zero-load(OX[4*a+r]+k0);ny[nh]=zero-load(OY[4*a+r]+k0);th[nh++]=zero-load(OWA[a]+k0);}
            else{
                const Close&c=cl[(r-4)>>2];const int m=(r-4)&3;const F gx=set1(float(c.x)),gy=set1(float(c.y));
                for(int t=0;t<8;t++){
                    const F wx=load(OX[t]+k0),wy=load(OY[t]+k0),wg=fma_(wx,gx,wy*gy);const int a=t>>2;
                    if(c.used){nx[nh]=wx;ny[nh]=wy;th[nh++]=wg+load(FRA[a]+k0);}
                    else{nx[nh]=wx-load(OX[4*a+m]+k0);ny[nh]=wy-load(OY[4*a+m]+k0);th[nh++]=wg-load(OPA[a]+k0);}
                }
            }
            unsigned Bd[NV],some=0,all=bits;
            for(int v=0;v<NV;v++){
                F g=set1(-INF);for(int e=0;e<nh;e++)g=max_(g,fma_(nx[e],X[v],fms_(ny[e],Y[v],th[e])));
                Bd[v]=~ge(g,low)&bits;some|=Bd[v];all&=Bd[v];
            }
            if(!some)continue;
            if(all){for(unsigned u=all;u;u&=u-1)s.kill(k0+__builtin_ctz(u));gone|=all;bits&=~all;change=true;if(!bits)return true;}
            some&=~all;
            if(some){
                const unsigned d=shorten<NV>(s,k0,X,Y,Bd,some,zero,zero,keep,[&](auto step){for(int e=0;e<nh;e++)step(nx[e],ny[e],th[e]);});
                if(d){change=true;any=true;if(NV<8&&most(s,k0,d)>NV)return single<8>(s,k0,bits,cl,ncl,rounds+1,keep,gone)||true;}
            }
        }
        if(gone)any=true;
        if(!change)break;
    }
    return any;
}
static int closeMarks(int i,U used,Close*c){int n=0;for(int t:CLOSE[i])c[n++]={MX[t]-MX[i],MY[t]-MY[i],bool(used>>t&1)};return n;}
// all angles in "which" of square i; false: no angle is left
static bool conditions(Sq&s,int i,U used,int rounds,bool onlyDirty){
    Close c[32];const int n=closeMarks(i,used,c);
    for(int w=0;w<NB;w++){
        const unsigned bits=s.live[w]&(onlyDirty?s.dirty[w]:0xffff);s.dirty[w]=0;
        if(!bits)continue;
        unsigned gone;
        const int nv=most(s,16*w,bits);
        if(nv<=6)single<6>(s,16*w,bits,c,n,rounds,.999f,gone);else single<8>(s,16*w,bits,c,n,rounds,.999f,gone);
    }
    if(s.empty())return false;
    box(s);return true;
}
static Sq* initial(int i,U used){ // shared; the caller must add a reference
    static std::map<U,Sq*> cache[N];
    const U key=used&CLOSESET[i];
    auto it=cache[i].find(key);if(it!=cache[i].end())return it->second;
    Sq*s=newSq();std::memset((void*)s,0,sizeof(Sq));s->ref=1;
    const float R=float(OWN*1.41422+1e-4);
    for(int k=0;k<K;k++){
        const D w=HALF-WALLW[k]+1e-6;
        const float a=std::max(-R,float(-w-MX[i]-1e-6)),b=std::min(R,float(w-MX[i]+1e-6)),c=std::max(-R,float(-w-MY[i]-1e-6)),d=std::min(R,float(w-MY[i]+1e-6));
        if(a>=b||c>=d)continue;
        float*z=s->z[k];const float x[4]={a,b,b,a},y[4]={c,c,d,d};
        for(int v=0;v<8;v++){z[v]=x[std::min(v,3)];z[8+v]=y[std::min(v,3)];}
        s->n[k]=4;s->area[k]=2*(b-a)*(d-c);s->live[k>>4]|=uint16_t(1u<<(k&15));
    }
    if(s->empty()||!conditions(*s,i,used,4,false))s=nullptr;
    return cache[i][key]=s;
}
// ---------------------------------------------------------------- one square seen from another
struct Cap{
    alignas(64) float TT[8][K];              // bound along the side directions of a receiving square in bin k
    alignas(64) float E[NC];                 // bound for the side directions of the source, coarse directions
    alignas(64) float ex[MAXDIR],ey[MAXDIR],ee[MAXDIR],ej[MAXDIR]; // the same for the directions that matter
    int nx;
};
static void makeCap(Sq&s,Cap&c){
    alignas(64) float left[NC+1],right[NC+1],own[QC][32],side[QC][32];
    const F inf=set1(INF),zero=set1(0);
    constexpr int H=NC/32;                   // vectors for half of the coarse directions
    F lo[2*H],le[2*H],ri[2*H];
    for(int g=0;g<2*H;g++)lo[g]=le[g]=ri[g]=inf;
    unsigned char have[QC];
    for(int q=0;q<QC;q++){
        const unsigned alive=(s.live[q*B>>4]>>(q*B&15))&((1u<<B)-1);
        have[q]=(unsigned char)alive;
        if(!alive)continue;
        F ac[2*H],o0=inf,o1=inf,s0=inf,s1=inf;
        for(int g=0;g<2*H;g++)ac[g]=inf;
        const F X0=load(GX[q]),Y0=load(GY[q]),X1=load(GX[q]+16),Y1=load(GY[q]+16);
        for(unsigned a=alive;a;a&=a-1){
            const int r=__builtin_ctz(a),k=q*B+r,n=s.n[k];const float*z=s.z[k];
            for(int g=0;g<H;g++){
                const F X=load(CX+16*g),Y=load(CY+16*g);
                F m=fma_(X,set1(z[0]),Y*set1(z[8])),w=m;
                for(int v=1;v<n;v++){const F t=fma_(X,set1(z[v]),Y*set1(z[8+v]));m=min_(m,t);w=max_(w,t);}
                const F W=load(WC[k]+16*g);w=zero-w;
                ac[g]=min_(ac[g],m+W);ac[g+H]=min_(ac[g+H],w+W);
                lo[g]=min_(lo[g],m-W);lo[g+H]=min_(lo[g+H],w-W);
            }
            F m0=fma_(X0,set1(z[0]),Y0*set1(z[8])),m1=fma_(X1,set1(z[0]),Y1*set1(z[8]));
            for(int v=1;v<n;v++){const F x=set1(z[v]),y=set1(z[8+v]);m0=min_(m0,fma_(X0,x,Y0*y));m1=min_(m1,fma_(X1,x,Y1*y));}
            m0=m0+load(WG[k]);m1=m1+load(WG[k]+16);
            o0=min_(o0,m0);o1=min_(o1,m1);
            unsigned mk=3u<<r;mk|=mk<<8;
            s0=maskmin(s0,mk,m0);s1=maskmin(s1,mk,m1);
        }
        store(own[q],o0);store(own[q]+16,o1);store(side[q],s0);store(side[q]+16,s1);
        // bins of this block may not be interpolated across this block
        unsigned ml[2*H],mr[2*H];for(int g=0;g<2*H;g++)ml[g]=mr[g]=0xffff;
        for(int m=0;m<4;m++){const int a=m*QC+q,b=(a+1)%NC;ml[a>>4]&=~(1u<<(a&15));mr[b>>4]&=~(1u<<(b&15));}
        for(int g=0;g<2*H;g++){le[g]=maskmin(le[g],ml[g],ac[g]);ri[g]=maskmin(ri[g],mr[g],ac[g]);}
    }
    for(int g=0;g<2*H;g++){store(left+16*g,le[g]);store(right+16*g,ri[g]);store(s.low+16*g,lo[g]);}
    right[NC]=right[0];
    s.haslow=true;
    // A: bounds along the side directions of a receiver, directions inside a block from its two ends.
    // S: side directions of the source itself. Both ordered [quarter turn][angle].
    constexpr int PAD=K+17;
    alignas(64) static float A[4][PAD+15],S[4][PAD+15],TL[4][PAD+15],TR[4][PAD+15];
    for(int m=0;m<4;m++){
        S[m][0]=INF;
        for(int q=0;q<QC;q++){
            const float u=left[m*QC+q],v=right[m*QC+q+1],*o=own[q]+8*m,*w=side[q]+8*m;float*p=A[m]+q*B,*f=S[m]+q*B;
            if(u<INF&&v<INF)for(int r=0;r<B;r++)p[r]=(u*(B-r)+v*r)*(1.0f/B)-1e-6f;
            else{for(int r=0;r<B;r++)p[r]=INF;p[0]=u;}
            if(have[q]){for(int r=0;r<B;r++)p[r]=std::min(p[r],o[r]);f[0]=std::min(f[0],w[0]);for(int r=1;r<=B;r++)f[r]=w[r];}
            else for(int r=1;r<=B;r++)f[r]=INF;
        }
    }
    for(int m=0;m<4;m++){A[m][K]=A[(m+1)&3][0];for(int q=0;q<QC;q++)c.E[m*QC+q]=S[m][q*B];}
    for(int m=0;m<4;m++){float&t=c.E[m*QC];t=std::min(t,S[(m+3)&3][K]);}
    for(int m=0;m<4;m++)for(int k=0;k<K;k+=16){store(TL[m]+k,load(A[m]+k));storeu(TR[m]+k,loadu(A[m]+k+1));}
    // Between two directions of the same octant every half plane whose bound lies above the chord of the two bounds is
    // covered by those two. A few directions are enough: no value between two of them is more than TOLK below the chord,
    // and all bounds are lowered by TOLK.
    int nx=0;
    for(int o=0;o<2;o++)for(int k=o*K/2;k<(o+1)*K/2;){
        auto alive=[&](int k){return s.live[k>>4]>>(k&15)&1;};
        if(!alive(k)){k++;continue;}
        const int c0=k;do k++;while(k%BK&&alive(k));
        const int c1=k;                          // bins c0..c1-1, directions c0..c1
        for(int m=0;m<4;m++){
            const float*v=S[m],*x=LAM[o];float*tl=TL[m],*tr=TR[m];
            auto add=[&](int e){const int j=(e+m*K)%NF;c.ex[nx]=float(FXD[j]);c.ey[nx]=float(FYD[j]);c.ej[nx]=float(e);c.ee[nx++]=v[e]-TOLK;};
            add(c0);
            for(int h=c0;h<c1;){
                const float*rl=RLAM[o][h],v0=v[h]-TOLK;
                float sl[BK+1],mn=INF;int g=h+1;
                for(int e=h+1;e<=c1;e++){
                    if((v[e]-v[h])*rl[e-h]<=mn)g=e;
                    mn=std::min(mn,(v[e]-v0)*rl[e-h]);sl[e-h]=mn;
                }
                add(g);
                // a receiver whose own side direction lies inside the run splits it there
                tl[h]=std::min(tl[h],v0);
                for(int e=h+1;e<g;e++)tl[e]=std::min(tl[e],v0+sl[e-h]*(x[e]-x[h])-1e-6f);
                const float v1=v[g]-TOLK;mn=INF;
                tr[g-1]=std::min(tr[g-1],v1);
                for(int e=g-1;e>h;e--){mn=std::min(mn,(v[e]-v1)*RLAM[o][e][g-e]);tr[e-1]=std::min(tr[e-1],v1+mn*(x[g]-x[e])-1e-6f);}
                h=g;
            }
        }
    }
    insist(nx<=MAXDIR-16,"directions");
    c.nx=nx;
    const F slack=set1(SLACK),slk2=set1(SLACK+2e-6f);
    for(int a=nx;a<((nx+15)&~15);a++){c.ex[a]=c.ey[a]=0;c.ee[a]=INF;c.ej[a]=-1;}
    for(int a=0;a<nx;a+=16)store(c.ee+a,load(c.ee+a)-slk2);
    for(int g=0;g<NC;g+=16)store(c.E+g,load(c.E+g)-slack);
    for(int m=0;m<4;m++)for(int k=0;k<K;k+=16){store(c.TT[m]+k,load(TL[m]+k)+load(OR[m]+k)-slack);store(c.TT[4+m]+k,load(TR[m]+k)+load(OR[4+m]+k)-slack);}
}
// widths of a square with the grid angle j along the directions of one vector, times two
static inline F widths(F x,F y,int j){const F u=set1(UX[j]),v=set1(UY[j]);return abs_(fma_(x,u,y*v))+abs_(fms_(x,v,y*u));}
struct Work{                                 // what the blocks of angles share
    const Sq*s;Sq*w;const Cap*c;F dx,dy;bool changed;
    int nd;alignas(64) float kx[MAXDIR],ky[MAXDIR],ke[MAXDIR],kj[MAXDIR];
};
template<int NV>static void block(Work&W,int k0,unsigned bits){
    F X0[8],Y0[8],X[8],Y[8];const Cap&c=*W.c;const int nd=W.nd;
    corners<NV>(*W.s,k0,X0,Y0);
    for(int v=0;v<NV;v++){X[v]=X0[v]+W.dx;Y[v]=Y0[v]+W.dy;}
    const F low=set1(-EPS);
    alignas(64) float TH[MAXDIR][16];
    for(int e=0;e<nd;e++)store(TH[e],load(WT[int(W.kj[e])]+k0)+set1(W.ke[e]));
    F M[NV];
    for(int t=0;t<8;t++){
        const F nx=load(OX[t]+k0),ny=load(OY[t]+k0),th=load(c.TT[t]+k0);
        #pragma GCC unroll 8
        for(int v=0;v<NV;v++){const F g=fma_(nx,X[v],fms_(ny,Y[v],th));M[v]=t?max_(M[v],g):g;}
    }
    unsigned Bd[NV],any=0,all=bits;
    for(int v=0;v<NV;v++){
        unsigned u=~ge(M[v],low)&bits;
        for(int e=0;u&&e<nd;){
            const F x=X[v],y=Y[v];F m=M[v];
            for(const int h=std::min(e+8,nd);e<h;e++)m=max_(m,fma_(set1(W.kx[e]),x,fms_(set1(W.ky[e]),y,load(TH[e]))));
            M[v]=m;u=~ge(m,low)&bits;
        }
        Bd[v]=u;any|=u;all&=u;
    }
    if(!any)return;
    if(!W.w){W.w=newSq();std::memcpy((void*)W.w,W.s,sizeof(Sq));W.w->ref=1;W.s=W.w;}
    Sq&s=*W.w;
    if(all){s.live[k0>>4]&=uint16_t(~all);W.changed=true;any&=~all;if(!any)return;}
    const unsigned d=shorten<NV>(s,k0,X0,Y0,Bd,any,W.dx,W.dy,0.99999f,[&](auto step){
        for(int t=0;t<8;t++)step(load(OX[t]+k0),load(OY[t]+k0),load(c.TT[t]+k0));
        for(int e=0;e<nd;e++)step(set1(W.kx[e]),set1(W.ky[e]),load(TH[e]));
    });
    if(d){W.changed=true;s.dirty[k0>>4]|=uint16_t(d);}
}
static inline float hmin8(const float*a){float r=a[0];for(int i=1;i<8;i++)r=a[i]<r?a[i]:r;return r;}
static inline float hmax8(const float*a){float r=a[0];for(int i=1;i<8;i++)r=a[i]>r?a[i]:r;return r;}
// Square i must keep clear of square j, whose bounds are in c. false: impossible.
static bool receive(Board&b,int i,int j,const Cap&c,float gate){
    const Sq*s=b.p[i];
    const float dx=float(MX[i]-MX[j]),dy=float(MY[i]-MY[j]);
    const F DX=set1(dx),DY=set1(dy),half=set1(0.5f);
    if(s->haslow)for(int g=0;g<NC;g+=16){
        const F v=fma_(load(CX+g),DX,fma_(load(CY+g),DY,load(s->low+g)));
        if(ge(v,load(c.E+g)))return true;    // one direction separates the two squares in every remaining position
    }
    nmessages++;
    Work W;W.s=s;W.w=nullptr;W.c=&c;W.changed=false;W.dx=DX;W.dy=DY;
    // directions that can reach the bounding box of the receiver
    alignas(64) float fx[MAXDIR],fy[MAXDIR],fe[MAXDIR],fj[MAXDIR];int n1=0;
    {
        const F lx=set1(s->lx+dx),hx=set1(s->hx+dx),ly=set1(s->ly+dy),hy=set1(s->hy+dy);
        for(int a=0;a<c.nx;a+=16){
            const F X=load(c.ex+a),Y=load(c.ey+a),E=load(c.ee+a);
            const unsigned m=ge(max_(X*lx,X*hx)+max_(Y*ly,Y*hy),E+half);   // half widths are at least 1/2
            if(!m)continue;
            compress(fx+n1,m,X);compress(fy+n1,m,Y);compress(fe+n1,m,E);compress(fj+n1,m,load(c.ej+a));n1+=__builtin_popcount(m);
        }
        for(int a=n1;a<((n1+15)&~15);a++){fx[a]=fy[a]=0;fe[a]=INF;fj[a]=-1;}
    }
    uint16_t live[NB];std::memcpy(live,s->live,sizeof live);
    for(int w=0;w<NB;w++){
        const unsigned bits=live[w];const int k0=16*w;
        if(!bits)continue;
        // only directions that reach the polygons of this block
        F lo=set1(INF),hi=set1(-INF);
        for(unsigned u=bits;u;u&=u-1){const F z=load(W.s->z[k0+__builtin_ctz(u)]);lo=min_(lo,z);hi=max_(hi,z);}
        alignas(64) float l[16],h[16];store(l,lo);store(h,hi);
        const F lx=set1(hmin8(l)+dx),hx=set1(hmax8(h)+dx),ly=set1(hmin8(l+8)+dy),hy=set1(hmax8(h+8)+dy);
        const F ja=set1(float(k0)),jb=set1(float(k0+16)),one=set1(1);
        int n=0;
        for(int a=0;a<n1;a+=16){
            const F X=load(fx+a),Y=load(fy+a),E=load(fe+a),jj=load(fj+a);
            F q=min_(widths(X,Y,k0),widths(X,Y,k0+16));
            q=blend(ge(jj,ja)&ge(jb,jj),q,one);  // parallel to a side at some angle of the block
            const unsigned m=ge(max_(X*lx,X*hx)+max_(Y*ly,Y*hy),fma_(half,q,E-set1(3*EPS)));
            if(!m)continue;
            const int t=__builtin_popcount(m);
            compress(W.kx+n,m,X);compress(W.ky+n,m,Y);compress(W.ke+n,m,E);compress(W.kj+n,m,jj);n+=t;
        }
        W.nd=n;
        switch(most(*W.s,k0,bits)){case 5:block<5>(W,k0,bits);break;case 6:block<6>(W,k0,bits);break;case 7:block<7>(W,k0,bits);break;default:block<8>(W,k0,bits);}
    }
    Sq*w=W.w;
    if(!W.changed){if(w)drop(w);return true;}
    if(w->empty()){drop(w);return false;}
    const D old=w->tot;box(*w);
    if(w->tot>old*gate){drop(w);return true;}
    b.set(i,w);
    b.news[i]+=(old-w->tot)/old;
    return true;
}
