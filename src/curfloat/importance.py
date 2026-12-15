"""Importance of individual courses as coupled interventions on the first enrolment.

For course v the simulation is run twice with the same random numbers (common random
numbers keyed by student and semester): once with do(first enrolment of v passes) and
once with do(first enrolment of v fails). Students who never enrol in v follow
identical paths in both runs. The entrant-level contrast is an intent-to-intervene
effect; dividing by the share of entrants who reach v gives the effect among those who
reach it. Paired differences give standard errors."""
import numpy as np
import pandas as pd

from .schedule import floats
from .structure import delay_blocking
from .simulate import Simulator

__all__ = ["birnbaum"]


def _outcomes(res, N):
    g = res["grad_t"]
    return dict(N2=((g > 0) & (g <= N + 2)).astype(float), on=((g > 0) & (g <= N)).astype(float),
                attr=(g < 0).astype(float))


def birnbaum(G, N, P, n=20000, seed=3, H=None, **kw):
    """Coupled first-enrolment contrasts for every compulsory course.

    Columns: ``IB_N2`` (graduation within N+2), ``IB_on`` (on time) and ``IB_attr``
    (attrition, sign reversed so that larger means more important), each with a
    standard error ``*_se``; ``reach`` (share of entrants who enrol in the course) and
    ``IB_N2_reached``/``IB_attr_reached`` (effects among those who reach it).
    """
    sim = Simulator(G, N, **P, **kw)
    F = floats(G, N if H is None else H)
    dly, blk = delay_blocking(G)
    out = []
    for v in G:
        if G.nodes[v].get("elective"):
            continue
        rp = sim.run(n, seed=seed, force=(v, True))
        rf = sim.run(n, seed=seed, force=(v, False))
        op, of = _outcomes(rp, N), _outcomes(rf, N)
        d = {k: op[k] - of[k] for k in op}
        d["attr"] = -d["attr"]
        reach = float(np.mean(rp["reached"] | rf["reached"]))
        row = dict(id=v, name=G.nodes[v]["name"][:60], sem=G.nodes[v]["sem"], credit=G.nodes[v]["credit"],
                   exam=G.nodes[v].get("exam"), float_N=F[v], delay=dly[v], block=blk[v], reach=reach)
        for key, lab in (("N2", "IB_N2"), ("on", "IB_on"), ("attr", "IB_attr")):
            row[lab] = float(d[key].mean())
            row[lab + "_se"] = float(d[key].std(ddof=1) / np.sqrt(n))
        row["IB_N2_reached"] = row["IB_N2"] / reach if reach > 0 else np.nan
        row["IB_attr_reached"] = row["IB_attr"] / reach if reach > 0 else np.nan
        out.append(row)
    return pd.DataFrame(out).sort_values("IB_N2", ascending=False).reset_index(drop=True)
