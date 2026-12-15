"""
Before and after the 2023 revision
==================================

Simulated attrition and graduation within N+2 semesters for the 2017 and 2023 curricula
of five programmes, under identical pass probabilities. The paper uses 50,000 students
per curriculum; this example uses 10,000.
"""
import pandas as pd
import curfloat as cf

rows = []
for old, new in cf.PAIRS:
    for k in (old, new):
        r, N = cf.load_curriculum(k)
        G = cf.to_graph(r)
        sim = cf.Simulator(G, N, **cf.PAPER_PARAMS)
        rows.append(dict(curr=k, scenario="base", **sim.summary(sim.run(10000, seed=7))))
        sim = cf.Simulator(G, N, **cf.PAPER_PARAMS, p_override=cf.credit_scaled(G, cf.PAPER_PARAMS))
        rows.append(dict(curr=k, scenario="credit_scaled", **sim.summary(sim.run(10000, seed=7))))
dfS = pd.DataFrame(rows)
dfS[dfS.scenario == "base"].set_index("curr")[["within_N2", "attrition", "exit_first_semester"]].round(3)

# %%
cf.viz.set_style()
fig = cf.viz.plot_old_new(dfS)
