import SqPack.O1.LineCheck

set_option linter.style.longLine false
set_option linter.style.whitespace false

/-!
# The line cover of width 3, checked in the kernel

Weights in units of `10^-7` on the lines `x = k/10` (`work/opus/r4/strips/strip_3.json`), packed into one number, with their
prefix sums and moments; 25 pieces of the angles, 427 pairs of a piece and a left end.
Written by `work/opus/r5/mk_lean.py`.
-/

namespace SqPack.O1.Table3

def weights : ℕ := 0x9501805dd4e184f237b42bc0000000d80b800000001928a0aa63901928a0000000d80b80000007b42bc184f2305dd4e095018000000000000000000000000000000000000000000
def sums : ℕ := 0x16e4b4700016e4b4700016e4b4700016e4b4700016e4b4700016e4b4700016e4b4700016e4b47000164fb2f00015f1de1000146cebe0000cb8c020000cb8c020000be0b4a0000be0b4a0000bc78c00000b1d2870000b03ffd0000b03ffd0000a2bf450000a2bf450000277c8900000f2d6600000950180000000000000000000000000000000000000000000000000000000000000000000000
def moments : ℕ := 0x1576692900157669290015766929001576692900157669290015766929001576692900157669290014a0370100141f324d001220b46e00087f7dbe00087f7dbe00078c70ce00078c70ce000773482e0006d38ad70006bd874b0006bd874b00061b7eab00061b7eab00014ae3530000701b1800004130a80000000000000000000000000000000000000000000000000000000000000000000000

def T (k : ℕ) : ℕ := digit weights 24 k
def F (k : ℕ) : ℕ := digit sums 40 k
def M (k : ℕ) : ℕ := digit moments 40 k

def pieces : List Piece := [
  ⟨55113711862, 0, 9, 10, 20, 0⟩,
  ⟨58211579334, 1, 9, 10, 20, 1⟩,
  ⟨111073230263, 1, 9, 11, 19, 1⟩,
  ⟨125778394090, 2, 9, 11, 19, 1⟩,
  ⟨168814612089, 2, 9, 12, 18, 1⟩,
  ⟨211882374789, 3, 9, 12, 18, 1⟩,
  ⟨229481438556, 3, 9, 13, 17, 1⟩,
  ⟨252245266985, 4, 9, 13, 17, 1⟩,
  ⟨294613252731, 4, 8, 13, 17, 1⟩,
  ⟨330558564328, 5, 8, 13, 17, 1⟩,
  ⟨348531220126, 5, 8, 13, 17, 1⟩,
  ⟨357517548025, 5, 8, 13, 17, 1⟩,
  ⟨362010711975, 5, 8, 13, 17, 1⟩,
  ⟨366503875925, 5, 8, 13, 17, 1⟩,
  ⟨366503875927, 6, 7, 14, 17, 1⟩,
  ⟨371660175481, 6, 7, 14, 16, 1⟩,
  ⟨376816475036, 6, 7, 14, 16, 1⟩,
  ⟨381972774591, 6, 7, 14, 16, 1⟩,
  ⟨384550924368, 6, 7, 14, 16, 1⟩,
  ⟨387129074146, 6, 7, 14, 16, 1⟩,
  ⟨407754272366, 6, 7, 14, 16, 1⟩,
  ⟨428379470586, 6, 7, 14, 16, 1⟩,
  ⟨438692069696, 6, 7, 14, 16, 1⟩,
  ⟨449004668806, 6, 7, 14, 16, 1⟩,
  ⟨455432628213, 7, 7, 14, 16, 1⟩]

theorem table : tableOK 10 (10*3) 10000000 T F M = true := by decide +kernel
theorem small : Nat.ble (2*10*F (10*3)) 34359738368 = true := by decide +kernel
theorem check : run 10 3 (10*3) (10*10000000) 1099511627776 34359738368 F M 0 pieces = true := by decide +kernel
theorem far : Nat.ble (Nat.succ (2*1099511627776*1099511627776)) ((finish 0 pieces + 1099511627776)*(finish 0 pieces + 1099511627776)) = true := by
  decide +kernel
theorem total : F (10*3) = 24005447 := by decide +kernel

/-- **The lines cover the endless strip of width 3**, and their weights add up to at most `24005447/10^7`. -/
theorem cover :
    (∀ tile : USq, (∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ ((3 : ℕ):ℝ)) → 1 ≤ ∑ k ∈ Finset.range (60*3+1),
        rates 6 (10*3) 10000000 T k * (MeasureTheory.volume : MeasureTheory.Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet}) ∧
      (∑ k ∈ Finset.range (60*3+1), rates 6 (10*3) 10000000 T k) * ((10000000 : ℕ) : ENNReal) ≤ ((24005447 : ℕ) : ENNReal) := by
  have h := lines_of_checks (g := 6) (m := 10) (w := 3) (by norm_num) (by norm_num) (by norm_num) table
    (good_of_run (by norm_num) (by norm_num) (by norm_num) table small check far)
  rwa [total] at h

#print axioms cover

end SqPack.O1.Table3
