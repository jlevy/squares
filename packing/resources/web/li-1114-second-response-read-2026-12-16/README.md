# Review Packet: The Author's Answers of 16 December on Issue 1114

The programs and receipts of review lane r1114b (bead `think-h94p`) for
`docs/project/reviews/review-2026-12-16-li-1114-second-response.md`.
The subject is Michael Lingzhi Li's comment of 2026-12-16T08:00:30Z on issue 1114, which
answers four questions of this project's re-review of 11 December, and the source
[MichaelLLi/packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares)
at `c0386a19549645024580b548ab305ab6f6d91363`.

**Nothing of the source is retained here.** The source is under the MIT licence
(`LICENSE`, copyright 2026 Michael Lingzhi Li). This packet keeps the SHA-256 of the 68
files that differ from the tag `h1-trees-2026-12-11`
(`out/source-files-changed-since-249c2d9.sha256`) and the thread of the issue as fetched
(`programs/issue-1114-comments-2026-12-16.json`). The digests of the tag's 1,834 files
and of the release assets are in the packet of 11 December,
[`../li-1114-response-review-2026-12-11/`](../li-1114-response-review-2026-12-11/README.md).

This was a response read, not a blind review: there is no plan or checker freeze, and
the programs were written after the records they count had been read.

## Programs

Each reads the source through `git show` on a clone made with `--no-checkout`, or reads
files extracted from it into a directory of their own, and runs under the project's
Python 3.14 with `-I`.

| Program | What it does |
| --- | --- |
| `q1_sources.py` | for every commit of the history, which of the seven source digests of `lean/verification/build-receipt.json` hold; the 17 frozen sources of the tree facts and the six of the exclusion facts at three commits; since which commit all 19 hold |
| `q2_build.py` | counts `records/recorded_build_2026-12-12/` (attempt table, PC inputs, final log) against `facts_master.tsv`, `tree_facts.tsv`, `data/lean_certificates_28107_5000.csv`, `recheck/trees_e1check2.csv` and the log of 27 November |
| `q2_trees.py` | which certificates the 445 tree-fact modules read, and where the run got each |
| `q3_records.py` | counts the author's record of 13 regenerated h1 trees against the published digest list and the options table |
| `q3_pick.py` | the rule that picks h1 files to regenerate here, fixed before any run |
| `q3_run.py` | runs the source's `open_case/h1_tree.py` with `--nocheck --keep` for one pick, writes the certificate header itself, hashes header and tree, deletes the tree |

## Commands

`REPO` is the clone, `HEAD` the commit above, `DATA` a directory holding the record files
of `records/recorded_build_2026-12-12/` (`cluster/attempts.tsv.gz`, `pc/inputs.tsv.gz`,
`pc/final_s26.log.gz`) and the November log as `final_s26_nov.log.gz`, each written with
`git show`. `X` is an empty directory into which `git archive` put `endgame/engine_f1.cpp`,
`endgame/run_rounds.py`, `endgame/run_hyp.py`, `open_case/h1_tree.py`, `open_case/specs/`,
`open_case/h1_options.csv` and `records/h1_tree_certificates_SHA256SUMS.txt`.

```
python -I programs/q1_sources.py REPO/.git HEAD            > out/q1.txt
python -I programs/q2_build.py   REPO/.git HEAD DATA       > out/q2.txt
python -I programs/q2_trees.py   REPO/.git HEAD DATA       > out/q2_trees.txt
python -I programs/q3_records.py REPO/.git HEAD DATA       > out/q3_records.txt
python -I programs/q3_pick.py X/open_case/h1_options.csv 6 > out/q3_pick.jsonl
g++ -O2 -std=c++17 -o X/endgame/engine_f1 X/endgame/engine_f1.cpp
env -i PATH=/usr/bin:/bin TMPDIR=WORK/tmp HOME=WORK/tmp unshare -n timeout 1500 \
  python -I programs/q3_run.py X WORK out/q3_pick.jsonl INDEX     # INDEX 0 to 5
```

The engine binary has SHA-256
`7999d8b97002daf179db11a9ac2acb742ad57a58c84015f50a50ac7652031a90`, that of `bin/engine_f1`
in `out/source-binaries.sha256` of the packet of 11 December (g++ 13.3.0).

## Receipts

| File | Holds |
| --- | --- |
| `out/q1.txt` | one line per commit with a mark per digest of the receipt: `1111111` from `24beacef` on and at no earlier commit; the checker sources, all 19 from `943fd1ef` on |
| `out/q2.txt` | 14,729 attempt lines; 13,704 exclusion facts with certificate and `.olean` digests equal to both tables; 445 tree modules, 444 equal; 14,287 PC inputs equal to the node's digests; the final log, 14,116 axioms, equal to the first 14,119 lines of the November log |
| `out/q2_trees.txt` | 541 certificate names read by the tree facts: 384 regenerated in the run, 133 stored files of h1, 24 names with the digest of a stored file; the tree-table rows no fact reads, by case |
| `out/q3_records.txt` | 13 of 13 regenerated digests equal to the list, eight cases, 446,524,683 bytes |
| `out/q3_pick.jsonl` | the six picks, in the seeded order |
| `out/q3_regenerated.jsonl` | one line per pick: engine result, node count, bytes, the regenerated SHA-256 and whether it equals the published one. Six of six equal. Local paths are replaced by `<WORK>` |
| `out/source-files-changed-since-249c2d9.sha256` | SHA-256 of the 68 files added or changed between `249c2d99` and the head |

Two printed lines count nothing: `status rows: … '?'` in `out/q2.txt` and
`example status rows: []` in `out/q2_trees.txt`, where the programs asked for a column or
a spelling of the case that the status table does not have. No statement of the review
uses them.
