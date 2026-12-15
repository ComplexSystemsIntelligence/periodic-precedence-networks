"""
Which courses matter
====================

The Birnbaum importance of a course is the difference in an outcome between students
who pass and students who fail its first enrolment (common random numbers). Two kinds
of critical courses appear: zero-float courses delay graduation, first-semester gateway
courses drive attrition.
"""
import periodnet as pn

rows, N = pn.load_curriculum("MI-2023")
G = pn.to_graph(rows)
imp = pn.birnbaum(G, N, pn.PAPER_PARAMS, n=4000)
imp[["name", "sem", "float_N", "block", "IB_N2", "IB_attr"]].head(10).round(3)

# %%
pn.viz.set_style()
fig = pn.viz.plot_importance(imp)
