"""Float, critical items and cut sets on small curricula and on the bundled ones."""
import numpy as np
import pytest

import periodnet as pn


def toy(gap):
    """Two-course chain A -> B with B recommended `gap` semesters after A, plus a
    course C in semester 1."""
    return [dict(id="A", name="A", sem=1, credit=5, exam="V", elective=False, prereq=[], coreq=[]),
            dict(id="B", name="B", sem=1 + gap, credit=5, exam="V", elective=False, prereq=["A"], coreq=[]),
            dict(id="C", name="C", sem=1, credit=5, exam="V", elective=False, prereq=[], coreq=[])]


def test_safety_time_and_float():
    G = pn.to_graph(toy(3))                      # A in 1, B in 4
    assert pn.safety_times(G)[("A", "B")] == 2
    F = pn.floats(G, 4)                           # yearly offering, horizon = 4
    assert F["B"] == 0 and F["A"] == 2 and F["C"] == 2
    assert set(pn.critical_items(G, 4)) == {"B"}
    assert set(pn.critical_items(G, 6)) == set()


def test_single_failure_criterion_matches_propagation():
    for gap in (1, 2, 3):
        G = pn.to_graph(toy(gap))
        H = 1 + gap
        F = pn.floats(G, H)
        for v in G:
            assert (pn.completion_time(G, {v: 1}) > H) == (F[v] < pn.period(G, v))


@pytest.mark.parametrize("key", ["MI-2023", "EE-2017", "BP-2023"])
def test_proposition_on_bundled_curricula(key):
    rows, N = pn.load_curriculum(key)
    G = pn.to_graph(rows)
    crit = set(pn.critical_items(G, N))
    for v in G:
        assert (pn.completion_time(G, {v: 1}) > N) == (v in crit)
    sim = pn.Simulator(G, N, p_exam=0.999999, p_cont=0.999999, p_elec=0.999999, exit_hazard=0,
                       credit_cap=99, max_factor=4)
    for v in list(G)[:15]:
        g = np.unique(sim.run(50, seed=1, force=(v, False))["grad_t"])
        assert len(g) == 1 and g[0] == pn.completion_time(G, {v: 1})


def test_cut_sets_order_one_are_critical_items():
    rows, N = pn.load_curriculum("MI-2023")
    G = pn.to_graph(rows)
    assert set(pn.cut_sets(G, N)[1]) == set(pn.critical_items(G, N))
