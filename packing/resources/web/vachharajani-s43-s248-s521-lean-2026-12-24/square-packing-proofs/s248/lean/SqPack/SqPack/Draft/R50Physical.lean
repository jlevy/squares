import SqPack.Draft.R42PaintedBudget
import SqPack.Draft.R50Board
import SqPack.Draft.R49Chord

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

def representativeCoordinate : Painted42.Band → ℝ
  | .left distance => distance
  | .phase part => 11 + part
  | .right distance => 23 - distance

def seedSegment (vertical : Bool) (phase : Fin 10) : Measure Plane :=
  ((volume : Measure ℝ).restrict (Ico 0 1)).map fun pos =>
    if vertical then ![(phase.val : ℝ) / 10, pos] else ![pos, (phase.val : ℝ) / 10]

def seed : Measure Plane :=
  (volume : Measure Plane).restrict {point | point 0 ∈ Ico 0 1 ∧ point 1 ∈ Ico 0 1} +
    (∑ phase : Fin 10, seedSegment false phase) + ∑ phase : Fin 10, seedSegment true phase

def normalized (numerator : ℕ) : ENNReal := ENNReal.ofReal ((numerator : ℝ) / unit)

def onRail (pos : ℝ) : Prop := ∃ phase : Fin 10, pos = (phase.val : ℝ) / 10

def paint : Painted42.Paint := by
  classical
  exact fun key point =>
    let east := representativeCoordinate (key 0)
    let north := representativeCoordinate (key 1)
    if onRail (point 1) then normalized (10 * rail 23 ⌊10*north⌋₊ ⌊10*east⌋₊)
    else if onRail (point 0) then normalized (10 * rail 23 ⌊10*east⌋₊ ⌊10*north⌋₊)
    else normalized (100 * pixel 23 ⌊north⌋₊ ⌊east⌋₊)

def slotIndex : Painted42.Slot 1 → Fin 3
  | .inl false => 0
  | .inr _ => 1
  | .inl true => 2

def tapeTable (east north : Painted42.Slot 1) : ENNReal :=
  normalized (price (slotIndex north) (slotIndex east))

theorem normalized_add (first second : ℕ) :
    normalized first + normalized second = normalized (first + second) := by
  unfold normalized
  rw [← ENNReal.ofReal_add (by positivity) (by positivity), Nat.cast_add, add_div]

theorem outside_tape : Painted42.outside tapeTable < 477 := by
  simp only [Painted42.outside, Fintype.sum_bool, tapeTable, slotIndex, price_00, price_02,
    price_20, price_22, normalized_add]
  rw [show (477 : ENNReal) = ENNReal.ofReal (477 : ℝ) by norm_num]
  apply (ENNReal.ofReal_lt_ofReal_iff (q := 477) (by norm_num)).2
  norm_num [unit]

theorem wall_tape : Painted42.walls tapeTable = 44 := by
  simp only [Painted42.walls, Fintype.sum_bool, tapeTable, slotIndex, price_01, price_21,
    price_10, price_12, normalized_add]
  norm_num [normalized, unit]

theorem core_tape : Painted42.core tapeTable = 1 := by
  simp only [Painted42.core, tapeTable, slotIndex, price_11]
  norm_num [normalized, unit]

theorem deficit_of_cover_and_prices
    (cover : IsMeasureCover 23 (Painted42.board seed paint 10 23))
    (integrals : Painted42.massTable seed paint 10 = tapeTable)
    {side : ℕ} (wide : 22 ≤ side) : IsOptimal (side^2-7) side := by
  apply Painted42.deficit_from_finite_prices (depth := 10) (by decide) seed paint cover _ _ _ wide
  · rw [integrals]; exact outside_tape
  · rw [integrals]; exact wall_tape.le
  · rw [integrals]; exact core_tape.le

#print axioms deficit_of_cover_and_prices

end SqPack.Board49
