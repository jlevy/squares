import SqPack.O1.LineCheck

set_option linter.style.longLine false
set_option linter.style.whitespace false

/-!
# The line cover of width 4, checked in the kernel

Weights in units of `10^-7` on the lines `x = k/10` (`work/opus/r4/strips/strip_4.json`), packed into one number, with their
prefix sums and moments; 19 pieces of the angles, 523 pairs of a piece and a left end.
Written by `work/opus/r5/mk_lean.py`.
-/

namespace SqPack.O1.Table4

def weights : ℕ := 0xfeb4000000201ced09181e752eec09181e000000000000000000000000211ba00000000000001457ee5eaf4c1457ee000000000000211ba000000000000000000000000009181e752eec09181e201ced00000000feb4000000000000000000000000000000000000
def sums : ℕ := 0x21a8bfa00021a8bfa00021a8bfa00021a8bfa00021a8bfa00021a8bfa00021a8bfa0002198d460002198d460001f970590001f0583b00017b294f00017211310001721131000172113100017211310001721131000150f591000150f591000150f59100013c9da30000ddee570000c996690000c996690000c996690000a87ac90000a87ac90000a87ac90000a87ac90000a87ac900009f62ab00002a33bf0000211ba1000000feb4000000feb4000000000000000000000000000000000000000000000000000000000000
def moments : ℕ := 0x2a12ef88002a12ef88002a12ef88002a12ef88002a12ef88002a12ef88002a12ef880029f11ba00029f11ba00025ed7e000024d3925e00171812b6001610575000161057500016105750001610575000161057500012f5c0500012f5c0500012f5c05000114a89ca0009e4d7da000862513000086251300008625130000650973000065097300006509730000650973000065097300005ec8de6000158b8ae000106dfa0000005f838000005f838000000000000000000000000000000000000000000000000000000000000

def T (k : ℕ) : ℕ := digit weights 24 k
def F (k : ℕ) : ℕ := digit sums 40 k
def M (k : ℕ) : ℕ := digit moments 40 k

def pieces : List Piece := [
  ⟨55113711862, 0, 9, 10, 30, 0⟩,
  ⟨58211579334, 1, 9, 10, 30, 1⟩,
  ⟨111073230263, 1, 9, 11, 29, 1⟩,
  ⟨125778394090, 2, 9, 11, 29, 1⟩,
  ⟨168814612089, 2, 9, 12, 28, 1⟩,
  ⟨211882374789, 3, 9, 12, 28, 1⟩,
  ⟨220681906672, 3, 9, 13, 27, 1⟩,
  ⟨225081672614, 3, 9, 13, 27, 1⟩,
  ⟨229481438556, 3, 9, 13, 27, 1⟩,
  ⟨252245266985, 4, 9, 13, 27, 1⟩,
  ⟨273429259858, 4, 8, 13, 27, 1⟩,
  ⟨276077258967, 4, 8, 13, 27, 1⟩,
  ⟨278725258076, 4, 8, 13, 27, 1⟩,
  ⟨284021256294, 4, 8, 13, 27, 1⟩,
  ⟨294613252731, 4, 8, 13, 27, 1⟩,
  ⟨366503875925, 5, 8, 13, 27, 1⟩,
  ⟨366503875927, 6, 7, 14, 27, 1⟩,
  ⟨449004668806, 6, 7, 14, 26, 1⟩,
  ⟨455432628213, 7, 7, 14, 26, 1⟩]

theorem table : tableOK 10 (10*4) 10000000 T F M = true := by decide +kernel
theorem small : Nat.ble (2*10*F (10*4)) 34359738368 = true := by decide +kernel
theorem check : run 10 4 (10*4) (10*10000000) 1099511627776 34359738368 F M 0 pieces = true := by decide +kernel
theorem far : Nat.ble (Nat.succ (2*1099511627776*1099511627776)) ((finish 0 pieces + 1099511627776)*(finish 0 pieces + 1099511627776)) = true := by
  decide +kernel
theorem total : F (10*4) = 35294202 := by decide +kernel

/-- **The lines cover the endless strip of width 4**, and their weights add up to at most `35294202/10^7`. -/
theorem cover :
    (∀ tile : USq, (∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ ((4 : ℕ):ℝ)) → 1 ≤ ∑ k ∈ Finset.range (60*4+1),
        rates 6 (10*4) 10000000 T k * (MeasureTheory.volume : MeasureTheory.Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet}) ∧
      (∑ k ∈ Finset.range (60*4+1), rates 6 (10*4) 10000000 T k) * ((10000000 : ℕ) : ENNReal) ≤ ((35294202 : ℕ) : ENNReal) := by
  have h := lines_of_checks (g := 6) (m := 10) (w := 4) (by norm_num) (by norm_num) (by norm_num) table
    (good_of_run (by norm_num) (by norm_num) (by norm_num) table small check far)
  rwa [total] at h

#print axioms cover

end SqPack.O1.Table4
