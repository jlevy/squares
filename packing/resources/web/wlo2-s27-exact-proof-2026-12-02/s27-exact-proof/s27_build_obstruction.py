"""Generate and replay one occupied-mark exclusion at the s27 reference side."""
import argparse
import subprocess
import tempfile
from pathlib import Path

from s27_feasibility import BOARD, CORE, load_module, marks


def checked_certificate(lib, directory, tmp, core, bins, nodes=1):
    points = marks()
    grid = lib.angle_grid(bins)
    result = lib.run_engine(BOARD, CORE/2, points, core, core, K=bins, grid=grid,
                            maxnodes=nodes, workdir=str(tmp), cert=str(tmp/'tree'))['result']
    if result != 'EXCLUDED':
        raise ValueError(f'Producer returned {result}')
    lib.write_bundle(str(tmp/'certificate'),BOARD,CORE/2,points,core,core,grid,str(tmp/'tree'))
    (tmp/'config').write_text(f'L {BOARD}\nRHO {CORE/2}\nN {len(core)}\nMARKS 32\n'+
                              ''.join(f'{x} {y}\n' for x,y in points))
    key = ','.join(str(i) for i in range(32) if i not in core)
    replay = subprocess.run([directory/'e1check','config','certificate',key],cwd=tmp,
                            check=True,capture_output=True,text=True)
    if not replay.stdout.startswith(f'ACCEPT certificate U={key} '):
        raise RuntimeError(replay.stdout)
    return replay.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('output_dir', type=Path)
    parser.add_argument('occupied', type=int, nargs='+')
    parser.add_argument('--bins', type=int, default=48)
    parser.add_argument('--shrink', action='store_true',
                        help='try deleting each mark once before producing the certificate')
    args = parser.parse_args()
    core = sorted(args.occupied)
    if len(set(core)) != len(core) or not set(core) <= set(range(32)) or not 1 <= len(core) <= 27:
        parser.error('give up to 27 distinct mark indices in [0,31]')
    directory = args.engine_dir.resolve()
    lib = load_module('sqlib',directory/'sqlib.py')
    points = marks()
    grid = lib.angle_grid(args.bins)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        def run(active, cert=None):
            return lib.run_engine(BOARD,CORE/2,points,active,active,K=args.bins,grid=grid,
                                  maxnodes=1,workdir=td,cert=cert)['result']
        if args.shrink:
            for i in core.copy():
                trial = [j for j in core if j != i]
                if trial and run(trial) == 'EXCLUDED':
                    core = trial
        receipt = checked_certificate(lib, directory, tmp, core, args.bins)
        args.output_dir.mkdir(parents=True,exist_ok=True)
        target = args.output_dir/('-'.join(map(str,core))+'.cert')
        with target.open('xb') as dst:
            dst.write((tmp/'certificate').read_bytes())
        print(receipt)
        print(target)


if __name__ == '__main__':
    main()
