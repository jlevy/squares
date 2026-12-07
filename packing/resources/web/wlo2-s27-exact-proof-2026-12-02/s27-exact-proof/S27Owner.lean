import Mathlib.Tactic

namespace S27Owner

/-- The square-frame distance multiplied by the positive common factor
sqrt(1+k^2), where k is the slope of a near-horizontal square axis. -/
noncomputable def dist (k dx dy : ℝ) : ℝ := max |dx+k*dy| |dy-k*dx|

theorem dist_reflect_x (k dx dy : ℝ) : dist (-k) (-dx) dy = dist k dx dy := by
  unfold dist
  rw [show -dx+(-k)*dy = -(dx+k*dy) by ring, show dy-(-k)*(-dx) = dy-k*dx by ring, abs_neg]

theorem dist_reflect_y (k dx dy : ℝ) : dist (-k) dx (-dy) = dist k dx dy := by
  unfold dist
  rw [show dx+(-k)*(-dy) = dx+k*dy by ring, show -dy-(-k)*dx = -(dy-k*dx) by ring, abs_neg]

theorem mark6_vs_12 {x y k : ℝ}
    (hx : x ∈ Set.Icc (147/100:ℝ) (152/100))
    (hy : y ∈ Set.Icc (215/100:ℝ) (221/100))
    (hk : |k| ≤ 1/10) :
    dist k (x-1.42106) (y-1.77) ≤ dist k (1.89856-x) (2.64-y) ↔
    x+y-3.66856 ≤ k*(2.64-y+x-1.42106) ∨
    2*y-4.41 ≤ k*(2*x-3.31962) := by
  obtain ⟨xl,xu⟩ := hx
  obtain ⟨yl,yu⟩ := hy
  have prod {z : ℝ} (hz : |z| ≤ 1/2) : |k*z| ≤ 1/20 := by
    rw [abs_mul]
    exact (mul_le_mul hk hz (abs_nonneg _) (by norm_num)).trans (by norm_num)
  have A := abs_le.mp (prod (z:=x-1.42106) (abs_le.mpr ⟨by linarith, by linarith⟩))
  have B := abs_le.mp (prod (z:=y-1.77) (abs_le.mpr ⟨by linarith, by linarith⟩))
  have C := abs_le.mp (prod (z:=1.89856-x) (abs_le.mpr ⟨by linarith, by linarith⟩))
  have D := abs_le.mp (prod (z:=2.64-y) (abs_le.mpr ⟨by linarith, by linarith⟩))
  unfold dist
  rw [abs_of_nonneg (show 0 ≤ y-1.77-k*(x-1.42106) by linarith),
      max_eq_right (abs_le.mpr ⟨by linarith, by linarith⟩),
      abs_of_nonneg (show 0 ≤ 1.89856-x+k*(2.64-y) by linarith),
      abs_of_nonneg (show 0 ≤ 2.64-y-k*(1.89856-x) by linarith), le_max_iff]
  constructor <;> rintro (h|h)
  · left; linarith only [h]
  · right; linarith only [h]
  · left; linarith only [h]
  · right; linarith only [h]

/-- The competing mark above an axis-aligned tile bounds its height when
the vertical distance is the competing mark's largest coordinate gap. -/
theorem axis_owner_height {x y mx my nx ny : ℝ} (vertical : |x-nx| ≤ ny-y)
    (nearest : dist 0 (x-mx) (y-my) ≤ dist 0 (x-nx) (y-ny)) :
    y ≤ (my+ny)/2 := by
  have above : y-ny≤0 := by linarith [abs_nonneg (x-nx)]
  have face : |y-ny| = ny-y := by rw [abs_of_nonpos above]; ring
  simp only [dist, zero_mul, add_zero, sub_zero, face, max_eq_right vertical] at nearest
  linarith [le_abs_self (y-my), (le_max_right |x-mx| |y-my|).trans nearest]

/-- The upper competitor controls the center height when its vertical
square-frame coordinate dominates and the slope is bounded. -/
theorem tilted_owner_height {x y mx my nx ny k r : ℝ}
    (vertical : |x-nx+k*(y-ny)| ≤ ny-y+k*(x-nx))
    (nearest : dist k (x-mx) (y-my) ≤ dist k (x-nx) (y-ny))
    (slope : |k|≤r) :
    y ≤ (my+ny)/2 + r*|2*x-mx-nx|/2 := by
  have signed : y-ny-k*(x-nx)≤0 := by
    linarith [abs_nonneg (x-nx+k*(y-ny))]
  have face : |y-ny-k*(x-nx)| = ny-y+k*(x-nx) := by
    rw [abs_of_nonpos signed]
    ring
  unfold dist at nearest
  rw [face,max_eq_right vertical] at nearest
  have own := (le_abs_self (y-my-k*(x-mx))).trans
    ((le_max_right |x-mx+k*(y-my)| |y-my-k*(x-mx)|).trans nearest)
  have slope_bound : k*(2*x-mx-nx) ≤ r*|2*x-mx-nx| :=
    (le_abs_self _).trans (by rw [abs_mul]; exact mul_le_mul_of_nonneg_right slope (abs_nonneg _))
  nlinarith only [own, slope_bound]

/-- Each occupied mark has a tile pose that fits the board and owns that mark.
The admissibility condition uses the fixed rack, including vacant marks. -/
def HasMarkedPacking {ι Pose : Type*} (admissible : ι → Pose → Prop)
    (apart : Pose → Pose → Prop) (occupied : Set ι) : Prop :=
  ∃ pose : ι → Pose,
    (∀ i ∈ occupied, admissible i (pose i)) ∧
    (∀ i ∈ occupied, ∀ j ∈ occupied, i ≠ j → apart (pose i) (pose j))

theorem hasMarkedPacking_of_subset {ι Pose : Type*} {admissible : ι → Pose → Prop}
    {apart : Pose → Pose → Prop} {support occupied : Set ι}
    (h : support ⊆ occupied) (packing : HasMarkedPacking admissible apart occupied) :
    HasMarkedPacking admissible apart support := by
  obtain ⟨pose, fits, separated⟩ := packing
  exact ⟨pose, fun i hi => fits i (h hi),
    fun i hi j hj ne => separated i (h hi) j (h hj) ne⟩

/-- An impossible support excludes each vacancy set disjoint from it. -/
theorem excludes_vacancies {ι Pose : Type*} {admissible : ι → Pose → Prop}
    {apart : Pose → Pose → Prop} {support vacant : Set ι}
    (disjoint : Disjoint support vacant) (obstruction : ¬ HasMarkedPacking admissible apart support) :
    ¬ HasMarkedPacking admissible apart vacantᶜ := by
  intro packing
  have subset : support ⊆ vacantᶜ := by
    intro i hi hv
    exact Set.disjoint_left.mp disjoint hi hv
  exact obstruction (hasMarkedPacking_of_subset subset packing)

/-- A rack permutation and its pose transformation transport a packing
when they preserve admissibility and separation. -/
theorem hasMarkedPacking_image {ι Pose : Type*} {admissible : ι → Pose → Prop}
    {apart : Pose → Pose → Prop} {occupied : Set ι} (perm : ι ≃ ι) (transform : Pose → Pose)
    (fits : ∀ i p, admissible i p → admissible (perm i) (transform p))
    (separated : ∀ p q, apart p q → apart (transform p) (transform q))
    (packing : HasMarkedPacking admissible apart occupied) :
    HasMarkedPacking admissible apart (perm '' occupied) := by
  obtain ⟨pose, admissible_at, apart_at⟩ := packing
  refine ⟨fun i => transform (pose (perm.symm i)), ?_, ?_⟩
  · rintro _ ⟨i,hi,rfl⟩
    simpa only [Equiv.symm_apply_apply] using fits i (pose i) (admissible_at i hi)
  · rintro _ ⟨i,hi,rfl⟩ _ ⟨j,hj,rfl⟩ different
    have ne : i≠j := fun equal => different (congrArg perm equal)
    simpa only [Equiv.symm_apply_apply] using
      separated (pose i) (pose j) (apart_at i hi j hj ne)

/-- Transport an obstruction to an image support, then exclude any
vacancy set disjoint from that support. -/
theorem excludes_vacancies_by_symmetry {ι Pose : Type*} {admissible : ι → Pose → Prop}
    {apart : Pose → Pose → Prop} {support vacant : Set ι} (perm : ι ≃ ι) (inverse : Pose → Pose)
    (fits : ∀ i p, admissible i p → admissible (perm.symm i) (inverse p))
    (separated : ∀ p q, apart p q → apart (inverse p) (inverse q))
    (disjoint : Disjoint (perm '' support) vacant)
    (obstruction : ¬ HasMarkedPacking admissible apart support) :
    ¬ HasMarkedPacking admissible apart vacantᶜ := by
  apply excludes_vacancies disjoint
  intro packing
  have transported := hasMarkedPacking_image perm.symm inverse fits separated packing
  have subset : support ⊆ perm.symm '' (perm '' support) := by
    intro i hi
    exact ⟨perm i,⟨i,hi,rfl⟩,perm.symm_apply_apply i⟩
  exact obstruction (hasMarkedPacking_of_subset subset transported)

#print axioms mark6_vs_12
#print axioms excludes_vacancies
#print axioms axis_owner_height
#print axioms tilted_owner_height
#print axioms excludes_vacancies_by_symmetry
#print axioms dist_reflect_x
#print axioms dist_reflect_y
end S27Owner
