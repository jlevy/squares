import SqPack.O1.SelectorSound
import SqPack.O1.SelectorFold
import SqPack.O1.TanCover

/-!
# All places: the search, the roots, and the theorem for boards with shifted rows

`TanCover` for a `Shelf` (lines and shifted rows) on a square, over one quarter of the centres.

* `Shelf.solve_sound` : a finished search pays every unit square of its root;
* `Shelf.corner`      : if all parts answer `true`, every tile with its centre in the lower left quarter and an angle from 0 to 45 degrees is paid;
* `Shelf.optimal`     : **the tests and the parts give `s(k² - d) = k`.**

The tests and the parts are programs on whole numbers (`SelectorCore`); nothing is assumed and no board is given here.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

theorem Axis.Valid.holds4 {A : Axis} {h : ℤ} {E M s v : ℝ} (valid : A.Valid h E s v) (room : s*(E + h*(1+s) + M) ≤ 1) (wide : h*(1+s) + M ≤ E) : A.Holds4 h E M s v := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · exact valid
  · exact ⟨valid.1, room⟩
  · exact ⟨valid.1, valid.2.1, wide⟩

/-! ### The search -/

theorem Shelf.solve_sound (S : Shelf) (shape : S.shape = true) (posM : 0 ≤ S.M) {edge : ℤ} (hedge : 0 ≤ edge) {A D : Axis} {tile : USq} {σ vx vy : ℝ}
    (frame : Frame4 S ((edge:ℝ)/65536) A D tile σ vx vy) (holdX : A.Holds S.b.half edge ((S.b.P*S.b.w : ℕ):ℤ) (1/Real.cos tile.angle) σ vx)
    (holdY : D.Holds S.b.half edge ((S.b.P*S.b.w : ℕ):ℤ) (1/Real.cos tile.angle) σ vy) :
    ∀ (fuel : ℕ) (m0 m1 : ℤ) (x y : ℤ × ℤ), S.solve edge A D fuel m0 m1 x y = true → 0 ≤ m0 → ((m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (m1:ℝ)/268435456) →
      Within x vx → Within y vy → S.table.Paid tile := by
  have hh : 0 ≤ S.b.half := by unfold Board.half; positivity
  have hκ : 0 < 1/Real.cos tile.angle := div_pos one_pos frame.pos
  have sq := root_facts frame.pos (Real.sin_sq_add_cos_sq tile.angle) frame.sin
  intro fuel
  induction fuel with
  | zero =>
    intro m0 m1 x y run
    rw [Shelf.solve] at run
    exact absurd run Bool.false_ne_true
  | succ fuel ih =>
    intro m0 m1 x y run h0 hs hx hy
    have ux := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdX hx
    have uy := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdY hy
    have m1' : 0 ≤ m1 := by
      have low : (0:ℝ) ≤ (m0:ℝ)/268435456 := div_nonneg (by exact_mod_cast h0) (by norm_num)
      have cast : (0:ℝ) ≤ m1 := by linarith [hs.1, hs.2]
      exact_mod_cast cast
    rw [Shelf.solve] at run
    try dsimp only at run
    generalize A.cut S.b.half edge ((S.b.P*S.b.w : ℕ):ℤ) m0 m1 x = u at run ux
    generalize D.cut S.b.half edge ((S.b.P*S.b.w : ℕ):ℤ) m0 m1 y = v at run uy
    by_cases empty : u.2 < u.1 ∨ v.2 < v.1
    · exfalso
      rcases empty with e | e
      · have cast : ((u.2 : ℤ):ℝ) < u.1 := by exact_mod_cast e
        linarith [ux.1, ux.2]
      · have cast : ((v.2 : ℤ):ℝ) < v.1 := by exact_mod_cast e
        linarith [uy.1, uy.2]
    · rw [if_neg empty] at run
      by_cases good : S.bound (turnOf m0 m1) (midC m0 m1) A D u.1 u.2 v.1 v.2 = true
      · exact S.bound_sound shape good frame hs ux uy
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

theorem Shelf.task_of_parts {S : Shelf} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, S.part p R r = true) {k i : ℕ} (hk : k < 256) (hi : i < S.b.P*S.b.w+1) :
    S.task p k i = true := by
  have run := runs ((k*(S.b.P*S.b.w+1)+i)%R) (Nat.mod_lt _ hR)
  unfold Shelf.part at run
  generalize S.b.P*S.b.w+1 = W at run hi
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
theorem Shelf.corner (S : Shelf) (p : Plan) {R : ℕ} (shape : S.shape = true) (same : S.b.w = S.b.B) (fits : S.fits p = true) (hR : 0 < R) (runs : ∀ r < R, S.part p R r = true) :
    S.table.Corner S.b.w := by
  obtain ⟨some, hedge, wide, room⟩ := of_decide_eq_true fits
  have posM : 0 ≤ S.M := (of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shape).2).2).2.2
  obtain ⟨even, half1, wide2, tall2, onePos, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shape).1).1
  have hP : 0 < S.b.P := by omega
  have halfZ : S.b.half = ((S.b.P/2 : ℕ):ℤ) := rfl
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
  have half : 2*((S.b.half : ℤ):ℝ) = S.b.P := by
    have cast : ((2*(S.b.P/2) : ℕ):ℝ) = ((S.b.P : ℕ):ℝ) := by rw [← even]
    rw [halfZ]
    push_cast at cast ⊢
    exact cast
  have hP' : (0:ℝ) < S.b.P := by exact_mod_cast hP
  have hr : (0:ℝ) < S.b.half := by linarith
  have wall : ∀ z : ℝ, (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ z → ((S.b.half : ℤ):ℝ)*(1+σ) ≤ 1/Real.cos tile.angle*((S.b.P:ℝ)*z) := by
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
  have cells : S.b.P/2 ≤ S.b.P/2*S.b.w := Nat.le_mul_of_pos_right _ (by omega)
  have cells2 : S.b.P/2*2 ≤ S.b.P/2*S.b.w := Nat.mul_le_mul_left _ wide2
  have castHalf : ((S.b.P/2 : ℕ):ℝ) = ((S.b.half : ℤ):ℝ) := by rw [halfZ, Int.cast_natCast]
  have goal : (S.b.P:ℝ)*((S.b.w:ℝ)/2) = ((S.b.P/2*S.b.w : ℕ):ℝ) := by rw [Nat.cast_mul, castHalf, ← half]; ring
  have top : ∀ z : ℝ, z ≤ (S.b.w:ℝ)/2 → (S.b.P:ℝ)*z ≤ ((S.b.P/2*S.b.w : ℕ):ℝ) := fun z le => by
    have more := mul_le_mul_of_nonneg_left le hP'.le
    rwa [goal] at more
  have bottom : ∀ z : ℝ, (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ z → ((S.b.half : ℤ):ℝ) ≤ (S.b.P:ℝ)*z := fun z le => by
    have more := mul_le_mul_of_nonneg_left (show (1:ℝ)/2 ≤ z by linarith) hP'.le
    linarith
  have choose_ : ∀ X : ℝ, ((S.b.half : ℤ):ℝ) ≤ X → X ≤ ((S.b.P/2*S.b.w : ℕ):ℝ) → ∃ A ∈ S.halfAxes p k, ∃ v : ℝ,
      X = A.coord S.b.half σ v ∧ A.Holds4 S.b.half ((p.edge:ℝ)/65536) ((S.M:ℝ)/1073741824) σ v ∧ (A.kind = .near → 0 < σ) ∧ Within (A.start p.edge) v := by
    intro X botX topX
    unfold Shelf.halfAxes
    by_cases few : k < p.scaled
    · rw [decide_eq_true few]
      have kr : ((k:ℝ)+1) ≤ p.scaled := by exact_mod_cast few
      have less : σ ≤ (p.scaled:ℝ)/256 := by linarith
      have wide' : (S.b.half:ℝ)*1073741824 + S.b.half*p.scaled*4194304 + S.M ≤ p.edge*16384 := by exact_mod_cast wide
      have room' : (p.scaled:ℝ)*(p.edge*16384 + (S.b.half*1073741824 + S.b.half*p.scaled*4194304 + S.M)) ≤ 274877906944 := by exact_mod_cast room
      have he : (0:ℝ) ≤ (p.edge:ℝ)/65536 := div_nonneg (by exact_mod_cast hedge) (by norm_num)
      have hM : (0:ℝ) ≤ (S.M:ℝ)/1073741824 := div_nonneg (by exact_mod_cast posM) (by norm_num)
      have a2 := mul_le_mul_of_nonneg_left less hr.le
      have wideR : ((S.b.half : ℤ):ℝ)*(1+σ) + (S.M:ℝ)/1073741824 ≤ (p.edge:ℝ)/65536 := by linarith
      have inner : (p.edge:ℝ)/65536 + S.b.half*(1+σ) + (S.M:ℝ)/1073741824 ≤ (p.edge:ℝ)/65536 + S.b.half*(1+(p.scaled:ℝ)/256) + (S.M:ℝ)/1073741824 := by linarith
      have inner0 : 0 ≤ (p.edge:ℝ)/65536 + S.b.half*(1+σ) + (S.M:ℝ)/1073741824 := add_nonneg (add_nonneg he (mul_nonneg hr.le (by linarith))) hM
      have scaled0 : (0:ℝ) ≤ (p.scaled:ℝ)/256 := by positivity
      have roomR : σ*((p.edge:ℝ)/65536 + S.b.half*(1+σ) + (S.M:ℝ)/1073741824) ≤ 1 := by
        refine (mul_le_mul less inner inner0 scaled0).trans ?_
        have value : (p.scaled:ℝ)/256*((p.edge:ℝ)/65536 + S.b.half*(1+(p.scaled:ℝ)/256) + (S.M:ℝ)/1073741824) =
            ((p.scaled:ℝ)*(p.edge*16384 + (S.b.half*1073741824 + S.b.half*p.scaled*4194304 + S.M)))/274877906944 := by ring
        rw [value]
        exact (div_le_one (by norm_num)).mpr room'
      have mild : (p.edge:ℝ)/65536*σ + S.b.half*σ + S.b.half*σ^2/2 ≤ 1 := by
        have b1 : 0 ≤ σ*((S.M:ℝ)/1073741824) := mul_nonneg low hM
        have b2 : 0 ≤ (S.b.half:ℝ)*σ^2 := mul_nonneg hr.le (sq_nonneg σ)
        linarith
      have broad : ((S.b.half : ℤ):ℝ)*(1+σ/2) ≤ (p.edge:ℝ)/65536 := by
        have b1 := mul_nonneg hr.le low
        linarith
      obtain ⟨A, memA, v, hv, valid, live, start⟩ := axis_scaled (cells := S.b.P/2*S.b.w) (last := S.b.P/2*S.b.w-S.b.P/2) (by omega) botX
        (by rw [Nat.cast_sub cells, castHalf]; linarith) low mild broad
      exact ⟨A, memA, v, hv, valid.holds4 roomR wideR, live, start⟩
    · rw [decide_eq_false few]
      have hσ : 0 < σ := by
        have more : (1:ℝ) ≤ k := by exact_mod_cast (show 1 ≤ k by omega)
        linarith
      obtain ⟨A, memA, v, hv, valid, live, start⟩ := axis_plain (h := S.b.half) (edge := p.edge) (cells := S.b.P/2*S.b.w) (last := S.b.P/2*S.b.w-S.b.P/2) (by omega) (hr.le.trans botX) topX hσ
      obtain ⟨j, -, rfl⟩ := List.mem_map.mp (show A ∈ (List.range (S.b.P/2*S.b.w)).map (fun i : ℕ => (⟨.plain, (i:ℤ)⟩ : Axis)) from memA)
      exact ⟨_, memA, v, hv, hσ, live, start⟩
  obtain ⟨A, memA, vx, hx, holdX, liveX, startX⟩ := choose_ _ (bottom _ x0) (top _ left)
  obtain ⟨D, memD, vy, hy, holdY, liveY, startY⟩ := choose_ _ (bottom _ y0) (top _ south)
  -- its root was searched
  obtain ⟨i, place⟩ := List.mem_iff_getElem?.mp memA
  have short := (List.getElem?_eq_some_iff.mp place).1
  have bound : (S.halfAxes p k).length ≤ max (2*(S.b.P/2*S.b.w-S.b.P/2)+1) (S.b.P/2*S.b.w) := axes_length _ _ _
  have double : S.b.P*S.b.w = 2*(S.b.P/2*S.b.w) := by rw [← mul_assoc, ← even]
  have task := Shelf.task_of_parts hR runs hk (i := i) (by omega)
  unfold Shelf.task at task
  rw [place] at task
  have run := List.all_eq_true.mp task D memD
  have frame : Frame4 S ((p.edge:ℝ)/65536) A D tile σ vx vy := ⟨pos, sin, low, high, hx, hy, holdX, holdY⟩
  have hh : 0 ≤ S.b.half := by rw [halfZ]; positivity
  have hM : (0:ℝ) ≤ (S.M:ℝ)/1073741824 := div_nonneg (by exact_mod_cast posM) (by norm_num)
  refine S.solve_sound shape posM hedge frame ⟨holdX.valid hh hM low, liveX, ?_, ?_⟩ ⟨holdY.valid hh hM low, liveY, ?_, ?_⟩ p.fuel _ _ _ _ run (by positivity) band startX startY
  · rw [← hx]; exact wall _ x0
  · rw [← hx]
    have far := wall ((S.b.w:ℝ)-tile.x) (by linarith)
    push_cast
    rwa [mul_sub] at far
  · rw [← hy]; exact wall _ y0
  · rw [← hy]
    have far := wall ((S.b.w:ℝ)-tile.y) (by linarith)
    push_cast
    rwa [mul_sub] at far

/-! ### The symmetries and the mass -/

/-- The row seen from above: the line `P k - i`, the shifted row `count - 1 - i`. -/
def Shelf.mirror (S : Shelf) (i : ℕ) : ℕ := if i < S.b.P*S.b.w+1 then S.b.P*S.b.w-i else S.b.P*S.b.w+1+(S.R.count-1-(i-(S.b.P*S.b.w+1)))

theorem Shelf.square (S : Shelf) (shape : S.shape = true) (ok : S.even = true) : S.table.Square S.b.w S.mirror := by
  obtain ⟨equal, rest⟩ := Bool.and_eq_true_iff.mp ok
  obtain ⟨lines, rows⟩ := Bool.and_eq_true_iff.mp rest
  have same : S.b.w = S.b.B := of_decide_eq_true equal
  obtain ⟨even, half1, wide2, tall2, onePos, cV, tV, cH, tH⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shape).1).1
  have cH' : S.b.H.count = S.b.P*S.b.w+1 := by rw [cH, same]
  have hP : (S.b.P:ℝ) ≠ 0 := by
    have : 0 < S.b.P := by omega
    exact_mod_cast this.ne'
  have first : ∀ i < S.b.P*S.b.w+1, ∀ t < S.b.P*S.b.w, S.b.V.mass i t = S.b.H.mass i t ∧ S.b.H.mass (S.b.P*S.b.w-i) t = S.b.H.mass i t ∧
      S.b.H.mass i (S.b.P*S.b.w-1-t) = S.b.H.mass i t := fun i hi t ht =>
    of_decide_eq_true (List.all_eq_true.mp (List.all_eq_true.mp lines i (List.mem_range.mpr hi)) t (List.mem_range.mpr ht))
  have second : ∀ i < S.R.count, (S.height (S.R.count-1-i) = ((S.b.P*S.b.w : ℕ):ℤ) - S.height i ∧ S.shift (S.R.count-1-i) = -S.shift i) ∧
      ∀ t < S.b.P*S.b.w, S.R.mass (S.R.count-1-i) t = S.R.mass i t ∧ S.R.mass i (S.b.P*S.b.w-1-t) = S.R.mass i t := fun i hi => by
    obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp (List.all_eq_true.mp rows i (List.mem_range.mpr hi))
    exact ⟨of_decide_eq_true one, fun t ht => of_decide_eq_true (List.all_eq_true.mp two t (List.mem_range.mpr ht))⟩
  -- a row of the table is a line or a shifted row
  have sort : ∀ i < S.table.n, (i < S.b.P*S.b.w+1 ∧ S.mirror i = S.b.P*S.b.w-i) ∨ ∃ j < S.R.count, i = S.b.P*S.b.w+1+j ∧ S.mirror i = S.b.P*S.b.w+1+(S.R.count-1-j) := by
    intro i hi
    have hi' : i < S.b.H.count + S.R.count := hi
    by_cases line : i < S.b.P*S.b.w+1
    · exact Or.inl ⟨line, if_pos line⟩
    · refine Or.inr ⟨i-(S.b.P*S.b.w+1), by omega, by omega, if_neg line⟩
  have hatL : ∀ i < S.b.P*S.b.w+1, S.table.hat i = (i:ℝ)/S.b.P ∧ S.table.hs i = 0 ∧ S.table.h i = S.b.H.mass i := by
    intro i hi
    have hi' : i < S.b.H.count := by omega
    refine ⟨?_, ?_, join_low _ _ hi'⟩
    · show join S.b.H.count (fun i : ℕ => (i:ℝ)/S.b.P) (fun i : ℕ => (S.height i : ℝ)/S.b.P) i = (i:ℝ)/S.b.P
      exact join_low (fun i : ℕ => (i:ℝ)/S.b.P) (fun i : ℕ => (S.height i : ℝ)/S.b.P) hi'
    · show join S.b.H.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (S.shift i : ℝ)/1073741824/S.b.P) i = 0
      exact join_low (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (S.shift i : ℝ)/1073741824/S.b.P) hi'
  have hatR : ∀ j, S.table.hat (S.b.P*S.b.w+1+j) = (S.height j:ℝ)/S.b.P ∧ S.table.hs (S.b.P*S.b.w+1+j) = (S.shift j:ℝ)/1073741824/S.b.P ∧
      S.table.h (S.b.P*S.b.w+1+j) = S.R.mass j := by
    intro j
    rw [← cH']
    refine ⟨?_, ?_, join_high _ _ j⟩
    · show join S.b.H.count (fun i : ℕ => (i:ℝ)/S.b.P) (fun i : ℕ => (S.height i : ℝ)/S.b.P) (S.b.H.count+j) = (S.height j:ℝ)/S.b.P
      exact join_high (fun i : ℕ => (i:ℝ)/S.b.P) (fun i : ℕ => (S.height i : ℝ)/S.b.P) j
    · show join S.b.H.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (S.shift i : ℝ)/1073741824/S.b.P) (S.b.H.count+j) = (S.shift j:ℝ)/1073741824/S.b.P
      exact join_high (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (S.shift i : ℝ)/1073741824/S.b.P) j
  refine ⟨rfl, same.symm, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · show S.b.V.count + S.R.count = S.b.H.count + S.R.count
    rw [cV, cH']
  · intro i _
    have equalCount : S.b.V.count = S.b.H.count := by rw [cV, cH']
    show join S.b.V.count (fun i : ℕ => (i:ℝ)/S.b.P) (fun i : ℕ => (S.height i : ℝ)/S.b.P) i = join S.b.H.count (fun i : ℕ => (i:ℝ)/S.b.P) (fun i : ℕ => (S.height i : ℝ)/S.b.P) i ∧
      join S.b.V.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (S.shift i : ℝ)/1073741824/S.b.P) i = join S.b.H.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (S.shift i : ℝ)/1073741824/S.b.P) i
    rw [equalCount]
    exact ⟨rfl, rfl⟩
  · intro i hi t ht
    show join S.b.V.count S.b.V.mass S.R.mass i t = join S.b.H.count S.b.H.mass S.R.mass i t
    rw [cV, cH']
    by_cases line : i < S.b.P*S.b.w+1
    · rw [join_low _ _ line, join_low _ _ line]
      exact (first i line t ht).1
    · unfold join
      rw [if_neg line, if_neg line]
  · intro i hi
    have hi' : i < S.b.H.count + S.R.count := hi
    show S.mirror i < S.b.H.count + S.R.count ∧ S.mirror (S.mirror i) = i
    rcases sort i hi with ⟨line, eq⟩ | ⟨j, hj, eq, eq'⟩
    · rw [eq]
      refine ⟨by omega, ?_⟩
      unfold Shelf.mirror
      rw [if_pos (by omega)]
      omega
    · rw [eq']
      refine ⟨by omega, ?_⟩
      unfold Shelf.mirror
      rw [if_neg (by omega)]
      omega
  · intro i hi
    rcases sort i hi with ⟨line, eq⟩ | ⟨j, hj, eq, eq'⟩
    · rw [eq, (hatL _ (by omega)).1, (hatL _ (by omega)).2.1, (hatL i line).1, (hatL i line).2.1]
      refine ⟨?_, by ring⟩
      rw [Nat.cast_sub (by omega), Nat.cast_mul, sub_div, mul_div_cancel_left₀ _ hP]
    · rw [eq', eq, (hatR _).1, (hatR _).2.1, (hatR j).1, (hatR j).2.1, (second j hj).1.1, (second j hj).1.2]
      refine ⟨?_, by push_cast; ring⟩
      push_cast
      rw [sub_div, mul_div_cancel_left₀ _ hP]
  · intro i hi t ht
    rcases sort i hi with ⟨line, eq⟩ | ⟨j, hj, eq, eq'⟩
    · rw [eq, (hatL _ (by omega)).2.2, (hatL i line).2.2]
      exact (first i line t ht).2.1
    · rw [eq', eq, (hatR _).2.2, (hatR j).2.2]
      exact ((second j hj).2 t ht).1
  · intro i hi t ht
    rcases sort i hi with ⟨line, _⟩ | ⟨j, hj, eq, _⟩
    · rw [(hatL i line).2.2]
      exact (first i line t ht).2.2
    · rw [eq, (hatR j).2.2]
      exact ((second j hj).2 t ht).2

theorem Shelf.light_spec (S : Shelf) {d : ℕ} (ok : S.light d = true) :
    ∑ i ∈ Finset.range S.table.m, ∑ t ∈ Finset.range (S.table.P*S.table.B), S.table.v i t + ∑ j ∈ Finset.range S.table.n, ∑ t ∈ Finset.range (S.table.P*S.table.w), S.table.h j t <
      (S.b.w*S.b.w-d) * S.table.one := by
  have less := of_decide_eq_true ok
  simp only [total_eq] at less
  have two {N M : ℕ} {f g : ℕ → ℕ → ℕ} (T : ℕ) : ∑ i ∈ Finset.range (N+M), ∑ t ∈ Finset.range T, join N f g i t =
      ∑ i ∈ Finset.range N, ∑ t ∈ Finset.range T, f i t + ∑ i ∈ Finset.range M, ∑ t ∈ Finset.range T, g i t := by
    rw [Finset.sum_range_add]
    refine congrArg₂ (· + ·) (Finset.sum_congr rfl fun i mem => ?_) (Finset.sum_congr rfl fun i _ => ?_)
    · rw [join_low _ _ (Finset.mem_range.mp mem)]
    · rw [join_high]
  show ∑ i ∈ Finset.range (S.b.V.count + S.R.count), ∑ t ∈ Finset.range (S.b.P*S.b.B), join S.b.V.count S.b.V.mass S.R.mass i t +
    ∑ j ∈ Finset.range (S.b.H.count + S.R.count), ∑ t ∈ Finset.range (S.b.P*S.b.w), join S.b.H.count S.b.H.mass S.R.mass j t < (S.b.w*S.b.w-d) * S.b.one
  rw [two, two]
  exact less

/-- **The tests and the parts of the search give `s(k² - d) = k`.** -/
theorem Shelf.optimal (S : Shelf) (p : Plan) {d R : ℕ} (few : d < S.b.w*S.b.w) (ready : S.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, S.part p R r = true) :
    IsOptimal (S.b.w*S.b.w-d) S.b.w := by
  obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp ready
  obtain ⟨shape, even⟩ := Bool.and_eq_true_iff.mp one
  obtain ⟨light, fits⟩ := Bool.and_eq_true_iff.mp two
  have same : S.b.w = S.b.B := of_decide_eq_true (Bool.and_eq_true_iff.mp even).1
  obtain ⟨e, half1, wide2, tall2, onePos, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shape).1).1
  have hP : 0 < S.b.P := by omega
  exact S.table.optimal_of_corner hP onePos few (S.square shape even) (S.corner p shape same fits hR runs) (S.light_spec light)

#print axioms Shelf.solve_sound
#print axioms Shelf.corner
#print axioms Shelf.square
#print axioms Shelf.optimal

end SqPack.O1.Tangent
