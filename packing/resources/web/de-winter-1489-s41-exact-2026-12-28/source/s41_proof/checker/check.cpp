// Checks trees of case distinctions: every end case must lead to a contradiction.
// Input: 45 lines with the marks (times 4,000,000), then one tree per line (see cases.py for the notation).
// Output: "PASS <receipt> <contradictions>" or "OPEN <number>" per tree. ARGUMENT.md explains why PASS is a proof.
#include "engine.h"
#include <iostream>
#include <set>
#include <sstream>
using namespace std;
// These settings decide how much work is done, never what counts as a contradiction.
static const int DEPTH=8,PER_LEAF=20;
static const double TOL1=.02,TOL2=.002,TOL3=.0001;
static const float KEEP1=.998f,KEEP2=.9996f,KEEP3=.9999f;

static bool apart(const Board&b,int i,int j){ // too far apart to matter
    const Sq&p=*b.p[i],&q=*b.p[j];float dx=float(MX[i]-MX[j]),dy=float(MY[i]-MY[j]);const float g=1.5f;
    return p.lx+dx>q.hx+g||q.lx>p.hx+dx+g||p.ly+dy>q.hy+g||q.ly>p.hy+dy+g;
}
static bool refresh(Board&b,U used,int i){
    unsigned any=0;for(auto d:b.p[i]->dirty)any|=d;if(!any)return true;
    return conditions(b.edit(i),i,used,1,true);
}
static void (*hook)(const Board&,U,const char*,int,int)=nullptr; // for tests
// Squares whose domain shrank tell their neighbours, the most promising one first. false: contradiction.
static bool run(Board&b,U used,int count,double tol,float keep){
    static Cap c;
    while(count-->0){
        int j=-1;double high=0;
        for(U u=used;u;u&=u-1){
            int i=__builtin_ctzll(u);if(b.news[i]<=tol)continue;
            const Sq&s=*b.p[i];double span=double(s.hx)-s.lx+s.hy-s.ly,key=b.news[i]/(span+.02);
            if(key>high){high=key;j=i;}
        }
        if(j<0)break;
        if(!refresh(b,used,j))return false;
        if(hook)hook(b,used,"conditions",j,-1);
        makeCap(*b.p[j],c);
        b.news[j]=0;
        for(int i:NEAR[j])if(used>>i&1){
            if(apart(b,i,j))continue;
            if(!receive(b,i,j,c,keep))return false;
            if(hook)hook(b,used,"message",i,j);
        }
    }
    return true;
}
static bool initialize(Board&b,U used){
    for(U u=used;u;u&=u-1){int i=__builtin_ctzll(u);Sq*s=initial(i,used);if(!s)return false;s->ref++;b.set(i,s);b.news[i]=1;}
    return true;
}
// more marks turn out to be occupied
static bool extend(Board&b,U prev,U used){
    U added=used&~prev;if(!added)return true;
    for(U u=added;u;u&=u-1){int i=__builtin_ctzll(u);Sq*s=initial(i,used);if(!s)return false;s->ref++;b.set(i,s);b.news[i]=1;}
    for(U u=prev;u;u&=u-1){
        int i=__builtin_ctzll(u);if(!(CLOSESET[i]&added))continue;
        if(!conditions(b.edit(i),i,used,2,false))return false;
        b.news[i]=1;
    }
    static Cap c;
    for(U u=added;u;u&=u-1){
        int i=__builtin_ctzll(u);
        for(int j:NEAR[i])if(prev>>j&1){if(apart(b,i,j))continue;makeCap(*b.p[j],c);if(!receive(b,i,j,c,KEEP1))return false;}
    }
    return true;
}
struct Split{int i,d;double t;};
static const double BX[4]={1,0,1,1},BY[4]={0,1,1,-1};
// The centre of square i lies on one side of a line: x*BX+y*BY >= t (side 0) or <= t (side 1).
static bool restrictTo(Board&b,U used,Split p,int side){
    Sq&s=b.edit(p.i);
    double x=side?-BX[p.d]:BX[p.d],y=side?-BY[p.d]:BY[p.d],t=side?-p.t:p.t;
    t-=x*MX[p.i]+y*MY[p.i]+(fabs(x)+fabs(y))*RHO+2e-6;
    const F nx=set1(float(x)),ny=set1(float(y)),th=set1(dn(t)),zero=set1(0),low=set1(-EPS);
    for(int w=0;w<NB;w++){
        const unsigned bits=s.live[w];if(!bits)continue;
        F X[8],Y[8];corners<8>(s,16*w,X,Y);
        unsigned Bd[8],any=0,all=bits;
        for(int v=0;v<8;v++){Bd[v]=~ge(fma_(nx,X[v],fms_(ny,Y[v],th)),low)&bits;any|=Bd[v];all&=Bd[v];}
        s.live[w]&=uint16_t(~all);any&=~all;
        if(any)s.dirty[w]|=uint16_t(shorten<8>(s,16*w,X,Y,Bd,any,zero,zero,.99999f,[&](auto step){step(nx,ny,th);}));
    }
    if(s.empty())return false;
    b.news[p.i]=1;
    return conditions(s,p.i,used,2,true);
}
// square i hears from all its neighbours
static bool pull(Board&b,U used,int i){
    static Cap c;
    for(int j:NEAR[i])if(used>>j&1){
        if(apart(b,i,j))continue;
        makeCap(*b.p[j],c);
        if(!receive(b,i,j,c,.999f))return false;
    }
    if(!refresh(b,used,i))return false;
    b.news[i]=1;
    return true;
}
// An end case that does not close directly is halved further, up to a depth. true: contradiction everywhere.
static bool refine(Board&b,U used,int depth){
    for(U u=used;u;u&=u-1)b.news[__builtin_ctzll(u)]=1;
    if(!run(b,used,800,TOL3,KEEP3))return true;
    if(depth==0)return false;
    Split best{-1,-1,0};double high=0;
    for(U u=used;u;u&=u-1){
        int i=__builtin_ctzll(u);const Sq&s=*b.p[i];
        for(int d=0;d<4;d++){
            double lo=1e9,hi=-1e9,sum=0;int cnt=0;
            bins(s,[&](int k){double a=1e9,z=-1e9;for(int v=0;v<s.n[k];v++){double w=BX[d]*s.z[k][v]+BY[d]*s.z[k][8+v];a=min(a,w);z=max(z,w);}lo=min(lo,a);hi=max(hi,z);sum+=z-a;cnt++;});
            if(hi-lo<1e-6)continue;
            double score=hi-lo-.8*sum/cnt;if(d>1)score*=.7071;
            if(score>high){high=score;best={i,d,(hi+lo)/2+BX[d]*MX[i]+BY[d]*MY[i]};}
        }
    }
    if(best.i<0)return false;
    for(int e=0;e<2;e++){Board c=b;if(restrictTo(c,used,best,e)&&pull(c,used,best.i)&&!refine(c,used,depth-1))return false;}
    return true;
}
// ---------------------------------------------------------------- trees
typedef vector<U> Choices; // the possible sets of four empty marks
static void choose(U bits,int n,U set,Choices&out){
    if(!n){out.push_back(set);return;}
    while(__builtin_popcountll(bits)>=n){U b=bits&-bits;bits^=b;choose(bits,n-1,set|b,out);}
}
struct Node{int i,d;double t;U required;int child[2],dots;}; // i=-1: end case, i=-2: not treated here
struct Tree{
    vector<Node> nodes;set<U> skipped;int skips=0,closures=0,covered=0;
    int read(istringstream&in,const Choices&o,int depth){
        insist(!o.empty()&&depth<=64&&nodes.size()<1000000,"bad tree");
        U any=0;for(U m:o)any|=m;U used=ALL^any; // these marks are occupied in every remaining case
        int idx=int(nodes.size());nodes.push_back({-1,0,0,used,{0,0},0});
        string s;insist(bool(in>>s),"truncated");
        if(s=="."){nodes[idx].dots=1;return idx;}
        if(s=="s"){skips++;skipped.insert(o.begin(),o.end());nodes[idx].i=-2;return idx;}
        int i,d,t;char a,b;istringstream f(s);
        insist(bool(f>>i>>a>>d>>b>>t)&&f.eof()&&a==':'&&b==':',"split syntax");
        insist(i>=0&&i<N,"mark");
        if(d==5)insist(t==0,"occupancy");else insist(d>=0&&d<=3&&(used>>i&1)&&-32000000<t&&t<32000000,"spatial split");
        nodes[idx].i=i;nodes[idx].d=d;nodes[idx].t=t/4e6;
        for(int e=0;e<2;e++){
            Choices c;if(d==5)for(U m:o)if(int(m>>i&1)==e)c.push_back(m);
            int k=read(in,d==5?c:o,depth+1);nodes[idx].child[e]=k;nodes[idx].dots+=nodes[k].dots;
        }
        return idx;
    }
    void close(int k){int n=nodes[k].dots;if(n){closures++;covered+=n;}}
    bool prove(Board&b,int k){
        const Node n=nodes[k];U used=n.required;
        if(n.i==-2)return true;
        const int steps=k==0||n.i<0?360:min(360,PER_LEAF*max(n.dots-1,1));
        if(!run(b,used,steps,TOL1,KEEP1)){close(k);return true;}
        if(n.i==-1){
            if(!run(b,used,450,TOL2,KEEP2)||refine(b,used,DEPTH)){close(k);return true;}
            return false;
        }
        for(int e=0;e<2;e++){
            int t=n.child[e];if(nodes[t].i==-2)continue;
            Board c=b;
            bool live=n.d==5?extend(c,used,nodes[t].required):restrictTo(c,used,{n.i,n.d,n.t},e)&&pull(c,used,n.i);
            if(!live)close(t);else if(!prove(c,t))return false;
        }
        return true;
    }
    bool replay(int row,istringstream&in){
        U holes;insist(bool(in>>hex>>holes>>dec)&&!(holes&~ALL)&&__builtin_popcountll(holes)>=4,"mask");
        Choices raw;choose(holes,4,0,raw);read(in,raw,0);string s;
        insist(bool(in>>s)&&s==";"&&!(in>>s)&&nodes[0].dots>0&&raw.size()>skipped.size(),"end of the tree");
        Board b;
        if(!initialize(b,nodes[0].required))close(0);
        else if(!prove(b,0))return false;
        insist(nodes[0].dots==covered&&closures>0,"some end cases were not reached");
        cout<<"PASS "<<row<<" "<<hex<<holes<<dec<<" "<<nodes.size()<<" "<<covered<<" "<<skips<<" ";
        if(skipped.empty())cout<<"-";else for(auto i=skipped.begin();i!=skipped.end();++i)cout<<(i==skipped.begin()?"":",")<<hex<<*i<<dec;
        cout<<" "<<closures<<endl;
        return true;
    }
};
static vector<pair<D,D>> readMarks(istream&in){
    vector<pair<D,D>> marks(N);
    for(auto&p:marks){long a,b;insist(bool(in>>a>>b),"marks");p={a/4e6,b/4e6};}
    string line;getline(in,line);return marks;
}
#ifndef NO_MAIN
int main()try{
    setup(readMarks(cin));
    string line;int open=0;
    while(getline(cin,line)){
        istringstream in(line);int row;insist(bool(in>>row),"number of the tree");
        Tree t;if(!t.replay(row,in)){cout<<"OPEN "<<row<<endl;open++;}
    }
    cerr<<SIMD_NAME<<", "<<K<<" angle steps, "<<nmessages<<" messages, largest age "<<maxAge<<"\n";
    return open?1:0;
}catch(const exception&e){cerr<<"FAIL "<<e.what()<<endl;return 2;}
#endif
