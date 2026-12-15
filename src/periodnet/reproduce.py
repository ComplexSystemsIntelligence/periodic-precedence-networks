"""Recompute every table and figure of the paper from the bundled curricula.

``periodnet reproduce`` (or :func:`run`) writes CSV tables, PNG/PDF figures and the
LaTeX rows of Tables 1, 2 and 6 to an output directory. The full run takes about
6-10 minutes on a laptop; ``quick=True`` divides all simulation sizes by ten.
"""
import os
import time

import numpy as np
import pandas as pd
from scipy import stats

from .datasets import load_all, LABELS, PAIRS
from .structure import to_graph, delay_blocking
from .schedule import completion_time
from .metrics import metrics
from .simulate import Simulator, params, credit_scaled, make_sim, calibrate
from .design import apply_moves, greedy_reschedule
from .importance import birnbaum
from . import viz
from . import experiments as E

__all__ = ["run", "SCENARIOS", "within_programme_validity"]

#: sensitivity scenarios of Table 6 (reference first)
SCENARIOS = ["base", "credit_scaled", "first_sem_every", "every_semester", "sd0.5", "sd1.5",
             "h0.0", "h0.2", "cap33", "cap99"]
ORDER = ["MI-2017", "MI-2023a", "MI-2023", "PI-2017", "PI-2023", "GI-2017", "GI-2023",
         "EE-2017", "EE-2023", "BP-2017", "BP-2023"]
OUTCOMES = ["on_time", "within_N2", "mean_time", "attrition"]


def _boot_rho(x, y, B=1000, seed=0):
    r = np.random.default_rng(seed)
    n = len(x)
    x, y = np.asarray(x), np.asarray(y)
    bs = [stats.spearmanr(x[i], y[i])[0] for i in (r.integers(0, n, n) for _ in range(B))]
    return stats.spearmanr(x, y)[0], np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def within_programme_validity(dfV, indicators, outcomes=OUTCOMES, B=1000):
    """Spearman correlations between indicators and outcomes after subtracting the
    programme means, with percentile bootstrap intervals."""
    cols = list(indicators) + list(outcomes)
    W = dfV[cols] - dfV.groupby("base")[cols].transform("mean")
    res = []
    for mt in indicators:
        d = dict(metric=mt)
        for o in outcomes:
            d[o], d[o + "_lo"], d[o + "_hi"] = _boot_rho(W[mt], W[o], B=B)
        res.append(d)
    return pd.DataFrame(res).set_index("metric")


def run_scenario(G, N, P, scn, n, seed=7):
    """Simulate one curriculum under one scenario of Table 6."""
    kw, fe = {}, False
    if scn == "credit_scaled":
        kw["p_override"] = credit_scaled(G, P)
    if scn == "every_semester":
        kw["yearly"] = False
    if scn == "first_sem_every":
        fe = True
    if scn.startswith("sd"):
        kw["ability_sd"] = float(scn[2:])
    if scn.startswith("h"):
        kw["exit_hazard"] = float(scn[1:])
    if scn.startswith("cap"):
        kw["credit_cap"] = int(scn[3:])
    sim = make_sim(G, N, P, first_every=fe, **kw)
    return sim.summary(sim.run(n, seed=seed))


def run(out="results", quick=False, verbose=True):
    """Run the complete analysis of the paper and write all outputs to ``out``."""
    q = 10 if quick else 1
    tab, figd = os.path.join(out, "tables"), os.path.join(out, "figures")
    os.makedirs(tab, exist_ok=True)
    os.makedirs(figd, exist_ok=True)
    viz.set_style()
    t0 = time.time()

    def log(*x):
        if verbose:
            print(f"[{time.time() - t0:5.0f}s]", *x, flush=True)

    DATA = load_all()
    GR = {k: to_graph(v["rows"]) for k, v in DATA.items()}

    # Proposition 1: deterministic propagation equals the simulator for single failures
    for k in DATA:
        G, N = GR[k], DATA[k]["N"]
        sim = Simulator(G, N, p_exam=0.999999, p_cont=0.999999, p_elec=0.999999, exit_hazard=0, credit_cap=99, max_factor=4)
        for v in G:
            g = np.unique(sim.run(100, seed=1, force=(v, False))["grad_t"])
            assert len(g) == 1 and g[0] == completion_time(G, {v: 1}), (k, v)
    log("single-failure propagation agrees with the simulator for all curricula")

    # calibration: 2017 CSE curriculum -> 50 % attrition
    delta = calibrate(GR["MI-2017"], DATA["MI-2017"]["N"], target=0.50, n=20000 // q)
    P0 = params(delta)
    pd.Series(dict(delta=delta, **P0, **E.marginal_pass_rates(P0))).to_csv(os.path.join(tab, "calibration.csv"), header=["value"])
    log(f"calibration: p_exam={P0['p_exam']:.3f}, p_cont={P0['p_cont']:.3f}")

    # Table 1
    dfM = pd.DataFrame({k: metrics(GR[k], DATA[k]["N"]) for k in DATA}).T
    dfM.index.name = "curriculum"
    dfM.to_csv(os.path.join(tab, "table1_indicators.csv"))

    # Table 2, Figure 3, Table 6
    dfS = pd.DataFrame([dict(curr=k, scenario=s, **run_scenario(GR[k], DATA[k]["N"], P0, s,
                                                               (50000 if s == "base" else 20000) // q))
                        for k in DATA for s in SCENARIOS])
    dfS.to_csv(os.path.join(tab, "scenario_outcomes.csv"), index=False)
    log("scenarios done")

    # schedule-aware verification: tolerance profiles and deadline risk
    E.tolerance_table(DATA).to_csv(os.path.join(tab, "tolerance_profiles.csv"), index=False)
    E.risk_table(DATA, P0, n=200000 // q).to_csv(os.path.join(tab, "deadline_risk.csv"), index=False)
    E.milestone_table(DATA, P0, scenarios=dfS, n=200000 // q).to_csv(os.path.join(tab, "milestone_risk.csv"), index=False)
    log("tolerance profiles and deadline risk done")

    # variant experiments (Figure 2): schedule and prerequisites edited, schedule only, prerequisites only
    dfV = E.variant_experiment(DATA, P0, mode="both", n_students=10000 // q, seed=2026)
    dfV.to_csv(os.path.join(tab, "variant_experiment.csv"), index=False)
    R = within_programme_validity(dfV, list(viz.INDICATOR_LABELS))
    R.to_csv(os.path.join(tab, "metric_validity_spearman.csv"))
    VARS = {"both": dfV,
            "schedule": E.variant_experiment(DATA, P0, mode="schedule", n_students=10000 // q, seed=2027),
            "edges": E.variant_experiment(DATA, P0, mode="edges", n_students=10000 // q, seed=2028)}
    VARS["schedule"].to_csv(os.path.join(tab, "variant_experiment_schedule_only.csv"), index=False)
    VARS["edges"].to_csv(os.path.join(tab, "variant_experiment_prerequisites_only.csv"), index=False)
    pd.DataFrame({e: E.edit_statistics(d) for e, d in VARS.items()}).to_csv(os.path.join(tab, "variant_edit_statistics.csv"))
    inds = list(viz.INDICATOR_LABELS)
    cb = pd.concat([E.cluster_bootstrap(d, inds, ["within_N2", "mean_time", "attrition"], B=1000 // q).assign(experiment=e)
                    for e, d in VARS.items()])
    cb.to_csv(os.path.join(tab, "indicator_validity_clustered.csv"), index=False)
    E.per_base_correlations(dfV, inds, "within_N2").to_csv(os.path.join(tab, "per_base_correlations_within_N2.csv"))
    pd.concat([E.held_out_prediction(d, o).assign(experiment=e) for e, d in VARS.items()
               for o in ("within_N2", "mean_time", "attrition")]).to_csv(os.path.join(tab, "held_out_prediction.csv"), index=False)
    log("variant experiments done")

    # Figure 4
    dfI = birnbaum(GR["MI-2023"], 7, P0, n=20000 // q, seed=3)
    dfI.to_csv(os.path.join(tab, "importance_MI2023.csv"), index=False)
    E.importance_vs_centrality(GR["MI-2023"], 7, dfI, B=1000 // q).to_csv(
        os.path.join(tab, "importance_vs_centrality.csv"), index=False)
    log("importance done")

    # Table 3: re-scheduling search and verification
    _, hist = greedy_reschedule(DATA["MI-2023"]["rows"], 7, P0, n=20000 // q, verbose=verbose)

    def verify(rws, scn="base"):
        Gv = to_graph(rws)
        kw = {"p_override": credit_scaled(Gv, P0)} if scn == "credit_scaled" else {}
        sim = Simulator(Gv, 7, **P0, **kw)
        s = sim.summary(sim.run(100000 // q, seed=999))
        m = metrics(Gv, 7)
        return {**{k: s[k] for k in ["on_time", "within_N2", "attrition", "mean_time"]},
                **{k: m[k] for k in ["crit_N", "exp_crit_fail_N", "cut2_N2"]}}
    VER = []
    for scn in ["base", "credit_scaled"]:
        VER.append(dict(version="2026 edition (current)", scn=scn, **verify(DATA["MI-2023"]["rows"], scn)))
        VER.append(dict(version="2024 edition", scn=scn, **verify(DATA["MI-2023a"]["rows"], scn)))
        cum = []
        for i, mv in enumerate(hist):
            cum += mv
            VER.append(dict(version=f"step {i + 1}: " + "; ".join(f"{c} {a}->{b}" for c, a, b in mv), scn=scn,
                            **verify(apply_moves(DATA["MI-2023"]["rows"], cum), scn)))
    pd.DataFrame(VER).to_csv(os.path.join(tab, "proposal_verification.csv"), index=False)
    log("proposal verified")

    # Table 4: policy scenarios
    prop = apply_moves(DATA["MI-2023"]["rows"], sum(hist, []))

    def run_rows(rws, first_every=False, every=False, **kw):
        if every:
            kw["yearly"] = False
        sim = make_sim(to_graph(rws), 7, P0, first_every=first_every, **kw)
        s = sim.summary(sim.run(100000 // q, seed=999))
        return {k: s[k] for k in ["on_time", "within_N2", "attrition", "mean_time", "exit_first_semester",
                                  "exit_attempts", "exit_voluntary"]}
    cur = DATA["MI-2023"]["rows"]
    pd.DataFrame([dict(case="Current curriculum (2026 edition)", **run_rows(cur)),
                  dict(case="Re-scheduling proposal", **run_rows(prop)),
                  dict(case="Semester-1 courses offered every semester", **run_rows(cur, first_every=True)),
                  dict(case="Semester-1 deadline of four semesters", **run_rows(cur, first_sem_deadline=4)),
                  dict(case="Proposal and semester-1 courses every semester", **run_rows(prop, first_every=True)),
                  dict(case="All courses offered every semester", **run_rows(cur, every=True))]
                 ).to_csv(os.path.join(tab, "policy_MI2023.csv"), index=False)
    log("policy scenarios done")

    # interventions with an explicit cost: extra offerings and random re-scheduling
    ref, single, bud = E.extra_offerings(DATA, P0, n=20000 // q, n_random=20)
    single.to_csv(os.path.join(tab, "extra_offerings_single.csv"), index=False)
    bud.assign(ref_within_N2=ref["within_N2"], ref_attrition=ref["attrition"]).to_csv(
        os.path.join(tab, "extra_offerings_budget.csv"), index=False)
    E.random_rescheduling(DATA, P0, n=20000 // q).to_csv(os.path.join(tab, "random_rescheduling.csv"), index=False)
    log("interventions done")

    # competing outcomes by semester
    cr = E.competing_risks(DATA, P0, n=50000 // q)
    cr.to_csv(os.path.join(tab, "competing_risks.csv"), index=False)

    # calibration robustness: recalibrated Latin-hypercube parameter vectors
    E.calibration_robustness(DATA, n_vectors=30, n_cal=5000 // q, n_sim=10000 // q).to_csv(
        os.path.join(tab, "calibration_robustness.csv"), index=False)
    log("calibration robustness done")

    # figures
    tol = pd.read_csv(os.path.join(tab, "tolerance_profiles.csv"))
    viz.plot_network(GR["MI-2023"], 7, out=figd)
    viz.plot_validity_clustered(cb, out=figd)
    viz.plot_old_new(dfS, out=figd)
    viz.plot_importance(dfI, out=figd)
    viz.plot_competing(cr, out=figd)
    viz.plot_tolerance(tol, ORDER, LABELS, out=figd)

    # LaTeX rows of Tables 1, 2 and 6
    base = dfS[dfS.scenario == "base"].set_index("curr")
    with open(os.path.join(tab, "latex_table_rows.tex"), "w") as f:
        f.write("% Table 1\n")
        for k in ORDER:
            m = dfM.loc[k]
            f.write(f"{LABELS[k]} & {DATA[k]['N']} & {int(m.courses)} & {int(m['items'] - m.courses)} & {int(m.edges)} & "
                    f"{int(m.chain)} & {int(m.complexity)} & {int(m.width)} & {int(m.disjoint_paths)} & "
                    f"{m.mean_safety:.2f} & {int(m.crit_N)} & {int(m.cut2_N2)} \\\\\n")
        f.write("% Table 2\n")
        for k in ORDER:
            b = base.loc[k]
            f.write(f"{LABELS[k]} & {100 * b.on_time:.1f} & {100 * b.within_N2:.1f} & {100 * b.attrition:.1f} & "
                    f"{b.mean_time:.2f} & {100 * b.exit_first_semester:.1f} & {100 * b.exit_attempts:.1f} & "
                    f"{100 * (b.exit_credit_filter + b.exit_time_limit):.1f} & {100 * b.exit_voluntary:.1f} \\\\\n")
        f.write("% Table 6: 2023 minus 2017 (pp); attrition CSE CS BI EE EI | within N+2 CSE CS BI EE EI\n")
        for s in SCENARIOS:
            t = dfS[dfS.scenario == s].set_index("curr")
            d = [100 * (t.loc[b, o] - t.loc[a, o]) for o in ("attrition", "within_N2") for a, b in PAIRS]
            f.write(s + " & " + " & ".join(f"{x:+.1f}" for x in d) + " \\\\\n")
    log("all outputs written to", out)
    return dict(P=P0, indicators=dfM, scenarios=dfS, variants=dfV, validity=R, importance=dfI, proposal=hist)
