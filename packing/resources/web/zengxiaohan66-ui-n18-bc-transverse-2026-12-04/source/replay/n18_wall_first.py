"""Construct wall layouts in an empty square, then fill a fixed 4.82287 frame."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import json
from pathlib import Path

from search_smaller_n18 import I, J, N, evaluate, exact_check, pair_gap, radius
import numpy as np
from numba import njit
from scipy.optimize import minimize


TARGET = 4.82287
FAMILIES = (
    ('five-staggered', (2, 1, 1, 1), ()),
    ('six-opposite', (2, 1, 2, 1), ()),
    ('seven-asymmetric', (3, 1, 2, 1), ()),
    ('eight-balanced', (2, 2, 2, 2), ()),
    ('nine-asymmetric', (3, 2, 2, 2), ()),
    ('seven-opposite-corners', (2, 1, 1, 1), (0, 2)),
    ('eight-neighbor-corners', (2, 1, 2, 1), (0, 1)),
    ('eight-one-corner', (2, 2, 1, 2), (0,)),
)


def wall_point(wall, t, side):
    return ((t, .5), (side-.5, t), (side-t, side-.5), (.5, side-t))[wall]


def wall_layout(counts, corners, rng):
    for _ in range(2000):
        center = [(*wall_point(c, .5, TARGET), 0.) for c in corners]
        roles = [-1]*len(center)
        # At each free corner one wall leaves room for the other wall's tile.
        who_leaves_room = rng.choice((0, 1), 4)
        for wall, count in enumerate(counts):
            end_corner = (wall+1) % 4
            left = 1.52 if wall in corners or who_leaves_room[wall] == 0 else .56
            right = 1.52 if end_corner in corners or who_leaves_room[end_corner] == 1 else .56
            room = TARGET-left-right-(count-1)*1.025
            if room < 0:
                break
            gaps = room * rng.dirichlet(np.full(count+1, rng.choice((.45, 1., 2.))))
            ts = left + np.cumsum(gaps[:-1]) + 1.025 * np.arange(count)
            center.extend((*wall_point(wall, t, TARGET), 0.) for t in ts)
            roles.extend([wall]*count)
        else:
            a = np.asarray(center)
            i, j = np.triu_indices(len(a), 1)
            if np.all(np.max(np.abs(a[i, :2]-a[j, :2]), axis=1) >= 1-1e-12):
                return a, roles
    raise RuntimeError('could not sample a disjoint wall layout')


@njit(cache=True)
def insertion_scores(existing, options):
    scores = np.empty(len(options))
    for j in range(len(options)):
        x, y, theta = options[j]
        c, s = np.cos(theta), np.sin(theta)
        best_contact = 1.
        total = 0.
        for i in range(len(existing)):
            dx, dy = x-existing[i, 0], y-existing[i, 1]
            if dx*dx+dy*dy > 2.5:
                continue
            co, si = np.cos(existing[i, 2]), np.sin(existing[i, 2])
            reach = .5*(1+abs(c*co+s*si)+abs(c*si-s*co))
            gap = max(abs(c*dx+s*dy), abs(-s*dx+c*dy),
                      abs(co*dx+si*dy), abs(-si*dx+co*dy))-reach
            total += min(gap, 0.)**2
            best_contact = min(best_contact, abs(gap))
        scores[j] = total + .002*best_contact
    return scores


def fill_initial(anchors, scheme, rng):
    interior = anchors.copy()
    lengths = np.linspace(.05, .95, 17)
    grid = np.array(np.meshgrid(lengths, lengths)).reshape(2, -1).T
    for i in range(len(anchors), N):
        coords = np.vstack((grid+rng.uniform(-.025, .025, grid.shape), rng.random((900, 2))))
        if scheme == 0:
            theta = rng.uniform(-np.pi/4, np.pi/4, len(coords))
        elif scheme == 1:
            theta = rng.choice(np.radians([-37, -24, -12, 0, 12, 24, 37]), len(coords))
        elif scheme == 2:
            angle = rng.choice([-.49, -.35, .35, .49])
            theta = np.where(coords[:, 0] < .48, angle, -angle) + rng.normal(0., .07, len(coords))
        else:
            theta = rng.choice([-.63, -.43, -.16, .16, .43, .63], len(coords))
            if i % 3 == 1:
                theta[:len(coords)//3] = 0.
        half = (np.cos(theta)+np.abs(np.sin(theta)))/2
        xy = half[:, None] + (TARGET-2*half)[:, None]*coords
        trial = np.c_[xy, theta]
        scores = insertion_scores(interior, trial)
        choices = np.argpartition(scores, 5)[:5]
        ix = rng.choice(choices) if scheme % 2 else np.argmin(scores)
        interior = np.vstack((interior, trial[ix]))
    return interior


@njit(cache=True)
def loss(pos, side):
    p = pos.reshape(N, 3)
    g = np.zeros(N*3)
    value = 0.
    for i in range(N):
        x, y, th = p[i]
        h, dh = radius(th, 1e-10)
        terms = (x-h, y-h, side-x-h, side-y-h)
        for wall in range(4):
            gap = min(terms[wall], 0.)
            if gap < 0.:
                value += .5*gap*gap
                g[i*3+wall%2] += gap if wall < 2 else -gap
                g[i*3+2] -= gap*dh
    for k in range(len(I)):
        i, j = I[k], J[k]
        dx, dy = p[j, 0]-p[i, 0], p[j, 1]-p[i, 1]
        if dx*dx+dy*dy > 2.01:
            continue
        best = pair_gap(p, i, j, 0, 1e-10)
        for a in range(1, 4):
            current = pair_gap(p, i, j, a, 1e-10)
            if current[0] > best[0]:
                best = current
        gap, c, s, owner, other, da, db = best
        if gap < 0.:
            value += .5*gap*gap
            g[3*i] -= c*gap
            g[3*i+1] -= s*gap
            g[3*j] += c*gap
            g[3*j+1] += s*gap
            g[3*owner+2] += gap*da
            g[3*other+2] += gap*db
    return value, g


def variable_bounds(anchors, roles, travel):
    ranges = np.tile(np.array([[.5, TARGET-.5], [.5, TARGET-.5], [-1.57, 1.57]]), (N, 1))
    for i, (p, wall) in enumerate(zip(anchors, roles)):
        ranges[3*i+2] = 0.
        if wall == -1:
            ranges[3*i:3*i+2] = p[:2, None]
        else:
            normal = (wall+1) % 2
            along = wall % 2
            ranges[3*i+normal] = p[normal]
            ranges[3*i+along] = [max(.53, p[along]-travel), min(TARGET-.53, p[along]+travel)]
    return ranges


def refine(poses, ranges, steps):
    z = np.clip(poses.ravel(), ranges[:, 0], ranges[:, 1])
    free = ranges[:, 1] > ranges[:, 0]

    def objective(x):
        z[free] = x
        value, derivative = loss(z, TARGET)
        return value, derivative[free]

    fit = minimize(objective, z[free], method='L-BFGS-B', jac=True, bounds=ranges[free],
                   options={'maxiter': steps, 'maxls': 35, 'ftol': 2e-15, 'gtol': 8e-10})
    z[free] = fit.x
    return z.reshape(N, 3), float(fit.fun)


def gaps_at(p, side=TARGET):
    return evaluate(np.r_[p.ravel(), side], np.full(len(I), -1, dtype=int), 0.)[0]


def certificate(p):
    data = {'n': N, 'side': str(TARGET), 'squares': [
        {'x': f'{x:.14f}', 'y': f'{y:.14f}', 'tan_half': f'{np.tan(th/2):.16f}'} for x, y, th in p]}
    if exact_check(data):
        return data
    # Move apart by a tiny amount in the available margin if the calculation
    # was performed in a slightly smaller box. Never grow beyond the target.
    return None


def family_run(task):
    index, repeats, directory = task
    name, counts, corners = FAMILIES[index]
    rng = np.random.default_rng(48228711+10007*index)
    results = []
    file = directory/f'{name}.json'
    for trial in range(repeats):
        anchors, roles = wall_layout(counts, corners, rng)
        p = fill_initial(anchors, trial % 4, rng)
        restricted = variable_bounds(anchors, roles, .25)
        narrow, _ = refine(p, restricted, 430)
        wide = variable_bounds(anchors, roles, .67)
        result, cost = refine(narrow, wide, 550)
        for restart in range(2):
            noise = rng.normal(0., .07 if restart == 0 else .18, result.shape)
            noise[:len(anchors)] *= .3
            candidate, c = refine(result+noise, wide, 470)
            if c < cost:
                result, cost = candidate, c
        g = gaps_at(result)
        entry = {'trial': trial, 'anchors': anchors.tolist(), 'roles': roles, 'poses': result.tolist(),
                 'loss': cost, 'min_gap': float(g.min()), 'contacts_under_tolerance': int(np.count_nonzero(g < -1e-8))}
        results.append(entry)
        file.write_text(json.dumps(results))
        if entry['min_gap'] > -1e-9:
            exact = certificate(result)
            if exact:
                (directory/f'{name}-exact.json').write_text(json.dumps(exact, indent=2))
                break
    best = max(results, key=lambda x: x['min_gap'])
    return dict(family=name, trials=len(results), best_trial=best['trial'], anchors=len(best['roles']),
                best_gap=best['min_gap'], exact=(directory/f'{name}-exact.json').exists())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    cli.add_argument('--repeats', type=int, default=20)
    cli.add_argument('--workers', type=int, default=6)
    args = cli.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    # Populate caches once before starting the Windows worker processes.
    _ = loss(np.zeros(3*N), TARGET)
    _ = insertion_scores(np.zeros((1, 3)), np.zeros((1, 3)))
    _ = gaps_at(np.zeros((N, 3)))
    tasks = [(i, args.repeats, args.directory) for i in range(len(FAMILIES))]
    with ProcessPoolExecutor(args.workers) as pool:
        for result in pool.map(family_run, tasks):
            print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
