module

public import SquarePacking.Geometry.GapPersistence

/-! # The linear local orientation estimate

A convergent sequence supplies a fixed contact chain for each pair of limiting
tiles. Its strip lengths give a finite linear constant along that sequence.
Applying this to counterexamples with increasing constants gives the uniform
estimate at the draft's radii four and ten.
-/

@[expose] public section
noncomputable section

open Filter Set
open scoped ENNReal Topology

namespace SquarePacking

private theorem center_in_five {q : UnitSquare} {p : Point}
    (h : (disk p 4 ∩ q.closedTile).Nonempty) : q.center ∈ disk p 5 := by
  obtain ⟨x, hx, hxq⟩ := h
  simpa only [show (4 : ℝ) + 1 = 5 by norm_num] using
    mem_disk_comm.mp (q.disk_subset_center_disk hxq 4 (mem_disk_comm.mp hx))

private theorem DiskPackingLimit.eventually_centers_inside {ι : ℕ → Type*}
    {tile : ∀ j, ι j → UnitSquare} {p : Point} (L : DiskPackingLimit tile p 10) (a : Fin L.count) :
    ∀ᶠ j in atTop, (tile (L.subseq j) (L.label j a)).center ∈ disk p 5 →
      (L.limitTile a).center ∈ disk p 10 := by
  by_cases hi : (L.limitTile a).center ∈ disk p 10
  · exact Eventually.of_forall fun _ _ => hi
  let c := Complex.equivRealProdCLM.symm
  have hdist : Tendsto (fun j => dist (c (tile (L.subseq j) (L.label j a)).center) (c p)) atTop
      (𝓝 (dist (c (L.limitTile a).center) (c p))) :=
    (c.continuous.continuousAt.tendsto.comp (L.converges a).fst_nhds).dist tendsto_const_nhds
  have hgt : 5 < dist (c (L.limitTile a).center) (c p) :=
    lt_of_lt_of_le (by norm_num : (5 : ℝ) < 10) (not_lt.mp hi)
  filter_upwards [hdist.eventually (lt_mem_nhds hgt)] with j hj hx
  exact (hj.not_gt hx).elim

/-- One convergent sequence of finite patches has one finite constant for all
pairs of retained tiles whose centers are in the radius-five disk. -/
private theorem DiskPackingLimit.eventually_linear {ι : ℕ → Type*}
    {tile : ∀ j, ι j → UnitSquare} {p : Point} (L : DiskPackingLimit tile p 10)
    (hd : ∀ j, Pairwise fun i k => Disjoint (tile j i).openTile (tile j k).openTile) :
    ∃ K : ℝ, ∀ᶠ j in atTop, ∀ a b : Fin L.count,
      (tile (L.subseq j) (L.label j a)).center ∈ disk p 5 →
      (tile (L.subseq j) (L.label j b)).center ∈ disk p 5 →
      orientationDist (tile (L.subseq j) (L.label j a)).angle
        (tile (L.subseq j) (L.label j b)).angle ≤
        K * (localWaste (⋃ i, (tile (L.subseq j) i).closedTile)ᶜ 10 p).toReal := by
  classical
  let q (j : ℕ) (i : Fin L.count) := tile (L.subseq j) (L.label j i)
  let w (j : ℕ) := localWaste (⋃ i, (tile (L.subseq j) i).closedTile)ᶜ 10 p
  have hvol (j : ℕ) : MeasureTheory.volume (disk p 10 \ ⋃ i, (q j i).closedTile) = w j :=
    congrArg MeasureTheory.volume (L.uncovered_eq j)
  have hchain {a b : Fin L.count}
      (chain : Relation.ReflTransGen (fun i k => SharesSegment (disk p 10)
        (L.limitTile i) (L.limitTile k)) a b) :
      ∃ C : ℝ, ∀ᶠ j in atTop, orientationDist (q j a).angle (q j b).angle ≤ C * (w j).toReal := by
    induction chain with
    | refl => exact ⟨0, Eventually.of_forall fun j => by simp [orientationDist]⟩
    | @tail i k _ hs ih =>
      rcases eq_or_ne i k with rfl | hik
      · exact ih
      obtain ⟨C, hC⟩ := ih
      obtain ⟨ℓ, _, hgap⟩ := hs.eventually_facingGap (isOpen_disk p 10) hik L.converges
        (fun j _ _ hne => hd (L.subseq j) ((L.label j).injective.ne hne))
      refine ⟨C + 2 / ℓ ^ 2, ?_⟩
      filter_upwards [hC, hgap] with j hj hG
      obtain ⟨G, hlen⟩ := hG
      have hstep := G.orientationDist_le (hvol j ▸ localWaste_ne_top _ _ _)
      rw [hlen, hvol] at hstep
      rw [add_mul]
      exact (orientationDist_triangle _ (q j i).angle _).trans (add_le_add hj hstep)
  have hpair (a b : Fin L.count) : ∃ C : ℝ, ∀ᶠ j in atTop,
      (q j a).center ∈ disk p 5 → (q j b).center ∈ disk p 5 →
      orientationDist (q j a).angle (q j b).angle ≤ C * (w j).toReal := by
    by_cases h : (L.limitTile a).center ∈ disk p 10 ∧ (L.limitTile b).center ∈ disk p 10
    · obtain ⟨C, hC⟩ := hchain (contact_chain_of_disk_cover L.limitTile p (by norm_num) L.covers
        ⟨_, h.1, (L.limitTile a).center_mem_openTile⟩ ⟨_, h.2, (L.limitTile b).center_mem_openTile⟩)
      exact ⟨C, hC.mono fun _ hj _ _ => hj⟩
    · refine ⟨0, ?_⟩
      filter_upwards [L.eventually_centers_inside a, L.eventually_centers_inside b]
        with j ha hb hqa hqb
      exact (h ⟨ha hqa, hb hqb⟩).elim
  choose C hC using hpair
  obtain ⟨K, hK⟩ := (finite_range (fun z : Fin L.count × Fin L.count => C z.1 z.2)).bddAbove
  refine ⟨K, eventually_all.mpr fun a => eventually_all.mpr fun b => ?_⟩
  filter_upwards [hC a b] with j hj ha hb
  exact (hj ha hb).trans (mul_le_mul_of_nonneg_right (hK ⟨(a, b), rfl⟩) ENNReal.toReal_nonneg)

universe u

/-- The linear local orientation estimate in §2. The same positive constant
works for all centers, all plane packings, and every pair of closed tiles
meeting the radius-four disk. Waste is measured in the radius-ten disk. -/
theorem exists_orientationDist_le_localWaste :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ (p : Point) (a b : ι), (disk p 4 ∩ (tile a).closedTile).Nonempty →
        (disk p 4 ∩ (tile b).closedTile).Nonempty →
        orientationDist (tile a).angle (tile b).angle ≤
          C * (localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p).toReal := by
  classical
  by_contra! hn
  choose ι tile hd p a b ha hb hfar using fun j : ℕ => hn ((j : ℝ) + 1) (by positivity)
  let patch (j : ℕ) (i : ι j) := (tile j i).translate (-(p j))
  have hdisj (j : ℕ) : Pairwise fun i k => Disjoint (patch j i).openTile (patch j k).openTile := by
    intro i k hne
    exact disjoint_left.mpr fun _ hi hk => disjoint_left.mp (hd j hne)
      ((UnitSquare.mem_openTile_translate ..).mp hi) ((UnitSquare.mem_openTile_translate ..).mp hk)
  let w (j : ℕ) := localWaste (⋃ i, (patch j i).closedTile)ᶜ 10 0
  have hw (j : ℕ) : w j = localWaste (⋃ i, (tile j i).closedTile)ᶜ 10 (p j) := by
    simpa only [add_neg_cancel] using localWaste_translate_tiles (tile j) 10 (p j) (-(p j))
  have hzero : Tendsto w atTop (𝓝 0) := by
    apply tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds
      (h := fun j : ℕ => ENNReal.ofReal ((Real.pi / 4) * (1 / ((j : ℝ) + 1)))) ?_
      (fun _ => zero_le) ?_
    · simpa using ENNReal.tendsto_ofReal
        ((tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).const_mul (Real.pi / 4))
    · intro j
      rw [← ENNReal.ofReal_toReal (show w j ≠ ∞ from localWaste_ne_top _ _ _)]
      apply ENNReal.ofReal_le_ofReal
      rw [hw, ← div_eq_mul_one_div, le_div_iff₀ (by positivity)]
      linarith [hfar j, orientationDist_le_pi_div_four (tile j (a j)).angle (tile j (b j)).angle]
  obtain ⟨L⟩ := exists_diskPackingLimit patch hdisj 0 10 hzero
  obtain ⟨K, hK⟩ := L.eventually_linear hdisj
  obtain ⟨N, hN⟩ := exists_nat_gt K
  obtain ⟨j, hj, hlarge⟩ := (hK.and (L.increasing.tendsto_atTop.eventually
    (eventually_ge_atTop N))).exists
  let n := L.subseq j
  have hcenter (i : ι n) (hi : (disk (p n) 4 ∩ (tile n i).closedTile).Nonempty) :
      (patch n i).center ∈ disk 0 5 := by
    simpa only [patch, UnitSquare.translate, add_neg_cancel] using
      (mem_disk_add (p n) (-(p n)) (tile n i).center 5).mpr (center_in_five hi)
  have ha' := hcenter (a n) (ha n)
  have hb' := hcenter (b n) (hb n)
  obtain ⟨i, hi⟩ := (L.label_range j (a n)).mpr (disk_mono _ (by norm_num) ha')
  obtain ⟨k, hk⟩ := (L.label_range j (b n)).mpr (disk_mono _ (by norm_num) hb')
  have hclose := hj i k (hi ▸ ha') (hk ▸ hb')
  change orientationDist (patch n (L.label j i)).angle (patch n (L.label j k)).angle ≤
    K * (w n).toReal at hclose
  rw [hi, hk, hw] at hclose
  have hNn : (N : ℝ) ≤ n := by exact_mod_cast hlarge
  have hcoef : K ≤ (n : ℝ) + 1 := by linarith
  exact (hfar n).not_ge (hclose.trans (mul_le_mul_of_nonneg_right hcoef ENNReal.toReal_nonneg))

/-- For every angular tolerance the linear estimate supplies a positive
waste threshold, uniform over all packings and centers. -/
theorem exists_localWaste_threshold {ε : ℝ} (hε : 0 < ε) :
    ∃ η : ℝ, 0 < η ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ (p : Point) (a b : ι), (disk p 4 ∩ (tile a).closedTile).Nonempty →
        (disk p 4 ∩ (tile b).closedTile).Nonempty →
        localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p < ENNReal.ofReal η →
        orientationDist (tile a).angle (tile b).angle < ε := by
  obtain ⟨C, hC, h⟩ := exists_orientationDist_le_localWaste.{u}
  refine ⟨ε / C, div_pos hε hC, fun ι tile hd p a b ha hb hw => ?_⟩
  have hw' := (ENNReal.toReal_lt_toReal (localWaste_ne_top _ _ _) ENNReal.ofReal_ne_top).mpr hw
  rw [ENNReal.toReal_ofReal (div_pos hε hC).le, lt_div_iff₀ hC] at hw'
  exact (h ι tile hd p a b ha hb).trans_lt (by simpa only [mul_comm C] using hw')

end SquarePacking
