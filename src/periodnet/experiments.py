"""Verification, robustness and intervention experiments of the paper.

Every function takes the bundled curricula (``load_all()``) and calibrated pass
probabilities and returns DataFrames; :func:`periodnet.reproduce.run` writes them to
``results/tables``."""
import random

import numpy as np
import pandas as pd
from scipy import stats

from .structure import to_graph
from .schedule import tolerated_failures, critical_items, floats
from .metrics import metrics, pass_prob
from .simulate import Simulator, params, credit_scaled, calibrate
from .design import first_year_load, variant, signature, apply_moves, random_swaps
from .risk import deadline_risk_table, milestone_risk
from .datasets import PAIRS

__all__ = ["tolerance_table", "risk_table", "variant_experiment", "edit_statistics", "per_base_correlations",
           "cluster_bootstrap", "held_out_prediction", "calibration_robustness", "marginal_pass_rates",
           "competing_risks", "extra_offerings", "random_rescheduling", "importance_vs_centrality",
           "milestone_table", "FEATURE_SETS"]

#: equal-size feature sets compared in the held-out experiment
FEATURE_SETS = {
    "structural": ["complexity", "chain", "edges"],
    "pass-rate weighted": ["passability", "cpa_expected", "complexity_norm"],
    "calendar-aware": ["exp_crit_fail_N", "cut2_N2", "mean_float_N"],
}


def tolerance_table(DATA):
    """Share of items and credits that tolerate 0, 1 or 2+ failures alone, H = N and N + 2."""
    out = []
    for k, d in DATA.items():
        G, N = to_graph(d["rows"]), d["N"]
        cred = {v: G.nodes[v]["credit"] for v in G}
        tot = sum(cred.values())
        for lab, H in (("N", N), ("N+2", N + 2)):
            K = tolerated_failures(G, H)
            row = dict(curriculum=k, horizon=lab)
            for t, sel in (("0", lambda x: x <= 0), ("1", lambda x: x == 1), ("2+", lambda x: x >= 2)):
                vs = [v for v in G if sel(K[v])]
                row[f"items_{t}"] = len(vs)
                row[f"credit_share_{t}"] = sum(cred[v] for v in vs) / tot
            out.append(row)
    return pd.DataFrame(out)


def risk_table(DATA, P, n=200000, seed=0):
    """Closed-form indicators against the simplified-model deadline risk."""
    return pd.DataFrame([dict(curriculum=k, **deadline_risk_table(to_graph(d["rows"]), d["N"], P, n=n, seed=seed))
                         for k, d in DATA.items()])


def variant_experiment(DATA, P, mode="both", n_variants=60, n_students=10000, seed=2026, sim_seed=5, **simkw):
    """Random variants of each base curriculum (except MI-2023a) with indicators,
    first-year load, simulated outcomes, edit log and distance from the base."""
    rng = random.Random(seed)
    out = []
    for k in [k for k in DATA if k != "MI-2023a"]:
        base, N = DATA[k]["rows"], DATA[k]["N"]
        bsem = {r["id"]: r["sem"] for r in base}
        bedge = {(p, r["id"]) for r in base for p in r["prereq"]}
        seen = set()
        for j in range(n_variants + 1):
            log = {}
            if j == 0:
                rows, m = base, 0
            else:
                m = rng.randint(1, 20)
                rows = variant(base, N, rng, m, mode=mode, log=log)
            sig = signature(rows)
            dup = sig in seen
            seen.add(sig)
            G = to_graph(rows)
            met = metrics(G, N, **{q: P[q] for q in ("p_exam", "p_cont", "p_elec")})
            sim = Simulator(G, N, **P, **simkw)
            edges = {(p, r["id"]) for r in rows for p in r["prereq"]}
            out.append(dict(base=k, variant=j, nmoves=m, duplicate=dup,
                            moved_courses=sum(r["sem"] != bsem[r["id"]] for r in rows),
                            edge_changes=len(edges ^ bedge), **log, **first_year_load(rows), **met,
                            **sim.summary(sim.run(n_students, seed=sim_seed))))
    return pd.DataFrame(out).fillna({c: 0 for c in ("move_tried", "move_done", "add_tried", "add_done",
                                                    "remove_tried", "remove_done")})


def edit_statistics(dfV):
    """Edit attempts and acceptances, duplicates and distances per experiment."""
    cols = [c for c in dfV.columns if c.endswith("_tried") or c.endswith("_done")]
    v = dfV[dfV.variant > 0]
    s = v[cols].sum()
    return pd.Series(dict(variants=len(v), duplicates=int(v.duplicate.sum()),
                          mean_moved_courses=v.moved_courses.mean(), mean_edge_changes=v.edge_changes.mean(), **s))


def _centered(dfV, cols):
    return dfV[cols] - dfV.groupby("base")[cols].transform("mean")


def per_base_correlations(dfV, indicators, outcome):
    """Spearman correlation within each base curriculum (61 plans each)."""
    out = {}
    for b, d in dfV.groupby("base", sort=False):
        out[b] = {m: stats.spearmanr(d[m], d[outcome])[0] if (d[m].max() - d[m].min()) > 1e-9 else np.nan
                  for m in indicators}
    return pd.DataFrame(out).T


def cluster_bootstrap(dfV, indicators, outcomes, B=1000, seed=0):
    """Pooled within-base Spearman correlation with a bootstrap over base curricula
    (whole clusters are resampled), plus the median of the per-base correlations."""
    rng = np.random.default_rng(seed)
    bases = list(dfV.base.unique())
    cols = list(indicators) + list(outcomes)
    W = _centered(dfV, cols)
    W["base"] = dfV.base.values
    groups = {b: W[W.base == b] for b in bases}
    res = []
    for o in outcomes:
        pb = per_base_correlations(dfV, indicators, o)
        for m in indicators:
            if W[m].abs().max() < 1e-9:      # indicator not changed by this kind of edit
                res.append(dict(indicator=m, outcome=o, rho=np.nan, lo=np.nan, hi=np.nan, per_base_median=np.nan,
                                per_base_min=np.nan, per_base_max=np.nan))
                continue
            est = stats.spearmanr(W[m], W[o])[0]
            bs = []
            for _ in range(B):
                d = pd.concat([groups[b] for b in rng.choice(bases, len(bases))])
                bs.append(stats.spearmanr(d[m], d[o])[0])
            res.append(dict(indicator=m, outcome=o, rho=est, lo=np.nanpercentile(bs, 2.5),
                            hi=np.nanpercentile(bs, 97.5), per_base_median=pb[m].median(),
                            per_base_min=pb[m].min(), per_base_max=pb[m].max()))
    return pd.DataFrame(res)


def held_out_prediction(dfV, outcome, feature_sets=None, programme_of=lambda b: b.split("-")[0]):
    """Leave-one-programme-out and leave-one-base-out prediction of the within-base
    deviation of an outcome from equal-size feature sets (ordinary least squares on
    within-base centred, standardised features; no information from the held-out
    plans enters the fit). Scores: Spearman correlation and mean absolute error on the
    held-out plans, averaged over held-out bases."""
    feature_sets = FEATURE_SETS if feature_sets is None else feature_sets
    sets = dict(feature_sets)
    sets["structural + calendar-aware"] = feature_sets["structural"] + feature_sets["calendar-aware"]
    allf = sorted({f for fs in sets.values() for f in fs})
    C = _centered(dfV, allf + [outcome])
    C["base"] = dfV.base.values
    C["prog"] = [programme_of(b) for b in dfV.base]
    out = []
    for scheme, key in (("leave one programme out", "prog"), ("leave one base plan out", "base")):
        for name, fs in sets.items():
            rhos, maes = [], []
            for g in C[key].unique():
                tr, te = C[C[key] != g], C[C[key] == g]
                mu, sd = tr[fs].mean(), tr[fs].std().replace(0, 1)
                X = np.c_[np.ones(len(tr)), (tr[fs] - mu) / sd]
                beta = np.linalg.lstsq(X, tr[outcome].values, rcond=None)[0]
                for b, d in te.groupby("base"):
                    pred = np.c_[np.ones(len(d)), (d[fs] - mu) / sd] @ beta
                    rhos.append(stats.spearmanr(pred, d[outcome])[0])
                    maes.append(np.mean(np.abs(pred - d[outcome].values)))
            out.append(dict(scheme=scheme, features=name, outcome=outcome, spearman=np.nanmean(rhos),
                            spearman_min=np.nanmin(rhos), mae=np.mean(maes)))
    return pd.DataFrame(out)


def marginal_pass_rates(P, ability_sd=1.0):
    """Pass probability at reference ability and averaged over the ability distribution."""
    x, w = np.polynomial.hermite_e.hermegauss(60)
    w = w / w.sum()
    out = {}
    for k in ("p_exam", "p_cont"):
        lp = np.log(P[k] / (1 - P[k]))
        out[k + "_theta0"] = P[k]
        out[k + "_marginal"] = float(np.sum(w / (1 + np.exp(-(lp + ability_sd * x)))))
    return out


def calibration_robustness(DATA, n_vectors=30, seed=7, n_cal=5000, n_sim=10000, target=0.50):
    """Latin-hypercube sample of model parameters; for each vector the joint logit
    shift is recalibrated so that MI-2017 loses ``target`` of its entrants, then the
    2017 and 2023 curricula of every programme are simulated."""
    rng = np.random.default_rng(seed)
    names = ["gap", "ability_sd", "exit_hazard", "credit_cap", "max_enrol", "credit_scaled"]
    lo = np.array([0.4, 0.5, 0.0, 33, 2, 0])
    hi = np.array([1.4, 1.5, 0.2, 45, 4.999, 1])
    u = (np.argsort(rng.random((len(names), n_vectors)), axis=1).T + rng.random((n_vectors, len(names)))) / n_vectors
    X = lo + u * (hi - lo)
    out = []
    G17, N17 = to_graph(DATA["MI-2017"]["rows"]), DATA["MI-2017"]["N"]
    for i, x in enumerate(X):
        prm = dict(zip(names, x))
        kw = dict(ability_sd=float(prm["ability_sd"]), exit_hazard=float(prm["exit_hazard"]),
                  credit_cap=int(round(prm["credit_cap"])), max_enrol=int(np.floor(prm["max_enrol"])))
        scaled = prm["credit_scaled"] >= 0.5
        base_exam = 0.70
        base_cont = float(1 / (1 + np.exp(-(np.log(base_exam / (1 - base_exam)) + prm["gap"]))))

        def P_of(delta):
            return params(delta, base_exam=base_exam, base_cont=base_cont)

        lo_d, hi_d = -1.0, 3.5
        for _ in range(12):
            mid = (lo_d + hi_d) / 2
            Pm = P_of(mid)
            ov = credit_scaled(G17, Pm) if scaled else None
            s = Simulator(G17, N17, **Pm, p_override=ov, **kw)
            if s.summary(s.run(n_cal, seed=11))["attrition"] > target:
                lo_d = mid
            else:
                hi_d = mid
        P = P_of((lo_d + hi_d) / 2)
        row = dict(vector=i, **{k: float(v) for k, v in prm.items()}, scaled=scaled, **P,
                   **marginal_pass_rates(P, kw["ability_sd"]))
        for old, new in PAIRS:
            res = {}
            for k in (old, new):
                G, N = to_graph(DATA[k]["rows"]), DATA[k]["N"]
                s = Simulator(G, N, **P, p_override=credit_scaled(G, P) if scaled else None, **kw)
                res[k] = s.summary(s.run(n_sim, seed=7))
            prog = old.split("-")[0]
            row[f"{prog}_d_attr"] = res[new]["attrition"] - res[old]["attrition"]
            row[f"{prog}_d_N2"] = res[new]["within_N2"] - res[old]["within_N2"]
        out.append(row)
    return pd.DataFrame(out)


def competing_risks(DATA, P, n=50000, seed=7):
    """Cumulative graduation R(t) and exit A(t) of entrants by semester t."""
    out = []
    for k, d in DATA.items():
        G, N = to_graph(d["rows"]), d["N"]
        r = Simulator(G, N, **P).run(n, seed=seed)
        g, ex = r["grad_t"], r["exit_t"]
        for t in range(1, 2 * N + 1):
            out.append(dict(curriculum=k, N=N, semester=t, graduated=float(np.mean((g > 0) & (g <= t))),
                            exited=float(np.mean((ex > 0) & (ex <= t)))))
    return pd.DataFrame(out)


def extra_offerings(DATA, P, key="MI-2023", n=20000, seed=13, budgets=(1, 2, 3, 4), n_random=20):
    """Single extra offerings (course taught in every semester) for every compulsory
    course, then budgets of k extra offerings chosen by the single-action ranking, by
    a criticality heuristic, among first-semester courses, and at random."""
    rows, N = DATA[key]["rows"], DATA[key]["N"]
    G = to_graph(rows)
    comp = [v for v in G if not G.nodes[v].get("elective")]

    def ev(offer):
        s = Simulator(G, N, **P, offer_every=offer)
        return s.summary(s.run(n, seed=seed))
    ref = ev(None)
    single = []
    for v in comp:
        r = ev([v])
        single.append(dict(id=v, name=G.nodes[v]["name"][:50], sem=G.nodes[v]["sem"],
                           d_N2=r["within_N2"] - ref["within_N2"], d_attr=r["attrition"] - ref["attrition"]))
    single = pd.DataFrame(single)
    single["gain"] = single.d_N2 - single.d_attr
    single = single.sort_values("gain", ascending=False).reset_index(drop=True)
    crit = set(critical_items(G, N))
    pexam = {v: pass_prob(G, v, P["p_exam"], P["p_cont"], P["p_elec"]) for v in comp}
    heur = sorted(comp, key=lambda v: (v not in crit, pexam[v], -G.nodes[v]["sem"]))
    first = sorted([v for v in comp if G.nodes[v]["sem"] == 1], key=lambda v: pexam[v])
    rng = random.Random(seed)
    bud = []
    for k in budgets:
        for lab, chosen in (("single-action ranking", list(single.id[:k])), ("zero-float, hardest first", heur[:k]),
                            ("first semester, hardest first", first[:k])):
            r = ev(chosen)
            bud.append(dict(budget=k, policy=lab, courses=";".join(chosen), d_N2=r["within_N2"] - ref["within_N2"],
                            d_attr=r["attrition"] - ref["attrition"]))
        rs = [ev(rng.sample(comp, k)) for _ in range(n_random)]
        bud.append(dict(budget=k, policy="random", courses="",
                        d_N2=float(np.mean([r["within_N2"] for r in rs]) - ref["within_N2"]),
                        d_attr=float(np.mean([r["attrition"] for r in rs]) - ref["attrition"]),
                        d_N2_sd=float(np.std([r["within_N2"] for r in rs])),
                        d_attr_sd=float(np.std([r["attrition"] for r in rs]))))
    return ref, single, pd.DataFrame(bud)


def random_rescheduling(DATA, P, key="MI-2023", k=3, draws=30, n=20000, seed=999, rseed=31):
    """Outcomes of ``draws`` random sets of k admissible changes (moves or swaps)."""
    rows, N = DATA[key]["rows"], DATA[key]["N"]
    rng = random.Random(rseed)
    out = []
    for i in range(draws):
        r2, hist = random_swaps(rows, N, rng, k)
        G = to_graph(r2)
        s = Simulator(G, N, **P)
        res = s.summary(s.run(n, seed=seed))
        out.append(dict(draw=i, changes=len(hist), crit_N=len(critical_items(G, N)), **{
            q: res[q] for q in ("on_time", "within_N2", "attrition", "mean_time")}))
    return pd.DataFrame(out)


def importance_vs_centrality(G, N, imp, B=1000, seed=0):
    """Spearman correlation between the simulated importance of the courses (output of
    :func:`periodnet.birnbaum`) and network centralities, with bootstrap intervals over
    courses. Centralities: out- and in-degree, betweenness, PageRank on the reversed
    graph (prerequisites inherit the weight of their successors), blocking and delay
    factors and their sum, the negative float for on-time completion, and a
    first-semester indicator."""
    import networkx as nx
    ids = list(imp["id"])
    F = floats(G, N)
    bt = nx.betweenness_centrality(G)
    pr = nx.pagerank(G.reverse(copy=True))
    C = pd.DataFrame({
        "out-degree": [G.out_degree(v) for v in ids],
        "in-degree": [G.in_degree(v) for v in ids],
        "betweenness": [bt[v] for v in ids],
        "PageRank (reversed)": [pr[v] for v in ids],
        "blocking factor": list(imp["block"]),
        "delay factor": list(imp["delay"]),
        "structural complexity": list(imp["block"] + imp["delay"]),
        "negative float": [-F[v] for v in ids],
        "first semester": [int(G.nodes[v]["sem"] == 1) for v in ids],
    })
    rng = np.random.default_rng(seed)
    out = []
    for o in ("IB_N2", "IB_attr"):
        y = imp[o].values
        for c in C:
            x = C[c].values
            rho = stats.spearmanr(x, y)[0]
            bs = []
            for _ in range(B):
                i = rng.integers(0, len(y), len(y))
                if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0:
                    bs.append(stats.spearmanr(x[i], y[i])[0])
            out.append(dict(outcome=o, indicator=c, rho=rho, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5)))
    return pd.DataFrame(out)


def milestone_table(DATA, P, scenarios=None, deadline=3, n=200000):
    """First-semester rule as a milestone: tolerance of the milestone courses and the
    simplified-model probability of missing the milestone, under yearly offering and
    with the milestone courses offered in every period. ``scenarios`` (optional, the
    scenario_outcomes table) adds the simulated first-semester dismissals."""
    from .schedule import start
    out = []
    for k, d in DATA.items():
        G = to_graph(d["rows"])
        ms = {v: deadline for v in G if start(G, v) == 1 and not G.nodes[v].get("elective")}
        r = milestone_risk(G, P, ms, n=n)
        G2 = G.copy()
        for v in ms:
            G2.nodes[v]["period"] = 1
        r2 = milestone_risk(G2, P, ms, n=n)
        row = dict(curriculum=k, milestone_courses=len(ms), tolerance_min=r["min_tolerance"],
                   tolerance_max=r["max_tolerance"], risk=r["risk"], risk_se=r["risk_se"],
                   tolerance_every=r2["min_tolerance"], risk_every=r2["risk"])
        if scenarios is not None:
            b = scenarios[(scenarios.scenario == "base") & (scenarios.curr == k)].iloc[0]
            row.update(sim_first_semester_exits=b["exit_first_semester"], sim_attrition=b["attrition"])
        out.append(row)
    return pd.DataFrame(out)
