"""Check the numerical ledger and optionally replay area and line certificates."""
import argparse, tempfile, time, sys
from pathlib import Path
if not __debug__:
    raise SystemExit('Python assertions must be enabled.')
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ledger as ld
import proofcheck as check

def manifest():
    recorded=set()
    for row in (check.ROOT/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        h,q=row.split('  ',1)
        p=check.ROOT/q
        check.require(p.is_file() and q not in recorded and check.digest(p)==h,'Mismatch in '+q)
        recorded.add(q)
    for folder in ('area','periodic','historical','engine','baseline'):
        for p in (check.ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                check.require(ld.key(p) in recorded,'Unlisted input '+ld.key(p))
    print('Checked hashes of',len(recorded),'files.',flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=('audit','family','all-new','historical','everything','one'),default='audit')
    parser.add_argument('--n',type=int,help='For --mode one, give a count in improvements.csv')
    parser.add_argument('--threads',type=int,default=2)
    parser.add_argument('--compiler',default='g++')
    parser.add_argument('--trap',action='store_true',help='Use GCC arithmetic traps')
    parser.add_argument('--portable',action='store_true',help='Omit -march=native')
    parser.add_argument('--plain',action='store_true',help='Use the much slower original ungrouped area checker')
    args=parser.parse_args()
    check.require(1<=args.threads<=128,'Expected 1..128 threads')
    start=time.monotonic()
    manifest()
    required,all_new,base,table,rows=ld.evaluate()
    paths={ld.key(p) for k in ('area','periodic') for p in ld.files(k)}
    check.require(paths==all_new and required<=all_new,'Some new files are unused')
    if args.mode=='audit':
        print('AUDIT ONLY. To run covering geometry use --mode family or --mode all-new.')
        return
    if args.mode=='family':
        wanted=required
    elif args.mode=='all-new':
        wanted=all_new
    elif args.mode=='one':
        check.require(args.n in table and table[args.n].source in all_new,'Choose an n in improvements.csv')
        wanted={table[args.n].source}
    elif args.mode=='historical':
        wanted=base
    else:
        wanted=base|all_new
    check.require(wanted,'Empty selection')
    print('Geometric replay',args.mode,len(wanted),'certificates,',args.threads,'threads',flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        programs={}
        done=set()
        for i,k in enumerate(sorted(wanted),1):
            area=k.startswith('area/')
            kind=('plain' if args.plain else 'area') if area else 'periodic'
            if kind not in programs:
                path=Path(tmp)/(kind+'.exe')
                check.compile_program(path,kind,compiler=args.compiler,trap=args.trap,native=not args.portable)
                programs[kind]=path
            print('Table',i,'of',len(wanted),k,flush=True)
            data=check.ROOT/k
            if area:
                check.run_area(data,programs[kind],args.threads,args.plain)
            else:
                check.run_periodic(data,programs[kind],args.threads)
            done.add(k)
        check.require(done==wanted,'Incomplete replay')
    print('PASS geometry',args.mode,len(done),'tables, time',round(time.monotonic()-start,1),'s')
    print('The cited background theorems remain external premises.')
if __name__=='__main__':
    main()

