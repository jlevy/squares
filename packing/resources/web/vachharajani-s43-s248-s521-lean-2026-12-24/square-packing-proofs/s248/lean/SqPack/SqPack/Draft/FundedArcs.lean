import SqPack.Draft.ConcaveLayerSlab

noncomputable section

namespace SqPack.Funded

def circC (param : ℝ) := (1-param^2)/(1+param^2)
def circS (param : ℝ) := 2*param/(1+param^2)

theorem halfAngle {cosine sine : ℝ} (unit : cosine^2+sine^2=1) (hc : 0 < cosine) (hs : 0 < sine) :
    ∃ param ∈ Set.Ioo (0 : ℝ) 1, cosine=circC param ∧ sine=circS param := by
  have den : 0 < 1+cosine := by linarith
  have small : sine ≤ 1 := by nlinarith [sq_nonneg cosine]
  refine ⟨sine/(1+cosine),⟨div_pos hs den, (div_lt_one den).mpr (by linarith)⟩,?_,?_⟩
  · unfold circC; field_simp [den.ne']; nlinarith [unit, congrArg (fun term : ℝ => cosine*term) unit]
  · unfold circS; field_simp [den.ne']; nlinarith [congrArg (fun term : ℝ => sine*term) unit]

theorem circle_unit (param : ℝ) : circC param^2+circS param^2=1 := by
  have den : 0 < 1+param^2 := by positivity
  unfold circC circS; field_simp; ring

theorem cross_mul (low high : ℝ) :
    (circC low*circS high-circS low*circC high)*((1+low^2)*(1+high^2)) = 2*(high-low)*(1+low*high) := by
  have posL : 0 < 1+low^2 := by positivity
  have posH : 0 < 1+high^2 := by positivity
  unfold circC circS; field_simp; ring

theorem dot_mul (low high : ℝ) :
    (1+(circC low*circC high+circS low*circS high))*((1+low^2)*(1+high^2)) = 2*(1+low*high)^2 := by
  have posL : 0 < 1+low^2 := by positivity
  have posH : 0 < 1+high^2 := by positivity
  unfold circC circS; field_simp; ring

def arcCost (low high : ℝ) := 1+((high-low)/(1+low*high))^2/2

theorem arcCost_safe {low high : ℝ} (lo : 0 ≤ low) (hi : 0 ≤ high) :
    2 ≤ arcCost low high^2*(1+(circC low*circC high+circS low*circS high)) := by
  have den : 0 < 1+low*high := by positivity
  have prod : 0 < (1+low^2)*(1+high^2) := by positivity
  apply (mul_le_mul_iff_left₀ prod).mp
  rw [mul_assoc, dot_mul]
  unfold arcCost
  field_simp
  nlinarith [sq_nonneg ((high-low)^2)]

def paramArc (low high : ℝ) (lo : 0 < low) (ordered : low < high) (hi : high < 1) : Arc where
  cA := circC low
  sA := circS low
  cB := circC high
  sB := circS high
  K := arcCost low high
  unitA := circle_unit low
  unitB := circle_unit high
  cA_pos := div_pos (by nlinarith [mul_pos (sub_pos.mpr (ordered.trans hi)) (show 0 < 1+low by linarith)]) (by positivity)
  cB_pos := div_pos (by nlinarith [mul_pos (sub_pos.mpr hi) (show 0 < 1+high by linarith)]) (by positivity)
  sA_pos := div_pos (by positivity) (by positivity)
  sB_pos := div_pos (by linarith) (by positivity)
  cross := by
    have val := cross_mul low high
    exact pos_of_mul_pos_left (val ▸ (mul_pos (mul_pos (by norm_num) (sub_pos.mpr ordered))
      (by nlinarith [mul_pos lo (lo.trans ordered)]))) (by positivity)
  one_le_K := by unfold arcCost; linarith [sq_nonneg ((high-low)/(1+low*high))]
  K_sq := arcCost_safe lo.le (lo.trans ordered).le

theorem paramArc_holds {low high param : ℝ} (lo : 0 < low) (ordered : low < high) (hi : high < 1)
    (inside : param ∈ Set.Icc low high) (tile : USq)
    (cosine : Real.cos tile.angle=circC param) (sine : Real.sin tile.angle=circS param) :
    (paramArc low high lo ordered hi).Holds tile := by
  have pos := lo.trans_le inside.1
  have small := inside.2.trans_lt hi
  have cross {first last : ℝ} (one : 0 ≤ first) (two : first ≤ last) :
      0 ≤ circC first*circS last-circS first*circC last := by
    have hl := one.trans two
    apply nonneg_of_mul_nonneg_left (b := (1+first^2)*(1+last^2)) _ (by positivity)
    rw [cross_mul]; positivity [sub_nonneg.mpr two]
  refine ⟨cosine ▸ div_pos (by nlinarith [mul_pos (sub_pos.mpr small) (show 0 < 1+param by linarith)]) (by positivity),
    sine ▸ div_pos (by positivity) (by positivity), ?_, ?_⟩
  · rw [cosine,sine]; exact cross lo.le inside.1
  · rw [cosine,sine]; exact cross pos.le inside.2

#print axioms halfAngle
#print axioms paramArc_holds

end SqPack.Funded
