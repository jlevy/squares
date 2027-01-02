import SquarePackingAsymptotic

/-!
Lane r1552 (think-ffk2): the width obstruction at 00a0cf44 (tag v1.0.1), the commit the
reporter's comment of 2 January 2027 03:37Z names. Run after Layer1_FanObstruction.lean of
that commit has replaced the pin's and the package has been rebuilt.

  lake env lean r1552_v101.lean
-/

open SquarePacking

set_option pp.numericTypes true in
#print FiniteBridge.FreeFan
#check @FiniteBridge.FreeFan.ofFan
#check @FiniteBridge.free_fan_le_upright
#check @FiniteBridge.free_end_le_upright
#check @FiniteBridge.no_free_fan_below_64
#check @FiniteBridge.no_fan_below_64
#print axioms FiniteBridge.no_free_fan_below_64
#print axioms FiniteBridge.free_end_le_upright
#print axioms FiniteBridge.free_fan_le_upright
#print axioms FiniteBridge.no_fan_below_64
#print axioms FiniteBridge.twelve_and_a_half
#print axioms FiniteBridge.bridge

/-- This review's: the new hypothesis is weaker than the old one, so the new theorem implies
the old. The converse direction is not a theorem: `FreeFan` drops the field `tall`. -/
example {a σ : ℝ} {B : ℕ} {t D : ℕ → ℝ} {m N : ℕ → ℕ} (h : TowerD.Fan a σ B t D m N) :
    FiniteBridge.FreeFan a σ B t D m N := FiniteBridge.FreeFan.ofFan h
