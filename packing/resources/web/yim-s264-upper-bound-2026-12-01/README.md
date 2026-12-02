# Kaelan Yim’s Certificate at 264 (vitamoon `d8b6574`)

This packet retains one certificate, `n264.cert`, from
[vitamoon/vitamoon](https://github.com/vitamoon/vitamoon/tree/d8b657429a91d67d3f73ce006f116a3da8ffa328),
Kaelan Yim’s GitHub profile repository, at `d8b657429a91d67d3f73ce006f116a3da8ffa328`
(committed 2026-12-01T17:22:34Z), the head of `main` when the import lane cloned it at
09:25Z on 2 December 2026. No issue reports it: the repository is watched since
[#895](https://github.com/jlevy/squares/issues/895). By the owner’s rule of 14 October
2026 the certificate is a report from the commit that first holds it.

| File | Git blob | SHA-256 | Bytes |
| --- | --- | --- | ---: |
| `n264.cert` | `639ced80b28264726a157f1a328f1d102abad79b` | `f235010f0811e10fd948b69db6605cda9b0506ff52b2524d7faef6fbceae67ac` | 305,195 |

`d8b6574` adds the file and nothing else, and is the only commit that touches it, so the
file here is the file first committed.
The commit before it, `e3d2bd5` (17:17:33Z), removes `PACKINGS.md` and three duplicate
text copies and renames two licence files; it changes no certificate, and
[`intake-watch.yaml`](../../../campaign/intake-watch.yaml) records that read.

**The push time is not recorded.** GitHub’s activity log for the repository was not
readable from this session. The commit was public by 06:57Z on 2 December, when the
watch lane read it. No other open report claims a side at 264 below the record, so no
verdict here depends on when the push fell.

## What the Source Claims

- **The format.** The certificate is in Evan Daniel’s format: one comment line, the
  header `264 S` with `S` an exact fraction, then 264 rows `x y t`, a rational centre
  and the rational tangent of each unit square’s half-angle.
- **The comment line.** “Kaelan Yim — exact directional compaction (AI-assisted), after
  Tomas Kodaj (original coordinates, CC0:
  https://www.kaggle.com/datasets/tomkodaj/squares-strips-and-bands/versions/2), JoeGun
  (CC BY 4.0: https://github.com/jlevy/squares/issues/1001) and Doga Ozden (T-343, CC BY
  4.0: https://github.com/jlevy/squares/issues/1099); earlier optimizer by Evan Daniel.
  CC BY 4.0 notice: https://creativecommons.org/licenses/by/4.0/ . Exact rows: x y
  tan(theta/2).”
- **The commit’s subject.** “Publish exact n264 directional-compaction certificate”.
- **Nothing else.** The source prints no rounded bound, names no checker for this file
  and does not name the AI system.
  Its `SHA256SUMS`, `packing-certificates.json` and `README.md` at the pin do not
  mention the file.

Those statements are the author’s; no source program ran here.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); the file is bound to its
Git blob at the pin. The scope is that one file, retained under [source/](source/) as
the source wrote it. [acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256)
is the manifest and [acquisition/sources.json](acquisition/sources.json) the record.
The certificate has 266 lines and the packet is about 0.4 MB, so it is kept in Git as
stored.

## Against the Record

[acquisition/claims.json](acquisition/claims.json) is the frozen comparison
(`devtools.upper_bound_reports check-claims`, read from `main` `2c39b21fe` on 2 December
2026). The certificate is admitted at its exact side, the only side the source states.

| n | Side, rounded up | Standing side it is compared with | Relation |
| ---: | --- | --- | --- |
| 264 | 16.772168305036 | T-343, the house: Tomáš Kodaj’s packing as JoeGun improved it and Doğa Özden refined it, 16.772168305041 | below by 5.021871e-12, across the print |

At 16 places the two sides round up to 16.7721683050355246 and 16.7721683050405464.

**Report order.** No ledger was needed.
The only other open report at 264 is the certificate of
[#1037](https://github.com/jlevy/squares/issues/1037), which lies about 6.75e-4 above
T-343 and so above this one.

## Pose by Pose

`devtools.measure_identity` measured the certificate against T-343’s packing and, for
the lineage, against T-308’s ([measure/identity.json](measure/identity.json)). A
measurement for credit; it decides nothing about the bound.

- **Against T-343.** Nearest centres pair the squares one to one under the identity.
  No square turns: the largest turn is 0, and the tilt census of the two files is the
  same. 64 squares move beyond $10^{-9}$, 63 beyond $10^{-3}$, 42 beyond a hundredth and
  5 beyond a tenth; the largest move is 0.25 and the root-mean-square move 0.0280.
  The other 200 squares move by at most $1.19 \times 10^{-10}$, as the review measured.
  So the certificate is T-343’s arrangement translated.
- **Against T-308.** One to one under the identity, 12 squares beyond a tenth and the
  largest move 0.553, with turns up to 28.5 degrees: the distance T-343 already stood
  from JoeGun’s certificate.

## Option D

`devtools.contraction_margin` contracted T-343’s certificate uniformly until its squares
first touch and compared this certificate with it, deciding the contracted packing again
on both maintained routes ([measure/contraction-n264.json](measure/contraction-n264.json)).

| Quantity | Value |
| --- | --- |
| T-343’s first contact | $\lambda^* = 1 - 2.784497 \times 10^{-13}$, squares 1 and 6 |
| T-343’s contraction margin | $4.391756 \times 10^{-12}$ |
| This certificate’s gain over T-343 | $5.021871 \times 10^{-12}$ |
| Gain ÷ margin | 1.1435 |
| `within_margin` | false |

The side is $6.301145 \times 10^{-13}$ below T-343 shrunk to first contact, so under the
owner’s option D of 17 November 2026 (think-b0w5) it is a new result and not a
restatement. The comparison is between exact rationals.
The certificate’s own margin is 0: its squares 1 and 6 touch
([measure/contraction-n264-own.json](measure/contraction-n264-own.json)).
The review’s own program gives the same figures, and its `r264_agree.py` compares the
two as exact rationals.

## Exact Replay

`devtools.upper_bound_reports certify` decided the certificate and its duplicate-square
and outside-container controls on both maintained routes, each job in its own child
process: 3 jobs, 208,296 pair decisions, 129.44 route CPU seconds, the longest job 160.43
seconds of wall time on a loaded host
([receipts/exact-certification.json.xz](receipts/exact-certification.json.xz)). The
positive passed and both controls were refused on both routes.
The least wall clearance and the least pair margin are both exactly 0: three squares
touch walls and one pair touches. `check` admits the receipt.

`devtools.upper_bound_reports sharp-controls` took the certificate to exact contact and
$10^{-30}$ past it ([receipts/sharp-controls.json](receipts/sharp-controls.json), 11
controls, about 500 CPU seconds). It lowered the side to the packing’s extent, closed
the least-gap pair and moved every square to its near wall: both routes accepted each at
contact and refused each past it.
It enlarged one square to its pair and one to its wall, and duplicated a square: both
routes refused each. Every control was as expected, and `sharp-controls --check` decided
them again.

The two routes, the `sqpack` rational witness verifier and the independent rational
corner checker, share certificate parsing, half-angle conversion, exact rational
arithmetic and the separating-axis method, and read the certificate through the
`evand-cert` reader. Both read the published bytes, the comment line’s em dash included.
The source names no checker, so nothing here reproduces a check of the producer’s.

## Stage 4 Review

The [stage 4 review of 2 December](../../../../docs/project/reviews/review-2026-12-02-yim-n264.md)
(lane r264, think-313u) was written in a separate lane and merged before this import
began. Its programs, frozen files and receipts are in
[its own packet](../yim-n264-review-2026-12-02/README.md).
It accepts the bound: a clean-room checker, frozen before the file was fetched, decided
every square, all 1,056 wall inequalities and all 34,716 pairs by separating axes in
integers and by exact convex clipping in rationals, the two agreeing throughout, and all
43 controls stated in advance came out as stated.
Its findings are notes. Three concern the file:

- **F1.** The comment line holds one em dash, so the file is not ASCII, and the review’s
  frozen reader refuses it. The review decided a reading copy that differs in that
  character alone.
- **F7.** The source’s `SHA256SUMS` and `packing-certificates.json` do not list the
  file.
- **F9.** The verdict under option D holds exactly, by a seventh of T-343’s margin.

It is mapped under `reviews` on [T-346](../../../frontier/RESULTS.md) and as the
`external_review` of E-yim-n264-review-exact-feasibility, and its checker is
V-r264-review-check in [`verifiers.yaml`](../../../frontier/verifiers.yaml).

### Questions for the Author

No issue reports this certificate, so no reply is posted anywhere.
The review’s three questions stand here for whoever writes to the author:

1. Is the compaction a sequence of translations only, with every orientation held at
   T-343’s? The file says so; a sentence in the source would too.
2. Would you add `n264.cert` to `SHA256SUMS` and `packing-certificates.json`, with the
   licence and lineage the comment line gives?
3. The comment line’s em dash makes the file non-ASCII. Is that intended?

None of them holds the record: each is informational, and the measurements above answer
the first.

## Adoption at 264

T-346 is the smallest validated side at 264, so the house rule adopted it there in the
pass of 2 December 2026, in place of T-343, with both strong generators’ runs on the new
witness in the same change
([the runs](../../../cases/regularized_drawings/think-5wwa-2026-12-02/README.md)).
T-343 keeps its certificate and replay as history.

## What Is Not Established

A finite construction certifies an upper bound and nothing more.
No optimality, rigidity or local-minimum statement is made by the source or replayed
here, and there is no human oversight record.

## Credit and Licence

The bibliography key is **[Yim s264 upper bound 2026-12-01]**, credited
`Yim after Kodaj, JoeGun, Ozden, Daniel, Levy`.
The first four antecedents are those the comment line names: Tomáš Kodaj’s original
coordinates, JoeGun’s packing, Doğa Özden’s T-343 and Evan Daniel’s optimizer.
`Levy` is kept from T-343’s own credit, `Ozden after Kodaj, JoeGun, Levy`: Özden’s lab
promoted T-343 with this project’s rational promotion tool, and a chain through an
intermediate author retains every supported link
([Attribution Policy](../../../../attribution.md#credit-text-and-lineage)). The source
itself names T-343 and does not name this project’s tool.
The packing stays with its finder, Tomáš Kodaj, as JoeGun improved it and Özden refined
it; Kaelan Yim is credited with the compaction, as a regularization of T-343.

The certificate is licensed CC BY 4.0 by its comment line, its only licence statement.
The repository carries no licence file for it.

## Commands

From `packing/`, with the project interpreter (`uv run --frozen --all-extras --group dev
python -m …`):

```bash
devtools.acquire_source yim-s264-upper-bound-2026-12-01 --check
devtools.upper_bound_reports yim-s264-upper-bound-2026-12-01 check-claims
devtools.upper_bound_reports yim-s264-upper-bound-2026-12-01 check --replay
devtools.upper_bound_reports yim-s264-upper-bound-2026-12-01 sharp-controls --check
devtools.measure_identity --n 264 "Yim-d8b6574=packet:yim-s264-upper-bound-2026-12-01" \
    "T-343=packet:ozden-s264-upper-bound-2026-11-23" \
    "T-308=packet:joegun-upper-bounds-2026-11-16"
devtools.contraction_margin --n 264 "T-343=packet:ozden-s264-upper-bound-2026-11-23" \
    --against "Yim-d8b6574=packet:yim-s264-upper-bound-2026-12-01"
devtools.contraction_margin --n 264 "Yim-d8b6574=packet:yim-s264-upper-bound-2026-12-01"
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
