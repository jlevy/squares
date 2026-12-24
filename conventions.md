# Conventions for `packing/`

This document defines the project’s record formats and naming conventions.
Where another document restates an id or naming convention, this one takes precedence.
This page governs the *shape of what is produced*; how a session is conducted is
[`operating-rules.md`](operating-rules.md), and a rule about agent conduct belongs there
rather than here. Person names, credit text and attribution exceptions are owned by
[Attribution Policy](attribution.md).
Changing program status is owned by the generated frontier and campaign views
(`RESULTS.md`, `STATUS.md`, `ledger.md`), and schemas and source artifacts remain
authoritative for their own fields and evidence.
Read this before adding an artifact, workflow phase, round, series, or tool.

Each rule is marked **[checked]** when something fails on a violation, or
**[convention]** when it rests on care alone.
The distinction is the point, but it is not a mandate to mechanize every sentence.
A check must protect a named mathematical, reproducibility, navigation, or operational
benefit and must be cheaper to maintain than the failure it prevents.
If that case is not concrete, keep the convention in prose or remove it.
`packing-validate` is the authoritative checking surface.

## 1. Identity

One id per thing, three digits, never reused.
The prefix says what kind of thing it is.

| Layer | Id | Scope | Example |
| --- | --- | --- | --- |
| Campaign | contract namespace | the directory | `packing.squares` |
| Series | `series-NNN` | campaign | `series-000` |
| Experiment | `exp-NNN` | **campaign, not series** | `exp-003` |
| Hypothesis | `H-NNN` | campaign, spans series | `H-016` |
| Exploration report | `X-NNN` | campaign | `X-001` |
| Agent session | `session-NNN` | campaign | `session-001` |
| Agenda | `agenda-NNN` | campaign | `agenda-001` |
| Agenda cell | `BC-NNN` | campaign; owned by one agenda | `BC-001` |
| Frontier case | `n-NNN` | `frontier/`, one artifact per $n \le 324$ | `n-011` |
| Search/proof strategy | `search:N`, `proof:N` | the frontier catalogues | `search:12` |
| Defect | `D-NNN` | the directory, logged in `defects.yaml` | `D-014` |
| Bead | `think-xxxx` | the repository’s `tbd` queue (prefix set in `.tbd/config.yml`) | `think-1s0h` |
| Theoretical result | `T-NNN` | the results register, [`packing/frontier/results.yaml`](packing/frontier/results.yaml), under [`epistemics.md`](epistemics.md); the archived chronicle’s legacy single-digit `T-N` ids remain that record’s declared shorthand | `T-001` |
| Review finding | `R-N`, `F-NN` | the review document that declares them | `R-2`, `F-07` |
| Basin (planned) | canonical key, plus a `B-NNN` alias | campaign, spans series | — |

Agenda cell numbers continue across agendas because `depends_on` and `discharged_by`
reference the bare cell ID. The ledger checks cell uniqueness across the campaign.

**Experiment ids do not restart at `exp-001` in each series, and this is deliberate.** A
series is a directory and a field, not a namespace.
`exp-003` names one experiment record forever, wherever it lives, which is what makes
cross-series references work—and they are common: a series’ `carries_forward` names
rounds from an earlier one, a hypothesis aggregates rounds across all of them, and the
atlas will cite the round that discovered a basin.
Per-series numbering would make every one of those a compound key, and a bare `exp-001`
in prose would be ambiguous.

The series is never lost, because the experiment records it in a `series:` field and
lives in that series’ directory.

`series-000` predates strict application of this boundary and now contains heterogeneous
calibration and exact-determination work.
Its
[series note](packing/campaign/series/series-000-smoke-and-calibration/README.md#current-scope-and-safe-reading)
states the safe reading; `think-i08r` owns the all-at-once record migration.
Do not use that legacy container as the template for opening another series.

One experiment artifact records one round of research.
Use **round** for the performed work or its sequence position and **experiment** for the
durable `exp-NNN` record.
A lower-level **run** is one command invocation or seed trial; one experiment may
aggregate many runs.
Agent sessions have their own `session-NNN` ids and may produce zero or many
experiments.

**Cardinality**, so the shape of the record is unambiguous:

| Relation | Cardinality |
| --- | --- |
| experiment → series | exactly one |
| experiment → hypotheses | **exactly one** under the current contract; the field remains an array for format compatibility |
| hypothesis → experiments | zero or more—sweep cells and replications |
| hypothesis → exploration reports | zero or more (`derived_from`) |
| hypothesis → strategies | zero or more (`strategy_refs`) |

So `exp-` does **not** map one-to-one onto `H-`: one hypothesis may aggregate many
experiments. Four experiments currently reference `H-016`: one historical three-cell
round and its three per-cell replacements.
A round does not apply its one verdict to several hypotheses.

**Ids are never reused, and never renumbered except on merge collision.**
[checked: whole-set uniqueness] When two branches collide, the newer campaign renumbers
and the change is recorded as an annotation on the affected artifacts, never as a silent
edit. Sequential defect IDs are branch-provisional: the later branch takes the next free
IDs at merge and updates its references in the same change.
Assign new research IDs sequentially within each prefix, after the largest published ID
or current explicit assignment in the integrated record and known parallel work.
Check the other PR’s current agenda and outstanding transports before assigning IDs; a
local branch alone may be behind.
Preserve historical gaps.
Record actual assignments in the owning agenda and bead, and mirror them on the
integrated PR so downstream agents can work around them.
A next-ID pointer is not a reservation or permission to launch research: budgets, write
scopes and experiment acceptance rules still require their usual prospective records.
Do not reserve speculative blocks or add a second allocation ledger.
The generated [agenda map](packing/campaign/agenda-map.md) lists current commitments and
their owning agendas.
The source program also records known parallel assignments in
[Agenda 024](packing/campaign/agendas/agenda-024-post-381-24h-portfolio.md#parallel-id-allocation).
Consult the live parallel PRs before assigning the next ID; a local generated view can
lag another branch. Defect IDs remain branch-provisional; do not reserve future defect
IDs.

**Reserved ids.** The idea board’s machine-checked `reserved-ids` comments name
particular upstream claims awaiting codification, not a worker’s future namespace.
No such comments are currently active; Agenda 024 records known pending transports.
Name an uncreated record without linking to a nonexistent file.
Publishing a record consumes its ID permanently, even if the research is later retired.
A retired hypothesis ID is declared in a `retired-ids` comment on the board, which lets
the board name it where it records the retirement and makes reusing it a check failure.
Superseded launch drafts do not reserve speculative future blocks.
Missing numbers are not automatically free: preserve pending upstream work and check
known parallel assignments.

## 2. Naming

**Files and directories carry the full id followed by a kebab-case slug.** [checked]

```
campaign/series/series-000-smoke-and-calibration/
campaign/series/series-000-smoke-and-calibration/experiments/exp-003-baseline-n11-target.md
campaign/hypotheses/H-002-lp-in-cell-polish.md
campaign/explorations/X-001-standing-review-and-search-philosophy.md
campaign/agent-sessions/session-001-pr15-review-reset.md
campaign/series/series-000-smoke-and-calibration/results/exp-003-baseline-n11-target.jsonl
```

The id in the filename must equal the id in the frontmatter.
[checked] Raw run data takes the id of the round that produced it.

**A project document sits in the `docs/project/` directory named for its kind.**
[checked] A dated record is named `<kind>-YYYY-MM-DD-topic.md` in `handoffs/`,
`postmortems/`, `research/`, `reviews/` or `specs/` (where the kind is `plan` or
`spike`); a maintained document is an undated `topic.md` in `guides/`, or in `policies/`
for a rule set. Nothing sits loose in `docs/project/`. Every document name is lowercase
kebab-case, except `README.md`, `AGENTS.md`, `CLAUDE.md` and an `H-`, `X-` or `VE-`
record id at the start of a record’s name; a new kind of document or of id is added to
the check first. `check_documentation` holds these rules for every mapped document; its
`LAYOUT_PENDING` names the documents still waiting to move
([the plan](docs/project/specs/active/plan-2026-10-11-documentation-organization.md)).

**A case-local document for a registered result is named for the result and for what it
is: the lowercase result id, then a descriptive kebab-case suffix.** [convention]
`t-018-proof-card.md` and `t-018-verifiable-claim-19-5.md` each say which result and
which kind of document; a generic name in capitals such as `VERIFIABLE-CLAIM.md` says
neither, and the second such file would have to fight the first for it.
There will be many proofs and claims, and each needs a unique, self-describing name.
This is a filename convention only: prose and structured records keep the canonical
uppercase id `T-018`. `README.md` remains the exception for a directory’s orientation
page. The kinds in use, each generated from the certificate so its figures cannot drift:
`t-NNN-proof-card.md`, the one-page statement with every constant and the one command
that checks it; `t-NNN-verifiable-claim-<bound-or-theorem>.md`, the self-contained claim
with theorem, proof, verifier and certificate, one per retained bound or named algebraic
theorem; and `t-NNN-proof-visual.svg`, the figure.
A new result takes the same names with its own id.

**A paper is named by its slug, in the repository and on the site.** [checked] The slug
says the case, the subject and the kind of paper: `n11-lower-bounds-explainer`,
`n11-threshold-bound-review`, `n11-optimality-review`. The site serves the paper at
`papers/<slug>.html` with its Markdown and its PDF beside it under the same slug, and
the source carries it too: the renderer (`render_n11_optimality_review.py`), its
templates (`n11-optimality-review-article.md`), its tests and its Pages job.
Each paper is one entry in `render_overview.PAPERS`, the site’s list of papers in
reading order, by slug, renderer, label, part and title; the three on $n = 11$ are one
series, Parts I, II and III. A paper may cover several results, so it is not named for
one; until 2026-10-01 the first paper’s Markdown was published as `t-018-explainer.md`,
and that address still serves a copy.
A paper’s address does not change once it is published; if it has to, the old address
keeps working, as a forwarder for a page and a copy for a file
(`render_overview.MOVED_PAGES`, `MOVED_FILES`).

Use [`repren`](https://github.com/jlevy/repren) for renames—it moves files and rewrites
references in one pass, which is what keeps the two in step.
A move into another directory also changes the moved file’s own relative links and the
links that reach it from its neighbours, which a text rename does not see;
`check_documentation` names each one left dead.

## 3. Artifacts

**Frontmatter is authoritative; the body is for people.** [checked: schema] A consumer
reads the YAML and must not parse prose for structured values.
The body carries the judgement, the history and the caveats—the things that would be
lies if forced into a field.

**Every artifact declares its schema and is validated against it.** [checked]
`status: enforced` means something fails when the artifact is wrong.
An artifact that declares a schema nothing loads is the exact failure this project keeps
finding in its own sources.

**Promote a value into YAML only when something consumes it**—the accept rule, the
ledger, the checker.
[convention] Everything else is prose.

**Add process only for a named benefit.** [convention] A new field, table, digest, or
gate states the failure it prevents and the artifact or check that demonstrates the
benefit. Repetition and the appearance of formality are not reasons.
Git already tracks repository-owned source bytes; a second checksum beside the file adds
no evidence. [`development.md`](development.md#hashes-and-repository-owned-artifacts)
owns the narrow exceptions for real trust boundaries, deduplication, event identity, and
cache correctness.

**Schemas own local structure; checkers own relationships between fields and
artifacts.** [checked] Put a rule in a checker when it needs a tailored diagnostic,
reads another artifact, or merits a negative control.
Keep required keys, types, enums, and other record-local constraints in the schema.

**A case package’s `certificate.json` is a pointer, not a name.** [checked] It holds the
rung currently in force, and it moves when a better one lands; a rung that has been
displaced keeps its own `certificate-<side>.json` and never moves again.
So a record citing a rung as evidence cites the immutable filename.
Citing the pointer says “whatever is best today”, which is a different claim and becomes
a false one the moment the ladder climbs—`D-458`, where a superseded row quoted its own
successor’s atoms. The check is a round trip: every frozen artifact a register row names
must recompute to that row’s own side, which is the one comparison a moving pointer
cannot survive.

### Workflow, Focus, Phase, and Slice

**Workflow names purpose and output; focus names the primary quality emphasis.**
[checked for agent sessions] The ten numbered workflows and their full contracts live in
[`operating-rules.md`](operating-rules.md#workflow-entry-contracts).
Routine work declares its workflow, objective, artifact, and focused check where the
work is already tracked.
It does not create a session artifact merely to duplicate those facts.
`general-improvement` is reserved for genuine repository maintenance outside W1–W10 and
the packing pipeline, not a label for mixed or ordinary core work.

**Session records are an escalation, not the default.** [checked once present] Use
`AgentSession/v2` for multi-phase work, long autonomous supervision, independently
tracked delegation, expensive experiment or proof supervision, or a consequential
recovery handoff.
Once opened, one phase declares one workflow and one primary focus; the
other principles still constrain and may contribute to the work.
A review document may be committed on its review branch and becomes durable when that PR
merges. Do not create a separate default-branch copy or publication mechanism.

**Implementation stays with its owning workflow.** [convention] Bounded research
corrections stay in W1 or W2, idea probes in W3, process and checker repairs in W4,
measured optimizations in W5, one-round registered instruments in W6 before measurement,
reusable packing-pipeline capabilities, targeted refactors, robustness, visualization
infrastructure, and cleanup in W7, reconciliation of the reader-facing tier in W8,
bounded defect repair in W9, and terminal review, disposition, and replanning in W10.
There is no undefined implementation handoff, and W10 selects but does not execute the
successor.

**A documentation pass reconciles; it does not author.** [convention] W8 may correct,
cut, reorder and clarify the root documents against the artifacts, and may not introduce
a claim the record does not already carry; new claims belong in W1 or W6. Where a
document and an artifact disagree and the artifact is not obviously right, the output is
a defect rather than a rewrite: a pass that quietly picks the more readable side is how
a wrong claim becomes the tidy one.
Its checklist is the
[documentation-pass runbook](packing/campaign/documentation-pass.md).
Every W10 closeout performs the smaller document-impact review even when it finds
nothing to change; it opens or selects W8 only when the reader-facing tier needs a
substantive reconciliation.

**Remediation is a bounded wave, not a backlog-shaped phase.** [convention] W9 begins
from confirmed defects or issues with risk ordering and owning beads.
It groups only repairs that share a trust surface, preserves the scientific criteria it
touches, and gives every selected item a terminal disposition with evidence.
Its procedure is the [remediation runbook](packing/campaign/remediation-pass.md).

**Agenda closure includes oversight and one next entry.** [checked] W10 classifies each
attempt at the smallest honest scope, gives it an actionable disposition, reconciles
files, validation, documents, and live tbd state, records operator confirmation or
unavailability, ranks the retained candidates, and selects exactly one successor.
Its procedure is the
[review/planning/oversight runbook](packing/campaign/review-planning-oversight.md).

**A registered result is presented, not just recorded.** [checked] Every result whose
significance was scored inside an agenda’s wall appears, with its `V`/`C`/`S` rungs and
the rubric’s own words for that score, in the generated results register (`RESULTS.md`),
the site’s results table, and the pull request above the commitment-keyed dispositions.
Both surfaces are generated from `results.yaml` through `devtools/significance.py`, so
the obligation is discharged by rendering rather than by remembering.

**A phase is contiguous; a slice is bounded.** [checked for phase history] Start a new
phase when workflow, focus, or the bounded slice objective changes.
A focus-only change repeats the workflow and is not a workflow switch.
A renewed slice may repeat workflow and focus only after closing the prior phase and
stating a changed objective and renewal reason.
A momentary change of emphasis is not a phase.
A slice is one time-bounded action inside the phase and need not produce an experiment.
Mechanical delegations inherit the coordinating phase unless they open independently
tracked sessions.

**Versioned transitions are recorded before the new work begins.** [checked] A phase
opens with its expected output, validation command, kill condition, fallback, start, and
deadline. Its actual outcome and evidence are terminal fields.
The first phase uses `session_start` and no switch reason; later phases name a planned
checkpoint, evidence checkpoint, or user request, and close the old phase before
entering the new one.
Sessions 001–008 predate this convention.
Their v2 workflows are retrospective reconstructions from retained evidence and are not
preregistration evidence.

## 4. Evidence

**Assurance, method, and arithmetic are separate.**
[checked: schemas and semantic validation]

| Assurance | Meaning | Formal? |
| --- | --- | --- |
| `reported` | A named source states the claim; the frontier has not established it independently | no |
| `numerically-checked` | A finite calculation checked the declared predicates under explicit arithmetic, precision, rounding, and tolerance | no |
| `verified` | An exact check, rigorous certificate, or complete proof decides the claim and its preconditions | yes |

Methods name how the result was obtained: `numerical-f64`, `numerical-multiprecision`,
`interval-certified`, `exact-algebraic`, `published-proof`, `proof-audited`, or
`proof-assistant-checked`. Every numerical result records the precision actually used
and its tolerance. A multiprecision library does not make a result arbitrarily precise,
and a tolerance of $10^{-100}$ is still numerical.

**`beat_record: true` requires `assurance: verified`.** [checked] Campaign semantic
validation rejects a numerical record flag.
A numerically checked candidate may be compared with a reported value in prose, but it
cannot enter the formal frontier lane.
A verified feasible witness proves an upper bound only; optimality requires a matching
verified lower bound.

**Verification origin remains visible.** [checked: evidence contract] External proof,
independent external certificate, repository replay, and repository audit are separate
facts. Running the source generator’s own checker is useful evidence but does not become
an independent implementation.

**Every check names its code, and whose it is.**
[checked: evidence schema and `devtools.verifier_registry`] An evidence entry whose
method runs code lists the programs that verified it in `verifiers`, by their ids in
[`verifiers.yaml`](packing/frontier/verifiers.yaml), each external or first-party with
the digests that ran.
Its `relationship_to_generator` says whether those programs are the producer’s own code
(`same-implementation`), reuse named parts of it (`shared-components`, which lists
them), or share none of it (`independent-implementation`, which names the record of what
its authors read).
[epistemics.md → Which Code Confirmed It](epistemics.md#which-code-confirmed-it) defines
the values; `devtools.backfill_verifier_relation` fills `verifiers` and audits the
relation after a merge.
Since 14 October 2026 a program written here that decides, and a new independent entry,
carry a structured `independence` record: what the authors read, clean-room or not, what
is shared, who wrote it, and the run’s coverage
([epistemics.md → The Independence Record](epistemics.md#the-independence-record)).

**“Confirmed” says which confirmation.**
[checked in the register’s prose; convention elsewhere] Wherever a claim, a case record,
a review or a reply on an issue says a result is confirmed, it says how: reproduced with
the producer’s code, re-implemented sharing the producer’s components, or independently
re-implemented. “Confirmed by a replay” alone does not tell a reader whether a second
program agreed.

**Claims are separated by assurance**—reported, numerically checked, or formally
verified—and citations sit near the claims they support.
“Verified” is reserved for the formal level.
[convention]

**The rubric that ranks whole results lives in [`epistemics.md`](epistemics.md), not
here.** [checked: `devtools/check_results.py`] This section defines the recorded
fields—assurance, method, precision, origin, review state—that its verification and
confirmation ladders derive from.
The ladder vocabulary (`V0`–`V5`, `C0`–`C5`, significance, novelty as applied to whole
results) is defined there and only there, and the results register at
`packing/frontier/results.yaml` is where a whole result’s rungs are declared and
re-derived on every validation run.

**Reserve `C0`–`C5` for confirmation levels.** [convention] Numbered hypotheses or
checks inside a proof are written as **Condition 1**, **Condition 2**, and so on, never
with abbreviated letter-C labels.
This keeps local proof notation from colliding with the repository’s result-level
confirmation ladder.
Verbatim source archives and literal third-party machine identifiers may reproduce
external letter-C notation; they are preserved evidence or syntax, not repository
terminology.

**Budgets are in pair-tests**, tiers S/M/L = $10^9$/`1e11`/`1e13`. [convention]
Machine-independent, and comparable across proposers whose move semantics differ.
Wall clock is reported alongside as a courtesy, never as the budget.

**Two things compared at different budgets have not been compared.** [convention]

## 5. Notation and Terminology

**One document owns each vocabulary, and the rest are short forms.** [convention]
[Assurance and method](#4-evidence) are defined here, and the schemas enforce them; the
result-level epistemic vocabulary is owned by [`epistemics.md`](epistemics.md).
Mathematical terminology is defined in [Terminology](#terminology) below;
[the tutorial’s vocabulary card](TUTORIAL.md#10-a-vocabulary-card) and
[`README.md`](README.md)’s Essential Terms are short forms that may abbreviate but must
not contradict it, and a term either appears in [Terminology](#terminology) or is marked
local where it is used.
Both restatements have drifted from it before.

**Project terms are plain descriptive phrases, each defined in Terminology.**
[convention] A term this project introduces is a phrase a reader can parse without a
glossary, such as *house best packing*, and it enters [Terminology](#terminology) before
other documents use it.
*House* is only a modifier meaning the project’s own, as in *house best packing* (short
form *house best*: “the house best at 204”), *house drawing* and *house renderer*. It is
never a bare noun (“the house”, “houses”) and never part of a coined compound
(“re-house”, “house candidate”, “algebraic house”). *Algebraic* keeps its mathematical
sense.
An *algebraic side* here is an irrational one, held as the one root of its minimal
polynomial in an isolating interval; a rational side is called rational.
So write “a house best packing with an algebraic side”.
Code identifiers such as `select_houses` and `PENDING_ADOPTION` keep their names, and
the synopsis maps them to the term.
Much existing prose, generated case pages included, still writes the bare noun; read it
as the house best packing.

**Mathematical notation follows four rules.** [convention]

- **A subscript $i$ names one square; a bare letter is the whole $n$-vector.** So
  $\theta_i$ is one angle and $\theta$ is all $n$ of them, and “fix the angles” means
  fix every $\theta_i$.
- **$s(n)$ is the optimal side and $s$ is the decision variable** of a linear program.
  They are not interchangeable: one is the answer, the other is what a solver moves.
- **A `*` marks a distinguished value, not one fixed relation.** $a^{\ast}$ is a
  minimiser; $s^{\ast}$ is the standing best for an $n$, which is *not* known to be a
  minimum in the open cases.
  Never read $s^{\ast}$ as an optimum.
- **A gap is qualified.** A **bound gap** is the distance between the best upper and
  lower bounds for an $n$, a property of the problem.
  A **search gap** is `best_side − standing_best`, signed, a property of one run.
  Bare *gap* means the search gap, which is the sense the synopsis and the campaign
  artifacts use; write the qualifier wherever both senses are in play.

**The symbol table lives in
[the tutorial’s notation card](TUTORIAL.md#11-a-notation-card)**, in the order a reader
meets each symbol, and is the place to look up a letter.
[convention] The rules above are what other documents must not violate; the table is how
a newcomer learns them.

**Neighbouring research reports predate these rules and are not being retrofitted.**
[convention] The $n = 11$ report writes $\theta$ for the shared class angle the tutorial
calls $a$, $u_i$ for a per-square half-angle parameter rather than a single primitive
element, and $\alpha$ for two quantities unrelated to a field’s primitive element.
Those documents are dated records; the tutorial’s notation card names the collisions so
a reader crossing between them is warned.

## 6. Provenance

**A source’s licence governs its bytes, not the mathematics they describe.**
[convention, owner decision 2026-09-10] Two things are held apart everywhere in this
project, and conflating them is a defect in both directions.

*Acquisition and retention of source material* honours whatever the source asks.
A page or an SVG is fetched under its own terms, retained only where those terms allow
it, and never redistributed where they do not.
`raw_asset_retained` records which way that went, per source, and the archive’s receipts
record the fetch.

*The mathematical facts extracted from it* -- a packing’s centre-and-angle coordinates,
its container side, which squares touch -- are not encumbered by the source’s copyright,
whatever that copyright is.
They are facts about a geometric object, reshaped into this project’s own structures,
and they carry no licence forward.
**This holds regardless of source**: the same reading applies to a catalogue page with
no stated terms, to a CC-BY-4.0 dataset, and to a paper’s figure.

Sources are cited anyway, everywhere, and that is not a licensing obligation being
discharged.
It is what [Section 4](#4-evidence) requires of any claim: a reader has to be
able to see where a number came from and go check it.
Attribution is an evidence rule here, and it survives the licence question being
answered either way.

**Prose credits a source and links it; the revision is recorded where the source is
taken in.** [checked: `check_prose_ceremony`; owner decision 2026-10-01] A sentence a
reader meets says who established a result and on which date, and links the source.
Commit ids, digests, clock and timezone qualifiers and packet sizes are recorded once,
at ingestion, in the evidence entry and the source packet.
They stay out of the register’s prose, the case records and the reader documents, and so
does a disclaimer the credit line already makes.
A register claim that runs past a few sentences is written in paragraphs: the statement,
the certificate, how its source checked it, what was replayed here, and the credit with
its link.

**Numbers are lifted from run data, never retyped.**
[convention, spot-checked by review] The tables in a round’s body are derived from its
archive.

**An archive must regenerate what its round claims.** [checked for the current rounds]
Every archived record re-derives its own reported side from its own coordinates.

**A recorded commit must be an ancestor of the branch being merged.** [convention]
`exp-001` violates this—its commit was orphaned by a rebase—and carries an annotation
saying so. The reachability gate requires full Git history.
A shallow checkout that does not contain the recorded commit is uncheckable, not
evidence that the commit was orphaned.

**A refusal that becomes true with time alone is judged against the commit, never the
wall clock.** [checked: one tree, two clocks] An expired lease and a passed session,
phase or delegation deadline are all *anti-monotone* in their reference instant, so a
wall-clock gate reports when CI ran rather than what the commit says, and a green commit
does not stay green.
The instant is HEAD’s committer date; where a tree cannot supply one, those refusals are
uncheckable and counted apart from the judged ones, exactly as above.
`D-468`.

**Guards are recomputed, not remembered.** [checked: selftest] The overlap reported for
a configuration is recomputed from that configuration, never read off an accumulator
maintained across hundreds of millions of updates.

## 7. Corrections

**A landed record is corrected by addition; an unlanded one is a draft.**
[convention, 2026-09-14] Until a record reaches `main` it may be rewritten, and a
superseded claim is removed rather than annotated, with the commit that holds the
previous text named.
Once on `main`, a defective artifact gets a dated annotation stating what still stands
and what does not; `exp-001` carries three.
Either way, assigned ids and renumberings are identity (§1): a rewrite keeps them, and
the renumbering is recorded on the affected artifacts.

**Views are generated and never hand-edited.** [checked: drift] `campaign/ledger.md` and
the frontier tables inside the research documents rebuild from their artifacts; the gate
fails if a committed view is stale.
Generated files are excluded from formatting, because a formatter and a generator will
fight forever.

**The idea board is the one hand-written link in the chain.**
[checked: two-way reconciliation] It is an *input*, not a view, so it is reconciled
against the registry rather than regenerated: every `H-NNN` it names exists, and every
registered hypothesis appears on it.

## 8. Ownership

**Once codified, the registry artifact is canonical.** [convention] The standing
review’s register entry becomes historical.
Beads track build work, never scientific claims—a bead may say “build the instrument for
H-002”, never “H-002 is confirmed”.

**One series is open at a time.** [checked]

**The runbook is frozen while rounds are running.** [convention] The accept rule, the
tolerances, the metric vector and the control cells do not change mid-series.

## 9. Layers That Must Not Blur

**`sqpack` owns validity.
`sqsearch` owns move-loop energy.** [checked: differential test] `pair_depth` is a
metric shaped for annealing, not a verdict, and a second implementation at that layer is
fine—as long as it never gets to say what is valid.
20,000 near-contact pairs are checked against the oracle on every full validation run.

**Proposers propose and nothing else.** [convention] A proposer never quenches,
canonicalizes, decides validity, or writes the atlas, so a new strategy cannot change
what a basin means.

**The vocabulary is fixed, and controlled collisions are explicit.** [convention]
[Terminology](#terminology) defines every term this directory uses in a narrow
sense—campaign, session, experiment, round, run, quench, basin, polish, exploration,
gap, assurance, method, pair-test and the rest—and those definitions apply in artifacts,
beads and reviews.
Write **packing exploration** for the project directory, **exploration
report** for `X-NNN`, and bare **exploration** for reaching another basin.
Write **cell** alone for a cell of configuration space—a choice of separating axis and
order for each pair—**instance cell**, never bare “cell”, for a position in a sweep, and
**event cell**, never bare “cell”, for a region of centres on which a certificate’s
covered mass is constant.
The three are unrelated objects and the confusion is expensive: one is where the LP is
solved, one is what a round is run on, and one is where a lower-bound certificate’s mass
is decided.

## 10. Code and Docs

**Python first; accelerate what a profile says is slow, not what looks slow.**
[convention] The measurements behind this are in the
[plan spec](docs/project/specs/paused/plan-2026-08-22-minimal-packing-toolkit.md#stack-and-boundaries--decided-by-measurement).

**Python 3.14 is the sole supported runtime, and dependencies are locked.** [checked]
`pyproject.toml`, `.python-version`, Ruff, BasedPyright, CI, and `uv.lock` express one
runtime policy. Development commands run through the locked uv environment described in
[`development.md`](development.md).
The one deliberate exception is the standalone verifiers under
`packing/cases/n11_fractional_certificate/`, which a reader runs outside this
environment: they are standard library only and run on CPython 3.12 or later.

**Code is segregated by maturity and consequence.** [checked] Maintained foundations,
reusable research components, case-specific evidence, developer tooling, and tests live
in separate module families.
The dependency rules and E0–E3 expectations are defined in
[`development.md`](development.md#code-maturity-and-placement).

**Markdown is formatted by flowmark**, automatically on commit.
[checked: hook] Exclusions are evidence-based, not precautionary, and each one states
its measured reason in [`.flowmarkignore`](.flowmarkignore).

**Mathematics is written as math, not as code.** [checked: migrated files] A formula is
`$…$` inline and `$$…$$` on its own, which GitHub renders, kpress sets with KaTeX on the
site, and flowmark keeps whole.
A code span is for what is literally typed or named: ids, paths, commands, field names,
and the register’s ASCII literals (`s(11) >= 381/100`), which stay ASCII. Where GitHub
draws no math—after a hyphen, slash, dash or quote, or inside italics or a link’s text—a
formula stays code. A file moves in one commit through `devtools.migrate_math --apply`,
which proves each rewrite against kpress, KaTeX and flowmark and lists the file in
[`math-markup.yaml`](packing/devtools/math-markup.yaml), where `check_math_markup` keeps
it migrated; `devtools.check_github_math` then asks GitHub how it rendered the pushed
file. Generated Markdown moves at its renderer.

**Custom formatting in a kpress-rendered document is plain HTML.** [convention] A block
is a `<div class="…">` with a blank line after the opening tag and before the closing
one, so the Markdown inside it still renders; an inline run is a `<span class="…">`; a
figure is `<figure>` with a `<figcaption>`, which kpress decorates itself.
Class names are kpress’s where it styles the block—`hero`, `subtitle`, `boxed-text`,
`shaded-text`, `claim`, `summary`, `key-claims`, `centered-headers`—and the document’s
own only where kpress has none.
No attribute sugar (`{.class}`, `[text]{.class}`) and no `:::` containers: the div and
span pass-through is the one kpress guarantees without configuration, it survives its
sanitized mode, and GitHub renders the same blocks as plain HTML. The explainer template
([`n11-lower-bounds-explainer-article.md`](packing/devtools/templates/n11-lower-bounds-explainer-article.md))
is the worked example.

**Relative links must resolve.** [checked] The campaign’s checker walks every relative
Markdown link.

**Docs follow the common documentation guidelines** and carry the footer.
[checked: document map] The map covers every durable project document, distinguishes
current authority from dated records and transient plans, checks local links, and
generates the synopsis view.

## 11. What the Gate Actually Enforces

`packing-validate` runs its registered read-only steps concurrently and replays their
output in declared order.
`packing-validate --list` prints the authoritative names and tiers; the `STEPS` table in
`src/sqpack/cli/validate.py` is the only registration point.
What they enforce, grouped:

**Mathematics, checked exactly where the claim is formal.** Exact verification of the
Trump, Göbel, and retained rational $n = 29$ witnesses, including an independent
rational checker; negative controls showing why finite precision cannot certify a
contact; field irreducibility and unique-root isolation; the degree-8 field re-derived
independently (where sympy is installed); the fixed-angle cell rebuilt as a linear
program through independent constraint rows and solved back to Trump’s packing; Trump’s
exact branchwise linearized cones (exp-013); the H-041 repaired-cover exact certificate
and the H-010 printed-cover exact rejection (exp-016, exp-017); the exact $n = 3, 4$
optimal moduli (exp-014, exp-015); the exact terminal-component controls and $n = 5$
local-geometry results through exp-036; and the golden basin maps, whose proved-case
rows are checked against mathematics rather than against a stored snapshot.

**Instruments.** `sqsearch --selftest` (geometry against a naive reference, determinism,
the $s(5)$ positive control, the recomputed-overlap guard); the differential test
between search energy and the validity oracle; the basin atlas store invariants; the
basin event record and its replay; basin identity; and the historical regressions each
earlier defect fix left behind.

**The record.** Frontier corpus structure, its reported/formal separation, source
coverage, and soft-schema validation; generated status and research tables in sync with
the frontier data; both strategy catalogues; the document map and local links; the
defect log (schema, contiguous ids, open defects carrying beads, links resolving, the
generated view in sync); `README.md` reconciled against the directory and work model;
reader-facing prose free of commit ids, digests and clocks, with the register’s long
fields in paragraphs; the campaign record (schema validation, id uniqueness, dangling
references, verdict rules, idea-board reconciliation, ledger freshness); provenance
(every round’s recorded engine commit reachable, or annotated); the bead tree; and the
skills mirrored between `.agents` and `.claude`.

**Hygiene.** The lint floor (ruff, ruff-format and basedpyright on the Python; clippy
pedantic and rustfmt on the Rust); the soundness perimeter (every component that emits a
configuration is checked by `sqpack` through code it does not share); and the negative
controls in `devtools/controls.yaml`, each a mutation that must be caught in a private
source snapshot.

A skipped check is recorded and re-listed at the end.
`--strict` enables deep golden regeneration and turns every skip into a failure; failed
or incomplete strict surfaces always return nonzero.

**Run the cheapest loop that answers the current question.** Research rounds remain
separate from edit and validation loops, so a long hypothesis does not set the cost of a
documentation correction:

| Loop | Command or instrument | Use |
| --- | --- | --- |
| Interactive | Targeted pytest, checker, verifier, or engine self-test | Answer one local question while editing |
| Focused | `packing-validate --only TEXT` | Run one named validation surface and its controls |
| Records | `packing-validate --records` | Check registries, generated views, and declared contracts |
| Edit | `packing-validate --edit` | Run the normal low-latency editing floor |
| Pre-push, optional | `packing-validate --push --since origin/main` | Add behavioral tests reachable from the change before a push straight to a non-draft branch; a draft push needs only the edit or records tier and the directly affected tests, since hosted CI gates the draft ([development.md](development.md#hosted-ci-gates-a-draft-pull-request)) |
| Full | `packing-validate` | Check a commit, cross-component handoff, or merge checkpoint |
| Strict/deep | `packing-validate --strict` and, when producer output matters, `--deep` | Refuse skips and rebuild expensive producers before an unattended campaign or dependent handoff |
| Research round | A preregistered W6 instrument | Run candidate generation or proof search under its declared timebox |

The split follows what each step detects.
Do not copy measured latencies into durable guidance; use the validator transcript when
cost affects a decision.

Three properties make the split safe rather than merely cheaper, and each is a test:

- **The tiers nest.** `--records` is contained in `--edit`, contained in `--fast`,
  contained in the full run, checked as sets, so swapping two steps between tiers cannot
  pass by keeping the totals equal.
- **Every step is reachable from the full run**, so a step can be deferred to a wider
  tier and never dropped out of all of them.
- **Exclusion is opt-out.** A new step joins `--edit` unless explicitly marked `broad`,
  so forgetting the marker makes the tier slower rather than blinder.

Being outside `--edit` is not being outside the gate.
CI runs the full gate on every push, so the split changes feedback latency rather than
coverage.

A checkpoint merge may retain a known strict/deep failure when the normal gate passes
without skips, the exact failure and its limitation are recorded in the defect log and
PR, and an open bead owns the repair.
That merge preserves reviewed work; it does not certify the failed producer or authorize
an unattended campaign.
The strict gate remains mandatory before the deep handoff or launch that depends on it.

## 12. What This Page Is Not

**A file-system map is [`README.md`](README.md); a procedure is
[`operating-rules.md`](operating-rules.md) or a runbook.** This page carries the
systematic formats that would otherwise be handled inconsistently: ids, naming, artifact
and schema shape, notation, provenance and correction form, layer boundaries, and coding
conventions. Where a family of them is large enough to stand alone it may live in a
nested `conventions.md` that this one references, rather than growing this page.

The W8 checklist is the
[documentation-pass runbook](packing/campaign/documentation-pass.md), because a
checklist for running a pass is a procedure rather than a convention.

## Defect Classes

One taxonomy, used by [`defects.yaml`](packing/defects.yaml), by the beads (as a
`defect-class:` label), and by any review that reports a problem.
They are separated because they cost completely different things, and treating them
alike is how a critical bug gets the same attention as a stale link.

| Class | The system … | Costs |
| --- | --- | --- |
| **soundness** | asserted something false about the mathematics | a wrong published result; the only class that can |
| **validity** | was correct, but the measurement did not bear on the question | an empty experiment, and the budget spent on it |
| **bookkeeping** | recorded something its own evidence contradicts | misdirected future work; an archive nobody can trust |
| **robustness** | did not finish, or finished only by luck | time, and silently censored data if papered over |
| **performance** | worked, but cost far more than it should | throughput, and the experiments not run because of it |

Soundness and validity defects additionally record a **direction**: `flattering` errors
overstate the result and are the dangerous kind, because they look like success;
`conservative` errors understate it and primarily cost effort or opportunity.
Current totals and detector statistics belong in the generated defect log.
[checked]

A soundness defect gets a postmortem, not just a fix—see
[the first one](docs/project/postmortems/postmortem-2026-08-23-soundness-class.md),
whose rules R1–R4 define the defenses required for new soundness-sensitive code.
[convention]

## Defects

Every defect found in this toolchain is recorded in
[`defects.yaml`](packing/defects.yaml) and rendered to [`defects.md`](defects.md).
A defect is a bug, an inefficiency, or a record that disagreed with its evidence—not an
approach tried and rejected on its merits, which belongs in `campaign/ideas.md` under
Dead ends.

Two fields carry most of the value and are worth filling in honestly rather than
generously. `detected_by` says what *actually* caught it, which is how we learn which
detectors to build more of.
`regression` names the check that now prevents recurrence, and the literal `none` is a
legitimate and useful answer—the generated view collects those into the list that
predicts what will come back.
[checked]

Open defects must carry a bead, soundness and validity defects must state whether the
error flattered or understated the result, and every row must point at the artifact
carrying its narrative.
[checked]

## Terminology

These words are used in a narrow sense throughout this directory, the campaign
artifacts, and the beads.
Three carry controlled multiple senses—**exploration**, **cell**, and **quench**—and for
each, the rule for which form to write is stated with the definition.
Nothing below is a synonym for anything else below.

### Assurance, Methods, and Claims

**Verified means formal throughout this project.** An exact check, rigorous certificate,
or complete proof must decide the scoped claim and discharge its preconditions.
Every finite-precision calculation is **numerically checked**, regardless of its digit
count or tolerance. A source statement not established through either path is
**reported**.

| Assurance | Meaning | Formal conclusion? |
| --- | --- | --- |
| `reported` | A named source states the claim; the record preserves it without endorsement | no |
| `numerically-checked` | A finite calculation checked the declared predicates under recorded arithmetic, precision, rounding, and tolerance | no |
| `verified` | An exact check, rigorous certificate, or complete proof decides the claim and all assumptions are discharged | yes |

Assurance does not encode the method:

| Method | Required record | Assurance it can support |
| --- | --- | --- |
| `numerical-f64` | implementation and tolerance; binary precision is 53 bits | `numerically-checked` |
| `numerical-multiprecision` | implementation, actual decimal digits or binary bits, rounding, and tolerance | `numerically-checked` |
| `interval-certified` | outward-rounding implementation, input boxes, certificate, and replay | `verified` |
| `exact-algebraic` | rational or algebraic representation, field preconditions, certificate, and replay | `verified` |
| `published-proof` | complete source, theorem, scope, pinpoints, and assumptions | external `verified` |
| `proof-audited` | the published-proof record plus an independent audit | `verified` |
| `proof-assistant-checked` | proof object, theorem statement, kernel and toolchain, and replay | `verified`, with the smaller trust kernel named |

“Arbitrary precision” may describe a library; a result states the precision actually
used. `numerical-multiprecision` at 30, 100, or 300 digits remains numerical, and a
tolerance of $10^{-100}$ remains a tolerance.
Conversely, a rigorous interval certificate can be formal without listing one symbolic
coordinate, because outward rounding proves the claim for every point in its enclosure.

Reader views also name **origin** and **independence**. A complete published proof may
be formally valid without a local audit.
Whether anyone here has *read* it is a separate fact and is recorded separately, in
`external_review`: `not-reviewed` when the claim is transcribed and nobody here has
worked through the argument, `informally-verified` when someone here read it and found
no error, `defect-found` when someone here read it and it was wrong.

That field changes no assurance and promotes no method — a published proof proves its
claim whether or not we read it, and reading one is a careful human act, not the machine
check `proof-assistant-checked` names.
What it changes is whether a reader can tell the two apart.
Four of the six external proofs the register carries are `not-reviewed`. The two that
have been read are [Nagamochi 2005], the register’s most load-bearing external argument,
read on 2026-08-30 and recorded `informally-verified`, and [Bentz 2010], recorded
`defect-found` after the machine audit found Lemma 10’s replacement point transposed in
print. The distinction is not hypothetical: [Stromquist 2003]'s $n = 11$ argument needed
a source-distinct repair, which `E-n011-repaired-lower` supplies without repairing the
printed proof. An external certificate and a repository replay remain separate evidence
records. Running the generator’s own checker is not an independent implementation.
A page that says “interval verified” but publishes no certificate or replayable checker
stays reported with a `public-certificate-missing` blocker.

The [evidence inventory](packing/frontier/INVENTORY.md) is the generated roll-up of all
four facts across the register, including which evidence the hundred cases actually lean
on.
That last column is the one worth reading, and it needs its qualifier: the most-cited
record overall is the Kingbird register at 98, which is the catalogue everyone reports
from and is labelled `reported`. The dependency that matters is the most-cited argument
this repository did not produce — `E-nagamochi-lower`, cited by 88 of the hundred cases
and carrying the verified lower bound in 83 of them, the difference being the cases this
project’s own certificates have since taken off it: $n = 11$, $n = 12$, and $n = 17$
through $n = 21$. Being cited that heavily is a reason to open an argument, not a reason
to trust it, so it was read here on 2026-08-30; its record carries what was re-derived
and the four things that were not.

Novelty—whose result this is—is a further separate fact.
Its values differ in what they oblige, which is why each is recorded explicitly rather
than inferred from an absence:

| Novelty | Meaning | What it obliges |
| --- | --- | --- |
| `common-knowledge` | Elementary or folklore, like the area and grid bounds; nobody claims it | No citation is owed |
| `previously-published` | A named prior source established it; this entry reports, confirms, or replays it | Must name `source_key`; any public attributable artifact counts—paper, preprint, record table, or repository |
| `apparently-novel` | First established here and, to the best of this project’s knowledge from the archived corpus and the sources reviewed, not previously published | Must carry `source_reviewed`, dating the assessment. A statement about the search performed, never an assertion of priority |
| `confirmed-novel` | Priority independently established | Reserved; no entry carries it yet |

An entry without the field makes no novelty statement: not yet assessed, or the record
declines one, as exp-014 does for the quotient refinements.
Absence never means “not novel”.
`check_evidence_semantics` enforces the two obligations a machine can check.

Every formal conclusion names its object:

| Claim | Verification establishes | It does not establish |
| --- | --- | --- |
| witness feasibility | The supplied placement contains $n$ non-overlapping unit squares | best-known status or optimality |
| upper bound | $s(n) \le u$, normally from a verified feasible witness | a matching lower bound |
| lower bound | $s(n) \ge l$ under the proof’s stated scope | a construction at $l$ |
| exact value | verified upper and lower bounds coincide exactly | uniqueness or rigidity |
| derived structure | the named property, such as an orientation-class count | feasibility unless that is an explicit prerequisite |

Thus a verified feasible placement is a formal upper bound, not a verified record
optimum. The frontier may call the optimum proved only when its verified lower and upper
lanes meet. “Exact” should qualify the object—exact coordinates, predicate, bound, or
proof step. An exact formulation passed to a floating solver still produces a numerical
result.

### Work Units and Records

**Packing exploration.** The complete self-contained project at `packing/`: research
documents, sources, code, tests, plans, and campaign record.
Write the full phrase when this directory is meant.
Bare *exploration* retains the mathematical meaning under
[The Operations](#the-operations).

**Campaign.** The durable, multi-session square-packing research program under one
registry, evidence contract, and generated record.
This campaign lives in `campaign/` and contains bounded search, proof, validation, and
infrastructure questions.
Basin cartography is its current search objective, not the definition of the whole
program.
A campaign can span many series and agent sessions; neither is a synonym for it.

**Series.** One campaign-wide tooling generation and comparability boundary.
Open a new series when an instrument or regime change makes earlier conclusions unsafe
to compare or carry forward.
Each experiment still records its narrower subject, instrument, and provenance, so
sharing a series does not make unlike result shapes comparable.
The open `series-000` predates strict application of this rule; its
[series note](packing/campaign/series/series-000-smoke-and-calibration/README.md#current-scope-and-safe-reading)
states the safe reading, and `think-i08r` owns the persisted-record migration.

**Agent session.** One bounded interval of orchestrated work.
It may produce zero, one, or many experiments.
Most routine sessions need no separate record; `session-NNN` is the versioned recovery
and handoff artifact used when the escalation criteria apply, not a scientific
measurement.

**Workflow phase.** One contiguous interval inside a versioned agent session with one
workflow, one primary focus, one objective, and one clock.
A focus-only change starts another phase with the same workflow; a changed purpose
starts a phase under a different workflow.

**Focus.** The primary quality dimension emphasized during a phase: correctness,
process, insight, or efficiency.
The other principles still constrain and may contribute to the work.
Focus answers *what quality is being privileged*, while workflow answers *what kind of
result the phase promises*.

**Slice.** The smallest time-bounded action inside a phase.
It ends at a concrete evidence checkpoint and may be renewed only by stating the next
bounded question. A slice is not automatically an experiment; source inspection, a
checker repair, or one proof derivation can each be a slice.
A delegated mechanical slice inherits the coordinating phase unless it opens its own
independently tracked session.

**Hypothesis.** One registered claim stated so it could be wrong, with a criterion,
regime, and instrument.
It persists across sessions and series and may be tested by several experiments.
An open question that cannot yet carry a falsifiable criterion is recorded honestly as
such.

**Experiment.** One durable `exp-NNN` artifact recording one preregistered research
round in exactly one series.
It contains the method, typed results, effort, verdict, and links to raw evidence.
An experiment can aggregate several lower-level runs and is not an agent session.

**Round.** The bounded research work recorded by one experiment.
Use *round* for the act or its place in a sequence and *experiment* for the durable
`exp-NNN` record. They are one-to-one in this campaign; neither means one solver
invocation.

**Run.** One invocation or trial of a tool, solver, or proof checker.
Several seeds or conditions can produce several runs inside one experiment.
`runner.py run` is a command name that sequences experiments; it does not change this
definition.

**Result.** One typed observation inside an experiment—a record score, categorical
determination, paired comparison, or condition comparison.
The verdict applies the preregistered rule to the results; it is not another result
shape.

**Ledger.** A generated view over session, agenda, series, hypothesis, experiment, and
effort artifacts. It summarizes authoritative sources and is never edited by hand.

**Exploration report.** One free-form `X-NNN` idea record from which hypotheses may be
mined. Write the full phrase for the artifact.
It is distinct from both the packing exploration directory and the basin-exploration
operation below.

### The objects

**Configuration.** A placement of all $n$ squares: a centre $(x_i, y_i)$ and an angle
$\theta_i \in [0, \pi/2)$ for each, together with a container side $s$. That is $3n + 1$
real coordinates, 34 at $n = 11$. A configuration is *valid* when the interiors are
pairwise disjoint and all squares lie in $[0, s]^2$; touching is valid.

**Cell**—always a *cell of configuration space*: a choice, for each of the $C(n,2)$
pairs, of one candidate separating axis together with an order (which square is on the
low side). A configuration *lies in* a cell when those choices genuinely separate those
pairs in that order.
Fixing the angles and a cell turns the problem into a linear program; that is
[T-2](docs/project/research/research-2026-10-01-s-n-program-chronicle.md#the-cell-decomposition).

**Instance cell**—an $n$ carrying a declared role in the sweep: $n = 10$ positive
control, $n = 11$ target, $n = 12$ open-case calibration, $n = 17$ mechanism-matched
calibration.
A **control cell** is an instance cell whose answer is known before the run,
and a breach of one rejects the round regardless of outcome.

> Three senses collide, and all three appear in this document.
> **Write “cell” for the configuration-space object, “instance cell” for a sweep
> position, and “event cell” for a region of admissible centres—never bare “cell” for
> either of the last two.** In running prose about a round, prefer naming the $n$. The
> three are unrelated objects: one is where the LP is solved, one is what a round is run
> on, and one is where a certificate’s covered mass is constant.

**Basin (point-basin where the distinction matters).** The preimage of one pose returned
by a deterministic quench: the set of configurations the refiner carries to that
numerical endpoint. A point-basin is therefore defined *relative to a specific quench*,
which is why basin identity may not inherit the search’s tuning parameters—a quench that
merged nearby angles would make the word depend on the merge tolerance
([D-020](defects.md)). The current quench gives each terminal pose a reproducible
numerical candidate, but that does not make the terminal set discrete or decide whether
two candidates belong to one connected component.
D-021 bounds error in the scalar side only; it is not a pose- or component-resolution
theorem ([D-039](defects.md)).

**The point-basin exists, but it can be the wrong counted object.** A deterministic
quench returns a pose even when that pose lies on a connected terminal family.
Different neutral coordinates then produce different point-preimages and keys inside one
terminal component. D-034 records why a component census must quotient that family using
independently validated connectivity rather than declare the quench map undefined.

**The ladder.** The proved instances used as controls—`n = 5` and $n = 10$, both
$45^{\circ}$ mechanisms with closed-form optima.
The ladder validates *machinery*: no proved case exercises an irrational oblique angle,
so passing it says nothing about strategy at $n = 11$.

### The weighted-certificate objects

The lower-bound lane has its own vocabulary, and it is narrow in the same way the rest
of this section is. Each term is defined where the conditions themselves are stated, and
[`TUTORIAL.md`](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) develops all
five from first principles.

| Term | Controlled meaning | Where it is defined |
| --- | --- | --- |
| **atom** / **weight** | An exact point of a candidate container $[0, L]^2$, and the nonnegative rational bookkeeping mass assigned to it. An atom has no area, blocks nothing, and is never a packed square | [`fractional.certificate`](packing/src/sqpack/fractional/certificate.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **atomic measure** / **mass** | The rule assigning a region the sum of the weights of the atoms lying in it, boundary atoms included; a region’s *mass* is what that rule returns. *Atomic* because all of it sits at finitely many points rather than spread over the container | [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **direction net** | The finite set of exact square orientations a certificate checks, carried as rational half-angle tangents and reaching $\pi/4$. The strict shrink condition is what lets a nearby net direction stand in for an unchecked orientation, so the net is not a sample | [`fractional.certificate`](packing/src/sqpack/fractional/certificate.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **event cell** | One open region of admissible centres, at one net direction, on which the set of atoms a shrunken square covers is constant. A third sense of *cell*, unrelated to the two under [The objects](#the-objects), and never written bare | [`fractional.sweep`](packing/src/sqpack/fractional/sweep.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **weighted fractional unavoidable-set certificate** | A finite weighted atom set whose total mass is below $n$ (`Condition 2`) but whose mass is at least one in every admissible shrunken square (`Condition 5`); with the symmetry, net and shrink conditions it proves $s(n) \ge L$. Burns’s and Massaccesi’s object; the instances here are this project’s | [`fractional.certificate`](packing/src/sqpack/fractional/certificate.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |

`Condition 1` to `Condition 5` name the five conditions a certificate must satisfy and
are stated in the module above; they are not the confirmation rungs `C0` to `C5`, which
[`epistemics.md`](epistemics.md) owns.

### The operations

**Quench.** Two senses, both in use, and they do not conflict.
As a *map*, in Stillinger and Weber’s sense: the function sending a configuration to the
local optimum a deterministic refinement carries it to.
As a *component*, [`sqpack.research.quench`](packing/src/sqpack/research/quench.py):
this project’s implementation of that map—solve the LP in the current cell, move the
angles, re-solve, until fixed.
Say “the quench map” where the distinction matters.

**Polish.** Refinement *within* the basin a configuration is already in—driving the side
down to the local optimum without changing which local optimum that is.
This is what the quench does, and all it does.

**Exploration**—without a qualifier, the operation of reaching a different basin.
No amount of polish performs it, and nothing currently in the toolkit does it reliably
at $n = 11$. Write **packing exploration** for the project directory and **exploration
report** for an `X-NNN` artifact.

**Proposer** and **refiner**. The two halves of the loop, named separately because the
measurement that matters is which one is failing.
The proposer emits candidate configurations (today: the `sqsearch` annealer); the
refiner is the quench.
Building a better refiner cannot fix a proposer failure.

**Angle class.** A set of squares constrained to share one angle.
Trump’s packing has two classes at $n = 11$: six squares at $0^{\circ}$, five at
$a^{\ast}$. **Class bracketing** is the angle search that optimises over merged classes
by bracketing rather than by gradient, which is what a corner requires; `class_tol` is
the tolerance that decides which angles merge into one class.

**Corner** (equivalently *kink*). A point where the LP optimum as a function of the
angles has distinct one-sided derivatives, so no method assuming a smooth local model
converges to it. Measured at $n = 11$: $0.1747$ and $0.384$ per radian, through two
independent implementations
([T-3](docs/project/research/research-2026-10-01-s-n-program-chronicle.md#the-corner-and-the-method-it-forced)).
Not a synonym for “sharp minimum”—the derivative does not become large, it fails to
exist.

**Rigidity.** A packing that has no non-trivial feasible infinitesimal or local motion
under the declared quotient and container condition.
Contact counts and visual pinning are candidates for this property, not proofs; they
require an active-constraint rank or stronger local certificate.
Exp-013 supplies that stronger certificate for Trump’s packing: every complete
branchwise fixed-side linearized cone is zero, and a finite-branch argument proves local
isolation. It does not quantify the neighborhood or prove global optimality.

**Terminal family** (called a *flat basin* in older campaign prose).
A local-optimal terminal set that is not an isolated point.
Its local dimension is the nullity of the appropriate independent active-constraint
Jacobian after quotienting symmetries and accounting for inequalities and stratum
changes. Raw contact counts cannot supply that rank: contacts may be dependent, one
contact description may encode several scalar conditions, and angles and separating
cells may change along a motion.

At $n = 3$, the exact family with centres $(1/2,1/2)$, $(3/2,1/2)$, and $(t,3/2)$ for
$t \in [1/2,3/2]$ proves that terminal continua occur and that the current endpoint key
splits one connected optimum component.
At $n = 5$, exp-033 proves that the two equal-side rows with different geometric keys
share one exact connected fixed-angle LP optimal face.
Its fixed-side active nullity is one in the interior and zero at the two boundary
strata. Exp-034 proves that face lies in a two-parameter angle-and-slide sheet of
orientation-indexed LP optima.
Exp-035 derives the full active first-order systems at both endpoints and one interior
point; every owner branch admits one exact direction outside that sheet.
Exp-036 proves that displayed direction is not a true Bouligand tangent: both possible
nearby owner axes have strict exact second-order obstructions.
Exp-038 certifies the complete branchwise linearization inventory: endpoint quotients
have eight rays, interior quotients have six, and both owner branches coincide.
Transverse and mixed nonlinear realization remains unclassified.
This is not a local-isolation theorem, a proof of a five-dimensional family, or a
classification of the complete nonsmooth stationary component ([D-034](defects.md),
[D-041](defects.md)).

**This distinction should have existed from the first day.** “Rigidity” was treated as
an informal visual property of the target while the census silently assumed every
terminal was isolated.
The exact $n = 3$ control falsifies that assumption directly.
That is a documentation failure before it is a code one, and it is why
[D-034](defects.md) was found by reading a census output rather than by reading the
plan.

### The measurements

**Gap.** Always `best_side − standing_best`, in units of the container side, and always
signed. A *negative* gap from a numerical method is solver noise, never a discovery.

**Standing best.** The best side ever published for that $n$, read from
[`frontier/`](packing/frontier/README.md)—an upper bound, and for the open cases not
known to be optimal.
Distinct from the **analytic optimum**, which exists only where the case is proved.
At $n = 5$ and $n = 10$ they coincide; at $n = 11$ the standing best is Trump’s
construction and the optimum is unknown.

**House best packing**, or *house best* for short (“the house best packing at 204”, “the
house best at 204”). Either form names the packing this project chooses to stand for a
count. Both upper lanes of the case record hold its certificate, its witness is
`packing/witnesses/known-best/n-NNN.yaml`, and the case page, the atlas and every
picture published as the count’s packing show it, regularized where a view improves on
it. By the import runbook’s
[house rule](packing/campaign/result-import.md#the-house-rule), the pass that validates
a smaller packing adopts it, whoever found it, so the house best packing is the smallest
validated packing. The one exception is a count staged in
`select_houses.PENDING_ADOPTION`, where a smaller validated packing waits for one of the
three `STAGING_REASONS`: the pass’s next pull request, regularization runs over the item
cap, or no writer yet for its algebraic side.
On 20 October 2026 nineteen counts are staged, all for want of a writer, 204 among them.
The house best packing also trails the standing best wherever a smaller reported packing
has no certificate through stage 4 yet.
In code and record keys the term is spelled *house*: `devtools.select_houses` derives
each count’s house best packing from the register, `devtools.upper_bound_houses`
rebuilds its witness from the retained certificate, `devtools.adopt_houses` writes it
into the case record, and `select_houses.PENDING_ADOPTION` names each staged count with
the bead that adopts it.
Elsewhere *house* has the same modifier sense of “the project’s own”: the house renderer
(`sqpack.render`) draws every witness.
A **house drawing** is that renderer’s picture of the house best packing as published;
the count’s **default picture** is its regularized view where the
[regularization policy](docs/project/policies/regularization-policy.md#12-the-default-picture)
draws one, and the house drawing everywhere else, turned into its canonical pose by
[flip regularization](docs/project/policies/regularization-policy.md#13-flip-regularization).
The regularization policy’s contact-shading *house rule* (gap $2 \times 10^{-6}$, beside
the workbench’s stage rule) belongs to that renderer and is unrelated to the adoption
rule.

**Polish failure** and **exploration failure.** The decomposition of a gap, and the
campaign’s central diagnostic.
A **polish failure** is a gap that the declared refiner closes, as $n = 10$ was, from
$4.19 \times 10^{-4}$ to $1.33 \times 10^{-15}$. An **exploration-or-model failure** is
a gap that remains after that local procedure, as the tested $n = 11$ starts did, from
$8.85 \times 10^{-2}$ to $6.29 \times 10^{-2}$. Neither numerical behavior proves a
terminal-component relation.
“Right basin” and “wrong basin” require the component evidence tracked by H-021 through
H-023.

**`reached_basin`.** A recorded outcome meaning `best_side − standing_best < 1e-4`. It
is a **numerical proxy** for “found the right combinatorial class”, not evidence of
it—establishing the class means comparing contact graphs.
A round claiming `reached_basin` must say which it means.

**Pair-test.** The budget currency: one evaluation of one pair of squares for overlap.
Machine-independent, unlike wall clock or moves, which is why proposer comparisons are
denominated in it. Tiers S/M/L are $10^9$/`1e11`/`1e13`.

**Assurance.** What the evidence may conclude: reported, numerically checked, or
verified. Assurance is separate from method, actual precision, tolerance, and origin.
The full contract is under
[Assurance, Methods, and Claims](#assurance-methods-and-claims).
**`beat_record: true` requires verified assurance.** A floating LP endpoint is
numerically checked and remains subject to the $10^{-11}$ side floor in
[D-021](defects.md).

### Not used here

Two coinages appear in side work and are deliberately **not** adopted, because the
project already has clearer words for both.

- **“polish gap” / “exploration gap.”** Write **polish failure** and **exploration-or-
  model failure** for the scoped procedure outcome.
  Reserve *right basin* / *wrong basin* for a state supported by a declared
  terminal-component relation.
  A gap is a number; whether it is polish or exploration is a *conclusion about* that
  number, and the two-word compound hides the inference.
  Neither compound occurs anywhere in this directory and neither should start.
- **“the quench” for a fixed-angle solve.** A quench includes its angle half.
  See
  [A cell is not a basin](docs/project/research/research-2026-10-01-s-n-program-chronicle.md#a-cell-is-not-a-basin-and-this-trap-has-been-walked-into)—the
  conflation cost a correct finding ([D-029](defects.md)).

### The deliverables, and what each one currently is

These four words name the cartography strategy’s intended outputs.
Two now have code behind them and two do not, and neither pair has yet produced the
object the word promises.
[What Is Built](docs/project/research/research-2026-10-01-s-n-program-chronicle.md#what-is-built)
is the component-level view.

**Atlas.** The deduplicated store of known basins for an $n$, keyed by canonical basin
identity. The stated deliverable of the cartography strategy.
*Code exists; it stores endpoint keys, which are not certified terminal components.* The
atlas is also the flagship cross-focus instrument: Insight specifies views that could
expose mathematical structure—symmetry orbits, terminal components, contact types,
transitions, continuation across $n$, proposer-conditioned frequency with uncertainty;
Efficiency makes those views responsive and reproducible; Process owns the event and
provenance contract; and Correctness decides which relations are observed, inferred, or
certified.
A visual embedding is never evidence by itself that two basins are adjacent or
that a sampled cluster is a connected component.

**Census.** An enumeration of the basins at one $n$, run to saturation.
*Code exists; saturation is unreachable while the thing being counted is undefined.*

**Descriptors.** Structural coordinates of a packing—contact counts, angle classes,
symmetry—used to steer search toward diversity rather than toward loss.
*Unbuilt, and every steering strategy waits on them.*

**Meter.** The instrument that counts pair-tests, so two proposers can be compared at
equal budget.
*The stock annealer’s search paths are metered; pair-budget enforcement and
campaign-wide stage receipts are unbuilt, so no two proposers have been compared at
equal budget.*

### Identifiers and Control Records

Round and series are defined once under
[Work Units and Records](#work-units-and-records).
Under the current experiment contract, every round tests exactly one registered
hypothesis. The field remains an array for format compatibility; one verdict is never
applied to several claims.

**Agenda.** A mutable priority queue of cells (`BC-001`, …) ordering upcoming work by
dependency and readiness, rendered into the ledger.
It is a coordination artifact, not a second hypothesis registry and not a scheduler.

**Block commitment (`BC`).** One bounded question or deliverable in an agenda, with
entry and exit conditions, an effort estimate, dependencies, and an accountable bead.
Its `hypotheses` field links the scientific questions it serves.
A planning or tool commitment can produce no experiment; a research commitment may
produce several, each with its own registered claim.
Completing a BC settles its declared scope, not the whole H-item or agenda.

**Program and parallel group.** Labels on BC items.
A program groups a continuing research direction; a parallel group identifies work that
can have a separate owner.
A strategic lane is such an assignment, not a new record type.
Actual capacity, dependencies, and shared writes determine which groups run together.

**Planning block.** A W10 commitment that assesses the current questions and selects
future work.
A linked tbd plan retains rationale and alternatives; the H-items and agenda
receive its operational decisions before it closes.
Sessions then record how that work actually ran.

**Defect.** One record in [`defects.yaml`](packing/defects.yaml)—what went wrong, what
caught it, and what now stops it recurring—rendered to [`defects.md`](defects.md).

**Bead.** One tracked work item (`think-xxxx`) in the `tbd` queue; every open defect
carries one.

**Soundness perimeter.** The rule that every component emitting a configuration is
checked by `sqpack` through code it does not share, enforced by
`devtools.check_soundness_perimeter`. A component joins it in the same change that
introduces it—not doing so is how [D-014](defects.md) was possible.

## Why Exactness Is Not Optional

Disjoint *interiors* means touching is legal, and record packings touch a great deal.
In Trump’s packing 14 of the 55 pairs are separated by exactly zero, and 20 corner
coordinates lie exactly on the container boundary.

Floating-point evaluation can certify a strict inequality when a sound error bound stays
away from zero. It cannot infer that an unrecognised near-contact is exactly equal to
zero merely because a computed residual is small.
A tolerance-based f64 verifier therefore needs a tolerance to accept Trump’s rounded
algebraic contacts, and that tolerance is a blind spot that also accepts overlaps
smaller than itself; setting it to zero rejects this true packing instead.
Both failure modes are demonstrated by
[`cases.trump11.verifier_limits`](packing/cases/trump11/verifier_limits.py).

The fix is representational rather than numerical: express the configuration in the real
algebraic number field it actually lives in, where equality is decidable.
That is what the exact `sqpack` path does.
A rigorous outward-rounded interval certificate can also be formal; a finite point
evaluation cannot. This is why the campaign permits `beat_record: true` only under
verified assurance.

This is not an abstract concern.
The same failure reappeared *inside the refiner* eight rounds later: an LP solver at its
default tolerance returned a packing violating its own separation constraint, and so a
side below Trump’s ([D-014](defects.md), critical, caught by the pre-registered rule
that beating the record means you have a bug).

## Verification Capability Ladder

The [verification tooling overview](docs/project/guides/verification-tooling.md) maps
feasible witnesses, point and threshold certificates, adaptive parent cores, rectangle
densities, and mixed covers to their actual checkers and remaining gaps.
Native point and threshold gates have complete distinct coverage methods.
The native rectangle prototype passes a complete analytic control; existing retained
rectangle-bound replays still use Tokoharu’s checker, with independent exact premises
and input binding. Complete native coverage of a retained external rectangle certificate
remains open under
[W7 / think-bmf3](docs/project/specs/active/plan-2026-09-29-native-rectangle-verification.md).
The overview also separates the newer zero-margin mixed covers and modified n50 bundle
from those formats, and distinguishes full replay, partial samples, receipt audits and
formal-kernel evidence.

| Capability | Current state | Boundary |
| --- | --- | --- |
| Inspect or render a supported witness | built and sound | Makes no assurance claim |
| Check decimal geometry with binary64 or multiprecision | built, numerical only | Requires actual precision and tolerance; output is always numerically checked |
| Verify rational witness geometry | built and sound | Proves feasibility and an upper bound, not optimality |
| Verify algebraic-number-field geometry | built and sound for accepted metadata | Constructor proves irreducibility and one isolated real root; caller must still supply the correct field and geometry |
| Import center-angle, center-basis, or corner data | built at `Witness/v2` | A source-specific adapter must resolve the source’s units and coordinate convention without guessing |
| Robustify a suitable decimal center-angle pose | built | May require an explicit side increase and certifies the new rational pose only |
| Certify existence around a well-posed contact solution | generic library components built; arbitrary-`Witness/v2` CLI unexposed | Needs outward-rounded boxes and a well-posed contact system; not guaranteed to succeed or to reach the reported value |
| Infer the correct contact model from arbitrary serialized geometry | mathematically contingent | Ambiguous near-contacts and underdetermined models must remain explicit failures |
| Prove global optimality from a feasible witness | separate mathematics | Requires a matching verified lower bound; no generic witness conversion supplies it |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
