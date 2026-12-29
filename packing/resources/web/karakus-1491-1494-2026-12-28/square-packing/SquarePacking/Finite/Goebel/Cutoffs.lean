module

public import SquarePacking.Finite.Goebel.Strips
import Mathlib.Tactic.Linarith

/-! # The three common Göbel cutoffs

The finite checker supplies smaller packings below integer part 100.
Induction on the original family reduces every sequence of extensions
to a single change of integer part. Standard strips need only the
unextended inputs in StripChecks. The other families use the comparisons
from the finite enumeration, and large sides need no input.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.Goebel

open Real WastedSpace.CompressionAngles WastedSpace.NonintegerOptima

/-- The two comparisons needed from a finite staircase or longer-strip case. -/
def Rivals (L : ℝ) (n : ℕ) : Prop :=
  (586 < n → ∃ T < L, T ∈ feasibleSides n) ∧
  (1309 < n → ∃ T < L, T ∈ sides 2 n)

/-- The base has side L and count n. The checker preserves the fractional
part and the excess over the grid when extending to integer part m. -/
def SmallCases (L : ℝ) (n : ℕ) : Prop :=
  ∀ m : ℕ, ⌊L⌋₊ ≤ m → m < 100 → ⌊L⌋₊ ^ 2 < n →
    Rivals (m + (L - ⌊L⌋₊)) (n + (m ^ 2 - ⌊L⌋₊ ^ 2))

/-- Finite inputs checked by verification/external/goebel/verify.py. -/
structure CutoffChecks : Prop extends StripChecks where
  staircase : ∀ a b : ℕ, 1 ≤ a → 1 ≤ b → b < 100 →
    (a = ⌊(b : ℝ) / √2⌋₊ ∨ a = ⌊(b : ℝ) / √2⌋₊ + 1) →
    SmallCases (a + 1 + b / √2) (2 * a * (a + 1) + b ^ 2)
  longer : ∀ k : ℕ, 2 ≤ k → k < 100 →
    SmallCases (2 + (stripFloor k + 2) / √2) (stripCount k + 1)

private def Cutoffs (L : ℝ) (n : ℕ) : Prop :=
  (586 < n → minimumSide n < L) ∧ (1309 < n → side 3 n < L) ∧
  (1311 < n → side 2 n < L)

private theorem from_two {L : ℝ} {n : ℕ} (h : side 2 n < L) : Cutoffs L n :=
  ⟨fun _ => (minimum_le (by decide : 1 ≤ 2) n).trans_lt h,
    fun _ => (side_le_of_subcount (by decide : 1 ≤ 2) (by decide : 2 ≤ 3) le_rfl).trans_lt h,
    fun _ => h⟩

private theorem Rivals.cutoffs {L : ℝ} {n : ℕ} (h : Rivals L n) : Cutoffs L n := by
  have two (hn : 1309 < n) : side 2 n < L := by
    obtain ⟨T, lt, fit⟩ := h.2 hn
    exact (side_le fit).trans_lt lt
  refine ⟨fun hn => ?_, fun hn =>
    (side_le_of_subcount (by decide : 1 ≤ 2) (by decide : 2 ≤ 3) le_rfl).trans_lt (two hn),
    fun hn => two (by omega)⟩
  obtain ⟨T, lt, fit⟩ := h.1 hn
  exact (minimumSide_le_iff.mpr fit).trans_lt lt

private theorem small_side {L : ℝ} {m : ℕ} (le : ⌊L⌋₊ ≤ m) (small : m < 100) : L < 100 := by
  by_contra! large
  have : 100 ≤ ⌊L⌋₊ := Nat.le_floor (by simpa using large)
  omega

private theorem Family.small {L : ℝ} {n : ℕ} (h : Family L n) (checks : CutoffChecks) :
    ∀ m : ℕ, ⌊L⌋₊ ≤ m → m < 100 → ⌊L⌋₊ ^ 2 < n →
      Cutoffs (m + (L - ⌊L⌋₊)) (n + (m ^ 2 - ⌊L⌋₊ ^ 2)) := by
  induction h with
  | staircase a b ha close =>
    intro m km small many
    have hb := staircase_pos ha close
    have bnd : b < 100 := by
      have lt := small_side km small
      have half : (b : ℝ) / 2 ≤ b / √2 := div_le_div_of_nonneg_left
        (by positivity) (by positivity) (by nlinarith [sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)])
      exact_mod_cast (show (b : ℝ) < 100 by linarith [(abs_lt.mp close).1])
    let q := ⌊(b : ℝ) / √2⌋₊
    have lo : q < a + 1 := by
      have le : (q : ℝ) ≤ b / √2 := Nat.floor_le (by positivity)
      exact_mod_cast (show (q : ℝ) < a + 1 by linarith [(abs_lt.mp close).1])
    have hi : a < q + 2 := by
      have lt : (b : ℝ) / √2 < q + 1 := Nat.lt_floor_add_one _
      exact_mod_cast (show (a : ℝ) < q + 2 by linarith [(abs_lt.mp close).2])
    exact (checks.staircase a b ha hb bnd (by omega) m km small many).cutoffs
  | longer k hk =>
    intro m km small many
    have ksmall : k < 100 := by
      have lt := small_side km small
      have upper : (stripFloor k : ℝ) + 2 < 98 * √2 :=
        (div_lt_iff₀ (by positivity)).mp (by linarith)
      have lower : ((k : ℝ) - 2) * √2 < stripFloor k + 1 := Nat.lt_floor_add_one _
      have : (k : ℝ) - 2 < 98 := lt_of_mul_lt_mul_right (by linarith : _ < 98 * √2)
        (by positivity)
      exact_mod_cast (show (k : ℝ) < 100 by linarith)
    exact (checks.longer k hk ksmall m km small many).cutoffs
  | standard k hk =>
    intro m km _ _
    rw [standard_floor] at km ⊢
    rw [add_sub_cancel_left]
    obtain ⟨free, three, two⟩ := checks.toStripChecks.extensions hk km
    exact ⟨free, fun hn => three (by omega), two⟩
  | @layer L n base ih =>
    intro m km small many
    rw [Nat.floor_add_one base.excess.1] at km many ⊢
    have prev := ih m (by omega) small (by nlinarith)
    have sq := Nat.pow_le_pow_left km 2
    have sum : n + 2 * ⌊L⌋₊ + 1 + (m ^ 2 - (⌊L⌋₊ + 1) ^ 2) =
        n + (m ^ 2 - ⌊L⌋₊ ^ 2) := by
      have : (⌊L⌋₊ + 1) ^ 2 = ⌊L⌋₊ ^ 2 + 2 * ⌊L⌋₊ + 1 := by ring
      omega
    rw [sum, Nat.cast_add_one, add_sub_add_right_eq_sub]
    exact prev

/-- Combined cutoffs for the three families and every number of extensions.
Only the finite packing data are external. -/
theorem Family.cutoffs {L : ℝ} {n : ℕ} (h : Family L n) (checks : CutoffChecks) :
    (586 < n → minimumSide n < L) ∧ (1309 < n → side 3 n < L) ∧
    (1311 < n → side 2 n < L) := by
  rcases le_or_gt 100 L with large | small
  · exact from_two (h.improve large)
  rcases le_or_gt n (⌊L⌋₊ ^ 2) with few | many
  · have lt := lt_of_le_of_ne (Nat.floor_le h.excess.1) (h.irrational.ne_nat ⌊L⌋₊).symm
    exact from_two ((side_le (grid (by decide) few)).trans_lt lt)
  have bound : ⌊L⌋₊ < 100 := by
    exact_mod_cast ((Nat.floor_le h.excess.1).trans_lt small)
  simpa [Cutoffs] using h.small checks ⌊L⌋₊ le_rfl bound many

end SquarePacking.Goebel
