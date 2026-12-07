# Stage 4 Review Packet: De Winter’s Eight Cut-and-Insert Lower Bounds (#1134)

Retained programs and receipts for the blind Stage 4 mathematical and computational review
of [issue #1134](https://github.com/jlevy/squares/issues/1134) at
`JoostdeWinter/square-packing@8f472738aecd880d0e93445145a970d343331477`
(review report:
[`review-2026-12-06-de-winter-1134-eight-lower.md`](../../../../docs/project/reviews/review-2026-12-06-de-winter-1134-eight-lower.md),
bead `think-qat9`).

## Host and Toolchain

- Host: Apple Silicon arm64 (10 cores), macOS.
- Compiler: Apple clang 21.0.0 (`-O3 -std=c++17`), signed `__int128_t`.
- Python: CPython 3.14.7 (`packing/.venv/bin/python3`), standard library only (`fractions`,
  `json`, `gzip`, `hashlib`, `math`, `resource`, `subprocess`).
- Temporary build and unpacked ZIP files were kept on `/Volumes/spud-ext3/tmp`
  (`TMPDIR=/Volumes/spud-ext3/tmp`); the three source ZIPs (`1,103,910` bytes total) are
  not committed here under `OR-18`.

## Programs

All programs import nothing from the producer’s archives or from this repository. All
Python scripts pass `ruff check` and `basedpyright` at zero findings.

| File | Role | SHA-256 |
| --- | --- | --- |
| `programs/audit_premises.py` | Custody, SHA-256, licence, `T-180` absence, exact-rational transfer/boundary/patch/cut geometry, angular covers, and fixed-point overflow audit across all 8 counts | `5344d2b72e9107d34aaab704bedb3a3c9860b47b76521545dddb77721e9b6627` |
| `programs/clean_decider.cpp` | Clean-room C++17 octagon box-decider using 4-corner affine Brunn–Minkowski (no Gram matrix, pre-multiply and in-loop overflow guards) | `65644e1582b7c5acf3e830242db2de93dab7f2779a428ceff6a989193e360f80` |
| `programs/clean_verify_and_controls.py` | Exact `Fraction` self-test, 40-interval clean-room vs `gram.cpp` + `Fraction` cross-check across all 8 counts (incl. both stages of 53 & 57), and 6 negative controls | `5bd19102a6cce826d6a10d39a4aa609b35616d0376be7c6213fc72e494420a48` |
| `programs/price_replay.py` | Stratified local CPU-second pricing across all layers of all 8 counts, 100% replay of `n = 132` base proof and 7 filed boundaries, and `7.953` counterexample check | `f7dd304d3c7e448865a5211a8267995fddc45419d1924e162133f65132f39b5d` |

## Receipts

| File | Contents | SHA-256 |
| --- | --- | --- |
| `out/premises-audit.json` | Complete custody, lineage, geometry, cover, and bit-width overflow receipt for all 8 counts | `96078753e6e7b774f4c6178bc4ce9e70368db55e1b0fbf69591ed797d1bee4d6` |
| `out/clean-verify-and-controls.json` | Self-test (144 checks), 40/40 clean-room interval decisions, 40/40 `Fraction` checks, and 6/6 negative controls | `770a043322bcd5e80613b4b928a2bb2da590cbcf34578c24e3847e92724e8e52` |
| `out/replay-pricing.json` | Stratified local CPU pricing for all 8 counts (`75.3` CPU-min uncalibrated) and `n = 132` base calibration | `39c619430d58a13cf98724bc895a263854e9b640b6e8f6e0bfcfb78a1f48fc5c` |
| `out/n93-calibrated-replay.json` | Full end-to-end replay receipt for `n = 93` (`PASS s(93) > 49468504101/5000000000`, 100.4 s wall, 203.2 CPU-s, `1.178×` calibration -> `1.48` CPU-h for all 8 counts) + `7.953` fine-bin diagnostic | `0c39fbf3a71f025cf20ea9d636a60ce14954e3da9c0e03b79614f8158e92f23d` |

## Reproduction Commands

With the pinned source checkout unpacked into `/Volumes/spud-ext3/tmp/r1134-src/{n58,cut,sm}`:

```bash
TMPDIR=/Volumes/spud-ext3/tmp packing/.venv/bin/python3 programs/audit_premises.py
TMPDIR=/Volumes/spud-ext3/tmp packing/.venv/bin/python3 programs/clean_verify_and_controls.py
TMPDIR=/Volumes/spud-ext3/tmp packing/.venv/bin/python3 programs/price_replay.py
TMPDIR=/Volumes/spud-ext3/tmp /usr/bin/time -p packing/.venv/bin/python3 -Bu \
  /Volumes/spud-ext3/tmp/r1134-src/sm/verify.py --counts 93 --workers 4
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
