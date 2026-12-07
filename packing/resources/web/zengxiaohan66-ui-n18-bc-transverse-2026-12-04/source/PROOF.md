# Scope and verification

## Geometry

The container is $[0,L]^2$ with $L=4.82287$. Every tile is a unit square and tile interiors are pairwise disjoint. Put $t_i=0.99999+i(L-2\cdot 0.99999)/3$ for $i=0,1,2,3$. Fourteen labeled, axis-parallel tiles contain their respective marks $(t_i,t_j)$ in their interiors, using every mark except $(t_1,t_1)$ and $(t_1,t_2)$.

| Tile | Reference center |
| --- | --- |
| A | $(1.31,1.39)$ |
| B | $(2.13,1.96)$ |
| C | $(1.69,2.86)$ |
| D | $(2.46,3.51)$ |

Each center coordinate may differ independently from its reference coordinate by at most $0.20$. Each clockwise angle is independent, with its signed angle $\theta_i\in[-45^\circ,0^\circ]$ from the positive $x$ axis. The solver covers half-angle tangent magnitudes up to $0.41422$, slightly beyond the endpoint $\sqrt{2}-1$.

For B/C, require separation along the edge-normal family $(-\sin\theta_i,\cos\theta_i)$ for at least one owner $i\in\{B,C\}$. Here an edge-normal family includes both signs. The relative support requirement in that normal is

$$
\frac{1+|\cos(\theta_B-\theta_C)|+|\sin(\theta_B-\theta_C)|}{2}.
$$

The fixed boxes give $d_x=x_B-x_C>0$ and $d_y=y_C-y_B>0$, with $d_x\le0.84$. For clockwise magnitude $\alpha=-\theta_i$ the forward projection equals $d_y\cos\alpha-d_x\sin\alpha$. The backward projection is at most $0.84\sin\alpha<1$ and cannot meet the support requirement. Forward separation also implies $d_y\ge1$. That lower bound holds on the rounded mesh because translation by one unit adds exactly one unit of mesh steps under the same nearest-point rounding rule.

## Results

| Present tiles in addition to the fourteen aligned tiles | Result |
| --- | --- |
| B, C | [Exact 16-square witness](replay/n18_bc_transverse_witness_BC.json) |
| A, B, C | [Infeasible](replay/n18_bc_transverse_diag_ABC.json) |
| B, C, D | [Infeasible](replay/n18_bc_transverse_diag_BCD.json) |
| A, B, C, D | [Infeasible in the full model](replay/n18_bc_transverse_full.jsonl) and [in all four angle subproblems](replay/n18_bc_transverse_split.jsonl) |

The exact witness gives approximately $0.13210519$ of clearance along the required B/C normal. The check uses rational center coordinates and half-angle tangents, reconstructs all vertices, checks the walls and marks, and tests separation for all pairs. It also checks the prescribed B/C direction.

## Why solver infeasibility gives an exclusion

The integer model is an outer relaxation of the continuous geometry. The following constraints are necessary for any placement in scope.

1. The coordinates of the aligned tiles are bounded by the prescribed marks, the walls, and the order of tiles whose interiors meet the same mark line. For each aligned tile, the overlap of its allowed spans gives a rectangle that it always covers.
2. For an angle bin of half-angle tangent width $w$, a concentric square oriented at the midpoint in half-angle tangent coordinates with side $1/(1+w)$ is contained in the true rotated square. The code removes positions where this smaller square would intersect a rectangle always covered by an aligned tile. Its remaining center regions are enlarged to bounding rectangles. The containment follows from $|d\theta/du|\le2$ for $u=\tan(\theta/2)$ and $|\cos\delta|+|\sin\delta|\le1+|\delta|$ for the angular difference $\delta$.
3. For a separating edge normal, the arc over an angle bin lies in the triangle spanned by the two endpoints and the intersection of the endpoint tangents. A necessary projection inequality holds at some vertex of that triangle whenever it holds at the actual normal. Relative support is bounded below over the bin pair. For B/C only the forward normals just described are allowed. The model also tests non-overlap of the concentric inscribed squares.
4. A marked line has finite length. Each aligned tile known to cross it spends one unit. For a rotated square with angle magnitude $\alpha$ and normal distance $d$ from the line to its center, the chord length is the smaller of the corner formula $((\cos\alpha+\sin\alpha)/2-d)/(\cos\alpha\sin\alpha)$ and the central plateau $1/\max(\cos\alpha,\sin\alpha)$, clipped below at zero. The model uses conservative bounds for the corner and plateau alternatives, and treats the zero-angle boundary conservatively.
5. The mesh has 65,536 steps per unit. Center intervals are widened for a half-step rounding error. Projection and chord inequalities include allowances for coefficient and coordinate rounding. Thus any continuous placement in scope induces a feasible model assignment.

The source of these constraints is in [the model](replay/n18_end_joint.py), [the arc and pair relaxation](replay/n18_fifteen_census.py), [the grid-line bounds](replay/n18_fourteen_adjacent.py), and [the occupied-region clipper](replay/n18_end_clearance.py). The two 17-square checks regenerate the model with one outside tilt absent. The results are computational exclusions that rely on the necessary geometric bounds and OR-Tools CP-SAT. The recorded infeasibility verdicts can be recomputed with the following commands.

```sh
python -m pip install -r requirements.txt
cd replay
python n18_bc_transverse_audit.py
python n18_reverse_cover.py --counts 4 --bc-transverse --full-chord --step .02 --seconds 95 --search-workers 3 --workers 1 --output fresh_full.jsonl
python n18_reverse_cover.py --counts 4 --bc-transverse --full-chord --split B C --step .015 --seconds 95 --search-workers 2 --workers 4 --output fresh_split.jsonl
python n18_bc_transverse_diagnose.py ABC fresh_abc.json --seconds 110
python n18_bc_transverse_diagnose.py BCD fresh_bcd.json --seconds 110
```

A result of `UNKNOWN` on a replay leaves that run unresolved. The archived full model and all four closed angle subproblems returned `INFEASIBLE`.
