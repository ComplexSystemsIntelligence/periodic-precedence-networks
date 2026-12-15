"""
Analysing your own curriculum
=============================

A curriculum is a table with one row per course: identifier, recommended semester,
credits, assessment type (``K``/``V`` examination, otherwise continuous assessment) and
the prerequisites separated by semicolons. This example builds a small seven-semester
plan, finds its critical courses and shows how moving one course changes them.
"""
import io

import pandas as pd
import periodnet as pn

csv = """id,name,sem,credit,exam,prereq
CALC1,Calculus I,1,6,V,
PROG1,Programming I,1,6,V,
PHYS1,Physics I,1,5,V,
CALC2,Calculus II,2,6,V,CALC1
PROG2,Programming II,2,6,V,PROG1
ALG,Algorithms,3,6,V,PROG2
SIG,Signals,3,5,V,CALC2
CTRL,Control,4,5,V,SIG
NET,Networks,4,5,F,PROG1
SEC,Security,5,5,F,NET
THES1,Thesis I,6,5,F,ALG;SEC
THES2,Thesis II,7,10,F,THES1
"""
rows, N = pn.read_curriculum(io.StringIO(csv))
G = pn.to_graph(rows)
print("critical for on-time completion:", pn.critical_items(G, N))

# %%
# Networks (semester 4), Security (semester 5) and Thesis I (semester 6) form a chain
# with zero safety time, so a failure anywhere on it costs a year. Moving Networks to
# semester 2 gives it a year of float; Security stays critical, because it sits
# directly before the thesis. The thesis courses of the last two semesters are critical
# in any plan with yearly offering.
moved = pn.apply_moves(rows, [("NET", 4, 2)])
print("after moving Networks:", pn.critical_items(pn.to_graph(moved), N))

# %%
# One-call report: indicators and simulated outcomes with the calibrated pass
# probabilities of the paper. The toy plan has only 70 credits, so the 75-credit filter
# of the University of Pannonia (a rule for full-size programmes) is switched off.
pd.concat([pn.analyse(rows, N, n=5000, credit_filter=None), pn.analyse(moved, N, n=5000, credit_filter=None)], axis=1,
          keys=["as planned", "Networks in S2"]).loc[
    ["crit_N", "exp_crit_fail_N", "on_time", "within_N2", "attrition", "mean_time"]].round(3)
