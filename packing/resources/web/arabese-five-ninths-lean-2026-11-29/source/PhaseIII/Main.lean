module

public import PhaseIII.Resolution
public import PhaseIII.Fraction
public import PhaseIII.Statement

@[expose] public section

open PackingAudit MeasureTheory Complex

namespace PackingPhaseIII

/-- Unrestricted geometric waste theorem. Each independently rotated and
translated physical unit square is contained in the container, and the
interiors are pairwise disjoint, as specified by Packing. -/
theorem unrestricted_five_ninths :
    ∀ δ : ℝ, 0<δ → δ≤1/2 → ∃ c > (0:ℝ), ∃ L₀ > (0:ℝ),
      ∀ L : ℝ, L₀≤L → δ≤Int.fract L → Int.fract L≤1-δ →
        ∀ n : ℕ, Packing L n → c*L^(5/9:ℝ)≤L^2-n := by
  intro δ positive half
  obtain ⟨e,ep,force⟩ := wall_mismatch positive half
  let a := min (e/finalScale) (1/64)
  have ap : 0<a := lt_min (div_pos ep finalScale_pos) (by norm_num)
  obtain ⟨K,ε,t,k1,εp,tp,small⟩ := small_error a ap
  refine ⟨t/2,by positivity,max 1 ((2/t)^18),lt_of_lt_of_le zero_lt_one (le_max_left _ _),?_⟩
  intro L large low high n P
  have hL : 1≤L := (le_max_left _ _).trans large
  have lp : 0<L := by linarith
  let x := L^(1/18:ℝ)
  let S := Real.sqrt L
  let w := 1+waste L n/S
  have xp : 0<x := Real.rpow_pos_of_pos lp _
  have x1 : 1≤x := Real.one_le_rpow hL (by norm_num)
  have sp : 0<S := Real.sqrt_pos_of_pos lp
  have S1 : 1≤S := by change 1≤Real.sqrt L; simpa using Real.sqrt_le_sqrt hL
  have sqL : S^2=L := Real.sq_sqrt lp.le
  have powers := exponent_conversion lp
  have xS : x^9=S := powers.2.1
  have xL : x^18=L := powers.2.2
  have output : x*S=L^(5/9:ℝ) := powers.1
  have start : 2/t≤x := le_of_pow_le_pow_left₀ (by norm_num : 18≠0) xp.le (xL ▸ (le_max_right _ _).trans large)
  have tx := (div_le_iff₀ tp).mp start
  have W0 : 0≤waste L n := sub_nonneg.mpr (packing_count P lp.le)
  have w1 : 1≤w := by dsimp [w]; linarith only [div_nonneg W0 sp.le]
  have wp : 0<w := by linarith
  have loss : waste L n≤S*w := by dsimp [w]; field_simp; nlinarith only [sp]
  by_contra! failure
  change waste L n<t/2*L^(5/9:ℝ) at failure
  rw [←output] at failure
  have W : waste L n/S<t/2*x := (div_lt_iff₀ sp).mpr (failure.trans_eq (by ring))
  have smallw : w≤t*x := by dsimp [w]; linarith only [tx,W]
  obtain ⟨d1,_,ηp,ηh,cost⟩ := small x w x1 w1 smallw
  let D := K*w^3
  let η := ε/(D*w^3)
  change 1≤D at d1
  change 0<η at ηp
  change η<1/16 at ηh
  change w^2*(w/D+(D*w^2+w)/x^9+(w/x^9+w^2/(x^9)^2)/η+1/((x^9)^2*η^2)+η*D*w+η)<a at cost
  rw [xS] at cost
  have form : w/D+(D*w^2+w)/S+(w/S+w^2/S^2)/η+1/(S^2*η^2)+η*D*w+η=errorBudget S w D η+η := by
    dsimp [errorBudget]; ring
  rw [form] at cost
  have dp : 0<D := by linarith
  have term := (budget_components sp wp dp ηp).2.1
  have w2 : 1≤w^2 := by nlinarith only [w1,sq_nonneg (w-1)]
  have raw : D/S≤D*w^2/S := div_le_div_of_nonneg_right (le_mul_of_one_le_right dp.le w2) sp.le
  have en : 0≤errorBudget S w D η := (by positivity : 0≤D*w^2/S).trans term
  have lim := (raw.trans term).trans ((le_add_of_nonneg_right ηp.le).trans (le_mul_of_one_le_left (add_nonneg en ηp.le) w2))
  have ds : D/S≤1/64 := (lim.trans cost.le).trans (min_le_right _ _)
  have cap : 2*D/S≤1/16 := calc
    _ = 2*(D/S) := by ring
    _ ≤ 2*(1/64) := mul_le_mul_of_nonneg_left ds (by norm_num)
    _ ≤ _ := by norm_num
  have estimate := geometric_obstruction P hL S1 w1 d1 ηp (by linarith) sqL loss cap
  have small' := (lt_of_lt_of_le cost (show a≤e/finalScale from min_le_left _ _))
  exact (not_lt_of_ge ((force L low high).trans estimate)) (by
    have z := (lt_div_iff₀ finalScale_pos).mp small'
    linarith only [z])

theorem geometric_lower_bound : GeometricLowerBound := unrestricted_five_ninths
theorem minimum_waste_lower_bound : PackingAudit.PrincipalClaim := same_target.mp geometric_lower_bound

end PackingPhaseIII
