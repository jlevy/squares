"""Scratch diagnostic (decides nothing): gaps of named pairs at the refined centre."""
import sys
from fractions import Fraction
sys.path.insert(0, '/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs')
import r1223_root as root
import r1223_geometry as geometry
from r1223_model import Model, Iv, frame_dots
inp = sys.argv[1]; pairs = [tuple(map(int, p.split(','))) for p in sys.argv[2:]]
model = Model(inp)
r = root.decide(model)
x = r['centre']
m = len(model.red)
# a tiny box around the refined centre
box = [Iv.span(v - Fraction(1, 10**150), v + Fraction(1, 10**150)) for v in x]
dec = geometry.Decider(model, box[:m] + box[m:])
for (i, j) in pairs:
    print('pair', i, j, 'frames', model.frames[i], model.frames[j], 'terms', model.terms[2*i:2*i+2], model.terms[2*j:2*j+2])
    for (a, k, b) in ((i, 0, j), (i, 1, j), (j, 0, i), (j, 1, i)):
        g = dec.axis_gap(a, k, b)
        print('   axis', a, k, 'gap', float(g['gap'].mid()), 'width', float(g['gap'].width()))
    cos, sin = frame_dots(dec.geo.frames[i], dec.geo.frames[j])
    print('   cos', cos if not isinstance(cos, Iv) else float(cos.mid()), 'sin', sin if not isinstance(sin, Iv) else float(sin.mid()))
