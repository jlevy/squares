"""Integrity and exact sample tests. Run using Python 3.9+ from any directory."""
from pathlib import Path
import os
import subprocess as sp
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import replay
import vertical

ROOT = replay.ROOT
CHECK = replay.require
TABLE = ROOT / 'table.txt'


def rejected(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError('unexpected acceptance')


def check_logs():
    rows = (ROOT / 'logs/full.log').read_text().splitlines()
    replay.check_output(rows)
    for defective in (rows[:-1], rows[:1] + rows[2:], rows[:5] + rows[4:],
                      [line.replace('open 0', 'open 1') for line in rows],
                      [line.replace('87006 ticks', '0 ticks') for line in rows],
                      rows[:-1] + ['PARTIAL RUN: no conclusion']):
        rejected(lambda: replay.check_output(defective))
    print('Reference transcript parsed. Six incomplete or altered transcripts rejected.')


def check_table(exe, work):
    data = TABLE.read_bytes()
    CHECK(replay.table_mass(data) == replay.MASS, 'unexpected fraction')
    words = data.split()
    bad = [(0,b'UNKNOWN','only FINITE'), (1,b'32','only FINITE'),
           (2,b'12','cannot read'), (3,b'1000001','scale'),
           (4,b'-1','entry missing'), (4,b'285212672','entry missing'),
           (5,str(int(words[5])+1).encode(),'diagonal symmetry'),
           (None,b'0','extra data'), (-1,b'','entry missing')]
    path = work/'bad.txt'
    for pos,value,msg in bad:
        changed = words.copy()
        if pos is None:
            changed.append(value)
        else:
            changed[pos] = value
        damaged = b' '.join(changed) + b'\n'
        rejected(lambda: replay.table_mass(damaged))
        path.write_bytes(damaged)
        out = sp.run([str(exe), str(path), '15', '15'], capture_output=True,
                     text=True, timeout=30)
        CHECK(out.returncode == 1 and 'REJECTED: ' + msg in out.stdout,
              'wrong result on altered table ' + str(pos))
    print('Exact mass confirmed. Python and C both rejected nine malformed tables.')


def compare(exe):
    vertical.setup(TABLE)
    sample = list(vertical.tests(12500, 20261228))
    data = ''.join(' '.join(map(str, b))+'\n' for _,b in sample)
    output = sp.check_output([str(exe),str(TABLE)], input=data, text=True)
    rows = output.splitlines()[1:]
    CHECK(len(rows) == len(sample), 'incomplete sample output')
    checked = [0,0]
    gaps = [1<<120,1<<120]
    for (point,box),row in zip(sample,rows):
        CHECK(all(box[2*i] <= point[i] <= box[2*i+1] for i in range(3)),
              'sample outside its box')
        exact = vertical.exact(*point)
        pair = list(map(int,row.split()))
        CHECK(len(pair) == 2, 'missing result')
        for k,bound in enumerate(pair):
            if bound == vertical.FA:
                continue
            CHECK(bound <= exact, 'invalid bound at '+str(point))
            checked[k] += 1
            gaps[k] = min(gaps[k], exact-bound)
    CHECK(checked[0] == len(sample) and checked[1] > 0, 'too few valid comparisons')
    print('12,500 rational points checked by vertical integration.')
    print('Available lower bounds by method',checked,'minimum gaps in ticks',gaps)


def main():
    check_logs()
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        for src,action in [('verify31.c',lambda exe:check_table(exe,d)),
                           ('tests/probe.c',compare)]:
            out = d/(Path(src).stem + ('.exe' if os.name == 'nt' else ''))
            sp.run([os.environ.get('CC','gcc'), *replay.FLAGS,src,'-o',str(out)],
                   cwd=ROOT,check=True)
            action(out)
    print('Diagnostics passed. Run replay.py for the full covering test.')


if __name__ == '__main__':
    main()
