module

public import SquarePacking.Geometry.Basic
public import Mathlib.Analysis.ODE.ExistUnique
import Mathlib.Analysis.Calculus.ContDiff.RCLike
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.Linarith

/-! # Global transverse trajectories

The scalar velocity is evaluated at physical coordinates $(x,t)$. Flow maps
take time first and initial label second, as in the section change of variables.
-/

@[expose] public section
noncomputable section

open Set Filter Metric Function
open scoped NNReal Topology ContDiff

namespace SquarePacking

private theorem exists_global_trajectory {b : Point → ℝ} (hc : Continuous b)
    {L K : ℝ≥0} (hbound : ∀ p, ‖b p‖ ≤ L) (hlip : ∀ t, LipschitzWith K (fun x => b (x, t)))
    (t₀ l : ℝ) : ∃ u : ℝ → ℝ, u t₀ = l ∧ ∀ t, HasDerivAt u (b (u t, t)) t := by
  let R (a : ℝ) := |a| + 1
  have hR (a : ℝ) : 0 < R a := by dsimp [R]; positivity
  have localSol (a : ℝ) : ∃ u : ℝ → ℝ, u t₀ = l ∧
      ∀ t, |t - t₀| < R a → HasDerivAt u (b (u t, t)) t := by
    let tInit : Icc (t₀ - R a) (t₀ + R a) := ⟨t₀, by constructor <;> linarith [hR a]⟩
    have hpl : IsPicardLindelof (fun t x => b (x, t)) tInit l
        ⟨L * R a, mul_nonneg L.coe_nonneg (hR a).le⟩ 0 L K :=
      ⟨fun t _ => (hlip t).lipschitzOnWith,
        fun x _ => (hc.comp (Continuous.prodMk_right x)).continuousOn,
        fun _ _ _ _ => hbound _, by simp [tInit]; rfl⟩
    obtain ⟨u, h₀, h⟩ := hpl.exists_eq_forall_mem_Icc_hasDerivWithinAt₀
    refine ⟨u, h₀, fun t ht => ?_⟩
    obtain ⟨hlo, hhi⟩ := abs_lt.mp ht
    have hl : t₀ - R a < t := by linarith
    have hu : t < t₀ + R a := by linarith
    exact (h t ⟨hl.le, hu.le⟩).hasDerivAt (Icc_mem_nhds hl hu)
  choose u hinit hode using localSol
  let X (t : ℝ) := u (t - t₀) t
  have agree (a t : ℝ) (ht : |t - t₀| < R a) : X t = u a t := by
    let r := min (R (t - t₀)) (R a)
    have hr : 0 < r := lt_min (hR _) (hR _)
    have hwin {s : ℝ} (hs : s ∈ Ioo (t₀ - r) (t₀ + r)) : |s - t₀| < r := by
      rw [abs_lt]; constructor <;> linarith [hs.1, hs.2]
    apply ODE_solution_unique_of_mem_Ioo (s := fun _ => univ)
      (fun s _ => (hlip s).lipschitzOnWith)
      (show t₀ ∈ Ioo (t₀ - r) (t₀ + r) from ⟨by linarith, by linarith⟩)
      (fun s hs => ⟨hode (t - t₀) s ((hwin hs).trans_le (min_le_left ..)), trivial⟩)
      (fun s hs => ⟨hode a s ((hwin hs).trans_le (min_le_right ..)), trivial⟩)
      ((hinit _).trans (hinit _).symm)
    have ht' : |t - t₀| < r := lt_min (by dsimp [R]; linarith) ht
    constructor <;> linarith [(abs_lt.mp ht').1, (abs_lt.mp ht').2]
  refine ⟨X, hinit _, fun t => ?_⟩
  let a := t - t₀
  have ht : |t - t₀| < R a := by dsimp [R, a]; linarith
  have he : X =ᶠ[𝓝 t] u a :=
    ((continuous_id.sub continuous_const).abs.continuousAt.eventually_lt continuousAt_const ht).mono
      (fun s hs => agree a s hs)
  exact (he.eq_of_nhds ▸ hode a t ht).congr_of_eventuallyEq he

/-- Trajectories through every initial label. Each time section parametrizes
the whole transverse line bijectively. -/
structure TransverseFlow (b : Point → ℝ) (t₀ : ℝ) where
  position : ℝ → ℝ → ℝ
  initial : ∀ l, position t₀ l = l
  velocity : ∀ t l, HasDerivAt (fun s => position s l) (b (position t l, t)) t
  bijective : ∀ t, Bijective (position t)

namespace TransverseFlow

theorem exists_of_bounded_lipschitz {b : Point → ℝ} (hc : Continuous b)
    {L K : ℝ≥0} (hbound : ∀ p, ‖b p‖ ≤ L) (hlip : ∀ t, LipschitzWith K (fun x => b (x, t)))
    (t₀ : ℝ) : Nonempty (TransverseFlow b t₀) := by
  choose u hu hd using exists_global_trajectory hc hbound hlip
  have unique {v w : ℝ → ℝ} (hv : ∀ t, HasDerivAt v (b (v t, t)) t)
      (hw : ∀ t, HasDerivAt w (b (w t, t)) t) {s : ℝ} (he : v s = w s) : v = w :=
    ODE_solution_unique_univ (s := fun _ => univ) (fun t => (hlip t).lipschitzOnWith)
      (fun t => ⟨hv t, trivial⟩) (fun t => ⟨hw t, trivial⟩) he
  refine ⟨⟨fun t l => u t₀ l t, hu t₀, fun t l => hd t₀ l t, fun t => ⟨?_, ?_⟩⟩⟩
  · intro l k h
    simpa only [hu] using congrFun (unique (hd t₀ l) (hd t₀ k) h) t₀
  · intro x
    refine ⟨u t x t₀, ?_⟩
    exact (congrFun (unique (hd t₀ _) (hd t x) (hu t₀ _)) t).trans (hu t x)

/-- In particular every compactly supported $C^1$ slope generates a global flow. -/
theorem exists_of_compactSupport {b : Point → ℝ} (hb : ContDiff ℝ 1 b)
    (hs : HasCompactSupport b) (t₀ : ℝ) : Nonempty (TransverseFlow b t₀) := by
  obtain ⟨L, hL⟩ := hs.exists_bound_of_continuous hb.continuous
  obtain ⟨K, hK⟩ := hb.lipschitzWith_of_hasCompactSupport hs one_ne_zero
  apply exists_of_bounded_lipschitz hb.continuous (L := ⟨L, (norm_nonneg _).trans (hL 0)⟩) hL
    (K := K) _ t₀
  intro t
  exact LipschitzWith.of_dist_le_mul fun x y => by simpa using hK.dist_le_mul (x, t) (y, t)

variable {b : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow b t₀)

theorem continuous_trajectory (l : ℝ) : Continuous fun t => F.position t l :=
  continuous_iff_continuousAt.mpr fun t => (F.velocity t l).continuousAt

theorem lipschitz_trajectory {L : ℝ≥0} (hL : ∀ p, ‖b p‖ ≤ L) (l : ℝ) :
    LipschitzWith L (fun t => F.position t l) := by
  refine lipschitzWith_of_nnNorm_deriv_le (fun t => (F.velocity t l).differentiableAt) ?_
  intro t
  rw [(F.velocity t l).deriv]
  exact hL _

theorem strictMono_position (t : ℝ) : StrictMono (F.position t) := by
  intro l k hlk
  by_contra! h
  obtain ⟨s, he⟩ := intermediate_value_univ₂ (F.continuous_trajectory l)
    (F.continuous_trajectory k) (a := t₀) (b := t) (by simpa [F.initial] using hlk.le) h
  exact hlk.ne ((F.bijective s).injective he)

/-- The inverse section gives the incoming label of a physical point $(x,t)$. -/
def sectionEquiv (t : ℝ) : ℝ ≃o ℝ :=
  (F.strictMono_position t).orderIsoOfSurjective _ (F.bijective t).surjective

def label (p : Point) : ℝ := (F.sectionEquiv p.2).symm p.1

@[simp] theorem label_position (t l : ℝ) : F.label (F.position t l, t) = l :=
  (F.sectionEquiv t).symm_apply_apply l

@[simp] theorem position_label (p : Point) : F.position p.2 (F.label p) = p.1 :=
  (F.sectionEquiv p.2).apply_symm_apply p.1

theorem continuous_position : Continuous (uncurry F.position) := by
  refine continuous_iff_continuousAt.mpr fun ⟨t, l⟩ => tendsto_order.mpr ⟨?_, ?_⟩
  · intro c hc
    obtain ⟨d, hcd, hd⟩ := exists_between hc
    obtain ⟨k, hk⟩ := (F.bijective t).surjective d
    have hkl : k < l := (F.strictMono_position t).lt_iff_lt.mp (hk ▸ hd)
    have h₁ := (((F.continuous_trajectory k).comp continuous_fst).tendsto (t, l)).eventually
      (lt_mem_nhds (show c < F.position t k from hk ▸ hcd))
    filter_upwards [h₁, (continuous_snd.tendsto (t, l)).eventually (lt_mem_nhds hkl)]
      with p hp hl
    exact hp.trans ((F.strictMono_position p.1) hl)
  · intro c hc
    obtain ⟨d, hd, hdc⟩ := exists_between hc
    obtain ⟨k, hk⟩ := (F.bijective t).surjective d
    have hlk : l < k := (F.strictMono_position t).lt_iff_lt.mp (hk ▸ hd)
    have h₁ := (((F.continuous_trajectory k).comp continuous_fst).tendsto (t, l)).eventually
      (gt_mem_nhds (show F.position t k < c from hk ▸ hdc))
    filter_upwards [h₁, (continuous_snd.tendsto (t, l)).eventually (gt_mem_nhds hlk)]
      with p hp hl
    exact ((F.strictMono_position p.1) hl).trans hp

end TransverseFlow
end SquarePacking
