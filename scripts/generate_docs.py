# -*- coding: utf-8 -*-
"""把采集到的题目 JSONL 合并去重（含答案/解析），生成 Excel / Word / CSV 题库文档。"""
import json
import os
import glob
from collections import defaultdict

BASE = r"D:\DeepSeek\caucm9"
OUT_DIR = BASE
TITLE = "M9机务英语 M9机务执照英语"


def read_jsonl(path):
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                continue
    return out


records = {}
for path in [os.path.join(BASE, "questions.jsonl"), os.path.join(BASE, "missing.jsonl")]:
    for d in read_jsonl(path):
        n = d.get("n")
        if not isinstance(n, int):
            continue
        if n not in records or len(d.get("options") or []) > len(records[n].get("options") or []):
            records[n] = d

answers = {}
for d in read_jsonl(os.path.join(BASE, "answers.jsonl")):
    n = d.get("n")
    if isinstance(n, int) and d.get("answer"):
        answers[n] = d

items = []
for n in sorted(records):
    d = records[n]
    a = answers.get(n) or {}
    d["answer"] = a.get("answer", "")
    d["analysis"] = a.get("analysis", "")
    items.append(d)

print("TOTAL", len(items), "RANGE", items[0]["n"] if items else None, items[-1]["n"] if items else None,
      "WITH_ANSWER", sum(1 for d in items if d["answer"]))

groups = defaultdict(list)
for d in items:
    groups[d.get("qtype") or "未分类"].append(d)

max_opts = max((len(d.get("options") or []) // 2 for d in items), default=3)

# ---------- CSV ----------
csv_path = os.path.join(OUT_DIR, "题库.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    import csv
    w = csv.writer(f)
    head = ["序号", "题型", "题目"] + [f"选项{chr(65+i)}" for i in range(max_opts)] + ["正确答案", "解析"]
    w.writerow(head)
    for d in items:
        opts = d.get("options") or []
        pairs = [(opts[i], opts[i+1] if i+1 < len(opts) else "") for i in range(0, len(opts), 2)]
        w.writerow([d["n"], d.get("qtype", ""), d.get("q", "")] + [p[1] for p in pairs] + [d.get("answer", ""), d.get("analysis", "")])
print("CSV", csv_path)

HEAD = ["序号", "题型", "题目"] + [f"选项{chr(65+i)}" for i in range(max_opts)] + ["正确答案", "解析"]

# ---------- XLSX ----------
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()

    def fill_sheet(ws, glist):
        ws.append(HEAD)
        for c in range(1, len(HEAD) + 1):
            cell = ws.cell(row=1, column=c)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="4472C4")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for d in glist:
            opts = d.get("options") or []
            pairs = [(opts[i], opts[i+1] if i+1 < len(opts) else "") for i in range(0, len(opts), 2)]
            ws.append([d["n"], d.get("qtype", ""), d.get("q", "")] + [p[1] for p in pairs] + [d.get("answer", ""), d.get("analysis", "")])
        widths = [8, 10, 80] + [50] * max_opts + [10, 80]
        for i, wdt in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = wdt
        ws.freeze_panes = "A2"
        for row in ws.iter_rows(min_row=2):
            row[2].alignment = Alignment(wrap_text=True, vertical="top")
            for cell in row[3:]:
                cell.alignment = Alignment(wrap_text=True, vertical="top")

    ws = wb.active
    ws.title = "全部题目"
    fill_sheet(ws, items)
    ws.auto_filter.ref = ws.dimensions
    for gname, glist in groups.items():
        sheet = wb.create_sheet(title=gname[:20] or "未分类")
        fill_sheet(sheet, glist)

    xlsx_path = os.path.join(OUT_DIR, f"{TITLE}_题库.xlsx")
    wb.save(xlsx_path)
    print("XLSX", xlsx_path)
except Exception as e:
    print("XLSX_FAIL", e)

# ---------- DOCX ----------
try:
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "微软雅黑"
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    doc.add_heading(f"{TITLE} 题库", level=0)
    p = doc.add_paragraph(f"共 {len(items)} 题（均含正确答案与解析）　生成时间：{__import__('datetime').datetime.now():%Y-%m-%d %H:%M}")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for gname, glist in groups.items():
        doc.add_heading(f"{gname}（{len(glist)} 题）", level=1)
        for d in glist:
            para = doc.add_paragraph()
            run = para.add_run(f"{d['n']}. {d.get('q','')}")
            run.bold = True
            opts = d.get("options") or []
            for i in range(0, len(opts), 2):
                letter = opts[i]
                text = opts[i+1] if i + 1 < len(opts) else ""
                op = doc.add_paragraph(f"{letter}. {text}")
                op.paragraph_format.left_indent = Pt(21)
                op.paragraph_format.space_after = Pt(2)
            if d.get("answer"):
                ap = doc.add_paragraph()
                ar = ap.add_run(f"答案：{d['answer']}")
                ar.bold = True
                ar.font.color.rgb = RGBColor(0x1F, 0x8B, 0x3D)
                ap.paragraph_format.space_after = Pt(2)
            if d.get("analysis"):
                xp = doc.add_paragraph()
                xr = xp.add_run(f"解析：{d['analysis']}")
                xr.font.size = Pt(9)
                xr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
                xp.paragraph_format.space_after = Pt(10)

    docx_path = os.path.join(OUT_DIR, f"{TITLE}_题库.docx")
    doc.save(docx_path)
    print("DOCX", docx_path)
except Exception as e:
    print("DOCX_FAIL", e)

# ---------- 统计 ----------
stat_path = os.path.join(OUT_DIR, "题库说明.txt")
with open(stat_path, "w", encoding="utf-8") as f:
    f.write(f"{TITLE}\n")
    f.write(f"题目总数: {len(items)}\n")
    f.write(f"含答案: {sum(1 for d in items if d.get('answer'))}\n")
    f.write(f"含解析: {sum(1 for d in items if d.get('analysis'))}\n")
    if items:
        f.write(f"题号范围: {items[0]['n']} - {items[-1]['n']}\n")
    for gname, glist in groups.items():
        f.write(f"{gname}: {len(glist)}\n")
    missing = []
    if items:
        nums = {d['n'] for d in items}
        missing = [i for i in range(items[0]['n'], items[-1]['n'] + 1) if i not in nums]
    f.write(f"缺号: {missing if missing else '无'}\n")
print("STAT", stat_path)
