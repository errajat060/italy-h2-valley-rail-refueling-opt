"""Generate a self-contained, animated page from the illustrative dispatch model."""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import sys

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.solve_dispatch import DEFAULT_INPUT, solve_dispatch

REPOSITORY = "https://github.com/errajat060/italy-h2-valley-rail-refueling-opt"
BRANCH = "errajat060-hydrogen-valley-paper"


def build_site(destination: Path) -> None:
    data = pd.read_csv(DEFAULT_INPUT)
    baseline, base_cost = solve_dispatch(data)
    reduced, reduced_cost = solve_dispatch(data, storage_capacity_kg=50, initial_storage_kg=50)
    no_renewables = data.copy()
    no_renewables["renewable_kwh"] = 0
    no_renewables_result, no_renewables_cost = solve_dispatch(no_renewables)
    expensive = data.copy()
    expensive["grid_price_eur_per_kwh"] *= 1.5
    expensive_result, expensive_cost = solve_dispatch(expensive)
    try:
        solve_dispatch(data, storage_capacity_kg=0, initial_storage_kg=0)
    except RuntimeError as exc:
        if "infeasible" not in str(exc).lower():
            raise
    else:
        raise RuntimeError("The zero-storage scenario unexpectedly became feasible")

    scenarios = [
        ("Baseline", baseline, base_cost),
        ("50 kg storage; initial/final 50 kg", reduced, reduced_cost),
        ("No renewable supply", no_renewables_result, no_renewables_cost),
        ("Grid prices 50% higher", expensive_result, expensive_cost),
    ]
    rows = "".join(
        f"<tr><th scope='row'>{escape(name)}</th><td>€{cost:,.2f}</td>"
        f"<td>{result['grid_kwh'].sum():,.0f}</td></tr>"
        for name, result, cost in scenarios
    )
    rows += "<tr><th scope='row'>Zero storage</th><td>Infeasible</td><td>—</td></tr>"

    labels = ["Demand", "Production", "End-of-hour storage"]
    colors = ["#5e60ce", "#12836a", "#e69032"]
    frame_data = [
        go.Frame(
            name=str(int(row.hour)),
            data=[go.Bar(x=labels, y=[row.demand_kg, row.production_kg, row.storage_kg],
                         marker_color=colors)],
            layout=go.Layout(title_text=f"Baseline dispatch: hour {int(row.hour):02d}"),
        )
        for row in baseline.itertuples()
    ]
    figure = go.Figure(data=frame_data[0].data, frames=frame_data)
    figure.update_layout(
        title="Baseline dispatch: hour 00", yaxis_title="Hydrogen (kg)",
        yaxis={"range": [0, 165]}, template="plotly_white", height=470,
        margin={"l": 60, "r": 30, "t": 70, "b": 70},
        updatemenus=[{"type": "buttons", "direction": "left", "x": 0, "y": -0.22,
                      "buttons": [
                          {"label": "Play", "method": "animate",
                           "args": [None, {"frame": {"duration": 650, "redraw": True},
                                           "transition": {"duration": 0}, "fromcurrent": True}]},
                          {"label": "Pause", "method": "animate",
                           "args": [[None], {"frame": {"duration": 0, "redraw": False},
                                             "mode": "immediate"}]},
                      ]}],
        sliders=[{"active": 0, "currentvalue": {"prefix": "Hour "}, "y": -0.07,
                  "steps": [{"label": str(i), "method": "animate",
                             "args": [[str(i)], {"mode": "immediate",
                                                 "frame": {"duration": 0, "redraw": True},
                                                 "transition": {"duration": 0}}]}
                            for i in range(len(frame_data))]}],
    )
    chart = pio.to_html(figure, include_plotlyjs=True, full_html=False,
                        auto_play=False, config={"displaylogo": False, "responsive": True})
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hydrogen Valley | Illustrative dispatch</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#edf3f2;color:#162c31;font:16px/1.6 system-ui,sans-serif}}
main{{max-width:1120px;margin:auto;padding:1.5rem 1.2rem 5rem}} header,section{{border-radius:22px;
padding:clamp(1.4rem,4vw,3rem);margin-bottom:1.2rem}} header{{color:#fff;overflow:hidden;
background:radial-gradient(circle at 90% 15%,#258a75 0%,transparent 34%),linear-gradient(125deg,#061e2b,#0d4745);
box-shadow:0 24px 60px #123e402b}} section{{background:#fff;box-shadow:0 12px 40px #133c3b0d}}
h1{{font-size:clamp(2.7rem,6.6vw,5.4rem);letter-spacing:-.055em;line-height:1.02;max-width:800px;margin:1.3rem 0}}
h2{{font-size:clamp(1.5rem,3vw,2.1rem);letter-spacing:-.03em;line-height:1.2;margin:.2rem 0 1rem}}
p{{max-width:72ch}} a{{color:#08725f}} header a{{color:#c7ffee}} .eyebrow{{font-size:.76rem;
font-weight:750;color:#9be7ca;text-transform:uppercase;letter-spacing:.17em}}
.intro{{font-size:1.2rem;color:#d4ede8}} .notice{{border-left:3px solid #ffcc78;padding-left:1rem;color:#e3f0ed}}
.links{{display:flex;flex-wrap:wrap;gap:.8rem;margin-top:1.8rem}} .links a{{text-decoration:none;
border:1px solid #a6e9d777;border-radius:99px;padding:.65rem 1rem;font-weight:650}}
.links a:first-child{{background:#b4f1d8;color:#063a32;border-color:#b4f1d8}}
.metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin:1.6rem 0}}
.metric{{padding:1.2rem;border:1px solid #dcebe7;border-radius:14px;background:#f7fbf9}}
.metric strong{{display:block;font-size:clamp(1.4rem,3vw,2rem);line-height:1.2;color:#08725f;letter-spacing:-.04em}}
.metric span{{font-size:.85rem;color:#526c69}} .table-wrap{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;min-width:500px}} th,td{{text-align:left;padding:.85rem .6rem;border-bottom:1px solid #dbe8e3}}
thead{{font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;color:#526c69}}
@media(max-width:650px){{main{{padding:.7rem}} .metrics{{grid-template-columns:1fr}} .metric{{padding:.9rem}}}}
</style></head><body><main>
<header><div class="eyebrow">Open modeling · rail + bus</div>
<h1>Hydrogen Valley, hour by hour</h1>
<p class="intro">Explore an illustrative optimization of hydrogen production, storage, and refueling.</p>
<p class="notice"><strong>Synthetic example:</strong> not measured Italian data, an investment recommendation,
or an empirically validated design.</p>
<nav class="links" aria-label="Project links"><a href="{REPOSITORY}/tree/{BRANCH}">Explore the source ↗</a>
<a href="{REPOSITORY}/blob/{BRANCH}/paper/paper.md">Read the draft paper ↗</a>
<a href="https://mybinder.org/v2/gh/errajat060/italy-h2-valley-rail-refueling-opt/{BRANCH}?urlpath=lab%2Ftree%2Findex.ipynb">Launch Binder ↗</a></nav>
</header>
<section><h2>One illustrative day</h2><div class="metrics">
<div class="metric"><strong>{baseline['demand_kg'].sum():.0f} kg</strong><span>hydrogen demand served</span></div>
<div class="metric"><strong>€{base_cost:,.2f}</strong><span>modeled operating cost</span></div>
<div class="metric"><strong>{baseline['renewable_used_kwh'].sum():,.0f} kWh</strong><span>renewable electricity used</span></div>
</div>
<p>Use Play or the hour slider to explore baseline demand, production, and end-of-hour storage.</p>{chart}</section>
<section><h2>Five model cases</h2><p>Costs exclude capital, compression, transport, and other expenses.
The reduced-storage case also changes initial and final inventory. These are not market estimates.</p>
<div class="table-wrap"><table><thead><tr><th>Case</th><th>Operating cost / day</th><th>Grid kWh / day</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p>Zero storage is infeasible because peak hourly demand exceeds production capacity.</p></section>
<section><h2>Tools and methods</h2><p>Python, NumPy, pandas, SciPy/HiGHS, Matplotlib, Plotly,
Jupyter and Binder support the open workflow. GAMS and MATLAB are optional proprietary tools;
the MATLAB Optimization Toolbox was unavailable during verification. The Simulink and Simscape
products were not installed or used. See the repository for detailed validation limits.</p>
<p>Original repository material is available under the <a href="{REPOSITORY}/blob/{BRANCH}/LICENSE">MIT license</a>.
No DOI has been assigned.</p></section>
</main></body></html>"""
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "index.html").write_text(page, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("public"))
    args = parser.parse_args()
    build_site(args.output)
    print(f"Built {args.output / 'index.html'}")


if __name__ == "__main__":
    main()
