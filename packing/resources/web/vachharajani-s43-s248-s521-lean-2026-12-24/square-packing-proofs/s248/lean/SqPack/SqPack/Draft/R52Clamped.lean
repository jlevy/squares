import SqPack.Draft.R52Std

noncomputable section

namespace SqPack.Clamped52

open Fast51 Hoist52 Ticket51

theorem pixels_of_window (leaf : Leaf) (radius : ℚ) (west east south north : ℕ)
    (test : ℕ → ℕ → Prop)
    (left : (west : ℚ) ≤ max 0 (leaf.west - radius)) (right : leaf.east + radius < (east : ℚ))
    (bottom : (south : ℚ) ≤ max 0 (leaf.south - radius)) (top : leaf.north + radius < (north : ℚ))
    (within : ∀ col, col < east → ∀ row, row < north →
      (west ≤ col ∧ south ≤ row ∧ col < 23 ∧ row < 23) → test col row) :
    ∀ col, col < 23 → ∀ row, row < 23 → InRadius leaf radius col row → test col row := by
  intro col colLt row rowLt reach
  obtain ⟨colLo, colHi, rowLo, rowHi⟩ := reach
  have one : (west : ℚ) < (col : ℚ) + 1 := left.trans_lt (max_lt (by positivity) colLo)
  have two : (south : ℚ) < (row : ℚ) + 1 := bottom.trans_lt (max_lt (by positivity) rowLo)
  have lowCol : west < col + 1 := by exact_mod_cast one
  have lowRow : south < row + 1 := by exact_mod_cast two
  have highCol : col < east := by exact_mod_cast colHi.trans_lt right
  have highRow : row < north := by exact_mod_cast rowHi.trans_lt top
  exact within col highCol row highRow ⟨by omega, by omega, colLt, rowLt⟩

theorem std_ok (kit : Kit) (lines : List Line) (cx cy : Fin 4 → ℕ) (west east south north : ℕ)
    (shape : kit.slots = expand lines) (samples : kit.sites = stdSites kit.grid cx cy)
    (proper : kit.leaf.Proper) (gridPos : 0 < kit.grid) (denPos : 0 < kit.den) (railPos : 0 < kit.rden)
    (radiusPos : 0 ≤ kit.radius) (radiusOK : chartQ (2*kit.radius+1) 1 (2*kit.radius-1) kit.leaf.lo kit.leaf.hi)
    (low : Calibrated kit.low kit.leaf.lo (feeQ kit.leaf.lo kit.leaf.hi))
    (high : Calibrated kit.high kit.leaf.hi (feeQ kit.leaf.lo kit.leaf.hi))
    (order : ascending ((expand lines).map slotCode) = true)
    (bounds : ∀ slot ∈ expand lines, slot.normal < 230 ∧ slot.segment < 230 ∧
      Board49.unit * slot.weight ≤ kit.rden * (10 * Rate52.fastRate slot.normal slot.segment))
    (corners : Corners kit.leaf kit.grid cx cy)
    (lineFit : ∀ line ∈ lines, LineFit kit.grid cx cy line.axis line.normal)
    (left : (west : ℚ) ≤ max 0 (kit.leaf.west - kit.radius)) (right : kit.leaf.east + kit.radius < (east : ℚ))
    (bottom : (south : ℚ) ≤ max 0 (kit.leaf.south - kit.radius)) (top : kit.leaf.north + kit.radius < (north : ℚ))
    (pixels : ∀ col, col < east → ∀ row, row < north → (west ≤ col ∧ south ≤ row ∧ col < 23 ∧ row < 23) →
      Board49.unit * (kit.base + kit.extra col row) ≤ kit.den * (100*Board49.pixel 23 (Board49.column row) (Board49.column col)))
    (totals : ∀ site, 1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.low kit.grid kit.rden kit.sites lines site ∧
      1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.high kit.grid kit.rden kit.sites lines site) : kit.OK := by
  refine ⟨proper, gridPos, denPos, railPos, radiusPos, radiusOK, low, high, ?_, ?_, ?_, ?_, ?_⟩
  · rw [shape, samples]
    apply matched_expand
    exact fun line listed => matched_std kit.leaf kit.grid gridPos cx cy corners line.axis line.normal (lineFit line listed)
  · rw [shape]; intro slot listed
    obtain ⟨small, short, paid⟩ := bounds slot listed
    rw [rate_eq slot.normal slot.segment small short]; exact paid
  · rw [shape]; exact ids_of_codes _ order fun slot listed => ⟨(bounds slot listed).1, (bounds slot listed).2.1⟩
  · exact pixels_of_window kit.leaf kit.radius west east south north _ left right bottom top pixels
  · intro site; rw [shape, net_lines, net_lines]; exact totals site

#print axioms pixels_of_window
#print axioms std_ok

end SqPack.Clamped52
