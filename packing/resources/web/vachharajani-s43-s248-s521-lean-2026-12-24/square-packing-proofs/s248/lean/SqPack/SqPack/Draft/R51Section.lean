import SqPack.Draft.R51Rail

/-!
Round 51 (Fable).  THE SECTION OF A LISTED RAIL IS THE SECTION OF THE BOARD.

`section_eq`: the half-open section `Leaf50.sectionSet` of a tile on a rail of a ticket (level
`normal / 10`, tenth `[segment / 10, (segment + 1) / 10)`) is, letter for letter, the set whose
length `Board49.cellPhysical` weighs for that rail (`boardSection`: unit cell `normal / 10` or
`segment / 10`, phase `normal % 10`, tenth `segment % 10`).  `sum_mono`: a list sum is monotone.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Ticket51

open Leaf50

theorem tenth_split (n : ℕ) :
    (((n : ℚ) / 10 : ℚ) : ℝ) = ((n / 10 : ℕ) : ℝ) + ((n % 10 : ℕ) : ℝ) / 10 := by
  have h : ((10 * (n / 10) + n % 10 : ℕ) : ℝ) = (n : ℝ) := by
    exact_mod_cast Nat.div_add_mod n 10
  push_cast at h ⊢
  linarith

/-- The half-open section of a set on a rail segment, in the form of `Board49.cellPhysical`. -/
def boardSection (vertical : Bool) (normal segment : ℕ) (S : Set Plane) : Set ℝ :=
  if vertical then
    {y : ℝ | (![((normal / 10 : ℕ) : ℝ) + ((normal % 10 : ℕ) : ℝ) / 10, y] : Plane) ∈ S} ∩
      Set.Ico (((segment / 10 : ℕ) : ℝ) + ((segment % 10 : ℕ) : ℝ) / 10)
        (((segment / 10 : ℕ) : ℝ) + (((segment % 10 : ℕ) : ℝ) + 1) / 10)
  else
    {x : ℝ | (![x, ((normal / 10 : ℕ) : ℝ) + ((normal % 10 : ℕ) : ℝ) / 10] : Plane) ∈ S} ∩
      Set.Ico (((segment / 10 : ℕ) : ℝ) + ((segment % 10 : ℕ) : ℝ) / 10)
        (((segment / 10 : ℕ) : ℝ) + (((segment % 10 : ℕ) : ℝ) + 1) / 10)

theorem section_eq (rail : Rail) (tile : USq) :
    sectionSet rail.vertical tile (rail.level : ℝ) (rail.start : ℝ) (rail.stop : ℝ) =
      boardSection rail.vertical rail.normal rail.segment tile.closedSet := by
  have level : ((rail.level : ℚ) : ℝ) =
      ((rail.normal / 10 : ℕ) : ℝ) + ((rail.normal % 10 : ℕ) : ℝ) / 10 := tenth_split rail.normal
  have start : ((rail.start : ℚ) : ℝ) =
      ((rail.segment / 10 : ℕ) : ℝ) + ((rail.segment % 10 : ℕ) : ℝ) / 10 :=
    tenth_split rail.segment
  have stop : ((rail.stop : ℚ) : ℝ) =
      ((rail.segment / 10 : ℕ) : ℝ) + (((rail.segment % 10 : ℕ) : ℝ) + 1) / 10 := by
    have h := tenth_split rail.segment
    have unfolded : ((rail.stop : ℚ) : ℝ) = ((((rail.segment : ℚ) + 1) / 10 : ℚ) : ℝ) := rfl
    rw [unfolded]
    push_cast at h ⊢
    linarith
  rw [level, start, stop]
  generalize rail.vertical = vertical
  cases vertical
  · rfl
  · rfl

theorem sum_mono {α : Type} (l : List α) (f g : α → ENNReal) (h : ∀ x ∈ l, f x ≤ g x) :
    (l.map f).sum ≤ (l.map g).sum := by
  induction l with
  | nil => exact le_refl _
  | cons head tail ih =>
    change f head + (tail.map f).sum ≤ g head + (tail.map g).sum
    exact add_le_add (h head (List.mem_cons.mpr (Or.inl rfl)))
      (ih (fun x mem => h x (List.mem_cons.mpr (Or.inr mem))))

#print axioms tenth_split
#print axioms section_eq
#print axioms sum_mono

end SqPack.Ticket51
