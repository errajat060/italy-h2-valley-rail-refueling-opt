# Illustrative Hydrogen Valley rail and bus refueling

**Rajat Kumar**, M.Sc. student in Power Engineering, BTU Cottbus-Senftenberg

**Portfolio and contact:** [Energy modelling projects](https://github.com/errajat060/energy-modelling-projects) · [Website](https://errajat060.github.io/energy-modelling-projects/) · [LinkedIn](https://www.linkedin.com/in/rajat-k-914028201/) · [ResearchGate](https://www.researchgate.net/profile/Rajat-Kumar-88) · [ORCID](https://orcid.org/0009-0009-8115-8099)

![Hydrogen Valley: illustrative rail and bus dispatch](assets/hydrogen-valley-cover.svg)

<a href="https://errajat060.github.io/energy-modelling-projects/#watch-italy-h2-valley-rail-refueling-opt"><img src="https://errajat060.github.io/energy-modelling-projects/scenes/italy-h2-valley-rail-refueling-opt.svg" width="560" alt="Moving drawing. The electrolyzer fills the tank all day. A train arrives and the tank empties quickly. The peak hour needs 35 kg, the plant makes 30. Then a bus comes. Without a tank this day would not work. The data are invented."></a>

**[Watch how it works in three steps](https://errajat060.github.io/energy-modelling-projects/#watch-italy-h2-valley-rail-refueling-opt)** · [Interactive hub with all projects and case studies](https://errajat060.github.io/energy-modelling-projects/hub/)

**Read this study on one page:** [English](https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/) · [Deutsch](https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/de/) · [Italiano](https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/it/). The page can also read itself aloud.

**A real project on this topic:** [H2iseO and TH2ICINO in northern Italy](https://errajat060.github.io/energy-modelling-projects/hub/#case-lombardy). It belongs to other companies. My case study has the published facts, sources and one calculation.

**Solver check:** on 31 December 2026 I solved the GAMS model with the numbers of the published day again with CPLEX, HiGHS, CBC, SoPlex, CONOPT and IPOPT. The optimum was the same each time. [Check report](https://github.com/errajat060/energy-modelling-projects/blob/main/CHECKS.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Tests](https://github.com/errajat060/italy-h2-valley-rail-refueling-opt/actions/workflows/tests.yml/badge.svg)](https://github.com/errajat060/italy-h2-valley-rail-refueling-opt/actions/workflows/tests.yml)
[![Animated page](https://img.shields.io/badge/open-animated%20page-d9730d)](https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/)
[![ORCID: 0009-0009-8115-8099](https://img.shields.io/badge/ORCID-0009--0009--8115--8099-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0009-8115-8099)
[![Portfolio](https://errajat060.github.io/energy-modelling-projects/badge.svg)](https://errajat060.github.io/energy-modelling-projects/)
[![Binder: launch notebook](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/errajat060/italy-h2-valley-rail-refueling-opt/main?urlpath=lab%2Ftree%2Findex.ipynb)
[![Python: 3.11 on Binder](https://img.shields.io/badge/Binder%20Python-3.11-blue.svg)](runtime.txt)
[![Model: linear program](https://img.shields.io/badge/model-linear%20program-teal.svg)](src/solve_dispatch.py)
[![Solver: SciPy / HiGHS](https://img.shields.io/badge/solver-SciPy%20%2F%20HiGHS-4c72b0.svg)](src/solve_dispatch.py)
[![Scenarios: reproducible](https://img.shields.io/badge/scenarios-reproducible-08725f.svg)](src/run_scenarios.py)
[![Data: synthetic](https://img.shields.io/badge/data-synthetic-orange.svg)](data/illustrative_day.csv)
[![Paper: draft](https://img.shields.io/badge/paper-draft-lightgrey.svg)](paper/paper.md)
[![DOI: not assigned](https://img.shields.io/badge/DOI-not%20assigned-lightgrey.svg)](paper/paper.md)

A synthetic, reproducible hourly hydrogen-production and storage dispatch model, with a draft [paper](paper/paper.md). **This is not a calibrated Italian project, engineering design, investment appraisal, or empirical validation.** The data and all reported outcomes are illustrative.

## Results of the example

One day, 349 kg of hydrogen for trains and buses:

| Scenario | Operating cost, EUR per day | Grid power, kWh |
|---|---:|---:|
| Base case, 150 kg tank | 770.70 | 6,950 |
| 50 kg tank, start and end at 50 kg | 1,332.70 | 8,750 |
| No renewable power | 2,288.70 | 17,450 |
| No tank | not possible: the peak hour needs 35 kg, the plant makes 30 kg | |

New to the project? Follow the [hands-on tutorial](TUTORIAL.md) for runnable code, scenarios, and charts.

## Energy-modeling skills demonstrated

- Hydrogen production, storage, and rail/bus demand balancing with explicit units and assumptions.
- Linear and mixed-integer optimization with Python/SciPy and GAMS, with limited objective cross-checks.
- Reproducible scenarios, automated tests, interactive Jupyter notebooks, and Matplotlib/Plotly visualizations.
- MATLAB LP formulation and technical writing that separates synthetic results from verified evidence.

## Interactive project page

Run `python3 src/build_site.py` and open `public/index.html`. The same page is [online](https://errajat060.github.io/italy-h2-valley-rail-refueling-opt/). It contains a self-contained animated visualization and five computed scenarios. Generated files are not committed. `.github/workflows/pages.yml` builds and deploys this page on pushes to `main` through GitHub Pages.

The workflow uses Python, NumPy, pandas, SciPy/HiGHS, Plotly, Matplotlib, Jupyter and Binder. GAMS and MATLAB are optional proprietary tools. Simulink, Simscape and MATLAB Optimization Toolbox were not installed or used. Other open-source energy-modeling frameworks such as [PyPSA](https://docs.pypsa.org/) and [oemof.solph](https://oemof-solph.readthedocs.io/en/) are potential extensions, not dependencies or claimed results of this project.

After opening the Binder link, run all notebook cells. Sessions are temporary, so download files before closing.

## Run locally

Python 3.11 is specified for Binder. Create a virtual environment and install the open-source dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python3 src/solve_dispatch.py
python3 src/run_scenarios.py
python3 -m unittest discover -s tests -v
jupyter lab index.ipynb
```

The default solver writes `outputs/dispatch.csv`, `outputs/dispatch.png` (Matplotlib), and `outputs/dispatch.html` (self-contained interactive Plotly chart). Outputs are generated locally and ignored by Git. Run `python3 src/solve_dispatch.py --help` for alternative CSV input and output paths. The CSV schema is illustrated by `data/illustrative_day.csv`; inputs must represent consecutive one-hour intervals. All demand must be served, and a non-optimal or infeasible solve raises an error rather than producing a misleading result.

The LP minimizes grid energy purchases plus a per-kg production operating charge. It allocates free, limited renewable electricity, dispatches electrolysis, and tracks inventory. Production and both demands are kilograms per hour-long interval; electricity is kWh per interval, so the numerical production limit is 30 kg/h. No sales, shortages, grid capacity, compression, transport, network constraints, storage losses, startup costs, degradation, capital costs, taxes, emissions, or reserve requirements are modeled. Storage is inventory at the **end** of each hour; initial and final inventories are equal. Energy must be available in the hour of production.

## Assumptions & Verification

| Input or claim | Value | Verification status |
|---|---:|---|
| Italian rail policy context | 2023 allocation of EUR 276 million to renewable hydrogen facilities and EUR 24 million to trains | **Source-verified policy context**, not proof facilities were completed or this case represents them: [Italian ministry](https://www.mit.gov.it/comunicazione/news/trasporto-ferroviario-assegnati-300-milioni-per-realizzazione-impianti-per). |
| Rail and bus demand profiles | 349 kg total/day | **Synthetic, unverified for Italy**; constructed for demonstration. |
| Renewable profile and grid prices | 10,500 kWh available; EUR 0.08–0.25/kWh | **Synthetic, unverified for Italy**; no provenance as market or plant data. Renewable electricity is assigned zero marginal cost. |
| Electrolyzer electricity input | 50 kWh/kg | **Illustrative, unverified for Italy**; excludes compression, which is not modeled separately. |
| Production and storage capacities | 30 kg/h and 150 kg; initial/final 100 kg | **Illustrative, unverified for Italy**; not equipment specifications. |
| Variable production charge | EUR 0.30/kg | **Illustrative, unverified for Italy**; additional to grid electricity. |
| Hydrogen heating values | LHV 33.3; HHV 39.4 kWh/kg | Approximate physical reference values, [National Academies](https://www.nationalacademies.org/read/10922/page/240); neither is a direct model input. |
| Python solution | HiGHS linear programming via SciPy | Numerically checked in the included tests; results are not an independent field validation. |

`models/dispatch.m` mirrors the Python LP and reads the CSV; it needs MATLAB Optimization Toolbox. MATLAB assembled the LP matrices, which SciPy solved to the same EUR 770.70 objective as the Python baseline. MATLAB's Optimization Toolbox was unavailable, so its own optimization could not run. `models/dispatch.gms` is a standalone LP/MILP **stub** with different synthetic constant inputs; its optional MILP adds a 5 kg/h minimum output while on. GAMS 55.1 with a demonstration license solved both stub modes to an objective of EUR 1,572; the LP objective matched Python with the same stub inputs. The GAMS/CPLEX demonstration license used for these checks does not permit commercial use. These are limited numerical cross-checks, not field validation or comparisons of dispatch schedules. GAMS and MATLAB are proprietary and not required for the open-source Python workflow.

## Paper, attribution, and DOI

The paper is a draft. It is not peer reviewed and has no DOI. [CREDITS.md](CREDITS.md) says who contributed what.

## Manual Excel / Word / PowerPoint steps

- **Excel:** open `outputs/dispatch.csv` in Excel, check numeric columns and units, then save an `.xlsx` copy and make any desired charts.
- **Word:** import or paste `paper/paper.md` into Word, convert the headings/equations and references to the target template, insert `outputs/dispatch.png`, and review the author list and formatting before saving `.docx`.
- **PowerPoint:** create slides from the paper's background, assumptions, method, results and limitations; insert `outputs/dispatch.png` and cite the sources on the relevant slides, then save `.pptx`.

No Excel, Word or PowerPoint file is generated by the model.

<!-- related -->
## Related projects

- [Hydrogen by pipeline or made on site?](https://github.com/errajat060/hydrogen-pipeline-vs-onsite-germany)
- [How much hydrogen fits through an old gas pipe?](https://github.com/errajat060/hydrogen-pipeline-repurposing)
- [Why does a hydrogen vessel get hot when it is filled?](https://github.com/errajat060/compressed-hydrogen-bunkering)
- [Can waste heat compress hydrogen without moving parts?](https://github.com/errajat060/metal-hydride-compressor-screening)
- [All my projects](https://github.com/errajat060/energy-modelling-projects)
<!-- /related -->

## Questions and thanks

- **A question or a mistake?** [Open an issue](https://github.com/errajat060/italy-h2-valley-rail-refueling-opt/issues/new) or [write to me from my website](https://errajat060.github.io/energy-modelling-projects/#write).
- **Was it useful?** A star helps other people find it. If you use a number, a figure or code, please cite it: GitHub shows "Cite this repository" on the right.
