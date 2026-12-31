// A diagnostic build of Joost de Winter's check.cpp, by lane-r1523. It decides nothing.
//
// check.cpp is included unmodified (its path is given as -DCHECK_CPP="..."), with its
// main left out and its own PROBE hook defined. The hook is called with the eight corner
// sums of every box at the two places where check.cpp compares them with the target.
// This program records the largest corner sum of the whole cover, to compare with 2^62:
// part() of check.cpp adds two corner sums in a signed 64-bit integer before halving,
// which is finding F1 of the review of issue 1454. It also records the smallest excess
// over the target among the sums that reach it.
//
// One thread. Usage: maxsum witness.txt
#include <cstdint>
template<class B,class P,class V>void probe(const B&,const P&,V);
#define PROBE probe
#define NO_MAIN
#include CHECK_CPP
static I largest=0,calls=0,tightest=INT64_MAX,negative=0;
template<class B,class P,class V>void probe(const B&,const P&,V sum){
 calls++;I hi=most(sum),lo=least(sum);if(hi>largest)largest=hi;if(lo<0)negative++;
 if(lo>=target&&lo-target<tightest)tightest=lo-target;}
int main(int c,char**v){
 if(c!=2)return 2;W margin;if(!readWitness(v[1],margin))return 2;cover();Work*w=new Work;I done=0;
 for(size_t j=0;j<regions.size();j++){I left=LIMIT;if(!prove(*w,{regions[j].x,regions[j].y,0},slopes[regions[j].k],true,left)){cout<<"UNDECIDED region "<<j<<endl;return 1;}done++;}
 const double two62=4611686018427387904.0;
 cout<<"MAXSUM n "<<tiles<<" regions "<<done<<" boxes "<<w->boxes<<" depth "<<w->deepest<<" probe calls "<<calls
     <<" largest corner sum "<<largest<<" over 2^62 "<<double(largest)/two62<<" negative minima "<<negative
     <<" smallest excess over the target "<<tightest<<" target "<<target<<endl;}
