"""Check the formulas, finite inputs and output of the side calculators."""

import subprocess
import sys
import unittest
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bound
import five
import layers
import lower


def direct(trial, t):
    """Compute the normalized coefficients as in Lean, summing all band minima."""
    r, W, p = trial.r, trial.W, trial.profile
    a = F(13, 50)*(W/(1-t)+(t*r/3+min(F(283, 200), 1+1/(2*r*(1-t))))/(1-t)**2)
    b = 2*(W+min(F(283, 200), F(1, 2)+1/(2*r)))/(1-t)
    loss = a + b*p.q + sum(F(h, 2**24)*min(0, a*d-b*F(x, 10**9)) for x, d, h in p.bands)
    return trial.u+t*(loss-W*(2*trial.w+4*p.q-t*W))


class Interpolation(unittest.TestCase):
    def test_profile_ceilings(self):
        # Once w >= 2.830, extension_savings gives this exact slope per
        # period. The two comparisons therefore hold on infinite tails.
        self.assertEqual(lower.POWER_START, 1024)
        savings = {k: [] for k in (1023, 1024, 3354, 3355)}
        for p in bound.profiles():
            self.assertLessEqual(p.q, p.depth)
            slope = 2*(p.base-p.strip+(bound.DENSITY-1)*(p.base-2*p.depth-F("2.830")))
            self.assertLess(slope, 0)
            for k, results in savings.items():
                L, w, U = p.extend(k)
                self.assertGreaterEqual(w, F("2.830"))
                results.append(L**2-U)
                self.assertEqual(results[-1], savings[1023][-1]+(k-1023)*slope)
        self.assertGreater(max(savings[1023]), 5)
        self.assertEqual(max(savings[1024]), F(65524095697614149, 13107200000000000))
        self.assertLess(max(savings[1024]), 5)
        self.assertGreater(max(savings[3354]), 0)
        self.assertLess(max(savings[3355]), 0)

    def test_bands_and_rates(self):
        for p in bound.profiles():
            for ratio in bound.RAMPS:
                a = bound.Trial.make(p, int(p.base)+9, ratio)
                self.assertEqual(a.price(F(0)), a.u)
                previous = None
                for t in [F(3, 400), F(1, 100), F(1, 25)]:
                    price = a.price(t)
                    self.assertEqual(price, direct(a, t))
                    rate = (price-a.u)/t
                    if previous is not None:
                        self.assertGreater(rate, previous)
                    previous = rate

    def test_endpoints(self):
        a = bound.Trial.make(bound.profiles()[0], 30, bound.LINEAR)
        t = F(3, 400)
        v = a.price(t)
        self.assertLess(v, a.u)
        for linear in (False, True):
            self.assertIsNone(a.candidate(v, t, v, linear))
            self.assertIsNone(a.candidate(a.u, t, a.u, linear))
            self.assertEqual(a.candidate(a.u, t, v, linear), a.L)
            self.assertEqual(a.candidate(a.u+1, t, v, linear), a.L)
            y = a.candidate((a.u+v)/2, t, v, linear)
            self.assertGreaterEqual(y, (a.L+a.side(t))/2)
            self.assertLess(y, a.L)

    def test_worked_example(self):
        for linear, value in [(True, "32.3482198529"), (False, "32.3482375386")]:
            y, a = bound.lower(1040, linear)
            self.assertEqual(a.profile.base, F("17.3568"))
            self.assertEqual(a.L-a.profile.base, 15)
            self.assertEqual(bound.decimal(y), value)
            self.assertLessEqual(F(value), y)
            self.assertLess(y, F(value)+F(1, bound.SCALE))

    def test_area_and_domain(self):
        for n in (0, 1, 2, 99, 1024, 10**20):
            y, a = bound.lower(n)
            self.assertIsNone(a)
            self.assertLessEqual(y*y, n)
            self.assertGreater((y+F(1, bound.SCALE))**2, n)
        with self.assertRaises(ValueError):
            bound.lower(-1)
        with self.assertRaises(ValueError):
            bound.profiles()[0].extend(0)


class FiveUnits(unittest.TestCase):
    def test_tangent_and_rounding(self):
        # Synthetic endpoint data with equality in both tests. The interval
        # is open at V=20, closed at L^2-5=31 and includes U=30.
        a = SimpleNamespace(L=F(6), W=F(2), r=F(2), u=F(30),
                            price=lambda t: F(20), side=lambda t: F(5))
        t = F(1, 25)
        self.assertEqual(five.interval(a, t), (21, 31))
        a.u += F(1, 10**15)  # slope just too small
        with self.assertRaises(ArithmeticError):
            five.interval(a, t)
        a.u = F(30)
        a.side = lambda t: F(5)-F(1, 10**15)  # area just too small
        with self.assertRaises(ArithmeticError):
            five.interval(a, t)
        with self.assertRaises(ValueError):
            five.interval(a, 0)
        a.W = a.L
        with self.assertRaises(ValueError):
            five.interval(a, t)

    def test_close_interval(self):
        p = next(p for p in bound.profiles() if p.base == F("17.2946"))
        a = bound.Trial.make(p, 282, F(1, 2))
        t = five.contraction(a)
        self.assertEqual(t, F("0.000109340658"))
        self.assertEqual(a.price(t), direct(a, t))
        self.assertEqual(five.interval(a, t), (79677, 79685))
        slack = a.side(t)**2-a.price(t)-5
        self.assertGreater(slack, F(6, 10**10))
        self.assertLess(slack, F(1, 10**9))
        self.assertGreater(2*a.side(t)*(a.L-a.side(t))-(a.u-a.price(t)), F(39, 100))

    def test_near_grid(self):
        self.assertEqual(five.near_grid(22), set(range(476, 484)))
        self.assertNotIn(31**2-9, five.near_grid(31))
        self.assertIn(32**2-9, five.near_grid(32))
        self.assertNotIn(32**2-10, five.near_grid(32))

    def test_offsets(self):
        self.assertEqual(five.missing(21), [1])
        self.assertEqual(five.missing(26), [1, 2])
        self.assertEqual(five.ranges([1, 2, 4, 7, 8, 9]), "1-2, 4, 7-9")
        for k in (20, 625):
            with self.assertRaises(ValueError):
                five.missing(k)

    def test_five_unit_cutoffs(self):
        self.assertEqual(layers.missing(21), [1])
        self.assertIn(123, layers.missing(266))  # the ratio comparison is strict
        self.assertEqual(layers.missing(609), [1])
        self.assertEqual(layers.missing(610), [])
        self.assertTrue(layers.small(500, 2))
        self.assertFalse(layers.small(499, 2))
        self.assertTrue(layers.small(350, 29))
        self.assertFalse(layers.small(350, 30))
        self.assertTrue(layers.bridge(350, 30))


class Combined(unittest.TestCase):
    def test_finite_inputs(self):
        path = lower.EXTERNAL / "square-packing/inputs.txt"
        rows = path.read_text(encoding="ascii").splitlines()
        self.assertEqual(len(rows), 47)
        for line in rows:
            n, units, _ = map(int, line.split())
            self.assertGreaterEqual(lower.lower(n, reports=False)[0], F(units, 10**8), n)
        for n, side in [(37, "6.5"), (42, "6.875"), (43, "6.944"), (50, "7.4375"),
                        (57, "7.914"), (58, "7.9804"), (65, "8.366602"),
                        (74, "8.9465"), (93, "9.975")]:
            self.assertEqual(lower.lower(n, reports=False)[0], F(side), n)

    def test_output(self):
        def run(*args):
            return subprocess.check_output(
                [sys.executable, "-IB", str(lower.HERE / "lower.py"), *args], text=True
            ).splitlines()
        self.assertEqual(run("37", "38", "42", "58"), [
            "s(37) > 6.5000000000", "s(38) >= 6.5779000000",
            "s(42) > 6.8750000000", "s(58) >= 7.9804000000"])
        counts = ["12", "30", "43", "248"]
        for line in run(*counts):
            self.assertIn("reported equality", line)
        independent = run("--no-reports", *counts)
        self.assertEqual(independent[2], "s(43) >= 6.9440000000")
        for n, line in zip(counts, independent):
            self.assertNotIn("reported", line)
            self.assertLess(F(line.split()[2]), isqrt(int(n))+1)
        self.assertNotIn("reported", run("--simple", "43")[0])

    def test_direct_cutoffs(self):
        # Compare all affected grid sizes with the old uniform 23/2 multiplier.
        count = 0
        for d, first in enumerate((5300, 6800, 8400, 10500), start=10):
            self.assertIsNone(lower.grid_reason(first-1, d))
            K = first
            while (2*K)**3 < 23**3*d**8:
                self.assertEqual(lower.lower(K*K-d)[0], K)
                count += 1
                K += 1
        self.assertEqual(count, 647)
        for d in range(14, 101):
            first = lower.DIRECT[d]
            D = 23 if d <= 15 else 20 if d <= 17 else 19
            self.assertLessEqual((2*first)**3, D**3*d**8)
            self.assertLess(D**3*d**8, (2*(first+1))**3)
            self.assertIsNone(lower.grid_reason(first-1, d))
            self.assertEqual(lower.lower(first*first-d)[0], first)

    def test_comparison_table(self):
        for n, interp, growing in [(390937, 42521, 50000), (391250, 54181, 50000),
                                  (1049600, 44790, 50010), (12848640, 0, 80000)]:
            y = max(bound.lower(n, linear)[0] for linear in (False, True))
            self.assertEqual(int(10000*max(0, y*y-n)), interp)
            k = isqrt(n)
            # Floor the correction itself, before rounding the side.
            if k < 1024:
                self.assertEqual(growing, 50000)
            else:
                target = k**3*10000**8
                self.assertLessEqual(14**3*growing**8, target)
                self.assertGreater(14**3*(growing+1)**8, target)

    def test_power(self):
        self.assertLess(1023**3, 14**3 * 5**8)
        self.assertGreater(1024**3, 14**3 * 5**8)
        self.assertEqual(lower.denominator(3097312), 14)
        self.assertEqual(lower.denominator(3097313), 11)
        for start, old, new in [(11*10**8, 11, F(13, 2)),
                                (13*20**8//2, F(13, 2), F(9, 2)),
                                (9*100**8//2, F(9, 2), 3),
                                (3*1000**8, 3, 2)]:
            self.assertEqual(lower.denominator(start-1), old)
            self.assertEqual(lower.denominator(start), new)
        S = bound.SCALE
        for k in (1024, 3584, 3097312, 3097313, 11*10**8, 13*20**8//2, 10**30):
            for m in (1, k, 2*k):
                n = k*k+m
                y = lower.growing(n, k)
                def valid(t):
                    return (t <= (k+1)*S and lower.denominator(k)**3 *
                            max(0, t*t-n*S*S)**8 <= k**3*S**16)
                self.assertTrue(valid(y))
                self.assertFalse(valid(y+1))
        self.assertEqual(lower.growing(3584**2+3584, 3584),
                         isqrt((3584**2+3584+8)*S*S))

    def test_large_deletion_boundary(self):
        # The last denominator is two. At this scale one more deletion
        # changes the printed side by exactly one unit in the last place.
        k = 3*10**24
        d = isqrt(isqrt(isqrt((k//2)**3)))
        self.assertLessEqual(8*d**8, k**3)
        self.assertLess(k**3, 8*(d+1)**8)
        n = (k+1)**2-d
        self.assertEqual(lower.lower(n)[0], k+1)
        self.assertEqual(lower.lower(n-1)[0], k+1-F(1, bound.SCALE))

    def test_three_terms(self):
        S = bound.SCALE
        with self.assertRaises(ValueError):
            lower.simple(35)
        # Check both sides of every transition between the radicals and
        # the cap. A proposed side passes precisely when all three do.
        for k in (6, 7, 21, 88, 120, 170, 610, 1024, 10**30):
            cross = (80*k-295)//64  # r = 5/8
            for m in (0, 1, k, cross, cross+1, 2*k-5, 2*k-4, 2*k-3, 2*k):
                n = k*k+m
                y = lower.simple(n)*S
                self.assertEqual(y.denominator, 1)
                def valid(z):
                    return (z <= (k+1)*S and z*z <= (n+5)*S*S and
                            (z-4*S)**2 <= (n-8*k+16)*S*S)
                self.assertTrue(valid(y))
                self.assertFalse(valid(y+1))
        self.assertEqual(lower.simple(36), 6)
        self.assertEqual(lower.simple(59), 8)
        self.assertEqual(bound.decimal(lower.simple(442)), "21.0293863659")
        self.assertEqual(bound.decimal(lower.simple(1040)), "32.2842712474")

    def test_examples(self):
        for n, value, source in [
            (101, "10.3501207722", "de Winter T-454"),
            (28901, "170.0030120208", "three-term"),
            (1040, "32.3482375386", "iterated"),
            (390937, "625.2535485704", "five-unit"),
            (391250, "625.5041312012", "iterated"),
            (1049600, "1024.5023187322", "growing"),
            (12848640, "3584.5010810432", "growing"),
        ]:
            y, method = lower.lower(n)
            self.assertEqual(bound.decimal(y), value)
            self.assertTrue(method.startswith(source))
        for n in (0, 1, 16, 10**40):
            self.assertEqual(lower.lower(n)[0]**2, n)
        with self.assertRaises(ValueError):
            lower.lower(-1)

    def test_deletions(self):
        for n in (12, 30, 43, 248):
            self.assertIn("reported", lower.lower(n)[1])
        self.assertGreater(five.SIGMA, F("7.033"))
        self.assertIsNone(lower.grid_reason(31, 9))
        self.assertEqual(lower.lower(1015)[0], 32)
        self.assertIn("de Winter", lower.lower(1000**2-10)[1])
        for d, D in [(10, 23), (101, 19)]:
            K = 1
            while (2*K)**3 < D**3*d**8:
                K *= 2
            self.assertIsNone(lower.grid_reason(K//2, d))
            self.assertEqual(lower.lower(K*K-d)[0], K)


if __name__ == "__main__":
    unittest.main()
