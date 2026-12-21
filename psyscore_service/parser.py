"""Извлечение текста правил подсчёта из .docx / .pdf для окна редактирования психолога.
.doc (старый бинарный Word) НЕ поддерживается намеренно (чтобы не тащить LibreOffice в Docker)."""
import io, re

MAX_CHARS = 30000
DOC_HINT = ("Старый формат .doc не поддерживается. Откройте файл в Word/LibreOffice и сохраните как .docx "
            "(или .pdf), либо вставьте текст методики в окно вручную.")

def _cell(c):
    parts = [p.strip() for p in c.text.split("\n") if p.strip()]
    out = ""
    for p in parts:   # склейка чисел, разорванных переносом в ячейке: «6» + «8-170» -> «68-170»
        if out and re.search(r"\d$", out) and re.match(r"^\d[\d\-–]*$", p) and len(out) <= 2:
            out += p
        else:
            out += (" " if out else "") + p
    return out.replace("|", "\\|")

def _table_md(tbl):
    rows = []
    for r in tbl.rows:
        cells, prev = [], None
        for c in r.cells:           # объединённые ячейки python-docx повторяет — убираем дубли подряд
            if prev is not None and c._tc is prev: continue
            prev = c._tc; cells.append(_cell(c))
        rows.append(cells)
    rows = [r for r in rows if any(x for x in r)]
    if not rows: return ""
    w = max(len(r) for r in rows); rows = [r + [""] * (w - len(r)) for r in rows]
    md = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * w]
    md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(md)

def docx_to_markdown(data):
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = docx.Document(io.BytesIO(data)); out = []
    for el in d.element.body.iterchildren():
        tag = el.tag.split("}")[-1]
        if tag == "p":
            p = Paragraph(el, d); t = p.text.strip()
            if not t: out.append(""); continue
            st = (p.style.name or "") if p.style is not None else ""
            m = re.match(r"Heading (\d)", st)
            out.append(("#" * min(int(m.group(1)), 4) + " " + t) if m else t)
        elif tag == "tbl":
            out.append(_table_md(Table(el, d)))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()

def pdf_to_markdown(data):
    try:
        import pymupdf4llm, pymupdf
        doc = pymupdf.open(stream=data, filetype="pdf")
        return pymupdf4llm.to_markdown(doc).strip()
    except ImportError:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return "\n\n".join((p.extract_text() or "") for p in pdf.pages).strip()

def clean_text(t):
    t = t.replace("\u00ad", "").replace("\u00a0", " ")           # мягкие переносы, nbsp
    t = re.sub(r"[ \t]+\n", "\n", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()

def parse_document(filename, data, max_chars=MAX_CHARS):
    name = (filename or "").lower(); warnings = []; text = ""
    if name.endswith(".doc"):
        return dict(text="", char_count=0, limit=max_chars, too_long=False, warnings=[DOC_HINT], ok=False)
    try:
        if name.endswith(".docx"): text = docx_to_markdown(data)
        elif name.endswith(".pdf"): text = pdf_to_markdown(data)
        else:
            return dict(text="", char_count=0, limit=max_chars, too_long=False,
                        warnings=["Поддерживаются только .docx и .pdf. Либо вставьте текст вручную."], ok=False)
    except Exception as e:
        return dict(text="", char_count=0, limit=max_chars, too_long=False,
                    warnings=[f"Не удалось прочитать файл ({type(e).__name__}). Вставьте текст вручную."], ok=False)
    text = clean_text(text); n = len(text)
    if n < 200: warnings.append("Извлечено очень мало текста: возможно, это скан. Вставьте текст вручную.")
    if n > max_chars: warnings.append(f"Текст длиннее лимита ({n} > {max_chars}). Оставьте только правила подсчёта и ключ; пункты анкеты можно сократить.")
    if re.search(r"(?m)^\s*(\d+\s*){40,}$", text): warnings.append("Похоже, в тексте осталась пустая сетка бланка ответов — удалите её.")
    if "|" in text and n and text.count("|") / n > 0.2: warnings.append("Много табличной разметки: проверьте, что ключ читается корректно.")
    return dict(text=text, char_count=n, limit=max_chars, too_long=n > max_chars, warnings=warnings, ok=True)
