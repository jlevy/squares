import SqPack.Draft.R51Fold

open Set

noncomputable section

namespace SqPack.Atlas51

open Flat51 Ticket51

def Paid (leaf : Leaf) := ∀ (tile : USq) (turn : ℝ), tile.closedSet ⊆ box 23 → Inside leaf tile turn →
  1 ≤ board tile.closedSet

theorem split_x (leaf : Leaf) (cut : ℚ) (one : Paid {leaf with east := cut}) (two : Paid {leaf with west := cut}) : Paid leaf := by
  intro tile turn fits pose
  rcases le_total tile.x (cut : ℝ) with left|right
  · exact one tile turn fits {pose with east := left}
  · exact two tile turn fits {pose with west := right}

theorem split_y (leaf : Leaf) (cut : ℚ) (one : Paid {leaf with north := cut}) (two : Paid {leaf with south := cut}) : Paid leaf := by
  intro tile turn fits pose
  rcases le_total tile.y (cut : ℝ) with left|right
  · exact one tile turn fits {pose with north := left}
  · exact two tile turn fits {pose with south := right}

theorem split_turn (leaf : Leaf) (cut : ℚ) (one : Paid {leaf with hi := cut}) (two : Paid {leaf with lo := cut}) : Paid leaf := by
  intro tile turn fits pose
  rcases le_total turn (cut : ℝ) with left|right
  · exact one tile turn fits {pose with hi := left}
  · exact two tile turn fits {pose with lo := right}

def Starts (lower : ℕ) (turn : ℚ) : Prop := (lower : ℚ)*(1+turn^2) ≤ 5*(1+2*turn-turn^2)

instance (lower : ℕ) (turn : ℚ) : Decidable (Starts lower turn) := by unfold Starts; infer_instance

theorem span_floor (lower : ℕ) (left right : ℚ) {tile : USq} {turn : ℝ} (pose : Pose tile turn)
    (low : (left : ℝ) ≤ turn) (high : turn ≤ (right : ℝ)) (first : Starts lower left) (last : Starts lower right) :
    (lower : ℝ) ≤ 5*(Real.cos tile.angle + Real.sin tile.angle) := by
  have one : (lower : ℝ)*(1+(left : ℝ)^2) ≤ 5*(1+2*(left : ℝ)-(left : ℝ)^2) := by exact_mod_cast first
  have two : (lower : ℝ)*(1+(right : ℝ)^2) ≤ 5*(1+2*(right : ℝ)-(right : ℝ)^2) := by exact_mod_cast last
  have coeff : 0 ≤ 5+(lower : ℝ) := by positivity
  have middle : (lower : ℝ)*(1+turn^2) ≤ 5*(1+2*turn-turn^2) := by
    by_cases slope : 0 ≤ 10-2*(5+(lower:ℝ))*turn
    · nlinarith only [one, mul_nonneg (sub_nonneg.mpr low) slope, mul_nonneg coeff (sq_nonneg (turn-(left:ℝ)))]
    · nlinarith only [two, mul_nonneg (sub_nonneg.mpr high) (neg_nonneg.mpr (le_of_not_ge slope)),
        mul_nonneg coeff (sq_nonneg ((right:ℝ)-turn))]
  apply le_of_mul_le_mul_right _ (show 0 < 1+turn^2 by positivity)
  nlinarith only [pose.cosFrame,pose.sinFrame,middle]

theorem tenth (lower : ℕ) (before : lower < 115) (value : ℝ) (left : (lower : ℝ) ≤ 10*value) (right : value ≤ 23/2) :
    ∃ idx : ℕ, lower ≤ idx ∧ idx < 115 ∧ (idx : ℝ)/10 ≤ value ∧ value ≤ ((idx : ℝ)+1)/10 := by
  let idx := min ⌊10*value⌋₊ 114
  have base := (Nat.le_floor_iff ((Nat.cast_nonneg lower).trans left)).mpr left
  have first : idx ≤ ⌊10*value⌋₊ := min_le_left ..
  have under : (idx : ℝ) ≤ 10*value := (show (idx : ℝ) ≤ (⌊10*value⌋₊ : ℕ) by exact_mod_cast first).trans
    (Nat.floor_le ((Nat.cast_nonneg lower).trans left))
  refine ⟨idx,le_min base (by omega), (min_le_right .. : idx ≤ 114).trans_lt (by decide),by linarith,?_⟩
  rcases le_total ⌊10*value⌋₊ 114 with inside|edge
  · dsimp only [idx]; rw [min_eq_left inside]; linarith only [Nat.lt_floor_add_one (10*value)]
  · dsimp only [idx]; rw [min_eq_right edge]; norm_num; linarith

def root (east north : ℕ) (left right : ℚ) : Leaf :=
  ⟨(east : ℚ)/10,((east : ℚ)+1)/10,(north : ℚ)/10,((north : ℚ)+1)/10,left,right⟩

theorem root_dispatch (lower : ℕ) (left right : ℚ) (before : lower < 115) (first : Starts lower left) (last : Starts lower right)
    (paid : ∀ east, lower ≤ east → east < 115 → ∀ north, lower ≤ north → north < 115 → Paid (root east north left right))
    (tile : USq) (turn : ℝ) (fits : tile.closedSet ⊆ box 23) (pose : Pose tile turn) (low : (left : ℝ) ≤ turn) (high : turn ≤ (right : ℝ)) :
    1 ≤ board tile.closedSet := by
  have bounds := span_floor lower left right pose low high first last
  obtain ⟨east,ex,eh,west,xhi⟩ := tenth lower before tile.x (by linarith only [bounds,pose.west]) pose.east
  obtain ⟨north,ny,nh,south,yhi⟩ := tenth lower before tile.y (by linarith only [bounds,pose.south]) pose.north
  apply paid east ex eh north ny nh tile turn fits
  exact ⟨by simpa [root] using west, by simpa [root] using xhi, by simpa [root] using south, by simpa [root] using yhi,
    low,high,pose.cosFrame,pose.sinFrame⟩

theorem span_index (cuts : ℕ → ℝ) (turn : ℝ) (low : cuts 0 ≤ turn) {count : ℕ} (positive : 0 < count) (high : turn ≤ cuts count) :
    ∃ idx, idx < count ∧ cuts idx ≤ turn ∧ turn ≤ cuts (idx+1) := by
  induction count with
  | zero => omega
  | succ count ih =>
    by_cases final : cuts count ≤ turn
    · exact ⟨count,Nat.lt_succ_self _,final,high⟩
    · have pos : 0 < count := by
        by_contra! zero
        have eq : count = 0 := by omega
        rw [eq] at final
        exact final low
      obtain ⟨idx,within,one,two⟩ := ih pos (le_of_not_ge final)
      exact ⟨idx,Nat.lt_succ_of_lt within,one,two⟩

#print axioms split_x
#print axioms split_y
#print axioms split_turn
#print axioms span_floor
#print axioms root_dispatch
#print axioms span_index

end SqPack.Atlas51
