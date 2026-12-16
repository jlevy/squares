/-
Control K2 of the stage 4 review of issue 1306. Written after the source's `Basic.lean`
was read. It imports that one module of the source and this lane's reference statement,
and proves that the source's `Packable` and `IsOptimal` are this lane's `Fits` and
`RefOptimal`. The last theorem takes the source's theorem as a hypothesis, so nothing of
the source's proof is needed to check this file.
-/
import SqPack.Basic
import R1306Reference

namespace R1306

open SqPack

theorem mem_closedSet_iff_tile (s : USq) (p : Plane) :
    p ∈ s.closedSet ↔ (p 0, p 1) ∈ tile (s.x, s.y) s.angle := by
  rw [USq.mem_closedSet_iff_exists]
  constructor
  · rintro ⟨a, b, ha, hb, h0, h1⟩
    refine ⟨a, b, ha, hb, ?_⟩
    show (p 0, p 1) = (s.x + a * Real.cos s.angle - b * Real.sin s.angle,
      s.y + a * Real.sin s.angle + b * Real.cos s.angle)
    rw [h0, h1]
  · rintro ⟨a, b, ha, hb, h⟩
    have h' : (p 0, p 1) = (s.x + a * Real.cos s.angle - b * Real.sin s.angle,
      s.y + a * Real.sin s.angle + b * Real.cos s.angle) := h
    exact ⟨a, b, ha, hb, (Prod.mk.inj h').1, (Prod.mk.inj h').2⟩

theorem mem_openSet_iff_core (s : USq) (p : Plane) :
    p ∈ s.openSet ↔ (p 0, p 1) ∈ core (s.x, s.y) s.angle := by
  rw [USq.mem_openSet_iff_exists]
  constructor
  · rintro ⟨a, b, ha, hb, h0, h1⟩
    refine ⟨a, b, ha, hb, ?_⟩
    show (p 0, p 1) = (s.x + a * Real.cos s.angle - b * Real.sin s.angle,
      s.y + a * Real.sin s.angle + b * Real.cos s.angle)
    rw [h0, h1]
  · rintro ⟨a, b, ha, hb, h⟩
    have h' : (p 0, p 1) = (s.x + a * Real.cos s.angle - b * Real.sin s.angle,
      s.y + a * Real.sin s.angle + b * Real.cos s.angle) := h
    exact ⟨a, b, ha, hb, (Prod.mk.inj h').1, (Prod.mk.inj h').2⟩

/-- The source's `Packable` is this lane's `Fits`. -/
theorem packable_iff_fits (n : ℕ) (L : ℝ) : Packable n L ↔ Fits n L := by
  constructor
  · rintro ⟨s, hin, hdis⟩
    refine ⟨fun i => ((s i).x, (s i).y), fun i => (s i).angle, ?_, ?_⟩
    · intro i q hq
      have hp : (![q.1, q.2] : Plane) ∈ (s i).closedSet :=
        (mem_closedSet_iff_tile (s i) ![q.1, q.2]).mpr hq
      have hb := mem_box.mp (hin i hp)
      have h0 : 0 ≤ q.1 ∧ q.1 ≤ L := hb 0
      have h1 : 0 ≤ q.2 ∧ q.2 ≤ L := hb 1
      exact ⟨h0.1, h0.2, h1.1, h1.2⟩
    · intro i j hij q hqi hqj
      have hpi : (![q.1, q.2] : Plane) ∈ (s i).openSet :=
        (mem_openSet_iff_core (s i) ![q.1, q.2]).mpr hqi
      have hpj : (![q.1, q.2] : Plane) ∈ (s j).openSet :=
        (mem_openSet_iff_core (s j) ![q.1, q.2]).mpr hqj
      exact Set.disjoint_left.mp (hdis i j hij) hpi hpj
  · rintro ⟨c, θ, hin, hdis⟩
    refine ⟨fun i => ⟨(c i).1, (c i).2, θ i⟩, ?_, ?_⟩
    · intro i p hp
      have hq : (p 0, p 1) ∈ tile (c i) (θ i) :=
        (mem_closedSet_iff_tile ⟨(c i).1, (c i).2, θ i⟩ p).mp hp
      obtain ⟨a, b, c', d⟩ := hin i _ hq
      exact mem_box.mpr (Fin.forall_fin_two.mpr ⟨⟨a, b⟩, ⟨c', d⟩⟩)
    · intro i j hij
      rw [Set.disjoint_left]
      intro p hpi hpj
      exact hdis i j hij (p 0, p 1)
        ((mem_openSet_iff_core ⟨(c i).1, (c i).2, θ i⟩ p).mp hpi)
        ((mem_openSet_iff_core ⟨(c j).1, (c j).2, θ j⟩ p).mp hpj)

/-- The source's `IsOptimal` is this lane's `RefOptimal`. -/
theorem isOptimal_iff_refOptimal (n : ℕ) (L : ℝ) : IsOptimal n L ↔ RefOptimal n L := by
  unfold IsOptimal RefOptimal
  simp only [packable_iff_fits]

/-- The source's theorem, as a hypothesis, gives the claim in this lane's words. -/
theorem r1306_bridge (h : ∀ k : ℕ, 11 ≤ k → IsOptimal (k ^ 2 - 6) (k : ℝ)) : Claim :=
  fun k hk => (isOptimal_iff_refOptimal _ _).mp (h k hk)

#print axioms packable_iff_fits
#print axioms isOptimal_iff_refOptimal
#print axioms r1306_bridge

end R1306
