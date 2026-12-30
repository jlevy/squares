import SqPack.Draft.FundedAreaVolume

namespace SqPack.Funded

structure GridLayer where
  pos : ℕ
  start : ℕ
  len : ℕ
  units : ℕ
  deriving DecidableEq, Repr

def decode (code : ℕ) : GridLayer :=
  ⟨code%141, code/141%141, code/141/141%141, code/141/141/141⟩

def GridLayer.rational (edge : GridLayer) : ℚ × ℚ × ℚ × ℚ :=
  ((edge.pos : ℚ)/10, (edge.start : ℚ)/10, ((edge.start+edge.len : ℕ) : ℚ)/10, 10*(edge.units : ℚ))

noncomputable def GridLayer.real (edge : GridLayer) : Layer :=
  ⟨(edge.pos : ℝ)/10, (edge.start : ℝ)/10, ((edge.start+edge.len : ℕ) : ℝ)/10, 10*(edge.units : ℝ)⟩

def GridLayer.weight (edge : GridLayer) := edge.len*edge.units

def GridLayer.orbit (edge : GridLayer) : List GridLayer :=
  let xs := if 2*edge.start+edge.len=140 then [edge.start] else [edge.start,140-(edge.start+edge.len)]
  let ys := if edge.pos=70 then [edge.pos] else [edge.pos,140-edge.pos]
  ys.flatMap fun yy => xs.map fun xx => {edge with start := xx, pos := yy}

def GridLayer.orbitWeight (edge : GridLayer) : ℕ :=
  edge.weight * (if 2*edge.start+edge.len=140 then 1 else 2) * (if edge.pos=70 then 1 else 2)

theorem GridLayer.orbit_weight (edge : GridLayer) :
    (edge.orbit.map GridLayer.weight).sum = edge.orbitWeight := by
  unfold orbit orbitWeight
  split <;> split <;> simp [weight] <;> omega

def gridEdges (seeds : List ℕ) := seeds.flatMap fun code => (decode code).orbit
def halfWeight (seeds : List ℕ) := (seeds.map fun code => (decode code).orbitWeight).sum

theorem gridEdges_weight (seeds : List ℕ) : ((gridEdges seeds).map GridLayer.weight).sum = halfWeight seeds := by
  induction seeds with
  | nil => rfl
  | cons code rest ih =>
    simp only [gridEdges,List.flatMap_cons,List.map_append,List.sum_append,GridLayer.orbit_weight] at *
    simp [halfWeight,ih]

theorem GridLayer.real_weight (edge : GridLayer) :
    ENNReal.ofReal edge.real.height * ENNReal.ofReal (edge.real.hi-edge.real.lo) = (edge.weight : ENNReal) := by
  have length : edge.real.hi-edge.real.lo = (edge.len : ℝ)/10 := by unfold real; push_cast; ring
  rw [length, ← ENNReal.ofReal_mul (by unfold real; positivity : 0 ≤ edge.real.height)]
  have prod : edge.real.height*((edge.len : ℝ)/10) = (edge.weight : ℝ) := by unfold real weight; push_cast; ring
  simp [prod]

theorem layerList_weight (edges : List GridLayer) :
    ((edges.map GridLayer.real).map (fun edge => ENNReal.ofReal edge.height * ENNReal.ofReal (edge.hi-edge.lo))).sum =
      (((edges.map GridLayer.weight).sum : ℕ) : ENNReal) := by
  induction edges with
  | nil => simp
  | cons edge rest ih => simp only [List.map_cons,List.sum_cons,Nat.cast_add,edge.real_weight,ih]

noncomputable def gridMeasure (seeds : List ℕ) :=
  let edges := (gridEdges seeds).map GridLayer.real
  hBoard edges + vBoard edges + (999600000 : ENNReal) • rectArea (58/10) (82/10) (58/10) (82/10)

theorem gridMeasure_total (seeds : List ℕ) :
    gridMeasure seeds Set.univ = ((2*halfWeight seeds+5757696000 : ℕ) : ENNReal) := by
  have patchArea : (999600000 : ENNReal) * rectArea (58/10) (82/10) (58/10) (82/10) Set.univ = 5757696000 := by
    rw [rectArea_total]
    change ENNReal.ofReal (999600000 : ℝ) * _ = _
    rw [← ENNReal.ofReal_mul (by norm_num), ← ENNReal.ofReal_mul (by norm_num)]
    norm_num
  simp only [gridMeasure,MeasureTheory.Measure.add_apply,MeasureTheory.Measure.smul_apply,smul_eq_mul,
    patchArea,hBoard_univ,vBoard_univ,layerList_weight,gridEdges_weight,Nat.cast_add,Nat.cast_mul,Nat.cast_ofNat]
  ring

#print axioms gridMeasure_total

end SqPack.Funded
