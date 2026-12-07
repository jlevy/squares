module

public import PhaseIII.Main

@[expose] public section

open PackingAudit

namespace PackingPhaseIII

/-- Every prescribed square-root constant fails at all sufficiently large
half-integer sides, even for the optimal unrestricted packing. -/
theorem half_integer_square_root (C : ℝ) : ∃ k₀ : ℕ, ∀ k : ℕ, k₀≤k →
    let L : ℝ := (k:ℝ)+1/2
    C*Real.sqrt L < minimumWaste L := by
  obtain ⟨c,cp,L₀,lp,lb⟩ := minimum_waste_lower_bound (1/2) (by norm_num) le_rfl
  let a := |C|/c+1
  have ap : 0<a := by dsimp [a]; positivity
  obtain ⟨k₀,h₀⟩ := exists_nat_gt (max L₀ (a^18))
  refine ⟨k₀,?_⟩
  intro k large L
  have kk : (k₀:ℝ)≤k := by exact_mod_cast large
  have hL : L₀≤L := by dsimp [L]; linarith only [le_max_left L₀ (a^18),h₀,kk]
  have hp : 0<L := lp.trans_le hL
  have fract : Int.fract L=1/2 := by
    rw [show L=(k:ℝ)+1/2 from rfl,Int.fract_natCast_add,Int.fract_eq_self.mpr (by constructor <;> norm_num : 0≤(1/2:ℝ) ∧ (1/2:ℝ)<1)]
  have W := lb L hL fract.ge (by rw [fract]; norm_num)
  have powers := exponent_conversion hp
  have x : a≤L^(1/18:ℝ) := le_of_pow_le_pow_left₀ (by norm_num : 18≠0) (Real.rpow_nonneg hp.le _) (by
    rw [powers.2.2]; dsimp [L]; linarith only [le_max_right L₀ (a^18),h₀,kk])
  have hC : C<c*a := by
    dsimp [a]; field_simp; linarith only [le_abs_self C,cp]
  have hu := mul_lt_mul_of_pos_right (hC.trans_le (mul_le_mul_of_nonneg_left x cp.le)) (Real.sqrt_pos_of_pos hp)
  exact hu.trans_le ((show c*L^(1/18:ℝ)*Real.sqrt L=c*L^(5/9:ℝ) by rw [mul_assoc,powers.1]).trans_le W)

end PackingPhaseIII
