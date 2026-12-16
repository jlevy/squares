import SqPack.Squares
import R1306Bridge

/-! Written after the findings freeze.  The upper bound for every `k`, from the source's
`packable_grid`, in the source's wording and in this lane's reference wording. -/

namespace R1306

open SqPack

theorem r1306_upper (k : ℕ) : Packable (k ^ 2 - 6) (k : ℝ) :=
  packable_grid (by rw [← pow_two]; exact Nat.sub_le _ _)

theorem r1306_upper_fits (k : ℕ) : Fits (k ^ 2 - 6) (k : ℝ) :=
  (packable_iff_fits _ _).mp (r1306_upper k)

#print axioms r1306_upper
#print axioms r1306_upper_fits

end R1306
