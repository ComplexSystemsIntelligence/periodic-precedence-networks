# Paper: tables and figures

*Failure tolerance and deadline risk in periodic precedence networks, with an
application to course curricula* (G. Bohár, L. Gadár, J. Abonyi). Every number of the
paper is produced by

```bash
periodnet reproduce --out results       # or: bash paper/run_all.sh
```

which runs `periodnet.reproduce.run` on the bundled curricula and writes the files below
(about 10 minutes on a laptop; `--quick` divides all simulation sizes by ten).

| Paper | File in `results/` | Content |
|---|---|---|
| Figure 1, Algorithm 1 | (Section 2; `examples/01_basics/plot_00_periodic_network.py`) | concept of a periodic precedence network and the analysis steps |
| Section 3.1 | `tables/calibration.csv` | logit shift and calibrated pass probabilities |
| Section 3.1 | `tables/or_prerequisites_audit.csv` | the four disjunctive prerequisites of the 2017 curricula and how they were resolved |
| Table 2 | `tables/table1_indicators.csv`, `tables/tolerance_profiles.csv` | classical and calendar-aware indicators of the 11 curricula |
| Figure 2 | `figures/fig_network_MI2023.*` | network of the current computer science engineering curriculum |
| Table 3 | `tables/milestone_risk.csv` | first-semester milestone risk, exact and simulated, annual and every-semester offering |
| Table 4 | `tables/deadline_risk.csv` (with `scenario_outcomes.csv`) | expected critical first failures, lower bound, union approximation, exact simplified-model risk |
| Figure 3 | `tables/variant_experiment*.csv`, `tables/indicator_validity_clustered.csv`, `tables/per_base_correlations_within_N2.csv`, `tables/variant_edit_statistics.csv` | three variant experiments, within-plan correlations with cluster-bootstrap intervals |
| Table 5 | `tables/held_out_prediction.csv` | leave-one-programme-out and leave-one-base-out prediction |
| Table 6, Figure 4 | `tables/scenario_outcomes.csv` (scenarios `base`, `credit_scaled`) | simulated outcomes and exit causes |
| Table 7 | `tables/calibration_robustness.csv` | 30 recalibrated Latin-hypercube parameter vectors |
| Figure 5 | `tables/competing_risks.csv` | graduation and exit by semester |
| Figure 6 | `tables/importance_MI2023.csv` | course importance with paired standard errors and reach |
| Table 8 | `tables/importance_vs_centrality.csv` | course importance against node centralities, bootstrap intervals |
| Table 9 | `tables/extra_offerings_single.csv`, `tables/extra_offerings_budget.csv` | extra offerings, budgets of one to four |
| Table 10 | `tables/proposal_verification.csv`, `tables/random_rescheduling.csv` | greedy re-scheduling candidates and random baseline |
| Table 11 | `tables/policy_MI2023.csv` | offering and rule scenarios |
| Table 12 | `tables/calibration.csv` and the defaults in `periodnet.simulate` | parameters of the reference scenario |
| Table 13 | `tables/scenario_outcomes.csv` (all scenarios) | effect of the revision, one parameter at a time |
| Tables 2, 6, 13 | `tables/latex_table_rows.tex` | LaTeX rows as printed |
| Appendix A | (assertions in the run and in `tests/`) | single-failure propagation equals the simulator; no critical task when all deadlines are shifted by the common period |

Random seeds are fixed in the code (calibration 11, scenarios 7, variants 2026/2027/2028
with simulation seed 5, importance 3, search 101, verification 999, extra offerings 13,
random re-scheduling 31, parameter sweep 7), so the outputs are identical across runs with
the same package version.
