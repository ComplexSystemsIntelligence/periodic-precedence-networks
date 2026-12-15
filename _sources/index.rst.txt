periodnet: failure tolerance and deadline risk in periodic precedence networks
==============================================================================

.. image:: _static/banner.png
   :alt: periodnet
   :class: fc-banner

Many processes consist of interdependent tasks that can be attempted only in recurring
windows: a course offered once a year, a clinical service on fixed weekdays, a board that
meets monthly. **periodnet** models them as *periodic precedence networks* with deadlines and
milestones. It computes how many failures every task tolerates, the critical tasks and the
minimal combinations of failures that make a deadline unreachable, the exact deadline and
milestone risk, rule-aware flows through the network and the importance of each task.

The package comes with the eleven public curricula of the Faculty of Information
Technology, University of Pannonia, before and after its 2023 revision, and with the
scripts that recompute every table and figure of the accompanying paper.

.. code-block:: bash

   pip install git+https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks

.. grid:: 1 2 2 3
   :gutter: 3

   .. grid-item-card:: Concepts
      :link: concepts
      :link-type: doc

      Safety time, float and critical courses; cut sets for timely completion; the
      student-flow model and the study regulations.

   .. grid-item-card:: Example gallery
      :link: auto_examples/index
      :link-type: doc

      From the float of one curriculum and your own CSV to simulated cohorts, course
      importance, re-scheduling and the 2023 revision.

   .. grid-item-card:: Results of the paper
      :link: results
      :link-type: doc

      Which indicators capture tightness, what the revision changed, critical courses
      and a re-scheduling proposal, with all numbers recomputed.

   .. grid-item-card:: Tour notebook
      :link: https://colab.research.google.com/github/ComplexSystemsIntelligence/periodic-precedence-networks/blob/main/notebooks/periodnet_tour.ipynb

      The complete implementation in readable cells, run on the paper's data in Google
      Colab.

   .. grid-item-card:: Data
      :link: data
      :link-type: doc

      The eleven curricula, how they were extracted from the public documents and how
      to describe your own curriculum.

   .. grid-item-card:: API reference
      :link: api/index
      :link-type: doc

      Graphs and structural indicators, schedule quantities, the simulator, importance,
      design and figures.

.. toctree::
   :maxdepth: 1
   :hidden:

   installation
   concepts
   auto_examples/index
   results
   data
   api/index
   citing
   changelog
