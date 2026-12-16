/-
Controls K1 and K3 of the stage 4 review of issue 1306. Written after the source's
`Basic.lean` and `Squares.lean` were read. Each statement is this lane's; the proofs use
the source's definitions and, where named, the source's lemmas.
-/
import SqPack.Squares

namespace R1306

open SqPack

/-- K1. For `k ≥ 11` the natural-number subtraction in the statement does not truncate. -/
theorem k1_sub_true (k : ℕ) (h : 11 ≤ k) : k ^ 2 - 6 + 6 = k ^ 2 := by
  have : 121 ≤ k ^ 2 := by nlinarith
  omega

/-- K1. Where it would truncate: `k ^ 2 - 6 = 0` exactly for `k ≤ 2`. -/
theorem k1_truncates_iff (k : ℕ) : k ^ 2 - 6 = 0 ↔ k ≤ 2 := by
  constructor
  · intro h
    by_contra big
    have : 9 ≤ k ^ 2 := by nlinarith
    omega
  · intro h
    interval_cases k <;> norm_num

/-- K3a. The predicate is satisfiable: one unit square fits at side 1 (the source's grid). -/
theorem k3a_one_fits : Packable 1 ((1 : ℕ) : ℝ) := packable_grid (by norm_num)

/-- K3b. Two unit squares at the same pose are not a packing, at any side: distinct
indices are compared and the open sets meet at the centre. -/
theorem k3b_coincident_refused (L : ℝ) (t : USq) : ¬ IsPacking L (fun _ : Fin 2 => t) := by
  rintro ⟨-, hdis⟩
  have hc : (![t.x, t.y] : Plane) ∈ t.openSet := by
    have hu : t.u ![t.x, t.y] = 0 := by simp [USq.u]
    have hv : t.v ![t.x, t.y] = 0 := by simp [USq.v]
    rw [USq.mem_openSet, hu, hv]
    norm_num
  exact Set.disjoint_left.mp (hdis 0 1 (by decide)) hc hc

/-- K3c. A second side cannot also be optimal. -/
theorem k3c_other_side_refused {n : ℕ} {L M : ℝ} (h : IsOptimal n L) (ne : M ≠ L) :
    ¬ IsOptimal n M := fun h' => ne (h'.unique h)

/-- K3d. The predicate is not always true: two unit squares do not fit at side 1
(the source's area bound). -/
theorem k3d_two_do_not_fit : ¬ Packable 2 (1 : ℝ) := by
  intro h
  have := h.card_le_sq (by norm_num)
  norm_num at this

/-- K3e. Contact is allowed: two unit squares sharing an edge fit at side 2. -/
theorem k3e_contact_allowed : Packable 2 ((2 : ℕ) : ℝ) := packable_grid (by norm_num)

#print axioms k1_sub_true
#print axioms k1_truncates_iff
#print axioms k3a_one_fits
#print axioms k3b_coincident_refused
#print axioms k3c_other_side_refused
#print axioms k3d_two_do_not_fit
#print axioms k3e_contact_allowed

end R1306
