module

public import Audit
public import Mathlib.MeasureTheory.Measure.Lebesgue.Integral

@[expose] public section

open Complex MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

/-- The direction of a nonvertical line, modulo half turns, in slope coordinates. -/
noncomputable def doubled (s : ℝ) : ℂ := (1 + (s : ℂ)*I) / (1 - (s : ℂ)*I)

private theorem den_norm (s : ℝ) : 1 ≤ ‖1 - (s : ℂ)*I‖ := by
  have h := abs_re_le_norm (1 - (s : ℂ)*I)
  simpa using h

private theorem den_ne (s : ℝ) : 1 - (s : ℂ)*I ≠ 0 :=
  norm_pos_iff.mp (lt_of_lt_of_le zero_lt_one (den_norm s))

theorem norm_doubled (s : ℝ) : ‖doubled s‖ = 1 := by
  have h : starRingEnd ℂ (1 - (s : ℂ)*I) = 1 + (s : ℂ)*I := by simp
  rw [doubled, norm_div, ← h, Complex.norm_conj]
  exact div_self (norm_ne_zero_iff.mpr <| den_ne s)

theorem doubled_lipschitz (s t : ℝ) : ‖doubled s - doubled t‖ ≤ 2*|s-t| := by
  have h : (doubled s-doubled t)*(1-(s:ℂ)*I)*(1-(t:ℂ)*I) =
      ((2*(s-t):ℝ):ℂ)*I := by
    have hs : doubled s * (1-(s:ℂ)*I) = 1+(s:ℂ)*I := div_mul_cancel₀ _ (den_ne s)
    have ht : doubled t * (1-(t:ℂ)*I) = 1+(t:ℂ)*I := div_mul_cancel₀ _ (den_ne t)
    push_cast
    linear_combination (1-(t:ℂ)*I)*hs - (1-(s:ℂ)*I)*ht
  have hn := congrArg norm h
  simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs, Complex.norm_I, mul_one,
    abs_of_nonneg (by norm_num : (0:ℝ) ≤ 2)] at hn
  calc ‖doubled s - doubled t‖ ≤ ‖doubled s - doubled t‖ * ‖1 - (s:ℂ)*I‖ :=
         le_mul_of_one_le_right (norm_nonneg _) (den_norm s)
    _ ≤ _ := (le_mul_of_one_le_right (mul_nonneg (norm_nonneg _) (norm_nonneg _)) (den_norm t)).trans hn.le

/-- The fourth harmonic is invariant under changing which edge of the square is used. -/
noncomputable def edgePhase (s : ℝ) := doubled s ^ 2

theorem phase_lipschitz (s t : ℝ) : ‖edgePhase s - edgePhase t‖ ≤ 4*|s-t| := by
  have h := norm_add_le (doubled s) (doubled t)
  rw [norm_doubled, norm_doubled] at h
  rw [edgePhase, edgePhase, sq_sub_sq, norm_mul]
  nlinarith [mul_le_mul (doubled_lipschitz s t) h (norm_nonneg (doubled s + doubled t))
    (mul_nonneg (by norm_num : (0:ℝ) ≤ 2) (abs_nonneg (s-t)))]

/-- The fourth harmonic determined by an edge slope agrees with the tile's intrinsic phase. -/
theorem phase_of_slope (z : ℂ) (hz : ‖z‖ = 1) (hx : z.re ≠ 0) :
    edgePhase (z.im/z.re) = z^4 := by
  have hc : z * starRingEnd ℂ z = 1 := by rw [Complex.mul_conj', hz]; norm_num
  have h : doubled (z.im/z.re) = z^2 := by
    rw [doubled, div_eq_iff (den_ne _)]
    have he : ((z.re : ℂ) + (z.im : ℂ)*I) = z := Complex.re_add_im z
    have hcj : ((z.re : ℂ) - (z.im : ℂ)*I) = starRingEnd ℂ z := by
      simpa [sub_eq_add_neg] using Complex.re_add_im (starRingEnd ℂ z)
    push_cast
    field_simp [hx]
    linear_combination he - z^2 * hcj - z * hc
  rw [edgePhase, h]
  ring

/-- The Euclidean area between two affine graphs on a strip of width h. -/
noncomputable def gap (h a s b t : ℝ) : Set (ℝ × ℝ) :=
  regionBetween (fun x => a+s*x) (fun x => b+t*x) (Set.Icc 0 h)

theorem gap_area (h a s b t : ℝ) (hh : 0 ≤ h) (h0 : a ≤ b) (h1 : a+s*h ≤ b+t*h) :
    (volume (gap h a s b t)).toReal = h*((b-a)+(b+t*h-(a+s*h)))/2 := by
  have ha : Continuous (fun x : ℝ => a+s*x) := by fun_prop
  have hb : Continuous (fun x : ℝ => b+t*x) := by fun_prop
  have hle : ∀ x ∈ Set.Icc 0 h, a+s*x ≤ b+t*x := by
    intro x hx
    by_cases hst : s ≤ t
    · linarith [mul_le_mul_of_nonneg_right hst hx.1]
    · nlinarith [mul_nonneg (sub_nonneg.mpr (le_of_not_ge hst)) (sub_nonneg.mpr hx.2)]
  change ((volume : Measure ℝ).prod volume (regionBetween _ _ _)).toReal = _
  rw [volume_regionBetween_eq_integral (ha.continuousOn.integrableOn_compact isCompact_Icc)
    (hb.continuousOn.integrableOn_compact isCompact_Icc) measurableSet_Icc hle]
  have val : (∫ x in Set.Icc 0 h, ((fun x : ℝ => b+t*x) - (fun x => a+s*x)) x) =
      h*((b-a)+(b+t*h-(a+s*h)))/2 := by
    rw [← restrict_Ioc_eq_restrict_Icc, ← intervalIntegral.integral_of_le hh]
    simp only [Pi.sub_apply]
    have he : (fun x : ℝ => b+t*x-(a+s*x)) = fun x => (b-a)+(t-s)*x := by ext; ring
    rw [he, intervalIntegral.integral_add, intervalIntegral.integral_const,
      intervalIntegral.integral_const_mul, integral_id] <;> first | fun_prop | (simp <;> ring) | apply Continuous.intervalIntegrable; fun_prop
  rw [val, ENNReal.toReal_ofReal (by nlinarith [mul_nonneg hh (add_nonneg (sub_nonneg.mpr h0) (sub_nonneg.mpr h1))])]

theorem gap_pays_phase (h a s b t : ℝ) (hh : 0 ≤ h) (h0 : a ≤ b) (h1 : a+s*h ≤ b+t*h) :
    h^2 * ‖edgePhase s-edgePhase t‖ ≤ 8*(volume (gap h a s b t)).toReal := by
  rw [gap_area h a s b t hh h0 h1]
  have bd := mul_le_mul_of_nonneg_left (phase_lipschitz s t) (sq_nonneg h)
  rcases le_total s t with hs|hs
  · rw [abs_of_nonpos (sub_nonpos.mpr hs)] at bd
    nlinarith [mul_nonneg hh (sub_nonneg.mpr h0)]
  · rw [abs_of_nonneg (sub_nonneg.mpr hs)] at bd
    nlinarith [mul_nonneg hh (sub_nonneg.mpr h1)]

/-- A finite set of projected vertices leaves one of n+1 equal open strips clear,
including when vertices coincide or lie on the subdivision lines. -/
theorem vertex_free_strip {V : Type*} [Fintype V] (x : V → ℝ) (a d : ℝ) (hd : 0 < d) :
    ∃ j : Fin (Fintype.card V + 1), ∀ v,
      x v ∉ Set.Ioo (a+j.val*d) (a+(j.val+1)*d) := by
  classical
  by_contra! hn
  choose v hv using hn
  obtain ⟨i,j,hij,he⟩ := Fintype.exists_ne_map_eq_of_card_lt v (by simp)
  have dis {i j : Fin (Fintype.card V+1)} (h : i < j) (e : v i = v j) : False := by
    have hnat : i.val + 1 ≤ j.val := h
    have hreal : (i.val : ℝ) + 1 ≤ j.val := by exact_mod_cast hnat
    have hi := (hv i).2
    have hj := (hv j).1
    rw [e] at hi
    linarith [mul_le_mul_of_nonneg_right hreal hd.le]
  rcases lt_or_gt_of_ne hij with h|h
  · exact dis h he
  · exact dis h he.symm

/-- Total void area pays the full change of orientation between the first and
last tiles in a sequence of affine gaps across a vertex-free strip. -/
theorem strip_chain (n : ℕ) (h : ℝ) (hh : 0 ≤ h)
    (a s b t : ℕ → ℝ) (phase : ℕ → ℂ) (V : Set (ℝ × ℝ)) (hV : volume V ≠ ⊤)
    (lower : ∀ i < n, a i ≤ b i)
    (upper : ∀ i < n, a i+s i*h ≤ b i+t i*h)
    (entry : ∀ i < n, edgePhase (s i) = phase i)
    (exitPhase : ∀ i < n, edgePhase (t i) = phase (i+1))
    (inside : ∀ i < n, gap h (a i) (s i) (b i) (t i) ⊆ V)
    (separate : (Finset.range n : Set ℕ).PairwiseDisjoint (fun i => gap h (a i) (s i) (b i) (t i))) :
    h^2 * ‖phase 0 - phase n‖ ≤ 8 * volume.real V := by
  let A := fun i => gap h (a i) (s i) (b i) (t i)
  have hm (i : ℕ) : MeasurableSet (A i) := measurableSet_regionBetween (by fun_prop) (by fun_prop) measurableSet_Icc
  have sub : (⋃ i ∈ Finset.range n, A i) ⊆ V := by
    simpa [Set.iUnion_subset_iff] using inside
  have bound := measureReal_mono sub hV
  rw [measureReal_biUnion_finset separate (fun i _ => hm i)
    (fun i hi => (measure_mono (inside i (Finset.mem_range.mp hi))).trans_lt (lt_top_iff_ne_top.mpr hV) |>.ne)] at bound
  have hd := dist_le_range_sum_dist phase n
  simp only [dist_eq_norm] at hd
  calc h^2 * ‖phase 0 - phase n‖ ≤ h^2 * ∑ i ∈ Finset.range n, ‖phase i - phase (i+1)‖ :=
         mul_le_mul_of_nonneg_left hd (sq_nonneg _)
    _ ≤ 8 * ∑ i ∈ Finset.range n, volume.real (A i) := by
         rw [Finset.mul_sum, Finset.mul_sum]
         apply Finset.sum_le_sum
         intro i hi
         have ih := Finset.mem_range.mp hi
         simpa [entry i ih, exitPhase i ih, A, measureReal_def] using
           gap_pays_phase h (a i) (s i) (b i) (t i) hh (lower i ih) (upper i ih)
    _ ≤ _ := by linarith

end PackingPhaseIII
