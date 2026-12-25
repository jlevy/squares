import SqPack.O1.SelectorMet
import SqPack.O1.SelectorTable
import SqPack.O1.TanCheck

/-!
# The test of a box for a board with lines and shifted rows, and its soundness

`Shelf.bound` (in `SelectorCore`) is `Board.bound` with shifted rows beside the lines.  `Shelf.bound_sound`: if it answers `true`, every closed unit square of the box is paid by
the table `Shelf.table`.  Which lines, rows and ticks are chosen does not matter for the proof.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-! ### Two families in one table -/

/-- The first `N` places belong to `f`, the later ones to `g`. -/
def join {α : Type*} (N : ℕ) (f g : ℕ → α) (i : ℕ) : α := if i < N then f i else g (i - N)

theorem join_low {α : Type*} {N : ℕ} (f g : ℕ → α) {i : ℕ} (less : i < N) : join N f g i = f i := if_pos less

theorem join_high {α : Type*} {N : ℕ} (f g : ℕ → α) (i : ℕ) : join N f g (N+i) = g i := by
  unfold join
  rw [if_neg (by omega), Nat.add_sub_cancel_left]

def joinSet (N : ℕ) (I I' : Finset ℕ) : Finset ℕ := I ∪ I'.image (N + ·)

theorem mem_joinSet {N : ℕ} {I I' : Finset ℕ} {i : ℕ} (mem : i ∈ joinSet N I I') : i ∈ I ∨ ∃ j ∈ I', N + j = i := by
  unfold joinSet at mem
  rcases Finset.mem_union.mp mem with one | two
  · exact Or.inl one
  · exact Or.inr (Finset.mem_image.mp two)

theorem sum_joinSet {N : ℕ} {I I' : Finset ℕ} (low : ∀ i ∈ I, i < N) (F : ℕ → ℝ) : ∑ i ∈ joinSet N I I', F i = ∑ i ∈ I, F i + ∑ i ∈ I', F (N+i) := by
  unfold joinSet
  rw [Finset.sum_union, Finset.sum_image]
  · intro a _ b _ e
    exact Nat.add_left_cancel e
  · rw [Finset.disjoint_left]
    intro i h1 h2
    obtain ⟨j, _, e⟩ := Finset.mem_image.mp h2
    have less := low i h1
    omega

theorem Lines.pay_eq (L : Lines) (n a b : ℕ) (up Y r : ℝ) :
    ∑ k ∈ Finset.Ico a b, (L.mass n k : ℝ) * (min ((k:ℝ)+1) up - max (k:ℝ) (Y - r)) = L.payR n a b up (r + -Y) := by
  unfold Lines.payR
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [show r + -Y = -(Y-r) by ring, min_neg_neg]
  ring

/-! ### The table and the sums of the shifted rows -/

/-- The table of a board: the lines first, then the shifted rows, the same for columns and rows. -/
noncomputable def Shelf.table (S : Shelf) : Shifted where
  P := S.b.P
  w := S.b.w
  B := S.b.B
  one := S.b.one
  m := S.b.V.count + S.R.count
  n := S.b.H.count + S.R.count
  vat := join S.b.V.count (fun i => (i:ℝ)/S.b.P) (fun i => (S.height i : ℝ)/S.b.P)
  vs := join S.b.V.count (fun _ => 0) (fun i => (S.shift i : ℝ)/1073741824/S.b.P)
  hat := join S.b.H.count (fun i => (i:ℝ)/S.b.P) (fun i => (S.height i : ℝ)/S.b.P)
  hs := join S.b.H.count (fun _ => 0) (fun i => (S.shift i : ℝ)/1073741824/S.b.P)
  v := join S.b.V.count S.b.V.mass S.R.mass
  h := join S.b.H.count S.b.H.mass S.R.mass

/-- The shift of a row in ticks. -/
noncomputable def Shelf.off (S : Shelf) (i : ℕ) : ℝ := (S.shift i : ℝ)/1073741824

noncomputable def Shelf.total (S : Shelf) (t : Turn) (c : ℤ) (A D : Axis) (I J : Finset ℕ) (f g : ℕ → Pick) (s x y : ℝ) : ℝ :=
  ∑ i ∈ I, S.R.payR i (f i).a (f i).b (D.coord S.b.half s y + A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) s x)
    (A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) s x + -D.coord S.b.half s y) +
  ∑ i ∈ J, S.R.payR i (g i).a (g i).b (A.coord S.b.half s x + D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) s y)
    (D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) s y + -A.coord S.b.half s x)

theorem Shelf.total_tri (S : Shelf) (hh : 0 ≤ S.b.half) (t : Turn) {c : ℤ} (hc : 0 ≤ c) (A D : Axis) (I J : Finset ℕ) (f g : ℕ → Pick) {p q : ℝ} (zero : 0 ≤ p) (order : p ≤ q)
    (one : A.kind = .plain → 0 < p) (two : D.kind = .plain → 0 < p) : Tri p q (S.total t c A D I J f g) := by
  have cr : (0:ℝ) ≤ (c:ℝ)/1048576 := div_nonneg (by exact_mod_cast hc) (by norm_num)
  exact (Tri.sum I fun i _ => S.R.payR_tri i (f i).a (f i).b ((D.coord_bi S.b.half).inY.add (A.row4_bi hh t cr (S.height i) 1 (-S.off i) zero order one).inX)
      ((A.row4_bi hh t cr (S.height i) (-1) (S.off i) zero order one).inX.add (D.neg_coord_bi S.b.half).inY)).add
    (Tri.sum J fun i _ => S.R.payR_tri i (g i).a (g i).b ((A.coord_bi S.b.half).inX.add (D.row4_bi hh t cr (S.height i) (-1) (S.off i) zero order two).inY)
      ((D.row4_bi hh t cr (S.height i) 1 (-S.off i) zero order two).inY.add (A.neg_coord_bi S.b.half).inX))

/-! ### One corner -/

theorem lineSum_list_le {L : Lines} (good : L.good = true) {ids : List ℕ} (nodup : ids.Nodup) {f : ℕ → Pick} (name : ∀ i, (f i).n = i)
    (fine : ∀ i ∈ ids, i < L.count ∧ (f i).a ≤ (f i).b ∧ (f i).b ≤ L.ticks)
    {F G : Pick → ℤ} {U N : ℕ → ℝ} (up : ∀ n, ((F (f n) : ℤ):ℝ) ≤ 1073741824*U n) (dn : ∀ n, -((G (f n) : ℤ):ℝ) ≤ 1073741824*N n) :
    ((lineSum L F G (ids.map f) : ℤ):ℝ) ≤ 1073741824 * ∑ i ∈ ids.toFinset, L.payR i (f i).a (f i).b (U i) (N i) := by
  have same : lineSum L F G (ids.map f) = ∑ i ∈ ids.toFinset, L.payZ i (f i).a (f i).b (F (f i)) (G (f i)) := by
    rw [lineSum_eq, List.map_map, List.sum_toFinset _ nodup]
    refine congrArg List.sum (List.map_congr_left fun i _ => ?_)
    change L.payZ (f i).n (f i).a (f i).b (F (f i)) (G (f i)) = _
    rw [name i]
  rw [same, Int.cast_sum, Finset.mul_sum]
  refine Finset.sum_le_sum fun i mem => ?_
  obtain ⟨one, two, three⟩ := fine i (List.mem_toFinset.mp mem)
  rw [Lines.payZ_eq good one two three]
  refine mul_le_mul_of_nonneg_left (L.payR_mono i _ _ ?_ ?_) (by norm_num)
  · rw [div_le_iff₀ (by norm_num)]; linarith [up i]
  · rw [← neg_div, div_le_iff₀ (by norm_num)]; linarith [dn i]

theorem Shelf.rowPick_spec (S : Shelf) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 z side : ℤ) (i : ℕ) :
    (S.rowPick t c A v0 v1 z side i).n = i ∧
    ((S.rowPick t c A v0 v1 z side i).u00 = A.rowZ S.b.half t c t.m0 t.m1 (S.height i) side v0 (-side*S.shift i) ∧
      (S.rowPick t c A v0 v1 z side i).u01 = A.rowZ S.b.half t c t.m0 t.m1 (S.height i) side v1 (-side*S.shift i) ∧
      (S.rowPick t c A v0 v1 z side i).u10 = A.rowZ S.b.half t c t.m1 t.m0 (S.height i) side v0 (-side*S.shift i) ∧
      (S.rowPick t c A v0 v1 z side i).u11 = A.rowZ S.b.half t c t.m1 t.m0 (S.height i) side v1 (-side*S.shift i)) ∧
    ((S.rowPick t c A v0 v1 z side i).d00 = A.rowZ S.b.half t c t.m0 t.m1 (S.height i) (-side) v0 (side*S.shift i) ∧
      (S.rowPick t c A v0 v1 z side i).d01 = A.rowZ S.b.half t c t.m0 t.m1 (S.height i) (-side) v1 (side*S.shift i) ∧
      (S.rowPick t c A v0 v1 z side i).d10 = A.rowZ S.b.half t c t.m1 t.m0 (S.height i) (-side) v0 (side*S.shift i) ∧
      (S.rowPick t c A v0 v1 z side i).d11 = A.rowZ S.b.half t c t.m1 t.m0 (S.height i) (-side) v1 (side*S.shift i)) ∧
    (S.rowPick t c A v0 v1 z side i).a ≤ (S.rowPick t c A v0 v1 z side i).b ∧ (S.rowPick t c A v0 v1 z side i).b ≤ S.R.ticks := by
  unfold Shelf.rowPick
  dsimp only
  split_ifs with room
  · exact ⟨rfl, ⟨rfl, rfl, rfl, rfl⟩, ⟨rfl, rfl, rfl, rfl⟩, room.2.le, min_le_left _ _⟩
  · exact ⟨rfl, ⟨rfl, rfl, rfl, rfl⟩, ⟨rfl, rfl, rfl, rfl⟩, le_rfl, Nat.zero_le _⟩

/-- What the lines pay at one corner, without a goal. -/
theorem Board.corner_sum (b : Board) (goodV : b.V.good = true) (goodH : b.H.good = true) (t : Turn) (A D : Axis) {s r : ℕ × ℕ} {f g : ℕ → Pick}
    (nameV : ∀ n, (f n).n = n) (nameH : ∀ n, (g n).n = n) (okV : picksOk b.V A b.half (picksOf s f) = true) (okH : picksOk b.H D b.half (picksOf r g) = true)
    {m m' : ℤ} (one : A.kind = .plain → 0 < m ∧ 0 < m') (two : D.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) {x y : ℤ} {u d u' d' : Pick → ℤ}
    (hu : ∀ n, u (f n) = A.reachZ b.half t m m' n 1 x) (hd : ∀ n, d (f n) = A.reachZ b.half t m m' n (-1) x)
    (hu' : ∀ n, u' (g n) = D.reachZ b.half t m m' n (-1) y) (hd' : ∀ n, d' (g n) = D.reachZ b.half t m m' n 1 y) :
    ((lineSum b.V (fun q => D.lowZ b.half m y + u q) (fun q => D.highZ b.half m y - d q) (picksOf s f) : ℤ):ℝ) +
      ((lineSum b.H (fun q => A.lowZ b.half m x + u' q) (fun q => A.highZ b.half m x - d' q) (picksOf r g) : ℤ):ℝ) ≤
    1073741824 * b.total t A D (spanSet s) (spanSet r) f g ((m:ℝ)/268435456) ((x:ℝ)/65536) ((y:ℝ)/65536) := by
  have x0 := A.lowZ_le b.half m x
  have x1 := A.le_highZ b.half m x
  have y0 := D.lowZ_le b.half m y
  have y1 := D.le_highZ b.half m y
  have cols := lineSum_le goodV nameV okV (F := fun q => D.lowZ b.half m y + u q) (G := fun q => D.highZ b.half m y - d q)
    (U := fun n => D.coord b.half ((m:ℝ)/268435456) ((y:ℝ)/65536) + A.reach b.half t n 1 ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (N := fun n => A.reach b.half t n (-1) ((m:ℝ)/268435456) ((x:ℝ)/65536) + -D.coord b.half ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (fun n => by
      have z := A.reachZ_le b.half t one sum n 1 x
      try dsimp only
      rw [hu n]
      push_cast at z ⊢
      linarith)
    (fun n => by
      have z := A.reachZ_le b.half t one sum n (-1) x
      try dsimp only
      rw [hd n]
      push_cast at z ⊢
      linarith)
  have rows := lineSum_le goodH nameH okH (F := fun q => A.lowZ b.half m x + u' q) (G := fun q => A.highZ b.half m x - d' q)
    (U := fun n => A.coord b.half ((m:ℝ)/268435456) ((x:ℝ)/65536) + D.reach b.half t n (-1) ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (N := fun n => D.reach b.half t n 1 ((m:ℝ)/268435456) ((y:ℝ)/65536) + -A.coord b.half ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (fun n => by
      have z := D.reachZ_le b.half t two sum n (-1) y
      try dsimp only
      rw [hu' n]
      push_cast at z ⊢
      linarith)
    (fun n => by
      have z := D.reachZ_le b.half t two sum n 1 y
      try dsimp only
      rw [hd' n]
      push_cast at z ⊢
      linarith)
  unfold Board.total
  linarith

/-- What the shifted rows pay at one corner. -/
theorem Shelf.corner_sum (S : Shelf) (hh : 0 ≤ S.b.half) (good : S.R.good = true) (t : Turn) {c : ℤ} (hc : 0 ≤ c) (A D : Axis) {I J : List ℕ} (nI : I.Nodup) (nJ : J.Nodup)
    {f g : ℕ → Pick} (nameV : ∀ i, (f i).n = i) (nameH : ∀ i, (g i).n = i) (fineV : ∀ i ∈ I, i < S.R.count ∧ (f i).a ≤ (f i).b ∧ (f i).b ≤ S.R.ticks)
    (fineH : ∀ i ∈ J, i < S.R.count ∧ (g i).a ≤ (g i).b ∧ (g i).b ≤ S.R.ticks)
    {m m' : ℤ} (hm : 0 ≤ m) (one : A.kind = .plain → 0 < m ∧ 0 < m') (two : D.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) {x y : ℤ} {u d u' d' : Pick → ℤ}
    (hu : ∀ i, u (f i) = A.rowZ S.b.half t c m m' (S.height i) 1 x (-1*S.shift i)) (hd : ∀ i, d (f i) = A.rowZ S.b.half t c m m' (S.height i) (-1) x (1*S.shift i))
    (hu' : ∀ i, u' (g i) = D.rowZ S.b.half t c m m' (S.height i) (-1) y (1*S.shift i)) (hd' : ∀ i, d' (g i) = D.rowZ S.b.half t c m m' (S.height i) 1 y (-1*S.shift i)) :
    ((lineSum S.R (fun q => D.lowZ S.b.half m y + u q) (fun q => D.highZ S.b.half m y - d q) (I.map f) : ℤ):ℝ) +
      ((lineSum S.R (fun q => A.lowZ S.b.half m x + u' q) (fun q => A.highZ S.b.half m x - d' q) (J.map g) : ℤ):ℝ) ≤
    1073741824 * S.total t c A D I.toFinset J.toFinset f g ((m:ℝ)/268435456) ((x:ℝ)/65536) ((y:ℝ)/65536) := by
  have x0 := A.lowZ_le S.b.half m x
  have x1 := A.le_highZ S.b.half m x
  have y0 := D.lowZ_le S.b.half m y
  have y1 := D.le_highZ S.b.half m y
  have plus (i : ℕ) : ((1*S.shift i : ℤ):ℝ) = 1073741824*S.off i := by unfold Shelf.off; push_cast; ring
  have minus (i : ℕ) : ((-1*S.shift i : ℤ):ℝ) = 1073741824*(-S.off i) := by unfold Shelf.off; push_cast; ring
  have cols := lineSum_list_le good nI nameV fineV (F := fun q => D.lowZ S.b.half m y + u q) (G := fun q => D.highZ S.b.half m y - d q)
    (U := fun i => D.coord S.b.half ((m:ℝ)/268435456) ((y:ℝ)/65536) + A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (N := fun i => A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) ((m:ℝ)/268435456) ((x:ℝ)/65536) + -D.coord S.b.half ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (fun i => by
      have z := A.rowZ_le hh t hc hm one sum (S.height i) 1 x (minus i)
      try dsimp only
      rw [hu i, Int.cast_add]
      linarith)
    (fun i => by
      have z := A.rowZ_le hh t hc hm one sum (S.height i) (-1) x (plus i)
      try dsimp only
      rw [hd i, Int.cast_sub]
      linarith)
  have rows := lineSum_list_le good nJ nameH fineH (F := fun q => A.lowZ S.b.half m x + u' q) (G := fun q => A.highZ S.b.half m x - d' q)
    (U := fun i => A.coord S.b.half ((m:ℝ)/268435456) ((x:ℝ)/65536) + D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (N := fun i => D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) ((m:ℝ)/268435456) ((y:ℝ)/65536) + -A.coord S.b.half ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (fun i => by
      have z := D.rowZ_le hh t hc hm two sum (S.height i) (-1) y (plus i)
      try dsimp only
      rw [hu' i, Int.cast_add]
      linarith)
    (fun i => by
      have z := D.rowZ_le hh t hc hm two sum (S.height i) 1 y (minus i)
      try dsimp only
      rw [hd' i, Int.cast_sub]
      linarith)
  unfold Shelf.total
  linarith

#print axioms Board.corner_sum
#print axioms Shelf.corner_sum
#print axioms Shelf.total_tri

end SqPack.O1.Tangent
