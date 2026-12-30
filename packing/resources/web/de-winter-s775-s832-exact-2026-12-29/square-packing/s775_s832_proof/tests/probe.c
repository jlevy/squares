/* Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter. */
/* Reference-test interface. Main proof does not depend on this diagnostic harness. */
#define NO_MAIN
#include "../verify.c"
#include "../guidance.h"
#include <inttypes.h>
int main(int argc, char **argv){
  if(argc!=2 && argc!=3)die("usage: compare cert.txt [--hole]");
  FILE *fp=fopen(argv[1],"r");
  int k0=0,q0=0;char tag[16];long long scale;
  if(!fp||fscanf(fp,"%15s%d%d%lld",tag,&k0,&q0,&scale)!=4||strcmp(tag,"FINITE")||(k0!=28&&k0!=29)||q0!=24||scale!=(1LL<<32))die("header");
  SC=(i64)1<<32;SH=0;N=KK=k0;load_finite(fp);fclose(fp);
  NJ=(N+1)/2;tables();UMAX=isqrt2();
  if (argc==3) {
    if(strcmp(argv[2],"--hole"))die("invalid test");
    // All placements in this root lie inside the erased 36-by-36 cell corner.
    Box b0={0,ONE,0,ONE,0,(i64)1<<(M-6)};
    first_tilt=1;
    Stat a={0,0,0,0,INT64_MAX,{0,0,0,0,0,0},0}, f=a;
    search(b0,&a);
    // A guide may split the empty region, but cannot certify it.
    char sample[]="x00\n";
    int off[2]={0,4}; trees=sample; offsets=off;
    guided_search(b0,&f,0);
    if(a.open!=1 || f.open!=1 || a.leaves || f.leaves || a.special || f.special)
      die("empty corner was not rejected by both searches");
    puts("Empty corner rejected by both searches");
    return 0;
  }
  Box b;
  while(scanf("%"SCNd64" %"SCNd64" %"SCNd64" %"SCNd64" %"SCNd64" %"SCNd64,
            &b.X0,&b.X1,&b.Y0,&b.Y1,&b.U0,&b.U1)==6){
    first_tilt = b.U1 <= ((i64)1 << (M-6));
    Ctx k;
    i64 a=FAIL,z=FAIL;
    if(prepare(&b,&k)){
      i64 w[3],ls=lines_small(&b,&k);
      if(ls!=FAIL)a=sat(k.F0-SLACK+ls-hterm(k.hx,abs128(k.G[0])+1+k.V[0],F)
        -hterm(k.hy,abs128(k.G[1])+1+k.V[1],F)-hterm(k.ht,abs128(k.G[2])+1+k.V[2],R));
      i128 v=first_order(&k,w); if(v!=FAIL) z=sat(v);
    }
    printf("%"PRId64" %"PRId64"\n",a,z);
  }
  return 0;
}
