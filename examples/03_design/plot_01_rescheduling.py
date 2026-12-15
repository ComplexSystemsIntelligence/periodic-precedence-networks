"""
Re-scheduling for float
=======================

Admissible changes keep every prerequisite and every semester within 30 +/- 3 credits.
The paper's greedy search (20,000 students per candidate) accepted three swaps for the
computer science engineering curriculum. Here we apply them and compare the zero-float
courses and the simulated outcomes; ``pn.greedy_reschedule`` runs the search itself.
"""
import pandas as pd
import periodnet as pn

rows, N = pn.load_curriculum("MI-2023")
swaps = [[("MISAB254ZF", 3, 4), ("MIVIB256SF", 4, 3)],     # Python programming <-> Computer networks I
         [("MISAB223RF", 4, 6), ("MIVIB254MV", 6, 4)],     # System development methods <-> Mobile robotics
         [("MIMAB244DI", 2, 4), ("MISAB244OK", 4, 2)]]     # Discrete mathematics <-> Operating systems
table, cum = {}, []
table["current"] = pn.analyse(rows, N, n=20000)["value"]
for i, s in enumerate(swaps, 1):
    cum += s
    table[f"step {i}"] = pn.analyse(pn.apply_moves(rows, cum), N, n=20000)["value"]
pd.DataFrame(table).loc[["crit_N", "cut2_N2", "on_time", "within_N2", "attrition", "mean_time"]].round(3)

# %%
# The first swap undoes the 2026 amendment that moved Computer networks I to semester 4.
G0, G1 = pn.to_graph(rows), pn.to_graph(pn.apply_moves(rows, swaps[0]))
print("critical before:", sorted(set(pn.critical_items(G0, N)) - set(pn.critical_items(G1, N))))

# %%
# A quick version of the search itself (fewer students per candidate, one step).
_, accepted = pn.greedy_reschedule(rows, N, pn.PAPER_PARAMS, steps=1, n=3000)
print("first accepted change:", accepted)
