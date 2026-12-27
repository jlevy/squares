# Stage 4 Review of the Regularized Bound at 72: Programs

These are the programs of the stage 4 mathematical review of the regularized bound at 72
that pull request 1475 registers (bead `think-vaoh`), kept as
[epistemics.md, Every Run’s Code Is Kept](../../../../../../epistemics.md#every-runs-code-is-kept)
requires. The review is
`docs/project/reviews/review-2026-12-27-squares-project-regularized-n72-stage4.md`. They
were written by one AI agent (Claude), a tbd-strong-max sub-agent at maximum reasoning,
separately prompted and source-only, not the import lane, and they read every retained
file as data.

Everything runs under the project interpreter in isolated mode,
`packing/.venv/bin/python -I` (CPython 3.14.7). Each program puts its own directory on
`sys.path`, since `-I` leaves it off.
The outputs are in `../out/`; the copies the programs write (the decompressed view and
the corners copy, under `../out/project/w/`) are not kept, and the programs rebuild
them.

## Running Everything

```bash
packing/.venv/bin/python -I programs/s4n72_run_all.py PACKING_ROOT REPO MAIN_REV HEAD_REV OUT_DIR
```

`PACKING_ROOT` is the pull request’s `packing/` directory at `HEAD_REV`, and `REPO` a
clone that holds both revisions, for the record scan.
The review ran the shell original as
`s4n72_run_all.sh /home/user/wt-s4/packing /home/user/squares 0405d388ba 0393a10929 out`
(the full SHAs are in `out/novelty.json`): 2 min 14 s of wall time and 2 min 10 s of
CPU. `out/timings.txt` gives each step’s time.

The two runners, `s4n72_run_all.py` and `s4n72_project.py`, were ported from shell to
Python after the review, line for line, for the repository’s rule that no shell entry
point stands outside `packing/resources/`; the review’s text names the shell originals
it ran, kept byte for byte as `../frozen/s4n72_run_all.sh.txt` and
`../frozen/s4n72_project.sh.txt`. The receipts in `../out/` came from the shell runners.
The ports were run once, on 27 December 2026, from the commit that adds them, as
`s4n72_run_all.py PACKING_ROOT /home/user/squares 0405d388ba 0393a10929 OUT_DIR` into an
empty directory: 2 min 4 s of wall time and 2 min 6 s of CPU. Every JSON receipt it
wrote, 31 files with the `.stdout` copies and the project steps’ outputs, equals the one
in `../out/` apart from CPU times, wall times and absolute paths;
`project/inputs.sha256` holds the same three digests, `timings.txt` and
`project/steps.txt` the same steps in the same order with the same exits, and the
worktree had no changes.

## Which Programs Decide

| Program | Decides | Lines |
| --- | --- | ---: |
| `s4n72_geom.py` with `s4n72_verify.py` | the bound: that the certificate is a packing of 72 unit squares in the square of its stated side | 467 + 233 |
| `s4n72_margin.py` | option D’s comparison: `T-532`’s exact contraction margin, and whether the new side lies below `T-532` shrunk to first contact | 143 |
| `s4n72_novelty.py` | nothing about the bound; it checks the record’s novelty premises (a premise check) | 296 |
| `s4n72_identity.py`, `s4n72_kkt.py` | nothing; they measure | 258, 190 |
| `s4n72_corners.py`, `s4n72_runmod.py`, `s4n72_project.py`, `s4n72_receipts.py`, `s4n72_run_all.py` (the runners are ports of `../frozen/s4n72_project.sh.txt` and `../frozen/s4n72_run_all.sh.txt`, 65 and 36 lines) | nothing; they convert, run the project’s checkers, compare receipts and drive the run | 85, 34, 121, 62, 92 |

`s4n72_geom.py` with `s4n72_verify.py` is registered in
[`verifiers.yaml`](../../../../../frontier/verifiers.yaml) as
`V-squares-project-n72-review-exact`, and `s4n72_margin.py` and `s4n72_novelty.py` as
`V-squares-project-n72-review-margin` and `V-squares-project-n72-review-novelty`,
premise checks of the result’s novelty; the evidence entry
`E-squares-project-regularized-n72-review-exact-feasibility` cites all three.
The other programs decide nothing and check no premise, and no evidence entry cites
them.

## The Programs

### `s4n72_geom.py`

- **Does:** the exact geometry, standard library only (`fractions`, `json`, `re`,
  `gzip`). Readers for Evan Daniel’s text certificate (`n S`, then `x y t` rows), for
  `square-packing-certificate/1` JSON and for centre-basis `Witness/v2` YAML (a line
  parser of its own, no YAML library).
  A square is its centre and its exact unit edge direction, $c = (1 - t^2)/(1 + t^2)$,
  $s = 2t/(1 + t^2)$. `decide()` tests containment on the four corners, and every pair
  by Method A (separating axes on the four edge normals) and Method B (exact
  Sutherland–Hodgman clipping and the shoelace area), with a disc filter checked against
  both.
- **Read:** the mathematics, and the certificate formats from the files themselves.
- **Run:** imported by the other programs.

### `s4n72_verify.py`

- **Does:** `selftest` (13 constructed cases, then 3,000 random pairs of each of four
  kinds, on which Methods A and B must agree); `verify FORMAT PATH --out` (decide one
  file at the side it states); `controls PATH --out` (eight mutants of the certificate
  that must be refused or accepted).
- **Read:** the certificate
  `packing/cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert`
  (`7a26fd33…`), the run’s `view-solved.yaml.gz` (`d7380f1c…`), `T-532`’s
  `n072.cert.json` (`367c670a…`) and the house witness `n-072.yaml` (`e2c62424…`).
- **Run:**
  `packing/.venv/bin/python -I s4n72_verify.py verify evand CERT --out OUT.json`;
  formats `evand`, `bailey-json`, `center-basis`.
- **Printed:** `selftest.json`: 13 of 13, 12,000 of 12,000 agreements.
  `verify-regularized-cert.json`: accepted, least wall clearance $1/(2 \cdot 10^{20})$,
  no corner on a wall, 2,556 pairs by A and by B with no overlap, touching pair or
  disagreement, least gap $\approx 9.99999999999999 \times 10^{-21}$ (squares 1 and 20
  from 0). `verify-view-solved.json`: the same.
  `verify-t532-cert.json` and `verify-house-n072.json`: accepted, wall clearance 0, 20
  corner coordinates on a wall, least gap $6.762 \times 10^{-41}$ (squares 2 and 14).
  `controls-regularized.json`: 8 of 8 as planned.

### `s4n72_margin.py`

- **Does:** `T-532`’s uniform-contraction margin as `devtools.contraction_margin`’s
  docstring specifies it: centres scaled about the origin with rotations fixed,
  $\lambda^* = \max T/M$ over pairs (it asserts that $T$ is the half-width sum on every
  normal), the contracted squares boxed; decides the contracted packing at $L'$ and at
  $\lambda^* - 10^{-60}$; and compares the new side with $L'$, exactly.
- **Read:** the two certificates above, and the docstring of
  `packing/devtools/contraction_margin.py` as the specification.
- **Run:**
  `packing/.venv/bin/python -I s4n72_margin.py T532_CERT_JSON NEW_CERT --out OUT.json`.
- **Printed:** `margin.json`: $1 - \lambda^* = 6.7624 \times 10^{-41}$ at squares 2 and
  14; margin $6.281245921993632 \times 10^{-40}$, an exact rational; the contracted
  packing accepted with that pair touching and refused at $\lambda^* - 10^{-60}$; gain
  $368373008132315466855554773/10^{40}$, $5.8646 \times 10^{25}$ times the margin;
  `within_margin: false`. The new certificate’s own margin is $8.9996 \times 10^{-20}$.

### `s4n72_identity.py`

- **Does:** decides nothing.
  Holds the certificate to the run’s view and `T-532`’s certificate to the house
  witness, exactly; matches the new squares to `T-532`’s under the box’s eight
  symmetries by optimal assignment (`scipy`); measures moves and turns (`mpmath` at 60
  digits), tilt classes, and the certificate and `T-532` against the run’s KKT point
  `solve/witness.exact.txt` (`ad581bb5…`).
- **Read:** the four files above and the KKT point.
- **Run:**
  `packing/.venv/bin/python -I s4n72_identity.py T532_JSON NEW_CERT VIEW_SOLVED_GZ KKT_TXT HOUSE_YAML --out OUT.json`.
- **Printed:** `identity.json`: both pairs of files identical; the identity best, one to
  one; moves beyond $10^{-15}$, $10^{-12}$ to $10^{-6}$, $10^{-3}$ and $10^{-2}$, and
  $10^{-1}$: 71, 5, 2 and 1; largest 0.26563132416894714 (square 4); the 32 tilted
  squares turn by at most $1.98 \times 10^{-12}$ degrees; 18 distinct values of $t$ in
  `T-532`, 7 here; the certificate equals the KKT point dilated by $1 + 10^{-20}$ except
  at squares 1, 4, 16, 35 and 38; `T-532` lies within $8.1 \times 10^{-14}$ of the KKT
  point.

### `s4n72_kkt.py`

- **Does:** decides nothing.
  Checks the first-order (KKT) condition of “minimise $S$” at the run’s KKT point in
  `mpmath` at 80 digits: finds the corner-on-wall and corner-on-edge contacts within
  $10^{-40}$, writes their gradients from the mathematics, picks a support by
  non-negative least squares (`scipy.optimize.nnls`) and solves on it.
- **Read:** the KKT point.
- **Run:** `packing/.venv/bin/python -I s4n72_kkt.py KKT_TXT --out OUT.json`.
- **Printed:** `kkt.json`: 60 wall and 263 pair contacts (150 touching pairs), 323
  constraints in 217 variables; square 35 has none; 171 on the support, residual
  $4.6 \times 10^{-77}$, every multiplier positive ($7.8 \times 10^{-4}$ to $0.289$).

### `s4n72_novelty.py`

- **Does:** decides nothing about the bound.
  Streams every blob of both trees through `git cat-file --batch` (decompressing `.gz`
  and `.xz`) and searches for the side’s numerator, its decimal to 21 places and its 16-
  and 14-place ceilings; reads every case record’s front matter (PyYAML’s safe loader)
  and compares each verified and reported upper bound with the side, exactly where it
  can, by a stated interval or at 60 digits; and lists the register entries at 72 and
  the upper-bound, optimality and exact-side entries at 73 to 81.
- **Read:** the repository at `main` and at the head, as data.
- **Run:**
  `packing/.venv/bin/python -I s4n72_novelty.py REPO MAIN_REV HEAD_REV --out OUT.json`.
- **Printed:** `novelty.json`: on `main` the side occurs only in the producing run’s
  files and the requests entry that queues it; no count above 72 (253 records, to 324)
  has a verified upper bound at or below it, the least being 9 at 73; 73 to 81 hold 9 in
  both lanes; the register proves $s(m) = 9$ for 75 to 80; no count below 72 has a
  verified upper bound above the side.

### `s4n72_corners.py`

- **Does:** decides nothing.
  Writes the certificate as a corners `Witness/v2` file (ids 1 to 72, a `claim` block)
  and reads it back with PyYAML, holding every corner and the side to the certificate’s
  exactly; for `check_rational_witness_independent`, which reads corners only.
- **Run:** `packing/.venv/bin/python -I s4n72_corners.py CERT OUT.yaml`.
- **Printed:** the copy, SHA-256
  `15af0e6371a57028af3ef05b08d691b5129395887075e7b5c8631e1c07e53070`.

### `s4n72_runmod.py`, `s4n72_project.py` and `s4n72_receipts.py`

- **Do:** decide nothing.
  `s4n72_runmod.py` runs a project module under `-I` with the packing root on the path.
  `s4n72_project.py PACKING_ROOT OUT_DIR`, the port of the shell runner the review ran
  (`../frozen/s4n72_project.sh.txt`), runs the project’s checkers for comparison:
  `packing-witness verify` with both backends on the view and the corners copy,
  `devtools.check_rational_witness_independent`, the batch’s `check --replay`,
  `devtools.contraction_margin` and `devtools.measure_identity`, with the batch README’s
  commands except that the certificate is labelled `regularized`; it records the
  worktree’s status. `s4n72_receipts.py` holds the reruns of the two measurements to the
  retained receipts.
- **Printed:** `out/project/steps.txt` and each step’s output: all four
  `packing-witness verify` runs pass; the independent checker refuses the centre-basis
  view as an input form and verifies the corners copy; the replay prints `{"72": true}`;
  the worktree had no changes.
  `out/receipts.json`: both reruns equal the retained `measure/` receipts less
  `cpu_seconds` and the label.

## Independence Facts

For `verifiers.yaml`, for the three registered programs:

| Field | `s4n72_geom.py` with `s4n72_verify.py` | `s4n72_margin.py` (with `s4n72_geom.py`) | `s4n72_novelty.py` |
| --- | --- | --- | --- |
| `read` | `mathematics`, `certificate-format`, `producer-output` | `mathematics`, `certificate-format`, `specification`, `producer-output` | `mathematics`, `producer-output` |
| `clean_room` | `true` | `true` | `true` |
| `shares` | `[]` | `[]` | `[]` |
| `written_by` | AI, Claude (Anthropic), a tbd-strong-max sub-agent at maximum reasoning, the separately prompted source-only stage 4 review lane of `think-vaoh` | the same | the same |
| `overlaps_producer` | `extent: system-family`, `separate_prompt: true`, `separate_code: true` | the same | the same |

- **What “read” covers.** The authors read the certificate formats in the files
  themselves (the certificate’s comment line states its reading), and the producing
  run’s receipt, report, selection record, view and KKT point, as data and for
  comparison. For the margin, the specification is the module docstring of
  `packing/devtools/contraction_margin.py`, read with the module’s import lines and not
  its implementation. The novelty scan reads the repository’s records at both revisions
  as data, through git.
- **Code seen, disclosed.** A traceback printed four lines of
  `packing/devtools/check_rational_witness_independent.py` (46, 231, 300 and 313), its
  refusal of a centre-basis input, after the verifier had written its receipts and
  before any change to it; the docstring of `packing/devtools/regularized_drawings.py`,
  lines 66–92; and the pull request’s diff of `register_candidates.py`,
  `select_houses.py` and `upper_bound_reports.py`, which declares the batch, stages the
  count and names a key.
  None is code that decides a packing.
  Evan Daniel’s `search/exact/verify_cert.py`, his solver and regularizer,
  `sqpack.verify`, `sqpack.witness`, `devtools.check_half_angle_area` and the bodies of
  `devtools.contraction_margin` and `devtools.measure_identity` were not opened.
- **Overlap.** The producing adoption run (`think-307l`) and the import lane
  (`lane-ac-1227`) were Claude agents, and Bailey’s issue says Claude did `T-532`’s
  search, so the authorship overlaps the producer’s in system family; the prompt and the
  files are this lane’s own.
- **Coverage.** Full: all 72 squares’ walls and all 2,556 unordered pairs of the one
  retained certificate, and for the margin all 2,556 pairs of `T-532`’s.

## Digests

SHA-256 of the programs that produced the receipts in `../out/`, the two shell runners
under the names they ran by and kept as text under `../frozen/`, then of the files
written after the review:

| Program | SHA-256 |
| --- | --- |
| `s4n72_geom.py` | `f30752b91f6405991e557685a5f21168239f4ae265cd493882b8a1842845e83c` |
| `s4n72_verify.py` | `b150ab01b8403dbed183ea3a06b15fa30bfc0151a16f3ccfd15a72ae888f5df7` |
| `s4n72_margin.py` | `390162cb7ef251fb15f1540488aee2fde3907b3b20bd1e430edd1d411b98991c` |
| `s4n72_identity.py` | `264ab4fdfa4deb7e3f96714f3aeb1badb5f2ee6458af23169bacea57e4bd59e4` |
| `s4n72_kkt.py` | `b5c1a70a57f4742b38780e1072e6053dfef417ebd6d9b4dfe750e4fdef38ae56` |
| `s4n72_novelty.py` | `0a94dce82c6b3040d43ecd7c4f02d1c6f649350d212641a2507d300f2d2c0820` |
| `s4n72_corners.py` | `e6f9d96336770d2ed4493870e39e9a88c0650abea7dcf6cd4e24a4ac4f2871fa` |
| `s4n72_runmod.py` | `3ed4e11d7241fa87bdc5c542d6f93d44975432e92939456dee4e00211159e6fd` |
| `s4n72_project.sh`, kept as `../frozen/s4n72_project.sh.txt` | `534b2b26bc8f5ea913e2a1b415799999b8a128170d1b20a6bc7e2de80a7d1a7d` |
| `s4n72_receipts.py` as it ran | `e57cd326cd51dc8c99c51478ef7b9bf3474b3c421ec4d8d039e5f4da87a55990` |
| `s4n72_run_all.sh`, kept as `../frozen/s4n72_run_all.sh.txt` | `aad304ab17b8aa703c9479a8222fb71f6c4cf528a052a95ec81b356f355ac43f` |
| `s4n72_project.py`, the port (after the review) | `b60e83d282767ed23e1d0459267ff8565d8b76e715105bf5cf65816fbfde31f5` |
| `s4n72_run_all.py`, the port (after the review) | `6e46024abb660a85e53c37ce1fcd1d0731c99c5ec41de6c4a59f68de68b94f80` |
| `s4n72_receipts.py` as kept, its docstring naming the port (after the review) | `ab9d1f4c929dd312963e058f529dc379f6b5f2b012a32ef295b0f427defc56cf` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
