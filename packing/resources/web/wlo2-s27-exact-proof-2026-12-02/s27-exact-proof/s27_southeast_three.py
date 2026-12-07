"""Check the three-tile orientation obstruction in a certified projection."""
from fractions import Fraction as F
from typing import NamedTuple

from s27_feasibility import BOARD, marks
from s27_opposite import box, minus, plus, times


class OrientationCase(NamedTuple):
    diamond: int
    upper: int
    lower: int
    flip_x: bool
    tilt: F
    pair_tilt: F


ORIENTATION_CASES = {
    (5,8,15,17,18): OrientationCase(23,24,28,False,F(1,1000),F(1,2500)),
    (5,7,10,18,19): OrientationCase(24,23,30,True,F(1,1400),F(1,7000)),
}


def check_orientation_bands(poses,case):
    eps = case.tilt

    def cosine_min(limit):
        return 1-limit**2/(2-limit**2)

    def reflect_x(interval):
        return minus(box(BOARD),interval) if case.flip_x else interval

    def transform(mark):
        x,y,folded_sine = poses[mark]
        return reflect_x(x),minus(box(BOARD),y),folded_sine

    def magnitude(interval):
        return max(map(abs,interval))

    diamond_x,diamond_y,diamond_sine = transform(case.diamond)
    upper_x,upper_y,upper_sine = transform(case.upper)
    lower_x,lower_y,lower_sine = transform(case.lower)

    # Exclude the axis band for the middle tile and the diagonal band for its neighbors.
    assert diamond_sine[0]>eps
    min_diagonal_component = cosine_min(eps)-eps
    assert all(2*sine[1]**2 < min_diagonal_component**2 for sine in (upper_sine,lower_sine))

    def rule_out_bands(diamond, upper_axis, lower_axis):
        # Vacant mark 18 still participates in the nearest-mark comparison.
        rack = marks()
        x18,y18 = reflect_x(box(rack[18][0]))[0],BOARD-rack[18][1]
        own_x,own_y = reflect_x(box(rack[case.upper][0]))[0],BOARD-rack[case.upper][1]
        slope_max = upper_axis/cosine_min(upper_axis)
        other_dx = magnitude(minus(upper_x,box(x18)))
        other_y = minus(box(y18),upper_y)
        assert other_dx+slope_max*other_y[1] <= other_y[0]-slope_max*other_dx
        x_gap = magnitude(minus(times(box(2),upper_x),box(own_x+x18)))
        max_upper_y = min(upper_y[1],(y18+own_y)/2 + slope_max*x_gap/2)
        bounded_upper_y = (upper_y[0],max_upper_y)

        # Each coordinate of a facing corner differs from the center by
        # (cos(theta) ± sin(theta))/2.
        upper_offset = box((cosine_min(upper_axis)-upper_axis)/2,(1+upper_axis)/2)
        lower_offset = box((cosine_min(lower_axis)-lower_axis)/2,(1+lower_axis)/2)
        corner_gaps = (
            (minus(diamond_x,plus(lower_x,lower_offset)),minus(diamond_y,plus(lower_y,lower_offset))),
            (minus(minus(upper_x,upper_offset),diamond_x),minus(minus(bounded_upper_y,upper_offset),diamond_y)),
        )
        for u,v in corner_gaps:
            assert u[0]>=0 and v[0]>=0
            difference = magnitude(minus(u,v))
            short = difference+diamond*(u[1]+v[1])
            assert short>=0 and 2*short**2<1
            assert cosine_min(diamond)*(u[0]+v[0])-diamond*difference>=0

        # The signed diamond tilt is common to both long faces. The middle
        # center cancels, leaving the endpoint differences and two sines.
        offset_difference = minus(minus(bounded_upper_y,upper_x),minus(lower_y,lower_x))
        correction = diamond*(magnitude(offset_difference)+upper_axis+lower_axis)
        gap = (upper_x[1]+max_upper_y-lower_x[0]-lower_y[0]
               -cosine_min(upper_axis)-cosine_min(lower_axis)+correction)
        assert gap<0 or gap**2<2

    rule_out_bands(eps,eps,eps)
    # This second bound leaves the lower tile free throughout its projection.
    rule_out_bands(case.pair_tilt,case.pair_tilt,lower_sine[1])
