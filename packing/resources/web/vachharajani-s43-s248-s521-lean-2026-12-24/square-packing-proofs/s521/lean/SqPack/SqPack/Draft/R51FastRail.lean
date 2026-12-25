import SqPack.Draft.R51Calibrated

open MeasureTheory

noncomputable section

namespace SqPack.Fast51

open Ticket51

def End.stop (params : End) (grid segment : ℕ) (sample : Sample) :=
  min ((segment+1+params.bias)*params.scale grid)
    (min (params.linear grid sample (params.upW 0) (params.upE 0)) (params.linear grid sample (params.upW 1) (params.upE 1)))

def End.start (params : End) (grid segment : ℕ) (sample : Sample) :=
  max ((segment+params.bias)*params.scale grid)
    (max (params.linear grid sample (params.dnW 0) (params.dnE 0)) (params.linear grid sample (params.dnW 1) (params.dnE 1)))

def End.bill (params : End) (grid segment : ℕ) (sample : Sample) :=
  params.read grid (params.stop grid segment sample) - params.read grid (params.start grid segment sample)

theorem read_mono (params : End) (grid : ℕ) : Monotone (params.read grid) := by
  intro first last order
  unfold End.read
  gcongr

theorem read_edge (params : End) (grid : ℕ) (positive : 0 < grid) (valid : 0 < params.den) (idx : ℕ) :
    params.read grid ((idx+params.bias)*params.scale grid) = (idx : ℚ)/10 := by
  have denom : (params.scale grid : ℚ) ≠ 0 := by unfold End.scale; positivity
  simp [End.read,Nat.cast_mul,Nat.cast_add,denom]

theorem upper_face (params : End) (turn : ℚ) (fee : Fin 3 → ℚ) (ok : Calibrated params turn fee)
    (grid segment : ℕ) (positive : 0 < grid) (sample : Sample) (short : sample.offset ≤ 18*grid) (face : Fin 3) :
    params.read grid (params.stop grid segment sample) ≤
      faceQ ((segment+1)/10) 5 (sample.cx grid) (sample.dx grid) turn face - fee face := by
  fin_cases face
  · have bound := read_mono params grid (min_le_left ((segment+1+params.bias)*params.scale grid) _ : params.stop grid segment sample ≤ _)
    rw [read_edge params grid positive ok.1, Nat.cast_add_one] at bound
    change _ ≤ ((segment : ℚ)+1)/10 - fee 0
    rw [ok.2.1,sub_zero]; exact bound
  · exact (read_mono params grid ((min_le_right ..).trans (min_le_left ..))).trans (upper_line params turn fee ok grid positive sample short 0)
  · exact (read_mono params grid ((min_le_right ..).trans (min_le_right ..))).trans (upper_line params turn fee ok grid positive sample short 1)

theorem lower_face (params : End) (turn : ℚ) (fee : Fin 3 → ℚ) (ok : Calibrated params turn fee)
    (grid segment : ℕ) (positive : 0 < grid) (sample : Sample) (short : sample.offset ≤ 18*grid) (face : Fin 3) :
    faceQ (segment/10) (-5) (sample.cx grid) (sample.dx grid) turn face + fee face ≤
      params.read grid (params.start grid segment sample) := by
  fin_cases face
  · have bound := read_mono params grid (le_max_left ((segment+params.bias)*params.scale grid) _ : _ ≤ params.start grid segment sample)
    rw [read_edge params grid positive ok.1] at bound
    change (segment : ℚ)/10 + fee 0 ≤ _
    rw [ok.2.1,add_zero]; exact bound
  · exact (lower_line params turn fee ok grid positive sample short 0).trans (read_mono params grid ((le_max_left ..).trans (le_max_right ..)))
  · exact (lower_line params turn fee ok grid positive sample short 1).trans (read_mono params grid ((le_max_right ..).trans (le_max_right ..)))

def Matched (leaf : Leaf) (axis : Bool) (normal grid : ℕ) (samples : Fin 4 → Sample) : Prop :=
  ∀ site, (samples site).offset ≤ 18*grid ∧ (samples site).cx grid = centerAt leaf axis site ∧
    (samples site).dx grid = offAt leaf axis ((normal : ℚ)/10) site

instance (leaf : Leaf) (axis : Bool) (normal grid : ℕ) (samples : Fin 4 → Sample) : Decidable (Matched leaf axis normal grid samples) := by
  unfold Matched; infer_instance

theorem natural_rail (leaf : Leaf) (fee : Fin 3 → ℚ) (low high : End) (lo : Calibrated low leaf.lo fee) (hi : Calibrated high leaf.hi fee)
    (grid : ℕ) (positive : 0 < grid) (rail : Rail) (samples : Fin 4 → Sample) (matchOK : Matched leaf rail.vertical rail.normal grid samples)
    (first : ∀ site, rail.first site ≤ low.bill grid rail.segment (samples site))
    (last : ∀ site, rail.last site ≤ high.bill grid rail.segment (samples site)) : RailOK leaf fee rail := by
  have lengths (params : End) (turn : ℚ) (ok : Calibrated params turn fee) (site : Fin 4) (top bottom : Fin 3) :
      params.bill grid rail.segment (samples site) ≤
        faceQ rail.stop 5 (centerAt leaf rail.vertical site) (offAt leaf rail.vertical rail.level site) turn top - fee top -
        (faceQ rail.start (-5) (centerAt leaf rail.vertical site) (offAt leaf rail.vertical rail.level site) turn bottom + fee bottom) := by
    obtain ⟨short,cx,dx⟩ := matchOK site
    have a := upper_face params turn fee ok grid rail.segment positive (samples site) short top
    have b := lower_face params turn fee ok grid rail.segment positive (samples site) short bottom
    rw [cx,dx] at a b
    exact sub_le_sub a b
  refine ⟨?_,fun top bottom site => (first site).trans (lengths low _ lo site top bottom),
    fun top bottom site => (last site).trans (lengths high _ hi site top bottom)⟩
  intro site
  obtain ⟨short,_,dx⟩ := matchOK site
  change -9 ≤ 10*offAt leaf rail.vertical ((rail.normal : ℚ)/10) site ∧ _
  change _ ∧ 10*offAt leaf rail.vertical ((rail.normal : ℚ)/10) site ≤ 9
  rw [← dx]
  unfold Sample.dx
  have span : ((samples site).offset : ℚ) ≤ 18*(grid : ℚ) := by exact_mod_cast short
  have ratioHi := (div_le_iff₀ (by positivity : (0:ℚ) < grid)).mpr span
  have ratioLo : (0:ℚ) ≤ ((samples site).offset : ℚ)/grid := by positivity
  constructor <;> linarith

#print axioms upper_face
#print axioms lower_face
#print axioms natural_rail

end SqPack.Fast51
