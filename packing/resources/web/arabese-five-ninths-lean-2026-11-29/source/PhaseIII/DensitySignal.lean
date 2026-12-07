module

public import PhaseIII.Signals

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped Pointwise BigOperators Classical

namespace PackingPhaseIII

noncomputable def energyPhase (L : ℝ) (p : Mode) (q : Tile) := ((L*tilt q^2:ℝ):ℂ)*p.phase q

/-- The error in substituting the mesh coefficient for the angular energy
in the actual macroscopic phase density. It is measured against the same
tile area used in the geometric cutoff. -/
theorem signal_density {L s : ℝ} (hL : 0<L) (hs : 0<s) {n k : ℕ} (Q : Packing L n) (p : Mode) (v : Cell k→ℝ) :
    MassBound (fun X => tileSignal Q (energyPhase L p) X - (field (s/L) v X:ℂ)*tileSignal Q p.phase X)
      ((L^2)⁻¹*∑ i, densityCost L s v (Q.tile i)) := by
  let β := field (s/L) v
  let e := fun X => tileSignal Q (energyPhase L p) X-(β X:ℂ)*tileSignal Q p.phase X
  let g := fun (i : Fin n) (X : ℂ) => (macroTile L (Q.tile i)).indicator (fun x => |L*tilt (Q.tile i)^2-β x|) X
  have sp := div_pos hs hL
  have ib := integrable_field sp v
  have hv : volume (container 1)<⊤ := by rw [container_area]; finiteness
  have gi (i : Fin n) : Integrable (g i) := by
    letI : IsFiniteMeasure (volume.restrict (macroTile L (Q.tile i))) :=
      isFiniteMeasure_restrict.mpr (lt_of_le_of_lt (measure_mono (macro_inside Q hL i)) hv).ne
    have v₁ : IntegrableOn (fun x => |L*tilt (Q.tile i)^2-β x|) (macroTile L (Q.tile i)) :=
      ((integrable_const _).sub ib.integrableOn).abs
    exact v₁.integrable_indicator (measurable_macro _ _)
  have eq (X : ℂ) : ‖e X‖=∑ i, g i X := by
    by_cases hit : ∃ i, X∈macroTile L (Q.tile i)
    · obtain ⟨i,hi⟩ := hit
      have diff (j : Fin n) (hj : j≠i) : X∉macroTile L (Q.tile j) := fun h => Set.disjoint_left.mp (Q.separate j i hj) h hi
      rw [Finset.sum_eq_single i (fun j _ hj => by simp [g,diff j hj]) (by simp)]
      dsimp only [e]
      rw [signal_on_tile Q _ hi,signal_on_tile Q _ hi,energyPhase,←sub_mul,norm_mul,mode_phase_norm,mul_one,←Complex.ofReal_sub,Complex.norm_real,Real.norm_eq_abs]
      simp [g,hi]
    · have h := not_exists.mp hit
      simp [e,signal_off Q _ h,g,h]
  have mi : Measurable e := (signal_measurable Q _).sub ((Complex.continuous_ofReal.measurable.comp (field_measurable sp v)).mul (signal_measurable Q _))
  have ie : Integrable e := (integrable_finset_sum Finset.univ fun i _ => gi i).mono' mi.aestronglyMeasurable
    (Filter.Eventually.of_forall fun X => (eq X).le)
  have val (i : Fin n) : (∫ X, g i X)=(L^2)⁻¹*densityCost L s v (Q.tile i) := by
    rw [show (∫ X, g i X) = ∫ X in macroTile L (Q.tile i), |L*tilt (Q.tile i)^2-β X| from integral_indicator (measurable_macro _ _),
      macroTile,macro_restrict hL,smul_eq_mul]
    simp only [β,field_rescale hL,densityCost]
  refine ⟨ie,?_⟩
  change (∫ X, ‖e X‖)≤_
  simp_rw [eq,integral_finset_sum _ (fun i _ => gi i),val,Finset.mul_sum]
  exact le_rfl

/-- Angular-energy multiplication after smoothing, with separate exact
costs for the error inside the edited tiles and the spatial variation. -/
theorem smooth_energy {L s : ℝ} (hL : 0<L) (hs : 0<s) {n m : ℕ} (Q : Packing L n) (p : Mode) (v : Cell (m+1)→ℝ)
    (K : ℂ→ℂ) (mk : Measurable K) (ik : Integrable K) (moment : Integrable fun t => ‖K t‖*‖t‖) :
    MassBound (fun Z => smooth K (tileSignal Q (energyPhase L p)) Z - (field (s/L) v Z:ℂ)*smooth K (tileSignal Q p.phase) Z)
      ((∫ z, ‖K z‖)*((L^2)⁻¹*∑ i, densityCost L s v (Q.tile i)) +
        (∫ t, ‖K t‖*‖t‖)*((s/L)*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|)) := by
  let β := field (s/L) v
  let f := tileSignal Q p.phase
  let a := tileSignal Q (energyPhase L p)
  let g := fun x => (β x:ℂ)*f x
  have ma : Measurable a := signal_measurable _ _
  have mf : Measurable f := signal_measurable _ _
  have mg : Measurable g := (Complex.continuous_ofReal.measurable.comp (field_measurable (div_pos hs hL) v)).mul mf
  have u (z) : ‖f z‖≤1 := signal_bound Q p.phase zero_le_one (fun i => (mode_phase_norm _ _).le) z
  have ba (z) : ‖a z‖≤ L := by
    apply signal_bound Q _ hL.le _ z
    intro i
    rw [energyPhase,norm_mul,mode_phase_norm,mul_one,Complex.norm_real,Real.norm_eq_abs,abs_of_nonneg (by positivity)]
    have t := tilt_le_half (Q.tile i)
    have t0 := tilt_nonneg (Q.tile i)
    exact mul_le_of_le_one_right hL.le (by nlinarith [mul_nonneg t0 (show 0≤1/2-tilt (Q.tile i) by linarith)])
  have bg (z) : ‖g z‖≤∑ C, |v C| := by
    rw [show g z=(β z:ℂ)*f z from rfl,norm_mul,Complex.norm_real,Real.norm_eq_abs]
    exact (mul_le_of_le_one_right (abs_nonneg _) (u z)).trans (field_bound _ _ _)
  have den := signal_density hL hs Q p v
  have H₁ := (smooth_mass K (fun x => a x-g x) mk (ma.sub mg) ik den.1).weaken
    (mul_le_mul_of_nonneg_left den.2 (integral_nonneg fun z => norm_nonneg (K z)))
  have H₂ := mesh_commutator (div_pos hs hL) v K f mk mf ik moment u
  have eq (Z) : smooth K (fun x => a x-g x) Z=smooth K a Z-smooth K g Z := by
    unfold smooth; simp_rw [mul_sub]
    exact integral_sub (smooth_exists K a mk ma ik ba Z) (smooth_exists K g mk mg ik bg Z)
  convert H₁.add H₂ using 1
  funext Z
  rw [eq]
  change smooth K a Z-(β Z:ℂ)*smooth K f Z = smooth K a Z-smooth K g Z+(smooth K g Z-(β Z:ℂ)*smooth K f Z)
  ring

end PackingPhaseIII
