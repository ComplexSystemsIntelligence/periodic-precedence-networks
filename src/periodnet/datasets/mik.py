"""Extraction of model curricula from the public PDF documents of the Faculty of
Information Technology, University of Pannonia (requires ``pdfplumber``).

The semester tables of the 'Modelltanterv' section are read with pdfplumber; course
codes, credits, assessment types, prerequisites and corequisites (codes in
parentheses) are taken from the table columns, physical education is dropped and each
row of elective credits becomes an elective credit block. The credit total of every
semester is checked against the total printed in the document.
"""
import os
import re
import urllib.request

from . import CURRICULA

__all__ = ["BASE_URL", "download", "parse_pdf", "to_courses", "build", "extract"]

BASE_URL = "https://mik.uni-pannon.hu/docs/tantervek/"
CODE_RE = re.compile(r"\(?[A-Z]{2,}[0-9][0-9A-Za-zÁÉÍÓÖŐÚÜŰ]{2,}\)?\*?")
CODE_OK = re.compile(r"^[A-Z]{2,}[0-9][0-9A-Za-zÁÉÍÓÖŐÚÜŰx]{2,}$")
HEAD_RE = re.compile(r"^(\d{1,2})\.\s*félév(\s*/?\s*Semester\s*\d+)?$", re.I)


def _clean(s):
    return (s or "").replace("\n", " ").strip()


def download(key, pdf_dir="curricula_pdf"):
    """Download the source document of a curriculum (if not yet on disk)."""
    os.makedirs(pdf_dir, exist_ok=True)
    fn = CURRICULA[key][1]
    path = os.path.join(pdf_dir, fn)
    if not os.path.exists(path):
        urllib.request.urlretrieve(BASE_URL + fn, path)
    return path


def parse_pdf(path):
    """Rows of the semester tables of the model curriculum."""
    import pdfplumber
    pdf = pdfplumber.open(path)
    out, started, sem, need_head = [], False, None, False
    for pi, p in enumerate(pdf.pages):
        txt = p.extract_text() or ""
        if not started:
            if re.search(r"^(Modelltanterv|Mintatanterv)", txt, re.M):
                started = True
            else:
                continue
        heads = [(ln["top"], int(HEAD_RE.match(ln["text"].strip()).group(1)))
                 for ln in p.extract_text_lines() if HEAD_RE.match(ln["text"].strip())]
        stop, prev_bottom = False, -1
        for tb in p.find_tables():
            y0 = tb.bbox[1]
            hs = [s for (y, s) in heads if prev_bottom - 2 < y < y0 + 2]
            prev_bottom = tb.bbox[3]
            if hs and (sem is None or hs[-1] > sem):
                sem, need_head = hs[-1], False
            elif need_head:
                stop = True
                break
            for r in tb.extract():
                r = [_clean(c) for c in r]
                if not any(r) or r[0].lower().startswith("tantárgy neve"):
                    continue
                out.append(dict(sem=sem, cells=r, page=pi + 1))
                if r[0].startswith("Összesen"):
                    need_head = True
        if stop:
            break
    return out


def to_courses(rows):
    """Typed records (course, elective row or semester total) from table rows."""
    C = []
    for r in rows:
        c = r["cells"]
        if len(c) < 6:
            continue
        name, code = c[0], c[1]
        if name.startswith("Összesen"):
            num = re.findall(r"\d+", c[3])
            C.append(dict(sem=r["sem"], kind="total", credit=int(num[0]) if num else None))
            continue
        cr = re.findall(r"\d+", c[3])
        toks = CODE_RE.findall(c[5] if len(c) > 5 else "")
        C.append(dict(sem=r["sem"], page=r["page"],
                      kind="course" if code else ("elective" if "választható" in name.lower() else "other"),
                      name=name, code=code.replace(" ", ""), hrs=c[2], credit=int(cr[0]) if cr else None,
                      prereq=[t.strip("*") for t in toks if not t.startswith("(")],
                      coreq=[t.strip("()*") for t in toks if t.startswith("(")], dept=c[4]))
    return C


def _norm(code):
    code = code.replace(" ", "").strip("*")
    return code[2:] if code.startswith("VE") and len(code) > 8 else code


def _is_elective(name):
    n = name.lower()
    return ("választ" in n) or ("vál." in n) or n.startswith("differenciált")


def build(C):
    """Items of the model curriculum with resolved prerequisite codes.

    Returns ``rows, dropped, N`` where ``dropped`` lists prerequisite references that
    point outside the compulsory tables."""
    rows, seen, k = [], set(), 0
    maxsem = max(c["sem"] for c in C if c["kind"] == "total" and c["sem"])
    for c in C:
        if c["sem"] is None or c["sem"] > maxsem:
            continue
        if c["kind"] == "total":
            if c["sem"] == maxsem:
                break
            continue
        if c["sem"] == maxsem and c["credit"] is None:
            break
        name = c.get("name", "")
        if c["kind"] == "course" and CODE_OK.match(c["code"].replace(" ", "")):
            code = _norm(c["code"])
            if code.startswith("PETO") or "Testnevelés" in name or c["credit"] is None or code in seen:
                continue
            seen.add(code)
            m = re.search(r"\b([KVFAÉ])\b", c["hrs"] or "")
            rows.append(dict(id=code, name=name, sem=c["sem"], credit=c["credit"], exam=m.group(1) if m else "F",
                             elective=False, dept=c["dept"], prereq=[_norm(x) for x in c["prereq"]],
                             coreq=[_norm(x) for x in c["coreq"]], page=c.get("page")))
        elif _is_elective(name) and not c.get("code") and c["credit"]:
            k += 1
            rows.append(dict(id=f"ELEC{k}", name=name.split(" Optional")[0], sem=c["sem"], credit=c["credit"],
                             exam="F", elective=True, dept="", prereq=[], coreq=[], page=c.get("page")))
    ids = {r["id"] for r in rows}

    def resolve(p):
        if p in ids:
            return p
        cand = [i for i in ids if i.startswith(p) or p.startswith(i)]
        return cand[0] if len(cand) == 1 else None

    dropped = []
    for r in rows:
        for fld in ("prereq", "coreq"):
            new = []
            for p in r[fld]:
                q = resolve(p)
                if q and q != r["id"]:
                    new.append(q)
                else:
                    dropped.append((r["id"], p))
            r[fld] = sorted(set(new))
    return rows, dropped, maxsem


def extract(key, pdf_dir="curricula_pdf"):
    """Download (if needed) and extract one bundled curriculum from its source document."""
    rows, dropped, N = build(to_courses(parse_pdf(download(key, pdf_dir))))
    return rows, N, dropped
