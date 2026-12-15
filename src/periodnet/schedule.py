"""Periodic precedence networks: availability calendars, latest finish, float,
failure tolerance, completion times under failure vectors and minimal failure
vectors, with a global deadline and optional node-specific milestones.

A network is a directed acyclic ``networkx`` graph. Node ``v`` has a planned
start ``start`` (or ``sem`` for curricula), an optional availability period
``period`` (default: curriculum rule, see :func:`period`) and is available in
the periods ``A_v = {t >= start : t = start (mod period)}``. Edge ``(u, v)`` has a
lag ``lag`` (or ``kind`` 'pre' -> 1, 'co' -> 0): ``v`` can be completed no earlier
than ``lag`` periods after ``u``. ``deadlines`` maps nodes to milestone deadlines
that apply in addition to the global deadline ``H``.
"""
import itertools
import math
from functools import reduce

import networkx as nx

__all__ = ["period", "start", "lag", "common_period", "safety_times", "latest_finish", "floats",
           "critical_items", "completion_time", "finish_times", "meets_deadlines", "cut_sets",
           "next_offered", "tolerated_failures", "tolerance_profile", "minimal_failure_vectors",
           "completion_times", "late_matrix"]


def period(G, v, yearly=True):
    """Availability period r_v of node v. Uses the node attribute ``period`` when
    present; otherwise the curriculum rule: compulsory courses once a year (2),
    elective slots in every semester (1)."""
    nd = G.nodes[v]
    if 'period' in nd and nd['period'] is not None:
        return int(nd['period'])
    return 1 if (nd.get('elective') or not yearly) else 2


def start(G, v):
    """Planned start s(v): node attribute ``start`` or, for curricula, ``sem``."""
    nd = G.nodes[v]
    return int(nd['start'] if 'start' in nd else nd['sem'])


def lag(G, u, v):
    """Precedence lag l(u, v): edge attribute ``lag`` or, for curricula, 1 for a
    prerequisite and 0 for a corequisite."""
    d = G.edges[u, v]
    if 'lag' in d:
        return int(d['lag'])
    return 1 if d.get('kind', 'pre') == 'pre' else 0


def common_period(G, yearly=True):
    """Least common multiple L of all availability periods."""
    return reduce(lambda a, b: a * b // math.gcd(a, b), {period(G, v, yearly) for v in G}, 1)


def _pi(t, s, r):
    """Last available period not after t for a node with start s and period r."""
    return t - ((t - s) % r)


def safety_times(G):
    """Safety time of each edge, s(v) - s(u) - l(u, v): slack that the precedence
    does not need."""
    return {(u, v): start(G, v) - start(G, u) - lag(G, u, v) for u, v in G.edges}


def latest_finish(G, H, yearly=True, deadlines=None):
    """Latest period LF_H(v) in which each node can be completed so that the global
    deadline H and all milestone ``deadlines`` can still be met (backward pass,
    rounded down to the availability calendar)."""
    deadlines = deadlines or {}
    LF = {}
    for v in reversed(list(nx.topological_sort(G))):
        bound = min(H, deadlines.get(v, H))
        for w in G.successors(v):
            bound = min(bound, LF[w] - lag(G, v, w))
        LF[v] = _pi(bound, start(G, v), period(G, v, yearly))
    return LF


def floats(G, H, yearly=True, deadlines=None):
    LF = latest_finish(G, H, yearly, deadlines)
    return {v: LF[v] - start(G, v) for v in G}


def tolerated_failures(G, H, yearly=True, deadlines=None):
    """Tolerance K_v = floor(F(v) / r_v): failed attempts of v alone that still meet
    the deadline and the milestones (negative if the plan itself does not)."""
    F = floats(G, H, yearly, deadlines)
    return {v: F[v] // period(G, v, yearly) for v in G}


def critical_items(G, H, yearly=True, deadlines=None):
    """Nodes with zero tolerance: a single failed attempt misses a deadline."""
    K = tolerated_failures(G, H, yearly, deadlines)
    return [v for v in G if K[v] < 1]


def next_offered(G, v, t, yearly=True):
    """First available period >= t of node v, a_v(t)."""
    s, r = start(G, v), period(G, v, yearly)
    t = max(int(t), s)
    return t + ((-(t - s)) % r)


def finish_times(G, failures, yearly=True):
    """Completion period T_v(k) of every node for the failure vector ``failures``
    (dict node -> failed attempts); nodes are done as early as the plan, the
    precedences and the calendar allow."""
    done = {}
    for v in nx.topological_sort(G):
        t = start(G, v)
        for u in G.predecessors(v):
            t = max(t, done[u] + lag(G, u, v))
        done[v] = next_offered(G, v, t, yearly) + period(G, v, yearly) * failures.get(v, 0)
    return done


def completion_time(G, failures, yearly=True):
    """Completion period of the whole network, T(k) = max_v T_v(k)."""
    return max(finish_times(G, failures, yearly).values())


def meets_deadlines(G, failures, H, yearly=True, deadlines=None):
    """True if every node is completed by H and every milestone node by its deadline."""
    T = finish_times(G, failures, yearly)
    deadlines = deadlines or {}
    return all(T[v] <= min(H, deadlines.get(v, H)) for v in G)


def cut_sets(G, H, yearly=True, max_order=2):
    """Minimal failure vectors of size one and two for the global deadline H, in
    the classical cut-set layout (order 1, pairs of distinct nodes, double failures)."""
    items = list(G)
    order1 = [v for v in items if completion_time(G, {v: 1}, yearly) > H]
    out = {1: order1}
    if max_order >= 2:
        rest = [v for v in items if v not in order1]
        out[2] = [(u, v) for u, v in itertools.combinations(rest, 2)
                  if completion_time(G, {u: 1, v: 1}, yearly) > H]
        out['2x'] = [v for v in rest if completion_time(G, {v: 2}, yearly) > H]
    return out


def tolerance_profile(G, N, horizons=None, yearly=True):
    """Share of nodes (and of credits) that tolerate 0, 1, 2 or more failures alone,
    for each deadline H (default N, N+1, ..., 2N)."""
    import pandas as pd
    horizons = list(range(N, 2 * N + 1)) if horizons is None else horizons
    cred = {v: G.nodes[v].get('credit', 1) for v in G}
    total = sum(cred.values())
    rows = []
    for H in horizons:
        K = tolerated_failures(G, H, yearly)
        for lab, sel in (('0', lambda k: k <= 0), ('1', lambda k: k == 1), ('2+', lambda k: k >= 2)):
            vs = [v for v in G if sel(K[v])]
            rows.append(dict(H=H, tolerated=lab, items=len(vs), share=len(vs) / G.number_of_nodes(),
                             credit_share=sum(cred[v] for v in vs) / total))
    return pd.DataFrame(rows)


def minimal_failure_vectors(G, H, max_total=2, yearly=True, deadlines=None):
    """Minimal failure vectors k (dict node -> failed attempts) with sum(k) <= max_total:
    k misses a deadline or milestone, and removing any single failure restores
    feasibility. Enumeration is exhaustive up to ``max_total``."""
    items = list(G)
    found = []

    def dominated(k):
        return any(all(k.get(v, 0) >= c for v, c in m.items()) for m in found)

    for total in range(1, max_total + 1):
        for combo in itertools.combinations_with_replacement(items, total):
            k = {}
            for v in combo:
                k[v] = k.get(v, 0) + 1
            if dominated(k):
                continue
            if not meets_deadlines(G, k, H, yearly, deadlines):
                found.append(k)
    return found


def _finish_matrix(G, K, yearly=True, order=None):
    import numpy as np
    order = list(G) if order is None else order
    col = {v: j for j, v in enumerate(order)}
    K = np.asarray(K)
    done = np.zeros(K.shape, dtype=np.int64)
    for v in nx.topological_sort(G):
        s, r = start(G, v), period(G, v, yearly)
        t = np.full(K.shape[0], s, dtype=np.int64)
        for u in G.predecessors(v):
            t = np.maximum(t, done[:, col[u]] + lag(G, u, v))
        t = t + ((-(t - s)) % r)
        done[:, col[v]] = t + r * K[:, col[v]]
    return done, col


def completion_times(G, K, yearly=True, order=None):
    """Vectorised completion period T(k) for a matrix of failure counts
    (shape n_vectors x n_nodes, columns in ``order``, default ``list(G)``)."""
    done, _ = _finish_matrix(G, K, yearly, order)
    return done.max(axis=1)


def late_matrix(G, K, H, yearly=True, deadlines=None, order=None):
    """Vectorised indicator that a failure vector misses the deadline H or a milestone."""
    import numpy as np
    done, col = _finish_matrix(G, K, yearly, order)
    late = done.max(axis=1) > H
    for v, d in (deadlines or {}).items():
        late |= done[:, col[v]] > min(H, d)
    return late
