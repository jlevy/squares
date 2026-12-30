# Square packing

Results on packing n unit squares in a square, where s(n) is the side of the smallest square that holds n unit squares. The repository holds candidate proofs that s(20) = 5, s(30) = 6 and s(94) = 10, exact values of s(n) for several counts, packings with a smaller side than the listed value, and raised lower bounds. The results are submitted to [the Squares Project](https://squaremath.org/).

The searches, proofs and programs were produced with AI models, which Joost de Winter prompted and steered. The text below and the folders name the models. This also holds for earlier work that the files cite under his name, such as "de Winter's verifier" or "de Winter's method". Work of other people is credited in the folders.

## Candidate proof of s(20) = 5

The folder [s20_proof](s20_proof/) holds a candidate computer-assisted proof that s(20) = 5: twenty unit squares do not fit in any square of side less than five. Start with the paper, [SquareMath-s20-proof.pdf](s20_proof/SquareMath-s20-proof.pdf). `README.md` in that folder explains how to replay the full computation (about 14 minutes on two cores). The proof and its software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter. The fresh replay and the audit were done with Claude (Anthropic).

## Candidate proof of s(30) = 6

The folder [s30_proof](s30_proof/) holds a candidate computer-assisted proof that s(30) = 6: thirty unit squares do not fit in any square of side less than six. Start with the paper, [S30-Paper.pdf](s30_proof/S30-Paper.pdf). `README.md` in that folder explains how to replay the full computation (36 minutes with 16 workers). GPT-6.3 Astra (OpenAI) did the work. Claude Opus 5.6 (Anthropic) checked it and wrote the programs in [second_check](s30_proof/second_check/). Both worked under the direction of Joost de Winter.

## Candidate proof of s(94) = 10

The folder [s94_proof](s94_proof/) holds a candidate computer-assisted proof that s(94) = 10: ninety-four unit squares do not fit in any square of side less than ten. Removing six tiles from the 10 × 10 grid gives the matching packing. Start with the five-page note, [NOTE.pdf](s94_proof/NOTE.pdf). The checker `check.py` is plain Python with no other packages and takes about two minutes. `tests/run_tests.py` confirms that twelve weakened or damaged certificates are rejected. The line weights started from the side-14 data in Poojan Vachharajani's [square-packing-proofs](https://doi.org/10.5281/zenodo.25241146) and were reoptimized for n = 94. The proof and its software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

## A short check of s(31) = 6

The equality s(31) = 6 is a result of wlo2 ([issue 1132](https://github.com/jlevy/squares/issues/1132) of the Squares Project, [wlo2/s31-exact-proof](https://github.com/wlo2/s31-exact-proof)). The folder [s31_chords_dec20](s31_chords_dec20/) holds a second computation for its lower bound. It starts from wlo2's marks and starting table and runs a different and much smaller search, which closes all 273 classes in a few minutes. Start with [README.md](s31_chords_dec20/README.md) and [PROOF.md](s31_chords_dec20/PROOF.md). The marks are Wolfram Bentz's, the set-up and the band rule are wlo2's, and the arc-pair rule comes from Mira Cult's 18-square proof. [SOURCES.md](s31_chords_dec20/SOURCES.md) gives the credit in detail. wlo2's input files are downloaded by `get_data.py` and are not stored here. The argument and its code have had no independent review yet. The check and its software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

## A lower bound for s(30)

The folder [s30_598_dec21](s30_598_dec21/) holds a computer-assisted proof that s(30) ≥ 299/50 = 5.98, up from 21011063/3564000 ≈ 5.89536 on the Squares Project on 21 December 2026. The six by six grid gives s(30) ≤ 6. The later candidate proof above closes the remaining gap. The search uses the marks of Wolfram Bentz and the cover check and starting table of wlo2, and it adapts the chord search of the s(31) check. A complete replay of all 2,751 classes takes about 20 minutes on two cores. Start with [README.md](s30_598_dec21/README.md). GPT-6.3 Astra did the work.

## Small rotations for s(30)

The folder [s30_small_rotations_dec21](s30_small_rotations_dec21/) holds two results on 30 unit squares that stay close to the board axes. If every square has a side of absolute slope at most T ≤ 1/12, the board side is at least 6 − T²/4. There is also an ε > 0 such that slopes of at most ε force a side of at least 6. The finite checks run in seconds with the Python standard library. Start with [README.md](s30_small_rotations_dec21/README.md). GPT-6.3 Astra did the work.

## A lower bound for s(29)

The folder [s29_5849_dec21](s29_5849_dec21/) holds a computer-assisted proof that s(29) > 5849/1000 = 5.849, up from 5.82124430693 on the Squares Project on 21 December 2026. The method builds on FFMeat's marks and polygon exclusions for 28 squares, and David Ellsworth's 28-square packing serves as a control. The full proof runs in about a minute. Start with [README.md](s29_5849_dec21/README.md). GPT-6.3 Astra did the work.

## Packings

Packings of n unit squares in a square, each with a smaller side than the value listed by [the Squares Project](https://squaremath.org/) on the date shown.

| n | Side, rounded up | Squares Project value | Date |
| ---: | ---: | ---: | :--- |
| [90](n90/) | 9.994038766610 | 9.998277166926 | 15 November 2026 |
| [110](n110/) | 10.994566127503 | 10.9967833966315916 | 22 December 2026 |
| [127](n127/) | 11.800793726615 | 11.8017538904864874 | 17 November 2026 |
| [132](n132/) | 11.976048383604 | 11.9856801988458088 | 11 November 2026 |
| [157](n157/) | 12.993302611344 | 13 | 11 November 2026 |
| [172](n172/) | 13.614689853284 | 13.6146898532862152 | 10 November 2026 |
| [199](n199/) | 14.614689853284 | 14.6175721735928069 | 9 November 2026 |
| [210](n210/) | 14.971210632446 | 14.9712106622156907 | 12 December 2026 |
| [211](n211/) | 14.993269684394 | 14.9935496262994211 | 18 December 2026 |
| [227](n227/) | 15.563796703670 | 15.57106781186547 | 17 October 2026 |
| [229](n229/) | 15.650174756949 | 15.65685424949238 | 17 October 2026 |
| [260](n260/) | 16.645778804182 | 16.65685424949238 | 17 October 2026 |
| [262](n262/) | 16.699693441904 | 16.70710678118655 | 16 November 2026 |
| [264](n264/) | 16.770288527716 | 16.7721683022601861 | 11 December 2026 |
| [268](n268/) | 16.870013850405 | 16.87202984908445 | 17 November 2026 |
| [270](n270/) | 16.927314216352 | 16.928148603342855 | 17 November 2026 |
| [292](n292/) | 17.590016442847 | 17.5913781454976982 | 16 November 2026 |
| [295](n295/) | 17.699693441716 | 17.70423279073603036 | 16 November 2026 |
| [297](n297/) | 17.739455558289 | 17.7404172875438019 | 14 November 2026 |
| [298](n298/) | 17.776880389306 | 17.77817459305202 | 11 December 2026 |
| [299](n299/) | 17.793636991744 | 17.801004434255294 | 18 November 2026 |
| [305](n305/) | 17.945755838742 | 17.9457623596589697 | 20 November 2026 |

The folders for n = 227, 229 and 260 hold the coordinates, an exact rational certificate, before/after figures, a proof report and three exact checkers. To check one of these packings, run `python3 -B verify_all.py` in its folder (Python 3.10 or later, standard library only). The folders for n = 132, 157, 172, 199 and 297 hold the exact rational coordinates, a figure and one exact checker (`python3 -B verify_exact.py`).

For n = 227, 229 and 260, the numerical search, rational certificate construction, checking and visualization were performed with OpenAI Codex agents under the direction of Joost de Winter. For n = 172 and 199, this work was performed with Claude (Anthropic) under the direction of Joost de Winter. For n = 132, 157 and 297, this work was performed with Claude Fable 5.2 (Anthropic) under the direction of Joost de Winter.

For n = 90, the local search was run with GPT-6.1 Sol Max (OpenAI), and the local optimization, rational certificate, checking and figures were produced with Claude Fable 5.2 (Anthropic), under the direction of Joost de Winter.

For n = 110, the search and the certificate were produced with Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter. The packing starts from the public packing of 156 squares by Doğa Özden and Mishapolk. Its side is level with the best Kaggle per-puzzle score.

For n = 127, 268, 270 and 299, the search, optimization and rational certificate were produced with GPT-6.2 Sol (OpenAI), and the repository files, checks and figure with Claude (Anthropic), under the direction of Joost de Winter. The folders name the public compilations the arrangements come from.

For n = 292, the construction and the search were run with Gemini Carbon (Google), and the checking, witness file and figure were produced with Claude Fable 5.2 (Anthropic), under the direction of Joost de Winter. The tilted ribbon of this packing extends the ribbon of David W. Cantrell's packing of 146 squares.

For n = 262 and 295, the construction, search and rational certificate were produced with Gemini Carbon (Google) under the direction of Joost de Winter.

For n = 210, the search, optimization and certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter. The folder holds the exact rational certificate, an algebraic certificate and the checkers (`python3 compare.py`).

For n = 264 and 298, the search, optimization, high-precision solution, rational certificate, repository files, checks and figure were produced with Claude Opus 5.5 (Anthropic), under the direction of Joost de Winter.

The folder [above324](above324/) holds fifteen further packings for n between 413 and 910, each with a smaller side than the best value recorded by the Squares Project on 9 November 2026. This work was performed with Claude (Anthropic) under the direction of Joost de Winter.

The folder [above324_refined](above324_refined/) holds twenty-two packings for n between 597 and 991 that refine public packings of the Kaggle competition "Squares in Squares". This work was performed with Claude (Anthropic) under the direction of Joost de Winter.

The folder [above324_from_n297](above324_from_n297/) holds packings for n = 332 and n = 409, which are the packing for n = 297 plus rows of axis-aligned squares. This work was performed with Claude Fable 5.2 (Anthropic) under the direction of Joost de Winter.

The folder [pinwheels_dec16](pinwheels_dec16/) holds exact pinwheel packings for n = 343, 421, 556, 707, 876, 937, 999 and 1000, each with a smaller side than the best value recorded by the Squares Project on 16 December 2026. The search, constructions and certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter. The pinwheel design comes from others, who are credited in the folder.

The folder [n735_n912_n978](n735_n912_n978/) holds exact packings for n = 735, 912 and 978, each with a smaller side than the best value recorded by the Squares Project on 16 December 2026. They recombine tilted sections of published packings or refine them. The search, constructions and certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter. Earlier constructions are credited in the folder.

The folder [under325_dec16](under325_dec16/) holds exact packings for n = 127, 232, 271, 306 and 308, each with a smaller side than the best value recorded by the Squares Project on 16 December 2026. The constructions rebuild the patch where two structures meet, change which edges separate a few squares, or reshape pinwheels. The search, constructions and certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter. Earlier constructions are credited in the folder.

The folder [n636](n636/) holds an exact packing for n = 636 with side 25.7274226034282102219264, below the bound 13 + 9√2 of Göbel (1979). It combines a 408-square rectangle cut from a refined 539-square packing, a 22-square corner and two grids. The search, construction and certificate were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [n497_n592](n497_n592/) holds exact packings for n = 497 and n = 592, each with a smaller side than the best value recorded by the Squares Project on 15 December 2026. The 592 packing combines two tilted sections of published packings by areebbb and avazaku, and the 497 packing refines a packing by prvsiyan. The search, constructions and certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [n678_n731](n678_n731/) holds exact packings for n = 678 and n = 731 with sides 26.523859950518 and 27.523850947699. Each is about 0.00125 below the best public coordinates of 19 December 2026 and level with the best Kaggle per-puzzle score. Both start from the public 731-square layout credited to JoeGun (jonathan1506), Malyshev Danil and Alessandro Daldossi, with three columns moved and a second tilted cluster added. The search and the certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [kaggle_level_dec17](kaggle_level_dec17/) holds exactly certified packings of 533, 544, 549, 581, 789, 847, 902 and 907 squares, each below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. The search and the certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [kaggle_level_dec21](kaggle_level_dec21/) holds exactly certified packings of 548 and 693 squares, each below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. They refine public packings in goodpjw2008's Union Register, whose credited authors did nearly all of the work. The search and the certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [kaggle_level_dec22](kaggle_level_dec22/) holds exactly certified packings of 593, 735, 924 and 925 squares, each below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. They exchange or rebuild the region that fixes the side of an earlier packing. The 735 packing improves the one in n735_n912_n978, and the other three start from public packings credited in the folder. The search and the certificates were produced with Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter.

The folder [n464_n509_n817](n464_n509_n817/) holds exactly certified packings of 464, 509 and 817 squares, each below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. The packings of 464 and 509 are pinwheels that continue those of 421 and 556 in pinwheels_dec16, and the packing of 817 refines a public packing credited in the folder. The search was done with GPT-6.3 Astra (OpenAI) and then Claude Opus 5.6 (Anthropic), which also produced the certificates, under the direction of Joost de Winter.

The folder [n861](n861/) holds an exactly certified packing of 861 squares with side 29.795414630711, below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. It starts from cosmorin's public packing. The search and the certificate were produced with Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter.

The folder [n862](n862/) holds an exactly certified packing of 862 squares with side 29.812086455883, below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. It starts from alessandrodaldossi's public packing. The search and the certificate were produced with Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter.

The folder [n932](n932/) holds an exactly certified packing of 932 squares with side 30.932447667953, below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. It starts from akibshaikh07's public packing. The search and the certificate were produced with Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter.

The folder [fourteen_packings_dec23](fourteen_packings_dec23/) holds exactly certified packings of 342, 371, 411, 417, 461, 462, 542, 605, 644, 761, 868, 903, 989 and 999 squares, each below the verified Squares Project value and the best public coordinates of 23 December 2026. The Kaggle per-puzzle leaderboard lists a shorter side at all fourteen counts. The packings start from public packings credited in the folder and from the 556 packing in pinwheels_dec16. The search and the certificates were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter, and Claude Opus 5.6 (Anthropic) checked them.

The folder [seventeen_packings_dec24](seventeen_packings_dec24/) holds exactly certified packings of 342, 370, 405, 409, 461, 553, 582, 635, 640, 643, 736, 759, 794, 918, 919, 970 and 975 squares, each below the Squares Project value and the best public coordinates of 24 December 2026. The packings of 409 and 461 equal the best Kaggle per-puzzle score. The leaderboard lists a shorter side at the other fifteen counts. The packings start from public packings and from earlier packings in this repository, all credited in the folder. Twelve were produced with GPT-6.3 Astra (OpenAI) and five with Claude Opus 5.6 (Anthropic), under the direction of Joost de Winter.

The folder [n295_dec25](n295_dec25/) holds an exact packing of 295 squares with side (17 + 13√2)/2 = 17.692388155425…, below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. All squares are parallel to the box or at 45 degrees. It replaces the packing of 16 November in [n295](n295/). Claude Opus 5.6 (Anthropic) found it under the direction of Joost de Winter.

The folder [n341](n341/) holds an exactly certified packing of 341 squares with side 18.936435544052, below the Squares Project value and the best public coordinates, and level with the best Kaggle per-puzzle score. It starts from the packing of 304 squares by Nevska (Jeoffrey Dewever). The packing was made with Gemini Neon (Google), and Claude Opus 5.6 (Anthropic) checked it, under the direction of Joost de Winter.

The folder [n704_n759_n966](n704_n759_n966/) holds exactly certified packings of 704, 759 and 966 squares, each below the Squares Project value and the best public coordinates of 25 December 2026. The Kaggle per-puzzle leaderboard lists a shorter side at all three counts. The packings start from public packings credited in the folder. The packing of 759 replaces the one in seventeen_packings_dec24. The search and the certificates were produced with Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter.

The folder [above1000](above1000/) holds packings for 2,837 counts between 1,036 and 9,928, each with a smaller side than the best public value on 17 November 2026. The search, constructions and certificates were produced with GPT-6.2 Astra (OpenAI) under the direction of Joost de Winter.

The folder [method_n132_n157](method_n132_n157/) holds the code that produced the packings for n = 132 and 157: the growth step, the optimization model, the high-precision solutions and two further checks.

## Gallery

Tilted squares are orange and upright squares are blue. Click a figure to enlarge it. The folders [above324](above324/) and [above324_refined](above324_refined/) show their 37 further packings.

Below 325 squares:

<a href="n90/n90_record.png"><img src="n90/n90_record.png" alt="Packing of 90 squares" width="120"></a>
<a href="n110/n110.png"><img src="n110/n110.png" alt="Packing of 110 squares" width="120"></a>
<a href="n127/n127_record.png"><img src="n127/n127_record.png" alt="Packing of 127 squares" width="120"></a>
<a href="n132/n132_record.png"><img src="n132/n132_record.png" alt="Packing of 132 squares" width="120"></a>
<a href="n157/n157_record.png"><img src="n157/n157_record.png" alt="Packing of 157 squares" width="120"></a>
<a href="n172/n172_record.png"><img src="n172/n172_record.png" alt="Packing of 172 squares" width="120"></a>
<a href="n199/n199_record.png"><img src="n199/n199_record.png" alt="Packing of 199 squares" width="120"></a>
<a href="n210/n210.png"><img src="n210/n210.png" alt="Packing of 210 squares" width="120"></a>
<a href="n211/n211.png"><img src="n211/n211.png" alt="Packing of 211 squares" width="120"></a>
<a href="n227/n227_record.png"><img src="n227/n227_record.png" alt="Packing of 227 squares" width="120"></a>
<a href="n229/n229_record.png"><img src="n229/n229_record.png" alt="Packing of 229 squares" width="120"></a>
<a href="n260/n260_record.png"><img src="n260/n260_record.png" alt="Packing of 260 squares" width="120"></a>
<a href="n262/n262_record.png"><img src="n262/n262_record.png" alt="Packing of 262 squares" width="120"></a>
<a href="n264/n264_record.png"><img src="n264/n264_record.png" alt="Packing of 264 squares" width="120"></a>
<a href="n268/n268_record.png"><img src="n268/n268_record.png" alt="Packing of 268 squares" width="120"></a>
<a href="n270/n270_record.png"><img src="n270/n270_record.png" alt="Packing of 270 squares" width="120"></a>
<a href="n292/n292_record.png"><img src="n292/n292_record.png" alt="Packing of 292 squares" width="120"></a>
<a href="n295_dec25/n295.png"><img src="n295_dec25/n295.png" alt="Packing of 295 squares" width="120"></a>
<a href="n297/n297_record.png"><img src="n297/n297_record.png" alt="Packing of 297 squares" width="120"></a>
<a href="n298/n298_record.png"><img src="n298/n298_record.png" alt="Packing of 298 squares" width="120"></a>
<a href="n299/n299_record.png"><img src="n299/n299_record.png" alt="Packing of 299 squares" width="120"></a>
<a href="n305/n305_record.png"><img src="n305/n305_record.png" alt="Packing of 305 squares" width="120"></a>

Above 324 squares:

<a href="above324_from_n297/figures/n332.png"><img src="above324_from_n297/figures/n332.png" alt="Packing of 332 squares" width="120"></a>
<a href="n341/n341.png"><img src="n341/n341.png" alt="Packing of 341 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n342.png"><img src="seventeen_packings_dec24/figures/n342.png" alt="Packing of 342 squares" width="120"></a>
<a href="pinwheels_dec16/figures/n343.png"><img src="pinwheels_dec16/figures/n343.png" alt="Packing of 343 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n370.png"><img src="seventeen_packings_dec24/figures/n370.png" alt="Packing of 370 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n371.png"><img src="fourteen_packings_dec23/figures/n371.png" alt="Packing of 371 squares" width="120"></a>
<a href="n373_dec16/n373.png"><img src="n373_dec16/n373.png" alt="Packing of 373 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n405.png"><img src="seventeen_packings_dec24/figures/n405.png" alt="Packing of 405 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n409.png"><img src="seventeen_packings_dec24/figures/n409.png" alt="Packing of 409 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n411.png"><img src="fourteen_packings_dec23/figures/n411.png" alt="Packing of 411 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n417.png"><img src="fourteen_packings_dec23/figures/n417.png" alt="Packing of 417 squares" width="120"></a>
<a href="pinwheels_dec16/figures/n421.png"><img src="pinwheels_dec16/figures/n421.png" alt="Packing of 421 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n461.png"><img src="seventeen_packings_dec24/figures/n461.png" alt="Packing of 461 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n462.png"><img src="fourteen_packings_dec23/figures/n462.png" alt="Packing of 462 squares" width="120"></a>
<a href="n464_n509_n817/figures/n464.png"><img src="n464_n509_n817/figures/n464.png" alt="Packing of 464 squares" width="120"></a>
<a href="n497_n592/figures/n497.png"><img src="n497_n592/figures/n497.png" alt="Packing of 497 squares" width="120"></a>
<a href="n464_n509_n817/figures/n509.png"><img src="n464_n509_n817/figures/n509.png" alt="Packing of 509 squares" width="120"></a>
<a href="kaggle_level_dec17/n533/n533.png"><img src="kaggle_level_dec17/n533/n533.png" alt="Packing of 533 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n542.png"><img src="fourteen_packings_dec23/figures/n542.png" alt="Packing of 542 squares" width="120"></a>
<a href="kaggle_level_dec17/n544/n544.png"><img src="kaggle_level_dec17/n544/n544.png" alt="Packing of 544 squares" width="120"></a>
<a href="kaggle_level_dec21/n548/n548.png"><img src="kaggle_level_dec21/n548/n548.png" alt="Packing of 548 squares" width="120"></a>
<a href="kaggle_level_dec17/n549/n549.png"><img src="kaggle_level_dec17/n549/n549.png" alt="Packing of 549 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n553.png"><img src="seventeen_packings_dec24/figures/n553.png" alt="Packing of 553 squares" width="120"></a>
<a href="pinwheels_dec16/figures/n556.png"><img src="pinwheels_dec16/figures/n556.png" alt="Packing of 556 squares" width="120"></a>
<a href="kaggle_level_dec17/n581/n581.png"><img src="kaggle_level_dec17/n581/n581.png" alt="Packing of 581 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n582.png"><img src="seventeen_packings_dec24/figures/n582.png" alt="Packing of 582 squares" width="120"></a>
<a href="n497_n592/figures/n592.png"><img src="n497_n592/figures/n592.png" alt="Packing of 592 squares" width="120"></a>
<a href="kaggle_level_dec22/figures/n593.png"><img src="kaggle_level_dec22/figures/n593.png" alt="Packing of 593 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n605.png"><img src="fourteen_packings_dec23/figures/n605.png" alt="Packing of 605 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n635.png"><img src="seventeen_packings_dec24/figures/n635.png" alt="Packing of 635 squares" width="120"></a>
<a href="n636/n636.png"><img src="n636/n636.png" alt="Packing of 636 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n640.png"><img src="seventeen_packings_dec24/figures/n640.png" alt="Packing of 640 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n643.png"><img src="seventeen_packings_dec24/figures/n643.png" alt="Packing of 643 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n644.png"><img src="fourteen_packings_dec23/figures/n644.png" alt="Packing of 644 squares" width="120"></a>
<a href="n678_n731/figures/n678.png"><img src="n678_n731/figures/n678.png" alt="Packing of 678 squares" width="120"></a>
<a href="kaggle_level_dec21/n693/n693.png"><img src="kaggle_level_dec21/n693/n693.png" alt="Packing of 693 squares" width="120"></a>
<a href="n704_n759_n966/figures/n704.png"><img src="n704_n759_n966/figures/n704.png" alt="Packing of 704 squares" width="120"></a>
<a href="pinwheels_dec16/figures/n707.png"><img src="pinwheels_dec16/figures/n707.png" alt="Packing of 707 squares" width="120"></a>
<a href="n678_n731/figures/n731.png"><img src="n678_n731/figures/n731.png" alt="Packing of 731 squares" width="120"></a>
<a href="kaggle_level_dec22/figures/n735.png"><img src="kaggle_level_dec22/figures/n735.png" alt="Packing of 735 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n736.png"><img src="seventeen_packings_dec24/figures/n736.png" alt="Packing of 736 squares" width="120"></a>
<a href="n704_n759_n966/figures/n759.png"><img src="n704_n759_n966/figures/n759.png" alt="Packing of 759 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n761.png"><img src="fourteen_packings_dec23/figures/n761.png" alt="Packing of 761 squares" width="120"></a>
<a href="kaggle_level_dec17/n789/n789.png"><img src="kaggle_level_dec17/n789/n789.png" alt="Packing of 789 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n794.png"><img src="seventeen_packings_dec24/figures/n794.png" alt="Packing of 794 squares" width="120"></a>
<a href="n464_n509_n817/figures/n817.png"><img src="n464_n509_n817/figures/n817.png" alt="Packing of 817 squares" width="120"></a>
<a href="kaggle_level_dec17/n847/n847.png"><img src="kaggle_level_dec17/n847/n847.png" alt="Packing of 847 squares" width="120"></a>
<a href="n861/n861.png"><img src="n861/n861.png" alt="Packing of 861 squares" width="120"></a>
<a href="n862/n862.png"><img src="n862/n862.png" alt="Packing of 862 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n868.png"><img src="fourteen_packings_dec23/figures/n868.png" alt="Packing of 868 squares" width="120"></a>
<a href="pinwheels_dec16/figures/n876.png"><img src="pinwheels_dec16/figures/n876.png" alt="Packing of 876 squares" width="120"></a>
<a href="kaggle_level_dec17/n902/n902.png"><img src="kaggle_level_dec17/n902/n902.png" alt="Packing of 902 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n903.png"><img src="fourteen_packings_dec23/figures/n903.png" alt="Packing of 903 squares" width="120"></a>
<a href="kaggle_level_dec17/n907/n907.png"><img src="kaggle_level_dec17/n907/n907.png" alt="Packing of 907 squares" width="120"></a>
<a href="n735_n912_n978/figures/n912.png"><img src="n735_n912_n978/figures/n912.png" alt="Packing of 912 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n918.png"><img src="seventeen_packings_dec24/figures/n918.png" alt="Packing of 918 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n919.png"><img src="seventeen_packings_dec24/figures/n919.png" alt="Packing of 919 squares" width="120"></a>
<a href="kaggle_level_dec22/figures/n924.png"><img src="kaggle_level_dec22/figures/n924.png" alt="Packing of 924 squares" width="120"></a>
<a href="kaggle_level_dec22/figures/n925.png"><img src="kaggle_level_dec22/figures/n925.png" alt="Packing of 925 squares" width="120"></a>
<a href="n932/n932.png"><img src="n932/n932.png" alt="Packing of 932 squares" width="120"></a>
<a href="pinwheels_dec16/figures/n937.png"><img src="pinwheels_dec16/figures/n937.png" alt="Packing of 937 squares" width="120"></a>
<a href="n704_n759_n966/figures/n966.png"><img src="n704_n759_n966/figures/n966.png" alt="Packing of 966 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n970.png"><img src="seventeen_packings_dec24/figures/n970.png" alt="Packing of 970 squares" width="120"></a>
<a href="seventeen_packings_dec24/figures/n975.png"><img src="seventeen_packings_dec24/figures/n975.png" alt="Packing of 975 squares" width="120"></a>
<a href="n735_n912_n978/figures/n978.png"><img src="n735_n912_n978/figures/n978.png" alt="Packing of 978 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n989.png"><img src="fourteen_packings_dec23/figures/n989.png" alt="Packing of 989 squares" width="120"></a>
<a href="fourteen_packings_dec23/figures/n999.png"><img src="fourteen_packings_dec23/figures/n999.png" alt="Packing of 999 squares" width="120"></a>
<a href="pinwheels_dec16/figures/n1000.png"><img src="pinwheels_dec16/figures/n1000.png" alt="Packing of 1000 squares" width="120"></a>

## Lower bounds

The folder [n373_dec16](n373_dec16/) holds an exactly certified packing of 373 unit squares at side 19.800019930719293, below the Squares Project value of 19.803695436 on 16 December 2026. Its two tilted blocks started from pablodiegoo's public CC0 dataset. The search and the certificate were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [lower_bounds_dec16](lower_bounds_dec16/) holds a computer-assisted proof that s(k² − 6) = k for every integer 10 ≤ k ≤ 31, which gives 21 new exact values, and raised lower bounds for all 817 counts up to 1000 whose value was open on the Squares Project on 15 December 2026. Start with its `README.md`. On Windows, `Verify-Windows.cmd` runs the full check (about 14 minutes). The full check passed natively on Windows on 16 December 2026. The proofs and software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter. The folder [s94_proof](s94_proof/) gives the case n = 94 in a short, self-contained form.

The folder [lower_bounds_dec18](lower_bounds_dec18/) holds a computer-assisted proof that s(k² − 7) = k for k = 15, 16, 17 and 18, which gives the exact values s(218) = 15, s(249) = 16, s(282) = 17 and s(317) = 18, and raised lower bounds for 205 further counts below 325. Start with [Seven-Deletions.pdf](lower_bounds_dec18/Seven-Deletions.pdf). The full check passed natively on Windows on 18 December 2026 (about 18 minutes with eight workers), and a second checker confirmed the four exact values. The proofs and software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [lower_bounds_dec19](lower_bounds_dec19/) holds a computer-assisted proof that s(k² − 7) = k for every integer 19 ≤ k ≤ 33, which gives 15 exact values from s(354) = 19 to s(1082) = 33, and raised lower bounds for 25 further counts between 30 and 833. [Lower-bounds.csv](lower_bounds_dec19/Lower-bounds.csv) lists all 40 results, and `python -B check40.py` in that folder checks the package. The full check passed on Linux on 19 December 2026. The proofs and software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [lower_bounds_dec19_area](lower_bounds_dec19_area/) raises the lower bound for 94 counts between 325 and 733, all with strict inequalities: 89 area certificates for the counts 325–350, 362–390, 401–431, 455, 628 and 731, one line certificate for 351, and four bounds that follow by removing squares (456, 629, 732 and 733). Six bounds of the previous folder (352, 353, 391, 392, 432 and 433) become strict. Together with the earlier folders this gives s(n)² > n + 49/8 for all 276 counts with 9 ≤ k ≤ 20 and k² < n ≤ (k+1)² − 7, and 27.145 < s(731) ≤ 27.523850947699. [Public-comparison.csv](lower_bounds_dec19_area/Public-comparison.csv) lists every count with its earlier public bound, and `python3 -B replay.py --jobs 8` in that folder replays all proofs. The full replay passed on Linux on 19 December 2026. The proofs and software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [eight_deletions_dec20](eight_deletions_dec20/) raises the lower bound for 14 counts after eight or nine deletions, all with strict inequalities: 112, 113, 135, 136, 160, 161, 187, 188, 316, 833, 891, 892, 952 and 953. Together with the earlier folders this gives 0 ≤ k − s(k² − 8) < 0.95/k for every k ≥ 10. Start with [SquareMath-Eight-Deletions.pdf](eight_deletions_dec20/SquareMath-Eight-Deletions.pdf), and see [bounds.csv](eight_deletions_dec20/bounds.csv) for every endpoint with its earlier value. The five largest results use Poojan Vachharajani's side-23 computation, which `get_base.py` in that folder downloads from his repository. The full replay passed on Linux on 20 December 2026. The proofs and software were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

The folder [s476_proof](s476_proof/) holds a computer-assisted proof that s(476) = 22, the case k = 22 of s(k² − 8) = k. Removing eight squares from the 22 × 22 grid gives the matching packing. The proof uses the method and the checker of asa.jp ([issue 1399](https://github.com/jlevy/squares/issues/1399)) with a new table for side 22. A faster check covers every position in under a minute on two cores. Both checks passed completely on two Linux machines on 24 December 2026. The table and the faster check were produced with GPT-6.3 Astra (OpenAI), and Claude Opus 5.6 (Anthropic) repeated the runs and tested the faster check, under the direction of Joost de Winter.

The folder [seven_lower_bounds_dec24](seven_lower_bounds_dec24/) raises the lower bound for seven counts: s(775) > 27.936310, s(832) > 28.948510, s(891) > 29.954990, s(951) > 30.918410, s(952) > 30.959440, s(1014) > 31.925360 and s(1015) > 31.962850. It also gives two general bounds for s(k² − 8 − j) from k = 30. The proof stretches a smaller board to side k and uses asa.jp's table of weights for k ≥ 26 ([issue 1399](https://github.com/jlevy/squares/issues/1399)). It builds on issue 1352, cyanseek's [issue 1379](https://github.com/jlevy/squares/issues/1379) and Tessera's [issue 1402](https://github.com/jlevy/squares/issues/1402). The new step and the note were produced with GPT-6.3 Astra (OpenAI), and Claude Opus 5.6 (Anthropic) checked the proof with separately written programs, under the direction of Joost de Winter.

The folder [three_lower_bounds_dec25](three_lower_bounds_dec25/) raises the lower bound for three counts: s(281) > 16.978210, s(315) > 17.936279 and s(316) > 17.994506. The method and the checker go back to Poojan Vachharajani, asa.jp ([issue 1399](https://github.com/jlevy/squares/issues/1399)) and Hakan Karakuş ([issue 1424](https://github.com/jlevy/squares/issues/1424)). The folder names the AI models and gives all credits. The complete check of all three bounds passed on 25 December 2026.

The folder [lower_bounds_2026_11_19](lower_bounds_2026_11_19/) holds lower bounds for 48 counts between 50 and 218, after Hiroaki Hosono's measures. `CLAIM.md` lists the claimed bounds.

The folder [lower_n108](lower_n108/) holds a lower bound for n = 108 and n = 109: s(108) >= 10.630037940829, raised from 10.62 (Hiroaki Hosono). It rescales Hosono's measure and checks it with the Squares Project verifier at 401 directions. The computation and proof were produced with GPT-6.2 Astra (OpenAI) under the direction of Joost de Winter.

The folder [lower_n20](lower_n20/) holds an earlier lower bound for n = 20: s(20) > 99/20 = 4.95. The application to twenty squares and the certificate search were produced with GPT-6.2 Astra (OpenAI), and the fresh replay and repository files with Claude (Anthropic), under the direction of Joost de Winter. The marks are those of Wolfram Bentz, and the exclusion software is by Mira Cult.

## Issue attachments

The folder [attachments](attachments/) holds the ZIP files that support issues and comments on jlevy/squares. Its `README.md` names the issue for each file.

## Licence

Files are released under the MIT licence (see `LICENSE`), except where a folder names another licence. For example, files by Hakan Karakuş are under Apache 2.0 and CC BY 4.0.
