import SqPack.O1.SelectorTwoSound
import SqPack.O1.SelectorRoots

/-!
# All places: the theorem for boards whose rows have two shift functions

`SelectorRayCover` for a `Shelf3`.

* `Shelf3.solve_sound` : a finished search pays every unit square of its root;
* `Shelf3.corner`      : if all parts answer `true`, every tile with its centre in the lower left quarter and an angle from 0 to 45 degrees is paid;
* `Shelf3.twisted`     : the table is unchanged by a mirror (which exchanges rows) and a quarter turn;
* `Shelf3.optimalQ`    : **the tests `Shelf3.ready` and the parts `Shelf3.partQ` give `s(k² - d) = k`.**

The tests and the parts are programs on whole numbers (`SelectorTwoCore`); nothing is assumed and no board is given here.  Device: the directional selectors of Joost de Winter and Hakan Karakus.  Text made by `work/opus/r44/mk_two44.py` (long parts from the one-function modules with counted changes).
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-! ### The search -/

theorem Shelf3.solve_sound (T : Shelf3) (shape : T.shape = true) (posM : 0 ≤ T.S.M) {edge : ℤ} (hedge : 0 ≤ edge) {A D : Axis} {tile : USq} {σ vx vy : ℝ}
    (frame : Frame4 T.S ((edge:ℝ)/65536) A D tile σ vx vy) (holdX : A.Holds T.S.b.half edge ((T.S.b.P*T.S.b.w : ℕ):ℤ) (1/Real.cos tile.angle) σ vx)
    (holdY : D.Holds T.S.b.half edge ((T.S.b.P*T.S.b.w : ℕ):ℤ) (1/Real.cos tile.angle) σ vy) :
    ∀ (fuel : ℕ) (m0 m1 : ℤ) (x y : ℤ × ℤ), T.solve edge A D fuel m0 m1 x y = true → 0 ≤ m0 → ((m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (m1:ℝ)/268435456) →
      Within x vx → Within y vy → T.table.Paid tile := by
  have hh : 0 ≤ T.S.b.half := by unfold Board.half; positivity
  have hκ : 0 < 1/Real.cos tile.angle := div_pos one_pos frame.pos
  have sq := root_facts frame.pos (Real.sin_sq_add_cos_sq tile.angle) frame.sin
  intro fuel
  induction fuel with
  | zero =>
    intro m0 m1 x y run
    rw [Shelf3.solve] at run
    exact absurd run Bool.false_ne_true
  | succ fuel ih =>
    intro m0 m1 x y run h0 hs hx hy
    have ux := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdX hx
    have uy := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdY hy
    have m1' : 0 ≤ m1 := by
      have low : (0:ℝ) ≤ (m0:ℝ)/268435456 := div_nonneg (by exact_mod_cast h0) (by norm_num)
      have cast : (0:ℝ) ≤ m1 := by linarith [hs.1, hs.2]
      exact_mod_cast cast
    rw [Shelf3.solve] at run
    try dsimp only at run
    generalize A.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : ℕ):ℤ) m0 m1 x = u at run ux
    generalize D.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : ℕ):ℤ) m0 m1 y = v at run uy
    by_cases empty : u.2 < u.1 ∨ v.2 < v.1
    · exfalso
      rcases empty with e | e
      · have cast : ((u.2 : ℤ):ℝ) < u.1 := by exact_mod_cast e
        linarith [ux.1, ux.2]
      · have cast : ((v.2 : ℤ):ℝ) < v.1 := by exact_mod_cast e
        linarith [uy.1, uy.2]
    · rw [if_neg empty] at run
      by_cases good : T.bound (turnOf m0 m1) (midC m0 m1) A D u.1 u.2 v.1 v.2 = true
      · exact T.bound_sound shape good frame hs ux uy
      · rw [if_neg good] at run
        split at run
        · obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp run
          rcases le_total σ ((((m0+m1)/2 : ℤ):ℝ)/268435456) with low | high
          · exact ih _ _ _ _ one h0 ⟨hs.1, low⟩ ux uy
          · exact ih _ _ _ _ two (by omega) ⟨high, hs.2⟩ ux uy
        · obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp run
          rcases le_total vx ((((u.1+u.2)/2 : ℤ):ℝ)/65536) with low | high
          · exact ih _ _ _ _ one h0 hs ⟨ux.1, low⟩ uy
          · exact ih _ _ _ _ two h0 hs ⟨high, ux.2⟩ uy
        · obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp run
          rcases le_total vy ((((v.1+v.2)/2 : ℤ):ℝ)/65536) with low | high
          · exact ih _ _ _ _ one h0 hs ux ⟨uy.1, low⟩
          · exact ih _ _ _ _ two h0 hs ux ⟨high, uy.2⟩
        · exact absurd run Bool.false_ne_true

theorem Shelf3.task_of_parts {T : Shelf3} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, T.part p R r = true) {k i : ℕ} (hk : k < 256) (hi : i < T.S.b.P*T.S.b.w+1) :
    T.task p k i = true := by
  have run := runs ((k*(T.S.b.P*T.S.b.w+1)+i)%R) (Nat.mod_lt _ hR)
  unfold Shelf3.part at run
  generalize T.S.b.P*T.S.b.w+1 = W at run hi
  have pos : 0 < W := by omega
  have one : (k*W+i)/W = k := by rw [Nat.add_comm, Nat.add_mul_div_right _ _ pos, Nat.div_eq_of_lt hi, Nat.zero_add]
  have two : (k*W+i)%W = i := by rw [Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hi]
  have room : k*W+i ≤ 256*W := by
    have more : (k+1)*W ≤ 256*W := Nat.mul_le_mul_right _ hk
    have same : (k+1)*W = k*W+W := by ring
    omega
  have here := List.all_eq_true.mp run ((k*W+i)/R) (List.mem_range.mpr (Nat.lt_succ_of_le (Nat.div_le_div_right room)))
  rw [Nat.div_add_mod', one, two] at here
  rcases Bool.or_eq_true_iff.mp here with bad | good
  · exact absurd (of_decide_eq_true bad) (by omega)
  · exact good

/-! ### Every tile of the quarter -/

/-- **If all parts answer `true`, the quarter is paid.** -/
theorem Shelf3.corner (T : Shelf3) (p : Plan) {R : ℕ} (shape : T.shape = true) (same : T.S.b.w = T.S.b.B) (fits : T.S.fits p = true) (hR : 0 < R) (runs : ∀ r < R, T.part p R r = true) :
    T.table.Corner T.S.b.w := by
  obtain ⟨some, hedge, wide, room⟩ := of_decide_eq_true fits
  have shapeS : T.S.shape = true := (Bool.and_eq_true_iff.mp shape).1
  have posM : 0 ≤ T.S.M := (of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shapeS).2).2).2.2
  obtain ⟨even, half1, wide2, tall2, onePos, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shapeS).1).1
  have hP : 0 < T.S.b.P := by omega
  have halfZ : T.S.b.half = ((T.S.b.P/2 : ℕ):ℤ) := rfl
  intro tile inside left south hsin small
  have circle := Real.sin_sq_add_cos_sq tile.angle
  have pos : 0 < Real.cos tile.angle := by nlinarith
  obtain ⟨σ, sin⟩ : ∃ σ : ℝ, Real.sin tile.angle = σ * Real.cos tile.angle := ⟨Real.sin tile.angle/Real.cos tile.angle, (div_mul_cancel₀ _ pos.ne').symm⟩
  have low : 0 ≤ σ := by
    by_contra neg
    have := mul_neg_of_neg_of_pos (not_le.mp neg) pos
    linarith
  have high : σ ≤ 1 := by
    by_contra more
    have := mul_lt_mul_of_pos_right (not_le.mp more) pos
    linarith
  obtain ⟨x0, x1, y0, y1⟩ := tile_walls tile inside pos hsin
  have long : 1 ≤ Real.cos tile.angle + Real.sin tile.angle := by nlinarith [mul_nonneg pos.le hsin]
  have half : 2*((T.S.b.half : ℤ):ℝ) = T.S.b.P := by
    have cast : ((2*(T.S.b.P/2) : ℕ):ℝ) = ((T.S.b.P : ℕ):ℝ) := by rw [← even]
    rw [halfZ]
    push_cast at cast ⊢
    exact cast
  have hP' : (0:ℝ) < T.S.b.P := by exact_mod_cast hP
  have hr : (0:ℝ) < T.S.b.half := by linarith
  have wall : ∀ z : ℝ, (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ z → ((T.S.b.half : ℤ):ℝ)*(1+σ) ≤ 1/Real.cos tile.angle*((T.S.b.P:ℝ)*z) := by
    intro z far
    rw [div_mul_eq_mul_div, one_mul, le_div_iff₀ pos]
    have more := mul_le_mul_of_nonneg_left far hP'.le
    rw [sin, ← half] at more
    rw [← half]
    linarith
  -- the band
  obtain ⟨k, hk, k0, k1⟩ := cell (n := 256) (by norm_num) (x := 256*σ) (by linarith) (by push_cast; linarith)
  have band : ((((k*1048576 : ℕ):ℤ):ℝ)/268435456 ≤ σ ∧ σ ≤ (((k+1)*1048576 : ℕ):ℤ)/268435456) := by
    push_cast
    constructor <;> linarith
  -- one coordinate each
  have cells : T.S.b.P/2 ≤ T.S.b.P/2*T.S.b.w := Nat.le_mul_of_pos_right _ (by omega)
  have cells2 : T.S.b.P/2*2 ≤ T.S.b.P/2*T.S.b.w := Nat.mul_le_mul_left _ wide2
  have castHalf : ((T.S.b.P/2 : ℕ):ℝ) = ((T.S.b.half : ℤ):ℝ) := by rw [halfZ, Int.cast_natCast]
  have goal : (T.S.b.P:ℝ)*((T.S.b.w:ℝ)/2) = ((T.S.b.P/2*T.S.b.w : ℕ):ℝ) := by rw [Nat.cast_mul, castHalf, ← half]; ring
  have top : ∀ z : ℝ, z ≤ (T.S.b.w:ℝ)/2 → (T.S.b.P:ℝ)*z ≤ ((T.S.b.P/2*T.S.b.w : ℕ):ℝ) := fun z le => by
    have more := mul_le_mul_of_nonneg_left le hP'.le
    rwa [goal] at more
  have bottom : ∀ z : ℝ, (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ z → ((T.S.b.half : ℤ):ℝ) ≤ (T.S.b.P:ℝ)*z := fun z le => by
    have more := mul_le_mul_of_nonneg_left (show (1:ℝ)/2 ≤ z by linarith) hP'.le
    linarith
  have choose_ : ∀ X : ℝ, ((T.S.b.half : ℤ):ℝ) ≤ X → X ≤ ((T.S.b.P/2*T.S.b.w : ℕ):ℝ) → ∃ A ∈ T.S.halfAxes p k, ∃ v : ℝ,
      X = A.coord T.S.b.half σ v ∧ A.Holds4 T.S.b.half ((p.edge:ℝ)/65536) ((T.S.M:ℝ)/1073741824) σ v ∧ (A.kind = .near → 0 < σ) ∧ Within (A.start p.edge) v := by
    intro X botX topX
    unfold Shelf.halfAxes
    by_cases few : k < p.scaled
    · rw [decide_eq_true few]
      have kr : ((k:ℝ)+1) ≤ p.scaled := by exact_mod_cast few
      have less : σ ≤ (p.scaled:ℝ)/256 := by linarith
      have wide' : (T.S.b.half:ℝ)*1073741824 + T.S.b.half*p.scaled*4194304 + T.S.M ≤ p.edge*16384 := by exact_mod_cast wide
      have room' : (p.scaled:ℝ)*(p.edge*16384 + (T.S.b.half*1073741824 + T.S.b.half*p.scaled*4194304 + T.S.M)) ≤ 274877906944 := by exact_mod_cast room
      have he : (0:ℝ) ≤ (p.edge:ℝ)/65536 := div_nonneg (by exact_mod_cast hedge) (by norm_num)
      have hM : (0:ℝ) ≤ (T.S.M:ℝ)/1073741824 := div_nonneg (by exact_mod_cast posM) (by norm_num)
      have a2 := mul_le_mul_of_nonneg_left less hr.le
      have wideR : ((T.S.b.half : ℤ):ℝ)*(1+σ) + (T.S.M:ℝ)/1073741824 ≤ (p.edge:ℝ)/65536 := by linarith
      have inner : (p.edge:ℝ)/65536 + T.S.b.half*(1+σ) + (T.S.M:ℝ)/1073741824 ≤ (p.edge:ℝ)/65536 + T.S.b.half*(1+(p.scaled:ℝ)/256) + (T.S.M:ℝ)/1073741824 := by linarith
      have inner0 : 0 ≤ (p.edge:ℝ)/65536 + T.S.b.half*(1+σ) + (T.S.M:ℝ)/1073741824 := add_nonneg (add_nonneg he (mul_nonneg hr.le (by linarith))) hM
      have scaled0 : (0:ℝ) ≤ (p.scaled:ℝ)/256 := by positivity
      have roomR : σ*((p.edge:ℝ)/65536 + T.S.b.half*(1+σ) + (T.S.M:ℝ)/1073741824) ≤ 1 := by
        refine (mul_le_mul less inner inner0 scaled0).trans ?_
        have value : (p.scaled:ℝ)/256*((p.edge:ℝ)/65536 + T.S.b.half*(1+(p.scaled:ℝ)/256) + (T.S.M:ℝ)/1073741824) =
            ((p.scaled:ℝ)*(p.edge*16384 + (T.S.b.half*1073741824 + T.S.b.half*p.scaled*4194304 + T.S.M)))/274877906944 := by ring
        rw [value]
        exact (div_le_one (by norm_num)).mpr room'
      have mild : (p.edge:ℝ)/65536*σ + T.S.b.half*σ + T.S.b.half*σ^2/2 ≤ 1 := by
        have b1 : 0 ≤ σ*((T.S.M:ℝ)/1073741824) := mul_nonneg low hM
        have b2 : 0 ≤ (T.S.b.half:ℝ)*σ^2 := mul_nonneg hr.le (sq_nonneg σ)
        linarith
      have broad : ((T.S.b.half : ℤ):ℝ)*(1+σ/2) ≤ (p.edge:ℝ)/65536 := by
        have b1 := mul_nonneg hr.le low
        linarith
      obtain ⟨A, memA, v, hv, valid, live, start⟩ := axis_scaled (cells := T.S.b.P/2*T.S.b.w) (last := T.S.b.P/2*T.S.b.w-T.S.b.P/2) (by omega) botX
        (by rw [Nat.cast_sub cells, castHalf]; linarith) low mild broad
      exact ⟨A, memA, v, hv, valid.holds4 roomR wideR, live, start⟩
    · rw [decide_eq_false few]
      have hσ : 0 < σ := by
        have more : (1:ℝ) ≤ k := by exact_mod_cast (show 1 ≤ k by omega)
        linarith
      obtain ⟨A, memA, v, hv, valid, live, start⟩ := axis_plain (h := T.S.b.half) (edge := p.edge) (cells := T.S.b.P/2*T.S.b.w) (last := T.S.b.P/2*T.S.b.w-T.S.b.P/2) (by omega) (hr.le.trans botX) topX hσ
      obtain ⟨j, -, rfl⟩ := List.mem_map.mp (show A ∈ (List.range (T.S.b.P/2*T.S.b.w)).map (fun i : ℕ => (⟨.plain, (i:ℤ)⟩ : Axis)) from memA)
      exact ⟨_, memA, v, hv, hσ, live, start⟩
  obtain ⟨A, memA, vx, hx, holdX, liveX, startX⟩ := choose_ _ (bottom _ x0) (top _ left)
  obtain ⟨D, memD, vy, hy, holdY, liveY, startY⟩ := choose_ _ (bottom _ y0) (top _ south)
  -- its root was searched
  obtain ⟨i, place⟩ := List.mem_iff_getElem?.mp memA
  have short := (List.getElem?_eq_some_iff.mp place).1
  have bound : (T.S.halfAxes p k).length ≤ max (2*(T.S.b.P/2*T.S.b.w-T.S.b.P/2)+1) (T.S.b.P/2*T.S.b.w) := axes_length _ _ _
  have double : T.S.b.P*T.S.b.w = 2*(T.S.b.P/2*T.S.b.w) := by rw [← mul_assoc, ← even]
  have task := Shelf3.task_of_parts hR runs hk (i := i) (by omega)
  unfold Shelf3.task at task
  rw [place] at task
  have run := List.all_eq_true.mp task D memD
  have frame : Frame4 T.S ((p.edge:ℝ)/65536) A D tile σ vx vy := ⟨pos, sin, low, high, hx, hy, holdX, holdY⟩
  have hh : 0 ≤ T.S.b.half := by rw [halfZ]; positivity
  have hM : (0:ℝ) ≤ (T.S.M:ℝ)/1073741824 := div_nonneg (by exact_mod_cast posM) (by norm_num)
  refine T.solve_sound shape posM hedge frame ⟨holdX.valid hh hM low, liveX, ?_, ?_⟩ ⟨holdY.valid hh hM low, liveY, ?_, ?_⟩ p.fuel _ _ _ _ run (by positivity) band startX startY
  · rw [← hx]; exact wall _ x0
  · rw [← hx]
    have far := wall ((T.S.b.w:ℝ)-tile.x) (by linarith)
    push_cast
    rwa [mul_sub] at far
  · rw [← hy]; exact wall _ y0
  · rw [← hy]
    have far := wall ((T.S.b.w:ℝ)-tile.y) (by linarith)
    push_cast
    rwa [mul_sub] at far

/-! ### The symmetries and the mass -/

/-- The row of the table seen from above: the line `P k - i`, the shifted row `over i`. -/
def Shelf3.above (T : Shelf3) (i : ℕ) : ℕ := if i < T.S.b.P*T.S.b.w+1 then T.S.b.P*T.S.b.w-i else T.S.b.P*T.S.b.w+1+T.over (i-(T.S.b.P*T.S.b.w+1))

/-- The mirror image of a row of the table: a line is its own, the shifted row `i` has `mirror i`. -/
def Shelf3.beside (T : Shelf3) (i : ℕ) : ℕ := if i < T.S.b.P*T.S.b.w+1 then i else T.S.b.P*T.S.b.w+1+T.mirror (i-(T.S.b.P*T.S.b.w+1))

theorem BendR.neg_over (x : BendR) (k P : ℝ) : x.neg.e/P = -(x.e/P) ∧ x.neg.far k/P = -(x.far k/P) ∧ x.neg.high k/P = -(x.high k/P) :=
  ⟨neg_div _ _, by rw [x.far_neg, neg_div], by rw [x.high_neg, neg_div]⟩

theorem BendR.zero_over (k P : ℝ) : (⟨0, 0, 0⟩ : BendR).e/P = 0 ∧ (⟨0, 0, 0⟩ : BendR).far k/P = 0 ∧ (⟨0, 0, 0⟩ : BendR).high k/P = 0 := by unfold BendR.far BendR.high; simp

theorem BendR.zero_neg : (⟨0, 0, 0⟩ : BendR).neg = ⟨0, 0, 0⟩ := by unfold BendR.neg; simp

theorem Shelf3.twisted (T : Shelf3) (shape : T.shape = true) (ok : T.even = true) : T.table.Twisted T.S.b.w T.above T.beside := by
  obtain ⟨equal, rest⟩ := Bool.and_eq_true_iff.mp ok
  obtain ⟨lines, rows_⟩ := Bool.and_eq_true_iff.mp rest
  have same_ : T.S.b.w = T.S.b.B := of_decide_eq_true equal
  have shapeS : T.S.shape = true := (Bool.and_eq_true_iff.mp shape).1
  have ray2 : 2 ≤ T.ray := of_decide_eq_true (Bool.and_eq_true_iff.mp shape).2
  have hk : (1:ℝ) < ((T.ray:ℤ):ℝ) := by exact_mod_cast (show (1:ℤ) < T.ray by omega)
  obtain ⟨-, half1, wide2, -, -, cV, -, cH, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shapeS).1).1
  have cH' : T.S.b.H.count = T.S.b.P*T.S.b.w+1 := by rw [cH, same_]
  have hP : (T.S.b.P:ℝ) ≠ 0 := by
    have : 0 < T.S.b.P := by omega
    exact_mod_cast this.ne'
  have first : ∀ i < T.S.b.P*T.S.b.w+1, ∀ t < T.S.b.P*T.S.b.w, T.S.b.V.mass i t = T.S.b.H.mass i t ∧ T.S.b.H.mass (T.S.b.P*T.S.b.w-i) t = T.S.b.H.mass i t ∧
      T.S.b.H.mass i (T.S.b.P*T.S.b.w-1-t) = T.S.b.H.mass i t := fun i hi t ht =>
    of_decide_eq_true (List.all_eq_true.mp (List.all_eq_true.mp lines i (List.mem_range.mpr hi)) t (List.mem_range.mpr ht))
  have second : ∀ i < T.S.R.count, ((T.mirror i < T.S.R.count ∧ T.mirror (T.mirror i) = i) ∧ (T.over i < T.S.R.count ∧ T.over (T.over i) = i)) ∧
      ((T.S.height (T.mirror i) = T.S.height i ∧ T.bend (T.mirror i) = T.dneb i ∧ T.dneb (T.mirror i) = T.bend i) ∧
        (T.S.height (T.over i) = ((T.S.b.P*T.S.b.w : ℕ):ℤ) - T.S.height i ∧ T.bend (T.over i) = (T.dneb i).times (-1) ∧ T.dneb (T.over i) = (T.bend i).times (-1))) ∧
      ∀ t < T.S.b.P*T.S.b.w, T.S.R.mass (T.over i) t = T.S.R.mass i t ∧ T.S.R.mass (T.mirror i) (T.S.b.P*T.S.b.w-1-t) = T.S.R.mass i t := fun i hi => by
    have here := List.all_eq_true.mp rows_ i (List.mem_range.mpr hi)
    unfold Shelf3.evenRow at here
    obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp here
    obtain ⟨two, three⟩ := Bool.and_eq_true_iff.mp two
    exact ⟨of_decide_eq_true one, of_decide_eq_true two, fun t ht => of_decide_eq_true (List.all_eq_true.mp three t (List.mem_range.mpr ht))⟩
  -- one description of all rows, the lines with the shift 0
  let Z : ℕ → ℝ := join T.S.b.H.count (fun i : ℕ => (i:ℝ)/(T.S.b.P:ℝ)) (fun i : ℕ => (T.S.height i:ℝ)/(T.S.b.P:ℝ))
  let X : ℕ → BendR := join T.S.b.H.count (fun _ : ℕ => (⟨0, 0, 0⟩ : BendR)) T.off
  let Y : ℕ → BendR := join T.S.b.H.count (fun _ : ℕ => (⟨0, 0, 0⟩ : BendR)) T.ffo
  have sort : ∀ i < T.table.n, (i < T.S.b.H.count ∧ T.above i < T.S.b.H.count ∧ T.above i = T.S.b.P*T.S.b.w-i ∧ T.beside i = i) ∨
      ∃ j < T.S.R.count, i = T.S.b.H.count+j ∧ T.above i = T.S.b.H.count+T.over j ∧ T.beside i = T.S.b.H.count+T.mirror j := by
    intro i hi
    have hi' : i < T.S.b.H.count + T.S.R.count := hi
    by_cases line : i < T.S.b.P*T.S.b.w+1
    · have eq : T.above i = T.S.b.P*T.S.b.w-i := if_pos line
      exact Or.inl ⟨by omega, by omega, eq, if_pos line⟩
    · refine Or.inr ⟨i-(T.S.b.P*T.S.b.w+1), by omega, by omega, ?_, ?_⟩
      · rw [cH']; exact if_neg line
      · rw [cH']; exact if_neg line
  have back : ∀ i < T.table.n, T.above i < T.table.n ∧ T.above (T.above i) = i := by
    intro i hi
    show T.above i < T.S.b.H.count + T.S.R.count ∧ _
    rcases sort i hi with ⟨line, less, eq, -⟩ | ⟨j, hj, eq, eq', -⟩
    · refine ⟨by omega, ?_⟩
      have again : T.above (T.above i) = T.S.b.P*T.S.b.w-T.above i := if_pos (by omega)
      rw [again, eq]; omega
    · obtain ⟨⟨-, less, twice⟩, -⟩ := second j hj
      refine ⟨by omega, ?_⟩
      have again : T.above (T.above i) = T.S.b.P*T.S.b.w+1+T.over (T.above i-(T.S.b.P*T.S.b.w+1)) := if_neg (by omega)
      rw [again, show T.above i-(T.S.b.P*T.S.b.w+1) = T.over j by omega, twice]; omega
  have turn : ∀ i < T.table.n, T.beside i < T.table.n ∧ T.beside (T.beside i) = i := by
    intro i hi
    show T.beside i < T.S.b.H.count + T.S.R.count ∧ _
    rcases sort i hi with ⟨line, -, -, eq⟩ | ⟨j, hj, eq, -, eq'⟩
    · rw [eq, eq]; exact ⟨by omega, rfl⟩
    · obtain ⟨⟨⟨less, twice⟩, -⟩, -⟩ := second j hj
      refine ⟨by omega, ?_⟩
      have again : T.beside (T.beside i) = T.S.b.P*T.S.b.w+1+T.mirror (T.beside i-(T.S.b.P*T.S.b.w+1)) := if_neg (by omega)
      rw [again, show T.beside i-(T.S.b.P*T.S.b.w+1) = T.mirror j by omega, twice]; omega
  have ZL {i : ℕ} (line : i < T.S.b.H.count) : Z i = (i:ℝ)/(T.S.b.P:ℝ) := join_low _ _ line
  have XL {i : ℕ} (line : i < T.S.b.H.count) : X i = ⟨0, 0, 0⟩ := join_low _ _ line
  have YL {i : ℕ} (line : i < T.S.b.H.count) : Y i = ⟨0, 0, 0⟩ := join_low _ _ line
  have ZR (j : ℕ) : Z (T.S.b.H.count+j) = (T.S.height j:ℝ)/(T.S.b.P:ℝ) := join_high _ _ j
  have XR (j : ℕ) : X (T.S.b.H.count+j) = T.off j := join_high _ _ j
  have YR (j : ℕ) : Y (T.S.b.H.count+j) = T.ffo j := join_high _ _ j
  have far : ∀ i < T.table.n, Z (T.above i) = T.S.b.w - Z i ∧ X (T.above i) = (Y i).neg ∧ Y (T.above i) = (X i).neg := by
    intro i hi
    rcases sort i hi with ⟨line, less, eq, -⟩ | ⟨j, hj, eq, eq', -⟩
    · rw [ZL less, XL less, YL less, ZL line, XL line, YL line, BendR.zero_neg, eq]
      refine ⟨?_, rfl, rfl⟩
      rw [Nat.cast_sub (by omega), Nat.cast_mul, sub_div, mul_div_cancel_left₀ _ hP]
    · obtain ⟨-, ⟨-, e1, e2, e3⟩, -⟩ := second j hj
      rw [eq', eq, ZR, XR, YR, ZR, XR, YR]
      refine ⟨?_, ?_, ?_⟩
      · rw [e1]; push_cast; rw [sub_div, mul_div_cancel_left₀ _ hP]
      · show (T.bend (T.over j)).real = _
        rw [e2, Bend.real_minus]; rfl
      · show (T.dneb (T.over j)).real = _
        rw [e3, Bend.real_minus]; rfl
  have side : ∀ i < T.table.n, Z (T.beside i) = Z i ∧ X (T.beside i) = Y i ∧ Y (T.beside i) = X i := by
    intro i hi
    rcases sort i hi with ⟨line, -, -, eq⟩ | ⟨j, hj, eq, -, eq'⟩
    · rw [eq, XL line, YL line]; exact ⟨rfl, rfl, rfl⟩
    · obtain ⟨-, ⟨⟨e1, e2, e3⟩, -⟩, -⟩ := second j hj
      rw [eq', eq, ZR, XR, YR, ZR, XR, YR, e1]
      refine ⟨rfl, ?_, ?_⟩
      · show (T.bend (T.mirror j)).real = _
        rw [e2]; rfl
      · show (T.dneb (T.mirror j)).real = _
        rw [e3]; rfl
  have hL {i : ℕ} (line : i < T.S.b.H.count) : T.table.h i = T.S.b.H.mass i := join_low _ _ line
  have hR (j : ℕ) : T.table.h (T.S.b.H.count+j) = T.S.R.mass j := join_high _ _ j
  have twin : ∀ i < T.table.n, ∀ t < T.S.b.P*T.S.b.w, T.table.h (T.above i) t = T.table.h i t := by
    intro i hi t ht
    rcases sort i hi with ⟨line, less, eq, -⟩ | ⟨j, hj, eq, eq', -⟩
    · rw [hL less, hL line, eq]
      exact (first i (by omega) t ht).2.1
    · rw [eq', eq, hR, hR]
      exact ((second j hj).2.2 t ht).1
  have even : ∀ i < T.table.n, ∀ t < T.S.b.P*T.S.b.w, T.table.h (T.beside i) (T.S.b.P*T.S.b.w-1-t) = T.table.h i t := by
    intro i hi t ht
    rcases sort i hi with ⟨line, -, -, eq⟩ | ⟨j, hj, eq, -, eq'⟩
    · rw [eq, hL line]
      exact (first i (by omega) t ht).2.2
    · rw [eq', eq, hR, hR]
      exact ((second j hj).2.2 t ht).2
  let lineRow : ℕ → ℝ → Plane → ℝ := fun i => row ((i:ℝ)/(T.S.b.P:ℝ)) 0
  let bentRow : ℕ → ℝ → Plane → ℝ := fun i => SqPack.O1.two ((T.S.height i:ℝ)/(T.S.b.P:ℝ)) ((T.ray:ℤ):ℝ) ((T.off i).e/(T.S.b.P:ℝ)) ((T.off i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.off i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
    ((T.ffo i).e/(T.S.b.P:ℝ)) ((T.ffo i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.ffo i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
  let lineCol : ℕ → ℝ → Plane → ℝ := fun i => column ((i:ℝ)/(T.S.b.P:ℝ)) 0
  let bentCol : ℕ → ℝ → Plane → ℝ := fun i => twoColumn ((T.S.height i:ℝ)/(T.S.b.P:ℝ)) ((T.ray:ℤ):ℝ) ((T.ffo i).e/(T.S.b.P:ℝ)) ((T.ffo i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.ffo i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
    ((T.off i).e/(T.S.b.P:ℝ)) ((T.off i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.off i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
  have counts : T.S.b.V.count = T.S.b.H.count := by rw [cV, cH']
  have rowIs : T.table.row = join T.S.b.H.count lineRow bentRow := rfl
  have colIs : T.table.col = join T.S.b.H.count lineCol bentCol := by
    rw [← counts]
    rfl
  obtain ⟨z1, z2, z3⟩ := BendR.zero_over ((T.ray:ℤ):ℝ) (T.S.b.P:ℝ)
  have rows : ∀ i < T.table.n, T.table.row i = SqPack.O1.two (Z i) ((T.ray:ℤ):ℝ) ((X i).e/(T.S.b.P:ℝ)) ((X i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((X i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
      ((Y i).e/(T.S.b.P:ℝ)) ((Y i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((Y i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) := by
    intro i hi
    rcases sort i hi with ⟨line, -⟩ | ⟨j, hj, eq, -⟩
    · have a0 : T.table.row i = row ((i:ℝ)/(T.S.b.P:ℝ)) 0 := by rw [rowIs]; exact join_low lineRow bentRow line
      rw [a0, ZL line, XL line, YL line, z1, z2, z3]
      funext z
      exact (two_same hk _ 0 z).symm
    · subst eq
      rw [ZR, XR, YR, rowIs]
      exact join_high lineRow bentRow j
  have cols : ∀ i < T.table.n, T.table.col i = twoColumn (Z i) ((T.ray:ℤ):ℝ) ((Y i).e/(T.S.b.P:ℝ)) ((Y i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((Y i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
      ((X i).e/(T.S.b.P:ℝ)) ((X i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((X i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) := by
    intro i hi
    rcases sort i hi with ⟨line, -⟩ | ⟨j, hj, eq, -⟩
    · have a0 : T.table.col i = column ((i:ℝ)/(T.S.b.P:ℝ)) 0 := by rw [colIs]; exact join_low lineCol bentCol line
      rw [a0, ZL line, XL line, YL line, z1, z2, z3]
      funext z
      exact (twoColumn_same hk _ 0 z).symm
    · subst eq
      rw [ZR, XR, YR, colIs]
      exact join_high lineCol bentCol j
  have eight := Sown.ofTwo_twisted (P := T.S.b.P) (k := T.S.b.w) (one := T.S.b.one) (n := T.table.n) (m := ((T.ray:ℤ):ℝ)) hk (at_ := Z) (A₁ := fun i => (X i).e/(T.S.b.P:ℝ)) (A := fun i => (X i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
    (B := fun i => (X i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) (A₁' := fun i => (Y i).e/(T.S.b.P:ℝ)) (A' := fun i => (Y i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) (B' := fun i => (Y i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
    (h := T.table.h) (ρ := T.above) (μ := T.beside) back turn
    (fun i hi => by
      obtain ⟨f0, f1, f2⟩ := far i hi
      refine ⟨f0, ?_, ?_⟩
      · show (X (T.above i)).e/(T.S.b.P:ℝ) = _ ∧ (X (T.above i)).far _/(T.S.b.P:ℝ) = _ ∧ (X (T.above i)).high _/(T.S.b.P:ℝ) = _
        rw [f1]; exact (Y i).neg_over _ _
      · show (Y (T.above i)).e/(T.S.b.P:ℝ) = _ ∧ (Y (T.above i)).far _/(T.S.b.P:ℝ) = _ ∧ (Y (T.above i)).high _/(T.S.b.P:ℝ) = _
        rw [f2]; exact (X i).neg_over _ _)
    (fun i hi => by
      obtain ⟨f0, f1, f2⟩ := side i hi
      refine ⟨f0, ?_, ?_⟩
      · show (X (T.beside i)).e/(T.S.b.P:ℝ) = _ ∧ (X (T.beside i)).far _/(T.S.b.P:ℝ) = _ ∧ (X (T.beside i)).high _/(T.S.b.P:ℝ) = _
        rw [f1]; exact ⟨rfl, rfl, rfl⟩
      · show (Y (T.beside i)).e/(T.S.b.P:ℝ) = _ ∧ (Y (T.beside i)).far _/(T.S.b.P:ℝ) = _ ∧ (Y (T.beside i)).high _/(T.S.b.P:ℝ) = _
        rw [f2]; exact ⟨rfl, rfl, rfl⟩) twin even
  refine ⟨rfl, same_.symm, ?_, ?_, back, turn, ?_, ?_, ?_, ?_, twin, even⟩
  · show T.S.b.V.count + T.S.R.count = T.S.b.H.count + T.S.R.count
    rw [counts]
  · intro i hi t ht
    show join T.S.b.V.count T.S.b.V.mass T.S.R.mass i t = join T.S.b.H.count T.S.b.H.mass T.S.R.mass i t
    rw [counts]
    by_cases line : i < T.S.b.H.count
    · rw [join_low _ _ line, join_low _ _ line]
      exact (first i (by omega) t ht).1
    · unfold join
      rw [if_neg line, if_neg line]
  · intro i hi z v
    rw [cols i hi, cols _ (back i hi).1]
    exact eight.flipCol i hi z v
  · intro i hi z v
    rw [rows i hi, rows _ (turn i hi).1]
    exact eight.flipRow i hi z v
  · intro i hi z v
    rw [cols i hi, rows _ (turn i hi).1]
    exact eight.turnCol i hi z v
  · intro i hi z v
    rw [rows i hi, cols _ (back i hi).1]
    exact eight.turnRow i hi z v

/-- **The tests and the parts of the search give `s(k² - d) = k`.** -/
theorem Shelf3.optimal (T : Shelf3) (p : Plan) {d R : ℕ} (few : d < T.S.b.w*T.S.b.w) (ready : T.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, T.part p R r = true) :
    IsOptimal (T.S.b.w*T.S.b.w-d) T.S.b.w := by
  obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp ready
  obtain ⟨shape, even⟩ := Bool.and_eq_true_iff.mp one
  obtain ⟨light, fits⟩ := Bool.and_eq_true_iff.mp two
  have shapeS : T.S.shape = true := (Bool.and_eq_true_iff.mp shape).1
  have same : T.S.b.w = T.S.b.B := of_decide_eq_true (Bool.and_eq_true_iff.mp even).1
  obtain ⟨e, half1, wide2, tall2, onePos, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shapeS).1).1
  have hP : 0 < T.S.b.P := by omega
  exact T.table.optimal_of_twisted hP onePos few (T.twisted shape even) (T.corner p shape same fits hR runs) (T.S.light_spec light)

/-! ### The search split by single roots -/

theorem Shelf3.single_of_parts {T : Shelf3} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, T.partQ p R r = true) {k i j : ℕ} (hk : k < 256) (hi : i < T.S.b.P*T.S.b.w+1)
    (hj : j < T.S.b.P*T.S.b.w+1) : T.single p k i j = true := by
  have run := runs (((k*(T.S.b.P*T.S.b.w+1)+i)*(T.S.b.P*T.S.b.w+1)+j)%R) (Nat.mod_lt _ hR)
  unfold Shelf3.partQ at run
  generalize T.S.b.P*T.S.b.w+1 = W at run hi hj
  have posW : 0 < W := by omega
  have one : ((k*W+i)*W+j)/W = k*W+i := by rw [Nat.add_comm, Nat.add_mul_div_right _ _ posW, Nat.div_eq_of_lt hj, Nat.zero_add]
  have two : ((k*W+i)*W+j)%W = j := by rw [Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hj]
  have three : (k*W+i)/W = k := by rw [Nat.add_comm, Nat.add_mul_div_right _ _ posW, Nat.div_eq_of_lt hi, Nat.zero_add]
  have four : (k*W+i)%W = i := by rw [Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hi]
  have room : (k*W+i)*W+j ≤ 256*(W*W) := by
    have below : k*W+i+1 ≤ 256*W := by
      have more : (k+1)*W ≤ 256*W := Nat.mul_le_mul_right _ hk
      have same : (k+1)*W = k*W+W := by ring
      omega
    have more : (k*W+i+1)*W ≤ 256*W*W := Nat.mul_le_mul_right _ below
    have same : (k*W+i+1)*W = (k*W+i)*W+W := by ring
    rw [← Nat.mul_assoc]
    omega
  have here := List.all_eq_true.mp run (((k*W+i)*W+j)/R) (List.mem_range.mpr (Nat.lt_succ_of_le (Nat.div_le_div_right room)))
  rw [Nat.div_add_mod', one, two, three, four] at here
  rcases Bool.or_eq_true_iff.mp here with bad | good
  · exact absurd (of_decide_eq_true bad) (by omega)
  · exact good

/-- **The tests and the parts of the search, split by single roots, give `s(k² - d) = k`.** -/
theorem Shelf3.optimalQ (T : Shelf3) (p : Plan) {d R : ℕ} (few : d < T.S.b.w*T.S.b.w) (ready : T.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, T.partQ p R r = true) :
    IsOptimal (T.S.b.w*T.S.b.w-d) T.S.b.w := by
  have shape : T.S.shape = true := (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp ready).1).1).1
  obtain ⟨-, half, wide, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shape).1).1
  refine T.optimal p few ready (R := 1) Nat.one_pos fun r hr => ?_
  obtain rfl : r = 0 := by omega
  unfold Shelf3.part
  refine List.all_eq_true.mpr fun q _ => ?_
  rw [Nat.mul_one, Nat.add_zero]
  rcases Nat.lt_or_ge (q/(T.S.b.P*T.S.b.w+1)) 256 with low | high
  · refine Bool.or_eq_true_iff.mpr (Or.inr ?_)
    unfold Shelf3.task
    split
    · rfl
    · next A place =>
      refine List.all_eq_true.mpr fun D memD => ?_
      obtain ⟨j, placeD⟩ := List.mem_iff_getElem?.mp memD
      have short := (List.getElem?_eq_some_iff.mp placeD).1
      have run := Shelf3.single_of_parts hR runs low (i := q%(T.S.b.P*T.S.b.w+1)) (j := j) (Nat.mod_lt _ (Nat.succ_pos _)) (short.trans (T.S.halfAxes_short p _ half wide))
      unfold Shelf3.single at run
      rw [place] at run
      dsimp only at run
      rw [placeD] at run
      exact run
  · exact Bool.or_eq_true_iff.mpr (Or.inl (decide_eq_true high))

#print axioms Shelf3.solve_sound
#print axioms Shelf3.corner
#print axioms Shelf3.twisted
#print axioms Shelf3.optimalQ

end SqPack.O1.Tangent
