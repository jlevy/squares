// Real, non-overlapping unit squares on the board must never be excluded: the known packing of 41 squares and variants
// of it (squares removed, moved, turned and pushed until they touch), followed through the steps of the checker.
#define NO_MAIN
#include "../checker/check.cpp"
#include "outside.h"
#include <fstream>
#include <random>
typedef long double L;
struct Tile{L x,y,a;};
static mt19937_64 rng;
static L rnd(L a,L b){return a+(b-a)*(L)(rng()>>11)/9007199254740992.0L;}
static const L HB=6.9267L/2;
// largest separation over the four side directions of both squares (>=0: interiors disjoint)
static L gapOf(const Tile&p,const Tile&q){
    L best=-9;
    for(int s=0;s<2;s++){
        const Tile&a=s?q:p,&b=s?p:q;
        L c=cosl(a.a),n=sinl(a.a),dx=b.x-a.x,dy=b.y-a.y;
        L r=0.5L*(fabsl(cosl(b.a-a.a))+fabsl(sinl(b.a-a.a)));
        L u=fabsl(dx*c+dy*n)-0.5L-r,v=fabsl(-dx*n+dy*c)-0.5L-r;
        best=max(best,max(u,v));
    }
    return best;
}
static L wallGap(const Tile&p){L w=0.5L*(fabsl(cosl(p.a))+fabsl(sinl(p.a)));return HB-w-max(fabsl(p.x),fabsl(p.y));}
static bool fits(const vector<Tile>&t,int i,const Tile&p){
    if(wallGap(p)<0)return false;
    for(size_t j=0;j<t.size();j++)if((int)j!=i){L dx=t[j].x-p.x,dy=t[j].y-p.y;if(dx*dx+dy*dy<2.0001L&&gapOf(p,t[j])<0)return false;}
    return true;
}
static uint64_t checks=0,configs=0,extended=0,halved=0;
#ifdef SHARP
static L farthest=0;static const L ALLOW=4e-6L;
#endif
static vector<Tile> tile;static int owner[N];
static void verify(const Board&b,U used,const char*where){
    for(U u=used;u;u&=u-1){
        int i=__builtin_ctzll(u);const Tile&t=tile[owner[i]];const Sq&s=*b.p[i];
        L a=fmodl(t.a,M_PIl/2);if(a<0)a+=M_PIl/2;if(a>=M_PIl/2)a-=M_PIl/2;
        bool ok=false;
        for(int k=0;k<K&&!ok;k++){
            L lo=atan2l(FYD[k],FXD[k]),hi=atan2l(FYD[k+1],FXD[k+1]);
            for(int w=0;w<2&&!ok;w++){L v=a+(w?M_PIl/2:0);if(v<lo-1e-15L||v>hi+1e-15L)continue;
            if(!(s.live[k>>4]>>(k&15)&1))continue;
            const L dist=outsideBy(s,k,t.x-MX[i],t.y-MY[i]);
#ifdef SHARP
            farthest=max(farthest,dist);ok=dist<=ALLOW;}
#else
            ok=dist<=1.5L*(s.age[k]+1)*DRIFT+1e-7L;}
#endif
        }
        checks++;
        if(!ok){
            printf("LOST square at mark %d after %s: angle %.12Lf centre %.12Lf %.12Lf squares %zu config %llu\n",i,where,a,t.x,t.y,tile.size(),(unsigned long long)configs);
            for(int k=0;k<K;k++){L lo=atan2l(FYD[k],FXD[k]),hi=atan2l(FYD[k+1],FXD[k+1]);if(a<lo-0.02L||a>hi+0.02L)continue;
                printf(" bin %d [%.6Lf %.6Lf] alive %d n %d age %d worst",k,lo,hi,s.live[k>>4]>>(k&15)&1,s.n[k],s.age[k]);
                L x=t.x-MX[i],y=t.y-MY[i],w=9;for(int q=0;q<s.n[k];q++){int r=(q+1)%s.n[k];L ex=(L)s.z[k][r]-s.z[k][q],ey=(L)s.z[k][8+r]-s.z[k][8+q],l=hypotl(ex,ey);if(l>0)w=min(w,(ex*(y-s.z[k][8+q])-ey*(x-s.z[k][q]))/l);}
                printf(" %.3Le\n",w);}
            for(size_t q=0;q<tile.size();q++)for(size_t r=0;r<q;r++){L g=gapOf(tile[q],tile[r]);if(g<-1e-15L)printf(" overlap %zu %zu %.3Le\n",q,r,g);}
            throw runtime_error("a real configuration was excluded");
        }
    }
}
int main(int argc,char**argv)try{
    {ifstream f("trees.txt");insist(bool(f),"trees.txt");setup(readMarks(f));}
    vector<Tile> base;
    {ifstream f("tests/packing.txt");L x,y,c,s;while(f>>x>>y>>c>>s)base.push_back({x,y,atan2l(s,c)});}
    insist(base.size()==41,"packing");
    double limit=argc>1?stod(argv[1]):60;const unsigned long long seed=argc>2?stoull(argv[2]):1;rng.seed(seed);
    double t0=clock();int full=0,byHoles[46]={0};
    while((clock()-t0)/CLOCKS_PER_SEC<limit){
        // a symmetric copy, some squares removed, random moves, then pushes until contact
        tile=base;int sym=rng()%8;
        for(auto&t:tile){if(sym&1){t.x=-t.x;t.a=-t.a;}if(sym&2){t.y=-t.y;t.a=-t.a;}if(sym&4){swap(t.x,t.y);t.a=M_PIl/2-t.a;}}
        int remove=rng()%4==0?0:rng()%14;
        while(remove--)tile.erase(tile.begin()+rng()%tile.size());
        if(rng()%8==0){L e=rnd(0,1e-7);for(auto&t:tile){t.x*=1+e;t.y*=1+e;}}
        int moves=(rng()%3)*400;L size=powl(10,rnd(-4,-0.7L));
        for(int m=0;m<moves;m++){int i=rng()%tile.size();Tile p=tile[i];p.x+=rnd(-size,size);p.y+=rnd(-size,size);if(rng()%2)p.a+=rnd(-size,size);if(fits(tile,i,p))tile[i]=p;}
        int pushes=rng()%3*40;
        for(int m=0;m<pushes;m++){
            int i=rng()%tile.size();L d=rnd(0,2*M_PIl),lo=0,hi=0.3L,dx=cosl(d),dy=sinl(d),da=rng()%3?0:rnd(-1,1);
            if(rng()%2){dx=(rng()%3)-1.0L;dy=(rng()%3)-1.0L;}
            for(int r=0;r<60;r++){L mid=(lo+hi)/2;Tile p=tile[i];p.x+=mid*dx;p.y+=mid*dy;p.a+=mid*da;if(fits(tile,i,p))lo=mid;else hi=mid;}
            Tile p=tile[i];p.x+=lo*dx;p.y+=lo*dy;p.a+=lo*da;if(fits(tile,i,p))tile[i]=p;
        }
        U used=0;bool good=true;
        for(size_t q=0;q<tile.size()&&good;q++){
            const Tile&t=tile[q];if(wallGap(t)<-1e-12L)good=false;
            L best=9;int at=-1;L c=cosl(t.a),s=sinl(t.a);
            for(int i=0;i<N;i++){L dx=MX[i]-t.x,dy=MY[i]-t.y,r=max(fabsl(dx*c+dy*s),fabsl(-dx*s+dy*c));if(r<best){best=r;at=i;}}
            insist(best<=0.4943L,"covering radius");
            insist(!(used>>at&1),"two squares with one mark");
            used|=U(1)<<at;owner[at]=int(q);
        }
        if(!good)continue;
        configs++;if(tile.size()==41)full++;byHoles[45-__builtin_popcountll(used)]++;
        {   // some marks are still undecided at first and turn out to be occupied later, as in a tree
            U prev=used;int hide=1+rng()%6;
            while(hide--&&(prev&(prev-1))){int i;do i=rng()%N;while(!(prev>>i&1));prev&=~(U(1)<<i);}
            Board b;insist(initialize(b,prev),"initial domain empty");
            insist(run(b,prev,rng()%120,.02,KEEP1),"propagation with undecided marks excluded a real configuration");verify(b,prev,"run with undecided marks");
            insist(extend(b,prev,used),"occupied marks excluded a real configuration");verify(b,used,"occupied marks");extended++;
            insist(run(b,used,100,.01,KEEP2),"propagation after occupied marks excluded a real configuration");verify(b,used,"run after occupied marks");
            if(rng()%2==0){Board c=b;insist(!refine(c,used,6),"halving closed a case with a real configuration");halved++;}
        }
        // now the propagation, in the usual and in random order, with random splits that keep the truth
        Board b;insist(initialize(b,used),"initial domain empty");verify(b,used,"start");
        static Cap c;
        for(int round=0;round<3;round++){
            Board x=b;bool usual=rng()%2;
            if(usual){insist(run(x,used,150,.02,KEEP1),"propagation excluded a real configuration");verify(x,used,"run");}
            else for(int m=0;m<60;m++){
                int j;do j=rng()%N;while(!(used>>j&1));
                insist(refresh(x,used,j),"conditions excluded");verify(x,used,"conditions");
                makeCap(*x.p[j],c);
                for(int i:NEAR[j])if(used>>i&1){insist(receive(x,i,j,c,.99999f),"message excluded a real configuration");}
                verify(x,used,"messages");
            }
            for(int m=0;m<12;m++){
                int i;do i=rng()%N;while(!(used>>i&1));
                const Sq&s=*x.p[i];int d=rng()%4;L v=BX[d]*tile[owner[i]].x+BY[d]*tile[owner[i]].y;
                L lo=1e9,hi=-1e9;bins(s,[&](int k){for(int q=0;q<s.n[k];q++){L w=BX[d]*(s.z[k][q]+MX[i])+BY[d]*(s.z[k][8+q]+MY[i]);lo=min(lo,w);hi=max(hi,w);}});
                L t=rng()%2?(lo+hi)/2:v+rnd(-1e-6L,1e-6L);if(rng()%4==0)t=v;
                int side=v>=t?0:1;
                insist(restrictTo(x,used,{i,d,(double)t},side),"split excluded");
                // the threshold is rounded to a double: skip the check when the truth is on the wrong side by rounding
                verify(x,used,"split");
                if(rng()%2)insist(pull(x,used,i),"pull excluded");
                insist(run(x,used,40,.005,KEEP2),"propagation after a split excluded a real configuration");
                verify(x,used,"run after split");
            }
        }
    }
    printf("seed %llu, %d angle steps: %llu configurations (%d with all 41 squares), %llu positions checked, %llu messages, largest age %d: none lost\n",seed,K,(unsigned long long)configs,full,(unsigned long long)checks,(unsigned long long)nmessages,maxAge);
    printf("marks that turned out to be occupied: %llu times, halving: %llu times\n",(unsigned long long)extended,(unsigned long long)halved);
    printf("empty marks:");for(int i=0;i<=45;i++)if(byHoles[i])printf(" %d:%d",i,byHoles[i]);puts("");
#ifdef SHARP
    printf("largest distance outside: %.1Le\n",farthest);
#endif
}catch(const exception&e){fprintf(stderr,"FAIL %s\n",e.what());return 1;}
