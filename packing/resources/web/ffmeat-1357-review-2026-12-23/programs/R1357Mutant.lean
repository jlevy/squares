/-
Negative control of K4 and K5 of the stage 4 review of issue 1357. Each statement below
is the lane's claim with one thing changed, offered the bridge as its proof. Lean must
refuse all three; the file is expected to fail.
-/
import R1357Bridge

namespace R1357

theorem wrong_count (h : SourceStatement) :
    ∀ t : ℝ, 27 / 100 < t → t < 28 / 100 → Sextic t → ∀ L : ℝ, Fits 27 L ↔ side t ≤ L := bridge h

theorem wrong_side (h : SourceStatement) :
    ∀ t : ℝ, 27 / 100 < t → t < 28 / 100 → Sextic t → ∀ L : ℝ,
      Fits 28 L ↔ (7 + 6 * t + t ^ 2) / (1 + 2 * t - t ^ 2) ≤ L := bridge h

theorem wrong_order (h : SourceStatement) :
    ∀ t : ℝ, 27 / 100 < t → t < 28 / 100 → Sextic t → ∀ L : ℝ, Fits 28 L ↔ side t < L := bridge h

end R1357
