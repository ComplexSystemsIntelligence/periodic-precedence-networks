"""All curriculum indicators of the paper in one call."""
import numpy as np
import networkx as nx

from .structure import delay_blocking, longest_chain, dag_width, vertex_disjoint_paths
from .schedule import period, safety_times, floats, cut_sets

__all__ = ["pass_prob", "metrics"]


def pass_prob(G, v, p_exam, p_cont, p_elec):
    """Success probability of one attempt of v at reference ability: the node
    attribute ``p`` when present; for curricula, by assessment type."""
    nd = G.nodes[v]
    if nd.get('p') is not None:
        return float(nd['p'])
    if nd.get('elective'):
        return p_elec
    return p_exam if nd.get('exam') in ('K', 'V') else p_cont


def metrics(G, N, yearly=True, p_exam=0.70, p_cont=0.85, p_elec=0.90, with_pairs=True):
    delay, block = delay_blocking(G)
    st = safety_times(G)
    pre_st = [s for (u, v), s in st.items() if G.edges[u, v]['kind'] == 'pre']
    cred = {v: G.nodes[v]['credit'] for v in G}
    total = sum(cred.values())
    comp = [v for v in G if not G.nodes[v].get('elective')]
    m = dict(
        items=G.number_of_nodes(), courses=len(comp), edges=G.number_of_edges(),
        density=nx.density(G), chain=longest_chain(G),
        complexity=sum(delay[v] + block[v] for v in G),
        max_block=max(block.values()),
        width=dag_width(G), disjoint_paths=vertex_disjoint_paths(G),
        exam_courses=sum(G.nodes[v].get('exam') in ('K', 'V') for v in comp),
        mean_safety=float(np.mean(pre_st)) if pre_st else np.nan,
        tight_edges=float(np.mean([s < 2 for s in pre_st])) if pre_st else 0.0,
    )
    for tag, H in (('N', N), ('N2', N + 2)):
        F = floats(G, H, yearly)
        r = {v: period(G, v, yearly) for v in G}
        crit = [v for v in G if F[v] < r[v]]
        m[f'crit_{tag}'] = len(crit)
        m[f'crit_credit_{tag}'] = sum(cred[v] for v in crit) / total
        m[f'exp_crit_fail_{tag}'] = sum(1 - pass_prob(G, v, p_exam, p_cont, p_elec) for v in crit)
        m[f'mean_float_{tag}'] = float(np.mean([F[v] for v in comp]))
    if with_pairs:
        cs = cut_sets(G, N + 2, yearly)
        m['cut1_N2'] = len(cs[1])
        m['cut2_N2'] = len(cs[2]) + len(cs['2x'])
    # baselines that add pass rates to the graph without a calendar
    p = {v: pass_prob(G, v, p_exam, p_cont, p_elec) for v in G}
    m['complexity_norm'] = m['complexity'] / G.number_of_nodes()
    m['passability'] = float(sum((delay[v] + block[v]) / p[v] for v in G))   # Slim et al. (2025)
    exp_delay = {}
    for v in nx.topological_sort(G):                                        # expected-delay critical path
        exp_delay[v] = max([exp_delay[u] for u in G.predecessors(v)] + [0.0]) + 1 / p[v]
    m['cpa_expected'] = float(max(exp_delay.values()))
    return m
