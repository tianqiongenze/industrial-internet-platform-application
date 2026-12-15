"""逐文件结构审计；结构分不等于教学质量分。"""

from pathlib import Path
from collections import Counter
import csv
import json
import subprocess
import sys
import zipfile
from pptx import Presentation
from docx import Document
from openpyxl import load_workbook
from PIL import Image

root = Path(__file__).resolve().parents[1]
out = root / "审核报告/2026-12-09逐文件结构审计.csv"
excluded = {
    ".zcode",
    ".v2c",
    ".video_agent",
    ".ruff_cache",
    ".mypy_cache",
    "__pycache__",
    "备份",
    "_shots",
    "20261209-render",
    "审核报告",  # 本轮生成的审计证据单列管理，避免台账分母随报告自增
}
files = [
    p
    for p in root.rglob("*")
    if p.is_file()
    and not (excluded & set(p.relative_to(root).parts))
    and p.name
    not in {
        ".DS_Store",
        "2026-12-09逐文件结构审计.csv",
        "2026-12-09逐文件多视角评审台账.csv",
    }
]
rows = []
for p in sorted(files):
    issues = []
    facts = []
    ext = p.suffix.lower()
    score = 100
    try:
        if p.stat().st_size == 0:
            issues.append("空文件")
            score = 0
        elif ext == ".pptx":
            q = Presentation(p)
            facts.append(f"{len(q.slides)}页")
            small = 0
            fonts = Counter()
            for s in q.slides:
                for sh in s.shapes:
                    if not sh.has_text_frame:
                        continue
                    for pa in sh.text_frame.paragraphs:
                        for run in pa.runs:
                            if run.text.strip():
                                fonts[run.font.name or "继承"] += 1
                                if run.font.size and run.font.size.pt < 14:
                                    small += 1
            facts.append("字体=" + str(fonts.most_common(2)))
            facts.append(f"<14pt片段={small}")
            if small:
                issues.append("存在小于14pt文字")
                score -= 10
            if "PingFang SC" in fonts:
                issues.append("PPTX跨系统字体替换风险")
                score -= 10
            pdf = root / "10-跨设备阅读版" / f"{p.stem}.pdf"
            if pdf.exists():
                facts.append("配套PDF=有")
        elif ext == ".docx":
            d = Document(p)
            facts.append(f"{len(d.paragraphs)}段/{len(d.tables)}表")
        elif ext == ".xlsx":
            w = load_workbook(p, read_only=True)
            facts.append(f"{len(w.sheetnames)}工作表")
        elif ext == ".ipynb":
            n = json.loads(p.read_text(encoding="utf-8"))
            facts.append(f"{len(n['cells'])}单元格")
            if p.name.endswith("_学生版.ipynb"):
                code = "".join(
                    "".join(c.get("source", []))
                    for c in n["cells"]
                    if c["cell_type"] == "code"
                )
                if "TODO" not in code:
                    issues.append("学生版无TODO")
                    score -= 25
            if p.name.endswith("_executed.ipynb"):
                errs = sum(
                    o.get("output_type") == "error"
                    for c in n["cells"]
                    for o in c.get("outputs", [])
                )
                facts.append(f"执行错误={errs}")
                if errs:
                    issues.append("执行输出含错误")
                    score -= 30
        elif ext == ".py":
            x = subprocess.run(
                [sys.executable, "-m", "py_compile", str(p)], capture_output=True
            )
            facts.append("语法=" + ("通过" if x.returncode == 0 else "失败"))
            if x.returncode:
                issues.append("语法失败")
                score -= 50
        elif ext == ".png":
            with Image.open(p) as im:
                facts.append(f"{im.width}×{im.height}")
        elif ext == ".json":
            json.loads(p.read_text(encoding="utf-8"))
            facts.append("JSON可解析")
        elif ext in (".pptx", ".docx", ".xlsx"):
            with zipfile.ZipFile(p) as z:
                if z.testzip():
                    issues.append("ZIP损坏")
                    score -= 50
        elif ext in (".md", ".txt", ".csv", ".sql", ".yml"):
            p.read_text(encoding="utf-8")
            facts.append("UTF-8可读")
        elif ext == ".pdf":
            x = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True)
            if x.returncode:
                issues.append("PDF解析失败")
                score -= 50
            else:
                facts.append(
                    next(
                        (
                            line.strip()
                            for line in x.stdout.splitlines()
                            if line.startswith("Pages:")
                        ),
                        "",
                    )
                )
    except Exception as e:
        issues.append(f"解析错误:{type(e).__name__}:{str(e)[:80]}")
        score = 0
    rows.append(
        [
            str(p.relative_to(root)),
            ext,
            p.stat().st_size,
            "；".join(facts),
            "；".join(issues) or "未见结构异常",
            max(0, score),
            "教学/行业/架构内容仍须审阅",
        ]
    )
with out.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        ["文件", "类型", "字节", "结构证据", "问题", "结构分/100", "内容评估状态"]
    )
    w.writerows(rows)
print(
    "files", len(rows), "issues", sum(x[4] != "未见结构异常" for x in rows), "csv", out
)
print("by type", Counter(x[1] for x in rows))
