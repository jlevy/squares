# Review Packet: Issue #1223, Local-Minimality Certificates for 22 Algebraic Packings (Stage 4 Blind Review, 13 December 2026)

Plan, programs, receipts and replay output of blind Stage 4 review lane `r1223` (import
bead `think-1jzh`, with `think-guq9` and `think-lgv0`) for
[`docs/project/reviews/review-2026-12-13-de-winter-1223-local-minima.md`](../../../../docs/project/reviews/review-2026-12-13-de-winter-1223-local-minima.md).
The subject is `attachments/local-minima-22.zip` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`: Git blob
`bd6483e49b84b8f1348ae7bcb7f5de605566b60e`, 781,744 bytes, SHA-256
`f27e99f8bcb9a23663fbc1c10ce1cd89a052edeb238549129e9973a60af23860`, 129 members, whose
`SHA256SUMS` lists the other 128.

The packet retains none of the archive’s files: only digests, this lane’s programs, its
receipts, two rational certificates of its own, and the output the archive’s programs
printed when they were replayed here.

## The Order of Work

Each freeze is a commit on the lane’s branch. `sha256sum -c` of the digest lines of a
freeze file, from this directory, checks it (the first checker freeze no longer matches
three programs, which the amendment changed).

| Freeze | UTC, by the commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-13 05:03:38 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1223.json`, `programs/explore/` | Every program of the archive, `ISSUE-local.md`, `ISSUE-polynomials.md`, the proof notes of the polynomial claims, and every file of `records/` but `local.txt` |
| `frozen/checker-frozen-digests.txt` | 2026-12-13 05:44:30 | the eight `r1223_*` programs of the plan, `programs/data/`, `frozen/selftest-receipt.txt` | The same |
| `frozen/checker-amended-digests.txt` | 2026-12-13 06:09:56 | `r1223_geometry.py`, `r1223_foc.py` and `r1223_propose.py` with `--radius-exp` and a clean refusal; `r1223_tally.py` and `r1223_sides.py` added; `frozen/selftest-receipt-amended.txt` | The same |
| `frozen/findings-frozen-digests.txt` | 2026-12-13 06:14:31 | `frozen/findings.txt`, every receipt under `receipts/` and both certificates | The same |

Between the plan and the findings the archive’s data was read as data:
`records/geometry-independent.txt`, `records/explicit206.txt` and
`n175-262/coefficients.json`, besides the JSON inputs. After the findings freeze the
archive’s programs were read and replayed (`replay/`), the diagnostics of the batch were
retained (`programs/diag/`, `receipts/diag/`), and three short measurements were written
(`programs/replay/`).

## Programs

All of this lane’s deciders use the Python 3.14 standard library alone, import nothing
from the archive or from this repository’s packages, and sit outside the linted tree as
archived review programs.

| Program | Frozen before the archive’s programs were read | What it does |
| --- | --- | --- |
| `r1223_model.py` | yes | The reader of `main/algebraic/nN.json`; rational intervals; sparse polynomials over $\mathbb{Q}$; the rows rebuilt as twice the clearance times the half-angle denominators; arithmetic in $\mathbb{Q}(\alpha)$ |
| `r1223_root.py` | yes | H1: exact linear relations among the rows, then a Krawczyk test on a square system, stationary where the input says so |
| `r1223_qalpha.py` | yes | H1 exactly at 175, and $\lVert P_* - Q_* \rVert = 1$ for the middle squares, as identities modulo the degree-9 polynomial of `data/q175.json` |
| `r1223_geometry.py` | yes; amended | H2: corners in the box, pairs apart or exact contacts, each contact classified, the separating axis of each non-parallel contact forced |
| `r1223_propose.py` | yes; amended | A support and weights for the first-order system, in binary64 with NumPy, SciPy and HiGHS. It decides nothing |
| `r1223_foc.py` | yes; amended | H4 and the first-order part of H5: balance by an interval solve, rank, exact freeness |
| `r1223_inner.py` | yes | A rational packing from a configuration, dilated by $1 + 10^{-30}$ about the corner and rounded to 60 places, decided exactly and written as an `evand-cert` file |
| `r1223_selftest.py` | yes | 15 synthetic tests |
| `r1223_tally.py`, `r1223_sides.py` | yes, at the amendment | The per-count table of the receipts (decides nothing); the 24-place ceilings and the house comparisons from the root receipts |
| `diag/*.py` | written between the checker and findings freezes, retained after | Diagnostics of the batch: the least $\ell^1$ residual of the balance, the Farkas alternative, the torques on one square, the gaps of named pairs, the support of the linear program. They decide nothing, and their path to `programs/` is absolute, as they ran |
| `run/*.sh` | no; they ran the frozen and amended programs unchanged | The batch (`one.sh`), the reruns at a finer offset (`den.sh`) and at a finer radius (`rad.sh`), and the controls K1 to K8 (`controls.sh`); they name this session’s absolute paths |
| `replay/*.sh` | no | The wrappers that replayed the archive’s programs; they name this session’s scratch paths |
| `replay/cmp_sides.py`, `replay/readme12.py`, `replay/t261_sides.py` | no | The archive’s side enclosures against this lane’s; the 12-place sides of the archive’s README decided against the root receipts; T-261’s sides at the shared counts against the archive’s |

## Receipts

- `receipts/root/`, `receipts/geometry/`, `receipts/hints/`, `receipts/foc/`: one
  receipt per count and run; a suffix `-d6` marks section offsets at $1/10^6$ of the
  overlap and `-r100` a box radius of $10^{-100}$. `receipts/logs/` holds each run’s log.
- `receipts/root-tight/n206.json`: the root at 206 at radius $10^{-150}$, for the
  comparison with T-174.
- `receipts/qalpha-175.json`, `receipts/sides.json`, `receipts/inner/`: 175 exactly,
  the printed sides, and the rational packings at 261 and 303.
- `receipts/register/`: `devtools.measure_identity` and `devtools.contraction_margin`
  at 261 and 303 against T-351 and T-278.
- `receipts/controls/`: K1 to K10 of `programs/controls-plan.json`.
- `receipts/diag/`: the diagnostics’ output.
- `certs/r1223-n261.cert` and `certs/r1223-n303.cert`: the rational packings.
- `replay/`: what the archive’s programs printed, with the scratch prefix of the
  archive replaced by `ARCHIVE`, and this lane’s three measurements.

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I -B`, `P` this packet’s `programs/`, `A` a
fresh directory holding the archive unpacked with its `SHA256SUMS` checked, and `W` a
scratch directory. From any directory outside `A`, one count goes through the pipeline
as:

```bash
$PY $P/r1223_selftest.py
$PY $P/r1223_root.py     $A/main/algebraic/n206.json --out W/root-n206.json
$PY $P/r1223_geometry.py $A/main/algebraic/n206.json --out W/geometry-n206.json
$PY $P/r1223_propose.py  stress $A/main/algebraic/n206.json W/hint-n206.json
$PY $P/r1223_foc.py      $A/main/algebraic/n206.json W/hint-n206.json --out W/foc-n206.json
```

At 175 the identities are decided first, and the two middle squares are then eliminated
in the last two steps, with the checker reading the identities’ receipt:

```bash
$PY $P/r1223_qalpha.py  $A/main/algebraic/n175.json $P/data/q175.json \
    --middle 97 --middle 142 --out W/qalpha-175.json
$PY $P/r1223_propose.py stress $A/main/algebraic/n175.json W/hint-n175.json \
    --eliminate 97 --eliminate 142
$PY $P/r1223_foc.py     $A/main/algebraic/n175.json W/hint-n175.json \
    --eliminate 97 --eliminate 142 --qalpha W/qalpha-175.json --out W/foc-n175.json
```

The reruns at 211, 241, 261 and 307 gave the proposer and the checker
`--offset-den 1000000`, which certified 211 and 241 and was refused again at 261 and
307. Those at 130 and 306 gave all four steps `--radius-exp 100` and the last two that
offset as well, which certified 306 and was refused again at 130. `data/q175.json` is the output of
`$PY $P/r1223_propose.py qalpha $A/main/algebraic/n175.json W/q175.json` (PSLQ at 2,500
digits, about four minutes), which `r1223_qalpha.py` then decides exactly.
`r1223_inner.py` takes `--house` with the house’s side and `--cert` for the certificate
it writes. Each program’s docstring gives its full usage.

`programs/run/` holds the four scripts that ran the batch, the reruns at the finer offset
and radius, and the controls. Like the replay wrappers, they name this session’s
absolute paths, and the first unpacked copy of the archive is their `X`.

The archive’s own replay is `python3 -I -B $A/verify.py` with assertions on. The
wrappers under `programs/replay/` show how the others were run from outside their
folders.

## What Is Not Here

No program of the archive, no copy of its records, and no independent decision about the
eleven counts that need second order: those remain the archive’s, replayed only.

## Validation Addendum (2026-12-13)

`programs-validation-2026-12-13/` and `out-validation-2026-12-13/` hold the follow-up
clean-room checks for beads `think-k9ui` (H7 explicit neighbourhood at 206) and
`think-usu0` (polynomial relations, H1, H2 and H3–H6 first-order local minimality at
304). All frozen files under `frozen/`, `programs/` and `receipts/` are untouched.

| File | Result |
| --- | --- |
| `programs-validation-2026-12-13/val_n206_h7.py` | Clean-room 640-bit interval verifier of Sections 1–4 of `n206/UNRESTRICTED206.md` reading `n206/model206.json` only |
| `out-validation-2026-12-13/n206-h7-validation.json` | H7 certified on $(\mathrm{DC} = 10^{-9}, \mathrm{DT} = 10^{-11})$ via a 65×65 system ($\min \ell = 1.572 \times 10^{-3}$, $\gamma = 6.579 \times 10^{-7} < 1/2$); 5 of 5 negative controls refused (3.27 s CPU) |
| `programs-validation-2026-12-13/val_n304.py` | Exact polynomial syzygy checker for rows 14 and 19 at 304, then `r1223_root`, `r1223_geometry` and `r1223_foc` |
| `out-validation-2026-12-13/n304-validation.json`, `n304-hint.json` | H1 (`10^{-100}` Krawczyk, both syzygies exact, printed 24- and 12-place ceilings exact), H2 (`packing`, 0 refusals, 16 close pairs separated by $1.24 \times 10^{-94}$ to $1.35 \times 10^{-61}$) and H3–H6 (`certified`, support 1,115, rank 744/744, least weight $8.864 \times 10^{-8}$) all decided; 6 of 6 negative controls refused (39.83 s CPU) |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
