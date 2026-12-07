module

public import PhaseIII.Errors

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def mass0 (q : Tile) (p : Mode) := ∫ x in q.inside, p.carrier x
noncomputable def mass1 (q : Tile) (p : Mode) (b : Bool) :=
  ∫ x in q.inside, (coord b (x-q.center):ℂ)*p.carrier x

theorem tile_compact (q : Tile) : IsCompact q.closed := by
  rw [tile_closed_image]
  have cont : Continuous q.chart := by
    change Continuous (fun z : ℝ × ℝ => q.chart z)
    simp_rw [q.chart_point]; unfold Tile.point; fun_prop
  exact (isCompact_Icc.prod isCompact_Icc).image cont

theorem tile_integrable (q : Tile) {f : ℂ→ℂ} (hf : Continuous f) : IntegrableOn f q.inside :=
  (hf.continuousOn.integrableOn_compact (tile_compact q)).mono_set (inside_closed q)

theorem Mode.carrier_cont (p : Mode) : Continuous p.carrier := by unfold Mode.carrier frequency character; fun_prop

private theorem split_linear (A : ℂ→L[ℝ]ℂ) (L : ℝ) (x c : ℂ) :
    A ((c-x)/(L:ℂ)) = -((coord true (x-c):ℂ)/L*A 1+(coord false (x-c):ℂ)/L*A I) := by
  have e : (c-x)/(L:ℂ) = (-(x-c).re/L) • (1:ℂ) + (-(x-c).im/L) • I := by
    rw [Complex.real_smul,Complex.real_smul]; push_cast
    have r := Complex.re_add_im (x-c)
    linear_combination (norm := ring_nf) ((L:ℂ)⁻¹)*r
  rw [e,map_add,map_smul,map_smul,Complex.real_smul,Complex.real_smul]
  unfold coord; simp only [ite_true,Bool.false_eq_true,ite_false]; push_cast; ring

/-- Exact identity before estimates: the measured integral of a physical
tile is its zeroth and first Fourier moments and the actual Taylor error. -/
theorem weak_tile (L : ℝ) (p : Mode) (q : Tile) (K : ℂ→ℂ) (A : ℂ→ℂ→L[ℝ]ℂ)
    (cK : Continuous K) (Z : ℂ) :
    let Y := Z-q.center/(L:ℂ)
    (∫ x in q.inside, p.carrier x*K (Z-x/(L:ℂ))) =
      mass0 q p*K Y - (mass1 q p true*A Y 1+mass1 q p false*A Y I)/(L:ℂ) +
      tileRemainder L 1 K A p.carrier q Z := by
  let Y := Z-q.center/(L:ℂ)
  let F := fun x => p.carrier x*K (Z-x/(L:ℂ))
  let M := fun x => p.carrier x*K Y
  let N := fun b x => ((coord b (x-q.center):ℂ)*p.carrier x)*(A Y (axisVector b)/(L:ℂ))
  have im : IntegrableOn M q.inside := tile_integrable q (p.carrier_cont.mul continuous_const)
  have inf' : IntegrableOn F q.inside := tile_integrable q (p.carrier_cont.mul (cK.comp (by fun_prop)))
  have iN (b : Bool) : IntegrableOn (N b) q.inside := by
    apply tile_integrable
    cases b <;> dsimp [N,coord] <;> have := p.carrier_cont <;> fun_prop
  have rem : tileRemainder L 1 K A p.carrier q Z =
      ∫ x in q.inside, F x-M x+(N true x+N false x) := by
    unfold tileRemainder
    apply setIntegral_congr_fun (measurable_interior q)
    intro x _
    have xy : Y+(q.center-x)/(L:ℂ)=Z-x/(L:ℂ) := by dsimp [Y]; ring
    simp only [kernelRemainder,dilate,one_pow,inv_one,one_smul]
    change p.carrier x*(K (Y+(q.center-x)/(L:ℂ))-K Y-A Y ((q.center-x)/(L:ℂ)))=_
    rw [xy,split_linear]
    dsimp [F,M,N,axisVector]; ring
  have E (b) : (∫ x in q.inside, N b x)=mass1 q p b*(A Y (axisVector b)/(L:ℂ)) :=
    integral_mul_const _ _
  have M0 : (∫ x in q.inside, M x)=mass0 q p*K Y := integral_mul_const _ _
  dsimp only
  have whole := integral_add (inf'.sub im) ((iN true).add (iN false))
  simp only [Pi.sub_apply,Pi.add_apply] at whole
  rw [rem,whole,integral_sub inf' im,integral_add (iN true) (iN false),M0,E,E]
  change (∫ x in q.inside, F x) = mass0 q p*K Y-(_+_)/(L:ℂ)+_
  simp only [axisVector,Bool.false_eq_true,ite_false,ite_true]; ring

noncomputable def kernelSlope (A : ℂ→ℂ→L[ℝ]ℂ) (b : Bool) (z : ℂ) := A z (axisVector b)

theorem slope_integrable (A : ℂ→ℂ→L[ℝ]ℂ) (ca : Continuous A) (ia : Integrable (fun z => ‖A z‖)) (b : Bool) :
    Integrable (kernelSlope A b) ∧ (∫ z, ‖kernelSlope A b z‖)≤∫ z, ‖A z‖ := by
  have one : ‖axisVector b‖=1 := by cases b <;> simp [axisVector]
  have bound (z : ℂ) : ‖kernelSlope A b z‖≤‖A z‖ := by simpa only [kernelSlope,one,mul_one] using (A z).le_opNorm (axisVector b)
  have fi : Integrable (kernelSlope A b) := ia.mono' (ca.clm_apply continuous_const).aestronglyMeasurable (Filter.Eventually.of_forall bound)
  exact ⟨fi,integral_mono fi.norm ia bound⟩

end PackingPhaseIII
