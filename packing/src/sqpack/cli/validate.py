"""Run the packing project's refactor, evidence, and infrastructure checks.

The command is read-only. Checks run concurrently, but their captured output is
replayed in the declared order so two runs remain comparable. Use `--edit` while
editing, `--push` before a push (the edit tier plus the behavioral tests reachable from
the change), `--only TEXT` for one named surface, `--skip TEXT` for everything but one,
the default command before a commit, and `--strict` before an unattended research
session or merge.

`--records` exists because of what breaks. Every CI failure on this branch was a
registry, generated view, or declared contract going stale, and none was a test; the
record steps run in about seventy seconds against the fast tier's eight minutes, which
is what made pushing without them the cheaper-looking move.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import math
import os
import platform
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
import traceback
import uuid
from collections.abc import Callable, Iterator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack, contextmanager, nullcontext, suppress
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Lock, Thread
from typing import Literal, Never, TextIO, override

from sqpack import gate_budgets
from sqpack.known_best import (
    ATLAS_SAMPLE_STRIDE,
    CALIBRATION_CORPUS,
    GRID_SAMPLE_STRIDE,
    KNOWN_BEST_COMPOSITES,
    KNOWN_BEST_CORPUS,
    SCREEN_SAMPLE_STRIDE,
    sample_strides_for_corpus,
    sampled_numbers,
    sorted_case_paths,
)
from sqpack.project import (
    ProjectLayoutError,
    add_version_argument,
    configured_project_root,
    require_project_root,
)
from sqpack.yamlio import safe_load

#: Per-corpus tripwires for the frontier and the escape screen. Each is a finding about
#: one corpus rather than a count derived from it, so it is pinned by the corpus label and
#: re-argued when the corpus grows (think-93on): the open-case counts, the records the
#: screen excludes by shape residual, and the screen's four findings.
FRONTIER_COUNTS: dict[str, tuple[int, int, int]] = {
    # (formal-open, reported-open, Nagamochi-bounded). 40 since 2026-09-22: exact and
    # interval replays promoted 18 external-certificate cases beyond the seven earlier
    # first-party replacements. 39 since 2026-09-27: a replayed external closed cover
    # proved s(32) = 6, so n = 32 left the open cases in both lanes. 38 since
    # 2026-09-29: replayed external mixed covers proved s(21) = 5 and s(45) = 7, so both
    # left the open cases; n = 45 was Nagamochi-bounded, n = 21 carried a certificate.
    # T-060's independent exact audit proves n=11, reducing both open lanes by one
    # in every corpus. Its previous reported-only status had already removed n=11
    # from the n=1..324 reported-open count. T-062 and T-063 report exact values
    # at n=60 and n=61, while T-064 reports the k^2-3 family. Its ten new open
    # instances n=78..321 bring the reported-open count down without changing
    # the formal-open or Nagamochi-bounded counts. 2026-10-01: T-066 and T-067 report
    # s(59) = 8 and s(77) = 9 from mixed covers not yet replayed here, so both left the
    # reported-open count in every corpus and stay formal-open. 2026-10-02: 21 merged
    # rectangle replays (T-045, T-070) took 17 open cases off Nagamochi's bound, and the
    # zmx2 replays of the s(60) and s(59) mixed covers (T-062, T-063, T-066) proved
    # n = 59, 60 and 61 in the verified lane; all three were already reported-proved and
    # none was Nagamochi-bounded, so only formal-open moves. 2026-10-02 later: the
    # completed zmx2 replay of the s(77) mixed cover (T-067) proved n = 77 and, by its
    # total below 78, n = 78; both were reported-proved and neither Nagamochi-bounded,
    # so formal-open falls by two in every corpus. The replayed s(76) >= 447/50 (T-072)
    # leaves n = 76 open. 2026-10-02, the merged replay of Hosono's n = 50 mixed
    # certificate (T-048) took n = 50 and, by its mass, n = 51 off Nagamochi's bound;
    # both stay open in both lanes, so only the Nagamochi-bounded count falls by two. The
    # same day the replayed mixed certificates of T-069 and T-071 took n = 37, 65, 66, 84,
    # 85, 87, 90 and 92 off it, eight more, all open in both lanes; n = 86 moved too, from
    # a rectangle certificate. Then the merged replays of Hosono's rectangle
    # certificates of 1 October (T-074) took n = 57, 58, 88, 89, 93 and 94 off it, six
    # more, all open in both lanes. 2026-10-03: the full replay of Valid7 and the built
    # Lean reduction proved T-064's s(k^2 - 3) = k, closing n = 97, 118, 141, 166, 193,
    # 222, 253, 286 and 321; all were reported-proved and Nagamochi-bounded, so the
    # formal-open and Nagamochi-bounded counts fall together, by one, five and nine. The
    # same day the replays of Hosono's six afternoon mixed certificates (T-075) took
    # n = 83, 91 and 96 off Nagamochi's bound, all open in both lanes, so only the
    # Nagamochi-bounded count falls, by three in every corpus. Then the n = 101 linear
    # certificate's replay of 2 October, recorded as T-080, took n = 101 to 105 off it,
    # all open in both lanes, so that count falls by five in the two larger corpora. The
    # same day Daniel's reported s(k^2 - 4) = k (T-081) made n = 96, 117, 140, 165, 192,
    # 221, 252, 285 and 320 reported-proved and left their verified lanes alone, so only
    # the reported-open count falls, by one, five and nine; and the n = 82 linear replay
    # (T-076) took n = 82 off Nagamochi's bound, by one in every corpus, on the line
    # that had not yet taken the correction. 0 Nagamochi-bounded since 2026-10-02,
    # independently: Nagamochi's Lemma 1 is false (think-589i), so no verified floor
    # rests on T-007 any more; the open cases' floors are Karakus 2026's, and
    # s(k^2-2) = k rests on the replayed Lean proof (T-086), so no case opened. The lines
    # merged on 2026-10-03: the formal-open and reported-open counts are the replays' and
    # reports' above, and the Nagamochi-bounded count is the correction's, zero; T-076
    # raised n = 82 from Karakus's floor instead, which moves none of the three counts.
    # 2026-10-12: Overbeck's candidate equality s(17) = L (T-153) made n = 17
    # reported-proved, as T-060's report did n = 11 on 2026-09-29, and left its verified
    # lane open, so only the reported-open count falls, by one in every corpus.
    # 2026-10-25: Jatloe's reported Lean proof that s(12) = 4 (T-245) made n = 12
    # reported-proved in the same way, its verified lane open, so the reported-open count
    # falls by one again in every corpus. 2026-10-31: the zmx2 replays of Khalili and
    # Gharabaghi's closed mixed cover (T-252) proved s(44) = 7 in both lanes; n = 44 was
    # open in both and not Nagamochi-bounded, so the formal-open and reported-open counts
    # fall by one in every corpus. 2026-11-02: zm_mixed.py's mutated-cover controls
    # completed the confirmation of Greff's mixed covers (T-184, T-191), and n = 76 and
    # n = 95 adopted s(76) = 9 and s(95) = 10 in both lanes; both were open in both and
    # not Nagamochi-bounded, so the formal-open and reported-open counts fall by two in
    # every corpus. The same day the s(95) cover, its total below 96, adopted s(96) = 10
    # in the verified lane (T-191); n = 96 was reported-proved already (T-081), so only
    # the formal-open count falls, by one in every corpus. 2026-11-14: Khalili and
    # Gharabaghi's reported family s(k^2 - 5) = k (T-298) made n = 116, 139, 164, 191,
    # 220, 251, 284 and 319 reported-proved, their verified lanes open, so only the
    # reported-open count falls, by four up to 200 and by eight up to 324. 2026-12-07:
    # wlo2's exact 32-mark proof-tree replay (T-367) proved s(27) = 5 + sqrt(2)/2 in both
    # lanes; n = 27 was open in both and not Nagamochi-bounded, so the formal-open and
    # reported-open counts fall by one in every corpus. 2026-12-10: wlo2's s(31) = 6
    # (T-382), Mira Cult's s(18) = (7 + sqrt(7))/2 (T-383), and Li's s(26) = (7 + 3*sqrt(2))/2
    # (T-384) close n = 18, 26 and 31 in the reported lane only (V0/C1), leaving their
    # verified lanes open, so the reported-open count falls by three in every corpus.
    # 2026-12-13: de Winter's s(20) = 5 (T-397, V0/C1) closes n = 20 in the reported lane
    # only, leaving its verified lane open, so the reported-open count falls by one in every
    # corpus.
    # 2026-12-15: Wave 4 clean-room V3/C3 closures close n = 17 (DrTorkal T-417, already
    # reported-proved on T-153), n = 20 (de Winter T-397 promoted from V0/C1 to V3/C3,
    # already reported-proved), and n = 190 (Vachharajani T-421, newly proved in both
    # lanes): formal-open falls by 2 in 1..100 and by 3 in 1..200/324/1024; reported-open
    # falls by 1 in 1..200/324/1024.
    # 2026-12-19: s(k^2 - 6) = k (k >= 9) family breakthrough (T-424..T-428 from #1309
    # Karakuş and #1290 de Winter, plus Lean formalization T-429 from #1306 Vachharajani)
    # closes 25 open cases in n = 1..324: 9 direct counts newly proved in both lanes
    # (75, 94, 115, 138, 163, 219, 250, 283, 318) plus 16 monotonicity counts at k^2 - 5
    # and k^2 - 4 (k = 11..18, already reported-proved on T-298/T-081, now verified proved).
    # Formal-open falls by 2 in 1..100, 13 in 1..200, and 25 in 1..324/1024; reported-open
    # falls by 2 in 1..100, 5 in 1..200, and 9 in 1..324/1024.
    # 2026-12-19: Wave 2B (T-436..T-444) closes 9 more open cases in both lanes:
    # n = 19 (Strydom #1329 T-436, preserving Fitzharding T-194 priority on reported lane),
    # n = 114, 137, 162, 189 (Karakuş #1333 T-437), and n = 218, 249, 282, 317 (de Winter
    # #1325 T-439), completing s(k^2 - 7) = k for every k >= 11 alongside T-442 and T-443.
    # Formal-open and reported-open each fall by 1 in 1..100, 5 in 1..200, and 9 in 1..324/1024.
    # 2026-12-20: Wave 2E promotes Mira Cult's T-383 (s(18) = (7 + sqrt(7))/2, #1050,
    # third-party replayed and audited by Gold14526 in #1348, companion T-455) from V0/C1
    # to V3/C3, closing n = 18 in the verified lane (already reported-proved on T-383):
    # formal-open falls by 1 in every corpus, while reported-open is unchanged.
    # 2026-12-20: Wave 4 promotes wlo2's T-382 (s(31) = 6, #1132, verified via Joost de
    # Winter's fast MIT-licensed chord-branching verifier in #1355, companion T-459) from
    # V0/C1 to V3/C3, closing n = 31 in the verified lane (already reported-proved on
    # T-382): formal-open falls by 1 in every corpus, while reported-open is unchanged.
    # 2026-12-23: Wave 5B registers reported optimality proofs at n = 30 (T-464, V3/C2,
    # de Winter #1368), n = 28 (T-465, V0/C1, FFMeat #1357), and n = 38 (T-466, V0/C1,
    # Vachharajani #1375), keeping all three open on the verified C3 lane: formal-open is
    # unchanged, while reported-open falls by 3 in every corpus.
    # 2026-12-25: the intake pass registers Vachharajani's reported Lean optimality proofs
    # s(43) = 7 (T-530, V0/C0) and s(248) = 16 (T-531, V0/C0) from #1444, keeping both
    # open on the verified lane: formal-open is unchanged, while reported-open falls by 1
    # in n = 1..100 and n = 1..200 (43 only) and by 2 in n = 1..324 and n = 1..1024.
    # 2026-12-27 (Wave 6 PR 2, owner decision A3): T-552 (n = 29), T-551 (n = 40), and
    # T-547 (n = 281, 316) register as reported (V0/C0), keeping all four open on the
    # verified lane: reported-open falls by 2 in n = 1..100 and 1..200 and by 4 in
    # n = 1..324 and 1..1024.
    # 2026-12-29 (intake lane AN, A3): T-580 (n = 41, de Winter #1489) registers as
    # reported (V0/C0), keeping n = 41 open on the verified lane: reported-open falls by
    # 1 in every corpus.
    # 2026-12-29 (intake lane AM, A3): T-576 (n = 58), T-577 (n = 93) and T-578 (n = 217)
    # register as reported (V0/C0), keeping all three open on the verified lane:
    # reported-open falls by 2 in n = 1..100 and 1..200 and by 3 in n = 1..324 and
    # 1..1024 (T-579 at n = 952 is outside the case records).
    "n=1..100": (43, 32, 0),
    "n=1..200": (111, 100, 0),
    "n=1..324": (203, 188, 0),
    # Readiness tripwire for n = 1..1024: n = 1..324 (203, 196, 0) plus the 700
    # counts n = 325..1024 across rows k = 19..32 (14 rows), where universal V3/C3
    # exact families close 8 * 14 = 112 counts in both verified and reported lanes
    # (k^2, T-084, T-086, T-064, T-427 for c = 4..6, T-442/T-443 for c = 7 -> 588
    # open in each lane, with T-180/T-456 V3/C3 supplying every open floor), and
    # 0 Nagamochi-bounded (T-085 refuted Lemma 1).
    "n=1..1024": (791, 776, 0),
}
#: n = 68, 103, 105, 110 and 131 left the exclusions on 2026-09-29, when their records
#: moved from UnitSquare renderings to Francisco Couzo's packings (T-056), and n = 69, the
#: last rendering, on 2026-10-05, when its record moved to the catalogue's packing (T-088),
#: whose retained witness is a binary64 parse of the SVG with unit squares to its precision.
SCREEN_EXCLUDED: dict[str, tuple[str, ...]] = {
    "n=1..100": (),
    "n=1..200": (),
    "n=1..324": (),
    "n=1..1024": (),
}
#: (records with a separating square, those squares, records with any translating
#: square, those squares). Re-measured on 2026-09-29 for the 50 records T-056 and T-057
#: moved onto Couzo's and de Winter's packings, whose optimized poses leave fewer squares
#: free to separate than the catalogue packings they replaced. Re-measured again on
#: 2026-09-30 for the live corpus after the catalogue refresh moved n = 126 and 179 onto
#: de Winter's and Stead's packings, and on 2026-10-05 after n = 69, 83 and 87 took the
#: catalogue's September 2026 packings (T-088, T-089), when n = 69 was screened for the first
#: time, and again that day after Couzo's 3 October packings at n = 208, 209, 228, 263, 272,
#: 303 and 306 (T-092), which their import left unscreened; the two smaller corpora are not
#: re-measured. The complete 324-record replay on 2026-10-07 after SQUISH's eleven
#: imported poses (T-113, T-114) took 364.07s. The twelve T-115 update poses were
#: re-screened serially in 107.952s; unselected records remain unchanged. All three
#: corpus tripwires below are the sums over the current retained square motions.
#: The three T-117/T-118 rational refinements replace the motions at 68, 105 and 292;
#: these are the corresponding sums from their refreshed retained numerical screen.
#: T-119 replaces the houses at 266, 270 and 272. T-125/T-126 replace eighteen
#: more houses. Their selected-case numerical refresh preserves every other screen
#: row and produces these measured current aggregate tripwires.
#: T-127 refreshes fourteen Gupta rows; all three corpus tripwires below sum their
#: current complete retained motions, with the other 310 screen rows unchanged.
#: The house adoption of 11 October 2026 (think-fvz4) re-screened its 42 counts, with the
#: other 282 rows unchanged, its pass of 12 October the nine counts it moved, and the pass
#: for issue 528 (T-158) the three counts it moved, 175, 232 and 264, and the pass of 15
#: October 2026 the eighteen counts it moved, 105, 129, 146, 153, 154, 156, 176, 204, 207,
#: 211, 237, 241, 261, 271, 272, 302, 303 and 304, and the pass of 16 October 2026 the
#: fifteen it moved, 129, 146, 154, 156, 175, 176, 204, 211, 232, 237, 264, 271, 302, 303
#: and 304, and the pass of 17 October 2026 the 37 it moved to T-174 (think-3mry), and
#: the pass of 19 October 2026 the five it moved to Evan Daniel's certificates: 155, 229,
#: 236 and 271, and 183 (T-220, think-jh4w), whose new witness has one strictly
#: separating square, index 11, the one the source calls its rattler, and 28 that
#: translate, against the grid's 14, and the pass of 20 October 2026 the five it moved: to
#: his issue-694 and issue-689 certificates, 154 (T-222), 9 separating and 61 translating
#: squares against T-186's 10 and 42, and 308 (T-221), 5 and 43 against T-174's 0 and 20;
#: to Francisco Couzo's issue-678 certificate (T-223), 204, 39 separating and 76
#: translating squares against T-186's 15 and 46; and to Joost de Winter's certificates
#: (T-196, think-qdcc), 227 and 260, whose new witnesses move the n = 1..324 sums by +6
#: separating and -8 translating squares; and the pass of 21 October 2026 the two it moved:
#: to Evan Daniel's issue-703 certificate, 270 (T-224), 1 strictly separating square, index
#: 82, and 24 translating squares against T-174's 1 and 14, and to Couzo's issue-678
#: certificate (T-223), 260, 17 and 53 against T-196's 1 and 11; and the pass of 22
#: October 2026 the four it moved to Evan Daniel's regularized views (T-225, think-ql4v),
#: whose least margins are 1e-20: separating and translating squares 8 and 25 at 204
#: against T-223's 39 and 76, 2 and 9 at 227 against T-196's 22 and 26, 2 and 25 at 229
#: against T-199's 90 and 134, and 0 and 16 at 260 against T-223's 17 and 53; and the pass
#: of 23 October 2026 the two it moved to Mykhailo Polkovskyi's #719 re-solves (T-229,
#: think-4h23): separating and translating squares 6 and 23 at 105 against T-174's 8 and
#: 41, and 21 and 85 at 204 against T-225's 8 and 25; and the same pass the one it moved to
#: Evan Daniel's issue-728 certificate (T-230, think-icp1), 303, 10 separating and 27
#: translating squares against T-186's 4 and 24; and the same pass the nine it moved to
#: algebraic houses (T-174 and T-193, think-ot5c): separating and translating squares 3
#: and 7 at 70 against T-146's 4 and 7, 7 and 22 at 102 against its 6 and 15, 4 and 20 at
#: 123 against its 4 and 15, 3 and 10 at 153 against T-173's 37 and 105, 5 and 11 at 207
#: against its 9 and 19, 3 and 17 at 258 against T-146's 3 and 16, and 54 and 190 at 259
#: against T-136's 37 and 177, with 295 and 302 unchanged. The pass of 24 October 2026
#: moved 204 to the release's lower 204 file (T-231, think-h01y), the same packing at its
#: solved side: 21 and 85 again, so the totals stand; and 303 again, to Amund Kristiansen's
#: issue-755 certificate (T-239, think-tqb5): 12 separating and 37 translating squares
#: against T-230's 10 and 27. The pass of 25 October 2026 moved 268 and 303 to Francisco
#: Couzo's issue-763 certificates (T-240, think-bk9r): 28 separating and 100 translating
#: squares at 268 against T-174's 10 and 22, and 57 and 92 at 303 against T-239's 12 and
#: 37. The pass of 31 October 2026 (think-3guf) moved 130, 172, 204, 232, 260, 293, 299
#: and 307 to the certificates of that day's reviews (T-256 to T-259): n=1..200 to 429
#: separating and 2,151 translating squares, n=1..324 to 125 records with a separating
#: square, 1,407 such squares and 5,721 translating squares. The pass of 4 November 2026
#: (think-ybep) moved 204 and 299 to Doğa Özden's certificates (T-264, T-263): 33
#: separating and 92 translating squares at 204 against T-257's 40 and 63, and 62 and 148
#: at 299 against T-258's 46 and 153, so n=1..324 has 1,416 separating squares and 5,745
#: translating ones, in the same 125 and 302 records. The pass of 5 November 2026
#: (think-o7ly) moved 260 to Kaelan Yim's certificate (T-265): 97 separating and 105
#: translating squares against T-257's 31 and 103, so n=1..324 has 1,482 separating squares
#: and 5,747 translating ones, in the same 125 and 302 records. The adoption of issue 914
#: (think-lrj4) moved 175, 204, 268, 293, 303 and 304 that day and 260 on 6 November 2026
#: to Evan Daniel's certificates (T-267 to T-273): separating and translating squares 49
#: and 129 at 175 against T-186's 18 and 52, 8 and 55 at 204 against T-264's 33 and 92, 56
#: and 105 at 260 against T-265's 97 and 105, 29 and 90 at 268 against T-242's 32 and 96, 4
#: and 10 at 293 against T-257's 30 and 111, 11 and 69 at 303 against T-240's 57 and 92,
#: and 12 and 80 at 304 against T-242's 75 and 119, so n=1..200 has 460 separating squares
#: and 2,228 translating ones, and n=1..324 1,309 and 5,618, in the same 67 and 182 and 125
#: and 302 records. The adoption of 9 November 2026 (think-463r) moved 232, 268, 299, 303
#: and 307 to Doğa Özden's certificates (T-275 to T-279), whose rational coordinates leave
#: more slack: separating and translating squares 94 and 103 at 232 against T-256's 13 and
#: 73, 117 and 120 at 268 against T-270's 29 and 90, 102 and 121 at 299 against T-263's 62
#: and 148, 186 and 234 at 303 against T-272's 11 and 69, and 43 and 44 at 307 against
#: T-256's 10 and 35, so n=1..324 has 1,726 separating squares and 5,825 translating ones,
#: in the same 125 and 302 records; n=1..200 is unchanged. The same day's later pass
#: (think-he66) moved 172 and 270 to his certificates of issues 935 and 936 (T-282, T-283):
#: separating and translating squares 84 and 86 at 172 against T-257's 25 and 93, and 208
#: and 219 at 270 against T-224's 1 and 24, so n=1..200 has 519 separating squares and
#: 2,221 translating ones, and n=1..324 1,992 and 6,013, in the same 67 and 182 and 125
#: and 302 records. Its last pass (think-1goz) moved 199 to his certificate of issue 938
#: (T-284), T-282's packing with one L step: separating and translating squares 85 and 92
#: against T-127's 17 and 94, so n=1..200 has 587 separating squares and 2,219 translating
#: ones, and n=1..324 2,060 and 6,011, in the same records. The adoption of 11 November
#: (think-xq4o) moved 156, 180, 268 and 269 to his certificates of issues 943, 944, 945 and
#: 947 (T-287 to T-290), new arrangements: separating and translating squares 15 and 16 at
#: 156, 71 and 72 at 180, 217 and 227 at 268 and 191 and 195 at 269, against 39, 7, 120 and
#: 20 translating before, so n=1..200 has 664 separating squares and 2,261 translating
#: ones, and n=1..324 2,421 and 6,335, in the same records. The same day's lane L100
#: (think-f65n) moved 179 to his certificate of issue 954 (T-291), a new arrangement:
#: separating and translating squares 74 and 74 against T-174's 2 and 7, so n=1..200 has
#: 736 separating squares and 2,328 translating ones, and n=1..324 2,493 and 6,402, in the
#: same records. The same day's lane L104 (think-bcfs) moved 132 and 157 to Joost de
#: Winter's certificates of issue 958 (T-292, T-293): separating 2 and 0 squares against
#: T-174's 4 and the grid's 0, translating 18 and 4 against 12 and 13, so n=1..200 has 734
#: separating squares and 2,325 translating ones, and n=1..324 2,491 and 6,399, in the
#: same records. Lane L107 (think-89i7) moved 179 on to Doğa Özden's certificate of issue 959
#: (T-294) on 12 November, a further arrangement of T-291's: separating and translating
#: squares 64 and 64 against 74 and 74, so n=1..200 has 724 and 2,315, and n=1..324 2,481
#: and 6,389. Lane L110 (think-my76) moved 237 to his certificate of issue 960 (T-295) the
#: same day, a new arrangement: separating and translating squares 206 and 206 against
#: T-190's 4 and 21, so n=1..324 has 2,683 separating squares and 6,574 translating ones,
#: in the same records. Lane L120 (think-s418) moved 269 to his certificate of issue 962
#: (T-296) the same day, a new arrangement: separating and translating squares 182 and 217
#: against T-290's 191 and 195, so n=1..324 has 2,674 separating squares and 6,596
#: translating ones, in the same records. Lane L132 (think-n73d) moved 269 on to his
#: certificate of issue 967 (T-297) in the pass of 13 November, a new arrangement:
#: separating and translating squares 110 and 112 against T-296's 182 and 217, so n=1..324
#: has 2,602 separating squares and 6,491 translating ones, in the same records. Lane L154
#: (think-g2ax) moved 297 to Joost de Winter's certificate of issue 977 (T-299) in the pass
#: of 14 November, a new arrangement in T-174's layout: separating and translating squares
#: 18 and 62 against T-174's 12 and 41, so n=1..324 has 2,608 separating squares and 6,512
#: translating ones, in the same records. Lane L160 (think-14i2) moved 228 to Doğa Özden's
#: certificate of issue 983 (T-300) in the same pass, a new arrangement: separating and
#: translating squares 80 and 123 against T-174's 5 and 18, so n=1..324 has 2,683
#: separating squares and 6,617 translating ones, in the same records. Lane L164
#: (think-17ex) moved 228 on to Roberto Ono's certificate of issue 984 (T-301) in the pass
#: of 15 November, a new arrangement: separating and translating squares 76 and 110 against
#: T-300's 80 and 123; and 147 to his certificate of issue 985 (T-302), a new arrangement:
#: 37 and 61 against the catalogue packing's 0 and 10, so 147 joins the records with a
#: square that separates, 126 of them, and n=1..324 has 2,716 separating squares and 6,655
#: translating ones; at n=1..200, 68 records, 761 separating squares and 2,366
#: translating ones, against 67, 724 and 2,315. Lane L170 (think-i8y9) moved 90 from the
#: 10 x 10 grid to jazivxt's certificate of issue 989 (T-303) in the same pass, a new
#: arrangement: separating and translating squares 15 and 31 against the grid's 0 and 10,
#: so 90 joins the records with a square that separates: n=1..100 has 29 such records, 126
#: separating squares and 598 translating ones; n=1..200 69, 776 and 2,387; and n=1..324
#: 127, 2,731 and 6,676. Lane L181 (think-32cl) moved 90 on to Joost de Winter's certificate
#: of issue 997 (T-304) in the pass of 16 November, T-303's packing improved: separating and
#: translating squares 0 and 12 against T-303's 15 and 31, so 90 leaves the records with a
#: square that separates: n=1..100 has 28 such records, 111 separating squares and 579
#: translating ones; n=1..200 68, 761 and 2,368; and n=1..324 126, 2,716 and 6,657.
#: Lane L187 (think-0y9m) moved 127 and 305 from T-174, 204 from T-268, 232 from T-275 and
#: 264 from T-186 to JoeGun's certificates of issue 1001 (T-305 to T-309) in the same pass,
#: new arrangements whose near pairs are opened by about 1e-11 or 1e-12: separating squares
#: 90, 108, 48, 152 and 211 against 5, 8, 94, 7 and 1, and translating squares 92, 111, 76,
#: 223 and 262 against 17, 55, 103, 60 and 19, so n=1..200 has 846 separating squares and
#: 2,443 translating ones, and n=1..324 3,210 and 7,167, in the same records.
#: The pass of 18 November 2026 (think-i38n) moved thirteen counts, 147 to 307, to
#: Mykhailo Polkovskyi's certificates of issue 1009 (T-314 to T-326), each clearing every
#: wall by at least 1e-28 and every pair by at least 2e-28, so n=1..200 has 773 separating
#: squares and 2,471 translating ones, and n=1..324 3,245 and 7,844, in the same records.
#: The pass of 20 November 2026 (think-zqot) moved 127 from T-305 to Joost de Winter's
#: certificate of issue 1020 (T-330), a new arrangement relative to T-305's packing:
#: separating and translating squares 8 and 41 against T-305's 90 and 92, so n=1..200 has
#: 691 separating squares and 2,420 translating ones, and n=1..324 3,163 and 7,793, in the
#: same records. The same pass (think-78aj) moved 268, 270 and 299 to his certificates of
#: issues 1021, 1022 and 1031 (T-331 to T-333), whose least pair gaps are 1e-59 to 1e-74.
#: The full screen then found 2,985 separating squares and 7,449 translating ones.
#: The pass of 21 November 2026 (think-8yyy) moved 172 and 199 to Joost de Winter's
#: re-solves of issues 946 and 939 (T-286, T-285), T-282's arrangement at its exact local
#: optimum: separating and translating squares 16 and 88 against T-282's 84 and 86 at 172,
#: and 17 and 95 against T-284's 85 and 92 at 199, so n=1..200 has 555 separating squares
#: and 2,425 translating ones, and n=1..324 has 2,849 separating squares and 7,454 translating
#: ones. The same pass (think-91fu) moved 228 to Doğa Özden's certificate of issue 1038
#: (T-334), whose public notebook is by jazivxt; its finder and order relative to T-301
#: remain unresolved pending evidence. Separating and translating squares are 59 and 170
#: against T-301's 76 and 110, so n=1..324 has 2,832 separating squares and 7,514 translating
#: ones, in the same records.
#: On 21 November 2026, Samanyu-dev's T-335 replaced T-101 at 109. It has 29 separating
#: and 40 translating squares, against zero and eight on T-101. The screen is stable
#: across its retained tolerances. The change reaches the 200- and 324-case totals.
#: T-336 replaced T-309 at 305 on 21 November. It has 32 separating and 138
#: translating squares, against 211 and 262 on T-309. The change reaches the
#: 324-case totals.
#: In the same pass, T-337 replaced T-193 at 259. Its retained screen records 109
#: separating and 227 translating squares, against 54 and 190 on T-193.
#: T-338 changed 90 from zero separating and 12 translating squares to 1 and 17.
#: T-339 changed 179 from 64 separating and translating squares to 16 and 64.
#: T-340 changed 232 from 48 separating and 76 translating squares to 78 and 170.
#: T-341 changed 127 from 8 separating and 41 translating squares to 7 and 22.
#: T-342 changed 305 from 32 separating and 138 translating squares to 18 and 46.
#: T-343 changed 264 from 152 separating and 223 translating squares to 72 and 91.
#: T-344 changed 202 from 26 separating and 44 translating squares to 14 and 84,
#: and 263 from 12 and 33 to 27 and 143.
#: T-346 changed 264 from 72 separating and 91 translating squares to 37 and 57.
#: T-347..T-354 (issue #1135, 7 December 2026) updated the houses at 209, 229, 234, 240,
#: 261, 271, 273 and 308, moving n=1..324 to 127 separating counts (2647 squares) and 301
#: translating counts (7750 squares).
#: T-355 changed 264 from 37 separating and 57 translating squares to 16 and 88.
#: T-368, T-369, and T-370 (Wave A, 7 December 2026) updated the 16 houses at 105, 130,
#: 156, 180, 182, 204, 210, 228, 260, 270, 272, 295, 297, 299, 304 and 307, moving
#: n=1..200 to 70 separating counts (515 squares) and 182 translating counts (2431 squares)
#: and n=1..324 to 127 separating counts (2506 squares) and 301 translating counts
#: (7852 squares).
#: T-390 (issue #1198, 11 December 2026) updated the houses at 264 and 298, moving
#: n=1..324 to 128 separating counts (2497 squares) and 301 translating counts
#: (7858 squares).
#: T-398..T-401 (Wave 2B, 14 December 2026) updated the houses at 199, 210, 261 and 303,
#: moving n=1..200 to 70 separating counts (511 squares) and 182 translating counts
#: (2429 squares) and n=1..324 to 128 separating counts (2368 squares) and 301 translating
#: counts (7841 squares).
#: T-404..T-409 (Wave 3, issue #1243, 15 December 2026) updated the houses at 155, 206,
#: 271, 292, 306 and 308, moving n=1..200 to 70 separating counts (509 squares) and 182
#: translating counts (2427 squares) and n=1..324 to 129 separating counts (2142 squares)
#: and 302 translating counts (7846 squares).
#: T-430..T-435 (Wave 2A, issues #1277 and #1326, 19 December 2026) updated the houses at
#: 127, 211, 232, 271, 306 and 308, moving n=1..200 to 70 separating counts (514 squares)
#: and 182 translating counts (2452 squares) and n=1..324 to 129 separating counts (2074
#: squares) and 302 translating counts (7673 squares).
#: T-460 (Wave 5A, issue #1372, 23 December 2026) updated the house at 110, moving
#: n=1..200 to 70 separating counts (515 squares) and 182 translating counts (2461 squares)
#: and n=1..324 to 129 separating counts (2075 squares) and 302 translating counts (7682
#: squares).
#: T-532 (issue #1467, 27 December 2026, think-307l) moved 72 from the 9 x 9 grid to Ender
#: Bailey's packing, a new house below the grid: separating and translating squares 2 and 7
#: against the grid's 0 and 9, so 72 joins the records with a square that separates:
#: n=1..100 has 30 such records, 114 separating squares and 582 translating ones; n=1..200
#: 71, 517 and 2459; and n=1..324 130, 2077 and 7680.
#: T-574 (#1449 at n = 295) and T-575 (#1443 at n = 304, 28 December 2026, Wave 6 PR 4)
#: replaced T-370 and T-369, moving n=1..324 to 130 separating counts (1896 squares) and
#: 302 translating counts (7399 squares).
#: T-533 (think-vaoh, 28 December 2026) replaced T-532 at 72 with the project's
#: regularization of it: separating and translating squares 1 and 4 against T-532's 2
#: and 7, so n=1..100 has 113 separating squares and 579 translating ones, n=1..200 516
#: and 2456, and n=1..324 1895 and 7396, with the counts of records unchanged.
SCREEN_FINDINGS: dict[str, tuple[int, int, int, int]] = {
    "n=1..100": (30, 113, 86, 579),
    "n=1..200": (71, 516, 182, 2456),
    "n=1..324": (130, 1895, 302, 7396),
}
# T-409 (15 December 2026, #1243) replaced T-354 at 308 and has 65 movable squares, and
# T-423 (15 December 2026, #1260) proved Ellsworth's n = 28 packing locally rigid, so no
# count remains undetermined by a translation-screen miss.
UNDETERMINED_BY_MISS = ()
#: The cases the two sampled sweeps re-derive on every pull request, computed here from
#: the same constant the tools compute it from rather than re-typed. `sqpack.cli.validate`
#: may not import `devtools`, so this is the shared definition both sides reach: a stride
#: written down in one tool and asserted in the gate would be two numbers that agree by
#: habit. The two strides and `sampled_numbers` live in `sqpack.known_best` for that
#: reason, and the counts below reach the output lines the two steps match on.
CORPUS_SAMPLE_STRIDES = sample_strides_for_corpus(KNOWN_BEST_CORPUS)
SAMPLED_ATLAS_CASES = sampled_numbers(KNOWN_BEST_CORPUS, CORPUS_SAMPLE_STRIDES.atlas)
SAMPLED_SCREEN_RECORDS = sampled_numbers(KNOWN_BEST_CORPUS, CORPUS_SAMPLE_STRIDES.screen)

PROJECT_ROOT = configured_project_root()
REPOSITORY_ROOT = PROJECT_ROOT.parent
WORKBENCH_ROOT = REPOSITORY_ROOT / "packages/workbench"
ENGINE = PROJECT_ROOT / "sqsearch/target/release/sqsearch"
EXACT_GEOMETRY_CRATE = PROJECT_ROOT / "sqverify_exact"
MEASURE_VERIFIER_CRATE = PROJECT_ROOT / "sqverify_fast"
N17_KERNEL_CRATE = PROJECT_ROOT / "n17_kernel_verify"
RESULTS = Path("campaign/series/series-000-smoke-and-calibration/results")
ACTIVITY_MARKER = PROJECT_ROOT / ".gate-running"
DEFAULT_CPU_COUNT = 4
INNER_JOB_DIVISOR = 3
NEGATIVE_CONTROL_WORKERS = 2
TOP_TIMING_COUNT = 8
SUPPORTED_PYTHON = (3, 14)
BASIN_EVENT_CONTRACT_PREFIX = "packing.squares:BasinEvent/"
PROCESS_TERMINATION_GRACE_SECONDS = 1.0
DEFAULT_TIMEOUT_SECONDS = 900.0
PROGRESS_INTERVAL_SECONDS = 30.0
PROGRESS_NAMES_SHOWN = 8
PROGRESS_TEXT_LIMIT = 240
#: The tiers this command can select as a whole, and therefore the tiers that must
#: carry a declared ceiling in `devtools/gate-budgets.yaml`. `devtools.check_gate_budgets`
#: compares the two sets in both directions, so a tier added here without a ceiling fails
#: the records tier rather than silently running uncapped.
#: The tier-selecting flags, narrowest first: `--records --fast` is the records tier.
#: `test_every_boolean_flag_is_classified` refuses a new `store_true` flag that appears in
#: neither this tuple nor its allow-list, so a tier cannot be added without deciding
#: whether it needs a ceiling.
TIER_FLAGS = (
    "pre_push",
    "push",
    "records",
    "edit",
    "frontend",
    "suite_a",
    "suite_b",
    "suite_c",
    "suite_d",
    "checks",
    "sweeps",
    "geometry",
    "typecheck",
    "measure_verifier",
    "fast",
)
TIER_IDS = (*TIER_FLAGS, "full")
#: The quick-lane partition. Keep the public tier names stable; this count is the
#: shared contract with `devtools.suite_files`. The four-way wall is pending CI measurement.
SUITE_SHARDS = 4
#: Whole-file shards for the deferred exhaustive lane. The alternate cost record is
#: derived from the retained 58-test hosted JUnit receipt on run 35579234418.
EXHAUSTIVE_SHARDS = 3
EXHAUSTIVE_FILE_COSTS = "devtools/exhaustive-file-costs.json"
#: Whole-file shards for the deferred slow behavioural lane. The alternate cost record is
#: derived from the hosted run 51602671663 progress receipts and local calibration for
#: files that had not completed before the 1800s subprocess cap.
SLOW_SHARDS = 2
SLOW_FILE_COSTS = "devtools/slow-file-costs.json"
#: Homebrew's two default prefixes. CairoSVG loads `libcairo` through ctypes, which
#: does not find either directory on a stock macOS loader path even when brew has
#: installed the library. `packing-validate` supplies the first prefix that actually
#: contains Cairo to its children; direct tool invocations remain the caller's concern.
MACOS_CAIRO_LIBRARY_DIRECTORIES = (Path("/opt/homebrew/lib"), Path("/usr/local/lib"))
#: The subprocess cap reserved for non-exhaustive selections that can approach the whole
#: suite: the slow behavioural lane and `--push` when its selector expands to everything
#: (D-432). The pull-request quick shards have their own measured tier ceilings and do not
#: use this whole-suite fallback as a cost claim.
#:
#: This is the *per-subprocess* cap, and on its own it is not a cost guard: on 2026-08-30
#: the tier it caps cost 499s, and by 2026-09-05 it cost 1369.60s, entirely inside this
#: number. What the tier is allowed to cost is declared in `devtools/gate-budgets.yaml`
#: and enforced by `sqpack.gate_budgets` against each run's own wall.
FAST_SUITE_BUDGET_SECONDS = 1800.0
#: The three behavioural lanes, as pytest marker expressions.
#:
#: They partition the suite: whatever markers a test carries, it satisfies exactly one of
#: the three, so no test can land in two lanes and none can land in none.
#: `test_the_behavioral_lanes_partition_every_test` checks that rather than trusting it.
#:
#: The split is `BC-214`. Before it, one lane ran every non-exhaustive test on every pull
#: request: 1369.60s on CI's two-core runner on 2026-09-05 (run 33982455466), 96.7 per
#: cent of the whole pull-request surface. The eight failures that run caught were all
#: sub-0.15-second tests -- 0.46s of call time between them -- so the wall was not where
#: the detection was, and deferring the whole lane would have thrown away nearly all of
#: the value for nearly none of the cost.
QUICK_TESTS = "not exhaustive_exact and not slow"
#: Browser-floor liveness follows the Node toolchain to the frontend job rather than
#: making every behavioural shard install Node.
BROWSER_FLOOR_LIVENESS_TESTS = "tests/test_browser_floor_contract.py"
#: The site's table-layout tests pin pixel widths measured in Chromium, and they measure
#: the same on Linux as on macOS only when the headless shell is told not to hint: its
#: default is `HINTING_FULL` (`headless/public/headless_browser.h`), which on Linux
#: rounds every glyph's advance to a whole pixel, and run 36943941580 read a 24ch measure
#: at 232 px against the 224.8 px the same page measures on macOS (D-513). They follow
#: Chromium to the frontend job, the one pull-request runner that installs it, and the
#: quick lane ignores them: in a shard, with no browser, they could only skip, which is
#: what they did on every pull request until that run.
#: Forwarder navigation follows the same Chromium owner and required-capability rule.
SITE_FORWARDER_TEST = "tests/test_site_forwarders.py"
SITE_LAYOUT_TESTS = (
    "tests/test_site_navigation.py",
    "tests/test_site_tutorial_design.py",
    "tests/test_site_popover_controls.py",
    "tests/test_site_headroom.py",
    "tests/test_site_homepage.py",
    "tests/test_site_result_popover.py",
    "tests/test_site_case_records.py",
    "tests/test_site_contributor_popovers.py",
    "tests/test_site_rating_tooltips.py",
    "tests/test_site_math_faces.py",
    "tests/test_site_column_measurement.py",
    "tests/test_site_result_filters.py",
    "tests/test_site_result_columns.py",
    "tests/test_site_frontier_table.py",
    "tests/test_site_rendering.py",
    "tests/test_site_math_preferences.py",
    "tests/test_site_atlas_views.py",
    SITE_FORWARDER_TEST,
)
#: The serial forwarders run with Playwright's raw wire log and API log on, so that an
#: unanswered lifecycle RPC survives a deadline kill. A passing run prints about 2.6 MB
#: and 103,000 lines of it: on PR #685 that took the frontend job log from 397 KB to
#: 6.0 MB. The artifact log keeps every byte; the step reports at most this many trailing
#: bytes of it (characters, when output is piped), which hold pytest's summary and the last
#: RPCs before any hang.
SITE_FORWARDER_OUTPUT_TAIL = 64 * 1024
#: The four HTTP load/no-JS cases measure browser timing without competing browser
#: workers from the functional layout command. Their assertions and budgets stay shared
#: with the production checker; this changes allocation, not the measured contract.
SITE_LOAD_BUDGET_TEST = (
    "tests/test_site_rendering.py::"
    "test_native_frontier_passes_the_unchanged_http_load_and_nojs_budgets"
)
#: Set for the step that owns them, and read by `tests.site_browser`: a Chromium that does
#: not launch fails the test rather than skipping it.
REQUIRE_CHROMIUM = "SQPACK_REQUIRE_CHROMIUM"
#: Names a directory the step's five test processes share their page renders in, read
#: by `tests.site_renders` (`SHARED_RENDERS` there is the same name). Each process had
#: rendered the homepage and the raw case records for itself, about 80s of CPU a
#: process before a browser opened (think-w5cx).
SITE_RENDERS = "SQPACK_SITE_RENDERS"
#: The file in that directory with one line per render asked for, as the tests write it.
SITE_RENDER_JOURNAL = "journal.jsonl"
#: Names this run of the step, and the file in the directory the step writes the same
#: text into. `tests.site_renders` refuses a directory whose marker is not the one it was
#: given, so renders kept from another run are never read against this tree.
SITE_RENDERS_RUN = "SQPACK_SITE_RENDERS_RUN"
SITE_RENDER_MARKER = "run"
#: What a site table is laid out from: the renderers, templates and probes, the record
#: the overview reads, the tests, and KPress, whose faces the tables are set in.
_SITE_INPUTS = (
    "packing/devtools/*",
    "packing/tests/test_site_*.py",
    "packing/tests/site_*.py",
    # The site tests import the frontier page's test module for its fixtures, and the
    # site builder they drive is the workbench package's.
    "packing/tests/test_frontier_page.py",
    "packages/workbench/tools/*",
    "packing/tests/probes/*",
    "packing/frontier/*",
    "packing/contributors/*",
    "packing/atlas/*",
    "packing/witnesses/*",
    "packing/campaign/*",
    "packing/resources/*",
    "packing/defects.yaml",
    "packing/pyproject.toml",
    "packing/uv.lock",
    "vendor/kpress/*",
    "LICENSE",
    "*.md",
)
SLOW_TESTS = "slow and not exhaustive_exact"
EXHAUSTIVE_TESTS = "exhaustive_exact"
BEHAVIORAL_TEST_ROOTS = ("tests", "../packages/workbench/tests")
#: The quick surface's classification threshold, in seconds of pytest `call` time.
#:
#: This is the boundary between `QUICK_TESTS` and `SLOW_TESTS`, and it is a rule rather
#: than a list on purpose: `fast behavioral tests` passes it to pytest as
#: `--durations-min` and names every test at or above it. Local and explicitly
#: strict runs fail; hosted advisory runs retain the separate 45s hard backstop. A
#: hand-kept list of slow tests would rot exactly the way the 499s figure in this
#: module's own docstring rotted -- silently, because nothing read it.
#:
#: Two numbers, deliberately, and the gap between them is runner variance. Tests are
#: *marked* at 2s, which is what keeps the lane inside its budget; the gate *fails* at
#: this ceiling, which leaves the slowest retained test about a factor of two of headroom
#: so an ordinarily loaded runner cannot turn a passing test into a red pull request. A
#: single number would have to be one or the other, and a ceiling that is also the
#: marking threshold is a ceiling that flaps.
#:
#: The `call` phase, not setup or teardown, because a module-scoped fixture bills its
#: whole cost to whichever test happens to trigger it first: `test_every_control_rejects`
#: in `test_n5_local_rigidity.py` reports 13.1s of setup that belongs to the `determination`
#: fixture three other tests in that file also use, and marking that one test would move
#: the cost rather than remove it. A setup phase over the ceiling means the module moves,
#: which is a judgement, not an automatic one.
#:
#: **12s, not the 5s this stood at, and the paragraph above is why it had to move.** That
#: paragraph claims the gap between the 2s marking threshold and the ceiling leaves "about
#: a factor of two of headroom so an ordinarily loaded runner cannot turn a passing test
#: into a red pull request". The claim was right in form and wrong in magnitude: a factor
#: of 2.5 is not enough for this runner.
#:
#: What was measured, over four consecutive CI runs of the same surface. The number of
#: tests reported at or above 5s was 19, then 5, then 1, then 3 -- **a different set each
#: time**, and every one of them a test measuring 1.5s to 3s locally.
#: `test_static_fallback_and_epistemic_labels_are_structural` is 1.55s here and reported
#: 5.68s there, a factor of 3.7, and it is unchanged by its neighbours so it is not a
#: shared build. The tier's own wall moved 191.81s to 290.00s across those runs with no
#: change to what it runs, so roughly half the spread is the runner rather than the load
#: this gate places on it.
#:
#: A guard that fires on a different victim every run is noise, and the repair it invites
#: is worse than the noise: marking whichever test lost, which builds exactly the curated
#: list of slow tests that `SLOW_TESTS` exists to avoid, and does it with tests that are
#: not slow. Three of the four runs above would have had a 1.5s test deferred to the deep
#: surface for having noisy neighbours.
#:
#: So the headroom is six times the marking threshold rather than two and a half. A test
#: genuinely worth deferring does 5s of work and would report near 18s under the inflation
#: measured here, so it is still caught; a 2s test has to lose the lottery six times over
#: before it is. What this does *not* weaken is the aggregate: the lane's total cost is
#: bounded by the tier's own band in `devtools/gate-budgets.yaml`, which is measured, and
#: that is the check that actually stops the lane creeping.
#:
#: CPU observations are diagnostic only: a child started during setup is charged when
#: a later call reaps it, and background threads share the same process counters.
#: Six seconds retains the previous report filter without attributing that work to a test.
QUICK_TEST_CPU_REPORT_SECONDS = 6.0
#: The quick-call classification ceiling; local/strict runs enforce it. Hosted runs
#: report it under the declared policy and retain the separate 45s backstop.
QUICK_TEST_WALL_BACKSTOP_SECONDS = 12.0
#: Local slow-test warning threshold (seconds of pytest `call` time) surfaced in local
#: non-artifact pytest runs and `--push` so creeping unit tests are noticed before CI.
LOCAL_SLOW_TEST_WARNING_SECONDS = 5.0
#: The other direction, and it exists because `OR-13` is a floor on coverage rather than a
#: budget on time: a test leaves the pull-request surface by its own measured cost and
#: nothing else, so a `slow` marker on a test that is no longer slow is coverage the
#: pull-request surface has lost for no reason anybody measured. `slow behavioral tests`
#: fails when a test it ran reports a `call` phase below this, naming it, and the fix is to
#: delete the marker.
#:
#: Compared per test *function*, taking its slowest parametrization, because that is the
#: granularity a marker has: a decorator on a `def` defers every case of a parametrized
#: test at once, so one cheap case says nothing about whether the marker is still earned.
#: The ceiling above is compared per node, because there the question is the opposite one
#: -- what the pull-request surface actually pays for a single test it ran.
#:
#: The floor also measures wall time, so a test that is slow because it waits does
#: not lose its marker merely because it consumed little CPU.
#:
#: The two numbers leave a band where the gate says nothing in either direction, and the
#: band is the point. Marking is done at 2s, between them, so a test near the boundary can
#: move either way under ordinary runner variance without turning a passing suite red. A
#: single number would make every borderline test a coin toss on every run; the measured
#: distribution has 46 tests between 1s and 2s, which is exactly the population a tight
#: cutoff would flap on.
#:
#: What stops the quick lane creeping upward *in aggregate*, since a test at 4s passes the
#: ceiling, is not this pair but `devtools/gate-budgets.yaml`: the `fast` tier declares a
#: ceiling there that the gate reads and enforces against its own wall. One test getting
#: big is caught here; the tier getting big is caught there; neither is prose. The figure
#: is deliberately not repeated here -- a second copy is the thing that rots.
SLOW_TEST_FLOOR_SECONDS = 1.0
#: The budget of the exhaustive exact tier: every complete finite certificate decision
#: the fast tier defers. Measured on 2026-09-05 at 39 tests: 892s on CI's two-core
#: runner (run 33932095609, eight seconds under the 900s cap it had been inheriting) and
#: 930s on four cores locally, the interval route's five full-net decisions about 370s
#: of it. A 21,600s figure was proposed on a 4,866s exact decision the integer sweep has
#: since made a 30s one.
#:
#: Re-measured on 2026-09-05 at 53 tests, after the tier killed itself on three
#: consecutive merges to main: 2036s on four cores, against 930s at 39 tests when the
#: 1800s figure was written. The budget is a hard kill, not a report -- `_execute_step`
#: hands it to the subprocess as a deadline -- so the 1801.02s the gate printed is
#: 1800s plus `PROCESS_TERMINATION_GRACE_SECONDS`, arithmetic rather than a reading, and
#: the step's output died in an unflushed pipe. The fourteen tests added since cost 837s
#: of the total: `test_verify_claim.py`'s eleven nodes 432s, the D-449 witness walk 321s,
#: `test_minimal_verify` 56s and `test_n11_thirdparty_verify` 28s. Doubling no longer
#: applies to a tier this size -- it would put the budget over an hour -- so this is
#: 1.77x the measurement, the same margin the fast tier carries.
#:
#: One reason recorded against a budget above 1800s does not survive checking. Both the
#: fast tier's note below and D-432 say such a figure "sits above the 1800s CI allows the
#: job". No such limit exists or ever has: `timeout-minutes` appears nowhere in
#: `.github/`, and `git log -S` over that path finds no commit that ever added it. The
#: `validate` job inherits GitHub's 360-minute default. Recorded as D-456.
#:
#: What this does not fix is the trend. The tier has gone 21 to 25 to 39 to 53 nodes in
#: about a week, and over 1500s of the 2036s is single-process work that no core count
#: reduces, so a larger runner does not help. At the recent rate this buys about two
#: weeks. The tier already runs only after merge, so the move that scales is to give it
#: its own job rather than a larger share of this one (think-tr2z).
EXHAUSTIVE_SUITE_BUDGET_SECONDS = 3600.0
#: The whole single-square translation escape screen, which has had its own post-merge
#: runner since `D-484`. Sized as a hang detector rather than as a cost guard, and a
#: budget is a property of the step rather than of a job: `_execute_step_result` raises
#: the subprocess cap to this number wherever the step runs, in any run whose timeout was
#: not typed by a person. On the solo `screen` jobs, where `--only` reports no tier and no
#: `gate-budgets.yaml` ceiling applies, that makes it the only bound. In the full gate --
#: `packing-validate` with no tier flag, the 69-step run `AGENTS.md` asks for at merge
#: checkpoints -- the same number loosens this one step's hang detector from 900s to
#: 1800s beside the 68 other steps, under only the `full` tier's 3600s wall ceiling,
#: which is a check on the finished run rather than a kill and, off that tier's reference
#: shape, is reported rather than failed. A hung screen takes 1800s to die there, not
#: 900s; the loosening is not confined to the solo job.
#:
#: Why not leave it at the shared 900s, given the split job doubles the screen's workers.
#: Because at four workers on hosted runners the step does not sit under 900s, and three
#: readings of the split job say so: 944s on run 34188003140, 861s on run 34189176373 and
#: 949s on run 34190285360 -- a spread of 1.10x, geometric mean **917.09s**.
#:
#: That mean is 1.019x the old 900s cap, and two of the three readings are above it. The
#: step does not merely exceed the cap it was running under on a bad draw; its central
#: estimate is above it, which is the sharpest available statement of why the cap had to
#: move: at 900 the verdict is settled by which runner the job draws rather than by the
#: code. Splitting the job and leaving the cap alone would have bought a differently
#: shaped coin flip, not a fix.
#:
#: 1800 is 1.963x that mean, and nothing checks the ratio. `max_headroom` in
#: `devtools/gate-budgets.yaml` is a rule over tier ceilings, `budget_seconds` is read by
#: nothing in `sqpack.gate_budgets` or under `devtools`, and no check compares a step
#: budget to any multiple of its cost. The figure is an unenforced analogy to that rule,
#: recorded so the next reader knows the budget is about twice the reading rather than
#: ten times it, and not a margin anything measures.
#:
#: The estimate all this replaces was 613-846s, and it was built from two factors rather
#: than one. The screen's 858.62s at two workers on run 34176106076, divided by the slow
#: lane's then-measured 1.42x, was the low end for four workers on that same fast runner:
#: the division gives 604.66s, and the comment at the time wrote 613s, which was a
#: further error. The 1.38x by which the slower runner of that night ran the same gate
#: then gave the high end, 613 x 1.38 = 845.9. Both ends are optimistic against every
#: hosted reading since, and the 1.42x has since been qualified as well
#: (`_xdist_distribution`).
#:
#: What the three readings do not say is anything about scaling. They are all at four
#: workers, and the one reading at two -- 858.62s -- came from a different, faster
#: runner, so this step has no same-runner comparison across worker counts in either
#: direction. The slow lane has one, 1020.77s serial against 718.52s at four workers on
#: one box, and its shortfall against 4x is the question `think-ph9v` owns; whether the
#: screen shares it is not measured.
SCREEN_BUDGET_SECONDS = 1800.0


class _ProcessRegistry:
    """Process groups owned by one validation run."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._pids: set[int] = set()
        self._stopping = False

    def register(self, pid: int) -> None:
        with self._lock:
            if self._stopping:
                with suppress(ProcessLookupError):
                    os.killpg(pid, signal.SIGKILL)
                raise StepCancelledError("validation is stopping; rejected new subprocess")
            self._pids.add(pid)

    def discard(self, pid: int) -> None:
        with self._lock:
            self._pids.discard(pid)

    @property
    def stopping(self) -> bool:
        with self._lock:
            return self._stopping

    def stop(self) -> None:
        with self._lock:
            self._stopping = True
            pids = tuple(self._pids)
        if not pids:
            return
        for pid in pids:
            with suppress(ProcessLookupError):
                os.killpg(pid, signal.SIGTERM)
        time.sleep(PROCESS_TERMINATION_GRACE_SECONDS)
        for pid in pids:
            with suppress(ProcessLookupError):
                os.killpg(pid, signal.SIGKILL)


type CommitState = Literal["reachable", "orphaned", "missing"]


class UsageError(ValueError):
    """The requested validation surface is internally inconsistent."""


class StepFailureError(RuntimeError):
    """A check ran and did not establish its contract."""


class StepTimeoutError(StepFailureError):
    """A validation subprocess exceeded its assigned timeout."""


class StepCancelledError(StepFailureError):
    """The owning validation run stopped this subprocess."""


class StepSkippedError(RuntimeError):
    """A check could not run because an optional local tool is unavailable."""

    def __init__(self, reason: str, *, output: str = "") -> None:
        super().__init__(reason)
        self.output = output


class ParserExitError(Exception):
    """An argparse exit represented as a return value for programmatic callers."""

    def __init__(self, status: int, message: str | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


class ArgumentParser(argparse.ArgumentParser):
    """Argument parser that never terminates an embedding Python process."""

    @override
    def exit(self, status: int = 0, message: str | None = None) -> Never:
        raise ParserExitError(status, message)

    @override
    def error(self, message: str) -> Never:
        raise UsageError(message)


@dataclass(frozen=True)
class Context:
    """Resolved settings shared by every validation step."""

    deep: bool
    strict: bool
    jobs: int
    inner_jobs: int
    environment: dict[str, str]
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS
    enforce_budget: bool = False
    """An explicit cost-enforcement request also applies to individual quick calls."""
    timeout_is_explicit: bool = False
    """True when an operator named the cap through `--timeout-seconds` or the
    environment variable, rather than taking the default.

    A step's `budget_seconds` may raise the default cap, because the default is a
    project-wide guess and the whole-suite steps are known to exceed it. It may not
    raise a number a person typed: someone tightening the cap is deliberately bounding
    this run, and a step quietly opting out of that is the bug, not the feature."""

    step_name: str = ""
    exclusive_step_name: str = ""
    """An implicitly sized push-test step that runs after the edit pool drains."""
    pool_workers: int | None = None
    """Process-pool cap for the reserved push test phase; absent for explicit allocations."""
    exhaustive_shard: str = ""
    """One validated K/N whole-file shard of the exhaustive exact lane, or empty."""
    slow_shard: str = ""
    """One validated K/N whole-file shard of the slow behavioural lane, or empty."""
    artifact_run_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    processes: _ProcessRegistry = field(
        default_factory=_ProcessRegistry, compare=False, repr=False
    )


StepAction = Callable[[Context], str]


@dataclass(frozen=True)
class Step:
    """One independently runnable, read-only validation contract."""

    name: str
    action: StepAction
    fast: bool = False
    needs_engine: bool = False
    records: bool = False
    """Checks the record rather than the mathematics: registries, generated views, and
    declared contracts. Every CI failure on the 2026-08-29 branch was one of these and
    none was a test, so they are selectable without paying for the test step (D-369)."""

    broad: bool = False
    """Excluded from `--edit` because its cost is breadth rather than what it uniquely
    catches.

    What each tier costs is recorded in `devtools/gate-budgets.yaml` and read by the
    gate, not written here. This paragraph used to carry the number -- "measured on
    2026-08-30, `--fast` is 499s and `fast behavioral tests` is 499s of it" -- and six
    days later the tier cost 1369.60s with nothing objecting, because a number a machine
    does not read is a number that drifts. A tier priced at the cost of its widest step
    is a tier people skip, which is the mechanism `D-369` records -- seven CI failures,
    every one a record check, none a behavioural test.

    **The default is the safe direction on purpose.** A new step is in the edit tier
    unless it says otherwise, so forgetting this flag makes the tier slower rather than
    blinder. Marking a step `broad` is the change that needs an argument, and
    `test_the_edit_tier_cannot_under_run` is where it has to be made.

    Broad steps remain in their declared fast or full tier when excluded from `--edit`.
    Pull-request CI runs the fast surface; full checkpoints also run deferred checks."""

    frontend: bool = False
    """Runs browser-source and built-page contracts on the frontend CI runner.

    This is a scheduling boundary within ``--fast``. It moves the browser floor out of
    the saturated ``--checks`` queue and gives the full-page accessibility contract the
    pinned Node and Playwright runtimes it needs. It does not change ``--edit``: cheap
    frontend floors still run there, while the full-corpus browser check is broad.
    """

    sweep: bool = False
    """This step re-derives a retained atlas from its witnesses, and it is expensive
    enough that the pull request runs it on its own runner rather than beside the rest.

    `fast` says *whether* a pull request runs a step; this field, `frontend`,
    `suite_a`, `suite_b`, `suite_c`, `suite_d`, `geometry`, `typecheck`, and
    `measure_verifier` say *which pull-request job* runs it. Every sweep is also `fast`,
    the ten selections complement `--fast`, and
    `test_the_pull_request_jobs_partition_the_surface` reads the workflow and checks all ten
    against what CI actually invokes -- so a step cannot land in no job,
    and no step is paid for twice.

    The boundary is a measurement, not a topic. Four steps carry it, and on CI's
    four-cpu runner (run 34010470187) they cost 313.95s of step time: the
    translation-escape screen at 110.66s, the known-best chunk census at 90.38s, the
    known-best atlas at 75.88s, and the prospective seed at 37.03s. They are also one
    kind of work -- each rebuilds the retained atlas from the witnesses under it and
    compares it byte for byte -- which is why the split is stable: a step joins this set
    by being measured into it, and
    `test_the_pull_request_runs_its_sweeps_and_its_suite_apart` is where the number has
    to be typed.

    Two of those four names changed on 2026-09-07 without the rule changing. The corpus
    widened to `n=1..324` and the two re-derivations that grew with it -- 766.26s for the
    screen and 691.19s for the atlas rebuild, measured at this job's own shape -- moved to
    the deferred surface, leaving `known-best atlas records and sample` and `translation
    escape screen records and sample` here in their place. Each is a whole record check
    plus a fixed sampled slice of the geometry, and the two strides were set against this
    job's floor -- `known-best chunk census`, which `D4` pins so it cannot grow. Measured
    whole afterwards on the same box: 58.48s of tier wall, 28 per cent of the ceiling,
    over 58.48s for the atlas sample, 44.65s for the screen sample, 42.11s for the census
    and 0.15s for the retired prospective seed.

    Why its own runner rather than a wider one, and this is the whole arithmetic. Four
    units on four cpus saturates the outer pool, so this job's wall is its longest unit's
    wall and nothing else: 110.66s, against 313.95s if the four had to queue behind the
    rest of the tier. That 110.66s was also the floor under the whole pull-request
    surface, and the lever on it was that step's own cost rather than another job.

    `--inner-jobs 2` sets `PACK_JOBS` for the translation-escape screen and, since
    2026-09-07, for the known-best atlas builder as well: it was given the same pool the
    screen already had, and on an idle ten-cpu box its whole check went 691.19s serial to
    184.34s at four workers, over 688.74s of cpu against the 691.19s the serial run spent.
    The chunk census and prospective seed expose explicit worker counts but default to
    serial; the gate does not pass those counts.
    Historical pool experiments do not establish the cause of the observed tier
    timings; D-472 tracks the remaining performance attribution work."""

    suite_a: bool = False
    """Assigns this step to shard A of the pull request's behavioural lane."""

    suite_b: bool = False
    """Assigns this step to shard B of the pull request's behavioural lane.

    ``devtools.suite_files`` assigns each test file to one shard from recorded costs and
    filters before collection. The four selections are complete and disjoint, and each
    runs alone so xdist can use every cpu while module-scoped fixtures remain reusable.

    Four step instances carry these fields, one per file shard.
    Their separate runners follow from arithmetic rather than kind. `_pytest_workers`
    sizes the lane to `cpus - jobs + 1`, because a lane that asks for every cpu beside
    two other steps oversubscribes the runner and fails ordinary tests against the
    per-test ceiling for having noisy neighbours (`BC-218`). Beside 57 other steps at
    `--jobs 3` that formula gave two workers and the lane cost 142.43s of CI's 221.70s
    `checks` job (run 34010470187) -- the longest single unit anywhere on the surface,
    and a wall no outer parallelism can go below. Alone at `--jobs 1` the same formula
    gives four workers with nothing beside them, which is the one configuration where
    the lane can have the whole runner and the ceiling still measures tests rather than
    contention.

    So this flag buys two things at once that the `sweep` split could not: the lane stops
    setting the `checks` job's wall, and it gets twice the workers while it runs. What it
    does not buy is coverage -- the step runs on every pull request either way, which is
    the distinction `test_the_pull_request_surface_defers_only_what_was_measured` keeps.

    Like `sweep` all four fields default to False, so forgetting one makes the `checks` job
    slower rather than leaving a step unrun. Their membership is pinned by the workflow
    partition contracts."""

    suite_c: bool = False
    """Assigns this step to shard C of the pull request's behavioural lane."""

    suite_d: bool = False
    """Assigns this step to shard D of the pull request's behavioural lane."""

    typecheck: bool = False
    """Assigns the type floor to its own pull-request runner.

    BasedPyright is one process that outer ``--jobs`` cannot divide.  This remains part
    of ``--edit`` locally; the flag changes only which required pull-request job owns it.
    """

    measure_verifier: bool = False
    """Assigns the clean-room measure verifier's gate to its own pull-request runner.

    It compiles and tests a Rust crate under fat LTO and then drives the binary through
    the oracle and the mutation controls, and its sources move on most pushes. In
    `checks` it read 84.4s of a 168.3s tier on run 37098372802 and 45.3s of a 137.93s
    tier against 140s on run 37131940076, where every step ran about 1.9x slow. On a
    runner of its own its compile and its controls stop contending with the perimeter
    and exact verification, and its cost is a tier with its own ceiling.
    """

    geometry: bool = False
    """This step runs in the pull request's second half of `checks`, on a fourth runner.

    `sweep` and the suite shards were split out on a kind and on a floor. This one is
    split out on a queue, and saying so plainly is the honest description: what was left
    in `checks` after the behavioural lane moved out was 57 steps of pure outer-parallel
    work with no single unit large enough to floor it, and a queue that size is shortened
    by cpus and by nothing else.

    The measurement that forced it, CI run 34016999060 at `--checks --jobs 4
    --inner-jobs 1` on a four-cpu runner: 198.22s of tier wall against a 180s target for
    the whole surface, over roughly 790 worker-seconds of step time. That is the reading
    that also retired `--jobs 4` here. Against the same steps at `--jobs 3` on the run
    before it, every one of them inflated -- the perimeter 60.62s to 84.41s, the type
    floor 40.37s to 72.31s, the SVG renderer 41.30s to 65.36s -- because four outer slots
    on four cpus leaves nothing for the OS, for the pool-backed steps, or for
    `build_n5_identity_pair`, which asks `ProcessPoolExecutor` for the whole machine.
    Four workers over an inflated 790s is not faster than three over 470s; it is the same
    work bought at a worse price. So the split is two jobs at `--jobs 3`, and the second
    core of headroom is the point rather than a rounding error.

    Two rules bound which steps may carry this flag, and the balance is chosen inside
    them rather than over the whole tier:

    * **only a `broad` step**, so `--edit` stays wholly inside `--checks` and a
      contributor's edit loop never spans two selections. `test_the_edit_tier_cannot_
      under_run` is where that is enforced;
    * **no `needs_engine` step and nothing that runs cargo**, so exactly one of the two
      jobs pays the serial `cargo build --release` that `_build_engine` puts in front of
      every step -- about 25s on a cold runner -- and this job needs no Rust toolchain at
      all. That is why the perimeter, the selftest, the differential and the Rust lint
      floor all stay in `checks` even though the perimeter is the largest step there.

    Within those, the boundary is arithmetic: the nine steps below are 275.48s of a local
    545.08s reading (2026-09-06, four cpus, `--checks --jobs 4 --inner-jobs 1`), which
    leaves 269.60s in `checks`. Two halves inside two per cent of each other, and the two
    walls that follow at the reference shape on the same box are 93.27s here and 86.20s
    there. `test_the_pull_request_runs_its_sweeps_and_its_suite_apart` is where a name
    added here has to be typed next to a number.

    Like `sweep` and the suite-shard fields it defaults to False, so the failure mode of
    forgetting it is a slower `checks` job rather than a step nobody runs."""

    touches: tuple[str, ...] = ()
    """Repo-relative path globs whose change can affect this step's verdict.

    Empty means *unattributed*, and an unattributed step is selected by every change. The
    default is therefore the safe direction, exactly as `broad` is: forgetting to attribute
    a step costs time, never coverage.

    Selection is conservative on both sides, which is the whole design (`BC-084`):

    - a changed path claimed by neither `touches` nor `known_inputs` selects the
      **entire gate**, never the empty set, so a file nobody thought about cannot
      silently skip everything;
    - a step with no patterns is always selected;
    - `test_every_step_is_reachable_from_a_declared_pattern` requires each step to be
      selected by at least one path under `PATTERN_PROBES`, so a pattern set that has
      drifted into selecting nothing is caught rather than trusted.

    **Do not over-trust the first of those.** `fnmatch` crosses separators, so `*.py` and
    `*.md` claim every Python and Markdown file in the repository: measured over the 1312
    tracked files, 953 are claimed and only 359 can still reach the escape hatch. No `.py`
    or `.md` change ever triggers it. For those two extensions the narrow steps' own
    patterns are the *only* protection, and five were measurably too narrow when first
    written -- the SVG step reads every Markdown file in the repo and claimed none of
    them, and `frontier corpus` claimed a module it never runs while missing the one it
    does. The escape hatch is a backstop for unfamiliar file types, not for careless
    attribution of familiar ones.

    This is the commit-boundary instrument, not the edit-loop one. `BC-079` already made
    the edit loop cheap -- `--records` is 5.7s and `--edit` 43s -- so the cost this
    addresses is the full gate, where `D-355` measured a two-file edit to the rigidity
    assessor verified by a 979.79s run whose two reachable steps take 12.06s together.

    Measured on 2026-08-30 over the 42 steps: an edit to the rigidity assessor selects 11,
    one root document 9, one agenda 10, the Rust engine 12, and one unrecognised file
    still selects all 42. That surface had six deliberately unattributed steps. The
    current surface has nine because `fast behavioral tests` is now represented by four
    shard steps; both walk `REPO.rglob("*")`. The other five remain `negative controls`,
    which snapshots nearly everything, plus `synopsis`, `README`, `soft-schema
    validation`, and the exhaustive test step, each of which resolves or enumerates
    arbitrary paths. Attributing those would make a data file the load-bearing contract,
    which is the trade this field exists to refuse."""

    known_inputs: tuple[str, ...] = ()
    """Exact paths this step owns independently of its conditional reachability.

    A check that resolves arbitrary paths can retain empty `touches` and run on every
    change while claiming its known data files. These are exact paths, never globs;
    an unfamiliar neighboring file still triggers the whole-gate fallback.
    """

    budget_seconds: float | None = None
    """This step's own declared ceiling, for the rare step that legitimately costs more
    than the shared per-step cap.

    The shared cap exists to stop a hung step consuming the run, and it should stay tight
    for the forty steps that do not need it. `D-366` is the case that motivated an
    exception: the control suite is killed at 900 seconds and completes in about 1270,
    with nothing wrong with it -- it simply grew. Raising the shared cap would have bought
    that one step a pass by weakening the guard on every other step at once, which is the
    trade this field exists to refuse.

    A budget is a declaration, not a waiver. It is per step, it is written next to the
    step that claims it with the measurement that justifies it, and a step that exceeds
    its own budget still fails. An explicit `--timeout-seconds` on the command line still
    wins, so an operator can always tighten what a step asked for."""

    start_early: bool = False
    """Prefer this step within its budget class to reduce a measured late tail.

    This is only a submission hint; it changes neither timeout nor report order.
    """

    reachable_test_files: int | None = None
    """File count from the pre-push selector; None means its whole-suite fallback.

    Only the transient reachable-test step sets this. It informs scheduling, never
    selection or the step's timeout.
    """

    def reachable_from(self, path: str) -> bool:
        """Can a change to `path` affect this step?

        An unattributed step answers yes to everything, which is what makes forgetting to
        attribute one safe.
        """
        if not self.touches:
            return True
        return any(fnmatch.fnmatch(path, pattern) for pattern in self.touches)

    @property
    def tags(self) -> str:
        tags = ["fast" if self.fast else "full"]
        if self.frontend:
            tags.append("frontend")
        elif self.sweep:
            tags.append("sweeps")
        elif self.suite_a:
            tags.append("suite-a")
        elif self.suite_b:
            tags.append("suite-b")
        elif self.suite_c:
            tags.append("suite-c")
        elif self.suite_d:
            tags.append("suite-d")
        elif self.typecheck:
            tags.append("typecheck")
        elif self.measure_verifier:
            tags.append("measure-verifier")
        elif self.geometry:
            tags.append("geometry")
        elif self.fast:
            tags.append("checks")
        if self.fast and not self.broad:
            tags.append("edit")
        if self.records:
            tags.append("records")
        if self.needs_engine:
            tags.append("engine")
        return ", ".join(tags)


@dataclass(frozen=True)
class StepResult:
    """The complete observable outcome of one step."""

    name: str
    status: Literal["passed", "failed", "skipped"]
    seconds: float
    output: str = ""
    reason: str = ""


@dataclass
class RunSummary:
    """Ordered validation results plus setup output."""

    results: list[StepResult]
    wall_seconds: float
    setup_output: str = ""
    selected_count: int = 0
    total_count: int = 0
    partial_pattern: list[str] = field(default_factory=list)
    skipped_pattern: list[str] = field(default_factory=list)
    """The `--skip` patterns, kept apart from `--only` so the closing line can say which
    narrowing produced a partial surface. A run that skipped one named step is not the
    same thing as a tier, and reporting it as one is how a job that quietly stopped
    running something looks exactly like a job that was never meant to."""
    budget: gate_budgets.Verdict | None = None
    """What this run's wall says about the tier it ran, or `None` when the register could
    not be read. Carried on the summary so `--format json` reports the cost verdict to a
    machine, which is the difference between this and the docstring it replaces."""


def _timeout_output(error: subprocess.TimeoutExpired) -> str:
    output = error.output
    if isinstance(output, bytes):
        return output.decode(errors="replace")
    return output or ""


def _command_output(stdout: str | None, output_path: Path | None, tail: int | None) -> str:
    """What a command printed, as its step reports it.

    With `tail`, only the last `tail` bytes of an artifact log, or characters of piped
    output, are kept, from a line boundary, under a line saying what was cut and where all
    of it is. An artifact log is read from its end, so the gate never holds the rest in
    memory. Without `tail`, all of it.
    """
    if tail is None:
        if output_path is None:
            return (stdout or "").rstrip()
        return output_path.read_text(encoding="utf-8", errors="replace").rstrip()
    if output_path is None:
        text = stdout or ""
        total, unit = len(text), "characters"
        if total <= tail:
            return text.rstrip()
        text = text[total - tail :]
        where = "set PACKING_VALIDATION_ARTIFACT_DIR to keep all of it"
    else:
        with output_path.open("rb") as stream:
            total, unit = stream.seek(0, os.SEEK_END), "bytes"
            stream.seek(max(0, total - tail))
            raw = stream.read()
        # The same newline translation `read_text` applies.
        text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
        if total <= tail:
            return text.rstrip()
        where = f"the complete output is {output_path}"
    _cut, newline, rest = text.partition("\n")
    kept = rest if newline else text
    return f"[output cut to its last {tail} of {total} {unit}; {where}]\n{kept.rstrip()}"


def _stop_process_group(process: subprocess.Popen[str]) -> str:
    """Stop one POSIX group and reap its parent.

    Deliberately detached descendants are outside this group-scoped guarantee.
    """
    grace_deadline = time.monotonic() + PROCESS_TERMINATION_GRACE_SECONDS
    with suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGTERM)
    try:
        stdout, _ = process.communicate(timeout=PROCESS_TERMINATION_GRACE_SECONDS)
        output = stdout or ""
    except subprocess.TimeoutExpired as error:
        output = _timeout_output(error)

    # communicate() can return as soon as the parent exits even though a descendant
    # ignores TERM and no longer holds the parent's output pipe. Preserve the complete
    # grace interval before escalating the whole group.
    remaining = grace_deadline - time.monotonic()
    if remaining > 0:
        time.sleep(remaining)
    with suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)

    try:
        stdout, _ = process.communicate(timeout=PROCESS_TERMINATION_GRACE_SECONDS)
    except subprocess.TimeoutExpired as error:
        if process.stdout is not None:
            process.stdout.close()
        try:
            process.wait(timeout=PROCESS_TERMINATION_GRACE_SECONDS)
        except subprocess.TimeoutExpired as reap_error:
            raise StepFailureError(
                "timed-out command did not exit after process-group SIGKILL"
            ) from reap_error
        return _timeout_output(error) or output
    else:
        return stdout or output


def _artifact_directory(context: Context) -> Path | None:
    target = context.environment.get("PACKING_VALIDATION_ARTIFACT_DIR")
    if not target:
        return None
    directory = Path(target).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def _write_artifact(path: Path, document: object) -> None:
    # Each UUID path is written once, so concurrent steps never overwrite receipts.
    with path.open("x", encoding="utf-8") as stream:
        json.dump(document, stream, sort_keys=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def _begin_artifacts(context: Context, selected: Sequence[Step]) -> None:
    directory = _artifact_directory(context)
    if directory is None:
        return
    environment = {
        key: value for key, value in context.environment.items() if not key.startswith("GIT_")
    }

    def git(*arguments: str) -> bytes:
        try:
            completed = subprocess.run(
                ["git", "-C", str(REPOSITORY_ROOT), *arguments],
                env=environment,
                capture_output=True,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            detail = (
                error.stderr.decode(errors="replace").strip()
                if isinstance(error, subprocess.CalledProcessError)
                else str(error)
            )
            raise StepFailureError(
                f"artifact provenance: git {' '.join(arguments)} failed: {detail}"
            ) from error
        return completed.stdout

    untracked: dict[str, str] = {}
    for encoded in git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
        if not encoded:
            continue
        name = os.fsdecode(encoded)
        path = REPOSITORY_ROOT / name
        if path.is_file() and not path.is_relative_to(directory):
            untracked[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    _write_artifact(
        directory / f"run-{uuid.uuid4().hex}.json",
        {
            "run_id": context.artifact_run_id,
            "started_at": datetime.now(UTC).isoformat(),
            "commit": git("rev-parse", "HEAD").decode().strip(),
            "git_status": git("status", "--porcelain").decode(errors="replace"),
            "dirty_diff_sha256": hashlib.sha256(git("diff", "HEAD", "--binary")).hexdigest(),
            "untracked_hashes": untracked,
            "python": sys.version,
            "interpreter": sys.executable,
            "platform": platform.platform(),
            "available_cpus": os.process_cpu_count(),
            "jobs": context.jobs,
            "inner_jobs": context.inner_jobs,
            "selected_steps": [step.name for step in selected],
            "environment": {
                key: value
                for key, value in environment.items()
                if key
                in {
                    "PACK_JOBS",
                    "OMP_NUM_THREADS",
                    "OPENBLAS_NUM_THREADS",
                    "MKL_NUM_THREADS",
                    "VECLIB_MAXIMUM_THREADS",
                    "NUMEXPR_NUM_THREADS",
                    "BLIS_NUM_THREADS",
                    "DYLD_FALLBACK_LIBRARY_PATH",
                    "GITHUB_SHA",
                    "GITHUB_RUN_ID",
                    "GITHUB_RUN_ATTEMPT",
                    "GITHUB_JOB",
                }
            },
        },
    )


def _run(
    context: Context,
    command: Sequence[str],
    *,
    cwd: Path = PROJECT_ROOT,
    timeout_seconds: float | None = None,
    extra_environment: Mapping[str, str] | None = None,
    pytest_progress: tuple[str, str] | None = None,
    output_tail: int | None = None,
) -> str:
    """Run `command` as a step's subprocess; `extra_environment` is laid over the gate's
    environment for this command alone. `pytest_progress` names the lane and exclusions
    of an explicitly selected pytest command that has no quick/slow marker expression.
    `output_tail` bounds what the step reports to that many trailing bytes of the artifact
    log, or characters of piped output; the artifact log, where there is one, still keeps
    everything."""
    if pytest_progress is not None and list(command[1:3]) != ["-m", "pytest"]:
        raise StepFailureError("pytest progress requires a native pytest command")
    if extra_environment:
        context = replace(context, environment={**context.environment, **extra_environment})
    directory = _artifact_directory(context)
    if directory is None:
        is_pytest = len(command) >= 3 and list(command[1:3]) == ["-m", "pytest"]
        output = _run_command(
            context,
            command,
            cwd=cwd,
            timeout_seconds=timeout_seconds,
            output_tail=output_tail,
        )
        return _warn_slow_test_durations(output) if is_pytest else output
    stem = directory / f"command-{uuid.uuid4().hex}"
    log_path = stem.with_suffix(".log")
    arguments = list(command)
    progress_marker = ""
    if len(arguments) >= 3 and arguments[1:3] == ["-m", "pytest"]:
        # A step that chose its own durations filter keeps it: the quick lane's
        # `--durations-min` is its ceiling, and pytest would take the last value given.
        if not any(argument.startswith("--durations") for argument in arguments):
            arguments.extend(("--durations=0", "--durations-min=0"))
        if _SUITE_FILES_PLUGIN in arguments:
            arguments.append(f"--test-file-costs={stem}.test-files.json")
        pytest_arguments = arguments[3:]
        marker = (
            pytest_arguments[pytest_arguments.index("-m") + 1]
            if "-m" in pytest_arguments
            else ""
        )
        if pytest_progress is None and marker in {QUICK_TESTS, SLOW_TESTS}:
            pytest_progress = (
                ("quick", "slow, exhaustive_exact")
                if marker == QUICK_TESTS
                else ("slow", "quick, exhaustive_exact")
            )
        if pytest_progress is not None:
            progress_marker = marker
            arguments.extend(("-p", "devtools.reachable_progress"))
        arguments.append(f"--junitxml={stem}.junit.xml")
    environment = dict(context.environment)
    # Nested test subprocesses must not reuse this gate's artifact configuration.
    if arguments[1:3] != ["-m", "devtools.run_negative_controls"]:
        environment.pop("PACKING_VALIDATION_ARTIFACT_DIR", None)
    if arguments[1:3] == ["-m", "devtools.reachable_tests"]:
        # The wrapper launches pytest itself, so give that child this command's unique
        # artifact stem without exposing the parent gate's artifact configuration.
        environment["PACKING_REACHABLE_TEST_ARTIFACT_STEM"] = str(stem)
        environment["PACKING_REACHABLE_TEST_RUN_ID"] = context.artifact_run_id
    if pytest_progress is not None:
        if directory.is_relative_to(REPOSITORY_ROOT.resolve()):
            raise StepFailureError(
                "native test artifacts must stay outside the source checkout"
            )
        git_environment = {
            key: value for key, value in environment.items() if not key.startswith("GIT_")
        }
        try:
            source = subprocess.run(
                ("git", "rev-parse", "HEAD"),
                cwd=REPOSITORY_ROOT,
                check=False,
                capture_output=True,
                text=True,
                env=git_environment,
            )
        except OSError as error:
            raise StepFailureError("cannot identify the native-test source commit") from error
        source_commit = source.stdout.strip()
        if source.returncode != 0 or re.fullmatch(r"[0-9a-f]{40}", source_commit) is None:
            raise StepFailureError("cannot identify the native-test source commit")
        environment.update(
            {
                "PACKING_REACHABLE_TEST_ARTIFACT_STEM": str(stem),
                "PACKING_REACHABLE_TEST_RUN_ID": context.artifact_run_id,
                "PACKING_REACHABLE_TEST_SOURCE_COMMIT": source_commit,
                "PACKING_REACHABLE_TEST_WORKERS": arguments[arguments.index("-n") + 1]
                if "-n" in arguments
                else "1",
                "PACKING_REACHABLE_TEST_LANE": pytest_progress[0],
                "PACKING_REACHABLE_TEST_MARKER": progress_marker,
                "PACKING_REACHABLE_TEST_EXCLUSIONS": pytest_progress[1],
                "PACKING_REACHABLE_TEST_PHASES": "1",
            }
        )
    environment["PYTHONUNBUFFERED"] = "1"
    metadata = {
        "run_id": context.artifact_run_id,
        "command": arguments,
        "step_name": context.step_name,
        "cwd": str(cwd),
        "log_path": str(log_path),
        "started_at": datetime.now(UTC).isoformat(),
        "jobs": context.jobs,
        "inner_jobs": context.inner_jobs,
        "timeout_seconds": min(timeout_seconds, context.timeout_seconds)
        if timeout_seconds is not None
        else context.timeout_seconds,
    }
    _write_artifact(stem.with_suffix(".start.json"), metadata)
    started = time.perf_counter()
    status = "failed"
    reason = ""
    try:
        with log_path.open("w", encoding="utf-8") as stream:
            output = _run_command(
                replace(context, environment=environment),
                arguments,
                cwd=cwd,
                timeout_seconds=timeout_seconds,
                output_stream=stream,
                output_path=log_path,
                output_tail=output_tail,
            )
    except BaseException as error:
        if isinstance(error, StepTimeoutError):
            status = "timed_out"
        elif isinstance(error, (KeyboardInterrupt, StepCancelledError)):
            status = "cancelled"
        elif isinstance(error, StepSkippedError):
            status = "skipped"
        reason = str(error) or type(error).__name__
        raise
    else:
        status = "passed"
        return output
    finally:
        _write_artifact(
            stem.with_suffix(".end.json"),
            {
                **metadata,
                "finished_at": datetime.now(UTC).isoformat(),
                "wall_seconds": time.perf_counter() - started,
                "status": status,
                "reason": reason,
            },
        )


def _run_command(
    context: Context,
    command: Sequence[str],
    *,
    cwd: Path = PROJECT_ROOT,
    timeout_seconds: float | None = None,
    output_stream: TextIO | None = None,
    output_path: Path | None = None,
    output_tail: int | None = None,
) -> str:
    effective_timeout = (
        context.timeout_seconds
        if timeout_seconds is None
        else min(timeout_seconds, context.timeout_seconds)
    )

    if os.name == "nt":
        raise StepFailureError(
            "bounded validation subprocesses require verified process-tree cleanup; "
            "Windows support is not yet implemented"
        )

    process = subprocess.Popen(
        list(command),
        cwd=cwd,
        env=context.environment,
        stdout=output_stream if output_stream is not None else subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )
    try:
        context.processes.register(process.pid)
    except StepFailureError:
        try:
            process.communicate(timeout=PROCESS_TERMINATION_GRACE_SECONDS)
        except subprocess.TimeoutExpired as error:
            if process.stdout is not None:
                process.stdout.close()
            raise StepFailureError(
                "rejected validation subprocess did not exit after SIGKILL"
            ) from error
        raise
    try:
        stdout, _ = process.communicate(timeout=effective_timeout)
    except subprocess.TimeoutExpired:
        output = _command_output(_stop_process_group(process), output_path, output_tail)
        rendered = " ".join(command)
        detail = f"command timed out after {effective_timeout:g} seconds: {rendered}"
        if output:
            detail += f"\n{output}"
        raise StepTimeoutError(detail) from None
    except BaseException:
        _stop_process_group(process)
        raise
    finally:
        context.processes.discard(process.pid)
    output = _command_output(stdout, output_path, output_tail)
    if process.returncode:
        rendered = " ".join(command)
        detail = f"command exited {process.returncode}: {rendered}"
        if output:
            detail += f"\n{output}"
        if context.processes.stopping:
            raise StepCancelledError(detail)
        raise StepFailureError(detail)
    return output


def _module(context: Context, module: str, *arguments: str) -> str:
    return _run(context, (sys.executable, "-m", module, *arguments))


def _commands(
    context: Context, commands: Sequence[Sequence[str]], *, cwd: Path = PROJECT_ROOT
) -> str:
    outputs = [_run(context, command, cwd=cwd) for command in commands]
    return "\n".join(output for output in outputs if output)


def _command_groups(
    context: Context,
    groups: Sequence[Sequence[Sequence[str]]],
    *,
    cwd: Path = PROJECT_ROOT,
) -> str:
    """Run independent serial command groups together and retain declared output order.

    Some validation contracts contain one long producer followed by several independent
    record checks. Making each command a gate step would change the public step inventory
    and tier shape; leaving one serial list creates an avoidable tail. Groups expose the
    real dependency boundary while `_commands` preserves fail-fast order inside each
    group.

    An ordinary failure -- a nonzero exit, a timeout, any `Exception` -- is this step's
    own, which is how `_run_selected` treats a failed step: the other groups run to
    completion and the earliest declared failure is raised, so the error a run names does
    not depend on which group finished first. Only an exception that is not an
    `Exception`, such as `KeyboardInterrupt`, stops every subprocess the validation run
    owns, as `_run_selected` does for the same exceptions. Stopping the shared registry
    on an ordinary failure killed the steps running beside this one and refused every
    subprocess started after it (`think-63ra`).
    """
    if not groups:
        return ""
    outputs: dict[int, str] = {}
    failures: list[tuple[int, Exception]] = []
    with ThreadPoolExecutor(max_workers=len(groups)) as pool:
        futures = {
            pool.submit(_commands, context, commands, cwd=cwd): index
            for index, commands in enumerate(groups)
        }
        try:
            for future in as_completed(futures):
                index = futures[future]
                try:
                    outputs[index] = future.result()
                except Exception as error:  # noqa: BLE001 - re-raised below, earliest first
                    failures.append((index, error))
        except BaseException:
            for future in futures:
                future.cancel()
            context.processes.stop()
            raise
    if failures:
        raise min(failures, key=lambda failure: failure[0])[1]
    return "\n".join(output for index in range(len(groups)) if (output := outputs[index]))


def _command_workers(jobs: int) -> int:
    """How many of a step's independent subprocesses may run at once: what the box has left.

    The same `cpus - jobs + 1` `_pytest_workers` argues, for the same reason: this step is
    one of the `jobs` outer slots, so it may take the cpus the other slots leave and no
    more, and total concurrency lands at about the cpu count rather than over it. At a
    pull request's `--checks --jobs 3` on four cpus that is two; locally, where `--jobs`
    defaults to the cpu count, it is one and the step runs exactly as it did serially.
    """
    return _pytest_workers(jobs)


def _concurrent_commands(
    context: Context,
    commands: Sequence[Sequence[str]],
    *,
    workers: int,
    cwd: Path = PROJECT_ROOT,
) -> str:
    """`_commands` for subprocesses that share nothing: the same joined output, sooner.

    Each command is already its own process, so the pool here only decides how many wait
    at once; a process pool around `subprocess` would add a process per command and
    nothing else. Outputs are joined in declared order, whatever order they finish in, so
    a substring check over the result reads what the serial run printed.

    A failure stops what has not started and lets what is running finish, and the error
    raised is the earliest declared command's -- the one the serial loop would have
    stopped on -- so which failure a run reports does not depend on scheduling.

    The failure rule is `_command_groups`': an ordinary failure stays inside the step, so
    the gate's other steps keep their own verdicts, and only an exception that is not an
    `Exception`, such as `KeyboardInterrupt`, stops every subprocess the run owns. What
    differs is the bound: `_command_groups` starts every group at once, and this starts
    at most `workers` commands.
    """
    if workers <= 1:
        return _commands(context, commands, cwd=cwd)
    outputs = [""] * len(commands)
    failures: list[tuple[int, Exception]] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(_run, context, command, cwd=cwd): index
            for index, command in enumerate(commands)
        }
        try:
            for future in as_completed(futures):
                index = futures[future]
                if future.cancelled():
                    continue
                try:
                    outputs[index] = future.result()
                except Exception as error:  # noqa: BLE001 - re-raised below, earliest first
                    failures.append((index, error))
                    for pending in futures:
                        _ = pending.cancel()
        except BaseException:
            for future in futures:
                _ = future.cancel()
            context.processes.stop()
            raise
    if failures:
        raise min(failures, key=lambda failure: failure[0])[1]
    return "\n".join(output for output in outputs if output)


def _require_text(output: str, *needles: str) -> None:
    missing = [needle for needle in needles if needle not in output]
    if missing:
        raise StepFailureError(f"output omitted required text: {missing!r}\n{output}")


def _required_tool(context: Context, name: str) -> str:
    found = shutil.which(name, path=context.environment.get("PATH"))
    if found is None:
        sibling = Path(sys.executable).parent / name
        if sibling.is_file() and os.access(sibling, os.X_OK):
            found = str(sibling)
    if found is None:
        raise StepFailureError(
            f"required development tool is unavailable: {name}; run `uv sync --group dev`"
        )
    return found


def _optional_tool(context: Context, name: str) -> str:
    found = shutil.which(name, path=context.environment.get("PATH"))
    if found is None:
        raise StepSkippedError(f"{name} is unavailable")
    return found


_DURATION_LINE = re.compile(
    r"^(?P<seconds>\d+\.\d+)s\s+(?P<phase>setup|call|teardown)\s+(?P<node>\S+)$"
)
#: pytest prints this header whenever `--durations` is given, even when every test is
#: under the minimum. Requiring it is what makes the ceiling check fail closed: if a
#: future pytest renders durations differently, the check reports that it could not read
#: them rather than silently finding no violations forever.
_DURATION_HEADER = "slowest durations"

#: The section `devtools/cpu_durations.py` prints, named across the subprocess boundary
#: rather than imported: `sqpack.cli` may not import `devtools`, which
#: `test_code_is_segregated_by_maturity_and_dependencies_flow_one_way` enforces both ways.
#:
#: The `cpu-lower-bound` token between the seconds and the phase is what keeps the two
#: sections apart in one stream. pytest's line carries the phase where this one carries the
#: token, so neither pattern matches the other's output and neither check can silently read
#: one list of two different measurements. `tests/test_cpu_durations.py` holds that
#: property from the plugin's side; `test_neither_durations_section_is_read_as_the_other`
#: holds it from this one.
#:
#: Pytest pads phase names; accept whitespace between fields. The required header
#: detects a missing diagnostic section independently of whether any entries are shown.
_CPU_DURATION_LINE = re.compile(
    r"^(?P<seconds>\d+\.\d+)s\s+cpu-lower-bound"
    r"\s+(?P<phase>setup|call|teardown)\s+(?P<node>\S+)$"
)
_CPU_DURATION_HEADER = "slowest observed cpu durations (lower bounds)"
#: Named across a subprocess boundary the way every other `devtools` edge from this module
#: is, and asserted to be one by the boundary test named above.
_CPU_DURATIONS_PLUGIN = "devtools.cpu_durations"


def _call_durations(
    output: str, pattern: re.Pattern[str] = _DURATION_LINE
) -> list[tuple[float, str]]:
    """Every test `call` phase the given durations section reported, slowest first.

    One reader for two sections, because the only difference between them is which token
    the line carries. Passing the pattern in keeps the phase filter, the ordering and the
    node handling identical for both measurements rather than duplicated and drifting.
    """
    calls = [
        (float(match["seconds"]), match["node"])
        for line in output.splitlines()
        if (match := pattern.match(line.strip())) and match["phase"] == "call"
    ]
    return sorted(calls, reverse=True)


def _warn_slow_test_durations(
    output: str, *, threshold: float = LOCAL_SLOW_TEST_WARNING_SECONDS
) -> str:
    """Append a clear local warning when any pytest `call` phase exceeds `threshold`."""
    slow = [entry for entry in _call_durations(output) if entry[0] > threshold]
    if not slow:
        return output
    lines = "\n".join(f"  {seconds:6.2f}s  {node}" for seconds, node in slow)
    warning = (
        f"WARNING: {len(slow)} test(s) exceeded the {threshold:g}s local slow-test "
        f"threshold:\n{lines}"
    )
    return f"{output}\n{warning}" if output else warning


#: A node id split into the test function and the parametrization pytest appended to it.
#:
#: The shape is `path::[Class::]function[params]`, and the awkward part is `params`, which
#: pytest writes with `ascii_escaped` and therefore does not escape brackets or colons:
#: `test_param[with[brackets]]`, `TestClass::test_method[z[1]]` and `test_param[x::y]` are
#: all real ids this project's own pytest emits, checked rather than assumed. So neither
#: "cut at the first `[`" nor "split on the last `::`" is safe.
#:
#: What is safe is that a function name is a Python identifier and the parametrization is
#: the whole of the tail. The lazy `.*?::` walks `::`-separated segments from the left and
#: the greedy `\[.*\]$` swallows the tail whole, so the match lands on the last segment
#: that is an identifier followed by either nothing or a bracketed suffix reaching the end
#: of the line -- which is the function, whatever the parameters contain.
_TEST_NODE = re.compile(r"^(?P<function>.*?::[A-Za-z_]\w*)(?:\[.*\])?$")


def _test_function(node: str) -> str:
    """The node id with its parametrization removed, or the node id if it has none.

    An id this cannot parse is returned whole rather than dropped or raised on. That
    degrades to one group per node, which is the behaviour this function replaced, so an
    unfamiliar id makes the floor check stricter than intended rather than blind.
    """
    match = _TEST_NODE.match(node)
    return node if match is None else match["function"]


def _slowest_call_per_function(entries: list[tuple[float, str]]) -> list[tuple[float, str]]:
    """One entry per test function, carrying its slowest parametrization.

    The `slow` marker is per function -- a decorator on a `def`, so a parametrized test
    moves to the deep surface with all of its cases, which is why the registry in
    `test_the_slow_marker_is_declared_only_by_measured_nodes` counts 62 functions and 92
    collected tests. A floor applied per *node* therefore asks a question the marker
    cannot answer: it reports the cheap case of an expensive function as a marker to
    delete, and deleting it would drag the expensive case back onto the pull-request
    surface. The cost of a marker is the cost of its slowest case, so that is what the
    floor compares.

    Ordering is not assumed: the maximum is taken explicitly rather than relying on the
    caller having sorted, and the result is sorted slowest first for rendering.
    """
    slowest: dict[str, tuple[float, str]] = {}
    for seconds, node in entries:
        function = _test_function(node)
        current = slowest.get(function)
        if current is None or seconds > current[0]:
            slowest[function] = (seconds, node)
    return sorted(slowest.values(), reverse=True)


def _require_durations(
    output: str, lane: str, rule: str, header: str = _DURATION_HEADER
) -> None:
    if header not in output:
        raise StepFailureError(
            f"pytest printed no durations section for the {lane} lane, so {rule} went "
            f"unchecked; expected {header!r} in the output"
        )


def _render_durations(entries: list[tuple[float, str]]) -> str:
    return "\n".join(f"    {seconds:7.2f}s  {node}" for seconds, node in entries)


def _pytest_workers(jobs: int) -> int:
    """How many pytest processes the quick behavioural lane asks for.

    Deliberately not `--inner-jobs`. That knob is the worker cap *exported to* every step,
    and the tiers set it to 1 for a good reason: most steps are a single process, the gate
    runs `--jobs` of them at once, and a cap that made each one greedy would just make
    them fight. This lane is the exception, and `BC-218` measured why.

    On CI's own runner (run 33985984585, job 101359470209, commit 88f7e5f8) the `--fast`
    tier's wall was 408.55s and `fast behavioral tests` was 408.09s of it -- 99.9 per
    cent. That is not a tier whose steps are queued behind each other: `--jobs 2` had
    already absorbed the other 37 steps into the second lane, where their whole visible
    cost was 135.17s, and they finished with the wall to spare. So the sequencing was
    never the cost, and no arrangement of GitHub jobs can shorten a wall that is one step
    -- a second job would repeat 11s of checkout, uv install and `uv sync` to run work
    that already costs nothing on the clock. The only parallelism left to buy is inside
    the step.

    The lane is the right shape for it: around 2,000 tests, each held under
    `QUICK_TEST_WALL_BACKSTOP_SECONDS` by the wall ceiling the step enforces, none of them
    writing anywhere shared. Measured on a four-core box at `PACK_JOBS=1`: 306.4s in one
    process against 135.04s at `-n 4`, with no failure that appears only under xdist.

    135s is not 306/4, and the gap is where the rest of this lane's cost now is. Two tests
    carry 121s of the serial lane between them -- 93.86s and 26.83s -- so nearly a
    quarter of the work sits in units too big to divide, and at `-n 4` the larger of them
    is 70 per cent of the wall on its own. Neither has grown. Both call a module-level
    cached builder that a test BC-214 deferred used to trigger first, so both are being
    billed for a build rather than for themselves, and this step's own ceiling is failing
    on them today. That is named where the rule lives, in
    `test_the_slow_marker_is_declared_only_by_measured_nodes`, and it is not fixed here:
    marking them moves the failure to the deep surface rather than removing it, because in
    the slow lane the same two tests measure 0.01s and 0.00s. With those 121s gone the
    lane measured 56.61s at `-n 4`, which is what this step is worth once they are.

    The count is what the box has left, not what it has. This lane used to ask for one
    worker per cpu on the grounds that nothing else was waiting behind it, which was true
    while `--jobs 2` hid every other step underneath it. It stopped being true at
    `--jobs 3`: two other steps now run beside this one, so a request for every cpu
    oversubscribes the runner, and the cost lands in a place the tier cannot absorb.

    The measurement that forced this, on GitHub's four-cpu runner. At `--jobs 3` with one
    worker per cpu the tier ran 140.79s once and 192.26s the next time on the same
    configuration -- 37 per cent apart, which is not a tier anyone can set a band around.
    Worse, the second run failed with **19 tests at or above the 5s per-test ceiling**,
    between 5.4s and 8.3s, and not one of them was a shared build or an intrinsically slow
    test: they were ordinary tests inflated by contention. That is the ceiling catching the
    wrong thing. It exists to find a test that is expensive, and under oversubscription it
    finds tests that are merely *contended*, which makes it noise rather than a signal.

    So the lane sizes itself to what is free: `cpus - jobs + 1`, this step being one of the
    `jobs`. At four cpus that is two workers under `--jobs 3` and three under `--jobs 2`,
    and in both cases total concurrency lands at about the cpu count instead of half again
    over it. `-n 1` is not asked for: a single xdist worker is a subprocess and a protocol
    for no concurrency at all, which is slower than not asking, so one worker means running
    in-process.

    The pull request now runs this step alone on its own job at `--jobs 1`, and that is
    the same formula rather than an exception to it: with nothing else in the selection
    the count is `cpus`, and total concurrency is still about the cpu count. The
    difference is who else is asking. That is the whole reason the suite-shard fields exist --
    beside 57 other steps the lane could have two workers honestly or four dishonestly,
    and on its own runner four is what is free.

    This trades a little of the lane's own speed for a per-test measurement that means
    something. That is the right trade while the ceiling is the mechanism `OR-13` leans on
    to decide what may leave the pull-request surface: a ceiling measured under contention
    would send tests to the deep surface for the sin of having noisy neighbours.
    """
    cpus = max(1, os.process_cpu_count() or DEFAULT_CPU_COUNT)
    return max(1, cpus - jobs + 1)


def _xdist_distribution(jobs: int) -> tuple[str, ...]:
    """The `-n` flag both behavioural lanes run under, or nothing at one worker.

    `-n 1` is not asked for: a single xdist worker is a subprocess and a protocol for no
    concurrency at all, which is slower than not asking.

    Shared by the two lanes because they are the same tests under the same runner, split
    by a marker. `BC-214` split them and gave xdist to the quick half only, which left the
    slow half -- the half selected for costing the most -- as the one place in the gate
    that ran a test suite in a single process. It cost the whole of `D-484`: 1020.77s
    serially on a four-cpu box, against 1801s and a killed step on CI, where the lane ran
    beside another `--jobs 2` slot and paid for the contention without any of the
    parallelism.

    The same 97 tests measured 718.52s at four workers on that box, so the lane is 1.42x
    rather than the 4x the worker count suggests, and both readings were taken with light
    work in flight. One reading per configuration is a sample and not a measurement
    (`D-472`), so what is claimed here is only the sign: the lane passes under xdist and
    is faster with it. Where the missing parallelism went is `think-ph9v` and is not
    answered by this helper -- 21m of cpu against 12m of wall says the lane is not
    spreading evenly, which is a question about its longest members.

    Two qualifications on that 1.42x, both about shape rather than about the sign. It is
    *four* workers, which is `--jobs 1`. At the time of those readings both CI jobs
    reaching the lane passed `--jobs 2`, where the formula above gives three. At `-n 3` on a
    contended box the same tests were 795.11s, about 1.28x against the serial reading.
    That earlier shape has a hosted reading too -- 1212.70s in the deep gate's
    `deferred-steps` job on run 34190285360, beside another outer slot -- and it is the
    first uncensored one: the CI readings it replaces were killed at the 1800s cap on runs
    34172652457 and 34177317419, so `>= 1801s` was a cap and not a duration. 1212.70s is
    587s inside that budget on one run, which is where `D-472` applies rather than a claim
    that the lane is comfortably inside it.

    The integrated workflows now isolate the slow lane at `--jobs 1 --inner-jobs 2`,
    giving it four xdist workers on the four-CPU hosted runner. The readings above
    describe the earlier job selections; they do not measure this combined allocation.

    And the default local gate does not get this at all. `packing-validate` with no
    `--jobs` defaults it to the cpu count, so `cpus - jobs + 1` is 1, this helper returns
    `()`, and the lane runs in one process exactly as it did before. Xdist reaches it only
    where `--jobs` is below the cpu count: CI, and an explicit `--jobs` locally.
    """
    workers = _pytest_workers(jobs)
    return () if workers == 1 else ("-n", str(workers))


def stack_watchdog(seconds: float) -> tuple[str, ...]:
    """The pytest arguments that dump every stack once a test phase runs `seconds`.

    Not `-o faulthandler_timeout`: CPython's C watchdog walks the threads without the
    GIL, and a request thread of the preview server ending during the walk crashed an
    xdist worker twice on 2026-11-12 (`D-523`). `devtools.stack_watchdog` takes the same
    dump from a thread that holds the GIL.
    """
    return ("-p", "devtools.stack_watchdog", "-o", f"stack_watchdog_timeout={seconds:g}")


_SUITE_FILES_PLUGIN = "devtools.suite_files"


def _quick_lane_command(jobs: int, shard: int) -> tuple[str, ...]:
    distribution = _xdist_distribution(jobs)
    loadfile = ("--dist=loadfile",) if distribution else ()
    return (
        sys.executable,
        "-m",
        "pytest",
        "-q",
        *BEHAVIORAL_TEST_ROOTS,
        f"--ignore={BROWSER_FLOOR_LIVENESS_TESTS}",
        *(f"--ignore={path}" for path in SITE_LAYOUT_TESTS),
        "-m",
        QUICK_TESTS,
        *distribution,
        *loadfile,
        "-p",
        _SUITE_FILES_PLUGIN,
        f"--suite-shard={shard}/{SUITE_SHARDS}",
        "-p",
        _CPU_DURATIONS_PLUGIN,
        "--durations=0",
        f"--durations-min={QUICK_TEST_WALL_BACKSTOP_SECONDS:g}",
        "--cpu-durations=0",
        f"--cpu-durations-min={QUICK_TEST_CPU_REPORT_SECONDS:g}",
    )


def _pull_request_ceiling() -> gate_budgets.CeilingAdvisory | None:
    """Read the PR wall policy and its separately declared hosted CALL scope.

    An unreadable register enforces: the relaxation is a declared exception, and a run
    that cannot read the declaration is held to the rule it relaxes.
    """
    try:
        return gate_budgets.load().policy.pull_request_ceiling
    except gate_budgets.BudgetError:
        return None


def _fast_tests(context: Context, shard: int) -> str:
    """Enforce call wall time; retain CPU counters as diagnostics without attribution."""
    output = _run(context, _quick_lane_command(context.jobs, shard))
    _require_durations(output, "quick", "the observed CPU diagnostics", _CPU_DURATION_HEADER)
    wall_rule = f"the {QUICK_TEST_WALL_BACKSTOP_SECONDS:g}s wall ceiling"
    _require_durations(output, "quick", wall_rule)
    waiting = [
        entry
        for entry in _call_durations(output)
        if entry[0] >= QUICK_TEST_WALL_BACKSTOP_SECONDS
    ]
    relaxed = _pull_request_ceiling() if waiting else None
    hosted = context.environment.get("GITHUB_ACTIONS") == "true"
    if (
        context.enforce_budget
        or context.strict
        or not hosted
        or (
            relaxed is not None
            and relaxed.per_test_scope == "pull_request"
            and not _hosted_pull_request(context.environment)
        )
    ):
        relaxed = None
    if relaxed is not None:
        hung = [entry for entry in waiting if entry[0] >= relaxed.per_test_hang_seconds]
        if not hung:
            note = gate_budgets.advisory_note(
                replace(
                    relaxed.advisory,
                    rules="the quick-test classification wall",
                    still_fails=(
                        f"Calls of {relaxed.per_test_hang_seconds:g}s or more, "
                        "functional failures and subprocess deadlines remain enforcing. "
                        "Tier and workflow wall policies are unchanged."
                    ),
                )
            )
            print(
                f"{len(waiting)} quick test(s) took "
                f"{QUICK_TEST_WALL_BACKSTOP_SECONDS:g}s or more of call wall time, "
                f"reported and not failed:\n{_render_durations(waiting)}\n  {note}"
            )
            for seconds, node in waiting:
                print(f"::warning title=Cost::{node} took {seconds:.2f}s of call wall time")
            return output
        waiting = hung
    if waiting:
        limit = relaxed.per_test_hang_seconds if relaxed else QUICK_TEST_WALL_BACKSTOP_SECONDS
        raise StepFailureError(
            f"{len(waiting)} test(s) held the pull-request surface for "
            f"{limit:g}s or more of call wall time:"
            f"\n{_render_durations(waiting)}\n"
            "  Make the test faster, or mark it `slow` and declare its measurement in "
            "test_the_slow_marker_is_declared_only_by_measured_nodes. "
            "Observed CPU counters do not identify the cause of the elapsed time."
        )
    return output


def _fast_tests_a(context: Context) -> str:
    """Run measured pre-collection shard A of the quick lane."""
    return _fast_tests(context, 1)


def _fast_tests_b(context: Context) -> str:
    """Run measured pre-collection shard B of the quick lane."""
    return _fast_tests(context, 2)


def _fast_tests_c(context: Context) -> str:
    """Run pre-collection shard C of the quick lane."""
    return _fast_tests(context, 3)


def _fast_tests_d(context: Context) -> str:
    """Run pre-collection shard D of the quick lane."""
    return _fast_tests(context, 4)


#: Under xdist, exit 5 can also mean every worker failed before collection. Only a
#: separate serial collection can establish that the slow lane is actually empty.
_PYTEST_NOTHING_SELECTED = "command exited 5:"


def _slow_tests(context: Context) -> str:
    shard = (
        (
            "-p",
            _SUITE_FILES_PLUGIN,
            f"--suite-shard={context.slow_shard}",
            f"--suite-file-costs={SLOW_FILE_COSTS}",
            # The slow record names only the files that carry a slow test, so nearly
            # every file is unrecorded by design and the quick lane's unrecorded-share
            # warning would be a false alarm here.
            "--suite-unrecorded-share=1",
        )
        if context.slow_shard
        else ()
    )
    try:
        output = _run(
            context,
            (
                sys.executable,
                "-m",
                "pytest",
                "-q",
                *BEHAVIORAL_TEST_ROOTS,
                "-m",
                SLOW_TESTS,
                *shard,
                *_xdist_distribution(context.jobs),
                "--durations=0",
                "--durations-min=0",
            ),
        )
    except StepFailureError as error:
        if not str(error).startswith(_PYTEST_NOTHING_SELECTED):
            raise
        # Probe only this ambiguous failure: healthy lanes should not pay for a second
        # collection. Serial pytest distinguishes no selected tests (5) from collection
        # errors, and a successful collection proves the workers failed to run real tests.
        try:
            _run(
                context,
                (
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    *BEHAVIORAL_TEST_ROOTS,
                    "-m",
                    SLOW_TESTS,
                    *shard,
                    "--collect-only",
                ),
            )
        except StepFailureError as collection_error:
            if not str(collection_error).startswith(_PYTEST_NOTHING_SELECTED):
                raise
            return "  no test is deferred by the per-test ceiling; the quick lane runs them all"
        raise
    _require_durations(output, "slow", f"the {SLOW_TEST_FLOOR_SECONDS:g}s marker floor")
    # A watch item since this lane gained xdist, and not a live break. The floor is the
    # two-sided half of the rule -- a `slow` marker has to earn itself -- and under
    # `--dist load` the durations it reads are less stable than they were: a memoized
    # module-level build is billed to whichever test reaches it first *per worker*, which
    # varies run to run, and contention inflates call time. Both push measured cost up, so
    # the floor got more permissive rather than noisier, and a stale marker can now
    # survive it. Runner draws work in the other direction as well. Between 25 and 30
    # October 2026 the floor refused one marker on main four times, at 0.85s to 0.90s
    # on fast draws (runs 40208626081, 40294622148, 40656970104 and 41026564353),
    # while slow draws of the same test read up to 2.86s. Its marker was deleted
    # (think-m2th). A marker whose cost straddles 1s across draws fails here only on
    # the fast ones.
    # Per function, not per node, because the marker is per function. `_fast_tests` keeps
    # the opposite rule for the opposite reason: one node at or above the ceiling is one
    # node the pull-request surface actually pays for, whatever its siblings cost.
    under = [
        entry
        for entry in _slowest_call_per_function(_call_durations(output))
        if entry[0] < SLOW_TEST_FLOOR_SECONDS
    ]
    if under:
        raise StepFailureError(
            f"{len(under)} deferred test(s) ran below the {SLOW_TEST_FLOOR_SECONDS:g}s floor "
            f"a `slow` marker has to earn, each shown at its slowest parametrization:\n"
            f"{_render_durations(under)}\n"
            "  Delete the marker and its registry entry. OR-13 is a floor on coverage: a "
            "test leaves the pull-request surface by its own measured cost, and one that "
            "no longer costs that has to come back."
        )
    return output


def _exhaustive_exact_tests(context: Context) -> str:
    shard = (
        (
            "-p",
            _SUITE_FILES_PLUGIN,
            f"--suite-shard={context.exhaustive_shard}",
            f"--suite-file-costs={EXHAUSTIVE_FILE_COSTS}",
            # The exhaustive record names only the files that carry an exhaustive test,
            # so nearly every file is unrecorded by design and the quick lane's
            # unrecorded-share warning would be a false alarm here.
            "--suite-unrecorded-share=1",
        )
        if context.exhaustive_shard
        else ()
    )
    return _run(
        context,
        (
            sys.executable,
            "-m",
            "pytest",
            "-q",
            *BEHAVIORAL_TEST_ROOTS,
            "-m",
            EXHAUSTIVE_TESTS,
            *shard,
            "--durations=0",
            "--durations-min=0",
        ),
    )


def _soundness_perimeter(context: Context) -> str:
    output = _module(
        context, "devtools.check_soundness_perimeter", "--binary", str(_engine_path(context))
    )
    if "skipping engine cells" in output:
        raise StepSkippedError(
            "soundness perimeter did not exercise sqsearch cells",
            output=output,
        )
    return output


_HANDWRITTEN_SKILLS_PATTERN = re.compile(
    r"^HANDWRITTEN_SKILLS\s*:=\s*(?P<names>.*)$", re.MULTILINE
)


def _handwritten_skill_directories() -> tuple[Path, ...]:
    """The hand-written skills under `.agents/skills`, read from the Makefile's
    `HANDWRITTEN_SKILLS` so the lint floor and `make skills-check` share one list.

    Only these are linted. The generated skills beside them are rewritten
    byte-for-byte by their installers, and ruff formats the Python blocks in Markdown
    as well as `.py` files, so pointing it at the whole directory would put the gate
    in conflict with the generators, which is the case `.flowmarkignore` already
    documents. `.claude/skills` is the mirror `make skills-sync` keeps and is not a
    second target.
    """
    makefile = REPOSITORY_ROOT / "Makefile"
    match = _HANDWRITTEN_SKILLS_PATTERN.search(makefile.read_text(encoding="utf-8"))
    if match is None:
        raise StepFailureError(f"{makefile} does not declare HANDWRITTEN_SKILLS")
    names = match.group("names").split()
    if not names:
        raise StepFailureError(f"{makefile} declares HANDWRITTEN_SKILLS as empty")
    directories = tuple(REPOSITORY_ROOT / ".agents" / "skills" / name for name in names)
    missing = [str(path) for path in directories if not path.is_dir()]
    if missing:
        raise StepFailureError(f"HANDWRITTEN_SKILLS names missing directories: {missing}")
    return directories


def _ruff_targets() -> list[str]:
    return [
        ".",
        str(WORKBENCH_ROOT),
        *(str(path) for path in _handwritten_skill_directories()),
    ]


def _pre_push_ruff_check(context: Context) -> str:
    ruff = _required_tool(context, "ruff")
    config = str(PROJECT_ROOT / "pyproject.toml")
    return _run(context, (ruff, "check", "--config", config, *_ruff_targets()))


def _pre_push_ruff_format(context: Context) -> str:
    ruff = _required_tool(context, "ruff")
    config = str(PROJECT_ROOT / "pyproject.toml")
    return _run(context, (ruff, "format", "--check", "--config", config, *_ruff_targets()))


def _pre_push_biome(context: Context) -> str:
    biome = REPOSITORY_ROOT / "node_modules/.bin/biome"
    if not biome.is_file():
        raise StepFailureError(
            f"the browser floor's pinned tool is not installed: {biome}; "
            "run `npm ci` at the repository root"
        )
    return _run(context, (str(biome), "ci", "--error-on-warnings", "."), cwd=REPOSITORY_ROOT)


def _pre_push_tsc(context: Context) -> str:
    tsc = REPOSITORY_ROOT / "node_modules/.bin/tsc"
    if not tsc.is_file():
        raise StepFailureError(
            f"the browser floor's pinned tool is not installed: {tsc}; "
            "run `npm ci` at the repository root"
        )
    type_programs = [
        path
        for path in (
            *sorted(REPOSITORY_ROOT.glob("tsconfig*.json")),
            *sorted(WORKBENCH_ROOT.glob("tsconfig*.json")),
        )
        if path != REPOSITORY_ROOT / "tsconfig.base.json"
    ]
    outputs: dict[int, str] = {}
    failures: dict[int, str] = {}

    def check_program(index: int, path: Path) -> tuple[int, str, str | None]:
        relative = str(path.relative_to(REPOSITORY_ROOT))
        try:
            return index, _run(context, (str(tsc), "-p", relative), cwd=REPOSITORY_ROOT), None
        except StepFailureError as error:
            return index, "", f"{relative}: {error}"

    with ThreadPoolExecutor(max_workers=max(1, min(len(type_programs), 4))) as pool:
        futures = [
            pool.submit(check_program, index, path) for index, path in enumerate(type_programs)
        ]
        for future in as_completed(futures):
            index, output, failure = future.result()
            if failure is not None:
                failures[index] = failure
            elif output:
                outputs[index] = output
    if failures:
        raise StepFailureError("\n\n".join(failures[index] for index in sorted(failures)))
    return "\n".join(outputs[index] for index in sorted(outputs))


def _git_ref_exists(ref: str) -> bool:
    result = subprocess.run(
        ("git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"),
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0


def _pre_push_site_scripts(context: Context) -> str:
    return _module(context, "devtools.check_site_scripts", "--sources")


def _pre_push_colour_tokens(context: Context) -> str:
    return _module(context, "devtools.check_colour_tokens")


def _pre_push_embedded_js(context: Context) -> str:
    args = ("--since", "origin/main") if _git_ref_exists("origin/main") else ()
    return _module(context, "devtools.check_no_embedded_js", *args)


def _pre_push_suite_files(context: Context) -> str:
    return _module(context, "devtools.suite_files", "check")


def _pre_push_documentation(context: Context) -> str:
    return _module(context, "devtools.check_documentation")


def _pre_push_release_impact(context: Context) -> str:
    if not _git_ref_exists("origin/main"):
        raise StepSkippedError(
            "origin/main is unavailable; fetch origin/main to run release impact"
        )
    return _module(context, "devtools.check_release_impact", "--baseline-ref", "origin/main")


def _pre_push_page_budgets(context: Context) -> str:
    return _module(
        context, "devtools.check_page_budgets", "--pages", "news.html", "changelog.html"
    )


def _pre_push_type_floor(context: Context) -> str:
    """Typecheck changed Python files against origin/main, or all files on config edits."""
    basedpyright = _required_tool(context, "basedpyright")
    config_inputs = {"packing/pyproject.toml", "packing/uv.lock", "pyproject.toml"}
    if _git_ref_exists("origin/main"):
        changed = changed_paths("origin/main")
        if not any(path in config_inputs for path in changed):
            targets = [
                str(REPOSITORY_ROOT / path)
                for path in changed
                if path.endswith(".py") and (REPOSITORY_ROOT / path).is_file()
            ]
            if not targets:
                return "0 changed Python files against origin/main; basedpyright clean"
            output = _run(
                context,
                (basedpyright, "--pythonpath", sys.executable, *targets),
            )
            _require_text(output, "0 errors, 0 warnings, 0 notes")
            return output
    cpus = max(1, os.process_cpu_count() or DEFAULT_CPU_COUNT)
    command = (basedpyright, "--pythonpath", sys.executable, "--threads", str(cpus))
    output = _run(context, command)
    _require_text(output, "0 errors, 0 warnings, 0 notes")
    return output


def _pre_push_steps() -> tuple[Step, ...]:
    """Independent fast static and contract steps run together without short-circuiting."""
    return (
        Step("pre-push: ruff check", _pre_push_ruff_check, fast=True),
        Step("pre-push: ruff format", _pre_push_ruff_format, fast=True),
        Step("pre-push: type floor (basedpyright)", _pre_push_type_floor, fast=True),
        Step("pre-push: browser floor (biome)", _pre_push_biome, fast=True),
        Step("pre-push: browser floor (tsc)", _pre_push_tsc, fast=True),
        Step("pre-push: site scripts", _pre_push_site_scripts, fast=True),
        Step("pre-push: colour tokens", _pre_push_colour_tokens, fast=True),
        Step("pre-push: embedded JavaScript", _pre_push_embedded_js, fast=True),
        Step("pre-push: suite file shards", _pre_push_suite_files, fast=True),
        Step("pre-push: documentation", _pre_push_documentation, fast=True),
        Step("pre-push: release impact", _pre_push_release_impact, fast=True),
        Step(
            "pre-push: page budgets (news.html, changelog.html)",
            _pre_push_page_budgets,
            fast=True,
        ),
    )


def _lint_floor(context: Context) -> str:
    """Ruff alone, because it is the half that is instant and the half that caught a
    registry bug: the duplicated declared-consumer key behind one of D-369's CI
    failures was an `F601`. Measured under a second against basedpyright's 36.

    The other targets are the top-level workbench package and hand-written skill assets;
    BasedPyright reaches the same trees through its `include` list."""
    ruff = _required_tool(context, "ruff")
    targets = [
        ".",
        str(WORKBENCH_ROOT),
        *(str(path) for path in _handwritten_skill_directories()),
    ]
    config = str(PROJECT_ROOT / "pyproject.toml")
    return _commands(
        context,
        (
            (ruff, "check", "--config", config, *targets),
            (ruff, "format", "--check", "--config", config, *targets),
        ),
    )


#: The retained page scripts' Node tests, which `_browser_floor` runs beside the workbench's.
NODE_TEST_GLOB = "packing/tests/node/**/*.test.mjs"


def _browser_floor(context: Context) -> str:
    """Biome, the promise overlay, `tsc`, and Node tests over browser source.

    The counterpart to `_lint_floor` and `_type_floor`, and it exists for the same reason
    they do: until this ran, five thousand lines of published JavaScript had no checker at
    all, and the one bug that reached a rendered page came in through exactly that gap.

    `biome ci` rather than `biome check`: verify-only, never fixing, and
    `--error-on-warnings` because plain `ci` passes on warnings and this floor configures
    warning-severity rules. Fixing is `npm run lint:fix`, at a commit hook or by hand.

    The type gate is separate from the lint gate (floor rule 3). Legacy global programs
    remain separate, and page probes are split one program per probe group so one group's
    ambient declarations cannot hide a foreign dependency. The module-based workbench
    package has its own strict program.

    Node is not a `uv` dependency, so this asks for the pinned local binaries rather than
    anything on PATH. `npm ci` at the repository root is what puts them there.
    """
    biome = REPOSITORY_ROOT / "node_modules/.bin/biome"
    eslint = REPOSITORY_ROOT / "node_modules/.bin/eslint"
    tsc = REPOSITORY_ROOT / "node_modules/.bin/tsc"
    npm = _required_tool(context, "npm")
    node = _required_tool(context, "node")
    missing = [str(tool) for tool in (biome, eslint, tsc) if not tool.is_file()]
    if missing:
        raise StepFailureError(
            f"the browser floor's pinned tools are not installed: {missing}; "
            "run `npm ci` at the repository root"
        )
    type_programs = sorted(REPOSITORY_ROOT.glob("tsconfig*.json")) + sorted(
        WORKBENCH_ROOT.glob("tsconfig*.json")
    )
    base = REPOSITORY_ROOT / "tsconfig.base.json"
    return _commands(
        context,
        (
            (str(biome), "ci", "--error-on-warnings", "."),
            (
                str(eslint),
                # The whole repository, as Biome is given it. The config holds every owned
                # JavaScript file to the promise rules and ignores only what is not ours.
                # A directory list here had to grow with every new tree and repeatedly left
                # checked source outside the promise floor while the gate stayed green.
                ".",
                "--config",
                "packages/workbench/eslint.config.js",
                "--max-warnings",
                "0",
            ),
            *(
                (str(tsc), "-p", str(path.relative_to(REPOSITORY_ROOT)))
                for path in type_programs
                if path != base
            ),
            (npm, "run", "typecheck:packing-probes"),
            (npm, "test", "--workspace", "@squares/workbench"),
            # The retained page scripts' `node:test` files, found rather than listed so a
            # new one cannot sit outside the floor. The site tables' are the first.
            *(
                (node, "--test", *(str(path.relative_to(REPOSITORY_ROOT)) for path in tests))
                for tests in [sorted(REPOSITORY_ROOT.glob(NODE_TEST_GLOB))]
                if tests
            ),
        ),
        cwd=REPOSITORY_ROOT,
    )


def _browser_floor_liveness(context: Context) -> str:
    """Exercise the pinned browser tools on the frontend runner that installs them."""
    return _run(
        context,
        (
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            BROWSER_FLOOR_LIVENESS_TESTS,
        ),
    )


def _site_url_registry(context: Context) -> str:
    """Keep published addresses and semantic record identities append-only."""
    return _run(
        context,
        (sys.executable, "-m", "devtools.site_urls", "--check", "--history-ref", "origin/main"),
    )


def _site_layout_tests(context: Context) -> str:
    """Run layout in parallel, then forwarders and load budgets in serial processes.

    Forwarders start in a fresh process after the other functional workers exit. The
    four native-frontier timing cases follow in their existing serial command. All
    three require Chromium, retain every assertion, and share the original total
    subprocess timeout. This isolates execution; the earlier Playwright stall's exact
    cause remains unknown. Each phase that runs a minute dumps every stack through
    `stack_watchdog`, which does not end the process.
    """
    distribution = _xdist_distribution(context.jobs)
    loadfile = ("--dist=loadfile",) if distribution else ()
    common = (
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        *stack_watchdog(60),
    )
    commands = (
        (
            *common,
            *distribution,
            *loadfile,
            *(path for path in SITE_LAYOUT_TESTS if path != SITE_FORWARDER_TEST),
            "-k",
            f"not {SITE_LOAD_BUDGET_TEST.rpartition('::')[-1]}",
        ),
        (*common, "-n", "0", "-s", SITE_FORWARDER_TEST),
        (*common, "-n", "0", SITE_LOAD_BUDGET_TEST),
    )
    outputs: list[str] = []
    deadline = time.monotonic() + context.timeout_seconds
    with TemporaryDirectory(prefix="sqpack-site-renders-") as renders:
        run = uuid.uuid4().hex
        (Path(renders) / SITE_RENDER_MARKER).write_text(run, encoding="utf-8")
        for command, progress in zip(
            commands,
            (
                ("browser-functional", f"{SITE_FORWARDER_TEST}, {SITE_LOAD_BUDGET_TEST}"),
                ("browser-forwarders", "all other browser cases"),
                ("browser-load", "all other browser cases"),
            ),
            strict=True,
        ):
            environment = {REQUIRE_CHROMIUM: "1", SITE_RENDERS: renders, SITE_RENDERS_RUN: run}
            tail = None
            if progress[0] == "browser-forwarders":
                # Retain unanswered lifecycle RPCs even if the shared deadline kills pytest.
                environment.update({"DEBUGP": "1", "DEBUG": "pw:api"})
                tail = SITE_FORWARDER_OUTPUT_TAIL
            try:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise StepTimeoutError(
                        "site table layout in Chromium exhausted its "
                        f"{context.timeout_seconds:g}s subprocess budget"
                    )
                outputs.append(
                    _run(
                        context,
                        command,
                        timeout_seconds=remaining,
                        extra_environment=environment,
                        pytest_progress=progress,
                        output_tail=tail,
                    )
                )
            except StepFailureError as error:
                shared = _site_render_report(Path(renders))
                if outputs or shared:
                    raise type(error)("\n".join((*outputs, str(error), *shared))) from error
                raise
        outputs.extend(_site_render_report(Path(renders)))
    return "\n".join(output for output in outputs if output)


def _site_render_report(renders: Path) -> tuple[str, ...]:
    """What sharing renders did in one run of the browser step, from the tests' journal:
    how many renders were made and what they cost, how many times a process read one
    back instead, and how long processes waited on another's render. Nothing where no
    test asked for a render, and never a failure: this is a reading, not a check."""
    try:
        lines = (renders / SITE_RENDER_JOURNAL).read_text(encoding="utf-8").splitlines()
        events = [json.loads(line) for line in lines]
        made = [event for event in events if event["event"] == "rendered"]
        costliest = sorted(made, key=lambda event: -event["seconds"])[:3]
        return (
            f"site renders shared by the step's processes: {len(made)} rendered once in "
            f"{sum(event['seconds'] for event in made):.1f}s, read back "
            f"{len(events) - len(made)} times, {sum(event['waited'] for event in events):.1f}s "
            "waited on another process's render; costliest: "
            + ", ".join(f"{event['key']} {event['seconds']:.1f}s" for event in costliest),
        )
    except OSError, ValueError, KeyError, TypeError:
        return ()


def _browser_code_in_files(context: Context) -> str:
    """No JavaScript in a Python string, and every probe file is a used function.

    The half of the browser floor that is about Python. Biome and `tsc` can only hold code
    they can see, and JavaScript written as a Python string is code they cannot: the guard
    refuses it anywhere in the repository, under a ratchet allowlist that only shrinks, and
    the probe check proves the files that replace it are live. Both are plain Python plus
    one Node pass through the `nodejs-wheel-binaries` the dev group already installs, so
    neither needs the npm toolchain and both run in the edit tier.
    """
    return _commands(
        context,
        (
            # `--since origin/main` adds the half of the ratchet the YAML's "Entries only
            # ever leave" used to assert without checking: no entry main does not have, and
            # no count above main's (#175 R2). A revision with no policy file -- anything
            # before the guard landed -- is reported and not compared, so this is a note
            # rather than a failure in a checkout that has not fetched main.
            (sys.executable, "-m", "devtools.check_no_embedded_js", "--since", "origin/main"),
            (sys.executable, "-m", "devtools.check_probes"),
        ),
    )


def _integrity_ceremony(context: Context) -> str:
    """Digest checks of the repository against itself only ever leave (OR-16).

    A module hashing its own source, or an `==` on a digest, is counted in every tracked
    Python file outside the allowlist of named boundaries in
    `devtools/integrity-ceremony.yaml`, and each file's count is held to a baseline that
    only falls. The audit of 2026-10-03 found the pattern re-added on four dates after
    OR-16 was written, each time charging a re-run of retained work, so it has a count
    and the count has a gate. Cheap, and in the edit tier: a digest check of our own
    files is refused at the keyboard, not in review.
    """
    output = _module(context, "devtools.check_integrity_ceremony")
    _require_text(output, "none above the baseline")
    return output


def _workbench_frontend(context: Context) -> str:
    """Check the probe files, then build once and exercise the page in Chromium.

    The probe check goes first because it needs no browser and takes a second or two: a
    probe that does not parse, is not a function, or is named with no file behind it fails
    here rather than at the far end of the browser run. It was run by no gate until the
    #160 review (D13). It is now `devtools.check_probes`, which covers every probe tree in
    the repository without a hand-kept list of callers; the `browser code lives in files`
    step runs it too, so the edit tier sees it, and this run keeps the frontend job's own
    early failure.

    The Motion Lab pages run here too, because this is the job with Chromium: four seconds
    for both labs, and until think-6o9n nothing loaded them in a browser at all.
    """
    # On the four-CPU frontend runner two outer gate slots leave room for two
    # isolated browser owners plus the source floor. Smaller or busier topologies
    # keep the serial route. Same-host control/candidate: 67.33s / 49.61s (think-sewp).
    browser_workers = min(2, max(1, (os.process_cpu_count() or 1) - context.jobs))
    return _commands(
        context,
        (
            (sys.executable, "-m", "devtools.check_probes"),
            (
                sys.executable,
                "-m",
                "workbench_tools.check_frontend",
                "--workers",
                str(browser_workers),
            ),
            (
                sys.executable,
                "-m",
                "devtools.check_motion_lab_pages",
                "--golden",
                "tests/golden/motion-lab-pages.json",
            ),
        ),
    )


def _type_floor(context: Context) -> str:
    """BasedPyright over the project, threaded across the cpus the selection leaves free.

    It is one process outer `--jobs` cannot divide, so the pull request runs it alone at
    `--jobs 1`, and single-threaded it left three of the runner's four cpus idle. Its hosted
    wall read 64 to 112 s on PR 307 as the n17 kernel grew, and 111.93 s in run
    37012208677 failed the tier's 111 s ceiling with zero findings. `--threads` divides
    the check inside the step, sized by the behavioural lane's rule (`_pytest_workers`,
    `cpus - jobs + 1`), so beside other steps it stays at one thread and total
    concurrency stays near the cpu count.
    """
    basedpyright = _required_tool(context, "basedpyright")
    threads = _pytest_workers(context.jobs)
    command = (basedpyright, "--pythonpath", sys.executable)
    if threads > 1:
        command += ("--threads", str(threads))
    output = _commands(context, (command,))
    _require_text(output, "0 errors, 0 warnings, 0 notes")
    return output


def _basin_atlas(context: Context) -> str:
    return _module(context, "devtools.check_atlas")


def _basin_event_archives(results: Path) -> list[Path]:
    """Discover retained event journals by their versioned record contract."""
    archives: list[Path] = []
    for path in sorted(results.glob("*.jsonl")):
        first_line = next(
            (line for line in path.read_text().splitlines() if line.strip()), None
        )
        if first_line is None:
            continue
        try:
            first_record = json.loads(first_line)
        except json.JSONDecodeError as error:
            message = f"cannot classify malformed result archive {path}"
            raise StepFailureError(message) from error
        contract = first_record.get("contract") if isinstance(first_record, dict) else None
        if isinstance(contract, str) and contract.startswith(BASIN_EVENT_CONTRACT_PREFIX):
            archives.append(path)
    return archives


def _basin_events(context: Context) -> str:
    module = "cases.campaign_smoke.basin_events"
    archives = _basin_event_archives(PROJECT_ROOT / RESULTS)
    if not archives:
        raise StepFailureError(f"no basin-event archives found below {RESULTS}")
    outputs = [_module(context, module, "--selftest")]
    outputs.extend(
        _module(context, module, "replay", str(archive.relative_to(PROJECT_ROOT)))
        for archive in archives
    )
    return "\n".join(outputs)


def _historical_regressions(context: Context) -> str:
    return _module(context, "devtools.check_regressions")


def _small_n(context: Context) -> str:
    commands = (
        (
            sys.executable,
            "-m",
            "cases.small_n.optimal_moduli",
            "--n",
            "3",
            "--replay",
            str(RESULTS / "exp-014-h-032-n3-optimal-moduli.json"),
            "--check-svg",
            "atlas/n-003-optimal-moduli.svg",
        ),
        (
            sys.executable,
            "-m",
            "cases.small_n.optimal_moduli",
            "--n",
            "4",
            "--replay",
            str(RESULTS / "exp-015-h-032-n4-optimal-moduli.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.small_n.terminal_components",
            "--replay",
            str(RESULTS / "exp-032-h-021-terminal-component-controls.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.n5.equal_side_face",
            "--replay",
            str(RESULTS / "exp-033-h-023-n5-equal-side-face.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.n5.angle_sheet",
            "--replay",
            str(RESULTS / "exp-034-h-023-n5-angle-sheet.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.n5.tangent_cones",
            "--replay",
            str(RESULTS / "exp-035-h-023-n5-tangent-cones.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.n5.second_order_obstruction",
            "--replay",
            str(RESULTS / "exp-036-h-023-n5-second-order-obstruction.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.n5.tangent_inventory",
            "--replay",
            str(RESULTS / "exp-038-h-023-n5-tangent-inventory.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.n5.fixed_angle_polytope",
            "--replay",
            str(RESULTS / "exp-039-h-023-n5-fixed-angle-polytope.json"),
        ),
        (
            sys.executable,
            "-m",
            "cases.n5.rotating_release_paths",
            "--replay",
            str(RESULTS / "exp-042-h-023-n5-endpoint-aware-rotating-paths.json"),
        ),
    )
    return _commands(context, commands)


def _svg_rendering(context: Context) -> str:
    output = _module(context, "devtools.check_svg_rendering", "--check")
    _require_text(output, "SVG RENDERING CHECKS PASSED")
    return output


def _known_best_atlas(context: Context) -> str:
    """The atlas's record layer, plus a sampled rebuild standing in for the whole one.

    `_commands` runs its list in one process after another, so a step is only as
    schedulable as its longest member and the gate's `--jobs` pool cannot see inside it.
    That argument split the chunk census out of this step on 2026-09-06, and it split the
    whole rebuild out on 2026-09-07 at a seam the same measurement found. At `n=1..324`,
    on an idle ten-cpu box at this job's own `--jobs 4 --inner-jobs 2`, the step was
    703.28s of which `build_known_best_atlas --check` was 691.19s -- 98.3 per cent -- and
    the other seven subcommands were 12.09s between them. Five of those seven are pinned
    at `CALIBRATION_CORPUS` by `D4` and cannot grow with the corpus at all.

    So the seven stay here and the rebuild leaves, and what replaces it is `--sample`
    rather than nothing: the whole record layer re-derived, and a fixed recorded slice of
    the cases rebuilt byte for byte. Exact run 35123561888 later measured the sample at
    113.69s and the seven independent record checks at 16.30s after it. They now run as
    two command groups under this same step, so the record tail fits beneath the sample
    without changing the tier or moving a check. `known-best atlas rebuild` on
    the deferred surface is the rest, and `benchmarks/gate-cost-at-324/` retains the
    earlier readings.

    The sample also holds the two composites to their own records, rebuilding neither
    (`build_known_best_atlas.composite_findings`): each states the data commit it was
    drawn from, so a re-pin leaves it right and no data commit redraws eight binaries,
    while a composite drawn for an earlier version fails here until it is redrawn. A
    composite that trails the pin has its trailing cards printed and passes
    (`sqpack.release`, rule 5).
    """
    output = _command_groups(
        context,
        (
            (
                (
                    sys.executable,
                    "-m",
                    "devtools.build_known_best_atlas",
                    "--check",
                    "--sample",
                ),
            ),
            (
                (
                    sys.executable,
                    "-m",
                    "devtools.build_composite_figure_data",
                    "--check",
                ),
                # The stage's citation lines, drawn from the same register as the record
                # above, so a register change that leaves them stale fails here with it.
                (sys.executable, "-m", "devtools.build_bound_citations", "--check"),
                (sys.executable, "-m", "devtools.render_composite_pdf", "--check"),
                (
                    sys.executable,
                    "-m",
                    "devtools.render_known_best_contact_overlays",
                    "--check",
                ),
                (
                    sys.executable,
                    "-m",
                    "devtools.profile_known_best_chunks",
                    "--check",
                ),
                (
                    sys.executable,
                    "-m",
                    "devtools.price_contact_enumeration",
                    "--check",
                ),
                (
                    sys.executable,
                    "-m",
                    "devtools.generate_contact_full_cell_control",
                    "--check",
                ),
                (
                    sys.executable,
                    "-m",
                    "devtools.generate_contact_structures",
                    "--check",
                ),
            ),
        ),
    )
    _require_text(
        output,
        f"known-best atlas sample check passed: {len(SAMPLED_ATLAS_CASES)} of "
        f"{KNOWN_BEST_CORPUS.count} cases rebuilt (every {ATLAS_SAMPLE_STRIDE}th from "
        f"n={KNOWN_BEST_CORPUS.first_n}), {KNOWN_BEST_CORPUS.count} manifest entries, "
        f"sources, links, and {len(KNOWN_BEST_COMPOSITES)} composite"
        f"{'' if len(KNOWN_BEST_COMPOSITES) == 1 else 's'}",
        # Five strata and thirty-eight non-grid cases are calibration facts, not corpus
        # facts: `D4` pins both layers at CALIBRATION_CORPUS, so neither moves when the
        # atlas widens. They stay literal because the numbers are findings about the
        # inspected hundred rather than counts of it. The non-grid cases were 36 until
        # lane L170 (think-i8y9) adopted jazivxt's packing at 90 (T-303) on 15 November
        # 2026, moving 90 off the grid inside the hundred, and 37 until the adoption of 27
        # December 2026 (think-307l) moved 72 off it for Ender Bailey's packing (T-532).
        "known-best contact overlay check passed: 5 house-rendered calibration strata",
        "known-best chunk evidence profile check passed: 38 non-grid calibration cases",
        "bound citations check passed",
        "contact enumeration pricing check passed",
        "contact full-cell control check passed",
        "contact structures check passed",
    )
    return output


def _known_best_atlas_rebuild(context: Context) -> str:
    """The whole atlas, re-derived from its sources and compared byte for byte.

    Deferred rather than dropped, and the measurement is on
    `test_the_pull_request_surface_defers_only_what_was_measured`: 691.19s at `n=1..324`
    against a 210s ceiling on the job that used to carry it. What a pull request runs
    instead is `known-best atlas records and sample`, which is the complement of this
    step and not a sample of it -- every record comparison, and a recorded slice of the
    per-case geometry this one re-derives whole.

    Each composite is redrawn from the rebuilt corpus under its own record. While it
    shows the pinned data the retained bytes must be that drawing; once the pin has
    moved on, the parts that differ are printed and fail nothing until the next version.
    """
    output = _module(context, "devtools.build_known_best_atlas", "--check")
    _require_text(
        output,
        f"known-best atlas check passed: {KNOWN_BEST_CORPUS.count} sources/plans, "
        f"witnesses, renders, {len(KNOWN_BEST_COMPOSITES)} composite"
        f"{'' if len(KNOWN_BEST_COMPOSITES) == 1 else 's'}, and links",
    )
    return output


def _known_best_chunk_census(context: Context) -> str:
    """Re-derive the committed chunk census using its serial default."""
    output = _module(context, "devtools.census_known_best_chunks", "--check")
    # A calibration count, not a corpus one: `D4` holds the census at CALIBRATION_CORPUS
    # while the atlas widens, and this reads the same constant the census prints from.
    _require_text(
        output,
        "chunk census check passed: components, contacts, and bounded lattice partitions "
        f"for {CALIBRATION_CORPUS.count} records",
    )
    return output


def _known_best_family_and_shade_censuses(context: Context) -> str:
    """Re-derive X-049's two descriptive censuses of the n=1..324 atlas.

    Both read every known-best witness and compare their retained JSON byte for byte: the
    family census (sides, offsets, L chains, closed forms, symmetry) and the contact-shade
    census (why axis-aligned squares render light, against the committed renderings).
    Neither emits a verdict; the check is that the published numbers still follow from
    the record.
    """
    families = _module(context, "devtools.classify_known_best_families", "--check")
    _require_text(families, f"family census check passed: {KNOWN_BEST_CORPUS.count} records")
    shades = _module(context, "devtools.census_atlas_contact_shades", "--check")
    _require_text(
        shades, f"contact-shade census check passed: {KNOWN_BEST_CORPUS.count} records"
    )
    return f"{families.rstrip()}\n{shades}"


def _prospective_source_map(context: Context) -> str:
    """The audited source map for the prospective range, whose size it declares itself."""
    output = _module(context, "devtools.map_prospective_sources", "--check")
    # 224 is the prospective range's own size, not the known-best corpus's, so it is read
    # from the artifact the step checks rather than derived from KNOWN_BEST_CORPUS. Under
    # `D3` the known-best register supersedes this seed as it widens; the count stays a
    # property of the map either way.
    availability = json.loads(
        (PROJECT_ROOT / "atlas/prospective/source-availability-101-324.json").read_text(
            encoding="utf-8"
        )
    )["availability"]
    cases = int(availability["range"]["count"])
    _require_text(
        output, f"prospective source map check passed: {cases} cases, availability and SVG"
    )
    return output


def _prospective_atlas(context: Context) -> str:
    """Re-derive the prospective seed using its serial default."""
    output = _module(context, "devtools.build_prospective_atlas", "--check")
    # Read from the seed rather than pinned: how many of the 224 prospective cases carry
    # retained geometry is a property of that collection, and it moves as the acquisition
    # pass runs, independently of KNOWN_BEST_CORPUS.
    seed = json.loads(
        (PROJECT_ROOT / "atlas/prospective/manifest.json").read_text(encoding="utf-8")
    )["atlas_seed"]
    retained = len(seed["entries"])
    _require_text(
        output,
        f"prospective atlas seed check passed: {retained} witnesses and "
        f"{retained} house renderings",
    )
    return output


def _frontier_rigidity(context: Context) -> str:
    """Every rigidity block still follows from the screen and the tiling argument.

    The counts are asserted because they are the finding: 84 records are NOT rigid on a
    replayable certificate, ten are rigid by an exact tiling with no slack, and four are
    assessed and unsettled. Three of the four are now derived from the corpus rather than
    written out, for the reason given at the derivation below; only the unsettled count is
    still a literal. `undetermined` is a result and is not the same as the field
    being null.

    Two records are excluded here because a stronger first-party argument owns them, and
    the exclusion is keyed on the evidence id rather than on a list of n: n=11 from the
    tangent-cone work, and n=5 from `X-007`'s exact first- and second-order certificates.
    n=5 left the assessed bucket while still *reading* `undetermined` -- second-order
    rigidity is not local rigidity -- which is why both numbers here moved by one at once;
    it reads `locally-rigid` since 2026-09-03 (`T-014`), and because the exclusion is by
    evidence id rather than by property, the counts below did not move again with it.

    n=40 moved the same way on 2026-08-30 and for the opposite finding. It is
    infinitesimally *flexible* over `Q(sqrt 2)`, with seven retained directions each refused
    at second order; the property still reads `undetermined` because an infinitesimal flex
    is not a motion and `not-rigid` would assert one. So the counts moved by one again, and
    a record can leave the assessed bucket for having a stronger argument in either
    direction.
    """
    output = _module(context, "devtools.assess_frontier_rigidity", "--check")
    _require_text(output, "frontier rigidity check passed")
    review = _module(context, "devtools.assess_frontier_rigidity", "--review")
    # Three of the four numbers follow the corpus and are derived from it. The tilings are
    # the perfect squares of KNOWN_BEST_CORPUS -- ten at n=1..100, eighteen at n=1..324 --
    # and what is left after the tilings and the three stronger arguments is the screen's
    # own split. Only that split's smaller half is a finding rather than a count, so only
    # it is pinned; think-93on re-argues it when the corpus grows.
    stronger = (5, 11, 17, 28, 40)
    tilings = sum(1 for n in KNOWN_BEST_CORPUS.numbers if math.isqrt(n) ** 2 == n)
    # Undetermined is the screen's excluded records (whose geometry is too coarse to
    # read contacts from) plus n=28, the one screened record the screen misses that no
    # stronger argument has taken; both lists are per-corpus tripwires (think-93on).
    undetermined = len(SCREEN_EXCLUDED[KNOWN_BEST_CORPUS.label]) + len(UNDETERMINED_BY_MISS)
    not_rigid = KNOWN_BEST_CORPUS.count - len(stronger) - tilings - undetermined
    parts = [f"{tilings} locally-rigid", f"{not_rigid} not-rigid"]
    if undetermined:
        parts.append(f"{undetermined} undetermined")
    parts.append(f"{len(stronger)} left to a stronger argument")
    _require_text(review, "assessed: " + ", ".join(parts))
    _require_text(review, f"left to a stronger argument: n = {list(stronger)}")
    return output + review


def _translation_escape_screen(context: Context) -> str:
    """The single-square translation screen, rebuilt from the witnesses every run.

    The current corpus findings and exclusion list are pinned below and must agree
    with the replay. A miss is not rigidity, so nothing here may be restated as one.
    """
    output = _module(context, "devtools.screen_translation_escape", "--check")
    _require_text(output, f"translation escape screen check passed: {_screen_findings()}")
    return output


def _screen_findings() -> str:
    """The screen's corpus findings, as the tool prints them.

    The screened count is a corpus fact and scales: the whole of KNOWN_BEST_CORPUS less
    the records the shape-residual limit throws out. The four pose measurements after
    it stay pinned as tripwires -- think-93on re-argues them, and the exclusion list
    with them, when the corpus grows or its poses change. Shared by the whole screen and its
    sampled stand-in, because the findings are read out of the retained document either
    way and a second copy of this string is a second thing to forget to update.
    """
    excluded = SCREEN_EXCLUDED[KNOWN_BEST_CORPUS.label]
    separating, separating_squares, translating, translating_squares = SCREEN_FINDINGS[
        KNOWN_BEST_CORPUS.label
    ]
    screened = KNOWN_BEST_CORPUS.count - len(excluded)
    return (
        f"{screened} records screened, "
        f"{separating} with a square that separates ({separating_squares} squares), "
        f"{translating} with a square that translates at all ({translating_squares} squares), "
        f"excluded: {', '.join(excluded) or 'none'}"
    )


def _translation_escape_sample(context: Context) -> str:
    """The retained screen rebuilt from its own records, plus a replayed sample.

    Deferring the whole re-screen is argued on
    `test_the_pull_request_surface_defers_only_what_was_measured`: 766.26s at `n=1..324`
    against a 210s ceiling, and within 134s of the then-shared 900s subprocess timeout.
    The whole screen now declares `SCREEN_BUDGET_SECONDS` after exceeding that
    cap on CI. What stays here is everything that is not per-record
    geometry -- the aggregate against its own cases, the method block, the schema, the
    per-certificate claims -- and a fixed recorded slice of the records replayed in full.

    The corpus findings stay on the pull-request surface with it. They are read out of
    the retained document, which this step rebuilds from its own records, so a screen
    edited to a different answer fails here rather than waiting for the deep gate.
    """
    output = _module(context, "devtools.screen_translation_escape", "--check", "--sample")
    _require_text(
        output,
        f"translation escape screen sample check passed: {len(SAMPLED_SCREEN_RECORDS)} of "
        f"{KNOWN_BEST_CORPUS.count} records replayed (every {SCREEN_SAMPLE_STRIDE}th "
        f"from n={KNOWN_BEST_CORPUS.first_n})",
        f"retained screen: {_screen_findings()}",
    )
    return output


def _contact_scaffold_atlas(context: Context) -> str:
    output = _module(context, "devtools.build_contact_scaffold_atlas", "--check")
    _require_text(
        output,
        "contact scaffold atlas check passed: 21 topologies, 11013 abstract orbits",
    )
    return output


def _negative_controls(context: Context) -> str:
    workers = min(NEGATIVE_CONTROL_WORKERS, context.inner_jobs)
    return _module(
        context,
        "devtools.run_negative_controls",
        "devtools/controls.yaml",
        "-j",
        str(workers),
    )


def _independent_lp(context: Context) -> str:
    output = _module(context, "cases.trump11.independent_lp_cell")
    _require_text(output, "23 variables, 1056 constraints", "ALL CHECKS PASSED")
    return output


#: The records whose deferrals each name the bead that owns them (`check_bead_tree`).
#: `default_drawings.py` declares the regularization record's: the counts it allows
#: pending, its exemptions and the runs its decisions still owe (review A2 of #636).
#: `select_houses.py` declares the house adoptions staged to a later pull request.
DEFERRAL_RECORDS = (
    "packing/frontier/source-coverage.yaml",
    "packing/campaign/result-requests.yaml",
    "packing/campaign/intake-watch.yaml",
    "packing/devtools/default_drawings.py",
    "packing/devtools/select_houses.py",
)


def _bead_tree(context: Context) -> str:
    """The bead tree's invariants, and a dead deferral only where the change made one.

    Whether a deferral's bead is open is read from the bead store, which a full-history
    checkout fetches as `origin/tbd-sync` and which changes with no tracked change. So a
    dead deferral fails only a change that touches a record declaring deferrals, the
    change against `origin/main` as `changed_paths` reads it, and is a warning anywhere
    else: closing a bead a record names must not turn every pull request and `main` red.
    A checkout where `origin/main` does not resolve cannot say what changed, and fails it.
    """
    try:
        touched = set(changed_paths("origin/main")).intersection(DEFERRAL_RECORDS)
    except UsageError:
        touched = set(DEFERRAL_RECORDS)
    arguments = () if touched else ("--warn-dead-deferrals",)
    output = _module(context, "devtools.check_bead_tree", *arguments)
    if output.startswith("SKIP"):
        raise StepSkippedError("no bead store is reachable", output=output)
    return output


def _golden_basins(context: Context) -> str:
    arguments = ("--deep",) if context.deep else ()
    output = _module(context, "devtools.check_golden_basins", *arguments)
    if not context.deep:
        output += "\n  (fast path; `packing-validate --deep` rebuilds and compares the map)"
    return output


def _canonical_identity(context: Context) -> str:
    return _module(context, "devtools.check_canonical")


def _schemas(context: Context) -> str:
    return _commands(
        context,
        (
            (sys.executable, "-m", "devtools.validate_schemas"),
            (sys.executable, "-m", "devtools.check_source_coverage"),
        ),
    )


def _derivation(context: Context) -> str:
    output = _module(context, "cases.trump11.derive_field")
    _require_text(output, "matches cases.trump11.packing.U_MIN_POLY: True")
    return output


def _engine_path(context: Context) -> Path:
    """Resolve the runtime artifact from cargo's configured build directory."""
    configured = context.environment.get("CARGO_TARGET_DIR")
    if configured is None:
        return ENGINE
    target = Path(configured)
    if not target.is_absolute():
        target = PROJECT_ROOT / "sqsearch" / target
    return target / "release" / "sqsearch"


def _search_engine(context: Context) -> str:
    engine = _engine_path(context)
    if not engine.is_file():
        raise StepSkippedError("sqsearch binary is absent")
    output = _run(context, (str(engine), "--selftest"))
    _require_text(output, "SELFTEST PASSED")
    if "FAIL" in output:
        raise StepFailureError(output)
    return output


def _rust_quality(context: Context) -> str:
    cargo = shutil.which("cargo", path=context.environment.get("PATH"))
    if cargo is None:
        raise StepFailureError("Rust quality gate requires cargo")
    # Keep the documentation floor on the same pinned toolchain as clippy. The
    # copied environment leaves concurrent validation steps untouched.
    environment = dict(context.environment)
    environment["RUSTDOCFLAGS"] = f"{environment.get('RUSTDOCFLAGS', '')} -D warnings".strip()
    output = _commands(
        # Warm 1.60s / first run 8.85s on the pinned toolchain (think-k8hl).
        # The per-child ceiling leaves cold compiler headroom without a hung gate.
        replace(
            context, environment=environment, timeout_seconds=min(context.timeout_seconds, 120)
        ),
        (
            (
                cargo,
                "clippy",
                "--locked",
                "--release",
                "--all-targets",
                "--quiet",
                "--",
                "-D",
                "warnings",
            ),
            (cargo, "fmt", "--all", "--check"),
            (cargo, "test", "--locked", "--all-targets", "--quiet"),
            (cargo, "doc", "--locked", "--no-deps", "--quiet"),
            (sys.executable, str(PROJECT_ROOT / "devtools" / "check_rust_floor.py")),
        ),
        cwd=PROJECT_ROOT / "sqsearch",
    )
    if not sum(int(count) for count in re.findall(r"test result: ok\. (\d+) passed", output)):
        raise StepFailureError("Rust quality gate ran no passing Rust tests")
    return (
        f"{output}\n  clippy and rustdoc clean at warnings-as-errors; "
        "rustfmt clean; Rust tests passed"
    ).strip()


def _rust_n17_bb_native(context: Context) -> str:
    """Build the optional native pilot and require its differential tests to run."""
    if shutil.which("cargo", path=context.environment.get("PATH")) is None:
        raise StepFailureError("n17 native gate requires cargo")
    crate = PROJECT_ROOT / "n17bb_native"
    target = Path(context.environment.get("CARGO_TARGET_DIR", "target"))
    if not target.is_absolute():
        target = crate / target
    native_dir = target / "python"
    environment = dict(context.environment)
    environment["N17BB_NATIVE_DIR"] = str(native_dir)
    environment["N17BB_NATIVE_REQUIRED"] = "1"
    child = replace(
        context, environment=environment, timeout_seconds=min(context.timeout_seconds, 240)
    )
    output = _module(child, "devtools.build_n17_bb_native", "--output-dir", str(native_dir))
    if not sum(int(count) for count in re.findall(r"test result: ok\. (\d+) passed", output)):
        raise StepFailureError("n17 native gate ran no passing Rust tests")
    tests = _run(
        child,
        (
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/test_n17_bb_native.py",
            "tests/test_n17_bb_native_edges.py",
        ),
    )
    if "skipped" in tests or not re.search(r"\b[1-9]\d* passed\b", tests):
        raise StepFailureError("n17 native gate requires passing, unskipped replay tests")
    return f"{output}\n{tests}"


def _rust_n17_kernel_verifier(context: Context) -> str:
    """Require the ordinary-U kernel's complete native controls and Rust floor."""
    cargo = shutil.which("cargo", path=context.environment.get("PATH"))
    if cargo is None:
        raise StepFailureError("n17 kernel verifier gate requires cargo")
    environment = dict(context.environment)
    environment["RUSTDOCFLAGS"] = f"{environment.get('RUSTDOCFLAGS', '')} -D warnings".strip()
    # This is a prospective warm per-command ceiling, not a measured runtime claim.
    # Hosted CI prepares cold dependencies separately under an explicit 600s ceiling.
    child = replace(
        context, environment=environment, timeout_seconds=min(context.timeout_seconds, 120)
    )
    output = _commands(
        child,
        (
            (cargo, "fmt", "--all", "--check"),
            (
                cargo,
                "clippy",
                "--locked",
                "--release",
                "--all-targets",
                "--quiet",
                "--",
                "-D",
                "warnings",
            ),
            (cargo, "doc", "--locked", "--release", "--no-deps", "--quiet"),
            (
                sys.executable,
                str(PROJECT_ROOT / "devtools/check_rust_floor.py"),
                "--crate",
                str(N17_KERNEL_CRATE),
            ),
        ),
        cwd=N17_KERNEL_CRATE,
    )
    tests = _run(
        child,
        (
            cargo,
            "test",
            "--locked",
            "--release",
            "--all-targets",
            "--quiet",
            "--",
            "--format",
            "pretty",
        ),
        cwd=N17_KERNEL_CRATE,
    )
    # Count cargo test itself, not other commands' output. Required receipt tests
    # must actually pass; the final integration target binds the compiled world.
    for name in (
        "receipt_publication_replaces_complete_json_and_cleans_staging",
        "receipt_publication_write_failure_preserves_old_file",
        "receipt_publication_rename_failure_preserves_old_file",
        "receipt_publication_refuses_directory_collision",
    ):
        if re.search(rf"^test tests::{name} \.\.\. ok$", tests, re.MULTILINE) is None:
            raise StepFailureError(f"n17 kernel verifier gate requires passing {name}")
    counts = [int(count) for count in re.findall(r"test result: ok\. (\d+) passed", tests)]
    if len(counts) < 2 or counts[0] < 22 or counts[-1] < 1:
        raise StepFailureError(
            "n17 kernel verifier gate requires 22 unit controls and world control"
        )
    if re.search(r"\b[1-9]\d* (?:ignored|filtered out)\b", tests):
        raise StepFailureError("n17 kernel verifier gate refuses omitted native controls")
    return (
        f"{output}\n{tests}\n  ordinary-U native controls and Rust floor passed; "
        "no centered-mode or census adoption claim"
    ).strip()


def _rust_measure_verifier(context: Context) -> str:
    """Lint, test and build the clean-room measure verifier, then hold it to the exact
    oracle and the mutation controls (`devtools.check_sqverify_fast --quick`).

    The tests build under the crate's `gate-test` profile, release optimisation without
    fat LTO: under `--release` they cost two fat-LTO links of their own beside the
    binary's, and on run 37098372802 the step was 84.4s of a 168.3s checks tier."""
    cargo = shutil.which("cargo", path=context.environment.get("PATH"))
    if cargo is None:
        raise StepFailureError("measure verifier gate requires cargo")
    environment = dict(context.environment)
    environment["RUSTDOCFLAGS"] = f"{environment.get('RUSTDOCFLAGS', '')} -D warnings".strip()
    child = replace(
        context, environment=environment, timeout_seconds=min(context.timeout_seconds, 240)
    )
    output = _commands(
        child,
        (
            (cargo, "fmt", "--all", "--check"),
            (cargo, "clippy", "--locked", "--release", "--all-targets", "--", "-D", "warnings"),
            (cargo, "test", "--locked", "--profile", "gate-test", "--all-targets", "--quiet"),
            (cargo, "doc", "--locked", "--no-deps", "--quiet"),
            (cargo, "build", "--locked", "--release", "--quiet"),
        ),
        cwd=MEASURE_VERIFIER_CRATE,
    )
    if not sum(int(count) for count in re.findall(r"test result: ok\. (\d+) passed", output)):
        raise StepFailureError("measure verifier gate ran no passing Rust tests")
    target = Path(environment.get("CARGO_TARGET_DIR", "target"))
    if not target.is_absolute():
        target = MEASURE_VERIFIER_CRATE / target
    binary = target / "release/sqverify-fast"
    checks = _run(
        child,
        (
            sys.executable,
            "-m",
            "devtools.check_sqverify_fast",
            "--binary",
            str(binary),
            "--quick",
        ),
    )
    _require_text(checks, "SQVERIFY-FAST CHECKS PASSED")
    return f"{output}\n{checks}"


def _rust_measure_verifier_full(context: Context) -> str:
    """Build the measure verifier and hold it to every oracle comparison and control
    `devtools.check_sqverify_fast` has, the ones `--quick` leaves out included.

    The quick run is the pull request's; this is the rest of it, deferred on its cost:
    72.8 s on an idle four-cpu box against about 22 s for the quick set, 56.6 s of it the
    mixed certificates' exact differentials and near-threshold controls, and single
    threaded throughout, so it would be the longest unit of the measure verifier's job.
    """
    cargo = shutil.which("cargo", path=context.environment.get("PATH"))
    if cargo is None:
        raise StepFailureError("measure verifier full controls require cargo")
    child = replace(context, timeout_seconds=min(context.timeout_seconds, 600))
    output = _commands(
        child,
        ((cargo, "build", "--locked", "--release", "--quiet"),),
        cwd=MEASURE_VERIFIER_CRATE,
    )
    target = Path(context.environment.get("CARGO_TARGET_DIR", "target"))
    if not target.is_absolute():
        target = MEASURE_VERIFIER_CRATE / target
    checks = _run(
        child,
        (
            sys.executable,
            "-m",
            "devtools.check_sqverify_fast",
            "--binary",
            str(target / "release/sqverify-fast"),
        ),
    )
    _require_text(checks, "SQVERIFY-FAST CHECKS PASSED")
    return f"{output}\n{checks}"


def _rust_exact_geometry(context: Context) -> str:
    """Check the diagnostic exact batch kernel against the Python area oracle."""
    cargo = shutil.which("cargo", path=context.environment.get("PATH"))
    if cargo is None:
        raise StepFailureError("exact Rust geometry gate requires cargo")
    environment = dict(context.environment)
    environment["RUSTDOCFLAGS"] = f"{environment.get('RUSTDOCFLAGS', '')} -D warnings".strip()
    child = replace(
        context, environment=environment, timeout_seconds=min(context.timeout_seconds, 120)
    )
    output = _commands(
        child,
        (
            (cargo, "fmt", "--all", "--check"),
            (cargo, "clippy", "--locked", "--release", "--all-targets", "--", "-D", "warnings"),
            (cargo, "test", "--locked", "--all-targets", "--quiet"),
            (
                cargo,
                "clippy",
                "--locked",
                "--all-targets",
                "--no-default-features",
                "--features",
                "experimental-normalized-mul",
                "--",
                "-D",
                "warnings",
            ),
            (
                cargo,
                "test",
                "--locked",
                "--all-targets",
                "--no-default-features",
                "--features",
                "experimental-normalized-mul",
                "--quiet",
            ),
            (
                cargo,
                "clippy",
                "--locked",
                "--all-targets",
                "--no-default-features",
                "--features",
                "experimental-coprime-mul",
                "--",
                "-D",
                "warnings",
            ),
            (
                cargo,
                "test",
                "--locked",
                "--all-targets",
                "--no-default-features",
                "--features",
                "experimental-coprime-mul",
                "--quiet",
            ),
            (
                cargo,
                "clippy",
                "--locked",
                "--all-targets",
                "--no-default-features",
                "--",
                "-D",
                "warnings",
            ),
            (cargo, "test", "--locked", "--all-targets", "--no-default-features", "--quiet"),
            (
                cargo,
                "clippy",
                "--locked",
                "--all-targets",
                "--all-features",
                "--",
                "-D",
                "warnings",
            ),
            (cargo, "test", "--locked", "--all-targets", "--all-features", "--quiet"),
            (cargo, "doc", "--locked", "--no-deps", "--quiet"),
            (cargo, "build", "--locked", "--release", "--quiet"),
        ),
        cwd=EXACT_GEOMETRY_CRATE,
    )
    if not sum(int(count) for count in re.findall(r"test result: ok\. (\d+) passed", output)):
        raise StepFailureError("exact Rust geometry gate ran no passing Rust tests")
    target = Path(environment.get("CARGO_TARGET_DIR", "target"))
    if not target.is_absolute():
        target = EXACT_GEOMETRY_CRATE / target
    binary = target / "release/sqverify-exact"
    differential = _run(
        child,
        (
            sys.executable,
            "-m",
            "devtools.check_exact_rust_kernel",
            "--binary",
            str(binary),
        ),
    )
    _require_text(differential, "EXACT RUST GEOMETRY DIFFERENTIAL PASSED")
    return f"{output}\n{differential}"


def _trump_cones(context: Context) -> str:
    return _module(
        context,
        "cases.trump11.tangent_cones",
        "--replay",
        str(RESULTS / "exp-013-h-026-trump-tangent.json"),
    )


def _stromquist_repair(context: Context) -> str:
    return _module(
        context,
        "cases.stromquist.repaired_cover",
        "--replay",
        str(RESULTS / "exp-017-h-041-stromquist-repaired-figure14.json"),
    )


def _stromquist_rejection(context: Context) -> str:
    return _module(
        context,
        "cases.stromquist.printed_cover",
        "--replay",
        str(RESULTS / "exp-016-h-010-stromquist-printed-figure14.json"),
    )


def _exact_verification(context: Context) -> str:
    """The exact certificates, and a sampled stand-in for the grid replay among them.

    **The seventeen run concurrently, up to `_command_workers`.** They share no state --
    none reads another's output, and the only coupling is the order-independent substring
    check at the end -- and serially they were the floor under the `checks` job: 82.90s
    and 96.29s of hosted step time on runs 35127260063 and 35182460400, the longest step
    of that tier both times, in a queue whose wall was 94.65s and 96.35s. At `--checks
    --jobs 3` on four cpus this takes the two cpus the other slots leave, so the step's
    wall is bounded by its longest member and half the serial sum rather than by the whole
    sum. PR #185 measured this form once, on an earlier 48-step selection: 74.96s for this
    step in run 35050021006, where the soundness perimeter became the tier's longest unit
    instead. That is one reading on a different selection, not a record for this tier.

    Before that, `_commands` ran the list one process after another, so this step's wall
    was the sum of seventeen subcommands and the gate's `--jobs` pool could not see inside
    it. At `n=1..324` the step was 84.21s on an idle ten-cpu box (three readings, spread
    0.7 per cent) and 133.4s on CI, where it was 70.6 per cent of a `checks` job that ran
    189.09s against a 195s ceiling. One member grows with the corpus and it is the one
    that grew: `check_basic_bounds` at 34.81s of the 84.21s, against 3.58s when it arrived
    here under `D-370`.

    So the replay is sampled here and run whole on the deferred surface, as `exact
    rational grid replay`. `benchmarks/gate-cost-at-324/` retains the readings and
    `test_the_pull_request_surface_defers_only_what_was_measured` carries the argument.
    The other sixteen subcommands are fixed cases -- one rational control, one limit
    record, ten construction replays and four witness checks -- so none of them moves
    when the corpus widens. The largest is now `dilation_corollary` at 26.35s, which is
    where the next second on this step would have to come from.
    """
    output = _concurrent_commands(
        context,
        (
            (
                sys.executable,
                "-m",
                "devtools.generate_known_best_n011_rational_control",
                "--check",
            ),
            # T-022 is a limit theorem over the complete strict rational-dilation
            # family, not an endpoint certificate. Rebuild its proof record only after
            # replaying Conditions 1--5 from the frozen T-018 bytes. This stays in the
            # pull-request gate: otherwise a changed certificate could leave the promoted
            # endpoint looking current until the exhaustive lane happened to run.
            (
                sys.executable,
                "-m",
                "devtools.dilation_corollary",
                "cases/n11_fractional_certificate/certificate.json",
                "--source-name",
                "packing/cases/n11_fractional_certificate/certificate.json",
                "--check-limit-record",
                "cases/n11_fractional_certificate/t-022-dilation-limit-corollary.json",
            ),
            # The exact rational grid replay. It ran inside `soft-schema validation`
            # until D-370, where it was 3.58s of that step and where nobody would look
            # for exact geometry. Same cases, same predicate, same verdict; only the
            # step reporting it changed.
            #
            # `--sample` since 2026-09-07, and the corpus is why. Every case still has
            # its declared bound compared against the closed form -- that half is
            # 0.14s and stays whole -- and every ninth grid case is still replayed
            # exactly. What waits for the deep gate is the other eight ninths of the
            # per-case geometry, at 34.81s here and about 55s on CI.
            (sys.executable, "-m", "devtools.check_basic_bounds", "--sample"),
            (sys.executable, "-m", "cases.trump11.verify_exact"),
            (sys.executable, "-m", "cases.gobel5.verify_exact"),
            (sys.executable, "-m", "cases.gobel10.verify_exact"),
            # n=40 joined the exact cases on 2026-08-30. Its construction is Goebel's
            # published centred-diagonal-block family at a=3, b=4, and its replay also
            # checks agreement with the retained decimal witness to that witness's own
            # truncation, which is the only discrepancy there is.
            (sys.executable, "-m", "cases.gobel40.verify_exact"),
            # n=65 and n=89 joined the same day and by the same route. Goebel's family is
            # exactly the best known at n = 5, 40, 65 and 89; the first two already had
            # constructions, and building the other two took the general form of the rule
            # rather than any new mathematics. Their replay also identifies their retained
            # witnesses: agreement to 5e-33 is not something an independent optimisation
            # reaches, so those decimals are materialisations of this family.
            (sys.executable, "-m", "cases.gobel_family.verify_exact"),
            # n=82 joined on 2026-08-31, the first slice of BC-089's recognition block:
            # the family pose at (4,5) plus the one L DS7 states. Its replay checks the
            # witness's declared side (the exact value rounded up at 32 digits) but not
            # its layout, which matches none of the construction's dihedral images.
            (sys.executable, "-m", "cases.gobel82.verify_exact"),
            # The strip family joined the same day: n = 27, 38, 52, 67 and 84 at
            # a + 1 + sqrt(2)/2 for a = 4..8, with the diamond-count control refusing
            # one more at every size. Five more grid ceilings became exact sides.
            (sys.executable, "-m", "cases.gobel_strip.verify_exact"),
            # And the off-centre family, DS7 section 3's one sentence: n = 26 and 85 at
            # a + 3/2 + b/sqrt(2), with the column-count control refusing square 2a + 2.
            (sys.executable, "-m", "cases.gobel_offcentre.verify_exact"),
            # And the first witness lifts: n = 19 and 66 have published exact sides but
            # no published rule, and their retained decimals lift coordinate by
            # coordinate into Q(sqrt 2) at small height. The lift generates; exact_sign
            # decides.
            (sys.executable, "-m", "cases.lifted_q2.verify_exact"),
            # n = 18 and 86 lift the same way into Q(sqrt 7) -- the first exact
            # verification outside Q(sqrt 2) -- at the tilt DS7 names exactly.
            (sys.executable, "-m", "cases.lifted_q7.verify_exact"),
            (
                sys.executable,
                "-m",
                "sqpack.cli.witness",
                "verify",
                "witnesses/known-best-n011-rational-control.yaml",
            ),
            (
                sys.executable,
                "-m",
                "devtools.check_rational_witness_independent",
                "witnesses/known-best-n011-rational-control.yaml",
            ),
            (
                sys.executable,
                "-m",
                "sqpack.cli.witness",
                "verify",
                "witnesses/schadt-n029-2025-rational.yaml",
            ),
            (
                sys.executable,
                "-m",
                "devtools.check_rational_witness_independent",
                "witnesses/schadt-n029-2025-rational.yaml",
            ),
        ),
        workers=_command_workers(context.jobs),
    )
    _require_text(
        output,
        "known-best n=11 rational control check passed",
        # The sample's shape, from the shared constant rather than typed twice. The
        # replayed count itself is not asserted: how many cases claim `E-basic-grid-upper`
        # is a frontier fact that falls as constructions are found, while the 324 is the
        # corpus fact `frontier corpus` already pins.
        f"exact rational grid witnesses (every {GRID_SAMPLE_STRIDE}th grid case, from the "
        f"first) and checked basic bound instantiations for {KNOWN_BEST_CORPUS.count} cases",
        "VALID: 11 squares, 55 pairs tested",
        "14 separated with zero gap, 41 strictly",
        "20 corner coordinates exactly on the boundary",
        "P(s) == 0 for the published degree-8 polynomial: True",
        "s = 3.87708359002281417730789706010096",
        "VALID: 5 squares, 10 pairs tested",
        "VALID: 10 squares, 45 pairs tested",
        "VERIFIED\n  id: W-known-best-n011-rational",
        "VERIFIED: 11 squares, 55 pairs",
        "VERIFIED\n  id: W-schadt-n029-2025-decimal-rational",
        "VERIFIED: 29 squares, 406 pairs",
    )
    return output


def _exact_grid_replay(context: Context) -> str:
    """Every exact rational grid witness in the frontier, replayed in full.

    Deferred rather than dropped, and the measurement is on
    `test_the_pull_request_surface_defers_only_what_was_measured`: 34.81s at `n=1..324`
    inside a step that was 70.6 per cent of a `checks` job running 189.09s against a 195s
    ceiling. What a pull request runs instead is the sampled replay inside `exact
    verification`, which is the complement of this step and not a rerun of it -- every
    case's declared bound against its closed form, and every ninth grid case replayed
    exactly.

    The cost is quadratic in the corpus's last `n`, which is why this one moved and the
    sixteen fixed cases beside it did not: 2.75s at `n=1..100`, 12.65s at `n=1..200`,
    34.81s at `n=1..324`, all on the box `benchmarks/gate-cost-at-324/` names.
    """
    output = _module(context, "devtools.check_basic_bounds")
    _require_text(
        output,
        f"exact rational grid witnesses and checked basic bound instantiations for "
        f"{KNOWN_BEST_CORPUS.count} cases",
    )
    return output


def _finer_net_limit_record(context: Context, steps: int, record: str) -> str:
    """One of T-024's limit records, replayed from its source certificate in full.

    Each record is derived from a re-certification of the retained T-018 atoms on a
    finer direction net, and `--check-limit-record` replays all five source conditions
    over that net -- 721 or 1441 directions against the 181 of T-022's source -- before
    it re-derives the sharpened endpoint. That replay is why these two steps are off the
    pull-request surface: measured on this branch on 2026-09-09, on a loaded four-cpu
    host with `PACK_JOBS=1`, the 720-step check took 173s and the 1440-step check 352s,
    against a fast tier whose target is two to two and a half minutes. T-022's own check
    stays on the pull-request surface, where it was measured to fit. The two records are
    two steps rather than one so that neither waits on the other and each stays well
    inside the shared subprocess cap on the deep gate's serial schedule.

    What the pull request keeps is the half of the guard that is cheap:
    `test_every_case_page_binds_the_certificate_its_own_evidence_names` rehashes each
    record's source bytes and re-derives its supremum from the declared gap and shrink,
    so a changed certificate cannot leave the promoted endpoint looking current. What
    waits for the deep gate is the five-condition replay behind the record.
    """
    certificate = f"cases/n11_fractional_certificate/certificate-381-100-net{steps}.json"
    return _module(
        context,
        "devtools.dilation_corollary",
        certificate,
        "--source-name",
        f"packing/{certificate}",
        "--check-limit-record",
        f"cases/n11_fractional_certificate/{record}",
    )


def _finer_net_limit_record_720(context: Context) -> str:
    return _finer_net_limit_record(context, 720, "t-024-dilation-limit-corollary.json")


def _finer_net_limit_record_1440(context: Context) -> str:
    return _finer_net_limit_record(context, 1440, "t-024-net1440-dilation-limit-corollary.json")


def _threshold_limit_record(context: Context, steps: int, record: str) -> str:
    """One of T-026's limit records, replayed from its threshold source in full.

    The same guard as `_finer_net_limit_record` over the other kind of atom. Each record
    is derived from a re-certification of the retained T-025 threshold atoms on a finer
    direction net, and `--check-limit-record` replays all six source conditions -- 1, 1',
    2', 3, 4 and 5' -- by the threshold theorem's own exact event-cell sweep before it
    re-derives the sharpened endpoint. That sweep is why these two steps are off the
    pull-request surface, and it is dearer than the point one: measured on this branch on
    2026-09-09, on a four-cpu host with `PACK_JOBS=1`, the 720-step check took 618s and
    the 1440-step check 919s, against a fast tier whose target is two to two and a half
    minutes. The T-025 and T-026 claim documents now embed a separate standard-library
    reader. Its complete retained sweeps are exhaustive checks as well; they supplement
    rather than replace these repository replays.

    What the pull request keeps is the same cheap half:
    `test_every_case_page_binds_the_certificate_its_own_evidence_names` rehashes the
    record's source bytes and re-derives its supremum from the declared gap and shrink,
    for the `v3` threshold record as for the `v2` point one, so a changed certificate
    cannot leave the promoted endpoint looking current.
    """
    certificate = f"cases/n11_threshold_certificate/certificate-191-50-net{steps}.json"
    return _module(
        context,
        "devtools.dilation_corollary",
        certificate,
        "--source-name",
        f"packing/{certificate}",
        "--check-limit-record",
        f"cases/n11_threshold_certificate/{record}",
    )


def _threshold_limit_record_720(context: Context) -> str:
    return _threshold_limit_record(context, 720, "t-026-net720-dilation-limit-corollary.json")


def _threshold_limit_record_1440(context: Context) -> str:
    return _threshold_limit_record(context, 1440, "t-026-dilation-limit-corollary.json")


def _threshold_compression_admission(context: Context) -> str:
    """Replay Route S's cheap, target-blind admission contract."""
    output = _module(context, "devtools.admit_threshold_compression", "--check")
    _require_text(output, "Route S compression checkpoint check passed")
    return output


def _verifier_limits(context: Context) -> str:
    output = _module(context, "cases.trump11.verifier_limits")
    _require_text(output, "delta = 1e-100  REJECT", "tol=1e-09")
    if re.search(r"delta = 1e-[0-9]+ +accept", output):
        raise StepFailureError("the exact verifier accepted a perturbed packing")
    line = next((value for value in output.splitlines() if value.startswith("  tol=1e-09")), "")
    _require_text(line, "1e-12: accept")
    return output


def _frontier_corpus(context: Context) -> str:
    files = sorted_case_paths((PROJECT_ROOT / "frontier").glob("n-*.md"))
    if len(files) != KNOWN_BEST_CORPUS.count:
        raise StepFailureError(
            f"expected {KNOWN_BEST_CORPUS.count} frontier artifacts, found {len(files)}"
        )
    values: set[int] = set()
    formal_open = 0
    reported_open = 0
    nagamochi_count = 0
    for path in files:
        data = safe_load(path.read_text(encoding="utf-8").split("---\n")[1])
        softschema = data["softschema"]
        packing = data["packing"]
        if softschema != {
            "contract": "packing.squares:SquarePackingCase/v2",
            "schema": "square-packing-case.schema.yaml",
            "envelope": "packing",
            "status": "enforced",
        }:
            raise StepFailureError(
                f"unexpected softschema declaration: {path.relative_to(PROJECT_ROOT)}"
            )
        n = int(path.stem.split("-")[1])
        if n != packing["n"] or packing["status"] not in {"proved", "open"}:
            raise StepFailureError(
                f"inconsistent frontier identity: {path.relative_to(PROJECT_ROOT)}"
            )
        if packing["status"] == "open":
            formal_open += 1
            nagamochi_count += (
                "E-nagamochi-lower" in packing["verified_lower_bound"]["evidence"]
            )
        reported_open += packing["reported_status"] == "open"
        values.add(n)
    expected_values = set(KNOWN_BEST_CORPUS.numbers)
    if values != expected_values:
        missing = sorted(expected_values - values)
        extra = sorted(values - expected_values)
        raise StepFailureError(
            f"frontier n coverage drifted: missing {missing}, unexpected {extra}"
        )
    # 61 since 2026-08-31: the green17 certificate took over the verified lower
    # bounds at n = 17 and n = 18, so two open cases stopped citing Nagamochi.
    # 60 since 2026-09-03: the adopted Massaccesi certificate took over the verified
    # lower bound at n = 19 by monotonicity (T-016), so a third case stopped citing it.
    # 58 since 2026-09-04: T-020's certificate at 24/5 took n = 20 and n = 21 off the
    # closed form, the first bounds specific to either size. 40 since 2026-09-22: exact
    # and interval replays promoted 18 external-certificate cases. This constant is a
    # tripwire, not a derivation -- check_nagamochi_bounds reads the count from the
    # record; this line exists so the record cannot move without someone saying so.
    # Deliberately NOT derived from KNOWN_BEST_CORPUS: widening the corpus adds open
    # cases, and think-93on re-argues these three numbers rather than letting them float.
    expected_counts = FRONTIER_COUNTS[KNOWN_BEST_CORPUS.label]
    if (formal_open, reported_open, nagamochi_count) != expected_counts:
        raise StepFailureError(
            f"frontier corpus counts drifted: expected {expected_counts[0]} formal-open, "
            f"{expected_counts[1]} reported-open, and {expected_counts[2]} "
            f"Nagamochi-bounded; observed {formal_open}, {reported_open}, "
            f"and {nagamochi_count}"
        )

    kingbird = _module(
        context,
        "cases.kingbird29.verify_svg",
        "resources/papers/kingbird-square-29-provenance.svg",
    )
    result = json.loads(kingbird)
    if not (
        result["packing"]["valid"]
        and result["packing"]["n"] == 29
        and result["packing"]["pairs_tested"] == 406
        and result["orientation_class_count"] == 6
        and [item["count"] for item in result["orientation_classes"]] == [15, 1, 9, 1, 2, 1]
        and all(result["selftests"].values())
    ):
        raise StepFailureError("the Kingbird n=29 replay contract changed")
    total = KNOWN_BEST_CORPUS.count
    return (
        f"  {total} artifacts, n = {KNOWN_BEST_CORPUS.first_n}..{KNOWN_BEST_CORPUS.last_n}; "
        f"formal lane: {total - formal_open} proved, {formal_open} open\n"
        f"  reported lane: {total - reported_open} proved, {reported_open} open; "
        f"{nagamochi_count} formal-open cases use Nagamochi\n"
        "  n=29 source numerically checked: 29 squares, 406 pairs, six classes\n"
        "  named-source reconciliation is enforced by soft-schema validation"
    )


def _generated_tables(context: Context) -> str:
    return _commands(
        context,
        (
            (sys.executable, "-m", "devtools.render_research_tables", "--check"),
            (sys.executable, "-m", "devtools.render_certificate_reach", "--check"),
        ),
    )


def _strategy_catalogues(_context: Context) -> str:
    lines: list[str] = []
    for kind, field_name, expected in (("search", "outcome", 28), ("proof", "status", 30)):
        path = PROJECT_ROOT / "frontier" / f"{kind}-strategies.yaml"
        data = safe_load(path.read_text(encoding="utf-8"))
        strategies = data["strategies"]
        observed_kind = data.get("kind")
        if observed_kind != kind:
            raise StepFailureError(
                f"{kind} catalogue: expected kind {kind!r}, observed {observed_kind!r}"
            )
        declared_count = data.get("count")
        observed_count = len(strategies)
        if declared_count != observed_count or observed_count != expected:
            raise StepFailureError(
                f"{kind} catalogue: expected {expected} strategies; "
                f"declared {declared_count!r}, observed {observed_count} records"
            )
        observed_ids = [item["id"] for item in strategies]
        expected_ids = list(range(1, expected + 1))
        if observed_ids != expected_ids:
            raise StepFailureError(
                f"{kind} catalogue: expected ids {expected_ids}, observed {observed_ids}"
            )
        families = set(data["families"])
        for item in strategies:
            required = (item[field_name], item["name"], item["mechanism"], item["note"])
            if item["family"] not in families or not all(required):
                raise StepFailureError(f"{kind} #{item['id']}: invalid family or empty field")
        lines.append(
            f"  {kind}: {expected} strategies, {len(families)} families, all fields populated"
        )
    return "\n".join(lines)


def _defect_log(context: Context) -> str:
    return _commands(
        context,
        (
            (sys.executable, "-m", "devtools.render_defects", "--check"),
            (sys.executable, "-m", "devtools.check_generated_markdown"),
        ),
    )


_X027_MATH = (
    "packing/campaign/explorations/X-027-stromquist-fractional-and-structural-strategy.md",
    "docs/project/research/research-2026-09-10-x027-fractional-duality.md",
    "docs/project/research/research-2026-09-10-x027-structural-helpers.md",
    "docs/project/research/research-2026-09-10-x027-certificate-mechanisms.md",
)


def _x027_math(context: Context) -> str:
    """The analytical block's explicit KaTeX convention is checked on every PR."""
    return _run(
        context,
        (
            sys.executable,
            "-m",
            "devtools.check_katex",
            *(str(REPOSITORY_ROOT / path) for path in _X027_MATH),
        ),
    )


def _skills_mirrored(context: Context) -> str:
    make = shutil.which("make", path=context.environment.get("PATH"))
    if make is None:
        raise StepSkippedError("make is unavailable; skill mirrors were not compared")
    return _run(context, (make, "--no-print-directory", "skills-check"), cwd=REPOSITORY_ROOT)


def _documentation_and_release(context: Context) -> str:
    # Each dependent layer owns its immediate parent-to-child publication cut.
    pull_request_base = context.environment.get("GITHUB_BASE_REF")
    release_base = context.environment.get("PACKING_RELEASE_BASE_REF") or (
        f"origin/{pull_request_base}" if pull_request_base else "origin/main"
    )
    on_main = _git("rev-parse", "HEAD").strip() == _git("rev-parse", "origin/main").strip()
    impact_baseline = ("--base", "HEAD^1") if on_main else ("--baseline-ref", release_base)
    # Every registered S4 or S5 result needs its News item. A News entry names only
    # merged PRs, so a result registered or raised by the change under test -- since
    # main, or on main since the merge before it -- is owed after the merge rather than
    # failed; a stack's layers share that grace, measured from main, not the PR base.
    announcement_base = "HEAD^1" if on_main else "origin/main"
    return _commands(
        context,
        (
            (sys.executable, "-m", "devtools.check_documentation"),
            (
                sys.executable,
                "-m",
                "devtools.render_changelog",
                "--check",
                "--baseline-ref",
                "origin/main",
                "--announcement-base",
                announcement_base,
            ),
            (sys.executable, "-m", "devtools.check_release_impact", *impact_baseline),
        ),
    )


def _readme(context: Context) -> str:
    return _module(context, "devtools.check_readme")


def _math_markup(context: Context) -> str:
    """A file the math migration has done keeps its mathematics out of code spans."""
    # The ratchet of Phase 3's math migration: a file listed as migrated in
    # `devtools/math-markup.yaml` may not gain a math-like code span, nor a formula GitHub
    # would show as dollars; the backlog of unmigrated files is reported, never touched.
    # 3.6 s measured on 30 September 2026 over all 1,453 migrated files, across the cores
    # (7.3 s serial, with another agent's load); 0.34 s with nothing migrated.
    return _module(context, "devtools.check_math_markup")


def _table_cells(context: Context) -> str:
    """No Markdown table row has more cells than its header (think-7y5x)."""
    # The pinned formatter drops every cell past the header's count, so a row committed
    # without the hook is cut at the next commit anyone makes; the hook runs the same
    # check before it formats. 0.60 s of process wall measured on 2 November 2026 over
    # 2,253 files, 0.53 s of it the scan.
    return _module(context, "devtools.check_table_cells")


def _archive_annotations(context: Context) -> str:
    """Every archive transcription's annotation count says the same thing three times.

    Sub-second: a marker scan of the hundred-odd tracked Markdown files in the literature
    archive and one parse of the census table. Records tier because it checks the record
    against itself -- the annotations a transcription carries, the count in its own
    banner, and the `Annotated` cell of `packing/resources/README.md`.

    It exists because nothing gated that. The owner's review of PR 204 said so (finding
    F4: the defect count is gated end to end and the archive annotation census is not),
    and the census then drifted inside the same stack -- `2aef9421` added the eighth and
    ninth annotations to `bentz-2016-optimal-packings-22-and-33.md` and updated the README
    to 9 while the file's own banner stayed at 7. This is the one boundary the repository
    keeps against an external source, so a silent miscount there is the expensive kind.
    """
    output = _module(context, "devtools.check_archive_annotations")
    _require_text(output, "annotated transcriptions")
    return output


def _operating_rules(context: Context) -> str:
    return _module(context, "devtools.render_operating_rules", "--check")


def _agenda_map(context: Context) -> str:
    return _module(context, "devtools.render_agenda_map", "--check")


def _n5_identity_pair(context: Context) -> str:
    # Re-runs the six-seed n=5 census, so ~28s: too slow for --edit and too important to
    # leave unreplayed. D-034's pair is the only prospective control the identity work
    # has, and a census that stopped reproducing it would invalidate the control without
    # changing any file.
    return _module(context, "devtools.build_n5_identity_pair", "--check")


def _exact_construction_price(context: Context) -> str:
    """The decimal route still reproduces neither known contact structure.

    38s, and `broad` for depth rather than breadth: the measurement is a sixty-floor sweep
    at four sizes, and narrowing it would narrow the finding. Kept out of `--edit` for the
    cost and in `--fast` because what it guards is a typed refusal -- if the route ever
    started reproducing `n = 11`'s exact 14-and-20, that would be news either way.
    """
    return _module(context, "devtools.price_exact_construction", "--check")


def _work_accounting(context: Context) -> str:
    """The three work meters still agree on exactly one unit, and no more.

    Runs an LP on a literal three-square structural cell to observe the solver's own
    counters, which is why this is not a records-only check: the number it compares against
    the structural plan has to be measured rather than read.
    """
    return _module(context, "devtools.audit_work_accounting", "--check")


def _assembly_coverage(context: Context) -> str:
    """Every record at `n <= 30` still carries its certificate or its typed limitation.

    Cheap, because it reads the same census the taxonomy does. The value is that the
    contract's `per_record_coverage` block names this record and this replay, so the
    contract and the corpus cannot drift into disagreeing without one of them failing.
    """
    return _module(context, "devtools.certify_assembly_coverage", "--check")


def _chunk_taxonomy(context: Context) -> str:
    """The source-stratified taxonomy still describes the corpus it was drawn from.

    2.6s, which is a third again on top of the records tier and is paid deliberately. The
    record is a generated view over the chunk census and 100 retained witnesses, and
    `D-369` measured that record drift, not mathematics, is what breaks CI -- so a view
    whose drift check sits outside the pre-push tier is a view that drifts.
    """
    return _module(context, "devtools.census_chunk_taxonomy", "--check")


def _session_clocks(context: Context) -> str:
    """No session may declare a start time it could not have read (`D-358`).

    Refuses only what cannot be true, so a delegated lane whose phase legitimately starts
    before the one above it in the file passes with a printed note. The `--review` output
    is the instrument `OR-6` needs: elapsed against budget for every phase of the newest
    session, derived from the record's own successive timestamps.
    """
    output = _module(context, "devtools.check_session_clocks", "--review")
    _require_text(output, "every declared start is one that could have been read")
    return output


def _n5_rigidity_certificates(context: Context) -> str:
    # 0.8s including the scipy import, because the linear programs are 20 rows wide. The
    # certificates are proposed in floating point and re-checked exactly in `Q(sqrt 2)`, so
    # what this replays is the exact check and not the search that proposed it.
    return _module(context, "devtools.assess_n5_rigidity", "--check")


def _session_close(context: Context) -> str:
    # Sub-second: frontmatter plus the span of each rollup. Records tier, and distinct from
    # `_session_rollups` in what it adds -- the reverse direction. That checker asks whether
    # every declared rollup exists; this one also reports rollups no session declares, which
    # is how a measured cost goes unattributed without anything noticing.
    return _module(context, "devtools.close_session", "--check")


def _pr_rollup(context: Context) -> str:
    # Sub-second: it re-reads the rollups the step above already parses and renders each
    # branch shape without printing. Records tier because this block goes on every pull
    # request, so a renderer that raises on a branch with no exclusive log breaks the one
    # place a reviewer sees what the work cost.
    return _module(context, "devtools.render_pr_rollup", "--check")


def _gate_budgets(context: Context) -> str:
    # Sub-second: it reads one register and two workflows. Records tier because it checks
    # the declaration rather than the clock -- that every tier this command can select
    # carries a ceiling, that no ceiling has drifted more than the declared headroom above
    # the cost recorded for its tier, that every pull-request tier has a recorded cost,
    # that no record rose without attribution, and that each pull-request wall budget is
    # inside `OR-14` and still run. The run's own wall is checked separately, by
    # `gate_budgets.judge` at the end of every whole-tier run and by
    # `devtools/check_pr_wall.py` in each workflow's aggregating job.
    output = _module(context, "devtools.check_gate_budgets")
    _require_text(output, "gate budget declaration passed")
    return output


def _control_anchors(context: Context) -> str:
    # Sub-second: it resolves 150 anchors by string containment, running no mutation and no
    # subprocess. Records tier because a control whose anchor has stopped matching is not
    # testing anything, and the suite that would say so runs only in the full gate -- which
    # a pull request never reaches (D-403).
    return _module(context, "devtools.check_control_anchors")


def _nagamochi_bounds(context: Context) -> str:
    # Sub-second: every case's frontmatter and one closed form per borrowed bound. Records
    # tier because it checks the arithmetic of the borrowed floors the register leans on --
    # Nagamochi's in the reported lane and Karakus's in the verified one since 2026-10-02 --
    # each rounded down from its theorem's exact value, which nothing re-derived before.
    return _module(context, "devtools.check_nagamochi_bounds")


def _t007_consumer_audit(context: Context) -> str:
    # About a second. Records tier for the same reason as the step above: Karakus 2026
    # (arXiv:2609.37410) showed Nagamochi's published proof incomplete, and this keeps the
    # inventory of every bound and document resting on T-007 in step with the record
    # until the think-589i review settles what each one rests on now.
    output = _module(context, "devtools.audit_t007_consumers", "--check")
    _require_text(output, f"T-007 consumer audit current: {KNOWN_BEST_CORPUS.count} cases")
    return output


def _regularized_atlas(context: Context) -> str:
    # About two seconds: the derived regularized views (X-049, think-bgkz) are compared
    # with their index and their source witnesses by digest, re-verifying nothing; a view
    # another generator made (Evan Daniel's regularizer through `regularize_evand`, or the
    # grid-slack generator, think-k35c) is also read and held to its entry: its label,
    # generator, credit line, side and regularization record, and the decision table's
    # admission. Every drawn view's exact side is held to the witness's `s_W` and to its
    # case record's verified upper bound `U`, decided exactly for closed forms too, so no
    # view lies below `U`, a `bound` view lies at it, and a view above it lies at a count
    # that `ABOVE_U` names (#548 review B1, think-du42). Re-deriving and re-deciding the
    # views exactly is `--verify-atlas`, which belongs to a deferred checkpoint instead.
    output = _module(context, "devtools.regularize_axis_components", "--check-atlas")
    _require_text(output, "regularized atlas check passed")
    return output


def _regularized_atlas_verify(context: Context) -> str:
    """Re-derive every regularized view from its witness and require the layer to match.

    The complement of `regularized atlas views match their index`, not a sample of it:
    that step compares digests and re-verifies nothing, and this one runs the whole
    regularization again for all 324 records -- the exact frame, the straightening and
    compaction, the non-regression rounds, both exact verifications over `Q` and the
    census's shades of each file -- and requires every index record and every retained
    view to come out byte-identical. Where the layer draws another generator's view, the
    axis tool's record of the count is held to the `reference` beside it, and the drawn
    view is decided again over `Q` on both maintained routes, with its square count, its
    identity against the source witness (the half-angle route's `arrangement_gap`, as at
    admission; #548 review B3) and its shades measured again. It is the only check that
    the verdicts the index records were earned by the code that now ships.

    Deferred on its own measurement: about 800 cpu-seconds on a four-cpu host, 223s of
    wall at four workers, against the 0.1s digest check that stays on every pull
    request. The tool's pool follows `PACK_JOBS`, so the `regularized-views` jobs run it
    alone at `--inner-jobs 4`, as the screen is run; the readings at one, two and four
    workers are in `development.md`'s deep-gate section.
    """
    output = _module(context, "devtools.regularize_axis_components", "--verify-atlas")
    _require_text(output, "regularized atlas verification passed")
    return output


def _regularized_atlas_drawings(context: Context) -> str:
    # About seven seconds: the homepage's regularized drawings are re-rendered from
    # index.json by the house renderer and compared with the retained SVGs, so a view
    # added, changed or dropped by the layer cannot leave a stale drawing behind.
    output = _module(context, "devtools.render_regularized_atlas", "--check")
    _require_text(output, "regularized renderings check passed")
    return output


def _default_drawings(context: Context) -> str:
    # About 35 cpu-seconds at n=1..324: 24 s of wall at two workers and 42 s in the
    # records tier on a loaded four-core host (2026-10-15 and 16, 92 views and all 324
    # counts), the tier's slowest step and well inside its 300 s ceiling: every view the
    # regularized layer draws, and its house drawing, measured again on the improvement
    # rule's goals and decided under the policy's sections 11 and 12, and every other
    # count's house drawing measured for its regularization state, then compared with the
    # retained record the site and the posters draw from. A regularized default that the
    # rule refuses, a stale record (a state decided on an older witness among them), or a
    # policy goal list that differs from the goals the code judges fails it; the counts
    # that keep the house picture are listed and fail nothing. When KNOWN_BEST_CORPUS
    # widens beyond 324, `sample_strides_for_corpus` switches this PR check to `--sample`
    # so serial wall time stays inside the OR-14 / OR-17 ceiling.
    strides = sample_strides_for_corpus(KNOWN_BEST_CORPUS)
    if strides.default_drawings > 1:
        output = _module(
            context,
            "devtools.default_drawings",
            "--check",
            "--sample",
            str(strides.default_drawings),
        )
        _require_text(output, "default drawings sample check passed")
        return output
    output = _module(context, "devtools.default_drawings", "--check")
    _require_text(output, "default drawings check passed")
    return output


#: The regularization-state step's name, which the runbook, the guide, the policy and the
#: atlas README quote.
REGULARIZATION_STATE_STEP = (
    "every drawn picture is regularized, regular as published, decided or exempt on the "
    "owner's word"
)


def _regularization_state(context: Context) -> str:
    # About three seconds: every count's regularization state in `default-drawings.json`
    # read back and held to the index, and the pending counts held to
    # `default_drawings.PENDING_ALLOWED`, which must equal them: a count leaves the list
    # as soon as it is decided and joins it only by a reviewed change naming its bead,
    # which `bead tree` holds open (think-gvke). It measures nothing: the step above
    # decides every state again, so a record older than a witness fails there, and this
    # one fails on what that check lists without failing. n = 176 drew its raw house for
    # a day after an adoption lapsed its grid-slack view, with every gate green. A new
    # pending count fails here until the strong generators decide its witness or a
    # reviewed change allows it with its bead; the output gives the list's size. Each
    # allowed count is a corrected witness's, held to the record of the commit the change
    # is built on: `origin/main`'s merge base, or the first parent on `main` itself, as the
    # release-impact step reads it (review C3 of #660). Since 26 October 2026 nothing
    # rests `regularization-owed`, an exemption stands only on the owner's recorded word
    # and a review date, and every house the change moves since that base must be
    # regularized and flip-posed in the same change (the owner: "When something lands on
    # our main rendered lists, the regularization should be done").
    base = (
        "HEAD^1"
        if _git("rev-parse", "HEAD").strip() == _git("rev-parse", "origin/main").strip()
        else "origin/main"
    )
    output = _module(context, "devtools.default_drawings", "--check-state", "--base-ref", base)
    # Both: a step that stops passing the base would pass on the first alone (review D4).
    _require_text(
        output,
        "regularization state check passed",
        "moved houses and CORRECTED are held to the record at the merge base of",
    )
    return output


def _flip_regularization(context: Context) -> str:
    # About 1.4 s of wall and 1.3 cpu-seconds, serial (2026-10-23, 324 counts on a
    # four-core host): every count's default picture read from its retained rendering,
    # the view's where `default-drawings.json` makes the view the default, and its
    # canonical pose decided again in binary64 (regularization policy, section 13), then
    # compared with the record the renderers read each pose from. A row the rule no longer
    # gives fails it, naming the count; no frame is built, which is what keeps it fast.
    output = _module(context, "devtools.flip_regularization", "--check")
    _require_text(output, "flip regularization check passed")
    return output


def _exact_side_register(context: Context) -> str:
    # About 1.5 s of wall, serial (2026-10-25, 24 entries on a four-core host): the case
    # records, the results register, T-193's and T-244's ledgers and the packets of T-244,
    # T-246 and n = 83 read again, every inline polynomial decided again (irreducible by
    # SymPy's factorization over Z, its root isolated by Descartes' rule of signs, degree 2
    # to 41 in a quarter of a second), and the register compared entry by entry. Records
    # tier because it holds a generated view to its inputs: a house that moves fails it
    # until the change that moves it runs `--update` (think-vgsw).
    output = _module(context, "devtools.exact_side_register", "--check")
    _require_text(output, "exact-side register check passed")
    return output


def _vendored_evand(context: Context) -> str:
    # About 0.2s: `vendor/evand-regularize`, Evan Daniel's regularizer copied at a pin, is
    # held to its manifest -- each file's size, SHA-256 and mode at the upstream commit,
    # each recorded local change, no link and no file beside them. That catches accidental
    # edits only; `--upstream`, which holds the manifest to upstream, needs the network
    # and is run by hand (think-vwlm). The digests cross a real boundary (downloaded
    # third-party code, OR-16); nothing but this check reads them.
    output = _module(context, "devtools.check_vendored_evand")
    _require_text(output, "vendored copy check passed")
    return output


def _chelokot_lean_replay(context: Context) -> str:
    # Milliseconds: the retained receipt of the Lean replay that s(k^2-2) = k rests on
    # (think-ym34) is re-read offline -- the pinned commit, toolchain and Mathlib, the
    # theorem's statement, exactly the three standard axioms, and the build log's digest.
    # The replay itself takes about an hour and 9 GB and is run by hand.
    output = _module(context, "devtools.replay_chelokot_lean", "--check")
    _require_text(output, "replay passed")
    return output


def _evidence_inventory(context: Context) -> str:
    # Sub-second: it reads one register and re-renders a table. Records tier because it is
    # a generated view of the record, and a generated view that has drifted from its source
    # is the thing this repository logs defects about most often. The verifier registry's
    # view and each case record's verification-code section are views of the same
    # evidence, re-rendered beside it.
    inventory = _module(context, "devtools.render_evidence_inventory", "--check")
    verifiers = _module(context, "devtools.render_verifiers", "--check")
    cases = _module(context, "devtools.render_case_verifiers", "--check")
    return f"{inventory}\n{verifiers}\n{cases}"


def _results_register(context: Context) -> str:
    # Sub-second: re-derives every declared V and C rung from the cited evidence atoms
    # per epistemics.md and refuses unsupported or unexplained-understated declarations,
    # then checks the generated RESULTS.md view against the register. `--certificates`
    # also resolves every machine-shaped certificate path (RR-2 of the 11 October rungs
    # review); negative-control workers run it without, since they prune the packets.
    first = _module(context, "devtools.check_results", "--certificates")
    second = _module(context, "devtools.render_results", "--check")
    return f"{first}\n{second}"


def _squish_update_certification(context: Context) -> str:
    # Bounded offline input/provenance admission. Full dual geometric replay is an
    # explicit --replay operation, with the original completed run retained separately.
    return _module(context, "devtools.squish_followup_packets", "check-certification")


def _squish_second_update_certification(context: Context) -> str:
    # Reuse the completed full scientific replay; admit all complete deciding inputs
    # and canonical metadata without repeating either exact feasibility decision.
    return _module(context, "devtools.squish_second_update_confirmation", "check-certification")


def _refinement_custody(context: Context) -> str:
    # Admit the complete retained input/result bindings from the reviewed replay;
    # publication and this offline check do not repeat a scientific decision.
    return _module(context, "devtools.refinement_custody", "check")


def _certificate_citations(context: Context) -> str:
    # Sub-second: it ast-parses five modules and reads a hundred frontmatter blocks. Records
    # tier because it checks the record, not the mathematics -- that every exact certificate
    # this repository holds is named by the frontier record it bears on. See D-398, where
    # three records declared a mathematics blocker while their certificate ran in this gate.
    return _module(context, "devtools.check_certificate_citations")


def _class_record_claims(context: Context) -> str:
    # 0.3s: a byte scan of every tracked JSON for the two declaration fields, then a parse
    # of the sixteen that carry one. Records tier because it checks the retained bytes
    # against themselves -- that a record declaring the corner-class hypothesis does not
    # also state the unconditional claim or id. The gate refuses such a record when it is
    # decided; nothing said anything about the ones that are kept, which is how
    # `exp-219-n11-96-25-clip-covering.json` sits in the results directory carrying
    # `C-n011-fractional-96-25` (review finding L3). That one is exempt by name with its
    # reason, and the exemption fails if it ever stops applying.
    return _module(context, "devtools.check_class_record_claims")


def _fn1_original_bindings(context: Context) -> str:
    """Complete original-input custody, without geometric replay (#366 FN-1)."""
    return _module(context, "devtools.wand125_fn1_bindings")


def _retained_json_layout(context: Context) -> str:
    # About 1.5s: a line count of every tracked JSON larger than the threshold, then a
    # parse and re-layout of the few over it that no exemption names. Records tier for the
    # reason the class-record sweep above is: it checks retained bytes against the writer
    # that owns them, so a tool that goes back to `indent=2` fails here on its first
    # commit and not after a hundred thousand lines have landed (think-k131).
    return _module(context, "devtools.check_retained_json")


def _rung_figures(context: Context) -> str:
    # Sub-second: it sums a few dozen certificate atoms in exact Fraction arithmetic and
    # regex-scans results.yaml, evidence.yaml, and defects.yaml. Records tier because it
    # checks the record against the artifact, not the mathematics of either -- D-439 found
    # three durable statements describing a rung the ladder had already moved past, every
    # figure exact and real, each simply about the wrong file.
    return _module(context, "devtools.check_rung_figures")


def _standing(context: Context) -> str:
    # About a second: the register, the bibliography and the case records its results
    # name. Records tier because it checks the record against itself -- standing is
    # derived from which evidence a case bound cites and never from a number, so an entry
    # labelled superseded while the bound it states still stands, or standing while every
    # bound it states is beaten, would pass every other step here (think-nr0y).
    return _module(context, "devtools.check_standing")


def _result_requests(context: Context) -> str:
    # Sub-second: one record, its schema and the register. Records tier because it checks
    # the record against the register -- that every issue's results name entries that
    # exist and every reply is a comment on its own issue, the join stage 7 of the result
    # import process reads to say which author is owed a reply. A reply due is reported,
    # never failed: it is owed after the merge, not a broken record.
    return _module(context, "devtools.check_requests")


def _case_prose(context: Context) -> str:
    # Sub-second: it regex-scans a hundred case bodies against their own front matter and
    # reuses check_rung_figures's exact-arithmetic rule. Records tier because it checks the
    # record against itself, not the mathematics -- n-017, n-018, and n-019 all stated a
    # verified lower bound in prose that the front matter above it had already moved past,
    # and stayed that way for six hours; check_rung_figures never reads a case body.
    # About a second more: the AI-assistance sentence each record's citations owe, read
    # from the bibliography's `ai_assistance` and the Kingbird capture's credit lines,
    # which ran in no tier until think-j5so.
    prose = _module(context, "devtools.check_case_prose")
    assistance = _module(context, "devtools.state_ai_assistance", "--check")
    return f"{prose}\n{assistance}"


def _prose_ceremony(context: Context) -> str:
    # Sub-second: it regex-scans the register's prose fields and the reader documents,
    # the case records among them. Records tier because it checks how the record reads,
    # not what it claims -- twenty-four register claims ended in one disclaimer sentence and
    # forty-four case records dated a commit to the minute and the timezone, each a fact with
    # a structured home already, before the owner asked on 2026-10-01 for credit and a
    # link in their place. It also holds a long register field to paragraphs.
    return _module(context, "devtools.check_prose_ceremony")


def _session_rollups(context: Context) -> str:
    # Sub-second: it reads frontmatter and stats files. Records-tier because that is exactly
    # what it checks -- that a terminal session names what it cost and the record is there.
    return _module(context, "devtools.check_session_rollups")


def _session_gate(context: Context) -> str:
    """A terminal session names the gate run that certified its handover (`OR-13`).

    About three seconds where `tbd` is installed (one `tbd show --json` per pending
    record) and sub-second where it is not: frontmatter, one regex, two `git` calls per
    declaration, and that one tracker call. Records tier
    and therefore on every pull request, which is the point -- `OR-13` says every fast
    check runs in CI, and a rule about the gate that only the gate's slow surface enforces
    is a rule a branch can be green against for its whole life.

    The commit is the load-bearing half. Forty-seven of the first eighty-six terminal
    records mention a gate in `checks` and seven name any commit, so what the corpus mostly
    holds is `full gate: passed` in longer words -- a claim about a tree nobody can now
    identify. Ancestry is checked against the graph and, where the checkout cannot answer,
    reported as uncheckable rather than assumed false (`conventions.md` §6).
    """
    output = _module(context, "devtools.check_session_gate")
    _require_text(output, "name a full-gate run on a commit in their history")
    return output


def _gobel_family(context: Context) -> str:
    # About five seconds: the family is twelve pairs and only the four whose side matches a
    # retained best known are built and verified exactly, the largest being n = 89 at 3916
    # pairs. Cheap enough for the records tier, and it belongs there -- what it checks is
    # that the frontier still says what it said when the coverage was measured.
    return _module(context, "devtools.price_gobel_family", "--check")


def _n40_rigidity_bracket(context: Context) -> str:
    # 4m57s measured 2026-08-30, on a full gate of about sixteen minutes. It re-derives
    # n = 40's whole assessment: the witness and its second-order refusal, six retained
    # rays and theirs, a sweep of the null space, and 144 Farkas searches over the frame.
    # Neither `fast` nor `records` for that reason -- it re-derives the mathematics rather
    # than reading the record, and a three-minute check in the six-second records tier
    # would make that tier one people skip (D-369).
    #
    # It was cut once already: the intersecting-assessor section went from all 120
    # coordinates to the block's 48, which is where the claim lives, saving ninety seconds
    # for a number that said nothing the forty-eight did not. It has since grown again, to
    # 4m57s, with the frame proof, the block-rotation relations and the cone bound.
    #
    # That is a third of the full gate for one step and `D-369` is the standing warning
    # about exactly this. It is left in because every part of it is a claim the record
    # makes and nothing here is a duplicate of anything else; the honest alternative, if
    # the cost bites, is to move the whole step behind a flag rather than to thin the
    # checks until they stop covering what is asserted.
    #
    # The third step the pull-request tier does not carry, and the only one of the three
    # that would have fit: 221.36s on CI. What it re-derives is mathematics, not a
    # record, and a pull request that can change the answer has edited the assessor,
    # which `--since` selects this step for. See the note above `STEPS`.
    return _module(context, "devtools.assess_n40_rigidity", "--check")


def _differential(context: Context) -> str:
    engine = _engine_path(context)
    if not engine.is_file():
        raise StepSkippedError(
            "sqsearch binary is absent; differential geometry was not checked"
        )
    return _module(
        context, "devtools.check_search_differential", "20000", "--binary", str(engine)
    )


def _run_returncode(context: Context, command: Sequence[str]) -> int:
    """Run a quiet command through the same bounded process-group path as _run."""
    if os.name == "nt":
        raise StepFailureError(
            "bounded validation subprocesses require verified process-tree cleanup; "
            "Windows support is not yet implemented"
        )
    process = subprocess.Popen(
        list(command),
        cwd=PROJECT_ROOT,
        env=context.environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
        start_new_session=True,
    )
    try:
        context.processes.register(process.pid)
    except StepFailureError:
        try:
            process.wait(timeout=PROCESS_TERMINATION_GRACE_SECONDS)
        except subprocess.TimeoutExpired as error:
            raise StepFailureError(
                "rejected validation subprocess did not exit after SIGKILL"
            ) from error
        raise
    try:
        process.wait(timeout=context.timeout_seconds)
    except subprocess.TimeoutExpired:
        _stop_process_group(process)
        rendered = " ".join(command)
        raise StepFailureError(
            f"command timed out after {context.timeout_seconds:g} seconds: {rendered}"
        ) from None
    except BaseException:
        _stop_process_group(process)
        raise
    finally:
        context.processes.discard(process.pid)
    return process.returncode


def _commit_state(context: Context, commit: str) -> CommitState:
    available = _run_returncode(
        context,
        ("git", "cat-file", "-e", f"{commit}^{{commit}}"),
    )
    if available != 0:
        return "missing"
    ancestry = _run_returncode(
        context,
        ("git", "merge-base", "--is-ancestor", commit, "HEAD"),
    )
    if ancestry not in {0, 1}:
        raise StepFailureError(
            f"git could not compare engine commit {commit} with HEAD (exit {ancestry})"
        )
    return "reachable" if ancestry == 0 else "orphaned"


def _provenance_line(name: str, commit: str, text: str, state: CommitState) -> str:
    annotation = text.split("## Annotation", 1)[1] if "## Annotation" in text else ""
    loss_is_annotated = commit in annotation and "unreachable" in annotation.lower()
    if state == "reachable":
        return f"  ok          {name} -> {commit}"
    if state == "missing":
        if loss_is_annotated:
            return f"  UNAVAILABLE {name} -> {commit} (historical loss is annotated)"
        raise StepFailureError(
            f"{name}: engine commit {commit} is unavailable in local history; "
            "fetch complete history (`git fetch --unshallow` for a shallow clone, "
            "otherwise `git fetch --all`) and rerun"
        )
    if not loss_is_annotated:
        raise StepFailureError(f"{name}: orphaned engine commit has no explicit annotation")
    return f"  ORPHANED    {name} -> {commit} (historical loss is annotated)"


def _provenance(context: Context) -> str:
    lines: list[str] = []
    checked = 0
    declared = 0
    paths = sorted((PROJECT_ROOT / "campaign/series").glob("*/experiments/*.md"))
    for path in paths:
        text = path.read_text(encoding="utf-8")
        matches = re.findall(r"^[ \t]*engine_commit:[ \t]*(.*)$", text, re.MULTILINE)
        declared += len(matches)
        if not matches:
            continue
        raw = matches[0].split("#", 1)[0]
        commit = raw.strip().strip("'\"").strip()
        if re.fullmatch(r"[0-9a-fA-F]{7,40}", commit) is None:
            raise StepFailureError(f"invalid {path.name} engine_commit: {raw}")
        checked += 1
        state = _commit_state(context, commit)
        lines.append(_provenance_line(path.name, commit, text, state))
    if checked != declared:
        raise StepFailureError(f"checked {checked} of {declared} declared engine commits")
    lines.append(f"  checked all {checked} declared engine commits")
    return "\n".join(lines)


def _campaign_record(context: Context) -> str:
    return _commands(
        context,
        (
            (sys.executable, "-m", "sqpack.campaign.ledger", "check"),
            # A phase's validation_command is its declared falsifier. Nothing checked
            # that the command could run, so two phases once carried a flag that exits
            # 2 (think-ldy8).
            (sys.executable, "-m", "devtools.check_declared_commands"),
        ),
    )


# Attribution groups for `Step.touches`, deliberately generous. A pattern that is too
# wide costs a step that need not have run; one that is too narrow costs a verdict nobody
# checked, and only the second is a soundness failure.
#
# `fnmatch` is not a path glob -- its `*` crosses separators -- so `packing/src/sqpack/*`
# covers the whole subtree, and every pattern here is repo-relative.
_TOOLCHAIN = ("packing/pyproject.toml", "packing/uv.lock", "packing/.python-version")
# A package's `__init__.py` runs whenever a step imports a module of that package, and no
# per-file pattern claims it, so the two package initializers belong with the shared core
# rather than repeated. Every step that runs a `devtools` or `cases` module carries
# `_CORE`; three devtools-running steps did not until review G of PR 496 measured that a
# change to `devtools/__init__.py` selected 59 of 65, and
# `test_every_attributed_step_claims_the_modules_it_runs` now holds each step to the
# import closure of what it runs.
_CORE = (
    "packing/src/sqpack/*",
    "packing/devtools/__init__.py",
    "packing/cases/__init__.py",
    *_TOOLCHAIN,
)
# The gate's own module, where every step's action is defined. An attributed step that
# runs no mapped Python claims it by hand: an edit to its command list must select it,
# and until PR 507 review A7 four such steps passed `--push` unselected. The others reach
# it through `_CORE` or `*.py`, and
# `test_every_attributed_step_claims_the_module_that_defines_its_action` holds every one.
_GATE = ("packing/src/sqpack/cli/validate.py",)
# pytest loads `conftest.py` without an import edge, so the run-module derivation cannot
# see it from a test target. Every step that runs a pytest target claims it by hand, and
# `test_every_attributed_step_claims_the_modules_it_runs` adds each conftest on the path
# to a target to the closure it holds the step to (PR 507 review A6).
_PYTEST_CONFTESTS = ("packing/tests/conftest.py",)
_ENGINE_SRC = ("packing/sqsearch/*",)
_MEASURE_VERIFIER_SRC = (
    *_CORE,
    "packing/sqverify_fast/*",
    "packing/devtools/check_sqverify_fast.py",
    # The axis enclosure tie imports the census control's column walk (#892).
    "packing/devtools/sqverify_fast_axis.py",
    "packing/src/sqpack/rectangle_density.py",
    "packing/resources/web/wand125-rectangle-certificates-2026-09-27/wand125-rectangles/certificates/rect_n32_L595/*",
    "packing/resources/web/wand125-rectangle-certificates-2026-10-01/wand125-rectangles/certificates/rect_n41_L676/*",
    "packing/resources/web/wand125-rectangle-certificates-2026-10-01/receipts/controls/*",
)
_EXACT_GEOMETRY_SRC = (
    *_CORE,
    "packing/sqverify_exact/*",
    "packing/devtools/check_exact_rust_kernel.py",
    "packing/src/sqpack/rectangle_density.py",
    "packing/resources/web/wand125-tools-2026-09-29/native-analytic-control.json",
    "packing/resources/web/external-square-certificates-2026-09-22/tokoharu-density/certificates/cert_n11_L381/certified_candidate.json",
)
_ANY_PYTHON = ("*.py", "*.pyi", *_TOOLCHAIN)
_CASES = ("packing/cases/*",)
# The retained replay archives. Whole subtree, not the named files: several steps
# discover which archives to replay by globbing, so adding one changes what runs.
_RESULTS = ("packing/campaign/series/*",)
# The site renderers import one another lazily -- `render_overview`, the n=11 explainer,
# `site_urls`, `check_results`, and `migrate_math` through `check_katex` -- and between
# them reach most of `devtools/` and the four case packages the overview draws. A step
# whose import closure enters that family claims the family whole: a list of its members
# would move with every renderer edit, and the closure test holds the step to the
# closure, not to the path its own run happens to take through it. Measured over the
# static graph from `render_overview` on 2026-10-11, with the closure test's own helpers
# (PR 507 review A3): 138 files, 97 of them under `devtools/`.
_RENDERER_HUB = (
    "packing/devtools/*",
    "packing/cases/gobel10/*",
    "packing/cases/kingbird29/*",
    "packing/cases/n5/*",
    "packing/cases/trump11/*",
)
# `build_site.RENDER_INPUTS` is the builder's own declaration and this is the gate's copy,
# which cannot import the optional package; `test_change_scoped_selection.py` requires every
# declared render input to select the step that checks the page.
_WORKBENCH_INPUTS = (
    "packages/workbench/*",
    "packing/src/sqpack/render/*",
    # The stage prints the shared version, pinned in `release.py`, so a re-pin changes the page.
    "packing/src/sqpack/release.py",
    "packing/devtools/render_n11_lower_bounds_explainer.py",
    # The site's navigation bar the published page carries, from the shared partial.
    "packing/devtools/render_overview.py",
    # The published workbench bundles share the site's asset builder.
    "packing/devtools/site_assets.py",
    "packing/devtools/probes/site_assets/*",
    "packing/devtools/templates/site-nav.html",
    "packing/devtools/templates/site-nav.css",
    "packing/devtools/templates/paper-type.css",
    "packing/devtools/overview/theme.js",
    "packing/devtools/overview/headroom.js",
    "packing/devtools/overview/kpress-client.js",
    "packing/devtools/overview/rating-tooltips.js",
    "packing/witnesses/known-best/*",
    "packing/atlas/known-best/*",
    "package.json",
    "package-lock.json",
    ".node-version",
    "vendor/kpress/*",
    # The Motion Lab pages the same step drives: their assets, renderers and checker.
    "packing/src/sqpack/motion_lab/*",
    "packing/devtools/render_packing_motion_lab.py",
    "packing/devtools/render_general_motion_lab.py",
    "packing/devtools/packing_motion_studies.py",
    "packing/devtools/check_motion_lab_pages.py",
    "packing/devtools/probes/check_motion_lab_pages/*",
    "packing/tests/golden/motion-lab-pages.json",
    # The builder imports the overview renderer, which is the hub above, and the
    # library beneath it.
    *_CORE,
    *_RENDERER_HUB,
)

# What `fast` means since 2026-09-05: the tier a pull request runs, and therefore the
# tier that has to hold everything a merge would otherwise be the first to check. Since
# 2026-09-06 a pull request runs it as concurrent jobs rather than one. The current
# partition is `--checks`, `--frontend`, `--typecheck`, `--geometry`, `--suite-a`,
# `--suite-b`, `--suite-c`, `--suite-d`, `--measure-verifier`, and `--sweeps`, argued on
# the corresponding `Step` fields; the tier is unchanged and what a pull request waits
# for is its longest part rather than their sum.
#
# The three-way split was the second cut and it was taken on the two-job surface's own
# measurement (run 34010470187): `checks` 221.70s against `sweeps` 110.66s, badly
# unbalanced, and 142.43s of the longer half was one step -- `fast behavioral tests`,
# which no outer parallelism can divide because a job cannot be shorter than one step.
# Moving that step to a runner of its own does two things at once, and both are
# arithmetic: it takes the largest unit out of the `checks` queue, and it takes the lane
# from two xdist workers (`cpus - jobs + 1` at `--jobs 3`) to four (at `--jobs 1`).
#
# The fourth cut is the one after that, and it says something the first three did not.
# What was left in `checks` was 57 steps of pure outer-parallel work with no single unit
# large enough to floor it, so the obvious move was to spend the freed cpu: `--jobs 4` on
# a four-cpu runner. Run 34016999060 priced that and the answer was no. The tier came in
# at 198.22s -- 23.5s less than the three-worker job that still had the 142.43s
# behavioural lane inside it -- because saturating the runner inflated every step by
# thirty to eighty per cent: the perimeter 60.62s to 84.41s, exact verification 61.75s to
# 79.98s, the type floor 40.37s to 72.31s, the SVG renderer 41.30s to 65.36s. Four
# workers over 790 inflated worker-seconds is the same work at a worse price than three
# over 470, and it is the same lesson `_pytest_workers` already encodes as
# `cpus - jobs + 1`: size to the machine and the neighbours pay for it.
#
# So the fourth job buys cpus rather than schedule. `--checks` and `--geometry` are the
# two halves of that queue, 269.60s and 275.48s of step time on a local four-cpu reading
# of 545.08s, each on its own runner at `--jobs 3` -- eight cpus for work that had four,
# and a core of headroom on each. `Step.geometry` carries the two rules that decide which
# half a step lands in and why only one of the two jobs compiles the engine.
#
# The measurement that forced the first split, CI run at commit `30706bcb`, `--fast
# --jobs 3 --inner-jobs 1` on a four-cpu runner: 501.97s of wall over 1,100s of step time.
# Two steps were 468.11s of it. Three facts follow and all three are arithmetic rather
# than judgement:
#
#   * 1,100s of step time on four cpus cannot finish in under 275s however it is
#     scheduled, so the two-to-three-minute target is not reachable on one runner. Two
#     runners is eight cpus and a 137s floor.
#   * the tier's utilisation was 2.19 of its three workers, so the loss was not only
#     work but queueing: the four longest steps were 826s between them and had to share.
#   * a job cannot be shorter than its longest step, which is why the composite steps
#     were split at their measured seams first. `known-best n=1..100 atlas` was nine
#     subcommands run one after another and one of them was 71 per cent of it.
#
# The contention was the second cost and it was not on the clock. Five ordinary tests
# reported between 5.47s and 6.72s against the quick lane's 5s per-test ceiling on the
# merged tier -- not because they had grown but because 468s of atlas rendering was
# running beside them on the same four cpus. Marking them was tried and is wrong: in the
# slow lane the same tests fall under the 1s marker floor, which then demands the marker
# back. They are contended, not slow, and moving the sweeps to their own runner is what
# removes the contention rather than relabelling it.
# Twenty-four of the sixty-one steps ran only after merge until this date, and two
# defects reached main through that gap in one afternoon and sat there red for nine
# hours -- D-455 caught by `deterministic SVG rendering` and D-456 by the exhaustive
# tier, neither of them reachable from any pull request (think-k4fb).
#
# Twenty-one of the twenty-four are promoted, and what makes that affordable is that a
# tier does not cost the sum of its steps. At `--jobs 2` one worker is inside the
# behavioural suite for the whole run, so the tier costs
# `max(that suite, everything else run serially on the other worker)`. The measurements,
# local at 4 cores and one step at a time under `--only`, with CI about 1.3x slower
# (`type floor` is 45.51s there against 35.62s here):
#
#   115s  the fast tier as it stood, minus the suite
#   538s  the twenty-one promoted steps, one at a time under `--only`
#   663s  the promoted tier minus the suite, measured whole rather than summed
#         (`--fast --skip "fast behavioral tests" --jobs 2 --inner-jobs 1`, 334s of wall
#         over two workers), which is the 653s the two rows above predict
#  1034s  the suite itself -- not a new reading, but the one already recorded beside
#         `FAST_SUITE_BUDGET_SECONDS` below, and about 1100s of CI's twenty-minute job
#
# So the second worker goes from 115s to 663s of serial work, or about 860s scaled to
# CI, and stays under the suite that sets the wall time. The pull-request job takes what
# it took. The margin is about 240s of CI time and it is the number to re-measure before
# promoting a twenty-second step: past it the tier stops being priced by the suite and
# starts being priced by this queue.
#
# `_run_selected` submits the budgeted steps first for this reason and no other. The
# suite is declared fifteenth and eleven of the promoted steps are declared ahead of it,
# including the three sweeps that are half the promoted total; in submission order the
# suite would have started only once those had cleared, which would have spent on the
# scheduler exactly what the arithmetic above saves.
#
# Three are deferred, each on its own measurement rather than on a rule:
#
# - `exhaustive exact behavioral tests`, 1943s on CI: the suite it would have to fit
#   beside is not that large, so it would set the tier's wall time itself. It has its
#   own workflow job as of think-tr2z, which is what a step of that size needs -- its
#   own budget and its own verdict rather than a larger share of someone else's.
# - `negative controls`, 544s on CI: the same arithmetic, the other side of the line. It
#   would put the second worker at about 1400s against the suite's 1100s, so the pull
#   request would start waiting on the controls instead of on its own tests and take
#   about five minutes longer. It clones the tree per worker for 148 declared mutations,
#   which makes it the one surface here that really is a second test suite.
# - `n=40 rigidity bracket still reproduces`, 221s on CI: this one fits, and only just --
#   it is about the whole remaining margin, which would leave the tier priced by the
#   queue rather than by the suite and the next promotion with nothing to spend. It also
#   re-derives mathematics rather than checking a record, no pull request moves its
#   answer without editing `assess_n40_rigidity.py` or the assessor beneath it, and
#   `--since` already selects it for exactly those changes.
#
# `test_the_pull_request_surface_defers_only_what_was_measured` is where a fourth
# deferral has to be argued. `fast` defaults to False, so without that test this gap
# reopens quietly the next time a step is added.
STEPS: tuple[Step, ...] = (
    # 47.14s, and the reason every engine-dependent step below is `broad` as well as
    # `fast`: selecting one of them builds sqsearch before any step starts, and that
    # build is serial time the edit loop should never pay. The edit tier stays Python
    # with no toolchain behind it; the pull request compiles the engine once and gets
    # the perimeter, the selftest, the differential and the Rust lint floor for it,
    # none of which any pull request checked before.
    Step(
        "soundness perimeter",
        _soundness_perimeter,
        fast=True,
        broad=True,
        needs_engine=True,
        touches=(*_CORE, *_ENGINE_SRC, "packing/devtools/check_soundness_perimeter.py"),
    ),
    Step("lint floor (ruff)", _lint_floor, fast=True, records=True, touches=_ANY_PYTHON),
    Step(
        "type floor (basedpyright)",
        _type_floor,
        fast=True,
        typecheck=True,
        touches=_ANY_PYTHON,
    ),
    # Biome is one compiled binary and the type programs remain small enough for the edit
    # tier. `fast` rather than unconditional because it needs a Node toolchain the Python
    # tiers do not.
    Step(
        "browser floor (biome, eslint, tsc, node:test)",
        _browser_floor,
        fast=True,
        frontend=True,
        touches=(
            "biome.json",
            "eslint.probes.json",
            "packing/devtools/probe-typecheck.json",
            "tsconfig*.json",
            "package.json",
            "**/package.json",
            "package-lock.json",
            "packages/workbench/tsconfig*.json",
            "**/*.js",
            "**/*.jsx",
            "**/*.mjs",
            "**/*.cjs",
            "**/*.ts",
            "**/*.tsx",
            "**/*.mts",
            "**/*.cts",
            "**/*.css",
            # The workbench's `node:test` files read their JSON fixtures and
            # `design-allowlist.json`, and Biome formats every JSON under the package;
            # `*.json` is claimed by `retained JSON`, so without this there is no
            # whole-gate fallback for a fixture edit (PR 496 review G2).
            "packages/workbench/*.json",
            *_GATE,
        ),
    ),
    Step(
        "browser floor liveness tests",
        _browser_floor_liveness,
        fast=True,
        broad=True,
        frontend=True,
        touches=(
            "packing/tests/test_browser_floor_contract.py",
            "biome.json",
            "packages/workbench/eslint.config.js",
            "tsconfig*.json",
            "package.json",
            "package-lock.json",
            # The contract test imports the gate, the bead reader and the explainer.
            *_CORE,
            *_RENDERER_HUB,
            *_PYTEST_CONFTESTS,
        ),
    ),
    # 2.5s locally for 892 Python files and 188 probes: the guard parses every Python file
    # in threads on the free-threaded interpreter, and the probe check makes one Node call per
    # probe tree. Not `frontend`: it needs no npm toolchain, and the edit loop is where a
    # JavaScript string should be refused, before it is ever pushed.
    Step(
        "browser code lives in files (embedded JavaScript, probes)",
        _browser_code_in_files,
        fast=True,
        touches=(
            "*.py",
            "*/probes/*",
            "packing/devtools/embedded-javascript.yaml",
            "packing/devtools/node/*",
            "packing/pyproject.toml",
            "packing/uv.lock",
        ),
    ),
    # 3.8s of cpu locally over 1,334 Python files: a byte prescan skips the files that
    # mention no digest and the rest parse in threads. Not `broad`, so `--edit` runs it,
    # which is where a digest check of our own files should be refused (OR-16).
    Step(
        "integrity ceremony never grows",
        _integrity_ceremony,
        fast=True,
        touches=("*.py", "packing/devtools/integrity-ceremony.yaml", *_TOOLCHAIN),
    ),
    # Hosted frontend pair: Chromium 59.09s, biome 91.69s. `--jobs 2` without the hint
    # starts biome and liveness, and Chromium is the late tail of that job.
    Step(
        "workbench browser behavior in Chromium",
        _workbench_frontend,
        fast=True,
        broad=True,
        frontend=True,
        start_early=True,
        touches=_WORKBENCH_INPUTS,
    ),
    # The two files that pin the tables' pixels (think-sib7, D-513): 40.5s locally for 74
    # tests, 30s of it rendering three pages once each; 24.16s hosted, 74 passed, in a
    # frontend wall of 93.16s (run 36967092452). Not in the quick lane, whose shards
    # install no browser.
    Step(
        "published URL registry and historical compatibility",
        _site_url_registry,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            *_SITE_INPUTS,
            *_RENDERER_HUB,
            "packing/site-urls.yaml",
            "docs/project/site-urls.md",
        ),
    ),
    # Hosted PR 462 run 38056029813: site 268.42s started after floor 44.36s and
    # liveness 24.40s, making the wall 337.19s. Start both browser lanes in the two
    # existing slots; this changes no step selection, subprocess cap or budget.
    Step(
        "site table layout in Chromium",
        _site_layout_tests,
        fast=True,
        broad=True,
        frontend=True,
        start_early=True,
        touches=(*_CORE, *_SITE_INPUTS, *_RENDERER_HUB, *_PYTEST_CONFTESTS),
    ),
    # 9.63s.
    Step(
        "basin atlas",
        _basin_atlas,
        fast=True,
        broad=True,
        geometry=True,
        touches=(*_CORE, "packing/atlas/*", "packing/devtools/check_atlas.py"),
    ),
    # 7.89s.
    Step(
        "basin event record and replay",
        _basin_events,
        fast=True,
        broad=True,
        geometry=True,
        touches=(*_CORE, *_CASES, *_RESULTS, "packing/frontier/*"),
    ),
    # 29.35s.
    Step(
        "historical regressions",
        _historical_regressions,
        fast=True,
        broad=True,
        geometry=True,
        touches=(
            *_CORE,
            *_ENGINE_SRC,
            *_CASES,
            *_RESULTS,
            "packing/devtools/check_regressions.py",
        ),
    ),
    # 19.80s.
    Step(
        "small-n exact models and local geometry",
        _small_n,
        fast=True,
        broad=True,
        geometry=True,
        touches=(*_CORE, *_CASES, *_RESULTS, "packing/atlas/*"),
    ),
    # 26.39s, and the step D-455 was caught by -- on main, three merges and nine hours
    # after the commit that broke it, because this tier ran nowhere else.
    Step(
        "deterministic SVG rendering",
        _svg_rendering,
        fast=True,
        broad=True,
        geometry=True,
        touches=(
            *_CORE,
            "packing/atlas/*",
            "packing/devtools/*",
            "packing/cases/*",
            # It asserts facts about every Markdown file in the repository:
            # `surface_expectations` pins examples in TUTORIAL.md and SYNOPSIS.md, and
            # three checks walk `REPO.rglob("*.md")` for inline SVG targets.
            "*.md",
        ),
    ),
    # The record sweeps below are the tier's expensive half -- 598.9s of about 1,100s of
    # CI step time -- and they are on the pull-request surface anyway. They are the class
    # D-369 measured: every CI failure on that branch was a registry, a generated view or
    # a declared contract going stale, and these are what re-derives the largest of those
    # from 100 retained witnesses. A pull request that retains a witness or edits a source
    # map is exactly the change that breaks them, and before 2026-09-05 exactly the change
    # that could not find out until after the merge.
    #
    # `sweep=True` is where they run rather than whether: the pull request pays them on a
    # second runner, concurrently with everything else. What that is worth, and why it is
    # a second runner and not a wider one, is argued on `Step.sweep`.
    Step(
        "known-best atlas records and sample",
        _known_best_atlas,
        fast=True,
        broad=True,
        sweep=True,
        touches=(
            *_CORE,
            *_CASES,
            "packing/devtools/*",
            "packing/atlas/*",
            "packing/witnesses/*",
            "packing/frontier/*",
            "packing/resources/*",
        ),
    ),
    # The whole rebuild, off the pull-request surface since 2026-09-07 and on its own
    # measurement: 691.19s at `n=1..324` of the 703.28s step above, against that job's
    # 210s ceiling. It keeps the parent's `touches` for the reason the census split did
    # -- the two halves read overlapping corners of the same corpus, and the conservative
    # move on a split is to give both halves the parent's set and narrow later with a
    # measurement.
    Step(
        "known-best atlas rebuild",
        _known_best_atlas_rebuild,
        touches=(
            *_CORE,
            *_CASES,
            "packing/devtools/*",
            "packing/atlas/*",
            "packing/witnesses/*",
            "packing/frontier/*",
            "packing/resources/*",
        ),
    ),
    # Split out of the step above on 2026-09-06, and it keeps that step's attribution
    # rather than a narrower one of its own. The two halves read overlapping corners of
    # the same corpus, an over-wide pattern costs a step that need not have run while a
    # narrow one costs a verdict nobody checked, and only the second is a soundness
    # failure -- so the conservative move on a split is to give both halves the parent's
    # set and narrow later with a measurement.
    Step(
        "known-best chunk census",
        _known_best_chunk_census,
        fast=True,
        broad=True,
        sweep=True,
        touches=(
            *_CORE,
            *_CASES,
            "packing/devtools/*",
            "packing/atlas/*",
            "packing/witnesses/*",
            "packing/frontier/*",
            "packing/resources/*",
        ),
    ),
    # X-049's two censuses, 8.8s and 7.6s locally. A sweep because each re-derives a
    # retained artifact from all 324 witnesses; on the sweeps runner it runs beside the
    # prospective seed, which takes about 100s, so it adds to that job's CPU, not its wall.
    Step(
        "known-best family and contact-shade censuses",
        _known_best_family_and_shade_censuses,
        fast=True,
        broad=True,
        sweep=True,
        touches=(
            *_CORE,
            "packing/devtools/classify_known_best_families.py",
            "packing/devtools/census_atlas_contact_shades.py",
            "packing/atlas/known-best/manifest.json",
            "packing/atlas/known-best/rendering/*",
            "packing/witnesses/*",
            "packing/campaign/explorations/X049-families-data/*",
        ),
    ),
    # 0.39s locally, against 88.37s for the seed it used to share a step with. It is not
    # a sweep and does not belong on the second runner: it reads one source map.
    Step(
        "prospective n=101..324 source map",
        _prospective_source_map,
        fast=True,
        touches=(
            *_CORE,
            "packing/atlas/prospective/*",
            "packing/resources/web/*",
            "packing/devtools/map_prospective_sources.py",
        ),
    ),
    Step(
        "prospective n=101..324 safe seed",
        _prospective_atlas,
        fast=True,
        broad=True,
        sweep=True,
        touches=(
            *_CORE,
            "packing/atlas/prospective/*",
            # The generated witnesses declare a schema one level up, so the whole tree.
            "packing/witnesses/*",
            "packing/resources/web/*",
            "packing/devtools/map_prospective_sources.py",
            "packing/devtools/build_prospective_atlas.py",
        ),
    ),
    Step(
        "translation escape screen records and sample",
        _translation_escape_sample,
        fast=True,
        broad=True,
        sweep=True,
        touches=(
            *_CORE,
            "packing/atlas/known-best/*",
            "packing/witnesses/*",
            "packing/devtools/screen_translation_escape.py",
            "packing/devtools/atlas_orientation.py",
        ),
    ),
    # The whole re-screen, off the pull-request surface since 2026-09-07 and, since
    # `D-484`, on its own post-merge runner. The 134s of margin the previous note here
    # claimed against the shared 900s cap was not margin, and the control for that is one
    # commit run twice: on `831697c0` the step finished at 858.62s on post-merge run
    # 34176106076 and was killed at the cap an hour later on deep-gate run 34177317419 --
    # the same code, different runners and job selections, opposite verdicts, and the
    # surviving one 41s from red. The runner and composition effects are confounded.
    # (Run 34172652457 was killed at the cap as well, at 901.00s, but on commit
    # `28696526`: another timeout.) `D-472` is why one passing reading with that margin
    # cannot establish a reliable budget.
    #
    # What the job buys is workers rather than time: the screen is a process pool sized by
    # `PACK_JOBS`, so beside the rest of the gate at `--inner-jobs 2` it gets two, and
    # alone at `--inner-jobs 4` it gets four. What four workers cost is three hosted
    # readings -- 944s, 861s, 949s, geometric mean 917.09s, run numbers on
    # `SCREEN_BUDGET_SECONDS` -- against one local reading of 794.5s over the same 318
    # records on a four-cpu development box, which the hosted runs sit 1.08x to 1.19x
    # above. The local number is a development reading, not the one to size a job from.
    #
    # The budget is a hang detector and is sized as one, and it travels with the step:
    # `_execute_step_result` raises the cap for this step in every run that did not type
    # its own timeout, the full gate included, where it loosens one step's detector from
    # 900s to 1800s under the `full` tier's 3600s wall check. On the solo job `--only`
    # reports no tier, so there is no `gate-budgets.yaml` ceiling behind it and this
    # number is the whole guard -- which is the argument for setting it generously
    # against the measurement and not for setting it tight.
    Step(
        "single-square translation escape screen",
        _translation_escape_screen,
        budget_seconds=SCREEN_BUDGET_SECONDS,
        touches=(
            *_CORE,
            "packing/atlas/known-best/*",
            "packing/witnesses/*",
            "packing/devtools/screen_translation_escape.py",
            "packing/devtools/atlas_orientation.py",
        ),
    ),
    # 2.09s, so `fast` without `broad`: cheaper than several steps the edit tier already
    # carries, and the rule for `broad` is a cost argument, not a tier's habit.
    Step(
        "abstract size-five contact-scaffold atlas",
        _contact_scaffold_atlas,
        fast=True,
        touches=(
            *_CORE,
            "packing/atlas/enumerated/*",
            "packing/devtools/build_contact_scaffold_atlas.py",
        ),
    ),
    # 1268s measured uncapped at 137 controls (D-366), and the suite only grows. The
    # budget is that measurement plus room for the growth, not a number chosen to make
    # today's run pass; a control suite that doubles again should be re-argued, not
    # re-padded.
    #
    # One of the three steps the pull-request tier deliberately does not carry: 543.67s
    # on CI, which is the point at which a promoted step stops fitting beside the
    # behavioural suite and starts being the thing the job waits for. See the note above
    # `STEPS`.
    Step("negative controls", _negative_controls, budget_seconds=1800),
    # 9.76s.
    Step(
        "fixed-angle cell is an LP, rebuilt independently",
        _independent_lp,
        fast=True,
        broad=True,
        geometry=True,
        touches=(*_CORE, "packing/cases/trump11/*"),
    ),
    # 1209s measured on 2026-09-03 at 1607 passing tests, in the full gate at 13:47Z,
    # against the 900s shared cap the step had been dying on. The 1187s reading this
    # comment first cited is a floor and not the measurement: it was taken at 1533 passing
    # tests on a red tree -- 38 failures, 33 of them the four n = 17 packages an edit broke
    # and the same commit reverted -- and a test that fails does not run the rest of its
    # body. It is left named rather than deleted, because a budget argued from a number
    # nobody can find again is not an argument. Two earlier readings disagree and the
    # disagreement is left visible rather than averaged away: 880s on 2026-09-03 at 07:35Z
    # when the step still passed, and 910s reported by the W9 lane the same morning. CI
    # supplies only a floor too, because it kills the step at the cap rather than timing
    # it. The suite grew by roughly a hundred tests during that window -- the n = 5
    # rigidity instrument and the runner trust boundary -- which accounts for the direction
    # but not the whole spread; the local readings were taken with other work in flight.
    #
    # The budget is the measurement plus room for that uncertainty and for growth, not a
    # number chosen to make today's run pass. A suite that reaches this ceiling should be
    # re-argued, not re-padded, and the step still fails if it exceeds what it asked for.
    #
    # Re-measured on 2026-09-05 at 1781 passing tests, after the integer sweep
    # (d8733ad0) took the four retained certificate decisions out of the suite's critical
    # path: 1034s on four cores, with light editing in flight; CI's `validate`
    # job on the same tree ran in 996s on its two-core runner (run 33931098324). The 1800s
    # budget stands at about 1.7 times the local reading. A 2700s budget was
    # proposed on a 1791s measurement of the Fraction sweep the same day; that
    # measurement no longer describes the suite. The second half of that argument --
    # that 2700s "sits above the 1800s CI allows the job" -- was wrong and is struck:
    # the `validate` job declares no `timeout-minutes` and never has, so it inherits
    # GitHub's 360-minute default and there is no such ceiling (D-456).
    # No `budget_seconds` here either, and for a separate reason. This step carried an
    # 1800s exception to the shared 900s cap for as long as it ran every non-exhaustive
    # test; since BC-214 split the slow ones off it does not need one, and a step that no
    # longer needs an exception should not keep it -- the shared cap is the guard against
    # one hung test, and this step is now ordinary enough to live under it. What the lane
    # is allowed to *cost*, as against how long one hung subprocess may hang, is
    # `devtools/gate-budgets.yaml`.
    # The pull request runs four pre-collection file selections on separate runners. The
    # measured plugin assigns each module to exactly one shard, preserving every quick
    # test and its fixture boundary without importing the other shard's files.
    # Scheduling-only variants were measured and refused: default 302.70s, loadscope
    # 318.54s (+5.2%), worksteal 323.69s (+6.9%).
    Step(
        "fast behavioral tests, shard A",
        _fast_tests_a,
        fast=True,
        broad=True,
        suite_a=True,
    ),
    Step(
        "fast behavioral tests, shard B",
        _fast_tests_b,
        fast=True,
        broad=True,
        suite_b=True,
    ),
    Step(
        "fast behavioral tests, shard C",
        _fast_tests_c,
        fast=True,
        broad=True,
        suite_c=True,
    ),
    Step(
        "fast behavioral tests, shard D",
        _fast_tests_d,
        fast=True,
        broad=True,
        suite_d=True,
    ),
    # The half of the behavioural suite that costs the wall. It is the same tests under
    # the same runner, selected by the `slow` marker instead of against it, and it runs
    # in the full gate -- so nothing the pull-request surface stopped running stopped
    # running. `SLOW_TESTS` and `QUICK_TESTS` are complements within the non-exhaustive
    # suite, which is what makes that claim checkable rather than asserted.
    # It takes the whole non-exhaustive suite's budget rather than a smaller one argued
    # from today's membership: the lane is defined by a ceiling, so its membership grows
    # whenever a test crosses that ceiling, and a budget pinned to today's members would
    # have to be re-argued every time the rule admits one. Its upper bound is the suite it
    # is a subset of.
    Step(
        "slow behavioral tests",
        _slow_tests,
        budget_seconds=FAST_SUITE_BUDGET_SECONDS,
    ),
    # 1943.05s on CI, and since 2026-09-05 the only step its workflow job runs: the
    # `exhaustive` job selects it with `--only` and every other job excludes it with
    # `--skip`, so it reports its own verdict against its own budget instead of deciding
    # whether sixty other steps are reported at all (think-tr2z). It is also the one
    # step whose cost rules it out of the pull-request tier outright.
    Step(
        "exhaustive exact behavioral tests",
        _exhaustive_exact_tests,
        budget_seconds=EXHAUSTIVE_SUITE_BUDGET_SECONDS,
    ),
    Step(
        "bead tree",
        _bead_tree,
        fast=True,
        records=True,
        # The bead data lives in a sync worktree, not the tracked tree, so a bead-only
        # change produces no changed path at all -- which selects the whole gate. The
        # records are read for the deferrals they declare, each of which must name an
        # open bead. The regularization record's are read by importing
        # `default_drawings`, so the step claims that module's closure, as the state step
        # does.
        touches=(
            *_CORE,
            ".tbd/*",
            "packing/devtools/check_bead_tree.py",
            "packing/devtools/bead_state.py",
            *DEFERRAL_RECORDS,
            "packing/src/sqpack/render/*",
            *_RENDERER_HUB,
        ),
    ),
    # 0.51s on the fast path, which is what runs without `--deep`.
    Step(
        "golden basin maps (proved cases, checked against mathematics)",
        _golden_basins,
        fast=True,
        touches=(
            *_CORE,
            *_ENGINE_SRC,
            "packing/golden/*",
            "packing/frontier/*",
            "packing/devtools/check_golden_basins.py",
            # The checker anneals through the perimeter's module.
            "packing/devtools/check_soundness_perimeter.py",
        ),
    ),
    # 4.95s.
    Step(
        "basin identity",
        _canonical_identity,
        fast=True,
        touches=(
            *_CORE,
            "packing/cases/trump11/*",
            *_RESULTS,
            "packing/devtools/check_canonical.py",
        ),
    ),
    Step(
        "soft-schema validation",
        _schemas,
        fast=True,
        records=True,
        known_inputs=("packing/site-changelog.yaml", "packing/site-changelog.schema.yaml"),
    ),
    Step(
        "FN1 original-input bindings",
        _fn1_original_bindings,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/wand125_fn1_bindings.py",
            "packing/devtools/audit_wand125_declared_net.py",
            "packing/devtools/acquire_source.py",
            "packing/devtools/retained_data.py",
            "packing/resources/web/wand125-fn1-input-bindings-2026-10-07/*",
            "packing/resources/web/wand125-mixed-bounds-check2-2026-10-06/*",
        ),
    ),
    Step(
        "class records do not claim the unconditional bound",
        _class_record_claims,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            *_RESULTS,
            *_CASES,
            "packing/devtools/check_class_record_claims.py",
            # The sweep enumerates the tracked JSON through it, so which files it reads
            # is this module's answer and not the check's own.
            "packing/devtools/repo_scope.py",
            "packing/src/sqpack/fractional/corner_clip.py",
        ),
    ),
    Step(
        "retained JSON is one record per line",
        _retained_json_layout,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            # Any tracked JSON can cross the threshold, and `biome.json` says which are
            # Biome's rather than a retained result's.
            "*.json",
            "packing/devtools/check_retained_json.py",
            "packing/devtools/retained-json.yaml",
            "packing/devtools/repo_scope.py",
            "packing/src/sqpack/retained_json.py",
        ),
    ),
    Step(
        "derivation (needs sympy)",
        _derivation,
        fast=True,
        touches=(*_CORE, "packing/cases/trump11/*"),
    ),
    # 2.19s and 14.94s, both `broad` for the toolchain rather than for their own cost:
    # the first needs the built engine and the second runs clippy and rustfmt. Until
    # 2026-09-05 no pull request compiled this crate at all, so a Rust change was linted
    # and selftested for the first time after it had merged.
    Step(
        "search engine (sqsearch)",
        _search_engine,
        fast=True,
        broad=True,
        needs_engine=True,
        touches=(*_ENGINE_SRC, *_GATE),
    ),
    Step(
        "lint floor (rust)",
        _rust_quality,
        fast=True,
        broad=True,
        touches=(
            *_ENGINE_SRC,
            "packing/devtools/check_rust_floor.py",
            "packing/tests/test_rust_floor_contract.py",
            *_GATE,
        ),
    ),
    # The clean-room measure verifier (think-gpe0): its crate's lint, tests and release
    # build, then the quick differential against the exact oracle and the mutation
    # controls. Broad for the toolchain, like the exact crate beside it.
    Step(
        "measure verifier Rust (sqverify-fast)",
        _rust_measure_verifier,
        fast=True,
        broad=True,
        measure_verifier=True,
        touches=_MEASURE_VERIFIER_SRC,
    ),
    # The optional native n17 kernel: its crate's floor and release build, then the bitwise
    # replay against the Python pilot. It shares the measure verifier's job, which caches
    # both crates' builds; cold, it cost 52.83s, too much for the saturated checks queue.
    Step(
        "n17 branch-and-bound native (Rust)",
        _rust_n17_bb_native,
        fast=True,
        broad=True,
        measure_verifier=True,
        touches=(
            *_CORE,
            "packing/n17bb_native/*",
            "packing/devtools/build_n17_bb_native.py",
            "packing/devtools/n17_bb_native.py",
            "packing/devtools/pilot_n17_subpattern_bb.py",
            "packing/devtools/check_n17_capacity_one_cover.py",
            "packing/devtools/select_n17_sub_patterns.py",
            "packing/tests/test_n17_bb_native.py",
            "packing/tests/test_n17_bb_native_edges.py",
            "packing/tests/test_build_n17_bb_native.py",
            *_PYTEST_CONFTESTS,
            "packing/devtools/check_rust_floor.py",
            "packing/tests/test_rust_floor_contract.py",
            # What the pilot and its replay tests import beneath the names above.
            "packing/devtools/check_n17_contact_chart.py",
            "packing/devtools/check_n17_endpoint_feasibility.py",
            "packing/devtools/check_n17_root_certificate.py",
            "packing/devtools/check_rational_witness_independent.py",
            "packing/devtools/import_half_angle_witness.py",
            "packing/devtools/provenance.py",
        ),
    ),
    Step(
        "n17 kernel verifier (Rust)",
        _rust_n17_kernel_verifier,
        fast=True,
        broad=True,
        measure_verifier=True,
        touches=(
            *_CORE,
            "packing/n17_kernel_verify/*",
            "packing/devtools/verify_n17_kernel_certificate.py",
            "packing/devtools/check_n17_capacity_one_cover.py",
            "packing/campaign/explorations/X048-session-168-pilots/audit-verifier-rewrites/fixture-w7-bins8/*",
            "packing/devtools/check_rust_floor.py",
            "packing/tests/test_n17_kernel_gate.py",
            "packing/tests/test_rust_floor_contract.py",
        ),
    ),
    # The full oracle and control set, deferred on its cost: 72.8 s single threaded on an
    # idle four-cpu box, against the quick set the pull request runs above.
    Step(
        "measure verifier full controls (sqverify-fast)",
        _rust_measure_verifier_full,
        touches=_MEASURE_VERIFIER_SRC,
    ),
    Step(
        "exact rectangle Rust geometry",
        _rust_exact_geometry,
        fast=True,
        broad=True,
        touches=(*_EXACT_GEOMETRY_SRC, "packing/tests/test_validation_cli.py"),
    ),
    # 13.82s.
    Step(
        "Trump exact branchwise linearized cones",
        _trump_cones,
        fast=True,
        broad=True,
        geometry=True,
        touches=(*_CORE, "packing/cases/trump11/*", *_RESULTS),
    ),
    # 0.49s and 0.34s: two replays of a retained certificate, cheap enough for the edit
    # tier on the same rule as the scaffold atlas above.
    Step(
        "H-041 Stromquist repaired-cover exact certificate",
        _stromquist_repair,
        fast=True,
        touches=(
            *_CORE,
            "packing/cases/stromquist/*",
            *_RESULTS,
            "packing/resources/papers/*",
        ),
    ),
    Step(
        "H-010 Stromquist printed-cover exact rejection",
        _stromquist_rejection,
        fast=True,
        touches=(
            *_CORE,
            "packing/cases/stromquist/*",
            *_RESULTS,
            "packing/resources/papers/*",
        ),
    ),
    Step(
        "exact verification",
        _exact_verification,
        fast=True,
        # PR110 run34154326299: a 42s launch delay leaves a 41s exact-only tail.
        # VE-004 measures starting it sooner after VE-003's retained setup failure.
        start_early=True,
        touches=(
            *_CORE,
            *_CASES,
            "packing/witnesses/*",
            "packing/frontier/*",
            "packing/devtools/check_basic_bounds.py",
            "packing/devtools/dilation_corollary.py",
            "packing/devtools/decide_certificate.py",
            "packing/devtools/generate_known_best_n011_rational_control.py",
            "packing/devtools/check_rational_witness_independent.py",
            # `cases.gobel_strip.verify_exact` reads the Ryxu report history through
            # `devtools.register_ryxu_reports`, whose closure enters the renderer hub.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "Route S compression admission checkpoint is consistent",
        _threshold_compression_admission,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/cases/n11_threshold_certificate/certificate.json",
            "packing/cases/n11_threshold_certificate/certificate-191-50-net720.json",
            "packing/cases/n11_threshold_certificate/t-026-net720-dilation-limit-corollary.json",
            "packing/cases/n11_threshold_certificate/certificate-191-50-net1440.json",
            "packing/cases/n11_threshold_certificate/t-026-dilation-limit-corollary.json",
            "packing/cases/n11_threshold_certificate/route-s-compression-admission.json",
            "packing/cases/n11_threshold_certificate/route-s-compression-admission-receipt.json",
            "packing/devtools/admit_threshold_compression.py",
            "packing/devtools/decide_threshold_certificate.py",
        ),
    ),
    # The whole grid replay, off the pull-request surface since 2026-09-07 and on its own
    # measurement: 34.81s at `n=1..324` inside a step that was 133.4s of a 189.09s
    # `checks` job with a 195s ceiling. It keeps the parent step's `touches` for the
    # reason the atlas rebuild did -- the two halves read the same frontier, and the
    # conservative move on a split is to give both halves the parent's set and narrow
    # later with a measurement.
    Step(
        "exact rational grid replay",
        _exact_grid_replay,
        touches=(
            *_CORE,
            *_CASES,
            "packing/witnesses/*",
            "packing/frontier/*",
            "packing/devtools/check_basic_bounds.py",
            "packing/devtools/dilation_corollary.py",
            "packing/devtools/decide_certificate.py",
            "packing/devtools/generate_known_best_n011_rational_control.py",
            "packing/devtools/check_rational_witness_independent.py",
        ),
    ),
    # T-024's limit records replay their five source conditions over 721 and 1441
    # directions, 173s and 352s on one core; the docstring on `_finer_net_limit_record`
    # carries the measurements and the cheap stand-in the pull-request surface keeps.
    # Each touches what `exact verification` touches. `dilation_corollary` imports both
    # deciders, so each of the four limit-record steps claims both.
    Step(
        "finer-net dilation-limit record, 720 steps",
        _finer_net_limit_record_720,
        touches=(
            *_CORE,
            *_CASES,
            "packing/frontier/*",
            "packing/devtools/dilation_corollary.py",
            "packing/devtools/decide_certificate.py",
            "packing/devtools/decide_threshold_certificate.py",
        ),
    ),
    Step(
        "finer-net dilation-limit record, 1440 steps",
        _finer_net_limit_record_1440,
        touches=(
            *_CORE,
            *_CASES,
            "packing/frontier/*",
            "packing/devtools/dilation_corollary.py",
            "packing/devtools/decide_certificate.py",
            "packing/devtools/decide_threshold_certificate.py",
        ),
    ),
    # T-026's two limit records do the same over threshold atoms, and their replay is the
    # threshold exact sweep: 618s and 919s on one core, measured on the branch that
    # registered the result. `_threshold_limit_record` carries the reading and the
    # pull-request stand-in. Each touches what the point records touch, with the
    # threshold decider in place of the point one.
    Step(
        "threshold dilation-limit record, 720 steps",
        _threshold_limit_record_720,
        touches=(
            *_CORE,
            *_CASES,
            "packing/frontier/*",
            "packing/devtools/dilation_corollary.py",
            "packing/devtools/decide_certificate.py",
            "packing/devtools/decide_threshold_certificate.py",
        ),
    ),
    Step(
        "threshold dilation-limit record, 1440 steps",
        _threshold_limit_record_1440,
        touches=(
            *_CORE,
            *_CASES,
            "packing/frontier/*",
            "packing/devtools/dilation_corollary.py",
            "packing/devtools/decide_certificate.py",
            "packing/devtools/decide_threshold_certificate.py",
        ),
    ),
    Step(
        "verifier perturbation limits",
        _verifier_limits,
        fast=True,
        touches=(*_CORE, "packing/cases/trump11/*"),
    ),
    # D-355's measured case: a two-file edit to the rigidity assessor was verified with a
    # 979.79s full gate, and these three are what such an edit can reach.
    #
    # 0.53s: a hundred frontmatter blocks and one replay of the n=29 source.
    Step(
        "frontier corpus",
        _frontier_corpus,
        fast=True,
        touches=(
            *_CORE,
            "packing/frontier/*",
            "packing/cases/kingbird29/*",
            "packing/resources/papers/*",
        ),
    ),
    Step(
        "frontier rigidity assessed here",
        _frontier_rigidity,
        fast=True,
        touches=(
            *_CORE,
            "packing/frontier/*",
            "packing/devtools/assess_frontier_rigidity.py",
            # `SCREEN` is atlas/known-best/translation-escape-screen.json, and the pinned
            # rigid/not-rigid/undetermined counts are exactly what changing it moves.
            "packing/atlas/known-best/*",
        ),
    ),
    Step(
        "generated tables in sync with frontier/",
        _generated_tables,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/frontier/*",
            "packing/devtools/render_research_tables.py",
            "packing/devtools/render_certificate_reach.py",
            "packing/src/sqpack/fractional/certificate.py",
            # `MAIN` is the n=11 research report, read and compared cell by cell; the
            # step exists to catch a hand-edited table in exactly that file.
            "docs/*",
            # The tables renderer imports `check_source_coverage`, whose closure enters
            # the renderer hub.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "strategy catalogues",
        _strategy_catalogues,
        fast=True,
        records=True,
        touches=(*_CORE, "packing/frontier/*"),
    ),
    Step(
        "defect log",
        _defect_log,
        fast=True,
        records=True,
        touches=(
            "packing/defects.yaml",
            "packing/defects.schema.yaml",
            "defects.md",
            *_CORE,
            "packing/devtools/render_defects.py",
            "packing/devtools/check_generated_markdown.py",
            ".flowmarkignore",
            "*.md",
        ),
    ),
    Step(
        "skills mirrored between .agents and .claude",
        _skills_mirrored,
        fast=True,
        records=True,
        # The mirrored list is a Make variable, so the Makefile is part of the contract.
        touches=("Makefile", ".agents/*", ".claude/*", *_GATE),
    ),
    Step(
        "X-027 mathematics parses with pinned KaTeX",
        _x027_math,
        fast=True,
        records=True,
        touches=(
            *_X027_MATH,
            *_CORE,
            "packing/devtools/check_katex.py",
            "packing/devtools/node/check-katex.mjs",
            "packing/devtools/check_math_spans.py",
            "packing/devtools/render_n11_lower_bounds_explainer.py",
            "packing/pyproject.toml",
            "packing/uv.lock",
            "vendor/kpress",
            "vendor/kpress/*",
            # The explainer is a member of the renderer hub.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "documentation and release impact agree",
        _documentation_and_release,
        fast=True,
        records=True,
        known_inputs=("packing/site-changelog.yaml", "packing/site-changelog.schema.yaml"),
    ),
    Step("README agrees with the directory", _readme, fast=True, records=True),
    Step(
        "migrated Markdown writes its math as LaTeX",
        _math_markup,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            # Any Markdown file can be listed in the register, and `fnmatch` lets `*`
            # cross separators, so this claims every one of them.
            "*.md",
            "packing/devtools/math-markup.yaml",
            "packing/devtools/check_math_markup.py",
            "packing/devtools/migrate_math.py",
            "packing/devtools/check_math_spans.py",
            "packing/devtools/repo_scope.py",
            # The ratchet sorts generated views and exclusions by these two.
            "docs/project/document-map.yaml",
            ".flowmarkignore",
            # `migrate_math` imports `check_katex` lazily, and the check's own path never
            # takes that branch (PR 496 review G5, settled statically and by import
            # trace); the closure claims it anyway, as it claims every lazy import.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "no Markdown table row has more cells than its header",
        _table_cells,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            # It reads every Markdown file the formatter rewrites.
            "*.md",
            "packing/devtools/check_table_cells.py",
            "packing/devtools/check_math_spans.py",
            "packing/devtools/repo_scope.py",
            ".flowmarkignore",
            ".gitmodules",
        ),
    ),
    Step(
        "archive annotation census agrees with the archive",
        _archive_annotations,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_archive_annotations.py",
            "packing/devtools/repo_scope.py",
            # `fnmatch` lets `*` cross separators, so this is the whole archive at every
            # depth: the transcriptions, the census README, and the contributed packets
            # the coverage guard sweeps.
            "packing/resources/*",
        ),
    ),
    Step(
        "AGENTS.md mirrors the operating rules",
        _operating_rules,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "AGENTS.md",
            "CLAUDE.md",
            "operating-rules.md",
            "packing/devtools/render_operating_rules.py",
        ),
    ),
    Step(
        "agenda map agrees with the agendas",
        _agenda_map,
        fast=True,
        records=True,
        touches=(
            "packing/campaign/agendas/*",
            "packing/campaign/agenda-map.md",
            "packing/campaign/schemas/agenda.schema.yaml",
            "packing/devtools/render_agenda_map.py",
            *_CORE,
        ),
    ),
    # 23.54s, so it stays out of `--edit`. That used to follow from `fast=False` alone --
    # `_select_steps` filters to the fast steps before `broad` is consulted, so the flag
    # was once set here and did nothing. Now that the step is in the pull-request tier the
    # flag is what keeps it out of the edit loop, which is the job it was written for.
    Step(
        "D-034's n=5 identity pair still reproduces",
        _n5_identity_pair,
        fast=True,
        broad=True,
        geometry=True,
        touches=(
            *_CORE,
            "packing/devtools/build_n5_identity_pair.py",
            "packing/devtools/check_golden_basins.py",
            "packing/devtools/check_soundness_perimeter.py",
            "packing/campaign/series/*/results/bc-083-n5-identity-pair.json",
        ),
    ),
    Step(
        "the decimal route still cannot price an exact pose",
        _exact_construction_price,
        fast=True,
        broad=True,
        geometry=True,
        touches=(
            *_CORE,
            "packing/witnesses/*",
            "packing/atlas/known-best/contact-structures.json",
            "packing/devtools/price_exact_construction.py",
            "packing/campaign/series/*/results/bc-049-exact-construction-price.json",
        ),
    ),
    Step(
        "work accounting agrees on one unit",
        _work_accounting,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/atlas/known-best/contact-full-cell-control.json",
            "packing/devtools/audit_work_accounting.py",
            "packing/campaign/series/*/results/bc-017-work-accounting.json",
        ),
    ),
    Step(
        "assembly coverage agrees with the contract",
        _assembly_coverage,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/atlas/known-best/chunk-components.json",
            "packing/atlas/known-best/contact-assembly-grammar.yaml",
            "packing/atlas/known-best/manifest.json",
            "packing/witnesses/*",
            "packing/devtools/certify_assembly_coverage.py",
            "packing/devtools/census_chunk_taxonomy.py",
            "packing/campaign/series/*/results/bc-019-assembly-coverage.json",
        ),
    ),
    Step(
        "chunk taxonomy agrees with the corpus",
        _chunk_taxonomy,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/atlas/known-best/chunk-components.json",
            "packing/atlas/known-best/manifest.json",
            "packing/witnesses/*",
            "packing/devtools/census_chunk_taxonomy.py",
            "packing/campaign/series/*/results/bc-024-chunk-taxonomy.json",
        ),
    ),
    Step(
        "session clocks are readable",
        _session_clocks,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/campaign/agent-sessions/*",
            "packing/campaign/schemas/agent-session.schema.yaml",
            "packing/devtools/check_session_clocks.py",
        ),
    ),
    Step(
        "n=5 rigidity certificates still verify",
        _n5_rigidity_certificates,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/assess_n5_rigidity.py",
            *_CASES,
            "packing/campaign/series/*/results/bc-049-n5-rigidity-certificates.json",
        ),
    ),
    Step(
        "every session's cost is attributed",
        _session_close,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/close_session.py",
            "packing/devtools/codex_task_tree_delta.py",
            "packing/devtools/check_session_rollups.py",
            "packing/devtools/render_pr_rollup.py",
            "packing/devtools/codex_log_rollup.py",
            "packing/devtools/significance.py",
            "packing/campaign/agent-sessions/*.md",
            "packing/campaign/resource-usage/*.yaml",
            "packing/campaign/schemas/codex-task-tree-delta.schema.yaml",
            "packing/campaign/schemas/session-close-report.schema.yaml",
        ),
    ),
    Step(
        "the branch cost rollup renders",
        _pr_rollup,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/render_pr_rollup.py",
            "packing/devtools/codex_task_tree_delta.py",
            "packing/devtools/check_session_rollups.py",
            "packing/devtools/codex_log_rollup.py",
            "packing/devtools/significance.py",
            "packing/campaign/agent-sessions/*.md",
            "packing/campaign/resource-usage/*.yaml",
            "packing/campaign/schemas/codex-task-tree-delta.schema.yaml",
        ),
    ),
    Step(
        "control anchors still resolve",
        _control_anchors,
        fast=True,
        records=True,
        # The control runner it imports reaches the renderer hub through the SQUISH
        # confirmation and `check_case_prose`.
        touches=(*_CORE, "packing/devtools/controls.yaml", *_RENDERER_HUB),
    ),
    Step(
        "tier ceilings are declared and not slack",
        _gate_budgets,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_gate_budgets.py",
            "packing/devtools/check_pr_wall.py",
            "packing/devtools/bead_state.py",
            "packing/devtools/gate-budgets.yaml",
            # The step also checks that the guide still names every tier, so editing the
            # guide has to be able to fail it.
            "development.md",
            # And it reads which tiers a pull request runs, and whether each aggregator
            # still runs the wall check, from the workflows themselves.
            ".github/workflows/packing-validation.yml",
            ".github/workflows/pages.yml",
        ),
    ),
    Step(
        "the borrowed lower bounds re-derive",
        _nagamochi_bounds,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_nagamochi_bounds.py",
            "packing/frontier/n-*.md",
            "packing/frontier/evidence.yaml",
            # The prose counts it holds to the records: the frontier README's open-case
            # sentence and the register's own citation counts in results.yaml.
            "packing/frontier/README.md",
            "packing/frontier/results.yaml",
        ),
    ),
    Step(
        "regularized atlas views match their index",
        _regularized_atlas,
        fast=True,
        records=True,
        # `upper_bound_packets` imports `check_source_coverage`, whose closure enters the
        # renderer hub; the three regularized-atlas steps claim it for that reason.
        touches=(
            *_CORE,
            "packing/devtools/regularize_axis_components.py",
            "packing/devtools/regularize_author_view.py",
            "packing/devtools/check_half_angle_area.py",
            "packing/resources/web/evand-issue914-2026-11-05/**/s304_1105_regularized.*",
            "packing/atlas/known-best/regularized-atlas-index.schema.yaml",
            "packing/devtools/census_atlas_contact_shades.py",
            "packing/devtools/check_rational_witness_independent.py",
            "packing/devtools/upper_bound_packets.py",
            "packing/atlas/known-best/regularized/*",
            "packing/atlas/known-best/manifest.json",
            "packing/witnesses/*",
            # Each drawn view's side is held to its case record's verified upper bound.
            "packing/frontier/n-*.md",
            *_RENDERER_HUB,
        ),
    ),
    # The whole re-derivation behind the digest check above, deferred on its measured
    # cost (about 800 cpu-seconds). It reads everything the regularizer imports as well
    # as what the check above compares, so its patterns are a superset of that step's.
    Step(
        "regularized atlas views re-derive exactly",
        _regularized_atlas_verify,
        touches=(
            *_CORE,
            "packing/devtools/regularize_axis_components.py",
            "packing/devtools/regularize_author_view.py",
            "packing/devtools/check_half_angle_area.py",
            "packing/resources/web/evand-issue914-2026-11-05/**/s304_1105_regularized.*",
            "packing/devtools/census_atlas_contact_shades.py",
            "packing/devtools/check_rational_witness_independent.py",
            "packing/devtools/upper_bound_packets.py",
            "packing/atlas/known-best/regularized/*",
            "packing/atlas/known-best/manifest.json",
            "packing/witnesses/*",
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "regularized atlas drawings match their index",
        _regularized_atlas_drawings,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/render_regularized_atlas.py",
            "packing/devtools/render_frontier_page.py",
            "packing/devtools/build_known_best_atlas.py",
            "packing/devtools/regularize_axis_components.py",
            "packing/src/sqpack/render/*",
            "packing/atlas/known-best/regularized/*",
            "packing/witnesses/known-best/*",
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "default pictures improve on their house drawings",
        _default_drawings,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/src/sqpack/render/*",
            "packing/atlas/known-best/default-drawings.json",
            "packing/atlas/known-best/default-drawings.schema.yaml",
            "packing/atlas/known-best/regularized/*",
            "packing/witnesses/known-best/*",
            "packing/frontier/n-*.md",
            "docs/project/policies/regularization-policy.md",
            *_RENDERER_HUB,
        ),
    ),
    Step(
        REGULARIZATION_STATE_STEP,
        _regularization_state,
        fast=True,
        records=True,
        # It imports what the step above does, through the axis tool's constants, so it
        # claims the same closure; it reads the record, the index and the retained run
        # evidence every settlement rests on (review G1 of #644), and of the witnesses
        # only which ones the change alters against its base, with the base's record
        # (review C3 of #660). Its message dates the rule from `select_houses`. For each
        # house the change moves it decides the flip pose again from the default
        # picture's rendering and holds the flip record to it, and it reads the file
        # that records the owner's word for each exemption.
        touches=(
            *_CORE,
            "packing/atlas/known-best/default-drawings.json",
            "packing/atlas/known-best/default-drawings.schema.yaml",
            "packing/atlas/known-best/flip-regularization.json",
            "packing/atlas/known-best/rendering/*",
            "packing/atlas/known-best/regularized/*",
            "packing/cases/regularized_drawings/*",
            "packing/witnesses/known-best/*",
            "packing/devtools/select_houses.py",
            "docs/project/policies/regularization-policy.md",
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "flip regularization record is current",
        _flip_regularization,
        fast=True,
        records=True,
        # It reads `default-drawings.json` through `default_drawings.regularized_defaults`,
        # which holds it to the layer's index, so it claims what that module imports.
        touches=(
            *_CORE,
            "packing/atlas/known-best/flip-regularization.json",
            "packing/atlas/known-best/flip-regularization.schema.yaml",
            "packing/atlas/known-best/default-drawings.json",
            "packing/atlas/known-best/rendering/*",
            "packing/atlas/known-best/regularized/*",
            "packing/devtools/flip_regularization.py",
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "exact-side register is current",
        _exact_side_register,
        fast=True,
        records=True,
        # The register's inputs: every case record and the results register, the two
        # intake ledgers, the packets of T-244, T-246 and n = 83, and the Kingbird
        # receipts that pin and measure n = 83's picture. It reads `PENDING_ADOPTION`
        # through `select_houses`, whose import closure enters the renderer family through
        # `check_results`, so it claims that family whole, as the step above does.
        touches=(
            *_CORE,
            "packing/frontier/exact-side-register.json",
            "packing/frontier/exact-side-register.schema.yaml",
            "packing/frontier/n-*.md",
            "packing/frontier/results.yaml",
            "packing/campaign/issue-intake/upper-bounds-20261016/exact-sides.json",
            "packing/campaign/issue-intake/upper-bounds-issue804-20261025/exact-sides.json",
            "packing/resources/web/hyukdongkim-exact-forms-2026-10-25/facts/exact-forms.json",
            "packing/resources/web/evand-exact-data-2026-10-12/acquisition/release.json",
            "packing/resources/web/evand-exact-data-2026-10-12/acquisition/release/s29/*",
            "packing/resources/web/known-best-packings/receipts/*",
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "the Lean replay receipt for s(k^2-2) = k holds",
        _chelokot_lean_replay,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/replay_chelokot_lean.py",
            "packing/campaign/series/series-000-smoke-and-calibration/results/chelokot-lean-replay/*",
        ),
    ),
    Step(
        "the vendored regularizer matches its manifest",
        _vendored_evand,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "vendor/evand-regularize/*",
            "packing/devtools/check_vendored_evand.py",
        ),
    ),
    Step(
        "the register's reliance on T-007 is inventoried",
        _t007_consumer_audit,
        fast=True,
        records=True,
        # Everything the audit reads: the case records, register and prose under
        # frontier/, the archived sources it cites by line, the documents and generators
        # it scans, the workbench page's bound citations (`site_data`), and the gate
        # checker whose case reader and Theorem 2 it imports.
        touches=(
            *_CORE,
            "packing/devtools/audit_t007_consumers.py",
            "packing/devtools/check_nagamochi_bounds.py",
            "packing/campaign/series/series-000-smoke-and-calibration/results/t007-consumer-audit.json",
            "packing/frontier/*",
            "packing/resources/papers/*",
            "packing/resources/web/*",
            "packing/atlas/known-best/bound-citations.json",
            "packing/devtools/templates/*",
            "packing/devtools/generate_frontier_case.py",
            "packing/devtools/render_overview.py",
            "docs/project/research/*",
            "README.md",
            "TUTORIAL.md",
            "TUTORIAL-ADVANCED.md",
        ),
    ),
    Step(
        "the inventory agrees with the register",
        _evidence_inventory,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/render_evidence_inventory.py",
            "packing/devtools/render_verifiers.py",
            "packing/devtools/render_case_verifiers.py",
            "packing/devtools/verifier_registry.py",
            "packing/frontier/evidence.yaml",
            "packing/frontier/verifiers.yaml",
            "packing/frontier/results.yaml",
            "packing/frontier/n-*.md",
            "packing/frontier/INVENTORY.md",
            "packing/frontier/VERIFIERS.md",
        ),
    ),
    Step(
        "results rungs are earned and the view agrees",
        _results_register,
        fast=True,
        records=True,
        # The register names arbitrary artifact, control, and review paths. An empty
        # attribution selects this subsecond step for every change, so a rename or
        # deletion cannot evade its existence checks.
        touches=(),
    ),
    Step(
        "exact certificates are named by their records",
        _certificate_citations,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_certificate_citations.py",
            "packing/cases/*/verify_exact.py",
            "packing/frontier/n-*.md",
            "packing/frontier/evidence.yaml",
        ),
    ),
    Step(
        "rung figures agree with their certificates",
        _rung_figures,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            *_CASES,
            "packing/devtools/check_rung_figures.py",
            "packing/frontier/results.yaml",
            "packing/frontier/evidence.yaml",
            "packing/defects.yaml",
        ),
    ),
    Step(
        "standings agree with the bounds their entries state",
        _standing,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_standing.py",
            "packing/devtools/render_recent_results.py",
            "packing/devtools/build_bound_citations.py",
            "packing/devtools/check_results.py",
            "packing/devtools/result_credit.py",
            "packing/frontier/results.yaml",
            "packing/frontier/evidence.yaml",
            "packing/frontier/n-*.md",
            "packing/resources/bibliography.yaml",
            # `check_results` is a member of the renderer hub.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "SQUISH update certification binds complete reviewed inputs",
        _squish_update_certification,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/squish_followup_packets.py",
            "packing/devtools/squish_upper_bound_packets.py",
            "packing/devtools/import_half_angle_witness.py",
            "packing/devtools/check_rational_witness_independent.py",
            "packing/devtools/retained_data.py",
            "packing/resources/web/squish-401-update-2026-10-07/**",
            "packing/witnesses/squish-401-update-2026/**",
        ),
    ),
    Step(
        "SQUISH second update certification binds complete reviewed inputs",
        _squish_second_update_certification,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/squish_second_update_confirmation.py",
            "packing/devtools/squish_second_update_house_links.py",
            "packing/devtools/squish_second_update_packets.py",
            "packing/devtools/squish_followup_packets.py",
            "packing/devtools/squish_upper_bound_packets.py",
            "packing/devtools/import_half_angle_witness.py",
            "packing/devtools/check_rational_witness_independent.py",
            "packing/src/sqpack/witness.py",
            "packing/witnesses/witness.schema.yaml",
            "packing/resources/web/squish-422-second-update-2026-10-07/**",
            "packing/witnesses/squish-422-second-update-2026/**",
            # The packets module imports `check_case_prose`, whose closure enters the
            # renderer hub.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "rational refinement custody binds complete replay inputs",
        _refinement_custody,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/refinement_*.py",
            "packing/devtools/squish_upper_bound_packets.py",
            "packing/devtools/import_half_angle_witness.py",
            "packing/devtools/check_rational_witness_independent.py",
            "packing/devtools/retained_data.py",
            "packing/hosted/refinement-evidence-425-428-v1.yaml",
            "packing/resources/web/rehwaldt-couzo-refinements-2026-10-07/**",
            "packing/resources/web/rehwaldt-n68-refinement-2026-10-07/**",
            "packing/witnesses/known-best/n-068.yaml",
            "packing/witnesses/known-best/n-105.yaml",
            "packing/witnesses/known-best/n-292.yaml",
        ),
    ),
    Step(
        "result requests name registered results",
        _result_requests,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_requests.py",
            "packing/devtools/result_status.py",
            "packing/campaign/result-requests.yaml",
            "packing/campaign/schemas/result-requests.schema.yaml",
            "packing/frontier/results.yaml",
            "packing/frontier/evidence.yaml",
            # `result_status` reaches `check_results`, a member of the renderer hub.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "case prose agrees with its own front matter",
        _case_prose,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_case_prose.py",
            "packing/devtools/check_rung_figures.py",
            "packing/devtools/state_ai_assistance.py",
            "packing/frontier/n-*.md",
            "packing/frontier/source-coverage.yaml",
            "packing/resources/bibliography.yaml",
            "packing/resources/web/kingbird-squares-in-squares*",
            # The checker imports `migrate_math`, which enters the renderer hub.
            *_RENDERER_HUB,
        ),
    ),
    Step(
        "reader prose credits and links, without audit mechanics",
        _prose_ceremony,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_prose_ceremony.py",
            "packing/devtools/prose-ceremony.yaml",
            "packing/devtools/register_prose.py",
            "packing/devtools/templates/*-article.md",
            "packing/frontier/results.yaml",
            "packing/frontier/n-*.md",
            "packing/frontier/README.md",
            "packing/frontier/STATUS.md",
            "README.md",
            "TUTORIAL.md",
            "conventions.md",
            "epistemics.md",
        ),
    ),
    Step(
        "terminal sessions name what they cost",
        _session_rollups,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_session_rollups.py",
            "packing/devtools/codex_task_tree_delta.py",
            "packing/devtools/codex_log_rollup.py",
            "packing/campaign/agent-sessions/*.md",
            "packing/campaign/resource-usage/*.yaml",
            "packing/campaign/schemas/agent-session.schema.yaml",
            "packing/campaign/schemas/codex-task-tree-delta.schema.yaml",
        ),
    ),
    Step(
        "terminal sessions name the gate that certified them",
        _session_gate,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/check_session_gate.py",
            "packing/campaign/agent-sessions/*.md",
            "packing/campaign/schemas/agent-session.schema.yaml",
        ),
    ),
    Step(
        "Goebel's family reaches the sizes it reaches",
        _gobel_family,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/devtools/price_gobel_family.py",
            "packing/cases/gobel40/*",
            "packing/frontier/n-*.md",
            "packing/campaign/series/*/results/bc-049-gobel-family-coverage.json",
        ),
    ),
    Step(
        "n=40 rigidity bracket still reproduces",
        _n40_rigidity_bracket,
        touches=(
            *_CORE,
            "packing/devtools/assess_n40_rigidity.py",
            "packing/devtools/assess_n5_rigidity.py",
            "packing/devtools/n40_rays.py",
            *_CASES,
            "packing/campaign/series/*/results/bc-049-n40-rigidity-bracket.json",
        ),
    ),
    # 0.34s, and `broad` only because it needs the engine built.
    Step(
        "differential: search energy vs validity oracle",
        _differential,
        fast=True,
        broad=True,
        needs_engine=True,
        touches=(*_CORE, *_ENGINE_SRC, "packing/devtools/check_search_differential.py"),
    ),
    Step(
        "provenance: recorded commits are reachable",
        _provenance,
        fast=True,
        # Also depends on git history and where HEAD points, which no path expresses. An
        # empty changed-path set already selects the whole gate, so that is bounded.
        touches=(*_CORE, *_RESULTS),
    ),
    Step(
        "campaign record",
        _campaign_record,
        fast=True,
        records=True,
        touches=(
            *_CORE,
            "packing/campaign/*",
            "packing/frontier/*",
            "packing/defects.yaml",
            "packing/devtools/check_declared_commands.py",
        ),
    ),
)


def _positive_integer(name: str, value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise UsageError(f"{name} must be a positive integer, got {value!r}") from error
    if parsed <= 0:
        raise UsageError(f"{name} must be a positive integer, got {value!r}")
    return parsed


def _positive_seconds(name: str, value: str) -> float:
    try:
        parsed = float(value)
    except ValueError as error:
        raise UsageError(
            f"{name} must be a positive number of seconds, got {value!r}"
        ) from error
    if not math.isfinite(parsed) or parsed <= 0:
        raise UsageError(f"{name} must be a positive number of seconds, got {value!r}")
    return parsed


def _environment_flag(name: str) -> bool:
    value = os.environ.get(name, "0")
    if value not in {"0", "1"}:
        raise UsageError(f"{name} must be 0 or 1, got {value!r}")
    return value == "1"


def _worktree_environment(
    environment: dict[str, str],
    *,
    project_root: Path,
    workbench_root: Path,
    source_root: Path | None = None,
) -> dict[str, str]:
    """Ensure child subprocesses import from `project_root` in linked worktrees.

    When `packing/.venv` is symlinked or editable-installed from the main checkout,
    `sqpack.__file__` lives in the main checkout while `PROJECT_ROOT` resolved from
    `Path.cwd()` points at the linked worktree. Setting `PACKING_PROJECT_ROOT` and
    prepending the worktree's source roots to `PYTHONPATH` keeps every subprocess
    validating the linked worktree rather than the main checkout.
    """
    resolved_project = project_root.resolve()
    resolved_source = (
        Path(__file__).resolve().parents[3] if source_root is None else source_root.resolve()
    )
    if resolved_project == resolved_source:
        return environment
    updated = dict(environment)
    updated.setdefault("PACKING_PROJECT_ROOT", str(resolved_project))
    required = [
        str(resolved_project),
        str(resolved_project / "src"),
        str(workbench_root.resolve() / "tools"),
    ]
    existing = [entry for entry in updated.get("PYTHONPATH", "").split(os.pathsep) if entry]
    merged = [*required, *(entry for entry in existing if entry not in required)]
    updated["PYTHONPATH"] = os.pathsep.join(merged)
    return updated


def _validation_environment(
    source: dict[str, str] | None = None,
    *,
    host_system: str | None = None,
    cairo_library_directories: Sequence[Path] | None = None,
) -> dict[str, str]:
    """Return the child environment, adding a discovered Homebrew Cairo path on macOS.

    An explicitly present `DYLD_FALLBACK_LIBRARY_PATH`, including an empty value, is a
    developer choice and wins. The narrow library-existence probe avoids changing Linux,
    non-Homebrew macOS hosts, or a machine that does not need the workaround.
    """
    environment = dict(os.environ if source is None else source)
    if (
        host_system or platform.system()
    ) != "Darwin" or "DYLD_FALLBACK_LIBRARY_PATH" in environment:
        return environment
    directories = (
        MACOS_CAIRO_LIBRARY_DIRECTORIES
        if cairo_library_directories is None
        else cairo_library_directories
    )
    for directory in directories:
        if (directory / "libcairo.2.dylib").is_file():
            environment["DYLD_FALLBACK_LIBRARY_PATH"] = str(directory)
            break
    return environment


@dataclass(frozen=True)
class Selection:
    """Which steps a set of changed paths reaches, and why."""

    steps: tuple[Step, ...]
    unattributed_paths: tuple[str, ...]
    """Changed paths no step claims. Non-empty means the whole selection was returned."""

    universe_size: int
    """How many steps were offered. Not `len(STEPS)`: `--since` narrows whatever tier
    preceded it, so "everything" means everything in that tier."""

    @property
    def is_whole_gate(self) -> bool:
        return len(self.steps) == self.universe_size


def select_for_paths(paths: Sequence[str], steps: Sequence[Step] | None = None) -> Selection:
    """The steps a change to `paths` can affect, erring toward running too much.

    Two refusals rather than one, because under-selection is the failure that costs
    coverage and it can arrive from either direction:

    - a path no step claims means the attribution is incomplete for this change, so the
      whole gate runs. Returning the steps that happened to match would be an answer
      derived from an admittedly incomplete map.
    - a step with empty `touches` runs for every change, even when it declares known
      inputs for attribution.

    An empty `paths` is not "nothing changed"; it is "nothing was determined", and it
    also selects the whole gate.
    """
    universe = STEPS if steps is None else tuple(steps)
    if not paths:
        return Selection(steps=universe, unattributed_paths=(), universe_size=len(universe))

    attributed = {
        path
        for path in paths
        if any(
            path in step.known_inputs or (step.touches and step.reachable_from(path))
            for step in universe
        )
    }
    unclaimed = tuple(sorted(set(paths) - attributed))
    if unclaimed:
        return Selection(
            steps=universe, unattributed_paths=unclaimed, universe_size=len(universe)
        )

    reached = tuple(
        step
        for step in universe
        if any(path in step.known_inputs or step.reachable_from(path) for path in paths)
    )
    return Selection(steps=reached, unattributed_paths=(), universe_size=len(universe))


def _whole_selection_reason(selection: Selection, paths: Sequence[str]) -> str | None:
    """Why a change-scoped selection is the whole tier, naming the paths that made it so.

    None when the selection is narrow. The unclaimed paths are the attribution decision
    a reader has to make -- claim them or accept the fallback -- so the first five are
    named rather than counted (PR 496 review F7, G4).
    """
    if selection.unattributed_paths:
        shown = ", ".join(selection.unattributed_paths[:5])
        more = (
            f" (+{len(selection.unattributed_paths) - 5} more)"
            if len(selection.unattributed_paths) > 5
            else ""
        )
        return f"  no step claims {shown}{more}; running the whole selection"
    if not paths:
        return "  no paths determined; running the whole selection"
    return None


def _announce(namespace: argparse.Namespace, *lines: str) -> None:
    """Print a run banner on stdout, or on stderr under `--format json`.

    Under `--format json` stdout is one JSON document and nothing else: the banners the
    `--push` and `--since` paths print are for a reader, and a consumer
    that parses the output must not have to skip them (PR 496 review E1).
    """
    stream = sys.stderr if namespace.format == "json" else sys.stdout
    for line in lines:
        print(line, file=stream)


def _git(*args: str) -> str:
    result = subprocess.run(
        ("git", *args), cwd=REPOSITORY_ROOT, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise UsageError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def changed_paths(since: str) -> list[str]:
    """Repo-relative paths changed against a git ref, including uncommitted work.

    Uncommitted changes are included deliberately: the question is "what do I need to run
    before pushing this", and a working tree the diff ignored would be exactly the change
    nobody checked.

    Four details, each of which silently under-reported before it was fixed, and an
    under-reported path is a step that does not run:

    - **`--no-renames`.** Rename detection reports only the destination, so moving a file
      out of an attributed subtree drops the path that named the steps it used to reach.
      Renaming `devtools/assess_frontier_rigidity.py` left the step that imports it by
      name unselected, and that step would then die with `ModuleNotFoundError`.
    - **The merge base, not the ref tip.** A two-dot diff compares against the tip, so a
      file this branch changed disappears from the answer once the base converges on the
      same content. The question is what this branch did, which is the three-dot one.
    - **`rev-parse --verify` and `--`.** Without them a `--since` value naming an existing
      path is taken as a pathspec: `--since packing` exits 0 and returns a pathspec-limited
      unstaged diff, dropping every committed change. Silent exactly when the argument
      looks plausible.
    - **`-z`.** With `core.quotePath` at its default a non-ASCII path arrives C-quoted,
      quotes included, and matches no pattern. That fails safe -- an unmatched path selects
      the whole gate -- but it defeats the feature for anyone with such a filename, and
      splitting on NUL fixes the leading/trailing-whitespace corruption at the same time.
    """
    resolved = _git("rev-parse", "--verify", "--quiet", f"{since}^{{commit}}").strip()
    if not resolved:
        raise UsageError(f"--since {since!r} does not name a commit")
    base = _git("merge-base", resolved, "HEAD").strip() or resolved

    out: set[str] = set()
    for args in (
        ("diff", "--name-only", "--no-renames", "-z", base, "--"),
        ("diff", "--name-only", "--no-renames", "-z"),
        ("diff", "--name-only", "--no-renames", "-z", "--cached"),
        ("ls-files", "--others", "--exclude-standard", "-z"),
    ):
        out |= {entry for entry in _git(*args).split("\0") if entry}
    return sorted(out)


def _push_test_step(
    base: str, *, paths_file: Path | None = None, include_slow: bool = False
) -> Step:
    """The behavioral tests reachable from the change (BC-086): the changed-path snapshot
    in `paths_file` when one is given, else the diff against `base`.

    Selection happens in `devtools.reachable_tests`, which errs toward inclusion the
    same way `Step.touches` does; this wrapper only needs to know whether the answer is
    the whole suite, because that is what decides whether the run contends like a gate
    and must take the marker -- and whether it carries the whole suite's budget. The
    probe is a subprocess because the selector lives in `devtools`, which `sqpack` does
    not import.
    """
    if paths_file is not None:
        change_arguments = ("--changed-paths-file", str(paths_file))
        change = f"the changed-path snapshot {paths_file}"
    else:
        change_arguments = ("--since", base)
        change = f"the change against {base!r}"
    probe = subprocess.run(
        (sys.executable, "-m", "devtools.reachable_tests", "--summary", *change_arguments),
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0:
        detail = probe.stderr.strip() or probe.stdout.strip() or "selector failed"
        raise UsageError(f"--push could not resolve {change}: {detail}")
    report = probe.stdout.strip()
    if report == "everything":
        everything = True
        reachable_test_files = None
    elif match := re.fullmatch(r"narrow ([1-9][0-9]*)", report):
        everything = False
        reachable_test_files = int(match.group(1))
    else:
        raise UsageError(f"--push selector returned no valid summary for {change}: {report!r}")

    def action(context: Context) -> str:
        output = _run(
            context,
            (
                sys.executable,
                "-m",
                "devtools.reachable_tests",
                "--run",
                *change_arguments,
                "--lane",
                "all" if include_slow else "quick",
                # The same distribution both behavioural lanes take, forwarded because the
                # selector's runner cannot work it out: `cpus - jobs + 1` is about how many
                # outer slots this run has busy, which only the caller knows. Without it the
                # step ran in one process at every shape, `--jobs 1` included, which is
                # `D-488`. The selector expands to everything for any workflow or
                # suite-configuration change. Lane choice remains explicit: quick by default,
                # with slow tests included only when the caller requests them.
                *_xdist_distribution(context.jobs),
                # Explicit resource shapes need the same complementary pool lane as
                # implicit broad pushes; otherwise each xdist worker inherits a pool.
                "--pool-workers",
                str(
                    context.pool_workers
                    if context.pool_workers is not None
                    else context.inner_jobs
                ),
            ),
        )
        return _warn_slow_test_durations(output)

    return Step(
        name="reachable behavioral tests",
        action=action,
        fast=True,
        broad=everything,
        reachable_test_files=reachable_test_files,
        # A whole-file fallback keeps its existing conservative command budget; choosing
        # a quick or explicit slow lane does not raise a deadline. D-432 is the run that
        # lacked that budget: the
        # whole-suite fallback died at the shared 900s cap at 84%, and the
        # failing test it had reached could not be named from what it printed. A true
        # subset keeps the shared cap, which is the guard against one hung test.
        budget_seconds=FAST_SUITE_BUDGET_SECONDS if everything else None,
    )


def _push_storage_step(base: str) -> Step:
    """The added-blob guard against the `--push` base, the local half of the PR gate.

    The pull request runs `devtools.check_added_blobs` with its own base and head SHA;
    this runs it against `--since` (default `origin/main`), which is that base once
    fetched, so a bulk blob is refused before it is pushed rather than after (`OR-18`,
    review A3 on #406). It has no `touches`: any path can carry a blob, so every change
    selects it. It reads Git metadata, streams each new blob's content through zlib to
    size it as Git stores it, and counts the thin pack of the branch's new objects for the
    total (`OR-18`), which costs about a second on a routine branch and is bounded by the
    guard's own 30-second deadline.
    """

    def action(context: Context) -> str:
        return _run(
            context, (sys.executable, "-m", "devtools.check_added_blobs", "--base", base)
        )

    return Step(name="added Git blob storage", action=action, fast=True)


def _select_steps(
    *,
    only: list[str],
    fast: bool,
    pre_push: bool = False,
    records: bool = False,
    edit: bool = False,
    checks: bool = False,
    frontend: bool = False,
    sweeps: bool = False,
    suite_a: bool = False,
    suite_b: bool = False,
    suite_c: bool = False,
    suite_d: bool = False,
    geometry: bool = False,
    typecheck: bool = False,
    measure_verifier: bool = False,
    skip: Sequence[str] = (),
) -> list[Step]:
    """The steps a tier and its name filters select.

    `--checks`, `--frontend`, `--suite-a`, `--suite-b`, `--suite-c`, `--suite-d`, `--sweeps`,
    `--geometry`, `--typecheck`, and `--measure-verifier` are the parts of `--fast`, and they
    exist because CI runs them as concurrent GitHub jobs. They are a partition by
    construction here: nine select their placement field and `--checks` selects fast
    steps marked with none of them. No step can be in two parts or in none.

    Ten jobs could have divided the tier with `--only` and `--skip` instead, and that
    was rejected on the register rather than on taste. A subset of a tier has no
    declared cost: `--only` reports no tier at all, and `--skip` reports the tier it
    narrowed, so a part-tier run would have been judged against the whole tier's
    recorded 502.3s and failed the stale rule for finishing early. Naming the parts
    makes each a tier with its own ceiling and its own record, which is what
    `D-466` says a surface CI runs on every push has to have.

    `--skip` is `--only` read the other way round, and it exists so a surface can be run
    as everything-but-one. Two CI jobs cannot divide the gate between them with `--only`
    alone: naming the sixty steps one job keeps is a list that goes stale the moment a
    step is added, and the step that gets forgotten is one nobody runs.

    An unmatched `--skip` pattern is refused, and this is the half worth arguing. An
    unmatched `--only` empties the selection, so it announces itself; an unmatched
    `--skip` leaves the selection whole and the run merely does more than it meant to --
    safe for the verdict, silent about the fact that the name it was written against has
    moved. The workflow's exhaustive-tier split is exactly that dependency, so a renamed
    step has to fail the job that names it rather than quietly cost it half an hour.

    The pattern is matched against every declared step rather than against this tier, so
    `--fast --skip "negative controls"` is a no-op and not an error: whether a real step
    is in the chosen tier is the tier's business, and only a name that matches nothing at
    all is a mistake. `--push` builds its test step outside `STEPS`, so naming that step
    is refused rather than silently ignored, which is the honest answer to a request this
    selector cannot carry out.
    """
    pre_push_steps = _pre_push_steps()
    if pre_push:
        selected = list(pre_push_steps)
    elif frontend:
        selected = [step for step in STEPS if step.frontend]
    elif sweeps:
        selected = [step for step in STEPS if step.sweep]
    elif suite_a:
        selected = [step for step in STEPS if step.suite_a]
    elif suite_b:
        selected = [step for step in STEPS if step.suite_b]
    elif suite_c:
        selected = [step for step in STEPS if step.suite_c]
    elif suite_d:
        selected = [step for step in STEPS if step.suite_d]
    elif geometry:
        selected = [step for step in STEPS if step.geometry]
    elif typecheck:
        selected = [step for step in STEPS if step.typecheck]
    elif measure_verifier:
        selected = [step for step in STEPS if step.measure_verifier]
    elif checks:
        selected = [
            step
            for step in STEPS
            if step.fast
            and not (
                step.frontend
                or step.sweep
                or step.suite_a
                or step.suite_b
                or step.suite_c
                or step.suite_d
                or step.geometry
                or step.typecheck
                or step.measure_verifier
            )
        ]
    else:
        selected = [step for step in STEPS if not (fast or edit) or step.fast]
    if edit:
        selected = [step for step in selected if not step.broad]
    if records:
        selected = [step for step in selected if step.records]
    if only:
        selected = [step for step in selected if any(pattern in step.name for pattern in only)]
        if not selected:
            patterns = ", ".join(repr(pattern) for pattern in only)
            raise UsageError(
                f"--only {patterns} matched no validation step; "
                "`packing-validate --list` shows names"
            )
    if skip:
        known_steps = (*STEPS, *pre_push_steps) if pre_push else STEPS
        unmatched = [
            pattern for pattern in skip if not any(pattern in step.name for step in known_steps)
        ]
        if unmatched:
            patterns = ", ".join(repr(pattern) for pattern in unmatched)
            raise UsageError(
                f"--skip {patterns} matched no validation step; "
                "`packing-validate --list` shows names"
            )
        selected = [
            step for step in selected if not any(pattern in step.name for pattern in skip)
        ]
    if not selected:
        patterns = ", ".join(repr(pattern) for pattern in skip)
        raise UsageError(
            f"--skip {patterns} left no validation step to run; "
            "`packing-validate --list` shows names"
        )
    return selected


def _execute_step(step: Step, context: Context) -> StepResult:
    result = _execute_step_result(step, replace(context, step_name=step.name))
    return _record_step_result(result, context)


def _record_step_result(result: StepResult, context: Context) -> StepResult:
    directory = _artifact_directory(context)
    if directory is not None:
        _write_artifact(
            directory / f"step-{uuid.uuid4().hex}.json",
            {
                "run_id": context.artifact_run_id,
                **asdict(result),
            },
        )
    return result


def _execute_step_result(step: Step, context: Context) -> StepResult:
    started = time.perf_counter()
    if (
        step.budget_seconds is not None
        and not context.timeout_is_explicit
        and step.budget_seconds > context.timeout_seconds
    ):
        context = replace(context, timeout_seconds=step.budget_seconds)
    try:
        output = step.action(context)
    except StepSkippedError as error:
        return StepResult(
            name=step.name,
            status="skipped",
            seconds=time.perf_counter() - started,
            output=error.output,
            reason=str(error),
        )
    except StepFailureError as error:
        return StepResult(
            name=step.name,
            status="failed",
            seconds=time.perf_counter() - started,
            reason=str(error),
        )
    except Exception:  # noqa: BLE001 - whatever a step raises is that step's failure, with its traceback
        return StepResult(
            name=step.name,
            status="failed",
            seconds=time.perf_counter() - started,
            reason=traceback.format_exc().rstrip(),
        )
    return StepResult(
        name=step.name,
        status="passed",
        seconds=time.perf_counter() - started,
        output=output,
    )


def _build_engine(context: Context, selected: Sequence[Step]) -> str:
    if not any(step.needs_engine for step in selected):
        return ""
    cargo = shutil.which("cargo", path=context.environment.get("PATH"))
    if cargo is None:
        return "  SKIP: cargo is unavailable; sqsearch-dependent checks cannot run"
    output = _run(
        context,
        (cargo, "build", "--locked", "--release", "--quiet"),
        cwd=PROJECT_ROOT / "sqsearch",
    )
    suffix = f"  built {_engine_path(context)}"
    return f"{output}\n{suffix}".strip()


@contextmanager
def _validation_activity(marker: Path) -> Iterator[None]:
    try:
        marker.mkdir()
    except FileExistsError as error:
        raise StepFailureError(
            f"validation marker already exists at {marker}; another gate may be running. "
            f"Wait for it, or delete {marker.name} if a crash left it behind."
        ) from error
    try:
        yield
    finally:
        # `missing_ok`, because releasing a lock that is already released is not a
        # failure and the alternative is worse than the problem. On 2026-08-30 an
        # operator cleared what they took for a stale marker while this run held it;
        # the bare `rmdir` then raised out of the `finally`, and a 25-minute `--fast`
        # whose steps had all completed reported nothing at all -- no results, no
        # timings, just a `FileNotFoundError` traceback (D-383). The marker exists to
        # stop two gates running at once, and by this point this gate is over.
        with suppress(FileNotFoundError):
            marker.rmdir()


@contextmanager
def _optional_validation_activity(marker: Path) -> Iterator[bool]:
    """Reserve the host for a narrow push, or keep its existing floor behavior.

    An edit-floor push cannot be refused just because a full gate holds the load lock.
    The atomic mkdir decides which allocation is safe: an uncontended push may give
    pytest the host; a contended one retains its ordinary outer worker allocation.
    """
    try:
        marker.mkdir()
    except FileExistsError:
        yield False
        return
    try:
        yield True
    finally:
        with suppress(FileNotFoundError):
            marker.rmdir()


def _selection_needs_marker(selected: Sequence[Step]) -> bool:
    """Does this selection contend for the machine the way a gate does?

    The marker is a load lock, not a correctness lock: no step mutates the working tree
    (the controls corrupt private snapshots), so what two concurrent runs threaten is
    each other's step budgets, and only the heavy runs carry budgets calibrated to an
    uncontended machine. A selection of edit-tier steps is seconds of read-only work,
    and refusing it while one's own full gate holds the marker is how the third red
    push of 2026-08-30 went out unvalidated (BC-086): the floor must never be the thing
    the lock talks an operator out of.
    """
    return any(not step.fast or step.broad for step in selected)


def _submission_order(selected: Sequence[Step]) -> list[Step]:
    """Submit budgeted steps first, then early hints, with stable ties.

    The pool has `--jobs` workers and takes steps in submission order, so a long step
    submitted late starts late and the run ends when it finishes. In declared order the
    behavioural suite is fifteenth, and the fourteen ahead of it were seconds of record
    checks until 2026-09-05, when eight promoted steps joined them (think-k4fb). Those
    eight would have delayed the suite's start by about half their total, and a tier
    whose wall time is one long step would have started paying for the short ones.

    `budget_seconds` is the ordering key because it is already the file's declaration
    that a step runs long, argued next to each of the four that carry one; nothing here
    guesses a duration. Descending, so the longest budget goes first, and stable, so
    ties keep declared order unless a measured late tail earns `start_early`.
    The hint is separate from a subprocess budget so starting sooner cannot grant a
    longer timeout.

    This changes when steps start, never what is reported: `_run_selected` collects
    results by name and replays them in declared order, which is the property that keeps
    two runs comparable.
    """
    return sorted(
        selected,
        key=lambda step: (-(step.budget_seconds or 0.0), not step.start_early),
    )


class _StepProgress:
    """Live stderr diagnostics without changing the ordered final report."""

    def __init__(self, total: int) -> None:
        self.total = total
        self.started = time.perf_counter()
        self.completed = 0
        self.active: dict[str, float] = {}
        self.lock = Lock()

    def report(self) -> None:
        with self.lock:
            now = time.perf_counter()
            names = sorted(self.active)
            active = "; ".join(
                f"{name[:PROGRESS_TEXT_LIMIT]} ({now - self.active[name]:.0f}s)"
                for name in names[:PROGRESS_NAMES_SHOWN]
            )
            if len(names) > PROGRESS_NAMES_SHOWN:
                active += f"; +{len(names) - PROGRESS_NAMES_SHOWN} more"
            print(
                f"== validation progress: {self.completed}/{self.total} complete, "
                f"{now - self.started:.0f}s elapsed; active: {active or 'starting'} ==",
                file=sys.stderr,
                flush=True,
            )

    def execute(self, step: Step, context: Context) -> StepResult:
        with self.lock:
            self.active[step.name] = time.perf_counter()
        try:
            result = _execute_step(step, context)
        finally:
            with self.lock:
                del self.active[step.name]
        with self.lock:
            self.completed += 1
            if result.status == "failed":
                reason = " ".join(result.reason.split())[:PROGRESS_TEXT_LIMIT]
                print(
                    f"== validation failed: {result.name} ({result.seconds:.1f}s): {reason} ==",
                    file=sys.stderr,
                    flush=True,
                )
        return result


@contextmanager
def _validation_progress(total: int) -> Iterator[_StepProgress]:
    progress = _StepProgress(total)
    stopped = Event()

    def heartbeat() -> None:
        while not stopped.wait(PROGRESS_INTERVAL_SECONDS):
            progress.report()

    thread = Thread(target=heartbeat, name="validation-progress", daemon=True)
    thread.start()
    try:
        yield progress
    finally:
        stopped.set()
        thread.join()


def _run_selected(
    selected: Sequence[Step],
    context: Context,
    patterns: list[str],
    skipped: Sequence[str] = (),
) -> RunSummary:
    started = time.perf_counter()
    exclusive = next(
        (step for step in selected if step.name == context.exclusive_step_name), None
    )
    if context.exclusive_step_name and exclusive is None:
        raise StepFailureError(
            f"exclusive step is absent from the selection: {context.exclusive_step_name}"
        )
    mandatory_marker = _selection_needs_marker(selected)
    if mandatory_marker:
        activity = _validation_activity(ACTIVITY_MARKER)
    elif exclusive is not None:
        activity = _optional_validation_activity(ACTIVITY_MARKER)
    else:
        print("== no gate marker: every selected step is read-only and edit-tier ==")
        activity = nullcontext(enter_result=False)
    with activity as reserved, _validation_progress(len(selected)) as progress:
        if exclusive is not None and not mandatory_marker and not reserved:
            # A full gate already owns the load lock. Preserve the narrow floor's
            # non-refusal and its prior conservative pytest allocation.
            exclusive = None
        if context.exclusive_step_name:
            if exclusive is None:
                print(
                    "== reachable tests: another gate holds the load marker; "
                    "using the ordinary conservative worker allocation ==",
                    file=sys.stderr,
                )
            else:
                print(
                    f"== reachable tests: exclusive pytest phase after edit checks; "
                    f"normal lane {_pytest_workers(1)} pytest workers, PACK_JOBS=1; "
                    f"pool-heavy lane if selected: serial pytest, "
                    f"PACK_JOBS={_pytest_workers(1)} ==",
                    file=sys.stderr,
                )
        setup_output = _build_engine(context, selected)
        by_name: dict[str, StepResult] = {}
        with ThreadPoolExecutor(max_workers=context.jobs) as pool:
            futures = {
                pool.submit(progress.execute, step, context): step.name
                for step in _submission_order(selected)
                if step is not exclusive
            }
            try:
                for future in as_completed(futures):
                    result = future.result()
                    by_name[result.name] = result
            except BaseException:
                for future in futures:
                    future.cancel()
                context.processes.stop()
                raise
        if exclusive is not None and any(
            result.status == "failed" or (context.strict and result.status == "skipped")
            for result in by_name.values()
        ):
            reason = "reachable tests not run: prerequisite edit checks did not pass"
            by_name[exclusive.name] = _record_step_result(
                StepResult(exclusive.name, "skipped", 0.0, reason=reason), context
            )
            print(f"== {reason} ==", file=sys.stderr, flush=True)
        elif exclusive is not None:
            # All edit work has finished, including nested command pools, before pytest
            # claims the host. Its own descendants receive a one-worker PACK_JOBS cap.
            test_context = replace(
                context,
                jobs=1,
                inner_jobs=1,
                environment={**context.environment, "PACK_JOBS": "1"},
                exclusive_step_name="",
                pool_workers=_pytest_workers(1),
            )
            try:
                by_name[exclusive.name] = progress.execute(exclusive, test_context)
            except BaseException:
                context.processes.stop()
                raise
    ordered = [by_name[step.name] for step in selected]
    return RunSummary(
        results=ordered,
        wall_seconds=time.perf_counter() - started,
        setup_output=setup_output,
        selected_count=len(selected),
        total_count=len(STEPS),
        partial_pattern=patterns,
        skipped_pattern=list(skipped),
    )


def _tier_id(namespace: argparse.Namespace) -> str | None:
    """Which declared tier this invocation is, or `None` when it is a slice of one.

    A slice has no declared cost, and giving it one would waive the ceiling by accident:
    `--only "lint floor"` finishing in a second says nothing about whether `--fast` has
    tripled. `--push` is a tier despite selecting its tests from the diff, because its
    ceiling is declared for the widest thing that selector can expand to.
    """
    if namespace.only or (namespace.since and not namespace.push):
        return None
    return next((flag for flag in TIER_FLAGS if getattr(namespace, flag)), "full")


def _hosted_pull_request(environment: Mapping[str, str] | None = None) -> bool:
    """Whether this process is a GitHub Actions job on a `pull_request` event.

    Both variables are the runner's own: `GITHUB_ACTIONS` is `true` inside any Actions
    job and `GITHUB_EVENT_NAME` names the event that started it. The register's
    `policy.pull_request_relative_rules` relaxation applies to exactly this run, and to
    nothing a contributor runs by hand.
    """
    source = os.environ if environment is None else environment
    return source.get("GITHUB_ACTIONS") == "true" and source.get("GITHUB_EVENT_NAME") == (
        "pull_request"
    )


def _judge_budget(
    summary: RunSummary,
    *,
    tier_id: str | None,
    jobs: int,
    inner_jobs: int,
    force: bool,
    pull_request: bool = False,
) -> gate_budgets.Verdict:
    """Compare this run's own wall against the ceiling declared for its tier."""
    steps = tuple((result.name, result.seconds) for result in summary.results)
    try:
        register = gate_budgets.load()
    except gate_budgets.BudgetError as error:
        return gate_budgets.Verdict(
            tier=tier_id,
            wall_seconds=summary.wall_seconds,
            status="unknown",
            notes=(f"the tier register could not be read: {error}",),
        )
    return gate_budgets.judge(
        register,
        tier_id,
        wall_seconds=summary.wall_seconds,
        steps=steps,
        jobs=jobs,
        inner_jobs=inner_jobs,
        cpus=os.process_cpu_count() or DEFAULT_CPU_COUNT,
        force=force,
        pull_request=pull_request,
    )


def _render_budgets(register: gate_budgets.Register) -> None:
    """Print the standing cost of every tier, which is what a W5 block reads first."""
    policy = register.policy
    print(f"== declared tier ceilings ({register.path}) ==")
    print(
        f"  band: a ceiling within {policy.max_headroom:g}x of the recorded cost; a run "
        f"over {policy.drift_ratio:g}x of it fails; a run under {policy.stale_ratio:g}x "
        "of it means the record is stale"
    )
    if policy.pull_request_relative_rules is not None:
        print(
            f"  enforcement: {gate_budgets.advisory_note(policy.pull_request_relative_rules)}"
        )
    if policy.pull_request_ceiling is not None:
        print(
            f"  enforcement: {gate_budgets.advisory_note(policy.pull_request_ceiling.advisory)}"
        )
    for tier in register.tiers:
        recorded = (
            f"{tier.measured_seconds:g}s recorded {tier.measured_on}"
            if tier.measured_seconds is not None
            else "never recorded at the reference shape"
        )
        print(f"\n  {tier.command}")
        print(f"    ceiling {tier.ceiling_seconds:g}s, {recorded}")
        print(f"    reference: {tier.reference.describe()}")
        if tier.measured_where:
            print(f"    measured: {tier.measured_where}")


def _render_early_exit(namespace: argparse.Namespace, selected: Sequence[Step]) -> int:
    """`--budgets` and `--list` both answer a question about the gate without running it."""
    if namespace.budgets:
        _render_budgets(gate_budgets.load())
        return 0
    listing = [{"name": step.name, "tags": step.tags} for step in selected]
    if namespace.format == "json":
        print(json.dumps(listing, indent=2))
    else:
        for step in selected:
            print(f"{step.name} [{step.tags}]")
    return 0


#: The header of pytest's short test summary. The default `-rfE` prints it whenever a test
#: failed or errored, under every lane this gate runs, and the lines after it are the only
#: place in a long log that names each failing node once.
_PYTEST_SHORT_SUMMARY = "short test summary info"
_PYTEST_SUMMARY_LINE = re.compile(
    r"^(?P<kind>FAILED|ERROR) (?P<node>.+?)(?: - (?P<message>.*))?$"
)
#: pytest's closing count line, `2 failed, 9000 passed, 1 error in 120.00s (0:02:00)`.
_PYTEST_COUNT_LINE = re.compile(
    r"\b\d+ (?:failed|passed|errors?|skipped|deselected|xfailed|xpassed)\b.* in \d"
)
_PYTEST_COUNT = re.compile(r"\b(?P<count>\d+) (?P<what>failed|errors?)\b")
#: The two per-test wall rules' own headlines, as `_fast_tests` and `_slow_tests` raise
#: them; `test_a_per_test_wall_failure_is_its_own_class` drives the raising code itself,
#: so a reworded headline fails there rather than quietly reading as a step failure.
_WALL_CEILING_HEADLINE = re.compile(
    r"^\d+ test\(s\) held the pull-request surface for (?P<seconds>[0-9.]+)s"
)
_SLOW_FLOOR_HEADLINE = re.compile(
    r"^\d+ deferred test\(s\) ran below the (?P<seconds>[0-9.]+)s"
)
_RENDERED_DURATION = re.compile(r"^\s+(?P<seconds>\d+\.\d+)s  (?P<node>\S+)$")
_TIMED_OUT = re.compile(r"^command timed out after (?P<seconds>[0-9.]+) seconds")
#: How many failing names a one-line verdict or an annotation spells out.
FAILURE_NAMES_SHOWN = 10


@dataclass(frozen=True)
class FailedTests:
    """The failing pytest nodes of one step, read from pytest's own short summary."""

    step: str
    count: int
    nodes: tuple[tuple[str, str], ...]
    """`(node, message)` pairs, the message empty where pytest printed none."""


@dataclass(frozen=True)
class WallFailures:
    """One step's per-test wall verdict: the quick ceiling, or the slow lane's floor."""

    step: str
    rule: Literal["ceiling", "floor"]
    threshold_seconds: float
    entries: tuple[tuple[float, str], ...]


@dataclass(frozen=True)
class FailureClasses:
    """Why a run failed, by class, so the verdict can say it without the log.

    The classes are the ones that call for different responses (D-432 is the cost of not
    telling them apart): a test that failed, a test that took too long, a check that is
    not a test, and a tier whose every step passed and whose wall did not.
    """

    tests: tuple[FailedTests, ...] = ()
    walls: tuple[WallFailures, ...] = ()
    steps: tuple[tuple[str, str], ...] = ()
    """`(step, cause)` for every other failed step; the cause is short, never the log."""
    budget: gate_budgets.Verdict | None = None
    """The tier's verdict when it failed or, for a whole tier, could not be judged."""
    strict_skips: tuple[str, ...] = ()

    @property
    def budget_alone(self) -> bool:
        return self.budget is not None and not (self.tests or self.walls or self.steps)


def _test_failures(step: str, reason: str) -> FailedTests | None:
    lines = reason.splitlines()
    header = max(
        (index for index, line in enumerate(lines) if _PYTEST_SHORT_SUMMARY in line),
        default=None,
    )
    nodes: list[tuple[str, str]] = []
    if header is not None:
        for line in lines[header + 1 :]:
            match = _PYTEST_SUMMARY_LINE.match(line)
            if match:
                nodes.append((match["node"], match["message"] or ""))
    counted = 0
    for line in reversed(lines):
        if _PYTEST_COUNT_LINE.search(line):
            counted = sum(int(match["count"]) for match in _PYTEST_COUNT.finditer(line))
            break
    if not nodes and not counted:
        return None
    return FailedTests(step=step, count=max(counted, len(nodes)), nodes=tuple(nodes))


def _wall_failures(step: str, reason: str) -> WallFailures | None:
    headline = reason.split("\n", 1)[0]
    if (headline_match := _WALL_CEILING_HEADLINE.match(headline)) is not None:
        rule: Literal["ceiling", "floor"] = "ceiling"
    elif (headline_match := _SLOW_FLOOR_HEADLINE.match(headline)) is not None:
        rule = "floor"
    else:
        return None
    entries = tuple(
        (float(match["seconds"]), match["node"])
        for line in reason.splitlines()[1:]
        if (match := _RENDERED_DURATION.match(line))
    )
    return WallFailures(
        step=step,
        rule=rule,
        threshold_seconds=float(headline_match["seconds"]),
        entries=entries,
    )


def _step_cause(reason: str) -> str:
    timed_out = _TIMED_OUT.match(reason)
    if timed_out:
        return f"timed out after {float(timed_out['seconds']):g} s"
    if reason.startswith("Traceback"):
        last = reason.rstrip().rsplit("\n", 1)[-1]
        return f"raised {last}"
    return ""


def _classify_failures(summary: RunSummary, *, strict: bool) -> FailureClasses:
    """Sort a finished run's failures into the classes `FailureClasses` names."""
    tests: list[FailedTests] = []
    walls: list[WallFailures] = []
    steps: list[tuple[str, str]] = []
    for result in summary.results:
        if result.status != "failed":
            continue
        wall = _wall_failures(result.name, result.reason)
        if wall is not None:
            walls.append(wall)
            continue
        failing = _test_failures(result.name, result.reason)
        if failing is not None and not _TIMED_OUT.match(result.reason):
            tests.append(failing)
            continue
        steps.append((result.name, _step_cause(result.reason)))
    budget = summary.budget
    judged = budget is not None and (
        budget.failed or (budget.status == "unknown" and budget.tier is not None)
    )
    return FailureClasses(
        tests=tuple(tests),
        walls=tuple(walls),
        steps=tuple(steps),
        budget=budget if judged else None,
        strict_skips=tuple(
            result.name for result in summary.results if strict and result.status == "skipped"
        ),
    )


def _named(names: Sequence[str], limit: int = FAILURE_NAMES_SHOWN) -> str:
    shown = ", ".join(names[:limit])
    return f"{shown}, +{len(names) - limit} more" if len(names) > limit else shown


def _budget_numbers(verdict: gate_budgets.Verdict) -> str:
    """`tier X: W s vs ceiling C s`, and which rule fired when the ceiling did not."""
    if verdict.status == "unknown":
        note = verdict.notes[0] if verdict.notes else "no reason was given"
        return f"tier {verdict.tier}: {note}"
    if verdict.ceiling_seconds is None:
        return f"tier {verdict.tier}: {verdict.wall_seconds:.1f} s against no declared ceiling"
    numbers = (
        f"tier {verdict.tier}: {verdict.wall_seconds:.1f} s vs ceiling "
        f"{verdict.ceiling_seconds:g} s"
    )
    if verdict.wall_seconds > verdict.ceiling_seconds or verdict.measured_seconds is None:
        return numbers
    # Within the ceiling, so a record-relative rule fired. The drift rule needs a wall
    # above the record and the stale rule one below it, so the side names the rule.
    rule = "drift" if verdict.wall_seconds > verdict.measured_seconds else "stale"
    return f"{numbers}; the {rule} rule against the recorded {verdict.measured_seconds:g} s"


def _failure_class_line(classes: FailureClasses) -> str:
    """The one line that names every failure class and its decisive numbers."""
    parts: list[str] = []
    if classes.tests:
        count = sum(failing.count for failing in classes.tests)
        names = [node for failing in classes.tests for node, _ in failing.nodes]
        noun = "failure" if count == 1 else "failures"
        parts.append(
            f"tests failed ({count} {noun}: {_named(names)})"
            if names
            else f"tests failed ({count} {noun} in {_named([t.step for t in classes.tests])})"
        )
    for wall in classes.walls:
        entries = [f"{node} {seconds:.2f} s" for seconds, node in wall.entries]
        tests = "test" if len(entries) == 1 else "tests"
        counted = (
            f"{len(entries)} {tests} at or above {wall.threshold_seconds:g} s"
            if wall.rule == "ceiling"
            else f"{len(entries)} slow-marked {tests} under {wall.threshold_seconds:g} s"
        )
        parts.append(f"per-test wall {wall.rule} failed ({counted}: {_named(entries)})")
    if classes.steps:
        noun = "step" if len(classes.steps) == 1 else "steps"
        described = [f"{name} [{cause}]" if cause else name for name, cause in classes.steps]
        parts.append(f"{len(classes.steps)} {noun} failed ({_named(described)})")
    budget = classes.budget
    if budget is not None:
        numbers = _budget_numbers(budget)
        if budget.status == "unknown":
            parts.append(f"the tier's cost could not be judged ({numbers})")
        elif classes.budget_alone:
            parts.append(f"budget verdict alone failed ({numbers})")
        else:
            parts.append(f"budget verdict also failed ({numbers})")
    if classes.strict_skips:
        parts.append(
            f"strict mode refused {len(classes.strict_skips)} skipped "
            f"check(s) ({_named(list(classes.strict_skips))})"
        )
    return "; ".join(parts) if parts else "the run failed without a classified cause"


def _escape_annotation(value: str, *, property_value: bool = False) -> str:
    """GitHub's workflow-command escaping: data escapes `%`, CR, LF; a property also `:` `,`."""
    escaped = value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    if property_value:
        escaped = escaped.replace(":", "%3A").replace(",", "%2C")
    return escaped


def _annotation(level: Literal["error", "warning"], title: str, message: str) -> str:
    return (
        f"::{level} title={_escape_annotation(title, property_value=True)}::"
        f"{_escape_annotation(message)}"
    )


def _failure_annotations(classes: FailureClasses) -> list[str]:
    """What the pull request's checks page shows: one annotation per failure class.

    Errors for what failed a test or a check; a warning for a budget verdict, which names
    the tier's wall against its ceiling. A step may carry ten of each, so the classes are
    one annotation apiece and only other failed steps are listed one by one.
    """
    annotations: list[str] = []
    for failing in classes.tests:
        noun = "failure" if failing.count == 1 else "failures"
        listed = [
            f"{node} - {message}" if message else node
            for node, message in failing.nodes[:FAILURE_NAMES_SHOWN]
        ]
        if len(failing.nodes) > FAILURE_NAMES_SHOWN:
            listed.append(f"+{len(failing.nodes) - FAILURE_NAMES_SHOWN} more")
        annotations.append(
            _annotation(
                "error",
                f"Tests failed: {failing.count} {noun} in {failing.step}",
                "\n".join(listed) or "pytest named no failing node; see the step's log",
            )
        )
    for wall in classes.walls:
        title = (
            f"Per-test wall ceiling ({wall.threshold_seconds:g} s) in {wall.step}"
            if wall.rule == "ceiling"
            else f"Per-test wall floor ({wall.threshold_seconds:g} s) in {wall.step}"
        )
        annotations.append(
            _annotation(
                "error",
                title,
                "\n".join(f"{seconds:.2f} s  {node}" for seconds, node in wall.entries),
            )
        )
    for name, cause in classes.steps[:FAILURE_NAMES_SHOWN]:
        annotations.append(
            _annotation(
                "error", f"Validation step failed: {name}", cause or "see the step's log"
            )
        )
    budget = classes.budget
    if budget is not None:
        numbers = _budget_numbers(budget)
        if budget.status == "unknown":
            annotations.append(_annotation("error", "budget", f"cost not judged ({numbers})"))
        elif classes.budget_alone:
            annotations.append(
                _annotation(
                    "warning",
                    "budget",
                    f"budget verdict alone failed ({numbers}); every selected step passed",
                )
            )
        else:
            annotations.append(
                _annotation("warning", "budget", f"budget verdict also failed ({numbers})")
            )
    if classes.strict_skips:
        annotations.append(
            _annotation(
                "error",
                "Skipped under strict mode",
                _named(list(classes.strict_skips)),
            )
        )
    return annotations


def _markdown_code(text: str) -> str:
    return "`" + text.replace("`", "'") + "`"


def _failure_summary_markdown(summary: RunSummary, classes: FailureClasses) -> str:
    """The `$GITHUB_STEP_SUMMARY` block: the class first, then the numbers behind it."""
    budget = summary.budget
    tier = budget.tier if budget is not None and budget.tier is not None else None
    surface = f"tier `{tier}`" if tier else "a partial selection"
    lines = [
        f"### packing-validate failed: {surface}",
        "",
        f"**Failure class:** {_failure_class_line(classes)}",
        "",
    ]
    for failing in classes.tests:
        lines.append(f"- **Tests failed** in {failing.step}: {failing.count}")
        lines.extend(
            f"  - {_markdown_code(node)}" + (f": {message}" if message else "")
            for node, message in failing.nodes
        )
    for wall in classes.walls:
        rule = (
            f"at or above the {wall.threshold_seconds:g} s per-test ceiling"
            if wall.rule == "ceiling"
            else f"slow-marked and under the {wall.threshold_seconds:g} s floor"
        )
        lines.append(f"- **Per-test wall** in {wall.step}: {len(wall.entries)} {rule}")
        lines.extend(
            f"  - {seconds:.2f} s {_markdown_code(node)}" for seconds, node in wall.entries
        )
    lines.extend(
        f"- **Step failed:** {name}" + (f" ({cause})" if cause else "")
        for name, cause in classes.steps
    )
    lines.extend(f"- **Skipped under strict mode:** {name}" for name in classes.strict_skips)
    if budget is not None:
        lines.extend(("", "Tier against its ceiling:", "", "```"))
        lines.extend(gate_budgets.render(budget))
        lines.append("```")
    lines.append("")
    return "\n".join(lines)


def _report_failure_class(summary: RunSummary, *, strict: bool) -> None:
    """Hand the failure class to the hosted run where one is watching, then print it last.

    The closing line is what a reader of any log sees first from the bottom; on a GitHub
    runner the same classes also go to the job's step summary and, as annotations, to the
    pull request's checks page, so the class and its numbers need no log at all.

    Only the process that owns `$GITHUB_STEP_SUMMARY` does either. `main` strips it from
    every step's environment, so the tests a shard runs -- many of which render a failing
    summary on purpose -- can neither append to the job's summary nor raise an annotation
    for a failure that is only their fixture.
    """
    classes = _classify_failures(summary, strict=strict)
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            for annotation in _failure_annotations(classes):
                print(annotation)
        try:
            with Path(target).open("a", encoding="utf-8") as stream:
                stream.write(_failure_summary_markdown(summary, classes))
        except OSError as error:
            print(
                f"packing-validate: could not write the step summary: {error}", file=sys.stderr
            )
    print(f"FAILURE CLASS: {_failure_class_line(classes)}")


def _summary_status(summary: RunSummary, *, strict: bool) -> int:
    failed = any(result.status == "failed" for result in summary.results)
    skipped = any(result.status == "skipped" for result in summary.results)
    budget_blocks = summary.budget is not None and (
        summary.budget.failed
        or (summary.budget.status == "unknown" and summary.budget.tier is not None)
    )
    return 1 if failed or budget_blocks or (strict and skipped) else 0


def _render_text(summary: RunSummary, *, strict: bool) -> int:
    status = _render_verdict(summary, strict=strict)
    if status:
        _report_failure_class(summary, strict=strict)
    return status


def _render_verdict(summary: RunSummary, *, strict: bool) -> int:
    if summary.setup_output:
        print("\n== building sqsearch ==")
        print(summary.setup_output)
    for result in summary.results:
        print(f"\n== {result.name} ==")
        if result.output:
            print(result.output)
        if result.status == "skipped":
            print(f"  SKIP: {result.reason}")
        elif result.status == "failed":
            print(result.reason, file=sys.stderr)

    print("\n== where the time went ==")
    for result in sorted(summary.results, key=lambda item: item.seconds, reverse=True)[
        :TOP_TIMING_COUNT
    ]:
        print(f"  {result.seconds:7.2f}s  {result.name}")
    print(f"  {summary.wall_seconds:7.2f}s  TOTAL (wall)")

    budget = summary.budget
    if budget is not None:
        print("\n== the tier against its ceiling ==")
        for line in gate_budgets.render(budget):
            print(line)

    failed = [result for result in summary.results if result.status == "failed"]
    skipped = [result for result in summary.results if result.status == "skipped"]
    print()
    if budget is not None and budget.failed and not failed:
        print("THE TIER IS OUTSIDE ITS DECLARED COST BAND:")
        for reason in budget.failures:
            print(f"  - {reason}")
        print(
            f"{summary.selected_count} of {summary.total_count} STEPS PASSED "
            "(the budget verdict alone failed)"
        )
        return _summary_status(summary, strict=strict)
    if budget is not None and budget.advisory is not None and not failed:
        # The relative rules fired and the register has declared them advisory on this
        # run. The findings are printed in full, and annotated on the hosted run so the
        # pull request shows them, the way `check_pr_wall` annotates an advisory wall; the
        # verdict below is the ordinary one, since only the ceiling fails a pull request.
        bead = budget.advisory.tracking_bead
        print(f"THE TIER IS OUTSIDE ITS RECORDED BAND (advisory, not enforced under {bead}):")
        for reason in budget.advisory_failures:
            print(f"  - {reason}")
            if os.environ.get("GITHUB_ACTIONS") == "true":
                print(f"::warning title=Tier cost band (advisory under {bead})::{reason}")
    if (
        budget is not None
        and budget.status == "unknown"
        and budget.tier is not None
        and not failed
    ):
        print("THE TIER'S DECLARED COST COULD NOT BE JUDGED")
        return _summary_status(summary, strict=strict)
    if failed:
        noun = "STEP" if len(failed) == 1 else "STEPS"
        print(f"{len(failed)} {noun} FAILED:")
        for result in failed:
            print(f"  - {result.name}")
        return _summary_status(summary, strict=strict)
    if skipped:
        print(f"VALIDATION COMPLETED, BUT {len(skipped)} CHECKS WERE SKIPPED:")
        for result in skipped:
            print(f"  - {result.name}: {result.reason}")
        if strict:
            print("strict mode: a skipped check is not a passed check", file=sys.stderr)
            return _summary_status(summary, strict=strict)
    if summary.selected_count != summary.total_count:
        narrowings = [
            f"{flag} {patterns!r}"
            for flag, patterns in (
                ("--only", summary.partial_pattern),
                ("--skip", summary.skipped_pattern),
            )
            if patterns
        ]
        qualifier = "; ".join(narrowings) if narrowings else "a named tier"
        print(
            f"{summary.selected_count} of {summary.total_count} STEPS PASSED "
            f"({qualifier}; this is not the full gate)"
        )
    else:
        print("ALL CHECKS PASSED")
    return _summary_status(summary, strict=strict)


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="packing-validate",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    add_version_argument(parser)
    parser.add_argument(
        "--edit",
        action="store_true",
        help="run the edit-loop checks: everything in --fast except the broad test suite",
    )
    parser.add_argument("--fast", action="store_true", help="run the fast edit-loop checks")
    parser.add_argument(
        "--checks",
        action="store_true",
        help=(
            "run the part of --fast that is none of the other nine: the Python and Rust "
            "record checks, and everything that needs the Rust engine"
        ),
    )
    parser.add_argument(
        "--frontend",
        action="store_true",
        help=(
            "run the browser-source and built-page part of --fast; the pull request "
            "gives it a pinned Node and Playwright runner"
        ),
    )
    parser.add_argument(
        "--geometry",
        action="store_true",
        help=(
            "run the part of --fast that re-derives geometry without the engine; the "
            "pull request runs it beside --checks on a runner of its own"
        ),
    )
    parser.add_argument(
        "--suite-a",
        action="store_true",
        help=("run measured file shard A of the quick behavioral lane"),
    )
    parser.add_argument(
        "--suite-b",
        action="store_true",
        help=("run measured file shard B of the quick behavioral lane"),
    )
    parser.add_argument(
        "--suite-c",
        action="store_true",
        help=("run file shard C of the quick behavioral lane"),
    )
    parser.add_argument(
        "--suite-d",
        action="store_true",
        help=("run file shard D of the quick behavioral lane"),
    )
    parser.add_argument(
        "--typecheck",
        action="store_true",
        help=(
            "run the part of --fast that is the type floor; the pull request gives it "
            "a runner of its own"
        ),
    )
    parser.add_argument(
        "--measure-verifier",
        action="store_true",
        help=(
            "run the part of --fast that lints, tests and builds the clean-room measure "
            "verifier and holds it to the oracle and the controls; the pull request gives "
            "it a runner of its own"
        ),
    )
    parser.add_argument(
        "--sweeps",
        action="store_true",
        help=(
            "run the part of --fast that re-derives the retained atlases from their "
            "witnesses; the pull request runs it on a runner of its own"
        ),
    )
    parser.add_argument(
        "--pre-push",
        action="store_true",
        help=(
            "run the fast non-short-circuiting pre-push floor: Python lint/format/types, "
            "browser floor (biome, tsc), site and repo contract guards, release impact, "
            "and lightweight page byte budgets, reporting every failure together"
        ),
    )
    parser.add_argument(
        "--push",
        action="store_true",
        help=(
            "run the pre-push floor: the edit tier plus quick behavioral tests reachable "
            "from the change against --since REF (default origin/main)"
        ),
    )
    parser.add_argument(
        "--include-reachable-slow",
        action="store_true",
        help="with --push, include reachable slow tests; exhaustive checks stay separate",
    )
    parser.add_argument(
        "--records",
        action="store_true",
        help="run only the record checks: registries, generated views, declared contracts",
    )
    parser.add_argument(
        "--since",
        metavar="REF",
        help=(
            "run only the steps a change against REF can affect, including uncommitted "
            "work; a path no step claims selects the whole gate"
        ),
    )
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        metavar="TEXT",
        help="run step names containing TEXT; repeat for more than one pattern",
    )
    parser.add_argument(
        "--skip",
        action="append",
        default=[],
        metavar="TEXT",
        help=(
            "run everything the tier selects except step names containing TEXT; "
            "repeat for more than one pattern, and a TEXT naming no step is refused"
        ),
    )
    parser.add_argument(
        "--exhaustive-shard",
        metavar="K/N",
        help=(
            "run one whole-file shard of the exhaustive exact step; requires exactly "
            "--only 'exhaustive exact behavioral tests'"
        ),
    )
    parser.add_argument(
        "--slow-shard",
        metavar="K/N",
        help=(
            "run one whole-file shard of the slow behavioral step; requires exactly "
            "--only 'slow behavioral tests'"
        ),
    )
    parser.add_argument(
        "--strict", action="store_true", help="run deep checks and fail on skips"
    )
    parser.add_argument(
        "--deep", action="store_true", help="rebuild expensive golden producers"
    )
    parser.add_argument("--jobs", metavar="N", help="maximum concurrent validation steps")
    parser.add_argument("--inner-jobs", metavar="N", help="worker cap exported to each step")
    parser.add_argument(
        "--timeout-seconds",
        metavar="SECONDS",
        help=(
            "maximum time for each validation subprocess (default: 900; also "
            "PACKING_VALIDATE_TIMEOUT_SECONDS)"
        ),
    )
    parser.add_argument(
        "--list", action="store_true", help="list check names and tiers, then exit"
    )
    parser.add_argument(
        "--budgets",
        action="store_true",
        help="print the declared cost ceiling of every tier, then exit",
    )
    parser.add_argument(
        "--enforce-budget",
        action="store_true",
        help=(
            "fail on the tier's declared cost band even when this machine is not the "
            "shape the ceiling was measured for, and enforce the 12s quick-call limit "
            "(also PACKING_VALIDATE_ENFORCE_BUDGET)"
        ),
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="render a human transcript or one machine-readable summary",
    )
    return parser


def _validate_invocation(
    *,
    strict: bool,
    only: list[str],
    fast: bool,
    pre_push: bool = False,
    records: bool = False,
    edit: bool = False,
    checks: bool = False,
    frontend: bool = False,
    sweeps: bool = False,
    suite_a: bool = False,
    suite_b: bool = False,
    suite_c: bool = False,
    suite_d: bool = False,
    geometry: bool = False,
    typecheck: bool = False,
    measure_verifier: bool = False,
    since: str | None = None,
    push: bool = False,
    include_reachable_slow: bool = False,
    skip: Sequence[str] = (),
    exhaustive_shard: str = "",
    slow_shard: str = "",
) -> None:
    if include_reachable_slow and not push:
        raise UsageError("--include-reachable-slow requires --push")
    selections = (
        checks,
        frontend,
        sweeps,
        suite_a,
        suite_b,
        suite_c,
        suite_d,
        geometry,
        typecheck,
        measure_verifier,
    )
    parts = any(selections)
    narrowed = only or skip or fast or pre_push or records or edit or parts or since or push
    if strict and narrowed:
        raise UsageError(
            "--strict cannot be combined with --only, --skip, --fast, --checks, "
            "--frontend, --suite-a, --suite-b, --suite-c, --suite-d, --sweeps, --geometry, "
            "--typecheck, --measure-verifier, --records, --edit, --pre-push, --push, or --since"
        )
    if edit and fast:
        raise UsageError(
            "--edit and --fast select different tiers; --fast is the wider of the two"
        )
    if sum(selections) > 1:
        raise UsageError(
            "--checks, --frontend, --geometry, --suite-a, --suite-b, --suite-c, --suite-d, "
            "--sweeps, --typecheck and --measure-verifier are the ten parts of --fast; ask "
            "for --fast to run them all, or for one of them to run that part"
        )
    if parts and (fast or pre_push or records or edit or push):
        raise UsageError(
            "--checks, --frontend, --geometry, --suite-a, --suite-b, --suite-c, --suite-d, "
            "--sweeps, --typecheck and --measure-verifier are parts of --fast and are not "
            "combined with another tier; --fast is all ten of them"
        )
    if pre_push and (fast or records or edit or push or since):
        raise UsageError(
            "--pre-push is its own fast non-short-circuiting tier; "
            "run it alone (optionally narrowed with --only or --skip)"
        )
    if push and (fast or records or edit):
        raise UsageError(
            "--push is its own tier: the edit tier plus reachable tests; "
            "combine it only with --since to change the base ref"
        )
    if exhaustive_shard and (
        only != ["exhaustive exact behavioral tests"]
        or skip
        or fast
        or pre_push
        or records
        or edit
        or parts
        or since
        or push
        or slow_shard
    ):
        raise UsageError(
            "--exhaustive-shard requires exactly --only "
            "'exhaustive exact behavioral tests' and no other tier or narrowing"
        )
    if slow_shard and (
        only != ["slow behavioral tests"]
        or skip
        or fast
        or pre_push
        or records
        or edit
        or parts
        or since
        or push
        or exhaustive_shard
    ):
        raise UsageError(
            "--slow-shard requires exactly --only "
            "'slow behavioral tests' and no other tier or narrowing"
        )


def _exhaustive_shard(value: str | None) -> str:
    if value is None:
        return ""
    match = re.fullmatch(r"([1-9][0-9]*)/([1-9][0-9]*)", value)
    if match is None:
        raise UsageError(f"--exhaustive-shard is written K/N, not {value!r}")
    index, count = (int(part) for part in match.groups())
    if count != EXHAUSTIVE_SHARDS:
        raise UsageError(
            f"--exhaustive-shard asks for {count} shards; the recorded exhaustive "
            f"partition has {EXHAUSTIVE_SHARDS}"
        )
    if index > count:
        raise UsageError(
            f"--exhaustive-shard {value!r} is outside 1/{count} .. {count}/{count}"
        )
    return f"{index}/{count}"


def _slow_shard(value: str | None) -> str:
    if value is None:
        return ""
    match = re.fullmatch(r"([1-9][0-9]*)/([1-9][0-9]*)", value)
    if match is None:
        raise UsageError(f"--slow-shard is written K/N, not {value!r}")
    index, count = (int(part) for part in match.groups())
    if count != SLOW_SHARDS:
        raise UsageError(
            f"--slow-shard asks for {count} shards; the recorded slow "
            f"partition has {SLOW_SHARDS}"
        )
    if index > count:
        raise UsageError(f"--slow-shard {value!r} is outside 1/{count} .. {count}/{count}")
    return f"{index}/{count}"


def _validate_pytest_environment() -> None:
    options = os.environ.get("PYTEST_ADDOPTS", "")
    try:
        arguments = shlex.split(options)
    except ValueError as error:
        raise UsageError(f"PYTEST_ADDOPTS cannot be parsed: {error}") from error
    for index, argument in enumerate(arguments):
        value = ""
        if argument in ("-o", "--override-ini") and index + 1 < len(arguments):
            value = arguments[index + 1]
        elif argument.startswith("--override-ini="):
            value = argument.removeprefix("--override-ini=")
        elif argument.startswith("-o"):
            value = argument[2:].removeprefix("=")
        if value.partition("=")[0].strip() == "cache_dir":
            raise UsageError(
                "PYTEST_ADDOPTS overrides cache_dir, which breaks nested pytest probes "
                "that disable cacheprovider (Unknown config option: cache_dir). "
                "Remove only that override from PYTEST_ADDOPTS; use --basetemp for "
                "temporary test directories or a cache_dir option on a direct pytest run."
            )


def _validate_runtime() -> None:
    if sys.version_info[:2] != SUPPORTED_PYTHON:
        raise UsageError(f"Python 3.14 is required, running {sys.version.split()[0]}")


def main(argv: Sequence[str] | None = None) -> int:
    """Run validation and return a process-compatible status code."""
    parser = _parser()
    resources = ExitStack()
    try:
        namespace = parser.parse_args(argv)
        exhaustive_shard = _exhaustive_shard(namespace.exhaustive_shard)
        slow_shard = _slow_shard(namespace.slow_shard)
        strict = namespace.strict or _environment_flag("PACKING_VALIDATE_STRICT")
        deep = namespace.deep or _environment_flag("PACKING_VALIDATE_DEEP") or strict
        _validate_invocation(
            strict=strict,
            only=namespace.only,
            fast=namespace.fast,
            pre_push=namespace.pre_push,
            records=namespace.records,
            edit=namespace.edit,
            checks=namespace.checks,
            frontend=namespace.frontend,
            sweeps=namespace.sweeps,
            suite_a=namespace.suite_a,
            suite_b=namespace.suite_b,
            suite_c=namespace.suite_c,
            suite_d=namespace.suite_d,
            geometry=namespace.geometry,
            typecheck=namespace.typecheck,
            measure_verifier=namespace.measure_verifier,
            since=namespace.since,
            push=namespace.push,
            include_reachable_slow=namespace.include_reachable_slow,
            skip=namespace.skip,
            exhaustive_shard=exhaustive_shard,
            slow_shard=slow_shard,
        )
        jobs_value = namespace.jobs or os.environ.get("PACKING_VALIDATE_JOBS")
        jobs = (
            _positive_integer("--jobs", jobs_value)
            if jobs_value is not None
            else (os.process_cpu_count() or DEFAULT_CPU_COUNT)
        )
        inner_value = namespace.inner_jobs or os.environ.get("PACKING_VALIDATE_INNER_JOBS")
        inner_jobs = (
            _positive_integer("--inner-jobs", inner_value)
            if inner_value is not None
            else max(1, jobs // INNER_JOB_DIVISOR)
        )
        if namespace.timeout_seconds is not None:
            timeout_name = "--timeout-seconds"
            timeout_value = namespace.timeout_seconds
        else:
            timeout_name = "PACKING_VALIDATE_TIMEOUT_SECONDS"
            timeout_value = os.environ.get(timeout_name)
        timeout_is_explicit = timeout_value is not None
        timeout_seconds = (
            _positive_seconds(timeout_name, timeout_value)
            if timeout_value is not None
            else DEFAULT_TIMEOUT_SECONDS
        )
        _validate_runtime()
        _validate_pytest_environment()
        require_project_root(PROJECT_ROOT)
        selected = _select_steps(
            only=namespace.only,
            fast=namespace.fast,
            pre_push=namespace.pre_push,
            records=namespace.records,
            edit=namespace.edit or namespace.push,
            checks=namespace.checks,
            frontend=namespace.frontend,
            sweeps=namespace.sweeps,
            suite_a=namespace.suite_a,
            suite_b=namespace.suite_b,
            suite_c=namespace.suite_c,
            suite_d=namespace.suite_d,
            geometry=namespace.geometry,
            typecheck=namespace.typecheck,
            measure_verifier=namespace.measure_verifier,
            skip=namespace.skip,
        )
        exclusive_step_name = ""
        if namespace.push:
            base = namespace.since or "origin/main"
            paths = changed_paths(base)
            selection = select_for_paths(paths, selected)
            selected = list(selection.steps)
            # Keep both subprocess phases on the same complete change set as the
            # prerequisites. A file also avoids argv size limits on broad changes.
            directory = resources.enter_context(TemporaryDirectory(prefix="packing-push-"))
            paths_file = Path(directory) / "changed-paths.json"
            paths_file.write_text(json.dumps(paths), encoding="utf-8")
            step = _push_test_step(
                base, paths_file=paths_file, include_slow=namespace.include_reachable_slow
            )
            reason = _whole_selection_reason(selection, paths)
            _announce(
                namespace,
                f"== pre-push prerequisites: {len(selected)}/{selection.universe_size} "
                f"from {len(paths)} changed paths ==",
                *([reason] if reason is not None else []),
            )
            # A large proper subset can cost as much as the whole fallback. When both
            # resource settings are implicit and there are enough selected files to
            # occupy the host, let the edit pool drain, then give pytest the host. The
            # edit floor retains its usual outer parallelism; explicit settings keep
            # their exact existing allocation.
            if step.broad and jobs_value is None and inner_value is not None:
                # Keep the caller's explicit inner cap and the old broad allocation;
                # only fully implicit settings enter the new two-phase scheduler.
                jobs = 1
            if (
                jobs > 1
                and jobs_value is None
                and inner_value is None
                and (step.broad or (step.reachable_test_files or 0) >= jobs)
            ):
                exclusive_step_name = step.name
            selected = [*selected, _push_storage_step(base), step]
            scope = "the whole suite" if step.broad else "a reachable subset"
            _announce(
                namespace,
                f"== pre-push floor against {base}: added-blob guard, and tests select {scope} "
                f"({'quick + slow' if namespace.include_reachable_slow else 'quick'} lane) ==",
                "",
            )
        elif namespace.since:
            paths = changed_paths(namespace.since)
            selection = select_for_paths(paths, selected)
            selected = list(selection.steps)
            reason = _whole_selection_reason(selection, paths)
            _announce(
                namespace,
                f"== change-scoped against {namespace.since}: {len(paths)} paths ==",
                f"  {len(selected)} steps reachable from those paths"
                if reason is None
                else reason,
                "",
            )
        if namespace.budgets or namespace.list:
            return _render_early_exit(namespace, selected)
        environment = _worktree_environment(
            _validation_environment(),
            project_root=PROJECT_ROOT,
            workbench_root=WORKBENCH_ROOT,
        )
        environment["PACK_JOBS"] = str(inner_jobs)
        # The job's step summary is this process's channel alone (`_report_failure_class`).
        _ = environment.pop("GITHUB_STEP_SUMMARY", None)
        context = Context(
            deep=deep,
            strict=strict,
            jobs=jobs,
            inner_jobs=inner_jobs,
            environment=environment,
            exclusive_step_name=exclusive_step_name,
            exhaustive_shard=exhaustive_shard,
            slow_shard=slow_shard,
            timeout_seconds=timeout_seconds,
            timeout_is_explicit=timeout_is_explicit,
            enforce_budget=namespace.enforce_budget
            or _environment_flag("PACKING_VALIDATE_ENFORCE_BUDGET"),
        )
        _begin_artifacts(context, selected)
        summary = _run_selected(selected, context, namespace.only, namespace.skip)
        summary.budget = _judge_budget(
            summary,
            tier_id=_tier_id(namespace),
            jobs=jobs,
            inner_jobs=inner_jobs,
            force=context.enforce_budget,
            pull_request=_hosted_pull_request(),
        )
    except ParserExitError as error:
        if error.message:
            stream = sys.stdout if error.status == 0 else sys.stderr
            print(error.message, end="", file=stream)
        return error.status
    except gate_budgets.BudgetError as error:
        print(f"packing-validate: error: {error}", file=sys.stderr)
        return 2
    except (UsageError, StepFailureError, ProjectLayoutError) as error:
        print(f"packing-validate: error: {error}", file=sys.stderr)
        return 2 if isinstance(error, (UsageError, ProjectLayoutError)) else 1
    finally:
        resources.close()

    if namespace.format == "json":
        print(json.dumps(asdict(summary), indent=2))
        return _summary_status(summary, strict=strict)
    return _render_text(summary, strict=strict)


if __name__ == "__main__":
    raise SystemExit(main())
