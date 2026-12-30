import SqPack.Draft.R50Leaf

open MeasureTheory Set

noncomputable section

namespace SqPack.Leaf50

theorem unit_support (tile : USq) : support tile (Real.cos tile.angle/2) (Real.sin tile.angle/2) := by
  unfold support
  rw [show Real.cos tile.angle/2*Real.cos tile.angle + Real.sin tile.angle/2*Real.sin tile.angle = 1/2 by
    nlinarith only [Real.sin_sq_add_cos_sq tile.angle],
    show Real.sin tile.angle/2*Real.cos tile.angle - Real.cos tile.angle/2*Real.sin tile.angle = 0 by ring]
  norm_num

theorem mix_line {count : ℕ} (weights center off : Fin count → ℝ) (normalized : ∑ site, weights site = 1)
    (along across bias : ℝ) :
    Chord49.mix weights (fun site => along*center site + across*off site + bias) =
      along*Chord49.mix weights center + across*Chord49.mix weights off + bias := by
  unfold Chord49.mix
  calc
    _ = ∑ site, (along*(weights site*center site) + across*(weights site*off site) + weights site*bias) := by
      apply Finset.sum_congr rfl; intro site _; ring
    _ = _ := by rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum,
      ← Finset.mul_sum, ← Finset.sum_mul, normalized, one_mul]

def faces (bound side center off along across : ℝ) : Fin 3 → ℝ :=
  ![bound, center + (side - across*off)/along, center + (side + along*off)/across]

theorem mix_faces {count : ℕ} (weights center off : Fin count → ℝ) (normalized : ∑ site, weights site = 1)
    (bound side along across : ℝ) (face : Fin 3) :
    Chord49.mix weights (fun site => faces bound side (center site) (off site) along across face) =
      faces bound side (Chord49.mix weights center) (Chord49.mix weights off) along across face := by
  fin_cases face
  · change (∑ site, weights site * bound) = bound
    rw [← Finset.sum_mul, normalized, one_mul]
  · convert mix_line weights center off normalized 1 (-across/along) (side/along) using 1
    · apply congrArg (Chord49.mix weights); funext site
      change _ + (_ - _*_)/_ = _; ring
    · change _ + (_ - _*_)/_ = _; ring
  · convert mix_line weights center off normalized 1 (along/across) (side/across) using 1
    · apply congrArg (Chord49.mix weights); funext site
      change _ + (_ + _*_)/_ = _; ring
    · change _ + (_ + _*_)/_ = _; ring

theorem vertex_rail {count : ℕ} (vertical : Bool) (tile : USq) (level start stop along across : ℝ)
    (east : 0 < along) (north : 0 < across) (inside : support tile along across)
    (weights floors center off : Fin count → ℝ) (positive : ∀ site, 0 ≤ weights site)
    (normalized : ∑ site, weights site = 1) (centerEq : Chord49.mix weights center = tangent vertical tile)
    (offEq : Chord49.mix weights off = offset vertical tile level)
    (vertex : ∀ top bottom site, floors site ≤ upper stop (center site) (off site) along across top -
      lower start (center site) (off site) along across bottom)
    {multiplier : ℝ} (zero : 0 ≤ multiplier) (one : multiplier ≤ 1) :
    ENNReal.ofReal (multiplier * Chord49.mix weights floors) ≤ volume (sectionSet vertical tile level start stop) := by
  apply signed_rail vertical tile level start stop along across east north inside weights floors _ _ positive vertex _ _ zero one
  · intro face
    simpa only [centerEq, offEq, faces, upper] using
      (mix_faces weights center off normalized stop (normSq along across) along across face).le
  · intro face
    simpa only [centerEq, offEq, faces, lower] using
      (mix_faces weights center off normalized start (-normSq along across) along across face).symm.le

#print axioms unit_support
#print axioms mix_faces
#print axioms vertex_rail

end SqPack.Leaf50
