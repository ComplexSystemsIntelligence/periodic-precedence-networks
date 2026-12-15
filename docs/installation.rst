Installation
============

.. code-block:: bash

   pip install git+https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks
   pip install "periodnet[pdf] @ git+https://github.com/ComplexSystemsIntelligence/periodic-precedence-networks"   # with the PDF extractor

Python 3.10 or later; depends on numpy, pandas, scipy, networkx and matplotlib.
``pdfplumber`` is needed only to re-extract the curricula from their source documents.

To recompute every table and figure of the paper (about 5 minutes on a laptop):

.. code-block:: bash

   periodnet reproduce --out results          # add --quick for a ten times smaller run

To analyse a curriculum of your own (see :doc:`data` for the CSV format):

.. code-block:: bash

   periodnet analyse my_curriculum.csv
