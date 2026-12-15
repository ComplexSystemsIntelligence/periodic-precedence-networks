"""Bundled curricula and the indicator values reported in Table 1 of the paper."""
import periodnet as pn

TABLE1 = {  # courses, links, chain, complexity, width, disjoint chains, zero-float items, order-2 cut sets (N+2)
    "MI-2017": (50, 41, 5, 259, 32, 25, 7, 7), "MI-2023a": (41, 36, 5, 225, 28, 20, 10, 9),
    "MI-2023": (42, 36, 5, 225, 28, 20, 12, 16), "PI-2017": (46, 40, 5, 247, 32, 21, 24, 63),
    "PI-2023": (36, 33, 5, 188, 25, 14, 14, 44), "GI-2017": (52, 44, 5, 243, 38, 24, 14, 23),
    "GI-2023": (42, 33, 5, 192, 31, 23, 11, 19), "EE-2017": (49, 45, 7, 353, 33, 25, 14, 38),
    "EE-2023": (39, 40, 7, 331, 25, 18, 22, 105), "BP-2017": (40, 27, 4, 162, 28, 22, 7, 9),
    "BP-2023": (33, 23, 4, 134, 25, 21, 8, 9)}


def test_credit_totals():
    lst = pn.list_curricula()
    assert len(lst) == 11
    for _, r in lst.iterrows():
        assert r.credits == (180 if r.N == 6 else 210)


def test_table1():
    for k, ref in TABLE1.items():
        rows, N = pn.load_curriculum(k)
        m = pn.metrics(pn.to_graph(rows), N)
        got = (m["courses"], m["edges"], m["chain"], m["complexity"], m["width"], m["disjoint_paths"],
               m["crit_N"], m["cut2_N2"])
        assert tuple(int(x) for x in got) == ref, k


def test_csv_roundtrip(tmp_path):
    rows, N = pn.load_curriculum("BP-2023")
    p = tmp_path / "c.csv"
    pn.write_curriculum(rows, p)
    rows2, N2 = pn.read_curriculum(p)
    assert N2 == N and [r["id"] for r in rows2] == [r["id"] for r in rows]
    assert [r["prereq"] for r in rows2] == [r["prereq"] for r in rows]


def test_simulator_reproducible_and_sane():
    rows, N = pn.load_curriculum("MI-2023")
    sim = pn.Simulator(pn.to_graph(rows), N, **pn.PAPER_PARAMS)
    a = sim.summary(sim.run(3000, seed=4))
    assert a == sim.summary(sim.run(3000, seed=4))
    assert abs(a["graduated"] + a["attrition"] - 1) < 1e-12
    assert 0.3 < a["attrition"] < 0.6
