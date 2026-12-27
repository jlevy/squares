"""The declaration-driven importer of rational upper-bound reports, on its two packets.

Every test reads retained packets only; none needs the network.
"""

from __future__ import annotations

import functools
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
from collections.abc import Callable, Collection, Mapping
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
import yaml

from devtools import check_source_coverage as coverage_check
from devtools import check_standing, goebel_construction
from devtools import evand_arrangement_reports as kernel
from devtools import evand_exact_certificates as legacy
from devtools import upper_bound_reports as reports
from devtools import upper_bound_sharp_controls as sharp

COUZO = "couzo-exact-certificates-2026-10-09"
FANG = "fang-two-wedge-certificates-2026-10-10"
TRIO126 = "evand-trio126-2026-10-09"
PACKETS = (COUZO, FANG, TRIO126)
SQUISH_481 = "squish-481-third-request-2026-10-09"
DELEEUW = "ebdeleeuw-n70-refinement-2026-10-10"
#: Issues #503 and #504, PingYou Ltd's certificates at 207 and 153.
PINGYOU_503 = "pingyou-n207-certificate-2026-10-11"
PINGYOU_504 = "pingyou-n153-certificate-2026-10-11"
DERIVED = (SQUISH_481, DELEEUW, PINGYOU_503, PINGYOU_504)
MISHAPOLK = "mishapolk-decimal-poses-2026-10-09"
#: Issues #488 and #489, two retained Evan Daniel format releases of the same afternoon.
COUZO_488 = "couzo-certificates-2026-10-10"
HUNT3 = "evand-record-hunt3-2026-10-10"
#: Evan Daniel's regularized record lists: fifteen upstream gzip certificates, no issue.
REGULARIZED = "evand-regularized-2026-10-10"
#: Issue #505, Robert Barnett's refinements kept as derived facts, and issue #501, Daniil
#: Ostashev's sqcert records retained under their MIT licence.
BARNETT = "barnett-refinements-2026-10-11"
OSTASHEV = "dostashev-records-2026-10-11"
#: Issue #500, SQUISH's fourth request, kept as derived facts; #506 is smaller at 304 and 305.
SQUISH_500 = "squish-500-fourth-request-2026-10-11"
#: Issue #506: Couzo's next release, two counts in the corpus and nine beyond it.
COUZO_506 = "couzo-certificates-2026-10-11"
#: Issue #567: PingYou Ltd's n261, whose squares touch the box and each other exactly.
PINGYOU_261 = "pingyou-n261-refinement-2026-10-12"
#: PingYou Ltd's releases of 12 October (#564, #566 to #569, and the refinements posted on
#: #503 and #504), one derived-only packet each; ``test_upper_bound_reports_pingyou_1012``.
PINGYOU_1012 = (
    "pingyou-n302-certificate-2026-10-12",
    "pingyou-n153-refinement-2026-10-12",
    "pingyou-n207-refinement-2026-10-12",
    "pingyou-n146-refinement-2026-10-12",
    PINGYOU_261,
    "pingyou-n105-refinement-2026-10-12",
    "pingyou-n272-refinement-2026-10-12",
)
#: Issue #561 at 0fa0e0d, and issues #583 and #586 at b85dee2, which also holds five
#: certificates no issue names: Couzo's releases of 12 and 13 October.
COUZO_561 = "couzo-certificates-2026-10-12"
COUZO_586 = "couzo-certificates-2026-10-13"
#: Issues #573 and #593: Mishapolk's 19 certificates at 336bdf5 and 73 at 46f638c, kept as
#: derived facts; #593's sides are admitted at its census's exact fractions.
MISHAPOLK_573 = "mishapolk-exact-certificates-2026-10-12"
MISHAPOLK_593 = "mishapolk-records-2026-10-14"
#: Issues #562 and #575, Daniil Ostashev's next two releases, and #584 and #596, Evan
#: Daniel's compositions, every count of which lies beyond the corpus.
OSTASHEV_562 = "dostashev-compositions-2026-10-12"
OSTASHEV_575 = "dostashev-merged-bands-2026-10-13"
EVAND_584 = "evand-compositions-2026-10-13"
EVAND_596 = "evand-fresh-compositions-2026-10-14"
#: Evan Daniel's issue #702, its one count beyond the corpus, retained under MIT by the
#: #702 lane of 21 October (`test_upper_bound_reports_702`).
DANIEL_702 = "evand-n343-sweep-2026-10-20"
#: Amund Kristiansen's issue #798, fourteen dilation certificates beyond the corpus retained
#: under his CC0 1.0 dedication, twelve of them rows, by the #798 import lane of 24 October
#: (`test_upper_bound_reports_798`).
KRISTIANSEN_798 = "amundsk-issue798-2026-10-24"
#: Amund Kristiansen's issue #819, one dilation certificate at 344, beyond the corpus,
#: retained under the CC0 1.0 dedication the gist states, a row, by the intake records of
#: 26 October (`test_upper_bound_reports_819`).
KRISTIANSEN_819 = "amundsk-issue819-2026-10-25"
#: The packets that request nothing inside the corpus, so plan no register entry.
BEYOND_ONLY = (
    EVAND_584,
    EVAND_596,
    DANIEL_702,
    KRISTIANSEN_798,
    KRISTIANSEN_819,
    "de-winter-issue941-2026-11-10",
    "de-winter-issue942-2026-11-10",
    "de-winter-a0c4fc8-2026-11-10",
    "de-winter-issue979-2026-11-14",
)
#: Issue #528, Ostashev's three compositions in sqcert, and issue #529, Rio Calle's n = 102
#: layout, whose exact certificate is derived here (`test_upper_bound_reports_528_529`).
OSTASHEV_528 = "dostashev-records-2026-10-12"
CALLE = "riocalle-n102-2026-10-12"
#: Issue #552, Evan Daniel's s(154) in his own text format (`test_upper_bound_reports_552`).
DANIEL_552 = "evand-n154-2026-10-12"
#: Issue #583's seven certificates at 4596670 that #586 replaced at b85dee2, and #570's
#: 154 by its digest, retained by the records lane of 14 October.
COUZO_583 = "couzo-issue583-2026-10-13"
#: Issue #606, Evan Daniel's s(146), and Mykhailo Polkovskyi's 70a033f, which no issue
#: reports, kept as derived facts: the evening intake of 14 October
#: (`test_upper_bound_reports_606_70a033f`).
DANIEL_606 = "evand-n146-2026-10-14"
MISHAPOLK_70A = "mishapolk-kkt-refinements-2026-10-14"
#: PR #622, PingYou Ltd's N29 certificate in a release asset, kept as a derived fact: the
#: evening intake of 16 October (`test_upper_bound_reports_622`).
PINGYOU_622 = "pingyou-pr622-certificate-2026-10-15"
#: Evan Daniel's issues #669, #674 (opening and update), #659 and #664, retained under MIT
#: by the evand lane of 19 October (`test_upper_bound_reports_659_664_669_674`).
DANIEL_669 = "evand-n155-explorer-2026-10-17"
DANIEL_674 = "evand-n229-dilation-2026-10-17"
DANIEL_674_UPDATE = "evand-n229-dilation-update-2026-10-18"
DANIEL_659 = "evand-n236-2026-10-16"
DANIEL_664 = "evand-n271-2026-10-17"
#: Evan Daniel's issues #689 and #694, retained under MIT by the evand lane of 20 October
#: (`test_upper_bound_reports_689_694`).
DANIEL_689 = "evand-n308-2026-10-19"
DANIEL_694 = "evand-n154-sweep-2026-10-20"
#: Joost de Winter's issue #668, retained under MIT, read by the centre-basis JSON adapter
#: (`test_upper_bound_reports_668`).
DE_WINTER_668 = "de-winter-upper-bounds-227-229-260-2026-10-17"
#: Evan Daniel's issue #703, retained under MIT by the #703 lane of 21 October
#: (`test_upper_bound_reports_703`).
DANIEL_703 = "evand-n270-sweep-2026-10-20"
#: Evan Daniel's regularized lists at 0075967, which no issue reports, retained under MIT
#: by the views lane of 21 October (`test_upper_bound_reports_regularized_1020`).
DANIEL_REGULARIZED_1020 = "evand-regularized-2026-10-20"
#: Francisco Couzo's in-corpus rows of issues #670, #672 and #675, retained as factual data
#: by the think-ql4v stage 4 lane of 22 October (`test_upper_bound_reports_couzo_670_672_675`).
COUZO_670 = "couzo-issue670-2026-10-17"
COUZO_672 = "couzo-issue672-2026-10-17"
COUZO_675 = "couzo-issue675-2026-10-18"
#: Evan Daniel's issue #728, retained under MIT by the #728 lane of 22 October
#: (`test_upper_bound_reports_728`).
DANIEL_728 = "evand-n303-2026-10-22"
#: Mykhailo Polkovskyi's second 204 file of issue #719's release, retained under his
#: written grant by the #719 records lane of 23 October (`test_upper_bound_reports_n204`).
MISHAPOLK_N204 = "mishapolk-n204-2026-10-22"
#: Amund Kristiansen's issue #755, derived facts only, by the #755 lane of 23 October
#: (`test_upper_bound_reports_755`).
KRISTIANSEN_755 = "amundsk-n303-2026-10-23"
#: Francisco Couzo's 304 at fa6237e, read from the issue-763 packet's copy, and Evan
#: Daniel's exact descents at 8a8879a, which no issue reports, by the think-l49q lane of 24
#: October (`test_upper_bound_reports_l49q`).
COUZO_N304 = "couzo-n304-2026-10-23"
DANIEL_KAGGLE = "evand-kaggle-descents-2026-10-24"
#: Evan Daniel's issue #806 at d99925d, retained under MIT by the #806 import lane of 25
#: October (`test_upper_bound_reports_806`).
DANIEL_806 = "evand-n182-2026-10-25"
#: Evan Daniel's issue #824 at 1be69ca, unchanged at the pin 6067db5, retained under MIT by
#: the #824 import lane of 26 October (`test_upper_bound_reports_824`).
DANIEL_824 = "evand-n299-2026-10-26"
#: The intake pass of 31 October 2026, lane L2 (`test_upper_bound_reports_l2_1031`):
#: Polkovskyi's 23 October certificates and #846, Couzo's #843, a5a5d76 and #844, and
#: Daniel's #845 and his update to #824, each retained from its pin.
L2_1031 = (
    "mishapolk-1023-refinements-2026-10-30",
    "couzo-issue843-2026-10-28",
    "couzo-a5a5d76-2026-10-28",
    "couzo-issue844-2026-10-28",
    "evand-issue845-2026-10-29",
    "evand-n299-update-2026-10-29",
    "mishapolk-issue846-2026-10-30",
)
#: The intake pass's lane L36 of 4 November 2026 (`test_upper_bound_reports_l36_1104`):
#: Doğa Özden's #893 at 299 and #894 at 204, each retained from its pin on the submission
#: presumption, no licence being stated.
L36_1104 = ("ozden-s299-upper-bound-2026-11-03", "ozden-s204-upper-bound-2026-11-03")
#: The intake pass's lane L48 of 5 November 2026 (`test_upper_bound_reports_l48_1105`):
#: Kaelan Yim's #895 at 260, retained at vitamoon/vitamoon d11a8a1 under CC BY 4.0.
YIM_895 = "yim-s260-upper-bound-2026-11-05"
#: The intake pass's lane L51 of 5 November 2026 (`test_upper_bound_reports_l51_1105`):
#: Evan Daniel's #914 at seven counts, retained at evand/square-packing bb4cc78 under MIT,
#: and its six regularized views, pinned against the first packet's copies.
L51_1105 = ("evand-issue914-2026-11-05", "evand-issue914-views-2026-11-05")
#: The intake pass's lane L63 of 9 November 2026 (`test_upper_bound_reports_l63_1109`):
#: Doğa Özden's #927 to #931 at 232, 268, 299, 303 and 307, each a corner witness his lab
#: promoted to exact rationals with this repository's `packing-witness promote`, retained
#: under CC BY 4.0 and MIT.
L63_1109 = (
    "ozden-s232-upper-bound-2026-11-09",
    "ozden-s268-upper-bound-2026-11-09",
    "ozden-s299-upper-bound-2026-11-09",
    "ozden-s303-upper-bound-2026-11-09",
    "ozden-s307-upper-bound-2026-11-09",
)
#: The intake pass's lane L71 of 9 November 2026 (`test_upper_bound_reports_l71_1109`):
#: Doğa Özden's #935 and #936 at 172 and 270, each a corner witness his lab promoted to
#: exact rationals with this repository's `packing-witness promote` from a decimal pose
#: the packet retains, under CC BY 4.0 and MIT.
L71_1109 = ("ozden-s172-upper-bound-2026-11-09", "ozden-s270-upper-bound-2026-11-09")
#: The intake pass's lane L65 of 9 November 2026 (`test_upper_bound_reports_l65_1109`):
#: Kaelan Yim's certificates in his watched repository vitamoon/vitamoon, which no issue
#: reports, at the head ac14112 and the first n303 of 78eb9ea, retained as factual data.
L65_1109 = ("yim-certificates-2026-11-09", "yim-n303-2026-11-09")
#: The intake pass's lane L76 of 9 November 2026 (`test_upper_bound_reports_l76_1109`):
#: Doğa Özden's #938 at 199, his #935 witness at 172 (T-282) with an L of 27 unit grid
#: squares at side S172 + 1, under CC BY 4.0 and MIT. Its grid squares touch each other.
L76_1109 = "ozden-s199-upper-bound-2026-11-09"
#: The intake pass's lane L81 of 11 November 2026 (`test_upper_bound_reports_l81_1111`):
#: Doğa Özden's #943, #944, #945 and #947 at 156, 180, 268 and 269, each a corner witness
#: his lab promoted to exact rationals with this repository's `packing-witness promote`
#: from a decimal pose the packet retains, under CC BY 4.0 and MIT.
L81_1111 = (
    "ozden-s156-upper-bound-2026-11-10",
    "ozden-s180-upper-bound-2026-11-10",
    "ozden-s268-upper-bound-2026-11-10",
    "ozden-s269-upper-bound-2026-11-11",
)
#: The intake pass's lane L90 of 11 November 2026 (`test_upper_bound_reports_l90_1111`):
#: Joost de Winter's #941 at fifteen counts and #942 at sixteen, and the six of a0c4fc8
#: that #942's addendum reports, all beyond the corpus, retained under MIT. The borders of
#: #941's 539, 590, 794, 851, 867 and 910 touch the walls and each other.
L90_1111 = (
    "de-winter-issue941-2026-11-10",
    "de-winter-issue942-2026-11-10",
    "de-winter-a0c4fc8-2026-11-10",
)
#: The intake pass's lane L100 of 11 November 2026 (`test_upper_bound_reports_l100_1111`):
#: Doğa Özden's #954 at 179, a corner witness his lab promoted to exact rationals with this
#: repository's `packing-witness promote` from a decimal pose the packet retains, under
#: CC BY 4.0 and MIT.
L100_1111 = "ozden-s179-upper-bound-2026-11-11"
#: The intake pass's lane L104 of 11 November 2026 (`test_upper_bound_reports_l104_1111`):
#: Joost de Winter's #958, pinwheels at 132 and 157 in his watched repository
#: JoostdeWinter/square-packing at 6617869, each a rational centre-basis witness without
#: the schema's envelope, retained under MIT.
L104_1111 = ("de-winter-s132-upper-bound-2026-11-11", "de-winter-s157-upper-bound-2026-11-11")
#: The intake pass's lane L107 of 11 November 2026 (`test_upper_bound_reports_l107_1111`):
#: the same author's #959 at 179, a further arrangement of his #954 promoted the same way,
#: under CC BY 4.0 and MIT.
L107_1111 = "ozden-s179-issue959-2026-11-11"
#: The intake pass's lane L110 of 11 November 2026 (`test_upper_bound_reports_l110_1111`):
#: Doğa Özden's #960 at 237, promoted the same way, under CC BY 4.0 and MIT.
L110_1111 = "ozden-s237-upper-bound-2026-11-11"
#: The intake pass's lane L120 of 12 November 2026 (`test_upper_bound_reports_l120_1112`):
#: the same author's #962 at 269, a band below his #947 promoted the same way, under
#: CC BY 4.0 and MIT.
L120_1112 = "ozden-s269-issue962-2026-11-11"
#: The intake pass's lane L132 of 12 November 2026 (`test_upper_bound_reports_l132_1112`):
#: the same author's #967 at 269, a column-band design below his #962 promoted the same
#: way, under CC BY 4.0 and MIT.
L132_1112 = "ozden-s269-upper-bound-2026-11-12"
#: The intake pass's lane L154 of 14 November 2026 (`test_upper_bound_reports_l154_1114`):
#: Joost de Winter's #977 at 297, a rational centre-basis Witness/v2 whose verified claim
#: names no certificate, and his #979 at 332 and 409, beyond the corpus, that packing with
#: borders of axis-aligned squares, which touch the walls and each other; retained under MIT.
L154_1114 = ("de-winter-s297-upper-bound-2026-11-14", "de-winter-issue979-2026-11-14")
#: The intake pass's lane L160 of 14 November 2026 (`test_upper_bound_reports_l160_1114`):
#: Doğa Özden's #983 at 228, a column-band design below T-174 promoted the same way as his
#: #967, under CC BY 4.0 and MIT.
L160_1114 = "ozden-s228-upper-bound-2026-11-14"
#: The intake pass's lane L164 of 14 November 2026 (`test_upper_bound_reports_l164_1114`):
#: Roberto Ono's #984 at 228, five band periods cut from Francisco Couzo's 404, below T-300,
#: and #985 at 147, one period cut from Evan Daniel's 229, below 7 + 4 sqrt(2); the source's
#: harness JSON, read by ``ono-json``, under MIT.
L164_1114 = ("ono-issue984-2026-11-14", "ono-issue985-2026-11-14")
#: The intake pass's lane L170 of 15 November 2026 (`test_upper_bound_reports_l170_1115`):
#: jazivxt's #989 at 90, a window of shifted copies of a crop of Joost de Winter's 157, the
#: first below the 10 x 10 grid; Evan Daniel's text certificate, read by ``evand-cert``, its
#: repository with no licence, submitted by the account dpre4ai.
L170_1115 = "jazivxt-s90-upper-bound-2026-11-15"
#: The intake pass's lane L181 of 15 November 2026 (`test_upper_bound_reports_l181_1115`):
#: Joost de Winter's #997 at 90, which replaced his #996's certificate, a local-search
#: improvement of jazivxt's T-303; his centre-direction JSON, read by
#: ``center-direction-json``, under MIT.
L181_1115 = "de-winter-s90-upper-bound-2026-11-15"
#: The intake pass's lane L187 of 16 November 2026 (`test_upper_bound_reports_l187_1116`):
#: JoeGun's #1001 at 127, 204, 232, 264 and 305, his improvements of Tomas Kodaj's public
#: Kaggle packings; corner Witness/v2 files read by ``witness-corners``, under CC BY 4.0.
L187_1116 = "joegun-upper-bounds-2026-11-16"
#: The intake pass's lane c-import-1005-1117 of 17 November 2026
#: (`test_upper_bound_reports_i1_1117`): Doğa Özden's #1005 at 292, a column-band design
#: promoted the same way as his #983, under CC BY 4.0 and MIT; Joost de Winter's #1006 at
#: 292, below it, and his #1007 at 262 and 295, his centre-direction JSON read by
#: ``center-direction-json``, under MIT. The 295 house is T-193's algebraic side.
I1_1117 = (
    "ozden-s292-upper-bound-2026-11-16",
    "de-winter-s292-upper-bound-2026-11-16",
    "de-winter-upper-bounds-262-295-2026-11-16",
)
#: The intake pass of 17 November 2026, lane c-import-1009-1117
#: (`test_upper_bound_reports_1009`): Mykhailo Polkovskyi's #1009 at 13 counts,
#: centre/half-angle certificates read by ``evand-cert``, each held to the source's
#: Witness/v2 corner file, under MIT.
ISSUE_1009 = "mishapolk-issue1009-2026-11-16"
#: The intake pass of 20 November 2026, lane c7-pointers (the issue 1012 section below):
#: Joost de Winter's exact transcription of Tomáš Kodaj's 109 (#1012), a corner Witness/v2
#: numbered from 0, read by ``witness-corners`` with ``first_id`` 0, under CC0 and MIT.
ISSUE_1012 = "de-winter-kodaj-n109-2026-11-18"
#: The intake pass's lane w6-dewinter-1118 of 18 November 2026
#: (`test_upper_bound_reports_w6_1118`): Joost de Winter's #1015, #1017 and #1020 at 127,
#: three certificates of one band filed that evening, each below the last, his
#: centre-direction JSON read by ``center-direction-json``, under MIT. #1017's touches the
#: box; #1015's and #1020's clear every wall.
W6_1118 = (
    "de-winter-s127-issue1015-2026-11-17",
    "de-winter-s127-issue1017-2026-11-17",
    "de-winter-s127-issue1020-2026-11-17",
)
#: The intake pass of 20 November 2026, lane i1038 (`test_upper_bound_reports_1038`): Doğa
#: Özden's #1038 at 228, his exact certificate of a public Kaggle snapshot published by
#: jazivxt, a centre-basis Witness/v2 read by ``witness-center-basis``, under CC BY 4.0 and MIT.
ISSUE_1038 = "ozden-s228-upper-bound-2026-11-18"
#: How a declaration cites a beyond-horizon row of the source register.
COVERAGE_URL = "packing/frontier/source-coverage.yaml"
EVERY = (
    *PACKETS,
    *DERIVED,
    MISHAPOLK,
    COUZO_488,
    HUNT3,
    REGULARIZED,
    BARNETT,
    OSTASHEV,
    SQUISH_500,
    COUZO_506,
    *PINGYOU_1012,
    COUZO_561,
    COUZO_586,
    MISHAPOLK_573,
    MISHAPOLK_593,
    OSTASHEV_562,
    OSTASHEV_575,
    EVAND_584,
    EVAND_596,
    OSTASHEV_528,
    CALLE,
    DANIEL_552,
    COUZO_583,
    DANIEL_606,
    MISHAPOLK_70A,
    PINGYOU_622,
    DANIEL_669,
    DANIEL_674,
    DANIEL_674_UPDATE,
    DANIEL_659,
    DANIEL_664,
    DANIEL_689,
    DANIEL_694,
    DE_WINTER_668,
    DANIEL_703,
    DANIEL_702,
    DANIEL_REGULARIZED_1020,
    COUZO_670,
    COUZO_672,
    COUZO_675,
    DANIEL_728,
    MISHAPOLK_N204,
    KRISTIANSEN_755,
    COUZO_N304,
    DANIEL_KAGGLE,
    KRISTIANSEN_798,
    DANIEL_806,
    KRISTIANSEN_819,
    DANIEL_824,
    *L2_1031,
    *L71_1109,
    *L36_1104,
    YIM_895,
    *L51_1105,
    *L63_1109,
    *L65_1109,
    L76_1109,
    *L81_1111,
    *L90_1111,
    L100_1111,
    *L104_1111,
    L107_1111,
    L110_1111,
    L120_1112,
    L132_1112,
    *L154_1114,
    L160_1114,
    *L164_1114,
    L170_1115,
    L181_1115,
    L187_1116,
    *I1_1117,
    ISSUE_1009,
    ISSUE_1012,
    *W6_1118,
    ISSUE_1038,
)


def _packet(name: str) -> Path:
    return reports.packet_path(name)


@pytest.fixture
def private(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], Path]:
    """Copy a packet into a private repository root and point the importer at it."""
    repo = tmp_path / "private"
    web = repo / reports.WEB.relative_to(reports.REPO)
    monkeypatch.setattr(reports, "REPO", repo)
    monkeypatch.setattr(reports, "WEB", web)
    monkeypatch.setattr(kernel, "REPO", repo)

    def copy(name: str) -> Path:
        target = web / name
        shutil.copytree(reports.ROOT / "resources/web" / name, target)
        return target

    return copy


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- custody


@pytest.mark.parametrize("name", PACKETS)
def test_custody_admits_every_declared_certificate_at_its_printed_side(name: str) -> None:
    packet = _packet(name)
    declaration = reports.load_declaration(packet)
    certificates = reports.read_facts(packet)
    assert list(certificates) == [row["n"] for row in declaration["certificates"]]
    for row in declaration["certificates"]:
        certificate = certificates[row["n"]]
        assert len(certificate.poses) == row["n"]
        if "/" in row["offered"]:
            # Offered as the exact fraction the certificate states, as trio126's is.
            assert certificate.side == Fraction(row["offered"])
            continue
        places = len(row["offered"].partition(".")[2])
        assert legacy.ceiling_decimal(certificate.side, places) == row["offered"]


def test_kaggle_csv_preserves_a_tiny_rotation_and_derives_the_extent() -> None:
    raw = b"id,n,square_id,x,y,angle\n11,2,0,8.5,7.5,0\n12,1,0,2.5,7.5,1.7453292519943298e-17\n"
    certificate = reports.parse_certificate(raw, 1, "kaggle-csv")
    (pose,) = certificate.poses
    assert 0 < pose.t < Fraction(1, 10**16)
    xs, ys = zip(*reports.pose_corners(pose), strict=True)
    assert min(xs) == min(ys) == 0
    assert max(xs) == max(ys) == certificate.side > 1

    with pytest.raises(reports.ReportError, match="square IDs"):
        reports.parse_certificate(raw.replace(b"12,1,0", b"12,1,1"), 1, "kaggle-csv")


def test_n183_house_reader_keeps_source_custody_and_original_certificate_scope(
    private: Callable[[str], Path],
) -> None:
    packet = private("evand-n183-subgrid-2026-10-19")
    reader = "[Daniel n183 subgrid 2026-10-19]"
    assert reports.import_packet(reader) == packet
    source = packet / "source/search/packer/candidates/s183_h183b.cert"
    original = source.read_bytes()
    source.write_bytes(original + b"\n")
    with pytest.raises(reports.ReportError, match="packet custody"):
        reports.house_side(reader, 183)
    source.write_bytes(original)
    assert reports.house_side(reader, 183) == Fraction(13999580178736252502081470897571, 10**30)
    with pytest.raises(reports.ReportError, match="n=182"):
        reports.house_side(reader, 182)


def test_the_couzo_sides_are_the_exact_fractions_the_source_states() -> None:
    certificates = reports.read_facts(_packet(COUZO))
    assert certificates[132].side == Fraction(11986954193640392741450366579623, 10**30)
    assert certificates[263].side == Fraction(
        7488939206954142477014939239, 447356905819500000000000000
    )


def test_each_fang_count_states_one_packing_in_both_retained_formats() -> None:
    packet = _packet(FANG)
    source = reports.REPO / reports.acquisition(packet)["archived_path"]
    certificates = reports.read_facts(packet)
    for n, certificate in certificates.items():
        raw = gzip.decompress((source / f"n{n:04d}/n{n:04d}.cert.json.gz").read_bytes())
        assert reports.parse_certificate(raw, n, "squish-json") == certificate


def test_a_same_packing_file_that_differs_is_refused(
    private: Callable[[str], Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    packet = private(FANG)
    # Custody would refuse the changed file first; the same-packing rule is checked apart.
    monkeypatch.setattr(reports.acquire_source, "check", lambda *_: [])
    stored = packet / "source/n0308/n0308.cert.json.gz"
    value = json.loads(gzip.decompress(stored.read_bytes()))
    value["squares"][5][2] = "1/1000"
    stored.unlink()
    _write_json(stored.with_suffix(""), value)
    with pytest.raises(reports.ReportError, match="states another packing"):
        reports.read_facts(packet)


@pytest.mark.parametrize("mutation", ["certificate-byte", "extra-pose", "licence"])
def test_custody_refuses_a_changed_retained_file(
    private: Callable[[str], Path], mutation: str
) -> None:
    packet = private(COUZO if mutation != "licence" else FANG)
    source = packet / "source"
    if mutation == "certificate-byte":
        path = source / "certificates/n267.cert"
        path.write_text(path.read_text().replace("1", "2", 3))
    elif mutation == "extra-pose":
        path = source / "certificates/n132.cert"
        path.write_text(path.read_text() + "1/2 1/2 0\n")
    else:
        (source / "LICENSE").write_text("All rights reserved.\n")
    with pytest.raises(reports.ReportError, match="packet custody"):
        reports.read_facts(packet)


def test_a_packet_without_its_frozen_claim_record_is_refused_by_name(
    private: Callable[[str], Path],
) -> None:
    """A packet whose claims were never written stops with a ReportError, not a traceback.

    #1467's packet carried its declaration without `acquisition/claims.json` until C1 of
    the review of pull request 1469, and `check-claims` and `register-plan` then raised
    FileNotFoundError.
    """
    packet = private(COUZO)
    (packet / reports.CLAIMS).unlink()
    with pytest.raises(reports.ReportError, match="no frozen claim record"):
        reports.check_claims(packet)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("format", "import declaration format"),
        ("house-missing", "in-horizon counts"),
        ("reader-and-print", "no printed side beside it"),
        ("unknown-adapter", "unknown format"),
        ("witness-prefix", "witness namespace"),
        ("descending", "unique and ascending"),
        ("replayed-undeclared", "replayed must be"),
        ("requested-empty", "requested must be"),
        ("algebraic-house", "an algebraic house names a dated packet"),
        ("algebraic-house-reader", "an algebraic house names a dated packet"),
        ("algebraic-house-print", "an algebraic house names a dated packet"),
    ],
)
def test_the_declaration_refuses_what_it_does_not_describe(
    private: Callable[[str], Path], mutation: str, message: str
) -> None:
    packet = private(COUZO)
    path = packet / reports.DECLARATION
    value = _json(path)
    if mutation == "format":
        value["format"] = "upper-bound-report-declaration-v0"
    elif mutation == "house-missing":
        value["houses"].pop(2)
    elif mutation == "reader-and-print":
        value["pending"][0]["printed"] = "11.9"
    elif mutation == "unknown-adapter":
        value["certificates"][0]["format"] = "no-such-format"
    elif mutation == "witness-prefix":
        value["witness_prefix"] = "W_couzo"
    elif mutation == "replayed-undeclared":
        value["replayed"].append(400)
    elif mutation == "requested-empty":
        value["requested"] = []
    elif mutation == "algebraic-house":
        value["houses"][0]["algebraic"] = "not a dated packet"
    elif mutation == "algebraic-house-reader":
        # A dated packet, but a reader other than the house's source key (review A8 of #1011).
        value["houses"][0]["algebraic"] = T193_PACKET
        value["houses"][0]["reader"] = "[not this house's source key]"
    elif mutation == "algebraic-house-print":
        # A dated packet and the source key as reader, but a printed lane beside it.
        value["houses"][0]["algebraic"] = T193_PACKET
        value["houses"][0]["reader"] = value["houses"][0]["source_key"]
        value["houses"][0]["reported_rounding"] = "up"
    else:
        value["certificates"].reverse()
    _write_json(path, value)
    with pytest.raises(kernel.ReportError, match=message):
        reports.load_declaration(packet)


def test_a_declaration_may_request_only_counts_beyond_the_horizon(
    private: Callable[[str], Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """#584 requests three counts above 324, so its declaration names no house at all."""
    packet = private(COUZO)
    path = packet / reports.DECLARATION
    value = _json(path)
    monkeypatch.setattr(reports, "HORIZON", value["certificates"][0]["n"] - 1)
    with pytest.raises(kernel.ReportError, match="in-horizon counts"):
        reports.load_declaration(packet)
    value["houses"] = []
    _write_json(path, value)
    assert reports.load_declaration(packet)["houses"] == []
    assert reports.load_declaration(private(EVAND_584))["houses"] == []


#: T-193's issue-639 form at 295, (22 + 22 sqrt 2)/3, the case's house since 23 October 2026,
#: which no rational reader rebuilds: its packet's derived algebraic fact states it.
T193_PACKET = "evand-exact-cur-2026-10-16"
ALGEBRAIC_HOUSE: dict[str, Any] = {
    "n": 295,
    "reader": "[Daniel exact current records 2026-10-16]",
    "source_key": "[Daniel exact current records 2026-10-16]",
    "holders": "Ryan Xu, improved by Evan Daniel and PingYou Ltd",
    "result": "T-193",
    "reported_value": "17.70423279073603036",
    "verified_value": "17.70423279073603036",
    "evidence": ["E-evand-639-verify-exact-replay"],
    "algebraic": T193_PACKET,
}
#: (22 + 22 sqrt 2)/3 to 40 places, cut.
T193_SIDE = Fraction("17.7042327907360303578790506442044525761775")


def _algebraic_row(side: Fraction, **house: str) -> dict[str, Any]:
    """One certificate at 295 compared with the algebraic house, no rational reader read."""
    declaration = cast(
        "reports.Declaration",
        {
            "issue": "https://github.com/jlevy/squares/issues/1",
            "read_on": "2026-11-17",
            "houses": [{**ALGEBRAIC_HOUSE, **house}],
            "pending": [],
            "requested": [295],
            "replayed": [295],
        },
    )
    row = cast(
        "reports.CertificateRow",
        {
            "n": 295,
            "path": "certificates/n295.cert",
            "format": "evand-cert",
            "offered": "17.698115018700",
            "first_committed": "2026-11-16T23:27:09Z",
        },
    )

    def no_rational_reader(reader: str, n: int) -> Fraction:
        raise AssertionError(f"{reader} was read as a rational house at {n}")

    certificate = legacy.Certificate(295, side, ())
    return reports.claim_row(row, certificate, declaration, no_rational_reader)


@pytest.mark.parametrize(
    ("side", "relation"),
    [(Fraction(17698115018700, 10**12), "below"), (Fraction(1771, 100), "above")],
)
def test_an_algebraic_house_is_compared_exactly(side: Fraction, relation: str) -> None:
    """At 295 the house's side is a quadratic irrational; the relation is one exact sign."""
    row = _algebraic_row(side)
    case = row["case"]
    assert case["relation"] == relation
    assert case["algebraic"] == T193_PACKET
    assert "reader" not in case
    low, high = (Fraction(value) for value in case["difference_bounds"])
    # The house's side less the certificate's, bracketed within a part in a million.
    assert low <= Fraction(case["difference"]) <= high
    assert (low > 0) is (high > 0) is (relation == "below")
    apart = T193_SIDE - side
    assert abs(low - apart) <= abs(apart) / 10**6
    assert abs(high - apart) <= abs(apart) / 10**6
    holders = f"case: {ALGEBRAIC_HOUSE['holders']}"
    assert row["smallest"] == (reports.THIS if relation == "below" else holders)


@pytest.mark.parametrize("printed", ["17.704232790737", "17.70423279073603036"])
def test_an_algebraic_house_admits_its_side_rounded_up(printed: str) -> None:
    side = Fraction(17698115018700, 10**12)
    assert _algebraic_row(side, verified_value=printed)["case"]["relation"] == "below"


@pytest.mark.parametrize(
    "printed", ["17.704232790736", "17.704232790738", "17.7042327907360303"]
)
def test_an_algebraic_house_refuses_any_other_print(printed: str) -> None:
    side = Fraction(17698115018700, 10**12)
    with pytest.raises(kernel.ReportError, match="algebraic side rounded up"):
        _algebraic_row(side, verified_value=printed)


@pytest.mark.parametrize(
    ("value", "printed"),
    [
        (Fraction(1, 10**400), "1.00e-400"),
        (Fraction(2, 10**320), "2.00e-320"),
        (Fraction(7, 9), "7.77e-01"),
        (Fraction(999, 1000), "9.99e-01"),
        (Fraction(1000), "1.00e+03"),
    ],
)
def test_a_margin_is_printed_rounded_down_at_any_scale(value: Fraction, printed: str) -> None:
    assert reports._floor_sci(value) == printed  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]


# --------------------------------------------------------------------------- adapters


EVAND = b"# comment\n2 3\n1 1 0\n2 2 1/3\n"
SQUISH = {
    "n": 2,
    "s_exact": "3",
    "s_decimal": "3.0",
    "note": "centre and t",
    "squares": [["1", "1", "0"], ["2", "2", "1/3"]],
}
CENTRED = {
    "schema": "sqpack-rational-v1",
    "n": 2,
    "coordinate_system": "centered",
    "side": "3",
    "squares": [{"x": "-1/2", "y": "-1/2", "t": "0"}, {"x": "1/2", "y": "1/2", "t": "1/3"}],
    "parent_side": "3.0",
    "dilation": "0",
}

#: Joost de Winter's centre-basis JSON (#668): the same packing, each tilt as its basis.
CENTER_BASIS = {
    "n": 2,
    "side": "3",
    "squares": [
        {"center": ["1", "1"], "basis": ["1", "0"]},
        {"center": ["2", "2"], "basis": ["4/5", "3/5"]},
    ],
}


def _bytes(value: Mapping[str, Any]) -> bytes:
    return json.dumps(value).encode()


def test_the_adapters_read_one_packing_alike() -> None:
    expected = legacy.parse(EVAND.decode(), expected_n=2)
    assert reports.parse_certificate(EVAND, 2, "evand-cert") == expected
    assert reports.parse_certificate(_bytes(SQUISH), 2, "squish-json") == expected
    # The centred certificate's centres move by S/2 = 3/2, exactly.
    assert reports.parse_certificate(_bytes(CENTRED), 2, "centred-json") == expected
    # The basis (4/5, 3/5) is the rotation whose half-angle tangent is 1/3.
    assert reports.parse_certificate(_bytes(CENTER_BASIS), 2, "center-basis-json") == expected


@pytest.mark.parametrize(
    ("form", "value", "message"),
    [
        ("squish-json", {**SQUISH, "squares": [[1, "1", "0"], ["2", "2", "0"]]}, "rational"),
        ("squish-json", {**SQUISH, "extra": "x"}, "unknown"),
        ("squish-json", {**SQUISH, "n": 3}, "count differs"),
        ("squish-json", {**SQUISH, "squares": [["1", "1"], ["2", "2", "0"]]}, "x y t"),
        ("squish-json", {**SQUISH, "s_exact": "1.5"}, "rational"),
        ("centred-json", {**CENTRED, "coordinate_system": "lower-left"}, "not a centred"),
        ("centred-json", {**CENTRED, "origin": "centre"}, "not a centred"),
        ("centred-json", {**CENTRED, "squares": [{"x": "0", "y": "0"}] * 2}, "x, y and t"),
        ("centred-json", {**CENTRED, "side": "-3"}, "positive"),
        ("center-basis-json", {**CENTER_BASIS, "extra": "x"}, "exactly n, side and squares"),
        ("center-basis-json", {**CENTER_BASIS, "n": 3}, "count differs"),
        ("center-basis-json", {**CENTER_BASIS, "side": 3}, "rational string"),
        (
            "center-basis-json",
            {**CENTER_BASIS, "squares": [{"center": ["1", "1"], "basis": ["1", "1"]}] * 2},
            "no rotation",
        ),
        (
            "center-basis-json",
            {**CENTER_BASIS, "squares": [{"center": [1, "1"], "basis": ["1", "0"]}] * 2},
            "rational string",
        ),
        (
            "center-basis-json",
            {**CENTER_BASIS, "squares": [{"center": ["1", "1"], "basis": ["-1", "0"]}] * 2},
            "no finite half-angle",
        ),
        (
            "center-basis-json",
            {**CENTER_BASIS, "squares": [{"center": ["1", "1", "0"], "basis": ["1", "0"]}] * 2},
            "a centre and a basis",
        ),
    ],
)
def test_the_json_adapters_refuse_what_their_formats_do_not_state(
    form: str, value: Mapping[str, Any], message: str
) -> None:
    with pytest.raises(reports.ReportError, match=message):
        reports.parse_certificate(_bytes(value), 2, form)


def test_an_adapter_refuses_options_and_unknown_formats_are_refused() -> None:
    with pytest.raises(reports.ReportError, match="reads no options"):
        reports.parse_certificate(EVAND, 2, "evand-cert", {"dilation": "1"})
    with pytest.raises(reports.ReportError, match="unknown certificate format"):
        reports.parse_certificate(EVAND, 2, "no-such-format")
    with pytest.raises(reports.ReportError, match="square rows"):
        reports.parse_certificate(EVAND + b"0 0 0\n", 2, "evand-cert")
    with pytest.raises(reports.ReportError, match="duplicate JSON key"):
        reports.parse_certificate(b'{"n": 2, "n": 2}', 2, "squish-json")


def test_json_too_deep_for_the_parser_is_refused_as_json(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A RecursionError from the parser is refused as invalid JSON, not raised.

    C8 of the review of pull request 1469. How deep an array must be to exhaust the
    parser's stack depends on the machine: 100,000 levels did here and parsed on the hosted
    runner. So the parser is made to raise it, through `upper_bound_reports`' name for `json`
    only.
    """

    def too_deep(*_args: object, **_kwargs: object) -> object:
        raise RecursionError("maximum recursion depth exceeded while decoding a JSON array")

    parser = SimpleNamespace(loads=too_deep, JSONDecodeError=json.JSONDecodeError)
    monkeypatch.setattr(reports, "json", parser)
    with pytest.raises(reports.ReportError, match="invalid certificate JSON"):
        reports.parse_certificate(b"[[]]", 2, "squish-json")


def test_a_new_adapter_needs_only_its_entry_and_receives_its_declared_options(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[Mapping[str, str]] = []

    def dilated(raw: bytes, n: int, options: Mapping[str, str]) -> legacy.Certificate:
        seen.append(options)
        certificate = reports.evand_cert(raw, n, {})
        return reports.legacy.Certificate(
            n, certificate.side * Fraction(options["dilation"]), certificate.poses
        )

    monkeypatch.setitem(reports.ADAPTERS, "dilated-cert", dilated)
    certificate = reports.parse_certificate(EVAND, 2, "dilated-cert", {"dilation": "2"})
    assert seen == [{"dilation": "2"}]
    assert certificate.side == 6


#: Daniil Ostashev's sqcert (#501): its labelled header lines, then Evan Daniel's rows.
SQCERT = b"# sqcert v1\n# claimed_s: 2.9\n# delta: 1e-60\nn 2\ns 3\n# x y t\n1 1 0\n2 2 1/3\n"


def test_the_sqcert_adapter_reads_the_packing_evand_cert_reads() -> None:
    expected = legacy.parse(EVAND.decode(), expected_n=2)
    assert reports.parse_certificate(SQCERT, 2, "sqcert") == expected
    # Its comments are labels: a changed claimed side changes nothing that is read.
    relabelled = SQCERT.replace(b"claimed_s: 2.9", b"claimed_s: 1")
    assert reports.parse_certificate(relabelled, 2, "sqcert") == expected
    assert reports.parse_certificate(SQCERT.replace(b"\n", b"\r\n"), 2, "sqcert") == expected


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (SQCERT.replace(b"n 2\ns 3\n", b"s 3\nn 2\n"), "first data line"),
        (SQCERT.replace(b"n 2\n", b"n 3\n"), "first data line"),
        (SQCERT.replace(b"n 2\n", b"n 02\n"), "first data line"),
        (SQCERT.replace(b"n 2\n", b"2 3\n"), "first data line"),
        (SQCERT.replace(b"s 3\n", b"s 3 4\n"), "second data line"),
        (SQCERT.replace(b"s 3\n", b"side 3\n"), "second data line"),
        (SQCERT.replace(b"s 3\n", b"s 3.0\n"), "rational"),
        (SQCERT.replace(b"s 3\n", b"s 0\n"), "positive"),
        (SQCERT.replace(b"2 2 1/3", b"2 2 1e-1"), "rational"),
        (SQCERT.replace(b"2 2 1/3", b"2.0 2 1/3"), "rational"),
        (SQCERT.replace(b"2 2 1/3", b"2 2 1/0"), "rational"),
        (SQCERT.replace(b"2 2 1/3", b"2 2 +1/3"), "rational"),
        (SQCERT.replace(b"2 2 1/3", b"2 2"), "not `x y t`"),
        (SQCERT + b"0 0 0\n", "3 squares for n = 2"),
        (SQCERT.replace(b"2 2 1/3\n", b""), "1 squares for n = 2"),
        (b"# only comments\n", "first data line"),
        (b"\xff\xfe", "UTF-8"),
    ],
)
def test_the_sqcert_adapter_refuses_what_its_format_does_not_state(
    raw: bytes, message: str
) -> None:
    with pytest.raises(reports.ReportError, match=message):
        reports.parse_certificate(raw, 2, "sqcert")


def test_the_sqcert_adapter_reads_no_options() -> None:
    with pytest.raises(reports.ReportError, match="reads no options"):
        reports.parse_certificate(SQCERT, 2, "sqcert", {"dilation": "1"})


# --------------------------------------------------------------------------- decimal poses

#: Ellsworth's text: a side, then centres and degrees in the box centred at the origin.
POSE = b"s: 2.5\n\nSquare 1: x=-0.5, y=-0.5, deg=0.0000\nSquare 2: x=0.75, y=0.5, deg=-90\n"
DILATED = {"dilation": "2", "half_angle_places": "30"}


def test_a_decimal_pose_is_dilated_about_its_centre_into_the_kernels_box() -> None:
    # Side 2 * 2.5; each centre doubled, then moved by half the side; t = tan(theta/2).
    expected = legacy.Certificate(
        2,
        Fraction(5),
        (
            legacy.Pose(Fraction(3, 2), Fraction(3, 2), Fraction(0)),
            legacy.Pose(Fraction(4), Fraction(7, 2), Fraction(-1)),
        ),
    )
    assert reports.parse_certificate(POSE, 2, "decimal-dilation", DILATED) == expected
    undilated = {**DILATED, "dilation": "1"}
    centred = reports.parse_certificate(POSE, 2, "decimal-dilation", undilated)
    assert centred.side == Fraction(5, 2)
    assert (centred.poses[1].x, centred.poses[1].y) == (Fraction(2), Fraction(7, 4))


def _below(square: Callable[[Fraction], Fraction], t: Fraction, places: int) -> bool:
    """Whether ``t <= tangent < t + 10^-places``, for a tangent ``square`` is increasing in."""
    unit = Fraction(1, 10**places)
    return square(t) <= 0 < square(t + unit)


@pytest.mark.parametrize("places", [30, 32, 100])
@pytest.mark.parametrize(
    ("degrees", "square"),
    [
        # tan(22.5) = sqrt(2) - 1, a root of (t + 1)^2 - 2.
        (Fraction(45), lambda t: (t + 1) ** 2 - 2),
        (Fraction(405), lambda t: (t + 1) ** 2 - 2),
        (Fraction(-315), lambda t: (t + 1) ** 2 - 2),
        # tan(-22.5) = 1 - sqrt(2), a root of 2 - (1 - t)^2 below 1.
        (Fraction(-45), lambda t: 2 - (1 - t) ** 2),
        # tan(30) = 1/sqrt(3) and tan(60) = sqrt(3).
        (Fraction(60), lambda t: 3 * t * t - 1),
        (Fraction(120), lambda t: t * t - 3),
    ],
)
def test_a_half_angle_tangent_is_its_exact_value_rounded_down(
    degrees: Fraction, square: Callable[[Fraction], Fraction], places: int
) -> None:
    t = reports.half_angle_tangent(degrees, places)
    assert (t * 10**places).denominator == 1
    assert _below(square, t, places)


def test_a_half_angle_tangent_near_zero_keeps_its_places() -> None:
    # 2.68e-14 degrees, the size of the source's near-axis angles: t is about 2.34e-16.
    t = reports.half_angle_tangent(Fraction("0.0000000000000268"), 32)
    assert (t * 10**32).denominator == 1
    assert Fraction(233874119767, 10**27) < t < Fraction(233874119768, 10**27)


@pytest.mark.parametrize(
    ("degrees", "tangent"),
    [(0, 0), (-0, 0), (90, 1), (-90, -1), (270, -1), (360, 0), (450, 1), (-270, 1)],
)
def test_the_rational_half_angle_tangents_are_exact(degrees: int, tangent: int) -> None:
    assert reports.half_angle_tangent(Fraction(degrees), 30) == tangent


@pytest.mark.parametrize("degrees", [180, -180, 540])
def test_a_half_turn_has_no_half_angle_tangent(degrees: int) -> None:
    with pytest.raises(reports.ReportError, match="no finite half-angle tangent"):
        reports.half_angle_tangent(Fraction(degrees), 30)


@pytest.mark.parametrize(
    ("options", "message"),
    [
        ({}, "reads exactly"),
        ({"dilation": "2"}, "reads exactly"),
        ({**DILATED, "side": "5"}, "reads exactly"),
        ({**DILATED, "dilation": "0"}, "positive integer or p/q"),
        ({**DILATED, "dilation": "1.5"}, "positive integer or p/q"),
        ({**DILATED, "dilation": "-2"}, "positive integer or p/q"),
        ({**DILATED, "dilation": "3/0"}, "positive integer or p/q"),
        ({**DILATED, "dilation": "1" * (reports.MAX_LITERAL_CHARS + 1)}, "integer or p/q"),
        ({**DILATED, "dilation": "1/2"}, "below 1"),
        ({**DILATED, "half_angle_places": "29"}, "integer from 30 to 100"),
        ({**DILATED, "half_angle_places": "101"}, "integer from 30 to 100"),
        ({**DILATED, "half_angle_places": "032"}, "integer from 30 to 100"),
        ({**DILATED, "half_angle_places": "3e1"}, "integer from 30 to 100"),
    ],
)
def test_the_decimal_adapter_reads_exactly_its_two_declared_options(
    options: Mapping[str, str], message: str
) -> None:
    with pytest.raises(reports.ReportError, match=message):
        reports.parse_certificate(POSE, 2, "decimal-dilation", options)


@pytest.mark.parametrize(
    ("raw", "n", "message"),
    [
        (POSE.replace(b"Square 1", b"Square 3"), 2, r"1\.\.n in order"),
        (POSE, 3, "2 squares for n = 3"),
        (POSE + b"Square 3: x=0, y=0\n", 3, "neither the side nor a square"),
        (POSE.replace(b"s: 2.5", b""), 2, "states no side"),
        (POSE + b"s: 3\n", 2, "second side line"),
        (POSE.replace(b"2.5", b"\xff"), 2, "not UTF-8"),
        (POSE.replace(b"deg=-90", b"deg=180"), 2, "no finite half-angle tangent"),
    ],
)
def test_the_decimal_adapter_refuses_what_the_format_does_not_state(
    raw: bytes, n: int, message: str
) -> None:
    with pytest.raises(reports.ReportError, match=message):
        reports.parse_certificate(raw, n, "decimal-dilation", DILATED)


# --------------------------------------------------------------------------- admission


@pytest.mark.parametrize(
    ("side", "offered"),
    [
        (Fraction(31, 10), "3.1"),
        (Fraction(31, 10), "3.10"),
        (Fraction(3101, 1000), "3.11"),
        (Fraction(10, 3), "3.334"),
    ],
)
def test_admission_takes_a_side_equal_to_its_print_or_rounding_up_to_it(
    side: Fraction, offered: str
) -> None:
    reports.admit(legacy.Certificate(1, side, ()), offered)


@pytest.mark.parametrize(
    ("side", "offered"),
    [
        (Fraction(3101, 1000), "3.10"),
        (Fraction(3101, 1000), "3.12"),
        (Fraction(10, 3), "3.333"),
    ],
)
def test_admission_refuses_a_print_below_the_side_or_above_its_rounding_up(
    side: Fraction, offered: str
) -> None:
    with pytest.raises(reports.ReportError, match="does not round up"):
        reports.admit(legacy.Certificate(1, side, ()), offered)


def test_admission_refuses_a_print_that_is_no_plain_decimal() -> None:
    with pytest.raises(reports.ReportError, match="not a decimal"):
        reports.admit(legacy.Certificate(1, Fraction(3), ()), "3")


# --------------------------------------------------------------------------- comparison


def test_comparisons_admit_only_needed_imports_once_per_packet_and_refresh_next_time(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """House and pending aliases share a private read, never another comparison's truth."""
    name = "synthetic-comparison-2026-10-15"
    for reader in ("first", "alias"):
        monkeypatch.setitem(
            reports.HOUSES, reader, functools.partial(reports.import_side, name)
        )
    declaration = cast(
        "reports.Declaration",
        {
            "houses": [{"n": 2, "reader": "first"}, {"n": 3, "reader": "first"}],
            "pending": [{"n": 2, "reader": "alias"}, {"n": 4, "reader": "grid"}],
        },
    )
    calls: list[tuple[Path, frozenset[int]]] = []
    side = Fraction(3)

    def facts(
        packet: Path, numbers: Collection[int] | None = None
    ) -> dict[int, legacy.Certificate]:
        assert numbers is not None
        calls.append((packet, frozenset(numbers)))
        return {n: legacy.Certificate(n, side, ()) for n in numbers}

    monkeypatch.setattr(reports, "read_facts", facts)
    first_packet = reports.packet_path(name)
    first = reports.comparison_reader(declaration)
    assert first("first", 2) == first("alias", 2) == first("first", 3) == 3
    assert first("grid", 4) == 2
    assert calls == [(first_packet, frozenset({2, 3}))]

    # The same packet path can change between calls; the next comparison must reread it.
    side = Fraction(4)
    second = reports.comparison_reader(declaration)
    assert second("first", 2) == second("alias", 2) == 4
    assert first("first", 2) == 3
    assert calls == [(first_packet, frozenset({2, 3}))] * 2

    # The same reader name under another repository must resolve to that private packet.
    monkeypatch.setattr(reports, "WEB", tmp_path / "other-repository")
    third = reports.comparison_reader(declaration)
    assert third("first", 3) == 4
    assert calls[-1] == (reports.packet_path(name), frozenset({2, 3}))
    assert calls[-1][0] != first_packet


def test_comparison_rereads_a_changed_private_fact_at_the_same_path(
    private: Callable[[str], Path],
) -> None:
    packet = private(DELEEUW)
    reader = "[Deleeuw n70 refinement 2026-10-10]"
    declaration = cast(
        "reports.Declaration", {"houses": [{"n": 70, "reader": reader}], "pending": []}
    )
    before = reports.comparison_reader(declaration)(reader, 70)
    assert before > 0
    fact = packet / "facts/n-070.yaml.gz"
    original = fact.read_bytes()
    document = reports.load_yaml(gzip.decompress(original).decode("utf-8"))
    document["witness"]["squares"][0]["basis"][0] = "2"
    fact.write_bytes(gzip.compress(json.dumps(document).encode(), mtime=0))
    with pytest.raises(reports.ReportError):
        reports.comparison_reader(declaration)(reader, 70)
    fact.write_bytes(original)
    assert reports.comparison_reader(declaration)(reader, 70) == before


@pytest.mark.parametrize("fault", ["custody", "missing-count"])
def test_comparison_import_failures_remain_report_errors(
    monkeypatch: pytest.MonkeyPatch, fault: str
) -> None:
    name = "synthetic-comparison-2026-10-15"
    monkeypatch.setitem(reports.HOUSES, "first", functools.partial(reports.import_side, name))
    declaration = cast(
        "reports.Declaration", {"houses": [{"n": 2, "reader": "first"}], "pending": []}
    )

    def facts(
        packet: Path, numbers: Collection[int] | None = None
    ) -> dict[int, legacy.Certificate]:
        assert packet == reports.packet_path(name)
        assert set(numbers or ()) == {2}
        if fault == "custody":
            raise reports.ReportError("packet custody: changed retained bytes")
        return {}

    monkeypatch.setattr(reports, "read_facts", facts)
    detail = "packet custody: changed retained bytes" if fault == "custody" else "2"
    with pytest.raises(reports.ReportError, match=f"n=2: first does not rebuild: {detail}"):
        reports.comparison_reader(declaration)("first", 2)


def test_a_printed_side_stands_for_the_numbers_its_rounding_allows() -> None:
    up = reports.printed_span("1.25", "up")
    assert (up.low, up.high, up.open_low, up.open_high) == (
        Fraction(124, 100),
        Fraction(125, 100),
        True,
        False,
    )
    either = reports.printed_span("1.25", "unstated")
    assert (either.low, either.high) == (Fraction(124, 100), Fraction(126, 100))
    assert reports.relation(Fraction(124, 100), up) == "below"
    assert reports.relation(Fraction(124, 100), either) == "undecided"
    assert reports.relation(Fraction(127, 100), either) == "above"
    assert reports.relation(Fraction(5, 4), reports.exact_span(Fraction(5, 4))) == "equal"


def test_a_binary64_print_stands_for_every_side_its_double_may_render() -> None:
    """#593 prints each side as '%.16f' of its double, which the last places do not fix.

    Its 271 print lies 1.2e-15 from the exact side of its own certificate (and of Couzo's
    #561 certificate, the same side), more than a unit at 16 places, so an unstated
    rounding excludes the side the print renders; the binary64 span holds it.
    """
    side = Fraction(16948992356451205603226618436627, 10**30)
    printed = "16.9489923564512068"
    assert f"{float(side):.16f}" == printed
    assert reports.relation(side, reports.printed_span(printed, "unstated")) == "below"
    span = reports.printed_span(printed, "binary64")
    assert span.low < side < span.high
    assert reports.relation(side, span) == "undecided"
    # The span is one ulp of the double and one printed unit either side of the print.
    slack = Fraction(2**-48) + Fraction(1, 10**16)
    assert (span.low, span.high) == (Fraction(printed) - slack, Fraction(printed) + slack)
    # A side further away than that is still decided.
    assert reports.relation(side - Fraction(1, 10**14), span) == "below"


def test_smallest_names_one_report_only_when_it_is_decidably_below_every_other() -> None:
    exact = reports.exact_span
    assert reports.smallest([("a", exact(Fraction(1))), ("b", exact(Fraction(2)))]) == {
        "smallest": "a"
    }
    near = reports.printed_span("1.0", "unstated")
    assert reports.smallest(
        [("a", exact(Fraction(1))), ("b", near), ("c", exact(Fraction(3)))]
    ) == {"smallest": None, "undecided_among": ["a", "b"]}
    assert reports.smallest(
        [("a", exact(Fraction(1))), ("b", exact(Fraction(1))), ("c", exact(Fraction(3)))]
    ) == {"smallest": None, "tied": ["a", "b"]}


def test_a_tie_reads_as_one_exact_side_and_not_as_undecided() -> None:
    """`smallest` reports equal exact sides as `tied`, with no `undecided_among`.

    The notes' sentence read `undecided_among` whatever `smallest` returned, so a count
    where the certificate ties another report's exact side raised a KeyError.
    """
    side = Fraction(37, 2)
    row: dict[str, Any] = {
        "n": 400,
        "case": None,
        "grid_side": "20",
        "exact_side": legacy.literal(side),
        "pending": [{"report": "#1", "holders": "A", "relation": "equal", "difference": "0"}],
        **reports.smallest(
            [(reports.THIS, reports.exact_span(side)), ("#1", reports.exact_span(side))]
        ),
    }
    assert "undecided_among" not in row
    assert reports.comparison(row) == (
        "At n = 400 the certificate is beyond the horizon, with no case record, and "
        "1.50e+00 below the grid; equal #1 (A); no report is smallest, since this "
        "certificate and #1 are one exact side."
    )


def test_the_wall_sentence_keeps_the_wording_every_recorded_atom_uses() -> None:
    """Review B5 of #718: where every positive clears every wall, the replay sentence reads
    as the 52 atoms written before #718 do, "and every pair by at least"; where a positive
    touches the box it reads "every pair clears by at least", as those atoms do."""
    clear = {"exact_verify_containment_clearance": "1/1000"}
    touch = {"exact_verify_containment_clearance": "0"}
    gap = Fraction(1, 10**12)
    walls = reports._walls  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert walls({227: clear}, gap) == (
        "Every positive clears every wall by at least 1.00e-03 and every pair by at least "
        "1.00e-12."
    )
    assert walls({204: touch}, gap).endswith("and every pair clears by at least 1.00e-12.")
    assert walls({227: clear, 229: touch}, gap) == (
        "At 229 squares touch the box, a least wall clearance of exactly 0; at 227 every "
        "wall clears by at least 1.00e-03; and every pair clears by at least 1.00e-12."
    )
    evidence = yaml.safe_load((reports.ROOT / "frontier/evidence.yaml").read_text("utf-8"))
    stated = [
        " ".join(str(atom.get("limitations", "")).split())
        for atom in evidence["evidence"]
        if "Every positive clears every wall by at least"
        in " ".join(str(atom.get("limitations")).split())
    ]
    assert len(stated) >= 52
    assert all(
        re.search(r"clears every wall by at least \S+ and every pair by at least", text)
        for text in stated
    )


def test_a_comparison_prints_a_distance_whichever_side_is_larger() -> None:
    """A certificate above its case's ceiling is above it by a positive distance."""
    row = {
        "n": 88,
        "case": {"holders": "B", "relation": "above", "difference": "-753/1000000000000000"},
        "pending": [],
        "smallest": "case: B",
    }
    assert reports.comparison(row) == (
        "At n = 88 the certificate is above the case's ceiling (B) by 7.53e-13; "
        "smallest: case: B."
    )


@functools.cache
def _rows(name: str) -> dict[int, dict[str, Any]]:
    """A retained packet's frozen comparison, rebuilt once: the tests only read it."""
    return {row["n"]: row for row in reports.check_claims(_packet(name))["results"]}


def test_the_couzo_claims_rebuild_and_name_the_smallest_report_at_each_count() -> None:
    every = _rows(COUZO)
    assert len(every) == 65
    rows = {n: row for n, row in every.items() if row["requested"]}
    assert {n: row["smallest"] for n, row in rows.items()} == {
        132: reports.THIS,
        237: "#481",
        263: "#481",
        267: reports.THIS,
        270: "#481",
        303: "#481",
    }
    for row in rows.values():
        side = Fraction(row["exact_side"])
        assert row["case"]["relation"] == "below"
        assert Fraction(row["case"]["exact_side"]) - side == Fraction(row["case"]["difference"])
    assert [row["case"]["result"] for row in rows.values()] == [
        "T-098",
        "T-127",
        "T-116",
        "T-125",
        "T-119",
        "T-113",
    ]
    pending = {
        (n, other["report"]): other for n, row in rows.items() for other in row["pending"]
    }
    assert pending[132, "T-131 (#465)"]["exact_side"] == (
        "2397419866449012645435948575487/200000000000000000000000000000"
    )
    assert pending[270, "T-130 (#460)"]["relation"] == "below"
    assert {key for key, other in pending.items() if other["relation"] == "above"} == {
        (237, "#481"),
        (263, "#481"),
        (270, "#481"),
        (303, "#481"),
    }
    assert 2.0e-6 < float(Fraction(pending[132, "#470"]["difference"])) < 2.1e-6


def test_the_couzo_claims_compare_the_certificates_the_issue_does_not_name() -> None:
    rows = _rows(COUZO)
    unnamed = [n for n, row in rows.items() if not row["requested"]]
    assert len(unnamed) == 59
    assert all(rows[n]["printed_in"].endswith("/certificates/README.md") for n in unnamed)
    # Byte-identical to issue #451's certificate, and so tied with T-128.
    assert rows[155]["tied"] == [reports.THIS, "T-128 (#451)"]
    # The exact optimum Evan Daniel solved for Couzo's packing, tied with the case.
    assert rows[106]["case"]["relation"] == "equal"
    above = {n for n, row in rows.items() if row["case"] and row["case"]["relation"] == "above"}
    assert above == {68, 102, 103, 272, 292}
    assert [rows[n]["pending"][0]["relation"] for n in (375, 378)] == ["below", "below"]
    assert rows[327]["smallest"] == "couzo-extended-range-reports-2026-10-08"
    assert not (_packet(COUZO) / reports.BEYOND).exists()


def test_the_fang_claims_compare_the_beyond_horizon_counts_with_the_grid() -> None:
    rows = _rows(FANG)
    assert rows[308]["case"]["holders"] == "the grid"
    assert rows[308]["case"]["exact_side"] == "18"
    for n in (343, 344):
        assert rows[n]["case"] is None
        assert rows[n]["grid_side"] == "19"
        assert rows[n]["smallest"] == reports.THIS
        assert [other["relation"] for other in rows[n]["pending"]] == ["below"]
    beyond = _json(_packet(FANG) / reports.BEYOND)
    assert [row["n"] for row in beyond["results"]] == [343, 344]
    assert not (_packet(COUZO) / reports.BEYOND).exists()


def test_the_beyond_horizon_record_is_what_the_coverage_check_reparses() -> None:
    claims = coverage_check.load_claims(_packet(FANG) / reports.BEYOND)
    assert claims == {343: "18.994903529220497", 344: "18.995489275430816"}


def test_the_506_claims_hold_each_count_against_its_case_or_tracked_row() -> None:
    rows = _rows(COUZO_506)
    requested = [n for n, row in rows.items() if row["requested"]]
    assert requested == [304, 305, 338, 339, 344, 375, 376, 378, 379, 380, 381]
    assert all(rows[n]["smallest"] == reports.THIS for n in requested)
    assert [rows[n]["case"]["result"] for n in (304, 305)] == ["T-098", "T-098"]
    # Issue #500's exact sides, the Mondrian packings both start from, are read from its
    # own packet, not from the issue's 15-digit prints, which are those sides cut.
    for n in (304, 305):
        (squish,) = [other for other in rows[n]["pending"] if other["report"] == "#500"]
        assert squish["relation"] == "below"
        assert "printed" not in squish
        assert Fraction(squish["exact_side"]) == reports.house_side(
            "[SQUISH fourth request 2026-10-11]", n
        )
    assert Fraction(rows[304]["pending"][-1]["difference"]) > Fraction(9109, 10**8)
    assert Fraction(rows[305]["pending"][-1]["difference"]) > Fraction(7837, 10**8)
    # Beyond the corpus, each requested count is below the row the register tracked there
    # when the issue was read, and 380 and 381 had none.
    tracked = {
        n: [other["relation"] for other in rows[n]["pending"] if other["url"] == COVERAGE_URL]
        for n in requested[2:]
    }
    assert all(rows[n]["case"] is None for n in tracked)
    assert {n for n, relations in tracked.items() if relations == ["below"]} == {
        338,
        339,
        344,
        375,
        376,
        378,
        379,
    }
    assert tracked[380] == tracked[381] == []
    # The four the issue does not name: 175 and 340 are the smallest known, 308 and 343 not.
    assert [n for n, row in rows.items() if not row["requested"]] == [175, 308, 340, 343]
    assert {n: rows[n]["smallest"] for n in (175, 308, 340, 343)} == {
        175: reports.THIS,
        308: "T-141 (#489)",
        340: reports.THIS,
        343: "evand-record-hunt3-2026-10-10",
    }
    claims = coverage_check.load_claims(_packet(COUZO_506) / reports.BEYOND)
    assert sorted(claims) == requested[2:]
    assert claims[344] == "18.994353244944"
    # A later import reads these sides exactly, by the packet's source key.
    assert reports.house_side("[Couzo certificates 2026-10-11]", 304) == Fraction(
        8964782973424250487190982671787, 5 * 10**29
    )


def test_the_561_claims_name_each_smaller_or_undecided_report() -> None:
    rows = _rows(COUZO_561)
    assert all(row["requested"] for row in rows.values())
    assert all(rows[n]["case"]["relation"] == "below" for n in (156, 176, 237, 271))
    assert [rows[n]["case"]["result"] for n in (156, 176, 237, 271)] == [
        "T-149",
        "T-151",
        "T-140",
        "T-151",
    ]
    # Ostashev's #575 and Mishapolk's #593 are 1.18e-2 smaller at 176, and #593 2.43e-4
    # smaller at 237. At 156 and 271 #593 states this certificate's own exact side, and
    # PingYou's #574 states it with its side about one part in 1e20 smaller, as it states
    # #575's at 176; read at the exact sides this record retains, #574 is smallest at all
    # three (review A1 of #602).
    assert rows[237]["smallest"] == "#593"
    for n in (156, 176, 271):
        assert rows[n]["smallest"] == "PR #574"
        (pingyou,) = [other for other in rows[n]["pending"] if other["report"] == "PR #574"]
        assert pingyou["relation"] == "above"
    for n in (156, 271):
        (mishapolk,) = [other for other in rows[n]["pending"] if other["report"] == "#593"]
        assert mishapolk["relation"] == "equal"
    for n in (156, 237, 271):
        side = Fraction(rows[n]["exact_side"])
        (pingyou,) = [other for other in rows[n]["pending"] if other["report"] == "PR #574"]
        reduction = (side - Fraction(pingyou["exact_side"])) / side
        assert Fraction(99, 10**22) < reduction < Fraction(101, 10**22)
    # Beyond the corpus each is below the row tracked from #506; issue 586's rows and #584's
    # at 375, the source register's current ones, are below it except at 338.
    for n in (338, 344, 375, 376, 378):
        tracked = [other for other in rows[n]["pending"] if other["url"] == COVERAGE_URL]
        assert [other["relation"] for other in tracked] == (
            ["below"] if n == 338 else ["below", "above"]
        )
    assert rows[375]["smallest"] == "evand-compositions-2026-10-13"
    claims = coverage_check.load_claims(_packet(COUZO_561) / reports.BEYOND)
    assert sorted(claims) == [338, 344, 375, 376, 378]


def test_the_586_claims_are_smallest_at_every_requested_count_but_the_two_ties() -> None:
    rows = _rows(COUZO_586)
    # The issues name nine; the ledger of 14 October records the other five as reports of
    # their own, publications of 93570ef, 4596670 and b85dee2, so the records lane added
    # them to the requested counts (their printed_in stays the certificates README).
    named = [154, 211, 241, 302, 339, 379, 380, 381, 382]
    published = [176, 344, 375, 376, 378]
    assert [n for n, row in rows.items() if row["requested"]] == sorted(named + published)
    requested = named
    assert [rows[n]["printed_in"] for n in (302, 381)] == [
        "https://github.com/jlevy/squares/issues/583"
    ] * 2
    smallest = {n: rows[n].get("smallest") for n in requested}
    assert smallest == {**dict.fromkeys(requested, reports.THIS), 211: None, 241: None}
    for n in (211, 241):
        assert rows[n]["tied"] == [reports.THIS, "#593"]
    # #586 replaces #583 below its print at every count it names again, and #570's 154 is
    # #583's certificate.
    for n in (154, 211, 241, 339, 379, 380, 382):
        (earlier,) = [other for other in rows[n]["pending"] if other["report"] == "#583"]
        assert earlier["relation"] == "below"
    # PingYou's #574 tightenings of the case ceilings at 211 and 241, and its 302, are larger.
    for n in (211, 241, 302):
        (pingyou,) = [other for other in rows[n]["pending"] if other["report"] == "PR #574"]
        assert pingyou["relation"] == "below"
    # mstrmg's #582 and Kevin Fang's 078789a certificate are larger at 381.
    assert {other["report"]: other["relation"] for other in rows[381]["pending"]} == {
        "couzo-certificates-2026-10-11": "below",
        "#582": "below",
        "fang-direct-certificates-2026-10-13": "below",
    }
    # The five no issue names are each below #561's certificate at the count, read exactly.
    unnamed = [n for n in rows if rows[n]["printed_in"].endswith("/certificates/README.md")]
    assert unnamed == published
    for n in unnamed:
        (earlier,) = [other for other in rows[n]["pending"] if other["report"] == "#561"]
        assert earlier["relation"] == "below"
        assert Fraction(earlier["exact_side"]) == reports.house_side(
            "[Couzo certificates 2026-10-12]", n
        )
    assert rows[176]["smallest"] == "PR #574"
    assert rows[375]["smallest"] == "evand-compositions-2026-10-13"
    claims = coverage_check.load_claims(_packet(COUZO_586) / reports.BEYOND)
    assert sorted(claims) == [339, 344, 375, 376, 378, 379, 380, 381, 382]
    assert reports.house_side("[Couzo certificates 2026-10-13]", 381) == Fraction(
        19974977397656713743580918961689, 10**30
    )


@pytest.mark.parametrize(
    "mutation", ["house-side", "pending-relation", "dropped-row", "beyond-removed"]
)
def test_the_claims_refuse_a_tampered_frozen_comparison(
    private: Callable[[str], Path], mutation: str
) -> None:
    packet = private(FANG)
    path = packet / reports.CLAIMS
    claims = _json(path)
    if mutation == "house-side":
        claims["results"][0]["case"]["exact_side"] = "17"
    elif mutation == "pending-relation":
        claims["results"][1]["pending"][0]["relation"] = "above"
    elif mutation == "dropped-row":
        claims["results"].pop()
    else:
        (packet / reports.BEYOND).unlink()
    _write_json(path, claims)
    with pytest.raises(reports.ReportError, match="differs from its rebuild"):
        reports.check_claims(packet)


def test_writing_the_claims_refuses_a_declaration_the_case_records_no_longer_bear_out(
    private: Callable[[str], Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    packet = private(FANG)
    before = (packet / reports.CLAIMS).read_bytes()
    original = coverage_check.parse_case

    def moved(path: Path) -> dict[str, Any]:
        case = original(path)
        case["reported_upper_bound"]["source_key"] = "[Fang two-wedge certificates 2026-10-10]"
        return case

    monkeypatch.setattr(reports.coverage_check, "parse_case", moved)
    with pytest.raises(reports.ReportError, match="does not read the records"):
        reports.write_claims(packet)
    assert (packet / reports.CLAIMS).read_bytes() == before


def test_a_packets_own_beyond_horizon_row_is_no_report_it_must_declare(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Writing the claims asks for every other source's current row, never the packet's own."""
    rows = {343: "18.994903529220497", 344: "18.995489275430816"}

    def held_by(source_id: str) -> None:
        current = {n: {"n": n, "source_id": source_id, "value": v} for n, v in rows.items()}
        monkeypatch.setattr(
            reports.coverage_check, "current_beyond_horizon", lambda _coverage: current
        )

    def beyond(problems: list[str]) -> list[str]:
        return [problem for problem in problems if "beyond-horizon" in problem]

    held_by(FANG)
    assert beyond(reports.live_problems(_packet(FANG))) == []
    held_by("another-source-2026-10-10")
    assert beyond(reports.live_problems(_packet(FANG))) == [
        f"n={n}: declare the current beyond-horizon row of another-source-2026-10-10, "
        f"{value}, as a pending report"
        for n, value in rows.items()
    ]


def test_a_case_value_that_is_not_its_house_rounded_up_is_refused(
    private: Callable[[str], Path],
) -> None:
    packet = private(COUZO)
    path = packet / reports.DECLARATION
    value = _json(path)
    value["houses"][0]["verified_value"] = "11.9913278876915014"
    _write_json(path, value)
    with pytest.raises(reports.ReportError, match="exact or rounded up"):
        reports.compare(packet)


# --------------------------------------------------------------------------- receipts


@pytest.mark.parametrize("name", EVERY)
def test_the_receipt_admits_every_job_on_both_routes(name: str) -> None:
    packet = _packet(name)
    positives = reports.check_certification(packet)
    _declaration, facts = reports.replayed_facts(packet)
    parts = reports.receipt_parts(packet, facts)
    record = {"cases": [row for part, _ in parts for row in part["cases"]]}
    assert [(row["n"], row["control"]) for row in record["cases"]] == [
        (n, control) for n in positives for control in reports.JOBS
    ]
    assert list(positives) == reports.load_declaration(packet)["replayed"]
    summary = reports.receipt_summary(record)
    assert summary["pair_decisions"] == sum(3 * n * (n - 1) for n in positives)
    for margins in reports.margins(positives).values():
        for field in ("containment_clearance", "best_pair_gap"):
            assert margins[f"exact_verify_{field}"] == margins[f"independent_{field}"]
        assert Fraction(margins["exact_verify_best_pair_gap"]) >= 0
        assert Fraction(margins["exact_verify_containment_clearance"]) >= 0
    # Every positive of SQUISH's, #567's, #622's, Couzo's #670 and #675, Özden's #893, #927
    # to #931, #935, #936, #938, #943 to #947, #954, #959, #960 and #962, Yim's #895 and de
    # Winter's #958, #977, #979, #997, #1006, #1007 and #1017, JoeGun's #1001 and Özden's
    # #1005 and #1038 touches the box. Couzo's #672 touches at 229 and clears every wall at 227,
    # so its walls mix, as de Winter's #941 does, whose borders touch the box and whose other
    # certificates clear it; every other source's clear it, de Winter's #1015 and #1020 by
    # about 2e-70 and 2e-60.
    walls = {
        Fraction(m["exact_verify_containment_clearance"])
        for m in reports.margins(positives).values()
    }
    touching = {
        SQUISH_481,
        SQUISH_500,
        PINGYOU_261,
        PINGYOU_622,
        COUZO_670,
        COUZO_675,
        "ozden-s299-upper-bound-2026-11-03",
        YIM_895,
        *L63_1109,
        *L71_1109,
        L76_1109,
        *L81_1111,
        L100_1111,
        *L104_1111,
        L107_1111,
        L110_1111,
        L120_1112,
        L132_1112,
        *L154_1114,
        L160_1114,
        *L164_1114,
        L181_1115,
        L187_1116,
        *I1_1117,
        ISSUE_1012,
        W6_1118[1],
        ISSUE_1038,
    }
    assert (walls == {0}) is (name in touching)
    assert (0 in walls and len(walls) > 1) is (name in {COUZO_672, L90_1111[0]})
    # Only #567's and #622's squares, #938's grid squares and the borders of #941 and #979
    # touch each other, an exact contact the kernel admits; every other source's pairs clear.
    gaps = {
        Fraction(m["exact_verify_best_pair_gap"]) for m in reports.margins(positives).values()
    }
    assert (0 in gaps) is (
        name in {PINGYOU_261, PINGYOU_622, L76_1109, L90_1111[0], L154_1114[1]}
    )


def _jobs_from_receipt(packet: Path, directory: Path) -> None:
    """Write a retained receipt's rows back out as a finished job directory."""
    _declaration, facts = reports.replayed_facts(packet)
    directory.mkdir()
    for part, _ in reports.receipt_parts(packet, facts):
        for row in part["cases"]:
            _write_json(directory / f"n{row['n']}-{row['control']}.json", row)


def test_a_receipt_over_the_ceiling_is_kept_by_count_and_admitted_alike(
    private: Callable[[str], Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    packet = private(FANG)
    _jobs_from_receipt(packet, tmp_path / "jobs")
    whole = kernel.read_xz(packet / reports.RECEIPT)
    sizes = [
        reports.evidence_bytes({**whole, "cases": [r for r in whole["cases"] if r["n"] == n]})
        for n in (308, 343, 344)
    ]
    ceiling = kernel.MAX_BYTES
    monkeypatch.setattr(kernel, "MAX_BYTES", max(sizes))
    assert reports.evidence_bytes(whole) > kernel.MAX_BYTES
    reports.certify(packet, tmp_path / "jobs", finished=True)
    assert not (packet / reports.RECEIPT).exists()
    # The third route's receipt (RR-3 of the 11 October rungs review) sits beside them.
    assert [
        path.name for path in sorted((packet / "receipts").glob("exact-certification*"))
    ] == [f"exact-certification-n{n}.json.xz" for n in (308, 343, 344)]
    assert list(reports.check_certification(packet)) == [308, 343, 344]
    monkeypatch.setattr(kernel, "MAX_BYTES", ceiling)
    kernel.save_xz(packet / reports.RECEIPT, whole)
    with pytest.raises(reports.ReportError, match="not both"):
        reports.check_certification(packet)


def test_assembling_a_receipt_refuses_a_missing_or_altered_job(
    private: Callable[[str], Path], tmp_path: Path
) -> None:
    packet = private(DELEEUW)
    jobs = tmp_path / "jobs"
    _jobs_from_receipt(packet, jobs)
    before = (packet / reports.RECEIPT).read_bytes()
    row = _json(jobs / "n70-positive.json")
    row["checker_input"]["side"] = "9"
    _write_json(jobs / "n70-positive.json", row)
    with pytest.raises(kernel.ReportError):
        reports.certify(packet, jobs, finished=True)
    (jobs / "n70-positive.json").unlink()
    with pytest.raises(FileNotFoundError):
        reports.certify(packet, jobs, finished=True)
    assert (packet / reports.RECEIPT).read_bytes() == before


@pytest.mark.parametrize("kind", ["flipped-control", "moved-input", "reordered", "format"])
def test_receipt_mutations_refuse(private: Callable[[str], Path], kind: str) -> None:
    packet = private(COUZO)
    record = kernel.read_xz(packet / reports.RECEIPT)
    cases = record["cases"]
    if kind == "flipped-control":
        cases[1]["independent"]["verification_passed"] = True
    elif kind == "moved-input":
        cases[0]["checker_input"]["poses"][0][0] = "1/3"
    elif kind == "reordered":
        cases[0], cases[3] = cases[3], cases[0]
    else:
        record["format"] = "evand-465-record-hunt-exact-replay-v1"
    kernel.save_xz(packet / reports.RECEIPT, record)
    with pytest.raises(kernel.ReportError):
        reports.check_certification(packet)


@pytest.mark.parametrize("selection", [[], [132, 132], [True], [132, 133]])
def test_replay_selection_refuses_unknown_and_repeated_counts(selection: list[int]) -> None:
    with pytest.raises(reports.ReportError, match="replay selection"):
        reports.check_certification(_packet(COUZO), selection)


def test_certify_refuses_an_invalid_allocation_or_a_reused_directory(tmp_path: Path) -> None:
    with pytest.raises(reports.ReportError, match="worker/deadline"):
        reports.certify(_packet(COUZO), tmp_path / "jobs", workers=3)
    with pytest.raises(reports.ReportError, match="fresh attempt"):
        reports.certify(_packet(COUZO), tmp_path)


def _fake_runner(
    monkeypatch: pytest.MonkeyPatch, outcome: Callable[[list[str]], bytes | None]
) -> list[list[str]]:
    """Replace the child process; ``outcome`` writes the output, or None times out."""
    commands: list[list[str]] = []

    def run(command: list[str], **options: Any) -> subprocess.CompletedProcess[bytes]:
        commands.append(command)
        payload = outcome(command)
        if payload is None:
            raise subprocess.TimeoutExpired(
                command, options["timeout"], output=b"partial out", stderr=b"partial err"
            )
        Path(command[-1]).write_bytes(payload)
        return subprocess.CompletedProcess(command, 0, b"native stdout", b"native stderr")

    monkeypatch.setattr(reports.subprocess, "run", run)
    return commands


def test_the_driver_names_the_packet_and_keeps_a_timeout_failure_record(
    private: Callable[[str], Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    packet = private(COUZO)
    commands = _fake_runner(monkeypatch, lambda _command: None)
    before = (packet / reports.RECEIPT).read_bytes()
    with pytest.raises(reports.ReportError, match="exceeded 45s"):
        reports.certify(packet, tmp_path / "jobs", workers=1, timeout=45)
    command = commands[0]
    assert command[2:5] == [reports.MODULE, COUZO, "decide-job"]
    assert command[command.index("--n") + 1] == "68"
    assert command[command.index("--control") + 1] == "positive"
    stem = tmp_path / "jobs" / "n68-positive"
    assert stem.with_suffix(".stdout.log").read_bytes() == b"partial out"
    assert stem.with_suffix(".stderr.log").read_bytes() == b"partial err"
    assert _json(stem.with_suffix(".failure.json")) == {
        "n": 68,
        "control": "positive",
        "status": "timeout",
        "timeout_seconds": 45,
    }
    assert (packet / reports.RECEIPT).read_bytes() == before


@pytest.mark.parametrize("payload", [b'{"n":132,"n":237}', b"[]", b'{"n": 132}'])
def test_the_driver_refuses_duplicate_keys_and_incomplete_rows(
    private: Callable[[str], Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    payload: bytes,
) -> None:
    packet = private(COUZO)
    _fake_runner(monkeypatch, lambda _command: payload)
    before = (packet / reports.RECEIPT).read_bytes()
    with pytest.raises(kernel.ReportError):
        reports.certify(packet, tmp_path / "jobs", workers=1, timeout=45)
    assert (tmp_path / "jobs" / "n68-positive.stdout.log").read_bytes() == b"native stdout"
    assert (packet / reports.RECEIPT).read_bytes() == before


# --------------------------------------------------------------------------- register plan


def test_only_755s_fact_stands_beside_a_retained_file() -> None:
    """A derived fact names a file its packet pins, except where a licence given later let
    the packet retain the file at the same pin: #755's 303 alone. Every other fact row of
    the roster reads as it did, and only that row's admission reads the retained bytes
    (`_fact_file`)."""
    facts = [
        (name, row)
        for name in EVERY
        for row in reports.load_declaration(_packet(name))["certificates"]
        if "fact" in row
    ]
    assert len(facts) > 100
    beside = [
        (name, row["n"])
        for name, row in facts
        if reports._fact_file(_packet(name), row)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    ]
    assert beside == [(KRISTIANSEN_755, 303)]


def test_every_import_reader_is_the_packet_whose_source_key_names_it() -> None:
    """A reader under the wrong key would fail only when a later packet used it (B9)."""
    readers = {
        key: reader
        for key, reader in reports.HOUSES.items()
        if isinstance(reader, functools.partial) and reader.func is reports.import_side
    }
    assert len(readers) >= 35
    #: T-185's 175 is the 11 October release's certificate under a key of its own, read
    #: from that release's packet.
    shared = {
        "[Couzo n175 2026-10-11]": "[Couzo certificates 2026-10-11]",
        #: T-267's 175 and T-269's 260 are issue 914's certificates under keys of their own,
        #: read from that release's packet (F13 of the 5 November review).
        "[Daniel issue 914 n175 2026-11-05]": "[Daniel issue 914 2026-11-05]",
        "[Daniel issue 914 n260 2026-11-05]": "[Daniel issue 914 2026-11-05]",
        #: T-352's 271 is issue 1135's certificate under a key of its own (preserving Couzo,
        #: Chaoweeraprasit and Levy start credit), read from that release's packet.
        "[Daniel issue 1135 n271 2026-12-05]": "[Daniel issue 1135 2026-12-05]",
        #: T-400's 261 and T-401's 303 are issue 1223's rational inner-packing certificates
        #: under keys of their own, read from the shared issue-1223 local-minima packet.
        "[de Winter issue 1223 n261 upper bound 2026-12-12]": (
            "[de Winter issue 1223 local minima 2026-12-12]"
        ),
        "[de Winter issue 1223 n303 upper bound 2026-12-12]": (
            "[de Winter issue 1223 local minima 2026-12-12]"
        ),
        #: T-433 (n = 306) and T-434 (n = 308) are issue 1277's certificates under a key
        #: crediting de Winter after Daniel, read from the shared issue-1277 five-house packet.
        "[de Winter issue 1277 after Daniel 2026-12-16]": (
            "[de Winter issue 1277 five upper bounds 2026-12-16]"
        ),
    }
    for key, reader in readers.items():
        packet = reports.packet_path(reader.args[0])
        assert reports.load_declaration(packet)["source_key"] == shared.get(key, key)


# Full run 38756833833 measured these two complete plan/independent-claim reads at
# 23.91s and 14.92s CALL; the fresh local #593 read took 18.18s. Only those cases move
# to the existing slow lane. Every other packet and the refusal controls remain quick.
@pytest.mark.parametrize(
    "name",
    [
        pytest.param(name, marks=pytest.mark.slow)
        if name in {MISHAPOLK_593, MISHAPOLK_70A}
        else name
        for name in EVERY
        if name not in BEYOND_ONLY
    ],
)
def test_the_register_plan_states_each_bound_as_check_standing_reads_it(name: str) -> None:
    plan = reports.register_plan(_packet(name))
    result = plan["results.yaml"]
    assert result["id"] == "T-NNN"
    assert (result["verification"], result["confirmation"]) == ("V0", "C0")
    claims = reports.check_claims(_packet(name))["results"]
    rows = {row["n"]: row for row in claims if row["requested"]}
    scope = result["scope"]["n_values"]
    assert scope == [n for n in rows if n <= reports.HORIZON]
    stated = check_standing.statements(" ".join(result["claim"].split()), scope)
    assert {n: bound.value for (n, _), bound in stated.items()} == {
        n: Fraction(rows[n]["exact_side"]) for n in scope
    }
    assert not check_standing.statements(result["headline"], scope)
    published = {
        COUZO: "2026-10-09",
        FANG: "2026-10-10",
        SQUISH_481: "2026-10-09",
        MISHAPOLK: "2026-10-09",
        TRIO126: "2026-10-09",
        PINGYOU_503: "2026-10-11",
        PINGYOU_504: "2026-10-11",
        BARNETT: "2026-10-11",
        OSTASHEV: "2026-10-11",
        SQUISH_500: "2026-10-11",
        COUZO_506: "2026-10-11",
        **dict.fromkeys(PINGYOU_1012, "2026-10-12"),
        COUZO_561: "2026-10-12",
        COUZO_586: "2026-10-13",
        MISHAPOLK_573: "2026-10-12",
        MISHAPOLK_593: "2026-10-14",
        OSTASHEV_562: "2026-10-12",
        OSTASHEV_575: "2026-10-13",
        OSTASHEV_528: "2026-10-12",
        CALLE: "2026-10-12",
        DANIEL_552: "2026-10-12",
        COUZO_583: "2026-10-13",
        DANIEL_606: "2026-10-14",
        MISHAPOLK_70A: "2026-10-14",
        PINGYOU_622: "2026-10-15",
        DANIEL_669: "2026-10-17",
        DANIEL_674: "2026-10-17",
        DANIEL_674_UPDATE: "2026-10-18",
        DANIEL_659: "2026-10-16",
        DANIEL_664: "2026-10-17",
        DANIEL_689: "2026-10-19",
        DANIEL_694: "2026-10-20",
        DE_WINTER_668: "2026-10-17",
        DANIEL_703: "2026-10-20",
        DANIEL_REGULARIZED_1020: "2026-10-20",
        COUZO_670: "2026-10-17",
        COUZO_672: "2026-10-17",
        COUZO_675: "2026-10-18",
        DANIEL_728: "2026-10-22",
        MISHAPOLK_N204: "2026-10-22",
        KRISTIANSEN_755: "2026-10-23",
        COUZO_N304: "2026-10-23",
        DANIEL_KAGGLE: "2026-10-24",
        DANIEL_806: "2026-10-25",
        DANIEL_824: "2026-10-26",
        # Each the last first commit of its requested certificates (stage 3's first rule).
        "mishapolk-1023-refinements-2026-10-30": "2026-10-23",
        "couzo-issue843-2026-10-28": "2026-10-27",
        "couzo-a5a5d76-2026-10-28": "2026-10-28",
        "couzo-issue844-2026-10-28": "2026-10-28",
        "evand-issue845-2026-10-29": "2026-10-29",
        "evand-n299-update-2026-10-29": "2026-10-29",
        "mishapolk-issue846-2026-10-30": "2026-10-30",
        **dict.fromkeys(L36_1104, "2026-11-03"),
        YIM_895: "2026-11-05",
        **dict.fromkeys(L51_1105, "2026-11-05"),
        **dict.fromkeys(L63_1109, "2026-11-09"),
        **dict.fromkeys(L71_1109, "2026-11-09"),
        **dict.fromkeys(L65_1109, "2026-11-09"),
        L76_1109: "2026-11-09",
        **dict.fromkeys(L81_1111[:3], "2026-11-10"),
        L81_1111[3]: "2026-11-11",
        L100_1111: "2026-11-11",
        **dict.fromkeys(L104_1111, "2026-11-11"),
        L107_1111: "2026-11-11",
        L110_1111: "2026-11-11",
        L120_1112: "2026-11-11",
        L132_1112: "2026-11-12",
        L154_1114[0]: "2026-11-14",
        L160_1114: "2026-11-14",
        **dict.fromkeys(L164_1114, "2026-11-11"),
        L170_1115: "2026-11-15",
        L181_1115: "2026-11-15",
        L187_1116: "2026-11-16",
        **dict.fromkeys(I1_1117, "2026-11-16"),
        ISSUE_1009: "2026-11-16",
        ISSUE_1012: "2026-11-18",
        **dict.fromkeys(W6_1118, "2026-11-17"),
        ISSUE_1038: "2026-11-18",
    }
    assert result["attribution"]["published"] == published.get(name, "2026-10-10")
    evidence = plan["evidence.yaml"]
    assert evidence["scope"]["n_values"] == list(rows)
    assert evidence["assurance"] == "reported"


def test_the_fang_plan_records_the_beyond_horizon_counts_as_dated_rows() -> None:
    coverage = reports.register_plan(_packet(FANG))["source-coverage.yaml"]
    (source,) = coverage["sources"]
    assert (
        source["claims_record"]
        == f"resources/web/{FANG}/acquisition/beyond-horizon-claims.json"
    )
    assert [
        (row["n"], row["value"], row["disposition"])
        for row in coverage["beyond_horizon_claims"]
    ] == [
        (343, "18.994903529220497", "tracked-outside-case-corpus"),
        (344, "18.995489275430816", "tracked-outside-case-corpus"),
    ]
    claims = coverage_check.load_claims(reports.ROOT / source["claims_record"])
    assert {row["n"]: row["value"] for row in coverage["beyond_horizon_claims"]} == claims


def test_a_claim_states_a_short_terminating_side_in_decimals_and_others_as_fractions() -> None:
    assert reports.claim_value(Fraction(3975917726395155753617729398543, 25 * 10**28)) == (
        "15.903670905580623014470917594172"
    )
    assert reports.claim_value(Fraction(10, 3)) == "10/3"
    assert reports.claim_value(Fraction(1, 2**200)).count("/") == 1


# --------------------------------------------------------------------------- derived facts

SYNTHETIC = "synthetic-derived-2026-10-10"
DATE = "2026-10-10T00:00:00Z"


def _git(directory: Path, *arguments: str) -> str:
    environment = {**os.environ, "GIT_AUTHOR_DATE": DATE, "GIT_COMMITTER_DATE": DATE}
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
    completed = subprocess.run(
        ["git", *identity, "-C", str(directory), *arguments],
        capture_output=True,
        text=True,
        check=True,
        env=environment,
    )
    return completed.stdout.strip()


def _upstream(tmp_path: Path, certificate: Mapping[str, Any]) -> tuple[Path, str]:
    """A one-commit upstream repository holding one centred certificate, unlicensed."""
    upstream = tmp_path / "upstream"
    upstream.mkdir()
    _git(upstream, "init", "--quiet")
    (upstream / "certificate.json").write_text(json.dumps(certificate, indent=2) + "\n")
    _git(upstream, "add", "certificate.json")
    _git(upstream, "commit", "--quiet", "-m", "certificate")
    return upstream, _git(upstream, "rev-parse", "HEAD")


def _readme(packet: Path, rows: list[Any]) -> None:
    table = "\n".join(row.markdown() for row in rows)
    (packet / "README.md").write_text(
        "# Synthetic\n\n## Compressed Files\n\n"
        "| Stored File | Origin | Git Blob of Original | SHA-256 of Original |\n"
        f"| --- | --- | --- | --- |\n{table}\n"
    )


@pytest.fixture
def derived(private: Callable[[str], Path], tmp_path: Path) -> tuple[Path, Path]:
    """A derived-only packet written from a synthetic checkout, and the checkout."""
    upstream, commit = _upstream(tmp_path, CENTRED)
    packet = reports.WEB / SYNTHETIC
    (packet / "acquisition").mkdir(parents=True)
    _write_json(
        packet / "acquisition/declaration.json",
        {
            "format": "external-source-declaration-v1",
            "id": "synthetic",
            "source_url": "https://example.invalid/synthetic",
            "source_ref": "main",
            "source_commit": commit,
            "retrieved_at_utc": "2026-10-10T00:00Z",
            "git_scope": "The one file of a synthetic one-commit repository.",
            "archived_dir": "source",
            "license": "None stated: derived-only custody.",
            "claims": ["s(2) <= 3, a synthetic centred certificate."],
            "scope": ["certificate.json"],
            "pinned_only": [{"match": "certificate.json", "reason": "Derived-only custody."}],
        },
    )
    reports.acquire_source.acquire(packet, upstream, reports.REPO)
    declaration = _json(private(DELEEUW) / reports.DECLARATION)
    declaration.update(
        {
            "issue": "https://example.invalid/issue",
            "certificates": [
                {
                    "n": 2,
                    "path": "certificate.json",
                    "format": "centred-json",
                    "offered": "3.0",
                    "first_committed": DATE,
                    "fact": "facts/n-002.yaml",
                }
            ],
            "requested": [2],
            "replayed": [2],
            "houses": [
                {
                    "n": 2,
                    "reader": "grid",
                    "source_key": "[Kingbird]",
                    "holders": "the grid",
                    "reported_value": "2",
                    "verified_value": "2",
                    "evidence": ["E-basic-grid-upper"],
                }
            ],
            "pending": [],
        }
    )
    _write_json(packet / reports.DECLARATION, declaration)
    _readme(packet, [])
    _readme(packet, reports.derive(packet, upstream))
    return packet, upstream


def test_a_derived_fact_reads_offline_as_the_certificate_it_was_derived_from(
    derived: tuple[Path, Path],
) -> None:
    packet, upstream = derived
    assert not (packet / "source").exists() or not any((packet / "source").iterdir())
    raw = (upstream / "certificate.json").read_bytes()
    expected = reports.parse_certificate(raw, 2, "centred-json")
    assert reports.read_facts(packet) == {2: expected}
    assert [row.stored for row in reports.derive(packet, upstream, check=True)] == [
        "facts/n-002.yaml.gz"
    ]
    fact = gzip.decompress((packet / "facts/n-002.yaml.gz").read_bytes()).decode()
    assert "revision_sha256:" in fact


def test_derivation_refuses_a_checkout_that_does_not_yield_the_packet(
    derived: tuple[Path, Path],
) -> None:
    packet, upstream = derived
    changed = {**CENTRED, "side": "4"}
    (upstream / "certificate.json").write_text(json.dumps(changed, indent=2) + "\n")
    with pytest.raises(reports.ReportError, match="does not yield this packet"):
        reports.derive(packet, upstream, check=True)
    _git(upstream, "commit", "--quiet", "-am", "a later revision")
    with pytest.raises(reports.ReportError, match="does not yield this packet"):
        reports.derive(packet, upstream, check=True)


def test_a_derived_fact_that_names_other_bytes_is_refused(derived: tuple[Path, Path]) -> None:
    packet, _upstream = derived
    stored = packet / "facts/n-002.yaml.gz"
    text = gzip.decompress(stored.read_bytes()).decode()
    marker = "revision_sha256: "
    start = text.index(marker) + len(marker)
    text = text[:start] + "a" * 64 + text[start + 64 :]
    stored.write_bytes(gzip.compress(text.encode(), mtime=0))
    _readme(packet, [reports.retained_data.describe(packet, stored, "receipt")])
    with pytest.raises(reports.ReportError, match="differs from its own rebuild"):
        reports.read_facts(packet)


def test_a_derived_fact_is_named_by_its_count(
    private: Callable[[str], Path],
) -> None:
    packet = private(DELEEUW)
    path = packet / reports.DECLARATION
    value = _json(path)
    value["certificates"][0]["fact"] = "facts/n-70.yaml"
    _write_json(path, value)
    with pytest.raises(reports.ReportError, match=r"facts/n-NNN\.yaml"):
        reports.load_declaration(packet)


@pytest.mark.parametrize("name", DERIVED)
def test_the_derived_packets_admit_every_certificate_at_its_printed_exact_side(
    name: str,
) -> None:
    packet = _packet(name)
    declaration = reports.load_declaration(packet)
    certificates = reports.read_facts(packet)
    assert list(certificates) == [row["n"] for row in declaration["certificates"]]
    for row in declaration["certificates"]:
        assert certificates[row["n"]].side == Fraction(row["offered"])
    rows = _rows(name)
    assert all(row["smallest"] == reports.THIS for row in rows.values())
    assert all(row["case"]["relation"] == "below" for row in rows.values())


def test_the_n232_case_reports_a_catalogue_print_under_its_verified_ceiling() -> None:
    row = _rows(SQUISH_481)[232]
    assert row["case"]["reported_relation"] == "below"
    # The verified lane prints Evan Daniel's certificate side rounded up at 14 places; the
    # comparison is with the certificate's exact side, rebuilt from its packet.
    exact = Fraction(row["case"]["exact_side"])
    assert exact == Fraction(3944543648263005692141767432271, 250000000000000000000000000000)
    assert exact < Fraction(row["case"]["verified_value"]) < exact + Fraction(1, 10**14)
    assert Fraction(row["case"]["reported_value"]) < exact
    assert row["case"]["result"] == "T-101"


def test_the_481_claims_compare_issue_476_from_its_own_packet() -> None:
    rows = _rows(SQUISH_481)
    for n in (237, 263, 270, 303):
        (couzo,) = [other for other in rows[n]["pending"] if other["report"] == "#476"]
        assert couzo["relation"] == "below"
        assert Fraction(couzo["exact_side"]) == reports.read_facts(_packet(COUZO))[n].side


# --------------------------------------------------------------------------- decimal packet

MARGINS = "receipts/decimal-pose-margins.json"
#: Where the issue's ceiling is below the case's verified ceiling.
BELOW_CASE = (84, 86, 103, 105, 108, 127, 131, 132, 175, 180, 258, 267, 270, 302, 303, 306)


def test_each_decimal_fact_is_the_issue_ceiling_by_the_dilation_the_margins_measured() -> None:
    packet = _packet(MISHAPOLK)
    measured = {row["n"]: row for row in _json(packet / MARGINS)["files"]}
    record = _json(packet / reports.acquire_source.RECORD)
    pinned = {item["path"]: item["sha256"] for item in record["sources"][0]["pinned_only"]}
    certificates = reports.read_facts(packet)
    assert list(certificates) == list(measured)
    for row in reports.load_declaration(packet)["certificates"]:
        n, certificate = row["n"], certificates[row["n"]]
        options = {option["name"]: option["value"] for option in row.get("options", [])}
        assert (row["format"], options["half_angle_places"]) == ("decimal-dilation", "32")
        # The measured file, at the digest the packet pins, with the dilation it measured.
        assert measured[n]["path"] == row["path"]
        assert measured[n]["sha256"] == pinned[row["path"]]
        assert Fraction(options["dilation"]) == Fraction(measured[n]["dilation"])
        printed = Fraction(measured[n]["printed_side"])
        assert certificate.side == Fraction(options["dilation"]) * printed
        # The side is the issue's ceiling exactly, which the interval route proved packs.
        assert certificate.side == Fraction(row["offered"])
        assert measured[n]["target_side"] == row["offered"]
        assert measured[n]["at_target_side"]["verdict"] == "packing"
        assert all((pose.t * 10**32).denominator == 1 for pose in certificate.poses)


def test_the_decimal_claims_find_the_ceiling_smallest_only_at_103_and_258() -> None:
    rows = _rows(MISHAPOLK)
    assert [n for n, row in rows.items() if row["smallest"] == reports.THIS] == [103, 258]
    assert [n for n, row in rows.items() if not row["requested"]] == [132, 267]
    below = tuple(n for n, row in rows.items() if row["case"]["relation"] == "below")
    assert below == BELOW_CASE
    assert all(row["case"]["relation"] == "above" for n, row in rows.items() if n not in below)
    earlier = {
        n
        for n, row in rows.items()
        for other in row["pending"]
        if other["report"].startswith(("T-128", "T-130")) and other["relation"] == "above"
    }
    assert earlier == {84, 86, 105, 108, 127, 131, 175, 180, 270, 306}
    assert {n: rows[n]["smallest"] for n in (132, 267, 302, 303)} == {
        132: "#476",
        267: "#476",
        302: "#481",
        303: "#481",
    }


# --------------------------------------------------------------------------- 11 October packets

#: Ryan Xu's printed side at 261 (#432); his certificate dilates its centres by 1 + 10^-12.
RYXU_261 = Fraction(83393899377, 5 * 10**9)
#: Issue #501's sides, the README's at 41019fb, before c3d17ab replaced all three files.
ISSUE_501 = {155: "12.952425406986414", 156: "12.979172613722533", 211: "14.996336737028043"}


def test_the_barnett_pins_are_the_certificates_the_issue_and_its_attachment_name() -> None:
    record = _json(_packet(BARNETT) / reports.acquire_source.RECORD)
    pinned = {item["path"]: item["sha256"] for item in record["sources"][0]["pinned_only"]}
    assert pinned["certificates/n146.cert"] == (
        "77b5524f387472a8e5996e319d05735e2a6a0046c24e7043995549bf3945fa3d"
    )
    assert pinned["certificates/n261.cert"] == (
        "9141f7eb86ae23388d349efd810992727f16ca09bc9d0d1a5b94cd5e2a3f0019"
    )


def test_the_barnett_certificates_are_smallest_only_at_the_two_requested_counts() -> None:
    rows = _rows(BARNETT)
    assert [n for n, row in rows.items() if row["requested"]] == [146, 261]
    assert [n for n, row in rows.items() if row["smallest"] == reports.THIS] == [146, 261]
    # Every certificate of the release is below its case's ceiling, and each of the five
    # the README marks superseded is above a pending entry at its count.
    assert all(row["case"]["relation"] == "below" for row in rows.values())
    assert {n: row["smallest"] for n, row in rows.items() if not row["requested"]} == {
        70: "T-146 (no issue)",
        103: "T-146 (no issue)",
        123: "T-146 (no issue)",
        237: "T-140 (#488)",
        295: "T-146 (no issue)",
    }


def test_the_barnett_146_side_is_below_the_regularized_certificate_by_7e8() -> None:
    row = _rows(BARNETT)[146]
    (regularized,) = row["pending"]
    assert (regularized["result"], regularized["relation"]) == ("T-146", "below")
    margin = Fraction(regularized["exact_side"]) - Fraction(row["exact_side"])
    assert Fraction(7, 10**8) < margin < Fraction(8, 10**8)
    assert Fraction(row["case"]["difference"]) > margin


def test_the_barnett_261_side_is_below_ryan_xus_side_and_not_only_his_dilation() -> None:
    row = _rows(BARNETT)[261]
    ceiling = Fraction(row["case"]["exact_side"])
    assert ceiling == RYXU_261 * (1 + Fraction(1, 10**12))
    side = Fraction(row["exact_side"])
    # The ceiling's dilation is 1.67e-11; the certificate is below the undilated side too.
    assert side < RYXU_261 < ceiling
    assert Fraction(5, 10**11) < RYXU_261 - side < Fraction(6, 10**11)
    assert row["pending"] == []


def test_the_ostashev_certificates_are_below_the_issue_sides_and_smallest_everywhere() -> None:
    rows = _rows(OSTASHEV)
    assert list(rows) == list(ISSUE_501)
    for n, row in rows.items():
        assert (row["smallest"], row["case"]["relation"]) == (reports.THIS, "below")
        # The issue's s(n) <= v follows from the smaller side retained at c3d17ab.
        assert Fraction(row["exact_side"]) < Fraction(ISSUE_501[n])
    (couzo,) = rows[155]["pending"]
    assert (couzo["result"], couzo["relation"]) == ("T-128", "below")


def test_each_ostashev_side_is_its_labelled_optimum_dilated_by_1e60() -> None:
    packet = _packet(OSTASHEV)
    source = reports.REPO / reports.acquisition(packet)["archived_path"]
    for n, certificate in reports.read_facts(packet).items():
        text = (source / f"records/n{n:04d}.sqcert").read_text(encoding="utf-8")
        (claimed,) = [
            line.split()[-1] for line in text.splitlines() if line.startswith("# claimed_s:")
        ]
        assert certificate.side == Fraction(claimed) * (1 + Fraction(1, 10**60))


# --------------------------------------------------------------------------- 14 October packets

#: Issue #593's 16-place prints at four counts: binary64 values, not rounded-up sides.
ISSUE_593_PRINTS = {
    129: "11.8700138504044652",
    207: "14.8809603715580003",
    237: "15.9027050578663669",
    308: "17.9982698795262550",
}


def _manifest(name: str) -> dict[str, str]:
    """A packet's upstream manifest: the SHA-256 of each pinned or retained path."""
    path = _packet(name) / reports.acquire_source.MANIFEST
    rows = (line.split(None, 1) for line in path.read_text(encoding="utf-8").splitlines())
    return {where.removeprefix("./"): digest for digest, where in rows}


def test_the_593_prints_are_refused_and_each_census_fraction_is_admitted() -> None:
    packet = _packet(MISHAPOLK_593)
    declaration = reports.load_declaration(packet)
    certificates = reports.read_facts(packet)
    assert [row["n"] for row in declaration["certificates"]] == list(certificates)
    # 51's case ceiling is Ryan Xu's radical side, which no house reader states.
    assert 51 not in certificates
    assert len(certificates) == 72
    for row in declaration["certificates"]:
        assert certificates[row["n"]].side == Fraction(row["offered"])
        assert row.get("printed_in", "").endswith("/certificates/census.json")
    for n, printed in ISSUE_593_PRINTS.items():
        with pytest.raises(reports.ReportError, match="does not round up"):
            reports.admit(certificates[n], printed)


# Complete 72-certificate and competing-house claim rebuild: 12.76s CALL in full
# run 38756833833. Its exact comparisons stay intact in the existing slow lane.
@pytest.mark.slow
def test_the_593_release_is_smallest_only_at_237_and_ties_couzo_at_211_and_241() -> None:
    rows = _rows(MISHAPOLK_593)
    relations: dict[str, int] = {}
    for row in rows.values():
        relation = row["case"]["relation"]
        relations[relation] = relations.get(relation, 0) + 1
    # Three cases moved below these sides since the read: 175, 232 and 264 hold Daniil
    # Ostashev's issue-528 houses (T-158).
    assert relations == {"above": 18, "equal": 40, "below": 14}
    assert [n for n, row in rows.items() if row["smallest"] == reports.THIS] == [237]
    for n in (211, 241):
        assert rows[n]["tied"] == [reports.THIS, "#586"]
    # At 129, 176, 204, 303 and 304 Ostashev's earlier sides are below by under 1e-30.
    earlier = {129: "#562", 176: "#575", 204: "#562", 303: "#562", 304: "#575"}
    for n, report in earlier.items():
        (ostashev,) = [item for item in rows[n]["pending"] if item["report"] == report]
        assert ostashev["relation"] == "above"
        assert 0 < -Fraction(ostashev["difference"]) < Fraction(1, 10**30)


def test_thirteen_593_files_are_certificates_already_retained_from_others() -> None:
    mine = _manifest(MISHAPOLK_593)
    couzo = {**_manifest(COUZO), **_manifest(COUZO_488), **_manifest(COUZO_506)}
    for n in (105, 108, 127, 209, 267, 305, 306):
        assert mine[f"certificates/n{n}.cert"] == couzo[f"certificates/n{n}.cert"]
    certificates = _packet(REGULARIZED) / "source/search/regularize/lists/certs"
    for n in (70, 102, 123, 269, 292, 295):
        raw = gzip.decompress((certificates / f"n-{n:03d}.cert.gz").read_bytes())
        assert mine[f"certificates/n{n}.cert"] == hashlib.sha256(raw).hexdigest()


def test_the_573_release_is_nowhere_smallest_and_shares_four_files_with_593() -> None:
    rows = _rows(MISHAPOLK_573)
    assert [n for n, row in rows.items() if row["requested"]] == [103, 153, 207, 209, 258, 270]
    assert all(row["smallest"] != reports.THIS for row in rows.values())
    # At 154 and 175 the cases have since taken Evan Daniel's and Daniil Ostashev's houses
    # (T-160, T-158), which are smaller.
    below = [n for n, row in rows.items() if row["case"]["relation"] == "below"]
    assert below == [153, 207]
    early, late = _manifest(MISHAPOLK_573), _manifest(MISHAPOLK_593)
    for n in (103, 153, 207, 258):
        assert early[f"certificates/square-{n}.cert"] == late[f"certificates/n{n}.cert"]
    for n in (209, 270):
        assert early[f"certificates/square-{n}.cert"] != late[f"certificates/n{n}.cert"]


#: Mykhailo Polkovskyi's issue-719 release, derived facts only (T-229 at 105 and 204).
MISHAPOLK_719 = "mishapolk-issue719-2026-10-22"


@pytest.mark.slow
@pytest.mark.parametrize("where", ["at-contact", "past-contact"])
@pytest.mark.parametrize("control", kernel.SHARP_CONTROLS)
def test_both_routes_meet_contact_and_refuse_1e30_past_it_at_719s_105(
    control: str, where: str
) -> None:
    """RF-7 of the 22 October stage 4 review of T-229: the receipt's two controls are gross
    (a duplicated square, gap -1, and a square moved outside), while #719's 105 certificate
    clears every wall by exactly 5e-21 and every pair by about 1e-20, below the binary64
    spacing of its coordinates, so a route rounding at binary64 or tolerating 1e-15 would
    pass it as retained. The kernel's two sharp controls on that certificate's derived
    fact: the side lowered by its least far-wall clearance, or its tightest pair closed
    along its best separating axis, is accepted by both maintained routes at exact contact
    with the margin exactly 0, and refused by both 1e-30 past it at exactly -1e-30, as the
    review's controls found at both counts
    (review/review-2026-10-22/outputs/out-controls-T-229-n105.json in the packet). Each
    case runs both routes over 5,460 pairs after admitting the fact, a few seconds in all,
    above the quick lane's per-test ceiling, so it runs in the deep surface."""
    certificate = reports.read_facts(_packet(MISHAPOLK_719), numbers=[105])[105]
    margin = "wall" if control == "side-lowered-past-wall-contact" else "gap"
    past = where == "past-contact"
    verdicts = kernel.run_sharp(certificate, control, past=past)
    for route in kernel.ROUTES:
        assert verdicts[route]["passed"] is not past, route
        assert verdicts[route][margin] == (-kernel.SHARP_EPSILON if past else 0), route


@pytest.mark.slow
@pytest.mark.parametrize("where", ["at-contact", "past-contact"])
@pytest.mark.parametrize("control", kernel.SHARP_CONTROLS)
def test_both_routes_meet_contact_and_refuse_1e30_past_it_at_the_lower_204(
    control: str, where: str
) -> None:
    """The release's second 204 file (T-231, packet mishapolk-n204-2026-10-22): the
    receipt's two controls are gross (a duplicated square, gap -1, and a square moved
    outside), while this certificate clears every wall by exactly 5e-21 and every pair by
    about 1e-20, below the binary64 spacing of its coordinates. The kernel's two sharp
    controls, the side lowered by its least far-wall clearance or its tightest pair closed
    along its best separating axis, are accepted by both maintained routes at exact contact
    with the margin exactly 0 and refused by both 1e-30 past it at exactly -1e-30, as the
    packet's receipts/sharp-controls.json records. Each case runs both routes over 20,706
    pairs, a few seconds, above the quick lane's per-test ceiling, so it runs in the deep
    surface."""
    certificate = reports.read_facts(_packet(MISHAPOLK_N204), numbers=[204])[204]
    margin = "wall" if control == "side-lowered-past-wall-contact" else "gap"
    past = where == "past-contact"
    verdicts = kernel.run_sharp(certificate, control, past=past)
    for route in kernel.ROUTES:
        assert verdicts[route]["passed"] is not past, route
        assert verdicts[route][margin] == (-kernel.SHARP_EPSILON if past else 0), route


def _beyond_row(n: int, side: Fraction, read_on: str) -> tuple[Any, legacy.Certificate, Any]:
    """One certificate beyond the horizon, in a declaration read on ``read_on``."""
    row = {
        "n": n,
        "path": f"certificates/n{n}.cert",
        "format": "rational",
        "offered": str(side),
        "first_committed": f"{read_on}T00:00:00Z",
    }
    declaration = {
        "issue": "#999",
        "read_on": read_on,
        "houses": [],
        "pending": [],
        "requested": [n],
        "replayed": [n],
    }
    return row, legacy.Certificate(n, side, ()), declaration


def _unread(reader: str, n: int) -> Fraction:
    raise AssertionError(f"n = {n}: no case is read beyond the horizon ({reader})")


def test_a_declaration_read_from_23_october_stands_beyond_324_on_goebel_s_construction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review A of #754, A2 (think-v022), on the owner's answer on #613 (think-8krd):
    Göbel's constructions are the baseline beyond n = 324. A declaration read on or after
    23 October 2026 compares each certificate beyond the horizon with Göbel's construction
    at its count as well as the grid, so a side above it is not the smallest. One read
    before keeps the grid alone, as the 15 frozen claim records do. At 1074, past the
    retained program's largest member, the maintained module gives the construction; with
    every build capped at that program's limit of 1100, no build proves the side final
    there and the newer reading refuses (think-llit)."""
    above = Fraction("19.71")  # 369: Göbel's 19 + 1/2*sqrt(2) is 19.7071..., the grid 20
    row, certificate, declaration = _beyond_row(369, above, "2026-10-23")
    later = cast("dict[str, Any]", reports.claim_row(row, certificate, declaration, _unread))
    assert later["smallest"] == "Göbel's construction"
    assert later["construction"]["form"] == "19 + 1/2*sqrt(2)"
    assert later["construction"]["relation"] == "above"
    assert "above Göbel's construction 19 + 1/2*sqrt(2)" in reports.comparison(later)
    row, certificate, declaration = _beyond_row(369, above, "2026-10-22")
    earlier = cast("dict[str, Any]", reports.claim_row(row, certificate, declaration, _unread))
    assert earlier["smallest"] == reports.THIS
    assert "construction" not in earlier
    row, certificate, declaration = _beyond_row(369, Fraction("19.7"), "2026-10-23")
    below = cast("dict[str, Any]", reports.claim_row(row, certificate, declaration, _unread))
    assert (below["smallest"], below["construction"]["relation"]) == (reports.THIS, "below")
    row, certificate, declaration = _beyond_row(1074, Fraction("32.9"), "2026-10-23")
    far = cast("dict[str, Any]", reports.claim_row(row, certificate, declaration, _unread))
    assert (far["smallest"], far["construction"]["relation"]) == (reports.THIS, "below")
    assert far["construction"]["form"] == "33 + 1/2*sqrt(2)"
    monkeypatch.setattr(goebel_construction, "MAX_BUILD", 1100)
    with pytest.raises(reports.ReportError, match="n = 1074: no build to 1100 proves"):
        reports.claim_row(row, certificate, declaration, _unread)


# --------------------------------------------------------------------------- issue 1012
# The intake pass's lane c7-pointers of 20 November 2026 (think-wvr8): Joost de Winter's
# corner Witness/v2 at 109 (#1012's comment of 18 November), his exact transcription of
# Tomáš Kodaj's CC0 Kaggle rows. These hold what is particular to the packet: the digests
# lane w10-1118 recorded for the attachment's members, the exact side the comment states, the
# house and the gain, the ledger's verdict, the retained control plan and sharp controls, the
# identity measurements, the option D comparison with Samanyu-dev's public 109 shrunk to first
# contact, and the L-step scan the register's notes cite. They read the packet and the ledger
# only, and live here rather than in a module of their own so that the suite's shard record
# names them (test_suite_files).

I1012_LEDGER = reports.ROOT / "campaign/issue-intake/upper-bounds-1012-20261120"
#: The SHA-256 of the attachment's members, as lane w10-1118 recorded them on think-wvr8 on
#: 18 November from its own retrieval of the zip.
I1012_MEMBERS = {
    "n109_kaggle/n109_tomkodaj.csv": (
        "c4f76a5a0dcf6055da754bc35a8ea23abb832109b4d0dc4c534924f47b631e8b"
    ),
    "n109_kaggle/n109_tomkodaj.yaml": (
        "56b4655fada7dfd5d54c1483b021d5b700ecb5c41beba2865a6a8ef7e223b3fb"
    ),
    "n109_kaggle/verification.txt": (
        "d9647ac120a2bfeaac88dc12f48ea60c8fddb451cd855ff007b94aec20ac38d4"
    ),
}
#: The control plan's SHA-256, recorded on think-wvr8 before any route decided the certificate.
I1012_PLAN = "323a526f22032acd4a7636381d0a170ac914192eb770329aec92a9efbfdcd49b"
#: The SHA-256 of best_fit_101_500.csv at Samanyu-dev/squares_in_squares 53551d7.
I1012_SAMANYU = "377b9177febf1b89f08d655531880fb683666e494a3b303f10645e7440996c04"
I1012_SIDE = Fraction(547464479047171949843, 50000000000000000000)


def test_the_packet_holds_the_attachments_members_byte_for_byte() -> None:
    text = (_packet(ISSUE_1012) / "acquisition/upstream-subtree.sha256").read_text("utf-8")
    manifest = {
        path.removeprefix("./"): digest
        for digest, path in (line.split(maxsplit=1) for line in text.splitlines())
    }
    assert {path: manifest[path] for path in I1012_MEMBERS} == I1012_MEMBERS


def test_the_side_is_the_comments_exact_fraction_read_from_squares_numbered_from_zero() -> None:
    declaration = reports.load_declaration(_packet(ISSUE_1012))
    assert declaration["issue"].endswith("/issues/1012")
    assert declaration["requested"] == declaration["replayed"] == [109]
    (row,) = declaration["certificates"]
    assert row["offered"] == "547464479047171949843/50000000000000000000"
    assert reports.row_options(row) == {reports.FIRST_ID: "0"}
    assert reports.read_facts(_packet(ISSUE_1012), {109})[109].side == I1012_SIDE
    # The issue's first print, rounded to nearest, lies below the side and bounds nothing.
    assert Fraction("10.949289580943") < I1012_SIDE <= Fraction("10.949289580944")


def test_the_certificate_is_below_the_house_by_the_gain() -> None:
    row = reports.check_claims(_packet(ISSUE_1012))["results"][0]
    case = row["case"]
    assert (row["smallest"], case["relation"], case["result"]) == (
        reports.THIS,
        "below",
        "T-101",
    )
    assert row["pending"] == []
    assert f"{float(Fraction(case['difference'])):.4e}" == "4.5789e-04"


def test_the_ledger_records_the_comment_as_a_new_packing() -> None:
    ledger = _json(I1012_LEDGER / "ledger.json")
    walked = {
        count["n"]: [(step["report"], step["verdict"]) for step in count["steps"]]
        for count in ledger["counts"]
    }
    assert walked == {109: [("#1012 update", "recorded")]}


def test_the_control_plan_is_the_one_hashed_on_the_bead() -> None:
    plan = (_packet(ISSUE_1012) / "receipts/controls-plan-1012-n109.md").read_bytes()
    assert hashlib.sha256(plan).hexdigest() == I1012_PLAN


def test_the_retained_sharp_controls_meet_contact_and_refuse_1e30_past_it() -> None:
    """Square 39 touches its wall, so it grows by 0 and is accepted at contact; the least
    pair gap, about 2.0e-15 at squares 60 and 70, exceeds the step, so square 70 enlarged to
    its partner is refused at contact for its shape alone."""
    record = _json(sharp.receipt_path(_packet(ISSUE_1012), [109], 109))
    assert (record["n"], record["packet"], record["all_as_expected"]) == (109, ISSUE_1012, True)
    assert record["epsilon"] == str(kernel.SHARP_EPSILON)
    assert {row["control"] for row in record["controls"]} == set(sharp.CONTROLS)
    assert len(record["controls"]) == 11
    for row in record["controls"]:
        assert row["as_expected"] is True
        verdicts = {
            route: (
                outcome["passed"],
                tuple(outcome["failures"]),
                outcome["wall"],
                outcome["gap"],
            )
            for route, outcome in row["routes"].items()
        }
        assert set(verdicts) == set(kernel.ROUTES)
        assert len(set(verdicts.values())) == 1
    wall = [row for row in record["controls"] if row["control"] == sharp.ENLARGED_WALL]
    assert wall[0]["detail"]["square"] == 39
    assert Fraction(wall[0]["detail"]["wall_clearance"]) == 0
    pair = next(
        row
        for row in record["controls"]
        if row["control"] == sharp.ENLARGED_PAIR and row["where"] == "at-contact"
    )
    assert (pair["detail"]["square"], pair["detail"]["partner"]) == (70, 60)
    assert pair["expected_failures"] == ["shape"]


def test_the_identity_pairs_it_with_samanyu_devs_109_and_kodajs_rows_not_the_house() -> None:
    record = _json(_packet(ISSUE_1012) / "measure/identity.json")
    assert record["inputs"]["SAMANYU-53551d7"]["sha256"] == I1012_SAMANYU
    pairs = {pair["against"]: pair for pair in record["pairs"]}
    assert pairs["T-101"]["nearest_centre"]["one_to_one"] is False
    assert pairs["T-101"]["assignment"]["moved_beyond"]["1e-1"] == 56
    samanyu = pairs["SAMANYU-53551d7"]
    assert samanyu["nearest_centre"]["one_to_one"] is True
    assert samanyu["assignment"]["moved_beyond"]["1e-3"] == 37
    assert samanyu["assignment"]["moved_beyond"]["1e-1"] == 0
    rows = pairs["KODAJ-ROWS"]
    assert rows["assignment"]["moved_beyond"]["1e-9"] == 0
    assert record["tilts"]["KODAJ"]["tilted_beyond_1_degree"] == 45
    assert record["tilts"]["SAMANYU-53551d7"]["tilted_beyond_1_degree"] == 45


def test_option_d_the_certificate_lies_within_samanyu_devs_padding() -> None:
    """The owner's option D (think-b0w5): Samanyu-dev's 109, read exactly and boxed at its
    own extent, contracted uniformly to first contact has margin 1.9960e-12; the gain is
    0.9721 of it, so the contracted predecessor lies 5.57e-14 below this certificate, which
    restates it. Its own margin is 1.99e-14."""
    record = _json(_packet(ISSUE_1012) / "measure/contraction-n109-samanyu.json")
    assert record["certificate"]["sha256"] == I1012_SAMANYU
    assert (record["certificate"]["label"], record["binding_pair"]) == (
        "SAMANYU-53551d7",
        [17, 73],
    )
    assert record["routes_accept"] is True
    assert all(verdict["passed"] for verdict in record["certificate_routes"].values())
    against = record["against"]
    assert against["certificate"] == {"label": "KODAJ", "input": "packet", "packet": ISSUE_1012}
    assert Fraction(against["side"]) == I1012_SIDE
    assert against["within_margin"] is True
    assert against["gain_over_margin"] == "0.9721"
    below = I1012_SIDE - Fraction(record["contracted_side"])
    assert Fraction(55, 10**15) < below < Fraction(56, 10**15)
    own = _json(_packet(ISSUE_1012) / "measure/contraction-n109-own.json")
    assert (own["certificate"]["label"], own["binding_pair"]) == ("KODAJ", [60, 70])
    assert 0 < Fraction(own["margin"]) < Fraction(2, 10**14)


def test_the_l_step_scan_stands_the_side_in_and_carries_it_nowhere() -> None:
    record = _json(_packet(ISSUE_1012) / "measure/l-step-scan.json")
    assert {int(n): Fraction(side) for n, side in record["with"].items()} == {109: I1012_SIDE}
    steps = record["l_step"]["improves"] + record["l_step"]["extensions"]
    assert not [row for row in steps if 109 in (row["n"], row["from"])]
    assert record["monotonicity"]["improves"] == []
