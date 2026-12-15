Data
====

Bundled curricula
-----------------

The Faculty of Information Technology of the University of Pannonia publishes its
curricula, including the model curriculum with recommended semesters, credits,
assessment types and prerequisites, at
`mik.uni-pannon.hu <https://mik.uni-pannon.hu/hallgatoknak/tantervek-orarendek-tananyagok/tantervek>`_.
In 2023 the faculty replaced the curricula introduced in 2017. The package bundles the
current documents of both generations for five programmes and the 2024 edition of the
2023 computer science engineering curriculum.

.. list-table::
   :header-rows: 1

   * - Key
     - Programme
     - Generation
   * - ``MI-2017``, ``MI-2023``, ``MI-2023a``
     - Computer Science Engineering BSc (mérnökinformatikus)
     - 2017; 2023 (2026 edition); 2023 (2024 edition)
   * - ``PI-2017``, ``PI-2023``
     - Computer Science BSc (programtervező informatikus)
     - 2017; 2023
   * - ``GI-2017``, ``GI-2023``
     - Business Informatics BSc (gazdaságinformatikus)
     - 2017; 2023
   * - ``EE-2017``, ``EE-2023``
     - Electrical Engineering BSc (villamosmérnök)
     - 2017; 2023
   * - ``BP-2017``, ``BP-2023``
     - Engineering Informatics BProf (üzemmérnök-informatikus)
     - 2017; 2023

.. code-block:: python

   import periodnet as pn
   pn.list_curricula()
   rows, N = pn.load_curriculum("MI-2023")

The semester tables were extracted with :mod:`periodnet.datasets.mik`; the credit total
of every semester matched the total printed in the document. Physical education is
excluded, each row of elective credits becomes an elective block, and four prerequisite
references to courses outside the compulsory tables were dropped.
:func:`periodnet.datasets.mik.extract` repeats the extraction from the source documents.

Your own curriculum
-------------------

A curriculum CSV has one row per course or elective block:

.. list-table::
   :header-rows: 1

   * - Column
     - Meaning
   * - ``id``
     - unique identifier (required)
   * - ``sem``
     - recommended semester, 1, 2, ... (required)
   * - ``credit``
     - credits (required)
   * - ``name``
     - course name
   * - ``exam``
     - ``K`` or ``V`` for examination courses, ``F``, ``É`` or ``A`` for continuous assessment (default ``V``)
   * - ``elective``
     - ``True`` for a block of elective credits (default ``False``)
   * - ``prereq``
     - identifiers of prerequisites, separated by ``;``
   * - ``coreq``
     - identifiers of corequisites (may be passed in the same semester), separated by ``;``

.. code-block:: python

   rows, N = pn.read_curriculum("my_curriculum.csv")
   pn.analyse(rows, N)

Study regulations
-----------------

The dismissal rules are those of the Student Requirements System (Hallgatói
Követelményrendszer) of the University of Pannonia, version of 10 June 2026, and the
filter conditions printed in each curriculum. All of them are arguments of
:class:`periodnet.Simulator` and can be changed to the rules of another institution.
