import SqPack.T2.Opus.N43.Wide43

/-! ## 11. The same search with a finer end.

Box `t2o_n43b` answered `false` for the class (6, 25): the search of `Search43.lean` gave up there. It gives up at depth 120, and a state can get there in two ways: all its
tiles are at most 0.001 wide and nothing is split any more, or its tiles are caught so tightly that every overlap is less deep than the least cut that is made (0.0015).
Here the search is the same down to depth `F`; from `F` on the least cut is thirty times finer and the tiles are split down to 0.00005. Nothing new is claimed about a
state: the least depth of a cut and the choice of a split are choices, and every new state comes with its map of derivations as before. -/

set_option linter.unusedVariables false

namespace SqPack.T2.Opus.N43.Prog43.Deep

/-- The least depth of a cut that is made at depth `d` of the tree. -/
def mOf (F d : Nat) : Nat := if d < F then depthM else 50 * 4096

/-- The widest tile is split if it is wider than this. -/
def wOf (F d : Nat) : Nat := if d < F then 1000 else 50

/-- At most ten calls one inside the other for a level of the tree, fewer than 191 levels. -/
def fuelD : Nat := 2400

/-- One node of the search. At depth `D` the state is given back as open. `L` = the three functions with less fuel. -/
def searchF (a b : Nat) (R : RTab a b) (F limit D : Nat) (L : Level a b) (d : Nat) (s : State) (inf : Array Info) (c : Cnt) : Ans a b s × Cnt :=
  if D ≤ d then (some (.hole a b s), c) else
  let c := { c with nodes := c.nodes + 1 }
  if 190 ≤ d || limit < c.nodes then (none, c) else
  let r0 : Out a b s Aux × Cnt :=
    if 0 < d && d % 3 = 0 then reduce a b s (mOf F d) 45 ⟨s, id⟩ (inf, fullWt a b) c else (.go ⟨s, id⟩ (inf, #[]), c)
  match r0 with
  | (.done h, c) => (some (.closed h), { c with ends := c.ends + 1 })
  | (.go x (inf, _), c) =>
    let tar := linePick a b inf
    let r1 : Out a b s Aux × Cnt := if 1900000 < tar.loss then reduce a b s (mOf F d) 54 x (inf, fullWt a b) c else (.go x (inf, #[]), c)
    match r1 with
    | (.done h, c) => (some (.closed h), { c with ends := c.ends + 1 })
    | (.go x (inf, _), c) =>
      let tar := if 1900000 < tar.loss then linePick a b inf else tar
      let onTheLine : Unit → Ans a b s × Cnt := fun _ =>
        match L.line d x.1 tar.ax tar.v (tar.rank.reverse) [] inf c with
        | (none, c) => (none, c)
        | (some l, c) => (some (l.map x.2), c)
      if 10 ≤ d || 2900000 < tar.loss then
        let (w, i, ax, v) := widest inf ((List.range 45).filter (free a b))
        if wOf F d < w then
          if hi : free a b i = true then
            match L.child d (put x.1 i (splitLow ax (fun _ => v) (get x.1 i))) inf i [i] c with
            | (none, c) => (none, c)
            | (some l1, c) =>
              match L.child d (put x.1 i (splitHigh ax (fun _ => v) (get x.1 i))) inf i [i] c with
              | (none, c) => (none, c)
              | (some l2, c) => (some (.both (fun h1 h2 => x.2 (.split i ax (fun _ => v) hi h1 h2)) l1 l2), c)
          else (none, c)
        else onTheLine ()
      else onTheLine ()

/-- A state after a split of tile `i`: marks, pairs, then the search. -/
def childF (a b : Nat) (R : RTab a b) (F limit D : Nat) (L : Level a b) (d : Nat) (s : State) (inf : Array Info) (i : Nat) (hot : List Nat) (c : Cnt) :
    Ans a b s × Cnt :=
  match refresh a b R s i ⟨s, id⟩ inf with
  | .done h => (some (.closed h), { c with ends := c.ends + 1 })
  | .go x inf =>
    match reduce a b s (mOf F d) 45 x (inf, oneWt hot) c with
    | (.done h, c) => (some (.closed h), { c with ends := c.ends + 1 })
    | (.go y (inf, _), c) =>
      match L.search (d + 1) y.1 inf c with
      | (none, c) => (none, c)
      | (some l, c) => (some (l.map y.2), c)

/-- The first exception on a line: tile by tile low, high, central; seven central tiles close the state. -/
def lineF (a b : Nat) (R : RTab a b) (F limit D : Nat) (L : Level a b) (d : Nat) (s : State) (ax : Bool) (v : Nat) (rank : List (Nat × Nat)) (hot : List Nat)
    (inf : Array Info) (c : Cnt) : Ans a b s × Cnt :=
  match rank with
  | [] =>
    let g := onLine a b inf ax v
    if h : sevenOk a b s ax v (g.take 7) = true then (some (.closed (.lines ax v (g.take 7) h)), { c with ends := c.ends + 1 })
    else L.search (d + 1) s inf c
  | (0, _) :: rest => L.line d s ax v rest hot inf c
  | (_ + 1, i) :: rest =>
    if hi : free a b i = true then
      -- 32 units inside the certain chord: the cut may step back by some units (`pick` in `trim`), and the line must still be certain afterwards
      let lo := fun k => v + 32 - hT.getD k 0
      let up := fun k => v + hT.getD k 0 - 32
      match L.child d (put s i (splitLow ax lo (get s i))) inf i (i :: hot) c with
      | (none, c) => (none, c)
      | (some l1, c) =>
        let y := put s i (splitHigh ax lo (get s i))
        match L.child d (put y i (splitHigh ax up (get y i))) inf i (i :: hot) c with
        | (none, c) => (none, c)
        | (some l2, c) =>
          let z := put y i (splitLow ax up (get y i))
          match refresh a b R z i ⟨z, id⟩ inf with
          | .done h => (some (.both (fun h1 h2 => .split i ax lo hi h1 (.split i ax up hi h h2)) l1 l2), { c with ends := c.ends + 1 })
          | .go w inf =>
            match L.line d w.1 ax v rest (i :: hot) inf c with
            | (none, c) => (none, c)
            | (some l3, c) => (some (.both (fun h1 h => .split i ax lo hi h1 h) l1 (.both (fun h3 h2 => .split i ax up hi (w.2 h3) h2) l3 l2)), c)
    else (none, c)

/-- The three functions with `f` units of fuel: without fuel there is no answer. -/
def level (a b : Nat) (R : RTab a b) (F limit D : Nat) : Nat → Level a b
  | 0 => ⟨fun _ _ _ c => (none, c), fun _ _ _ _ _ c => (none, c), fun _ _ _ _ _ _ _ c => (none, c)⟩
  | f + 1 =>
    let L := level a b R F limit D f
    ⟨searchF a b R F limit D L, childF a b R F limit D L, lineF a b R F limit D L⟩

/-- The search, a total function. -/
def search (a b : Nat) (R : RTab a b) (F limit D d : Nat) (s : State) (inf : Array Info) (c : Cnt) : Ans a b s × Cnt :=
  (level a b R F limit D fuelD).search d s inf c

/-- What the search from a state at depth `D` to depth `E` leaves open (nothing at all if it gives up), and its counters. -/
def onward (a b F D E : Nat) (s0 : State) : Option (List State) × Cnt :=
  let s := fresh s0
  match search a b (mkTab a b) F limitN E D s (Array.ofFn (n := 45) fun i => mkInfo (get s i.val)) {} with
  | (none, c) => (none, c)
  | (some l, c) => (some l.rest, c)

/-- Every state of the list from depth `D` to depth `E`, side by side. -/
def onwardAll (a b F D E : Nat) (l : List State) (c : Cnt) : Option (List State) × Cnt :=
  gather (l.map fun s => Task.spawn fun _ => onward a b F D E s) c

/-- Step by step through the depths `Es`; `true` if nothing is left at the end. -/
def wide (a b F : Nat) : Nat → List Nat → List State → Cnt → List Nat → Bool × Cnt × List Nat
  | _, [], l, c, h => (l.isEmpty, c, h)
  | D, E :: Es, l, c, h =>
    match onwardAll a b F D E l c with
    | (none, c) => (false, c, h)
    | (some r, c) => wide a b F E Es r c (r.length :: h)

/-- The same with counters, for the program outside Lean. -/
def wideC (a b F D : Nat) (Es : List Nat) : Bool × Cnt × List Nat :=
  match solve a b depthM limitN D (rootOf a b) with
  | (none, c) => (false, c, [])
  | (some l, c) => wide a b F D Es l.rest c [l.rest.length]

/-- **The program for one class** with the finer end from depth `F` on. -/
def runDeep (a b F D : Nat) (Es : List Nat) : Bool := (wideC a b F D Es).1

theorem onward_ref {a b F D E : Nat} {s : State} {l : List State} (h : (onward a b F D E s).1 = some l) (hl : ∀ t, t ∈ l → Ref a b t) : Ref a b s := by
  unfold onward at h
  dsimp only at h
  split at h
  · cases h
  · rename_i l' c e
    have e2 : l'.rest = l := Option.some.inj h
    have k : Ref a b (fresh s) := l'.ok fun t m => hl t (e2 ▸ m)
    rwa [fresh_eq] at k

theorem gather_ref {a b F D E : Nat} : ∀ (l : List State) (c : Cnt) (r : List State),
    (gather (l.map fun s => Task.spawn fun _ => onward a b F D E s) c).1 = some r → (∀ t, t ∈ r → Ref a b t) → ∀ s, s ∈ l → Ref a b s
  | [], _, _, _, _, s, m => by cases m
  | x :: xs, c, r, h, hr, s, m => by
      rw [List.map_cons] at h
      unfold gather at h
      rw [spawn_get] at h
      split at h
      · cases h
      · rename_i l1 c1 e1
        split at h
        · cases h
        · rename_i r2 c2 e2
          have e3 : l1 ++ r2 = r := Option.some.inj h
          rcases List.mem_cons.mp m with q | q
          · rw [q]
            exact onward_ref (l := l1) (by rw [e1]) fun t ht => hr t (e3 ▸ List.mem_append.mpr (Or.inl ht))
          · exact gather_ref xs (c.add c1) r2 (by rw [e2]) (fun t ht => hr t (e3 ▸ List.mem_append.mpr (Or.inr ht))) s q

theorem wide_ref {a b F : Nat} : ∀ (Es : List Nat) (D : Nat) (l : List State) (c : Cnt) (h : List Nat), (wide a b F D Es l c h).1 = true → ∀ s, s ∈ l → Ref a b s
  | [], _, l, _, _, w, s, m => by
      have w' : l.isEmpty = true := w
      rw [List.isEmpty_iff.mp w'] at m
      cases m
  | E :: Es, D, l, c, h, w, s, m => by
      unfold wide at w
      split at w
      · cases w
      · rename_i r c' e
        exact gather_ref l c r (by show (onwardAll a b F D E l c).1 = some r; rw [e]) (wide_ref Es E r c' _ w) s m

/-- **A class from one evaluation.** -/
theorem ref_of_deep {a b F D : Nat} {Es : List Nat} (h : runDeep a b F D Es = true) : Ref a b (rootOf a b) := by
  unfold runDeep wideC at h
  split at h
  · cases h
  · rename_i l c e
    exact l.ok fun s m => wide_ref Es D l.rest c _ h s m

end SqPack.T2.Opus.N43.Prog43.Deep
