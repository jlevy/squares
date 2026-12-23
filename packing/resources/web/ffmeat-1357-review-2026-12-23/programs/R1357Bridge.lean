/-
Bridge of the stage 4 review of issue 1357, written after reading the source.

`SourceStatement` is the type of the source's theorem `Sq28.squares_in_squares_28`,
copied from `lean/Sq28/Solution.lean` at the pin. That type names nothing but Mathlib, so
this file imports Mathlib and the lane's reference and no module of the source. It
proves that the source's statement implies the claim in the lane's blind wording.
-/
import R1357Reference

namespace R1357

/-- The source's statement, character for character. -/
def SourceStatement : Prop :=
    ∃ r : ℝ, 27/100 < r ∧ r < 28/100 ∧
      r^6 + 8*r^5 - 13*r^4 - 4*r^3 + 3*r^2 - 4*r + 1 = 0 ∧
      (∀ x : ℝ, 27/100 < x → x < 28/100 →
        x^6 + 8*x^5 - 13*x^4 - 4*x^3 + 3*x^2 - 4*x + 1 = 0 → x = r) ∧
      ∀ L : ℝ,
        (∃ (o : Fin 28 → ℝ × ℝ) (θ : Fin 28 → ℝ),
          let Q : Fin 28 → Set (ℝ × ℝ) := fun i =>
            (fun x : ℝ × ℝ =>
              ((o i).1 + x.1 * Real.cos (θ i) - x.2 * Real.sin (θ i),
               (o i).2 + x.1 * Real.sin (θ i) + x.2 * Real.cos (θ i))) ''
            (Set.Icc 0 1 ×ˢ Set.Icc 0 1)
          (∀ i, Q i ⊆ Set.Icc 0 L ×ˢ Set.Icc 0 L) ∧
          ∀ i j, i ≠ j → Disjoint (interior (Q i)) (interior (Q j))) ↔
        (7 + 6*r - r^2) / (1 + 2*r - r^2) ≤ L

/-- The source's tile: the image of `[0,1]^2` turned by `θ` and moved to the corner `o`. -/
noncomputable def srcTile (o : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  (fun x : ℝ × ℝ =>
    (o.1 + x.1 * Real.cos θ - x.2 * Real.sin θ,
     o.2 + x.1 * Real.sin θ + x.2 * Real.cos θ)) ''
  (Set.Icc 0 1 ×ˢ Set.Icc 0 1)

/-- The centre of the source's tile. -/
noncomputable def centre (o : ℝ × ℝ) (θ : ℝ) : ℝ × ℝ :=
  (o.1 + 1 / 2 * Real.cos θ - 1 / 2 * Real.sin θ, o.2 + 1 / 2 * Real.sin θ + 1 / 2 * Real.cos θ)

/-- The corner of the reference's tile. -/
noncomputable def corner (c : ℝ × ℝ) (θ : ℝ) : ℝ × ℝ :=
  (c.1 - (1 / 2 * Real.cos θ - 1 / 2 * Real.sin θ), c.2 - (1 / 2 * Real.sin θ + 1 / 2 * Real.cos θ))

theorem srcTile_eq (o : ℝ × ℝ) (θ : ℝ) : srcTile o θ = tile (centre o θ) θ := by
  ext p
  constructor
  · rintro ⟨⟨x, y⟩, ⟨hx, hy⟩, rfl⟩
    rw [Set.mem_Icc] at hx hy
    refine ⟨x - 1 / 2, y - 1 / 2, abs_le.mpr ⟨by linarith [hx.1], by linarith [hx.2]⟩,
      abs_le.mpr ⟨by linarith [hy.1], by linarith [hy.2]⟩, ?_⟩
    simp only [place, centre]
    refine Prod.ext ?_ ?_ <;> ring
  · rintro ⟨u, v, hu, hv, rfl⟩
    rw [abs_le] at hu hv
    refine ⟨(u + 1 / 2, v + 1 / 2),
      ⟨Set.mem_Icc.mpr ⟨by linarith [hu.1], by linarith [hu.2]⟩,
       Set.mem_Icc.mpr ⟨by linarith [hv.1], by linarith [hv.2]⟩⟩, ?_⟩
    simp only [place, centre]
    refine Prod.ext ?_ ?_ <;> ring

theorem centre_corner (c : ℝ × ℝ) (θ : ℝ) : centre (corner c θ) θ = c := by
  simp only [centre, corner]
  refine Prod.ext ?_ ?_ <;> ring

theorem board_eq (L : ℝ) : board L = Set.Icc 0 L ×ˢ Set.Icc 0 L := by
  ext p
  change (0 ≤ p.1 ∧ p.1 ≤ L ∧ 0 ≤ p.2 ∧ p.2 ≤ L) ↔ _
  rw [Set.mem_prod, Set.mem_Icc, Set.mem_Icc]
  tauto

/-- The source's feasibility, with its `let` unfolded. -/
def SrcFits (L : ℝ) : Prop :=
  ∃ (o : Fin 28 → ℝ × ℝ) (θ : Fin 28 → ℝ),
    (∀ i, srcTile (o i) (θ i) ⊆ Set.Icc 0 L ×ˢ Set.Icc 0 L) ∧
    ∀ i j, i ≠ j → Disjoint (interior (srcTile (o i) (θ i))) (interior (srcTile (o j) (θ j)))

theorem srcFits_iff_fits (L : ℝ) : SrcFits L ↔ Fits 28 L := by
  constructor
  · rintro ⟨o, θ, wall, pair⟩
    refine ⟨fun i => centre (o i) (θ i), θ, fun i => ?_, fun i j hij => ?_⟩
    · rw [← srcTile_eq, board_eq]
      exact wall i
    · rw [← srcTile_eq, ← srcTile_eq]
      exact pair i j hij
  · rintro ⟨c, θ, wall, pair⟩
    refine ⟨fun i => corner (c i) (θ i), θ, fun i => ?_, fun i j hij => ?_⟩
    · rw [srcTile_eq, centre_corner, ← board_eq]
      exact wall i
    · rw [srcTile_eq, srcTile_eq, centre_corner, centre_corner]
      exact pair i j hij

/-- The source's statement implies the claim as this lane wrote it before the clone. -/
theorem bridge (h : SourceStatement) : Claim := by
  obtain ⟨r, _, _, _, unique, criterion⟩ := h
  intro t lo hi zero L
  have eq : t = r := unique t lo hi zero
  have src : SrcFits L ↔ (7 + 6 * r - r ^ 2) / (1 + 2 * r - r ^ 2) ≤ L := criterion L
  rw [← srcFits_iff_fits, src, eq]
  rfl

end R1357

#print axioms R1357.bridge
