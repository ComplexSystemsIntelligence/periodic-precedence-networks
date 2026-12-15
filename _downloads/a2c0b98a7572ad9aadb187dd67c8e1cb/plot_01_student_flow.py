"""
Simulating a cohort
===================

Students enrol in every course that is offered, whose recommended semester has come and
whose prerequisites are passed. Each enrolment succeeds with a probability that depends
on the assessment type and on the student's latent ability. The rules of the University
of Pannonia apply: three failed enrolments of a course, the first-semester courses not
passed by the end of semester 3, fewer than 75 credits by the end of semester 5, or
twice the nominal length end the studentship.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import periodnet as pn

rows, N = pn.load_curriculum("MI-2023")
G = pn.to_graph(rows)
sim = pn.Simulator(G, N, **pn.PAPER_PARAMS)
res = sim.run(20000, seed=7)
pd.Series(sim.summary(res)).round(3).to_frame("share / semesters")

# %%
# Semester of graduation and the causes of attrition.
pn.viz.set_style()
g, cause = res["grad_t"], res["cause"]
fig, axs = plt.subplots(1, 2, figsize=(7, 2.8))
t = np.arange(N, 2 * N + 1)
axs[0].bar(t, [(g == k).mean() for k in t], color="#3b6ea8")
axs[0].axvline(N + 2.5, color="k", lw=0.6, ls=":")
axs[0].set_xlabel("semester of graduation"); axs[0].set_ylabel("share of entrants")
causes = pd.Series(cause[g < 0]).value_counts() / len(g)
axs[1].barh(causes.index, causes.values, color="#c44e00")
axs[1].set_xlabel("share of entrants"); axs[1].set_title("exit causes", loc="left")
fig.tight_layout()

# %%
# The first-semester rule and yearly offering interact: re-offering the
# first-semester courses every semester gives a third attempt before the deadline.
alt = pn.make_sim(G, N, pn.PAPER_PARAMS, first_every=True)
pd.DataFrame({"yearly": sim.summary(res), "semester 1 every term": alt.summary(alt.run(20000, seed=7))}).loc[
    ["within_N2", "attrition", "exit_first_semester", "exit_attempts"]].round(3)
