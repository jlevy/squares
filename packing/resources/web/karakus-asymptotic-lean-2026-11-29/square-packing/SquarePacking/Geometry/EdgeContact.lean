module

public import SquarePacking.Geometry.ContactChain
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! # Coordinates at a shared edge

A midpoint of a nondegenerate common segment is interior to a face of each
tile. Quarter turns put the lower tile's top and the upper tile's bottom in
the same frame, including at staggered contacts.
-/

@[expose] public section
noncomputable section

open Set Filter
open scoped Topology

namespace SquarePacking
namespace UnitSquare

/-- Choose another pair of intrinsic axes for the same physical square. -/
def turn (q : UnitSquare) (k : ℤ) : UnitSquare :=
  {q with angle := q.angle + (k : ℝ) * (Real.pi / 2)}

@[simp] theorem closedTile_turn (q : UnitSquare) (k : ℤ) :
    (q.turn k).closedTile = q.closedTile := by
  have h : Function.Periodic (fun t => (UnitSquare.mk q.center t).closedTile) (Real.pi / 2) :=
    fun t => closedTile_add_quarter_turn ⟨q.center, t⟩
  exact h.int_mul k q.angle

@[simp] theorem openTile_turn (q : UnitSquare) (k : ℤ) : (q.turn k).openTile = q.openTile := by
  rw [← interior_closedTile, closedTile_turn, interior_closedTile]

@[simp] theorem orientation_turn (q : UnitSquare) (k : ℤ) :
    orientation (q.turn k).angle = orientation q.angle :=
  (show Function.Periodic orientation (Real.pi / 2) from orientation_add_quarter_turn).int_mul k _

theorem tendsto_turn {α : Type*} {l : Filter α} {q : α → UnitSquare} {Q : UnitSquare}
    (h : Tendsto (fun j => (q j).parameters) l (𝓝 Q.parameters)) (k : ℤ) :
    Tendsto (fun j => ((q j).turn k).parameters) l (𝓝 (Q.turn k).parameters) := by
  simpa only [parameters, turn, Real.Angle.coe_add] using
    h.fst_nhds.prodMk_nhds (h.snd_nhds.add_const (((k : ℝ) * (Real.pi / 2) : ℝ) : Real.Angle))

/-- Intrinsic coordinates of a point given in another square's frame. -/
theorem coord_in_frame (q F : UnitSquare) (u v : ℝ) :
    q.coord (F.verticalLine u v) =
      ((q.coord F.center).1 + u * Real.cos (q.angle - F.angle) + v * Real.sin (q.angle - F.angle),
       (q.coord F.center).2 - u * Real.sin (q.angle - F.angle) +
         v * Real.cos (q.angle - F.angle)) := by
  ext <;> simp only [coord, verticalLine, Real.cos_sub, Real.sin_sub] <;> ring

private theorem coord_turn_add_two (q : UnitSquare) (k : ℤ) (p : Point) :
    (q.turn (k + 2)).coord p = -((q.turn k).coord p) := by
  have he : (q.turn (k + 2)).angle = (q.turn k).angle + Real.pi := by
    push_cast [turn]
    ring
  ext <;> simp only [coord, he, Real.cos_add_pi, Real.sin_add_pi, Prod.fst_neg, Prod.snd_neg,
    show (q.turn (k + 2)).center = (q.turn k).center from rfl] <;> ring

end UnitSquare

/-- In this choice of axes the contact point is strictly between the ends of
both faces, on the top face of `a` and on the bottom face of `b`. -/
structure AlignedContact (a b : UnitSquare) (m : Point) : Prop where
  parallel : a.angle = b.angle
  lower_tangent : (a.coord m).1 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2)
  lower_normal : (a.coord m).2 = 1 / 2
  upper_tangent : (b.coord m).1 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2)
  upper_normal : (b.coord m).2 = -(1 / 2)

private theorem tangent_at_midpoint (q : UnitSquare) {x y : Point}
    (hx : x ∈ q.closedTile) (hy : y ∈ q.closedTile) (hne : (q.coord x).1 ≠ (q.coord y).1) :
    (q.coord ((1 / 2 : ℝ) • x + (1 / 2 : ℝ) • y)).1 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2) := by
  rw [q.coord_combination x y (by norm_num)]
  change (1 / 2 : ℝ) * (q.coord x).1 + (1 / 2 : ℝ) * (q.coord y).1 ∈ _
  rcases lt_or_gt_of_ne hne with h | h <;> constructor <;> linarith [hx.1.1, hx.1.2, hy.1.1, hy.1.2]

private theorem normal_endpoint (q : UnitSquare) {m : Point} (hc : m ∈ q.closedTile)
    (ho : m ∉ q.openTile) (ht : (q.coord m).1 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2)) :
    (q.coord m).2 = -(1 / 2) ∨ (q.coord m).2 = 1 / 2 := by
  by_contra! hn
  exact ho ⟨ht, lt_of_le_of_ne hc.2.1 hn.1.symm, lt_of_le_of_ne hc.2.2 hn.2⟩

/-- Choose the contact frame from the two actual tiles and their shared segment. -/
theorem SharesSegment.exists_alignedContact {D : Set Point} {a b : UnitSquare}
    (h : SharesSegment D a b) (hd : Disjoint a.openTile b.openTile) :
    ∃ m ∈ D, ∃ s t : ℤ, AlignedContact (a.turn s) (b.turn t) m := by
  have hdir := h.orientation_eq hd
  obtain ⟨x, y, hxy, hseg⟩ := h
  let m := (1 / 2 : ℝ) • x + (1 / 2 : ℝ) • y
  have hm := hseg (show m ∈ segment ℝ x y from
    ⟨1 / 2, 1 / 2, by norm_num, by norm_num, by norm_num, rfl⟩)
  have hx := (hseg (left_mem_segment ℝ x y)).2
  have hy := (hseg (right_mem_segment ℝ x y)).2
  have hma : m ∉ a.openTile := fun ha =>
    disjoint_left.mp (hd.closure_right a.isOpen_openTile) ha (b.closure_openTile.symm ▸ hm.2.2)
  have hmb : m ∉ b.openTile := fun hb =>
    disjoint_left.mp (hd.symm.closure_right b.isOpen_openTile) hb (a.closure_openTile.symm ▸ hm.2.1)
  obtain ⟨k, hk⟩ : ∃ k : ℤ, ((a.turn k).coord x).1 ≠ ((a.turn k).coord y).1 := by
    by_cases h₁ : (a.coord x).1 = (a.coord y).1
    · have h₂ : (a.coord x).2 ≠ (a.coord y).2 := fun he =>
        hxy (a.coord_injective (Prod.ext h₁ he))
      refine ⟨1, ?_⟩
      simpa only [UnitSquare.turn, Int.cast_one, one_mul, UnitSquare.coord_add_quarter_turn]
        using h₂
    · exact ⟨0, by simpa [UnitSquare.turn] using h₁⟩
  obtain ⟨s, hs, htop⟩ : ∃ s : ℤ, ((a.turn s).coord x).1 ≠ ((a.turn s).coord y).1 ∧
      ((a.turn s).coord m).2 = 1 / 2 := by
    have ht := tangent_at_midpoint (a.turn k) (by simpa using hx.1) (by simpa using hy.1) hk
    rcases normal_endpoint (m := m) (a.turn k) (by simpa only [UnitSquare.closedTile_turn]
      using hm.2.1) (by simpa only [UnitSquare.openTile_turn] using hma) ht with hl | hr
    · refine ⟨k + 2, ?_, ?_⟩
      · simpa [UnitSquare.coord_turn_add_two] using hk
      · rw [UnitSquare.coord_turn_add_two, Prod.snd_neg, hl, neg_neg]
    · exact ⟨k, hk, hr⟩
  have heq : orientation (a.turn s).angle = orientation b.angle := by simpa using hdir
  obtain ⟨t, ht⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.mp heq
  let A := a.turn s
  let B := b.turn t
  have hab : A.angle = B.angle := by
    change 4 * A.angle - 4 * b.angle = 2 * Real.pi * t at ht
    change A.angle = b.angle + (t : ℝ) * (Real.pi / 2)
    linarith
  have hbxy : (B.coord x).1 ≠ (B.coord y).1 := by
    intro he
    apply hs
    change (A.coord x).1 = (A.coord y).1
    simp only [UnitSquare.coord, ← hab] at he ⊢
    linarith
  have hA := tangent_at_midpoint A (by simpa [A] using hx.1) (by simpa [A] using hy.1) hs
  have hB := tangent_at_midpoint B (by simpa [B] using hx.2) (by simpa [B] using hy.2) hbxy
  refine ⟨m, hm.1, s, t, hab, hA, htop, hB, ?_⟩
  rcases normal_endpoint (m := m) B (by simpa only [B, UnitSquare.closedTile_turn] using hm.2.2)
    (by simpa only [B, UnitSquare.openTile_turn] using hmb) hB with hl | hr
  · exact hl
  · let F := UnitSquare.mk m A.angle
    have inside (q : UnitSquare) (hang : q.angle = A.angle)
        (htan : (q.coord m).1 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2)) (hn : (q.coord m).2 = 1 / 2) :
        F.verticalLine 0 (-(1 / 2)) ∈ q.openTile := by
      rw [UnitSquare.openTile, mem_preimage, q.coord_in_frame]
      norm_num [F, hang, hn, htan, mem_prod]
    have hd' : Disjoint A.openTile B.openTile := by simpa [A, B] using hd
    exact (disjoint_left.mp hd' (inside A rfl hA htop) (inside B hab.symm hB hr)).elim

/-- A neighborhood of the contact point is filled by the two limiting tiles. -/
theorem AlignedContact.union_mem_nhds {a b : UnitSquare} {m : Point} (H : AlignedContact a b m) :
    a.closedTile ∪ b.closedTile ∈ 𝓝 m := by
  have hnormal (p : Point) : (a.coord p).2 - (b.coord p).2 = 1 := by
    calc
      _ = (a.coord m).2 - (b.coord m).2 := by simp only [UnitSquare.coord, H.parallel]; ring
      _ = 1 := by rw [H.lower_normal, H.upper_normal]; norm_num
  have hlo : -(1 / 2 : ℝ) < (a.coord m).2 := by rw [H.lower_normal]; norm_num
  have hhi : (b.coord m).2 < 1 / 2 := by rw [H.upper_normal]; norm_num
  filter_upwards [(a.continuous_coord.fst.tendsto m).eventually
      (isOpen_Ioo.mem_nhds H.lower_tangent),
    (b.continuous_coord.fst.tendsto m).eventually (isOpen_Ioo.mem_nhds H.upper_tangent),
    (a.continuous_coord.snd.tendsto m).eventually (lt_mem_nhds hlo),
    (b.continuous_coord.snd.tendsto m).eventually (gt_mem_nhds hhi)] with p ha hb hl hu
  by_cases h : (a.coord p).2 ≤ 1 / 2
  · exact Or.inl ⟨Ioo_subset_Icc_self ha, hl.le, h⟩
  · exact Or.inr ⟨Ioo_subset_Icc_self hb, by linarith [hnormal p], hu.le⟩

theorem AlignedContact.notMem_third {a b c : UnitSquare} {m : Point} (H : AlignedContact a b m)
    (ha : Disjoint c.openTile a.openTile) (hb : Disjoint c.openTile b.openTile) :
    m ∉ c.closedTile := by
  rw [← c.closure_openTile, mem_closure_iff_nhds]
  intro hm
  obtain ⟨x, hx, hc⟩ := hm _ H.union_mem_nhds
  rcases hx with hx | hx
  · exact disjoint_left.mp (ha.closure_right c.isOpen_openTile) hc (a.closure_openTile.symm ▸ hx)
  · exact disjoint_left.mp (hb.closure_right c.isOpen_openTile) hc (b.closure_openTile.symm ▸ hx)

end SquarePacking
