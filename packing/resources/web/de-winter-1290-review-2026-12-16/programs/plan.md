# Review Plan for Issue 1290, Frozen Before Reading the Source

Written 2026-12-16 from 11:20 UTC by lane `lane-r1290` (bead `think-xu99`), on `main` at
`8bfbcad106`. At this point the lane has read the issue text (`issue-1290.json`, no
comments), this repository’s process documents, the reviews of issues 1246 and 1261, the
register on `main`, and the published `n = 325..1024` witness manifest.
It has not listed, cloned or opened `JoostdeWinter/square-packing`.

## Claims Under Review

- **A, exact values.** $s(k^2 - 6) = k$ for every integer $10 \le k \le 31$: 22 counts,
  of which $n = 190$ is already registered, so 21 new ones (94, 115, 138, 163, 219, 250,
  283, 318, 355, 394, 435, 478, 523, 570, 619, 670, 723, 778, 835, 894, 955).
- **B, lower bounds.** 795 strict bounds and one non-strict bound, $s(75) \ge 8.987$,
  for the other counts up to 1000 that the issue calls open; mean gain 0.045, largest
  0.132 at $n = 326$.
- **C, tables.** `best.csv` lists each count with its bound, a comparison value and the
  gain; `comparison.csv` is the baseline.

## What Would Make Each Claim Hold

- **A** needs a proof that no $L < k$ admits $k^2 - 6$ unit squares, for each $k$
  separately or by one argument uniform in $k$. A certificate with an absolutely
  continuous density on the closed board $[0, k]^2$, total below $n$ and capture at
  least 1 for every unit square, cannot exist: the $k \times k$ grid would contradict
  it. So the review looks for one of three things and names which it finds: a measure
  with singular parts and a dilation lemma (as in the Lean proof of $s(190) = 14$); a
  family of certificates for every $L < k$; or a threshold argument. It then checks that
  the limit step gives $s \ge k$ exactly, and that the grid with six tiles removed is
  consistent with the certificate.
- **B** needs, for each count, a certificate at the stated side and a correct transfer
  from the certificate’s own count to the claimed count.
- **C** needs every comparison value to be what `main` holds and every claimed bound to
  lie at or below every registered or published upper bound.

## Order of Work

1. Custody: `git clone --no-checkout` into a new empty directory, pin the full head
   commit, list the tree with sizes and digests, extract `lower_bounds_dec16` and the
   $n = 94$ note with `git archive` into a second new directory. Nothing is executed.
2. Read prose and data formats only (Markdown, text, the PDF or its source, CSV headers
   and rows). No `.py`, `.cpp`, `.c`, `.h`, `.cmd`, `.ps1` or `.sh` file is opened.
3. Write the clean-room checkers from the prose, run their self-tests, freeze them.
4. Run the clean-room checkers on the data. Then read every program the author’s
   verifier executes, in full, and only then replay it under `env -i`, with no network
   and no credentials.
5. Controls, findings freeze, review document.

## Samples, Fixed Now

- **Exact values:** $n = 94$ ($k = 10$, the deciding case, read in full), $n = 394$
  ($k = 20$) and $n = 955$ ($k = 31$).
- **Lower bounds:** $n = 326$ and $n = 75$ (required), the smallest and the largest
  count of class B, and every class-B count $n$ with $n \bmod 89 = 17$ (candidates 17,
  106, 195, 284, 373, 462, 551, 640, 729, 818, 907, 996; those in `best.csv`).
- **Exhaustive:** the table checks of claim C run over every row.

## Compute

Four hours of wall time for the lane, well under the 40 CPU-hour cap.
Any single computation stops at 30 minutes and is recorded undecided.
The author’s full replay is priced by the issue at about 14 minutes on 8 cores (about
two CPU-hours); it runs here only if the reading finishes in time, and otherwise a
subset runs and the review says which.

## Not Decided Here

Credit, evidence class, licence, how 817 bounds would be recorded, significance and
every other owner question are listed in the review and decided by nobody in this lane.
No registry, `result-requests.yaml` or `intake-watch.yaml` edit.
