# Packing Development Guide

This is the engineering entry point for `packing/`. Read [`TUTORIAL.md`](TUTORIAL.md)
for the mathematics, [`SYNOPSIS.md`](SYNOPSIS.md) for research status, and
[`campaign/README.md`](packing/campaign/README.md) before operating the research loop.
This guide owns runtime support, code placement, validation, and refactoring practice.

The governing rule is assurance proportional to reuse and consequence.
Shared code and research-state boundaries are designed, typed, tested, and kept easy to
navigate. A retained checker for one value of $n$ may stay direct and specialized.
Do not turn a one-off investigation into a framework without a second real consumer.

## Supported Environment

Python **3.14 is the only supported minor version**. Local development and CI pin the
interpreter to **3.14.7** through `.python-version` and the workflow.
Package metadata, Ruff, and BasedPyright express the broader `3.14`-only compatibility
boundary; `uv.lock` pins dependencies, not the interpreter.
macOS and Linux are supported development hosts.
Pull requests run the bounded Linux fast surface; integration events run the ordinary
full checkpoint on Linux.
Four focused portability checks run on macOS on every event except a stacked pull
request, one whose base is another branch rather than `main`. The Rust search engine
uses the stable Cargo toolchain.

From the repository root, then from `packing/`:

```shell
git submodule update --init --recursive
npm ci --ignore-scripts
cd packing
uv sync --frozen --all-extras --group dev
uv run --frozen --all-extras --group dev python --version
uv run --frozen --all-extras --group dev packing-validate --fast
```

The submodule command initializes `vendor/kpress`, the local dependency uv needs before
it can sync the environment.
`npm ci` installs the pinned Node tools the browser-floor step runs; without them that
step fails. `make hooks-install` runs the same install and then the Git hooks.
The version command must report Python 3.14.7. Do not run a bare `pip install`, commit a
second requirements file, or rely on packages from a global interpreter.
Use uv 0.12 or newer to bootstrap the pinned interpreter; uv 0.8.17 cannot install
CPython 3.14.7 on Linux and reports `No download found for cpython-3.14.7`. Change
dependencies in `pyproject.toml`, regenerate `uv.lock`, and commit both files together.
Use `uv sync --frozen --all-extras --group dev` in CI and when reproducing the locked
development environment; the explicit development group prevents an ambient uv
configuration from omitting the test and quality tools.

The atlas rasters and the composite PDF are drawn by `cairosvg`, which needs the
system’s `libcairo`. CI installs it.
On macOS, `packing-validate` detects Cairo in the default Apple Silicon and Intel
Homebrew prefixes and supplies the corresponding loader path to its child processes,
unless the caller set `DYLD_FALLBACK_LIBRARY_PATH` explicitly.
Direct renderer commands do not pass through the validator; export
`DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib` before running them when Homebrew’s
library is otherwise outside the loader’s path.

### Current memory in bounded diagnostics

`devtools.process_memory.current_memory_bytes()` reads the current process’s resident
bytes on Linux, Windows and macOS. Lifetime peak reporting is separate: releasing a
mapping must lower a current-memory guard even when its historical peak stays high.
On Darwin it queries the calling PID through cached `/usr/lib/libproc.dylib`, reading
`proc_taskinfo.pti_resident_size` as declared in
[Apple’s proc_info.h](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/sys/proc_info.h).
Each query owns a fresh buffer and uses the current PID; the cache holds only the
library binding. Missing libraries or symbols, failed or partial queries, and zero
resident bytes raise `OSError`. Current RSS is distinct from physical footprint and
lifetime peak. The API measures only the calling process, not its children or available
system memory.

The `macos-portability` job requires four successful native memory cases with zero skips
under a one-minute step and a five-minute job ceiling: a positive sample, a
touched/released 96 MiB mapping, an independent `ps` RSS reading, and an installed-SDK
oracle for the structure’s size, alignment, field offsets and widths, flavor, buffer
size and C function signature.
Guzhou0806 contributed the SDK oracle and bounded CI controls in
[PR407](https://github.com/jlevy/squares/pull/407).
`devtools.check_darwin_memory_results` checks the JUnit case identities and results; the
XML remains in the job’s validation artifact.
Native results qualify the tested architecture and SDK only.
Windows tests and mocked failures do not certify Darwin.
The job retains its existing non-gating policy and stacked-PR selection.

### Windows worker supervision

Windows is not a supported development host, and `packing-validate` refuses to run on
it. One tool is the exception: `python -m devtools.supervise_windows` runs a single
command on Windows inside its own Job, measures every process in that Job against memory
guards, and terminates the whole tree when the command exits, times out or crosses the
hard stop. It is opt-in and standard library only, and no gate or research workflow runs
through it. [Windows owned-Job supervision](packing/devtools/windows-supervision.md) is
its guide: outcomes and exit codes, the hard stop, review mark and host floor with their
defaults, and the two private Windows interfaces it relies on.

Its native code runs only on Windows, so its own workflow, `Windows supervision`, runs
the three native cases on `windows-latest` whenever the tool, its test or the locked
environment changes.
That workflow sits outside `packing-required` and the pull-request wall budget, under a
five-minute `timeout-minutes` ceiling.

## Code Maturity and Placement

The maturity class says how a module is maintained, not how important its mathematics
is.

| Class | Location | Contract |
| --- | --- | --- |
| **E0 scratch** | Untracked scratch space or the repository `attic/` | Optimize for learning. Do not import it or cite it as evidence. Delete it or promote it when the investigation ends. |
| **E1 retained case code** | `cases/<case>/` | Scope the code to a named $n$, source, theorem, hypothesis, or experiment. State its evidence limits and retain enough input and output for replay. General APIs are optional. |
| **E2 reusable research code** | `src/sqpack/research/` and shared helpers such as `workers.py` | Serve multiple research loops through typed contracts, deterministic tests, explicit errors, and case-free policy. Optimize only from representative measurements. |
| **E3 trust and persistence code** | `src/sqpack/field.py`, `verify.py`, `witness.py`, `src/sqpack/campaign/`, and `src/sqpack/cli/` | Meet E2 expectations plus independent or mutation checks, tested failures, atomic durable writes, and fail-fast persisted-format handling. Campaign and CLI modules are repository applications, not general library APIs. |

Developer infrastructure has its own explicit locations:

- `devtools/` contains repository checks, renderers, schema validation, and negative
  controls. It is not an application API.
- `benchmarks/` contains performance probes whose purpose is measurement, not pass/fail
  correctness.
- `tests/` contains fast behavior, architecture, and CLI contracts.
- `sqsearch/` contains the Rust screening engine.
- `campaign/`, `frontier/`, `atlas/`, and `golden/` contain research state and retained
  evidence, not importable implementation code.

Dependencies flow toward more foundational code:

```text
cases/ and devtools/ ──> sqpack.research ──> sqpack foundations
      campaign app ────> foundations and retained campaign state
           CLI app ────> foundations and named cases/devtools subprocesses
```

`tests/test_module_boundaries.py` enforces the important edges and rejects Python left
in the old top-level, `tools/`, `campaign/`, or `sqpack/` implementation locations.
Reusable foundations, research modules, and campaign code may not import or name a
process dependency on `cases` or `devtools`. The outer validation CLI intentionally
starts named case and developer-tool modules in subprocesses; the architecture test
inventories those string edges as well as Python imports.
A case may consume a maintained API; the maintained API may not grow a Trump-, Göbel-,
checkpoint-, or single-`n` exception to accommodate it.

The four installed commands operate on repository-owned state, so they require a valid
`packing/` checkout.
Source and editable installs locate that checkout directly; a non-editable installation
can use the current checkout or set `PACKING_PROJECT_ROOT` explicitly.
A missing or malformed project root is a hard, actionable error.
Importing reusable `sqpack` modules does not require repository state.

Promote E1 code only after identifying a shared contract and a second real consumer.
Copying ten clear lines twice is often cheaper than inventing an abstraction whose
policy is still changing.
When a supposedly reusable path loses its consumers, demote or remove it instead of
preserving an empty layer.

## Command Surfaces

The installed commands are:

| Command | Purpose |
| --- | --- |
| `packing-validate` | Read-only project validation, focused selection, and machine-readable summaries |
| `packing-campaign` | State-machine operations for preregistered numerical rounds |
| `packing-ledger` | Check campaign invariants and freshness, or atomically render the generated ledger |
| `packing-witness` | Inspect, numerically check, or formally verify a portable packing witness without changing it |

Run `COMMAND --help` before using a command in automation.
A maintained CLI must parse arguments before doing work, keep data on stdout and
diagnostics on stderr, return a nonzero status for partial or complete failure, and
expose JSON or JSONL when its output is a data contract.
Names should say what the command does without directory context.

Use these verbs consistently:

- `check` reads and compares without changing durable state; for a packing witness it
  reports numerical assurance and the actual arithmetic, precision, and tolerance;
- `verify` is reserved for a formal decision from exact arithmetic, a rigorous
  certificate, or a complete proof;
- `replay` validates retained output without rerunning the producer;
- `render` regenerates a derived view atomically;
- `run` performs the declared experiment or workflow;
- `update` replaces a reviewed golden or source-of-truth artifact.

CLI modules adapt typed operations; they do not carry a second implementation of the
algorithm. Use argument-vector subprocess calls, never shell interpolation, for normal
process execution.

## Validation Loops

<a id="validation-tiers"></a>

A **tier** selects validation steps; a **lane** selects tests within a behavioural step.
The
[validation efficiency plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
owns the current work on cost, naming, and checkpoint placement.

Use **PR fast surface** for `--fast`, **full checkpoint** for the default command, and
**deferred checkpoint** for the steps outside PR fast coverage.
The advisory `Deferred checkpoint` workflow runs those steps.
**Golden rebuild** means `--deep`, which also regenerates expensive golden producers;
**strict checkpoint** means `--strict`, which includes that rebuild and refuses skipped
checks. The deferred workflow does not pass `--deep`; its filename and label remain
`deep-gate`.

Run focused/edit checks during ordinary work.
Before a push to a draft pull request, run the edit or records tier and the tests the
change directly affects, then let hosted CI gate the draft
([below](#hosted-ci-gates-a-draft-pull-request)). Use the hosted checkpoint when the PR
is ready for final review and repeat checks whose evidence later changes invalidate.
Record the checked source and base, selected steps, and failures or skips.
Expensive final evidence must not delay every editing cycle, but a green fast surface
alone is not full pre-merge evidence.

### Hosted CI gates a draft pull request

**For a draft pull request, hosted CI is the full test gate.** The owner decided this on
22 October 2026, in conversation with the coordinator, in place of the rule that the
local `--push` tier runs before any push:

- **Before a push to a draft:** run `--edit` for a code change or `--records` for a
  record change, plus the tests the change directly affects.
  Those take minutes. Then push.
- **Hosted CI is the gate.** A draft may be red.
  Marking a pull request ready for review, and merging it, both need green hosted CI on
  the head: `packing-required` and `pages-required`.
- **Full local validation is selected work**, for a research checkpoint, reproduction,
  or evidence absent from hosted CI. Do not repeat the hosted gate locally merely
  because a PR is ready to merge or a session is ending.
  Record the missing evidence that justifies a local full run.
- **`--push` stays available** as a local option, and is recommended before a push
  straight to a non-draft branch, where no draft stage absorbs a red run.

During hosted validation, review changes and monitor the PR’s base and mergeability as
well as its check statuses.
Resolve conflicts as soon as they appear.
A green check on an older head is not evidence for the current branch.
After merge, distinguish artifact publication from the live deployment audit; report a
failed audit even if pages load.
The
[release latency audit](docs/project/reviews/review-2026-10-22-ci-release-latency.md)
records measured setup, rendering, deployment, and verification costs.

The reason is what the two routes cost on the same suites.
On the shared four-core host the `--push` tier took 30 to 65 minutes and often reached
its 30-minute step ceiling, so a push waited on a local run that could end in a timeout
rather than a verdict.
Hosted CI runs those suites as four parallel shards beside the other six jobs, and took
a median 12.5 minutes over the 32 runs from 21 October to the decision.
Running the local tier first paid the longer cost and then the shorter one, the
serialisation
[OR-3](operating-rules.md#or-3-never-wait-on-a-gate-with-nothing-else-in-flight-run-ci-beside-the-research)
already warns against, at the iteration-rate price
[OR-14](operating-rules.md#or-14-a-development-cycle-is-never-artificially-slow) counts.

The decision moves where a draft’s tests run, not what a merge needs.
The pull-request surface is unchanged, and the full checkpoint before final review still
stands, as [the deep gate](#the-deep-gate-the-deferred-surface-before-the-merge) and
`OR-13` say.

### The tiers

| Tier | Who runs it, and when | Steps | Ceiling | Cost when last measured |
| --- | --- | ---: | ---: | --- |
| `--records` | contributor, before touching a registry, and before a draft push of a record change; also every pull request | 51 of 109 | 300 s | 11.0 s |
| `--edit` | contributor, in the edit loop, and before a draft push of a code change | 67 of 109 | 240 s | 59.4 s |
| `--push` | contributor, optional: not required before a draft push, which hosted CI gates; recommended before a push straight to a non-draft branch — affected edit-tier prerequisites and reachable quick tests (`--since`), and the added-blob guard against that base; add `--include-reachable-slow` for selected slow tests | varies with the diff | 1800 s | 30 to 65 minutes on the shared four-core host by 2026-10-22, often at its ceiling ([above](#hosted-ci-gates-a-draft-pull-request)); large implicit selections run after prerequisites, subject to the load lock, see below |
| `--fast` | contributor, at a block boundary; the union of the ten tiers below | 96 of 109 | 600 s | record cleared 2026-09-07 when the corpus widened; 229.1 s locally, only the ceiling applies |
| `--checks` | **CI, on every pull request**, in the `validate` job | 70 of 109 | 150 s | 103.70 s, the geometric mean of thirty-three hosted readings on 2026-09-30 and 10-01, with the band 59.4–137.1 s (2.31x) the runner pool spanned on unchanged steps; the 114.34 s two-attempt record stays in the register as history |
| `--frontend` | **CI, on every pull request**, in the `frontend` job, concurrently | 4 of 109 | 165 s | 104.74 s, the geometric mean of 32 hosted readings from 27 to 30 September (70.97–134.86 s, 1.90x); 85.25 s from two readings stays in the register as history |
| `--typecheck` | **CI, on every pull request**, in the `typecheck` job, concurrently | 1 of 109 | 130 s | 86.71 s, the geometric mean of 174 hosted step walls from 2 to 4 October on 17 branches, with the band 54–123 s that its two runner regimes span; the 111 s ceiling it replaced was breached by 3–6% of runs with zero findings, and the 76.5 s eighteen-reading record stays in the register as history |
| `--geometry` | **CI, on every pull request**, in the `geometry` job, concurrently | 9 of 109 | 180 s | 98.07 s, the geometric mean of fourteen hosted readings, with the band 58.75–116.19 s that its two runner regimes span |
| `--suite-a` | **CI, on every pull request**, in the `suite-a` job, concurrently | 1 of 109 | 335 s | 180.84 s, the geometric mean of 160 hosted readings on 2026-10-09, 92.84–250.54 s (2.70x), a point record because that spread is wider than a band may be; the 114.58 s record of 2026-10-01 and its band stay in the register as history |
| `--suite-b` | **CI, on every pull request**, in the `suite-b` job, concurrently | 1 of 109 | 360 s | 215.82 s, the geometric mean of 171 hosted readings on 2026-10-09, 124.82–327.07 s (2.62x), a point record; the 114.38 s record of 2026-10-01 stays as history |
| `--suite-c` | **CI, on every pull request**, in the `suite-c` job, concurrently | 1 of 109 | 360 s | 190.24 s, the geometric mean of 164 hosted readings on 2026-10-09, 108.29–294.60 s (2.72x), a point record; the 132.05 s record of 2026-10-01, the 102.94 s thirty-one-reading record and the 88.59 s first reading stay as history |
| `--suite-d` | **CI, on every pull request**, in the `suite-d` job, concurrently | 1 of 109 | 335 s | 183.08 s, the geometric mean of 167 hosted readings on 2026-10-09, 90.60–288.47 s (3.18x), a point record; the 104.95 s first four-shard reading of 2026-10-01 stays as history |
| `--sweeps` | **CI, on every pull request**, in the `sweeps` job, concurrently | 5 of 109 | 200 s | 101.51 s, the geometric mean of six 4-of-80 hosted readings (66.36–130.77 s, spread 1.97x); the 119.72 s seven-reading mean and PR 180’s 138.84 s predecessor remain in the register as history |
| `--measure-verifier` | **CI, on every pull request**, in the `measure-verifier` job, concurrently | 3 of 109 | 90 s | 72.83 s, the geometric mean of ten hosted readings on 2026-10-11, 59.12–90.06 s (1.52x), the first cohort of the three-step tier (`think-th8p`); the native n17 branch-and-bound step joined it after a cold 52.83 s inside `--checks` |
| *(workflow step)* | **CI, on every pull request**, in the `validate` job before `--checks`: the added-blob guard with the pull request’s own base and head SHA (`OR-18`); `--push` runs the same guard locally | 1, outside the registry | 30 s, the guard’s one deadline for the whole check, with `timeout-minutes: 1` on the step | locally on 2026-10-22 at load 2, compressing each new blob and packing the range: 3.5 s for #665 (102 MiB of new content), 7.8 s for #580 (196 MiB), 9.6 s for #474 (the largest pack, 45.4 MiB) and 18.0 s for #461 (446 MiB, the largest merge into `main`); the pack is 0.3 to 2 s of it on every CPU, and pinning it to one thread adds at most 1.5 s, on #474 (review K of #406). With a branch’s objects still loose in a working clone, #474 took 17.8 s, so run `git gc` before `--push` on a large branch. `--census 150` replays the merges back to #426 in 214 s. Hosted, 1.35 s and 232,934 bytes for #406 at `9b9f77c` (run 39854000601) |
| *(no flag)* | Full checkpoint before final review and at block close; main, dispatch, and daily CI | 109 of 109 | 3600 s | integration, serial quick suites and ten deferred workers; new whole-wall measurement pending |

Step counts describe the current 109-step registry, read from the validator’s canonical
selection API on 2026-10-15. Its ten PR partitions cover all 96 fast steps.
Dated costs retain their measured source and resource shape; they are not fresh
measurements of the new scheduling.

The ordinary n17 kernel verifier adds a third step to `--measure-verifier`. The hosted
workflow prepares its cold build separately under a provisional 600-second ceiling,
reuses dependencies keyed by the compiler, lockfile and crate tree, and reruns native
controls and live lint probes.
Its warm commands each have a 120-second limit; the verifier tier retains its 90-second
wall ceiling. The first hosted measurement of the expanded tier is pending.

`--geometry`’s recorded cost is the geometric mean of seven readings at the reference
shape. The earlier four-reading baseline remains in the register’s history.
The superseded `--suite` tier’s final record was a single reading: merging PR 137
brought sixteen test files and the threshold work four more, taking that quick selection
from 4,283 tests to 4,639.
[run 34326478984](https://github.com/jlevy/squares/actions/runs/34326478984) cost 183.44
s where the previous 118.72 s mean would have failed the drift rule at 1.55x. Nothing
regressed: no test’s `call` phase reaches the per-test backstop, and the growth is in
the count. The 275 s ceiling is 1.499x of that reading, just inside the drift rule, and
the earlier mean of two 2026-09-08 readings —
[158.64 s](https://github.com/jlevy/squares/actions/runs/34285770932/job/102260892830)
and
[88.84 s](https://github.com/jlevy/squares/actions/runs/34288782986/job/102270405743),
whose 1.79x spread was runner variation rather than a code speedup — stays in the
register as history of the previous selection.

The unsplit lane later grew to 6,096 passing tests and exceeded its 275-second ceiling
twice, at 280.83 seconds and 278.93 seconds on exact-head hosted runs.
The second run also reported six skips.
Changing only xdist’s scheduler did not recover the target: the local default measured
302.70 seconds, `loadscope` measured 318.54 seconds, and `worksteal` measured 323.69
seconds. The latter two were rejected as 5.2 and 6.9 percent slower than the default.

The current surface therefore runs pre-collection shards, four since 2026-10-01.
`devtools.suite_files` packs recorded per-file costs longest-first across them; a file
absent from the record uses a stable `crc32(path) mod 4` fallback.
Each file belongs to exactly one shard and each runner imports only its own files.
The shard jobs retain full Git history for history-reading tests, but none installs Node
or a browser.
Browser-floor liveness runs under `--frontend`, on the runner that owns the
pinned Node toolchain.
`site table layout in Chromium` runs its declared test modules on the runner that
installs pinned Chromium.
Browser navigation and functional pixel/layout checks, including the atlas’s readable
drawing sizes and interactions, run in parallel with file-based distribution, except for
the forwarder module.
After those workers exit, all 51 forwarder cases run serially in a fresh pytest process.
The four native-frontier HTTP load-budget cases then run in another serial process,
without xdist workers; each checks JavaScript and no-JavaScript contexts under the same
assertions and budgets.
Those five processes, the xdist workers and the two serial commands, share one render of
each site page for the length of the step: `SQPACK_SITE_RENDERS` names a directory the
step creates and removes, the first process to ask for a page renders it under a lock,
and the rest read it back with the asset files the render added or its text names
(`tests/site_renders.py`, think-w5cx). A plain `pytest` run sets nothing and renders for
itself. The step also writes a run marker into that directory and names it in
`SQPACK_SITE_RENDERS_RUN`, and a test process refuses a directory whose marker is not
the one it was given: never point `SQPACK_SITE_RENDERS` at a kept directory, since a
kept render is not checked against the tree it is read in.
The step’s output ends with what was rendered once, how often a render was read back and
how long processes waited on another’s render; `python -m devtools.site_render_costs`
prints what one render of each page costs.
All three phases share the step’s original total timeout.
They launch Chromium with `--font-render-hinting=none`: the headless shell hints text at
`HINTING_FULL` by default, which on Linux rounds every glyph’s advance to a whole pixel,
and the pins were read on macOS, where nothing is hinted ([D-513](defects.md)). All
three phases require Chromium and fail rather than skip when it cannot launch, because a
skip on that runner is a hole in the surface.
Each shard writes a per-file cost report beside its JUnit and timing artifacts; the
recorder accepts complete coherent cohorts and rejects failed, partial, duplicated,
coverage-mismatched, and mixed-provenance evidence, and a cohort recorded at one shard
count may be packed into another, which is how the lane is repartitioned.
The current declared ceilings are 335 seconds for shards A and D and 360 seconds for B
and C, raised for the moment on 2026-10-09 by the owner’s decision and selected on
purpose as `OR-17` requires; `think-2hm6` tracks the structural fix (a fifth shard, slow
modules moved off the pull-request surface on their own measurement, or cheaper modules)
that brings them back down.
The lane had outgrown the four ceilings: its recorded cost went from 1,213.6
test-seconds on 2026-10-01 to 3,178.9 on 2026-10-09, and of 1,328 hosted shard readings
from 2026-10-07 to 2026-10-09, every test green, 944 were over their ceiling and three
shard D walls (288.47 to 300.27 seconds) were over the twice-the-ceiling hang detector
and failed their jobs.
Each pair of shards the partition plans alike shares a ceiling: the slowest reading
either gave in that window plus at least 10%, rounded up to five seconds — 300.27
seconds on shard D for A and D, 327.07 seconds on shard B for B and C. The suite jobs
run only on pull requests, where a ceiling breach has been advisory since 2026-10-05, so
what the raise moves there is the fail bound, the hang detector at twice the ceiling:
from 286 to 670 seconds for A and D and from 336 to 720 seconds for B and C. Each tier’s
record was re-taken from that day’s readings, so every ceiling stays within the
register’s 2x of its record; the day’s spread, 2.62x to 3.18x, is wider than a band may
span, so the records are points, and a few of the day’s own readings fall outside their
0.6x–1.5x window (shard A’s 92.84-second low, for one), which prints a stale or drift
warning on a pull request and would fail off one at the reference shape.
`think-e5y4` folds the window sampling and the per-shard growth behind these records
into `read_tier_walls` and `suite_files`. Before that the ceilings were 143 and 168
seconds, raised from 131 and 154 seconds on 2026-10-05, with `frontend` (150 to 165
seconds) and `checks` (140 to 150 seconds), by the owner’s decision under `think-p684`:
PR 347 adds 133.9 recorded test-seconds to the lane, about 10%, and 16 of 24 of its
stack’s cohorts put a job over a ceiling against 2 of 27 on `main`, every test green.
The 12-second per-test wall, the 45-second per-test hang, and the planning capacities
are unchanged.

The frontend browser runner builds one page and runs eight isolated browser contracts.
The gate permits two contracts concurrently when the CPU count and outer job count leave
room; otherwise it uses one.
Both routes run the same checks and propagate failures.
For a same-host comparison, run `python -m workbench_tools.check_frontend --workers 1
--timings PATH` and then `--workers 2` with a different receipt path, using the project
interpreter. Receipts include per-check times and source identity.
The
[PR 246 integration review](docs/project/reviews/review-2026-09-29-native-rectangle-contract.md#end-to-end-integration-review)
records the initial comparison; it does not change the frontend gate’s thresholds.

The first PR 188 integration run at exact head `c5a33270` measured 84.00 and 143.98
seconds, respectively, over the complete 6,345-item quick selection: 2,362 passes in
suite A, and 3,977 passes with 6 skips in suite B. `c4f0660d` rebuilt the cost record
from same-speed cohort 35175474610 and rebalanced the shards.
At exact head `be28ad5a`, run 35182460400 then set the current records.
Suite A records 109.92 seconds, the geometric mean of 81.26, 133.91 and 122.06 seconds
over attempts 1–3, with 3,422 tests passing each time.
Suite B then read 125.16 and 124.40 seconds over attempts 2–3, with 3,008 passes and 6
skips; attempt 1 is excluded because a gate-budget test failed there.
On 2026-09-21 that record failed its own stale rule at 0.59x, and three runs of one
byte-identical shard that day settled why: 73.90, 74.98 and 133.81 seconds, on 240.2,
240.2 and 449.9 test-seconds of accumulated test time, with 3,140 passes and 6 skips
every time. The tier has no cost, it has a distribution 1.81 times wide, and a record
built from one cohort of it starves whichever rule it is not next to.
Suite B now records 102.91 seconds, the geometric mean of all five readings at the
reference shape, and its ceiling came down with it — from OR-14’s 180-second
pull-request wall to 154 seconds of its own, which is where the drift rule already sits.
The `c5a33270` readings, the `be28ad5a` record and the predecessor PR 175 geometric
means remain in the budget register as history.

Before the reconciliation runs, `--sweeps`, `--checks`, and `--frontend` had no current
recorded cost. The corpus widening of 2026-09-07 invalidated the first two baselines.
Two of the sweeps tier’s four steps were split that day, so the tier those readings
measured no longer exists.
The `checks` record was cleared the same day and by its own rule firing rather than by
hand: at n = 1..324 the tier ran 189.09 s against a recorded 99.39 s — 1.90x, where 1.5x
fails — and the gate’s verdict named `exact verification` as 133.4 s of it.
The grid replay inside that step was the corpus-scaling member and is now deferred; the
[readings are retained](packing/benchmarks/gate-cost-at-324/README.md).
Two PR 160 attempts then measured `--checks` at 197.56 s and 195.15 s against its 195 s
ceiling. The second run spent 132.21 s in exact verification, 106.34 s in BasedPyright,
62.74 s in the soundness perimeter, and 37.31 s in the browser floor.
The browser floor and the new full-page accessibility check now form `--frontend`,
leaving every verdict in `--fast` while removing that work from the saturated queue.
At that point, the first hosted run of each changed partition supplied its new baseline.
The table above now carries those readings; the final reconciliation head must refresh
any entry whose topology changed.
Splitting the partitions did not end the overruns.
After `main` merged into the stack, #160 read 200.68 s and 199.74 s at `72629c03`.
`think-lrs0` records three causes:
- runner speed, which moved every step of one branch by about 1.3x together;
- the branch cost rollup’s render step, at 45 to 61 s, which `main` fixed at `65a5c001`;
- type-floor time from the Python #160 adds.
  With `main`’s fix merged, #125 read 146.04 s of 195 s at `bca21da0` (run 34923097435).
  #160 has not been re-read since, and `think-lrs0` stays open until it is.
  [D-472](defects.md) retains the calibration history, and `think-be1s` tracks the band
  representation.

**The pull-request surface is `--checks`, `--frontend`, `--typecheck`, `--geometry`,
`--suite-a`, `--suite-b`, `--suite-c`, `--suite-d`, `--sweeps`, and `--measure-verifier`
together, run as ten concurrent CI jobs**, so a pull request waits for the longest part
rather than for their sum.
All ten feed the stable `packing-required` aggregate context.
Repository protection settings determine whether GitHub requires that context before a
merge. `test_the_pull_request_jobs_partition_the_surface` reads the workflow and checks
that they are pairwise disjoint and that they cover every step of `--fast` — so the
split cannot lose a check the way a set of independent filters could.

The four behavioral shards use a source-bound file-cost record and deterministic
partitioning weighted by the planning capacities 131/154/154/131, which were the live
ceilings when the four-shard partition was first recorded on 2026-10-01; the frozen
weights define the measured assignment, and the ceilings are enforced separately.
Each test file belongs to exactly one shard.

The fourth shard was added on 2026-10-01, when about 450 tests landed in a day on a
record that no longer named the lane.
The record then packed 433 of 499 test files from a two-shard cohort of 2026-09-30
([run 36728602528](https://github.com/jlevy/squares/actions/runs/36728602528)); the 66
unrecorded files took the path hash, and `crc32(path) mod 3` sent 25 of them, with 106.8
of their 200.0 test-seconds and the lane’s largest new file (`test_overview.py`, 57.5
s), into shard C. The three-shard cohort of
[run 36924379492](https://github.com/jlevy/squares/actions/runs/36924379492) measured
the shards at 410.7, 339.7 and 463.1 test-seconds, 2,701, 2,721 and 3,967 tests, and
121.14, 101.75 and 145.18 s of wall, about 0.30 s of wall per test-second; over the day
shard A read 83.91 to 132.67 s against its 131 s ceiling and failed PR 277 twice with
every test green. Three balanced shards would carry 404.5 test-seconds each: about 121 s
of wall, and 150 to 157 s at the top of the runner band, which is B and C’s ceiling and,
with about 44 s of checkout and setup, about 200 s of job wall against OR-14’s 180 s
outer edge. The record was rebuilt from that cohort into four shards, 278.9 test-seconds
for A and D and 327.9 for B and C, predicting about 84 and 98 s.
`python -m devtools.suite_files check` reports each shard’s unrecorded share against the
tree, and the plugin warns in a shard’s own log when more than a tenth of its files have
no recorded cost; a file added after the record falls to the hash until the next rebuild
from a green cohort’s reports.
The third shard supplied capacity after
[run 36735084578](https://github.com/jlevy/squares/actions/runs/36735084578) measured
156.19 and 165.06 seconds for the two-shard partition: their combined 321.25 seconds
left less than one second against the combined ceilings.
The first three-shard cohort,
[run 36739024277](https://github.com/jlevy/squares/actions/runs/36739024277), passed
7,958 behavioral tests with seven skips at 65.67/104.65/88.59 seconds.
These are hosted observations, not a controlled speedup estimate.
Calibration tightens shard A while preserving the observed file assignment.
The unchanged shard A then passed the same 2,213 tests with seven skips in 110.09
seconds in [run 36740609969](https://github.com/jlevy/squares/actions/runs/36740609969).
Its declared timing band retains both observations, 65.67–110.09 seconds, with a
geometric mean of 85.03 seconds; its absolute limit remains 131 seconds.

The merged [PR95](https://github.com/jlevy/squares/pull/95) implementation pools the
known-best census and prospective-atlas rebuilds through the shared worker policy.
Integration CI also caches the Cargo registry, git cache, and engine target directory;
Cargo still checks and builds the selected source with its locked dependencies.
These reduce repeated work without changing the partition or treating a cache hit as
validation evidence.

These dated observations include hosted setup and are not controlled speedup
comparisons:

| Surface | Observed wall time | Run |
| --- | ---: | --- |
| PR fast surface | 2m22s; four Linux jobs 1m58s–2m15s | [34023121156](https://github.com/jlevy/squares/actions/runs/34023121156) |
| Full main checkpoint | 27m33s; integration 24m19s and exhaustive 27m28s concurrently | [34025346801](https://github.com/jlevy/squares/actions/runs/34025346801) |
| Deferred checkpoint | 27m01s; deferred checks 12m32s and exhaustive 26m53s concurrently | [34028227026](https://github.com/jlevy/squares/actions/runs/34028227026) |

All three runs are from 2026-09-06. The durations are observations, not necessary lower
bounds or enforced tier baselines.
The [tier table](#the-tiers) lists the current declarations and identifies the entries
that still cite the predecessor topology pending the exact reconciliation run.

### The pull-request wall

A tier clock and a pull-request wall are different measurements.
Tier clocks begin when `packing-validate` runs.
The `pull_request_walls` register measures from the workflow run’s start through the
start of the wall-check step inside its required aggregator, `packing-required` or
`pages-required`. That includes prerequisite queues, checkout, setup, work, artifact
transfer, and the aggregator’s queue, result assertion, blobless checkout, and pinned
Python setup; it excludes the wall check itself and subsequent teardown.
If GitHub withholds the running step’s timestamp, the live check can instead use its own
process invocation time as a labeled conservative upper bound.
This requires the matching run, attempt and aggregator, complete prerequisites, and
ordered timestamps; it can charge extra wall time but cannot reduce the measured wait.
Historical and sample measurements continue to use API timestamps.

`packing/devtools/check_pr_wall.py` runs inside both aggregators and judges the wall
against OR-14’s absolute 180-second budget.
Once a pull-request kind (`main` or `stacked`) has at least 15 recorded samples, it also
judges the wall against 1.2 times that kind’s median.
An unmeasurable current run fails closed.
A missing or undersampled median produces an explicit warning while the absolute budget
still applies. Partial reruns, missing jobs or required timestamps, an incomplete
jobs-API page, and non-finite register values cannot produce a passing measurement.

Two causes are not judged at all, when they are the only thing wrong with a run: each
prints `NOT JUDGED`, raises a warning, and exits 0. A prerequisite GitHub cancelled
before any runner took it is `infrastructure`; the aggregator’s result step already
fails on its `cancelled` result.
A later attempt that repeated only the failed jobs is `partial-rerun`: the jobs it kept
report their first attempt’s times, so the attempt has no whole-run wall, and the result
step still requires every prerequisite’s success.
Any other reason left beside either cause keeps the run unmeasurable.

**Both walls are currently advisory under `think-g4n9`.** Each workflow’s entry in
`pull_request_walls` declares its `enforcement`. Absent means `enforcing`: a wall over
the budget or the regression ratio fails `packing-required` or `pages-required`. An
`advisory` entry must also name a `tracking_bead` and an `advisory_reason`, and a wall
over its budget or its regression ratio then warns rather than fails.
The checker prints the same diagnosis, marks the verdict advisory in the log and the
step summary, raises a warning annotation that names the bead, and exits successfully.
Nothing else is relaxed.
Unmeasurable runs, missing prerequisites and malformed register entries still fail, the
tier ceilings are unaffected, and the budget stays at 180 seconds.
`devtools.check_gate_budgets` refuses an advisory wall whose bead is closed or unknown,
and an enforcing wall that still names a tracker.
With no bead store to read, it fails under `CI` and prints a skip note on a local
checkout.

The owner made both walls advisory on 2026-09-17, after five hosted Packing walls on PR
188 read 194, 189, 178, 166, and 216 seconds.
Hosted runner speed varied about 1.6–1.8x on identical code, and the `frontend` job
alone ran 158–180 seconds end to end.
The decision covers the pull-request wall generally, so the Pages wall is advisory too;
it has also read over 180 seconds on PR 188, at 182 seconds in run 35182460356.
`think-g4n9` switches both walls back to enforcing once five consecutive exact-head
hosted runs hold both walls at or under 180 seconds.
Five is the planned default, and `think-g4n9` owns it.

On a push to `main`, the integration job, serial quick-suite worker and ten dedicated
workers run the complete post-merge surface.
Each run executes its selected checks, even when the pull-request checks already passed.
`integration-suites` owns the four quick Steps at their existing process shape and
strict per-test limits; the integration job skips exactly those Steps and the deferred
workers’ Steps. The native aggregate requires every owner.
This adds one complete browser bootstrap and artifact cycle; its whole-job cost is
recorded with the other post-merge walls.
The named PR tier commands and their ceilings remain unchanged.

### A job no runner took

GitHub cancels a queued job it cannot hand to a hosted runner (“The job was not acquired
by Runner of type hosted even after multiple attempts”), and the run goes on without it.
On 2026-10-05 from about 19:17 UTC this happened to 96 jobs after 15 to 35 minutes
queued (run 37362926042), and the pull requests read red with no test failed.
Three things answer it:

- `packing-required` and `pages-required` still fail on the `cancelled` result, since a
  required check does not go green on work that never ran, and then print
  `FAILURE CLASS: infrastructure` with one `Infrastructure` error annotation per
  prerequisite that never acquired a runner.
- `pages-required` runs under `!cancelled()`, as `packing-required` has since `D-380`,
  so a superseded run no longer queues an aggregator against its cancelled jobs.
- [`rerun-starved.yml`](.github/workflows/rerun-starved.yml) re-runs the failed jobs of
  a starved run once. [`rerun_starved.py`](packing/devtools/rerun_starved.py) decides
  from the API’s JSON and writes every condition to the step summary.
  The run must be a pull-request or push run, concluded `failure`, on its first attempt,
  with a job cancelled without a runner, and with no newer run of the workflow for the
  same commit, or for the same branch and event.
  The last condition exists because a re-run joins the run’s concurrency group, and
  re-running an older pull-request run would cancel the newer push’s run.
  Do not re-run such a run by hand while the pool is not assigning runners; every hand
  re-run on 2026-10-05 between 19:48 and 20:39 was cancelled or still queued at 20:45.

### The behavioural lanes

`QUICK_TESTS`, `SLOW_TESTS` and `EXHAUSTIVE_TESTS` in `sqpack/cli/validate.py` are
marker expressions over `slow` and `exhaustive_exact`. They are **complements**: every
test satisfies exactly one, so no test can be in two lanes and none can be in zero.

| Lane | Marker | Tests at last count | Runs in | Bound |
| --- | --- | ---: | --- | --- |
| quick | neither | 9,389 file-shard tests (9,193 passed; 196 skipped) | PR fast surface: file shards in `suite-a`, `suite-b`, `suite-c` and `suite-d`, browser-floor liveness and the site table layout in `frontend` | fails a test whose `call` phase reaches 12 s |
| slow | `slow` | 97 | full checkpoint, under xdist in CI | fails a test whose `call` phase is under 1 s |
| exhaustive | `exhaustive_exact` | 55 | its own CI job | its own 3600 s budget |

The quick file-shard count is from the three shards’ per-file reports in run 36924379492
on 2026-10-01, before the fourth shard was added; the separate browser-floor controls
are not included in that count.
The slow and exhaustive counts are `--collect-only` readings from 2026-09-08 against the
n = 1..324 corpus. These are measurements rather than fixed membership; marker
expressions determine the three lanes, and counts move with the corpus.
A stale quick count in this table is how [D-488](defects.md)’s cause stayed invisible,
since the tests grew and the budget bounding them did not.
[Main run 34025346801](https://github.com/jlevy/squares/actions/runs/34025346801)
reported 2,197 quick and 95 slow on 2026-09-06, before the corpus expansion of
2026-09-07. The marker expressions determine current membership.

**The slow lane’s xdist is conditional on the shape it is run in.** Both lanes size
their workers as `cpus - jobs + 1`, so the two CI jobs that carry the slow lane run it
at three workers on four cpus, while `packing-validate` with no `--jobs` defaults jobs
to the cpu count, leaves one worker, and runs the lane in a single process exactly as it
did before [D-484](defects.md).
The change bites only where `--jobs` is below the cpu count, so the default local full
gate is unimproved. The 718.52 s against 1020.77 s that argued for it was measured at
four workers, a shape no gate runs; at three workers on a contended box the same tests
were 795.11 s, about 1.28x.

**Both bounds are enforced, in opposite directions.** A quick test that grows past the
ceiling fails the pull request in the week it grows; a deferred test that drops below
the floor fails the deep surface until its marker comes off.
That is what makes the split a rule rather than a hand-maintained list — the failure
mode `D-466` records.

### The deep gate: the deferred surface, before the merge

The deferred checkpoint runs slow behavioural tests, exhaustive exact tests, negative
controls, the n=40 rigidity replay, the whole known-best atlas rebuild, the whole
single-square translation escape screen, and the whole exact rational grid replay.
T-024 and T-026 add four exact dilation-limit replays at 720 and 1440 steps, and
`think-bgkz` adds the exact re-derivation of the regularized atlas views.
Together with the full measure-verifier controls, these are the thirteen Steps outside
the [PR fast surface](#validation-tiers).
[D-470](defects.md) records why checking them only after a merge is insufficient: a
stale certificate test left main red across three merges despite green PR checks.

The deferred workflow resolves one immutable checkout and distributes the work over ten
jobs: a slow-test job, a screen job, a regularized-views job, three exhaustive-test
shards, and four groups of whole deferred checks.
Exhaustive shards partition test files using retained costs; new files receive a
deterministic assignment.
Every shard keeps the same exhaustive marker and complete test bodies.
`deep-gate-required` waits on every job and the source resolver; a missing, skipped or
unsuccessful prerequisite fails the aggregate.
Timing artifacts have distinct job names and record the checked-out commit.
For a dispatched PR, that resolved merge commit can differ from the workflow dispatch
ref; the checkout receipt identifies the source actually validated.
Main, daily and manually dispatched packing validation use the same deferred groups.
Their separate `post-merge-required` aggregate requires the integration job, the serial
quick-suite worker and all ten deferred workers to succeed; the ten-job PR aggregate
remains separate.

The last three joined on 2026-09-07 because the corpus tripled, not because the gate
changed its mind about them.
At n = 1..324 the escape screen measured 766.26 s and `build_known_best_atlas --check`
691.19 s of a 703.28 s step, against a 210 s ceiling on the job that carried both.
`exact rational grid replay` is `devtools.check_basic_bounds` run whole, at 34.81 s
inside `exact verification` — the one member of that step that grows with the corpus, in
a `checks` job that had just run 189.09 s against a 195 s ceiling.
[The readings are retained](packing/benchmarks/gate-cost-at-324/README.md).
None left without a stand-in: `known-best atlas records and sample`, `translation escape
screen records and sample`, and the sampled replay inside `exact verification` run on
every pull request, re-derive the whole record layer of each artifact, and rebuild a
fixed, recorded sample of the cases, so per-case geometry is the only evidence that
waits for this surface.

[`deep-gate.yml`](.github/workflows/deep-gate.yml) runs that surface against a pull
request instead. Its selection is the **exact complement** of the pull-request surface,
not a sample of it:
`test_the_deep_gate_runs_exactly_what_the_pull_request_surface_defers` resolves the
workflow’s own commands through `packing-validate --list` and compares the union against
every step no pull-request job runs.
So the pull-request surface and the deep gate together are the whole gate, and another
deferral argued into `test_the_pull_request_surface_defers_only_what_was_measured` fails
until it is added here too.

Each job runs whole steps one at a time, under the wall ceiling `ci_gates` in
[`gate-budgets.yaml`](packing/devtools/gate-budgets.yaml) declares for it.
The four groups and the two pooled solo jobs divide the whole steps this way:

| Deferred job | Steps | Shape |
| --- | --- | --- |
| `deferred-threshold-1440` | threshold dilation-limit record, 1440 steps | `--jobs 1 --inner-jobs 2` |
| `deferred-atlas-grid` | known-best n=1..324 atlas rebuild; finer-net dilation-limit record, 720 steps; exact rational grid replay | `--jobs 1 --inner-jobs 2` |
| `deferred-controls-finer` | negative controls; finer-net dilation-limit record, 1440 steps | `--jobs 1 --inner-jobs 2` |
| `deferred-threshold-720-rigidity` | threshold dilation-limit record, 720 steps; n=40 rigidity bracket still reproduces | `--jobs 1 --inner-jobs 2` |
| `screen` | single-square translation escape screen | `--jobs 1 --inner-jobs 4` |
| `regularized-views` | regularized atlas views re-derive exactly | `--jobs 1 --inner-jobs 4` |

`regularized atlas views re-derive exactly` joined the deferred surface on 2026-10-02
(`think-bgkz`). It runs `devtools.regularize_axis_components --verify-atlas`, which
regularizes every record of the
[derived layer](packing/atlas/known-best/README.md#the-regularized-views) again from its
witness, re-runs both exact verifications, and requires the index and every retained
view to come out byte-identical.
Since 12 October 2026 the layer also draws views by Evan Daniel’s regularizer and by the
grid-slack generator; for each of those the step requires the axis tool’s re-derived
record to equal the `reference` kept beside it, and decides the drawn view again over
the rationals on both maintained routes, with its square count, its identity against the
witness and its shades measured again.
The identity was the costly part until 14 October 2026: `arrangement_gap` compared every
pair of centres exactly, 40 to 68 seconds a view at $n = 182$, $241$ and $297$, and over
the 90 drawn views at #559, 62 of them decided again, the step took 1,410 s of wall at
four workers on a loaded host (#559 review C, C1). It now compares exactly only the
centres that binary64 puts within `nearest_reach` of the nearest, a margin far above
binary64’s error, which always holds the exact nearest and its ties, so the matching and
every measurement are the ones the exhaustive search gives.
The identity at $n = 182$ takes 0.4 s, and the independent checker is most of a drawn
view’s cost. At #559 the whole step then took 325.7 s of wall at four workers, 713 s of
summed drawn-view time and 559 s of record time (measured on 2026-10-14, host load
average 2 to 4), inside its 450 s ceiling.
`think-uomm` holds the hosted reading still owed at this head: the last one, run
38325954699 before the identity was measured again, read 445 s. Its stand-in on every
pull request is the records-tier step `regularized atlas views
match their index`, which compares the same index with the manifest, the witnesses and
the views by digest, reads each other generator’s view against its entry, and holds
every drawn view’s exact side to the witness’s $s_W$ and to the case record’s $U$, in
about two seconds. The tool’s pool follows `PACK_JOBS`.

By 9 December 2026 the layer had grown to 324 records and 91 drawn views, 415 units, and
the step was being killed at the 900 s subprocess timeout on main.
Over the 31 push-event runs on main from 2 to 9 December that were not cancelled it read
511 to 904 s and eight were killed; counting the seven scheduled runs too, ten of 38.
The independent checker was the cost, as above: it tests every pair with no prefilter.
Under a profiler at $n = 260$, on `fractions.Fraction`, it was 75.2 of the 82.4 s of the
drawn view’s decision (92%) and 49.6 of the 64.1 s of the record’s re-derivation (77%);
no other count was profiled.
The atlas paths now ask it for GMP rationals (`ATLAS_CHECK_BACKEND`, `think-2qo6`), the
backend it already offered: the geometry is the same code and every value is still an
exact integer ratio.
`packing/tests/test_rational_witness_independent_contract.py` holds the whole verdict
equal to the `Fraction` one, field by field, on its adversarial catalogue and on the
retained views at $n = 18$ and $26$. Layer-wide, `--verify-atlas` holds only what a
record keeps of the verdict, the boolean and the pair count.
Without the profiler, at $n = 260$ the drawn view’s check went from 68.1 to 22.8
cpu-seconds and the record’s own check from 41.9 to 14.7. On one four-cpu host shared
with other sessions (load average about 5 in both runs), the whole step at four workers
went from 1,514 s of wall and 6,019 s of summed unit time to 597 s and 2,359 s, and both
runs found every record and view identical to the committed layer.

It was measured on 2026-10-02 on a four-cpu host that other sessions were also using, so
read these as upper bounds:

| Workers | Wall | Summed record time | Host load average |
| ---: | ---: | ---: | --- |
| 1 | 814.40 s, 796.84 s of user cpu | 812.8 s | 1 to 5 |
| 2 | 406.32 s | 810.6 s | 4 to 6 |
| 2, as the gate step at `--jobs 1 --inner-jobs 2` | 531.42 s | — | 6 to 10 |
| 4 | 223.35 s | 882.1 s | 1 to 6 |

The work is about 800 cpu-seconds, so the layer’s earlier figure of about five minutes
was a pooled wall rather than its serial cost.
At `--inner-jobs 2` beside the atlas rebuild it would have taken `deferred-atlas-grid`,
475 s on run 36636552951, to about 900 s, its whole ceiling.
So it runs alone at four workers, as the screen does, and its 450 s ceiling is derived
from the four-worker reading until the first dispatch measures it.
The extra runner adds no wall: the longest exhaustive shard, at 957 s, set that run’s
1133 s wall. More workers do not bring it to the pull-request surface either: at the
`sweeps` job’s `--inner-jobs 2` it is about 400 s, twice that job’s 200 s ceiling, and a
tenth pull-request runner at four workers would cost about four minutes of wall with
setup.

The [dated measurement above](#the-tiers) is about 27 minutes.
Both jobs need profiling: improving only the exhaustive job can leave the integration
work on the critical path.
A duration does not establish that the work is irreducible.

**To run it on a pull request, add the `deep-gate` label.**

- The label starts it, and every subsequent push re-runs it, because a label that
  attested to an older commit would be the same stale evidence as the daily backstop.
  **Label last**, when the branch is otherwise ready.
- Without the label every job skips in seconds, so the workflow adds nothing to an
  ordinary pull request.
  It reports one context, `deep-gate-required`, for the reason `packing-required` is one
  context: `D-380` records what a fan-out of separately required checks cost here.
- To run it without touching the author’s labels, dispatch **Deferred checkpoint** with
  `pull_request: <number>`; it checks out that pull request’s merge ref.
  Select the PR head branch as the dispatch ref when the PR changes the workflow: GitHub
  loads the workflow definition from that ref, independently of the checkout selected
  inside its jobs. Dispatching an older main workflow can therefore omit newly added
  checks even while testing the correct PR merge tree.
  Verify both the workflow definition and the selected step union in the final receipt.

**Run the full checkpoint for final review.** A passing PR fast surface and a deferred
checkpoint together cover the ordinary gate when their source and base identities agree.
Request the deferred run when the PR is otherwise ready; subsequent invalidating changes
require fresh evidence.
Pay particular attention when the branch:

- moves a certificate, a retained witness, a rung, or anything under `packing/cases/` —
  the exhaustive tier is what decides those, and it is what `6bd136b0` broke;
- edits `devtools/controls.yaml` or a mutation the negative controls declare (`D-403`:
  stale controls accumulate unseen because they do not run on a pull request);
- touches `devtools/assess_n40_rigidity.py` or `devtools/assess_n5_rigidity.py`, the
  n=40 bracket’s declared inputs;
- adds, removes or could slow a test marked `slow`;
- or changes mathematics rather than prose, which is the blunt version of all four.

**These runs provide advisory evidence.** A reviewer can request and inspect the deep
run before merging, but neither the label nor the dispatch enforces a merge
prerequisite. A dispatch checks out the requested PR’s merge ref; its check run belongs
to the dispatch ref, so reviewers must inspect that workflow run directly.
If `main` moves after a successful run, that evidence does not cover the new combined
tree.

This repository is publicly hosted under a personal account.
[GitHub merge queues](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
require an organization-owned repository (and an eligible plan for private
repositories), so queue enforcement is unavailable here.
The workflow has no `merge_group` trigger.

Future queue adoption would require an eligible repository and a workflow change before
changing protection settings.
GitHub shares required status checks between pull requests and merge groups: every
required context must report on both events.
In particular, `packing-required` currently runs only on pull requests.
A future design must run and aggregate the intended fast and deep checks on merge
groups, while reporting the chosen PR contexts on opening and subsequent updates.
It must also partition the deep work to avoid running the exhaustive tier in both
workflows: adding `merge_group` to `packing-validation.yml` alone selects its complete
post-merge gate, but leaves its PR-only aggregate skipped.
Verify the complete required-context set on both events before enabling the queue.

### What it is allowed to cost

Ceilings are **data the gate reads, not prose in this file**: one entry per tier in
[`packing/devtools/gate-budgets.yaml`](packing/devtools/gate-budgets.yaml), compared
against every whole-tier run’s own wall.

```shell
uv run --frozen --all-extras --group dev packing-validate --budgets
```

Choose the smallest loop that protects the change:

```shell
# Discover the available contracts.
uv run --frozen --all-extras --group dev packing-validate --list

# Records loop: registries, generated views and declared contracts, and no solver.
# The cheapest thing that catches what actually breaks; takes no gate marker.
uv run --frozen --all-extras --group dev packing-validate --records

# Edit loop: everything fast except the broad test suite. Seconds, runs during a gate.
uv run --frozen --all-extras --group dev packing-validate --edit

# Change-reachable push tier: affected edit prerequisites plus reachable quick tests
# (against origin/main, or --since REF). Broad changes may select every quick test.
# Optional before a draft push, which hosted CI gates; recommended before a push
# straight to a non-draft branch.
uv run --frozen --all-extras --group dev packing-validate --push

# Deliberately include reachable slow tests; exhaustive checks retain their checkpoint.
uv run --frozen --all-extras --group dev packing-validate --push --include-reachable-slow

# The pull-request surface: the edit tier plus every behavioral test under the
# per-test ceiling. CI runs it as the ten parts below, one per runner; run it whole
# here, where there is only one machine and nothing to overlap with.
uv run --frozen --all-extras --group dev packing-validate --fast

# The ten parts CI runs concurrently on a pull request. They partition --fast, so
# running all ten is running the surface and running one is running a part of it.
uv run --frozen --all-extras --group dev packing-validate --checks
uv run --frozen --all-extras --group dev packing-validate --frontend
uv run --frozen --all-extras --group dev packing-validate --typecheck
uv run --frozen --all-extras --group dev packing-validate --geometry
uv run --frozen --all-extras --group dev packing-validate --suite-a
uv run --frozen --all-extras --group dev packing-validate --suite-b
uv run --frozen --all-extras --group dev packing-validate --suite-c
uv run --frozen --all-extras --group dev packing-validate --suite-d
uv run --frozen --all-extras --group dev packing-validate --sweeps
uv run --frozen --all-extras --group dev packing-validate --measure-verifier

# One named component. --only is repeatable and matches displayed step names.
uv run --frozen --all-extras --group dev packing-validate --only "basin identity"

# Everything but one. --skip takes the same repeatable, substring-matched names, and
# refuses a pattern that names no step rather than quietly removing nothing.
uv run --frozen --all-extras --group dev packing-validate --skip "negative controls"

# Full integration checkpoint used locally and in CI.
uv run --frozen --all-extras --group dev packing-validate

# Rebuild expensive mathematical golden producers while comparing read-only.
uv run --frozen --all-extras --group dev packing-validate --deep

# Strict checkpoint: full coverage, golden rebuild, and refusal of skips.
uv run --frozen --all-extras --group dev packing-validate --strict

# Structured result for agents and automation.
uv run --frozen --all-extras --group dev packing-validate --format json
```

The default command runs the complete ordinary surface: fast pytest contracts, Python
and Rust quality, exact and differential mathematics, replay, schemas, generated-view
drift, provenance, campaign invariants, and mutation controls.
Pytest is one layer of that gate, not a replacement for proof scripts and independent
implementations.

The fractional certificate sweeps have a separate geometric oracle in
[`devtools.check_fractional_sweep`](packing/devtools/check_fractional_sweep.py).
It constructs event cells independently, decides their intersection with the admissible
center domain by separating axes, sums atom weights directly, and checks that the
witness center each sweep returns admits a square and covers the reported minimum.
It shares no clipping, strip-range, or prefix-sum implementation with the two standalone
verifiers it checks.
Small deterministic controls and a seeded corpus run in the ordinary pytest lane, so
every pull request exercises them.
For a larger reproducible falsification pass, run from `packing/`:

```shell
uv run --frozen --all-extras --group dev python -m devtools.check_fractional_sweep --cases 20000 --seed 89213
```

The report includes the seed and comparison counts; a discrepancy fails the command and
identifies its reproducing case.
The
[adversarial review](docs/project/reviews/review-2026-09-06-published-core-claims-adversarial.md)
records the original 20,000-case comparison and its scope.
These comparisons can expose implementation regressions.
Agreement on a finite corpus does not prove either program correct or replace replaying
the actual certificate over its complete direction net and center domain.

A retained depth-scaled family, the witness behind a cutting floor, is replayed from its
bytes with
[`devtools.replay_ceiling_family`](packing/devtools/replay_ceiling_family.py), which
re-decides the exact maximum depth with the final verifier and, under `--check`, fails
unless the record’s own vertex count, depth or scaled total is reproduced.
The retained n=11 families take several minutes each.

The validation command builds `sqsearch` only when a selected step needs it.
Checks run concurrently, but their captured output is replayed in declared order.
`--jobs` controls outer check concurrency; `--inner-jobs` caps each check’s internal
workers.
Strict mode cannot be combined with a partial selection and fails on every skip.

`--push` is the change-reachable push tier, built as the pre-push floor `BC-086` asked
for. Since 22 October 2026 it is optional before a draft push
([Hosted CI gates a draft pull request](#hosted-ci-gates-a-draft-pull-request)). It
scopes edit-tier prerequisites and reachable behavioral tests from one changed-path
snapshot, including old and new rename paths and deleted files.
Unclaimed inputs and an empty diff retain the complete prerequisite floor; checks
without declared inputs always run.
Scoping is only as sound as each check’s declared inputs (`Step.touches`), so a contract
test (`test_every_attributed_step_claims_the_modules_it_runs`) derives the Python
modules every attributed check runs, follows their static import closure, lazy imports
included, and fails on any file the check does not claim.
The site renderers import one another, so the checks that reach them claim
`packing/devtools/*` as a group; a change under `devtools/` therefore selects more
prerequisites than its own name suggests.
Under `--format json` the selection banners go to stderr, leaving stdout one document.
For behavioral tests, `devtools.reachable_tests` computes the test files the change can
reach — import closure over `src/sqpack`, `devtools`, `cases` and `tests`, text mention
of a changed module or file, repository walkers always included — and errs toward
running too many, up to the whole suite when nothing narrower is defensible.
Each of 2026-08-30’s three red pushes broke a test reachable this way from the changed
paths ([D-381, D-393](defects.md)), and the floor would have caught all three.

The Pages workflow has an explicit publication invocation contract.
Its first-party commands, named test files, explicit builder files and workflow/scope
contracts seed the same import, text and walker closure.
A scheduling edit does not mark every module in an unchanged library directory as
changed. Unreadable or unknown first-party entrypoints select the whole suite.

**`--push` runs reachable quick tests by default.** File selection remains conservative:
unknown workflows, empty or unresolved changes and suite configuration still select all
test files. Execution uses the same `QUICK_TESTS` predicate as the PR fast lane, so a
mixed source or record change does not silently start the slow suite.

To include the selected slow tests deliberately, run
`packing-validate --push --include-reachable-slow`. The standalone selector,
`python -m devtools.reachable_tests --run` in the project environment, accepts
`--lane quick` (the default), `--lane slow` or `--lane all`. The `all` lane combines
quick and slow tests; exhaustive checks retain their existing checkpoint.
The invocation reports its lane, selected files, worker allocation and excluded
categories. Child progress receipts retain `lane`, `marker` and `exclusions` so a quick
result cannot be mistaken for complete coverage.

A local quick pass does not discharge the omitted slow or exhaustive obligations.
Obtain the documented full checkpoint for final review; passing PR fast and deferred
runs together supply that coverage when their source and base identities agree.
The Deferred workflow remains advisory, started by a label or dispatch.
This push option adds no automatic merge protection.
All fast tests remain automatic in CI. The quick default has no measured hosted wall.

**Large implicit push selections receive a separate pytest phase.** Other changed
workflow files or suite configuration expand the selector to everything.
The requested lane runs against the existing fallback budget.
A large proper subset can also dominate the run.
When resource settings are implicit, the edit checks run with their normal concurrency,
then the reachable tests use the available pytest workers after the edit pool has
drained. Nested tool pools that read `PACK_JOBS` are capped at one during the parallel
pytest phase.
Tests marked `pool_heavy` run afterward in a separate serial pytest process
with `PACK_JOBS` set to the reserved CPU count.
The marker covers real internal execution pools and short-deadline real subprocess
controls. This includes the whole-atlas composite test’s per-case builder, the
collection-refusal control’s two-worker xdist invocation, and the resident
exact-geometry transport controls.
The collection control keeps its fixed two workers and 30 s command deadline.
Classification leaves each control’s transport, assertions and time bounds intact.
Quick/slow membership remains unchanged.
Both phases use the same selected files and complementary pool markers, so each test in
the requested quick, slow or combined lane executes exactly once.
Slow tests run only when explicitly selected.
This prevents the CPU-wide outer default from leaving pytest with one worker after the
other checks finish.
It also prevents two internally parallel checks from each claiming the same CPUs.
Explicit resource settings remain authoritative.

[D-488](defects.md) is that timeout, and what it fixed is narrower than the failure:
until it, `_xdist_distribution`’s flag never reached the selector’s pytest at all, so
`--jobs 1` was serial too and there was no shape that worked.
There is one now, and the implicit large-selection phase uses it.
The historical 1403-second reading used that one-outer-job shape and finished inside the
cap; the reconciliation branch still owes its final-source push and full-checkpoint
receipts before closeout.

The `.gate-running` marker is a load lock protecting calibrated step budgets, not a
correctness lock — no step mutates the working tree.
The floor tiers say so: `--records`, `--edit`, and a `--push` whose test selection is
narrow remain runnable while a full gate holds it, because a floor the lock can refuse
is a floor that gets skipped.
A large narrow push opportunistically reserves the load lock for its exclusive pytest
phase. If the lock is already held, it retains its conservative worker allocation
instead. Whole-suite fallback still requires the lock.
The CLI reports which allocation it selected, and command receipts record the effective
worker settings. Selections containing a broad or full-tier step still take the marker
and still refuse a second gate.

The exclusive pytest phase starts only after its edit prerequisites pass; failed checks,
or skipped checks under strict mode, leave it explicitly skipped in the final report.
Validation reports active step names and elapsed time to stderr every 30 seconds and
reports failures as they occur.
Captured output remains in declared order at the end.

A global `PYTEST_ADDOPTS` override of `cache_dir` breaks nested probes that disable
pytest’s cache plugin, so validation rejects it before selecting checks.
Remove that override from `PYTEST_ADDOPTS`; set `cache_dir` on a direct pytest
invocation or use `--basetemp` to place temporary test directories.
The progress-receipt and slow-lane subprocess probes use a separate `--basetemp` for
each invocation to avoid cleanup of unrelated numbered directories under a shared
`PYTEST_DEBUG_TEMPROOT`.

When command artifacts are enabled, the reachable-test wrapper records separate JUnit
and duration reports for each child phase.
Flushed per-worker JSONL progress identifies the source commit, run, test node,
effective worker allocation, selected `lane`, actual phase `marker` and `exclusions`.
The marker includes the normal/pool-heavy split when used.
An interrupted test leaves its start event available before JUnit can finish; missing
completion is not a pass.
A quick receipt does not certify omitted slow or exhaustive tests: their matching-source
merge obligations remain.
These are operational timing receipts, not mathematical acceptance evidence.
Artifacts stay outside the source tree.

Every validation subprocess has a finite 900-second default deadline.
Override it with `--timeout-seconds SECONDS` or `PACKING_VALIDATE_TIMEOUT_SECONDS`;
values must be positive and finite, and an explicit smaller per-call timeout still wins.
Mutation-control commands retain their 120-second default deadline and may declare a
smaller `timeout_seconds` in `devtools/controls.yaml`. A timeout terminates and reaps
the whole process group, including a child that ignores the first termination signal.
Each command also gets an empty bytecode-cache root, so rapid same-size source mutations
cannot execute a stale control from the preceding snapshot use.
Each snapshot is itself a git checkout of the tracked files it carries, so a check that
asks git what this repository holds — rather than walking the working directory — is
answered inside the worker, and its control rehearses the code the gate runs rather than
a refusal or a fallback.

The validation deadline bounds subprocess commands on supported POSIX hosts.
It does not bound pure-Python worker code, the total duration of a step that runs
multiple commands, or detached daemons; the runner implements no Windows process-tree
cleanup, which only the separate opt-in supervisor in
[Windows worker supervision](#windows-worker-supervision) provides.
These limits are why a subprocess timeout is not, by itself, evidence that D-239 is
resolved.

Pushes to `main`, manual dispatches, and the daily schedule run the ordinary full
checkpoint on Linux in four jobs: `validate` excludes the slow lane, exhaustive exact
tests, and whole translation escape screen.
`slow-lane`, `exhaustive`, and `screen` run those three selections separately.
The two solo jobs are solo for different reasons.
`exhaustive` is a verdict split, carried as `think-tr2z`: the tier was 1943 s of the
complete surface’s 2755 s wall, just over seventy per cent of it, and killed at its
budget it reported nothing about the sixty steps beside it.
That kill is [D-456](defects.md), which re-measured the tier at 2036 s on four cores and
raised its budget rather than splitting it.
`screen` is a worker split ([D-484](defects.md)): the step is a process pool sized by
`PACK_JOBS`, and beside the rest of the gate at `--inner-jobs 2` it gets two of the
runner’s four. What the other two workers buy is not established.
The four hosted readings of the split job are 944 s, 861 s, 949 s and 947 s, none of
them below the 858.62 s the step cost at two workers on a different runner, so the
argument for the split is the pool it was not filling and the cap it kept failing
against, not a measured speedup.
macOS runs four portability checks.
Neither workflow invocation enables the golden rebuild or strict checkpoint.
The daily run checks the default branch at 08:17 UTC; unmerged branches need their own
labelled or dispatched deferred checkpoint.

The behavioural [lane definitions](#the-behavioural-lanes) preserve the partition.
Quick-test timing uses the `call` phase because shared fixture setup can be charged to
whichever test starts first.
Investigate calls at or above the 12-second classification threshold.
Optimize avoidable work before moving a test to `slow`, and retain its individual
measurement when moving it; remove that marker when its measured cost falls below the
floor. Hosted CALL findings alone are advisory below 45 seconds, as described below.
The marker registry tests enforce both declarations.
Both behavioural lanes use xdist workers sized by `cpus - jobs + 1`; `--inner-jobs`
controls other internal pools, including the negative-control pool.
The slow lane ran in a single process until [D-484](defects.md): `BC-214` split the
lanes and gave xdist to the quick half only, leaving the half selected for costing the
most as the one place in the gate that ran a test suite serially.
Avoid assuming that either flag alone caps total host concurrency.

The screen, regularized-views and exhaustive shard jobs use `--jobs 1 --inner-jobs 4` on
the hosted four-CPU runners.
The slow lane also has its own job, using `--jobs 1 --inner-jobs 2`: xdist supplies four
test workers, while tests that create their own pools retain two inner workers.
Since PR #745 it also runs the four whole 2,073-direction fine-net census sweeps, 953
test-seconds on
[run 40033801674](https://github.com/jlevy/squares/actions/runs/40033801674), which make
it the deep gate’s longest job and set the gate’s wall.
Its band in `devtools/gate-budgets.yaml` was raised for them on purpose (`think-znx8`);
a job of their own or a cheaper exact evaluator is `think-o8to`. Each hosted
deferred-check group runs one whole step at a time on its own runner with
`--jobs 1 --inner-jobs 2`, preserving PR #120’s response to the concurrent corpus-pool
timeout in [run 34181619739](https://github.com/jlevy/squares/actions/runs/34181619739).
The workflow tests derive selections through the CLI and require complete, disjoint
coverage in both workflows.
They also require full Git history wherever the slow retained-theorem review runs.

The efficiency review records the
[allocation and measurement contract](docs/project/reviews/review-2026-09-29-validation-parallelism.md).
Fresh hosted results, rather than the predecessor jobs’ durations, establish the new
combined wall time. They do not establish a total process bound when tests spawn pools,
or a speedup. Certificate pools still enforce actual CPU availability, the four-worker
maximum, and the grid-memory budget.

CPU observations are diagnostic only.
Process counters can charge a child’s setup to the call that reaps it and omit
forkserver descendants; they cannot decide whether an individual test exceeds a CPU
ceiling or establish complete CPU savings.

### Temporary test directories

A test session leaves behind only what someone needs to inspect a failure.
`packing/pyproject.toml` sets `tmp_path_retention_policy = "failed"` and a
`tmp_path_retention_count` of 2, and loads
[`devtools.pytest_tmp`](packing/devtools/pytest_tmp.py) into every session:

- A passing test’s `tmp_path` is removed when the test ends, and a session in which
  every test passed removes its whole numbered directory at exit.
- A module- or class-scoped fixture that builds a large tree yields it from
  `pytest_tmp.scoped_tmp_path`, which removes the directory when the fixture’s scope
  ends unless a test failed while it was open.
  A plain `tmp_path_factory.mktemp` holds its disk until the session ends.
- A session killed before its exit (a validation deadline, a cancelled gate, an agent’s
  command timeout) used to keep its whole tree for three days, because pytest honours a
  dead session’s `.lock` that long.
  On Linux the plugin records each session’s PID, kernel boot and PID namespace beside
  its lock as pytest makes the directory, and the next session releases the lock of
  every recorded session that has exited.
  Releasing only unlocks the tree: pytest’s retention deletes it once two newer sessions
  are retained, so at most two failed or killed trees remain.
  Anything the plugin cannot attribute to an exited process in its own boot and PID
  namespace keeps its lock for pytest’s three days: a session from before a restart,
  from a container or machine sharing the directory, or from any host other than Linux;
  a session given `--basetemp`; and an xdist worker’s directory.
  The boot ID names a kernel boot, so virtual machines restored from one memory snapshot
  share it and must not share a temporary root.

Measured on 20 October 2026 over the quick lane (about 19,200 tests on two xdist workers
on a shared four-CPU host, with a fresh `TMPDIR` sampled every five seconds): on main,
one run left 3.0 GiB in 133,846 files, stock pytest keeps three runs’ worth, and the run
peaked at 3.5 GiB, 1.4 GiB of it one test’s full clone of the repository.
With these settings and that test moved to a sparse checkout, a passing run leaves
nothing and a failing one leaves only its failed tests and session-scoped fixtures (232
MiB when five load-sensitive tests failed).
The peak fell to 347 MiB, almost all of it the negative controls’ worker snapshot, and
the wall did not change measurably (2,795 s before, 2,755 s after).

To see what a run writes, point `TMPDIR` at a fresh directory and summarize the report.
From `packing/`, this is the measured run:

```shell
run="$(mktemp -d)" && mkdir "$run/tmp"
TMPDIR="$run/tmp" uv run --frozen --all-extras --group dev pytest -q \
  tests ../packages/workbench/tests --ignore=tests/test_browser_floor_contract.py \
  -m "not exhaustive_exact and not slow" -n 2 --dist=loadfile \
  --tmp-usage "$run/usage.jsonl" --tmp-usage-root "$run/tmp" --tmp-usage-interval 5
uv run --frozen --all-extras --group dev python -m devtools.pytest_tmp summarize "$run/usage.jsonl"
```

The quick lane’s `--dist=loadfile` matters to the peak: under plain `--dist load` a
module-scoped tree can be built on both workers at once.

### What each tier costs, and where its ceiling lives

[gate-budgets.yaml](packing/devtools/gate-budgets.yaml) declares each tier’s ceiling,
reference CPU and worker counts, and optional measured baseline.
Inspect it through `packing-validate --budgets`. The [tier table](#validation-tiers)
summarizes the ceilings; those values are not latency targets or GitHub job timeouts.

A run at the reference shape, or with `--enforce-budget`, fails above its ceiling.
With a recorded baseline it also fails above `drift_ratio` or below `stale_ratio`,
subject to the declared noise floor.
A tier whose hosted walls form a distribution records a `measured_band`, the lowest and
highest readings at its reference shape, and the ratios are then applied to the band’s
edges: the stale rule to the low edge and the drift rule to the high one.
The band must contain the record and be no wider than `drift_ratio / stale_ratio`; a
ceiling under its drift edge binds first (`think-be1s`, D-472). The price is sensitivity
in the fast regime: a run from the band’s low end can grow to the drift edge, or the
ceiling if lower, before a rule fires, and each banded tier’s record states that figure.
The records check independently rejects a ceiling above `max_headroom` times the
baseline. A `null` baseline leaves those ratio checks unarmed; a measurement printed by
CI does not update the file automatically.

**Hosted pull-request cost findings are advisory.** The drift and stale rules are
tracked by `think-be1s`; completed tier walls and ordinary per-test cost findings are
tracked by `think-ht59`. The register computes and reports each finding, adds a `Cost`
warning annotation, and requires an open tracking bead and an advisory reason.
`devtools.check_gate_budgets` rejects a closed or unknown tracker.

A completed wall above a multiple of its ceiling does not distinguish a slow runner from
a slow change. On website PR head `34e5581a`, all 408 functional tests and four HTTP
checks passed, but the frontend wall of 399.44 seconds exceeded the effective 330-second
ceiling. Earlier stabilization evidence found 28 of 36 red pushes failed only on wall
findings. Raising ceilings repeatedly did not resolve that ambiguity.
`think-ht59` keeps this policy open until controlled repeated measurements or a
runner-normalised wall can judge regressions attributable to a change.

**Failures and deadlines still fail the run.** Functional failures, command timeouts,
and hosted test calls of 45 seconds or more remain enforcing.
The 12-second quick-test threshold reports classification findings on every hosted
Actions event, including full, main, scheduled and dispatched runs.
Local runs remain strict at 12 seconds.
`--strict` and `--enforce-budget`, including `PACKING_VALIDATE_ENFORCE_BUDGET`, enforce
12 seconds on hosted runs too.
The existing policy record declares this CALL scope separately from PR-only tier-wall
advisory and requires a live tracking bead.
Missing or unreadable policy retains strict enforcement.

This distinction follows
[run 38763716551](https://github.com/jlevy/squares/actions/runs/38763716551): all quick
assertions passed, but eleven completed calls failed the 12-second rule.
Across 590 matched successful nodes that previously took one to three seconds, the
median inclusive JUnit duration increased by a factor of 1.636. Those durations include
setup and teardown and do not identify a CALL regression or establish its cause.
A single uncalibrated hosted reading is classification evidence; it is not enough to
attribute a performance regression to the change.
This policy changes the verdict, not the amount of work or the three-minute target.

Numeric tier budgets and whole-workflow wall policies are unchanged.
Main and scheduled tier walls, full and strict checkpoint tier walls, and explicit
`--enforce-budget` retain their existing enforcement.
The gate identifies hosted execution through `GITHUB_ACTIONS`; the separate PR tier-wall
exception also requires `GITHUB_EVENT_NAME=pull_request`.

A different CPU/worker shape reports the budget result without failing, unless
explicitly enforced.
Matching CPU counts alone does not establish comparable load or hardware.
`--only` invocations have no tier ceiling; per-command subprocess timeouts still apply.
The default subprocess timeout is 900 seconds, increased for steps with declared larger
budgets, including 1800 seconds for slow tests, negative controls and the full
translation escape screen, and 3600 seconds for exhaustive tests.
An explicit shorter timeout still wins.
The full checkpoint’s 3600-second tier declaration is not a universal wall limit on
split CI jobs. Preserve source, selection, runner, and cache information with timings
before promoting an observed value into a reference baseline.

### A pull request with no checks at all is a mergeability question

Zero check runs on a pull request does not mean CI has not started yet.
It also means GitHub could not build the pull request’s merge ref, which happens the
moment the branch conflicts with its base — and a `pull_request` workflow has nothing to
check out, so no run is created and no check appears.
The two look identical from the API, and the second one does not heal by waiting.

So when a push produces no check run within a couple of minutes, ask whether the branch
still merges before pushing again:

```bash
git fetch origin main && git merge-tree --write-tree HEAD origin/main >/dev/null \
  && echo "merges cleanly" || echo "CONFLICTS: no run will be created"
```

Measured on 2026-09-05 (`D-459`): five pushes over twenty-five minutes produced no run
and no check on `PR 83` while other branches in the same repository ran normally
throughout, because `main` had moved under it.
Resolving the conflict restored CI on the next push.
The failure mode is quiet in the dangerous direction — an absent check reads as pending
rather than as red — so the absence is what to investigate, not the wait.

**That command now runs on every push**, in
[`branch-mergeability.yml`](.github/workflows/branch-mergeability.yml), which is the one
placement that can fire at all: a `pull_request`-triggered check has the same blind spot
as the runs it would report on, because the defect *is* that no run is created.
A `push` event fires off the branch tip, which exists whatever the base is doing, and
its check run is keyed to the head commit — so it appears on the pull request, where the
missing runs would have been.
It merges against the base of the branch’s open pull request, which is the merge GitHub
builds, and against `main` when the branch has no open pull request.
Until 2026-10-05 it always used `main`, which put a false red on every push to a stacked
branch (46 on that day alone), whose pull request targets the branch below it.

When it fails, it is telling you one thing: **no `pull_request` run will be created for
this branch until the conflict is resolved**, so the pull request’s checks will sit
pending rather than turn red.
The job summary lists the conflicting paths and the two commands that fix it.
A non-zero exit other than a conflict means git could not answer, and that is reported
as a failure too, because “the check could not tell” must not read the same as “the
branch is fine”.

What it does not catch is `main` moving under a branch nobody pushes to, which produces
no event on that branch.
In the measured incident the branch was pushed five times inside the window, so the
incident itself is covered; the residual is a labelled, approved branch left to sit, and
a future merge queue could close it by building the merge commit itself;
[queue enforcement is unavailable here](#the-deep-gate-the-deferred-surface-before-the-merge).

### Every pull request carries what it cost

Open or update a pull request and the description leads with the branch’s cost, then
reports the checked agenda closeout when the branch completed one:

```bash
uv run --frozen --all-extras --group dev python -m devtools.render_pr_rollup
```

It prints a markdown block — agent turns, model and thinking level, every tool called,
and the tokens behind them — for the checked-out branch, or for `--branch <name>`. Paste
it at the top of the description.
A reviewer can see what changed and otherwise cannot see what it took, and that number
has existed in `campaign/resource-usage/` the whole time.
For an agenda closeout, pass `--agenda agenda-NNN`; for a Codex session, also pass
`--session session-NNN`. The combined rendering preserves the cost block first, then
adds actual outcomes and stop reasons, dispositions, grouped file changes, validation,
documentation decisions, limits, ranked candidates, and the selected successor.
The final session command performs the generated-view and live-tbd reconciliation before
printing the same description:

```bash
uv run --frozen --all-extras --group dev python -m devtools.close_session \
  --render --session session-NNN --agenda agenda-NNN
```

A session that did not close an agenda still fills
[`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) by hand.
The cost block is the opening, not the description.
Check the filled body before updating the pull request:

```bash
uv run --frozen --all-extras --group dev python -m devtools.check_pr_description --file BODY.md
```

The same command with no arguments checks that the template still carries the required
headings. Filled mode also refuses a Cost that enumerates every experiment wall.
`OR-9` treats that dump as unfinished, headings or not.

**The attribution is a bound and the block says so.** `turns.by_branch` is the only
branch-aware field in `ClaudeEfficiencyRollup`, so a log that ran on more than one
branch has an exact turn count here and no way to split its tokens or tool calls.
The block prints three columns — on-branch logs only, prorated by turn share, and every
log that touched the branch — of which the outer two are measurements and the middle is
the estimate to quote.
Do not replace them with a single number: the interval is wide because the measurement
is, and narrowing it needs a branch-aware token count that the harness does not emit.

The gate step `the branch cost rollup renders` runs the renderer over every branch in
the records, including one no rollup mentions, because a division by a turn count fails
on exactly that edge.

## Merging a Pull Request

**A pull request merges with a merge commit.** That is the repository’s policy (the
owner, 2026-10-14: “Always merge with a merge commit.
Squashes cause problems.”). Squash only for a significant reason, such as removing
extraneous items from history, and say in the pull request why.
Rebase-merging is not the default either.

A squash or a rebase lands the branch as new commits, and leaves the branch’s own
commits on no branch once it is deleted.
The record names those commits:

- The claim documents link to `PUBLICATION_REVISION`. Each site cut used to set it to
  the branch’s head, which only a merge commit keeps reachable from `main`; site
  editions are retired, and it is now frozen at a commit on `main`
  ([Cutting an edition](#cutting-an-edition)).
- Recorded engine and provenance commits, which `check_provenance` resolves, and the
  claim documents’ verifier pins name branch commits.
- A stacked or dependent branch loses its ancestry: its base’s commits are no longer in
  `main`, and merging it replays them as conflicts.
- A link to the commit a page was built from 404s, which is why `check_published_site`
  refuses repository links that name a commit
  ([Publishing the Explainer](#publishing-the-explainer)).

## Issue and Pull-Request Labels

Issues and pull requests on jlevy/squares carry labels from this set, which is the
repository’s policy (the owner, 2026-10-14). Labels combine: an import for the
seventeen-square case carries `n-17,intake`.

| Label | Carried by |
| --- | --- |
| `intake` | An issue or pull request that brings in, validates, tabulates or credits new results: every result-registration issue, every intake pull request, an external pull request that submits results (jlevy/squares#574), and an issue the project opens itself for an unreported result scored `S4` or above |
| `tracker` | A tracking issue for a major effort |
| `n-11`, `n-17`, `n-18` | Work on a notable case. A count gets a case label once it has a tracker issue of its own, or an optimality proof or claim under review. A new one is named `n-<k>`, coloured `7E3D1D` as the others are, and described `Work on the n = <k> case…` |
| `deep-gate` | A pull request whose [deferred surface](#the-deep-gate-the-deferred-surface-before-the-merge) runs before merge; the label’s own description lists what that surface runs |
| `blocked:owner-decision` | An open issue or pull request that waits on the owner’s ruling, credit choice or policy answer, or on a budget above the owner’s 40 CPU-hour item cap; the owner’s recorded word unblocks it |
| `blocked:owner-reply` | An open issue held for the owner (`held` in the requests record): no pass posts on it or closes it until the owner posts or lifts the hold |
| `blocked:standing-hold` | An open issue under a decided, standing suspension, such as the n = 17 intake’s of 13 October 2026; it moves when the owner lifts the suspension |
| `blocked:author` | An open issue that waits on its author: a question under `awaiting_author`, or data only the author can publish |
| `blocked:dependency` | An open issue that waits on another lane’s issue, pull request, bead or code landing first |
| `blocked:compute` | An open issue whose next step is priced above a pass’s cap and within the owner’s item cap, or needs a host a pass lacks; a compute lane runs it, with no owner word needed |
| `bug`, `enhancement`, `documentation`, `question`, `duplicate`, `invalid`, `wontfix`, `good first issue`, `help wanted` | GitHub’s defaults, in their usual senses; `question` also marks a list of decisions for the owner, such as jlevy/squares#543 |

An intake pass adds `intake` and any case label under the `github-workflows` grant
([the runbook’s stage 0](packing/campaign/result-import.md#stage-0-sweep)).

The six `blocked:` labels are the owner’s taxonomy of 26 October 2026: “If issues are
definitely clearly blocked on me … add a tag or something to indicate the nature of the
block”. On 31 October 2026 the owner added that `blocked:owner-decision` applies to pull
requests as well as issues.
An issue or pull request carries at most one, and only while someone other than the pass
must act: work that is the project’s own and that nobody holds is not blocked.
The requests record states it in the entry’s `blocked` field, a type and a one-line
reason, for each issue and for each pull request the record holds, such as an external
pull request that submits results (jlevy/squares#574); any other pull request states its
block in its description.
`check_requests --github` lists every open issue or pull request the record holds whose
live `blocked:` label differs from the record
([The Requests Record](packing/campaign/result-import.md#the-requests-record)). The
labels are coloured `B60205` (`owner-decision`), `D93F0B` (`owner-reply`), `5319E7`
(`standing-hold`), `FBCA04` (`author`), `0052CC` (`dependency`) and `C5DEF5`
(`compute`), and the pass that changes a `blocked` entry changes the label after its
merge.

## The Published Site

[Site Deployment](docs/project/guides/site-deployment.md) is the operator guide for
packaging, GitHub Pages, domain and DNS configuration, HTTPS, deployment verification,
and recovery.

Every content page is complete in its first HTML response: navigation, headings,
records, drawings and server-rendered math.
Each case has `cases/N.html`, each result has `result/t-nnn.html`, and directory indexes
use a trailing slash in reader links.
The workbench loads its application data from separate cacheable files.

The [published URL table](docs/project/site-urls.md) is generated from
[site-urls.py](packing/devtools/site_urls.py) and retained in
[site-urls.yaml](packing/site-urls.yaml).
Physical paths identify output files; canonical paths identify reader addresses.
Builder declarations supply live rows.
Registrations survive as live pages, registered forwarders, file copies or explained
HTML tombstones. A forwarder’s target must resolve through the register; unknown targets
and cycles fail validation.
Hashed CSS, JavaScript, fonts and workbench data have constrained namespace patterns
rather than one registration for each revision.

A result ID binds to its kind, scope, establishment date, attribution, source lineage,
evidence IDs and artifact paths.
Editing a headline or review rating does not change that identity.
A legitimate correction to the binding adds an `amendments` entry to its registry row,
with an ISO `date`, a `reason` and the `previous` identity mapping.
The historical check preserves every prior amendment and requires an identity change to
name the previous binding.
Bootstrap history retains the earliest publication date observed for a path even when
its current result token has a later binding.
A pre-registry token reuse is recorded explicitly, with a visible article notice linking
the prior result’s current address.
The generator refuses to write either generated file when a registry or history check
fails; changing a date alone cannot authorize ID reuse.

`sitemap.xml` lists live canonical content pages.
Its dates come from publication records: the site edition, a paper’s revision, a
result’s registration or amendment, and a case’s latest relevant result or source
review. Rendering does not read the clock.
`404.html` uses project-root asset references at every missing depth and redirects only
known case/result aliases.
Unrecognized addresses keep the not-found page.

### Adding or Moving a URL

Add a page to its builder’s declarations; add a paper to `render_overview.PAPERS`, a
case to the frontier or a result to the results register.
A new family exposes lightweight output-path declarations beside its writer.
Add a producer and a constrained asset pattern in `site_urls.py` when the family needs
one; never admit an arbitrary subtree.
Run the generator, then check its history from `packing/` with the task scratch
environment:

```bash
uv run --frozen --all-extras --group dev python -m devtools.site_urls --write
uv run --frozen --all-extras --group dev python -m devtools.site_urls --check --history-ref origin/main
```

New page declarations use the explicit `REGISTRATION_DATE`; update that date for a later
URL migration. Existing registrations retain their first publication dates.

To move a page, retain its entry in `render_overview.MOVED_PAGES`. The generated
forwarder carries the query and fragment, a refresh and a link for readers without
scripts, and the destination’s canonical address and link preview.
`MOVED_FILES` retains Markdown and PDF addresses as byte-identical copies.
To withdraw a case or result, retain its registration with `status: withdrawn`, a
`tombstone` explanation and, when applicable, a registered replacement `target`. The
crawl-file writer renders that disposition at the retained address.

### Validation and Page Budgets

Required PR validation checks registry drift and history.
Each selected producer checks its own output without rebuilding unrelated papers:

```bash
uv run --frozen --all-extras --group dev python -m devtools.check_published_site \
  --local OUTPUT --partial --producer overview
```

Other producer names are `workbench` and `paper:<slug>`; repeat `--producer` to select
several. Partial mode is explicit and every selected output is required, including in an
empty directory. A selected patterned namespace must contain a matching output.
The assembled tree is checked with `--local OUTPUT` and requires all registrations.
Unexpected files, missing outputs, malformed metadata and oversized pages fail.
The deployed check fetches every retained non-asset registration, all cases and results
included, and validates forwarders and copies.

[HTML budgets](docs/project/site-urls.md#html-byte-budgets) are 600,000 bytes for normal
pages and the workbench, 800,000 for papers and 300,000 for cases and results.
Every published HTML file also has a 2,000,000-byte hard ceiling.
A path-specific exception is a reviewed edit to `site_urls.PAGE_BUDGET_EXCEPTIONS` with
measured evidence. The generated
[budget table](docs/project/site-urls.md#html-byte-budgets) records each exception and
its reason.

### Content-Page Script Classes

A script declares its class in its header: **Head bootstrap** sets root preferences
before first paint; **Input response** handles reader input, such as sorting or opening
an overlay; **Non-layout enhancement** adds behavior without moving laid-out content.
Content pages do not fetch their required content or typeset math after paint.
Registered forwarders and the 404 alias resolver may redirect; the workbench’s
application scripts follow its separate startup contract.
The executable inventory is `devtools.check_site_scripts`: it checks every script file
and executable HTML tag, including the workbench’s application entry.
Known program families carry their class and reason; unknown programs, missing files and
remote startup dependencies fail the build.
Content hashes select cache editions, not policy exceptions.
The assembled publication check runs this inventory automatically.

| Class | Retained programs | Initial-content contract |
| --- | --- | --- |
| Pre-paint bootstrap | persisted theme/font attributes, embed/atlas query attributes, font hinting | Root attributes are set before body paint; inline programs stay under 4,096 bytes |
| Input response | table filters/sorts, theme controls, shared article loading and case/result/contributor popovers, atlas controls, paper certificate controls | Primary records and mathematics already exist; a reader action may open or update a reserved region |
| Non-layout enhancement | film playback, atlas grid helpers, document behavior and paper readiness wiring | Reserved media boxes and prepared prose/math retain their layout |
| Registered forwarding | moved-page and case-index forwarders, and the known-alias 404 resolver | Only registered historical paths and fragments are redirected |
| Workbench application | validated corpus loader and the packing application | Static heading/help remains readable; application data loads from an immutable JSON URL |

Keep browser code in `.js` or `.ts` files under the browser floor, including probes and
tests.

### Browser Load and Readability Protocol

`devtools.check_site_rendering` measures a producer tree with fresh Chromium contexts at
1,280 and 390 pixels, in light and dark schemes.
It uses the local gzip server without network throttling.
A native performance observer is installed before navigation; after load and font
readiness, the tool samples the initial viewport and scrolls to the middle and end, with
a 250 ms settling interval at each point.
No reader input is generated.
CLS uses native session windows, excluding shifts after recent input.
A separate context with JavaScript disabled requires visible primary headings/prose,
rendered mathematics and reserved image dimensions.
Marked frontier table cells require one visible, nonempty semantic MathML subtree; other
formulas require visible prepared KaTeX.

Limits are CLS 0.1, LCP 4,000 ms, longest task 300 ms and cumulative blocking beyond 50
ms of 600 ms.
Missing native timing, page errors, failed requests, hidden primary content
and missing visual math fail the check.
Every structural sample must pass; `--runs 3` retains all samples and reports the median
of each timing metric.
The default `--timing-mode enforce` makes timing exceedances fail controlled runs.
Ordinary shared CI explicitly selects `--timing-mode report-only` for producer checks
and `--site-timing-mode=report-only` for the native HTTP browser contract.
It retains the same limits, measurements and exceedances in JSON artifacts; CLS,
readability, reserved dimensions, missing native timing, errors and failed requests
still fail, as does the separate attributable startup-restyle trace guard.
Shared-CI timing enforcement is tracked as **think-9dhb**, owned by jlevy: re-enable it
when a controlled runner or repeated same-run comparison against a fixed baseline
defines a regression margin above the measured noise envelope.
The early-shift and hidden-content negative fixtures prove that the gate observes
failures.

Run from `packing/`, with the task scratch environment:

```bash
uv run --frozen --all-extras --group dev python -m devtools.check_site_rendering OUTPUT --runs 3
uv run --frozen --all-extras --group dev python -m devtools.check_site_rendering OUTPUT \
  --page 'index.html?atlas=triangle&size=large' --runs 3
```

Overview and paper producer jobs run the protocol on pull requests.
The final assembly checks every registered output and script, while the retained browser
contracts cover mobile atlas geometry, complete case/result content, overlays, font
choices, keyboard controls and the workbench’s same-origin loading contract.

## Publishing the Explainer

For every newly retained result, first complete the
[new result publication sequence](packing/campaign/documentation-pass.md#new-result-publication):
update the frontier, README and atlas data, and re-pin the data revision.
The survey posters are not redrawn for a result; they are
[release assets](#release-assets-are-drawn-at-a-version-bump-or-on-demand).
That sequence also applies when no explainer edition changes.

**The site’s three papers are served under `papers/`, each by its slug**, and the slug
is the paper’s name in the source too (see
[conventions.md → Naming](conventions.md#2-naming)). They are one series on n = 11, read
in order:

| Part | Slug | Title | Renderer |
| --- | --- | --- | --- |
| I | `n11-lower-bounds-explainer` | New Lower Bounds for Square Packing for n = 11 | `render_n11_lower_bounds_explainer` |
| II | `n11-threshold-bound-review` | A Review of the Certified Lower Bound s(11) > 31/8 for 11 Squares | `render_n11_threshold_bound_review` |
| III | `n11-optimality-review` | A Review of the Optimality Proof of the Trump Packing of 11 Squares | `render_n11_optimality_review` |

Each is `papers/<slug>.html` with `papers/<slug>.md` and `papers/<slug>.pdf` beside it.
**The list of papers is written once**, as `render_overview.PAPERS` (slug, renderer
module, card label, part and title, in reading order).
`SITE_PAGES`, the Papers page and home cards, each paper’s series strip
(`paper_front.series`), the slugs a link between papers may name (`paper_links`), the
structure audit (`paper_structure`), the Pages scope (`pages_scope`), the preview build
(`preview_site`) and the deployed-site check (`check_published_site`) read it.
Adding a paper is one entry there and its renderer, modeled on
`render_n11_optimality_review.py`; then its own Pages job in `pages.yml` with a scope
output and a line in `scope`’s skipped-page notices, a staged step in `publish` and a
clause in `pages-required`, a budget for the job in `gate-budgets.yaml`, its version and
dates in `sqpack.release`, its rows in `devtools.artifact_dates`, and its version in
`check_published_site.PAPER_VERSIONS`. The workflow tests name each step that is
missing. A renderer is given the site’s root (`--site`, by default `packing/site/`) and
writes its paper there, where it is served, so every check reads the page at its
published path and the publication renames nothing.

The explainer at
<https://jlevy.github.io/squares/papers/n11-lower-bounds-explainer.html> is not checked
in. GitHub Pages builds it from `main` in `.github/workflows/pages.yml`, on every push
that touches one of the renderer’s declared inputs (`RENDER_INPUTS` in
`devtools/render_n11_lower_bounds_explainer.py`, which a test ensures the workflow’s
path filter covers).
The build writes the page (`site/papers/n11-lower-bounds-explainer.html`), the Markdown
edition beside it (`.md`), the PDF (`.pdf`, drawn by Playwright’s Chromium), and the
atlas’s composite assets at the site’s root, where the overview links them too and a
link preview names the card.
It checks that the prepared HTML reproduces itself and compares the stored PDF with a
fresh render, including the receipt that binds it to the HTML source.
Font and page-count checks inspect that stored PDF. The workflow uploads the checked
bytes unchanged; deployment waits for the print-layout and browser checks.
A pull request runs the same build without deploying, so a render that breaks fails
review rather than the next deploy.
It builds only the pages its changes can affect: the workflow’s `scope` job runs
`devtools.pages_scope`, which reads each builder’s `RENDER_INPUTS` and the tools the
workflow runs for that page, and a page none of the changed files touches is skipped,
with a notice from `scope` naming the page and the reason.
`pages-required` is the aggregate a branch rule would require; it passes such a skip and
nothing else.

**Part II, the T-037 threshold-bound review**, lives at
`/papers/n11-threshold-bound-review.html` and is built as Part III is, from
[`n11-threshold-bound-review-article.md`](packing/devtools/templates/n11-threshold-bound-review-article.md)
by
[`render_n11_threshold_bound_review.py`](packing/devtools/render_n11_threshold_bound_review.py),
with its figures from `n11_threshold_figures.py`, drawn in the roles `paper_figures.py`
shares with Part III. From `packing/`:

```bash
uv run --frozen --all-extras --group dev python -m devtools.render_n11_threshold_bound_review --pdf
```

The outputs are `site/papers/n11-threshold-bound-review.html`, `.md`, and `.pdf`;
`--site`, `--check` and `--revision` work as Part III’s do.
Its Pages job, `n11-threshold-bound-review`, checks out the archived Overbeck proof, the
T-059 replay journal and the native verifier’s row journal beside the code, runs the
figure and renderer tests, and renders and checks the page, the Markdown and the PDF;
`scope`’s notice says why when no input of it changed.
It explains accepted evidence and reruns no sweep.

The separate **T-060 optimality paper**, Part III, lives at
`/papers/n11-optimality-review.html`. Its source is
[`n11-optimality-review-article.md`](packing/devtools/templates/n11-optimality-review-article.md);
[`render_n11_optimality_review.py`](packing/devtools/render_n11_optimality_review.py)
uses the same KPress fonts and
[`paper-publication.css`](packing/devtools/templates/paper-publication.css) as the
historical explainer for screen and print typography, metadata, and format links.
Its separate stylesheet contains diagram layout only.
It takes the publication layer whole, the stylesheet with the head script its math rule
reads the platform from (`render_n11_lower_bounds_explainer.publication_layer`), and
typesets its mathematics with the pipeline every page of the site shares
(`render_n11_optimality_review.math_scripts`); the Math section of
[`paper-design.md`](packing/devtools/templates/paper-design.md) says why both matter.
It reuses the Trump witness rendering and draws the center cells and capture graph from
the retained proof packet.
From `packing/`, with the scratch environment required by `AGENTS.md`:

```bash
uv run --frozen --all-extras --group dev python -m devtools.render_n11_optimality_review --pdf
```

The outputs are `site/papers/n11-optimality-review.html`, `.md`, and `.pdf`. `--site`
selects another site root; `--check` compares the HTML and Markdown without writing.
Repository citations name the source commit selected by `--revision` (the publication
revision by default).
A dedicated Pages job builds this paper and its PDF independently of the historical
explainer. The paper is an explanation of accepted evidence, and rendering it does not
rerun the geometric proof.

Publication uses `python -m devtools.render_n11_lower_bounds_explainer --prepare-math`
after installing the locked Playwright Chromium.
This pass measures the final math bases under the page’s CSS and ships their geometry
with the initial HTML, so decoding a font does not change the space a formula occupies.
It prepares the supported custom/system and serif/sans settings, shares identical
fragments, and uses the head bootstrap’s root attributes to select one before paint.
The client hydrates that selected fragment.
Geometry checks require a reservation for every visible base, including when a saved
preference changes the selected font profile.
`--prepare-math --check` repeats the same preparation before comparing bytes.
The pure `render()` function remains available for source and certificate tests that do
not need a browser. The canonical
[font and math loading architecture](vendor/kpress/docs/project/architecture/arch-2026-09-08-font-and-math-loading.md)
lives in KPress, alongside the shared runtime’s public API documentation.

The prepare job renders the page twice at once, requires the two renders to agree, and
shares one page artifact with seven consumer jobs: `pdf`, `print-layout`, `typography`,
`screen`, `geometry`, `font-loading` and `browser-geometry`. Each consumer depends on
`scope` and `prepare`; the consumers run in parallel after preparation, retaining their
scope conditions. Their artifact guard accepts an artifact only before its 600-second
deadline, from the exact current run and attempt, and requires a nonempty artifact ID
before download. Deployment waits for all of them.
The overview, other papers and workbench build beside `prepare`. The workbench job
selects Node 24.18.0, installs the root lockfile with scripts disabled, and builds the
typed workbench package into the self-contained `/workbench/` page, beside `prepare`
rather than after it.
The publish job puts the three papers, the checked PDF, the site’s own pages and the
workbench back into one tree and holds every page’s head in it to the site’s contract,
and every shared asset a page names to being there whole (`check_published_site
--local`); only a push to `main` uploads that tree to Pages.
The site’s own pages link their design system as content-hashed files under `assets/`,
which the overview job writes with them (`devtools/site_assets.py`;
`templates/paper-design.md`, Shared Assets); the papers share that bundle, and the
published workbench links its own assets and corpus data.
The offline editions remain self-contained.

Case and result records and contributor profiles are complete pages; overlays load a
copy of the same article through the shared loader.
The canonical
[article and overlay contract](packing/devtools/templates/paper-design.md#article-pages-and-overlays)
defines native entry points, cache and ID isolation, focus behavior, component owners
and retained checks.
Update that contract with a presentation change rather than restating its rules in a
feature plan. [Attribution Policy](attribution.md) owns names, credit roles and
case-specific decisions across the website and PDFs.
Contributor identity and census work is tracked in the
[contributor-profile plan](docs/project/specs/active/plan-2026-10-10-contributor-profiles.md).

Before drawing PDF bytes, the exporter checks that visible math is typeset; a completed
font-error fallback that exposes literal TeX fails this check.
Readable native MathML fallback is accepted by that check and remains subject to the
separate PDF font policy.
Pages exercises the production exporter with normal math and injected font errors and
timeouts once it has drawn the publication candidate: the normal-math control reads that
PDF rather than drawing it again, and each fault control drives a draw of its own.
These browser controls require the prepared page and pinned Chromium in Pages; the
Python-only validation jobs leave them to that dedicated invocation.
The PDF command `--check-artifact` requires an existing PDF and never rewrites it;
`--check` remains available for repeated fresh-render diagnosis.
On a reproduction disagreement, `--diagnostics-dir` retains the two raw PDFs and a
neutral difference report in a separate directory for that invocation.
Pages uploads those diagnostics on failure with seven-day retention.
Download them before rerunning the job: GitHub can make a previous attempt’s artifacts
unavailable on a rerun, even when their names differ
([upstream report](https://github.com/actions/upload-artifact/issues/585)). Normal
parameter startup and neighboring text movement are measured by
`devtools.check_math_startup`; its controlled fixtures run in CI, while timing
comparisons are retained in the
[math startup campaign](packing/benchmarks/math-startup/README.md).
The other papers and ordinary content pages prepare their math at build time with
`site_math.prepare`, retaining one semantic MathML subtree per formula.
Dense frontier table cells display their existing MathML directly under
`data-site-native-math="frontier"`; the page’s prose remains prepared KaTeX. Native
structures and operators use the platform’s math font; text tokens use the table’s sans
reader font on screen and in print.
[paper-design.md → Math Loading](packing/devtools/templates/paper-design.md#math-loading)
describes these contracts and the historical client-runtime load measurements.

**Merging is the whole publish.** Every repository link on the site names `main`, the
branch the site deploys from, through one helper
([`packing/devtools/repo_links.py`](packing/devtools/repo_links.py)), and nothing has to
be bumped for the links to be right.
A link to the commit a page was built from 404s once a squash merge leaves that commit
on no branch, so `check_published_site` refuses any repository link that names a commit
hash, and checks that every path linked on `main` is in the deployed commit’s tree.
The reader documents the site links by name (the status table, the results register,
`epistemics.md` and the rest) are constants in that module, so each has one stable path.
The committed claim documents are the one exception: they are not site pages, and they
pin the verifier at the edition’s revision
(`render_n11_lower_bounds_explainer.edition_file`). After a merge, wait for the
“Certificate page” workflow on `main` and confirm the deploy from the checkout:

```shell
uv run --frozen --all-extras --group dev python -m devtools.check_published_site --commit <merge commit>
```

It fetches the live pages, every paper with its Markdown edition and PDF, the assets and
the workbench, and holds every link from one paper to another to a heading the target
paper has. It checks the explainer edition, verifies that repository links name and
resolve at the expected commit, and requires the PDF source receipt to match the exact
served HTML bytes and its page count to match the publication.
It also requires the workbench’s exact source revision, starts its public API in pinned
Chromium, and follows its project-relative link to the overview.
It asks for every address a paper used to have, as the paragraph above says.
Whether a link resolves is not whether it is there, so the check also asks the renderer
what record links it writes at that commit: every result row of the overview and the
results page carries its own, and the overviews of three sampled results carry every
repository link the renderer writes for them ([D-512](defects.md)). Run it from a
checkout at the deployed commit, since the register it reads is the checkout’s.

The live command reports phase timings, unique transport requests, retries, and slow
requests to stderr during execution.
URL fragments share a transport request while query strings remain distinct; every
original link retains its own verdict.
Persistent HTTP errors fail verification after bounded retries; a connection that times
out, resets or answers malformed headers is retried as unreachable rather than ending
the audit.

In the Pages workflow the `verify-deployment` job runs under a 30-minute
`timeout-minutes` ceiling, and the checker’s own `--deadline-minutes 25` stops it first.
At the deadline it prints every verdict it has, one failing line naming the phase it
interrupted, and the summary, so a throttled audit still leaves its diagnosis in the
log.
The five minutes between them cover the job’s setup and teardown, which took 41–72 s
and 2–6 s across forty measured jobs; the slowest healthy audit took 388 s. Run locally,
the check has no deadline unless one is passed.
A successful Pages deploy with a failed link audit remains incomplete publication
verification; preserve the failed receipt and rerun only verification after diagnosing
the external response.

The check also reads every page’s head for the site’s identity and link-preview tags and
fetches the card they name:
[paper-design.md → Page Metadata and Social Cards](packing/devtools/templates/paper-design.md#page-metadata-and-social-cards)
has the rule. `--local DIR` asks only that, of a site built into a directory, and
`devtools.preview_site` runs it on every build.

The whole check also runs on a build before it is deployed.
`python -m devtools.preview_site --output DIR --serve` builds the whole site into one
directory and serves it at `http://127.0.0.1:8765/`, and
`python -m devtools.check_published_site --site http://127.0.0.1:8765/ --commit <the commit the build was made from>`
asks it the same questions; a local address is the one kind that is not https and is
still asked. It is how the links between papers are checked before a new paper is live,
since only a build that holds every paper can answer them; `--local DIR` asks them of a
built directory too.
The preview also invokes `render_n11_lower_bounds_explainer_pdf --site DIR --update` to
draw the first paper’s PDF into the selected output directory.

**One version, shared by the site and its data** (the owner, 2026-09-22), **frozen since
site editions were retired** (the owner, 2026-10-22: “We don’t have any real value in
committing a synthetic version for the site”; `think-wdqo`): every site page’s footer
and the workbench stage print `PUBLICATION_EDITION` from `src/sqpack/release.py`,
written like `v0.9.2-3b50e2`. The version is the last site edition, the first entry in
the frozen `PUBLICATION_HISTORY`, and the six characters after it name the data.
No edition follows it: the site deploys continuously from `main`, and until its footer
names the deployed commit it prints this frozen version beside the current data
revision, which is still true of the data.
The atlas posters use the independent `INFOGRAPHIC_VERSION` with the data revision they
were drawn from. Both poster families share that edition; the films retain the stamp of
their capture. See
[Release assets](#release-assets-are-drawn-at-a-version-bump-or-on-demand) describes.
The six characters after the version name the data, not the build: they are the pinned
`DATA_REVISION`, the last commit that changed `DATA_PATHS` (the frontier records and the
atlas data), so artifacts built from the same data carry the same version whatever code
commit built them. Nothing reads git for it at build time, which is why a shallow deploy
clone stamps correctly.
The claim documents still link to the pinned `PUBLICATION_REVISION` (`edition_file()`),
which moved only when a site edition was cut and is frozen with the history.

**`PUBLICATION_HISTORY` is the site’s edition record, kept as history.** It lists every
site edition that was published, newest first, and is frozen: an edition never comes off
it, and since 22 October 2026 none goes on the front
([Cutting an edition](#cutting-an-edition)). It used to keep “the two retained
editions”, and adding v0.4.1 under that rule dropped v0.3.0, the proof of s(11) ≥
381/100 the publication began with.
Each date is when that edition was first *live on the public page*, read from the
repository’s GitHub Pages deployments, not when its version label first appeared in Git.
The two differ in both directions — v0.3.0 went live on September 5 and was named on
September 8; v0.4.0 was named on September 10 and went live on September 13 — and the
deployment behind each date is recorded beside the list.
No page of the site lists this record: the first paper did until 2026-10-02, when it was
the paper’s own history, and a site-only edition read as an edition of the paper.
A reader finds it in `release.py` and here.

**The papers are versioned on their own, and the site’s version goes on no paper** (the
owner, 2026-10-01: “the repository version should not go on the papers anymore.
Papers should be individually versioned”). Each paper’s version line prints its own
version from `release.py`: the explainer’s is `EXPLAINER_VERSION`, the newest entry of
`EXPLAINER_HISTORY`; each review’s is its status and the newest entry of its history,
`THRESHOLD_REVIEW_EDITION` (“Draft v0.1.0”) and `OPTIMALITY_REVIEW_EDITION` (“Draft
v0.1.5”). The top of the explainer reads, on two lines, like “v0.4.2 (version history)”
and “First published September 5, 2026 · Last revised October 1, 2026”: which version of
the paper is being read, with a link to the paper’s own editions at the foot of the
page, then when the paper first reached a reader and when the article last changed.
Every paper writes its front, the formats row, the title, the credits and the series
strip (which part of the series it is, and the other parts by title), from one component
(`devtools.paper_front`), and `devtools.paper_structure` compares every rendered paper
with Part I axis by axis
([paper-design.md → The Papers’ Front](packing/devtools/templates/paper-design.md#the-papers-front)).
The first date is `EXPLAINER_FIRST_PUBLISHED`, the paper’s oldest edition’s, so it does
not move.
The second is `EXPLAINER_REVISED`, the date of the last commit that changed the
article, which is changed in that commit; [Dates](#dates-on-generated-artifacts) has the
rule. The colophon on a paper is the site’s two lines without the version part
(`render_overview.colophon_lines(edition="")`): the project and its repository, then the
credit to Flowmark and KPress.
`PUBLICATION_EDITION`, `PUBLICATION_STAMP` and the data hash appear on no paper page, in
no Markdown edition and in no PDF; `tests/test_n11_lower_bounds_explainer.py` and the
reviews’ tests hold that, and `check_published_site` refuses a served paper that carries
the site’s edition or lacks its own.

**A paper’s history lists the editions in which the paper changed, and nothing else.** A
published number under which the paper changed stays exactly as published, number and
date, and is never renumbered; an edition under which the paper did not change is not a
version of the paper and is not in its history (the owner, 2026-10-01). The explainer
carried the site’s number while the two were one, so `EXPLAINER_HISTORY` keeps v0.4.2,
v0.4.0 and v0.3.0 at the site’s dates and drops v0.4.1 and v0.5.0, under which the
article did not change; the comment on it records what changed in the paper under each
and the commits read.
v0.4.3 is the paper’s first number of its own, a patch revision for the changes the
article took after the v0.4.2 deployment, dated by the deployment that first served it
in that substance.
`tests/test_release.py` holds the shared editions to the site’s record
and the site-only ones out.
Each entry’s sentence says what changed in the paper, and the explainer’s Version
History is written from the list.

**A release is cut only to host generated assets.** A paper’s or the posters’ version is
complete when the merge deploys and `check_published_site` passes; no tag and no GitHub
release follow a version bump (the owner, 2026-10-01: releases “are only important for
the assets that are generated, like the PDFs or the videos”). A release exists to give
an asset a download address, which only the films need: they are linked through
`render_overview.FILM_RELEASE` (currently `v0.4.2`) and stay on the release that carries
them until they are cut again.
The posters are served from the site itself, and the papers’ PDFs are built by Pages
from the merge. A release tag carries the version alone, without the data revision:
`v0.4.2` was `PUBLICATION_VERSION` when the films were cut; the stamp in a frame’s
corner is `PUBLICATION_EDITION`, which appends the data revision.
A tag names a release; a stamp names the evidence one artifact was drawn from, and a
release may carry assets drawn from different revisions.

**Videos are published as release assets, never committed.** The whole route -- why not
Actions artifacts, Git LFS or a committed file; the tag; the upload’s content type; the
receipt that travels with each video; and the `<video>` embed with its codec string --
is
[Publication](docs/project/specs/done/plan-2026-09-21-video-delivery-profiles.md#publication)
in the delivery-profiles plan.
To re-cut and publish them, follow
[Regenerating and publishing the ascent videos](packages/workbench/README.md#regenerating-and-publishing-the-ascent-videos),
the ordered runbook from prerequisites to the post-merge check.

**After any commit that changes the data, re-pin, which is one line.** A commit cannot
contain its own hash, so a data change is followed by a second commit that sets
`DATA_REVISION` to the data commit:

```bash
uv run --frozen --all-extras --group dev python -m devtools.release_pin --update
```

`tests/test_release.py` fails until it does, and names the command.
Nothing is rebuilt for it and no binary changes.
Only a branch’s head has to agree; a merge keeps the branch’s data commit unless main’s
data moved too, and then the merge is the data commit and the branch re-pins after
merging `main`. When that merge conflicts at the pin, take either side, commit the
merge, and re-pin: neither side’s value is right, since the merge is the new data
commit.
That re-pin is the pin’s own cost, not the conflict’s, so no merge driver or file
layout removes it: `python -m devtools.merge_conflicts --since 2026-10-24 --data` found
that all 45 merges conflicting at `DATA_REVISION` from 24 October to 2 November were
data commits themselves, as were 62 of the 230 merges in all (think-l6lt). Only dropping
the pin removes the re-pins, by having the site footer name the deployed commit instead,
as the owner decided on 22 October (`think-070d`).

<a id="release-assets-are-drawn-at-a-version-bump-or-on-demand"></a>

### Release assets are drawn at their component’s version bump

The atlas posters (`known-best-1-100` and `known-best-1-324`, each an SVG with its PNG
and PDF exports) and the films are expensive to draw and large to keep, so they are
drawn at a deliberate component revision, never because the data moved (the owner,
2026-10-01). Each states what it was drawn from.
A poster records the data commit and that commit’s date in its SVG metadata, prints them
as its footer stamp and its dateline, and binds its PNGs and PDF to the SVG by digest
receipts. A film’s frames carry the stamp they were captured with.

A poster may therefore trail the data between bumps.
While its data revision is the pin, every label on it must agree with the figure record.
Once the pin has moved, the cards that differ are listed by every check and fail none.
An infographic version bump fails every poster until the complete family is redrawn.
`COMPOSITES_MAY_TRAIL` in `release.py` is the switch; `False` makes a trailing card a
failure. From `packing/`:

```bash
# Hold the retained posters to their own records. Rebuilds nothing; about five seconds.
uv run --frozen --all-extras --group dev python -m devtools.build_known_best_atlas --check-composites

# Prepare a shared patch edition and redraw both posters and all their exports.
uv run --frozen --all-extras --group dev python -m devtools.cut_release v0.6.1 \
    --component infographics --impact patch --scope "Refresh the atlas posters."
```

`--update-composites` refuses a stale pin and uncommitted data, since the stamp it draws
has to name the data in the tree.
Changing published infographic content or exports requires a new edition; an unpublished
successor can be corrected at its selected edition throughout review.
A byte-identical rebuild may retain its edition.
`--update` rewrites the data layer alone: witnesses, renderings, manifest and frontier
links. [The plan](docs/project/specs/done/plan-2026-10-01-release-assets-on-demand.md)
has the measurements behind this and the options that were weighed, and
`python -m devtools.measure_release_assets` repeats them.

### Dates on generated artifacts

Each date has one rule, and `python -m devtools.artifact_dates` prints every date with
its source and whether it is what the rule gives:

- A date derived from a commit is the commit’s author date, on the author’s own
  calendar.
- A paper’s “revised” date is the date of the last commit that changed its article.
  The explainer’s is `EXPLAINER_REVISED`, the threshold-bound review’s
  `THRESHOLD_REVIEW_REVISED` and the optimality paper’s `OPTIMALITY_REVIEW_REVISED`, all
  in `release.py`, where each paper’s front reads it (`devtools.paper_front`). Change it
  in the commit that changes the article; `tests/test_artifact_dates.py` fails when it
  stands still.
- A poster’s dateline is the date of the data commit it was drawn from.
- A PDF’s `CreationDate` and `ModDate` are the date on its face, at noon UTC, and never
  the build clock.
- A date a person asserts stays typed: an edition’s first publication, the day a source
  published its proof, the day the register was reviewed.

### Cutting an edition

**Site editions are retired** as of 22 October 2026 (the owner: “Going through the
needless ceremony of assigning a version number to every deployment of the site is going
to slow down all work, and that’s not necessary”; `think-wdqo`). The site deploys
continuously from `main` and takes no cut, no release-impact decision and no no-change
record. `PUBLICATION_HISTORY` stays in `release.py` as the record of the site editions
that were published, frozen together with `PUBLICATION_REVISION`, the commit the claim
documents link to: `check_release_impact` refuses an edit to either, and `cut_release
--component site` refuses to cut, both with a message naming `think-wdqo`. A pull
request that still carries a site cut drops it.
The papers and the art keep their versions: the infographic posters and each paper are
cut as below.

Bumping a component’s version is editorial.
Select patch for an ordinary correction or refresh, and minor for substantial new
capability or coverage.
Use at most one bump per component per merge, and keep the chosen version fixed
throughout a pull request.
One command prepares the bump and prints what is left.
From `packing/`, on a clean tree whose pin is current:

```bash
uv run --frozen --all-extras --group dev python -m devtools.cut_release v0.7.0 \
    --component infographics --impact minor \
    --scope "One sentence on what the edition adds."
```

It does these, and `--dry-run` lists them without doing any:

1. Adds the edition to the front of the component’s own history (`INFOGRAPHIC_HISTORY`
   or the paper’s), dated by `--date` (today in UTC by default; correct it if the
   deployment lands on another day).
   `DATA_REVISION` follows the data, not the edition.
2. Records the component’s patch or minor release-impact decision.
3. Regenerates the component’s outputs: an `infographics` cut redraws both posters and
   their complete exports, and a paper cut that paper’s HTML, Markdown and PDF.
4. Runs the relevant release and artifact checks.

Each cut runs the shared release/date contracts and its component’s quick tests, using
the same quick predicate as ordinary validation.
A paper cut does not start the whole-atlas composite or exhaustive proof sweeps.
Add `--include-deep-tests` to run the selected component’s slow and exhaustive tests
deliberately. Generation stays component-owned: an infographic cut still redraws and
checks both posters.
Neither test selection replaces the full matching-source/base checkpoint required for
final review.

It commits nothing and publishes nothing, and it moves no other component: a cut adds an
entry to its own component’s history alone and changes no other version line.
Commit the release module and the generated outputs selected by the cut together, with
README’s edition sentence updated where it names the component; wait for the
“Certificate page” workflow and run `check_published_site`, which completes the version;
correct the date and record the deployment above the history.
No tag and no GitHub release: a release is cut only when there are generated assets that
need a download address, the films, and they stay on `render_overview.FILM_RELEASE`
until they are cut again
([Regenerating and publishing the ascent videos](packages/workbench/README.md#regenerating-and-publishing-the-ascent-videos)).
The papers’ PDFs are built by Pages from the merge.

#### Hosted infographic exports when local scratch is unavailable

After committing the selected edition and checking its data pin, set `CANDIDATE_REF` to
the reviewed branch and dispatch the existing Pages workflow:

```bash
gh workflow run pages.yml --ref "$CANDIDATE_REF" -f redraw_infographics=true
```

The optional `candidate-infographics` job has a fifteen-minute ceiling and builds the
complete pair independently of publication checks.
It uploads eight checked SVG/PNG/PDF exports plus `source-sha.txt` as
`candidate-infographics-<full-source-sha>`. Before promotion, match that receipt to the
reviewed commit, reject missing or extra archive members, and review all eight outputs.
Commit the complete family and rerun the ordinary publication gates; those gates build
the explainer’s own HTML and PDF. The candidate job uploads outputs without deployment,
commits or repository writes.
An unchanged selected successor can be redrawn through review; main’s published edition
remains immutable.

### Bumping a paper’s version

A paper’s version moves when the paper changes in a way its author calls a new version,
and only then; a site change, a re-pin, a redraw of the posters and a change to the
page’s chrome are not versions of the paper.
Prepare the article revision, then cut the paper’s own patch or minor successor from a
clean tree. For example, a patch to Part I’s current edition:

```bash
uv run --frozen --all-extras --group dev python -m devtools.cut_release v0.4.7 \
    --component paper:n11-lower-bounds-explainer --impact patch \
    --scope "Correct the explanation of the threshold argument."
```

1. Set `EXPLAINER_REVISED`, `THRESHOLD_REVIEW_REVISED`, `OPTIMALITY_REVIEW_REVISED` or
   `PACKING_METHODS_REVISED` to the article commit’s date and commit the article
   revision, as any change to the article requires;
   `python -m devtools.artifact_dates --check` and `tests/test_artifact_dates.py` hold
   it to git.
2. Run the component cut command.
   It adds the owning `PublicationHistoryEntry` and `ReleaseImpactDecision`, enforces
   the selected patch or minor successor, and builds that paper’s HTML, Markdown and
   PDF. Use `--date` for its planned first-publication date and correct it if deployment
   lands on another day.
   Keep the selected edition fixed through review; a published edition is never
   renumbered.
3. Where the entry points name the paper’s version, update them: TUTORIAL.md names the
   explainer’s (`test_reader_facing_version_references_follow_release_metadata`).
4. Run
   `pytest tests/test_release.py tests/test_n11_lower_bounds_explainer.py tests/test_paper_structure.py tests/test_artifact_dates.py`.
   The explainer’s Version History is written from the list, so a longer history can
   move its PDF’s page count; draw the PDF and update `EXPECTED_PAGE_COUNT` if it does.

The version line and the history on a paper reflect versions of the paper, not of the
website or anything else.

### Maintaining the project changelog

[`CHANGELOG.md`](CHANGELOG.md), the site’s
[Changelog](https://jlevy.github.io/squares/changelog.html) and
[News](https://jlevy.github.io/squares/news.html) are generated from
[`packing/site-changelog.yaml`](packing/site-changelog.yaml).
The Changelog page is the whole retained history; News shows the stories rated S3 and
above and sends a reader to that page for the rest.
Edit the YAML, then run
`uv run --frozen --all-extras --group dev python -m devtools.render_changelog` from
`packing/`; its `--check` mode runs in the ordinary documentation gate.
The enforced Soft Schema contract validates the stored fields, and the loader checks
calendar dates, unique article IDs and PR numbers within each article, delivered stack
layers and release references.

At PR closeout, record a noteworthy contribution after the source PR has merged into
`main`. Keep the summary to a sentence or a few lines, and use a short bullet list for
the parts of a larger effort.
Group delivered layers of a formal stack; later deliveries get a new entry with the same
stack ID. One merged PR may support separate articles for distinct contributions, with
one retained delivery row and all article IDs listed in its coverage audit.
Preserve each existing entry’s date and PR membership.
Record an editorial omission reason for purely administrative work or a changelog
synchronization PR.

The candidate importer reads merged PR metadata during authoring, retains that metadata
with the candidate YAML, and leaves the wording for editorial review.
Normal rendering uses the committed inputs and makes no network requests.
Run its `--help` for the authoring options.
Review the candidate against the merged diff and local records before publishing it; a
PR description is a starting point for the summary.

Link public papers, PDF downloads, result reports and other launched artifacts directly.
Add `publication` evidence before calling a change launched.
Its optional UTC date is the evidenced date the complete announced set became public;
leave it absent when that date is unknown.
The entry’s date remains its merge date.
A moving download URL must be labeled as the current artifact, rather than an archived
edition.

Release references name entries in the component’s retained history.
The shared infographic family and each paper have distinct histories; the site’s frozen
history still validates the site editions that earlier entries name, and a new entry
names none, since site editions are retired ([Cutting an edition](#cutting-an-edition)).
Changelog bookkeeping alone does not cut a release.
Review the release-impact decision for every externally changed paper and for the
infographic family: an ordinary correction or refresh advances patch, while a
substantial new capability or coverage expansion advances minor and resets patch.
Both infographic families and every advertised export advance together.
Paper content and typesetting revisions advance the affected paper’s edition; a site
navigation or footer update keeps the paper’s content edition and needs no release.

The ordinary documentation gate runs `devtools.check_release_impact`. It compares
producer-owned inputs against the comparison merge base and requires a disposition for
each candidate component: a valid owning successor, or a fresh `ReleaseNoPublicChange`
review naming the exact changed paths, outputs examined and reason.
**A no-change review is a file of its own**, never an entry in `release.py`: write it as
`packing/release-records/no-public-change/<YYYY-MM-DD>-<lane or bead>-<topic>.yaml`,
such as `2026-11-02-l16-think-r94q-survey.yaml`. Use the real date it is written and the
lane or bead that writes it, so that two lanes on one day cannot choose the same name.
Give it `components`, `paths`, `outputs` and `reason`, and copy the shape of any record
there. `no-public-change.schema.yaml` beside the directory is the contract, and
`python -m devtools.release_records check` reads every record.
The numbered files, `0000-render-changelog.yaml` to `0246-result-requests.yaml`, are the
records moved from the tuple, and the gate refuses any other numbered name.
The records are append-only: the gate refuses a head that deletes or rewrites a record
its base holds, so a later finding is a new record.
The records were one tuple at the end of `release.py` until 1 November 2026, and every
two open records pull requests conflicted there at each merge of `main`: 64 of the 174
merges in the week before, across 33 pull requests (think-nrp6). As files, two additions
are two new paths and merge cleanly; `devtools.release_records` says why a union merge
driver was refused, and the gate refuses a tuple put back.
A branch cut before the move meets one conflict there at its next merge of `main`. Keep
its side, then run `python -m devtools.release_records migrate --slug <lane or
bead>-<topic>` from `packing/`. That writes only the records the files lack, as dated
files, matching by value since the tuple’s indexes shifted, and deletes the tuple.
The site is never a candidate: it deploys continuously from `main`, so a change only the
site reads needs no disposition.
The gate refuses any edit to the frozen `PUBLICATION_HISTORY` and
`PUBLICATION_REVISION`, and a fresh site release-impact decision, with a message naming
`think-wdqo`; the remedy is to drop the site cut.
A fresh no-change record names no site and none of the site’s outputs.
One written under the old rules that names the site beside papers still covers those
papers: the gate ignores its site part and prints a warning, and holds the rest to every
rule above. A record that names only the site is refused.
A prior no-change review cannot excuse another batch.
Tests and checker changes do not independently select a public component; broad builder
inputs can select one even when the changed code does not run in that output.
Changelog-only maintenance needs no disposition, since the changelog is read by the site
alone.

This gate verifies ownership, coverage and successor arithmetic.
Reviewers decide whether the public output changed and whether patch or minor is
appropriate; an input diff does not prove visual equality.
The existing page and PDF checks still verify the actual artifacts.
`--baseline-ref origin/main` uses the branch’s merge base; `--base` selects a delivery
baseline explicitly.
For a dependent PR, hosted CI sets `PACKING_RELEASE_BASE_REF` to the PR event’s pinned
parent commit.
The validator uses that explicit ref first, then `origin/$GITHUB_BASE_REF`
if the explicit ref is absent.
Locally, set `PACKING_RELEASE_BASE_REF` to the actual parent branch or pinned parent
commit; ordinary branches default to `origin/main`. Changelog delivery coverage
continues to compare against `origin/main`. The validator uses `HEAD^1` on a main
checkout whose head already equals `origin/main`, so it checks the preceding delivery
rather than comparing a commit with itself.

Validate as
[Hosted CI gates a draft pull request](#hosted-ci-gates-a-draft-pull-request) says,
review all three reader views, and verify the published News and Changelog pages with
the normal deployment audit after merging.
The
[initial backfill review](docs/project/reviews/review-2026-10-13-site-changelog-backfill.md)
records the disposition of the first 36 PRs.

## Focused Quality Commands

Use direct tools when their output is the point of the edit:

```shell
uv run --frozen --all-extras --group dev pytest -q
uv run --frozen --all-extras --group dev ruff check --config pyproject.toml . ../packages/workbench
uv run --frozen --all-extras --group dev ruff format --check --config pyproject.toml . ../packages/workbench
uv run --frozen --all-extras --group dev basedpyright

cargo test --locked --manifest-path sqsearch/Cargo.toml
cargo clippy --locked --release --all-targets --manifest-path sqsearch/Cargo.toml -- -D warnings
cargo fmt --manifest-path sqsearch/Cargo.toml --check
RUSTDOCFLAGS="-D warnings" cargo doc --locked --manifest-path sqsearch/Cargo.toml --no-deps

cd ..
npm ci --ignore-scripts
npm run check --workspace @squares/workbench
```

The `lint floor (rust)` validation step runs formatting, all-target Clippy, the crate’s
unit and integration tests, and rustdoc under the pinned Rust toolchain.
The manifest denies warnings, missing documentation, pedantic lints and `unwrap_used`,
with the geometry-specific exceptions documented beside their settings.
The crate forbids unsafe code.
These checks cover `sqsearch`; archived third-party verifier sources require their own
source-bound builds and replay checks.

The separate `sqverify_exact` crate implements optional exact rational rectangle
geometry. From `packing/`, after setting the task scratch environment required by
`AGENTS.md`, run its complete focused gate:

```bash
uv run --frozen --all-extras --group dev packing-validate --only "exact rectangle Rust geometry"
```

That gate uses the crate’s pinned toolchain, runs rustfmt, Clippy, tests, rustdoc and a
locked release build, then compares exact results with the Python reference.
It leaves the binary at `$CARGO_TARGET_DIR/release/sqverify-exact` when the target
directory is absolute.
The Rust crate enables canonical cross-cancelled multiplication by default.
Build with `--no-default-features` to select the original `num-rational` multiplication
expressions. For the constructor ablation, combine `--no-default-features` with
`--features experimental-normalized-mul` or `--features experimental-coprime-mul`; the
historical feature names remain supported.
Cargo features are additive, so a normalized-only control must disable defaults.
The gate checks these modes, production defaults and the combined feature mode before
building the production release binary.

The
[adoption measurement](docs/project/research/research-2026-09-30-exact-arithmetic-verifier-performance.md#2026-10-19-default-adoption)
records the fixed-work benefit and its limits.
To repeat the three-pair diagnostic with fresh reference and default builds, provide
writable absolute scratch outside the checkout through `TMPDIR`, `UV_CACHE_DIR` and
`CARGO_TARGET_DIR`, then run:

```bash
uv run --frozen --all-extras --group dev python -m benchmarks.bench_rectangle_rust_verifier_ab \
  --target-root "$CARGO_TARGET_DIR/verifier-arms" --output "$TMPDIR/verifier-ab.json"
```

Linux admits those resolved external directories; macOS retains the configured mounted
agent-scratch volume requirement.
Output files cannot overwrite prior receipts.

Pass that path to `devtools.verify_rectangle_density` with
`--backend rust --rust-binary PATH`; Python remains the default.
The [tooling overview](docs/project/guides/verification-tooling.md) records the
supported inputs, refusal behavior, golden controls and measured performance limits.
This crate verifies rectangle geometry, a separate contract from the global n11 proof.

The optional [n17 native kernel](packing/n17bb_native/README.md) accelerates the
sub-pattern branch-and-bound pilot without editing the pilot.
From `packing/`:

```bash
uv run --frozen --all-extras --group dev python -m devtools.build_n17_bb_native
uv run --frozen --all-extras --group dev python -m devtools.n17_bb_native \
    --native-dir n17bb_native/target/python \
    --cells interior-SW,interior-NW,interior-W,interior-S,interior-N,interior-SE \
    --label A --max-nodes 2000 --output /tmp/n17-native-A.json
uv run --frozen --all-extras --group dev packing-validate \
    --only "n17 branch-and-bound native (Rust)"
```

The build helper runs formatting, Clippy, Rust tests, rustdoc and the locked release
build, then prints the import directory.
On a pull request the step runs in the `measure-verifier` job, which caches the crate’s
build beside the measure verifier’s. It honors `CARGO_TARGET_DIR`; pass
`--output-dir DIR` to choose the import directory explicitly.
The build target matches the running Python’s architecture, including arm64 Python with
a Rosetta Rust host.
The validation step requires the built extension and compares native calls and search
summaries with Python loops using the same tinylp backend, checks the F7 control, and
exercises the recorder and Taylor fallbacks.
The unchanged pilot uses HiGHS; its optimal duals and search tree can differ, so the
tests separately demonstrate that distinction.
Ordinary test runs skip the native replay tests with a build instruction when the
extension is absent.
The [benchmark instrument](packing/benchmarks/n17-bb-native/README.md) records Python,
native and parallel runs; the parallel driver is for search and refuses certificates.

The native rectangle CLI has
[five golden scenarios](packing/tests/golden/rectangle-density-cli/) covering complete,
partial, capped, counterexample and admission-refusal results.
Run `uv run --frozen pytest tests/test_rectangle_density_cli_golden.py` from `packing/`.
To approve an intentional output change, set `UPDATE_RECTANGLE_DENSITY_CLI_GOLDEN=1` for
that command, then review the full fixture diff.
The tests separately check mass, angle census, exact counterexample values and
input/source binding; approving output does not replace those assertions.

Ruff must be clean. BasedPyright runs in standard mode and must report zero diagnostics
across maintained and retained Python.
Its documented exclusions cover dynamically shaped YAML, JSON, and third-party
scientific-library boundaries; this project does not claim strict-mode coverage.
A per-file exception must name the narrow reason beside the configuration; never exempt
a maintained module from a rule family for convenience.
Use modern Python 3.14 syntax, absolute imports, `Path`, precise public-boundary types,
and exception chaining.
The enabled rule families include the pytest-style, unused-argument, blind-except,
commented-out-code, refurb, f-string and complexity-ratchet families, each argued for
beside its entry in `pyproject.toml`; printing is waived only where the tools live, so a
library module reports through `logging`. Python under `packages/workbench/` and the
hand-written skill assets under `.agents/skills` are also under the same two floors.
Comments explain non-obvious intent, invariants, units, evidence limits, and rejected
alternatives—not a line-by-line translation of the code.

The workbench’s stylesheet is under a design contract as well as Biome.
Its design values live only in the token block at the top of
`packages/workbench/assets/workbench.css`, and inline style writes are counted.
`npm run check` enforces both, along with WCAG AA contrast.
`check_frontend` measures the page’s shared layout at three viewports.
See the package README’s [Design system](packages/workbench/README.md#design-system)
section before changing either.

Markdown is owned by Flowmark at repository root.
Durable documentation follows the common documentation guidelines and carries their
footer. Run the repository hook or `make format`; do not introduce a second Markdown
formatter. `make format` first runs `devtools.check_table_cells`, which refuses a table
row with more cells than its header, since the pinned formatter would drop the extra
cells without a word.
The auto-staging commit hook runs on Markdown and Python source changes and checks paper
titles against the reviewed Chicago title case in `render_overview.PAPERS` and
`render_overview.REFERENCED_PAPER_TITLES`. The reference check covers authored reader
documents and article templates while preserving quoted source text and archives.
Generated version histories use the same Flowmark typography before insertion into the
HTML and Markdown editions; formatting the source Markdown alone cannot reach prose
stored in Python metadata.
Tests enforce these generated-output contracts in the fast PR suite.

### Probing the promotion pipeline

**Reach for these before writing a one-off script.** Both exist because a finding that
overturned something in the record was first made in a throwaway probe, which is the
wrong place for a measurement the next reader has to be able to replay.

```shell
uv run --frozen --all-extras --group dev python -m devtools.probe_contact_system
uv run --frozen --all-extras --group dev python -m devtools.probe_contact_system --case trump11 --walk
uv run --frozen --all-extras --group dev python -m devtools.probe_minimal_polynomial --case trump11
uv run --frozen --all-extras --group dev python -m devtools.probe_system_degree --eliminate-side
```

[`probe_contact_system`](packing/devtools/probe_contact_system.py) reports, per retained
case, what the assembled contact system determines: the typing, the equations against
the unknowns, the Jacobian’s rank and the gap that verdict rests on, the residual at the
pose, `side_leak`, and what `close` does — where `close` supplies conditions, the rank
and residual are re-measured on the closed system, so “it closed” is a measurement
rather than a count of conditions.
`--walk` steps a direction the equations leave free and reads the violation’s **order in
$t$** — $O(t^2)$ is an ordinary second-order obstruction, $O(t)$ means an equation is
not describing its constraint.
That distinction is the whole of `D-361`. Which direction it walked is printed, because
there are two: the steepest side-changing one where the null space contains such a
direction, and the free direction itself where it does not, as at Göbel’s $n = 5$.

[`probe_minimal_polynomial`](packing/devtools/probe_minimal_polynomial.py) runs the
integer-relation search under the promotion spec’s frozen margin rule and reports which
clause decided each degree.
It sweeps to the degree the digits reach rather than to a fixed ceiling.
Clause 3 read backwards at the search’s own coefficient bound puts that at **degree 35**
for the $n = 29$ refinement at a thousand digits, where the flag used to stop at twenty
for no reason but the default; `--max-degree` still stops it earlier, which is usually
what you want, because the cost is almost all `pslq` and it climbs steeply with the
degree.

[`probe_system_degree`](packing/devtools/probe_system_degree.py) rationalises the
$n = 29$ system by the half-angle substitution and reports what bounds the algebraic
degree of the Kingbird solution, which is what says whether an integer-relation refusal
at a given degree surveyed the space or a corner of it.
`--eliminate-side` also solves the smallest equation for $s$ and reports the
five-unknown system that leaves.
The $n = 29$ sweep takes about twelve minutes, which is why it is a tool with a recorded
result rather than a test.

Both pin their working precision per case and print it beside the number it bounds.
That is not decoration: a rank verdict is a judgement about a gap between singular
values, and at mpmath’s ambient default the gap a probe can *see* is many decades
narrower than the truth, with nothing in the output to say so.

## Browser Code Lives in Files

**No JavaScript in a Python string, with no exceptions.** Browser code lives in `.js`
and `.ts` files, where Biome formats and lints it and `tsc` type-checks it.
A Python string is invisible to all three, which is how a TeX escape doubled inside an
f-string once reached a rendered page.
The rule covers page probes, Playwright init scripts, Node scripts run by tests, and
`<script>` bodies built in Python; tests and spikes included.

A Python tool that drives a page uses a **probe**:

1. Write one JavaScript expression, normally an arrow function taking one argument
   object, in `probes/<tool>/<name>.js` beside the tool: `packing/devtools/probes/`,
   `packing/tests/probes/`, or a spike’s own `probes/`. Declare any page global it reads
   in a `.d.ts` in the same tree.
2. Load it with `probe(PROBES, "<tool>/<name>")` from `sqpack.probes`, where `PROBES` is
   that `probes` directory, and pass values as Playwright’s one argument:
   `page.evaluate(probe(PROBES, "check_layout/slots"), {"n": 26})`. Never format a value
   into the text. `add_init_script` takes no argument, so give it
   `applied(probe(...), argument)`, which serialises the argument as JSON.
3. Write the name out whole.
   `devtools.check_probes` reads names from string literals, and a probe no literal
   names fails as unused.

**One probe that needs another’s function takes a handle to it, never its text.**
Playwright calls a function-valued evaluation, so a probe other probes compose is a
*reference probe* whose file returns the function, or an object of functions, rather
than being one. A composer receives it in its argument as
`page.evaluate_handle(REFERENCE)`, and a direct caller evaluates `applied(REFERENCE)`,
which is the function itself.
`probes/math/library.js` is the explainer’s: `activeVariant`, `exposed`,
`requiredFonts`, `fontLoadObserver` and `mutatedMath`, written once for every checker.
An init script takes no argument and so no handle; it reads the global an earlier init
script installs, as `check_math_loading.MATH_LIBRARY_INIT` installs the library for
`FIRST_PAINT_SCRIPT`.

The probes are in Biome’s scope and under the ESLint promise overlay.
`packing/devtools/probe-typecheck.json` assigns each group to its own strict TypeScript
program, so ambient declarations in an unrelated group cannot satisfy a probe.
The manifest names each intentional shared declaration, and
`packing/devtools/node/typecheck-probe-groups.mjs` discovers every probe in those
groups.
A Node script a Python tool runs goes in `packing/devtools/node/`, and one a test
runs goes in `packing/tests/node/<test module>/`, both under
`tsconfig.devtools-node.json`. A test script that exercises a probe against stand-ins
loads the probe file itself through `packing/tests/node/probe.mjs`, so what runs under
Node is what runs in the page.
The workbench package’s `workbench_tools.probes` is the same loader bound to
`packages/workbench/probes/`.

Two checks hold the rule, and both run in `--edit` and on every pull request as the
`browser code lives in files` step:

- `devtools.check_no_embedded_js` parses every Python file and fails on a built script
  argument to Playwright’s evaluate family, a string that matches a JavaScript
  signature, or a `<script>` body written in Python.
  Its signatures and enforced empty allowlist are in
  `packing/devtools/embedded-javascript.yaml`. Any detected site fails the check;
  `--inventory` prints every site.
- `devtools.check_probes` fails on a probe that does not evaluate to a function, one no
  Python file beside its tree names, and a name no file answers.

`tests/test_no_embedded_js_contract.py` plants each forbidden form and requires the
guard to refuse it; three negative controls in `devtools/controls.yaml` do the same
against the real tree.

## Safe Refactoring

Use red-green-refactor for a behavior change and characterize intended behavior before a
structural move:

1. Identify the public behavior, persisted record, or scientific claim at risk.
2. Run its focused check and capture the clean baseline.
3. Add a failing test for corrected behavior, or a characterization test for correct
   behavior that is not yet protected.
4. Make one bounded change and keep structural movement separate from semantic change.
5. Run focused tests, Ruff, formatting, types, and the relevant exact, property, replay,
   or differential check.
6. Run full validation at the integration checkpoint.
7. Review a golden diff as a behavior change.
   Never regenerate a golden merely to make validation green.

Tests should be deterministic and behavior-focused.
Avoid network access, wall-clock assertions, uncontrolled randomness,
implementation-detail mocks, and tests that only prove a mock was called.
Include boundary values and failure paths.
A bug fix gets a test that fails for the old defect.
A new guard gets a negative control showing that the named corruption reaches it.

## Hashes and Repository-Owned Artifacts

Git is the integrity boundary for repository-owned sources, golden files, and retained
results. Compare their complete content or regenerate and compare their semantic model;
do not add SHA-256 fields or checksum controls for files committed beside the checker.

A cryptographic checksum is justified only when it is compared with an independently
supplied value across a real trust boundary.
The nearby code or documentation must name that boundary and the failure the comparison
detects. Compact content identities used for deduplication, append-only event ids, or
cache correctness are not integrity claims and must name that separate function.

Four shapes are ceremony here and are refused in review: a tool that hashes its own
source or its kernel’s and refuses a checkpoint or receipt whose digest differs; a
ledger or registry that lists verifiers, receipts or receipts-of-receipts by SHA-256; an
audit that compares a working file to its historical Git blob and fails on difference;
and a frozen copy of code kept so that bytes can be compared.
The shape that replaces all four is a provenance record: the blob id of the bytes the
process imported (`git hash-object`, or `hashlib.sha1(b"blob %d\0" + data)` as
`check_n17_local_minimum` does), the revision, and whether the tree was dirty; it is
recorded and never compared.
Determinism is a fixture test: produce a small instance and compare its bytes with the
committed fixture (`test_verify_n17_certificates`’s W7 at bins 8 is the model).
Content addressing may name files and deduplicate; a name is not a check, and a loader
does not refuse a file for not hashing to its name.
The
[integrity-ceremony audit](docs/project/reviews/review-2026-10-03-integrity-ceremony-audit.md)
inventories every instance with its verdict and the slices that remove them.
`devtools.check_integrity_ceremony` counts the two detectable forms, a module hashing
its own or a sibling’s source and an `==` or `!=` on a digest, in every tracked Python
file that is not a test and is outside the allowlist in
`devtools/integrity-ceremony.yaml`, where each listed file names its boundary by kind (a
download, an external checkout, a generated artifact, a legacy manifest).
Every other file may not rise above its per-file baseline.
A fall is never a finding, so removing ceremony costs no bookkeeping; `--update`
tightens the baseline when convenient.
Tests are not scanned: a test asserting that a receipt names the digest of what ran
refuses nothing at run time.
The step `integrity ceremony never grows` runs it in the edit tier.

### Bulk Data and Git History

[`OR-18`](operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
is the rule; this is how to follow it.

- **Size.** Before committing retained data, check what it adds:
  `git diff --cached --stat` for the index, or the guard below for the whole branch,
  which sizes each new blob as Git stores it.
  A binary or dump over a few megabytes, or data totalling tens of megabytes, is hosted
  outside the repository, for example as a release asset on `jlevy/squares`.
- **The guard.** `devtools.check_added_blobs` enforces that rule.
  Every pull request runs it with its own base and head SHA, a stacked layer’s lower
  branch included, and `packing-validate --push` runs it against the `--since` base.
  To check staged data before committing, run `git fetch origin`, then from `packing/`
  `uv run --frozen --all-extras --group dev python -m devtools.check_added_blobs --base origin/main --staged`.
  For a stacked pull request, pass `origin/<lower branch>`; a stale local base charges
  the branch for everything the base gained since.
  The two ceilings, 5 MiB per blob and 48 MiB in total, are data in
  [`added-blobs.yaml`](packing/devtools/added-blobs.yaml), sized by the tool’s own
  `--census` replay of the merges into `main`; re-measure with it before changing one.
  Both are in `OR-18`’s units.
  The per-blob ceiling holds a blob as Git stores it: the guard streams each new blob’s
  content through zlib once (`devtools.git_storage`), so a text file is charged a
  fraction of its checkout bytes and a compressed dump about its own size.
  Every blob version the branch adds is checked, so committing then deleting a dump
  still fails. The total holds what the branch adds to the repository: the thin pack of
  its new objects against the base (`git pack-objects --revs --thin`), commits and trees
  included, which is what a fetch downloads and the merge commit keeps.
  A version the head deleted or reverted is in it, but a version that differs a little
  from another packs as a small delta, so rewriting a register many times costs about
  its edits, and identical copies pack once.
  A blob in the base’s tree, such as a copy of a base file, is held to the per-blob
  ceiling but adds nothing to the pack, and so does a mode-only change.
  The delta search runs on one thread, so a clone gives the same figure on every run.
  Git reuses the deltas a clone already holds, so clones packed differently give
  different figures, and CI’s is the reference: the pull request’s check packs in a
  fresh full clone of GitHub’s packs.
  On the ranges measured, CI read 12% (#578: about 2.7 MiB against 2.39) to 37% (this
  PR’s own range) more than a working clone on text-heavy ranges, and 0 to 2.4% more on
  bulk-dominated ones.
  So a `--push` of a bulk-dominated range that passes within a few percent of the total
  can still be refused by CI, and a text-heavy range needs a wider margin; the PASS line
  prints it. A working clone also packs a branch’s loose objects afresh, so `--push` on a
  large branch is faster after `git gc`. A path already over 5 MiB at the base is
  grandfathered from the per-blob ceiling until `think-xeav` moves it to hosted data; a
  new path, a copy or an edited rename is not.
  A Git LFS pointer is refused, since the repository does not use LFS. `--help` has the
  rest. `GUARD_REFUSED` is never a pass, and its message names the remedy: fetch a
  missing base or a shallow clone’s history; after the base is force-pushed, recheck
  once the pull request re-synchronizes; check a shorter range when one is too long or
  too large for the gate, which reads at most 512 MiB of new blob content and gives the
  whole check one 30-second deadline.
  Git IDs identify repository storage being sized here, not scientific input identity or
  research verdicts.
- **Manifest.** The repository keeps a small committed manifest with the name, size,
  location, and SHA-256 of each hosted object.
  A tool that needs the bytes downloads them on request and checks them against the
  manifest; [Publishing Hosted Data](#publishing-hosted-data) is the standard way.
  That comparison is a trust-boundary check under `OR-16`. Without the bytes, the tool
  still reports from the committed receipts and says that a full re-check needs the
  fetch. Tests use a small fixture, never the hosted object.
- **Paths, not revisions.** A tool reads its inputs by repository-relative path or
  through a manifest. It never reads them from a recorded commit (`git show REV:path`),
  and never refuses because a file’s blob id or commit differs from a recorded one.
  Record a commit or blob id as provenance if it helps a reader.
  Where a verdict must be tied to the input it was computed from, give the input a
  semantic identity (a design name and version) and compare that, or recompute.
  Comparing a change with its base branch at their merge base, as the release-impact,
  changelog, requests, bead-tree and regularization-state gates do, reads no recorded
  revision
  ([OR-18](operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)).
- **No self-pins.** Do not pin the SHA-256 of a file this repository writes and commits.
  Git already holds it, and the pin makes regenerating the file identically, or moving
  it, a failure.
- **Removing data later.** Data that is already in a branch’s history cannot be removed
  by a deleting commit.
  The branch has to be rebuilt from main without the blobs.
  This is why the size check comes before the commit.

Pytest collection is explicit in `pyproject.toml`; `tests/conftest.py` fails if the
configured test directory disappears.
Domain programs are named by what they check, not with `_test.py`, so pytest cannot
silently collect or omit them by accident.

#### Publishing Hosted Data

A pull request that adds hosted data follows these steps with
`python -m devtools.hosted_data`, run from `packing/`. Each release has one manifest in
`packing/hosted/`, a softschema record whose contract is
[`hosted-data.schema.yaml`](packing/hosted/hosted-data.schema.yaml);
`sqpack.hosted_data` holds the logic.
Use it when the size check above says the data does not belong in Git: one file over a
few megabytes, or a set totalling tens of megabytes.

1. **Choose the tag.** A data release is tagged `data/<subject>-v<N>`, for example
   `data/n17-certificate-dumps-v1`, so it cannot be read as a version of the project,
   and is created with `--latest=false`, so the project’s version release stays Latest.
   The slash works in `gh release`, in the API and in download URLs; that was checked on
   2026-10-05 against an existing slash tag, `kustomize/v5.4.1` on
   `kubernetes-sigs/kustomize`. The schema refuses any other tag shape.
   A release’s bytes never change: different bytes go out under the next version, such
   as `data/n17-certificate-dumps-v2`.

2. **Ignore the paths.** Add the directory that will hold the fetched objects to
   `.gitignore`, so the bytes cannot be committed by accident.
   `check` refuses a path Git does not ignore, and a tracked file never counts as
   ignored.

3. **Stage the manifest** from the local files:

   ```bash
   python -m devtools.hosted_data stage --manifest hosted/n17-certificate-dumps.yaml \
     --from cases/n17_census/dumps \
     --repository jlevy/squares --tag data/n17-certificate-dumps-v1
   ```

   It records each file’s repository-relative path, asset name (the file name), size and
   SHA-256, refuses two files with one name, and runs `check`. Staging again after the
   data is regenerated updates sizes and digests and keeps descriptions.
   Add a `description` to the manifest, and to any object that needs one:

   ```yaml
   softschema:
     contract: packing.squares:HostedData/v1
     schema: hosted-data.schema.yaml
     status: enforced

   repository: jlevy/squares
   tag: data/n17-certificate-dumps-v1
   description: Certificate dumps the n17 census re-checks when they are fetched.
   objects:
   - path: packing/cases/n17_census/dumps/verifier-a.json.gz
     asset: verifier-a.json.gz
     size: 26214400
     sha256: 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
   ```

4. **Commit the manifest and the code that reads through it, not the data.** A tool
   calls `sqpack.hosted_data.require(path, manifest)`, which returns the local file or
   raises `HostedDataMissingError` naming the fetch command.
   Without the bytes the tool still reports from its committed receipts.

5. **Publish:** `python -m devtools.hosted_data publish --manifest M`. It checks the
   local bytes and the release before it changes anything, creates the release if it is
   absent (`--title`, `--notes` and `--target` are optional), uploads only the assets
   the release lacks, then downloads every asset and checks it against the manifest.

6. **Fetch on a clean checkout** to see the round trip work:
   `python -m devtools.hosted_data fetch --manifest M`, with `--only GLOB` to select
   objects by path or asset name.
   It skips a file already present with the right bytes, writes each download through a
   temporary file, and refuses bytes whose size or SHA-256 differ.
   It will not overwrite a present file whose bytes differ, which may be data not yet
   staged, unless given `--replace`.

7. **In the pull request body**, under Changes by Purpose, give the release URL, the
   manifest path and the total size.

**Never clobber, never delete.** `gh release upload --clobber` deletes the existing
asset before it uploads, so an upload that then fails leaves nothing.
`publish` never replaces an asset, and refuses one whose bytes differ from the manifest.
Do not delete a release, or an asset on one, that a committed manifest names: the
manifest stays in history, and a checkout of that commit fetches through it.

**GitHub’s limits.** A release holds at most 1000 assets (a 1001st upload is refused
with HTTP 422) and each asset must be under 2 GiB; total size and bandwidth are not
limited
([About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases),
[community discussion 165616](https://github.com/orgs/community/discussions/165616)).
`check` and `publish` enforce both.
Pack a large set of small files into one tarball rather than hundreds of assets.

**Running `gh`.** `gh` reaches the GitHub hosts directly, outside the agent proxy, and
everything else keeps `HTTPS_PROXY`; never disable TLS verification:

```bash
export NO_PROXY="api.github.com,github.com,release-assets.githubusercontent.com,objects.githubusercontent.com,codeload.github.com,raw.githubusercontent.com,uploads.github.com${NO_PROXY:+,$NO_PROXY}"
export no_proxy="$NO_PROXY"
```

Where exports do not persist between commands, prefix each `gh` command with the two
assignments instead.
The host list is `GITHUB_DIRECT_HOSTS` in `.claude/scripts/ensure-gh-cli.sh`. In a cloud
session, a `git push` of a tag can be refused with 403 by the session’s ref-scoped
credential broker. `publish` pushes no tag, since `gh release create` makes it through
the API; to make one by hand, run
`gh api repos/OWNER/REPO/git/refs -f ref=refs/tags/TAG -f sha=SHA`. Uploads go to
`uploads.github.com` and need **direct** egress to it: the agent proxy’s GitHub gateway
accepts only JSON request bodies and answers a binary asset upload with HTTP 415
(“Request bodies must declare Content-Type: application/json”), so no upload can travel
through the proxy. Keep `uploads.github.com` in the `NO_PROXY` list above, and allow it
in the cloud environment’s network access.
Where the environment does not allow it, the direct request is refused with HTTP 403
(`x-deny-reason: host_not_allowed`) and `publish` stops at the first upload, saying so.
The release `publish` created stays, without assets; once the host is allowed, `publish`
again uploads every asset it lacks.
That happened on the first real run, on 2026-10-05, for PR 347’s certificate dumps.

**Precedent.** Release [`v0.4.2`](https://github.com/jlevy/squares/releases/tag/v0.4.2)
hosts two ascent films, of 40 MB and 216 MB, with their JSON receipts.
Its procedure in [`packages/workbench/README.md`](packages/workbench/README.md) uploads
through the REST API to set each video’s content type, then checks the served bytes with
a range request and a SHA-256. Those films are part of a site version, so they sit on a
version tag; data that only tools read goes on a `data/` tag through this tool.

## Retained JSON Is One Record per Line

**Write a JSON result the repository keeps with `sqpack.retained_json.dumps`, not with
`json.dumps(..., indent=N)`.** A value whose line fits in 1,000 characters, indentation,
key and comma included, is written compactly on that line.
One that does not fit opens: an object one key per line, a list one element per line,
each child laid out by the same rule, and a long list of scalars filled as many to a
line as fit. A result is then about as many lines as it has records.
Written a scalar per line, `atlas/known-best/chunk-components.json` was 365,916 lines.

Pass the arguments the old call passed.
`sort_keys` and `ensure_ascii` decide the bytes, and a `--check` that compares a fresh
build with the retained file compares those too.

The layout is a function of the parsed value, so changing a file’s layout never means
re-running what produced it.
It writes back the value Python parsed, which is the file’s own value wherever a float
holds every number in it: true of any file Python wrote, but `1e400` parses to infinity
and a 23-digit decimal to the nearest float.
`python -m devtools.check_retained_json --fix PATH` re-lays a file in place and refuses
unless the value is unchanged, compared as canonical compact JSON, which tells an
integer from an equal float and from `true` where `==` does not.
It also refuses a number a float does not hold exactly, `NaN` and `Infinity`, and a
duplicate key, none of which that comparison could see.
A file under `DATA_PATHS` moves `DATA_REVISION` like any data commit, so re-lay those in
one commit and re-pin once.

Some files keep the bytes they have:

- anything under `packing/resources/`, because archived source is never edited.
  A large third-party file there is stored as deterministic gzip by
  `devtools.retained_data` instead, which keeps its bytes and gives up the readable diff
  an archive does not need;
- a file whose bytes a record, test, verifier or archive names by SHA-256 or Git blob,
  which includes the certificates under `packing/cases/*_certificate/`; and
- frozen historical output, and a file whose layout waits on an owner’s decision.

`packing/devtools/retained-json.yaml` lists each with its reason and what binds it.
Hand-written `*.schema.json` files and the JSON Biome formats are not retained results.

`devtools.check_retained_json` holds the rule in `--edit`, in `--records` and on every
pull request as the `retained JSON is one record per line` step, in about a second and a
half. Every tracked JSON file over 5,000 lines must equal its own re-layout unless the
list names it, and an entry that no longer exempts anything fails the step, so the list
only shrinks. `--inventory` prints every file over the threshold, its lines now and laid
out, and its status.

## Durable State and Compatibility

Repository-owned callers are migrated together.
Do not retain an alias, wrapper, old module path, or compatibility branch without a
named external consumer.
There are no known external `sqpack` consumers, server APIs, plugin APIs, or databases
at this time.

Campaign, basin-event, atlas, and certificate formats are real persisted contracts.
Version them, reject unsupported versions clearly, and migrate only when retained older
data must remain readable.
Never reinterpret historical records in place.

Write generated views and complete artifacts through `strif.atomic_output_file` so a
crash cannot expose a partial replacement.
Lay out a retained JSON result with `sqpack.retained_json`
([Retained JSON Is One Record per Line](#retained-json-is-one-record-per-line)); a large
archived file is kept as deterministic gzip by `devtools.retained_data`, which preserves
its bytes. Validate before promotion.
Append-only campaign journals are the deliberate exception: each line is independently
validated, and a partial archive is retained as recovery evidence rather than presented
as a complete result.

Generated files name their producer.
Use:

```shell
uv run --frozen packing-ledger check
uv run --frozen packing-ledger render
uv run --frozen python -m devtools.render_defects --check
uv run --frozen python -m devtools.render_research_tables --check
uv run --frozen python -m devtools.render_document_map
uv run --frozen python -m devtools.render_results --update
uv run --frozen python -m devtools.render_results_headline
```

README carries no results tables; the site’s overview renders the results from the
register, the case records and the bibliography (`devtools.render_overview`). Edit the
records and re-render; a hand edit to a generated view fails its `--check`.

**Creating any durable Markdown file is a two-step change.** Register it in
[`docs/project/document-map.yaml`](docs/project/document-map.yaml) with its `role`,
`authority` and `lifecycle`, then run `devtools.render_document_map`, because SYNOPSIS
carries a generated copy of that map.
Skipping either step fails `check_documentation` — first with
`unmapped durable document`, then with `SYNOPSIS.md document map is stale`. This is
listed here because the requirement is not discoverable from the Markdown: the registry
is YAML, so grepping `*.md` for a sibling document finds the *rendered* map and not the
source, which is exactly how it gets missed.

## Shell Policy

There are currently no tracked Bash or shell entry points in the packing project, and
the architecture tests guard that state.
Python is the default when a command parses structured data, owns durable state,
branches meaningfully, coordinates subprocesses, handles timeouts, or needs focused
tests. A tiny transparent launcher may be justified, but adding one requires an explicit
architecture-test exception and an explanation of why direct configuration or Python is
less clear.

## Performance Work

Optimize E2 and E3 code only against a representative research loop.
Record the command, inputs, Python and engine revisions, worker settings, warm or cold
state, and the metric being improved.
Profile first; preserve the behavioral and scientific contract; compare before and after
under the same regime.
One-off E1 code need not be optimized unless it materially blocks the experiment that
owns it.

Gate wall time, solver throughput, pair tests, and time-to-retained-result are useful
metrics. Line count, abstraction count, and test count are not performance measures.

For long-running tests and runs, follow
[OR-14’s timing requirement](operating-rules.md#or-14-a-development-cycle-is-never-artificially-slow):
retain per-test, per-control, and per-phase measurements with setup/queue/execution
boundaries where applicable, source and worker configuration, and outcomes including
failure and cancellation.
Keep machine-readable records and a readable summary; total wall time alone cannot
justify an optimization.
The
[current plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
tracks instruments that still need this detail.

CI retains a `validation-timings-<job>-<attempt>` artifact for each gate job for 30
days. It contains checkout provenance, subprocess start/end receipts and streamed logs,
completed step results, pytest JUnit, and incremental mutation-control timings.
JUnit records every selected case with its aggregate duration and outcome.
Slow and exhaustive logs also retain every setup, call, and teardown duration.
The quick lane preserves its 12-second console filter.
The progress writer can also record completed setup, call, and teardown phases as
`phase_finish` JSONL rows with pytest’s `report.duration`, outcome, and run, command,
worker, source, and test-node identities.
Native pytest commands that already carry progress metadata set
`PACKING_REACHABLE_TEST_PHASES=1` when capturing artifacts.
Other callers can enable it in their environment; without it, the writer keeps its
start, failure, and completion events without quantitative phase rows.
Each worker writes and flushes its own `<stem>.progress-<worker>.jsonl`. Use an absolute
journal stem and keep its output outside the source tree.
The standalone phase-timing CLI enforces both requirements; the generic progress writer
checks only that the stem is absolute.
Completed rows remain useful after process termination; an unfinished phase has no
measured duration, and a missing session completion leaves the run incomplete.
Flushing does not guarantee survival of a host or storage failure.
Upload runs after success or failure.
Pytest writes JUnit at exit, so a hard kill can leave only partial logs and an unmatched
start; loss of the runner can also prevent upload.
Neither case is a completed timing observation.

For a local checkpoint, select a fresh output directory outside the source tree:

```bash
PACKING_VALIDATION_ARTIFACT_DIR="$(mktemp -d /tmp/packing-validation.XXXXXX)" \
  uv run --frozen --all-extras --group dev packing-validate
```

Use `python -m devtools.checkpoint_manifest pack DIRECTORY ARCHIVE` to retain a flat
checkpoint directory as a deterministic tar.gz without macOS metadata (`._*`,
`.DS_Store`). The archive keeps the original receipt bytes; Git revision and path
identify repository-owned evidence under
[OR-16](operating-rules.md#or-16-use-git-for-repository-integrity-reserve-checksums-for-real-trust-boundaries).
New packs do not create checksum sidecars.
The `check` command remains available for the already retained legacy manifests; it
compares archive bytes with those records and does not certify the checkpoint’s outcome
or the truth of its provenance fields.

From `packing/`, check those retained manifests with:

```bash
uv run --frozen --all-extras --group dev python -m devtools.checkpoint_manifest \
  check benchmarks/validation-efficiency/checkpoints/*.manifest.json
```

The [engineering campaign](packing/benchmarks/validation-efficiency/README.md) records
controlled optimization comparisons separately from checkpoint evidence.
Its maintained instrument retains raw output and receipts; its generated report
validates the selected tests, outcomes, and comparison regime before calculating an
exploratory result.

From `packing/`, add `--phase-timings` to record phases with the standalone instrument:

```bash
uv run --frozen --all-extras --group dev python -m benchmarks.validation_timing \
  --root . --label phase-diagnostic --output-dir /tmp/packing-phase-samples \
  --phase-timings --repeats 1 --workers 2 --timeout 60 \
  tests/test_validation_timing.py
```

This option is off by default and requires an absolute output directory outside the
checkout.
It loads the maintained progress plugin, checks its active capability and path,
and records journal stems in the start/end receipts.
A timeout or failed observation ends a phase-enabled repeat sequence.
A hard kill of the recorder can leave a start receipt without an end receipt; retain
that partial evidence and confirm descendant cleanup before another run.
JUnit may be absent, so do not infer complete coverage from a surviving journal alone.

Use the fixed `phase-overhead-v2` comparison to measure the recorder’s cost on clean
current source, with a new output directory outside the checkout.
The recorded process-visible CPU count must be exactly two; the reader refuses other
counts. Provision the declared 4 GiB hard memory limit, no swap and one owned workload,
and run the capture through an external supervisor with a 300-second budget.
These limits are run preconditions; the timing CLI does not install them.
After that supervision is in place, run from `packing/`:

```bash
uv run --frozen --all-extras --group dev python -m benchmarks.validation_timing \
  phase-overhead --root . --output-dir /tmp/packing-phase-overhead
uv run --frozen --all-extras --group dev python -m benchmarks.validation_report \
  phase-overhead --root /tmp/packing-phase-overhead
```

The comparison runs six observations in `off,on,on,off,off,on` order, with 1,000 cases,
two pytest workers, one inner worker and one native thread per observation.
It measures the whole timing CLI, including startup and output capture.
The reader requires identical successful case selections and, for each enabled
observation, all 3,000 completed phases with totals matching that observation’s JUnit.
It reports all six times, ranges, medians, the median ratio and added median seconds;
`accepted` requires a ratio at most 1.05 and an increase at most 3 seconds.
Keep a failed or interrupted comparison and stop without replacing samples.
Interpret this decision only for the recorded fixture and execution regime.
The reader can replay a relocated complete evidence directory without the original
checkout or interpreter.
Raw receipts include local paths and commands; review them before public retention.

### The gate’s standing cost, which a W5 block reads rather than re-measures

Start with `packing-validate --budgets` and the [dated hosted runs](#the-tiers).
The register owns enforceable cost declarations; the run receipts supply observations
and attribution. Establish a comparable baseline when the reference is unmeasured,
outdated, or a different execution shape.

The
[current W5 plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
requires a baseline, profile, target, and equivalence guard before accepting an
optimization. Retain raw measurements and generate their report.
Do not replace those records with a timing comment or treat an incomplete CPU lower
bound as total test CPU. The prior
[efficiency infrastructure plan](docs/project/specs/active/plan-2026-08-25-research-loop-efficiency-infrastructure.md)
and
[gate validation plan](docs/project/specs/done/plan-2026-08-29-gate-validation-speed.md)
retain the earlier experiments and their outcomes.

### What a deep run repeats, and what that licenses

The ordinary full checkpoint runs on every push to `main`, on the daily schedule and on
dispatch, and nothing about it is scoped to the change.
How much of it repeats work whose inputs did not move is a measurement, and it has a
tool rather than an opinion:

```shell
uv run --frozen --all-extras --group dev packing-validate --format json > run.json
uv run --frozen --all-extras --group dev python -m devtools.measure_gate_repetition \
    --timings run.json --days 30 --attribution
```

It prices every deep run in a window against the run before it, taking reachability from
`Step.touches` and seconds from a real run summary.
A step the summary does not price, prices twice over, or records as skipped is a
refusal, because a step priced at zero repeats for free by arithmetic rather than by
evidence.

Three of its numbers, measured on 2026-09-05 over thirty days, set the shape of any skip
rule and none of them is about `touches`:

- **13 of 70 deep runs ran against a tree that had not moved** since the run before
  them. Every one of those repeated the whole gate.
- **53 of 55 merges to `main` carried a tree byte-identical to the pull-request head**
  merged, so the pull-request surface had already run against exactly those bytes.
- **8 of the 66 steps then declared no `touches` at all**, deliberately, and they are
  the expensive ones — so `touches` cannot prune the deep surface by cost.
  The escape hatch that protects a mis-declared pattern is reachable by 17 of 1,933
  tracked files, 0.9 per cent, which is far less protection than its own docstring
  assumes.

**The exact content address here is the git tree id, not a pattern.** Equal tree ids
mean equal bytes for every tracked file, including the code that does the verifying —
which is strictly stronger than hashing the artifacts a step reads.
**But it addresses only the tree**, and four steps in this gate answer to something
else. `campaign record` judges four refusals — an expired lease and a passed session,
workflow-phase or delegation deadline — against a reference instant, which until `D-468`
was the wall clock and is now HEAD’s committer date; two runs of one commit therefore
agree, and two commits carrying the same tree still need not.
`bead tree` reads the bead store in `.git/tbd/data-sync-worktree`, which is not in any
tree, and so does `tier ceilings are declared and not slack`, which refuses an advisory
pull-request wall whose tracking bead is closed or unknown.
For that reason `bead tree` fails a record’s deferral whose bead is no longer open only
in a change that touches a record declaring deferrals, and reports it as a warning
anywhere else ([the runbook](packing/campaign/result-import.md#stage-0-sweep)), so
closing a bead does not turn every pull request red.
`provenance: recorded commits are reachable` reads the git graph and the clone depth —
`D-226` is the run where CI discarded the history its own provenance gate needed.
A rule that skips on tree identity has to keep running those four; what `D-468` licenses
is narrower and exact, that a scheduled rerun of the *same commit* now agrees with the
run before it, which is what the unmoved-tree count above is made of.
`tests/test_gate_repetition.py` holds that agreement as an assertion rather than a
paragraph.

### Codex research-loop rollups

Use the recursive JSONL scanner when a clocked research session is slow, after a
material validation-surface change, and as an input to a recurring W5 efficiency sample:

```shell
uv run --frozen python -m devtools.codex_log_rollup \
  --sessions-root ~/.codex/sessions \
  --root-id <codex-task-id> \
  --format markdown
```

Repeat `--root-id` to compare task trees, use `--format json` for the stable
`CodexEfficiencyRollup/v2` contract, and add `--include-turns` only when the full turn
tree is needed. The scanner follows descendant task ids, removes inherited history from
current and legacy subagent logs, correlates command polling with its originating
command when the log permits it, and keeps parent active time, recursive agent-time,
active union, and parallel overlap separate.

Interpret the timing bounds literally.
The response envelope is active client time after explicit tools and compaction; it is
an upper bound that still includes API latency, dispatch, suspension, and uninstrumented
gaps. Explicit `Reasoning` and `AgentMessage` item timing is a lower-bound model stream
and is unavailable in older logs.
Do not call either measure provider-side inference latency.
An incomplete live turn ends at its last event, so its totals are lower bounds.

The scanner excludes prompt, message, and reasoning prose from its output, but the
result is not automatically safe to publish: JSON includes local log paths, task ids,
agent paths, token totals, and shortened normalized command excerpts.
Review and reduce a report before retaining it in the repository.
Store compact dated findings and comparison receipts, not raw Codex JSONL or complete
private command histories.

To retain a publishable AgentSession interval, do not archive the full v2 output.
Build the enforced privacy-reduced delta from two explicit cutoffs instead:

```shell
uv run --frozen python -m devtools.codex_task_tree_delta \
  --sessions-root ~/.codex/sessions --root-id <codex-task-id> \
  --start <AgentSession-started_at> --end <snapshot-at> \
  --out campaign/resource-usage/codex-task-tree-<session-id>.yaml
```

`CodexTaskTreeDelta/v1` keeps only additive aggregate counts, timing categories, model
settings and tokens.
It drops prose, paths, child and turn identifiers, and commands.
The AgentSession must declare both the receipt and its operator-attributed `branch`
because Codex records no Git branch; an in-flight snapshot remains a lower bound until a
later checkpoint replaces it.
Declare the receipt by its exact repository-relative path directly under
`packing/campaign/resource-usage/`; basename-only, absolute, traversal and nested paths
are rejected so the checker and renderers cannot resolve different files.

The session schema continues to represent an efficiency session through
`workflow_phases[].workflow: efficiency-loop` and `focus: efficiency`. Recursive timing
belongs in a linked review or versioned scanner artifact because its cardinality and
privacy boundary do not fit the concise session handoff.

## Governing Guidelines

This guide applies the repository guidelines rather than copying them.
Load the current text on demand with `tbd guidelines <name>`; generated `.tbd/docs`
copies are local working state and are not durable link targets.
The applicable names are:

- `general-eng-agent-principles` and `general-coding-rules`;
- `general-tdd-guidelines` and `general-testing-rules`;
- `python-rules`, `python-modern-guidelines`, and `python-cli-patterns`;
- `error-handling-rules` and `backward-compatibility-rules`;
- `golden-testing-guidelines`; and
- `common-doc-guidelines`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
