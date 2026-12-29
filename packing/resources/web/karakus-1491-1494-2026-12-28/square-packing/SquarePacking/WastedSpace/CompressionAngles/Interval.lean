module

public import SquarePacking.WastedSpace.CompressionAngles.Four
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # An interval of counts separating three orientations from four -/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.WastedSpace.CompressionAngles

/-- The feasible sides with an orientation budget. -/
def sides (j n : ℕ) : Set ℝ :=
  {L | 0 ≤ L ∧ ∃ P : Packing (Fin n) L L, P.UsesAtMost j}

/-- The restricted optimal side, used below for j = 3, 4. -/
def side (j n : ℕ) : ℝ := sInf (sides j n)

private theorem bounded (j n : ℕ) : BddBelow (sides j n) := ⟨0, fun _ h => h.1⟩

private theorem discard {n m j : ℕ} {L : ℝ} (P : Packing (Fin n) L L) (hl : 0 ≤ L)
    (ang : P.UsesAtMost j) (h : m ≤ n) : L ∈ sides j m :=
  ⟨hl, P.firstTiles h, ang.firstTiles h⟩

private theorem area {n : ℕ} : Real.sqrt n ≤ minimumSide n := by
  obtain ⟨hl, ⟨P⟩⟩ := minimumSide_attained n
  have h := P.waste_nonneg hl hl
  rw [Packing.waste, Fintype.card_fin] at h
  exact (Real.sqrt_le_iff.mpr ⟨hl, by linarith⟩)

private theorem separation {k n : ℕ}
    (grid : n ≤ k ^ 2) (small : ∃ L ∈ sides 4 n, L < k)
    (lower : ∀ L ∈ sides 3 n, (k : ℝ) ≤ L) :
    minimumSide n ≤ side 4 n ∧ side 4 n < side 3 n ∧ side 3 n = k := by
  obtain ⟨L, fit, lt⟩ := small
  have hk : (k : ℝ) ∈ sides 3 n := ⟨Nat.cast_nonneg _,
    packing_of_le_orientationPackingNumber (grid.trans
      (grid_le_orientationPackingNumber (by decide) le_rfl))⟩
  have eq : side 3 n = k :=
    le_antisymm (csInf_le (bounded _ _) hk) (le_csInf ⟨_, hk⟩ lower)
  refine ⟨le_csInf ⟨L, fit⟩ ?_, (csInf_le (bounded _ _) fit).trans_lt (lt.trans_eq eq.symm), eq⟩
  rintro x ⟨hx, P, _⟩
  exact minimumSide_le_iff.mpr ⟨hx, ⟨P⟩⟩

/-- The interval has width at least c k^(2/5) / 2 for large k. All
packings below k in this interval have many exceptions to any three
inclinations, including every unrestricted optimum. -/
theorem interval :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      18000 * (k : ℝ) ^ (3 / 8 : ℝ) ≤ c / 2 * (k : ℝ) ^ (2 / 5 : ℝ) ∧
      ∀ m : ℕ, 18000 * (k : ℝ) ^ (3 / 8 : ℝ) ≤ m → (m : ℝ) ≤ c * (k : ℝ) ^ (2 / 5 : ℝ) →
        let n := k ^ 2 - m
        (k : ℝ) - 1 < Real.sqrt n ∧ Real.sqrt n ≤ minimumSide n ∧
        minimumSide n ≤ side 4 n ∧ side 4 n < side 3 n ∧ side 3 n = k ∧
        ∀ {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L → L < k → ∀ S : Finset ℝ,
          S.card ≤ 3 → c * (k : ℝ) ^ (2 / 5 : ℝ) < outside P S := by
  obtain ⟨a, ha, few⟩ := three_orientations
  obtain ⟨b, hb, exc⟩ := exception_cost
  let c := min 1 (min (a / 2) (b / 2))
  have cp : 0 < c := by unfold c; positivity
  have ca : c ≤ a / 2 := (min_le_right _ _).trans (min_le_left _ _)
  have cb : c ≤ b / 2 := (min_le_right _ _).trans (min_le_right _ _)
  have grow : Tendsto (fun k : ℕ => (k : ℝ) ^ (1 / 40 : ℝ)) atTop atTop :=
    (tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 1 / 40)).comp tendsto_natCast_atTop_atTop
  refine ⟨c, cp, ?_⟩
  filter_upwards [few, exc, eventually_ge_atTop (10000 ^ 8),
    grow.eventually (eventually_ge_atTop (18000 / (c / 2)))] with k low cost large gap
  have hk : 10000 ^ 8 ≤ (k : ℝ) := by exact_mod_cast large
  have kp : 1 < (k : ℝ) := by linarith
  have pos : 0 ≤ (k : ℝ) ^ (2 / 5 : ℝ) := by positivity
  constructor
  · rw [show (2 / 5 : ℝ) = 1 / 40 + 3 / 8 by norm_num, Real.rpow_add (by linarith : 0 < (k : ℝ)),
      ← mul_assoc]
    exact mul_le_mul_of_nonneg_right ((div_le_iff₀' (by positivity : 0 < c / 2)).mp gap)
      (by positivity)
  intro m bot top n
  have mk : (m : ℝ) ≤ k := by
    apply top.trans
    have h : (k : ℝ) ^ (2 / 5 : ℝ) ≤ k := by
      simpa using Real.rpow_le_rpow_of_exponent_le kp.le (by norm_num : (2 / 5 : ℝ) ≤ 1)
    exact (mul_le_of_le_one_left pos (min_le_left _ _)).trans h
  have sub : m ≤ k ^ 2 := (Nat.cast_le (α := ℝ)).mp (by push_cast; nlinarith)
  have eq : (n : ℝ) = (k : ℝ) ^ 2 - m := by
    rw [show n = k ^ 2 - m from rfl, Nat.cast_sub sub, Nat.cast_pow]
  have root : (k : ℝ) - 1 < Real.sqrt n := by
    apply (Real.lt_sqrt (by linarith : 0 ≤ (k : ℝ) - 1)).mpr
    linarith
  obtain ⟨L, t, P, hl, lt, ang, loss, -⟩ := four_witness hk
  have nt : n ≤ t := (Nat.cast_le (α := ℝ)).mp (by linarith only [eq, bot, loss])
  have smaller : ∃ x ∈ sides 4 n, x < k := ⟨L, discard P hl ang nt, lt⟩
  have lower : ∀ x ∈ sides 3 n, (k : ℝ) ≤ x := by
    rintro x ⟨hx, Q, angles⟩
    by_contra! lt'
    linarith only [low Q hx lt' angles, eq, top, mul_le_mul_of_nonneg_right ca pos,
      mul_nonneg cp.le pos]
  obtain ⟨u, v, w⟩ := separation (Nat.sub_le ..) smaller lower
  refine ⟨root, area, u, v, w, ?_⟩
  intro x Q hx lt' S size
  linarith only [cost Q hx lt' S size, eq, top, mul_le_mul_of_nonneg_right cb pos]

/-- Every unrestricted optimum in the separation interval needs at least
four different inclinations, even if both signs are permitted. -/
theorem optimal_inclinations :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ,
      18000 * (k : ℝ) ^ (3 / 8 : ℝ) ≤ m → (m : ℝ) ≤ c * (k : ℝ) ^ (2 / 5 : ℝ) →
        let n := k ^ 2 - m
        ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n),
          4 ≤ (Finset.univ.image fun i => (P.tile i).inclination).card := by
  obtain ⟨c, hc, ready⟩ := interval
  refine ⟨c, hc, ?_⟩
  filter_upwards [ready] with k range
  intro m bot top n P
  obtain ⟨_, _, u, v, eq, exc⟩ := range.2 m bot top
  let S := Finset.univ.image fun i => (P.tile i).inclination
  change 4 ≤ S.card
  by_contra! small
  have t := exc P (minimumSide_attained n).1 ((u.trans_lt v).trans_eq eq) S
    (by omega)
  have all : outside P S = 0 := by
    have cover (i) : (P.tile i).inclination ∈ S :=
      Finset.mem_image_of_mem _ (Finset.mem_univ i)
    simp [outside, cover]
  rw [all, Nat.cast_zero] at t
  exact (not_lt.mpr (by positivity)) t

end SquarePacking.WastedSpace.CompressionAngles
