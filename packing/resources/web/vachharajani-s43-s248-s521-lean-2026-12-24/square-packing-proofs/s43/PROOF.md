# How the proof goes

File names refer to `lean/SqPack/`. The displayed definitions and theorems are copied from the sources. Long proofs, long lists and the arguments of constructors are left out (…), and a name may stand with or without its namespace.

## 1. The statement

```lean
theorem SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7
```

A unit square is given by three real numbers, the centre `x, y` and the rotation `angle` in radians. `closedSet` is the
closed square, `openSet` its interior, `box L` the container [0, L]² (`SqPack/Basic.lean`):

```lean
def IsPacking {n : ℕ} (L : ℝ) (s : Fin n → USq) : Prop :=
  (∀ i, (s i).closedSet ⊆ box L) ∧ ∀ i j, i ≠ j → Disjoint (s i).openSet (s j).openSet

def Packable (n : ℕ) (L : ℝ) : Prop := ∃ s : Fin n → USq, IsPacking L s

def IsOptimal (n : ℕ) (L : ℝ) : Prop := Packable n L ∧ ∀ L' : ℝ, Packable n L' → L ≤ L'
```

The side 7 is attained by the 7 × 7 grid without six of its squares (`packable_grid` in `SqPack/Squares.lean`). The work is the lower bound. Suppose that
43 unit squares fit into a square of side L < 7.

## 2. 45 marks, two of them free

In the square of side 7 stand 45 fixed points, the marks: seven rows of 6, 7, 6, 7, 6, 7, 6 points at the heights
0.908 + 0.864 r, r = 0, …, 6. The rows of six stand at x = 1, …, 6, the rows of seven at x = 0.5, …, 6.5. They are the
marks with which W. Bentz proved s(46) = 7; only the heights are ours, chosen so that the set is its own mirror image also
upside down. For 45 marks of this kind, with the rows at the heights 0.902 + 0.866 r, which have the same symmetry, chelokot proved in Lean before us that every unit square strictly inside the square of side 7 contains one of them (`THIRD_PARTY.md`). The next statement is about our
heights, and about every unit square in the closed square of side 7, also one that touches the walls.
The marks are numbered 0 to 44, row by row from below and from left to right. A case is named by its two free marks: (6, 25) leaves the marks (0.5, 1.772) and (6.5, 3.5) free. In the records of the runs a case is called a class.

**The marks meet every unit square.** Every closed unit square inside [0, 7]², at any angle, contains a mark
(`SqPack/T2/Opus/Cover43.lean`, proved by hand: triangles of neighbouring marks, a chord of length one at the lowest and the highest
row, one inequality at the side walls). The rule for triangles is Lemma 3 of E. Friedman's survey *Packing unit squares in squares*; chelokot proved it, and a rule for the outer rows, in Lean before us.

```lean
theorem hits : Hits 7 rack
```

**Every square takes a mark.** Enlarge the packing by the factor 7/L > 1 and keep the unit squares at their enlarged centres. Now they are closed
unit squares in the side 7 that do not even touch. Give each one a nearest mark. The distance is measured
along the sides of the square: the larger of the absolute values of the two coordinates in the frame of the square, so the square is the set of points at distance at most 1/2 from its centre. It lies in the square,
because some mark does. Two squares never take the same mark. So 43 marks are taken and two are free
(`SqPack/T2/Review43Marks.lean`, `two_vacancies`). `Realizes 7 rack V` says exactly this: there are 43 closed unit squares in the square of side 7, no two of them touch, each has a mark of its own that lies in it and is a nearest mark for it, and `V` is the set of the marks that are left.

```lean
theorem two_vacancies {side target : ℝ} {marks : Fin 45 → Plane} (below : side < target)
    (cover : Hits target marks) (packing : Packable 43 side) :
    ∃ vacant : Finset (Fin 45), vacant.card = 2 ∧ Realizes target marks vacant
```

**269 cases.** There are 990 pairs of marks. The set of marks has the symmetries of a rectangle, and these carry every pair to one of 269
(the list `reps`, checked by the kernel; `SqPack/T2/Opus/Cover43.lean`):

```lean
theorem isOptimal_43_of_classes (h : ∀ p ∈ reps, ¬Realizes 7 rack {p.1, p.2}) : IsOptimal 43 7
```

What remains is to exclude each of these 269 cases.

## 3. One case: places, and steps that remove places

Fix the two free marks. Every other mark i now has its own square, the tile of i. A place is a centre together with a turn. For each tile we
keep a set K i of places that are still possible. Eight kinds of steps make these sets smaller or end the case
(`SqPack/T2/Opus/Calculus43.lean`, `inductive Refuted`):

| step | why it is right |
|---|---|
| `marks` | drop places where the tile leaves the container, misses its own mark, contains the mark of another tile, or is nearer to another mark than to its own |
| `pair` | drop the places of tile i that meet every possible place of tile j |
| `stripRows`, `stripColumns` | if six tiles, at every place that is still possible for them, have a chord of length at least 1 on the same line, then a seventh tile cannot have one there: the line is only 7 long, and the closed chords do not touch |
| `rows`, `columns` | seven tiles that have such chords on one line at every place still possible: the case is impossible |
| `empty` | a tile without a place: the case is impossible |
| `split` | cut the places of one tile into two parts and treat both |

A finite derivation by such steps that comes to an end in every branch shows: no packing has all its tiles in the sets K i with which the derivation starts. (`Family V T` says that T gives every mark outside V its tile, with the properties of Section 2.)

```lean
theorem Refuted.sound {V : Finset (Fin 45)} {K : Fin 45 → Set USq} (h : Refuted V K) :
    ∀ T : Fin 45 → USq, Family V T → (∀ i, i ∉ V → T i ∈ K i) → False
```

The geometric side conditions of the steps are theorems about real squares and real angles in `Rules43.lean` and `Rules43Marks.lean`.

## 4. The same in whole numbers

The program works with whole numbers only (`SqPack/T2/Opus/N43/Prog43.lean`). The unit of length is 1/1,000,000. The turns between 0 and a
quarter turn are cut into 64 ranges, at tan(θ/2) = k/64 (`Root43.lean`). A state is one convex polygon of centres for each of the 45 marks and each of the 64 ranges.
The program changes a state only by five step functions (`marksT`, `pairT`, `stripT`, `splitLow`, `splitHigh`), and `Ref` lists the derivations made of them:

```lean
inductive Ref (a b : Nat) : State → Prop
  | empty …  | lines …  | marks …  | pair …  | strip …  | split …
```

Here a and b are the free marks (in the code `free a b i` is true for the others, the marks that have a tile); `empty` and `lines` are the two ends (a tile without a place; seven chords on one line). A split cuts
the polygons of one tile, for all 64 ranges of turns, by lines parallel to a side of the container, and hands the two halves to two branches; both must close. Every other step removes from a polygon only centres that an exact test in whole numbers has excluded for the whole range of turns. All roundings go to the safe side,
and this is proved, not assumed: `Cut43.lean` (the cut of a polygon), `Pair43.lean`, `Marks43.lean`, `Lines43.lean` (the steps).
(The heads of `Rules43.lean` and `Grid43.lean` were written for the C++ programs (`ck.cc` there is `outside/first/ck_v5.cc` here), and each lists what its own file does not prove. Among these are: roundings, the grid of turns, the least chord in each range of turns, the use of a quick first test, the cut of a polygon by its edges, the order of the branches, the cover of all cases. For the Lean program all of these are proved:
the steps with their roundings in the four files named here, the grid and the least chords in `Grid43.lean` and `Root43.lean` (`codeGrid`, `grid`, `width_le`), the branches in the theorem `sound` below, the cases in `Cover43.lean` (`pair_covered`). A shortlist in floating point and a path with vector instructions are only in the C++ program.) The result is

```lean
theorem sound {p q : Fin 45} {s : State} (h : Ref p.val q.val s) : Refuted {p, q} (semS s)
```

(`N43/Sound43.lean`). `semS s` is the meaning of the state s: for each mark the set of the places whose centre lies in the polygon of their range of turns.

**The start.** The search starts from the state `rootOf a b`. It gives every mark the same 64 polygons, `rootT`: for each range of turns the square of centres that the walls leave. Every tile of a packing has its place there (`root_mem`; `sem` is for one tile what `semS` is for a state). There is one exception: if the pair of free marks is its own
mirror image left to right, one tile with its mark on the axis x = 3.5 gets only the left half of these squares, and a packing with this centre on the right is replaced by its mirror image. So a derivation from `rootOf a b` excludes the case, and one for each of the 269 cases gives the theorem:

```lean
theorem root_mem {V : Finset (Fin 45)} {T : Fin 45 → USq} (f : Family V T) (i : Fin 45) (hi : i ∉ V) : T i ∈ sem rootT

theorem not_realizes_of_ref_root (p q : Fin 45) (h : Refuted {p, q} (semS (rootOf p.val q.val))) : ¬Realizes 7 rack {p, q}

theorem isOptimal_43_of_ref (h : ∀ p ∈ reps, Ref p.1.val p.2.val (rootOf p.1.val p.2.val)) : IsOptimal 43 7
```

The first two are in `N43/Marks43.lean`, the last one in `N43/Sound43.lean`. (`Calculus43.lean` has more theorems of this kind, which the proof does not use: `not_realizes` and `isOptimal_43_of_refuted`, for derivations that start from "every place is possible", and `not_realizes_mirror`, for a derivation that starts from there but with the centre of one tile in the left half.)

## 5. The search, and what its answer `true` means

`N43/Search43.lean` searches for a derivation. It chooses which pair, which line, which split comes next. Nothing about these choices has to be proved: each new
state comes with a map that turns a derivation for it into one for the old state. So if the search closes every branch, there is a proof of
`Ref a b (rootOf a b)`. If it gives up, its answer is `false`, and nothing follows.

This is how the kernel sees the function. The compiled program does not carry these maps: they are proofs, and the compiler leaves proofs out. A run gives one Boolean value and no derivation that one could look at.

`N43/Wide43.lean` makes one evaluation of a whole case and shares its work between threads. It searches down to depth D, then every state that is still open down to the depths of
the list `Es`, one after another; the states of one step are given to `Task.spawn`. For the kernel, `(Task.spawn f).get` is `f ()` by definition, so the theorem speaks of the plain recursion:

```lean
theorem spawn_get {α : Type} (f : Unit → α) : (Task.spawn f).get = f () := rfl

theorem ref_of_wide {a b D : Nat} {Es : List Nat} (h : runWide a b D Es = true) : Ref a b (rootOf a b)
```

One case, (6, 25), was not closed by this search: in our run it gave up (`AUDIT.md`, Section 2; no theorem says so, and the proof does not need one). `N43/Deep43.lean` is the same search with finer cuts and splits from a depth F on, and it gives up at depth 190 instead of 120 (its bound for the recursion, `fuelD`, is 2400 instead of 2000). With F = 40 it closes the case. The same kind of theorem holds:

```lean
theorem ref_of_deep {a b F D : Nat} {Es : List Nat} (h : runDeep a b F D Es = true) : Ref a b (rootOf a b)
```

**The proof without its evaluations.** Sections 2 to 5 together give one theorem, which the kernel checks from the three standard axioms alone (`N43/Conditional43.lean`):

```lean
theorem isOptimal_43_of_evaluations
    (plain : ∀ p ∈ reps, p ≠ (6, 25) → runWide p.1.val p.2.val 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
    (fine : Deep.runDeep 6 25 40 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 36, 44, 54, 70, 1000] = true) :
    SqPack.IsOptimal 43 7
```

Its hypotheses are the 269 answers of the program, and nothing else is left to show. The final theorem (Section 7) does not go through this one. Both use `isOptimal_43_of_ref`, `ref_of_wide` and `ref_of_deep` directly.

## 6. The 269 evaluations

Each of the 269 modules `N43Run/c<a>_<b>.lean` holds one theorem. For the free marks 0 and 1:

```lean
theorem SqPack.T2.Opus.N43.Run.c0_1 :
  SqPack.T2.Opus.N43.Prog43.runWide 0 1 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true := by native_decide
```

`native_decide` lets the compiled program compute the left side. If the result is `true`, Lean adds the axiom `decide (… = true) = true` under the
name `…c0_1._native.native_decide.ax_1_1`, and the theorem follows from it. If the result is `false`, the module does not compile. 268 modules use `runWide`, and `c6_25` uses `runDeep`.

## 7. The end

`N43Join/Final.lean` takes the 269 theorems in the order of `reps`:

```lean
theorem all_reps : ∀ p ∈ reps, Closed p :=
  all_cons (q := (0, 1)) (ref_of_wide Run.c0_1) <| … <| all_nil

theorem isOptimal_43 : SqPack.IsOptimal 43 7 := Sound43.isOptimal_43_of_ref all_reps
```

`Closed p` is `Ref a b (rootOf a b)` for the pair p = (a, b). The kernel accepts this only if the list is `reps` itself: a case that is missing, or stands in a wrong place, is an error of the build.
`N43Join/Audit.lean` reads the finished environment. It fails the build unless the theorem has exactly the type `SqPack.IsOptimal 43 7`, each of the 269 theorems has the proposition of its case and rests
on exactly one axiom beside the three standard ones, that axiom has the type `decide (this proposition) = true`, and the axioms of the theorem are these 269 and the three.

## 8. What has to be trusted

For Sections 1 to 5 and 7: Lean 4.36.0 with its kernel, the compiled Mathlib that `lake exe cache get` fetches, and that the compiled modules on the disk are
those that Lake built from these sources. This is what every Lean proof over Mathlib asks for.

For the 269 answers of Section 6, in addition:

- Lean's compiler, which turns the program into C;
- Lean's interpreter: for each case `native_decide` makes a small definition, "the answer of the program for this case is `true`", and the interpreter evaluates it and calls the compiled program from it;
- the C compiler of the Lean toolchain (clang) and its linker;
- Lean's runtime: whole numbers of any size (GMP), arrays, lists, delayed values (`Thunk`), tasks (`Task`), reference counts;
- the operating system and the machine during the runs.

The words `unsafe`, `partial`, `extern`, `implemented_by`, `csimp` and `init`, with which a program can run other code than the kernel sees, do not occur in the sources outside comments. (`tools/check.py` looks for them, and for more words such as `export`, `opaque` and `initialize`, in every Lean file but `N43Join/Audit.lean`, which is no part of the program. This helps a reader and is no proof.) Without such words
Lean compiles the very definitions that the soundness theorems are about; this is how Lean works, and no file here checks it. Lean's library has its own fast versions of basic operations, as always.

Two programs in C++, outside Lean, decide the same 269 cases with the same result (`outside/README.md`). They support the answers and are not part of the proof.
