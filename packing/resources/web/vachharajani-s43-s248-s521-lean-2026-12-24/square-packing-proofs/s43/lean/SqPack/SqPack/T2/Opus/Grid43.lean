import SqPack.T2.Opus.Rules43Marks

/-! # The grid of turns of the search for n = 43 (`geom` in `m43/runs/R7/ck.cc`, `geometry` in `m43/ind/chk43.cc`)

`codeGrid`: the integer end normals of the bins satisfy the hypotheses of `Rules43.arcs`; `code_bin`: every tile has a bin; `halfChord_ge_min`,
`halfChord_ge_45`: the lower bounds behind the half-width `h[k]` of the certain chord. Real-number statements; the rounding (always down) is not proved here. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.Rules43

open Real

/-! ## 8. The numbers of `geom`: the grid of the code, every turn has a bin, `h[k]` -/

/-- The vector of `frame(s, Q)`: the turn with half-angle tangent `s / Q`; its length is `Q ^ 2 + s ^ 2`. -/
def frameVec (s Q : ℝ) : Vec := (Q ^ 2 - s ^ 2, 2 * s * Q)

theorem frameVec_sq (s Q : ℝ) : (frameVec s Q).1 ^ 2 + (frameVec s Q).2 ^ 2 = (Q ^ 2 + s ^ 2) ^ 2 := by
  simp only [frameVec]; ring

theorem det_frameVec (s t Q : ℝ) : det (frameVec s Q) (frameVec t Q) = 2 * Q * ((t - s) * (Q ^ 2 + s * t)) := by
  simp only [frameVec, det]; ring

theorem det_frameVec_last (s Q : ℝ) : det (frameVec s Q) (0, Q ^ 2) = (Q - s) * (Q + s) * Q ^ 2 := by
  simp only [frameVec, det]; ring

/-- `norm[k]` for `k ≤ B`: `frame(sg[k], Q)` for `k < B`, and `norm[B]` = `norm[0]` turned by 90 degrees. -/
def codeN (B : ℕ) (Q : ℝ) (s : ℕ → ℝ) (k : ℕ) : Vec := if k < B then frameVec (s k) Q else (0, Q ^ 2)

/-- `len[k]`. -/
def codeLen (B : ℕ) (Q : ℝ) (s : ℕ → ℝ) (k : ℕ) : ℝ := if k < B then Q ^ 2 + s k ^ 2 else Q ^ 2

/-- The middle frame `frame(sg[k] + sg[k + 1], 2 Q)` divided by its length. -/
def codeMu (Q : ℝ) (s : ℕ → ℝ) (k : ℕ) : Vec :=
  ((frameVec (s k + s (k + 1)) (2 * Q)).1 / ((2 * Q) ^ 2 + (s k + s (k + 1)) ^ 2),
    (frameVec (s k + s (k + 1)) (2 * Q)).2 / ((2 * Q) ^ 2 + (s k + s (k + 1)) ^ 2))

theorem codeN_lt {B : ℕ} {Q : ℝ} {s : ℕ → ℝ} {k : ℕ} (h : k < B) : codeN B Q s k = frameVec (s k) Q := if_pos h
theorem codeN_last (B : ℕ) (Q : ℝ) (s : ℕ → ℝ) : codeN B Q s B = (0, Q ^ 2) := if_neg (lt_irrefl B)
theorem codeLen_lt {B : ℕ} {Q : ℝ} {s : ℕ → ℝ} {k : ℕ} (h : k < B) : codeLen B Q s k = Q ^ 2 + s k ^ 2 := if_pos h
theorem codeLen_last (B : ℕ) (Q : ℝ) (s : ℕ → ℝ) : codeLen B Q s B = Q ^ 2 := if_neg (lt_irrefl B)

/-- **The grid of the code**: `sg[0] = 0`, `sg[B] = Q`, `sg` increasing. -/
def codeGrid (B : ℕ) (Q : ℝ) (s : ℕ → ℝ) (hQ : 0 < Q) (h0 : s 0 = 0) (hB : s B = Q)
    (mono : ∀ i j, i ≤ j → j ≤ B → s i ≤ s j) : Grid B where
  n := codeN B Q s
  len := codeLen B Q s
  mu := codeMu Q s
  quad := by
    intro k hk
    have lo : 0 ≤ s k := by linarith [mono 0 k (Nat.zero_le k) hk]
    have hi : s k ≤ Q := by linarith [mono k B hk le_rfl]
    rcases Nat.lt_or_eq_of_le hk with h | h
    · rw [codeN_lt h]
      refine ⟨?_, ?_⟩
      · have k1 := mul_nonneg (by linarith : 0 ≤ Q - s k) (by linarith : 0 ≤ Q + s k)
        change 0 ≤ Q ^ 2 - s k ^ 2
        linarith
      · change 0 ≤ 2 * s k * Q
        exact mul_nonneg (by linarith) hQ.le
    · rw [h, codeN_last]
      exact ⟨le_rfl, sq_nonneg Q⟩
  incr := by
    intro i j hij hj
    have lo : ∀ k ≤ B, 0 ≤ s k := fun k hk => by linarith [mono 0 k (Nat.zero_le k) hk]
    have hi : ∀ k ≤ B, s k ≤ Q := fun k hk => by linarith [mono k B hk le_rfl]
    have a1 := lo i (hij.trans hj)
    have a2 := lo j hj
    have a3 := mono i j hij hj
    have a4 := hi i (hij.trans hj)
    rcases Nat.lt_or_eq_of_le hj with h | h
    · rw [codeN_lt (lt_of_le_of_lt hij h), codeN_lt h, det_frameVec]
      exact mul_nonneg (by linarith) (mul_nonneg (by linarith) (add_nonneg (sq_nonneg Q) (mul_nonneg a1 a2)))
    · rw [h, codeN_last]
      rcases Nat.lt_or_eq_of_le (hij.trans hj) with h' | h'
      · rw [codeN_lt h', det_frameVec_last]
        exact mul_nonneg (mul_nonneg (by linarith) (by linarith)) (sq_nonneg Q)
      · rw [h', codeN_last]
        have z : det ((0, Q ^ 2) : Vec) (0, Q ^ 2) = 0 := by simp only [det]; ring
        exact z.ge
  len_pos := by
    intro k hk
    rcases Nat.lt_or_eq_of_le hk with h | h
    · rw [codeLen_lt h]; exact add_pos_of_pos_of_nonneg (pow_pos hQ 2) (sq_nonneg _)
    · rw [h, codeLen_last]; exact pow_pos hQ 2
  len_sq := by
    intro k hk
    rcases Nat.lt_or_eq_of_le hk with h | h
    · rw [codeN_lt h, codeLen_lt h, frameVec_sq]
    · rw [h, codeN_last, codeLen_last]
      change (0 : ℝ) ^ 2 + (Q ^ 2) ^ 2 = (Q ^ 2) ^ 2
      ring
  mu_le := by
    intro k _
    have hd : 0 < (2 * Q) ^ 2 + (s k + s (k + 1)) ^ 2 :=
      add_pos_of_pos_of_nonneg (pow_pos (by linarith) 2) (sq_nonneg _)
    have e : (codeMu Q s k).1 ^ 2 + (codeMu Q s k).2 ^ 2 = 1 := by
      simp only [codeMu]
      rw [div_pow, div_pow, ← add_div, frameVec_sq, div_self (pow_ne_zero 2 hd.ne')]
    exact e.le

/-- **Every tile has a bin**, for a grid from the direction `(1, 0)` to the direction `(0, 1)` with bins that are not empty. -/
theorem bin_exists {B : ℕ} (G : Grid B) (hB : 0 < B) (hfirst : (G.n 0).2 = 0) (hlast : (G.n B).1 = 0)
    (strict : ∀ k < B, 0 < det (G.n k) (G.n (k + 1))) (S : USq) : ∃ k < B, InBin S (G.n k) (G.n (k + 1)) := by
  obtain ⟨a, hc, hs, _⟩ := exists_quadrant S
  obtain ⟨v, hv⟩ : ∃ v, turn a (dir S) = v := ⟨_, rfl⟩
  rw [hv] at hc hs
  have hstart : 0 ≤ det (G.n 0) v := by
    unfold det
    rw [hfirst, zero_mul, sub_zero]
    exact mul_nonneg (G.quad 0 (Nat.zero_le B)).1 hs
  have hstop : 0 ≤ det v (G.n B) := by
    unfold det
    rw [hlast, mul_zero, sub_zero]
    exact mul_nonneg hc (G.quad B le_rfl).2
  have hstep : ∀ m, m < B → (∃ k < B, 0 ≤ det (G.n k) v ∧ 0 ≤ det v (G.n (k + 1))) ∨ 0 ≤ det (G.n m) v := by
    intro m
    induction m with
    | zero => intro _; exact Or.inr hstart
    | succ m ih =>
      intro hm
      rcases ih (by omega) with h | h
      · exact Or.inl h
      · rcases le_total 0 (det (G.n (m + 1)) v) with h' | h'
        · exact Or.inr h'
        · refine Or.inl ⟨m, by omega, h, ?_⟩
          rw [det_anti]; linarith
  have hfound : ∃ k < B, 0 ≤ det (G.n k) v ∧ 0 ≤ det v (G.n (k + 1)) := by
    rcases hstep (B - 1) (by omega) with h | h
    · exact h
    · refine ⟨B - 1, by omega, h, ?_⟩
      rw [show B - 1 + 1 = B by omega]; exact hstop
  obtain ⟨k, hk, h1, h2⟩ := hfound
  have pos := strict k hk
  have ne := pos.ne'
  refine ⟨k, hk, a, det v (G.n (k + 1)) / det (G.n k) (G.n (k + 1)), det (G.n k) v / det (G.n k) (G.n (k + 1)),
    div_nonneg h2 pos.le, div_nonneg h1 pos.le, ?_⟩
  rw [hv]
  refine Prod.ext ?_ ?_
  · simp only [comb]
    rw [div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, eq_div_iff ne]
    simp only [det]; ring
  · simp only [comb]
    rw [div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, eq_div_iff ne]
    simp only [det]; ring

/-- The same for the grid of the code (`sg` strictly increasing). -/
theorem code_bin {B : ℕ} {Q : ℝ} {s : ℕ → ℝ} (hB : 0 < B) (hQ : 0 < Q) (h0 : s 0 = 0) (hl : s B = Q)
    (mono : ∀ i j, i ≤ j → j ≤ B → s i ≤ s j) (strict : ∀ k < B, s k < s (k + 1)) (S : USq) :
    ∃ k < B, InBin S (codeN B Q s k) (codeN B Q s (k + 1)) := by
  refine bin_exists (codeGrid B Q s hQ h0 hl mono) hB ?_ ?_ ?_ S
  · change (codeN B Q s 0).2 = 0
    rw [codeN_lt hB]
    change 2 * s 0 * Q = 0
    rw [h0]; ring
  · exact congrArg Prod.fst (codeN_last B Q s)
  · intro k hk
    change 0 < det (codeN B Q s k) (codeN B Q s (k + 1))
    have lo : 0 ≤ s k := by linarith [mono 0 k (Nat.zero_le k) hk.le]
    have up := strict k hk
    have hk1 : k + 1 ≤ B := hk
    rcases Nat.lt_or_eq_of_le hk1 with h | h
    · rw [codeN_lt hk, codeN_lt h, det_frameVec]
      have p1 : 0 < Q ^ 2 + s k * s (k + 1) := add_pos_of_pos_of_nonneg (pow_pos hQ 2) (mul_nonneg lo (by linarith))
      exact mul_pos (by linarith) (mul_pos (by linarith) p1)
    · rw [h] at up ⊢
      rw [codeN_lt hk, codeN_last, det_frameVec_last]
      exact mul_pos (mul_pos (by linarith) (by linarith)) (pow_pos hQ 2)

/-- `depth` of `geom` for `CL = D`, before rounding, tile side 1: `n` = the vector of an end frame, `l` = its length. -/
def depth (n : Vec) (l : ℝ) : ℝ := ((n.1 + n.2) * l - ((n.1 + n.2) ^ 2 - l ^ 2)) / (2 * l ^ 2)

theorem depth_le {c s l : ℝ} {n : Vec} (hc : 0 ≤ c) (hs : 0 ≤ s) (hu : c ^ 2 + s ^ 2 = 1) (hp : 0 ≤ n.1) (hq : 0 ≤ n.2)
    (hl : 0 < l) (e : n.1 ^ 2 + n.2 ^ 2 = l ^ 2) (h : c * s * l ^ 2 ≤ n.1 * n.2) : depth n l ≤ (c + s) / 2 - c * s := by
  have hu2 : (c ^ 2 + s ^ 2) * l ^ 2 = l ^ 2 := by rw [hu, one_mul]
  have le1 : (c + s) * l ≤ n.1 + n.2 := by
    by_contra! hh
    have k := mul_self_lt_mul_self (add_nonneg hp hq) hh
    linarith
  have le2 : l ≤ n.1 + n.2 := by
    by_contra! hh
    have k := mul_self_lt_mul_self (add_nonneg hp hq) hh
    linarith [mul_nonneg hp hq]
  have key := mul_nonneg (sub_nonneg.mpr le1)
    (by linarith [mul_nonneg (add_nonneg hc hs) hl.le] : 0 ≤ n.1 + n.2 + (c + s) * l - l)
  have hl2 : (0 : ℝ) < 2 * l ^ 2 := mul_pos (by norm_num) (pow_pos hl 2)
  unfold depth
  rw [div_le_iff₀ hl2]
  linarith

theorem halfChord_turn (S : USq) (a : Quarter) (hc : 0 ≤ (turn a (dir S)).1) (hs : 0 ≤ (turn a (dir S)).2) :
    halfChord S = ((turn a (dir S)).1 + (turn a (dir S)).2) / 2 - (turn a (dir S)).1 * (turn a (dir S)).2 := by
  cases a
  · change 0 ≤ cos S.angle at hc
    change 0 ≤ sin S.angle at hs
    change _ = (cos S.angle + sin S.angle) / 2 - cos S.angle * sin S.angle
    unfold halfChord
    rw [abs_of_nonneg hc, abs_of_nonneg hs]
  · change 0 ≤ -sin S.angle at hc
    change 0 ≤ cos S.angle at hs
    change _ = (-sin S.angle + cos S.angle) / 2 - -sin S.angle * cos S.angle
    unfold halfChord
    rw [abs_of_nonneg hs, abs_of_nonpos (by linarith : sin S.angle ≤ 0)]; ring
  · change 0 ≤ -cos S.angle at hc
    change 0 ≤ -sin S.angle at hs
    change _ = (-cos S.angle + -sin S.angle) / 2 - -cos S.angle * -sin S.angle
    unfold halfChord
    rw [abs_of_nonpos (by linarith : cos S.angle ≤ 0), abs_of_nonpos (by linarith : sin S.angle ≤ 0)]
  · change 0 ≤ sin S.angle at hc
    change 0 ≤ -cos S.angle at hs
    change _ = (sin S.angle + -cos S.angle) / 2 - sin S.angle * -cos S.angle
    unfold halfChord
    rw [abs_of_nonneg hc, abs_of_nonpos (by linarith : cos S.angle ≤ 0)]; ring

/-- **`h[k]`, a bin on one side of 45 degrees**: `halfChord` is at least the smaller `depth` of the two ends. In the code
`n.1 - n.2 = 2 Q ^ 2 - (Q + s) ^ 2` for an end `s`, so `side` holds exactly when the test of the 45 degree bin fails. -/
theorem halfChord_ge_min {S : USq} {n0 n1 : Vec} {l0 l1 : ℝ} (h : InBin S n0 n1) (p0 : 0 < l0) (p1 : 0 < l1)
    (e0 : n0.1 ^ 2 + n0.2 ^ 2 = l0 ^ 2) (e1 : n1.1 ^ 2 + n1.2 ^ 2 = l1 ^ 2) (q0 : 0 ≤ n0.1 ∧ 0 ≤ n0.2)
    (q1 : 0 ≤ n1.1 ∧ 0 ≤ n1.2) (incr : 0 ≤ det n0 n1)
    (side : (n0.2 ≤ n0.1 ∧ n1.2 ≤ n1.1) ∨ (n0.1 ≤ n0.2 ∧ n1.1 ≤ n1.2)) :
    min (depth n0 l0) (depth n1 l1) ≤ halfChord S := by
  obtain ⟨a, α, β, hα, hβ, hc⟩ := h
  have uc : (comb α β n0 n1).1 ^ 2 + (comb α β n0 n1).2 ^ 2 = 1 := by rw [← hc, turn_unit]; exact dir_unit S
  have c0 : 0 ≤ (comb α β n0 n1).1 := by
    simp only [comb]; exact add_nonneg (mul_nonneg hα q0.1) (mul_nonneg hβ q1.1)
  have s0 : 0 ≤ (comb α β n0 n1).2 := by
    simp only [comb]; exact add_nonneg (mul_nonneg hα q0.2) (mul_nonneg hβ q1.2)
  have value := halfChord_turn S a (by rw [hc]; exact c0) (by rw [hc]; exact s0)
  rw [hc] at value
  rw [value]
  have d1 : 0 ≤ det (comb α β n0 n1) n1 := by
    have i : det (comb α β n0 n1) n1 = α * det n0 n1 := by simp only [det, comb]; ring
    rw [i]; exact mul_nonneg hα incr
  have d0 : 0 ≤ det n0 (comb α β n0 n1) := by
    have i : det n0 (comb α β n0 n1) = β * det n0 n1 := by simp only [det, comb]; ring
    rw [i]; exact mul_nonneg hβ incr
  rcases side with ⟨a0, a1⟩ | ⟨a0, a1⟩
  · have o : (comb α β n0 n1).2 ≤ (comb α β n0 n1).1 := by
      simp only [comb]; exact add_le_add (mul_le_mul_of_nonneg_left a0 hα) (mul_le_mul_of_nonneg_left a1 hβ)
    refine (min_le_right _ _).trans (depth_le c0 s0 uc q1.1 q1.2 p1 e1 ?_)
    generalize comb α β n0 n1 = v at *
    have f : 0 ≤ n1.1 * v.1 - n1.2 * v.2 := by
      linarith [mul_le_mul_of_nonneg_right a1 c0, mul_le_mul_of_nonneg_left o q1.2]
    have i : n1.1 * n1.2 - v.1 * v.2 * l1 ^ 2 = (n1.1 * v.1 - n1.2 * v.2) * det v n1 := by
      unfold det; linear_combination (-(n1.1 * n1.2)) * uc + (v.1 * v.2) * e1
    linarith [mul_nonneg f d1]
  · have o : (comb α β n0 n1).1 ≤ (comb α β n0 n1).2 := by
      simp only [comb]; exact add_le_add (mul_le_mul_of_nonneg_left a0 hα) (mul_le_mul_of_nonneg_left a1 hβ)
    refine (min_le_left _ _).trans (depth_le c0 s0 uc q0.1 q0.2 p0 e0 ?_)
    generalize comb α β n0 n1 = v at *
    have f : 0 ≤ n0.2 * v.2 - n0.1 * v.1 := by
      linarith [mul_le_mul_of_nonneg_right a0 c0, mul_le_mul_of_nonneg_left o q0.2]
    have i : n0.1 * n0.2 - v.1 * v.2 * l0 ^ 2 = (n0.2 * v.2 - n0.1 * v.1) * det n0 v := by
      unfold det; linear_combination (-(n0.1 * n0.2)) * uc + (v.1 * v.2) * e0
    linarith [mul_nonneg f d0]

/-- **`h[k]`, the bin of 45 degrees** (and every other bin): `halfChord` is at least `(sqrt 2 - 1) / 2`; the code uses
`707106 - (CL + 1) / 2 = 207106` in units of `10 ^ -6`. -/
theorem halfChord_ge_45 (S : USq) : (√2 - 1) / 2 ≤ halfChord S ∧ (207106 : ℝ) / 1000000 ≤ (√2 - 1) / 2 := by
  have r : √2 * √2 = 2 := Real.mul_self_sqrt (by norm_num)
  have r0 : 0 ≤ √2 := Real.sqrt_nonneg 2
  constructor
  · obtain ⟨a, hc, hs, hh⟩ := exists_quadrant S
    have hu := turn_unit a (dir S)
    rw [dir_unit] at hu
    rw [← hh]
    generalize turn a (dir S) = v at *
    have one1 : 1 ≤ v.1 + v.2 := by
      by_contra! h1
      have k := mul_self_lt_mul_self (add_nonneg hc hs) h1
      linarith [mul_nonneg hc hs]
    have two : v.1 + v.2 ≤ √2 := by
      by_contra! h1
      have k := mul_self_lt_mul_self r0 h1
      linarith [sq_nonneg (v.1 - v.2)]
    have k := mul_nonneg (sub_nonneg.mpr two) (by linarith : 0 ≤ √2 + (v.1 + v.2) - 1)
    linarith
  · have b : (1.414212 : ℝ) ≤ √2 := by
      by_contra! h1
      have k := mul_self_lt_mul_self r0 h1
      rw [r] at k
      norm_num at k
    linarith

end SqPack.T2.Opus.Rules43

#print axioms SqPack.T2.Opus.Rules43.codeGrid
#print axioms SqPack.T2.Opus.Rules43.bin_exists
#print axioms SqPack.T2.Opus.Rules43.code_bin
#print axioms SqPack.T2.Opus.Rules43.depth_le
#print axioms SqPack.T2.Opus.Rules43.halfChord_ge_min
#print axioms SqPack.T2.Opus.Rules43.halfChord_ge_45
