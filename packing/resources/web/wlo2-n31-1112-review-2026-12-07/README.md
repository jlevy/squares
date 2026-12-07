# Review Packet: Issue #1112, $s(31) \ge 2989/500 = 5.978$ (Stage 4 Blind Review, 7 December 2026)

Programs and JSON receipts of blind Stage 4 review lane `r1112-1207` (bead `think-cmzb`)
for [`docs/project/reviews/review-2026-12-07-wlo2-1112-n31-lower.md`](../../../../docs/project/reviews/review-2026-12-07-wlo2-1112-n31-lower.md).
The subject is `wlo2`’s repository
[wlo2/s31-lower-bound-5978](https://github.com/wlo2/s31-lower-bound-5978) at commit
`e637aa6afdc1a645b2c850655fce5752f63303c4`.
Neither the source’s bulk verification receipts (`verify/receipts.tar.gz`, 927 KB;
`verify/directions.jsonl.gz`, 436 KB) nor the compiled `sqverify-fast` binary are
retained in this review packet (OR-18).

## Programs

All three scripts use only the Python 3.14 standard library, import nothing from the source
or from this repository, and pass both `ruff check` and
`basedpyright -p packing/pyproject.toml` at zero findings.
The first two (`r1112_premises.py` and `r1112_clean_coverage.py`) were written purely
from `packing/sqverify_fast/SOUNDNESS.md` and the Format M JSON schema before opening any
script in `wlo2/s31-lower-bound-5978/tools/` or `verify/`; `r1112_replay_and_audit.py`
was written afterwards to compare our 30-direction pinned `rustc 1.98.0` `sqverify-fast`
replay against the source’s archived receipts, price the full `C3` replay, audit
`verify/receipts.tar.gz`, and decompose the wall-capture effect.

| Program | What it checks |
| --- | --- |
| `r1112_premises.py` | Clean-room custody and SHA-256 verification of all 20 `SHA256SUMS` entries, single-member gzip check, byte-identity against retained T-232 (`mixed_n31_L59775`), strict duplicate-key-free JSON parse, exact rational total mass ($3099999/100000 < 31$), exact $D_4$ orbit expansion (536 orbits -> 4,244 rectangles), exact $\lambda = 11956/11955$ dilation identity, all five Lemma N0 declared-net premises and Lemma D domain checks, `mutant_99_100.json.gz` check, and structural audit of all 5,925 rows in `verify/directions.jsonl.gz` |
| `r1112_clean_coverage.py` | Clean-room full certification of direction $r = 0$ over $[L/2, L - 1/2]^2$ (`3,446 × 3,446` grid, 5,136,534 active breakpoints swept in outward-rounded binary64 interval arithmetic + exact rational verification of the global argmin and low-capture vertices); exact rational Sutherland-Hodgman polygon-clipping evaluation at the centre and four corners of the 10 tightest reported `least_bound_box` regions plus 120 wall and random poses across 12 boundary and random directions; negative controls K1 (`99/100` mass), K2 (`9986/10000` near-threshold mass), and K4 (broken Lemma N0 core $B = 99994/100000$) |
| `r1112_replay_and_audit.py` | Bit-for-bit comparison of our 30-direction pinned `rustc 1.98.0` `sqverify-fast` replay and controls against `verify/directions.jsonl.gz` and `controls/mutant_99_100.jsonl.gz`; single-thread `user+sys` CPU pricing of the full 5,925-direction `C3` replay and whole-net control; completeness and AppleDouble audit of `verify/receipts.tar.gz`; exact wall-capture decomposition separating net-step tightening ($1/8600 \to 1/14300$) from core enlargement ($B_{\text{old}}\lambda \to 99993/100000$); and byte-for-byte regeneration check of `tools/dilate2.py` |

## How to Run

Let `SRC` be a checkout of `wlo2/s31-lower-bound-5978` at
`e637aa6afdc1a645b2c850655fce5752f63303c4`, `T232` be this repository’s retained
`packing/resources/web/wand125-fine-net-n31-2026-10-11/release/certificates/mixed_n31_L59775/candidate.json.gz`,
`SQOUT` be the directory containing the `sqverify-fast` sample and calibration outputs,
`PY` be `packing/.venv/bin/python3`, and `P` be this packet’s `programs/` directory:

```bash
$PY $P/r1112_premises.py $SRC out/premises_receipt.json --ref-t232 $T232
$PY $P/r1112_clean_coverage.py $SRC out/clean_coverage_receipt.json
$PY $P/r1112_replay_and_audit.py $SRC $SQOUT out/replay_and_audit_receipt.json
```

These programs are review-packet checks retained under `epistemics.md` (“Every Run’s Code
Is Kept”) and are not yet registered in `verifiers.yaml`; the clean-room `r = 0` check
decides direction 0 only, and the 30-direction `sqverify-fast` run is a calibrated sample
rather than a full `C3` replay.

## Receipts

| File in `out/` | Result | Wall time (s) |
| --- | --- | ---: |
| `premises_receipt.json` | `PREMISES_OK`: 20/20 `SHA256SUMS`, byte-equal to retained T-232, 536 orbits -> 4,244 rectangles, mass `3099999/100000`, exact $\lambda = 11956/11955$, all Lemma N0 (a)–(e) pass, 5,925/5,925 directions verified in `directions.jsonl.gz` (`2,235,226,568` nodes) | 1.2 |
| `clean_coverage_receipt.json` | `r0=verified` (interval LB `1.001368396528679`, exact argmin `1.00136839653433`); 10/10 tightest boxes exact-checked (`1.002117`–`1.033494`); 12/12 sampled dirs (`120` poses) all `>= 1.0015`; K1 (`99/100`), K2 (`9986/10000`), and K4 ($B = 99994/100000$) refused | 129.0 |
| `replay_and_audit_receipt.json` | 30/30 `sqverify-fast` directions (`rustc 1.98.0`, `d97758bb…`) match source bit for bit (`0` diffs across `10,991,565` nodes); C1 & C2 refused; full `C3` replay + whole-net control priced at `10.55 CPU-h` central (`12.0 CPU-h` high); `receipts.tar.gz`: 0 missing JSONs, 5,927 AppleDouble `._*` entries; `dilate2.py` regenerates `candidate.json` byte for byte | 3.7 |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
