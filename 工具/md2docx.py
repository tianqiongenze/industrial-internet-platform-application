# -*- coding: utf-8 -*-
"""Markdown → Word（docx）转换：支持标题/表格/列表/粗体/行内代码/代码块/引用/分割线"""

import re
import sys
from pathlib import Path

from docx import Document
from docx.document import Document as DocxDocument
from docx.text.paragraph import Paragraph
from docx.text.run import Run
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn


def set_cn_font(
    run: Run,
    name_cn: str = "宋体",
    name_en: str = "Calibri",
    size: float = 10.5,
    bold: bool = False,
    color: tuple[int, int, int] | None = None,
) -> None:
    run.font.name = name_en
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), name_cn)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_runs(
    par: Paragraph, text: str, size: float = 10.5, base_bold: bool = False
) -> None:
    """解析 **bold** 与 `code` 行内标记"""
    tokens = re.split(r"(\*\*.+?\*\*|`[^`]+`)", text)
    for tk in tokens:
        if not tk:
            continue
        if tk.startswith("**") and tk.endswith("**"):
            r = par.add_run(tk[2:-2])
            set_cn_font(r, size=size, bold=True)
        elif tk.startswith("`") and tk.endswith("`"):
            r = par.add_run(tk[1:-1])
            set_cn_font(r, name_cn="宋体", name_en="Consolas", size=size - 1)
            r.font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)
        else:
            r = par.add_run(tk)
            set_cn_font(r, size=size, bold=base_bold)


def flush_table(doc: DocxDocument, rows: list[str]) -> None:
    if not rows:
        return
    cells_rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells_rows = [
        r for r in cells_rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)
    ]
    if not cells_rows:
        return
    ncol = max(len(r) for r in cells_rows)
    tb = doc.add_table(rows=len(cells_rows), cols=ncol)
    tb.style = "Table Grid"
    from docx.oxml import OxmlElement

    for row in tb.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for i, row in enumerate(cells_rows):
        for j in range(ncol):
            cell = tb.cell(i, j)
            cell.paragraphs[0].text = ""
            txt = row[j] if j < len(row) else ""
            add_runs(cell.paragraphs[0], txt, size=9, base_bold=(i == 0))
            if i == 0:
                shd = cell._element.get_or_add_tcPr()
                el = OxmlElement("w:shd")
                el.set(qn("w:fill"), "DBEAFE")
                shd.append(el)
    doc.add_paragraph()


def convert(md_path: str | Path, docx_path: str | Path) -> None:
    doc = Document()
    for section in doc.sections:
        section.top_margin = section.bottom_margin = Cm(2.2)
        section.left_margin = section.right_margin = Cm(2.4)
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    with open(md_path, encoding="utf-8") as source:
        lines = source.read().splitlines()
    table_buf: list[str] = []
    in_code = False
    code_buf: list[str] = []
    for ln in lines:
        if ln.strip().startswith("```"):
            if in_code:
                for cl in code_buf:
                    p = doc.add_paragraph()
                    p.paragraph_format.space_after = Pt(0)
                    r = p.add_run(cl if cl else " ")
                    set_cn_font(
                        r,
                        name_cn="宋体",
                        name_en="Consolas",
                        size=8.5,
                        color=(55, 65, 81),
                    )
                doc.add_paragraph()
                code_buf, in_code = [], False
            else:
                flush_table(doc, table_buf)
                table_buf = []
                in_code = True
            continue
        if in_code:
            code_buf.append(ln)
            continue
        if ln.strip().startswith("|"):
            table_buf.append(ln)
            continue
        flush_table(doc, table_buf)
        table_buf = []

        s = ln.strip()
        if not s:
            continue
        if s.startswith("<!--") and "pagebreak" in s:
            doc.add_page_break()  # type: ignore[no-untyped-call]  # python-docx lacks this stub
            continue
        if s.startswith("---") and set(s) <= {"-"}:
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", s)
        if m:
            level = len(m.group(1))
            text = re.sub(r"\*\*", "", m.group(2))
            h = doc.add_heading("", level=min(level, 4))
            r = h.add_run(text)
            set_cn_font(
                r,
                name_cn="黑体",
                name_en="Calibri",
                bold=True,
                size={1: 18, 2: 14.5, 3: 12.5, 4: 11.5}[min(level, 4)],
                color=(0x1E, 0x3A, 0x8A) if level <= 2 else None,
            )
            continue
        if s.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            add_runs(p, s.lstrip("> ").strip(), size=9.5)
            for r in p.runs:
                r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
            continue
        m = re.match(r"^[-*]\s+\[( |x)\]\s+(.*)", s)  # checklist
        if m:
            p = doc.add_paragraph()
            add_runs(p, ("☑ " if m.group(1) == "x" else "☐ ") + m.group(2), size=10)
            continue
        m = re.match(r"^[-*]\s+(.*)", s)
        if m:
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, m.group(1))
            continue
        m = re.match(r"^(\d+)[.、]\s+(.*)", s)
        if m:
            p = doc.add_paragraph(style="List Number")
            add_runs(p, m.group(2))
            continue
        if s.startswith("!["):
            continue  # md 图片不在 docx 嵌入（引用相对路径不稳），仅目录版
        p = doc.add_paragraph()
        if s.startswith("**") and s.rstrip().endswith("**") and s.count("**") == 2:
            add_runs(p, s, size=10.5, base_bold=False)
        else:
            add_runs(p, s)
    flush_table(doc, table_buf)
    doc.save(str(docx_path))
    print("docx 生成：", docx_path)


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
