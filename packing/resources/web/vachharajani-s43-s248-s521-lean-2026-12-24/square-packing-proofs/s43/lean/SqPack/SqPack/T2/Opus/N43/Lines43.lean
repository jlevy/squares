import SqPack.T2.Opus.N43.Cut43

/-! # Lines, strips, splits and dead tiles of `Prog43` are steps of the calculus -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.N43.Sound43

open SqPack.T2.Opus.Rules43 (Vec dot depth codeN codeN_lt codeN_last codeLen codeLen_lt codeLen_last)
open SqPack.T2.Opus.N43.Prog43
open SqPack.T2.Opus.Calculus43 (Places Refuted grid widthOf width_le empty_places rows_places columns_places stripRows_places stripColumns_places split_places)

namespace LinesAux

/-! ## Numbers -/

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

theorem dep_nat : ∀ j, j < 65 → (nc j + ns j) * (nc j + ns j) ≤ (nc j + ns j) * nl j + nl j * nl j ∧ 0 < nl j := by decide +kernel

theorem dep_le {j : ℕ} (h : j ≤ 64) : (dep j : ℝ) ≤ 1000000 * depth (grid.n j) (grid.len j) := by
  obtain ⟨le, pos⟩ := dep_nat j (by omega)
  rw [grid_n h, grid_len h]
  unfold dep depth
  refine Nat.cast_div_le.trans ?_
  have p : (0 : ℝ) < (nl j : ℝ) := by exact_mod_cast pos
  rw [Nat.cast_mul, Nat.cast_sub le]
  refine le_of_eq ?_
  generalize nc j = c at *
  generalize ns j = s at *
  generalize nl j = l at *
  have ne : (l : ℝ) ≠ 0 := p.ne'
  push_cast
  first
    | (rw [mul_div_assoc']; congr 1 <;> ring)
    | (field_simp; ring)
    | (field_simp; done)

theorem hT_le : ∀ k < 64, ((hT.getD k 0 : ℕ) : ℝ) ≤ 1000000 * widthOf k := by
  intro k hk
  have e : hT.getD k 0 = hV k := by
    unfold hT
    rw [Array.getD_eq_getD_getElem?, Array.getElem?_ofFn]
    simp [hk]
  rw [e]
  unfold hV widthOf
  by_cases c : k = 26
  · rw [if_pos c, if_pos c]; norm_num
  · rw [if_neg c, if_neg c, Nat.cast_min]
    have d0 := dep_le (j := k) (by omega)
    have d1 := dep_le (j := k + 1) (by omega)
    rw [mul_min_of_nonneg _ _ (by norm_num : (0 : ℝ) ≤ 1000000)]
    exact min_le_min d0 d1

/-! ## Coordinates -/

def coordR (ax : Bool) (x : Vec) : ℝ := if ax then x.2 else x.1

theorem gt_holds {ax : Bool} {c d : ℕ} {x : Vec} (h : HPHolds (gtH ax c d) x) : (c : ℝ) < coordR ax x * 1000000 + d := by
  unfold HPHolds gtH at h
  unfold coordR
  cases ax
  · simp only [Bool.false_eq_true, if_false] at h ⊢
    push_cast at h; linarith
  · simp only [if_true] at h ⊢
    push_cast at h; linarith

theorem lt_holds {ax : Bool} {c : ℕ} {x : Vec} (h : HPHolds (ltH ax c) x) : coordR ax x * 1000000 < c := by
  unfold HPHolds ltH at h
  unfold coordR
  cases ax
  · simp only [Bool.false_eq_true, if_false] at h ⊢
    push_cast at h; linarith
  · simp only [if_true] at h ⊢
    push_cast at h; linarith

theorem coordR_up (ax : Bool) (z : Pt) : coordR ax (up z) * 1000000 = (coord ax z : ℝ) := by
  unfold coordR up coord
  cases ax
  · simp only [Bool.false_eq_true, if_false]; field_simp
  · simp only [if_true]; field_simp

/-- The normal that reads one coordinate. -/
def unitN (ax : Bool) : Vec := if ax then (0, 1) else (1, 0)

theorem dot_unit (ax : Bool) (x : Vec) : dot (unitN ax) x = coordR ax x := by
  unfold unitN coordR dot
  cases ax <;> simp

theorem coord_hull_le {ax : Bool} {p : Poly} {c : ℝ} {x : Vec} (hx : x ∈ hullP p) (h : ∀ z ∈ p, (coord ax z : ℝ) ≤ c) :
    coordR ax x * 1000000 ≤ c := by
  have k := hull_le (n := unitN ax) (c := c / 1000000) hx (fun z hz => by
    rw [dot_unit, le_div_iff₀ (by norm_num), coordR_up]; exact h z hz)
  rw [dot_unit, le_div_iff₀ (by norm_num)] at k
  exact k

theorem coord_hull_ge {ax : Bool} {p : Poly} {c : ℝ} {x : Vec} (hx : x ∈ hullP p) (h : ∀ z ∈ p, c ≤ (coord ax z : ℝ)) :
    c ≤ coordR ax x * 1000000 := by
  have dn : ∀ y : Vec, dot (-(unitN ax).1, -(unitN ax).2) y = -coordR ax y := by
    intro y; rw [← dot_unit]; unfold dot; ring
  have k := hull_le (n := (-(unitN ax).1, -(unitN ax).2)) (c := -c / 1000000) hx (fun z hz => by
    rw [dn, le_div_iff₀ (by norm_num)]
    have := h z hz
    have e := coordR_up ax z
    linarith)
  rw [dn, le_div_iff₀ (by norm_num)] at k
  linarith

theorem covers_spec {ax : Bool} {lo up : ℕ} {t : Tile} (h : covers ax lo up t = true) :
    ∀ k < 64, ∀ x ∈ hullP (t.getD k []), coordR ax x * 1000000 ≤ lo + 1000000 * widthOf k ∧ (up : ℝ) ≤ coordR ax x * 1000000 + 1000000 * widthOf k := by
  intro k hk x hx
  unfold covers at h
  have h1 := List.all_eq_true.mp (List.all_eq_true.mp h k (List.mem_range.mpr hk))
  have w := hT_le k hk
  have a : ∀ z ∈ t.getD k [], coord ax z ≤ lo + hT.getD k 0 ∧ up ≤ coord ax z + hT.getD k 0 := by
    intro z hz
    have k1 := h1 z hz
    simp only [Bool.and_eq_true] at k1
    exact ⟨Nat.le_of_ble_eq_true k1.1, Nat.le_of_ble_eq_true k1.2⟩
  constructor
  · refine (coord_hull_le (c := (lo : ℝ) + (hT.getD k 0 : ℕ)) hx fun z hz => by exact_mod_cast (a z hz).1).trans ?_
    linarith
  · have := coord_hull_ge (ax := ax) (c := (up : ℝ) - (hT.getD k 0 : ℕ)) hx fun z hz => by
      have e : (up : ℝ) ≤ (coord ax z : ℝ) + (hT.getD k 0 : ℕ) := by exact_mod_cast (a z hz).2
      linarith
    linarith

/-! ## Lists of tiles -/

theorem nodup_of : ∀ {l : List ℕ}, nodupB l = true → l.Nodup := by
  intro l
  induction l with
  | nil => intro _; exact List.nodup_nil
  | cons a as ih =>
    intro h
    have h' : (!(as.elem a) && nodupB as) = true := h
    rw [Bool.and_eq_true] at h'
    refine List.nodup_cons.mpr ⟨?_, ih h'.2⟩
    intro k
    have h1 := h'.1
    rw [List.elem_eq_true_of_mem k] at h1
    cases h1

/-- A list of seven different free tiles as an injective family. -/
theorem family7 {p q : Fin 45} {l : List ℕ} (len : l.length = 7) (nd : l.Nodup) (fr : ∀ i ∈ l, free p.val q.val i = true) :
    ∃ t : Fin 7 → Fin 45, Function.Injective t ∧ (∀ m, t m ∉ ({p, q} : Finset (Fin 45))) ∧ ∀ m : Fin 7, (t m).val = l.get (m.cast len.symm) := by
  have lt : ∀ i ∈ l, i < 45 := by
    intro i hi
    have k := fr i hi
    unfold free at k
    simp only [Bool.and_eq_true, decide_eq_true_eq] at k
    exact k.1.1
  refine ⟨fun m => ⟨l.get (m.cast len.symm), lt _ (List.get_mem _ _)⟩, ?_, ?_, ?_⟩
  · intro a b e
    have e1 : l.get (a.cast len.symm) = l.get (b.cast len.symm) := congrArg Fin.val e
    have e2 := (List.nodup_iff_injective_get.mp nd) e1
    exact Fin.ext (by first | exact congrArg Fin.val e2 | simpa using congrArg Fin.val e2)
  · intro m
    refine (free_iff p q _).mp ?_
    exact fr _ (List.get_mem _ _)
  · intro m; rfl

theorem carveH_nil (hs : List HP) : carveH hs [] = [] := rfl

end LinesAux

open LinesAux

/-! ## The steps -/

theorem empty_step {p q i : Fin 45} {s : State} (hi : i ∉ ({p, q} : Finset (Fin 45))) (h : dead (Prog43.get s i.val) = true) :
    Refuted {p, q} (semS s) := by
  refine empty_places grid hi (P := fun u => hullP ((Prog43.get s i.val).getD u [])) rfl fun k _ => ?_
  have e : (Prog43.get s i.val).getD k [] = [] := by
    unfold dead at h
    rw [Array.getD_eq_getD_getElem?]
    by_cases c : k < (Prog43.get s i.val).size
    · have k1 := (Array.all_eq_true.mp h) k c
      rw [Array.getElem?_eq_getElem c]
      simpa using k1
    · rw [Array.getElem?_eq_none (by omega)]; rfl
  change hullP ((Prog43.get s i.val).getD k []) = ∅
  rw [e, hullP_nil]

theorem lines_step {p q : Fin 45} {s : State} (ax : Bool) (v : ℕ) (l : List ℕ) (h : sevenOk p.val q.val s ax v l = true) :
    Refuted {p, q} (semS s) := by
  unfold sevenOk at h
  simp only [Bool.and_eq_true] at h
  obtain ⟨⟨len, nd⟩, each⟩ := h
  have len' : l.length = 7 := Nat.eq_of_beq_eq_true len
  have ea : ∀ i ∈ l, free p.val q.val i = true ∧ covers ax v v (Prog43.get s i) = true := by
    intro i hi
    have k := List.all_eq_true.mp each i hi
    rw [Bool.and_eq_true] at k
    exact k
  obtain ⟨t, inj, ht, val⟩ := family7 len' (nodup_of nd) fun i hi => (ea i hi).1
  have cov : ∀ m, ∀ k < 64, ∀ x ∈ hullP ((Prog43.get s (t m).val).getD k []), |(v : ℝ) / 1000000 - coordR ax x| ≤ widthOf k := by
    intro m k hk x hx
    have c := (ea (t m).val (by rw [val m]; exact List.get_mem _ _)).2
    obtain ⟨c1, c2⟩ := covers_spec c k hk x hx
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  cases ax
  · exact columns_places grid widthOf width_le ((v : ℝ) / 1000000) t inj ht (fun m u => hullP ((Prog43.get s (t m).val).getD u [])) (fun m => rfl)
      fun m k hk x hx => by first | exact cov m k hk x hx | simpa [coordR] using cov m k hk x hx
  · exact rows_places grid widthOf width_le ((v : ℝ) / 1000000) t inj ht (fun m u => hullP ((Prog43.get s (t m).val).getD u [])) (fun m => rfl)
      fun m k hk x hx => by first | exact cov m k hk x hx | simpa [coordR] using cov m k hk x hx

theorem strip_step {p q : Fin 45} {s : State} (ax : Bool) (i : ℕ) (six : List ℕ) (lo up : ℕ) (ok : stripOk p.val q.val s ax i six lo up = true)
    (next : Refuted {p, q} (semS (put s i (stripT ax lo up (Prog43.get s i))))) : Refuted {p, q} (semS s) := by
  unfold stripOk at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨⟨⟨⟨len, nd⟩, fr⟩, le⟩, each⟩ := ok
  have len' : (i :: six).length = 7 := by rw [List.length_cons, Nat.eq_of_beq_eq_true len]
  have le' : lo ≤ up := Nat.le_of_ble_eq_true le
  obtain ⟨t, inj, ht, val⟩ := family7 len' (nodup_of nd) fun i hi => List.all_eq_true.mp fr i hi
  have t0 : (t 0).val = i := by
    have h := val 0
    first | exact h | simpa using h
  rw [← t0] at next
  refine put_step next fun next => ?_
  have cv : ∀ m, m ≠ 0 → covers ax lo up (Prog43.get s (t m).val) = true := by
    intro m hm
    obtain ⟨n, rfl⟩ := Fin.exists_succ_eq.mpr hm
    have len6 : six.length = 6 := Nat.eq_of_beq_eq_true len
    have e : (t n.succ).val = six.get (n.cast len6.symm) := by
      have h := val n.succ
      first | exact h | (rw [h]; rfl) | simpa using h
    rw [e]
    exact List.all_eq_true.mp each _ (List.get_mem _ _)
  have sx : ∀ m, m ≠ 0 → ∀ k < 64, ∀ x ∈ hullP ((Prog43.get s (t m).val).getD k []), ∀ v : ℝ, (lo : ℝ) / 1000000 ≤ v → v ≤ (up : ℝ) / 1000000 →
      |v - coordR ax x| ≤ widthOf k := by
    intro m hm k hk x hx v h1 h2
    obtain ⟨c1, c2⟩ := covers_spec (cv m hm) k hk x hx
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  have ct : ∀ k < 64, ∀ x ∈ hullP ((Prog43.get s (t 0).val).getD k []), x ∉ hullP ((stripT ax lo up (Prog43.get s (t 0).val)).getD k []) →
      ∃ v : ℝ, (lo : ℝ) / 1000000 ≤ v ∧ v ≤ (up : ℝ) / 1000000 ∧ |v - coordR ax x| ≤ widthOf k := by
    intro k hk x hx hout
    have g : (stripT ax lo up (Prog43.get s (t 0).val)).getD k [] =
        carveH [ltH ax (up + hT.getD k 0), gtH ax lo (hT.getD k 0)] ((Prog43.get s (t 0).val).getD k []) :=
      getD_mapIdx (fun k p => carveH [ltH ax (up + hT.getD k 0), gtH ax lo (hT.getD k 0)] p) (fun k => carveH_nil _) _ k
    rw [g] at hout
    have b := carveH_sound hx hout
    have b1 := lt_holds (b _ List.mem_cons_self)
    have b2 := gt_holds (b _ (List.mem_cons_of_mem _ List.mem_cons_self))
    push_cast at b1
    have w := hT_le k hk
    have lu : (lo : ℝ) ≤ up := by exact_mod_cast le'
    have wpos : 0 ≤ widthOf k := by
      have : (0 : ℝ) ≤ ((hT.getD k 0 : ℕ) : ℝ) := Nat.cast_nonneg _
      linarith
    rcases le_total (coordR ax x) ((lo : ℝ) / 1000000) with c | c
    · exact ⟨(lo : ℝ) / 1000000, le_rfl, by linarith, abs_le.mpr ⟨by linarith, by linarith⟩⟩
    · rcases le_total (coordR ax x) ((up : ℝ) / 1000000) with c' | c'
      · exact ⟨coordR ax x, c, c', by rw [sub_self, abs_zero]; exact wpos⟩
      · exact ⟨(up : ℝ) / 1000000, by linarith, le_rfl, abs_le.mpr ⟨by linarith, by linarith⟩⟩
  cases ax
  · exact stripColumns_places grid widthOf width_le ((lo : ℝ) / 1000000) ((up : ℝ) / 1000000) t inj ht
      (fun m u => hullP ((Prog43.get s (t m).val).getD u [])) (fun m => rfl) (fun u => hullP ((stripT false lo up (Prog43.get s (t 0).val)).getD u []))
      (fun m hm k hk x hx v h1 h2 => by first | exact sx m hm k hk x hx v h1 h2 | simpa [coordR] using sx m hm k hk x hx v h1 h2)
      (fun k hk x hx hout => by first | exact ct k hk x hx hout | simpa [coordR] using ct k hk x hx hout) next
  · exact stripRows_places grid widthOf width_le ((lo : ℝ) / 1000000) ((up : ℝ) / 1000000) t inj ht
      (fun m u => hullP ((Prog43.get s (t m).val).getD u [])) (fun m => rfl) (fun u => hullP ((stripT true lo up (Prog43.get s (t 0).val)).getD u []))
      (fun m hm k hk x hx v h1 h2 => by first | exact sx m hm k hk x hx v h1 h2 | simpa [coordR] using sx m hm k hk x hx v h1 h2)
      (fun k hk x hx hout => by first | exact ct k hk x hx hout | simpa [coordR] using ct k hk x hx hout) next

theorem split_step {p q i : Fin 45} {s : State} (ax : Bool) (cut : ℕ → ℕ) (hi : i ∉ ({p, q} : Finset (Fin 45)))
    (low : Refuted {p, q} (semS (put s i.val (splitLow ax cut (Prog43.get s i.val)))))
    (high : Refuted {p, q} (semS (put s i.val (splitHigh ax cut (Prog43.get s i.val))))) : Refuted {p, q} (semS s) := by
  refine put_step low fun low => ?_
  refine put_step high fun high => ?_
  refine split_places grid hi (P := fun u => hullP ((Prog43.get s i.val).getD u [])) (P1 := fun u => hullP ((splitLow ax cut (Prog43.get s i.val)).getD u []))
    (P2 := fun u => hullP ((splitHigh ax cut (Prog43.get s i.val)).getD u [])) rfl ?_ low high
  intro k hk x hx
  by_cases a : x ∈ hullP ((splitLow ax cut (Prog43.get s i.val)).getD k [])
  · exact Or.inl a
  by_cases b : x ∈ hullP ((splitHigh ax cut (Prog43.get s i.val)).getD k [])
  · exact Or.inr b
  exfalso
  have g1 : (splitLow ax cut (Prog43.get s i.val)).getD k [] = carveH [gtH ax (cut k) 0] ((Prog43.get s i.val).getD k []) :=
    getD_mapIdx (fun k p => carveH [gtH ax (cut k) 0] p) (fun k => carveH_nil _) _ k
  have g2 : (splitHigh ax cut (Prog43.get s i.val)).getD k [] = carveH [ltH ax (cut k)] ((Prog43.get s i.val).getD k []) :=
    getD_mapIdx (fun k p => carveH [ltH ax (cut k)] p) (fun k => carveH_nil _) _ k
  rw [g1] at a
  rw [g2] at b
  have hx' : x ∈ hullP ((Prog43.get s i.val).getD k []) := hx
  have a1 := gt_holds (carveH_sound hx' a (gtH ax (cut k) 0) (List.mem_singleton.mpr rfl))
  have b1 := lt_holds (carveH_sound hx' b (ltH ax (cut k)) (List.mem_singleton.mpr rfl))
  push_cast at a1
  linarith

end SqPack.T2.Opus.N43.Sound43
