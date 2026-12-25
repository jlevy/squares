import SqPack.T2.Opus.N43.Cut43

/-! # Walls and marks of `Prog43` are a step of the calculus; the root of a class

`marks_step`: the step function `marksT` (own mark, marks of the other tiles, nearer marks) is the step `marks_places` of the calculus.
`root_mem`: every tile of a packing lies in the root state (walls). `not_realizes_of_ref_root`: a derivation from the root of a class excludes the class,
also when the root uses the mirror image. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.N43.Sound43

open SqPack.T2.Opus.Rules43 (Vec dot det turn Quarter suppAt centre walls codeN codeN_lt codeN_last codeLen codeLen_lt codeLen_last codeMu)
open SqPack.T2.Opus.N43.Prog43
open SqPack.T2.Opus.Calculus43 (Places Refuted grid grid_bins reachOf reach_le spot marks_places Family family_of_realizes)
open SqPack.T2.Opus.Rack43 (rack nx ny mx idxX)
open SqPack.T2.Review43Marks (Realizes)

namespace MarksAux

/-! ## 1. Numbers of the grid -/

theorem grid_n {j : ℕ} (h : j ≤ 64) : grid.n j = ((nc j : ℝ), (ns j : ℝ)) := by
  change codeN 64 64 (fun k => (k : ℝ)) j = _
  rcases Nat.lt_or_eq_of_le h with l | l
  · rw [codeN_lt l]
    have e : j * j ≤ 4096 := (Nat.mul_le_mul l.le l.le).trans (by norm_num)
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

theorem dot_mk (a b c d : ℝ) : dot (a, b) (c, d) = a * c + b * d := rfl

theorem dot_right (n : Vec) (a b : ℝ) : dot n (a, b) = n.1 * a + n.2 * b := rfl

theorem abs_nat_sub (A B : ℕ) : |(A : ℝ) - (B : ℝ)| = ((A - B + (B - A) : ℕ) : ℝ) := by
  rcases le_total A B with h | h
  · have h' : (A : ℝ) ≤ B := Nat.cast_le.mpr h
    rw [Nat.sub_eq_zero_of_le h, zero_add, Nat.cast_sub h, abs_of_nonpos (by linarith)]; ring
  · have h' : (B : ℝ) ≤ A := Nat.cast_le.mpr h
    rw [Nat.sub_eq_zero_of_le h, add_zero, Nat.cast_sub h, abs_of_nonneg (by linarith)]

theorem half_le {k j : ℕ} (hk : k ≤ 64) (hj : j ≤ 64) : (half k j : ℝ) ≤ 1000000 * suppAt (grid.n k) (grid.len k) (grid.n j) := by
  rw [grid_n hk, grid_n hj, grid_len hk]
  unfold half
  refine Nat.cast_div_le.trans (le_of_eq ?_)
  have s : suppAt ((nc k : ℝ), (ns k : ℝ)) (nl k : ℝ) ((nc j : ℝ), (ns j : ℝ)) =
      (|(nc k : ℝ) * (nc j : ℝ) + (ns k : ℝ) * (ns j : ℝ)| + |(nc k : ℝ) * (ns j : ℝ) - (ns k : ℝ) * (nc j : ℝ)|) / (2 * (nl k : ℝ)) := rfl
  have a : |(nc k : ℝ) * (nc j : ℝ) + (ns k : ℝ) * (ns j : ℝ)| = (nc k : ℝ) * (nc j : ℝ) + (ns k : ℝ) * (ns j : ℝ) :=
    abs_of_nonneg (add_nonneg (mul_nonneg (Nat.cast_nonneg _) (Nat.cast_nonneg _)) (mul_nonneg (Nat.cast_nonneg _) (Nat.cast_nonneg _)))
  have b := abs_nat_sub (nc k * ns j) (ns k * nc j)
  rw [Nat.cast_mul, Nat.cast_mul] at b
  rw [s, a, b]
  generalize nc k * ns j - ns k * nc j + (ns k * nc j - nc k * ns j) = d
  push_cast
  ring

theorem lam_ge {u j : ℕ} (hu : u < 64) (hj : j ≤ 64) : (lamV u j : ℝ) ≤ 1000000 * grid.lam u j := by
  have h1 := half_le (k := u) hu.le hj
  have h2 := half_le (k := u + 1) hu hj
  have l1 : (lamV u j : ℝ) ≤ (half u j : ℝ) := Nat.cast_le.mpr (Nat.min_le_left (half u j) (half (u + 1) j))
  have l2 : (lamV u j : ℝ) ≤ (half (u + 1) j : ℝ) := Nat.cast_le.mpr (Nat.min_le_right (half u j) (half (u + 1) j))
  have m : (lamV u j : ℝ) / 1000000 ≤ min (suppAt (grid.n u) (grid.len u) (grid.n j)) (suppAt (grid.n (u + 1)) (grid.len (u + 1)) (grid.n j)) :=
    le_min (by linarith) (by linarith)
  have m' : (lamV u j : ℝ) / 1000000 ≤ grid.lam u j := m
  linarith

theorem wall_le {u : ℕ} (hu : u < 64) : (wallV u : ℝ) ≤ 1000000 * reachOf u := by
  have h := lam_ge hu (Nat.zero_le 64)
  have e : reachOf u = grid.lam u 0 / 4096 := rfl
  have d : (wallV u : ℝ) ≤ (lamV u 0 : ℝ) / ((4096 : ℕ) : ℝ) := Nat.cast_div_le
  have c : ((4096 : ℕ) : ℝ) = 4096 := by norm_num
  rw [c] at d
  rw [e]
  linarith

theorem mid_ge {u j : ℕ} (hu : u < 64) (hj : j ≤ 64) : (midV u j : ℝ) ≤ 1000000 * grid.mid u j := by
  have odd : 2 * u + 1 ≤ 128 := by omega
  have big : (2 * u + 1) * (2 * u + 1) ≤ 16384 := (Nat.mul_le_mul odd odd).trans (by norm_num)
  obtain ⟨d, hd⟩ : ∃ d : ℕ, d + (2 * u + 1) * (2 * u + 1) = 16384 := ⟨16384 - (2 * u + 1) * (2 * u + 1), Nat.sub_add_cancel big⟩
  have e0 : 16384 - (2 * u + 1) * (2 * u + 1) = d := Nat.sub_eq_of_eq_add hd.symm
  have dr : (d : ℝ) = 16384 - (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1) := by
    have k : ((d + (2 * u + 1) * (2 * u + 1) : ℕ) : ℝ) = ((16384 : ℕ) : ℝ) := by rw [hd]
    push_cast at k
    linarith
  unfold midV
  rw [e0]
  refine Nat.cast_div_le.trans (le_of_eq ?_)
  have m : grid.mid u j = dot (grid.n j) (codeMu 64 (fun k => (k : ℝ)) u) / 2 := rfl
  have mu : codeMu 64 (fun k => (k : ℝ)) u = ((16384 - (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1)) / (16384 + (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1)),
      (256 * (2 * (u : ℝ) + 1)) / (16384 + (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1))) := by
    refine Prod.ext ?_ ?_
    · change ((2 * (64 : ℝ)) ^ 2 - ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2) / ((2 * (64 : ℝ)) ^ 2 + ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2) =
        (16384 - (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1)) / (16384 + (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1))
      have n1 : (2 * (64 : ℝ)) ^ 2 - ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2 = 16384 - (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1) := by push_cast; ring
      have n2 : (2 * (64 : ℝ)) ^ 2 + ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2 = 16384 + (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1) := by push_cast; ring
      rw [n1, n2]
    · change (2 * ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) * (2 * (64 : ℝ))) / ((2 * (64 : ℝ)) ^ 2 + ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2) =
        (256 * (2 * (u : ℝ) + 1)) / (16384 + (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1))
      have n1 : 2 * ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) * (2 * (64 : ℝ)) = 256 * (2 * (u : ℝ) + 1) := by push_cast; ring
      have n2 : (2 * (64 : ℝ)) ^ 2 + ((u : ℝ) + ((u + 1 : ℕ) : ℝ)) ^ 2 = 16384 + (2 * (u : ℝ) + 1) * (2 * (u : ℝ) + 1) := by push_cast; ring
      rw [n1, n2]
  rw [m, grid_n hj, mu, dot_mk]
  push_cast
  rw [dr]
  ring

/-! ## 2. Integer vectors -/

/-- An integer vector as a vector. -/
def rv (n : Int × Int) : Vec := ((n.1 : ℝ), (n.2 : ℝ))

def qq : Q4 → Quarter
  | .q0 => .r0
  | .q1 => .r1
  | .q2 => .r2
  | .q3 => .r3

theorem mem_qs (c : Q4) : c ∈ qs := by cases c <;> simp [qs]

theorem qq_surj (a : Quarter) : ∃ c, qq c = a := by
  cases a
  · exact ⟨.q0, rfl⟩
  · exact ⟨.q1, rfl⟩
  · exact ⟨.q2, rfl⟩
  · exact ⟨.q3, rfl⟩

theorem qq_ne {b : Quarter} (hb : b ≠ .r0) : ∃ e ∈ [Q4.q1, Q4.q2, Q4.q3], qq e = b := by
  cases b
  · exact absurd rfl hb
  · exact ⟨.q1, by simp, rfl⟩
  · exact ⟨.q2, by simp, rfl⟩
  · exact ⟨.q3, by simp, rfl⟩

theorem rv_turn (c : Q4) (n : Int × Int) : rv (turnI c n) = turn (qq c) (rv n) := by
  cases c
  · rfl
  · exact Prod.ext (Int.cast_neg n.2) rfl
  · exact Prod.ext (Int.cast_neg n.1) (Int.cast_neg n.2)
  · exact Prod.ext rfl (Int.cast_neg n.1)

theorem cast_dotI (a b : Int × Int) : ((dotI a b : ℤ) : ℝ) = dot (rv a) (rv b) := by
  unfold dotI
  rw [Int.cast_add, Int.cast_mul, Int.cast_mul]
  first | done | rfl

theorem rv_nI {j : ℕ} (h : j ≤ 64) : rv (nI j) = grid.n j := by
  rw [grid_n h]
  exact Prod.ext (Int.cast_natCast (nc j)) (Int.cast_natCast (ns j))

theorem mark_int : ∀ i : Fin 45, ((markN i.val).1 : ℤ) = nx i.val ∧ ((markN i.val).2 : ℤ) = ny i.val := by decide +kernel

theorem dot_spot (n : Vec) (i : Fin 45) : dot n (spot i) * 1000000 = dot n (rv (markI i.val)) := by
  have e : spot i = (((nx i.val : ℤ) : ℝ) / 1000000, ((ny i.val : ℤ) : ℝ) / 1000000) := rfl
  have f : rv (markI i.val) = (((nx i.val : ℤ) : ℝ), ((ny i.val : ℤ) : ℝ)) :=
    Prod.ext (congrArg (fun z : ℤ => (z : ℝ)) (mark_int i).1) (congrArg (fun z : ℤ => (z : ℝ)) (mark_int i).2)
  rw [e, f, dot_right, dot_right]
  ring

theorem dot_rv_sub (a b : Int × Int) (x : Vec) : dot (rv (a.1 - b.1, a.2 - b.2)) x = dot (rv a) x - dot (rv b) x := by
  have e : dot (rv (a.1 - b.1, a.2 - b.2)) x = ((a.1 - b.1 : ℤ) : ℝ) * x.1 + ((a.2 - b.2 : ℤ) : ℝ) * x.2 := rfl
  have f : dot (rv a) x = (a.1 : ℝ) * x.1 + (a.2 : ℝ) * x.2 := rfl
  have g : dot (rv b) x = (b.1 : ℝ) * x.1 + (b.2 : ℝ) * x.2 := rfl
  rw [e, f, g, Int.cast_sub, Int.cast_sub]
  ring

/-- `hp n c` is the half-plane `n . x < c` (in units of 1/1000000). -/
theorem hp_holds {n : Int × Int} {c : Int} {x : Vec} (h : HPHolds (hp n c) x) : dot (rv n) x * 1000000 < (c : ℝ) := by
  have t : ∀ z : ℤ, ((z.toNat : ℕ) : ℝ) - (((-z).toNat : ℕ) : ℝ) = (z : ℝ) := by
    intro z
    have k : ((z.toNat : ℕ) : ℤ) - (((-z).toNat : ℕ) : ℤ) = z := by first | omega | exact Int.toNat_sub_toNat_neg z
    have k' := congrArg (fun w : ℤ => (w : ℝ)) k
    simp only [Int.cast_sub, Int.cast_natCast] at k'
    exact k'
  have a := t n.1
  have b := t n.2
  have d := t c
  have h' : (((n.1).toNat : ℝ) * x.1 + ((n.2).toNat : ℝ) * x.2) * 1000000 + ((-c).toNat : ℝ) <
      (((-n.1).toNat : ℝ) * x.1 + ((-n.2).toNat : ℝ) * x.2) * 1000000 + (c.toNat : ℝ) := h
  have e : dot (rv n) x = (n.1 : ℝ) * x.1 + (n.2 : ℝ) * x.2 := rfl
  rw [e, ← a, ← b, ← d]
  linarith

/-! ## 3. The rules of one bin, one after the other -/

theorem carveH_nil (hs : List HP) : carveH hs [] = [] := rfl

theorem fold_nil : ∀ L : List (List HP), L.foldl (fun p r => carveH r p) [] = [] := by
  intro L
  induction L with
  | nil => rfl
  | cons r L ih =>
    change List.foldl (fun p r => carveH r p) (carveH r []) L = []
    rw [carveH_nil]
    exact ih

/-- A point that is lost on the way was lost by one rule, so it lies in the region of that rule. -/
theorem fold_sound : ∀ (L : List (List HP)) {p : Poly} {x : Vec}, x ∈ hullP p → x ∉ hullP (L.foldl (fun p r => carveH r p) p) →
    ∃ r ∈ L, ∀ h ∈ r, HPHolds h x := by
  intro L
  induction L with
  | nil => intro p x hx hout; exact absurd hx hout
  | cons r L ih =>
    intro p x hx hout
    have hout' : x ∉ hullP (L.foldl (fun p r => carveH r p) (carveH r p)) := hout
    by_cases m : x ∈ hullP (carveH r p)
    · obtain ⟨r', hr', k⟩ := ih m hout'
      exact ⟨r', List.mem_cons_of_mem _ hr', k⟩
    · exact ⟨r, List.mem_cons_self, carveH_sound hx m⟩

theorem rulesOf_getD {a b i u : ℕ} (hu : u < 64) : (rulesOf a b i).getD u [] = rules a b i u := by
  unfold rulesOf
  rw [Array.getD_eq_getD_getElem?, Array.getElem?_ofFn, dif_pos hu]
  first | done | rfl

theorem marksT_getD {a b i u : ℕ} (hu : u < 64) (t : Tile) :
    (marksT (rulesOf a b i) t).getD u [] = (rules a b i u).foldl (fun p r => carveH r p) (t.getD u []) := by
  have e : (marksT (rulesOf a b i) t).getD u [] = ((rulesOf a b i).getD u []).foldl (fun p r => carveH r p) (t.getD u []) :=
    getD_mapIdx (fun u p => ((rulesOf a b i).getD u []).foldl (fun p r => carveH r p) p) (fun u => fold_nil _) t u
  rw [e, rulesOf_getD hu]

/-! ## 4. The three kinds of rules -/

theorem own_of {c : Q4} {i : Fin 45} {u : ℕ} {x : Vec} (hu : u < 64) (h : ∀ g ∈ ownPlanes i.val u c, HPHolds g x) :
    dot (turn (qq c) (grid.n u)) x < dot (turn (qq c) (grid.n u)) (spot i) - grid.len u / 2 ∧
      dot (turn (qq c) (grid.n (u + 1))) x < dot (turn (qq c) (grid.n (u + 1))) (spot i) - grid.len (u + 1) / 2 := by
  have each : ∀ j, j ≤ 64 → j ∈ [u, u + 1] →
      dot (turn (qq c) (grid.n j)) x < dot (turn (qq c) (grid.n j)) (spot i) - grid.len j / 2 := by
    intro j hj mem
    have m : hp (turnI c (nI j)) (dotI (turnI c (nI j)) (markI i.val) - 500000 * (nl j : ℤ)) ∈ ownPlanes i.val u c :=
      List.mem_map.mpr ⟨j, mem, rfl⟩
    have k := hp_holds (h _ m)
    rw [Int.cast_sub, Int.cast_mul, cast_dotI, rv_turn, rv_nI hj, ← dot_spot _ i, Int.cast_natCast (nl j), ← grid_len hj] at k
    push_cast at k
    linarith
  exact ⟨each u hu.le (by simp), each (u + 1) hu (by simp)⟩

theorem foreign_of {z : Fin 45} {u : ℕ} {x : Vec} (hu : u < 64) (h : ∀ g ∈ foreignPlanes z.val u, HPHolds g x) (c : Q4) :
    dot (turn (qq c) (grid.n u)) x < dot (turn (qq c) (grid.n u)) (spot z) + grid.mid u u ∧
      dot (turn (qq c) (grid.n (u + 1))) x < dot (turn (qq c) (grid.n (u + 1))) (spot z) + grid.mid u (u + 1) := by
  have each : ∀ j, j ≤ 64 → j ∈ [u, u + 1] →
      dot (turn (qq c) (grid.n j)) x < dot (turn (qq c) (grid.n j)) (spot z) + grid.mid u j := by
    intro j hj mem
    have m : hp (turnI c (nI j)) (dotI (turnI c (nI j)) (markI z.val) + (midV u j : ℤ)) ∈ foreignPlanes z.val u :=
      List.mem_flatMap.mpr ⟨c, mem_qs c, List.mem_map.mpr ⟨j, mem, rfl⟩⟩
    have k := hp_holds (h _ m)
    rw [Int.cast_add, cast_dotI, rv_turn, rv_nI hj, ← dot_spot _ z, Int.cast_natCast (midV u j)] at k
    have g := mid_ge hu hj
    linarith
  exact ⟨each u hu.le (by simp), each (u + 1) hu (by simp)⟩

theorem nearest_of {i z : Fin 45} {u : ℕ} {c : Q4} {x : Vec} (h : ∀ g ∈ nearestPlanes i.val z.val u c, HPHolds g x) {j : ℕ}
    (hj : j ≤ 64) (mem : j ∈ [u, u + 1]) (b : Quarter) (hb : b ≠ .r0) :
    dot (turn b (turn (qq c) (grid.n j))) x - dot (turn (qq c) (grid.n j)) x <
      dot (turn b (turn (qq c) (grid.n j))) (spot z) - dot (turn (qq c) (grid.n j)) (spot i) := by
  obtain ⟨e, he, rfl⟩ := qq_ne hb
  have m : hp ((turnI e (turnI c (nI j))).1 - (turnI c (nI j)).1, (turnI e (turnI c (nI j))).2 - (turnI c (nI j)).2)
      (dotI (turnI e (turnI c (nI j))) (markI z.val) - dotI (turnI c (nI j)) (markI i.val)) ∈ nearestPlanes i.val z.val u c :=
    List.mem_flatMap.mpr ⟨j, mem, List.mem_map.mpr ⟨e, he, rfl⟩⟩
  have k := hp_holds (h _ m)
  rw [dot_rv_sub (turnI e (turnI c (nI j))) (turnI c (nI j)) x, Int.cast_sub, cast_dotI, cast_dotI, rv_turn e, rv_turn c, rv_nI hj,
    ← dot_spot _ z, ← dot_spot _ i] at k
  linarith

theorem ahead_of {i z : Fin 45} {u : ℕ} {c : Q4} (hu : u < 64) (h : ahead i.val z.val u c = true) :
    0 < dot (turn (qq c) (grid.n u)) (spot z) - dot (turn (qq c) (grid.n u)) (spot i) ∧
      0 < dot (turn (qq c) (grid.n (u + 1))) (spot z) - dot (turn (qq c) (grid.n (u + 1))) (spot i) := by
  unfold ahead at h
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  have each : ∀ j, j ≤ 64 → 0 < dotI (turnI c (nI j)) (markI z.val) - dotI (turnI c (nI j)) (markI i.val) →
      0 < dot (turn (qq c) (grid.n j)) (spot z) - dot (turn (qq c) (grid.n j)) (spot i) := by
    intro j hj k
    have k' : (0 : ℝ) < ((dotI (turnI c (nI j)) (markI z.val) - dotI (turnI c (nI j)) (markI i.val) : ℤ) : ℝ) := Int.cast_pos.mpr k
    rw [Int.cast_sub, cast_dotI, cast_dotI, rv_turn, rv_nI hj, ← dot_spot _ z, ← dot_spot _ i] at k'
    linarith
  exact ⟨each u hu.le h.1, each (u + 1) hu h.2⟩

/-! ## 5. The root -/

theorem between {lo hi t : ℝ} (h1 : lo ≤ t) (h2 : t ≤ hi) : ∃ a b : ℝ, 0 ≤ a ∧ 0 ≤ b ∧ a + b = 1 ∧ a * lo + b * hi = t := by
  have k : t ∈ segment ℝ lo hi := by
    rw [segment_eq_Icc (h1.trans h2)]
    exact ⟨h1, h2⟩
  obtain ⟨a, b, ha, hb, hab, e⟩ := k
  exact ⟨a, b, ha, hb, hab, e⟩

/-- A point of the box is in the hull of the four corners. -/
theorem box_hull {w : ℕ} {x : Vec} (h1 : (w : ℝ) ≤ x.1 * 1000000) (h2 : x.1 * 1000000 ≤ 7000000 - (w : ℝ)) (h3 : (w : ℝ) ≤ x.2 * 1000000)
    (h4 : x.2 * 1000000 ≤ 7000000 - (w : ℝ)) : x ∈ hullP (boxP w) := by
  have hw : w ≤ 7000000 := by
    have k : (w : ℝ) ≤ ((7000000 : ℕ) : ℝ) := by push_cast; linarith
    exact Nat.cast_le.mp k
  obtain ⟨W, hW⟩ : ∃ W : ℕ, Prog43.S - w = W := ⟨_, rfl⟩
  have e : (W : ℝ) = 7000000 - (w : ℝ) := by
    rw [← hW]
    change ((7000000 - w : ℕ) : ℝ) = _
    rw [Nat.cast_sub hw]
    first | done | norm_num
  obtain ⟨a, b, ha, hb, hab, k1⟩ := between h1 h2
  obtain ⟨a', b', ha', hb', hab', k2⟩ := between h3 h4
  have conv : Convex ℝ (hullP (boxP w)) := convex_convexHull ℝ (corners (boxP w))
  have c1 : up (w, w) ∈ hullP (boxP w) := mem_hullP_of_mem (by simp [boxP])
  have c2 : up (W, w) ∈ hullP (boxP w) := mem_hullP_of_mem (by simp [boxP, hW])
  have c3 : up (W, W) ∈ hullP (boxP w) := mem_hullP_of_mem (by simp [boxP, hW])
  have c4 : up (w, W) ∈ hullP (boxP w) := mem_hullP_of_mem (by simp [boxP, hW])
  have d := conv (conv c1 c2 ha hb hab) (conv c4 c3 ha hb hab) ha' hb' hab'
  have ex : a' • (a • up (w, w) + b • up (W, w)) + b' • (a • up (w, W) + b • up (W, W)) = x := by
    refine Prod.ext ?_ ?_
    · simp only [Prod.fst_add, Prod.smul_fst, smul_eq_mul, up]
      rw [e]
      linear_combination ((a * (w : ℝ) + b * (7000000 - (w : ℝ))) / 1000000) * hab' + (1 / 1000000) * k1
    · simp only [Prod.snd_add, Prod.smul_snd, smul_eq_mul, up]
      rw [e]
      linear_combination ((a' * (w : ℝ) + b' * (7000000 - (w : ℝ))) / 1000000) * hab + (1 / 1000000) * k2
  rw [← ex]
  exact d

theorem rootT_getD {u : ℕ} (hu : u < 64) : rootT.getD u [] = boxP (wallV u) := by
  unfold rootT
  rw [Array.getD_eq_getD_getElem?, Array.getElem?_ofFn, dif_pos hu]
  first | done | rfl

theorem get_root (i : Fin 45) : Prog43.get root i.val = rootT := by
  unfold Prog43.get Prog43.root
  rw [Array.getD_eq_getD_getElem?, Array.getElem?_ofFn, dif_pos i.isLt]
  first | done | rfl

theorem root_size (i : Fin 45) : i.val < root.size := by
  unfold Prog43.root
  rw [Array.size_ofFn]
  exact i.isLt

end MarksAux

open MarksAux

/-- **Marks.** -/
theorem marks_step (p q i : Fin 45) (s : State) (hi : i ∉ ({p, q} : Finset (Fin 45)))
    (next : Refuted {p, q} (semS (put s i.val (marksT (rulesOf p.val q.val i.val) (Prog43.get s i.val))))) : Refuted {p, q} (semS s) := by
  refine put_step next fun k => ?_
  refine marks_places (K := semS s) grid reachOf reach_le hi (P := fun u => hullP ((Prog43.get s i.val).getD u []))
    (P' := fun u => hullP ((marksT (rulesOf p.val q.val i.val) (Prog43.get s i.val)).getD u [])) rfl ?_ k
  intro u hu x hx hout
  have hx' : x ∈ hullP ((Prog43.get s i.val).getD u []) := hx
  have hout' : x ∉ hullP ((rules p.val q.val i.val u).foldl (fun p r => carveH r p) ((Prog43.get s i.val).getD u [])) := by
    rw [← marksT_getD hu]
    exact hout
  obtain ⟨r, hr, hall⟩ := fold_sound _ hx' hout'
  unfold rules at hr
  rcases List.mem_append.mp hr with hr | hr
  · rcases List.mem_append.mp hr with hr | hr
    · obtain ⟨c, _, rfl⟩ := List.mem_map.mp hr
      exact Or.inr (Or.inl ⟨qq c, own_of hu hall⟩)
    · obtain ⟨z, hz, rfl⟩ := List.mem_map.mp hr
      obtain ⟨zl, zt⟩ := List.mem_filter.mp hz
      have zlt : z < 45 := List.mem_range.mp zl
      simp only [Bool.and_eq_true, decide_eq_true_eq] at zt
      obtain ⟨⟨zf, zn⟩, _⟩ := zt
      obtain ⟨z, rfl⟩ : ∃ z' : Fin 45, z'.val = z := ⟨⟨z, zlt⟩, rfl⟩
      refine Or.inr (Or.inr (Or.inl ⟨z, (free_iff p q z).mp zf, fun e => zn (by rw [e]), fun a => ?_⟩))
      obtain ⟨c, rfl⟩ := qq_surj a
      exact foreign_of hu hall c
  · obtain ⟨z, hz, hr⟩ := List.mem_flatMap.mp hr
    obtain ⟨zl, _⟩ := List.mem_filter.mp hz
    have zlt : z < 45 := List.mem_range.mp zl
    obtain ⟨z, rfl⟩ : ∃ z' : Fin 45, z'.val = z := ⟨⟨z, zlt⟩, rfl⟩
    obtain ⟨c, hc, rfl⟩ := List.mem_map.mp hr
    have front := (List.mem_filter.mp hc).2
    exact Or.inr (Or.inr (Or.inr ⟨z, qq c, ahead_of hu front, fun b hb => nearest_of hall hu.le (by simp) b hb,
      fun b hb => nearest_of hall hu (by simp) b hb⟩))

/-- **The root**: every tile of a packing has its centre in the box that the walls leave. -/
theorem root_mem {V : Finset (Fin 45)} {T : Fin 45 → USq} (f : Family V T) (i : Fin 45) (hi : i ∉ V) : T i ∈ sem rootT := by
  obtain ⟨u, hu, b⟩ := grid_bins (T i)
  refine ⟨u, hu, b, ?_⟩
  change centre (T i) ∈ hullP (rootT.getD u [])
  rw [rootT_getD hu]
  obtain ⟨⟨w1, w2⟩, ⟨w3, w4⟩⟩ := walls (f.fit i hi)
  have k := reach_le u hu (T i) b
  have g := wall_le hu
  refine box_hull ?_ ?_ ?_ ?_
  · change (wallV u : ℝ) ≤ (T i).x * 1000000
    linarith
  · change (T i).x * 1000000 ≤ 7000000 - (wallV u : ℝ)
    linarith
  · change (wallV u : ℝ) ≤ (T i).y * 1000000
    linarith
  · change (T i).y * 1000000 ≤ 7000000 - (wallV u : ℝ)
    linarith

namespace MarksAux

/-- The root of a class with a mirror image: the tile of `o` has its centre in the left half. -/
theorem half_mem {V : Finset (Fin 45)} {T : Fin 45 → USq} (f : Family V T) (o : Fin 45) (k : (T o).x ≤ 7 / 2) :
    ∀ i, i ∉ V → T i ∈ semS (put root o.val (splitLow false (fun _ => 3500000) (Prog43.get root o.val))) i := by
  intro i hi
  rw [semS_put root o _ (root_size o)]
  by_cases e : i = o
  · subst e
    rw [Function.update_self, get_root]
    obtain ⟨u, hu, b, c⟩ := root_mem f i hi
    refine ⟨u, hu, b, ?_⟩
    change centre (T i) ∈ hullP ((splitLow false (fun _ => 3500000) rootT).getD u [])
    by_contra out
    have c' : centre (T i) ∈ hullP (rootT.getD u []) := c
    have g : (splitLow false (fun _ => 3500000) rootT).getD u [] = carveH [gtH false 3500000 0] (rootT.getD u []) :=
      getD_mapIdx (fun k p => carveH [gtH false 3500000 0] p) (fun k => carveH_nil _) rootT u
    rw [g] at out
    have w := carveH_sound c' out (gtH false 3500000 0) (List.mem_singleton.mpr rfl)
    have w' : ((((0 : ℕ) : ℝ)) * (T i).x + ((0 : ℕ) : ℝ) * (T i).y) * 1000000 + ((3500000 : ℕ) : ℝ) <
        ((((1 : ℕ) : ℝ)) * (T i).x + ((0 : ℕ) : ℝ) * (T i).y) * 1000000 + ((0 : ℕ) : ℝ) := w
    push_cast at w'
    linarith
  · rw [Function.update_of_ne e]
    change T i ∈ sem (Prog43.get root i.val)
    rw [get_root]
    exact root_mem f i hi

/-- What `axisTile` promises. -/
theorem axis_some {a b o : ℕ} (e : axisTile a b = some o) :
    ((List.range 45).all fun i => free a b (mirN i) == free a b i) = true ∧ (free a b o && Nat.beq (mirN o) o) = true := by
  unfold axisTile at e
  by_cases all : ((List.range 45).all fun i => free a b (mirN i) == free a b i) = true
  · rw [if_pos all] at e
    have k := List.find?_some e
    exact ⟨all, k⟩
  · rw [if_neg all] at e
    cases e

end MarksAux

/-- **The end of a class**: a derivation from its root excludes it. -/
theorem not_realizes_of_ref_root (p q : Fin 45) (h : Refuted {p, q} (semS (rootOf p.val q.val))) : ¬Realizes 7 rack {p, q} := by
  intro r
  obtain ⟨T, f⟩ := family_of_realizes r
  cases e : axisTile p.val q.val with
  | none =>
    have g : rootOf p.val q.val = root := by simp only [rootOf, e]
    rw [g] at h
    refine h.sound T f fun i hi => ?_
    change T i ∈ sem (Prog43.get root i.val)
    rw [get_root]
    exact root_mem f i hi
  | some o =>
    have g : rootOf p.val q.val = put root o (splitLow false (fun _ => 3500000) (Prog43.get root o)) := by simp only [rootOf, e]
    rw [g] at h
    obtain ⟨all, good⟩ := axis_some e
    rw [Bool.and_eq_true] at good
    obtain ⟨g1, g2⟩ := good
    have lt : o < 45 := by
      unfold free at g1
      simp only [Bool.and_eq_true, decide_eq_true_eq] at g1
      exact g1.1.1
    obtain ⟨o, rfl⟩ : ∃ o' : Fin 45, o'.val = o := ⟨⟨o, lt⟩, rfl⟩
    have sym : ∀ i, i ∉ ({p, q} : Finset (Fin 45)) → idxX i ∉ ({p, q} : Finset (Fin 45)) := by
      intro i hi
      have k : (free p.val q.val (mirN i.val) == free p.val q.val i.val) = true :=
        List.all_eq_true.mp all i.val (List.mem_range.mpr i.isLt)
      have k' : free p.val q.val (mirN i.val) = free p.val q.val i.val := eq_of_beq k
      refine (free_iff p q (idxX i)).mp ?_
      change free p.val q.val (mirN i.val) = true
      rw [k']
      exact (free_iff p q i).mpr hi
    have axis : idxX o = o := Fin.ext (Nat.eq_of_beq_eq_true g2)
    rcases le_total (T o).x (7 / 2) with k | k
    · exact h.sound T f (half_mem f o k)
    · refine h.sound _ (f.mirror sym) (half_mem (f.mirror sym) o ?_)
      change 7 - (T (idxX o)).x ≤ 7 / 2
      rw [axis]
      linarith

end SqPack.T2.Opus.N43.Sound43

#print axioms SqPack.T2.Opus.N43.Sound43.marks_step
#print axioms SqPack.T2.Opus.N43.Sound43.root_mem
#print axioms SqPack.T2.Opus.N43.Sound43.not_realizes_of_ref_root
