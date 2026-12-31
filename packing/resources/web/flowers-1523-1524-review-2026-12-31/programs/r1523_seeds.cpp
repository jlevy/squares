// Where the cover of Joost de Winter's check.cpp works hardest, by lane-r1523. It decides nothing.
//
// check.cpp is included unmodified (its path is given as -DCHECK_CPP="..."), with its
// main left out and its own PROBE hook defined. For every box whose eight corner sums
// are compared with the target, the hook sees the box and the sums. This program keeps
// the boxes that were halved most often and, among those, the ones whose bound is nearest
// the target, and prints the pose at the middle of each: the slope and the centre, in
// units of 1/G. r1523_poses.py starts a search from these poses and measures the weight
// there itself; nothing of the bound is carried over.
//
// One thread. Usage: seeds witness.txt [how many, default 600]
#include <cstdint>
#include <set>
#include <tuple>
template<class B,class P,class V>void probe(const B&,const P&,V);
#define PROBE probe
#define NO_MAIN
#include CHECK_CPP
struct Seed{int depth;I excess;double t,x,y;bool operator<(const Seed&o)const{return tie(o.depth,excess,t,x,y)<tie(depth,o.excess,o.t,o.x,o.y);}};
static set<Seed> kept;static size_t room=600;
template<class B,class P,class V>void probe(const B&b,const P&p,V sum){
 I lo=least(sum);if(lo<target)return;
 double t=(double(p.t[0])+double(p.t[1]))/2/double(D);
 auto mid=[&](const Band&r){return ((double(r.a.q)+double(r.b.q))/2+(double(r.a.z)+double(r.b.z))/2*t)/double(FINE);};
 kept.insert({b.depth,lo-target,t,mid(b.x),mid(b.y)});if(kept.size()>room)kept.erase(prev(kept.end()));}
int main(int c,char**v){
 if(c<2)return 2;if(c>2)room=size_t(atol(v[2]));W margin;if(!readWitness(v[1],margin))return 2;cover();Work*w=new Work;
 for(size_t j=0;j<regions.size();j++){I left=LIMIT;if(!prove(*w,{regions[j].x,regions[j].y,0},slopes[regions[j].k],true,left)){cerr<<"UNDECIDED region "<<j<<endl;return 1;}}
 cout.precision(17);for(const Seed&s:kept)cout<<s.depth<<" "<<s.excess<<" "<<s.t<<" "<<s.x<<" "<<s.y<<"\n";}
