/* Modified from Hakan Karakus' eight-deletions verifier, see NOTICE.md. */
/* Direct branch and bound. Adapted from Joost de Winter, s476_proof/src/search.c. */
#include "cover.h"

typedef struct {
  char *data;
  size_t size, cap;
  i64 low, first, chords, skip, split;
} Tree;

static void emit(Tree *s,char ch) {
  if(s->size==s->cap) {
    s->cap=s->cap?2*s->cap:32;
    s->data=realloc(s->data,s->cap);
    if(!s->data)die("allocation");
  }
  s->data[s->size++]=ch;
}

/* Return a positive integer only if an entire box is certified. */
static i64 trial(const Box *b,i64 *w,int *kind) {
  Ctx k;
  *kind=0;
  if(!prepare(b,&k))return FAIL;
  i128 z=first_order(&k,w);
  if(z>0 || (z>FAIL && b->U0>(ONE>>2))) {
    *kind=1;
    return sat(z);
  }
  i64 p=direct(b,&k);
  if(z>p){ *kind=1;return sat(z); }
  return p;
}

static long long failed;
static void grow(int id,Tree *s) {
  Box pending[160];
  int sp=0;
  s->low=INT64_MAX;
  pending[sp++]=root(id);
  while(sp){
    Box b=pending[--sp];
    if(outside(&b)){s->skip++;emit(s,'Q');continue;}
    i64 w[3]={0,0,0};
    int kind;
    i64 lb=trial(&b,w,&kind);
    if(lb>0){
      if(kind)s->first++;else s->chords++;
      s->low=min64(s->low,lb);
      emit(s,kind?'T':'P');
      continue;
    }
    i64 h[3]={b.X1-b.X0,b.Y1-b.Y0,24*((b.U1-b.U0)>>2)};
    i64 largest=max64(h[0],max64(h[1],h[2]));
    if(largest<((i64)1<<14) || sp+2>160) {
      #pragma omp critical
      {
        failed++;
        fprintf(stderr,"unresolved %d %lld %lld %lld %lld %lld %lld %lld %lld\n",
          id,(long long)b.X0,(long long)b.X1,(long long)b.Y0,(long long)b.Y1,
          (long long)b.U0,(long long)b.U1,(long long)lb,(long long)s->split);
        fflush(stderr);
      }
      return;
    }
    /* Branching affects the cost only. A split always retains both halves. */
    if (ALTERNATE) w[2]+=w[2]/2;
    else w[2]*=2;
    const i64 *score=kind?w:h;
    int d=-1;
    for(int e=0;e<3;e++)
      if(h[e]>=(largest>>2) && (d<0 || score[e]>score[d])) d=e;
    if(d<0)die("no split");
    s->split++;
    emit(s,"xyu"[d]);
    halve(&b,d,&pending[sp+1],&pending[sp]); /* lower half visited first */
    sp+=2;
  }
  if(s->first+s->chords+s->skip!=s->split+1) die("incomplete tree");
  emit(s,'\n');
}

int main(int argc,char **argv){
  if(argc!=2 && argc!=3)die("usage: verify certificate [new-guide]");
  init(argv[1]);
  FILE *out=argc==3?fopen(argv[2],"wb"):NULL;
  if(argc==3 && !out)die("cannot create guide");
  Tree *block=calloc(COLUMN,sizeof(*block));
  if(!block)die("allocation");
  i64 low=INT64_MAX,first=0,chords=0,skip=0,split=0;
  for(int col=0;col<NJ;col++){
    #pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<COLUMN;j++)grow(col*COLUMN+j,block+j);
    for(int j=0;j<COLUMN;j++){
      Tree s=block[j];
      if(out && fwrite(s.data,1,s.size,out)!=s.size)die("guide write");
      low=min64(low,s.low);
      first+=s.first;chords+=s.chords;skip+=s.skip;split+=s.split;
      free(s.data);
    }
    memset(block,0,COLUMN*sizeof(*block));
    printf("column %2d/%d  bounds %lld  certified %lld  outside %lld\n",
      col+1,NJ,(long long)(first+chords+split),(long long)(first+chords),(long long)skip);
    fflush(stdout);
  }
  if(out && fclose(out))die("closing guide");
  free(block);
  if(failed)die("unresolved boxes");
  if(first+chords+skip!=ROOTS+split || low<=0)die("incomplete cover");
  printf("roots %d splits %lld first %lld direct %lld outside %lld open 0 minimum %lld\n",
    ROOTS,(long long)split,(long long)first,(long long)chords,(long long)skip,(long long)low);
  printf("PASS tilted cover for 316 at %d/%d\n",N*NUM,SCALE);
  return 0;
}
