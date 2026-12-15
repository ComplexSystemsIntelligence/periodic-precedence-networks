"""
Float and critical courses of a curriculum
==========================================

The float of a course is the number of semesters its completion can slip without
delaying graduation. Because a failed compulsory course can only be retaken when it is
offered again (once a year), a course whose float is smaller than its offering period
is *critical*: a single failure delays the degree. This example computes these
quantities for the computer science engineering curriculum of the University of
Pannonia (2023 curriculum, 2026 edition).
"""
import pandas as pd
import periodnet as pn

rows, N = pn.load_curriculum("MI-2023")
G = pn.to_graph(rows)
print(f"{G.number_of_nodes()} items, {G.number_of_edges()} prerequisite links, {N} semesters")

# %%
# Safety time of the prerequisite edges: semesters between the two courses that the
# precedence does not need. A yearly retake fits only if the safety time is at least 2.
st = pn.safety_times(G)
pd.Series(st).value_counts().sort_index().rename("edges").to_frame()

# %%
# Float for on-time completion (horizon N) and the critical courses.
F = pn.floats(G, N)
crit = pn.critical_items(G, N)
pd.DataFrame([dict(course=G.nodes[v]["name"][:45], semester=G.nodes[v]["sem"], float=F[v]) for v in crit]
             ).sort_values("semester")

# %%
# The critical set is exactly the set of minimal cut sets of order one for the event
# "degree completed by semester N". Pairs of non-critical courses whose joint failure
# delays graduation beyond N+2 semesters are the cut sets of order two.
cs = pn.cut_sets(G, N + 2)
print("order-1 cut sets (N+2):", len(cs[1]), " order-2 cut sets:", len(cs[2]) + len(cs["2x"]))

# %%
# The network drawn by recommended semester; orange courses have zero float.
pn.viz.set_style()
fig = pn.viz.plot_network(G, N)

# %%
# All indicators of the paper in one call.
pd.Series(pn.metrics(G, N)).round(3).to_frame("value")
