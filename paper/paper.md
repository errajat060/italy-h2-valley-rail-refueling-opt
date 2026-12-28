# Illustrative optimization of hydrogen production and storage for rail and bus refueling in an Italian policy context

**Draft for author review — not peer reviewed. No DOI assigned.**

Rajat Kumar (author attribution and affiliation to be confirmed); ORCID supplied: [0009-0009-8115-8099](https://orcid.org/0009-0009-8115-8099).

## Abstract

Shared hydrogen infrastructure could serve rail and bus fleets, but production and storage schedules depend on demand timing and electricity availability. We present an open, hourly linear program for a hypothetical 24-hour rail-and-bus refueling system in the context of Italian hydrogen-rail policy. All demand, electricity prices, renewable availability, costs, and equipment parameters are synthetic; no site was surveyed. The model satisfies fixed hourly demand, conserves hydrogen and electricity, and returns storage to its starting level. For the constructed example, 349 kg of hydrogen is supplied at an illustrative operating cost of EUR 770.70, using 10,500 kWh of renewable electricity and 6,950 kWh of grid electricity. A smaller-storage scenario costs EUR 1,332.70 under the stated assumptions; without renewable supply the corresponding cost is EUR 2,288.70. These are model outputs, not Italian market estimates, emissions claims, or evidence of real-world feasibility. The package includes source code, a dataset, and an interactive notebook.

**Keywords:** hydrogen valley; rail; buses; linear programming; storage; illustrative dispatch

## 1. Introduction

Italy's Ministry of Infrastructure and Transport reported in 2023 an allocation of EUR 276 million for renewable hydrogen production, storage and refueling facilities and EUR 24 million for hydrogen trains, with a target of at least ten refueling facilities by June 2026 [1]. This statement describes an allocation and target, not verified delivery. It motivates studying shared transport infrastructure, but does not establish that the fictional facility here exists or that the allocation covers bus refueling. Shared rail and bus demand may create an operational scheduling problem: an electrolyzer and storage system can shift production across hours, subject to physical limits.

The contribution is a small, transparent, reproducible teaching and exploratory model, not a new empirical assessment of an Italian Hydrogen Valley. It separates sourced background and physical heating values from assumptions invented for a numerical example.

## 2. Methods

For each hourly interval `t = 1, ..., T`, let `p_t` denote hydrogen production (kg), `g_t` grid electricity (kWh), `r_t` renewable electricity used (kWh), `s_t` end-of-hour hydrogen inventory (kg), and `d_t` rail plus bus demand (kg). Hourly electricity price is `c_t` (EUR/kWh). With specific electricity input `e` (kWh/kg) and other variable production cost `v` (EUR/kg), the LP minimizes `sum_t(c_t g_t + v p_t)` subject to:

```text
g_t + r_t = e p_t
s_t = s_(t-1) + p_t - d_t
0 <= p_t <= P;  0 <= s_t <= S
0 <= r_t <= R_t;  g_t >= 0
s_0 = s_initial;  s_T = s_initial
```

Here `s_0` means the inventory before the first interval, and `s_T` is the inventory after the final interval. Hourly rail and bus demand is fixed and fully met; no unmet-demand variable exists. Electricity is consumed only for hydrogen production, renewable electricity has zero modeled marginal cost, and curtailment is available renewable electricity minus use. A 24-hour horizon and equal initial/final stock avoid treating initial inventory as free net hydrogen. SciPy's `linprog` with HiGHS solves this linear program [2].

The synthetic CSV provides the hourly series. Base values are `e = 50 kWh/kg`, `P = 30 kg/h`, `S = 150 kg`, initial/final stock 100 kg and `v = EUR 0.30/kg`. The assumed 50 kWh/kg is electricity consumption per kg, not a heating value or a measured efficiency. For context, hydrogen has approximately 33.3 kWh/kg LHV and 39.4 kWh/kg HHV [3]; any calculated efficiency must explicitly state its basis. Neither heating value enters the optimization.

To explore sensitivity, we compare the base case with storage limited to 50 kg and initial/final stock set to 50 kg, and a case with no renewable electricity but unchanged storage. The former changes both capacity and initial/final level, so its cost difference cannot be attributed to capacity alone. A zero-storage case is also checked; peak hourly demand exceeds the production limit.

## 3. Illustrative results

Results below are generated from the included CSV by `python3 src/run_scenarios.py`. They represent operating costs only and are sensitive to the invented inputs.

| Scenario | Cost (EUR/day) | Grid (kWh/day) | Renewable used (kWh/day) | Renewable curtailed (kWh/day) |
|---|---:|---:|---:|---:|
| Baseline | 770.70 | 6,950 | 10,500 | 0 |
| 50 kg storage, initial/final 50 kg | 1,332.70 | 8,750 | 8,700 | 1,800 |
| No renewable availability | 2,288.70 | 17,450 | 0 | 0 |

All three feasible cases serve 349 kg and produce 349 kg because final and initial stocks match. The zero-storage case is infeasible: in an hour with 35 kg of demand, production is capped at 30 kg and no inventory can bridge the difference. Lower storage in the sensitivity case reduces the ability to shift renewable production and increases curtailment; the cost comparisons do not account for the capital cost of storage or renewables.

## 4. Discussion and limitations

The exercise illustrates how shared storage and hourly resource timing affect the dispatch of a stylized system. It does not demonstrate that a particular train or bus fleet can be fueled, that any technology is economical, or that the supplied hydrogen is renewable or low-carbon. Grid and renewable price assumptions are not verified; cost excludes capital and many operating costs. It omits compression, dispensing constraints, pressure levels, delivery logistics, system outages, safety, grid constraints, hydrogen losses and startup dynamics. Renewable power is treated as freely available, while zero marginal cost does not imply zero lifecycle cost. Simultaneous production and demand within an hour are permitted, which may conceal intra-hour bottlenecks. The model also imposes perfect foresight.

Further work requires real fleet schedules, measured site renewable profiles and electricity tariffs, equipment curves, operational and safety constraints, capital expenditure, uncertainty, and independent validation. The included MATLAB counterpart and GAMS LP/MILP stub require separate licensed tools. The GAMS stub's LP objective was checked against Python with matching synthetic stub inputs, and its MILP was solved separately. MATLAB assembled the baseline LP matrices, which SciPy solved to the same objective as Python; MATLAB's optimizer could not be run because the Optimization Toolbox was unavailable. These checks do not change the empirical status of the Python example.

## 5. Conclusion

An open synthetic example demonstrates a reproducible dispatch formulation and exposes a feasibility constraint when storage is absent. Its numerical outputs should not be used as evidence for Italian policy or investment decisions without replacing and verifying the inputs and extending the model.

## References

1. Ministero delle Infrastrutture e dei Trasporti. “Trasporto ferroviario, assegnati 300 milioni per realizzazione impianti per idrogeno e acquisto treni.” 4 April 2023. https://www.mit.gov.it/comunicazione/news/trasporto-ferroviario-assegnati-300-milioni-per-realizzazione-impianti-per (accessed 28 December 2026).
2. SciPy community. “linprog (method='highs')” documentation. https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html (accessed 28 December 2026).
3. National Research Council and National Academy of Engineering. *The Hydrogen Economy: Opportunities, Costs, Barriers, and R&D Needs*. National Academies Press, 2004, p. 240. https://www.nationalacademies.org/read/10922/page/240 (accessed 28 December 2026).

## Acknowledgments and data availability

No acknowledgments have been asserted without author confirmation. The synthetic input and source code are available in this repository under its stated license. The authorship and affiliation should be confirmed before external submission.
