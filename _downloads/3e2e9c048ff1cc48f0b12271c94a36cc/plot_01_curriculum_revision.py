"""
Before and after the 2023 revision
==================================

Simulated attrition and graduation within N+2 semesters for the 2017 and 2023 curricula
of five programmes, under identical pass probabilities. The paper uses 50,000 students
per curriculum; this example uses 10,000.
"""
import pandas as pd
import periodnet as pn

rows = []
for old, new in pn.PAIRS:
    for k in (old, new):
        r, N = pn.load_curriculum(k)
        G = pn.to_graph(r)
        sim = pn.Simulator(G, N, **pn.PAPER_PARAMS)
        rows.append(dict(curr=k, scenario="base", **sim.summary(sim.run(10000, seed=7))))
        sim = pn.Simulator(G, N, **pn.PAPER_PARAMS, p_override=pn.credit_scaled(G, pn.PAPER_PARAMS))
        rows.append(dict(curr=k, scenario="credit_scaled", **sim.summary(sim.run(10000, seed=7))))
dfS = pd.DataFrame(rows)
dfS[dfS.scenario == "base"].set_index("curr")[["within_N2", "attrition", "exit_first_semester"]].round(3)

# %%
pn.viz.set_style()
fig = pn.viz.plot_old_new(dfS)
