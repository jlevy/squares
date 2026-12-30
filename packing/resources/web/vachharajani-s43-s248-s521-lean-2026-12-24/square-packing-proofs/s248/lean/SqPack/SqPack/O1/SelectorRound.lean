import SqPack.O1.SelectorReach
import SqPack.O1.SelectorCore

/-!
# The reach of a shifted row, by the kind of the coordinate, in real and in whole numbers

`TanReach` for shifted rows.  For each kind of coordinate `Axis.row4` is the least of four lower bounds:

* `Axis.row4_bi`    : it lies above its chords in the turn and in the coordinate, so the corners of a box decide;
* `Axis.row4_reach` : it is a reach (`Reach`) where the kind is valid (`Axis.Holds4`);
* `Axis.rowZ_le`    : the whole number of the program (`SelectorCore`) is at most `2^30` times as large.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1.Tangent

variable {a b : ℝ}

/-- Flat and steep side of the row `n` with the shift `e`, as in `Axis.reach`. -/
def Axis.shift (A : Axis) (h : ℤ) (t : Turn) (n side : ℤ) (e s v : ℝ) : ℝ := match A.kind with
  | .plain => Min.min ((h:ℝ)*t.rC + (h*t.rS + (side*(n-v)-e))*s)
      (h*t.rS + Min.min ((h*t.rC - side*(n-v))/s) ((h*t.rC - side*(n-v))*(2*t.rho-t.rho^2*s)) + e)
  | .near => if side*(n-A.base-h) = h then
        Min.min ((h:ℝ)*t.rC + (h*t.rS + (h-e))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))) (h*t.rlam*s - (-side*v) + e)
      else (h:ℝ)*t.rC + (h*t.rS + (side*(n-A.base-h)-e))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))
  | .regular => (h:ℝ)*t.rC + (h*t.rS + (side*(n-A.base-h-v)-e))*s

/-- The least of the four sides. -/
def Axis.row4 (A : Axis) (h : ℤ) (t : Turn) (c : ℝ) (n side : ℤ) (e s v : ℝ) : ℝ :=
  Min.min (A.shift h t n side e s v) (Min.min (h*(1+s)*(c*(3-c^2*(1+s^2))/2)) (h*(c*(3-c^2*(1+s^2))) - |side*(n - A.coord h s v) - e|))

/-! ### Above the chords -/

theorem Axis.shift_bi (A : Axis) (h : ℤ) (t : Turn) (n side : ℤ) (e : ℝ) (order : a ≤ b) (away : A.kind = .plain → 0 < a) : Bi a b (A.shift h t n side e) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · have pos : 0 < a := away rfl
    have one : Bi a b (fun s v => (h:ℝ)*t.rC + (h*t.rS + (side*(n-v)-e))*s) := Bi.affine (h*t.rC) (h*t.rS+side*n-e) 0 (-side) fun s v => by ring
    have two : Bi a b (fun s v => (h:ℝ)*t.rS + Min.min ((h*t.rC - side*(n-v))/s) ((h*t.rC - side*(n-v))*(2*t.rho-t.rho^2*s)) + e) := by
      have three := ((Bi.affine (a := a) (b := b) ((h:ℝ)*t.rS) 0 0 0 (f := fun _ _ => (h:ℝ)*t.rS) fun s v => by ring).add
        (bi_steep pos order ((h:ℝ)*t.rC - side*n) (side:ℝ) t.rho)).add (Bi.affine (a := a) (b := b) e 0 0 0 (f := fun _ _ => e) fun s v => by ring)
      have same : (fun s v : ℝ => (h:ℝ)*t.rS + Min.min (((h:ℝ)*t.rC - side*n + side*v)/s) (((h:ℝ)*t.rC - side*n + side*v)*(2*t.rho-t.rho^2*s)) + e) =
          fun s v => (h:ℝ)*t.rS + Min.min ((h*t.rC - side*(n-v))/s) ((h*t.rC - side*(n-v))*(2*t.rho-t.rho^2*s)) + e := by
        funext s v
        rw [show (h:ℝ)*t.rC - side*n + side*v = h*t.rC - side*(n-v) by ring]
      rw [← same]
      exact three
    exact one.min two
  · have square := bi_square (a := a) (b := b) order (-(side:ℝ)) t.eta
    by_cases outer : side*(n-base-h) = h
    · have same : Axis.shift ⟨.near, base⟩ h t n side e = fun s v : ℝ => Min.min ((h:ℝ)*t.rC + (h*t.rS + (h-e))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2)))
          (h*t.rlam*s - (-side*v) + e) := by
        funext s v
        simp only [Axis.shift]
        rw [if_pos outer]
      rw [same]
      have one : Bi a b (fun s _ => (h:ℝ)*t.rC + (h*t.rS + (h-e))*s) := Bi.affine (h*t.rC) (h*t.rS+(h-e)) 0 0 fun s v => by ring
      have two : Bi a b (fun s v => (h:ℝ)*t.rlam*s - (-side*v) + e) := Bi.affine e (h*t.rlam) side 0 fun s v => by ring
      exact (one.add square).min two
    · have same : Axis.shift ⟨.near, base⟩ h t n side e = fun s v : ℝ => (h:ℝ)*t.rC + (h*t.rS + (side*(n-base-h)-e))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2)) := by
        funext s v
        simp only [Axis.shift]
        rw [if_neg outer]
      rw [same]
      have one : Bi a b (fun s _ => (h:ℝ)*t.rC + (h*t.rS + (side*(n-base-h)-e))*s) := Bi.affine (h*t.rC) (h*t.rS+(side*(n-base-h)-e)) 0 0 fun s v => by ring
      exact one.add square
  · exact Bi.affine (h*t.rC) (h*t.rS+side*(n-base-h)-e) 0 (-side) fun s v => by simp only [Axis.shift]; ring

theorem Axis.offset_bi (A : Axis) (h n side : ℤ) (e : ℝ) : Bi a b (fun s v => side*(n - A.coord h s v) - e) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · exact Bi.affine (side*n-e) 0 (-side) 0 fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (side*(n-base-h)-e) 0 0 (-side) fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (side*(n-base-h)-e) 0 (-side) 0 fun s v => by simp only [Axis.coord]; ring

theorem Axis.neg_offset_bi (A : Axis) (h n side : ℤ) (e : ℝ) : Bi a b (fun s v => -(side*(n - A.coord h s v) - e)) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · exact Bi.affine (-(side*n-e)) 0 side 0 fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (-(side*(n-base-h)-e)) 0 0 side fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (-(side*(n-base-h)-e)) 0 side 0 fun s v => by simp only [Axis.coord]; ring

theorem Axis.row4_bi (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {c : ℝ} (hc : 0 ≤ c) (n side : ℤ) (e : ℝ) (zero : 0 ≤ a) (order : a ≤ b) (away : A.kind = .plain → 0 < a) :
    Bi a b (A.row4 h t c n side e) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  exact (A.shift_bi h t n side e order away).min ((Bi.ofTurn (chord_side hr hc zero order)).min (bi_diag hr hc (A.offset_bi h n side e) (A.neg_offset_bi h n side e)))

/-! ### It is a reach -/

/-- Where the formulas of a kind hold for all shifts up to `M`; `E` is the width of a near strip in ticks a unit of the turn. -/
def Axis.Holds4 (A : Axis) (h : ℤ) (E M s v : ℝ) : Prop := match A.kind with
  | .plain => 0 < s
  | .near => |v| ≤ E ∧ s*(E + h*(1+s) + M) ≤ 1
  | .regular => E*s ≤ v ∧ v ≤ 1 - E*s ∧ h*(1+s) + M ≤ E

theorem Axis.row4_reach (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {n side : ℤ} (hside : side = 1 ∨ side = -1) {E M c e κ s v : ℝ} (hs : 0 ≤ s) (hκ : 0 < κ) (hc : 0 ≤ c)
    (sq : κ^2 = 1+s^2) (tan : t.rC + t.rS*s ≤ κ) (root : 1 + t.rlam*s^2 ≤ κ) (small : |e| ≤ M) (valid : A.Holds4 h E M s v) (sees : A.sees h n = true) :
    Reach h κ s (side*(n - A.coord h s v)) e (A.row4 h t c n side e s v) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have big : 1 ≤ κ := le_of_squares hκ.le (by rw [sq]; linarith [sq_nonneg s])
  obtain ⟨e1, e2⟩ := abs_le.mp small
  have third : A.row4 h t c n side e s v ≤ h*(1+s)*(c*(3-c^2*(1+s^2))/2) := (min_le_right _ _).trans (min_le_left _ _)
  have fourth : A.row4 h t c n side e s v ≤ h*(c*(3-c^2*(1+s^2))) - |side*(n - A.coord h s v) - e| := (min_le_right _ _).trans (min_le_right _ _)
  have pair : A.row4 h t c n side e s v ≤ A.shift h t n side e s v := min_le_left _ _
  have shadow := side_of hr hs hκ.le hc sq third
  have tilt := diag_of hr hκ.le hc sq fourth
  generalize A.row4 h t c n side e s v = r at third fourth pair shadow tilt ⊢
  obtain ⟨kind, base⟩ := A
  cases kind
  · have pos : 0 < s := valid
    simp only [Axis.coord, Axis.shift] at pair tilt ⊢
    exact ⟨flat_of hr tan (pair.trans (min_le_left _ _)), steep_of hr pos tan (pair.trans ((min_le_right _ _).trans (by linarith [min_le_left (((h:ℝ)*t.rC - side*(n-v))/s) ((h*t.rC - side*(n-v))*(2*t.rho-t.rho^2*s))]))),
      shadow, tilt⟩
  · obtain ⟨inside, room⟩ := valid
    have range : base ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
    obtain ⟨v1, v2⟩ := abs_le.mp inside
    simp only [Axis.coord, Axis.shift] at pair tilt ⊢
    have cut := min_le_left ((-(side:ℝ)*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))
    by_cases outer : side*(n-base-h) = h
    · rw [if_pos outer] at pair
      have cast : (side:ℝ)*(n-base-h) = h := by exact_mod_cast outer
      have place : (side:ℝ)*(n - (base + h + s*v)) = h + s*(-side*v) := by linear_combination cast
      rw [place] at tilt ⊢
      refine ⟨flat_of hr tan ?_, ?_, shadow, tilt⟩
      · have one := pair.trans (min_le_left _ _)
        linarith
      · have two := mul_le_mul_of_nonneg_right (show r - e ≤ h*t.rlam*s - (-side*v) by linarith [pair.trans (min_le_right _ _)]) hs
        have more := mul_le_mul_of_nonneg_left root hr
        linarith
    · rw [if_neg outer] at pair
      have place : (side:ℝ)*(n - (base + h + s*v)) = side*(n-base-h) + s*(-side*v) := by ring
      rw [place] at tilt ⊢
      have less : side*(n-base-h) ≤ h - 1 := by
        rcases hside with one | one <;> subst one <;> omega
      have less' : (side:ℝ)*(n-base-h) ≤ h - 1 := by exact_mod_cast less
      have turn : s*(-side*v) ≤ s*E := by
        refine mul_le_mul_of_nonneg_left ?_ hs
        rcases hside with one | one <;> subst one <;> push_cast <;> linarith
      refine ⟨flat_of hr tan (by linarith), steep_free hr hs big shadow ?_, shadow, tilt⟩
      have near := mul_le_mul_of_nonneg_left (show -e ≤ M by linarith) hs
      have wide := mul_le_mul_of_nonneg_left big hr
      linarith
  · obtain ⟨v1, v2, wide⟩ := valid
    have range : base + 1 ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
    simp only [Axis.coord, Axis.shift] at pair tilt ⊢
    have place : (side:ℝ)*(n - (base + h + v)) = side*(n-base-h-v) := by ring
    rw [place] at tilt ⊢
    refine ⟨flat_of hr tan pair, steep_free hr hs big shadow ?_, shadow, tilt⟩
    have low : (base:ℝ) + 1 ≤ n := by exact_mod_cast range.1
    have high : (n:ℝ) ≤ base + 2*h := by exact_mod_cast range.2
    have enough := mul_le_mul_of_nonneg_right (show h*(1+s) - e ≤ E by linarith) hs
    have more := mul_le_mul_of_nonneg_left big hr
    rcases hside with one | one <;> subst one <;> push_cast <;> linarith

/-! ### Whole numbers -/

theorem invZ_le {c m : ℤ} (hc : 0 ≤ c) :
    ((invZ c m : ℤ):ℝ) ≤ 1073741824*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2))/2) := by
  have inner := div_low (237684487542793012780631851008 - c*c*(72057594037927936+m*m)) 73786976294838206464 (by norm_num)
  have outer := div_low (c*((237684487542793012780631851008 - c*c*(72057594037927936+m*m))/73786976294838206464)) 2097152 (by norm_num)
  have hr : (0:ℝ) ≤ c := by exact_mod_cast hc
  have more := mul_le_mul_of_nonneg_left inner hr
  refine (show ((invZ c m : ℤ):ℝ) ≤ _ from outer).trans ?_
  rw [div_le_iff₀ (by norm_num), Int.cast_mul]
  refine more.trans (le_of_eq ?_)
  push_cast
  ring

theorem sideZ_le {h c m : ℤ} (hh : 0 ≤ h) (hc : 0 ≤ c) (hm : 0 ≤ m) :
    ((sideZ h c m : ℤ):ℝ) ≤ 1073741824*((h:ℝ)*(1+(m:ℝ)/268435456)*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2))/2)) := by
  have cut := div_low (h*invZ c m*(268435456+m)) 268435456 (by norm_num)
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have mr : (0:ℝ) ≤ m := by exact_mod_cast hm
  have one := mul_le_mul_of_nonneg_left (invZ_le (m := m) hc) (mul_nonneg hr (show (0:ℝ) ≤ 268435456+m by linarith))
  refine (show ((sideZ h c m : ℤ):ℝ) ≤ _ from cut).trans ?_
  rw [div_le_iff₀ (by norm_num)]
  push_cast
  linarith

theorem diagZ_le {h c m : ℤ} (hh : 0 ≤ h) (hc : 0 ≤ c) :
    ((diagZ h c m : ℤ):ℝ) ≤ 1073741824*((h:ℝ)*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2)))) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have one := mul_le_mul_of_nonneg_left (invZ_le (m := m) hc) hr
  unfold diagZ
  push_cast
  linarith

theorem steepZ_le (h : ℤ) (t : Turn) {m m' o : ℤ} (pos : 0 < m) (pos' : 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) {o' : ℝ} (ho : (o:ℝ) = 1073741824*o') :
    ((steepZ h t m m' o : ℤ):ℝ) ≤ 1073741824*(h*t.rS + Min.min ((h*t.rC-o')/((m:ℝ)/268435456)) ((h*t.rC-o')*(2*t.rho-t.rho^2*((m:ℝ)/268435456)))) := by
  have pm : (0:ℝ) < m := by exact_mod_cast pos
  have pm' : (0:ℝ) < m' := by exact_mod_cast pos'
  have ps : (0:ℝ) < (m:ℝ)+m' := by linarith
  have pr : (0:ℝ) < (m:ℝ)/268435456 := by positivity
  have fine := inv_low pr t.rho
  have dval : ((h*t.C-o : ℤ):ℝ) = 1073741824*((h:ℝ)*t.rC-o') := by
    push_cast; rw [ho]; unfold Turn.rC; ring
  have quotient : ((h:ℝ)*t.rC-o')/((m:ℝ)/268435456) = (h*t.rC-o')*(1/((m:ℝ)/268435456)) := by ring
  have steep : ((if h*t.C-o ≤ 0 then (h*t.C-o)*268435456/m else (h*t.C-o)*1073741824*m'/((m+m')*(m+m')) : ℤ):ℝ) ≤
      1073741824*Min.min ((h*t.rC-o')/((m:ℝ)/268435456)) ((h*t.rC-o')*(2*t.rho-t.rho^2*((m:ℝ)/268435456))) := by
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
  have cast : ((steepZ h t m m' o : ℤ):ℝ) =
      (h:ℝ)*t.S + ((if h*t.C-o ≤ 0 then (h*t.C-o)*268435456/m else (h*t.C-o)*1073741824*m'/((m+m')*(m+m')) : ℤ):ℝ) := by
    unfold steepZ; push_cast; rfl
  have base : (h:ℝ)*t.S = 1073741824*(h*t.rS) := by unfold Turn.rS; ring
  rw [cast, base, mul_add (1073741824:ℝ)]
  exact add_le_add le_rfl steep

theorem Axis.shiftZ_le (A : Axis) (h : ℤ) (t : Turn) {m m' : ℤ} (pos : A.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) (n side v : ℤ) {e : ℤ} {e' : ℝ}
    (he : (e:ℝ) = 1073741824*e') :
    ((A.shiftZ h t m m' n side v e : ℤ):ℝ) ≤ 1073741824*A.shift h t n side e' ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · simp only [Axis.shiftZ, Axis.shift]
    have flat := flatZ_le h t m (side*(n*1073741824 - v*16384) - e) (o' := side*(n-(v:ℝ)/65536)-e') (by push_cast; rw [he]; ring)
    have steep := steepZ_le h t (pos rfl).1 (pos rfl).2 sum (o := side*(n*1073741824 - v*16384)) (o' := side*(n-(v:ℝ)/65536)) (by push_cast; ring)
    rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), Int.cast_min]
    refine min_le_min flat ?_
    rw [Int.cast_add, he]
    linarith
  · simp only [Axis.shiftZ, Axis.shift]
    have bend := bendZ_le t sum (-side*v) (ψ := -side*((v:ℝ)/65536)) (by push_cast; ring)
    have flat := flatZ_le h t m (side*(n-base-h)*1073741824 - e) (o' := side*(n-base-h)-e') (by push_cast; rw [he]; ring)
    by_cases outer : side*(n-base-h) = h
    · rw [if_pos outer, if_pos outer]
      have cast : (side:ℝ)*(n-base-h) = h := by exact_mod_cast outer
      rw [cast] at flat
      have cut := div_low (h*t.lam*m) 268435456 (by norm_num)
      rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), Int.cast_min]
      refine min_le_min ?_ ?_
      · rw [Int.cast_add]
        linarith
      · have lam : (h:ℝ)*t.lam*m/268435456 = 1073741824*(h*t.rlam*((m:ℝ)/268435456)) := by unfold Turn.rlam; ring
        push_cast at cut ⊢
        rw [lam] at cut
        rw [he]
        linarith
    · rw [if_neg outer, if_neg outer, Int.cast_add]
      linarith
  · simp only [Axis.shiftZ, Axis.shift]
    exact flatZ_le h t m _ (by push_cast; rw [he]; ring)

theorem Axis.le_farZ (A : Axis) (h m n side v : ℤ) {e : ℤ} {e' : ℝ} (he : (e:ℝ) = 1073741824*e') :
    1073741824*|side*(n - A.coord h ((m:ℝ)/268435456) ((v:ℝ)/65536)) - e'| ≤ ((A.farZ h m n side v e : ℤ):ℝ) := by
  have grow (x : ℝ) : 1073741824*|x| = |1073741824*x| := by rw [abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 1073741824)]
  rw [grow]
  obtain ⟨kind, base⟩ := A
  cases kind <;> simp only [Axis.farZ, Axis.coord] <;> rw [Int.cast_max]
  · have same : ((side*(n*1073741824 - v*16384) - e : ℤ):ℝ) = 1073741824*(side*(n-(v:ℝ)/65536)-e') := by push_cast; rw [he]; ring
    rw [Int.cast_neg, same]
    exact abs_le'.mpr ⟨le_max_left _ _, le_max_right _ _⟩
  · have one := div_low (-(-side*v*m)) 16384 (by norm_num)
    have two := div_low (-side*v*m) 16384 (by norm_num)
    push_cast at one two ⊢
    rw [he]
    refine abs_le'.mpr ⟨le_max_of_le_left ?_, le_max_of_le_right ?_⟩ <;> linarith
  · have same : ((side*((n-base-h)*1073741824 - v*16384) - e : ℤ):ℝ) = 1073741824*(side*(n-(base+h+(v:ℝ)/65536))-e') := by push_cast; rw [he]; ring
    rw [Int.cast_neg, same]
    exact abs_le'.mpr ⟨le_max_left _ _, le_max_right _ _⟩

/-- **The whole number of the program is on the right side of the reach.** -/
theorem Axis.rowZ_le (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {c m m' : ℤ} (hc : 0 ≤ c) (hm : 0 ≤ m) (pos : A.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1)
    (n side v : ℤ) {e : ℤ} {e' : ℝ} (he : (e:ℝ) = 1073741824*e') :
    ((A.rowZ h t c m m' n side v e : ℤ):ℝ) ≤ 1073741824*A.row4 h t ((c:ℝ)/1048576) n side e' ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  have far := A.le_farZ h m n side v he
  have fourth := diagZ_le (m := m) hh hc
  unfold Axis.rowZ Axis.row4
  rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), Int.cast_min, Int.cast_min]
  refine min_le_min (A.shiftZ_le h t pos sum n side v he) (min_le_min (sideZ_le hh hc hm) ?_)
  rw [Int.cast_sub]
  linarith

#print axioms Axis.row4_bi
#print axioms Axis.row4_reach
#print axioms Axis.rowZ_le

end SqPack.O1.Tangent
