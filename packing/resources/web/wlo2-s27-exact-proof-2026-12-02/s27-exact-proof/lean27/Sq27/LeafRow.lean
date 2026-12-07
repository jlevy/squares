import Sq27.LeafIv
import Sq27.RowBound

/-!
Soundness of the row test of `SqLeaf27` (`kOk`, `heightOk`, `rowChordsOk`): if the test accepts the
boxes of a row of four tiles, then every row of tiles in the boxes satisfies the chord conditions of
`S27Endpoint.projected_row_support` at some height `v`.
-/

namespace Sq27

open SqLeaf27 S27Endpoint

/-- The test `kOk` for one tile of the row, in terms of the real numbers that it bounds: the
offsets `(X, Y)` of the tile in the frame of the anchor, the sine `S` and the cosine `C` of its angle
relative to the anchor. -/
theorem kOk_sound {h : Rat} {k : Cons} (hk : kOk h k = true) {X Y C S : ℝ}
    (hX : Iv.Mem k.tx X) (hY : Iv.Mem k.ty Y) (hS : |S| ≤ (k.rs : ℝ)) (hC : (k.rc : ℝ) ≤ C) :
    99 / 100 ≤ C ∧ |(Y - (h : ℝ)) / C| + |S| / 2 < 1 / 2 ∧
      |X + (Y - (h : ℝ)) * S / C + (k.i : ℝ)| ≤ 1 / 4 := by
  simp only [kOk, Bool.and_eq_true, decide_eq_true_eq] at hk
  obtain ⟨⟨⟨⟨hrc99, hrcpos⟩, hclr⟩, hlo⟩, hhi⟩ := hk
  have hrc99' : (99 : ℝ) / 100 ≤ (k.rc : ℝ) := by
    have := (Rat.cast_le (K := ℝ)).2 hrc99
    push_cast at this
    exact this
  have hrcpos' : (0 : ℝ) < (k.rc : ℝ) := by exact_mod_cast hrcpos
  have hCpos : 0 < C := lt_of_lt_of_le hrcpos' hC
  have hrs0 : (0 : ℝ) ≤ (k.rs : ℝ) := (abs_nonneg _).trans hS
  have hoff := Iv.sub_mem hY (Iv.pt_mem h)
  have hA := Iv.abs_le_absMax hoff
  refine ⟨le_trans hrc99' hC, ?_, ?_⟩
  · have hclr' : (((k.ty.sub (Iv.pt h)).absMax : Rat) : ℝ) / (k.rc : ℝ) + (k.rs : ℝ) / 2 < 1 / 2 := by
      have := (Rat.cast_lt (K := ℝ)).2 hclr
      push_cast at this
      exact this
    have h1 : |(Y - (h : ℝ)) / C| ≤ (((k.ty.sub (Iv.pt h)).absMax : Rat) : ℝ) / (k.rc : ℝ) := by
      rw [abs_div, abs_of_pos hCpos]
      calc |Y - (h : ℝ)| / C ≤ |Y - (h : ℝ)| / (k.rc : ℝ) :=
            div_le_div_of_nonneg_left (abs_nonneg _) hrcpos' hC
        _ ≤ _ := div_le_div_of_nonneg_right hA hrcpos'.le
    linarith
  · have hratio : Iv.Mem ⟨-(k.rs / k.rc), k.rs / k.rc⟩ (S / C) := by
      have h1 : |S / C| ≤ (k.rs : ℝ) / (k.rc : ℝ) := by
        rw [abs_div, abs_of_pos hCpos]
        calc |S| / C ≤ (k.rs : ℝ) / C := div_le_div_of_nonneg_right hS hCpos.le
          _ ≤ (k.rs : ℝ) / (k.rc : ℝ) := div_le_div_of_nonneg_left hrs0 hrcpos' hC
      have h2 := abs_le.1 h1
      refine ⟨?_, ?_⟩
      · push_cast; linarith [h2.1]
      · push_cast; linarith [h2.2]
    have hm := Iv.add_mem hX (Iv.mul_mem hoff hratio)
    have hlo' : -(1 / 4 : ℝ) ≤ (((k.tx.add ((k.ty.sub (Iv.pt h)).mul
        ⟨-(k.rs / k.rc), k.rs / k.rc⟩)).lo : Rat) : ℝ) + (k.i : ℝ) := by
      have := (Rat.cast_le (K := ℝ)).2 hlo
      push_cast at this
      exact this
    have hhi' : (((k.tx.add ((k.ty.sub (Iv.pt h)).mul ⟨-(k.rs / k.rc), k.rs / k.rc⟩)).hi : Rat) : ℝ)
        + (k.i : ℝ) ≤ 1 / 4 := by
      have := (Rat.cast_le (K := ℝ)).2 hhi
      push_cast at this
      exact this
    have e : (Y - (h : ℝ)) * S / C = (Y - (h : ℝ)) * (S / C) := mul_div_assoc _ _ _
    rw [e, abs_le]
    constructor <;> linarith [hm.1, hm.2]

/-- The data of `consOf`: for the anchor `(c0, s0)` and the tile `(ci, si)` with offset `(DX, DY)`,
the offsets and the relative angle lie in the intervals and bounds that `consOf` computes. -/
theorem consOf_sound {sine dx dy : Iv} {smax tmax : Rat} {i : Nat}
    {c0 s0 ci si DX DY : ℝ} (u0 : c0 ^ 2 + s0 ^ 2 = 1) (ui : ci ^ 2 + si ^ 2 = 1)
    (c0n : 0 ≤ c0) (cin : 0 ≤ ci) (hs0 : |s0| ≤ (smax : ℝ)) (hsi : |si| ≤ (tmax : ℝ))
    (hsine : Iv.Mem sine s0) (hDX : Iv.Mem dx DX) (hDY : Iv.Mem dy DY)
    (hsm : (smax : ℝ) ≤ 1 / 10)
    (hrc : (0 : ℝ) < (consOf ⟨1 - smax * smax, 1⟩ sine smax i dx dy tmax).rc) :
    Iv.Mem (consOf ⟨1 - smax * smax, 1⟩ sine smax i dx dy tmax).tx (c0 * DX + s0 * DY) ∧
    Iv.Mem (consOf ⟨1 - smax * smax, 1⟩ sine smax i dx dy tmax).ty (-s0 * DX + c0 * DY) ∧
    |c0 * si - s0 * ci| ≤ ((consOf ⟨1 - smax * smax, 1⟩ sine smax i dx dy tmax).rs : ℝ) ∧
    ((consOf ⟨1 - smax * smax, 1⟩ sine smax i dx dy tmax).rc : ℝ) ≤ c0 * ci + s0 * si := by
  have hsmax0 : 0 ≤ (smax : ℝ) := (abs_nonneg _).trans hs0
  have htmax0 : 0 ≤ (tmax : ℝ) := (abs_nonneg _).trans hsi
  have hc0le : c0 ≤ 1 := by nlinarith [sq_nonneg s0]
  have hcile : ci ≤ 1 := by nlinarith [sq_nonneg si]
  have hs0sq : s0 ^ 2 ≤ (smax : ℝ) ^ 2 := by
    have := sq_abs s0
    nlinarith [abs_nonneg s0]
  have hsisq : si ^ 2 ≤ (tmax : ℝ) ^ 2 := by
    have := sq_abs si
    nlinarith [abs_nonneg si]
  have hc0lo : 1 - (smax : ℝ) * smax ≤ c0 := by nlinarith [mul_nonneg c0n (sub_nonneg.2 hc0le)]
  have hcilo : 1 - (tmax : ℝ) * tmax ≤ ci := by nlinarith [mul_nonneg cin (sub_nonneg.2 hcile)]
  have hc0mem : Iv.Mem ⟨1 - smax * smax, 1⟩ c0 := ⟨by simpa using hc0lo, by simpa using hc0le⟩
  refine ⟨Iv.add_mem (Iv.mul_mem hc0mem hDX) (Iv.mul_mem hsine hDY), ?_, ?_, ?_⟩
  · show Iv.Mem (((⟨1 - smax * smax, 1⟩ : Iv).mul dy).sub (sine.mul dx)) _
    have := Iv.sub_mem (Iv.mul_mem hc0mem hDY) (Iv.mul_mem hsine hDX)
    have e : -s0 * DX + c0 * DY = c0 * DY - s0 * DX := by ring
    rw [e]
    exact this
  · have h1 : |c0 * si| ≤ tmax := by
      rw [abs_mul, abs_of_nonneg c0n]
      calc c0 * |si| ≤ 1 * tmax := mul_le_mul hc0le hsi (abs_nonneg _) zero_le_one
        _ = tmax := one_mul _
    have h2 : |s0 * ci| ≤ smax := by
      rw [abs_mul, abs_of_nonneg cin]
      calc |s0| * ci ≤ smax * 1 := mul_le_mul hs0 hcile cin hsmax0
        _ = smax := mul_one _
    have := abs_sub (c0 * si) (s0 * ci)
    simp only [consOf]
    push_cast
    linarith
  · have hrc' := hrc
    simp only [consOf] at hrc' ⊢
    push_cast at hrc' ⊢
    -- the relative cosine
    have hq : 0 ≤ 1 - (tmax : ℝ) * tmax := by
      by_contra hneg
      rw [not_le] at hneg
      have h1 : 0 < 1 - (smax : ℝ) * smax := by nlinarith
      nlinarith [mul_nonneg hsmax0 htmax0, mul_nonpos_of_nonneg_of_nonpos h1.le hneg.le]
    have hss : |s0 * si| ≤ (smax : ℝ) * tmax := by
      rw [abs_mul]; exact mul_le_mul hs0 hsi (abs_nonneg _) hsmax0
    have hcc : (1 - (smax : ℝ) * smax) * (1 - tmax * tmax) ≤ c0 * ci :=
      mul_le_mul hc0lo hcilo hq c0n
    have := (abs_le.1 hss).1
    simpa using (by linarith : (1 - (smax : ℝ) * smax) * (1 - tmax * tmax) - smax * tmax ≤
      c0 * ci + s0 * si)

/-- `one_tile`: the three conditions for one tile `i` of the row, from `kOk` for `consOf`. -/
theorem tile_ok {sine dx dy : Iv} {smax tmax : Rat} {i : Nat} {h : Rat}
    (hk : kOk h (consOf ⟨1 - smax * smax, 1⟩ sine smax i dx dy tmax) = true)
    {c0 s0 ci si DX DY : ℝ} (u0 : c0 ^ 2 + s0 ^ 2 = 1) (ui : ci ^ 2 + si ^ 2 = 1)
    (c0n : 0 ≤ c0) (cin : 0 ≤ ci) (hs0 : |s0| ≤ (smax : ℝ)) (hsi : |si| ≤ (tmax : ℝ))
    (hsine : Iv.Mem sine s0) (hDX : Iv.Mem dx DX) (hDY : Iv.Mem dy DY)
    (hsm : (smax : ℝ) ≤ 1 / 10) :
    99 / 100 ≤ c0 * ci + s0 * si ∧
    |((-s0 * DX + c0 * DY) - (h : ℝ)) / (c0 * ci + s0 * si)| + |c0 * si - s0 * ci| / 2 < 1 / 2 ∧
    |(c0 * DX + s0 * DY) + ((-s0 * DX + c0 * DY) - (h : ℝ)) * (c0 * si - s0 * ci) /
        (c0 * ci + s0 * si) + (i : ℝ)| ≤ 1 / 4 := by
  have hrcpos : (0 : ℝ) < (consOf ⟨1 - smax * smax, 1⟩ sine smax i dx dy tmax).rc := by
    simp only [kOk, Bool.and_eq_true, decide_eq_true_eq] at hk
    have := hk.1.1.1.2
    exact_mod_cast this
  obtain ⟨hX, hY, hS, hC⟩ := consOf_sound u0 ui c0n cin hs0 hsi hsine hDX hDY hsm hrcpos
  exact kOk_sound hk hX hY hS hC

theorem heights_range {h : Rat} (hh : h ∈ heights) : 1 / 4 ≤ h ∧ h ≤ 7 / 20 := by
  simp only [heights, List.mem_append, List.mem_cons, List.not_mem_nil, or_false,
    List.mem_map, List.mem_range] at hh
  rcases hh with (rfl | rfl | rfl) | ⟨j, hj, rfl⟩
  · norm_num
  · norm_num
  · norm_num
  · have h1 : (0 : Rat) ≤ (j : Rat) := Nat.cast_nonneg j
    have h2 : (j : Rat) ≤ 98 := by exact_mod_cast Nat.lt_succ_iff.mp hj
    push_cast
    constructor <;> linarith

/-- A height that the test accepts, for the sine interval `sine` of the anchor. -/
theorem search_sound {a o1 o2 o3 : Corner} {sine : Iv}
    (hs : heightSearch a.tmax
      [consOf ⟨1 - a.tmax * a.tmax, 1⟩ sine a.tmax 1 (o1.U.sub a.U) (o1.V.sub a.V) o1.tmax,
       consOf ⟨1 - a.tmax * a.tmax, 1⟩ sine a.tmax 2 (o2.U.sub a.U) (o2.V.sub a.V) o2.tmax,
       consOf ⟨1 - a.tmax * a.tmax, 1⟩ sine a.tmax 3 (o3.U.sub a.U) (o3.V.sub a.V) o3.tmax] = true)
    (F : Fin 4 → Tile)
    (unit : ∀ i, (F i).c ^ 2 + (F i).s ^ 2 = 1) (cpos : ∀ i, 0 ≤ (F i).c)
    (t0 : |(F 0).s| ≤ (a.tmax : ℝ)) (t1 : |(F 1).s| ≤ (o1.tmax : ℝ))
    (t2 : |(F 2).s| ≤ (o2.tmax : ℝ)) (t3 : |(F 3).s| ≤ (o3.tmax : ℝ))
    (hsine : Iv.Mem sine (F 0).s)
    (d1 : Iv.Mem (o1.U.sub a.U) ((F 1).x - (F 0).x) ∧ Iv.Mem (o1.V.sub a.V) ((F 1).y - (F 0).y))
    (d2 : Iv.Mem (o2.U.sub a.U) ((F 2).x - (F 0).x) ∧ Iv.Mem (o2.V.sub a.V) ((F 2).y - (F 0).y))
    (d3 : Iv.Mem (o3.U.sub a.U) ((F 3).x - (F 0).x) ∧ Iv.Mem (o3.V.sub a.V) ((F 3).y - (F 0).y)) :
    ∃ v : ℝ, 1 / 2 - v ∈ Set.Icc (3 / 20 : ℝ) (1 / 4) ∧
      |(F 0).s| ≤ (12 / 25) * (59 / 100) * (1 / 2 - v) ∧
      (∀ i, 99 / 100 ≤ (relative (F i) (F 0)).c) ∧
      (∀ i, |((relative (F i) (F 0)).y - v) / (relative (F i) (F 0)).c|
        + |(relative (F i) (F 0)).s| / 2 < 1 / 2) ∧
      (∀ i, |(relative (F i) (F 0)).x + ((relative (F i) (F 0)).y - v) * (relative (F i) (F 0)).s /
        (relative (F i) (F 0)).c + (i.val : ℝ)| ≤ 1 / 4) := by
  simp only [heightSearch, List.any_eq_true] at hs
  obtain ⟨h, hh, hok⟩ := hs
  simp only [heightOk, Bool.and_eq_true, decide_eq_true_eq, List.all_cons, List.all_nil,
    Bool.and_true] at hok
  obtain ⟨hsw, hk1, hk2, hk3⟩ := hok
  obtain ⟨hlo, hhi⟩ := heights_range hh
  have hlo' : (1 / 4 : ℝ) ≤ (h : ℝ) := by
    have := (Rat.cast_le (K := ℝ)).2 hlo
    push_cast at this
    exact this
  have hhi' : (h : ℝ) ≤ 7 / 20 := by
    have := (Rat.cast_le (K := ℝ)).2 hhi
    push_cast at this
    exact this
  have hsw' : (a.tmax : ℝ) ≤ 12 / 25 * (59 / 100) * (1 / 2 - (h : ℝ)) := by
    have := (Rat.cast_le (K := ℝ)).2 hsw
    push_cast at this
    exact this
  have hsm : (a.tmax : ℝ) ≤ 1 / 10 := by linarith
  have hu0 := unit 0
  have hanchor : relative (F 0) (F 0) = ⟨0, 0, 1, 0⟩ := relative_self (F 0) hu0
  have tile (i : Fin 4) (hi : i ≠ 0) (o : Corner) (idx : Nat) (hidx : (i.val : ℝ) = idx)
      (hk : kOk h (consOf ⟨1 - a.tmax * a.tmax, 1⟩ sine a.tmax idx (o.U.sub a.U) (o.V.sub a.V) o.tmax)
        = true)
      (ti : |(F i).s| ≤ (o.tmax : ℝ))
      (d : Iv.Mem (o.U.sub a.U) ((F i).x - (F 0).x) ∧ Iv.Mem (o.V.sub a.V) ((F i).y - (F 0).y)) :
      99 / 100 ≤ (relative (F i) (F 0)).c ∧
      |((relative (F i) (F 0)).y - (h : ℝ)) / (relative (F i) (F 0)).c|
        + |(relative (F i) (F 0)).s| / 2 < 1 / 2 ∧
      |(relative (F i) (F 0)).x + ((relative (F i) (F 0)).y - (h : ℝ)) * (relative (F i) (F 0)).s /
        (relative (F i) (F 0)).c + (i.val : ℝ)| ≤ 1 / 4 := by
    rw [hidx]
    exact tile_ok hk hu0 (unit i) (cpos 0) (cpos i) t0 ti hsine d.1 d.2 hsm
  refine ⟨h, ⟨by linarith, by linarith⟩, by linarith, ?_, ?_, ?_⟩
  · intro i
    fin_cases i
    · show 99 / 100 ≤ (relative (F 0) (F 0)).c
      rw [hanchor]; norm_num
    · exact (tile 1 (by decide) o1 1 (by simp) hk1 t1 d1).1
    · exact (tile 2 (by decide) o2 2 (by simp) hk2 t2 d2).1
    · exact (tile 3 (by decide) o3 3 (by simp) hk3 t3 d3).1
  · intro i
    fin_cases i
    · show |((relative (F 0) (F 0)).y - (h : ℝ)) / (relative (F 0) (F 0)).c|
        + |(relative (F 0) (F 0)).s| / 2 < 1 / 2
      rw [hanchor]
      simp only [zero_sub, abs_neg, div_one, abs_zero, zero_div, add_zero]
      rw [abs_of_nonneg (by linarith)]
      linarith
    · exact (tile 1 (by decide) o1 1 (by simp) hk1 t1 d1).2.1
    · exact (tile 2 (by decide) o2 2 (by simp) hk2 t2 d2).2.1
    · exact (tile 3 (by decide) o3 3 (by simp) hk3 t3 d3).2.1
  · intro i
    fin_cases i
    · show |(relative (F 0) (F 0)).x + ((relative (F 0) (F 0)).y - (h : ℝ)) * (relative (F 0) (F 0)).s /
        (relative (F 0) (F 0)).c + (((0 : Fin 4).val : ℕ) : ℝ)| ≤ 1 / 4
      rw [hanchor]
      simp
    · exact (tile 1 (by decide) o1 1 (by simp) hk1 t1 d1).2.2
    · exact (tile 2 (by decide) o2 2 (by simp) hk2 t2 d2).2.2
    · exact (tile 3 (by decide) o3 3 (by simp) hk3 t3 d3).2.2

/-- **The row test is sound.**  A row of four tiles in the boxes that `rowChordsOk` accepts has, at some
chord height `v`, the conditions of `S27Endpoint.projected_row_support`. -/
theorem rowChordsOk_sound {a o1 o2 o3 : Corner} (h : rowChordsOk a o1 o2 o3 = true)
    (F : Fin 4 → Tile)
    (unit : ∀ i, (F i).c ^ 2 + (F i).s ^ 2 = 1) (cpos : ∀ i, 0 ≤ (F i).c)
    (t0 : |(F 0).s| ≤ (a.tmax : ℝ)) (t1 : |(F 1).s| ≤ (o1.tmax : ℝ))
    (t2 : |(F 2).s| ≤ (o2.tmax : ℝ)) (t3 : |(F 3).s| ≤ (o3.tmax : ℝ))
    (d1 : Iv.Mem (o1.U.sub a.U) ((F 1).x - (F 0).x) ∧ Iv.Mem (o1.V.sub a.V) ((F 1).y - (F 0).y))
    (d2 : Iv.Mem (o2.U.sub a.U) ((F 2).x - (F 0).x) ∧ Iv.Mem (o2.V.sub a.V) ((F 2).y - (F 0).y))
    (d3 : Iv.Mem (o3.U.sub a.U) ((F 3).x - (F 0).x) ∧ Iv.Mem (o3.V.sub a.V) ((F 3).y - (F 0).y)) :
    ∃ v : ℝ, 1 / 2 - v ∈ Set.Icc (3 / 20 : ℝ) (1 / 4) ∧
      |(F 0).s| ≤ (12 / 25) * (59 / 100) * (1 / 2 - v) ∧
      (∀ i, 99 / 100 ≤ (relative (F i) (F 0)).c) ∧
      (∀ i, |((relative (F i) (F 0)).y - v) / (relative (F i) (F 0)).c|
        + |(relative (F i) (F 0)).s| / 2 < 1 / 2) ∧
      (∀ i, |(relative (F i) (F 0)).x + ((relative (F i) (F 0)).y - v) * (relative (F i) (F 0)).s /
        (relative (F i) (F 0)).c + (i.val : ℝ)| ≤ 1 / 4) := by
  have hs0 := abs_le.1 t0
  simp only [rowChordsOk, Bool.or_eq_true, Bool.and_eq_true] at h
  rcases h with hfull | ⟨hneg, hpos⟩
  · exact search_sound hfull F unit cpos t0 t1 t2 t3
      (sine := ⟨-a.tmax, a.tmax⟩) ⟨by simpa using hs0.1, by simpa using hs0.2⟩ d1 d2 d3
  · rcases le_total (F 0).s 0 with hle | hge
    · exact search_sound hneg F unit cpos t0 t1 t2 t3
        (sine := ⟨-a.tmax, 0⟩) ⟨by simpa using hs0.1, by simpa using hle⟩ d1 d2 d3
    · exact search_sound hpos F unit cpos t0 t1 t2 t3
        (sine := ⟨0, a.tmax⟩) ⟨by simpa using hge, by simpa using hs0.2⟩ d1 d2 d3

theorem cos_mem {C S : ℝ} {smax : Rat} (u : C ^ 2 + S ^ 2 = 1) (cn : 0 ≤ C) (hS : |S| ≤ (smax : ℝ)) :
    Iv.Mem ⟨1 - smax * smax, 1⟩ C := by
  have hsm0 : 0 ≤ (smax : ℝ) := (abs_nonneg _).trans hS
  have hcle : C ≤ 1 := by nlinarith [sq_nonneg S]
  have hSsq : S ^ 2 ≤ (smax : ℝ) ^ 2 := by
    have := sq_abs S
    nlinarith [abs_nonneg S]
  refine ⟨?_, by simpa using hcle⟩
  have : 1 - (smax : ℝ) * smax ≤ C := by nlinarith [mul_nonneg cn (sub_nonneg.2 hcle)]
  simpa using this

/-- **The tip test is sound.**  `(U, V)` is the anchor's position in the frame of its row, `(C, S)` the
cosine and sine of its angle there; `A`, `Q` are the middle square's coordinates along and across the
row. -/
theorem tipOk_sound {a : Corner} {along across : Iv} (h : tipOk a along across = true)
    {U V A Q C S : ℝ} (hU : Iv.Mem a.U U) (hV : Iv.Mem a.V V) (hA : Iv.Mem along A)
    (hQ : Iv.Mem across Q) (u : C ^ 2 + S ^ 2 = 1) (cn : 0 ≤ C) (hS : |S| ≤ (a.tmax : ℝ)) :
    |S| ≤ 7 / 100 ∧
    (0 ≤ (B : ℝ) - (U + (C - S) / 2) - A ∧ (B : ℝ) - (U + (C - S) / 2) - A ≤ 61 / 100) ∧
    (0 ≤ Q - (V + (S + C) / 2) ∧ Q - (V + (S + C) / 2) ≤ 61 / 100) := by
  simp only [tipOk, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨hsm, hr1lo⟩, hr1hi⟩, hr2lo⟩, hr2hi⟩ := h
  have hsm' : (a.tmax : ℝ) ≤ 7 / 100 := by
    have := (Rat.cast_le (K := ℝ)).2 hsm
    push_cast at this
    exact this
  have hCm := cos_mem u cn hS
  have hSm : Iv.Mem ⟨-a.tmax, a.tmax⟩ S := by
    have := abs_le.1 hS
    exact ⟨by simpa using this.1, by simpa using this.2⟩
  have hhalf := Iv.pt_mem (1 / 2)
  have htx := Iv.add_mem hU (Iv.mul_mem hhalf (Iv.sub_mem hCm hSm))
  have hty := Iv.add_mem hV (Iv.mul_mem hhalf (Iv.add_mem hCm hSm))
  have hr1 := Iv.sub_mem (Iv.sub_mem (Iv.pt_mem B) htx) hA
  have hr2 := Iv.sub_mem hQ hty
  refine ⟨le_trans hS hsm', ?_, ?_⟩
  · have lo := (Rat.cast_le (K := ℝ)).2 hr1lo
    have hi := (Rat.cast_le (K := ℝ)).2 hr1hi
    push_cast at lo hi
    have e : (B : ℝ) - (U + (C - S) / 2) - A = (B : ℝ) - (U + ((1 / 2 : ℚ) : ℝ) * (C - S)) - A := by
      push_cast; ring
    rw [e]
    constructor <;> linarith [hr1.1, hr1.2]
  · have lo := (Rat.cast_le (K := ℝ)).2 hr2lo
    have hi := (Rat.cast_le (K := ℝ)).2 hr2hi
    push_cast at lo hi
    have e : Q - (V + (S + C) / 2) = Q - (V + ((1 / 2 : ℚ) : ℝ) * (C + S)) := by
      push_cast; ring
    rw [e]
    constructor <;> linarith [hr2.1, hr2.2]

end Sq27
