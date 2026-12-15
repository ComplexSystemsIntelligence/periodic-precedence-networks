API reference
=============

.. currentmodule:: periodnet

Networks and structural indicators
----------------------------------

.. autosummary::
   :toctree: generated

   network
   to_graph
   longest_chain
   delay_blocking
   dag_width
   vertex_disjoint_paths

Calendar and failure tolerance
------------------------------

.. autosummary::
   :toctree: generated

   period
   start
   lag
   common_period
   next_offered
   safety_times
   latest_finish
   floats
   tolerated_failures
   tolerance_profile
   critical_items
   completion_time
   finish_times
   meets_deadlines
   completion_times
   late_matrix
   minimal_failure_vectors
   cut_sets
   metrics
   analyse

Deadline risk
-------------

.. autosummary::
   :toctree: generated

   expected_critical_failures
   critical_failure_probability
   order2_union_bound
   simplified_deadline_risk
   deadline_risk_table
   milestone_risk

Student-flow simulation
-----------------------

.. autosummary::
   :toctree: generated

   Simulator
   params
   calibrate
   credit_scaled
   make_sim
   birnbaum

Curriculum design
-----------------

.. autosummary::
   :toctree: generated

   first_year_load
   variant
   signature
   random_swaps
   apply_moves
   feasible_moves
   all_moves
   greedy_reschedule

Experiments of the paper
------------------------

.. autosummary::
   :toctree: generated

   experiments.tolerance_table
   experiments.risk_table
   experiments.variant_experiment
   experiments.edit_statistics
   experiments.cluster_bootstrap
   experiments.per_base_correlations
   experiments.held_out_prediction
   experiments.calibration_robustness
   experiments.marginal_pass_rates
   experiments.competing_risks
   experiments.extra_offerings
   experiments.random_rescheduling
   experiments.importance_vs_centrality
   experiments.milestone_table

Data
----

.. autosummary::
   :toctree: generated

   list_curricula
   load_curriculum
   load_all
   read_curriculum
   write_curriculum
   datasets.mik.extract

Figures and reproduction
------------------------

.. autosummary::
   :toctree: generated

   viz.plot_network
   viz.plot_validity
   viz.plot_validity_clustered
   viz.plot_old_new
   viz.plot_importance
   viz.plot_competing
   viz.plot_tolerance
   reproduce.run
