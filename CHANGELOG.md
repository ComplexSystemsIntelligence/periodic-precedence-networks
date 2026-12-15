# Changelog

## 1.0.0 (2026-12-15)

First public release accompanying the paper *Calendar-constrained reliability of course-prerequisite networks: failure tolerance,
deadline risk and attrition*
(G. Bohár, L. Gadár, J. Abonyi).

- Offering calendar, safety time, latest finish, float, failure tolerance, critical
  courses, completion time under failure vectors and minimal failure vectors.
- Deadline risk: expected critical first failures, lower bound, union approximation and
  the exact risk of the simplified schedule model.
- Rule-aware Monte Carlo student-flow simulator with attempt limits, first-semester rule,
  credit filter, maximum duration, ability heterogeneity, voluntary exit and extra
  offerings.
- Course importance as a coupled intervention with paired standard errors and reach.
- Variant experiments (schedule, prerequisites or both) with cluster bootstrap and
  held-out prediction, recalibrated parameter sweeps, competing risks, extra-offering
  budgets, greedy and random re-scheduling.
- Eleven curricula of the Faculty of Information Technology, University of Pannonia,
  with source document and page for every course, and the PDF extractor that produced them.
- `curfloat reproduce` recomputes all tables and figures of the paper.
