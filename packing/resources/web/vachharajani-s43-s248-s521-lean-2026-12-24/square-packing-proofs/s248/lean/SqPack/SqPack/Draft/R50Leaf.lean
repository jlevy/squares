import SqPack.Draft.R49Chord

open MeasureTheory Set

noncomputable section

namespace SqPack.Leaf50

def support (tile : USq) (along across : ℝ) : Prop :=
  |along * Real.cos tile.angle + across * Real.sin tile.angle| +
    |across * Real.cos tile.angle - along * Real.sin tile.angle| ≤ 1 / 2

def normSq (along across : ℝ) : ℝ := along ^ 2 + across ^ 2

theorem inner_frame (tile : USq) (point : Plane) (along across : ℝ)
    (pos : 0 < normSq along across)
    (first : |along * (point 0 - tile.x) + across * (point 1 - tile.y)| ≤ normSq along across)
    (second : |along * (point 1 - tile.y) - across * (point 0 - tile.x)| ≤ normSq along across) :
    point ∈ Chord49.innerSquare tile along across := by
  refine ⟨(along * (point 0 - tile.x) + across * (point 1 - tile.y)) / normSq along across,
    (along * (point 1 - tile.y) - across * (point 0 - tile.x)) / normSq along across, ?_, ?_, ?_, ?_⟩
  · rwa [abs_div, abs_of_pos pos, div_le_one pos]
  · rwa [abs_div, abs_of_pos pos, div_le_one pos]
  · field_simp [ne_of_gt pos]; unfold normSq; ring
  · field_simp [ne_of_gt pos]; unfold normSq; ring

def railPoint (vertical : Bool) (level cursor : ℝ) : Plane :=
  if vertical then ![level, cursor] else ![cursor, level]

def tangent (vertical : Bool) (tile : USq) : ℝ := if vertical then tile.y else tile.x

def offset (vertical : Bool) (tile : USq) (level : ℝ) : ℝ :=
  if vertical then tile.x - level else level - tile.y

def lower (start center off along across : ℝ) : Fin 3 → ℝ :=
  ![start, center + (-normSq along across - across * off) / along,
    center + (-normSq along across + along * off) / across]

def upper (stop center off along across : ℝ) : Fin 3 → ℝ :=
  ![stop, center + (normSq along across - across * off) / along,
    center + (normSq along across + along * off) / across]

theorem chord_strips {start stop center off along across cursor : ℝ}
    (east : 0 < along) (north : 0 < across)
    (left : Chord49.greatest (lower start center off along across) ≤ cursor)
    (right : cursor < Chord49.least (upper stop center off along across)) :
    cursor ∈ Ico start stop ∧
    |along * (cursor - center) + across * off| ≤ normSq along across ∧
    |across * (cursor - center) - along * off| ≤ normSq along across := by
  change max start (max _ _) ≤ cursor at left
  change cursor < min stop (min _ _) at right
  obtain ⟨start_le, left₁, left₂⟩ := (max_le_iff.mp left).imp_right max_le_iff.mp
  obtain ⟨stop_lt, right₁, right₂⟩ := (lt_min_iff.mp right).imp_right lt_min_iff.mp
  have bounds {coeff lo hi : ℝ} (positive : 0 < coeff)
      (fromLeft : center + lo / coeff ≤ cursor) (toRight : cursor < center + hi / coeff) :
      lo ≤ (cursor - center) * coeff ∧ (cursor - center) * coeff ≤ hi :=
    ⟨(div_le_iff₀ positive).mp (by linarith), (le_div_iff₀ positive).mp (by linarith)⟩
  obtain ⟨firstLo, firstHi⟩ := bounds east left₁ right₁
  obtain ⟨secondLo, secondHi⟩ := bounds north left₂ right₂
  exact ⟨⟨start_le, stop_lt⟩, abs_le.mpr ⟨by linarith, by linarith⟩,
    abs_le.mpr ⟨by linarith, by linarith⟩⟩

def sectionSet (vertical : Bool) (tile : USq) (level start stop : ℝ) : Set ℝ :=
  {cursor | railPoint vertical level cursor ∈ tile.closedSet} ∩ Ico start stop

theorem chord_length (vertical : Bool) (tile : USq) (level start stop along across : ℝ)
    (east : 0 < along) (north : 0 < across) (inside : support tile along across) :
    ENNReal.ofReal (Chord49.least (upper stop (tangent vertical tile) (offset vertical tile level) along across) -
      Chord49.greatest (lower start (tangent vertical tile) (offset vertical tile level) along across)) ≤
      volume (sectionSet vertical tile level start stop) := by
  rw [← Real.volume_Ico]
  apply measure_mono
  intro cursor slice
  obtain ⟨segment, first, second⟩ := chord_strips east north slice.1 slice.2
  refine ⟨Chord49.inner_subset tile along across inside ?_, segment⟩
  apply inner_frame tile _ along across (by unfold normSq; positivity)
  · cases vertical with
    | false => simpa [railPoint, tangent, offset] using first
    | true =>
      simpa [railPoint, tangent, offset, sub_eq_add_neg, mul_sub, mul_add, add_comm, add_left_comm,
        add_assoc] using second
  · cases vertical with
    | false => simpa [railPoint, tangent, offset, abs_sub_comm] using second
    | true =>
      simpa [railPoint, tangent, offset, mul_sub, sub_eq_add_neg, mul_add, add_comm, add_left_comm,
        add_assoc] using first

theorem signed_rail {count : ℕ} (vertical : Bool) (tile : USq) (level start stop along across : ℝ)
    (east : 0 < along) (north : 0 < across) (inside : support tile along across)
    (weights floors : Fin count → ℝ) (high low : Fin 3 → Fin count → ℝ)
    (positive : ∀ site, 0 ≤ weights site)
    (vertex : ∀ top bottom site, floors site ≤ high top site - low bottom site)
    (atTop : ∀ face, Chord49.mix weights (high face) ≤
      upper stop (tangent vertical tile) (offset vertical tile level) along across face)
    (atBottom : ∀ face, lower start (tangent vertical tile) (offset vertical tile level) along across face ≤
      Chord49.mix weights (low face)) {multiplier : ℝ} (zero : 0 ≤ multiplier) (one : multiplier ≤ 1) :
    ENNReal.ofReal (multiplier * Chord49.mix weights floors) ≤
      volume (sectionSet vertical tile level start stop) := by
  have signed := Chord49.signed_chord weights floors high low _ _ positive vertex atTop atBottom zero one
  have paid := chord_length vertical tile level start stop along across east north inside
  rcases le_total 0 (Chord49.least (upper stop (tangent vertical tile) (offset vertical tile level) along across) -
      Chord49.greatest (lower start (tangent vertical tile) (offset vertical tile level) along across)) with nonneg | nonpos
  · rw [max_eq_right nonneg] at signed
    exact (ENNReal.ofReal_le_ofReal signed).trans paid
  · rw [max_eq_left nonpos] at signed
    rw [ENNReal.ofReal_of_nonpos signed]
    exact bot_le

#print axioms inner_frame
#print axioms chord_strips
#print axioms chord_length
#print axioms signed_rail

end SqPack.Leaf50
