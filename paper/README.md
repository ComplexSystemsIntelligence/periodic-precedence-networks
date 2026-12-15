# Paper: tables and figures

*Calendar-constrained reliability of course-prerequisite networks: failure tolerance,
deadline risk and attrition* (G. Bohár, L. Gadár, J. Abonyi). Every number of the
paper is produced by

```bash
curfloat reproduce --out results       # or: bash paper/run_all.sh
```

which runs `curfloat.reproduce.run` on the bundled curricula and writes the files below
(about 10 minutes on a laptop; `--quick` divides all simulation sizes by ten).

| Paper | File in `results/` | Content |
|---|---|---|
| Section 4.2 | `tables/calibration.csv` | logit shift and calibrated pass probabilities |
| Section 4.1 | `tables/or_prerequisites_audit.csv` | the four disjunctive prerequisites of the 2017 curricula and how they were resolved |
| Table 2 | `tables/table1_indicators.csv`, `tables/tolerance_profiles.csv` | classical and calendar-aware indicators of the 11 curricula |
| Table 3 | `tables/deadline_risk.csv` (with `scenario_outcomes.csv`) | expected critical first failures, lower bound, union approximation, exact simplified-model risk |
| Figure 1 | `figures/fig_network_MI2023.*` | network of the current computer science engineering curriculum |
| Figure 2 | `tables/variant_experiment*.csv`, `tables/indicator_validity_clustered.csv`, `tables/per_base_correlations_within_N2.csv`, `tables/variant_edit_statistics.csv` | three variant experiments, within-plan correlations with cluster-bootstrap intervals |
| Table 4 | `tables/held_out_prediction.csv` | leave-one-programme-out and leave-one-base-out prediction |
| Table 5, Figure 3 | `tables/scenario_outcomes.csv` (scenarios `base`, `credit_scaled`) | simulated outcomes and exit causes |
| Figure 4 | `tables/competing_risks.csv` | graduation and exit by semester |
| Table 6 | `tables/calibration_robustness.csv` | 30 recalibrated Latin-hypercube parameter vectors |
| Figure 5 | `tables/importance_MI2023.csv` | course importance with paired standard errors and reach |
| Table 7 | `tables/importance_vs_centrality.csv` | course importance against node centralities, bootstrap intervals |
| Table 8 | `tables/extra_offerings_single.csv`, `tables/extra_offerings_budget.csv` | extra offerings, budgets of one to four |
| Table 9 | `tables/proposal_verification.csv`, `tables/random_rescheduling.csv` | greedy re-scheduling candidates and random baseline |
| Table 10 | `tables/policy_MI2023.csv` | offering and rule scenarios |
| Table 12 | `tables/scenario_outcomes.csv` (all scenarios) | effect of the revision, one parameter at a time |
| Tables 2, 5, 12 | `tables/latex_table_rows.tex` | LaTeX rows as printed |
| Appendix A | (assertions in the run and in `tests/`) | single-failure propagation equals the simulator; no critical item for N+2 |

Random seeds are fixed in the code (calibration 11, scenarios 7, variants 2026/2027/2028
with simulation seed 5, importance 3, search 101, verification 999, extra offerings 13,
random re-scheduling 31, parameter sweep 7), so the outputs are identical across runs with
the same package version.
