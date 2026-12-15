"""Curriculum edits: random variants, admissible moves and swaps under credit
bounds, and a greedy re-scheduling search with a simulation objective."""
import copy
import itertools

from .structure import to_graph
from .simulate import Simulator

__all__ = ["first_year_load", "variant", "signature", "random_swaps", "apply_moves", "feasible_moves", "all_moves",
           "greedy_reschedule"]


def first_year_load(rows):
    """Number of examination courses in semester 1 and in the first year, and the
    compulsory credits of semester 1."""
    ex = lambda r: (not r['elective']) and r['exam'] in ('K', 'V')
    return dict(sem1_exams=sum(ex(r) for r in rows if r['sem'] == 1),
                year1_exams=sum(ex(r) for r in rows if r['sem'] <= 2),
                sem1_credits=sum(r['credit'] for r in rows if r['sem'] == 1 and not r['elective']))


def variant(rows, N, rng, m, mode="both", log=None):
    """Random curriculum edits.

    ``mode="both"``: move a course (probability 0.5), add a prerequisite (0.25) or
    remove one (0.25). ``mode="schedule"``: only moves (prerequisite graph fixed).
    ``mode="edges"``: only additions and removals (recommended semesters fixed).
    A move keeps all prerequisites and every semester within 24-36 credits; an
    addition links two courses in increasing semester order. ``log`` (a dict) counts
    attempted and accepted edits by type."""
    rows = copy.deepcopy(rows)
    byid = {r['id']: r for r in rows}
    log = {} if log is None else log

    def note(kind, ok):
        log[kind + '_tried'] = log.get(kind + '_tried', 0) + 1
        log[kind + '_done'] = log.get(kind + '_done', 0) + int(ok)

    def semcred(s):
        return sum(r['credit'] for r in rows if r['sem'] == s)
    for _ in range(m):
        x = rng.random()
        if mode == "schedule":
            x = 0.25 * x
        elif mode == "edges":
            x = 0.5 + 0.5 * x
        comp = [r for r in rows if not r['elective']]
        if x < 0.5:
            r = rng.choice(comp)
            lo = max([byid[p]['sem'] + 1 for p in r['prereq']] + [byid[p]['sem'] for p in r['coreq']] + [1])
            succ = [q for q in rows if r['id'] in q['prereq'] or r['id'] in q['coreq']]
            hi = min([q['sem'] - 1 for q in succ if r['id'] in q['prereq']] +
                     [q['sem'] for q in succ if r['id'] in q['coreq']] + [N])
            opts = [s for s in range(lo, hi + 1) if s != r['sem'] and 24 <= semcred(s) + r['credit'] <= 36
                    and 24 <= semcred(r['sem']) - r['credit']]
            if opts:
                r['sem'] = rng.choice(opts)
            note('move', bool(opts))
        elif x < 0.75:
            u, v = rng.sample(comp, 2)
            if u['sem'] > v['sem']:
                u, v = v, u
            ok = u['sem'] < v['sem'] and u['id'] not in v['prereq']
            if ok:
                v['prereq'].append(u['id'])
            note('add', ok)
        else:
            withe = [r for r in rows if r['prereq']]
            if withe:
                r = rng.choice(withe)
                r['prereq'].remove(rng.choice(r['prereq']))
            note('remove', bool(withe))
    return rows


def signature(rows):
    """Hashable description of a curriculum (semesters and prerequisites) for
    duplicate detection."""
    return tuple(sorted((r['id'], r['sem'], tuple(sorted(r['prereq'])), tuple(sorted(r['coreq']))) for r in rows))


def random_swaps(rows, N, rng, k=3, fix_sem1=True):
    """k admissible changes drawn at random (each a move or a swap, as in
    :func:`greedy_reschedule`), applied sequentially."""
    hist = []
    for _ in range(k):
        cands = all_moves(rows, N, fix_sem1)
        if not cands:
            break
        mv = cands[rng.randrange(len(cands))]
        rows = apply_moves(rows, mv)
        hist.append(mv)
    return rows, hist


def apply_moves(rows, mv):
    rows = copy.deepcopy(rows)
    for i, _, s in mv:
        next(r for r in rows if r['id'] == i)['sem'] = s
    return rows


def feasible_moves(rows, N, fix_sem1=True, lo_c=27, hi_c=33):
    byid = {r['id']: r for r in rows}
    cred = {s: sum(r['credit'] for r in rows if r['sem'] == s) for s in range(1, N + 1)}
    mv = []
    for r in rows:
        if r['elective'] or (fix_sem1 and r['sem'] == 1):
            continue
        lo = max([byid[p]['sem'] + 1 for p in r['prereq']] + [byid[p]['sem'] for p in r['coreq']] + [2 if fix_sem1 else 1])
        succ = [q for q in rows if r['id'] in q['prereq'] or r['id'] in q['coreq']]
        hi = min([q['sem'] - 1 for q in succ if r['id'] in q['prereq']] + [q['sem'] for q in succ if r['id'] in q['coreq']] + [N])
        for s in range(lo, hi + 1):
            if s != r['sem'] and lo_c <= cred[s] + r['credit'] <= hi_c and lo_c <= cred[r['sem']] - r['credit'] <= hi_c:
                mv.append((r['id'], r['sem'], s))
    return mv


def sem_ok(rows, r, s):
    byid = {x['id']: x for x in rows}
    lo = max([byid[p]['sem'] + 1 for p in r['prereq']] + [byid[p]['sem'] for p in r['coreq']] + [1])
    succ = [q for q in rows if r['id'] in q['prereq'] or r['id'] in q['coreq']]
    hi = min([q['sem'] - 1 for q in succ if r['id'] in q['prereq']] + [q['sem'] for q in succ if r['id'] in q['coreq']]
             + [max(x['sem'] for x in rows)])
    return lo <= s <= hi


def all_moves(rows, N, fix_sem1=True, lo_c=27, hi_c=33):
    """Single-course moves and swaps of two courses at most two semesters apart."""
    mv = [[m] for m in feasible_moves(rows, N, fix_sem1, lo_c, hi_c)]
    comp = [r for r in rows if not r['elective'] and not (fix_sem1 and r['sem'] == 1)]
    for a, b in itertools.combinations(comp, 2):
        if a['sem'] == b['sem'] or abs(a['sem'] - b['sem']) > 2:
            continue
        if a['id'] in b['prereq'] + b['coreq'] or b['id'] in a['prereq'] + a['coreq']:
            continue
        tmp = apply_moves(rows, [(a['id'], a['sem'], b['sem']), (b['id'], b['sem'], a['sem'])])
        ra = next(r for r in tmp if r['id'] == a['id'])
        rb = next(r for r in tmp if r['id'] == b['id'])
        if not (sem_ok(tmp, ra, ra['sem']) and sem_ok(tmp, rb, rb['sem'])):
            continue
        c2 = {s: sum(r['credit'] for r in tmp if r['sem'] == s) for s in (a['sem'], b['sem'])}
        if all(lo_c <= v <= hi_c for v in c2.values()):
            mv.append([(a['id'], a['sem'], b['sem']), (b['id'], b['sem'], a['sem'])])
    return mv




def greedy_reschedule(rows, N, P, steps=4, n=20000, seed=101, threshold=0.005, objective="within_N2",
                      fix_sem1=True, verbose=False, **kw):
    """Greedy search over single moves and pairwise swaps (semester credits within
    30 +/- 3, prerequisites respected, semester-1 courses fixed by default). At each
    step the change with the best simulated objective is accepted if it improves the
    objective by at least ``threshold``.

    Returns the improved rows and the list of accepted changes, each a list of
    ``(course id, old semester, new semester)``."""
    def obj(r):
        sim = Simulator(to_graph(r), N, **P, **kw)
        return sim.summary(sim.run(n, seed=seed))[objective]
    cur, hist = obj(rows), []
    for _ in range(steps):
        best = None
        for mv in all_moves(rows, N, fix_sem1):
            val = obj(apply_moves(rows, mv))
            if best is None or val > best[0]:
                best = (val, mv)
        if best is None or best[0] <= cur + threshold:
            break
        cur, rows = best[0], apply_moves(rows, best[1])
        hist.append(best[1])
        if verbose:
            print("accepted", best[1], round(cur, 4))
    return rows, hist
