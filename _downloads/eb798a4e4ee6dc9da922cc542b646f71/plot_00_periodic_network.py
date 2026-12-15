"""
A periodic precedence network from scratch
==========================================

The method does not depend on courses. Any set of interdependent tasks that can be
completed only in recurring windows, may fail and be repeated, and must meet a
deadline fits the same model. This stylised release pipeline has weekly windows:
code review every week, test-lab slots every second week and a change board that
meets every fourth week. The pipeline is planned to finish in week 8.
"""
import periodnet as pn

tasks = {
    "spec":        {"start": 1, "period": 1, "p": 0.95},
    "code":        {"start": 2, "period": 1, "p": 0.90},
    "review":      {"start": 3, "period": 1, "p": 0.85},
    "lab test":    {"start": 4, "period": 2, "p": 0.80},
    "docs":        {"start": 4, "period": 1, "p": 0.95},
    "board":       {"start": 5, "period": 4, "p": 0.90},
    "pilot":       {"start": 6, "period": 2, "p": 0.85},
    "release":     {"start": 8, "period": 2, "p": 0.95},
}
edges = [("spec", "code"), ("code", "review"), ("review", "lab test"), ("code", "docs"),
         ("lab test", "board"), ("docs", "board"), ("board", "pilot"), ("pilot", "release")]
G = pn.network(tasks, edges)
N = pn.completion_time(G, {})
print("planned completion: week", N, "| common period L =", pn.common_period(G))

# %%
# Failure tolerance for the planned deadline and for a deadline one common period later.
# The plan is tight: at week 8 every task is critical. Four extra weeks absorb any single
# failure, as the common-period result guarantees, but the change board still tolerates
# only one rejection, because the next meeting is four weeks away.
for H in (N, N + pn.common_period(G)):
    print(f"deadline week {H}:", pn.tolerated_failures(G, H), "| critical:", pn.critical_items(G, H))

# %%
# A milestone: the board decision must be available by week 6. The board and every task
# upstream of it lose their tolerance, while the pilot and the release keep theirs.
print(pn.tolerated_failures(G, N + 4, deadlines={"board": 6}))

# %%
# Exact probability of missing the deadline in the simplified model (task success
# probabilities from the ``p`` attribute, ability spread switched off).
import matplotlib.pyplot as plt

pn.viz.set_style()
P = dict(p_exam=0.8, p_cont=0.9, p_elec=0.9)
Hs = list(range(N, N + 9))
risk = [pn.simplified_deadline_risk(G, H, P, ability_sd=1e-9, n=100000)[0] for H in Hs]
fig, ax = plt.subplots(figsize=(5, 3))
ax.step(Hs, risk, where="mid", color="#C44E00")
ax.set_xlabel("deadline (week)")
ax.set_ylabel("probability of missing it")
ax.set_ylim(0, 1)
