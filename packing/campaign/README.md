# The `s(n)` Research Campaign: W6 Runbook

This runbook defines the
[experiment loop](../../.agents/skills/experiment-loop/SKILL.md) for the durable
square-packing research program.
It owns W6, `research-loop`: the contract every experiment round runs under—the
question, metric vector, accept rule, and budget.
The [synopsis](../../operating-rules.md#workflow-entry-contracts) owns the ten workflow
entry points and the distinction among campaign, series, session, experiment, round, and
run. This runbook is frozen while rounds are running; see
[what a runner may not do](#what-a-runner-may-not-do).

The [research loop logbook](research-loop-logbook/README.md) gives each bounded
user-level run a reader-first synopsis.
Experiment artifacts remain the authoritative positive and negative scientific result
record, agent sessions retain phase history, and `defects.yaml` remains the separate
toolchain-defect log.
The logbook also separates new round results from prior retained results used by the
run; neither category implies the separate novelty assessment owned by
`frontier/evidence.yaml`.

## The Current Search Objective

**What is the structure of the $s(n)$ landscape—how many basins exist, how rare is the
record basin, and which proposers reach which basin—with records as corollaries rather
than the objective?**

This is the
[search-philosophy report’s](../../docs/project/research/research-2026-08-23-search-philosophy-and-landscape-cartography.md)
framing for the current search lane: **the map is the deliverable.** The campaign itself
is broader: it also contains exact proof, validation, local-geometry, construction, and
infrastructure questions under the same registry and evidence contract.
Its original search question—which strategies reach the standing best—is the special
case that asks about one basin only, and it remains a sub-question rather than the
search goal.

Note what this does *not* say.
It does not say “beat Trump’s 1979 packing”.
That record has stood for 47 years against purpose-built programs, and a campaign whose
only success condition is breaking it would record nothing for weeks.
The answerable question is about the *methods*: which of them recover a known optimum,
how much budget that costs, and where they land when they fail.
The
[research program](../../docs/project/research/research-2026-08-22-packing-11-unit-squares.md#a-research-program)
identifies this as an unanswered question: the modern evolutionary-search stack has not
been aimed at squares-in-squares, and “success would be informative; failure would be
more informative”.

## Subject and the Instance Axis

The **subject** records the instrument, assurance, method, actual precision, tolerance,
and arithmetic regime.
Never extrapolate from a numerical result to a formal claim, or from one numerical
regime to another.

The **instance axis is $n$**, and the standing cells have different jobs:

| $n$ | role | standing best | why this cell |
| --- | --- | --- | --- |
| 10 | **positive control** (machinery only) | $3 + 1/\sqrt{2} = 3.70710678\ldots$, proved | Known answer, and *not* the grid. But its mechanism is a 45° tilt, so passing it proves the machinery and says nothing about finding an oblique record—see the caveat below. |
| 11 | **target** | `3.87708359002281…`, Trump 1979 | The smallest open case and a degree-8 side construction; exp-013 proves qualitative local isolation, and BC-199 supplies a positive radius in the retained fixed-side chart. Global optimality remains open. |
| 12 | **open-case calibration** | $4$, the trivial grid | The 4×4 grid is the standing best, not a proved optimum. A numerically lower side would be a candidate and must enter formal promotion before it changes the verified frontier. |
| 16 | **proved not-below control** | $4$, proved | A reported side below $4$ is known to be invalid. |
| 17 | **mechanism-matched calibration** | $4.67553009360455$, Bidwell 1998, still open | The nearest case whose record uses genuinely *oblique* structure—the primary SVG records $0^\circ$, $+39.80496^\circ$, and $-36.62379^\circ$, so two unequal non-trivial orientations against a grid frame. The only cell here that speaks to record-*finding* rather than machinery. |

**The proved ladder cells calibrate machinery, not strategy.** Both proved cases are
45°-tilt mechanisms, symmetric and reachable by blind search; $n = 11$ needs an oblique
core at $\approx 40.182^\circ$, a mechanism **no proved case exercises**. An engine can
ace $n = 5$ and $n = 10$ and remain structurally blind to what the target demands.

That is why $n = 17$ joins the standing sweep rather than waiting: it is cheap to carry,
and rediscovering an oblique record is the only calibration that speaks to
record-finding. The other two mechanism-matched targets—`n = 11` at inflated $\delta$,
and basin-entry tests—are registered separately.

Standing bests are read from [`../frontier/`](../frontier/README.md)—`n-010.md`,
`n-011.md`, `n-012.md`, `n-016.md`, and `n-017.md`—never retyped into a round.
The frontier artifacts are the campaign’s source of truth for what is already known, and
a round that moved the frontier would edit one file.

## Who Owns a Hypothesis

A hypothesis can exist in three forms—prose in the
[standing review’s register](../../docs/project/reviews/review-2026-08-23-toolkit-docs-and-first-experiments.md#the-hypothesis-register),
a codified artifact under `hypotheses/`, and a bead.
One rule settles which is true:

> **Once codified, the registry artifact is canonical.** The review’s register entry
> becomes historical. Beads track build work, never scientific claims.

So a claim’s criterion, required assurance, kill condition, and status are read from the
artifact and nowhere else; a bead may say “build the instrument for H-002” but never
“H-002 is confirmed”.
All fifteen entries from the standing review are now codified.
Later IDs carry campaign-native claims and explicit open questions.

## The Bounded Research Cycle

The campaign keeps a broad portfolio, while one W6 round addresses one narrow registered
question at a time. Other workflows use the same discipline but leave different
artifacts; their contracts live in the synopsis rather than in this experiment runbook.
This distinction protects both creativity and completion: ideas are cheap to capture,
but only a preregistered slice may consume the current clock.
Routine work declares `research-loop`, its objective, expected artifact, and focused
check where the round is already tracked.
An escalated session phase also declares one primary focus from the packing program’s
[four operating focuses](../../README.md#operating-principles).
A material focus change starts a new phase even when the workflow remains W6; a brief
change of emphasis does not.
The other three principles continue to constrain and contribute to the work.

The protocol is agent-neutral.
Its authoritative state is the repository: the hypothesis and idea board say what may be
tried, `tbd` owns dependencies and tracked work, the active launch agenda freezes the
executable portfolio when bead state is under reconciliation, and experiments, defects,
commits, and bead notes preserve what happened.
An [agent-session artifact](agent-sessions/README.md) records what the session is
trying, when it stops, and its outer-loop recovery state only when the escalation
criteria apply. Conversation history, a native goal, and a watchdog are useful
controllers, but none is the only copy of a decision or result.

### Supervision Defaults for Escalated Sessions

These clocks are defaults for long autonomous supervision, not requirements for a
routine round or mathematical accept rules.
An active agent-session artifact records one absolute start and deadline bounded by its
wall budget; a new phase cannot reset them.
Ordinary phases end before the finalization reserve, and one explicitly designated final
phase may use that reserve for reconciliation.
Choose a cadence proportional to command cost, recovery cost, and uncertainty before the
work starts. A checkpoint may change later supervision cadence prospectively when
retained evidence shows the original cadence is unsuitable; it may never change a
round’s hypothesis, criterion, regime, or scientific budget after seeing the result.
A long numerical or proof computation keeps its separately preregistered round timebox,
while the agent still checkpoints its supervision work on this cadence.
An escalated active phase records its expected output, validation command, stopping
condition, fallback, start, and deadline.
Outcome and evidence are recorded only when it closes.

| Clock | Default | Required outcome at the boundary |
| --- | ---: | --- |
| Orientation | 10 minutes | Confirm the workflow, question, owning artifact, focused check, and the fuller session fields when escalation applies |
| Evidence checkpoint | 20 minutes | Produce a passing check, minimized failure, retained measurement, source-bound derivation, or explicit blocked result; prose about continued investigation is not evidence |
| Active slice | Up to 30 minutes | Integrate a coherent checkpoint, or stop and preserve the partial work with its exact limitation; continuation requires a newly stated slice and clock |
| Finalization reserve | 15 minutes | Stop new work before the session deadline; reconcile artifacts, defects, beads, generated views, commits, pushes, and the next action |
| Research command | Declared per hypothesis | Terminate or return at its own wall-clock bound and retain its stopping reason and resumable state |

For multi-hour work, state the bounded slice plan through the next integration
checkpoint before acting.
Unless the user declares another cadence, place that checkpoint within about four hours.
Thirty minutes is the maximum allocation before an inventory, not the default duration.
Close a 5-, 10-, 15-, 20-, or 25-minute slice when its bounded output is complete; never
pad it to fill the clock.
Allocate another slice only after checking progress, dependency state, information
value, and the remaining finalization reserve.
At every slice boundary, compare measured command, coordinator, and delegation time with
the estimates, finalization start, and session deadline.
Shorten, split, reorder, or defer only future slices; never move a declared deadline or
alter a frozen scientific contract after seeing results.

A durable handoff must leave a coherent checkpoint.
Commit coherent work; when interruption makes that impossible, preserve the partial
state with its reproducer, limitation, and next decision in the owning bead or escalated
session record. Raw results that already answer a preregistered question are committed
even when the answer is negative or invalid.

### One Slice

1. **Select.** Re-screen the portfolio and choose the highest-information ready action,
   not merely the most recent idea.
2. **Declare.** Confirm the workflow, question, promised artifact, narrow validation,
   and scientific budget before acting.
   Add focus, outer clock, stopping condition, and fallback when the session escalation
   criteria apply.
3. **Execute.** Take the smallest action that can answer the question.
   Use available sub-agents or delegates for independent read-only or disjoint-write
   work under the same clock.
   The delegation inherits the coordinating phase unless it opens its own independently
   tracked session. One coordinator owns shared records, integration, commits, and
   external updates.
4. **Checkpoint.** At the declared evidence checkpoint, preserve concrete evidence.
   A result may be positive, negative, invalid, or blocked; each advances the record if
   its evidence is replayable.
5. **Stop or renew.** At the declared slice boundary, integrate, preserve, or abandon
   the slice. Compare measured elapsed time with the remaining plan and finalization
   reserve before selecting the next slice.
   Never extend it merely because the answer feels close.
   A successor slice must state what new fact makes another bounded attempt worthwhile.
6. **Record once.** Route an idea to the idea board or a new `H-NNN`, a measurement to
   raw data and `exp-NNN`, an implementation task to its bead and owning workflow, and
   an actual error to `defects.yaml` with its detector and regression.
7. **Commit and re-screen.** Regenerate owned views, run the narrowest sufficient gate,
   commit and push the checkpoint, then choose again from the now-current queue.

Use [W10 planning](review-planning-oversight.md#one-planning-block) at launch and when a
checkpoint needs mathematical reassessment or a changed allocation.
Distill its assessment into H-items, agenda commitments, and beads before dispatching
the next parallel work.
At a terminal agenda boundary, W10 also classifies every block, assigns dispositions and
follow-up beads, and reviews the reader-facing documents.
The operator may confirm or revise that ranking; when no operator is available, the
recorded fallback keeps an autonomous mandate moving without inventing a new criterion.
The W10 runbook owns both the planning process and the additional terminal closeout.

New tangents do not disappear and do not hijack the clock.
Record one as a bead, defect, exploration report, hypothesis, or open question according
to what it is; pursue it immediately only when it falsifies the active slice’s premise
or outranks the queue under an explicit re-screen.

### Workflow Checkpoints

Long-lived tests, controls, and research runs retain detailed timing evidence under
[OR-14](../../operating-rules.md#or-14-a-development-cycle-is-never-artificially-slow),
including failed and interrupted work.
Link the machine-readable receipts and readable summary from the owning experiment or
session; phase elapsed time alone is insufficient.
The
[validation efficiency and checkpoints plan](../../docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
owns the current W5 validation work.
Its engineering acceptance criteria do not replace a scientific round’s frozen
criterion.

At a slice boundary, either renew W6 under a newly stated question or close the phase.
A renewal closes the old phase and opens another with a changed objective, a new clock,
and the new evidence that earns another slice; workflow and focus may stay the same.
Close the active phase before changing purpose or material focus.
Record status, evidence, stop reason, and next action in the agent-session artifact when
one exists; otherwise use the experiment and owning bead without creating a duplicate
record.
A promoted, novel, disputed, or otherwise high-risk claim receives an independent
W2 audit. A routine guarded result whose preregistered criterion and independent replay
already decide its claim may proceed directly to W3 or another W6 slice.
Generating a successor hypothesis enters W3; reviewing a process failure enters W4;
optimizing a measured bottleneck enters W5; and building or repairing a reusable
packing-pipeline capability enters W7. A W6 phase may prepare an instrument specific to
its registered round, but measurement begins only after the hypothesis, criterion,
budget, and instrument are ready and frozen.
A missing cross-round capability or a material change to a shared trust boundary stops
W6 and hands off to W7, then W2 when independent review is required.
Systematic repair of a confirmed defect backlog enters [W9](remediation-pass.md).
Mathematical portfolio assessment, reprioritization, and terminal reconciliation enter
[W10](review-planning-oversight.md); W10 does not execute the successors it selects.

A user request may cause the same transition immediately, but it does not erase the
phase already performed.
The ordered phase history is the account of what the session actually did.

### Supervisors and Watchdogs

A supervisor and its default cadence are optional; the registered round contract is not.
When available, use a native long-running goal to maintain the session objective and a
periodic watchdog to inspect repository evidence.
The watchdog checks elapsed wall time, the latest experiment or commit, the active bead,
and the agent-session next action.
At the declared evidence checkpoint it requests concrete evidence; at the declared slice
boundary it requires the current slice to stop or be restated.
It never changes a hypothesis, criterion, threshold, or mathematical verdict.

An agent without native goal or watchdog support uses bounded command execution and the
smallest retained state needed for recovery.
A human, cron job, CI task, or small shell/Python supervisor may poll the same durable
state. This makes the safety property portable: replacing Codex with Claude, another
coding agent, or a human changes the driver, not the research contract.

## Campaign Agendas

A hypothesis registry is deliberately broad, while one agent session is deliberately
narrow.
A campaign agenda is the small coordination layer between them: an ordered set of
bounded commitments that can be reprioritized at a checkpoint or divided among agents
without changing a scientific claim.

Agenda items distinguish three purposes:

- `tool_validation` tests whether this repository emits, retains, replays, and checks
  the evidence it says it does;
- `measurement_validation` tests whether the counted object or estimator agrees with
  mathematical ground truth; and
- `research` asks about the packing landscape itself and remains blocked until its
  validation dependencies pass.

The agenda frontmatter is a lightweight soft schema, not an executable scheduler.
It stores stable commitment IDs, priorities, budgets, prerequisites, beads, and promised
evidence; the body carries the rationale.
Hypotheses still own criteria, experiment artifacts still own measurements, `tbd` still
owns work dependencies, and the active session still owns the clock.
`packing-campaign` does not consume an agenda.

Each research commitment links its actual H-items.
An instrument, review, or planning commitment may name its consumers’ H-items, but needs
no artificial hypothesis of its own.
Use `program` to group related work and `parallel_group` to identify separable
assignments; these are views over commitments, not additional work hierarchies.
One BC may span sessions and several experiments, but each experiment still tests one
registered claim. A bead owns the work and its delegates; it does not own the verdict.

Assign research IDs sequentially, checking the integrated record and known parallel PRs
first. Publish actual assignments in the owning agenda and integrated PR. The current
[allocation table](agendas/agenda-024-post-381-24h-portfolio.md#parallel-id-allocation)
distinguishes published records, pending transports and the next sequential IDs.
Follow [the ID rules](../../conventions.md#1-identity): preserve historical gaps and
avoid speculative reservations.
ID assignment does not grant write access to shared registries or permission to launch
research.

A [planning block](review-planning-oversight.md#one-planning-block) may link a tbd plan
for the mathematical assessment and alternatives.
Its exit is the updated queue here, not an instruction to maintain another schedule in
the plan. Use the existing fields; add a schema field only when a named consumer needs
it.

Update an agenda only at a checkpoint.
A completed item means its bounded question has a retained answer, not that a basin map
or hypothesis is complete.
For terminal agendas from agenda-015 onward, each item also records the smallest honest
outcome class and an actionable disposition.
The agenda closeout records grouped file changes, exact validation, decisions for
README, SYNOPSIS, TUTORIAL, conventions, and development, plus the ranked successor
candidates and operator input.
Partial work, refused work, and unopened work remain distinct from a completed negative
search. The generated ledger shows agenda states alongside experiments so the next agent
does not need conversation history to find the next ready commitment.

## Assurance and Method

Every experiment records assurance separately from the method and arithmetic that
produced it.

| Assurance | What it means | May claim |
| --- | --- | --- |
| `numerically-checked` | A finite computation under the recorded method, precision, rounding, and tolerance | The scoped numerical outcome and a candidate for further work |
| `verified` | An exact check, rigorous certificate, or complete proof with discharged preconditions | The scoped formal conclusion; `beat_record: true` only when a verified feasible witness beats the comparator |

Source reports live in the frontier’s `reported` lane rather than experiment assurance.
Methods include `numerical-f64`, `numerical-multiprecision`, `interval-certified`,
`exact-algebraic`, and the proof methods defined in the synopsis.
A result records the precision actually used; neither a multiprecision library nor a
small tolerance makes a calculation verified.

**Polish is an operation, not an assurance class.** For fixed angles and a fixed
separating-axis assignment, minimizing $s$ is a linear program, so the quench can
produce an endpoint candidate at the floating-point solver’s recorded precision.
Exact value and terminal-component identity require separate evidence.
That is what turns “where the annealer stopped” into “which cell this is”—the difference
between a tolerance-dependent artifact of the cooling schedule and a discrete, nameable,
exactly-valued object.
Basin identity, the census, the atlas and every descriptor depend on it, which is why it
is the registry’s top priority and not yet built.

The assurance boundary is mathematical, not administrative.
A record packing has pairs touching at *exactly* zero separation—14 of the 55 pairs in
Trump’s—and no floating-point check can decide those: a tolerance loose enough to accept
true contact is loose enough to accept a small overlap.
That is the reason `sqpack` exists, and it is why `beat_record: true` requires
`assurance: verified`.

## The Metric Vector

Every round records the universal fields below.
Terminal experiment artifacts use the fields admitted by `Experiment/v2`; portfolio gate
packets carry the additional portfolio and host accounting needed to coordinate several
methods.

| Field | Role | Required content |
| --- | --- | --- |
| subject and instance | identity | instrument, method, arithmetic or proof regime, precision when applicable, and the scoped $n$ or theorem object |
| preregistered criterion | decision | exact accept and kill rules frozen before measurement or proof work |
| `outcome` | outcome | `determination`, assurance, claim boundary, and links to the evidence that supports it |
| guards and mutations | guard | every required control, including failures and refusals rather than only passing receipts |
| effort | cost | terminal experiment: `timebox`, `wall_seconds`, `agent_minutes`, `pair_tests`, and `stopped_by` as applicable; gate packet: `active_portfolio_minutes`, aggregate `agent_minutes`, and actual command wall and CPU time |
| artifacts and continuation | handoff | Git revision and repository-relative paths, open obligations, and `resume_from` or `reopen_when` when work remains; checksums only at a named trust boundary under OR-16 |

The following search-proposer vector applies only to numerical pose-search rounds.
Fractional, theorem, exact-certificate, and review rounds use their own registered
criteria and method-specific controls.

| Metric | Role | Source |
| --- | --- | --- |
| `best_side` | **outcome** | smallest numerically accepted or formally verified side found, with assurance carried by the subject |
| `outcome` | **outcome** | `determination`: generic `criterion_met` / `criterion_missed`, or the search-specific `beat_record`, `reached_basin`, `near_miss`, `no_progress`, `invalid` |
| `pair_tests` | cost | **the budget currency**; tiers S/M/L = `1e9`/`1e11`/`1e13`. Machine-independent, unlike wall clock |
| `moves`, `seconds` | cost | engine summary; reported alongside as a courtesy |
| `overlap` | **guard** | numerical penetration depth under the declared screen arithmetic; a non-zero value invalidates the run but zero does not make it formal |
| `selftest_passed` | **guard** | `sqsearch --selftest` before any run is recorded |
| control cells | **guard** | $n=10$ must land within `1e-2`; proved $n=16$ must not go below $4$ |
| `restarts`, `accepted`, `moves_per_sec` | mechanism | engine summary |
| spread of `best_side` across seeds | mechanism | five seeds per cell, always |

`reached_basin` means `best_side − standing_best < 1e-4`. That is a **numerical proxy**
for “found the right combinatorial class”, not a proof of it; confirming the class needs
a separately scoped structural check or formal certificate.
Rounds that claim `reached_basin` should say which they mean.

### Guided Pose-Search Extension

A numerical pose-search round that compares ordinary stickiness or graded structural
guidance adds the vector below.
This extension does not apply to unrelated numerical search rounds and does not change
the universal fields above.

| Metric | Role | Required content |
| --- | --- | --- |
| guidance identity | identity | a requested-guidance record (`GuidanceTarget/v1` content hash, information tier and the requested application configuration) beside the canonical effective receipt; an unguided arm records no target, and a zero-strength arm’s canonical receipt equals the unguided one |
| valid block outcome | **outcome** | valid successes and block-best valid side and comparator gap for each predeclared seed block |
| exact execution controls | **guard** | independent geometry validity, finiteness, deterministic replay, and the zero-strength canonical-receipt, un-normalized and small-strength controls; X-035 trajectory budgets do not apply, because a Search trial runs through Pack and keeps no trajectory |
| guidance work | cost | the enforced Search budget (physics steps, proposal attempts, repair iterations) and charged pair-level work (pair candidates, guidance-force evaluations, repair pair tests); CPU time, from Node only, and wall time are operational context |
| target recovery | mechanism | component recovery, contact precision and recall, false contacts and oriented-face recovery, alongside contacts and gaps; kinetic metrics only once Search retains a Pack trajectory |
| paired spread | spread | paired differences over interleaved seed blocks, reported but not deciding, with calibration and held-out cells reported separately |

Target-recovery metrics explain how a guided run behaved; they do not decide search
quality. A guided arm can satisfy the search-proposer accept rule only through an
improvement in the preregistered valid-side outcome at equal work, with every guard
passing. Recovering more true contacts or oriented faces without that improvement is a
mechanism result, not an accepted search strategy.

The rule below names `sqsearch`’s currency and controls, so a guided round needs three
substitutions, planned in the annealing plan’s
[registration defaults](../../docs/project/specs/active/plan-2026-09-11-annealing-as-a-search.md#planned-registration-defaults)
and frozen or revised by `think-gdkd` before the first measured round.
The budget currency is the enforced Search budget with guidance work charged, not
`pair_tests`, which the workbench kernel does not count: the lighter arm of a comparison
runs compensation slots from reserved seeds, a realized work ratio outside the declared
band invalidates the comparison, and an invalid held-out comparison makes its stage
invalid. Clause 1 decides on held-out cells with seed blocks in place of seeds, against
every deciding comparator; paired block differences are reported only.
Clauses 3 and 4 become the shared validity contract with its Python re-check and fixture
tests, a declared positive control, the proved $n = 16$ not-below control, and rejected
invalid fixtures. No guided-versus-unguided comparison is admissible until that currency
is declared.

## The Search-Proposer Accept Rule

This rule applies when a round compares numerical packing proposers.
It is written before the first measurement and does not change while the round is
running. A candidate strategy is **accepted** when all of:

1. **Outcome.** Its median `best_side` across ≥5 seeds is below the control’s median,
   and the two seed ranges do not overlap—or it reaches `reached_basin` on a cell where
   the control does not.
2. **Evidence.** Five seeds per cell minimum, median and min–max range both reported.
   Overlapping ranges mean *no detectable effect*, never “a small win”.
3. **Numerical guard.** Every reported configuration has `overlap == 0` under the
   declared screen arithmetic, and the engine selftest passed in the same invocation.
   This decides whether the numerical round is usable; it does not verify feasibility.
4. **Guards.** The $n=10$ positive control lands within `1e-2`; the proved $n=16$
   not-below control never reports a side under $4$; every stored pose passes an
   independent geometry check; and deliberately invalid fixtures are rejected in the
   same instrument build.
   $n=12$ is an open research case, not a negative control: a valid side below $4$ would
   require exact promotion, not automatic rejection.
5. **Carrying cost.** The complexity is worth carrying, with the judgement recorded as
   one sentence in `verdict.reason`.

Clauses 1–4 are arithmetic.
Clause 5 is not, and an unattended runner may apply it only in the conservative
direction: it may decline a marginal win and must not accept one.

**Equal budget or no comparison.** Two proposers compared at different budgets have not
been compared. The currency is **pair-tests**, not wall clock and not moves: it is
machine-independent and comparable across proposers whose move semantics differ, which
matters as soon as δ-continuation and archive-based search sit beside annealing.
`sqsearch` now emits exact search-path `pair_tests` on every ordinary chain, basin-entry
trial, and summary. The count is one `pair_depth` evaluation of one unordered square
pair: one full scan per restart, both local scans per move, and one final
retained-configuration scan.
It excludes the basin-entry command’s one-time seed diagnostic and independent
verification work, which are setup and verifier receipts, not proposer budget.
Budget enforcement, campaign adapters, and cross-proposer comparisons are still
move-denominated, so no equal-pair-budget comparison is yet admissible.

## Budget and Stop Conditions

The pair-test tiers below govern search-proposer rounds.
Other round types use the method-specific budget frozen in their registered criterion.
Their terminal experiment artifacts use the schema-permitted effort fields above, while
portfolio gate packets record active-portfolio and CPU accounting separately.

| Budget | Value |
| --- | --- |
| Search-proposer round | target tier S = `1e9` pair-tests; tier M = `1e11`; tier L = `1e13`. Until pair-test enforcement is implemented, the runner’s move limit is only an invocation cap |
| Default per session | 8 hours, or 40 rounds |
| Per hypothesis | 3 rounds, then it must be `abandoned` with `reopen_when` |
| Per round, wall clock | declare a `timebox` before starting; stopping when it expires is an outcome, not a failure |

Stop without adapting when the budget is exhausted, the queue is empty, three
consecutive guard refusals or crashes occur, a control cell breaches its bound, an
invariant check fails, or a decision needs a human.
Exit nonzero on an abnormal stop.

The per-session value is a default safety bound, not a hard research limit.
A longer user-level horizon may use multiple source sessions under one mutable agenda,
or an explicitly reviewed longer session when that has less coordination cost.
Reassess the pipeline, evidence quality, throughput, and remaining portfolio before
extending the clock.
Preserve a protected finalization reserve under either form.

### Effort and How a Round Ends

Every terminal round carries an `effort` block, and the gate refuses one without it.
It exists so the record can answer two questions months later that no verdict can: *what
did this cost*, and *is the question still open?*

| Field | What it carries |
| --- | --- |
| `timebox` | the give-up bound, declared **before** the round starts |
| `wall_seconds` | compute time, lifted from the run data |
| `agent_minutes` | operator time—building, analysing, writing up |
| `pair_tests` | the machine-independent budget currency |
| `stopped_by` | why the round ended: `criterion`, `timebox`, `saturation`, `guard`, `error`, `dependency` |

`stopped_by` is the field that matters.
A round that stopped on its `criterion` answered its question, whichever way it fell.
A round that stopped on its `timebox` did not—the question is still open, the budget is
already spent, and the round must say in `verdict.resume_from` where a successor picks
it up. The gate enforces exactly that, so a timeboxed round cannot quietly become a dead
end.

Three terminal states are distinct on purpose, and the difference is what a future agent
should do:

- **`rejected`**—the criterion was measured and missed.
  The claim is refuted *for this cell and regime*; a different regime may still say
  otherwise.
- **`abandoned`**—the budget ran out with no determination.
  Not refuted, out of promise for now: `budget_spent`, `best_reached`, `reopen_when`.
  Resumable, and listed in the ledger’s **Resumable** section.
- **`exhausted`**—the stronger claim: re-running under this regime would add nothing.
  Requires `reopen_when` naming a *change of instrument or regime*, not merely more
  budget. This is how a line of work is closed without pretending it was refuted.

The ledger derives cumulative effort per hypothesis and totals it, so “how much has gone
into this claim” is a generated number rather than an impression.

## Running One Round

There are two ways; they differ in who watches.

### With the Harness: [`packing-campaign`](../src/sqpack/campaign/runner.py)

Each command has one stable responsibility.
An agent drives them; nothing here needs a human awake.

**Current launch status: NO-GO for unattended numeric work.** The commands below are the
interface, not evidence that the queue is ready.
The only operational recipe projects to about 2.8 hours locally, and independent pose
validity, lifecycle recovery, durable reports, and per-cell queue pricing remain open.
Use the
[current readiness agenda](../../docs/project/specs/active/plan-2026-08-23-overnight-cartography-run.md)
for the exact 8-hour and 24-hour gate.
The H-020/exp-011 identifiers below are a historical lifecycle example, not a
copy-pastable ready round; `status` and the confidence ladder own the live queue.

```shell
cd packing
uv run --frozen --group dev packing-validate --strict
uv run --frozen packing-campaign status
uv run --frozen packing-campaign preflight

uv run --frozen packing-campaign claim H-020
uv run --frozen packing-campaign execute exp-011
uv run --frozen packing-campaign record exp-011

uv run --frozen packing-campaign run --session-hours 8
```

**State lives on disk, never between steps.** `claim` writes the stub, `execute` appends
to the archive beside it, `record` reads that archive back.
So a step that fails loses nothing: fix what it named and re-run *that step*, not the
session. `execute` truncates its archive first, so re-running it never double-counts.

`packing-campaign release exp-011 --why "..."` gives up a round that died, recording it
as `unresolved` rather than deleting it, and returns its hypothesis to the queue.

Two refusals worth knowing, because they are structural rather than advisory:

- **The harness cannot write the accepting verdict.** Clause 5 is a judgment, and an
  unwatched runner may apply it only in the conservative direction.
  A round passing clauses 1–4 is recorded `unresolved` with `needs_review: true` and
  waits for you. There is no code path that does otherwise, and `preflight` checks that
  there is not. The ledger reports such a round under **Needs review** but excludes its
  decision from the hypothesis status; it cannot confirm, refute, or override an earlier
  reviewed disposition.
  A review applies the decision by clearing `needs_review` (or records a different
  reviewed decision explicitly), after which the derived status may move.
- **A hypothesis without a `runner` recipe is never run.** `instrument` is prose for a
  human; `runner.command` is the machine-readable form.
  A hypothesis carrying only the former is reported as needing an operator, never
  improvised into a command.

#### The Experiment Contract

The harness holds no experiment-specific code, and an experiment holds no harness code.
An experiment is one durable `exp-NNN` record for one round.
Its executable recipe is a **command** declared in the hypothesis.
The harness invokes that command once per $\lbrace n\rbrace$ and `{seed}`; each
invocation is a run inside the experiment.
It must print JSON Lines carrying `best_side`, the $n$ and `seed` it was invoked for,
and an `overlap` of exactly zero on every result line; it must carry the full pose on
those lines as equal-length $x$, $y$ and $t$ arrays of length $n$; and it must exit 0.
The seed’s result is the *minimum* `best_side` over its lines, so nothing has to agree
about which line is the summary.
The pose is what keeps the round checkable rather than asserted: before writing a round,
`record` rebuilds every archived pose into corner geometry and re-decides containment
and pairwise separation in a separate `sqpack.verify` process, over a `sha256` of the
result lines actually on disk.
That is a numerical re-derivation and not a proof; it refutes a forged pose and promotes
nothing.

Adding an experiment therefore never edits the campaign runner.
Writing new experiment code is expected; writing new harness code per round is the
error-prone step this removes, because it is code that runs once, at 3am, having never
been exercised.

#### Before the First Night on a New Machine

```shell
uv run --frozen packing-campaign preflight
```

**For the historical move-denominated recipe above, the regime is part of the result.**
`--budget-moves` is the engine invocation limit, and the engine is deterministic in its
seed, so `best_side` reproduces across machines; wall clock does not.
Measured 2026-08-23: ~40M moves/s on the M1 Pro of the recorded regime, ~14.9M on a
4-core cloud container at $n = 11$, and ~9.9M at $n = 17$. Size a timebox against the
machine you are actually on.
Equal moves support comparisons only within the same proposer and regime; cross-proposer
comparison requires equal `pair_tests` and is not yet admissible.

### Watched: By Hand

```shell
./sqsearch/target/release/sqsearch --selftest
uv run --frozen python -m cases.campaign_smoke.baseline_sweep <archive.jsonl>
uv run --frozen --group dev packing-validate
```

Then write the artifact into `series/<current>/experiments/`, lifting every number from
the JSONL in `results/` rather than retyping it, and commit artifact, raw runs and
regenerated views together.

This is still the right path for any round whose analysis is the work—a new refiner, a
new probe, anything the recipe vocabulary cannot express.
The first eleven search and quench rounds used this watched path; later corpus and exact
proof rounds use dedicated deterministic checkers.
The generated [ledger](ledger.md#effort) owns the cumulative effort total: this
campaign’s cost has so far been agent analysis rather than machine compute, and the
runner does not change that.
It removes the *waiting* from the rounds that are pure engine time, which is a smaller
claim than it sounds and still the difference between one round a night and a queue
draining while nobody is up.

Use `packing-ledger check` for a read-only campaign check and `packing-ledger render`
after a reviewed artifact change.
Both run in the locked uv environment and share the same invariant implementation.

## What a Runner May Not Do

The full list is in
[`unattended.md`](../../.agents/skills/experiment-loop/references/unattended.md).
The ones specific to this campaign:

- Do not change the accept rule, the tolerances, the metric vector, or the control
  cells.
- Do not record `beat_record: true` unless `assurance: verified`.
- Do not edit `../frontier/` to match a search result.
  The frontier records the literature; a genuine improvement is a separate, deliberate,
  human-reviewed change.
- Within one proposer and regime, do not compare runs at unequal `--budget-moves`.
  Across proposers, equal moves are insufficient; compare only after equal `pair_tests`
  is enforced.
- Do not delete a run that came out badly.
  Negative results are the point.

## Series

The standing review named topical stages S0–S6. Only S0 currently has a series artifact:
`series-000`. The remaining rows are historical planning labels, not current records and
not automatic reasons to open a new series.
A series is earned by a tooling or regime change that affects comparability, recorded in
`opened_because`; a topic change alone does not earn one.

| Series | Purpose | State |
| --- | --- | --- |
| `series-000` (S0) | smoke and calibration; every baseline metric’s first point | **open** |
| `series-001` (S1) | $n = 11$ baseline campaign with canonical basins in place | not opened |
| `series-002` (S2) | $n = 12$, seeding and the LP-dual probe | not opened |
| `series-003` (S3) | opportunistic $m^2 - 3$ slot | not opened |
| `series-004` (S4) | proof lane, after PoseBox | not opened |
| `series-005` (S5) | structured search: angle-class engine | not opened |
| `series-006` (S6) | landscape cartography—the atlas, the premise, the ladders | not opened |

S6 *interleaves* with S1 rather than following it: S1’s basin byproducts are the
census’s inputs.

The graded-guidance program in
[X-036](explorations/X-036-graded-guidance-for-annealing.md) changes the target,
trajectory, receipt and work-accounting regime.
Its first measured round must open a truthful successor series under `think-i08r`,
rather than append incomparable results to `series-000`. No experiment artifact is
allocated until the work currency, instrument, partition and preregistered contrasts are
frozen, and for a guided round also the target contract and strength units.
The first round is the unguided stickiness curve (`think-9hdg`), which needs no guidance
contract.

## Campaign Scope and Related Records

The campaign is the *experiment record*; the toolkit that produces the numbers is
specified in
[plan-2026-08-22-minimal-packing-toolkit.md](../../docs/project/specs/paused/plan-2026-08-22-minimal-packing-toolkit.md),
whose Phase 2 (the quench spine) is what makes basins nameable and this record’s
numerical refinement record reproducible.
The hypothesis registry here is the codified form of the
[standing review’s register](../../docs/project/reviews/review-2026-08-23-toolkit-docs-and-first-experiments.md#the-hypothesis-register);
`H-001`–`H-015` are its now-codified IDs, and this campaign’s own claims start at
`H-016`.

## Layout

```
campaign/
  README.md              this runbook, spans every series
  ideas.md               the idea board: the whole idea space on one page
  agendas/               mutable bounded commitments and integration gates
  agenda-map.md          generated view over every agenda
  agent-sessions/        versioned outer-loop delegation and recovery records
  documentation-pass.md  W8 reader-document reconciliation
  remediation-pass.md    W9 defect and backlog repair
  review-planning-oversight.md  W10 closeout and reprioritisation
  explorations/          X-NNN idea reports, free-form
  hypotheses/            H-NNN registry, spans every series
  research-loop-logbook/ reader-first summaries of bounded research runs
  resource-usage/        measured compute and agent-effort records
  schemas/               scientific and session contracts
  series/series-000-smoke-and-calibration/   S0: reproductions and machinery gates
    README.md            the series artifact: goal, instrument, why it exists
    experiments/         exp-NNN, one per round
    results/             raw data, checkpoints, and result packets
  ledger.md              generated; never hand-edited
  session-close-report.yaml  generated campaign closeout summary
```

The implementation lives in `src/sqpack/campaign/`; the durable campaign state stays in
this directory.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
