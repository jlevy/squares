"""Puts deliberate errors into the checker, one at a time, and shows whether the tests notice them. The errors in
engine.h are tried with tests/pairs.cpp, those in check.cpp with tests/packings.cpp.

    python tests/faults.py [seconds per test] [numbers of the errors]
"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import run

FAULTS = [
('none (control)', '#pragma once', '#pragma once'),
('interpolation between coarse directions reversed', '(u*(B-r)+v*r)*(1.0f/B)', '(u*r+v*(B-r))*(1.0f/B)'),
('sender with a side direction in the range not computed directly', 'p[r]=std::min(p[r],o[r]);f[0]', 'p[r]=p[r];f[0]'),
('range not split at the lower end of the receiver\'s own bin', 'for(int e=h+1;e<g;e++)tl[e]=std::min', 'for(int e=h+1;e<g;e++)if(0)tl[e]=std::min'),
('range not split at the upper end of the receiver\'s own bin', 'tr[e-1]=std::min(tr[e-1],v1+mn', 'if(0)tr[e-1]=std::min(tr[e-1],v1+mn'),
('directions left out without the test of lemma 2', 'if((v[e]-v[h])*rl[e-h]<=mn)g=e;', 'g=e;'),
('largest half width in a bin instead of the smallest', 'D m=1e9;\n    for(int e=k;e<=k+1;e++){D l=LEN[e],u=FXD[e]/l,v=FYD[e]/l;m=std::min(', 'D m=0;\n    for(int e=k;e<=k+1;e++){D l=LEN[e],u=FXD[e]/l,v=FYD[e]/l;m=std::max('),
('factor cos h left out', 'CW[k]=std::sqrt((1+c)/2)-1e-12;', 'CW[k]=1;'),
('own mark: radius 0.0005 too small', 'constexpr D OWN=0.494301;', 'constexpr D OWN=0.493801;'),
('occupied mark: distance 0.5003 instead of 0.5', 'FRA[a][k]=dn(0.5*LEN[k+a]*CW[k]-n1)', 'FRA[a][k]=dn(0.5003*LEN[k+a]*CW[k]-n1)'),
('other mark: 0.0003 further than the own mark', 'OPA[a][k]=-dn(-2*n1);', 'OPA[a][k]=-3e-4f;'),
('new corner placed by the wrong ratio', 't1=blend(m,t1,t1*(ga/(ga-g)))', 't1=blend(m,t1,t1*(g/(g-ga)))'),
('second new corner ignores the half planes', 'if(n){const F gp', 'if(0){const F gp'),
('side direction inside a group of bins forgotten', 'q=blend(ge(jj,ja)&ge(jb,jj),q,one);', 'q=q;'),
('bounding box test too strict by 0.01', 'E+half);   // half widths', 'E+half+set1(1e-2f));   // half widths'),
('bounding box test too strict by 0.001', 'E+half);   // half widths', 'E+half+set1(1e-3f));   // half widths'),
('two separate runs of bad corners cut as one', 'todo&=~two;   ', 'todo=todo;   '),
('wall 0.0001 too far inside', 'WALLW[k]=dn(0.5*std::min', 'WALLW[k]=1e-4f+dn(0.5*std::min'),
('only the lower end of the bins of the sender used', 'unsigned mk=3u<<r;', 'unsigned mk=1u<<r;'),
('bin dropped when one corner is bad instead of all', 'Bd[v]=u;any|=u;all&=u;\n    }\n    if(!any)return;', 'Bd[v]=u;any|=u;all&=u;\n    }\n    all=any;if(!any)return;'),
('largest projection of the sender instead of the smallest', 'const F t=fma_(X,set1(z[v]),Y*set1(z[8+v]));m=min_(m,t);w=max_(w,t);', 'const F t=fma_(X,set1(z[v]),Y*set1(z[8+v]));m=max_(m,t);w=max_(w,t);'),
('nine corners: line moved outwards by too little', None, None),
('bounds 0.00005 too high', 'const F slack=set1(SLACK),slk2', 'const F slack=set1(SLACK-5e-5f),slk2'),
('newly occupied marks: all other marks taken as occupied too', 'if(!conditions(b.edit(i),i,used,2,false))return false;', 'if(!conditions(b.edit(i),i,ALL,2,false))return false;', 'check.cpp'),
('halving: only the first half examined', 'for(int e=0;e<2;e++){Board c=b;if(restrictTo(c,used,best,e)', 'for(int e=0;e<1;e++){Board c=b;if(restrictTo(c,used,best,e)', 'check.cpp'),
]

def change(text, a, b):
    if a is None:
        for a, b in (('s1=r*(2.9*len(ux-x[h],uy-y[h])/lp+1.5)+2e-7;s2=r*(2.9*len(ux-x[o],uy-y[o])/lr+1.5)+2e-7;',
                      's1=.35*r*(2.9*len(ux-x[h],uy-y[h])/lp+1.5);s2=.35*r*(2.9*len(ux-x[o],uy-y[o])/lr+1.5);'),
                     ('(r*(2.829*lu+1.415*lp)+4*r*r+1e-12)', '(0)'), ('(r*(2.829*lv+1.415*lr)+4*r*r+1e-12)', '(0)')):
            text = change(text, a, b)
        return text
    assert text.count(a) == 1, a
    return text.replace(a, b)

def one(job):
    n, (name, a, b, *where) = job
    file = where[0] if where else 'engine.h'
    d = HERE/'build'/'faults'/str(n)
    for sub in ('checker', 'tests'):
        (d/sub).mkdir(parents=True, exist_ok=True)
        for f in list((HERE/sub).glob('*.h')) + list((HERE/sub).glob('*.cpp')): (d/sub/f.name).write_text(f.read_text())
    (d/'checker'/file).write_text(change((HERE/'checker'/file).read_text(), a, b))
    # without rounding allowance, first with nearly all directions, then with as few directions as the checker uses
    tests = [('packings', ['-DSHARP'])] if where else [('pairs', ['-DSHARP']), ('pairs', ['-DSHARP', '-DTOLK=3e-4f'])]
    for test, options in tests:
        exe = run.build(d/'tests'/f'{test}.cpp', f'faults/{n}/{test}', *options)
        if subprocess.run([str(exe), SECONDS, '5'], cwd=HERE, capture_output=True, text=True).returncode: return n, name, 'NOTICED'
    return n, name, 'nothing wrong found'

if __name__ == '__main__':
    SECONDS = sys.argv[1] if len(sys.argv) > 1 else '15'
    chosen = [q for q in enumerate(FAULTS) if len(sys.argv) < 3 or str(q[0]) in sys.argv[2:]]
    with ThreadPoolExecutor(2) as pool:
        for n, name, result in pool.map(one, chosen): print(f'{n:2d}  {name}: {result}', flush=True)
