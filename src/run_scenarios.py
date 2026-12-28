"""Reproduce the illustrative scenarios in the paper."""
from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.solve_dispatch import DEFAULT_INPUT, solve_dispatch


def main():
    data = pd.read_csv(DEFAULT_INPUT)
    no_renewables = data.copy()
    no_renewables["renewable_kwh"] = 0
    scenarios = [
        ("Baseline", data, {}),
        ("50 kg storage", data, {"storage_capacity_kg": 50, "initial_storage_kg": 50}),
        ("No renewables", no_renewables, {}),
    ]
    for name, inputs, options in scenarios:
        out, cost = solve_dispatch(inputs, **options)
        print(f"{name}: EUR {cost:.2f}; grid {out.grid_kwh.sum():.0f} kWh; "
              f"renewable used {out.renewable_used_kwh.sum():.0f} kWh; "
              f"curtailed {out.curtailed_renewable_kwh.sum():.0f} kWh")
    # This case is intentionally infeasible: hourly peak demand is above capacity.
    peak = (data.rail_demand_kg + data.bus_demand_kg).max()
    if peak <= 30:
        raise ValueError("The zero-storage infeasibility explanation no longer applies")
    try:
        solve_dispatch(data, storage_capacity_kg=0, initial_storage_kg=0)
    except RuntimeError as exc:
        print(f"Zero storage: infeasible (peak {peak:g} kg > 30 kg/h). {exc}")
    else:
        raise AssertionError("Zero-storage case unexpectedly feasible")


if __name__ == "__main__":
    main()
