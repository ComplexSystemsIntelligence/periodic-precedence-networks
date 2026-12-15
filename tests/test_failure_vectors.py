"""Failure vectors: single-item thresholds, empty critical set at N+2, minimal vectors,
vectorised completion times and the risk bounds of the simplified model."""
import numpy as np
import pytest

import curfloat as cf
from curfloat import schedule as S
from curfloat.risk import critical_failure_probability, simplified_deadline_risk, expected_critical_failures


@pytest.mark.parametrize("key", ["MI-2023", "PI-2017", "EE-2023"])
def test_single_item_thresholds(key):
    rows, N = cf.load_curriculum(key)
    G = cf.to_graph(rows)
    for H in (N, N + 2, N + 4):
        K = S.tolerated_failures(G, H)
        for v in list(G)[:20]:
            for k in range(0, 4):
                assert (cf.completion_time(G, {v: k}) <= H) == (k <= K[v])


def test_no_critical_items_two_semesters_late():
    for k, d in cf.load_all().items():
        G = cf.to_graph(d["rows"])
        assert cf.critical_items(G, d["N"] + 2) == []
        assert min(S.tolerated_failures(G, d["N"] + 2).values()) >= 1


def test_minimal_vectors_match_cut_sets():
    rows, N = cf.load_curriculum("MI-2023a")
    G = cf.to_graph(rows)
    mv = S.minimal_failure_vectors(G, N + 2)
    cs = cf.cut_sets(G, N + 2)
    assert len(mv) == len(cs[2]) + len(cs["2x"])
    for k in mv:                      # minimality
        assert cf.completion_time(G, k) > N + 2
        for v in k:
            k2 = dict(k); k2[v] -= 1
            assert cf.completion_time(G, k2) <= N + 2


def test_vectorised_completion_times():
    rows, N = cf.load_curriculum("GI-2023")
    G = cf.to_graph(rows)
    K = np.random.default_rng(0).integers(0, 3, (200, G.number_of_nodes()))
    T = S.completion_times(G, K)
    ref = [cf.completion_time(G, {v: int(K[i, j]) for j, v in enumerate(G)}) for i in range(len(K))]
    assert np.array_equal(T, ref)


def test_risk_bounds():
    rows, N = cf.load_curriculum("BP-2023")
    G = cf.to_graph(rows)
    P = cf.PAPER_PARAMS
    L = critical_failure_probability(G, N, P)
    r, se = simplified_deadline_risk(G, N, P, n=40000)
    assert L <= r + 4 * se
    assert expected_critical_failures(G, N, P) > 0


def test_completion_time_monotone():
    rows, N = cf.load_curriculum("EE-2023")
    G = cf.to_graph(rows)
    rng = np.random.default_rng(1)
    nodes = list(G)
    for _ in range(200):
        k = {v: int(x) for v, x in zip(nodes, rng.integers(0, 3, len(nodes)))}
        v = nodes[rng.integers(len(nodes))]
        k2 = dict(k); k2[v] += 1
        assert cf.completion_time(G, k2) >= cf.completion_time(G, k)


def test_importance_vs_centrality_shape():
    import pandas as pd
    from curfloat import experiments as E
    rows, N = cf.load_curriculum("MI-2023")
    G = cf.to_graph(rows)
    imp = cf.birnbaum(G, N, cf.PAPER_PARAMS, n=300, seed=1)
    d = E.importance_vs_centrality(G, N, imp, B=50)
    assert set(d.outcome) == {"IB_N2", "IB_attr"} and len(d) == 18
    assert d.rho.between(-1, 1).all()
