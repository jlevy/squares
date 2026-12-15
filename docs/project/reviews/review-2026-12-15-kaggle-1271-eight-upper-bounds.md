# Eight Public Kaggle Upper Bounds at 328, 335, 374, 379, 423, 737, 908, and 971 (#1271): Stage 4 Mathematical Review and Stage 5 `n > 324` Import-Path Audit

**Date:** 2026-12-15 UTC. **Subject:** issue
[#1271](https://github.com/jlevy/squares/issues/1271) (“Pointer: Public Kaggle layouts
beat the current bounds for 328, 335, 374, 379, 423, 737, 908 and 971”, filed
2026-12-15T22:04:55Z by Joost de Winter, `@JoostdeWinter`), attaching
[`eight-refinements.zip`](https://github.com/user-attachments/files/36405298/eight-refinements.zip)
(`755,446` bytes, SHA-256
`6e5ebf1394c342d3b0c778e20e92619374afe2474c9adeccc4983e1d57fef245`):

- eight exact rational-corner `Witness/v2` packings (`n = 328, 335, 374, 379, 423, 737,
  908, 971`), refining public Kaggle layouts from Alex Chilton’s starter kit v193
  (`328, 335, 374, 379, 423, 908`) and Evgen Dvorkin’s Packing Atlas v55 (`737, 971`),
  with Joost de Winter asking for no credit for the light refinements and crediting the
  original public Kaggle authors;
- a standalone standard-library verifier (`check.py`) and `README.md`;
- no optimality or priority claim.

| Archive member | Bytes | SHA-256 |
| --- | ---: | --- |
| `eight-refinements.zip` *(outer archive)* | 755,446 | `6e5ebf1394c342d3b0c778e20e92619374afe2474c9adeccc4983e1d57fef245` |
| `eight-refinements/README.md` | 764 | `4052a6b1cf4d91e7f860cc73aab34446c94c5b645dcd12b2d6c1a16a80c91f85` |
| `eight-refinements/check.py` | 1,694 | `f578a377ec051018769d77406e7a8b902cec1a1a5c9d64261134e174b2097f2e` |
| `eight-refinements/witnesses/n-0328.yaml` | 519,064 | `31e50dbf74ffb90ce602dd7552cff4938021585285750c9d1f83e33d5c069604` |
| `eight-refinements/witnesses/n-0335.yaml` | 618,886 | `2a4990696d9efba1f7350d1970d92b018c2c75be229f51e6e7453cd028afcd6f` |
| `eight-refinements/witnesses/n-0374.yaml` | 262,225 | `e9e4a78284eb66419020e15176a7600ccd2ca4fc9db945a56e39a8e03cc66049` |
| `eight-refinements/witnesses/n-0379.yaml` | 722,368 | `7f22ceaf7c93129d70667485aecba4a125a987d728c1a8f1b69d1deba5f49802` |
| `eight-refinements/witnesses/n-0423.yaml` | 763,236 | `a264b7487b8ae0511ab2300fed17827c0ac1e147afc463411101ab1c2d32ca77` |
| `eight-refinements/witnesses/n-0737.yaml` | 476,508 | `4efe4a47202b8fdde80db94b6832d7489ea6bb574b00119614bbe5f91cf2c1a6` |
| `eight-refinements/witnesses/n-0908.yaml` | 1,983,448 | `c0aa2934b0b00ee784956d1b0e0a3daf5d19baa3f1574890c056e48ef2cca010` |
| `eight-refinements/witnesses/n-0971.yaml` | 823,657 | `d0fcb4163a3e2a3a6270e7ba24e96dcd22adecd4cb5f4bba80f8424744fc32dc` |

**Reviewed at:** `main` at `e0bd829798`, and the standing published object-storage
witness partition `corpus/n-325-1024/witnesses/v1` (`tree_sha256`
`c1f5c787a1d4ab64ade33b9a717a76724fee88db80179658c8dec0a33d9e596a`, pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)).

**Reviewer:** Gemini (Antigravity Stage 4 review lane).
The issue states that GPT-6.3 Astra did the work; this reviewer belongs to a distinct AI
system family (finding F6). All first-party clean-room programs and compact verification
receipts live in
[`packing/resources/web/de-winter-1271-review-2026-12-15/`](../../../packing/resources/web/de-winter-1271-review-2026-12-15/README.md);
under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob),
neither `eight-refinements.zip` nor the bulk `Witness/v2` files are committed to Git.
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all eight upper bounds are accepted.** Every witness in
`eight-refinements.zip` passes schema validation and exact rational verification on
three routes — the repository’s exhaustive GMP verifier (`sqpack.witness.exact_verify`),
an independent standard-library clean-room verifier (`verify_cleanroom_1271.py`) running
two distinct exact pairwise deciders with zero disagreements, and the submission’s own
`check.py` run offline — and sixteen dual-route tamper controls are all strictly
refused. All eight strictly improve the standing `corpus/n-325-1024/witnesses/v1` exact
bounds, pass Option D (`within_margin: false`), preserve neighbour monotonicity, and
satisfy all known lower bounds.
There are zero blocking, major, or minor findings, and six notes (F1–F6).

| $n$ | Standing GCS `v1` 14-place ceiling (author) | Issue `#1271` 12-place ceiling | Issue `#1271` 14-place ceiling | Exact improvement $S_{\text{old}} - S_{\text{new}}$ | Option D (`within_margin`) | Least wall clearance | Least pair gap (0-based pair) | Verdict |
| ---: | --- | ---: | ---: | ---: | --- | ---: | --- | --- |
| 328 | `18.59953546712727` (GeiserX) | `18.599535464706` | `18.59953546470506` | $2.422215 \times 10^{-9}$ | `false` (`2.74×`) | $1.500 \times 10^{-64}$ | $7.569 \times 10^{-65}$ `(6, 16)` | accept |
| 335 | `18.79481592098850` (GeiserX) | `18.794815920090` | `18.79481592008915` | $8.993454 \times 10^{-10}$ | `false` (`1.01×`) | $1.500 \times 10^{-64}$ | $8.422 \times 10^{-65}$ `(41, 56)` | accept |
| 374 | `19.82614719128522` (GeiserX) | `19.825475474573` | `19.82547547457202` | $6.717167 \times 10^{-4}$ | `false` (`710,684×`) | $0$ | $8.749 \times 10^{-18}$ `(138, 147)` | accept |
| 379 | `19.92931228264530` (GeiserX) | `19.929312281196` | `19.92931228119518` | $1.450115 \times 10^{-9}$ | `false` (`1.53×`) | $1.500 \times 10^{-64}$ | $7.933 \times 10^{-65}$ `(143, 161)` | accept |
| 423 | `20.99372847684688` (GeiserX) | `20.993713390956` | `20.99371339095584` | $1.508589 \times 10^{-5}$ | `false` (`15,030×`) | $1.416 \times 10^{-64}$ | $7.381 \times 10^{-65}$ `(95, 104)` | accept |
| 737 | `27.63882857245887` (GeiserX) | `27.638828568400` | `27.63882856839941` | $4.059462 \times 10^{-9}$ | `false` (`3.00×`) | $0$ | $9.937 \times 10^{-18}$ `(3, 4)` | accept |
| 908 | `30.60588450854285` (areebbb) | `30.605884508462` | `30.60588450846135` | $8.149755 \times 10^{-11}$ | `false` (`10.77×`) | $1.400 \times 10^{-64}$ | $7.000 \times 10^{-65}$ `(228, 229)` | accept |
| 971 | `31.63678931493286` (areebbb) | `31.636789314450` | `31.63678931444965` | $4.832098 \times 10^{-10}$ | `false` (`75.52×`) | $0$ | $8.826 \times 10^{-18}$ `(100, 173)` | accept |

Exact rational sides (all eight are terminating decimals):

- `n = 328`: `1859953546470505237112635990209810689341230228844856132467295043969/10^64`
  (64 decimal places)
- `n = 335`: `1879481592008914554483917471254110197270301113905923974558501890933/10^64`
  (64 decimal places)
- `n = 374`: `198254754745720116111573/10^22` (22 decimal places)
- `n = 379`: `1992931228119517882397536812350712095316304337132229490360917892221/10^64`
  (64 decimal places)
- `n = 423`: `209937133909558389177669414008635906466634225400768215807511166729/10^63`
  (63 decimal places)
- `n = 737`: `67477608809568862859/2441406250000000000`
  (`= 276388285683994062270464/10^22`, 22 decimal places)
- `n = 908`:
  `1530294225423067272534771881826749394178231864549798813575869577047/(5 * 10^63)` (64
  decimal places)
- `n = 971`: `316367893144496448679483/10^22` (22 decimal places)

## Claims by Status

*Decided* means proved in exact rational arithmetic by Route 1 (`sqpack`) and Route 2
(this lane’s clean-room verifier).
*Measured* means computed by maintained repository tools for credit or padding.
*Replayed only* means the submission’s own script ran offline and reproduced its stated
output. *Read only* means read in the issue or metadata without independent external
replay.

| Claim of issue `#1271` | Status | Result |
| --- | --- | --- |
| `eight-refinements.zip` matches stated SHA-256 `6e5ebf13…fef245` | decided | true (exact byte-for-byte match, `755,446` bytes) |
| All 8 `Witness/v2` files conform to `witness.schema.yaml` and prove $s(n) \le S$ | decided | true (8/8 valid on Route 1 exhaustive GMP and Route 2 Method A + Method B, 0 disagreements) |
| Stated 12-place “Light refinement” bounds are exact ceilings of $S$ | decided | true (8/8 exact match with `ceil_12(S)`) |
| All 8 beat standing `corpus/n-325-1024/witnesses/v1` exact sides and `evand_ref` | decided | true (8/8 strictly tighter than both) |
| All 8 beat standing witnesses shrunk to first contact (Option D) | measured | confirmed by `devtools.contraction_margin --no-routes` (`within_margin: false` on 8/8; F5) |
| Geometric relation to standing `witnesses/v1` packings | measured | confirmed by `devtools.measure_identity` (`374, 423` new arrangements; `737` major relocation; `335, 379` tight local refinements; F4) |
| `check.py` passes on all 8 files using standard library only | replayed only | reproduced offline (`env -i python3 -I -B check.py`, 8/8 `PASS`) |
| Unrefined “Public layout” Kaggle sides (`v193` / `v55`) | read only | external Kaggle datasets not downloaded in this offline Stage 4 lane (F1, F4) |
| AI assistance (`GPT-6.3 Astra did the work`) | read / checked | noted; independent review run on Gemini (F6) |

## Exact Verification Across Three Routes and Dual-Route Controls

### Route 1 — Repository Exact GMP Verifier (`sqpack.witness`)

Every file was loaded with `sqpack.witness.load_witness` against
`packing/witnesses/witness.schema.yaml` and verified exhaustively over all
$\binom{n}{2}$ pairs using `sqpack.witness.exact_verify(..., rational_backend="gmp")`
(no spatial bucketing, no tolerances).
All eight files passed with zero failures and zero touching pairs
(`out/route1-sqpack.json`):

| $n$ | Exhaustive pairs tested | Touching pairs | Strict pairs | Container contacts | Wall time (s) | Verdict |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 328 | 53,628 | 0 | 53,628 | 0 | 7.24 | valid |
| 335 | 55,945 | 0 | 55,945 | 0 | 9.83 | valid |
| 374 | 69,751 | 0 | 69,751 | 6 | 5.71 | valid |
| 379 | 71,631 | 0 | 71,631 | 0 | 11.51 | valid |
| 423 | 89,253 | 0 | 89,253 | 0 | 15.08 | valid |
| 737 | 271,216 | 0 | 271,216 | 6 | 18.76 | valid |
| 908 | 411,778 | 0 | 411,778 | 0 | 52.71 | valid |
| 971 | 470,935 | 0 | 470,935 | 6 | 32.63 | valid |

### Route 2 — Independent Clean-Room Exact Verifier (`verify_cleanroom_1271.py`)

`packing/resources/web/de-winter-1271-review-2026-12-15/programs/verify_cleanroom_1271.py`
shares zero code with `sqpack`, `devtools`, or `check.py`, and imports only the Python
3.14 standard library (`fractions.Fraction`). It verifies strict Witness/v2 structure,
all four unit edge lengths ($e_k \cdot e_k = 1$), all four right angles
($e_k \cdot e_{k+1} = 0$), parallelogram closure, non-degenerate orientation, and exact
containment in $[0, S]^2$. It sweeps exact axis-aligned bounding boxes (every skipped
pair is strictly separated along $x$ or $y$, itself an exact separating axis) and
decides every AABB-overlapping pair with two independent exact predicates:

- **Method A:** exact 4-axis SAT along the four verified unit edge normals.
- **Method B:** exact Sutherland–Hodgman convex polygon clipping over $\mathbb{Q}$ and
  exact shoelace area ($2\operatorname{Area}(A \cap B) = 0$ iff interiors are disjoint).

Before verifying the submission, seven synthetic self-tests (`S1`–`S7`: touching grid,
Pythagorean rotated touch, $10^{-30}$ axis overlap, $10^{-30}$ rotated overlap,
$10^{-30}$ container overflow, $10^{-30}$ non-unit edge, non-orthogonal skew) all
passed. On all eight witnesses (`out/route2-cleanroom.json`, 17 s total wall time):

- 8/8 `VALID`, with 190 (`n = 328`) to 721 (`n = 737`) AABB-overlapping candidate pairs
  decided by both Method A and Method B;
- `0` Method A/B disagreements, `0` overlapping pairs, and `0` touching pairs;
- exact rational equality with Route 1 on `side`, `minimum_containment_clearance`, and
  `minimum_best_pair_gap` for every one of the eight counts.

### Route 3 — Offline Source Replay (`check.py`)

Running `env -i packing/.venv/bin/python3 -I -B eight-refinements/check.py` printed
`PASS` on all eight counts (`out/route3-author-check.log`), testing 1,169 (`n = 328`) to
3,460 (`n = 971`) close pairs within $L_\infty$ centre distance $3/2$.

### Dual-Route Negative / Tamper Controls (16/16 Refused)

On four representative counts spanning both Kaggle seeds, both gap regimes ($10^{-65}$
and $10^{-18}$), and the size endpoints (`n = 328, 374, 737, 971`), four exact tamper
controls were evaluated by **both** Route 1 (`sqpack` exhaustive GMP) and Route 2
(`verify_cleanroom_1271.py`, Method A + Method B; `out/controls.json`):

1. **`C1_tightest_pair_overlap`:** translate one square of the exact tightest pair
   `(i, j)` toward the other along its separating unit normal by
   $\text{min\_gap} + 10^{-60}$, creating a $10^{-60}$ interior overlap while keeping
   unit-square shape and box containment intact.
2. **`C2_shrink_box_past_wall`:** set `side` to
   $\max_{i,k} \max(x_{i,k}, y_{i,k}) - 10^{-60}$, creating a $10^{-60}$ wall violation.
3. **`C3_deform_square_corner`:** perturb corner 1 of square 0 by $\pm 10^{-60}$ in $x$,
   breaking unit edge length and right angles.
4. **`C4_duplicate_square`:** overwrite square $n - 1$ with square 0’s corners.

All **16/16** tampered witnesses were strictly refused by both Route 1 and Route 2, with
`0` Method A/B disagreements (`out/controls.json`).

## Identity, Option D, Monotonicity, and Lower-Bound Consistency

All eight witnesses were downloaded alongside the corresponding standing witnesses from
`https://storage.googleapis.com/squaremath-org/squaremath/corpus/n-325-1024/witnesses/v1/`
(verified against the pinned `_receipt.json` SHA-256 digests) and measured with
`devtools.measure_identity` and `devtools.contraction_margin --no-routes`
(`out/identity-n*.json`, `out/contraction-n*.json`, `out/summary-comparison.json`):

| $n$ | Standing `evand_credit` (`who`) | Standing contraction margin | Gain / margin | `within_margin` | Nearest 1-to-1 | Max move | Moved $> 0.1$ | Shared tilts ($< 10^{-4\circ}$) | Turned $> 1^\circ$ |
| ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: | ---: |
| 328 | `prvsiyan` | $8.835 \times 10^{-10}$ | `2.74×` | `false` | `true` | `0.170` | 16 | 63 | 2 |
| 335 | `prvsiyan` | $8.934 \times 10^{-10}$ | `1.01×` | `false` | `true` | `0.017` | 0 | 102 | 0 |
| 374 | `prvsiyan` | $9.452 \times 10^{-10}$ | `710,684×` | `false` | `true` | `0.246` | 4 | 0 | 9 |
| 379 | `malyshevdanil` | $9.503 \times 10^{-10}$ | `1.53×` | `false` | `true` | `0.004` | 0 | 127 | 0 |
| 423 | `malyshevdanil` | $1.004 \times 10^{-9}$ | `15,030×` | `false` | `true` | `0.184` | 3 | 0 | 1 |
| 737 | `alexchilton` | $1.352 \times 10^{-9}$ | `3.00×` | `false` | `false` | `0.805` | 147 | 95 | 113 |
| 908 | `areebbb` | $7.568 \times 10^{-12}$ | `10.77×` | `false` | `false` | `0.532` | 16 | 194 | 2 |
| 971 | `areebbb` | $6.399 \times 10^{-12}$ | `75.52×` | `false` | `true` | `0.488` | 44 | 224 | 0 |

Additional consistency checks (`out/summary-comparison.json`):

- **Beats `evand_ref`:** all 8 exact sides also lie strictly below the unpadded
  floating-point reference side `evand_ref` stored in
  `corpus/n-325-1024/witnesses/v1/manifest.json`.
- **Neighbour monotonicity:** every count satisfies
  $s_{\text{v1}}(n - 1) \le S_{\text{new}}(n) \le s_{\text{v1}}(n + 1)$ against its
  neighbours in `witnesses/v1`, so adopting these eight bounds triggers zero cascading
  1-square deletions.
- **Lower-bound consistency:** all 8 exact sides lie strictly above both
  `verified_lower_bound` and `reported_lower_bound` from
  `devtools.assemble_n1024_lower_bounds`.

## Findings

Six notes (`F1`–`F6`); zero blocking, major, or minor findings.

- **F1 (note — minor dataset version mismatch in witness metadata):** The issue text and
  `README.md` attribute `n = 737` and `n = 971` to Evgen Dvorkin’s Packing Atlas `v55`
  (`.../versions/55`), while `certificate.seed` inside `n-0737.yaml` and `n-0971.yaml`
  names `evgendvorkin, submission_V54.csv` and `source.url` omits `/versions/55`. This
  affects no geometric claim.
- **F2 (note — unbundled metadata pointers):** All eight witness files carry
  `source.path: "witnesses/n-NNNN.txt"` and `certificate.notes` mentioning `SOURCES.md`,
  neither of which is included in `eight-refinements.zip`. The ZIP is self-contained for
  verification without them.
- **F3 (note — rounding in the issue’s “SquareMath now” column):** All eight 12-place
  ceilings in the issue’s “Light refinement” column match exact $\lceil S \rceil_{12}$
  digit for digit. In the “SquareMath now” column, five of eight entries (`328, 335, 374,
  379, 423`) are rounded to nearest at 12 decimal places rather than rounded up to a
  ceiling (for example, `92997677335636337/5000000000000000 = 18.5995354671272674`
  appears as `18.599535467127` rather than ceiling `18.599535467128`), and
  `devtools.render_n1024_cases` displays 14-place ceilings on `squaremath.org`.
- **F4 (note — Kaggle originator vs aggregator attribution):** Two counts
  (`n = 374, 423`) are large-gain new arrangements ($6.72 \times 10^{-4}$ and
  $1.51 \times 10^{-5}$, zero shared tilts within $10^{-4\circ}$), and `n = 737`
  reflects substantial subcluster relocation (`147` squares moved $> 0.1$, `113` turned
  $> 1^\circ$). By contrast, `n = 335` (`max_move = 0.017`, `102` shared tilts) and
  `n = 379` (`max_move = 0.0038`, `127` shared tilts) closely match the standing
  `prvsiyan` and `malyshevdanil` arrangements already recorded in `evand_credit` inside
  `witnesses/v1/manifest.json`. Because Alex Chilton’s starter kit (`v193`) and Evgen
  Dvorkin’s Packing Atlas (`v55`) are public Kaggle aggregator datasets and Joost de
  Winter explicitly waives finder credit for the light refinements, Stage 5 attribution
  should credit the public Kaggle source (preserving originator lineage where
  `evand_credit` identifies the earlier notebook, and recording `#1271` as exact
  rational verification provenance).
- **F5 (note — narrow Option D clearance at `n = 335`):** All eight counts satisfy
  Option D (`within_margin: false`) against the standing GCS `v1` witnesses.
  At `n = 335`, the standing witness’s uniform-contraction margin is
  $8.933532 \times 10^{-10}$ and `#1271`’s gain is $8.993454 \times 10^{-10}$
  (`1.0067×`, beating the contracted floor by $5.99 \times 10^{-12}$); the remaining
  seven counts clear by `1.53×` to `710,684×`.
- **F6 (note — AI provenance and model-family independence):** The issue discloses that
  GPT-6.3 Astra produced the refinements and verification package.
  This Stage 4 review ran on Gemini, a distinct AI system family, using an independently
  authored standard-library verifier.

## Stage 5 Import-Path Audit for `n = 325..1024` Upper Bounds

This section audits the repository’s exact adoption mechanism for $n = 325\ldots 1024$
upper bounds so coordinated Stage 5 adoption of `#1269`, `#1270`, and `#1271` has an
unambiguous runbook.

### 1. Can `n = 325..1024` bounds be adopted purely in Git?

**No — full corpus and website adoption requires publishing new immutable, receipted
partitions to Google Cloud Storage (`gs://squaremath-org/squaremath/`) and then updating
the Git-pinned digests in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml).**

Specifically, the repository enforces a strict boundary at $n = 324$:

- **Git-tracked `n = 1..324` corpus:** `packing/frontier/n-*.md` (cases 1–324),
  `packing/witnesses/known-best/`, and `packing/frontier/results.yaml` (`0` entries with
  `scope.n_values > 324` or `n_max > 324`).
- **Pre-GCS beyond-horizon ledger:** `packing/frontier/source-coverage.yaml` holds
  `beyond_horizon_claims` (2,061 rows from October 2026, older than the December 2026
  GCS witness assembly; e.g., `n = 423` has no row there and the other seven rows carry
  older bounds). Updating `source-coverage.yaml` alone does **not** update
  `squaremath.org`’s `cases/325..1024.html`, `atlas.html`, `frontier.html`, or the
  `1..1024` poster.
- **Authoritative `n = 325..1024` surface (OR-18 object storage):** Under
  [object-storage.md](../guides/object-storage.md), bulk exact witnesses, regularized
  views, quantized `SQPB` binary pose shards, `SquarePackingCase/v2` records, and the
  `1..1024` poster live in immutable create-only GCS partitions
  (`--if-generation-match=0`). At GitHub Pages build time
  (`.github/workflows/pages.yml`), `devtools.hydrate_pages_data` fetches the four
  partitions pinned in `packing/storage/published-partitions.yaml` over anonymous HTTPS,
  checks every `_receipt.json` `tree_sha256` and per-file SHA-256, and hands them to
  `devtools.render_overview` (zero runtime dependency on GCS).

### 2. Active GCS Partition Chain and Observed Local Prerequisites

Updating even one witness in $n = 325\ldots 1024$ cascades through five immutable
partitions (four pinned in `published-partitions.yaml`, plus `frontier-records`):

| Layer | Current GCS partition | Current `tree_sha256` prefix | Next version | Producer command |
| --- | --- | --- | --- | --- |
| Exact witnesses + `manifest.json` | `corpus/n-325-1024/witnesses/v1` | `c1f5c787a1d4ab64` | `v2` | Pull `v1`, splice verified `n-NNNN.yaml` + update `manifest.json`, verify monotonicity & lower bounds |
| Strict regularized views + D4 flips | `corpus/n-325-1024/regularized/v3` | `7c6396e528bb3bfe` | `v4` | `devtools.regularize_n1024_batch --refine-from <v3> --refine-n <changed>` |
| Combined `1..1024` `SQPB` pose bundle | `corpus/pose-bundles/n-1-1024-v4` | `651a4d8cfa00cb11` | `v5` | `devtools.build_atlas_pose_bundle --witness-dir <v2> --regularized-dir <v4> --max-n 1024` |
| `SquarePackingCase/v2` Markdown records | `corpus/n-325-1024/frontier-records/v4` | `e29ad143a8f2c7f1` | `v5` | `devtools.render_n1024_cases --witness-manifest <v2>/manifest.json --regularization-manifest <v4>/regularization-manifest.json --validate` |
| `1..1024` vector PDF / SVG / PNG poster | `posters/n-1-1024/v12` | `95eb50ff6727388f` | `v13` | `devtools.render_poster_n1024 --bundle-dir <v5> --max-n 1024 --formats pdf,svg,png` |

Three practical findings from inspecting the tooling:

1. **GCS write credentials:** `.env` is not present in the local main checkout, so
   `python -m devtools.sync_storage status` currently resolves `auth_mode: ambient-adc`
   (`project: None`, `bucket: squaremath-org`). Anonymous HTTPS reads work (`ANON GET
   200`), whereas `sync_storage push` requires authenticated GCS write credentials (via
   root `.env` with `GCP_CREDENTIALS_BASE64` / `GOOGLE_APPLICATION_CREDENTIALS`, or an
   active `gcloud` ADC session).
2. **Hardcoded `v1` custody URI in `render_n1024_cases.py`:** Line 72 of
   [`packing/devtools/render_n1024_cases.py`](../../../packing/devtools/render_n1024_cases.py)
   hardcodes
   `GCS_WITNESS_CUSTODY_URI = "gs://squaremath-org/squaremath/corpus/n-325-1024/witnesses/v1"`.
   Before exporting `frontier-records/v5` and bumping `published-partitions.yaml`,
   update that constant (or parameterize it from `published-partitions.yaml`) so
   generated `n-0325.md`–`n-1024.md` custody links point to `witnesses/v2`.
3. **Batching recommendation for `#1269`, `#1270`, and `#1271`:** Because every GCS
   partition is immutable and updating witnesses cascades through all five layers above
   (`witnesses` $\to$ `regularized` $\to$ `pose-bundles` $\to$ `frontier-records` $\to$
   `posters`), batch all reviewed $n = 325\ldots 1024$ upper-bound improvements from
   `#1269`, `#1270`, and `#1271` into **one coordinated GCS release** (`witnesses/v2`
   through `posters/v13`) and **one Git PR** updating:
   - `packing/storage/published-partitions.yaml` (the four new partition names and exact
     `tree_sha256` digests);
   - `docs/project/guides/object-storage.md` (appending the five new rows to the GCS
     Change Log);
   - `packing/devtools/render_n1024_cases.py` (`GCS_WITNESS_CUSTODY_URI` updated to
     `v2`);
   - and any accompanying intake tracking updates
     (`packing/campaign/result-requests.yaml`, `packing/frontier/source-coverage.yaml` /
     `landings.yaml` if beyond-horizon rows are also tracked there).

## Custody and Licences

- Primary attachment: `eight-refinements.zip` (`755,446` bytes, SHA-256
  `6e5ebf1394c342d3b0c778e20e92619374afe2474c9adeccc4983e1d57fef245`), downloaded from
  GitHub issue `#1271` into an isolated scratch directory outside this repository.
- Upstream public Kaggle datasets cited by the issue:
  - Alex Chilton, *Squares in Squares Starter Kit* v193
    (`https://www.kaggle.com/datasets/alexchilton/squares-in-squares-starter-kit/versions/193`)
    for `328, 335, 374, 379, 423, 908`;
  - Evgen Dvorkin, *Squares in Squares Dataset v1 (Packing Atlas)* v55
    (`https://www.kaggle.com/datasets/evgendvorkin/squares-in-squares-dataset-v1/versions/55`)
    for `737, 971`.
- Neither the ZIP archive nor the eight bulk `Witness/v2` files are committed to Git
  (OR-18); all member SHA-256 digests and compact verification receipts are retained in
  [`packing/resources/web/de-winter-1271-review-2026-12-15/`](../../../packing/resources/web/de-winter-1271-review-2026-12-15/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
