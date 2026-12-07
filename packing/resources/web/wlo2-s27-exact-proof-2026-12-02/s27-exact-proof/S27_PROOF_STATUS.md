# Proof status for 27 unit squares

## Latest verified state

All **50,449** canonical vacancy classes are covered by certificates regenerated and replayed in one run on 2 December 2026, with the digests re-recorded for a portable engine build ([s27_portable.receipt](s27_portable.receipt); see the last entry below). The first run, on 1 December 2026 with the first digests, is the ninth-pass entry. The stock integer checker excludes 50,357 of them. Projection trees with only infeasible leaves exclude 8 more, 78 have a checked lower bound of H with attainment open, and 6 attain H = 5 + √2/2.

With the cover, the rack symmetries and Göbel's construction, this is a computer-assisted proof of **s(27) = H** that nobody independent has reviewed. One Lean theorem, `Sq27.s27_lower_bound` ([lean27/Sq27/Final.lean](lean27/Sq27/Final.lean)), covers the whole lower-bound chain on the axioms `propext`, `Classical.choice` and `Quot.sound`. Its two hypotheses are acceptances by Lean checkers, and all of them ran: 7,479 of 7,479 exclusion certificates by `sqcheck` with the header checked by `sqhead`, and 92 of 92 projection certificates by `sqproj` ([s27_lean_replay.receipt](s27_lean_replay.receipt), [s27_lean_headers.receipt](s27_lean_headers.receipt), [s27_lean_projections.receipt](s27_lean_projections.receipt)). Those runs are compiled code. The upper bound is Göbel's packing, verified in the tracker's record and not formalised here. The entries of 2 and 3 December 2026 below record the runs and the kernel check of the cover. The filing documents are [README.md](README.md), [REVIEW_GUIDE.md](REVIEW_GUIDE.md), [claims.yaml](claims.yaml) and [docs/ISSUE_FINAL.md](docs/ISSUE_FINAL.md).

## 30 November 2026 — starting state

The target is the unrestricted equality **s(27) = H**, where H = 5 + √2/2. Göbel's construction attains H. The global lower-bound proof is incomplete.

The centered rack has 32 marks on a reference board of side 5.70712. Each of the 27 tiles chooses a nearest mark in its own square-frame maximum norm. The five unassigned marks define a vacancy set. Four rack symmetries reduce 201,376 vacancy sets to 50,449 classes. The cover uses a concentric core of side 0.9999, and nearest-mark ties are allowed. See [cover and census](s27_feasibility.py).

| Class representative | Established minimum | Evidence |
|---|---|---|
| 11,12,13,19,20 | H | [Four-branch replay](s27_endpoint_class.receipt) |
| 6,8,11,20,24 | H | [Root projection replay](s27_class_6_8_11_20_24.receipt) |
| 7,11,13,19,20 | H | [Three-branch replay](s27_class_7_11_13_19_20.receipt) |

Exact constructions establish attainment in all three classes. The lower bounds combine an independent integer certificate checker, rational interval calculations and Lean geometry. The complete computation-to-geometry chain has not been packaged as one Lean theorem. See [proof and reproduction instructions](s27_endpoint_guard.txt), [row geometry](S27Endpoint.lean), [strip witnesses](s27_endpoints.py) and [two-diamond witnesses](s27_split_endpoint.py).

An earlier bounded pilot reported 64 distinct classes excluded at the reference side. Its [log](s27_pilot.log) and [reproduction driver](s27_feasibility.py) are retained. Together with the three endpoint classes, this leaves 50,382 classes outside the recorded coverage at the start of this log. A bounded search returning undecided does not eliminate a class.

## Development log

Append dated entries here with the exact scope, verification evidence and remaining obligations. Count overlapping exclusions only once.

### 30 November 2026 — shared exclusions

A certificate for a subset of occupied marks can rule out many 27-tile classes at once. Delete every tile outside the subset. Each retained tile still owns its mark under the same nearest-mark rule because the comparison is against the fixed rack of 32 marks. Its containment and pairwise non-overlap are preserved. If the stock checker excludes this smaller arrangement on the reference board, every class occupying all those marks is impossible there and on any smaller centered board. Rack symmetries transport the exclusion. The larger packing's additional occupied marks need no assumptions.

The first six subset certificates passed individual exact replay and jointly excluded 5,173 of the 50,449 classes, before subtracting overlap with the pilot. The final batch count below supersedes this intermediate figure.

A single replayed 14-tile obstruction occupies marks **1, 2, 5, 6, 8, 11, 12, 13, 16, 17, 18, 21, 22, 27**. This support and its symmetry images alone exclude 7,555 vacancy classes. This count overlaps the other certificates and is not added separately.

The first packaged replay accepted 33 subset certificates covering 20,993 classes. Of those, 20 were already in the pilot. The proof trees were trimmed by working backward from an empty tile domain and then replayed with the unmodified checker. Only the checker acceptance is used for the exclusion. This intermediate total is included in the final union.

**Replay.** Use the stock GMP-based `independent_check/e1check.cpp` from Michael Lingzhi Li's `packing-26-unit-squares`, tag `replay-complete-2026-11-27`. The shared exclusions use its original cut and empty-leaf rules. From this workspace run

```sh
python3 -B s27_shared_exclusions.py ENGINE_DIR/e1check s27_shared_exclusions.zip --write-remaining remaining.txt
```

Each archive entry names its occupied marks. The driver reconstructs the exact board, core radius, complete rack and tile count, and gives the complement of the named support to the checker. After acceptance, it enumerates the symmetry-reduced vacancy sets, checks for contradictions with the three known endpoint classes, and subtracts coverage overlaps. The optional output has one still-uncovered canonical representative per line.

The [single-support producer](s27_build_obstruction.py) can regenerate the 14-mark example from scratch. With the stock engine, checker and sqlib.py in ENGINE_DIR, supply a scratch output directory and run

```sh
python3 -B s27_build_obstruction.py ENGINE_DIR OUTPUT_DIR 1 2 5 6 8 11 12 13 16 17 18 21 22 27
```

The regenerated, untrimmed certificate passed with 30,269 cuts. Search used candidate deletion, compact groups of nearby marks, and one-mark replacements. Coverage relies on the retained proof certificates and exact enumeration, independently of how candidates were chosen.

**Final batch result.** The [certificate archive](s27_shared_exclusions.zip) and [replay driver](s27_shared_exclusions.py) reproduce the [acceptance receipt](s27_shared_exclusions.receipt). Its 48 certificates give 192 occupied supports under symmetry and exclude **23,639 of 50,449 classes**. A separate count enumerating five-element subsets of the unused marks produced 94,414 labeled vacancy sets and the same 23,639 canonical classes. The compressed archive SHA-256 is `38a7931cd0596401efbffa7dd7357d3649e8afc4092965b0276aaf6102628890`.

Twenty of the excluded classes overlap the pilot, giving **23,619 new exclusions**. Including the 44 pilot-only exclusions and the three solved endpoint classes leaves **26,763 unresolved classes**. Of 352 non-endpoint classes one mark exchange away from any solved endpoint class, 288 remain unresolved. One such representative is (0,6,8,11,20). The batch establishes class exclusions at the reference side 5.70712 and leaves the unrestricted equality open.

### 30 November 2026 — endpoint neighbors and further shared exclusions

The stock checker accepted a 12-tile obstruction on marks **0, 5, 6, 11, 12, 13, 16, 17, 18, 19, 21, 27**. Enumerating its symmetry images excludes 10,834 canonical vacancy sets. Of these, 787 were in the previously uncovered set of 26,763. This is a single-support count and overlaps other exclusions in the batch.

**A fourth equality witness.** In the original two-diamond layout, move tile 13 (zero-based layout index) vertically down by 7/10, keeping its x-coordinate 1/2 and its orientation fixed. Its new y-coordinate is H − 5/2 − 7/10. The exact wall, non-overlap and nearest-mark checks give vacancy representative (6,8,16,20,24). This class therefore cannot be eliminated on the reference board.

**Lower bound for the fourth class.** Replaying [the class certificate](s27_class_6_8_16_20_24.cert.gz) accepted 422,795 cuts with no splits. At the single projection leaf the northeast endpoint theorem applies, using chord heights 8/25 and 1/4. The shifted construction above gives attainment. Thus the exact minimum is H throughout (6,8,16,20,24). See the [replay receipt](s27_class_6_8_16_20_24.receipt) and [witness check](s27_split_endpoint.py). Reproduce with `python3 -B s27_branches.py TEMP/check s27_class_6_8_16_20_24.cert.gz --vacancies 6 8 16 20 24 --require-complete` and the patched projection verifier described in the proof notes.

All 288 previously uncovered one-exchange neighbors of the original three endpoint classes were tested. The bounded exclusion search produced 267 independently accepted full-occupancy certificates. Of the 21 others, one is the fourth equality class above. A search stopping without an exclusion makes no claim about the other classes.

**Two further equality witnesses.** A finite search over axis-aligned squares and 45-degree diamonds found exact packings at H for (7,8,11,20,24) and (7,11,13,20,24). Each uses 25 axis-aligned squares and two diamonds. Their [coordinates](s27_additional_witnesses.json) are pairs [a,b] denoting (a + b√2)/4. s27_split_endpoint.py independently tests the 108 wall and 351 pair conditions per packing, all nearest-mark assignments and the canonical vacancy class using exact arithmetic. Only these positive witnesses are inferred from the finite search.

**Lower bounds for both new discrete witnesses.** The exact projection checks accepted [425,862 cuts for (7,8,11,20,24)](s27_class_7_8_11_20_24.receipt) and [456,602 for (7,11,13,20,24)](s27_class_7_11_13_20_24.receipt). Each complete tree splits at y₆ = 1890/1024 and y₂₅ = 3915/1024. Two leaves are infeasible. The northeast row theorem covers the remaining leaf, including its split boundaries. Together with the exact witnesses this proves H is the attained minimum for each entire class, bringing the total to **six**. The projections use the existing interval and Lean geometry without changing the theorem. To replay either, pass its sibling .cert.gz file and its five mark indices to s27_branches.py with the patched checker and --require-complete.

**Second-pass census.** The new exclusions cover **4,076 previously uncovered classes**. Three further classes were solved at equality, reducing the outstanding count from 26,763 to **22,684**. Within the original three-class neighborhood, 18 of 352 non-endpoint neighbors remain open. Relative to all six exact classes, 188 of 597 non-endpoint one-exchange neighbors remain open. These two neighborhoods overlap.

The [recipe manifest](s27_pass2.recipes) retains 294 additional obstructions after dropping redundant jobs. Each line gives the orientation bins, node budget, SHA-256 of the plaintext certificate, and occupied marks. The verifier regenerates each proof, runs stock e1check, requires matching hashes, and takes the union with the first archive. The independent combinatorial cross-check generated the five-vacancy completions of every occupied support and obtained 110,700 labeled sets, or **27,719 canonical exclusions**. Of the 64 pilot classes, 24 are in this union. The accounting is 27,719 exclusions + 40 pilot-only exclusions + 6 exact endpoint classes + 22,684 unresolved = 50,449.

From this directory use Python 3.11 or later with stock engine, sqlib.py and e1check together in ENGINE_DIR. These regeneration parameters are pinned to the same upstream tag used in the first batch. A producer which emits a different proof can fail the byte-level hash comparison even if its proof is mathematically valid.

```sh
python3 -B s27_shared_exclusions.py ENGINE_DIR/e1check s27_shared_exclusions.zip --recipes s27_pass2.recipes --jobs 5 --write-remaining remaining.txt
```

The [combined replay receipt](s27_pass2.receipt) records the checker results and overlap-adjusted count. The recipe manifest SHA-256 is `de752cb5c0d1226928ba31f2edd261cc3d60f067973278aa7b934b5f02e7ab9e`.

The remaining 18 representatives from the original one-exchange neighborhood are listed here for the next search pass. Each survived the stated bounded tests.

```text
5,6,8,20,24
5,7,13,19,20
5,7,20,23,25
5,8,15,22,24
5,12,13,19,20
5,12,18,19,20
5,12,18,20,24
5,14,15,17,18
6,8,11,19,20
6,11,13,19,20
6,11,13,20,24
6,12,18,19,20
6,12,18,20,24
7,8,11,19,20
7,11,18,19,20
7,11,19,20,23
7,14,15,16,17
11,12,15,18,19
```

### Third pass on the 18 surviving neighbors

The same nine-square endpoint argument applies after either board reflection and after exchanging the two axes. The replay now selects candidate middle and row owners from projected centers, checks that the nine owners are distinct, then tests their full rational pose intervals. The first six completed class replays using this change cover three corners, including the southeast corner for vacancies (5,8,15,22,24). This establishes lower bounds. Attainment requires a separate packing witness.

### 1 December 2026 — tighter rational checks

The row checker now cancels the shared board translation in center differences and uses the exact local coordinates of the anchor. It searches rational heights from 1/4 to 7/20 and can use a different height on each side of the anchor's zero tilt. The Lean row lemma bounds the loss in weighted tip support by a quadratic in the anchor's sine. This admits some tilts above 1/25 when the chosen chord is low enough. The Lean endpoint argument now accepts intervals for the four tip-to-middle offsets directly. These offsets are distances between the actual tiles, so centered translation into the reference board cancels. The argument applies to any smaller packing with the projected poses. The area bound gives the required L ≥ 5 for 27 tiles.

At 256 orientation bins the refined checks cover 14 of the 18 neighbors. A 384-bin replay covers (5,12,18,19,20) as well. The three remaining classes at this stage are (5,14,15,17,18), (7,11,19,20,23) and (7,14,15,16,17). Their surviving 256-bin leaves have broad position and tilt intervals. Those branches were sent to a deeper coordinate-split search.

Adding up to five splits per branch closed the last three classes. Each new split bisects the widest remaining center interval at the nearest multiple of 1/1024. Their 256-bin trees have 10, 35 and 16 leaves, respectively. All 18 class trees contain 115 leaves, including 45 infeasible leaves and 70 projections that satisfy the local endpoint inequalities. Both children of each coordinate split include the shared boundary. A freshly built integer checker replayed all 8,784,186 cuts across the 18 certificates.

All 18 representatives were in the prior unresolved set. The census becomes 27,719 shared exclusions + 40 pilot-only exclusions + 6 attained minima + 18 further lower bounds + 22,666 remaining classes. This completes the lower-bound check for the original one-exchange neighborhood. Across the neighborhood of all six attained classes, 170 of 597 non-endpoint neighbors still need coverage. [Recipes](s27_pass3.recipes) · [Receipts](s27_pass3.receipt)

To regenerate these certificates, use the pinned engine from the shared exclusions and build the projection checker as described in the proof instructions. Run the command below with the prior 22,684-class census file from the shared exclusion verifier. The replay checks every plaintext digest, integer certificate and rational projection. Lean checks the row and tip implications separately. [Replay driver](s27_neighbor_replay.py) · [Checker build instructions](s27_endpoint_guard.txt) · [Lean geometry](S27Endpoint.lean)

```sh
python3 -B s27_neighbor_replay.py ENGINE_DIR CHECKER --remaining PRIOR_CENSUS
```

At side H, the weighted span inequality forces the two components of the middle square's normal to equal √2/2. Every packing represented by these projected leaves that attains H must therefore have a 45° middle square in at least one of the checked corners. Lean verifies this condition in `bisector_at_endpoint`. It reduces the search for attainment witnesses to layouts with that exact orientation. [Weighted span and equality lemmas](S27Endpoint.lean)

### 1 December 2026 — wider one-exchange census

The fourth pass targets the 170 still-open canonical classes that are one vacancy exchange from at least one of the six attained classes. The producer first tries 128 orientation bins at the root and then a bounded 112-bin search of up to 65 nodes. Every exclusion used in the census must replay with the stock integer checker. For a sample of the root exclusions, the search also tries deleting occupied marks to obtain smaller obstructions that cover multiple classes.

The checked 17-tile support {3,4,8,9,10,14,15,19,20,23,25,26,27,28,29,30,31} excludes 456 of the 22,666 previously open canonical classes on its own. The census takes the union over all accepted support images. The 256-bin corner replay also covers four classes that survived the initial exclusion searches, including (5,7,20,23,24), where one row uses different chord heights for the two signs of the anchor's tilt.

A separate bounded search checked the 170 classes on the same restricted coordinate grid used to find the earlier discrete witnesses. It tried axis-aligned squares and 45° diamonds, without finding a new witness at H. Eleven classes reached the node budget. The grid and orientation restrictions leave attainment open.

Single-mark deletions from the 17-tile support yielded checked 16- and 15-tile obstructions at finer angle resolutions. The 15-tile support {3,4,8,9,10,15,20,23,25,26,27,28,29,30,31} excludes 2,429 of the 22,666 previously open canonical classes on its own. The gain comes from using the same obstruction in every vacancy class that retains all its marks, including reflected copies.

Further single-mark deletions produced several checked 14-tile obstructions and a 13-tile one. The support {3,4,8,10,14,15,19,20,23,25,26,29,30} alone covers 1,904 of the previously open classes. Its coverage overlaps the earlier 15-tile support, so only the union contributes to the updated census.

Deleting mark 23 from the 13-tile support yielded a 12-tile certificate at 96 orientation bins. The retained marks are {3,4,8,10,14,15,19,20,25,26,29,30}. Its four symmetry images cover 2,445 of the previously open classes on their own.

The initial search completed on all 170 neighbors. The stock verifier accepted 159 root exclusions and two branched exclusions. Eight of the nine survivors have checked lower bounds at H. For the last survivor, (7,11,15,19,23), the 256-bin tree establishes the lower bound on y₆ ≤ 1890/1024 and y₂₅ ≤ 3915/1024. The y₆ ≥ 1890/1024 branch is infeasible. The branch y₆ ≤ 1890/1024 and y₂₅ ≥ 3915/1024 initially had a broad projection. Bisecting y₂₉ at 4794/1024 in that branch produces two infeasible children. The final replay checks all 32 leaves of the adaptive tree, including the corner inequalities in the other branch. All nine survivors now have the lower bound H, completing coverage of the 170 neighbors.

All 120 retained exclusion recipes regenerated with matching digests and replayed. Their union covers 7,091 previously open canonical classes. Enumeration of the five-vacancy completions of every occupied support gives the same count as the occupied-mask test. The combined census has 34,827 shared exclusions, 23 pilot-only exclusions, six attained minima, 27 further lower bounds and 15,566 classes still open. [Exclusion recipes](s27_pass4_exclusions.recipes) · [Projection recipes](s27_pass4_projections.recipes) · [Projection receipts](s27_pass4_projections.receipt)

Regenerate the two sets of certificates and compute the union with the prior coverage using the following commands. CHECKER is the projection checker built with s27_opposite.patch. [Build instructions](s27_endpoint_guard.txt)

```sh
python3 -B s27_shared_exclusions.py ENGINE_DIR/e1check s27_shared_exclusions.zip \
    --recipes s27_pass2.recipes --recipes s27_pass4_exclusions.recipes \
    --write-remaining AFTER_EXCLUSIONS --jobs 6
python3 -B s27_neighbor_replay.py ENGINE_DIR CHECKER \
    --manifest s27_pass3.recipes --manifest s27_pass4_projections.recipes \
    --remaining AFTER_EXCLUSIONS
```

### 1 December 2026 — anchor orientations at equality

The weighted support of a projected row is at least its required support plus s²/100, where s is the sine of the anchor's tilt from the wall. The two margins add in the weighted span. At side H, the middle square's 45° orientation already saturates the span bound, so both margins vanish. Any packing that attains H in one of the checked corner projections therefore has two axis-aligned row anchors and a 45° middle square at that corner. This is a necessary condition for attaining H. [Lean lemmas](S27Endpoint.lean)

### 1 December 2026 — census beyond the one-exchange neighborhood

The 15,566 open representatives have minimum vacancy-exchange distances of two, three, four or five from the known attained classes. The counts at these distances are 3,350, 8,460, 3,697 and 59, using all four rack images of each attained class. The next search samples across the full uncovered census, shrinks the marked supports of successful exclusions, and tests nearby supports for reuse. Every retained exclusion is accepted by the independent integer checker. Coverage is counted by the union of the four rack images.

The support restriction step now has a Lean lemma. A marked packing witnesses a fixed admissibility condition at every occupied mark and separation between distinct occupied marks. Restricting the occupied set preserves both conditions. An obstruction on a support therefore excludes every vacancy class disjoint from that support. The admissibility condition keeps the full rack in the nearest-mark comparison. [Support restriction and vacancy exclusion](S27Owner.lean)

All 64 representatives in the initial sample now have checked exclusions. The root-and-shrink search succeeded on 62. The higher-resolution follow-up excluded the remaining two. The 240 substitutions in previously known small supports and 120 supports drawn from spatial windows produced no accepted exclusion under their tested settings. Nearby substitutions in the newly found supports did better. Nine of 140 selected tests produced retained exclusion recipes.

For vacancies (5,8,15,17,18), the stock searches were undecided. The adaptive 256-bin certificate has seven leaves. Three are infeasible and four satisfy the southeast endpoint inequalities, with middle mark 9 and rows (3,2,1,0) and (10,20,26,31). This establishes the class lower bound H. Attainment is open. [Replay receipt](s27_pass5_projections.receipt)

The second sample selected 40 representatives in eight-class batches from the uncovered census. Thirty-eight have direct exclusions. Of the other two, (2,11,14,20,29) was excluded by the 96-bin, 65-node follow-up, and (5,8,15,17,18) used the corner proof above. A restricted grid search of its four projected leaves found no attainment witness with only axis-aligned squares and 45° diamonds.

The fifth pass retains 110 stock-checker exclusion recipes. Their symmetry images exclude 4,417 previously open classes. Direct bitset counting and enumeration of the five-vacancy completions give the same set. The combined census consists of 39,246 shared exclusions, 21 pilot-only exclusions, six attained minima, 28 further lower bounds and 11,148 unresolved classes. The unresolved counts by minimum vacancy-exchange distance two through five are 2,789, 6,144, 2,191 and 24. [Exclusion recipes](s27_pass5_exclusions.recipes) · [Projection recipe](s27_pass5_projections.recipes)

```sh
python3 -B s27_shared_exclusions.py ENGINE_DIR/e1check s27_shared_exclusions.zip \
    --recipes s27_pass2.recipes --recipes s27_pass4_exclusions.recipes \
    --recipes s27_pass5_exclusions.recipes --write-remaining AFTER_EXCLUSIONS --jobs 6
python3 -B s27_neighbor_replay.py ENGINE_DIR CHECKER \
    --manifest s27_pass3.recipes --manifest s27_pass4_projections.recipes \
    --manifest s27_pass5_projections.recipes --remaining AFTER_EXCLUSIONS
```

### 1 December 2026 — the two full rows at equality

At side H the two projected rows use all their weighted support. The aligned anchor's wall and depth inequalities then become equalities. Its center is at (7/2,1/2) in the row's corner coordinates. The four contacting chords have consecutive longitudinal centers one unit apart. If a follower tile were tilted, strict chord clearance would put a shared endpoint in that tile's interior, where it cannot meet the preceding tile's closed square. Lean therefore forces all four tiles of each row to be axis-aligned and fixes their longitudinal centers. Each checked corner at equality has eight axis-aligned row tiles and one 45° middle tile. The follower centers can still vary in the perpendicular direction within their constraints. [Endpoint rigidity lemmas](S27Endpoint.lean)

### 1 December 2026 — the southeast orientation obstruction

The four surviving projections of (5,8,15,17,18) share the same intervals for marks 23, 24 and 28. An exact continuous-center calculation found a contradiction when 23 is a 45° diamond and 24 and 28 are axis-aligned. Deleting the other tiles from that local calculation left the contradiction intact.

The obstruction has a direct check. Reflect the rack in its horizontal midline. Mark 18, although vacant, still competes with mark 24 in assigning ownership. If tile 24 is axis-aligned, the checked box makes the vertical gap the maximum-norm distance to 18. The nearest-mark inequality gives y₂₄ ≤ (1.77 + 2.64)/2 = 2.205. The two closed axis-square corners facing the diamond must be outside its open interior. This gives x₂₄ + y₂₄ − x₂₈ − y₂₈ ≥ 2 + √2. The recorded enclosures give at most 5.41402 − 1.99995 = 3.41407, strictly below 2 + √2.

The folded sine intervals exclude 0° for 23 and 45° for 24 and 28. Every packing in this class on the reference board therefore requires an orientation other than 0° or 45°, modulo 90°, among these three tiles. The argument applies at H, where attainment remains open. Lean checks the nearest-mark height and diagonal-corner inequalities. The exact Python check receives its pose intervals directly from certificate replay. [Geometric lemma](S27Endpoint.lean) · [Nearest-mark lemma](S27Owner.lean) · [Projection check](s27_southeast_three.py)

```sh
python3 -B s27_neighbor_replay.py ENGINE_DIR CHECKER \
    --manifest s27_pass5_projections.recipes --class-key 5,8,15,17,18 \
    --check-axis-and-diagonal
```

Searches seeded with the equality positions of the eight corner-row tiles and the orientation of the middle diamond remain undecided for unrestricted orientations. The largest tests used base grids of 512 and 896 bins with extra breakpoints near the fixed orientations, and a node budget of 250,000.

### 1 December 2026 — sixth census pass

The initial root-and-shrink search excluded 85 of the 88 sampled classes. The other three were excluded by the finer follow-up. The sample included all 24 remaining classes at vacancy-exchange distance five from the known attained classes. All are excluded. Testing 160 one-mark deletions from known supports produced no new certificate at the tested resolutions. Nearby mark substitutions in the new supports contributed three verified certificates.

All 85 retained recipes regenerated with matching digests and replayed through the independent checker. The union of their symmetry images excludes 2,025 previously open classes. Direct bitset counting and enumeration of the five-vacancy completions agree. The combined census consists of 41,272 shared exclusions, 20 pilot-only exclusions, six attained minima, 28 further lower bounds and 9,123 unresolved classes. The unresolved counts by minimum vacancy-exchange distance two through four are 2,373, 5,083 and 1,667. [Exclusion recipes](s27_pass6_exclusions.recipes)

For the combined replay, add `--recipes s27_pass6_exclusions.recipes` to the shared exclusion command above. The three projection manifests apply to the resulting census.

### 1 December 2026 — quantitative orientation obstruction

The three-tile proof for (5,8,15,17,18) now excludes closed angle bands. In every surviving projection at least one of tiles 23, 24 and 28 must be farther than arcsin(1/1000), approximately 0.0573°, from both 0° and 45° modulo 90°. The sine enclosures force tile 23 into the diamond band and tiles 24 and 28 into the axis band if all three satisfy the proposed restriction.

Let ε = 1/1000. In each band the cosine of the departure is at least 1 − ε². The vertical component to competing mark 18 still dominates. The tilted nearest-mark inequality gives an upper bound on y₂₄ with a correction depending on the slope and the horizontal offsets of marks 18 and 24. The short diamond-frame component stays strictly below the half-width at each facing corner. Non-overlap then requires both signed long-face inequalities. Adding those inequalities cancels the middle center and retains a single signed sine multiplying the combined coordinate difference. The interval upper bound for the resulting expression is below 1.414207821, which is strictly below √2.

Lean checks the tilted ownership and diamond-face inequalities. The same projection replay command with `--check-axis-and-diagonal` now checks the expanded bands in all four surviving leaves. Attainment with unrestricted orientations remains open. [Projection check](s27_southeast_three.py) · [Ownership lemma](S27Owner.lean) · [Corner lemmas](S27Endpoint.lean)

The same calculation isolates a two-tile restriction. At least one of tiles 23 and 24 is farther than arcsin(1/2500), about 0.0229°, from both 0° and 45° modulo 90°, while tile 28 ranges throughout its certified projection. For that check the lower cosine bound is 1 − ε²/(2 − ε²), obtained from the unit-length identity. It keeps the second-order corner displacement small enough to use the full sine enclosure of tile 28.

Lean also checks the use of rack symmetries in the exclusion count. A mark permutation transports a marked packing when the inverse pose transformation preserves admissibility and separation. Restricting that transported packing to the original support contradicts the support exclusion. [Symmetry lemma](S27Owner.lean)

### 1 December 2026 — seventh census pass

The wider sampling pass found a new class lower bound for vacancies (5,7,10,18,19). The 256-bin tree has two infeasible leaves and four southwest projections. The latter use middle mark 6 and rows (1,2,3,4) and (11,16,21,27). The two tested chord heights along the first row are 1/4 and 8/25. This gives the lower bound H for the whole class. [Projection recipe](s27_pass7_projections.recipes) · [Replay receipt](s27_pass7_projections.receipt)

A half-turn places the same three-tile geometry in the four southwest projections. Here the roles are diamond 24, upper tile 23 and lower tile 30. At least one of the three is farther than arcsin(1/1400), about 0.0409°, from both 0° and 45°. At least one of 23 and 24 is farther than arcsin(1/7000), about 0.00819°, from both orientations when tile 30 is allowed its full certified tilt. Angles are taken modulo 90°. Attainment for (5,7,10,18,19) remains open.

```sh
python3 -B s27_neighbor_replay.py ENGINE_DIR CHECKER \
    --manifest s27_pass7_projections.recipes --class-key 5,7,10,18,19 \
    --check-axis-and-diagonal
```

Both samples, of 96 and 40 distinct representatives, are now covered. The seventh pass retained 144 stock exclusion certificates, all regenerated with matching digests and accepted by the independent checker. Their symmetry images exclude 2,147 previously open classes. Direct bitset counting and enumeration of the five-vacancy completions agree. The combined census has 43,421 shared exclusions, 18 pilot-only exclusions, six attained minima, 29 further lower bounds and 6,975 unresolved classes. The unresolved counts by minimum vacancy-exchange distance two through four are 1,898, 3,979 and 1,098. [Exclusion recipes](s27_pass7_exclusions.recipes)

For the combined replay, add `--recipes s27_pass7_exclusions.recipes` to the shared exclusion command and `--manifest s27_pass7_projections.recipes` to the projection command.

### 1 December 2026 — exhaustive distance-four sweep

The eighth pass starts with a fixed census of 6,975 uncovered representatives. It tests each of the 1,098 distance-four classes, using stock root searches at 24, 40 and 64 orientation bins, in that order. In parallel it samples the nearer classes and shrinks successful supports to look for exclusions that apply to other representatives.

The census audit independently recomputed the union for passes two through seven. Later support certificates cover 22 of the 40 cases initially counted as pilot-only. The historical stock and pilot-only categories are corrected above. The union gives the exact same 6,975 remaining representatives at the start of pass eight.

The replay driver now counts exclusions by enumerating the five-vacancy complements of each accepted support and taking their union in labelled coordinates. A canonical representative is excluded exactly when its mask occurs in that union. This avoids scanning every proof against every class, which is especially useful for the many full-support certificates in the exhaustive sweep. [Census implementation](s27_shared_exclusions.py)

Two alternative ways to shrink a certificate also ran on the residual census. The backwards dependency traversal retained all 27 tiles in each of its 24 tests that produced a root proof. A second trial deleted a mark and kept only cuts whose reasons still held. It yielded no accepted smaller proof in eight sampled classes. The exact geometric search remains the source of the smaller support recipes in this pass.

All 1,098 distance-four cases are covered. The stock root sweep accepted 1,080. Seventeen of the eighteen root survivors have stock follow-up exclusions. The last, (2,5,10,17,19), has a 256-bin tree with three coordinate splits and four infeasible leaves. The stock GMP checker accepted that tree directly, and the fixed-split recipe regenerated with the same digest. This is a full exclusion on the reference board. [Fixed-split recipe](s27_pass8_projections.recipes) · [Receipt](s27_pass8_projections.receipt)

The nearer search covered 64 distinct distance-two and distance-three representatives in two samples. The exploratory shrink run was stopped at this checkpoint, with all accepted certificates retained. The eighth pass retains 1,124 stock recipes that cover 1,382 previously open canonical classes. Each certificate was accepted by the independent checker when produced. Fifteen representative root recipes across all three sweep grids independently regenerated with matching digests. The additional fixed-split exclusion brings the pass-eight gain to 1,383 classes. [Stock recipes](s27_pass8_exclusions.recipes)

The combined census has 44,803 stock exclusions, 18 pilot-only exclusions, one separately replayed fixed-split exclusion, six attained minima, 29 further lower bounds and 5,592 unresolved classes. The exact unresolved set has 1,822 distance-two and 3,770 distance-three representatives.

For a full replay of the current census, use all stock manifests and then the five manifests that use the fixed-coordinate replay driver. The eighth-pass manifest in the second command has only infeasible leaves.

```sh
python3 -B s27_shared_exclusions.py ENGINE_DIR/e1check s27_shared_exclusions.zip \
    --recipes s27_pass2.recipes --recipes s27_pass4_exclusions.recipes \
    --recipes s27_pass5_exclusions.recipes --recipes s27_pass6_exclusions.recipes \
    --recipes s27_pass7_exclusions.recipes --recipes s27_pass8_exclusions.recipes \
    --write-remaining AFTER_EXCLUSIONS --jobs 6
python3 -B s27_neighbor_replay.py ENGINE_DIR CHECKER \
    --manifest s27_pass3.recipes --manifest s27_pass4_projections.recipes \
    --manifest s27_pass5_projections.recipes --manifest s27_pass7_projections.recipes \
    --manifest s27_pass8_projections.recipes --remaining AFTER_EXCLUSIONS
```

### 1 December 2026 — ninth pass: all 50,449 classes covered

The ninth pass starts from the 5,592 unresolved classes and the 18 classes that rested only on the pilot log. Earlier passes tested 64 representatives at vacancy-exchange distances two and three. This pass searches every class individually. A stock root search at 24, 40 and 64 orientation bins excludes 5,217 of the 5,592 at a single node (780, 3,705 and 732). Deeper stock searches, up to 128 bins and nine nodes, exclude 319 of the 375 survivors. The last 56 resist every stock search that was tried. They are closed by projection trees, described below.

The 18 pilot-only classes now have regenerated stock certificates, so the census no longer uses the pilot log. [Exclusion recipes](s27_pass9_exclusions.recipes) has 5,554 rows: the 5,536 newly excluded classes and those 18. By bins and nodes the rows are 24:1 782, 32:1 4, 40:1 3,706, 64:1 740, 64:9 109, 96:1 151, 96:9 7, 128:1 50 and 128:9 5. All 5,554 are full 27-tile supports.

[Projection recipes](s27_pass9_projections.recipes) has 56 rows, each a 256-bin tree with 0, 2, 5 or 8 extra coordinate splits (49, 3, 3 and 1 classes). Six of the 56 have every leaf infeasible: (5,12,16,18,20), (6,9,16,18,20), (6,11,15,19,24), (6,14,16,17,20), (6,14,16,18,20) and (11,13,15,17,19). Like (2,5,10,17,19) in pass eight, they are excluded on the reference board and need no corner test. The other 50 give the lower bound H through the corner test of [s27_opposite.py](s27_opposite.py), with attainment open.

Two corrections to earlier counts. The class (7,11,14,15,23) has been counted among the lower bounds since pass four, but its tree has a single leaf and that leaf is infeasible, so it is also excluded on the reference board. The pass-eight entry records regeneration of 15 of its 1,124 recipes. This run regenerated all 1,124 and every digest matched.

**Result of the full replay.** Each class is counted once.

| Classes | Covered by |
|---|---|
| 50,357 | exclusion on the reference board, regenerated and accepted by the stock integer checker |
| 8 | projection tree with every leaf infeasible, accepted by the patched checker. Two come from earlier passes, (7,11,14,15,23) and (2,5,10,17,19), and six from this one |
| 78 | projection tree giving the lower bound H through the corner test, attainment open (28 from earlier passes, 50 new) |
| 6 | attained minimum H |
| **50,449** | **uncovered: 0** |

The independent recount over all 201,376 labelled vacancy sets also covers every set. The accepted exclusion supports have 29,752 distinct images under the rack symmetries. The run took 5,900 seconds with four workers at low priority.

**Argument.** Suppose 27 unit squares pack in a square of side L < H. By area L ≥ 5. If L < 5.70, replace L by 5.70, which encloses the same packing concentrically, as in [s27_endpoint_guard.txt](s27_endpoint_guard.txt). Now 5.70 ≤ L < H. The packing sits concentrically in the reference board of side 5.70712. The exact cover check shows that every pose contained in the board has a mark inside the concentric 0.9999 core of its tile. Each tile therefore takes a nearest mark in its own maximum norm that lies strictly inside the tile. Distinct tiles take distinct marks, and five marks stay vacant. A rack reflection takes the vacancy set to its canonical class. For an excluded class, an accepted support lies in the occupied marks and no such packing exists on the board. For a projection class, every pose of the packing lies in one leaf of the tree. An infeasible leaf contradicts the packing. At any other leaf the corner test supplies the hypotheses of `projected_row_support` and `endpoint_from_offsets` in [S27Endpoint.lean](S27Endpoint.lean), and the conclusion H ≤ L contradicts L < H. So no packing with L < H exists. Göbel's construction gives side H. If every step above holds, s(27) = H.

**Replay.** [s27_verify_all.py](s27_verify_all.py) replaces the two-command replay in the eighth-pass entry. A class counts only through a certificate regenerated and replayed in the run. The pilot log is not read, and the run exits with an error if any class is uncovered. It runs the exact cover check, the 48 archive certificates, the seven exclusion manifests, the 86 projection trees, the six stored attained certificates, the canonical census and the labelled recount.

```sh
python3 -B s27_verify_all.py ENGINE_DIR --jobs 4 --receipt s27_pass9.receipt \
    --write-excluded EXCLUDED
```

ENGINE_DIR holds `engine.cpp`, `sqlib.py` and the binaries `engine`, `e1check` and `check`. It was built from [packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares) at commit 62c2534d67872d16757482f12a92a4a87c42ed75, which carries the tag `claim-2026-11-26`. The tag `replay-complete-2026-11-27` named in the first entry was not fetched.

```sh
git show 62c2534:independent_check/e1check.cpp > e1check.cpp
# engine.cpp and sqlib.py are exclusion/engine.cpp and exclusion/sqlib.py at that commit plus one trailing newline
c++ -O2 -std=c++17 -o engine engine.cpp
c++ -O2 -std=c++17 -I/opt/homebrew/include -L/opt/homebrew/lib e1check.cpp -lgmp -o e1check
patch -s -o check.cpp e1check.cpp < s27_opposite.patch
c++ -O2 -std=c++17 -I/opt/homebrew/include -L/opt/homebrew/lib check.cpp -lgmp -o check
```

| File | SHA-256 |
|---|---|
| e1check.cpp | 9078389d7c1a883d1a14f184f36bbea6605392993d8b0b9d87628dfb18b629e8 |
| engine.cpp | 7adc4d911f67c2e75b2ed9dd792625eaf214f9192cd15a5e465e6bd7d0ae0b85 |
| sqlib.py | 8ab7dcee5d11f49ed5ae1846411f2e1a6f598caff9607c779182aa6b6007aca2 |
| check.cpp (e1check.cpp with s27_opposite.patch) | e9e55a8dc66947fd7a47c643152a687e0445b4474ce33701a757a48d954d10e0 |
| s27_opposite.patch | 330cbd4b19a33f63351e01be9134392926129ca5d51e73798b86a84cefd25483 |
| s27_pass9_exclusions.recipes | 8d07b19ab5bddf04f3d4fc7eda22b80b3fe007388310c7da9b97d6d0f4de36d7 |
| s27_pass9_projections.recipes | d5780809d6b87237307aadc640bb9258f9c10a208eac085b0c09afd9bce2d620 |

The toolchain was Apple clang 21.0.0, GMP 6.3.0 and Python 3.13.12. The producer uses floating point, so a different compiler or CPU may regenerate different certificates. A digest mismatch makes the replay refuse the recipe. It is not evidence about the class. To produce new recipes, use `s27_search.py exclude|project ENGINE_DIR TARGETS OUTPUT_DIR`.

**Evidence from this pass.**

- [Full replay receipt](s27_pass9.receipt): the output above, with the replayed projection leaves.
- [Cover check](s27_cover_check.py), [receipt](s27_pass9_cover.receipt): a standard-library exact check that 43 closed angle bins tile [0,1] with the 32 marks and the 0.9999 core. It is independent of the engine and of the census code.
- [Positive control](s27_positive_control.py), [receipt](s27_pass9_positive_control.receipt): exact packings at H, spread by a few parts per million into the board and checked in rational arithmetic, realise 24 labelled vacancy sets in 6 canonical classes from 7,680 sampled placements. All six are the attained classes. None of the 50,357 excluded classes is realised. The patched checker's trace mode carries each packing through its stored certificate with no violation. Twelve fuzz runs of 200 random cuts, 432,000 rule attempts, were all refused.
- [Second implementation](s27_sample_check.py), [receipt](s27_pass9_sample_check.receipt): exact Fractions, sharing no code with `e1check.cpp`. It replays every cut and split, justifies a random sample of 300 cuts per certificate from first principles, and requires every empty-tile leaf to be empty. It ran on 24 random exclusion certificates and the six attained projection certificates, replaying 4,787,665 cuts and justifying 9,000. All 12 deliberately weakened cuts were rejected. Six of the exclusion certificates were also accepted by the stock checker with its integer prefilter off. For the projection certificates it recomputed the pose enclosures at the projection leaves, and they equal the patched checker's.
- [Projection spot check](s27_spot_projections.py), [receipt](s27_pass9_projection_spot.receipt): the same second implementation on nine regenerated pass-nine trees, namely all seven with extra splits and two without. It replayed 5,754,323 cuts and justified 2,700. The leaf enclosures equal the patched checker's.
- [Lean receipt](s27_pass9_lean.receipt): `S27Endpoint.lean` and `S27Owner.lean` check with Lean 4.36.0 and mathlib revision fc4f59e577feb1a4956671bc04ac18aaaf8cd842. No `sorry`. Every printed axiom list is propext, Classical.choice and Quot.sound.
- Two further controls ran in the working directory, and their output is not retained. The six attained classes were never excluded by stock searches up to 256 bins with one node and 128 bins with 41 nodes. The projection replay refused a tree with an open leaf and a correct digest, and refused a wrong digest.

**What the claim relies on.** The producer (`engine.cpp`, `s27_search.py`) and the recipes are not trusted. A class counts only after a checker accepts a regenerated certificate. The conclusion relies on four things:

1. The upstream `e1check.cpp` and the patch `s27_opposite.patch`, which adds the projection and open leaves.
2. The Python census, cover, support-counting and corner code: `s27_feasibility.py`, `s27_cover_check.py`, `s27_shared_exclusions.py` and `s27_opposite.py`.
3. The Lean lemmas, and a correspondence between the code and their hypotheses that was checked by hand. In particular the interval conditions of `check_corner` were compared with the hypotheses of `projected_row_support` and `endpoint_from_offsets`.
4. The compiler, GMP and Python.

**Remaining obligations.** Treat s(27) = H as a candidate proof until the first two are done.

1. An independent review of the argument above and of the trusted code, including the hand correspondence in item 3.
2. A single formal statement that the accepted certificates and the rational inequalities imply the lower bound. Only the row geometry and the symmetry transport are in Lean today.
3. A second implementation of the full checker. The second implementation here is a spot check of sampled cuts.
4. A full replay on a second machine and toolchain.
5. Attainment for the 78 lower-bound-only classes is open. It does not affect the value of s(27), because those classes need only the lower bound.

### 1 December 2026 — Lean statement, second checker and submission draft

This entry adds three things to the ninth pass. None changes the coverage count; they change what the claim rests on.

**Second checker for the exclusion certificates.** `sqcheck` is the executable of the Lean checker `SqCheck.checkCertFast` of packing-26-unit-squares at commit 62c2534d67872d16757482f12a92a4a87c42ed75. Its soundness theorem `Sq26.checkCertFast_sound` is proved there in Lean for any board, marks and tiles. It shares no code with `e1check`. The seven source files are copied unchanged and built offline from [lean_checker](lean_checker/README.md) with a two-line entry point. It accepted all 48 stored archive certificates (1,500 CPU-seconds, 31 s on average, 90 s at most). [s27_lean_replay.py](s27_lean_replay.py) regenerates each of the 7,479 exclusion certificates from its recipe, holds it to the recorded SHA-256, runs `sqcheck` and appends one line per certificate to a progress file. The order is a fixed random order, so any prefix of the run is a random sample. The run can be stopped and resumed, and a lock refuses a second run. At the time of writing 177 of 7,479 were done, all accepted, none rejected; the full run takes about 75 CPU-hours and is planned for a night with 10 workers. The count of accepted certificates belongs with every statement that relies on this checker. The 86 projection trees cannot go through `sqcheck`: it refuses the leaves `G` and `P`.

**Negative control for both checkers.** [s27_negative_control.py](s27_negative_control.py) takes an accepted certificate (16 tiles, 19,063 steps), pushes 12 early cuts deeper than their reasons justify, three for each of the four reasons, and runs `e1check` and `sqcheck`. The original is accepted by both and all 12 mutants are refused by both ([receipt](s27_negative_control.receipt)). A first trial that also took cuts from the end of the proof found one overlap mutant that both checkers accepted. Both agreed. A cut late in a proof can stay justified, so the script mutates only early cuts.

**Lean statement.** [lean27/](lean27/README.md) proves `Sq27.s27_lower_bound`: if each of the 7,479 supports has a certificate accepted by `SqCheck.checkCertFast` (`ExternalRun27`) and each of the 92 classes outside the exclusions has side at least H (`SideGEH`), every packing of 27 unit squares has side at least H = 5 + √2/2. The files prove the mark property of the rack by kernel computation (61 angle bins, [CP.lean](lean27/Sq27/CP.lean)), the three reflections of the rack, the reduction from a packing to the classes with the threshold H (the argument of `Sq26.side_ge_of_sideGE_assigned`), the soundness of a hash-set cover test, and the conversion of an accepted certificate into the exclusion of its support. `#print axioms` reports propext, Classical.choice and Quot.sound for each part and one `native_decide` axiom for `cover27`, the cover of all 201,376 sets of five vacant marks by the supports and the 92 classes ([receipt](s27_pass9_lean.receipt) for the earlier two files; the build output is in [lean27/build_offline.log](lean27/build_offline.log)). The generators in `lean27/gen` reproduce `Marks.lean`, `CP.lean`, `Sym.lean` and `Data.lean` byte for byte.

**The class table.** [s27_class_table.py](s27_class_table.py) writes [s27_classes.csv](s27_classes.csv), one row for each of the 50,449 classes with its status and the first covering recipe: 50,357 excluded, 8 projection trees with only infeasible leaves, 78 projection bounds and 6 attained. These counts agree with the replay.

**Submission.** [SUBMISSION_DRAFT.md](SUBMISSION_DRAFT.md) records how s(26) was registered at jlevy/squares#1114, drafts the registration issue for this result, and lists what is still missing.

**Remaining obligations, updated.**

1. The Lean replay of the exclusion certificates is not finished. Until it is, those cases rest on `e1check`.
2. The 86 projection trees and the six attained cases are checked by the patched `e1check`, the Python corner test and a second implementation of the tree replay (all 92 on 2 December 2026, see the last entry), not by Lean. They are the hypothesis `hproj` of the Lean theorem. Closing it needs a Lean proof that the polygons at a `G` leaf give the hypotheses of `projected_row_support` and `endpoint_from_offsets`, and that the rational corner test implies them.
3. The digests were reproduced on one machine and toolchain. The engine uses floating point. A replay elsewhere may produce other certificates, which the checkers would still accept, but the recorded digests would differ.
4. The repository has no README, review guide, claims file, specification of the leaves `G` and `P`, independence record or premise list, and no public commit.
5. No human or outside review. A replay by someone else, on another machine, has not been done.

### 2 December 2026 — Portable digests

**Finding.** The digests recorded in the first nine passes came from an engine built with `c++ -O2 -std=c++17` by Apple clang 21.0.0 on arm64, which fuses multiplications and additions. Rebuilt with `-ffp-contract=off`, the engine reproduced only 20 of 200 and 10 of 100 sampled certificates. The certificates are equally valid (the stock checker accepted all 100 of the second sample), but a reader on x86-64 would not have reproduced the digests. Tests and results are in [portability/](portability/README.md).

**Re-recording.** [s27_rerecord.py](s27_rerecord.py) regenerates the certificate of every recipe with the portable engine, requires the stock `e1check` (exclusions) or the patched checker with the corner test (projections) to accept it, and writes the same row with the new digest into `recipes_portable/`. All 7,431 exclusion rows (6,705 digests changed, 726 unchanged) and all 86 projection rows (all changed) were written in 3,572 s with 6 workers, and no row failed ([receipt](recipes_portable/rerecord.receipt)). Bins, node budgets, extra splits and supports are unchanged, so the supports and the Lean data are unaffected. `s27_verify_all.py`, `s27_lean_replay.py`, `s27_sample_check.py`, `s27_spot_projections.py` and `s27_class_table.py` now read `recipes_portable/`, and every engine built by `make_engine` in `s27_neighbor_replay.py` uses `-ffp-contract=off`. The `*.recipes` files in the root keep the first digests and are the source of the rows.

**Complete replay on the new digests.** `python3 -B s27_verify_all.py ENGINE_DIR --jobs 4 --receipt s27_portable.receipt --write-excluded EXCLUDED`, with an `engine` built by `c++ -O2 -std=c++17 -ffp-contract=off -o engine engine.cpp`. Result ([receipt](s27_portable.receipt)): the 48 stored and 7,431 regenerated exclusion certificates accepted by the stock `e1check` with matching digests, 86 projection trees regenerated with matching digests and every leaf closed, 6 stored attained certificates replayed, 50,449 of 50,449 classes covered (50,357 excluded, 8 projection trees with only infeasible leaves, 78 lower bounds, 6 attained), and 201,376 of 201,376 labelled sets recounted. The list of excluded classes is identical to that of the first run. 5,493 s wall with 4 workers on a machine that was also running other jobs. [s27_classes.csv](s27_classes.csv) was regenerated: the digests of 20,025 rows changed; classes and statuses did not, and the 92 classes outside the exclusions still equal the list `projA27` of the Lean files.

| File | SHA-256 |
|---|---|
| recipes_portable/s27_pass9_exclusions.recipes | 4a067978bc21fc33d70cc81801ca56688f8166c89a9eb650d4ef6baa9428e660 |
| recipes_portable/s27_pass9_projections.recipes | 5842dbef32e6340d9435827fb2e1e052b00dc85afcbf078fab90eab1adb4e2a4 |
| s27_rerecord.py | 367118d5e3e3562b9e009150d4d9f67a42674619699c40298d28193f05bc3ea6 |

**Second implementation and controls on the new build.** [s27_sample_check.py](s27_sample_check.py) passed on 30 certificates (24 random exclusion certificates and the six attained ones; 4,787,665 cuts replayed, 9,000 justified; [receipt](s27_portable_sample_check.receipt)). [s27_spot_projections.py](s27_spot_projections.py) passed on nine regenerated projection trees (5,754,323 cuts, 2,700 justified, leaf enclosures equal to the patched checker's; [receipt](s27_portable_projection_spot.receipt)). The negative control uses a stored archive certificate (3-4-9-10-12-13-14-15-16-18-19-20-24-26-30-31), so the new digests do not affect it. The positive control uses stored attained certificates, the `check` binary and the list of excluded classes, which is unchanged.

**Portability.** The portable digests agree between arm64 and x86-64 (Rosetta) on macOS for 100 certificates, and on Linux (Ubuntu 24.04, glibc 2.39, g++ 13.3.0; x86-64 under Rosetta and native aarch64) for 300 exclusion certificates and 3 projection trees, with the `e1check` built there accepting all 300. With `hypot` and `atan2` moved by one unit in the last place on half of all calls, 300 of 300 digests were unchanged. Not done: Intel hardware, other glibc versions, a complete run on Linux.

**Lean replay.** The earlier partial run of the Lean checker (445 certificates accepted, none rejected) was on the first digests and is superseded. The replay on the new digests started on 2 December 2026 at 02:43 on 4 workers and moved to 10 workers at about 03:10 ([s27_lean_replay.py](s27_lean_replay.py); about 75 CPU-hours in all).

**Remaining obligations, updated.** Items 1, 2, 4 and 5 of the previous list stand: the Lean replay is not finished, the 86 projection trees and six attained cases are not checked by Lean, the repository has no reader's guide and no public commit, and nobody has reviewed the work. Item 3 is now narrower: the digests reproduce on the platforms listed above, but not on Intel hardware, on other glibc versions or in full on Linux. Fallback if a reader's digests differ: the certificates still verify exactly, and a data release of the certificates would remove the dependence on the build.

### 2 December 2026 — Lean proof that removes the hypothesis `hproj`

**What changed.** `Sq27.s27_lower_bound` no longer takes `hproj : ∀ m ∈ projA27, SideGEH ...`. It takes `ExternalProj27 projA27`: for each of the 92 classes outside the exclusions there are a header and a proof tree that `SqLeaf27.projRun27` accepts ([lean_checker/SqLeaf27Check.lean](lean_checker/SqLeaf27Check.lean)). `projRun27` checks that the header is the rack of 27 squares with every assigned mark in the support (`rackHeaderOk`), then walks the tree with the cached walk of packing-26-unit-squares (`treeRunFastG`, unchanged upstream code) and the leaf test `leafOk27` at every leaf `G`. `Sq27.projRun27_sound` ([lean27/Sq27/Proj.lean](lean27/Sq27/Proj.lean)) proves that an accepted run gives `SideGEH B27 marks27 ρ27 (maskSet m)`; its axioms are propext, Classical.choice and Quot.sound.

**The leaf test.** `leafOk27` ([SqLeaf27State.lean](lean_checker/SqLeaf27State.lean), [SqLeaf27.lean](lean_checker/SqLeaf27.lean)) is the corner test of `s27_opposite.py` rewritten over exact rationals on boxes that it computes from the state of the node (the bounds of the polygon vertices, the range of min(sin, cos) over the cones of the live bins, units of 1/100000, rounded outwards). It picks the squares of a corner by the nearest centre and tries the four corners by reflection; only inequalities are tested. Its soundness, `Sq27.leafOk27_sound`, is proved in [lean27/Sq27/Leaf*.lean](lean27/Sq27) on top of the unchanged `S27Endpoint.lean`: interval calculus for the rows and the tip offsets, the quarter-turn representatives, the closed anchor square against the open middle square, the container enlarged to side at least 5.7, and the reflections of the board. Because it is a re-implementation, the hand link between the Python test and `S27Endpoint.lean` is gone from the chain: the Lean theorem now depends on the Lean test only. The Python test remains as a cross-check (`s27_lean_projections.py --python-check`).

**The checker.** `sqproj SUPPORT FILE` ([lean_checker/SqProj.lean](lean_checker/README.md)) parses a certificate and runs `projRun27`. `s27_lean_projections.py` regenerates each certificate, passes the support mask, and `--summary` compares the accepted supports with `projA27` of `Data.lean` (the 92 masks agree). Header mutations (board side, a mark, an assigned mark outside the support, a wrong support) are rejected before the walk. The stored certificate of the attained class 7,11,13,20,24 (456,602 cuts, two `E` leaves, one `G` leaf) was accepted by `sqproj` in 1,423 s (196 MB), the first run of `leafOk27` on boxes computed from a real tree. The driver on the regenerated tree 5,6,8,19,20 (424,640 cuts, one `G` leaf) was accepted in 1,198 s (192 MB).

**What is not done.** The 92 certificates have not been run through `sqproj` (the overnight job; it waits for the owner's word). Until they have, the statement is conditional on `ExternalProj27` as it is on `ExternalRun27`. Nobody has read the proofs (about 1,800 lines of Lean for the leaf test and the tree). `sqproj` shares the cut rules with `sqcheck`. That the certificate files are the regenerated ones, and the parser of `sqproj`, are not in Lean.

**Remaining obligations, updated.** Item 2 of the 1 December list is replaced by: run `sqproj` on the 92 certificates. The other items stand.

### 2 December 2026 — Lean replay of the exclusion certificates complete

**Result.** The Lean checker `sqcheck` accepted all 7,479 exclusion certificates (the 48 stored ones and 7,431 regenerated from the recipes with the portable digests) and rejected none: 508,033,243 cuts replayed, 115.1 CPU-hours of checker time (the longest certificate took 802 s). The 50,357 classes that the accepted supports cover, after the four symmetries, are exactly the 50,357 classes of the stock replay: no class excluded by only one of them ([s27_lean_replay.receipt](s27_lean_replay.receipt), progress file [s27_lean_replay.jsonl](s27_lean_replay.jsonl)). The run took from 2 December 2026 02:43 to 15:39 on 4 to 10 workers, with stops for restarts, and shared the machine with other jobs.

**Caveats.** One machine and toolchain. Each row of the progress file holds the SHA-256 of the certificate that was checked, so the run can be compared with the recorded digests, but nobody else has repeated it. `sqcheck` and `e1check` read the same generated files and share the generator. In the Lean theorem the exclusions are the premise `ExternalRun27`; that the supports passed to `sqcheck` are those of `supports27` in `Data.lean` rests on the driver (`--summary` compares the covered classes, not the masks).

**Remaining obligations.** Item 1 of the 1 December list (the Lean replay of the exclusions) is closed. What remains is the run of `sqproj` on the 92 projection certificates, the reader's guide and public repository, and review.

### 2 December 2026 — second implementation on all projection trees

**Result.** [s27_spot_projections.py](s27_spot_projections.py) `--all` passed on the 77 projection trees that the nine-tree spot check had not covered: 38,322,552 cuts replayed, 23,100 justified from first principles (300 per tree), 77 of 77 passed, none failed, 3,053 s on 8 workers (about 6.6 CPU-hours of worker time); every pose enclosure at a `G` leaf equals the one printed by the patched checker ([receipt](s27_portable_projection_all.receipt), SHA-256 3b8e770c…1e41). With the nine trees of [s27_portable_projection_spot.receipt](s27_portable_projection_spot.receipt) (5,754,323 cuts, 2,700 justified) and the six attained certificates of [s27_portable_sample_check.receipt](s27_portable_sample_check.receipt), the second implementation has replayed all 92 projection certificates. Together with the 24 random exclusion certificates the second implementation has replayed 48,864,540 cuts and justified 34,800.

**What it is not.** The tree replay is a second implementation; the corner test is still applied once, by the patched checker, to the poses that the second implementation confirms. It regenerates the trees with the same search program, so it checks the checkers, not the search. It was written by the same family of models, and its author had read `e1check.cpp`. The exclusion certificates are covered only by the 24 random ones.

**Remaining obligations.** The run of `sqproj` on the 92 certificates (resumed after this run), the reader's guide and public repository, and review.

### 2 December 2026 — filing documents

**Written.** [README.md](README.md), [REVIEW_GUIDE.md](REVIEW_GUIDE.md), [claims.yaml](claims.yaml), [docs/PROJECTION_SPEC.md](docs/PROJECTION_SPEC.md) (the leaves `G` and `P`, the corner test, what is proved about it), [docs/INDEPENDENCE.md](docs/INDEPENDENCE.md), [docs/PREMISES.md](docs/PREMISES.md), [docs/REPLAY.md](docs/REPLAY.md), [docs/ISSUE_FINAL.md](docs/ISSUE_FINAL.md) (the issue text), [docs/FILING_CHECKLIST.md](docs/FILING_CHECKLIST.md), [docs/AI_ASSISTANCE.md](docs/AI_ASSISTANCE.md) (facts and a place for the owner's words), a draft [LICENSE](LICENSE) (MIT text, holder open), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) (the upstream MIT notice that the derived Lean files require) and `.gitignore`. [data/boards.json](data/boards.json) holds the 32 marks as exact fractions and [data/recount.py](data/recount.py) recounts the 201,376 sets, the 50,449 classes and the cover by the 7,479 supports from the data files alone (standard library, 2 s; a copy with one support removed fails).

**Checked again after the last edit.** `s27_classes.csv` is identical to a fresh run of `s27_class_table.py`; `s27_cover_check.py` prints `COVER VERIFIED`; the SHA-256 of the recipes, `s27_rerecord.py` and `s27_opposite.patch` equal the digests recorded above; `Sq27/Final.lean` (one comment edited) compiles alone with the same axioms; the numbers of the receipts (7,479 supports, 7,007 full and 472 smaller, 508,033,243 cuts, 115.1 CPU-hours) were recomputed; a search for local paths, user names, session paths and addresses in the text files, the six certificate archives and the zip finds nothing after the two paths in the plan files and in `lean27/build_offline.log` were removed. A dry run of `git add -A` in a copy stages 165 files and 95 MB.

**Found while writing.** For the exclusion certificates the statement `ExternalRun27` contains `HeaderOK27` (the header is the rack's, the assigned marks lie in the support), and no Lean program checks it: `sqcheck` parses whatever header the file has. It holds by construction of the generator (`sqlib.header_text` writes `L`, `RHO` and the marks from constants that do not depend on the class), was checked on the 48 stored certificates and on the generator's header text for 256 and 384 bins, and each regenerated file is held to its SHA-256; it was not checked file by file for the 7,431 regenerated ones. This is stated in `docs/PREMISES.md`, `REVIEW_GUIDE.md`, `claims.yaml` and the issue text. The projection checker `sqproj` does check its header (`rackHeaderOk`).

**Remaining obligations.** The `sqproj` run (started 15:52 on 2 December 2026, paused 15:56 to 16:31, 10 of 92 accepted at 17:22, none rejected); the counts then go into every sqproj update marker (list in `docs/FILING_CHECKLIST.md`). The owner's decisions (credit name, licence holder, AI-assistance wording, repository, commit, tag, the data release of the stored certificates, whether to commission an outside review). The mutation controls of `sqproj` (`s27_lean_projections.py --control 5,6,8,19,20`, run at 17:30 to 17:48) refused all 12 mutants, each for the expected reason ([receipt](s27_lean_projection_controls.receipt)); the cut mutants cover reasons 0, 1 and 2 only, because the tree has no cut of reason 4 in its first 3,000 steps. No human review, no clean-room second implementation of the corner test, no full replay on another machine.

### 2 December 2026 — the header of the exclusion certificates is checked by a Lean program

**Gap closed.** The previous entry found that `HeaderOK27`, a conjunct of `ExternalRun27`, was checked by no Lean program for the exclusion certificates. [lean_checker/SqHead.lean](lean_checker/SqHead.lean) (`sqhead SUPPORT FILE`) parses a certificate with the parser of `sqcheck` (`Parse.parseCert` of `SqCli.lean`, unchanged) and checks `SqLeaf27.rackHeaderOk`, the function that `sqproj` uses. It prints the counts that `sqcheck` prints for the same file. `Sq27.externalRun27_of_checks` ([lean27/Sq27/Proj.lean](lean27/Sq27/Proj.lean), on the standard axioms) turns an acceptance by `sqhead` and an acceptance of `checkCertFast` of one certificate into `ExternalRun27`, using `rackHeaderOk_sound`. `Final.lean` and the statement of `s27_lower_bound` are unchanged. The from-scratch build of the 56 modules was repeated after the edit ([lean27/build_offline.log](lean27/build_offline.log): no error, no `sorry`, 488 s of module time).

**Run.** [s27_lean_headers.py](s27_lean_headers.py) regenerated each of the 7,479 certificates (the 48 stored ones are read) exactly as `s27_lean_replay.py` does, and for each required: the SHA-256 equal to the recipe's, the SHA-256 equal to the one recorded when `sqcheck` accepted it, `sqhead` accepting the header for the support of the recipe, and the parsed counts (steps, cuts, pair, leaves, splits, tiles) equal to those of `sqcheck`. Result: 7,479 of 7,479 accepted, none rejected, in 59 minutes on 2 workers (1.96 worker-hours, mostly the regeneration; `sqhead` itself takes under a second per certificate); the 7,479 masks are exactly the list `supports27` of `Data.lean` as a multiset ([receipt](s27_lean_headers.receipt), [progress file](s27_lean_headers.jsonl)). The controls ([receipt](s27_lean_header_controls.receipt)): the original header is accepted; a changed board side, a changed rho, a changed mark, two exchanged marks, a missing mark, a support lacking an assigned mark and a different support of the same size are each rejected.

**What is still outside Lean.** That `sqhead` and `sqcheck` saw the same file for each certificate (the driver compares the SHA-256 and the parsed counts; both run the same parser on the same bytes), and the command-line parsers of the executables. The mask list of the exclusions is now also compared with `supports27`, which the replay's `--summary` did not do (it compares the covered classes). Documents updated: `README.md`, `REVIEW_GUIDE.md`, `claims.yaml`, `docs/PREMISES.md`, `docs/INDEPENDENCE.md`, `docs/REPLAY.md`, `docs/ISSUE_FINAL.md`, `lean_checker/README.md`, `lean27/README.md`.

### 2 December 2026 — Lean replay of the projection certificates complete

**Result.** The Lean checker `sqproj` (version 2, `projRun27`, SHA-256 a9e75ff38c17985b493b50f5f4277c5bb6eb9cfdde67e54b1e666c1993e7b662) accepted all 92 projection certificates and rejected none: the 86 trees regenerated from their recipes (SHA-256 compared with the recipe) and the six stored attained certificates. 47,249,592 cuts, 233 `E` leaves, 197 `G` leaves. Eight supports (the projection-infeasible classes) have only `E` leaves; the other 84 have 1 to 34 `G` leaves each; no certificate has a `P` leaf (`sqproj` refuses it, and the control that replaces a `G` leaf by `P` is refused). For every certificate the driver compared the number of `G` leaves printed by `sqproj` with the number of `G` lines of the tree. `--summary` printed `ALL PROJECTION CASES REPLAYED` with the 92 accepted supports equal to `projA27` of `Data.lean` ([receipt](s27_lean_projections.receipt), [progress file](s27_lean_projections.jsonl), SHA-256 172c3d9a5a2624905792c27d1fd535e457c7e4934049ea35075920b5d849b045).

**Cost.** Started 15:52 on 8 workers at `nice 15`, paused 15:56 to 16:31 for the second implementation, ended 22:20: 5 h 53 min of running time. 44.1 hours of checker time (158,852 s, the wall clock of the checker processes, 8 at a time), 47.1 worker-hours with the regeneration of each certificate. One certificate: 0.38 to 1.03 million cuts, 11.5 to 81 minutes of checker time, at most 409 MB. The earlier estimate (30 to 40 CPU-hours, about 5 hours on 8 workers) was low.

**What it shows.** By `Sq27.projRun27_sound` each acceptance gives `SideGEH` for the class of its support, with the header checked as the rack and the leaf test `leafOk27` proved sound at every `G` leaf. The premise `ExternalProj27 projA27` of `Sq27.s27_lower_bound` is the statement that these 92 acceptances happened, and the run is its evidence. Both premises (`ExternalRun27 supports27` and `ExternalProj27 projA27`) now have a complete run behind them.

**What is still outside Lean.** That each certificate file is the regenerated one (held to its SHA-256 by the drivers, not in Lean); that the masks passed to `sqproj` are `projA27` (`--summary` compares them); the command-line parsers of `sqcheck`, `sqhead` and `sqproj`; the `native_decide` axiom of `cover27`. The theorem still has the two acceptances as hypotheses. No human has read any program, proof or document; the corner test has a Python and a Lean implementation by one author; the cut rules of `sqcheck` and `sqproj` are the same upstream code; no full replay on another machine.

**Documents updated.** Every sqproj update marker is replaced: `README.md`, `REVIEW_GUIDE.md`, `claims.yaml`, `SUBMISSION_DRAFT.md`, `S27_LEAN_PROJECTION_PLAN.md`, `lean_checker/README.md`, `lean27/README.md`, `lean27/PROJ_PLAN.md`, `docs/ISSUE_FINAL.md`, `docs/PREMISES.md`, `docs/PROJECTION_SPEC.md` (section 6: no certificate contains `P`), `docs/REPLAY.md`, `docs/AI_ASSISTANCE.md`, `docs/FILING_CHECKLIST.md`.

**Remaining.** The owner's decisions (credit name, licence holder, AI-assistance wording, whether to move the stored certificates to a data release, whether to commission an outside review) and the repository, commit, tag and issue (`docs/FILING_CHECKLIST.md`). Nothing has been committed, pushed or published.

### 3 December 2026 — the cover is checked by the Lean kernel; what the premises need

**Change.** `Sq27.cover27`, the cover of the 201,376 sets of five vacant marks, was a `native_decide` fact and is now checked by the Lean kernel. [lean27/Sq27/Cover.lean](lean27/Sq27/Cover.lean) numbers the pairs (symmetry, support), with the four symmetries as lists of mark indices (`symL`; `symL_spec` ties them to `symPerms` by a kernel check of 128 values). It gives each mark a row `coverRow sup v`, a number whose bit `j` is set when the `j`-th pair maps mark `v` outside its support. `coverTop` checks that every five rows, taken in order, have a bit in common, sharing the partial ands. `cover_sound` proves that a passing test gives the statement that `Final.lean` uses. [lean27/Sq27/Data.lean](lean27/Sq27/Data.lean) holds the 32 rows as numbers (`coverRowsLit`, 30,284 bits each, written by `gen/gen_data_lean.py`). `coverRow27_0` to `coverRow27_31` compare each with its definition, and `coverTop27` runs the test, all by `decide +kernel`. `supports27_length` and `projA27_length` are kernel checks too.

**Build.** A from-scratch build on 3 December 2026 compiled 56 modules with no error and no `sorry`, 417 s in per-module times (422 s wall); [log](lean27/build_offline.log). `Data.lean` took 162 s with a peak resident size of 9.3 GB, of which about 5.8 GB is the mapped Mathlib files that every module loads. `Sq27.s27_lower_bound`, `Sq27.cover27` and `Sq27.cover_sound` depend on `propext`, `Classical.choice` and `Quot.sound` only. Nothing in `lean27/` uses `native_decide`.

**A first attempt** had a different shape: a check over the list of all quintuples with row lookups, and rows computed through `Equiv.Perm`. It reached 23 GB and 13 GB in the kernel and was stopped. The shape that went in had been measured in parts first (the test 13 s, two rows 13 s).

**What the premises need (wording corrected).** `ExternalRun27` and `ExternalProj27` ask only that, for each support, some certificate exist that the Lean checker accepts. The value that an executable parsed from a file is such a certificate whatever the parser did. So neither the parsers nor the origin of the files are premises: a parser fault can only make a check fail. The runs rest on three things:
- the Lean compiler, which turned `checkCertFast`, `rackHeaderOk` and `projRun27` into the executables, and the few lines around them that print `ACCEPT`;
- the supports passed to `sqhead` and `sqproj`, which they print back and the drivers compare, being `supports27` and `projA27` (`--summary`);
- for the exclusions, `sqhead` and `sqcheck` having parsed the same bytes (SHA-256 and the parsed counts, compared by the driver).

The SHA-256 against the recipes otherwise serves reproducibility. Documents updated: `README.md`, `REVIEW_GUIDE.md`, `claims.yaml`, `docs/PREMISES.md`, `docs/ISSUE_FINAL.md`, `docs/REPLAY.md`, `docs/INDEPENDENCE.md`, `lean_checker/README.md`, `lean27/README.md`, `S27_LEAN_PROJECTION_PLAN.md`, `SUBMISSION_DRAFT.md`.

**Unchanged.** The theorem is still conditional on the two families of acceptances, which were established by compiled code. That is the trust that `native_decide` would carry, and it is no longer spent on the cover. Nothing has been committed, pushed or published.

### 3 December 2026 — publication

**Decisions of the owner.** Credit: wlo2, suggested as "wlo2 after Li". Licences: MIT for code, Lean sources,
certificates and data, CC BY 4.0 for documents, receipts and records, both held by wlo2, as in the owner's earlier
repository; the upstream notice stays in `THIRD_PARTY_NOTICES.md`. The AI-assistance statement follows the owner's earlier
filing (`docs/AI_ASSISTANCE.md`). The stored certificates (the 48 archived exclusion certificates and the six attained
certificates, about 74 MB) are published in the repository.

**Published.** The folder was committed as it stands and pushed to `wlo2/s27-exact-proof` with the tag `claim-2026-12-03`; the
registration issue at jlevy/squares gives the full commit id. Nothing was recomputed for the publication: the
pre-flight greps, `data/recount.py` and `s27_cover_check.py` were rerun on the committed tree.

