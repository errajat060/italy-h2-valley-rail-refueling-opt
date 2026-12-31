"""Generate a self-contained, animated page from the illustrative dispatch model."""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import sys

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.offline import get_plotlyjs

try:
    from src import translate
except ImportError:  # started as python src/build_site.py
    import translate

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.solve_dispatch import DEFAULT_INPUT, solve_dispatch

REPOSITORY = "https://github.com/errajat060/italy-h2-valley-rail-refueling-opt"
BRANCH = "main"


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
    colors = ["#5965dc", "#008d79", "#df9348"]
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
        yaxis={"range": [0, 165], "gridcolor": "#e9eeeb", "zeroline": False},
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font={"family": "system-ui, sans-serif", "color": "#213a38"},
        template="plotly_white", height=470,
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
    chart = pio.to_html(figure, include_plotlyjs="directory", full_html=False,
                        auto_play=False, config={"displaylogo": False, "responsive": True})
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hydrogen Valley | Illustrative dispatch</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='32' cy='32' r='32' fill='%230a3b36'/%3E%3Ctext x='32' y='42' text-anchor='middle' font-size='30' font-family='sans-serif' fill='%23d8f78a'%3EH%3C/text%3E%3C/svg%3E">
<meta name="description" content="Explore an illustrative hydrogen production, storage and refueling model."><link rel="canonical" href="https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/"><meta property="og:type" content="article"><meta property="og:title" content="Hydrogen Valley | Illustrative dispatch"><meta property="og:description" content="Explore an illustrative hydrogen production, storage and refueling model."><meta property="og:url" content="https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/"><meta property="og:image" content="https://errajat060.github.io/energy-modelling-projects/preview.png"><meta name="twitter:card" content="summary_large_image">
<style>
:root{{--ink:#102d2b;--muted:#54706c;--green:#006f5c;--line:#dce7e1;--lime:#d8f78a}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth;scroll-padding-top:1rem}}
body{{margin:0;background:#f2f5ef;color:var(--ink);font:16px/1.6 system-ui,-apple-system,sans-serif}}
a{{color:var(--green)}} a:focus-visible,button:focus-visible{{outline:3px solid #dba03c;outline-offset:4px}}
main{{max-width:1320px;margin:auto;padding:1rem 1rem 0}} .hero{{position:relative;overflow:hidden;
border-radius:24px;color:#fff;background:radial-gradient(ellipse at 86% 30%,#176e5d 0%,transparent 42%),
linear-gradient(120deg,#071d25,#0a3b36);box-shadow:0 24px 65px #103d3229}}
.hero::after{{content:"";position:absolute;inset:0;pointer-events:none;opacity:.16;
background-image:linear-gradient(#c9f4e0 1px,transparent 1px),linear-gradient(90deg,#c9f4e0 1px,transparent 1px);
background-size:70px 70px;mask-image:linear-gradient(100deg,transparent 35%,#000)}}
.topbar,.hero-content{{position:relative;z-index:1}} .topbar{{display:flex;justify-content:space-between;
align-items:center;gap:1rem;padding:1.5rem clamp(1.5rem,5vw,4rem);border-bottom:1px solid #ffffff24}}
.brand{{display:flex;align-items:center;gap:.7rem;font-weight:750;letter-spacing:-.03em}}
.brand-mark{{display:grid;place-items:center;width:2.25rem;height:2.25rem;border:1px solid #b5ebd477;
border-radius:50%;font-size:.75rem;color:var(--lime)}} .topnav{{display:flex;gap:1.3rem;flex-wrap:wrap}}
.topnav a{{font-size:.82rem;color:#e0f1e9;text-decoration:none}} .topnav a:hover{{color:var(--lime)}}
.hero-content{{padding:clamp(4rem,9vw,8rem) clamp(1.5rem,5vw,4rem) clamp(3rem,7vw,5.5rem)}}
.eyebrow,.section-label{{font-size:.72rem;font-weight:750;text-transform:uppercase;letter-spacing:.16em}}
.eyebrow{{color:var(--lime)}} .eyebrow::before{{content:"";display:inline-block;width:.5rem;height:.5rem;
background:var(--lime);border-radius:50%;margin-right:.65rem;box-shadow:0 0 16px #d8f78a}}
h1{{font-size:clamp(3rem,7.8vw,7.2rem);letter-spacing:-.055em;line-height:.98;max-width:900px;margin:1.7rem 0}}
h1 span{{color:var(--lime)}} h2{{font-size:clamp(2rem,4vw,3.2rem);letter-spacing:-.055em;line-height:1.08;margin:.6rem 0 1rem}}
p{{max-width:72ch}} .intro{{font-size:clamp(1.05rem,2vw,1.3rem);color:#d5eae1;max-width:42rem}}
.notice{{border-left:2px solid #d8f78a;padding-left:1rem;color:#d6e8df;font-size:.88rem;max-width:48rem;margin-top:2rem}}
.links{{display:flex;flex-wrap:wrap;gap:.7rem;margin-top:2rem}} .links a{{text-decoration:none;
border:1px solid #b9d8c577;border-radius:99px;padding:.8rem 1.2rem;font-size:.88rem;font-weight:700;color:#fff}}
.links a:first-child{{background:var(--lime);color:#12362c;border-color:var(--lime)}} .links a:hover{{transform:translateY(-2px)}}
.hero-foot{{display:flex;gap:1rem;align-items:center;color:#c2d8ca;font-size:.72rem;letter-spacing:.13em;
text-transform:uppercase;margin-top:3rem}} .hero-foot::before{{content:"";width:2.5rem;height:1px;background:#b9d8c5}}
.status-list{{display:flex;flex-wrap:wrap;gap:.55rem;margin-top:1.6rem}} .status-list a,.status-list span{{
display:inline-flex;align-items:center;gap:.45rem;padding:.4rem .7rem;border:1px solid #b9d8c55c;
border-radius:99px;color:#e0f1e9;font-size:.72rem;font-weight:650;text-decoration:none}}
.status-list a:hover{{border-color:var(--lime);color:var(--lime)}} .status-list strong{{color:var(--lime)}}
.content{{padding:clamp(3rem,7vw,6rem) clamp(.4rem,3vw,2rem)}} .section-label{{color:var(--green)}}
.section-heading{{display:flex;justify-content:space-between;align-items:end;gap:2rem;margin-bottom:2rem}}
.section-heading p{{color:var(--muted);max-width:30rem;margin:0}} .metrics{{display:grid;grid-template-columns:repeat(3,1fr);
gap:1rem;margin-bottom:1.2rem}} .metric{{padding:1.5rem;background:#fff;border:1px solid var(--line);border-radius:18px}}
.metric .metric-label{{display:block;color:var(--muted);font-size:.78rem;margin-bottom:1.4rem}}
.metric strong{{display:block;font-size:clamp(1.7rem,3vw,2.5rem);line-height:1.15;letter-spacing:-.06em}}
.metric small{{display:block;color:var(--green);font-size:.75rem;margin-top:.7rem}}
.panel{{background:#fff;border:1px solid var(--line);border-radius:22px;padding:clamp(1.3rem,3vw,2.5rem);
box-shadow:0 18px 45px #163a3010}} .chart-heading{{display:flex;justify-content:space-between;align-items:start;
gap:1rem;flex-wrap:wrap}} .chart-heading h3{{font-size:1.2rem;letter-spacing:-.03em;margin:0}}
.chart-heading p{{font-size:.87rem;color:var(--muted);margin:.35rem 0}} .pill{{background:#e8f4e1;color:#35623c;
border-radius:99px;padding:.35rem .7rem;font-size:.7rem;font-weight:750;white-space:nowrap}}
.plotly-graph-div{{max-width:100%}} .cases{{margin-top:5rem}} .table-wrap{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;min-width:520px}} th,td{{text-align:left;padding:1.1rem .7rem;
border-bottom:1px solid var(--line)}} tbody th{{font-weight:650}} tbody tr:last-child th,tbody tr:last-child td{{border-bottom:0}}
thead{{font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted)}}
.note{{color:var(--muted);font-size:.87rem;margin:1.3rem 0 0}} .methods{{margin-top:5rem;padding:clamp(2rem,5vw,4rem);
border-radius:22px;background:#dfece4;display:grid;grid-template-columns:1fr 1.2fr;gap:2rem}}
.methods p{{color:#3b5b54;margin:.4rem 0 1rem}} footer{{display:flex;justify-content:space-between;flex-wrap:wrap;
gap:.7rem;padding:1.5rem 0 2.5rem;border-top:1px solid var(--line);color:var(--muted);font-size:.8rem}}
@media(max-width:700px){{main{{padding:.5rem .5rem 0}} .topbar{{align-items:flex-start}} .topnav{{gap:.7rem}}
.section-heading{{display:block}} .section-heading p{{margin-top:1rem}} .metrics{{grid-template-columns:1fr}}
.metric .metric-label{{margin-bottom:.55rem}} .methods{{grid-template-columns:1fr}} .cases,.methods{{margin-top:3rem}}}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}} .links a:hover{{transform:none}}}}
</style></head><body><main>
<header class="hero"><div class="topbar"><div class="brand"><span class="brand-mark">H₂</span> Hydrogen Valley</div>
<nav class="topnav" aria-label="Page navigation"><a href="#dispatch">Dispatch</a><a href="#scenarios">Scenarios</a>
<a href="#methods">Methods</a></nav></div>
<div class="hero-content"><div class="eyebrow">Open modeling · rail + bus</div>
<h1>Hydrogen Valley, <span>hour by hour.</span></h1>
<p class="intro">Explore an illustrative optimization of hydrogen production, storage, and refueling.</p>
<nav class="links" aria-label="Project links"><a href="#dispatch">Explore the model ↓</a>
<a href="{REPOSITORY}/blob/{BRANCH}/TUTORIAL.md">Open the tutorial ↗</a>
<a href="{REPOSITORY}/blob/{BRANCH}/paper/paper.md">Read the draft paper ↗</a>
<a href="{REPOSITORY}/tree/{BRANCH}">Explore the source ↗</a>
<a href="https://mybinder.org/v2/gh/errajat060/italy-h2-valley-rail-refueling-opt/{BRANCH}?urlpath=lab%2Ftree%2Findex.ipynb">Launch Binder ↗</a>
<a href="https://errajat060.github.io/energy-modelling-projects/">All projects and case studies ↗</a></nav>
<div class="status-list" aria-label="Project status">
<a href="{REPOSITORY}/actions/workflows/pages.yml"><strong>Page</strong> build check ↗</a>
<a href="{REPOSITORY}/tree/{BRANCH}/tests"><strong>Tests</strong> included ↗</a>
<a href="{REPOSITORY}/blob/{BRANCH}/CITATION.cff"><strong>Cite</strong> this project ↗</a>
<a href="{REPOSITORY}/blob/{BRANCH}/paper/paper.md"><strong>Paper</strong> draft ↗</a>
<span><strong>DOI</strong> not assigned</span>
<a href="https://orcid.org/0009-0009-8115-8099"><strong>ORCID</strong> 0009-0009-8115-8099 ↗</a>
</div>
<p class="notice"><strong>Synthetic example:</strong> not measured Italian data, an investment recommendation,
or an empirically validated design.</p><div class="hero-foot">A reproducible, illustrative study</div></div></header>
<div class="content"><section id="dispatch"><div class="section-heading"><div><div class="section-label">01 / The baseline</div>
<h2>One illustrative day</h2></div><p>A closer look at how production and stored hydrogen meet rail and bus demand across 24 hourly intervals.</p></div>
<div class="metrics">
<div class="metric"><span class="metric-label">Hydrogen demand served</span><strong>{baseline['demand_kg'].sum():.0f} kg</strong><small>Across rail and bus demand</small></div>
<div class="metric"><span class="metric-label">Modeled operating cost</span><strong>€{base_cost:,.2f}</strong><small>Illustrative day · excludes capital</small></div>
<div class="metric"><span class="metric-label">Renewable electricity used</span><strong>{baseline['renewable_used_kwh'].sum():,.0f} kWh</strong><small>Used for hydrogen production</small></div>
</div><div class="panel"><div class="chart-heading"><div><h3>Follow the flow</h3>
<p>Use Play or the hour slider to explore baseline demand, production, and end-of-hour storage.</p></div>
<span class="pill">Interactive · 24 hours</span></div>{chart}</div></section>
<section class="cases" id="scenarios"><div class="section-heading"><div><div class="section-label">02 / Compare the cases</div>
<h2>Five model cases</h2></div><p>Costs exclude capital, compression, transport, and other expenses.
The reduced-storage case also changes initial and final inventory. These are not market estimates.</p></div>
<div class="panel"><div class="table-wrap"><table><thead><tr><th>Case</th><th>Operating cost / day</th><th>Grid kWh / day</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="note">Zero storage is infeasible because peak hourly demand exceeds production capacity.</p></div></section>
<section class="methods" id="methods"><div><div class="section-label">03 / Open by design</div>
<h2>Tools and methods</h2><p>Transparent assumptions. Reproducible code. Room to explore.</p></div>
<div><p>Python, NumPy, pandas, SciPy/HiGHS, Matplotlib, Plotly, Jupyter and Binder support the open workflow.
GAMS and MATLAB are optional proprietary tools; the MATLAB Optimization Toolbox was unavailable during verification.
The Simulink and Simscape products were not installed or used. See the repository for detailed validation limits.</p>
<p>Author: Rajat Kumar. ORCID:
<a href="https://orcid.org/0009-0009-8115-8099">0009-0009-8115-8099</a>.
See the <a href="{REPOSITORY}/blob/{BRANCH}/paper/paper.md#references">paper references</a> and
<a href="{REPOSITORY}/blob/{BRANCH}/CITATION.cff">citation metadata</a>.</p>
<p>Original repository material is available under the <a href="{REPOSITORY}/blob/{BRANCH}/LICENSE">MIT license</a>.
No DOI has been assigned.</p></div></section></div>
<footer><span>Hydrogen Valley · illustrative research</span><a href="{REPOSITORY}/tree/{BRANCH}">View project on GitHub ↗</a></footer>
</main></body></html>"""
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")
    translate.write(page, "italy-h2-valley-rail-refueling-opt", destination)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("public"))
    args = parser.parse_args()
    build_site(args.output)
    print(f"Built {args.output / 'index.html'}")


if __name__ == "__main__":
    main()
