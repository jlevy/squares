import SqPack.Draft.R51RootPlan

namespace SqPack.Fold54

open Atlas51 Ticket51

def width (idx : ℕ) := 115 - start idx

def address (idx rank : ℕ) : ℕ × ℕ :=
  (start idx + rank / width idx, start idx + rank % width idx)

def Owed (idx : ℕ) (key : ℕ × ℕ) := Paid (root key.1 key.2 (edge idx) (edge (idx + 1)))

def Block (idx first last : ℕ) := ∀ rank, first ≤ rank → rank < last → Owed idx (address idx rank)

def Band (idx : ℕ) := ∀ east, start idx ≤ east → east < 115 → ∀ north, start idx ≤ north → north < 115 →
  Paid (root east north (edge idx) (edge (idx + 1)))

theorem of_manifest {idx first count : ℕ} {keys : List (ℕ × ℕ)}
    (paid : ∀ key ∈ keys, Owed idx key)
    (enumerated : ∀ offset : Fin count, address idx (first + offset.val) ∈ keys) : Block idx first (first + count) := by
  intro rank lower upper
  have member := enumerated ⟨rank - first, by omega⟩
  simpa [Nat.add_sub_of_le lower] using paid _ member

theorem append {idx first middle last : ℕ} (left : Block idx first middle) (right : Block idx middle last) :
    Block idx first last := by
  intro rank lower upper
  by_cases inside : rank < middle
  · exact left rank lower inside
  · exact right rank (by omega) upper

theorem band_of_block {idx : ℕ} (allPaid : Block idx 0 (width idx * width idx)) : Band idx := by
  intro east eastLow eastHigh north northLow northHigh
  have wide : 0 < width idx := by unfold width; omega
  have row : east - start idx < width idx := by unfold width; omega
  have col : north - start idx < width idx := by unfold width; omega
  let rank := width idx * (east - start idx) + (north - start idx)
  have bound : rank < width idx * width idx := calc
    rank < width idx * (east - start idx) + width idx := Nat.add_lt_add_left col _
    _ = width idx * (east - start idx + 1) := (Nat.mul_succ _ _).symm
    _ ≤ _ := Nat.mul_le_mul_left _ row
  have decoded : address idx rank = (east, north) := by
    simp [address, rank, Nat.mul_add_div wide, Nat.div_eq_of_lt col, Nat.mod_eq_of_lt col,
      Nat.add_sub_of_le eastLow, Nat.add_sub_of_le northLow]
  have payment := allPaid rank (Nat.zero_le _) bound
  rw [decoded] at payment
  exact payment

theorem positive_of_bands (allBands : ∀ idx, idx < 100 → Band idx) : PositiveRoots := allBands

#print axioms of_manifest
#print axioms append
#print axioms band_of_block
#print axioms positive_of_bands

end SqPack.Fold54
