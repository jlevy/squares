# Second Freeze: Checkers Written From the Source’s Prose

Frozen after the source was cloned and pinned and before any of its programs was opened.

**Read before this freeze**, from `FFMeat/packing-28-unit-squares`: `README.md`,
`PROOF.md` and `results/README.md` at the documentation revision `701037a9…`;
`lean/README.md`, `lean/FINITE.md` and `lean/COVER.md` at the pin `d0f86062…`; the file
list of the pin; and, as data, `proof/stress.json`, `proof/routes.json`,
`proof/grids.json`, the two ledgers under `results/`, `results/wall-time.txt`,
`results/artifacts.json`, `results/verification.json`, `results/consumer.txt`,
`results/consumer-replay.txt` and `results/theorem-axioms.txt`.

**Not opened before this freeze:** every `.lean`, `.py` and `.cpp` file of the source,
`lean/lakefile.toml`, and `results/lean-full.txt`.

**The four programs** transcribe the marks and the definitions from the prose:

- `r1357_marks.py`: the 32 marks and the four symmetries.
- `r1357_census.py` (K8, and the ledgers of K9 as data): 35,960 sets, 9,094 orbits two
  ways, the place 8958 of the reference orbit, the totals of both ledgers and the
  partition of the route table.
- `r1357_cover.py` (K9): the covering lemma decided again in exact arithmetic over 1,698
  rational directions, with two controls that must be refused.
- `r1357_reference.py` (K9, K10): the reference’s nearest marks and unassigned set, and
  the 40 wall rows and 76 pair rows of the local argument counted from their definition,
  all on the exact packing this lane built from the repository’s own witness.

**One planned check is dropped here.** `proof/stress.json` holds 168 lists of
`[row, multiplier]` and no rows: the 116 rows and their order are made by a program of
the source. A clean-room recheck of the dual certificate would need that order, so it is
not written. The certificate is left to Lean’s kernel in the replay.

All four were tried before the freeze and pass; their receipts are produced after it.
