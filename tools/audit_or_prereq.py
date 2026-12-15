"""List prerequisite cells with alternatives ('A vagy B' = A or B) in the source documents."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from periodnet.datasets import mik, CURRICULA  # noqa: E402

pdf_dir = sys.argv[1] if len(sys.argv) > 1 else "curricula_pdf"
for k, (prog, fn) in CURRICULA.items():
    rows = mik.parse_pdf(os.path.join(pdf_dir, fn))
    for r in rows:
        c = r["cells"]
        if len(c) > 5 and ("vagy" in c[5] or "[" in c[5]):
            print(k, r["page"], r["sem"], c[1], "|", c[5])
