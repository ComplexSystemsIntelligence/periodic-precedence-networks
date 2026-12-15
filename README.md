<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/periodic-precedence-networks/main/docs/_static/banner.png" alt="periodnet: failure tolerance and deadline risk in periodic precedence networks"></p>

# periodnet: failure tolerance and deadline risk in periodic precedence networks

[![tests](https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/actions/workflows/ci.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/actions/workflows/ci.yml)
[![docs](https://img.shields.io/badge/docs-gallery%20%2B%20API-285780)](https://complexsystemsintelligence.github.io/periodic-precedence-networks)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ComplexSystemsIntelligence/periodic-precedence-networks/blob/main/notebooks/periodnet_tour.ipynb)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/blob/main/LICENSE)

Many processes consist of interdependent tasks that can be attempted only in recurring
windows: a university course is offered once a year, a clinical service runs on fixed
weekdays, a change board meets once a month. When a task fails, the wait for its next
window decides whether a deadline is lost. Graph measures such as path lengths, centralities
or structural complexity do not see any of this.

**periodnet** models such a process as a *periodic precedence network*: a directed acyclic
network whose nodes are available only in periodically recurring windows, may fail and be
repeated, and must meet a deadline and milestones. It computes exactly how many failures
every task tolerates, which tasks are critical and which minimal combinations of failures
make a deadline unreachable; it gives the exact deadline and milestone risk, simulates
flows through the network under rules (attempt limits, milestones, capacity), and ranks
tasks by the effect of a failure. Course curricula are the worked application: the package
bundles eleven public curricula and reproduces every result of the accompanying paper.

| Module | Contents |
|---|---|
| `periodnet.structure` | `network()` for any task network, curriculum graphs, and the classical indicators: longest chain, blocking and delay factors, structural complexity, width (Dilworth), vertex-disjoint chains (max-flow) |
| `periodnet.schedule` | periodic availability, lags, deadlines and **milestones**, latest finish, **float and failure tolerance**, critical tasks, completion times under failure vectors, **minimal failure vectors**, common period |
| `periodnet.risk` | expected critical first failures (a count), lower bound and union approximation, exact deadline and **milestone risk** |
| `periodnet.simulate` | Monte Carlo student flow with ability heterogeneity, credit cap, yearly offering, attempt limits, first-semester rule, credit filter and maximum duration; calibration |
| `periodnet.importance` | course importance as a coupled intervention (forced pass vs. forced failure), with paired standard errors and reach |
| `periodnet.design` | random curriculum variants (schedule, prerequisites or both), admissible moves and swaps under credit bounds, greedy re-scheduling search |
| `periodnet.experiments` | variant experiments with cluster bootstrap, held-out prediction, recalibrated parameter sweeps, competing risks, extra offerings, random re-scheduling |
| `periodnet.datasets` | eleven public curricula of the University of Pannonia (2017 and 2023 generations), CSV input and output of your own curricula, the PDF extractor |
| `periodnet.viz`, `periodnet.reproduce` | the figures of the paper and `periodnet reproduce`, which recomputes every table and figure |

## Installation

```bash
pip install git+https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks
```

Python ≥ 3.10; depends on numpy, pandas, scipy, networkx and matplotlib (`[pdf]` adds
pdfplumber for re-extracting the curricula from their source documents).

## Quick start

Any task network:

```python
import periodnet as pn

G = pn.network({"spec": 1, "build": 2, "test": {"start": 4, "period": 2}, "board": {"start": 5, "period": 4}},
               [("spec", "build"), ("build", "test"), ("test", "board")])
pn.tolerated_failures(G, H=9)                      # failures each task absorbs before period 9
pn.critical_items(G, H=9, deadlines={"test": 4})  # with a milestone
pn.minimal_failure_vectors(G, H=9)                 # combinations of failures that miss the deadline
```

A curriculum from the bundled data:

```python
rows, N = pn.load_curriculum("MI-2023")          # computer science engineering, 7 semesters
G = pn.to_graph(rows)

pn.safety_times(G)                               # semesters of slack on every prerequisite edge
pn.floats(G, N)                                  # failed attempts the plan absorbs, per course
pn.tolerated_failures(G, N)                      # failed enrolments each course tolerates
pn.critical_items(G, N)                          # a single failure delays graduation
pn.minimal_failure_vectors(G, N + 2)             # pairs of failures that break completion within N+2
pn.deadline_risk_table(G, N, pn.PAPER_PARAMS)    # closed forms vs. exact simplified-model risk
pn.viz.plot_network(G, N)                        # the network drawn by semester, critical courses in orange

sim = pn.Simulator(G, N, **pn.PAPER_PARAMS)      # calibrated pass probabilities of the paper
sim.summary(sim.run(20000))                      # on-time, within N+2, attrition and its causes
pn.birnbaum(G, N, pn.PAPER_PARAMS)               # which courses matter for delay and for dropout
```

Your own curriculum, one row per course (`id, name, sem, credit, exam, prereq`):

```python
rows, N = pn.read_curriculum("my_curriculum.csv")
pn.analyse(rows, N)                              # all indicators and simulated outcomes
```

or from the command line: `periodnet analyse my_curriculum.csv`.

## What the paper finds

The exact results hold for any periodic precedence network: the backward pass gives the
tolerance of every task, and one common period of slack absorbs any single failure. Milestones
are part of the model, so a rule such as "pass the first-semester courses by semester 3"
can be analysed without simulation. In the curricula below, the milestone risk ranks the
programmes exactly as the simulated dismissals under that rule.

<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/periodic-precedence-networks/main/results/figures/fig_network_MI2023.png" width="85%" alt="prerequisite network with zero-float courses"></p>

Two editions of the computer science engineering curriculum have the same prerequisite
links, longest chain, structural complexity and width, yet in the later one a whole networking chain is critical: a single failure
anywhere on it delays graduation by a year. The chain lost its slack through a 2026
amendment that moved Computer networks I one semester later, and the greedy re-scheduling
search selects exactly the reversal of that move as its first step. Under yearly offering
no single failure can cost more than two semesters (a proposition proved in the paper).

<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/periodic-precedence-networks/main/results/figures/fig_metric_validity.png" width="85%" alt="which indicators capture tightness"></p>

In three variant experiments (schedule only, prerequisites only, both; 600 variants of ten
real plans each, cluster-bootstrap intervals), the calendar-aware indicators track
simulated timely completion more closely than structural or pass-rate-weighted complexity,
also out of sample with whole programmes held out. Attrition is governed by a different
lever: the number of examinations in the first semester, through its interaction with the
rule that first-semester courses must be passed within three semesters. Standard node centralities
(betweenness, PageRank, blocking factor) rank the critical courses less well than the float.

<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/periodic-precedence-networks/main/results/figures/fig_old_vs_new.png" width="85%" alt="the 2023 curriculum revision"></p>

Under a common-policy counterfactual, the faculty's 2023 revision lowered simulated
attrition by cutting first-semester examinations. Across 30 recalibrated parameter vectors
the gains are robust for three programmes but not for computer science engineering and
electrical engineering, and they shrink when pass rates scale with credits (grey). See the
[results page](https://complexsystemsintelligence.github.io/periodic-precedence-networks/results.html)
for the full analysis.

## Demo and reproduction

* **Tour notebook**: the complete implementation in readable cells, applied to the paper's
  curricula: [`notebooks/periodnet_tour.ipynb`](https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/blob/main/notebooks/periodnet_tour.ipynb)
  ([open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/periodic-precedence-networks/blob/main/notebooks/periodnet_tour.ipynb)).
* **Example gallery**: <https://complexsystemsintelligence.github.io/periodic-precedence-networks/auto_examples/index.html>.
* **All results of the paper**: `periodnet reproduce --out results` (about 10 minutes)
  rewrites [`results/`](https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/tree/main/results)
  bit for bit; [`paper/README.md`](https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/blob/main/paper/README.md)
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

If you use periodnet, please cite the paper and the software (see `CITATION.cff`):

> G. Bohár, L. Gadár, J. Abonyi, Failure tolerance and deadline risk in periodic precedence networks, with an application to course curricula (submitted to Applied Network Science, 2026).
>
> G. Bohár, L. Gadár, J. Abonyi, *periodnet: reliability of periodic precedence networks*, version 1.0.0, 2026. https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks

## Acknowledgments

Developed at the University of Pannonia, Veszprém, by the
[Complex Systems Intelligence](https://complexsystemsintelligence.github.io) group
([abonyilab.com](https://www.abonyilab.com)). The research was supported by the National
Research, Development and Innovation Office of Hungary (NKFIH) through the project
ADVANCED_26 157695.

## License

MIT. The curricula are public documents of the University of Pannonia; the package
bundles only the course tables extracted from them.
