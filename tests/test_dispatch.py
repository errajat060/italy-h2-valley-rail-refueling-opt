import unittest

import numpy as np
import pandas as pd

from src.solve_dispatch import DEFAULT_INPUT, solve_dispatch


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.read_csv(DEFAULT_INPUT)

    def test_balances_limits_and_cost(self):
        out, cost = solve_dispatch(self.data)
        np.testing.assert_allclose(out.grid_kwh + out.renewable_used_kwh,
                                   50 * out.production_kg, atol=1e-7)
        previous = np.r_[100, out.storage_kg.to_numpy()[:-1]]
        np.testing.assert_allclose(out.storage_kg, previous + out.production_kg - out.demand_kg, atol=1e-7)
        self.assertAlmostEqual(out.storage_kg.iloc[-1], 100)
        self.assertAlmostEqual(out.production_kg.sum(), out.demand_kg.sum())
        self.assertTrue((out.production_kg <= 30 + 1e-7).all())
        self.assertTrue((out.storage_kg <= 150 + 1e-7).all())
        self.assertTrue((out.renewable_used_kwh <= out.renewable_kwh + 1e-7).all())
        self.assertAlmostEqual(cost, out.interval_cost_eur.sum())

    def test_price_arbitrage(self):
        data = pd.DataFrame({"hour": [0, 1], "rail_demand_kg": [0, 10],
                             "bus_demand_kg": [0, 0], "renewable_kwh": [0, 0],
                             "grid_price_eur_per_kwh": [0.1, 0.5]})
        out, cost = solve_dispatch(data, initial_storage_kg=0)
        self.assertAlmostEqual(out.production_kg.iloc[0], 10)
        self.assertAlmostEqual(cost, 53)

    def test_infeasible_and_invalid_input(self):
        with self.assertRaisesRegex(RuntimeError, "optimization failed"):
            solve_dispatch(self.data, production_capacity_kg=0)
        self.data.loc[0, "renewable_kwh"] = -1
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            solve_dispatch(self.data)


if __name__ == "__main__":
    unittest.main()
