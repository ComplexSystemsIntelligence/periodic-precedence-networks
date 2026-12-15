"""Build notebooks/periodnet_tour.ipynb from the package sources and execute it.

The notebook shows the complete implementation in readable cells (the module sources
of src/periodnet without package imports) and then applies it to the paper's curricula
with visible outputs. Cells are executed in-process with IPython; figures are stored as
PNG outputs."""
import base64
import io
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "src", "periodnet")
OUT = os.path.join(ROOT, "notebooks", "periodnet_tour.ipynb")
DATA_URL = ("https://raw.githubusercontent.com/ComplexSystemsIntelligence/periodic-precedence-networks/main/"
            "src/periodnet/datasets/data/mik_curricula.csv")
RES_URL = ("https://raw.githubusercontent.com/ComplexSystemsIntelligence/periodic-precedence-networks/main/"
           "results/tables/indicator_validity_clustered.csv")


def module_code(name):
    s = open(os.path.join(SRC, name)).read()
    s = re.sub(r'^"""[\s\S]*?"""\n', "", s, count=1)                 # module docstring
    s = re.sub(r"^from \.[\w.]* import [^\n]*\n", "", s, flags=re.M)  # package-relative imports
    s = re.sub(r"^__all__ = \[[\s\S]*?\]\n", "", s, flags=re.M)
    return s.strip() + "\n"


def viz_code():
    s = module_code("viz.py")
    s = s.replace("from .datasets import PAIRS\n", "")
    return s


md, code = "markdown", "code"
cells = [
    (md, """# periodnet tour: failure tolerance and deadline risk in periodic precedence networks

This notebook contains the complete implementation of the method of the paper
*Failure tolerance and deadline risk in periodic precedence networks, with an
application to course curricula* (G. Bohár, L. Gadár, J. Abonyi) and applies it to the public
curricula of the Faculty of Information Technology,
University of Pannonia. The same code is available as the Python package
[periodnet](https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks)
([documentation](https://complexsystemsintelligence.github.io/periodic-precedence-networks)).

1. Curriculum graphs and classical structural indicators
2. Failure tolerance, critical courses, minimal failure vectors and deadline risk
3. Student flow under study regulations
4. Course importance and curriculum design
5. Application: the 2023 curriculum revision"""),
    (code, """# Colab: numpy, pandas, scipy, networkx and matplotlib are preinstalled.
import os
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
pd.set_option("display.width", 160)"""),
    (md, """## 1. Curriculum graphs and structural indicators

A curriculum is a list of *items*: compulsory courses and blocks of elective credits. Each
item has a recommended semester `sem`, `credit`, an assessment type `exam` (K/V examination,
F/É/A continuous assessment), strict prerequisites `prereq` (passed in an earlier semester)
and corequisites `coreq` (may be passed in the same semester). The classical indicators are
the longest chain, the blocking and delay factors of Heileman et al. and their sum (structural
complexity), the width of the partial order (Dilworth) and the number of vertex-disjoint
chains (unit-capacity max-flow)."""),
    (code, module_code("structure.py")),
    (md, """## 2. Failure tolerance, minimal failure vectors and deadline risk

The safety time of an edge is the slack that the precedence does not need,
σ(u,v) = s(v) − s(u) − ℓ(u,v). The latest finish LF_H(v) is computed backwards from the
horizon H and rounded down to the semesters in which the course is offered (yearly for
compulsory courses). The float F_H(v) = LF_H(v) − s(v) is the number of semesters the course
can slip; a course is *critical* if its float is smaller than its offering period, because
then a single failed enrolment delays graduation. More generally, a course tolerates
K_v(H) = floor(F_H(v)/r_v) failed enrolments (Proposition 1 of the paper). A failure vector
k (failed enrolments per course) is *minimal* if it misses the deadline and removing any one
failure restores it; critical courses are the minimal vectors of size one. Under yearly
offering no course is critical for N+2 semesters.

The risk module compares three closed forms with the exact risk of the simplified model:
the expected number of critical first failures E_H (a count, not a probability), the
probability L_H that a critical course fails at its first enrolment (a lower bound), and the
union approximation U_2 over minimal vectors of size two."""),
    (code, module_code("schedule.py")),
    (code, module_code("metrics.py")),
    (code, module_code("risk.py")),
    (md, """## 3. Student flow under study regulations

Each simulated student enrols in every course that is offered, whose recommended semester
has come and whose prerequisites are passed, up to a credit cap, and passes with a probability
that depends on the assessment type and on a latent ability. The rules of the University of
Pannonia end the studentship after three failed enrolments of a course (six failed
examinations), if the first-semester courses are not passed by the end of semester 3, with
fewer than 75 credits by the end of semester 5, or after twice the nominal length."""),
    (code, module_code("simulate.py")),
    (md, "## 4. Course importance and curriculum design"),
    (code, module_code("importance.py")),
    (code, module_code("design.py")),
    (code, viz_code()),
    (md, """## 5. Application: the curricula of the Faculty of Information Technology

The eleven model curricula were extracted from the faculty's public documents (2017 and 2023
generations of five programmes, plus the 2024 edition of the 2023 computer science engineering
curriculum)."""),
    (code, f"""local = "../src/periodnet/datasets/data/mik_curricula.csv"
DATA_CSV = local if os.path.exists(local) else "{DATA_URL}"
df = pd.read_csv(DATA_CSV)

def load_curriculum(key):
    d = df[df.curriculum == key]
    split = lambda x: [] if not isinstance(x, str) else x.split(";")
    rows = [dict(id=r.id, name=r.name, sem=int(r.sem), credit=int(r.credit), exam=r.exam, elective=bool(r.elective),
                 prereq=split(r.prereq), coreq=split(r.coreq)) for r in d.itertuples()]
    return rows, int(d.N.iloc[0])

PAIRS = [("MI-2017", "MI-2023"), ("PI-2017", "PI-2023"), ("GI-2017", "GI-2023"), ("EE-2017", "EE-2023"), ("BP-2017", "BP-2023")]
P = params(0.4471588134765625)          # calibration of the paper: 2017 CSE curriculum -> 50 % attrition
print(P)
df.groupby("curriculum", sort=False).agg(programme=("programme", "first"), N=("N", "first"), items=("id", "size"),
                                         credits=("credit", "sum"))"""),
    (md, "### Float and critical courses of the computer science engineering curriculum (2026 edition)"),
    (code, """rows, N = load_curriculum("MI-2023")
G = to_graph(rows)
F = floats(G, N)
crit = critical_items(G, N)
print(len(crit), "zero-float items for on-time completion")
pd.DataFrame([dict(course=G.nodes[v]["name"][:50], semester=G.nodes[v]["sem"], float=F[v]) for v in crit]).sort_values("semester")"""),
    (code, """set_style()
fig = plot_network(G, N)
plt.show()"""),
    (md, """### Tolerance and minimal failure vectors

Failures each course of the 2026 edition tolerates for on-time completion, and the pairs of
failures that break completion within N+2 semesters."""),
    (code, """K = tolerated_failures(G, N)
print(pd.Series(K).value_counts().sort_index().rename("courses tolerating k failures"))
print("critical for N+2:", critical_items(G, N + 2))
mv = minimal_failure_vectors(G, N + 2)
print(len(mv), "minimal failure vectors of size two for N+2, e.g.")
[{G.nodes[v]["name"][:35]: c for v, c in k.items()} for k in mv[:5]]"""),
    (md, "### Deadline risk: closed forms against the exact simplified-model risk (Table 3)"),
    (code, """pd.Series(deadline_risk_table(G, N, P, n=50000)).round(3)"""),
    (md, "### Indicators of all curricula (Table 2)"),
    (code, """keys = ["MI-2017", "MI-2023a", "MI-2023", "PI-2017", "PI-2023", "GI-2017", "GI-2023", "EE-2017", "EE-2023", "BP-2017", "BP-2023"]
T1 = pd.DataFrame({k: metrics(to_graph(load_curriculum(k)[0]), load_curriculum(k)[1]) for k in keys}).T
T1[["courses", "edges", "chain", "complexity", "width", "disjoint_paths", "mean_safety", "crit_N", "cut2_N2"]].round(2)"""),
    (md, "### Simulated cohort and causes of attrition"),
    (code, """sim = Simulator(G, N, **P)
res = sim.run(20000, seed=7)
pd.Series(sim.summary(res)).round(3)"""),
    (md, """### Which courses matter

Importance as a coupled intervention: the cohort is simulated with the first enrolment of a
course forced to pass and forced to fail, with common random numbers; bars are 95% intervals
from the paired differences."""),
    (code, """imp = birnbaum(G, N, P, n=5000)
fig = plot_importance(imp)
plt.show()
imp[["name", "sem", "float_N", "IB_N2", "IB_attr"]].head(8).round(3)"""),
    (md, """### Before and after the 2023 revision

Identical pass probabilities for all curricula (blue) and pass probabilities scaled with
course credits (grey); 10,000 students per curriculum here, 50,000 in the paper."""),
    (code, """out = []
for old, new in PAIRS:
    for k in (old, new):
        r, n_ = load_curriculum(k)
        g = to_graph(r)
        for scn, kw in [("base", {}), ("credit_scaled", dict(p_override=credit_scaled(g, P)))]:
            s = Simulator(g, n_, **P, **kw)
            out.append(dict(curr=k, scenario=scn, **s.summary(s.run(10000, seed=7))))
dfS = pd.DataFrame(out)
fig = plot_old_new(dfS)
plt.show()
dfS[dfS.scenario == "base"].set_index("curr")[["within_N2", "attrition", "exit_first_semester", "exit_attempts"]].round(3)"""),
    (md, """### Re-scheduling: the greedy feasible candidates

The first step undoes the 2026 amendment that moved Computer networks I to semester 4."""),
    (code, """swaps = [[("MISAB254ZF", 3, 4), ("MIVIB256SF", 4, 3)],
         [("MISAB223RF", 4, 6), ("MIVIB254MV", 6, 4)],
         [("MIMAB244DI", 2, 4), ("MISAB244OK", 4, 2)]]
table, cum = {}, []
def report(r):
    g = to_graph(r); s = Simulator(g, N, **P); m = metrics(g, N)
    return {**{k: m[k] for k in ["crit_N", "cut2_N2"]}, **{k: v for k, v in s.summary(s.run(20000, seed=999)).items()
            if k in ["on_time", "within_N2", "attrition", "mean_time"]}}
table["current"] = report(rows)
for i, s in enumerate(swaps, 1):
    cum += s
    table[f"step {i}"] = report(apply_moves(rows, cum))
pd.DataFrame(table).round(3)"""),
    (md, """### What the indicators reveal

The three variant experiments of the paper (schedule only, prerequisites only, both; 600
variants of ten base plans each, 10,000 students per plan) take several minutes; their
within-plan correlations with cluster-bootstrap intervals are read from the stored results."""),
    (code, f"""local = "../results/tables/indicator_validity_clustered.csv"
CB = pd.read_csv(local if os.path.exists(local) else "{RES_URL}")
fig = plot_validity_clustered(CB)
plt.show()
CB[(CB.outcome == "within_N2")].pivot_table(index="indicator", columns="experiment", values="rho").round(2)"""),
]


def to_lines(src):
    lines = src.split("\n")
    return [ln + "\n" for ln in lines[:-1]] + [lines[-1]]


def execute(cells):
    """Run the code cells in one in-process IPython shell and collect outputs."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output
    os.chdir(os.path.join(ROOT, "notebooks"))
    sh = InteractiveShell.instance()
    sh.displayhook.write_output_prompt = lambda *a, **k: None   # results are stored as execute_result outputs
    sh.displayhook.write_format_data = lambda *a, **k: None
    nb_cells, count = [], 0
    for kind, src in cells:
        if kind == md:
            nb_cells.append(dict(cell_type="markdown", metadata={}, source=to_lines(src)))
            continue
        count += 1
        show = src.replace("plt.show()", "")
        with capture_output() as cap:
            r = sh.run_cell(show, store_history=True)
        if not r.success:
            raise RuntimeError(f"cell {count} failed: {r.error_in_exec or r.error_before_exec}")
        outputs = []
        if cap.stdout:
            outputs.append(dict(output_type="stream", name="stdout", text=to_lines(cap.stdout.rstrip("\n") + "\n")))
        for num in plt.get_fignums():
            fig = plt.figure(num)
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
            outputs.append(dict(output_type="display_data", metadata={},
                                data={"image/png": base64.b64encode(buf.getvalue()).decode(), "text/plain": ["<Figure>"]}))
            plt.close(fig)
        res = r.result
        if res is not None and not src.rstrip().endswith("plt.show()"):
            data = {"text/plain": to_lines(repr(res))}
            if hasattr(res, "_repr_html_"):
                data["text/html"] = to_lines(res._repr_html_())
            outputs.append(dict(output_type="execute_result", execution_count=count, metadata={}, data=data))
        nb_cells.append(dict(cell_type="code", execution_count=count, metadata={}, outputs=outputs, source=to_lines(src)))
    return nb_cells


if __name__ == "__main__":
    nb = dict(nbformat=4, nbformat_minor=5,
              metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"),
                            language_info=dict(name="python")),
              cells=execute(cells))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("written", OUT, len(nb["cells"]), "cells")
    sys.exit(0)
