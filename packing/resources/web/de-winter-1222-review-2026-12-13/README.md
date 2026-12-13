# Review Packet: Issue #1222, 21 Verified Lower Bounds by Deletion and Integer Borders (Stage 4 Blind Review, 13 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1228` (import bead
`think-5rod`) for
[`docs/project/reviews/review-2026-12-13-de-winter-1222-derived-lower.md`](../../../../docs/project/reviews/review-2026-12-13-de-winter-1222-derived-lower.md).
The same lane reviewed issue #1228, whose packet is
[`../karakus-1228-review-2026-12-13/`](../karakus-1228-review-2026-12-13/README.md).

The subject is the table of 21 rows in the body of issue #1222, retained as
`programs/issue-1222.json`, and the archive `attachments/lower-derived-21.zip` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d` (added in `15ea4eb`, 12 December
06:37 UTC, and unchanged since; MIT by the root `LICENSE` and the root README).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `attachments/lower-derived-21.zip` | 5,082 | `355b90ded1069c289e2e56e657eed79543cc53b2748005cb2587d90f7e2f5df0` |
| its `lower-derived-21/README.md` | 1,334 | `d3aa4e2300901cfe572426a8fb9756d8760b0793e5e7935edafddddb73edbd0a` |
| its `lower-derived-21/derived-lower-bounds.csv` | 4,130 | `faad635b7e9af35fd12a9f1a5e9e6db83705d77eac621aa1c8ceeaf3289166dd` |
| its `lower-derived-21/verify_derived.py` | 6,713 | `3de935bf8a62f7d04dd641f97c912a031e0208998cd9b913bec69cca09ead019` |

The packet retains none of the archive’s files: digests, this lane’s programs and their
receipts only.

## The Order of Work

Three freezes, each a commit before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC, by the commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-13 04:41:52 | `programs/plan.md`, `programs/issue-1222.json` | The archive’s three files; the review of issue #1116, which proved the two rules for that issue’s table |
| `frozen/checker-frozen-digests.txt` | 2026-12-13 04:56:31 | `r1222_derive.py`, `r1222_selftest.py`, `out/selftest-r1222.json` | The same |
| `frozen/findings-frozen-digests.txt` | 2026-12-13 05:31:49 | `frozen/findings.txt`, both derivation receipts, and `r1222_derive.py` as amended | The same |

**The amendment.** Between the checker freeze and the findings freeze the frozen
`r1222_derive.py` ran on the subject and refused row 18, for one reason: it took the
relation of the premise at 27 from T-375’s own row of `claims-final.csv` (`>` at
`565532001/100000000`), which T-367’s exact value $5 + \sqrt 2 / 2$ supersedes on `main`.
The relation now comes from `claims-final.csv` only when that row’s endpoint is the case
record’s verified lower bound, and is `>=` at a count whose verified lower and upper
bounds are equal. The frozen checker’s run is kept as
`out/derive-1222-frozen-checker.json` (20 rows accepted, row 18 refused for that reason
only); the amended program’s digest is in `frozen/checker-amended-digests.txt` and in the
findings freeze.

**What this lane had read of the archive before the findings freeze:** only the
triage’s description of it, which states its pin, its digest and that each premise
equals its case record’s verified lower bound.

## Programs

All of them use the Python 3.14 standard library and PyYAML, import nothing from the
source or from this repository’s packages, and sit outside the linted tree as archived
review programs.

| Program | Frozen before the archive was read | What it does |
| --- | --- | --- |
| `r1222_derive.py` | yes, second freeze; amended before the third (above) | Each row of the issue’s table from the case records on `main` and T-375’s `claims-final.csv`, exactly: the count rule, the premise and its relation, the bound as premise less $t$, and the target’s verified and reported lower bounds and verified upper bound; three controls |
| `r1222_selftest.py` | yes, second freeze | 17 tests: the exact surd arithmetic and the readers, on synthetic values and the retained issue body |
| `r1222_post.py` | no | Written after the archive was read: the archive’s digests; its CSV against `out/derive-1222.json` and `main`, exactly; a closure of `main`’s verified lower lane over 1 to 324, with and without issue #1228’s claimed values. A measurement |

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `R` the
repository root at `main`, and `W` a scratch directory.
`Z` is the archive written out of a `git clone --no-checkout` of the source with
`git cat-file blob 97eaa74b:attachments/lower-derived-21.zip`.

```bash
$PY $P/r1222_selftest.py $P/issue-1222.json $W/selftest-r1222.json
$PY $P/r1222_derive.py $P/issue-1222.json $R $W/derive-1222.json
$PY $P/r1222_post.py $Z $W/derive-1222.json $R $W/post-1222.json
```

The archive’s own checker ran last, unzipped into a directory of its own and run from
outside it, with an empty environment:

```bash
cd $W && env -i PATH=/usr/bin:/bin packing/.venv/bin/python3 -I -B $U/lower-derived-21/verify_derived.py
```

where `U` is the unzipped archive. It was read first: standard library only, no network
access, no file written. These programs are review-packet checks retained under
`epistemics.md` (“Every Run’s Code Is Kept”) and are not registered in
`verifiers.yaml`.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest-r1222.json` | 17 of 17 tests pass, before the checker freeze |
| `derive-1222-frozen-checker.json` | The frozen checker on the subject: 20 rows accepted, row 18 refused for the relation at 27 only |
| `derive-1222.json` | The amended checker: 21 of 21 rows reproduced; 13 deletion rows and 8 border rows with $m = n + 2k + 1$; 11 strict rows; every bound above its target’s verified lower bound, below its reported lower bound and below its verified upper bound; gains 0.001774 to 0.139687, each the issue’s to six places; 3 of 3 controls refused by the check each targets |
| `source-replay-1222.txt` | `verify_derived.py`: 21 of 21 claims pass, 5 of 5 negative controls refused, `PASS` |
| `post-1222.json` | The archive’s zip and members match the pin; all 21 CSV rows agree exactly with this lane’s derivation and with `main` (the gap column is a 12-place floor); the closure of `main`’s verified lower lane moves exactly these 21 counts, with either choice of $k$; with issue #1228’s values added it moves these rows but 127, and 155, 181, 209, 239, 271 and 305 |

Three things did not go to plan, and each is kept as it happened.

- **The self-test found a gap before the checker freeze.** Two equal values written
  with different radicands, $\sqrt{1/2}$ and $\tfrac12\sqrt 2$, could not be compared;
  radicands are now reduced to squarefree integers, and one wrong expectation in the
  self-test was corrected.
- **The frozen checker refused row 18** on the subject, and was amended (above).
- **The plan’s clock time is approximate.** It says about 04:45 UTC; the commit that
  froze it is dated 04:41:52.

Total cost: under 10 CPU-seconds.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
