import SquarePacking
import SquarePacking.Axioms
-- r1506b probe, a plain (non-module) file: for each theorem the axioms the kernel's
-- environment records, then its elaborated statement; then the definitions it speaks of.
set_option pp.fieldNotation false
#print axioms SquarePacking.main_three_phase_theorem
#print axioms SquarePacking.main_three_phase_packing_theorem
#print axioms SquarePacking.minWastedArea_three_fifths_ub
#print axioms SquarePacking.three_phase_lower_bound
#print axioms SquarePacking.minWastedArea_three_phase_lb
#print axioms SquarePacking.three_phase_upper_bound
#print axioms SquarePacking.minWastedArea_three_phase_ub
#print axioms SquarePacking.phase_I_lower_bound
#print axioms SquarePacking.phase_II_lower_bound
#print axioms SquarePacking.phase_III_lower_bound
#print axioms SquarePacking.explicit_three_fifths_lb
#print axioms SquarePacking.minWastedArea_three_fifths_lb
#print axioms SquarePacking.explicit_three_eighths_lb
#print axioms SquarePacking.minWastedArea_three_eighths_lb
#print axioms SquarePacking.explicit_three_fifths_ub
#print axioms SquarePacking.explicit_three_fifths_ub_all_real
#print axioms SquarePacking.minWastedArea_three_fifths_ub_all_real
#print axioms SquarePacking.standardDeficiency_plus_one_ge
#print axioms SquarePacking.standardDeficiency_ge_sub_one
#print axioms SquarePacking.standardDeficiency_ge_half_of_pos
#print axioms SquarePacking.wastedArea_half_int_ge_quarter
#print axioms SquarePacking.wastedArea_half_int_three_fifths_lb
#print axioms SquarePacking.minWastedArea_half_int_three_fifths_lb
#print axioms SquarePacking.minBoxSide_sq
#print axioms SquarePacking.minBoxSide_mono
#print axioms SquarePacking.minBoxSide_lt_iff
#print axioms SquarePacking.minBoxSide_le_of_packing
#print axioms SquarePacking.sqrt_le_minBoxSide
#print axioms SquarePacking.standardDeficiency_mem
#print axioms SquarePacking.le_standardDeficiency
#print axioms SquarePacking.standardDeficiency_lt_sq
#print axioms SquarePacking.minBoxSide_sub_standardDeficiency
#print axioms SquarePacking.minBoxSide_sub_standardDeficiency_succ_lt
#print axioms SquarePacking.minBoxSide_sub_eq_iff
#print axioms SquarePacking.one_le_standardDeficiency_iff
#print axioms SquarePacking.minWastedArea_le
#print axioms SquarePacking.minWastedArea_nonneg
#print axioms SquarePacking.wastedArea_nonneg
#print axioms SquarePacking.c_lb_pos
#print axioms SquarePacking.C_ub_pos
#print axioms SquarePacking.C_three_fifths_pos
#print axioms SquarePacking.c_half_pos
#print axioms SquarePacking.c_phase1_pos
#check @SquarePacking.main_three_phase_theorem
#check @SquarePacking.main_three_phase_packing_theorem
#check @SquarePacking.minWastedArea_three_fifths_ub
#check @SquarePacking.three_phase_lower_bound
#check @SquarePacking.minWastedArea_three_phase_lb
#check @SquarePacking.three_phase_upper_bound
#check @SquarePacking.minWastedArea_three_phase_ub
#check @SquarePacking.phase_I_lower_bound
#check @SquarePacking.phase_II_lower_bound
#check @SquarePacking.phase_III_lower_bound
#check @SquarePacking.explicit_three_fifths_lb
#check @SquarePacking.minWastedArea_three_fifths_lb
#check @SquarePacking.explicit_three_eighths_lb
#check @SquarePacking.minWastedArea_three_eighths_lb
#check @SquarePacking.explicit_three_fifths_ub
#check @SquarePacking.explicit_three_fifths_ub_all_real
#check @SquarePacking.minWastedArea_three_fifths_ub_all_real
#check @SquarePacking.standardDeficiency_plus_one_ge
#check @SquarePacking.standardDeficiency_ge_sub_one
#check @SquarePacking.standardDeficiency_ge_half_of_pos
#check @SquarePacking.wastedArea_half_int_ge_quarter
#check @SquarePacking.wastedArea_half_int_three_fifths_lb
#check @SquarePacking.minWastedArea_half_int_three_fifths_lb
#check @SquarePacking.minBoxSide_sq
#check @SquarePacking.minBoxSide_mono
#check @SquarePacking.minBoxSide_lt_iff
#check @SquarePacking.minBoxSide_le_of_packing
#check @SquarePacking.sqrt_le_minBoxSide
#check @SquarePacking.standardDeficiency_mem
#check @SquarePacking.le_standardDeficiency
#check @SquarePacking.standardDeficiency_lt_sq
#check @SquarePacking.minBoxSide_sub_standardDeficiency
#check @SquarePacking.minBoxSide_sub_standardDeficiency_succ_lt
#check @SquarePacking.minBoxSide_sub_eq_iff
#check @SquarePacking.one_le_standardDeficiency_iff
#check @SquarePacking.minWastedArea_le
#check @SquarePacking.minWastedArea_nonneg
#check @SquarePacking.wastedArea_nonneg
#check @SquarePacking.c_lb_pos
#check @SquarePacking.C_ub_pos
#check @SquarePacking.C_three_fifths_pos
#check @SquarePacking.c_half_pos
#check @SquarePacking.c_phase1_pos
#print SquarePacking.UnitSquare
#print SquarePacking.UnitSquare.openRegion
#print SquarePacking.Packing
#print SquarePacking.wastedArea
#print SquarePacking.minWastedArea
#print SquarePacking.minBoxSide
#print SquarePacking.standardDeficiency
#print SquarePacking.threePhaseEnvelope
#print SquarePacking.c_lb
#print SquarePacking.c_phase1
#print SquarePacking.c_phase2
#print SquarePacking.c_phase3
#print SquarePacking.c_half
#print SquarePacking.r_phase1
#print SquarePacking.r_phase2
#print SquarePacking.r_phase3_pow
#print SquarePacking.C_ub
#print SquarePacking.C_three_fifths
#print SquarePacking.c_floor
#print SquarePacking.C_con
#print SquarePacking.C_AS
-- The constants as the kernel sees them: each closed by `norm_num` from the definitions alone.
example : SquarePacking.c_half = 93 / 10 ^ 10 := by unfold SquarePacking.c_half; norm_num
example : SquarePacking.C_ub = 52 := rfl
example : SquarePacking.C_three_fifths = 15 := rfl
example : SquarePacking.r_phase1 = 276 / 10 ^ 9 := rfl
example : SquarePacking.r_phase2 = 384 / 10 ^ 11 := rfl
-- A statement about the new definitions that the source does not state in this direction:
-- c*(k) >= 1 follows once k^2 - 1 squares need side k (the hypothesis of
-- `standardDeficiency_ge_half_of_pos`; the source does not prove s(k^2 - 1) = k).
example (k : ℕ) (hk : 1 ≤ k) (h : SquarePacking.minBoxSide (k ^ 2 - 1) = (k : ℝ)) :
    1 ≤ SquarePacking.standardDeficiency k :=
  (SquarePacking.one_le_standardDeficiency_iff hk).mpr h
-- The definitions at trivial points, from the source's own lemmas: s(1) = 1, s(4) = 2, c*(1) = 0.
example : SquarePacking.minBoxSide 1 = 1 := by simpa using SquarePacking.minBoxSide_sq 1
example : SquarePacking.minBoxSide 4 = 2 := by simpa using SquarePacking.minBoxSide_sq 2
example : SquarePacking.standardDeficiency 1 = 0 := by
  simpa using SquarePacking.standardDeficiency_lt_sq (k := 1) le_rfl
-- The exponents are real powers of real numbers: the same statements with numeral types shown.
set_option pp.numericTypes true in
#check @SquarePacking.main_three_phase_theorem
set_option pp.numericTypes true in
#check @SquarePacking.minWastedArea_three_fifths_ub_all_real
set_option pp.numericTypes true in
#check @SquarePacking.standardDeficiency_plus_one_ge
set_option pp.numericTypes true in
#check @SquarePacking.standardDeficiency_ge_half_of_pos
set_option pp.numericTypes true in
#check @SquarePacking.minWastedArea_half_int_three_fifths_lb
set_option pp.numericTypes true in
#print SquarePacking.threePhaseEnvelope
