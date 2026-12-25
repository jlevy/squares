import SqPack.Basic

/-!
# The area bound and the squares `n = k²`

* `USq.volume_openSet`   : the interior of a unit square has Lebesgue measure 1, whatever its angle;
* `Packable.card_le_sq`  : `n` unit squares packed in `[0, L]²` force `n ≤ L²` (the area bound);
* `packable_grid`        : the grid packs any `n ≤ k²` unit squares in `[0, k]²`;
* `isOptimal_sq`         : `s(k²) = k` for every `k ≥ 1`.
-/

set_option linter.style.longLine false

open MeasureTheory

noncomputable section

namespace SqPack

/-- The entries of a matrix times a vector, in dimension 2. -/
theorem mulVec_fin_two (M : Matrix (Fin 2) (Fin 2) ℝ) (q : Fin 2 → ℝ) (i : Fin 2) :
    Matrix.mulVec M q i = M i 0 * q 0 + M i 1 * q 1 := by
  exact Fin.sum_univ_two (fun j => M i j * q j)

/-- The open box `(-1/2, 1/2)²` of the frame coordinates. -/
def Q : Set Plane := Set.pi Set.univ fun _ => Set.Ioo (-(1 / 2) : ℝ) (1 / 2)

theorem volume_Q : volume Q = 1 := by
  have h := Real.volume_pi_Ioo (ι := Fin 2) (a := fun _ => (-(1 / 2) : ℝ)) (b := fun _ => (1 / 2 : ℝ))
  have h2 : (1 / 2 : ℝ) - -(1 / 2) = 1 := by norm_num
  simp only [h2, ENNReal.ofReal_one, Finset.prod_const_one] at h
  exact h

namespace USq

/-- The matrix that sends a point (minus the centre) to its frame coordinates `(u, v)`: a rotation. -/
def frameMatrix (s : USq) : Matrix (Fin 2) (Fin 2) ℝ :=
  !![Real.cos s.angle, Real.sin s.angle; -Real.sin s.angle, Real.cos s.angle]

theorem det_frameMatrix (s : USq) : s.frameMatrix.det = 1 := by
  rw [frameMatrix, Matrix.det_fin_two_of]
  linear_combination Real.sin_sq_add_cos_sq s.angle

theorem frame_apply_zero (s : USq) (p : Plane) :
    Matrix.mulVec s.frameMatrix (p + ![-s.x, -s.y]) 0 = s.u p := by
  rw [mulVec_fin_two]
  simp [frameMatrix, u]
  ring

theorem frame_apply_one (s : USq) (p : Plane) :
    Matrix.mulVec s.frameMatrix (p + ![-s.x, -s.y]) 1 = s.v p := by
  rw [mulVec_fin_two]
  simp [frameMatrix, v]
  ring

/-- The interior of the square is the preimage of the open box `Q` under a translation followed by a
rotation. -/
theorem openSet_eq_preimage (s : USq) :
    s.openSet = (fun p : Plane => p + ![-s.x, -s.y]) ⁻¹' (⇑(Matrix.toLin' s.frameMatrix) ⁻¹' Q) := by
  ext p
  simp only [Set.mem_preimage, Matrix.toLin'_apply, Q, Set.mem_univ_pi, Fin.forall_fin_two,
    frame_apply_zero, frame_apply_one, Set.mem_Ioo, mem_openSet, abs_lt]

/-- The interior of a unit square has area 1. -/
theorem volume_openSet (s : USq) : volume s.openSet = 1 := by
  have hdet : LinearMap.det (Matrix.toLin' s.frameMatrix) = 1 := by
    rw [LinearMap.det_toLin', det_frameMatrix]
  have hne : LinearMap.det (Matrix.toLin' s.frameMatrix) ≠ 0 := by
    rw [hdet]
    exact one_ne_zero
  have h1 : volume (⇑(Matrix.toLin' s.frameMatrix) ⁻¹' Q) = 1 := by
    rw [Measure.addHaar_preimage_linearMap volume hne, hdet, volume_Q]
    simp
  rw [openSet_eq_preimage, measure_preimage_add_right, h1]

theorem isOpen_openSet (s : USq) : IsOpen s.openSet := by
  have hu : Continuous fun p : Plane => s.u p := by
    change Continuous fun p : Plane =>
      (p 0 - s.x) * Real.cos s.angle + (p 1 - s.y) * Real.sin s.angle
    fun_prop
  have hv : Continuous fun p : Plane => s.v p := by
    change Continuous fun p : Plane =>
      -(p 0 - s.x) * Real.sin s.angle + (p 1 - s.y) * Real.cos s.angle
    fun_prop
  have h : s.openSet = {p : Plane | |s.u p| < 1 / 2} ∩ {p : Plane | |s.v p| < 1 / 2} := rfl
  rw [h]
  exact (isOpen_lt hu.abs continuous_const).inter (isOpen_lt hv.abs continuous_const)

theorem measurableSet_openSet (s : USq) : MeasurableSet s.openSet :=
  s.isOpen_openSet.measurableSet

/-- The set `openSet` lies in the topological interior of the closed square. Hence a family of squares whose
topological interiors are pairwise disjoint is a packing in the sense of `IsPacking`: every lower bound
proved for `IsPacking` holds for the competition's packings. -/
theorem openSet_subset_interior (s : USq) : s.openSet ⊆ interior s.closedSet :=
  interior_maximal s.openSet_subset_closedSet s.isOpen_openSet

end USq

/-- The area of the container `[0, L]²`. -/
theorem volume_box (L : ℝ) : volume (box L) = ENNReal.ofReal L * ENNReal.ofReal L := by
  have h : box L = Set.Icc (0 : Plane) (fun _ => L) := by
    ext p
    rw [mem_box, Set.mem_Icc]
    constructor
    · intro hp
      exact ⟨fun i => (hp i).1, fun i => (hp i).2⟩
    · intro hp i
      exact ⟨hp.1 i, hp.2 i⟩
  rw [h, Real.volume_Icc_pi]
  simp only [Pi.zero_apply, sub_zero, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  exact sq _

/-- **The area bound.** If `n` unit squares are packed in `[0, L]²` then `n ≤ L²`. -/
theorem Packable.card_le_sq {n : ℕ} {L : ℝ} (h : Packable n L) (hL : 0 ≤ L) : (n : ℝ) ≤ L * L := by
  obtain ⟨s, hin, hdis⟩ := h
  have hsub : (⋃ i ∈ (Finset.univ : Finset (Fin n)), (s i).openSet) ⊆ box L :=
    Set.iUnion₂_subset fun i _ => ((s i).openSet_subset_closedSet).trans (hin i)
  have hvol : volume (⋃ i ∈ (Finset.univ : Finset (Fin n)), (s i).openSet) = (n : ENNReal) := by
    rw [measure_biUnion_finset (s := Finset.univ) (f := fun i => (s i).openSet)
      (fun i _ j _ hij => hdis i j hij) (fun i _ => (s i).measurableSet_openSet)]
    simp [USq.volume_openSet]
  have hle : (n : ENNReal) ≤ ENNReal.ofReal (L * L) :=
    calc (n : ENNReal) = volume (⋃ i ∈ (Finset.univ : Finset (Fin n)), (s i).openSet) := hvol.symm
      _ ≤ volume (box L) := measure_mono hsub
      _ = ENNReal.ofReal L * ENNReal.ofReal L := volume_box L
      _ = ENNReal.ofReal (L * L) := (ENNReal.ofReal_mul hL).symm
  have h2 : ENNReal.ofReal (n : ℝ) ≤ ENNReal.ofReal (L * L) := by
    rw [ENNReal.ofReal_natCast]
    exact hle
  exact (ENNReal.ofReal_le_ofReal_iff (mul_nonneg hL hL)).mp h2

/-! ### The grid packing -/

/-- The cell number `m` of the `k × k` grid: the axis-parallel unit square
`[m / k, m / k + 1] × [m % k, m % k + 1]` (natural division and remainder). -/
def gridSq (k m : ℕ) : USq where
  x := ((m / k : ℕ) : ℝ) + 1 / 2
  y := ((m % k : ℕ) : ℝ) + 1 / 2
  angle := 0

theorem gridSq_u (k m : ℕ) (p : Plane) :
    (gridSq k m).u p = p 0 - (((m / k : ℕ) : ℝ) + 1 / 2) := by
  change (p 0 - (((m / k : ℕ) : ℝ) + 1 / 2)) * Real.cos 0
    + (p 1 - (((m % k : ℕ) : ℝ) + 1 / 2)) * Real.sin 0 = _
  rw [Real.cos_zero, Real.sin_zero]
  ring

theorem gridSq_v (k m : ℕ) (p : Plane) :
    (gridSq k m).v p = p 1 - (((m % k : ℕ) : ℝ) + 1 / 2) := by
  change -(p 0 - (((m / k : ℕ) : ℝ) + 1 / 2)) * Real.sin 0
    + (p 1 - (((m % k : ℕ) : ℝ) + 1 / 2)) * Real.cos 0 = _
  rw [Real.cos_zero, Real.sin_zero]
  ring

theorem gridSq_closedSet_subset (k m : ℕ) (hm : m < k * k) : (gridSq k m).closedSet ⊆ box k := by
  have hk : 0 < k := Nat.pos_of_ne_zero (by rintro rfl; simp at hm)
  have h1 : m / k + 1 ≤ k := Nat.div_lt_of_lt_mul hm
  have h2 : m % k + 1 ≤ k := Nat.mod_lt m hk
  have h1' : ((m / k : ℕ) : ℝ) + 1 ≤ k := by exact_mod_cast h1
  have h2' : ((m % k : ℕ) : ℝ) + 1 ≤ k := by exact_mod_cast h2
  have h3 : (0 : ℝ) ≤ ((m / k : ℕ) : ℝ) := Nat.cast_nonneg _
  have h4 : (0 : ℝ) ≤ ((m % k : ℕ) : ℝ) := Nat.cast_nonneg _
  intro p hp
  obtain ⟨hu, hv⟩ := USq.mem_closedSet.mp hp
  rw [gridSq_u, abs_le] at hu
  rw [gridSq_v, abs_le] at hv
  obtain ⟨hu1, hu2⟩ := hu
  obtain ⟨hv1, hv2⟩ := hv
  rw [mem_box, Fin.forall_fin_two]
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> linarith

/-- Two natural numbers at distance less than 1 are equal. -/
theorem nat_eq_of_sub_lt_one {a b : ℕ} (h1 : (a : ℝ) - b < 1) (h2 : (b : ℝ) - a < 1) : a = b := by
  rcases Nat.lt_trichotomy a b with h | h | h
  · exfalso
    have h' : a + 1 ≤ b := h
    have : (a : ℝ) + 1 ≤ b := by exact_mod_cast h'
    linarith
  · exact h
  · exfalso
    have h' : b + 1 ≤ a := h
    have : (b : ℝ) + 1 ≤ a := by exact_mod_cast h'
    linarith

theorem gridSq_disjoint (k m m' : ℕ) (h : m ≠ m') :
    Disjoint (gridSq k m).openSet (gridSq k m').openSet := by
  rw [Set.disjoint_left]
  intro p hp hp'
  obtain ⟨hu, hv⟩ := USq.mem_openSet.mp hp
  obtain ⟨hu', hv'⟩ := USq.mem_openSet.mp hp'
  rw [gridSq_u, abs_lt] at hu hu'
  rw [gridSq_v, abs_lt] at hv hv'
  obtain ⟨hu1, hu2⟩ := hu
  obtain ⟨hv1, hv2⟩ := hv
  obtain ⟨hu1', hu2'⟩ := hu'
  obtain ⟨hv1', hv2'⟩ := hv'
  have hq : m / k = m' / k := nat_eq_of_sub_lt_one (by linarith) (by linarith)
  have hr : m % k = m' % k := nat_eq_of_sub_lt_one (by linarith) (by linarith)
  apply h
  calc m = k * (m / k) + m % k := (Nat.div_add_mod m k).symm
    _ = k * (m' / k) + m' % k := by rw [hq, hr]
    _ = m' := Nat.div_add_mod m' k

/-- The grid packs any `n ≤ k²` unit squares in `[0, k]²`. -/
theorem packable_grid {n k : ℕ} (h : n ≤ k * k) : Packable n (k : ℝ) := by
  refine ⟨fun i => gridSq k i, ?_, ?_⟩
  · intro i
    exact gridSq_closedSet_subset k i (lt_of_lt_of_le i.isLt h)
  · intro i j hij
    exact gridSq_disjoint k i j (fun h' => hij (Fin.ext h'))

/-- **The squares.** For every `k ≥ 1` the least side of a square that holds `k²` unit squares is `k`:
`s(k²) = k`. -/
theorem isOptimal_sq (k : ℕ) (hk : 0 < k) : IsOptimal (k ^ 2) (k : ℝ) := by
  have hkk : k ^ 2 = k * k := sq k
  rw [hkk]
  refine ⟨packable_grid (le_refl _), ?_⟩
  intro L' h
  have hL : 0 ≤ L' := h.nonneg (Nat.mul_pos hk hk)
  have ha : ((k * k : ℕ) : ℝ) ≤ L' * L' := h.card_le_sq hL
  rw [Nat.cast_mul] at ha
  by_contra hlt
  have hlt' : L' < (k : ℝ) := not_le.mp hlt
  have := mul_self_lt_mul_self hL hlt'
  linarith

/-- The area bound in the form used for every `n`: a side below `√n` is impossible. -/
theorem Packable.sqrt_le {n : ℕ} {L : ℝ} (h : Packable n L) (hn : 0 < n) : Real.sqrt n ≤ L := by
  have hL : 0 ≤ L := h.nonneg hn
  have ha : (n : ℝ) ≤ L * L := h.card_le_sq hL
  calc Real.sqrt n ≤ Real.sqrt (L * L) := Real.sqrt_le_sqrt ha
    _ = L := Real.sqrt_mul_self hL

end SqPack
