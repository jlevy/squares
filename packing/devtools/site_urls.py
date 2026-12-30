"""Permanent published URL registrations, producer validation and deterministic crawl files.

Builders declare outputs; the register retains addresses and semantic result identity.
Partial builds must name producers. Missing files never imply a partial build.
"""

from __future__ import annotations

import argparse
import ast
import importlib
import json
import re
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import date
from html import escape
from pathlib import Path, PurePosixPath
from typing import Any, cast
from urllib.parse import urlsplit
from xml.etree.ElementTree import Element, SubElement, tostring

import yaml
from strif import atomic_output_file

from sqpack.yamlio import load_yaml

PACKING = Path(__file__).resolve().parents[1]
REPO = PACKING.parent
REGISTRY = PACKING / "site-urls.yaml"
DOCUMENT = REPO / "docs/project/site-urls.md"
FIRST_SITE_DATE = "2026-09-29"
# The declared registration day for the latest URL addition, never the render clock.
# The Asymptotic Frontier page took an address of its own on 17 December 2026; a
# retained row keeps the day it was first published, so only a new registration reads
# this.
REGISTRATION_DATE = "2026-12-17"
HARD_HTML_LIMIT = 2_000_000
# Measured exceptions retain the global two-megabyte ceiling.
PAGE_BUDGET_EXCEPTIONS: dict[str, tuple[int, str]] = {
    "result/t-016.html": (
        400_000,
        (
            "The Nagamochi 2005 whole-corpus lower-bound result fragment renders links and "
            "standing rows across the entire frontier; measured 305,181 bytes in hosted CI "
            "(PR #1477, 27 December 2026) after Wave 6 PR 1 added T-534..T-539, crossing "
            "the 300,000-byte default result-fragment budget. Raising the ceiling to 400,000 "
            "leaves headroom for subsequent Wave 6 registrations while staying well under "
            "the 2,000,000-byte hard limit; byte measurement only."
        ),
    ),
    "asymptotics.html": (
        1_250_000,
        (
            "The Asymptotic Frontier page combines four inline SVG figures with "
            "pure-SVG <tspan> formatted math (multi-k Figure 1, two-panel monthly "
            "Figure 2, Figure 3's stroke legend and direct leader-linked A-042/Ryu "
            "envelopes, and Figure 4's formatted small-k panels), live small-k c*(k) "
            "staircase tables, and prepared KaTeX formulas across eight structured "
            "register tables (W(x), c*(k), s(n), general theorems, 27 open questions "
            "with live metrics, pending intake, and errata) with full-measure native "
            "row popovers carrying display-math equations and linked T-NNN, register, "
            "case, and GitHub issue citations across prose and notes; prepared HTML "
            "measured 1,038,427 bytes on 25 December 2026 (ceiling 1,100,000) and "
            "1,160,056 bytes on 30 December 2026 (check_page_budgets) after independent "
            "mathematical and static Lean reviews promoted A-032, A-045, and A-047 to "
            "A-054 into the main W(x), c*(k), and above-integer tables with full row "
            "popovers. Raising the ceiling to 1,250,000 leaves 89,944 bytes of headroom "
            "well below the hard two-megabyte limit; byte measurement only, timing was "
            "not re-measured."
        ),
    ),
    "news.html": (
        1_000_000,
        (
            "Complete editorial News history; measured 612,868 bytes in hosted CI on PR "
            "#1340 on 19 December 2026 (past the 600,000 default page ceiling) after the "
            "S5 s(k^2 - 6) = k (k >= 9) breakthrough card joined the feed, 582,663 bytes "
            "after tightening that card's inline math (ceiling 650,000), 662,188 bytes "
            "locally on 23 December 2026 after Wave 5B added three S5 cards (T-464..T-467) "
            "and one S3 card (T-121..T-123, T-463, T-468) (ceiling 700,000), 686,520 bytes "
            "after the Results Activity Chart joined the page (#1398), and 833,318 raw "
            "bytes (90,846 gzipped) on 23 December 2026 after converting all December News "
            "titles and prose from raw Unicode and backticked math to server-rendered "
            "KaTeX LaTeX (think-zahh, think-non5). The ceiling moves to 900,000 as a "
            "measured choice leaving 66,682 bytes of headroom. On 29 December 2026 the "
            "page measured 904,212 raw bytes (97,373 gzipped; 88 stories, 9,389 bytes "
            "each on average) in hosted CI on PR #1503 and with devtools.measure_news_page "
            "bytes, after the s(775) = 28 and s(832) = 29 card (895,437 on main). The "
            "ceiling moves to 1,000,000 as a measured 100,000-byte step under the owner's "
            "Keep all, raise the limit (think-3oxz), leaving 95,788 bytes, about six days "
            "at the 28-day pace of 15,674 bytes a day; the layout fix the load checks "
            "need is the site agent's (think-lsam, think-k8vt)."
        ),
    ),
    "index.html": (
        1_300_000,
        (
            "The shared 100-case Atlas preview includes all 324 canonical case links "
            "and per-case SVG references, with common controls, reading and "
            "documentation cards. Retained desktop/mobile expansion checks cover "
            "the prepared shared row layout. "
            "The page-specific ceiling remains below the global two-megabyte limit."
        ),
    ),
    "papers/n11-threshold-bound-review.html": (
        900_000,
        (
            "The 401-formula review measures 823,322 bytes after sharing font geometry. "
            "Its 842,245-byte edition passed three-run desktop/mobile, light/dark and "
            "no-JS checks with CLS ≤0.050 and LCP ≤836 ms. The ceiling leaves "
            "headroom above the measured edition."
        ),
    ),
    "cases/11.html": (
        500_000,
        "Complete n=11 proof/certificate record and prepared bounds measure 416,870 bytes.",
    ),
    "cases/17.html": (
        650_000,
        (
            "Complete n=17 proof/certificate record and prepared bounds measure 560,811 "
            "bytes on 15 December 2026 after T-417..T-420 closed n = 17 at Bidwell's "
            "exact degree-18 algebraic side."
        ),
    ),
    "cases/18.html": (
        570_000,
        (
            "Complete n=18 certificate record; prepared HTML measured 326,548 bytes before "
            "T-356 and T-358 were registered, 360,136 bytes in hosted run 47785501977 on 7 "
            "December 2026 once both exclusions joined the case page, 413,293 bytes locally "
            "on 13 December 2026 once T-396 (#1222) joined the verified lower lane, and "
            "472,718 bytes locally on 19 December 2026 once T-445 (#1287) and T-451 (#1293) "
            "joined n = 18. The ceiling moves to 520,000 as a measured choice, leaving "
            "47,282 bytes of headroom; its timing was not re-measured."
        ),
    ),
    "cases/19.html": (
        445_000,
        (
            "Complete n=19 certificate and lower-bound history; prepared HTML measures "
            "312,999 bytes locally on 15 December 2026 once T-403 (#1246) joins the lower "
            "lane, and 370,039 bytes locally on 19 December 2026 once T-436 (#1329) and "
            "T-445 (#1287) join n = 19. The ceiling moves to 410,000 as a measured choice, "
            "leaving 39,961 bytes of headroom; its timing was not re-measured."
        ),
    ),
    "cases/28.html": (
        360_000,
        (
            "Complete n=28 lower-bound, rigidity, and near-axis history; prepared HTML "
            "measures 327,066 bytes locally on 19 December 2026 once T-440 (#1325) and "
            "T-446..T-448 (#1314) join n = 28, past the 300,000 record ceiling. The ceiling "
            "moves to 360,000 as a measured choice, leaving 32,934 bytes of headroom; its "
            "timing was not re-measured."
        ),
    ),
    "cases/29.html": (
        385_000,
        (
            "Complete n=29 upper-bound and lower-bound verification history; prepared HTML "
            "measures 313,019 bytes locally on 23 December 2026 once T-461 (#1363) raises "
            "s(29) > 5849/1000 = 5.849, past the 300,000 record ceiling. The ceiling moves "
            "to 340,000 as a measured choice, leaving 26,981 bytes of headroom; its timing "
            "was not re-measured."
        ),
    ),
    "cases/20.html": (
        350_000,
        (
            "Complete n=20 certificate and restricted-orientation history plus the T-397 "
            "(#1227, V0/C1) reported optimality section; prepared HTML measures 308,474 "
            "bytes locally on 13 December 2026, past the 300,000 record ceiling. The "
            "ceiling moves to 350,000 as a measured choice, leaving 41,526 bytes of "
            "headroom; its timing was not re-measured."
        ),
    ),
    "cases/295.html": (
        340_000,
        (
            "Full house history through Wave 6 PR 4's exact Q(sqrt(2)) adoption of T-574 "
            "(#1449, 28 December 2026); prepared HTML measures 291,872 bytes locally, "
            "leaving 8,128 bytes below the 300,000 record ceiling. An adoption grows a "
            "case page by 27 to 33 KB, so the ceiling moves to 340,000 as a measured "
            "choice leaving 48,128 bytes of headroom for one more adoption; timing was "
            "not re-measured."
        ),
    ),
    "cases/304.html": (
        410_000,
        (
            "Full house history plus the T-395 (#1228) half-integer lower-bound intake "
            "section and Wave 6 PR 4's adoption of T-575 (#1443, 28 December 2026); "
            "prepared HTML measured 303,720 bytes on 13 December 2026 (ceiling 350,000) "
            "and 367,531 bytes locally on 28 December 2026 after T-575 joined n = 304. "
            "The ceiling moves to 410,000 as a measured choice leaving 42,469 bytes of "
            "headroom for one more adoption; timing was not re-measured."
        ),
    ),
    "cases/211.html": (
        375_000,
        (
            "Full house history plus the T-403 (#1246) lower-bound section and typeset "
            "general bound; prepared HTML measures 303,255 bytes locally on 15 December "
            "2026 (ceiling 345,000), and 345,261 bytes in hosted CI on 27 December 2026 "
            "(PR #1478) after Wave 6 PR 2 adds T-550 across 673 counts. The ceiling moves "
            "to 375,000 as a measured choice leaving 29,739 bytes of headroom; its timing "
            "was not re-measured."
        ),
    ),
    "cases/261.html": (
        350_000,
        (
            "Full house history plus Wave 6 PR 2's T-550 cross-count listing; prepared "
            "HTML measures 300,531 bytes in hosted CI on 27 December 2026 (PR #1478), "
            "past the 300,000 record ceiling. The ceiling moves to 350,000 as a measured "
            "choice leaving 49,469 bytes of headroom; its timing was not re-measured."
        ),
    ),
    "cases/307.html": (
        345_000,
        (
            "Full house history plus the T-403 (#1246) lower-bound section and typeset "
            "general bound; prepared HTML measures 302,473 bytes locally on 15 December "
            "2026, past the 300,000 record ceiling. The ceiling moves to 345,000 as a "
            "measured choice, leaving 42,527 bytes of headroom for one more adoption; its "
            "timing was not re-measured."
        ),
    ),
    "cases/127.html": (
        340_000,
        (
            "Full house history through Wave 2A's adoption of T-430 (#1277, 19 December "
            "2026); prepared HTML measures 292,153 bytes locally, leaving only 7,847 "
            "bytes below the 300,000 record ceiling. An adoption grows a case page by 27 "
            "to 33 KB (cases/204.html's measurements), so the ceiling moves to 340,000 "
            "as a measured choice, leaving 47,847 bytes of headroom for one more "
            "adoption; its timing was not re-measured."
        ),
    ),
    "cases/232.html": (
        365_000,
        (
            "Full house history through Wave 2A's adoption of T-431 (#1277, 19 December "
            "2026); prepared HTML measures 322,191 bytes locally, past the 300,000 "
            "record ceiling. An adoption grows a case page by 27 to 33 KB "
            "(cases/204.html's measurements), so the ceiling moves to 365,000 as a "
            "measured choice, leaving 42,809 bytes of headroom for one more adoption; "
            "its timing was not re-measured."
        ),
    ),
    "cases/271.html": (
        350_000,
        (
            "Full house history through Wave 2A's adoption of T-432 (#1277, 19 December "
            "2026); prepared HTML measures 307,613 bytes locally, past the 300,000 "
            "record ceiling. An adoption grows a case page by 27 to 33 KB "
            "(cases/204.html's measurements), so the ceiling moves to 350,000 as a "
            "measured choice, leaving 42,387 bytes of headroom for one more adoption; "
            "its timing was not re-measured."
        ),
    ),
    "cases/308.html": (
        340_000,
        (
            "Full house history through Wave 2A's adoption of T-434 (#1277, 19 December "
            "2026); prepared HTML measures 296,353 bytes locally, leaving only 3,647 "
            "bytes below the 300,000 record ceiling. An adoption grows a case page by 27 "
            "to 33 KB (cases/204.html's measurements), so the ceiling moves to 340,000 "
            "as a measured choice, leaving 43,647 bytes of headroom for one more "
            "adoption; its timing was not re-measured."
        ),
    ),
    "cases/237.html": (
        365_000,
        (
            "Full house history plus the exact algebraic realization section from T-371 "
            "(#1061, think-l9fk); prepared HTML measures 301,546 bytes on 7 December 2026, "
            "past the 300,000 record ceiling. An adoption grows a case page by 27 to 33 KB "
            "(cases/204.html's measurements), so the ceiling moves to 340,000 as a measured "
            "choice, 38,454 above the page, for one more adoption at the larger growth. Its "
            "timing was not re-measured; how a page that grows with every adoption scales "
            "is think-rp0d's question."
        ),
    ),
    "cases/260.html": (
        405_000,
        (
            "A section for each packing that has been the house, each listing every other "
            "side; prepared HTML measures 305,912 bytes in hosted "
            "run 42112356624 on 5 November 2026, past the 300,000 record ceiling, once T-269 "
            "(#914) is registered beside T-265's house section, before any adoption. An "
            "adoption grows a case page by 27 to 33 KB (cases/204.html's measurements), so "
            "the ceiling moves to 355,000 as a measured choice, for T-269's adoption. After "
            "that adoption, on 6 November 2026 (think-lrj4), the page measures 326,413 "
            "bytes, 28,587 below the ceiling, less than one more adoption at the larger "
            "growth. T-369's adoption (#1063, think-3iqa, 7 December 2026) takes 260 to "
            "365,633 bytes locally, past 355,000, so the ceiling moves to 405,000 as a "
            "measured choice, leaving 39,367 bytes of room for one more adoption. Its "
            "timing was not re-measured; how a page that grows with every adoption scales "
            "is think-rp0d's question."
        ),
    ),
    "cases/264.html": (
        360_000,
        (
            "A section for each packing that has been the house, seven adoptions at 264, "
            "each listing every other side; prepared HTML measures 319,341 bytes locally on "
            "11 December 2026 after T-390's adoption (#1198, think-79k7), past the 300,000 "
            "record ceiling. An adoption grows a case page by 27 to 33 KB (cases/204.html's "
            "measurements), so the ceiling moves to 360,000 as a measured choice, leaving "
            "40,659 bytes of headroom for one more adoption at the larger growth. Its timing "
            "was not re-measured; how a page that grows with every adoption scales is "
            "think-rp0d's question."
        ),
    ),
    "cases/268.html": (
        385_000,
        (
            "A section for each packing that has been the house, eleven at 268, each listing "
            "every other side; prepared HTML measures 306,086 bytes in hosted run 44736390989 "
            "on 20 November 2026, past the 300,000 record ceiling, after T-331's adoption "
            "(think-78aj). An adoption grows a case page by 27 to 33 KB (cases/204.html's "
            "measurements), so the ceiling moved to 340,000 as a measured choice, 33,914 "
            "above the page, for one more adoption at the larger growth. On 15 December 2026, "
            "once T-403 (#1246) joins n = 268's lower-bound lane, prepared HTML measures "
            "346,043 bytes locally, past 340,000, so the ceiling moves to 385,000 as a "
            "measured choice, leaving 38,957 bytes of headroom for one more adoption. Its "
            "timing was not re-measured; how a page that grows with every adoption scales is "
            "think-rp0d's question."
        ),
    ),
    "cases/270.html": (
        385_000,
        (
            "A section for each packing that has been the house, each listing every other "
            "side; prepared HTML measures 316,138 bytes locally on 7 December 2026 after "
            "T-369's adoption (#1063, think-3iqa), moving to 355,000, and 354,527 bytes "
            "locally on 19 December 2026 after Wave 2B (T-440), so the ceiling moves to "
            "385,000 as a measured choice leaving 30,473 bytes of headroom. Its timing was "
            "not re-measured; how a page that grows with every adoption scales is "
            "think-rp0d's question."
        ),
    ),
    "cases/299.html": (
        340_000,
        (
            "A section for each packing that has been the house, each listing every other "
            "side; prepared HTML measures 300,415 bytes locally on 7 December 2026 after "
            "T-369's adoption (#1063, think-3iqa), past the 300,000 record ceiling. An "
            "adoption grows a case page by 27 to 33 KB (cases/204.html's measurements), so "
            "the ceiling moves to 340,000 as a measured choice, 39,585 above the page, for "
            "one more adoption. Its timing was not re-measured; how a page that grows with "
            "every adoption scales is think-rp0d's question."
        ),
    ),
    "cases/303.html": (
        435_000,
        (
            "A section for each packing that has been the house, each listing every other "
            "side; prepared HTML measures 307,154 bytes in hosted run 42586831248 on 9 "
            "November 2026, past the 300,000 record ceiling, once T-278 (#930) is "
            "registered beside T-272's house section, before any adoption, and 326,923 "
            "bytes locally after T-278's adoption that day (think-463r). An adoption grows "
            "a case page by 27 to 33 KB (cases/204.html's measurements), so the ceiling "
            "moved to 360,000 as a measured choice, 33,077 above the page, for one more "
            "adoption at the larger growth. On 15 December 2026, once Wave 2B adopts "
            "T-401 (#1223) and registers T-402 at n = 303, hosted CI on PR #1256 measures "
            "397,448 bytes, past 360,000, so the ceiling moves to 435,000 as a measured "
            "choice, leaving 37,552 bytes for one more adoption. Its timing was not "
            "re-measured; how a page that grows with every adoption scales is "
            "think-rp0d's question."
        ),
    ),
    "cases/204.html": (
        505_000,
        (
            "Twelve verified certificates and a section for each of the eight that have "
            "been the house, each listing every other side; prepared HTML measures "
            "320,903 bytes on 23 October 2026 after T-231's adoption, 353,884 on 31 "
            "October 2026 after T-257's, whose section is 15,409 bytes, and 380,607 on 4 "
            "November 2026 after T-264's, 26,723 bytes more, since the new section lists "
            "every other side and every earlier section gains the new one. The record "
            "keeps every earlier house's section as history, so each adoption grows the "
            "page by 27 to 33 KB (32,981 bytes at T-257's). The ceiling moved to 430,000 "
            "as a measured choice for one more adoption at that growth. T-268's adoption "
            "(#914, think-lrj4) used it on 5 November 2026: the page measures 410,384 "
            "bytes, 19,616 below the ceiling, less than one more adoption, so the next "
            "adoption at 204 moves the ceiling as its own measured choice (think-w64i's "
            "candidate, above T-268's side, is no longer one). Its timing was not "
            "re-measured. How a page that grows with every adoption scales is the question "
            "think-rp0d asks of result/t-046.html and of these case pages. The adoption of "
            "T-306 (#1001, think-0y9m) on 16 November 2026 took it to 437,813 bytes in the "
            "hosted published build (run 43829225469), moving to 475,000; Wave 2B (T-440) "
            "on 19 December 2026 measures 474,191 bytes locally, so the ceiling moves to "
            "505,000 as a measured choice leaving 30,809 bytes of headroom."
        ),
    ),
    "result/t-007.html": (
        1_340_000,
        (
            "Complete broad scope history and prepared exact bounds measure 711,115 bytes. "
            "Main measures 794,770 bytes on 18 November 2026 (a1a8d0aae, hosted run "
            "44221820600), and 811,974 once T-314 to T-326 (#1009) are listed at their "
            "thirteen counts (run 44221608402), about 1.3 KB a result, past the 800,000 "
            "ceiling, so the ceiling moves to 850,000 as a measured choice, room for about "
            "29 more listed results. On 7 December 2026, once T-347 to T-354 (#1135) are "
            "listed at their eight counts, hosted run 47770935477 measures 851,590 bytes, "
            "past 850,000, so the ceiling moves to 900,000 as a measured choice, room for "
            "about 37 more listed results at 1.3 KB. On 7 December 2026, once Wave B "
            "(T-372 to T-375) joins the register, hosted run 47907146488 measures 900,587 "
            "bytes, past 900,000, so the ceiling moved to 950,000 as a measured choice, "
            "leaving 49,413 bytes of headroom. On 15 December 2026, once Wave 2B (T-398 "
            "to T-402) joins the register, hosted CI on PR #1256 measures 955,789 bytes, "
            "past 950,000, so the ceiling moved to 1,000,000 as a measured choice, "
            "leaving 44,211 bytes of headroom. On 19 December 2026, once T-424..T-429 "
            "(s(k^2 - 6) = k family and n = 106) join the register, hosted CI on PR #1340 "
            "measures 1,017,626 bytes (ceiling 1,050,000); Wave 2B (T-436..T-444) measures "
            "1,044,875 bytes locally (ceiling 1,100,000). On 23 December 2026, once Wave "
            "5B (T-463..T-468) joins the register, it measures 1,108,668 bytes locally, "
            "so the ceiling moves to 1,150,000 as a measured choice leaving 41,332 bytes "
            "of headroom. Those are byte measurements only; the timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-372.html": (
        605_000,
        (
            "Broad 56-count lower-bound scope history and prepared exact bounds measure "
            "351,510 bytes in hosted run 47907146488 on 7 December 2026 (ceiling 400,000), "
            "399,181 bytes locally on 19 December 2026 after Wave 2B (T-436..T-444, "
            "ceiling 440,000), and 451,796 bytes locally and in hosted run 51438343284 "
            "once T-469..T-476 (think-0qvx) join the register; the ceiling moves to "
            "490,000 as a measured choice leaving 38,204 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 561,410 bytes in hosted run "
            "52445762874, so the ceiling moves to 605,000 as a measured choice leaving "
            "43,590 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-374.html": (
        445_000,
        (
            "Broad scope history and prepared exact bounds measure 307,443 bytes in hosted "
            "CI on PR #1340 on 19 December 2026 once T-424..T-429 join the register "
            "(ceiling 350,000), and 357,739 bytes locally and in hosted run 51438343284 "
            "once T-469..T-476 (think-0qvx) join the register; the ceiling moves to "
            "395,000 as a measured choice leaving 37,261 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-375.html": (
        640_000,
        (
            "Broad 95-count lower-bound scope history and prepared exact bounds measure "
            "367,140 bytes in hosted run 47907146488 on 7 December 2026, past the 300,000 "
            "default result ceiling; the ceiling moved to 420,000. On 19 December 2026, "
            "once T-424..T-429 join its counts, hosted CI on PR #1340 measures 425,500 "
            "bytes, past 420,000, so the ceiling moved to 460,000. On 23 December 2026, "
            "once T-460..T-462 join, hosted CI on PR #1386 measures 460,064 bytes, past "
            "460,000, so the ceiling moves to 500,000 as a measured choice, leaving "
            "39,936 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 597,932 bytes in hosted run "
            "52445762874, so the ceiling moves to 640,000 as a measured choice leaving "
            "42,068 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-233.html": (
        385_000,
        (
            "Broad lower-bound scope history and prepared exact bounds measure 301,045 "
            "bytes locally on 15 December 2026 once T-403 (#1246) joins its counts, past "
            "the 300,000 default result ceiling; the ceiling moves to 350,000 as a "
            "measured choice, leaving 48,955 bytes of headroom. Byte measurement only; "
            "timing is owed under think-v4me."
        ),
    ),
    "result/t-440.html": (
        910_000,
        (
            "Broad 205-count lower-bound scope history and prepared exact bounds measure "
            "678,321 bytes locally on 19 December 2026 at Wave 2B registration (#1325, "
            "ceiling 730,000), and 734,740 bytes locally and in hosted run 51438343284 "
            "once T-469..T-476 (think-0qvx) join the register; the ceiling moves to "
            "775,000 as a measured choice leaving 40,260 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 867,106 bytes in hosted run "
            "52445762874, so the ceiling moves to 910,000 as a measured choice leaving "
            "42,894 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-403.html": (
        1_005_000,
        (
            "Broad 220-count lower-bound scope history and prepared exact bounds measure "
            "666,102 bytes locally on 15 December 2026 at registration (#1246), moving the "
            "ceiling to 720,000. On 19 December 2026, once T-424..T-429 join its counts, "
            "the page measures 719,015 bytes (moving to 760,000), and once Wave 2C "
            "(T-445..T-453) joins its counts, it measures 773,014 bytes locally (ceiling "
            "815,000). Once T-469..T-476 (think-0qvx) join the register, it measures "
            "815,505 bytes locally and in hosted run 51438343284, so the ceiling moves to "
            "855,000 as a measured choice leaving 39,495 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 960,020 bytes in hosted run "
            "52445762874, so the ceiling moves to 1,005,000 as a measured choice leaving "
            "44,980 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-056.html": (
        410_000,
        (
            "Broad scope history and prepared exact bounds measure 300,713 bytes on 10 "
            "December 2026 once T-387 and T-388 join the register, past the 300,000 default "
            "result ceiling; the ceiling moves to 350,000 as a measured choice, leaving "
            "49,287 bytes of headroom. Byte measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-085.html": (
        1_310_000,
        (
            "Complete broad scope history and prepared exact bounds measure 694,374 bytes. "
            "Hosted run 44700685021 measures 796,607 bytes on main 935e79c36 on 20 November "
            "2026, 3,393 under the 800,000 ceiling; run 44705338373 measures 798,150 on "
            "#1030's head (1,543 bytes) and run 44707408353 800,795 on #1024's, once T-328 to "
            "T-330 are listed at 127 (4,188 bytes, about 1.4 KB a result), past it. The "
            "ceiling moves to 850,000 as a measured choice: about 47,660 bytes stay once both "
            "land, room for about 34 more listed results at 1.4 KB. On 7 December 2026, "
            "hosted run 47814959378 measures 852,453 bytes once T-363 through T-366 join the "
            "register, past 850,000, so the ceiling moves to 900,000 as a measured choice, "
            "leaving 47,547 bytes of headroom. On 10 December 2026, once T-387 and T-388 "
            "join the register, the page measures 901,365 bytes, past 900,000, so the "
            "ceiling moves to 950,000 as a measured choice, leaving 48,635 bytes of "
            "headroom. On 15 December 2026 (PR #1267), once T-404 through T-416 join the "
            "register, the page measures 957,043 bytes, past 950,000, so the ceiling moves "
            "to 1,000,000 as a measured choice, leaving 42,957 bytes of headroom. On 19 "
            "December 2026, once T-430 through T-435 (#1277, #1326) join the register, the "
            "page measures 1,004,833 bytes locally (ceiling 1,050,000, then 1,100,000). "
            "Once T-469..T-476 (think-0qvx) join the register, it measures 1,113,854 bytes "
            "locally and in hosted run 51438343284, so the ceiling moves to 1,155,000 as a "
            "measured choice leaving 41,146 bytes of headroom. Its timing was not "
            "re-measured, and is owed under think-v4me."
        ),
    ),
    "result/t-083.html": (
        1_310_000,
        (
            "Complete broad scope history and prepared exact bounds measure 688,505 bytes. "
            "Hosted run 44700685021 measures 794,733 bytes on main 935e79c36 on 20 November "
            "2026, 5,267 under the 800,000 ceiling; run 44705338373 measures 796,276 on "
            "#1030's head (1,543 bytes) and run 44707408353 798,921 on #1024's (4,188 bytes, "
            "T-328 to T-330 listed at 127), about 800,460 once both land, past it. The "
            "ceiling moves to 850,000 as a measured choice, room for about 35 more listed "
            "results at 1.4 KB. On 7 December 2026, hosted run 47814959378 measures 850,579 "
            "bytes once T-363 through T-366 join the register, past 850,000, so the ceiling "
            "moves to 900,000 as a measured choice, leaving 49,421 bytes of headroom. On 11 "
            "December 2026, once T-389 joins the register at n = 209, the page measures "
            "901,294 bytes locally, past 900,000, so the ceiling moves to 950,000 as a "
            "measured choice, leaving 48,706 bytes of headroom. On 15 December 2026 "
            "(PR #1267), once T-404 through T-416 join the register, the page measures "
            "955,169 bytes, past 950,000, so the ceiling moves to 1,000,000 as a measured "
            "choice, leaving 44,831 bytes of headroom. On 19 December 2026, once T-430 "
            "through T-435 (#1277, #1326) join the register, the page measures 1,002,655 "
            "bytes locally (ceiling 1,050,000, then 1,100,000). Once T-469..T-476 "
            "(think-0qvx) join the register, it measures 1,111,666 bytes locally and in "
            "hosted run 51438343284, so the ceiling moves to 1,155,000 as a measured "
            "choice leaving 43,334 bytes of headroom. Its timing was not re-measured, and "
            "is owed under think-v4me."
        ),
    ),
    "result/t-388.html": (
        395_000,
        (
            "Broad scope history and prepared exact bounds measure 304,904 bytes on 15 "
            "December 2026 (PR #1267) once T-404 through T-416 join the register, past the "
            "300,000 default result ceiling; the ceiling moves to 350,000 as a measured "
            "choice, leaving 45,096 bytes of headroom. Byte measurement only; timing is owed "
            "under think-v4me."
        ),
    ),
    "result/t-098.html": (
        405_000,
        (
            "Broad scope history and prepared exact bounds measure 300,447 bytes locally on "
            "11 December 2026 once T-389 joins the register at n = 209, past the 300,000 "
            "default result ceiling; the ceiling moves to 350,000 as a measured choice, "
            "leaving 49,553 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-045.html": (
        430_000,
        (
            "Broad lower-bound scope history and prepared exact bounds measure 302,367 "
            "bytes in hosted CI on 15 December 2026 (PR #1268) once Wave 4 registers "
            "T-417..T-423 and promotes T-397 across its counts (ceiling 350,000), and "
            "353,118 bytes locally on 23 December 2026 once Wave 5B registers T-463..T-468 "
            "across its counts, so the ceiling moves to 390,000 as a measured choice "
            "leaving 36,882 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-058.html": (
        880_000,
        (
            "Complete broad scope history and prepared exact bounds measure 509,332 bytes; "
            "hosted CI on 15 December 2026 (PR #1268) measures 602,854 bytes once Wave 4 "
            "joins its counts (moving to 650,000), on 19 December 2026 once Wave 2C "
            "(T-445..T-453) joins its counts it measures 651,052 bytes locally (ceiling "
            "695,000), and once T-469..T-476 (think-0qvx) join the register it measures "
            "708,915 bytes locally and in hosted run 51438343284, so the ceiling moves to "
            "750,000 as a measured choice leaving 41,085 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-046.html": (
        700_000,
        (
            "Complete broad scope history and prepared exact bounds measure 355,078 bytes. "
            "On 31 October 2026 the page measures 401,561 bytes, past the 400,000 ceiling "
            "with T-252 listed at n = 44 among its 48 counts' register results; the "
            "ceiling moves to 450,000 as a measured choice, about 30 more listed results "
            "at 1.5 KB each. On 10 December 2026, once T-382 through T-386 joined the "
            "register (PR #1190 overview CI), the page measures 454,567 bytes, past "
            "450,000, so the ceiling moved to 500,000 and then 540,000. On 23 December "
            "2026, once Wave 5B (T-463..T-468) joins its counts, it measures 557,535 "
            "bytes locally, so the ceiling moves to 595,000 as a measured choice leaving "
            "37,465 bytes of headroom. Its timing was not re-measured. How the page "
            "scales is think-rp0d."
        ),
    ),
    "result/t-124.html": (
        635_000,
        (
            "Complete 178-case broad scope history and prepared exact bounds measured "
            "304,237 bytes on 10 October 2026. On 10 December 2026, once T-379 (n = 31), "
            "T-380 (n = 161, 188), and T-381 (n = 20) joined its 178-case scope chain, "
            "the page measured 407,335 bytes locally, past 400,000, moving the ceiling "
            "to 450,000. On 19 December 2026, once T-424..T-429 (s(k^2 - 6) = k family "
            "and n = 106) joined its scope chain, the page measured 453,863 bytes locally "
            "(ceiling 500,000). On 23 December 2026, once Wave 5B (T-463 across 30 counts) "
            "joined its scope chain, it measures 507,190 bytes locally, so the ceiling "
            "moves to 545,000 as a measured choice leaving 37,810 bytes of headroom. Its "
            "timing was not re-measured; how a broad scope history scales is think-rp0d."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 592,494 bytes in hosted run "
            "52445762874, so the ceiling moves to 635,000 as a measured choice leaving "
            "42,506 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-019.html": (
        455_000,
        (
            "Complete broad scope history and prepared exact bounds measure 299,697 bytes "
            "on main on 4 November 2026, 303 under the 300,000 result budget, and 300,264 "
            "once T-233 joined the results its counts rest on (n = 19): moving the ceiling "
            "to 350,000. On 19 December 2026, once T-424..T-429 join the register, the page "
            "measures 348,335 bytes (1,665 bytes under 350,000), so the ceiling moves to "
            "390,000 as a measured choice leaving 41,665 bytes of headroom. Its timing was "
            "not re-measured; result/t-046.html's growth of the same kind is think-rp0d."
        ),
    ),
    "result/t-155.html": (
        505_000,
        (
            "Fifty-nine counts' exact regularized sides, their regularizations and "
            "prepared math measure 303,829 bytes initially and 405,633 bytes locally on 19 "
            "December 2026 after Wave 2C (T-445..T-453); ceiling moves to 450,000 leaving "
            "44,367 bytes of headroom."
        ),
    ),
    "atlas.html": (
        400_000,
        (
            "On 22 October 2026 the standalone 324-case Visual Atlas measures 295,318 "
            "bytes with every drawing visible by default and one shared case popover. "
            "The 400,000-byte ceiling leaves 104,682 bytes above this measurement. "
            "The complete bounds table has its own Frontier Survey budget."
        ),
    ),
    "frontier.html": (
        900_000,
        (
            "On 22 October 2026 the standalone Frontier Survey measures 731,612 bytes "
            "for all 324 rows, exact native MathML, credit links, the concise reading "
            "key and the shared shell. The 900,000-byte ceiling leaves 168,388 bytes "
            "above that measurement; row details remain fetched on demand. "
            "Timing has not been re-measured for the split."
        ),
    ),
    "result/t-020.html": (
        350_000,
        (
            "Broad lower-bound scope history and prepared exact bounds measure 300,542 "
            "bytes in hosted CI on 27 December 2026 (PR #1478) once T-550 joins its "
            "counts, past the 300,000 default result ceiling; the ceiling moves to "
            "350,000 as a measured choice leaving 49,458 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-044.html": (
        350_000,
        (
            "Broad lower-bound scope history and prepared exact bounds measure 307,335 "
            "bytes in hosted CI on 27 December 2026 (PR #1478) once Wave 6 PR 2 joins "
            "its counts, past the 300,000 default result ceiling; the ceiling moves to "
            "350,000 as a measured choice leaving 42,665 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-125.html": (
        350_000,
        (
            "Broad scope history and prepared exact bounds measure 301,820 bytes in "
            "hosted CI on 27 December 2026 (PR #1478) once Wave 6 PR 2 joins its counts, "
            "past the 300,000 default result ceiling; the ceiling moves to 350,000 as a "
            "measured choice leaving 48,180 bytes of headroom. Byte measurement only; "
            "timing is owed under think-v4me."
        ),
    ),
    "result/t-373.html": (
        350_000,
        (
            "Broad lower-bound scope history and prepared exact bounds measure 302,715 "
            "bytes in hosted CI on 27 December 2026 (PR #1478) once Wave 6 PR 2 joins "
            "its counts, past the 300,000 default result ceiling; the ceiling moves to "
            "350,000 as a measured choice leaving 47,285 bytes of headroom. Byte "
            "measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-468.html": (
        350_000,
        (
            "Lower-bound scope history across n = 29, 41, 42 measures 304,568 bytes in "
            "hosted CI on 27 December 2026 (PR #1478) once Wave 6 PR 2 registers T-552 "
            "and T-553 on those counts, past the 300,000 default result ceiling; the "
            "ceiling moves to 350,000 as a measured choice leaving 45,432 bytes of "
            "headroom. Byte measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-520.html": (
        350_000,
        (
            "Broad lower-bound scope history measures 302,011 bytes in hosted CI on 27 "
            "December 2026 (PR #1478) once Wave 6 PR 2 joins its counts, past the "
            "300,000 default result ceiling; the ceiling moves to 350,000 as a measured "
            "choice leaving 47,989 bytes of headroom. Byte measurement only; timing is "
            "owed under think-v4me."
        ),
    ),
    "result/t-550.html": (
        600_000,
        (
            "Broad 673-count reported lower-bound scope history (n = 11..1024, #1461) "
            "measures 513,157 bytes in hosted CI on 27 December 2026 (PR #1478), past "
            "the 300,000 default result ceiling; the ceiling moves to 600,000 as a "
            "measured choice leaving 86,843 bytes of headroom. Byte measurement only; "
            "timing is owed under think-v4me."
        ),
    ),
    "results.html": (
        1_900_000,
        (
            "On 29 December 2026 (think-onf6) each row's significance meter keeps its "
            "five bars as bare `<i></i>` elements that `site.css` fills from the meter's "
            "own `data-level` (`overview_sections.SIGNIFICANCE_BAR`), in place of five "
            "classed `site-significance-bar` spans with a `data-filled` each, the largest "
            "part every row repeated alike (`devtools.measure_results_page bytes`: 225,418 "
            "bytes of 601 rows, beside 396,730 of prepared KaTeX in 364 rows). That "
            "reduces the 601-result page (with T-593..T-601) from 2,004,306 to 1,837,786 "
            "source bytes, measured at ac4a4fda55 (-166,520 bytes, -8.3%, about 277 a "
            "row; gzip 137,296 to 133,088), at a 90th-percentile row of 4,460 bytes "
            "(4,736 before), as hosted CI's overview job writes the page, whose "
            "GitHub-link decoration adds no byte to it. What a reader sees, hears and can "
            "press is unchanged: the same boxes, fill, ink, forced-colors fill, "
            "accessible name and tooltip. The measured ceiling tightens from 2,000,000 "
            "to 1,900,000 bytes (100,000 below HARD_HTML_LIMIT, one think-k8vt intake "
            "step), leaving 62,214 bytes of headroom (13 rows at 4,460 bytes with 4,234 "
            "bytes to spare, room through 614 results) and 162,214 bytes (36 rows, "
            "through 637) to the global hard limit. "
            "At 10e8d03bee the page measures 1,838,594 bytes at the same row, leaving "
            "61,406 bytes (13 rows with 3,426 to spare) and 161,406 (36 rows) to the hard "
            "limit, so both room counts hold. "
            "Timing was re-measured with `devtools.measure_results_page load`, baseline "
            "and candidate alternately twice at three runs each on a shared host: worst "
            "scenario medians of LCP 902 and 976 ms, longest task 303 and 270 ms, "
            "blocking 350 and 274 ms (before, after); the three timed sorts of the 601 "
            "rows 590 to 663 ms before and 610 to 709 ms after, the two filters 238 to "
            "242 and 243 to 279 ms. Both are within the host's noise, since the meter "
            "keeps its five elements and only bytes change. "
            "On 29 December 2026 (#1496, think-tqpp) T-586 and T-587 take the "
            "587-result page to 1,955,316 source bytes, past the 1,950,000 ceiling, at a "
            "90th-percentile row of 4,761 bytes; their two rows, 2,878 and 2,885 bytes, "
            "are the whole difference from main's 1,949,553 bytes at 585 results, so "
            "nothing else on the page grows with a result. The ceiling moves to "
            "2,000,000 (HARD_HTML_LIMIT), the step that think-k8vt sets for intake, as a "
            "measured choice leaving 44,684 bytes of headroom (9 rows at 4,761 bytes "
            "with 1,835 bytes to spare, room through 596 results); timing was not "
            "re-measured. No later intake can move it again, and the table's lightening "
            "is think-onf6. "
            "On 28 December 2026 (Wave 6 PR 3, think-752p), moving the 17 static V/C/S "
            "rubric tooltip strings out of every result row's repeated `title` "
            "attributes into one table-level `data-site-rung-meanings` map read by "
            "`rating-tooltips.js` (while keeping prepared KaTeX sans math in both tables "
            "and keeping `title` on the rating ladder and popovers) reduces the "
            "573-result page (with T-556..T-573) from 2,024,975 to 1,897,831 source "
            "bytes (-127,144 bytes, -6.3%) at a 90th-percentile row of 4,723 bytes. The "
            "measured ceiling tightens from 2,000,000 to 1,950,000 bytes (50,000 below "
            "HARD_HTML_LIMIT), leaving 52,169 bytes of headroom (10+ rows at 4,723 "
            "bytes, room through 583 results) and 102,169 bytes (21 rows, through 594) "
            "to the global hard limit; timing was not re-measured. "
            "On 27 December 2026 (PR #1478), Wave 6 PR 2 registers T-540..T-555 (555 "
            "results total), taking results.html to 1,969,757 bytes in hosted CI, past "
            "the 1,950,000 ceiling. The ceiling moves to 2,000,000 (HARD_HTML_LIMIT) as "
            "a measured choice leaving 30,243 bytes of headroom; timing was not "
            "re-measured. "
            "On 13 December 2026 (think-v1qe) replacing the 391 per-row result popovers "
            "on results.html with one shared result popover (`pop-result`, mirroring "
            "`frontier.html`'s case popover) while keeping KPress/KaTeX sans math in "
            "table cells reduces the 391-result page from 1,999,898 to 1,325,724 source "
            "bytes (-674,174 bytes, -33.7%) at a 90th-percentile row of 4,503 bytes. The "
            "measured ceiling tightens from 2,000,000 to 1,700,000 bytes (300,000 below "
            "HARD_HTML_LIMIT), leaving 374,276 bytes of headroom (82 rows at 4,503 bytes "
            "with 5,030 bytes to spare, room through 473 results) and 674,276 bytes (149 "
            "rows, through 540 results) to the global hard limit; timing was not "
            "re-measured. "
            "On 7 December 2026 Wave B registers T-372 to T-375, bringing the register to "
            "375 results at 1,924,155 source bytes, past the 1,900,000 ceiling (and past "
            "the 20 November room count of 367). At a 90th-percentile row of 4,495 bytes "
            "the ceiling moves to 2,000,000, the 100,000-byte step that think-k8vt sets "
            "for intake and the global hard limit, leaving 75,845 bytes (16 rows at that "
            "cost with 3,925 bytes to spare, room through 391 results); timing was not "
            "re-measured, and lightening stays think-v1qe's. "
            "On 20 November 2026 #1035 carries T-057's sources down the chain at 211, 182 "
            "and 156 and registers no result; its credit lines add 3,441 bytes to the "
            "327-result page, which measures 1,716,490 source bytes against main's "
            "1,713,049. At a 90th-percentile row of 4,512 bytes the room through 346 results "
            "projects to 1,802,218 bytes in hosted run 44271657178, past the 1,800,000 "
            "ceiling. The ceiling moves to 1,900,000, the 100,000-byte step that think-k8vt "
            "sets for intake, which leaves 183,510 bytes, 40 rows at that row cost with "
            "3,030 bytes to spare, so the room runs through 367 results and the imports of "
            "the following days fit without another raise. The 2,000,000-byte hard limit is "
            "then about 62 rows away. The page's timing was not re-measured, and the "
            "lightening stays think-v1qe's. "
            "On 18 November 2026 the 326-result page measures 1,706,120 bytes in hosted run "
            "44221608402, past the 1,700,000 ceiling, once #1009's import registers T-314 to "
            "T-326 on top of T-310 to T-313; the room the 12 November note expected through "
            "318 results was used, and eight more registrations fitted in its margin. Main "
            "measures 1,660,295 bytes at 313 results the same day (run 44221820600), so the "
            "thirteen cost about 3.5 KB each. At a 90th-percentile row of 4,507 bytes the "
            "ceiling moves to 1,800,000 as the same measured choice, which leaves 93,880 "
            "bytes, 20 rows at that row cost with 3,740 bytes to spare, so the room runs "
            "through 346 results; its timing was not re-measured, and the lightening stays "
            "think-v1qe's. "
            "On 12 November 2026 the 297-result page measures 1,600,513 bytes in hosted run "
            "43182861315, past the 1,600,000 ceiling, once #967's import registers T-297; the "
            "room the 5 November note expected through 291 results was used, and six more "
            "registrations fitted in its margin. Measured locally the page is 1,600,513 "
            "source bytes at a 90th-percentile row of 4,587 bytes. The ceiling moves to "
            "1,700,000 as the same measured choice, which leaves 99,487 source bytes, 21 rows "
            "at that row cost with 3,160 bytes to spare, so the room runs through 318 "
            "results; its timing was not re-measured, and the lightening stays think-v1qe's. "
            "On 5 November 2026 the 273-result page measures 1,510,022 bytes in hosted run "
            "42112356624, past the 1,500,000 ceiling, when one intake (#914) registers seven "
            "results, T-267 to T-273, at once; the room the 26 October note expected through "
            "267 results was used as it said. Measured locally the page is 1,511,394 source "
            "bytes at a 90th-percentile row of 4,661 bytes. The ceiling moves to 1,600,000 as "
            "the same measured choice, which leaves 88,606 source bytes, 18 rows at that row "
            "cost with a margin, so the room runs through 291 results; its timing was not "
            "re-measured, and the lightening stays think-v1qe's. After the review and the "
            "adoptions of the same seven results the page measures 1,512,211 bytes on 6 "
            "November 2026, so 18 rows at 4,661 bytes reach 1,596,109, 3,891 bytes below "
            "the ceiling at 291 results, less than one row. "
            "On 26 October 2026 the 250-result page measures 1,418,298 bytes, past the "
            "1,400,000 ceiling with T-248 to T-251, at a 90th-percentile row of 4,674 "
            "bytes; recent arrivals live on their own page and cost the archive nothing. "
            "The ceiling moves to 1,500,000 as a measured choice, which leaves 81,702 bytes, "
            "about 17 rows, so the room runs through 267 results; its timing was not "
            "re-measured, and the lightening stays think-v1qe's. "
            "On 22 October 2026 the complete 228-result page measured 1,324,108 bytes "
            "with shared popover expand/close controls, versus 1,248,215 on main. "
            "Reusing KPress sprite glyphs removes 80,940 bytes compared with repeating "
            "their SVG paths. Full result bodies remain fetched on demand. The "
            "1,400,000-byte ceiling leaves 75,892 bytes, about 15 more rows at the "
            "measured P90 row plus recent-arrival entry cost of 4,917 bytes. The upstream "
            "238-result runway target is retained. "
            "Three-run desktop/mobile light/dark and no-JS checks passed with CLS 0, "
            "maximum per-scenario medians of 444 ms LCP, 197 ms longest task and "
            "155 ms blocking. "
            "Concurrent builds make these advisory measurements, not a controlled "
            "performance comparison. Evidence is tracked in think-xgqg; future runway "
            "work remains under think-v1qe."
        ),
    ),
    "result/t-174.html": (
        570_000,
        (
            "The complete 68-case result and its 89-step history with prepared math "
            "measure 305,917 bytes. Three-run desktop/mobile, light/dark and no-JS "
            "checks pass: CLS <=0.001, LCP <=576 ms, longest task <=153 ms and "
            "blocking <=123 ms. Main measures 348,784 bytes on 16 November 2026 "
            "(31ddae6fe), and 353,469 once T-305 and T-309 (#1001) are listed at 127 and "
            "305, about 2.3 KB a result, past the 350,000 ceiling, and 353,877 once they "
            "are adopted there in T-174's place, so the ceiling moves to 375,000 as a "
            "measured choice, room for about 9 more listed results. Hosted run 44700685021 "
            "measures 374,826 bytes on main 935e79c36 on 20 November 2026, 174 under the "
            "ceiling. Run 44705338373 measures 376,161 on #1030's head, its restated "
            "entries drawn superseded on T-174's chain and its new houses at 172 and 199 "
            "(1,335 bytes), and run 44707408353 379,014 on #1024's, once T-328 to T-330 are "
            "listed at 127 (4,188 bytes, about 1.4 KB a result); both are past 375,000, and "
            "the open imports at 268 and 270 add to the same chain. So the ceiling moves to "
            "400,000 as a measured choice: about 19,650 bytes stay once both land, room for "
            "about 14 more listed results at 1.4 KB, or 8 at the 2.3 KB of #1001's. On 7 "
            "December 2026, once T-347, T-350, T-351 and T-353 (#1135) supersede T-174 at "
            "209, 240, 261 and 273, hosted run 47770935477 measures 400,022 bytes, past "
            "400,000, so the ceiling moved to 450,000 as a measured choice, leaving ~50 KB. "
            "On 15 December 2026, once Wave 2B (T-398 to T-402) joins T-174's scope chain, "
            "hosted CI on PR #1256 measures 456,617 bytes, past 450,000, so the ceiling "
            "moves to 500,000 as a measured choice, leaving 43,383 bytes of headroom. "
            "Those are byte measurements only; the timing is owed under think-v4me."
        ),
    ),
    "result/t-180.html": (
        850_000,
        (
            "The closed form's result, its scope of 264 counts and prepared math measure "
            "341,524 bytes, and 402,418 on 22 October 2026, when its register list on those "
            "counts reached 138 results. At about 1.5 KB a listed result the room is about 32 "
            "more; think-v4me owns the runway and re-measures the page, its timing included, "
            "before it passes 440,000 bytes. It passed that mark unmeasured: 448,598 bytes "
            "on 31 October 2026 before T-261, and 449,867 with T-261 listed at 233 of its "
            "counts (1,269 bytes). On 2 November 2026 it measures 450,697 bytes, after T-184 "
            "and T-191 settled 76 and 95 among its counts, so the ceiling moves to 475,000 "
            "as a measured choice. Those are byte measurements only; the timing is owed "
            "under think-v4me, whose trigger has passed. Hosted run 42661656618 measures "
            "474,579 bytes on main 20f844dbf on 9 November 2026, and run 42674158193 477,057 "
            "once T-282 and T-283 (#935, #936) are listed at 172 and 270, about 1.24 KB a "
            "result, so the ceiling moves to 500,000 as a measured choice, room for about 18 "
            "more listed results; the timing is still think-v4me's. Hosted run 43662981013 "
            "measures 501,700 bytes on 15 November 2026 once T-301 and T-302 (#984, #985) "
            "are listed at 228 and 147, 2,276 bytes for the two, against 499,424 on #986's "
            "head 4544c4c96, so the ceiling moves to 525,000 as a measured choice, room for "
            "about 20 more listed results at about 1.14 KB each; the timing is still "
            "think-v4me's. Main measures 514,271 bytes on 18 November 2026 (a1a8d0aae, run "
            "44221820600), and 531,877 once T-314 to T-326 (#1009) are listed at their "
            "thirteen counts (run 44221608402), about 1.35 KB a result, past 525,000, so "
            "the ceiling moves to 550,000 as a measured choice, room for about 13 more "
            "listed results; the timing is still think-v4me's. Hosted run 44908838826, "
            "overview job 136860280935, measures 550,770 bytes on 21 November 2026 after "
            "T-336 is listed at 305, 770 bytes above the 550,000 ceiling. This path alone "
            "moves to 575,000 as a measured choice, leaving 24,230 bytes of room while "
            "preserving the complete result chain. On 7 December 2026, hosted run "
            "47785501977 (overview job 146515132492) measures 579,127 bytes once T-355 "
            "through T-361 are listed, past 575,000, so the ceiling moves to 625,000 as a "
            "measured choice, leaving 45,873 bytes of room. On 13 December 2026, once "
            "T-392 through T-397 join the register, the page measures 630,213 bytes "
            "locally, past 625,000, so the ceiling moved to 675,000 as a measured choice, "
            "leaving 44,787 bytes of room. On 19 December 2026, once T-424..T-429 join the "
            "register, hosted CI on PR #1340 measures 687,471 bytes, past 675,000, so the "
            "ceiling moves to 725,000 as a measured choice, leaving 37,529 bytes of room. "
            "On 20 December 2026, once T-180 is promoted to V3/C3 alongside companion audit "
            "T-456 (#1350), the page measures 711,333 bytes locally, so the ceiling moves "
            "to 750,000 as a measured choice, leaving 38,667 bytes of headroom. "
            "This is a byte measurement only; the timing remains owed under think-v4me."
        ),
    ),
    "result/t-456.html": (
        840_000,
        (
            "Companion audit to T-180 covering the same 264 non-square counts (n = 50..323) "
            "and their complete result chain measures 704,783 bytes locally on 20 December "
            "2026, past the 300,000 default result ceiling; the ceiling moves to 750,000 as "
            "a measured choice matching result/t-180.html, leaving 45,217 bytes of headroom. "
            "Byte measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-395.html": (
        405_000,
        (
            "Broad 41-count half-integer lower-bound scope history and prepared exact "
            "bounds measure 304,804 bytes locally on 13 December 2026, past the 300,000 "
            "default result ceiling; the ceiling moves to 350,000 as a measured choice, "
            "leaving 45,196 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-068.html": (
        560_000,
        (
            "The rectangle-density result's 34 counts, each with every register result on "
            "it, and prepared math measure 300,689 bytes on 2 November 2026, after T-184 and "
            "T-191 settled 76 and 95 among them, past the 300,000 a result page is given; "
            "the ceiling moved to 350,000 as a measured choice. On 12 December 2026, once "
            "T-391 joins the register at n = 26, the page measures 351,327 bytes locally, "
            "past 350,000, so the ceiling moves to 400,000 as a measured choice, leaving "
            "48,673 bytes of headroom. A byte measurement only; the page's timing is owed "
            "under think-v4me."
        ),
    ),
    "result/t-074.html": (
        550_000,
        (
            "Broad lower-bound scope history and prepared exact bounds measure 302,527 bytes "
            "locally on 12 December 2026 once T-391 joins the register at n = 26 (moving to "
            "350,000), 363,746 bytes locally on 19 December 2026 once Wave 2C "
            "(T-445..T-453) joins its counts (ceiling 405,000), and 405,685 bytes locally "
            "and in hosted run 51438343284 once T-469..T-476 (think-0qvx) join the "
            "register; the ceiling moves to 445,000 as a measured choice leaving 39,315 "
            "bytes of headroom. Byte measurement only; timing is owed under think-v4me."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 508,271 bytes in hosted run "
            "52445762874, so the ceiling moves to 550,000 as a measured choice leaving "
            "41,729 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-261.html": (
        850_000,
        (
            "The grade-C local minima at 233 counts, the scopes of its three evidence "
            "entries and prepared math measure 470,189 bytes on 31 October 2026, as T-124's "
            "roster of 178 configurations needs its own exception. Hosted run 44247789006 "
            "measures 502,411 bytes on 18 November 2026 at PR #1029's db76300d2, past 500,000 "
            "once its register list at 108 and 109 names T-327 (#1018) after #1009's "
            "thirteen results (T-314 to T-326), so the ceiling moves to 525,000 as a "
            "measured choice, 22,589 bytes of room, about nine more such rows at about 2.4 "
            "KB. On 7 December 2026, hosted run 47785501977 (overview job 146515132492) "
            "measures 528,069 bytes once T-355 through T-361 are listed, past 525,000, so "
            "the ceiling moves to 575,000 as a measured choice, leaving 46,931 bytes of "
            "room. On 10 December 2026, once T-382 through T-386 joined the register "
            "(PR #1190 overview CI), the page measures 577,511 bytes, past 575,000, so the "
            "ceiling moved to 625,000 as a measured choice, leaving 47,489 bytes of "
            "headroom. On 19 December 2026, once T-424..T-429 join the register, hosted CI "
            "on PR #1340 measures 626,617 bytes (ceiling 675,000). On 23 December 2026, "
            "once Wave 5B (T-463 across 30 counts) joins its scope chain, it measures "
            "689,841 bytes locally, so the ceiling moves to 725,000 as a measured choice "
            "leaving 35,159 bytes of headroom. A byte measurement only; the page's timing "
            "is owed under think-v4me."
        ),
    ),
    "result/t-463.html": (
        395_000,
        (
            "Thirty-count exact-side and strict local-minimality scope history (issue #1385) "
            "measures 304,197 bytes locally on 23 December 2026 at Wave 5B registration, "
            "past the 300,000 default result ceiling; the ceiling moves to 345,000 as a "
            "measured choice leaving 40,803 bytes of headroom. Byte measurement only; "
            "timing is owed under think-v4me."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 351,893 bytes in hosted run "
            "52445762874, so the ceiling moves to 395,000 as a measured choice leaving "
            "43,107 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-101.html": (
        485_000,
        (
            "The exact certificate at 109, its register list there and prepared math "
            "measure 300,939 bytes on 18 November 2026 at PR #1029's db76300d2 (hosted run "
            "44247789006), past the result budget of 300,000 once that list names T-327 "
            "(#1018), about 2.6 KB with its headline's prepared math. The ceiling moves to "
            "325,000 as a measured choice, room for about nine more such rows. On 7 December "
            "2026, hosted run 47814959378 measures 330,416 bytes once T-363 through T-366 "
            "join the register, past 325,000, so the ceiling moves to 375,000 as a measured "
            "choice, leaving 44,584 bytes of headroom. On 15 December 2026, hosted CI on PR "
            "#1268 measures 375,752 bytes once Wave 4 joins the register, past 375,000, so "
            "the ceiling moves to 425,000 as a measured choice, leaving 49,248 bytes of "
            "headroom. A byte measurement only; the page's "
            "timing is owed under think-v4me."
        ),
    ),
    "tutorial-advanced.html": (
        1_100_000,
        (
            "The advanced tutorial retains the original technical derivations and reference "
            "tables; the original complete authored text and prepared formulas measured "
            "771,603 bytes. On 17-19 December 2026, adding the asymptotic and "
            "infinite-family proof methods, expanded notation and vocabulary tables, "
            "open-questions references, and PR #1337 review updates (think-fb7m) took "
            "prepared HTML to 953,703 bytes (ceiling 975,000), and on 24-25 December 2026 "
            "applying the think-10om / Review E and Round 5 audit remediations "
            "(restoring Roth-Vaughan and Bian domains, Ryu projection/cutoff, n_2 "
            "provenance, W_m/n_2 notation, non-rung unregistered evidence wording, and "
            "c = 8 updates) takes prepared HTML to 1,031,370 bytes locally, inside the "
            "1,100,000 ceiling (68,630 bytes of headroom well below the hard two-megabyte "
            "limit; byte measurement only, timing was not re-measured)."
        ),
    ),
    "papers/n11-lower-bounds-explainer.html": (
        1_500_000,
        (
            "Four prepared font preferences and the authored paper content "
            "measure 1,417,498 bytes."
        ),
    ),
    "cases/26.html": (
        330_000,
        (
            "Measured 309,151 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 330,000 (20,849 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "cases/305.html": (
        320_000,
        (
            "Measured 300,234 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 320,000 (19,766 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-003.html": (
        325_000,
        (
            "Measured 302,633 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 325,000 (22,367 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-070.html": (
        415_000,
        (
            "Measured 347,361 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 370,000 (22,639 "
            "bytes headroom, well below the two-megabyte hard limit)."
            " On 29 December 2026, once the intake pass's T-576..T-585 (#1485 to #1494, PR "
            "#1495) join the register, it measures 373,642 bytes in hosted run "
            "52445762874, so the ceiling moves to 415,000 as a measured choice leaving "
            "41,358 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
    "result/t-071.html": (
        345_000,
        (
            "Measured 322,254 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 345,000 (22,746 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-082.html": (
        325_000,
        (
            "Measured 303,875 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 325,000 (21,125 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-161.html": (
        335_000,
        (
            "Measured 314,454 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 335,000 (20,546 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-162.html": (
        335_000,
        (
            "Measured 313,380 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 335,000 (21,620 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-225.html": (
        325_000,
        (
            "Measured 304,551 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 325,000 (20,449 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-257.html": (
        330_000,
        (
            "Measured 308,092 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 330,000 (21,908 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-387.html": (
        325_000,
        (
            "Measured 304,545 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 325,000 (20,455 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-445.html": (
        345_000,
        (
            "Measured 324,100 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 345,000 (20,900 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-485.html": (
        1_220_000,
        (
            "Measured 1,143,031 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 1,220,000 "
            "(76,969 bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-488.html": (
        425_000,
        (
            "Measured 400,331 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 425,000 (24,669 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-489.html": (
        330_000,
        (
            "Measured 308,020 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 330,000 (21,980 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-501.html": (
        430_000,
        (
            "Measured 403,922 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 430,000 (26,078 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-525.html": (
        325_000,
        (
            "Measured 304,057 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 325,000 (20,943 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "result/t-528.html": (
        375_000,
        (
            "Measured 352,887 bytes locally on 24 December 2026 after the T-477..T-529 "
            "historical literature backfill (think-pz9e); ceiling set to 375,000 (22,113 "
            "bytes headroom, well below the two-megabyte hard limit)."
        ),
    ),
    "cases/156.html": (
        350_000,
        (
            "The case page for 156 lists every registered result at its count; it measures "
            "306,990 bytes in hosted run 52445762874 on 29 December 2026 (PR #1495, the "
            "intake pass registering T-576..T-585), past the 300,000 default ceiling; the "
            "ceiling moves to 350,000 as a measured choice leaving 43,010 bytes of "
            "headroom. Byte measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-077.html": (
        350_000,
        (
            "The result fragment's broad scope history lists the results on its counts; it "
            "measures 305,905 bytes in hosted run 52445762874 on 29 December 2026 (PR "
            "#1495, the intake pass registering T-576..T-585), past the 300,000 default "
            "ceiling; the ceiling moves to 350,000 as a measured choice leaving 44,095 "
            "bytes of headroom. Byte measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-163.html": (
        350_000,
        (
            "The result fragment's broad scope history lists the results on its counts; it "
            "measures 306,541 bytes in hosted run 52445762874 on 29 December 2026 (PR "
            "#1495, the intake pass registering T-576..T-585), past the 300,000 default "
            "ceiling; the ceiling moves to 350,000 as a measured choice leaving 43,459 "
            "bytes of headroom. Byte measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-236.html": (
        345_000,
        (
            "The result fragment's broad scope history lists the results on its counts; it "
            "measures 304,330 bytes in hosted run 52445762874 on 29 December 2026 (PR "
            "#1495, the intake pass registering T-576..T-585), past the 300,000 default "
            "ceiling; the ceiling moves to 345,000 as a measured choice leaving 40,670 "
            "bytes of headroom. Byte measurement only; timing is owed under think-v4me."
        ),
    ),
    "result/t-584.html": (
        1_045_000,
        (
            "Karakuş's general lower bound B(n) has a 962-count scope (n = 37..1023, every "
            "nonsquare), the widest in the register, and its scope history renders a row "
            "per count; it measures 1,000,455 bytes in hosted run 52445762874 on 29 "
            "December 2026 (PR #1495, the intake pass registering T-576..T-585), past the "
            "300,000 default ceiling; the ceiling moves to 1,045,000 as a measured choice "
            "leaving 44,545 bytes of headroom. Byte measurement only; timing is owed under "
            "think-v4me."
        ),
    ),
}
PAGE_BUDGETS = {
    "page": 600_000,
    "record": 300_000,
    "result": 300_000,
    "paper": 800_000,
    "workbench": 600_000,
}
FOOTER = (
    "<!-- This document follows common-doc-guidelines.md.\n"
    "See github.com/jlevy/practical-prose and review guidelines before editing.\n-->\n"
)
KINDS = frozenset(
    {"page", "record", "result", "paper-file", "forwarder", "copy", "asset-file", "site-file"}
)
STATUSES = frozenset({"live", "forwarded", "withdrawn"})
HASHED_ASSET_PATTERN = (
    r"assets/(?:css/[a-zA-Z0-9_-]+\.[0-9a-f]{16}\.css"
    r"|js/[a-zA-Z0-9_-]+\.[0-9a-f]{16}\.js"
    r"|fonts/[a-zA-Z0-9_-]+\.[0-9a-f]{16}\.woff2)"
)
IMAGE_ASSET_PATTERN = r"assets/images/[a-zA-Z0-9_-]+\.[0-9a-f]{16}\.png"
TUTORIAL_IMAGE_ASSET_PATTERN = (
    r"assets/images/tutorial-(?:trump11|kingbird29)-overview\.[0-9a-f]{16}\.svg"
)
WORKBENCH_ASSET_PATTERN = "workbench/" + HASHED_ASSET_PATTERN
WORKBENCH_DATA_PATTERN = r"workbench/data/corpus\.[0-9a-f]{16}\.json"
ALLOWED_PATTERNS = frozenset(
    {
        HASHED_ASSET_PATTERN,
        IMAGE_ASSET_PATTERN,
        TUTORIAL_IMAGE_ASSET_PATTERN,
        WORKBENCH_ASSET_PATTERN,
        WORKBENCH_DATA_PATTERN,
    }
)
Checks = list[tuple[bool, str]]


@dataclass(frozen=True)
class SiteURL:
    """A physical output path, separate from the address readers and crawlers use."""

    path: str
    canonical: str
    kind: str
    generator: str
    producer: str
    first_published: str
    lastmod: str
    status: str = "live"
    target: str = ""
    tombstone: str = ""
    pattern: str = ""
    identity: dict[str, Any] | None = None
    amendments: tuple[dict[str, Any], ...] = ()


def canonical_path(path: str) -> str:
    return (
        path.removesuffix("index.html")
        if path == "index.html" or path.endswith("/index.html")
        else path
    )


def site_url() -> str:
    from devtools.render_overview import SITE_URL  # noqa: PLC0415

    return SITE_URL


def _valid_path(path: str, *, canonical: bool = False) -> bool:
    if not path and canonical:
        return True
    return (
        bool(path)
        and not path.startswith("/")
        and not any(character in path for character in "\\?#\x00")
        and all(part not in ("", ".", "..") for part in path.removesuffix("/").split("/"))
        and PurePosixPath(path).as_posix() == path.removesuffix("/")
    )


def _date(value: str) -> bool:
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def result_identity(record: Mapping[str, Any]) -> dict[str, Any]:
    """Bind an ID to claim scope and source publication, allowing wording corrections.

    Evidence and artifact IDs identify the work, not bytes of its evolving files.
    Confidence, headline, notes and review ratings are deliberately absent.
    """
    return {
        key: record.get(key)
        for key in (
            "kind",
            "scope",
            "established",
            "attribution",
            "builds_on",
            "evidence",
            "artifacts",
        )
    }


def hashed_asset_rows(day: str) -> list[SiteURL]:
    return [
        SiteURL(
            "assets/{css,js,fonts}/*.{hash}.{ext}",
            "",
            "asset-file",
            "devtools.site_assets:shared",
            "shared",
            day,
            day,
            pattern=HASHED_ASSET_PATTERN,
        ),
        SiteURL(
            "assets/images/*.{hash}.png",
            "",
            "asset-file",
            "devtools.site_assets:shared",
            "overview",
            day,
            day,
            pattern=IMAGE_ASSET_PATTERN,
        ),
        SiteURL(
            "assets/images/tutorial-{trump11,kingbird29}-overview.{hash}.svg",
            "",
            "asset-file",
            "devtools.site_documents:tutorial_packing_images",
            "overview",
            day,
            day,
            pattern=TUTORIAL_IMAGE_ASSET_PATTERN,
        ),
    ]


def _result_dates(record: Mapping[str, Any]) -> tuple[str, str]:
    registered = str(record["registered"])
    return registered, max(
        [registered, *(str(change["date"]) for change in record.get("amendments", []))]
    )


def _new_row(
    path: str,
    kind: str,
    producer: str,
    generator: str,
    *,
    first: str = REGISTRATION_DATE,
    lastmod: str,
    target: str = "",
    identity: dict[str, Any] | None = None,
) -> SiteURL:
    return SiteURL(
        path,
        canonical_path(target or path),
        kind,
        generator,
        producer,
        first,
        lastmod,
        status="forwarded" if kind == "forwarder" else "live",
        target=target,
        identity=identity,
    )


def derive_registry(previous: Sequence[SiteURL] | None = None) -> list[SiteURL]:
    """Builder declarations and retained registrations, without rendering site pages."""
    from devtools import (  # noqa: PLC0415
        overview_data,
        paper_front,
        render_contributors,
        render_overview,
    )
    from devtools.check_source_coverage import scope_contains  # noqa: PLC0415
    from devtools.render_n11_lower_bounds_explainer import COMPOSITE_ASSETS  # noqa: PLC0415
    from devtools.render_research_tables import load_cases  # noqa: PLC0415
    from devtools.site_horizons import EXTENDED_HORIZON_MAX_N  # noqa: PLC0415
    from sqpack.known_best import (  # noqa: PLC0415
        COMPOSITE_PDF_EDITION_DATE,
        KNOWN_BEST_CORPUS,
        PUBLISHED_COMPOSITE_PDF_NAMES,
    )
    from sqpack.release import PUBLICATION_DATE  # noqa: PLC0415

    day = paper_front.iso_date(PUBLICATION_DATE)
    # Download registration follows the declared PDF edition, independently of the
    # source-data edition and the wall clock. Retained URL history is handled below.
    pdf_edition_day = date.fromisoformat(COMPOSITE_PDF_EDITION_DATE).isoformat()
    dated_pdfs = frozenset(PUBLISHED_COMPOSITE_PDF_NAMES.values())
    records = cast(
        dict[str, Any], load_yaml(overview_data.RESULTS.read_text(encoding="utf-8"))
    )["results"]
    rows = [
        _new_row(path, "page", "overview", "devtools.render_overview:render_all", lastmod=day)
        for path in render_overview.PAGES
    ]
    # Profiles were registered under `contributors/` on 2026-10-10 and moved to
    # `profiles/` on 2026-10-13 (think-0v2c); the old addresses are `MOVED_PAGES` forwarders.
    rows += [
        _new_row(
            path,
            "page",
            "overview",
            "devtools.render_contributors:contributor_pages",
            first="2026-10-13",
            lastmod=max(day, "2026-10-13"),
        )
        for path in render_contributors.page_paths()
    ]
    for record in records:
        first, revised = _result_dates(record)
        rows.append(
            _new_row(
                f"result/{record['id'].lower()}.html",
                "result",
                "overview",
                "devtools.render_overview:result_fragments",
                first=first,
                lastmod=revised,
                identity=result_identity(record),
            )
        )
    core_cases = load_cases()
    for case in core_cases:
        n = case["n"]
        dates = [str(case.get("source_reviewed", FIRST_SITE_DATE))]
        dates.extend(
            _result_dates(record)[1] for record in records if scope_contains(record["scope"], n)
        )
        rows.append(
            _new_row(
                f"cases/{n}.html",
                "record",
                "overview",
                "devtools.render_case_pages:case_records",
                first=REGISTRATION_DATE,
                lastmod=max(dates),
            )
        )
    if (
        core_cases
        and max(int(case["n"]) for case in core_cases) == KNOWN_BEST_CORPUS.last_n
        and KNOWN_BEST_CORPUS.last_n < EXTENDED_HORIZON_MAX_N
    ):
        for n in range(KNOWN_BEST_CORPUS.last_n + 1, EXTENDED_HORIZON_MAX_N + 1):
            rows.append(
                _new_row(
                    f"cases/{n}.html",
                    "record",
                    "overview",
                    "devtools.render_n1024_cases:render_extended_case_pages",
                    first=pdf_edition_day,
                    lastmod=pdf_edition_day,
                )
            )
    for paper in render_overview.PAPERS:
        front = importlib.import_module(paper.module).FRONT
        first = paper_front.iso_date(front.dates[0].day)
        revised = paper_front.iso_date(paper_front.revised(front))
        for extension in (".html", ".md", ".pdf"):
            rows.append(
                _new_row(
                    render_overview.paper_path(paper.slug, extension),
                    "paper-file",
                    "paper:" + paper.slug,
                    paper.module + ":main",
                    first=first,
                    lastmod=revised,
                )
            )
    rows += [
        _new_row(
            old,
            "forwarder",
            "overview",
            "devtools.render_overview:forwarder_pages",
            lastmod=day,
            target=new,
        )
        for old, new in render_overview.MOVED_PAGES
    ]
    rows += [
        _new_row(
            old,
            "copy",
            "assembly",
            "devtools.preview_site:copy_moved_files",
            lastmod=day,
            target=new,
        )
        for old, new in render_overview.MOVED_FILES
    ]
    rows += [
        _new_row(
            path.name,
            "asset-file",
            "paper:" + render_overview.N11_LOWER_BOUNDS_EXPLAINER,
            "devtools.render_n11_lower_bounds_explainer:write",
            first=pdf_edition_day if path.name in dated_pdfs else REGISTRATION_DATE,
            lastmod=pdf_edition_day if path.name in dated_pdfs else day,
        )
        for path in COMPOSITE_ASSETS
    ]
    rows += [
        _new_row(
            name,
            "asset-file",
            "overview",
            "devtools.render_overview:write_poster_1024_files",
            first=pdf_edition_day,
            lastmod=pdf_edition_day,
        )
        for name in render_overview.POSTER_1024_FILES
    ]
    rows += [
        _new_row(
            name,
            "asset-file",
            "overview",
            "devtools.render_overview:write_pose_bundle_files",
            first=pdf_edition_day,
            lastmod=pdf_edition_day,
        )
        for name in render_overview.ATLAS_DATA_FILES
    ]
    rows.append(
        _new_row(
            render_overview.SOCIAL_CARD,
            "asset-file",
            "overview",
            "devtools.social_card:write",
            lastmod=day,
        )
    )
    rows.append(
        _new_row(
            "workbench/index.html",
            "page",
            "workbench",
            "devtools.build_site:build",
            lastmod=day,
        )
    )
    rows += hashed_asset_rows(day)
    rows += [
        SiteURL(
            "workbench/assets/{css,js,fonts}/*.{hash}.{ext}",
            "",
            "asset-file",
            "devtools.build_site:build",
            "workbench",
            REGISTRATION_DATE,
            day,
            pattern=WORKBENCH_ASSET_PATTERN,
        ),
        SiteURL(
            "workbench/data/corpus.{hash}.json",
            "",
            "asset-file",
            "devtools.build_site:build",
            "workbench",
            REGISTRATION_DATE,
            day,
            pattern=WORKBENCH_DATA_PATTERN,
        ),
    ]
    for path in ("404.html", "sitemap.xml"):
        rows.append(
            _new_row(
                path,
                "site-file",
                "overview",
                "devtools.site_urls:write_crawl_files",
                lastmod=day,
            )
        )
    if paths := getattr(render_overview, "support_file_paths", None):
        rows += [
            _new_row(
                path,
                "asset-file",
                "overview",
                "devtools.render_overview:support_files",
                lastmod=day,
            )
            for path in paths()
        ]
    retained = {row.path: row for row in previous or ()}
    current: dict[str, SiteURL] = {}
    for declared in rows:
        row = declared
        if row.path in current:
            raise ValueError(f"duplicate builder URL: {row.path}")
        if old := retained.pop(row.path, None):
            row = replace(row, first_published=old.first_published, amendments=old.amendments)
            if row.amendments:
                row = replace(
                    row,
                    lastmod=max(
                        row.lastmod, *(str(change["date"]) for change in row.amendments)
                    ),
                )
        current[row.path] = replace(row, lastmod=max(row.lastmod, row.first_published))
    for old in retained.values():
        if old.status == "live":
            raise ValueError(
                f"removed live URL {old.path}: retain a forwarder or a withdrawn tombstone"
            )
        current[old.path] = old
    result = sorted(current.values(), key=lambda row: row.path)
    _require_valid(result)
    if previous is not None:
        failed = [message for passed, message in check_history(result, previous) if not passed]
        if failed:
            raise ValueError("\n".join(failed))
    return result


def _parse_row(record: dict[str, Any]) -> SiteURL:
    return SiteURL(**{**record, "amendments": tuple(record.get("amendments", []))})


def load_registry(path: Path = REGISTRY) -> list[SiteURL]:
    document = cast(dict[str, Any], load_yaml(path.read_text(encoding="utf-8")))
    if document.get("version") != 1:
        raise ValueError("site URL registry version must be 1")
    rows = [_parse_row(row) for row in document["urls"]]
    _require_valid(rows)
    return rows


def render_registry(rows: Sequence[SiteURL]) -> str:
    records = []
    for row in rows:
        record = asdict(row)
        records.append(
            {
                key: value
                for key, value in record.items()
                if key == "canonical" or value not in ("", None, ())
            }
        )
    return (
        "# Generated by devtools.site_urls; retain withdrawn URLs and dated amendments.\n"
        + yaml.safe_dump(
            {"version": 1, "urls": records}, allow_unicode=True, sort_keys=False, width=96
        )
    )


def render_document(rows: Sequence[SiteURL]) -> str:
    lines = [
        "# Published Site URLs",
        "",
        (
            "Generated from builder declarations and the "
            "[URL register](../../packing/site-urls.yaml)."
        ),
        (
            "See [The Published Site](../../development.md#the-published-site) "
            "for changes and validation."
        ),
        "",
        "Physical paths identify output files. Canonical paths identify reader addresses.",
        "Patterns admit declared namespaces, file types and sixteen-digit asset names.",
        "",
        (
            "| Physical path | Canonical path | Kind | Producer | First published | "
            "Last modified | Status / target |"
        ),
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        status = row.status + (" → " + row.target if row.target else "")
        cells = (
            row.path,
            row.canonical or ("—" if row.pattern else "/"),
            row.kind,
            row.producer,
            row.first_published,
            row.lastmod,
            status,
        )
        lines.append("| " + " | ".join(cell.replace("|", r"\|") for cell in cells) + " |")
    lines += ["", "## HTML Byte Budgets", "", "| Family | Bytes |", "| --- | ---: |"]
    lines += [f"| {family} | {limit:,} |" for family, limit in PAGE_BUDGETS.items()]
    lines += [f"| Every HTML file, hard limit | {HARD_HTML_LIMIT:,} |", ""]
    lines += [
        "### Measured exceptions",
        "",
        "| Physical path | Bytes | Reason |",
        "| --- | ---: | --- |",
    ]
    lines += [
        f"| {path} | {limit:,} | {reason} |"
        for path, (limit, reason) in sorted(PAGE_BUDGET_EXCEPTIONS.items())
    ]
    lines += ["", FOOTER.rstrip(), ""]
    return "\n".join(lines)


def _target_path(target: str) -> str:
    return (
        target.removesuffix("/") + "/index.html"
        if target.endswith("/")
        else target or "index.html"
    )


def validate_registry(rows: Sequence[SiteURL]) -> Checks:
    checks: Checks = [
        (
            0 < limit <= HARD_HTML_LIMIT and bool(reason.strip()),
            f"budget exception {path}: measured reason and ceiling within hard limit",
        )
        for path, (limit, reason) in PAGE_BUDGET_EXCEPTIONS.items()
    ]
    paths = {row.path: row for row in rows}
    checks.append((len(paths) == len(rows), "registry: unique physical paths"))
    for row in rows:
        valid = (
            row.kind in KINDS
            and row.status in STATUSES
            and bool(row.generator)
            and bool(row.producer)
        )
        valid = (
            valid
            and _date(row.first_published)
            and _date(row.lastmod)
            and row.first_published <= row.lastmod
        )
        if row.pattern:
            valid = (
                valid
                and row.kind == "asset-file"
                and row.pattern in ALLOWED_PATTERNS
                and row.status == "live"
            )
        else:
            valid = valid and _valid_path(row.path)
        valid = valid and (
            row.canonical.startswith("https://") or _valid_path(row.canonical, canonical=True)
        )
        checks.append(
            (
                valid,
                f"registry {row.path}: valid path, producer, dates and constrained pattern",
            )
        )
        if not row.pattern and not row.canonical.startswith("https://"):
            checks.append(
                (
                    _target_path(row.canonical) in paths,
                    f"{row.path}: canonical destination {row.canonical or '/'} registered",
                )
            )
        if row.status == "withdrawn":
            checks.append(
                (
                    bool(row.tombstone.strip()) and row.path.endswith(".html"),
                    f"withdrawn {row.path}: HTML tombstone explains the disposition",
                )
            )
        if row.status == "forwarded" or row.kind == "copy":
            checks.append((bool(row.target), f"{row.path}: forwarder/copy has a target"))
        if row.target:
            checks += _target_checks(row, paths)
        if row.kind == "result":
            checks.append(
                (row.identity is not None, f"result {row.path}: semantic identity retained")
            )
        for amendment in row.amendments:
            checks.append(
                (
                    _date(str(amendment.get("date", "")))
                    and bool(amendment.get("reason"))
                    and isinstance(amendment.get("previous"), dict),
                    f"{row.path}: dated amendment with reason and previous identity",
                )
            )
            if "historical_target" in amendment:
                target = amendment["historical_target"]
                title = amendment.get("historical_title")
                checks.append(
                    (
                        isinstance(target, str)
                        and _valid_path(target)
                        and isinstance(title, str)
                        and bool(title.strip()),
                        f"{row.path}: historical amendment has a local target and reader title",
                    )
                )
                if isinstance(target, str):
                    checks += _target_checks(replace(row, target=target), paths)
    return checks


def _target_checks(row: SiteURL, paths: Mapping[str, SiteURL]) -> Checks:
    checks: Checks = []
    seen = {row.path}
    target = row.target
    while target:
        if target.startswith("https://"):
            parsed = urlsplit(target)
            checks.append(
                (
                    bool(parsed.netloc) and not parsed.username and not parsed.password,
                    f"{row.path}: explicit external HTTPS target",
                )
            )
            break
        path = _target_path(target)
        if path in seen:
            checks.append((False, f"{row.path}: redirect cycle through {path}"))
            break
        seen.add(path)
        destination = paths.get(path)
        if destination is None or destination.pattern:
            checks.append((False, f"{row.path}: unknown target {target}"))
            break
        checks.append((True, f"{row.path}: target {target} registered"))
        target = destination.target
    return checks


def _require_valid(rows: Sequence[SiteURL]) -> None:
    failed = [line for passed, line in validate_registry(rows) if not passed]
    if failed:
        raise ValueError("\n".join(failed))


def check_history(current: Sequence[SiteURL], baseline: Sequence[SiteURL]) -> Checks:
    checks = validate_registry(current)
    paths = {row.path: row for row in current}
    for old in baseline:
        row = paths.get(old.path)
        checks.append(
            (
                row is not None,
                f"history {old.path}: {'retained' if row else 'removed registration'}",
            )
        )
        if row is None:
            continue
        checks.append(
            (
                row.first_published == old.first_published,
                f"history {old.path}: first publication retained",
            )
        )
        if old.identity is not None:
            prefix_retained = row.amendments[: len(old.amendments)] == old.amendments
            unchanged = row.identity == old.identity and prefix_retained
            amendment = row.amendments[len(old.amendments) :]
            amended = (
                prefix_retained
                and len(amendment) == 1
                and amendment[0].get("previous") == old.identity
            )
            checks.append(
                (prefix_retained, f"history {old.path}: complete amendment prefix retained")
            )
            checks.append(
                (
                    unchanged or amended,
                    f"history {old.path}: semantic identity unchanged or explicitly amended",
                )
            )
    return checks


def page_budget(row: SiteURL) -> int:
    if exception := PAGE_BUDGET_EXCEPTIONS.get(row.path):
        return exception[0]
    family = (
        "paper"
        if row.kind == "paper-file"
        else "workbench"
        if row.producer == "workbench"
        else row.kind
    )
    return PAGE_BUDGETS.get(family, PAGE_BUDGETS["page"])


def check_site(
    directory: Path,
    rows: Sequence[SiteURL] | None = None,
    *,
    partial: bool = False,
    producers: Sequence[str] = (),
) -> Checks:
    """Closed-world physical outputs and budgets, scoped only by explicit producers."""
    rows = list(rows) if rows is not None else load_registry()
    if partial and not producers:
        raise ValueError("a partial build must name at least one producer")
    known = {row.producer for row in rows} - {"shared"}
    if set(producers) - known or (producers and not partial):
        raise ValueError(f"unknown or unscoped producer selection: {producers}")
    checks = validate_registry(rows)
    selected = set(producers)
    paths = {row.path: row for row in rows if not row.pattern}
    patterns = [row for row in rows if row.pattern]
    observed: set[str] = set()
    for file in sorted(directory.rglob("*")):
        name = file.relative_to(directory).as_posix()
        if file.is_symlink():
            checks.append((False, f"site {name}: symlink is outside the publication contract"))
            continue
        if not file.is_file():
            continue
        observed.add(name)
        row = paths.get(name) or next(
            (item for item in patterns if re.fullmatch(item.pattern, name)), None
        )
        checks.append(
            (row is not None, f"site {name}: {'registered' if row else 'unregistered file'}")
        )
        if name.endswith(".html"):
            size = file.stat().st_size
            checks.append(
                (
                    size <= HARD_HTML_LIMIT,
                    f"HTML {name}: {size} bytes, hard limit {HARD_HTML_LIMIT}",
                )
            )
            if row:
                budget = page_budget(row)
                checks.append((size <= budget, f"HTML {name}: {size} bytes, budget {budget}"))
    for row in paths.values():
        if not partial or row.producer in selected:
            checks.append(
                (
                    row.path in observed,
                    (
                        f"site {row.path}: required {row.producer} output "
                        f"{'present' if row.path in observed else 'missing'}"
                    ),
                )
            )
    for row in patterns:
        if not partial or row.producer in selected:
            present = any(re.fullmatch(row.pattern, name) for name in observed)
            checks.append(
                (
                    present,
                    (
                        f"site {row.path}: required {row.producer} namespace "
                        f"{'present' if present else 'missing'}"
                    ),
                )
            )
    return checks


def render_sitemap(rows: Sequence[SiteURL]) -> str:
    root = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for row in sorted(rows, key=lambda item: item.canonical):
        if (
            row.status != "live"
            or row.kind not in ("page", "record", "result", "paper-file")
            or (row.kind == "paper-file" and not row.path.endswith(".html"))
        ):
            continue
        item = SubElement(root, "url")
        SubElement(item, "loc").text = site_url() + row.canonical
        SubElement(item, "lastmod").text = row.lastmod
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n' + tostring(root, encoding="unicode") + "\n"
    )


def alias_target(path: str, rows: Sequence[SiteURL]) -> str | None:
    """Only named result/case aliases, resolving to a retained registration."""
    paths = {row.path for row in rows if row.kind in ("record", "result") and not row.pattern}
    if match := re.fullmatch(r"cases/(?:n-)?0*(\d+)\.html", path):
        target = f"cases/{int(match[1])}.html"
    elif match := re.fullmatch(r"result/[Tt]-(\d{3})\.html", path):
        target = f"result/t-{match[1]}.html"
    else:
        return None
    return target if target in paths else None


def render_not_found(rows: Sequence[SiteURL]) -> tuple[str, dict[str, bytes]]:
    from devtools import render_overview, site_assets  # noqa: PLC0415

    shared = site_assets.shared()
    bundle = shared.assets
    script = bundle.script_file(PACKING / "devtools/overview/not-found.js")
    root = urlsplit(site_url()).path
    config = json.dumps(
        {
            "cases": sorted(
                int(row.path.split("/")[1].removesuffix(".html"))
                for row in rows
                if row.kind == "record"
            ),
            "results": sorted(row.path for row in rows if row.kind == "result"),
            "rows": sorted(
                Path(row.path).stem
                for row in rows
                if row.kind == "result" and row.status == "live"
            ),
            "allResults": "results.html"
            if any(row.path == "results.html" and row.status == "live" for row in rows)
            else None,
        },
        separators=(",", ":"),
    ).replace("<", r"\u003c")
    page = (
        "<!doctype html>\n"
        f'<html lang="en" data-site-root="{escape(root)}"><head>'
        '<meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Page Not Found · {escape(render_overview.PROJECT_NAME)}</title>"
        '<meta name="robots" content="noindex, max-image-preview:large">'
        f'<link rel="stylesheet" href="{root}assets/{shared.kpress_css.output_path}">'
        f'<link rel="icon" type="image/svg+xml" href="{root}favicon.svg">'
        f'<link rel="icon" type="image/png" sizes="48x48" href="{root}favicon-48.png">'
        f'<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">'
        "</head><body><main>"
        "<h1>Page Not Found</h1><p>This address does not identify a published page.</p>"
        f'<p><a href="{root}">The Squares Project</a></p></main>'
        f'<script type="application/json" id="site-url-aliases">{config}</script>'
        f'<script src="{root}assets/{script.output_path}"></script></body></html>\n'
    )
    files = bundle.referenced([page.replace(root + "assets/", "assets/")])
    return page, files


def render_tombstone(row: SiteURL) -> str:
    target = row.target if row.target.startswith("https://") else site_url() + row.target
    replacement = (
        f'<p>Replacement: <a href="{escape(target)}">{escape(row.target)}</a>.</p>'
        if row.target
        else ""
    )
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>Withdrawn Address · The Squares Project</title>"
        '<meta name="robots" content="noindex, max-image-preview:large">'
        f'<link rel="canonical" href="{escape(site_url() + row.canonical)}">'
        "</head><body><main><h1>Withdrawn Address</h1>"
        f"<p>{escape(row.tombstone)}</p>{replacement}"
        f'<p><a href="{escape(site_url())}">The Squares Project</a></p>'
        "</main></body></html>\n"
    )


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as output:
        output.write_text(text, encoding="utf-8")


def crawl_files(
    rows: Sequence[SiteURL] | None = None,
) -> tuple[dict[str, str], dict[str, bytes]]:
    """The overview producer's crawl pages, retained withdrawals and shared assets."""
    rows = list(rows) if rows is not None else load_registry()
    _require_valid(rows)
    page, assets = render_not_found(rows)
    files = {"sitemap.xml": render_sitemap(rows), "404.html": page}
    files.update((row.path, render_tombstone(row)) for row in rows if row.status == "withdrawn")
    return files, assets


def write_crawl_files(directory: Path, rows: Sequence[SiteURL] | None = None) -> None:
    from devtools.site_assets import write_assets  # noqa: PLC0415

    files, assets = crawl_files(rows)
    for name, text in files.items():
        _write(directory / name, text)
    write_assets(directory, assets)


def _git_read(ref: str, path: str) -> str:
    result = subprocess.run(
        ["git", "show", f"{ref}:{path}"], cwd=REPO, text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError(f"cannot read historical {ref}:{path}: {result.stderr.strip()}")
    return result.stdout


def historical_registry(ref: str = "origin/main") -> list[SiteURL]:
    """Use the checked-in baseline; bootstrap old main from actual builder declarations."""
    exists = subprocess.run(
        ["git", "cat-file", "-e", f"{ref}:packing/site-urls.yaml"],
        cwd=REPO,
        capture_output=True,
        check=False,
    )
    if exists.returncode == 0:
        document = cast(dict[str, Any], load_yaml(_git_read(ref, "packing/site-urls.yaml")))
        return [_parse_row(row) for row in document["urls"]]
    return _seed_history(ref)


def _constants(source: str) -> dict[str, ast.expr]:
    constants: dict[str, ast.expr] = {}
    for statement in ast.parse(source).body:
        if (
            isinstance(statement, ast.AnnAssign)
            and isinstance(statement.target, ast.Name)
            and statement.value
        ):
            constants[statement.target.id] = statement.value
        elif isinstance(statement, ast.Assign):
            for target in statement.targets:
                if isinstance(target, ast.Name):
                    constants[target.id] = statement.value
    return constants


# The syntax reader returns once per supported AST node.
def _static(  # noqa: PLR0911
    node: ast.expr, constants: Mapping[str, ast.expr], names: Mapping[str, Any] | None = None
) -> Any:
    """Read declarations without importing or executing historical Python."""
    names = names or {}
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in names:
            return names[node.id]
        return _static(constants[node.id], constants, names)
    if isinstance(node, ast.JoinedStr):
        return "".join(
            str(
                _static(
                    part.value if isinstance(part, ast.FormattedValue) else part,
                    constants,
                    names,
                )
            )
            for part in node.values
        )
    if isinstance(node, ast.BinOp):
        left, right = (
            _static(node.left, constants, names),
            _static(node.right, constants, names),
        )
        return left / right if isinstance(node.op, ast.Div) else left + right
    if isinstance(node, (ast.Tuple, ast.List)):
        values: list[Any] = []
        for item in node.elts:
            if isinstance(item, ast.Starred):
                values.extend(_static(item.value, constants, names))
            else:
                values.append(_static(item, constants, names))
        return values
    if isinstance(node, ast.GeneratorExp) and len(node.generators) == 1:
        generator = node.generators[0]
        if isinstance(generator.target, ast.Name) and not generator.ifs:
            return [
                _static(node.elt, constants, {**names, generator.target.id: value})
                for value in _static(generator.iter, constants, names)
            ]
    if isinstance(node, ast.Attribute):
        if (
            isinstance(node.value, ast.Name)
            and node.value.id == "repo_links"
            and node.attr == "DEFECTS"
        ):
            return "defects.md"
        value = _static(node.value, constants, names)
        if node.attr == "name" and isinstance(value, Path):
            return value.name
    if isinstance(node, ast.Call):
        args = [_static(arg, constants, names) for arg in node.args]
        if isinstance(node.func, ast.Name):
            if node.func.id == "paper_path":
                return f"papers/{args[0]}{args[1] if len(args) > 1 else '.html'}"
            if node.func.id == "repo_url":
                return "https://github.com/jlevy/squares/blob/main/" + str(args[0])
        if isinstance(node.func, ast.Attribute) and node.func.attr in (
            "with_suffix",
            "with_name",
        ):
            value = _static(node.func.value, constants, names)
            if isinstance(value, Path):
                return (
                    value.with_suffix(args[0])
                    if node.func.attr == "with_suffix"
                    else value.with_name(args[0])
                )
    raise ValueError(f"unsupported historical declaration: {ast.dump(node)}")


def _historical_results(ref: str) -> list[dict[str, Any]]:
    """Latest semantic binding of every result ID ever recorded on the baseline branch."""
    revisions = subprocess.run(
        ["git", "log", "--format=%H", ref, "--", "packing/frontier/results.yaml"],
        cwd=REPO,
        text=True,
        capture_output=True,
        check=True,
    ).stdout.splitlines()
    request = "".join(revision + ":packing/frontier/results.yaml\n" for revision in revisions)
    response = subprocess.run(
        ["git", "cat-file", "--batch"],
        cwd=REPO,
        input=request.encode(),
        capture_output=True,
        check=True,
    ).stdout
    records: dict[str, dict[str, Any]] = {}
    first_published: dict[str, str] = {}
    cursor = 0
    for _revision in revisions:
        end = response.index(b"\n", cursor)
        header = response[cursor:end].split()
        if len(header) != 3 or header[1] != b"blob":
            raise ValueError("historical result register is missing from its recorded revision")
        size = int(header[2])
        text = response[end + 1 : end + 1 + size].decode()
        cursor = end + 2 + size
        document = cast(dict[str, Any], load_yaml(text))
        for result in document["results"]:
            record = dict(result)
            record.setdefault(
                "registered", record.get("established", document["last_reviewed"])
            )
            identifier = str(record["id"])
            # A scientific establishment date is not an earlier URL registration.
            if "registered" in result:
                registered = str(result["registered"])
                first_published[identifier] = min(
                    first_published.get(identifier, registered), registered
                )
            records.setdefault(identifier, record)
    return [
        {
            **record,
            "_url_first_published": first_published.get(identifier, str(record["registered"])),
        }
        for identifier, record in records.items()
    ]


def _historical_paper_dates(ref: str, module: str) -> tuple[str, str]:
    """Read the edition history and revision date without executing historical code.

    A review's original-proof date belongs to its source, not to the review's URL.
    Older review fronts omitted First published; their own version history retains it.
    """
    from devtools.paper_front import iso_date  # noqa: PLC0415

    release = _constants(_git_read(ref, "packing/src/sqpack/release.py"))
    paper = _constants(_git_read(ref, "packing/" + module.replace(".", "/") + ".py"))
    front = next(
        node
        for node in ast.walk(paper["FRONT"])
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "PaperFront"
    )
    version = next(keyword.value for keyword in front.keywords if keyword.arg == "version")
    pending = [version]
    visited: set[str] = set()
    histories: list[ast.Tuple] = []
    while pending:
        for node in ast.walk(pending.pop()):
            if not isinstance(node, ast.Name) or node.id not in release or node.id in visited:
                continue
            visited.add(node.id)
            value = release[node.id]
            if (
                isinstance(value, ast.Tuple)
                and value.elts
                and all(
                    isinstance(entry, ast.Call)
                    and isinstance(entry.func, ast.Name)
                    and entry.func.id == "PublicationHistoryEntry"
                    for entry in value.elts
                )
            ):
                histories.append(value)
            else:
                pending.append(value)
    if len(histories) != 1:
        raise ValueError(f"historical {module} has no unique edition history")
    first = min(
        iso_date(str(_static(keyword.value, release)))
        for entry in histories[0].elts
        if isinstance(entry, ast.Call)
        for keyword in entry.keywords
        if keyword.arg == "first_published"
    )
    revision = next(
        node.args[1]
        for node in ast.walk(front)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "Dated"
        and len(node.args) == 2
        and isinstance(node.args[0], ast.Attribute)
        and node.args[0].attr == "REVISED"
    )
    return first, max(first, iso_date(str(_static(revision, {**release, **paper}))))


def _seed_history(ref: str) -> list[SiteURL]:
    constants = _constants(_git_read(ref, "packing/devtools/render_overview.py"))
    day = FIRST_SITE_DATE
    page_node = constants["PAGES"]
    if not isinstance(page_node, ast.Dict):
        raise TypeError("historical builder has no explicit PAGES dictionary")
    pages = [_static(key, constants) for key in page_node.keys if key is not None]
    pages += _static(constants["DOCUMENT_PAGES"], constants)
    rows = [
        _new_row(path, "page", "overview", "devtools.render_overview:render_all", lastmod=day)
        for path in pages
    ]
    for old, target in _static(constants["MOVED_PAGES"], constants):
        rows.append(
            _new_row(
                old,
                "forwarder",
                "overview",
                "devtools.render_overview:forwarder_pages",
                lastmod=day,
                target=target,
            )
        )
    for old, target in _static(constants["MOVED_FILES"], constants):
        rows.append(
            _new_row(
                old,
                "copy",
                "assembly",
                "devtools.preview_site:copy_moved_files",
                lastmod=day,
                target=target,
            )
        )
    papers = constants["PAPERS"]
    if not isinstance(papers, ast.Tuple):
        raise TypeError("historical PAPERS is not a declared tuple")
    for paper in papers.elts:
        if not isinstance(paper, ast.Call):
            raise TypeError("historical paper is not a PaperRecord")
        slug = next(_static(kw.value, constants) for kw in paper.keywords if kw.arg == "slug")
        module = next(
            _static(kw.value, constants) for kw in paper.keywords if kw.arg == "module"
        )
        first, revised = _historical_paper_dates(ref, module)
        for extension in (".html", ".md", ".pdf"):
            rows.append(  # noqa: PERF401 -- each output has its own registration
                _new_row(
                    f"papers/{slug}{extension}",
                    "paper-file",
                    "paper:" + slug,
                    "historical:paper",
                    first=first,
                    lastmod=revised,
                )
            )
    records = _historical_results(ref)
    for record in records:
        first, lastmod = _result_dates(record)
        first = str(record.get("_url_first_published", first))
        rows.append(
            _new_row(
                f"result/{record['id'].lower()}.html",
                "result",
                "overview",
                "devtools.render_overview:result_fragments",
                first=first,
                lastmod=lastmod,
                identity=result_identity(record),
            )
        )
    listing = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", ref, "packing/frontier"],
        cwd=REPO,
        text=True,
        capture_output=True,
        check=True,
    ).stdout
    for path in listing.splitlines():
        if match := re.fullmatch(r"packing/frontier/n-(\d+)\.md", path):
            rows.append(  # noqa: PERF401 -- filter and parse each historical declaration
                _new_row(
                    f"cases/{int(match[1])}.html",
                    "record",
                    "overview",
                    "devtools.render_case_pages:case_records",
                    first="2026-10-03",
                    lastmod=day,
                )
            )
    asset_constants = _constants(
        _git_read(ref, "packing/devtools/render_n11_lower_bounds_explainer.py")
    )
    assets = _static(
        asset_constants["COMPOSITE_ASSETS"],
        asset_constants,
        {"REPO": Path("/repo"), "PACKING": Path("/repo/packing")},
    )
    rows += [
        _new_row(
            path.name,
            "asset-file",
            "paper:n11-lower-bounds-explainer",
            "historical:composite-assets",
            lastmod=day,
        )
        for path in assets
    ]
    rows += [
        _new_row(
            _static(constants["SOCIAL_CARD"], constants),
            "asset-file",
            "overview",
            "devtools.social_card:write",
            lastmod=day,
        ),
        _new_row(
            "workbench/index.html",
            "page",
            "workbench",
            "devtools.build_site:build",
            lastmod=day,
        ),
        *hashed_asset_rows(day),
    ]
    return sorted(
        (
            replace(row, first_published=FIRST_SITE_DATE)
            if row.first_published == REGISTRATION_DATE
            and row.kind not in ("result", "paper-file")
            else row
            for row in rows
        ),
        key=lambda row: row.path,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="fail on registry/document drift")
    mode.add_argument(
        "--write", action="store_false", dest="check", help="write registry/document"
    )
    parser.add_argument("--history-ref", default="origin/main", help="retained URL baseline")
    args = parser.parse_args(argv)
    try:
        previous = (
            load_registry() if REGISTRY.is_file() else historical_registry(args.history_ref)
        )
        rows = derive_registry(previous)
        checks = check_history(rows, historical_registry(args.history_ref))
        for path, text in (
            (REGISTRY, render_registry(rows)),
            (DOCUMENT, render_document(rows)),
        ):
            if args.check:
                checks.append(
                    (
                        path.is_file() and path.read_text(encoding="utf-8") == text,
                        f"{path.relative_to(REPO)}: generated register current",
                    )
                )
            elif all(passed for passed, _message in checks):
                _write(path, text)
    except (ValueError, TypeError, KeyError, OSError) as error:
        print(f"FAIL URL registry: {error}")
        return 1
    failed = [line for passed, line in checks if not passed]
    for line in failed:
        print("FAIL " + line)
    print(f"URL registry: {len(rows)} rows, {len(failed)} failures")
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
