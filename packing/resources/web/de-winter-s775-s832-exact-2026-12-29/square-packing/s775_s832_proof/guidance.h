/* GPT-6.3 Astra under the direction of Joost de Winter.
 * Optional untrusted subdivision instructions. Every terminal region goes
 * through the ordinary verifier. No mass, inequality or acceptance flags
 * are read from this file. See Replay.md for the partition argument. */
static FILE *guide;
static char *trees;
static int *offsets;
enum { COLUMN_LIMIT = 32 * 1024 * 1024, STACK_LIMIT = 160 };
static void begin_guide(void) {
  guide = fopen("splits.txt","rb");
  char tag[64];
  if (!guide || !fgets(tag,sizeof(tag),guide) || strcmp(tag,"# GPT-6.3 Astra\n"))
    die("cannot read subdivision header");
  trees = malloc(COLUMN_LIMIT);
  offsets = malloc((NJ*q*q*27+1)*sizeof(*offsets));
  if (!trees || !offsets) die("allocation error");
}
static void read_trees(int count) {
  int p=0;
  for (int j=0;j<count;++j) {
    offsets[j]=p;
    int space=COLUMN_LIMIT-p;
    if (space<3 || !fgets(trees+p,space,guide)) die("missing or oversized subdivision");
    int nbytes=(int)strlen(trees+p);
    if (nbytes<2 || trees[p+nbytes-1]!='\n') die("incomplete subdivision");
    p+=nbytes;
  }
  offsets[count]=p;
}
static void finish_guide(void) {
  if (fgetc(guide)!=EOF || ferror(guide)) die("extra subdivision data or input error");
  fclose(guide);
  free(trees); free(offsets);
}
static void guided_search(Box b0, Stat *s, int row) {
  Box pending[STACK_LIMIT]; int top=1;
  pending[0]=b0;
  int i=offsets[row],end=offsets[row+1]-1;
  while (top) {
    if (i>=end) die("subdivision stops before covering root");
    Box b=pending[--top];char c=trees[i++];
    if (c=='0') {
      search(b,s);
      if (s->open) return;
      continue;
    }
    int d=c=='x'?0:c=='y'?1:c=='u'?2:-1;
    if (d<0) die("unknown subdivision direction");
    i64 width[3]={b.X1-b.X0,b.Y1-b.Y0,b.U1-b.U0};
    i64 h[3]={width[0],width[1],(2*q)*(width[2]>>2)};
    i64 hm=max64(h[0],max64(h[1],h[2]));
    if (hm<((i64)1<<14) || h[d]<(hm>>11) || width[d]<2 || top+2>STACK_LIMIT)
      die("invalid subdivision");
    Box lo,hi;
    halve(&b,d,&lo,&hi);
    pending[top++]=lo;
    pending[top++]=hi;
  }
  if (i!=end) die("extra subdivision tokens");
}
