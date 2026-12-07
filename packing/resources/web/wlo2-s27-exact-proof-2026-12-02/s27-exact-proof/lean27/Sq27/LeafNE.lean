import Sq27.LeafGeom

/-!
The corner test in the northeast frame: `cornerOk` accepts boxes of nine squares, then the squares
in these boxes, in a container of side `L ≥ 5`, force `5 + √2/2 ≤ L`.
-/

namespace Sq27

open SqLeaf27 S27Endpoint Sq26

/-- The boxes contain the pose: `(x, y)` of the centre, `min |sin θ| |cos θ|` of the angle. -/
def InBox (b : Box) (p : Pt) (θ : ℝ) : Prop :=
  (b.xl : ℝ) ≤ p.1 ∧ p.1 ≤ b.xu ∧ (b.yl : ℝ) ≤ p.2 ∧ p.2 ≤ b.yu ∧
  (b.tl : ℝ) ≤ min |Real.sin θ| |Real.cos θ| ∧ min |Real.sin θ| |Real.cos θ| ≤ (b.tu : ℝ)

/-- **One row.**  Four tiles `F 0, ..., F 3` in the frame of a row whose boxes (`Corner`s, up to the
shifts `sU`, `sV` of the frame) are accepted by `rowChordsOk` and `tipOk`: the support bound of
`S27Endpoint.projected_row_support` and the offsets of the tip from the middle square. -/
theorem row_all {a o1 o2 o3 : Corner} {along across : Iv}
    (hchords : rowChordsOk a o1 o2 o3 = true) (htip : tipOk a along across = true)
    (F : Fin 4 → Tile) (sU sV : ℝ)
    (unit : ∀ i, (F i).c ^ 2 + (F i).s ^ 2 = 1) (cpos : ∀ i, 0 ≤ (F i).c)
    (t0 : |(F 0).s| ≤ (a.tmax : ℝ)) (t1 : |(F 1).s| ≤ (o1.tmax : ℝ))
    (t2 : |(F 2).s| ≤ (o2.tmax : ℝ)) (t3 : |(F 3).s| ≤ (o3.tmax : ℝ))
    (hU0 : Iv.Mem a.U ((F 0).x + sU)) (hU1 : Iv.Mem o1.U ((F 1).x + sU))
    (hU2 : Iv.Mem o2.U ((F 2).x + sU)) (hU3 : Iv.Mem o3.U ((F 3).x + sU))
    (hV0 : Iv.Mem a.V ((F 0).y + sV)) (hV1 : Iv.Mem o1.V ((F 1).y + sV))
    (hV2 : Iv.Mem o2.V ((F 2).y + sV)) (hV3 : Iv.Mem o3.V ((F 3).y + sV))
    (apart : ∀ i j, i ≠ j → ∀ x y, (F i).inside x y → ¬ (F j).inside x y)
    (wallU : ∀ i u w, (F i).closed u w → 0 ≤ u)
    (floor : ∀ u w, (F 0).closed u w → 0 ≤ w)
    {A Q : ℝ} (hA : Iv.Mem along A) (hQ : Iv.Mem across Q)
    {a' b' : ℝ} (ha : a' ∈ Set.Icc (59 / 100 : ℝ) (81 / 100)) (hb : b' ∈ Set.Icc (59 / 100 : ℝ) (81 / 100)) :
    4 * a' + b' ≤ a' * ((F 0).x + ((F 0).c - (F 0).s) / 2) + b' * ((F 0).y + ((F 0).s + (F 0).c) / 2) ∧
    (0 ≤ (B : ℝ) - ((F 0).x + sU + ((F 0).c - (F 0).s) / 2) - A ∧
      (B : ℝ) - ((F 0).x + sU + ((F 0).c - (F 0).s) / 2) - A ≤ 61 / 100) ∧
    (0 ≤ Q - ((F 0).y + sV + ((F 0).s + (F 0).c) / 2) ∧
      Q - ((F 0).y + sV + ((F 0).s + (F 0).c) / 2) ≤ 61 / 100) := by
  have tip := tipOk_sound htip hU0 hV0 hA hQ (unit 0) (cpos 0) t0
  have dd {o : Corner} {i : Fin 4} (hU : Iv.Mem o.U ((F i).x + sU)) (hV : Iv.Mem o.V ((F i).y + sV)) :
      Iv.Mem (o.U.sub a.U) ((F i).x - (F 0).x) ∧ Iv.Mem (o.V.sub a.V) ((F i).y - (F 0).y) := by
    refine ⟨?_, ?_⟩
    · have := Iv.sub_mem hU hU0
      convert this using 1; ring
    · have := Iv.sub_mem hV hV0
      convert this using 1; ring
  obtain ⟨v, hv, hsw, cosine, clear, loc⟩ := rowChordsOk_sound hchords F unit cpos t0 t1 t2 t3
    (dd hU1 hV1) (dd hU2 hV2) (dd hU3 hV3)
  refine ⟨?_, tip.2.1, tip.2.2⟩
  exact row_bound F unit (cpos 0) apart wallU floor tip.1 hv hsw cosine clear loc ha hb

/-- The tile number of the `i`-th square of a row. -/
def rowIdx (r : Row4) (i : Fin 4) : ℕ := r.list.getD i.val 0

theorem rowIdx_ne {r : Row4} (h : r.list.Nodup) {i j : Fin 4} (hij : i ≠ j) :
    rowIdx r i ≠ rowIdx r j := by
  simp only [Row4.list, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or,
    List.nodup_nil, and_true] at h
  obtain ⟨⟨h01, h02, h03⟩, ⟨h12, h13⟩, h23⟩ := h
  fin_cases i <;> fin_cases j <;> simp_all [rowIdx, Row4.list] <;> omega

theorem cornerN_mem {b : Box} {p : Pt} {θ : ℝ} (hb : InBox b p θ) :
    Iv.Mem (b.corner false).U p.1 ∧ Iv.Mem (b.corner false).V ((B : ℝ) - p.2) ∧
    min |Real.sin θ| |Real.cos θ| ≤ ((b.corner false).tmax : ℝ) := by
  obtain ⟨hx1, hx2, hy1, hy2, ht1, ht2⟩ := hb
  refine ⟨⟨hx1, hx2⟩, ?_, ht2⟩
  have := Iv.sub_mem (Iv.pt_mem B) (show Iv.Mem ⟨b.yl, b.yu⟩ p.2 from ⟨hy1, hy2⟩)
  simpa [Box.corner] using this

theorem cornerE_mem {b : Box} {p : Pt} {θ : ℝ} (hb : InBox b p θ) :
    Iv.Mem (b.corner true).U p.2 ∧ Iv.Mem (b.corner true).V ((B : ℝ) - p.1) ∧
    min |Real.sin θ| |Real.cos θ| ≤ ((b.corner true).tmax : ℝ) := by
  obtain ⟨hx1, hx2, hy1, hy2, ht1, ht2⟩ := hb
  refine ⟨⟨hy1, hy2⟩, ?_, ht2⟩
  have := Iv.sub_mem (Iv.pt_mem B) (show Iv.Mem ⟨b.xl, b.xu⟩ p.1 from ⟨hx1, hx2⟩)
  simpa [Box.corner] using this

theorem rowIdx_mem (r : Row4) (i : Fin 4) : rowIdx r i ∈ r.list := by
  fin_cases i <;> simp [rowIdx, Row4.list]

/-- **The corner test in the northeast frame is sound.**  Nine squares in the boxes accepted by
`cornerOk` (the middle square `mid`, the row `rowN` along the north wall, the row `rowE` along the
east wall), with disjoint interiors, inside a container of side `L ≥ 5`: `L ≥ 5 + √2/2`. -/
theorem ne_sound {bs : Array Box} {mid : Nat} {rowN rowE : Row4}
    (h : cornerOk bs mid rowN rowE = true)
    (P : ℕ → Pt) (Θ : ℕ → ℝ)
    (hbox : ∀ i, i < bs.size → InBox (bs.getD i default) (P i) (Θ i))
    (hdisj : ∀ i j, i < bs.size → j < bs.size → i ≠ j →
      Disjoint (openSquare (P i) (Θ i)) (openSquare (P j) (Θ j)))
    {t : Pt} {L : ℝ} (hL : 5 ≤ L)
    (hin : ∀ i, i < bs.size → unitSquare (P i) (Θ i) ⊆ boardAt t L) :
    5 + Real.sqrt 2 / 2 ≤ L := by
  simp only [cornerOk, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at h
  obtain ⟨⟨⟨⟨⟨⟨hnodup, hlt⟩, h59⟩, tipN⟩, chN⟩, tipE⟩, chE⟩ := h
  -- indices
  have hmid : mid < bs.size := hlt mid (by simp)
  have hrN : ∀ i : Fin 4, rowIdx rowN i < bs.size := fun i =>
    hlt _ (by simp [rowIdx_mem rowN i])
  have hrE : ∀ i : Fin 4, rowIdx rowE i < bs.size := fun i =>
    hlt _ (by simp [rowIdx_mem rowE i])
  have hnd := hnodup
  simp only [List.cons_append, List.nodup_cons, List.mem_append, not_or, List.nodup_append] at hnd
  obtain ⟨⟨hmN, hmE⟩, hndN, hndE, -⟩ := hnd
  -- the middle square
  have hbm := hbox mid hmid
  have hm59 : 59 / 100 ≤ min |Real.sin (Θ mid)| |Real.cos (Θ mid)| := by
    have := hbm.2.2.2.2.1
    have h' := (Rat.cast_le (K := ℝ)).2 h59
    push_cast at h' this ⊢
    linarith
  have hsin59 : 59 / 100 ≤ |Real.sin (Θ mid)| := le_trans hm59 (min_le_left _ _)
  have hcos59 : 59 / 100 ≤ |Real.cos (Θ mid)| := le_trans hm59 (min_le_right _ _)
  let M : Tile := tileOf (P mid) (Θ mid)
  have hM : M.c ^ 2 + M.s ^ 2 = 1 := by
    simp only [M, tileOf]; rw [add_comm]; exact Real.sin_sq_add_cos_sq _
  obtain ⟨a, b, hab, ha, hb, hout⟩ := middle_ab hM hcos59 hsin59
  -- representatives of the angles
  have hrep : ∀ k, ∃ C S : ℝ, C ^ 2 + S ^ 2 = 1 ∧ 0 ≤ C ∧
      |S| = min |Real.sin (Θ k)| |Real.cos (Θ k)| ∧ RepOf (Θ k) C S := fun k => exists_rep (Θ k)
  choose C S hu hcn habs hrp using hrep
  let W : ℕ → Tile := fun k => ⟨(P k).1, (P k).2, C k, S k⟩
  have disjW : ∀ i j, i < bs.size → j < bs.size → i ≠ j → ∀ x y, (W i).inside x y →
      ¬ (W j).inside x y := by
    intro i j hi hj hij x y h1 h2
    exact Set.disjoint_left.1 (hdisj i j hi hj hij)
      (((hrp i).inside (P i) (x, y)).mpr h1) (((hrp j).inside (P j) (x, y)).mpr h2)
  have disjWM : ∀ i, i < bs.size → i ≠ mid → ∀ x y, (W i).inside x y → ¬ M.inside x y := by
    intro i hi him x y h1 h2
    exact Set.disjoint_left.1 (hdisj i mid hi hmid him)
      (((hrp i).inside (P i) (x, y)).mpr h1) ((mem_openSquare_tileOf (P mid) (Θ mid) (x, y)).2 h2)
  have inW : ∀ i, i < bs.size → ∀ x y, (W i).closed x y →
      t.1 ≤ x ∧ x ≤ t.1 + L ∧ t.2 ≤ y ∧ y ≤ t.2 + L := by
    intro i hi x y hc
    exact hin i hi (((hrp i).closed (P i) (x, y)).2 hc)
  -- the container
  obtain ⟨T1, hT1⟩ : ∃ T1 : ℝ, T1 = t.1 + L := ⟨_, rfl⟩
  obtain ⟨T2, hT2⟩ : ∃ T2 : ℝ, T2 = t.2 + L := ⟨_, rfl⟩
  have hAN : Iv.Mem ((Iv.pt B).sub ⟨(bs.getD mid default).xl, (bs.getD mid default).xu⟩)
      ((B : ℝ) - (P mid).1) := Iv.sub_mem (Iv.pt_mem B) ⟨hbm.1, hbm.2.1⟩
  have hQN : Iv.Mem ((Iv.pt B).sub ⟨(bs.getD mid default).yl, (bs.getD mid default).yu⟩)
      ((B : ℝ) - (P mid).2) := Iv.sub_mem (Iv.pt_mem B) ⟨hbm.2.2.1, hbm.2.2.2.1⟩
  -- the row along the north wall: frame (u, w) = (x - t1, T2 - y)
  let FN : Fin 4 → Tile := fun i => frameN t.1 T2 (W (rowIdx rowN i))
  have uN : ∀ i, (FN i).c ^ 2 + (FN i).s ^ 2 = 1 := by
    intro i; simp only [FN, frameN, W, neg_sq]; exact hu _
  have cN : ∀ i, 0 ≤ (FN i).c := fun i => hcn _
  have bN : ∀ i : Fin 4, InBox (bs.getD (rowIdx rowN i) default) (P (rowIdx rowN i))
      (Θ (rowIdx rowN i)) := fun i => hbox _ (hrN i)
  have tN : ∀ i : Fin 4, |(FN i).s| ≤
      (((bs.getD (rowIdx rowN i) default).corner false).tmax : ℝ) := by
    intro i; simp only [FN, frameN, W, abs_neg]; rw [habs]; exact (cornerN_mem (bN i)).2.2
  have UN : ∀ i : Fin 4, Iv.Mem ((bs.getD (rowIdx rowN i) default).corner false).U
      ((FN i).x + t.1) := by
    intro i; have := (cornerN_mem (bN i)).1; simpa [FN, frameN, W] using this
  have VN : ∀ i : Fin 4, Iv.Mem ((bs.getD (rowIdx rowN i) default).corner false).V
      ((FN i).y + ((B : ℝ) - T2)) := by
    intro i; have := (cornerN_mem (bN i)).2.1
    convert this using 1; simp only [FN, frameN, W]; ring
  have apN : ∀ i j, i ≠ j → ∀ x y, (FN i).inside x y → ¬ (FN j).inside x y := by
    intro i j hij x y h1 h2
    rw [frameN_inside] at h1 h2
    exact disjW _ _ (hrN i) (hrN j) (rowIdx_ne hndN hij) _ _ h1 h2
  have wN : ∀ i u w, (FN i).closed u w → 0 ≤ u := by
    intro i u w hc
    rw [frameN_closed] at hc
    have := (inW _ (hrN i) _ _ hc).1
    linarith
  have fN : ∀ u w, (FN 0).closed u w → 0 ≤ w := by
    intro u w hc
    rw [frameN_closed] at hc
    have := (inW _ (hrN 0) _ _ hc).2.2.2
    linarith
  obtain ⟨RN, r1N, r2N⟩ := row_all chN tipN FN t.1 ((B : ℝ) - T2) uN cN (tN 0) (tN 1) (tN 2) (tN 3)
    (UN 0) (UN 1) (UN 2) (UN 3) (VN 0) (VN 1) (VN 2) (VN 3) apN wN fN hAN hQN ha hb
  -- the row along the east wall: frame (u, w) = (y - t2, T1 - x)
  have hAE : Iv.Mem ((Iv.pt B).sub ⟨(bs.getD mid default).yl, (bs.getD mid default).yu⟩)
      ((B : ℝ) - (P mid).2) := hQN
  have hQE : Iv.Mem ((Iv.pt B).sub ⟨(bs.getD mid default).xl, (bs.getD mid default).xu⟩)
      ((B : ℝ) - (P mid).1) := hAN
  let FE : Fin 4 → Tile := fun i => frameE t.2 T1 (W (rowIdx rowE i))
  have uE : ∀ i, (FE i).c ^ 2 + (FE i).s ^ 2 = 1 := by
    intro i; simp only [FE, frameE, W]; exact hu _
  have cE : ∀ i, 0 ≤ (FE i).c := fun i => hcn _
  have bE : ∀ i : Fin 4, InBox (bs.getD (rowIdx rowE i) default) (P (rowIdx rowE i))
      (Θ (rowIdx rowE i)) := fun i => hbox _ (hrE i)
  have tE : ∀ i : Fin 4, |(FE i).s| ≤
      (((bs.getD (rowIdx rowE i) default).corner true).tmax : ℝ) := by
    intro i; simp only [FE, frameE, W]; rw [habs]; exact (cornerE_mem (bE i)).2.2
  have UE : ∀ i : Fin 4, Iv.Mem ((bs.getD (rowIdx rowE i) default).corner true).U
      ((FE i).x + t.2) := by
    intro i; have := (cornerE_mem (bE i)).1; simpa [FE, frameE, W] using this
  have VE : ∀ i : Fin 4, Iv.Mem ((bs.getD (rowIdx rowE i) default).corner true).V
      ((FE i).y + ((B : ℝ) - T1)) := by
    intro i; have := (cornerE_mem (bE i)).2.1
    convert this using 1; simp only [FE, frameE, W]; ring
  have apE : ∀ i j, i ≠ j → ∀ x y, (FE i).inside x y → ¬ (FE j).inside x y := by
    intro i j hij x y h1 h2
    rw [frameE_inside] at h1 h2
    exact disjW _ _ (hrE i) (hrE j) (rowIdx_ne hndE hij) _ _ h1 h2
  have wE : ∀ i u w, (FE i).closed u w → 0 ≤ u := by
    intro i u w hc
    rw [frameE_closed] at hc
    have := (inW _ (hrE i) _ _ hc).2.2.1
    linarith
  have fE : ∀ u w, (FE 0).closed u w → 0 ≤ w := by
    intro u w hc
    rw [frameE_closed] at hc
    have := (inW _ (hrE 0) _ _ hc).2.1
    linarith
  obtain ⟨RE, q1E, q2E⟩ := row_all chE tipE FE t.2 ((B : ℝ) - T1) uE cE (tE 0) (tE 1) (tE 2) (tE 3)
    (UE 0) (UE 1) (UE 2) (UE 3) (VE 0) (VE 1) (VE 2) (VE 3) apE wE fE hAE hQE hb ha
  -- the tips and the endpoint lemma
  have hmN0 : rowIdx rowN 0 ≠ mid := fun h' => hmN (h' ▸ rowIdx_mem rowN 0)
  have hmE0 : rowIdx rowE 0 ≠ mid := fun h' => hmE (h' ▸ rowIdx_mem rowE 0)
  have hpN : Outside a b (L - ((FN 0).x + ((FN 0).c - (FN 0).s) / 2) - (T1 - (P mid).1))
      (((FN 0).y + ((FN 0).s + (FN 0).c) / 2) - (T2 - (P mid).2)) := by
    have hc := (frameN_closed t.1 T2 (W (rowIdx rowN 0)) _ _).1 (tip_closed (FN 0) (uN 0))
    have hno := closed_not_inside (disjWM _ (hrN 0) hmN0) hc
    have := hout _ _ hno
    have e1 : L - ((FN 0).x + ((FN 0).c - (FN 0).s) / 2) - (T1 - (P mid).1) =
        M.x - ((FN 0).x + ((FN 0).c - (FN 0).s) / 2 + t.1) := by
      simp only [M, tileOf]; rw [hT1]; ring
    have e2 : ((FN 0).y + ((FN 0).s + (FN 0).c) / 2) - (T2 - (P mid).2) =
        M.y - (T2 - ((FN 0).y + ((FN 0).s + (FN 0).c) / 2)) := by
      simp only [M, tileOf]; ring
    rw [e1, e2]; exact this
  have hpE : Outside a b
      (((FE 0).y + ((FE 0).s + (FE 0).c) / 2) - (T1 - (P mid).1))
      (L - ((FE 0).x + ((FE 0).c - (FE 0).s) / 2) - (T2 - (P mid).2)) := by
    have hc := (frameE_closed t.2 T1 (W (rowIdx rowE 0)) _ _).1 (tip_closed (FE 0) (uE 0))
    have hno := closed_not_inside (disjWM _ (hrE 0) hmE0) hc
    have := hout _ _ hno
    have e1 : ((FE 0).y + ((FE 0).s + (FE 0).c) / 2) - (T1 - (P mid).1) =
        M.x - (T1 - ((FE 0).y + ((FE 0).s + (FE 0).c) / 2)) := by
      simp only [M, tileOf]; ring
    have e2 : L - ((FE 0).x + ((FE 0).c - (FE 0).s) / 2) - (T2 - (P mid).2) =
        M.y - ((FE 0).x + ((FE 0).c - (FE 0).s) / 2 + t.2) := by
      simp only [M, tileOf]; rw [hT2]; ring
    rw [e1, e2]; exact this
  refine endpoint_from_offsets (rx := (FN 0).x + ((FN 0).c - (FN 0).s) / 2)
    (ry := (FN 0).y + ((FN 0).s + (FN 0).c) / 2) (qx := (FE 0).x + ((FE 0).c - (FE 0).s) / 2)
    (qy := (FE 0).y + ((FE 0).s + (FE 0).c) / 2) (a := a) (b := b) (L := L)
    (x := T1 - (P mid).1) (y := T2 - (P mid).2) ?_ ?_ ?_ ?_ RN RE hL hab ha hb hpN hpE
  · constructor <;> linarith [r1N.1, r1N.2]
  · constructor <;> linarith [r2N.1, r2N.2]
  · constructor <;> linarith [q1E.1, q1E.2]
  · constructor <;> linarith [q2E.1, q2E.2]

end Sq27
