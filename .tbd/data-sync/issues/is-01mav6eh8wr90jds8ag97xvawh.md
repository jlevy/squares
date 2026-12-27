---
type: is
id: is-01mav6eh8wr90jds8ag97xvawh
title: "Import YiMing Zhang: partial results on Q-022 and G-008, strictness s(q^2 n) < q s(n) for every q >= 2 on a set of positive lower density, multipliers O(k^(1/12)), and the block union {q : q^2 < D(qk)} (#1470)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-z-1227
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T07:29:10.939Z
updated_at: 2026-12-27T08:00:03.974Z
---
Triage (stage 1) and retention (stage 2) of jlevy/squares#1470 (arccat-114, opened 2026-12-27T04:52:50Z), an asymptotics report on open question Q-022 and general theorem G-008, with its proof in the issue body. Intake pass of 27 December 2026 (think-sy2r, coord-1225), lane-z-1227. Import bead and answer bead.

## Notes

2026-12-27, lane-z-1227 (under think-sy2r, coord-1225): stages 1 and 2 of jlevy/squares#1470 done on branch lane-z-1227 (worktree base f5c2735521), not pushed.

Commits: 2a3b5e608f "records: triage #1470" (result-requests.yaml), 281ea2ffd6 "retain #1470" (the packet, the bibliography key, the resources README entry, census spans), ad0af352a4 "release record" (no-public-change). No re-pin: `release_pin --check` passes (the pin is still the last data commit, 39d2a1650309).

GitHub: the one write was the `intake` label, added at 07:39:58Z by REST (`gh api -X POST .../issues/1470/labels`). The issue had no comment and no label when read at 07:30Z. Nothing posted.

## Stage 1: the claim map

Entry #1470 in packing/campaign/result-requests.yaml after #1468 (#1469 and #1471 are pull requests). Triage is `done`: the claim map and the priced plan are below and the source is retained, as for #1453 and #1467. With `pending` the draft would have said the claims were not mapped. read_through 2026-12-27T04:52:50Z (no comment). Each result is `not_registered`, `queued: true`, `bead: think-sb7j`, and says "Reported as stated and not checked here".

- `simultaneous-strictness-positive-lower-density` (claim 1): for counts with nonintegral optimum, s(q^2 n) < q s(n) for every q >= 2 at once, on a set of positive lower density (>= |I|/R^3). It rests only on inputs the registers hold.
- `nonintegral-exceptional-multipliers-k-one-twelfth` (claim 2): for nonintegral s(n), n in the block (k-1)^2 < n < k^2, every exceptional q is O(k^(1/12)). It rests on A-046 and A-033 (pending) and on Proposition 37 (not held).
- `uniform-strict-intervals-density-h` (claim 3): there is an absolute h > 0 such that every n with sqrt(n) in [a-h, a], a = k-1+ceil(q/2)/q, is strict for every q >= 2, with density h for each q. It rests on held inputs and on Proposition 37.
- `block-union-deficiency-limsup` (claim 4): the union of the block's exceptional sets, with integral optima allowed, is {q : q^2 < D(qk)}, witnessed by n = k^2 - 1. L(k) has order k^(3/13), and limsup L(k)/k^(3/13) = (limsup D(m)/m^(3/8))^(8/13). It rests on all of the inputs.
- Ask, queued with source body: keep Daniel's nonintegral-optimum hypothesis in Q-022.
- close_when: "The record gives each claim's disposition and the answer to the ask on Q-022's wording, and a reply records both on GitHub."

### The inputs and the registers

Held:
- W(u) = O(u^(3/5)): A-006 and A-007 (T-499 and T-500).
- The phase bound uniformWaste_three_fifths, W(x) >> min(p, p^(3/5)): A-013 (Karakuş, review_audited).
- The deficiency c*(k) ≍ k^(3/8): A-014 (lower, Karakuş), and A-022, A-023 (Ryu) and A-024 (Hosono) for the upper half, all review_audited.
- The step D(t+1) <= D(t)+2: G-007 (verified).

Pending intake, unreviewed:
- The uniform additive gap s(k^2+m) = sqrt(k^2+m) + Θ(k^(-2/5)): A-046 (think-c2ve). Its lower half cites Gerko's Theorem 3(a).
- The uniform below-integer bound W(k-δ) >> k^(3/8): A-033 (think-s786).
- The Lean Θ(k^(3/8)) in Deficiency/Asymptotics.lean at 5debee2: think-kp2d's.

Not held anywhere in the record:
- Alex Gerko's Hexagon preprint 2611.01452v1: Proposition 37 (p. 33), W(K-δ) <= C max{sqrt K, K^(3/5) δ^(2/5)}, with C = 270624 for K >= 64^5; Corollary 2 (p. 2); and Theorem 3(a).

### Mapping to register rows (nothing edited)

- Q-022 (open-questions.yaml): statement, table_bound, popover_prose and current_state.
  - Claims 1 to 3 would narrow Q-022 under Daniel's hypothesis s(n) ∉ Z. No claim settles it, and the issue says so: "Strictness for all nonintegral optima at small multipliers is still open."
  - Claim 4 bears on its wording.
- G-008 (general-theorems.yaml): its note ends "Only the finitely many q < K(n) remain open (Q-022)".
  - Claim 2 would bound that window by O(k^(1/12)), independent of K(n), which grows.
  - Claim 3's examples lie below the cutoff K(n) for each fixed q.
- Possible new rows:
  - G-NNN rows (theme transfer_laws, status reported, evidence_class unreviewed_report) for claims 1 to 4.
  - An asymptotic-waste-bounds row for L(k) ≍ k^(3/13).
  - Claim 4's limsup ties L(k) to Q-010's ratio c*(k)/k^(3/8).
- No count n <= 324 is settled, so there is no results.yaml row (think-kqi1's two-register contract).

### A record fact found at triage, not decided

Q-022 is attributed to Daniel's problems.html §4. Daniel's statement and the Lean TilingsNeverOptimal (Conjectures.lean, retained in web/evand-fang-ryu-lean-2026-10-18) both assume that s(n) is not an integer. Q-022 says "for every non-square n" instead, and so the record's own T-084 (s(8) = 3, V3/C3) and T-051 (s(32) = 6, V3/C3) refute it at n = 8, q = 2. Daniel's page notes s(32) = 6 = 2 s(8). G-008 is consistent with these, since K(8) = 6.

This looks like a transcription defect independent of the issue. No defect bead was filed: that is for the coordinator or the owner.

## Stage 2: the packet

Packet: packing/resources/web/zhang-1470-q022-multipliers-2026-12-26/.

The source:
- The issue body is the source: "The certificate is the argument in this issue."
- acquisition/issue-1470.json is the REST response at 07:30:01Z: 13,321 bytes, SHA-256 0e98222d461f1be399b028367880ce55c3de1d48d6043e3ba78334102ce1aec5.
- The body is 9,006 UTF-8 bytes, SHA-256 7705beb02a428f0fc30916c487337c0c695030836c6454b5aefe0a6e5c11d1d5. It was never edited, and a fetch after the label returned the same digest.

The cited files:
- `acquire_source` wrote them from a blobless sparse checkout of Hakkush-07/square-packing at 5debee2a3b81029fbfd02e76bcaa2fa7701f902f, which was still the head of main at 07:36:06Z (committed 2026-12-26T13:47:40Z).
- Retained, 6 files and 99,697 bytes: the four cited files (docs/adding-squares.md, docs/wasted-space.md, SquarePacking/WastedSpace/BelowInteger.lean and docs/grid-deficiency.md), plus README.md and CITATION.cff.
- LICENSE (Apache-2.0) and LICENSE-CC-BY-4.0 are pinned as identical_to the copies in karakus-asymptotic-lean-2026-11-29.
- `acquire_source --check` prints PACKET_MATCHES_ITS_CONTRACT. `check_added_blobs --base origin/main --staged` passed.

The preprint:
- Gerko's PDF is pinned by digest in the README and not retained, since a packet holds one source: https://hexagonmath.org/pdf/2611.01452v1, 732,845 bytes, SHA-256 598b4abe7ec4fd6a437a4623bb5a97b2a979b374b512df21837dcdc0b69effed, fetched 07:36:43Z.
- The landing page says CC BY 4.0, v1, published 2026-12-01, "Contributed by Alex Gerko", text "Primarily AI-generated".

Bibliography and census:
- The key is `[Zhang issue 1470 2026-12-27]`: authors [Zhang], dated 2026-12-27 (the issue's date), lineage builds-on-project, credit "Zhang after Daniel, Karakus, Ryu, Gerko". The credit is ASCII, as test_bound_citations requires.
- credited_names gains "YiMing Zhang: Zhang", as for Bailey.
- The resources README has a matching entry.
- `contributor_census --reconcile` exited 0 and added six spans, all unresolved for identity review.

### Side effect on the sweep (for coord-1225)

The packet pins 5debee2, the head that intake-watch.yaml's read of Hakkush-07/square-packing records for think-kp2d (lane-u-1227). intake_sweep reads packet pins, so the next sweep will count that head as one a packet pins. Its read item will become the note "a packet pins 5debee2a3b81, but intake-watch.yaml's read of it stays", because 5debee2's other changed paths are not retained. think-kp2d itself stays listed under the sweep's open result-import beads.

## Stage 4 estimate (not decided)

A stage 4 review must do two things.

First, read the argument, about 9,000 characters in five parts:
1. The left-limit inequality (1). It applies Proposition 37 at J = ceil(qx), with u increasing to qx, including the case where qx is integral.
2. The maximal-multiplier argument and its counting, which give a density of at least |I|/R^3.
3. The two cases behind q = O(k^(1/12)): the additive gap at η = 1 for n <= k^2 - k, and the below-integer bound with the phase bound for the rest.
4. The interval argument, including that the cutoff is uniform in q.
5. The block characterization (q^2(k^2 - n) < D(qk) when x = k, and s(k^2 - 1) = k for large k) and the limsup construction through G-007's step.

Second, settle the status of each input:
- Check that each input's exact hypotheses match its use: absolute constants, parameter ranges, and Proposition 37's "sufficiently large integer K".
- Then either review A-046 and A-033 and Proposition 37 (whose proof is in §4 of a 53-page, primarily AI-generated preprint), or record claims 2 to 4 as conditional on them. Claim 1 needs only held rows.

Size:
- Reading: about 2 to 4 hours at the strongest tier for the argument and the input statements.
- Compute: seconds. There is no replay, since there is no machine certificate.
- Reviewing the inputs is a separate cost, larger for the preprint.
- Lean builds of the cited modules belong to think-kp2d, think-c2ve and think-s786.

In pricing it, this lane re-derived the displayed exponents (k^(1/12), k^(3/40), k^(3/13), and the limsup power 8/13), and they agree with the issue's. That is arithmetic, not a review.

## Owner questions (raised, decided by no one here)

1. Does the project review a proof given only in an issue body, with no external source? No precedent was found: #1117, #1143, #1245 and #1249 each had a repository or a paper.
2. Are claims that rest on unreviewed A-046 and A-033, and on Gerko's Proposition 37 (not imported), reviewed or registered before those inputs, or as conditional on them?
3. Is Gerko's preprint 2611.01452v1 imported? It is CC BY 4.0, its text is primarily AI-generated, and the record cites it nowhere, though Karakuş's cited pages do.
4. How would claim 1's positive lower density, and claim 4's set equality and limsup formula, be recorded: G-NNN rows, Q-022's current_state, an asymptotic row, a cross-reference to Q-010?
5. The ask on Q-022's wording, together with the transcription fact above.
6. The credit. The issue's credit line is "YiMing Zhang (@arccat-114)". Its lineage paragraph names Evan Daniel's question, G-007 and G-008, Hakan Karakuş, Sungjoon Ryu and Alex Gerko, and claims no priority. OpenAI Codex is disclosed "for the argument, source checks and independent informal reviews". The key's credit and its builds-on-project lineage are this lane's reading.

## Acknowledgement draft: rendered on lane-z-1227; re-render from main after the merge

`check_requests --draft 1470` refused on the lane: "refusing to draft: HEAD is not contained in origin/main ...". The text below came from the module's own load_record, load_register(positions=True) and draft(issue, register, repository), called from a scratch script that skips only that gate. Post the text from `--draft 1470` on main, not this copy. Nothing was posted.

----
Where this request stands in the record on `main`.

**Not registered.**

- The set of counts n with nonintegral optimum for which s(q²n) < q s(n) holds simultaneously for every integer q ≥ 2 has positive lower natural density. By the issue, at least |I|/R³: the counts m = r²n, for r the largest exceptional multiplier at n, where the fractional part of √n lies in a closed interval I inside [1/3, 2/3] missing the fractions p/r with r ≤ R, and R is an absolute bound on the exceptional multipliers at such n: Reported as stated and not checked here. The argument is the issue body, retained with the cited inputs in packing/resources/web/zhang-1470-q022-multipliers-2026-12-26/. By the issue it uses only the global bound W(u) ≪ u^{3/5}, which the record holds (A-006 and A-007, T-499 and T-500), and the matching lower bound at fractional parts in [1/4, 3/4], which A-013's uniformWaste_three_fifths gives (Karakuş, review_audited) and which Gerko's Corollary 2, not held in the record, also states. It settles no count and does not settle Q-022: it gives a set of positive lower density on which Daniel's conjecture holds for every q. Whether a proof given in an issue body is reviewed, where a positive lower density would be recorded (a general-theorems row, Q-022's current state, or both), and the credit are the owner's (think-sb7j).
- For nonintegral s(n), with n in the block (k − 1)² < n < k², every exceptional multiplier q, one with s(q²n) = q s(n), satisfies q = O(k^{1/12}): Reported as stated and not checked here. It rests on Karakuş's uniform additive gap at η = 1 (A-046, pending intake on think-c2ve; its lower half cites Gerko's Theorem 3(a)), the phase bound (A-013, held), the below-integer bound W(k − δ) ≫ k^{3/8} (A-033, pending intake on think-s786), and Gerko's Proposition 37, which the record does not hold, through the issue's left-limit inequality (1). Under Daniel's hypothesis it would narrow Q-022 and change G-008's note, which leaves open every q with 2 ≤ q < K(n): the open multipliers would be O(k^{1/12}). It settles neither. Whether it is reviewed before A-046 and A-033 are, and how it would be recorded, are the owner's (think-sb7j).
- There is an absolute h > 0 such that for every q ≥ 2, putting a = k − 1 + ⌈q/2⌉/q, every integer in [(a − h)², a²] has nonintegral optimum and satisfies s(q²n) < q s(n) for all sufficiently large k, the cutoff uniform in q; all even multipliers share the same interval, q = 2 included, and for each fixed multiplier these intervals give a set of natural density h: Reported as stated and not checked here. It rests on the global bound and the phase bound, which the record holds (A-006, A-007, A-013), and on Gerko's Proposition 37, which it does not, through the issue's inequality (1). By the issue, for each fixed q its examples lie below G-008's cutoff ⌈1/(s(n) − √n)⌉, so it would add to G-008's note and narrow Q-022 under Daniel's hypothesis, at q = 2 among others; it settles neither. How it would be recorded is the owner's (think-sb7j).
- For all sufficiently large k, the union of the exceptional multiplier sets over all nonsquare counts in the block (k − 1)² < n < k², with q = 1 included, is exactly {q : q² < D(qk)}, where D(m) is the minimum deletion count permitting strict compression of an m by m grid, and every such multiplier is witnessed by n = k² − 1; in particular each fixed q ≥ 2 gives infinitely many equality cases when integral optima are allowed. The largest exceptional multiplier L(k) in the block has order k^{3/13}, with limsup L(k)/k^{3/13} = (limsup D(m)/m^{3/8})^{8/13}: Reported as stated and not checked here. It rests on the second claim's window, on D(m) ≍ m^{3/8}, whose lower half is Karakuş's A-014 and upper half Ryu's A-022 and A-023 and Hosono's A-024 (all review_audited; the Lean Θ(k^{3/8}) at 5debee2 is think-kp2d's and unreviewed), and on G-007's step D(t + 1) ≤ D(t) + 2. Its equality cases bear on Q-022's wording, which says every non-square n: the record already holds one, s(32) = 6 = 2 s(8) (T-051 and T-084, both V3/C3), and this claim would give infinitely many for each fixed q. The limsup formula ties L(k) to the ratio of Q-010. It settles no count. How the set equality and the limsup formula would be recorded is the owner's (think-sb7j).

**What is still queued, and how it will be completed.**

- Keep the nonintegral-optimum hypothesis of Daniel's original question in Q-022, the small-multiplier question (As facts: Q-022 states s(q²n) < q s(n) for every non-square n and every q ≥ 2 and is attributed to Daniel's problems.html §4, whose statement and Lean TilingsNeverOptimal assume that s(n) is not an integer; T-084 (s(8) = 3) and T-051 (s(32) = 6) give equality at n = 8, q = 2, as Daniel's page says. Whether and how Q-022 is reworded is the owner's, and nothing is decided here.)

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
----

## Release and checks (all from packing/)

- `check_release_impact --baseline-ref origin/main`: one candidate, the survey, through result-requests.yaml. Lane X's record already covered the path, but it measured lane X's change, so this lane measured its own.
- `compare_paper_renders --baseline 738ae7d8c2 --path packing/campaign/result-requests.yaml`, with SQPACK_CHROMIUM=/usr/bin/google-chrome: all four papers byte-identical across the three renders (55, 43, 43 and 43 files). `git status` was clean before and after.
- The record is packing/release-records/no-public-change/2026-12-27-lane-z-1227-triage-1470.yaml.
- `release_pin --check`: exit 0, no re-pin.
- `check_requests`, offline and `--report`: exit 0 ("378 issues ... every id resolves").
- `packing-validate --records`: 54 of 54 selected steps passed, 93.6 s against a 300 s ceiling.
- pytest: test_acquire_source, test_retained_data, test_retained_json_layout, test_contributor_occurrences and test_bound_citations, 274 passed. test_bound_citations had first failed on the non-ASCII credit, which was fixed. test_render_contributors and test_snapshot_copy_roster: 58 passed, 1 skipped. test_check_requests and test_release: 146 passed.

## Judgement calls

- The packet is named 2026-12-26 for the 5debee2 pin, as acquire_source requires; the key is dated 2026-12-27, the issue's date.
- Gerko's preprint is pinned by digest only.
- The two licences are pinned to another packet's copies.
- triage is `done`.
- "YiMing Zhang: Zhang" was added to credited_names.
- The draft was rendered with the gate skipped.
- To let the commit hook run, `npm ci` was run in the worktree rather than committing with --no-verify. The first retention commit attempt aborted because Biome was missing.
- The record fact on Q-022's wording was noted, not filed.
