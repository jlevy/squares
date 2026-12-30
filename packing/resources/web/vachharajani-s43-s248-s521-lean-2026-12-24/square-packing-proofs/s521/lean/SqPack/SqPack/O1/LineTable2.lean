import SqPack.O1.LineCheck

set_option linter.style.longLine false
set_option linter.style.whitespace false

/-!
# The line cover of width 2, checked in the kernel

Weights in units of `10^-7` on the lines `x = k/10` (`work/opus/r4/strips/strip_2.json`), packed into one number, with their
prefix sums and moments; 13 pieces of the angles, 101 pairs of a piece and a left end.
Written by `work/opus/r5/mk_lean.py`.
-/

namespace SqPack.O1.Table2

def weights : ℕ := 0x1964638567ef196463000000000000000000000000000000000000000000000000000000
def sums : ℕ := 0xb830b50000b830b50000b830b50000b830b50000b830b50000b830b50000b830b50000b830b50000b830b50000b830b500009ecc520000196463000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
def moments : ℕ := 0x731e712000731e712000731e712000731e712000731e712000731e712000731e712000731e712000731e712000731e71200061a96d10000e4877b000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000

def T (k : ℕ) : ℕ := digit weights 24 k
def F (k : ℕ) : ℕ := digit sums 40 k
def M (k : ℕ) : ℕ := digit moments 40 k

def pieces : List Piece := [
  ⟨55113711862, 0, 9, 10, 10, 0⟩,
  ⟨58211579334, 1, 9, 10, 10, 1⟩,
  ⟨111073230263, 1, 9, 11, 9, 1⟩,
  ⟨125778394090, 2, 9, 11, 9, 1⟩,
  ⟨168814612089, 2, 9, 12, 8, 1⟩,
  ⟨211882374789, 3, 9, 12, 8, 1⟩,
  ⟨229481438556, 3, 9, 13, 7, 1⟩,
  ⟨252245266985, 4, 9, 13, 7, 1⟩,
  ⟨294613252731, 4, 8, 13, 7, 1⟩,
  ⟨366503875925, 5, 8, 13, 7, 1⟩,
  ⟨366503875927, 6, 7, 14, 7, 1⟩,
  ⟨449004668806, 6, 7, 14, 6, 1⟩,
  ⟨455432628213, 7, 7, 14, 6, 1⟩]

theorem table : tableOK 10 (10*2) 10000000 T F M = true := by decide +kernel
theorem small : Nat.ble (2*10*F (10*2)) 34359738368 = true := by decide +kernel
theorem check : run 10 2 (10*2) (10*10000000) 1099511627776 34359738368 F M 0 pieces = true := by decide +kernel
theorem far : Nat.ble (Nat.succ (2*1099511627776*1099511627776)) ((finish 0 pieces + 1099511627776)*(finish 0 pieces + 1099511627776)) = true := by
  decide +kernel
theorem total : F (10*2) = 12071093 := by decide +kernel

/-- **The lines cover the endless strip of width 2**, and their weights add up to at most `12071093/10^7`. -/
theorem cover :
    (∀ tile : USq, (∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ ((2 : ℕ):ℝ)) → 1 ≤ ∑ k ∈ Finset.range (60*2+1),
        rates 6 (10*2) 10000000 T k * (MeasureTheory.volume : MeasureTheory.Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet}) ∧
      (∑ k ∈ Finset.range (60*2+1), rates 6 (10*2) 10000000 T k) * ((10000000 : ℕ) : ENNReal) ≤ ((12071093 : ℕ) : ENNReal) := by
  have h := lines_of_checks (g := 6) (m := 10) (w := 2) (by norm_num) (by norm_num) (by norm_num) table
    (good_of_run (by norm_num) (by norm_num) (by norm_num) table small check far)
  rwa [total] at h

#print axioms cover

end SqPack.O1.Table2
