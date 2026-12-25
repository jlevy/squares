"""Portable driver for the 316-tile certificate. Standard library only."""
import argparse
from hashlib import sha256
import lzma, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
if sys.flags.isolated: sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import Table, check, upright, spots
from parameters import GAP,TABLE_SHA,TREE_SHA

root = Path(__file__).resolve().parent
cert = root / 'cover_316.txt'
guide = root / 'guide.xz'
def digest(path):
    h=sha256()
    with path.open('rb') as s:
        for chunk in iter(lambda:s.read(1024**2), b''):
            h.update(chunk)
    return h.hexdigest()
def compile_c(args,name,work,gap):
    compiler=args.cc
    if not shutil.which(compiler):
        raise SystemExit('Install 64-bit GCC with __int128 support, then run again. See README.md.')
    exe=work/(name+('.exe' if os.name=='nt' else ''))
    flags=['-O3','-std=gnu11','-DGAP='+str(gap),'-fsanitize-undefined-trap-on-error']
    if args.strict or name=='probe' or args.mode=='alternate':
        flags.append('-fsanitize=undefined,bounds')
    else:
        flags.append('-fsanitize=signed-integer-overflow,shift')
    if not args.portable:flags.append('-march=native')
    if args.threads!=1 and name!='probe':flags.append('-fopenmp')
    if args.mode=='alternate' and name=='verify':flags.append('-DALTERNATE=1')
    subprocess.run([compiler,*flags,str(root/'src'/(name+'.c')),'-o',str(exe)],check=True)
    return exe

def extract(work):
    out=work/'guide.txt'
    with lzma.open(guide,'rb') as src, out.open('wb') as dest:
        for chunk in iter(lambda:src.read(1024**2),b''):
            dest.write(chunk)
            check(dest.tell()<=512*1024**2,'guide too large')
    check(digest(out)==TREE_SHA,'wrong guide')
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('quick','audit','guided','full','alternate'),nargs='?',default=('guided' if guide.exists() else 'full'))
    parser.add_argument('--cc',default=os.getenv('CC','gcc'))
    parser.add_argument('--threads',type=int,default=min(8,os.cpu_count() or 1))
    parser.add_argument('--portable',action='store_true',help='omit -march=native')
    parser.add_argument('--strict',action='store_true',help='enable all GCC undefined-behavior checks')
    parser.add_argument('--write-guide',type=Path,help='only with full, for regenerating the guide')
    args=parser.parse_args()
    if args.threads<1:parser.error('need at least one thread')
    if args.write_guide and (args.mode!='full' or args.write_guide.exists()):
        parser.error('use full and a new filename to write a guide')
    os.environ['OMP_NUM_THREADS']=str(args.threads)
    os.environ['OMP_WAIT_POLICY']='PASSIVE'
    t0=time.perf_counter()
    tab=Table(cert)
    check(tab.digest==TABLE_SHA and tab.gap==GAP, 'wrong certificate or side')
    tab.describe()
    upright(tab)
    sys.stdout.flush()
    if args.mode=='quick':
        print('Quick checks passed. Tilted tiles still require a full or guided replay.')
        return
    with tempfile.TemporaryDirectory(prefix='tiles316-') as name:
        work=Path(name)
        if args.mode=='audit':
            spots(tab,compile_c(args,'probe',work,GAP),cert)
            print('Spot checks only. Run guided or full to cover all placements.')
            return
        if args.mode=='guided':
            tree=extract(work)
            command=[compile_c(args,'replay',work,GAP),cert,tree]
        else:
            command=[compile_c(args,'verify',work,GAP),cert]
            if args.write_guide: command.append(args.write_guide)
        print('Mode',args.mode,'threads',args.threads,flush=True)
        subprocess.run(command,check=True)
        print('PASS  s(316) >',18*tab.step/32768,'  elapsed %.1f s'%(time.perf_counter()-t0))
if __name__=='__main__':
    main()
