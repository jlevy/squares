"""Measure fixed-frame violations and validate an exact packing when one is found."""

import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from n18_wall_first import FAMILIES, TARGET, gaps_at, variable_bounds
from search_smaller_n18 import I, J, KNOWN, N, axes_at, evaluate, placement
import numpy as np
from scipy.optimize import minimize


def max_clearance(initial, ranges, omit=None, side=TARGET, fixed_axes=None):
    """Local minimax fit. An unused tile and its constraints can be dropped."""
    enabled = np.ones(4*N+len(I), dtype=bool)
    for i, (x, y, theta) in enumerate(ranges.reshape(N, 3, 2)):
        if np.all(theta == 0.):
            # The anchor's assigned wall is an exact equality through its bounds.
            enabled[4*i:4*i+4] = [not np.all(x == .5), not np.all(y == .5),
                                  not np.all(x == side-.5), not np.all(y == side-.5)]
    if omit is not None:
        omitted = (omit,) if isinstance(omit,(int,np.integer)) else tuple(omit)
        ranges = ranges.copy()
        for tile in omitted:
            enabled[4*tile:4*tile+4] = False
            enabled[4*N:] &= (I != tile) & (J != tile)
            ranges[3*tile:3*tile+3] = initial[tile, :, None]
    live = ranges[:, 1] > ranges[:, 0]
    z = np.r_[np.clip(initial.ravel(), *ranges.T), side]
    out = z.copy()
    objective = np.r_[np.zeros(live.sum()), -1.]
    bounds = [tuple(x) for x in ranges[live]]+[(None, .2)]
    variation = np.zeros((len(I), 4))
    def gaps(pose):
        if not fixed_axes:
            return gaps_at(pose, side)
        check_axes = np.full(len(I), -1, dtype=int)
        for pair, axis in fixed_axes.items():
            check_axes[pair] = axis
        return evaluate(np.r_[pose.ravel(), side], check_axes, 0.)[0]

    for _ in range(3):
        axes = axes_at(z, variation)
        for pair, axis in (fixed_axes or {}).items():
            axes[pair] = axis

        def inequalities(x):
            z[:-1][live] = x[:-1]
            return evaluate(z, axes, 1e-12)[0][enabled] - x[-1]

        def derivative(x):
            z[:-1][live] = x[:-1]
            jac = evaluate(z, axes, 1e-12)[1][enabled, :-1][:, live]
            return np.c_[jac, -np.ones(len(jac))]

        start = np.r_[z[:-1][live], gaps(z[:-1].reshape(N, 3))[enabled].min()]
        fit = minimize(lambda x: -x[-1], start, jac=lambda x: objective, bounds=bounds, method='SLSQP',
                       constraints={'type': 'ineq', 'fun': inequalities, 'jac': derivative},
                       options={'ftol': 3e-12, 'maxiter': 140})
        z[:-1][live] = fit.x[:-1]
        ngap = gaps(z[:-1].reshape(N, 3))[enabled].min()
        if ngap >= gaps(out[:-1].reshape(N, 3))[enabled].min():
            out = z.copy()
        else:
            z = out.copy()
    return out[:-1].reshape(N, 3), gaps(out[:-1].reshape(N, 3))[enabled]


def exact_witness(poses, width=TARGET):
    """Check all four walls and every unordered pair in rational arithmetic."""
    side = F(str(width))
    vertices, normals, data = [], [], []
    for x, y, theta in poses:
        x, y, t = F(f'{x:.14f}'), F(f'{y:.14f}'), F(f'{np.tan(theta/2):.16f}')
        c, s = (1-t*t)/(1+t*t), (2*t)/(1+t*t)
        points = [(x+(c*i-s*j)/2, y+(s*i+c*j)/2) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))]
        if any(not (0 <= point <= side) for v in points for point in v):
            return None
        vertices.append(points)
        normals.append(((c,s),(-s,c)))
        data.append({'x': str(x), 'y': str(y), 'tan_half': str(t)})
    for i, poly in enumerate(vertices):
        for j, other in enumerate(vertices[:i]):
            for a, b in (*normals[i], *normals[j]):
                u = [a*x+b*y for x,y in poly]
                v = [a*x+b*y for x,y in other]
                if max(u) <= min(v) or max(v) <= min(u):
                    break
            else:
                return None
    return {'n': len(data), 'side': str(width), 'squares': data}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    cli.add_argument('--per-family', type=int, default=3)
    args = cli.parse_args()
    historical, side = placement(N)
    positive_frame = KNOWN + 1e-5
    positive = historical.copy()
    positive[:, :2] *= positive_frame/side
    assert exact_witness(positive, positive_frame) is not None
    negative = historical.copy()
    negative[:, :2] *= TARGET/side
    assert exact_witness(negative, TARGET) is None
    print('Exact controls passed', flush=True)
    records = []
    for name, _, _ in FAMILIES:
        file = args.directory/f'{name}.json'
        if not file.exists():
            continue
        candidates = json.loads(file.read_text())
        for entry in sorted(candidates,key=lambda e: -e['min_gap'])[:args.per_family]:
            anchors = np.asarray(entry['anchors'])
            start = np.asarray(entry['poses'])
            fixed = variable_bounds(anchors, entry['roles'], .85)
            result, g = max_clearance(start, fixed)
            if exact := exact_witness(result):
                (args.directory/'18-exact.json').write_text(json.dumps(exact, indent=2))
            free = np.tile(np.array([[.5, TARGET-.5], [.5, TARGET-.5], [-1.57,1.57]]), (N,1))
            loose, q = max_clearance(result, free)
            if exact := exact_witness(loose):
                (args.directory/'18-exact.json').write_text(json.dumps(exact, indent=2))
            rec = {'family': name, 'trial': entry['trial'], 'wall_gap': float(g.min()), 'free_gap': float(q.min()),
                   'wall_poses': result.tolist(), 'free_poses': loose.tolist(), 'roles': entry['roles'],
                   'anchors': entry['anchors']}
            records.append(rec)
            print({k: rec[k] for k in ('family','trial','wall_gap','free_gap')}, flush=True)
    (args.directory/'polished.json').write_text(json.dumps(records))
    for info in sorted(records, key=lambda r: -r['wall_gap']):
        start = np.asarray(info['wall_poses'])
        ranges = variable_bounds(np.asarray(info['anchors']),info['roles'], .85)
        old_gaps = gaps_at(start)
        affected = np.zeros(N)
        np.add.at(affected,I,np.minimum(0.,old_gaps[4*N:]))
        np.add.at(affected,J,np.minimum(0.,old_gaps[4*N:]))
        # Keep all the designated wall tiles, including any corner tile.
        best_removals = np.argsort(affected[len(info['roles']):])+len(info['roles'])
        for omit in best_removals[:4]:
            result, _ = max_clearance(start,ranges,omit=omit)
            if exact := exact_witness(np.delete(result,omit,axis=0)):
                exact['family'], exact['trial'] = info['family'], info['trial']
                (args.directory/'17-exact.json').write_text(json.dumps(exact,indent=2))
                print(f'Confirmed 17; layout {info["family"]}, trial {info["trial"]}', flush=True)
                return


if __name__ == '__main__':
    main()
