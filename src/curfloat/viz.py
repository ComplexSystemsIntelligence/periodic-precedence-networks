"""Figures of the paper: curriculum network with floats, indicator validity,
old versus new curricula and course importance."""
import os

import networkx as nx
import numpy as np

from .datasets import PAIRS

from .schedule import floats, period

__all__ = ["set_style", "plot_network", "plot_validity", "plot_validity_clustered", "plot_old_new", "plot_importance",
           "plot_competing", "plot_tolerance", "INDICATOR_LABELS"]

def set_style():
    import matplotlib as mpl
    mpl.rcParams.update({'font.size': 8, 'axes.titlesize': 8, 'axes.labelsize': 8, 'legend.fontsize': 7,
                         'xtick.labelsize': 6, 'ytick.labelsize': 6, 'axes.spines.top': False,
                         'axes.spines.right': False, 'savefig.dpi': 300, 'pdf.fonttype': 42})


EN = {'MIVIB256SF': 'Computer networks I', 'MIVIB256CF': 'Computer security', 'MIVIB213KT': 'Telecom. networks',
      'MKLE12X0A': 'English language exam', 'MISAB244OK': 'Operating systems', 'MIMIB10xT': 'Thesis I',
      'MIMIB20xT': 'Thesis II', 'MIMAB346MA': 'Math. analysis I', 'MISAB146AP': 'Prog. fundamentals',
      'MIMAB344LI': 'Linear algebra', 'MISAB256SF': 'Programming II', 'MIVIB254MV': 'Mobile robotics',
      'MIMAB244FO': 'Operations research', 'MISAB254ZF': 'Python programming'}
ORANGE, BLUE, GREY = '#c44e00', '#3b6ea8', '#999999'


def plot_network(G, N=None, labels=None, out=None, title=None):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    N = N or max(G.nodes[v]['sem'] for v in G)
    labels = EN if labels is None else labels
    F = floats(G, N)
    crit = [v for v in G if F[v] < period(G, v)]
    pos = {}
    for s in range(1, N + 1):
        vs = sorted([v for v in G if G.nodes[v]['sem'] == s],
                    key=lambda v: (G.nodes[v].get('elective', False), -len(nx.descendants(G, v)), v))
        for i, v in enumerate(vs):
            pos[v] = (s, -i)
    off = {'MISAB146AP': (-0.05, -0.42)}
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    for u, v, d in G.edges(data=True):
        tight = G.nodes[v]['sem'] - G.nodes[u]['sem'] - 1 < 2
        col = ORANGE if (u in crit and v in crit) else ('#555555' if tight else '#bbbbbb')
        ax.annotate('', xy=pos[v], xytext=pos[u], arrowprops=dict(arrowstyle='-|>', lw=0.9 if tight else 0.6, color=col,
                    shrinkA=4, shrinkB=4, connectionstyle='arc3,rad=0.08'))
    for v in G:
        el = G.nodes[v].get('elective')
        c = ORANGE if v in crit else (BLUE if not el else 'white')
        ax.scatter(*pos[v], s=18 + 6 * G.nodes[v]['credit'], c=c, edgecolors=BLUE if el else 'k',
                   linewidths=0.8 if el else 0.6, zorder=3, marker='s' if el else 'o')
    for v, lab in labels.items():
        if v in pos:
            x, y = pos[v]
            dx, dy = off.get(v, (0.12, 0.18))
            ax.text(x + dx, y + dy, lab, fontsize=6, color=ORANGE if v in crit else '#222222', zorder=4)
    ax.set_xticks(range(1, N + 1)); ax.set_xticklabels([f'S{s}' for s in range(1, N + 1)]); ax.set_yticks([])
    ax.set_xlabel('Recommended semester'); ax.spines['left'].set_visible(False); ax.set_xlim(0.7, N + 1.1)
    ax.set_title(title or 'Zero-float courses (orange) delay graduation after a single failure', loc='left')
    h = [Line2D([], [], marker='o', ls='', mfc=ORANGE, mec='k', label='zero float (critical)'),
         Line2D([], [], marker='o', ls='', mfc=BLUE, mec='k', label='float of at least one retake'),
         Line2D([], [], marker='s', ls='', mfc='white', mec=BLUE, label='elective credit slot'),
         Line2D([], [], color='#555555', lw=0.9, label='safety time < 2 semesters'),
         Line2D([], [], color='#bbbbbb', lw=0.6, label='safety time ≥ 2 semesters')]
    ax.legend(handles=h, loc='lower right', frameon=False)
    fig.tight_layout()
    _save(fig, out, 'fig_network_MI2023')
    return fig


INDICATOR_LABELS = {'edges': 'Prerequisite links', 'chain': 'Longest chain', 'complexity': 'Structural complexity (Heileman)',
          'max_block': 'Max. blocking factor', 'width': 'Width (largest antichain)', 'disjoint_paths': 'Disjoint chains (max-flow)',
          'mean_safety': 'Mean edge safety time', 'tight_edges': 'Share of tight edges', 'sem1_exams': 'Exam courses in semester 1',
          'year1_exams': 'Exam courses in year 1', 'crit_N': 'Zero-float courses', 'crit_credit_N': 'Credit share of zero-float courses',
          'exp_crit_fail_N': 'Expected critical first failures', 'mean_float_N': 'Mean float',
          'cut2_N2': 'Order-2 failure vectors (N+2)', 'complexity_norm': 'Complexity per item',
          'passability': 'Passability complexity (Slim et al.)', 'cpa_expected': 'Expected-delay critical path'}
FLOAT_METRICS = {'crit_N', 'crit_credit_N', 'exp_crit_fail_N', 'mean_float_N', 'cut2_N2'}


def plot_validity(R, out=None):
    import matplotlib.pyplot as plt
    order = R.sort_values('within_N2').index.tolist()
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.8), sharey=True)
    for ax, o, title in zip(axs, ['within_N2', 'attrition'], ['Graduation within N+2 semesters', 'Attrition']):
        for i, mt in enumerate(order):
            c = ORANGE if mt in FLOAT_METRICS else (BLUE if mt in ('sem1_exams', 'year1_exams') else '#777777')
            ax.plot([R.loc[mt, o + '_lo'], R.loc[mt, o + '_hi']], [i, i], color=c, lw=1.2)
            ax.plot(R.loc[mt, o], i, 'o', color=c, ms=4)
        ax.axvline(0, color='k', lw=0.6); ax.set_xlim(-1, 1); ax.set_title(title, loc='left')
        ax.set_xlabel('Within-programme Spearman ρ')
        ax.set_xticks([-1, -0.5, 0, 0.5, 1]); ax.set_xticklabels(['−1', '−0.5', '0', '0.5', '1'])
    axs[0].set_yticks(range(len(order))); axs[0].set_yticklabels([INDICATOR_LABELS[m] for m in order])
    fig.tight_layout(); fig.subplots_adjust(wspace=0.08)
    _save(fig, out, 'fig_metric_validity')
    return fig


def plot_old_new(dfS, out=None):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    prog = {'MI': 'Computer Sci. Eng. BSc', 'PI': 'Computer Science BSc', 'GI': 'Business Informatics BSc',
            'EE': 'Electrical Eng. BSc', 'BP': 'Eng. Informatics BProf'}
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True, gridspec_kw=dict(wspace=0.08))
    for ax, o, title in zip(axs, ['attrition', 'within_N2'], ['Attrition', 'Graduation within N+2 semesters']):
        for i, (a, b) in enumerate(PAIRS):
            for scn, mk, dy, col in [('base', 'o', 0.12, BLUE), ('credit_scaled', 's', -0.12, GREY)]:
                t = dfS[dfS.scenario == scn].set_index('curr')
                x0, x1 = t.loc[a, o], t.loc[b, o]
                ax.annotate('', xy=(x1, i + dy), xytext=(x0, i + dy), arrowprops=dict(arrowstyle='-|>', color=col, lw=1.1))
                ax.plot(x0, i + dy, mk, mfc='white', mec=col, ms=4.5); ax.plot(x1, i + dy, mk, color=col, ms=4.5)
        ax.set_title(title, loc='left'); ax.set_xlabel('Share of simulated entrants'); ax.margins(x=0.08)
    axs[0].set_yticks(range(5)); axs[0].set_yticklabels([prog[a[:2]] for a, _ in PAIRS]); axs[0].invert_yaxis()
    h = [Line2D([], [], marker='o', color=BLUE, label='equal pass rate per course'),
         Line2D([], [], marker='s', color=GREY, label='pass rate scaled with credits'),
         Line2D([], [], marker='o', ls='', mfc='white', mec='k', label='2017 curriculum'),
         Line2D([], [], marker='o', ls='', color='k', label='2023 curriculum')]
    fig.legend(handles=h, loc='lower center', ncol=4, frameon=False, bbox_to_anchor=(0.55, -0.02))
    fig.subplots_adjust(bottom=0.28, left=0.2, right=0.98, top=0.9)
    _save(fig, out, 'fig_old_vs_new')
    return fig


def plot_importance(d, out=None):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    lab = {'MIVIB256CF': ('Computer security', (3.0, 14.8)), 'MIVIB213KT': ('Telecom. networks', (3.2, 13.0)),
           'MIVIB256SF': ('Computer networks I', (-0.3, 13.9)), 'MKLE12X0A': ('English language exam', (3.0, 11.6)),
           'MIMIB20xT': ('Thesis II', (3.4, 9.6)), 'MIMAB122MA': ('Fundamentals of maths', (8.6, 12.3)),
           'MIMAB346MA': ('Math. analysis I', (6.0, 11.2)), 'MISAB146AP': ('Prog. fundamentals', (9.2, 8.8)),
           'MIMAB144IN': ('Logic & algebra', (9.0, 6.6))}
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    for _, r in d.iterrows():
        c = ORANGE if r['float_N'] == 0 else (BLUE if r['sem'] == 1 else GREY)
        ax.scatter(r['IB_attr'] * 100, r['IB_N2'] * 100, s=14 + 5 * r['credit'], color=c, edgecolors='k', linewidths=0.4, zorder=3)
        if 'IB_N2_se' in r:
            ax.errorbar(r['IB_attr'] * 100, r['IB_N2'] * 100, xerr=196 * r['IB_attr_se'], yerr=196 * r['IB_N2_se'],
                        fmt='none', ecolor='#444444', elinewidth=0.5, zorder=2)
    for v, (l, tp) in lab.items():
        r = d[d.id == v].iloc[0]
        ax.annotate(l, (r['IB_attr'] * 100, r['IB_N2'] * 100), tp, fontsize=6, va='center',
                    arrowprops=dict(arrowstyle='-', lw=0.4, color='#555555', shrinkA=0, shrinkB=3))
    ax.set_xlabel('Effect of first-attempt failure on attrition (pp)')
    ax.set_ylabel('Effect on graduation within N+2 (pp)')
    ax.set_title('Two kinds of critical courses', loc='left'); ax.set_xlim(-0.5, 12.2); ax.set_ylim(-0.8, 15.8)
    h = [Line2D([], [], marker='o', ls='', mfc=ORANGE, mec='k', label='zero float'),
         Line2D([], [], marker='o', ls='', mfc=BLUE, mec='k', label='semester 1 course'),
         Line2D([], [], marker='o', ls='', mfc=GREY, mec='k', label='other')]
    ax.legend(handles=h, frameon=False, loc='lower right')
    fig.tight_layout()
    _save(fig, out, 'fig_importance_MI2023')
    return fig




EXPERIMENT_COLORS = {"both": "#14304a", "schedule": "#c44e00", "edges": "#6BAED6"}
EXPERIMENT_LABELS = {"both": "schedule and prerequisites edited", "schedule": "schedule only (graph fixed)",
                     "edges": "prerequisites only (semesters fixed)"}


def plot_validity_clustered(cb, indicators=None, out=None, name="fig_metric_validity"):
    """Within-base Spearman correlations with cluster-bootstrap intervals for the
    three edit experiments (``cb`` has columns experiment, indicator, outcome, rho,
    lo, hi)."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    indicators = indicators or list(INDICATOR_LABELS)
    ref = cb[(cb.experiment == "both") & (cb.outcome == "within_N2")].set_index("indicator").loc[indicators]
    order = ref.sort_values("rho").index.tolist()
    exps = [e for e in ("both", "schedule", "edges") if e in set(cb.experiment)]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 4.4), sharey=True)
    for ax, o, title in zip(axs, ["within_N2", "attrition"], ["Graduation within N+2 semesters", "Attrition"]):
        for j, e in enumerate(exps):
            d = cb[(cb.experiment == e) & (cb.outcome == o)].set_index("indicator")
            for i, mt in enumerate(order):
                if mt not in d.index or np.isnan(d.loc[mt, "rho"]):
                    continue
                y = i + (j - (len(exps) - 1) / 2) * 0.24
                ax.plot([d.loc[mt, "lo"], d.loc[mt, "hi"]], [y, y], color=EXPERIMENT_COLORS[e], lw=1.1)
                ax.plot(d.loc[mt, "rho"], y, "o", color=EXPERIMENT_COLORS[e], ms=3.2)
        ax.axvline(0, color="k", lw=0.6); ax.set_xlim(-1.05, 1.05); ax.set_title(title, loc="left")
        ax.set_xlabel("Within-plan Spearman ρ")
        ax.set_xticks([-1, -0.5, 0, 0.5, 1]); ax.set_xticklabels(["−1", "−0.5", "0", "0.5", "1"])
    axs[0].set_yticks(range(len(order))); axs[0].set_yticklabels([INDICATOR_LABELS[m] for m in order])
    h = [Line2D([], [], marker="o", color=EXPERIMENT_COLORS[e], label=EXPERIMENT_LABELS[e], ms=3.2) for e in exps]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.55, -0.005))
    fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.subplots_adjust(wspace=0.08)
    _save(fig, out, name)
    return fig


def plot_competing(cr, out=None, name="fig_competing_risks"):
    """Cumulative graduation (rising) and exit (falling from 1) by semester, 2017
    (dashed) versus 2023 (solid) curricula of each programme."""
    import matplotlib.pyplot as plt
    prog = {"MI": "Computer Sci. Eng.", "PI": "Computer Science", "GI": "Business Informatics",
            "EE": "Electrical Eng.", "BP": "Eng. Informatics"}
    fig, axs = plt.subplots(1, 5, figsize=(7.0, 2.3), sharey=True)
    for ax, (a, b) in zip(axs, PAIRS):
        for k, ls in ((a, "--"), (b, "-")):
            d = cr[cr.curriculum == k]
            ax.plot(d.semester, d.graduated, ls, color=BLUE, lw=1.2)
            ax.plot(d.semester, 1 - d.exited, ls, color=ORANGE, lw=1.2)
        N = int(cr[cr.curriculum == a].N.iloc[0])
        ax.axvline(N + 2, color="k", lw=0.5, ls=":")
        ax.set_title(prog[a[:2]], loc="left"); ax.set_xlabel("semester"); ax.set_ylim(0, 1)
    axs[0].set_ylabel("share of entrants")
    axs[0].text(4.0, 0.93, "enrolled or\ngraduated", color=ORANGE, fontsize=6, va="top")
    axs[0].text(1.2, 0.06, "graduated", color=BLUE, fontsize=6)
    axs[-1].text(0.98, 0.04, "dashed 2017\nsolid 2023", transform=axs[-1].transAxes, ha="right", fontsize=6)
    fig.tight_layout(); fig.subplots_adjust(wspace=0.08)
    _save(fig, out, name)
    return fig


def plot_tolerance(tol, order, labels, out=None, name="fig_tolerance"):
    """Credit share of items that tolerate 0, 1 or 2+ failed enrolments before
    on-time graduation is lost, for each curriculum."""
    import matplotlib.pyplot as plt
    d = tol[tol.horizon == "N"].set_index("curriculum").loc[order]
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    y = np.arange(len(order))
    left = np.zeros(len(order))
    for col, c, lab in (("credit_share_0", ORANGE, "no failure"), ("credit_share_1", "#6BAED6", "one failure"),
                        ("credit_share_2+", BLUE, "two or more")):
        ax.barh(y, d[col].values, left=left, color=c, label=lab, height=0.7)
        left += d[col].values
    ax.set_yticks(y); ax.set_yticklabels([labels[k] for k in order]); ax.invert_yaxis()
    ax.set_xlim(0, 1); ax.set_xlabel("share of credits")
    ax.set_title("Failures tolerated before on-time graduation is lost", loc="left")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.4, -0.2))
    fig.tight_layout()
    _save(fig, out, name)
    return fig


def _save(fig, out, name):
    """Save PNG and PDF versions when ``out`` is a directory; close the figure."""
    if out:
        import matplotlib.pyplot as plt
        os.makedirs(out, exist_ok=True)
        for ext in ("png", "pdf"):
            fig.savefig(os.path.join(out, f"{name}.{ext}"))
        plt.close(fig)
