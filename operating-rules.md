# Operating Rules

**How the work is done here**, as against `conventions.md`, which governs the shape of
what is produced. Each rule below is here because it was broken and cost something; the
citation is the argument.
[`AGENTS.md`](AGENTS.md) carries a generated one-line summary, since it is the only file
guaranteed to be in context before the first tool call.
Add a rule here, then run `devtools.render_operating_rules`.

## OR-1: Build the tool; never leave a measurement in one-off code

A `python -c`, a heredoc, or a throwaway script means the tool is missing.
Write it into `devtools/` with the guard that makes its answer refusable; if it needs a
design, open a [W7 pipeline-improvement](README.md#workflow-entry-points) session rather
than improvising inside a research slice.

The cost is wrong numbers, not untidiness.
A heredoc control in [D-023](defects.md) restored its mutation with `git checkout`,
discarding an uncommitted backfill and invalidating two probes.
A script in
[session-043](packing/campaign/agent-sessions/session-043-block9-degree-bound.md)
reported a Bézout bound of $12{,}690{,}480$ where the answer is $1{,}039{,}500$, and it
was said out loud before the guarded tool that refused it existed.

**The rate is measured and nobody reads it.** `ClaudeEfficiencyRollup/v1` has always
counted `one_off_code`, and session-047 is the first to look: 954 of 3416 tool calls,
27.9%, three hours of wall time, 718 of them Python heredocs — in the session that wrote
this paragraph. That number is not a gate and should not become one.
The rule forbids *leaving* a measurement in one-off code, not exploring with it, and a
threshold on heredocs would fail the exploration this repository depends on while
catching none of the actual defect, which is a retained number whose tool does not
exist. It is here because a rule with a number attached is harder to feel exempt from
than one without, and because the rollup can answer this question for any session that
asks.

Three shapes keep recurring, kept here as instances so a W7 session can generalise the
tool from them:

- **Anchored prose replacement:** swapping a multi-paragraph section of `AGENTS.md` for
  another, by `str.index` slicing inside a heredoc.
  An editor tool with a uniqueness guarantee does this directly.
- **Anchored insertion into a structured record:** putting `BC-076` before
  `- id: BC-075` in the agenda, and three control definitions before a named anchor in
  `controls.yaml`. `run_negative_controls` already has the guard this wants, since an
  anchor matching other than exactly once is a refusal rather than a mutation.
- **Coordinated edit under one invariant:** `operating-rules` had to reach the
  document-map schema enum, the map, and `ROLE_LABELS` together or the renderer raises,
  and `count:` in `defects.yaml` has to move with three aggregates in `SYNOPSIS.md`.
  Both were multi-file heredocs whose only check was a later gate step.

## OR-2: Run three to five sub-agents, at a model and thinking level matched to the task

Read-only investigation and disjoint writes parallelise; shared records, integration,
commits, and external updates stay with the coordinator.
Below three is usually serial work that could have been handed out; above five,
reconciliation costs more than it buys.

Choose the model and thinking effort together, and name both in every dispatch.
Use the least costly row that can discharge the task’s obligation:

| Task | Codex / OpenAI | Claude |
| --- | --- | --- |
| Straightforward implementation, record bookkeeping, identifier allocation, regenerated views, editorial work | GPT-5.6 Sol, high | Opus, high |
| Mechanical work with substantial dependencies, careful CI repair, difficult integration | GPT-5.6 Sol, extra high; max when the dependency analysis warrants it | Opus, extra; max when the dependency analysis warrants it |
| Deep mathematical work, proof development, mathematical feasibility analysis | GPT-6 Astra, extra high | Fable, extra |
| Key mathematical insights, difficult counterexamples, adversarial review of consequential proof claims | GPT-6 Astra, max | Fable, max |

For Codex tool arguments, the named models are `gpt-5.6-sol` and `gpt-6-astra`, and
extra high is `xhigh`. Use the exact model identifiers and supported thinking settings
exposed by the current harness; a provider’s display labels need not match another
provider’s arguments.
This is the owner’s task-routing policy, not a measured claim of equal model capability.
If a requested combination is unavailable, record that limitation and the actual
selection rather than silently substituting it.

Split mixed work at the proof boundary: Sol or Opus can implement a specified checker,
while Astra or Fable establishes its mathematical contract and reviews the result.
Escalate when a mechanical lane uncovers a proof obligation, and reserve max for the
work that benefits from it.
This keeps straightforward tasks quick and token-efficient while funding the judgment on
which the research depends.
The owner specified the OpenAI and Claude choices during the PR 127 handoff review on
2026-09-08, extending that day’s Fable/Opus dispatch policy.
When the coordinator uses lower thinking, delegate strategic decisions to Astra at max.
The owner explicitly selected that routing for the
[overnight continuation](packing/campaign/agent-sessions/session-114-independent-owner-audit.md)
on 2026-09-09; it overrides the default extra-high mathematical row for that work.

A sub-agent’s report is evidence, not a verdict.
One in
[session-044](packing/campaign/agent-sessions/session-044-agenda006-continuation.md)
reported that `contacts.py` does not parse; it parses under the project’s Python 3.14,
where [PEP 758](https://peps.python.org/pep-0758/) makes `except A, B:` valid.

**That exact error recurred twice more**, in two independent sub-agents run at maximum
effort on unrelated tasks during
[session-045](packing/campaign/agent-sessions/session-045-agenda008-queue-and-identity.md).
One called it “a hard `SyntaxError` under Python 3.14”, the other “a `SyntaxError` on
every Python 3” across ten named files.
All ten parse. Three for three is not bad luck: `except A, B:` reads as a Python 2 tell
strongly enough to survive being checked, so verify a parse claim by parsing rather than
by reading. The same reports were otherwise excellent, which is the point — a report can
be right about five real defects and confidently wrong about a sixth.

## OR-3: Never wait on a gate with nothing else in flight; run CI beside the research

Launch it in the background and keep the next slice moving.
Never poll it, and never start one against a tree you are about to change: a gate whose
inputs move underneath it has to be run again, so it spends the eight minutes and buys
nothing.

**Hosted CI and the slow local checks run beside the research, never ahead of it.** Push
at the first commit that is worth a hosted run and let the pull-request surface and the
deferred checkpoint run while the sub-agents work.
Read the verdicts at the next block boundary from the gate’s own receipts — the
`validation-timings-*` artifacts every job uploads carry each step’s wall and each
subprocess’s log — rather than by watching the run, so a red check is diagnosed from
receipts that already exist.
The deferred checkpoint takes 27 to 37 minutes on the hosted runner (runs
[34171566965](https://github.com/jlevy/squares/actions/runs/34171566965) and
[34177317419](https://github.com/jlevy/squares/actions/runs/34177317419)), longer than a
research slice, so a coordinator that waited for it before dispatching would spend a
slice on nothing. On 2026-09-08 the four mathematical lanes and the CI repair lane were
dispatched while PR 121’s deferred run was still in flight, and the repair was designed
from the receipts of a run that had finished an hour earlier.
Added that day at the owner’s request.

**Run `packing-validate --records` before a push, and push before the slower checks
finish** so CI runs concurrently with them rather than after them.
The record checks take about four seconds and are the ones that break
([D-369](defects.md)); the behavioural tests take eight minutes and have never broken
here. Serialising local tests and CI pays the longer of the two costs twice.

Four seconds rather than the seventy this rule first recorded, since `BC-077` swapped
the schema validator and moved exact geometry out of the step named for schemas
([D-370](defects.md)). That changes how the rule reads: at seventy seconds running the
record checks was a judgement call, and at four there is no argument for skipping them.

**Use `--edit` while editing.** `BC-079` split it out of `--fast`, which had stopped
being fast at `499s` with one step 94% of it.
`--edit` is 33 seconds and runs everything except that step.
`--fast` is what a block boundary is for, and each pull request runs its complete
seven-part surface as concurrent checks, frontend, typecheck, geometry, suite A, suite
B, and sweeps jobs. Slow, exhaustive, deferred, golden-rebuild, and strict evidence
belongs at explicit research, final-review, merge, daily, or on-demand checkpoints
rather than in every edit cycle.
The split changes feedback latency without thinning the fast surface.

**The waste this rule names is measured now, and it is the coordinator’s, not the
gate’s.** The evidence is the retained rollup
[`5cd11e53`](packing/campaign/resource-usage/5cd11e53-fb82-4a28-ab2a-0c26f16fe7e5.yaml),
quoted from its own fields: `345.1s` across **four** `.gate-running` polling calls, plus
`245.6s` across three that waited on a test run, against `3187.6s` of wall — **18.5%**
of the session spent watching a gate that was going to finish either way.
Twice the gate was started against a tree that then changed underneath it, and both runs
had to be discarded.

The first version of this paragraph said `233.6s` across three calls and “about 17%”,
read off the transcript rather than the rollup ([D-379](defects.md)). Understating the
waste in the rule that exists to stop it is the wrong direction to be wrong in, and the
rollup is one field lookup away.

## OR-4: Take the next slice from the handoff, not from the backlog

The active agenda in [`packing/campaign/agenda-map.md`](packing/campaign/agenda-map.md)
(and the latest handoff under `docs/project/handoffs/`) names the next bounded slice and
owning bead, and that agenda’s queue owns priority ordering.
`tbd ready` mixes in the historical backlog, so it informs a coordinator checkpoint but
is never the queue.

## OR-5: Declare the workflow entry point before beginning

Independently tracked work picks W1–W10 from
[`README.md`](README.md#workflow-entry-points) before the session or phase starts, with
`general-improvement` reserved for maintenance outside those workflows.
Bounded delegated work inherits the parent phase unless it opens its own tracked
session. [Workflow Entry Contracts](#workflow-entry-contracts) owns the full contracts.

## OR-6: Plan multi-hour work in slices before starting it, as parallel lanes with disjoint deliverables

Unless the user sets another cadence, target an integration checkpoint within about four
hours and cap each slice at 30 minutes, per the
[bounded research cycle](packing/campaign/README.md#the-bounded-research-cycle).
Thirty minutes is a ceiling, not a quota: close a slice as soon as its bounded output is
complete. Replan at each boundary from measured time, and only forward.

**Map the coming sessions as parallel lanes, not as one clock with helpers.** A research
agenda that can run in parallel names, for each lane, the exact question, the entry
conditions, the exit that counts — a theorem, a counterexample, or a scoped obstruction
— the instrument, the falsifier, the budget, and the files it owns.
Lanes are disjoint in deliverables and in files, share nothing but read-only records,
and carry a `parallel_group` in the agenda so the map can show them side by side; one
coordinator owns identifiers, shared registries, integration and commits, which is
Agenda 029’s division of labour generalised.
A lane written that way can be handed to a fresh session on either harness without the
coordinator present, and that is what lets several run at once.
Agenda 029 planned three workers inside one eight-hour clock with sequential second and
third blocks; on 2026-09-08 the owner asked for the sessions themselves to be mapped so
they run in parallel, and
[Agenda 030](packing/campaign/agendas/agenda-030-parallel-structural-lanes-at-n11.md) is
the first written to this rule.

Plan each selected research direction end to end: known or source controls, a frozen
bounded target attempt, independent verification, and an evidential disposition that
selects the next slice.
Unmet readiness conditions stop or redirect the target; they never justify bypassing
controls. Instrument readiness is pipeline progress, not a mathematical result.
Record refusals, obstructions and bounded negatives at their established scope; a failed
readiness guard or incomplete attempt is not a mathematical negative.
Incomplete work retains its limitation and next dependency.
Checkpoints may close before this chain is complete, but the continuation must name the
next link.

## OR-7: Run the documentation guidelines pass at block boundaries

A block that produced a new document, a substantial rewrite, or a long block comment
closes with a `pprose-common-edit` pass; `tbd guidelines common-doc-guidelines` is the
text it applies. The commit hook already handles formatting, so this is the structure,
footer, and de-slop pass, which is the one that never happens on its own.

Once per block, not per file: per file it re-reads the same guidelines for every edit
and churns text that was already conformant, and a block that only touched records or
code has nothing for it to do.

A newly retained result also completes the
[publication sequence](packing/campaign/documentation-pass.md#new-result-publication) in
the same change: the frontier, README, survey, and affected SVG/PDF/PNG exports must
agree before landing.
The
[Session 142 corrections](docs/project/reviews/review-2026-09-19-pr199-201-correctness.md)
repaired the atlas while the README still omitted T-027–T-030; checking generated views
alone did not catch the missing narrative.

## OR-8: A self-declared budget is not a stop condition

Under an open-ended mandate — “don’t stop”, “run through the night”, “until it is done”
— only three things end a run: the user says so, an external blocker makes progress
impossible, or the work is genuinely exhausted.
Reaching the end of a plan is none of these.
A plan is an estimate the run wrote for itself, and the end of an estimate means it is
time to plan the next slice, not time to stop.

Two devices keep this from being a matter of memory, because memory is what failed.

**The continuity trigger does not depend on being re-armed.** `send_later` is one-shot,
so a chain of re-arms is only as long as the first turn that decides the work is
finished. A recurring trigger fires on its own schedule regardless of what the previous
turn concluded, so a wrong “we are done” is corrected at the next firing rather than
being final. Keep the one-shot chain for fine-grained pings if it helps; the recurring
one is the floor under it.

**Deleting that trigger requires the user to ask.** It is the only irreversible action
in the loop — every other bad call gets another turn to be reconsidered, and this one
does not. Treat it the way any other irreversible action is treated here.

[D-395](defects.md) is a run that had eleven and three-quarter hours of unbroken
20-minute pings, wrote itself a reminder saying “the wall budget is spent … do not start
new work”, and then deleted it.
The clocks were right; the authority was wrong.
[D-358](defects.md) is the same stop, reached by a misread clock instead — which is why
the rule is about what may end a run, not about how to measure time.

## OR-9: A pull request leads with what the branch cost

The reviewer can see what changed.
Nothing on the page said what it took, though harness telemetry existed: Claude records
branch-aware per-log rollups, and Codex can now retain a privacy-reduced additive
task-tree interval declared by an AgentSession.
It was simply never put where the merge decision is made.

So the description of an end-to-end session’s pull request opens with that block, and it
is generated rather than written:

```shell
uv run --frozen --all-extras --group dev python -m devtools.render_pr_rollup
```

For Codex, pass `--session session-NNN`. Codex exposes no Git-branch field, so the
AgentSession declares the interval’s association with the PR and the renderer labels it
operator-recorded rather than harness-observed.
Never render a Codex receipt without that explicit declaration.

**Close the session first.** The block is a function of the rollups, so it is wrong
until they are written — which is why `close_session --render` prints it as its last act
rather than leaving it to a second command.
Close, then paste, then open.

**Never collapse it to one number.** In a Claude record, `turns.by_branch` is the only
branch-aware field, so a log that ran on more than one branch has an exact turn count
and no way to split its tokens or tool calls.
The block prints three columns — on-branch logs only, prorated by turn share, and every
log that touched the branch — of which the outer two are measurements and the middle is
the estimate to quote.
On the branch that introduced this rule the straddling logs carried 5,486 of 8,423
turns, so the interval is not a rounding matter and a single figure would be a guess
wearing a measurement’s clothes.
Codex intervals render in a separate section: their model responses are not Claude
turns, and adding the two harnesses could count the same work twice.
A live Codex snapshot is explicitly a lower bound.

Keep one integrated pull request for a coherent mainline research cycle, ordinarily 2–12
hours. Shorter slices and checkpoints update that PR. Supporting instrumentation, CI
repairs, and editorial fixes needed for the cycle stay on its integration line, rather
than creating a succession of tiny PRs and back-merges.
A stacked PR remains appropriate when a separable review or dependency boundary
justifies it; state that boundary and the integration plan.
The cycle length is a planning horizon, not permission to extend a declared clock or a
requirement to produce a successful mathematical result.

**A multi-block session keeps the pull request current, not just open.** The owner
reviews as the work lands, so a session that runs more than one block opens the pull
request at its first completed block — with a mid-session rollup snapshot standing in
for the terminal one — and refreshes the description and cost block at each block
boundary rather than saving both for the end.
Added 2026-08-31 at the owner’s request, during the session that opened
[PR #64](https://github.com/jlevy/squares/pull/64) this way.

This is `OR-1` applied to the reviewer rather than to the researcher: a measurement that
exists and is not reported is the same waste as one taken and thrown away.

**Cost is the opening, not the whole account.** After the generated cost block, an
agenda PR reports actual results at their honest scope, including an explicit statement
when no mathematical result was obtained.
Every stopped or incomplete block says whether it was a completed bounded-negative
search, time-limited work, a correct guard refusal, a technical failure, never opened,
or inconclusive. It then gives the actionable disposition — continue, fix and rerun,
retire as success, retire as a bounded negative, or defer to a named dependency — and
groups concrete file and interface changes by purpose.
Validation, documentation decisions, limitations, ranked follow-up candidates, and the
one selected next entry follow.
Agenda chronology may support that account; it may not stand in for it.

**The description is the template.**
[`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) is the section
order.
`devtools.check_pr_description` refuses a body that drops those headings, replaces
the disposition table with a session chronology, or opens Cost with every experiment
wall. Session-141’s first [#201](https://github.com/jlevy/squares/pull/201) draft was a
heading-less chronology; the first rewrite had the headings and still listed fifteen
covering walls. [#196](https://github.com/jlevy/squares/pull/196) and
[#197](https://github.com/jlevy/squares/pull/197) are the filled template: Cost is two
to four sentences of what the slice is, what it cost, and what it does not do.
Dispositions are one row per decision, not per probe.
A contextual dump is an unfinished pull request, the same as a missing cost block.
From `packing/`:

```bash
uv run --frozen --all-extras --group dev python -m devtools.check_pr_description --file BODY.md
```

## OR-10: Treat matched agent and host handoffs as continuation, not a reset

An interrupted session may move between Claude and Codex, or between Linux and macOS,
without invalidating the work merely because the operator or host label changed.
Carry the existing agenda, session, experiment id, checkpoint chain, and wall clock
forward when the frozen scientific inputs, instrument bytes, acceptance criteria, and
guard receipts still match.
Record the handoff honestly; do not manufacture a new round or discard exact work just
to keep a provenance label unchanged.

Match the incoming agent to the task using
[OR-2’s model and effort table](#or-2-run-three-to-five-sub-agents-at-a-model-and-thinking-level-matched-to-the-task).
Carry both the model and the thinking effort in the handoff: Sol/Opus for mechanical
work, Astra/Fable for mathematics, with max reserved for the most consequential or
difficult reasoning.
A thinking-level name alone does not identify the model or preserve the intended
allocation.

This equivalence does not make host-sensitive measurements portable.
Timing, floating-point last bits, nondeterministic search trajectories, or any method
whose criterion names the machine or operator still needs the preregistered regime or a
fresh prospective one.
Exact-algebraic work with the same committed inputs and identical controls may resume
across the bridge; a result whose meaning depends on the bridge may not.

The cost was paid in
[session-078](packing/campaign/agent-sessions/session-078-agenda015-ten-hour-coordinator.md):
an interrupted Linux/Claude exact process was provisionally stopped after recovery on
macOS/Codex even though the parent binding, executable package, checkpoint chain, and
all exact guards still matched.
The owner had to clarify that the matched handoff was part of the same autonomous
session. The rule makes that continuity the default and keeps the exception where it
belongs: in the measurement contract, not in the harness name.

## OR-11: Close an agenda through disposition and reprioritization

A terminal clock does not finish the follow-up work.
Before another candidate agenda starts, W10
[review/planning/oversight](packing/campaign/review-planning-oversight.md) closes the
one that just ran:

1. every agenda item is terminal and every attempted scope has an outcome, stop-reason
   classification, evidence, disposition, and named follow-up when one remains;
2. generated views are refreshed, and README, tutorial, conventions, operating rules,
   and development guidance each receive an explicit update-or-current decision;
3. live tbd status and priority are reconciled, retained candidates are ranked, and
   operator input is recorded as confirmed, revised, or unavailable; and
4. exactly one next entry is selected and published without being executed inside the
   closeout.

The mechanical steps run without waiting for an operator.
Operator input can change the ranking or contribute new candidates before execution, but
its absence does not excuse stale views, undocumented files, missing dispositions, or an
unselected handoff. If the review exposes a defect backlog, W9 owns bounded remediation
waves; if it exposes substantive reader-facing drift, W8 owns the documentation pass.

[Agenda 015](packing/campaign/agendas/agenda-015-ten-hour-earned-routes-and-guard-repairs.md)
paid for the rule. Its ten-hour wall closed with useful tools and reviews, one
time-limited exact search, several correct guard refusals, a never-opened fallback, and
a technical publication failure, but the PR initially reduced that outcome to cost and
agenda completion.
The operator then had to ask what actually changed, why the scientific
work did not complete, whether each block should continue, and what had been
reprioritized. Those are not optional questions after the run; W10 makes them the
closeout product.

## OR-12: One block in four to eight is an efficiency block, and the record says which

The cadence is counted in blocks, not in days.
A wall-clock schedule fires when nothing has run and stays silent through a burst, and
this campaign’s activity is bursty by construction — an overnight pass can close six
cells while a quiet week closes none.
So the rule is a ratio: **at least one W5 efficiency block in every four to eight blocks
of any other kind.** Under four is usually too little accumulated change to be worth
measuring; over eight is where regressions start hiding.

**Nothing schedules this, and nothing can.** There is no cron here, no unattended
runner, and no session that lives long enough to remember.
What there is instead is the record: `OR-11`’s closeout publishes the count — blocks
terminal since the last block whose cells declared `efficiency-loop`, and whether one is
now due — into the handoff record beside the selected next entry.
**An agent that wakes up reads what has been done and what comes next, because both are
written down**, and that is the whole mechanism.

The count is derived, not remembered.
The ledger already records every agenda and the workflows its cells declared, so the
closeout computes the number rather than recalling it.
At eight the closeout selects a W5 regardless of what else is ranked; between four and
eight it may select one and must say why it did not.

Every efficiency block opens by measuring the gate — the one instrument that runs on
every change whether or not anyone asks for it — against the ceilings its predecessors
declared, before it takes any queued candidate.
A tier over its ceiling makes a block due regardless of the count and becomes its first
cell.

The rule was paid for in a single afternoon.
`validate.py` recorded its own baseline in a docstring — “Measured on 2026-08-30:
`--fast` is 499s” — beside an 1800 s cap.
Six days later the same tier ran 1369.60 s. Nothing objected: the number was inside the
cap, and 499 was prose.
Twenty-three minutes of CI on every push, for six days, found by an operator noticing
that a wait had got long.
The measurement that would have caught it costs about a minute
([`agenda-023`](packing/campaign/agendas/agenda-023-efficiency-block-the-gate-itself.md)),
and the reason it was not taken is that nothing wrote down that it was due.

## OR-13: Every fast check runs in CI; only the unavoidably slow ones leave

The policy is a floor on coverage, not a budget on time.
**A check goes in the pull-request surface unless it is unavoidably slow.** Speed is
bought by moving the few checks that are expensive, never by thinning the many that are
cheap, and a check that leaves the pull-request surface has to earn its exit by its own
measured cost.

The evidence says this is nearly free, which is why the policy can be this strict.
Measured on 2026-09-05 over the 2,080 tests of the non-exhaustive suite: one test costs
268.73 s, the next three cost 94.12 s, 83.30 s and 66.14 s, and about twenty tests carry
roughly seventy per cent of the tier.
The remaining two thousand share the rest.
Deferring twenty tests buys most of the time back; deferring the tier buys the same time
and throws away everything else with it.

And the cheap checks are where the catching happens.
All eight failures CI found on the `T-021` branch that day were record-to-artifact
consistency checks — does a register row match the certificate it names, does the
synopsis match the ledger, does the reach table match the corpus — and all eight
together cost 0.46 s. In that sample, cheap comparisons caught the observed drift.
Expensive re-derivation may still supply independent evidence that no comparison can
replace. Decide placement from each check’s contract and measured cost; a history with
few failures does not show that its evidence is redundant.

Use the **PR fast surface** for feedback on ordinary commits.
The **deferred checkpoint** carries the expensive checks; combined with the fast surface
on matching source and base, it provides the **full checkpoint**. Obtain that full
evidence before final pre-merge review and at a research block’s close.
Recheck any part invalidated by later source, dependency, configuration, or base
changes. Daily and post-merge checks remain backstops, and do not substitute for the
final pre-merge checkpoint.

Expense must be justified by independent evidence and by the implementation’s cost.
Preserve distinct correctness contracts and failure localization while reducing shared
setup, duplicate computation, and avoidable serial work.
A check is not dispensable merely because it has caught no recent failure.
The
[validation efficiency plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
owns the current review of this placement and cost.

A completed session names its certifying gate in `checks`: the tier, the commit it ran
on, and the actual passing verdict.
The commit matters as much as the verdict, because a gate run on an earlier tree does
not cover later changes merely because it is an ancestor.

Stopping work is different from certifying its handover.
A stopped session whose certification remains outstanding declares
`certification_pending` with its follow-up bead, a nonblank stop reason, and that same
bead in `next_action`. The checker reports it as **UNCERTIFIED**, separately from
certified sessions. It need not invent a gate attempt to record a stop; actual failed
declarations remain failed and retain their provenance checks.
The marker cannot accompany a canonical passed fast/full declaration or a completed
session. After an actual qualifying pass covers the handover, record that receipt and
remove the marker without reopening the stopped scientific work.
This makes an unsuccessful checkpoint recoverable; it does not supply research assurance
or replace the current full pre-merge evidence required above.

The distinction was independently reviewed under `think-9cvw` in a separate efficiency
block after Session097 stopped: requiring an earlier pass to validate a failed stopped
checkpoint prevented collecting a new pass without misrepresenting the record.

The boundary is enforced, never curated.
A hand-maintained list of slow tests rots exactly the way the 499-second docstring
rotted; the split has to be something the gate computes and can refuse.

## General Principles

`OR-1` through `OR-13`, and `OR-19` after the principles, say how a particular thing is
done here.
The principles below govern those procedures; when a procedure and a principle
disagree, it is the procedure that is wrong.
They are stated separately so that a future agent inheriting a rule it finds pointless
has somewhere to check what the rule was for.

### OR-14: A development cycle is never artificially slow

The pull-request surface is paid on every push, by every contributor and every agent,
and it is the tax on all work in this repository.
**Its target is two to two and a half minutes; three is the outer edge of acceptable.**
Above that the slowness is a defect with a number attached, to be measured and
attributed to a step — not a fact of the world to be absorbed.

Those numbers are a ceiling on the tolerable, not a target to stop at.
**Cycle time is a floor on iteration rate**: no one can try more than one idea per
cycle, so a three-minute surface caps the day at twenty attempts per hour of attention
and a one-minute surface caps it at sixty.
That is a difference in what work is *possible*, not a difference in comfort, and it is
why “already inside the band” is not a reason to stop optimising.

The evidence is that slow cycles do not merely cost time, they cost *coverage*, because
a gate people cannot afford to run is a gate that stops reporting.
`D-466`: the tier went from 499 s to 1369.60 s and nobody noticed for six days, because
an 1800 s cap had 3.61× of slack and could not object.
Worse, the workflow cancels a run when a newer push arrives, so a push cadence faster
than the tier’s own wall produces **no completed run at all** — three runs on one branch
were cancelled that way before the pattern was seen.
On 2026-09-05 a single test fix cost twenty-three minutes to verify, four times over.

The same failure recurred in a form the first timing register could not detect.
The required pull-request wall had a 154-second median on 2026-09-06, crossed 180
seconds on 2026-09-08, and reached 288 seconds by 2026-09-15. Over the same interval,
the certificate-page pull-request wall rose from 37 seconds to a 464-second median.
Every individual tier remained inside its own ceiling because those ceilings bound gate
steps, while the contributor waits for the longest job together with its queue,
checkout, toolchain setup, and artifact transfers.

Three gaps allowed that growth.
A pull-request tier could have no recorded cost, which disabled its drift, stale-record,
and headroom checks.
A new observation could simply replace the old baseline, turning the drift rule into a
ratchet. Finally, the complete wall had no machine-read budget.
The pull-request wall checker now measures that wait on every run and fails closed when
the current run cannot be measured.
It judges the 180-second wall; after 15 comparable samples establish a kind-specific
median, it also judges a 1.2-fold regression.
Since 2026-09-17 both walls are advisory under `think-g4n9`: a wall over its budget or
its regression ratio warns rather than fails until that bead holds them at or under 180
seconds, while unmeasurable evidence still fails.
Missing median evidence is reported explicitly rather than represented as a passed
relative check. [The validation guide](development.md#validation-tiers) defines the
measurement and the register contracts.

The per-tier drift and stale rules met the same variance and took the same shape.
On 2026-09-30 the `checks` tier read 59.4 to 137.1 s and shard C 62.96 to 143.87 s
across one day’s hosted runs of unchanged work, 2.3x on identical code, and the two
record-relative rules failed four runs with every test green while a re-run of the
identical commit passed; a single hosted reading cannot tell a slow draw from a slow
change. Since 2026-10-01 both rules are advisory on a hosted pull-request run under
`think-be1s`, declared and bead-tracked in the register the way the walls are, with
every finding still computed, printed and annotated, while the per-tier ceiling is
enforced unchanged and held both slow-fleet shard-C walls that day.
The day’s readings are retained with their verdicts as a replayed fixture
(`think-53a2`).

The target applies to ordinary PR feedback.
A full final checkpoint may take longer, but its measured duration is still open to
improvement. Twenty-seven minutes observed on one checkpoint is not a necessary minimum.
Plan the expensive checks for final review, retain the source and base they checked, and
refresh invalidated evidence rather than paying that cost on every editing cycle.

**Record detailed timings for long-running work.** Every long-lived run or test must
leave durable, machine-readable timing records and a readable summary.
Attribute time to individual tests, mutation controls, and phases; separate queue,
setup, and execution where those stages exist.
Record source identity, configuration, worker counts, and outcome, including failures
and cancellations. Aggregate elapsed time alone is insufficient.
If the instrument cannot report this detail, add it before accepting a performance
claim; a cancelled run must retain its partial evidence.
The
[validation efficiency plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
tracks implementation and acceptance of this requirement; the rule does not assert that
every existing runner already complies.

What this rule requires in practice:

- **Attribute, do not absorb.** “CI is slow” is not actionable; “`fast behavioral tests`
  is 408.09 s of a 408.55 s wall” is, and it is what showed that no arrangement of
  GitHub jobs could help and the parallelism had to go *inside* the step.
- **Keep unrelated changes off a ready pull request.** Use a follow-up branch for work
  that does not affect its contract.
  A fix needed to pass its full final checkpoint belongs before the merge, even if the
  fast surface is already green.
  Record which earlier evidence it invalidates and rerun those checks.
- **Parallelise by default.** Work that can run concurrently should, and the question to
  ask of a serial gate is why it is serial, not whether the split is worth the trouble.
  The gains here have been large and repeatable: a marker split took the tier 1369.60 s
  → 409 s, and one worker per core inside the surviving step took 306.4 s → 135.0 s.
- **But put the parallelism where the wall is, which requires measuring first.** The
  same block also priced two fan-outs that buy nothing: a second GitHub job left the
  wall unchanged at ~425 s and added three billed minutes, because `--jobs 2` had
  already hidden thirty-seven steps under one 408.09 s step, and a matrix over the deep
  surface paid N setups to reach a floor one 1765.82 s step already set.
  **A second job cannot shorten a wall that is one step.** This is not an argument
  against parallelism; it is the reason to read the step table before choosing a shape.
- **Buy speed from the expensive few, never from the cheap many** (`OR-13`), and from
  not re-running work whose inputs have not changed.
  Never from thinning coverage.
- **Set the ceiling around what is measured, not around the target.** A ceiling that
  fails on the day it is written is not measuring drift, it is advertising an
  aspiration, and a gate that goes red for reasons unrelated to any regression is one
  people learn to ignore.
  The target belongs in the agenda; the ceiling belongs around the measurement.
  This rule’s outer edge is the exception: a pull-request wall above three minutes is
  already a defect, so its absolute budget is 180 seconds and its regression check is
  relative to the recorded median beside it.
- **Budget the wall, not only the steps.** Every component can remain in band while the
  contributor’s wait doubles.
  Measure queue, setup, execution, and transfer time on the run they describe, and give
  the complete wait a machine-read budget.
- **Raise a record only with attribution.** Replacing a baseline with every new reading
  hides compounding growth.
  A material rise names the steps or test files that grew, quantifies the increase, and
  records its cause. Keep earlier readings in the register so the cumulative change
  remains visible.

### OR-15: Outcome over ceremony, and process is revised on a cadence rather than on irritation

A process step is justified by what it catches or produces.
Review its independent contract, repeated work, implementation cost, and cheaper
equivalent evidence before changing its placement.
Keep immediate feedback useful on ordinary commits and obtain full evidence at the final
pre-merge checkpoint, as defined in
[the validation guide](development.md#validation-loops).
A step that catches nothing and produces nothing is ceremony, and ceremony is not free:
it costs the time it takes and the attention it spends, and it teaches people that the
process is theatre, which is what makes them skip the parts that matter.

**The rule cuts both ways, and the second direction is the one that gets forgotten.** It
does not license dropping a check because it is inconvenient.
The eight failures CI caught on the `T-021` branch were all cheap record-to-artifact
comparisons costing 0.46 s together, and every one of them would have been lost by a
change argued as cutting ceremony.
Cheap and boring is not the same as ceremonial.
The question is never “is this step tedious” but “what does it catch, and what would
reach `main` without it”.

**And process that changes constantly cannot earn anything**, because nothing stays
still long enough to be measured, and an agent cannot learn a process that is different
each time it wakes. So the revision is scheduled rather than reactive: `OR-12`’s
efficiency block is where process is re-examined against what it actually earned, and
that is the place to bring it.
Between those blocks, follow the process where it is inconvenient and record the
friction with evidence, rather than routing around it in the moment.
Friction noticed during a research slice is an input to the next efficiency block, not a
licence to change the rules mid-slice.

### OR-16: Use Git for repository integrity; reserve checksums for real trust boundaries

Identify committed source, results, and review packets by Git revision and
repository-relative path when citing where they came from.
A cited revision is provenance for a reader; no program may need to resolve it to run
(`OR-18`). Do not add SHA-256 manifests beside those files or hash both sides of a
trusted save-and-read round trip.
Compare complete content or regenerated semantic results when a check needs to detect
drift.

A checksum must name the boundary it crosses, its independently supplied expected value,
and the failure it detects.
A downloaded artifact or a proof certificate distributed for independent checking can
justify one; a local handoff alone does not.
Keep existing frozen evidence intact, but do not repeat its digests in each new plan or
review. The detailed policy is in
[development.md](development.md#hashes-and-repository-owned-artifacts) and
`tbd guidelines general-coding-rules`.

**Internal bookkeeping never costs a re-run, and the repository is not a trust boundary
with itself.** Identify a retained result, a tool, a kernel or a verifier by the Git
revision and repository-relative paths that produced it, never by a digest of its bytes.
Reuse a checkpoint, receipt, cache or certificate whenever its content still checks;
nothing refuses it because a file, a dependency, a lock or an interpreter has changed
since it was written.
Record that drift beside the result as information.
Prove determinism with a small-instance test in the fast tier (same input, identical
bytes), never by re-running a retained computation.
A checksum earns its place only where three answers are written beside it: the boundary
it crosses, where the independently supplied expected value comes from, and the failure
it detects. A downloaded packet and an external checker at a revision qualify; Git
ancestry does not, because under
[OR-18](#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
no program may need to resolve a cited revision; and a file the repository wrote does
not. The owner set this on 2026-10-03, after a dependency change was priced at the 6,197
s n11 native run and a kernel speedup with identical output sent a capture run back to
round 0; the
[integrity-ceremony audit](docs/project/reviews/review-2026-10-03-integrity-ceremony-audit.md)
inventories every instance, and `devtools.check_integrity_ceremony` holds their count so
it only falls.

The owner requested this rule on 2026-09-06 after the PR #97 continuation added
duplicate packet hashes and a checker-side manifest for files already tracked together
in Git. `think-jyf4` tracks their removal.
Include this rule when briefing subagents that create artifacts or validation checks.

### OR-17: Every routine gate has a wall ceiling, and anything above it is selected on purpose

`OR-13` decides *where* a check runs and `OR-14` bounds the pull-request wall at 180
seconds.
Neither bounds a gate once it has **left** the fast surface, and that gap is not
theoretical: it is how a 45-minute gate came to sit on the merge path with nothing
objecting.

**The rule is a ceiling on wall time per routine gate, deferred surface included.** A
gate above the ceiling is not forbidden; it is **selected**, per invocation, and the
record says who selected it and what evidence was wanted.
A label that silently costs forty-five minutes is not a selection, it is a checkbox, and
a checkbox cannot state what it was for.

The owner set this on 2026-09-21: routine delays beyond a few minutes that were not
consciously selected as needed checks are not acceptable, because they delay all serious
progress.

The measurement that day, on two complete deep-gate runs of PR 208 over one tree:

| Job | Wall |
| --- | --- |
| `exhaustive-tier` | 2674 s (44 m 34 s) |
| `deferred-steps` | 2469 s (41 m 09 s) |
| `deferred-slow-lane` | 999 s (16 m 39 s) |
| `screen` | 909 s (15 m 09 s) |

`deep-gate.yml` and `test_deep_gate_workflow.py` price the exhaustive tier at 1943.05 s
— the figure that refused its promotion into `--fast`. The job costs 2674 s, **1.38x its
own declared price**, and it went unnoticed for the reason `OR-14` already names in
another form: the CI jobs are clocked by no drift rule at all, so there was nothing for
the number to fail against.

**The clocking gap was real; the 1.38x was not a regression.** Measured on 2026-09-22,
after this rule was written: runs 35480905141 and 35579234418 ran the same 58 tests,
none added and none removed, compared by name from the two JUnit records, at 1836.1 s
against 2621.4 s — a uniform 1.428x, every test between 1.15x and 1.60x. Two runs of the
byte-identical commit `030d109a` read 2608 s and 2771 s, 1.06x apart, so within one
class the job is stable.
1943.05 s is what the tier costs on the faster class of `ubuntu-latest` and about 2650 s
on the slower one; the declared price was one reading of a two-class pool written down
as the job’s cost. That the pool is two machine generations is inference — the jobs API
reports the label, not the machine — but the two-class shape of the readings is
measurement.
The obligation below stands unchanged: a number nothing clocks cannot tell a
regression from a slow draw, which is exactly why it has to be clocked.

Four obligations follow, and they are what a control has to hold:

- **A wall ceiling per gate, not only a step-time budget.** The deferred surface is
  inside it. A tier does not become unbounded by being deferred.
- **Selection is per invocation and recorded.** Above the ceiling, the record names the
  selector and the evidence sought, the way `OR-13` already makes a session name its
  certifying gate.
- **The CI jobs are clocked the way local tiers are**, so `gate-budgets.yaml`’s drift
  and stale rules reach them.
  A price nothing reads is not a budget.
  Clocked is not the same as failed on: since 2026-10-01 those two rules are advisory on
  a pull request (`OR-14`), because one hosted reading cannot separate the runner from
  the change, while the ceiling this rule requires is the one that still fails a run.
- **A gate never re-decides a tree it has already decided.** The second deep-gate run
  that day spent forty-five minutes on a byte-identical tree the first had passed, and
  that duplicate was the whole wall of the merge.

`OR-14`’s argument carries over unchanged and is the reason this is not a comfort
question: cycle time is a floor on iteration rate, and a gate people cannot afford to
run is a gate that stops reporting.
`think-zmos` is the efficiency block that measured this; `think-haam` tracks encoding
the ceiling and its control.

### OR-18: Keep bulk data out of Git, and never bind code or verdicts to a Git commit or blob

Git holds source, records, and data small enough to review.
It is not a data store, and the project is not a low-trust environment that needs each
file pinned to the commit that wrote it.

**Bulk data does not go into a pull request.** A retained binary or dump of more than a
few megabytes, or a set of them totalling tens of megabytes, is hosted outside the
repository, for example as a GitHub release asset.
The repository keeps a small manifest naming each object, its size, its location, and a
SHA-256. That SHA-256 is justified under `OR-16` because the object crosses a real trust
boundary: it is downloaded.
Receipts, verdicts, and summaries stay in Git as ordinary records.
[Publishing Hosted Data](development.md#publishing-hosted-data) is the procedure.
Decide this before the data is committed: once a blob is in a branch’s history, removing
it means rewriting that history or rebuilding the branch, and every commit cited by hash
in the records goes stale.

**Sizes are counted as Git stores them.** A file’s size is its blob’s, compressed as Git
packs it. A set’s is what it adds to the repository: the thin pack of its new objects
against the base, deltas included.
That is what a fetch downloads and what history keeps for good.
The unit is the project’s, written on 16 October 2026 with the house rule the owner set
that day, under which a house best packing’s witness goes into Git or a hosted data
release by this rule
([The House Rule](packing/campaign/result-import.md#the-house-rule)); the owner set that
rule, not the unit. A dump that is already compressed costs about its own size; a text
format that compresses well costs a fraction of its checkout bytes.
On 22 October 2026 the set’s unit was corrected from the sum of its blobs to the thin
pack, in #406: summed version by version, #578’s 48 merges of `main` came to 59.17 MiB
of rewritten registers, against a thin pack of about 2.7 MiB in CI’s fresh clone, the
reference. A working clone reuses deltas of its own and read #578 at 2.39 MiB; on the
ranges measured, CI read 12 to 37% more than a working clone on text-heavy ranges and 0
to 2.4% more on bulk-dominated ones.
Many versions of one text file cost about their edits once packed, while distinct dumps
cost about their sum either way.
`python -m devtools.upper_bound_houses sizes`, from `packing/`, measures the witnesses a
staged adoption would write, as Git stores them and in a checkout.
On 17 October 2026 the witnesses of T-174’s 50 staged adoptions at rational sides come
to 19.25 MB in a checkout and 2.84 MB as Git stores them, all of which history keeps,
since the witnesses they replace stay in it; the tree’s blobs grow by only 1.97 MB. The
largest is 0.99 MB and 0.22 MB, so they go into Git; counted in checkout bytes, the set
would be near the tens of megabytes this rule sends to a hosted release.
A hosted object is read through its manifest: a tool calls `sqpack.hosted_data.require`,
which returns the object’s local path or raises `HostedDataMissingError` naming the
command that fetches it, and nothing reads a hosted object by a path the repository
commits.

**No program depends on Git history to produce its answer.** Code finds its inputs by
repository-relative path or through a manifest, so data can move, be re-laid out, or
leave the repository without the code changing.
Do not:

- read inputs with `git show REV:path`, `git rev-parse REV:path`, or a list of recorded
  commits;
- gate a result on a file’s Git blob id or commit, which makes any later edit to that
  file, including a formatting or integrity pass, fail a correct result;
- add a SHA-256 pin for a file the repository itself writes and commits.

Recording a commit or blob id beside a result is fine as provenance.
Refusing to run because one changed is the defect.
A gate may compare a change with its base branch: it reads the base’s copy of a record
at the merge base of `origin/main` and `HEAD`, and asks Git which files the change
alters. The release-impact check, the changelog, the requests record, the bead tree and
the regularization state gate do so.
That is the project’s practice, not an exception to the first rule: the base is no
recorded revision, nothing is pinned, the same path is read on both sides, and a gate
that cannot find its base fails closed and names the remedy.
When a check needs to know that an input is the one a verdict was computed from, it
compares a semantic identity the input carries, such as a design name and version, or it
recomputes the verdict.

The owner set this on 2026-10-04, reviewing jlevy/squares#307. That branch committed
112.5 MB of certificate dumps, 94 `.json.gz` files of up to 26 MB each, about 116 MB
packed in history. Its census read them through `git rev-parse REV:path` at seven
recorded verifier commits, so taking the dumps out would have broken the census, and
rewriting the history to drop them would have invalidated 30 commits cited in 92 places.
In the same branch, a local-theorem replay pinned another file’s blob id.
The branch’s own integrity-ceremony edit changed that file, and from then on every
mathematical check passed while the replay reported failure.
Include this rule when briefing subagents that retain data or write verifiers.

## OR-19: Confirm one bead owner before work; sync at session start, after commits, and at handoff or end

Squares coordinates concurrent agents across worktrees and hosts.
These requirements are this project’s coordination policy; they are not a requirement
for lightweight tbd use in other projects.
A read-only question or lookup needs no new bead.

- **Start with current state.** Run `tbd sync` before selecting or assigning work, then
  read the current handoff and the relevant beads.
  `tbd prime` loads instructions; it does not refresh remote bead state.
  Search for existing work before creating a bead, and track each independently
  delegated deliverable separately.
- **Confirm ownership before execution.** Use a unique acting name per agent instance
  with `tbd start <id> --as <name> --json`: the harness, the role and an instance id,
  such as `claude-reconcile-lane-1-0vpobe`, or the id `tbd whoami --ensure-id` keeps.
  Inspect `claimed` and `skipped`: an exit code of zero can mean the claim was refused.
  Proceed only after a successful claim, or a verified continuation of that same agent’s
  claim. The tracker owner syncs the accepted claim (the coordinator, for delegated work;
  see the next item), and the agent re-reads the bead before editing.
  An accountable `assignee` does not replace the acting `delegate`.
- **Dispatch disjoint work.** Every brief names the bead, acting agent, write scope,
  completion evidence, and tracker owner.
  For delegated work the coordinator claims: it runs
  `tbd start <id> --as <worker name> --json` on each assigned bead, confirms `claimed`,
  syncs, and puts the result in the brief.
  The worker claims only beads it creates itself, under its own acting name.
  The coordinator owns shared bead updates and sync for its sub-agents.
  That reverses tbd’s own default, under which an agent syncs its own bead updates
  unless its brief reserves sync, so every brief here says that sync is reserved.
  A worker acknowledges its assignment in the first line of its report, reports results
  against that bead, and does not sync unless its brief says so.
  Independent sessions claim and sync their own work.
  Across separate clones, allocate overlapping work through one coordinator: tbd’s local
  claim check and Git sync are not a distributed lock.
- **Checkpoint after each commit.** The tracker owner (the coordinator for delegated
  work, or the independent session owner) updates the affected beads with progress and
  validation still pending, then runs `tbd sync`. For delegated work the coordinator
  cannot see each worker commit as it lands, so its checkpoint is each worker report.
  Do not wait for CI to finish before publishing progress, and do not close work whose
  acceptance checks remain pending.
- **Transfer ownership explicitly.** Before handoff, record remaining work, blockers,
  branch and evidence, and the intended recipient.
  The outgoing owner stops work; the coordinator or outgoing owner updates the delegate
  and syncs. The recipient refreshes state, verifies its assignment, and acknowledges
  before continuing. Never overwrite a live owner merely because a bead looks old.
  A tracker audit owns its own review bead and does not claim the implementation work it
  reviews.
- **Finish with an accurate record.** Close completed beads with evidence, keep
  unfinished work actionable, and sync before handoff or session end.
  Verify sync succeeded.
  If it fails, preserve the updates and report the failure; do not represent a local
  claim or handoff as published.
  A read-only review needs no code commit or PR.

The 2026-10-10 audit (`think-qpm4`) found 55 of 197 pre-existing in-progress beads
without a delegate; other beads used harness-and-host identities that could be shared by
concurrent agents. The installed tbd v0.10.0 claim command also returns success when it
skips another agent’s claim.
These are ownership and visibility gaps; the snapshot does not establish which tasks, if
any, were executed twice.
The cost the rule answers is on record in `think-05y8`: on 2026-09-16 two Codex threads
worked in one PR worktree at once, each read the other’s uncommitted edits as
corruption, and the surviving pre-push gate certified a reverted cap.
Whether claim and checkpoint discipline is enough is measured, not assumed: the
ten-slice sample under `think-kc9d` runs at the next `OR-12` efficiency block.

## Workflow Entry Contracts

A workflow is the purpose-and-output contract for one contiguous phase of agent work.
It is independent of the operating focus: a focus identifies the phase’s primary quality
emphasis, not the only principle that applies.
W6 may run under a Correctness focus while an exact certificate is checked, then enter
another W6 phase under Insight when the same registered question needs a creative
construction. The focus changed; the workflow did not.

Workflow selection should reduce context, not create paperwork.
Routine single-purpose work records four facts where the work is already tracked: the
workflow, bounded objective or question, intended artifact, and focused check.
No `session-NNN` artifact is required.

Use the fuller session contract only when the work crosses multiple workflow or
material-focus phases, continues autonomously beyond an ordinary checkpoint, coordinates
independently tracked delegates, supervises an expensive experiment or proof search, or
needs durable recovery and handoff state.
Each phase in that escalated record begins with its workflow and primary focus;
objective and required inputs; expected durable output and validation command; stopping
condition and fallback; and start and deadline.
Actual outcome and evidence are terminal fields recorded when the phase closes, not
placeholders invented when it opens.
The generated ledger summarizes those versioned sessions; it is not a census of every
routine task.

| ID | Workflow | Enter with | Work boundary | Durable exit | Default handoff |
| --- | --- | --- | --- | --- | --- |
| W1 | `research-survey` | A bounded question, source corpus, and identified coverage gap; or a result reported by others | Survey and source the state of knowledge, and record a reported result as reported; do not run a new experiment or turn untested connections into campaign verdicts | A pinned source packet, stable claim IDs, proof obligations, source notes, explicit conflicts, and unresolved gaps; for a reported result, its register entry at the rungs its evidence derives | W2 audits the claims; W3 may mine supported gaps |
| W2 | `factual-review` | A fixed artifact set, its sources, and the claims to audit | Correctness only; it never changes what the source claims, and writes only the confirmation it produces (replay evidence, the review, the rungs and score they support, and the register entry’s account of them) and an authorized, obvious bounded correction whose evidence and scope are unchanged; do not invent successor theory or redesign the process inside the review | Claim-by-claim dispositions, focused confirmation receipts, unresolved coverage, measured cost, authorized corrections, or defects with exact evidence; for an imported result, its derived rungs and the verified lane | W5 for measured confirmation bottlenecks; required before promoted, novel, disputed, or high-risk claims; otherwise W3 for new hypotheses or W4 for a process failure |
| W3 | `insight-iteration` | Current frontier, results register, idea board, ledger, negative results, and a sharp frontier | Generate explanations and hypotheses freely; do not certify them or spend an undeclared experiment budget | `X-NNN` reports and candidate `H-NNN` items with mechanism, falsifier, expected information, and limits | Codification, then W6 |
| W4 | `process-review` | Artifacts, beads, logs, checks, and a reconstructability or discipline question | Inspect ownership, handoffs, refusals, and controls; do not substitute process polish for a scientific result | Review findings, beads, and narrowly scoped contract or checker changes | W5 for a measured bottleneck or the next workflow that owns the result |
| W5 | `efficiency-loop` | A measured baseline, profile, target metric, and equivalence or validity guard | Improve time, cost, or throughput under the same regime; never relax correctness or provenance to win | Benchmark record, change or rejection, measured delta, and preserved guards | Return to the originating workflow (W2, W6 or W7) with the measured improvement or rejection; W4 if the process contract is wrong |
| W6 | `research-loop` | A registered hypothesis, fixed criterion, regime, budget, stop rule, and instrument contract | Build or repair the bounded instrument, freeze it before measurement, then use creative effort inside the registered scope to execute the smallest fair test; never change the criterion, suppress a failure, or improvise a replacement hypothesis mid-round | Frozen instrument, `exp-NNN`, raw data or proof record, verdict, regenerated views, and the next bounded question | W2 before promoted or high-risk claims; otherwise W3 or another W6 slice |
| W7 | `pipeline-improvement` | Named packing-research consumers, the smallest reusable capability or cleanup they need, controls or an independent oracle, a budget, and expected comparability impact | Add, strengthen, simplify, or repair only the bounded packing pipeline surface; do not collect a target verdict while it is mutable, optimize an unchanged implementation without a W5 baseline, or generalize beyond named consumers | Code, entry point or refactor; replayable positive and negative controls; exact validation command; cost and complexity receipt; evidence limits; and a readiness or retained-blocker decision | W2 before a new or materially changed trust boundary reaches W6; W5 if measured throughput remains the blocker; otherwise W6 |
| W8 | `documentation-pass` | A period of research that closed several commitments, the artifacts it left, and the reader-facing documents that have not caught up; or a confirmed result that warrants a review paper | Reconcile the root tier — README, tutorials, operating rules, and the conventions they cite — against the artifacts and against each other, or explain a registered result in a paper; correct, cut, reorder and clarify, but never introduce a claim the record does not already carry, and never soften a claim boundary to make a document read better | A checklist run over each root document, every drift either fixed or filed as a defect, generated views regenerated, and an explicit statement of what was checked and what was left; or a review paper with its exposition review | W2 for any claim the pass could not verify against an artifact; otherwise the next owning workflow |
| W9 | `remediation` | A confirmed defect or issue inventory, risk ordering, owning beads, and a bounded repair wave | Triage and repair defects systematically without changing scientific criteria or hiding unresolved evidence; group only compatible work and preserve each item’s independent disposition | Fixed items with regressions, contained items with evidence, rerouted evidence work, explicit blockers, regenerated defect views, and validation receipts | W10 reviews the wave and selects what follows |
| W10 | `review-planning-oversight` | A launch or checkpoint scope, source ideas and H-items, stable evidence, agenda and beads; all writers terminal for full closeout | Assess mathematical directions, codify questions, and select bounded parallel work; at terminal closeout also reconcile every outcome and document impact. Do not execute the selected successors here. | H-linked agenda commitments, priorities, prerequisites, owners and one coordinating next entry; a linked tbd plan may retain rationale. Terminal work additionally records outcomes, dispositions and documentation decisions. | The selected coordinating entry dispatches the owning workflows, including independent BCs in parallel |

### Result Import and Efficient Confirmation

A result published by others enters the record through the
[result import process](packing/campaign/result-import.md), a standard sequence of
phases and not a workflow of its own, from whichever source delivers it: an issue or a
comment, an owner’s message, the Kingbird catalogue or another catalogue, or a watched
repository. An intake pass, run when the owner asks, sweeps every source at once, and
whatever the record defers names the open bead that owns it.
That runbook owns the stages and their exits; this section says what W1 and W2 each
contribute.

W1 turns an incoming result into a reviewable source packet: maintained repository and
license, immutable source identity, precise claim and assumptions, certificate format,
and any supplied verifier.
Check the current register before assigning claim IDs; record explicit mappings when
provisional IDs collide.
Separate source assertions from results already independently confirmed.
Every imported result within the register’s scope receives a claim ID, explicit
verification (`V`), confirmation (`C`), significance (`S`) and novelty assignments under
[Epistemics](epistemics.md).
Record the significance rationale, assessment date and scorer, and explain the evidence
and limitations supporting the verification and confirmation levels.
These assignments are required at import, including when the result remains `V0/C0`;
useful tooling or a promising claim does not earn a higher verification level.
Keep each assignment attached to its precise claim, not to an entire repository or
provider. Its W2 handoff names the proof obligations, existing evidence, missing checks,
and the smallest useful next confirmation.

W2 owns correctness and efficient confirmation.
For each obligation, declare the exact acceptance condition and domain, then use the
smallest relevant check: premise audit, exact control, bounded diagnostic, or complete
replay. Keep independent mathematical review and disjoint tool work in parallel.
Reuse evidence only when its input, source, assumptions and checked scope still apply.
Report what passed, what failed or remains unresolved, which implementation was
independent, and the precise conclusion supported.
A sampled replay, diagnostic frontier, or green software test is not complete coverage.

General slow repository testing is batched at integration or release checkpoints; it is
not part of every W2 iteration.
During confirmation, run checks for the proof, changed verifier, and affected contracts.
Record broader integration debt separately without relabeling a proof-specific result as
repository certification.
Required hosted checks remain in force, but unrelated checks do not block the next
independent review.

At each W2 checkpoint, inspect the cost of obtaining the next useful result.
Separate observed analysis and coordination intervals from validation setup, exact
computation, serialization and worker idle time.
Record elapsed time and CPU or runner cost with source, workload and timing boundaries;
overlapping agent intervals cannot be added to explain wall time.
Missing timings remain unknown.
Retained receipts come before new benchmarks, and profiling overhead is distinguished
from ordinary execution cost.

Delegate a bounded W5 efficiency slice when a declared wall ceiling is missed, repeated
setup or reruns dominate, workers sit idle with queued work, or the cost of a complete
check is unknown and prevents choosing the next slice.
Keep the regular W5 cadence in
[OR-12](operating-rules.md#or-12-one-block-in-four-to-eight-is-an-efficiency-block-and-the-record-says-which);
these triggers need not wait for that cadence.
W2 retains ownership of the claim and can continue independent obligations while W5
measures the bottleneck.
The handoff names a bead, frozen workload, baseline or missing measurement, cost target,
exact correctness guards, wall ceiling, and the owning consumer to return to.
W7 can delegate this measurement while retaining ownership of pipeline readiness.

W5 chooses among less orchestration, stronger bounds, compiled exact kernels, caching,
and bounded parallelism from measurements.
Preserve the exact reference, refusals, provenance and complete-domain acceptance.
Benchmark comparable workloads with repeat samples and spread before claiming a speedup;
report negative results too.
Return a reviewed change or rejection and a reproducible measurement to the owning
workflow. Tool improvements and mathematical confirmation have separate dispositions;
neither silently closes the other’s bead.

The current W5
[validation efficiency and checkpoints plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
reviews ordinary PR feedback, full final checkpoints, detailed timing records, and
coverage-preserving cost reductions.
The [development guide](development.md#validation-loops) owns the current commands,
names, and budget semantics; historical benchmark records remain linked from the plan.

Implementation is an action inside the workflow that owns its promised result, not an
undefined handoff: W1 and W2 can make bounded research corrections, W3 can implement a
bounded exploratory derivation or visualization without spending an undeclared
experiment budget, W4 can make a narrow accepted process correction, W5 can implement a
measured optimization, and W6 can build a one-round instrument that freezes before
measurement. W7 owns reusable packing-pipeline capabilities, targeted refactors,
robustness, visualization infrastructure, and cleanup for named consumers.
W8 owns the reader-facing tier when research has moved past it, and it is a
*reconciliation* workflow rather than an authoring one — its edits answer to the record,
not to taste. Two boundaries make that real.
It may not introduce a claim the artifacts do not already carry: a document that wants
to say something new is asking for W1 or W6, not for a documentation pass.
And it may not resolve a disagreement by choosing the more readable side — where a
document and an artifact conflict and the artifact is not obviously right, the output is
a defect, because a documentation pass that quietly picks a winner is how a wrong claim
becomes the tidy one.
Schedule it after a run that closed several commitments rather than continuously; the
documents are meant to trail the record slightly, and a pass with nothing to reconcile
is a pass that should not have been opened.
Registering a result does not open one: the change that moves the record runs
[New Result Publication](packing/campaign/documentation-pass.md#new-result-publication)
itself. W8 also owns a review paper that explains a confirmed result; the paper states
nothing the register does not hold, and its exposition gets a W2 review.

W9 owns bounded repair waves over confirmed defects and issues.
It does not turn a large backlog into one undifferentiated implementation phase: risk is
ordered first, compatible defects are batched only when they share a trust surface, and
every selected item exits fixed, contained, rerouted, blocked, or obsolete.
W10 owns mathematical portfolio planning at launch and checkpoints, and full closeout
after an agenda or remediation wave.
Its [planning process](packing/campaign/review-planning-oversight.md#one-planning-block)
distills source assessments into H-items, agenda commitments, and beads.
At terminal closeout, the documentation review is a mandatory impact check over the root
documents; W8 owns substantive reconciliation when that check finds real drift.
W10 selects one coordinating entry, which can dispatch independent commitments in
parallel after the planning block closes.

`general-improvement` remains only for repository maintenance outside the packing
pipeline whose output fits none of W1–W10. It must not hide core work or a session
alternating among research, review, and infrastructure; those are separate phases.

### Switching Workflows in One Session

One phase is active at a time per versioned agent session.
Start a new phase when its purpose, primary focus, or bounded slice objective changes.
A focus-only change repeats the workflow name and is a phase boundary, not a workflow
switch. A momentary shift in emphasis is not a phase.
A renewed slice may repeat both workflow and focus, but it must close the prior slice,
change the objective, and state the new fact that justifies another clock.
An orchestrator may switch or renew at a planned checkpoint, after a concrete evidence
checkpoint, on a user request, or because the active premise was falsified.
It closes the old phase first with status, evidence, stop reason, and next action; then
it declares the new workflow, primary focus, objective, expected output, validation,
kill condition, fallback, start, and deadline.
It does not relabel mixed work after the fact.

Sessions 001–008 predate this workflow vocabulary.
Their v2 phase rows are explicit retrospective reconstructions from the durable session
record, not evidence that those workflows, focuses, clocks, or transitions were declared
contemporaneously. Current and future phases are declared before work begins.

The normal research cadence is not a mandate to traverse every workflow:

```
W1 research-survey ──> W2 factual-review ──> W3 insight-iteration
                                               │
                         missing reusable tool v
W4 process-review ──> W7 pipeline-improvement ──> W2 ──> W6 research-loop
        │                    │                              │
        └─ accepted repair ──┘        W5 efficiency-loop ──┘
                         promoted/high-risk result ──> W2 ──> W3

launch/checkpoint ────> W10 review/planning/oversight ──> coordinated parallel work
W1–W9 terminal work ──> W10 terminal closeout ──────────> selected coordinator
confirmed defect wave ──> W9 remediation ────────────────┘

result by others ──> W1 import ──> W2 validate ──> publish ──> answer the author
```

At any checkpoint, the human operator may choose the next phase, narrow the question, or
stop. Long autonomous sessions use the same rule; autonomy changes the duration and
controller, not permission to blur contracts.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
