"""Deadline risk of a recommended plan in the simplified schedule model.

The simplified model takes every item as early as the plan, its prerequisites and its
offering calendar allow, has no credit cap and no dismissal, and repeats a failed item
until it is passed. A student with latent ability theta fails an enrolment of item v
with probability q_v(theta) = 1 - logit^-1(logit p_v + theta). The degree is late for
horizon H if the failure vector k (failed enrolments per item) satisfies T(k) > H.
"""
import numpy as np

from .metrics import pass_prob
from .schedule import critical_items, minimal_failure_vectors, completion_times, late_matrix, tolerated_failures

__all__ = ["expected_critical_failures", "critical_failure_probability", "order2_union_bound",
           "simplified_deadline_risk", "deadline_risk_table", "milestone_risk"]


def _nodes_q(G, P, theta):
    """Failure probabilities q_v(theta) for an array of abilities (shape n_theta x n_items)."""
    order = list(G)
    p = np.array([pass_prob(G, v, P['p_exam'], P['p_cont'], P['p_elec']) for v in order])
    lp = np.log(p) - np.log1p(-p)
    q = 1 - 1 / (1 + np.exp(-(lp[None, :] + np.asarray(theta)[:, None])))
    return order, q


def _gauss_hermite(ability_sd, n=40):
    x, w = np.polynomial.hermite_e.hermegauss(n)       # weight exp(-x^2/2)
    return ability_sd * x, w / w.sum()


def expected_critical_failures(G, H, P, yearly=True):
    """E_H: expected number of failed first enrolments among the critical items at
    reference ability (theta = 0). A count, not a probability."""
    crit = critical_items(G, H, yearly)
    return float(sum(1 - pass_prob(G, v, P['p_exam'], P['p_cont'], P['p_elec']) for v in crit))


def critical_failure_probability(G, H, P, ability_sd=1.0, yearly=True, deadlines=None):
    """Probability that at least one critical item fails at its first enrolment,
    integrated over ability: E_theta[1 - prod_{v in C_H} (1 - q_v(theta))]. In the
    simplified model this is a lower bound on Pr(T > H), exact when no pair of
    non-critical failures can delay completion beyond H."""
    crit = set(critical_items(G, H, yearly, deadlines))
    th, w = _gauss_hermite(ability_sd)
    order, q = _nodes_q(G, P, th)
    idx = [j for j, v in enumerate(order) if v in crit]
    return float(np.sum(w * (1 - np.prod(1 - q[:, idx], axis=1))))


def order2_union_bound(G, H, P, ability_sd=1.0, yearly=True, vectors=None):
    """Sum over minimal failure vectors of total size <= 2 of E_theta[prod q_v(theta)^k_v]:
    the probability of the leading failure patterns for a horizon without critical
    items (e.g. H = N + 2), as a union bound that ignores their overlap."""
    vectors = minimal_failure_vectors(G, H, 2, yearly) if vectors is None else vectors
    th, w = _gauss_hermite(ability_sd)
    order, q = _nodes_q(G, P, th)
    col = {v: j for j, v in enumerate(order)}
    tot = np.zeros(len(th))
    for k in vectors:
        term = np.ones(len(th))
        for v, c in k.items():
            term *= q[:, col[v]] ** c
        tot += term
    return float(np.sum(w * tot))


def simplified_deadline_risk(G, H, P, ability_sd=1.0, n=200000, seed=0, yearly=True, deadlines=None):
    """Monte Carlo estimate of Pr(T(k) > H) in the simplified model (exact up to
    sampling error): abilities from N(0, sd^2), failures before the first success
    geometric with the student's pass probability."""
    rng = np.random.default_rng(seed)
    th = rng.normal(0, ability_sd, n)
    order, q = _nodes_q(G, P, th)
    K = rng.geometric(1 - q) - 1                      # failures before the first success
    if deadlines:
        late = late_matrix(G, K, H, yearly, deadlines, order)
    else:
        late = completion_times(G, K, yearly, order) > H
    return float(np.mean(late)), float(np.std(late) / np.sqrt(n))


def deadline_risk_table(G, N, P, ability_sd=1.0, n=200000, seed=0):
    """Closed-form indicators and simplified-model risks for horizons N and N + 2."""
    rN, seN = simplified_deadline_risk(G, N, P, ability_sd, n, seed)
    r2, se2 = simplified_deadline_risk(G, N + 2, P, ability_sd, n, seed)
    return dict(E_N=expected_critical_failures(G, N, P),
                L_N=critical_failure_probability(G, N, P, ability_sd),
                risk_N=rN, risk_N_se=seN,
                n_crit_N2=len(critical_items(G, N + 2)),
                U2_N2=order2_union_bound(G, N + 2, P, ability_sd),
                risk_N2=r2, risk_N2_se=se2)


def milestone_risk(G, P, milestones, ability_sd=1.0, n=200000, seed=0, yearly=True):
    """Milestone analysis in the simplified model: tolerance of each milestone node,
    the exact probability (Gauss-Hermite) that some milestone node fails more often
    than it tolerates when milestone nodes have no predecessors, and the Monte Carlo
    probability of missing any milestone (deadline H set beyond reach)."""
    H = 10 ** 6
    K = tolerated_failures(G, H, yearly, milestones)
    ms = list(milestones)
    th, w = _gauss_hermite(ability_sd)
    order, q = _nodes_q(G, P, th)
    col = {v: j for j, v in enumerate(order)}
    sources = all(G.in_degree(v) == 0 for v in ms)
    exact = None
    if sources:
        surv = np.ones(len(th))
        for v in ms:
            surv *= 1 - q[:, col[v]] ** (K[v] + 1)
        exact = float(np.sum(w * (1 - surv)))
    mc, se = simplified_deadline_risk(G, H, P, ability_sd, n, seed, yearly, milestones)
    return dict(n_milestone=len(ms), min_tolerance=int(min(K[v] for v in ms)),
                max_tolerance=int(max(K[v] for v in ms)), exact=exact, risk=mc, risk_se=se)
