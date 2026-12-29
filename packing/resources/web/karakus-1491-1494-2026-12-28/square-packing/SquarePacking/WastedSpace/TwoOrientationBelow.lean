module

public import SquarePacking.WastedSpace.TwoOrientationBelow.Height
public import SquarePacking.WastedSpace.TwoOrientations
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Sharp two-orientation waste below an integer

The middle-height estimate gives L ≤ C E² and the boundary defect gives
rL ≤ C(E + E³/L). Together they imply k ≤ O(E²) and k²r ≤ O(E³) for
L = k-r, uniformly down to an arbitrarily small positive shortfall.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.WastedSpace

open Filter

theorem below_powers {C : ℝ} (hc : 0 < C) :
    ∃ D > (0 : ℝ), ∀ {L r E : ℝ} {k : ℕ}, 1 ≤ L → L = k - r → 0 < r → r ≤ 1 / 2 →
      1 ≤ E → L ≤ C * E ^ 2 → r * L ≤ C * (E + E ^ 3 / L) →
      max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ)) ≤ D * E := by
  let D := 2 + 2*C
  have hd : 0 < D := by unfold D; positivity
  refine ⟨D,hd,?_⟩
  intro L r E k hl side hr half big height cost
  have lp := zero_lt_one.trans_le hl
  have ep := zero_lt_one.trans_le big
  have kL : (k : ℝ) ≤ 2 * L := by linarith
  apply max_le
  · apply le_of_pow_le_pow_left₀ (by decide : (2 : ℕ) ≠ 0) (mul_pos hd ep).le
    rw [Real.sq_sqrt (Nat.cast_nonneg k),mul_pow]
    apply kL.trans
    exact (mul_le_mul_of_nonneg_left height (by norm_num : (0 : ℝ) ≤ 2)).trans
      (by rw [← mul_assoc]; gcongr; unfold D; nlinarith)
  · have h : r * L ^ 2 ≤ C * (C+1) * E ^ 3 := by
      have q := mul_le_mul_of_nonneg_right cost lp.le
      rw [mul_assoc C,add_mul,div_mul_cancel₀ _ lp.ne'] at q
      linarith only [q,mul_le_mul_of_nonneg_right height (mul_pos hc ep).le]
    apply le_of_pow_le_pow_left₀ (by decide : (3 : ℕ) ≠ 0) (mul_pos hd ep).le
    have cube : (((k : ℝ)^2*r) ^ (1/3 : ℝ)) ^ 3 = (k : ℝ)^2*r := by
      simpa using Real.rpow_inv_natCast_pow (by positivity : 0 ≤ (k : ℝ)^2*r)
        (by decide : (3 : ℕ) ≠ 0)
    rw [cube,mul_pow]
    calc
      _ ≤ (2*L)^2 * r := by gcongr
      _ = 4*(r*L^2) := by ring
      _ ≤ 4 * (C * (C+1) * E^3) := by gcongr
      _ ≤ D^3 * E^3 := by
        rw [← mul_assoc]
        apply mul_le_mul_of_nonneg_right _ (by positivity)
        dsimp [D]
        linarith [sq_nonneg C,show 0 ≤ C^3 by positivity]

/-- The sharp uniform waste law at all sufficiently large k, with no
positive lower threshold on the shortfall r. -/
theorem two_orientation_below_bounds :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {r : ℝ}, 0 < r → r ≤ 1 / 2 →
      let w := max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ))
      c * w ≤ orientationWaste 2 (k - r) ∧ orientationWaste 2 (k - r) ≤ 9 * w := by
  obtain ⟨C,hC,estimate⟩ := TwoOrientationBelow.joint_estimate
  obtain ⟨D,hD,powers⟩ := below_powers hC
  obtain ⟨a,ha,lower⟩ := minimumWaste_below_integer_three_eighths
  have grow : Tendsto (fun k : ℕ => a * (k : ℝ) ^ (3 / 8 : ℝ)) atTop atTop :=
    (tendsto_const_mul_atTop_of_pos ha).mpr
      ((tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 3 / 8)).comp tendsto_natCast_atTop_atTop)
  refine ⟨1/D,by positivity,?_⟩
  filter_upwards [lower,grow.eventually_ge_atTop 1,
    tendsto_natCast_atTop_atTop.eventually_ge_atTop (2 : ℝ)] with k low large hk
  intro r hr half w
  have hk1 : 1 ≤ k := by exact_mod_cast (show 1 ≤ (k : ℝ) by linarith)
  refine ⟨?_, two_orientation_below_upper hk1 hr half⟩
  have hl : 1 ≤ (k : ℝ) - r := by linarith
  obtain ⟨P,h⟩ := orientationPackingNumber_attained 2 (k - r)
  have big := large.trans ((low r hr half).trans (minimumWaste_le P (zero_le_one.trans hl)))
  obtain ⟨p,q⟩ := estimate P hl rfl hr half big h
  have z := powers hl rfl hr half big p q
  rw [div_mul_eq_mul_div,one_mul,div_le_iff₀ hD,mul_comm (orientationWaste ..)]
  simpa only [Packing.waste,Fintype.card_fin,orientationWaste,w] using z


private theorem enlarge_below {L : ℝ} {k n : ℕ} (P : Packing (Fin n) L L)
    (hl : 0 ≤ L) (lt : L < k) (h : P.UsesAtMost 2) :
    let r := min ((k : ℝ) - L) (1 / 2)
    0 < r ∧ r ≤ 1 / 2 ∧ orientationWaste 2 (k-r) ≤ ((k : ℝ) - r) ^ 2 - n := by
  intro r
  have hr : 0 < r := lt_min (sub_pos.mpr lt) (by norm_num)
  have le : L ≤ (k:ℝ)-r := le_sub_comm.mpr (min_le_left ..)
  have q := orientationWaste_le (hl.trans le) (P.enlarge le le) (j := 2) h
  exact ⟨hr,min_le_right ..,by simpa only [Packing.waste,Fintype.card_fin,pow_two] using q⟩

/-- The first strict compression needs order √k deletions. The lower
bound allows both angles to vary. The upper witness permits only angles
zero and β, so also proves the result with an upright direction required. -/
theorem two_orientation_compression_bounds :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      (∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L), 0 ≤ L → L < k → P.UsesAtMost 2 →
        c * Real.sqrt k ≤ (k : ℝ) ^ 2 - n) ∧
      ∃ (L β : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧
        (k : ℝ) ^ 2 - n ≤ 4 * Real.sqrt (2 * k) + 2 ∧ ∀ i, (P.tile i).angle ∈ ({0, β} : Set ℝ) := by
  obtain ⟨c,hc,bounds⟩ := two_orientation_below_bounds
  refine ⟨c,hc,?_⟩
  filter_upwards [bounds,eventually_ge_atTop 1]
    with k bound hk
  refine ⟨?_,two_orientation_compression_witness hk⟩
  intro L n P hl lt h
  let r := min ((k : ℝ) - L) (1 / 2)
  obtain ⟨hr,half,le⟩ := enlarge_below P hl lt h
  have q := (bound hr half).1.trans le
  apply (mul_le_mul_of_nonneg_left (le_max_left ..) hc.le).trans (q.trans _)
  have hr' : r ≤ (k:ℝ) - L := min_le_left ..
  exact sub_le_sub (pow_le_pow_left₀ (show 0 ≤ (k:ℝ)-r by linarith)
    (sub_le_self _ hr.le) 2) le_rfl

private theorem deletion_scale {k m : ℕ} {r : ℝ} (hr : 0 < r)
    (h : (m : ℝ) ≤ 4 * k * r) :
    max (Real.sqrt k) (((k : ℝ) * m) ^ (1 / 3 : ℝ)) ≤
      2 * max (Real.sqrt k) (((k : ℝ)^2 * r) ^ (1 / 3 : ℝ)) := by
  rw [mul_max_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 2)]
  apply max_le_max
  · linarith [Real.sqrt_nonneg (k:ℝ)]
  · apply le_of_pow_le_pow_left₀ (by decide : (3 : ℕ) ≠ 0) (by positivity)
    have cube {a : ℝ} (ha : 0 ≤ a) : (a ^ (1/3 : ℝ)) ^ 3 = a := by
      simpa using Real.rpow_inv_natCast_pow ha (by decide : (3 : ℕ) ≠ 0)
    rw [mul_pow (2:ℝ),cube (by positivity),cube (by positivity)]
    linarith only [mul_le_mul_of_nonneg_left h (Nat.cast_nonneg (α := ℝ) k),
      show 0 ≤ (k:ℝ)^2 * r by positivity]


/-- Matching bounds for any prescribed number m of deletions, uniform for
0 ≤ m ≤ k. The lower bound applies to every feasible packing, and the
upper bound supplies a packing with exactly the prescribed count. -/
theorem two_orientation_deletions_bounds :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, m ≤ k →
      let w := min (m : ℝ) (max (Real.sqrt k) (((k : ℝ) * m) ^ (1 / 3 : ℝ)))
      (∀ {L : ℝ} (P : Packing (Fin (k ^ 2 - m)) L L), 0 ≤ L → P.UsesAtMost 2 →
        c * w ≤ P.waste) ∧
      ∃ (L : ℝ) (P : Packing (Fin (k ^ 2 - m)) L L),
        0 ≤ L ∧ L ≤ k ∧ P.UsesAtMost 2 ∧ P.waste ≤ 9 * w := by
  obtain ⟨c,hc,bounds⟩ := two_orientation_below_bounds
  have grow : Tendsto (fun k : ℕ => c * Real.sqrt k) atTop atTop :=
    (tendsto_const_mul_atTop_of_pos hc).mpr
      (Real.tendsto_sqrt_atTop.comp tendsto_natCast_atTop_atTop)
  let d := min (1/2) (c/2)
  have hd : 0 < d := by unfold d; positivity
  refine ⟨d,hd,?_⟩
  filter_upwards [bounds,grow.eventually_ge_atTop 1,
    eventually_ge_atTop 1] with k below large hk
  intro m hm w
  have f : 0 ≤ max (Real.sqrt k) (((k : ℝ)*m)^(1/3 : ℝ)) := by positivity
  have m0 := Nat.cast_nonneg (α := ℝ) m
  have mw : w ≤ m := min_le_left ..
  have mk : (m : ℝ) ≤ k := by exact_mod_cast hm
  constructor
  · intro L P hl h
    have ge := P.waste_nonneg hl hl
    by_cases easy : (m : ℝ) ≤ 2*P.waste
    · exact (mul_le_mul (show d ≤ 1/2 from min_le_left ..) mw (le_min m0 f)
        (by norm_num)).trans (by linarith)
    have sq : m ≤ k^2 := hm.trans (Nat.le_pow (by decide : 0 < 2))
    have count : ((k^2-m : ℕ) : ℝ) = (k : ℝ)^2 - m := by rw [Nat.cast_sub sq,Nat.cast_pow]
    have eq : P.waste = L^2 - ((k : ℝ)^2 - m) := by
      rw [Packing.waste,Fintype.card_fin,count,pow_two L]
    have lt : L < k := by
      by_contra! z
      linarith [pow_le_pow_left₀ (Nat.cast_nonneg (α := ℝ) k) z 2]
    have hr := sub_pos.mpr lt
    have half : (k : ℝ) - L ≤ 1/2 := by
      by_contra! z
      obtain ⟨_,_,le⟩ := enlarge_below P hl lt h
      rw [min_eq_right z.le,count] at le
      have q := (below (r := 1/2) (by norm_num) le_rfl).1.trans le
      have one := large.trans ((mul_le_mul_of_nonneg_left (le_max_left ..) hc.le).trans q)
      linarith only [one,mk]
    have q := (below hr half).1
    rw [sub_sub_cancel] at q
    have lower := q.trans (orientationWaste_le hl P h)
    have rel : (m : ℝ) ≤ 4 * k * ((k : ℝ)-L) := by
      linarith only [eq,easy,sq_nonneg ((k : ℝ)-L)]
    have le := (show w ≤ _ from min_le_right ..).trans (deletion_scale hr rel)
    apply (mul_le_mul (show d ≤ c/2 from min_le_right ..) le (le_min m0 f) (by positivity)).trans
    linarith only [lower]
  · obtain ⟨L,hl,le,loss,P,h⟩ := two_orientation_deletions_upper hk hm
    refine ⟨L,P,hl,le,h,?_⟩
    rw [Packing.waste,Fintype.card_fin,← pow_two]
    apply loss.trans
    unfold w
    rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 9)]
    exact min_le_min (by linarith) le_rfl

end SquarePacking.WastedSpace
