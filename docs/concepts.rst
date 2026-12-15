Concepts
========

A calendar-constrained curriculum
---------------------------------

A curriculum is a directed acyclic graph of *items*: compulsory courses and blocks of
elective credits. Each item :math:`v` has a recommended semester :math:`s(v)`, credits
and an assessment type. An edge :math:`(u,v)` is a prerequisite (:math:`u` passed in an
earlier semester, :math:`\ell(u,v)=1`) or a corequisite (same semester allowed,
:math:`\ell(u,v)=0`). Item :math:`v` is offered in the semesters
:math:`A_v=\{t\ge 1: t\equiv s(v) \pmod{r_v}\}`: compulsory courses once a year
(:math:`r_v=2`), elective blocks in any semester (:math:`r_v=1`). The recommended plan is
a project schedule with periodic opportunities: courses are activities, prerequisites are
precedence constraints and a completion deadline :math:`H\ge N` is the milestone.

Failure vectors and completion time
-----------------------------------

A failure vector :math:`k` counts the failed enrolments of each item before its first
success. In the *simplified schedule model* (items taken as early as the plan, the
prerequisites and the calendar allow; no credit cap, no dismissal) item :math:`v` is
passed in semester

.. math::

   T_v(k)=a_v\Bigl(\max\bigl\{s(v),\ \max_{(u,v)\in E}(T_u(k)+\ell(u,v))\bigr\}\Bigr)+r_v k_v,

where :math:`a_v(t)` is the next offered semester not before :math:`t`
(:func:`curfloat.completion_time`, vectorised in :func:`curfloat.completion_times`).

Latest finish, float and tolerance
----------------------------------

The latest finish for deadline :math:`H` is computed backwards,

.. math::

   \mathrm{LF}_H(v) = \pi_v\Bigl(\min\bigl\{H,\ \min_{(v,w)\in E}(\mathrm{LF}_H(w)-\ell(v,w))\bigr\}\Bigr),

where :math:`\pi_v` rounds down to the last semester in which :math:`v` is offered. The
*float* is :math:`F_H(v)=\mathrm{LF}_H(v)-s(v)` (:func:`curfloat.floats`), the
*tolerance* is :math:`K_v(H)=\lfloor F_H(v)/r_v\rfloor`
(:func:`curfloat.tolerated_failures`), and items with :math:`K_v(H)=0` are *critical*
(:func:`curfloat.critical_items`). The safety time of an edge,
:math:`\sigma(u,v)=s(v)-s(u)-\ell(u,v)`, is only local slack; the float is its minimum
accumulated along chains to the end of the programme.

**Proposition.** In the simplified model (i) :math:`T(k)` is non-decreasing in every
component of :math:`k`; (ii) a single item failed :math:`k_v` times keeps the deadline if
and only if :math:`k_v\le K_v(H)`; (iii) if all offering periods are at most two and the
plan completes by :math:`N`, no item is critical for :math:`H=N+2`. The test suite checks
all three parts on the bundled curricula, and the single-failure delays also against the
simulator.

Minimal failure vectors
-----------------------

A failure vector is *minimal* for :math:`H` if it misses the deadline and removing any
one failure restores it (:func:`curfloat.minimal_failure_vectors`). Critical items are
the minimal vectors of size one; the minimal vectors of size two are the pairs of failures
(including a second failure of the same item) that break a deadline no single failure
breaks. With unlimited retakes, classical path and cut sets are trivial because every
course must eventually be passed; once success means *graduation by a deadline*, the
minimal failure vectors describe where the plan is fragile.

Deadline risk
-------------

A student with ability :math:`\theta\sim\mathcal N(0,\tau^2)` passes an enrolment of
:math:`v` with probability :math:`p_v(\theta)=\operatorname{logit}^{-1}(\operatorname{logit}(p_v)+\theta)`.
:func:`curfloat.risk.simplified_deadline_risk` samples :math:`\theta` and :math:`k` and
returns :math:`\Pr(T(k)>H)` exactly up to sampling error. Three closed forms are compared
with it (:func:`curfloat.risk.deadline_risk_table`):

* :math:`E_H=\sum_{v\in C_H}q_v(0)`, the *expected number of critical first failures* —
  a count, not a probability;
* :math:`L_H`, the probability that at least one critical item fails at its first
  enrolment — a lower bound on the risk;
* :math:`U_2`, the summed probability of the minimal vectors of size two — a union-type
  approximation that is accurate only when failures are rare.

At realistic failure rates the closed forms rank curricula like the exact risk but do not
reproduce its level.

Student flow under study regulations
------------------------------------

:class:`curfloat.Simulator` follows cohorts semester by semester. In each semester a
student considers the items in order of recommended semester (ties in topological order)
and enrols if the item is offered, its recommended semester has come, its prerequisites
were passed earlier, its corequisites are passed or taken now and the credit cap allows.
Dismissal is checked in a fixed order: attempt limit (three failed enrolments, i.e. six
failed examinations), the first-semester rule (end of the third active semester), the
credit filter (75 credits by the end of semester 5), voluntary exit after a poor
semester, and finally the time limit of twice the nominal length. All curricula are
evaluated under the same rules and pass probabilities, so comparisons are *common-policy
counterfactuals*, not reconstructions of historical cohorts.

Course importance
-----------------

:func:`curfloat.birnbaum` compares two coupled interventions on the first enrolment of a
course, a forced pass and a forced failure, with common random numbers. The entrant-level
difference is an intent-to-intervene effect; dividing by the share of entrants who reach
the course gives the effect among those who reach it. Standard errors come from the paired
per-student differences.
