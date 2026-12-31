-- Not `import SquarePacking`: a plain file importing the whole library maps more files than this
-- container's vm.max_map_count allows (see r1535_two_imports.py). These imports hold every
-- declaration named below.
import SquarePacking.SquareCovering
import SquarePacking.WastedSpace
import SquarePacking.WastedSpace.BelowInteger
import SquarePacking.WastedSpace.Transition
import SquarePacking.WastedSpace.Row
import SquarePacking.Deficiency
import SquarePacking.AddingSquares
import SquarePacking.Orientations

/-!
Mechanical readings of the covering definitions and theorems at 098ae00. Every `example`
below must elaborate against the built library. The file prints one line, the axioms of
the one theorem it proves at length (section U).
Each restates a definition or a claim of issue 1535 in terms a reader can check against
Mathlib alone, or instantiates it at a small or degenerate case.

  lake env lean r1535_instances.lean

The statements are this review's; the proofs only call the source's theorems.
-/

open SquarePacking SquarePacking.SquareCovering Filter Asymptotics Topology

noncomputable section

/-! ## D. What the definitions say -/

/-- D1. `N(L) ≤ n`, unfolded to Mathlib: there are `n` centres and `n` angles such that
every point of the closed square `[0,L]²` lies in some closed unit square. Centres and
angles are unrestricted reals, so tiles may turn, overlap and cross the walls. -/
example (L : ℝ) (hL : 0 ≤ L) (n : ℕ) : number ⊤ L ≤ n ↔
    ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ), ∀ x y : ℝ, 0 ≤ x → x ≤ L → 0 ≤ y → y ≤ L →
      ∃ i, |(x - (c i).1) * Real.cos (θ i) + (y - (c i).2) * Real.sin (θ i)| ≤ 1 / 2 ∧
           |-(x - (c i).1) * Real.sin (θ i) + (y - (c i).2) * Real.cos (θ i)| ≤ 1 / 2 := by
  rw [number_le_iff le_top hL, canCover_top]
  constructor
  · rintro ⟨t, h⟩
    refine ⟨fun i => (t i).center, fun i => (t i).angle, fun x y hx0 hx1 hy0 hy1 => ?_⟩
    obtain ⟨i, hi⟩ := h (x, y) ⟨⟨hx0, hx1⟩, hy0, hy1⟩
    refine ⟨i, ?_⟩
    simp [UnitSquare.closedTile, UnitSquare.coord] at hi
    simp only [abs_le]
    refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> linarith [hi.1.1, hi.1.2, hi.2.1, hi.2.2]
  · rintro ⟨c, θ, h⟩
    refine ⟨fun i => ⟨c i, θ i⟩, fun p hp => ?_⟩
    obtain ⟨i, hi⟩ := h p.1 p.2 hp.1.1 hp.1.2 hp.2.1 hp.2.2
    simp only [abs_le] at hi
    refine ⟨i, ?_⟩
    simp [UnitSquare.closedTile, UnitSquare.coord]
    refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> linarith [hi.1.1, hi.1.2, hi.2.1, hi.2.2]

/-- D2. The three-orientation count: the same, with a list of at most three values that
contains `4θ` modulo `2π` for every tile, chosen afresh for each cover. -/
example (L : ℝ) (hL : 0 ≤ L) (n : ℕ) : number 3 L ≤ n ↔
    ∃ t : Fin n → UnitSquare, (∀ p ∈ rect L L, ∃ i, p ∈ (t i).closedTile) ∧
      ∃ S : Finset Real.Angle, S.card ≤ 3 ∧ ∀ i, ((4 * (t i).angle : ℝ) : Real.Angle) ∈ S := by
  rw [number_le_iff (by norm_num : 1 ≤ (3 : ℕ∞)) hL]
  have key (t : Fin n → UnitSquare) : UsesAtMost t 3 ↔
      ∃ S : Finset Real.Angle, S.card ≤ 3 ∧ ∀ i, ((4 * (t i).angle : ℝ) : Real.Angle) ∈ S := by
    have h := usesAtMost_iff (tile := t) (j := 3)
    rw [Nat.cast_ofNat] at h
    exact h
  show (∃ t : Fin n → UnitSquare, Covers t (rect L L) ∧ UsesAtMost t 3) ↔ _
  exact exists_congr fun t => and_congr Iff.rfl (key t)

/-- D3. The minimum is attained: `N(L)` tiles do cover, for any budget of at least one. -/
example (L : ℝ) : CanCover ⊤ (number ⊤ L) L := number_attained le_top L

/-- D4. `C(L)` and `Π(k) − k²` are what the names say. -/
example (L : ℝ) : excess ⊤ L = (number ⊤ L : ℝ) - L ^ 2 := rfl
example (k : ℕ) : extra ⊤ k = (enlargement ⊤ k : ℝ) - (k : ℝ) ^ 2 := rfl

/-- D5. `Π(k)` is the least value of `N(k + ε)` over `ε > 0`, and it is the value of `N`
on a whole interval `(k, k + δ]`: the minimum over `ε` is expressed as a least element of
the image of `(0, ∞)`, and it is attained. -/
example (k : ℕ) : IsLeast ((fun ε : ℝ => number ⊤ (k + ε)) '' Set.Ioi 0) (enlargement ⊤ k) :=
  enlargement_isLeast ⊤ k
example (k : ℕ) : ∃ δ : ℝ, 0 < δ ∧ ∀ ε ∈ Set.Ioc 0 δ, number ⊤ (k + ε) = enlargement ⊤ k :=
  enlargement_stable le_top k

/-- D6. The constant is `20 / 3^(3/5)` with a real exponent, between 10.3456 and 10.3457. -/
example : Sharp.coefficient = 20 / (3 : ℝ) ^ (3 / 5 : ℝ) := rfl
example : (10.3456 : ℝ) < Sharp.coefficient ∧ Sharp.coefficient < 10.3457 := by
  have h := Sharp.coefficient_pow
  have p := Sharp.coefficient_pos
  constructor
  · by_contra hc
    have := pow_le_pow_left₀ p.le (not_lt.mp hc) 5
    rw [h] at this
    norm_num at this
  · by_contra hc
    have := pow_le_pow_left₀ (by norm_num) (not_lt.mp hc) 5
    rw [h] at this
    norm_num at this

/-- D7. The packing quantities in the comparisons are the library's packing definitions. -/
example (x : ℝ) : minimumWaste x = x * x - packingNumber x x := rfl
example (n : ℕ) : minimumSide n = sInf {x | 0 ≤ x ∧ Nonempty (Packing (Fin n) x x)} := rfl

/-! ## S. Small and degenerate cases -/

/-- S1. `N(1) = 1`, `N(2) = 4` with three orientations, `N(0) = 1`. -/
example : number ⊤ 1 = 1 := by
  simpa using number_integer (b := ⊤) le_top (k := 1) (by norm_num)
example : number 3 2 = 4 := by
  simpa using number_integer (b := 3) (by norm_num) (k := 2) (by norm_num)
example : number ⊤ 0 = 1 := number_zero le_top

/-- S2. Just above 1: `3 ≤ N(3/2) ≤ 4`, by area and by the grid. -/
example : 3 ≤ number ⊤ (3 / 2) ∧ number ⊤ (3 / 2) ≤ 4 := by
  constructor
  · have h := area_le_number (b := ⊤) le_top (L := 3 / 2) (by norm_num)
    have lt : (2 : ℝ) < number ⊤ (3 / 2) := lt_of_lt_of_le (by norm_num) h
    exact_mod_cast lt
  · have h := number_le_grid (b := ⊤) le_top (L := 3 / 2) (by norm_num)
    have c : ⌈(3 / 2 : ℝ)⌉₊ = 2 := by
      rw [Nat.ceil_eq_iff (by norm_num)]
      norm_num
    rw [c] at h
    exact h

/-- S3. `Π(1)` lies between 2 and 4, and `Π(0) = 1`: no junk value. -/
example : 2 ≤ enlargement ⊤ 1 ∧ enlargement ⊤ 1 ≤ 4 := by
  constructor
  · have h := sq_lt_enlargement (b := ⊤) le_top 1
    simp only [one_pow] at h
    exact h
  · simpa using enlargement_le_succ_sq (b := ⊤) le_top 1

/-- S4. At an integer side the excess, the gap and the profile vanish together, so the
order statement and the sharp law read `0 = 0` there. -/
example (k : ℕ) (hk : 0 < k) : excess ⊤ k = 0 ∧ profile k = 0 ∧ (⌈(k : ℝ)⌉₊ : ℝ) - k = 0 := by
  refine ⟨excess_integer le_top hk, profile_integer k, ?_⟩
  simp

/-- S5. Outside the theorems' range the definition degenerates, as any such definition
does: a negative side is covered by no tile, so the "excess" is negative. Every theorem
of record assumes `1 ≤ L` or is stated at infinity. -/
example : number ⊤ (-1) = 0 := by
  apply Nat.eq_zero_of_le_zero
  apply CanCover.number_le
  refine ⟨Fin.elim0, ?_, usesAtMost_top _⟩
  intro p hp
  exact absurd (hp.1.1.trans hp.1.2) (by norm_num)

/-- S6. An orientation budget of zero admits no cover of a nonempty square, and the
infimum of the empty set of counts is the junk value 0. Every theorem of record assumes
`1 ≤ b` or fixes `b = 3` or `b = ⊤`. -/
example : number 0 1 = 0 := by
  have empty : {n | CanCover 0 n 1} = ∅ := by
    rw [Set.eq_empty_iff_forall_notMem]
    rintro n ⟨t, c, u⟩
    obtain ⟨i, -⟩ := c (0, 0) (by simp [rect])
    have r : (Set.range fun i => orientation (t i).angle) = ∅ := by
      simpa [UsesAtMost] using u
    exact (Set.range_eq_empty_iff.mp r).false i
  simp [number, empty]

/-! ## C. The claims of issue 1535 in elementary form -/

/-- (a) For every real `L ≥ 1`, at most three orientations cover `[0,L]²` with at most
`L² + 614400 L^(3/5)` tiles. -/
example (L : ℝ) (hL : 1 ≤ L) : (number 3 L : ℝ) ≤ L ^ 2 + 614400 * L ^ (3 / 5 : ℝ) := by
  have h := excess_three_fifths_upper (b := 3) le_rfl hL
  unfold excess at h
  linarith

/-- (b) There are constants `c, C > 0` and a threshold beyond which
`c · profile L ≤ C(L) ≤ C · profile L` for every real `L`, integers included. -/
example : ∃ c > (0 : ℝ), ∃ C > (0 : ℝ), ∀ᶠ L : ℝ in atTop,
    c * profile L ≤ excess ⊤ L ∧ excess ⊤ L ≤ C * profile L := by
  obtain ⟨C, hC, low⟩ := profile_lower
  refine ⟨1 / C, by positivity, 3000000000000, by norm_num, ?_⟩
  filter_upwards [eventually_ge_atTop (10 ^ 80 : ℝ)] with L hL
  have one : (1 : ℝ) ≤ L := le_trans (by norm_num) hL
  refine ⟨?_, profile_upper hL⟩
  rw [one_div, inv_mul_le_iff₀ hC]
  exact low (b := ⊤) le_top one

/-- (b) The three ranges of the profile, for `L ≥ 1` and `Δ = ⌈L⌉ − L`. -/
example (L : ℝ) (hL : 1 ≤ L) (h : (⌈L⌉₊ : ℝ) - L ≤ L ^ (-(5 / 8) : ℝ)) :
    profile L = L * ((⌈L⌉₊ : ℝ) - L) :=
  Profile.first (zero_lt_one.trans_le hL) (sub_nonneg.mpr (Nat.le_ceil L)) h
example (L : ℝ) (hL : 1 ≤ L) (h : L ^ (-(3 / 7) : ℝ) ≤ (⌈L⌉₊ : ℝ) - L) :
    profile L = L ^ (3 / 5 : ℝ) * ((⌈L⌉₊ : ℝ) - L) ^ (2 / 5 : ℝ) :=
  Profile.last hL h

/-- (c) For every `ε > 0`, eventually in the real side `L`,
`|C(L) − K L^(3/5) Δ^(2/5)| ≤ ε L^(3/5)`. -/
example (ε : ℝ) (hε : 0 < ε) : ∀ᶠ L : ℝ in atTop,
    |excess ⊤ L - 20 / (3 : ℝ) ^ (3 / 5 : ℝ) *
      (L ^ (3 / 5 : ℝ) * ((⌈L⌉₊ : ℝ) - L) ^ (2 / 5 : ℝ))| ≤ ε * L ^ (3 / 5 : ℝ) := by
  filter_upwards [sharp_additive.def hε, eventually_ge_atTop (0 : ℝ)] with L h h0
  rw [Real.norm_eq_abs, Real.norm_of_nonneg (by positivity)] at h
  exact h

/-- (e) `(Π(k) − k²) / k^(3/5)` tends to `20 / 3^(3/5)`. -/
example : Tendsto (fun k : ℕ => ((enlargement ⊤ k : ℝ) - (k : ℝ) ^ 2) / (k : ℝ) ^ (3 / 5 : ℝ))
    atTop (𝓝 (20 / (3 : ℝ) ^ (3 / 5 : ℝ))) := extra_limit

/-- (e) The conjecture `Π(k) − k² = Θ(√k)` fails, for unrestricted covers. -/
example : ¬ (extra ⊤ =Θ[atTop] fun k : ℕ => √(k : ℝ)) :=
  fun h => extra_not_sqrt le_top h.1

/-- (e) In elementary form: no constant `C` has `Π(k) − k² ≤ C √k` for all large `k`. -/
example : ¬ ∃ C : ℝ, ∀ᶠ k : ℕ in atTop, (enlargement ⊤ k : ℝ) - (k : ℝ) ^ 2 ≤ C * √(k : ℝ) := by
  rintro ⟨C, h⟩
  apply extra_not_sqrt (b := ⊤) le_top
  apply IsBigO.of_bound C
  filter_upwards [h] with k hk
  rw [Real.norm_of_nonneg (zero_le_one.trans (one_le_extra le_top k)),
    Real.norm_of_nonneg (Real.sqrt_nonneg _)]
  exact hk

/-- (e) The same for every reading of "side `k + ε`": whatever positive increments
`ε k` are chosen, `N(k + ε k) − k²` is not `O(√k)`. -/
example (ε : ℕ → ℝ) (hε : ∀ k, 0 < ε k) :
    ¬ (fun k : ℕ => (number ⊤ (k + ε k) : ℝ) - (k : ℝ) ^ 2) =O[atTop] (fun k : ℕ => √(k : ℝ)) := by
  intro h
  apply extra_not_sqrt (b := ⊤) le_top
  refine IsBigO.trans (IsBigO.of_bound 1 ?_) h
  filter_upwards with k
  have h1 : (1 : ℝ) ≤ extra ⊤ k := one_le_extra le_top k
  have h2 : (enlargement ⊤ k : ℝ) ≤ number ⊤ (k + ε k) := by
    exact_mod_cast enlargement_le ⊤ k (hε k)
  have h3 : extra ⊤ k ≤ (number ⊤ (k + ε k) : ℝ) - (k : ℝ) ^ 2 := by
    unfold extra
    linarith
  rw [Real.norm_of_nonneg (by linarith), Real.norm_of_nonneg (by linarith), one_mul]
  exact h3

/-- (e) The lower half of the conjecture is true: `Π(k) − k² ≥ c √k` for all `k ≥ 1`. -/
example : ∃ c > (0 : ℝ), ∀ k : ℕ, 1 ≤ k → c * √(k : ℝ) ≤ (enlargement ⊤ k : ℝ) - (k : ℝ) ^ 2 := by
  obtain ⟨c, hc, h⟩ := extra_sqrt_lower
  exact ⟨c, hc, fun k hk => h (b := ⊤) le_top hk⟩

/-! ## U. Claim (d) in uniform form

The source states the comparison along sequences `k + r k`. The issue states it
"uniformly away from the integers". The two are equivalent, and this derives the uniform
form from `relative_comparison` and `excess_three_fifths_upper`: for fixed `δ` and `ε`,
eventually in `k`, every fractional part `r ∈ [δ, 1 − δ]` has
`|W(k + r) − C(k + r)| ≤ ε C(k + r)`. -/
theorem r1535_uniform_comparison (δ : ℝ) (hδ : 0 < δ) (hδ2 : δ ≤ 1 / 2) (ε : ℝ) (hε : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, ∀ r ∈ Set.Icc δ (1 - δ),
      |minimumWaste (k + r) - excess ⊤ (k + r)| ≤ ε * excess ⊤ (k + r) := by
  classical
  by_contra hne
  rw [not_eventually] at hne
  let bad (k : ℕ) (r : ℝ) : Prop := r ∈ Set.Icc δ (1 - δ) ∧
    ¬ |minimumWaste (k + r) - excess ⊤ (k + r)| ≤ ε * excess ⊤ (k + r)
  let r (k : ℕ) : ℝ := if h : ∃ r, bad k r then h.choose else 1 / 2
  have mem (k : ℕ) : r k ∈ Set.Icc δ (1 - δ) := by
    by_cases h : ∃ r, bad k r
    · have e : r k = h.choose := by simp [r, h]
      rw [e]
      exact h.choose_spec.1
    · have e : r k = 1 / 2 := by simp [r, h]
      rw [e]
      constructor <;> linarith
  have hr : ∀ᶠ k : ℕ in atTop, r k ∈ Set.Ioo (0 : ℝ) 1 :=
    Eventually.of_forall fun k => ⟨hδ.trans_le (mem k).1, by linarith [(mem k).2]⟩
  have grow : Tendsto (fun k : ℕ => (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop :=
    (tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 3 / 7)).comp tendsto_natCast_atTop_atTop
  have apart : Tendsto (fun k : ℕ => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop := by
    refine tendsto_atTop_mono (fun k => ?_) (grow.const_mul_atTop hδ)
    exact mul_le_mul_of_nonneg_right (by linarith [(mem k).2]) (by positivity)
  have cmp := relative_comparison hr apart
  have lim : Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ)) atTop atTop :=
    (tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 2 / 5)).comp tendsto_natCast_atTop_atTop
  have small : ∀ᶠ k : ℕ in atTop, excess ⊤ (k + r k) ≤ 2 * k * r k + r k ^ 2 := by
    filter_upwards [lim.eventually (eventually_ge_atTop (614400 / δ)), eventually_ge_atTop 1]
      with k big hk
    have k1 : (1 : ℝ) ≤ k := by exact_mod_cast hk
    have kp : (0 : ℝ) < k := by linarith
    have L1 : (1 : ℝ) ≤ k + r k := by linarith [(mem k).1]
    have up := excess_three_fifths_upper (b := ⊤) le_top L1
    have two : (2 : ℝ) ^ (3 / 5 : ℝ) ≤ 2 := by
      calc (2 : ℝ) ^ (3 / 5 : ℝ) ≤ 2 ^ (1 : ℝ) :=
            Real.rpow_le_rpow_of_exponent_le (by norm_num) (by norm_num)
        _ = 2 := Real.rpow_one 2
    have h1 : ((k : ℝ) + r k) ^ (3 / 5 : ℝ) ≤ 2 * (k : ℝ) ^ (3 / 5 : ℝ) := by
      have le : (k : ℝ) + r k ≤ 2 * k := by linarith [(mem k).2]
      calc ((k : ℝ) + r k) ^ (3 / 5 : ℝ) ≤ (2 * (k : ℝ)) ^ (3 / 5 : ℝ) :=
            Real.rpow_le_rpow (by positivity) le (by norm_num)
        _ = 2 ^ (3 / 5 : ℝ) * (k : ℝ) ^ (3 / 5 : ℝ) := Real.mul_rpow (by norm_num) kp.le
        _ ≤ 2 * (k : ℝ) ^ (3 / 5 : ℝ) := mul_le_mul_of_nonneg_right two (by positivity)
    have split : (k : ℝ) ^ (3 / 5 : ℝ) * (k : ℝ) ^ (2 / 5 : ℝ) = k := by
      rw [← Real.rpow_add kp]
      norm_num
    have big' : 614400 ≤ δ * (k : ℝ) ^ (2 / 5 : ℝ) := by
      rw [div_le_iff₀ hδ] at big
      rw [mul_comm]
      exact big
    have p : 0 ≤ (k : ℝ) ^ (3 / 5 : ℝ) := by positivity
    have key : 614400 * (2 * (k : ℝ) ^ (3 / 5 : ℝ)) ≤ 2 * δ * k := by
      calc 614400 * (2 * (k : ℝ) ^ (3 / 5 : ℝ)) = 2 * (614400 * (k : ℝ) ^ (3 / 5 : ℝ)) := by ring
        _ ≤ 2 * (δ * (k : ℝ) ^ (2 / 5 : ℝ) * (k : ℝ) ^ (3 / 5 : ℝ)) := by
            have := mul_le_mul_of_nonneg_right big' p
            linarith
        _ = 2 * δ * ((k : ℝ) ^ (3 / 5 : ℝ) * (k : ℝ) ^ (2 / 5 : ℝ)) := by ring
        _ = 2 * δ * k := by rw [split]
    have rk : 2 * δ * (k : ℝ) ≤ 2 * k * r k := by
      have := mul_le_mul_of_nonneg_left (mem k).1 (by positivity : (0 : ℝ) ≤ 2 * k)
      linarith
    have chain : excess ⊤ (k + r k) ≤ 614400 * (2 * (k : ℝ) ^ (3 / 5 : ℝ)) :=
      up.trans (mul_le_mul_of_nonneg_left h1 (by norm_num))
    linarith [sq_nonneg (r k)]
  obtain ⟨k, hbad, hgood, hsmall⟩ :=
    (hne.and_eventually ((cmp.isLittleO.def hε).and small)).exists
  have hex : ∃ r, bad k r := by
    by_contra hno
    apply hbad
    intro r hr
    by_contra hb
    exact hno ⟨r, hr, hb⟩
  have hrk : bad k (r k) := by
    have e : r k = hex.choose := by simp [r, hex]
    rw [e]
    exact hex.choose_spec
  apply hrk.2
  have pos : 0 ≤ excess ⊤ (k + r k) :=
    excess_nonneg le_top (add_nonneg (Nat.cast_nonneg k) (hδ.le.trans (mem k).1))
  simp only [Pi.sub_apply] at hgood
  rw [min_eq_right hsmall, Real.norm_eq_abs, Real.norm_of_nonneg pos] at hgood
  exact hgood

/-- (e) The disproof holds for one orientation and for three, as for unrestricted covers. -/
example : ¬ extra 1 =O[atTop] (fun k : ℕ => √(k : ℝ)) := extra_not_sqrt le_rfl
example : ¬ extra 3 =O[atTop] (fun k : ℕ => √(k : ℝ)) := extra_not_sqrt (by norm_num)

/-- (e) The lower half of the conjectured order is true: `Π(k) − k² ≥ c √k`. -/
example : ∃ c > (0 : ℝ), ∀ k : ℕ, 1 ≤ k → c * √(k : ℝ) ≤ extra ⊤ k := by
  obtain ⟨c, hc, h⟩ := extra_sqrt_lower
  exact ⟨c, hc, fun k hk => h (b := ⊤) le_top hk⟩

end

#print axioms r1535_uniform_comparison
