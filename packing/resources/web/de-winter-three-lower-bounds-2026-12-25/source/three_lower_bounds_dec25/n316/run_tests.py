"""Rejection tests on fresh temporary copies. Run with python -B run_tests.py."""
from types import SimpleNamespace
import tempfile, subprocess, os
from pathlib import Path
import sys
if sys.flags.isolated: sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import compile_c, extract, cert
from audit import check, Table, upright
from parameters import GAP

def main():
    os.environ['OMP_NUM_THREADS']='1'
    with tempfile.TemporaryDirectory(prefix='negative316-') as name:
        work=Path(name)
        args=SimpleNamespace(cc=os.getenv('CC','gcc'),threads=1,strict=True,portable=True,mode='guided')
        app=compile_c(args,'replay',work,GAP)
        tree=extract(work)
        mutant=work/'mutant.txt'
        lines=cert.read_bytes().splitlines()
        count=0
        def rejects(label, reason, path=mutant, guide=tree):
            nonlocal count
            r=subprocess.run([str(app),str(path),str(guide)],capture_output=True,text=True,timeout=60)
            text=r.stdout+r.stderr
            check(r.returncode==1 and reason in text,label+' did not fail as expected: '+text[:400])
            print('REJECT',label,'|',next(s for s in text.splitlines() if reason in s))
            count+=1
        def write(rows):
            mutant.write_bytes(b'\n'.join(rows)+b'\n')
        write([lines[0]+b'0']+lines[1:])
        rejects('wrong spacing','wrong certificate')
        write(lines[:-1]); rejects('truncated table','entry missing')
        write(lines+[b'0']); rejects('extra data','extra data')
        for val,reason,label in [(-1,'negative','negative weight'),(2**35+1,'too large','out of range'),
                                 (None,'diagonal symmetry','asymmetric area')]:
            row=lines[1].split()
            row[1]=str(val if val is not None else int(row[1])+1).encode()
            write([lines[0],b' '.join(row),*lines[2:]])
            rejects(label,reason)
        full=b' '.join([str(2**32).encode()]*432)
        write([lines[0]]+[full]*441)
        rejects('well-formed over budget','mass must be strictly')
        zero=b' '.join([b'0']*432)
        for label,rows in [
            ('remove area',[lines[0]]+[zero]*432+lines[433:]),
            ('remove lines',lines[:433]+[zero]*9),
            ('halve all weights',[lines[0]]+[b' '.join(str(int(v)//2).encode() for v in row.split()) for row in lines[1:]])]:
            write(rows)
            tab=Table(mutant) # enforces shape, symmetry, nonnegativity and budget
            rejects(label,'nonpositive lower bound')
            if label=='halve all weights':
                try: upright(tab)
                except ValueError as ex: check(str(ex)=='upright failure','unexpected upright error')
                else: raise AssertionError('upright failure expected')
        with tree.open('r+b') as g:
            first=g.read(1)
            for tag,why,label in [(b'Q','invalid exclusion','skip occupied root'),(b'T','box too wide','early leaf'),
                                  (b'!','unknown operation','unknown opcode'),(b'\n','extra roots','extra root')]:
                g.seek(0);g.write(tag);g.flush()
                rejects(label,why,cert)
            g.seek(0);g.write(first)
        with tree.open('r+b') as g:g.truncate(tree.stat().st_size-1)
        rejects('truncated tree','missing line break',cert)
        print('PASS',count,'C rejection tests and 1 Python upright rejection')
if __name__=='__main__':main()
