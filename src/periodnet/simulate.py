"""Monte Carlo student flow through a curriculum under study regulations."""
import numpy as np
import networkx as nx

from .schedule import period, start, lag
from .metrics import pass_prob

__all__ = ["Simulator", "params", "credit_scaled", "make_sim", "calibrate"]


class Simulator:
    """Vectorised semester-by-semester simulation of a cohort.

    Rules (Pannon University study regulations, HKR):
      * a course may be enrolled at most `max_enrol` times (three failed
        enrolments = six failed exam attempts end the studentship);
      * the compulsory courses of semester 1 must be passed by the end of the
        third active semester;
      * at least `credit_filter[1]` credits by the end of semester
        `credit_filter[0]` (MIK filter: 75 credits by the end of semester 5);
      * the degree requirements must be met within twice the nominal length.

    Behavioural assumption: after a semester in which a student earns less
    than half of the attempted credits, the student leaves voluntarily with
    probability `exit_hazard`.

    Semester loop (all semesters are active; no passive semesters or re-entry):
      1. enrolment: items in order of recommended semester (ties: topological
         order); an item is taken if it is offered, its recommended semester has
         come, its prerequisites were passed earlier, its corequisites are passed or
         taken now, and the credit cap is not exceeded;
      2. outcomes: Bernoulli with the student's pass probability; a course whose
         corequisite fails in the same semester is not passed;
      3. graduation if every item is passed;
      4. dismissal checks in this order: attempt limit, first-semester rule (end of
         semester `first_sem_deadline`), credit filter, then voluntary exit;
      5. students still active after `max_factor * N` semesters exit (time limit).

    ``offer_every`` lists items offered in every semester (extra offerings).
    """

    def __init__(self, G, N, yearly=True, p_exam=0.70, p_cont=0.85, p_elec=0.90,
                 ability_sd=1.0, credit_cap=40, max_enrol=3, credit_filter=(5, 75),
                 first_sem_deadline=3, exit_hazard=0.10, max_factor=2,
                 p_override=None, offer_every=None, milestones=None):
        self.G, self.N = G, N
        topo = {v: i for i, v in enumerate(nx.lexicographical_topological_sort(G))}
        self.order = sorted(G.nodes, key=lambda v: (start(G, v), topo[v]))
        self.idx = {v: i for i, v in enumerate(self.order)}
        n = len(self.order)
        self.sem = np.array([start(G, v) for v in self.order])
        self.credit = np.array([G.nodes[v].get('credit', 1) for v in self.order], float)
        self.per = np.array([period(G, v, yearly) for v in self.order])
        if offer_every:  # items offered in every semester (extra offerings)
            for v in offer_every:
                self.per[self.idx[v]] = 1
        p = np.array([pass_prob(G, v, p_exam, p_cont, p_elec) for v in self.order])
        if p_override:
            for v, pv in p_override.items():
                p[self.idx[v]] = pv
        self.logit = np.log(p) - np.log1p(-p)
        self.logit[p >= 1] = 30.0
        self.pre = [[self.idx[u] for u in G.predecessors(v) if lag(G, u, v) >= 1] for v in self.order]
        self.co = [[self.idx[u] for u in G.predecessors(v) if lag(G, u, v) == 0] for v in self.order]
        self.co_items = [i for i in range(len(self.order)) if self.co[i]]
        # milestone deadlines (node -> period); default: the curriculum rule that the
        # compulsory courses of period 1 must be completed by `first_sem_deadline`
        if milestones is None:
            milestones = {v: first_sem_deadline for v in self.order
                          if start(G, v) == 1 and not G.nodes[v].get('elective')}
        self.milestones = dict(milestones)
        self.first = np.array([v in self.milestones for v in self.order])
        self.milestone_groups = {d: np.array([self.milestones.get(v) == d for v in self.order])
                                 for d in sorted(set(self.milestones.values()))}
        self.total = self.credit.sum()
        self.kw = dict(ability_sd=ability_sd, credit_cap=credit_cap, max_enrol=max_enrol,
                       credit_filter=credit_filter, first_sem_deadline=first_sem_deadline,
                       exit_hazard=exit_hazard, max_factor=max_factor)

    def run(self, n_students=5000, seed=0, force=None, record_first=False):
        """force: optional (item, outcome) forcing the first enrolment of an
        item to pass (True) or fail (False) for importance measures."""
        kw = self.kw
        rng = np.random.default_rng(seed)
        S, n = n_students, len(self.order)
        theta = rng.normal(0, kw['ability_sd'], S)
        passed = np.zeros((S, n), bool)
        pass_t = np.full((S, n), 10 ** 6)
        enrol = np.zeros((S, n), int)
        active = np.ones(S, bool)
        grad_t = np.full(S, -1)
        cause = np.array([''] * S, dtype=object)
        exit_t = np.zeros(S, dtype=int)
        earned = np.zeros(S)
        first_fail = np.zeros((S, n), bool) if record_first else None
        Tmax = kw['max_factor'] * self.N
        for t in range(1, Tmax + 1):
            load = np.zeros(S)
            taking = np.zeros((S, n), bool)
            for i in range(n):
                if t < self.sem[i] or (t - self.sem[i]) % self.per[i]:
                    continue
                ok = active & ~passed[:, i]
                for j in self.pre[i]:
                    ok &= pass_t[:, j] < t
                for j in self.co[i]:
                    ok &= (pass_t[:, j] < t) | taking[:, j]
                ok &= load + self.credit[i] <= kw['credit_cap']
                taking[:, i] = ok
                load += ok * self.credit[i]
            u = rng.random((S, n))
            prob = 1 / (1 + np.exp(-(self.logit[None, :] + theta[:, None])))
            success = u < prob
            if force is not None:
                k = self.idx[force[0]]
                firsttime = taking[:, k] & (enrol[:, k] == 0)
                success[firsttime, k] = force[1]
            res = taking & success
            for i in self.co_items:  # a corequisite must be passed by the end of the same semester
                for j in self.co[i]:
                    res[:, i] &= (pass_t[:, j] < t) | res[:, j]
            fail = taking & ~res
            if record_first:
                first_fail |= fail & (enrol == 0)
            enrol += taking
            passed |= res
            pass_t[res] = t
            sem_earned = (res * self.credit).sum(1)
            earned += sem_earned
            att = (taking * self.credit).sum(1)
            # graduation
            g = active & passed.all(1)
            grad_t[g] = t
            active &= ~g
            # regulatory dismissals
            d = active & ((fail & (enrol >= kw['max_enrol'])).any(1))
            cause[d] = 'attempts'; exit_t[d] = t; active &= ~d
            if t in self.milestone_groups:          # milestone deadline (first-semester rule)
                d = active & ~(passed[:, self.milestone_groups[t]].all(1))
                cause[d] = 'first_semester'; exit_t[d] = t; active &= ~d
            if kw['credit_filter'] and t == kw['credit_filter'][0]:
                d = active & (earned < kw['credit_filter'][1])
                cause[d] = 'credit_filter'; exit_t[d] = t; active &= ~d
            # voluntary exit after a poor semester
            poor = active & (att > 0) & (sem_earned < 0.5 * att)
            leave = poor & (rng.random(S) < kw['exit_hazard'])
            cause[leave] = 'voluntary'; exit_t[leave] = t; active &= ~leave
        cause[active] = 'time_limit'
        exit_t[active] = Tmax
        out = dict(grad_t=grad_t, cause=cause, exit_t=exit_t)
        if force is not None:
            out['reached'] = enrol[:, self.idx[force[0]]] > 0
        if record_first:
            out['first_fail'] = first_fail
        return out

    def summary(self, res):
        g = res['grad_t']; c = res['cause']; N = self.N
        return dict(
            on_time=float(np.mean((g > 0) & (g <= N))),
            within_N2=float(np.mean((g > 0) & (g <= N + 2))),
            graduated=float(np.mean(g > 0)),
            attrition=float(np.mean(g < 0)),
            mean_time=float(g[g > 0].mean()) if (g > 0).any() else np.nan,
            **{f'exit_{k}': float(np.mean(c == k)) for k in
               ('attempts', 'first_semester', 'credit_filter', 'voluntary', 'time_limit')})


def _sig(x):
    return 1 / (1 + np.exp(-x))


def _lg(p):
    return np.log(p / (1 - p))


def params(delta, base_exam=0.70, base_cont=0.85, p_elec=0.90):
    """Pass probabilities per enrolment after a joint logit shift ``delta`` of the
    reference values for examination and continuous-assessment courses."""
    return dict(p_exam=float(_sig(_lg(base_exam) + delta)), p_cont=float(_sig(_lg(base_cont) + delta)), p_elec=p_elec)


def credit_scaled(G, P, cref=4.0):
    """Per-course pass probabilities scaled with workload, ``p ** (credit / cref)``."""
    ov = {}
    for v in G:
        nd = G.nodes[v]
        p = pass_prob(G, v, P["p_exam"], P["p_cont"], P["p_elec"])
        if nd["credit"] > 0 and not nd.get("elective"):
            ov[v] = p ** (nd["credit"] / cref)
    return ov


def make_sim(G, N, P, first_every=False, **kw):
    """Simulator with pass probabilities ``P``; ``first_every`` re-offers the
    first-semester courses in every semester."""
    sim = Simulator(G, N, **P, **kw)
    if first_every:
        sim.per = np.array([1 if start(G, v) == 1 else sim.per[i] for i, v in enumerate(sim.order)])
    return sim


def calibrate(G, N, target=0.50, n=20000, seed=11, lo=0.0, hi=2.5, iters=14, **kw):
    """Bisection for the logit shift that gives the target attrition rate."""
    for _ in range(iters):
        mid = (lo + hi) / 2
        sim = Simulator(G, N, **params(mid), **kw)
        if sim.summary(sim.run(n, seed=seed))["attrition"] > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
