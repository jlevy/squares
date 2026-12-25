import SqPack.O1.SelectorCheck

/-!
# A box that passes is paid: lines and shifted rows

`Shelf.bound_sound`: if the test `Shelf.bound` of a box answers `true`, the table `Shelf.table` pays every closed unit square of the box (`Shifted.Paid`), so that
`Shifted.fold` and `Shifted.optimal_of_corner` can use it.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-- What holds for the shifted rows holds for the lines. -/
theorem Axis.Holds4.valid {A : Axis} {h : ℤ} (hh : 0 ≤ h) {E M s v : ℝ} (hM : 0 ≤ M) (hs : 0 ≤ s) (hold : A.Holds4 h E M s v) : A.Valid h E s v := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  obtain ⟨kind, base⟩ := A
  cases kind
  · exact hold
  · obtain ⟨one, two⟩ := hold
    refine ⟨one, ?_⟩
    have three : 0 ≤ s*M := mul_nonneg hs hM
    have four : 0 ≤ h*s^2 := mul_nonneg hr (sq_nonneg s)
    linarith
  · obtain ⟨one, two, three⟩ := hold
    refine ⟨one, two, ?_⟩
    have four := mul_nonneg hr hs
    linarith

/-- The facts about a unit square of a box that the bound uses. -/
structure Frame4 (S : Shelf) (E : ℝ) (A D : Axis) (tile : USq) (σ vx vy : ℝ) : Prop where
  pos : 0 < Real.cos tile.angle
  sin : Real.sin tile.angle = σ * Real.cos tile.angle
  low : 0 ≤ σ
  one : σ ≤ 1
  x : (S.b.P:ℝ)*tile.x = A.coord S.b.half σ vx
  y : (S.b.P:ℝ)*tile.y = D.coord S.b.half σ vy
  holdX : A.Holds4 S.b.half E ((S.M:ℝ)/1073741824) σ vx
  holdY : D.Holds4 S.b.half E ((S.M:ℝ)/1073741824) σ vy

/-- **A box that passes is paid.** -/
theorem Shelf.bound_sound (S : Shelf) (shape : S.shape = true) {t : Turn} {c : ℤ} {A D : Axis} {x0 x1 y0 y1 : ℤ} (ok : S.bound t c A D x0 x1 y0 y1 = true)
    {E : ℝ} {tile : USq} {σ vx vy : ℝ} (frame : Frame4 S E A D tile σ vx vy) (hs : (t.m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (t.m1:ℝ)/268435456)
    (hx : (x0:ℝ)/65536 ≤ vx ∧ vx ≤ (x1:ℝ)/65536) (hy : (y0:ℝ)/65536 ≤ vy ∧ vy ≤ (y1:ℝ)/65536) : S.table.Paid tile := by
  obtain ⟨shapeB, rest⟩ := Bool.and_eq_true_iff.mp shape
  obtain ⟨goodR, sizeR⟩ := Bool.and_eq_true_iff.mp rest
  obtain ⟨tR, tR', posM⟩ := of_decide_eq_true sizeR
  obtain ⟨size, goods⟩ := Bool.and_eq_true_iff.mp shapeB
  obtain ⟨goodV, goodH⟩ := Bool.and_eq_true_iff.mp goods
  obtain ⟨even, half1, wide, tall, onePos, cV, tV, cH, tH⟩ := of_decide_eq_true size
  unfold Shelf.bound at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨⟨⟨⟨tok, cok⟩, away⟩, okV, okH⟩, ⟨⟨c000, c001⟩, c010, c011⟩, ⟨c100, c101⟩, c110, c111⟩ := ok
  have hc : 0 ≤ c := of_decide_eq_true cok
  have away' := of_decide_eq_true away
  obtain ⟨m0, order, m1, _⟩ := of_decide_eq_true tok
  have wayA : A.kind = .plain → 0 < t.m0 := fun k => away' (Or.inl k)
  have wayD : D.kind = .plain → 0 < t.m0 := fun k => away' (Or.inr k)
  have h1 : 1 ≤ S.b.half := by unfold Board.half; exact_mod_cast half1
  have hh : 0 ≤ S.b.half := by omega
  -- the lists of rows
  have listV (i : ℕ) (mem : i ∈ S.list t c A x0 x1) : S.use t c A x0 x1 i = true := (List.mem_filter.mp mem).2
  have listH (i : ℕ) (mem : i ∈ S.list t c D y0 y1) : S.use t c D y0 y1 i = true := (List.mem_filter.mp mem).2
  have single (a n : ℕ) : (List.range' a n).Nodup := List.nodup_range'
  have nV : (S.list t c A x0 x1).Nodup := (single _ _).filter _
  have nH : (S.list t c D y0 y1).Nodup := (single _ _).filter _
  generalize S.list t c A x0 x1 = I at listV nV c000 c001 c010 c011 c100 c101 c110 c111
  generalize S.list t c D y0 y1 = J at listH nH c000 c001 c010 c011 c100 c101 c110 c111
  have specV := pickOf_spec S.b.V S.b.half t A x0 x1 (D.lowZ S.b.half t.m0 y0 + D.lowZ S.b.half t.m0 y1 + D.lowZ S.b.half t.m1 y0 + D.lowZ S.b.half t.m1 y1) 1
  have specH := pickOf_spec S.b.H S.b.half t D y0 y1 (A.lowZ S.b.half t.m0 x0 + A.lowZ S.b.half t.m0 x1 + A.lowZ S.b.half t.m1 x0 + A.lowZ S.b.half t.m1 x1) (-1)
  have rowV := S.rowPick_spec t c A x0 x1 (D.lowZ S.b.half t.m0 y0 + D.lowZ S.b.half t.m0 y1 + D.lowZ S.b.half t.m1 y0 + D.lowZ S.b.half t.m1 y1) 1
  have rowH := S.rowPick_spec t c D y0 y1 (A.lowZ S.b.half t.m0 x0 + A.lowZ S.b.half t.m0 x1 + A.lowZ S.b.half t.m1 x0 + A.lowZ S.b.half t.m1 x1) (-1)
  generalize pickOf S.b.V S.b.half t A x0 x1 (D.lowZ S.b.half t.m0 y0 + D.lowZ S.b.half t.m0 y1 + D.lowZ S.b.half t.m1 y0 + D.lowZ S.b.half t.m1 y1) 1 = f
    at specV okV c000 c001 c010 c011 c100 c101 c110 c111
  generalize pickOf S.b.H S.b.half t D y0 y1 (A.lowZ S.b.half t.m0 x0 + A.lowZ S.b.half t.m0 x1 + A.lowZ S.b.half t.m1 x0 + A.lowZ S.b.half t.m1 x1) (-1) = g
    at specH okH c000 c001 c010 c011 c100 c101 c110 c111
  generalize S.rowPick t c A x0 x1 (D.lowZ S.b.half t.m0 y0 + D.lowZ S.b.half t.m0 y1 + D.lowZ S.b.half t.m1 y0 + D.lowZ S.b.half t.m1 y1) 1 = f'
    at rowV c000 c001 c010 c011 c100 c101 c110 c111
  generalize S.rowPick t c D y0 y1 (A.lowZ S.b.half t.m0 x0 + A.lowZ S.b.half t.m0 x1 + A.lowZ S.b.half t.m1 x0 + A.lowZ S.b.half t.m1 x1) (-1) = g'
    at rowH c000 c001 c010 c011 c100 c101 c110 c111
  generalize A.span S.b.V S.b.half x0 x1 = s at okV c000 c001 c010 c011 c100 c101 c110 c111
  generalize D.span S.b.H S.b.half y0 y1 = r at okH c000 c001 c010 c011 c100 c101 c110 c111
  have nameV : ∀ n, (f n).n = n := fun n => (specV n).1
  have nameH : ∀ n, (g n).n = n := fun n => (specH n).1
  have nameV' : ∀ n, (f' n).n = n := fun n => (rowV n).1
  have nameH' : ∀ n, (g' n).n = n := fun n => (rowH n).1
  have used {A : Axis} {v0 v1 : ℤ} {i : ℕ} (ok : S.use t c A v0 v1 i = true) : (i < S.R.count ∧ -S.M ≤ S.shift i ∧ S.shift i ≤ S.M) ∧ A.sees S.b.half (S.height i) = true ∧
      ∀ m, m = t.m0 ∨ m = t.m1 → ∀ w, w = v0 ∨ w = v1 → A.metZ S.b.half c t.m1 (S.height i) 1 m w = true := by
    unfold Shelf.use at ok
    simp only [Bool.and_eq_true] at ok
    obtain ⟨⟨range, sees⟩, ⟨a, b⟩, a', b'⟩ := ok
    refine ⟨of_decide_eq_true range, sees, ?_⟩
    rintro m (rfl | rfl) w (rfl | rfl)
    · exact a
    · exact b
    · exact a'
    · exact b'
  have fineV : ∀ i ∈ I, i < S.R.count ∧ (f' i).a ≤ (f' i).b ∧ (f' i).b ≤ S.R.ticks := fun i mem => ⟨(used (listV i mem)).1.1, (rowV i).2.2.2⟩
  have fineH : ∀ i ∈ J, i < S.R.count ∧ (g' i).a ≤ (g' i).b ∧ (g' i).b ≤ S.R.ticks := fun i mem => ⟨(used (listH i mem)).1.1, (rowH i).2.2.2⟩
  -- the eight corners
  have order' : (t.m0:ℝ)/268435456 ≤ (t.m1:ℝ)/268435456 := div_le_div_of_nonneg_right (by exact_mod_cast order) (by norm_num)
  have zero' : (0:ℝ) ≤ (t.m0:ℝ)/268435456 := div_nonneg (by exact_mod_cast m0) (by norm_num)
  have low1 : A.kind = .plain → 0 < t.m0 ∧ 0 < t.m1 := fun k => ⟨wayA k, m1⟩
  have low2 : D.kind = .plain → 0 < t.m0 ∧ 0 < t.m1 := fun k => ⟨wayD k, m1⟩
  have top1 : A.kind = .plain → 0 < t.m1 ∧ 0 < t.m0 := fun k => ⟨m1, wayA k⟩
  have top2 : D.kind = .plain → 0 < t.m1 ∧ 0 < t.m0 := fun k => ⟨m1, wayD k⟩
  have scale : (0:ℝ) < 268435456 := by norm_num
  have wayA' : A.kind = .plain → (0:ℝ) < (t.m0:ℝ)/268435456 := fun k => div_pos (by exact_mod_cast wayA k) scale
  have wayD' : D.kind = .plain → (0:ℝ) < (t.m0:ℝ)/268435456 := fun k => div_pos (by exact_mod_cast wayD k) scale
  have tri := (S.b.total_tri t A D (spanSet s) (spanSet r) f g order' wayA' wayD').add (S.total_tri hh t hc A D I.toFinset J.toFinset f' g' zero' order' wayA' wayD')
  have join4 {p q u v need : ℤ} {T T' : ℝ} (enough : need ≤ (p + q) + (u + v)) (first : (p:ℝ) + u ≤ 1073741824*T) (second : (q:ℝ) + v ≤ 1073741824*T') :
      (need:ℝ) ≤ 1073741824*(T + T') := by
    have cast : (need:ℝ) ≤ (p + q) + (u + v) := by exact_mod_cast enough
    linarith
  have unscale {T : ℝ} (big : (((S.b.one:ℤ)*1073741824 : ℤ):ℝ) ≤ 1073741824*T) : (S.b.one:ℝ) ≤ T := by
    push_cast at big
    linarith
  have main : (S.b.one:ℝ) ≤ S.b.total t A D (spanSet s) (spanSet r) f g σ vx vy + S.total t c A D I.toFinset J.toFinset f' g' σ vx vy := by
    refine tri.least hs hx hy ?_
    rintro s' (rfl | rfl) x' (rfl | rfl) y' (rfl | rfl)
    · exact unscale (join4 (of_decide_eq_true c000)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.1) (fun n => (specV n).2.2.1) (fun n => (specH n).2.1.1) (fun n => (specH n).2.2.1))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 low1 low2 rfl (fun n => (rowV n).2.1.1) (fun n => (rowV n).2.2.1.1) (fun n => (rowH n).2.1.1) (fun n => (rowH n).2.2.1.1)))
    · exact unscale (join4 (of_decide_eq_true c001)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.1) (fun n => (specV n).2.2.1) (fun n => (specH n).2.1.2.1) (fun n => (specH n).2.2.2.1))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 low1 low2 rfl (fun n => (rowV n).2.1.1) (fun n => (rowV n).2.2.1.1) (fun n => (rowH n).2.1.2.1) (fun n => (rowH n).2.2.1.2.1)))
    · exact unscale (join4 (of_decide_eq_true c010)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.2.1) (fun n => (specV n).2.2.2.1) (fun n => (specH n).2.1.1) (fun n => (specH n).2.2.1))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 low1 low2 rfl (fun n => (rowV n).2.1.2.1) (fun n => (rowV n).2.2.1.2.1) (fun n => (rowH n).2.1.1) (fun n => (rowH n).2.2.1.1)))
    · exact unscale (join4 (of_decide_eq_true c011)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.2.1) (fun n => (specV n).2.2.2.1) (fun n => (specH n).2.1.2.1) (fun n => (specH n).2.2.2.1))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 low1 low2 rfl (fun n => (rowV n).2.1.2.1) (fun n => (rowV n).2.2.1.2.1) (fun n => (rowH n).2.1.2.1) (fun n => (rowH n).2.2.1.2.1)))
    · exact unscale (join4 (of_decide_eq_true c100)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.1) (fun n => (specV n).2.2.2.2.1) (fun n => (specH n).2.1.2.2.1) (fun n => (specH n).2.2.2.2.1))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.1) (fun n => (rowV n).2.2.1.2.2.1) (fun n => (rowH n).2.1.2.2.1) (fun n => (rowH n).2.2.1.2.2.1)))
    · exact unscale (join4 (of_decide_eq_true c101)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.1) (fun n => (specV n).2.2.2.2.1) (fun n => (specH n).2.1.2.2.2) (fun n => (specH n).2.2.2.2.2))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.1) (fun n => (rowV n).2.2.1.2.2.1) (fun n => (rowH n).2.1.2.2.2) (fun n => (rowH n).2.2.1.2.2.2)))
    · exact unscale (join4 (of_decide_eq_true c110)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.2) (fun n => (specV n).2.2.2.2.2) (fun n => (specH n).2.1.2.2.1) (fun n => (specH n).2.2.2.2.1))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.2) (fun n => (rowV n).2.2.1.2.2.2) (fun n => (rowH n).2.1.2.2.1) (fun n => (rowH n).2.2.1.2.2.1)))
    · exact unscale (join4 (of_decide_eq_true c111)
        (S.b.corner_sum goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.2) (fun n => (specV n).2.2.2.2.2) (fun n => (specH n).2.1.2.2.2) (fun n => (specH n).2.2.2.2.2))
        (S.corner_sum hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.2) (fun n => (rowV n).2.2.1.2.2.2) (fun n => (rowH n).2.1.2.2.2) (fun n => (rowH n).2.2.1.2.2.2)))
  -- the geometry
  have hP : 0 < S.b.P := by omega
  have hP' : (0:ℝ) < S.b.P := by exact_mod_cast hP
  have half : 2*((S.b.half : ℤ):ℝ) = S.b.P := by
    have cast : ((2*(S.b.P/2) : ℕ):ℝ) = ((S.b.P : ℕ):ℝ) := by rw [← even]
    unfold Board.half
    push_cast at cast ⊢
    exact cast
  have hκ : 0 < 1/Real.cos tile.angle := div_pos one_pos frame.pos
  have hc1 : 1/Real.cos tile.angle * Real.cos tile.angle = 1 := div_mul_cancel₀ 1 frame.pos.ne'
  have sq := root_facts frame.pos (Real.sin_sq_add_cos_sq tile.angle) frame.sin
  obtain ⟨tan, root⟩ := Turn.sound tok hκ.le sq frame.low hs.2
  have cr : (0:ℝ) ≤ (c:ℝ)/1048576 := div_nonneg (by exact_mod_cast hc) (by norm_num)
  have Mr : (0:ℝ) ≤ (S.M:ℝ)/1073741824 := div_nonneg (by exact_mod_cast posM) (by norm_num)
  have validX := frame.holdX.valid hh Mr frame.low
  have validY := frame.holdY.valid hh Mr frame.low
  have seen {L : Lines} {A : Axis} {s : ℕ × ℕ} {f : ℕ → Pick} (name : ∀ n, (f n).n = n) (ok : picksOk L A S.b.half (picksOf s f) = true) {n : ℕ} (mem : n ∈ spanSet s) :
      n < L.count ∧ (f n).b ≤ L.ticks ∧ A.sees S.b.half n = true := by
    have listed : f n ∈ picksOf s f := List.mem_map.mpr ⟨n, List.mem_toFinset.mp mem, rfl⟩
    obtain ⟨range, sees⟩ := Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok _ listed)
    rw [name n] at sees
    have few := (of_decide_eq_true range).1
    rw [name n] at few
    exact ⟨few, (of_decide_eq_true range).2.2, sees⟩
  have tiny {i : ℕ} (range : -S.M ≤ S.shift i ∧ S.shift i ≤ S.M) : |S.off i| ≤ (S.M:ℝ)/1073741824 := by
    have one : -(S.M:ℝ) ≤ S.shift i := by exact_mod_cast range.1
    have two : (S.shift i:ℝ) ≤ S.M := by exact_mod_cast range.2
    unfold Shelf.off
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  have lowV : ∀ i ∈ spanSet s, i < S.b.V.count := fun i mem => (seen nameV okV mem).1
  have lowH : ∀ i ∈ spanSet r, i < S.b.H.count := fun i mem => (seen nameH okH mem).1
  refine ⟨joinSet S.b.V.count (spanSet s) I.toFinset, joinSet S.b.H.count (spanSet r) J.toFinset,
    join S.b.V.count (fun n => Finset.Ico (f n).a (f n).b) (fun n => Finset.Ico (f' n).a (f' n).b),
    join S.b.H.count (fun n => Finset.Ico (g n).a (g n).b) (fun n => Finset.Ico (g' n).a (g' n).b),
    join S.b.V.count (fun n => D.coord S.b.half σ vy - A.reach S.b.half t n (-1) σ vx) (fun i => D.coord S.b.half σ vy - A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vx),
    join S.b.V.count (fun n => D.coord S.b.half σ vy + A.reach S.b.half t n 1 σ vx) (fun i => D.coord S.b.half σ vy + A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vx),
    join S.b.H.count (fun n => A.coord S.b.half σ vx - D.reach S.b.half t n 1 σ vy) (fun i => A.coord S.b.half σ vx - D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vy),
    join S.b.H.count (fun n => A.coord S.b.half σ vx + D.reach S.b.half t n (-1) σ vy) (fun i => A.coord S.b.half σ vx + D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vy),
    ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro i mem
    show i ∈ Finset.range (S.b.V.count + S.R.count)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · exact Finset.mem_range.mpr (by have := lowV i one; omega)
    · exact Finset.mem_range.mpr (by have := (fineV j (List.mem_toFinset.mp two)).1; omega)
  · intro i mem
    show i ∈ Finset.range (S.b.H.count + S.R.count)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · exact Finset.mem_range.mpr (by have := lowH i one; omega)
    · exact Finset.mem_range.mpr (by have := (fineH j (List.mem_toFinset.mp two)).1; omega)
  · intro i mem
    show _ ⊆ Finset.range (S.b.P*S.b.B)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowV i one)]
      intro k hk
      have few := (seen nameV okV one).2.1
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
    · rw [join_high]
      intro k hk
      have few := (fineV j (List.mem_toFinset.mp two)).2.2
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
  · intro i mem
    show _ ⊆ Finset.range (S.b.P*S.b.w)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowH i one)]
      intro k hk
      have few := (seen nameH okH one).2.1
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
    · rw [join_high]
      intro k hk
      have few := (fineH j (List.mem_toFinset.mp two)).2.2
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
  · intro i mem z low high
    show Claims tile (column (join S.b.V.count (fun i => (i:ℝ)/S.b.P) (fun i => (S.height i : ℝ)/S.b.P) i) (join S.b.V.count (fun _ => 0) (fun i => (S.shift i : ℝ)/1073741824/S.b.P) i) (z/S.b.P))
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowV i one)] at low high ⊢
      rw [join_low _ _ (lowV i one), column_zero]
      have sees := (seen nameV okV one).2.2
      have up := A.reach_adm hh t (side := 1) (Or.inl rfl) frame.low frame.one hκ sq tan root validX sees
      have dn := A.reach_adm hh t (side := -1) (Or.inr rfl) frame.low frame.one hκ sq tan root validX sees
      rw [Int.cast_one, one_mul, Int.cast_natCast] at up
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub, Int.cast_natCast] at dn
      exact claims_point (adm_col hP' half frame.low frame.pos hc1 frame.sin frame.x.symm frame.y.symm up dn low high)
    · rw [join_high] at low high ⊢
      rw [join_high]
      obtain ⟨range, sees, met⟩ := used (listV j (List.mem_toFinset.mp two))
      have small := tiny range.2
      have up := A.row4_reach hh t (side := 1) (Or.inl rfl) frame.low hκ cr sq tan root (show |-S.off j| ≤ _ by rw [abs_neg]; exact small) frame.holdX sees
      have dn := A.row4_reach hh t (side := -1) (Or.inr rfl) frame.low hκ cr sq tan root small frame.holdX sees
      have near := A.met h1 hc m0 (Or.inl rfl) Mr hκ sq hs.1 hs.2 hx.1 hx.2 met frame.holdX sees
      rw [Int.cast_one, one_mul] at up near
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub] at dn
      rw [abs_sub_comm] at near
      exact reach_column hP' half frame.low frame.one frame.pos hc1 frame.sin frame.x.symm frame.y.symm near dn up low high
  · intro i mem z low high
    show Claims tile (row (join S.b.H.count (fun i => (i:ℝ)/S.b.P) (fun i => (S.height i : ℝ)/S.b.P) i) (join S.b.H.count (fun _ => 0) (fun i => (S.shift i : ℝ)/1073741824/S.b.P) i) (z/S.b.P))
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowH i one)] at low high ⊢
      rw [join_low _ _ (lowH i one), row_zero]
      have sees := (seen nameH okH one).2.2
      have left := D.reach_adm hh t (side := 1) (Or.inl rfl) frame.low frame.one hκ sq tan root validY sees
      have right := D.reach_adm hh t (side := -1) (Or.inr rfl) frame.low frame.one hκ sq tan root validY sees
      rw [Int.cast_one, one_mul, Int.cast_natCast] at left
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub, Int.cast_natCast] at right
      exact claims_point (adm_row hP' half frame.low frame.pos hc1 frame.sin frame.x.symm frame.y.symm right left low high)
    · rw [join_high] at low high ⊢
      rw [join_high]
      obtain ⟨range, sees, met⟩ := used (listH j (List.mem_toFinset.mp two))
      have small := tiny range.2
      have left := D.row4_reach hh t (side := 1) (Or.inl rfl) frame.low hκ cr sq tan root (show |-S.off j| ≤ _ by rw [abs_neg]; exact small) frame.holdY sees
      have right := D.row4_reach hh t (side := -1) (Or.inr rfl) frame.low hκ cr sq tan root small frame.holdY sees
      have near := D.met h1 hc m0 (Or.inl rfl) Mr hκ sq hs.1 hs.2 hy.1 hy.2 met frame.holdY sees
      rw [Int.cast_one, one_mul] at left near
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub] at right
      rw [abs_sub_comm] at near
      exact reach_row hP' half frame.low frame.one frame.pos hc1 frame.sin frame.x.symm frame.y.symm near right left low high
  · refine main.trans (le_of_eq ?_)
    rw [sum_joinSet lowV, sum_joinSet lowH]
    have a1 : ∑ i ∈ spanSet s, S.b.V.payR i (f i).a (f i).b (D.coord S.b.half σ vy + A.reach S.b.half t i 1 σ vx) (A.reach S.b.half t i (-1) σ vx + -D.coord S.b.half σ vy) =
        ∑ i ∈ spanSet s, ∑ k ∈ join S.b.V.count (fun n => Finset.Ico (f n).a (f n).b) (fun n => Finset.Ico (f' n).a (f' n).b) i, (S.table.v i k : ℝ) * (min ((k:ℝ)+1)
          (join S.b.V.count (fun n => D.coord S.b.half σ vy + A.reach S.b.half t n 1 σ vx) (fun i => D.coord S.b.half σ vy + A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vx) i) -
          max (k:ℝ) (join S.b.V.count (fun n => D.coord S.b.half σ vy - A.reach S.b.half t n (-1) σ vx) (fun i => D.coord S.b.half σ vy - A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vx) i)) := by
      refine Finset.sum_congr rfl fun i mem => ?_
      have same : S.table.v i = S.b.V.mass i := join_low _ _ (lowV i mem)
      rw [join_low _ _ (lowV i mem), join_low _ _ (lowV i mem), join_low _ _ (lowV i mem), same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    have a2 : ∑ i ∈ I.toFinset, S.R.payR i (f' i).a (f' i).b (D.coord S.b.half σ vy + A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vx)
          (A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vx + -D.coord S.b.half σ vy) =
        ∑ i ∈ I.toFinset, ∑ k ∈ join S.b.V.count (fun n => Finset.Ico (f n).a (f n).b) (fun n => Finset.Ico (f' n).a (f' n).b) (S.b.V.count+i), (S.table.v (S.b.V.count+i) k : ℝ) * (min ((k:ℝ)+1)
          (join S.b.V.count (fun n => D.coord S.b.half σ vy + A.reach S.b.half t n 1 σ vx) (fun i => D.coord S.b.half σ vy + A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vx) (S.b.V.count+i)) -
          max (k:ℝ) (join S.b.V.count (fun n => D.coord S.b.half σ vy - A.reach S.b.half t n (-1) σ vx) (fun i => D.coord S.b.half σ vy - A.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vx) (S.b.V.count+i))) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      have same : S.table.v (S.b.V.count+i) = S.R.mass i := join_high _ _ i
      rw [join_high, join_high, join_high, same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    have b1 : ∑ i ∈ spanSet r, S.b.H.payR i (g i).a (g i).b (A.coord S.b.half σ vx + D.reach S.b.half t i (-1) σ vy) (D.reach S.b.half t i 1 σ vy + -A.coord S.b.half σ vx) =
        ∑ i ∈ spanSet r, ∑ k ∈ join S.b.H.count (fun n => Finset.Ico (g n).a (g n).b) (fun n => Finset.Ico (g' n).a (g' n).b) i, (S.table.h i k : ℝ) * (min ((k:ℝ)+1)
          (join S.b.H.count (fun n => A.coord S.b.half σ vx + D.reach S.b.half t n (-1) σ vy) (fun i => A.coord S.b.half σ vx + D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vy) i) -
          max (k:ℝ) (join S.b.H.count (fun n => A.coord S.b.half σ vx - D.reach S.b.half t n 1 σ vy) (fun i => A.coord S.b.half σ vx - D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vy) i)) := by
      refine Finset.sum_congr rfl fun i mem => ?_
      have same : S.table.h i = S.b.H.mass i := join_low _ _ (lowH i mem)
      rw [join_low _ _ (lowH i mem), join_low _ _ (lowH i mem), join_low _ _ (lowH i mem), same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    have b2 : ∑ i ∈ J.toFinset, S.R.payR i (g' i).a (g' i).b (A.coord S.b.half σ vx + D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vy)
          (D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vy + -A.coord S.b.half σ vx) =
        ∑ i ∈ J.toFinset, ∑ k ∈ join S.b.H.count (fun n => Finset.Ico (g n).a (g n).b) (fun n => Finset.Ico (g' n).a (g' n).b) (S.b.H.count+i), (S.table.h (S.b.H.count+i) k : ℝ) * (min ((k:ℝ)+1)
          (join S.b.H.count (fun n => A.coord S.b.half σ vx + D.reach S.b.half t n (-1) σ vy) (fun i => A.coord S.b.half σ vx + D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) (-1) (S.off i) σ vy) (S.b.H.count+i)) -
          max (k:ℝ) (join S.b.H.count (fun n => A.coord S.b.half σ vx - D.reach S.b.half t n 1 σ vy) (fun i => A.coord S.b.half σ vx - D.row4 S.b.half t ((c:ℝ)/1048576) (S.height i) 1 (-S.off i) σ vy) (S.b.H.count+i))) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      have same : S.table.h (S.b.H.count+i) = S.R.mass i := join_high _ _ i
      rw [join_high, join_high, join_high, same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    unfold Board.total Shelf.total
    rw [a1, a2, b1, b2]
    ring

#print axioms Shelf.bound_sound

end SqPack.O1.Tangent
