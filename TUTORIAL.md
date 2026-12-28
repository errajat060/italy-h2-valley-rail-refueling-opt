# Hydrogen Valley: a hands-on tutorial

This tutorial uses **synthetic data** to explore hourly hydrogen production,
storage, and refueling for rail and buses. It is not a validated Italian case,
engineering design, or investment recommendation. The [paper](paper/paper.md)
is a draft; no DOI has been assigned.

**Citing this work:** Kumar, Rajat. *Illustrative Hydrogen Valley Rail and Bus
Refueling Dispatch*. [Source repository](https://github.com/errajat060/italy-h2-valley-rail-refueling-opt/tree/errajat060-hydrogen-valley-paper).
ORCID supplied: [0009-0009-8115-8099](https://orcid.org/0009-0009-8115-8099).
Authorship should be confirmed before submission. The paper's
[reference list](paper/paper.md#references) identifies its external sources.

**New here?** Start with section 1: no installation or coding is needed. Then
try the notebook or follow sections 2–5 to run and change the model yourself.

The basic question is: **when should a hydrogen producer use electricity to
make hydrogen and when should it use stored hydrogen to meet demand?** The
model chooses an hourly plan that minimizes the included operating costs.

Useful terms: *dispatch* is that hourly plan; *demand* is the hydrogen needed;
*storage* is hydrogen kept for later; *kWh* measures electricity, and *kg*
measures hydrogen.

## 1. Start without installing

Open the [interactive notebook on Binder](https://mybinder.org/v2/gh/errajat060/italy-h2-valley-rail-refueling-opt/errajat060-hydrogen-valley-paper?urlpath=lab%2Ftree%2Findex.ipynb).
In JupyterLab, choose **Run → Run All Cells**. Binder sessions are temporary;
download any files you want to keep. Availability and startup time depend on
the public Binder service.

For a quick visual tour, open the [interactive project page](https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/):
select **Play** or move the hour slider, then compare the five cases below it.
Try this: find an hour when production is different from demand. The difference
changes the end-of-hour storage level.

## 2. Set up locally

These commands use a macOS/Linux shell. On Windows, activate the environment
with `.venv\Scripts\activate` instead of `source .venv/bin/activate`.
Python 3.11 is used on Binder.

```sh
git clone --branch errajat060-hydrogen-valley-paper https://github.com/errajat060/italy-h2-valley-rail-refueling-opt.git
cd italy-h2-valley-rail-refueling-opt
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run subsequent commands from the repository root with the environment active.
The branch name in the clone command must be updated if the project moves.

## 3. Run the baseline

```sh
python src/solve_dispatch.py
```

For the supplied input, the solver reports an illustrative operating cost of
EUR 770.70 and 349 kg of hydrogen demand served. It writes:

- `outputs/dispatch.csv`: hourly input and dispatch results.
- `outputs/dispatch.png`: static Matplotlib chart.
- `outputs/dispatch.html`: interactive Plotly chart; open it in a browser.

The solver uses SciPy/HiGHS. It meets all demand, uses a 30 kg/h production
limit and returns storage to its initial level at the end of the day. Costs
exclude capital, compression, transport, and other expenses.

## 4. Explore the results in Python

Start `python` from the repository root and enter:

```python
import pandas as pd
from src.solve_dispatch import DEFAULT_INPUT, solve_dispatch

data = pd.read_csv(DEFAULT_INPUT)
dispatch, cost = solve_dispatch(data)
print(f"Operating cost: EUR {cost:.2f}")
print(dispatch[["hour", "demand_kg", "production_kg", "storage_kg"]].head())
print(f"Grid electricity: {dispatch['grid_kwh'].sum():.0f} kWh")
```

`storage_kg` is inventory at the **end** of each one-hour interval. Electricity
is in kWh per interval, while demand and production are kg per interval.

## 5. Compare alternatives

Still in Python, use the same `data` and `solve_dispatch`:

```python
small_store, small_cost = solve_dispatch(
    data, storage_capacity_kg=50, initial_storage_kg=50
)
print(f"50 kg storage: EUR {small_cost:.2f}")

no_renewables = data.copy()
no_renewables["renewable_kwh"] = 0
no_solar, no_solar_cost = solve_dispatch(no_renewables)
print(f"No renewable supply: EUR {no_solar_cost:.2f}")

expensive_grid = data.copy()
expensive_grid["grid_price_eur_per_kwh"] *= 1.5
_, expensive_cost = solve_dispatch(expensive_grid)
print(f"Grid prices +50%: EUR {expensive_cost:.2f}")
```

The reduced-storage case also changes initial and final inventory from 100 kg
to 50 kg, so it is not an isolated change in capacity. Expected costs are
EUR 1,332.70, EUR 2,288.70 and EUR 1,103.70 respectively for this synthetic
input. Exit Python with `exit()`.

**Explore:** Which case uses more grid electricity? Compare
`small_store["grid_kwh"].sum()` with `no_solar["grid_kwh"].sum()`. What
happens to costs when grid prices rise? These are model outputs, not forecasts.

To run the bundled scenario script from the shell:

```sh
python src/run_scenarios.py
```

Its zero-storage case is **intentionally infeasible**: peak hourly demand is
35 kg but production is limited to 30 kg/h. That message is an expected
scenario result, not a successful dispatch.

## 6. Try your own data

Make a copy of `data/illustrative_day.csv` and edit the copy. The required
columns are `hour`, `rail_demand_kg`, `bus_demand_kg`, `renewable_kwh`, and
`grid_price_eur_per_kwh`. Hours must be consecutive one-hour intervals; demand,
renewable supply and grid prices must be finite and nonnegative. Values remain
illustrative unless you independently verify their sources and applicability.

```sh
python src/solve_dispatch.py --input path/to/your-data.csv --output outputs/my-case
python src/solve_dispatch.py --help
```

The command reports invalid inputs or an infeasible model rather than silently
producing a result. Check the input data and model capacity if it fails.

## 7. Build the website and check the code

```sh
python src/build_site.py
python -m http.server 8000 --directory public
```

Open `http://localhost:8000` and stop the server with Ctrl+C. In another
terminal from the repository root, run:

```sh
python -m unittest discover -s tests -v
```

## 8. Optional GAMS and MATLAB

These tools are **proprietary**, optional, and require appropriate installations
and licenses. The GAMS example uses its own synthetic constant inputs, not the
Python CSV, so its objective is not the Python baseline:

```sh
gams models/dispatch.gms --mode=lp
gams models/dispatch.gms --mode=milp
```

The MATLAB formulation reads the Python CSV and requires MATLAB Optimization
Toolbox:

```sh
matlab -batch "run('models/dispatch.m')"
```

See the [README](README.md) for what was actually verified, licensing
limitations, and the model's assumptions. Simulink and Simscape are not used
by this tutorial. Original repository material is available under the
[MIT license](LICENSE); separately licensed dependencies retain their own terms.
