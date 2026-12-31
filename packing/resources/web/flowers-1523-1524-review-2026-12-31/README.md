# Issues #1523 and #1524, Lower Bounds at 53 and 54 by Re-Solved Line Weights (Stage 4 Review, 31 December 2026)

Programs, receipts, digests and the acquisition record of the stage 4 review
[`docs/project/reviews/review-2026-12-31-flowers-1523-1524-lower-bounds-53-54.md`](../../../../docs/project/reviews/review-2026-12-31-flowers-1523-1524-lower-bounds-53-54.md).

Subject: issues [#1523](https://github.com/jlevy/squares/issues/1523) and
[#1524](https://github.com/jlevy/squares/issues/1524) by `jareth89-gif` (credit name
Anthony Flowers), which report $s(53) \ge 191903/25000$ and
$s(54) \ge 193471283/25000000$, and the comment of 31 December on #1524, which raises
the second to $s(54) \ge 193471533/25000000$. Each is one certificate in the text format
of Joost de Winter’s `lower_bounds_dec22_lines`, checked by the reporter with de
Winter’s `src/check.cpp`.

**The three certificates were fetched and read, and are not retained here.** Neither
issue, the comment nor any of the three gists states a licence, so this packet keeps
their digests and the record of how they were fetched, and no byte of them.
[Fetching the Certificates Again](#fetching-the-certificates-again) gives the one
command that restores them.

## The Three Certificates

The packet names them `53.txt`, `54.txt` and `54b.txt`. Each gist calls its file by the
count alone, so the gist of the comment also holds a `54.txt`; `54b.txt` is this
packet’s name for it.

| Name here | Where stated | Gist and revision | Bytes | Lines | SHA-256 |
| --- | --- | --- | ---: | ---: | --- |
| `53.txt` | #1523, the issue body | `d71a6955ec0bd4a1b359a011ad6e8da4` at `011450de83379489d34b4acc8722c6b9caa03eac`, tree `df7842bbe2cba8a91a72963bae9bc9ae04bff329`, blob `e45b018f44145ba4d219a6e48a49937f604e5879` | 48,724 | 154 | `f1a0e929be749a65ee0b9130b80b0e459f8a5540ba85b8bb79930a696933815e` |
| `54.txt` | #1524, the issue body | `28024d4f7749cddb268b18a0348ca6f9` at `a918fa06ada821e18fcf938b070588c6bd4fe8f3`, tree `b7e090dcbe9c6ec3605f328108b489598e0a0b9d`, blob `1d2d40154aff4c761bbf694b79378980c76e6b9b` | 45,496 | 151 | `e87939cdcd16929f38492f8511ce347024d35a09432a48f1cd431c470ef5613b` |
| `54b.txt` | #1524, comment 8240735412 | `ec7f67cfa3b8e268b2f6d08d5124b8b4` at `ab0351d229e594fdf90f30379d0af7d0cd022766`, tree `fe9fc660d559c47a594664daab22f2d84b07d689`, blob `966136d9fed9ba261daa5bc06b01b6b2691759e9` | 44,586 | 151 | `96638ce0204d7bfbce11bcc223c392109bd75206c36d02ef59688b5a33afe15b` |

Every gist has one commit, the pinned revision, which is also its head.
Each file is ASCII digits, spaces and newlines and nothing else.
`acquisition/certificates.sha256` holds the three digests in the form `sha256sum -c`
reads.

## Acquisition

- **The issues.** `acquisition/issue-1523.json`, `issue-1523-comments.json`,
  `issue-1524.json` and `issue-1524-comments.json` are the GitHub REST responses as read
  on 31 December 2026 at 02:05Z, after the comment on #1524 (01:34:37Z). #1523 had no
  comment.
- **The gists.** `git clone --no-checkout https://gist.github.com/<id>.git` into a fresh
  directory, once per gist, then `git cat-file blob <revision>:<file>`; nothing of a
  clone was checked out or run.
  The first two were cloned at 01:30Z and all three again at 01:55Z, with the same bytes
  for the first two. `acquisition/identity.txt` is the output of the second run of
  `programs/r1523_fetch.sh`.
- **The gist pages.** One `curl` of each public gist page gave its description
  (“Certificate: s(53) >= 191903/25000 = 7.67612”, “Certificate: s(54) >=
  193471283/25000000 = 7.73885132”, “Certificate: s(54) >= 193471533/25000000 =
  7.73886132”), a revision count of 1 and no licence.
  The pages are not retained.
- **Refused and not routed around.** The GitHub API for gists (`gh api gists/<id>`)
  answers that this session is bound to its configured repository.
  The revision history was therefore read from the clone and the page, not from the API.
- **Left out on purpose.** The commits of the three gists carry an author name, Anthony
  Flowers, and an e-mail address.
  The name is in `identity.txt`; the address is in no file of this packet.
- **The record.** `main` at `b21fdd4157` when the work began, at `c6da1605b0` for the
  final runs.
- **The checkers.** De Winter’s `src/check.cpp`, `src/cross.cpp` and `verify.py`, as
  `main` retains them under
  `packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/source/lower_bounds_dec22_lines/`,
  MIT licence. `r1523_replay.py` checks the two C++ files against that folder’s
  `SHA256SUMS` and `check.cpp` against the entry `V-de-winter-1454-line-checkers` of
  `packing/frontier/verifiers.yaml` before it builds anything.
  A clone of `JoostdeWinter/square-packing` at its head of 31 December,
  `cd3585e022f9742b1cfe6e0db03a8eb743bcd8ba`, has the same Git blobs for all three files
  and the same tree `a2c9f357ae2827a4e5b22d8aa26a9353321e3732` for the folder.
- **Machine.** Linux x86-64, four cores of which two were used; GCC 13.3.0, Clang
  18.1.3, CPython 3.14.7 with `-I`.

## Programs

All are this lane’s. None imports anything of the reporter’s, who published no program.
Where a program uses de Winter’s code it says so.

- `programs/r1523_fetch.sh`: custody.
  Clones the three gists, prints refs, commits, tree, blob, size, lines and SHA-256, and
  writes the files to `FRESH_DIR/data/`.
- `programs/r1523_arith.py`: the exact arithmetic, standard library only.
  Strict parse of the format; the rounded total $C$, the true mass as a fraction, the
  margin $nT - C$; the side as a fraction against the stated bound and against the case
  record on `main`; the largest weight of a closed 1.415 by 1.415 window; the exact
  infimum over upright unit squares; the comparison with de Winter’s witness at the same
  count.
- `programs/r1523_audit.py`: calls the `audit` function of de Winter’s `verify.py`,
  unmodified, on each certificate and on a copy with one density set to −1.
- `programs/r1523_replay.py`: checks the retained checkers’ digests, builds them and
  runs them on each certificate under `env -i unshare -n`: `check.cpp` by the issues’
  command with one and two threads, with `-march=native`, and with integer traps under
  Clang and under GCC at `-O1` and `-O3`; `cross.cpp` in its 32 parts, plain and with
  traps; and the same builds on de Winter’s own witnesses at 53 and 54 as a baseline.
- `programs/r1523_maxsum.cpp`: includes the unmodified `check.cpp` through its own
  `PROBE` hook and records the largest corner sum against $2^{62}$ and the smallest
  excess of a passing box over the target.
  A diagnostic; it decides nothing.
- `programs/r1523_seeds.cpp`: the same hook; prints the middle poses of the boxes the
  checker halved most, as starting points for the search below.
- `programs/r1523_trace.cpp`, `programs/r1523_trapdiff.py`: the one anomaly of the
  replay. They print the inputs and results of `check.cpp` lines 196 to 198 for one
  region in a plain and a trapping GCC `-O3` build and recompute the lines in Python.
- `programs/r1523_controls.py`: the damaged certificates.
  Builds each, audits it with its own arithmetic, runs `check.cpp` and `cross.cpp` on
  it, then finds by bisection the largest threshold at which the undamaged weights still
  pass `check.cpp` and runs `cross.cpp` there.
  With `--baseline` it makes only that measurement, on de Winter’s own certificates at
  53 and 54.
- `programs/r1523_poses.py`: a search for a unit square that holds less than $T$, which
  uses no estimate of de Winter’s.
  Three million random poses and a descent from the lowest of them and from the seeds in
  binary64, then the 60 lowest poses evaluated exactly with a rational angle.
- `programs/r1523_all.sh`: runs all of the above in order on two cores.

## Receipts

Under `out/`, each a program’s output, `.txt` as printed and `.json` in full:

| Receipt | Program |
| --- | --- |
| `arith.txt`, `arith.json` | `r1523_arith.py` |
| `audit.txt`, `audit.json` | `r1523_audit.py` |
| `replay.txt`, `replay.json` | `r1523_replay.py` |
| `trapdiff.txt`, `trapdiff.json` | `r1523_trapdiff.py`, on `54.txt`, region 377 |
| `controls.txt`, `controls.json` | `r1523_controls.py` |
| `baseline-sharp.txt`, `baseline-sharp.json` | `r1523_controls.py --baseline`, on de Winter’s certificates at 53 and 54 |
| `poses-53.txt`, `poses-54.txt`, `poses-54b.txt` and their `.json` | `r1523_poses.py` |

The seed files the replay writes (`seeds-53.txt` and so on, about 100 kB each) are
rebuilt by `r1523_replay.py` and are not kept (`OR-18`).

The receipts are of one pass over the three files, in the order of `r1523_all.sh`, but
not of one invocation of it.
An edit to the script while it ran stopped it after the controls; the three searches,
the baseline and the arithmetic, which had gained one output column, were then started
by hand with the same arguments.
`replay.json` and `controls.json` were written by the programs as they stood before two
later edits that change no computation: a re-wrapped docstring and the added
`--baseline` mode.

## Fetching the Certificates Again

From `packing/`:

```bash
P=resources/web/flowers-1523-1524-review-2026-12-31
$P/programs/r1523_fetch.sh /tmp/r1523-fresh > /tmp/r1523-identity.txt
(cd /tmp/r1523-fresh/data && sha256sum -c "$OLDPWD/$P/acquisition/certificates.sha256")
$P/programs/r1523_all.sh /tmp/r1523-fresh/data "$(git rev-parse --show-toplevel)" \
  /tmp/r1523-work /tmp/r1523-out
```

`/tmp/r1523-fresh` must not exist.
The chain needs `g++`, `clang++`, `unshare` and the project’s `.venv`; one pass took
about 45 minutes of wall time and 69 CPU-minutes here.
A gist can be edited or deleted by its owner: if the pinned revisions are gone, the
digests above are all that identifies the files this review read.

## What Is Not Here

- The three certificates, for want of a licence.
- The reporter’s weight search, which he did not publish and no check here needs.
- Any plan frozen before the runs.
  The controls the coordinator’s brief named were fixed before any run; the others were
  added as the work went, and the review says which.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
