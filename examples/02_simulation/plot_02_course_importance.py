"""
Which courses matter
====================

The Birnbaum importance of a course is the difference in an outcome between students
who pass and students who fail its first enrolment (common random numbers). Two kinds
of critical courses appear: zero-float courses delay graduation, first-semester gateway
courses drive attrition.
"""
import curfloat as cf

rows, N = cf.load_curriculum("MI-2023")
G = cf.to_graph(rows)
imp = cf.birnbaum(G, N, cf.PAPER_PARAMS, n=4000)
imp[["name", "sem", "float_N", "block", "IB_N2", "IB_attr"]].head(10).round(3)

# %%
cf.viz.set_style()
fig = cf.viz.plot_importance(imp)
