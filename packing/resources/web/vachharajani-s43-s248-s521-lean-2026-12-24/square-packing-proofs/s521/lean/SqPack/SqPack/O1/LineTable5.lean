import SqPack.O1.LineCheck

set_option linter.style.longLine false
set_option linter.style.whitespace false

/-!
# The line cover of width 5, checked in the kernel

Weights in units of `10^-7` on the lines `x = k/10` (`work/opus/r4/strips/strip_5.json`), packed into one number, with their
prefix sums and moments; 22 pieces of the angles, 824 pairs of a piece and a left end.
Written by `work/opus/r5/mk_lean.py`.
-/

namespace SqPack.O1.Table5

def weights : ℕ := 0x4ca5900b78d1e08e50f675a70619b000000000000000000000000115eac0000001d34f9045e8100000070619b00000000000000000019791200000019791200000000000000000070619b000000045e811d34f9000000115eac00000000000000000000000070619b0f675a1e08e500b78d04ca59000000000000000000000000000000000000
def sums : ℕ := 0x2c041260002c041260002c041260002c041260002c041260002c041260002c041260002bb76cd0002babf4000029cb65b00028d4f0100021ced6600021ced6600021ced6600021ced6600021ced6600020b8eba00020b8eba0001ee59c10001e9fb400001e9fb4000017999a500017999a500017999a500017999a500016020930001602093000146a781000146a781000146a781000146a7810000d645e60000d645e60000d1e7650000b4b26c0000b4b26c0000a353c00000a353c00000a353c00000a353c00000a353c0000032f2250000238acb00000581e6000004ca59000000000000000000000000000000000000000000000000000000000000
def moments : ℕ := 0x44c65cb60044c65cb60044c65cb60044c65cb60044c65cb60044c65cb60044c65cb60043f3956a0043d4c0bb003ee74b29003c6fbdbf002ae07d87002ae07d87002ae07d87002ae07d87002ae07d870028808c030028808c030024bcb7ea002430e7ca002430e7ca00170577a000170577a000170577a000170577a000146f2bcc00146f2bcc00120bd21c00120bd21c00120bd21c00120bd21c000944320000094432000008f58cee000705086500070508650006007c510006007c510006007c510006007c510006007c5100019cac430001120a19000021c2f100001cbe16000000000000000000000000000000000000000000000000000000000000

def T (k : ℕ) : ℕ := digit weights 24 k
def F (k : ℕ) : ℕ := digit sums 40 k
def M (k : ℕ) : ℕ := digit moments 40 k

def pieces : List Piece := [
  ⟨55113711862, 0, 9, 10, 40, 0⟩,
  ⟨58211579334, 1, 9, 10, 40, 1⟩,
  ⟨111073230263, 1, 9, 11, 39, 1⟩,
  ⟨125778394090, 2, 9, 11, 39, 1⟩,
  ⟨168814612089, 2, 9, 12, 38, 1⟩,
  ⟨211882374789, 3, 9, 12, 38, 1⟩,
  ⟨216282140730, 3, 9, 13, 37, 1⟩,
  ⟨218482023701, 3, 9, 13, 37, 1⟩,
  ⟨220681906672, 3, 9, 13, 37, 1⟩,
  ⟨229481438556, 3, 9, 13, 37, 1⟩,
  ⟨252245266985, 4, 9, 13, 37, 1⟩,
  ⟨273429259858, 4, 8, 13, 37, 1⟩,
  ⟨284021256294, 4, 8, 13, 37, 1⟩,
  ⟨294613252731, 4, 8, 13, 37, 1⟩,
  ⟨312585908529, 5, 8, 13, 37, 1⟩,
  ⟨321572236428, 5, 8, 13, 37, 1⟩,
  ⟨326065400378, 5, 8, 13, 37, 1⟩,
  ⟨330558564328, 5, 8, 13, 37, 1⟩,
  ⟨366503875925, 5, 8, 13, 37, 1⟩,
  ⟨366503875927, 6, 7, 14, 37, 1⟩,
  ⟨449004668806, 6, 7, 14, 36, 1⟩,
  ⟨455432628213, 7, 7, 14, 36, 1⟩]

theorem table : tableOK 10 (10*5) 10000000 T F M = true := by decide +kernel
theorem small : Nat.ble (2*10*F (10*5)) 34359738368 = true := by decide +kernel
theorem check : run 10 5 (10*5) (10*10000000) 1099511627776 34359738368 F M 0 pieces = true := by decide +kernel
theorem far : Nat.ble (Nat.succ (2*1099511627776*1099511627776)) ((finish 0 pieces + 1099511627776)*(finish 0 pieces + 1099511627776)) = true := by
  decide +kernel
theorem total : F (10*5) = 46154022 := by decide +kernel

/-- **The lines cover the endless strip of width 5**, and their weights add up to at most `46154022/10^7`. -/
theorem cover :
    (∀ tile : USq, (∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ ((5 : ℕ):ℝ)) → 1 ≤ ∑ k ∈ Finset.range (60*5+1),
        rates 6 (10*5) 10000000 T k * (MeasureTheory.volume : MeasureTheory.Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet}) ∧
      (∑ k ∈ Finset.range (60*5+1), rates 6 (10*5) 10000000 T k) * ((10000000 : ℕ) : ENNReal) ≤ ((46154022 : ℕ) : ENNReal) := by
  have h := lines_of_checks (g := 6) (m := 10) (w := 5) (by norm_num) (by norm_num) (by norm_num) table
    (good_of_run (by norm_num) (by norm_num) (by norm_num) table small check far)
  rwa [total] at h

#print axioms cover

end SqPack.O1.Table5
