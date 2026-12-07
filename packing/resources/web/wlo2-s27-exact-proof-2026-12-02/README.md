# wlo2’s Exact Optimality Proof for $s(27) = 5 + \sqrt{2}/2$ (2026-12-02)

Source packet for [`T-367`](../../../frontier/RESULTS.md) (issue
[#1130](https://github.com/jlevy/squares/issues/1130), bead `think-faql`): `wlo2`’s
computer-assisted proof of $s(27) \ge 5 + \sqrt{2}/2$, which meets Frits Göbel’s 1979
diagonal-strip packing (`E-gobel-strip-upper`) to establish $s(27) = 5 + \sqrt{2}/2$.

## Source and Pin

- **Repository:** [wlo2/s27-exact-proof](https://github.com/wlo2/s27-exact-proof)
- **Pin:** `679c718d91e3c7b2df69f1d180cf96c46df082ab` (tag `claim-2026-12-03`, committed
  `2026-12-02T23:58:36Z` / `2026-12-03T01:58:36+02:00`, tree
  `e425a09c31689570fd0ba6600d5989636562c841`)
- **Upstream method and C++ engine/checker pin:**
  [MichaelLLi/packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares)
  at `62c2534d67872d16757482f12a92a4a87c42ed75` (MIT licence; `e1check.cpp`, `engine.cpp`,
  `sqlib.py`, `check.cpp` after `s27_opposite.patch`)
- **Licence:** Dual licence (`s27-exact-proof/LICENSE`): MIT (copyright 2026 wlo2) for
  code, Lean sources, certificates, and data; CC BY 4.0 (wlo2) for documents, receipts,
  and records. Upstream MIT notices are preserved in `THIRD_PARTY_NOTICES.md`.
- **Credit and AI assistance:** Credited to `wlo2` after Michael Lingzhi Li (for the
  unavoidable-mark proof-tree method, certificate format, `e1check`, and Lean checker
  framework), with Göbel’s 1979 packing supplying the matching upper bound.
  `s27-exact-proof/docs/AI_ASSISTANCE.md` states that Claude models (Anthropic, Claude
  Opus 5.5 and Sonnet 5.5 in Claude Code) carried out the research, code, proofs, and
  computations under `wlo2`’s direction, with no human review.

## Retained Files vs. Pinned-Only Bulk Data (`OR-18`)

Of the 173 tracked files outside `.gitignore` (116,054,209 bytes total), 160 compact
source, specification, Lean, script, patch, recipe, and receipt files (3,355,931 bytes)
are retained verbatim under `s27-exact-proof/`. Every file in the scope is recorded by
SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256)
and [`acquisition/sources.json`](acquisition/sources.json).

Per `OR-18`, the 13 bulk data files (≥ 1 MiB, totalling 112,698,278 bytes) are omitted
from Git and pinned below by exact byte size and SHA-256:

| Upstream path | Bytes | SHA-256 | Role |
| --- | ---: | --- | --- |
| `s27_shared_exclusions.zip` | 30,580,118 | `38a7931cd0596401efbffa7dd7357d3649e8afc4092965b0276aaf6102628890` | 48 stored exclusion certificates (77.7 MB uncompressed) |
| `s27_endpoint_class.cert.gz` | 12,278,864 | `d3a1805f2522f1846ccdbb747a92816b8410927e3640098ab9bd80d2fc454b99` | Stored attained projection certificate |
| `s27_class_7_11_13_19_20.cert.gz` | 9,001,463 | `ce27366d08b5f17507c51c8d115428ca1ae0259f0af19a00a20680e2f8c87a09` | Stored attained projection certificate |
| `s27_class_7_11_13_20_24.cert.gz` | 6,698,993 | `8873f30b77f5fcf45584f35d17a6edec9dbcd745677d09ac738e3f28681dd796` | Stored attained projection certificate |
| `s27_class_7_8_11_20_24.cert.gz` | 6,237,558 | `fd90dc09f8989c56d300e8785664e5e2301d246f30ca186d5ac6f2b02e661c5a` | Stored attained projection certificate |
| `s27_class_6_8_16_20_24.cert.gz` | 6,188,737 | `0e14e2e4bc68775b73db6f48fb1516730f684c9cd0a98db54910127e97b54d4e` | Stored attained projection certificate |
| `s27_class_6_8_11_20_24.cert.gz` | 6,147,896 | `7c2f749685f951faac75483e8c475dfcafa08e364c159d16d9bef0f6a737e950` | Stored attained projection certificate |
| `s27_opposite.cert.gz` | 9,630,169 | `124b3d1b1812c722429ad8682b3467b0d607e321d3867efcc110a922045b131b` | Exploratory projection certificate |
| `s27_endpoint_570.cert.gz` | 7,253,010 | `406c390ddd5a45a50602f9c54e7dac1dcccdffc894028651fdb8492d59540391` | Exploratory $L = 5.70$ certificate |
| `s27_quadrant.cert.gz` | 2,484,951 | `d12830595b80ab3eae5fe4d50539efa14110de89560285ca75ff0957cc50a566` | Exploratory quadrant certificate |
| `s27_classes.csv` | 7,181,208 | `ade9ac0e68472f49df1a7211d200f95bb87b5fd33d1ce462efa7ffd04d5fa817` | 50,449-row class table (regenerable from `data/boards.json` + `recipes_portable/`) |
| `s27_lean_replay.jsonl` | 4,885,683 | `fee7a11a2adfaab2007f27a7eaaea3ca448a131686369d80056df170acba31a2` | Per-certificate Lean `sqcheck` log (7,479 rows; summary receipt retained) |
| `s27_lean_headers.jsonl` | 4,129,628 | `b38c52b9c4f29e101e5b3aa5722ae15a2350ffbe9828cb695d2387214b6b1f62` | Per-certificate Lean `sqhead` log (7,479 rows; summary receipt retained) |

## Independent Replay and Controls (`receipts/`)

On 2026-12-07 UTC, this repository compiled `engine`, stock `e1check`, and patched
`check` (`s27_opposite.patch`) from pinned upstream
`MichaelLLi/packing-26-unit-squares@62c2534d67872d16757482f12a92a4a87c42ed75` on Apple
M1 Pro (macOS 26.5.2, Apple clang 21.0.0, GMP, CPython 3.14.7) and executed the complete
exact C++ verification suite in **6.1542 CPU-hours** total (`6.0252 CPU-hours` for
`s27_verify_all.py --jobs 3`):

- **Rack cover & recount:** `s27_cover_check.py` verified all 43 closed angle bins on
  $[0, 71339/12500]^2$ with $\rho = 9999/20000$ and 32 marks; `data/recount.py` verified
  all 201,376 labelled sets and 50,449 canonical classes (`0` uncovered).
- **Exclusions (7,479 / 7,479 PASS):** 48 stored certificates from
  `s27_shared_exclusions.zip` plus 7,431 regenerated from `recipes_portable/` accepted by
  stock `e1check` with zero SHA-256 mismatches (50,357 canonical classes excluded).
- **Projections (92 / 92 PASS):** 86 regenerated projection trees plus 6 stored attained
  certificates accepted by patched `check` and `s27_opposite.py` corner test with zero
  SHA-256 mismatches (`8` infeasible, `78` lower-bound $H$ through the corner test, `6`
  attained; `201376 of 201376` covered). Excluding the elapsed-time line,
  [`receipts/s27_verify_all.receipt`](receipts/s27_verify_all.receipt) is byte-identical
  to the producer’s 727-line `s27_portable.receipt` (`RESULT: ALL CLASSES COVERED`).
- **Additional checks:** `s27_endpoints.py` exact $\mathbb{Q}(\sqrt{2})$ slide families
  and the three exploratory certificates (`s27_endpoint_570.cert.gz`,
  `s27_opposite.cert.gz`, `s27_quadrant.cert.gz`) all passed.
- **Positive controls:** `s27_positive_control.py --fuzz 200` traced 7,680 placements
  across all 6 attained classes with 0 contradictions against the 50,357 excluded classes,
  6/6 trees complete with 0 violations, and 12/12 fuzz runs (200 cuts each) yielding 0
  invalid reasons held (`receipts/positive_control.log`).
- **Negative controls:** 25/25 certificate mutations refused (`12/12` on stock `e1check`,
  `13/13` on patched `check`; `receipts/negative_control.log`).
- **Lean replay (held):** The compiled-Lean `sqcheck`/`sqhead`/`sqproj` replay (~161.2
  CPU-hours) was explicitly held above the 40 CPU-hour cap; the independent exact C++
  replay plus the blind stage 4 review
  ([`review-2026-12-06-wlo2-1130-n27.md`](../../../../docs/project/reviews/review-2026-12-06-wlo2-1130-n27.md),
  review packet
  [`wlo2-n27-1130-review-2026-12-06`](../wlo2-n27-1130-review-2026-12-06/README.md))
  already establish `V3/C3`.

See [`receipts/replay-summary.json`](receipts/replay-summary.json) for full timings,
binary SHA-256 digests, and per-stage verdicts.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
