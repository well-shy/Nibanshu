"""
Generate Word checklist from docs/project-management/reports/VISUAL_POLISH_EXECUTION_PLAN.md
Run from repo root: python scripts/build_visual_polish_docx.py
Output: docs/project-management/reports/VISUAL_POLISH_EXECUTION_PLAN.docx
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, Cm
def set_cell_shading(cell, fill_hex: str) -> None:
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill_hex)
    cell._tc.get_or_add_tcPr().append(shd)


def add_inline_bold(paragraph, text: str) -> None:
    parts = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text)
    for p in parts:
        if not p:
            continue
        if p.startswith("**") and p.endswith("**"):
            run = paragraph.add_run(p[2:-2])
            run.bold = True
        elif p.startswith("`") and p.endswith("`"):
            run = paragraph.add_run(p[1:-1])
            run.font.name = "Consolas"
        else:
            paragraph.add_run(p)


def is_table_separator(line: str) -> bool:
    s = line.strip()
    return bool(re.match(r"^\|?[\s\-:|]+\|?$", s)) and "---" in s.replace(" ", "")


def parse_table_row(line: str) -> list[str]:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return cells


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    md_path = root / "docs/project-management/reports/VISUAL_POLISH_EXECUTION_PLAN.md"
    out_path = root / "docs/project-management/reports/VISUAL_POLISH_EXECUTION_PLAN.docx"
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    style = doc.styles["Normal"]
    style.font.name = "Microsoft YaHei"
    style.font.size = Pt(11)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

    title = doc.add_heading("视觉资产与版式专项 · 执行方案（核对用）", 0)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    intro = doc.add_paragraph()
    intro.add_run(
        "以下内容由 VISUAL_POLISH_EXECUTION_PLAN.md 自动生成，可在 Word 中逐项勾选确认。"
    ).italic = True

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "---":
            i += 1
            continue

        if stripped.startswith("# "):
            doc.add_heading(stripped[2:].strip(), level=1)
            i += 1
            continue

        if stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=2)
            i += 1
            continue

        if stripped.startswith("### "):
            doc.add_heading(stripped[4:].strip(), level=3)
            i += 1
            continue

        if stripped.startswith("|") and "|" in stripped[1:]:
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not is_table_separator(lines[i]):
                    table_lines.append(lines[i])
                i += 1
            if len(table_lines) >= 1:
                rows = [parse_table_row(L) for L in table_lines]
                ncols = max(len(r) for r in rows)
                for r in rows:
                    while len(r) < ncols:
                        r.append("")
                tbl = doc.add_table(rows=len(rows), cols=ncols)
                tbl.style = "Table Grid"
                for ri, row_cells in enumerate(rows):
                    for ci, cell_text in enumerate(row_cells):
                        cell = tbl.rows[ri].cells[ci]
                        cell.text = ""
                        p = cell.paragraphs[0]
                        add_inline_bold(p, cell_text)
                        if ri == 0:
                            set_cell_shading(cell, "F2F2F2")
                            for run in p.runs:
                                run.bold = True
            continue

        if stripped.startswith("- [ ] "):
            p = doc.add_paragraph(style="List Paragraph")
            p.paragraph_format.left_indent = Cm(0.5)
            run = p.add_run("☐ ")
            run.font.size = Pt(12)
            add_inline_bold(p, stripped[6:].strip())
            i += 1
            continue

        if re.match(r"^[\-\*]\s+", stripped) and not stripped.startswith("- ["):
            body = re.sub(r"^[\-\*]\s+", "", stripped)
            p = doc.add_paragraph(style="List Bullet")
            add_inline_bold(p, body)
            i += 1
            continue

        if re.match(r"^\d+\.\s+", stripped):
            body = re.sub(r"^\d+\.\s+", "", stripped)
            p = doc.add_paragraph(style="List Number")
            add_inline_bold(p, body)
            i += 1
            continue

        p = doc.add_paragraph()
        add_inline_bold(p, stripped)
        i += 1

    doc.add_paragraph()
    foot = doc.add_paragraph()
    foot.add_run(f"源文件：{md_path.relative_to(root)}").font.size = Pt(9)
    foot.add_run("  ·  ").font.size = Pt(9)
    foot.add_run("生成后可在 Word「开发工具」中自行插入复选框内容控件（如需可打印勾选的正式版）。").font.size = Pt(
        9
    )

    doc.save(out_path)
    print(f"Wrote: {out_path}")


if __name__ == "__main__":
    main()
