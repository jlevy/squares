# Review Packet: Issue #1227, a Candidate Proof That s(20) = 5

The retained programs, receipts and freeze records of the blind Stage 4 review lane
`r1227`, run on 2026-12-13 for
[the review](../../../../docs/project/reviews/review-2026-12-13-de-winter-1227-s20-optimality.md)
of issue [#1227](https://github.com/jlevy/squares/issues/1227) (import bead
`think-uu1r`). The subject is the folder `s20_proof` of `JoostdeWinter/square-packing`
at `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`. The source itself is not retained here;
its digests are in the review.

## Order of Work

Each freeze is a commit on the lane’s branch; its digests can be checked with
`sha256sum -c` from this directory.

| Step | When (UTC) | Commit | Record |
| --- | --- | --- | --- |
| Plan, controls and issue copy frozen, before any program of the source was read | 04:39:17 | `b7b74bf6df` | `frozen/plan-frozen-digests.txt` |
| Clean-room programs and their receipts frozen, before any program of the source was read | 05:00:39 | `1d094ec9d6` | `frozen/checker-frozen-digests.txt` |
| Findings frozen, before any program, audit note or log of the source was read | 05:01:36 | `cbd8b749cb` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |
| Source programs read; the source’s replay run at two workers | 05:02:13 to 05:18:52, then the quick checks | | `replay/` |
| Review written | | | the review document |

Before the plan, the lane read the proof text and the shape of the data: the README, the
PDF, `Overview.md`, `Geometry.md`, `Paths.md`, `grid/Proof.md` and `corner/Proof.md`,
and the layouts of `data/`, one enclosure, `results/decisions.json` and `certs/`
(`programs/plan.md` lists them).

## Programs

All run under CPython 3.14.7 with `-I`, standard library only, exact
`fractions.Fraction` and integers, importing nothing from the source or from this
repository’s packages. Pass source files as arguments; run from outside the source’s
directory.

| Program | Decides | Usage |
| --- | --- | --- |
| `programs/r1227_orbits.py` | The orbit census of ordered mask pairs (D1) | `r1227_orbits.py OUT.json [--keys DECISIONS.json CASE-INDEX.csv]` |
| `programs/r1227_cover.py` | The base cover at every rotation (D2); a sampled probe of other point sets (M1) | `r1227_cover.py base OUT.json`, `r1227_cover.py sets OUT.json MOVES RACKS...` |
| `programs/r1227_paths.py` | The path-lemma hypotheses for every recorded path step, on the supplied enclosures (D3) | `r1227_paths.py DECISIONS.json ENCLOSURE_DIR OUT.json [--mutate KIND]` |
| `programs/r1227_corner.py` | The corner argument’s numeric inequalities and its untransposed table (D4) | `r1227_corner.py ENCLOSURE OUT.json` |
| `programs/r1227_selftest.py` | The planned controls and unit checks | `r1227_selftest.py SOURCE_DIR OUT.json` |

`programs/plan.md`, `programs/controls-plan.json` and `programs/issue-1227.json` are the
frozen plan, the controls stated before any run, and the issue as fetched.

## Receipts

| File | Program | Summary |
| --- | --- | --- |
| `out/orbits-r1227.json` | `r1227_orbits.py` | 6,787 orbits, Burnside equal; 76 of 76 named pairs least in orbit |
| `out/cover-base-r1227.json` | `r1227_cover.py base` | covered; 64 middle intervals, no bisection |
| `out/cover-sets-r1227.json` | `r1227_cover.py sets` | 141 sets, 257 angles each and quarter-turned, no failure (a sample) |
| `out/paths-r1227.json` | `r1227_paths.py` | 58 of 58 path steps; 41 of 41 path branches |
| `out/corner-r1227.json` | `r1227_corner.py` | 38 of 38 inequalities; untransposed table holds |
| `out/selftest-r1227.json` | `r1227_selftest.py` | 23 rows; K-P1 not as planned (see the review) |
| `replay/` | the source’s `reproduce.py`, `quick.py --dense`, `controls.py`, `grid_digest.py` | `PASS through final`; the stage logs and `audit.json`; the paths in them are the lane’s scratch directories |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
