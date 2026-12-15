"""Schedule-aware quantities: safety time, latest finish, float, completion time
under failures and time-dependent minimal cut sets."""
import itertools

import networkx as nx

__all__ = ["period", "safety_times", "latest_finish", "floats", "critical_items", "completion_time", "cut_sets",
           "next_offered", "tolerated_failures", "tolerance_profile", "minimal_failure_vectors", "completion_times"]


def period(G, v, yearly=True):
    """Offering period in semesters: compulsory courses run once a year,
    elective slots can be filled in any semester."""
    return 1 if (G.nodes[v].get('elective') or not yearly) else 2


def safety_times(G):
    """Safety time of each prerequisite edge: number of semesters between the
    recommended semesters of the two courses, minus one (zero for
    corequisites scheduled in the same semester)."""
    out = {}
    for u, v, d in G.edges(data=True):
        gap = G.nodes[v]['sem'] - G.nodes[u]['sem']
        out[(u, v)] = gap - 1 if d['kind'] == 'pre' else gap
    return out


def latest_finish(G, H, yearly=True):
    """Latest semester in which each item can be passed so that the degree can
    still be completed by semester H (backward CPM pass with offering parity)."""
    LF = {}
    for v in reversed(list(nx.topological_sort(G))):
        bound = H
        for w in G.successors(v):
            lag = 1 if G.edges[v, w]['kind'] == 'pre' else 0
            bound = min(bound, LF[w] - lag)
        r = period(G, v, yearly)
        s = G.nodes[v]['sem']
        if r == 1:
            LF[v] = bound
        else:  # last semester <= bound with the same parity as s
            LF[v] = bound - ((bound - s) % 2)
    return LF


def floats(G, H, yearly=True):
    LF = latest_finish(G, H, yearly)
    return {v: LF[v] - G.nodes[v]['sem'] for v in G}


def critical_items(G, H, yearly=True):
    """Items whose float for horizon H is smaller than their offering period:
    a single failed enrolment of such an item delays completion beyond H
    (Proposition 1 of the paper)."""
    F = floats(G, H, yearly)
    return [v for v in G if F[v] < period(G, v, yearly)]


def completion_time(G, failures, yearly=True):
    """Deterministic semester of degree completion when each item in
    `failures` (dict item -> number of failed enrolments) is failed that many
    times and all other attempts succeed. Items are taken as early as the
    recommended plan, prerequisites and offering parity allow."""
    done = {}
    for v in nx.topological_sort(G):
        s = G.nodes[v]['sem']
        t = s
        for u in G.predecessors(v):
            lag = 1 if G.edges[u, v]['kind'] == 'pre' else 0
            t = max(t, done[u] + lag)
        r = period(G, v, yearly)
        if r == 2 and (t - s) % 2:
            t += 1
        t += r * failures.get(v, 0)
        done[v] = t
    return max(done.values())


def cut_sets(G, H, yearly=True, max_order=2):
    """Minimal cut sets of the event 'degree completed by semester H' when the
    basic events are single failed enrolments of individual items."""
    items = [v for v in G if G.nodes[v].get('credit', 0) >= 0]
    order1 = [v for v in items if completion_time(G, {v: 1}, yearly) > H]
    out = {1: order1}
    if max_order >= 2:
        rest = [v for v in items if v not in order1]
        pairs = []
        for u, v in itertools.combinations(rest, 2):
            if completion_time(G, {u: 1, v: 1}, yearly) > H:
                pairs.append((u, v))
        # a course failed twice is also an order-2 event
        doubles = [v for v in rest if completion_time(G, {v: 2}, yearly) > H]
        out[2] = pairs
        out['2x'] = doubles
    return out


# ---------------------------------------------------------------------------
# failure vectors: tolerated retries, minimal failure vectors, vectorised T(k)
# ---------------------------------------------------------------------------

def next_offered(G, v, t, yearly=True):
    """First semester >= t in which item v is offered, a_v(t)."""
    s = G.nodes[v]['sem']
    t = max(int(t), s)
    if period(G, v, yearly) == 2 and (t - s) % 2:
        t += 1
    return t


def tolerated_failures(G, H, yearly=True):
    """K_v(H) = floor((LF_H(v) - s(v)) / r_v): the number of failed enrolments of v
    alone that still allow completion by semester H (negative if the recommended
    plan itself does not fit into H)."""
    LF = latest_finish(G, H, yearly)
    return {v: (LF[v] - G.nodes[v]['sem']) // period(G, v, yearly) for v in G}


def tolerance_profile(G, N, horizons=None, yearly=True):
    """Share of items (and of credits) that tolerate 0, 1, 2 or more failures alone,
    for each horizon H (default N, N+1, ..., 2N)."""
    import pandas as pd
    horizons = list(range(N, 2 * N + 1)) if horizons is None else horizons
    cred = {v: G.nodes[v]['credit'] for v in G}
    total = sum(cred.values())
    rows = []
    for H in horizons:
        K = tolerated_failures(G, H, yearly)
        for lab, sel in (('0', lambda k: k <= 0), ('1', lambda k: k == 1), ('2+', lambda k: k >= 2)):
            vs = [v for v in G if sel(K[v])]
            rows.append(dict(H=H, tolerated=lab, items=len(vs), share=len(vs) / G.number_of_nodes(),
                             credit_share=sum(cred[v] for v in vs) / total))
    return pd.DataFrame(rows)


def minimal_failure_vectors(G, H, max_total=2, yearly=True):
    """Minimal failure vectors k (dict item -> failed enrolments) with
    sum(k) <= max_total: completion_time(k) > H, and removing any single failure
    restores completion by H. Enumeration is exhaustive up to max_total."""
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
            if completion_time(G, k, yearly) > H:
                found.append(k)
    return found


def completion_times(G, K, yearly=True, order=None):
    """Vectorised completion semester T(k) for a matrix of failure counts.

    Parameters
    ----------
    K : array of shape (n_vectors, n_items), columns in the order ``order``
        (default ``list(G)``).
    """
    import numpy as np
    order = list(G) if order is None else order
    col = {v: j for j, v in enumerate(order)}
    K = np.asarray(K)
    done = np.zeros(K.shape, dtype=np.int64)
    for v in nx.topological_sort(G):
        s = G.nodes[v]['sem']
        t = np.full(K.shape[0], s, dtype=np.int64)
        for u in G.predecessors(v):
            lag = 1 if G.edges[u, v]['kind'] == 'pre' else 0
            t = np.maximum(t, done[:, col[u]] + lag)
        r = period(G, v, yearly)
        if r == 2:
            t = t + ((t - s) % 2)
        done[:, col[v]] = t + r * K[:, col[v]]
    return done.max(axis=1)
