import SqPack.Draft.R51Rail

/-!
Round 51 (Fable).  THE TOTAL OF A LEAF: FROM EIGHT VERTEX TOTALS TO EVERY POSE.

`pose_total`: if each of the eight rational vertex totals of a leaf (`Ticket51.vertexTotal`: base
level + pixel credit + the weighted bills) is at least one, then at every position `(a, b)` of the
centre in the box and every position `ρ` of the turn on the chart the weighted sum of the
interpolated bills (`poseSum`) is at least one minus the base level and the pixel credit: the
interpolation is linear in each bill, so it commutes with the weighted sum (`poseSum_eq`).
`rails_mass`: the weighted lengths of the physical sections of the listed rails are at least
`poseSum`, if every rail pays its interpolated bill (`Ticket51.rail_sound`).
Nothing is assumed; no rail is identified with the board here.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Ticket51

open Bend50 Leaf50 Sharp50

/-- The weighted sum of one real number a rail. -/
def realSum (den : ℕ) (rails : List Rail) (pick : Rail → ℚ) : ℝ :=
  (rails.map fun rail => (rail.weight : ℝ) / den * ((pick rail : ℚ) : ℝ)).sum

theorem cast_ratSum (den : ℕ) (rails : List Rail) (pick : Rail → ℚ) :
    ((ratSum den rails pick : ℚ) : ℝ) = realSum den rails pick := by
  induction rails with
  | nil =>
    change (((0 : ℚ)) : ℝ) = (0 : ℝ)
    exact Rat.cast_zero
  | cons head tail ih =>
    change ((((head.weight : ℚ) / den * pick head + ratSum den tail pick : ℚ)) : ℝ) =
      (head.weight : ℝ) / den * ((pick head : ℚ) : ℝ) + realSum den tail pick
    rw [Rat.cast_add, ih, Rat.cast_mul, Rat.cast_div, Rat.cast_natCast, Rat.cast_natCast]

def firstSum (den : ℕ) (rails : List Rail) (site : Fin 4) : ℝ :=
  realSum den rails (fun rail => rail.first site)

def lastSum (den : ℕ) (rails : List Rail) (site : Fin 4) : ℝ :=
  realSum den rails (fun rail => rail.last site)

/-- The interpolated bill of a rail at the position `(a, b)` of the centre and `ρ` of the turn. -/
def poseBill (rail : Rail) (a b ρ : ℝ) : ℝ :=
  Chord49.mix (bilinear a b)
    (fun site => blend ρ ((rail.first site : ℚ) : ℝ) ((rail.last site : ℚ) : ℝ))

/-- The weighted sum of the interpolated bills. -/
def poseSum (den : ℕ) (rails : List Rail) (a b ρ : ℝ) : ℝ :=
  (rails.map fun rail => (rail.weight : ℝ) / den * poseBill rail a b ρ).sum

theorem mix_blend_linear (a b ρ c : ℝ) (f l F L : Fin 4 → ℝ) :
    Chord49.mix (bilinear a b) (fun site => blend ρ (c * f site + F site) (c * l site + L site)) =
      c * Chord49.mix (bilinear a b) (fun site => blend ρ (f site) (l site)) +
        Chord49.mix (bilinear a b) (fun site => blend ρ (F site) (L site)) := by
  simp only [mix_bilinear, blend]
  ring

theorem poseSum_eq (den : ℕ) (rails : List Rail) (a b ρ : ℝ) :
    poseSum den rails a b ρ = Chord49.mix (bilinear a b)
      (fun site => blend ρ (firstSum den rails site) (lastSum den rails site)) := by
  induction rails with
  | nil =>
    change (0 : ℝ) = Chord49.mix (bilinear a b) (fun _ => blend ρ 0 0)
    simp only [mix_bilinear, blend]
    ring
  | cons head tail ih =>
    have step := mix_blend_linear a b ρ ((head.weight : ℝ) / den)
      (fun site => ((head.first site : ℚ) : ℝ)) (fun site => ((head.last site : ℚ) : ℝ))
      (firstSum den tail) (lastSum den tail)
    change (head.weight : ℝ) / den * poseBill head a b ρ + poseSum den tail a b ρ = _
    rw [ih]
    exact step.symm

theorem vertex_real (base credit : ℚ) (den : ℕ) (rails : List Rail) (vertex : Fin 8)
    (funded : 1 ≤ vertexTotal base credit den rails vertex) :
    1 ≤ (base : ℝ) + (credit : ℝ) + realSum den rails (fun rail => rail.bill vertex) := by
  have cast : ((1 : ℚ) : ℝ) ≤ ((vertexTotal base credit den rails vertex : ℚ) : ℝ) :=
    Rat.cast_le.mpr funded
  unfold vertexTotal at cast
  rw [Rat.cast_add, Rat.cast_add, cast_ratSum, Rat.cast_one] at cast
  exact cast

/-- FROM THE EIGHT VERTEX TOTALS TO EVERY POSE OF THE LEAF. -/
theorem pose_total (base credit : ℚ) (den : ℕ) (rails : List Rail)
    (funded : ∀ vertex : Fin 8, 1 ≤ vertexTotal base credit den rails vertex)
    {a b ρ : ℝ} (a0 : 0 ≤ a) (a1 : a ≤ 1) (b0 : 0 ≤ b) (b1 : b ≤ 1) (r0 : 0 ≤ ρ) (r1 : ρ ≤ 1) :
    1 - ((base : ℝ) + (credit : ℝ)) ≤ poseSum den rails a b ρ := by
  have low : ∀ site : Fin 4, 1 - ((base : ℝ) + (credit : ℝ)) ≤ firstSum den rails site := by
    intro site
    fin_cases site
    · have h := vertex_real base credit den rails 0 (funded 0)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 0)
      linarith
    · have h := vertex_real base credit den rails 1 (funded 1)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 1)
      linarith
    · have h := vertex_real base credit den rails 2 (funded 2)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 2)
      linarith
    · have h := vertex_real base credit den rails 3 (funded 3)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 3)
      linarith
  have high : ∀ site : Fin 4, 1 - ((base : ℝ) + (credit : ℝ)) ≤ lastSum den rails site := by
    intro site
    fin_cases site
    · have h := vertex_real base credit den rails 4 (funded 4)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 4)
      linarith
    · have h := vertex_real base credit den rails 5 (funded 5)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 5)
      linarith
    · have h := vertex_real base credit den rails 6 (funded 6)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 6)
      linarith
    · have h := vertex_real base credit den rails 7 (funded 7)
      change 1 - ((base : ℝ) + (credit : ℝ)) ≤ realSum den rails (fun rail => rail.bill 7)
      linarith
  rw [poseSum_eq]
  exact Chord49.vertex_floor (bilinear a b) _ _ (bilinear_nonneg a0 a1 b0 b1) (bilinear_sum a b)
    (fun site => blend_ge r0 r1 (low site) (high site))

/-- The weighted lengths of the physical sections of the listed rails carry `poseSum`. -/
theorem rails_mass (den : ℕ) (rails : List Rail) (tile : USq) (a b ρ : ℝ)
    (paid : ∀ rail ∈ rails, ENNReal.ofReal (poseBill rail a b ρ) ≤
      volume (sectionSet rail.vertical tile (rail.level : ℝ) (rail.start : ℝ) (rail.stop : ℝ))) :
    ENNReal.ofReal (poseSum den rails a b ρ) ≤
      (rails.map fun rail => ENNReal.ofReal ((rail.weight : ℝ) / den) *
        volume (sectionSet rail.vertical tile (rail.level : ℝ) (rail.start : ℝ)
          (rail.stop : ℝ))).sum := by
  induction rails with
  | nil =>
    change ENNReal.ofReal 0 ≤ 0
    rw [ENNReal.ofReal_zero]
  | cons head tail ih =>
    change ENNReal.ofReal ((head.weight : ℝ) / den * poseBill head a b ρ + poseSum den tail a b ρ) ≤
      ENNReal.ofReal ((head.weight : ℝ) / den) *
          volume (sectionSet head.vertical tile (head.level : ℝ) (head.start : ℝ)
            (head.stop : ℝ)) +
        (tail.map fun rail => ENNReal.ofReal ((rail.weight : ℝ) / den) *
          volume (sectionSet rail.vertical tile (rail.level : ℝ) (rail.start : ℝ)
            (rail.stop : ℝ))).sum
    have rest := ih (fun rail mem => paid rail (List.mem_cons.mpr (Or.inr mem)))
    have own := paid head (List.mem_cons.mpr (Or.inl rfl))
    have nonneg : (0 : ℝ) ≤ (head.weight : ℝ) / den := by positivity
    refine ENNReal.ofReal_add_le.trans (add_le_add ?_ rest)
    rw [ENNReal.ofReal_mul nonneg]
    gcongr

/-- THE RAIL HALF OF A LEAF: if every listed rail passes its tests and the eight vertex totals are
at least one, then on every tile of the leaf the weighted physical sections of the listed rails
carry at least one minus the base level and the pixel credit. -/
theorem leaf_rails (leaf : Leaf) (proper : leaf.Proper) (base credit : ℚ) (den : ℕ)
    (rails : List Rail) (ok : ∀ rail ∈ rails, RailOK leaf (feeQ leaf.lo leaf.hi) rail)
    (funded : ∀ vertex : Fin 8, 1 ≤ vertexTotal base credit den rails vertex)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    ENNReal.ofReal (1 - ((base : ℝ) + (credit : ℝ))) ≤
      (rails.map fun rail => ENNReal.ofReal ((rail.weight : ℝ) / den) *
        volume (sectionSet rail.vertical tile (rail.level : ℝ) (rail.start : ℝ)
          (rail.stop : ℝ))).sum := by
  obtain ⟨⟨a0, a1⟩, ⟨b0, b1⟩, ⟨r0, r1⟩, _, _, _⟩ := position leaf proper tile turn inside
  have total := pose_total base credit den rails funded a0 a1 b0 b1 r0 r1
  exact (ENNReal.ofReal_le_ofReal total).trans
    (rails_mass den rails tile _ _ _
      (fun rail mem => rail_sound leaf proper rail (ok rail mem) tile turn inside))

#print axioms cast_ratSum
#print axioms poseSum_eq
#print axioms pose_total
#print axioms rails_mass
#print axioms leaf_rails

end SqPack.Ticket51
