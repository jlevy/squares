-- Not `import SquarePacking`: a plain file importing the whole library maps more files than this
-- container's vm.max_map_count allows (see r1535_two_imports.py). These imports hold every
-- declaration named below.
import SquarePacking.SquareCovering
import SquarePacking.WastedSpace
import SquarePacking.WastedSpace.BelowInteger
import SquarePacking.WastedSpace.Transition
import SquarePacking.WastedSpace.Row
import SquarePacking.Deficiency
import SquarePacking.AddingSquares
import SquarePacking.Orientations

/-!
Axiom print for the covering development of Hakkush-07/square-packing at 098ae00:
every theorem named in issue 1535 or in the watch read of that commit, every theorem the
issue's five linked Lean files state in public, and the packing theorems the comparison
proofs call. Run against the built library:

  lake env lean r1535_axioms.lean
-/

open SquarePacking SquarePacking.SquareCovering

-- Basic.lean, Attainment.lean, Enlargement.lean: the definitions' own theorems.
#print axioms SquarePacking.SquareCovering.number_attained
#print axioms SquarePacking.SquareCovering.number_le_iff
#print axioms SquarePacking.SquareCovering.number_mono
#print axioms SquarePacking.SquareCovering.area_le_number
#print axioms SquarePacking.SquareCovering.number_le_grid
#print axioms SquarePacking.SquareCovering.number_integer
#print axioms SquarePacking.SquareCovering.number_zero
#print axioms SquarePacking.SquareCovering.excess_nonneg
#print axioms SquarePacking.SquareCovering.excess_integer
#print axioms SquarePacking.SquareCovering.side_attained
#print axioms SquarePacking.SquareCovering.number_le_iff_le_side
#print axioms SquarePacking.SquareCovering.enlargement_isLeast
#print axioms SquarePacking.SquareCovering.enlargement_stable
#print axioms SquarePacking.SquareCovering.number_right
#print axioms SquarePacking.SquareCovering.enlargement_le_iff
#print axioms SquarePacking.SquareCovering.enlargement_isLeast_side
#print axioms SquarePacking.SquareCovering.side_eq_integer_iff
#print axioms SquarePacking.SquareCovering.sq_lt_enlargement

-- Claim (a): the uniform upper bound with three orientations.
#print axioms SquarePacking.SquareCovering.excess_le_grid_gap
#print axioms SquarePacking.SquareCovering.three_orientation_upper
#print axioms SquarePacking.SquareCovering.excess_three_fifths_upper
#print axioms SquarePacking.SquareCovering.excess_three_fifths_isBigO

-- Claim (b): the order profile (Profile/Order.lean and what it rests on).
#print axioms SquarePacking.SquareCovering.excess_quadratic_lower
#print axioms SquarePacking.SquareCovering.excess_away_from_next_integer
#print axioms SquarePacking.SquareCovering.excess_gap
#print axioms SquarePacking.SquareCovering.Profile.first
#print axioms SquarePacking.SquareCovering.Profile.middle
#print axioms SquarePacking.SquareCovering.Profile.last
#print axioms SquarePacking.SquareCovering.Profile.transitions
#print axioms SquarePacking.SquareCovering.profile_upper
#print axioms SquarePacking.SquareCovering.profile_lower
#print axioms SquarePacking.SquareCovering.profile_integer
#print axioms SquarePacking.SquareCovering.grid_order
#print axioms SquarePacking.SquareCovering.profile_theta

-- Claim (e), order form: Strict.lean and Order.lean.
#print axioms SquarePacking.SquareCovering.one_le_extra
#print axioms SquarePacking.SquareCovering.extra_upper
#print axioms SquarePacking.SquareCovering.extra_isBigO
#print axioms SquarePacking.SquareCovering.small_enlargement
#print axioms SquarePacking.SquareCovering.extra_sqrt_lower
#print axioms SquarePacking.SquareCovering.side_eq_of_littleO
#print axioms SquarePacking.SquareCovering.side_eq_of_littleO_sqrt
#print axioms SquarePacking.SquareCovering.extra_lower
#print axioms SquarePacking.SquareCovering.extra_theta
#print axioms SquarePacking.SquareCovering.extra_not_sqrt
#print axioms SquarePacking.SquareCovering.side_stable
#print axioms SquarePacking.SquareCovering.half_integer

-- Claim (c): the sharp law (Sharp/Upper.lean, Sharp/ProfileLower.lean, Sharp/Limits.lean).
#print axioms SquarePacking.SquareCovering.Sharp.coefficient_pos
#print axioms SquarePacking.SquareCovering.Sharp.coefficient_pow
#print axioms SquarePacking.SquareCovering.sharp_upper
#print axioms SquarePacking.SquareCovering.sharp_upper_relative
#print axioms SquarePacking.SquareCovering.Sharp.last_range_lower
#print axioms SquarePacking.SquareCovering.sharp_lower
#print axioms SquarePacking.SquareCovering.sharp_relative
#print axioms SquarePacking.SquareCovering.sharp_additive
#print axioms SquarePacking.SquareCovering.optimal_straight_energy

-- Claim (d): the comparison with packing (Comparison.lean, Sharp/Fractions.lean, SharpComparison.lean).
#print axioms SquarePacking.SquareCovering.excess_le_waste
#print axioms SquarePacking.SquareCovering.waste_le_excess
#print axioms SquarePacking.SquareCovering.half_integer_comparison
#print axioms SquarePacking.SquareCovering.moving_fraction_excess_limit
#print axioms SquarePacking.SquareCovering.fraction_excess_relative
#print axioms SquarePacking.SquareCovering.Sharp.coefficient_eq_twice
#print axioms SquarePacking.SquareCovering.fraction_comparison
#print axioms SquarePacking.SquareCovering.half_integer_asymptotics
#print axioms SquarePacking.SquareCovering.relative_comparison
#print axioms SquarePacking.SquareCovering.inverse_square_waste
#print axioms SquarePacking.SquareCovering.inverse_square_contrast

-- Claim (e), sharp form: Sharp/Enlargement.lean and GridThresholds.lean.
#print axioms SquarePacking.SquareCovering.extra_limit
#print axioms SquarePacking.SquareCovering.extra_asymptotic
#print axioms SquarePacking.SquareCovering.grid_thresholds
#print axioms SquarePacking.SquareCovering.extra_equivalent_area

-- The inverse law (second manuscript, section 9).
#print axioms SquarePacking.SquareCovering.side_relative_limit
#print axioms SquarePacking.SquareCovering.side_additive
#print axioms SquarePacking.SquareCovering.deletion_bounds
#print axioms SquarePacking.SquareCovering.few_deletions
#print axioms SquarePacking.SquareCovering.one_deletion

-- The packing theorems the comparison proofs call.
#print axioms SquarePacking.WastedSpace.first_extra_limit
#print axioms SquarePacking.WastedSpace.critical_count_limit
#print axioms SquarePacking.WastedSpace.moving_fraction_waste_limits
#print axioms SquarePacking.WastedSpace.uniform_row_waste
#print axioms SquarePacking.WastedSpace.BelowInteger.relative_waste
#print axioms SquarePacking.minimumWaste_away_from_integers
#print axioms SquarePacking.WastedSpace.minimumWaste_three_fifths_upper
