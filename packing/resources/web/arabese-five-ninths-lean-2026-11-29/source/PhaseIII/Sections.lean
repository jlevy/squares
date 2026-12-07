module

public import PhaseIII.LocalGeometry

@[expose] public section

open Complex PackingAudit Set

namespace PackingPhaseIII

noncomputable def quarter (q : Tile) : Tile :=
  ⟨q.center,q.direction*I, by simp [q.unit]⟩

private theorem quarter_point (q : Tile) (u v : ℝ) :
    (quarter q).point v (-u) = q.point u v := by
  unfold quarter Tile.point
  push_cast
  linear_combination (norm := ring_nf) -q.direction*(u:ℂ)*Complex.I_sq

theorem quarter_closed (q : Tile) : (quarter q).closed = q.closed := by
  ext z
  constructor
  · rintro ⟨u,v,hu,hv,rfl⟩
    exact ⟨-v,u,by simpa using hv,hu, by simpa using (quarter_point q (-v) u)⟩
  · rintro ⟨u,v,hu,hv,rfl⟩
    exact ⟨v,-u,hv,by simpa using hu,(quarter_point q u v).symm⟩

theorem quarter_inside (q : Tile) : (quarter q).inside = q.inside := by
  ext z
  constructor
  · rintro ⟨u,v,hu,hv,rfl⟩
    exact ⟨-v,u,by simpa using hv,hu, by simpa using (quarter_point q (-v) u)⟩
  · rintro ⟨u,v,hu,hv,rfl⟩
    exact ⟨v,-u,hv,by simpa using hu,(quarter_point q u v).symm⟩

@[simp] theorem quarter_phase (q : Tile) : (quarter q).direction^4 = q.direction^4 := by
  simp only [quarter,mul_pow,show I^4 = 1 by rw [show (4:ℕ)=2*2 by decide,pow_mul,I_sq]; norm_num,mul_one]

/-- Choose a right-pointing, nearly horizontal edge without changing the actual tile. -/
theorem canonical_tile_phase (q : Tile) : ∃ t : Tile, t.center = q.center ∧ t.closed = q.closed ∧
    t.inside = q.inside ∧ t.direction^4 = q.direction^4 ∧ |t.direction.im| ≤ t.direction.re := by
  let c := q.direction.re
  let s := q.direction.im
  rcases le_total |s| |c| with h|h
  · by_cases hc : 0 ≤ c
    · exact ⟨q,rfl,rfl,rfl,rfl,by simpa [abs_of_nonneg hc] using h⟩
    · refine ⟨quarter (quarter q),rfl,by simp [quarter_closed],by simp [quarter_inside],by simp only [quarter_phase],?_⟩
      simpa [quarter,abs_neg,c,s] using (show |s| ≤ -c by simpa [abs_of_nonpos (le_of_not_ge hc)] using h)
  · by_cases hs : s ≤ 0
    · refine ⟨quarter q,rfl,quarter_closed q,quarter_inside q,quarter_phase q,?_⟩
      simpa [quarter,c,s] using (show |c| ≤ -s by simpa [abs_of_nonpos hs] using h)
    · refine ⟨quarter (quarter (quarter q)),rfl,by simp [quarter_closed],by simp [quarter_inside],by simp only [quarter_phase],?_⟩
      simpa [quarter,c,s] using (show |c| ≤ s by simpa [abs_of_nonneg (le_of_not_ge hs)] using h)

theorem canonical_tile (q : Tile) : ∃ t : Tile, t.center = q.center ∧ t.closed = q.closed ∧
    t.inside = q.inside ∧ |t.direction.im| ≤ t.direction.re := by
  obtain ⟨t,hc,hq,hi,_,hs⟩ := canonical_tile_phase q
  exact ⟨t,hc,hq,hi,hs⟩

/-- Exact Cartesian vertical slice of a tile with c>0, with a single free
edge coordinate v. The second inequality clips that interval. This version
works for either sign of the tilt and also for zero tilt. -/
theorem vertical_slice (q : Tile) (x y : ℝ) (hc : 0 < q.direction.re) :
    (⟨x,y⟩ : ℂ) ∈ q.closed ↔ ∃ v : ℝ,
      |v| ≤ 1/2 ∧ |x-q.center.re+q.direction.im*v| ≤ q.direction.re/2 ∧
      q.direction.re*(y-q.center.im) = q.direction.im*(x-q.center.re)+v := by
  have unit : q.direction.re^2+q.direction.im^2=1 := by
    have h := Complex.sq_norm q.direction
    rw [q.unit] at h
    simpa [Complex.normSq_apply,pow_two] using h.symm
  constructor
  · rintro ⟨u,v,hu,hv,e⟩
    have er := congrArg Complex.re e
    have ei := congrArg Complex.im e
    simp [Tile.point] at er ei
    refine ⟨v,hv,?_,?_⟩
    · have he : x-q.center.re+q.direction.im*v = q.direction.re*u := by linarith
      rw [he,abs_mul,abs_of_pos hc]
      nlinarith [mul_le_mul_of_nonneg_left hu hc.le]
    · linear_combination (norm := ring_nf) q.direction.re*ei - q.direction.im*er + v*unit
  · rintro ⟨v,hv,ha,he⟩
    let u := (x-q.center.re+q.direction.im*v)/q.direction.re
    have eu : q.direction.re*u = x-q.center.re+q.direction.im*v := by dsimp [u]; field_simp
    refine ⟨u,v,?_,hv,?_⟩
    · rw [← eu,abs_mul,abs_of_pos hc] at ha
      exact (le_of_not_gt fun hn => by nlinarith [mul_lt_mul_of_pos_left hn hc])
    · apply Complex.ext
      · simp [Tile.point]; linarith
      · simp [Tile.point]
        apply (mul_left_cancel₀ hc.ne' (b := y) (c := q.center.im + (q.direction.re*v+q.direction.im*u)))
        linear_combination (norm := ring_nf) he - q.direction.im*eu - v*unit

/-- Vertices as actual points in the plane. -/
noncomputable def corner (q : Tile) (v : Bool × Bool) : ℂ :=
  q.point (if v.1 then 1/2 else -1/2) (if v.2 then 1/2 else -1/2)

/-- For every geometric packing, a unit transverse corridor has a clear
open subinterval of width at least 1/401 among all tile vertices belonging
to tiles meeting a radius-three neighborhood. Ties cost no width. -/
theorem clear_events {L : ℝ} {n : ℕ} (P : Packing L n) (center : ℂ)
    (event : Fin n → Bool × Bool → ℝ) (start : ℝ) :
    ∃ left width : ℝ, 1/401 ≤ width ∧ start ≤ left ∧ left+width ≤ start+1 ∧
      ∀ i, (∃ z ∈ (P.tile i).closed, ‖z-center‖ ≤ 3) → ∀ v : Bool × Bool,
        event i v ∉ Ioo left (left+width) := by
  classical
  let S := Finset.univ.filter (fun i => ∃ z ∈ (P.tile i).closed, ‖z-center‖ ≤ 3)
  have hit (i) : i ∈ S ↔ ∃ z ∈ (P.tile i).closed, ‖z-center‖ ≤ 3 := by simp [S]
  have count := local_count P center (r := 3) (by norm_num) S (fun i hi => (hit i).mp hi)
  norm_num at count
  let V := ↥S × (Bool × Bool)
  let m := Fintype.card V
  have hm : m = S.card*4 := by simp [m,V,Fintype.card_prod]
  let d : ℝ := 1/((m:ℝ)+1)
  have hd : 0 < d := by dsimp [d]; positivity
  obtain ⟨j,hj⟩ := vertex_free_strip (V := V)
    (fun v => event v.1.val v.2) start d hd
  have hmreal : (m:ℝ) ≤ 400 := by exact_mod_cast (show m ≤ 400 by omega)
  have hi : j.val+1 ≤ m+1 := j.isLt
  have hir : (j.val:ℝ)+1 ≤ (m:ℝ)+1 := by exact_mod_cast hi
  refine ⟨start+j.val*d,d,?_,by linarith [mul_nonneg (Nat.cast_nonneg j.val (α := ℝ)) hd.le],?_,?_⟩
  · exact one_div_le_one_div_of_le (by positivity) (by linarith)
  · have hh := mul_le_mul_of_nonneg_right hir hd.le
    have eq : ((m:ℝ)+1)*d = 1 := by dsimp [d]; field_simp
    linarith
  · intro i hi v
    simpa [add_mul,add_assoc] using hj (⟨i,(hit i).mpr hi⟩,v)

theorem clear_window {L : ℝ} {n : ℕ} (P : Packing L n) (center : ℂ)
    (πx : ℂ → ℝ) (start : ℝ) :
    ∃ left width : ℝ, 1/401 ≤ width ∧ start ≤ left ∧ left+width ≤ start+1 ∧
      ∀ i, (∃ z ∈ (P.tile i).closed, ‖z-center‖ ≤ 3) → ∀ v : Bool × Bool,
        πx (corner (P.tile i) v) ∉ Ioo left (left+width) :=
  clear_events P center (fun i v => πx (corner (P.tile i) v)) start

end PackingPhaseIII
