"""periodnet: reliability of periodic precedence networks.

Networks of interdependent tasks that can be completed only in periodically recurring
windows, may fail and be repeated, and must meet deadlines and milestones. The package
computes failure tolerance, critical tasks, minimal failure vectors and deadline risk,
simulates flows of entities through the network under rules (attempt limits,
milestones, capacity), and estimates the importance of tasks by coupled interventions.
Course curricula are the worked application: the package bundles eleven public
curricula and reproduces every result of the accompanying paper.
"""
import pandas as pd

from .structure import network, to_graph, longest_chain, delay_blocking, dag_width, vertex_disjoint_paths
from .schedule import (period, start, lag, common_period, finish_times, meets_deadlines, late_matrix,
                       safety_times, latest_finish, floats, critical_items, completion_time, cut_sets,
                       next_offered, tolerated_failures, tolerance_profile, minimal_failure_vectors,
                       completion_times)
from .metrics import pass_prob, metrics
from .simulate import Simulator, params, credit_scaled, make_sim, calibrate
from .importance import birnbaum
from .design import (first_year_load, variant, signature, random_swaps, apply_moves, feasible_moves, all_moves,
                     greedy_reschedule)
from .risk import (expected_critical_failures, critical_failure_probability, order2_union_bound,
                   simplified_deadline_risk, deadline_risk_table, milestone_risk)
from . import risk, experiments
from .datasets import (CURRICULA, PAIRS, LABELS, list_curricula, load_curriculum, load_all,
                       read_curriculum, write_curriculum)
from . import viz

__version__ = "1.0.0"

#: calibrated pass probabilities of the paper (2017 CSE curriculum -> 50 % attrition)
PAPER_PARAMS = dict(p_exam=0.7849005721718522, p_cont=0.8985995410726547, p_elec=0.90)


def analyse(rows, N, P=None, n=20000, seed=7, **kw):
    """One-call report: indicators and simulated outcomes of a curriculum.

    Returns a one-column DataFrame (indicator -> value)."""
    P = PAPER_PARAMS if P is None else P
    G = to_graph(rows)
    m = metrics(G, N, p_exam=P["p_exam"], p_cont=P["p_cont"], p_elec=P["p_elec"])
    sim = Simulator(G, N, **P, **kw)
    s = sim.summary(sim.run(n, seed=seed))
    return pd.DataFrame({"value": {**m, **first_year_load(rows), **s}})


__all__ = ["network", "start", "lag", "common_period", "finish_times", "meets_deadlines",
           "late_matrix", "milestone_risk", "to_graph", "longest_chain", "delay_blocking", "dag_width", "vertex_disjoint_paths",
           "period", "safety_times", "latest_finish", "floats", "critical_items", "completion_time", "cut_sets",
           "next_offered", "tolerated_failures", "tolerance_profile", "minimal_failure_vectors", "completion_times",
           "expected_critical_failures", "critical_failure_probability", "order2_union_bound",
           "simplified_deadline_risk", "deadline_risk_table", "signature", "random_swaps", "risk", "experiments",
           "pass_prob", "metrics", "Simulator", "params", "credit_scaled", "make_sim", "calibrate", "birnbaum",
           "first_year_load", "variant", "apply_moves", "feasible_moves", "all_moves", "greedy_reschedule",
           "CURRICULA", "PAIRS", "LABELS", "list_curricula", "load_curriculum", "load_all", "read_curriculum",
           "write_curriculum", "analyse", "viz", "PAPER_PARAMS", "__version__"]
