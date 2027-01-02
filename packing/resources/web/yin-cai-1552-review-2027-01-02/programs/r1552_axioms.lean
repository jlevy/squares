import SquarePackingAsymptotic

/-!
Lane r1552 (think-ffk2), issue 1552 at 4dac0f86: the axioms of the theorems the issue
names, of what they rest on, and of each of the 30 witness checks.

  lake env lean r1552_axioms.lean     (in lean-asymptotic/, after the build)
-/

-- claim 1: the explicit waste bound and the side bound
#print axioms SquarePacking.FiniteBridge.twelve_and_a_half
#print axioms SquarePacking.FiniteBridge.without_roots
#print axioms SquarePacking.FiniteBridge.side_bound
#print axioms SquarePacking.FiniteBridge.below_linear
#print axioms SquarePacking.FiniteBridge.bridge
#print axioms SquarePacking.TowerD.explicit_bound
#print axioms SquarePacking.TowerD.side_bound
-- claim 2: the width obstruction
#print axioms SquarePacking.FiniteBridge.no_fan_below_64
#print axioms SquarePacking.FiniteBridge.end_le_upright
#print axioms SquarePacking.FiniteBridge.fan_le_upright
#print axioms SquarePacking.FiniteBridge.strip_le_upright
#print axioms SquarePacking.FiniteBridge.columns_le_upright
#print axioms SquarePacking.FiniteBridge.columns_reach
#print axioms SquarePacking.FiniteBridge.wall_steep
#print axioms SquarePacking.FiniteBridge.strip_wins
#print axioms SquarePacking.TowerD.strip_fits
#print axioms SquarePacking.TowerD.Fan.fits
#print axioms SquarePacking.TowerD.curved_gluing
#print axioms SquarePacking.TowerD.volume_bound
-- claim 3: two orientations
#print axioms SquarePacking.StripsEnd.rational_two_angle_twenty
#print axioms SquarePacking.StripsEnd.farey_corridor_board
#print axioms SquarePacking.StripsEnd.few_angles_do_not_waste_linearly
#print axioms SquarePacking.StripsEnd.one_tilt_waste
#print axioms SquarePacking.StripsEnd.one_tilt
#print axioms SquarePacking.StripsEnd.nearly_full
#print axioms SquarePacking.StripsEnd.packs_of_two
#print axioms SquarePacking.StripsEnd.closed_in
#print axioms SquarePacking.StripsEnd.interior_eq
#print axioms SquarePacking.StripsEnd.full_board
#print axioms UnitSquarePacking.interior_unitSq
#print axioms UnitSquarePacking.unitSq_eq_setOf
-- claims 4 to 6: the witnesses and the families
#print axioms SquarePacking.BelowInteger.seventy_two
#print axioms SquarePacking.BelowInteger.first_board_308
#print axioms SquarePacking.BelowInteger.delete_K
#print axioms SquarePacking.BelowInteger.delete_fewer
#print axioms SquarePacking.BelowInteger.delete_two_fewer
#print axioms SquarePacking.BelowInteger.Gain.add
#print axioms SquarePacking.BelowInteger.Gain.below
#print axioms SquarePacking.BelowInteger.Below.to_atlas
#print axioms SquarePacking.BelowInteger.records1
#print axioms SquarePacking.BelowInteger.records2
#print axioms SquarePacking.BelowInteger.gain_all
#print axioms SquarePacking.BelowInteger.gain_two_all
#print axioms SquarePacking.Records.fits_of_ok
#print axioms SquarePacking.Records.room_of_ok
#print axioms SquarePacking.RoomCalculus.Fits.to_atlas
#print axioms SquarePacking.RoomCalculus.Room.join
#print axioms SquarePacking.RoomCalculus.Room.pad
-- what the release states beside the issue
#print axioms SquarePacking.QuarterTurn.quarter_turn_count
#print axioms SquarePacking.QuarterTurn.quarter_turn_squares
#print axioms SquarePacking.QuarterTurn.no_quarter_turn
-- the 30 witness checks
#print axioms SquarePacking.BelowInteger.r72_ok
#print axioms SquarePacking.BelowInteger.r90_ok
#print axioms SquarePacking.BelowInteger.r110_ok
#print axioms SquarePacking.BelowInteger.r132_ok
#print axioms SquarePacking.BelowInteger.r157_ok
#print axioms SquarePacking.BelowInteger.r183_ok
#print axioms SquarePacking.BelowInteger.r211_ok
#print axioms SquarePacking.BelowInteger.r241_ok
#print axioms SquarePacking.BelowInteger.r273_ok
#print axioms SquarePacking.BelowInteger.r307_ok
#print axioms SquarePacking.BelowInteger.r343_ok
#print axioms SquarePacking.BelowInteger.r381_ok
#print axioms SquarePacking.BelowInteger.r421_ok
#print axioms SquarePacking.BelowInteger.r463_ok
#print axioms SquarePacking.BelowInteger.r507_ok
#print axioms SquarePacking.BelowInteger.r553_ok
#print axioms SquarePacking.BelowInteger.r601_ok
#print axioms SquarePacking.BelowInteger.r308_ok
#print axioms SquarePacking.BelowInteger.r344_ok
#print axioms SquarePacking.BelowInteger.r382_ok
#print axioms SquarePacking.BelowInteger.r422_ok
#print axioms SquarePacking.BelowInteger.r464_ok
#print axioms SquarePacking.BelowInteger.r508_ok
#print axioms SquarePacking.BelowInteger.r554_ok
#print axioms SquarePacking.BelowInteger.r602_ok
#print axioms SquarePacking.BelowInteger.r652_ok
#print axioms SquarePacking.BelowInteger.r704_ok
#print axioms SquarePacking.BelowInteger.r758_ok
#print axioms SquarePacking.BelowInteger.r814_ok
#print axioms SquarePacking.BelowInteger.r872_ok
