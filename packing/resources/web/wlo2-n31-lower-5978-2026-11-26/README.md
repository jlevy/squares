# wlo2’s Dilated Rectangle-Measure Lower Bound $s(31) \ge 2989/500 = 5.978$ (26 November 2026)

Source packet for issue [#1112](https://github.com/jlevy/squares/issues/1112) (bead
`think-cmzb`, registered as **T-366** at `V0/C1`, `S3`), pinned to
[wlo2/s31-lower-bound-5978](https://github.com/wlo2/s31-lower-bound-5978) at commit
`e637aa6afdc1a645b2c850655fce5752f63303c4` (`2026-11-26T14:35:24Z`).

## Claim and Provenance

- **Claim:** $s(31) \ge 2989/500 = 5.978$ for unrestricted unit-square packing with
  independent rotations and pairwise disjoint interiors, via a Format M rectangle-measure
  certificate dilated by $\lambda = 11956/11955$ from Hiroaki Hosono’s
  `mixed_n31_L59775` (T-232) onto a 5,925-direction declared net (step $D = 1/14300$,
  core side $B = 99993/100000$, 536 $D_4$-orbit rectangles expanding to 4,244 distinct
  rectangles, total mass $3099999/100000 < 31$).
- **Credit:** `wlo2` after Hiroaki Hosono (`wand125`), Tokoharu, Doğa Özden, and Levy
  (with Joost de Winter’s T-327 noted as the prior first use of a core larger than
  $B_{\text{old}} \lambda$). The source discloses Claude (Anthropic) agent assistance
  under `wlo2`’s direction.
- **Licences:** MIT License for the derived certificate data (preserving
  `source/HOSONO-LICENSE`) and code (`tools/`, `verify/run_full.sh`), copyright (c) 2026
  `wlo2`; CC BY 4.0 for receipts, records, and write-ups (`LICENSE.md`).
- **Stage 4 blind review:**
  [`docs/project/reviews/review-2026-12-07-wlo2-1112-n31-lower.md`](../../../../docs/project/reviews/review-2026-12-07-wlo2-1112-n31-lower.md),
  with clean-room programs and JSON receipts in
  [`../wlo2-n31-1112-review-2026-12-07/`](../wlo2-n31-1112-review-2026-12-07/README.md).

## Retention Under OR-18

`acquisition/sources.json` and `acquisition/upstream-subtree.sha256` bind all 21 files at
commit `e637aa6afdc1a645b2c850655fce5752f63303c4`:

- **Retained (15 files, 58,739 bytes):** `README.md`, `LICENSE.md`, `SHA256SUMS`,
  `candidate.json.gz` (32,188 bytes, kept byte-identical as an original gzip),
  `source/HOSONO-LICENSE`, `tools/{dilate2,audit_dilation,wallscan}.py`,
  `audit/audit_dilation.txt`, `verify/{summary.json,run.err,run.log,run_full.sh}`, and
  `wallscan/{core_99993,core_B_lambda}.txt`.
- **Pinned by digest only (6 files, 1,431,296 bytes):** bulk verification receipts
  `verify/receipts.tar.gz` (927,475 bytes) and `verify/directions.jsonl.gz` (435,926 bytes);
  `source/mixed_n31_L59775_candidate.json.gz` (27,564 bytes, byte-identical to the retained
  T-232 candidate in `../wand125-fine-net-n31-2026-10-11/`); and the three upstream
  compressed mutant-control files under `controls/`.

## Original Gzip Files

| Stored file | Origin | Git blob | SHA-256 |
| --- | --- | --- | --- |
| `source/candidate.json.gz` | upstream | `e4fb223caa01ce3ca20bae53b382678464205605` | `d5b8d54ac0eeab94926e7c6296fbaf8a86b113ebf7bb19e5b480b534576e52d7` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
