import SqPack.T2.Opus.N43.Cut43

/-! # The pair step of `Prog43` is a step of the calculus

`region r u` = the bands that the source `r = mkSrc (get s j)` forbids to a target with its turn in bin `u`. `region_lt`: a point that satisfies all these bands
satisfies every strict test that `Calculus43.pair_places` asks for (normals of the source, normals of the target, the shared bin), with the numbers of `grid`:
the tables of the program are floors of the real numbers (`lamV_le`, `midV_le`), its bounds are taken over all corners of the source (`limsOf_mem`).
`pair_step`: the step `pairT` is sound. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.N43.Sound43

open SqPack.T2.Opus.Rules43 (Vec dot det turn Quarter suppAt codeN codeLen codeN_lt codeN_last codeLen_lt codeLen_last)
open SqPack.T2.Opus.N43.Prog43
open SqPack.T2.Opus.Calculus43 (Places Refuted grid pair_places)

namespace PairAux

/-! ## 1. The numbers of the grid -/

theorem grid_n {j : ℕ} (h : j ≤ 64) : grid.n j = ((nc j : ℝ), (ns j : ℝ)) := by
  change codeN 64 64 (fun k => (k : ℝ)) j = _
  rcases Nat.lt_or_eq_of_le h with l | l
  · rw [codeN_lt l]
    have e : j * j ≤ 4096 := le_trans (Nat.mul_le_mul l.le l.le) (by norm_num)
    refine Prod.ext ?_ ?_
    · change (64 : ℝ) ^ 2 - (j : ℝ) ^ 2 = ((4096 - j * j : ℕ) : ℝ)
      rw [Nat.cast_sub e]; push_cast; ring
    · change 2 * (j : ℝ) * 64 = ((ns j : ℕ) : ℝ)
      unfold ns
      rw [if_neg l.ne]; push_cast; ring
  · subst l
    rw [codeN_last]
    refine Prod.ext ?_ ?_
    · change (0 : ℝ) = ((4096 - 64 * 64 : ℕ) : ℝ)
      norm_num
    · change (64 : ℝ) ^ 2 = ((ns 64 : ℕ) : ℝ)
      unfold ns
      norm_num

theorem grid_len {j : ℕ} (h : j ≤ 64) : grid.len j = (nl j : ℝ) := by
  change codeLen 64 64 (fun k => (k : ℝ)) j = _
  rcases Nat.lt_or_eq_of_le h with l | l
  · rw [codeLen_lt l]
    change (64 : ℝ) ^ 2 + (j : ℝ) ^ 2 = ((nl j : ℕ) : ℝ)
    unfold nl
    rw [if_neg l.ne]; push_cast; ring
  · subst l
    rw [codeLen_last]
    unfold nl
    norm_num

theorem cast_absdiff (a b : ℕ) : ((a - b + (b - a) : ℕ) : ℝ) = |(a : ℝ) - (b : ℝ)| := by
  rcases le_total a b with h | h
  · have k : (a : ℝ) ≤ (b : ℝ) := Nat.cast_le.mpr h
    rw [Nat.sub_eq_zero_of_le h, zero_add, Nat.cast_sub h, abs_of_nonpos (sub_nonpos.mpr k), neg_sub]
  · have k : (b : ℝ) ≤ (a : ℝ) := Nat.cast_le.mpr h
    rw [Nat.sub_eq_zero_of_le h, add_zero, Nat.cast_sub h, abs_of_nonneg (sub_nonneg.mpr k)]

theorem half_le {k j : ℕ} (hk : k ≤ 64) (hj : j ≤ 64) : (half k j : ℝ) ≤ 1000000 * suppAt (grid.n k) (grid.len k) (grid.n j) := by
  have e1 : |dot (grid.n k) (grid.n j)| = ((nc k * nc j + ns k * ns j : ℕ) : ℝ) := by
    have e : dot (grid.n k) (grid.n j) = ((nc k * nc j + ns k * ns j : ℕ) : ℝ) := by
      rw [grid_n hk, grid_n hj]
      change (nc k : ℝ) * (nc j : ℝ) + (ns k : ℝ) * (ns j : ℝ) = _
      push_cast <;> ring
    rw [e]
    exact abs_of_nonneg (Nat.cast_nonneg _)
  have e2 : |det (grid.n k) (grid.n j)| = ((nc k * ns j - ns k * nc j + (ns k * nc j - nc k * ns j) : ℕ) : ℝ) := by
    rw [cast_absdiff, grid_n hk, grid_n hj]
    change |(nc k : ℝ) * (ns j : ℝ) - (ns k : ℝ) * (nc j : ℝ)| = _
    push_cast <;> ring
  change ((500000 * (nc k * nc j + ns k * ns j + (nc k * ns j - ns k * nc j + (ns k * nc j - nc k * ns j))) / nl k : ℕ) : ℝ) ≤
    1000000 * ((|dot (grid.n k) (grid.n j)| + |det (grid.n k) (grid.n j)|) / (2 * grid.len k))
  rw [e1, e2, grid_len hk]
  refine le_trans Nat.cast_div_le (le_of_eq ?_)
  generalize nc k * ns j - ns k * nc j + (ns k * nc j - nc k * ns j) = Y
  generalize nc k * nc j + ns k * ns j = X
  push_cast <;> ring

theorem lamV_le {u j : ℕ} (hu : u < 64) (hj : j ≤ 64) : (lamV u j : ℝ) ≤ 1000000 * grid.lam u j := by
  have h1 := half_le (k := u) hu.le hj
  have h2 := half_le (k := u + 1) hu hj
  change ((min (half u j) (half (u + 1) j) : ℕ) : ℝ) ≤
    1000000 * min (suppAt (grid.n u) (grid.len u) (grid.n j)) (suppAt (grid.n (u + 1)) (grid.len (u + 1)) (grid.n j))
  rcases le_total (suppAt (grid.n u) (grid.len u) (grid.n j)) (suppAt (grid.n (u + 1)) (grid.len (u + 1)) (grid.n j)) with h | h
  · rw [min_eq_left h]
    exact le_trans (Nat.cast_le.mpr (min_le_left _ _)) h1
  · rw [min_eq_right h]
    exact le_trans (Nat.cast_le.mpr (min_le_right _ _)) h2

theorem midV_le {u j : ℕ} (hu : u < 64) (hj : j ≤ 64) : (midV u j : ℝ) ≤ 1000000 * grid.mid u j := by
  have hq : (2 * u + 1) * (2 * u + 1) ≤ 16384 := by
    have h : 2 * u + 1 ≤ 128 := by omega
    calc (2 * u + 1) * (2 * u + 1) ≤ 128 * 128 := Nat.mul_le_mul h h
      _ = 16384 := by norm_num
  have n1 : (2 * (64 : ℝ)) ^ 2 - ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2 = ((16384 - (2 * u + 1) * (2 * u + 1) : ℕ) : ℝ) := by
    rw [Nat.cast_sub hq]; push_cast; ring
  have n2 : (2 * (64 : ℝ)) ^ 2 + ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2 = ((16384 + (2 * u + 1) * (2 * u + 1) : ℕ) : ℝ) := by
    push_cast; ring
  have n3 : 2 * ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) * (2 * (64 : ℝ)) = ((256 * (2 * u + 1) : ℕ) : ℝ) := by
    push_cast; ring
  have g1 : (grid.n j).1 = (nc j : ℝ) := congrArg Prod.fst (grid_n hj)
  have g2 : (grid.n j).2 = (ns j : ℝ) := congrArg Prod.snd (grid_n hj)
  have e : 1000000 * grid.mid u j = ((500000 * (nc j * (16384 - (2 * u + 1) * (2 * u + 1)) + ns j * (256 * (2 * u + 1))) : ℕ) : ℝ) /
      ((16384 + (2 * u + 1) * (2 * u + 1) : ℕ) : ℝ) := by
    change 1000000 * (((grid.n j).1 * (((2 * (64 : ℝ)) ^ 2 - ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2) /
        ((2 * (64 : ℝ)) ^ 2 + ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2)) +
      (grid.n j).2 * ((2 * ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) * (2 * (64 : ℝ))) /
        ((2 * (64 : ℝ)) ^ 2 + ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2))) / 2) = _
    rw [n1, n2, n3, g1, g2]
    generalize 16384 - (2 * u + 1) * (2 * u + 1) = X
    generalize 16384 + (2 * u + 1) * (2 * u + 1) = N
    generalize 256 * (2 * u + 1) = Y
    push_cast <;> ring
  rw [e]
  unfold midV
  exact Nat.cast_div_le

/-! ## 2. Bounds over a list of corners -/

theorem lims_cons (c s k : ℕ) (row : Array ℕ) (q : WP) (qs : List WP) (lu hu lv hv : ℕ) :
    lims c s k row (q :: qs) lu hu lv hv =
      lims c s k row qs (max lu (c * q.x + s * q.y + 1 - row.getD q.w 0)) (min hu (c * q.x + s * q.y + row.getD q.w 0))
        (max lv (c * q.y + k - s * q.x + 1 - row.getD q.w 0)) (min hv (c * q.y + k - s * q.x + row.getD q.w 0)) := rfl

theorem lims_acc (c s k : ℕ) (row : Array ℕ) : ∀ (l : List WP) (lu hu lv hv : ℕ),
    lu ≤ (lims c s k row l lu hu lv hv).lu ∧ (lims c s k row l lu hu lv hv).hu ≤ hu ∧
      lv ≤ (lims c s k row l lu hu lv hv).lv ∧ (lims c s k row l lu hu lv hv).hv ≤ hv := by
  intro l
  induction l with
  | nil => intro lu hu lv hv; exact ⟨le_refl lu, le_refl hu, le_refl lv, le_refl hv⟩
  | cons q qs ih =>
    intro lu hu lv hv
    rw [lims_cons]
    obtain ⟨h1, h2, h3, h4⟩ := ih (max lu (c * q.x + s * q.y + 1 - row.getD q.w 0)) (min hu (c * q.x + s * q.y + row.getD q.w 0))
      (max lv (c * q.y + k - s * q.x + 1 - row.getD q.w 0)) (min hv (c * q.y + k - s * q.x + row.getD q.w 0))
    exact ⟨le_trans (le_max_left _ _) h1, le_trans h2 (min_le_left _ _), le_trans (le_max_left _ _) h3, le_trans h4 (min_le_left _ _)⟩

theorem lims_mem (c s k : ℕ) (row : Array ℕ) : ∀ (l : List WP) (lu hu lv hv : ℕ) (q : WP), q ∈ l →
    c * q.x + s * q.y + 1 - row.getD q.w 0 ≤ (lims c s k row l lu hu lv hv).lu ∧
      (lims c s k row l lu hu lv hv).hu ≤ c * q.x + s * q.y + row.getD q.w 0 ∧
      c * q.y + k - s * q.x + 1 - row.getD q.w 0 ≤ (lims c s k row l lu hu lv hv).lv ∧
      (lims c s k row l lu hu lv hv).hv ≤ c * q.y + k - s * q.x + row.getD q.w 0 := by
  intro l
  induction l with
  | nil => intro lu hu lv hv q hq; simp at hq
  | cons p qs ih =>
    intro lu hu lv hv q hq
    rw [lims_cons]
    rcases List.mem_cons.mp hq with e | hq
    · obtain ⟨h1, h2, h3, h4⟩ := lims_acc c s k row qs (max lu (c * p.x + s * p.y + 1 - row.getD p.w 0)) (min hu (c * p.x + s * p.y + row.getD p.w 0))
        (max lv (c * p.y + k - s * p.x + 1 - row.getD p.w 0)) (min hv (c * p.y + k - s * p.x + row.getD p.w 0))
      rw [e]
      exact ⟨le_trans (le_max_right _ _) h1, le_trans h2 (min_le_right _ _), le_trans (le_max_right _ _) h3, le_trans h4 (min_le_right _ _)⟩
    · exact ih _ _ _ _ q hq

/-- The bounds of `limsOf` against one listed corner, without subtraction. -/
theorem limsOf_mem {j : ℕ} {row : Array ℕ} {l : List WP} {q : WP} (hq : q ∈ l) (hS : q.x ≤ S) :
    (limsOf j row l).hu ≤ nc j * q.x + ns j * q.y + row.getD q.w 0 ∧
      nc j * q.x + ns j * q.y + 1 ≤ (limsOf j row l).lu + row.getD q.w 0 ∧
      (limsOf j row l).hv + ns j * q.x ≤ nc j * q.y + ns j * S + row.getD q.w 0 ∧
      nc j * q.y + ns j * S + 1 ≤ (limsOf j row l).lv + row.getD q.w 0 + ns j * q.x := by
  have h : nc j * q.x + ns j * q.y + 1 - row.getD q.w 0 ≤ (limsOf j row l).lu ∧
      (limsOf j row l).hu ≤ nc j * q.x + ns j * q.y + row.getD q.w 0 ∧
      nc j * q.y + ns j * S - ns j * q.x + 1 - row.getD q.w 0 ≤ (limsOf j row l).lv ∧
      (limsOf j row l).hv ≤ nc j * q.y + ns j * S - ns j * q.x + row.getD q.w 0 :=
    lims_mem (nc j) (ns j) (ns j * S) row l 0 BIG 0 BIG q hq
  have hs : ns j * q.x ≤ ns j * S := Nat.mul_le_mul_left _ hS
  obtain ⟨h1, h2, h3, h4⟩ := h
  generalize limsOf j row l = L at *
  generalize row.getD q.w 0 = ad at *
  generalize ns j * S = k at *
  generalize ns j * q.x = a1 at *
  generalize ns j * q.y = a2 at *
  generalize nc j * q.x = a3 at *
  generalize nc j * q.y = a4 at *
  refine ⟨h2, ?_, ?_, ?_⟩ <;> omega

/-- A band made from a list of corners: a point in it lies before each corner in each of the four directions, up to the allowances. -/
theorem band_sep {j ex : ℕ} {row : Array ℕ} {l : List WP} {x : Vec} (hj : j ≤ 64) {q : WP} (hq : q ∈ l) (hS : q.x ≤ S)
    (h : BandHolds (band j (limsOf j row l) ex) x) (a : Quarter) :
    dot (turn a (grid.n j)) x < dot (turn a (grid.n j)) (up (q.x, q.y)) + (((row.getD q.w 0 : ℕ) : ℝ) + (ex : ℝ)) / 1000000 := by
  obtain ⟨n1, n2, n3, n4⟩ := limsOf_mem (j := j) (row := row) hq hS
  have h' : ((nc j : ℝ) * x.1 + (ns j : ℝ) * x.2) * 1000000 < (((limsOf j row l).hu + ex : ℕ) : ℝ) ∧
      (((limsOf j row l).lu - ex : ℕ) : ℝ) < ((nc j : ℝ) * x.1 + (ns j : ℝ) * x.2) * 1000000 + 1 ∧
      ((nc j : ℝ) * x.2 - (ns j : ℝ) * x.1) * 1000000 + ((ns j * S : ℕ) : ℝ) < (((limsOf j row l).hv + ex : ℕ) : ℝ) ∧
      (((limsOf j row l).lv - ex : ℕ) : ℝ) < ((nc j : ℝ) * x.2 - (ns j : ℝ) * x.1) * 1000000 + ((ns j * S : ℕ) : ℝ) + 1 := h
  obtain ⟨h1, h2, h3, h4⟩ := h'
  rw [grid_n hj]
  generalize limsOf j row l = L at *
  generalize row.getD q.w 0 = ad at *
  generalize ns j * S = k at *
  generalize nc j = c at *
  generalize ns j = s at *
  have m1 : ((L.hu + ex : ℕ) : ℝ) ≤ (c : ℝ) * (q.x : ℝ) + (s : ℝ) * (q.y : ℝ) + ((ad : ℝ) + (ex : ℝ)) := by
    have t : L.hu + ex ≤ c * q.x + s * q.y + (ad + ex) := by omega
    exact_mod_cast t
  have m2 : (c : ℝ) * (q.x : ℝ) + (s : ℝ) * (q.y : ℝ) + 1 ≤ ((L.lu - ex : ℕ) : ℝ) + ((ad : ℝ) + (ex : ℝ)) := by
    have t : c * q.x + s * q.y + 1 ≤ L.lu - ex + (ad + ex) := by omega
    exact_mod_cast t
  have m3 : ((L.hv + ex : ℕ) : ℝ) + (s : ℝ) * (q.x : ℝ) ≤ (c : ℝ) * (q.y : ℝ) + (k : ℝ) + ((ad : ℝ) + (ex : ℝ)) := by
    have t : L.hv + ex + s * q.x ≤ c * q.y + k + (ad + ex) := by omega
    exact_mod_cast t
  have m4 : (c : ℝ) * (q.y : ℝ) + (k : ℝ) + 1 ≤ ((L.lv - ex : ℕ) : ℝ) + ((ad : ℝ) + (ex : ℝ)) + (s : ℝ) * (q.x : ℝ) := by
    have t : c * q.y + k + 1 ≤ L.lv - ex + (ad + ex) + s * q.x := by omega
    exact_mod_cast t
  cases a
  all_goals simp only [turn, dot, up]
  all_goals linarith

/-- The same with the allowance in real numbers. -/
theorem corner_lt {j ex w : ℕ} {row : Array ℕ} {l : List WP} {x : Vec} {z : Pt} {e : ℝ} (hj : j ≤ 64) (hq : (⟨w, z.1, z.2⟩ : WP) ∈ l)
    (hS : z.1 ≤ S) (h : BandHolds (band j (limsOf j row l) ex) x) (he : ((row.getD w 0 : ℕ) : ℝ) + (ex : ℝ) ≤ 1000000 * e) (a : Quarter) :
    dot (turn a (grid.n j)) x < dot (turn a (grid.n j)) (up z) + e := by
  have k : dot (turn a (grid.n j)) x < dot (turn a (grid.n j)) (up z) + (((row.getD w 0 : ℕ) : ℝ) + (ex : ℝ)) / 1000000 :=
    band_sep hj hq hS h a
  linarith

/-! ## 3. Tables and the source -/

theorem getD_ofFn {α : Type*} {n : ℕ} (f : Fin n → α) (d : α) {j : ℕ} (hj : j < n) : (Array.ofFn f).getD j d = f ⟨j, hj⟩ := by
  first
    | (simp [Array.getElem?_ofFn, hj]; done)
    | (rw [Array.getD_eq_getD_getElem?, Array.getElem?_ofFn, dif_pos hj]; rfl)
    | (rw [Array.getD_eq_getD_getElem?, Array.getElem?_ofFn, dif_pos hj]; done)

theorem table2 {α : Type*} {n m : ℕ} (f : Fin n → Fin m → α) (d : α) {i k : ℕ} (hi : i < n) (hk : k < m) :
    ((Array.ofFn fun i => Array.ofFn fun k => f i k).getD i #[]).getD k d = f ⟨i, hi⟩ ⟨k, hk⟩ :=
  (congrArg (fun row : Array α => row.getD k d) (getD_ofFn (fun i => Array.ofFn fun k => f i k) #[] hi)).trans (getD_ofFn (fun k => f ⟨i, hi⟩ k) d hk)

theorem lamT_get {u j : ℕ} (hu : u < 64) (hj : j ≤ 64) : (lamT.getD u #[]).getD j 0 = lamV u j :=
  table2 (n := 64) (m := 65) (fun u j => lamV u.val j.val) 0 (i := u) (k := j) hu (Nat.lt_succ_of_le hj)

theorem ownT_get {j w : ℕ} (hj : j ≤ 64) (hw : w < 64) (h : w = j ∨ w + 1 = j) : (ownT.getD j #[]).getD w 0 = midV w j :=
  (table2 (n := 65) (m := 64) (fun j w => if w.val = j.val ∨ w.val + 1 = j.val then midV w.val j.val else BIG) 0 (i := j) (k := w)
    (Nat.lt_succ_of_le hj) hw).trans (if_pos h)

theorem farT_get {j w : ℕ} (hj : j ≤ 64) (hw : w < 64) (h : ¬(w = j ∨ w + 1 = j)) : (farT.getD j #[]).getD w 0 = lamV w j :=
  (table2 (n := 65) (m := 64) (fun j w => if w.val = j.val ∨ w.val + 1 = j.val then BIG else lamV w.val j.val) 0 (i := j) (k := w)
    (Nat.lt_succ_of_le hj) hw).trans (if_neg h)

theorem empty_get (w : ℕ) : (#[] : Array ℕ).getD w 0 = 0 := by
  first
    | (simp; done)
    | rfl

theorem mkSrc_eq (t : Tile) : mkSrc t = if (allOf (mkBp t)).all (fun q => Nat.ble q.x S) = true then
    some { own := Array.ofFn (n := 65) fun j => limsOf j.val (ownT.getD j.val #[]) ((mkBp t).getD (j.val - 1) [] ++ (mkBp t).getD j.val [])
           far := Array.ofFn (n := 65) fun j => limsOf j.val (farT.getD j.val #[]) (allOf (mkBp t))
           bp := mkBp t }
    else none := rfl

theorem mkSrc_spec {t : Tile} {r : Src} (h : mkSrc t = some r) :
    (∀ q ∈ allOf (mkBp t), q.x ≤ S) ∧ r.bp = mkBp t ∧
      (∀ j, j ≤ 64 → r.own.getD j default = limsOf j (ownT.getD j #[]) ((mkBp t).getD (j - 1) [] ++ (mkBp t).getD j [])) ∧
      ∀ j, j ≤ 64 → r.far.getD j default = limsOf j (farT.getD j #[]) (allOf (mkBp t)) := by
  rw [mkSrc_eq] at h
  by_cases c : (allOf (mkBp t)).all (fun q => Nat.ble q.x S) = true
  · rw [if_pos c] at h
    have e := (Option.some.inj h).symm
    subst e
    refine ⟨fun q hq => Nat.le_of_ble_eq_true (List.all_eq_true.mp c q hq), rfl, fun j hj => ?_, fun j hj => ?_⟩
    · exact getD_ofFn (fun j : Fin 65 => limsOf j.val (ownT.getD j.val #[]) ((mkBp t).getD (j.val - 1) [] ++ (mkBp t).getD j.val [])) default
        (Nat.lt_succ_of_le hj)
    · exact getD_ofFn (fun j : Fin 65 => limsOf j.val (farT.getD j.val #[]) (allOf (mkBp t))) default (Nat.lt_succ_of_le hj)
  · rw [if_neg c] at h
    cases h

theorem bp_get (t : Tile) {w : ℕ} (hw : w < 64) : (mkBp t).getD w [] = wps w (t.getD w []) :=
  getD_ofFn (fun w : Fin 64 => wps w.val (t.getD w.val [])) [] hw

theorem mem_bp {t : Tile} {w : ℕ} (hw : w < 64) {z : Pt} (hz : z ∈ t.getD w []) : (⟨w, z.1, z.2⟩ : WP) ∈ (mkBp t).getD w [] := by
  rw [bp_get t hw]
  unfold wps
  exact List.mem_map.mpr ⟨z, hz, rfl⟩

theorem mem_all {t : Tile} {w : ℕ} (hw : w < 64) {z : Pt} (hz : z ∈ t.getD w []) : (⟨w, z.1, z.2⟩ : WP) ∈ allOf (mkBp t) := by
  unfold allOf
  exact List.mem_flatMap.mpr ⟨w, List.mem_range.mpr hw, mem_bp hw hz⟩

theorem mem_own_list {t : Tile} {w j : ℕ} (hw : w < 64) {z : Pt} (hz : z ∈ t.getD w []) (h : j = w ∨ j = w + 1) :
    (⟨w, z.1, z.2⟩ : WP) ∈ (mkBp t).getD (j - 1) [] ++ (mkBp t).getD j [] := by
  have k := mem_bp hw hz
  rcases h with h | h
  · refine List.mem_append.mpr (Or.inr ?_)
    rw [h]; exact k
  · refine List.mem_append.mpr (Or.inl ?_)
    have e : j - 1 = w := by omega
    rw [e]; exact k

/-! ## 4. The bands of a region -/

theorem mem_order {j : ℕ} (hj : j ≤ 64) : j ∈ SqPack.T2.Opus.N43.Prog43.order := by
  have h : ∀ j, j < 65 → j ∈ SqPack.T2.Opus.N43.Prog43.order := by decide +kernel
  exact h j (Nat.lt_succ_of_le hj)

theorem mem_plain (r : Src) (u : ℕ) (L : Array ℕ) {j : ℕ} (h : ¬(j = u ∨ j = u + 1)) :
    ∀ js : List ℕ, j ∈ js → band j (r.own.getD j default) (L.getD j 0) ∈ plain r u L js := by
  intro js
  induction js with
  | nil => intro hm; simp at hm
  | cons i is ih =>
    intro hm
    have e : plain r u L (i :: is) =
        if i = u ∨ i = u + 1 then plain r u L is else band i (r.own.getD i default) (L.getD i 0) :: plain r u L is := rfl
    rw [e]
    rcases List.mem_cons.mp hm with k | k
    · rw [← k, if_neg h]
      exact List.mem_cons_self
    · by_cases c : i = u ∨ i = u + 1
      · rw [if_pos c]; exact ih k
      · rw [if_neg c]; exact List.mem_cons_of_mem _ (ih k)

theorem mem_own (r : Src) {u j : ℕ} (hu : u < 64) (hj : j ≤ 64) (tu : ¬(j = u ∨ j = u + 1)) :
    band j (r.own.getD j default) (lamV u j) ∈ plain r u (lamT.getD u #[]) SqPack.T2.Opus.N43.Prog43.order := by
  have h := mem_plain r u (lamT.getD u #[]) tu _ (mem_order hj)
  rw [lamT_get hu hj] at h
  exact h

theorem mem_far (r : Src) {u j : ℕ} (tu : j = u ∨ j = u + 1) : band j (r.far.getD j default) (midV u j) ∈ special r u := by
  unfold special
  rcases tu with h | h
  · rw [h]; exact List.mem_cons_self
  · rw [h]; exact List.mem_cons_of_mem _ List.mem_cons_self

theorem mem_same (r : Src) {u j : ℕ} (tu : j = u ∨ j = u + 1) : one r j u (2 * midV u j) ∈ special r u := by
  unfold special
  rcases tu with h | h
  · rw [h]; exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self)
  · rw [h]; exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self))

/-- The two neighbours of bin `u`: normal `j` touches both bins. -/
theorem mem_next (r : Src) {u w j : ℕ} (e : w ≠ u) (tu : j = u ∨ j = u + 1) (tw : j = w ∨ j = w + 1) :
    one r j w (midV w j + lamV u j) ∈ special r u ∧ one r j w (lamV w j + midV u j) ∈ special r u := by
  rcases (by omega : (j = u ∧ w = u - 1 ∧ u ≠ 0) ∨ (j = u + 1 ∧ w = u + 1)) with ⟨h1, h2, h3⟩ | ⟨h1, h2⟩
  · have k1 : one r u (u - 1) (if u = 0 then BIG else midV (u - 1) u + lamV u u) ∈ special r u := by
      unfold special
      exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self)))
    have k2 : one r u (u - 1) (if u = 0 then BIG else lamV (u - 1) u + midV u u) ∈ special r u := by
      unfold special
      exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self))))
    rw [if_neg h3] at k1 k2
    rw [h1, h2]
    exact ⟨k1, k2⟩
  · rw [h1, h2]
    refine ⟨?_, ?_⟩
    · unfold special
      exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _
        (List.mem_cons_of_mem _ List.mem_cons_self)))))
    · unfold special
      exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _
        (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self))))))

/-! ## 5. The least value over the corners; the bounds in the form of `pair_places` -/

/-- Least value of the linear form `n` over the corners (0 if there is none). -/
def least (n : Vec) : Poly → ℝ
  | [] => 0
  | [z] => dot n (up z)
  | z :: y :: ys => min (dot n (up z)) (least n (y :: ys))

theorem least_le (n : Vec) : ∀ (p : Poly) (z : Pt), z ∈ p → least n p ≤ dot n (up z)
  | [], z, h => by simp at h
  | [y], z, h => by
      rw [List.mem_singleton.mp h]
      exact le_refl (dot n (up y))
  | y :: x :: xs, z, h => by
      change min (dot n (up y)) (least n (x :: xs)) ≤ dot n (up z)
      rcases List.mem_cons.mp h with e | h
      · rw [e]; exact min_le_left _ _
      · exact le_trans (min_le_right _ _) (least_le n (x :: xs) z h)

theorem least_mem (n : Vec) : ∀ p : Poly, p ≠ [] → ∃ z ∈ p, least n p = dot n (up z)
  | [], h => absurd rfl h
  | [y], _ => ⟨y, List.mem_cons_self, rfl⟩
  | y :: x :: xs, _ => by
      obtain ⟨z, hz, e⟩ := least_mem n (x :: xs) (List.cons_ne_nil _ _)
      rcases le_total (dot n (up y)) (least n (x :: xs)) with h | h
      · exact ⟨y, List.mem_cons_self, min_eq_left h⟩
      · exact ⟨z, List.mem_cons_of_mem _ hz, (min_eq_right h).trans e⟩

/-- The largest bounds that `pair_places` allows: `M w a j` = least value of the source in bin `w`. -/
def limR (M : ℕ → Quarter → ℕ → ℝ) (u w : ℕ) (a : Quarter) (j : ℕ) : ℝ :=
  if w = u then M u a j + 2 * grid.mid u j
  else if j = u ∨ j = u + 1 then
    (if j = w ∨ j = w + 1 then min (M w a j + grid.mid w j + grid.lam u j) (M w a j + grid.lam w j + grid.mid u j)
      else M w a j + grid.lam w j + grid.mid u j)
  else M w a j + grid.mid w j + grid.lam u j

theorem limR_T (M : ℕ → Quarter → ℕ → ℝ) {u w : ℕ} (h : w ≠ u) {a : Quarter} {j : ℕ} (hj : j = w ∨ j = w + 1) :
    limR M u w a j ≤ M w a j + grid.mid w j + grid.lam u j := by
  unfold limR
  rw [if_neg h]
  by_cases k : j = u ∨ j = u + 1
  · rw [if_pos k, if_pos hj]; exact min_le_left _ _
  · exact le_of_eq (if_neg k)

theorem limR_A (M : ℕ → Quarter → ℕ → ℝ) {u w : ℕ} (h : w ≠ u) {a : Quarter} {j : ℕ} (hj : j = u ∨ j = u + 1) :
    limR M u w a j ≤ M w a j + grid.lam w j + grid.mid u j := by
  unfold limR
  rw [if_neg h, if_pos hj]
  by_cases k : j = w ∨ j = w + 1
  · rw [if_pos k]; exact min_le_right _ _
  · exact le_of_eq (if_neg k)

theorem limR_C (M : ℕ → Quarter → ℕ → ℝ) (u : ℕ) (a : Quarter) (j : ℕ) : limR M u u a j ≤ M u a j + 2 * grid.mid u j := by
  unfold limR
  exact le_of_eq (if_pos rfl)

/-- **The region is inside the ban region of the calculus.** -/
theorem region_lt {t : Tile} {r : Src} (hr : mkSrc t = some r) {u w j : ℕ} (hu : u < 64) (hw : w < 64) (hne : t.getD w [] ≠ [])
    {x : Vec} (H : ∀ b ∈ region r u, BandHolds b x) (a : Quarter) (hj : j = w ∨ j = w + 1 ∨ j = u ∨ j = u + 1) :
    dot (turn a (grid.n j)) x < limR (fun w a j => least (turn a (grid.n j)) (t.getD w [])) u w a j := by
  obtain ⟨hS, hbp, hown, hfar⟩ := mkSrc_spec hr
  have j64 : j ≤ 64 := by omega
  have inP : ∀ b ∈ plain r u (lamT.getD u #[]) SqPack.T2.Opus.N43.Prog43.order, BandHolds b x := fun b hb => H b (List.mem_append.mpr (Or.inl hb))
  have inS : ∀ b ∈ special r u, BandHolds b x := fun b hb => H b (List.mem_append.mpr (Or.inr hb))
  unfold limR
  by_cases e : w = u
  · rw [if_pos e]
    have hne' : t.getD u [] ≠ [] := by rw [← e]; exact hne
    obtain ⟨z, hz, ez⟩ := least_mem (turn a (grid.n j)) _ hne'
    have tu : j = u ∨ j = u + 1 := by omega
    have zS : z.1 ≤ S := hS _ (mem_all hu hz)
    have b : BandHolds (band j (limsOf j #[] (r.bp.getD u [])) (2 * midV u j)) x := inS _ (mem_same r tu)
    have inl : (⟨u, z.1, z.2⟩ : WP) ∈ r.bp.getD u [] := by rw [hbp]; exact mem_bp hu hz
    change dot (turn a (grid.n j)) x < least (turn a (grid.n j)) (t.getD u []) + 2 * grid.mid u j
    rw [ez]
    refine corner_lt j64 inl zS b ?_ a
    rw [empty_get]
    have k := midV_le hu j64
    push_cast
    linarith
  · rw [if_neg e]
    obtain ⟨z, hz, ez⟩ := least_mem (turn a (grid.n j)) _ hne
    have zS : z.1 ≤ S := hS _ (mem_all hw hz)
    have inl : (⟨w, z.1, z.2⟩ : WP) ∈ r.bp.getD w [] := by rw [hbp]; exact mem_bp hw hz
    have k1 := midV_le hw j64
    have k2 := lamV_le hu j64
    have k3 := lamV_le hw j64
    have k4 := midV_le hu j64
    by_cases tu : j = u ∨ j = u + 1
    · rw [if_pos tu]
      by_cases tw : j = w ∨ j = w + 1
      · rw [if_pos tw]
        obtain ⟨mT, mA⟩ := mem_next r e tu tw
        have bT : BandHolds (band j (limsOf j #[] (r.bp.getD w [])) (midV w j + lamV u j)) x := inS _ mT
        have bA : BandHolds (band j (limsOf j #[] (r.bp.getD w [])) (lamV w j + midV u j)) x := inS _ mA
        refine lt_min ?_ ?_
        · change dot (turn a (grid.n j)) x < least (turn a (grid.n j)) (t.getD w []) + grid.mid w j + grid.lam u j
          rw [ez, add_assoc]
          refine corner_lt j64 inl zS bT ?_ a
          rw [empty_get]
          push_cast
          linarith
        · change dot (turn a (grid.n j)) x < least (turn a (grid.n j)) (t.getD w []) + grid.lam w j + grid.mid u j
          rw [ez, add_assoc]
          refine corner_lt j64 inl zS bA ?_ a
          rw [empty_get]
          push_cast
          linarith
      · rw [if_neg tw]
        change dot (turn a (grid.n j)) x < least (turn a (grid.n j)) (t.getD w []) + grid.lam w j + grid.mid u j
        rw [ez, add_assoc]
        have b := inS _ (mem_far r tu)
        rw [hfar j j64] at b
        refine corner_lt j64 (mem_all hw hz) zS b ?_ a
        rw [farT_get j64 hw (by omega)]
        linarith
    · rw [if_neg tu]
      have tw : j = w ∨ j = w + 1 := by omega
      change dot (turn a (grid.n j)) x < least (turn a (grid.n j)) (t.getD w []) + grid.mid w j + grid.lam u j
      rw [ez, add_assoc]
      have b := inP _ (mem_own r hu j64 tu)
      rw [hown j j64] at b
      refine corner_lt j64 (mem_own_list hw hz tw) zS b ?_ a
      rw [ownT_get j64 hw (by omega)]
      linarith

/-- The step leaves a polygon as it is or cuts it by the region. -/
theorem pairT_getD (r : Src) (m : ℕ) (t : Tile) (u : ℕ) :
    (pairT r m t).getD u [] = t.getD u [] ∨ (pairT r m t).getD u [] = carveB (region r u) m (t.getD u []) := by
  unfold pairT
  rw [getD_mapIdx]
  · generalize t.getD u [] = p
    cases p with
    | nil => exact Or.inl rfl
    | cons z zs =>
      by_cases h : quick r u (z :: zs) = true
      · exact Or.inl (if_pos h)
      · exact Or.inr (if_neg h)
  · intro u; rfl

end PairAux

open PairAux

/-- **The pair step is sound.** -/
theorem pair_step (p q i j : Fin 45) (s : State) (m : ℕ) (r : Src) (hr : mkSrc (Prog43.get s j.val) = some r)
    (hi : i ∉ ({p, q} : Finset (Fin 45))) (hj : j ∉ ({p, q} : Finset (Fin 45))) (ne : i ≠ j)
    (next : Refuted {p, q} (semS (Prog43.put s i.val (pairT r m (Prog43.get s i.val))))) : Refuted {p, q} (semS s) := by
  refine put_step next fun next => ?_
  refine pair_places (K := semS s) grid hi hj ne (P := fun u => hullP ((Prog43.get s i.val).getD u []))
    (P' := fun u => hullP ((pairT r m (Prog43.get s i.val)).getD u [])) (Q := fun w => hullP ((Prog43.get s j.val).getD w []))
    (W := fun w => corners ((Prog43.get s j.val).getD w [])) rfl rfl (fun w _ => Set.Subset.refl _)
    (fun w a k => least (turn a (grid.n k)) ((Prog43.get s j.val).getD w [])) ?_
    (limR fun w a k => least (turn a (grid.n k)) ((Prog43.get s j.val).getD w [])) ?_ ?_ ?_ ?_ next
  · rintro w _ a k v ⟨z, hz, rfl⟩
    exact least_le _ _ z hz
  · intro u w _ _ h a k hk
    exact limR_T _ h hk
  · intro u w _ _ h a k hk
    exact limR_A _ h hk
  · intro u _ a k _
    exact limR_C _ u a k
  · intro u hu x hx hout w hw nonempty a k hk
    have hx' : x ∈ hullP ((Prog43.get s i.val).getD u []) := hx
    have hout' : x ∉ hullP ((pairT r m (Prog43.get s i.val)).getD u []) := hout
    have hne : (Prog43.get s j.val).getD w [] ≠ [] := by
      intro e
      have h : (hullP ((Prog43.get s j.val).getD w [])).Nonempty := nonempty
      rw [e, hullP_nil] at h
      exact Set.not_nonempty_empty h
    refine region_lt hr hu hw hne (fun b hb => ?_) a hk
    rcases pairT_getD r m (Prog43.get s i.val) u with e | e
    · rw [e] at hout'
      exact absurd hx' hout'
    · rw [e] at hout'
      exact carveB_sound hx' hout' b hb

end SqPack.T2.Opus.N43.Sound43

#print axioms SqPack.T2.Opus.N43.Sound43.pair_step
