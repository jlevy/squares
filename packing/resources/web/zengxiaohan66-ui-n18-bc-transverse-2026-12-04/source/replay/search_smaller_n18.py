"""Explore rotations and moves for 18 tiles, then check any improvement exactly."""
import argparse
from fractions import Fraction as F
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time

for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np
from numba import njit
from scipy.optimize import minimize


BASE = Path(__file__).resolve().parents[2]
KNOWN = (7+math.sqrt(7))/2
N = 18
I, J = np.triu_indices(N, 1)
DELTA = 1e-11


def placement(n):
    path = f'HEAD:packing/witnesses/known-best/n-{n:03d}.yaml'
    raw = subprocess.check_output(['git', '-C', str(BASE/'work/squares'), 'show', path], text=True)
    pairs = re.findall(r"- id: \d+\s+center:\s+- '([^']+)'\s+- '([^']+)'\s+angle: '([^']+)'", raw)
    side = float(re.search(r"(?m)^  side: '?([0-9.]+)", raw)[1])
    p = np.asarray(pairs, float)
    assert len(p) == n
    p[:, 2] = (np.radians(p[:, 2])+np.pi/4)%(np.pi/2)-np.pi/4
    return p, side


@njit(cache=True)
def radius(angle, eps):
    c, s = np.cos(angle), np.sin(angle)
    h_c, h_s = np.sqrt(c*c+eps*eps), np.sqrt(s*s+eps*eps)
    dh_c = -s*c/h_c if h_c else 0.
    dh_s = s*c/h_s if h_s else 0.
    return .5*(h_c+h_s), .5*(dh_c+dh_s)


@njit(cache=True)
def pair_gap(p, i, j, choice, eps):
    owner, other = (i,j) if choice < 2 else (j,i)
    angle = p[owner,2] + (choice % 2)*np.pi/2
    c, s = np.cos(angle), np.sin(angle)
    dx, dy = p[j,0]-p[i,0], p[j,1]-p[i,1]
    d = c*dx+s*dy
    if d < 0:
        c, s, d = -c, -s, -d
    h, dh = radius(p[other,2]-p[owner,2], eps)
    return d-.5-h, c, s, owner, other, -s*dx+c*dy+dh, -dh


@njit(cache=True)
def evaluate(z, axes, eps):
    p = z[:-1].reshape((N,3))
    gaps = np.empty(4*N+len(I))
    jac = np.zeros((len(gaps), len(z)))
    for i in range(N):
        x, y, a = p[i]
        h, dh = radius(a, eps)
        r, q = 4*i, 3*i
        gaps[r:r+4] = np.array([x-h, y-h, z[-1]-x-h, z[-1]-y-h])
        jac[r:r+4,q+2] = -dh
        jac[r,q] = jac[r+1,q+1] = jac[r+2,-1] = jac[r+3,-1] = 1.
        jac[r+2,q] = jac[r+3,q+1] = -1.
    for k in range(len(I)):
        i, j = I[k], J[k]
        choice = axes[k]
        if choice < 0:
            best = -100.
            for a in range(4):
                value = pair_gap(p,i,j,a,eps)[0]
                if value > best:
                    choice, best = a, value
        gap, c, s, owner, other, da, db = pair_gap(p,i,j,choice,eps)
        r = 4*N+k
        gaps[r] = gap
        jac[r,3*i], jac[r,3*i+1] = -c,-s
        jac[r,3*j], jac[r,3*j+1] = c,s
        jac[r,3*owner+2], jac[r,3*other+2] = da,db
    return gaps, jac


@njit(cache=True)
def axes_at(z, random):
    p = z[:-1].reshape((N,3))
    axes = np.empty(len(I), dtype=np.int64)
    for k in range(len(I)):
        best = -100.
        for a in range(4):
            v = pair_gap(p,I[k],J[k],a,0.)[0]+random[k,a]
            if v > best:
                best, axes[k] = v,a
    return axes


def exact_check(data):
    side = F(data['side'])
    all_corners = []
    normals = []
    for sq in data['squares']:
        x,y,t = (F(sq[k]) for k in ('x','y','tan_half'))
        c,s = (1-t*t)/(1+t*t),2*t/(1+t*t)
        points = [(x+(a*c-b*s)/2,y+(a*s+b*c)/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        if any(v < 0 or v > side for coord in points for v in coord):
            return False
        all_corners.append(points)
        normals.append(((c,s),(-s,c)))
    for i,j in zip(I,J):
        for nx,ny in (*normals[i],*normals[j]):
            a,b = ([x*nx+y*ny for x,y in all_corners[k]] for k in (i,j))
            if max(a) <= min(b) or max(b) <= min(a):
                break
        else:
            return False
    return True


def rationalize(z, gap):
    grow = 1+max(3e-9, -4*gap+3e-10)
    side = str(math.ceil(z[-1]*grow*10**12)/10**12)
    data = {'n': N, 'side': side, 'squares': [
        {'x': f'{x*grow:.12f}', 'y': f'{y*grow:.12f}', 'tan_half': f'{math.tan(a/2):.14f}'}
        for x,y,a in z[:-1].reshape((N,3))]}
    # (7+sqrt(7))/2 is larger iff 2*side-7 < sqrt(7).
    comparison = 2*F(side)-7
    if (comparison <= 0 or comparison**2 < 7) and exact_check(data):
        return data
    return None


def solve(start, rng):
    objective = np.zeros_like(start)
    objective[-1] = 1.
    z = start.copy()
    for _ in range(2):
        chosen = axes_at(z,rng.normal(0,1e-8,(len(I),4)))
        def margins(p):
            return evaluate(p, chosen, DELTA)[0]
        def gradient(p):
            return evaluate(p, chosen, DELTA)[1]
        out = minimize(lambda p: p[-1], z, jac=lambda p: objective,
                       constraints={'type':'ineq','fun':margins,'jac':gradient}, method='SLSQP',
                       bounds=[(0,5.5),(0,5.5),(-1.57,1.57)]*N+[(math.sqrt(18),5.5)],
                       options={'maxiter':180,'ftol':2e-11})
        z = out.x
    return z


def squeeze(start, side):
    z = start.copy()
    z[:-1].reshape(N,3)[:,:2] *= side/z[-1]
    z[-1] = side
    dynamic = np.full(len(I),-1,dtype=int)
    def energy(x):
        full = np.r_[x,side]
        g,j = evaluate(full,dynamic,1e-8)
        miss = np.minimum(0,g)
        return .5*float(miss@miss), miss@j[:,:-1]
    fit = minimize(energy, z[:-1], method='L-BFGS-B', jac=True,
                   bounds=[(0,side),(0,side),(-1.57,1.57)]*N,
                   options={'maxiter':700,'ftol':1e-15,'gtol':4e-10,'maxls':35})
    return np.r_[fit.x,side], float(fit.fun)


@njit(cache=True)
def insertion_seeds(existing, options):
    scores = np.zeros(len(options))
    p = np.empty((N,3))
    p[:N-1] = existing
    for k in range(len(options)):
        p[-1] = options[k]
        for i in range(N-1):
            best = -100.
            for a in range(4):
                best = max(best, pair_gap(p,i,N-1,a,0.)[0])
            if best < 0:
                scores[k] += best*best
    return scores


def broader_seeds(rng):
    initial, side = placement(17)
    start_side = KNOWN + .03
    initial[:, :2] *= start_side / side
    options = np.array([(x,y,a) for a in np.linspace(-np.pi/4,np.pi/4,9)
                        for x in np.linspace(.65,start_side-.65,15)
                        for y in np.linspace(.65,start_side-.65,15)])
    best = np.argsort(insertion_seeds(initial, options))
    inserted = []
    for k in best:
        p = options[k]
        if any(np.linalg.norm((p-q)*[1,1,.4])<.23 for q in inserted):
            continue
        inserted.append(p)
        v = np.vstack([initial,p])
        yield f'17-plus-{len(inserted)}',np.r_[v.ravel(),start_side]
        if len(inserted)>=14:
            break
    grid = np.array([(x+.5,y+.5,0.) for x in range(5) for y in range(4)])
    for i in range(16):
        removed = rng.choice(len(grid), 2, replace=False)
        pose = np.delete(grid,removed,axis=0) + rng.normal(0.,.13,(N,3))
        yield f'grid-{i+1}',np.r_[pose.ravel(),5.1]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--jitter', type=int, default=28)
    cli.add_argument('--seed', type=int, default=82188)
    cli.add_argument('--broader', action='store_true')
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    rng = np.random.default_rng(args.seed)
    a,la = placement(18)
    if args.broader:
        setup = list(broader_seeds(rng))
    else:
        b,lb = placement(19)
        setup = [('known-18', np.r_[a.ravel(),la])]
        for i in range(len(b)):
            setup.append((f'19-minus-{i+1}', np.r_[np.delete(b,i,axis=0).ravel(),lb]))
        levels = (0.004, .015, .045, .10)
        for i in range(args.jitter):
            bump = levels[i%len(levels)]
            seed = a if i%3 else np.delete(b,i%len(b),axis=0) * [la/lb,la/lb,1.]
            noisy = seed+rng.normal(0,bump,seed.shape)
            setup.append((f'perturb-{i+1}', np.r_[noisy.ravel(),la+.02]))
    best = np.r_[a.ravel(),la]
    started = time.monotonic()
    stats = []
    for index, (label, start) in enumerate(setup):
        fixed = None
        if label != 'known-18':
            start,fixed = squeeze(start,KNOWN - (0.001 if index%2==0 else 0.00008))
        z = solve(start,rng)
        gap = float(evaluate(z,np.full(len(I),-1,dtype=int),0.)[0].min())
        if z[-1] < best[-1]+1e-9 and gap >= -2e-9:
            best = z.copy()
        certified = rationalize(z,gap) if z[-1] < KNOWN-1e-9 and gap >= -5e-7 else None
        result = {'trial':label,'numerical_side':float(z[-1]),'worst_gap':gap,
                  'fixed_frame_penalty':fixed,'exact_improvement':bool(certified),
                  'elapsed':round(time.monotonic()-started,2)}
        stats.append(result)
        print(json.dumps(result),flush=True)
        (args.out/'trials.json').write_text(json.dumps(stats,indent=2),encoding='ascii')
        if certified:
            (args.out/'certified-smaller.json').write_text(json.dumps(certified,indent=2),encoding='ascii')
            break
    (args.out/'best-numerical.json').write_text(json.dumps(best.tolist()),encoding='ascii')


if __name__ == '__main__':
    main()
