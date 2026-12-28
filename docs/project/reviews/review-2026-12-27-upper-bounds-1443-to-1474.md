# Upper Bounds at 27 Counts in Issues #1443, #1448, #1455, #1458, #1459, #1472 and #1474: Stage 4 Dual-Route Verification

**Date:** 2026-12-27. **Subject:** seven open upper-bound issues reporting 27 exact rational packings across 26 unique counts (including $n = 304$ inside the $n \le 324$ horizon, beating standing `n-304.md` by `0.00293862`, and 26 packings across $n = 334\dots 992$). **Beads:** `think-764l`, `think-oz4f`, `think-yvvo`, `think-1img`, `think-hrj5`, `think-nwng`, `think-ms09`, `think-dx1y`, `think-752p`.

**Verdict: accepted (`V3/C3`, `S2`/`S3`).** Every one of the 27 witnesses passed both independent exact rational verification routes: Route 1 (`packing-witness verify`, `sqpack.witness`) on the `Witness/v2` file and clean-room Route 2 (`packing/resources/web/de-winter-1318-review-2026-12-17/programs/r1318_exact.py --pin`, 13/13 selftests passing, 0 Method A/B disagreements) on the integer `.pin` certificate.

## Sources & Pins

- **Issue #1443 (7 counts: `304, 334, 648, 755, 757, 929, 992`):** `Nevska-Seven-Refined.zip` fetched from GitHub attachment (referred to by #1436, 55/55 `SHA256SUMS` OK); credit to Nevska (Jeoffrey Dewever) with ChatGPT-assisted refinement at 757 and upstream Kaggle topology credits recorded in `bounds.csv`.
- **Issues #1448, #1455, #1458, #1459, #1472, #1474 (20 counts):** `JoostdeWinter/square-packing` pinned at commit `5aa5dddecc7109969c993d0b68827dca4df4d244` (MIT licence; credit Joost de Winter with upstream Kaggle credits noted per folder). Per owner decision A2 (`think-752p`, 2026-12-27), unverified Kaggle leaderboard scores without public coordinates do not block registration and are noted in prose.

## Summary of Dual-Route Verification (27/27 Passed)

Retained receipts live in [`packing/resources/web/upper-bounds-1443-1474-review-2026-12-27/`](../../../packing/resources/web/upper-bounds-1443-1474-review-2026-12-27/route2-r1318-exact-and-1449-controls.log) (`route1-sqpack-verify.log`, `route2-r1318-exact-and-1449-controls.log`, `option-d-n304.json`). Under OR-18, third-party bulk witness bytes for $n > 324$ are not retained in Git.

| Issue | $n$ | Exact certified side (`H/D`) | Pairs tested | Route 1 (`sqpack`) | Route 2 (`r1318_exact`) | Method A/B disagreements |
| --- | ---: | --- | ---: | --- | --- | ---: |
| #1443 | 304 | `17918005472825851901037404909740017218454391992834236051331483 / 10^60` (`17.918005472826`) | 46,056 | pass | pass | 0 |
| #1443 | 334 | `18784042342658865065689606411616064027706399834632317479650379 / 10^60` (`18.784042342659`) | 55,611 | pass | pass | 0 |
| #1443 | 648 | `25899637347303005095853830077755005029690729330328144319905917 / 10^60` (`25.899637347304`) | 209,628 | pass | pass | 0 |
| #1443 | 755 | `6976826617571137083025707969798794571995595799467440204619977 / 25e58` (`27.907306470285`) | 284,635 | pass | pass | 0 |
| #1443 | 757 | `27931770954392655198829720189518497232180335896003437862786033 / 10^60` (`27.931770954393`) | 286,146 | pass | pass | 0 |
| #1443 | 929 | `247200886081879156014504855860212333354182040574370737227153 / 8e57` (`30.900110760235`) | 431,056 | pass | pass | 0 |
| #1443 | 992 | Exact 173-digit fraction in `route2-r1318-exact-and-1449-controls.log` (`31.909461731573`) | 491,536 | pass | pass | 0 |
| #1448 | 341 | `591763610751613 / 31250000000000` (`18.936435544052`) | 57,970 | pass | pass | 0 |
| #1455 | 704 | `134773651051631330401 / 5000000000000000000` (`26.954730210327`) | 247,456 | pass | pass | 0 |
| #1455 | 759 | `279645108861052960527 / 10000000000000000000` (`27.964510886106`) | 287,661 | pass | pass | 0 |
| #1455 | 966 | `315626614455727012881 / 10000000000000000000` (`31.562661445573`) | 466,095 | pass | pass | 0 |
| #1458 | 378 | `79676823928851476353 / 4000000000000000000` (`19.919205982213`) | 71,253 | pass | pass | 0 |
| #1458 | 412 | `2079338309424365149881 / 100000000000000000000` (`20.793383094244`) | 84,666 | pass | pass | 0 |
| #1458 | 413 | `2081340657619241341081 / 100000000000000000000` (`20.813406576193`) | 85,078 | pass | pass | 0 |
| #1458 | 547 | `2385527483565649120579 / 100000000000000000000` (`23.855274835657`) | 149,331 | pass | pass | 0 |
| #1459 | 342 | `94811203410717554759 / 5000000000000000000` (`18.962240682144`) | 58,311 | pass | pass | 0 |
| #1459 | 457 | `218542744045727111287 / 10000000000000000000` (`21.854274404573`) | 104,196 | pass | pass | 0 |
| #1459 | 553 | `29946370357401654903 / 1250000000000000000` (`23.957096285922`) | 152,628 | pass | pass | 0 |
| #1459 | 602 | `249643243110138976053 / 10000000000000000000` (`24.964324311014`) | 180,901 | pass | pass | 0 |
| #1459 | 653 | `64934326698484121373 / 2500000000000000000` (`25.973730679394`) | 212,878 | pass | pass | 0 |
| #1459 | 802 | `35984890754832189383 / 1250000000000000000` (`28.787912603866`) | 321,201 | pass | pass | 0 |
| #1472 | 412 | `207931119589689226659 / 10000000000000000000` (`20.793111958969`) | 84,666 | pass | pass | 0 |
| #1472 | 591 | `247886632815870362167 / 10000000000000000000` (`24.788663281588`) | 174,345 | pass | pass | 0 |
| #1472 | 654 | `259861042792766505059 / 10000000000000000000` (`25.986104279277`) | 213,531 | pass | pass | 0 |
| #1472 | 746 | `138909144927653444021 / 5000000000000000000` (`27.781828985531`) | 277,885 | pass | pass | 0 |
| #1474 | 460 | `43823200092316728309 / 2000000000000000000` (`21.911600046159`) | 105,570 | pass | pass | 0 |
| #1474 | 984 | `318202928618001019549 / 10000000000000000000` (`31.820292861801`) | 483,636 | pass | pass | 0 |

## In-Horizon House Comparison at $n = 304$ (#1443)

Option-D `contraction_margin` and `measure_identity` (`option-d-n304.json`) confirm that standing `n-304.yaml` (`17.92094409334024207`) is already at exact contact (`lambda_star = 1`, `margin = 0`, binding pair `(249, 252)`), while `#1443`'s `n = 304` (`17.9180054728258519...`) is **`0.00293862`** shorter and a genuinely distinct arrangement (`nearest_centre.one_to_one = false`, `largest_move = 0.920949`, `48` tilts reversed beyond $1^\circ$).

Note on `#1472` vs `#1458` at $n = 412$: `#1472`'s `20.793111958969` improves `#1458`'s `20.793383094244` by `0.000271135`, and `#1472`'s `654` (`25.986104279277`) improves `#1390`'s `25.986122340960` by `1.806e-5`.

## Epistemic Rung

`V3/C3` on all 27 packings across the seven issues (`S3` for `#1443` including the in-horizon $n = 304$ breakthrough; `S2` for beyond-horizon upper bounds `#1448`, `#1455`, `#1458`, `#1459`, `#1472`, `#1474`), confirmed independently by `sqpack.witness` and clean-room `r1318_exact.py`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
