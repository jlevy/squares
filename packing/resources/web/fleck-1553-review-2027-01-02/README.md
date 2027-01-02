# Issue #1553, $s(266) \le 16.822244266446$ (Stage 4 Review, 2 January 2027)

Programs, receipts and digests of the stage 4 review
[`docs/project/reviews/review-2027-01-02-fleck-1553-s266-upper-bound.md`](../../../../docs/project/reviews/review-2027-01-02-fleck-1553-s266-upper-bound.md).

Subject: issue [#1553](https://github.com/jlevy/squares/issues/1553) by `ctfleck`
(credit name as the issue gives it: “C. Thomas Fleck and Instinct (Instinct is an AI
assistant)”), filed 2027-01-02T02:36:03Z. The certificate and the reporter’s checker are
in the issue body itself; there is no repository to pin.

## What Is Retained, and on What Basis

- **`source/issue-as-read.json`** is the GitHub REST response for the issue, read at
  2027-01-02T02:56Z (SHA-256
  `1d554035afcae908e4f1844a81d9685ba3d77699ffc2e5c837f0f30c3c79ed69`). It holds the
  body, and so the certificate and the checker, as posted.
- **The certificate and the checker are not kept as separate files.**
  `programs/r1553_extract.py` writes both from the issue JSON, byte for byte, and
  `out/custody.json` holds their digests.
- **The issue states no licence for the certificate.** Its only licence words are about
  another party’s data: “the register’s own hopper (goodpjw2008, CC BY 4.0)”. The issue
  is kept as this repository keeps every issue it reviews, and as
  [result-import.md, stage 2](../../../campaign/result-import.md#stage-2-retain)
  presumes for material its author submitted here.
  That presumption for authors other than the one the owner ruled on is an open owner
  question (#789), so nothing beyond the issue as read is retained, and the review lists
  the licence as a question.
- **No file of the Kaggle dataset is retained.** The dataset is CC BY 4.0; its files are
  recorded by digest under [The Register’s Files](#the-registers-files).

| Object | Bytes | Lines | SHA-256 |
| --- | ---: | ---: | --- |
| Issue body as UTF-8 | 15,041 | | `aa32c19f9053fdfb5a61bf490649c85441162f957dde818a3441e0a57abd13cb` |
| `cert266.txt`, the second fenced block | 12,325 | 266 | `53eccb1d65628c9838c453c814bb08b829665732230c8855bce3efa1d07293b1` |
| `check266.py`, the first fenced block | 688 | 12 | `7a48de607c288247b53d7e5d63088cc4a661ee1818b778102af895f9684b2104` |
| The certificate behind the header `266 16.822244266446`, as `devtools.measure_identity` and `devtools.contraction_margin` read it | 12,345 | 267 | `5ddb16c14fddd0a9040da5caae0f732240427ae98bf11830401de8f4939b053c` |

Every certificate line is three plain decimals separated by single spaces: `x` and `y`
to 15 places, `t` to 15 places or the bare `0` (142 lines). The body has no carriage
return and the 266 lines are distinct.

## Programs

All five were written by the review lane, and each states its method in its docstring.
They run under the project interpreter (CPython 3.14.7; `gmpy2` 2.3.1 for the repository
routes) with `-I`.

| Program | SHA-256 | What it does | What it read | Decides |
| --- | --- | --- | --- | --- |
| `programs/r1553_extract.py` | `15c98382fb340cf0f97fa04d65ef6cf322150edadb6e37856f0ebaebf76b33d9` | Writes the two fenced blocks from the issue JSON and holds the certificate to its form | The issue JSON | Custody and form only |
| `programs/r1553_main_routes.py` | `073e4e4751e51d6f25eb6ef3c6993ecf780296434ac7a98af3a984ec008f452b` | Gives the certificate to this repository’s reader and its two exact routes, in the claimed box as posted and in the least box | The certificate; `devtools.evand_exact_certificates`, `devtools.evand_arrangement_reports` | Validity and the exact side, by repository code alone |
| `programs/r1553_sat.py` | `2e08bc7bf7a055c2a8b2068a51c8b01f1da1c5734e5e838f02535be112e9d85a` | A separating-edge check on corners in `Fraction`, standard library only | The certificate | Validity and the exact side, independently |
| `programs/r1553_controls.py` | `bc4588ef73a9ccd8e9c63b298afa560415b35dc4a0f7281af8af23ffe1d08ebf` | Builds twelve altered inputs and runs the three checkers on each | The certificate and the reporter’s script | Nothing about the claim; it tests the checkers |
| `programs/r1553_other266.py` | `2b93e14b6900bd8aa2bb6ed949b268b71611448f06d36cbaee41a1e8adb7a696` | An interval look at the packing at 266 of issue #1552’s archive, with `mpmath.iv` at 80 digits | `data/packings/0266.json` of Don-Yin/squares-in-squares at `4dac0f86` | Nothing about this issue’s claim; for report order only |

`r1553_sat.py` was written after the issue’s description of the format was read and
before the reporter’s script was run.
The reporter’s twelve-line script had been seen in the issue body by then, so the
program is independent in method and code, not clean-room: it tests corners against
edges by cross products, where the reporter’s script compares projected half-widths.

## Receipts

| File | SHA-256 | Content |
| --- | --- | --- |
| `out/custody.json` | `3691787f3e98d21270d673965e07e08375b62f1b99c14520241da8abd04f64c1` | Times, digests and the form check |
| `out/routes-main.json` | `9d041739029cdf074430dff030e22c6ff0d0057a21b4c3dd8714d3a5e5ff8843` | Both repository routes in both boxes: 35,245 pairs each, side, least gap, wall clearance |
| `out/route3-own-sat.json` | `377f156a71bbe42f02a27ffb9c2757f33eb110631b01e9eee49277fced6a3e18` | The lane’s check: 866 pairs within reach, none overlapping, the same side and least gap |
| `out/reporter-script-stdout.txt` | `e95e8e100ffb420eaa0d0a81962c14d4942c98dbaec9d9ed8e0a48aded4993d6` | The reporter’s script’s one line and exit status |
| `out/controls.json` | `547767914915e74925a7eec3ba9422bdd10b4e3f4b5d363d04ae03653e7188ba` | Twelve altered inputs with each checker’s verdict and reason |
| `out/identity-vs-main.json` | `f4972b31a3d9a0889e47d44a63c21958312619f84f941ef64ee44138913bf506` | `devtools.measure_identity` against `packing/witnesses/known-best/n-266.yaml` |
| `out/identity-vs-register-v373.json` | `c581a9155eb07760f927b25768f761d05439318fc69ec3c82de31abe121d482a` | The same against the register’s 266 rows |
| `out/contraction-register-v373.json` | `5cbca8b224168ca68f91c63af80d561a1020933452b02e4062bf6963a8458e0d` | `devtools.contraction_margin` on the register’s 266 rows, against the issue’s certificate |
| `out/other-report-1552-n266.json` | `0f3c418264d5b8fc2e25503ca0930e9ab74a6bbb8315c8de5a55e54bc3795316` | The interval look at issue #1552’s 266: 829 pairs within reach, all disjoint, least gap at least 2.0866e-14, extent at most 16.82040087835046978 |

## The Register’s Files

Read from Kaggle’s public dataset API on 2027-01-02 at 03:04Z to 03:06Z, with no
credential: `goodpjw2008/squares-in-squares-union-register-packings`, version 373, last
updated 2027-01-01T23:35:43Z, “Attribution 4.0 International (CC BY 4.0)”.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `per_n.csv` | 424,212 | `c65eaad5be7b92aa86afa30858c87c8c4b8b8af1249c4301659ca1edb5011e3e` |
| `submission.csv` | 26,337,024 | `96308ceb82ced58b1e2da14d30d228202a6a2759fd19b100e5b8e55d0c54f0e6` |
| The header line and the 266 rows with `n` = 266 of `submission.csv`, in file order | | `7a416b5966927a8e546fa3f612c9247190c75a058a036926abc9000fd2379a20` |

The third row is what the two identity receipts name `n266.csv`; it is
`awk -F, 'NR==1 || $2==266' submission.csv`.

## The Other Report’s File

Issue #1552’s source, [Don-Yin/squares-in-squares](https://github.com/Don-Yin/squares-in-squares),
was cloned without checkout on 2027-01-02 at about 04:00Z and four files were read at
commit `4dac0f862c094fe36a9da6ce227bb060007c2956`; none is retained.
Its data are CC BY 4.0 by `LICENSE-DATA`; the fourth file read was `data/packings_1_to_1000.csv`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `data/packings/0266.json` | 16,016 | `2b8eee153e7bafa276a763a8b5fee473670e804dda6964e0c2e1cdc721b5ef1e` |
| `data/PROVENANCE.csv` | | `e758381082852f5c2af6404ae69a1136cdcfab029bda40481c623887ee0bd844` |

`$PY -I $P/programs/r1553_other266.py 0266.json` repeats the look; it takes one second.

## To Repeat

From `packing/`, with `P` this packet, `U` a new empty directory and `PY` the project
interpreter (`.venv/bin/python3`):

```bash
gh api repos/jlevy/squares/issues/1553 > issue.json   # or use $P/source/issue-as-read.json
$PY -I $P/programs/r1553_extract.py $P/source/issue-as-read.json $U custody.json
$PY -I $P/programs/r1553_main_routes.py . $U/cert266.txt 266 16.822244266446
$PY -I $P/programs/r1553_sat.py $U/cert266.txt 266 16.822244266446
(cd $U && unshare -rn env -i $PY -I check266.py)      # after reading check266.py
$PY -I $P/programs/r1553_controls.py $PY . $U/cert266.txt $U/check266.py SCRATCH controls.json
(echo "266 16.822244266446"; cat $U/cert266.txt) > n-266.cert
uv run --frozen --all-extras --group dev python -m devtools.measure_identity --n 266 \
  issue1553=evand-cert:n-266.cert main=witness-corners-opposite:witnesses/known-best/n-266.yaml
```

The two receipts that name the register need `n266.csv`, made from the dataset as above:
`measure_identity` with `register-v373=kaggle-csv:n266.csv`, and
`python -m devtools.contraction_margin --n 266 --against issue1553=evand-cert:n-266.cert register-v373=kaggle-csv:n266.csv`.

What each printed is in the receipt of the same name.
The main routes take 6 s, the lane’s check 0.6 s, the reporter’s script under a second,
the controls 54 s and the contraction measurement 118 s, on one core.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
