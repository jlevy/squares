import Sq27.LeafNE
import Sq27.Core

/-!
Soundness of the leaf test `SqLeaf27.leafTest`: if it accepts the boxes of the poses of a family of unit
squares with disjoint interiors, and the squares lie in an axis-parallel container of side `s`, then
`H ≤ s` for `H = 5 + √2/2`.

The four corners are the four reflections of the northeast corner of the board of side `B`: the family
and the container are mapped by the board symmetry `⟨false, fx, fy⟩` and `ne_sound` is applied.
-/

namespace Sq27

open SqLeaf27 Sq26

theorem getD_map_box (bs : Array Box) (f : Box → Box) {i : ℕ} (hi : i < bs.size) :
    (bs.map f).getD i default = f (bs.getD i default) := by
  rw [Array.getD_eq_getD_getElem?, Array.getD_eq_getD_getElem?, Array.getElem?_map,
    Array.getElem?_eq_getElem hi]
  rfl

theorem inBox_flip {fx fy : Bool} {b : Box} {p : Pt} {θ : ℝ} (hb : InBox b p θ) :
    InBox (Box.flip fx fy b) ((⟨false, fx, fy⟩ : BoardSym).pt (B : ℝ) p)
      ((⟨false, fx, fy⟩ : BoardSym).ang θ) := by
  obtain ⟨hx1, hx2, hy1, hy2, ht1, ht2⟩ := hb
  have hmin : min |Real.sin ((⟨false, fx, fy⟩ : BoardSym).ang θ)|
      |Real.cos ((⟨false, fx, fy⟩ : BoardSym).ang θ)| = min |Real.sin θ| |Real.cos θ| := by
    cases fx <;> cases fy <;> simp [BoardSym.ang, negAngIf, swapAngIf, Real.sin_neg, Real.cos_neg]
  rw [InBox, hmin]
  cases fx <;> cases fy <;>
    simp only [Box.flip, BoardSym.pt, swapIf, flipXIf, flipYIf, Bool.false_eq_true, ite_false,
      ite_true] <;>
    refine ⟨?_, ?_, ?_, ?_, ht1, ht2⟩ <;> push_cast <;> linarith

/-- The corner test for one reflection. -/
theorem flipOk_sound {fx fy : Bool} {bs : Array Box} (h : flipOk fx fy bs = true)
    (P : ℕ → Pt) (Θ : ℕ → ℝ)
    (hbox : ∀ i, i < bs.size → InBox (bs.getD i default) (P i) (Θ i))
    (hdisj : ∀ i j, i < bs.size → j < bs.size → i ≠ j →
      Disjoint (openSquare (P i) (Θ i)) (openSquare (P j) (Θ j)))
    {t : Pt} {L : ℝ} (hL : 5 ≤ L)
    (hin : ∀ i, i < bs.size → unitSquare (P i) (Θ i) ⊆ boardAt t L) :
    5 + Real.sqrt 2 / 2 ≤ L := by
  let hs : BoardSym := ⟨false, fx, fy⟩
  let g := hs.motion (B : ℝ)
  simp only [flipOk] at h
  have hsize : (bs.map (Box.flip fx fy)).size = bs.size := Array.size_map
  refine ne_sound h (fun i => g.f (P i)) (fun i => g.τ (Θ i)) ?_ ?_ (t := hs.pt ((B : ℝ) - L) t) hL ?_
  · intro i hi
    rw [hsize] at hi
    rw [getD_map_box bs _ hi]
    exact inBox_flip (hbox i hi)
  · intro i j hi hj hij
    rw [hsize] at hi hj
    exact g.disjoint_openSquare (hdisj i j hi hj hij)
  · intro i hi
    rw [hsize] at hi
    exact g.unitSquare_subset (R := boardAt t L) (R' := boardAt (hs.pt ((B : ℝ) - L) t) L)
      (fun p hp => hs.pt_mem_boardAt (B : ℝ) hp) (hin i hi)

theorem H_gt : (57 / 10 : ℝ) < H := by
  unfold H
  have h2 : (14 / 10 : ℝ) < Real.sqrt 2 := by
    apply Real.lt_sqrt_of_sq_lt; norm_num
  linarith

/-- **The leaf test is sound.**  Squares in the boxes accepted by `leafTest`, with disjoint interiors,
inside the axis-parallel square container of side `s` with corner `t`: `H ≤ s`. -/
theorem leafTest_sound {bs : Array Box} (h : leafTest bs = true)
    (P : ℕ → Pt) (Θ : ℕ → ℝ)
    (hbox : ∀ i, i < bs.size → InBox (bs.getD i default) (P i) (Θ i))
    (hdisj : ∀ i j, i < bs.size → j < bs.size → i ≠ j →
      Disjoint (openSquare (P i) (Θ i)) (openSquare (P j) (Θ j)))
    {t : Pt} {s : ℝ} (hin : ∀ i, i < bs.size → unitSquare (P i) (Θ i) ⊆ boardAt t s) :
    H ≤ s := by
  -- enlarge the container to side `max s 5.7`
  have hL5 : (5 : ℝ) ≤ max s (57 / 10) := le_trans (by norm_num) (le_max_right _ _)
  have hin' : ∀ i, i < bs.size → unitSquare (P i) (Θ i) ⊆ boardAt t (max s (57 / 10)) := by
    intro i hi q hq
    obtain ⟨h1, h2, h3, h4⟩ := hin i hi hq
    have := le_max_left s (57 / 10)
    exact ⟨h1, by linarith, h3, by linarith⟩
  have key : 5 + Real.sqrt 2 / 2 ≤ max s (57 / 10) := by
    simp only [leafTest, Bool.or_eq_true] at h
    rcases h with ((h | h) | h) | h <;>
      exact flipOk_sound h P Θ hbox hdisj hL5 hin'
  have hH : H ≤ max s (57 / 10) := key
  rcases le_total s (57 / 10) with hle | hle
  · rw [max_eq_right hle] at hH
    exact absurd hH (not_le.2 H_gt)
  · rw [max_eq_left hle] at hH
    exact hH

end Sq27
