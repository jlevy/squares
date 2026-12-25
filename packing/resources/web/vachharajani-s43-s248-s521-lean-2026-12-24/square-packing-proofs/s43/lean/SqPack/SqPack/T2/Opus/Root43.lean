import SqPack.T2.Opus.Places43

/-! # The grid of the two programs: 64 bins, half-angle tangents `k / 64`

`grid`, with the two bounds that the steps of `Places43` ask for, `reachOf` (half-extent, for the walls) and `widthOf` (half-width of the certain chord), and
the end `isOptimal_43_of_grid`: no geometric hypothesis is left, only one derivation a class from the state `start` in which nothing is known. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.Calculus43

open SqPack.T2.Opus.Rules43
open SqPack.T2.Opus.Rack43 (rack reps)

/-- The grid of `ck.cc` (`QQ = 1024` in units of 16) and of `chk43.cc`. -/
def grid : Grid 64 :=
  codeGrid 64 64 (fun k => (k : ℝ)) (by norm_num) (by norm_num) (by norm_num) (fun i j hij _ => Nat.cast_le.mpr hij)

theorem grid_bins (S : USq) : ∃ k < 64, InBin S (grid.n k) (grid.n (k + 1)) :=
  code_bin (B := 64) (Q := 64) (s := fun k => (k : ℝ)) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
    (fun i j hij _ => Nat.cast_le.mpr hij) (fun k _ => Nat.cast_lt.mpr (Nat.lt_succ_self k)) S

theorem grid_zero : grid.n 0 = ((4096 : ℝ), (0 : ℝ)) := by
  change codeN 64 64 (fun k => (k : ℝ)) 0 = _
  rw [codeN_lt (by norm_num)]
  refine Prod.ext ?_ ?_
  · change (64 : ℝ) ^ 2 - ((0 : ℕ) : ℝ) ^ 2 = 4096
    norm_num
  · change 2 * ((0 : ℕ) : ℝ) * 64 = 0
    norm_num

/-- A lower bound of the half-extent of a tile with its turn in bin `k`. -/
def reachOf (k : ℕ) : ℝ := grid.lam k 0 / 4096

theorem reach_le : ∀ k < 64, ∀ S, InBin S (grid.n k) (grid.n (k + 1)) → reachOf k ≤ supp (dir S) (1, 0) := by
  intro k hk S b
  have g := grid.lam_le_supp hk (Nat.zero_le 64) b .r0
  have s : supp (dir S) (turn .r0 (grid.n 0)) = 4096 * supp (dir S) (1, 0) := by
    rw [grid_zero]
    generalize dir S = c
    change (|c.1 * 4096 + c.2 * 0| + |c.1 * 0 - c.2 * 4096|) / 2 = 4096 * ((|c.1 * 1 + c.2 * 0| + |c.1 * 0 - c.2 * 1|) / 2)
    have a1 : |c.1 * 4096 + c.2 * 0| = 4096 * |c.1 * 1 + c.2 * 0| := by
      rw [show c.1 * 4096 + c.2 * 0 = 4096 * (c.1 * 1 + c.2 * 0) by ring, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4096)]
    have a2 : |c.1 * 0 - c.2 * 4096| = 4096 * |c.1 * 0 - c.2 * 1| := by
      rw [show c.1 * 0 - c.2 * 4096 = 4096 * (c.1 * 0 - c.2 * 1) by ring, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4096)]
    rw [a1, a2]; ring
  rw [s] at g
  unfold reachOf
  linarith

theorem grid_below {k : ℕ} (h : k ≤ 26) : (grid.n k).2 ≤ (grid.n k).1 := by
  change (codeN 64 64 (fun k => (k : ℝ)) k).2 ≤ (codeN 64 64 (fun k => (k : ℝ)) k).1
  rw [codeN_lt (by omega)]
  change 2 * (k : ℝ) * 64 ≤ (64 : ℝ) ^ 2 - (k : ℝ) ^ 2
  have a : (k : ℝ) ≤ 26 := by exact_mod_cast h
  have b : (0 : ℝ) ≤ k := Nat.cast_nonneg k
  nlinarith [mul_nonneg b (sub_nonneg.mpr a)]

theorem grid_above {k : ℕ} (h : 27 ≤ k) (h' : k ≤ 64) : (grid.n k).1 ≤ (grid.n k).2 := by
  change (codeN 64 64 (fun k => (k : ℝ)) k).1 ≤ (codeN 64 64 (fun k => (k : ℝ)) k).2
  rcases Nat.lt_or_eq_of_le h' with l | l
  · rw [codeN_lt l]
    change (64 : ℝ) ^ 2 - (k : ℝ) ^ 2 ≤ 2 * (k : ℝ) * 64
    have a : (27 : ℝ) ≤ k := by exact_mod_cast h
    nlinarith [sq_nonneg ((k : ℝ) - 27)]
  · subst l
    rw [codeN_last]
    change (0 : ℝ) ≤ 64 ^ 2
    norm_num

/-- A lower bound of the half-width of the certain chord in bin `k`; bin 26 holds the turn of 45 degrees. -/
def widthOf (k : ℕ) : ℝ :=
  if k = 26 then 207106 / 1000000 else min (depth (grid.n k) (grid.len k)) (depth (grid.n (k + 1)) (grid.len (k + 1)))

theorem width_le : ∀ k < 64, ∀ S, InBin S (grid.n k) (grid.n (k + 1)) → widthOf k ≤ halfChord S := by
  intro k hk S b
  have hk1 : k + 1 ≤ 64 := hk
  unfold widthOf
  by_cases e : k = 26
  · rw [if_pos e]
    exact (halfChord_ge_45 S).2.trans (halfChord_ge_45 S).1
  · rw [if_neg e]
    refine halfChord_ge_min b (grid.len_pos k hk.le) (grid.len_pos (k + 1) hk1) (grid.len_sq k hk.le) (grid.len_sq (k + 1) hk1)
      (grid.quad k hk.le) (grid.quad (k + 1) hk1) (grid.incr k (k + 1) (Nat.le_succ k) hk1) ?_
    rcases Nat.lt_or_ge k 26 with l | l
    · exact Or.inl ⟨grid_below l.le, grid_below l⟩
    · exact Or.inr ⟨grid_above (by omega) hk.le, grid_above (by omega) hk1⟩

/-- The state in which nothing is known: all centres in all bins, for every mark. -/
def start : Fin 45 → Set USq := fun _ => Places grid fun _ => Set.univ

theorem start_eq : start = fun _ => Set.univ := funext fun _ => (univ_places grid grid_bins).symm

/-- **The end, on the grid of the programs.** -/
theorem isOptimal_43_of_grid (h : ∀ p ∈ reps, Refuted {p.1, p.2} start) : IsOptimal 43 7 := by
  refine isOptimal_43_of_refuted fun p hp => ?_
  have k := h p hp
  rw [start_eq] at k
  exact k

end SqPack.T2.Opus.Calculus43

#print axioms SqPack.T2.Opus.Calculus43.grid_bins
#print axioms SqPack.T2.Opus.Calculus43.reach_le
#print axioms SqPack.T2.Opus.Calculus43.width_le
#print axioms SqPack.T2.Opus.Calculus43.isOptimal_43_of_grid
