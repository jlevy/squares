module

public import Mathlib.MeasureTheory.Group.Integral
public import Mathlib.MeasureTheory.Measure.Lebesgue.Complex
public import Mathlib.MeasureTheory.Integral.IntervalIntegral.IntegrationByParts
public import Mathlib.Tactic.LinearCombination
public import Mathlib.MeasureTheory.Integral.Prod
public import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
public import Mathlib.Analysis.SpecialFunctions.Pow.Real
public import Mathlib.Analysis.Complex.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp

@[expose] public section

open Complex MeasureTheory
open scoped BigOperators

namespace PackingAudit

structure Tile where
  center : ℂ
  direction : ℂ
  unit : ‖direction‖ = 1

def Tile.point (q : Tile) (x y : ℝ) : ℂ :=
  q.center + q.direction * (x + y * I)

def Tile.closed (q : Tile) : Set ℂ :=
  {p | ∃ x y : ℝ, |x| ≤ 1/2 ∧ |y| ≤ 1/2 ∧ p = q.point x y}

def Tile.inside (q : Tile) : Set ℂ :=
  {p | ∃ x y : ℝ, |x| < 1/2 ∧ |y| < 1/2 ∧ p = q.point x y}

structure Packing (L : ℝ) (n : ℕ) where
  tile : Fin n → Tile
  contained : ∀ i, (tile i).closed ⊆ {p : ℂ | 0 ≤ p.re ∧ p.re ≤ L ∧ 0 ≤ p.im ∧ p.im ≤ L}
  separate : ∀ i j, i ≠ j → Disjoint (tile i).inside (tile j).inside

def waste (L : ℝ) (n : ℕ) := L^2 - n

noncomputable def minimumWaste (L : ℝ) :=
  sInf {v | ∃ n : ℕ, Nonempty (Packing L n) ∧ v = waste L n}

def PrincipalClaim : Prop :=
  ∀ δ : ℝ, 0 < δ → δ ≤ 1/2 → ∃ c > (0 : ℝ), ∃ L₀ > (0 : ℝ),
    ∀ L : ℝ, L₀ ≤ L → δ ≤ Int.fract L → Int.fract L ≤ 1-δ →
      c * L ^ (5/9 : ℝ) ≤ minimumWaste L

theorem unitSymbol (k : ℝ) :
    (∫ x in -(1/2 : ℝ)..1/2, cexp (((x*k : ℝ) : ℂ) * I)) =
      (Real.sinc (k/2) : ℂ) := by
  by_cases hk : k = 0
  · simp [hk, Real.sinc]; norm_num
  rw [intervalIntegral.integral_comp_mul_right (fun t : ℝ => cexp (t * I)) hk]
  rw [show -(1/2 : ℝ)*k = -(k/2) by ring, show (1/2 : ℝ)*k = k/2 by ring,
    integral_exp_mul_I_eq_sinc, Complex.real_smul]
  push_cast
  field_simp [Complex.ofReal_ne_zero.mpr hk]

/-- Pullback to centered unit edge coordinates. a and b are the two real frequency
projections (including the angular frequency). Translation gives an external phase. -/
theorem tileSymbol (a b : ℝ) :
    (∫ x in -(1/2 : ℝ)..1/2, ∫ y in -(1/2 : ℝ)..1/2,
      cexp (((x*a+y*b : ℝ) : ℂ) * I)) =
        (Real.sinc (a/2) : ℂ) * (Real.sinc (b/2) : ℂ) := by
  simp_rw [Complex.ofReal_add, add_mul, Complex.exp_add,
    intervalIntegral.integral_const_mul, unitSymbol, intervalIntegral.integral_mul_const, unitSymbol]

theorem deficit (z v : ℂ) (hz : ‖z‖ = 1) (hv : ‖v‖ = 1) :
    1 - (z*v).re ≤ 2*(1-z.re) + 2*(1-v.re) := by
  have h (u : ℂ) (hu : ‖u‖ = 1) : u.re*u.re + u.im*u.im = 1 := by
    simp [← Complex.normSq_apply, Complex.normSq_eq_norm_sq, hu]
  rw [Complex.mul_re]
  nlinarith [h z hz, h v hv, sq_nonneg (2-z.re-v.re), sq_nonneg (z.im-v.im)]

private theorem orient (z : ℂ) : ∃ a : ℂ, ‖a‖ = 1 ∧ (z*a).re = ‖z‖ := by
  by_cases h : z = 0
  · exact ⟨1, norm_one, by simp [h]⟩
  have hn := norm_ne_zero_iff.mpr h
  refine ⟨(starRingEnd ℂ z) / (‖z‖ : ℂ), ?_, ?_⟩
  · simp [hn]
  · rw [← mul_div_assoc, Complex.mul_conj', ← Complex.ofReal_pow, Complex.div_ofReal_re]
    simp [pow_two, hn]

noncomputable def moment {n : ℕ} (w : Fin n → ℝ) (z : Fin n → ℂ) := ∑ i, (w i : ℂ)*z i

private theorem moment_rotate {n : ℕ} (w : Fin n → ℝ) (z : Fin n → ℂ) (a : ℂ) :
    moment w (fun i => z i*a) = moment w z*a := by
  simp [moment, Finset.sum_mul, mul_assoc]

private theorem moment_re {n : ℕ} (w : Fin n → ℝ) (z : Fin n → ℂ) :
    (moment w z).re = ∑ i, w i*(z i).re := by simp [moment, Complex.re_sum, Complex.mul_re]

theorem common_weights {n : ℕ} (w : Fin n → ℝ) (z v : Fin n → ℂ)
    (hw : ∀ i, 0 ≤ w i) (ht : ∑ i, w i ≤ 1)
    (hz : ∀ i, ‖z i‖ = 1) (hv : ∀ i, ‖v i‖ = 1) :
    1 - ‖moment w (fun i => z i*v i)‖ ≤
      2*(1-‖moment w z‖) + 2*(1-‖moment w v‖) := by
  obtain ⟨a, ha, hza⟩ := orient (moment w z)
  obtain ⟨b, hb, hvb⟩ := orient (moment w v)
  have hp (i : Fin n) := mul_le_mul_of_nonneg_left
    (deficit (z i*a) (v i*b) (by simp [hz, ha]) (by simp [hv, hb])) (hw i)
  have H := Finset.sum_le_sum (s := Finset.univ) (fun i _ => hp i)
  have iden (i : Fin n) : z i*a*(v i*b) = (z i*v i)*(a*b) := by ring
  simp_rw [iden, mul_add, mul_sub, mul_one, show ∀ x y : ℝ, x * (2*y) = 2*(x*y) by intros; ring,
    Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum] at H
  have R (t : Fin n → ℂ) (d : ℂ) :
      (∑ i, w i*(t i*d).re) = (moment w t*d).re :=
    (moment_re w (fun i => t i*d)).symm.trans (congrArg Complex.re (moment_rotate w t d))
  rw [R z a, R v b, hza, hvb, R (fun i => z i*v i) (a*b)] at H
  have bound := Complex.re_le_norm (moment w (fun i => z i*v i)*(a*b))
  rw [norm_mul, norm_mul, ha, hb, one_mul, mul_one] at bound
  simp only [← Finset.sum_mul] at H
  linarith

theorem resolution_barrier (g d e : ℝ) (cutoff : 3*g ≤ d)
    (commutator : d+3*g ≤ e) (gradient : e ≤ 1/2-3*g) : g ≤ 1/18 := by linarith

#print axioms unitSymbol
#print axioms tileSymbol
#print axioms common_weights
#print axioms resolution_barrier
/-- One constant-coefficient piece of a row. Conditional only on the ordinary
derivative of the test field, with the residual computed from that field. -/
theorem transport_piece (a b k : ℝ) (hab : a ≤ b) (u du : ℝ → ℂ)
    (hd : ∀ x, HasDerivAt u (du x) x) (hc : Continuous du) :
    ‖u a‖ - ‖u b‖ ≤ ∫ x in a..b, ‖du x + (k : ℂ)*I*u x‖ := by
  let g := fun x : ℝ => cexp ((k : ℂ)*I*x)
  have hg (x : ℝ) : HasDerivAt g (g x * ((k : ℂ)*I)) x := by
    apply (Complex.hasDerivAt_exp _).comp x
    simpa using ((hasDerivAt_id (x : ℂ)).const_mul ((k : ℂ)*I)).comp_ofReal
  have hn (x : ℝ) : ‖g x‖ = 1 := by simp [g, Complex.norm_exp, Complex.mul_re]
  have hu : Continuous u := continuous_iff_continuousAt.mpr fun x => (hd x).continuousAt
  have hg' : Continuous g := continuous_iff_continuousAt.mpr fun x => (hg x).continuousAt
  let R := fun x : ℝ => du x + (k : ℂ)*I*u x
  have hR : Continuous R := hc.add (continuous_const.mul hu)
  have integ := intervalIntegral.integral_eq_sub_of_hasDerivAt
    (a := a) (b := b) (f := fun x => g x * u x) (f' := fun x => g x * R x)
    (fun x _ => by convert (hg x).mul (hd x) using 1; dsimp [R]; ring)
    ((hg'.mul hR).intervalIntegrable _ _)
  have bound := intervalIntegral.norm_integral_le_integral_norm (f := fun x => g x * R x)
    (μ := volume) hab
  rw [integ] at bound
  simp only [norm_mul, hn, one_mul] at bound
  have rev := norm_sub_norm_le (g a * u a) (g b * u b)
  rw [norm_sub_rev] at rev
  simpa [hn] using rev.trans bound

/-- Arbitrary measurable restriction, e.g. area restricted to the selected interior rows.
The larger global maximum of beta never enters. d is the mixed modulus and
A and B are the two marginal deficits. -/
theorem selected_integral {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (β d A B : X → ℝ) (cap : ℝ) (hc : 0 ≤ cap)
    (hb : ∀ x, 0 ≤ β x ∧ β x ≤ cap) (hd : ∀ x, d x ≤ 1)
    (coh : ∀ x, 1-d x ≤ 2*(A x+B x))
    (hi : Integrable β μ) (hm : Integrable (fun x => β x*d x) μ)
    (hA : Integrable A μ) (hB : Integrable B μ) :
    ∫ x, β x ∂μ ≤ (∫ x, β x*d x ∂μ) + (2*cap)*((∫ x, A x ∂μ)+(∫ x, B x ∂μ)) := by
  have hh := integral_mono hi (hm.add ((hA.add hB).const_mul (2*cap))) (fun x => by
    change β x ≤ β x*d x + (2*cap)*(A x+B x)
    nlinarith [mul_le_mul_of_nonneg_right (hb x).2 (sub_nonneg.mpr (hd x)),
      mul_le_mul_of_nonneg_left (coh x) hc])
  change (∫ x, β x ∂μ) ≤ (∫ x, β x*d x + (2*cap)*(A x+B x) ∂μ) at hh
  have hj : Integrable (fun x => (2*cap)*(A x+B x)) μ := (hA.add hB).const_mul _
  rw [integral_add hm hj, integral_const_mul, integral_add hA hB] at hh
  exact hh

/-- Algebra of the complete error budget, with S = sqrt L. -/
theorem error_substitution (w S K ε : ℝ) (hw : w ≠ 0) (hS : S ≠ 0) (hK : K ≠ 0) (hε : ε ≠ 0) :
    let D := K*w^3
    let η := ε/(D*w^3)
    w^2*(w/D+(D*w^2+w)/S+(w/S+w^2/S^2)/η+1/(S^2*η^2)+η*D*w+η)
      = 1/K+ε+ε/(K*w^4)+(K*w^7+w^3+(K/ε)*w^9)/S+
          ((K/ε)*w^10+(K/ε)^2*w^14)/S^2 := by
  dsimp
  field_simp
  ring

#print axioms transport_piece
#print axioms selected_integral
#print axioms error_substitution

/-- Integrated smoothing commutator for a shift distribution ν. An absolute
translation estimate for β can be inserted on the right after Fubini. -/
theorem commutator {X : Type*} [MeasurableSpace X] [Sub X] (μ ν : Measure X)
    [SFinite μ] [SFinite ν] (β : X → ℝ) (m : X → ℂ) (hm : ∀ x, ‖m x‖ ≤ 1)
    (hi : ∀ x, Integrable (fun t => (β (x-t) : ℂ)*m (x-t)) ν)
    (hj : ∀ x, Integrable (fun t => m (x-t)) ν)
    (hk : ∀ x, Integrable (fun t => |β (x-t)-β x|) ν)
    (hp : Integrable (fun p : X × X => |β (p.1-p.2)-β p.1|) (μ.prod ν)) :
    (∫ x, ‖(∫ t, (β (x-t) : ℂ)*m (x-t) ∂ν) - (β x : ℂ)*(∫ t, m (x-t) ∂ν)‖ ∂μ)
      ≤ ∫ t, ∫ x, |β (x-t)-β x| ∂μ ∂ν := by
  rw [← integral_integral_swap (f := fun x t => |β (x-t)-β x|) hp]
  apply integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _) hp.integral_prod_left
  apply Filter.Eventually.of_forall
  intro x
  change ‖(∫ t, (β (x-t) : ℂ)*m (x-t) ∂ν) - (β x : ℂ)*(∫ t, m (x-t) ∂ν)‖ ≤ _
  rw [← integral_const_mul, ← integral_sub (hi x) ((hj x).const_mul _)]
  refine (norm_integral_le_integral_norm _).trans ?_
  apply integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _) (hk x)
  apply Filter.Eventually.of_forall
  intro t
  change ‖(β (x-t) : ℂ)*m (x-t) - (β x : ℂ)*m (x-t)‖ ≤ |β (x-t)-β x|
  rw [← sub_mul, ← Complex.ofReal_sub, norm_mul, Complex.norm_real, Real.norm_eq_abs]
  exact mul_le_of_le_one_right (abs_nonneg _) (hm _)

#print axioms commutator
/-- A finite dominance estimate for every remaining monomial at the critical
resolution, with x = L^(1/18). -/
theorem power_cost (w x : ℝ) (hx : 1 ≤ x) (hw : 0 ≤ w) (hwx : w ≤ x)
    (j k : ℕ) (hjk : j+1 ≤ k) : w^(j+1)/x^k ≤ w/x := by
  have hx' : 0 < x := by linarith
  apply (div_le_div_iff₀ (pow_pos hx' _) hx').mpr
  calc
    w^(j+1)*x = w*(w^j*x) := by ring
    _ ≤ w*(x^j*x) := by gcongr
    _ = w*x^(j+1) := by ring
    _ ≤ w*x^k := by gcongr

theorem exponent_conversion {L : ℝ} (hL : 0 < L) :
    L^(1/18 : ℝ)*Real.sqrt L = L^(5/9 : ℝ) ∧
    (L^(1/18 : ℝ))^9 = Real.sqrt L ∧ (L^(1/18 : ℝ))^18 = L := by
  rw [Real.sqrt_eq_rpow, ← Real.rpow_add hL]
  constructor
  · norm_num
  · constructor
    · rw [← Real.rpow_mul_natCast hL.le]; norm_num
    · rw [← Real.rpow_mul_natCast hL.le]; norm_num

theorem physical_tile_symbol (q : Tile) (p r : ℝ) :
  (∫ x in -(1/2 : ℝ)..1/2, ∫ y in -(1/2 : ℝ)..1/2,
    cexp (((p*(q.point x y).re + r*(q.point x y).im : ℝ) : ℂ)*I)) =
  cexp (((p*q.center.re+r*q.center.im : ℝ) : ℂ)*I) *
    ((Real.sinc ((p*q.direction.re+r*q.direction.im)/2) : ℂ) *
    (Real.sinc ((-p*q.direction.im+r*q.direction.re)/2) : ℂ)) := by
  rw [← tileSymbol]
  simp_rw [← intervalIntegral.integral_const_mul]
  apply intervalIntegral.integral_congr
  intro x _
  apply intervalIntegral.integral_congr
  intro y _
  dsimp only
  rw [← Complex.exp_add, ← add_mul, ← Complex.ofReal_add]
  congr 3
  simp [Tile.point, Complex.mul_re, Complex.mul_im]
  ring

#print axioms physical_tile_symbol
#print axioms exponent_conversion
#print axioms power_cost
/-- L1 bound for superposition. ν can be physical area restricted to the void,
or counting measure times tile-coordinate area in the integrated Taylor error. -/
theorem superposition {X Y : Type*} [MeasurableSpace X] [MeasurableSpace Y]
    (μ : Measure X) (ν : Measure Y) [SFinite μ] [IsFiniteMeasure ν]
    (k : X → Y → ℂ) (phase : Y → ℂ) (hphase : ∀ t, ‖phase t‖ ≤ 1)
    (hk : ∀ x, Integrable (fun t => ‖k x t‖) ν)
    (hp : Integrable (fun p : X × Y => ‖k p.1 p.2‖) (μ.prod ν))
    (c : ℝ) (hbound : ∀ t, (∫ x, ‖k x t‖ ∂μ) ≤ c) :
    (∫ x, ‖∫ t, phase t * k x t ∂ν‖ ∂μ) ≤ (ν Set.univ).toReal * c := by
  calc
    _ ≤ ∫ x, ∫ t, ‖k x t‖ ∂ν ∂μ := by
      apply integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _) hp.integral_prod_left
      apply Filter.Eventually.of_forall
      intro x
      refine (norm_integral_le_integral_norm _).trans ?_
      apply integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _) (hk x)
      apply Filter.Eventually.of_forall
      intro t
      exact (norm_mul _ _).le.trans (mul_le_of_le_one_left (norm_nonneg _) (hphase t))
    _ = ∫ t, ∫ x, ‖k x t‖ ∂μ ∂ν := integral_integral_swap hp
    _ ≤ ∫ _ : Y, c ∂ν := integral_mono hp.integral_prod_right (integrable_const _) hbound
    _ = _ := by simp [Measure.real, smul_eq_mul]

#print axioms superposition
noncomputable def carrier (c : ℂ) (x : ℝ) := cexp (c*x)
noncomputable def measured (c : ℂ) (f : ℝ → ℂ) := ∫ x in (0:ℝ)..1, carrier c x*f x

private theorem one_wall_balance (c : ℂ) (f df : ℝ → ℂ)
    (h : ∀ x, HasDerivAt f (df x) x) (hc : Continuous df) :
    c*measured c f + measured c df = cexp c*f 1 - f 0 := by
  have he (x : ℝ) : HasDerivAt (carrier c) (c * carrier c x) x := by
    rw [mul_comm c (carrier c x)]
    apply (Complex.hasDerivAt_exp _).comp x
    simpa using ((hasDerivAt_id (x : ℂ)).const_mul c).comp_ofReal
  have ce : Continuous (carrier c) := continuous_iff_continuousAt.mpr fun x => (he x).continuousAt
  have cf : Continuous f := continuous_iff_continuousAt.mpr fun x => (h x).continuousAt
  have ce' : Continuous (fun x => c*carrier c x) := continuous_const.mul ce
  have H := intervalIntegral.integral_deriv_mul_eq_sub (a := (0:ℝ)) (b := 1)
    (fun x _ => he x) (fun x _ => h x) (ce'.intervalIntegrable _ _) (hc.intervalIntegrable _ _)
  rw [intervalIntegral.integral_add (f := fun x => c * carrier c x * f x) (g := fun x => carrier c x * df x) ((ce'.mul cf).intervalIntegrable _ _) ((ce.mul hc).intervalIntegrable _ _)] at H
  simp_rw [mul_assoc c] at H
  rw [intervalIntegral.integral_const_mul] at H
  simpa [measured, carrier] using H

/-- Two integrations by parts with c=i*2*pi*L in the application. Multiplying
the formula for the integral by L leaves O(1/L) times derivative terms. -/
theorem full_wall_balance (c : ℂ) (f df ddf : ℝ → ℂ)
    (h : ∀ x, HasDerivAt f (df x) x) (hd : ∀ x, HasDerivAt df (ddf x) x)
    (hc : Continuous ddf) :
    c^2*measured c f = c*(cexp c * f 1-f 0) -
       (cexp c * df 1-df 0) + measured c ddf := by
  have h₁ := one_wall_balance c f df h (continuous_iff_continuousAt.mpr fun x => (hd x).continuousAt)
  have h₂ := one_wall_balance c df ddf hd hc
  linear_combination c*h₁-h₂

#print axioms full_wall_balance
/-- The three actual integrals of the piecewise-constant phases against any
positive spatial probability law, allowing voids of arbitrary mass. -/
theorem cell_coherence {X : Type*} [MeasurableSpace X] (μ : Measure X)
    [IsProbabilityMeasure μ] {n : ℕ} (S : Fin n → Set X)
    (hs : ∀ i, MeasurableSet (S i)) (hdis : Pairwise (fun i j => Disjoint (S i) (S j)))
    (z v : Fin n → ℂ) (hz : ∀ i, ‖z i‖ = 1) (hv : ∀ i, ‖v i‖ = 1) :
    let avg := fun t : Fin n → ℂ => ∫ x, ∑ i, (S i).indicator (fun _ => t i) x ∂μ
    1-‖avg (fun i => z i*v i)‖ ≤ 2*(1-‖avg z‖)+2*(1-‖avg v‖) := by
  have h (t : Fin n → ℂ) : (∫ x, ∑ i, (S i).indicator (fun _ => t i) x ∂μ) =
      moment (fun i => μ.real (S i)) t := by
    rw [integral_finset_sum _ (fun i _ => (integrable_const (t i)).indicator (hs i))]
    simp [moment, integral_indicator_const, hs, Complex.real_smul]
  dsimp only
  simp_rw [h]
  apply common_weights _ _ _ (fun _ => measureReal_nonneg) _ hz hv
  rw [← measureReal_iUnion_fintype hdis hs, ← probReal_univ (μ := μ)]
  exact measureReal_mono (Set.subset_univ _)

/-- Sum across all constant pieces of any cut row, up to any endpoint.
Inserting a query point into the partition gives the interior bound. -/
theorem transport_row (t k : ℕ → ℝ) (ht : Monotone t) (u du : ℝ → ℂ)
    (hd : ∀ x, HasDerivAt u (du x) x) (hc : Continuous du) (n : ℕ) :
    ‖u (t 0)‖ - ‖u (t n)‖ ≤ ∑ i ∈ Finset.range n, ∫ x in t i..t (i+1),
      ‖du x + (k i : ℂ)*I*u x‖ := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ]
    have piece := transport_piece (t n) (t (n+1)) (k n) (ht (Nat.le_succ _)) u du hd hc
    linarith

#print axioms cell_coherence
#print axioms transport_row
noncomputable def Tile.rotate (q : Tile) : ℂ ≃ₗᵢ[ℝ] ℂ where
  toFun z := q.direction*z
  invFun z := q.direction⁻¹*z
  left_inv z := by
    have hn : q.direction ≠ 0 := fun h => by simpa [h] using q.unit
    simp [hn]
  right_inv z := by
    have hn : q.direction ≠ 0 := fun h => by simpa [h] using q.unit
    simp [hn]
  map_add' := mul_add _
  map_smul' r z := by simp [Complex.real_smul]; ring
  norm_map' z := by simp [q.unit]

noncomputable def Tile.chart (q : Tile) : (ℝ × ℝ) ≃ᵐ ℂ :=
  (Complex.measurableEquivRealProd.symm.trans q.rotate.toHomeomorph.toMeasurableEquiv).trans
    (MeasurableEquiv.addLeft q.center)

theorem Tile.chart_point (q : Tile) (t : ℝ × ℝ) : q.chart t = q.point t.1 t.2 := by
  change q.center + q.direction*Complex.measurableEquivRealProd.symm t = _
  rw [← Complex.re_add_im (Complex.measurableEquivRealProd.symm t)]
  rfl

theorem Tile.preserves (q : Tile) : MeasurePreserving q.chart volume volume :=
  (measurePreserving_add_left volume q.center).comp (q.rotate.measurePreserving.comp
    (Complex.volume_preserving_equiv_real_prod.symm _))

private def referenceInterval : Set ℝ := Set.Icc (-(1/2)) (1/2)

private theorem closed_image (q : Tile) :
    q.closed = q.chart '' (referenceInterval ×ˢ referenceInterval) := by
  ext z
  constructor
  · rintro ⟨x,y,hx,hy,rfl⟩
    exact ⟨(x,y), ⟨abs_le.mp hx,abs_le.mp hy⟩, q.chart_point _⟩
  · rintro ⟨⟨x,y⟩,⟨hx,hy⟩,rfl⟩
    exact ⟨x,y,abs_le.mpr hx,abs_le.mpr hy,q.chart_point _⟩

theorem actual_tile_integral (q : Tile) (f : ℂ → ℂ) (hf : Continuous f) :
    (∫ z in q.closed, f z) = ∫ x in -(1/2:ℝ)..1/2, ∫ y in -(1/2:ℝ)..1/2, f (q.point x y) := by
  let J := referenceInterval
  have im := closed_image q
  rw [im, q.preserves.setIntegral_image_emb q.chart.measurableEmbedding]
  simp_rw [q.chart_point]
  have hc : Continuous (fun t : ℝ × ℝ => f (q.point t.1 t.2)) := by unfold Tile.point; fun_prop
  change (∫ x in J ×ˢ J, f (q.point x.1 x.2) ∂((volume : Measure ℝ).prod volume)) = _
  dsimp only [J, referenceInterval]
  rw [setIntegral_prod (μ := (volume : Measure ℝ)) (ν := (volume : Measure ℝ)) _ (hc.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc))]
  simp only [intervalIntegral.integral_of_le (by norm_num : -(1/2:ℝ) ≤ 1/2), restrict_Ioc_eq_restrict_Icc]

theorem planar_symbol (q : Tile) (p r : ℝ) :
    (∫ z in q.closed, cexp (((p*z.re+r*z.im : ℝ) : ℂ)*I)) =
    cexp (((p*q.center.re+r*q.center.im : ℝ) : ℂ)*I) *
    ((Real.sinc ((p*q.direction.re+r*q.direction.im)/2) : ℂ) *
     (Real.sinc ((-p*q.direction.im+r*q.direction.re)/2) : ℂ)) := by
  rw [actual_tile_integral q _ (by fun_prop)]
  exact physical_tile_symbol q p r

#print axioms actual_tile_integral
#print axioms planar_symbol
private theorem interior_image (q : Tile) :
    q.inside = q.chart '' (Set.Ioo (-(1/2:ℝ)) (1/2) ×ˢ Set.Ioo (-(1/2:ℝ)) (1/2)) := by
  ext z
  constructor
  · rintro ⟨x,y,hx,hy,rfl⟩
    exact ⟨(x,y), ⟨abs_lt.mp hx,abs_lt.mp hy⟩, q.chart_point _⟩
  · rintro ⟨⟨x,y⟩,⟨hx,hy⟩,rfl⟩
    exact ⟨x,y,abs_lt.mpr hx,abs_lt.mpr hy,q.chart_point _⟩

theorem interior_area (q : Tile) : volume q.inside = 1 := by
  rw [interior_image, ← q.preserves.measure_preimage_emb q.chart.measurableEmbedding,
    Set.preimage_image_eq _ q.chart.injective]
  change (volume.prod volume) _ = _
  rw [Measure.prod_prod, Real.volume_Ioo]
  norm_num

def container (L : ℝ) : Set ℂ := {p | 0 ≤ p.re ∧ p.re ≤ L ∧ 0 ≤ p.im ∧ p.im ≤ L}

theorem container_area (L : ℝ) : volume (container L) = (ENNReal.ofReal L)^2 := by
  have he : container L = Complex.measurableEquivRealProd ⁻¹' (Set.Icc 0 L ×ˢ Set.Icc 0 L) := by
    ext z
    change (0 ≤ z.re ∧ z.re ≤ L ∧ 0 ≤ z.im ∧ z.im ≤ L) ↔
      (0 ≤ z.re ∧ z.re ≤ L) ∧ (0 ≤ z.im ∧ z.im ≤ L)
    simp [and_assoc]
  rw [he]
  rw [Complex.volume_preserving_equiv_real_prod.measure_preimage_emb
    Complex.measurableEquivRealProd.measurableEmbedding]
  change (volume.prod volume) _ = _
  rw [Measure.prod_prod, Real.volume_Icc]
  simp [pow_two]

theorem packing_area {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0 ≤ L) :
    volume.real (container L \ ⋃ i, (P.tile i).inside) = waste L n := by
  have hm (i : Fin n) : MeasurableSet (P.tile i).inside := by
    rw [interior_image, MeasurableEquiv.measurableSet_image]
    exact measurableSet_Ioo.prod measurableSet_Ioo
  have hs (i : Fin n) : (P.tile i).inside ⊆ container L := by
    rintro z ⟨x,y,hx,hy,h⟩
    exact P.contained i ⟨x,y,hx.le,hy.le,h⟩
  rw [measureReal_diff (Set.iUnion_subset hs) (MeasurableSet.iUnion hm)
      (by rw [container_area]; finiteness),
    measureReal_iUnion_fintype P.separate hm (by intro i; simp [interior_area])]
  simp [waste, Measure.real, container_area, ENNReal.toReal_ofReal hL, interior_area]

/-- The model's infimum agrees with the universal-per-packing formulation of
any lower bound. No geometric lower-bound hypothesis is needed for this bridge. -/
theorem minimum_iff (L b : ℝ) (hL : 0 ≤ L) :
    b ≤ minimumWaste L ↔ ∀ n, Packing L n → b ≤ waste L n := by
  let V := {v | ∃ n : ℕ, Nonempty (Packing L n) ∧ v = waste L n}
  have emp : Packing L 0 := ⟨Fin.elim0, fun i => Fin.elim0 i, fun i => Fin.elim0 i⟩
  have ne : V.Nonempty := ⟨_,0,⟨emp⟩,rfl⟩
  have bb : BddBelow V := by
    refine ⟨0, ?_⟩
    rintro _ ⟨n,⟨P⟩,rfl⟩
    rw [← packing_area P hL]
    exact measureReal_nonneg
  change b ≤ sInf V ↔ _
  constructor
  · intro h n P
    exact h.trans (csInf_le bb ⟨n,⟨P⟩,rfl⟩)
  · intro h
    apply le_csInf ne
    rintro _ ⟨n,⟨P⟩,rfl⟩
    exact h n P

#print axioms interior_area
#print axioms packing_area
#print axioms minimum_iff
private theorem tile_included (q : Tile) : q.inside ⊆ q.closed := by
  rintro _ ⟨x,y,hx,hy,rfl⟩
  exact ⟨x,y,hx.le,hy.le,rfl⟩

private theorem interior_measurable (q : Tile) : MeasurableSet q.inside := by
  rw [interior_image, MeasurableEquiv.measurableSet_image]
  exact measurableSet_Ioo.prod measurableSet_Ioo

private theorem tile_ae (q : Tile) : q.inside =ᵐ[volume] q.closed := by
  have area : volume q.closed = 1 := by
    rw [closed_image, ← q.preserves.measure_preimage_emb q.chart.measurableEmbedding,
      Set.preimage_image_eq _ q.chart.injective]
    change (volume.prod volume) _ = _
    rw [Measure.prod_prod]
    simp only [referenceInterval, Real.volume_Icc]
    norm_num
  exact ae_eq_of_subset_of_measure_ge (tile_included q) (by simp [area, interior_area])
    (interior_measurable q).nullMeasurableSet (by simp [area])

private theorem balance_identity {L : ℝ} {n : ℕ} (P : Packing L n)
    (f : ℂ → ℂ) (hf : IntegrableOn f (container L)) :
    (∫ x in container L, f x) - ∑ i, ∫ x in (P.tile i).closed, f x =
      ∫ x in container L \ ⋃ i, (P.tile i).inside, f x := by
  have hs (i : Fin n) := (tile_included (P.tile i)).trans (P.contained i)
  have hm (i : Fin n) := interior_measurable (P.tile i)
  have hi (i : Fin n) := setIntegral_congr_set (f := f) (tile_ae (P.tile i))
  simp_rw [← hi]
  rw [← integral_iUnion_fintype hm P.separate (fun i => hf.mono_set (hs i)),
    setIntegral_sdiff (MeasurableSet.iUnion hm) hf (Set.iUnion_subset hs)]

/-- Exact unsmoothed global balance for arbitrary integrable tests. The
physical kernel-modulated Fourier test is one instance. -/
theorem global_balance {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0 ≤ L)
    (f : ℂ → ℂ) (hf : IntegrableOn f (container L)) (B : ℝ)
    (hB : ∀ x ∈ container L, ‖f x‖ ≤ B) :
    ‖(∫ x in container L, f x) - ∑ i, ∫ x in (P.tile i).closed, f x‖ ≤ B*waste L n := by
  rw [balance_identity P f hf, ← packing_area P hL]
  apply norm_setIntegral_le_of_norm_le_const
  · apply lt_of_le_of_lt (measure_mono Set.diff_subset)
    rw [container_area]
    finiteness
  · exact fun x hx => hB x hx.1

#print axioms global_balance
set_option maxHeartbeats 1000000 in
/-- The Section 2 physical void term, integrated over all macroscopic test
centers. The unnormalized bound W becomes W/L in the manuscript's balance. -/
theorem smoothed_void {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0 ≤ L)
    (K phase : ℂ → ℂ) (hc : Continuous K) (hs : HasCompactSupport K)
    (mass : (∫ x, ‖K x‖) = 1) (hphase : Continuous phase) (hu : ∀ x, ‖phase x‖ ≤ 1) :
    (∫ z, ‖(∫ x in container L, phase x * K (z - x/(L:ℂ))) -
      ∑ i, ∫ x in (P.tile i).closed, phase x * K (z - x/(L:ℂ))‖) ≤ waste L n := by
  let V := container L \ ⋃ i, (P.tile i).inside
  let ν : Measure ℂ := volume.restrict V
  have hcfin : volume (container L) < ⊤ := by rw [container_area]; finiteness
  letI : IsFiniteMeasure (volume.restrict (container L)) := isFiniteMeasure_restrict.mpr hcfin.ne
  letI : IsFiniteMeasure ν := isFiniteMeasure_restrict.mpr
    (lt_of_le_of_lt (measure_mono Set.diff_subset) hcfin).ne
  obtain ⟨B,hB⟩ := hs.exists_bound_of_continuous hc
  have ck (z : ℂ) : Continuous (fun x : ℂ => K (z-x/(L:ℂ))) := by fun_prop
  have hi (z : ℂ) : IntegrableOn (fun x => phase x*K (z-x/(L:ℂ))) (container L) :=
    Integrable.of_bound (hphase.mul (ck z)).aestronglyMeasurable B (Filter.Eventually.of_forall
      fun x => (norm_mul _ _).le.trans ((mul_le_of_le_one_left (norm_nonneg _) (hu x)).trans (hB _)))
  have hk (z : ℂ) : Integrable (fun x => ‖K (z-x/(L:ℂ))‖) ν :=
    Integrable.of_bound (ck z).norm.aestronglyMeasurable B
      (Filter.Eventually.of_forall fun x => by simpa using hB (z-x/(L:ℂ)))
  have htrans (t : ℂ) : (∫ z, ‖K (z-t)‖) = 1 :=
    (integral_sub_right_eq_self (fun z => ‖K z‖) t).trans mass
  have cjoint : Continuous (fun p : ℂ × ℂ => ‖K (p.1-p.2/(L:ℂ))‖) := by fun_prop
  have ik : Integrable K (volume : Measure ℂ) := hc.integrable_of_hasCompactSupport hs
  have hp : Integrable (fun p : ℂ × ℂ => ‖K (p.1-p.2/(L:ℂ))‖) (volume.prod ν) := by
    apply (integrable_prod_iff' (μ := (volume : Measure ℂ)) (ν := ν) cjoint.aestronglyMeasurable).mpr
    constructor
    · exact Filter.Eventually.of_forall fun t => ik.norm.comp_sub_right (t/(L:ℂ))
    · simp only [norm_norm, htrans]
      exact integrable_const _
  simp_rw [fun z => balance_identity P _ (hi z)]
  have H := superposition volume ν (fun z x => K (z-x/(L:ℂ))) phase hu hk hp 1
    (fun x => (htrans _).le)
  have vol : (ν Set.univ).toReal = waste L n := by
    change ((volume.restrict V) Set.univ).toReal = _
    rw [Measure.restrict_apply_univ]
    exact packing_area P hL
  rw [vol, mul_one] at H
  exact H

#print axioms smoothed_void
/-- Uniform epsilon argument for the complete scalar error expression from (5).
x is L^(1/18). No premise refers to a packing or to a residual inequality. -/
theorem small_error (a : ℝ) (ha : 0 < a) : ∃ K ε t : ℝ, 1 ≤ K ∧ 0 < ε ∧ 0 < t ∧
    ∀ x w : ℝ, 1 ≤ x → 1 ≤ w → w ≤ t*x →
    let S := x^9
    let D := K*w^3
    let η := ε/(D*w^3)
    1 ≤ D ∧ 3*D/S < Real.pi/4 ∧ 0 < η ∧ η < 1/16 ∧
      w^2*(w/D+(D*w^2+w)/S+(w/S+w^2/S^2)/η+1/(S^2*η^2)+η*D*w+η) < a := by
  let K := max 1 (8/a)
  let ε := min (a/16) (1/32)
  have hK : 1 ≤ K := le_max_left _ _
  have hKp : 0 < K := by linarith
  have hε : 0 < ε := lt_min (by positivity) (by norm_num)
  have hεa : ε ≤ a/16 := min_le_left _ _
  have hεs : ε ≤ 1/32 := min_le_right _ _
  let C := K + 1 + 2*(K/ε) + (K/ε)^2
  have hC : 0 < C := by dsimp [C]; positivity
  let t := min 1 (min ((a/4)/C) ((Real.pi/16)/K))
  have ht : 0 < t := lt_min zero_lt_one (lt_min (by positivity) (by positivity))
  have ht₁ : t ≤ 1 := min_le_left _ _
  have htC : t*C ≤ a/4 := (le_div_iff₀ hC).mp ((min_le_right _ _).trans (min_le_left _ _))
  have htK : t*K ≤ Real.pi/16 := (le_div_iff₀ hKp).mp ((min_le_right _ _).trans (min_le_right _ _))
  have hinv : 1/K ≤ a/8 := by
    have H := (div_le_iff₀ ha).mp (show 8/a ≤ K from le_max_right _ _)
    apply (div_le_iff₀ hKp).mpr
    linarith
  refine ⟨K, ε, t, hK, hε, ht, ?_⟩
  intro x w hx hw hwt
  have hx' : 0 < x := by linarith
  have hw' : 0 < w := by linarith
  have hwx := hwt.trans (mul_le_of_le_one_left hx'.le ht₁)
  have hr (j k : ℕ) (hj : j+1 ≤ k) : w^(j+1)/x^k ≤ t :=
    (power_cost w x hx hw'.le hwx j k hj).trans ((div_le_iff₀ hx').mpr hwt)
  have hD : 1 ≤ K*w^3 := one_le_mul_of_one_le_of_one_le hK (one_le_pow₀ hw)
  dsimp only
  refine ⟨hD, ?_, by positivity, ?_, ?_⟩
  · have H := mul_le_mul_of_nonneg_left (hr 2 9 (by decide)) hKp.le
    calc
      3*(K*w^3)/x^9 = 3*(K*(w^(2+1)/x^9)) := by ring
      _ ≤ 3*(K*t) := by linarith only [H]
      _ < Real.pi/4 := by nlinarith only [htK, Real.pi_pos]
  · have H : 1 ≤ K*w^3*w^3 := one_le_mul_of_one_le_of_one_le hD (one_le_pow₀ hw)
    exact lt_of_le_of_lt (div_le_self hε.le H) (by linarith : ε < 1/16)
  · rw [error_substitution w (x^9) K ε hw'.ne' (pow_ne_zero _ hx'.ne') hKp.ne' hε.ne']
    have he := div_le_self hε.le (one_le_mul_of_one_le_of_one_le hK (one_le_pow₀ hw (n := 4)))
    have H7 := mul_le_mul_of_nonneg_left (hr 6 9 (by decide)) hKp.le
    have H3 := hr 2 9 (by decide)
    have H9 := mul_le_mul_of_nonneg_left (hr 8 9 (by decide)) (div_nonneg hKp.le hε.le)
    have H10 := mul_le_mul_of_nonneg_left (hr 9 18 (by decide)) (div_nonneg hKp.le hε.le)
    have H14 := mul_le_mul_of_nonneg_left (hr 13 18 (by decide)) (sq_nonneg (K/ε))
    rw [← pow_mul]
    simp only [Nat.reduceMul, add_div, mul_div_assoc]
    dsimp [C] at htC
    linarith

#print axioms small_error
end PackingAudit
