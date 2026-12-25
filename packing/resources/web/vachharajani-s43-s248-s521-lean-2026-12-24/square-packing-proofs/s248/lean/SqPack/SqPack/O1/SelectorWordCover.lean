import SqPack.O1.SelectorTwoCover
import SqPack.O1.SelectorWord

/-!
# All places: the theorem for the search in machine words

`SelectorTwoCover` for the program `SelectorWordCore`: a finished search pays its root (`Shelf3.solveW_sound`), all parts pay the quarter of the places (`Shelf3.cornerW`), and **the tests `Shelf3.ready` and the parts
`Shelf3.partW` give `s(k² - d) = k`** (`Shelf3.optimalW`).

The tests and the parts are programs on whole numbers and machine words; nothing is assumed and no board is given here.  Device: the directional selectors of Joost de Winter and Hakan Karakus.  Text made by
`work/opus/r45/mk_cover45.py` from the proved module with counted changes.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

theorem Shelf3.solveW_sound (T : Shelf3) (shape : T.shape = true) (square : T.S.b.w = T.S.b.B) (words : T.words.good = true) (posM : 0 ≤ T.S.M) {edge : ℤ} (hedge : 0 ≤ edge) {A D : Axis} {tile : USq} {σ vx vy : ℝ}
    (frame : Frame4 T.S ((edge:ℝ)/65536) A D tile σ vx vy) (holdX : A.Holds T.S.b.half edge ((T.S.b.P*T.S.b.w : ℕ):ℤ) (1/Real.cos tile.angle) σ vx)
    (holdY : D.Holds T.S.b.half edge ((T.S.b.P*T.S.b.w : ℕ):ℤ) (1/Real.cos tile.angle) σ vy) :
    ∀ (fuel : ℕ) (m0 m1 : ℤ) (x y : ℤ × ℤ), T.solveW T.words edge A D fuel m0 m1 x y = true → 0 ≤ m0 → ((m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (m1:ℝ)/268435456) →
      Within x vx → Within y vy → T.table.Paid tile := by
  have hh : 0 ≤ T.S.b.half := by unfold Board.half; positivity
  have hκ : 0 < 1/Real.cos tile.angle := div_pos one_pos frame.pos
  have sq := root_facts frame.pos (Real.sin_sq_add_cos_sq tile.angle) frame.sin
  intro fuel
  induction fuel with
  | zero =>
    intro m0 m1 x y run
    rw [Shelf3.solveW] at run
    exact absurd run Bool.false_ne_true
  | succ fuel ih =>
    intro m0 m1 x y run h0 hs hx hy
    have ux := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdX hx
    have uy := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdY hy
    have m1' : 0 ≤ m1 := by
      have low : (0:ℝ) ≤ (m0:ℝ)/268435456 := div_nonneg (by exact_mod_cast h0) (by norm_num)
      have cast : (0:ℝ) ≤ m1 := by linarith [hs.1, hs.2]
      exact_mod_cast cast
    rw [Shelf3.solveW] at run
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
      by_cases passed : T.boundW T.words (turnOf m0 m1) (midC m0 m1) A D u.1 u.2 v.1 v.2 = true
      · exact T.boundW_sound shape square words passed frame hs ux uy
      · rw [if_neg passed] at run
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

/-! ### Every tile of the quarter -/

/-- **If all roots answer `true`, the quarter is paid.** -/
theorem Shelf3.cornerW (T : Shelf3) (p : Plan) (shape : T.shape = true) (same : T.S.b.w = T.S.b.B) (fits : T.S.fits p = true) (words : T.words.good = true)
    (runs : ∀ k < 256, ∀ i < T.S.b.P*T.S.b.w+1, ∀ j < T.S.b.P*T.S.b.w+1, T.singleW T.words p k i j = true) :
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
  obtain ⟨j, placeD⟩ := List.mem_iff_getElem?.mp memD
  have shortD := (List.getElem?_eq_some_iff.mp placeD).1
  have run := runs k hk i (by omega) j (by omega)
  unfold Shelf3.singleW at run
  rw [place] at run
  dsimp only at run
  rw [placeD] at run
  dsimp only at run
  have frame : Frame4 T.S ((p.edge:ℝ)/65536) A D tile σ vx vy := ⟨pos, sin, low, high, hx, hy, holdX, holdY⟩
  have hh : 0 ≤ T.S.b.half := by rw [halfZ]; positivity
  have hM : (0:ℝ) ≤ (T.S.M:ℝ)/1073741824 := div_nonneg (by exact_mod_cast posM) (by norm_num)
  refine T.solveW_sound shape same words posM hedge frame ⟨holdX.valid hh hM low, liveX, ?_, ?_⟩ ⟨holdY.valid hh hM low, liveY, ?_, ?_⟩ p.fuel _ _ _ _ run (by positivity) band startX startY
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

/-! ### The parts -/

theorem Shelf3.singleW_of_parts {T : Shelf3} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, T.partW p R r = true) {k i j : ℕ} (hk : k < 256) (hi : i < T.S.b.P*T.S.b.w+1)
    (hj : j < T.S.b.P*T.S.b.w+1) : T.singleW T.words p k i j = true := by
  have run := runs (((k*(T.S.b.P*T.S.b.w+1)+i)*(T.S.b.P*T.S.b.w+1)+j)%R) (Nat.mod_lt _ hR)
  unfold Shelf3.partW Shelf3.sweepW at run
  replace run := (Bool.and_eq_true_iff.mp run).2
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

/-- **The tests and the parts of the search in machine words give `s(k² - d) = k`.** -/
theorem Shelf3.optimalW (T : Shelf3) (p : Plan) {d R : ℕ} (few : d < T.S.b.w*T.S.b.w) (ready : T.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, T.partW p R r = true) :
    IsOptimal (T.S.b.w*T.S.b.w-d) T.S.b.w := by
  obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp ready
  obtain ⟨shape, even⟩ := Bool.and_eq_true_iff.mp one
  obtain ⟨light, fits⟩ := Bool.and_eq_true_iff.mp two
  have shapeS : T.S.shape = true := (Bool.and_eq_true_iff.mp shape).1
  have same : T.S.b.w = T.S.b.B := of_decide_eq_true (Bool.and_eq_true_iff.mp even).1
  obtain ⟨e, half1, wide2, tall2, onePos, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shapeS).1).1
  have hP : 0 < T.S.b.P := by omega
  have words : T.words.good = true := by
    have run := runs 0 hR
    unfold Shelf3.partW Shelf3.sweepW at run
    exact (Bool.and_eq_true_iff.mp run).1
  exact T.table.optimal_of_twisted hP onePos few (T.twisted shape even) (T.cornerW p shape same fits words fun k hk i hi j hj => Shelf3.singleW_of_parts hR runs hk hi hj) (T.S.light_spec light)

#print axioms Shelf3.optimalW

end SqPack.O1.Tangent
