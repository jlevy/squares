// Finds shorter trees. The proof does not depend on this program: run.py checks whatever trees it gets.
// The occupancy splits of the old tree are kept. Below them every split is chosen by trying many of them for a few
// steps and taking the one that shrinks both halves most.
// Usage: KEEPN=40 SPREADN=16 ./search < trees > new-trees   (with -DKBINS=320 for the tight cases)
#define NO_MAIN
#include "../checker/check.cpp"
#include <ctime>
namespace search {
static double lap(){return double(clock())/CLOCKS_PER_SEC;}
static int INNER=60,LOOK=6,LOOK2=30,TOP=6,ROOTTOP=10,KEEPN=20,SPREADN=8;static double RATIO=.8,BIG=30;
static double potential(const Board&b,U used){double p=0;for(U u=used;u;u&=u-1){const Sq&s=*b.p[__builtin_ctzll(u)];p+=log(s.tot);}return p;}
struct Cand{int i,d;double t,s;};
static void midpoints(const Board&b,int i,double*mid,double*score){
    const Sq&s=*b.p[i];
    double lo[4],hi[4],sum[4]={0,0,0,0};int cnt=0;for(int d=0;d<4;d++)lo[d]=1e9,hi[d]=-1e9;
    bins(s,[&](int k){for(int d=0;d<4;d++){double a=1e9,z=-1e9;for(int v=0;v<s.n[k];v++){double w=BX[d]*s.z[k][v]+BY[d]*s.z[k][8+v];a=min(a,w);z=max(z,w);}lo[d]=min(lo[d],a);hi[d]=max(hi[d],z);sum[d]+=z-a;}cnt++;});
    for(int d=0;d<4;d++){score[d]=(hi[d]-lo[d]-RATIO*sum[d]/cnt)*(d>1?.7071:1);mid[d]=(hi[d]+lo[d])/2+BX[d]*MX[i]+BY[d]*MY[i];}
}
static uint64_t probes,nodesDone;
static Cap caps[N];static bool haveCap[N];           // bounds of all squares at the current node
static double probe(const Board&b,U used,Cand&c,int look,double base,double best){
    double g[2];
    for(int e=0;e<2;e++){
        Board x=b;probes++;
        bool live=restrictTo(x,used,{c.i,c.d,c.t},e);
        if(live)for(int j:NEAR[c.i])if(used>>j&1){
            if(apart(x,c.i,j))continue;
            if(!haveCap[j]){makeCap(*x.p[j],caps[j]);haveCap[j]=true;}
            if(!receive(x,c.i,j,caps[j],.999f)){live=false;break;}
        }
        if(live)live=refresh(x,used,c.i);
        if(live){x.news[c.i]=1;live=run(x,used,look,TOL1,KEEP1);}
        g[e]=live?max(.01,min(BIG*.7,base-potential(x,used))):BIG;
        if(e==0&&g[0]*BIG*.7<best)return g[0]*g[0];
    }
    return g[0]*g[1];
}
struct Out{string s;int dots=0;};
static int MAXDEPTH=24;
static bool build(const Board&b,U used,int depth,const vector<Cand>*parent,Out&o){
    if(depth>MAXDEPTH)return false;
    nodesDone++;
    // candidates: the best ones of the parent and those with the largest spread, or everything at the start
    vector<Cand> c;double mid[N][4],sc[N][4];
    for(U u=used;u;u&=u-1){int i=__builtin_ctzll(u);midpoints(b,i,mid[i],sc[i]);}
    bool in[N][4]={};
    if(parent)for(auto&q:*parent){if((int)c.size()>=KEEPN)break;if(in[q.i][q.d]||sc[q.i][q.d]<=0)continue;in[q.i][q.d]=true;c.push_back({q.i,q.d,mid[q.i][q.d],0});}
    {vector<Cand> a;for(U u=used;u;u&=u-1){int i=__builtin_ctzll(u);for(int d=0;d<4;d++)if(!in[i][d]&&sc[i][d]>0)a.push_back({i,d,mid[i][d],sc[i][d]});}
     sort(a.begin(),a.end(),[](const Cand&a,const Cand&b){return a.s>b.s;});
     size_t n=parent?SPREADN:a.size();for(size_t q=0;q<min(n,a.size());q++)c.push_back(a[q]);}
    if(c.empty())return false;
    for(auto&h:haveCap)h=false;
    const double base=potential(b,used);double best=0;
    for(auto&q:c){q.s=probe(b,used,q,LOOK,base,best);best=max(best,q.s);}
    auto better=[](const Cand&a,const Cand&b){return a.s>b.s;};
    sort(c.begin(),c.end(),better);
    vector<Cand> f(c.begin(),c.begin()+min<size_t>(c.size(),parent?TOP:ROOTTOP));
    best=0;for(auto&q:f){q.s=probe(b,used,q,LOOK2,base,best);best=max(best,q.s);}
    sort(f.begin(),f.end(),better);
    const Cand p=f[0];const long t=lround(p.t*4e6);
    // order handed to the children: the finalists first
    {vector<Cand> r=f;for(auto&q:c){bool seen=false;for(auto&w:f)seen|=w.i==q.i&&w.d==q.d;if(!seen)r.push_back(q);}c.swap(r);}
    o.s+=" "+to_string(p.i)+":"+to_string(p.d)+":"+to_string(t);
    for(int e=0;e<2;e++){
        Board x=b;
        bool live=restrictTo(x,used,{p.i,p.d,t/4e6},e)&&pull(x,used,p.i)&&run(x,used,INNER,TOL1,KEEP1);
        if(live){Board y=x;live=run(y,used,360-INNER,TOL1,KEEP1)&&run(y,used,450,TOL2,KEEP2);}
        if(!live){o.s+=" .";o.dots++;continue;}
        if(!build(x,used,depth+1,&c,o))return false;
    }
    return true;
}
// Old trees: occupancy splits and the splits above them stay, everything below is searched again.
struct Node{int i,d;long t;U required;int child[2],dots;bool occ;string text;};
struct Tree{
    vector<Node> nodes;
    int read(istringstream&in,const Choices&o){
        U any=0;for(U m:o)any|=m;
        int idx=int(nodes.size());nodes.push_back({-1,0,0,ALL^any,{0,0},0,false,""});
        string s;insist(bool(in>>s),"truncated");nodes[idx].text=s;
        if(s=="."){nodes[idx].dots=1;return idx;}
        if(s=="s"){nodes[idx].i=-2;nodes[idx].occ=true;return idx;}
        int i,d;long t;char a,b;istringstream f(s);insist(bool(f>>i>>a>>d>>b>>t),"split");
        nodes[idx].i=i;nodes[idx].d=d;nodes[idx].t=t;nodes[idx].occ=d==5;
        for(int e=0;e<2;e++){
            Choices c;if(d==5)for(U m:o)if(int(m>>i&1)==e)c.push_back(m);
            int k=read(in,d==5?c:o);nodes[idx].child[e]=k;nodes[idx].dots+=nodes[k].dots;nodes[idx].occ|=nodes[k].occ;
        }
        return idx;
    }
    // b: state at the start of the node, before its own propagation
    bool redo(Board&b,int k,bool root,Out&o){
        const Node n=nodes[k];U used=n.required;
        if(n.i==-2){o.s+=" s";return true;}
        if(!run(b,used,root?360:INNER,TOL1,KEEP1)){ // closed at once: one leaf, unless skipped parts must stay visible
            if(!n.occ){o.s+=" .";o.dots++;return true;}
        }
        if(!n.occ){
            {Board y=b;if(!run(y,used,360-(root?0:INNER),TOL1,KEEP1)||!run(y,used,450,TOL2,KEEP2)){o.s+=" .";o.dots++;return true;}}
            return build(b,used,0,nullptr,o);
        }
        o.s+=" "+n.text;
        for(int e=0;e<2;e++){
            int t=n.child[e];if(nodes[t].i==-2){o.s+=" s";continue;}
            Board c=b;
            bool live=n.d==5?extend(c,used,nodes[t].required):restrictTo(c,used,{n.i,n.d,n.t/4e6},e)&&pull(c,used,n.i);
            if(!live){keepShape(t,o);continue;}
            if(!redo(c,t,false,o))return false;
        }
        return true;
    }
    void keepShape(int k,Out&o){ // already impossible: smallest tree with the same skipped assignments
        const Node&n=nodes[k];
        if(n.i==-2){o.s+=" s";return;}
        if(!n.occ){o.s+=" .";o.dots++;return;}
        o.s+=" "+n.text;for(int e=0;e<2;e++)keepShape(n.child[e],o);
    }
};
}
int main()try{
    using namespace search;
    auto env=[](const char*n,auto&v){if(const char*s=getenv(n))v=stod(s);};
    env("INNER",INNER);env("LOOK",LOOK);env("LOOK2",LOOK2);env("TOP",TOP);env("ROOTTOP",ROOTTOP);env("KEEPN",KEEPN);env("SPREADN",SPREADN);env("RATIO",RATIO);
    setup(readMarks(cin));string line;
    int tot=0,old=0,open=0;double t00=lap();
    while(getline(cin,line)){
        istringstream in(line);int row;in>>row;U h;in>>hex>>h>>dec;
        Choices raw;choose(h,4,0,raw);search::Tree t;t.read(in,raw);
        Board b;Out o;double t0=lap();bool ok=true;
        if(!initialize(b,t.nodes[0].required))t.keepShape(0,o);else ok=t.redo(b,0,true,o);
        if(ok){cout<<row<<" "<<hex<<h<<dec<<o.s<<" ;"<<endl;tot+=o.dots;old+=t.nodes[0].dots;}else{cout<<"OPEN "<<row<<endl;open++;}
        cerr<<row<<" "<<(ok?o.dots:-1)<<"/"<<t.nodes[0].dots<<" "<<lap()-t0<<"\n";
    }
    cerr<<"total old "<<old<<" new "<<tot<<" open "<<open<<" time "<<lap()-t00<<" probes "<<probes<<" inner nodes "<<nodesDone<<"\n";
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
