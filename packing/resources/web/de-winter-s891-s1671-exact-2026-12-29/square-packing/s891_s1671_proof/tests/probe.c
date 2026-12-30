/* Reference-test interface. Main proof does not depend on this diagnostic harness. */
#define NO_MAIN
#include "../verify.c"
#include <inttypes.h>
int main(int argc, char **argv){
  if(argc!=2)die("usage: compare cert.txt");
  FILE *fp=fopen(argv[1],"r");
  int k0=0,q0=0;char tag[16];long long scale;
  if(!fp||fscanf(fp,"%15s%d%d%lld",tag,&k0,&q0,&scale)!=4||strcmp(tag,"FINITE")||(k0!=30&&k0!=41)||q0!=24||scale!=(1LL<<32))die("header");
  SC=(i64)1<<32;SH=0;N=KK=k0;load_finite(fp);fclose(fp);
  NJ=(N+1)/2;tables();UMAX=isqrt2();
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
