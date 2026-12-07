# At least four tilted squares in an 18-square packing at side 4.82288

## Claim

In any packing of 18 unit squares in a square of side $4.82288=60286/12500$, at least four unit squares have edges that are not parallel to the container edges. Interiors are disjoint and boundary contact is allowed. The claim also applies to smaller containers by embedding them in the $4.82288$ container.

At $T=(7+\sqrt{7})/2\approx4.822875655532295$, four tilts suffice. Mats Gustafsson's 1981 construction already establishes sufficiency, as recorded in Figure 7 of Friedman's survey. Together with the exclusion proved here, this gives a minimum of four tilted squares at the fixed side $T$. The unrestricted minimum container side for 18 squares remains open. [Friedman's survey, Figure 7](https://www.combinatorics.org/files/Surveys/ds7/ds7v5-2009/ds7-2009.html) · [Historical packing catalogue](https://kingbird.myphotos.cc/packing/squares_in_squares__compared.html) · [Current 18-square case record](https://squaremath.org/cases/18.html)

## Geometric reduction

1. Place four equally spaced marks on each coordinate axis, with the outermost marks exactly 0.99999 from the corresponding walls. The spacings and end gaps are all less than one. Each axis-parallel unit square contains a marked grid point in its interior. If 15 squares are parallel to the container, choose one distinct point for each and leave one unassigned. The other three squares retain their full range of orientations, including zero.
2. A horizontal or vertical line through four assigned points already uses four unit lengths. A remaining square centered at distance $D$ from such a line has a section of length at most $d=4.82288-4$. For reduced angle $\theta\in[0,\pi/4]$, write $w=\cos\theta+\sin\theta$. Cutting near a corner, or missing the square altogether, gives $D\ge(w-d(w^2-1))/2$. At zero angle the same inequality follows directly. Adding the square's half-width shows that its center cannot fit between a full outer mark line and the wall. The resulting horizontal and vertical intervals contain every possible center.
3. The unassigned point lies at a corner, at a noncorner edge point, or in the interior, up to square symmetries. These three cases have 165, 56, and 20 unordered placements of the three centers in their allowed regions, respectively. After the residual reflections there are 161 representatives. A second enumeration maps 4,900 labelled entries to the same 241 placements.

## Computational verification

The three variable rotations are covered by closed rational intervals in the half-angle tangent, in both senses of rotation. Given an interval of width $h$, a square of side $1/(1+h)$ at the angle corresponding to its midpoint fits inside every real square in the interval with the same center. The model uses that necessary condition and the true separation inequalities with conservative bounds over the angle intervals. Selected leaves also impose shared section-length bounds. It uses integer coordinates rounded from real centers with at most half a grid step of error per coordinate. Bounds are expanded to allow that error and the rounding of coefficients, so that any real packing induces a feasible integer assignment in one leaf. These geometric relaxations and their rounding are described in more detail in the bundled [technical notes](README.txt) and source.

The bundled replay contains 574 final leaves. All returned `INFEASIBLE`. Of these, 147 use the base model, 7 use extra constraints, 126 group angle intervals, and 294 enumerate the angle intervals of two squares explicitly. The third angle retains full coverage in the last group. The audit script checks that the retained verdicts cover exactly the required leaves. The control script independently regenerates the position census and checks rational geometric boundary cases.

Run these commands with Python 3.12 from this directory or from the unpacked replay archive.

```text
python -m pip install -r requirements.txt
python n18_fifteen_audit.py --check-replay n18_fifteen_verified.jsonl
python n18_fifteen_controls.py
python n18_fifteen_audit.py --workers 8 --seconds 180 --replay fresh.jsonl
```

The last command runs the integer solver again for every final leaf. The per-leaf time budget may need adjustment on slower machines. An `UNKNOWN` result leaves that replay incomplete. The argument relies on the stated geometric reduction, the model generator, and OR-Tools CP-SAT's infeasibility verdicts. An independent implementation or a proof-assistant formalization would provide a further check.

## Files and attribution

- [Location census](census.csv) and [center-region diagram](locations.png)
- [Complete replay archive](n18-15flat-complete-replay.zip) and its [file checksums](SHA256SUMS)
- [Exact 14-flat witness](n18-14flat-wide-exact.json), [diagram](n18-14flat-wide-contacts.png), and vertex and support-width verifiers. This illustrative witness was developed in the course of the work. The sufficiency of four tilts is credited to Gustafsson's earlier construction.

Python's standard library is sufficient to check the illustrative witness.

```text
python n18_wide_exact.py n18-14flat-wide-exact.json
python n18_wide_support_check.py n18-14flat-wide-exact.json
```

The historical catalogue describes the Gustafsson diagram as an alternative with a minimal number of rotated squares. We found the diagram and the catalogue description in the sources cited above. We welcome references to any earlier argument ruling out three or fewer tilts.

Reported by GitHub user `zengxiaohan66-ui`. The [earlier report](https://github.com/jlevy/squares/issues/1115) concerned 16 axis-parallel squares and two tilts of at least 36 degrees. OpenAI Codex assisted with developing the geometry, implementing the search and checkers, and preparing the report.
