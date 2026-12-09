#!/usr/bin/env python3
"""Each count's default picture: its regularized view where the view improves on the
house drawing, else the house drawing, recorded and held to the data; and every count's
regularization state, gated.

Usage, from `packing/`, after
`uv run --frozen --all-extras --group dev python -m devtools.default_drawings`:

    --update [--workers K]
    --check [--sample STRIDE] [--workers K]
    --check-state [--base-ref REF]
    --retain-runs
    --compare EARLIER

The owner decided on 13 October 2026 that the regularized drawing is the default picture,
with the house drawing kept as "as published", and that a regularization should be a
strict improvement (`docs/project/policies/regularization-policy.md`, section 12). For
every count the layer's index (`atlas/known-best/regularized/index.json`) draws, the
default picture is the view when all three hold:

1. **Exact.** Both maintained exact routes accept it, as its entry records.
2. **Side.** Its exact side is at most `U`, the case record's verified upper bound as
   `regularize_evand.verified_bound` holds it exactly, or the count is one of
   `ABOVE_U`, the views the policy's section 9, question 13 names above it.
3. **Improvement.** It improves on the house drawing under the policy's improvement rule
   (section 11), which `devtools.improvement_rule` reads from the policy and decides. Both
   drawings are measured as `devtools.regularize_select.today` measures a tree's drawing
   -- the house renderer's colouring by `census_drawing_regularity.regularity`, the house
   and stage totals by `regularize_evand.contact_partners` -- the two sides are compared
   exactly where the house witness is exact, and exactness is the view's gain where the
   house witness is only numerically checked.

Every other count is drawn from its house witness, including a view that ties its house
drawing on every goal: there the picture is the same, and the house is the record's.

`--update` writes `atlas/known-best/default-drawings.json`: one entry a drawn view, with
its default, the reason, both drawings' measures and the goals the view is better and
worse on. `--check` measures every view again and fails when the record is not what the
data gives, when a regularized default breaks the rule, or when the policy's goals or
their directions differ from the ones the code judges (`improvement_rule.problems`). It
lists, failing nothing, each count that keeps the house picture and why: "no gain",
"above U, not in the exceptions", a goal it is worse on, or an exact route's refusal.
It costs about 35 cpu-seconds: the views and their house drawings (about 20 for the 90
views of 13 October 2026) and the other 232 house drawings (14 on a loaded host,
15 October 2026), a few seconds of wall at four workers.

**The regularization state.** The owner, 15 October 2026: "The records should make it
evident which things are regularized, and if not, we should fix the record-keeping
process as well." n = 176 drew its raw house on the site for a day while the layer's
index said `regularized`, because adopting a new house lapsed the grid-slack view
`regularize_axis_components --update-atlas` had kept, and no record said so (think-gvke).
So the record's `states` gives every count n = 1..324 what is drawn, the drawn picture's
measures, the witness it was decided on (its id, its source's key, path and revision, and
its side), the runs that decided that witness, and one state:

- `regularized`: a view from Evan Daniel's regularizer, grid-slack or exact local placement
  is drawn (`STRONG_GENERATORS`);
- `regular-as-published`: the house drawing has no uneven and no near-axis square, no
  strong view of the count has lapsed, and `PENDING_ALLOWED` does not hold it for the
  runs its bead owes;
- `decided-no-better`: the strong generators ran on this very witness and drew nothing
  the improvement rule takes: the layer holds a strong generator's view of it and does
  not draw it, or `SETTLED` says so, by the witness's source and side;
- `regularization-owed`: retired. The exact algebraic houses rested here from 23 to 26
  October 2026, owed to an open bead, until grid-slack's version 2 drew them in their own
  number fields (review A4 of #756, think-mbdw). The owner, 26 October 2026: "When
  something lands on our main rendered lists, the regularization should be done." The
  name stays in the record's totals, at 0, so the record keeps its shape, and
  `--check-state` fails a count in it, a `SETTLED` entry that gives it, and a decision
  that still owes runs or an outcome (`owed`);
- `exempt`: the count is set aside on the owner's word alone (`SETTLED`): the owner's
  words, the day given and the repository file that records them, which must hold them
  (`OwnerWord`), with the reason, the bead that owns it and a review date at most
  `EXEMPTION_REVIEW_DAYS` after that word. `--check-state` fails an exemption without the
  owner's word or past its review date. The four decimal Kingbird witnesses an agent set
  aside on 15 October 2026 were the one exception, until `UNRATIFIED_UNTIL`
  (`UNRATIFIED`), until both strong generators settled them on 31 October 2026;
- `pending`: none of these, as at a count whose strong view lapsed with its witness
  (the index's `lapsed`, which `--update-atlas` writes) or that `PENDING_ALLOWED` names,
  even where the new house reads regular, or that only the axis tool's view, the
  reference and fallback, has drawn.

So a count on `main` rests in one of the first three states (`RESTING`), or is exempt on
the owner's word, or is pending only as a corrected witness `PENDING_ALLOWED` names with
an open bead.

`--check-state` is the gate, reading the record and the index, measuring nothing. The
pending counts must be exactly `PENDING_ALLOWED`: it fails on a pending count the list
does not name and on a named count that is no longer pending, so a count leaves the list
as soon as it is decided and joins it only by a reviewed change that names its bead. A
new house that reads regular does not take a count off: the list's first entries are the
record of strong views that lapsed before the index kept a `lapsed` block, so a count
leaves when the runs its bead owes decide it, or by a reviewed change that drops the
entry (review B1 of #641). So the list is an input to the state as well as a measure of
it, and the gate cannot judge two changes to it: dropping an entry whose count then reads
regular as published, which drops the runs its bead owes, and adding a count whose house
reads regular, which holds it pending. Both pass it, so both are the reviewer's, on the
bead's runs or `--compare`'s table (review C2 of #641; think-k6rj would hold the lapses
in code). It fails, too, on a `SETTLED` entry made on another witness than the one the
record names, and on one for a count that no longer needs it: one now regularized or
regular as published, or one whose strong view the layer holds, which decides it
unaided. Every run a `SETTLED` entry names must be held, under the generator it names,
by a record the retained evidence keeps (`EVIDENCE`, `run_records`): a run's block
(`run.json`) or a driver run's receipt. A block in the layer's index alone is not
enough, since the index drops a run's block once no entry draws from it; `--retain-runs`
copies the block into the evidence (`SETTLED_RUNS`) while the index still has it. Where
the record lists the counts the run covered, a receipt's counts or the reports beside a
block, the settled count must be one of them. A copy there that no `SETTLED` entry
names fails too, since the directory holds the blocks settlements rest on (review G2 of
#644). Each bead the list or an exemption names must be open, which
`devtools.check_bead_tree` holds through `deferrals`. Since the house rule, each entry is
a corrected witness's (`CORRECTED`), which names the witness it replaced; with
`--base-ref REF` the gate reads the record of the commit the change is built on, the merge
base of `REF` and `HEAD`, and holds each entry to it (`deferral_problems`), so a house moved
by any import, a Kingbird catalogue intake or a re-solve as much as an adoption, cannot be
deferred as a correction (review C3 of #660). The records tier passes `origin/main`, or the
first parent on `main` itself.

**A change that moves a house** carries both its regularizations (`moved_problems`). With
`--base-ref`, every count whose witness file differs from the base or whose witness
identifies itself otherwise is one the change moves: an adoption, a Kingbird intake, a
re-solve or a correction. Each must rest on the new witness, regularized, regular as
published or decided no better, or carry the owner's exemption, or be pending only as a
correction `PENDING_ALLOWED` names; and its flip pose (`flip_regularization`, policy
section 13) is decided again from its picture and must be the one the flip record holds.
So adoption, general regularization and flip regularization land in one change, and the
base is read whatever is deferred: a shallow clone fails, naming the remedy.

A record older than a witness is `--check`'s to catch, by deciding every count again. A
witness is identified by what it says of itself -- its source's key, path and revision,
and its side -- never by a digest of its bytes (OR-16); its id is the count's
(`W-known-best-nNNN`) and names no house, so the gate's comparison of it only holds each
row to its count.

`--compare EARLIER` reads two records, measuring nothing, and lists each count whose
state, drawn picture or witness differs, with both pictures' uneven and near-axis squares
and full shared sides: the table an adoption gives its pull request for the counts it
re-houses, from its base branch's record (review A1 of #641). It names the goals at each
count whose strong view gives way to a drawing worse than it on a goal of the improvement
rule, whatever drew it: the axis tool's view, as at #657's seven, or a house drawing, as
at n = 176 (review D1 of #641). Where such a count still reads pending, it marks the
obligation every re-housed count carries, that its runs are owed in this pull request:
the owner's rule is to adopt the smallest packing and then regularize it, so a re-housed
count's runs are never deferred (review E1 of #641, and the import runbook's "The House
Rule"). A count its runs have since regularized or decided is listed with the goals and
not marked (review E2).


The site's drawings (`render_frontier_page`), the atlas tiles (`overview_sections`) and
the posters (`build_known_best_atlas`) read the record through `regularized_defaults`,
which refuses a record whose counts, views or generators are not the index's. Reading
it measures nothing: the measuring code is imported only to measure, so its readers stay
light.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime, timedelta
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any, NamedTuple

from strif import atomic_output_file

from devtools import improvement_rule
from devtools.improvement_rule import MEASURES
from devtools.regularize_axis_components import (
    ABOVE_U,
    ALGORITHM,
    EVAND_AUTHOR_GENERATOR,
    EVAND_GENERATOR,
    LAPSED,
    LOCAL_STENCIL_GENERATOR,
)
from sqpack import retained_json
from sqpack.known_best import DEFAULT_DRAWINGS_SAMPLE_STRIDE, sampled_sequence
from sqpack.workers import worker_count
from sqpack.yamlio import load_yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
INDEX = ROOT / "atlas/known-best/regularized/index.json"
#: The retained evidence of regularization runs, one directory per batch
#: (`<bead>-<date>/<run directory>/`): a grid-slack run's block (`run.json`) and a driver
#: run's `receipt.json`, beside its reports (`n-<count>/report.json.gz`).
EVIDENCE = ROOT / "cases/regularized_drawings"
EVIDENCE_PATH = "packing/cases/regularized_drawings/"
#: The batch of the layer index's blocks that `SETTLED` rests on, one `<run id>/run.json`
#: for each run a settlement names that no other retained evidence holds, copied from the
#: index by `--retain-runs` while the index still holds it. The index keeps a run's block
#: only while an entry draws from it (`regularize_axis_components.carried_index`), and a
#: settlement rests on its runs for as long as it stands (review F1 of #644). A copy is
#: deleted with the last settlement that names its run, and `--check-state` fails on one
#: that outlives it (`orphaned_copies`, review G2 of #644), as the layer's check fails on
#: an index block that draws no entry.
SETTLED_RUNS = "settled-runs"
RECORD = ROOT / "atlas/known-best/default-drawings.json"
RECORD_PATH = "packing/atlas/known-best/default-drawings.json"
CONTRACT = "packing.squares:DefaultDrawings/v2"
SCHEMA = "default-drawings.schema.yaml"
GENERATOR = "python -m devtools.default_drawings"
REGULARIZED = "regularized"
HOUSE = "house"
VIEW = "view"
#: How a refused count's reason reads, beside the improvement rule's own words.
ROUTE_REFUSED = "an exact route refused it"
UNKNOWN_U = "U is unknown"
ABOVE_BOUND = "above U, not in the exceptions"

#: The regularization states a count's drawing is in (the module's docstring).
REGULARIZED_STATE = "regularized"
REGULAR_AS_PUBLISHED = "regular-as-published"
DECIDED = "decided-no-better"
#: Retired on 26 October 2026: not regularized, with its regularization owed to an open
#: bead, as the exact algebraic houses were from 23 to 26 October (review A4 of #756). An
#: open bead let them rest on `main` unregularized, which the owner called a serious
#: process failure. The name stays in `STATES`, so the record's totals keep their shape
#: and count it at 0, and `--check-state` fails a count in it (`RETIRED`).
OWED = "regularization-owed"
EXEMPT = "exempt"
PENDING = "pending"
STATES = (REGULARIZED_STATE, REGULAR_AS_PUBLISHED, DECIDED, OWED, EXEMPT, PENDING)
#: The states a count rests in on `main` by its own record: regularized, regular as
#: published, or decided no better by the strong generators' runs on its witness. An
#: exemption rests only on the owner's word (`OwnerWord`), and a pending count only as a
#: corrected witness `PENDING_ALLOWED` names.
RESTING = (REGULARIZED_STATE, REGULAR_AS_PUBLISHED, DECIDED)
#: The states nothing may rest in.
RETIRED = frozenset({OWED})
#: How long after the owner's word an exemption stands before the owner reviews it (review E4 of
#: the intake review of 26 October 2026).
EXEMPTION_REVIEW_DAYS = 14
#: The generators whose drawn view makes a count `regularized`: Evan Daniel's regularizer,
#: the grid-slack port of his placement, and exact local placement. The axis tool supplies
#: the reference and fallback drawing (policy section 4). `regularize_local_stencil/2`
#: (partial face-tweak patches on top of the axis view) is intentionally excluded so a
#: partial patch cannot mask an unregularized grid as `regularized`.
STRONG_GENERATORS = frozenset(
    {
        EVAND_GENERATOR,
        EVAND_AUTHOR_GENERATOR,
        LOCAL_STENCIL_GENERATOR,
        "regularize_grid_slack/0",
        "regularize_grid_slack/1",
        "regularize_grid_slack/2",
        "regularize_grid_slack/3",
    }
)
#: A bead id, which every `PENDING_ALLOWED` entry and exemption names.
BEAD = re.compile(r"\bthink-[0-9a-z]{4}\b")


class OwnerWord(NamedTuple):
    """The owner's word that exempts a count: the owner's words exactly as given, the day
    given (`YYYY-MM-DD`), and the repository-relative file that records them,
    optionally with a `#fragment`. The gate finds the words in that file, so an exemption
    rests on what the record shows the owner said, not on an agent's summary of it."""

    quote: str
    said_on: str
    recorded_in: str


class Settled(NamedTuple):
    """A count the strong generators decided, or that is set aside, on one witness: its
    state (`DECIDED` or `EXEMPT`); that witness as it identifies itself, exactly as it
    writes them -- its source's key, path and revision (`None` where the source pins
    none) and its side; the runs that decided it as (generator, run id); what they
    found; and where the record says so, or for an exemption, the bead that owns it.

    An exemption carries the owner's word (`owner_word`) and the day it is to be reviewed
    by (`review_by`, `YYYY-MM-DD`), at most `EXEMPTION_REVIEW_DAYS` after that word. `owed`
    is retired with `OWED`: a decision that still owes runs or a recorded outcome is not a
    decision, and the gate fails one that names it."""

    state: str
    source: str
    path: str
    revision: str | None
    side: str
    runs: tuple[tuple[str, str], ...]
    outcome: str
    evidence: str
    owed: str | None = None
    owner_word: OwnerWord | None = None
    review_by: str | None = None


#: Both generators ran again on 16 October 2026 at the ten counts decided on 15 October
#: whose decision still owed runs or a per-count outcome (think-0ut1), each on the witness
#: the record names: Evan Daniel's regularizer, and grid-slack at 0.5, 1 and 5 degrees. The
#: #518 runs (`evand-regularize-refreshed-adopt518-v2`, `grid-slack-on518`) and the runs of
#: 12 and 13 October had decided them first, but their receipts keep only aggregates; the
#: atlas README's think-0ut1 paragraph of 16 October gives each count's outcome on these,
#: and `cases/regularized_drawings/think-0ut1-2026-10-16/` keeps their receipts, per-count
#: reports and the selection's report (review A2 of #653).
_LEFTOVERS = (
    ("evand-regularize", "evand-regularize-leftovers-1016"),
    ("regularize_grid_slack/1", "grid-slack-leftovers-deg05-1016"),
    ("regularize_grid_slack/1", "grid-slack-leftovers-deg1-1016"),
    ("regularize_grid_slack/1", "grid-slack-leftovers-deg5-1016"),
)
_README_LEFTOVERS = (
    "packing/atlas/known-best/README.md, the think-0ut1 paragraph of 16 October 2026, and "
    "the runs' receipts, reports and selection in "
    "packing/cases/regularized_drawings/think-0ut1-2026-10-16/"
)
_T146 = (
    "the house is Evan Daniel's own regularized list (T-146): his regularizer and "
    "grid-slack at 0.5, 1 and 5 degrees each draw no change, and the axis tool's view does "
    "not improve on it"
)
_KINGBIRD = "Kingbird derived numerical facts"
_KINGBIRD_PATH = "resources/web/known-best-packings/sources.json"
_DANIEL = "[Daniel regularized lists 2026-10-10]"
_DANIEL_REVISION = "ea1a2f23678a13bd1d252f9f4c95ca5dd2ffd2b7"


def _ostashev(n: int) -> str:
    """The path Ostashev's compositions of 12 October 2026 keep count `n`'s record at."""
    return f"resources/web/dostashev-compositions-2026-10-12/source/records/n{n:04d}.sqcert"


def _daniel(n: int) -> str:
    """The path Evan Daniel's regularized list of 10 October 2026 keeps count `n` at."""
    return (
        "resources/web/evand-regularized-2026-10-10/source/search/regularize/lists/certs/"
        f"n-{n:03d}.cert.gz"
    )


#: The same generators on the re-housed counts 232 to 304, whose selection did not finish
#: by that pass's stop time; selected the same day (think-r3cl), they draw grid-slack's
#: views at 232, 264, 271 and 302, and decide 237, 303 and 304 no better. The selection's
#: report is beside the runs' receipts and reports.
_RUNZ7WN_B = (
    ("evand-regularize", "evand-regularize-z7wn-b-1016"),
    ("regularize_grid_slack/1", "grid-slack-z7wn-b-deg05-1016"),
    ("regularize_grid_slack/1", "grid-slack-z7wn-b-deg1-1016"),
    ("regularize_grid_slack/1", "grid-slack-z7wn-b-deg5-1016"),
)
_README_R3CL = (
    "packing/cases/regularized_drawings/think-z7wn-2026-10-16/selection-r3cl.md, the "
    "selection of 16 October 2026 (think-r3cl)"
)
#: The exact side of PR 622's certificate at 29 (T-195), as the witness writes it: a
#: 2,399-digit numerator over a 2,398-digit denominator. A witness is identified by what it
#: says of itself, its side included, never by a digest (OR-16).
_PINGYOU_622_SIDE = (
    "24534865107674036688168549876397025785476132874112370099771467927504056975875987"
    "77668145598587502424425421357288609726145808428876745555919765393868948864990206"
    "62286626848533913966633270140339323737234775060697104252262187505267061358915851"
    "79797517343019488443339867249715360890013756666854628979176900944993305442261602"
    "77284218083844005366742091748039518022006666660233451172245387959497299819113861"
    "28340341896665100599050504265681164283786407315438108077478915422848640383699076"
    "43508459843509205620695587608368557533498173488519528447981793482358600152308521"
    "63145956559276701418305250119915193107656287925010688761601527805087597811971792"
    "68992186800118087023909939965361958306702609723503874438188234266623690274961939"
    "45575599138014543670320983369783863929251334778825936608589267984001537304179324"
    "15878924619610880223619348113329454870929533547434625652754461365998474686847046"
    "08577274846756785373467411640198568845679869139347049569273216862095508086041384"
    "57927403334411832210594036476801938126308790969489032002021963023705206483679471"
    "87214968789056661144389943565321419179966749976411146945938503309512793134432345"
    "94489332752841251812776837931042560505314528047253344037905647836681805405579257"
    "44070464684545649032408833632838438910661813484030778674222303675402958374138153"
    "08543924829667973070112669111163074263265363784962579954037987883060749995840080"
    "64456269507685529001800497290208398222379180539136927583744454106959862011788372"
    "54745307861725778970345267181802138568964810374228407899464496680162178116797606"
    "10463125992408924815443704237392503330727294276976623931542451819584620598000836"
    "15350602136442050991498160406550581403871763691753471266519232897389831797360344"
    "53072062298517733929444973959326041866213931560671058617171889088120835739271365"
    "35358856787853147769752657730277662762515348885609987478718547425316041473122468"
    "61515016754027283525809340993977339632387150516279686869114144592751846834247841"
    "63644191544707377182384601048542578683951517983159198963572073487749781532348390"
    "08179306631105379097719789516495945021258170771585856339925841130400359900631907"
    "71676638008750196238260947567192223098009081412463590940694060896119814169874075"
    "70927946930756422932236652442311952880289753229889653917790471125660627044950535"
    "98855543586959655153825911476583276679048841183248477236083548767128421313596442"
    "7186102124863000233796141278872662965770217771690365276248657719966519254396208/"
    "41347411015147748251287955567160422279617987859239061824613584602399184247825674"
    "13226407211403203065887739199609118084844533471798679416900735032687473222139680"
    "76006559094094407823401801537033444312877260793306044400082661776942964688219458"
    "32205999632731242257260717779327387645957779877214823657835103370194812365068788"
    "36287721256689347799807863951388092667648197563925993938390556531505228608954855"
    "29293004672639966571375190573083365201721019066382782566132236506372426288324674"
    "33804926049277865237218259318318863031550635516547101545781692386523673831020787"
    "92000130468658641539801741146889224943442810013209072949461457217339392927864030"
    "59116989288372683988488059416746048774924358905633169025369984204347957808888495"
    "49889513409368609249553227431949773804765028989034108545248182036520277951981446"
    "92092594657450033887027432586825094110442844464606853681664319033486389387445736"
    "21403464889523242930520038312392150147083882481705024302215381042706791295694277"
    "22193918248455604437475474008431950491989305331462855749825302334596428036422858"
    "52596410633979360461440217163898024968451883257550199336829150031495720132797637"
    "31913264598706340450121269932170582476688705368126175248788091174208411171394871"
    "55861188264600298662434129558130752551286136826069371764680379350975554487045698"
    "43358216916775243025949351743902174698612665846213152609786378184952030306093106"
    "80875135425749443779193739755732050366810599520820930553588619142477299518316016"
    "81557959734887161232096934217562946534899419639879634706706759394425997807131721"
    "44359901210230692152439814696253554319377531586894873990381499235730768339867996"
    "86732890744823381024234289923436659737078805465893495441021549009306162829983536"
    "14156505027352742543847229448221211898894817332214805992255410331505217916020972"
    "36911676058943766150551365114305649138572343660857535228979083917905543053139843"
    "75048491274393330770413456336582887012744016602241114055045371164537704080571586"
    "22807992989580395169584310920208363606697557856711363193133466958199740504741139"
    "17337370449084604146353831484738751871298385136659525010746969348827942534339711"
    "92933755977720504524873133357341659688546119774713214582599313041195626495367274"
    "48571787434581111683008052767060968335151345147021365771884720299126238475312830"
    "31692405241550695989903352952233750694266905747073315282264735651376143483435574"
    "343954773982361734961798348911999812513553974602740493739669761924137585813615"
)
#: The strong generators on T-195's witness at 29, run before its adoption on the witness
#: the adoption writes byte for byte (think-30n2); their receipt, reports and run blocks are
#: in the evidence directory `_README_622` names.
_RUN622 = (
    ("evand-regularize", "evand-regularize-adopt-2026-10-16-n29-evand"),
    ("regularize_grid_slack/1", "grid-slack-adopt-2026-10-16-n29-grid-0.5"),
    ("regularize_grid_slack/1", "grid-slack-adopt-2026-10-16-n29-grid-1"),
    ("regularize_grid_slack/1", "grid-slack-adopt-2026-10-16-n29-grid-5"),
)
_README_622 = "packing/cases/regularized_drawings/think-30n2-2026-10-16/README.md"


#: Both generators on the 37 witnesses the adoption of 17 October 2026 moved to T-174
#: (think-3mry): Evan Daniel's regularizer and grid-slack at 0.5, 1 and 5 degrees, on the
#: 35 counts that read pending once the axis tool redrew them, and in runs of their own
#: (`adopt174-c-*`) on 103 and 261, which read regular as published. The selections drew
#: eleven views, 261's among them; these runs decided 25 others no better, and 103 stays
#: regular as published. Their receipts, reports and the selections' reports are in
#: packing/cases/regularized_drawings/think-3mry-2026-10-17/.
_RUN3MRY = (
    ("evand-regularize", "evand-regularize-adopt174-1017"),
    ("regularize_grid_slack/1", "grid-slack-adopt174-deg05-1017"),
    ("regularize_grid_slack/1", "grid-slack-adopt174-deg1-1017"),
    ("regularize_grid_slack/1", "grid-slack-adopt174-deg5-1017"),
)
_README_3MRY = (
    "packing/cases/regularized_drawings/think-3mry-2026-10-17/selection-adopt174.md, the "
    "selection of 17 October 2026 (think-3mry), beside the runs' receipts and reports"
)

#: Both generators on the witness the adoption of 25 October 2026 wrote at 304, Evan
#: Daniel's exact descent of the packing T-241 certifies (T-242, think-hx0e): his
#: regularizer and grid-slack at 0.5, 1 and 5 degrees. Every view goes to review at row 7
#: and draws more light squares than the axis tool's view of the witness, so the count was
#: decided on that view (`SETTLED`) until the pass of 5 November 2026 moved 304 to T-273
#: (think-lrj4) and its entry left (evidence in
#: packing/cases/regularized_drawings/think-hx0e-2026-10-25/).

#: Both generators ran on the three witnesses the adoption of 22 October 2026 moved to Evan
#: Daniel's regularized views of 20 October (T-225, think-ql4v), 204, 229 and 260, and drew
#: grid-slack's 0.5-degree view at 229; 204's and 260's decisions left when the passes of
#: 23 and 31 October 2026 moved those counts (evidence in
#: packing/cases/regularized_drawings/think-ql4v-2026-10-22/).
#: The algebraic houses the pass of 23 October 2026 adopted (think-ot5c) at 102, 123, 153,
#: 207, 258, 259 and 302 were `OWED` here, to think-mbdw, from 23 to 26 October 2026:
#: grid-slack's version 1 had no exact frame on a number-field witness, and Evan Daniel's
#: solves are rational sides above the algebraic `U`. Version 2 draws each in its own
#: field, and the layer draws all seven, so no entry is left (evidence in
#: packing/cases/regularized_drawings/think-mbdw-2026-10-26/).

#: Both generators on the eight witnesses the adoption of 31 October 2026 wrote (think-3guf):
#: Evan Daniel's regularizer and grid-slack at 0.5, 1 and 5 degrees on 130, 172, 204, 232,
#: 260, 293, 299 and 307. The selection drew grid-slack's views at six counts and decided
#: 299 and 307 (`SETTLED`); 130's and 260's entries, decided on the earlier witnesses, left.
#: The regularizer's solved views at 130 and 307 lie below the new houses and are register
#: candidates (think-ruu2). Their receipts, run blocks, reports and the selection's report
#: are in packing/cases/regularized_drawings/think-3guf-2026-10-31/.
_RUN3GUF = (
    ("evand-regularize", "evand-regularize-adopt-2026-10-31-n130-307-evand"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-10-31-n130-307-grid-deg05"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-10-31-n130-307-grid-deg1"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-10-31-n130-307-grid-deg5"),
)
_README_3GUF = (
    "packing/cases/regularized_drawings/think-3guf-2026-10-31/README.md and "
    "selection-adopt-2026-10-31-n130-307.md, the selection of 31 October 2026 (think-3guf), "
    "beside the runs' receipts and reports"
)

#: Both generators on the two witnesses the adoption of 4 November 2026 wrote (think-ybep):
#: Evan Daniel's regularizer and grid-slack at 0.5, 1 and 5 degrees on 204 and 299. The
#: selection drew grid-slack's 0.5-degree view at 299 and decided 204 (`SETTLED`); 299's
#: entry, decided on the earlier witness, left. The regularizer's solved views at 204 and
#: 299 lie below the new houses and are register candidates (think-w64i). Their receipt,
#: run blocks, reports and the selection's report are in
#: packing/cases/regularized_drawings/think-ybep-2026-11-04/. 204's entry left when the pass
#: of 5 November 2026 moved 204 to T-268 (think-lrj4).

#: Both generators on the witness the adoption of 5 November 2026 wrote at 260 (think-o7ly):
#: Evan Daniel's regularizer and grid-slack at 0.5, 1 and 5 degrees. None draws a view:
#: grid-slack's relaxed rows overlap at the witness's side at every threshold, and the
#: regularizer's solve finds the witness not jammed, as a packing with contact-free squares
#: is, so the selection decided 260 (`SETTLED`) and the axis tool's view stays drawn. Their
#: receipt, run blocks, reports and the selection's report are in
#: packing/cases/regularized_drawings/think-o7ly-2026-11-05/. Its entry left when the pass of
#: 6 November 2026 moved 260 to T-269 (think-lrj4).

#: Both generators on the seven witnesses the adoption of issue 914 wrote, at 175, 204,
#: 268, 293, 303 and 304 on 5 November 2026 and at 260 on 6 November 2026 (think-lrj4):
#: Evan Daniel's regularizer and grid-slack at 0.5, 1 and 5 degrees. The selection drew the
#: regularizer's views at 175, 204 and 268 and grid-slack's at 260 (0.5 degrees) and 303 (5
#: degrees), and decided 293 and 304 (`SETTLED`); 204's, 260's and 304's entries, decided on
#: the earlier witnesses, left. No view lies below a house. Their receipt, run blocks,
#: reports and the selection's report are in
#: packing/cases/regularized_drawings/think-lrj4-2026-11-05/.
_RUNLRJ4 = (
    ("evand-regularize", "evand-regularize-adopt-2026-11-05-n175-304-evand"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-05-n175-304-grid-deg05"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-05-n175-304-grid-deg1"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-05-n175-304-grid-deg5"),
)
_README_LRJ4 = (
    "packing/cases/regularized_drawings/think-lrj4-2026-11-05/README.md and "
    "selection-adopt-2026-11-05-n175-304.md, the selection of 6 November 2026 (think-lrj4), "
    "beside the runs' receipt, blocks and reports"
)


#: Both strong generators on the witnesses the pass of 20 November 2026 adopted at 268 and
#: 270 (think-78aj): grid-slack at 0.5, 1 and 5 degrees and Evan Daniel's driver.
_RUN78AJ = (
    ("evand-regularize", "evand-regularize-adopt-2026-11-20-n268-270-evand"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-20-n268-270-grid-deg05"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-20-n268-270-grid-deg1"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-20-n268-270-grid-deg5"),
)
_README_78AJ = (
    "packing/cases/regularized_drawings/think-78aj-2026-11-20/README.md and "
    "selection-adopt-2026-11-20-n268-270.md, the selection of 20 November 2026 "
    "(think-78aj), beside the runs' receipt, blocks and reports"
)

#: Both generators on the four decimal Kingbird witnesses at 39, 55, 290 and 291 that an
#: agent set aside on 15 October 2026 with no strong run (think-yk2h), run on 31 October
#: 2026: Evan Daniel's regularizer and grid-slack at 0.5, 1 and 5 degrees. Grid-slack's
#: version 2 draws each in the bound frame at 39 and 55 and at the witness's side at 290
#: and 291. The selection drew Evan Daniel's solved view at 39, exactly verified at U, which
#: replaces the numerically checked witness, and decided 55, 290 and 291, where every view
#: ties the house drawing on every measure, is better only on exactness and is row 10's
#: "no change", so none is adopted (`SETTLED`; the owner's question whether exactness
#: alone earns the picture is think-j68m). Their receipt, blocks, reports and the selection's
#: report are in packing/cases/regularized_drawings/think-yk2h-2026-10-31/.
_RUNYK2H = (
    ("evand-regularize", "evand-regularize-yk2h-2026-10-31-n39-291-evand"),
    ("regularize_grid_slack/2", "grid-slack-yk2h-2026-10-31-n39-291-grid-deg05"),
    ("regularize_grid_slack/2", "grid-slack-yk2h-2026-10-31-n39-291-grid-deg1"),
    ("regularize_grid_slack/2", "grid-slack-yk2h-2026-10-31-n39-291-grid-deg5"),
)
_README_YK2H = (
    "packing/cases/regularized_drawings/think-yk2h-2026-10-31/README.md and "
    "selection-yk2h-2026-10-31-n39-291.md, the selection of 31 October 2026 (think-yk2h), "
    "beside the runs' receipt, blocks and reports"
)


_T225 = "[Daniel regularized lists 2026-10-20]"
_T225_CERTS = "resources/web/evand-regularized-2026-10-20/source/search/regularize/lists/certs/"
_T225_REVISION = "0075967bace18a3deabcc0baa64c2fb294fc80a0"

#: Completed strong runs on the issue-1062 certificate, retained for its settlement.
_RUNEUMC = (
    ("evand-regularize", "evand-regularize-adopt-2026-11-21-n232-evand"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-21-n232-grid-deg05"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-21-n232-grid-deg1"),
    ("regularize_grid_slack/2", "grid-slack-adopt-2026-11-21-n232-grid-deg5"),
)
_N232_DE_WINTER_SIDE = (
    "92703127197294858779292063734133204959893252799943567545855881479020181105871844879478"
    "19712951080632778709877682641406525792984329872459482528829890785707061495821652810135"
    "54721957941275766601223758618633756721714700717261727809890036375810063132982646459073"
    "46199898695829608756544458979094261177360542892752250197218749981984024175244876880895"
    "53767430972198452589477200328335963025106448602551664593698321331048229820084561043844"
    "78708903409606723444537481367374672976956468907916920068762561828923419113191989892722"
    "0533576604045243998141553076352626536963615334791811819997/588235294117647058823529411"
    "76470588235294117647058823529411766013974715925740146733636115119354686915110987553582"
    "09662851003412409998613097415830870789023204721760176470588235294117647018137898377225"
    "98667956670720086238899315152071578554137848370269991690764572029136234457299724620019"
    "11827021396394902003797971062575126951949802345114397930387298286531342533652774172351"
    "53087014584478669075254550569481310008387127959448657537089992278494012076503787907042"
    "23290535374100416479150656560741613024941133941238391330897600414405049312657790600260"
    "891462129807065622784225881935"
)


#: The counts whose drawing is not regularized and not regular as published, settled on
#: purpose: each named with the witness it was settled on, so a new witness makes the
#: count `pending` again. Written from the evidence the audit of 15 October 2026 found
#: (think-y1x3); the run receipts keep only aggregates, so `evidence` says where each
#: outcome is written down, and `owed` names what is still to run or record. The ten
#: decided counts owed think-0ut1 runs or per-count outcomes until its runs of 16 October
#: 2026 (`_LEFTOVERS`). Recording each run's per-count outcome on the index, so that a
#: decision needs no entry here, is think-4ov9. The gate fails on an entry whose witness
#: has changed or whose count no longer needs it.

SETTLED: dict[int, Settled] = {
    29: Settled(
        DECIDED,
        "[PingYou PR 622 certificate 2026-10-15]",
        "resources/web/pingyou-pr622-certificate-2026-10-15/facts/n-029.yaml.gz",
        "31155575ce1e6b461f77bfc9f3e201adf101115b",
        _PINGYOU_622_SIDE,
        _RUN622,
        "grid-slack changes no square at 0.5, 1 and 5 degrees and ties the house drawing on "
        "every goal; Evan Daniel's view, 5.93e-20 above the certificate's side, is held at "
        "row 4, and his same-side re-solve refuses the certificate's 2,399-digit literal",
        _README_622,
    ),
    55: Settled(
        DECIDED,
        _KINGBIRD,
        _KINGBIRD_PATH,
        None,
        "7.9457710075039129789580095385274780713965449730227",
        _RUNYK2H,
        "Evan Daniel's solved view and grid-slack's views at 0.5, 1 and 5 degrees are each "
        "exactly verified at U and one to one with the witness; each ties the house drawing "
        "on every measure and is better only on exactness, and row 10 reports no change "
        "(nothing visible changes), so the selection adopts none; whether exactness alone "
        "should earn the picture is the owner's question (think-j68m)",
        _README_YK2H,
    ),
    68: Settled(
        DECIDED,
        "[PingYou PR 574 certificates 2026-10-13]",
        "resources/web/pingyou-pr574-certificates-2026-10-13/facts/n-068.yaml.gz",
        "4c319c24a6217dbbbf05e79ebb7e2dc5be0a2cde",
        "929681207264358423472447734663842353544712296027934571642659724802695262831518"
        "066785358670746872082489432142934671956597915411239497251630337522271085517445"
        "622515762840344032037161663328667527471267466117523970718617413700884497032235"
        "5579194107487018099253642045085283732525025286559935/1056600571100771183749261"
        "187443033325390495084119727074531770304234311920295383017609296645477449604555"
        "608283511875119932868401074842185927030175152572735402624973730937773037226920"
        "838854442380447085914701328645860460427517009221703698952120142237130389011811"
        "364286948629355167571657144",
        _RUN3MRY,
        "Evan Daniel's same-side view and grid-slack's views at 0.5, 1 and 5 degrees "
        "each tie the axis tool's view of this witness on every goal of the "
        "improvement rule, and his solved view is held at row 4 (solved about 1e-19 "
        "above U)",
        _README_3MRY,
    ),
    84: Settled(
        DECIDED,
        "[PingYou PR 574 certificates 2026-10-13]",
        "resources/web/pingyou-pr574-certificates-2026-10-13/facts/n-084.yaml.gz",
        "4c319c24a6217dbbbf05e79ebb7e2dc5be0a2cde",
        "643848336672378144388330971905263096473299811191218206394905407404656989308393"
        "758025217071610231666737538564016203250451453535531735003610521318534480388660"
        "376021020379809831875350191184275109547523803708422931841876965601518064883643"
        "879798749343690306770736088274942389043353555402079/66390252153249964848490970"
        "128851986115452292249127039433602332899858427040521450875992257319377684357754"
        "397985211363615917122487043330833624519279861420299203763062813702520502655643"
        "439486627578101219474036231278819400620924130776903984784590846522947312025217"
        "853673052062616008141844",
        _RUN3MRY,
        "Evan Daniel's same-side view and grid-slack's views at 0.5, 1 and 5 degrees "
        "draw no change, and his solved view is held at row 4 (solved about 1e-19 "
        "above U)",
        _README_3MRY,
    ),
    86: Settled(
        DECIDED,
        "[PingYou PR 574 certificates 2026-10-13]",
        "resources/web/pingyou-pr574-certificates-2026-10-13/facts/n-086.yaml.gz",
        "4c319c24a6217dbbbf05e79ebb7e2dc5be0a2cde",
        "747006558015504798302738133119714840926878053666735648180539553919696972428914"
        "204890714553258186740743424243711594196641336092871509540352947296613988751347"
        "266253888455730749047542501395039192831203221005360874082619558845273944074707"
        "256235410212663877421093461196296785919799607486664769961474087449726370973304"
        "613014836767877849459433196893483264211123745725539455314796752433986682441103"
        "948133069031186656966819662760860201608841171693703387189576564677166307840733"
        "8224233/7606576698916632917882309203756583714151080929171963479010227814904697"
        "486397593532374940965756104462132288557867049630261359061661126954881342824568"
        "316663426582268854749592686115907449381761548780674818474014072464178380227255"
        "887731418103532920241051138467150681463674165533175007503725480393055744527848"
        "081743424069863202988483802349761681688850418660195344283951525797765562694717"
        "687475419343028710152372684282366127268886838745848288664707127405785277651810"
        "42538897450833",
        _RUN3MRY,
        "Evan Daniel's same-side view and grid-slack's views at 0.5, 1 and 5 degrees "
        "draw no change, and his solved view is held at row 4 (solved about 1e-19 "
        "above U)",
        _README_3MRY,
    ),
    108: Settled(
        DECIDED,
        "[PingYou PR 574 certificates 2026-10-13]",
        "resources/web/pingyou-pr574-certificates-2026-10-13/facts/n-108.yaml.gz",
        "4c319c24a6217dbbbf05e79ebb7e2dc5be0a2cde",
        "784486179677573581991671750502627647690849586315837067524969581719432573131816"
        "575701996805775810683190356963481048249437688278531515088276722668684203536782"
        "312550970389724710204791776796466633913283058017708370027620419738095784643318"
        "869869830251266633372895467029627071662430818071267/71939390732892786308108684"
        "741508629641699074976010803840294931177844619752318328260334740244990201471845"
        "694327319816922121412586841233786246385477865838612662698183807605944712358552"
        "400692382953629903438860750830990483480097357305500507667288338480599543227312"
        "734648617526189636189266",
        _RUN3MRY,
        "Evan Daniel's solved view is held at row 4 (solved about 1e-19 above U, no "
        "change), and grid-slack's views at 0.5, 1 and 5 degrees draw no change",
        _README_3MRY,
    ),
    110: Settled(
        DECIDED,
        "[PingYou PR 574 certificates 2026-10-13]",
        "resources/web/pingyou-pr574-certificates-2026-10-13/facts/n-110.yaml.gz",
        "4c319c24a6217dbbbf05e79ebb7e2dc5be0a2cde",
        "173663815675352328522530738839649178226370429052114325009565122468752427566886"
        "040142496939572547493521538871680177886784685660067988558300505781759247494661"
        "791942728494500785058547542251774176011048347398804454467035404350036123234434"
        "848224817204803415547359683034194634769162292208343541134082649175571991442487"
        "394708127760439461079943569185448096251767985047595371779536995527962679995953"
        "826638334532585420844178952672877775942200282290018325642025194505348498748062"
        "456373477493862527761942600162717120167739854981234821624096515931832889769009"
        "164597048494365339623904693568519457109459470222225020128893895482406922552793"
        "7323799708655609575735471205730940600/1579223754907703588249269126053785486371"
        "752362463141869376321253053109519120271730434673878166738824513913598652614238"
        "454765866139956780124134134449691850542455748662727412191191486264540500089910"
        "974195167465803747776488864888942376178820916895746250164107351819791927612932"
        "735820352394699021986494301057736801334046672197781033284895497161993360298449"
        "128214536858594727925824994547374229118602390855917987070430218418640865149535"
        "847850044284281604602441378797057152521204550826379240407311414768190569989314"
        "566854718688690015477903135669294529997582120838968716451199101318897286882839"
        "17771128103651336300108117008007118650473164721287977855213489447690135489",
        _RUN3MRY,
        "Evan Daniel's solved view is held at row 4 (solved about 1e-19 above U), and "
        "grid-slack's views at 0.5, 1 and 5 degrees are refused at row 7: worse than "
        "the axis tool's view on light and uneven squares and both totals of shared "
        "sides",
        _README_3MRY,
    ),
    208: Settled(
        DECIDED,
        "[PingYou PR 574 certificates 2026-10-13]",
        "resources/web/pingyou-pr574-certificates-2026-10-13/facts/n-208.yaml.gz",
        "4c319c24a6217dbbbf05e79ebb7e2dc5be0a2cde",
        "244337722756614881947904606513320201490581227795561103036344169239122759470663"
        "709072243749437495607797007171810630029252773599638037131220289587214774637276"
        "170745093112169016651031100229836118182824430215092328823015501164347923342823"
        "197134457172229998629024531739549878705274188567029778659391592076034273080109"
        "741132053583559435144392806490300443944843635196092131201204130986465362476425"
        "617877005993032020677262999556238950/16371564570278680484751897861265524087888"
        "488370784709062226348587123820258650942158462067366428318298277786625630152850"
        "003470950258928993064051012823853626225606385988741677340779596770163853076200"
        "671207882324160231142848859870688323163495056542936932146532446038920443793258"
        "796318215074124100102971089938482904688852559307234252742490902114291898386420"
        "412410987283598704613377092247288341299163355582395905801288406437968727",
        _RUN3MRY,
        "Evan Daniel's solved view is held at row 4 (solved about 1e-19 above U, no "
        "change), and grid-slack's views at 0.5, 1 and 5 degrees draw no change",
        _README_3MRY,
    ),
    290: Settled(
        DECIDED,
        _KINGBIRD,
        _KINGBIRD_PATH,
        None,
        "17.53553390593273762200422181052425",
        _RUNYK2H,
        "Evan Daniel's same-side view and grid-slack's views at 0.5, 1 and 5 degrees are "
        "each exactly verified at the witness's side, U, and one to one with it; each ties "
        "the house drawing on every measure and is better only on exactness, and row 10 "
        "reports no change (nothing visible changes), so the selection adopts none; his "
        "solved view is held at row 4 (1.75e-19 above U); whether exactness alone should "
        "earn the picture is the owner's question (think-j68m)",
        _README_YK2H,
    ),
    291: Settled(
        DECIDED,
        _KINGBIRD,
        _KINGBIRD_PATH,
        None,
        "17.53553390593273762200422181052425",
        _RUNYK2H,
        "Evan Daniel's same-side view and grid-slack's views at 0.5, 1 and 5 degrees are "
        "each exactly verified at the witness's side, U, and one to one with it; each ties "
        "the house drawing on every measure and is better only on exactness, and row 10 "
        "reports no change (nothing visible changes), so the selection adopts none; his "
        "solved view is held at row 4 (1.75e-19 above U); whether exactness alone should "
        "earn the picture is the owner's question (think-j68m)",
        _README_YK2H,
    ),
    305: Settled(
        DECIDED,
        "[squares project regularized n305 2026-11-23]",
        "cases/register_candidates/think-huum-2026-11-23/certificates/n-305.cert",
        "think-huum-2026-11-23",
        "44864389596853971677645995840034572507912162990586880878860956041536014514347204438234416389597/2500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
        (
            (EVAND_GENERATOR, "evand-regularize-fix-2026-12-07-n305-evand"),
            ("regularize_grid_slack/3", "grid-slack-fix-2026-12-07-deg0p5"),
            ("regularize_grid_slack/3", "grid-slack-fix-2026-12-07-deg1"),
            ("regularize_grid_slack/3", "grid-slack-fix-2026-12-07-deg5"),
        ),
        "regularize_grid_slack/3 completes cleanly at 0.5, 1 and 5 degrees (row 10 "
        "no-change, tying the house drawing on every goal of the improvement rule); "
        "Evan Daniel's driver times out at 180 s. The exact house certificate stays drawn.",
        "packing/cases/regularized_drawings/fix-regularization-2026-12-07/README.md",
    ),
    268: Settled(
        DECIDED,
        "[de Winter s268 upper bound 2026-11-17]",
        "resources/web/de-winter-s268-upper-bound-2026-11-17/source/n268/n268_exact.json.gz",
        "a1ba5019e787e407646293d7bef81d63c9951b32",
        "8435006925202232172230076700390296999482947661447087509257467/"
        "500000000000000000000000000000000000000000000000000000000000",
        _RUN78AJ,
        "on T-331's witness grid-slack finds no view at 0.5, 1 or 5 degrees (a re-solved "
        "centre moves 10.2, or relaxed rows overlap at this side), and Evan Daniel's solved "
        "view is held at row 4, 1.69e-19 above the side; the axis tool's view stays drawn",
        _README_78AJ,
    ),
    # The pass of 7 December 2026 (think-kfx0) re-housed 308 on T-354, Evan Daniel's rigid
    # issue 1135 packing (0 light, 0 uneven, 0 near-axis). Both strong generators return
    # identical geometry (max move 2.47e-19), tying the house drawing on every goal.
    308: Settled(
        DECIDED,
        "[Daniel issue 1135 2026-12-05]",
        "resources/web/evand-issue1135-2026-12-05/source/search/packer/candidates/s308_1204.cert",
        "e4fa0bc3cf12b7a3212a53608415cac8f541c0d8",
        "17995554047368946461081105844977/1000000000000000000000000000000",
        (
            ("regularize_grid_slack/2", "grid-slack-adopt-2026-12-07-n209-308-grid-0.5"),
            ("regularize_grid_slack/2", "grid-slack-adopt-2026-12-07-n209-308-grid-1"),
            ("regularize_grid_slack/2", "grid-slack-adopt-2026-12-07-n209-308-grid-5"),
            (EVAND_GENERATOR, "evand-regularize-adopt-2026-12-07-n209-308-evand"),
        ),
        "on T-354's rigid witness (already 0 light, 0 uneven, 0 near-axis), Evan Daniel's "
        "driver reports row 10 no-change and grid-slack at 0.5, 1 and 5 degrees produces a "
        "same-side view with max move 2.47e-19 tying the house drawing on every goal; the "
        "house drawing stays drawn",
        "packing/cases/regularized_drawings/think-kfx0-2026-12-07/README.md",
    ),
    210: Settled(
        DECIDED,
        "[GeiserX issue 1037 2026-11-18]",
        "resources/web/geiserx-exact-1037-2026-11-22/source/rational/n210.cert.gz",
        "attachment-sha256:19c069b42d6a6fbe87dd419d358e7b046eadbba20dbaadd7f519faab1152c5e9",
        "14971210662215690697676428404983383369893977942817536021190216261561265748360293/"
        "1000000000000000000000000000000000000000000000000000000000000000000000000000000",
        (
            (EVAND_GENERATOR, "evand-regularize-adopt-2026-12-07-n204-297-evand"),
            ("regularize_grid_slack/3", "grid-slack-adopt-2026-12-07-n204-297-grid-deg0p5"),
            ("regularize_grid_slack/3", "grid-slack-adopt-2026-12-07-n204-297-grid-deg1"),
            ("regularize_grid_slack/3", "grid-slack-adopt-2026-12-07-n204-297-grid-deg5"),
        ),
        "on T-370's witness Evan Daniel's driver returns row 1 (no view: upstream's checker "
        "refused the certificate), and regularize_grid_slack/3 at 0.5, 1 and 5 degrees each "
        "produces the same exact same-side view held at row 7 for owner review (4 per-square "
        "contact counts fell while neither total did); the axis tool's view stays drawn",
        "packing/cases/regularized_drawings/think-36ui-2026-12-07/README.md",
    ),
    # The pass of 7 December 2026 (think-3iqa) re-housed 304 on T-369 (issue #1063).
    304: Settled(
        DECIDED,
        "[de Winter rational enclosures 1063 2026-11-21]",
        "resources/web/de-winter-1060-1063-2026-11-21/supplements/304/candidate.json.gz",
        "rational-enclosures.zip, issue 1063 attachment 35205234",
        "126107754185558141671978769434535825329990367610302734267628501303807118321074"
        "879962792840843351005728652854769481787027712325802010188078973431655232315955"
        "353597015225457655032059655327255459375454896098652077356291557287917870600798"
        "726196676921478798722964452215668373071106927947179949075608027756607103213150"
        "960020056687324747357467942943844050638240798544908586327725382814302583668412"
        "601759669476643329959466428487772111191833058596722383287977880393075478340064"
        "304823660166365815692784268297737903028827663553968139412357052947073364826804"
        "222368018376259530190844667297325252803486156417057931032057691975652581789908"
        "339270134239663588526590927472890641188198754084317060177082255386049805306372"
        "3796904010057420902814289726941452499/7036892338301649034647625921890927997598"
        "497110975954004084230426886494183481670164146196427782335603715760454368449138"
        "252148979052672156318371492960130276675981540535313435138668671849954917144159"
        "830969257946203423300933546427382938922320735014947815302719428848250933138834"
        "396884082819760722518715455304356611318061739739563088473176539880906611835187"
        "368653285154426976425716803446986306037387227636801151095102237377994089546093"
        "272478363537123040805085416387241252994908594109099575206009372935095170406044"
        "902231369007014658875220992406122156455563263082746240764021662032792146508397"
        "604173805976352064917193243188726924007405619748408904984128599969935601191562"
        "3054895359177034740178783100829239253102966387118092564560506542214246840",
        (
            ("regularize_grid_slack/3", "grid-slack-adopt-2026-12-07-n105-307-grid-0p5"),
            ("regularize_grid_slack/3", "grid-slack-adopt-2026-12-07-n105-307-grid-1"),
            ("regularize_grid_slack/3", "grid-slack-adopt-2026-12-07-n105-307-grid-5"),
            (EVAND_GENERATOR, "evand-regularize-adopt-2026-12-07-n105-307-evand"),
        ),
        "on T-369's witness grid-slack finds no view at 0.5, 1 or 5 degrees (anchored rows "
        "penetrate and exact witness-contact elimination exceeds the 60,000-bit fill-in "
        "ceiling at pair (164, 223)), and Evan Daniel's same-side view is refused at row 7; "
        "no strong view is adoptable and the axis tool's view stays drawn",
        "packing/cases/regularized_drawings/think-3iqa-2026-12-07/README.md",
    ),
}

#: The exemptions made before an exemption needed the owner's word, which stand without
#: it until `UNRATIFIED_UNTIL` and fail the gate after it. An agent set the four decimal
#: Kingbird witnesses aside on 15 October 2026 (think-y1x3's audit; think-yk2h), on the
#: axis tool's refusal alone: no strong generator was run on them, and the owner never
#: gave their word (section E of the intake review of 26 October 2026). Each leaves by
#: being regularized or decided, which takes its `SETTLED` entry off, or by the owner's
#: word in its entry; the gate fails a count named here that is not such an exemption, so
#: the set only shrinks. The intake sweep lists each one for the owner, needing action.
#: Both strong generators ran on all four on 31 October 2026 (`_RUNYK2H`): 39 is
#: regularized and 55, 290 and 291 are decided, so the set is empty.
UNRATIFIED: frozenset[int] = frozenset()
#: Fourteen days from the gate's first day, as an exemption's review date would be.
UNRATIFIED_UNTIL = "2026-11-09"
#: How the gate and the sweep say that an exemption waits for the owner's word.
AWAITING_WORD = "without the owner's word until"


#: The counts allowed to stay `pending`, each naming the bead whose runs will decide it.
#: The list must equal the pending set, since `--check-state` fails on a pending count not
#: named here and on a named count that is no longer pending, so a count leaves it as soon
#: as a strong view is drawn or held or `SETTLED` decides its witness. It is also an input
#: to the state, not only a measure of it: a listed count reads pending even where its
#: house reads regular (`count_state`), since fourteen entries are the only record of a
#: strong view that lapsed before the index kept a `lapsed` block (review B1 of #641). So
#: two changes pass the gate and are the reviewer's to judge: dropping an entry whose count
#: then reads regular as published, which drops the runs its bead owes, and adding a count
#: whose house reads regular, which holds it pending; the pull request shows the bead's
#: runs or `--compare`'s table (review C2 of #641; think-k6rj). A count joins only by a
#: reviewed change naming its bead, and only for a witness corrected with its house's
#: source and exact side unchanged (`CORRECTED`): a count whose house moves never joins,
#: since its runs are owed in the pull request that moves it (`RUNS_OWED`), and
#: `deferral_problems` holds each entry to the base branch's record (`--base-ref`), so a
#: moved house fails whatever its entry declares (review C3 of #660).
#: Nothing stops a change adding entries, so the gate prints how many there are,
#: and `devtools.check_bead_tree` fails a change to this file whose list names a bead
#: that is not open (`deferrals`), so a bead named here is closed only once the change
#: taking its last count off has merged (regularization-process.md, "When a Witness
#: Changes"; review B4 of #636). Set on 15 October 2026 to the twenty counts the audit
#: found drawn without a strong generator's decision on their current witness
#: (think-gvke, think-rz8c). The nine of think-la7h (105, 129, 146, 156, 176, 204, 271,
#: 272 and 303) left it on 16 October 2026, six regularized and three decided, and so did
#: the eight of think-kpm3 (153, 154, 207, 211, 237, 241, 302 and 304), seven
#: regularized and one decided, and the three of think-3zi3 (175, 232 and 264), all
#: regularized, which left it empty. The adoption of 16 October 2026 (think-z7wn) allowed
#: eight re-housed counts under think-r3cl; its selection drew grid-slack's views at 232,
#: 264, 271 and 302 and decided 237, 303 and 304 the same day, and the owner's review
#: admitted Evan Daniel's view at 211, which row 7 had sent to review (review B3 of PR
#: 657; `regularized/reviews.yaml`), which left it empty again.
PENDING_ALLOWED: dict[int, str] = {}


def index_entries(index: Path = INDEX) -> dict[int, dict[str, Any]]:
    """Every entry of the layer's index, by count."""
    document = json.loads(index.read_text(encoding="utf-8"))
    return {int(entry["n"]): entry for entry in document["entries"]}


def drawn_views(index: Path = INDEX) -> dict[int, dict[str, Any]]:
    """The layer's entries that draw a view, by count."""
    return {
        n: entry for n, entry in index_entries(index).items() if entry["status"] == REGULARIZED
    }


def _view_witness(entry: Mapping[str, Any]) -> dict[str, Any]:
    text = gzip.decompress((REPO / entry["view"]["path"]).read_bytes()).decode("utf-8")
    return load_yaml(text)["witness"]


def drawn_above_bound(index: Path = INDEX) -> dict[int, float]:
    """Every drawn view whose exact side lies above `U`, by how far: each view's side read
    from its view file, exactly as both routes decide it, and held to `U` as the
    selection reads it."""
    from devtools import regularize_evand as drive  # noqa: PLC0415

    above: dict[int, float] = {}
    for n, entry in drawn_views(index).items():
        side, _placements, _corners = drive.view_geometry(_view_witness(entry))
        upper = drive.verified_bound(drive.case_facts(n))
        if upper is None:
            raise ValueError(f"n={n}: U is unknown")
        order = upper.compare(side)
        if order is None:
            raise ValueError(f"n={n}: U is not read exactly: {upper.unread}")
        if order > 0:
            above[n] = upper.difference(side)
    return above


def _routes(entry: Mapping[str, Any]) -> bool:
    """Whether both maintained exact routes accepted the view, as its entry records."""
    verdict = entry.get("exact_verification") or {}
    return bool(
        verdict.get("repository_verifier")
        and verdict.get("independent_checker")
        and verdict.get("passed")
    )


def _against(view: Any, house: Any) -> str | None:
    """The view's exact side against the house's: rationals, or elements of the count's
    number field (`exact_scalars`)."""
    if house is None:
        return None
    return "smaller" if view < house else "larger" if view > house else "same"


def decide(unit: tuple[Path, int, Mapping[int, Mapping[str, Any]]]) -> dict[str, Any]:
    """One count's view against its house drawing, and the picture the rule draws."""
    from devtools import regularize_select as select  # noqa: PLC0415

    tree, n, entries = unit
    return judged(n, entries[n], select.today((tree, n, entries)), select.today((tree, n, {})))


def judged(
    n: int, entry: Mapping[str, Any], view: Mapping[str, Any], house: Mapping[str, Any]
) -> dict[str, Any]:
    """`decide` on drawings already measured: the layer's view of count `n` (its index
    `entry`) and its house drawing, each as `regularize_select.today` measures it. The
    selection and admission read what the atlas draws from it too
    (`regularize_select.drawn`), so all three hold a view to the same picture."""
    from devtools import regularize_evand as drive  # noqa: PLC0415

    if view["drawing"]["kind"] != "regularized-view" or house["drawing"]["kind"] != "witness":
        raise ValueError(f"n={n}: the view and the house drawing were not both measured")
    from devtools import exact_scalars as scalars  # noqa: PLC0415
    from devtools import regularize_select as select  # noqa: PLC0415

    # Over a number field both sides are elements of the count's field (think-mbdw).
    listed = any(str(text).startswith("[") for text in (view["side"], house["side"]) if text)
    field = select.count_field(n) if listed else None
    side = scalars.parse_text(str(view["side"]), field)
    house_side = (
        None if house["side"] is None else scalars.parse_text(str(house["side"]), field)
    )
    upper = drive.verified_bound(drive.case_facts(n))
    order = None if upper is None else upper.compare(side)
    gains, worse = improvement_rule.compare(view, house)
    against = _against(side, house_side)
    judgement = improvement_rule.judge(
        gains,
        worse,
        smaller=against == "smaller",
        larger=against == "larger",
        # Exactness is the gain of an exactly verified view over a numerically checked
        # witness, so a view an exact route refused gains none (review B2 of #591).
        exact_gain=not house["verified"] and _routes(entry),
    )
    if not _routes(entry):
        default, reason = HOUSE, ROUTE_REFUSED
    elif order is None:
        default, reason = HOUSE, UNKNOWN_U
    elif order > 0 and n not in ABOVE_U:
        default, reason = HOUSE, ABOVE_BOUND
    elif not judgement.improves:
        default, reason = HOUSE, judgement.reason
    else:
        default, reason = REGULARIZED, f"better on {', '.join(judgement.better)}"
    return {
        "n": n,
        "default": default,
        "reason": reason,
        "generator": entry.get("generator"),
        "view": entry["view"]["path"],
        "exact_routes": _routes(entry),
        "side": {
            "view_minus_U": None
            if upper is None or order is None
            else f"{upper.difference(side):.3e}",
            "named_above_U": n in ABOVE_U,
            "against_house": against,
        },
        "house_exact": bool(house["verified"]),
        "better": list(judgement.better),
        "worse": list(judgement.worse),
        "measures": {key: {"view": view[key], "house": house[key]} for key in MEASURES},
    }


def measure_house(unit: tuple[Path, int, Mapping[int, Mapping[str, Any]]]) -> dict[str, Any]:
    """One count's house drawing, measured as `decide` measures it, where the layer draws
    no view: the measures its regularization state is read from."""
    from devtools import regularize_select as select  # noqa: PLC0415

    tree, n, _entries = unit
    house = select.today((tree, n, {}))
    if house["drawing"]["kind"] != "witness":
        raise ValueError(f"n={n}: the house drawing was not measured")
    return {"n": n, "measures": {key: house[key] for key in MEASURES}}


def _text(value: object) -> str | None:
    return None if value is None else str(value)


def witness_identity(tree: Path, entry: Mapping[str, Any]) -> dict[str, str | None]:
    """The witness a count's index entry names, as it identifies itself: its id, its
    source's key, path and revision, and its side, as written. A state is bound to the
    last four, never to a digest of the file's bytes (OR-16): a new house changes the
    source, a new certificate file the path, an upstream fix the revision. The id is the
    count's (`W-known-best-nNNN`) and stays the same across houses."""
    witness = load_yaml((tree / entry["source"]["witness"]).read_text(encoding="utf-8"))[
        "witness"
    ]
    source = witness.get("source") or {}
    return {
        "id": str(witness["id"]),
        "source": _text(source.get("key")),
        "path": _text(source.get("path")),
        "revision": _text(source.get("revision")),
        "side": str(witness["side"]),
    }


def _measure(unit: tuple[Path, int, Mapping[int, Mapping[str, Any]]]) -> dict[str, Any]:
    """One count measured: `decide` where the layer draws a view, else `measure_house`."""
    _tree, n, entries = unit
    return {"n": n, "measured": decide(unit) if n in entries else measure_house(unit)}


def _axis_record(entry: Mapping[str, Any]) -> Mapping[str, Any]:
    """The axis tool's own record of a count: the entry, or its `reference` where another
    generator's view is the entry."""
    return entry.get("reference") or entry


def _axis_outcome(record: Mapping[str, Any]) -> str:
    status = str(record["status"])
    if status == "refused":
        return f"refused: {record['refusal']['kind']}"
    return {"regularized": "view", "unchanged": "no change"}.get(status, status)


#: The fields a witness identifies itself by and a `SETTLED` entry is bound to. A source
#: that pins no revision binds by key and side alone where its path is a shared index:
#: every Kingbird witness names `sources.json`, so the decisions at 55, 290 and 291
#: bind to the source key and the side, and 290 and 291 to the same pair. Binding its
#: `url` and `retrieved` as well changes the record, a data commit (think-k09z; review
#: B5 of #636).
IDENTITY = ("source", "path", "revision", "side")


def _settled_here(held: Settled | None, witness: Mapping[str, Any]) -> Settled | None:
    """A `SETTLED` entry where it was made on this witness: its source's key, path and
    revision, and its side."""
    if held is None or any(getattr(held, key) != witness.get(key) for key in IDENTITY):
        return None
    return held


def run_decisions(
    entry: Mapping[str, Any], settled: Settled | None, held: str | None = None
) -> list[dict[str, Any]]:
    """The tool runs that decided a count's current witness, and what each found: the axis
    tool's record and the strong generator whose view the layer holds, both of the
    witness the atlas holds (`--check-atlas` holds the index to it), and a `SETTLED`
    entry's runs where it was made on that witness. A strong view the rule does not draw
    reads `held: ` and why (`held`), not `view` (review B3 of #636)."""
    axis = _axis_record(entry)
    found: list[dict[str, Any]] = [
        {"generator": ALGORITHM, "run": None, "outcome": _axis_outcome(axis)}
    ]
    if entry.get("generator") != ALGORITHM:
        outcome = "view" if held is None else f"held: {held}"
        found.append(
            {
                "generator": entry["generator"],
                "run": str(entry["run"]["id"]),
                "outcome": outcome,
            }
        )
    if settled is not None:
        found.extend(
            {"generator": generator, "run": run, "outcome": settled.outcome}
            for generator, run in settled.runs
        )
    return found


def count_state(
    n: int,
    entry: Mapping[str, Any],
    decided: Mapping[str, Any],
    witness: Mapping[str, Any],
    *,
    settled: Mapping[int, Settled] | None = None,
    allowed: Mapping[int, str] | None = None,
) -> dict[str, Any]:
    """One count's regularization state, from its index entry, what `decide` or
    `measure_house` measured (`decided`), and its witness as it identifies itself
    (`witness_identity`); the module's docstring gives the states."""
    settled = SETTLED if settled is None else settled
    allowed = PENDING_ALLOWED if allowed is None else allowed
    viewed = decided.get("default") == REGULARIZED
    measures = decided["measures"]
    house = (
        {key: value[HOUSE] for key, value in measures.items()}
        if "default" in decided
        else dict(measures)
    )
    drawn = {key: value[VIEW] for key, value in measures.items()} if viewed else house
    generator = str(entry["generator"]) if viewed else None
    current = _settled_here(settled.get(n), witness)
    lapse = entry.get(LAPSED) if entry.get("generator") == ALGORITHM else None
    if generator in STRONG_GENERATORS:
        state = REGULARIZED_STATE
        why = f"the {generator} view of this witness is drawn (run {entry['run']['id']})"
    elif (
        lapse is None
        and n not in allowed
        and house["uneven_axis"] == 0
        and house["near_axis"] == 0
    ):
        # A lapse comes first: a strong view drew this count on an earlier witness and
        # nothing has decided this one, so a regular house does not settle it (review B2
        # of #636: 13 of the counts a strong view regularizes have a regular house, and
        # at 230 the drawing fell from 626 full shared sides to 562 with the gate green).
        # Only here does the state read the block; elsewhere it only explains a pending
        # count, so a hand merge that drops it falls back to this branch, never further.
        # So does the allowlist (review B1 of #641): fourteen of its first entries record a
        # strong view that lapsed before `--update-atlas` wrote the block (272's and 304's
        # Evan Daniel views were never admitted to the index at all), so their records
        # carry none. A regular new house would read regular, the gate would ask for the
        # entry to come off, and the runs its bead owes would be dropped; on the list, a
        # count waits for them.
        state = REGULAR_AS_PUBLISHED
        why = "the house drawing has no uneven and no near-axis square"
    elif entry.get("generator") in STRONG_GENERATORS:
        # The layer holds a strong generator's view of this witness, and the improvement
        # rule does not draw it: that generator decided the witness, and drew no better.
        state = DECIDED
        why = (
            f"the {entry['generator']} view of this witness (run {entry['run']['id']}) is "
            f"not drawn: {decided['reason']}"
        )
    elif current is not None:
        state = current.state
        why = f"{current.outcome} ({current.evidence})"
        if current.owed:
            why += f"; still owed: {current.owed}"
    else:
        state = PENDING
        what = f"the {generator} view" if viewed else "the house drawing"
        why = f"no strong generator has decided this witness; {what} is drawn"
        if lapse:
            # The last strong view that lapsed here, which may be more than one house
            # back: `--update-atlas` carries it until a strong view is admitted again.
            why += (
                f"; the {lapse['generator']} view of an earlier witness lapsed "
                f"(run {lapse['run']})"
            )
        if n in allowed:
            why += f"; allowed pending: {allowed[n]}"
    return {
        "n": n,
        "state": state,
        "drawn": VIEW if viewed else HOUSE,
        "generator": generator,
        "witness": dict(witness),
        "measures": drawn,
        "decisions": run_decisions(
            entry, current, held=None if viewed else decided.get("reason")
        ),
        "lapsed": lapse,
        "why": why,
    }


def _identify(unit: tuple[Path, Mapping[str, Any]]) -> dict[str, str | None]:
    tree, entry = unit
    return witness_identity(tree, entry)


def document(*, workers: int = 1, tree: Path = REPO, index: Path = INDEX) -> dict[str, Any]:
    """The record the data gives: every drawn view's count decided, and every count's
    regularization state."""
    every = index_entries(index)
    entries = {n: entry for n, entry in every.items() if entry["status"] == REGULARIZED}
    units = [(tree, n, entries) for n in sorted(every, reverse=True)]
    named = [(tree, every[n]) for n in sorted(every)]
    if workers > 1 and len(units) > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            measured = list(pool.map(_measure, units))
            identities = list(pool.map(_identify, named))
    else:
        measured = [_measure(unit) for unit in units]
        identities = [_identify(unit) for unit in named]
    by_n = {int(row["n"]): row["measured"] for row in measured}
    witnesses = dict(zip(sorted(every), identities, strict=True))
    rows = [by_n[n] for n in sorted(entries)]
    states = [count_state(n, every[n], by_n[n], witnesses[n]) for n in sorted(every)]
    drawn = sum(1 for row in rows if row["default"] == REGULARIZED)
    return {
        "softschema": {"contract": CONTRACT, "schema": SCHEMA, "status": "enforced"},
        "contract": CONTRACT,
        "generated_by": f"{GENERATOR} --update",
        "policy_document": improvement_rule.POLICY_DOCUMENT,
        "rule": improvement_rule.SECTION,
        "measured_by": (
            "devtools.regularize_select.today on the view and on the house witness, "
            "judged by devtools.improvement_rule.judge"
        ),
        "measures": list(MEASURES),
        "totals": {
            "views": len(rows),
            REGULARIZED: drawn,
            HOUSE: len(rows) - drawn,
            "states": {
                state: sum(1 for row in states if row["state"] == state) for state in STATES
            },
        },
        "entries": rows,
        "states": states,
    }


def text(record: Mapping[str, Any]) -> str:
    return retained_json.dumps(record, ensure_ascii=False) + "\n"


@cache
def decisions(record: Path = RECORD, index: Path = INDEX) -> dict[int, dict[str, Any]]:
    """Every drawn view's decision, by count, from the retained record, refused where the
    record's counts, views or generators are not the index's: a stale record is refused
    rather than drawn from. Nothing is measured here; the records tier's check measures."""
    stale = f"{RECORD_PATH} is stale; run `{GENERATOR} --update`"
    found = json.loads(record.read_text(encoding="utf-8"))
    if found.get("contract") != CONTRACT:
        raise SystemExit(f"{RECORD_PATH} is not a {CONTRACT} record")
    drawn = drawn_views(index)
    rows = {int(row["n"]): row for row in found["entries"]}
    if sorted(rows) != sorted(drawn):
        raise SystemExit(f"{stale}: it decides other counts than the index draws")
    for n, row in rows.items():
        if row["view"] != drawn[n]["view"]["path"] or row["generator"] != drawn[n].get(
            "generator"
        ):
            raise SystemExit(f"{stale}: n={n} names another view than the index")
    return rows


@cache
def regularized_defaults(
    record: Path = RECORD, index: Path = INDEX
) -> dict[int, dict[str, Any]]:
    """The counts whose default picture is their regularized view (`decisions`)."""
    rows = decisions(record, index)
    return {n: row for n, row in rows.items() if row["default"] == REGULARIZED}


def held_reasons(record: Path = RECORD) -> dict[str, str]:
    """By view path, why each view the layer holds is not its count's default picture, in
    the words a case record's note gives it (review A4 of #591): the record's reason, or
    for a tie, that it ties the house drawing on every goal. Read from the retained record
    without measuring, and by the view's path, so a view the record does not name gets no
    reason here (`regularized_drawings.case_note`). A goal it is worse on is named in the
    policy's words (`improvement_rule.GOAL_NAMES`), never as the code's key: the n = 176
    note read "worse on uneven_axis" (review A9 of #636)."""
    found = json.loads(record.read_text(encoding="utf-8"))
    return {
        str(row["view"]): _held_words(row)
        for row in found.get("entries") or []
        if row["default"] == HOUSE
    }


def owed_beads(record: Path = RECORD) -> dict[int, str]:
    """By count, the bead that owes each `regularization-owed` count's regularization, as
    its `SETTLED` entry's `owed` names it first, for the case record's note
    (`regularized_drawings.case_note`, review A5 of #756). Read from the retained record
    without measuring; a count whose entry names no bead is `--check-state`'s to fail."""
    found = json.loads(record.read_text(encoding="utf-8"))
    beads: dict[int, str] = {}
    for row in found.get("states") or []:
        held = SETTLED.get(int(row["n"]))
        if row["state"] != OWED or held is None or held.owed is None:
            continue
        if bead := BEAD.match(held.owed):
            beads[int(row["n"])] = bead[0]
    return beads


def _worse_words(goal: str) -> str:
    """What being worse on one goal of the improvement rule draws, in a reader's words."""
    name = improvement_rule.GOAL_NAMES[goal]
    if goal in improvement_rule.FEWER_IS_BETTER:
        return f"more {name}"
    if goal == improvement_rule.SIDE:
        return f"a larger {name}"
    return f"a smaller {name}"


def _held_words(row: Mapping[str, Any]) -> str:
    """Why a held view is not drawn, as a case record's note says it."""
    if row["reason"] == "no gain":
        return "it ties the house drawing on every goal of the improvement rule"
    if row["worse"] and row["reason"].startswith("worse on "):
        return "it draws " + ", ".join(_worse_words(str(goal)) for goal in row["worse"])
    return str(row["reason"])


@cache
def _generators(index: Path = INDEX) -> dict[str, Any]:
    return dict(json.loads(index.read_text(encoding="utf-8")).get("generators") or {})


def credit_line(n: int) -> str:
    """The credit line a drawing of count `n`'s regularized default carries: the
    generator's, as the policy's section 7 gives it (`regularized_drawings.
    generator_credit`)."""
    from devtools.regularized_drawings import generator_credit  # noqa: PLC0415

    row = regularized_defaults()[n]
    return generator_credit(str(row["generator"]), _generators())


def problems(expected: Mapping[str, Any], record: Path = RECORD) -> tuple[list[str], list[str]]:
    """What fails the check, and what it lists without failing: the counts that keep
    the house picture and why."""
    found = list(improvement_rule.problems())
    by_n = {int(row["n"]): row for row in expected["entries"]}
    if not record.is_file():
        found.append(f"{RECORD_PATH} is missing")
    else:
        retained = json.loads(record.read_text(encoding="utf-8"))
        for row in retained.get("entries", []):
            n = int(row["n"])
            if row.get("default") == REGULARIZED and by_n.get(n, {}).get("default") != (
                REGULARIZED
            ):
                why = by_n[n]["reason"] if n in by_n else "the index draws no view"
                found.append(
                    f"n={n} is drawn regularized by default, and the rule says not: {why}"
                )
        if record.read_text(encoding="utf-8") != text(expected):
            found.append(f"{RECORD_PATH} is not what the data gives")
    kept = [
        f"n={row['n']} keeps the house picture: {row['reason']}"
        for row in expected["entries"]
        if row["default"] == HOUSE
    ]
    return found, kept


def _summary(record: Mapping[str, Any]) -> str:
    totals = record["totals"]
    return (
        f"{totals[REGULARIZED]} of {totals['views']} drawn views are their counts' default "
        f"pictures, each improving on its house drawing; {totals[HOUSE]} keep the house"
    )


def _states_summary(rows: Sequence[Mapping[str, Any]]) -> str:
    counts = {state: sum(1 for row in rows if row["state"] == state) for state in STATES}
    return f"{len(rows)} counts: " + ", ".join(
        f"{counts[state]} {state.replace('-', ' ')}" for state in STATES
    )


def state_problems(
    record: Path = RECORD,
    index: Path = INDEX,
    *,
    settled: Mapping[int, Settled] | None = None,
    allowed: Mapping[int, str] | None = None,
    evidence: Path = EVIDENCE,
    corrected: Mapping[int, Correction] | None = None,
    base: Base | None = None,
    unratified: frozenset[int] | None = None,
    today: date | None = None,
    poses: Callable[[Sequence[int]], Mapping[int, Mapping[str, Any]]] | None = None,
) -> tuple[list[str], list[str]]:
    """What fails the regularization-state gate, and the pending counts and unratified
    exemptions it lists: the retained record against the index, `SETTLED`,
    `PENDING_ALLOWED` and `UNRATIFIED` on `today`, and each deferral against the witness it
    defers, held to `base` where one is given (`deferral_problems`), as is each count the
    change moves (`moved_problems`, its flip poses from `poses`). Nothing is measured and
    no witness read (`--check` holds the record to the data by deciding it again)."""
    settled = SETTLED if settled is None else settled
    allowed = PENDING_ALLOWED if allowed is None else allowed
    unratified = UNRATIFIED if unratified is None else unratified
    today = datetime.now(UTC).date() if today is None else today
    found = json.loads(record.read_text(encoding="utf-8"))
    if found.get("contract") != CONTRACT:
        return [f"{RECORD_PATH} is not a {CONTRACT} record"], []
    stale = f"run `{GENERATOR} --update`"
    every = index_entries(index)
    recorded = run_records(index, evidence)
    rows = {int(row["n"]): row for row in found.get("states") or []}
    problems: list[str] = []
    if sorted(rows) != sorted(every) or len(rows) != len(found.get("states") or []):
        problems.append(
            f"{RECORD_PATH}'s states are not the index's counts, once each; {stale}"
        )
    for n in sorted(set(rows) & set(every)):
        row, entry = rows[n], every[n]
        witness = row.get("witness") or {}
        # The id is the count's, the same for every house it has had, so this holds the
        # row to its count; a new house is the SETTLED comparison's to catch below, and a
        # record older than its witness the measuring `--check`'s.
        if witness.get("id") != entry["source"]["id"]:
            problems.append(
                f"n={n}: the record's row names witness {witness.get('id')!r}, and the "
                f"index's count names {entry['source']['id']!r}; {stale}"
            )
        if row["state"] not in STATES:
            problems.append(f"n={n}: state {row['state']!r}")
        elif row["state"] in RETIRED:
            problems.append(
                f"n={n} is {row['state']}, which is retired: nothing on main rests "
                "unregularized behind an open bead. Regularize it or decide it on its "
                "witness, or record the owner's exemption"
            )
        if row["drawn"] == VIEW and row["generator"] != entry.get("generator"):
            problems.append(
                f"n={n}: the record draws another view than the index holds; {stale}"
            )
        held = settled.get(n)
        if held is not None:
            problems.extend(_settled_problems(n, held, row, entry, recorded))
            problems.extend(_exemption_problems(n, held, unratified, today))
    problems.extend(
        f"{EVIDENCE_PATH}{SETTLED_RUNS}/{run}/run.json is not the copy of a run a "
        "SETTLED entry names; delete it with the settlement it was retained for"
        for run in orphaned_copies(evidence, settled=settled)
    )
    problems.extend(_list_problems(rows, allowed))
    problems.extend(deferral_problems(rows, allowed, corrected=corrected, base=base))
    waiting = unratified_exemptions(rows, settled, unratified)
    problems.extend(
        f"n={n}: UNRATIFIED names it, but it is not an exemption without the owner's word "
        "on its witness; take it off"
        for n in sorted(unratified - set(waiting))
    )
    pending = {n for n, row in rows.items() if row["state"] == PENDING}
    listed = [
        f"n={n} is pending, allowed: {allowed[n]}" for n in sorted(pending & set(allowed))
    ]
    if base is not None:
        problems.extend(moved_problems(rows, base, settled=settled, poses=poses))
        moved = moved_counts(rows, base)
        listed.append(
            f"{HELD_TO_BASE} {base.ref}: this change moves "
            f"{len(moved)} house{'' if len(moved) == 1 else 's'}"
            + (f" ({', '.join(map(str, moved))})" if moved else "")
        )
    listed.extend(
        f"n={n} is exempt {AWAITING_WORD} {UNRATIFIED_UNTIL}, and the gate fails it "
        f"after: {settled[n].outcome} ({settled[n].evidence})"
        for n in waiting
        if today.isoformat() <= UNRATIFIED_UNTIL
    )
    residual_near = sorted(
        n for n, row in rows.items() if int((row.get("measures") or {}).get("near_axis", 0)) > 0
    )
    if residual_near:
        listed.append(
            f"residual near-axis drawings: {len(residual_near)} counts "
            f"({', '.join(map(str, residual_near))})"
        )
    summary = f"regularization states: {_states_summary(list(rows.values()))}"
    return problems, [*listed, f"PENDING_ALLOWED: {len(allowed)} counts", summary]


def unratified_exemptions(
    rows: Mapping[int, Mapping[str, Any]],
    settled: Mapping[int, Settled],
    unratified: frozenset[int],
) -> list[int]:
    """The counts `UNRATIFIED` names that are what it is for: exempt on their witness by a
    `SETTLED` entry that carries no owner's word."""
    return [
        n
        for n in sorted(unratified)
        if (held := settled.get(n)) is not None
        and held.state == EXEMPT
        and held.owner_word is None
        and (rows.get(n) or {}).get("state") == EXEMPT
    ]


def _iso_day(text: object) -> date | None:
    try:
        return date.fromisoformat(str(text))
    except ValueError:
        return None


#: Typography a formatter may change in a recorded quote: curly quotes and apostrophes.
_TYPOGRAPHY = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})


def _plain(text: str) -> str:
    """Text as a quote is matched: straight quotes, and whitespace collapsed, since Flowmark
    reflows and retypes the Markdown that records the owner's words."""
    return " ".join(text.translate(_TYPOGRAPHY).split())


def owner_word_problems(n: int, word: OwnerWord, repo: Path = REPO) -> list[str]:
    """What is wrong with the owner's word an exemption carries: no words, no day, or a
    record that does not hold them."""
    problems: list[str] = []
    if not word.quote.strip():
        problems.append(f"n={n}: the owner's word quotes nothing")
    if _iso_day(word.said_on) is None:
        problems.append(f"n={n}: the owner's word gives no day (YYYY-MM-DD): {word.said_on!r}")
    path = word.recorded_in.partition("#")[0]
    source = repo / path
    if not path or path.startswith("/") or ".." in Path(path).parts or not source.is_file():
        problems.append(
            f"n={n}: the owner's word is recorded in {word.recorded_in!r}, which names no "
            "file in the repository"
        )
    elif word.quote.strip() and _plain(word.quote) not in _plain(
        source.read_text(encoding="utf-8")
    ):
        problems.append(
            f"n={n}: {path} does not hold the owner's words the exemption quotes: "
            f"{word.quote[:80]!r}"
        )
    return problems


def _exemption_problems(
    n: int, held: Settled, unratified: frozenset[int], today: date
) -> list[str]:
    """What fails one `SETTLED` entry as an exemption: an exemption is the owner's alone,
    on the owner's recorded word, reviewed within `EXEMPTION_REVIEW_DAYS` of it; and only an
    exemption carries the owner's word or a review date."""
    if held.state != EXEMPT:
        if held.owner_word is not None or held.review_by is not None:
            return [f"n={n}: only an exemption carries the owner's word and a review date"]
        return []
    if held.owner_word is None:
        if n in unratified and today.isoformat() <= UNRATIFIED_UNTIL:
            return []
        until = f" (UNRATIFIED held it until {UNRATIFIED_UNTIL})" if n in unratified else ""
        return [
            (
                f"n={n} is exempt without the owner's word{until}: an exemption is the "
                "owner's alone. Record the owner's words, the day and the file that holds them "
                f"(OwnerWord), and a review date within {EXEMPTION_REVIEW_DAYS} days of "
                "them, or regularize the count"
            )
        ]
    problems = owner_word_problems(n, held.owner_word)
    said, review = _iso_day(held.owner_word.said_on), _iso_day(held.review_by)
    if review is None:
        problems.append(
            f"n={n}: an exemption names the day it is reviewed by (YYYY-MM-DD): "
            f"{held.review_by!r}"
        )
    elif said is not None and review > said + timedelta(days=EXEMPTION_REVIEW_DAYS):
        problems.append(
            f"n={n}: the exemption's review date, {review}, is more than "
            f"{EXEMPTION_REVIEW_DAYS} days after the owner's word of {said}"
        )
    elif review < today:
        problems.append(
            f"n={n}: the exemption's review date, {review}, has passed: review it with the "
            "owner and record the owner's word again, or regularize the count"
        )
    return problems


def moved_counts(rows: Mapping[int, Mapping[str, Any]], base: Base) -> list[int]:
    """The counts whose house a change moves: its witness file differs from the base's
    (`base.changed`), which is how a correction shows at a source that pins no revision,
    or its witness identifies itself otherwise than the base record's row (`IDENTITY`)."""
    return sorted(
        n
        for n, row in rows.items()
        if n in base.changed
        or _identity((base.rows.get(n) or {}).get("witness") or {})
        != _identity(row.get("witness") or {})
    )


def moved_problems(
    rows: Mapping[int, Mapping[str, Any]],
    base: Base,
    *,
    settled: Mapping[int, Settled],
    poses: Callable[[Sequence[int]], Mapping[int, Mapping[str, Any]]] | None = None,
) -> list[str]:
    """Where a change moves a house (`moved_counts`) without both its regularizations.

    Its general regularization is its state on the new witness: one of `RESTING`, or an
    exemption on the owner's word, which `_exemption_problems` holds; a pending count is
    `_list_problems`'s and `deferral_problems`'s to judge, since only a correction
    `PENDING_ALLOWED` names may be pending. Its flip regularization is the pose
    `flip_regularization` decides from its picture now, which must be the flip record's
    row, so that the change that moves a house also poses it (`poses`, by default
    `flip_poses`; the record by `recorded_poses`)."""
    moved = moved_counts(rows, base)
    if not moved:
        return []
    problems: list[str] = []
    rule = (
        f"this change moves its house since {base.ref}'s record, and a change that moves a "
        "house regularizes it, generally and by flip, in the same change"
    )
    for n in moved:
        state, held = rows[n]["state"], settled.get(n)
        worded = state == EXEMPT and held is not None and held.owner_word is not None
        if state not in (*RESTING, PENDING) and not worded:
            problems.append(
                f"n={n} reads {state}: {rule}. Run both strong generators on the new "
                "witness and select, or settle it decided no better, before it lands "
                '(result-import.md, "Adopt a House, Then Regularize It")'
            )
    try:
        decided = (flip_poses if poses is None else poses)(moved)
        recorded = recorded_poses()
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [*problems, f"the flip poses of {moved} could not be decided: {error}"]
    problems.extend(
        f"n={n}: {rule}; the flip record's pose is not the one its picture takes now. Run "
        "`python -m devtools.flip_regularization --update`"
        for n in moved
        if recorded.get(n) != decided.get(n)
    )
    return problems


def flip_poses(counts: Sequence[int]) -> dict[int, dict[str, Any]]:
    """Each count's flip regularization row, decided again from its default picture's
    retained rendering (`flip_regularization.decide_counts`): milliseconds a count."""
    from devtools import flip_regularization  # noqa: PLC0415

    return {int(row["n"]): row for row in flip_regularization.decide_counts(counts)}


def recorded_poses() -> dict[int, dict[str, Any]]:
    """The flip record's rows, by count."""
    from devtools import flip_regularization  # noqa: PLC0415

    found = json.loads(flip_regularization.RECORD.read_text(encoding="utf-8"))
    return {int(row["n"]): row for row in found.get("entries") or []}


class RunRecord(NamedTuple):
    """What the records say of one run: its generator; whether the retained evidence
    holds it, rather than the layer's index alone; the counts it covered, where a
    record lists them (`None` where none does, as an index block, which keeps only how
    many); and the retained evidence directories / receipt files holding its per-count
    outcomes."""

    generator: str
    retained: bool
    counts: frozenset[int] | None
    evidence_dirs: tuple[Path, ...] = ()
    receipts: tuple[Path, ...] = ()


def run_records(index: Path = INDEX, evidence: Path = EVIDENCE) -> dict[str, RunRecord]:
    """Every run a record holds, by id: the layer index's run blocks, and in the retained
    evidence each run's block (`run.json`, which a grid-slack run's retained reports are
    summed into, or a block `--retain-runs` copied from the index) and each driver run's
    `receipt.json`, which records no id: the driver names a run
    `evand-regularize-<run directory>` (`regularize_evand.record_rungs`). A receipt lists
    the counts its run covered; beside a block, the counts with a retained report are
    the ones it covered, and a copied block has none."""
    document = json.loads(index.read_text(encoding="utf-8"))
    generators = {
        str(block["id"]): str(block["generator"]) for block in document.get("runs") or []
    }
    retained: dict[str, set[int] | None] = {}
    evidence_dirs: dict[str, list[Path]] = {}
    receipts: dict[str, list[Path]] = {}

    def hold(
        run: str,
        generator: str,
        counts: set[int] | None,
        *,
        evidence_dir: Path | None = None,
        receipt_path: Path | None = None,
    ) -> None:
        generators.setdefault(run, generator)
        known = retained.get(run)
        retained[run] = known if counts is None else counts | (known or set())
        if evidence_dir is not None:
            evidence_dirs.setdefault(run, []).append(evidence_dir)
        if receipt_path is not None:
            receipts.setdefault(run, []).append(receipt_path)

    for path in sorted(evidence.glob("*/*/run.json")):
        block = json.loads(path.read_text(encoding="utf-8"))
        reports = {
            int(report.parent.name.removeprefix("n-"))
            for pattern in ("n-*/report.json", "n-*/report.json.gz")
            for report in path.parent.glob(pattern)
        }
        hold(
            str(block["id"]),
            str(block["generator"]),
            reports or None,
            evidence_dir=path.parent,
        )
    for path in sorted(evidence.glob("*/*/receipt.json")):
        receipt = json.loads(path.read_text(encoding="utf-8"))
        directory = str(receipt.get("run_directory") or path.parent.name)
        counts = {int(count["n"]) for count in receipt.get("counts") or []}
        hold(
            f"{EVAND_GENERATOR}-{directory}",
            EVAND_GENERATOR,
            counts or None,
            receipt_path=path,
        )
    return {
        run: RunRecord(
            generator,
            run in retained,
            None if (counts := retained.get(run)) is None else frozenset(counts),
            tuple(evidence_dirs.get(run) or ()),
            tuple(receipts.get(run) or ()),
        )
        for run, generator in generators.items()
    }


def _run_timed_out(n: int, record: RunRecord) -> bool:
    """Whether the retained evidence for `record` shows a timeout or incomplete run on `n`."""
    for directory in record.evidence_dirs:
        for name in (f"n-{n:03d}/report.json", f"n-{n:03d}/report.json.gz"):
            report_path = directory / name
            if not report_path.is_file():
                continue
            raw = (
                gzip.decompress(report_path.read_bytes()).decode("utf-8")
                if report_path.suffix == ".gz"
                else report_path.read_text(encoding="utf-8")
            )
            report = json.loads(raw)
            refusal = str(report.get("refusal") or "").lower()
            if "timeout" in refusal or "incomplete" in refusal:
                return True
    for receipt_path in record.receipts:
        if not receipt_path.is_file():
            continue
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        for entry in receipt.get("counts") or []:
            if int(entry["n"]) == n and str(entry.get("status") or "").lower() == "timeout":
                return True
    return False


def recorded_runs(index: Path = INDEX, evidence: Path = EVIDENCE) -> dict[str, str]:
    """Every run a record holds, as {run id: generator} (`run_records`)."""
    return {run: record.generator for run, record in run_records(index, evidence).items()}


def orphaned_copies(
    evidence: Path = EVIDENCE, *, settled: Mapping[int, Settled] | None = None
) -> list[str]:
    """The runs whose index block `--retain-runs` copied into `SETTLED_RUNS` that no
    `SETTLED` entry names any longer, by the copy's directory and the block's own id, so
    a copy whose directory and id disagree is listed too (review G2 of #644)."""
    settled = SETTLED if settled is None else settled
    named = {run for held in settled.values() for _generator, run in held.runs}
    orphans: list[str] = []
    for path in sorted((evidence / SETTLED_RUNS).glob("*/run.json")):
        block = json.loads(path.read_text(encoding="utf-8"))
        if path.parent.name not in named or str(block.get("id")) != path.parent.name:
            orphans.append(path.parent.name)
    return orphans


def retain_runs(
    index: Path = INDEX,
    evidence: Path = EVIDENCE,
    *,
    settled: Mapping[int, Settled] | None = None,
) -> tuple[list[str], list[str]]:
    """Copy into the evidence (`SETTLED_RUNS`) the layer index's block of each run a
    `SETTLED` entry names that the evidence does not hold yet, as the index has it, so
    the settlement keeps its record after the index drops the block. Returns the runs
    written and the runs no record holds, which nothing here can retain."""
    settled = SETTLED if settled is None else settled
    records = run_records(index, evidence)
    blocks = {
        str(block["id"]): block
        for block in json.loads(index.read_text(encoding="utf-8")).get("runs") or []
    }
    named = sorted({run for held in settled.values() for _generator, run in held.runs})
    written: list[str] = []
    missing: list[str] = []
    for run in named:
        if run in records and records[run].retained:
            continue
        if run not in blocks:
            missing.append(run)
            continue
        target = evidence / SETTLED_RUNS / run / "run.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        with atomic_output_file(target) as temporary:
            temporary.write_text(
                retained_json.dumps(blocks[run], ensure_ascii=False), encoding="utf-8"
            )
        written.append(run)
    return written, missing


def _settled_problems(
    n: int,
    held: Settled,
    row: Mapping[str, Any],
    entry: Mapping[str, Any],
    recorded: Mapping[str, RunRecord],
) -> list[str]:
    """What is wrong with one `SETTLED` entry against the record's row, the index and
    the runs a record holds (`run_records`)."""
    witness = row.get("witness") or {}
    problems: list[str] = []
    checked_runs = 0
    timed_out_runs = 0
    for generator, run in held.runs:
        found = recorded.get(run)
        if found is None:
            problems.append(
                f"n={n}: SETTLED names run {run}, which no record holds: neither the "
                f"layer's index nor a run block or receipt under {EVIDENCE_PATH}; retain "
                "its evidence or take it off"
            )
            continue
        if found.generator != generator:
            problems.append(
                f"n={n}: SETTLED names run {run} as {generator}'s, and its record as "
                f"{found.generator}'s"
            )
        if not found.retained:
            problems.append(
                f"n={n}: SETTLED names run {run}, which only the layer's index holds, and "
                "the index drops a run's block once no entry draws from it; run "
                f"`{GENERATOR} --retain-runs` to keep the block under {EVIDENCE_PATH}"
            )
        elif found.counts is not None and n not in found.counts:
            problems.append(
                f"n={n}: SETTLED names run {run}, whose record shows it ran "
                f"{', '.join(str(count) for count in sorted(found.counts))}, not {n}"
            )
        elif held.state == DECIDED:
            checked_runs += 1
            if _run_timed_out(n, found):
                timed_out_runs += 1
                if generator.startswith("regularize_grid_slack/"):
                    problems.append(
                        f"n={n}: SETTLED cites {run}, which timed out or was incomplete on "
                        f"n={n}; a timed-out grid-slack run does not settle a count "
                        "decided-no-better"
                    )
    if held.state == DECIDED and checked_runs > 0 and timed_out_runs == checked_runs:
        problems.append(
            f"n={n}: SETTLED is decided-no-better, but every cited run timed out or was "
            f"incomplete on n={n}; re-run the strong generators to completion"
        )
    if _settled_here(held, witness) is None:
        moved = ", ".join(
            f"{key} {str(getattr(held, key))[:24]!r} to {str(witness.get(key))[:24]!r}"
            for key in IDENTITY
            if getattr(held, key) != witness.get(key)
        )
        problems.append(
            f"n={n}: SETTLED was decided on another witness ({moved}); run the generators "
            'on it (regularization-process.md, "When a Witness Changes"), then settle it '
            "again or take it off SETTLED"
        )
    elif row["state"] in (REGULARIZED_STATE, REGULAR_AS_PUBLISHED):
        problems.append(f"n={n}: SETTLED names it, but it is {row['state']}; take it off")
    elif entry.get("generator") in STRONG_GENERATORS:
        problems.append(
            f"n={n}: SETTLED names it, but the layer holds the {entry['generator']} view of "
            "this witness, which decides it unaided; take it off"
        )
    if held.state in RETIRED:
        problems.append(
            f"n={n}: SETTLED gives state {held.state!r}, which is retired: settle the count "
            "decided no better on its runs, or exempt it on the owner's word"
        )
    elif held.state not in (DECIDED, EXEMPT):
        problems.append(f"n={n}: SETTLED gives state {held.state!r}")
    if held.state == EXEMPT and not BEAD.search(held.evidence):
        problems.append(f"n={n}: an exemption names the bead that owns it")
    if held.owed is not None:
        problems.append(
            f"n={n}: SETTLED still owes {held.owed!r}: a decision that owes runs or an "
            "outcome is not settled, and owed work does not rest on main. Run or record "
            "it, then drop `owed`"
        )
    return problems


def _list_problems(
    rows: Mapping[int, Mapping[str, Any]], allowed: Mapping[int, str]
) -> list[str]:
    """Where the pending set and `PENDING_ALLOWED` differ, and an entry naming no bead."""
    pending = {n for n, row in rows.items() if row["state"] == PENDING}
    problems = [
        f"n={n} is pending: {rows[n]['why']}. Run the strong generators on its witness "
        '(regularization-process.md, "When a Witness Changes"), or allow it in '
        "PENDING_ALLOWED with the bead that owns the run"
        for n in sorted(pending - set(allowed))
    ]
    problems.extend(
        f"n={n}: PENDING_ALLOWED names it, but it is "
        f"{rows[n]['state'] if n in rows else 'not a count'}; take it off the list"
        for n in sorted(set(allowed) - pending)
    )
    problems.extend(
        f"n={n}: PENDING_ALLOWED names no bead: {allowed[n]!r}"
        for n in sorted(allowed)
        if not BEAD.match(allowed[n])
    )
    return problems


class Correction(NamedTuple):
    """A deferral made since the house rule (`select_houses.RULE_SET_ON`): the witness the
    correction replaced, as the base branch's record names it, by its source's key, path
    and revision and its exact side. The corrected witness, the record's, keeps that
    source and that exact side and is another witness only (review C3 of #660)."""

    source: str
    path: str | None
    revision: str | None
    side: str


class Base(NamedTuple):
    """The record a change is held to (`base_record`): the base branch's rows by count, and
    the counts whose witness file the change alters, which is how a correction shows at a
    source that pins no revision, as Kingbird's catalogue and the grid do not."""

    ref: str
    rows: Mapping[int, Mapping[str, Any]]
    changed: frozenset[int]


#: The deferrals made since the rule: a witness corrected or re-solved with its house's
#: source and exact side unchanged, whose runs wait for the bead its `PENDING_ALLOWED`
#: entry names (packing/campaign/result-import.md, "Adopt a House, Then Regularize It").
#: The twenty deferrals the list held when the owner set the rule were each run or decided
#: by 16 October 2026 (#644, #653, #654 and #657), so every entry since is one of these.
CORRECTED: dict[int, Correction] = {}

#: Where the house witnesses are, one file a count, as the index names them.
WITNESSES_PATH = "packing/witnesses/known-best"
_WITNESS_FILE = re.compile(r"(?:.*/)?n-(\d+)\.yaml")


def _git(*arguments: str) -> str:
    import subprocess  # noqa: PLC0415

    done = subprocess.run(
        ["git", "-C", str(REPO), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        detail = done.stderr.strip() or f"exit {done.returncode}"
        raise SystemExit(f"git {' '.join(arguments)}: {detail}")
    return done.stdout


#: What a clone without its merge base is told: AGENTS.md's fresh-clone steps fetch the
#: history a shallow session clone lacks.
UNSHALLOW = (
    "the clone is shallow, so the merge base of {ref} and HEAD is not in it; run "
    '`git fetch --unshallow` (AGENTS.md, "A fresh clone") and check again'
)


def base_record(ref: str) -> Base:
    """The record of the commit this change is built on, from `ref`: its merge base with
    `HEAD`, so a branch that has not merged `ref`'s latest commits is held to the record
    it started from, and the counts whose witness file differs here from that commit's.

    It reads the base branch's copy of the record as the release-impact and changelog
    gates read theirs (OR-18): the base is no recorded revision, and without it the gate
    fails closed, naming the remedy where the clone is shallow (review D5 of #660)."""
    try:
        _git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    except SystemExit as error:
        raise SystemExit(f"--base-ref {ref} names no commit in this clone; fetch it") from error
    try:
        commit = _git("merge-base", ref, "HEAD").strip()
    except SystemExit as error:
        if _git("rev-parse", "--is-shallow-repository").strip() == "true":
            raise SystemExit(UNSHALLOW.format(ref=ref)) from error
        raise
    document = json.loads(_git("show", f"{commit}:{RECORD_PATH}"))
    rows = {int(row["n"]): row for row in document.get("states") or []}
    names = _git("diff", "--name-only", commit, "--", WITNESSES_PATH).split()
    changed = frozenset(
        int(match.group(1)) for name in names if (match := _WITNESS_FILE.fullmatch(name))
    )
    return Base(ref, rows, changed)


def _short(side: object) -> str:
    """A side as a message names it: its first sixteen decimals."""
    try:
        value = Fraction(str(side))
    except ValueError, ZeroDivisionError:
        return repr(side)
    return f"{float(value):.16g}"


def _same_side(first: object, second: object) -> bool:
    """Whether two sides as the record writes them are one number exactly."""
    try:
        return Fraction(str(first)) == Fraction(str(second))
    except ValueError, ZeroDivisionError:
        return str(first) == str(second)


def _identity(witness: Mapping[str, Any]) -> tuple[str | None, ...]:
    """A witness as it identifies itself (`IDENTITY`), each field as the record writes it."""
    return tuple(None if witness.get(key) is None else str(witness[key]) for key in IDENTITY)


def _deferred_in(row: Mapping[str, Any] | None) -> bool:
    """Whether a record's row is a pending count `PENDING_ALLOWED` allowed, which the record
    copies into its reason (`count_state`)."""
    return (
        row is not None
        and row.get("state") == PENDING
        and "; allowed pending: " in str(row.get("why"))
    )


def _correction_problems(
    n: int, fix: Correction, witness: Mapping[str, Any], base: Base | None
) -> list[str]:
    """What fails a `CORRECTED` entry, held to the base record where there is one."""
    source, side = str(witness.get("source")), str(witness.get("side"))
    if fix.source != source or not _same_side(fix.side, side):
        return [
            (
                f"n={n}: CORRECTED says the correction replaced the witness from {fix.source} "
                f"at {_short(fix.side)}, and the record's is from {source} at {_short(side)}: "
                "a correction keeps its house's source and exact side, and where the house "
                "moved, by any import, its runs are owed in the pull request that moved it"
            )
        ]
    if base is None:
        # Declared only: `--check-state --base-ref` holds it to the base record.
        own = (fix.source, fix.path, fix.revision, fix.side) == _identity(witness)
        if own and fix.revision is not None:
            return [
                (
                    f"n={n}: CORRECTED names the record's own witness as the one it replaced: "
                    "there is no corrected witness to defer"
                )
            ]
        return []
    return _base_problems(n, fix, witness, base)


def _base_problems(
    n: int, fix: Correction, witness: Mapping[str, Any], base: Base
) -> list[str]:
    """What fails a `CORRECTED` entry against the base record (reviews C3 and D1 of #660).

    Where the base already defers the count, the correction was held to its own base when
    it was made, and it stands while the record's witness keeps the base's source and
    exact side, whatever a later change does to its file or path. Otherwise this change
    makes the correction: the entry names the base's witness, and the record's is another
    witness, by its path or revision, or, at a source that pins no revision, by its file.
    """
    row = base.rows.get(n)
    before = (row or {}).get("witness") or {}
    if _deferred_in(row):
        if str(before.get("source")) == str(witness.get("source")) and _same_side(
            before.get("side"), witness.get("side")
        ):
            return []
        return [
            (
                f"n={n}: {base.ref}'s record defers it at the witness from "
                f"{before.get('source')} at {_short(before.get('side'))}, and the house "
                "has moved since: its runs are owed in the pull request that moved it"
            )
        ]
    if _identity(before) != (fix.source, fix.path, fix.revision, fix.side):
        return [
            (
                f"n={n}: CORRECTED says the correction replaced the witness from {fix.source} "
                f"at {_short(fix.side)} ({fix.path}, revision {fix.revision}), but "
                f"{base.ref}'s record names {before.get('source')} at "
                f"{_short(before.get('side'))} ({before.get('path')}, revision "
                f"{before.get('revision')}): it names the witness the base holds"
            )
        ]
    revisionless = witness.get("revision") is None
    if _identity(before) == _identity(witness) and not (revisionless and n in base.changed):
        return [
            (
                f"n={n}: CORRECTED names {base.ref}'s witness as the one it replaced, and the "
                "record's is that witness: there is no corrected witness to defer (a "
                "changed file shows a correction only where the source pins no revision)"
            )
        ]
    return []


def deferral_problems(
    rows: Mapping[int, Mapping[str, Any]],
    allowed: Mapping[int, str],
    *,
    corrected: Mapping[int, Correction] | None = None,
    base: Base | None = None,
) -> list[str]:
    """Where `PENDING_ALLOWED` defers the runs of a witness it may not.

    Since the house rule a count's runs wait only for a witness corrected or re-solved
    with its house's source and exact side unchanged, and never because its house moved,
    whichever import moved it (reviews A5, B1, B2, C3 and D1 of #660). Each entry is a
    `CORRECTED` one, which names the witness it replaced. Against the base record
    (`base_record`), that witness is the base's at the same count, the record's has its
    source and exact side, and it is another witness only: another path or revision, or,
    at a source that pins no revision, another file. A house moved by an adoption, a
    catalogue intake or a re-solve fails, whatever the entry says. An entry the base
    already defers was held to its own base when it was made, and stands while the
    record's witness keeps the base's source and exact side. Without a base the entry is
    checked as declared.
    """
    from devtools.select_houses import RULE_SET_ON  # noqa: PLC0415

    corrected = CORRECTED if corrected is None else corrected
    problems: list[str] = []
    for n in sorted(allowed):
        witness = (rows.get(n) or {}).get("witness") or {}
        fix = corrected.get(n)
        if fix is None:
            problems.append(
                f"n={n}: PENDING_ALLOWED defers its runs, but CORRECTED names no corrected "
                f"witness there: since the owner set the house rule ({RULE_SET_ON}), a "
                "count whose house moves is regularized in the pull request that moves it"
            )
            continue
        problems.extend(_correction_problems(n, fix, witness, base))
    problems.extend(
        f"n={n}: CORRECTED names it, but PENDING_ALLOWED does not; take it off"
        for n in sorted(set(corrected) - set(allowed))
    )
    return problems


def deferrals(
    settled: Mapping[int, Settled] | None = None, allowed: Mapping[int, str] | None = None
) -> list[tuple[str, str]]:
    """Every bead this module defers regularization work to, as (where, the bead alias),
    for `devtools.check_bead_tree`'s dead-deferral check: each count `PENDING_ALLOWED`
    names, each exemption's owning bead and each decision's `owed` bead. Whether one is
    named at all is `--check-state`'s to hold; this asks only whether it is still open."""
    settled = SETTLED if settled is None else settled
    allowed = PENDING_ALLOWED if allowed is None else allowed
    where = "default_drawings.py"
    named = [
        (f"{where} PENDING_ALLOWED n={n}", found[0])
        for n, why in sorted(allowed.items())
        if (found := BEAD.match(why))
    ]
    for n, held in sorted(settled.items()):
        if held.state == EXEMPT and (found := BEAD.search(held.evidence)):
            named.append((f"{where} SETTLED n={n} exempt", found[0]))
        if held.owed is not None and (found := BEAD.match(held.owed)):
            named.append((f"{where} SETTLED n={n} owed", found[0]))
    return named


#: The words `--check-state --base-ref` prints, which the records tier's step requires,
#: so a step that stops passing the base fails (review D4 of #660).
HELD_TO_BASE = "moved houses and CORRECTED are held to the record at the merge base of"


def check_state(base_ref: str | None = None) -> int:
    # The base is read whatever is deferred, since every house the change moves is held
    # to it (`moved_problems`). That reverses review D5 of #660, which read it only where
    # a count was deferred: a shallow clone now fails, naming `git fetch --unshallow`.
    base = base_record(base_ref) if base_ref is not None else None
    found, listed = state_problems(base=base)
    if base is None:
        listed.append(
            "moved houses and CORRECTED are checked as declared: no --base-ref to hold them to"
        )
    for line in listed:
        print(line)
    if found:
        for problem in found:
            print(f"regularization state: {problem}")
        return 1
    waiting = sum(1 for line in listed if AWAITING_WORD in line)
    unratified = (
        f" ({waiting} exemptions {AWAITING_WORD} {UNRATIFIED_UNTIL}, UNRATIFIED)"
        if waiting
        else ""
    )
    print(
        "regularization state check passed: every count is regularized, regular as "
        f"published or decided no better, or exempt on the owner's word{unratified}, or "
        "pending and named in PENDING_ALLOWED as a corrected witness; nothing is "
        "regularization-owed; and every house this change moves is regularized and "
        "flip-posed in it"
    )
    return 0


def retain() -> int:
    written, missing = retain_runs()
    for run in written:
        print(f"retained run {run}'s block in {EVIDENCE_PATH}{SETTLED_RUNS}/{run}/run.json")
    for run in missing:
        print(f"SETTLED names run {run}, which no record holds; nothing to retain")
    print(f"settled runs retained: {len(written)} written, {len(missing)} held by no record")
    return 1 if missing else 0


def update(*, workers: int = 1) -> int:
    expected = document(workers=workers)
    content = text(expected)
    if not RECORD.is_file() or RECORD.read_text(encoding="utf-8") != content:
        with atomic_output_file(RECORD) as temporary:
            temporary.write_text(content, encoding="utf-8")
    decisions.cache_clear()
    regularized_defaults.cache_clear()
    print(f"default drawings updated: {_summary(expected)}")
    print(f"regularization states: {_states_summary(expected['states'])}")
    return 0


def check(*, workers: int = 1) -> int:
    expected = document(workers=workers)
    found, kept = problems(expected)
    for line in kept:
        print(line)
    if found:
        for problem in found:
            print(f"default drawings drift: {problem}")
        print(f"run `{GENERATOR} --update`, or say why the rule has changed")
        return 1
    print(f"rule ({improvement_rule.SECTION}): {improvement_rule.statement()}")
    print(f"regularization states: {_states_summary(expected['states'])}")
    print(f"default drawings check passed: {_summary(expected)}")
    return 0


def sampled_counts(counts: Sequence[int], stride: int) -> tuple[int, ...]:
    """Every ``stride``-th count from ``counts``, always including both endpoints."""
    if type(stride) is not int or stride < 1:
        raise ValueError("a sample stride must be a positive integer")
    selected = sampled_sequence(counts, stride)
    if counts and selected[-1] != counts[-1]:
        return (*selected, counts[-1])
    return selected


def _retained_metadata_problems(
    retained: Mapping[str, Any],
    retained_text: str,
    every: Mapping[int, Mapping[str, Any]],
    entries: Mapping[int, Mapping[str, Any]],
) -> list[str]:
    """Structural, metadata, totals and whole-index checks requiring no geometry measurement."""
    found: list[str] = []
    expected_header: dict[str, Any] = {
        "softschema": {"contract": CONTRACT, "schema": SCHEMA, "status": "enforced"},
        "contract": CONTRACT,
        "generated_by": f"{GENERATOR} --update",
        "policy_document": improvement_rule.POLICY_DOCUMENT,
        "rule": improvement_rule.SECTION,
        "measures": list(MEASURES),
    }
    for key, expected_value in expected_header.items():
        if retained.get(key) != expected_value:
            found.append(f"{RECORD_PATH} field {key!r} does not match the current contract")
    if retained_text != text(retained):
        found.append(f"{RECORD_PATH} is not canonically formatted")

    raw_entries = retained.get("entries") or []
    raw_states = retained.get("states") or []
    entry_ns = [int(row["n"]) for row in raw_entries]
    state_ns = [int(row["n"]) for row in raw_states]
    expected_entry_ns = sorted(entries)
    expected_state_ns = sorted(every)

    if entry_ns != expected_entry_ns:
        found.append(
            f"{RECORD_PATH} entries do not match the index's "
            f"{len(expected_entry_ns)} drawn views"
        )
    if state_ns != expected_state_ns:
        found.append(
            f"{RECORD_PATH} states do not match the index's {len(expected_state_ns)} counts"
        )

    retained_entries = {int(row["n"]): row for row in raw_entries}
    retained_states = {int(row["n"]): row for row in raw_states}

    for n in sorted(set(retained_entries) & set(entries)):
        row = retained_entries[n]
        entry = entries[n]
        if row.get("view") != entry["view"]["path"]:
            found.append(f"n={n}: retained view path disagrees with index")
        if row.get("generator") != entry.get("generator"):
            found.append(f"n={n}: retained view generator disagrees with index")
        if row.get("exact_routes") != _routes(entry):
            found.append(f"n={n}: retained exact_routes disagrees with index")
        if row.get("default") == REGULARIZED and (
            not row.get("exact_routes") or not row.get("better") or row.get("worse")
        ):
            found.append(f"n={n}: regularized default breaks stored rule invariants")

    for n in sorted(set(retained_states) & set(every)):
        state_row = retained_states[n]
        index_entry = every[n]
        witness = state_row.get("witness") or {}
        if witness.get("id") != index_entry["source"]["id"]:
            found.append(
                f"n={n}: retained witness id {witness.get('id')!r} disagrees with "
                f"index {index_entry['source']['id']!r}"
            )
        entry_row = retained_entries.get(n)
        viewed = entry_row is not None and entry_row.get("default") == REGULARIZED
        expected_drawn = VIEW if viewed else HOUSE
        expected_generator = index_entry.get("generator") if viewed else None
        if state_row.get("drawn") != expected_drawn:
            found.append(
                f"n={n}: retained state drawn={state_row.get('drawn')!r} disagrees with "
                f"entries ({expected_drawn!r})"
            )
        if state_row.get("generator") != expected_generator:
            found.append(
                f"n={n}: retained state generator={state_row.get('generator')!r} "
                f"disagrees with entries ({expected_generator!r})"
            )

    drawn_count = sum(1 for row in raw_entries if row.get("default") == REGULARIZED)
    expected_totals = {
        "views": len(raw_entries),
        REGULARIZED: drawn_count,
        HOUSE: len(raw_entries) - drawn_count,
        "states": {
            state: sum(1 for row in raw_states if row.get("state") == state) for state in STATES
        },
    }
    if retained.get("totals") != expected_totals:
        found.append(f"{RECORD_PATH} totals do not match its retained entries and states")
    return found


def sample_problems(
    stride: int = DEFAULT_DRAWINGS_SAMPLE_STRIDE,
    *,
    workers: int = 1,
    tree: Path = REPO,
    index: Path = INDEX,
    record: Path = RECORD,
) -> tuple[list[str], list[str], dict[str, Any] | None, tuple[int, ...], int]:
    """Check the retained record's full metadata/index consistency and re-measure a sample.

    Every ``stride``-th count plus both corpus endpoints is re-measured against its view
    (when drawn) and house witness, catching global rule, renderer, or witness drift on
    the pull-request surface while keeping wall time bounded as the corpus widens.
    """
    if type(stride) is not int or stride < 1:
        raise ValueError("a sample stride must be a positive integer")
    every = index_entries(index)
    all_counts = sorted(every)
    selected = sampled_counts(all_counts, stride)
    found = list(improvement_rule.problems())
    if not record.is_file():
        found.append(f"{RECORD_PATH} is missing")
        return found, [], None, selected, len(every)

    retained_text = record.read_text(encoding="utf-8")
    retained: dict[str, Any] = json.loads(retained_text)
    entries = {n: entry for n, entry in every.items() if entry["status"] == REGULARIZED}
    found.extend(_retained_metadata_problems(retained, retained_text, every, entries))

    retained_entries = {int(row["n"]): row for row in retained.get("entries") or []}
    retained_states = {int(row["n"]): row for row in retained.get("states") or []}

    units = [(tree, n, entries) for n in reversed(selected)]
    named = [(tree, every[n]) for n in selected]
    if workers > 1 and len(units) > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            measured = list(pool.map(_measure, units))
            identities = list(pool.map(_identify, named))
    else:
        measured = [_measure(unit) for unit in units]
        identities = [_identify(unit) for unit in named]

    by_n = {int(row["n"]): row["measured"] for row in measured}
    witnesses = dict(zip(selected, identities, strict=True))
    for n in selected:
        if n in entries:
            expected_entry = by_n[n]
            retained_entry = retained_entries.get(n)
            if (
                retained_entry is not None
                and retained_entry.get("default") == REGULARIZED
                and expected_entry["default"] != REGULARIZED
            ):
                found.append(
                    f"n={n} is drawn regularized by default, and the rule says not: "
                    f"{expected_entry['reason']}"
                )
            elif retained_entry != expected_entry:
                found.append(f"n={n}: default entry is not what a re-measurement produces")
        expected_state = count_state(n, every[n], by_n[n], witnesses[n])
        if retained_states.get(n) != expected_state:
            found.append(f"n={n}: regularization state is not what a re-measurement produces")

    kept = [
        f"n={row['n']} keeps the house picture: {row['reason']}"
        for row in retained.get("entries") or []
        if row.get("default") == HOUSE
    ]
    return found, kept, retained, selected, len(every)


def check_sample(
    stride: int = DEFAULT_DRAWINGS_SAMPLE_STRIDE,
    *,
    workers: int = 1,
    tree: Path = REPO,
    index: Path = INDEX,
    record: Path = RECORD,
) -> int:
    """Verify whole-record/index consistency and re-measure every ``stride``-th count."""
    found, kept, retained, selected, total = sample_problems(
        stride, workers=workers, tree=tree, index=index, record=record
    )
    for line in kept:
        print(line)
    if found or retained is None:
        for problem in found:
            print(f"default drawings drift: {problem}")
        print(f"run `{GENERATOR} --update`, or say why the rule has changed")
        return 1
    endpoints = (
        f"every {stride}th from n={selected[0]}, endpoints n={selected[0]}..{selected[-1]}"
        if selected
        else f"stride {stride}, 0 counts"
    )
    print(f"rule ({improvement_rule.SECTION}): {improvement_rule.statement()}")
    print(f"regularization states: {_states_summary(retained['states'])}")
    print(
        f"default drawings sample check passed: {len(selected)} of {total} counts measured "
        f"({endpoints}); retained record: {_summary(retained)}"
    )
    return 0


#: What a row of `states` says a reader sees, which `drawing_changes` compares.
SEEN = ("state", "drawn", "generator", "witness")


def _picture(row: Mapping[str, Any]) -> str:
    """A state row's drawn picture, as a line of `drawing_changes` gives it."""
    what = f"the {row['generator']} view" if row["drawn"] == VIEW else "the house drawing"
    measures = row["measures"]
    return (
        f"{row['state']}, {what} ({measures['uneven_axis']} uneven, "
        f"{measures['near_axis']} near-axis, {measures['house_total']} full shared sides)"
    )


def _side(row: Mapping[str, Any]) -> Fraction | None:
    """A state row's exact side, where its witness writes the side as a number; n = 51's
    algebraic side is not compared."""
    try:
        return Fraction(str(row["witness"]["side"]))
    except ValueError, ZeroDivisionError:
        return None


def strong_view_losses(
    earlier: Mapping[str, Any], later: Mapping[str, Any], *, house_exact: bool = False
) -> list[str]:
    """Where a strong generator's view was drawn, the goals of the improvement rule on
    which the picture drawn now is worse than it, in the policy's words, whatever drew
    the picture; else none. A strong view the axis tool's view replaces is the usual
    case after an adoption, since `--update-atlas` draws that view wherever it improves
    on the new house, which says nothing of the view the count lost: at #657, all seven
    lost strong views gave way to the axis tool's, and at n = 302 a drawing with no
    uneven and no near-axis square gave way to one with 26 and 11 (review D1 of #641).
    The measures and the side are judged as `improvement_rule` judges them. The lost view
    is exactly verified, as every view the layer draws is, so a house drawing is worse on
    exactness unless the record shows it exactly verified (`house_exact`); a side the
    record does not write as a number is not compared."""
    if earlier["drawn"] != VIEW or earlier.get("generator") not in STRONG_GENERATORS:
        return []
    _gains, worse = improvement_rule.compare(later["measures"], earlier["measures"])
    old, new = _side(earlier), _side(later)
    if old is not None and new is not None and new > old:
        worse.append(improvement_rule.SIDE)
    if later["drawn"] == HOUSE and not house_exact:
        worse.append(improvement_rule.EXACTNESS)
    return [improvement_rule.GOAL_NAMES[goal] for goal in worse]


#: Where `drawing_changes` marks a count, in the words of the runbook, the guide and
#: `adopt_houses`'s printout (review D1 of #641).
STRONG_VIEW_LOST = (
    "a strong view gives way to a drawing worse than it on a goal of the improvement "
    "rule, whatever drew it"
)
#: How `drawing_changes` names the goals a lost strong view's replacement is worse on.
LOST = "the strong view gives way to a drawing worse on"
#: How a marked line ends, which `compare` counts: a count still pending whose strong view
#: gave way to a worse drawing owes its runs in this pull request, as every count an
#: adoption re-houses does, since none is deferred. The owner, 16 October 2026: "We should
#: always be adopting the smallest packing and then regularizing it" (review E1 of #641).
RUNS_OWED = "its runs are owed in this pull request"


def drawing_changes(earlier: Mapping[str, Any], later: Mapping[str, Any]) -> list[str]:
    """Each count whose state, drawn picture or witness differs between two of these
    records, the earlier first, as one line: what each draws, in which state, with its
    uneven and near-axis squares and full shared sides, and where a strong view gives way
    to a drawing worse than it on a goal of the improvement rule, whatever drew it, those
    goals (`strong_view_losses`), and where the count still reads pending, that its runs
    are owed in this pull request (`RUNS_OWED`). A count its runs have since regularized
    or decided reads its state and is not marked (review E2 of #641). An adoption lists
    these in its pull request, from its base branch's record, so that what each re-housed
    count drew before and draws now is reviewed (reviews A1 and D1 of #641)."""
    before = {int(row["n"]): row for row in earlier.get("states") or []}
    after = {int(row["n"]): row for row in later.get("states") or []}
    exact = {
        int(entry["n"]): bool(entry["house_exact"]) for entry in later.get("entries") or []
    }
    lines: list[str] = []
    for n in sorted(before.keys() | after.keys()):
        old, new = before.get(n), after.get(n)
        if old is None or new is None:
            lines.append(f"n={n}: only in the {'later' if old is None else 'earlier'} record")
            continue
        if all(old.get(key) == new.get(key) for key in SEEN):
            continue
        rehoused = " (a new witness)" if old.get("witness") != new.get("witness") else ""
        line = f"n={n}{rehoused}: {_picture(old)} -> {_picture(new)}"
        lost = strong_view_losses(old, new, house_exact=exact.get(n, False))
        if lost:
            line += f"; {LOST} {', '.join(lost)}"
            if new["state"] == PENDING:
                line += f": {RUNS_OWED}"
        lines.append(line)
    return lines


def compare(earlier: Path, record: Path = RECORD) -> int:
    """Print `drawing_changes` from the record at `earlier` to the committed one."""
    lines = drawing_changes(
        json.loads(earlier.read_text(encoding="utf-8")),
        json.loads(record.read_text(encoding="utf-8")),
    )
    for line in lines:
        print(line)
    marked = sum(1 for line in lines if line.endswith(RUNS_OWED))
    settled = sum(1 for line in lines if f"; {LOST} " in line) - marked
    changed = f"{len(lines)} counts changed state, drawing or witness"
    print(
        f"{changed}; where {STRONG_VIEW_LOST}: {marked} still pending, whose runs are owed "
        f"in this pull request, and {settled} in another state"
    )
    return 0


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = command.add_mutually_exclusive_group(required=True)
    mode.add_argument("--update", action="store_true", help="write the record")
    mode.add_argument("--check", action="store_true", help="measure again and compare")
    mode.add_argument(
        "--check-state",
        action="store_true",
        help="the regularization-state gate: the record and the index, nothing measured",
    )
    command.add_argument(
        "--base-ref",
        metavar="REF",
        help=(
            "with --check-state: hold each house the change moves, and each CORRECTED "
            "entry, to the record at the merge base of REF and HEAD, which the records "
            "tier passes as origin/main"
        ),
    )
    mode.add_argument(
        "--retain-runs",
        action="store_true",
        help="copy into the evidence the index's block of each run SETTLED names that it lacks",
    )
    mode.add_argument(
        "--compare",
        type=Path,
        metavar="EARLIER",
        help=(
            "list each count whose state, drawing or witness differs from an earlier record, "
            "such as the pull request's base branch's, BASE being main unless the pull "
            f"request is stacked: `--compare <(git show origin/$BASE:{RECORD_PATH})`"
        ),
    )
    command.add_argument(
        "--sample",
        type=int,
        metavar="STRIDE",
        default=None,
        help=(
            "with --check, verify the retained record's full metadata, totals and index "
            "consistency, and re-measure every STRIDEth count plus both endpoints"
        ),
    )
    command.add_argument(
        "--workers",
        type=int,
        default=None,
        help="processes to measure with (default: the gate's PACK_JOBS cap, or every core)",
    )
    return command


def main(argv: Sequence[str] | None = None) -> int:
    command = parser()
    args = command.parse_args(argv)
    if args.base_ref is not None and not args.check_state:
        command.error("--base-ref goes with --check-state")
    if args.sample is not None and not args.check:
        command.error("--sample goes with --check")
    if args.sample is not None and args.sample < 1:
        command.error("--sample must be a positive integer")
    if args.check_state:
        return check_state(args.base_ref)
    if args.retain_runs:
        return retain()
    if args.compare is not None:
        return compare(args.compare)
    if args.sample is not None:
        selected_len = len(sampled_counts(sorted(index_entries()), args.sample))
        workers = args.workers if args.workers is not None else worker_count(selected_len)
        return check_sample(args.sample, workers=workers)
    workers = args.workers if args.workers is not None else worker_count(len(index_entries()))
    if args.update:
        return update(workers=workers)
    return check(workers=workers)


if __name__ == "__main__":
    raise SystemExit(main())
