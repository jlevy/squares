"""GPT-6.3 Astra under the direction of Joost de Winter.
Search for light squares, then evaluate the lowest candidates with integers.
This diagnostic does not establish a lower bound over all positions.
"""
import math
import os
from pathlib import Path
import subprocess as sp
import tempfile
import vertical

ROOT = Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory() as work:
        exe = Path(work)/('hunt.exe' if os.name=='nt' else 'hunt')
        sp.run([os.environ.get('CXX','g++'),'-O3','-std=c++17',
                str(ROOT/'tests/hunt.cpp'),'-o',str(exe)],check=True)
        for k in (28,29):
            table = ROOT/f'side{k}.txt'
            vertical.setup(table)
            raw = sp.check_output([str(exe),str(table)],text=True)
            data = [list(map(float,row.split())) for row in raw.splitlines()]
            if len(data)!=50000 or any(len(row)!=4 or not all(map(math.isfinite,row)) for row in data):
                raise ValueError('incomplete search')
            data.sort(key=lambda t:t[3])
            # Use integers on the closest dyadic placements. Stay below the angular endpoint.
            limit = math.isqrt(2*vertical.uf**2)-vertical.uf
            tick = 576*2**44
            worst = None
            for x,y,u,est in data[:512]:
                box = (round(x*vertical.xf),round(y*vertical.xf),min(limit,round(u*vertical.uf)))
                if not (0 < box[0] <= vertical.m*vertical.xf and 0 < box[1] <= vertical.m*vertical.xf and 0 < box[2] <= limit):
                    raise ValueError('outside diagnostic domain')
                v=vertical.exact(*box)
                if v<0 or abs(1+v/tick-est)>2e-7:
                    raise ValueError(('check candidate manually',box,est,v))
                worst=min(worst,(v,box)) if worst is not None else (v,box)
            print('Side',k,'50000 starts, lowest floating mass',format(data[0][3],'.12f'))
            print('512 dyadic retests, lowest margin in ticks and placement',worst,flush=True)
if __name__=='__main__':main()
