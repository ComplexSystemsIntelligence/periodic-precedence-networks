"""Curriculum graphs and classical structural indicators.

A curriculum is a list of *items*: compulsory courses and elective credit blocks.
Each item is a dict with keys ``id``, ``name``, ``sem`` (recommended semester),
``credit``, ``exam`` (``K``/``V`` examination, ``F``/``É``/``A`` continuous
assessment), ``elective`` (bool), ``prereq`` (strict prerequisites, passed in an
earlier semester) and ``coreq`` (may be passed in the same semester).
"""
import networkx as nx

__all__ = ["to_graph", "longest_chain", "delay_blocking", "dag_width", "vertex_disjoint_paths"]


def to_graph(rows):
    G = nx.DiGraph()
    for r in rows:
        G.add_node(r['id'], **{k: v for k, v in r.items() if k not in ('prereq', 'coreq')})
    for r in rows:
        for p in r['prereq']:
            G.add_edge(p, r['id'], kind='pre')
        for p in r['coreq']:
            G.add_edge(p, r['id'], kind='co')
    assert nx.is_directed_acyclic_graph(G)
    return G


def longest_chain(G):
    """Number of items on the longest prerequisite chain."""
    if G.number_of_edges() == 0:
        return 1
    return nx.dag_longest_path_length(G) + 1


def delay_blocking(G):
    """Heileman et al. (2018) delay factor (items on the longest path through v)
    and blocking factor (number of items reachable from v)."""
    order = list(nx.topological_sort(G))
    up = {v: 1 for v in order}
    for v in order:
        for u in G.predecessors(v):
            up[v] = max(up[v], up[u] + 1)
    down = {v: 1 for v in order}
    for v in reversed(order):
        for w in G.successors(v):
            down[v] = max(down[v], down[w] + 1)
    delay = {v: up[v] + down[v] - 1 for v in order}
    block = {v: len(nx.descendants(G, v)) for v in order}
    return delay, block


def dag_width(G):
    """Size of the largest antichain (Dilworth): n - maximum matching of the
    bipartite graph of the transitive closure."""
    TC = nx.transitive_closure_dag(G)
    B = nx.Graph()
    left = [(v, 'L') for v in TC]
    right = [(v, 'R') for v in TC]
    B.add_nodes_from(left, bipartite=0)
    B.add_nodes_from(right, bipartite=1)
    B.add_edges_from(((u, 'L'), (v, 'R')) for u, v in TC.edges())
    M = nx.bipartite.hopcroft_karp_matching(B, top_nodes=left)
    return G.number_of_nodes() - len(M) // 2


def vertex_disjoint_paths(G):
    """Maximum number of vertex-disjoint source-to-sink chains (unit vertex
    capacities, max-flow) between a super source and a super sink."""
    H = nx.DiGraph()
    for v in G:
        H.add_edge((v, 'in'), (v, 'out'), capacity=1)
    for u, v in G.edges():
        H.add_edge((u, 'out'), (v, 'in'), capacity=1)
    for v in G:
        if G.in_degree(v) == 0:
            H.add_edge('S', (v, 'in'), capacity=1)
        if G.out_degree(v) == 0:
            H.add_edge((v, 'out'), 'T', capacity=1)
    return int(nx.maximum_flow_value(H, 'S', 'T'))
