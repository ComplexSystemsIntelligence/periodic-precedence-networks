Results of the paper
====================

All numbers on this page are produced by ``periodnet reproduce``; the tables are stored in
`results/tables <https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/tree/main/results/tables>`_
and the figures in
`results/figures <https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks/tree/main/results/figures>`_.
Course pass rates are not public, so the simulation holds them fixed across curricula. The
pass probabilities at reference ability (0.785 for examination courses, 0.899 for
continuous assessment; 0.747 and 0.865 averaged over the ability distribution) were
calibrated so that the 2017 computer science engineering curriculum loses half of its
entrants, within the range reported nationally for informatics bachelor programmes. All
comparisons are therefore common-policy counterfactuals: they show how the curricula
would perform under the same rules and pass probabilities, not how historical cohorts
fared.

Critical courses in the current curriculum
------------------------------------------

.. image:: _static/fig_network_MI2023.png
   :alt: prerequisite network of the computer science engineering curriculum

The 2024 and 2026 editions of the 2023 computer science engineering curriculum have the
same links, longest chain, structural complexity, width and disjoint chains. In the 2026
edition, however, the networking chain (English language examination, Computer networks I,
Computer security, Telecommunication networks) is critical: a single failed enrolment
anywhere on it delays graduation by a year. The 2026 edition has 12 critical items for
on-time completion against 10, and 16 minimal failure vectors of size two for completion
within N+2 semesters against 9. In every curriculum no item is critical for N+2, as the
proposition predicts.

The first-semester milestone
----------------------------

Under yearly offering every compulsory first-semester course tolerates exactly one failure with
respect to the milestone "pass by semester 3". The probability of missing the milestone in the
simplified model (``milestone_risk.csv``) ranks the eleven curricula exactly as the full simulation
ranks dismissals under the first-semester rule (Spearman 1.0) and lies 1.3 to 2.3 percentage
points above them. Offering these courses in every semester doubles their tolerance and roughly
halves the risk.

Deadline risk
-------------

At the calibrated failure rates the expected number of critical first failures exceeds one
in nine of the eleven curricula, so it is a count and not a probability. The lower bound
is respected everywhere, and the union approximation for N+2 exceeds one in five
curricula. As rankings the closed forms are informative: the Spearman correlation across
the eleven curricula is 0.94 between the expected critical first failures and the exact
simplified-model risk of missing N, and 0.85 between the union approximation and the risk
of missing N+2 (``deadline_risk.csv``).

What the indicators reveal
--------------------------

.. image:: _static/fig_metric_validity.png
   :alt: within-plan correlations of indicators with simulated outcomes

Three variant experiments edit the schedule only, the prerequisites only, or both (600
variants of ten base plans each, 10,000 simulated students per plan). Within plans, the
expected number of critical first failures correlates with graduation within N+2
semesters at ρ = −0.84 (cluster-bootstrap interval −0.87 to −0.81) when both are edited,
−0.87 for schedule edits and −0.83 for prerequisite edits; structural and passability
complexity reach −0.51 in the combined experiment and do not respond to schedule edits.
With whole programmes held out, the calendar-aware feature set predicts the within-plan
ranking of timely completion with ρ = 0.83, against 0.48 for structural and pass-rate
weighted sets of the same size (``held_out_prediction.csv``). Attrition follows the number
of first-semester examinations (ρ = 0.57; 0.81 when only the schedule changes).

The 2023 curriculum revision
----------------------------

.. image:: _static/fig_old_vs_new.png
   :alt: simulated outcomes before and after the 2023 revision

Under the reference parameters attrition is lower under the 2023 curricula in all five
programmes, by 2.6 to 6.8 percentage points, because the revision cut first-semester
examinations. Across 30 Latin-hypercube parameter vectors, each recalibrated to the same
attrition target (``calibration_robustness.csv``), the gains in attrition and in
graduation within N+2 semesters are robust for computer science, business informatics and
engineering informatics. For computer science engineering the sign of both effects
depends on the parameters, and in electrical engineering graduation within N+2 semesters
falls under 27 of the 30 vectors. Pass rates scaled with course credits (grey) remove
most of the attrition gain.

Two kinds of critical courses
-----------------------------

.. image:: _static/fig_importance_MI2023.png
   :alt: course importance as a coupled intervention

A forced failure at the first enrolment of a course on the networking chain lowers
graduation within N+2 semesters by 11 to 14 percentage points of all entrants (24 points
among the students who reach Computer security) but barely changes attrition. A failure
in a first-semester mathematics or programming course raises attrition by 8 to 11 points.
Error bars are 95% intervals from paired differences.

Standard node centralities find these courses only in part (``importance_vs_centrality.csv``).
For timely completion the negative float is the strongest correlate of importance
(ρ = 0.64); the blocking and delay factors, their sum and PageRank on the reversed network
reach 0.46 to 0.54, and betweenness carries little information. For attrition the float
carries none (ρ = 0.01), and the best single predictor is whether a course belongs to the
first semester (ρ = 0.68).

Interventions
-------------

Extra offerings (a course taught in every semester instead of once a year) are compared
at equal budgets (``extra_offerings_budget.csv``). Ranked by their single effect, one to
four extra offerings raise graduation within N+2 semesters by 2.7 to 5.5 points; the same
number of first-semester courses lowers attrition by 1.3 to 5.2 points; random choices
achieve a fraction of either.

.. list-table:: Computer science engineering curriculum (percent of entrants, 100,000 simulated students)
   :header-rows: 1

   * - Scenario
     - within N
     - within N+2
     - attrition
   * - Current curriculum (2026 edition)
     - 13.2
     - 39.5
     - 46.5
   * - Greedy re-scheduling candidates (three steps)
     - 16.8
     - 43.4
     - 46.3
   * - Semester-1 courses offered every semester
     - 13.8
     - 43.0
     - 39.1
   * - Candidates and semester-1 courses every semester
     - 17.6
     - 47.7
     - 38.9

The greedy search selected the reversal of the 2026 amendment as its first step. Thirty
random sets of three admissible changes reach 39.0% within N+2 on average (best 41.7%),
so the gain comes from the selected changes, not from re-scheduling as such. Offering the
first-semester courses in every semester lowers attrition by 7.4 points; extending the
first-semester deadline to four semesters has no effect under yearly offering.

Recomputing the results
-----------------------

.. code-block:: bash

   pip install git+https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks
   periodnet reproduce --out results

The run calibrates the pass probabilities, computes tolerance profiles and deadline risks,
simulates all scenarios, the three variant experiments with cluster bootstrap and held-out
prediction, the recalibrated parameter sweep, the importance measures, the extra-offering
and re-scheduling experiments and the policy scenarios, and writes the CSV tables, the
figures and the LaTeX rows of the paper's tables (about 10 minutes on a laptop). With the
same package version the outputs are identical to the stored ones.
