import SqPack.Draft.R26Periodic
import R1306Bridge

/-! Written after the findings freeze.  The source's theorem for every `k ≥ 11`, cut at the
lowest point this lane could build.

For `k = extra + 15` the hypothesis `Floors extra` says that the source's weight on the
board of side `k` pays every closed unit square in the board: the full unit if the square
lies in a pure strip, and the corner floor otherwise.  From it the source's
`Periodic.optimal_of_wall_corner` gives `IsOptimal (k ^ 2 - 6) k`: that step holds the
dilation, the corner pads, the total mass of the weight and the budget identity for every
`k`.  Four cells give `k = 11, 12, 13, 14`.

The file was first written against `SqPack.Draft.R35Spine`, where the hypotheses are three
closed facts about fixed boards instead of one statement for each `k`.  Two modules under
that route (`R26CornerFloor`, `R31ThinVertex`) passed this lane's memory limit and were
stopped, so the passage from the fixed boards to `Floors extra` for every `extra` is not
type-checked here. -/

namespace R1306

open SqPack SqPack.Funded

/-- The weight of the board of side `extra + 15` pays every tile in it. -/
def Floors (extra : ℕ) : Prop :=
  (∀ tile : USq, tile.closedSet ⊆ box ((extra + 15 : ℕ) : ℝ) →
      R25Repair.pureStrip ((extra : ℝ) + 15) tile →
      (Periodic.unit : ENNReal) ≤ Periodic.raw extra tile.closedSet) ∧
  (∀ tile : USq, tile.closedSet ⊆ box ((extra + 15 : ℕ) : ℝ) →
      ¬ R25Repair.pureStrip ((extra : ℝ) + 15) tile →
      ((2500 * 29 * 999383514 : ℕ) : ENNReal) ≤ Periodic.raw extra tile.closedSet)

theorem r1306_large (floors : ∀ extra, Floors extra) (k : ℕ) (large : 15 ≤ k) :
    IsOptimal (k ^ 2 - 6) (k : ℝ) := by
  obtain ⟨extra, rfl⟩ : ∃ extra, k = extra + 15 := ⟨k - 15, by omega⟩
  exact Periodic.optimal_of_wall_corner extra (floors extra).1 (floors extra).2

theorem r1306_conditional (floors : ∀ extra, Floors extra)
    (c115 : IsOptimal 115 11) (c138 : IsOptimal 138 12)
    (c163 : IsOptimal 163 13) (c190 : IsOptimal 190 14) (k : ℕ) (lower : 11 ≤ k) :
    IsOptimal (k ^ 2 - 6) (k : ℝ) := by
  by_cases large : 15 ≤ k
  · exact r1306_large floors k large
  · have choices : k = 11 ∨ k = 12 ∨ k = 13 ∨ k = 14 := by omega
    rcases choices with rfl | rfl | rfl | rfl
    · convert c115 using 1
    · convert c138 using 1
    · convert c163 using 1
    · convert c190 using 1

theorem r1306_claim (floors : ∀ extra, Floors extra)
    (c115 : IsOptimal 115 11) (c138 : IsOptimal 138 12)
    (c163 : IsOptimal 163 13) (c190 : IsOptimal 190 14) : Claim :=
  r1306_bridge (r1306_conditional floors c115 c138 c163 c190)

#print axioms r1306_large
#print axioms r1306_conditional
#print axioms r1306_claim

end R1306
