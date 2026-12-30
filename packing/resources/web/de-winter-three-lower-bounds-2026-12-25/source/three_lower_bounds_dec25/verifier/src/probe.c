/* Modified for board 316, direct chord test, from Hakan Karakus. See NOTICE.md. */
/* Diagnostic queries for the rational spot checks. Does not search the board. */
#include "cover.h"
int main(int argc, char **argv) {
  if(argc!=2) die("probe certificate");
  init(argv[1]);
  long long a,b,c,d,e,f;
  while(scanf("%lld%lld%lld%lld%lld%lld",&a,&b,&c,&d,&e,&f)==6) {
    if(a<0||b<a||c<0||d<c||e<0||f<e||f>UMAX||b>max64(AXIS,ALT_END)*ONE||d>max64(AXIS,ALT_END)*ONE)
      die("query outside test domain");
    Box box={a,b,c,d,e,f};
    Ctx k;
    i64 w[3]={0};
    if(!prepare(&box,&k))die("undefined probe");
    i128 a1=first_order(&k,w),a2=direct(&box,&k);
    printf("%lld %lld %lld\n",(long long)sat(k.F0),(long long)sat(a1),(long long)sat(a2));
  }
  return 0;
}
