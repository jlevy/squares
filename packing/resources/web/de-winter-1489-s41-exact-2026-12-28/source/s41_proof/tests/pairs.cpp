// Two squares that touch exactly: the second one must satisfy at least one of the bounds sent by the first one, and
// must stay inside its polygon when these bounds are applied. Also brute force for the step with nine corners.
#define NO_MAIN
#include "../checker/check.cpp"
#include "outside.h"
#include <fstream>
#include <random>
typedef long double L;
static mt19937_64 rng;
static L rnd(L a,L b){return a+(b-a)*(L)(rng()>>11)/9007199254740992.0L;}
static L hw(L ux,L uy,L a){return 0.5L*(fabsl(ux*cosl(a)+uy*sinl(a))+fabsl(-ux*sinl(a)+uy*cosl(a)));} // half width along (ux,uy)
static L ANG[K+1];
static void place(Sq&s,int k,const vector<pair<L,L>>&p){ // counterclockwise corners
    int n=int(p.size());for(int v=0;v<8;v++){const auto&q=p[min(v,n-1)];s.z[k][v]=float(q.first);s.z[k][8+v]=float(q.second);}
    s.n[k]=uint8_t(n);s.age[k]=0;s.area[k]=area2(s.z[k],n);s.live[k>>4]|=uint16_t(1u<<(k&15));
}
static vector<pair<L,L>> convex(L cx,L cy,L size){ // corners on an ellipse
    int n=3+rng()%6;vector<L> a(n);for(auto&t:a)t=rnd(0,2*M_PIl);sort(a.begin(),a.end());
    L rx=size*powl(10,rnd(-1.5L,0)),ry=size,h=rnd(0,M_PIl);vector<pair<L,L>> p;
    for(L t:a){L x=rx*cosl(t),y=ry*sinl(t);p.push_back({cx+x*cosl(h)-y*sinl(h),cy+x*sinl(h)+y*cosl(h)});}
    return p;
}
static void clearSq(Sq&s){std::memset((void*)&s,0,sizeof(Sq));s.ref=1;}
// source: random runs of bins, polygons that vary slowly or wildly with the angle
static void source(Sq&s){
    clearSq(s);int runs=1+rng()%3;
    const L size=powl(10,rnd(-4.5L,-0.7L)),wander=size*powl(10,rnd(-3,0.3L));L cx=rnd(-.4L,.4L),cy=rnd(-.4L,.4L);
    while(runs--){
        int len=1+(rng()%3?rng()%20:rng()%K),a=rng()%K;auto shape=convex(0,0,size);
        for(int k=a;k<min(K,a+len);k++){
            if(rng()%4==0)shape=convex(0,0,size*powl(10,rnd(-1,0)));
            cx+=rnd(-wander,wander);cy+=rnd(-wander,wander);auto p=shape;for(auto&q:p){q.first+=cx;q.second+=cy;}
            place(s,k,p);
        }
    }
}
static L pickAngle(int k){int r=rng()%6;return r==0?ANG[k]:r==1?ANG[k+1]:r==2?(ANG[k]+ANG[k+1])/2:rnd(ANG[k],ANG[k+1]);}
int main(int argc,char**argv)try{
    double limit=argc>1?stod(argv[1]):30;const unsigned long long seed=argc>2?stoull(argv[2]):1;rng.seed(seed);
    {ifstream f("trees.txt");insist(bool(f),"trees.txt");setup(readMarks(f));}
    for(int k=0;k<=K;k++)ANG[k]=atan2l(FYD[k],FXD[k]);
    double t0=clock();uint64_t caps=0,contacts=0,applied=0,cut=0,nine=0,nineOk=0,nineTried=0;L low=9,far=0;
    static Cap c;static Sq S;
    while((clock()-t0)/CLOCKS_PER_SEC<limit*.8){
        source(S);vector<int> alive;bins(S,[&](int k){alive.push_back(k);});
        makeCap(S,c);caps++;
        for(int m=0;m<150;m++){
            int l=alive[rng()%alive.size()];const float*z=S.z[l];int v=rng()%S.n[l];L qx=z[v],qy=z[8+v];
            if(rng()%4==0){int w=(v+1)%S.n[l];L t=rnd(0,1);qx+=t*(z[w]-qx);qy+=t*(z[8+w]-qy);}
            L phi=pickAngle(l);
            int k=rng()%3==0?l:rng()%2?min(K-1,max(0,l+int(rng()%7)-3)):rng()%K;
            L th=pickAngle(k);if(rng()%8==0&&phi>=ANG[k]&&phi<=ANG[k+1])th=phi;
            const bool own=rng()%2;int turn=rng()%4;                 // separating side: of the receiver or of the source
            L a=(own?th:phi)+turn*M_PIl/2,ux=cosl(a),uy=sinl(a),w=0.5L+hw(ux,uy,own?phi:th),side=rnd(-1.05L,1.05L);
            if(rng()%3==0)side=(rng()%2?1:-1)*(0.5L+rnd(-.2L,.2L));
            L px=qx+w*ux-side*uy,py=qy+w*uy+side*ux;contacts++;
            L best=-9;
            for(int t=0;t<8;t++)best=max(best,(L)OX[t][k]*px+(L)OY[t][k]*py-(L)c.TT[t][k]);
            for(int e=0;e<c.nx;e++)best=max(best,(L)c.ex[e]*px+(L)c.ey[e]*py-(L)c.ee[e]-(L)WT[int(c.ej[e])][k]);
            low=min(low,best);
            // apply the bounds to a polygon of the receiver that contains this position
            if(m%5)continue;
            int i,j;do{j=rng()%N;i=NEAR[j][rng()%NEAR[j].size()];}while(rng()%50&&(fabsl(px+MX[j]-MX[i])>.7L||fabsl(py+MY[j]-MY[i])>.7L));
            const L x=px+MX[j]-MX[i],y=py+MY[j]-MY[i];if(fabsl(x)>.7L||fabsl(y)>.7L)continue;
            Board b;Sq*R=newSq();clearSq(*R);b.p[i]=R;Sq*Q=newSq();std::memcpy((void*)Q,&S,sizeof(Sq));Q->ref=1;b.p[j]=Q;
            const L size=powl(10,rnd(-5,-0.5L));
            const bool alone=rng()%2;
            for(int r=k/16*16;r<k/16*16+16;r++)if(!alone&&r!=k&&rng()%3==0)place(*R,r,convex(rng()%2?x:rnd(-.6L,.6L),rng()%2?y:rnd(-.6L,.6L),powl(10,rnd(-4,-0.5L))));
            vector<pair<L,L>> p;
            for(int tries=0;;tries++){
                L cx=x+rnd(-size,size),cy=y+rnd(-size,size);p=convex(cx,cy,2*size);bool in=true;
                for(size_t q=0;q<p.size();q++){auto&A=p[q],&B=p[(q+1)%p.size()];if((L)(float(B.first)-(L)float(A.first))*(y-float(A.second))-(L)(float(B.second)-(L)float(A.second))*(x-float(A.first))<0)in=false;}
                if(in)break;if(tries>200){p.clear();break;}
            }
            if(p.empty())continue;
            place(*R,k,p);box(*R);applied++;
            insist(receive(b,i,j,c,1.f),"no angle left");
            const Sq&T=*b.p[i];insist(T.live[k>>4]>>(k&15)&1,"angle dropped");if(T.age[k])cut++;
            far=max(far,outsideBy(T,k,x,y));
        }
    }
    printf("seed %llu, %d angle steps: %llu sources, %llu touching pairs: smallest margin %.2Le (built-in allowance %.2e); %llu applied, %llu cut, largest distance outside %.2Le\n",seed,K,(unsigned long long)caps,(unsigned long long)contacts,low,(double)SLACK,(unsigned long long)applied,(unsigned long long)cut,far);
    bool ok=low>=(L)SLACK-1.6e-6L&&far<=2e-6L;
    // nine corners: the exact corners are anywhere within r of the stored ones
    L out=0;
    while((clock()-t0)/CLOCKS_PER_SEC<limit){
        vector<L> a(9);for(auto&t:a)t=rnd(0,2*M_PIl);sort(a.begin(),a.end());
        const L size=powl(10,rnd(-3,-0.3L)),rx=size*powl(10,rnd(-1.5L,0)),cx=rnd(-.4L,.4L),cy=rnd(-.4L,.4L);const int age=rng()%200;const L r=(age+1)*(L)DRIFT;
        D x[9],y[9];for(int v=0;v<9;v++){x[v]=float(cx+rx*cosl(a[v]));y[v]=float(cy+size*sinl(a[v]));}
        float o[16];nine++;if(!reduce9(x,y,age,o))continue;nineOk++;
        // which edge was removed: the other seven corners must be unchanged and in order
        int at=-1,ways=0;
        for(int i=0;i<9;i++){int n=0;bool same=true;for(int v=0;v<9;v++){if(v==(i+1)%9)continue;if(v!=i&&(o[n]!=float(x[v])||o[8+n]!=float(y[v])))same=false;n++;}if(same){at=i;ways++;}}
        insist(ways>0,"other corners changed");if(ways>1)continue;
                for(int rep=0;rep<20;rep++){
            L X[9],Y[9],P[8],Q[8];for(int v=0;v<9;v++){X[v]=x[v]+(rng()%2?r:-r);Y[v]=y[v]+(rng()%2?r:-r);}
            // is the exact nine-corner polygon convex? otherwise it cannot occur
            bool conv=true;for(int v=0;v<9&&conv;v++){int w=(v+1)%9;for(int z=0;z<9;z++)if(z!=v&&z!=w&&(X[w]-X[v])*(Y[z]-Y[v])-(Y[w]-Y[v])*(X[z]-X[v])<0)conv=false;}
            if(!conv)continue;
            nineTried++;
            int n=0;for(int v=0;v<9;v++){if(v==(at+1)%9)continue;if(v==at){P[n]=o[n];Q[n]=o[8+n];}else{P[n]=X[v];Q[n]=Y[v];}n++;}
            for(int v=0;v<9;v++)for(int e=0;e<8;e++){int f=(e+1)%8;L ex=P[f]-P[e],ey=Q[f]-Q[e],g=(ex*(Y[v]-Q[e])-ey*(X[v]-P[e]))/hypotl(ex,ey);if(g<-out)out=-g;}
        }
    }
    printf("nine corners: %llu polygons, %llu replaced, %llu exact versions tried, exact corners outside by at most %.2Le\n",(unsigned long long)nine,(unsigned long long)nineOk,(unsigned long long)nineTried,out);
    ok=ok&&out<=1e-13L;
    // one square alone: positions exactly at the limit of a condition (wall, own mark, other marks) must stay
    uint64_t single1=0,limits=0;L gone=0;t0=clock();
    while((clock()-t0)/CLOCKS_PER_SEC<limit*.4){
        const int i=rng()%N;U used=U(1)<<i;for(int t:CLOSE[i])if(rng()%8)used|=U(1)<<t;
        const Sq*s=initial(i,used);single1++;
        for(int m=0;m<60;m++){
            const int k=rng()%K;const L th=pickAngle(k),c=cosl(th),q=sinl(th),w=0.5L*(c+q);
            auto dist=[&](L x,L y){return max(fabsl(x*c+y*q),fabsl(-x*q+y*c));};
            auto valid=[&](L x,L y){
                if(max(fabsl(x+MX[i]),fabsl(y+MY[i]))>6.9267L/2-w)return false;
                const L own=dist(x,y);if(own>0.494301L)return false;
                for(int t:CLOSE[i]){const L d=dist(x-(MX[t]-MX[i]),y-(MY[t]-MY[i]));if(d<((used>>t&1)?0.5L:own))return false;}
                return true;
            };
            L ax=rnd(-.7L,.7L),ay=rnd(-.7L,.7L);if(!valid(ax,ay))continue;
            L bx=rnd(-1,1),by=rnd(-1,1);if(valid(bx,by))continue;
            for(int r=0;r<80;r++){const L x=(ax+bx)/2,y=(ay+by)/2;if(valid(x,y))ax=x,ay=y;else bx=x,by=y;}
            limits++;
            if(!s||!(s->live[k>>4]>>(k&15)&1)){gone=max(gone,1.0L);continue;}
            gone=max(gone,outsideBy(*s,k,ax,ay));
        }
    }
    printf("one square: %llu sets of marks, %llu limit positions, largest distance outside %.2Le\n",(unsigned long long)single1,(unsigned long long)limits,gone);
    ok=ok&&gone<=2e-6L;
    puts(ok?"pairs: all fine":"pairs: FAULT");return ok?0:1;
}catch(const exception&e){printf("pairs: FAULT %s\n",e.what());return 1;}
