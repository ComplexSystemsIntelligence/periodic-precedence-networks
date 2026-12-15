curfloat: failure tolerance, deadline risk and attrition in curricula
=====================================================================

.. image:: _static/banner.png
   :alt: curfloat
   :class: fc-banner

Prerequisite networks decide how students move through a degree programme, but whether a
failed course costs a semester, a year or the studentship depends on when courses are
scheduled, how often they are offered and which study regulations apply. **curfloat**
treats the recommended semester plan as a schedule under a periodic offering calendar and
a completion deadline. It computes the *failure tolerance* of every course (how many
failed enrolments the plan can absorb before a deadline is missed), the critical courses,
the minimal failure vectors and the deadline risk, and links them to graduation and
attrition with a student-flow simulation that applies the rules of the university.

The package comes with the eleven public curricula of the Faculty of Information
Technology, University of Pannonia, before and after its 2023 revision, and with the
scripts that recompute every table and figure of the accompanying paper.

.. code-block:: bash

   pip install git+https://github.com/ComplexSystemsIntelligence/curriculum-float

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
      :link: https://colab.research.google.com/github/ComplexSystemsIntelligence/curriculum-float/blob/main/notebooks/curfloat_tour.ipynb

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
