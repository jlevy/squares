# GPT-6.3 Astra under the direction of Joost de Winter
from pathlib import Path
import argparse
import os, lzma, subprocess, sys, tempfile, hashlib
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import replay
src=(ROOT/'verify.c').read_text(encoding="utf-8")
replay.require(hashlib.sha256(src.encode()).hexdigest()==replay.SOURCE_HASH,'wrong source revision')
def sub(x,y):
 global src
 replay.require(src.count(x)==1,'wrong recording source')
 src=src.replace(x,y)
sub('static void search(Box b0, Stat *s) {','''typedef struct { char *a; int n, cap; } Record;
static void emit(Record *p, char c) {
  if (p->n == p->cap) {
    p->cap = p->cap ? 2 * p->cap : 32;
    p->a = realloc(p->a,p->cap);
    if(!p->a) die("allocation");
  }
  p->a[p->n++] = c;
}
static void search(Box b0, Stat *s, Record *out) {''')
sub('s->special++; continue;', "s->special++; emit(out,'0'); continue;")
sub('s->leaves++; if', "s->leaves++; emit(out,'0'); if")
sub('    halve(&b, d, &u, &v); if (sp','''    emit(out,"xyu"[d]);
    halve(&b, d, &u, &v); if (sp''')
sub('  for (int i = c0; i <= c1; i++) {','''  FILE *fp=fopen("splits.txt","wb"); if(!fp)die("record open");
  fprintf(fp,"# GPT-6.3 Astra\\n");
  for (int i = c0; i <= c1; i++) {
    int nr=NJ*q*q*NU;
    Record *records=calloc(nr,sizeof(*records)); if(!records)die("allocation");''')
sub('search(b, &s);','search(b, &s, &records[k]);')
sub('    printf("start column','''    for(int k=0;k<nr;k++){
      Record *p=records+k;
      if(fwrite(p->a,1,p->n,fp)!=(size_t)p->n || fputc('\\n',fp)==EOF) die("record write");
      free(p->a);
    }
    free(records); if(fflush(fp))die("record flush");
    printf("start column''')
sub('  if (open) die("open boxes");','  if(fclose(fp))die("record close");\n  if (open) die("open boxes");')

def build(tmp):
    # This ancillary program records subdivision choices during a plain run.
    # It never replaces the verifier used to establish the equality.
    f = tmp/'record.c'
    exe = tmp/('record.exe' if os.name=='nt' else 'record')
    f.write_bytes(src.encode())
    subprocess.run([os.environ.get('CC','gcc'),*replay.FLAGS,'record.c','-o',str(exe)],
                   cwd=tmp,check=True)
    return exe

def encode(splits,k,out):
    header=b'# GPT-6.3 Astra\n'
    with splits.open('rb') as saved:
        replay.require(saved.readline()==header,'invalid recording')
        for name,digest,size in replay.HINTS[k]:
            raw=saved.read(size)
            replay.require(len(raw)==size,'short recording')
            data=header+lzma.compress(raw,preset=2)
            replay.require(hashlib.sha256(data).hexdigest()==digest,
                           'compressed data differs from this release')
            with (out/name).open('xb') as f:
                f.write(data)
        replay.require(not saved.read(1),'long recording')

def main():
    parser=argparse.ArgumentParser(description='Regenerate the optional AVX-512 split files')
    parser.add_argument('destination',type=Path,help='new output directory')
    parser.add_argument('--threads',type=int,default=8)
    args=parser.parse_args()
    replay.require(args.threads>0,'positive thread count required')
    args.destination.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,OMP_NUM_THREADS=str(args.threads))
    env.pop('Q24_BUDGET',None)
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        exe=build(tmp)
        for k in (28,29):
            table=(ROOT/f'side{k}.txt').read_bytes().replace(b'\r\n',b'\n')
            replay.require(hashlib.sha256(table).hexdigest()==replay.REFERENCE[k]['hash'],'wrong table')
            (tmp/'table.txt').write_bytes(table)
            result=subprocess.check_output([str(exe),'table.txt'],cwd=tmp,env=env,text=True)
            print(result,flush=True)
            lines=result.splitlines()
            replay.check_output(lines,k)
            replay.require(lines[-2].startswith('smallest accepted bound: '+str(replay.REFERENCE[k]['minimum'])+' '),
                           'regenerating this exact recording requires an AVX-512 build')
            encode(tmp/'splits.txt',k,args.destination)
            print('Reproduced recorded directions for side',k,flush=True)

if __name__=='__main__':main()
