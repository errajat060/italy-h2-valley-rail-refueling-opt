"""Illustrative hourly hydrogen dispatch LP; inputs and outputs are not field data."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "illustrative_day.csv"
DEFAULT_OUTPUT = ROOT / "outputs"
REQUIRED = (
    "hour", "rail_demand_kg", "bus_demand_kg",
    "renewable_kwh", "grid_price_eur_per_kwh",
)


def solve_dispatch(
    data: pd.DataFrame,
    *,
    specific_energy_kwh_per_kg: float = 50.0,
    production_capacity_kg: float = 30.0,
    storage_capacity_kg: float = 150.0,
    initial_storage_kg: float = 100.0,
    production_cost_eur_per_kg: float = 0.30,
) -> tuple[pd.DataFrame, float]:
    """Solve hourly energy and hydrogen balances with cyclic end storage.

    Electricity is in kWh per one-hour interval; production and demand are kg
    per interval. Specific electricity is an input, not an LHV/HHV efficiency.
    """
    missing = set(REQUIRED) - set(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    if data.empty:
        raise ValueError("At least one hourly interval is required")
    values = data.loc[:, REQUIRED].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(values.to_numpy(dtype=float)).all():
        raise ValueError("Input values must be finite")
    if (values.iloc[:, 1:] < 0).any().any():
        raise ValueError("Demand, renewable supply and grid prices must be nonnegative")
    hours = values["hour"].to_numpy()
    if not np.array_equal(hours, np.arange(hours[0], hours[0] + len(hours))):
        raise ValueError("Hours must be consecutive, increasing one-hour intervals")
    parameters = np.array([
        specific_energy_kwh_per_kg, production_capacity_kg, storage_capacity_kg,
        initial_storage_kg, production_cost_eur_per_kg,
    ], dtype=float)
    if not np.isfinite(parameters).all() or specific_energy_kwh_per_kg <= 0:
        raise ValueError("Parameters must be finite and specific energy positive")
    if min(parameters[1:]) < 0 or initial_storage_kg > storage_capacity_kg:
        raise ValueError("Capacities and costs must be nonnegative and initial storage within capacity")

    n = len(values)
    # Variable blocks: production_kg, grid_kwh, renewable_used_kwh, storage_kg.
    objective = np.concatenate((
        np.full(n, production_cost_eur_per_kg),
        values["grid_price_eur_per_kwh"].to_numpy(), np.zeros(2 * n),
    ))
    a_eq = np.zeros((2 * n + 1, 4 * n))
    b_eq = np.zeros(2 * n + 1)
    demand = (values["rail_demand_kg"] + values["bus_demand_kg"]).to_numpy()
    for t in range(n):
        a_eq[t, t] = -specific_energy_kwh_per_kg
        a_eq[t, n + t] = 1
        a_eq[t, 2 * n + t] = 1
        a_eq[n + t, t] = -1
        a_eq[n + t, 3 * n + t] = 1
        if t:
            a_eq[n + t, 3 * n + t - 1] = -1
            b_eq[n + t] = -demand[t]
        else:
            b_eq[n + t] = initial_storage_kg - demand[t]
    a_eq[-1, -1] = 1
    b_eq[-1] = initial_storage_kg
    bounds = (
        [(0, production_capacity_kg)] * n
        + [(0, None)] * n
        + [(0, float(x)) for x in values["renewable_kwh"]]
        + [(0, storage_capacity_kg)] * n
    )
    result = linprog(objective, A_eq=a_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not result.success:
        raise RuntimeError(f"Dispatch optimization failed: {result.message}")
    out = values.copy()
    for index, name in enumerate(("production_kg", "grid_kwh", "renewable_used_kwh", "storage_kg")):
        out[name] = result.x[index * n:(index + 1) * n]
    out["demand_kg"] = demand
    out["curtailed_renewable_kwh"] = out["renewable_kwh"] - out["renewable_used_kwh"]
    out["interval_cost_eur"] = (
        out["grid_kwh"] * out["grid_price_eur_per_kwh"]
        + production_cost_eur_per_kg * out["production_kg"]
    )
    return out, float(result.fun)


def export_results(out: pd.DataFrame, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    out.to_csv(destination / "dispatch.csv", index=False, float_format="%.8f")
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True, constrained_layout=True)
    axes[0].bar(out["hour"], out["demand_kg"], label="Rail + bus demand", alpha=0.6)
    axes[0].plot(out["hour"], out["production_kg"], label="Production", marker=".")
    axes[0].plot(out["hour"], out["storage_kg"], label="End-of-hour storage")
    axes[0].set_ylabel("Hydrogen (kg)")
    axes[0].legend()
    axes[1].plot(out["hour"], out["grid_kwh"], label="Grid")
    axes[1].plot(out["hour"], out["renewable_used_kwh"], label="Renewable used")
    axes[1].set(xlabel="Hour", ylabel="Electricity (kWh per hour)")
    axes[1].legend()
    fig.savefig(destination / "dispatch.png", dpi=160)
    plt.close(fig)
    interactive = go.Figure()
    for column, label in (
        ("demand_kg", "Demand (kg)"), ("production_kg", "Production (kg)"),
        ("storage_kg", "Storage (kg)"),
    ):
        interactive.add_scatter(x=out["hour"], y=out[column], name=label, mode="lines+markers")
    interactive.update_layout(title="Illustrative hydrogen dispatch", xaxis_title="Hour",
                              yaxis_title="Hydrogen (kg)", template="plotly_white")
    interactive.write_html(destination / "dispatch.html", include_plotlyjs=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    out, cost = solve_dispatch(pd.read_csv(args.input))
    export_results(out, args.output)
    print(f"Optimal illustrative operating cost: EUR {cost:.2f}")
    print(f"Hydrogen served: {out['demand_kg'].sum():.2f} kg; "
          f"grid: {out['grid_kwh'].sum():.2f} kWh; "
          f"renewable used: {out['renewable_used_kwh'].sum():.2f} kWh")
    print(f"Results written to {args.output}")


if __name__ == "__main__":
    main()
