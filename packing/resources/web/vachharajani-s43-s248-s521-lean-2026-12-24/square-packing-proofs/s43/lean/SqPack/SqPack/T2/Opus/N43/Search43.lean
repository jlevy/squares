import SqPack.T2.Opus.N43.Prog43

/-! ## 9. The search. Only choices; every new state comes with a map of derivations.

`T2/Opus/Search43.lean` over the cut of `N43/Prog43.lean`, and TOTAL: `search`, `child`, `line` were partial definitions (opaque for the kernel); here one level of
them is a plain function of the level below (`searchF`, `childF`, `lineF`), and `level` repeats it `fuelN` times by recursion on a number. So `run a b` and
`runPart a b D P j` are closed terms that the kernel could evaluate in principle, and a compiled evaluation speaks of these very terms. The choices are the same. -/

set_option linter.unusedVariables false

namespace SqPack.T2.Opus.N43.Prog43


structure Box where
  x0 : Nat
  x1 : Nat
  y0 : Nat
  y1 : Nat
deriving Inhabited

structure Info where
  live : Nat
  boxes : Array Box
  tot : Box
  lx : Nat
  rx : Nat
  ly : Nat
  ry : Nat
deriving Inhabited

def Box.none : Box := ⟨BIG, 0, BIG, 0⟩
@[inline] def Box.isNone (b : Box) : Bool := Nat.blt b.x1 b.x0

def boxOf : Poly → Nat → Nat → Nat → Nat → Box
  | [], a, b, c, d => ⟨a, b, c, d⟩
  | z :: zs, a, b, c, d => boxOf zs (min a z.1) (max b z.1) (min c z.2) (max d z.2)

def infoLoop (t : Tile) : Nat → Nat → Info → Info
  | 0, _, i => i
  | n + 1, k, i =>
    match t.getD k [] with
    | [] => infoLoop t n (k + 1) { i with boxes := i.boxes.push Box.none }
    | z :: zs =>
      let b := boxOf (z :: zs) BIG 0 BIG 0
      let h := hT.getD k 0
      infoLoop t n (k + 1)
        { live := i.live + 1, boxes := i.boxes.push b
          tot := ⟨min i.tot.x0 b.x0, max i.tot.x1 b.x1, min i.tot.y0 b.y0, max i.tot.y1 b.y1⟩
          lx := max i.lx (b.x1 - h), rx := min i.rx (b.x0 + h), ly := max i.ly (b.y1 - h), ry := min i.ry (b.y0 + h) }

def mkInfo (t : Tile) : Info := infoLoop t 64 0 ⟨0, Array.mkEmpty 64, Box.none, 0, BIG, 0, BIG⟩

/-- How much the boxes of the bins have shrunk; a bin that was emptied counts 60000. -/
def score (o n : Array Box) : Nat → Nat → Nat → Nat
  | 0, _, acc => acc
  | f + 1, k, acc =>
    let a := o.getD k Box.none
    let b := n.getD k Box.none
    if a.isNone then score o n f (k + 1) acc
    else if b.isNone then score o n f (k + 1) (acc + 60000)
    else score o n f (k + 1) (acc + ((b.x0 - a.x0) + (a.x1 - b.x1) + (b.y0 - a.y0) + (a.y1 - b.y1)))

def nearT : Array (List Nat) := Array.ofFn (n := 45) fun j => (List.range 45).filter fun i => decide (i ≠ j.val) && close 2350000 i j.val

structure Cnt where
  nodes : Nat := 0
  ends : Nat := 0
  srcs : Nat := 0
  pairs : Nat := 0
  corners : Nat := 0
deriving Inhabited

abbrev St (a b : Nat) (s0 : State) := {s : State // Ref a b s → Ref a b s0}

inductive Out (a b : Nat) (s0 : State) (α : Type) where
  | done (h : Ref a b s0)
  | go (x : St a b s0) (v : α)

/-- Boxes, weights. -/
abbrev Aux := Array Info × Array Nat

/-- The regions of a source, each computed at most once. -/
abbrev Regs (r : Src) := {g : Array (Thunk (List Band)) // ∀ (u : Nat) (h : u < g.size), (g[u]'h).get = region r u}

def mkRegs (r : Src) : Regs r :=
  ⟨Array.ofFn (n := 64) fun u => Thunk.mk fun _ => region r u.val, fun u h => (congrArg Thunk.get (Array.getElem_ofFn h)).trans rfl⟩

def regOf (r : Src) (g : Regs r) (u : Nat) : List Band := if h : u < g.1.size then (g.1[u]'h).get else region r u

theorem regOf_eq (r : Src) (g : Regs r) : regOf r g = region r := by
  funext u
  unfold regOf
  by_cases h : u < g.1.size
  · rw [dif_pos h]; exact g.2 u h
  · rw [dif_neg h]

/-- `pairT` with the table of regions. -/
def pairG (r : Src) (g : Regs r) (m : Nat) (t : Tile) : Tile :=
  t.mapIdx fun u p => match p with
    | [] => []
    | z :: zs => if quick r u (z :: zs) then z :: zs else carveB (regOf r g u) m (z :: zs)

theorem pairG_eq (r : Src) (g : Regs r) (m : Nat) (t : Tile) : pairG r g m t = pairT r m t := by
  have e := regOf_eq r g
  unfold pairG pairT
  refine congrArg (fun f => t.mapIdx f) ?_
  funext u p
  cases p with
  | nil => rfl
  | cons z zs => show (if quick r u (z :: zs) then z :: zs else carveB (regOf r g u) m (z :: zs)) = if quick r u (z :: zs) then z :: zs else carveB (region r u) m (z :: zs); rw [e]

def pairLoop (a b : Nat) (s0 : State) (m j : Nat) (hj : free a b j = true) (r : Src) (g : Regs r) (fj : Box) :
    List Nat → (x : St a b s0) → mkSrc (get x.1 j) = some r → Aux → Out a b s0 Aux
  | [], x, _, au => .go x au
  | i :: is, x, hr, (inf, wt) =>
    if hi : free a b i = true ∧ i ≠ j then
      let o := inf.getD i default
      if fj.x1 + 1414214 ≤ o.tot.x0 || o.tot.x1 + 1414214 ≤ fj.x0 || fj.y1 + 1414214 ≤ o.tot.y0 || o.tot.y1 + 1414214 ≤ fj.y0 then
        pairLoop a b s0 m j hj r g fj is x hr (inf, wt)
      else
        let t := pairG r g m (get x.1 i)
        let y : St a b s0 := ⟨put x.1 i t, fun h => x.2 (.pair i j m r hr hi.1 hj hi.2 (by rw [← pairG_eq r g]; exact h))⟩
        let n := mkInfo t
        let sc := score o.boxes n.boxes 64 0 0
        if hd : dead (get y.1 i) = true then .done (y.2 (.empty i hi.1 hd))
        else
          pairLoop a b s0 m j hj r g fj is y (by show mkSrc (get (put x.1 i t) j) = some r; rw [get_put_ne _ _ hi.2]; exact hr)
            (inf.setIfInBounds i n, wt.setIfInBounds i (wt.getD i 0 + sc / max 1 n.live))
    else pairLoop a b s0 m j hj r g fj is x hr (inf, wt)

/-- The free tiles with a certain chord on the line just above `lo`. -/
def onLine (a b : Nat) (inf : Array Info) (ax : Bool) (lo : Nat) : List Nat :=
  (List.range 45).filter fun i => free a b i && (let f := inf.getD i default; if ax then decide (f.ly ≤ lo) && decide (lo < f.ry) else decide (f.lx ≤ lo) && decide (lo < f.rx))

def touches (f : Info) (ax : Bool) (lo up : Nat) : Nat → Nat → Bool
  | 0, _ => false
  | n + 1, k =>
    let b := f.boxes.getD k Box.none
    let l := if ax then b.y0 else b.x0
    let r := if ax then b.y1 else b.x1
    let h := hT.getD k 0
    (!b.isNone && decide (l + 3 < up + h) && decide (lo + 3 < r + h) && (decide (lo < l + h) || decide (r < up + h))) || touches f ax lo up n (k + 1)

def stripLoop (a b : Nat) (s0 : State) (ax : Bool) (six : List Nat) (lo up : Nat) : List Nat → St a b s0 → Aux → Out a b s0 Aux
  | [], x, au => .go x au
  | i :: is, x, (inf, wt) =>
    if free a b i && !(six.elem i) && touches (inf.getD i default) ax lo up 64 0 then
      if ok : stripOk a b x.1 ax i six lo up = true then
        let t := stripT ax lo up (get x.1 i)
        let y : St a b s0 := ⟨put x.1 i t, fun h => x.2 (.strip ax i six lo up ok h)⟩
        if hd : free a b i = true ∧ dead (get y.1 i) = true then .done (y.2 (.empty i hd.1 hd.2))
        else stripLoop a b s0 ax six lo up is y (inf.setIfInBounds i (mkInfo t), wt.setIfInBounds i (max 6000 (wt.getD i 0)))
      else stripLoop a b s0 ax six lo up is x (inf, wt)
    else stripLoop a b s0 ax six lo up is x (inf, wt)

/-- Seven certain chords on a line close the state; six keep every other tile away. -/
def capLoop (a b : Nat) (s0 : State) (ax : Bool) : List Nat → St a b s0 → Aux → Out a b s0 Aux
  | [], x, au => .go x au
  | q :: rest, x, (inf, wt) =>
    let f := inf.getD q default
    let lo := if ax then f.ly else f.lx
    let hi := if ax then f.ry else f.rx
    if free a b q && decide (lo < hi) then
      let g := onLine a b inf ax lo
      if 7 ≤ g.length then
        if h : sevenOk a b x.1 ax lo (g.take 7) = true then .done (x.2 (.lines ax lo (g.take 7) h)) else capLoop a b s0 ax rest x (inf, wt)
      else if g.length = 6 then
        let up := g.foldl (fun m i => let f := inf.getD i default; min m (if ax then f.ry else f.rx)) BIG
        match stripLoop a b s0 ax g lo up (List.range 45) x (inf, wt) with
        | .done h => .done h
        | .go y au => capLoop a b s0 ax rest y au
      else capLoop a b s0 ax rest x (inf, wt)
    else capLoop a b s0 ax rest x (inf, wt)

def cap (a b : Nat) (s0 : State) (x : St a b s0) (au : Aux) : Out a b s0 Aux :=
  match capLoop a b s0 false (List.range 45) x au with
  | .done h => .done h
  | .go y au => capLoop a b s0 true (List.range 45) y au

/-- The tile with the largest weight. -/
def heaviest (wt : Array Nat) : Nat → Nat → Nat → Nat → Nat × Nat
  | 0, _, j, w => (j, w)
  | n + 1, i, j, w => let v := wt.getD i 0; if w < v then heaviest wt n (i + 1) i v else heaviest wt n (i + 1) j w

/-- Pair steps, heaviest source first; `m` = least depth of a cut that is made. -/
def reduce (a b : Nat) (s0 : State) (m : Nat) : Nat → St a b s0 → Aux → Cnt → Out a b s0 Aux × Cnt
  | 0, x, au, c => (cap a b s0 x au, c)
  | n + 1, x, (inf, wt), c =>
    let (j, w) := heaviest wt 45 0 0 0
    if w < 6000 then (cap a b s0 x (inf, wt), c)
    else
      let wt := wt.setIfInBounds j 0
      if hj : free a b j = true then
        match hr : mkSrc (get x.1 j) with
        | none => reduce a b s0 m n x (inf, wt) c
        | some r =>
          let c := { c with srcs := c.srcs + 1 }
          match pairLoop a b s0 m j hj r (mkRegs r) (inf.getD j default).tot (nearT.getD j []) x hr (inf, wt) with
          | .done h => (.done h, c)
          | .go y au =>
            if n % 5 = 0 then
              match cap a b s0 y au with
              | .done h => (.done h, c)
              | .go z au => reduce a b s0 m n z au c
            else reduce a b s0 m n y au c
      else reduce a b s0 m n x (inf, wt) c

def fullWt (a b : Nat) : Array Nat := Array.ofFn (n := 45) fun i => if free a b i.val then 200000 else 0

/-! ### Choice of a line; costs in units of 1/1000000 -/

def costLoop (f : Info) (ax : Bool) (v : Nat) : Nat → Nat → Nat → Bool → Bool → Nat × Bool × Bool
  | 0, _, acc, L, R => (acc, L, R)
  | n + 1, k, acc, L, R =>
    let b := f.boxes.getD k Box.none
    if b.isNone then costLoop f ax v n (k + 1) acc L R
    else
      let l := if ax then b.y0 else b.x0
      let u := if ax then b.y1 else b.x1
      let h := hT.getD k 0
      let gaps := (v + 1 - h - l) + (u + 1 - (v + h))
      costLoop f ax v n (k + 1) (acc + min 1000000 (gaps * 1000000 / (u - l + 1))) (L || decide (v + 1 < u + h)) (R || decide (l + 1 < v + h))

def insertC (x : Nat × Nat) : List (Nat × Nat) → List (Nat × Nat)
  | [] => [x]
  | y :: ys => if x.1 < y.1 then x :: y :: ys else y :: insertC x ys

structure Target where
  loss : Nat
  ax : Bool
  v : Nat
  rank : List (Nat × Nat)
deriving Inhabited

def penalty : Nat := 65000

def testLoop (inf : Array Info) (ax : Bool) (v : Nat) : List Nat → List (Nat × Nat) → List (Nat × Nat)
  | [], q => q
  | i :: is, q =>
    let f := inf.getD i default
    let lo := if ax then f.tot.y0 else f.tot.x0
    let hi := if ax then f.tot.y1 else f.tot.x1
    if v + 500000 ≤ lo || hi + 500000 ≤ v then testLoop inf ax v is q
    else
      let l := if ax then f.ly else f.lx
      let r := if ax then f.ry else f.rx
      if l < v && v < r then testLoop inf ax v is ((insertC (0, i) q).take 7)
      else
        let (c, L, R) := costLoop f ax v 64 0 0 false false
        let c := c / max 1 f.live
        if !L || !R || 970000 < c then testLoop inf ax v is q
        else testLoop inf ax v is ((insertC (c + penalty, i) q).take 7)

def test (inf : Array Info) (tiles : List Nat) (ax : Bool) (best : Target) (v : Nat) : Target :=
  if v = 0 || S ≤ v then best else
  let q := testLoop inf ax v tiles []
  match q.getLast? with
  | none => best
  | some z =>
    if q.length < 7 then best else
    let loss := q.foldl (fun s x => s + x.1) z.1
    if loss < best.loss && z.1 < 990000 + penalty then ⟨loss, ax, v, q⟩ else best

def linePick (a b : Nat) (inf : Array Info) : Target :=
  let tiles := (List.range 45).filter (free a b)
  let go := fun (best : Target) (ax : Bool) =>
    let b1 := (List.range 61).foldl (fun t z => test inf tiles ax t (500000 + z * 100000)) best
    let b2 := tiles.foldl (fun t i => let f := inf.getD i default
      test inf tiles ax (test inf tiles ax t ((if ax then f.ly else f.lx) + 1)) ((if ax then f.ry else f.rx) - 1)) b1
    if b2.rank.isEmpty || b2.ax != ax then b2 else
    let b3 := (List.range 17).foldl (fun t z => test inf tiles ax t (b2.v + z * 8000 - 64000)) b2
    (List.range 9).foldl (fun t z => test inf tiles ax t (b3.v + z * 1000 - 4000)) b3
  go (go ⟨1000000000000, false, 0, []⟩ false) true

/-- The widest tile: extent, tile, axis, middle. -/
def widest (inf : Array Info) (tiles : List Nat) : Nat × Nat × Bool × Nat :=
  tiles.foldl (fun q i =>
    let t := (inf.getD i default).tot
    let q := if q.1 < t.x1 - t.x0 then (t.x1 - t.x0, i, false, (t.x0 + t.x1) / 2) else q
    if q.1 < t.y1 - t.y0 then (t.y1 - t.y0, i, true, (t.y0 + t.y1) / 2) else q) (0, 0, false, 0)

/-- The mark rules of all tiles, computed once. -/
abbrev RTab (a b : Nat) := {t : Array (Array (List (List HP))) // ∀ i, free a b i = true → t.getD i #[] = rulesOf a b i}

def mkTab (a b : Nat) : RTab a b :=
  ⟨Array.ofFn (n := 45) fun i => rulesOf a b i.val, by
    intro i h
    have lt : i < 45 := by
      unfold free at h
      simp only [Bool.and_eq_true, decide_eq_true_eq] at h
      exact h.1.1
    simp [Array.getD_eq_getD_getElem?, Array.getElem?_ofFn, lt]⟩

/-- Marks again for tile `i`, new boxes, or the end if the tile is dead. -/
def refresh (a b : Nat) (R : RTab a b) (s0 : State) (i : Nat) (x : St a b s0) (inf : Array Info) : Out a b s0 (Array Info) :=
  if hi : free a b i = true then
    let t := marksT (R.1.getD i #[]) (get x.1 i)
    let y : St a b s0 := ⟨put x.1 i t, fun h => x.2 (.marks i hi (by rw [← R.2 i hi]; exact h))⟩
    if hd : dead (get y.1 i) = true then .done (y.2 (.empty i hi hd))
    else .go y (inf.setIfInBounds i (mkInfo t))
  else .go x inf

/-- An answer of the search: the states left open (none, if it ran to the end), and the map from their derivations to one of `s0`. -/
structure Left (a b : Nat) (s0 : State) where
  rest : List State
  ok : (∀ s, s ∈ rest → Ref a b s) → Ref a b s0

abbrev Ans (a b : Nat) (s0 : State) := Option (Left a b s0)

def Left.closed {a b : Nat} {s0 : State} (h : Ref a b s0) : Left a b s0 := ⟨[], fun _ => h⟩
def Left.hole (a b : Nat) (s : State) : Left a b s := ⟨[s], fun h => h s (List.mem_singleton.mpr rfl)⟩
def Left.map {a b : Nat} {s s0 : State} (f : Ref a b s → Ref a b s0) (l : Left a b s) : Left a b s0 := ⟨l.rest, fun h => f (l.ok h)⟩
def Left.both {a b : Nat} {s1 s2 s0 : State} (f : Ref a b s1 → Ref a b s2 → Ref a b s0) (l1 : Left a b s1) (l2 : Left a b s2) : Left a b s0 :=
  ⟨l1.rest ++ l2.rest, fun h => f (l1.ok fun s m => h s (List.mem_append.mpr (Or.inl m))) (l2.ok fun s m => h s (List.mem_append.mpr (Or.inr m)))⟩

def oneWt (l : List Nat) : Array Nat := l.foldl (fun w i => w.setIfInBounds i 200000) (Array.replicate 45 0)

/-- The three functions of the search that call one another, as data. -/
structure Level (a b : Nat) where
  search : (d : Nat) → (s : State) → (inf : Array Info) → (c : Cnt) → Ans a b s × Cnt
  child : (d : Nat) → (s : State) → (inf : Array Info) → (i : Nat) → (hot : List Nat) → (c : Cnt) → Ans a b s × Cnt
  line : (d : Nat) → (s : State) → (ax : Bool) → (v : Nat) → (rank : List (Nat × Nat)) → (hot : List Nat) → (inf : Array Info) → (c : Cnt) → Ans a b s × Cnt

/-- One node of the search. At depth `D` the state is given back as open. `L` = the three functions with less fuel. -/
def searchF (a b : Nat) (R : RTab a b) (m limit D : Nat) (L : Level a b) (d : Nat) (s : State) (inf : Array Info) (c : Cnt) : Ans a b s × Cnt :=
  if D ≤ d then (some (.hole a b s), c) else
  let c := { c with nodes := c.nodes + 1 }
  if 120 ≤ d || limit < c.nodes then (none, c) else
  let r0 : Out a b s Aux × Cnt :=
    if 0 < d && d % 3 = 0 then reduce a b s m 45 ⟨s, id⟩ (inf, fullWt a b) c else (.go ⟨s, id⟩ (inf, #[]), c)
  match r0 with
  | (.done h, c) => (some (.closed h), { c with ends := c.ends + 1 })
  | (.go x (inf, _), c) =>
    let tar := linePick a b inf
    let r1 : Out a b s Aux × Cnt := if 1900000 < tar.loss then reduce a b s m 54 x (inf, fullWt a b) c else (.go x (inf, #[]), c)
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
        if 1000 < w then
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
def childF (a b : Nat) (R : RTab a b) (m limit D : Nat) (L : Level a b) (d : Nat) (s : State) (inf : Array Info) (i : Nat) (hot : List Nat) (c : Cnt) :
    Ans a b s × Cnt :=
  match refresh a b R s i ⟨s, id⟩ inf with
  | .done h => (some (.closed h), { c with ends := c.ends + 1 })
  | .go x inf =>
    match reduce a b s m 45 x (inf, oneWt hot) c with
    | (.done h, c) => (some (.closed h), { c with ends := c.ends + 1 })
    | (.go y (inf, _), c) =>
      match L.search (d + 1) y.1 inf c with
      | (none, c) => (none, c)
      | (some l, c) => (some (l.map y.2), c)

/-- The first exception on a line: tile by tile low, high, central; seven central tiles close the state. -/
def lineF (a b : Nat) (R : RTab a b) (m limit D : Nat) (L : Level a b) (d : Nat) (s : State) (ax : Bool) (v : Nat) (rank : List (Nat × Nat)) (hot : List Nat)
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
def level (a b : Nat) (R : RTab a b) (m limit D : Nat) : Nat → Level a b
  | 0 => ⟨fun _ _ _ c => (none, c), fun _ _ _ _ _ c => (none, c), fun _ _ _ _ _ _ _ c => (none, c)⟩
  | f + 1 =>
    let L := level a b R m limit D f
    ⟨searchF a b R m limit D L, childF a b R m limit D L, lineF a b R m limit D L⟩

/-- Fuel for a whole search: a level of the tree takes at most ten calls one inside the other (`search`, `line` eight times, `child`), and there are fewer than 121 levels. -/
def fuelN : Nat := 2000

/-- The search, a total function. -/
def search (a b : Nat) (R : RTab a b) (m limit D d : Nat) (s : State) (inf : Array Info) (c : Cnt) : Ans a b s × Cnt :=
  (level a b R m limit D fuelN).search d s inf c

/-- The marks, six times, for every tile. -/
def beginLoop (a b : Nat) (R : RTab a b) (s0 : State) : List Nat → St a b s0 → Array Info → Out a b s0 (Array Info)
  | [], x, inf => .go x inf
  | i :: is, x, inf =>
    if free a b i then
      match refresh a b R s0 i x inf with
      | .done h => .done h
      | .go y inf => beginLoop a b R s0 is y inf
    else beginLoop a b R s0 is x inf

def beginAll (a b : Nat) (R : RTab a b) (s0 : State) : Nat → St a b s0 → Array Info → Out a b s0 (Array Info)
  | 0, x, inf => .go x inf
  | n + 1, x, inf => match beginLoop a b R s0 (List.range 45) x inf with
    | .done h => .done h
    | .go y inf => beginAll a b R s0 n y inf

def solve (a b m limit D : Nat) (s0 : State) : Ans a b s0 × Cnt :=
  let R := mkTab a b
  match beginAll a b R s0 6 ⟨s0, id⟩ (Array.replicate 45 default) with
  | .done h => (some (.closed h), {})
  | .go x inf =>
    match reduce a b s0 0 480 x (inf, fullWt a b) {} with
    | (.done h, c) => (some (.closed h), { c with ends := c.ends + 1 })
    | (.go y (inf, _), c) =>
      match search a b R m limit D 0 y.1 inf c with
      | (none, c) => (none, c)
      | (some l, c) => (some (l.map y.2), c)

/-- Nothing is left open. -/
def full {a b : Nat} {s0 : State} : Ans a b s0 → Bool
  | none => false
  | some l => l.rest.isEmpty

theorem full_ref {a b : Nat} {s0 : State} : ∀ r : Ans a b s0, full r = true → Ref a b s0
  | none, h => absurd (show false = true from h) Bool.false_ne_true
  | some l, h => l.ok fun s m => by
      have h' : l.rest.isEmpty = true := h
      have e : l.rest = [] := List.isEmpty_iff.mp h'
      rw [e] at m
      cases m

def depthM : Nat := 1500 * 4096
def limitN : Nat := 100000000

/-- **The program**: true only if it has found a derivation for the class with the marks `a`, `b` vacant. -/
def run (a b : Nat) : Bool := full (solve a b depthM limitN 1000 (rootOf a b)).1

theorem run_ref {a b : Nat} (h : run a b = true) : Ref a b (rootOf a b) := full_ref _ h

/-! ### A long class in parts: the states left open at depth `D`, number `k` in part `k % P` -/

/-- The search from a state that was left open at depth `D`. -/
def solveAt (a b D : Nat) (s : State) : Ans a b s × Cnt :=
  search a b (mkTab a b) depthM limitN 1000 D s (Array.ofFn (n := 45) fun i => mkInfo (get s i.val)) {}

def partOk (a b D P j : Nat) {s0 : State} : Ans a b s0 → Bool
  | none => false
  | some l => (List.range l.rest.length).all fun k => !(decide (k % P = j)) || full (solveAt a b D (l.rest.getD k #[])).1

/-- **Part `j` of `P`** of the class: every open state with number `k`, `k % P = j`, is refuted. -/
def runPart (a b D P j : Nat) : Bool := partOk a b D P j (solve a b depthM limitN D (rootOf a b)).1

theorem ref_of_partOk {a b D P : Nat} {s0 : State} (hP : 0 < P) : ∀ r : Ans a b s0, (∀ j, j < P → partOk a b D P j r = true) → Ref a b s0
  | none, h => by
      have h0 : false = true := h 0 hP
      cases h0
  | some l, h => by
      refine l.ok fun s m => ?_
      obtain ⟨k, hk, e⟩ := List.getElem_of_mem m
      have h1 : ((List.range l.rest.length).all fun k' => !(decide (k' % P = k % P)) || full (solveAt a b D (l.rest.getD k' #[])).1) = true :=
        h (k % P) (Nat.mod_lt k hP)
      have h2 : (!(decide (k % P = k % P)) || full (solveAt a b D (l.rest.getD k #[])).1) = true := List.all_eq_true.mp h1 k (List.mem_range.mpr hk)
      rw [decide_eq_true (rfl : k % P = k % P)] at h2
      have h3 : full (solveAt a b D (l.rest.getD k #[])).1 = true := h2
      have g : l.rest.getD k #[] = s := by
        rw [List.getD_eq_getElem?_getD, List.getElem?_eq_getElem hk]
        exact e
      rw [g] at h3
      exact full_ref _ h3

/-- The parts `0 .. n - 1` have answered `true`. -/
def Parts (a b D P : Nat) : Nat → Prop
  | 0 => True
  | n + 1 => Parts a b D P n ∧ runPart a b D P n = true

theorem Parts.get {a b D P : Nat} : ∀ n, Parts a b D P n → ∀ j, j < n → runPart a b D P j = true
  | 0, _, j, h => absurd h (Nat.not_lt_zero j)
  | n + 1, h, j, lt => by
      have h' : Parts a b D P n ∧ runPart a b D P n = true := h
      rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ lt) with l | e
      · exact Parts.get n h'.1 j l
      · rw [e]; exact h'.2

/-- **A class from its parts.** -/
theorem ref_of_parts {a b D P : Nat} (hP : 0 < P) (h : Parts a b D P P) : Ref a b (rootOf a b) := ref_of_partOk hP _ (Parts.get P h)

end SqPack.T2.Opus.N43.Prog43
