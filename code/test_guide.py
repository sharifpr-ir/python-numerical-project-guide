"""Run with: python -m unittest -v   (inside the code folder)"""
import math
import unittest

import heat
import mesh
import ode


class Ode(unittest.TestCase):
    def test_orders(self):
        value = ode.exact(600.0)
        self.assertAlmostEqual(ode.orders(ode.euler_step, ode.cooling_rate, value, ode.T_START, 600.0)[-1], 1, delta=0.1)
        self.assertAlmostEqual(ode.orders(ode.rk4_step, ode.cooling_rate, value, ode.T_START, 600.0)[-1], 4, delta=0.2)

    def test_order_when_time_appears(self):
        order = ode.orders(ode.rk4_step, lambda t, y: -2 * t * y, math.exp(-4), 1.0, 2.0)[-1]
        self.assertAlmostEqual(order, 4, delta=0.2)


class Heat(unittest.TestCase):
    def test_explicit_close_to_exact(self):
        centre = heat.explicit(20, 0.2, 100)[10]
        self.assertAlmostEqual(centre, heat.exact_centre(20.0), delta=0.3)

    def test_explicit_unstable_above_half(self):
        self.assertGreater(heat.explicit(20, 20 / 85, 85)[10], 1000)

    def test_implicit_stays_bounded(self):
        temperature = heat.implicit(20, 2.0, 10)
        self.assertTrue(temperature.max() <= heat.T_START and temperature.min() >= heat.T_SIDE)


class Mesh(unittest.TestCase):
    def test_orders(self):
        for row, expected in (("central", 2.0), ("one-sided", 1.1)):
            order, _, gci = mesh.grid_study(*[mesh.fin_tip(n, row) for n in (80, 40, 20)])
            self.assertAlmostEqual(order, expected, delta=0.05)
            true_error = 100 * abs(mesh.fin_tip(80, row) - mesh.EXACT_TIP) / mesh.fin_tip(80, row)
            self.assertGreater(gci, true_error)


if __name__ == "__main__":
    unittest.main()
