import SquarePackingAsymptotic

/-!
Lane r1552 (think-ffk2), issue 1552 at 4dac0f86: the statements and definitions behind the
issue's claims, printed from the built library. Each headline theorem is printed twice: as
Lean prints it, and with the types of numerals and coercions shown, so that an exponent such
as `3 / 5` is seen to be a real number and not a natural-number quotient, and a subtraction is
seen to be real or natural.

  lake env lean r1552_statements.lean     (in lean-asymptotic/, after the build)
-/

open SquarePacking

section plain
#check @FiniteBridge.twelve_and_a_half
#check @FiniteBridge.side_bound
#check @FiniteBridge.below_linear
#check @FiniteBridge.bridge
#check @TowerD.explicit_bound
#check @TowerD.side_bound
#check @FiniteBridge.no_fan_below_64
#check @FiniteBridge.end_le_upright
#check @FiniteBridge.fan_le_upright
#check @FiniteBridge.strip_le_upright
#check @FiniteBridge.columns_reach
#check @FiniteBridge.wall_steep
#check @FiniteBridge.strip_wins
#check @TowerD.strip_fits
#check @TowerD.Fan.fits
#check @TowerD.volume_bound
#check @StripsEnd.rational_two_angle_twenty
#check @StripsEnd.few_angles_do_not_waste_linearly
#check @StripsEnd.one_tilt_waste
#check @StripsEnd.nearly_full
#check @StripsEnd.packs_of_two
#check @StripsEnd.closed_in
#check @StripsEnd.interior_eq
#check @BelowInteger.seventy_two
#check @BelowInteger.first_board_308
#check @BelowInteger.delete_K
#check @BelowInteger.delete_fewer
#check @BelowInteger.delete_two_fewer
#check @BelowInteger.Gain.add
#check @BelowInteger.Below.to_atlas
#check @BelowInteger.records1
#check @BelowInteger.records2
#check @BelowInteger.r72_ok
#check @BelowInteger.r308_ok
#check @Records.fits_of_ok
#check @Records.room_of_ok
#check @RoomCalculus.Fits.to_atlas
#check @QuarterTurn.quarter_turn_count
#check @QuarterTurn.quarter_turn_squares
#check @QuarterTurn.no_quarter_turn
end plain

section typed
set_option pp.numericTypes true
set_option pp.coercions.types true
#check @FiniteBridge.twelve_and_a_half
#check @FiniteBridge.side_bound
#check @FiniteBridge.no_fan_below_64
#check @FiniteBridge.strip_wins
#check @StripsEnd.rational_two_angle_twenty
#check @StripsEnd.few_angles_do_not_waste_linearly
#check @BelowInteger.seventy_two
#check @BelowInteger.first_board_308
#check @BelowInteger.delete_K
#check @BelowInteger.delete_fewer
#check @BelowInteger.delete_two_fewer
#check @Records.fits_of_ok

#print RoomCalculus.sq
#print RoomCalculus.Fits
#print RoomCalculus.box
#print RoomCalculus.Room
#print StripsEnd.Two
#print StripsEnd.fareyCos
#print StripsEnd.fareySin
#print StripsEnd.fareyHeading
#print StripsEnd.fareyLaneLen
#print UnitSquarePacking.rot
#print UnitSquarePacking.unitSq
#print UnitSquarePacking.container
#print UnitSquarePacking.Conjectures.PacksWithAngles
#print UnitSquarePacking.Conjectures.FewAnglesWasteLinearly
#print BelowInteger.Below
#print BelowInteger.Gain
#print BelowInteger.bank1
#print BelowInteger.bank2
#print Records.Tile
#print Records.Tile.c
#print Records.Tile.s
#print Records.Tile.d
#print Records.Tile.pose
#print Records.sep
#print Records.clear
#print Records.scan
#print Records.pairs
#print Records.sorted
#print Records.wall
#print Records.ok
#print TowerD.co
#print TowerD.si
#print TowerD.turn
#print TowerD.rise
#print TowerD.sector
#print TowerD.span
#print TowerD.trap
#print TowerD.Fan
#print FiniteBridge.Columns
#print FiniteBridge.ends
#print FiniteBridge.stairs
#print FiniteBridge.upright
end typed
