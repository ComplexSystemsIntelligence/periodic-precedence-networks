<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/curriculum-float/main/docs/_static/banner.png" alt="curfloat: calendar-constrained reliability of curriculum prerequisite networks"></p>

# curfloat: failure tolerance, deadline risk and attrition in curricula

[![tests](https://github.com/ComplexSystemsIntelligence/curriculum-float/actions/workflows/ci.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/curriculum-float/actions/workflows/ci.yml)
[![docs](https://img.shields.io/badge/docs-gallery%20%2B%20API-285780)](https://complexsystemsintelligence.github.io/curriculum-float)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ComplexSystemsIntelligence/curriculum-float/blob/main/notebooks/curfloat_tour.ipynb)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/ComplexSystemsIntelligence/curriculum-float/blob/main/LICENSE)

Prerequisite networks decide how students move through a degree programme. Whether a
failed course costs a semester, a year or the studentship, however, depends on when the
courses are scheduled, how often they are offered and which study regulations apply.
Graph measures such as path lengths or structural complexity do not see any of this.

**curfloat** treats the recommended semester plan as a schedule under a periodic offering
calendar and a completion deadline. It computes exactly how many failed enrolments every
course tolerates before a deadline is missed, which courses are critical, and which
minimal combinations of failures make a deadline unreachable; it compares closed-form
indicators with the exact deadline risk, and it links tolerance to graduation and
attrition with a student-flow simulation that applies the dismissal rules of the
university. Everything is computed from what a published curriculum and its regulations
already state.

| Module | Contents |
|---|---|
| `curfloat.structure` | curriculum graphs and the classical indicators: longest chain, blocking and delay factors, structural complexity, width (Dilworth), vertex-disjoint chains (max-flow) |
| `curfloat.schedule` | offering calendar, safety time, latest finish, **float and failure tolerance**, critical courses, completion time under failure vectors, **minimal failure vectors** |
| `curfloat.risk` | expected critical first failures (a count), lower bound and union approximation, exact deadline risk of the simplified model |
| `curfloat.simulate` | Monte Carlo student flow with ability heterogeneity, credit cap, yearly offering, attempt limits, first-semester rule, credit filter and maximum duration; calibration |
| `curfloat.importance` | course importance as a coupled intervention (forced pass vs. forced failure), with paired standard errors and reach |
| `curfloat.design` | random curriculum variants (schedule, prerequisites or both), admissible moves and swaps under credit bounds, greedy re-scheduling search |
| `curfloat.experiments` | variant experiments with cluster bootstrap, held-out prediction, recalibrated parameter sweeps, competing risks, extra offerings, random re-scheduling |
| `curfloat.datasets` | eleven public curricula of the University of Pannonia (2017 and 2023 generations), CSV input and output of your own curricula, the PDF extractor |
| `curfloat.viz`, `curfloat.reproduce` | the figures of the paper and `curfloat reproduce`, which recomputes every table and figure |

## Installation

```bash
pip install git+https://github.com/ComplexSystemsIntelligence/curriculum-float
```

Python ≥ 3.10; depends on numpy, pandas, scipy, networkx and matplotlib (`[pdf]` adds
pdfplumber for re-extracting the curricula from their source documents).

## Quick start

```python
import curfloat as cf

rows, N = cf.load_curriculum("MI-2023")          # computer science engineering, 7 semesters
G = cf.to_graph(rows)

cf.safety_times(G)                               # semesters of slack on every prerequisite edge
cf.floats(G, N)                                  # failed attempts the plan absorbs, per course
cf.tolerated_failures(G, N)                      # failed enrolments each course tolerates
cf.critical_items(G, N)                          # a single failure delays graduation
cf.minimal_failure_vectors(G, N + 2)             # pairs of failures that break completion within N+2
cf.deadline_risk_table(G, N, cf.PAPER_PARAMS)    # closed forms vs. exact simplified-model risk
cf.viz.plot_network(G, N)                        # the network drawn by semester, critical courses in orange

sim = cf.Simulator(G, N, **cf.PAPER_PARAMS)      # calibrated pass probabilities of the paper
sim.summary(sim.run(20000))                      # on-time, within N+2, attrition and its causes
cf.birnbaum(G, N, cf.PAPER_PARAMS)               # which courses matter for delay and for dropout
```

Your own curriculum, one row per course (`id, name, sem, credit, exam, prereq`):

```python
rows, N = cf.read_curriculum("my_curriculum.csv")
cf.analyse(rows, N)                              # all indicators and simulated outcomes
```

or from the command line: `curfloat analyse my_curriculum.csv`.

## What the paper finds

<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/curriculum-float/main/results/figures/fig_network_MI2023.png" width="85%" alt="prerequisite network with zero-float courses"></p>

Two editions of the computer science engineering curriculum have the same prerequisite
links, longest chain, structural complexity and width, yet in the later one a whole networking chain is critical: a single failure
anywhere on it delays graduation by a year. The chain lost its slack through a 2026
amendment that moved Computer networks I one semester later, and the greedy re-scheduling
search selects exactly the reversal of that move as its first step. Under yearly offering
no single failure can cost more than two semesters (a proposition proved in the paper).

<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/curriculum-float/main/results/figures/fig_metric_validity.png" width="85%" alt="which indicators capture tightness"></p>

In three variant experiments (schedule only, prerequisites only, both; 600 variants of ten
real plans each, cluster-bootstrap intervals), the calendar-aware indicators track
simulated timely completion more closely than structural or pass-rate-weighted complexity,
also out of sample with whole programmes held out. Attrition is governed by a different
lever: the number of examinations in the first semester, through its interaction with the
rule that first-semester courses must be passed within three semesters. Standard node centralities
(betweenness, PageRank, blocking factor) rank the critical courses less well than the float.

<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/curriculum-float/main/results/figures/fig_old_vs_new.png" width="85%" alt="the 2023 curriculum revision"></p>

Under a common-policy counterfactual, the faculty's 2023 revision lowered simulated
attrition by cutting first-semester examinations. Across 30 recalibrated parameter vectors
the gains are robust for three programmes but not for computer science engineering and
electrical engineering, and they shrink when pass rates scale with credits (grey). See the
[results page](https://complexsystemsintelligence.github.io/curriculum-float/results.html)
for the full analysis.

## Demo and reproduction

* **Tour notebook**: the complete implementation in readable cells, applied to the paper's
  curricula: [`notebooks/curfloat_tour.ipynb`](https://github.com/ComplexSystemsIntelligence/curriculum-float/blob/main/notebooks/curfloat_tour.ipynb)
  ([open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/curriculum-float/blob/main/notebooks/curfloat_tour.ipynb)).
* **Example gallery**: <https://complexsystemsintelligence.github.io/curriculum-float/auto_examples/index.html>.
* **All results of the paper**: `curfloat reproduce --out results` (about 10 minutes)
  rewrites [`results/`](https://github.com/ComplexSystemsIntelligence/curriculum-float/tree/main/results)
  bit for bit; [`paper/README.md`](https://github.com/ComplexSystemsIntelligence/curriculum-float/blob/main/paper/README.md)
  maps every table and figure of the paper to its file.

## Data

The curricula are public documents of the Faculty of Information Technology, University of
Pannonia ([mik.uni-pannon.hu](https://mik.uni-pannon.hu/hallgatoknak/tantervek-orarendek-tananyagok/tantervek));
the dismissal rules follow the university's Student Requirements System (version of
10 June 2026). Course pass rates and attrition records are not public; the simulation
therefore uses pass probabilities calibrated to national attrition levels and compares
curricula under equal conditions; the results are scenario analyses, not forecasts. With
institutional pass rates (`Simulator(p_override=...)`) and recorded exits the model can be
validated against real cohorts.

## Citing

If you use curfloat, please cite the paper and the software (see `CITATION.cff`):

> G. Bohár, L. Gadár, J. Abonyi, Calendar-constrained reliability of course-prerequisite networks: failure tolerance, deadline risk and attrition (submitted to Applied Network Science, 2026).
>
> G. Bohár, L. Gadár, J. Abonyi, *curfloat: calendar-constrained reliability analysis of curriculum prerequisite networks*, version 1.0.0, 2026. https://github.com/ComplexSystemsIntelligence/curriculum-float

## Acknowledgments

Developed at the University of Pannonia, Veszprém, by the
[Complex Systems Intelligence](https://complexsystemsintelligence.github.io) group
([abonyilab.com](https://www.abonyilab.com)). The research was supported by the National
Research, Development and Innovation Office of Hungary (NKFIH) through the project
ADVANCED_26 157695.

## License

MIT. The curricula are public documents of the University of Pannonia; the package
bundles only the course tables extracted from them.
