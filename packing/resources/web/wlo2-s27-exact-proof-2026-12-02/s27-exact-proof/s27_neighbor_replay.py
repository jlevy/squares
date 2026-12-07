"""Regenerate and check neighbor certificates from a digest manifest."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

from s27_branches import replay_plain
from s27_feasibility import BOARD, CORE, load_module, marks
from s27_southeast_three import ORIENTATION_CASES, check_orientation_bands

ENGINE_SHA256 = '7adc4d911f67c2e75b2ed9dd792625eaf214f9192cd15a5e465e6bd7d0ae0b85'
CUTS = ((6, 1890), (7, 1937), (25, 3915))


def make_engine(source, directory, vacancies, extra_depth):
    if hashlib.sha256(source).hexdigest() != ENGINE_SHA256:
        raise ValueError('Unexpected upstream engine.cpp')
    code = source.decode().replace('    nNodes++;', '''    nNodes++;
    for (int i=0; i<NT; ++i) if (tileDead(S.T[i])) {
        if (cert) fprintf(cert,"E %d\\n",i);
        return true;
    }''')
    start = code.index('    if (!firstStuck)')
    end = code.index('    if (cert) fprintf(cert, "S %d', start)
    cuts = [(owner,value) for owner,value in CUTS if owner not in vacancies]
    ids = ','.join(str(owner) for owner,_ in cuts)
    values = ','.join(str(value) for _,value in cuts)
    split = f'''    int bi=-1,bk=0,bmid=0;
    double Ci=0;
    if (depth < {len(cuts)}) {{
        const int owners[]={{{ids}}}, values[]={{{values}}};
        bi=find(tiles.begin(),tiles.end(),owners[depth])-tiles.begin();
        bk=1;
        Ci=values[depth];
    }} else {{
        double widest=0.25;
        if (depth < {len(cuts)+extra_depth}) for (int i=0;i<NT;++i) {{
            double x0,y0,x1,y1;
            int n,first,last;
            tileBox(S.T[i],x0,y0,x1,y1,n,first,last);
            if (x1-x0>widest) {{
                widest=x1-x0; bi=i; bk=0; Ci=nearbyint((x0+x1)*CS/2);
            }}
            if (y1-y0>widest) {{
                widest=y1-y0; bi=i; bk=1; Ci=nearbyint((y0+y1)*CS/2);
            }}
        }}
        if (bi<0) {{
            if (cert) fputs("G\\n",cert);
            return true;
        }}
    }}
'''
    code = code[:start] + split + code[end:]
    src = directory/'neighbor.cpp'
    src.write_text(code)
    executable = directory/'engine'
    subprocess.run(['c++','-O2','-std=c++17','-ffp-contract=off',src,'-o',executable], check=True)
    return executable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('checker', type=Path, help='e1check built with s27_opposite.patch')
    parser.add_argument('--class-key', help='reproduce one comma-separated representative')
    parser.add_argument('--manifest', type=Path, action='append',
                        help='projection recipe manifest (repeatable, defaults to s27_pass3.recipes)')
    parser.add_argument('--remaining', type=Path,
                        help='prior census from s27_shared_exclusions.py --write-remaining')
    parser.add_argument('--check-axis-and-diagonal',action='store_true',
                        help='check the local orientation obstruction for the selected class')
    args = parser.parse_args()
    if args.check_axis_and_diagonal:
        supported = {','.join(map(str,vacancies)) for vacancies in ORIENTATION_CASES}
        if args.class_key not in supported:
            parser.error('--check-axis-and-diagonal requires --class-key from '+', '.join(sorted(supported)))
    lib = load_module('sqlib', args.engine_dir/'sqlib.py')
    source = (args.engine_dir/'engine.cpp').read_bytes()
    manifests = args.manifest or [Path(__file__).with_name('recipes_portable')/'s27_pass3.recipes']
    rows = [line.split() for manifest in manifests for line in manifest.read_text().splitlines()
            if line and not line.startswith('#')]
    if args.class_key:
        rows = [row for row in rows if row[0]==args.class_key]
        if not rows:
            parser.error('unknown class key')
    keys = {row[0] for row in rows}
    if len(keys) != len(rows):
        raise ValueError('Duplicate class in recipe manifest')
    if args.remaining:
        remaining = set(args.remaining.read_text().splitlines())
        if not keys <= remaining:
            raise ValueError('A neighbor class is outside the prior unresolved set')
    for key,bins,extra_depth,digest in rows:
        vacancies = tuple(map(int,key.split(',')))
        occupied = sorted(set(range(32))-set(vacancies))
        assert len(occupied)==27
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            engine = make_engine(source,directory,vacancies,int(extra_depth))
            tree,cert = directory/'tree',directory/'certificate'
            grid = lib.angle_grid(int(bins))
            result = lib.run_engine(BOARD,CORE/2,marks(),occupied,occupied,
                                    engine=str(engine),grid=grid,K=int(bins),
                                    maxnodes=300,mindepth=.00002,maxsweeps=1000,
                                    workdir=directory,cert=str(tree))
            if result['result']!='EXCLUDED':
                raise RuntimeError(f'Incomplete producer tree for {key}')
            lib.write_bundle(str(cert),BOARD,CORE/2,marks(),occupied,occupied,grid,str(tree))
            with cert.open('rb') as data:
                if hashlib.file_digest(data,'sha256').hexdigest()!=digest:
                    raise ValueError(f'Certificate digest mismatch for {key}')
            print(key,flush=True)
            if args.check_axis_and_diagonal:
                case = ORIENTATION_CASES[vacancies]
                replay_plain(args.checker,cert,True,vacancies,lambda poses: check_orientation_bands(poses,case))
                print(f'At least one of marks {case.diamond}, {case.upper} and {case.lower} is farther than '
                      f'arcsin({case.tilt}) from both 0 and 45 degrees (modulo 90 degrees).')
                print(f'At least one of marks {case.diamond} and {case.upper} departs from both bands of radius '
                      f'arcsin({case.pair_tilt}), with mark {case.lower} free within its projection.')
            else:
                replay_plain(args.checker,cert,True,vacancies)
    if args.remaining:
        print(f'{len(remaining - keys)} classes outside the combined coverage')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
