import SqPack.O1.SelectorRaySound
import SqPack.O1.SelectorRoots

/-!
# All places: the theorem for boards whose rows carry a second ray

`SelectorCover` and `SelectorRoots` for a `Shelf2` (text made by `work/opus/r41/mk_raycover.py` with counted changes; the symmetry of the table is proved here anew).

* `Shelf2.solve_sound` : a finished search pays every unit square of its root;
* `Shelf2.corner`      : if all parts answer `true`, every tile with its centre in the lower left quarter and an angle from 0 to 45 degrees is paid;
* `Shelf2.square`      : the table is unchanged by a mirror and a quarter turn;
* `Shelf2.optimalQ`    : **the tests `Shelf2.ready` and the parts `Shelf2.partQ` give `s(k² - d) = k`.**

The tests and the parts are programs on whole numbers (`SelectorRayCore`); nothing is assumed and no board is given here.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-! ### The search -/

theorem Shelf2.solve_sound (T : Shelf2) (shape : T.shape = true) (posM : 0 ≤ T.S.M) {edge : ℤ} (hedge : 0 ≤ edge) {A D : Axis} {tile : USq} {σ vx vy : ℝ}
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
    rw [Shelf2.solve] at run
    exact absurd run Bool.false_ne_true
  | succ fuel ih =>
    intro m0 m1 x y run h0 hs hx hy
    have ux := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdX hx
    have uy := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdY hy
    have m1' : 0 ≤ m1 := by
      have low : (0:ℝ) ≤ (m0:ℝ)/268435456 := div_nonneg (by exact_mod_cast h0) (by norm_num)
      have cast : (0:ℝ) ≤ m1 := by linarith [hs.1, hs.2]
      exact_mod_cast cast
    rw [Shelf2.solve] at run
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

theorem Shelf2.task_of_parts {T : Shelf2} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, T.part p R r = true) {k i : ℕ} (hk : k < 256) (hi : i < T.S.b.P*T.S.b.w+1) :
    T.task p k i = true := by
  have run := runs ((k*(T.S.b.P*T.S.b.w+1)+i)%R) (Nat.mod_lt _ hR)
  unfold Shelf2.part at run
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
theorem Shelf2.corner (T : Shelf2) (p : Plan) {R : ℕ} (shape : T.shape = true) (same : T.S.b.w = T.S.b.B) (fits : T.S.fits p = true) (hR : 0 < R) (runs : ∀ r < R, T.part p R r = true) :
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
  have task := Shelf2.task_of_parts hR runs hk (i := i) (by omega)
  unfold Shelf2.task at task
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

theorem Shelf2.square (T : Shelf2) (shape : T.shape = true) (ok : T.even = true) : T.table.Square T.S.b.w T.S.mirror := by
  obtain ⟨evenS, signs⟩ := Bool.and_eq_true_iff.mp ok
  have shapeS : T.S.shape = true := (Bool.and_eq_true_iff.mp shape).1
  have sq := T.S.square shapeS evenS
  have ray2 : 2 ≤ T.ray := of_decide_eq_true (Bool.and_eq_true_iff.mp shape).2
  have hk : (1:ℝ) < ((T.ray:ℤ):ℝ) := by exact_mod_cast (show (1:ℤ) < T.ray by omega)
  have counts : T.S.b.V.count = T.S.b.H.count := Nat.add_right_cancel sq.lines
  obtain ⟨equal, -⟩ := Bool.and_eq_true_iff.mp evenS
  have same : T.S.b.w = T.S.b.B := of_decide_eq_true equal
  obtain ⟨-, -, -, -, -, -, -, cH, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shapeS).1).1
  have cH' : T.S.b.H.count = T.S.b.P*T.S.b.w+1 := by rw [cH, same]
  -- one description of all rows, the lines with the shift 0
  let F : ℕ → ℝ := join T.S.b.H.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (T.off i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
  let G : ℕ → ℝ := join T.S.b.H.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (T.off i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
  have sort : ∀ i < T.S.table.n, (i < T.S.b.H.count ∧ T.S.mirror i < T.S.b.H.count) ∨ ∃ j < T.S.R.count, i = T.S.b.H.count+j ∧ T.S.mirror i = T.S.b.H.count+(T.S.R.count-1-j) := by
    intro i hi
    have hi' : i < T.S.b.H.count + T.S.R.count := hi
    unfold Shelf.mirror
    by_cases line : i < T.S.b.P*T.S.b.w+1
    · refine Or.inl ⟨by omega, ?_⟩
      rw [if_pos line]
      omega
    · refine Or.inr ⟨i-(T.S.b.P*T.S.b.w+1), by omega, by omega, ?_⟩
      rw [if_neg line, cH']
  have hatL {i : ℕ} (line : i < T.S.b.H.count) : T.S.table.hat i = (i:ℝ)/T.S.b.P := by
    show join T.S.b.H.count (fun i : ℕ => (i:ℝ)/T.S.b.P) (fun i : ℕ => (T.S.height i : ℝ)/T.S.b.P) i = (i:ℝ)/T.S.b.P
    exact join_low (fun i : ℕ => (i:ℝ)/T.S.b.P) (fun i : ℕ => (T.S.height i : ℝ)/T.S.b.P) line
  have hsL {i : ℕ} (line : i < T.S.b.H.count) : T.S.table.hs i = 0 := by
    show join T.S.b.H.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (T.S.shift i : ℝ)/1073741824/T.S.b.P) i = 0
    exact join_low (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (T.S.shift i : ℝ)/1073741824/T.S.b.P) line
  have hatR (j : ℕ) : T.S.table.hat (T.S.b.H.count+j) = (T.S.height j:ℝ)/T.S.b.P := by
    show join T.S.b.H.count (fun i : ℕ => (i:ℝ)/T.S.b.P) (fun i : ℕ => (T.S.height i : ℝ)/T.S.b.P) (T.S.b.H.count+j) = (T.S.height j:ℝ)/T.S.b.P
    exact join_high (fun i : ℕ => (i:ℝ)/T.S.b.P) (fun i : ℕ => (T.S.height i : ℝ)/T.S.b.P) j
  have hsR (j : ℕ) : T.S.table.hs (T.S.b.H.count+j) = (T.off j).e/T.S.b.P := by
    show join T.S.b.H.count (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (T.S.shift i : ℝ)/1073741824/T.S.b.P) (T.S.b.H.count+j) = (T.S.shift j:ℝ)/1073741824/T.S.b.P
    exact join_high (fun _ : ℕ => (0:ℝ)) (fun i : ℕ => (T.S.shift i : ℝ)/1073741824/T.S.b.P) j
  let lineRow : ℕ → ℝ → Plane → ℝ := fun i => row ((i:ℝ)/(T.S.b.P:ℝ)) 0
  let bentRow : ℕ → ℝ → Plane → ℝ := fun i => SqPack.O1.ray ((T.S.height i:ℝ)/(T.S.b.P:ℝ)) ((T.ray:ℤ):ℝ) ((T.off i).e/(T.S.b.P:ℝ)) ((T.off i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.off i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
  let lineCol : ℕ → ℝ → Plane → ℝ := fun i => column ((i:ℝ)/(T.S.b.P:ℝ)) 0
  let bentCol : ℕ → ℝ → Plane → ℝ := fun i => rayColumn ((T.S.height i:ℝ)/(T.S.b.P:ℝ)) ((T.ray:ℤ):ℝ) ((T.off i).e/(T.S.b.P:ℝ)) ((T.off i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.off i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))
  have rowIs : T.table.row = join T.S.b.H.count lineRow bentRow := rfl
  have colIs : T.table.col = join T.S.b.H.count lineCol bentCol := by
    rw [← counts]
    rfl
  have far : ∀ i < T.S.table.n, T.S.table.hat (T.S.mirror i) = T.S.b.w - T.S.table.hat i ∧ T.S.table.hs (T.S.mirror i) = -T.S.table.hs i ∧ F (T.S.mirror i) = -F i ∧ G (T.S.mirror i) = -G i := by
    intro i hi
    refine ⟨(sq.far i hi).1, (sq.far i hi).2, ?_⟩
    rcases sort i hi with ⟨line, line'⟩ | ⟨j, hj, eq, eq'⟩
    · have a1 : F (T.S.mirror i) = 0 := join_low _ _ line'
      have a2 : F i = 0 := join_low _ _ line
      have a3 : G (T.S.mirror i) = 0 := join_low _ _ line'
      have a4 : G i = 0 := join_low _ _ line
      rw [a1, a2, a3, a4]; simp
    · have turned := (sq.far i hi).2
      rw [eq', hsR, eq, hsR] at turned
      obtain ⟨f1, q1⟩ := of_decide_eq_true (List.all_eq_true.mp signs j (List.mem_range.mpr hj))
      have f2 : (T.off (T.S.R.count-1-j)).f = -(T.off j).f := by
        show (((T.bend (T.S.R.count-1-j)).f : ℤ):ℝ)/1073741824 = -((((T.bend j).f : ℤ):ℝ)/1073741824)
        rw [f1]; push_cast; ring
      have q2 : (T.off (T.S.R.count-1-j)).q = -(T.off j).q := by
        show (((T.bend (T.S.R.count-1-j)).q : ℤ):ℝ)/1073741824 = -((((T.bend j).q : ℤ):ℝ)/1073741824)
        rw [q1]; push_cast; ring
      have a1 : F (T.S.mirror i) = (T.off (T.S.R.count-1-j)).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := by rw [eq']; exact join_high _ _ _
      have a2 : F i = (T.off j).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := by rw [eq]; exact join_high _ _ _
      have a3 : G (T.S.mirror i) = (T.off (T.S.R.count-1-j)).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := by rw [eq']; exact join_high _ _ _
      have a4 : G i = (T.off j).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := by rw [eq]; exact join_high _ _ _
      rw [a1, a2, a3, a4]
      unfold BendR.far BendR.high
      rw [f2, q2, add_div, add_div, add_div, add_div, turned]
      constructor <;> ring
  have rows : ∀ i < T.S.table.n, T.table.row i = SqPack.O1.ray (T.S.table.hat i) ((T.ray:ℤ):ℝ) (T.S.table.hs i) (F i) (G i) := by
    intro i hi
    rcases sort i hi with ⟨line, -⟩ | ⟨j, hj, eq, -⟩
    · have a0 : T.table.row i = row ((i:ℝ)/(T.S.b.P:ℝ)) 0 := by rw [rowIs]; exact join_low lineRow bentRow line
      have a3 : F i = 0 := join_low _ _ line
      have a4 : G i = 0 := join_low _ _ line
      rw [a0, hatL line, hsL line, a3, a4]
      funext z
      exact (ray_same hk _ 0 z).symm
    · subst eq
      have a3 : F (T.S.b.H.count+j) = (T.off j).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := join_high _ _ _
      have a4 : G (T.S.b.H.count+j) = (T.off j).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := join_high _ _ _
      rw [hatR, hsR, a3, a4, rowIs]
      exact join_high lineRow bentRow j
  have cols : ∀ i < T.S.table.n, T.table.col i = rayColumn (T.S.table.hat i) ((T.ray:ℤ):ℝ) (T.S.table.hs i) (F i) (G i) := by
    intro i hi
    rcases sort i hi with ⟨line, -⟩ | ⟨j, hj, eq, -⟩
    · have a0 : T.table.col i = column ((i:ℝ)/(T.S.b.P:ℝ)) 0 := by rw [colIs]; exact join_low lineCol bentCol line
      have a3 : F i = 0 := join_low _ _ line
      have a4 : G i = 0 := join_low _ _ line
      rw [a0, hatL line, hsL line, a3, a4]
      funext z
      exact (rayColumn_same hk _ 0 z).symm
    · subst eq
      have a3 : F (T.S.b.H.count+j) = (T.off j).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := join_high _ _ _
      have a4 : G (T.S.b.H.count+j) = (T.off j).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ) := join_high _ _ _
      rw [hatR, hsR, a3, a4, colIs]
      exact join_high lineCol bentCol j
  have four := Sown.ofRays_square (P := T.S.b.P) (k := T.S.b.w) (one := T.S.b.one) (n := T.S.table.n) (m := ((T.ray:ℤ):ℝ)) (at_ := T.S.table.hat) (A₁ := T.S.table.hs) (A := F) (B := G)
    (h := T.S.table.h) (ρ := T.S.mirror) sq.back far sq.twin sq.even
  refine ⟨rfl, same.symm, sq.lines, sq.both, sq.back, ?_, ?_, ?_, ?_, sq.twin, sq.even⟩
  · intro i hi z v
    rw [cols i hi, cols _ (sq.back i hi).1]
    exact four.flipCol i hi z v
  · intro i hi z v
    rw [rows i hi]
    exact four.flipRow i hi z v
  · intro i hi z v
    rw [cols i hi, rows i hi]
    exact four.turnCol i hi z v
  · intro i hi z v
    rw [rows i hi, cols _ (sq.back i hi).1]
    exact four.turnRow i hi z v

/-- **The tests and the parts of the search give `s(k² - d) = k`.** -/
theorem Shelf2.optimal (T : Shelf2) (p : Plan) {d R : ℕ} (few : d < T.S.b.w*T.S.b.w) (ready : T.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, T.part p R r = true) :
    IsOptimal (T.S.b.w*T.S.b.w-d) T.S.b.w := by
  obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp ready
  obtain ⟨shape, even⟩ := Bool.and_eq_true_iff.mp one
  obtain ⟨light, fits⟩ := Bool.and_eq_true_iff.mp two
  have shapeS : T.S.shape = true := (Bool.and_eq_true_iff.mp shape).1
  have evenS : T.S.even = true := (Bool.and_eq_true_iff.mp even).1
  have same : T.S.b.w = T.S.b.B := of_decide_eq_true (Bool.and_eq_true_iff.mp evenS).1
  obtain ⟨e, half1, wide2, tall2, onePos, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shapeS).1).1
  have hP : 0 < T.S.b.P := by omega
  exact T.table.optimal_of_corner hP onePos few (T.square shape even) (T.corner p shape same fits hR runs) (T.S.light_spec light)

/-! ### The search split by single roots -/

theorem Shelf2.single_of_parts {T : Shelf2} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, T.partQ p R r = true) {k i j : ℕ} (hk : k < 256) (hi : i < T.S.b.P*T.S.b.w+1)
    (hj : j < T.S.b.P*T.S.b.w+1) : T.single p k i j = true := by
  have run := runs (((k*(T.S.b.P*T.S.b.w+1)+i)*(T.S.b.P*T.S.b.w+1)+j)%R) (Nat.mod_lt _ hR)
  unfold Shelf2.partQ at run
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
theorem Shelf2.optimalQ (T : Shelf2) (p : Plan) {d R : ℕ} (few : d < T.S.b.w*T.S.b.w) (ready : T.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, T.partQ p R r = true) :
    IsOptimal (T.S.b.w*T.S.b.w-d) T.S.b.w := by
  have shape : T.S.shape = true := (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp ready).1).1).1
  obtain ⟨-, half, wide, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shape).1).1
  refine T.optimal p few ready (R := 1) Nat.one_pos fun r hr => ?_
  obtain rfl : r = 0 := by omega
  unfold Shelf2.part
  refine List.all_eq_true.mpr fun q _ => ?_
  rw [Nat.mul_one, Nat.add_zero]
  rcases Nat.lt_or_ge (q/(T.S.b.P*T.S.b.w+1)) 256 with low | high
  · refine Bool.or_eq_true_iff.mpr (Or.inr ?_)
    unfold Shelf2.task
    split
    · rfl
    · next A place =>
      refine List.all_eq_true.mpr fun D memD => ?_
      obtain ⟨j, placeD⟩ := List.mem_iff_getElem?.mp memD
      have short := (List.getElem?_eq_some_iff.mp placeD).1
      have run := Shelf2.single_of_parts hR runs low (i := q%(T.S.b.P*T.S.b.w+1)) (j := j) (Nat.mod_lt _ (Nat.succ_pos _)) (short.trans (T.S.halfAxes_short p _ half wide))
      unfold Shelf2.single at run
      rw [place] at run
      dsimp only at run
      rw [placeD] at run
      exact run
  · exact Bool.or_eq_true_iff.mpr (Or.inl (decide_eq_true high))

#print axioms Shelf2.solve_sound
#print axioms Shelf2.corner
#print axioms Shelf2.square
#print axioms Shelf2.optimalQ

end SqPack.O1.Tangent
