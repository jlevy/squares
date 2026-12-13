"""Scratch diagnostic (decides nothing): for one square, its contacts in lane r1223's
geometry, with the transverse positions of corner contacts and face overlaps in that
square's frame, at the refined centre."""
import sys

sys.path.insert(0, "/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs")
import r1223_geometry as geometry  # noqa: E402
import r1223_root as root  # noqa: E402
from r1223_model import Model  # noqa: E402

inp = sys.argv[1]
target = int(sys.argv[2])
model = Model(inp)
r = root.decide(model)
dec = geometry.decide(model, r["box"])
geo = dec.geo


def f(x):
    return float(x.mid()) if hasattr(x, "mid") else float(x)


ct = [f(v) for v in geo.centre[target]]
fr = geo.frames[target]
u = [f(v) for v in fr.u]
v = [f(v) for v in fr.v]
print("square", target, "frame", model.frames[target], "centre", ct, "u", u)
for fc in dec.faces:
    if target in (fc["i"], fc["j"]):
        print("face", fc["i"], fc["j"], "axis", fc["axis"], "sigma", fc["sigma"], "df", f(fc["df"]), "overlap in frame of", fc["i"], [f(fc["lo"]), f(fc["hi"])])
for ce in dec.corner_edge:
    if target in (ce["owner"], ce["other"]):
        a, b = ce["owner"], ce["other"]
        fa = geo.frames[a]
        ua = [f(x) for x in fa.u]
        va = [f(x) for x in fa.v]
        cb = [f(x) for x in geo.centre[b]]
        fb = geo.frames[b]
        ub = [f(x) for x in fb.u]
        vb = [f(x) for x in fb.v]
        k0, k1 = (float(x) for x in ce["corner"])
        # the corner of b in world coordinates, then in a's frame relative to a's centre
        p = [cb[0] + k0 * ub[0] + k1 * vb[0], cb[1] + k0 * ub[1] + k1 * vb[1]]
        ca = [f(x) for x in geo.centre[a]]
        rel = [p[0] - ca[0], p[1] - ca[1]]
        print("corner of", b, "on edge of", a, "axis", ce["axis"], "sigma", ce["sigma"], "corner", ce["corner"], "position in", a, "frame (u, v):", round(rel[0] * ua[0] + rel[1] * ua[1], 12), round(rel[0] * va[0] + rel[1] * va[1], 12))
for w in dec.walls:
    if w["square"] == target:
        print("wall", w)
