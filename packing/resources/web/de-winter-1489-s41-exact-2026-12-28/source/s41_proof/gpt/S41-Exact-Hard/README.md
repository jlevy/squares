# The exact candidate for s(41)

**Result as of 27 December 2026.** The algebraic packing is valid. The exceptional part of the proof now covers all eight groups left open by the handoff. The previous ordinary-case checker can discard valid local configurations. Global equality remains conditional on replacing or confirming the ordinary exclusions. This archive includes the replacement code. It does not claim that a complete ordinary replay has succeeded.

The side of the constructed packing is

\[
 L_* = 6.9266930944688022315810789135602089486814578984065\ldots.
\]

For a one-variable definition use the unique root z in (0.073306, 0.073307) of the primitive integer polynomial listed in coefficients.txt, in descending powers. Then \(L_*=7-z\). The exact construction side has degree 42. The resultant, isolation and irreducibility checks are in PROOF.md and polynomial.py. The independent validity check uses 164 wall inequalities and 820 pairwise separation witnesses. Seven previously rounded coordinates are defined algebraically, removing an overlap of about \(1.51\cdot10^{-15}\) between labels 2 and 35. See UPPER.md, reference.py and gaps.csv.

## Statement proved by the exceptional calculation

Centre a board of side less than \(L_*\) at the origin. On each of the two perpendicular grids assign each unit square a nearest mark, in the infinity norm in its own frame. **There is no such packing for which the sets of four unused marks on both grids lie in the 37 exceptional reflection classes.** Equivalently, any packing improving on the candidate would have to yield an ordinary class on at least one of the two grids. This is the precise implication needed for the proof. A pair of exceptional sets refers to the same physical packing. We do not exclude an exceptional mask in isolation just by failing to pair it with the other exceptional masks.

If the 37,489 ordinary exclusions hold, rotational symmetry makes them applicable to both assignments. The exceptional theorem then forbids any improvement. The checked construction gives the reverse inequality. The ordinary stage remains the gap in coverage. All statements about the computations are subject to the arithmetic assumptions of the checkers.

## Replay

Run these commands from the archive root on little-endian x86-64 Linux. Use Python 3.10 or later, SymPy, Bash, GNU core utilities and g++ with AVX2 and FMA. Use normal IEEE arithmetic, gradual underflow, the supplied compiler flags and Python assertions. No network or optimizer is required to verify the stored multipliers.

| Command | What it checks |
| --- | --- |
| `bash exact.sh` | Construction and degree, then the four angular branches from the stored unified enclosure. |
| `bash short.sh` | Also checks the 45-mark cover, ordinary inventory, paired ledgers, stored regions and rational exclusions. Assumes the recorded polygon computations and the nine complementary exclusions. |
| `bash hard.sh` | Full exceptional replay, including the geometry, ten paired trees and nine separate exclusions. Checks the ordinary inventory only. |
| `bash screening/run.sh` | Reproduce the failure of the old edge screen and verify the separating gap and nearest marks exactly. |
| `bash ordinary/sample.sh` | Two ordinary proof trees. A CPU limit can stop this sample during compilation on a slow system. |
| `python3 -B ordinary/replay.py --state my-check --fresh` | Start a separate ordinary replay. The default budget is 25 CPU seconds. Repeat without --fresh to resume a trusted local run. A budget stop never counts as success. |

The full exceptional command does not start the ordinary geometry replay. No job is scheduled. The source scripts that propose new weights use SciPy and NumPy, including the SciPy 1.17 HiGHS interface. They are optional. The ordinary stage uses the original k41.txt and a corrected kernel. It remains expensive. Do not treat either the static count or a past log as a geometric certificate.

## Proof map

1. **Cover and classification.** See cover/, ordinary/audit.py and groups.csv. The original 39 hard labels include ordinary row 216 and a reflection duplicate. The status column in groups.csv records the old classification.
2. **Nine exclusions.** See nine/README.md. The seven text trees and two binary trees close at a side strictly above the algebraic candidate. The original binary tree for 40010440 required an extra deduction at node 187.
3. **Two grids.** The 28 remaining masks have 99 orientations. The 9,801 ordered pairs reduce to 1,268 symmetry classes. The paired computation regenerates 335 polygon files and 335 tables, checks the trace and replays ten binary trees. See PAIRED.md, AUDIT.md and replay/INTERVAL.md.
4. **Common domain.** The reductions in uuu/, diamond/ and added/ leave 206 regions. The labelling in united/mainmap.csv and one conditional sweep at side 6.9266935 produce united/E.remain.
5. **Last four branches.** See coregrid/PROOF.md, ANGLES.md and PROOF.md. The final four branches use rational or integer arithmetic to check the multipliers. The argument allows the non-rigid squares to move.
6. **Outstanding check.** PROOF.md gives a legal two-square placement discarded by the handoff's edge screen. It does not show that an actual ordinary tree fails. The audit drops 798 redundant rows and checks coverage of the remaining 14,177 trees with 557,997 terminal dots. The geometric verification of all those rows remains open. See ordinary/README.md.

## What has been run

The stored-enclosure check in runlogs/short.log took 62.21 CPU seconds in this environment. It checked the 180 angular bounds and the 3,037 final integer combinations without an optimizer. A complete exceptional replay also needs the geometry and all nine separate exclusions. The two binary trees are recorded in nine/two.log and the seven text trees in nine/seven.log.

The sample run in runlogs/sample.log used 24.07 CPU seconds including recompilation and the static census. It checked row 216 and row 2373. Their five ordinary classes leave **37,484 ordinary classes** awaiting corrected geometric verification here. Of the chosen 14,177 trees, 14,175 are outstanding. Those trees can overlap in the classes they cover. The list records obligations in this proof, with no inference about the existence of better packings in those classes.

The separate regression in screening/log shows that the original cut gives a minimum y of −775268 in integer units. The valid centre has y equal to −915254. The new cut gives a minimum y of −959648 and keeps that centre. Only the diagnostic builds the original filtering loop.

The paired geometry replay in runlogs/paired.log regenerated all 1,268 comparisons, including both comparison modes. Its trace, the ten binary verdicts, the 335 polygon files and the 335 summaries matched the stored files. The comparison loop alone took 255.9 CPU seconds on the recovery machine. The 62.21-second stored check does not include that work, compilation, the separate nine exclusions, or the ordinary geometry.
