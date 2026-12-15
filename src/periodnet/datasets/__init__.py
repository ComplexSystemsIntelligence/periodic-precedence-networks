"""Curricula of the paper and input/output of curricula as CSV tables.

The bundled table ``data/mik_curricula.csv`` holds the eleven model curricula of the
Faculty of Information Technology, University of Pannonia, extracted from the public
curriculum documents with :mod:`periodnet.datasets.mik` (one row per course or elective
credit block). Your own curriculum can be read from a CSV file with the same columns.
"""
import os

import pandas as pd

__all__ = ["CURRICULA", "PAIRS", "LABELS", "list_curricula", "load_curriculum", "load_all",
           "read_curriculum", "write_curriculum"]

_DATA = os.path.join(os.path.dirname(__file__), "data", "mik_curricula.csv")

#: curriculum key -> (programme, source document on mik.uni-pannon.hu/docs/tantervek/)
CURRICULA = {
    "MI-2017": ("Computer Science Engineering BSc", "240801-mernokinfo-BSc-atmeneti-kepzes-KTutan.pdf"),
    "MI-2023": ("Computer Science Engineering BSc", "261110-mernokinfo-BSc-uj-kepzes-KTutan.pdf"),
    "MI-2023a": ("Computer Science Engineering BSc", "240801-mernokinfo-BSc-uj-kepzes-KTutan.pdf"),
    "PI-2017": ("Computer Science BSc", "250120-proginfo-BSc-atmeneti-kepzes-KTutan.pdf"),
    "PI-2023": ("Computer Science BSc", "261110-proginfo-BSc-uj-kepzes-KTutan.pdf"),
    "GI-2017": ("Business Informatics BSc", "240619-gazdinfo-BSc-atmeneti-kepzes-KTutan.pdf"),
    "GI-2023": ("Business Informatics BSc", "261110-gazdinfo-BSc-uj-kepzes-KTutan.pdf"),
    "EE-2017": ("Electrical Engineering BSc", "230628-vill-BSc-atmeneti-kepzes-KTutan.pdf"),
    "EE-2023": ("Electrical Engineering BSc", "260317-vill-BSc-uj-kepzes-KTutan.pdf"),
    "BP-2017": ("Engineering Informatics BProf", "240801-uzemmernok-informatikus-BProf-atmeneti-kepzes-KTutan.pdf"),
    "BP-2023": ("Engineering Informatics BProf", "261110-uzemmernok-informatikus-BProf-uj-kepzes-KTutan.pdf"),
}
#: the 2017 and 2023 curriculum of each programme
PAIRS = [("MI-2017", "MI-2023"), ("PI-2017", "PI-2023"), ("GI-2017", "GI-2023"),
         ("EE-2017", "EE-2023"), ("BP-2017", "BP-2023")]
#: labels used in the paper (MI-2023a is the 2024 edition of the 2023 curriculum)
LABELS = {"MI-2017": "CSE 2017", "MI-2023a": "CSE 2023 (2024 ed.)", "MI-2023": "CSE 2023 (2026 ed.)",
          "PI-2017": "CS 2017", "PI-2023": "CS 2023", "GI-2017": "BI 2017", "GI-2023": "BI 2023",
          "EE-2017": "EE 2017", "EE-2023": "EE 2023", "BP-2017": "EI 2017", "BP-2023": "EI 2023"}


def _rows(df):
    rows = []
    for r in df.itertuples(index=False):
        split = lambda x: [] if (not isinstance(x, str) or not x) else x.split(";")
        rows.append(dict(id=r.id, name=r.name, sem=int(r.sem), credit=int(r.credit), exam=r.exam,
                         elective=bool(r.elective), dept=r.dept if isinstance(r.dept, str) else "",
                         prereq=split(r.prereq), coreq=split(r.coreq)))
    return rows


def list_curricula():
    """Keys, programmes and nominal lengths of the bundled curricula."""
    df = pd.read_csv(_DATA)
    return df.groupby("curriculum", sort=False).agg(programme=("programme", "first"), N=("N", "first"),
                                                    items=("id", "size"), credits=("credit", "sum"))


def load_curriculum(key):
    """Items of one bundled curriculum and its nominal length ``N`` (semesters).

    Returns
    -------
    rows : list of dict
    N : int
    """
    df = pd.read_csv(_DATA)
    d = df[df.curriculum == key]
    if d.empty:
        raise KeyError(f"unknown curriculum {key!r}; choose from {sorted(df.curriculum.unique())}")
    return _rows(d), int(d.N.iloc[0])


def load_all():
    """All bundled curricula as ``{key: dict(rows=..., N=..., name=...)}`` (paper order)."""
    df = pd.read_csv(_DATA)
    return {k: dict(rows=_rows(d), N=int(d.N.iloc[0]), name=d.programme.iloc[0])
            for k, d in df.groupby("curriculum", sort=False)}


def read_curriculum(path):
    """Read a curriculum from CSV.

    Required columns: ``id``, ``sem``, ``credit``. Optional: ``name``, ``exam``
    (K/V = examination, otherwise continuous assessment; default ``V``), ``elective``
    (default False), ``prereq`` and ``coreq`` (ids separated by ``;``). Returns the
    rows and the nominal length (the largest semester).
    """
    df = pd.read_csv(path)
    for col, default in (("name", ""), ("exam", "V"), ("elective", False), ("dept", ""), ("prereq", ""), ("coreq", "")):
        if col not in df:
            df[col] = default
    df["name"] = df["name"].fillna("").astype(str)
    df.loc[df["name"] == "", "name"] = df["id"]
    rows = _rows(df)
    return rows, max(r["sem"] for r in rows)


def write_curriculum(rows, path):
    """Write items to CSV in the format read by :func:`read_curriculum`."""
    pd.DataFrame([{**r, "prereq": ";".join(r["prereq"]), "coreq": ";".join(r["coreq"])} for r in rows]).to_csv(path, index=False)
