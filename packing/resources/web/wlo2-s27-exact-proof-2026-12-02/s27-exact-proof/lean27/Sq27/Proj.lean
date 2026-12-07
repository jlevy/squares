import Sq27.LeafState
import SqLeaf27Check
import Sq27.Run
import Sq26Lean.Checker.TreeFastSound

/-!
# Projection trees: an accepted tree certificate gives `SideGEH`

A *projection tree* is a statement tree of `SqCheck.TreeCheck` (the certificate type `TCert`:
header, cuts, splits, leaves `E`, and the leaf lines `hleaf`) in which the leaf test is the corner
test `leafOk27` of `SqLeaf27`/`SqLeaf27State`.  The walk of the tree is the one of
packing-26-unit-squares (`runT`, with its cached variant `treeRunFastG`, which is what the compiled
checker `sqproj` runs); only the test at a leaf `hleaf` is ours, and it is proved sound in
`Sq27.LeafState` (`leafOk27_sound`).

`proj_runT_sound` is the generic induction over the tree.  It is a copy of
`Sq26.Tree.runT_sound` (packing-26-unit-squares, `Sq26Lean/Tree/Sound.lean`, MIT licence, Michael
Lingzhi Li): that file also contains the soundness of the s(26) leaf checker and imports its
machinery, which this project does not need, so the two generic statements (the tree induction and
the lines `RHALF`) are repeated here, with the same proofs.

`sideGEH_of_tree` is the instance for the rack of 27 squares: a certificate `tc` whose header is the
rack, whose assigned marks lie in the support `m`, with no `RHALF` and no `RBINS` lines, which the
cached walk with the leaf test `leafOk27` accepts, shows that the class of `m` has side at least
`H`.
-/

noncomputable section

namespace Sq27

open Sq26 Sq26.Tree SqCheck SqLeaf27

/-! ### The generic induction over a tree (copy of upstream) -/

theorem proj_idx_some {i : ℤ} {n k : ℕ} (h : idx? i n = some k) : k < n := by
  unfold idx? at h
  split at h
  · rename_i hc
    simp only [Bool.and_eq_true, decide_eq_true_eq] at hc
    injection h with h
    omega
  · cases h

theorem proj_runT_sound {env : Env} {leafOk : State → Bool} {Fam : Type*} {Inv : State → Fam → Prop}
    {S : Fam → Prop}
    (hcut : ∀ st used i a A B C r su, stepCut env st used i a A B C r = .ok su →
      ∀ F, Inv st F → Inv su.1 F)
    (hsplit : ∀ st (i : ℕ) (kind v : ℤ), i < env.ctx.tiles.size →
      (kind = 0 ∨ kind = 1 ∨ kind = 2) → ∀ F, Inv st F →
        Inv (st.modify i (splitRow kind v 0)) F ∨ Inv (st.modify i (splitRow kind v 1)) F)
    (hE : ∀ st (i : ℕ), i < env.ctx.tiles.size → (st.getD i #[]).all (·.isEmpty) = true →
      ∀ F, ¬ Inv st F)
    (hH : ∀ st, leafOk st = true → ∀ F, Inv st F → S F) :
    ∀ (fuel : ℕ) (st : State) (steps : List TStep) (used : List ℕ)
      (res : List TStep × List ℕ), runT env leafOk fuel st steps used = .ok res →
      ∀ F, Inv st F → S F := by
  intro fuel
  induction fuel with
  | zero =>
    intro st steps used res h
    simp [runT] at h
  | succ n ih =>
    intro st steps used res h F hF
    cases steps with
    | nil => simp [runT] at h
    | cons s rest =>
      cases s with
      | cut i a A B C r =>
        simp only [runT] at h
        split at h
        · cases h
        · rename_i su hsu
          exact ih _ _ _ _ h F (hcut _ _ _ _ _ _ _ _ _ hsu F hF)
      | leaf i =>
        simp only [runT] at h
        split at h
        · cases h
        · rename_i i' hi
          split at h
          · rename_i hall
            exact absurd hF (hE st i' (proj_idx_some hi) hall F)
          · cases h
      | hleaf =>
        simp only [runT] at h
        split at h
        · rename_i hl
          exact hH st hl F hF
        · cases h
      | split i kind v =>
        simp only [runT] at h
        split at h
        · cases h
        · rename_i i' hi
          split at h
          · cases h
          · rename_i hk
            have hk2 : ¬kind = 0 → ¬kind = 1 → kind = 2 := by simpa using hk
            have hk' : kind = 0 ∨ kind = 1 ∨ kind = 2 := by
              by_cases h0 : kind = 0
              · exact Or.inl h0
              · by_cases h1 : kind = 1
                · exact Or.inr (Or.inl h1)
                · exact Or.inr (Or.inr (hk2 h0 h1))
            split at h
            · cases h
            · rename_i ru hru
              rcases hsplit st i' kind v (proj_idx_some hi) hk' F hF with h0 | h1
              · exact ih _ _ _ _ hru F h0
              · exact ih _ _ _ _ h F h1

/-! ### The header of a projection certificate -/

/-- The header of the tree certificate `tc` is the rack, every assigned mark lies in the support `m`,
and there are no `RHALF` and no `RBINS` lines. -/
def ProjHeaderOK27 (m : ℕ) (tc : TCert) : Prop :=
  HeaderOK27 m tc.cert ∧ tc.rhalf = [] ∧ tc.rbins = []

/-- Each support in `ms` has a projection certificate that `projRun27` (the check that the
executable `sqproj` runs: the header is the rack for the support, the cached tree walk with the leaf
test `leafOk27` accepts) accepts. -/
def ExternalProj27 (ms : List ℕ) : Prop :=
  ∀ m ∈ ms, ∃ (c : SqCheck.Cert) (steps : List TStep), projRun27 m c steps = .ok ()

theorem header27_marks {m : ℕ} {c : SqCheck.Cert} (h : HeaderOK27 m c) (k : ℕ)
    (hk : k < c.marks.length) :
    marks27 (fin32 k) = ((c.marks[k]).1.toR, (c.marks[k]).2.toR) := by
  obtain ⟨-, -, hmarks, -⟩ := h
  have hk32 : k < 32 := by
    rw [hmarks, marks27Frac_length] at hk
    exact hk
  have hk' : k < marks27L.length := by rw [marks27L_length]; exact hk32
  have hentry : c.marks[k] = marks27Frac[k]'(by rw [marks27Frac_length]; exact hk32) :=
    List.getElem_of_eq hmarks hk
  rw [hentry]
  simp only [marks27, marksOfList, fin32, Nat.mod_eq_of_lt hk32, marks27Frac, List.getElem_map,
    frac_toR_rat]
  simp [List.getD_eq_getElem?_getD, hk']

theorem header27_assigned {m : ℕ} {c : SqCheck.Cert} (h : HeaderOK27 m c) (k : ℕ)
    (hk : k < c.marks.length) (hka : (k : ℤ) ∈ c.assigned) : fin32 k ∈ maskSet m := by
  obtain ⟨-, -, -, hassigned⟩ := h
  obtain ⟨k', hk', hk'32, hbit⟩ := hassigned _ hka
  have : k' = k := by exact_mod_cast hk'.symm
  subst this
  simp only [maskSet, Finset.mem_filter, Finset.mem_univ, true_and, fin32,
    Nat.mod_eq_of_lt hk'32]
  exact hbit

/-! ### Soundness of an accepted projection tree -/

/-- **An accepted projection tree gives `SideGEH`.**  The certificate has the header of the rack for
the support `m`, no `RHALF` and no `RBINS` lines, and the walk with the leaf test `leafOk27`
accepts it: every family of unit squares with the class conditions for the support `m` has side at
least `H = 5 + √2/2` in every container. -/
theorem sideGEH_of_tree {m : ℕ} {tc : TCert} (hh : ProjHeaderOK27 m tc)
    (hrun : treeRunFastG leafOk27 tc = .ok ()) :
    SideGEH B27 marks27 ρ27 (maskSet m) := by
  obtain ⟨hH, hrh, hrb⟩ := hh
  obtain ⟨hL, hrho, -, -⟩ := id hH
  obtain ⟨ctx, st0, res, hctx, hinit, hrunT, hres⟩ := tf_runG hrun
  intro c θ hF s t hcont
  have hc := mkCtx_ok hctx
  have hgeo : GeoOK ctx.geo := mkGeo_ok hc.geo
  have hF' : ClassFamily tc.cert.L.toR marks27 tc.cert.rho.toR (maskSet m) c
      (fun i => redAngle (θ i)) := by
    rw [hL, hrho, B27_eq, ρ27_eq]
    exact hF.redAngle
  obtain ⟨F, hpc, hpθ⟩ := tileFam_of_classFamily hctx marks27 (maskSet m) fin32
    (header27_marks hH) (header27_assigned hH) hF'
  -- a bin of the cone cover for the angle of every tile
  have hbin : ∀ i, ∃ a, a < ctx.geo.K ∧
      InBin (ctx.geo.U.getD a (1, 0)) (ctx.geo.U.getD (a + 1) (1, 0)) (ctx.geo.R.getD a 1)
        (ctx.geo.R.getD (a + 1) 1) (Real.cos (F.pθ i)) (Real.sin (F.pθ i)) := by
    intro i
    have h0 : 0 ≤ F.pθ i := by rw [hpθ]; exact redAngle_nonneg _
    have h1 : F.pθ i < Real.pi / 2 := by rw [hpθ]; exact redAngle_lt _
    refine hgeo.cover _ _ (Real.cos_nonneg_of_mem_Icc ⟨by linarith, h1.le⟩)
      (Real.sin_nonneg_of_nonneg_of_le_pi h0 (by linarith [Real.pi_pos])) ?_
    have h2 := Real.cos_sq_add_sin_sq (F.pθ i)
    nlinarith [h2]
  have hbins : BinsOK ctx.geo ctx.tiles.size tc.rbins F.pθ := by
    intro i _
    obtain ⟨a, ha, hb⟩ := hbin i
    refine ⟨a, ha, ?_, hb⟩
    rw [hrb]
    simp [keepBin]
  have needs := treeNeeds_tileFam (envOK_of_mkCtx hctx) hc.L_d_pos
  have hroot := needs.root tc.rbins F hbins
  have hst0 : st0 = restrictBins tc.rbins (rootState tc.cert.L ctx.geo ctx.tiles.size) := by
    unfold initState at hinit
    rw [hrh] at hinit
    simp only [applyHalf] at hinit
    exact (Option.some.inj hinit).symm
  rw [← hst0] at hroot
  have key := proj_runT_sound (env := ⟨ctx, mkPairTab ctx.geo.inner⟩) (leafOk := leafOk27 ctx)
    (Inv := TileInv ⟨ctx, mkPairTab ctx.geo.inner⟩ tc.cert.L.toR)
    (S := fun F : TileFam ⟨ctx, mkPairTab ctx.geo.inner⟩ tc.cert.L.toR =>
      (∀ i, i < ctx.tiles.size → unitSquare (F.pc i) (F.pθ i) ⊆ boardAt t s) → H ≤ s)
    needs.cut needs.split needs.leafE
    (fun st hl F hF hin =>
      leafOk27_sound hgeo hl (needs.pose st F hF)
        (fun i j hi hj hij => F.adm.disjoint i hi j hj hij) hin)
    _ _ _ _ _ hrunT F hroot
  refine key ?_
  intro i hi
  rw [hpc, hpθ]
  simp only [unitSquare_redAngle]
  exact hcont _ (header27_assigned hH _ (hc.tile_lt i hi) (hc.tile_assigned i hi))

/-! ### The header check of `sqproj` -/

theorem fracEq_eq {a b : Frac} (h : fracEq a b = true) : a = b := by
  obtain ⟨n, d⟩ := a
  obtain ⟨n', d'⟩ := b
  simp only [fracEq, Bool.and_eq_true, beq_iff_eq] at h
  rw [h.1, h.2]

theorem marksEq_eq : ∀ {l l' : List (Frac × Frac)}, marksEq l l' = true → l = l'
  | [], [], _ => rfl
  | [], _ :: _, h => by simp [marksEq] at h
  | _ :: _, [], h => by simp [marksEq] at h
  | a :: as, b :: bs, h => by
    simp only [marksEq, Bool.and_eq_true] at h
    obtain ⟨⟨h1, h2⟩, h3⟩ := h
    have e1 := fracEq_eq h1
    have e2 := fracEq_eq h2
    have e3 := marksEq_eq h3
    obtain ⟨a1, a2⟩ := a
    obtain ⟨b1, b2⟩ := b
    simp only at e1 e2
    rw [e1, e2, e3]

theorem rackMarks_marksEq : marksEq rackMarks marks27Frac = true := by
  decide +kernel

theorem rackMarks_eq : rackMarks = marks27Frac := marksEq_eq rackMarks_marksEq

theorem rackHeaderOk_sound {m : ℕ} {c : SqCheck.Cert} (h : rackHeaderOk m c = true) :
    HeaderOK27 m c := by
  simp only [rackHeaderOk, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨hL, hrho⟩, hmarks⟩, hassigned⟩ := h
  refine ⟨fracEq_eq hL, fracEq_eq hrho, (marksEq_eq hmarks).trans rackMarks_eq, ?_⟩
  intro a ha
  obtain ⟨⟨h0, h32⟩, hbit⟩ := hassigned a ha
  exact ⟨a.toNat, (Int.toNat_of_nonneg h0).symm, by omega, hbit⟩

/-- **The header check and the run of the checker on one certificate give `ExternalRun27`.**  For each
support `m` there is a certificate `c` that `SqLeaf27.rackHeaderOk m` accepts (the executable `sqhead`,
`lean_checker/SqHead.lean`, on the file parsed by the parser of `sqcheck`) and that
`SqCheck.checkCertFast` accepts (the executable `sqcheck` on the same file).  The driver
`s27_lean_headers.py` ties the two runs to the same bytes (SHA-256) and the same parsed counts. -/
theorem externalRun27_of_checks {ms : List ℕ}
    (h : ∀ m ∈ ms, ∃ (c : SqCheck.Cert) (used : List ℕ),
      rackHeaderOk m c = true ∧ SqCheck.checkCertFast c = .ok used) :
    ExternalRun27 ms := by
  intro m hm
  obtain ⟨c, used, hh, hrun⟩ := h m hm
  exact ⟨c, used, rackHeaderOk_sound hh, hrun⟩

/-- **An accepted run of `projRun27` gives `SideGEH`.** -/
theorem projRun27_sound {m : ℕ} {c : SqCheck.Cert} {steps : List TStep}
    (h : projRun27 m c steps = .ok ()) : SideGEH B27 marks27 ρ27 (maskSet m) := by
  unfold projRun27 at h
  split at h
  · rename_i hh
    exact sideGEH_of_tree (tc := ⟨c, [], [], steps⟩)
      ⟨rackHeaderOk_sound hh, rfl, rfl⟩ h
  · cases h

/-- **Projection certificates give `SideGEH` for each of their supports.** -/
theorem projected_of_run {ms : List ℕ} (h : ExternalProj27 ms) :
    ∀ m ∈ ms, SideGEH B27 marks27 ρ27 (maskSet m) := by
  intro m hm
  obtain ⟨c, steps, hrun⟩ := h m hm
  exact projRun27_sound hrun

end Sq27

#print axioms Sq27.sideGEH_of_tree
#print axioms Sq27.projRun27_sound
#print axioms Sq27.externalRun27_of_checks
