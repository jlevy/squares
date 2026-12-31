// Driver for r1523_trapdiff.py, by lane-r1523. It decides nothing.
// CHECK_CPP is a copy of check.cpp into which r1523_trapdiff.py has inserted three
// printing statements and two counters; the copy defines dbg, cntA and cntB.
// Usage: trace witness.txt region
#define NO_MAIN
#include CHECK_CPP
int main(int c,char**v){
 if(c!=3)return 2;long want=atol(v[2]);W margin;if(!readWitness(v[1],margin))return 2;cover();Work*w=new Work;
 for(size_t j=0;j<regions.size();j++){I left=LIMIT;dbg=long(j)==want;
  if(!prove(*w,{regions[j].x,regions[j].y,0},slopes[regions[j].k],true,left)){cout<<"UNDECIDED region "<<j<<endl;return 1;}}
 cout<<"TOTALS early exits at line 188: "<<cntA<<", at line 198: "<<cntB<<", boxes "<<w->boxes<<", depth "<<w->deepest<<endl;}
