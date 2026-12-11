# Stage 4 clean-room review packet for `#1055` pure-Python restricted sub-claims

This directory retains the independent clean-room Python 3.14 verifiers (stored as
`.py.txt`, matching the sibling `review-one-axis-*` packet convention) and JSON
verification receipts supporting the
[Stage 4 mathematical review](../../../../../docs/project/reviews/review-2026-12-07-de-winter-1055-restricted.md)
of the three unblocked pure-Python restricted sub-claims in GitHub issue
[#1055](https://github.com/jlevy/squares/issues/1055) (pinned archive
`attachments/n20-proof-499755.zip` at
`JoostdeWinter/square-packing@dad9c3fd3443bcb9f8950bc302445bdf1e3fbbcc`, SHA-256
`475d7ef50e21ce4a83cfb4c8415c9e9852d619beeade5c4c8745c2c963d6c867`).

All three verifiers use the Python 3.14 standard library only (`fractions`, `math`,
`json`, `gzip`, `hashlib`, `zipfile`), import no submitted Python module, and touch
zero files from unlicensed `Mira-Cult/math@78bec6aacebf304d942a9225e16c2f18165778ff`.

## Scope and verdict

- **`common-orientation` (all angles, closed board $S = 5$)—accepted (`V3/C3`,
  restricted):** zero-tilt grid packing and 16-cell pigeonhole bound, 41 polynomial
  Farkas duals covering 5,685 near-zero separation graphs ($0 < t \le 1/31$), 31
  contiguous middle intervals covering 1,647,030 twenty-cell choices via 7,360 excluded
  subsets ($1/31 \le t \le 3/20$), 27 closed-boundary fractional covers checked
  pixel-by-pixel across 55,724 pixels ($3/20 \le t \le 21/50$, max mass
  `198571571/10000000 < 20`), and 14/14 predeclared controls.
- **`n20-one-axis-equal-magnitude` ($0 \le \tan(\theta/2) \le 1/24$)—accepted (`V3/C3`,
  restricted):** closes the final open items from the
  [preparation packet](../README.md): 8 exact rational Bernstein prerequisites, 576
  re-verified polynomial certificates, full 3,671-case DPLL enumeration (273,584
  separation graphs matching all 16 pilot cases), explicit geometric rule extraction
  and rule-set inclusion covering all 273,584/273,584 graphs (0 uncovered; 532/576
  distinct verified certificates used), and 11/11 predeclared controls.
- **`small-equal-tilt` ($0 < \tan(\theta/2) \le 1/24$ sub-lemma of
  `n20-equal-absolute-tilt`)—accepted (`V3/C3`, sub-lemma only):** byte-parity match to
  the pinned archive, 6 exact prerequisites, 117 certificates, 992/992 one-diagonal
  chains excluded, 3,636 surviving sign assignments (240 uniform delegated to
  `common-orientation`; 3,396 mixed in 430 $D_4$ orbits), 26,611/26,611 mixed graphs
  covered (0 uncovered), and 11/11 predeclared controls.
- **Strictly blocked (untouched):** `n20-lower-99-over-20` (`think-6ul3`),
  `n20-lower-99951-over-20000` (`think-guls`), `side-five-screen`, `large-angle`
  (`[1/24, 23/25]`), full `n20-equal-absolute-tilt`, and `n20-angle-diversity` remain
  blocked on `Mira-Cult/math@78bec6aa` licensing. None of the verified restricted
  sub-claims modifies the unrestricted lower bound on
  [`packing/frontier/n-020.md`](../../../../frontier/n-020.md).

## Retained files

| File | Bytes | SHA-256 | Role |
| --- | ---: | --- | --- |
| [`verify_common_cleanroom.py.txt`](verify_common_cleanroom.py.txt) | 41,780 | `f93d27b8398c09b02a4733a5b9057ea13e546e17fbe9edb0f43057cd0318159f` | Clean-room verifier for `common-orientation` |
| [`cleanroom_common_receipt.json`](cleanroom_common_receipt.json) | 15,037 | `e7b911df94e1295b8c5a58c9763b9bf489a5204b5c8427cb7f5953fd5454dabf` | Clean-room receipt (14/14 controls, 42.30 s wall) |
| [`producer_common_replay.json`](producer_common_replay.json) | 374 | `4f8bb7ba7dd65a60f8a3f6b7f9c9bdb78144b883c850c99f04ae51a6aa1b9b30` | MIT producer `check_common.py` corroboration summary |
| [`verify_one_axis_full_cleanroom.py.txt`](verify_one_axis_full_cleanroom.py.txt) | 37,153 | `5fe61dabf596ffa09d56afbe93b1aa468420bf6f94cf3a60cba15826568a28e5` | Clean-room verifier for `n20-one-axis-equal-magnitude` |
| [`cleanroom_one_axis_full_receipt.json`](cleanroom_one_axis_full_receipt.json) | 5,926 | `779bad78298a41be1b594f75f5cd3bcc5bffb5645193e9074187b75a47222c44` | Clean-room receipt (11/11 controls, 19.34 s wall) |
| [`verify_small_equal_tilt_cleanroom.py.txt`](verify_small_equal_tilt_cleanroom.py.txt) | 45,662 | `f02f0896309a3563300819af46a12095115d3325ca51b38608b5ae816aeff482` | Clean-room verifier for `small-equal-tilt` |
| [`cleanroom_small_equal_tilt_receipt.json`](cleanroom_small_equal_tilt_receipt.json) | 4,660 | `79388c725bf03d95b3bd94ea70d342d2dd886a6c7b64b92f15635d41ced9e663` | Clean-room receipt (11/11 controls, 7.88 s wall) |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
