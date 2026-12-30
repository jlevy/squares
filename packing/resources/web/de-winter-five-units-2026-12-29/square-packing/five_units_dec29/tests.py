"""Small rejection tests. These do not replace the geometric proof."""
import sys,tempfile
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import proofcheck as check
from fractions import Fraction as Q
import ledger

def reject(message,fn):
    try:
        fn()
    except (ValueError,AssertionError,IndexError):
        print('Rejected',message)
        return
    raise RuntimeError('Accepted malformed input '+message)

def main():
    home=check.ROOT
    f=next((home/'area').glob('A-442-*.txt'))
    n,L,M,_=check.area_table(f,False)
    assert n==442 and 21<L<22 and M<n
    lines=[x.split() for x in f.read_text().splitlines()]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        def mutated(i,j,value):
            a=[r[:] for r in lines]
            a[i][j]=value
            p=tmp/'bad.txt'
            p.write_text('\n'.join(' '.join(t) for t in a)+'\n')
            check.area_table(p,False)
        reject('negative density',lambda:mutated(2,0,'-1'))
        reject('asymmetric knots',lambda:mutated(1,2,str(int(lines[1][2])+1)))
        reject('coincident knots',lambda:mutated(1,1,'0'))
        reject('overweight symmetric grid',lambda:mutated(2,0,str(10**18)))
        reject('bad scale',lambda:mutated(0,3,'100'))
        reject('wrong count of knots',lambda:mutated(0,2,'15'))
        g=next((home/'historical').glob('*.txt'))
        w=check.winter.read(g.read_text().splitlines())
        check.winter.repeats(w)
        w['A'][0][w['K'].index(w['c'])]+=1
        reject('broken unit translation',lambda:check.winter.repeats(w))
    reject('unresolved root',lambda:check.assess('UNDECIDED 0 7 2 3 2 281474976710656 0'))
    reject('one tick short',lambda:check.assess('PASS 0 7 2 3 2 281474976710655 0'))
    reject('out-of-order result',lambda:check.assess('PASS 1 7 2 3 2 281474976710656 0'))
    reject('no leaves',lambda:check.assess('PASS 0 7 0 3 2 281474976710656 0'))
    reject('inadmissible tile index',lambda:ledger.derive({},441,Q('21.1'),'test'))
    assert not ledger.enough(ledger.Claim(Q(7),'test',44),44,5)
    d={}
    ledger.derive(d,962,Q('31.1'),'test',strict=True)
    assert d[901].side==Q('30.1') and d[901].borders==1 and d[901].strict
    assert check.assess('PASS 0 7 2 3 2 281474976710656 0')==(7,2,2**48)
    print('PASS 12 rejection tests and positive controls')
if __name__=='__main__':main()
