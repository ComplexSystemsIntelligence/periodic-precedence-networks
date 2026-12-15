"""
What the indicators reveal
==========================

The paper edits each base curriculum 60 times in three experiments: the schedule only,
the prerequisites only, or both. Every indicator is correlated with the simulated
outcomes within base plans, with 95% cluster-bootstrap intervals over base plans. The
full experiments (3 x 610 plans, 10,000 students each) run with ``periodnet reproduce``;
here we read the stored results.
"""
import os

import pandas as pd
import periodnet as pn

local = os.path.join("..", "..", "results", "tables", "indicator_validity_clustered.csv")
url = ("https://raw.githubusercontent.com/ComplexSystemsIntelligence/periodic-precedence-networks/main/"
       "results/tables/indicator_validity_clustered.csv")
CB = pd.read_csv(local if os.path.exists(local) else url)
CB[CB.outcome == "within_N2"].pivot_table(index="indicator", columns="experiment", values="rho").round(2)

# %%
# Calendar-aware indicators track timely completion in all three experiments; the
# structural ones cannot respond when only the schedule changes. Attrition follows the
# number of first-semester examinations.
pn.viz.set_style()
fig = pn.viz.plot_validity_clustered(CB)
