/* Guided replay for 316. The guide selects splits and tests only.
 * All geometry and integer bounds are recomputed by cover.h. */
#include "cover.h"

typedef struct { i64 first,direct,skipped,branches,low; } Result;

static void reject(int id,const char *reason,i64 bound){
  fprintf(stderr,"root %d: %s (%lld)\n",id,reason,(long long)bound);
  die("invalid guide or failed enclosure");
}
static Result replay(int id,const char *p,const char *end){
  Result r={0,0,0,0,INT64_MAX};
  Box todo[160];
  int size=1;
  todo[0]=root(id);
  while(size){
    Box b=todo[--size];
    if(p>=end)reject(id,"truncated tree",0);
    int op=*p++;
    if(op=='x'||op=='y'||op=='u'){
      if(size+2>160)reject(id,"excessive tree stack",size);
      int d=op=='x'?0:op=='y'?1:2;
      if((d==0?b.X1-b.X0:d==1?b.Y1-b.Y0:b.U1-b.U0)<2)
        reject(id,"invalid split",d);
      halve(&b,d,&todo[size+1],&todo[size]);
      size+=2;
      r.branches++;
    } else if(op=='Q') {
      if(!outside(&b))reject(id,"invalid exclusion",0);
      r.skipped++;
    } else {
      Ctx ctx;
      if(op!='T' && op!='P')reject(id,"unknown operation",op);
      if(!prepare(&b,&ctx))reject(id,"box too wide",0);
      i64 w[3]={0,0,0};
      i64 z=op=='T'?sat(first_order(&ctx,w)):direct(&b,&ctx);
      if(z<=0)reject(id,"nonpositive lower bound in ticks",z);
      if(op=='T')r.first++;else r.direct++;
      r.low=min64(r.low,z);
    }
  }
  if(p!=end)reject(id,"extra data",end-p);
  if(r.first+r.direct+r.skipped!=r.branches+1)reject(id,"tree count",0);
  return r;
}

int main(int argc,char **argv){
  if(argc!=3)die("usage: replay table guide");
  init(argv[1]);
  FILE *fp=fopen(argv[2],"rb");
  if(!fp || fseek(fp,0,SEEK_END))die("opening guide");
  long length=ftell(fp);
  if(length<ROOTS || length>512L*1024*1024 || fseek(fp,0,SEEK_SET))die("guide size");
  char *data=malloc((size_t)length);
  char **start=malloc((ROOTS+1)*sizeof(*start));
  if(!data || !start)die("allocation");
  if(fread(data,1,length,fp)!=(size_t)length || fgetc(fp)!=EOF || ferror(fp))die("read");
  fclose(fp);
  start[0]=data;
  for(int id=0;id<ROOTS;id++){
    char *end=memchr(start[id],'\n',data+length-start[id]);
    if(!end)reject(id,"missing line break",0);
    start[id+1]=end+1;
  }
  if(start[ROOTS]!=data+length)die("extra roots");
  Result *block=calloc(COLUMN,sizeof(*block));
  if(!block)die("allocation");
  Result total={0,0,0,0,INT64_MAX};
  for(int col=0;col<NJ;col++){
    #pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<COLUMN;j++){
      int id=col*COLUMN+j;
      block[j]=replay(id,start[id],start[id+1]-1);
    }
    for(int i=0;i<COLUMN;i++){
      Result r=block[i];
      total.first+=r.first; total.direct+=r.direct;
      total.skipped+=r.skipped; total.branches+=r.branches;
      total.low=min64(total.low,r.low);
    }
    printf("column %2d/%d  certified %lld  outside %lld\n",col+1,NJ,
      (long long)(total.first+total.direct),(long long)total.skipped);
    fflush(stdout);
  }
  free(data);free(start);free(block);
  if(total.skipped+total.direct+total.first!=total.branches+ROOTS ||
      !total.first || total.low<=0)die("incomplete replay");
  printf("roots %d splits %lld first %lld direct %lld outside %lld open 0 minimum %lld\n",
    ROOTS,(long long)total.branches,(long long)total.first,(long long)total.direct,
    (long long)total.skipped,(long long)total.low);
  printf("PASS tilted cover for 316 at %d/%d\n",N*NUM,SCALE);
  return 0;
}
