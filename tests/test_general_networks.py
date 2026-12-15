"""Proposition 1 on random periodic precedence networks with arbitrary periods,
phases, lags and milestones."""
import random

import networkx as nx
import numpy as np

from periodnet import schedule as S


def random_network(seed):
    rng = random.Random(seed)
    n = rng.randint(6, 14)
    G = nx.DiGraph()
    for i in range(n):
        G.add_node(i, period=rng.choice([1, 2, 3, 4]))
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.25:
                G.add_edge(i, j, lag=rng.choice([0, 1, 1, 2]))
    # feasible plan: earliest start respecting lags, then a random phase shift
    for v in nx.topological_sort(G):
        t = max([G.nodes[u]["start"] + G.edges[u, v]["lag"] for u in G.predecessors(v)] + [1])
        G.nodes[v]["start"] = t + rng.randint(0, 1)
    return G


def test_single_node_threshold_with_milestones():
    for seed in range(40):
        G = random_network(seed)
        T0 = S.completion_time(G, {})
        H = T0 + random.Random(seed).randint(0, 4)
        ms = {v: S.finish_times(G, {})[v] + 1 for v in list(G)[:2]}
        K = S.tolerated_failures(G, H, deadlines=ms)
        for v in G:
            for k in range(4):
                assert S.meets_deadlines(G, {v: k}, H, deadlines=ms) == (k <= K[v])


def test_common_period_absorbs_any_single_failure():
    for seed in range(40):
        G = random_network(seed)
        N = S.completion_time(G, {})
        L = S.common_period(G)
        assert S.critical_items(G, N + L) == []
        assert min(S.tolerated_failures(G, N + L).values()) >= 1


def test_monotone_and_vectorised():
    for seed in range(10):
        G = random_network(seed)
        rng = np.random.default_rng(seed)
        K = rng.integers(0, 3, (50, G.number_of_nodes()))
        T = S.completion_times(G, K)
        for i in range(len(K)):
            k = {v: int(K[i, j]) for j, v in enumerate(G)}
            assert T[i] == S.completion_time(G, k)
            v = list(G)[rng.integers(G.number_of_nodes())]
            k2 = dict(k); k2[v] += 1
            assert S.completion_time(G, k2) >= T[i]
