# Sources, attribution and reuse

Please credit **GPT 6.3 Astra** for the new search, rearrangements, numerical refinements and rational certificates. The contributor names below describe earlier work. The local checks do not express endorsement by the project, the individual authors or Kaggle.

## SquareMath and the Squares Project

Attribute the case records, project data, schema and prior witness files to **Joshua Levy, the squares project (https://github.com/jlevy/squares)**. The [repository license](LICENSE-Squares-Project.txt) covers project data under CC BY 4.0 and code under MIT, subject to the exceptions it describes. Each of the six source witnesses in [priorcheck](../priorcheck/) retains its source block.

The search used project revision [e0bd829798394ff58d00ebda926e36c8e403646c](https://github.com/jlevy/squares/tree/e0bd829798394ff58d00ebda926e36c8e403646c/packing). The six primary predecessor files were fetched again from [1c4de7575c94e742b00987fd520b6d0f168201d4](https://github.com/jlevy/squares/tree/1c4de7575c94e742b00987fd520b6d0f168201d4/packing/witnesses/known-best) on 16 December 2026. They are byte-identical at both revisions. Each original and updated URL appears in [exact.json](../verification/exact.json). [records.csv](../records.csv) records the exact comparison fractions and source case pages.

The replays and gallery transform source coordinates into new layouts, different drawing orientations or numerical representations. Evan Daniel’s [square-packing repository](https://github.com/evand/square-packing) provided frontier coordinates and search references. Its [MIT notice](LICENSE-Evan-Daniel.txt) accompanies this work.

| n | Sources and changes |
|---:|---|
| 127 | [Joost de Winter's band](https://squaremath.org/cases/127.html), following work collected by Alex Chilton and Asterios Panoras. The exploratory row search used layouts attributed to jazivxt and sigmaborov. The [short replay](../methods/127/README.md) starts from the earlier 127 layout as stored by Evan Daniel. |
| 232 | [Tomáš Kodaj, JoeGun, Alex Chilton and Joost de Winter](https://github.com/jlevy/squares/blob/e0bd829798394ff58d00ebda926e36c8e403646c/docs/project/reviews/review-2026-11-21-de-winter-1062-n232.md). The exploratory search used the related public layout attributed to jonathan1506. [The reconstruction](../methods/232/METHOD-232.md) reads only the project witness. |
| 271 | [Evan Daniel’s uneven pinwheels](https://github.com/jlevy/squares/issues/1243) and [earlier pinwheels](https://github.com/jlevy/squares/issues/958) inspired a generated profile. [Two further moves](../methods/271/Construction.md) produced the stronger arrangement. |
| 304 | [Evan Daniel’s 304](https://github.com/jlevy/squares/issues/914), with a prior rational enclosure by Joost de Winter. A 17-square donor patch comes from [avazaku’s 303](https://www.kaggle.com/code/avazaku/contact-lp-cusp-bounds) through prvsiyan. The [method note](../methods/304/README.md) also gives a reconstruction using only Daniel's 304. The appendix's separate 341-based attempt credits lightningv08. |
| 306 | [Evan Daniel following Francisco Couzo](https://github.com/jlevy/squares/issues/1243). The [short reconstruction](../methods/306/Method.md) adjusts two angles in Daniel's witness before a global fit. |
| 308 | [Evan Daniel’s pinwheel](https://github.com/jlevy/squares/issues/1243) informed the hybrid search. [The reconstruction](../methods/308/Construction.md) builds a generated profile and changes two contacts. |

## Kaggle data

- [Per-puzzle leaderboard by inversion](https://www.kaggle.com/code/inversion/squares-in-squares-per-puzzle-leaderboard?scriptVersionId=383219173), snapshot run 15 December 2026 at 12:04 UTC. The supplied notebook’s SHA-256 is `73dcdf869592673081fb502d87892945816a582dbb47b12b5d5fd7925a872ab4`. The teams and timestamps in [records.csv](../records.csv) come from this snapshot. It supplied comparison numbers, with no private team coordinate files.
- [Public coordinate compilation by prvsiyan](https://www.kaggle.com/datasets/prvsiyan/squares-verified-best-of-1105), 15 December 2026 download. ZIP SHA-256 is `974946274d32a7fa3d39c9bc69f686ed65b287afa55f1fc7da700b93971932b1`. The [selected credit rows](public-inputs.csv) retain the original compiler’s descriptions, license notes and links. “Ours” and related columns refer to that compilation’s author.
- Adaptations of that compilation, including the 303 donor excerpt and resulting 304 layout, retain [CC BY-SA 4.0](CC-BY-SA-4.0.txt). Keep the attribution chain, including the modification notes. The [Apache 2.0](Apache-2.0.txt) and [CC BY 4.0](CC-BY-4.0.txt) notices are included for source material as indicated in the case notes.
- [Kaggle’s public metric](https://www.kaggle.com/code/metric/squares-in-squares?scriptVersionId=362888901) was used locally. The extracted Python code has SHA-256 `d269f24b02d5f33fbd2149f76b83414b3b446be4d02776560e04631af3365ccf`. The archive provides a [replay wrapper](../metric/replay.py) that verifies the exact version before running it.
