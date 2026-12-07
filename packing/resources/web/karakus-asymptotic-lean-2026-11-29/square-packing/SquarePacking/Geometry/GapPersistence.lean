module

public import SquarePacking.Geometry.EdgeContact
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Persistence of the uncovered strip at a contact

The interval is chosen once in the limiting frame. Its length stays positive
along the sequence even if the vertical gap closes at one or both endpoints.
-/

@[expose] public section
noncomputable section

open Set Filter
open scoped Topology Interval

namespace SquarePacking

/-- Graph in frame `F` of the face on which the second tile coordinate is `h`. -/
private def faceGraph (q F : UnitSquare) (h : ℝ) : AffineEdge where
  intercept := (h - (q.coord F.center).2) / Real.cos (q.angle - F.angle)
  slope := Real.tan (q.angle - F.angle)

private theorem faceGraph_comparisons (q F : UnitSquare) (h x y : ℝ)
    (hc : 0 < Real.cos (q.angle - F.angle)) :
    ((q.coord (F.verticalLine x y)).2 < h ↔ y < (faceGraph q F h).height x) ∧
    (h < (q.coord (F.verticalLine x y)).2 ↔ (faceGraph q F h).height x < y) := by
  have he : (q.coord (F.verticalLine x y)).2 - h =
      Real.cos (q.angle - F.angle) * (y - (faceGraph q F h).height x) := by
    rw [q.coord_in_frame]
    simp only [AffineEdge.height, faceGraph, Real.tan_eq_sin_div_cos]
    field_simp [hc.ne']
    ring
  constructor
  · simpa only [mul_zero, ← he, sub_neg] using
      (mul_lt_mul_iff_of_pos_left (b := y - (faceGraph q F h).height x) (c := 0) hc)
  · simpa only [mul_zero, ← he, sub_pos] using
      (mul_lt_mul_iff_of_pos_left (b := 0) (c := y - (faceGraph q F h).height x) hc)

private theorem faceGraph_orientation (q F : UnitSquare) (h : ℝ)
    (hc : Real.cos (q.angle - F.angle) ≠ 0) :
    orientation q.angle = orientation (F.angle + Real.arctan (faceGraph q F h).slope) := by
  let α := q.angle - F.angle
  let β := Real.arctan (Real.tan α)
  have htan : Real.sin α / Real.cos α = Real.sin β / Real.cos β := by
    rw [← Real.tan_eq_sin_div_cos, ← Real.tan_eq_sin_div_cos, Real.tan_arctan]
  have he := (div_eq_div_iff hc (Real.cos_arctan_pos _).ne').mp htan
  have hs : Real.sin (α - β) = 0 := by rw [Real.sin_sub]; linarith
  obtain ⟨k, hk⟩ := Real.sin_eq_zero_iff.mp hs
  refine Real.Angle.angle_eq_iff_two_pi_dvd_sub.mpr ⟨2 * k, ?_⟩
  change 4 * q.angle - 4 * (F.angle + β) = 2 * Real.pi * ((2 * k : ℤ) : ℝ)
  change (k : ℝ) * Real.pi = q.angle - F.angle - β at hk
  push_cast
  linarith

private theorem tendsto_relative_axes {α : Type*} {l : Filter α} {q : α → UnitSquare}
    {Q F : UnitSquare} (hq : Tendsto (fun j => (q j).parameters) l (𝓝 Q.parameters))
    (hang : Q.angle = F.angle) :
    Tendsto (fun j => Real.cos ((q j).angle - F.angle)) l (𝓝 1) ∧
      Tendsto (fun j => Real.sin ((q j).angle - F.angle)) l (𝓝 0) := by
  have ha : Tendsto (fun j => (((q j).angle - F.angle : ℝ) : Real.Angle)) l (𝓝 0) := by
    simpa only [UnitSquare.parameters, Real.Angle.coe_sub, hang, sub_self] using
      (hq.snd_nhds.sub_const (F.angle : Real.Angle))
  constructor
  · simpa only [Function.comp_def, Real.Angle.cos_coe, Real.Angle.cos_zero] using
      Real.Angle.continuous_cos.continuousAt.tendsto.comp ha
  · simpa only [Function.comp_def, Real.Angle.sin_coe, Real.Angle.sin_zero] using
      Real.Angle.continuous_sin.continuousAt.tendsto.comp ha

private theorem tendsto_faceGraph_height {α : Type*} {l : Filter α}
    {q : α → UnitSquare} {Q F : UnitSquare}
    (hq : Tendsto (fun j => (q j).parameters) l (𝓝 Q.parameters))
    (hang : Q.angle = F.angle) {h : ℝ} (hn : (Q.coord F.center).2 = h)
    {x : α → ℝ} (hx : Tendsto x l (𝓝 0)) :
    Tendsto (fun j => (faceGraph (q j) F h).height (x j)) l (𝓝 0) := by
  obtain ⟨hc, hs⟩ := tendsto_relative_axes hq hang
  have hv := (UnitSquare.tendsto_coord hq (tendsto_const_nhds (x := F.center))).snd_nhds
  rw [hn] at hv
  simpa only [faceGraph, AffineEdge.height, Real.tan_eq_sin_div_cos, Pi.div_apply,
    sub_self, zero_div, zero_mul, add_zero] using
    (((tendsto_const_nhds (x := h)).sub hv).div hc one_ne_zero).add
      ((hs.div hc one_ne_zero).mul hx)

/-- The strict inequalities that persist around the chosen contact. -/
private structure ContactNeighborhood {ι : Type*} (tile : ι → UnitSquare) (i k : ι)
    (a b : UnitSquare) (D : Set Point) (p : Point) : Prop where
  inside : p ∈ D
  excluded : ∀ t, t ≠ i → t ≠ k → p ∉ (tile t).closedTile
  lower_tangent : (a.coord p).1 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2)
  lower_normal : -(1 / 2 : ℝ) < (a.coord p).2
  upper_tangent : (b.coord p).1 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2)
  upper_normal : (b.coord p).2 < 1 / 2

private theorem AlignedContact.eventually_neighborhood {ι : Type*} [Finite ι]
    {tile : ℕ → ι → UnitSquare} {Q : ι → UnitSquare} {i k : ι} {s t : ℤ} {m : Point}
    (H : AlignedContact ((Q i).turn s) ((Q k).turn t) m)
    (ht : ∀ a, Tendsto (fun j => (tile j a).parameters) atTop (𝓝 (Q a).parameters))
    (hd : Pairwise fun a b => Disjoint (Q a).openTile (Q b).openTile)
    {D : Set Point} (hD : IsOpen D) (hm : m ∈ D) :
    ∀ᶠ z : ℕ × Point in atTop ×ˢ 𝓝 m,
      ContactNeighborhood (tile z.1) i k ((tile z.1 i).turn s) ((tile z.1 k).turn t) D z.2 := by
  have hothers : ∀ᶠ z : ℕ × Point in atTop ×ˢ 𝓝 m, ∀ a, a ≠ i → a ≠ k →
      z.2 ∉ (tile z.1 a).closedTile := by
    refine eventually_all.mpr fun a => ?_
    by_cases hai : a = i
    · exact Eventually.of_forall fun _ hn => (hn hai).elim
    by_cases hak : a = k
    · exact Eventually.of_forall fun _ _ hn => (hn hak).elim
    have hmiss := H.notMem_third (c := Q a) (by simpa using hd hai) (by simpa using hd hak)
    exact (UnitSquare.eventually_outside_closedTile ((ht a).comp tendsto_fst) tendsto_snd
      hmiss).mono fun _ hz _ _ => hz
  have ha := UnitSquare.tendsto_coord ((UnitSquare.tendsto_turn (ht i) s).comp tendsto_fst)
    (tendsto_snd (f := atTop) (g := 𝓝 m))
  have hb := UnitSquare.tendsto_coord ((UnitSquare.tendsto_turn (ht k) t).comp tendsto_fst)
    (tendsto_snd (f := atTop) (g := 𝓝 m))
  have hlo : -(1 / 2 : ℝ) < (((Q i).turn s).coord m).2 := by rw [H.lower_normal]; norm_num
  have hhi : (((Q k).turn t).coord m).2 < 1 / 2 := by rw [H.upper_normal]; norm_num
  filter_upwards [tendsto_snd.eventually (hD.mem_nhds hm), hothers,
    ha.fst_nhds.eventually (isOpen_Ioo.mem_nhds H.lower_tangent),
    ha.snd_nhds.eventually (lt_mem_nhds hlo),
    hb.fst_nhds.eventually (isOpen_Ioo.mem_nhds H.upper_tangent),
    hb.snd_nhds.eventually (gt_mem_nhds hhi)] with z hD' ho ha₁ ha₂ hb₁ hb₂
  exact ⟨hD', ho, ha₁, ha₂, hb₁, hb₂⟩

/-- A joint neighborhood of the origin contains all vertical intervals between
two graphs on one fixed horizontal interval for every sufficiently late index. -/
private theorem exists_interval_between_graphs {P : ℕ → Point → Prop} {f g : ℕ → ℝ → ℝ}
    (hP : ∀ᶠ z : ℕ × Point in atTop ×ˢ 𝓝 0, P z.1 z.2)
    (hf : Tendsto (fun z : ℕ × ℝ => f z.1 z.2) (atTop ×ˢ 𝓝 0) (𝓝 0))
    (hg : Tendsto (fun z : ℕ × ℝ => g z.1 z.2) (atTop ×ˢ 𝓝 0) (𝓝 0)) :
    ∃ ℓ : ℝ, 0 < ℓ ∧ ∀ᶠ j in atTop, ∀ x ∈ Icc 0 ℓ, ∀ y ∈ uIcc (f j x) (g j x), P j (x, y) := by
  obtain ⟨A, hA, V, hV, hAV⟩ := eventually_prod_iff.mp hP
  obtain ⟨δ, hδ, hball⟩ := Metric.mem_nhds_iff.mp (show {z | V z} ∈ 𝓝 (0 : Point) from hV)
  have hI : Ioo (-δ) δ ∈ 𝓝 (0 : ℝ) := isOpen_Ioo.mem_nhds ⟨neg_lt_zero.mpr hδ, hδ⟩
  have hstrip : ∀ᶠ z : ℕ × ℝ in atTop ×ˢ 𝓝 0,
      ∀ y ∈ uIcc (f z.1 z.2) (g z.1 z.2), P z.1 (z.2, y) := by
    filter_upwards [tendsto_fst.eventually hA, tendsto_snd.eventually hI,
      hf.eventually hI, hg.eventually hI] with z hz hx hl hu y hy
    apply hAV hz
    apply hball
    have hyp : -δ < y ∧ y < δ :=
      ⟨(lt_min hl.1 hu.1).trans_le hy.1, hy.2.trans_lt (max_lt hl.2 hu.2)⟩
    simpa [Metric.mem_ball, Prod.dist_eq, Real.dist_eq, abs_lt] using And.intro hx hyp
  obtain ⟨J, hJ, I, hI', hJI⟩ := eventually_prod_iff.mp hstrip
  obtain ⟨η, hη, hsub⟩ := Metric.mem_nhds_iff.mp (show {x | I x} ∈ 𝓝 (0 : ℝ) from hI')
  refine ⟨η / 2, half_pos hη, hJ.mono fun j hj x hx => hJI hj (hsub ?_)⟩
  rw [Metric.mem_ball, Real.dist_eq, sub_zero, abs_of_nonneg hx.1]
  linarith [hx.2]

/-- A nondegenerate contact in the limit yields actual uncovered affine strips
of one fixed positive length in all sufficiently late packings. -/
theorem SharesSegment.eventually_facingGap {ι : Type*} [Finite ι] {tile : ℕ → ι → UnitSquare}
    {Q : ι → UnitSquare} {D : Set Point} (hD : IsOpen D) {i k : ι} (hik : i ≠ k)
    (hseg : SharesSegment D (Q i) (Q k))
    (ht : ∀ a, Tendsto (fun j => (tile j a).parameters) atTop (𝓝 (Q a).parameters))
    (hd : ∀ j, Pairwise fun a b => Disjoint (tile j a).openTile (tile j b).openTile) :
    ∃ ℓ : ℝ, 0 < ℓ ∧ ∀ᶠ j in atTop, ∃ G : FacingGap (tile j i) (tile j k)
      (D \ ⋃ a, (tile j a).closedTile), G.length = ℓ := by
  have hlim := disjoint_openTile_of_tendsto ht hd
  obtain ⟨m, hm, s, t, H⟩ := hseg.exists_alignedContact (hlim hik)
  let A := (Q i).turn s
  let B := (Q k).turn t
  let a (j : ℕ) := (tile j i).turn s
  let b (j : ℕ) := (tile j k).turn t
  let F := UnitSquare.mk m A.angle
  let X (z : Point) := F.verticalLine z.1 z.2
  let f j := faceGraph (a j) F (1 / 2)
  let g j := faceGraph (b j) F (-(1 / 2))
  have hX : Tendsto X (𝓝 0) (𝓝 m) := by
    have h : Continuous X := by unfold X UnitSquare.verticalLine; fun_prop
    simpa [X, F, UnitSquare.verticalLine] using h.tendsto 0
  have hXj := (tendsto_fst.prodMk (hX.comp tendsto_snd)).eventually
    (H.eventually_neighborhood ht hlim hD hm)
  have ha : Tendsto (fun j => (a j).parameters) atTop (𝓝 A.parameters) :=
    UnitSquare.tendsto_turn (ht i) s
  have hb : Tendsto (fun j => (b j).parameters) atTop (𝓝 B.parameters) :=
    UnitSquare.tendsto_turn (ht k) t
  obtain ⟨ℓ, hℓ, hstrip⟩ := exists_interval_between_graphs
    (P := fun j z => ContactNeighborhood (tile j) i k (a j) (b j) D (X z)) hXj
    (f := fun j => (f j).height) (g := fun j => (g j).height)
    (tendsto_faceGraph_height (F := F) (ha.comp tendsto_fst) rfl H.lower_normal tendsto_snd)
    (tendsto_faceGraph_height (F := F) (hb.comp tendsto_fst)
      H.parallel.symm H.upper_normal tendsto_snd)
  have hca := (tendsto_relative_axes (F := F) ha rfl).1
  have hcb := (tendsto_relative_axes (F := F) hb H.parallel.symm).1
  refine ⟨ℓ, hℓ, ?_⟩
  filter_upwards [hstrip, hca.eventually (lt_mem_nhds zero_lt_one),
    hcb.eventually (lt_mem_nhds zero_lt_one)] with j hs ca cb
  have horder (x : ℝ) (hx : x ∈ Icc 0 ℓ) : (f j).height x ≤ (g j).height x := by
    by_contra! hover
    let y := ((f j).height x + (g j).height x) / 2
    have hf : y < (f j).height x := by dsimp [y]; linarith
    have hg : (g j).height x < y := by dsimp [y]; linarith
    have hN := hs x hx y (by rw [uIcc_of_ge hover.le]; exact ⟨hg.le, hf.le⟩)
    have hl : X (x, y) ∈ (a j).openTile := ⟨hN.lower_tangent, hN.lower_normal,
      (faceGraph_comparisons (a j) F _ x y ca).1.mpr hf⟩
    have hu : X (x, y) ∈ (b j).openTile := ⟨hN.upper_tangent,
      (faceGraph_comparisons (b j) F _ x y cb).2.mpr hg, hN.upper_normal⟩
    exact disjoint_left.mp (hd j hik) (by simpa [a] using hl) (by simpa [b] using hu)
  refine ⟨⟨F, f j, g j, ℓ, hℓ, horder 0 (left_mem_Icc.mpr hℓ.le),
    horder ℓ (right_mem_Icc.mpr hℓ.le), ?_, ?_, ?_⟩, rfl⟩
  · exact ((tile j i).orientation_turn s).symm.trans (faceGraph_orientation (a j) F _ ca.ne')
  · exact ((tile j k).orientation_turn t).symm.trans (faceGraph_orientation (b j) F _ cb.ne')
  · intro p hp
    obtain ⟨hx, hyf, hyg⟩ := hp
    let x := (F.coord p).1
    let y := (F.coord p).2
    have hp' : X (x, y) = p := F.verticalLine_coord p
    have hN := hs x hx y (by rw [uIcc_of_le (horder x hx)]; exact ⟨hyf.le, hyg.le⟩)
    rw [hp'] at hN
    refine ⟨hN.inside, fun hc => ?_⟩
    obtain ⟨z, hz⟩ := mem_iUnion.mp hc
    rcases eq_or_ne z i with rfl | hzi
    · have ha' : p ∈ (a j).closedTile := by simpa [a] using hz
      have ho := (faceGraph_comparisons (a j) F _ x y ca).2.mpr hyf
      rw [F.verticalLine_coord p] at ho
      exact ho.not_ge ha'.2.2
    rcases eq_or_ne z k with rfl | hzk
    · have hb' : p ∈ (b j).closedTile := by simpa [b] using hz
      have ho := (faceGraph_comparisons (b j) F _ x y cb).1.mpr hyg
      rw [F.verticalLine_coord p] at ho
      exact ho.not_ge hb'.2.1
    exact hN.excluded z hzi hzk hz

end SquarePacking
