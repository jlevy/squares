import SqPack.ArchiveBridge
import SquarePackingArchive.NagamochiPackingTheorem
import SquarePackingArchive.Records.Square22
import SquarePackingArchive.Records.Square33

/-!
# Two below a square (`s(k² - 2) = k` for every `k ≥ 2`), and `s(22) = 5`, `s(33) = 6`

The proofs are NOT ours: they are theorems of `SquarePackingArchive` (chelokot's archive, see
`SquarePackingArchive/VENDORED.md`), compiled here and carried to our `IsOptimal` by `SqPack/ArchiveBridge.lean`:
* `Records.NearSquare.squareMinusTwo_isMinimumSide : 2 ≤ size → IsMinimumSide (size * size - 2) size`
  (a compensation proof over Nagamochi's measure; it does not use Lemma 1 of Nagamochi 2005, which is false);
* `Records.Square22.s22_eq_five`, `Records.Square33.s33_eq_six` (Bentz, arXiv:1606.03746).
-/

set_option linter.style.longLine false

namespace SqPack

/-- `s(k² - 2) = k` for every `k ≥ 2`: the cells 2, 7, 14, 23, ..., 959. -/
theorem isOptimal_sq_sub_two (k : ℕ) (hk : 2 ≤ k) : IsOptimal (k ^ 2 - 2) (k : ℝ) := by
  have hkk : 2 * 2 ≤ k * k := Nat.mul_le_mul hk hk
  have hpos : 0 < k * k - 2 := by omega
  rw [pow_two]
  exact isOptimal_of_isMinimumSide hpos
    (SquarePackingArchive.Records.NearSquare.squareMinusTwo_isMinimumSide hk)

/-- `s(22) = 5`. -/
theorem isOptimal_22 : IsOptimal 22 5 :=
  isOptimal_of_isMinimumSide (by norm_num) SquarePackingArchive.Records.Square22.s22_eq_five

/-- `s(33) = 6`. -/
theorem isOptimal_33 : IsOptimal 33 6 :=
  isOptimal_of_isMinimumSide (by norm_num) SquarePackingArchive.Records.Square33.s33_eq_six

end SqPack
