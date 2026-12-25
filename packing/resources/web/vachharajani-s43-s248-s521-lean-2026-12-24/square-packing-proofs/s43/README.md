# s(43) = 7: a proof in Lean 4 with 269 compiled evaluations

By **Poojan Vachharajani**, with AI assistance from Anthropic **Claude Opus 5.6** (the calculus, the program and its proof of
soundness, the runs), Anthropic **Claude Fable 5.2** (the module that puts the 269 answers together, and its audit) and OpenAI **GPT-6.2 Astra** (reviewer;
the reduction to two free marks).

**Theorem.** Let s(n) be the least side of a square that contains n unit squares with pairwise disjoint interiors,
rotations allowed. Then s(43) = 7.

```lean
theorem SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7
```

43 unit squares fit into the square of side 7: take the 7 × 7 grid and leave out six squares. The theorem says that they
fit into no smaller square.

`IsOptimal n L` says that n unit squares can be packed in the square [0, L]², and in no smaller one. The definitions are in
`lean/SqPack/SqPack/Basic.lean`; `PROOF.md`, Section 1, repeats them.

## What this proof rests on

The proof has two parts.

- **The mathematics.** Lean's kernel checks the geometry, the reduction to 269 cases, and a theorem about a search program:
  if the program answers `true` for a case, the case is impossible. All of it together is the theorem `isOptimal_43_of_evaluations`
  (`lean/SqPack/SqPack/T2/Opus/N43/Conditional43.lean`): if the program answers `true` in the 269 cases, then s(43) = 7. It uses the axioms
  `propext`, `Classical.choice` and `Quot.sound` and nothing else. (The final theorem is put together in `N43Join/Final.lean` from the same parts; it does not go through this one.)
- **The 269 evaluations.** The program is written in Lean, compiled to machine code, and run once for each case. In 268 cases the plain search (`runWide`) answers
  `true`. In one case, (6, 25), it gave up, and a variant that cuts finer and goes deeper (`runDeep`) answers `true`. Lean records each of these 269 answers as one named axiom (`native_decide`). The kernel
  does not repeat the runs.

So `#print axioms` shows 272 axioms: the three standard ones, and one for each evaluation, of the form
`decide (runWide a b 2 [..] = true) = true`, or `decide (Deep.runDeep 6 25 40 2 [..] = true) = true` for the case (6, 25). To accept the theorem one has to trust Lean's kernel and, for the 269 answers,
Lean's compiler, interpreter and runtime, the C compiler that comes with Lean, and the machine. A proof in which the kernel does every
step would be stronger. `PROOF.md`, Section 8, has the full list.

## What was known

- s(n) ≤ 7 for every n ≤ 49 is the grid.
- s(46) = 7: W. Bentz, *Optimal packings of 13 and 46 unit squares in a square*, Electronic Journal of Combinatorics 17
  (2010), #R126. **The marks of our proof are Bentz's**, with other heights of the rows.
  In Lean, on the three standard axioms: chelokot, September 2026, with 45 marks of the same kind at other heights (github.com/chelokot/square-packing-archive, `formal/SquarePackingArchive/Records/Square46.lean`).
  Evan Daniel proved s(k² − 3) = k for every k ≥ 6 in another way (registry entry T-064); Hosono has reported a proof of that theorem in Lean (T-250).
- s(45) = 7: Evan Daniel, 27 September 2026 by the log of the project (github.com/evand/square-packing; the registry has it under the 28th), and a second proof by Hosono (github.com/wand125/square-packing-bounds). s(44) = 7: Mohsen Khalili and
  Sara Gharabaghi, 26 October 2026. These are weighted covers checked by programs. They are the entries T-053, T-054 and T-252 of the registry github.com/jlevy/squares.
- s(43) was open in the registry (read on 24 December 2026). The best packing was the grid. The best lower bound was s(43) > 6.94363044577, by J. de Winter, 19 December 2026 (issue 1330, entry T-441).
- The method, marks of Bentz with some of them free, was used before us, there with the marks of a later paper, W. Bentz, *Optimal packings of 22 and 33 unit squares in a square* (arXiv:1606.03746, 2016): for s(20) > 4.95 by J. de Winter, with two free marks (run of 20 November 2026; github.com/JoostdeWinter/square-packing, folder `lower_n20`); for s(31) = 6 by wlo2, December 2026, with two (issue 1132, entry T-382; a second computation by J. de Winter, issue 1355);
  and for s(30) = 6 by J. de Winter, 22 December 2026, with three (issue 1368, entry T-464; the registry has repeated the computation, and still lists n = 30 as open).

## Contents

| path | content |
|---|---|
| `PROOF.md` | how the proof goes, with the Lean statement of every main step |
| `BUILD.md` | how to check it yourself: requirements, commands, cost |
| `AUDIT.md` | what was run, on which machine, with which result |
| `REVIEW.md` | the report of the reviewer, OpenAI GPT-6.2 Astra, on the result; unchanged. It calls itself independent, but it comes from inside this project, and the reduction to two free marks is the reviewer's own work (`AUDIT.md`, Section 6, which also explains its words) |
| `lean/SqPack/` | the Lean project, 294 modules; the theorem is in `N43Join/Final.lean`, the part of the proof without evaluations in `SqPack/T2/Opus/N43/Conditional43.lean`. The names of folders and namespaces (`T2`, `Opus`, `Review43Marks`) are those of our working project, and comments in the Lean files and in `outside/` mention files of it that are not here (`PROOF43.md`, `m43/…`, `gen_join.py`, `ref/metric.py`, `T2/Cert43.lean`, `runs/S700.led`, `STATEMENTS.tsv`) and its internal reviews (`R90`, `R144`). `Basic.lean` was first written for a competition, and its first lines speak of that |
| `tools/` | `run_all.sh` does the whole check; `one_class.sh` runs one of the 269 evaluations; `check.py` is the closing check alone |
| `receipts/` | the records of the runs that `AUDIT.md` describes |
| `outside/` | two programs in C++ that decide the same 269 cases without Lean, with their results. The second one writes a log for each case, and a separate small program checks the log. The Lean proof does not use them |
| `third_party/`, `THIRD_PARTY.md` | licences and credits of what is not ours, and the packages that the build fetches |
| `SOURCES.sha256` | SHA-256 of every file under `lean/` |
| `MANIFEST.sha256` | SHA-256 of every file of this folder but itself |
| `LICENSE` | Apache-2.0 |

## How to check

1. Read the statement: `lean/SqPack/N43Join/Final.lean`, last lines, and the definitions in `lean/SqPack/SqPack/Basic.lean`.
2. Read `PROOF.md` for the argument, `AUDIT.md` for the record of the runs, and `REVIEW.md` for the reviewer's report.
3. Run it: `bash tools/run_all.sh`. If all is right, its last line ends with `done: CHECK PASS`. The evaluations took 362 hours of processor time, so
   the whole run is a job for a big machine. We have not run this script as a whole: we tested it on a changed copy with two of the 269 cases (`AUDIT.md`, Section 3).

These parts can be checked one by one (the commands are in `BUILD.md` and `outside/README.md`):

| part | what it shows | processor time |
|---|---|---|
| `isOptimal_43_of_evaluations`, in Lean: `bash tools/setup.sh`, then `lake build` in `lean/SqPack` | everything but the 269 answers; the kernel and the three standard axioms | not measured; less than six minutes on the clock in our run |
| one evaluation, in Lean | one of the 269 answers | 12 minutes for the cheapest, (0, 1); less than 50 minutes for half of them; 17 hours for the dearest, (6, 25) |
| the first program outside Lean | the 269 cases, by the C++ search that the Lean search follows | 13 hours |
| the second program outside Lean | the 269 cases again: a search writes down its steps, and a separate program checks them | 25 hours, 13 of them for the checks; about one minute for the cheapest case |

## Credits

- W. Bentz: the 45 marks (see above). E. Friedman: the rule for a triangle of marks, Lemma 3 of *Packing unit squares in squares* (Electronic Journal of Combinatorics, Dynamic Survey DS7); Bentz's paper names W. Stromquist for it, too. H. Nagamochi: the observation behind the rule of chords, that a line near the centre of a unit square meets it in a length of at least 1 (named so in Lemma 4 of Bentz's later paper, see above). That paper has the rule itself, too, by hand: six squares on one line at side 6 (proof of Theorem 9) and five at side 5 (proof of Theorem 11, where the chords of four squares restrict the fifth); chelokot has both proofs in Lean (September 2026).
- The set-up of the proof (a fixed set of marks, one for each square of a packing; the marks that are left over give the cases) is not ours. By the sources that we have read it is Mira Cult's, and it came to us through the proofs of J. de Winter and wlo2. (Sets with more marks than squares, and cases by hand, are older: Bentz's proof for 13 squares starts with 16 marks.)
- Mira Cult, *The smallest square that holds 18 unit squares*, 20 November 2026 (github.com/Mira-Cult/math): 21 marks for 18 squares; every square takes a mark that is nearest to its centre, measured in the frame of the square; three marks are left over, which gives 187 cases up to symmetry. The program of that proof also has the polygons of possible centres for ranges of turns, the cut of such a polygon by a forbidden region, and the rule for two squares by arcs of directions.
- J. de Winter, for 20 squares (run of 20 November 2026; `lower_n20`, see above): the same with 22 marks of Bentz, two of them left over; every case is excluded with the program of Mira Cult's proof. The text there also has the rule of chords, for five squares on one line at side 5.
- wlo2, for s(31) = 6, December 2026 (github.com/wlo2/s31-exact-proof, registry issue #1132), with a program adapted from J. de Winter's, which runs the geometry kernel of Mira Cult's proof: the same at side 6; a table of starting polygons for 64 ranges of turns, made with Mira Cult's program for such tables; and the rule of chords for six squares on one line, with a depth of its own for each range of turns. Much of that proof is in Lean: the enlargement of the packing, the cover by the 33 marks, the division into cases, the rule of chords, and the trees of cuts down to their leaves. Its hypotheses are the verdicts of a program outside Lean at the leaves, and one whole case. Another case is proved there without any such hypothesis, by a checker of leaves that is itself proved sound in Lean and is run by `native_decide`; that checker was also run on a sample of the other leaves.
- M. L. Li, *The smallest square containing 26 unit squares*, November 2026 (github.com/MichaelLLi/packing-26-unit-squares), has this set-up with 30 marks, four of them left over. That proof is complete in Lean: its checkers of certificates are proved right there, and each of the 13,755 cases rests on `native_decide`. (wlo2 used it for 27 squares, with 32 marks and five left over: github.com/wlo2/s27-exact-proof, issue #1130.)
- FFMeat, for 28 squares, 21 December 2026 (github.com/FFMeat/packing-28-unit-squares, registry issue #1357), has this set-up with 32 marks, four of them left over, and 9,094 cases. That proof is complete in Lean as well, and ours has the same form: a search program is proved right there (`search_sound`), and 26 compiled evaluations run it on all cases; one more evaluation makes the test for a last refinement. The registry has repeated all 27 (#1409).
- J. de Winter, for s(31) = 6: our search is derived from the program `check.cc` (github.com/JoostdeWinter/square-packing, folder
  `s31_chords_dec20`, MIT licence; registry issue #1355). Two of its ideas come from there: to branch, on one line, on the first square that can leave the condition on chords; and to restrict one more square by the chords of the others, which Bentz's proof for 22 squares does by hand. Much of the geometry of one case follows the text of that folder.
- chelokot: an earlier proof in Lean that 45 marks of this kind meet every unit square that lies strictly inside the square of side 7 (see above). Our marks have other heights, and our statement also covers squares that touch
  the walls. We prove it in `Cover43.lean` and use no file of that project.
- What this folder adds is the case of 43 squares: Bentz's 45 marks at other heights, with two of them free; a search program for side 7, written in Lean and proved right there; and its run on the 269 cases. Its rules follow those of the work above. The form of the proof is not new either: compiled evaluations of programs that are proved right in Lean closed cases before, in wlo2's proof (one case), in M. L. Li's (checkers of certificates) and in FFMeat's (a search).

`THIRD_PARTY.md` has the details. Poojan Vachharajani directed the work.

## Licence

Apache-2.0 (`LICENSE`), except for what `THIRD_PARTY.md` names.
