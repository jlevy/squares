"""Curated external resources shared by homepage cards and person profiles.

These records describe cited work, independently of each person's account links.
Only the curated byline establishes a person/resource relationship.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from typing import Any, Literal
from urllib.parse import urlsplit

from devtools.profile_links import ProfileIndex, named_profile_ids, public_index
from sqpack.contributors import record_metadata

#: The other public square-packing projects on GitHub that the research frontier cites:
#: each repository's home (a gist's, at no revision, for a source published as a gist),
#: its author as the record credits them (the GitHub handle where the record names no
#: one), and what it holds. A test holds this list to cover every source repository in
#: the source-coverage register.
OTHER_PROJECTS: tuple[tuple[str, str, str], ...] = (
    (
        "https://github.com/SidG2k1/square-packing-refinements",
        "Siddharth Gupta",
        (
            "Seventeen rational refinements of Nate Chaoweeraprasit's SQUISH packings, "
            "using Evan Daniel's optimizer; fourteen finite upper-bound improvements selected "
            "here (T-127) and three withdrawn. Exact feasibility is confirmed with "
            "independently re-implemented code; optimality is not established."
        ),
    ),
    (
        "https://github.com/ry-xu/square_packing",
        "Ryan Xu",
        (
            "Complete rational packings and an undilated radical n = 51 construction; "
            "finite feasibility is confirmed here (T-125, T-126)."
        ),
    ),
    (
        "https://github.com/ry-xu/square_packing/blob/8dc415296f697f5140caea27c7a0193d52deb4e6/square_packing_records.json",
        "Ryan Xu",
        "The complete source report retained for the rational packing comparisons.",
    ),
    (
        "https://github.com/wand125/square-packing",
        "Hiroaki Hosono",
        "Canonical certificate and checker repository; historical source pins remain valid.",
    ),
    (
        "https://github.com/wand125/square-packing-tools",
        "Hiroaki Hosono",
        (
            "Tools for Tokoharu's rectangle-density solver, and an exact point and "
            "threshold-charge row checker."
        ),
    ),
    (
        "https://github.com/lollipoll/couzo-five-exact-certificates",
        "Seth Rehwaldt",
        (
            "Rational refinements of Couzo's packings; complete finite certificates at "
            "n = 105 and 292 are replayed here (T-117)."
        ),
    ),
    (
        "https://github.com/lollipoll/certified-square-packing-68",
        "Seth Rehwaldt",
        (
            "An exact finite rational refinement of Couzo's n = 68 packing, replayed "
            "here (T-118). Its analytic root and dual programs remain outside that replay."
        ),
    ),
    (
        "https://github.com/evand/square-packing",
        "Evan Daniel",
        (
            "Exact covers settling n = 21, 32, 45 and 60, and s(k\u00b2 \u2212 3) = k for every"
            " k \u2265 6; s(k\u00b2 \u2212 4) = k awaits its replay here."
        ),
    ),
    (
        "https://github.com/squarepacker/s12-lower-bound",
        "Ryu Sungjoon",
        (
            "Evan Daniel's s(12) points rescaled and then re-weighted, the lower bound"
            " s(12) \u2265 7943/2000 for twelve squares."
        ),
    ),
    (
        "https://github.com/unnir/s12-lower-bound-3.9716",
        "unnir",
        (
            "Daniel's s(12) points dilated again, with 3,260 more and new weights: the"
            " lower bound s(12) \u2265 9929/2500 (T-274)."
        ),
    ),
    (
        "https://github.com/wand125/square-packing-bounds",
        "Hiroaki Hosono",
        "Weighted point and rectangle-density lower-bound certificates across many n.",
    ),
    (
        "https://github.com/wand125/valid7-independent-check",
        "Hiroaki Hosono",
        "A second, independent exact checker of Valid7, the finite step of s(k² \u2212 3) = k.",
    ),
    (
        "https://github.com/tokoharu/square-packing-density-bounds",
        "Tokoharu",
        "Rectangle-density lower-bound certificates.",
    ),
    (
        "https://github.com/franciscouzo/square-packing",
        "Francisco Couzo",
        (
            "Improved packings for 49 counts from n = 68 to 307. "
            "Exact rational certificates at 204 and 260 (T-223), replayed and reviewed "
            "here, supplied earlier house packings; Daniel's regularized views (T-225) "
            "have since replaced them. The earlier refinements of issue451 (T-128) and "
            "their follow-up (T-130), replayed here, have also been superseded."
        ),
    ),
    (
        "https://github.com/itsnaka/squish-certs",
        "Nate Chaoweeraprasit",
        "Exact rational certificates for SQUISH upper-bound packings.",
    ),
    (
        "https://github.com/TheSnakeFang/squarepack-certs",
        "Kevin Fang",
        (
            "Two-wedge packings of 308, 343 and 344 squares with exact certificates; the"
            " 308, below the grid, is replayed here (T-135)."
        ),
    ),
    (
        "https://github.com/TheSnakeFang/squarepack-lean",
        "Kevin Fang",
        (
            "A Lean 4 proof of Fang\u2019s Theorem 1, s(n\u00b2 \u2212 n + 1) < n for every"
            " n \u2265 15, and of the single-step bounds of his Theorem 2 (T-163); not built"
            " here."
        ),
    ),
    (
        "https://github.com/ebdeleeuw/square-packing-n70",
        "Eric Deleeuw",
        "An exact rational refinement of Ryan Xu's packing of 70 squares (T-137).",
    ),
    (
        "https://github.com/Mishapolk/square-packing-records",
        "Mishapolk",
        (
            "Decimal packings at 48 counts; exact witnesses derived here prove the printed"
            " sides at the 30 within the corpus (T-138)."
        ),
    ),
    (
        "https://github.com/Mishapolk/square-packing-records/blob/12fc46678fa8eefa3f156ff37dfffd84c8f3a580/certificates/n204.cert",
        "Mykhailo Polkovskyi",
        (
            "The lower of the two 204 certificates issue 719's release published, retained"
            " and replayed here, and the record packing at 204 (T-231)."
        ),
    ),
    (
        "https://github.com/BuddenPing/square-packing-certificates",
        "PingYou Ltd",
        (
            "Exact rational packings of 207 and 153 squares built from Ryan Xu's packing of"
            " 70, both replayed here (T-147, T-148)."
        ),
    ),
    (
        "https://github.com/dostashev/square-packing",
        "Daniil Ostashev",
        (
            "New packings of 155, 156, 175, 211, 232 and 264 squares with exact"
            " certificates and a GMP checker; all six are replayed here (T-149, T-158)."
        ),
    ),
    (
        "https://github.com/riocalle/my-repo",
        "Rio Calle",
        (
            "A decimal layout of 102 squares, another arrangement of Ryan Xu's design;"
            " certified here from the layout (T-159)."
        ),
    ),
    (
        "https://github.com/BuddenPing/squares",
        "PingYou Ltd",
        (
            "Pull request #574's tighter certificates of others' packings, recorded at 68"
            " counts and replayed at every one of them here (T-174)."
        ),
    ),
    (
        "https://github.com/bengreff/s76-certificate",
        "Benjamin Greff",
        (
            "A mixed cover of points and grid-line segments for s(76) = 9, with the run"
            " records of both checkers; reported, its census replayed in triage (T-184)."
        ),
    ),
    (
        "https://github.com/bengreff/s95-certificate",
        "Benjamin Greff",
        (
            "A mixed cover of points and grid-line segments for s(95) = 10, with the run"
            " records of both checkers; reported, both checkers replayed in triage (T-191)."
        ),
    ),
    (
        "https://github.com/moh63-dev/s44-equals-7",
        "Mohsen Khalili and Sara Gharabaghi",
        (
            "A closed mixed cover of points and grid-line segments for s(44) = 7, with the"
            " run records of both of Evan Daniel's checkers; zmx2 replayed here (T-252)."
        ),
    ),
    (
        "https://github.com/moh63-dev/k2m5-family",
        "Mohsen Khalili and Sara Gharabaghi",
        (
            "One family of measures for s(k^2 - 5) = k at every k >= 10, reduced to an"
            " 11 x 11 board, with a Tight-Tile Lemma and a Lean reduction (T-298)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s94-lower-bound",
        "Doğa Özden",
        (
            "Hosono's s(94) measure dilated onto a finer net: s(94) >= 1993/200,"
            " reported here (T-262)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s94-lower-bound-9972",
        "Doğa Özden",
        (
            "The same measure dilated onto a 4,972-direction net: s(94) >= 2493/250,"
            " reported here (T-266)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s299-upper-bound",
        "Doğa Özden",
        (
            "A further arrangement of Evan Daniel's packing, one to one with it,"
            " 1.54e-8 below it (T-263)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s204-upper-bound",
        "Doğa Özden",
        (
            "A further arrangement of Evan Daniel's packing, one to one with it,"
            " 6.48e-6 below it (T-264)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s232-upper-bound",
        "Doğa Özden",
        (
            "A further arrangement of Couzo's refinement of Chilton's packing, 2.52e-4"
            " below it (T-275)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s268-upper-bound",
        "Doğa Özden",
        (
            "A further arrangement of Evan Daniel's packing, one to one with it, 2.96e-5"
            " below it (T-276)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s299-upper-bound-17801004",
        "Doğa Özden",
        ("A further arrangement of his own packing at 299, 2.34e-4 below it (T-277)."),
    ),
    (
        "https://github.com/kenaznia-doga/s303-upper-bound",
        "Doğa Özden",
        (
            "A further arrangement of Evan Daniel's packing, one to one with it, 4.35e-5"
            " below it (T-278)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s307-upper-bound",
        "Doğa Özden",
        (
            "A further arrangement of Couzo's refinement of ntumlnoob's packing, 2.03e-5"
            " below it (T-279)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s172-upper-bound",
        "Doğa Özden",
        ("A further arrangement of Evan Daniel's packing at 172, 3.25e-3 below it (T-282)."),
    ),
    (
        "https://github.com/kenaznia-doga/s270-upper-bound",
        "Doğa Özden",
        ("A further arrangement of Evan Daniel's packing at 270, 1.36e-5 below it (T-283)."),
    ),
    (
        "https://github.com/kenaznia-doga/s199-upper-bound",
        "Doğa Özden",
        (
            "His packing at 172 with an L of 27 squares, 2.88e-3 below the record at 199"
            " (T-284)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s156-upper-bound",
        "Doğa Özden",
        ("A packing at 156 seeded from Evan Daniel's 182, 2.11e-3 below the record (T-287)."),
    ),
    (
        "https://github.com/kenaznia-doga/s180-upper-bound",
        "Doğa Özden",
        ("A packing at 180 seeded from Evan Daniel's 154, 1.38e-3 below the record (T-288)."),
    ),
    (
        "https://github.com/kenaznia-doga/s268-upper-bound-16872029849",
        "Doğa Özden",
        (
            "A packing at 268 seeded from the registry's 302, 4.40e-4 below his own"
            " T-276 (T-289)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s269-upper-bound",
        "Doğa Özden",
        ("A packing at 269 seeded from Evan Daniel's 304, 5.19e-4 below the record (T-290)."),
    ),
    (
        "https://github.com/kenaznia-doga/s179-upper-bound",
        "Doğa Özden",
        (
            "A packing at 179, a band built from the registry's 70, 2.43e-3 below the record"
            " (T-291)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s179-upper-bound-13880960371",
        "Doğa Özden",
        (
            "A further arrangement at 179 of his T-291 band, 4.07e-4 below it "
            "(T-294, the former house)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s237-upper-bound",
        "Doğa Özden",
        (
            "A packing at 237, a band built from two copies of the registry's 70, 8.80e-3"
            " below the record (T-295)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s269-upper-bound-16899469076",
        "Doğa Özden",
        (
            "A second packing at 269, a band built from tilted squares of the registry's 207"
            " and 70 and his own 179, 1.53e-3 below his first (T-296)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s269-upper-bound-1688973007",
        "Doğa Özden",
        (
            "A third packing at 269, from a column-band designer, 9.74e-3 below his second"
            " (T-297)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s228-upper-bound",
        "Doğa Özden",
        ("A packing at 228 from a column-band proposal design, 3.80e-3 below T-174 (T-300)."),
    ),
    (
        "https://github.com/kenaznia-doga/s292-upper-bound",
        "Doğa Özden",
        (
            "A packing at 292 from a column-band design re-angled segment by segment, 1.27e-3"
            " below T-146 (T-310)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s228-upper-bound-1559604311",
        "Doğa Özden",
        (
            "An exact certificate of the public Kaggle packing jazivxt published at 228,"
            " measured one to one with T-301 and 4.29e-9 below it (T-334)."
        ),
    ),
    (
        "https://github.com/kenaznia-doga/s264-upper-bound-1677216830",
        "Doğa Özden",
        (
            "An exact 264-square witness refining the packing by Tomáš Kodaj and JoeGun,"
            " 1.64e-3 below T-308 (T-343)."
        ),
    ),
    (
        "https://github.com/RobertoOno/squares-in-square",
        "Roberto Ono",
        (
            "A coding-agent harness whose run cut band periods from registered packings: 228,"
            " 4.76e-3 below T-300 (T-301), and 147, 5.81e-3 below 7 + 4√2 (T-302)."
        ),
    ),
    (
        "https://github.com/dpre4ai/n90-square-packing",
        "jazivxt",
        (
            "A packing at 90 from shifted copies of a crop of Joost de Winter's 157, the first"
            " below the grid of side 10, 1.72e-3 below it (T-303)."
        ),
    ),
    (
        "https://github.com/JonathanGun/square-packing-upper-bounds",
        "JoeGun",
        (
            "Five packings at 127, 204, 232, 264 and 305, Tomáš Kodaj's public Kaggle packings"
            " that JoeGun improved further, each a new arrangement 9.3e-4 to 9.1e-3 below its"
            " house (T-305 to T-309)."
        ),
    ),
    (
        "https://github.com/vitamoon/vitamoon",
        "Kaelan Yim",
        (
            "A further arrangement of Evan Daniel's packing, one to one with it,"
            " 1.99e-10 below it (T-265); eleven certificates beyond the case corpus,"
            " 553 to 700, below Francisco Couzo's rows; re-certifications at 130,"
            " 299 and 303, restatements under option D (T-280, T-281); and an exact"
            " compaction at 264 of Doğa Özden's T-343 packing, 5.02e-12 below it (T-346)."
        ),
    ),
    (
        "https://github.com/RobertBarnettProjects/square-packing-research",
        "Robert Barnett",
        (
            "Exact rational refinements of Ryan Xu's packings of 146 and 261 squares,"
            " replayed here (T-150)."
        ),
    ),
    (
        "https://github.com/griffcass/square-packing",
        "Griffin Casson",
        "Improved packings for n = 103, 105 and other cases.",
    ),
    (
        "https://github.com/Samanyu-dev/squares_in_squares",
        "Samanyu-dev",
        (
            "Public numerical centres and radian angles for a 109-square pinwheel. "
            "A rational derivation is verified here as T-335; its [retained packet]"
            "(https://github.com/jlevy/squares/blob/main/packing/resources/web/"
            "samanyu-n109-2026-11-07/README.md) records the source and exact checks."
        ),
    ),
    (
        "https://github.com/JoostdeWinter/square-packing-211",
        "Joost de Winter",
        "A packing of 211 squares in a square of side under 15.",
    ),
    (
        "https://github.com/JoostdeWinter/square-packing",
        "Joost de Winter",
        (
            "Exact rational certificates for 227, 229 and 260 squares, replayed and "
            "reviewed here (T-196). The house packing at 260 was replaced by T-223 on "
            "21 October; Daniel's regularized views (T-225) now supply the house "
            "packings at 227, 229 and 260. Thirty-seven certificates beyond 324 squares, "
            "from 413 to 991 (#941, #942), are replayed and reviewed here; thirty-six are "
            "dated rows beyond the case corpus, and the deletion bound at 809 waits on the "
            "owner. Pinwheel packings of 132 and 157 squares, 157 the first below the "
            "13-by-13 grid, are replayed, reviewed and adopted here (T-292, T-293). A "
            "packing of 297 squares in T-174's layout with a double step in each "
            "staircase is replayed, reviewed and adopted here (T-299), and with borders "
            "it gives rows at 332 and 409 (#979). A local-search improvement of jazivxt's "
            "packing at 90, 4.24e-3 below it, became the house as T-304. De Winter's "
            "later exact rational certificate (T-338) now supplies the house. "
            "A ribbon packing at 292 extending that of Ryan Xu's and Evan Daniel's 146, "
            "1.36e-3 below T-146 "
            "(T-311), and one band at 262 and 295, 7.41e-3 and 4.54e-3 below their houses "
            "(T-312, T-313), are replayed here. Three successive certificates at 127 of a "
            "band from an arrangement in Kaggle compilations, the lowest 9.60e-4 below "
            "T-305 (T-328 to T-330), are replayed here. The refinement at 305 of "
            "Kodaj and JoeGun\u2019s arrangement is replayed and reviewed as T-336 "
            "and now supplies the house at 305. A rational refinement at 264 (#1127 "
            "Part 2, CC BY-SA 4.0 packing data), 2.78e-9 below T-343 and 2.775e-9 "
            "below T-346, is replayed, reviewed and adopted as T-355. New arrangements "
            "at 298 and 264 descending from T-333 (#1198, MIT), 1.294e-3 below T-101 "
            "and 1.880e-3 below T-355, are replayed, reviewed and adopted as T-390. "
            "Reweighted and slit lower-bound densities at 38 (T-392, #1225), at 53, "
            "55-58, 161, 188 and 217 (T-393, #1224), and a 20-count verified-lane "
            "closure (T-396, #1222) are confirmed at V3/C3; a candidate s(20) = 5 "
            "optimality proof (#1227) is recorded at V0/C1 pending W1-W4 (T-397). "
            "Rational refinements at 210 (T-398, #1214), 261 (T-400, #1223) and 303 "
            "(T-401, #1223), a new arrangement at 199 (T-399, #1218), and local "
            "minimality certificates for 22 algebraic packings with an explicit box at "
            "206 (T-402, #1223) are confirmed at V3/C3. A unified suite of 219 direct "
            "whole-board measure certificates and one deletion transfer raises all 220 "
            "remaining non-reported-proved open lower bounds below 325 at V3/C3 "
            "(T-403, #1246). Exact minimal side polynomials and full symmetric Galois "
            "groups S_d are recorded for 206 and 292 at V3/C2 (T-410, T-412, #1247) and "
            "at V3/C1 pending Linux/GCC replay for 240 (T-411, #1247) and 71, 273, 304 "
            "and earlier 308 (T-413 to T-416, #1248). Six further upper-bound houses at "
            "127, 232, 271, 306, 308 (T-430 to T-434, #1277) and 211 (T-435, #1326) are "
            "confirmed at V3/C3 and adopted with strong-generator regularized views. Exact "
            "optimality s(k^2 - 7) = k for 15 <= k <= 33 (T-439, T-442; #1325, #1330), "
            "205 and 25 lower bounds (T-440, T-441), and 94 raised strict beyond-horizon "
            "lower bounds across 325 to 733 with 6 strictness upgrades and s(n)^2 > n + "
            "49/8 through k = 20 (T-454, #1344) are confirmed at V3/C3. Nine further "
            "strict frontier lower bounds at 112 to 188 and 316 (T-457, #1351) are "
            "confirmed at V3/C3, and the uniform eight-deletion family k - s(k^2 - 8) < "
            "0.95/k for all k >= 10 with five beyond-horizon bounds at 833 to 953 "
            "(T-458, #1352) is confirmed at V3/C2. A fast MIT-licensed chord-branching "
            "and arc-pair alternative verifier (s31_chords_dec20/, 0.11 CPU-h fast / "
            "0.21 CPU-h UBSan, 127,123 end states, zero Mira-Cult dependency) confirms "
            "wlo2's s(31) = 6 optimality theorem at V3/C3 (T-382) alongside companion "
            "audit T-459 (#1355). A new bent-band packing at 110 (T-460, #1372, adopted "
            "as house) and the 32-mark transpose-pocket lower bound s(29) > 5849/1000 = "
            "5.849 (T-461, #1363) are confirmed at V3/C3. Exact side descriptions and "
            "local-minimality proofs for the last 30 counts below 325 (T-463, #1385) "
            "are confirmed at V3/C3, and the computer-assisted optimality proof s(30) = 6 "
            "(s30_proof/, T-464, #1368) is audited and replayed in full at V3/C2."
        ),
    ),
    (
        "https://github.com/cyanseek/square-contraction-bounds",
        "cyanseek",
        (
            "Six strict beyond-horizon lower bounds at 832, 833, 891, 892, 952, and 953 "
            "and a wider uniform k >= 32 contraction range for s(k^2 - d) building on "
            "Vachharajani's T-443 periodic measure and de Winter's T-458 contraction "
            "inequality (T-462, #1379, confirmed at V3/C2, MIT licence)."
        ),
    ),
    (
        "https://github.com/JoostdeWinter/joostdewinter.github.io",
        "Joost de Winter",
        (
            "Nineteen exact rational certificates beyond 324 squares, at 464 and from 509"
            " to 1568 below the integer grid (#666); the eleven at or below 1024 are"
            " replayed here as dated rows beyond the case corpus."
        ),
    ),
    (
        "https://github.com/Queuingtheorydotcom/11SquaresOptimal",
        "Manasseh Ahmed",
        "A computer-assisted proof that Trump's packing of eleven squares is optimal.",
    ),
    (
        "https://github.com/Queuingtheorydotcom/11SquaresFormalized",
        "Manasseh Ahmed et al.",
        "A Lean 4 formalization of that proof, trusting Lean's compiler for its certificates.",
    ),
    (
        "https://github.com/Queuingtheorydotcom/Jatloe12SquaresFormalized",
        "Jatloe, Gurevitch, Lewis, Ahmed",
        "A Lean 4 proof of s(12) = 4, trusting Lean's compiler for its certificates.",
    ),
    (
        "https://github.com/Kleddamag/11-squares-certified-bound",
        "Marc Leonard Overbeck",
        "A certified lower bound for eleven squares.",
    ),
    (
        "https://github.com/Esummins/packing",
        "E. Summins",
        (
            "The n = 11 lab's simple-square stratification series, with a replay of "
            "Overbeck's eleven-square certificate."
        ),
    ),
    (
        "https://github.com/chelokot/square-packing-archive",
        "chelokot",
        "A counterexample to Nagamochi's scoring lemma, and a Lean proof that s(k^2 - 2) = k.",
    ),
    (
        "https://github.com/Kleddamag/17-squares-certified-bound",
        "Marc Leonard Overbeck",
        "Certified lower bounds for seventeen squares.",
    ),
    (
        "https://github.com/Kleddamag/the-seventeenth-square-candidate",
        "Marc Leonard Overbeck",
        "A candidate proof that Bidwell's packing of seventeen squares is optimal.",
    ),
    (
        "https://github.com/ofitzharding/sq17-lean",
        "Oscar Fitzharding",
        (
            "A Lean 4 proof that Bidwell's packing of seventeen squares is optimal, "
            "trusting Lean's compiler for its certificates."
        ),
    ),
    (
        "https://github.com/ofitzharding/sq19",
        "Oscar Fitzharding",
        (
            "A Lean 4 proof that Wainwright's packing of nineteen squares is optimal, "
            "trusting Lean's compiler for its certificates."
        ),
    ),
    (
        "https://github.com/Guzhou0806/n17-square-packing",
        "Guzhou0806",
        "Strict lower bounds for seventeen squares.",
    ),
    (
        "https://github.com/Guzhou0806/n40-square-packing",
        "Guzhou0806",
        "Strict lower bounds for forty squares, on densities grown from Hosono's.",
    ),
    (
        "https://github.com/DRMacIver/square-packing-research",
        "David R. MacIver",
        "A lower bound for seventeen squares, with its paper and a Lean check.",
    ),
    (
        "https://github.com/ahyangyi/17squares",
        "ahyangyi",
        "A lower-bound proof for seventeen squares.",
    ),
    (
        "https://github.com/anabologyco-maker/square17-lower-bound",
        "anabologyco-maker",
        "A weighted fractional lower bound for seventeen squares.",
    ),
    (
        "https://github.com/BalthasarStrauss/Squares-packing_S-29-_New-Record",
        "Thomas Schadt",
        "A record packing of 29 squares.",
    ),
    (
        "https://gist.github.com/amundsk/78f9f0e7b4669f2f509a281845081768",
        "Amund Kristiansen",
        (
            "An exact certificate for 303 squares, another arrangement of Evan Daniel's"
            " packing found from it, replayed and reviewed here (T-239)."
        ),
    ),
    (
        "https://gist.github.com/amundsk/e4df936fb09c68446598d4c8309d0166",
        "Amund Kristiansen",
        (
            "Exact certificates for fourteen counts from 334 to 504, each, the author says,"
            " found from the packing at the count in Francisco Couzo's 964ee2b index (#763);"
            " twelve are rows beyond the corpus."
        ),
    ),
    (
        "https://gist.github.com/amundsk/18ada41ec384b6ff2c96f58b7ce7d1a6",
        "Amund Kristiansen",
        (
            "An exact certificate at 344, beyond the corpus, of the 307 record design"
            " stretched one step, the author says (#819); the row at the count."
        ),
    ),
    (
        "https://github.com/zengxiaohan66-ui/square-packing-18-case-exclusion",
        "zengxiaohan66-ui",
        (
            "A written proof that 18 squares with 16 parallel to the container and two"
            " tilted by at least 36° need side at least 603/125: a case exclusion, not a"
            " bound on s(18) (T-345)."
        ),
    ),
    (
        "https://github.com/zengxiaohan33/n18-bc-transverse-exclusion",
        "zengxiaohan66-ui",
        (
            "A restricted local branch exclusion at n = 18 and fixed side 4.82287 under"
            " 14 marked parallel squares, fixed +-0.20 tilted boxes, and transverse B/C"
            " normal separation: a case exclusion, not a bound on s(18) (T-356)."
        ),
    ),
    (
        "https://github.com/zengxiaohan33/n18-at-least-four-tilted",
        "zengxiaohan66-ui",
        (
            "A computational case exclusion at n = 18 showing side <= 4.82288 requires"
            " at least four tilted squares across 574 CP-SAT subproblems: a case"
            " exclusion, not a bound on s(18) (T-358)."
        ),
    ),
    (
        "https://github.com/ArabesE/unit-square-packing-palomar",
        "Huilong Bian",
        (
            "A Palomar-registered Lean 4.35 formalization of W(L) \u2265 c_\u03b4 L^(5/9)"
            " for bounded-away-from-integer sides (PALOMAR-2026-11-29-000043, Hexagon"
            " 2611.01326v1; AI-generated with Codex GPT-6.2 Astra, no human author claimed"
            " on Hexagon), recorded in the asymptotic waste register at V3/C1 pending local"
            " Lean 4.35 replay (#1143)."
        ),
    ),
    (
        "https://github.com/wlo2/s31-lower-bound-5978",
        "wlo2",
        (
            "Hiroaki Hosono's mixed_n31_L59775 measure dilated by 11956/11955 onto a"
            " 5,925-direction declared net with an enlarged core: s(31) ≥ 2989/500 ="
            " 5.978 (T-366)."
        ),
    ),
    (
        "https://github.com/wlo2/s27-exact-proof",
        "wlo2",
        (
            "Exact optimality proof s(27) = 5 + \u221a2/2 extending Michael Lingzhi Li's"
            " 32-mark method with a nine-square G\u00f6bel endpoint lemma; complete C++"
            " replay passed here (T-367)."
        ),
    ),
    (
        "https://github.com/wlo2/s31-exact-proof",
        "wlo2",
        (
            "Confirmed computer-assisted optimality proof s(31) = 6 via Bentz's 33-mark"
            " cover, 273 mirror orbits, an 8.98-million-leaf C++ tree search, and a"
            " conditional Lean 4.36.0 assembly; confirmed at V3/C3 closing n = 31"
            " (T-382), with fast chord-branching alternative verification and audit by"
            " Joost de Winter (T-459, #1355)."
        ),
    ),
    (
        "https://github.com/Mira-Cult/math",
        "Mira Cult",
        (
            "Confirmed computer-assisted optimality proof s(18) = (7 + \u221a7)/2 via a"
            " 21-mark cover, 187 orbits, 428 terminal regions, and an exact six-tilt"
            " Q(\u221a7) packing; unlicensed, pinned by digest and confirmed at V3/C3"
            " closing n = 18 (T-383), with third-party replay and audit by Gold14526"
            " (T-455, #1348)."
        ),
    ),
    (
        "https://github.com/MichaelLLi/packing-26-unit-squares",
        "Michael Lingzhi Li",
        (
            "Reported computer-assisted optimality proof s(26) = (7 + 3\u221a2)/2 and"
            " nested strict lower bounds via a 30-mark cover, 13,755 orbits, GMP proof"
            " trees, and Lean 4.36.0; board 1113/200 (s(26) > 5.565) is replayed in full"
            " at V3/C3 (T-391), while the optimality claim remains recorded at V0/C1"
            " (T-384)."
        ),
    ),
    (
        "https://github.com/hol-light-family/SquarePacking",
        "Juneyoung Lee",
        (
            "Reported pure-kernel HOL Light formalizations of s(12) = 4 (T-245),"
            " s(5) = 2 + \u221a2/2 (T-237), and s(10) = 3 + \u221a2/2 (repairing"
            " Stromquist 2003 Steps 3\u20134); unlicensed, pinned by digest only at"
            " V0/C1 (T-385)."
        ),
    ),
    (
        "https://github.com/Hakkush-07/square-packing",
        "Hakan Karaku\u015f",
        (
            "Lean 4 formalization of T-083/T-084 (T-386); half-integer lower bounds"
            " (T-395); s(75) = 9 (T-424), uniform rectangle bound (T-427); and"
            " s(k\u00b2 \u2212 7) = k for 11 \u2264 k \u2264 14 (T-437) plus four"
            " lower bounds (T-438)."
        ),
    ),
    (
        "https://github.com/pj-mathematician/square-packing-proofs",
        "Poojan Vachharajani",
        (
            "s(190) = 14 (T-421); s(k\u00b2 \u2212 6) = k (T-428);"
            " s(k\u00b2 \u2212 7) = k for k \u2265 22 (T-443, T-444);"
            " reported Lean 4 proofs of s(38) = 6 + \u221a2/2 (T-466, V0/C1) and"
            " s(317) = 18, s(477) = 22, k\u00b2 \u2212 5, k\u00b2 \u2212 7 (T-467, V0/C1)."
        ),
    ),
    (
        "https://github.com/FFMeat/packing-28-unit-squares",
        "FFMeat",
        "Reported Lean 4 proof of s(28) optimality (T-465, V0/C1, #1357).",
    ),
    (
        "https://github.com/ybkim95/squares-lower-bounds",
        "Yubin Kim",
        "Reported lower bounds at n = 29, 41, 42 (T-468, V0/C1, #1373).",
    ),
    (
        "https://github.com/migaelstrydom/s19-square-packing",
        "Migael Strydom",
        "Optimality proof s(19) = 3 + 4\u221a2/3 (T-436, V3/C3, #1329).",
    ),
    (
        "https://github.com/ViktorBystrov72/math",
        "Viktor Bystrov",
        (
            "Reported kernel-only Lean 4.36.0 proof of s(18) = (7 + \u221a7)/2"
            " (T-451, V0/C1, #1293)."
        ),
    ),
    (
        "https://github.com/davidpark7500-code/frontier-square-packing",
        "David Park, Joost de Winter",
        (
            "Necessary condition for s(30) < 6 requiring at least 13 near-wall centers"
            " (T-453, V3/C3, #1328)."
        ),
    ),
    (
        "https://github.com/ender-bailey/square-packing-results",
        "Ender Bailey",
        (
            "Exact rational packing and kernel-checked Lean 4 formalization for s(72) below "
            "the grid (T-532, T-536, V3/C3, #1467), plus lean-general and lean-42."
        ),
    ),
    (
        "https://github.com/Kleddamag/seventeen-squares-lean",
        "Marc Leonard Overbeck",
        (
            "Kernel-checked Lean 4 formalization without native_decide of s(17) optimality and "
            "the 6-DOF optimal-packing family allBest (T-537, V3/C3, #1464)."
        ),
    ),
    (
        "https://github.com/Kleddamag/nineteen-squares-lean",
        "Marc Leonard Overbeck",
        (
            "Kernel-checked Lean 4 formalization without native_decide of s(19) = 3 + 4√2/3 "
            "and coordinate-free Euclidean isometry equivalence (T-538, V3/C3, #1465)."
        ),
    ),
    (
        "https://github.com/asa20261224/squares-k2-minus-8",
        "asa.jp",
        (
            "Lean 4.37.1 proof of s(k^2 - 8) = k for every k >= 24 and exact C checker "
            "(T-540, V3/C2, #1399)."
        ),
    ),
    (
        "https://github.com/asa20261224/squares-k2-minus-9",
        "asa.jp",
        (
            "Reported Lean 4.37.1 proof of s(k^2 - 9) = k for k >= 32 and single-measure "
            "cover limits (T-548, T-549, V0/C0, #1450)."
        ),
    ),
    (
        "https://github.com/asa20261224/squares-k2-minus-10",
        "asa.jp",
        (
            "Reported Lean 4.37.1 proof of s(k^2 - 10) = k for every k >= 42 "
            "(T-555, V0/C1, think-fzru)."
        ),
    ),
    (
        "https://github.com/FFMeat/packing-40-unit-squares",
        "FFMeat",
        (
            "Reported Lean 4 optimality proof for Göbel's 40-square packing "
            "s(40) = 4 + 2√2 (T-551, V0/C0, #1462)."
        ),
    ),
    (
        "https://github.com/FFMeat/packing-29-unit-squares",
        "FFMeat",
        (
            "Reported Lean 4 optimality proof for the known 29-square packing "
            "(T-552, V0/C0, #1463)."
        ),
    ),
    (
        "https://github.com/cubres/unit-square-certificates",
        "prvsiyan (filed by cubres)",
        (
            "Exact rational unit-square packing certificates across n = 461..986 "
            "(T-561, T-564, V3/C3, #1369, #1390)."
        ),
    ),
)

#: David Ellsworth's Squares in Squares catalogue, the record's `[Kingbird]`.
KINGBIRD = "https://kingbird.myphotos.cc/packing/squares_in_squares.html"

#: The catalogues of the record packings, which lead the Other Square Packing
#: Projects section in this order, ahead of the ranked cards (the owner, 2026-10-05,
#: `think-lvhh`): each one's address, its name, its maintainer as the record credits
#: them, and what it holds. Ellsworth's catalogue is the baseline of every upper bound
#: (`kingbird-current` in the source-coverage register). Erich Friedman's original page
#: is the one the catalogue's header credits, at the archived address that header links
#: (`resources/web/kingbird-squares-in-squares.md`). Evan Daniel's atlas is the
#: bibliography's `[evand square packing atlas 2026-10-04]`.
CATALOGUE_SITES: tuple[tuple[str, str, str, str], ...] = (
    (
        KINGBIRD,
        "Squares in Squares",
        "David Ellsworth after Erich Friedman",
        (
            "The catalogue of record packings, with their exact sides and histories: the"
            " baseline of every upper bound here."
        ),
    ),
    (
        "https://web.archive.org/web/20230530194618/https://erich-friedman.github.io/packing/squinsqu/",
        "Erich\u2019s Packing Center",
        "Erich Friedman",
        (
            "The original Squares in Squares page, as archived on 30 May 2023, which"
            " Ellsworth\u2019s catalogue continues."
        ),
    ),
    (
        "https://evand.github.io/square-packing/",
        "Square Packing Atlas",
        "Evan Daniel",
        (
            "Every record packing drawn beside the proven floor beneath it, with a page of"
            " open problems."
        ),
    ),
)

#: Other cited result pages, including first-party GitHub issue reports, ranked with the
#: projects on GitHub: each one's address, its name (a post's is its title, as the post
#: gives it), its author as the record credits them, and what it holds. They are the
#: source-coverage register's three sources off GitHub that are not a catalogue,
#: UnitSquare's release and Wang and Li's and Fang's Zenodo records, and the two posts behind
#: Burns's and Massaccesi's n = 17 bound, whose key the register credits with T-015 and
#: T-016 and the case records cite, among others. An archive attached to an issue is cited
#: at the issue's address (#686, #1271), and a comment at its own; the Kaggle datasets are
#: cited at the versions read, #1488's two (T-581, T-582) and goodpjw2008's versions 234
#: and 245 of #1358 and #1362 (T-600, T-601). A test holds every source the coverage
#: register reviews to a card, here or in `OTHER_PROJECTS`, and every address here and in
#: `CATALOGUE_SITES` to one the record cites.
OTHER_SITES: tuple[tuple[str, str, str, str], ...] = (
    (
        "https://github.com/jlevy/squares/issues/1062",
        "Exact Rational Certificate at 232 Squares",
        "Joost de Winter",
        "The certificate adopted as T-340, from the packing lineage of Tomáš Kodaj and JoeGun.",
    ),
    (
        "https://github.com/jlevy/squares/issues/401#issuecomment-6031977107",
        "SQUISH Packing of 153 Squares",
        "Nate Chaoweeraprasit",
        "The supplemental rational certificate submitted with the SQUISH packings.",
    ),
    (
        "https://github.com/jlevy/squares/issues/401#issuecomment-6043191866",
        "SQUISH dated source follow-up",
        "Nate Chaoweeraprasit",
        (
            "Dated SQUISH update, including a pinned copy of the original rational "
            "n153 certificate."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/686",
        "100 Certified Larger-Count Square Packings",
        "Darius Muglich",
        (
            "Exact rational upper-bound certificates for n = 328 to 998, in an archive"
            " attached to the issue."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1271",
        "Issue #1271: eight refined Kaggle layouts, 328 to 971",
        "Alex Chilton and Evgen Dvorkin",
        (
            "Public layouts from Chilton\u2019s Squares in Squares Starter Kit and"
            " Dvorkin\u2019s Packing Atlas, lightly refined to exact rational upper bounds in"
            " an archive attached to the issue; verified here at V3/C3 (T-595)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/804",
        "Exact Sides of Five Record Packings",
        "Hyukdong Kim",
        (
            "Minimal polynomials of the record sides at n = 88, 126, 172, 199 and 263,"
            " found numerically, in an archive attached to the issue."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/804#issuecomment-6397593690",
        "Exact Side of the Record Packing at 297",
        "Hyukdong Kim",
        (
            "The degree-21 minimal polynomial of the record side at n = 297, with an exact"
            " configuration attached."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/997#issuecomment-7058975230",
        "Rational Refinement at 90 Squares",
        "Joost de Winter",
        "An exact rational refinement of jazivxt's packing at 90 (T-338).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1281#issuecomment-7871217841",
        "Issue #1281: refined Kaggle layouts at 805, 911 and 980",
        "goodpjw2008",
        (
            "Light exact rational refinements of public layouts, with the per-count credits of"
            " goodpjw2008\u2019s Union and Register Packings; his refinements are MIT, the"
            " layouts keep their authors\u2019 terms. Verified here at V3/C3 (T-597),"
            " superseded at 911."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/959#issuecomment-7050119161",
        "Algebraic Certificate for 179 Squares",
        "Joost de Winter",
        "An exact certificate of Doğa Özden's construction at L70 + 5 (T-339).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1037",
        "Exact Certificates for Seven GeiserX Packings",
        "Joost de Winter",
        (
            "Rational certificates for Sergio Fernández Rubio's packings, with "
            "quadratic certificates at 202 and 263 (T-344) and a degree-70 algebraic "
            "certificate at 297 (T-370)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1038#issuecomment-7046716722",
        "Exact Degree-Seven 228-Square Certificate",
        "Joost de Winter",
        "Degree-seven algebraic certificate for n = 228 (T-368).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1040",
        "GeiserX's public 259-square packing is below the register (pointer)",
        "Joost de Winter",
        (
            "Sergio Fernández Rubio's tilted-band construction, with Joost de Winter's "
            "verified rational refinement."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1039",
        "Issue #1039 Lower Bounds (19 to 148)",
        "Joost de Winter",
        "56 reweighted lower bounds replayed here (T-372; n = 19 current).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1041",
        "Issue #1041 Octagon Bounds (50 to 137)",
        "Joost de Winter",
        "34 standalone octagon-gram lower bounds replayed here (T-373).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1042",
        "Issue #1042 Non-T-180 Lower Bounds",
        "Joost de Winter",
        "50 non-T-180 lower bounds replayed here (T-374; 61 T-180 held).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1060",
        "Issue #1060 Lower Bounds (26 to 318)",
        "Joost de Winter",
        "95 active lower bounds replayed here (T-375; 62 rows held).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1061",
        "Exact Number-Field Constructions (109 to 295)",
        "Joost de Winter",
        "Eleven irreducible realizations and three side identities (T-371).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1063",
        "13 Supplementary Exact Rational Enclosures",
        "Joost de Winter",
        "Thirteen rational enclosures for n = 105 to 308 (T-369).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1116",
        "Derived Rational Lower Bounds (n = 110\u2013112, 122\u2013126)",
        "Jiahao He",
        "Eight derived lower bounds from T-327 and T-179 (T-365).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1226",
        "Lower Bound for 30 Squares (s(30) > 7369/1250)",
        "David Park",
        "Exact rational certificate for s(30) > 5.8952, verified clean-room (T-394).",
    ),
    (
        "https://sam-burns.com/posts/proposing-better-lower-bound-for-n17-square-packing/",
        "Proposing a Better Lower Bound for n = 17 Square Packing",
        "Sam Burns",
        (
            "A weighted certificate for s(17) \u2265 4.4811, the method Massaccesi\u2019s"
            " bound builds on."
        ),
    ),
    (
        "https://gus-massa.blogspot.com/2026/08/another-better-lower-bound-for-n17.html",
        "Another Better Lower Bound for n = 17 Square Packing",
        "Gustavo Massaccesi",
        "s(17) \u2265 4.5058, by linear programming on Burns\u2019s certificate architecture.",
    ),
    (
        "https://doi.org/10.5281/zenodo.23038546",
        "Zenodo 23038546",
        "Ke Wang and Can Li",
        (
            "An exact lower bound for eleven squares, a reweighting of Overbeck\u2019s"
            " certificate."
        ),
    ),
    (
        "https://doi.org/10.5281/zenodo.23463481",
        "Zenodo 23463481",
        "Kevin Fang",
        (
            "The note, draft v0.9, with the proof of Fang\u2019s Theorems 1 and 2 on n\u00b2"
            " \u2212 n + 1 squares below side n (T-163)."
        ),
    ),
    (
        "https://arxiv.org/abs/2609.37410",
        "arXiv 2609.37410",
        "Hakan Karaku\u015f",
        (
            "A counterexample to Nagamochi\u2019s scoring lemma, and a strip-measure lower"
            " bound for every nonsquare count from eight."
        ),
    ),
    (
        "https://hmbelvedere.com/",
        "UnitSquare",
        "the UnitSquare Project",
        (
            "Results Release 1, reported packings for six counts from n = 68 to 131, each"
            " since superseded."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1253",
        "Issue #1253: s(17) = Bidwell\u2019s side and a closed six-ball of optimal packings",
        "DrTorkal",
        (
            "Global optimality s(17) = L closing open case n = 17 (T-417), exact closed"
            " six-ball D^6 classification of optimal packings (T-418), 560(S \u2212 L)"
            " steep-tilt stability and exchange barrier past 4.676 (T-419), and"
            " Gal(S/Q) = S_18 (T-420), all independently confirmed clean-room (V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1260",
        "Issue #1260: s(28) > 35913/6250 and local isolation of Ellsworth\u2019s packing",
        "Gold14526",
        (
            "Strict lower bound s(28) > 35913/6250 = 5.74608 via a D4-symmetric rectangle"
            " measure (T-422) and simultaneous-motion local isolation of Ellsworth\u2019s"
            " n = 28 packing across five neighbourhoods (T-423), both independently"
            " confirmed clean-room (V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1286",
        "Issue #1286: s(38) bound and G\u00f6bel staircase",
        "Gold14526",
        (
            "s(38) > 6.580002039 (T-449) and restricted staircase threshold"
            " 6 + 1/\u221a2 (T-450, V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1287",
        "Issue #1287: s(18) > 963/200 and s(19) > 4883/1000",
        "Gold14526",
        (
            "21-mark exclusion lower bounds at n = 18 (4.815, superseded by T-383)"
            " and n = 19 (4.883, superseded by T-436; T-445, V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1314",
        "Issue #1314: n = 28 bound, stability, exclusion",
        "Gold14526",
        (
            "s(28) > 5.74670 (T-446), 7/16 centre stability (T-447), and"
            " 25-parallel exclusion (T-448)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1348",
        "Issue #1348: s(18) = (7 + \u221a7)/2 third-party replay and audit",
        "Gold14526",
        (
            "Full third-party replay of T-383 (10/10 ordered verdict SHA-256 parity),"
            " 428-terminal rational domain-coverage audit, Z[\u221a7] eight-tilt check,"
            " and 185/187-orbit UBSan alternate-chart exclusion (T-455, V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1350",
        "Issue #1350: T-180 fast alternative verification and audit",
        "Joost de Winter",
        (
            "Fast C++17+GMP finite-contact and Bernstein alternative verification of"
            " Hiroaki Hosono's closed-form lower bound T-180 (all 34 families and 136"
            " records / 187,183,108 original leaves in 0.11 CPU-h fast / 1.51 CPU-h UBSan,"
            " promoting T-180 to V3/C3 alongside companion audit T-456, MIT licence)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1351",
        "Issue #1351: nine strict lower bounds",
        "Joost de Winter",
        "Area bounds at 112 to 188 and s(316) > 17.975 (T-457, V3/C3).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1352",
        "Issue #1352: eight-deletion shrinkage family",
        "Joost de Winter",
        "s(k^2 - 8) > k - 0.95/k for k >= 10 and 833 to 953 (T-458, V3/C2).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1355",
        "Issue #1355: s(31) = 6 fast chord-branching verification and audit",
        "Joost de Winter",
        (
            "MIT-licensed chord-branching and arc-pair alternative verification of"
            " wlo2's s(31) = 6 across all 273 classes (127,123 end states, 0.11 CPU-h"
            " fast / 0.21 CPU-h UBSan, 10/10 cross-platform parity, zero Mira-Cult"
            " dependency), promoting T-382 to V3/C3 alongside companion audit T-459."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1363",
        "Issue #1363: s(29) > 5849/1000 = 5.849 lower bound",
        "Joost de Winter",
        "32-mark transpose-pocket cover and 1,255-class exclusion at n = 29 (T-461, V3/C3).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1372",
        "Issue #1372: n = 110 bent-band packing",
        "Joost de Winter",
        (
            "Exact rational upper bound s(110) <= 10.994566127503, 2.22e-3 below T-174 "
            "(T-460, V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1379",
        "Issue #1379: six contraction bounds (832 to 953) and wider k >= 32 range",
        "cyanseek",
        (
            "Six strict lower bounds at 832 to 953 and wider k^2 - d contraction range "
            "after de Winter and Vachharajani (T-462, V3/C2)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1357",
        "Issue #1357: Lean 4 s(28) proof",
        "FFMeat",
        "Reported Lean 4 optimality proof for Ellsworth's 28-square packing (T-465, V0/C1).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1361",
        "Issue #1361: T-121..T-123 exact replay",
        "Joost de Winter",
        "Exact algebraic replay promoting T-121..T-123 to V3/C3 (Couzo and Daniel).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1368",
        "Issue #1368: audited s(30) = 6 proof",
        "Joost de Winter",
        "2,751-class replay and line-by-line audit of s(30) = 6 (T-464, V3/C2).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1373",
        "Issue #1373: n = 29, 41, 42 lower bounds",
        "Yubin Kim",
        "Reported mark-cover lower bounds at 29, 41, and 42 (T-468, V0/C1).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1375",
        "Issue #1375: Lean 4 s(38) and families",
        "Poojan Vachharajani",
        "Reported Lean 4 proofs for s(38) and k^2 - 5, k^2 - 7 families (T-466, T-467).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1385",
        "Issue #1385: 30 exact sides below 325",
        "Joost de Winter",
        "Krawczyk exact sides and local minimality for 30 counts below 325 (T-463, V3/C3).",
    ),
    (
        "https://github.com/jlevy/squares/issues/1467",
        "Issue #1467: n = 72 packing below the grid",
        "Ender Bailey",
        (
            "Exact rational upper bound s(72) <= 8.999562863581, 4.37e-4 below the 9 x 9 grid "
            "(T-532, T-536, V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1440",
        "Issue #1440: n = 5 global uniqueness",
        "Mohsen Karimi",
        (
            "Global uniqueness of Göbel's optimal five-square packing at s(5) = 2 + 1/√2 "
            "via central disk and quadrant pigeonhole (T-539, V3/C2)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1453",
        "Issue #1453: strict lower bounds at n = 281, 315, 316",
        "Joost de Winter",
        (
            "Exact-integer rational-board area-and-line cover lower bounds at n = 281, 315, "
            "and 316 (T-535, V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1454",
        "Issue #1454: eight lower bounds at n = 52..90",
        "Joost de Winter",
        (
            "Symmetric 1D line-segment measure lower bounds raising n = 52, 53, 54, 56, 73, "
            "88, 89, and 90 (T-534, V3/C3)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1402",
        "Issue #1402: contraction bounds 1012..1015",
        "Tessera",
        (
            "Four strict lower bounds at n = 1012..1015 and sharper k >= 42 contraction "
            "budgets unconditional on #1399 (T-544, V3/C2)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1405",
        "Issue #1405: exact value s(521) = 23",
        "Tessera",
        (
            "Finite area-and-line covering certificate proving s(521) = 23, replayed across "
            "all 12 columns under Apple Clang UBSan (T-542, V3/C2)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1461",
        "Issue #1461: 673 lower bounds 102..1000",
        "Joost de Winter",
        (
            "Reported 673 raised lower bounds across n = 102..1000 via periodic wall-segment "
            "measures (T-550, V0/C0)."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1468",
        "Issue #1468: line-charge certificate s(354) = 19",
        "Jacob Budnitz",
        ("Reported line-segment covering certificate proving s(354) = 19 (T-554, V0/C0)."),
    ),
    (
        "https://github.com/jlevy/squares/issues/1443",
        "Issue #1443: Nevska exact rational upper bounds",
        "Nevska (Jeoffrey Dewever)",
        (
            "Six beyond-horizon exact rational packings across n = 334..992 (T-567) "
            "and in-horizon n = 304 house packing (T-575), verified at V3/C3."
        ),
    ),
    (
        "https://github.com/jlevy/squares/issues/1449",
        "Issue #1449: exact Q(sqrt(2)) packing at n = 295",
        "Joost de Winter",
        (
            "Exact Q(sqrt(2)) upper bound s(295) <= (17 + 13*sqrt(2))/2 adopted as "
            "house at V3/C3 (T-574)."
        ),
    ),
    (
        "https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/324",
        "Squares in Squares Union and Register Packings, Kaggle version 324",
        "goodpjw2008",
        (
            "Public packings credited count by count to the authors whose files had the "
            "layout first; 17 beyond-horizon exact upper bounds from 362 to 970, verified "
            "here at V3/C3 (T-581)."
        ),
    ),
    (
        "https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/234",
        "Squares in Squares Union and Register Packings, Kaggle version 234",
        "goodpjw2008",
        (
            "Public packings whose credits name each count\u2019s authors; three "
            "beyond-horizon exact upper bounds at 934, 982 and 993, verified here at V3/C3 "
            "(T-600)."
        ),
    ),
    (
        "https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/245",
        "Squares in Squares Union and Register Packings, Kaggle version 245",
        "goodpjw2008",
        (
            "Public packings credited count by count in the dataset\u2019s credits.csv; 43 "
            "beyond-horizon exact upper bounds from 327 to 987, verified here at V3/C3 "
            "(T-601), 14 of them since superseded."
        ),
    ),
    (
        "https://www.kaggle.com/datasets/emanuelemiranda/squares-in-squares-verified-packings/versions/4",
        "Squares in Squares: Verified Packings, Kaggle version 4",
        "Emanuele Miranda",
        (
            "Packings from his own search, started from public layouts; six beyond-horizon "
            "exact upper bounds from 588 to 990, verified here at V3/C3 (T-582)."
        ),
    ),
)


@dataclass(frozen=True)
class Resource:
    url: str
    title: str
    description: str
    byline: str
    profile_ids: tuple[str, ...]
    kind: Literal["repository", "catalogue", "website"]
    byline_label: Literal["By", "Contributors"] = "By"


def profile_ids_for_byline(byline: str, index: ProfileIndex) -> tuple[str, ...]:
    """Resolve curated whole labels, otherwise exact unique full names in a byline."""
    key = " ".join(byline.split()).casefold()
    matches = tuple(
        identifier for identifier, labels in index.personal_labels.items() if key in labels
    )
    if matches:
        return matches if len(matches) == 1 else ()
    return named_profile_ids(byline, index)


# Retained 11SquaresFormalized/ACKNOWLEDGEMENTS.md, lines 5-10. These mixed
# proof/support relationships establish resource membership, not primary authorship.
RESOURCE_CONTRIBUTORS = {
    "https://github.com/Queuingtheorydotcom/11SquaresFormalized": (
        "ctjlewis",
        "hiroaki-hosono",
        "benjamin-gurevitch",
        "julian-jj",
        "guzhou0806",
        "manasseh-ahmed",
    ),
}


def resource_records(index: ProfileIndex) -> tuple[Resource, ...]:
    """Project the existing curated source lists without guessing URL ownership."""
    sites: tuple[
        tuple[Literal["catalogue", "website"], tuple[tuple[str, str, str, str], ...]], ...
    ] = (("catalogue", CATALOGUE_SITES), ("website", OTHER_SITES))
    records = [
        Resource(url, title, note, author, profile_ids_for_byline(author, index), kind)
        for kind, sources in sites
        for url, title, author, note in sources
    ]
    records.extend(
        Resource(
            url,
            urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1],
            note,
            author,
            profile_ids_for_byline(author, index),
            "repository",
        )
        for url, author, note in OTHER_PROJECTS
    )
    unique: dict[str, Resource] = {}
    for original in records:
        record = original
        if identifiers := RESOURCE_CONTRIBUTORS.get(record.url):
            if any(identifier not in index.people for identifier in identifiers):
                raise ValueError(f"resource contributor has no profile: {record.url}")
            record = Resource(
                record.url,
                record.title,
                record.description,
                ", ".join(index.people[identifier].full_name for identifier in identifiers),
                identifiers,
                record.kind,
                "Contributors",
            )
        if record.url in unique and unique[record.url] != record:
            raise ValueError(f"conflicting external resource: {record.url}")
        unique[record.url] = record
    return tuple(unique.values())


@cache
def resources() -> tuple[Resource, ...]:
    """The shared resource inventory, requiring only lightweight identity metadata."""
    return resource_records(public_index())


def resources_for_profile(
    identifier: str, records: Sequence[Resource] | None = None
) -> tuple[Resource, ...]:
    """Each exact resource URL once for every explicitly credited person."""
    selected = resources() if records is None else records
    return tuple(
        {record.url: record for record in selected if identifier in record.profile_ids}.values()
    )


@cache
def _resource_metadata() -> dict[str, dict[str, Any]]:
    return record_metadata()


def profile_resources(
    identifier: str,
    records: Sequence[Resource] | None = None,
    *,
    metadata: Mapping[str, Mapping[str, Any]] | None = None,
) -> tuple[Resource, ...]:
    """Curated work and evidenced personal/publication websites, each exact URL once."""
    selected = resources_for_profile(identifier, records)
    person = (_resource_metadata() if metadata is None else metadata).get(identifier, {})
    combined = {record.url: record for record in selected}
    for link in person.get("links", ()):
        if link["kind"] not in {"personal", "publication"}:
            continue
        url = str(link["url"])
        combined.setdefault(
            url,
            Resource(
                url,
                "Personal website" if link["kind"] == "personal" else "Publication website",
                "",
                person["display_name"],
                (identifier,),
                "website",
            ),
        )
    return tuple(combined.values())
