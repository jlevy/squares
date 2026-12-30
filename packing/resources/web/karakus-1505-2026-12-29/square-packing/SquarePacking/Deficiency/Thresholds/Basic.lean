module

public import SquarePacking.Deficiency

/-! # The first grid from which a fixed number of deletions never helps

The inverse of the fixed-deletion threshold K is the minimum of cStar on
each tail. No monotonicity of cStar is required.
-/

@[expose] public section
noncomputable section

open Filter Set

namespace SquarePacking.Deficiency

theorem tendsto_cStar : Tendsto cStar atTop atTop := by
  obtain ⟨c, hc, lower⟩ := cStar_three_eighths
  have growth : Tendsto (fun k : ℕ => c * (k : ℝ) ^ (3 / 8 : ℝ)) atTop atTop :=
    ((tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 3 / 8)).comp
      tendsto_natCast_atTop_atTop).const_mul_atTop hc
  refine tendsto_atTop.mpr fun d => ?_
  filter_upwards [growth.eventually (eventually_ge_atTop (d : ℝ)), lower] with k h hk
  exact Nat.cast_le.mp (h.trans hk)

/-- The least positive grid side from which deleting d tiles always leaves
the minimum side unchanged. See `Thresholds.le_iff_minimumSide`. -/
def deletionThreshold (d : ℕ) : ℕ :=
  sInf {k : ℕ | 1 ≤ k ∧ ∀ n ≥ k, d ≤ cStar n}

/-- The largest deletion count guaranteed to be harmless at every side at least k. -/
def tailMinimum (k : ℕ) : ℕ := sInf (cStar '' Ici k)

namespace Thresholds

variable {d k : ℕ}

/-- Natural subtraction gives zero tiles at the invalid indices k² ≤ d.
For positive k these indices automatically fail the side equality. -/
theorem minimumSide_iff (hk : 1 ≤ k) :
    minimumSide (k ^ 2 - d) = k ↔ d ≤ cStar k := by
  rw [minimumSide_eq_integer_iff hk (Nat.sub_le ..)]
  have h := packingDeficiency_eq_cStar_add_one hk
  unfold packingDeficiency at h
  omega

theorem spec (d : ℕ) :
    1 ≤ deletionThreshold d ∧ ∀ n ≥ deletionThreshold d, d ≤ cStar n := by
  obtain ⟨k, hk⟩ := eventually_atTop.mp (tendsto_cStar.eventually (eventually_ge_atTop d))
  exact Nat.sInf_mem (s := {m : ℕ | 1 ≤ m ∧ ∀ n ≥ m, d ≤ cStar n})
    ⟨max 1 k, le_max_left .., fun n hn => hk n ((le_max_right ..).trans hn)⟩

theorem le_iff (hk : 1 ≤ k) : deletionThreshold d ≤ k ↔ ∀ n ≥ k, d ≤ cStar n :=
  ⟨fun h n hn => (spec d).2 n (h.trans hn),
    fun h => Nat.sInf_le (s := {m : ℕ | 1 ≤ m ∧ ∀ n ≥ m, d ≤ cStar n}) ⟨hk, h⟩⟩

theorem valid (h : deletionThreshold d ≤ k) : d < k ^ 2 := by
  have bound := (spec d).2 k h
  have eq := packingDeficiency_eq_cStar_add_one ((spec d).1.trans h)
  unfold packingDeficiency at eq
  omega

/-- Equivalence with the geometric definition, including the valid range. -/
theorem le_iff_minimumSide (hk : 1 ≤ k) :
    deletionThreshold d ≤ k ↔ d < k ^ 2 ∧ ∀ n ≥ k, minimumSide (n ^ 2 - d) = n := by
  exact ⟨fun h => ⟨valid h, fun n hn =>
    (minimumSide_iff (hk.trans hn)).mpr ((le_iff hk).mp h n hn)⟩,
    fun h => (le_iff hk).mpr fun n hn => (minimumSide_iff (hk.trans hn)).mp (h.2 n hn)⟩

theorem attained (k : ℕ) : ∃ n ≥ k, cStar n = tailMinimum k :=
  Nat.sInf_mem (s := cStar '' Ici k) ⟨cStar k, k, le_refl k, rfl⟩

theorem tailMinimum_le {n : ℕ} (h : k ≤ n) : tailMinimum k ≤ cStar n :=
  Nat.sInf_le (s := cStar '' Ici k) ⟨n, h, rfl⟩

/-- Exact inverse relation on positive grid sides. -/
theorem inverse (hk : 1 ≤ k) : deletionThreshold d ≤ k ↔ d ≤ tailMinimum k := by
  rw [le_iff hk]
  obtain ⟨n, hn, eq⟩ := attained k
  exact ⟨fun h => (h n hn).trans_eq eq, fun h _ hn => h.trans (tailMinimum_le hn)⟩

theorem monotone : Monotone deletionThreshold := by
  intro d e h
  exact (le_iff (spec e).1).mpr fun n hn => h.trans ((spec e).2 n hn)

@[simp] theorem zero : deletionThreshold 0 = 1 :=
  le_antisymm ((le_iff le_rfl).mpr fun _ _ => Nat.zero_le _) (spec 0).1

theorem two_le (hd : 1 ≤ d) : 2 ≤ deletionThreshold d := by
  by_contra! h
  have := valid (show deletionThreshold d ≤ 1 by omega)
  simp at this
  omega

/-- A single failure rules out every starting point up through k. -/
theorem lt_of_failure (hk : 1 ≤ k) (h : packingDeficiency k ≤ d) :
    k < deletionThreshold d := by
  rw [packingDeficiency_eq_cStar_add_one hk] at h
  exact lt_of_not_ge fun le => (Nat.not_succ_le_self _) (h.trans ((spec d).2 k le))

/-- For positive d the last failure is exactly K(d) − 1.
The set also includes the initial sides at which k² ≤ d. -/
theorem last_failure (hd : 1 ≤ d) :
    IsGreatest {k : ℕ | 1 ≤ k ∧ packingDeficiency k ≤ d} (deletionThreshold d - 1) := by
  have pos : 1 ≤ deletionThreshold d - 1 := Nat.le_sub_one_of_lt (two_le hd)
  refine ⟨⟨pos, ?_⟩, fun k hk => Nat.le_sub_one_of_lt (lt_of_failure hk.1 hk.2)⟩
  rw [packingDeficiency_eq_cStar_add_one pos]
  by_contra! h
  have le : deletionThreshold d ≤ deletionThreshold d - 1 := by
    apply (le_iff pos).mpr
    intro n hn
    rcases eq_or_lt_of_le hn with rfl | lt
    · omega
    · exact (spec d).2 n (by omega)
  omega

end Thresholds
end SquarePacking.Deficiency
