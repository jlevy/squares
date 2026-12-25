import SqPack.O1.TanCheck
import SqPack.O1.BothShorter

/-!
# All places: cuts, the search, the roots, and the theorem

`Board.cover`: if the tests of the table (`Board.ready`) and all parts of the search (`Board.part`) answer `true`, then the table is a light cover of
`[0, w] × [0, B]`.  The search halves boxes until `Board.bound` accepts them; which side it halves does not matter for the proof.

The roots: 256 bands of the turn `σ = tan θ`.  In the first `scaled` bands a coordinate of the centre is near to a line (within `E σ` ticks) or regular, in the others it runs
through cells of one tick.  Angle 0 is in band 0.
-/

open MeasureTheory

set_option linter.style.longLine false
set_option linter.style.whitespace false

namespace SqPack.O1.Tangent

/-! ### Cuts: centres for which the square does not fit, or which belong to another box -/

/-- `x` lies in the interval `v`, given in units of `2^-16`. -/
abbrev Within (v : ℤ × ℤ) (x : ℝ) : Prop := (v.1:ℝ)/65536 ≤ x ∧ x ≤ (v.2:ℝ)/65536

/-- What is known about one coordinate of a place. -/
structure Axis.Holds (A : Axis) (h edge size : ℤ) (κ s v : ℝ) : Prop where
  valid : A.Valid h ((edge:ℝ)/65536) s v
  live : A.kind = .near → 0 < s
  low : (h:ℝ)*(1+s) ≤ κ*A.coord h s v
  high : (h:ℝ)*(1+s) ≤ κ*(size - A.coord h s v)

theorem within_low {p q : ℤ} {v : ℝ} (one : (p:ℝ)/65536 ≤ v) (two : (q:ℝ)/65536 ≤ v) : ((max p q : ℤ):ℝ)/65536 ≤ v := by
  rcases max_choice p q with e | e <;> rw [e] <;> assumption

theorem within_high {p q : ℤ} {v : ℝ} (one : v ≤ (p:ℝ)/65536) (two : v ≤ (q:ℝ)/65536) : v ≤ ((min p q : ℤ):ℝ)/65536 := by
  rcases min_choice p q with e | e <;> rw [e] <;> assumption

theorem wallZ_spec (h m : ℤ) : wallZ h m * wallZ h m * (72057594037927936+m*m) ≤ (h*65536*(268435456+m))*(h*65536*(268435456+m)) := by
  unfold wallZ
  dsimp only
  split_ifs with ok
  · exact ok.2
  · rw [zero_mul, zero_mul]
    exact mul_self_nonneg _

theorem not_neg_of_wall {h κ s X : ℝ} (hh : 0 ≤ h) (hs : 0 ≤ s) (hκ : 0 < κ) (wall : h*(1+s) ≤ κ*X) : 0 ≤ X := by
  by_contra neg
  have less := mul_neg_of_pos_of_neg hκ (not_le.mp neg)
  linarith [mul_nonneg hh (show (0:ℝ) ≤ 1+s by linarith)]

theorem wall_real {h κ s s0 F X : ℝ} (hh : 0 ≤ h) (h0 : 0 ≤ s0) (h1 : s0 ≤ s) (h2 : s ≤ 1) (hκ : 0 < κ) (sq : κ^2 = 1+s^2) (cap : F^2*(1+s0^2) ≤ (h*(1+s0))^2)
    (wall : h*(1+s) ≤ κ*X) : F ≤ X := by
  have hs : 0 ≤ s := h0.trans h1
  refine le_of_squares (not_neg_of_wall hh hs hκ wall) ?_
  have one : (h*(1+s))^2 ≤ (κ*X)^2 := pow_le_pow_left₀ (mul_nonneg hh (by linarith)) wall 2
  have two : (κ*X)^2 = (1+s^2)*X^2 := by rw [mul_pow, sq]
  have small : s*s0 ≤ 1*1 := mul_le_mul h2 (h1.trans h2) h0 zero_le_one
  have three : 0 ≤ (s-s0)*(1-s*s0) := mul_nonneg (by linarith) (by linarith)
  have pos : 0 < (1+s0^2)*(1+s^2) := by positivity
  have first := mul_le_mul_of_nonneg_right cap (show (0:ℝ) ≤ 1+s^2 by positivity)
  have last := mul_le_mul_of_nonneg_right (one.trans_eq two) (show (0:ℝ) ≤ 1+s0^2 by positivity)
  have middle : (h*(1+s0))^2*(1+s^2) ≤ (h*(1+s))^2*(1+s0^2) := by
    have more := mul_nonneg (sq_nonneg h) three
    linarith [show (h*(1+s))^2*(1+s0^2) - (h*(1+s0))^2*(1+s^2) = 2*(h^2*((s-s0)*(1-s*s0))) by ring]
  refine le_of_mul_le_mul_right ?_ pos
  calc F^2*((1+s0^2)*(1+s^2)) = F^2*(1+s0^2)*(1+s^2) := by ring
    _ ≤ (h*(1+s0))^2*(1+s^2) := first
    _ ≤ (h*(1+s))^2*(1+s0^2) := middle
    _ ≤ (1+s^2)*X^2*(1+s0^2) := last
    _ = X^2*((1+s0^2)*(1+s^2)) := by ring

theorem gap_real {h κ s s1 ω : ℝ} (hh : 0 ≤ h) (pos : 0 < s) (le : s ≤ s1) (hκ : 0 < κ) (sq : κ^2 = 1+s^2) (wall : h*(1+s) ≤ κ*(h+s*ω)) : h*(1-s1/2-s1^2/2) ≤ ω := by
  have part := not_neg_of_wall hh pos.le hκ wall
  have one := wall.trans (mul_le_mul_of_nonneg_right (root_high sq) part)
  have two : h*(1-s/2) ≤ (1+s^2/2)*ω := by
    have scaled : s*(h*(1-s/2)) ≤ s*((1+s^2/2)*ω) := by
      linarith [show (1+s^2/2)*(h+s*ω) = h + h*s^2/2 + s*((1+s^2/2)*ω) by ring, show s*(h*(1-s/2)) = h*(1+s) - h - h*s^2/2 by ring]
    exact le_of_mul_le_mul_left scaled pos
  have three : (1+s^2/2)*(h*(1-s/2-s^2/2)) ≤ h*(1-s/2) := by
    have more : 0 ≤ h*(s^3/4+s^4/4) := mul_nonneg hh (by positivity)
    linarith [show (1+s^2/2)*(h*(1-s/2-s^2/2)) = h*(1-s/2) - h*(s^3/4+s^4/4) by ring]
  have four : h*(1-s/2-s^2/2) ≤ ω := le_of_mul_le_mul_left (three.trans two) (by positivity)
  have squares : s^2 ≤ s1^2 := pow_le_pow_left₀ pos.le le 2
  exact (mul_le_mul_of_nonneg_left (by linarith) hh).trans four

theorem Axis.cut_within {A : Axis} {h edge size m0 m1 : ℤ} {κ s v : ℝ} (hh : 0 ≤ h) (hedge : 0 ≤ edge) (h0 : 0 ≤ m0) (hs1 : s ≤ 1) (hκ : 0 < κ) (sq : κ^2 = 1+s^2)
    (hs : (m0:ℝ)/268435456 ≤ s ∧ s ≤ (m1:ℝ)/268435456) (holds : A.Holds h edge size κ s v) {x : ℤ × ℤ} (inside : Within x v) :
    Within (A.cut h edge size m0 m1 x) v := by
  obtain ⟨x1, x2⟩ := inside
  obtain ⟨valid, live, low, high⟩ := holds
  obtain ⟨kind, base⟩ := A
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have h0' : (0:ℝ) ≤ m0 := by exact_mod_cast h0
  have s0 : (0:ℝ) ≤ (m0:ℝ)/268435456 := div_nonneg h0' (by norm_num)
  cases kind
  · have cast : ((wallZ h m0 : ℤ):ℝ)*(wallZ h m0 : ℤ)*(72057594037927936+m0*m0) ≤ (h*65536*(268435456+m0))*(h*65536*(268435456+m0)) := by exact_mod_cast wallZ_spec h m0
    have cap : (((wallZ h m0 : ℤ):ℝ)/65536)^2*(1+((m0:ℝ)/268435456)^2) ≤ (h*(1+(m0:ℝ)/268435456))^2 := by linarith [cast]
    have one : ((wallZ h m0 : ℤ):ℝ)/65536 ≤ v := wall_real hr s0 hs.1 hs1 hκ sq cap low
    have two : ((wallZ h m0 : ℤ):ℝ)/65536 ≤ size - v := wall_real hr s0 hs.1 hs1 hκ sq cap high
    exact ⟨within_low x1 one, within_high x2 (by push_cast; linarith)⟩
  · have pos : 0 < s := live rfl
    have gap : ∀ ω : ℝ, (h:ℝ)*(1+s) ≤ κ*(h+s*ω) → ((gapZ h m1 : ℤ):ℝ)/65536 ≤ ω := by
      intro ω wall
      have one := gap_real hr pos hs.2 hκ sq wall
      have two := div_low (h*65536*(144115188075855872-268435456*m1-m1*m1)) 144115188075855872 (by norm_num)
      have three : ((gapZ h m1 : ℤ):ℝ) ≤ 65536*((h:ℝ)*(1-((m1:ℝ)/268435456)/2-((m1:ℝ)/268435456)^2/2)) := by
        refine (show ((gapZ h m1 : ℤ):ℝ) ≤ _ from two).trans (le_of_eq ?_)
        push_cast
        ring
      rw [div_le_iff₀ (by norm_num)]
      linarith
    constructor
    · change ((if base = 0 then max x.1 (gapZ h m1) else x.1 : ℤ):ℝ)/65536 ≤ v
      split_ifs with first
      · refine within_low x1 (gap v (low.trans (le_of_eq ?_)))
        change κ*((base:ℝ)+h+s*v) = _
        rw [first]
        push_cast
        ring
      · exact x1
    · change v ≤ ((if base = size-2*h then min x.2 (-gapZ h m1) else x.2 : ℤ):ℝ)/65536
      split_ifs with last
      · have far := gap (-v) (high.trans (le_of_eq (by
          change κ*((size:ℝ)-((base:ℝ)+h+s*v)) = _
          rw [last]
          push_cast
          ring)))
        refine within_high x2 ?_
        push_cast
        linarith
      · exact x2
  · obtain ⟨v1, v2, _⟩ := valid
    have cut := div_low (edge*m0) 268435456 (by norm_num)
    have he : (0:ℝ) ≤ (edge:ℝ)/65536 := div_nonneg (by exact_mod_cast hedge) (by norm_num)
    have less := mul_le_mul_of_nonneg_left hs.1 he
    have small : ((edge*m0/268435456 : ℤ):ℝ)/65536 ≤ (edge:ℝ)/65536*s := by
      refine le_trans ?_ less
      push_cast at cut
      rw [div_le_iff₀ (by norm_num)]
      linarith
    exact ⟨within_low x1 (small.trans v1), within_high x2 (by push_cast; push_cast at small; linarith)⟩

/-! ### The search -/

theorem Board.solve_sound (b : Board) (shape : b.shape = true) {edge : ℤ} (hedge : 0 ≤ edge) {A D : Axis} {tile : USq} {σ vx vy : ℝ}
    (frame : Frame b ((edge:ℝ)/65536) A D tile σ vx vy) (holdX : A.Holds b.half edge ((b.P*b.w : ℕ):ℤ) (1/Real.cos tile.angle) σ vx)
    (holdY : D.Holds b.half edge ((b.P*b.B : ℕ):ℤ) (1/Real.cos tile.angle) σ vy) :
    ∀ (fuel : ℕ) (m0 m1 : ℤ) (x y : ℤ × ℤ), b.solve edge A D fuel m0 m1 x y = true → 0 ≤ m0 → ((m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (m1:ℝ)/268435456) →
      Within x vx → Within y vy → 1 ≤ b.pitch.measure tile.closedSet := by
  have hh : 0 ≤ b.half := by unfold Board.half; positivity
  have hκ : 0 < 1/Real.cos tile.angle := div_pos one_pos frame.pos
  have sq := root_facts frame.pos (Real.sin_sq_add_cos_sq tile.angle) frame.sin
  intro fuel
  induction fuel with
  | zero =>
    intro m0 m1 x y run
    rw [Board.solve] at run
    exact absurd run Bool.false_ne_true
  | succ fuel ih =>
    intro m0 m1 x y run h0 hs hx hy
    have ux := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdX hx
    have uy := Axis.cut_within hh hedge h0 frame.one hκ sq hs holdY hy
    have m1' : 0 ≤ m1 := by
      have low : (0:ℝ) ≤ (m0:ℝ)/268435456 := div_nonneg (by exact_mod_cast h0) (by norm_num)
      have cast : (0:ℝ) ≤ m1 := by linarith [hs.1, hs.2]
      exact_mod_cast cast
    rw [Board.solve] at run
    try dsimp only at run
    generalize A.cut b.half edge ((b.P*b.w : ℕ):ℤ) m0 m1 x = u at run ux
    generalize D.cut b.half edge ((b.P*b.B : ℕ):ℤ) m0 m1 y = v at run uy
    by_cases empty : u.2 < u.1 ∨ v.2 < v.1
    · exfalso
      rcases empty with e | e
      · have cast : ((u.2 : ℤ):ℝ) < u.1 := by exact_mod_cast e
        linarith [ux.1, ux.2]
      · have cast : ((v.2 : ℤ):ℝ) < v.1 := by exact_mod_cast e
        linarith [uy.1, uy.2]
    · rw [if_neg empty] at run
      by_cases good : b.bound (turnOf m0 m1) A D u.1 u.2 v.1 v.2 = true
      · exact b.bound_sound shape good frame hs ux uy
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

/-! ### The roots -/

theorem Board.task_of_parts {b : Board} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, b.part p R r = true) {k i : ℕ} (hk : k < 256) (hi : i < b.P*b.w+1) :
    b.task p k i = true := by
  have run := runs ((k*(b.P*b.w+1)+i)%R) (Nat.mod_lt _ hR)
  unfold Board.part at run
  generalize b.P*b.w+1 = W at run hi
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

/-- A point of `[0, n]` lies in a closed cell of length 1. -/
theorem cell {n : ℕ} (some : 1 ≤ n) {x : ℝ} (low : 0 ≤ x) (high : x ≤ n) : ∃ i < n, (i:ℝ) ≤ x ∧ x ≤ i+1 := by
  rcases lt_or_ge ⌊x⌋₊ n with less | more
  · exact ⟨⌊x⌋₊, less, Nat.floor_le low, (Nat.lt_floor_add_one x).le⟩
  · have cast : ((n-1 : ℕ):ℝ) + 1 = n := by exact_mod_cast Nat.sub_add_cancel some
    have big : (n:ℝ) ≤ x := (show (n:ℝ) ≤ (⌊x⌋₊:ℝ) by exact_mod_cast more).trans (Nat.floor_le low)
    exact ⟨n-1, by omega, by linarith, by linarith⟩

/-- **One coordinate, small turns**: near to a line or regular. -/
theorem axis_scaled {h edge : ℤ} {cells last : ℕ} (some : 1 ≤ last) {X σ : ℝ} (low : (h:ℝ) ≤ X) (high : X ≤ last+h) (hσ : 0 ≤ σ)
    (room : (edge:ℝ)/65536*σ + h*σ + h*σ^2/2 ≤ 1) (wide : (h:ℝ)*(1+σ/2) ≤ (edge:ℝ)/65536) :
    ∃ A ∈ axes true cells last, ∃ v : ℝ, X = A.coord h σ v ∧ A.Valid h ((edge:ℝ)/65536) σ v ∧ (A.kind = .near → 0 < σ) ∧ Within (A.start edge) v := by
  obtain ⟨i, less, i0, i1⟩ := cell some (x := X-h) (by linarith) (by linarith)
  have live : ∀ ξ : ℝ, 0 ≤ ξ → ξ < (edge:ℝ)/65536*σ → 0 < σ := by
    intro ξ plus under
    rcases hσ.eq_or_lt with zero | more
    · rw [← zero, mul_zero] at under
      linarith
    · exact more
  have nearIn : ∀ j : ℕ, j < last+1 → (⟨.near, (j:ℤ)⟩ : Axis) ∈ axes true cells last := fun j hj =>
    List.mem_append.mpr (Or.inl (List.mem_map.mpr ⟨j, List.mem_range.mpr hj, rfl⟩))
  have strip : ∀ v : ℝ, |v| ≤ (edge:ℝ)/65536 → Within ((⟨.near, 0⟩ : Axis).start edge) v := by
    intro v inside
    obtain ⟨v1, v2⟩ := abs_le.mp inside
    refine ⟨?_, v2⟩
    change ((-edge : ℤ):ℝ)/65536 ≤ v
    push_cast
    linarith
  by_cases one : X-h-i < (edge:ℝ)/65536*σ
  · have pos := live _ (by linarith) one
    have inside : |(X-h-i)/σ| ≤ (edge:ℝ)/65536 := by
      rw [abs_of_nonneg (div_nonneg (by linarith) hσ), div_le_iff₀ pos]
      exact one.le
    refine ⟨⟨.near, (i:ℤ)⟩, nearIn i (by omega), (X-h-i)/σ, ?_, ⟨inside, room⟩, fun _ => pos, strip _ inside⟩
    change X = ((i:ℤ):ℝ) + h + σ*((X-h-i)/σ)
    rw [mul_div_cancel₀ _ pos.ne', Int.cast_natCast]
    ring
  · by_cases two : i+1-(X-h) < (edge:ℝ)/65536*σ
    · have pos := live _ (by linarith) two
      have inside : |(X-h-(i+1))/σ| ≤ (edge:ℝ)/65536 := by
        rw [abs_of_nonpos (div_nonpos_of_nonpos_of_nonneg (by linarith) hσ), ← neg_div, div_le_iff₀ pos]
        linarith
      refine ⟨⟨.near, ((i+1 : ℕ):ℤ)⟩, nearIn (i+1) (by omega), (X-h-(i+1))/σ, ?_, ⟨inside, room⟩, fun _ => pos, strip _ inside⟩
      change X = (((i+1 : ℕ):ℤ):ℝ) + h + σ*((X-h-(i+1))/σ)
      rw [mul_div_cancel₀ _ pos.ne', Int.cast_natCast]
      push_cast
      ring
    · refine ⟨⟨.regular, (i:ℤ)⟩, List.mem_append.mpr (Or.inr (List.mem_map.mpr ⟨i, List.mem_range.mpr less, rfl⟩)), X-h-i, ?_, ⟨by linarith, by linarith, wide⟩, ?_, ?_⟩
      · change X = ((i:ℤ):ℝ) + h + (X-h-i)
        rw [Int.cast_natCast]
        ring
      · intro bad
        change Kind.regular = Kind.near at bad
        cases bad
      · constructor
        · change ((0:ℤ):ℝ)/65536 ≤ X-h-i
          push_cast
          linarith
        · change X-h-i ≤ ((65536:ℤ):ℝ)/65536
          push_cast
          linarith

/-- **One coordinate, other turns**: a cell of one tick. -/
theorem axis_plain {h edge : ℤ} {cells last : ℕ} (some : 1 ≤ cells) {X σ : ℝ} (low : 0 ≤ X) (high : X ≤ cells) (hσ : 0 < σ) :
    ∃ A ∈ axes false cells last, ∃ v : ℝ, X = A.coord h σ v ∧ A.Valid h ((edge:ℝ)/65536) σ v ∧ (A.kind = .near → 0 < σ) ∧ Within (A.start edge) v := by
  obtain ⟨i, less, i0, i1⟩ := cell some low high
  refine ⟨⟨.plain, (i:ℤ)⟩, List.mem_map.mpr ⟨i, List.mem_range.mpr less, rfl⟩, X, rfl, hσ, fun _ => hσ, ?_, ?_⟩
  · change (((i:ℤ)*65536 : ℤ):ℝ)/65536 ≤ X
    push_cast
    linarith
  · change X ≤ (((i:ℤ)*65536+65536 : ℤ):ℝ)/65536
    push_cast
    linarith

/-! ### The theorem -/

theorem total_eq (f : ℕ → ℕ) (n : ℕ) : total f n = ∑ i ∈ Finset.range n, f i := by
  induction n with
  | zero => rfl
  | succ n ih => rw [total, ih, Finset.sum_range_succ]

theorem Board.light_spec {b : Board} {d : ℕ} (ok : b.light d = true) : ∑ i ∈ Finset.range (b.P*b.w+1), ∑ k ∈ Finset.range (b.P*b.B), b.V.mass i k +
    ∑ j ∈ Finset.range (b.P*b.B+1), ∑ k ∈ Finset.range (b.P*b.w), b.H.mass j k < (b.w*b.B-d)*b.one := by
  have less := of_decide_eq_true ok
  simp only [total_eq] at less
  exact less

theorem Board.mirrored_spec {b : Board} (ok : b.mirrored = true) : b.pitch.Mirrored := by
  obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp ok
  have first : ∀ i ≤ b.P*b.w, ∀ k < b.P*b.B, b.V.mass (b.P*b.w-i) k = b.V.mass i k ∧ b.V.mass i (b.P*b.B-1-k) = b.V.mass i k := fun i hi k hk =>
    of_decide_eq_true (List.all_eq_true.mp (List.all_eq_true.mp one i (List.mem_range.mpr (Nat.lt_succ_of_le hi))) k (List.mem_range.mpr hk))
  have second : ∀ j ≤ b.P*b.B, ∀ k < b.P*b.w, b.H.mass j (b.P*b.w-1-k) = b.H.mass j k ∧ b.H.mass (b.P*b.B-j) k = b.H.mass j k := fun j hj k hk =>
    of_decide_eq_true (List.all_eq_true.mp (List.all_eq_true.mp two j (List.mem_range.mpr (Nat.lt_succ_of_le hj))) k (List.mem_range.mpr hk))
  exact ⟨fun i hi k hk => (first i hi k hk).1, fun i hi k hk => (first i hi k hk).2, fun j hj k hk => (second j hj k hk).1, fun j hj k hk => (second j hj k hk).2⟩

theorem axes_length (scaled : Bool) (cells last : ℕ) : (axes scaled cells last).length ≤ max (2*last+1) cells := by
  unfold axes
  cases scaled
  · rw [if_neg (by decide), List.length_map, List.length_range]
    exact le_max_right _ _
  · rw [if_pos rfl, List.length_append, List.length_map, List.length_map, List.length_range, List.length_range]
    omega

/-- **The tests make a light cover.** -/
theorem Board.cover (b : Board) (p : Plan) {d R : ℕ} (ready : b.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, b.part p R r = true) : LightCover b.w b.B d := by
  obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp ready
  obtain ⟨shape, mirrored⟩ := Bool.and_eq_true_iff.mp one
  obtain ⟨light, fits⟩ := Bool.and_eq_true_iff.mp two
  obtain ⟨some, wide, room⟩ := of_decide_eq_true fits
  obtain ⟨even, half1, wide2, tall2, onePos, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp shape).1
  have hP : 0 < b.P := by omega
  have halfZ : b.half = ((b.P/2 : ℕ):ℤ) := rfl
  have hh1 : 1 ≤ b.half := by rw [halfZ]; exact_mod_cast half1
  have hedge : 0 ≤ p.edge := le_trans (by positivity) wide
  refine Pitch.light b.pitch hP onePos (Pitch.fold b.pitch (Board.mirrored_spec mirrored) hP (show 0 < b.w by omega) (show 0 < b.B by omega) ?_) (Board.light_spec light)
  intro tile σ inside left low high pos sin
  have hsin : 0 ≤ Real.sin tile.angle := by rw [sin]; exact mul_nonneg low pos.le
  obtain ⟨x0, x1, y0, y1⟩ := tile_walls tile inside pos hsin
  have circle := Real.sin_sq_add_cos_sq tile.angle
  have long : 1 ≤ Real.cos tile.angle + Real.sin tile.angle := by nlinarith [mul_nonneg pos.le hsin]
  have half : 2*((b.half : ℤ):ℝ) = b.P := by
    have cast : ((2*(b.P/2) : ℕ):ℝ) = ((b.P : ℕ):ℝ) := by rw [← even]
    rw [halfZ]
    push_cast at cast ⊢
    exact cast
  have hP' : (0:ℝ) < b.P := by exact_mod_cast hP
  have hr : (0:ℝ) < b.half := by linarith
  have wall : ∀ z : ℝ, (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ z → ((b.half : ℤ):ℝ)*(1+σ) ≤ 1/Real.cos tile.angle*((b.P:ℝ)*z) := by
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
  have cellsX : b.P/2 ≤ b.P/2*b.w := Nat.le_mul_of_pos_right _ (by omega)
  have cellsX2 : b.P/2*2 ≤ b.P/2*b.w := Nat.mul_le_mul_left _ wide2
  have cellsY : b.P*2 ≤ b.P*b.B := Nat.mul_le_mul_left _ tall2
  have castHalf : ((b.P/2 : ℕ):ℝ) = ((b.half : ℤ):ℝ) := by rw [halfZ, Int.cast_natCast]
  have topX : (b.P:ℝ)*tile.x ≤ ((b.P/2*b.w : ℕ):ℝ) := by
    have more := mul_le_mul_of_nonneg_left left hP'.le
    push_cast
    push_cast at castHalf
    have same : ((b.pitch.w : ℕ):ℝ) = b.w := rfl
    rw [same] at more
    have goal : (b.P:ℝ)*((b.w:ℝ)/2) = ((b.P/2 : ℕ):ℝ)*b.w := by rw [castHalf, ← half]; ring
    rw [goal] at more
    exact_mod_cast more
  have botX : ((b.half : ℤ):ℝ) ≤ (b.P:ℝ)*tile.x := by
    have more := mul_le_mul_of_nonneg_left (show (1:ℝ)/2 ≤ tile.x by linarith) hP'.le
    linarith
  have botY : ((b.half : ℤ):ℝ) ≤ (b.P:ℝ)*tile.y := by
    have more := mul_le_mul_of_nonneg_left (show (1:ℝ)/2 ≤ tile.y by linarith) hP'.le
    linarith
  have topY : (b.P:ℝ)*tile.y ≤ ((b.P*b.B : ℕ):ℝ) - ((b.half : ℤ):ℝ) := by
    have y1' : tile.y ≤ (b.B:ℝ) - (Real.cos tile.angle + Real.sin tile.angle)/2 := y1
    have more := mul_le_mul_of_nonneg_left (show tile.y ≤ (b.B:ℝ) - 1/2 by linarith) hP'.le
    push_cast
    linarith [show (b.P:ℝ)*((b.B:ℝ)-1/2) = b.P*b.B - b.P/2 by ring]
  have pair : ∃ A ∈ axes (decide (k < p.scaled)) (b.P/2*b.w) (b.P/2*b.w-b.P/2), ∃ D ∈ axes (decide (k < p.scaled)) (b.P*b.B) (b.P*b.B-b.P), ∃ vx vy : ℝ,
      ((b.P:ℝ)*tile.x = A.coord b.half σ vx ∧ A.Valid b.half ((p.edge:ℝ)/65536) σ vx ∧ (A.kind = .near → 0 < σ) ∧ Within (A.start p.edge) vx) ∧
      ((b.P:ℝ)*tile.y = D.coord b.half σ vy ∧ D.Valid b.half ((p.edge:ℝ)/65536) σ vy ∧ (D.kind = .near → 0 < σ) ∧ Within (D.start p.edge) vy) := by
    by_cases small : k < p.scaled
    · rw [decide_eq_true small]
      have kr : ((k:ℝ)+1) ≤ p.scaled := by exact_mod_cast small
      have top : σ ≤ (p.scaled:ℝ)/256 := by linarith
      have wide' : (128:ℝ)*b.half*(512+p.scaled) ≤ p.edge := by exact_mod_cast wide
      have room' : (2:ℝ)*p.edge*p.scaled + 131072*b.half*p.scaled + 256*b.half*(p.scaled*p.scaled) ≤ 33554432 := by exact_mod_cast room
      have he : (0:ℝ) ≤ (p.edge:ℝ)/65536 := div_nonneg (by exact_mod_cast hedge) (by norm_num)
      have a1 := mul_le_mul_of_nonneg_left top he
      have a2 := mul_le_mul_of_nonneg_left top hr.le
      have a3 := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ low top 2) hr.le
      have roomR : (p.edge:ℝ)/65536*σ + b.half*σ + b.half*σ^2/2 ≤ 1 := by
        have value : (p.edge:ℝ)/65536*((p.scaled:ℝ)/256) + b.half*((p.scaled:ℝ)/256) + b.half*((p.scaled:ℝ)/256)^2/2 =
            ((2:ℝ)*p.edge*p.scaled + 131072*b.half*p.scaled + 256*b.half*(p.scaled*p.scaled))/33554432 := by ring
        have last : ((2:ℝ)*p.edge*p.scaled + 131072*b.half*p.scaled + 256*b.half*(p.scaled*p.scaled))/33554432 ≤ 1 := (div_le_one (by norm_num)).mpr room'
        linarith
      have wideR : ((b.half : ℤ):ℝ)*(1+σ/2) ≤ (p.edge:ℝ)/65536 := by linarith
      obtain ⟨A, memA, vx, hx⟩ := axis_scaled (cells := b.P/2*b.w) (last := b.P/2*b.w-b.P/2) (by omega) botX
        (by rw [Nat.cast_sub cellsX, castHalf]; linarith) low roomR wideR
      obtain ⟨D, memD, vy, hy⟩ := axis_scaled (cells := b.P*b.B) (last := b.P*b.B-b.P) (by omega) botY
        (by rw [Nat.cast_sub (by omega)]; linarith) low roomR wideR
      exact ⟨A, memA, D, memD, vx, vy, hx, hy⟩
    · rw [decide_eq_false small]
      have hσ : 0 < σ := by
        have more : (1:ℝ) ≤ k := by exact_mod_cast (show 1 ≤ k by omega)
        linarith
      obtain ⟨A, memA, vx, hx⟩ := axis_plain (h := b.half) (edge := p.edge) (cells := b.P/2*b.w) (last := b.P/2*b.w-b.P/2) (by omega) (hr.le.trans botX) topX hσ
      obtain ⟨D, memD, vy, hy⟩ := axis_plain (h := b.half) (edge := p.edge) (cells := b.P*b.B) (last := b.P*b.B-b.P) (by omega) (hr.le.trans botY) (by linarith) hσ
      exact ⟨A, memA, D, memD, vx, vy, hx, hy⟩
  obtain ⟨A, memA, D, memD, vx, vy, ⟨hx, validX, liveX, startX⟩, hy, validY, liveY, startY⟩ := pair
  -- its root was searched
  obtain ⟨i, place⟩ := List.mem_iff_getElem?.mp memA
  have short := (List.getElem?_eq_some_iff.mp place).1
  have bound := axes_length (decide (k < p.scaled)) (b.P/2*b.w) (b.P/2*b.w-b.P/2)
  have double : b.P*b.w = 2*(b.P/2*b.w) := by rw [← mul_assoc, ← even]
  have task := Board.task_of_parts hR runs hk (i := i) (by omega)
  unfold Board.task at task
  rw [place] at task
  have run := List.all_eq_true.mp task D memD
  have frame : Frame b ((p.edge:ℝ)/65536) A D tile σ vx vy := ⟨pos, sin, low, high, hx, hy, validX, validY⟩
  refine b.solve_sound shape hedge frame ⟨validX, liveX, ?_, ?_⟩ ⟨validY, liveY, ?_, ?_⟩ p.fuel _ _ _ _ run (by positivity) band startX startY
  · rw [← hx]; exact wall _ x0
  · rw [← hx]
    have far := wall ((b.w:ℝ)-tile.x) (by have x1' : tile.x ≤ (b.w:ℝ) - (Real.cos tile.angle + Real.sin tile.angle)/2 := x1; linarith)
    push_cast
    rwa [mul_sub] at far
  · rw [← hy]; exact wall _ y0
  · rw [← hy]
    have far := wall ((b.B:ℝ)-tile.y) (by have y1' : tile.y ≤ (b.B:ℝ) - (Real.cos tile.angle + Real.sin tile.angle)/2 := y1; linarith)
    push_cast
    rwa [mul_sub] at far

/-- **The tests decide a rectangle**: `A < w` and `B' < B` leave room for at most `w B - d - 1` unit squares. -/
theorem Board.bothShorter (b : Board) (p : Plan) {d R : ℕ} (few : d < b.w*b.B) (ready : b.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, b.part p R r = true) :
    BothShorter b.w b.B d := (b.cover p ready hR runs).bothShorter few

#print axioms Board.solve_sound
#print axioms Board.cover
#print axioms Board.bothShorter

end SqPack.O1.Tangent
