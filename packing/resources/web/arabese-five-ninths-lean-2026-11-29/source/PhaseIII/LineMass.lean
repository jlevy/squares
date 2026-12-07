module

public import PhaseIII.Residuals

@[expose] public section

open Set Complex MeasureTheory PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

def lineWindow : Set ℝ := Icc (-1) 2
noncomputable def lineMass (b : Bool) (F : ℂ→ℂ) (y : ℝ) := ∫ x in lineWindow, ‖F (slicePoint b x y)‖
theorem lineMass_nonneg (b : Bool) (F : ℂ→ℂ) (y : ℝ) : 0≤lineMass b F y := integral_nonneg (fun x => norm_nonneg _)
theorem window_length : volume.real lineWindow=3 := by norm_num [lineWindow,measureReal_def,Real.volume_Icc]
theorem window_measure : volume lineWindow≠⊤ := by simp [lineWindow,Real.volume_Icc]

/-- Fubini for all rows or columns of the extended measurement square.
Integrating their restricted costs over any measurable selection costs
at most the whole-plane residual mass. -/
theorem lineMass_global (b : Bool) (F : ℂ→ℂ) (fi : Integrable F) :
    Integrable (lineMass b F) ∧ (∫ y, lineMass b F y)≤∫ z, ‖F z‖ := by
  let f := fun p : ℝ × ℝ => ‖F (slicePoint b p.1 p.2)‖
  let e := Complex.measurableEquivRealProd.symm
  have mp := Complex.volume_preserving_equiv_real_prod.symm
  let g := fun p : ℝ × ℝ => ‖F (e p)‖
  have gi : Integrable g (volume.prod volume) := mp.integrable_comp_of_integrable fi.norm
  have gm : (∫ p, g p ∂(volume.prod volume))=∫ z, ‖F z‖ := mp.integral_comp' (fun z : ℂ => ‖F z‖)
  have reg : Integrable f (volume.prod volume) ∧ (∫ p, f p ∂(volume.prod volume))=∫ z, ‖F z‖ := by
    cases b
    · have eq : f = fun p => g p.swap := by funext p; simp [f,g,e,slicePoint_coordinates]
      rw [eq]
      exact ⟨gi.swap,(integral_prod_swap g).trans gm⟩
    · have eq : f=g := by funext p; simp [f,g,e,slicePoint_coordinates]
      rw [eq]; exact ⟨gi,gm⟩
  let S := lineWindow ×ˢ (univ:Set ℝ)
  have mS : MeasurableSet S := measurableSet_Icc.prod MeasurableSet.univ
  have iS := reg.1.indicator mS
  have slice (y : ℝ) : (∫ x, S.indicator f (x,y))=lineMass b F y := by
    have eq (x : ℝ) : S.indicator f (x,y)=lineWindow.indicator (fun t => f (t,y)) x := by
      by_cases h : x∈lineWindow <;> simp [S,h]
    simp only [eq,integral_indicator (s:=lineWindow) measurableSet_Icc,lineMass,f]
  have left := iS.integral_prod_right
  change Integrable (fun y => ∫ x, S.indicator f (x,y)) at left
  simp only [slice] at left
  refine ⟨left,?_⟩
  have eq := integral_prod_symm (S.indicator f) iS
  simp_rw [slice] at eq
  rw [←eq,integral_indicator mS,←reg.2]
  exact setIntegral_le_integral reg.1 (Filter.Eventually.of_forall fun p => norm_nonneg _)

theorem lineMass_interval (b : Bool) (F : ℂ→ℂ) (y : ℝ) :
    (∫ x in (-1:ℝ)..2, ‖F (slicePoint b x y)‖)=lineMass b F y := by
  rw [intervalIntegral.integral_of_le (by norm_num : (-1:ℝ)≤2),restrict_Ioc_eq_restrict_Icc]; rfl

theorem slice_cont (b : Bool) (y : ℝ) : Continuous (fun x => slicePoint b x y) :=
  continuous_iff_continuousAt.mpr fun t => (slicePoint_derivative b y t).continuousAt

theorem slope_cont {L η : ℝ} (hL : 0<L) (hη : 0<η) {n : ℕ} (Q : Packing L n) (b : Bool) :
    Continuous (completeSlope hη Q b) := by
  let J := averagingJet hη
  let g := kernelSlope J.gradient b
  have diff : J.gradient = fderiv ℝ J.value := funext fun z => (J.diff z).fderiv.symm
  have supp : HasCompactSupport g := by
    dsimp [g,kernelSlope]; rw [diff]; exact (productK_support hη).fderiv_apply ℝ _
  have cg : Continuous g := J.cont₁.clm_apply continuous_const
  obtain ⟨B,bd⟩ := supp.exists_bound_of_continuous cg
  have cm := smooth_continuous g _ cg (signal_measurable Q (axisMode b).phase) (signal_integrable Q hL _) bd
  have ck := (kernel1_diff η).continuous
  have fluxc : Continuous (flux (frequencyL L) (kernel1 η)) :=
    (continuous_const.mul (ck.comp (continuous_id.sub continuous_const))).sub ck
  exact cm.add ((fluxc.comp (coord_cont b)).mul ((window_cont η).comp (coord_cont (!b))))

theorem complete_cont {L η : ℝ} (hL : 0<L) (hη : 0<η) {n : ℕ} (Q : Packing L n) (b : Bool) :
    Continuous (completeMode Q η b) := by
  obtain ⟨B,bd⟩ := (productK_support hη).exists_bound_of_continuous (productK_diff η).continuous
  exact (smooth_continuous (productK η) _ (productK_diff η).continuous (signal_measurable Q _) (signal_integrable Q hL _) bd).add (wall_cont L η b)

theorem line_estimates {L η σ : ℝ} (hL : 0<L) (hη : 0<η) (η₁ : η≤1) (hs : 0<σ)
    {n k : ℕ} (Q : Packing L n) (v : Cell k→ℝ) (b : Bool) {y : ℝ} (y₀ : η≤y) (y₁ : y≤1-η) :
    let β := field σ v
    let R := axialResidual hη Q β b
    (∀ x∈lineWindow, 1-‖completeMode Q η b (slicePoint b x y)‖≤8*lineMass b R y) ∧
    ‖cexp (frequencyL L)-1‖≤lineMass b R y+4*Real.pi*(∫ x in lineWindow, |β (slicePoint b x y)|) := by
  intro β R
  let Z := fun x => slicePoint b x y
  let u := fun x => completeMode Q η b (Z x)
  let du := fun x => completeSlope hη Q b (Z x)
  let κ := fun x => Real.pi*β (Z x)
  have cd := (slope_cont hL hη Q b).comp (slice_cont b y)
  have cu := (complete_cont hL hη Q b).comp (slice_cont b y)
  have mm := (field_measurable hs v).comp (slice_cont b y).measurable
  have bound := fun t => complete_bound hL hη Q b (Z t)
  have endpt := complete_endpoints hL hη η₁ Q b y₀ y₁
  have start : ‖u (-1)‖=1 := by change ‖completeMode Q η b (Z (-1))‖=1; rw [endpt.1,norm_one]
  haveI : IsFiniteMeasure (volume.restrict lineWindow) := isFiniteMeasure_restrict.mpr window_measure
  have k0 (x) : |κ x|≤Real.pi*(∑ C, |v C|) := by
    dsimp [κ]; rw [abs_mul,abs_of_pos Real.pi_pos]; exact mul_le_mul_of_nonneg_left (field_bound _ _ _) Real.pi_pos.le
  have ab : (-1:ℝ)≤2 := by norm_num
  have mr : Measurable (fun t => ‖du t+(κ t:ℂ)*I*u t‖) := (((cd.measurable).add ((Complex.continuous_ofReal.measurable.comp (measurable_const.mul mm)).mul measurable_const |>.mul cu.measurable))).norm
  have ir : IntervalIntegrable (fun t => ‖du t+(κ t:ℂ)*I*u t‖) volume (-1) 2 := by
    apply (intervalIntegrable_iff_integrableOn_Icc_of_le ab).mpr
    apply ((cd.norm.continuousOn.integrableOn_compact isCompact_Icc).add (integrable_const (Real.pi*(∑ C, |v C|)*4))).mono' mr.aestronglyMeasurable
    apply Filter.Eventually.of_forall
    intro t
    rw [Real.norm_eq_abs,abs_norm]
    apply (norm_add_le _ _).trans (add_le_add le_rfl _)
    rw [norm_mul,norm_mul,norm_I,mul_one,Complex.norm_real,Real.norm_eq_abs]
    exact mul_le_mul (k0 t) (bound t) (norm_nonneg _) (mul_nonneg Real.pi_pos.le (Finset.sum_nonneg fun _ _ => abs_nonneg _))
  have ik : IntervalIntegrable (fun t => |κ t|) volume (-1) 2 := by
    apply (intervalIntegrable_iff_integrableOn_Icc_of_le ab).mpr
    apply Integrable.of_bound ((continuous_abs.measurable.comp (measurable_const.mul mm)).aestronglyMeasurable) (Real.pi*(∑ C, |v C|))
    exact Filter.Eventually.of_forall fun t => by change ‖|κ t|‖≤_; rw [Real.norm_eq_abs,abs_abs]; exact k0 t
  have re : (∫ t in (-1:ℝ)..2, ‖du t+(κ t:ℂ)*I*u t‖)=lineMass b R y := lineMass_interval b R y
  constructor
  · intro x hx
    have H := row_power u du κ hx.1 hx.2 (signed_derivative hL hη Q b · y) cd bound start ir
    rw [re] at H; change 1-‖u x‖≤8*lineMass b R y; linarith
  · have H := row_endpoint u du κ ab (signed_derivative hL hη Q b · y) cd bound ir ik
    change ‖completeMode Q η b (Z 2)-completeMode Q η b (Z (-1))‖≤_ at H
    rw [endpt.1,endpt.2,re] at H
    simp only [κ,abs_mul,abs_of_pos Real.pi_pos,intervalIntegral.integral_const_mul,intervalIntegral.integral_of_le ab,restrict_Ioc_eq_restrict_Icc] at H
    exact H.trans_eq (by dsimp [lineWindow,Z]; rw [integral_const_mul]; ring)

end PackingPhaseIII
