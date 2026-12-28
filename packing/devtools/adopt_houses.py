# ruff: noqa: RUF001 -- this module writes case prose, whose typography uses curly apostrophes.
"""Move each case record to the house `devtools.select_houses` derives from the register.

The register held confirmed, reviewed upper bounds by others below their case records'
ceilings, each *pending adoption*, while house adoption waited for jlevy/squares#403; the
owner lifted that wait on 11 October 2026. For every count whose house moves, this writes:

- **the case record's front matter**: the reported and the verified upper bound move
  together to the house's exact side, the reported lane citing the source's report and
  the verified lane its confirming replay; the earlier house becomes a priority note,
  kept as history; every confirmed certificate at the count, selected or not, joins the
  case's evidence roster, which is what lets `check_certificate_citations` drop its
  deferrals; the source joins the resources; a conjectured optimum the house is below,
  wherever its print may round, is withdrawn, and any other stays (`conjecture_stands`);
  a blocker that only said the verified lane trailed the report goes;
- **the case record's body**: a dated paragraph under the title that states the move,
  and a section after the verification code that says whose certificate the house is,
  how it was confirmed here and which certificates it replaces;
- **the coverage register**: the count's selected override names the new source, the
  reports the earlier one superseded name the new one, and the earlier selected claim is
  itself recorded as superseded;
- **the deferrals**: every `certificate-citation-deferrals.yaml` entry whose evidence a
  case record now cites is removed, as that file requires;
- **the prior state**: before the first record is written, each moved record's complete
  earlier text is retained in the archive of the pass that moves it (`prior_state`), as
  the Ry-Xu and Gupta adoptions retain theirs, so the tests of a source this adoption
  displaced can still draft its case as that source held it, and the writer can be
  replayed from what each pass read. The earlier houses are not copied: each is rebuilt
  from its own retained packet.

The drawing, `witnesses/known-best/n-NNN.yaml`, is `devtools.upper_bound_houses`'s; this
refuses a count that module does not house. A new house is a new witness, so what follows
a write is the regularization guide's "When a Witness Changes", not the axis tool's
refresh alone: `build_known_best_atlas --update` for the witness, the axis tool's
`--update-atlas`, `default_drawings --update`, then the strong generators on each count it
reads `pending`, in the same pull request, with each re-housed count's drawing listed
before and after. The house rule defers no re-housed count's runs to
`default_drawings.PENDING_ALLOWED`: an adoption whose runs do not fit under the pass's
compute cap waits with them, staged in `select_houses.PENDING_ADOPTION`. The adoptions of
#553, #598 and #614 ran only the axis tool's refresh and left twenty counts without a
strong generator's decision, n = 176 drawn raw (think-sfas). So a write, and `--dry-run`,
print what the moves owe the regularized layer (`regularization_owed`): the counts, the
commands with run directories no earlier run has named, and what they cost;
`default_drawings --check-state` fails until each pending count is decided, and while the
allowlist defers the runs of a witness whose house has moved since
(`default_drawings.deferral_problems`, keyed on the witness, not on a pass's day).
`adopt_case` is the generator's half: `generate_frontier_case` redrafts an adopted case
through it (`source_supersession.adopt_selected_report`), which keeps the house and takes
the ordinary lower lanes from the draft.

It is idempotent: a count already at its house is left alone, so a second run writes
nothing, and ``--check`` reports any adopted count whose record differs from its house.

**The house rule** (packing/campaign/result-import.md, "The House Rule") leaves nothing
here to a person: the house is the smallest validated side, and a count whose adoption
waits does so only staged in `select_houses.PENDING_ADOPTION` with the bead that adopts
it, which `plan` leaves to that bead's pull request. Until the counts are adopted, their
records keep the houses the rule of 15 October chose, and say why, with no wait left to
the owner (review A2 of #660): an adopted record's certificate section names each
certificate the lifted hold kept out (`select_houses.LIFTED`) below its house, why it
waited, that the house rule lifted the hold, and the bead its staged adoption waits
under, and so does a dated paragraph under the title of a record no pass houses
(`held_note`), which also cites the held certificate's evidence; an algebraic certificate
below the house, which that rule left out (RP-3), is named in the section the same way,
its adoption staged for the writer. Every replay and check here reads the records as
written (`recorded_days`, `select_houses.select(recorded=...)`).

Usage, from ``packing/`` with the project interpreter::

    python -m devtools.adopt_houses             # write
    python -m devtools.adopt_houses --dry-run   # list what would move
    python -m devtools.adopt_houses --check     # hold every adopted case to its house
    python -m devtools.adopt_houses --refresh   # full replay, refusing later lower layers
    python -m devtools.adopt_houses --refresh-openings  # only the current dated paragraph
    python -m devtools.adopt_houses --refresh --n 155 229  # only those records

``--refresh`` brings every adopted record's evidence roster, dated paragraph and
certificate section to what its last pass's writer writes now, from the record that pass
read, and every held count's note to the lifted holds. It refuses a record whose lower
lanes have changed since that pass, before writing any record: reconciling those later
writers' evidence and prose needs an explicit merge rather than a historical replay.
A record changes this way when the register gains a confirmed certificate at its count.
For an opening-only wording correction, ``--refresh-openings`` leaves all other bytes
alone, including evidence and prose a later lower-bound writer has added. Both refreshes
also bring each adopted count's selected override reason in the coverage register to
what the writer writes now (`override_reason`), which ``--check`` holds. ``--n`` limits
either refresh to the records it names, so a writer change at a few counts is applied
without replaying a record whose later layer the full refresh refuses.

**A later pass.** A later import adopted the same way needs:

- its register entry at `V3`/`C3` with an accepted review covering it;
- its packet in `upper_bound_houses._sources`, each count it houses in
  `upper_bound_houses.ADOPTED`, and those counts under the pass's day in
  `upper_bound_houses.LATER_PASSES`, which dates every sentence, note, review date and
  coverage reason this writes for them;
- a coverage-register entry for its source key whose scope holds each count it houses.
  Where that entry declares a `claims_record`, the record must print the in-corpus claims,
  since `_value` holds the selected value to its print: a record that holds only claims
  beyond the corpus refuses the adoption. Such a source takes a second entry for its
  in-corpus counts with no claims record, as issue 506's does (`coverage_source`); Hunt
  3's moved its `claims_record` to `claims.json` for the same reason;
- its prose in `RESULTS` and each count's credit in `CREDITS` here.

`select_houses` then names the counts and this writes them. A count an earlier pass
adopted is adopted again in place: the earlier pass's paragraph, section and verified
statements are marked as history (`historical`), its house becomes a note dated from the
day it was adopted until this one, and its selected override becomes a superseded row.
The pass retains each record it moves, as it stood before, in an archive of its own day;
the earlier pass's archive is never rewritten, so the writer can be replayed from each
count's state before its last pass (`before_last_pass`) and the history readers still
find each count as it stood before its first (`read_history`).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any, cast

import yaml
from strif import atomic_output_file

from devtools import apply_closed_form as closed_form
from devtools import default_drawings, exact_sides, select_houses
from devtools import upper_bound_houses as houses
from sqpack.known_best import case_number_from_path, sorted_case_paths
from sqpack.yamlio import safe_load

ROOT = select_houses.ROOT
REPO = select_houses.REPO
FRONTIER = select_houses.FRONTIER
COVERAGE = FRONTIER / "source-coverage.yaml"
BIBLIOGRAPHY = ROOT / "resources/bibliography.yaml"
DEFERRALS = ROOT / "devtools/certificate-citation-deferrals.yaml"
PRIOR_FORMAT = "house-adoption-prior-frontier-v1"
WIDTH = 96
FINAL_REVIEW = "docs/project/reviews/review-2026-10-11-final-upper-bounds.md"
FOOTER = "<!-- This document follows common-doc-guidelines.md."
PLACES = select_houses.DISPLAY_PLACES
#: Longest exact fraction the prose writes out; a longer one is given by its decimals.
FRACTION_CHARS = 72
#: The verifier table, which `render_case_verifiers` writes into the body, not this.
VERIFIER_TABLE = re.compile(
    r"<!-- BEGIN verification code.*?<!-- END verification code -->", re.DOTALL
)
#: Counts whose body a pass marked as history by hand, in prose no tool writes in a fixed
#: form (`historical`): the first pass, on 11 October 2026, the SQUISH update sections at
#: 155, 258, 263 and 302 and the grid prose at 308, and the pass of 19 October 2026 the
#: intake's staging paragraph, grid sentence and packing section at 183 (T-220), and lane
#: L104's pass of 11 November 2026 the grid sentence and packing section at 157 (T-293) and
#: the packing section's opening at 132 (T-292), review F14 of #958, and lane L170's pass of
#: 15 November 2026 the grid sentence and packing section at 90 (T-303), as at 157, and the
#: pass of 27 December 2026 (think-307l) the intake's staging paragraph, the interval
#: sentence and the packing section at 72 (T-532), as at 90, and the pass of 28 December
#: 2026 (think-vaoh) the staging paragraph, the interval sentence and the packing section
#: there again, for T-533. Only their owned parts are the writer's.
HAND_MARKED = frozenset({72, 90, 132, 155, 157, 183, 258, 263, 302, 308})
#: The first pass whose writer also marks the closing sentence of a T-155 view's section as
#: history (`_regularized_certificate`); earlier passes' records read as they wrote them.
VIEW_SECTION_FROM = "2026-10-19"
#: The pass that retained and registered Couzo's #672 (T-227), from which the intake's and
#: T-199's sentences saying it was not retained are history (`_retained_672`).
RETAINED_672_FROM = "2026-10-22"
#: The first pass whose writer marks an earlier section's staged-adoption sentence as history
#: (`staged_history`): on 20 October 2026 issue 678's certificate (T-223) took 204 off T-193's
#: staged adoption, the first staged count a smaller packing overtook in a written section.
STAGED_HISTORY_FROM = "2026-10-20"


@dataclass(frozen=True)
class Prose:
    """What a case body says of one adopted result's certificates."""

    author: str
    reported: str
    producer_route: bool
    ai: str
    #: Where the source itself ran this repository's maintained routes, what to say instead.
    routes: str = ""
    #: What the source says of where the packing came from and what was measured of it
    #: here, where its review asked the record to say so (T-160's RD-1, RD-5 and RD-7).
    lineage: str = ""
    #: Each count's own lineage paragraph, where one result's counts have different starts
    #: and measurements (T-223: Polkovskyi's construction at 204, de Winter's #668 packing at
    #: 260; review A4 of #706); `lineage` stands for a count this does not name.
    lineage_at: Mapping[int, str] | None = None
    #: Whether `devtools.check_half_angle_area`, the third exact route, decided the
    #: certificate too. T-220's replay ran the two maintained routes only, so its record
    #: says no third route decided it rather than that one did. A string is the clause the
    #: record writes instead, where the review decided the certificate on an exact route of
    #: its own that no verifier entry names (T-224, A5 of the 21 October review).
    third_route: bool | str = True
    #: Which confirmation the verified bound's sentence names, as the register's relation
    #: reads it (`verifier_registry.LABELS`). T-223's two routes share the corner verifier
    #: its source reports running, so its replay shares the producer's components.
    confirmation: str = "independently re-implemented"
    #: Whose re-implementation it is, where its author's system family is also the
    #: producer's: epistemics.md's confidence order states that diversity after the level
    #: (rule 4). T-239's review checker is by a Claude agent, as its search was (review A4
    #: of #757).
    diversity: str = ""
    #: What the retained packet holds of the certificate: the certificate, or, where the
    #: packet is derived-only, the exact fact derived from it (T-239, review A5 of #757).
    retained: str = "it"
    #: How the certificate states each square. T-196's states a rational centre and the
    #: rotation's cosine and sine, which the adapter turns into a half-angle tangent.
    squares: str = "a rational centre and the tangent of its half-angle"
    #: For an algebraic house, what decided it here, in place of the two rational routes'
    #: sentence (`section`). Unset, `sqpack`'s exact verifier over the field alone, as for
    #: PR #574's algebraic certificates (T-174).
    field_routes: str = ""
    #: For an algebraic house, how its witness states each square in the field.
    field_squares: str = "its centre and the cosine and sine of its rotation"


#: What the stage 4 review of issue 1001 (lane L186, think-skt8) decided on each of its five
#: certificates, the clause the case records write after the maintained routes.
REVIEW_1001 = (
    ", and the 16 November review’s clean-room checker, frozen before any producer, witness "
    "or verifier code was read, decided it again by separating axes in integers and by exact "
    "clipping in GMP rationals over every square, wall and pair; its 32 controls at this "
    "count, stated beforehand as rules, were each decided as stated"
)

#: What the stage 4 review of issue 1009 (lane c-review-1009-1117, think-evxy) decided on
#: each of its thirteen certificates, the clause the case records write after the maintained
#: routes.
REVIEW_1009 = (
    ", and the 17 November review’s clean-room checker, frozen before any producer, witness "
    "or verifier code was read, decided it again by separating axes in integers from its "
    "centres and half-angle tangents and by exact clipping in GMP rationals from its corners, "
    "each run on both of its forms, over every square, wall and pair; its 37 controls at this "
    "count, stated beforehand as rules, were each decided as stated"
)

#: What the stage 4 review of issue 1038 (lane r1038, think-3ape) decided on its certificate,
#: the clause the case record writes after the maintained routes.
REVIEW_1038 = (
    ", and the 20 November review’s clean-room checker, frozen before any producer, witness "
    "or verifier code was read, decided it again by separating axes in integers from its "
    "centres and unit bases and by exact clipping in GMP rationals from its corners over "
    "every square, wall and pair; its 36 controls, stated beforehand as rules, were each "
    "decided as stated"
)

REVIEW_1020 = (
    ", and the 18 November review of record’s clean-room checker, frozen before any producer, "
    "witness or verifier code was read, decided it again by separating axes in integers from "
    "its poses and by exact clipping in GMP rationals from its corners, each form natively "
    "and in the other’s terms, over every square, wall and pair; its 35 controls, stated "
    "beforehand as rules, were each decided as stated but one whose rule the review restated "
    "after its freeze; an additional blind review’s checker decided it again too"
)

#: What the stage 4 review of issues 1021 and 1022 (lane r1021-1118, think-gqzz) decided on
#: each of their two certificates, the clause the case records write after the maintained
#: routes.
REVIEW_1021 = (
    ", and the 18 November review’s clean-room checker, frozen before any certificate was "
    "read, decided it and its Witness/v2 twin again by separating axes in integers and by "
    "exact clipping in GMP rationals over every square, wall and pair; its 45 controls at "
    "this count, stated beforehand, were each decided as stated"
)

#: What the stage 4 review of issue 1031 (lane r1031-1118, think-r3tn) decided on its
#: certificate, the clause the case record writes after the maintained routes.
REVIEW_1031 = (
    ", and the 18 November review’s clean-room checker, frozen before any certificate was "
    "read, decided it and its Witness/v2 twin again by separating axes in exact rationals "
    "and by exact clipping in GMP rationals over every square, wall and pair; 34 of its 36 "
    "controls, stated beforehand, were decided as stated, and two as the side rule gives, "
    "against a rule its plan stated wrongly for this certificate"
)

#: Each adopted result, as its register entry and its review describe it.
RESULTS: dict[str, Prose] = {
    "T-368": Prose(
        author="Joost de Winter",
        reported=(
            "in the [20 November follow-up to issue 1038]"
            "(https://github.com/jlevy/squares/issues/1038#issuecomment-7046716722)"
        ),
        producer_route=False,
        ai=(
            "The source credits Codex under Joost de Winter’s direction with the "
            "refinement and algebraic reconstruction."
        ),
        lineage=(
            "The source identifies jazivxt’s public Kaggle submission as the layout and "
            "Doğa Özden’s T-334 as the starting exact certificate. The original input in "
            "the new attachment is byte-identical to the retained T-334 source. T-334 "
            "and its earlier certificate credit remain history. The rational and "
            "degree-seven certificates in the later follow-up are two forms of one "
            "dated contribution; this house uses the stronger degree-seven side. The "
            "[exact scalar comparison]"
            "(../resources/web/de-winter-1038-followup-2026-11-20/"
            "receipts/side-comparison.json) "
            "places it about 1.72780877985e-61 below its rational sibling, which is "
            "about 9.6587073354e-14 below T-334 contracted to first contact. The "
            "[report-order disposition]"
            "(../resources/web/de-winter-1038-followup-2026-11-20/review/report-order.json) "
            "admits that later contribution under Option D.\n\n"
            "An earlier held local solve printed a limiting side agreeing with this "
            "algebraic side through 63 fractional places, but its exact-limit output "
            "has no valid certificate. Its retained rational view is above both "
            "submitted sides. The earlier scalar check proved root isolation, "
            "irreducibility and ordering; the complete executions cited here establish "
            "finite geometry. Scalar agreement does not establish pose identity with "
            "the held solve. The original finder and the connection to Nevska’s "
            "side-only leaderboard entry remain unresolved; no historical priority "
            "or superiority over an unrounded leaderboard value is claimed."
        ),
        third_route=False,
        confirmation="independently re-implemented, with prior exposure disclosed",
        field_routes=(
            "`sqpack`’s maintained exact field verifier accepted the original "
            "degree-seven witness and rejected its whole-input duplicate-square and "
            "outside-box controls, each after 25,878 pair decisions. The separately "
            "authored degree-seven checker proved all 228 unit bases, 3,648 corner-wall "
            "inequalities and all four axes for each of the 25,878 unordered pairs; "
            "its eleven predeclared controls behaved as expected. It uses separate "
            "parser, quotient-field arithmetic and separation code. Its frozen "
            "authoring record discloses exposure to the earlier independent rational "
            "implementation, the maintained verdict and field metadata, and a small "
            "part of the source encoding. This is an independent implementation with "
            "prior exposure, not an entirely blind authoring claim."
        ),
        field_squares="its centre and two orthonormal unit edge vectors",
    ),
    "T-338": Prose(
        author="Joost de Winter",
        reported=(
            "in his [21 November follow-up to issue 997]"
            "(https://github.com/jlevy/squares/issues/997#issuecomment-7058975230)"
        ),
        producer_route=False,
        ai="The author names GPT6.2 Astra as his AI tool for this certificate.",
        routes=(
            "Both maintained routes read the same exact rational certificate and share "
            "rational arithmetic and separating-axis methods. The independent review "
            "derived the corners and comparisons with separate source-only code; it read "
            "no producer program or maintained geometry implementation before freezing."
        ),
        lineage=(
            "Credit remains jazivxt, improved and refined by Joost de Winter. The new "
            "side is about 2.6981580737e-11 below T-304 and 8.7942390308e-12 below T-304 "
            "contracted to its first contact, so option D admits the refinement against "
            "that registered predecessor. Nearest centres pair one to one under the "
            "identity: the largest move is 0.0304373 and the largest turn 0.09344 degrees; "
            "all 40 tilted squares pair with the same tilt sign. The final contraction "
            "of the enclosed input is only about 8.994039e-73. "
            "The [16 November project run of Evan Daniel’s regularizer]"
            "(../cases/regularized_drawings/think-32cl-2026-11-16/README.md) "
            "already recorded a "
            "local-side display that matches this candidate at 65 significant digits. "
            "The candidate is about 9.99404e-20 below that run’s rational envelope. "
            "The [supporting scalar audit]"
            "(../resources/web/de-winter-997-followup-2026-11-21/receipts/"
            "held-row3-comparison.json) "
            "does not establish pose identity or strict order against the unrounded "
            "local minimum: the solved coordinates and a certified root interval are "
            "not retained. This is an S2 numerical refinement, without a first-discovery "
            "claim for that limiting value."
        ),
        third_route=(
            ", and the 21 November independently prompted review checked all 90 unit "
            "squares, 1,440 vertex-wall inequalities and 4,005 pairs with 16,020 edge-normal "
            "tests; all 13 controls declared beforehand returned their stated outcomes"
        ),
        diversity="by a Codex agent, sharing the producer’s OpenAI system family",
        retained="the original exact centre/half-angle gzip and its reversible reading copy",
        squares="a rational centre and the tangent of its signed counterclockwise half-angle",
    ),
    "T-128": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#451](https://github.com/jlevy/squares/issues/451)",
        producer_route=True,
        ai="",
    ),
    "T-130": Prose(
        author="Francisco Couzo",
        reported=(
            "in a comment on "
            "[pull request #460](https://github.com/jlevy/squares/pull/460#issuecomment-6070798890)"
        ),
        producer_route=True,
        ai="",
    ),
    "T-134": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#476](https://github.com/jlevy/squares/issues/476)",
        producer_route=True,
        ai="The author says the search was written with Claude under his direction.",
    ),
    "T-136": Prose(
        author="Nate Chaoweeraprasit",
        reported="on [jlevy/squares#481](https://github.com/jlevy/squares/issues/481)",
        producer_route=False,
        ai=(
            "The source states that SQUISH’s solver, its verification and the issue were "
            "written with Claude Opus 5.5 under the author’s direction."
        ),
    ),
    "T-139": Prose(
        author="Evan Daniel",
        reported="in his repository’s `search/trio126` directory, on no issue",
        producer_route=False,
        ai="The source’s commit names Claude Opus 5.5 as co-author.",
    ),
    "T-140": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#488](https://github.com/jlevy/squares/issues/488)",
        producer_route=True,
        ai=(
            "The author says the search code and the request were written with Claude "
            "under his direction."
        ),
    ),
    "T-141": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#489](https://github.com/jlevy/squares/issues/489)",
        producer_route=False,
        ai=(
            "The author says the search code and the request were written with Claude "
            "under his direction."
        ),
    ),
    "T-146": Prose(
        author="Evan Daniel",
        reported="in his regularized record lists, on no issue",
        producer_route=False,
        ai=(
            "The source’s credits say the repository’s work was produced by Claude "
            "(Anthropic) under human direction."
        ),
    ),
    "T-147": Prose(
        author="PingYou Ltd",
        reported="on [jlevy/squares#503](https://github.com/jlevy/squares/issues/503)",
        producer_route=False,
        ai=(
            "The source’s first commit and the issue as first posted said that verification, "
            "comparison review and package preparation were assisted by OpenAI Codex; the "
            "pinned commit removed that sentence, giving no reason. Asked which account "
            "stands, the author wrote on jlevy/squares#503 on 12 October 2026: “Both "
            "solutions were AI assisted by ‘PY’, an unreleased agentic AI offering by "
            "PingYou Ltd.”"
        ),
        routes=(
            "The source ran both maintained routes itself before reporting; both predate it, "
            "and the third route is independently re-implemented."
        ),
    ),
    "T-148": Prose(
        author="PingYou Ltd",
        reported="on [jlevy/squares#504](https://github.com/jlevy/squares/issues/504)",
        producer_route=False,
        ai=(
            "The source makes no statement about AI assistance; the same author’s n207 "
            "release, eight minutes earlier, removed a disclosure of OpenAI Codex assistance "
            "at its pin. Asked which account stands for both releases, the author wrote on "
            "jlevy/squares#503 on 12 October 2026: “Both solutions were AI assisted by ‘PY’, "
            "an unreleased agentic AI offering by PingYou Ltd.”"
        ),
        routes=(
            "The source ran both maintained routes itself before reporting; both predate it, "
            "and the third route is independently re-implemented."
        ),
    ),
    "T-149": Prose(
        author="Daniil Ostashev",
        reported="on [jlevy/squares#501](https://github.com/jlevy/squares/issues/501)",
        producer_route=False,
        ai="The source states nothing about AI assistance.",
    ),
    "T-150": Prose(
        author="Robert Barnett",
        reported="on [jlevy/squares#505](https://github.com/jlevy/squares/issues/505)",
        producer_route=False,
        ai=(
            "The author discloses OpenAI Codex assistance with the solver, the certificate "
            "and checker code, source review and preparation."
        ),
    ),
    "T-151": Prose(
        author="Nate Chaoweeraprasit",
        reported="on [jlevy/squares#500](https://github.com/jlevy/squares/issues/500)",
        producer_route=False,
        ai=(
            "The source states that SQUISH’s solver, its verification and the issue were "
            "written with Claude Opus 5.5, and that the Mondrian composition method was "
            "formulated by the author and implemented with Claude Opus 5.5, under his "
            "direction."
        ),
    ),
    "T-152": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#506](https://github.com/jlevy/squares/issues/506)",
        producer_route=True,
        ai=(
            "The author says the search code and the request were written with Claude "
            "under his direction."
        ),
    ),
    "T-158": Prose(
        author="Daniil Ostashev",
        reported="on [jlevy/squares#528](https://github.com/jlevy/squares/issues/528)",
        producer_route=False,
        ai=(
            "The issue says the author set up an AI-assisted research loop and drove it with "
            "his own ideas, the rectangle library and the composition being his, and that AI "
            "agents wrote and ran the search, composition and verification code."
        ),
    ),
    "T-160": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#552](https://github.com/jlevy/squares/issues/552)",
        producer_route=False,
        ai=(
            "The issue says the search code, the run and the request were done with Claude "
            "(Claude Code), which Evan Daniel directed and reviewed."
        ),
        lineage=(
            "The author states that the packing came from a time-travel test of his "
            "size-chaining explorer, restarted from this register as it stood on 5 October, "
            "and that it descends from Francisco Couzo’s 5 October packing of 155 squares "
            "with one square removed; he asks that the start be credited to that packing, and "
            "it is. Measured here, the packing is another arrangement than T-136’s: no "
            "symmetry of the box pairs the two square for square. The measurements are "
            "consistent with the author’s account of the start and do not establish it: 43 "
            "squares of Couzo’s 155 reappear to the digit, but so do 45 of his 154, and the "
            "round-by-round trace is not published."
        ),
    ),
    "T-161": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#561](https://github.com/jlevy/squares/issues/561)",
        producer_route=True,
        ai=(
            "The author states that OpenAI Codex assisted the continuing search, the "
            "application work, the source audit, the verification orchestration and the "
            "request, that earlier search code and submissions were prepared with Claude "
            "Code, and that he directed the work."
        ),
    ),
    "T-162": Prose(
        author="Daniil Ostashev",
        reported="on [jlevy/squares#562](https://github.com/jlevy/squares/issues/562)",
        producer_route=False,
        ai=(
            "The issue says the author drives an AI-assisted research loop with his own "
            "ideas, the rectangle library and the composition being his, and that AI agents "
            "wrote and ran the search, composition and verification code."
        ),
        lineage=(
            "The issue says the 129 is cut from the n = 302 house of the time, Evan Daniel’s "
            "view of Nate Chaoweeraprasit’s SQUISH packing, and re-optimised, and that the "
            "204 and 303 are new arrangements. Measured here, the 129 pairs square for square "
            "with neither Ryan Xu’s packing nor T-146’s, though 46 of Xu’s squares lie in "
            "place under a quarter turn, and 49 of the 302’s reappear in it by pose; that "
            "supports the author’s account and establishes none of it."
        ),
    ),
    "T-165": Prose(
        author="Francisco Couzo",
        reported=(
            "in [his repository](https://github.com/franciscouzo/square-packing) on 12 "
            "October 2026, with no issue"
        ),
        producer_route=True,
        ai=(
            "The commit makes no statement about AI assistance; the author’s issues of 12 "
            "and 13 October say OpenAI Codex assisted the search and verification and that "
            "he directed the work."
        ),
    ),
    "T-168": Prose(
        author="PingYou Ltd",
        reported="on [jlevy/squares#566](https://github.com/jlevy/squares/issues/566)",
        producer_route=False,
        ai="The pinned source makes no statement about AI assistance.",
        routes=(
            "The source ran both maintained routes itself on its corners witnesses; those "
            "runs are its own, and the replay here is independently re-implemented."
        ),
    ),
    "T-169": Prose(
        author="PingYou Ltd",
        reported="on [jlevy/squares#567](https://github.com/jlevy/squares/issues/567)",
        producer_route=False,
        ai="The pinned source makes no statement about AI assistance.",
        routes=(
            "The source ran both maintained routes itself on its corners witnesses; those "
            "runs are its own, and the replay here is independently re-implemented."
        ),
    ),
    "T-170": Prose(
        author="PingYou Ltd",
        reported="on [jlevy/squares#568](https://github.com/jlevy/squares/issues/568)",
        producer_route=False,
        ai=(
            "The issue states that computation, checking and submission preparation were "
            "AI-assisted; the pinned source makes no statement about AI assistance."
        ),
        routes=(
            "The source ran both maintained routes itself on its corners witnesses; those "
            "runs are its own, and the replay here is independently re-implemented."
        ),
    ),
    "T-171": Prose(
        author="PingYou Ltd",
        reported="on [jlevy/squares#569](https://github.com/jlevy/squares/issues/569)",
        producer_route=False,
        ai=(
            "The issue states that computation, checking and submission preparation were "
            "AI-assisted; the pinned source makes no statement about AI assistance."
        ),
        routes=(
            "The source ran both maintained routes itself on its corners witnesses; those "
            "runs are its own, and the replay here is independently re-implemented."
        ),
    ),
    "T-173": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#573](https://github.com/jlevy/squares/issues/573)",
        producer_route=True,
        ai=(
            "The issue says Gemini was used for the search implementation, the verification "
            "orchestration and the issue’s preparation, directed by the author."
        ),
    ),
    "T-174": Prose(
        author="PingYou Ltd",
        reported="in [pull request #574](https://github.com/jlevy/squares/pull/574)",
        producer_route=False,
        ai=(
            "The source makes no statement about AI assistance in this pull request; for "
            "its #503 and #504 certificates the author said on 12 October 2026 that they "
            "were AI assisted by ‘PY’, an unreleased agentic AI offering by PingYou Ltd."
        ),
        routes=(
            "The source ran both maintained routes itself on its corners witnesses; those "
            "runs are its own, and the replay here is independently re-implemented."
        ),
    ),
    "T-175": Prose(
        author="Daniil Ostashev",
        reported="on [jlevy/squares#575](https://github.com/jlevy/squares/issues/575)",
        producer_route=False,
        ai=(
            "The issue says the author drives an AI-assisted research loop with his own "
            "ideas, merging the tilted bands being his, and that AI agents wrote and ran the "
            "search and verification code."
        ),
    ),
    "T-181": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#583](https://github.com/jlevy/squares/issues/583)",
        producer_route=True,
        ai=(
            "The author says OpenAI Codex assisted the search implementation, the "
            "verification orchestration and the requests, that earlier search work used "
            "Claude Code, and that he directed the work."
        ),
    ),
    "T-182": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#586](https://github.com/jlevy/squares/issues/586)",
        producer_route=True,
        ai=(
            "The author says OpenAI Codex assisted the search implementation, the "
            "verification orchestration and the requests, that earlier search work used "
            "Claude Code, and that he directed the work."
        ),
    ),
    "T-183": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#593](https://github.com/jlevy/squares/issues/593)",
        producer_route=True,
        ai=(
            "The source discloses Gemini assistance with solver scripting, precision checks "
            "and formatting."
        ),
    ),
    "T-186": Prose(
        author="Mykhailo Polkovskyi",
        reported=(
            "in [his repository](https://github.com/Mishapolk/square-packing-records) on 14 "
            "October 2026, with no issue"
        ),
        producer_route=False,
        ai=(
            "The commit makes no statement about AI assistance; the author’s issue 593 "
            "discloses Gemini assistance with solver scripting, precision checks and "
            "formatting."
        ),
    ),
    "T-187": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#606](https://github.com/jlevy/squares/issues/606)",
        producer_route=False,
        ai=(
            "The issue says the search, the checks and the request were done with Claude "
            "(Claude Code), directed and reviewed by Evan Daniel."
        ),
        lineage=(
            "The author started his chain search from Ryan Xu’s packing and names Robert "
            "Barnett’s refinement of it as the record it improves, calling the result a "
            "different local minimum. Measured here pose by pose, it pairs one to one with "
            "Xu’s packing and with Barnett’s under the identity, nine squares moving beyond a "
            "tenth: another arrangement of Xu’s design, a refinement of neither (T-187)."
        ),
    ),
    "T-188": Prose(
        author="Francisco Couzo",
        reported=(
            "in [his repository](https://github.com/franciscouzo/square-packing) on 14 "
            "October 2026, with no issue"
        ),
        producer_route=True,
        ai=(
            "The commit makes no statement about AI assistance; the author’s issues of 13 and "
            "14 October say OpenAI Codex assisted the search and verification "
            "orchestration, that earlier search work used Claude Code, and that he directed "
            "the work."
        ),
        lineage=(
            "The certificate’s metadata seeds the author’s search from Daniil Ostashev’s "
            "certificate, whose digest is that of issue 575’s, though it labels it issue 501. "
            "Measured here pose by pose, it continues Ostashev’s issue-575 arrangement as the "
            "author’s issue-583 and issue-586 certificates did, five squares moving beyond a "
            "tenth against each: another arrangement of that design (T-188)."
        ),
    ),
    "T-190": Prose(
        author="Francisco Couzo",
        reported=(
            "in [his repository](https://github.com/franciscouzo/square-packing) on 15 "
            "October 2026, with no issue"
        ),
        producer_route=True,
        ai=(
            "The commit makes no statement about AI assistance; the author’s issue 607, of "
            "the day before, says OpenAI Codex assisted the search and verification "
            "orchestration, that earlier search work used Claude Code, and that he directed "
            "the work."
        ),
    ),
    "T-193": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#639](https://github.com/jlevy/squares/issues/639)",
        producer_route=True,
        ai=(
            "The issue says the solver, checkers and this batch were written and run with "
            "Claude (Anthropic) as a coding and research agent, directed and reviewed by the "
            "author."
        ),
        confirmation="reproduced with the producer’s code",
        field_squares=(
            "its centre, and the tangent of its half-angle with its quarter turns, from which "
            "the packet computes the cosine and sine of its rotation"
        ),
        field_routes=(
            "The source’s own checker, `verify_exact.py`, read first and run unchanged here, "
            "decided the form with four mutated controls refused: a reproduction with the "
            "producer’s code, on one route (T-193’s replay). The house’s witness is the "
            "packet’s derived fact of the retained form, each square’s basis computed "
            "exactly in the field, and `sqpack`’s exact separating-axis verifier, the one "
            "route over a number field maintained here, decided it over that field when the "
            "house was drawn, with its duplicate-square and outside-container controls (the "
            "packet’s receipts, which no evidence entry registers)."
        ),
    ),
    "T-195": Prose(
        author="PingYou Ltd",
        reported="in [pull request #622](https://github.com/jlevy/squares/pull/622)",
        producer_route=False,
        ai=(
            "The author says all of its submissions are PingYou Ltd’s, assisted by the PY "
            "agentic offering."
        ),
        routes=(
            "The source ran both maintained routes itself on its corners witness, so on them "
            "the replay reproduces its runs; the third route and the review’s clean-room "
            "checker, which share no code with any check it ran, are independently "
            "re-implemented."
        ),
    ),
    "T-197": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#669](https://github.com/jlevy/squares/issues/669)",
        producer_route=False,
        ai=(
            "The issue says the work was done with Claude (Claude Code), directed and "
            "approved by Evan Daniel."
        ),
        lineage=(
            "The author’s basin explorer started from Daniil Ostashev’s packing, the "
            "register’s witness for 155 when the search ran, and reached this one after a "
            "chain of 18 moves; the issue credits that packing as the start. Measured here "
            "square by square, no symmetry of the box pairs the two one to one, and the best "
            "assignment moves 29 squares beyond a tenth, sharing no tilt: a new arrangement "
            "found from Ostashev’s packing (T-197)."
        ),
    ),
    "T-199": Prose(
        author="Evan Daniel",
        reported=(
            "in [an update]"
            "(https://github.com/jlevy/squares/issues/674#issuecomment-6244298663) on "
            "[jlevy/squares#674](https://github.com/jlevy/squares/issues/674)"
        ),
        producer_route=False,
        ai=(
            "The issue says the work was done with Claude (Claude Code), directed and "
            "approved by Evan Daniel."
        ),
        lineage=(
            "The certificate is a dilation of the author’s binary64 packing by about "
            "1 + 10⁻¹² with rational half-angle tangents; measured here, it pairs one to one "
            "with his opening report (T-198), eight squares beyond a tenth. The issue credits "
            "Francisco Couzo’s #672 packing, itself after Joost de Winter’s #668, as the "
            "start; it carries de Winter’s four tilt bands but does not pair with his packing, "
            "and #672 is not yet retained, so that step is the source’s (T-199)."
        ),
    ),
    "T-218": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#659](https://github.com/jlevy/squares/issues/659)",
        producer_route=False,
        ai=(
            "The issue says the work was done with Claude (Claude Code), directed and "
            "approved by Evan Daniel."
        ),
        lineage=(
            "The author’s basin explorer descended to this packing from a rebuild of Nate "
            "Chaoweeraprasit’s SQUISH composition of #481, made from Kingbird’s s(152)_r2 "
            "corner piece and itsnaka’s s(88); the issue credits that composition for the "
            "construction. Measured here, the best assignment against the view of #481’s "
            "packing the case held moves ten squares beyond a tenth and keeps 226 within one: "
            "another arrangement of #481’s design (T-218)."
        ),
    ),
    "T-219": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#664](https://github.com/jlevy/squares/issues/664)",
        producer_route=False,
        ai=(
            "The issue says the work was done with Claude (Claude Code), directed and "
            "approved by Evan Daniel."
        ),
        lineage=(
            "The author’s basin explorer started from the register’s witness for 271 and "
            "found this packing with one tilt-swap move and a re-polish; the issue calls it a "
            "refinement of Francisco Couzo’s #561 packing of Nate Chaoweeraprasit’s SQUISH "
            "design and asks that both be credited. Measured here, it pairs one to one with "
            "#561’s packing, three squares beyond a tenth: Couzo’s arrangement continued, not "
            "a refinement in this record’s sense (T-219). The author’s comment of 20 October "
            "on the issue says he meant a different local minimum and asks to be named its "
            "finder, with #561’s packing and the SQUISH design it continues as its start, as "
            "at 146, 236 and 308; the case credits it so."
        ),
    ),
    "T-292": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#958](https://github.com/jlevy/squares/issues/958)",
        producer_route=False,
        ai=(
            "The issue and the source’s README say the derivation, optimization, "
            "high-precision solution, rational certificate, checking and figure were produced "
            "with Claude Fable 5.2 (Anthropic) under Joost de Winter’s direction."
        ),
        lineage=(
            "The issue says the packing is a pinwheel, a central block of tilted squares with "
            "four arms inside four blocks of axis-aligned squares, grown from the public "
            "109-square packing of Samanyu-dev’s squares_in_squares by one step: cut along one "
            "horizontal and one vertical line, the parts moved about one unit apart, each gap "
            "filled with one layer of squares continuing the local lattice, and every square "
            "re-optimized; credit for the pinwheel at 109 belongs to Samanyu-dev, and his own "
            "contribution is the growth step and the optimization. The 11 November review "
            "measured the step: under one symmetry the seed, cut at about x = 3.58 and y = "
            "7.37 and moved apart, pairs each of its 109 squares with one here within 0.129, "
            "the other 23 being 15 axis-aligned squares at the cuts and 8 tilted ones. Against "
            "T-174’s packing, this case’s house best packing before this adoption, it is a new "
            "arrangement: no symmetry pairs nearest centres one to one, and the optimal "
            "assignment moves 84 squares beyond a tenth, at most 0.986. So Joost de Winter is "
            "the packing’s finder, after Samanyu-dev’s pinwheel at 109, below the record it "
            "improves."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it and its JSON twin again by separating axes in "
            "rationals and by exact clipped areas in GMP rationals over every square, wall and "
            "pair; its 16 controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family that also produced the certificate",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-293": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#958](https://github.com/jlevy/squares/issues/958)",
        producer_route=False,
        ai=(
            "The issue and the source’s README say the derivation, optimization, "
            "high-precision solution, rational certificate, checking and figure were produced "
            "with Claude Fable 5.2 (Anthropic) under Joost de Winter’s direction."
        ),
        lineage=(
            "The issue says the packing is a pinwheel grown from the public 109-square packing "
            "of Samanyu-dev’s squares_in_squares by two cut-and-fill steps, the first giving "
            "his packing of 132 (T-292); credit for the pinwheel at 109 belongs to "
            "Samanyu-dev, and his own contribution is the growth steps and the optimization. "
            "The 11 November review measured the second step: under one symmetry the 132, "
            "cut at about x = 8.33 and y = 8.32 and moved apart, pairs each of its squares "
            "with one here within 0.126, the other 25 being 17 axis-aligned squares at the "
            "cuts and 8 tilted ones. It is the first packing of 157 squares below the 13 × 13 "
            "grid on record: no symmetry pairs it one to one with the grid’s squares, the "
            "optimal assignment moving 100 beyond a tenth, and its 61 tilted squares turn 24.0 "
            "to 27.5 degrees. So Joost de Winter is the packing’s finder, after Samanyu-dev’s "
            "pinwheel at 109."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it and its JSON twin again by separating axes in "
            "rationals and by exact clipped areas in GMP rationals over every square, wall and "
            "pair; its 16 controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family that also produced the certificate",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-220": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#680](https://github.com/jlevy/squares/issues/680)",
        producer_route=False,
        ai=(
            "The source’s credits say its work was produced by Claude (Anthropic) under "
            "human direction, and the commit that publishes the certificate names Claude "
            "Opus 5.5 as co-author."
        ),
        lineage=(
            "The author asks that the start be credited to Francisco Couzo’s n = 182 "
            "packing, this register’s witness of the time, and it is: his basin explorer ran "
            "17 moves at n = 182 from that witness to a packing that was no record, a square "
            "was inserted into it, and a tilt-angle swap, two two-parent crossovers and "
            "refinement led to this certificate. The crossovers’ second parents, other "
            "packings of the same run, were not logged, so that lineage is the author’s "
            "account and is not measured here. The source’s 27 numerical candidate flat "
            "modes concern the 182-square force-bearing subsystem, excluding a free rattler, "
            "and prove no local optimality."
        ),
        third_route=False,
    ),
    "T-196": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#668](https://github.com/jlevy/squares/issues/668)",
        producer_route=False,
        ai=(
            "The issue says the search, numerical optimization, rational certificates, "
            "checkers and figures were made with OpenAI Codex agents under Joost de Winter’s "
            "direction, and that Claude (Anthropic) replayed the checkers and prepared the "
            "repository for publication."
        ),
        lineage=(
            "The issue says the search started from this repository’s catalogue, whose "
            "credits for the former packings apply, and built asymmetric Young-corner fills "
            "around slipped tilted ribbons, then restored the supports and angles; the three "
            "counts are one construction family, and the 229-square packing descends from the "
            "260-square one. None of this lineage is measured here (T-196)."
        ),
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-221": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#689](https://github.com/jlevy/squares/issues/689)",
        producer_route=False,
        ai=(
            "The source’s credits say its work was done with Claude (Anthropic) under human "
            "direction, and the commit that publishes the certificate names Claude Opus 5.5 "
            "as co-author and says Evan Daniel approved it."
        ),
        lineage=(
            "The author’s chained explorer inserted one square into Nate Chaoweeraprasit’s n = "
            "307 packing of #481, the register’s witness for 307, and his basin explorer "
            "descended from there to this packing; the issue asks that the 307 packing be "
            "credited as the ultimate start, and says the packing neither refines nor descends "
            "from Kevin Fang’s #484 or Daniel’s #489. Measured by the 20 October review, "
            "square by square, the best assignment against #489’s packing under a quarter turn "
            "moves 15 squares beyond a tenth, at most 0.708, and keeps 293 within one, and 263 "
            "of the 307 squares of #481’s packing lie within a tenth of this one: another "
            "arrangement of the two-wedge design that #484, #489 and #481’s 307 share, found "
            "from #481’s 307 by the source’s account (T-221)."
        ),
    ),
    "T-222": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#694](https://github.com/jlevy/squares/issues/694)",
        producer_route=False,
        ai=(
            "The source’s credits say its work was done with Claude (Anthropic) under human "
            "direction, and the commit that publishes the certificate names Claude Opus 5.5 "
            "as co-author and says Evan Daniel approved it."
        ),
        lineage=(
            "The author’s chained explorer removed two squares from Daniil Ostashev’s n = 156 "
            "packing, the register’s witness for 156, and crossovers against close relatives "
            "of Francisco Couzo’s #586 packing and a later restart of his basin explorer "
            "reached this packing; the issue asks that #586’s arrangement, itself continued "
            "from Daniel’s #552, and Ostashev’s packing be credited as its starts, and calls "
            "it a different KKT point in #586’s family. Measured by the 20 October review, "
            "square by square, it pairs one to one with #586’s packing under a quarter turn, "
            "three squares beyond a tenth, at most 0.204: Couzo’s arrangement continued, not a "
            "refinement in this record’s sense (T-222), as Daniel’s packing at 271 (T-219) "
            "continues Couzo’s #561 arrangement. Ostashev’s packing lies within a tenth of it "
            "at only 94 of its 156 squares, so his credit as the start rests on the source’s "
            "account of the search, and Couzo’s on the measured arrangement."
        ),
    ),
    "T-223": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#678](https://github.com/jlevy/squares/issues/678)",
        producer_route=True,
        ai=(
            "The issue states nothing about AI assistance; the header of the source’s "
            "checker names Codex, and the author’s issues of 13 and 14 October 2026 disclose "
            "OpenAI Codex and Claude Code assistance."
        ),
        routes=(
            "One maintained route, `sqpack`’s predicates, is the corner verifier the source "
            "reports running, and the packet’s filtered replay reads the certificate once "
            "for both routes, through one parser, half-angle map and pair filter; the "
            "source’s own checker, run unchanged from its retained copy, accepted it too."
        ),
        lineage_at={
            204: (
                "The source’s manifest credits Mykhailo Polkovskyi’s construction as the seed "
                "at 204. Measured by review A of #706 under the box’s symmetries against "
                "T-186’s packing, the house best packing here before this adoption and the "
                "record’s packing of Polkovskyi’s refinement, 87 of the 204 squares lie within "
                "10⁻⁴ of a square of it with the same axes and 44 moved by more than 10⁻², 14 "
                "of them beyond a tenth: not a refinement of that packing in place "
                "([the review programs](../resources/web/couzo-issue678-2026-10-18/review/"
                "README.md), T-223)."
            ),
            260: (
                "The source’s manifest credits Joost de Winter’s #668 packing as the seed at "
                "260, through Evan Daniel’s exact-form certificate of it in "
                "[`evand/square-packing`](https://github.com/evand/square-packing), which the "
                "issue’s comment of 19 October names and the intake retained. Measured here "
                "under the box’s symmetries, 162 of the 260 squares lie within 10⁻⁴ of a "
                "square of that seed and 55 moved by more than 10⁻²: not a refinement of the "
                "seed in place (T-223)."
            ),
        },
        confirmation="re-implemented, sharing the producer’s components",
    ),
    "T-224": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#703](https://github.com/jlevy/squares/issues/703)",
        producer_route=False,
        ai=(
            "The source’s credits say its work was done with Claude (Anthropic) under human "
            "direction, and the commit that publishes the certificate names Claude Opus 5.5 "
            "as co-author and says Evan Daniel approved it."
        ),
        lineage=(
            "The author’s basin explorer started from Nate Chaoweeraprasit’s n = 270 packing "
            "of #500, the register’s packing for 270, which PingYou Ltd’s certificate (T-174) "
            "refines, and stored non-record descendants of it; a near-record sweep over them "
            "reached this packing. The issue asks that #500’s packing be credited as the "
            "ultimate start, and calls this a different local minimum from the register’s. "
            "Measured by the 21 October review, square by square, the best assignment "
            "against T-174’s packing, which is #500’s to $10^{-30}$, is the identity: it "
            "keeps 255 of the 270 squares within a tenth and moves 15 beyond it, at most "
            "0.224, and no tilt angle is shared. So it is another arrangement of the design "
            "that packing holds, not a refinement in this record’s sense, found from #500’s "
            "packing by the source’s account (T-224)."
        ),
        third_route=(
            "; the 21 October review’s own exact route, which no verifier entry names, "
            "decided it again by separating axes on every pair and exact intersection area "
            "on the near pairs, and its sharp controls at $10^{-30}$ found both maintained "
            "routes exact at the far wall and at the closest pair"
        ),
    ),
    "T-225": Prose(
        author="Evan Daniel",
        reported="in his regularized record lists, on no issue",
        producer_route=False,
        ai=(
            "The source’s credits say the repository’s work was produced by Claude "
            "(Anthropic) under human direction, and the commit that publishes the "
            "certificate names Claude Opus 5.5 as co-author and says Evan Daniel approved "
            "it."
        ),
        lineage_at={
            227: (
                "The source names Francisco Couzo’s #672 packing (T-227), the refinement of "
                "Joost de Winter’s #668 packing (T-196) that #672 reports, as the one it "
                "regularizes and calls "
                "the certificate not a new bound: Evan Daniel solved that packing to its "
                "exact side, $1.76 \\times 10^{-11}$ below #672’s certificate, and "
                "regularized it for display at that side. Measured by the import and again "
                "by the 21 October review, nearest centres pair the two one to one under a "
                "half turn; 194 of the 227 squares lie within $10^{-6}$ of T-227’s, 16 move "
                "beyond $10^{-3}$ and 3 beyond a tenth, at most 0.168, and one square turns "
                "by 2.54° (T-225). #672’s packing moves no square beyond a tenth from de "
                "Winter’s (T-227)."
            ),
            204: (
                "The source names Francisco Couzo’s #678 packing (T-223) as the one it "
                "regularizes and calls the certificate not a new bound: Evan Daniel solved "
                "that packing to its exact side, $1.39 \\times 10^{-9}$ below #678’s "
                "certificate, and regularized it for display at that side. Measured by the "
                "import and again by the 21 October review, nearest centres pair the two "
                "one to one under a half turn; 132 of the 204 squares lie within $10^{-6}$ "
                "of T-223’s, 58 move beyond $10^{-3}$ and 4 beyond a tenth, at most 0.442, "
                "and three squares T-223 tilts by up to 0.088° are axis-aligned here (T-225)."
            ),
            229: (
                "The source names Evan Daniel’s own #674 packing (T-199) as the one it "
                "regularizes, polished to its exact side, $1.91 \\times 10^{-11}$ below "
                "#674’s certificate, and calls the certificate not a new bound. Measured "
                "by the import and again by the 21 October review, under no symmetry of "
                "the box do nearest centres pair the two one to one; an optimal assignment "
                "keeps 95 of "
                "the 229 squares within $10^{-6}$ of T-199’s, moves 112 beyond $10^{-3}$ "
                "and 13 beyond a tenth, at most 0.650, and turns six near-axis squares to "
                "the axis (T-225). Francisco Couzo’s #672 packing (T-227), which #674 names "
                "as its start, pairs with T-199 under no symmetry either: an optimal "
                "assignment moves 79 squares beyond a tenth, at most 0.873, with turns up to "
                "38° (T-227)."
            ),
            260: (
                "The source names Francisco Couzo’s #678 packing (T-223) as the one it "
                "regularizes and calls the certificate not a new bound: Evan Daniel solved "
                "that packing to its exact side, $2.51 \\times 10^{-11}$ below #678’s "
                "certificate, and regularized it for display at that side. Measured by the "
                "import and again by the 21 October review, 207 of the 260 squares lie "
                "within $10^{-9}$ of T-223’s and none turns; under no symmetry of the box "
                "do nearest centres pair the two one to one, and an optimal assignment "
                "slides 41 squares beyond $10^{-3}$ and 20 beyond a tenth, at most 0.643 "
                "(T-225)."
            ),
        },
        third_route=(
            ", and the 21 October review’s clean-room checker decided it again on two "
            "routes of its own, in integers alone and in rationals with exact intersection "
            "area on the pairs whose boxes overlap; its sharp controls at $10^{-30}$ found "
            "both maintained routes exact at the far wall, the near wall and the least-gap "
            "pair"
        ),
    ),
    "T-229": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#719](https://github.com/jlevy/squares/issues/719)",
        producer_route=True,
        ai=(
            "The issue says Gemini assisted with solver scripting, precision checks and "
            "formatting."
        ),
        routes=(
            "One maintained route, `sqpack`’s exact verifier, is this repository’s "
            "`sqpack/verify.py`, which the issue names as one of its two checkers, so the "
            "replay shares the producer’s components; as the issue writes its command, that "
            "file reads no certificate, so the issue’s statement is no evidence of a check. "
            "The review’s checker shares no code with either maintained route or the source."
        ),
        lineage_at={
            105: (
                "The issue names the house it improves and no parent packing. Measured by the "
                "import and again by the 22 October review under the box’s symmetries, the "
                "nearest centres pair it one to one under the identity with T-174’s packing, "
                "the house best packing here before this adoption: 63 of the 105 squares lie "
                "within $10^{-6}$ of T-174’s, 42 move beyond $10^{-3}$ and none beyond a "
                "tenth, at most 0.049, and squares turn by up to 2.41°. It is T-174’s packing "
                "re-solved to a smaller side, a refinement that is not padding (T-229)."
            ),
            204: (
                "The author’s comment of 23 October on the issue says his continuous SQP "
                "optimization started from Francisco Couzo’s #678 certificate (T-223), in "
                "Couzo’s own frame, and not from Evan Daniel’s regularized view of it "
                "(T-225). Measured by the import and again by the 22 October review, the "
                "nearest centres pair it one to one with #678’s packing under the identity, "
                "keeping that certificate’s frame and tilt pattern: 60 squares move beyond "
                "$10^{-3}$ of T-223’s and 7 beyond a tenth, at most 0.237. It pairs with "
                "T-225’s packing, the house best packing here before this adoption, only under "
                "a half turn. Every square turns by less than 1° but square 38, which T-223 "
                "and T-225 hold by four neighbours and which this packing releases and turns "
                "by 25.64°, so that nothing lies within $1.25 \\times 10^{-2}$ of it (T-229): "
                "a release the author says his relaxation made."
            ),
        },
        third_route=(
            ", and the 22 October review’s clean-room checker decided it again on two routes "
            "of its own, in integers alone and in rationals with exact clipping area on every "
            "pair, from the source’s certificate and from the packet’s derived fact; its sharp "
            "controls at $10^{-30}$ found both maintained routes exact at the far wall, the "
            "near wall and the least-gap pair"
        ),
    ),
    "T-230": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#728](https://github.com/jlevy/squares/issues/728)",
        producer_route=False,
        ai=(
            "The source’s credits say its work was done with Claude (Anthropic) under human "
            "direction, and the commit that publishes the certificate names Claude Opus 5.5 "
            "as co-author and says Evan Daniel approved the record claim."
        ),
        routes=(
            "No route here is the source’s code, but both read the certificate through an "
            "adapter whose author read the source’s two checkers and which carries two of "
            "their expressions transcribed, its line filter and its corner construction (RF-1 "
            "of the 22 October review), so the replay shares those components with the "
            "producer. The review’s checker shares no code with either maintained route or the "
            "source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The author’s basin explorer started from Daniil Ostashev’s n = 303 packing of "
            "#562, the packing this case’s house best packing certified before this adoption "
            "(T-186), and near-record sweeps, crossovers and a final band flip, which reflects "
            "one of the packing’s two tilted bands along its wall, reached this packing; the "
            "issue calls it a new packing, not a refinement of Ostashev’s. Measured by the 22 "
            "October review, square by square, no symmetry of the box pairs nearest centres "
            "one to one with T-186’s packing, and the best assignment, the identity, moves 64 "
            "squares beyond a tenth, at most 0.910, keeps 180 within $10^{-3}$ and reverses 24 "
            "tilts. So it is another arrangement of Ostashev’s two-band design with one band’s "
            "tilt reversed, not a refinement in this record’s sense, found from Ostashev’s "
            "packing by the source’s account (T-230). The source leaves local optimality "
            "unresolved: it finds the packing not first-order jammed and predicts a further "
            "descent of about $5 \\times 10^{-7}$."
        ),
        third_route=(
            ", and the 22 October review’s clean-room checker decided it again on two routes "
            "of its own, in integers alone and in rationals with the exact clipped area of "
            "every pair; its sharp controls at $10^{-30}$ found both maintained routes exact "
            "at a wall and at the least-gap pair"
        ),
    ),
    "T-231": Prose(
        author="Mykhailo Polkovskyi",
        reported=(
            "on [jlevy/squares#719](https://github.com/jlevy/squares/issues/719), the "
            "release’s second 204 file, which he claimed after T-229 was registered"
        ),
        producer_route=True,
        ai=(
            "The issue says Gemini assisted with solver scripting, precision checks and "
            "formatting."
        ),
        routes=(
            "One maintained route, `sqpack`’s exact verifier, is this repository’s "
            "`sqpack/verify.py`, which the author says he imported as a module in his batch "
            "harness, so the replay shares the producer’s components. The review’s checker "
            "shares no code with either maintained route or the source."
        ),
        lineage=(
            "The release published it in the same commit as T-229’s certificate, and the "
            "author’s comment of 23 October says his continuous SQP optimization at 204 "
            "started from Francisco Couzo’s #678 certificate (T-223), in Couzo’s own frame. "
            "Measured by the 23 October review, it is T-229’s packing at its solved side: "
            "nearest centres pair the two one to one under the identity, no square moving "
            "beyond $2.02 \\times 10^{-11}$, and T-229’s certificate is this one dilated by "
            "$1 + 10^{-12}$. Its side and the rows that Evan Daniel’s exact solver "
            "determines equal that solver’s output for T-229’s arrangement, row for row, a "
            "method the source does not name (T-231). The packing is not rigid: its 21 free "
            "squares keep clearances of $5.774 \\times 10^{-9}$ to $1.25 \\times 10^{-2}$."
        ),
        third_route=(
            ", and the 23 October review’s clean-room checker decided it again on two routes "
            "of its own, in integers alone and in rationals with exact clipping area and "
            "Euclidean distance on every pair; its sharp controls at $10^{-30}$ found both "
            "maintained routes exact at every wall and at three kinds of least-gap pair"
        ),
    ),
    "T-239": Prose(
        author="Amund Kristiansen",
        reported="on [jlevy/squares#755](https://github.com/jlevy/squares/issues/755)",
        producer_route=False,
        ai=(
            "Issue 755 says the search, the certificate and the report were done by Claude "
            "(Anthropic), working in Claude Code at Amund Kristiansen’s direction, with Evan "
            "Daniel’s engine and checkers."
        ),
        routes=(
            "No route here is the source’s code. Both read the certificate, kept here as a "
            "derived exact fact since the source states no licence, through an adapter whose "
            "author read Evan Daniel’s two checkers and which carries two of their "
            "expressions, its line filter and its corner construction (RF-7 of the 23 October "
            "review), so the replay is re-implemented sharing those components; the review’s "
            "checker shares no code with either maintained route or the source."
        ),
        lineage=(
            "The issue says the search started from Evan Daniel’s n = 303 packing of #728, "
            "this case’s house best packing before this adoption (T-230), itself found from "
            "Daniil Ostashev’s packing, and relaxed perturbed variants of it in float32 "
            "batches, polished in binary64 with Daniel’s quench; it calls the result a new "
            "packing, not a refinement. Measured by the 23 October review, square by square, "
            "it pairs one to one with T-230’s packing under the identity and row for row: 12 "
            "squares lie beyond a tenth, at most 0.547, five are newly tilted and 47 of about "
            "860 contacts change. So it is another arrangement of T-230’s packing, found from "
            "it, not a refinement in this record’s sense (T-239). The certificate is a "
            "dilation by $1 + 10^{-12}$ of a binary64 packing; the issue claims the upper "
            "bound only, and the packing is not rigid: five squares touch nothing."
        ),
        third_route=(
            ", and the 23 October review’s clean-room checker decided it again on two routes "
            "of its own, in integers alone and in rationals with exact edge and vertex tests; "
            "its controls at $10^{-30}$ found both maintained routes exact at three walls and "
            "five pairs"
        ),
        diversity="by a Claude agent, a system family the producer also used",
        retained="its derived exact fact",
    ),
    "T-240": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#763](https://github.com/jlevy/squares/issues/763)",
        producer_route=True,
        ai=(
            "The source’s commit that publishes the certificate and its two parents end with "
            "a co-author trailer naming Claude (Anthropic), the earlier parent’s message "
            "describes Codex’s reviewed intake, and the header of the source’s second checker "
            "says Francisco Couzo modified Evan Daniel’s verifier with Codex."
        ),
        routes=(
            "The source’s manifest names this repository’s `sqpack/verify.py`, through which "
            "one maintained route decides, as its first checker, and both routes read the "
            "certificate through an adapter transcribed from Evan Daniel’s checkers, from "
            "which the source’s second checker derives (RF-4 of the 24 October review), so "
            "the replay shares the producer’s components. The review’s checker shares no code "
            "with either maintained route or the source, and the independent "
            "re-implementation rests on it."
        ),
        lineage_at={
            268: (
                "The source’s manifest says Francisco Couzo’s live search refined Kirill "
                "Tymchishin’s packing from his Kaggle notebook “CPU/GPU/MPS EDA+Seam LP” v4, "
                "which the packet retains as the parent. Measured by the 24 October review, "
                "square by square, nearest centres pair it one to one with that parent under "
                "a reflection of the box, no square moving beyond a tenth (at most 0.059) or "
                "turning beyond a degree: a refinement of the notebook packing. Against "
                "T-174’s packing, the house best packing here before this adoption, no "
                "symmetry pairs nearest centres one to one and 118 squares lie beyond a tenth, "
                "so it is "
                "another arrangement than T-174’s (T-240). Vladislav Lavrentev’s public Kaggle "
                "packing, which Evan Daniel later certified $4.48 \\times 10^{-12}$ below this "
                "side, is the same arrangement in another placement, the mirror image of this "
                "one; whether the credit should name Lavrentev is asked of the author."
            ),
            303: (
                "The source’s manifest says Francisco Couzo’s browser search refined his own "
                "Kaggle push packing, itself credited as a refinement of Vladislav Lavrentev’s "
                "packing from his Kaggle notebook “CUDA Packing Search” v11, and the packet "
                "retains the push packing as the parent. Measured by the 24 October review, "
                "square by square, it pairs one to one with that parent under the identity, "
                "three squares moving beyond a tenth, at most 0.309, one of them turned from "
                "27° to upright: a refinement of the push packing. Against T-239’s packing, "
                "the house best packing here before this adoption, no symmetry pairs nearest "
                "centres one to one and 133 squares lie beyond a tenth, so it is another "
                "arrangement than T-239’s and T-230’s (T-240). The push packing also pairs one "
                "to one with Chris Deotte’s public Kaggle packing, two squares beyond a tenth; "
                "which public packing it started from is asked of the author."
            ),
        },
        third_route=(
            ", and the 24 October review’s clean-room checker decided it again on two routes "
            "of its own, in rationals by separating axes over every pair and by the exact "
            "clipped area of every pair within reach; its controls at $10^{-30}$ refused the "
            "closest pair moved past exact contact, the square nearest a wall enlarged past "
            "its clearance and the box shrunk below the packing’s extent"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-242": Prose(
        author="Evan Daniel",
        reported=(
            "in [his repository](https://github.com/evand/square-packing) on 24 October 2026, "
            "with no issue"
        ),
        producer_route=False,
        ai=(
            "The source’s commit names Claude as co-author, and its credits say the "
            "repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names (RF-4 of the 24 October review of issue 763, which holds here), "
            "so the replay shares the producer’s components. The review’s checker shares no "
            "code with either maintained route or the source, and the independent "
            "re-implementation rests on it."
        ),
        lineage_at={
            268: (
                "The source credits Vladislav Lavrentev’s public Kaggle packing and descends "
                "it exactly; its report gives the descent’s input side as that of Lavrentev’s "
                "placement, which the certificate is to $1.41 \\times 10^{-4}$. Measured by "
                "the 24 October review, square by square, it is one arrangement with T-240’s "
                "packing and another placement: nearest centres pair the two one to one under "
                "a reflection of the box, none beyond a tenth and 135 beyond $10^{-3}$, so the "
                "house’s credit follows the placement adopted."
            ),
            304: (
                "The source calls the packing it descends “the public Kaggle packing at "
                "17.9268989004 (finder unknown; earliest public copy: kozykappa’s notebook)”, "
                "and Francisco Couzo’s earlier certificate of it (T-241) credits it to Kirill "
                "Tymchishin’s Kaggle notebook “CPU Alternating Reclosure” v3; no source states "
                "where that notebook started. Measured by the 24 October review, square by "
                "square, it pairs one to one with T-241’s packing under the identity, no "
                "square moving beyond $4.60 \\times 10^{-4}$: Daniel’s exact descent of that "
                "packing. Against T-186’s packing, the house best packing here before this "
                "adoption, no symmetry pairs nearest centres one to one and 54 squares lie "
                "beyond a tenth, so it is another arrangement than T-186’s."
            ),
        },
        third_route=(
            ", and the 24 October review’s clean-room checker decided it again in rationals, "
            "by separating axes over every pair and by the exact clipped area of every pair "
            "within reach; its controls at $10^{-30}$ refused the least-gap pair moved past "
            "exact contact, every square moved past its near wall and the side lowered past "
            "the far wall"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-243": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#806](https://github.com/jlevy/squares/issues/806)",
        producer_route=False,
        ai=(
            "The source’s commit names Claude as co-author, and its credits say the "
            "repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says the packing came from one L-cut job of a search across counts: a "
            "strip of 29 squares, a row and a column along two walls, removed from the "
            "register’s s(211) packing and the rest relaxed, then a local search. Measured by "
            "the 25 October review, square by square, the 29 squares the 182 do not use are "
            "the right column and top row of Francisco Couzo’s 211 packing (T-188), an "
            "arrangement of Daniil Ostashev’s design (T-175), which the certificate follows "
            "where the two differ; of the other 182, 17 move beyond a tenth, at most 0.464. "
            "Against T-174’s packing, this case’s house best packing before this adoption, "
            "no symmetry pairs nearest centres one to one and 44 squares lie beyond a tenth, "
            "so it is another arrangement than T-174’s. The issue claims the upper bound, and "
            "reports a local minimum of the side from numerical checks that are not interval "
            "proofs."
        ),
        third_route=(
            ", and the 25 October review’s clean-room checker decided it again in rationals, "
            "by separating axes and by the exact clipped area of every pair; its controls at "
            "$10^{-30}$ refused the side lowered past the far walls, the packing moved past "
            "the near walls, the closest pair moved past contact and a square enlarged past a "
            "wall and past its neighbour"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-256": Prose(
        author="Francisco Couzo",
        reported="on [jlevy/squares#844](https://github.com/jlevy/squares/issues/844)",
        producer_route=True,
        ai=(
            "The source’s commit ends with a co-author trailer naming Claude (Anthropic), the "
            "issue says Claude did the certification at the author’s direction, and the header "
            "of the source’s checker says Francisco Couzo modified Evan Daniel’s verifier with "
            "Codex."
        ),
        routes=(
            "The source’s manifest names this repository’s `sqpack/verify.py`, through which "
            "one maintained route decides, as its first checker, and both routes read the "
            "certificate through an adapter transcribed from Evan Daniel’s checkers, so the "
            "replay shares the producer’s components (F-4 of the 31 October review). The "
            "review’s checker shares no code with either maintained route or the source, and "
            "the independent re-implementation rests on it."
        ),
        lineage_at={
            232: (
                "The issue says the search started from Alex Chilton’s packing in his Kaggle "
                "notebook “Fault-line DP + Basin Hopping - LB 22.2990” and refined it by GPU "
                "basin hopping with the energy kernel of Vladislav Lavrentev’s “CUDA Packing "
                "Search” and native basin hopping, polished by Evan Daniel’s fq. The "
                "notebook’s packing is not published in the source, so the 31 October "
                "review could not measure the lineage, and the record keeps the source’s "
                "word, a refinement "
                "(F-5). Against T-186’s packing, the house best packing here before this "
                "adoption, no symmetry pairs nearest centres one to one and 91 squares lie "
                "beyond a tenth, so it is another arrangement than T-186’s."
            ),
            307: (
                "The source’s credit record says the search refined ntumlnoob’s packing from "
                "the Kaggle notebook “First 22.268681355 Public Code With Explanation” to the "
                "author’s certificate of 28 October (T-255) and then by nine SLP steps. "
                "Measured by the 31 October review, square by square, nearest centres pair "
                "it one to one with that packing under a reflection of the box, no square "
                "moving "
                "beyond a tenth (at most 0.0167): a refinement of it, 4.56e-12 lower. Against "
                "T-174’s packing, the house best packing here before this adoption, no "
                "symmetry pairs nearest centres one to one and 91 squares lie beyond a tenth, "
                "so it is another arrangement than T-174’s."
            ),
        },
        third_route=(
            ", and the 31 October review’s clean-room checker decided it again on two routes "
            "of its own, in rationals by separating axes over every pair and by the exact "
            "clipped area of every pair within reach; its controls at $10^{-30}$ refused the "
            "closest pair moved past exact contact and the box shrunk below the packing’s "
            "extent"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-257": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#845](https://github.com/jlevy/squares/issues/845)",
        producer_route=False,
        ai=(
            "The source’s commit names Claude as co-author, and its credits say the "
            "repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage_at={
            172: (
                "The issue says an explorer search from the s(199) record, Nate "
                "Chaoweeraprasit’s packing as Siddharth Gupta improved it, and the removal of "
                "one L-shaped strip gave this packing. Measured by the 31 October review, it "
                "fits the 199 house’s packing less a 27-square L, a column and a row along two "
                "walls, with 14 squares beyond a tenth, as T-174’s own 172 fits the same cut "
                "with 20: both are in the 199 record’s L-cut family. Against T-174’s packing, "
                "the house best packing here before this adoption, no symmetry pairs nearest "
                "centres one to one and 42 squares lie beyond a tenth, so it is another "
                "arrangement than T-174’s. The certificate is the source’s 80-digit KKT point "
                "dilated by $1 + 10^{-20}$; the source’s local minimality is its numerical "
                "report."
            ),
            204: (
                "The issue says the search was seeded with Daniil Ostashev’s n = 176 packing "
                "(#575), nine generations back. Measured by the 31 October review, the 176 "
                "house’s packing fits this one less a 28-square L loosely, 40 squares beyond a "
                "tenth: consistent with the seed and no more. Against T-231’s packing, the "
                "house best packing here before this adoption, no symmetry pairs nearest "
                "centres one to one and 66 squares lie beyond a tenth, so it is another "
                "arrangement than T-231’s."
            ),
            260: (
                "The issue says the search started from Kirill Tymchishin’s packing in his "
                "public Kaggle notebook “Square Packing Lab | CPU/CUDA/MPS”, whose tilted "
                "island a fault-line composition and refill improved before a composition run "
                "put it "
                "in a 260 frame. That packing is not retained, so the lineage is the author’s "
                "word. Against T-225’s packing, the house best packing here before this "
                "adoption, no symmetry pairs nearest centres one to one and 155 squares lie "
                "beyond a tenth, so it is another arrangement than T-225’s, and it is 3.05e-3 "
                "below Francisco Couzo’s issue 844 certificate (T-256), another arrangement "
                "again."
            ),
            293: (
                "The issue says it is the source’s n = 260 packing plus one L-shaped strip. "
                "Measured by the 31 October review, 260 of its squares are the 260 "
                "certificate’s, up to a mirror, at zero distance in binary64, and the other 33 "
                "are axis-aligned along two walls, a column and a row of 17 sharing a corner "
                "square. Against the Kingbird catalogue’s packing, the case’s construction "
                "before this adoption, no symmetry pairs nearest centres one to one and 185 "
                "squares lie beyond a tenth."
            ),
        },
        third_route=(
            ", and the 31 October review’s clean-room checker decided it again in rationals, "
            "by separating axes over every pair and by the exact clipped area of every pair "
            "within reach; its controls at $10^{-30}$ refused the box below the packing’s "
            "extent, the packing moved past the near walls and the closest pair moved past "
            "contact"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-258": Prose(
        author="Evan Daniel",
        reported=(
            "in an update to [jlevy/squares#824]"
            "(https://github.com/jlevy/squares/issues/824#issuecomment-6488202753)"
        ),
        producer_route=False,
        ai=(
            "The source’s commit names Claude as co-author, and its credits say the "
            "repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The update says the packing came from Evan Daniel’s n = 299 packing of 26 "
            "October (T-248), built by his implementation of Chris Deotte’s multi-gadget "
            "fault-line DP from Deotte’s public Kaggle s(334) packing, by four generations of "
            "refill and an exact descent. Measured by the 31 October review, no symmetry "
            "pairs it one to one with T-248’s packing and 78 squares lie beyond a tenth, so "
            "it is a new packing that continues T-248’s; against the Kingbird catalogue’s "
            "packing, the case’s construction before this adoption, 134 squares lie beyond a "
            "tenth. The certificate is the source’s 80-digit KKT point dilated by "
            "$1 + 10^{-20}$; the update’s local minimality, strict only modulo 119 flat "
            "motions with 33 rattlers, is its numerical report."
        ),
        third_route=(
            ", and the 31 October review’s clean-room checker decided it again in rationals, "
            "by separating axes over every pair and by the exact clipped area of every pair "
            "within reach; its controls at $10^{-30}$ refused the box below the packing’s "
            "extent, the packing moved past the near walls and the closest pair moved past "
            "contact"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-259": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#846](https://github.com/jlevy/squares/issues/846)",
        producer_route=False,
        ai=(
            "The issue credits the Antigravity Autonomous Research Lab with the author and "
            "does not say what kind of assistance it names."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, so the replay shares "
            "the producer’s components. The review’s checker shares no code with either "
            "maintained route or the source, and the independent re-implementation rests on "
            "it."
        ),
        lineage=(
            "The certificate’s header says it dilates the source’s re-solve of Francisco "
            "Couzo’s issue 843 packing (T-254) by $2 \\times 10^{-14}$. Measured by the 31 "
            "October review, it has Couzo’s contact structure within $10^{-9}$, 304 "
            "near-contact pairs and 38 wall contacts each, and pairs one to one with his "
            "packing under the identity, no square moving beyond $1.13 \\times 10^{-6}$: the "
            "same arrangement re-solved at tighter padding, $2.08 \\times 10^{-12}$ lower. "
            "Couzo’s packing was found from PR #574’s, Nate Chaoweeraprasit’s packing as "
            "Siddharth Gupta and PingYou Ltd improved it, with 11 squares beyond a tenth of it "
            "and none paired one to one, so it is another arrangement than T-174’s."
        ),
        third_route=(
            ", and the 31 October review’s clean-room checker decided it again on two routes "
            "of its own, in rationals by separating axes and by exact clipped areas; its "
            "controls at $10^{-60}$ refused the side lowered past the far wall, a square moved "
            "past its wall and the tightest pair moved past contact"
        ),
    ),
    "T-263": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#893](https://github.com/jlevy/squares/issues/893)",
        producer_route=True,
        ai=(
            "Issue 893 says the search was AI-assisted, by GPT-based agents plus local "
            "optimisation, and that Doğa Özden’s AI agent, which uses the account "
            "kenaznia-doga, prepared and posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, so on that route the replay is "
            "reproduced with the producer’s code; the independent rational corner checker "
            "shares no verification code with it and is independently re-implemented, and the "
            "review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from Evan Daniel’s certificate of his update "
            "to issue 824 (T-258), this case’s house best packing before this adoption, as "
            "malyshevdanil’s Living Atlas on Kaggle carries it. Measured by the 4 November "
            "review, it pairs one to one with T-258’s packing under the identity and under no "
            "other symmetry: 12 squares lie beyond a tenth, at most 0.502, six of them in the "
            "bottom row sliding right and three in the column at $x = 1.5$ rising by about "
            "0.32; one square is re-tilted by 14.9 degrees, and 85 squares are tilted against "
            "T-258’s 87. So it is a further arrangement of T-258’s packing, and the packing’s "
            "finder stays Evan Daniel. The certificate is a 14-decimal packing dilated about "
            "$(1/2, 1/2)$ by $1 + 9.00000001 \\times 10^{-14}$, which clears 79 overlaps of up "
            "to $9.0 \\times 10^{-14}$; the issue claims the upper bound only."
        ),
        third_route=(
            ", and the 4 November review’s clean-room checker decided it again on two routes "
            "of its own, by separating axes in rationals and by exact clipped areas in GMP "
            "rationals over every pair; its sixteen controls and mutants, at exact contact "
            "and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code the producer’s check ran",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-264": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#894](https://github.com/jlevy/squares/issues/894)",
        producer_route=True,
        ai=(
            "Issue 894 says the search was AI-assisted, and that Doğa Özden’s AI agent, which "
            "uses the account kenaznia-doga, prepared and posted the issue and the repository "
            "at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, so on that route the replay is "
            "reproduced with the producer’s code; the independent rational corner checker "
            "shares no verification code with it and is independently re-implemented, and the "
            "review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 204, Evan Daniel’s "
            "certificate of issue 845 (T-257), this case’s house best packing before this "
            "adoption, whose lineage Daniel states starts at Daniil Ostashev’s n = 176 "
            "packing. Measured by the 4 November review, it pairs one to one with T-257’s "
            "packing under "
            "the identity and under no other symmetry, every square keeping its T-257 id: 6 "
            "squares lie beyond a tenth, at most 0.190, 14 turn by more than 1 degree, the "
            "largest by 25.58 degrees, and 76 squares are tilted against T-257’s 79. So it is "
            "a further arrangement of T-257’s packing, and the packing’s finder stays Evan "
            "Daniel; the issue claims the upper bound only."
        ),
        third_route=(
            ", and the 4 November review’s clean-room checker decided it again on two routes "
            "of its own, by separating axes in rationals and by exact clipped areas in GMP "
            "rationals over every pair; its sixteen controls and mutants, at exact contact "
            "and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code the producer’s check ran",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-265": Prose(
        author="Kaelan Yim",
        reported="on [jlevy/squares#895](https://github.com/jlevy/squares/issues/895)",
        producer_route=True,
        ai=(
            "Issue 895 says Kaelan Yim used AI to study and set up a search environment like "
            "Evan Daniel’s and Kirill Tymchishin’s, and does not name the system."
        ),
        routes=(
            "The second route, the independent rational corner checker, is the "
            "`devtools.check_rational_witness_independent` the source ran on its own "
            "conversion, so on that route the replay is reproduced with the producer’s code; "
            "`sqpack`’s verifier shares with it only this repository’s reader and is "
            "independently re-implemented, and the review’s checker shares no code with "
            "either route or the source."
        ),
        lineage=(
            "The issue says the search started from a public packing attributed to Evan Daniel "
            "and Kirill Tymchishin, T-257’s, this case’s house best packing before this "
            "adoption, which Daniel found from a search started from Tymchishin’s Kaggle "
            "notebook packing. Measured by the 5 November review, it is T-257’s packing row "
            "for row and pairs one to one with it under the identity and under no other "
            "symmetry: 26 squares lie beyond a tenth, at most 0.382, 19 of them free play "
            "along the bottom and top rows and one short row that the bound does not need, and "
            "the other seven move with the tilted island’s rearrangement; 14 squares turn by "
            "more than $10^{-6}$ radians, by at most 1.50 degrees, and 105 squares are tilted "
            "against T-257’s 104. So it is a further arrangement of T-257’s packing, about "
            "nine times T-257’s own slack below it, and the packing’s finder stays Evan "
            "Daniel; the issue claims the upper bound only."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two routes "
            "of its own, by separating axes and by exact clipped areas in rationals over every "
            "pair; its seventeen controls, at exact contact and $10^{-30}$ past it, were each "
            "decided as stated beforehand"
        ),
        diversity=(
            "by a Claude agent, a system family that also wrote the check the producer ran"
        ),
    ),
    "T-267": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#914](https://github.com/jlevy/squares/issues/914)",
        producer_route=False,
        ai=(
            "Issue 914 says the composer, the search, the checks and the request were done "
            "with Claude; the source’s commit names Claude as co-author, and its credits say "
            "the repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says Evan Daniel’s fault-line composer, his independent "
            "implementation of Chris Deotte’s multi-gadget fault DP from Deotte’s Kaggle "
            "notebooks, built it from gadgets of the register’s n = 175 packing, Daniil "
            "Ostashev’s as PingYou Ltd and Mykhailo Polkovskyi refined it, the house best "
            "packing here before this adoption, which it asks to be credited as the start, "
            "and from an earlier composer build of his. Measured by the 5 November review, "
            "no symmetry pairs it one to one with that packing: under the best, a half "
            "turn, 60 squares lie beyond a tenth, 24 tilts beyond a degree are reversed and "
            "no tilted square shares an angle with the house’s, a build from cropped "
            "gadgets rather than a deformation of that packing. The certificate is the "
            "source’s 80-digit KKT point dilated by $1 + 10^{-20}$; the source’s "
            "local-optimality statement is its numerical report."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two methods "
            "of its own, by separating axes in rationals over every pair and by the exact "
            "clipped area of every pair in GMP rationals; its fourteen controls, at exact "
            "contact and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-268": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#914](https://github.com/jlevy/squares/issues/914)",
        producer_route=False,
        ai=(
            "Issue 914 says the composer, the search, the checks and the request were done "
            "with Claude; the source’s commit names Claude as co-author, and its credits say "
            "the repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says Evan Daniel’s fault-line composer, his independent "
            "implementation of Chris Deotte’s multi-gadget fault DP from Deotte’s Kaggle "
            "notebooks, built it from gadgets of his own n = 233 packing of 4 November and "
            "an earlier n = 370 packing, which are not public. Measured by the 5 November "
            "review, no symmetry pairs it one to one with Doğa Özden’s further arrangement "
            "of Daniel’s issue 845 packing, the house best packing here before this "
            "adoption: under the best, the anti-transpose, 66 squares lie beyond a tenth, "
            "and 63 squares are tilted against its 76, so it is another arrangement. The "
            "certificate is the source’s 80-digit KKT point dilated by $1 + 10^{-20}$; the "
            "source’s local minimality, strict modulo 57 flat motions, is its numerical "
            "report."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two methods "
            "of its own, by separating axes in rationals over every pair and by the exact "
            "clipped area of every pair in GMP rationals; its fourteen controls, at exact "
            "contact and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-269": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#914](https://github.com/jlevy/squares/issues/914)",
        producer_route=False,
        ai=(
            "Issue 914 says the composer, the search, the checks and the request were done "
            "with Claude; the source’s commit names Claude as co-author, and its credits say "
            "the repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says Evan Daniel’s fault-line composer, his independent "
            "implementation of Chris Deotte’s multi-gadget fault DP from Deotte’s Kaggle "
            "notebooks, built it around the tilted island of his issue 845 packing at 260, "
            "recomposed in a 260 frame, with that packing’s credit, Kirill Tymchishin’s "
            "Kaggle notebook packing as the start. Measured by the 5 November review, no "
            "symmetry pairs it one to one with Kaelan Yim’s further arrangement of that "
            "packing, the house best packing here before this adoption, nor with the issue "
            "845 packing (T-257): 42 and 33 squares lie beyond a tenth under the identity. "
            "Its 97 squares tilted beyond ten degrees are T-257’s island within 0.042 only "
            "after a half turn about the box centre and a shift of one unit upward, the "
            "frame around it rebuilt, so it is a new arrangement built on that island and "
            "not a further arrangement of T-257’s packing. The certificate dilates its "
            "binary64 input by $1 + 10^{-12}$, the source’s exact solver not having "
            "converged; its local optimality is not established."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two methods "
            "of its own, by separating axes in rationals over every pair and by the exact "
            "clipped area of every pair in GMP rationals; its fourteen controls, at exact "
            "contact and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-270": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#914](https://github.com/jlevy/squares/issues/914)",
        producer_route=False,
        ai=(
            "Issue 914 says the composer, the search, the checks and the request were done "
            "with Claude; the source’s commit names Claude as co-author, and its credits say "
            "the repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says Evan Daniel’s fault-line composer, his independent "
            "implementation of Chris Deotte’s multi-gadget fault DP from Deotte’s Kaggle "
            "notebooks, built it, first on 1 November, with gadget donors not recorded and "
            "no public start known. Measured by the 5 November review, no symmetry pairs it "
            "one to one with Evan Daniel’s exact descent of Vladislav Lavrentev’s Kaggle "
            "packing, the house best packing here before this adoption: under the best, a "
            "half turn, 80 squares lie beyond a tenth and 29 tilts beyond a degree are "
            "reversed, so it is another arrangement. The certificate is the source’s "
            "80-digit KKT point dilated by $1 + 10^{-20}$; the source calls its local "
            "minimality inconclusive."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two methods "
            "of its own, by separating axes in rationals over every pair and by the exact "
            "clipped area of every pair in GMP rationals; its fourteen controls, at exact "
            "contact and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-271": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#914](https://github.com/jlevy/squares/issues/914)",
        producer_route=False,
        ai=(
            "Issue 914 says the composer, the search, the checks and the request were done "
            "with Claude; the source’s commit names Claude as co-author, and its credits say "
            "the repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says Evan Daniel’s fault-line composer, his independent "
            "implementation of Chris Deotte’s multi-gadget fault DP from Deotte’s Kaggle "
            "notebooks, built it, first on 2 November, with gadget donors not recorded and "
            "no public start known. Measured by the 5 November review, no symmetry pairs it "
            "one to one with the author’s own issue 845 packing, the house best packing "
            "here before this adoption: under the best, the anti-transpose, 193 squares lie "
            "beyond a tenth, and 54 squares are tilted against its 104, so it is another "
            "arrangement. The certificate is the source’s 80-digit KKT point dilated by $1 "
            "+ 10^{-20}$; the source’s local minimality, strict modulo 17 flat motions, is "
            "its numerical report."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two methods "
            "of its own, by separating axes in rationals over every pair and by the exact "
            "clipped area of every pair in GMP rationals; its fourteen controls, at exact "
            "contact and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-272": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#914](https://github.com/jlevy/squares/issues/914)",
        producer_route=False,
        ai=(
            "Issue 914 says the composer, the search, the checks and the request were done "
            "with Claude; the source’s commit names Claude as co-author, and its credits say "
            "the repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says Evan Daniel’s fault-line composer, his independent "
            "implementation of Chris Deotte’s multi-gadget fault DP from Deotte’s Kaggle "
            "notebooks, built it, first on 2 November, with gadget donors not recorded and "
            "no public start known. Measured by the 5 November review, no symmetry pairs it "
            "one to one with Francisco Couzo’s packing of issue 763, the house best packing "
            "here before this adoption: under the best, the anti-transpose, 124 squares lie "
            "beyond a tenth and 42 tilts beyond a degree are reversed, so it is another "
            "arrangement. The certificate is the source’s 80-digit KKT point dilated by $1 "
            "+ 10^{-20}$; the source says a first-order descent it did not realise shows "
            "the point is not established as a local minimum."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two methods "
            "of its own, by separating axes in rationals over every pair and by the exact "
            "clipped area of every pair in GMP rationals; its fourteen controls, at exact "
            "contact and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-273": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#914](https://github.com/jlevy/squares/issues/914)",
        producer_route=False,
        ai=(
            "Issue 914 says the composer, the search, the checks and the request were done "
            "with Claude; the source’s commit names Claude as co-author, and its credits say "
            "the repository’s work was produced by Claude (Anthropic) under human direction."
        ),
        routes=(
            "Both routes read the certificate through an adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s own checkers, the ones the "
            "certificate names, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says Evan Daniel’s fault-line composer, his independent "
            "implementation of Chris Deotte’s multi-gadget fault DP from Deotte’s Kaggle "
            "notebooks, built it, first on 30 October, with gadget donors not recorded and "
            "no public start known. Measured by the 5 November review, no symmetry pairs it "
            "one to one with Evan Daniel’s exact descent of Kirill Tymchishin’s Kaggle "
            "packing, the house best packing here before this adoption: under the best, the "
            "identity, 66 squares lie beyond a tenth and 43 tilts beyond a degree are "
            "reversed, so it is another arrangement. The certificate is the source’s "
            "80-digit KKT point dilated by $1 + 10^{-20}$; the source’s local minimality, "
            "strict modulo 103 flat motions, is its numerical report."
        ),
        third_route=(
            ", and the 5 November review’s clean-room checker decided it again on two methods "
            "of its own, by separating axes in rationals over every pair and by the exact "
            "clipped area of every pair in GMP rationals; its fourteen controls, at exact "
            "contact and $10^{-30}$ past it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family the producer also used",
    ),
    "T-275": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#927](https://github.com/jlevy/squares/issues/927)",
        producer_route=True,
        ai=(
            "Issue 927 says the search was AI-assisted throughout, written and run by AI "
            "agents, and that Doğa Özden’s AI agent, which uses the account kenaznia-doga, "
            "prepared and posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the exact coordinates and ran its exact `verify_packing` on them, so on that "
            "route the replay is reproduced with the producer’s code; the independent "
            "rational corner checker shares no verification code with it, and the review’s "
            "checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 232, Francisco Couzo’s "
            "refinement of Alex Chilton’s Kaggle notebook packing (T-256), this case’s "
            "house best packing before this adoption, taken from this repository’s "
            "regularized known-best atlas, and was found by basin hopping over local minima "
            "of Evan Daniel’s ALM+SLP quench; this repository’s `packing-witness promote` "
            "made its exact coordinates. Measured by the 9 November review against T-256’s "
            "witness, it is a further arrangement of T-256’s packing: 6 squares lie beyond "
            "a tenth, at most 0.500, 12 turn by more than 1 degree, the largest by 28.76 "
            "degrees, and 80 squares are tilted beyond 1 degree against T-256’s 81. So the "
            "packing’s finder stays Alex Chilton, with Francisco Couzo and Doğa Özden its "
            "improvers; the issue claims the upper bound only. Exactly three squares touch "
            "a wall, the left, the bottom and the far wall that sets the side, where the "
            "source says the wall squares touch."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its "
            "controls, every near pair and every square at exact contact and $10^{-30}$ past "
            "it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-276": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#928](https://github.com/jlevy/squares/issues/928)",
        producer_route=True,
        ai=(
            "Issue 928 says the search was AI-assisted throughout, written and run by AI "
            "agents, and that Doğa Özden’s AI agent, which uses the account kenaznia-doga, "
            "prepared and posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the exact coordinates and ran its exact `verify_packing` on them, so on that "
            "route the replay is reproduced with the producer’s code; the independent "
            "rational corner checker shares no verification code with it, and the review’s "
            "checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 268, Evan Daniel’s "
            "packing of issue 914 (T-270), built by his fault-line composer after Chris "
            "Deotte’s multi-gadget fault DP, this case’s house best packing before this "
            "adoption, taken from this repository’s regularized known-best atlas, and was "
            "found by basin hopping over local minima of Evan Daniel’s ALM+SLP quench; this "
            "repository’s `packing-witness promote` made its exact coordinates. Measured by "
            "the 9 November review against T-270’s witness, it is a further arrangement of "
            "T-270’s packing: 4 squares lie beyond a tenth, at most 0.274, 3 turn by more "
            "than 1 degree, the largest by 2.14 degrees, and 99 squares are tilted beyond 1 "
            "degree against T-270’s 98. So the packing’s finder stays Evan Daniel, with "
            "Doğa Özden its improver; the issue claims the upper bound only. Exactly three "
            "squares touch a wall, the left, the bottom and the far wall that sets the "
            "side, where the source says the wall squares touch."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its "
            "controls, every near pair and every square at exact contact and $10^{-30}$ past "
            "it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-277": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#929](https://github.com/jlevy/squares/issues/929)",
        producer_route=True,
        ai=(
            "Issue 929 says the search was AI-assisted throughout, written and run by AI "
            "agents, and that Doğa Özden’s AI agent, which uses the account kenaznia-doga, "
            "prepared and posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the exact coordinates and ran its exact `verify_packing` on them, so on that "
            "route the replay is reproduced with the producer’s code; the independent "
            "rational corner checker shares no verification code with it, and the review’s "
            "checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 299, his own further "
            "arrangement of Evan Daniel’s packing (T-263), this case’s house best packing "
            "before this adoption, taken from this repository’s regularized known-best "
            "atlas, and was found by basin hopping over local minima of Evan Daniel’s "
            "ALM+SLP quench; this repository’s `packing-witness promote` made its exact "
            "coordinates. Measured by the 9 November review against T-263’s witness, it is "
            "a further arrangement of T-263’s packing: no symmetry pairs nearest centres "
            "one to one, since the bottom row from $x = 9.7$ to the right wall slides by up "
            "to 0.642, but the optimal assignment under the identity keeps every square’s "
            "id: 12 squares lie beyond a tenth, 5 turn by more than 1 degree, one of them "
            "from $-26.8$ to $+14.5$ degrees, and 85 squares are tilted beyond 1 degree "
            "against T-263’s 85. So the packing’s finder stays Evan Daniel, with Doğa Özden "
            "its improver; the issue claims the upper bound only. Exactly three squares "
            "touch a wall, the left, the bottom and the far wall that sets the side, where "
            "the source says the wall squares touch."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its "
            "controls, every near pair and every square at exact contact and $10^{-30}$ past "
            "it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-278": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#930](https://github.com/jlevy/squares/issues/930)",
        producer_route=True,
        ai=(
            "Issue 930 says the search was AI-assisted throughout, written and run by AI "
            "agents, and that Doğa Özden’s AI agent, which uses the account kenaznia-doga, "
            "prepared and posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the exact coordinates and ran its exact `verify_packing` on them, so on that "
            "route the replay is reproduced with the producer’s code; the independent "
            "rational corner checker shares no verification code with it, and the review’s "
            "checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 303, Evan Daniel’s "
            "packing of issue 914 (T-272), built by his fault-line composer after Chris "
            "Deotte’s multi-gadget fault DP, this case’s house best packing before this "
            "adoption, taken from this repository’s regularized known-best atlas, and was "
            "found by basin hopping over local minima of Evan Daniel’s ALM+SLP quench; this "
            "repository’s `packing-witness promote` made its exact coordinates. Measured by "
            "the 9 November review against T-272’s witness, it is a further arrangement of "
            "T-272’s packing: 5 squares lie beyond a tenth, at most 0.227, 14 turn by more "
            "than 1 degree, the largest by 19.02 degrees, and 111 squares are tilted beyond "
            "1 degree against T-272’s 112. So the packing’s finder stays Evan Daniel, with "
            "Doğa Özden its improver; the issue claims the upper bound only. Exactly three "
            "squares touch a wall, the left, the bottom and the far wall that sets the "
            "side, where the source says the wall squares touch."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its "
            "controls, every near pair and every square at exact contact and $10^{-30}$ past "
            "it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-279": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#931](https://github.com/jlevy/squares/issues/931)",
        producer_route=True,
        ai=(
            "Issue 931 says the search was AI-assisted throughout, written and run by AI "
            "agents, and that Doğa Özden’s AI agent, which uses the account kenaznia-doga, "
            "prepared and posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the exact coordinates and ran its exact `verify_packing` on them, so on that "
            "route the replay is reproduced with the producer’s code; the independent "
            "rational corner checker shares no verification code with it, and the review’s "
            "checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 307, Francisco Couzo’s "
            "refinement of ntumlnoob’s Kaggle notebook packing (T-256), this case’s house "
            "best packing before this adoption, taken from this repository’s regularized "
            "known-best atlas, and was found by basin hopping over local minima of Evan "
            "Daniel’s ALM+SLP quench; this repository’s `packing-witness promote` made its "
            "exact coordinates. Measured by the 9 November review against T-256’s witness, "
            "it is a further arrangement of T-256’s packing: 5 squares lie beyond a tenth, "
            "at most 0.200, 6 turn by more than 1 degree, the largest by 25.23 degrees, and "
            "112 squares are tilted beyond 1 degree against T-256’s 107. So the packing’s "
            "finder stays ntumlnoob, with Francisco Couzo and Doğa Özden its improvers; the "
            "issue claims the upper bound only. Exactly three squares touch a wall, the "
            "left, the bottom and the far wall that sets the side, where the source says "
            "the wall squares touch."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its "
            "controls, every near pair and every square at exact contact and $10^{-30}$ past "
            "it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-282": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#935](https://github.com/jlevy/squares/issues/935)",
        producer_route=True,
        ai=(
            "Issue 935 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the exact coordinates and ran its exact `verify_packing` on them, so on that "
            "route the replay is reproduced with the producer’s code; the independent "
            "rational corner checker shares no verification code with it, and the review’s "
            "checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 172, Evan Daniel’s packing "
            "of issue 845 (T-257), this case’s house best packing before this adoption, taken "
            "from this repository’s regularized known-best atlas, and was found by basin "
            "hopping over local minima of Evan Daniel’s ALM+SLP quench; this repository’s "
            "`packing-witness promote` made its exact coordinates from the decimal pose the "
            "source retains. Measured by the 9 November review against T-257’s witness, it "
            "is a further arrangement of T-257’s packing: no symmetry pairs nearest centres "
            "one to one, since two squares of a block turned about 45 degrees lie nearest "
            "one house square, but the optimal assignment under the identity keeps 135 "
            "squares within 0.05 and moves 15 beyond a tenth, at most 0.668, and 15 squares "
            "turn by more than 1 degree, nine of them squares near 45 degrees turning by 0.8 "
            "to 1.2 degrees and the largest by 44.61 degrees; 49 squares are tilted beyond 1 "
            "degree, as in T-257. So the packing’s finder stays Evan Daniel, with Doğa Özden "
            "its improver; the issue claims the upper bound only. Exactly three squares "
            "touch a wall, the left, the bottom and the far wall that sets the side, as the "
            "source says."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its "
            "controls, every near pair and every square at exact contact and $10^{-30}$ past "
            "it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-283": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#936](https://github.com/jlevy/squares/issues/936)",
        producer_route=True,
        ai=(
            "Issue 936 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the exact coordinates and ran its exact `verify_packing` on them, so on that "
            "route the replay is reproduced with the producer’s code; the independent "
            "rational corner checker shares no verification code with it, and the review’s "
            "checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing starts from the registry’s 270, Evan Daniel’s "
            "arrangement of issue 703 (T-224), found in a search started from Nate "
            "Chaoweeraprasit’s SQUISH packing, this case’s house best packing before this "
            "adoption, taken from this repository’s regularized known-best atlas, and was "
            "found by basin hopping over local minima of Evan Daniel’s ALM+SLP quench; this "
            "repository’s `packing-witness promote` made its exact coordinates from the "
            "decimal pose the source retains. Measured by the 9 November review against "
            "T-224’s witness, it is a further arrangement of T-224’s packing, one to one "
            "with it under the identity with every id kept: one square lies beyond a tenth, "
            "square 59, which moves 0.218 and straightens from −32.3 degrees to upright, and "
            "66 squares are tilted beyond 1 degree against T-224’s 67. So the packing’s "
            "finder stays Evan Daniel, with Doğa Özden its improver; the issue claims the "
            "upper bound only. Exactly three squares touch a wall, the left, the bottom and "
            "the far wall that sets the side, as the source says."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its "
            "controls, every near pair and every square at exact contact and $10^{-30}$ past "
            "it, were each decided as stated beforehand"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-284": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#938](https://github.com/jlevy/squares/issues/938)",
        producer_route=True,
        ai=(
            "Issue 938 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose promotion made "
            "the 172 part’s exact coordinates, so on that route the replay is reproduced with "
            "the producer’s code; the independent rational corner checker shares no "
            "verification code with it, and the review’s checker shares no code with either "
            "route or the source."
        ),
        lineage=(
            "The certificate is Doğa Özden’s packing of 172 squares of issue 935 (T-282), its "
            "rational corners unchanged, with the L step of Friedman’s survey: an L of 27 "
            "axis-aligned unit squares, a row of 14 along the top wall and a column of 13 "
            "along the right wall, at T-282’s side plus one, exactly. Nothing was searched at "
            "199. Measured here pose for pose, it is what `devtools.construction_checker` "
            "writes for one L-border layer on T-282’s retained certificate, and the 9 "
            "November review finds squares 1 to 172 to be T-282’s corner for corner. Against "
            "T-127’s packing, this case’s house best packing before this adoption, it is a "
            "new arrangement: no symmetry pairs nearest centres one to one, and the optimal "
            "assignment moves 81 squares beyond a tenth, at most 1.006. The record’s lineage "
            "connects the two, since T-257, the 172 that T-282 rearranges, came from T-127’s "
            "packing by an explorer search and the removal of one L-shaped strip (issue 845). "
            "So the packing’s finder is T-282’s, Evan Daniel, with Doğa Özden its improver; "
            "the issue claims the upper bound only. The 25 pairs of neighbouring grid squares "
            "touch exactly, and 31 squares touch a wall."
        ),
        third_route=(
            ", and the 9 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair, classing "
            "each touching pair of grid squares as a contact; its 23 controls, each stated "
            "beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-285": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#939](https://github.com/jlevy/squares/issues/939)",
        producer_route=False,
        ai=(
            "Issue 939 says the derivation, local optimization, high-precision solution, "
            "rational certificate, checks and figure were produced with Claude (Anthropic) "
            "under Joost de Winter’s direction."
        ),
        routes=(
            "Both routes read the certificate through two readers written for the source’s "
            "files and share no code with its `verify_exact.py`; the review’s checker shares "
            "no code with either route or the source."
        ),
        lineage=(
            "The certificate is Doğa Özden’s packing of issue 938 (T-284), this case’s house "
            "best packing before this adoption, with its 172-square core, T-282’s "
            "arrangement, re-solved to what the source calls the exact local optimum of that "
            "arrangement, and T-284’s L of 27 squares unchanged: measured here, it is what "
            "`devtools.construction_checker` writes for one L-border layer on its own first "
            "172 squares, and nearest centres pair it one to one with T-284’s packing under "
            "the identity, no square moving beyond 1e-3. T-284’s own uniform-contraction "
            "margin is 0, since its grid squares touch, but its base, T-282’s certificate, "
            "contracts by $2.53 \\times 10^{-12}$; this certificate’s gain is 1.0399 times "
            "that, $1.01 \\times 10^{-13}$ below T-284’s base shrunk until its squares first "
            "touch with the L written on it, so under the owner’s option D of 17 November "
            "2026 it is a new result, not a restatement of the padding. So Evan Daniel keeps "
            "the packing, as Doğa Özden improved and extended it, and Joost de Winter is "
            "credited with the re-solve."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "repository verifier code was read, decided it again by separating axes in "
            "rationals and by exact clipped areas in GMP rationals over every square, wall and "
            "pair, from both of the source’s files; its controls, stated beforehand, were "
            "each decided as stated"
        ),
        diversity="by a Claude agent, the system family the issue says made the certificate",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-286": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#946](https://github.com/jlevy/squares/issues/946)",
        producer_route=False,
        ai=(
            "Issue 946 says the local optimization, high-precision solution, rational "
            "certificate, checking and figure were produced with Claude (Anthropic) under "
            "Joost de Winter’s direction."
        ),
        routes=(
            "Both routes read the certificate through two readers written for the source’s "
            "files and share no code with its `verify_exact.py`; the review’s checker shares "
            "no code with either route or the source."
        ),
        lineage=(
            "The certificate is Doğa Özden’s packing of issue 935 (T-282), this case’s house "
            "best packing before this adoption, re-solved to what the source calls the exact "
            "local optimum of its arrangement, the core of issue 939’s certificate at 199 "
            "with less padding: nearest centres pair it one to one with T-282’s packing "
            "under the identity, no square moving beyond 1e-3. Its gain is 1.0399 times "
            "T-282’s own uniform-contraction margin of $2.53 \\times 10^{-12}$, $1.01 \\times "
            "10^{-13}$ below T-282 shrunk until its squares first touch, so under the owner’s "
            "option D of 17 November 2026 it is a new result, not a restatement of the "
            "padding. Evan Daniel’s regularizer reached the same point from T-282’s witness "
            "on 9 November, which the record held unregistered. So Evan Daniel keeps the "
            "packing, as Doğa Özden improved it, and Joost de Winter is credited with the "
            "re-solve, as the issue asks."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "repository verifier code was read, decided it again by separating axes in "
            "rationals and by exact clipped areas in GMP rationals over every square, wall and "
            "pair, from both of the source’s files; its controls, stated beforehand, were "
            "each decided as stated but one it mis-stated for this certificate and reports"
        ),
        diversity="by a Claude agent, the system family the issue says made the certificate",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-287": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#943](https://github.com/jlevy/squares/issues/943)",
        producer_route=True,
        ai=(
            "Issue 943 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by transplant search from the registry’s n = "
            "182 packing, Evan Daniel’s, a horizontal and a vertical unit-wide strip cut out "
            "and closed up and squares deleted to 156, then quenched with Evan Daniel’s "
            "ALM+SLP code and basin-hopped over its local minima; the 11 November review’s cut "
            "model fits it to that seed over most of the box, 133 squares and 39 of its 60 "
            "tilted ones, where the house matches 83 and none. Against T-186’s packing, this "
            "case’s house best packing before this adoption, it is a new arrangement: no "
            "symmetry pairs nearest centres one to one, and the optimal assignment moves 58 "
            "squares beyond a tenth, at most 0.909. So Doğa Özden is the packing’s finder, "
            "from Evan Daniel’s packing as the seed, below the record it improves; the issue "
            "claims the upper bound only. Three squares touch a wall, as the source says."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its 15 "
            "controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-288": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#944](https://github.com/jlevy/squares/issues/944)",
        producer_route=True,
        ai=(
            "Issue 944 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by transplant search from the registry’s n = "
            "154 packing, Evan Daniel’s as Francisco Couzo improved it, an L of grid squares "
            "added along two walls and squares deleted or inserted to 180, then quenched with "
            "Evan Daniel’s ALM+SLP code and basin-hopped over its local minima; the 11 "
            "November review’s cut model cannot tell that seed from the house, so the seed is "
            "the author’s account. Against T-174’s packing, this case’s house best packing "
            "before this adoption, it is a new arrangement: no symmetry pairs nearest centres "
            "one to one, and the optimal assignment moves 49 squares beyond a tenth, at most "
            "0.921. So Doğa Özden is the packing’s finder, below the record it improves; the "
            "issue claims the upper bound only. Three squares touch a wall, as the source "
            "says."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its 15 "
            "controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-289": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#945](https://github.com/jlevy/squares/issues/945)",
        producer_route=True,
        ai=(
            "Issue 945 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by transplant search from the registry’s n = "
            "302 packing, PingYou Ltd’s as Francisco Couzo, Mishapolk and Evan Daniel improved "
            "it, a horizontal and a vertical unit-wide strip cut out and closed up, then "
            "quenched with Evan Daniel’s ALM+SLP code and basin-hopped over its local minima; "
            "the 11 November review’s cut model fits it to that seed over most of the box, 235 "
            "squares and 24 of its 43 tilted ones, where the house matches 137 and none. "
            "Against T-276’s packing, the author’s own of issue 928 and this case’s house best "
            "packing before this adoption, it is a new arrangement: no symmetry pairs nearest "
            "centres one to one, and the optimal assignment moves 125 squares beyond a tenth, "
            "at most 1.041. So Doğa Özden is the packing’s finder, from PingYou Ltd’s packing "
            "as the seed; the issue claims the upper bound only. Eight squares touch a wall, "
            "in groups the decimal pose ties to one coordinate, and its two extents are equal, "
            "so the side is set at the right wall and the top at once."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its 15 "
            "controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-290": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#947](https://github.com/jlevy/squares/issues/947)",
        producer_route=True,
        ai=(
            "Issue 947 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by transplant search from the registry’s n = "
            "304 packing, Evan Daniel’s, a horizontal and a vertical unit-wide strip cut out "
            "at a random position and closed up and one square deleted to 269, then quenched "
            "with Evan Daniel’s ALM+SLP code and basin-hopped over its local minima; the 11 "
            "November review’s cut model fits it to that seed over two thirds of the box, 185 "
            "squares, its 100 tilted squares following the seed’s 110 rather than the house’s "
            "49. Against T-174’s packing, this case’s house best packing before this adoption, "
            "it is a new arrangement: no symmetry pairs nearest centres one to one, and the "
            "optimal assignment moves 112 squares beyond a tenth, at most 1.103. So Doğa Özden "
            "is the packing’s finder, from Evan Daniel’s packing as the seed, below the record "
            "it improves; the issue claims the upper bound only. Three squares touch a wall, "
            "as the source says."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its 15 "
            "controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-291": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#954](https://github.com/jlevy/squares/issues/954)",
        producer_route=True,
        ai=(
            "Issue 954 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by a band-design search: the tilted squares "
            "of the registry’s n = 70 packing, Ryan Xu’s as Evan Daniel and PingYou Ltd "
            "improved it, laid along the diagonal as a band and a copy shifted by (5, 5), "
            "annealed in a reduced model with the axis-parallel squares on the two "
            "wall-anchored staircase lattices, then quenched once with Evan Daniel’s ALM+SLP "
            "code; the 11 November review finds that seed within 0.05 of 28 of its 37 tilted "
            "squares, under one symmetry of the 70 box and no other. Against T-174’s packing, "
            "this case’s house best packing before this adoption, it is a new arrangement: no "
            "symmetry pairs nearest centres one to one, and the optimal assignment moves 47 "
            "squares beyond a tenth, at most 0.886, its band on the main diagonal where the "
            "house’s lies on the other. So Doğa Özden is the packing’s finder, from the band "
            "of Ryan Xu’s packing as the seed, below the record it improves; the issue claims "
            "the upper bound only. Three squares touch a wall, as the source says."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its 17 "
            "controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-294": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#959](https://github.com/jlevy/squares/issues/959)",
        producer_route=True,
        ai=(
            "Issue 959 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing came from a later batch of the band-design search of "
            "its #954 (T-291): the tilted squares of the registry’s n = 70 packing, Ryan Xu’s "
            "as Evan Daniel and PingYou Ltd improved it, laid along the diagonal as a band and "
            "a copy shifted by (5, 5), mutated, annealed in a reduced model and quenched once "
            "with Evan Daniel’s ALM+SLP code. Against T-291’s packing, this case’s house best "
            "packing before this adoption, it is a further arrangement: nearest centres pair "
            "the two one to one under the identity, and the optimal assignment moves 3 "
            "squares beyond a tenth, at most 0.218, and turns 5 by more than a degree. Placed "
            "in its box, the 70 keeps at most 48 of its squares at any corner, so it is no 70 "
            "with a border, and laid at both ends of the diagonal it lies within 1e-9 of 15 of "
            "the 35 tilted squares, the 70 band’s ends kept in place; the side is "
            "2.645e-12 above s(70) + 5, about its own repair dilation, as the review of issue "
            "959 also finds. So Doğa Özden stays the packing’s finder, from the band of "
            "Ryan Xu’s packing as the seed; the issue claims the upper bound only. Three "
            "squares touch a wall, as the source says."
        ),
        third_route=(
            ", and the clean-room checker of the review of issue 959, frozen before any "
            "producer or witness code was read, decided it again by separating axes in GMP "
            "rationals and by exact clipping in rationals over every square, wall and pair; "
            "its 19 controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-295": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#960](https://github.com/jlevy/squares/issues/960)",
        producer_route=True,
        ai=(
            "Issue 960 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by the band-design search of issue 954: two "
            "copies of the tilted squares of the registry’s n = 70 packing, Ryan Xu’s as Evan "
            "Daniel and PingYou Ltd improved it, laid along the diagonal as a band, annealed "
            "in a reduced model with the axis-parallel squares on the two wall-anchored "
            "staircase lattices, then quenched with Evan Daniel’s ALM+SLP code; the 11 "
            "November review finds the first copy within 0.1 of 19 of its 20 squares after a "
            "0.39-degree turn, and the second only after a −1.20-degree turn and a shift the "
            "issue does not state. Against T-190’s packing, this case’s house best packing "
            "before this adoption, it is a new arrangement: no symmetry pairs nearest centres "
            "one to one, and the optimal assignment moves 72 squares beyond a tenth, at most "
            "0.925, its band straight from corner to corner where the house’s is curved. So "
            "Doğa Özden is the packing’s finder, from the band of Ryan Xu’s packing as the "
            "seed, below the record it improves; the issue claims the upper bound only. Three "
            "squares touch a wall, as the source says."
        ),
        third_route=(
            ", and the 11 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in rationals and by "
            "exact clipped areas in GMP rationals over every square, wall and pair; its 17 "
            "controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-296": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#962](https://github.com/jlevy/squares/issues/962)",
        producer_route=True,
        ai=(
            "Issue 962 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by the band-design search of issue 954: "
            "tilted squares of three clusters, of the registry’s n = 207 packing, PingYou "
            "Ltd’s, of its n = 70 packing, Ryan Xu’s as Evan Daniel and PingYou Ltd improved "
            "it, and of Doğa Özden’s own n = 179 packing of issue 954, laid along the diagonal "
            "as a band, annealed in a reduced model with the axis-parallel squares on the two "
            "wall-anchored staircase lattices, then quenched with Evan Daniel’s ALM+SLP code; "
            "the seed band is neither published nor retained, and the 12 November review did "
            "not rebuild it. Against T-290’s packing, his own and this case’s house best "
            "packing before this adoption, it is a new arrangement: no symmetry pairs nearest "
            "centres one to one, and the optimal assignment moves 115 squares beyond a tenth, "
            "at most 1.124, its 46 tilted squares leaning both ways where T-290’s 100 lean one "
            "way. So Doğa Özden is the packing’s finder, from those three packings’ tilted "
            "squares as the seed, below the record it improves; the issue claims the upper "
            "bound only. Eleven squares touch a wall, nine of them at the left, where the "
            "source speaks of the squares that set each wall."
        ),
        third_route=(
            ", and the 12 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in integers and by the "
            "convex hull of vertices and edge crossings in GMP rationals over every square, "
            "wall and pair; of its 20 controls, each stated beforehand, 19 were decided as "
            "stated and the twentieth refused the certificate as stated, one detail of the "
            "review’s own wall report aside"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-297": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#967](https://github.com/jlevy/squares/issues/967)",
        producer_route=True,
        ai=(
            "Issue 967 says the search and its code were written and run by AI agents, and "
            "that Doğa Özden’s AI agent, which uses the account kenaznia-doga, prepared and "
            "posted the issue and the repository at his direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing was found by an AI-run column-band designer, new for "
            "this filing: tilted squares stood in columns across a band along the diagonal, "
            "the axis-parallel squares on the two wall-anchored staircase lattices, the design "
            "chosen by an exact dynamic programme over the columns, then quenched with Evan "
            "Daniel’s ALM+SLP code and kicked and quenched twice more. It says the designer "
            "used no donor packing, and also names PingYou Ltd’s n = 207 packing, Ryan Xu’s "
            "n = 70 packing as Evan Daniel and PingYou Ltd improved it and Doğa Özden’s own "
            "n = 179 packing of issue 954 as the band’s source packing; the designer and its "
            "design are neither published nor retained, and the 12 November review did not "
            "rebuild them. Against T-296’s packing, his own and this case’s house best packing "
            "before this adoption, it is a new arrangement: no symmetry pairs nearest centres "
            "one to one, and the optimal assignment moves 53 squares beyond a tenth, at most "
            "0.950, its 45 tilted squares a band of 41 leaning one way and a cluster of four "
            "the other, where T-296’s lean 22 one way and 23 the other; against T-290’s it "
            "moves 127. So Doğa Özden is the packing’s finder, below the record it improves; "
            "the issue claims the upper bound only. Three squares touch a wall, one at each of "
            "the left, the bottom and the top, as the source says."
        ),
        third_route=(
            ", and the 12 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in integers and by "
            "exact convex clipping in GMP rationals over every square, wall and pair; all 20 "
            "of its controls, each stated beforehand, were decided as stated"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-299": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#977](https://github.com/jlevy/squares/issues/977)",
        producer_route=False,
        ai=(
            "The issue and the source’s README say the construction, optimization, "
            "high-precision solution, rational certificate, checks and figures were produced "
            "with Claude Fable 5.2 (Anthropic) under Joost de Winter’s direction."
        ),
        lineage=(
            "The issue says the packing keeps the layout of T-174’s packing, Francisco "
            "Couzo’s as Evan Daniel and PingYou Ltd improved it: two blocks of axis-aligned "
            "squares with staircase edges, two corner blocks of 10 and a diagonal band of 18 "
            "columns of tilted squares. Two things are new: each staircase has two steps of "
            "double size, taken from the staircases of his own pinwheels at 132 and 157, "
            "between which the band lies one step closer to the upper left block, and the "
            "band’s columns change their lean once, where T-174’s change three times. Against "
            "T-174’s packing, this case’s house best packing before this adoption, it is a new "
            "arrangement: no symmetry pairs nearest centres one to one, and the optimal "
            "assignment moves 55 squares beyond a tenth, at most 0.700; its 110 tilted squares "
            "lean 61 one way and 49 the other. So Joost de Winter is the packing’s finder, in "
            "Couzo’s layout, below the record it improves, as the issue asks."
        ),
        third_route=(
            ", and the 14 November review’s clean-room checker, frozen before any producer "
            "or witness code was read, decided it and its Witness/v2 twin again by separating "
            "axes in integers and by exact clipped areas in GMP rationals over every square, "
            "wall and pair; its 19 controls, each stated beforehand, were each decided as "
            "stated"
        ),
        diversity="by a Claude agent, a system family that also produced the certificate",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-300": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#983](https://github.com/jlevy/squares/issues/983)",
        producer_route=True,
        ai=(
            "Issue 983 says the search, the checks and the filing were AI-assisted "
            "throughout, and that Doğa Özden’s AI agent, which uses the account "
            "kenaznia-doga, prepared and posted the issue and the repository on his behalf."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, from the package whose promotion made the exact "
            "coordinates, so on that route the replay is reproduced with the producer’s code; "
            "the independent rational corner checker shares no verification code with it, and "
            "the review’s checker shares no code with either route or the source."
        ),
        lineage=(
            "The issue says the packing is an original AI-run column-band proposal design, not "
            "a donor or transplant start or a public recovery: axis-parallel squares in two "
            "wall-anchored staircase or corner domains and tilted stacks across a diagonal "
            "band, proposals from a finite-memory dynamic programme over the columns, quenched "
            "once with Evan Daniel’s ALM+SLP code and no random kicks; the designer and its "
            "design are neither published nor retained. Against T-174’s packing, Francisco "
            "Couzo’s as PingYou Ltd improved it and this case’s house best packing before this "
            "adoption, it is a new arrangement: no symmetry pairs nearest centres one to one, "
            "and the optimal assignment moves 75 squares beyond a tenth, at most 0.940; its 48 "
            "tilted squares all lean one way, where T-174’s 51 lean 45 one way and 6 the "
            "other. So Doğa Özden is the packing’s finder, below the record it improves, as "
            "the issue asks; the issue claims the upper bound only."
        ),
        third_route=(
            ", and the 14 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again over every square, wall and pair"
        ),
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-301": Prose(
        author="Roberto Ono",
        reported="on [jlevy/squares#984](https://github.com/jlevy/squares/issues/984)",
        producer_route=False,
        ai=(
            "Issue 984 says the packing was found, certified and checked by an AI coding "
            "agent (Claude, by Anthropic) working in the author’s harness, directed by a "
            "person who set the harness up and read the request before it was posted."
        ),
        lineage=(
            "The issue says the packing was made from Francisco Couzo’s packing of 404 "
            "squares, as this registry retains it: mirrored, every square with "
            "13.8 ≤ x + y < 23.8 deleted and the rest moved by (−5, −5), which removes five "
            "periods of its band, then a penalty step, an exact-constraint polish and basin "
            "hopping that re-seats cells at the band’s ends; it asks that Couzo’s packing be "
            "credited as the start. Against T-300’s packing, Doğa Özden’s column-band packing "
            "and this case’s house best packing before this adoption, it is a new "
            "arrangement: no symmetry pairs nearest centres one to one, and the optimal "
            "assignment moves 96 squares beyond a tenth, at most 0.964; its 55 tilted squares "
            "lean 36 one way and 19 the other, where T-300’s 48 all lean one way. So Roberto "
            "Ono is the packing’s finder, from Couzo’s band, below the record it improves; "
            "the issue claims the upper bound only."
        ),
        third_route=(
            ", and the 14 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in integers and by "
            "exact clipping in GMP rationals over every square, wall and pair; its 20 "
            "controls at this count, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family that also produced the certificate",
    ),
    "T-302": Prose(
        author="Roberto Ono",
        reported="on [jlevy/squares#985](https://github.com/jlevy/squares/issues/985)",
        producer_route=False,
        ai=(
            "Issue 985 says the packing was found, certified and checked by an AI coding "
            "agent (Claude, by Anthropic) working in the author’s harness, directed by a "
            "person who set the harness up and read the request before it was posted."
        ),
        lineage=(
            "The issue says the packing was made from Evan Daniel’s packing of 229 squares, "
            "this registry’s record there, a three-wide diagonal band of tilted squares "
            "between two corner-anchored grids: every square with 13 ≤ x + y < 19 deleted "
            "and the squares beyond moved by (−3, −3), which removes one period of the band, "
            "then a penalty step and an exact-constraint polish that remove the overlaps left; "
            "it asks that Daniel’s packing be credited as the start. Against the case’s house "
            "best packing before this adoption, the Kingbird catalogue’s 45-degree packing at "
            "7 + 4√2 that 147 shares with 148, it is a new arrangement: no symmetry pairs "
            "nearest centres one to one, and the optimal assignment moves 92 squares beyond "
            "a tenth; its 44 tilted squares lean one way at 25.8 to 27.7 degrees, where the "
            "house’s 64 stand at 45. So Roberto Ono is the packing’s finder, from Daniel’s "
            "band, the first below 7 + 4√2; the issue claims the upper bound only."
        ),
        third_route=(
            ", and the 14 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in integers and by "
            "exact clipping in GMP rationals over every square, wall and pair; its 20 "
            "controls at this count, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family that also produced the certificate",
    ),
    "T-303": Prose(
        author="jazivxt",
        reported="on [jlevy/squares#989](https://github.com/jlevy/squares/issues/989)",
        producer_route=False,
        ai=(
            "Issue 989 and the source’s README say GPT-6 Astra Ultra was the AI collaborator "
            "on the search and verification; the source’s first published README named it "
            "Codex Astra Ultra. The issue was opened by the account dpre4ai and asks for "
            "credit to jazivxt and GPT-6 Astra Ultra; this record credits the person."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the checker the issue says accepted it, "
            "Francisco Couzo’s, so the replay shares the producer’s components. The review’s "
            "checker shares no code with either maintained route or the source, and the "
            "independent re-implementation rests on it."
        ),
        lineage=(
            "The issue says the packing was made from a rectangular crop, about 12.993303 by "
            "9.353384, of Joost de Winter’s packing of 157 squares (T-293), whose successive "
            "copies, offset horizontally by one unit, fit at a vertical pitch of 9.019403; a "
            "square window across two copies held 90 squares, whose positions and "
            "orientations were then tightened and made exact. It is the first packing of 90 "
            "squares below the 10 × 10 grid on record: no symmetry pairs it one to one with "
            "the grid’s squares, the optimal assignment moving 52 beyond a tenth, and its 44 "
            "tilted squares turn 22.6 to 31.6 degrees, all one way. So jazivxt is the "
            "packing’s finder, after de Winter’s 157; the issue claims the upper bound only."
        ),
        third_route=(
            ", and the 15 November review’s clean-room checker, frozen before any producer or "
            "witness code was read, decided it again by separating axes in integers and by "
            "exact clipping in GMP rationals over every square, wall and pair; its 23 "
            "controls, each stated beforehand, were each decided as stated"
        ),
    ),
    "T-304": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#997](https://github.com/jlevy/squares/issues/997), which "
            "replaces the certificate of "
            "[jlevy/squares#996](https://github.com/jlevy/squares/issues/996)"
        ),
        producer_route=True,
        ai=(
            "Issues 996 and 997 say the local search was run with GPT-6.1 Sol Max (OpenAI) "
            "and the local optimization, rational certificate, checks and figures were "
            "produced with Claude Fable 5.2 (Anthropic), both under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "One maintained route, the independent rational corner checker, is the checker "
            "the source reports running, on its Witness/v2 twin, so the maintained routes’ "
            "independent re-implementation rests on `sqpack`’s exact verifier. No route here "
            "is the source’s own code, and the review’s checker shares no code with either "
            "maintained route or the source."
        ),
        lineage=(
            "The issues say the packing starts from T-303, jazivxt’s packing, which jazivxt "
            "built from a crop of de Winter’s own packing of 157 squares, and that a local "
            "search changed small groups of squares in position and angle, optimized the "
            "packing again after each change and kept the changes that gave a smaller side. "
            "Against T-303’s packing, this case’s house best packing before this adoption, it "
            "is a further arrangement: no symmetry pairs nearest centres one to one, but under "
            "the identity the optimal assignment moves 6 squares beyond a tenth, at most "
            "0.645, and each of its 40 tilted squares pairs with one T-303 tilts the same way. "
            "Issue 996’s certificate, 9.09e-8 larger, which issue 997 replaced, is the same "
            "arrangement, no square moved beyond 0.0142. So jazivxt stays the packing’s "
            "finder and Joost de Winter is its improver, as the issues ask."
        ),
        third_route=(
            ", and the 15 November review’s clean-room checker, frozen before any producer or "
            "witness code was read and run unchanged on this certificate by its addendum, "
            "decided it and its Witness/v2 twin again by separating axes in integers and by "
            "exact clipping in GMP rationals over every square, wall and pair; its 26 "
            "controls, each stated beforehand, were each decided as stated"
        ),
        diversity="by a Claude agent, a system family that also produced the certificate",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-305": Prose(
        author="JoeGun",
        reported="on [jlevy/squares#1001](https://github.com/jlevy/squares/issues/1001)",
        producer_route=True,
        ai=(
            "Issue 1001 says AI agents wrote and ran the search code, the checker and "
            "the filing, and that JoeGun directed the work."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose "
            "`packing-witness promote` made the exact coordinates and ran that "
            "verifier on them, so on that route the replay is reproduced with the "
            "producer’s code; the independent rational corner checker shares no "
            "verification code with it, and the maintained routes’ independent "
            "re-implementation rests on it. Neither is the source’s own `check.py`, "
            "which was not run here."
        ),
        lineage=(
            "The issue says the packing is Tomáš Kodaj’s public Kaggle packing, from "
            "his notebook squares-in-squares-22-1636, improved further by a "
            "fault-line DP of JoeGun’s own, so that JoeGun’s part of the gain is "
            "1.174e-5 and the rest Kodaj’s; Kodaj’s notebook was not reachable here, "
            "so that lineage is the issue’s. Against T-174’s packing, PingYou Ltd’s "
            "refinement of Francisco Couzo’s refinement of Ryan Xu’s packing and this "
            "case’s house best packing before this adoption, it is a new arrangement: "
            "no symmetry pairs nearest centres one to one, and the optimal assignment "
            "moves 70 squares beyond a tenth, at most 0.955; 56 squares turn beyond a "
            "degree, 26.42 to 31.83 degrees. So Tomáš Kodaj is the packing’s finder "
            "and JoeGun its improver, as the issue asks."
        ),
        third_route=REVIEW_1001,
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-306": Prose(
        author="JoeGun",
        reported="on [jlevy/squares#1001](https://github.com/jlevy/squares/issues/1001)",
        producer_route=True,
        ai=(
            "Issue 1001 says AI agents wrote and ran the search code, the checker and "
            "the filing, and that JoeGun directed the work."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose "
            "`packing-witness promote` made the exact coordinates and ran that "
            "verifier on them, so on that route the replay is reproduced with the "
            "producer’s code; the independent rational corner checker shares no "
            "verification code with it, and the maintained routes’ independent "
            "re-implementation rests on it. Neither is the source’s own `check.py`, "
            "which was not run here."
        ),
        lineage=(
            "The issue says the packing is Tomáš Kodaj’s public Kaggle packing, from "
            "his notebook squares-in-squares-22-1636, improved further by a "
            "fault-line DP of JoeGun’s own, so that JoeGun’s part of the gain is "
            "6.41e-8 and the rest Kodaj’s; Kodaj’s notebook was not reachable here, "
            "so that lineage is the issue’s. Against T-268’s packing, Evan Daniel’s "
            "packing built by his fault-line composer and this case’s house best "
            "packing before this adoption, it is a new arrangement: no symmetry pairs "
            "nearest centres one to one, and the optimal assignment moves 73 squares "
            "beyond a tenth, at most 1.098; 99 squares turn beyond a degree, 1.38 to "
            "27.72 degrees. So Tomáš Kodaj is the packing’s finder and JoeGun its "
            "improver, as the issue asks. The issue adds that credit to Kodaj alone "
            "would be fair here, JoeGun’s part being below 2e-7; the record keeps "
            "JoeGun as the improver of the certified side and leaves that offer to "
            "the owner."
        ),
        third_route=REVIEW_1001,
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-341": Prose(
        author="Joshua Levy",
        reported="in this project’s 23 November intake",
        producer_route=True,
        ai="Codex replayed the regularization with Evan Daniel’s vendored tools.",
        routes=(
            "The producing run used these project checkers, and a separate replay checked "
            "the retained certificate again. The area route parses the half-angle rows "
            "separately and tests exact intersection areas."
        ),
        confirmation="reproduced with the producer’s code",
        lineage=(
            "The input was Joost de Winter’s T-330 band packing, developed from an "
            "arrangement in Alex Chilton and Asterios Panoras’s Kaggle compilations whose "
            "original finder could not be established. The new side is about 7.059e-19 "
            "below T-330, well beyond its 1.820e-58 contraction margin."
        ),
        retained="the rational half-angle certificate",
    ),
    "T-342": Prose(
        author="Joshua Levy",
        reported="in this project’s 23 November intake",
        producer_route=True,
        ai=(
            "Codex restarted Evan Daniel’s vendored exact solver from the cleaner "
            "regularized pose and generated a rational certificate with reduced padding."
        ),
        routes=(
            "The project repeated the exact checks of the narrowed certificate with its "
            "maintained rational verifiers. The area route parses the half-angle rows "
            "separately and tests exact intersection areas."
        ),
        confirmation="reproduced with the producer’s code",
        lineage=(
            "T-336’s packing keeps its published lineage: Tomáš Kodaj’s arrangement, "
            "improved by JoeGun and then by Joost de Winter. The re-solve fits in a side "
            "about 2.202e-81 below T-336 shrunk to first contact."
        ),
        retained="the rational half-angle certificate",
    ),
    "T-344": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1037](https://github.com/jlevy/squares/issues/1037)",
        producer_route=False,
        ai="A separately prompted Codex agent implemented the independent quadratic checker.",
        retained="the original quadratic attachment and its derived exact field fact",
        field_routes=(
            "The maintained exact separating-axis verifier accepted each complete witness "
            "and rejected its duplicate-square and outside-container controls. The "
            "independently written checker verified every square, wall and pair using exact "
            "arithmetic in the same quadratic field."
        ),
        lineage_at={
            202: (
                "Sergio Fernández Rubio (GeiserX) published the packing. Joost de Winter "
                "refined it and supplied the quadratic certificate, crediting Evan Daniel’s "
                "solver. The exact side is about 0.003549352 below the former house at "
                "first contact. The submitted 263-square witness restricts to a 202-square "
                "packing at the same side, with 119 poses in common with this standalone "
                "certificate in the submitted frame."
            ),
            263: (
                "Sergio Fernández Rubio (GeiserX) published the packing. Joost de Winter "
                "refined it and supplied the quadratic certificate, crediting Evan Daniel’s "
                "solver. The side is about 0.008793299 below T-174 at first contact and "
                "lies below the lower endpoint of the interval isolating T-244’s side."
            ),
        },
    ),
    "T-370": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1037](https://github.com/jlevy/squares/issues/1037)",
        producer_route=False,
        ai=(
            "The issue states that OpenAI’s GPT-6.2 Sol produced the certificates under "
            "de Winter’s direction and Anthropic’s Claude checked them; a separately "
            "prompted Gemini (Google) lane wrote the clean-room Stage 4 checker."
        ),
        retained="the original gzip rational certificate",
        routes=(
            "Both maintained exact rational routes accepted all five remaining rational "
            "certificates and refused both full-certificate controls at every count "
            "(receipts/native-rational.json.xz). The two maintained routes share rational "
            "parsing, half-angle conversion and separating axes; the clean-room Stage 4 "
            "checker shares no code with either route or the source."
        ),
        third_route=(
            ", and the 7 December clean-room checker independently verified every square, "
            "wall, unordered pair, alternate YAML corner encoding and all 40 predeclared "
            "sharp controls (plus the degree-70 algebraic 297-square realization over "
            "Q[t]/(f(t)))"
        ),
        diversity="by a Gemini agent",
        lineage_at={
            204: (
                "Sergio Fernández Rubio (GeiserX) published the packing in "
                "[GeiserX/squares-in-squares](https://github.com/GeiserX/squares-in-squares) "
                "(CC BY 4.0). Joost de Winter tightened and certified it with Evan Daniel’s "
                "contact solver. The exact side beats the former house (T-306) by "
                "$2.108 \\times 10^{-4}$ ($1.363 \\times 10^{6}$ times T-306’s contraction "
                "margin of $1.546 \\times 10^{-10}$), and beats GeiserX’s published "
                "coordinates contracted to first contact."
            ),
            210: (
                "Sergio Fernández Rubio (GeiserX) published the packing in "
                "[GeiserX/squares-in-squares](https://github.com/GeiserX/squares-in-squares) "
                "(CC BY 4.0). Joost de Winter tightened and certified it with Evan Daniel’s "
                "contact solver. The exact side beats the former house (T-317) by "
                "$3.939 \\times 10^{-6}$ ($1.315 \\times 10^{21}$ times T-317’s contraction "
                "margin of $2.995 \\times 10^{-27}$), and beats GeiserX’s published "
                "coordinates contracted to first contact."
            ),
            295: (
                "Sergio Fernández Rubio (GeiserX) published the packing in "
                "[GeiserX/squares-in-squares](https://github.com/GeiserX/squares-in-squares) "
                "(CC BY 4.0). Joost de Winter tightened and certified it with Evan Daniel’s "
                "contact solver. The exact side beats the former house (T-324) by "
                "$7.209 \\times 10^{-5}$ ($2.430 \\times 10^{14}$ times T-324’s contraction "
                "margin of $2.966 \\times 10^{-19}$), and beats GeiserX’s published "
                "coordinates contracted to first contact."
            ),
            297: (
                "Sergio Fernández Rubio (GeiserX) published the primary layout in "
                "[GeiserX/squares-in-squares](https://github.com/GeiserX/squares-in-squares) "
                "(CC BY 4.0); Joost de Winter substituted 66 lower squares from Asterios "
                "Panoras’s version 17 compilation (`source/rational/n297_origins.json`), "
                "relaxed the hybrid with Evan Daniel’s solver, and supplied both this "
                "rational certificate and a degree-70 algebraic realization ($1.774 \\times "
                "10^{-67}$ smaller, independently verified in the Stage 4 review). The "
                "exact side beats the former house (T-299) by $4.629 \\times 10^{-8}$ "
                "($2.538 \\times 10^{51}$ times T-299’s contraction margin of "
                "$1.824 \\times 10^{-59}$)."
            ),
        },
    ),
    "T-340": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1062](https://github.com/jlevy/squares/issues/1062)",
        producer_route=False,
        ai="A separately prompted Codex agent wrote the source-only exact review.",
        retained="the original gzip certificate",
        lineage=(
            "The source credits the earlier Kodaj–JoeGun layout and local solve, and "
            "Alex Chilton’s compilation. Joost de Winter supplies the exact certificate. "
            "Its side is about 4.00173e-9 below T-307 at first contact and 2.00880e-34 "
            "below JoeGun’s earlier rational certificate at its first contact. "
            "Neither comparison orders the unrounded local limit. The measured "
            "layouts have no one-to-one nearest-center match under the box symmetries."
        ),
        routes=(
            "The two maintained exact checkers accepted the submitted witness and refused "
            "the duplicate and outside-container controls, testing 26,796 pairs in each "
            "job on each route. Both used exact GMP rationals."
        ),
        third_route=(
            ", and a separately implemented source-only checker independently verified "
            "all 26,796 pairs, every wall and the predeclared sharp controls"
        ),
    ),
    "T-369": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1063](https://github.com/jlevy/squares/issues/1063)",
        producer_route=False,
        ai="A clean-room Stage 4 review agent verified all 13 enclosures independently.",
        retained="the original gzip certificate",
        lineage=(
            "Joost de Winter formed this exact rational enclosure by uniform center scaling "
            "and translation with fixed orientations from the standing house witness, "
            "preserving its 12-place upward decimal ceiling and all standing construction "
            "credits. Exact first-contact comparison confirms the enclosure lies strictly "
            "below the prior house contracted to first contact (Option D, think-b0w5), and "
            "measured nearest-center correspondence is bijective with every turn below "
            "0.06 degrees. The standing finder and improvers keep their construction credits; "
            "Joost de Winter is credited with the exact rational enclosure."
        ),
        routes=(
            "Both maintained exact checkers accepted the original certificate and refused "
            "the duplicate-square and outside-container controls using exact GMP rationals "
            "(gmpy2 2.3.1, devtools.de_winter_1063_source)."
        ),
        third_route=(
            ", and a clean-room standard-library Python Fraction verifier frozen before "
            "execution independently verified every square, wall inequality, unordered pair, "
            "and all six per-count sharp and gross controls at eps = 1e-30"
        ),
    ),
    "T-307": Prose(
        author="JoeGun",
        reported="on [jlevy/squares#1001](https://github.com/jlevy/squares/issues/1001)",
        producer_route=True,
        ai=(
            "Issue 1001 says AI agents wrote and ran the search code, the checker and "
            "the filing, and that JoeGun directed the work."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose "
            "`packing-witness promote` made the exact coordinates and ran that "
            "verifier on them, so on that route the replay is reproduced with the "
            "producer’s code; the independent rational corner checker shares no "
            "verification code with it, and the maintained routes’ independent "
            "re-implementation rests on it. Neither is the source’s own `check.py`, "
            "which was not run here."
        ),
        lineage=(
            "The issue says the packing is Tomáš Kodaj’s public Kaggle packing, from "
            "his notebook squares-in-squares-22-1636, improved further by a "
            "fault-line DP of JoeGun’s own, so that JoeGun’s part of the gain is "
            "1.045e-7 and the rest Kodaj’s; Kodaj’s notebook was not reachable here, "
            "so that lineage is the issue’s. Against T-275’s packing, Doğa Özden’s "
            "further arrangement of Francisco Couzo’s refinement of Alex Chilton’s "
            "Kaggle notebook packing and this case’s house best packing before this "
            "adoption, it is a new arrangement: no symmetry pairs nearest centres one "
            "to one, and the optimal assignment moves 35 squares beyond a tenth, at "
            "most 1.159; 65 squares turn beyond a degree, 24.72 to 31.72 degrees. So "
            "Tomáš Kodaj is the packing’s finder and JoeGun its improver, as the "
            "issue asks. The issue adds that credit to Kodaj alone would be fair "
            "here, JoeGun’s part being below 2e-7; the record keeps JoeGun as the "
            "improver of the certified side and leaves that offer to the owner."
        ),
        third_route=REVIEW_1001,
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-308": Prose(
        author="JoeGun",
        reported="on [jlevy/squares#1001](https://github.com/jlevy/squares/issues/1001)",
        producer_route=True,
        ai=(
            "Issue 1001 says AI agents wrote and ran the search code, the checker and "
            "the filing, and that JoeGun directed the work."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose "
            "`packing-witness promote` made the exact coordinates and ran that "
            "verifier on them, so on that route the replay is reproduced with the "
            "producer’s code; the independent rational corner checker shares no "
            "verification code with it, and the maintained routes’ independent "
            "re-implementation rests on it. Neither is the source’s own `check.py`, "
            "which was not run here."
        ),
        lineage=(
            "The issue says the packing is Tomáš Kodaj’s public Kaggle packing, from "
            "his notebook squares-in-squares-22-1636, improved further by a "
            "600-second quench with Evan Daniel’s code, so that JoeGun’s part of the "
            "gain is 8.390e-5 and the rest Kodaj’s; Kodaj’s notebook was not "
            "reachable here, so that lineage is the issue’s. Against T-186’s packing, "
            "Mishapolk’s tighter certificate of Daniil Ostashev’s composition and "
            "this case’s house best packing before this adoption, it is a new "
            "arrangement: no symmetry pairs nearest centres one to one, and the "
            "optimal assignment moves 44 squares beyond a tenth, at most 0.775; 71 "
            "squares turn beyond a degree, 5.82 to 29.30 degrees. So Tomáš Kodaj is "
            "the packing’s finder and JoeGun its improver, as the issue asks."
        ),
        third_route=REVIEW_1001,
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-343": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#1099](https://github.com/jlevy/squares/issues/1099)",
        producer_route=True,
        ai=(
            "Özden directed the work of Claude agents, "
            "who searched, checked and filed the report."
        ),
        routes=(
            "The source used the project’s rational promotion and verifier. "
            "The maintained replay used GMP arithmetic for both exact routes. "
            "The independent review read the original rational corners with its own parser."
        ),
        lineage=(
            "The source identifies Tomáš Kodaj’s packing as improved by JoeGun (T-308) "
            "as the seed, then perturbs and anneals it before refining it with Evan Daniel’s "
            "ALM+SLP quench. The exact side is about 0.001639293 below T-308 contracted to "
            "first contact, an improvement under option D. It is about 0.000674848 below "
            "the separate, earlier certificate in #1037, credited to Sergio Fernández Rubio "
            "(GeiserX) and Joost de Winter. The source’s smaller cited Kaggle side supplies "
            "no coordinates."
        ),
        third_route=(
            ", and a separately prompted review verified the exact corner geometry, "
            "all 1,056 wall inequalities and all 34,716 square pairs with integer projections"
        ),
        squares="its four rational corners",
    ),
    "T-346": Prose(
        author="Kaelan Yim",
        reported=(
            "in his repository [vitamoon/vitamoon]"
            "(https://github.com/vitamoon/vitamoon/tree/"
            "d8b657429a91d67d3f73ce006f116a3da8ffa328), on no issue"
        ),
        producer_route=False,
        ai=(
            "The certificate’s comment line calls the compaction AI-assisted and does not "
            "name the system."
        ),
        routes=(
            "The source names no checker for this certificate. The two maintained routes "
            "share parsing, half-angle conversion, exact rational arithmetic and separating "
            "axes, so they are not two independent methods; the review’s checker shares no "
            "code with either route or the source."
        ),
        lineage=(
            "The certificate’s comment line calls it an exact directional compaction after "
            "Tomáš Kodaj’s original coordinates, JoeGun’s packing and Doğa Özden’s T-343, "
            "this case’s house best packing before this adoption, with the earlier "
            "optimizer by Evan Daniel. Measured here and by the 2 December review, it is "
            "T-343’s arrangement translated: nearest centres pair the squares one to one "
            "under the identity, all 264 orientations are T-343’s exactly, 200 squares move "
            "by at most $1.19 \\times 10^{-10}$ and 64 loose squares move left or down by up "
            "to 0.25. T-343 contracts uniformly by $4.39 \\times 10^{-12}$ before squares 1 "
            "and 6 touch; this certificate’s gain is 1.1435 times that, "
            "$6.30 \\times 10^{-13}$ below T-343 shrunk until its squares first touch, so "
            "under the owner’s option D of 17 November 2026 it is a new result, not a "
            "restatement of the padding. Its own contraction margin is zero, since squares "
            "1 and 6 touch. So Tomáš Kodaj keeps the packing, as JoeGun improved it and "
            "Doğa Özden refined it, and Kaelan Yim is credited with the compaction."
        ),
        third_route=(
            ", and the 2 December review’s clean-room checker, frozen before the file was "
            "fetched and before any producer or repository verifier code was read, decided "
            "it again by separating axes in integers and by exact clipping in rationals "
            "over every square, wall and pair; its 43 controls, stated beforehand as rules, "
            "were each decided as stated"
        ),
        diversity="by a Claude agent",
    ),
    "T-347": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 209 with no public packing as a start or "
            "ancestor, $4.90 \\times 10^{-3}$ below T-174. Measured here and by the 6 December "
            "review, no symmetry pairs it one to one with T-174 (136 squares move beyond 0.1, "
            "126 turn beyond $1^\\circ$, zero shared tilt angles). The certificate is the "
            "source’s 80-digit KKT point dilated by $1 + 10^{-20}$; local-optimality "
            "diagnostics remain the source’s numerical evidence."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-348": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 229 with no public packing as a start or "
            "ancestor, $3.43 \\times 10^{-4}$ below T-225. Measured here and by the 6 December "
            "review, no symmetry pairs it one to one with T-225 (87 squares move beyond 0.1, "
            "74 turn beyond $1^\\circ$, zero shared tilt angles). The certificate is the "
            "source’s 80-digit KKT point dilated by $1 + 10^{-20}$; local-optimality "
            "diagnostics remain the source’s numerical evidence."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-349": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 234 with no public packing as a start or "
            "ancestor, $1.83 \\times 10^{-2}$ below T-101/T-155 and strictly below the "
            "catalogued conjectured optimum $(29 + \\sqrt{7})/2$ (proved in exact integer "
            "arithmetic by $(2 S_{234} - 29)^2 < 7$), so the conjecture is withdrawn. Measured "
            "here and by the 6 December review, no symmetry pairs it one to one with T-101 "
            "(111 squares move beyond 0.1, 113 turn beyond $1^\\circ$, zero shared tilt "
            "angles). The certificate is the source’s 80-digit KKT point dilated by "
            "$1 + 10^{-20}$; local-optimality diagnostics remain the source’s numerical "
            "evidence."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-350": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 240 with no public packing as a start or "
            "ancestor, $5.09 \\times 10^{-3}$ below T-174. Measured here and by the 6 December "
            "review, no symmetry pairs it one to one with T-174 (152 squares move beyond 0.1, "
            "130 turn beyond $1^\\circ$, zero shared tilt angles). The certificate is the "
            "source’s 80-digit KKT point dilated by $1 + 10^{-20}$; local-optimality "
            "diagnostics remain the source’s numerical evidence."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-351": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 261 with no public packing as a start or "
            "ancestor, $7.75 \\times 10^{-3}$ below T-174, and explicitly discloses that it is "
            "not a KKT point and not claimed to be a local minimum (squares 1 and 185 are open "
            "by $1.17 \\times 10^{-6}$); a finite packing certificate proves the upper bound "
            "without requiring local optimality. Measured here and by the 6 December review, "
            "no symmetry pairs it one to one with T-174 (130 squares move beyond 0.1, 122 "
            "turn beyond $1^\\circ$, zero shared tilt angles)."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-352": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a further arrangement at 271 continuing Francisco Couzo’s #561 "
            "(T-161), itself continuing Nate Chaoweeraprasit’s #500 SQUISH packing (T-151), "
            "$7.71 \\times 10^{-6}$ below T-219 ($4.55 \\times 10^{13}$ times T-219’s "
            "contraction margin $1.69 \\times 10^{-19}$, so not an option D restatement). "
            "Measured here and by the 6 December review, it pairs one to one with T-219 under "
            "a half turn, moving 5 squares beyond 0.1 (max 0.2757) and turning 34 beyond "
            "$1^\\circ$. So Evan Daniel keeps finder credit as a distinct local minimum, with "
            "Francisco Couzo and Nate Chaoweeraprasit kept in the start-credit chain (F7 of "
            "the review)."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-353": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 273 with no public packing as a start or "
            "ancestor, $5.81 \\times 10^{-3}$ below T-174. Measured here and by the 6 December "
            "review, no symmetry pairs it one to one with T-174 (178 squares move beyond 0.1, "
            "169 turn beyond $1^\\circ$, zero shared tilt angles). The certificate is the "
            "source’s 80-digit KKT point dilated by $1 + 10^{-20}$; local-optimality "
            "diagnostics remain the source’s numerical evidence."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-354": Prose(
        author="Evan Daniel",
        reported="on [jlevy/squares#1135](https://github.com/jlevy/squares/issues/1135)",
        producer_route=False,
        ai=(
            "Issue 1135 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the commit carries a Co-Authored-By "
            "trailer naming Claude."
        ),
        routes=(
            "The source’s two exact checkers (`verify_cert.py` and `verify_cert2.py`) share an "
            "author and format, and did not run here. Both maintained routes read the "
            "certificate through the `evand-cert` adapter whose line filter and corner "
            "construction are transcribed from Evan Daniel’s checkers. The 6 December review’s "
            "clean-room checker imports only Python’s standard library and shares no code with "
            "either maintained route or the source."
        ),
        lineage=(
            "The source reports a new rigid arrangement at 308 with no public packing as a "
            "start or ancestor, $1.60 \\times 10^{-3}$ below T-221 (issue 1135 printed "
            "17.997149121275 from its binary64 prior store rather than T-221’s exact 12-place "
            "ceiling 17.997149121271, minor finding F3 of the 6 December review). Measured "
            "here and by the review, no symmetry pairs it one to one with T-221 (190 squares "
            "move beyond 0.1, 178 turn beyond $1^\\circ$, zero shared tilt angles), and the "
            "author’s regularized view is coordinate- and orientation-identical to the "
            "primary certificate."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker decided every square, wall and "
            "pair with no distance filter and no tolerance by both separating axes and exact "
            "Sutherland–Hodgman clipping in `fractions.Fraction`, with seven pre-declared "
            "sharp and gross controls all matching their expected verdicts"
        ),
        diversity="by a Gemini agent, a distinct system family from the producer’s",
    ),
    "T-355": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1127](https://github.com/jlevy/squares/issues/1127) (Part 2), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "f077f8770257bf3c6e0a313f656aefa1449df6e9/attachments)"
        ),
        producer_route=True,
        ai=(
            "Issue 1127 discloses OpenAI GPT-6.2 Astra assistance under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, reproduces the "
            "`packing-witness verify` GMP run recorded in the archive’s "
            "`squaremath-verification.json`, while the archive also encloses Evan Daniel’s "
            "two standalone checkers (`verify_cert.py` and `verify_cert2.py`), which were "
            "not run here. The two maintained routes share certificate parsing, half-angle "
            "conversion, exact rational arithmetic and separating axes, so they are not "
            "two independent methods; the 6 December review’s clean-room checker shares no "
            "code with either route or the source."
        ),
        lineage=(
            "The archive’s `README.md` traces the starting decimal coordinates "
            "($16.772168302260267\\ldots$, already at the 12-place ceiling "
            "$16.772168302261$, about $8.11 \\times 10^{-14}$ above this certificate) "
            "through `prvsiyan/squares-verified-best-of-1105` v51 and `goodpjw2008`’s "
            "Hopper Records to `jazivxt`’s *Boxed In Sub*, refined with successive linear "
            "programs and Evan Daniel’s `exactsolve.py` (`--dps 85 --eps 1e-58`). Measured "
            "here and by the 6 December review, it is T-343’s arrangement re-optimized in "
            "both centres and angles: nearest centres pair the squares one to one under "
            "the identity, largest displacement $8.774 \\times 10^{-3}$, largest turn "
            "$0.6938^\\circ$, all 578 near-contact pairs of T-343 kept and 5 new contacts "
            "closed, with all 186 upright squares snapped to exact $t = 0$. The side is "
            "$2.780 \\times 10^{-9}$ below T-343 ($633.09$ times T-343’s contraction "
            "margin of $4.392 \\times 10^{-12}$, `within_margin: false`) and "
            "$2.775 \\times 10^{-9}$ below Kaelan Yim’s T-346 compaction (also adopted "
            "and superseded on 7 December 2026), so under the owner’s option D of "
            "17 November 2026 it is a new result. Its own contraction margin is "
            "$1.677 \\times 10^{-57}$ ($\\lambda^{\\ast} \\approx 1 - 10^{-58}$). The modified "
            "packing data carry CC BY-SA 4.0 rather than the root repository’s MIT "
            "licence. So Tomáš Kodaj keeps the packing, as JoeGun and Doğa Özden refined "
            "it, and Joost de Winter is credited with the further refinement and exact "
            "rational certificate."
        ),
        third_route=(
            ", and the 6 December review’s clean-room checker, written using only the "
            "Python standard library before any producer script or repository verifier was "
            "read, decided all 264 unit norms, all 1,056 wall inequalities and all "
            "34,716 pairs in exact rationals by separating axes and by Sutherland–Hodgman "
            "convex polygon clipping, confirmed `n264.yaml` identical to `n264.cert`, and "
            "passed all 12 self-tests and 10 certificate controls"
        ),
        diversity="by a Gemini agent, a distinct model family from OpenAI GPT-6.2 Astra",
    ),
    "T-390": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1198](https://github.com/jlevy/squares/issues/1198) "
            "(filed by GitHub account `JoostdeWinter641`; review finding F7), pinned at "
            "[JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7)"
        ),
        producer_route=True,
        ai=(
            "Issue 1198 and both folder READMEs disclose that the search, optimization, "
            "high-precision solution, rational certificates, repository files, checks and "
            "figures were produced with Claude Opus 5.5 (Anthropic) under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, reproduces the "
            "`packing-witness verify --rational-backend gmp` run reported on the issue; "
            "the two maintained routes share certificate parsing, exact rational arithmetic "
            "and separating axes with each other, while the 11 December review’s clean-room "
            "checker shares no code with either route or the source. The source’s own "
            "`verify_exact.py` and `check_area.py` were replayed in isolation during the "
            "review and both printed `OK`."
        ),
        lineage_at={
            298: (
                "The folder’s `README.md` describes a construction descending from T-333 "
                "(n = 299, itself after Asterios Panoras’s Kaggle compilation and notebooks "
                "by prvsiyan, areebbb, jazivxt and alexchilton) by mirroring one half across "
                "a diagonal, followed by local search, linear-program refinement and a "
                "340-digit contact-equation solve. Measured here and by the 11 December "
                "review, it is a new arrangement against T-101: no symmetry pairs nearest "
                "centres one to one, and the optimal assignment moves 202 of 298 squares "
                "beyond a tenth. The exact side is $1.294204 \\times 10^{-3}$ below T-101 "
                "($7.3 \\times 10^{15}$ times T-101’s contraction margin of "
                "$1.778 \\times 10^{-19}$, `within_margin: false`), with its own contraction "
                "margin $1.678 \\times 10^{-59}$ (binding pair 112 and 168). Cats and boxes’s "
                "side-only Kaggle entry $17.776880389376$ (28 October 2026) lies "
                "$7.08 \\times 10^{-11}$ above this side without coordinates. Both files are "
                "MIT licensed at the pin."
            ),
            264: (
                "The folder’s `README.md` describes a construction starting from an earlier "
                "stage of the 298-square packing (descending from T-333, n = 299) placed in "
                "a smaller container and mirrored across a diagonal, followed by local "
                "search, linear-program refinement and a 340-digit contact-equation solve. "
                "Measured here and by the 11 December review, it is a new arrangement "
                "against T-355, T-346, T-343, T-308 and T-370: no symmetry pairs nearest "
                "centres one to one, and the optimal assignment moves 95 of 264 squares "
                "beyond a tenth against T-355. The exact side is $1.879775 \\times 10^{-3}$ "
                "below T-355 ($1.1 \\times 10^{54}$ times T-355’s contraction margin of "
                "$1.677 \\times 10^{-57}$, `within_margin: false`), with its own contraction "
                "margin $1.577 \\times 10^{-59}$ (binding pair 12 and 44). Side-only Kaggle "
                "leaderboard entries are noted as context without coordinates "
                "($16.770288527750$ by Cats and boxes, $3.48 \\times 10^{-11}$ above; "
                "$16.768613161386$ by bbarclay6, $1.675 \\times 10^{-3}$ below). Both files "
                "are MIT licensed at the pin."
            ),
        },
        third_route=(
            ", and the 11 December review’s clean-room checker, written and frozen using "
            "only the Python 3.14 standard library before any source script or README was "
            "read, decided every unit-square norm, every wall inequality and every pair "
            "in exact `fractions.Fraction` arithmetic by both separating edge normals "
            "without distance filter and exact Sutherland–Hodgman convex polygon clipping, "
            "confirmed both JSON and YAML forms encode the exact same packing, and passed "
            "all 62 synthetic self-tests and all 90 pre-declared controls per count"
        ),
        diversity=(
            "by a Claude agent (lane r1198), of the same system family as the producer’s "
            "disclosed Claude Opus 5.5 assistance (finding F8), separated by clean-room "
            "code frozen before any source script was read"
        ),
    ),
    "T-398": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1214](https://github.com/jlevy/squares/issues/1214) "
            "(filed by `JoostdeWinter641`, confirmed by `JoostdeWinter` on "
            "13 December 2026), pinned at "
            "[JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "4336db053ee766f2c1e9a74cd157ffd6086234d4/n210)"
        ),
        producer_route=True,
        ai=(
            "For T-398, issue 1214 states that the optimization and verification were "
            "carried out by Joost de Winter with GPT-6.3 Astra (OpenAI)."
        ),
        routes=(
            "The first maintained route, `sqpack`’s rational witness verifier, reproduces "
            "the `packing-witness verify` run reported on the issue; the two maintained "
            "routes share certificate parsing, exact rational arithmetic and separating "
            "axes with each other, while the 12 December review’s clean-room checker "
            "shares no code with either route or the source. The source’s own "
            "`verify_cert.py`, `verify_cert2.py`, `compare.py`, `verify_export.py` and "
            "`freecheck.py` were replayed in isolation during the review and reproduced "
            "their retained logs."
        ),
        lineage_at={
            210: (
                "Per Joost de Winter’s provenance clarification of 13 December 2026 "
                "(`issuecomment-7681013145`), the construction is credited to `jazivxt` "
                "(Kaggle notebook `jazivxt/boxed-in-sub`) and `GeiserX` (Sergio Fernández "
                "Rubio) as in T-370 (Alex Chilton’s Kaggle compilation was an indirect "
                "route), with Joost de Winter refining and certifying the packing using "
                "Evan Daniel’s contact solver. Measured against T-370, it pairs one to "
                "one under the identity (44 squares move beyond $10^{-3}$, 1 beyond "
                "$10^{-1}$, max move $0.3258$, max turn $2.868^\\circ$; 26 near contacts "
                "gained and 1 lost in a tilted band). The exact side lies "
                "$2.977067 \\times 10^{-8}$ below T-370 ($1.989 \\times 10^{59}$ times "
                "T-370’s contraction margin, `within_margin: false`). MIT licensed."
            ),
        },
        third_route=(
            ", and the 12 December review’s clean-room checker (`r1214_check.py` over "
            "`r1198_exact.py`), written and frozen using only the Python 3.14 standard "
            "library before any program in `n210/` was read, decided every square, wall "
            "and all 21,945 pairs in exact `fractions.Fraction` arithmetic by both "
            "separating edge normals and exact Sutherland–Hodgman clipping, confirmed "
            "exact equality of `n210.cert` and `n-210.yaml`, and passed 136 synthetic "
            "self-tests and 102 pre-declared controls"
        ),
        diversity=(
            "by a Claude agent (lane r1214), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra (OpenAI) assistance (finding F9)"
        ),
    ),
    "T-399": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1218](https://github.com/jlevy/squares/issues/1218), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/blob/"
            "97eaa74bf7f18730136682ca3f39b1ca7aecb27d/attachments/upper-199.zip)"
        ),
        producer_route=True,
        ai=(
            "For T-399, issue 1218 and the author’s follow-up (`issuecomment-7668974791`) "
            "disclose GPT-6.3 Astra (OpenAI Codex) for optimization, certificate "
            "generation and verification, and Claude Opus 5.5 for commit preparation "
            "(finding F8)."
        ),
        routes=(
            "The first maintained route, `sqpack`’s rational witness verifier, reproduces "
            "the `packing-witness verify` run reported on the issue; the two maintained "
            "routes share certificate parsing, exact rational arithmetic and separating "
            "axes with each other, while the 13 December review’s clean-room checker "
            "shares no code with either route or the source. All source programs "
            "reproduced their retained logs in isolation."
        ),
        lineage_at={
            199: (
                "Measured against T-285, this is a new arrangement: no symmetry matches "
                "centres one to one, and the optimal assignment moves 66 squares beyond "
                "$0.1$ and reverses 27 tilted squares. In `issuecomment-7668974791`, the "
                "author documented the population search initialized from T-285 and "
                "`malyshevdanil`’s public Kaggle notebook (relattice breakthrough at "
                "trial 150905) and withdrew the automatic retention of T-285’s credits; "
                "credit therefore stands to Joost de Winter alone. The exact side lies "
                "$1.479978 \\times 10^{-3}$ below T-285 ($2.79 \\times 10^{-12}$ below "
                "the side-only Kaggle figure for team OigaZhDn, noted without "
                "coordinates). MIT licensed."
            ),
        },
        third_route=(
            ", and the 13 December review’s clean-room checker (`r1214_check.py` over "
            "`r1198_exact.py`), reused unchanged from the frozen standard-library kernel "
            "before any program in `upper-199/` was opened, decided every square, wall "
            "and all 19,701 pairs in exact `fractions.Fraction` arithmetic by both "
            "separating edge normals and exact Sutherland–Hodgman clipping, confirmed "
            "exact equality of `n199.cert` and `n-199.yaml`, and ran 161 synthetic "
            "self-tests and 108 controls"
        ),
        diversity=(
            "by a Claude agent (lane r1218), distinct from the producer’s GPT-6.3 Astra "
            "(OpenAI) optimization/verification while noting the Claude Opus 5.5 "
            "commit-preparation trailer (finding F8)"
        ),
    ),
    "T-400": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1223](https://github.com/jlevy/squares/issues/1223) "
            "(upper-bound registration requested in "
            "[issuecomment-7668847129]"
            "(https://github.com/jlevy/squares/issues/1223#issuecomment-7668847129)), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/blob/"
            "97eaa74bf7f18730136682ca3f39b1ca7aecb27d/attachments/local-minima-22.zip)"
        ),
        producer_route=False,
        ai=(
            "For T-400, issue 1223 and its follow-up (`issuecomment-7668847129`) state "
            "that the search, proofs and programs were produced with GPT-6.3 Astra "
            "(OpenAI Codex) under Joost de Winter’s direction, and that Claude prepared "
            "the repository commits."
        ),
        routes=(
            "Both maintained exact routes independently certified the derived rational "
            "inner packing (`facts/n-261.yaml.gz`, matching `r1223-n261.cert`) across "
            "all 33,930 pairs with sharp controls at exact contact and $10^{-30}$ past "
            "contact; the 13 December review’s clean-room suite (`r1223_root.py`, "
            "`r1223_geometry.py`, `r1223_inner.py`) independently enclosed the algebraic "
            "root and built and decided the inner packing without running producer code."
        ),
        lineage_at={
            261: (
                "Derived from `main/algebraic/n261.json` in `local-minima-22.zip`, a "
                "refinement of Evan Daniel’s T-351 arrangement (from Joost de Winter’s "
                "earlier refinement of T-351). Measured one to one with T-351 under the "
                "identity (max centre move $3.248 \\times 10^{-5}$, max turn "
                "$0.00090^\\circ$, zero squares moved beyond $10^{-3}$). The exact side "
                "lies $1.812715 \\times 10^{-11}$ below T-351 ($1.087 \\times 10^{8}$ "
                "times T-351’s contraction margin, `within_margin: false`). MIT licensed."
            ),
        },
        third_route=(
            ", and the 13 December review’s clean-room exact and interval suite "
            "(`V-de-winter-1223-review-exact`) independently enclosed the algebraic "
            "contact solution by Krawczyk in rational intervals, verified every contact "
            "and non-contact pair, and built and decided the 60-place rational inner "
            "packing (`clearance 1e-30`) with Option D margin check against T-351"
        ),
        diversity=(
            "by a Claude agent (lane r1223), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra (OpenAI Codex) search and proofs "
            "(finding F13; Claude prepared upstream repository commits only)"
        ),
    ),
    "T-401": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1223](https://github.com/jlevy/squares/issues/1223) "
            "(upper-bound registration requested in "
            "[issuecomment-7668847129]"
            "(https://github.com/jlevy/squares/issues/1223#issuecomment-7668847129)), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/blob/"
            "97eaa74bf7f18730136682ca3f39b1ca7aecb27d/attachments/local-minima-22.zip)"
        ),
        producer_route=False,
        ai=(
            "For T-401, issue 1223 and its follow-up (`issuecomment-7668847129`) state "
            "that the search, proofs and programs were produced with GPT-6.3 Astra "
            "(OpenAI Codex) under Joost de Winter’s direction, and that Claude prepared "
            "the repository commits."
        ),
        routes=(
            "Both maintained exact routes independently certified the derived rational "
            "inner packing (`facts/n-303.yaml.gz`, matching `r1223-n303.cert`) across "
            "all 45,753 pairs with sharp controls at exact contact and $10^{-30}$ past "
            "contact; the 13 December review’s clean-room suite (`r1223_root.py`, "
            "`r1223_geometry.py`, `r1223_inner.py`) independently enclosed the algebraic "
            "root and built and decided the inner packing without running producer code."
        ),
        lineage_at={
            303: (
                "Derived from `main/algebraic/n303.json` in `local-minima-22.zip`, a "
                "refinement of Doğa Özden’s T-278 further arrangement of Evan Daniel’s "
                "T-272 fault-line packing (after Chris Deotte’s fault DP; numerical start "
                "from Alex Chilton’s public Kaggle notebook). Measured one to one with "
                "T-278 under the identity (max centre move $2.953 \\times 10^{-3}$, max "
                "turn $0.08287^\\circ$, 4 squares moved beyond $10^{-3}$). The exact side "
                "lies $3.481635 \\times 10^{-12}$ below T-278 ($1.0234$ times T-278’s "
                "contraction margin of $3.402014 \\times 10^{-12}$, `within_margin: "
                "false`). MIT licensed."
            ),
        },
        third_route=(
            ", and the 13 December review’s clean-room exact and interval suite "
            "(`V-de-winter-1223-review-exact`) independently enclosed the algebraic "
            "contact solution by Krawczyk in rational intervals, verified every contact "
            "and non-contact pair, and built and decided the 60-place rational inner "
            "packing (`clearance 1e-30`) with Option D margin check against T-278"
        ),
        diversity=(
            "by a Claude agent (lane r1223), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra (OpenAI Codex) search and proofs "
            "(finding F13; Claude prepared upstream repository commits only)"
        ),
    ),
    "T-404": Prose(
        author="Evan Daniel",
        reported=(
            "on [jlevy/squares#1243](https://github.com/jlevy/squares/issues/1243), "
            "pinned at [evand/square-packing]"
            "(https://github.com/evand/square-packing/tree/"
            "d9f827b14804c6d5a673d00d898c116389ceb789)"
        ),
        producer_route=False,
        ai=(
            "Issue 1243 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the 13 December 2026 commit "
            "carries a Co-Authored-By trailer naming Claude Fable 5.2 (Anthropic)."
        ),
        routes=(
            "Both maintained exact routes read the certificate through the `evand-cert` "
            "adapter whose line filter and corner construction are transcribed from Evan "
            "Daniel’s checkers (`verify_cert.py` and `verify_cert2.py`, replayed in "
            "isolation during the 14 December review). The 14 December review’s clean-room "
            "checker (`r1243_exact.py`) imports only Python’s standard library and shares "
            "no code with either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 155, $8.20 \\times 10^{-4}$ below "
            "T-197. Measured by `devtools.measure_identity`, no symmetry pairs it one to "
            "one with T-197 (33 squares move beyond 0.1, max move $0.952$, max turn "
            "$44.47^\\circ$, zero shared tilt angles), and `devtools.contraction_margin` "
            "reports `within_margin: false` ($6.33 \\times 10^{15}$ times T-197’s "
            "contraction margin). The certificate is the source’s 80-digit KKT point "
            "uniformly padded by $\\sim 10^{-20}$; local-optimality diagnostics remain "
            "the source’s numerical evidence. MIT licensed."
        ),
        third_route=(
            ", and the 14 December review’s clean-room checker (`r1243_exact.py`) decided "
            "every square, wall and all 11,935 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact Sutherland–Hodgman "
            "clipping (0 disagreements), with 22 synthetic self-tests and 120 subject "
            "controls across the batch"
        ),
        diversity=(
            "by a Gemini agent (lane r1243), a distinct AI system family from the "
            "producer’s disclosed Claude Code / Claude Fable 5.2 assistance (finding F9)"
        ),
    ),
    "T-405": Prose(
        author="Evan Daniel",
        reported=(
            "on [jlevy/squares#1243](https://github.com/jlevy/squares/issues/1243), "
            "pinned at [evand/square-packing]"
            "(https://github.com/evand/square-packing/tree/"
            "d9f827b14804c6d5a673d00d898c116389ceb789)"
        ),
        producer_route=False,
        ai=(
            "Issue 1243 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the 13 December 2026 commit "
            "carries a Co-Authored-By trailer naming Claude Fable 5.2 (Anthropic)."
        ),
        routes=(
            "Both maintained exact routes read the certificate through the `evand-cert` "
            "adapter whose line filter and corner construction are transcribed from Evan "
            "Daniel’s checkers (`verify_cert.py` and `verify_cert2.py`, replayed in "
            "isolation during the 14 December review). The 14 December review’s clean-room "
            "checker (`r1243_exact.py`) imports only Python’s standard library and shares "
            "no code with either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 206 (noting Francisco Couzo’s packing "
            "as the search start in provenance notes), $2.52 \\times 10^{-5}$ below T-174. "
            "Measured by `devtools.measure_identity`, no symmetry pairs it one to one "
            "with T-174 (37 squares move beyond 0.1, max move $0.875$, max turn "
            "$44.73^\\circ$, zero shared tilt angles), and `devtools.contraction_margin` "
            "reports `within_margin: false` against zero-margin T-174. Local-optimality "
            "diagnostics remain the source’s numerical evidence. MIT licensed."
        ),
        third_route=(
            ", and the 14 December review’s clean-room checker (`r1243_exact.py`) decided "
            "every square, wall and all 21,115 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact Sutherland–Hodgman "
            "clipping (0 disagreements), with 22 synthetic self-tests and 120 subject "
            "controls across the batch"
        ),
        diversity=(
            "by a Gemini agent (lane r1243), a distinct AI system family from the "
            "producer’s disclosed Claude Code / Claude Fable 5.2 assistance (finding F9)"
        ),
    ),
    "T-406": Prose(
        author="Evan Daniel",
        reported=(
            "on [jlevy/squares#1243](https://github.com/jlevy/squares/issues/1243), "
            "pinned at [evand/square-packing]"
            "(https://github.com/evand/square-packing/tree/"
            "d9f827b14804c6d5a673d00d898c116389ceb789)"
        ),
        producer_route=False,
        ai=(
            "Issue 1243 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the 13 December 2026 commit "
            "carries a Co-Authored-By trailer naming Claude Fable 5.2 (Anthropic)."
        ),
        routes=(
            "Both maintained exact routes read the certificate through the `evand-cert` "
            "adapter whose line filter and corner construction are transcribed from Evan "
            "Daniel’s checkers (`verify_cert.py` and `verify_cert2.py`, replayed in "
            "isolation during the 14 December review). The 14 December review’s clean-room "
            "checker (`r1243_exact.py`) imports only Python’s standard library and shares "
            "no code with either maintained route or the source."
        ),
        lineage=(
            "The source reports a from-scratch uneven-arm pinwheel arrangement at 271, "
            "$1.15 \\times 10^{-3}$ below T-352. Measured by `devtools.measure_identity`, "
            "no symmetry pairs it one to one with T-352 (173 squares move beyond 0.1, max "
            "move $1.101$, max turn $38.62^\\circ$, zero shared tilt angles), and "
            "`devtools.contraction_margin` reports `within_margin: false` "
            "($6.80 \\times 10^{15}$ times T-352’s contraction margin). Local-optimality "
            "diagnostics remain the source’s numerical evidence. MIT licensed."
        ),
        third_route=(
            ", and the 14 December review’s clean-room checker (`r1243_exact.py`) decided "
            "every square, wall and all 36,585 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact Sutherland–Hodgman "
            "clipping (0 disagreements), with 22 synthetic self-tests and 120 subject "
            "controls across the batch"
        ),
        diversity=(
            "by a Gemini agent (lane r1243), a distinct AI system family from the "
            "producer’s disclosed Claude Code / Claude Fable 5.2 assistance (finding F9)"
        ),
    ),
    "T-407": Prose(
        author="Evan Daniel",
        reported=(
            "on [jlevy/squares#1243](https://github.com/jlevy/squares/issues/1243), "
            "pinned at [evand/square-packing]"
            "(https://github.com/evand/square-packing/tree/"
            "d9f827b14804c6d5a673d00d898c116389ceb789)"
        ),
        producer_route=False,
        ai=(
            "Issue 1243 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the 13 December 2026 commit "
            "carries a Co-Authored-By trailer naming Claude Fable 5.2 (Anthropic)."
        ),
        routes=(
            "Both maintained exact routes read the certificate through the `evand-cert` "
            "adapter whose line filter and corner construction are transcribed from Evan "
            "Daniel’s checkers (`verify_cert.py` and `verify_cert2.py`, replayed in "
            "isolation during the 14 December review). The 14 December review’s clean-room "
            "checker (`r1243_exact.py`) imports only Python’s standard library and shares "
            "no code with either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 292 (noting Joost de Winter and "
            "Mishapolk’s packing as the search start in provenance notes), "
            "$9.62 \\times 10^{-4}$ below T-323. Measured by `devtools.measure_identity`, "
            "no symmetry pairs it one to one with T-323 (94 squares move beyond 0.1, max "
            "move $1.002$, max turn $43.57^\\circ$, zero shared tilt angles), and "
            "`devtools.contraction_margin` reports `within_margin: false` "
            "($1.37 \\times 10^{10}$ times T-323’s contraction margin). Local-optimality "
            "diagnostics remain the source’s numerical evidence. MIT licensed."
        ),
        third_route=(
            ", and the 14 December review’s clean-room checker (`r1243_exact.py`) decided "
            "every square, wall and all 42,486 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact Sutherland–Hodgman "
            "clipping (0 disagreements), with 22 synthetic self-tests and 120 subject "
            "controls across the batch"
        ),
        diversity=(
            "by a Gemini agent (lane r1243), a distinct AI system family from the "
            "producer’s disclosed Claude Code / Claude Fable 5.2 assistance (finding F9)"
        ),
    ),
    "T-408": Prose(
        author="Evan Daniel",
        reported=(
            "on [jlevy/squares#1243](https://github.com/jlevy/squares/issues/1243), "
            "pinned at [evand/square-packing]"
            "(https://github.com/evand/square-packing/tree/"
            "d9f827b14804c6d5a673d00d898c116389ceb789)"
        ),
        producer_route=False,
        ai=(
            "Issue 1243 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the 13 December 2026 commit "
            "carries a Co-Authored-By trailer naming Claude Fable 5.2 (Anthropic)."
        ),
        routes=(
            "Both maintained exact routes read the certificate through the `evand-cert` "
            "adapter whose line filter and corner construction are transcribed from Evan "
            "Daniel’s checkers (`verify_cert.py` and `verify_cert2.py`, replayed in "
            "isolation during the 14 December review). The 14 December review’s clean-room "
            "checker (`r1243_exact.py`) imports only Python’s standard library and shares "
            "no code with either maintained route or the source."
        ),
        lineage=(
            "The source reports a new arrangement at 306 (noting Francisco Couzo’s packing "
            "as the search start in provenance notes), $5.36 \\times 10^{-4}$ below T-174. "
            "Measured by `devtools.measure_identity`, no symmetry pairs it one to one "
            "with T-174 (57 squares move beyond 0.1, max move $0.854$, max turn "
            "$39.90^\\circ$, zero shared tilt angles), and `devtools.contraction_margin` "
            "reports `within_margin: false` against zero-margin T-174. Local-optimality "
            "diagnostics remain the source’s numerical evidence. MIT licensed."
        ),
        third_route=(
            ", and the 14 December review’s clean-room checker (`r1243_exact.py`) decided "
            "every square, wall and all 46,665 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact Sutherland–Hodgman "
            "clipping (0 disagreements), with 22 synthetic self-tests and 120 subject "
            "controls across the batch"
        ),
        diversity=(
            "by a Gemini agent (lane r1243), a distinct AI system family from the "
            "producer’s disclosed Claude Code / Claude Fable 5.2 assistance (finding F9)"
        ),
    ),
    "T-409": Prose(
        author="Evan Daniel",
        reported=(
            "on [jlevy/squares#1243](https://github.com/jlevy/squares/issues/1243), "
            "pinned at [evand/square-packing]"
            "(https://github.com/evand/square-packing/tree/"
            "d9f827b14804c6d5a673d00d898c116389ceb789)"
        ),
        producer_route=False,
        ai=(
            "Issue 1243 states that the search, checks and request were done with Claude "
            "(Claude Code) under Evan Daniel’s direction; the 13 December 2026 commit "
            "carries a Co-Authored-By trailer naming Claude Fable 5.2 (Anthropic)."
        ),
        routes=(
            "Both maintained exact routes read the certificate through the `evand-cert` "
            "adapter whose line filter and corner construction are transcribed from Evan "
            "Daniel’s checkers (`verify_cert.py` and `verify_cert2.py`, replayed in "
            "isolation during the 14 December review). The 14 December review’s clean-room "
            "checker (`r1243_exact.py`) imports only Python’s standard library and shares "
            "no code with either maintained route or the source."
        ),
        lineage=(
            "The source reports a from-scratch uneven-arm pinwheel arrangement at 308, "
            "$2.14 \\times 10^{-3}$ below T-354. Measured by `devtools.measure_identity`, "
            "no symmetry pairs it one to one with T-354 (114 squares move beyond 0.1, max "
            "move $0.996$, max turn $22.63^\\circ$, zero shared tilt angles), and "
            "`devtools.contraction_margin` reports `within_margin: false` "
            "($1.19 \\times 10^{16}$ times T-354’s contraction margin). Local-optimality "
            "diagnostics remain the source’s numerical evidence. MIT licensed."
        ),
        third_route=(
            ", and the 14 December review’s clean-room checker (`r1243_exact.py`) decided "
            "every square, wall and all 47,278 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact Sutherland–Hodgman "
            "clipping (0 disagreements), with 22 synthetic self-tests and 120 subject "
            "controls across the batch"
        ),
        diversity=(
            "by a Gemini agent (lane r1243), a distinct AI system family from the "
            "producer’s disclosed Claude Code / Claude Fable 5.2 assistance (finding F9)"
        ),
    ),
    "T-430": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1277](https://github.com/jlevy/squares/issues/1277), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "15f6f778e136d1398b9eceb394fc1aceb8857836/under325_dec16)"
        ),
        producer_route=False,
        ai=(
            "Issue 1277 states that GPT-6.3 Astra did the work under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "Both maintained exact routes read the retained Witness/v2 center-basis file "
            "directly without running any source program, and the 16 December review’s "
            "clean-room checker (`r1277_exact.py`) shares no code with either maintained "
            "route or the source."
        ),
        lineage=(
            "The source shifts the tilted band of de Winter’s earlier 127 packing "
            "(T-341, retaining earlier credits to Alex Chilton, Asterios Panoras, and "
            "Evan Daniel) and rebuilds its right end, lowering the side by "
            "$2.589 \\times 10^{-3}$. Measured by `devtools.measure_identity`, no "
            "symmetry pairs it one to one with T-341 (67 squares moved beyond 0.1, max "
            "move $1.054$, max turn $36.88^\\circ$, zero shared tilt angles), and "
            "`devtools.contraction_margin` reports `within_margin: false` "
            "($2.19 \\times 10^{16}$ times T-341’s contraction margin). MIT licensed."
        ),
        third_route=(
            ", and the 16 December review’s clean-room checker (`r1277_exact.py`) decided "
            "every square, wall and all 8,001 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact polygon clipping "
            "(0 disagreements), with 8 synthetic self-tests and 42 subject controls across "
            "the batch"
        ),
        diversity=(
            "by a Claude agent (lane r1277), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra assistance (finding F10)"
        ),
    ),
    "T-431": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1277](https://github.com/jlevy/squares/issues/1277), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "15f6f778e136d1398b9eceb394fc1aceb8857836/under325_dec16)"
        ),
        producer_route=False,
        ai=(
            "Issue 1277 states that GPT-6.3 Astra did the work under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "Both maintained exact routes read the retained Witness/v2 center-basis file "
            "directly without running any source program, and the 16 December review’s "
            "clean-room checker (`r1277_exact.py`) shares no code with either maintained "
            "route or the source."
        ),
        lineage=(
            "The source turns a block of 43 squares beside a column and lowers six "
            "upright squares, starting from the Tomáš Kodaj, JoeGun, Alex Chilton, and "
            "de Winter T-340 packing, lowering the side by $6.788 \\times 10^{-4}$. "
            "Measured by `devtools.measure_identity`, no symmetry pairs it one to one "
            "with T-340 (31 squares moved beyond 0.1, max move $0.960$, max turn "
            "$30.71^\\circ$, zero shared tilt angles), and `devtools.contraction_margin` "
            "reports `within_margin: false` (T-340’s house margin is zero). MIT licensed."
        ),
        third_route=(
            ", and the 16 December review’s clean-room checker (`r1277_exact.py`) decided "
            "every square, wall and all 26,796 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact polygon clipping "
            "(0 disagreements), with 8 synthetic self-tests and 42 subject controls across "
            "the batch"
        ),
        diversity=(
            "by a Claude agent (lane r1277), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra assistance (finding F10)"
        ),
    ),
    "T-432": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1277](https://github.com/jlevy/squares/issues/1277), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "15f6f778e136d1398b9eceb394fc1aceb8857836/under325_dec16)"
        ),
        producer_route=False,
        ai=(
            "Issue 1277 states that GPT-6.3 Astra did the work under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "Both maintained exact routes read the retained Witness/v2 center-basis file "
            "directly without running any source program, and the 16 December review’s "
            "clean-room checker (`r1277_exact.py`) shares no code with either maintained "
            "route or the source."
        ),
        lineage=(
            "The source builds a new $6 \\times 6$ pinwheel core with two further "
            "contact changes, inspired by Evan Daniel’s uneven pinwheels (#1243 / T-406, "
            "#958), lowering the side by $2.284 \\times 10^{-3}$. Measured by "
            "`devtools.measure_identity`, no symmetry pairs it one to one with T-406 "
            "(58 squares moved beyond 0.1, max move $1.168$, max turn $25.64^\\circ$, "
            "zero shared tilt angles), and `devtools.contraction_margin` reports "
            "`within_margin: false` ($1.35 \\times 10^{16}$ times T-406’s contraction "
            "margin). MIT licensed."
        ),
        third_route=(
            ", and the 16 December review’s clean-room checker (`r1277_exact.py`) decided "
            "every square, wall and all 36,585 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact polygon clipping "
            "(0 disagreements), with 8 synthetic self-tests and 42 subject controls across "
            "the batch"
        ),
        diversity=(
            "by a Claude agent (lane r1277), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra assistance (finding F10)"
        ),
    ),
    "T-433": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1277](https://github.com/jlevy/squares/issues/1277), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "15f6f778e136d1398b9eceb394fc1aceb8857836/under325_dec16)"
        ),
        producer_route=False,
        ai=(
            "Issue 1277 states that GPT-6.3 Astra did the work under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "Both maintained exact routes read the retained Witness/v2 center-basis file "
            "directly without running any source program, and the 16 December review’s "
            "clean-room checker (`r1277_exact.py`) shares no code with either maintained "
            "route or the source."
        ),
        lineage=(
            "The source refines Evan Daniel’s T-408 arrangement (#1243, from a search "
            "started from Francisco Couzo’s packing) by adjusting two angles before a "
            "global refit, lowering the side by $6.711 \\times 10^{-8}$. Measured by "
            "`devtools.measure_identity`, it pairs one to one with T-408 (zero squares "
            "moved beyond 0.01, max move $0.00827$, max turn $0.538^\\circ$, 13 shared "
            "tilt angles), and `devtools.contraction_margin` reports `within_margin: "
            "false` ($3.74 \\times 10^{11}$ times T-408’s contraction margin), so under "
            "Option D it is a valid new refinement credited to Evan Daniel, improved by "
            "Joost de Winter. MIT licensed."
        ),
        third_route=(
            ", and the 16 December review’s clean-room checker (`r1277_exact.py`) decided "
            "every square, wall and all 46,665 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact polygon clipping "
            "(0 disagreements), with 8 synthetic self-tests and 42 subject controls across "
            "the batch"
        ),
        diversity=(
            "by a Claude agent (lane r1277), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra assistance (finding F10)"
        ),
    ),
    "T-434": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1277](https://github.com/jlevy/squares/issues/1277), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "15f6f778e136d1398b9eceb394fc1aceb8857836/under325_dec16)"
        ),
        producer_route=False,
        ai=(
            "Issue 1277 states that GPT-6.3 Astra did the work under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "Both maintained exact routes read the retained Witness/v2 center-basis file "
            "directly without running any source program, and the 16 December review’s "
            "clean-room checker (`r1277_exact.py`) shares no code with either maintained "
            "route or the source."
        ),
        lineage=(
            "The source constructs a $7 \\times 7$ pinwheel with uneven arms informed by "
            "Evan Daniel’s T-409 pinwheel (#1243) with two contact changes, lowering the "
            "side by $1.669 \\times 10^{-4}$. Measured by `devtools.measure_identity`, "
            "nearest centres pair one to one with T-409 (10 squares moved beyond 0.1, "
            "max move $0.193$, 119 squares turned beyond $1^\\circ$, max turn "
            "$19.14^\\circ$, zero shared tilt angles), and `devtools.contraction_margin` "
            "reports `within_margin: false` ($9.28 \\times 10^{14}$ times T-409’s "
            "contraction margin), recorded as a further arrangement credited to Evan "
            "Daniel, improved by Joost de Winter. MIT licensed."
        ),
        third_route=(
            ", and the 16 December review’s clean-room checker (`r1277_exact.py`) decided "
            "every square, wall and all 47,278 pairs in exact `fractions.Fraction` "
            "arithmetic by both separating edge normals and exact polygon clipping "
            "(0 disagreements), with 8 synthetic self-tests and 42 subject controls across "
            "the batch"
        ),
        diversity=(
            "by a Claude agent (lane r1277), a distinct AI system family from the "
            "producer’s disclosed GPT-6.3 Astra assistance (finding F10)"
        ),
    ),
    "T-435": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1326](https://github.com/jlevy/squares/issues/1326), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "d5f316a44efd4cda2cb4bc5ca0c287c1457686ee/n211)"
        ),
        producer_route=True,
        ai=(
            "Issue 1326 states that GPT-6.3 Astra did the work under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, reproduces the "
            "project-verifier check noted on issue 1326; the independent rational corner "
            "checker (`devtools.check_rational_witness_independent`) shares no geometry "
            "or verification code with `sqpack` or the source, and the 19 December "
            "Stage 4 review also decided both `n211-basis.yaml` and `n211-corners.yaml` "
            "with a clean-room GMP separating-axis checker and confirmed exact ordered "
            "equality with `n211.pin`."
        ),
        lineage=(
            "The source builds a new asymmetric pinwheel (a tilted $4 \\times 4$ centre "
            "meeting two long arms of 23 squares and two short arms of 12 squares, all "
            "86 tilted squares tilted in the same sense, with 125 axis-aligned corner "
            "squares), inspired by Evan Daniel’s $n = 157, 308$ pinwheels and #1278, "
            "lowering the side by $2.799 \\times 10^{-4}$ below T-188. Measured by "
            "`devtools.measure_identity`, no symmetry pairs it one to one with T-188 "
            "(130 squares moved beyond 0.1, max move $1.119$, max turn $31.55^\\circ$, "
            "zero shared tilt angles), and `devtools.contraction_margin` reports "
            "`within_margin: false` ($1.87 \\times 10^{15}$ times T-188’s contraction "
            "margin). MIT licensed."
        ),
        third_route=(
            ", and the 19 December Stage 4 review’s clean-room GMP separating-axis "
            "checker decided all 22,155 pairs on both `n211-basis.yaml` and "
            "`n211-corners.yaml` with 10/10 tamper controls refused"
        ),
        diversity="by a Stage 4 review sweep distinct from the producer’s GPT-6.3 Astra run",
    ),
    "T-460": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1372](https://github.com/jlevy/squares/issues/1372), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "c2621e8b51b328610b5322ca800105b0b1b5cdc6/n110)"
        ),
        producer_route=True,
        ai=(
            "Issue 1372 states that Claude Opus 5.6 did the work under Joost de Winter’s "
            "direction."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, reproduces the "
            "`packing-witness verify` check noted on issue 1372; the independent rational "
            "corner checker (`devtools.check_rational_witness_independent`) shares no "
            "geometry or verification code with `sqpack` or the source, and the 23 "
            "December Stage 4 review’s clean-room verifier (`r1318_exact.py`) also "
            "decided both `n110.yaml` and `n110.pin` with exact agreement."
        ),
        lineage=(
            "The source builds a new bent-band arrangement (46 tilted squares along two "
            "walls and 64 upright squares, seeded by removing two layers in each "
            "direction from the public 156-square packing found by Doğa Özden and "
            "improved by Mishapolk), lowering the side by $2.217 \\times 10^{-3}$ below "
            "T-174 (noting an earlier non-public Kaggle leaderboard score by `bbarclay6`). "
            "Measured by `devtools.measure_identity`, no symmetry pairs it one to one with "
            "T-174 (33 squares moved beyond 0.1, max move $0.870$, max turn $40.46^\\circ$, "
            "zero shared tilt angles), and `devtools.contraction_margin` reports "
            "`within_margin: false` (T-174’s house margin is zero). MIT licensed."
        ),
        third_route=(
            ", and the 23 December Stage 4 review’s clean-room checker (`r1318_exact.py`) "
            "decided all 5,995 pairs on both `n110.yaml` and `n110.pin` by separating "
            "axes and exact polygon clipping (0 disagreements) with 5/5 controls as expected"
        ),
        diversity=(
            "by a Claude agent (lane-rub), sharing a system family with the producer’s "
            "disclosed Claude Opus 5.6 assistance (finding F11)"
        ),
        retained="the exact fact derived from it",
    ),
    "T-532": Prose(
        author="Ender Bailey",
        reported=(
            "on [jlevy/squares#1467](https://github.com/jlevy/squares/issues/1467), "
            "pinned at [ender-bailey/square-packing-results]"
            "(https://github.com/ender-bailey/square-packing-results/tree/"
            "50b18cdae2e1aac9221c0ec362d213eafeb172c5/n072)"
        ),
        producer_route=True,
        ai=(
            "Issue 1467’s AI assistance paragraph reads: “Claude Opus 5.6 (Anthropic) did "
            "the search, the checks and this text, in a project of Ender Bailey. De "
            "Winter’s search for the 90 used GPT-6.1 Sol Max and Claude Fable 5.2.”"
        ),
        routes=(
            "The issue reports that the independent rational corner checker accepts the "
            "source’s witness, which it does here too. Both maintained routes read the same "
            "exact rational certificate and share rational arithmetic and the "
            "separating-axis method; the 27 December Stage 4 review’s clean-room verifier "
            "(`r1318_exact.py`) shares no code with either route or the source."
        ),
        lineage=(
            "The source says it made the packing by shrinking Joost de Winter’s packing of "
            "90 squares (T-338), which improves jazivxt’s (T-303), built from a crop of de "
            "Winter’s packing of 157 squares. Against the grid, measured by "
            "`devtools.measure_identity`, no symmetry pairs the two one to one (45 squares "
            "moved beyond 0.1), 32 squares are tilted by 23.50 to 29.59 degrees, all one "
            "way, and one is turned by under $10^{-3}$ degrees; `devtools.contraction_margin` "
            "reports `within_margin: false`. Against T-338’s 90, the review’s retained "
            "cross-count programs find 64 of the 72 squares, and 27 of the 32 tilted ones, "
            "within 0.1 of a square of the 90 under one reflection of the box, against 44 "
            "and none for the grid. Whether that makes it a new arrangement or one derived "
            "from the 90 is not decided here. The credit stays as registered: Ender Bailey, "
            "after Joost de Winter and jazivxt. MIT licensed."
        ),
        third_route=(
            ", and the 27 December Stage 4 review’s clean-room verifier (`r1318_exact.py`) "
            "decided all 2,556 pairs on the certificate’s integer pin form and on the "
            "source’s witness by separating axes and exact polygon clipping (0 "
            "disagreements), with 9/9 controls as expected"
        ),
        diversity=(
            "by a Claude agent (lane-v-1227), sharing a system family with the AI "
            "assistance the producer discloses (finding F12)"
        ),
    ),
    "T-533": Prose(
        author="Joshua Levy",
        reported="in this project’s intake pass of 27 December 2026 (think-vaoh)",
        producer_route=True,
        ai=(
            "A Claude agent of the pass (lane-y-1227) ran Evan Daniel’s vendored solver and "
            "regularizer on T-532’s witness, and another (lane-ac-1227) replayed the "
            "retained certificate."
        ),
        routes=(
            "The producing run used these project checkers, and a separate replay checked "
            "the retained certificate again on both of them."
        ),
        confirmation="reproduced with the producer’s code",
        lineage=(
            "The input was Ender Bailey’s T-532 packing, which the source says he made by "
            "shrinking Joost de Winter’s packing of 90 squares (T-338), which improves "
            "jazivxt’s (T-303). Evan Daniel’s solver took T-532’s witness to a KKT local "
            "minimum, as the run’s report records it, and his regularizer’s view at that "
            "side is this certificate, one to one with T-532 under the identity with two "
            "squares moved beyond 0.001. The new side is about 3.684e-14 below T-532, far "
            "beyond its 6.281e-40 contraction margin, so it is new under option D "
            "(think-b0w5)."
        ),
        third_route=(
            ", and the 27 December stage 4 review’s clean-room programs decided it again by "
            "two exact methods of their own over every wall and all 2,556 pairs, with its "
            "eight controls as planned"
        ),
        retained="the rational half-angle certificate",
    ),
    "T-574": Prose(
        author="Joost de Winter",
        reported=(
            "on [jlevy/squares#1449](https://github.com/jlevy/squares/issues/1449), "
            "pinned at [JoostdeWinter/square-packing]"
            "(https://github.com/JoostdeWinter/square-packing/tree/"
            "4d6eee8452be668e85e58aa1da9be3ebe4be094e/n295_dec25)"
        ),
        producer_route=True,
        ai=(
            "Issue 1449 discloses Claude Opus 5.6 assistance under Joost de Winter’s "
            "direction in finding and checking the exact Q(sqrt(2)) packing."
        ),
        routes=(
            "Decided here on `sqpack.witness.exact_verify` over Q(sqrt(2)) across all "
            "43,365 pairs with two gross controls refused, and independently confirmed on "
            "`devtools.check_algebraic_witness_independent` (1,206 pairs decided exactly, "
            "42,159 separated by sweep) plus the audited 37-line source checker "
            "`n295_dec25/verify.py`, with 3/3 planted negative controls refused on both "
            "maintained routes."
        ),
        lineage=(
            "Exact Q(sqrt(2)) packing of 139 axis-parallel and 156 45-degree-tilted unit "
            "squares with side (17 + 13*sqrt(2))/2 = 17.6923881554251178… (minimal "
            "polynomial 4s^2 - 68s - 49 = 0), beating standing T-370 (17.6980429293570371) "
            "by 5.654774e-3. The source notes an earlier unverified Kaggle per-puzzle "
            "leaderboard score at 17.692388155425 with no public coordinates and claims "
            "feasibility only (no priority or optimality claim). MIT licensed."
        ),
        retained="the exact algebraic fact derived from it",
    ),
    "T-575": Prose(
        author="Jeoffrey Dewever (Nevska)",
        reported=(
            "on [jlevy/squares#1443](https://github.com/jlevy/squares/issues/1443), "
            "submitted by Joost de Winter from Nevska-Seven-Refined.zip (upstream "
            "Kaggle dataset nevska/squares-in-squares-explorer-files v22, CC BY 4.0)"
        ),
        producer_route=False,
        ai=(
            "The n = 304 packing comes directly from Nevska’s (Jeoffrey Dewever’s) public "
            "Kaggle dataset; Joost de Winter packaged and submitted the archive."
        ),
        routes=(
            "Decided here on `sqpack.witness.exact_verify` with `rational_backend='gmp'` "
            "(gmpy2 2.3.1, all three standard controls passing) and independently verified "
            "on clean-room `r1318_exact.py --pin` (all 46,056 unordered pairs, 0 Method "
            "A/B disagreements, 13/13 self-tests passing)."
        ),
        lineage=(
            "Exact 60-digit rational packing of 304 unit squares at side "
            "17.9180054728258519… (12-place ceiling 17.918005472826), beating standing "
            "T-369 (17.92094409334024207) by 2.938621e-3. Option-D `contraction_margin` "
            "and `measure_identity` (`option-d-n304.json`) confirm T-369 is at exact "
            "contact (`lambda_star = 1`, `margin = 0`) and T-575 is a distinct arrangement "
            "(`nearest_centre.one_to_one = false`, largest move 0.920949, 48 tilts reversed "
            "beyond 1 degree). CC BY 4.0 licensed."
        ),
        third_route=(
            ", and the 27 December Stage 4 review’s clean-room verifier (`r1318_exact.py`) "
            "decided all 46,056 pairs on `n304.pin` by separating axes and exact polygon "
            "clipping (0 disagreements)"
        ),
        retained="the exact fact derived from it",
    ),
    "T-309": Prose(
        author="JoeGun",
        reported="on [jlevy/squares#1001](https://github.com/jlevy/squares/issues/1001)",
        producer_route=True,
        ai=(
            "Issue 1001 says AI agents wrote and ran the search code, the checker and "
            "the filing, and that JoeGun directed the work."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the "
            "`packing-witness verify` the source ran, from the package whose "
            "`packing-witness promote` made the exact coordinates and ran that "
            "verifier on them, so on that route the replay is reproduced with the "
            "producer’s code; the independent rational corner checker shares no "
            "verification code with it, and the maintained routes’ independent "
            "re-implementation rests on it. Neither is the source’s own `check.py`, "
            "which was not run here."
        ),
        lineage=(
            "The issue says the packing is Tomáš Kodaj’s public Kaggle packing, from "
            "his notebook squares-in-squares-22-1636, improved further by two quench "
            "runs with Evan Daniel’s code and then a fault-line DP of JoeGun’s own, "
            "so that JoeGun’s part of the gain is 5.358e-4 and the rest Kodaj’s; "
            "Kodaj’s notebook was not reachable here, so that lineage is the issue’s. "
            "Against T-174’s packing, PingYou Ltd’s tighter certificate of Francisco "
            "Couzo’s refinement of Nate Chaoweeraprasit’s SQUISH Mondrian packing and "
            "this case’s house best packing before this adoption, it is a new "
            "arrangement: no symmetry pairs nearest centres one to one, and the "
            "optimal assignment moves 113 squares beyond a tenth, at most 1.092; 92 "
            "squares turn beyond a degree, 1.64 to 33.44 degrees. So Tomáš Kodaj is "
            "the packing’s finder and JoeGun its improver, as the issue asks."
        ),
        third_route=REVIEW_1001,
        diversity="by a Claude agent, a system family whose code made the coordinates",
        squares="its four rational corners",
    ),
    "T-314": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the certificate a refinement of Roberto Ono’s packing (T-302), "
            "this case’s house best packing before this adoption. Measured, no symmetry "
            "pairs it one to one with T-302’s packing by nearest centres, and the optimal "
            "assignment moves 8 squares beyond a tenth, at most 0.648: a further "
            "arrangement of Ono’s packing, its gain 1.16 times T-302’s own "
            "uniform-contraction margin. So Roberto Ono is the packing’s finder and "
            "Mykhailo Polkovskyi its improver."
        ),
        third_route=REVIEW_1009,
    ),
    "T-334": Prose(
        author="Doğa Özden",
        reported="on [jlevy/squares#1038](https://github.com/jlevy/squares/issues/1038)",
        producer_route=True,
        ai=(
            "Issue 1038 says Doğa Özden’s lab converted and checked the packing with OpenAI "
            "Codex, that the Kaggle notebook it comes from credits ChatGPT and Codex, and that "
            "his AI agent, which uses the account kenaznia-doga, prepared and posted the issue "
            "and the repository on his behalf."
        ),
        routes=(
            "The first route, `sqpack`’s rational witness verifier, is the `packing-witness "
            "verify` the source ran, so on that route the replay is reproduced with the "
            "producer’s code; the independent rational corner checker shares no verification "
            "code with it, and the review’s checker shares no code with either route or the "
            "source."
        ),
        lineage=(
            "Issue 1038 names jazivxt’s Kaggle notebook Boxed In Sub as the public source. "
            "The Boxed In v63 compilation lists no finder at 228. Doğa Özden’s lab "
            "converted the coordinates to exact rationals and applied a uniform clearance "
            "factor 4.56 × 10⁻¹⁵ above one. Nearest centres pair the certificate one to "
            "one with Roberto Ono’s T-301. The optimal assignment moves five squares "
            "more than a tenth, at most 0.238. The gain is 1.2298 times T-301’s "
            "contraction margin, so the bound is a new result under Option D. The "
            "records leave the finder, publication order and any derivation between "
            "the two public packings unresolved. Özden authors the exact certificate."
        ),
        third_route=REVIEW_1038,
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-335": Prose(
        author="Samanyu-dev",
        reported=(
            "in the [public Kaggle submission]"
            "(https://github.com/Samanyu-dev/squares_in_squares/blob/"
            "53551d77513a9f5c180a731f291baf7eda7c3009/best_fit_101_500.csv)"
        ),
        producer_route=False,
        ai="",
        routes=(
            "The source publishes numerical rows. This repository’s rational derivation "
            "and maintained exact checks are separate from that source; the independent "
            "corners run is bound to the same canonical fact."
        ),
        lineage=(
            "The source gives binary64 centres and radian angles. This repository derives "
            "rational rotations by outward interval arithmetic, translates the minimum "
            "corner coordinates to zero and takes the exact larger span of the original "
            "poses. The owner credits Samanyu-dev as finder. De Winter’s later "
            "certificate from Kodaj’s rows remains a separate unregistered Option D "
            "restatement, with source credit de Winter after Kodaj, Samanyu-dev."
        ),
        third_route=(
            ", and a separate run of the review’s independently implemented corners checker "
            "accepted the exact corners copy of this canonical fact, all 109 squares and "
            "5,886 pairs, with its own fact digest and receipt"
        ),
        retained="the derived rational fact",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-336": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1052](https://github.com/jlevy/squares/issues/1052)",
        producer_route=False,
        ai=(
            "The folder’s README and registration text name OpenAI Codex for the search, "
            "optimization and rational certificate; the issue names GPT 6.2 Astra. Both "
            "credit Anthropic Claude for the repository files, checks and figure, under "
            "Joost de Winter’s direction."
        ),
        routes=(
            "The maintained routes share parsing, half-angle conversion, Fraction "
            "arithmetic and separating axes, so they are not two independent methods. "
            "The independent re-implementation rests on the accepted review’s checker, "
            "which shares no verification code with either maintained route or the "
            "source. The source’s own checkers were not run here. The review accepted a "
            "metadata-only reading copy of the corner serialization while retaining "
            "the original."
        ),
        lineage=(
            "The source reports starting from Alex Chilton’s public compilation of "
            "Tomáš Kodaj’s arrangement as JoeGun improved it by quenches with Evan "
            "Daniel’s code and a fault-line step. The review compares the certificate "
            "with this project’s retained T-309 as a separate comparator: all 305 "
            "squares pair one to one, the largest displacement is 0.0832, no square "
            "moves beyond a tenth and no tilt reverses. The source’s 0.178 maximum "
            "compares with the project’s regularized drawing instead. The exact side "
            "is 6.520727e-6 below T-309 shrunk to first contact, so the bound is a new "
            "result under Option D. Kodaj keeps the construction credit, JoeGun the "
            "earlier improvement, and de Winter is credited as further improver and "
            "certificate author. Shadoks’s leaderboard value supplies no coordinates "
            "and remains context.\n\n"
            "At T-336’s exact side, the "
            "[same-side follow-up](../resources/web/"
            "de-winter-n305-1052-followup-2026-11-20/README.md) establishes that at most "
            "31 of the 36 specified near-axis squares can be snapped upright with all "
            "centers fixed. If each center coordinate may change by up to "
            "$2\\times10^{-11}$, [nine moved centers](../resources/web/"
            "de-winter-n305-1052-followup-2026-11-20/minimum-moved-centers/README.md) "
            "are necessary and sufficient to snap all 36. These conclusions fix the "
            "other directions as specified in the follow-up. The minimum holds in both "
            "cases for square 43, kept at its original direction or also snapped upright."
        ),
        third_route=(
            ", and the 20 November review’s independently implemented checker decided "
            "all 305 squares, walls and 46,360 pairs by integer separating axes and "
            "exact polygon clipping in GMP rationals; its 51 predeclared controls "
            "returned their stated outcomes"
        ),
        diversity="by a Claude agent",
        retained="the unmodified primary exact JSON and its original corner serialization",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-339": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#959](https://github.com/jlevy/squares/issues/959"
        "#issuecomment-7050119161)",
        producer_route=False,
        ai=(
            "Joost de Winter disclosed OpenAI assistance with the algebraic reconstruction "
            "and certificate. A separately prompted Codex agent wrote the independent "
            "reader and arithmetic and froze them before reading project verifiers or prior "
            "outputs. The review discloses the shared system family."
        ),
        lineage=(
            "The source credits Doğa Özden’s construction after Ryan Xu’s 70-square packing "
            "and Evan Daniel’s refinement. De Winter supplies the algebraic certificate. "
            "The retained exact comparison gives S179 = L70 + 5 = L207 − 1 and puts the side "
            "about 7.94e-14 below T-294 at first contact. The reported GeiserX starting file "
            "at its stated hash remains missing. Historical identity and pose identity "
            "with T-294 remain unresolved."
        ),
        third_route=False,
        confirmation="independently re-implemented",
        diversity="by a separate Codex agent, with disclosed OpenAI system-family overlap",
        retained="the original mathematical attachment and its exact derived field fact",
        field_squares="its centre and an orthonormal pair of unit edge vectors",
        field_routes=(
            "The maintained exact separating-axis verifier accepted the full packing "
            "and refused both gross controls, with 15,931 pairs in each native job. The "
            "separate exact checker reconstructed the field, verified all 716 wall "
            "inequalities and all pair separations, and passed nine predeclared controls. "
            "It uses the same separating-axis mathematics and independently written "
            "reader and arithmetic code."
        ),
    ),
    "T-337": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1040](https://github.com/jlevy/squares/issues/1040)",
        producer_route=False,
        ai="The certificate bundle acknowledges OpenAI Codex.",
        routes=(
            "The maintained routes share the rational arithmetic and source adapter. "
            "The independent review read both original encodings with a separate exact "
            "checker and proved their geometric agreement."
        ),
        lineage=(
            "Sergio Fernández Rubio (GeiserX) joined tilted bands from his own 292- and "
            "445-square packings. De Winter refined the coordinates and supplied this "
            "certificate. No box symmetry pairs the nearest centres with T-193 one to "
            "one. The exact side is about 0.001361706268 below T-193 and about "
            "1.08266561e-13 below the verified first-contact contraction of GeiserX’s "
            "public coordinates. Option D admits the refinement. The Nevska leaderboard "
            "entry gives only a side and supplies no geometry for comparison."
        ),
        third_route=(
            ", and the 21 November review checked all 33,411 pairs in each submitted "
            "encoding with independently implemented exact separating axes; its 16 "
            "controls returned 28 stated outcomes"
        ),
        retained="the original centre-and-half-angle JSON and corner witness",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-315": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the certificate a refinement of the registered arrangement "
            "(T-287), whose credit it leaves with the standing authors. Measured, nearest "
            "centres pair it one to one with T-287’s packing, no square moving by more than "
            "1.44e-5; the gain is 1.0709 times T-287’s own uniform-contraction margin, "
            "$1.71 \\times 10^{-13}$ below T-287 shrunk until its squares first touch, so "
            "under the owner’s option D of 17 November 2026 it is a new result, not a "
            "restatement of the padding. So Doğa Özden keeps the packing, and Mykhailo "
            "Polkovskyi is credited with the re-solve. "
            "The project’s own run of Evan Daniel’s regularizer on T-287’s packing reached a "
            "certified KKT point on 11 November 2026, held unregistered (think-xq4o) and "
            "retained on main with pull request 949; run on this certificate it reaches "
            "the same point exactly, 1.30e-19 above this side. "
            "Polkovskyi was the first to report and certify this packing, so by the owner’s "
            "decision of 18 November 2026 (think-frl5) the re-solve keeps its new-result "
            "status and his credit; the held point lies above this side and is not registered."
        ),
        third_route=REVIEW_1009,
    ),
    "T-316": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the certificate a refinement of the registered arrangement "
            "(T-288), whose credit it leaves with the standing authors. Measured, nearest "
            "centres pair it one to one with T-288’s packing, no square moving by more than "
            "1.43e-5; the gain is 1.0485 times T-288’s own uniform-contraction margin, "
            "$1.25 \\times 10^{-13}$ below T-288 shrunk until its squares first touch, so "
            "under the owner’s option D of 17 November 2026 it is a new result, not a "
            "restatement of the padding. So Doğa Özden keeps the packing, and Mykhailo "
            "Polkovskyi is credited with the re-solve. "
            "The project’s own run of Evan Daniel’s regularizer on T-288’s packing reached a "
            "certified KKT point on 11 November 2026, held unregistered (think-xq4o) and "
            "retained on main with pull request 949; run on this certificate it reaches "
            "the same point exactly, 1.39e-19 above this side. "
            "Polkovskyi was the first to report and certify this packing, so by the owner’s "
            "decision of 18 November 2026 (think-frl5) the re-solve keeps its new-result "
            "status and his credit; the held point lies above this side and is not registered."
        ),
        third_route=REVIEW_1009,
    ),
    "T-317": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the packing a new arrangement. Against T-174’s packing, "
            "PingYou Ltd’s refinement of Evan Daniel’s exact optimum of Francisco Couzo’s "
            "packing and this case’s house best packing before this adoption, it is one: no "
            "symmetry pairs nearest centres one to one, and the optimal assignment moves 61 "
            "squares beyond a tenth, at most 0.973. So Mykhailo Polkovskyi is its finder, "
            "as the issue asks."
        ),
        third_route=REVIEW_1009,
    ),
    "T-318": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the packing an improved packing after Evan Daniel’s (T-269). "
            "Measured, nearest centres pair it one to one with T-269’s packing; 39 squares "
            "move beyond 1e-3 and none beyond a tenth, at most 0.0397: a further "
            "arrangement of Daniel’s packing, its gain 665 times T-269’s own "
            "uniform-contraction margin. So Evan Daniel is the packing’s finder and "
            "Mykhailo Polkovskyi its improver, as the issue asks."
        ),
        third_route=REVIEW_1009,
    ),
    "T-319": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the packing a new arrangement and names no packing it started "
            "from. Against the case’s own house, the Kingbird catalogue’s 45-degree packing "
            "at 16 + √2/2, it is one: no symmetry pairs nearest centres one to one, and 78 "
            "squares move beyond a tenth. Against Joost de Winter’s packing of issue 1007 "
            "(T-312), reported hours earlier and $1.58 \\times 10^{-3}$ above it, nearest "
            "centres pair it one to one under a symmetry of the box, 3 squares beyond a "
            "tenth, at most 0.315: measured, it continues de Winter’s arrangement. By the "
            "owner’s answer of 17 November 2026 (think-bx2a), “de Winter, improved by "
            "Polkovskyi”, Joost de Winter is the packing’s finder and Mykhailo Polkovskyi "
            "its improver, though the issue calls the packing new."
        ),
        third_route=REVIEW_1009,
    ),
    "T-320": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the packing an improved packing after Doğa Özden’s (T-289). "
            "Measured, no symmetry pairs it one to one with T-289’s packing, and the "
            "optimal assignment moves 10 squares beyond a tenth, at most 0.809: a further "
            "arrangement of Özden’s packing. So Doğa Özden is the packing’s finder and "
            "Mykhailo Polkovskyi its improver, as the issue asks."
        ),
        third_route=REVIEW_1009,
    ),
    "T-321": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the certificate a refinement of the registered arrangement "
            "(T-283), whose credit it leaves with the standing authors. Measured, nearest "
            "centres pair it one to one with T-283’s packing, no square moving by more than "
            "1.44e-5; the gain is 1.0111 times T-283’s own uniform-contraction margin, "
            "$3.55 \\times 10^{-14}$ below T-283 shrunk until its squares first touch, so "
            "under the owner’s option D of 17 November 2026 it is a new result, not a "
            "restatement of the padding. So Evan Daniel, as Doğa Özden improved it, keeps "
            "the packing, and Mykhailo Polkovskyi is credited with the re-solve. "
            "The project’s own run of Evan Daniel’s regularizer on T-283’s packing reached a "
            "certified KKT point on 9 November 2026, held unregistered (think-he66) and "
            "retained on main with pull request 937; run on this certificate it reaches "
            "the same point exactly, 5.73e-15 below this side. "
            "Polkovskyi was the first to report and certify this packing, so by the owner’s "
            "decision of 18 November 2026 (think-frl5) the re-solve keeps its new-result "
            "status and his credit; the held point, the smaller, stays a candidate for "
            "registration (think-4z8z)."
        ),
        third_route=REVIEW_1009,
    ),
    "T-322": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the packing a new arrangement. Against T-174’s packing, "
            "PingYou Ltd’s exact re-solve of Nate Chaoweeraprasit’s SQUISH packing and this "
            "case’s house best packing before this adoption, it is one: no symmetry pairs "
            "nearest centres one to one, and the optimal assignment moves 36 squares beyond "
            "a tenth, at most 0.933. So Mykhailo Polkovskyi is its finder, as the issue "
            "asks."
        ),
        third_route=REVIEW_1009,
    ),
    "T-323": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the packing a new arrangement and names no packing it started "
            "from. Against T-146’s packing, Evan Daniel’s display regularization of Nate "
            "Chaoweeraprasit’s SQUISH packing and this case’s house best packing before "
            "this adoption, it is one: no symmetry pairs nearest centres one to one, and 70 "
            "squares move beyond a tenth. Against Joost de Winter’s packing of issue 1006 "
            "(T-311), reported hours earlier and $3.62 \\times 10^{-9}$ above it, nearest "
            "centres pair it one to one under a symmetry of the box, 3 squares beyond a "
            "tenth, at most 0.478: measured, it continues de Winter’s arrangement, and its "
            "gain is 72 times that certificate’s own uniform-contraction margin, so under "
            "the owner’s option D of 17 November 2026 it is a new result. By the owner’s "
            "answer of 17 November 2026 (think-bx2a), “de Winter, improved by Polkovskyi”, "
            "Joost de Winter is the packing’s finder and Mykhailo Polkovskyi its improver, "
            "though the issue calls the packing new."
        ),
        third_route=REVIEW_1009,
    ),
    "T-324": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the packing a new arrangement. Against T-193’s 45-degree "
            "packing at its exact contact, this case’s house best packing before this "
            "adoption, it is one: no symmetry pairs nearest centres one to one, and 203 "
            "squares move beyond a tenth; nor is it one to one with Joost de Winter’s "
            "packing of issue 1007 (T-313). The 17 November review finds it to be the "
            "arrangement of the same issue’s 262 certificate (T-319) in an L-shaped border "
            "of 33 squares solved again, its side $5.93 \\times 10^{-19}$ above that "
            "certificate’s side plus 1, so both print alike at 12 places. So Mykhailo "
            "Polkovskyi is its finder, as the issue asks."
        ),
        third_route=REVIEW_1009,
    ),
    "T-325": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the certificate a refinement of the registered arrangement "
            "(T-277), whose credit it leaves with the standing authors. Measured, nearest "
            "centres pair it one to one with T-277’s packing, no square moving by more than "
            "1.03e-3; the gain is 1.0361 times T-277’s own uniform-contraction margin, "
            "$1.23 \\times 10^{-13}$ below T-277 shrunk until its squares first touch, so "
            "under the owner’s option D of 17 November 2026 it is a new result, not a "
            "restatement of the padding. So Evan Daniel, as Doğa Özden improved it, keeps "
            "the packing, and Mykhailo Polkovskyi is credited with the re-solve. "
            "The project’s own run of Evan Daniel’s regularizer on T-277’s packing reached a "
            "certified KKT point on 9 November 2026, held unregistered (think-463r) and "
            "retained on main with pull request 932; run on this certificate it reaches "
            "the same point exactly, 6.20e-15 below this side. "
            "Polkovskyi was the first to report and certify this packing, so by the owner’s "
            "decision of 18 November 2026 (think-frl5) the re-solve keeps its new-result "
            "status and his credit; the held point, the smaller, stays a candidate for "
            "registration (think-4z8z)."
        ),
        third_route=REVIEW_1009,
    ),
    "T-326": Prose(
        author="Mykhailo Polkovskyi",
        reported="on [jlevy/squares#1009](https://github.com/jlevy/squares/issues/1009)",
        producer_route=False,
        ai=(
            "Issue 1009 says the packings were discovered by Mykhailo Polkovskyi, assisted "
            "by Gemini."
        ),
        routes=(
            "Both routes read the certificate through an adapter transcribed from Evan "
            "Daniel’s checkers, the family of the source’s own checker, and the second is "
            "the independent rational corner checker the issue says the author ran on the "
            "same packing’s Witness/v2 file, so the replay shares the producer’s "
            "components. The review’s checker shares no code with either maintained route "
            "or the source, and the independent re-implementation rests on it."
        ),
        lineage=(
            "The issue calls the certificate a refinement of the registered arrangement "
            "(T-279), whose credit it leaves with the standing authors. Measured, nearest "
            "centres pair it one to one with T-279’s packing, no square moving by more than "
            "1.42e-7; the gain is 1.0174 times T-279’s own uniform-contraction margin, "
            "$5.95 \\times 10^{-14}$ below T-279 shrunk until its squares first touch, so "
            "under the owner’s option D of 17 November 2026 it is a new result, not a "
            "restatement of the padding. So ntumlnoob, as Francisco Couzo and Doğa Özden "
            "improved it, keeps the packing, and Mykhailo Polkovskyi is credited with the "
            "re-solve. "
            "The project’s own run of Evan Daniel’s regularizer on T-279’s packing reached a "
            "certified KKT point on 9 November 2026, held unregistered (think-463r) and "
            "retained on main with pull request 932; run on this certificate it reaches "
            "the same point exactly, 1.34e-15 below this side. "
            "Polkovskyi was the first to report and certify this packing, so by the owner’s "
            "decision of 18 November 2026 (think-frl5) the re-solve keeps its new-result "
            "status and his credit; the held point, the smaller, stays a candidate for "
            "registration (think-4z8z)."
        ),
        third_route=REVIEW_1009,
    ),
    "T-330": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1020](https://github.com/jlevy/squares/issues/1020)",
        producer_route=False,
        ai=(
            "Issue 1020 says the search, optimization and rational certificate were produced "
            "with GPT-6.2 Astra (OpenAI) and the repository files, checks and figure with "
            "Claude (Anthropic), both under Joost de Winter’s direction."
        ),
        routes=(
            "Neither maintained route is the source’s own code: the issue reports its two "
            "checkers, verify_exact.py and check_area.py, which were not run here, and the "
            "review’s checkers share no code with either maintained route or the source."
        ),
        lineage=(
            "The issues say the search started from an exact certificate of an arrangement in "
            "the public Kaggle compilations of Alex Chilton and Asterios Panoras, whose "
            "original finder could not be established, and that #1015, #1017 and #1020 are its "
            "three stages that evening. Measured, this certificate is #1017’s arrangement "
            "moved, one to one by nearest centres (one square beyond a tenth), and #1017 is "
            "#1015’s; against T-305’s packing, Tomáš Kodaj’s as JoeGun improved it and this "
            "case’s house best packing before this adoption, no symmetry pairs nearest centres "
            "one to one, and the optimal assignment moves 9 squares beyond a tenth, at most "
            "0.789. So Joost de Winter is the packing’s finder, after the arrangement in those "
            "compilations, as the issues ask."
        ),
        third_route=REVIEW_1020,
        diversity="by Claude agents, a system family that also produced the files and checks",
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-331": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1021](https://github.com/jlevy/squares/issues/1021)",
        producer_route=False,
        ai=(
            "The issue says the search, optimization and rational certificate were produced "
            "with GPT-6.2 Astra (OpenAI), where the source’s README names GPT-6.2 Sol, and the "
            "repository files, checks and figure with Claude (Anthropic), under Joost de "
            "Winter’s direction."
        ),
        lineage=(
            "The issue says the search divided the box into nine diagonal slices and filled "
            "each from a transformed copy of a published packing, Daniil Ostashev’s at 129 and "
            "PingYou Ltd’s at 153 and 302, taken from the public compilations of Navneet "
            "Prabhat and Danil Malyshev and from Francisco Couzo’s certificate at 302, then "
            "optimized every square. Against T-320’s packing, this case’s house best packing "
            "before this adoption, it is a new arrangement: no symmetry pairs nearest centres "
            "one to one, and the optimal assignment moves 46 squares beyond a tenth, at most "
            "0.901; against T-289’s, the house before it, 56. So Joost de Winter is the "
            "packing’s finder, from slices of Ostashev’s and PingYou Ltd’s packings through "
            "Prabhat’s and Malyshev’s compilations and Couzo’s certificate, as the issue asks."
        ),
        third_route=REVIEW_1021,
        diversity=(
            "by a Claude agent, a system family that also produced the source’s files and "
            "checks"
        ),
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-332": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1022](https://github.com/jlevy/squares/issues/1022)",
        producer_route=False,
        ai=(
            "The issue says the search, optimization and rational certificate were produced "
            "with GPT-6.2 Astra (OpenAI), where the source’s README names GPT-6.2 Sol, and the "
            "repository files, checks and figure with Claude (Anthropic), under Joost de "
            "Winter’s direction."
        ),
        lineage=(
            "The issue says the search started from the 270-square packing in Asterios "
            "Panoras’s public Kaggle compilation, a merge of many contributors that does not "
            "name its finder, removed and relaxed its two end regions, compressed a 68-square "
            "region and re-optimized every square. Against T-321’s packing, this case’s house "
            "best packing before this adoption, it is a new arrangement: no symmetry pairs "
            "nearest centres one to one, and the optimal assignment moves 94 squares beyond a "
            "tenth, at most 1.024; against T-283’s, the house before it, likewise. So Joost de "
            "Winter is the packing’s finder, after the compilation’s arrangement, as the issue "
            "asks."
        ),
        third_route=REVIEW_1021,
        diversity=(
            "by a Claude agent, a system family that also produced the source’s files and "
            "checks"
        ),
        squares="a rational centre and the cosine and sine of its rotation",
    ),
    "T-333": Prose(
        author="Joost de Winter",
        reported="on [jlevy/squares#1031](https://github.com/jlevy/squares/issues/1031)",
        producer_route=False,
        ai=(
            "The issue and the source’s README say the search, optimization and rational "
            "certificate were produced with GPT-6.2 Sol (OpenAI), and the repository files, "
            "checks and figure with Claude (Anthropic), under Joost de Winter’s direction."
        ),
        lineage=(
            "The issue says the search divided the box into diagonal slices and filled each "
            "from a reflected or translated copy of a public packing, the outer slices from "
            "372 squares and the seven middle slices from 335, both from Asterios Panoras’s "
            "public Kaggle compilation, which it links to the notebooks of prvsiyan (372) and "
            "of areebbb, jazivxt, alexchilton and prvsiyan (335), then optimized every square "
            "and reflected part of one tilted group across the diagonal. Against T-325’s "
            "packing, this case’s house best packing before this adoption, it is a new "
            "arrangement: no symmetry pairs nearest centres one to one, and the optimal "
            "assignment moves 127 squares beyond a tenth, at most 1.074; the 18 November "
            "review finds it so against every "
            "packing the record holds at 299. Each of its two tilted groups shares, for 50 "
            "to 53 squares, the tilted band every house here has carried since Evan Daniel’s "
            "T-248, under a rigid motion of its own; the record does not credit a "
            "resemblance. So Joost de Winter is the packing’s finder, after Panoras’s "
            "compilation and those notebooks’ authors, as the issue asks."
        ),
        third_route=REVIEW_1031,
        diversity=(
            "by a Claude agent, a system family that also produced the source’s files and "
            "checks"
        ),
        squares="a rational centre and the cosine and sine of its rotation",
    ),
}

XU = "Ryan Xu"
SQUISH = "Nate Chaoweeraprasit (itsnaka)"
COUZO = "Francisco Couzo"
DANIEL = "Evan Daniel"
DE_WINTER = "Joost de Winter"
DEWEVER = "Jeoffrey Dewever"
PINGYOU = "PingYou Ltd"
OSTASHEV = "Daniil Ostashev"
BARNETT = "Robert Barnett"
#: Mykhailo Polkovskyi, by the handle his earlier credits use (T-173, T-183).
POLKOVSKYI = "Mishapolk"
KRISTIANSEN = "Amund Kristiansen"
TYMCHISHIN = "Kirill Tymchishin"
LAVRENTEV = "Vladislav Lavrentev"
CHILTON = "Alex Chilton"
NTUMLNOOB = "ntumlnoob"
OZDEN = "Doğa Özden"
YIM = "Kaelan Yim"
ONO = "Roberto Ono"
JAZIVXT = "jazivxt"
KODAJ = "Tomáš Kodaj"
JOEGUN = "JoeGun"


@dataclass(frozen=True)
class Credit:
    """Who found the packing a count's house holds, who improved it, and how to say so."""

    found_by: tuple[str, ...]
    improved_by: tuple[str, ...]
    phrase: str
    #: The year the packing was found, where its house's certificate is of a later year:
    #: a tighter certificate of an earlier finder's packing leaves the packing with its
    #: finder and its year (review A's A7 of #661). Unset, the house's own year.
    found_year: int | None = None
    #: Whether the house is the replaced reported lane's own packing, measured pose for
    #: pose with no square turned (the result's `regularizations`), so the lane keeps
    #: what the record knew of that packing, `PACKING_FACTS` (review C6 of #661).
    same_packing: bool = False
    #: The case schema's `construction_method` where the house's register entry states how
    #: the packing was built, as T-284 states one L step on T-282's packing (`extension`,
    #: review F13 of #938). Unset, a new packing's method is `unknown`.
    construction: str | None = None


#: What a reported lane says of its packing rather than of its certificate, carried to a
#: house that is the same packing (`Credit.same_packing`), and otherwise not known.
PACKING_FACTS = ("analytically_optimized", "construction_method", "tilt_angles_deg")


def _couzo(start: str) -> Credit:
    finder = XU if start == "Xu" else SQUISH
    whose = "Ryan Xu’s" if start == "Xu" else "Nate Chaoweeraprasit’s SQUISH"
    return Credit((finder,), (COUZO,), f"Francisco Couzo’s refinement of {whose} packing")


def _regularized(
    finder: str, whose: str, *, via: str | None = None, how: str | None = None
) -> Credit:
    """Evan Daniel's regularization of `finder`'s packing, as `via` refined it, or as `how`
    says where the source says less (review A4 of #718). The clause carries no comma of its
    own, so each sentence that quotes the credit punctuates it (review A5)."""
    improved = (via, DANIEL) if via else (DANIEL,)
    refined = how if how is not None else (f" as {via} refined it" if via else "")
    return Credit(
        (finder,),
        improved,
        f"Evan Daniel’s display regularization of {whose} packing{refined}",
    )


def _exact_form(
    finder: str, improved: tuple[str, ...], whose: str, *, refined: str = ""
) -> Credit:
    """Evan Daniel's exact algebraic form (T-193) of PingYou Ltd's tighter certificate (T-174)
    of `whose` packing, as T-193's item names T-174 and T-174's names the packing before it.
    The clause carries no comma of its own, as `_regularized`'s does not."""
    return Credit(
        (finder,),
        improved,
        f"Evan Daniel’s exact form of PingYou Ltd’s tighter certificate of {whose} "
        f"packing{refined}",
    )


#: The credit of each adopted count, from the register's credit lines and the adoption
#: tables of the reviews that recommended each house; a regularization leaves the packing
#: with its finder (`T-146`'s `regularizations`).
CREDITS: dict[int, Credit] = {
    # PingYou Ltd's tighter certificate of the packing the Kingbird catalogue credits to
    # Thomas Schadt, improved by David Ellsworth (T-195's regularization of T-009); padding
    # only, as the source says. The packing is of 2025, as n-029.md's reported lane and the
    # release asset's credits say; the certificate is of 2026.
    29: Credit(
        ("Thomas Schadt",),
        ("David Ellsworth", PINGYOU),
        "PingYou Ltd’s tighter certificate of Thomas Schadt’s packing, as David Ellsworth "
        "improved it",
        found_year=2025,
        same_packing=True,
    ),
    # T-174's regularization of T-118's packing, 22 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    68: Credit(
        (COUZO,),
        ("Seth Rehwaldt", PINGYOU),
        "PingYou Ltd’s refinement of Seth Rehwaldt’s refinement of Francisco Couzo’s packing",
    ),
    # PingYou Ltd's algebraic certificate of T-146's regularization of Ryan Xu's packing
    # (T-174's regularization of T-146, by the source's statement), the one root of a
    # degree-5 polynomial; issue 639's exact form at 70 is the same number (T-193's notes).
    70: Credit(
        (XU,),
        (DANIEL, PINGYOU),
        "PingYou Ltd’s exact algebraic certificate of Evan Daniel’s display regularization of "
        "Ryan Xu’s packing",
    ),
    # T-174's regularization of T-130's packing, 45 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    84: Credit(
        (XU,),
        (COUZO, PINGYOU),
        "PingYou Ltd’s refinement of Francisco Couzo’s refinement of Ryan Xu’s packing",
    ),
    # T-174's regularization of T-130's packing, 64 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    86: Credit(
        (XU,),
        (COUZO, PINGYOU),
        "PingYou Ltd’s refinement of Francisco Couzo’s refinement of Ryan Xu’s packing",
    ),
    # T-532 (adopted in the pass of 27 December 2026, think-307l, the first adoption at 72),
    # Ender Bailey's issue 1467: the first packing of 72 squares below the 9 x 9 grid, which
    # the source says it made by shrinking Joost de Winter's packing of 90 (T-338, which
    # improves jazivxt's T-303). The credit is T-532's as registered, Bailey after de Winter
    # and jazivxt, in the form of 90's T-303 (its finder after de Winter's 157): whether the
    # 72 is a new arrangement or T-338's 90 with 18 squares removed is the owner's question
    # (Q2 of the 27 December review), which this credit does not decide.
    # The pass of 28 December 2026 (think-vaoh) moved the house to T-533, the project's
    # regularization of that packing with Evan Daniel's solver and regularizer, one to one
    # with T-532 under the identity: Bailey keeps the packing, and the regularization is
    # the project's, in the form of T-342's at 305.
    72: Credit(
        ("Ender Bailey",),
        (),
        "Joshua Levy’s regularization of Ender Bailey’s packing, made by shrinking Joost "
        "de Winter’s packing of 90, using Evan Daniel’s method",
    ),
    # T-303 (adopted in the pass of 15 November 2026, the first adoption at 90), jazivxt's
    # issue 989, posted by the account dpre4ai: a window of shifted copies of a crop of Joost
    # de Winter's n = 157 packing (T-293), the first packing of 90 squares below the grid, 52
    # squares beyond a tenth of it. T-304 (adopted in the pass of 16 November 2026), Joost de
    # Winter's issue 997, which replaced his issue 996's certificate: T-303's packing as his
    # local search improved it, a further arrangement of it, 6 squares beyond a tenth under
    # the identity and each tilted square paired with one T-303 tilts the same way (the 15
    # November review's F9 and its addendum). jazivxt stays the finder and de Winter is the
    # improver, as the issues ask, in the "X's packing as Y improved it" form. The phrase opens
    # with "the packing" because the writer capitalizes a phrase's first letter, and the
    # handle keeps its own case (attribution.md).
    90: Credit(
        (JAZIVXT,),
        (DE_WINTER,),
        "the packing jazivxt found from shifted copies of a crop of Joost de Winter’s "
        "n = 157 packing, improved and refined by Joost de Winter",
    ),
    # Evan Daniel's exact form (T-193, of T-174 by its item) of PingYou Ltd's tighter
    # certificate of his own display regularization of Ryan Xu's packing (T-174, of T-146,
    # measured with no square moved); the stage 4 review of issue 639 measured that route.
    102: _exact_form(XU, (DANIEL, PINGYOU), "his display regularization of Ryan Xu’s"),
    # T-174's regularization of T-146's view, measured one to one, no square moved beyond
    # 1e-12 (the 14 October review of PR 574).
    103: Credit(
        (XU,),
        (POLKOVSKYI, DANIEL, PINGYOU),
        "PingYou Ltd’s tighter certificate of Evan Daniel’s display regularization of Ryan "
        "Xu’s packing as Mykhailo Polkovskyi refined it",
    ),
    # Mykhailo Polkovskyi's re-solve (T-229, adopted on 23 October 2026) of T-174's packing,
    # T-174's regularization of T-130's packing as T-170 padded it: one to one with T-174's,
    # 42 squares moved beyond 1e-3 and none beyond a tenth (the import's measurement and the
    # 22 October review's), so the packing stays with Xu and Polkovskyi joins the refiners.
    105: Credit(
        (XU,),
        (COUZO, PINGYOU, POLKOVSKYI),
        "Mykhailo Polkovskyi’s re-solve of PingYou Ltd’s tighter certificate of Francisco "
        "Couzo’s refinement of Ryan Xu’s packing",
    ),
    # T-174's regularization of T-128's packing, 13 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    108: Credit(
        (XU,),
        (COUZO, PINGYOU),
        "PingYou Ltd’s refinement of Francisco Couzo’s refinement of Ryan Xu’s packing",
    ),
    # T-335 imports Samanyu-dev's numerical original through its canonical rational fact.
    109: Credit(("Samanyu-dev",), (), "Samanyu-dev’s public 109-square pinwheel"),
    # T-174's regularization of T-098's packing, 5 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    # The pass of 23 December 2026 (Wave 5A): Joost de Winter's issue 1372 (T-460), a new
    # bent-band arrangement at 110 (46 tilted squares along two walls and 64 upright
    # squares), 2.217e-3 below T-174 (not one to one, 33 squares moved beyond 0.1, zero
    # shared tilts), seeded from the 156-square public packing by Doğa Özden and Mishapolk.
    110: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s bent-band packing",
    ),
    123: _exact_form(XU, (DANIEL, PINGYOU), "his display regularization of Ryan Xu’s"),
    126: Credit(
        (XU,),
        (DANIEL,),
        "Evan Daniel’s reconstruction and exact certificate of Ryan Xu’s arrangement",
    ),
    # T-305 (adopted in the pass of 16 November 2026), JoeGun's issue 1001: Tomáš Kodaj's
    # public Kaggle packing as JoeGun's fault-line DP improved it, a new arrangement relative
    # to T-174's packing (no symmetry one to one, 70 squares beyond a tenth under the
    # identity). Kodaj is the finder and JoeGun the improver, as the issue asks; Kodaj's
    # packing is not in hand, so that lineage is the issue's statement. The same for 204,
    # 232, 264 and 305 below.
    # The pass of 20 November 2026 (think-zqot, lanes w6r-dewinter-1118 and c1-127): Joost
    # de Winter's issue 1020 (T-330), the third and smallest of his reports at 127 on the
    # evening of 17 November, from an arrangement in the Kaggle compilations of Alex Chilton
    # and Asterios Panoras whose finder the issues could not establish; a new arrangement
    # relative to T-305's packing (no symmetry one to one, 9 squares beyond a tenth), so de
    # Winter is its finder.
    # The pass of 19 December 2026 (Wave 2A): Joost de Winter's issue 1277 (T-430), a new
    # arrangement at 127 shifting the tilted band and rebuilding its right end, 2.589e-3
    # below T-341 (not one to one, 67 squares moved beyond 0.1, zero shared tilts).
    127: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s new band arrangement at 127 (issue 1277), below his earlier "
        "T-341 packing",
    ),
    # Mykhailo Polkovskyi's KKT refinement of PR 574's re-solve of issue 562's packing
    # (T-186's regularization of T-174), no square moved beyond 1e-3.
    129: Credit(
        (OSTASHEV,),
        (PINGYOU, POLKOVSKYI),
        "Mykhailo Polkovskyi’s refinement of Daniil Ostashev’s n = 129 packing, as PingYou "
        "Ltd refined it",
    ),
    # T-259 (adopted on 31 October 2026), Mykhailo Polkovskyi's re-solve of Francisco
    # Couzo's packing of issue 843 (T-254), the same arrangement 2.08e-12 lower: T-259's
    # item names T-254, so the packing stays with Couzo, found from PR #574's packing, 11
    # squares beyond a tenth of it and none paired one to one (the 31 October reviews).
    130: Credit(
        (COUZO,),
        (POLKOVSKYI,),
        "Mykhailo Polkovskyi’s re-solve of Francisco Couzo’s packing, found from Nate "
        "Chaoweeraprasit’s SQUISH packing as Siddharth Gupta and PingYou Ltd refined it",
    ),
    # T-174's regularization of T-136's packing, measured one to one, no square moved
    # beyond 1e-12 (the 14 October review of PR 574).
    131: Credit(
        (SQUISH,),
        (PINGYOU,),
        "PingYou Ltd’s tighter certificate of Nate Chaoweeraprasit’s SQUISH packing",
    ),
    # T-292 (adopted on 11 November 2026), Joost de Winter's issue 958: a pinwheel grown from
    # Samanyu-dev's 109 by one cut-and-fill step, which the 11 November review measured (F11);
    # a new arrangement relative to T-174's packing, 84 squares beyond a tenth (F14).
    132: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s pinwheel grown from Samanyu-dev’s n = 109 packing, below Evan "
        "Daniel’s record-hunt packing as PingYou Ltd refined it",
    ),
    # Evan Daniel's chain search from Ryan Xu's packing: nine squares beyond a tenth
    # against Xu's and Barnett's (RT-5 of the 16 October review; T-187 records no
    # regularization). Issue 673 corrects the source's credit: the start was named as
    # "based on", and the finder of the packing posted is Daniel (19 October 2026).
    146: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s packing from a chain search started from Ryan Xu’s n = 146 packing",
    ),
    # T-302 (adopted in the pass of 15 November 2026, the first adoption at 147), Roberto Ono's
    # issue 985: one band period cut from Evan Daniel's n = 229 packing (T-225's record there)
    # and polished, a new arrangement relative to the Kingbird catalogue's 45-degree packing at
    # 7 + 4*sqrt(2), 92 squares beyond a tenth. The issue asks that Daniel's packing be
    # credited as the start, so the phrase names it, as the 156 and 268 phrases name the
    # packings their strip cuts were taken from, and the closed form it is the first below,
    # as the 157 phrase names the grid.
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-314).
    147: Credit(
        (ONO,),
        (POLKOVSKYI,),
        "Mykhailo Polkovskyi’s further arrangement of Roberto Ono’s packing from a band "
        "cut of Evan Daniel’s n = 229 packing",
    ),
    # PingYou Ltd's algebraic certificate of its own n = 153 packing (T-174's regularization
    # of T-148, by the source's statement), the one root of a degree-7 polynomial; issue
    # 639's exact form at 153 is the same number (T-193's notes).
    153: Credit(
        (PINGYOU,),
        (),
        "PingYou Ltd’s exact algebraic certificate of its own n = 153 packing, built from Ryan "
        "Xu’s n = 70 packing and Evan Daniel’s exact certificate of it",
    ),
    # Evan Daniel's continuation of issue 586's arrangement, three squares beyond a tenth
    # (the 20 October review), which Couzo continued from Daniel's issue-552 packing; issue
    # 694 credits #586's arrangement and Ostashev's n = 156 packing as its starts, and only
    # the first is near it by pose, so Ostashev is named as the source's account of the
    # search. T-186's re-solve of T-182, the earlier house, is not its start.
    154: Credit(
        (DANIEL,),
        (COUZO,),
        "Evan Daniel’s continuation of Francisco Couzo’s further arrangement of Daniel’s "
        "n = 154 packing in a search the source started from Daniil Ostashev’s n = 156 "
        "packing",
    ),
    # T-174's regularization of T-149's packing, 3 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    # The pass of 15 December 2026 (Wave 3): Evan Daniel's issue 1243 (T-404), a new
    # arrangement at 155, 8.20e-4 below T-197 (zero shared tilts, not one to one).
    155: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 155 (issue 1243), below his earlier T-197 packing",
    ),
    # T-287 (adopted on 11 November 2026), Doğa Özden's issue 943: a new arrangement relative
    # to T-186's packing, 58 squares beyond a tenth, found by transplant search from a strip
    # cut of Evan Daniel's n = 182 packing, which the 11 November review's cut model fits over
    # most of the box (F8, F10). The phrase names the seed; the seed's own lineage, through
    # T-188 to Joost de Winter's T-057 (jlevy/squares#1008), is in T-287's claim and credit
    # line.
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-315).
    156: Credit(
        (OZDEN,),
        (POLKOVSKYI,),
        "Mykhailo Polkovskyi’s re-solve of Doğa Özden’s packing from a strip cut of Evan "
        "Daniel’s n = 182 packing",
    ),
    # T-293 (adopted on 11 November 2026), Joost de Winter's issue 958: a pinwheel grown from
    # Samanyu-dev's 109 by two cut-and-fill steps through his 132, the first packing of 157
    # squares below the grid (F11, F14).
    157: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s pinwheel grown from Samanyu-dev’s n = 109 packing, the first below "
        "the 13 × 13 grid",
    ),
    # T-257 (adopted on 31 October 2026), Evan Daniel's packing of issue 845 from an L-cut of
    # the s(199) record, Chaoweeraprasit's packing as Gupta improved it, which the 31
    # October review fitted with 14 squares beyond a tenth; another arrangement than T-174's.
    # T-282 (adopted on 9 November 2026), Doğa Özden's further arrangement of T-257's
    # packing: 15 squares beyond a tenth under the identity assignment, not one to one by
    # nearest centres only through one shared centre in a block near 45 degrees (the 9
    # November review of issues 935 and 936, F6).
    # The pass of 21 November 2026 (think-8yyy): Joost de Winter's issue 946 (T-286), T-282's
    # packing re-solved, a new result under the owner's option D (think-b0w5).
    172: Credit(
        (DANIEL,),
        (OZDEN, DE_WINTER),
        "Joost de Winter’s re-solve of Doğa Özden’s further arrangement of Evan Daniel’s "
        "packing from an L-cut of the n = 199 record, Nate Chaoweeraprasit’s SQUISH packing "
        "as Siddharth Gupta refined it",
    ),
    # T-267 (adopted on 5 November 2026), Evan Daniel's new packing of issue 914, built by his
    # fault-line composer, his implementation of Chris Deotte's multi-gadget fault DP, from
    # gadgets of T-186's packing, which the issue credits as the start: one to one with it
    # under no symmetry, 60 squares beyond a tenth (the 5 November review), so another
    # arrangement, credited to Daniel after that start, with no improver.
    175: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s packing built by his fault-line composer after Chris Deotte’s "
        "multi-gadget fault DP, from gadgets of Daniil Ostashev’s packing as PingYou Ltd and "
        "Mykhailo Polkovskyi refined it",
    ),
    # Ostashev's issue-575 packing re-solved, through PR 574's (T-186's regularization of
    # T-174; RP-4 of the PR 574 review).
    176: Credit(
        (OSTASHEV,),
        (PINGYOU, POLKOVSKYI),
        "Mykhailo Polkovskyi’s exact re-solve of Daniil Ostashev’s issue-575 n = 176 "
        "packing, after PingYou Ltd’s",
    ),
    # T-339 certifies Özden's arrangement algebraically. De Winter is the certificate author.
    179: Credit(
        (OZDEN,),
        (),
        "Joost de Winter’s algebraic certificate of Doğa Özden’s construction "
        "after Ryan Xu and Evan Daniel",
    ),
    # T-288 (adopted on 11 November 2026), Doğa Özden's issue 944: a new arrangement relative
    # to T-174's packing, 49 squares beyond a tenth, found by transplant search from an L added
    # to Evan Daniel's n = 154 packing as Francisco Couzo improved it, the author's account,
    # which the 11 November review's cut model cannot tell from the house (F8, F10).
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-316).
    180: Credit(
        (OZDEN,),
        (POLKOVSKYI,),
        "Mykhailo Polkovskyi’s re-solve of Doğa Özden’s packing from an L added to Evan "
        "Daniel’s n = 154 packing",
    ),
    # T-174's regularization of T-151's packing re-solved, measured one to one, no square
    # moved beyond 1.5e-4 (the 14 October review of PR 574).
    181: Credit(
        (SQUISH,),
        (PINGYOU,),
        "PingYou Ltd’s exact re-solve of Nate Chaoweeraprasit’s SQUISH packing composed "
        "from two of SQUISH’s own n = 154 packings",
    ),
    # T-243 (adopted on 25 October 2026), Evan Daniel's packing of issue 806 from an L-cut of
    # Francisco Couzo's n = 211 packing (T-188), an arrangement of Daniil Ostashev's design
    # (T-175), which the 25 October review measured square for square (M-1); another
    # arrangement than T-174's, which held 182 before. The phrase names the start and its
    # design; the rest of the lineage, Ostashev's re-hardening of Daniel's exact optimum of
    # Joost de Winter's packing (jlevy/squares#1008), is in T-243's claim and credit line.
    182: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s packing from an L-cut of Francisco Couzo’s n = 211 packing, an "
        "arrangement of Daniil Ostashev’s design",
    ),
    # Evan Daniel's packing from his basin explorer, which started from Francisco Couzo's
    # n = 182 packing as this register's witness held it; the crossover mates were not
    # logged (issue 680, T-220). The register's seed is acknowledged in the bibliography's
    # credit only, as no packing of the project's is in the lineage.
    183: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s basin-explorer packing after Francisco Couzo’s n = 182 packing",
    ),
    # T-284 (adopted on 9 November 2026), Doğa Özden's issue 938: T-282's packing at 172 with
    # one L step of 27 unit squares. Its credit is T-282's, whose finder is Evan Daniel and
    # whose improver is Özden; the 172 line started from this count's former house, T-127's
    # packing, by an L-cut (issue 845), against which this is a new arrangement, 81 squares
    # beyond a tenth (the 9 November review of issue 938, F10 and F13).
    # The pass of 21 November 2026 (think-8yyy): Joost de Winter's issue 939 (T-285), T-284's
    # packing with its 172-square core re-solved, a new result under option D (think-b0w5).
    # T-399 (14 December 2026, think-8u9i): Joost de Winter's issue 1218 new arrangement
    # at 199, 1.480e-3 below T-285; author withdrew automatic T-285 credit in
    # issuecomment-7668974791 while noting both starting points (T-285 and malyshevdanil).
    199: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s new arrangement at 199, 1.480e-3 below T-285",
    ),
    202: Credit(
        ("Sergio Fernández Rubio",),
        (DE_WINTER,),
        "Joost de Winter’s quadratic certificate of Sergio Fernández Rubio’s packing",
    ),
    # T-306 (adopted in the pass of 16 November 2026), JoeGun's issue 1001 at 204, a new
    # arrangement relative to T-268's packing (73 squares beyond a tenth); the issue says
    # JoeGun's part of the gain is 6.41e-8 and credit to Kodaj alone would be fair, an offer
    # the record leaves to the owner, keeping JoeGun as the improver of the certified side.
    # T-370 (adopted on 7 December 2026, think-36ui): GeiserX's packing refined and
    # certified by Joost de Winter in issue #1037.
    204: Credit(
        ("Sergio Fernández Rubio",),
        (DE_WINTER,),
        "Joost de Winter’s exact certificate of Sergio Fernández Rubio’s packing",
    ),
    # The pass of 15 December 2026 (Wave 3): Evan Daniel's issue 1243 (T-405), a new
    # arrangement at 206, 2.52e-5 below T-174 (not one to one, zero shared tilts; search
    # start credited to Francisco Couzo in provenance notes).
    206: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 206 (issue 1243), from a search started from "
        "Francisco Couzo’s packing",
    ),
    # PingYou Ltd's algebraic certificate of its own n = 207 packing (T-174's regularization
    # of T-147, by the source's statement), the one root of a degree-5 polynomial; issue
    # 639's exact form at 207 is the same number (T-193's notes).
    207: Credit(
        (PINGYOU,),
        (),
        "PingYou Ltd’s exact algebraic certificate of its own assembly of two placed patches "
        "of Ryan Xu’s n = 70 packing, from Evan Daniel’s exact certificate of it",
    ),
    # T-174's regularization of T-127's packing, 20 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    208: Credit(
        (SQUISH,),
        ("Siddharth Gupta", PINGYOU),
        "PingYou Ltd’s refinement of Siddharth Gupta’s refinement of Nate Chaoweeraprasit’s "
        "SQUISH packing",
    ),
    # The pass of 7 December 2026 (think-kfx0): Evan Daniel's issue 1135 (T-347), a new
    # arrangement at 209 with no public start, 4.90e-3 below T-174.
    209: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 209, below PingYou Ltd’s refinement of Francisco "
        "Couzo’s refinement of Nate Chaoweeraprasit’s SQUISH packing",
    ),
    # T-174's regularization of T-098's packing, 33 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-317).
    # T-370 (adopted on 7 December 2026, think-36ui): GeiserX's packing refined and
    # certified by Joost de Winter in issue #1037.
    # T-398 (14 December 2026, think-ujbp): Joost de Winter's issue 1214 refinement of
    # T-370 at 210 (2.977e-8 below T-370). Per issuecomment-7681013145, construction
    # credit stands to jazivxt and Sergio Fernández Rubio (GeiserX) as in T-370.
    210: Credit(
        ("jazivxt", "Sergio Fernández Rubio"),
        (DE_WINTER,),
        "Joost de Winter’s refinement of jazivxt and Sergio Fernández Rubio’s (GeiserX) "
        "T-370 packing",
    ),
    # Couzo's further arrangement of Ostashev's issue-575 design, five squares beyond a
    # tenth against T-182 and T-175 (RT-1 of the 16 October review; T-188 records no
    # regularization). Ostashev's record file (n0211.sqpk, line 5) re-hardens that design
    # from Evan Daniel's exact optimum (T-098) of Joost de Winter's packing (T-057), which
    # the phrase names since de Winter's jlevy/squares#1008 (think-dp8t); no symmetry pairs
    # the design with T-057's nearest centres one to one, so de Winter is no finder here.
    # The phrase ends on Couzo, so that the id the page puts after it reads as his.
    # The pass of 19 December 2026 (Wave 2A): Joost de Winter's issue 1326 (T-435), a new
    # asymmetric pinwheel arrangement at 211 (86 tilted squares, 125 axis corner squares),
    # 2.799e-4 below T-188 (not one to one, 130 squares moved beyond 0.1, zero shared
    # tilts), inspired by Evan Daniel's n = 157, 308 pinwheels and #1278.
    211: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s new asymmetric pinwheel arrangement at 211 (issue 1326), below "
        "T-188",
    ),
    # Evan Daniel's display regularization (T-225, adopted on 22 October 2026) of Francisco
    # Couzo's issue-672 packing (T-227), solved to its exact side 1.76e-11 below #672's
    # certificate: T-225's item names T-227, whose own item names de Winter's T-196, which
    # #672 refines (no square beyond a tenth). So the packing stays with de Winter, Couzo is
    # credited with the refinement and Daniel with the regularization, as at 258. The house
    # it replaced was de Winter's packing of issue 668 (T-196), from a search the issue says
    # started from this repository's catalogue.
    # #672 reports the refinement; the source's manifest credits it to Couzo, retaining de
    # Winter's seed credit, and the CT105 web submission it names as provenance names no
    # submitter (RF-3 of the 22 October review of T-226 to T-228). Couzo's answer of 24
    # October 2026 on #672 says he made it himself (think-mdfr), so the credit stands.
    227: _regularized(
        DE_WINTER,
        "Joost de Winter’s",
        via=COUZO,
        how=" as refined in Francisco Couzo’s #672 report",
    ),
    # T-301 (adopted in the pass of 15 November 2026), Roberto Ono's issue 984: five band
    # periods cut from Francisco Couzo's n = 404 packing and polished, a new arrangement
    # relative to T-300's packing, Doğa Özden's column-band packing adopted the day before,
    # 96 squares beyond a tenth. The issue asks that Couzo's packing be credited as the start,
    # so the phrase names it, as the 156 and 268 phrases name the packings their strip cuts
    # were taken from, and names the packing it is below, as the 179 and 269 phrases do.
    # T-334 records Özden's starting exact certificate of jazivxt's public snapshot.
    # T-368 records de Winter's later refinement and degree-seven reconstruction.
    # The finder and leaderboard priority remain unresolved; no pose identity is assumed.
    228: Credit(
        (),
        ("Joost de Winter",),
        "the packing in jazivxt’s public Kaggle submission, certified by Doğa Özden "
        "and refined and algebraically reconstructed by Joost de Winter with Codex",
    ),
    # Evan Daniel's display regularization (T-225, adopted on 22 October 2026) of his own
    # issue-674 packing (T-199), polished to its exact side 1.91e-11 below #674's
    # certificate: T-225's item names T-199, whose finder he is. #674's packing is his
    # dilation of a nearby configuration of his opening packing (T-198); the issue credits
    # Couzo's issue-672 packing, after de Winter's issue 668, as the start, which the
    # author's issue 673 reads as "based on".
    # The pass of 7 December 2026 (think-kfx0): Evan Daniel's issue 1135 (T-348), a new
    # arrangement at 229 with no public start, 3.43e-4 below T-225.
    229: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 229, below his earlier T-225 packing",
    ),
    # T-307 (adopted in the pass of 16 November 2026), JoeGun's issue 1001 at 232, a new
    # arrangement relative to T-275's packing (35 squares beyond a tenth, 25 tilts
    # reversed); JoeGun's part is 1.045e-7, with the same offer as at 204.
    # The pass of 19 December 2026 (Wave 2A): Joost de Winter's issue 1277 (T-431), a new
    # arrangement at 232 turning a 43-square block and lowering six upright squares,
    # 6.788e-4 below T-340 (not one to one, 31 squares moved beyond 0.1, zero shared
    # tilts), starting from the Kodaj / JoeGun / Chilton / de Winter packing.
    232: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s new arrangement at 232 (issue 1277), starting from Tomáš Kodaj "
        "and JoeGun’s T-340 packing",
    ),
    # Evan Daniel's basin explorer from a rebuild of issue 481's composition to a different
    # local minimum; the issue credits the composition for the construction, which the
    # author's issue 673 reads as "based on", not as the finder of the packing posted.
    236: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s packing from a rebuild of Nate Chaoweeraprasit’s SQUISH composition",
    ),
    # T-295 (adopted on 12 November 2026), Doğa Özden's issue 960: a new arrangement relative
    # to T-190's packing, 72 squares beyond a tenth, found by a band-design search from two
    # copies of the tilted squares of Ryan Xu's n = 70 packing as Evan Daniel and PingYou Ltd
    # improved it (the 11 November review's F9 and F10).
    237: Credit(
        (OZDEN,),
        (),
        "Doğa Özden’s packing from two copies of a band of the tilted squares of Ryan Xu’s "
        "n = 70 packing as Evan Daniel and PingYou Ltd improved it, below Nate "
        "Chaoweeraprasit’s SQUISH packing as Francisco Couzo and Mykhailo Polkovskyi refined "
        "it",
    ),
    # T-174's regularization of T-151's packing, measured one to one, no square moved
    # beyond 1e-12 (the 14 October review of PR 574).
    238: Credit(
        (SQUISH,),
        (PINGYOU,),
        "PingYou Ltd’s tighter certificate of Nate Chaoweeraprasit’s SQUISH packing "
        "composed from SQUISH’s own n = 305 and n = 154 packings",
    ),
    # T-174's regularization of T-151's packing re-solved, measured one to one, no square
    # moved beyond 1.5e-4 (the 14 October review of PR 574).
    239: Credit(
        (SQUISH,),
        (PINGYOU,),
        "PingYou Ltd’s exact re-solve of Nate Chaoweeraprasit’s SQUISH packing composed "
        "from SQUISH’s n = 209 packing as Siddharth Gupta refined it and its own n = 240 "
        "packing",
    ),
    # The pass of 7 December 2026 (think-kfx0): Evan Daniel's issue 1135 (T-349), a new
    # arrangement at 234 with no public start, 1.83e-2 below T-101/T-155 and refuting the
    # catalogued conjectured optimum (29 + sqrt(7))/2.
    234: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 234, below David Ellsworth’s packing and refuting "
        "its conjectured optimum (29 + √7)/2",
    ),
    # The pass of 7 December 2026 (think-kfx0): Evan Daniel's issue 1135 (T-350), a new
    # arrangement at 240 with no public start, 5.09e-3 below T-174.
    240: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 240, below PingYou Ltd’s refinement of Evan "
        "Daniel’s exact optimum of Francisco Couzo’s packing",
    ),
    241: Credit(
        (OSTASHEV,),
        (COUZO,),
        "Francisco Couzo’s continuation of Daniil Ostashev’s n = 241 packing",
    ),
    # T-193 of T-174 of T-146, which regularized SQUISH's packing as Mishapolk refined it.
    258: _exact_form(
        SQUISH,
        ("Mishapolk", DANIEL, PINGYOU),
        "his display regularization of Nate Chaoweeraprasit’s SQUISH",
        refined=" as Mishapolk refined it",
    ),
    # T-337 adopts GeiserX's distinct n = 259 construction with de Winter's refinement.
    259: Credit(
        ("Sergio Fernández Rubio",),
        (DE_WINTER,),
        "Joost de Winter’s rational refinement of Sergio Fernández Rubio’s tilted-band "
        "construction",
    ),
    # T-269 (adopted on 6 November 2026, the day after T-265), Evan Daniel's new packing of
    # issue 914, which his fault-line composer built around the tilted island of his issue 845
    # packing, half-turned and raised one unit, the frame rebuilt: one to one with neither
    # T-265's nor T-257's packing under any symmetry (the 5 November review's F8), so a new
    # arrangement with that packing's credit, Kirill Tymchishin's Kaggle s(260) the start.
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-318).
    260: Credit(
        (DANIEL,),
        (POLKOVSKYI,),
        "Mykhailo Polkovskyi’s further arrangement of Evan Daniel’s packing built by his "
        "fault-line composer",
    ),
    # The pass of 7 December 2026 (think-kfx0): Evan Daniel's issue 1135 (T-351), a new
    # arrangement at 261 with no public start (disclosed non-KKT), 7.75e-3 below T-174.
    # T-400 (14 December 2026, think-guq9): Joost de Winter's issue 1223 refinement of
    # Evan Daniel's T-351 arrangement at 261 (1.813e-11 below T-351).
    261: Credit(
        (DANIEL,),
        (DE_WINTER,),
        "Joost de Winter’s refinement of Evan Daniel’s T-351 arrangement at 261",
    ),
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-319).
    # The owner's answer of 17 November 2026 (think-bx2a): "de Winter, improved by
    # Polkovskyi", as measured one to one with de Winter's issue 1007 packing (T-312).
    262: Credit(
        (DE_WINTER,),
        (POLKOVSKYI,),
        "Mykhailo Polkovskyi’s further arrangement of Joost de Winter’s band packing, the "
        "first below the Kingbird catalogue’s 16 + √2/2 at 262 the record adopts",
    ),
    # The pass of 15 December 2026 (Wave 3): Evan Daniel's issue 1243 (T-407), a new
    # arrangement at 292, 9.62e-4 below T-323 (not one to one, zero shared tilts; search
    # start credited to Joost de Winter and Mishapolk in provenance notes).
    292: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 292 (issue 1243), from a search started from "
        "Joost de Winter and Mishapolk’s packing",
    ),
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-324).
    # T-370 (adopted on 7 December 2026, think-36ui): GeiserX's packing refined and
    # certified by Joost de Winter in issue #1037.
    # T-574 (adopted on 28 December 2026, Wave 6 PR 4, think-9g32): Joost de Winter's
    # exact Q(sqrt(2)) packing at 295 (issue #1449), side (17 + 13*sqrt(2))/2.
    295: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s exact Q(sqrt(2)) packing at 295 (issue 1449)",
    ),
    263: Credit(
        ("Sergio Fernández Rubio",),
        (DE_WINTER,),
        "Joost de Winter’s quadratic certificate of Sergio Fernández Rubio’s packing",
    ),
    # T-355 (7 December 2026) superseded T-346 at 264; T-390 (11 December 2026,
    # think-79k7) supersedes T-355 with Joost de Winter's new arrangement descending
    # from T-333 (n = 299), 1.880e-3 below T-355.
    264: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s new arrangement descending from T-333 (n = 299)",
    ),
    267: _couzo("Xu"),
    # T-289 (adopted on 11 November 2026), Doğa Özden's issue 945: a new arrangement relative
    # to his own T-276, 125 squares beyond a tenth, found by transplant search from a strip cut
    # of PingYou Ltd's n = 302 packing, which the 11 November review's cut model fits over most
    # of the box (F8, F10).
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-320).
    # The pass of 20 November 2026 (think-78aj): Joost de Winter's issue 1021 (T-331), nine
    # diagonal slices of Daniil Ostashev's 129 and PingYou Ltd's 153 and 302; a new
    # arrangement relative to T-320's packing, 46 squares beyond a tenth, and to T-289's, 56.
    268: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s packing of nine diagonal slices of Daniil Ostashev’s and PingYou "
        "Ltd’s published packings",
    ),
    # T-297 (adopted in the pass of 13 November 2026), Doğa Özden's issue 967: a new
    # arrangement relative to his own T-296's packing, 53 squares beyond a tenth, and to
    # T-290's, 127, found by his lab's column-band designer. The issue says the designer used
    # no donor packing and names as the band's source packing PingYou Ltd's n = 207 packing,
    # Ryan Xu's n = 70 packing as Evan Daniel and PingYou Ltd improved it, and his own n = 179
    # packing of issue 954 (the 12 November review's F9 and F10), so the phrase names them as
    # T-296's did, with their improvers. T-296, adopted on 12 November, was his earlier band
    # packing of issue 962, and T-290 before it his packing from a strip cut of Evan Daniel's
    # n = 304 packing (F7). The phrase ends "below his earlier packing", as 179's does: the
    # adoption sentence follows it with the new house's id, so naming issue 962 there read
    # as if T-297 were that issue's.
    269: Credit(
        (OZDEN,),
        (),
        "Doğa Özden’s column-band packing, whose band he credits to PingYou Ltd’s n = 207 "
        "packing, Ryan Xu’s n = 70 packing as Evan Daniel and PingYou Ltd improved it and "
        "his own n = 179 packing of issue 954, below his earlier packing",
    ),
    # Issue 703's packing, another arrangement of the design of issue 500's packing, which
    # T-174 refines to 1e-30: 15 squares beyond a tenth under the identity (the 21 October
    # review), found from issue 500's packing, which the issue credits as the ultimate
    # start. As at 308, Daniel is the finder and the start's author is named in the
    # sentence, not in the structured fields.
    # T-283 (adopted on 9 November 2026), Doğa Özden's further arrangement of T-224's
    # packing, one to one with it under the identity, 1 square beyond a tenth (the 9
    # November review of issues 935 and 936).
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-321).
    # The pass of 20 November 2026 (think-78aj): Joost de Winter's issue 1022 (T-332), the
    # 270-square packing of Asterios Panoras's compilation re-optimized by regions; a new
    # arrangement relative to T-321's packing, 94 squares beyond a tenth, and to T-283's.
    270: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s re-optimization by regions of the 270-square packing in Asterios "
        "Panoras’s public Kaggle compilation",
    ),
    # Evan Daniel's tilt-swap from the register's witness (T-186's tightening of issue 561's
    # packing): issue 561's arrangement continued, three squares beyond a tenth (RV-2 of the
    # 19 October review), which issue 664 first called a refinement of Couzo's packing of
    # SQUISH's. The author's comment of 20 October (issuecomment-6302892909) says he meant a
    # different local minimum and asks to be the finder, with both credited as the start,
    # the issue 673 reading, as at 146, 236 and 308.
    # The pass of 15 December 2026 (Wave 3): Evan Daniel's issue 1243 (T-406), a new
    # from-scratch uneven-arm pinwheel arrangement at 271, 1.15e-3 below T-352.
    # The pass of 19 December 2026 (Wave 2A): Joost de Winter's issue 1277 (T-432), a new
    # 6x6 pinwheel arrangement at 271, 2.284e-3 below T-406 (not one to one, 58 squares
    # moved beyond 0.1, zero shared tilts), inspired by Evan Daniel's uneven pinwheels.
    271: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s new 6x6 pinwheel arrangement at 271 (issue 1277), inspired by "
        "Evan Daniel’s uneven pinwheels",
    ),
    # T-174's regularization of T-151's packing, as T-171 re-solved it, measured one to
    # one, no square moved beyond 1.5e-4 (the 14 October review of PR 574).
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-322).
    272: Credit(
        (POLKOVSKYI,),
        (),
        "Mykhailo Polkovskyi’s packing, below PingYou Ltd’s exact re-solve of Nate "
        "Chaoweeraprasit’s SQUISH packing",
    ),
    # The pass of 7 December 2026 (think-kfx0): Evan Daniel's issue 1135 (T-353), a new
    # arrangement at 273 with no public start, 5.81e-3 below T-174.
    273: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s new arrangement at 273, below PingYou Ltd’s refinement of Evan "
        "Daniel’s exact optimum of Francisco Couzo’s packing",
    ),
    # Before the pass of 18 November 2026: Evan Daniel's display regularization of Nate
    # Chaoweeraprasit's SQUISH packing (T-146), _regularized(SQUISH, ...).
    # T-271 (adopted on 5 November 2026), Evan Daniel's new packing of issue 914, a composer
    # build whose gadget donors were not recorded: one to one with T-257's under no symmetry,
    # 193 squares beyond a tenth (the 5 November review).
    293: Credit(
        (DANIEL,),
        (),
        "Evan Daniel’s packing built by his fault-line composer after Chris Deotte’s "
        "multi-gadget fault DP",
    ),
    # Before the pass of 18 November 2026: Evan Daniel's exact form (T-193),
    # _exact_form(XU, ...).
    # T-299 (adopted in the pass of 14 November 2026), Joost de Winter's issue 977: the layout
    # of T-174's packing, Francisco Couzo's as Evan Daniel and PingYou Ltd improved it, with a
    # double step in each staircase taken from his own 132 and 157 pinwheels and the band's
    # lean changing direction once; a new arrangement relative to T-174's packing, 55
    # squares beyond a tenth. The issue asks that it be credited to him as a packing that
    # builds on T-174, so the phrase names the layout's finder and its improvers.
    # T-370 (adopted on 7 December 2026, think-36ui): GeiserX's primary layout with 66
    # lower squares from Asterios Panoras's v17 compilation, refined and certified by
    # Joost de Winter in issue #1037.
    297: Credit(
        ("Sergio Fernández Rubio",),
        (DE_WINTER,),
        "Joost de Winter’s exact certificate of Sergio Fernández Rubio’s packing (with 66 "
        "lower squares from Asterios Panoras’s compilation)",
    ),
    # T-390 (11 December 2026, think-79k7): Joost de Winter's issue 1198 new arrangement
    # at 298 descending from T-333 (n = 299), 1.294e-3 below T-101.
    298: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s new arrangement descending from T-333 (n = 299)",
    ),
    # T-263 (adopted on 4 November 2026), Doğa Özden's further arrangement of issue 893 of
    # T-258's packing, one to one with it under the identity (the 4 November review): the
    # packing's finder stays Evan Daniel, whose packing of his update to issue 824 came from
    # his T-248 packing, which his implementation of Chris Deotte's fault-line DP built from
    # Deotte's public Kaggle s(334) packing, and Özden is its improver, as issue 893 asks
    # (the review's F8).
    # T-277 (adopted on 9 November 2026), Doğa Özden's further arrangement of his own
    # T-263 arrangement, 12 squares beyond a tenth under the identity assignment, not one
    # to one by nearest centres only through the bottom row's slide (the 9 November
    # review's F6).
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-325).
    # The pass of 20 November 2026 (think-78aj): Joost de Winter's issue 1031 (T-333),
    # diagonal slices of the 372- and 335-square packings in Panoras's compilation; a new
    # arrangement relative to every packing the record holds at 299 (the 18 November
    # review), its two tilted groups each sharing the band of the houses since T-248.
    299: Credit(
        (DE_WINTER,),
        (),
        "Joost de Winter’s packing of diagonal slices of the 372- and 335-square packings "
        "in Asterios Panoras’s public Kaggle compilation",
    ),
    # Evan Daniel's exact form (T-193, of T-186 by its item) of issue 583's continuation of
    # PingYou Ltd's arrangement, padded (T-186's regularization of T-181; RT-4).
    302: Credit(
        (PINGYOU,),
        (COUZO, POLKOVSKYI, DANIEL),
        "Evan Daniel’s exact form of Mykhailo Polkovskyi’s tighter certificate of Francisco "
        "Couzo’s continuation of PingYou Ltd’s n = 302 arrangement",
    ),
    # T-272 (adopted on 5 November 2026), Evan Daniel's new packing of issue 914, a composer
    # build whose gadget donors were not recorded: one to one with T-240's under no symmetry,
    # 124 squares beyond a tenth (the 5 November review).
    # T-278 (adopted on 9 November 2026), Doğa Özden's further arrangement of T-272's
    # packing, one to one with it under the identity, 5 squares beyond a tenth (the 9
    # November review).
    # T-401 (14 December 2026, think-lgv0): Joost de Winter's issue 1223 refinement of
    # Doğa Özden's T-278 further arrangement of Evan Daniel's T-272 packing at 303
    # (3.482e-12 below T-278, from Alex Chilton's public Kaggle output).
    303: Credit(
        (DANIEL,),
        (OZDEN, DE_WINTER),
        "Joost de Winter’s refinement of Doğa Özden’s T-278 further arrangement of Evan "
        "Daniel’s T-272 fault-line packing (after Chris Deotte’s fault DP)",
    ),
    # T-273 (adopted on 5 November 2026), Evan Daniel's new packing of issue 914, a composer
    # build whose gadget donors were not recorded: one to one with T-242's under no symmetry,
    # 66 squares beyond a tenth (the 5 November review).
    # T-369 (adopted on 7 December 2026, think-3iqa): Joost de Winter's issue 1063 rational
    # enclosure of Evan Daniel's packing.
    # T-575 (adopted on 28 December 2026, Wave 6 PR 4, think-764l): Nevska (Jeoffrey Dewever)'s
    # exact rational packing at 304 (issue #1443, submitted by Joost de Winter, CC BY 4.0).
    304: Credit(
        (DEWEVER,),
        (),
        "Nevska (Jeoffrey Dewever)’s exact rational packing at 304 (issue 1443)",
    ),
    # T-336 (21 November 2026, think-kzwl), de Winter's issue-1052 refinement of the
    # Kodaj-JoeGun arrangement from Chilton's public compilation. The measured comparison
    # with T-309 preserves its finder and preceding improver; the new source is external
    # to this project, as its bibliography lineage states.
    305: Credit(
        (KODAJ,),
        (JOEGUN, DE_WINTER),
        "Joshua Levy’s regularization of Tomáš Kodaj’s packing as JoeGun and "
        "Joost de Winter refined it, using Evan Daniel’s method",
    ),
    # The pass of 15 December 2026 (Wave 3): Evan Daniel's issue 1243 (T-408), a new
    # arrangement at 306, 5.36e-4 below T-174 (not one to one, zero shared tilts; search
    # start credited to Francisco Couzo in provenance notes).
    # The pass of 19 December 2026 (Wave 2A): Joost de Winter's issue 1277 (T-433), a
    # 1-to-1 refinement of Evan Daniel's T-408 arrangement at 306 (max move 0.00827, max
    # turn 0.538 deg, 13 shared tilts), 6.711e-8 below T-408 (within_margin: false,
    # 3.74e11x T-408's contraction margin).
    306: Credit(
        (DANIEL,),
        (DE_WINTER,),
        "Joost de Winter’s refinement of Evan Daniel’s T-408 arrangement at 306 (issue 1277)",
    ),
    # T-256 (adopted on 31 October 2026), Francisco Couzo's refinement of ntumlnoob's Kaggle
    # notebook packing, through his a5a5d76 certificate (T-255), which the 31 October review
    # measured one to one with it, none beyond 0.0167.
    # T-279 (adopted on 9 November 2026), Doğa Özden's further arrangement of T-256's
    # packing, one to one with it under the identity, 5 squares beyond a tenth (the 9
    # November review).
    # The pass of 18 November 2026 (think-i38n): Mykhailo Polkovskyi's issue 1009 (T-326).
    307: Credit(
        (NTUMLNOOB,),
        (COUZO, OZDEN, POLKOVSKYI),
        "Mykhailo Polkovskyi’s re-solve of Doğa Özden’s further arrangement of Francisco "
        "Couzo’s refinement of ntumlnoob’s Kaggle notebook packing",
    ),
    # T-174's regularization of T-141's packing, 25 squares moved beyond 1e-3, one to one;
    # that it is that packing is the source's statement (the 14 October review of PR 574).
    # Issue 689's packing, another arrangement of the two-wedge design (15 squares beyond a
    # tenth of #489's, the 20 October review), found from issue 481's n = 307 packing, which
    # the issue credits as the ultimate start. Fang is named in the sentence as the design's
    # author, as the earlier house's credit named him, and not in the structured fields,
    # which is the owner's open decision under think-a95t (RW-1 of that review).
    # The pass of 15 December 2026 (Wave 3): Evan Daniel's issue 1243 (T-409), a new
    # from-scratch uneven-arm pinwheel arrangement at 308, 2.14e-3 below T-354.
    # The pass of 19 December 2026 (Wave 2A): Joost de Winter's issue 1277 (T-434), a
    # further arrangement of Evan Daniel's T-409 pinwheel at 308 (1-to-1 centres, 10 squares
    # moved beyond 0.1, 119 turned beyond 1 deg, two contact changes), 1.669e-4 below T-409
    # (within_margin: false).
    308: Credit(
        (DANIEL,),
        (DE_WINTER,),
        "Joost de Winter’s further arrangement of Evan Daniel’s T-409 uneven-arm pinwheel "
        "at 308 (issue 1277)",
    ),
}


class AdoptionError(ValueError):
    """The record cannot be moved as asked: a count, a source or a reader is missing."""


# ------------------------------------------------------------------------- reading


def _split(text: str) -> tuple[str, str, str]:
    """The record's opening fence, its front matter and the rest from the closing fence."""
    if not text.startswith("---\n"):
        raise AdoptionError("case record has no front matter")
    end = text.index("\n---\n", 4)
    return "---\n", text[4 : end + 1], text[end + 1 :]


def _packing(front: str) -> dict[str, Any]:
    return dict(safe_load(front)["packing"])


def _block_span(front: str, key: str) -> tuple[int, int]:
    """Where `packing.<key>` sits in the front matter, from its line to the next key's."""
    match = re.search(rf"^  {key}:", front, re.MULTILINE)
    if match is None:
        raise AdoptionError(f"front matter has no packing.{key}")
    following = re.search(r"^(  [a-z_]+:|[a-z_]+:)", front[match.end() :], re.MULTILINE)
    return match.start(), match.end() + following.start() if following else len(front)


def _dump(key: str, value: Any) -> str:
    text = yaml.safe_dump(
        {"packing": {key: value}}, sort_keys=False, allow_unicode=True, width=WIDTH
    )
    return text.split("\n", 1)[1]


def _replace(front: str, key: str, value: Any) -> str:
    start, end = _block_span(front, key)
    return front[:start] + _dump(key, value) + front[end:]


def _append(front: str, key: str, items: Sequence[Any]) -> str:
    """Append list items to `packing.<key>`, leaving the existing items' text alone."""
    if not items:
        return front
    start, end = _block_span(front, key)
    block = front[start:end]
    if block.rstrip().endswith("[]"):
        return front[:start] + _dump(key, list(items)) + front[end:]
    added = _dump(key, list(items)).split("\n", 1)[1]
    if not block.endswith("\n"):
        raise AdoptionError(f"packing.{key} does not end a line")
    return front[:end] + added + front[end:]


@cache
def _register() -> tuple[Mapping[str, Any], ...]:
    return tuple(select_houses.load_results())


def display(side: exact_sides.Side) -> str:
    """A side as prose shows it: exact where it ends within sixteen places, else rounded up;
    an algebraic side never ends, and is rounded up."""
    if isinstance(side, exact_sides.Algebraic):
        return select_houses.ceiling(side)
    for places in range(PLACES + 1):
        if (side * 10**places).denominator == 1:
            return select_houses.ceiling(side, places) if places else str(side.numerator)
    return select_houses.ceiling(side)


def _bibliography() -> Mapping[str, Mapping[str, Any]]:
    return _keyed(BIBLIOGRAPHY.read_text(encoding="utf-8"), "key")


def _covering(key: str, n: int) -> Mapping[str, Any]:
    """`coverage_source` in the register on disk, parsed and looked up once for each text."""
    return _covered(COVERAGE.read_text(encoding="utf-8"), key, n)


@cache
def _covered(text: str, key: str, n: int) -> Mapping[str, Any]:
    return coverage_source(_listed(text), key, n)


def coverage_source(
    sources: Sequence[Mapping[str, Any]], key: str, n: int
) -> Mapping[str, Any]:
    """The coverage register's entry for the source key `key` whose scope holds `n`.

    A source key can have more than one entry. Francisco Couzo's release of 11 October
    has two: its beyond-horizon rows read a claims record that holds only the claims
    beyond the corpus, and `check_source_coverage` holds a selected override of a source
    with a claims record to that record's print, so its in-corpus counts are an entry of
    their own. A key with one entry is that entry, as the register is keyed elsewhere.
    """
    found = [source for source in sources if str(source["source_key"]) == key]
    if len(found) > 1:
        found = [
            source for source in found if n in select_houses.scope_values(dict(source["scope"]))
        ]
    if len(found) != 1:
        raise AdoptionError(f"n={n}: {len(found)} coverage entries of {key} hold this count")
    return found[0]


@cache
def _listed(text: str) -> tuple[Mapping[str, Any], ...]:
    """A register's `sources` in order, parsed once for each text the file has held."""
    return tuple(safe_load(text)["sources"])


@cache
def _keyed(text: str, key: str) -> Mapping[str, Mapping[str, Any]]:
    """A register's `sources` by `key`, parsed once for each text the file has held."""
    return {str(source[key]): source for source in _listed(text)}


# ------------------------------------------------------------------------- the move


@dataclass(frozen=True)
class Move:
    """One count's adoption: the selection, the house and the record as it stood before."""

    selection: select_houses.Selection
    house: select_houses.Candidate
    packing: Mapping[str, Any]
    #: The case record's complete text before the move, which `rewrite` rewrites.
    text: str

    @property
    def n(self) -> int:
        return self.selection.n

    @property
    def side(self) -> exact_sides.Side:
        """The house's exact side, which this writer states: a fraction, or since 23 October
        2026 an algebraic side, the one root of its minimal polynomial (`exact_form`)."""
        return self.house.side

    @property
    def algebraic(self) -> bool:
        return isinstance(self.house.side, exact_sides.Algebraic)


def rational(side: exact_sides.Side) -> Fraction:
    """A side the rule of 15 October's prose quotes beside a house: rational wherever that
    rule wrote it, since it left every algebraic certificate out."""
    if isinstance(side, exact_sides.Algebraic):
        raise AdoptionError(
            f"the rule of 15 October quoted rational sides, not {exact_sides.literal(side)}"
        )
    return side


def exact_form(side: exact_sides.Side) -> str:
    """A house's side as its two lanes write it exactly: the fraction, or an algebraic side
    as `exact_sides.form` writes it, `root(p, low, high)` or, of degree two, its closed
    form `(a+b*sqrt(d))/c`, which `select_houses.parse_case` and
    `regularize_evand.verified_bound` read back as that side."""
    if isinstance(side, exact_sides.Algebraic):
        return exact_sides.form(side)
    return houses.legacy.literal(side)


def form_side(form: object) -> exact_sides.Side | None:
    """The side a lane's exact form states, where it is a fraction or a house's root form;
    None for any other form, such as a closed form a case wrote before its adoption."""
    text = str(form or "").strip()
    try:
        return Fraction(text)
    except ValueError:
        pass
    try:
        return exact_sides.read_form(text)
    except exact_sides.ExactSideError:
        return None


@cache
def _claims(path: Path) -> Mapping[int, str]:
    """A source's claims reparsed from its retained record, once a run: the records are
    retained evidence, which an adoption reads and never writes."""
    from devtools.check_source_coverage import load_claims  # noqa: PLC0415

    return load_claims(path)


#: The most places a house's side is printed at to stay below the house it replaces: 40
#: until 17 October 2026, when T-174's 68 came in 4.58e-61 below Seth Rehwaldt's exact
#: 59-place print (T-118), which 40 places tie.
MAX_PLACES = 72


def shown(side: exact_sides.Side, above: object = None) -> str:
    """A house's side rounded up at sixteen places, or at the fewest more that print it
    strictly below `above`, the reported value of the house it replaces, where sixteen
    would tie the two: PingYou Ltd's n = 105 re-solve (T-170) is 1.08e-19 below Francisco
    Couzo's certificate (T-130), and both round up to 10.7893037837481589."""
    printed = select_houses.ceiling(side)
    if above is None:
        return printed
    bar = Fraction(Decimal(str(above)))
    places = PLACES
    while side < bar and Fraction(Decimal(printed)) >= bar and places < MAX_PLACES:
        places += 1
        printed = select_houses.ceiling(side, places)
    return printed


def printed_at(value: object, side: exact_sides.Side) -> bool:
    """Whether `value` prints `side`: the side itself, or rounded up at its own places, at
    sixteen or more (`shown`)."""
    text = str(value)
    if Fraction(Decimal(text)) == side:
        return True
    places = len(text.partition(".")[2])
    return places >= PLACES and text == select_houses.ceiling(side, places)


def _above(move: Move) -> object:
    """The reported value of the house the move replaces, where the record states one."""
    return (move.packing.get("reported_upper_bound") or {}).get("value")


def _value(candidate: select_houses.Candidate, above: object = None) -> str:
    """The reported value: the source's print where its coverage claims record holds one.

    `check_source_coverage` holds a selected source that declares a claims record to the
    side that record prints; every other house is reported at its exact side as `shown`
    prints it against `above`, the house it replaces, as the verified lane writes it.
    """
    source = _covering(candidate.source_key, candidate.n)
    if source.get("claims_record"):
        printed = _claims(ROOT / str(source["claims_record"])).get(candidate.n)
        if printed is None or Fraction(Decimal(printed)) != candidate.side:
            raise AdoptionError(
                f"n={candidate.n}: {source['id']}'s claims record does not print the exact side"
            )
        return printed
    return shown(candidate.side, above)


def words(iso: str) -> str:
    """An ISO date as prose writes it: ``2026-10-12`` is ``12 October 2026``."""
    day = date.fromisoformat(iso)
    return f"{day.day} {day:%B %Y}"


def day_words(n: int) -> str:
    """The day the count's house was adopted, as prose writes it: ``12 October 2026``."""
    return words(houses.adopted_on(n))


def _sci(value: Fraction) -> str:
    return f"{float(value):.2e}"


def _join(names: Sequence[str]) -> str:
    names = list(names)
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _results_holding(evidence: Sequence[str], n: int) -> list[str]:
    """The register entries whose evidence the case's bound cites, at `n`."""
    wanted = set(evidence)
    found = []
    for entry in _register():
        scope = select_houses.scope_values(dict(entry["scope"]))
        if n in scope and wanted & set(entry.get("evidence") or ()):
            found.append(str(entry["id"]))
    return found


#: Credited handles prose writes as the person's name, as the register's prose does.
PROSE_NAMES = {"ry-xu": "Ryan Xu"}
#: The credited name for a handle a record written before 14 October 2026 carries in a
#: name field, so a note built from an earlier house names the person (epistemics.md,
#: People and projects, never tools).
RECORD_NAMES = {"ry-xu": XU}
#: The ry-xu section's heading and lead as records written before 14 October 2026 carry
#: them (`register_ryxu_reports.FORMER_SECTION`), and as the record names its finder now.
FORMER_PROSE = (
    (re.compile(r"\n## The ry-xu construction\n"), "\n## The Xu construction\n"),
    (re.compile(r"\nry-xu reports \((T-\d{3})\)"), r"\nRyan Xu reports (\1)"),
)


#: A name field's item that gives the handle, in front matter an earlier record wrote.
FORMER_NAME_FIELD = re.compile(r"(\n(\s*)(?:claimed_by|found_by|improved_by):\n\2- )ry-xu\n")


#: The prover a record written before the attribution migration of 13 to 20 October 2026
#: names by handle in a lower bound, with the credited name that replaced it
#: (attribution.md), and the same handle's possessive in that lower bound's note.
FORMER_PROVERS = {"wand125": "Hosono", "squarepacker (Ryu Sungjoon)": "Ryu Sungjoon"}
FORMER_NOTE_NAMES = ((re.compile(r"(?<![\w/@\[-])wand125's"), "Hosono's"),)


def _named_lower(layer: object) -> object:
    """A lower-bound layer with its prover and note credited as the record credits them
    now, so a replayed earlier layer that differs only by the migrated name is the same
    layer (`refreshed`)."""
    if not isinstance(layer, Mapping):
        return layer
    named = dict(cast("Mapping[str, Any]", layer))
    provers = named.get("proved_by")
    if isinstance(provers, list):
        named["proved_by"] = [FORMER_PROVERS.get(str(name), name) for name in provers]
    note = named.get("note")
    if isinstance(note, str):
        for pattern, replacement in FORMER_NOTE_NAMES:
            note = pattern.sub(replacement, note)
        named["note"] = note
    return named


def _named_fields(front: str) -> str:
    """Front matter whose name fields credit the finder by name where an earlier record
    gave the handle; every other item's text is left alone."""
    return FORMER_NAME_FIELD.sub(rf"\1{XU}\n", front)


def _named_prose(text: str) -> str:
    """`text` with the ry-xu section crediting its finder by name, not by handle."""
    for pattern, replacement in FORMER_PROSE:
        text = pattern.sub(replacement, text)
    return text


def _person(name: object) -> str:
    """A credited name as prose writes it, without the handle in parentheses."""
    text = re.sub(r"\s*\([^)]*\)$", "", str(name))
    return PROSE_NAMES.get(text, text)


def _earlier(packing: Mapping[str, Any]) -> list[str]:
    """The register entries the case's earlier verified ceiling rests on."""
    evidence = list(packing["verified_upper_bound"].get("evidence") or ())
    return _results_holding(evidence, packing["n"])


def _holder(packing: Mapping[str, Any]) -> str:
    """The earlier house, said the way the record credits it."""
    upper = packing["reported_upper_bound"]
    finders = [_person(name) for name in upper.get("found_by") or ()]
    improvers = [_person(name) for name in upper.get("improved_by") or ()]
    evidence = list(packing["verified_upper_bound"].get("evidence") or ())
    if "E-basic-grid-upper" in evidence:
        return "the trivial grid"
    text = _join(finders) + "’s packing" if finders else "the catalogue’s packing"
    if improvers:
        text += f", improved by {_join(improvers)}"
    results = _earlier(packing)
    if results:
        text += f" ({', '.join(results)})"
    return text


def plan(
    selections: Mapping[int, select_houses.Selection] | None = None,
    texts: Mapping[int, str] | None = None,
) -> list[Move]:
    """Every count whose derived house is below its case and is one this adoption houses.

    Each move carries its case record's text, read from the frontier unless `texts` holds
    the count, as a replay of the retained prior state passes it. A count staged in
    `select_houses.PENDING_ADOPTION` for the house the selection names is no move here
    until its bead's pull request takes it off the list. A house whose regularization item
    is owed a correction (`select_houses.CORRECTIONS_OWED`) is refused until the item is
    corrected, so its uncorrected credit is never written (review B1 of #658).
    """
    selections = select_houses.select() if selections is None else selections
    moves = []
    for n, selection in sorted(selections.items()):
        if selection.house is None:
            continue
        house = selection.house
        staged = select_houses.PENDING_ADOPTION.get(n)
        if staged is not None and staged.house == house.result:
            # Owed to the staged bead's pull request, which takes the count off the list
            # and then adopts it here.
            continue
        if (owed := select_houses.owed_correction(n, house)) is not None:
            # The credit this writes is the item's `of`, which a review measured to be
            # wrong here: the adoption waits for the correction (review B1 of #658).
            raise AdoptionError(
                f"n={n}: {house.result}'s regularization item names {owed.named} as the "
                f"packing it solves, which {owed.measured_in} measured to be {owed.measured}; "
                f"correct the item first ({owed.bead}, select_houses.CORRECTIONS_OWED)"
            )
        if not select_houses.writable(house):
            if not house.algebraic:
                raise AdoptionError(
                    f"n={n}: {house.result} has an exact-side reader but no supported "
                    "house writer; stage the count as no writer under its owning bead "
                    "(select_houses.PENDING_ADOPTION)"
                )
            raise AdoptionError(
                f"n={n}: the house is {house.result}'s algebraic side, and no derived "
                "number-field fact and receipt hold it (upper_bound_houses.FIELD_COUNTS); "
                "stage the count as no writer under the writer's bead "
                "(select_houses.PENDING_ADOPTION)"
            )
        if houses.ADOPTED.get(n) != house.result:
            raise AdoptionError(
                f"n={n}: the house is {house.result}, which upper_bound_houses does not draw "
                "here; add its packet and the count to upper_bound_houses first"
            )
        if house.result not in RESULTS or n not in CREDITS:
            raise AdoptionError(f"n={n}: no prose or credit for {house.result}")
        if texts is not None and n in texts:
            text = texts[n]
        else:
            text = select_houses.case_path(n).read_text(encoding="utf-8")
        moves.append(Move(selection, house, _packing(_split(text)[1]), text))
    return moves


def _source_url(key: str, n: int) -> str:
    return str(_covering(key, n)["url"])


def reported_bound(move: Move) -> dict[str, Any]:
    house, credit = move.house, CREDITS[move.n]
    bibliography = _bibliography()[house.source_key]
    origin = houses.source_for(move.n).origin(move.n)
    replaced = move.packing["reported_upper_bound"]
    known: dict[str, Any] = {
        "analytically_optimized": None,
        "construction_method": "unknown",
        "tilt_angles_deg": None,
    }
    if credit.same_packing:
        known = {field: replaced.get(field, known[field]) for field in PACKING_FACTS}
    if credit.construction is not None:
        known["construction_method"] = credit.construction
    side = move.side
    algebraic = isinstance(side, exact_sides.Algebraic)
    return {
        "value": _value(house, _above(move)),
        "exact_form": exact_form(side),
        "evidence": list(house.report_evidence),
        "algebraic_degree": side.degree if algebraic else 1,
        "minimal_polynomial": (
            f"{exact_sides.polynomial_text(side.polynomial)}=0" if algebraic else None
        ),
        "analytically_optimized": known["analytically_optimized"],
        "catalogue_rigid": "not-stated",
        "construction_method": known["construction_method"],
        "tilt_angles_deg": known["tilt_angles_deg"],
        "found_by": list(credit.found_by),
        "found_year": (
            credit.found_year
            if credit.found_year is not None
            else date.fromisoformat(house.published).year
        ),
        "improved_by": list(credit.improved_by),
        "catalogue_pictured": False,
        "source_key": house.source_key,
        "source_date": str(bibliography["dated"]),
        "retrieved_date": origin.retrieved,
        "witnesses": [f"W-known-best-n{move.n:03d}"],
    }


def verified_bound(move: Move) -> dict[str, Any]:
    return {
        "value": shown(move.side, _above(move)),
        "exact_form": exact_form(move.side),
        "evidence": list(move.house.confirming_evidence),
    }


#: A history note this adoption wrote, and the day its house stopped being the ceiling.
HELD_UNTIL = re.compile(r"^Earlier house .*, the case’s ceiling (?:from .* )?until (.+?);")


def held_since(packing: Mapping[str, Any]) -> str | None:
    """The day the record's house became its ceiling, where an earlier note dates it.

    When an earlier pass adopted the house, its note on the house before says until when
    that one held, which is the day this one began; a house no pass of this adoption
    wrote has no such note, and its start is not stated.
    """
    days = [
        match.group(1)
        for note in packing.get("priority_notes") or ()
        if (match := HELD_UNTIL.match(" ".join(str(note.get("claim") or "").split())))
    ]
    return days[-1] if days else None


def history_note(move: Move) -> dict[str, Any]:
    upper = move.packing["reported_upper_bound"]
    claimed = [*(upper.get("found_by") or ()), *(upper.get("improved_by") or ())]
    since = held_since(move.packing)
    held = f"from {since} until" if since else "until"
    earlier = f"{upper['value']} from {upper['source_key']}"
    if _lanes_differ(move.packing):
        results = ", ".join(_earlier(move.packing)) or "its verified evidence"
        earlier = (
            f"{_ceiling(move.packing)} from {results} (reported as {upper['value']} from "
            f"{upper['source_key']})"
        )
    return {
        "claim": (
            f"Earlier house {earlier}, the case’s ceiling {held} {day_words(move.n)}; its "
            "certificate and replay remain retained."
        ),
        "claimed_by": [RECORD_NAMES.get(str(name), str(name)) for name in claimed],
        "published": upper.get("source_date"),
        "year": upper.get("found_year"),
    }


def _roster(move: Move) -> list[str]:
    """Every confirmed certificate's evidence at the count, selected or not."""
    wanted: list[str] = []
    for candidate in move.selection.candidates:
        wanted.extend(candidate.report_evidence)
        wanted.extend(candidate.confirming_evidence)
    return list(dict.fromkeys(wanted))


def _resource(move: Move) -> dict[str, Any]:
    packet = houses.source_for(move.n).packet
    resources = ROOT / "resources"
    local = packet.relative_to(resources if packet.is_relative_to(resources) else REPO)
    return {
        "key": move.house.source_key,
        "role": "upper-bound-report",
        "local": local.as_posix(),
        "url": _source_url(move.house.source_key, move.n),
        "retrieved": True,
    }


def front_matter(move: Move, front: str) -> str:
    packing = move.packing
    withdrawn = not conjecture_stands(packing, move.house.side)
    front = _named_fields(front)
    reviewed = f"  source_reviewed: '{houses.adopted_on(move.n)}'"
    front = re.sub(r"^  source_reviewed: .*$", reviewed, front, count=1, flags=re.MULTILINE)
    front = _replace(front, "reported_upper_bound", reported_bound(move))
    front = _replace(front, "verified_upper_bound", verified_bound(move))
    if withdrawn:
        front = re.sub(
            r"^  conjectured_optimum: .*$",
            "  conjectured_optimum: null",
            front,
            count=1,
            flags=re.MULTILINE,
        )
    front = _append(front, "priority_notes", [history_note(move)])
    present = set(packing.get("evidence") or ())
    front = _append(front, "evidence", [item for item in _roster(move) if item not in present])
    keys = {str(item["key"]) for item in packing.get("resources") or ()}
    if move.house.source_key not in keys:
        front = _append(front, "resources", [_resource(move)])
    blockers = packing.get("blockers") or []
    kept = [item for item in blockers if not _trailing_blocker(item)]
    if kept != blockers:
        front = _replace(front, "blockers", kept)
    return front


def conjecture_stands(packing: Mapping[str, Any], side: exact_sides.Side) -> bool:
    """Whether a record's conjectured optimum stands beside a house at `side`.

    A conjecture the house is below is refuted and withdrawn. A conjecture is the
    catalogue's printed side, whose rounding the record does not state: however it was
    rounded, the number it stands for lies strictly within one unit of its last place of
    the print, so the house is below it wherever it is at or below the print less that
    unit (review B6 of #660). An integer conjecture is exact, and a house below it refutes
    it. Any other conjecture stands: a house at it, or above, or within its print's
    rounding, is no evidence against it, and the adoption goes ahead either way
    (result-import.md, "The House Rule").
    """
    conjecture = conjectured(packing)
    if conjecture is None:
        return True
    text = str(packing.get("conjectured_optimum"))
    places = 0 if text == "integer" else len(text.strip().partition(".")[2])
    if not places:
        return not side < conjecture
    return not side <= conjecture - Fraction(1, 10**places)


def conjectured(packing: Mapping[str, Any]) -> Fraction | None:
    """The side a record conjectures optimal, if it conjectures one.

    The generator writes `integer` for a grid case, whose conjecture is that the optimum
    is the integer side the case reports (`generate_frontier_case`).
    """
    conjecture = packing.get("conjectured_optimum")
    if conjecture is None:
        return None
    if conjecture == "integer":
        conjecture = packing["reported_upper_bound"]["value"]
    return Fraction(Decimal(str(conjecture)))


def _trailing_blocker(blocker: Mapping[str, Any]) -> bool:
    """A blocker that only said the verified lane trailed the report, which now agree."""
    detail = str(blocker.get("detail") or "")
    return blocker.get("kind") == "mathematics" and detail.startswith(
        "verified_upper_bound is "
    )


# ------------------------------------------------------------------------- the body


def _math_fraction(value: Fraction) -> str | None:
    text = houses.legacy.literal(value)
    return f"${text}$" if len(text) <= FRACTION_CHARS else None


def _review(result: str) -> tuple[str, str]:
    """The stage 4 review that recommended the result, and its date in words."""
    entry = next(e for e in _register() if e["id"] == result)
    review = next(
        r for r in entry["reviews"] if r["path"] != FINAL_REVIEW and r["verdict"] == "accepted"
    )
    return str(review["path"]), words(str(review["date"]))


def _finally_reviewed(result: str) -> bool:
    """Whether the final review of 11 October covered the result as well as its own."""
    entry = next(e for e in _register() if e["id"] == result)
    return any(r["path"] == FINAL_REVIEW for r in entry["reviews"])


def _lanes_differ(packing: Mapping[str, Any]) -> bool:
    """Whether the replaced record's reported and verified upper bounds are two numbers.

    Where they are, the ceiling a house is measured from is the verified one, and the
    reported one is said apart (review C3 of #661): at 29 the catalogue's print
    5.93383346267692 beside T-155's exact side."""
    reported = packing["reported_upper_bound"]["value"]
    verified = packing["verified_upper_bound"]["value"]
    return Decimal(str(reported)) != Decimal(str(verified))


def _ceiling(packing: Mapping[str, Any]) -> str:
    """The earlier ceiling to quote: the exact verified side when its displays differ.

    Otherwise retain the shared display. The exact certificate margin is stated
    separately, since neither outward display need equal its certificate's side.
    """
    if _lanes_differ(packing):
        return str(packing["verified_upper_bound"]["exact_form"])
    return str(packing["reported_upper_bound"]["value"])


def _reported_apart(move: Move) -> str:
    """What the replaced reported bound says of the new side, where it is a number apart
    from the verified ceiling: a print orders a side only beyond one unit of its last
    place, so inside that unit it orders nothing (`check_source_coverage.print_order`)."""
    if not _lanes_differ(move.packing):
        return ""
    upper = move.packing["reported_upper_bound"]
    printed = Decimal(str(upper["value"]))
    bound, side = Fraction(printed), move.side
    unit = Fraction(Decimal(1).scaleb(int(printed.as_tuple().exponent)))
    if side < bound:
        relation = f"lies `{_sci(exact_sides.lower_gap(bound, side))}` above the new side"
    elif side < bound + unit and printed != printed.to_integral_value():
        relation = (
            f"is a print `{_sci(exact_sides.lower_gap(side, bound))}` below the new side, "
            "within one unit of its last place, so it does not order them"
        )
    else:
        relation = f"lies `{_sci(exact_sides.lower_gap(side, bound))}` below the new side"
    return (
        f"; the reported upper bound it replaces, ${upper['value']}$ from "
        f"{upper['source_key']}, {relation}"
    )


def opening(move: Move) -> str:
    n, house, credit = move.n, move.house, CREDITS[move.n]
    earlier = (
        "The earlier exact ceiling, "
        if _lanes_differ(move.packing)
        else "The earlier ceiling, displayed outward as "
    )
    return (
        f"**House adoption, {day_words(n)}.** {credit.phrase[0].upper()}{credit.phrase[1:]} "
        f"({house.result}) is now this case’s house: its exact certificate proves "
        f"$s({n}) \\le {shown(move.side, _above(move))}$, the reported and the verified "
        "upper bound, rounded outward from its exact side. The exact certificate side "
        "improves the previous verified exact side "
        f"by about `{_sci(move.selection.margin)}`. {earlier}"
        f"${_ceiling(move.packing)}$ from {_holder(move.packing)}, applied until this "
        "adoption and stays retained "
        f"as history{_reported_apart(move)} ([the certificate](#{_anchor(move)}))."
    )


def _title(move: Move) -> str:
    return f"{RESULTS[move.house.result].author}’s certificate ({move.house.result})"


def _anchor(move: Move) -> str:
    """The certificate section's in-page id, made by kpress's GitHub slugger as the case
    page makes its headings' ids (`render_case_pages._own_ids`), so a name with
    diacritics keeps them: `doğa-özdens-certificate-t-264`, not `doa-zdens-…` (review F1
    of #897)."""
    from kpress.format._github_slugger import GithubSlugger  # noqa: PLC0415

    return GithubSlugger().slug(_title(move))


def section(move: Move) -> str:
    n, house, credit = move.n, move.house, CREDITS[move.n]
    prose = RESULTS[house.result]
    packet = houses.source_for(n).packet.relative_to(ROOT).as_posix()
    review, reviewed = _review(house.result)
    ceiling = shown(move.side, _above(move))
    if isinstance(move.side, exact_sides.Algebraic):
        return _field_section(move, ceiling, review, reviewed)
    fraction = _math_fraction(move.side)
    side = (
        f"at exact side {fraction}, displayed upward as ${ceiling}$"
        if fraction
        else f"at an exact rational side, displayed upward as ${ceiling}$"
    )
    routes = prose.routes or (
        "One maintained route is the verifier the source ran; the independent rational "
        "corner checker and the third route are independently re-implemented."
        if prose.producer_route
        else "No route here is the source’s code, so the replay is independently "
        "re-implemented."
    )
    reviews = f"[review of {reviewed}](../../{review})"
    third = (
        prose.third_route
        if isinstance(prose.third_route, str)
        else ", and a third exact route, half-extent containment and exact intersection area, "
        "decided it again"
        if prose.third_route
        else "; no third exact route has decided it"
    )
    if _finally_reviewed(house.result):
        reviews = f"{reviews} and the [final review of 11 October 2026](../../{FINAL_REVIEW})"
    # A credit that ends in a report ("as refined in Francisco Couzo's #672 report") takes
    # another verb, so the sentence does not read "report, reported" (review B6 of #718).
    verb = "published" if credit.phrase.endswith(" report") else "reported"
    paragraphs = [
        f"## {_title(move)}",
        (
            f"{credit.phrase[0].upper()}{credit.phrase[1:]}, {verb} {prose.reported}, "
            f"{side} ({house.result}). The certificate gives a rational side and, for each "
            f"of the {n} unit squares, {prose.squares}; "
            f"the [retained packet](../{packet}/README.md) holds "
            f"{prose.retained} with the complete native jobs that decided it."
        ),
        (
            "Both maintained exact routes decided it here, `sqpack`’s exact separating-axis "
            "verifier and the independent rational corner checker, with its duplicate-square "
            f"and outside-container controls{third}. {routes} The {reviews} "
            "accepted the replay for finite feasibility. "
            f"That proves $s({n}) \\le {ceiling}$, the verified upper bound: confirmed, "
            f"{prose.confirmation}{f', {prose.diversity}' if prose.diversity else ''}. "
            "It says nothing about "
            "optimality, rigidity or a local minimum."
        ),
    ]
    paragraphs.extend(_closing(move))
    return "\n\n".join(paragraphs) + "\n"


def _field_degree(move: Move) -> int:
    """The degree of the number field the algebraic house's witness states its squares in."""
    witness = houses.field_witness(houses.source_for(move.n).packet, move.n)
    return len(witness["scalar"]["minimal_polynomial"]) - 1


def _field_section(move: Move, ceiling: str, review: str, reviewed: str) -> str:
    """The section of an algebraic house: its side the one root of an integer polynomial,
    its squares in a real number field, decided on one exact route over that field, which
    the house rule's validation asks (result-import.md, "The House Rule")."""
    n, house, credit = move.n, move.house, CREDITS[move.n]
    prose = RESULTS[house.result]
    packet = houses.source_for(n).packet.name
    side = move.side
    assert isinstance(side, exact_sides.Algebraic)
    reviews = f"[review of {reviewed}](../../{review})"
    if _finally_reviewed(house.result):
        reviews = f"{reviews} and the [final review of 11 October 2026](../../{FINAL_REVIEW})"
    routes = prose.field_routes or (
        "`sqpack`’s exact separating-axis verifier decided it here over the witness’s "
        "field, with its duplicate-square and outside-container controls, on one route: "
        "the independent rational corner checker reads rational corners only, and no second "
        "route over a number field is maintained here."
    )
    verb = "published" if credit.phrase.endswith(" report") else "reported"
    paragraphs = [
        f"## {_title(move)}",
        (
            f"{credit.phrase[0].upper()}{credit.phrase[1:]}, {verb} {prose.reported}, at an "
            f"exact algebraic side, the one root of a degree-{side.degree} integer polynomial "
            f"in a rational interval, displayed upward as ${ceiling}$ ({house.result}). The "
            f"certificate gives the side and, for each of the {n} unit squares, "
            f"{prose.field_squares}, in a real number field of degree "
            f"{_field_degree(move)}; the [retained packet](../resources/web/{packet}/"
            "README.md) holds it as a derived fact with the complete native jobs that decided "
            "it over the field."
        ),
        (
            f"{routes} The {reviews} accepted the replay for finite feasibility, and the "
            f"owner’s house rule of {words(select_houses.RULE_SET_ON)} adopts a certificate "
            "decided on one exact route like any other. "
            f"That proves $s({n}) \\le {ceiling}$, the verified upper bound: confirmed, "
            f"{prose.confirmation}. Both lanes state the side exactly as the root of its "
            "minimal polynomial in an interval it alone lies in. It says nothing about "
            "optimality, rigidity or a local minimum."
        ),
        *_closing(move),
    ]
    return "\n\n".join(paragraphs) + "\n"


def _closing(move: Move) -> list[str]:
    """What a section says after its routes: the packing's credit, the AI statement, the
    lineage, and the house it replaces with what else is confirmed at the count."""
    house = move.house
    prose = RESULTS[house.result]
    paragraphs: list[str] = []
    if house.regularizes and house.result not in DISPLAY_REGULARIZERS:
        paragraphs.append(_regularization(move, prose.author))
    elif house.regularizes:
        paragraphs.append(
            "The certificate regularizes for display the packing "
            f"{house.regularizes} records, at the side the source reports as that packing’s "
            "exact optimum, so the packing stays with its finder and Evan Daniel is "
            "credited with the regularization and the certificate. That the two are one "
            f"packing is the source’s claim, measured here and not decided ({house.result}’s "
            "regularizations)."
        )
    if prose.ai:
        paragraphs.append(prose.ai)
    lineage = (prose.lineage_at or {}).get(move.n, prose.lineage)
    if lineage:
        paragraphs.append(lineage)
    earlier = set(_earlier(move.packing))
    held = set(move.selection.held)
    others = [
        c
        for c in move.selection.candidates
        if c is not house and c.result not in earlier and c not in held
    ]
    history = (
        f"The house it replaces, ${_ceiling(move.packing)}$ from {_holder(move.packing)}, "
        "stays retained with its own replay as history."
    )
    if others:
        listed = _join([f"{c.result} at ${display(c.side)}$" for c in others])
        history += (
            f" The other certificates confirmed here at this count, {listed}, stay verified "
            "and are not selected."
        )
    waiting = [
        *held_sentences(move.selection.held, move.side, below="this house", keeps="this house"),
        *algebraic_sentences(move.selection, move.side),
        *staged_sentences(
            move.n,
            move.side,
            named={c.result for c in move.selection.held}
            | {
                result
                for result, key in move.selection.algebraic
                if select_houses.algebraic_below(key, move.n, move.side)
            },
            below="this house",
            keeps="this house",
        ),
    ]
    if waiting:
        history += " " + " ".join(waiting)
    paragraphs.append(history)
    return paragraphs


def _reason(result: str) -> str:
    """Why a held result waited, as case prose writes it, in the past since the house rule."""
    return select_houses.LIFTED[result].reason.replace("'", "’")


def _staged(n: int, result: str) -> str:
    """Where a record says the count's adoption of `result` waits: its staged bead."""
    staged = select_houses.PENDING_ADOPTION.get(n)
    if staged is None or staged.house != result:
        return ""
    return f", staged under {staged.bead},"


def _writer_clause(staged: select_houses.Pending, n: int) -> str:
    """What a staged adoption that waits for the writer adds: when it can move the case."""
    if staged.why == select_houses.NO_WRITER:
        found = _staged_house(n)
        if found is not None and not found[1].algebraic:
            return ", once a supported writer can adopt this rational certificate"
        return ", once the writer takes an algebraic side"
    return ""


def _keeps_until(n: int, result: str, keeps: str) -> str:
    """The sentence that says what the case keeps until an adoption moves it.

    Where the count is staged for `result`, or for nothing, that is `result`'s adoption.
    Where a packing validated since is smaller still and staged in its place, as T-193's
    exact sides are below T-174's at twelve counts (#658), it is that packing's adoption,
    under its own bead and, where it waits for the writer, once the writer takes it; the
    held result is named as the side it passes, and `staged_sentences` describes the
    staged house (review B3 of #658)."""
    staged = select_houses.PENDING_ADOPTION.get(n)
    if staged is not None and staged.house != result:
        return (
            f"The case keeps {keeps} until {staged.house}’s adoption, staged under "
            f"{staged.bead}, moves it to {staged.house}’s side, below {result}’s"
            f"{_writer_clause(staged, n)}."
        )
    return (
        f"The case keeps {keeps} until {result}’s adoption{_staged(n, result)} moves it to "
        f"{result}’s side."
    )


def held_sentences(
    held: Sequence[select_houses.Candidate], side: exact_sides.Side, *, below: str, keeps: str
) -> list[str]:
    """What a record says of each held certificate below `side`: smaller, confirmed and
    reviewed, when it was held and why, and that the house rule lifted the hold, so the
    case moves to it when its staged adoption lands. No wait is the owner's (reviews A2
    and C7 of #660)."""
    sentences = []
    for candidate in held:
        review, reviewed = _review(candidate.result)
        sentences.append(
            f"{candidate.result} at ${display(candidate.side)}$, "
            f"`{_sci(exact_sides.lower_gap(side, candidate.side))}` below {below}, is "
            "confirmed here and accepted by "
            f"the [review of {reviewed}](../../{review}). {lifted_sentence(candidate.result)} "
            + _keeps_until(candidate.n, candidate.result, keeps)
        )
    return sentences


def lifted_sentence(result: str) -> str:
    """The sentence a record gives a lifted hold: from when to when, and why it held."""
    hold = select_houses.LIFTED[result]
    return (
        f"From {words(hold.since)} until the owner’s house rule of {words(hold.until)} "
        f"lifted the hold, {_reason(result)}."
    )


def _spaced(words_: str) -> str:
    """A phrase as a pattern that matches it wrapped at any space."""
    return r"\s+".join(re.escape(word) for word in words_.split())


def held_history(text: str) -> str:
    """A section's held sentences once a later pass moves the house, as history.

    The section says why a lifted hold's certificate below its house waited and that the
    case would keep that house until the certificate's adoption. A later pass has moved
    the house, to that certificate or below it, so the section keeps when the hold held
    and why, and the clause that the case keeps the house goes: #657's adoption moved ten
    such counts below T-174 on 16 October 2026. The sentence is matched as each writer
    wrote it: the rule of 15 October's, which left the wait to the owner, and the house
    rule's, before and since its dates came first (review C7 of #660).
    """
    for result, hold in select_houses.LIFTED.items():
        whose = _spaced(hold.whose.replace("'", "’"))
        name = re.escape(result)
        since, until = _spaced(words(hold.since)), _spaced(words(hold.until))
        lifted = rf"until\s+the\s+owner’s\s+house\s+rule\s+of\s+{until}\s+lifted\s+the\s+hold"
        # Either the held result's own adoption moves the case, or a smaller packing staged
        # in its place does, below the held result's side (`_keeps_until`).
        keeps = (
            rf"case\s+keeps\s+(?:this|its)\s+house\s+until\s+(?:{name}’s\s+adoption"
            rf"(?:,\s+staged\s+under\s+think-[a-z0-9]+,)?\s+moves\s+it\s+to\s+{name}’s\s+side\."
            rf"|T-\d+’s\s+adoption,\s+staged\s+under\s+think-[a-z0-9]+,\s+moves\s+it\s+to\s+"
            rf"T-\d+’s\s+side,\s+below\s+{name}’s"
            rf"(?:,\s+once\s+the\s+writer\s+takes\s+an\s+algebraic\s+side)?\.)"
        )
        history = f". {lifted_sentence(result)}"
        # The rule of 15 October's: "..., but PR #574's houses are held for the owner:
        # <why>; the case keeps this house until the owner decides, and moves to T-174's
        # side if the owner adopts them."
        text = re.sub(
            rf",\s+but\s+{whose}\s+houses\s+are\s+held\s+for\s+the\s+owner:\s+(?:(?!\n\n).)*?;"
            rf"\s+the\s+case\s+keeps\s+(?:this|its)\s+house\s+until\s+the\s+owner\s+decides,"
            rf"\s+and\s+moves\s+to\s+{name}’s\s+side\s+if\s+the\s+owner\s+adopts\s+them\.",
            lambda _match, history=history: history,
            text,
            flags=re.DOTALL,
        )
        # The house rule's first: ". PR #574's houses were held for the owner, since <why>,
        # from <since> until the owner's house rule of <until> lifted the hold: the case
        # keeps this house until T-174's adoption[, staged under <bead>,] moves it ..."
        text = re.sub(
            rf"\.\s+{whose}\s+houses\s+were\s+held\s+for\s+the\s+owner,\s+since\s+"
            rf"(?:(?!\n\n).)*?,\s+from\s+{since}\s+{lifted}:\s+the\s+{keeps}",
            lambda _match, history=history: history,
            text,
            flags=re.DOTALL,
        )
        # The house rule's since: "From <since> until ... lifted the hold, PR #574's houses
        # were held for the owner, since <why>. The case keeps this house until ..."
        text = re.sub(
            rf"(From\s+{since}\s+{lifted},\s+{whose}\s+houses\s+were\s+held\s+for\s+the\s+"
            rf"owner,\s+since\s+(?:(?!\n\n).)*?\.)\s+The\s+{keeps}",
            r"\1",
            text,
            flags=re.DOTALL,
        )
    return text


def algebraic_sentences(
    selection: select_houses.Selection, side: exact_sides.Side
) -> list[str]:
    """What a record says of an algebraic certificate below its house: decided on one exact
    route, which the rule of 15 October left out for the owner (RP-3 of PR 574's review),
    and which the house rule adopts, staged until the writer takes an algebraic side
    (review A2 of #660)."""
    sentences = []
    for result, key in selection.algebraic:
        if not select_houses.algebraic_below(key, selection.n, side):
            continue
        _value, degree = select_houses.algebraic_side(key, selection.n)
        margin = select_houses.algebraic_margin(key, selection.n, side)
        review, reviewed = _review(result)
        opening = (
            f"{result}’s algebraic certificate at this count, a root of a degree-{degree} "
            f"integer polynomial `{_sci(margin)}` below this house, is decided here on one "
            "exact route. The rule of 15 October left it out for the owner (RP-3 of the "
            f"[review of {reviewed}](../../{review})), and the owner’s house rule of "
            f"{words(select_houses.RULE_SET_ON)} "
        )
        staged = select_houses.PENDING_ADOPTION.get(selection.n)
        if staged is not None and staged.house != result:
            # A smaller packing is staged in its place (review B3 of #658).
            sentences.append(
                f"{opening}ended that wait. {_keeps_until(selection.n, result, 'this house')}"
            )
            continue
        sentences.append(
            f"{opening}adopts it: the case keeps this house until "
            f"its adoption{_staged(selection.n, result)} moves it to {result}’s side, once "
            "the writer takes an algebraic side."
        )
    return sentences


def _staged_house(n: int) -> tuple[select_houses.Pending, select_houses.Candidate] | None:
    """The adoption staged at `n` and its house's candidate there, if any."""
    staged = select_houses.PENDING_ADOPTION.get(n)
    if staged is None:
        return None
    entries = [e for e in select_houses.load_results() if e["id"] == staged.house]
    found = select_houses.candidates(entries, select_houses.load_evidence()).get(n)
    return (staged, found[0]) if found else None


def _confirmed_how(result: str) -> str:
    """Which confirmation a record's "confirmed here" names for `result`: the label of the
    relation the register derives from its confirming runs (`check_results.
    confirmation_code`), as epistemics.md's "The word confirmed says which kind" asks of
    case records (reviews A8 and B3 of #1475)."""
    from devtools.check_results import confirmation_code  # noqa: PLC0415
    from devtools.verifier_registry import LABELS  # noqa: PLC0415

    entry = next(e for e in _register() if e["id"] == result)
    evidence = select_houses.load_evidence()
    code = confirmation_code(entry, [evidence[ref] for ref in entry["evidence"]])
    if code is None:
        raise AdoptionError(f"{result}: no confirming run, so no record calls it confirmed")
    return LABELS[code]


def staged_sentences(
    n: int, side: exact_sides.Side, *, named: set[str], below: str, keeps: str
) -> list[str]:
    """What a record says of a smaller house staged at its count that its other sentences
    do not describe: one validated after the pass that wrote the record, as T-193's exact
    algebraic sides are below T-186's houses at 175, 204, 232 and 302 and below T-174's
    held sides at twelve counts (#658).

    `named` are the results the record's held and algebraic sentences describe. Where the
    staged house is among them, nothing is added. Where they describe others, their
    closing clause already says the case moves to the staged house (`_keeps_until`), so
    this adds what the staged house is: its kind, its margin below `below` and the review
    that accepted it (review B3 of #658). Where there are none, it says that and that the
    case keeps `keeps` until the staged adoption moves it."""
    found = _staged_house(n)
    if found is None:
        return []
    staged, candidate = found
    if staged.house in named or not candidate.side < side:
        return []
    review, reviewed = _review(staged.house)
    kind = (
        f"exact algebraic side at this count, a root of a degree-{candidate.side.degree} "
        "integer polynomial"
        if isinstance(candidate.side, exact_sides.Algebraic)
        else "exact side at this count"
    )
    margin = _sci(exact_sides.lower_gap(side, candidate.side))
    described = (
        f"{staged.house}’s {kind}, `{margin}` below {below}, is confirmed here, "
        f"{_confirmed_how(staged.house)}, and accepted by the "
        f"[review of {reviewed}](../../{review})."
    )
    if named:
        return [described]
    return [
        (
            f"{described[:-1]}. The owner’s house rule "
            f"of {words(select_houses.RULE_SET_ON)} adopts it: the case keeps {keeps} "
            f"until its adoption, staged under {staged.bead}, moves it to {staged.house}’s "
            f"side{_writer_clause(staged, n)}."
        )
    ]


#: The results whose regularizations are for display, at the side the source reports as
#: the packing's exact optimum, with the regularizer credited (T-146 and T-225, Evan
#: Daniel's regularized lists of 10 and 20 October). Every other result's regularizations
#: are certificates of the packing its entry names, by the identity's basis
#: (`_regularization`).
DISPLAY_REGULARIZERS = frozenset({"T-146", "T-225"})


def _regularization(move: Move, author: str) -> str:
    """What a house that tightens a registered packing says of it, by its identity's basis.

    T-146's regularizations, for display at the source's exact optimum, keep their own
    sentence; any other is a certificate of the packing its entry names (`of`).
    """
    house = move.house
    entry = next(e for e in _register() if e["id"] == house.result)
    item = next(i for i in entry["regularizations"] if i["n"] == move.n)
    basis = str((item.get("identity") or {}).get("basis") or "source-claim")
    how = (
        "measured here pose by pose as that packing"
        if basis == "measured"
        else "that packing by the source’s statement, not decided here"
    )
    return (
        f"The certificate is {author}’s tightening of the packing {house.regularizes} "
        f"records, {how} ({house.result}’s regularizations), so the packing keeps its "
        f"finder’s credit and {author} is credited with the certificate."
    )


#: The heading `apply_exact_ceilings` gives the section on a ceiling that trails the print.
CEILING_HEADING = "## The verified upper bound is a ceiling"
EARLIER_CEILING = "## The earlier verified ceiling"


def _earlier_ceiling(move: Move, text: str) -> str:
    """`T-101`'s exact-ceiling prose, in the past tense from this adoption on.

    `apply_exact_ceilings` wrote it where a certified side, rounded up at the catalogue's
    places, trailed the catalogue's print; the house replaces both lanes, so the ceiling,
    the blocker that recorded the gap and the certificate's bound are history.
    """
    n, until = move.n, day_words(move.n)
    bound = rf"\$s\({n}\)\s+\\le\s+[0-9.]+\$"
    # T-155 had already dated T-101's earlier rounded ceiling at n202; retain that
    # original interval when the later house moves both lanes.
    if n == 202:
        text = re.sub(
            rf":\s+it\s+proves\s+\$s\({n}\)\s+\\le\s+([0-9.]+)\$,"
            r"\s+the\s+verified\s+upper\s+bound\s+from\b",
            r". Its ceiling of $\1$ was the verified upper bound from",
            text,
        )
    text = re.sub(
        rf"\bit\s+proves\s+({bound}),\s+the\s+verified\s+upper\s+bound\s+\((T-\d+)\)\.",
        rf"it proved \1, the verified upper bound until {until} (\2).",
        text,
    )
    text = re.sub(
        rf"\bThat\s+proves\s+({bound}),\s+the\s+verified\s+upper\s+bound:\s+the\s+certificate’s",
        rf"That proved \1, the verified upper bound until {until}: the certificate’s",
        text,
    )
    start = text.find(f"\n{CEILING_HEADING}\n")
    if start < 0:
        return text
    end = text.find("\n## ", start + 1)
    end = len(text) if end < 0 else end
    section = text[start:end].replace(CEILING_HEADING, EARLIER_CEILING, 1)
    section = re.sub(
        r"`verified_upper_bound`\s+for\s+this\s+case\s+is\s+(\$[0-9.]+\$),",
        rf"Until {until} the verified upper bound here was \1,",
        section,
    )
    # T-101's ceiling section opens the sentence with "It is"; T-155's, where it took the
    # ceiling to T-101's exact side, with "As printed it is" (`register_regularized_bounds`).
    section = re.sub(
        r"(It|As\s+printed\s+it)\s+is\s+\*\*larger\*\*\s+than\s+the\s+best\s+known\s+"
        r"(\$[0-9.]+\$)\s+two\s+fields\s+above\s+it,",
        r"\1 was **larger** than the catalogue’s printed side \2, then the best known,",
        section,
    )
    section = re.sub(
        rf"It\s+is\s+not\s+the\s+value\s+of\s+\$s\({n}\)\$",
        f"It was not the value of $s({n})$",
        section,
    )
    section = re.sub(
        r"The\s+`mathematics`\s+blocker\s+in\s+the\s+frontmatter\s+records\s+the\s+difference\."
        r"\s+Read\s+`reported_upper_bound`\s+for\s+the\s+best\s+known\s+side\s+length\.",
        f"A `mathematics` blocker in the frontmatter recorded the difference until "
        f"{_title(move)} replaced both lanes.",
        section,
    )
    return text[:start] + section + text[end:]


def _regularized_certificate(move: Move, text: str) -> str:
    """The prose `register_regularized_bounds` wrote, in the past tense from this adoption on.

    Where a regularized view's exact side was registered (T-155) at exactly the side of Evan
    Daniel's certificate of the same packing (T-101), that layer made the side the verified
    upper bound in a dated paragraph and a section of fixed form; the house replaces both
    lanes below it, so the view's bound is history and stays true as stated.
    """
    n, until = move.n, day_words(move.n)
    bound = rf"\$s\({n}\)\s+\\le\s+[0-9.]+\$"
    text = re.sub(
        r"\bThe\s+verified\s+upper\s+bound\s+is\s+now\s+that\s+side\s+exactly,\s+resting\s+on"
        r"\s+both\s+certificates\s+\(([^)]*)\),\s+and\s+the\s+record\s+still\s+prints\s+it\s+as",
        rf"The verified upper bound was that side exactly until {until}, resting on both "
        r"certificates (\1), and the record printed it as",
        text,
    )
    text = re.sub(
        rf"\bThat\s+proves\s+({bound})\.(\s+Evan\s+Daniel’s\s+certificate\s+of\s+this\s+packing"
        r"\s+already\s+proves\s+the\s+same\s+bound)",
        rf"That proves \1, the verified upper bound until {until}.\2",
        text,
    )
    text = re.sub(
        r"\bThat\s+side\s+is\s+the\s+exact\s+form\s+of\s+the\s+case’s\s+`verified_upper_bound`,"
        r"\s+which\s+cites\s+both\s+certificates\s+\(([^)]*)\)\s+and\s+prints\s+it\s+as",
        rf"That side was the exact form of the case’s `verified_upper_bound` until {until}, "
        r"which cited both certificates (\1) and printed it as",
        text,
    )
    if houses.adopted_on(n) < VIEW_SECTION_FROM:
        return text
    # Where the view's dated paragraph and section state the bound it proved as the
    # verified lane, both are history too, from the pass of 19 October 2026 on: n = 229
    # was the first count whose house moved off a T-155 view by more than the section's
    # printed places. The paragraph is the form `register_regularized_bounds` writes for a
    # side not at T-101's (review A1 of #692).
    text = re.sub(
        rf"\b(it\s+proves\s+{bound}),\s+the\s+verified\s+upper\s+bound\s+\((T-\d+)\)"
        r"(\s+rounded\s+up\s+at\s+\d+\s+places)?,\s+which\s+the\s+record\s+still\s+prints\s+as"
        r"\s+(\$[0-9.]+\$)\.",
        rf"\1, the verified upper bound until {until} (\2)\3, which the record printed as \4.",
        text,
    )
    return re.sub(
        rf"\bThat\s+proves\s+({bound}),\s+the\s+verified\s+upper\s+bound\s+\((T-\d+)\),\s+the"
        r"\s+exact\s+form\s+of\s+the\s+case’s\s+`verified_upper_bound`,\s+which\s+prints\s+it\s+as"
        r"\s+(\$[0-9.]+\$),\s+the\s+decimal\s+it\s+printed\s+before",
        rf"That proves \1, the verified upper bound until {until} (\2), then the exact form "
        r"of the case’s `verified_upper_bound`, which printed it as \3, the decimal it printed "
        r"before",
        text,
    )


#: The dated paragraph the intake of 18 October 2026 wrote under a case's title for a
#: report it registered at V0/C0 below the house (b783bcc0a), through the paragraphs that
#: follow it up to the next dated one or heading.
PENDING_REPORT = re.compile(
    r"\*\*Reported\s+certificate\s+pending\s+adoption,\s+(\d{4}-\d{2}-\d{2})\.\*\*"
    r"(?:(?!\n\n(?:\*\*|#)).)*",
    re.DOTALL,
)


def pending_history(text: str, until: str) -> str:
    """A registration's "pending adoption" paragraph, once a pass moves the house, as history.

    The paragraph said the registration left both upper lanes, the house witness and its
    drawing unchanged until review and adoption, and that the rigidity and arrangement
    notes below described that house; from the intake of 20 October 2026 it says the same
    of the house best packing, in a sentence of its own (#701 at n = 260), and that the
    side is registered at V0/C0; where no rigidity or arrangement note follows, that
    sentence ends at the drawing (#701's A6 at n = 204), and #704's names the house best
    packing in parentheses (T-196 at 260). An adoption at the count moves all of them,
    whichever certificate it adopts, so the paragraph says what held until then, and a
    sentence after it that calls a report pending adoption says until when (review A1 of
    #692: n = 155 and 229 adopted the very reports their paragraphs named, on 19 October
    2026).
    """

    def past(match: re.Match[str]) -> str:
        block = re.sub(
            r"^\*\*Reported\s+certificate\s+pending\s+adoption,\s+",
            "**Reported certificate, ",
            match.group(),
        )
        block = re.sub(
            r"\breports\s+a\s+(\d+)-square\s+certificate\b",
            r"reported a \1-square certificate",
            block,
        )
        # The rung the side held before its review, said as history: once the review
        # raises the result, a bare "was registered at V0/C0" asserts a rung no result at
        # the count holds (`rung_prose`), as at 204 once T-223 was V3/C3.
        block = re.sub(
            r"\bThe\s+exact\s+rational\s+side\s+is\s+registered\s+at\s+V0/C0\b",
            "Before its review, the exact rational side was registered at V0/C0",
            block,
        )
        # The house best packing may be named in parentheses, as #704's intake named T-196's
        # at 260 (review A1 of #706); the past form keeps the name.
        block = re.sub(
            r"\bUntil\s+separate\s+Stage\s+4\s+review\s+and\s+adoption,\s+both\s+case\s+upper"
            r"\s+lanes,\s+the\s+house\s+best\s+packing(\s+\([^)]*\))?\s+and\s+its\s+drawing\s+stay"
            r"\s+as\s+they\s+were(,\s+and\s+the\s+rigidity\s+and\s+arrangement\s+notes\s+below"
            r"\s+describe\s+that\s+packing)?\.",
            lambda match: (
                f"Until the adoption of {until}, both case upper lanes, the house best packing"
                + (f" {' '.join(match.group(1).split())}" if match.group(1) else "")
                + " and its drawing stayed as they were"
                + (
                    ", and the rigidity and arrangement notes below described that packing"
                    if match.group(2)
                    else ""
                )
                + "."
            ),
            block,
        )
        block = re.sub(
            r"\bThis\s+V0/C0\s+registration\s+leaves\s+both\s+case\s+upper\s+lanes,\s+the\s+house"
            r"\s+witness\s+and\s+its\s+drawing\s+unchanged\s+until\s+separate\s+Stage\s+4\s+review"
            r"\s+and\s+adoption\.\s+Rigidity\s+and\s+arrangement\s+notes\s+below\s+describe\s+that"
            r"\s+retained\s+house\.",
            f"Its V0/C0 registration left both case upper lanes, the house witness and its "
            f"drawing unchanged until the house adoption of {until}, and until then the "
            "rigidity and arrangement notes below described that retained house.",
            block,
        )
        return re.sub(r"\bpending\s+adoption\.", f"pending adoption until {until}.", block)

    return PENDING_REPORT.sub(past, text)


def _n29_history(text: str) -> str:
    """The numerical solve and Schadt's rational ceiling as historical evidence."""
    earlier = (
        "**This does not move any bound.** A high-precision root is not a certificate: "
        "no outward-rounded interval and no exact algebraic form is produced, so "
        "`verified_upper_bound` remains the Schadt rational and the `5.23e-5` gap to "
        "the reported record stands."
    )
    historical = (
        "**This solve did not move a bound.** A high-precision root is not a certificate: "
        "no outward-rounded interval and no exact algebraic form is produced, so at "
        "the time of the 28 August measurement, `verified_upper_bound` remained the "
        "Schadt rational and the `5.23e-5` gap to the reported record stood. "
        "The later interval and exact regularized certificates above superseded that ceiling."
    )
    text = re.sub(_spaced(earlier), historical, text)
    return re.sub(
        _spaced("This proves the formal upper bound shown above."),
        "This proved the earlier Schadt rational ceiling.",
        text,
    )


_STAGED_SENTENCE = re.compile(
    r"\b([Tt])he\s+owner’s\s+house\s+rule\s+of\s+(\d{1,2}\s+[A-Z][a-z]+\s+\d{4})\s+adopts\s+it:"
    r"\s+the\s+case\s+keeps\s+this\s+house\s+until\s+its\s+adoption,\s+staged\s+under"
    r"\s+(think-[a-z0-9]+),\s+moves\s+it\s+to\s+(T-\d+)’s\s+side"
    r"(,\s+once\s+the\s+writer\s+takes\s+an\s+algebraic\s+side)?\."
)


def staged_history(text: str, until: str, house: str) -> str:
    """An earlier section's staged-adoption sentence (`staged_sentences`), once a pass moves
    the count: it said the case kept its house until the staged adoption moved it, which
    held until this pass, whether the pass adopts the staged house or a smaller one."""

    def past(match: re.Match[str]) -> str:
        initial, rule, bead, staged, writer = match.groups()
        opening = f"{initial}he owner’s house rule of {rule} adopted it"
        if staged == house:
            return (
                f"{opening}: the case kept this house until its adoption, staged under {bead}, "
                f"moved it to {staged}’s side on {until}."
            )
        waiting = " for the writer to take an algebraic side" if writer else ""
        return (
            f"{opening}, staged under {bead}{waiting}; on {until} the case moved instead to "
            f"{house}, a smaller validated packing below {staged}’s side."
        )

    return _STAGED_SENTENCE.sub(past, text)


def _retained_672(text: str) -> str:
    """The intake's and T-199's statements that Couzo's #672 was neither retained nor
    verified here, in the past tense: the pass of 22 October 2026 retained it and
    registered it as T-227, and measured it against T-199 (review A2 of #718)."""
    text = re.sub(
        r"Couzo’s\s+intervening\s+claim\s+remains\s+Stage\s+1\s+under\s+`think-2vjc`,\s+with"
        r"\s+no\s+packet\s+or\s+verification\s+adopted\s+here\.",
        "Couzo’s intervening claim remained Stage 1 under `think-2vjc`, with no packet or "
        "verification here, until 22 October 2026, when it was retained and registered as "
        "T-227.",
        text,
    )
    return re.sub(
        r"and\s+#672\s+is\s+not\s+yet\s+retained,\s+so\s+that\s+step\s+is\s+the\s+source’s"
        r"\s+\(T-199\)\.",
        "and #672 was not retained until 22 October 2026, so that step is the source’s "
        "(T-199); measured since (T-227), #672’s packing pairs with T-199’s under no "
        "symmetry.",
        text,
    )


def _n109_history(text: str, until: str) -> str:
    """Date the prior ceiling and the canonical intake's staging after the house moves."""
    text = re.sub(
        r"\bit\s+proves(?=\s+\$s\(109\)\s+\\le\s+10\.949747468305)",
        "the earlier bound was",
        text,
    )
    text = re.sub(
        _spaced("**Staged house adoption, 21 November 2026.**"),
        "**Earlier staging, 21 November 2026.**",
        text,
    )
    return re.sub(
        _spaced(
            "The case keeps its house until the adoption, staged under think-wvr8, "
            "moves it to T-335’s side after both required strong generator runs."
        ),
        f"The case kept its previous house until T-335’s adoption on {until}. "
        "The staging note required both strong generator runs in the adoption change.",
        text,
    )


def _n305_history(text: str, until: str) -> str:
    """Date the T-336 staging paragraph and the note in the T-309 certificate section."""
    text = re.sub(
        _spaced("**Pending house adoption, 21 November 2026.**"),
        "**Earlier staging, 21 November 2026.**",
        text,
    )
    text = re.sub(
        _spaced("Both required strong drawing runs remain part of that adoption change."),
        "The staging note required both strong drawing runs in the adoption change.",
        text,
    )
    text = re.sub(
        _spaced("T-336’s exact side at this count `6.52e-06` below this house, is"),
        "T-336’s exact side at this count, `6.52e-06` below T-309’s side, is",
        text,
    )
    return re.sub(
        _spaced(
            "The owner’s house rule of 16 October 2026 adopts it: the case keeps this house "
            "until its adoption, staged under think-kzwl, moves it to T-336’s side."
        ),
        f"The case moved to T-336’s side on {until} under think-kzwl.",
        text,
    )


def historical(move: Move, text: str) -> str:
    """The body's own statements of the earlier house, marked as history.

    `check_case_prose` holds every `s(n) <= x` a body writes to the front matter unless
    its sentence says it is historical. Seven kinds of prose refer to earlier bounds and
    are marked as history:

    - the opening "Open." sentence the generator writes, of the best known packing;
    - the exact-optimum sections that `T-098` wrote, in two fixed sentences;
    - the exact-ceiling prose that `T-101` wrote where a certified side rounded up trails
      the catalogue's print (`apply_exact_ceilings`): its dated paragraph, its ceiling
      section, now "The earlier verified ceiling", and its certificate section;
    - the regularized certificate's prose that `T-155` wrote (`register_regularized_bounds`):
      its dated paragraph and its section, at T-101's side and, from the pass of 19
      October 2026 on, off it;
    - a house an earlier pass of this adoption adopted, in its dated paragraph and its
      section;
    - the dated paragraph an intake wrote for a report it registered pending adoption,
      which said the house stayed until review and adoption (`pending_history`);
    - the n = 29 numerical solve and Schadt-certificate statements, which describe a
      ceiling the later interval and exact certificates superseded.

    Prose in no fixed form, which no tool here wrote, is not rewritten; `check_case_prose`
    refuses a record that still states it as the bound. The first pass marked such prose
    by hand at five counts, the SQUISH update sections at 155, 258, 263 and 302 and the
    grid prose at 308, and the pass of 19 October 2026 the intake's prose at 183
    (`HAND_MARKED`); every other word of an adopted body, the verifier table apart, is
    what this writes from the record its last pass read.
    """
    n, until = move.n, day_words(move.n)
    text = _named_prose(text)
    text = re.sub(
        r"^Open\. The best known published packing,",
        "Open. Previously, the best known published packing,",
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(
        r"^Open\.\s+The\s+best\s+known\s+packing\s+gives\b",
        "Open. Previously, the best known packing gave",
        text,
        flags=re.MULTILINE,
    )
    text = _earlier_ceiling(move, text)
    text = _regularized_certificate(move, text)
    if n == 29:
        text = _n29_history(text)
    if n == 109:
        text = _n109_history(text, until)
    if n == 305:
        text = _n305_history(text, until)
    text = held_history(text)
    text = pending_history(text, until)
    if houses.adopted_on(n) >= RETAINED_672_FROM:
        text = _retained_672(text)
    if houses.adopted_on(n) >= STAGED_HISTORY_FROM:
        text = staged_history(text, until, move.house.result)
    # The records are wrapped, so a sentence may break at any space; whitespace is
    # matched as such and the reflow is the formatter's.
    text = re.sub(
        r"(\*\*House adoption, [^*]+\.\*\*(?:(?!\n\n).)*?)\bis\s+now\s+this\s+case’s\s+house:",
        rf"\1was this case’s house until {until}:",
        text,
        flags=re.DOTALL,
    )
    # The 11 October pass quoted a credit that ended in its own comma, so its history at
    # 103 read "refined it, (T-146) was" and "refined it,, reported" (review B4 of #718).
    text = re.sub(r"\brefined\s+it,\s+\((T-\d+)\)\s+was\b", r"refined it (\1), was", text)
    text = re.sub(r"\brefined\s+it,,(\s)", r"refined it,\1", text)
    text = re.sub(
        rf"(That\s+proves\s+\$s\({n}\)\s+\\le\s+[0-9.]+\$,\s+the\s+verified\s+upper\s+bound):"
        r"\s+confirmed,",
        rf"\1 until {until}: confirmed,",
        text,
    )
    return re.sub(
        rf"(That\s+proves\s+\$s\({n}\)\s+\\le\s+[0-9.]+\\ldots\$,\s+the\s+verified\s+upper\s+bound);"
        r"\s+it\s+says",
        rf"\1 until {until}; it says",
        text,
    )


def body(move: Move, rest: str) -> str:
    """The body with the dated paragraph under its title and the section before the footer."""
    rest = historical(move, rest)
    lines = rest.split("\n")
    title = next(i for i, line in enumerate(lines) if line.startswith("# "))
    lines[title + 1 : title + 1] = ["", opening(move)]
    text = "\n".join(lines)
    footer = text.find(FOOTER)
    insert = section(move) + "\n"
    if footer < 0:
        return text.rstrip("\n") + "\n\n" + insert
    return text[:footer] + insert + text[footer:]


def adopted(move: Move) -> bool:
    upper = move.packing["reported_upper_bound"]
    return (
        upper.get("source_key") == move.house.source_key
        and form_side(move.packing["verified_upper_bound"].get("exact_form")) == move.house.side
    )


def rewrite(move: Move) -> str:
    """The case record at its house: `move.text` with its front matter and body moved."""
    opening_fence, front, rest = _split(move.text)
    closing, text = rest[:4], rest[4:]
    if closing != "---\n":
        raise AdoptionError(f"n={move.n}: front matter has no closing fence")
    return opening_fence + front_matter(move, front) + closing + body(move, text)


# ------------------------------------------------------------------------- coverage


def _section_span(text: str, key: str) -> tuple[int, int]:
    start = re.search(rf"^{key}:\n", text, re.MULTILINE)
    if start is None:
        raise AdoptionError(f"coverage register has no {key}")
    following = re.search(r"^[a-z_]+:", text[start.end() :], re.MULTILINE)
    return start.start(), start.end() + following.start() if following else len(text)


#: The clause of a displaced house's row that names the certificate below it.
DISPLACED_BY = re.compile(r"and T-\d+'s exact side is smaller\.$")
#: A superseded row's words for the house above which its report lies, as `_unaccounted`
#: writes them or a pass wrote them by hand: a later house is smaller still, so the report
#: lies above it too, and the row names it (n = 305's issue-489 row, 17 October 2026).
ABOVE_HOUSE = re.compile(
    r"\babove the house adopted (here )?on \d{4}-\d{2}-\d{2}(?: \(T-\d+\))?"
)
#: The day a selected override's reason says its house was adopted.
ADOPTED_ON_DAY = re.compile(r"\badopted on (\d{4}-\d{2}-\d{2}) \(T-\d+\)")


def override_reason(n: int, result: str) -> str:
    """The selected override's reason at a count adopted for `result`.

    It says the smallest validated side, since the register may hold a smaller one not yet
    validated: T-223 at V0/C0, below the house best packings at 204 and 260 (review B1 of
    #704). Until that review it said "the smallest exact side the register holds"."""
    return (
        f"The smallest validated exact side the register holds at this count, confirmed at "
        f"V3/C3 by a replay here and an accepted review, adopted on {houses.adopted_on(n)} "
        f"({result})."
    )


def reworded(text: str, counts: Collection[int] | None = None) -> tuple[str, list[int]]:
    """The coverage register with each adopted count's selected override giving the reason
    `override_reason` writes now, and the counts whose reason that changes.

    `counts`, where given, limits it to those counts. An override at another source than
    the count's house is left as it is, for `check` to report."""
    data = safe_load(text)
    sources = {str(source["id"]): source for source in data["sources"]}
    changed = []
    for entry in data["selected_overrides"]:
        n = int(entry["n"])
        result = houses.ADOPTED.get(n)
        if result is None or (counts is not None and n not in counts):
            continue
        if sources[str(entry["source_id"])]["source_key"] != houses.source_for(n).key:
            continue
        reason = override_reason(n, result)
        if entry.get("reason") != reason:
            entry["reason"] = reason
            changed.append(n)
    if not changed:
        return text, []
    start, end = _section_span(text, "selected_overrides")
    dumped = yaml.safe_dump(
        {"selected_overrides": data["selected_overrides"]},
        sort_keys=False,
        allow_unicode=True,
        width=WIDTH,
    )
    return text[:start] + dumped + text[end:], changed


def coverage(moves: Sequence[Move], text: str) -> str:
    """The coverage register with each moved count's selection and supersessions."""
    data = safe_load(text)
    overrides = {int(entry["n"]): entry for entry in data["selected_overrides"]}
    superseded = list(data["superseded_reports"])
    for move in moves:
        n, house = move.n, move.house
        new = str(coverage_source(data["sources"], house.source_key, n)["id"])
        old = overrides.get(n)
        if old is not None and old["source_id"] == new:
            continue
        reason = override_reason(n, house.result)
        # Every report the earlier house beat, a catalogue baseline's included, is beaten
        # by the new one, which is smaller still. A row that an earlier adoption wrote for
        # the house it displaced names the house that is smaller; that is now this one.
        for report in superseded:
            if report["n"] == n:
                report["superseded_by"] = new
                if "reason" in report:
                    report["reason"] = DISPLACED_BY.sub(
                        f"and {house.result}'s exact side is smaller.", str(report["reason"])
                    )
                    report["reason"] = ABOVE_HOUSE.sub(
                        lambda match, n=n, result=house.result: (
                            f"above the house adopted {match.group(1) or ''}on "
                            f"{houses.adopted_on(n)} ({result})"
                        ),
                        str(report["reason"]),
                    )
        # The displaced house is recorded whether or not its source has a claims record:
        # its selected value is the source's print where it has one and the ceiling of
        # its exact side where it has none (`_value`). One an earlier pass adopted is
        # dated from that pass's day.
        if old is not None:
            since = ADOPTED_ON_DAY.search(str(old.get("reason") or ""))
            held = f"from {since.group(1)} until" if since else "until"
            superseded.append(
                {
                    "n": n,
                    "source_id": old["source_id"],
                    "value": old["value"],
                    "reason": (
                        f"The house {held} {houses.adopted_on(n)}; its certificate stays "
                        "retained and "
                        f"verified, and {house.result}'s exact side is smaller."
                    ),
                    "superseded_by": new,
                }
            )
        overrides[n] = {
            "n": n,
            "source_id": new,
            "value": _value(house, _above(move)),
            "evidence": house.report_evidence[0],
            "reason": reason,
        }
    superseded.extend(_unaccounted(data, overrides, superseded, moves))
    data["selected_overrides"] = [overrides[n] for n in sorted(overrides)]
    data["superseded_reports"] = superseded
    for key in ("selected_overrides", "superseded_reports"):
        start, end = _section_span(text, key)
        dumped = yaml.safe_dump(
            {key: data[key]}, sort_keys=False, allow_unicode=True, width=WIDTH
        )
        text = text[:start] + dumped + text[end:]
    return text


def _unaccounted(
    data: Mapping[str, Any],
    overrides: Mapping[int, Mapping[str, Any]],
    superseded: Sequence[Mapping[str, Any]],
    moves: Sequence[Move],
) -> list[dict[str, Any]]:
    """Each reparsed claim at a moved count that the new house holds, as superseded.

    `check_source_coverage` accounts for every claim a claims record prints, as a
    selected override, a superseded report or a beyond-horizon row. A claim at a moved
    count that was none of these, such as a certificate the issue did not name, is
    superseded by the count's new house when the house is not above it. Where the claim's
    source has an exact reader the two exact sides are compared, so a certificate equal
    to the house is said to be equal, whatever its print; otherwise the house is held to
    the print, and the row says so.
    """
    held = {move.n: move.house for move in moves}
    accounted = {(str(e["source_id"]), int(e["n"])) for e in superseded}
    accounted |= {(str(o["source_id"]), n) for n, o in overrides.items()}
    added = []
    for source in data["sources"]:
        if not source.get("claims_record"):
            continue
        for n, printed in sorted(_claims(ROOT / str(source["claims_record"])).items()):
            selected = overrides.get(n)
            if n not in held or (str(source["id"]), n) in accounted or selected is None:
                continue
            house, day = held[n], houses.adopted_on(n)
            exact = _exact_side(str(source.get("source_key") or ""), n)
            if exact is None and house.side < Fraction(Decimal(printed)):
                standing = f"the side it prints is above the house adopted here on {day}"
            elif exact is not None and house.side < exact:
                standing = (
                    f"its exact side is above the house adopted here on {day} ({house.result})"
                )
            elif exact is not None and house.side == exact:
                standing = (
                    f"its exact side equals the house adopted here on {day}, which "
                    f"{house.result}'s registered certificate holds"
                )
            else:
                continue
            added.append(
                {
                    "n": n,
                    "source_id": source["id"],
                    "value": printed,
                    "reason": (
                        "A certificate of the same release that no register entry cites; "
                        f"{standing}."
                    ),
                    "superseded_by": selected["source_id"],
                }
            )
    return added


def _exact_side(key: str, n: int) -> Fraction | None:
    """A claim's exact side where its source has a reader that rebuilds it at `n`."""
    if key not in select_houses.reports.HOUSES:
        return None
    try:
        return select_houses.reports.house_side(key, n)
    except select_houses.reports.ReportError:
        return None


# ------------------------------------------------------------------------- deferrals


def deferrals(text: str, cited: set[str]) -> str:
    """The deferral list without every entry whose evidence a case record now cites."""
    data = safe_load(text)
    kept = [entry for entry in data["deferrals"] if entry["evidence"] not in cited]
    if len(kept) == len(data["deferrals"]):
        return text
    head = text[: text.index("deferrals:")]
    if not kept:
        return head + "deferrals: []\n"
    rendered = yaml.safe_dump(
        {"deferrals": kept}, sort_keys=False, allow_unicode=True, width=WIDTH
    )
    lines = rendered.splitlines(keepends=True)
    return (
        head + lines[0] + "".join(f"  {line}" if line.strip() else line for line in lines[1:])
    )


def _cited(rewritten: Mapping[int, str] | None = None) -> set[str]:
    """The evidence every case record cites, reading `rewritten`'s texts where it has them."""
    rewritten = rewritten or {}
    found: set[str] = set()
    for path in sorted_case_paths(FRONTIER.glob("n-*.md")):
        n = case_number_from_path(path)
        text = rewritten.get(n) or path.read_text(encoding="utf-8")
        found |= _evidence(_packing(_split(text)[1]))
    return found


def _evidence(node: object) -> set[str]:
    found: set[str] = set()
    if isinstance(node, Mapping):
        for key, value in node.items():
            if key == "evidence" and isinstance(value, list):
                found.update(str(item) for item in value)
            else:
                found |= _evidence(value)
    elif isinstance(node, list):
        for item in node:
            found |= _evidence(item)
    return found


# ------------------------------------------------------------------------- driving


# ------------------------------------------------------------------------- history


def passes() -> tuple[str, ...]:
    """The adoption's passes, earliest first: the day it began and each later pass's."""
    return (houses.ADOPTED_ON, *sorted(houses.LATER_PASSES))


def prior_state(day: str) -> Path:
    """The archive of the pass of `day`: each record it moved, as it stood before."""
    return ROOT / f"devtools/house-adoption-prior-state-{day}.json.xz"


def read_pass(day: str) -> dict[int, str]:
    """Each record the pass of `day` moved, as that pass read it before writing, by count.

    A count two passes moved is in both archives: the earlier holds the record before
    the adoption first moved it, and the later the record as the earlier pass left it.
    """
    path = prior_state(day)
    houses.reports.ensure_private(path)
    record = houses.kernel.read_xz(path)
    if (
        type(record) is not dict
        or set(record) != {"format", "adopted_on", "cases"}
        or record["format"] != PRIOR_FORMAT
        or record["adopted_on"] != day
        or type(record["cases"]) is not list
    ):
        raise AdoptionError(f"{path.name}: not the prior state of the pass of {day}")
    rows = {}
    for row in record["cases"]:
        if type(row) is not dict or set(row) != {"n", "frontier"} or row["n"] in rows:
            raise AdoptionError(f"{path.name}: malformed or repeated row")
        rows[int(row["n"])] = str(row["frontier"])
    return rows


def read_history() -> dict[int, str]:
    """Each moved record as it stood before this adoption first moved it, by count.

    What a source this adoption displaced held: the earliest pass's text of each count.
    """
    rows: dict[int, str] = {}
    for day in passes():
        if prior_state(day).exists():
            for n, text in read_pass(day).items():
                rows.setdefault(n, text)
    return rows


def before_last_pass() -> dict[int, str]:
    """Each adopted record as it stood before the pass that last moved it, by count.

    What that pass's writer read, so a replay of it from here gives the committed record:
    a count moved twice is read from the later pass's archive, as the earlier left it.
    """
    archives = {day: read_pass(day) for day in passes() if prior_state(day).exists()}
    rows = {}
    for n in houses.ADOPTED:
        day = houses.adopted_on(n)
        if n not in archives.get(day, {}):
            raise AdoptionError(f"n={n}: the pass of {day} retained no prior state of it")
        rows[n] = archives[day][n]
    return rows


def retain_history(day: str, texts: Mapping[int, str]) -> None:
    """Retain each record's earlier text in its pass's archive before the pass writes it.

    A count already in that archive keeps the text it was retained with: a pass's prior
    state is the record before that pass first moved it, never an intermediate one, and
    a later pass retains in its own archive and never rewrites an earlier one.
    """
    path = prior_state(day)
    rows = read_pass(day) if path.exists() else {}
    added = {n: text for n, text in texts.items() if n not in rows}
    if not added:
        return
    rows.update(added)
    houses.kernel.save_xz(
        path,
        {
            "format": PRIOR_FORMAT,
            "adopted_on": day,
            "cases": [{"n": n, "frontier": rows[n]} for n in sorted(rows)],
        },
    )


# ------------------------------------------------------------------------- redrafting

LOWER_LANES = ("reported_lower_bound", "verified_lower_bound", "reported_status", "status")
#: The lanes a house writes, which a refresh brings to the writer's text of the same side.
UPPER_LANES = ("reported_upper_bound", "verified_upper_bound")
LOWER_SECTION = r"\n## The lower bound\n.*?(?=\n<!-- BEGIN verification code)"


def with_lane(text: str, key: str, value: Any) -> str:
    """The record with `packing.<key>` replaced and every other line as it was."""
    fence, front, rest = _split(text)
    return fence + _replace(front, key, value) + rest


def holds(n: int, text: str) -> bool:
    """Whether the record names this adoption's source as the house at its count."""
    if n not in houses.ADOPTED:
        return False
    upper = _packing(_split(text)[1])["reported_upper_bound"]
    return upper.get("source_key") == houses.source_for(n).key


# ------------------------------------------------------------------------- held notes


#: The opening words of the dated paragraph a held count's record carries under its title
#: where no pass houses the count (`held_note`).
HELD_OPENING = "**Held for the owner, "


def held_at(n: int, case: select_houses.Case) -> tuple[select_houses.Candidate, ...]:
    """The rational certificates of lifted holds (`select_houses.LIFTED`) below the case at
    `n`: what the record's held note says, as the rule of 15 October wrote it."""
    entries = [e for e in select_houses.load_results() if str(e["id"]) in select_houses.LIFTED]
    found = select_houses.candidates(entries, select_houses.load_evidence()).get(n, [])
    return tuple(
        sorted(
            (c for c in found if not c.algebraic and c.side < case.verified),
            key=select_houses.precedence,
        )
    )


def _paragraphs(body: str) -> tuple[str, list[str]]:
    title, _, rest = body.partition("\n\n")
    return title, rest.split("\n\n")


def held_note(n: int, text: str) -> str:
    """The record with its held note, where a held result is below a case no pass houses.

    The note is a dated paragraph under the title, after the paragraphs that lead it
    (`apply_closed_form.LEADS` and the closed form's own), which says what
    `held_sentences` says in a certificate section, and the held certificates' evidence
    joins the case's roster. A note whose words are already these is kept as it is
    wrapped; a note no held result supports is dropped. An adopted record is returned as
    it is: its certificate section says it (`section`).
    """
    if n in houses.ADOPTED:
        return text
    fence, front, rest = _split(text)
    held = held_at(n, select_houses.parse_case(n, text))
    closing, body = rest[:4], rest[4:]
    title, parts = _paragraphs(body)
    mine = [i for i, part in enumerate(parts) if part.startswith(HELD_OPENING)]
    if len(mine) > 1:
        raise AdoptionError(f"n={n} holds {len(mine)} held notes")
    kept = [part for i, part in enumerate(parts) if i not in mine]
    if held:
        since = min(select_houses.LIFTED[c.result].since for c in held)
        until = max(select_houses.LIFTED[c.result].until for c in held)
        verified = select_houses.parse_case(n, text).verified
        sentences = [
            *held_sentences(
                held, verified, below="this case’s verified ceiling", keeps="its house"
            ),
            *staged_sentences(
                n,
                verified,
                named={c.result for c in held},
                below="this case’s verified ceiling",
                keeps="its house",
            ),
        ]
        written = f"{HELD_OPENING}{words(since)}; lifted {words(until)}.** " + " ".join(
            sentences
        )
        if mine and " ".join(parts[mine[0]].split()) == written:
            written = parts[mine[0]]
        else:
            written = closed_form.formatted(written)
        place = 0
        while place < len(kept) and kept[place].startswith(
            (*closed_form.LEADS, *closed_form.OPENINGS)
        ):
            place += 1
        kept.insert(place, written)
        roster = [e for c in held for e in (*c.report_evidence, *c.confirming_evidence)]
        cited = set(_packing(front).get("evidence") or ())
        front = _append(front, "evidence", [e for e in dict.fromkeys(roster) if e not in cited])
    return fence + front + closing + title + "\n\n" + "\n\n".join(kept)


def carries_held_note(text: str) -> bool:
    """Whether a record carries a held note, which a redraft of it must carry too."""
    return any(part.startswith(HELD_OPENING) for part in _paragraphs(_split(text)[2][4:])[1])


def held_counts() -> list[int]:
    """The counts no pass houses where a lifted hold's result is below the case, or a note
    stands."""
    entries = [e for e in select_houses.load_results() if str(e["id"]) in select_houses.LIFTED]
    reached = {n for entry in entries for n in select_houses.scope_values(dict(entry["scope"]))}
    noted = {
        case_number_from_path(path)
        for path in sorted_case_paths(FRONTIER.glob("n-*.md"))
        if HELD_OPENING in path.read_text(encoding="utf-8")
    }
    return sorted(
        n
        for n in reached | noted
        if n not in houses.ADOPTED and select_houses.case_path(n).exists()
    )


# ------------------------------------------------------------------------- refreshing


def recorded_days() -> dict[int, str]:
    """The day each record this adoption owns was last written: its last pass's, or, for a
    record no pass houses that carries a held note, the day of the hold it names. The
    replays and checks here select as each record was written
    (`select_houses.select(recorded=...)`)."""
    days = {n: houses.adopted_on(n) for n in houses.ADOPTED}
    first = min((hold.since for hold in select_houses.LIFTED.values()), default=None)
    if first is not None:
        days.update({n: first for n in held_counts() if n not in days})
    return days


def replay_plan() -> list[Move]:
    """Each adopted count's last pass planned again from the record as that pass read it."""
    latest = before_last_pass()
    days = recorded_days()
    current = select_houses.select(recorded=days)
    cases = {
        n: select_houses.parse_case(n, latest[n]) if n in latest else selection.case
        for n, selection in current.items()
    }
    return plan(select_houses.select(cases=cases, recorded=days), texts=latest)


def replayed_text(move: Move) -> str:
    """What the move's pass writes now, with the closed form, which ran after the earliest
    passes and before the later ones, laid over it as the last layer, as it is laid over
    the records."""
    return closed_form.replay(move.n, rewrite(move))


def _span(text: str, start: str, end: str) -> tuple[int, int]:
    found = text.rindex(start)
    return found, text.index(end, found)


def refreshed_opening(move: Move, committed: str) -> str:
    """Replace only this pass's dated opening; preserve every other writer's bytes."""
    start, end = _span(committed, f"\n**House adoption, {day_words(move.n)}.**", "\n\n")
    paragraph = "\n" + opening(move)
    if _flat(committed[start:end]) == _flat(paragraph):
        return committed
    return committed[:start] + paragraph + committed[end:]


def refreshed(move: Move, committed: str) -> str:
    """The committed record with what its last pass's writer writes now in the parts the
    writer alone owns: the evidence roster, priority notes, the dated paragraph and the
    certificate section, and, outside `HAND_MARKED`, the rest of the body, marked as history.
    The rest, the verifier table and the front matter other tools refresh, stays as it
    is."""
    written = replayed_text(move)
    fence, front, rest = _split(committed)
    packing = _packing(_split(written)[1])
    current = _packing(front)
    if any(
        _named_lower(current.get(key)) != _named_lower(packing.get(key))
        for key in ("reported_lower_bound", "verified_lower_bound")
    ):
        raise AdoptionError(
            f"n={move.n}: full refresh refuses a later lower-bound layer; "
            "use --refresh-openings for an opening-only correction, or reconcile "
            "the later writer's evidence and prose explicitly"
        )
    for key in ("evidence", "priority_notes"):
        if _packing(front).get(key) != packing.get(key):
            front = _replace(front, key, packing[key])
    for key in UPPER_LANES:
        # How the writer writes a side's exact form: a lane that states the same side,
        # and differs from what the writer writes now in nothing but that text, takes the
        # writer's text, as 295's root form became its closed form (review A14 of #756).
        held, wanted = current.get(key) or {}, packing.get(key) or {}
        same = form_side(held.get("exact_form"))
        if (
            held.get("exact_form") != wanted.get("exact_form")
            and {**held, "exact_form": wanted.get("exact_form")} == wanted
            and same is not None
            and form_side(wanted.get("exact_form")) == same
        ):
            front = _replace(front, key, wanted)
    if move.n not in HAND_MARKED:
        rest = _with_history(rest, _split(written)[2])
    text = fence + front + rest
    for start, end in (
        (f"\n**House adoption, {day_words(move.n)}.**", "\n\n"),
        (f"\n## {_title(move)}\n", FOOTER),
    ):
        a, b = _span(text, start, end)
        c, d = _span(written, start, end)
        if _flat(text[a:b]) != _flat(written[c:d]):
            text = text[:a] + written[c:d] + text[b:]
    return text


def _flat(text: str) -> str:
    return " ".join(text.split())


def history_words(body: str) -> str:
    """A body as the writer is answerable for it: flowmark's wrapping and escapes undone
    and the verifier table left out."""
    return _flat(VERIFIER_TABLE.sub("", body).replace("\\+", "+"))


def _with_history(committed: str, written: str) -> str:
    """The written body where its words differ from the committed one's, with the
    committed verifier table in place of the written one."""
    if history_words(committed) == history_words(written):
        return committed
    table = VERIFIER_TABLE.search(committed)
    if table is None:
        return written
    return VERIFIER_TABLE.sub(lambda _match: table.group(), written, count=1)


def refresh(
    *, write: bool, openings_only: bool = False, counts: Collection[int] | None = None
) -> list[int]:
    """Every record whose writer-owned text, or held note, differs from what the writer
    writes now, by count; written where `write`. Whitespace is the formatter's.

    `counts`, where given, limits the refresh to those records: a writer change at a few
    counts is applied without replaying a count whose later lower layer the full refresh
    refuses, as n = 108's fine-net lower bound is (review A1 of #692). Both refreshes also
    bring each adopted count's selected override reason in the coverage register to
    `override_reason`, which no later writer edits (review B1 of #704)."""
    changed = []
    updates: list[tuple[Path, str]] = []
    for move in replay_plan():
        if counts is not None and move.n not in counts:
            continue
        path = select_houses.case_path(move.n)
        committed = path.read_text(encoding="utf-8")
        text = (
            refreshed_opening(move, committed) if openings_only else refreshed(move, committed)
        )
        if _flat(text) != _flat(committed):
            changed.append(move.n)
            updates.append((path, text))
    if not openings_only:
        for n in held_counts():
            if counts is not None and n not in counts:
                continue
            path = select_houses.case_path(n)
            committed = path.read_text(encoding="utf-8")
            text = held_note(n, committed)
            if _flat(text) != _flat(committed):
                changed.append(n)
                updates.append((path, text))
    covered, reasons = reworded(COVERAGE.read_text(encoding="utf-8"), counts)
    if reasons:
        changed.extend(reasons)
        updates.append((COVERAGE, covered))
    # Plan every record before the first write: a refused later layer must leave the
    # whole batch intact, including earlier records with legitimate pending changes.
    if write:
        for path, text in updates:
            _write(path, text)
    return sorted(set(changed))


def adopt_case(n: int, existing: str, generated: str) -> str:
    """The generator's redraft of an adopted case: the house stays, lower lanes are drafted.

    `generate_frontier_case` drafts a case from the catalogue and the sources it reads and
    hands the draft here with the record. An adopted case keeps its upper lanes, its prose
    and its history from the record, each upper lane held to the exact side its certificate
    rebuilds; the ordinary lower lanes, the status and the lower-bound section are the
    draft's. A record no longer at this adoption's source is the draft's entirely.
    """
    if not holds(n, existing):
        return generated
    opening_fence, front, rest = _split(existing)
    packing = _packing(front)
    source = houses.source_for(n)
    side = houses.side(n)
    for lane in ("reported_upper_bound", "verified_upper_bound"):
        if form_side(packing[lane].get("exact_form")) != side:
            raise AdoptionError(f"n={n}: the {lane} is not {source.result}'s exact side")
    _, draft_front, draft_rest = _split(generated)
    draft = _packing(draft_front)
    for key in LOWER_LANES:
        if key in draft and draft[key] != packing.get(key):
            front = _replace(front, key, draft[key])
    drafted = re.search(LOWER_SECTION, draft_rest, re.DOTALL)
    if drafted is not None:
        rest = re.sub(
            LOWER_SECTION, lambda _match: drafted.group(), rest, count=1, flags=re.DOTALL
        )
    return opening_fence + front + rest


def _write(path: Path, text: str) -> bool:
    if path.read_text(encoding="utf-8") == text:
        return False
    with atomic_output_file(path) as temporary:
        temporary.write_text(text, encoding="utf-8")
    return True


def write(moves: Sequence[Move]) -> list[int]:
    """Write every move, so that a run stopped part-way is finished by running it again.

    Every text is computed before any file is written, so a move the tool refuses writes
    nothing. The case records are written last, since `plan` reads them: a rerun after an
    interruption plans exactly the records not yet written, and the prior state, coverage
    register and deferrals written before them are already what that rerun computes.
    """
    pending = [move for move in moves if not adopted(move)]
    rewritten = {move.n: rewrite(move) for move in pending}
    register = COVERAGE.read_text(encoding="utf-8")
    covered = coverage(pending, register) if pending else register
    deferred = deferrals(DEFERRALS.read_text(encoding="utf-8"), _cited(rewritten))
    for day in sorted({houses.adopted_on(move.n) for move in pending}):
        retain_history(
            day, {move.n: move.text for move in pending if houses.adopted_on(move.n) == day}
        )
    _write(COVERAGE, covered)
    _write(DEFERRALS, deferred)
    for move in pending:
        _write(select_houses.case_path(move.n), rewritten[move.n])
    return [move.n for move in pending]


def check() -> list[str]:
    """Every count `upper_bound_houses` draws is at its house in the case and coverage."""
    problems = []
    coverage_data = safe_load(COVERAGE.read_text(encoding="utf-8"))
    sources = {str(s["id"]): s for s in coverage_data["sources"]}
    overrides = {int(e["n"]): e for e in coverage_data["selected_overrides"]}
    for n, result in sorted(houses.ADOPTED.items()):
        packing = _packing(_split(select_houses.case_path(n).read_text(encoding="utf-8"))[1])
        side = houses.side(n)
        source = houses.source_for(n)
        upper, verified = packing["reported_upper_bound"], packing["verified_upper_bound"]
        if upper.get("source_key") != source.key:
            problems.append(f"n={n}: reported source is not {result}'s {source.key}")
        for lane, bound in (("reported", upper), ("verified", verified)):
            if form_side(bound.get("exact_form")) != side:
                problems.append(f"n={n}: the {lane} exact form is not {result}'s exact side")
            if not printed_at(bound["value"], side):
                problems.append(f"n={n}: the {lane} value is not the side, exact or rounded up")
        override = overrides.get(n)
        if override is None or sources[override["source_id"]]["source_key"] != source.key:
            problems.append(f"n={n}: the coverage register does not select {source.key}")
        elif override.get("reason") != override_reason(n, result):
            problems.append(
                f"n={n}: the selected override's reason is not what the writer writes "
                "(`--refresh-openings` rewrites it)"
            )
    for n in held_counts():
        text = select_houses.case_path(n).read_text(encoding="utf-8")
        if _flat(held_note(n, text)) != _flat(text):
            problems.append(f"n={n}: the held note is not what the held results say")
    return problems


#: Where the steps that follow a new house are written (think-g3q7).
WITNESS_CHANGES = 'docs/project/guides/regularization-process.md, "When a Witness Changes"'
#: Where the intake runbook schedules those steps and their compute.
INTAKE_STEP = 'packing/campaign/result-import.md, "Adopt a House, Then Regularize It"'
#: Both strong generators and the selection on one re-housed count, in CPU-minutes, as the
#: regularization audit of 15 October 2026 read the layer's run receipts (think-sfas):
#: Evan Daniel's driver 140 to 220 CPU-seconds a count, grid-slack 37 to 110 at each of
#: its three thresholds, and the selection seconds to about four minutes for each of the
#: count's four candidate views (review A7 of #641). No receipt yet measures the selection
#: on a new witness, so the upper end is the guide's largest view taken four times.
REGULARIZE_CPU_MINUTES = (5, 25)
#: The workers the printed commands give the driver and the selection, as the guide's
#: examples do: what a shared host can spare, which the reader sets (review B3 of #641).
WORKERS = 2
#: The base branch's record as the file `default_drawings --compare` reads, in a shell
#: (review C4 of #641), for a pull request on main; a stacked one names its own base, as
#: the runbook and the guide say (review D2).
BASE_RECORD = f"`<(git show origin/main:{default_drawings.RECORD_PATH})`"
STACKED_BASE = "with a stacked pull request's base branch for main"
#: What the runbook, the guide and this printout say of every count an adoption re-houses,
#: in one wording (reviews C4, D1 and E1 of #641): the owner's rule is to adopt the
#: smallest packing and then regularize it, so the count's runs are owed in the adoption's
#: pull request (`default_drawings.RUNS_OWED`), and an adoption whose runs do not fit under
#: the pass's compute cap waits with them, staged in `select_houses.PENDING_ADOPTION`.
NEVER_DEFERRED = "never deferred to default_drawings.PENDING_ALLOWED"
#: What follows a write, as `python -m devtools.` commands from `packing/` with `{n}` the
#: re-housed counts: the new witness, the axis tool's view of it, and each count's state.
REFRESH_COMMANDS = (
    "build_known_best_atlas --update",
    "regularize_axis_components --update-atlas --n {n}",
    "default_drawings --update",
)
#: The strong runs' directories under `$RUNS`, each with the prefix the layer gives its
#: run id: a run is recorded as its directory's name after `grid-slack-`
#: (`regularize_grid_slack.admitted_views`) or `evand-regularize-`
#: (`regularize_evand.evand_candidates`), and admitting a run whose id the index already
#: holds replaces that run's block, its cost and decisions, under the views that name it
#: (review B2 of #641). So each name starts with a label no run in the index has, and
#: that names the re-housed counts, so that two adoptions in flight on one day print
#: different names (`run_label`, review C3 of #641).
RUN_DIRECTORIES = {
    "grid05": ("grid-slack", "{label}-grid-0.5"),
    "grid1": ("grid-slack", "{label}-grid-1"),
    "grid5": ("grid-slack", "{label}-grid-5"),
    "evand": ("evand-regularize", "{label}-evand"),
}
#: Then the strong generators on each pending count, grid-slack at its three thresholds
#: and Evan Daniel's driver, and the selection, which prints the `layer` commands.
STRONG_COMMANDS = (
    "regularize_grid_slack --n {n} --run-dir $RUNS/{grid05} --escalate",
    "regularize_grid_slack --n {n} --run-dir $RUNS/{grid1} --near-axis-degrees 1 --escalate",
    "regularize_grid_slack --n {n} --run-dir $RUNS/{grid5} --near-axis-degrees 5 --escalate",
    "regularize_evand run --run-dir $RUNS/{evand} --n {n} --workers $WORKERS",
    (
        "regularize_select --evand-run $RUNS/{evand} --grid-run $RUNS/{grid05} "
        "$RUNS/{grid1} $RUNS/{grid5} --workers $WORKERS "
        "--output $RUNS/{label}-selection.json --markdown $RUNS/{label}-selection.md"
    ),
)


def run_ids(label: str) -> dict[str, str]:
    """The run id each strong run under `label` gives the layer, by its directory's key."""
    return {
        key: f"{prefix}-{directory.format(label=label)}"
        for key, (prefix, directory) in RUN_DIRECTORIES.items()
    }


def run_label(day: str, counts: Sequence[int], index: Path = default_drawings.INDEX) -> str:
    """A label for an adoption's strong runs that gives no run an id the layer's index
    already has (review B2 of #641), and that names the re-housed counts by the lowest and
    the highest: `adopt-<day>-n176`, `adopt-<day>-n105-304`, or the same with `-b`, `-c`
    and on where an earlier run took it. The index holds only the runs merged into the
    branch, so two adoptions opened on one day would otherwise print the same ids and the
    second to admit would replace the first's block; two adoptions that re-house the same
    count already conflict on its case record (review C3 of #641)."""
    if not counts:
        raise ValueError("an adoption's run label names the counts it re-houses")
    low, high = min(counts), max(counts)
    named = f"adopt-{day}-n{low}" if low == high else f"adopt-{day}-n{low}-{high}"
    document = json.loads(index.read_text(encoding="utf-8"))
    taken = {str(run.get("id")) for run in document.get("runs") or []}
    for suffix in ("", *(f"-{letter}" for letter in "bcdefghijklmnopqrstuvwxyz")):
        label = f"{named}{suffix}"
        if not taken & set(run_ids(label).values()):
            return label
    raise SystemExit(f"every {named} run label is taken in {index}")


def _plural(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def _cost(certain: int, every: int) -> str:
    """The strong runs' cost, from the counts certain to be pending to all re-housed."""
    low, high = REGULARIZE_CPU_MINUTES
    each = f"{low} to {high} CPU-minutes a count for both strong generators and the selection"
    if certain == every:
        return f"{each}, {low * every} to {high * every} for these"
    if not certain:
        return f"{each}, up to {low * every} to {high * every} for all {every}"
    return (
        f"{each}, {low * certain} to {high * certain} for the {certain} certain to be "
        f"pending, up to {low * every} to {high * every} for all {every}"
    )


def regularization_owed(
    counts: Sequence[int],
    *,
    index: Path = default_drawings.INDEX,
    allowed: Mapping[int, str] | None = None,
    settled: Mapping[int, object] | None = None,
    day: str | None = None,
) -> list[str]:
    """What re-housing `counts` owes the regularized layer, as the lines `main` prints.

    A new house is a new witness: the layer's view of the count lapses with it, and the
    count reads `pending` in `default-drawings.json` until the strong generators decide the
    new witness, unless the new house drawing has no uneven and no near-axis square, no
    strong view of the count has lapsed, and `PENDING_ALLOWED` does not hold it for its
    bead's runs (`default_drawings.count_state`). Read from the committed index before the
    atlas is refreshed, this names the counts certain to be pending, one count a line, and
    a `SETTLED` decision the new witness voids, then gives the commands, with run
    directories named for `day` (the adoption's, by default) and the counts, that no run
    in the index has (`run_label`), what they cost, and what the adoption's pull request
    owes: the drawings before and after, and every re-housed count's runs, none deferred.
    It measures and runs nothing: the runs take minutes a count, and the pass prices them
    as one validation item under its compute cap (`INTAKE_STEP`).
    """
    if not counts:
        return []
    allowed = default_drawings.PENDING_ALLOWED if allowed is None else allowed
    settled = default_drawings.SETTLED if settled is None else settled
    if day is None:
        days = [houses.adopted_on(n) for n in counts if n in houses.ADOPTED]
        day = max(days, default=datetime.now(UTC).date().isoformat())
    label = run_label(day, counts, index)
    entries = default_drawings.index_entries(index)
    spaced = " ".join(map(str, counts))
    certain: list[str] = []
    unless: list[str] = []
    for n in counts:
        entry = entries.get(n, {})
        lapse = entry.get(default_drawings.LAPSED)
        why: list[str] = []
        if entry.get("generator") in default_drawings.STRONG_GENERATORS:
            why.append(f"its {entry['generator']} view lapses")
        elif lapse:
            why.append(f"a {lapse['generator']} view lapsed earlier")
        if n in allowed:
            bead = default_drawings.BEAD.match(allowed[n])
            holder = bead[0] if bead else repr(allowed[n])
            why.append(
                f"PENDING_ALLOWED holds it for {holder}'s runs, whatever the new house "
                "reads: they run here, on the new witness, and the entry comes off"
            )
        if why:
            certain.append(f"    {n}: {'; '.join(why)}")
        else:
            unless.append(str(n))
    lines = [
        (
            f"regularization owed: {_plural(len(counts), 're-housed count')}, {spaced} "
            f"({WITNESS_CHANGES})"
        )
    ]
    if certain:
        lines.append("  pending until the strong generators decide the new witness:")
        lines.extend(certain)
    if unless:
        lines.append(
            "  pending unless the new house drawing has no uneven and no near-axis square: "
            + " ".join(unless)
        )
    lines.extend(
        f"  n={n}: SETTLED was decided on the earlier witness; decide the new one and settle "
        "it again, or take it off"
        for n in counts
        if n in settled
    )
    lines.append(
        f"  cost: {_cost(len(certain), len(counts))}; one validation item under the pass's "
        f"compute cap ({INTAKE_STEP})"
    )
    lines.append(
        "  from packing/, in one shell, each python command after `uv run --frozen "
        "--all-extras --group dev`; RUNS is outside the checkout, WORKERS what the host can "
        "spare:"
    )
    lines.append(f"    RUNS=/tmp/regularize WORKERS={WORKERS}")
    lines.extend(f"    python -m devtools.{line.format(n=spaced)}" for line in REFRESH_COMMANDS)
    lines.append(
        "  then on each count `default_drawings --check-state` names pending (these, less any "
        "it reads regular), in run directories no run in the index has named:"
    )
    directories = {
        key: directory.format(label=label)
        for key, (_prefix, directory) in RUN_DIRECTORIES.items()
    }
    lines.extend(
        f"    python -m devtools.{line.format(n=spaced, label=label, **directories)}"
        for line in STRONG_COMMANDS
    )
    lines.append(
        "  and the `layer` commands it prints, then the guide's step 5 (render and record)."
    )
    lines.append(
        "  List each re-housed count's drawing before and after in this pull request "
        f"(`default_drawings --compare` with the base branch's record, {BASE_RECORD}, "
        f"{STACKED_BASE}); where {default_drawings.STRONG_VIEW_LOST}, it names those goals "
        f"and marks each such count still pending: {default_drawings.RUNS_OWED}."
    )
    lines.append(
        f"  A re-housed count is {NEVER_DEFERRED}: where the runs do not fit under the "
        "pass's compute cap, stage the counts they do not cover in "
        "select_houses.PENDING_ADOPTION with the open bead that adopts them, and adopt the "
        "rest. `python -m devtools.default_drawings --check-state` fails until the runs "
        "decide every re-housed count, and while the list defers the runs of a witness "
        "whose house has moved since."
    )
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n", 1)[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="list the moves, write nothing")
    mode.add_argument("--check", action="store_true", help="hold adopted cases to their houses")
    mode.add_argument(
        "--refresh", action="store_true", help="write what each record's writer writes now"
    )
    mode.add_argument(
        "--refresh-openings",
        action="store_true",
        help=(
            "refresh only current adoption paragraphs and override reasons, retaining all "
            "other writers' bytes"
        ),
    )
    parser.add_argument(
        "--n",
        type=int,
        nargs="+",
        metavar="N",
        help="with --refresh or --refresh-openings, refresh only these records",
    )
    arguments = parser.parse_args(argv)
    if arguments.n and not (arguments.refresh or arguments.refresh_openings):
        parser.error("--n needs --refresh or --refresh-openings")
    if arguments.refresh or arguments.refresh_openings:
        try:
            changed = refresh(
                write=True,
                openings_only=arguments.refresh_openings,
                counts=frozenset(arguments.n) if arguments.n else None,
            )
        except AdoptionError as error:
            print(f"FAIL {error}")
            return 1
        print(f"refreshed {len(changed)} records: {', '.join(map(str, changed)) or 'none'}")
        return 0
    if arguments.check:
        problems = check()
        for problem in problems:
            print(f"FAIL {problem}")
        if problems:
            return 1
        print(f"OK: {len(houses.ADOPTED)} adopted cases are at their houses")
        return 0
    moves = plan()
    if arguments.dry_run:
        for move in moves:
            print(f"n={move.n}: {move.house.result} {select_houses.ceiling(move.house.side)}")
        for line in regularization_owed([move.n for move in moves if not adopted(move)]):
            print(line)
        return 0
    written = write(moves)
    print(f"adopted {len(written)} houses: {', '.join(map(str, written)) or 'none'}")
    for line in regularization_owed(written):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
