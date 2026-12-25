import SqPack.O1.TanChord
import SqPack.O1.TanCore

/-!
# The reach of a line, by the kind of the coordinate, in real and in whole numbers

A coordinate of the centre is `v` (plain), `base + h + σ v` (near: a side of the square is within a few ticks of the line `base`, seen through a glass that grows as
`1 / σ`) or `base + h + v` (regular).  For each kind `Axis.reach` is a lower bound of the reach of the line `n`:

* `Axis.reach_bi`  : it lies above its chords in the turn and in `v`;
* `Axis.reach_adm` : it is admissible (`Adm`) where the kind is valid (`Axis.Valid`);
* `Axis.reachZ_le`, `Axis.lowZ_le`, `Axis.le_highZ` : the whole numbers of the checker are on the right side of it.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false

namespace SqPack.O1.Tangent

variable {a b : ℝ}

/-! ### Two more chords -/

theorem Chord.minOf {f g : ℝ → ℝ} (order : a ≤ b) (hg : Chord g a b) (hf : Chord f a b ∨ ∀ x, a ≤ x → x ≤ b → g x ≤ f x) :
    Chord (fun x => Min.min (f x) (g x)) a b := by
  intro t low high
  have rest : 0 ≤ 1-t := by linarith
  have base : (1-t) * Min.min (f a) (g a) + t * Min.min (f b) (g b) ≤ g ((1-t)*a + t*b) :=
    (add_le_add (mul_le_mul_of_nonneg_left (min_le_right _ _) rest) (mul_le_mul_of_nonneg_left (min_le_right _ _) low)).trans (hg t low high)
  show (1-t) * Min.min (f a) (g a) + t * Min.min (f b) (g b) ≤ Min.min (f ((1-t)*a + t*b)) (g ((1-t)*a + t*b))
  refine le_min ?_ base
  rcases hf with one | two
  · exact (add_le_add (mul_le_mul_of_nonneg_left (min_le_left _ _) rest) (mul_le_mul_of_nonneg_left (min_le_left _ _) low)).trans (one t low high)
  · have gap := mul_nonneg low (sub_nonneg.mpr order)
    have gap' := mul_nonneg rest (sub_nonneg.mpr order)
    exact base.trans (two _ (by linarith) (by linarith))

theorem chord_inv {D : ℝ} (pos : 0 < a) (order : a ≤ b) (neg : D ≤ 0) : Chord (fun s => D/s) a b := by
  intro t low high
  have pb : 0 < b := pos.trans_le order
  have rest : 0 ≤ 1-t := by linarith
  have pm : 0 < (1-t)*a + t*b := by
    rcases low.eq_or_lt with zero | more
    · rw [← zero]; linarith
    · have one := mul_pos more pb
      have two := mul_nonneg rest pos.le
      linarith
  show (1-t) * (D/a) + t * (D/b) ≤ D/((1-t)*a + t*b)
  rw [le_div_iff₀ pm]
  have split : ((1-t) * (D/a) + t * (D/b)) * ((1-t)*a + t*b) = D + D * (t*(1-t)*(a-b)^2/(a*b)) := by
    field_simp
    ring
  have extra : 0 ≤ t*(1-t)*(a-b)^2/(a*b) := by positivity
  rw [split]
  linarith [mul_nonneg (neg_nonneg.mpr neg) extra]

theorem chord_sq {ψ : ℝ} (neg : ψ ≤ 0) : Chord (fun s => ψ*s^2) a b := by
  intro t low high
  have rest : 0 ≤ 1-t := by linarith
  have extra : 0 ≤ t*(1-t)*(a-b)^2 := by positivity
  show (1-t) * (ψ*a^2) + t * (ψ*b^2) ≤ ψ*((1-t)*a + t*b)^2
  linarith [mul_nonneg (neg_nonneg.mpr neg) extra, show (1-t) * (ψ*a^2) + t * (ψ*b^2) = ψ*((1-t)*a + t*b)^2 + ψ*(t*(1-t)*(a-b)^2) by ring]

/-- The steep side: `(p + g v) / s` where it is negative, the tangent of `1 / s` where it is positive. -/
theorem bi_steep (pos : 0 < a) (order : a ≤ b) (p g ρ : ℝ) : Bi a b (fun s v => Min.min ((p+g*v)/s) ((p+g*v)*(2*ρ-ρ^2*s))) := by
  refine ⟨fun v => ?_, fun s c d => ?_⟩
  · refine Chord.minOf order (Chord.affine ((p+g*v)*(2*ρ)) (-((p+g*v)*ρ^2)) (fun s => by ring) a b) ?_
    rcases le_total (p+g*v) 0 with neg | plus
    · exact Or.inl (chord_inv pos order neg)
    · refine Or.inr fun s low _ => ?_
      have big := mul_le_mul_of_nonneg_left (inv_low (pos.trans_le low) ρ) plus
      rwa [mul_one_div] at big
  · exact Chord.min (Chord.affine (p/s) (g/s) (fun v => by ring) c d) (Chord.affine (p*(2*ρ-ρ^2*s)) (g*(2*ρ-ρ^2*s)) (fun v => by ring) c d)

/-- The square of the turn: `ψ s²` where `ψ` is negative, the tangent where it is positive. -/
theorem bi_square (order : a ≤ b) (g η : ℝ) : Bi a b (fun s v => Min.min ((g*v)*s^2) ((g*v)*(2*η*s-η^2))) := by
  refine ⟨fun v => ?_, fun s c d => ?_⟩
  · refine Chord.minOf order (Chord.affine (-((g*v)*η^2)) ((g*v)*(2*η)) (fun s => by ring) a b) ?_
    rcases le_total (g*v) 0 with neg | plus
    · exact Or.inl (chord_sq neg)
    · refine Or.inr fun s _ _ => ?_
      exact mul_le_mul_of_nonneg_left (by linarith [sq_nonneg (s-η), show (s-η)^2 = s^2 - (2*η*s-η^2) by ring]) plus
  · exact Chord.min (Chord.affine 0 (g*s^2) (fun v => by ring) c d) (Chord.affine 0 (g*(2*η*s-η^2)) (fun v => by ring) c d)

/-! ### Kinds of coordinates (the programs are in `TanCore`) -/

noncomputable section

def Turn.rC (t : Turn) : ℝ := (t.C:ℝ)/1073741824
def Turn.rS (t : Turn) : ℝ := (t.S:ℝ)/1073741824
def Turn.rlam (t : Turn) : ℝ := (t.lam:ℝ)/1073741824
def Turn.rho (t : Turn) : ℝ := 536870912/((t.m0:ℝ)+t.m1)
def Turn.eta (t : Turn) : ℝ := ((t.m0:ℝ)+t.m1)/536870912

/-- The coordinate of the centre in ticks. -/
def Axis.coord (A : Axis) (h : ℤ) (s v : ℝ) : ℝ := match A.kind with
  | .plain => v
  | .near => A.base + h + s*v
  | .regular => A.base + h + v

/-- The lower bound of the reach on the line `n`; `side = 1`: the offset is `n - centre`, `side = -1`: `centre - n`. -/
def Axis.reach (A : Axis) (h : ℤ) (t : Turn) (n side : ℤ) (s v : ℝ) : ℝ := match A.kind with
  | .plain => Min.min ((h:ℝ)*t.rC + (h*t.rS + side*(n-v))*s)
      (h*t.rS + Min.min ((h*t.rC - side*(n-v))/s) ((h*t.rC - side*(n-v))*(2*t.rho-t.rho^2*s)))
  | .near => if side*(n-A.base-h) = h then
        Min.min ((h:ℝ)*t.rC + (h*t.rS + h)*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))) (h*t.rlam*s - (-side*v))
      else (h:ℝ)*t.rC + (h*t.rS + side*(n-A.base-h))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))
  | .regular => (h:ℝ)*t.rC + (h*t.rS + side*(n-A.base-h-v))*s

theorem Axis.coord_bi (A : Axis) (h : ℤ) : Bi a b (A.coord h) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · exact Bi.affine 0 0 1 0 fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (base+h) 0 0 1 fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (base+h) 0 1 0 fun s v => by simp only [Axis.coord]; ring

theorem Axis.neg_coord_bi (A : Axis) (h : ℤ) : Bi a b (fun s v => -A.coord h s v) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · exact Bi.affine 0 0 (-1) 0 fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (-(base+h)) 0 0 (-1) fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (-(base+h)) 0 (-1) 0 fun s v => by simp only [Axis.coord]; ring

theorem Axis.reach_bi (A : Axis) (h : ℤ) (t : Turn) (n side : ℤ) (order : a ≤ b) (away : A.kind = .plain → 0 < a) : Bi a b (A.reach h t n side) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · have pos : 0 < a := away rfl
    have one : Bi a b (fun s v => (h:ℝ)*t.rC + (h*t.rS + side*(n-v))*s) := Bi.affine (h*t.rC) (h*t.rS+side*n) 0 (-side) fun s v => by ring
    have two : Bi a b (fun s v => (h:ℝ)*t.rS + Min.min ((h*t.rC - side*(n-v))/s) ((h*t.rC - side*(n-v))*(2*t.rho-t.rho^2*s))) := by
      have three := (Bi.affine (a := a) (b := b) ((h:ℝ)*t.rS) 0 0 0 (f := fun _ _ => (h:ℝ)*t.rS) fun s v => by ring).add
        (bi_steep pos order ((h:ℝ)*t.rC - side*n) (side:ℝ) t.rho)
      have same : (fun s v : ℝ => (h:ℝ)*t.rS + Min.min (((h:ℝ)*t.rC - side*n + side*v)/s) (((h:ℝ)*t.rC - side*n + side*v)*(2*t.rho-t.rho^2*s))) =
          fun s v => (h:ℝ)*t.rS + Min.min ((h*t.rC - side*(n-v))/s) ((h*t.rC - side*(n-v))*(2*t.rho-t.rho^2*s)) := by
        funext s v
        rw [show (h:ℝ)*t.rC - side*n + side*v = h*t.rC - side*(n-v) by ring]
      rw [← same]
      exact three
    exact one.min two
  · have square := bi_square (a := a) (b := b) order (-(side:ℝ)) t.eta
    by_cases outer : side*(n-base-h) = h
    · have same : Axis.reach ⟨.near, base⟩ h t n side = fun s v : ℝ => Min.min ((h:ℝ)*t.rC + (h*t.rS + h)*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2)))
          (h*t.rlam*s - (-side*v)) := by
        funext s v
        simp only [Axis.reach]
        rw [if_pos outer]
      rw [same]
      have one : Bi a b (fun s _ => (h:ℝ)*t.rC + (h*t.rS + h)*s) := Bi.affine (h*t.rC) (h*t.rS+h) 0 0 fun s v => by ring
      have two : Bi a b (fun s v => (h:ℝ)*t.rlam*s - (-side*v)) := Bi.affine 0 (h*t.rlam) side 0 fun s v => by ring
      exact (one.add square).min two
    · have same : Axis.reach ⟨.near, base⟩ h t n side = fun s v : ℝ => (h:ℝ)*t.rC + (h*t.rS + side*(n-base-h))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2)) := by
        funext s v
        simp only [Axis.reach]
        rw [if_neg outer]
      rw [same]
      have one : Bi a b (fun s _ => (h:ℝ)*t.rC + (h*t.rS + side*(n-base-h))*s) := Bi.affine (h*t.rC) (h*t.rS+side*(n-base-h)) 0 0 fun s v => by ring
      exact one.add square
  · exact Bi.affine (h*t.rC) (h*t.rS+side*(n-base-h)) 0 (-side) fun s v => by simp only [Axis.reach]; ring

/-- Where the formulas of a kind hold; `E` is the width of a near strip in ticks a unit of the turn. -/
def Axis.Valid (A : Axis) (h : ℤ) (E s v : ℝ) : Prop := match A.kind with
  | .plain => 0 < s
  | .near => |v| ≤ E ∧ E*s + h*s + h*s^2/2 ≤ 1
  | .regular => E*s ≤ v ∧ v ≤ 1 - E*s ∧ h*(1+s/2) ≤ E

theorem Axis.reach_adm (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {n side : ℤ} (hside : side = 1 ∨ side = -1) {E κ s v : ℝ} (hs : 0 ≤ s) (hs1 : s ≤ 1)
    (hκ : 0 < κ) (sq : κ^2 = 1+s^2) (tan : t.rC + t.rS*s ≤ κ) (root : 1 + t.rlam*s^2 ≤ κ) (valid : A.Valid h E s v) (sees : A.sees h n = true) :
    Adm h κ s (side*(n - A.coord h s v)) (A.reach h t n side s v) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  obtain ⟨kind, base⟩ := A
  cases kind
  · have pos : 0 < s := valid
    simp only [Axis.coord, Axis.reach]
    exact adm_plain hr pos tan (min_le_left _ _) ((min_le_right _ _).trans (add_le_add le_rfl (min_le_left _ _)))
  · obtain ⟨inside, room⟩ := valid
    have range : base ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
    obtain ⟨v1, v2⟩ := abs_le.mp inside
    simp only [Axis.coord, Axis.reach]
    by_cases outer : side*(n-base-h) = h
    · rw [if_pos outer]
      have cast : (side:ℝ)*(n-base-h) = h := by exact_mod_cast outer
      have place : (side:ℝ)*(n - (base + h + s*v)) = h + s*(-side*v) := by linear_combination cast
      rw [place]
      exact adm_outer hr hs tan root ((min_le_left _ _).trans (add_le_add le_rfl (min_le_left _ _))) (min_le_right _ _)
    · rw [if_neg outer]
      have place : (side:ℝ)*(n - (base + h + s*v)) = side*(n-base-h) + s*(-side*v) := by ring
      rw [place]
      have less : side*(n-base-h) ≤ h - 1 := by
        rcases hside with one | one <;> subst one <;> omega
      have less' : (side:ℝ)*(n-base-h) ≤ h - 1 := by exact_mod_cast less
      have turn : s*(-side*v) ≤ E*s := by
        rcases hside with one | one <;> subst one <;> push_cast <;> nlinarith
      refine adm_whole hr hs hs1 hκ sq tan ?_ (by linarith)
      have cut := min_le_left ((-(side:ℝ)*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))
      linarith
  · obtain ⟨v1, v2, wide⟩ := valid
    have range : base + 1 ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
    simp only [Axis.coord, Axis.reach]
    have place : (side:ℝ)*(n - (base + h + v)) = side*(n-base-h-v) := by ring
    rw [place]
    refine adm_whole hr hs hs1 hκ sq tan le_rfl ?_
    have low : (base:ℝ) + 1 ≤ n := by exact_mod_cast range.1
    have high : (n:ℝ) ≤ base + 2*h := by exact_mod_cast range.2
    have enough := mul_le_mul_of_nonneg_right wide hs
    rcases hside with one | one <;> subst one <;> push_cast <;> linarith

end

/-! ### Whole numbers -/

theorem div_low (x k : ℤ) (pos : 0 < k) : ((x/k : ℤ):ℝ) ≤ (x:ℝ)/k := by
  rw [le_div_iff₀ (by exact_mod_cast pos)]
  exact_mod_cast Int.ediv_mul_le x pos.ne'

theorem flatZ_le (h : ℤ) (t : Turn) (m o : ℤ) {o' : ℝ} (ho : (o:ℝ) = 1073741824*o') :
    ((flatZ h t m o : ℤ):ℝ) ≤ 1073741824*((h:ℝ)*t.rC + (h*t.rS+o')*((m:ℝ)/268435456)) := by
  have cut := div_low ((h*t.S+o)*m) 268435456 (by norm_num)
  have same : (1073741824:ℝ)*((h:ℝ)*t.rC + (h*t.rS+o')*((m:ℝ)/268435456)) = h*t.C + ((h*t.S+o)*m)/268435456 := by
    rw [ho]; unfold Turn.rC Turn.rS; ring
  rw [same]
  unfold flatZ
  push_cast at cut ⊢
  linarith

theorem plainZ_le (h : ℤ) (t : Turn) {m m' o : ℤ} (pos : 0 < m) (pos' : 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) {o' : ℝ} (ho : (o:ℝ) = 1073741824*o') :
    ((plainZ h t m m' o : ℤ):ℝ) ≤ 1073741824*(Min.min ((h:ℝ)*t.rC + (h*t.rS+o')*((m:ℝ)/268435456))
      (h*t.rS + Min.min ((h*t.rC-o')/((m:ℝ)/268435456)) ((h*t.rC-o')*(2*t.rho-t.rho^2*((m:ℝ)/268435456))))) := by
  have pm : (0:ℝ) < m := by exact_mod_cast pos
  have pm' : (0:ℝ) < m' := by exact_mod_cast pos'
  have ps : (0:ℝ) < (m:ℝ)+m' := by linarith
  have pr : (0:ℝ) < (m:ℝ)/268435456 := by positivity
  have fine := inv_low pr t.rho
  have dval : ((h*t.C-o : ℤ):ℝ) = 1073741824*((h:ℝ)*t.rC-o') := by
    push_cast; rw [ho]; unfold Turn.rC; ring
  have steep : ((if h*t.C-o ≤ 0 then (h*t.C-o)*268435456/m else (h*t.C-o)*1073741824*m'/((m+m')*(m+m')) : ℤ):ℝ) ≤
      1073741824*Min.min ((h*t.rC-o')/((m:ℝ)/268435456)) ((h*t.rC-o')*(2*t.rho-t.rho^2*((m:ℝ)/268435456))) := by
    have quotient : ((h:ℝ)*t.rC-o')/((m:ℝ)/268435456) = (h*t.rC-o')*(1/((m:ℝ)/268435456)) := by ring
    by_cases neg : h*t.C-o ≤ 0
    · rw [if_pos neg]
      have neg' : (h:ℝ)*t.rC-o' ≤ 0 := by
        have cast : ((h*t.C-o : ℤ):ℝ) ≤ 0 := by exact_mod_cast neg
        rw [dval] at cast; linarith
      have cut := div_low ((h*t.C-o)*268435456) m pos
      have order : (h*t.rC-o')/((m:ℝ)/268435456) ≤ (h*t.rC-o')*(2*t.rho-t.rho^2*((m:ℝ)/268435456)) := by
        rw [quotient]; exact mul_le_mul_of_nonpos_left fine neg'
      rw [min_eq_left order]
      refine cut.trans (le_of_eq ?_)
      rw [Int.cast_mul, dval]; push_cast; field_simp
    · rw [if_neg neg]
      have plus' : 0 ≤ (h:ℝ)*t.rC-o' := by
        have cast : (0:ℝ) < ((h*t.C-o : ℤ):ℝ) := by exact_mod_cast not_le.mp neg
        rw [dval] at cast; linarith
      have cut := div_low ((h*t.C-o)*1073741824*m') ((m+m')*(m+m')) (by positivity)
      have order : (h*t.rC-o')*(2*t.rho-t.rho^2*((m:ℝ)/268435456)) ≤ (h*t.rC-o')/((m:ℝ)/268435456) := by
        rw [quotient]; exact mul_le_mul_of_nonneg_left fine plus'
      rw [min_eq_right order]
      refine cut.trans (le_of_eq ?_)
      have tangent : 2*t.rho-t.rho^2*((m:ℝ)/268435456) = 1073741824*m'/(((m:ℝ)+m')*(m+m')) := by
        unfold Turn.rho; rw [← sum]; field_simp; ring
      rw [tangent, Int.cast_mul, Int.cast_mul, dval]; push_cast; ring
  have flat := flatZ_le h t m o ho
  have cast : ((plainZ h t m m' o : ℤ):ℝ) = Min.min ((flatZ h t m o : ℤ):ℝ)
      ((h:ℝ)*t.S + ((if h*t.C-o ≤ 0 then (h*t.C-o)*268435456/m else (h*t.C-o)*1073741824*m'/((m+m')*(m+m')) : ℤ):ℝ)) := by
    unfold plainZ; push_cast; rfl
  rw [cast, mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824)]
  refine min_le_min flat ?_
  have base : (h:ℝ)*t.S = 1073741824*(h*t.rS) := by unfold Turn.rS; ring
  rw [base, mul_add (1073741824:ℝ)]
  exact add_le_add le_rfl steep

theorem bendZ_le (t : Turn) {m m' : ℤ} (sum : (m:ℝ)+m' = t.m0+t.m1) (psi : ℤ) {ψ : ℝ} (hψ : (psi:ℝ) = 65536*ψ) :
    ((bendZ m m' psi : ℤ):ℝ) ≤ 1073741824*Min.min (ψ*((m:ℝ)/268435456)^2) (ψ*(2*t.eta*((m:ℝ)/268435456)-t.eta^2)) := by
  have cut := div_low (4*psi*(m*m) - (if 0 < psi then psi*((m-m')*(m-m')) else 0)) 17592186044416 (by norm_num)
  have tangent : 2*t.eta*((m:ℝ)/268435456)-t.eta^2 = ((m:ℝ)/268435456)^2 - (((m:ℝ)-m')/536870912)^2 := by
    unfold Turn.eta; rw [← sum]; ring
  have gap := sq_nonneg (((m:ℝ)-m')/536870912)
  refine (show ((bendZ m m' psi : ℤ):ℝ) ≤ _ from cut).trans ?_
  rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), tangent]
  by_cases plus : 0 < psi
  · rw [if_pos plus]
    have plus' : 0 < ψ := by
      have cast : (0:ℝ) < psi := by exact_mod_cast plus
      rw [hψ] at cast; linarith
    have value : ((4*psi*(m*m) - psi*((m-m')*(m-m')) : ℤ):ℝ)/(17592186044416:ℤ) = 1073741824*(ψ*(((m:ℝ)/268435456)^2 - (((m:ℝ)-m')/536870912)^2)) := by
      push_cast; rw [hψ]; ring
    rw [value]
    refine le_min ?_ le_rfl
    linarith [mul_nonneg plus'.le gap]
  · rw [if_neg plus]
    have neg' : ψ ≤ 0 := by
      have cast : (psi:ℝ) ≤ 0 := by exact_mod_cast not_lt.mp plus
      rw [hψ] at cast; linarith
    have value : ((4*psi*(m*m) - 0 : ℤ):ℝ)/(17592186044416:ℤ) = 1073741824*(ψ*((m:ℝ)/268435456)^2) := by
      push_cast; rw [hψ]; ring
    rw [value]
    refine le_min le_rfl ?_
    linarith [mul_nonneg (neg_nonneg.mpr neg') gap]

theorem Axis.lowZ_le (A : Axis) (h m v : ℤ) : ((A.lowZ h m v : ℤ):ℝ) ≤ 1073741824*A.coord h ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  obtain ⟨kind, base⟩ := A
  cases kind <;> simp only [Axis.lowZ, Axis.coord]
  · push_cast; linarith
  · have cut := div_low (v*m) 16384 (by norm_num)
    push_cast at cut ⊢
    linarith
  · push_cast; linarith

theorem Axis.le_highZ (A : Axis) (h m v : ℤ) : 1073741824*A.coord h ((m:ℝ)/268435456) ((v:ℝ)/65536) ≤ ((A.highZ h m v : ℤ):ℝ) := by
  obtain ⟨kind, base⟩ := A
  cases kind <;> simp only [Axis.highZ, Axis.coord]
  · push_cast; linarith
  · have cut := div_low (-(v*m)) 16384 (by norm_num)
    push_cast at cut ⊢
    linarith
  · push_cast; linarith

theorem Axis.reachZ_le (A : Axis) (h : ℤ) (t : Turn) {m m' : ℤ} (pos : A.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) (n side v : ℤ) :
    ((A.reachZ h t m m' n side v : ℤ):ℝ) ≤ 1073741824*A.reach h t n side ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · simp only [Axis.reachZ, Axis.reach]
    exact plainZ_le h t (pos rfl).1 (pos rfl).2 sum (by push_cast; ring)
  · simp only [Axis.reachZ, Axis.reach]
    have bend := bendZ_le t sum (-side*v) (ψ := -side*((v:ℝ)/65536)) (by push_cast; ring)
    have flat := flatZ_le h t m (side*(n-base-h)*1073741824) (o' := side*(n-base-h)) (by push_cast; ring)
    unfold nearZ
    by_cases outer : side*(n-base-h) = h
    · rw [if_pos outer, if_pos outer]
      have cast : (side:ℝ)*(n-base-h) = h := by exact_mod_cast outer
      rw [cast] at flat
      have cut := div_low (h*t.lam*m) 268435456 (by norm_num)
      rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824)]
      push_cast at cut bend flat ⊢
      refine min_le_min (by linarith) ?_
      have lam : (h:ℝ)*t.lam*m/268435456 = 1073741824*(h*t.rlam*((m:ℝ)/268435456)) := by unfold Turn.rlam; ring
      rw [lam] at cut
      linarith
    · rw [if_neg outer, if_neg outer]
      push_cast at bend flat ⊢
      linarith
  · simp only [Axis.reachZ, Axis.reach]
    exact flatZ_le h t m _ (by push_cast; ring)

/-- What the tests of the constants give for every turn of the interval. -/
theorem Turn.sound {t : Turn} (ok : t.ok = true) {κ s : ℝ} (hκ : 0 ≤ κ) (sq : κ^2 = 1+s^2) (low : 0 ≤ s) (high : s ≤ (t.m1:ℝ)/268435456) :
    t.rC + t.rS*s ≤ κ ∧ 1 + t.rlam*s^2 ≤ κ := by
  obtain ⟨_, _, _, _, disc, room⟩ := of_decide_eq_true ok
  have disc' : (t.C:ℝ)*t.C + t.S*t.S ≤ 1073741824*1073741824 := by exact_mod_cast disc
  have room' : (2:ℝ)*1073741824*(268435456*268435456)*t.lam + t.lam*t.lam*(t.m1*t.m1) ≤ 1073741824*1073741824*(268435456*268435456) := by exact_mod_cast room
  refine ⟨tangent_le hκ sq ?_, root_low hκ sq ?_⟩
  · unfold Turn.rC Turn.rS
    rw [div_pow, div_pow, ← add_div, div_le_one (by norm_num)]
    linarith
  · have less : s^2 ≤ ((t.m1:ℝ)/268435456)^2 := pow_le_pow_left₀ low high 2
    have more := mul_le_mul_of_nonneg_left less (sq_nonneg t.rlam)
    have value : 2*t.rlam + t.rlam^2*((t.m1:ℝ)/268435456)^2 =
        (2*1073741824*(268435456*268435456)*t.lam + t.lam*t.lam*(t.m1*t.m1))/(1073741824*1073741824*(268435456*268435456)) := by
      unfold Turn.rlam; ring
    have last : 2*t.rlam + t.rlam^2*((t.m1:ℝ)/268435456)^2 ≤ 1 := by
      rw [value, div_le_one (by norm_num)]
      exact room'
    linarith

#print axioms Axis.reach_bi
#print axioms Axis.reach_adm
#print axioms Axis.reachZ_le
#print axioms Turn.sound

end SqPack.O1.Tangent
