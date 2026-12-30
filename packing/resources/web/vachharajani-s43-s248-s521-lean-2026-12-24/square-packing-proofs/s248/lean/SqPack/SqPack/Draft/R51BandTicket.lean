import SqPack.Draft.R51CommonStack
import SqPack.Draft.R51Slab

open MeasureTheory Set

noncomputable section

namespace SqPack.Common51

open Chord49 Leaf50 Ticket51

structure Panel where
  low : ℚ
  high : ℚ
  left0 : Fin 4 → ℚ
  right0 : Fin 4 → ℚ
  left1 : Fin 4 → ℚ
  right1 : Fin 4 → ℚ

def Panel.cost (panel : Panel) (site : Fin 4) : ℚ :=
  (panel.high-panel.low)*(panel.right0 site-panel.left0 site+(panel.right1 site-panel.left1 site))/2

def cornerOK (leaf : Leaf) (frame : Frame) (east north : ℕ) (site : Fin 4) (xx yy : ℚ) : Prop :=
  (east : ℚ) ≤ xx ∧ xx ≤ east+1 ∧ (north : ℚ) ≤ yy ∧ yy ≤ north+1 ∧
    |frame.along*(xx-leaf.cornerX site)+frame.across*(yy-leaf.cornerY site)| ≤ frame.along^2+frame.across^2 ∧
    |frame.along*(yy-leaf.cornerY site)+(-frame.across)*(xx-leaf.cornerX site)| ≤ frame.along^2+frame.across^2

instance (leaf : Leaf) (frame : Frame) (east north : ℕ) (site : Fin 4) (xx yy : ℚ) :
    Decidable (cornerOK leaf frame east north site xx yy) := by unfold cornerOK; infer_instance

theorem corner_cast {leaf : Leaf} {frame : Frame} {east north : ℕ} {site : Fin 4} {xx yy : ℚ}
    (ok : cornerOK leaf frame east north site xx yy) : Ready east north frame.along frame.across
      (leaf.cornerX site) (leaf.cornerY site) xx yy := by
  rcases ok with ⟨left,right,low,high,first,last⟩
  unfold Ready normSq
  exact ⟨⟨by exact_mod_cast left, by exact_mod_cast right⟩,
    ⟨by exact_mod_cast low, by exact_mod_cast high⟩, by exact_mod_cast first, by exact_mod_cast last⟩

def Panel.OK (panel : Panel) (leaf : Leaf) (frame : Frame) (east north : ℕ) (starts : Fin 4 → ℚ) : Prop :=
  panel.low < panel.high ∧ ∀ site,
    cornerOK leaf frame east north site (panel.left0 site) (starts site + panel.low) ∧
    cornerOK leaf frame east north site (panel.right0 site) (starts site + panel.low) ∧
    cornerOK leaf frame east north site (panel.left1 site) (starts site + panel.high) ∧
    cornerOK leaf frame east north site (panel.right1 site) (starts site + panel.high)

instance (panel : Panel) (leaf : Leaf) (frame : Frame) (east north : ℕ) (starts : Fin 4 → ℚ) :
    Decidable (panel.OK leaf frame east north starts) := by unfold Panel.OK; infer_instance

def location (leaf : Leaf) (tile : USq) := bilinear (alpha leaf tile) (beta leaf tile)

theorem panel_sound (leaf : Leaf) (proper : leaf.Proper) (frame : Frame) (frameOK : FrameOK leaf frame)
    (east north : ℕ) (starts : Fin 4 → ℚ) (panel : Panel) (ok : panel.OK leaf frame east north starts)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    ENNReal.ofReal (mix (location leaf tile) (fun site => (panel.cost site : ℝ))) ≤ volume (layer tile east north
      (mix (location leaf tile) (fun site => (starts site : ℝ)) + panel.low)
      (mix (location leaf tile) (fun site => (starts site : ℝ)) + panel.high)) := by
  let weights := location leaf tile
  let shift := fun site : Fin 4 => (starts site : ℝ)
  let bottom := fun site : Fin 4 => shift site + (panel.low : ℝ)
  let height := (panel.high : ℝ) - (panel.low : ℝ)
  obtain ⟨⟨a0,a1⟩,⟨b0,b1⟩,_,hx,hy,_⟩ := position leaf proper tile turn inside
  have unit : ∑ site, weights site = 1 := bilinear_sum _ _
  have positive : ∀ site, 0 ≤ weights site := bilinear_nonneg a0 a1 b0 b1
  have xeq := (mix_cornerX leaf (alpha leaf tile) (beta leaf tile)).trans hx
  have yeq := (mix_cornerY leaf (alpha leaf tile) (beta leaf tile)).trans hy
  have alongPos : (0 : ℝ) < (frame.along : ℝ) := by exact_mod_cast frameOK.1
  have normPos : 0 < normSq (frame.along : ℝ) (frame.across : ℝ) := by unfold normSq; positivity
  have support := frame_support leaf proper frame frameOK tile turn inside
  have angle := angle_pos leaf proper tile turn inside
  have gap : 0 < height := sub_pos.mpr (Rat.cast_lt.mpr ok.1)
  have top (site) : bottom site + height = (starts site : ℝ) + (panel.high : ℝ) := by dsimp [bottom,shift,height]; ring
  have mass := moving_slab tile east north _ _ normPos support weights _ _ bottom unit positive xeq yeq height gap
    (fun site => (panel.left0 site : ℝ)) (fun site => (panel.right0 site : ℝ))
    (fun site => (panel.left1 site : ℝ)) (fun site => (panel.right1 site : ℝ))
    (fun site => by simpa only [bottom,shift,Rat.cast_add] using corner_cast (ok.2 site).1)
    (fun site => by simpa only [bottom,shift,Rat.cast_add] using corner_cast (ok.2 site).2.1)
    (fun site => by rw [top]; simpa only [Rat.cast_add] using corner_cast (ok.2 site).2.2.1)
    (fun site => by rw [top]; simpa only [Rat.cast_add] using corner_cast (ok.2 site).2.2.2)
    angle.1 angle.2
  have move : mix weights bottom = mix weights shift + (panel.low : ℝ) := by
    simp only [bottom, mix, mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, unit, one_mul]
  rw [move, show mix weights shift + (panel.low : ℝ) + height = mix weights shift + (panel.high : ℝ) by dsimp [height]; ring] at mass
  simpa only [Panel.cost,Rat.cast_div,Rat.cast_mul,Rat.cast_sub,Rat.cast_add,Rat.cast_ofNat,height,weights,shift] using mass

theorem pixel_sound {count : ℕ} (leaf : Leaf) (proper : leaf.Proper) (frame : Frame) (frameOK : FrameOK leaf frame)
    (east north : ℕ) (starts : Fin 4 → ℚ) (panels : Fin count → Panel)
    (ok : ∀ idx, (panels idx).OK leaf frame east north starts)
    (ordered : ∀ first last, first < last → (panels first).high ≤ (panels last).low)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    ENNReal.ofReal (mix (location leaf tile) (fun site => ((∑ idx, (panels idx).cost site : ℚ) : ℝ))) ≤
      volume (tile.closedSet ∩ Board49.cellAt east north) := by
  simp only [Rat.cast_sum]
  exact moving_stack tile east north (location leaf tile) _ (fun idx => ((panels idx).low : ℝ))
    (fun idx => ((panels idx).high : ℝ)) _ (fun first last before => Rat.cast_le.mpr (ordered first last before))
    (fun idx => panel_sound leaf proper frame frameOK east north starts (panels idx) (ok idx) tile turn inside)

#print axioms panel_sound
#print axioms pixel_sound

end SqPack.Common51
