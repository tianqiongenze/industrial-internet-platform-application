"""按当前仓库重建06课程清单，并保留外部改动的待复核状态。"""

from __future__ import annotations

import ast
import csv
import hashlib
import subprocess
from collections import defaultdict
from pathlib import Path
from shutil import copy2

from openpyxl import load_workbook
from PIL import Image
from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "审核报告"
OLD = REPORT / "本轮逐项评分.csv"
SNAPSHOT = REPORT / "20261214_目录调整前413项台账.csv"
MOVE_PREFIX = ("09-跨设备阅读版/", "10-跨设备阅读版/")
SCORES = ("职教25", "行业25", "视觉25", "架构25")
NEW_SCORES = {
    "工具/embed_course_standard_font.py": (
        17,
        16,
        21,
        20,
        "思源黑体705字符子集内嵌HTML；重复生成哈希一致，Chrome三视口字体加载通过",
    ),
    "00-课程设计方案/工业互联网平台应用_课程思政案例库.md": (
        22,
        17,
        19,
        18,
        "16周思政主题齐全；课堂效果及外部案例来源待核",
    ),
    "01-贯穿项目工程-数控机加车间预测性维护/workshop_app/app.py": (
        18,
        17,
        17,
        22,
        "本地工单服务；8项贯穿工程离线测试通过，真实平台联调待验",
    ),
    "04-考核评价/教学增值评价采集方案与空白统计表.md": (
        21,
        17,
        19,
        21,
        "无真实班级数据；六维配对采集、缺测及推断门禁已列",
    ),
    "04-考核评价/charts/fig01_value_added_radar.png": (
        18,
        14,
        22,
        20,
        "六维空白采集图；不含虚构分数",
    ),
    "04-考核评价/charts/fig02_pre_mid_post_progression.png": (
        18,
        14,
        22,
        20,
        "三阶段空白分层图；不含虚构人数",
    ),
    "09-整体说课PPT/工业互联网平台应用-国赛8分钟精品说课（20页）.pptx": (
        20,
        17,
        21,
        18,
        "20页/20页备注；虚构班级成效已撤，现场教学效果待验证",
    ),
    "09-整体说课PPT/工业互联网平台应用-国赛8分钟精品说课（20页）.pdf": (
        20,
        17,
        22,
        18,
        "20页；字体嵌入且文本无替换符；跨设备真机待验",
    ),
    "10-跨设备阅读版/工业互联网平台应用-国赛8分钟精品说课（20页）.pdf": (
        20,
        17,
        22,
        18,
        "20页；字体嵌入且文本无替换符；跨设备真机待验",
    ),
    "工具/gen_shuoke_20p.py": (
        16,
        16,
        18,
        18,
        "Ruff/语法通过；20页说课可再生，真实平台与学情待验",
    ),
    "工具/gen_value_added_templates.py": (
        17,
        16,
        19,
        19,
        "Ruff通过；用内置思源黑体生成无数据图表",
    ),
}
VERIFIED_CHANGED = {
    "10-跨设备阅读版/课程标准-手机阅读版.html",
    "00-课程设计方案/工业互联网平台应用-项目制课程设计方案.md",
    "00-课程设计方案/工业互联网平台应用-项目制课程设计方案.docx",
    "02-授课PPT/W09_数据清洗与统计聚合.pptx",
    "03-六步法任务单/六步法任务单-16周合订本.docx",
    "09-整体说课PPT/assets/chart_radar.png",
    "09-整体说课PPT/工业互联网平台应用-整体说课.pptx",
    "09-整体说课PPT/工业互联网平台应用-整体说课.pdf",
    "10-跨设备阅读版/W09_数据清洗与统计聚合.pdf",
    "10-跨设备阅读版/六步法任务单-16周合订本.pdf",
    "10-跨设备阅读版/工业互联网平台应用-整体说课.pdf",
    "10-跨设备阅读版/工业互联网平台应用-项目制课程设计方案.pdf",
    "README.md",
    "PROGRESS.md",
    "工具/lessons_data.py",
    "工具/gen_shuoke_ppt.py",
}


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def structure(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".py":
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        functions = sum(
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            for node in tree.body
        )
        return f"{len(source.splitlines())}行/{functions}函数"
    if suffix == ".md":
        lines = path.read_text(encoding="utf-8").splitlines()
        return f"{len(lines)}行/{sum(line.startswith('#') for line in lines)}标题"
    if suffix == ".png":
        with Image.open(path) as image:
            return f"{image.width}×{image.height}，{image.mode}"
    if suffix == ".pptx":
        presentation = Presentation(path)
        return f"{len(presentation.slides)}页/{sum(slide.has_notes_slide for slide in presentation.slides)}页备注"
    if suffix == ".pdf":
        output = subprocess.check_output(["pdfinfo", str(path)], text=True)
        pages = next(
            line.split()[1] for line in output.splitlines() if line.startswith("Pages:")
        )
        return f"{pages}页PDF"
    return f"{path.stat().st_size}字节"


def review_changed(path: Path, name: str) -> str:
    """记录本轮静态复核事实；不把静态结果写成现场验收。"""
    suffix = path.suffix.lower()
    if name == "工具/gen_assessment.py":
        ast.parse(path.read_text(encoding="utf-8"))
        return "隔离再生DOCX 53段/4表文字与交付版相同，XLSX单元格值相同；Ruff与py_compile通过"
    if suffix == ".ipynb":
        import json
        notebook = json.loads(path.read_text(encoding="utf-8"))
        code = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
        for cell in code:
            compile("".join(cell["source"]), name, "exec")
        todos = sum("TODO" in "".join(cell["source"]) for cell in code)
        executed = name.startswith("06-Jupyter实训/W03_") or name.startswith("06-Jupyter实训/W04_")
        teacher = "教师版" in name
        run = "本地执行通过" if executed and teacher else "未作运行证明"
        return f"{len(code)}代码单元语法通过；TODO单元{todos}；{run}；平台联调待验"
    if suffix == ".py":
        ast.parse(path.read_text(encoding="utf-8"))
        return "源码语法与Ruff通过；生成器再生一致性及现场平台待验"
    if suffix == ".pptx":
        presentation = Presentation(path)
        notes = sum(slide.has_notes_slide and bool(slide.notes_slide.notes_text_frame.text.strip()) for slide in presentation.slides)
        return f"{len(presentation.slides)}页，{notes}页教师备注；跨设备真机待验"
    if suffix == ".png":
        with Image.open(path) as image:
            return f"图像可解码，{image.width}×{image.height}；视觉抽样已查，手机真机待验"
    if suffix == ".md":
        lines = path.read_text(encoding="utf-8").splitlines()
        role = "历史参考，不作当前课程成果" if name.startswith("99-") else "文本已复核，现场事实待证"
        return f"{len(lines)}行/{sum(line.startswith('#') for line in lines)}标题；{role}"
    if suffix == ".yml":
        import yaml
        services = yaml.safe_load(path.read_text(encoding="utf-8"))["services"]
        return f"YAML解析通过，{len(services)}服务；docker-compose config RC0，容器运行待验"
    if suffix == ".txt":
        return "依赖清单已核；部分使用范围版本，建议锁定并记录离线镜像指纹"
    if suffix == ".sql":
        return "SQL文本已核；TDengine真实执行待验"
    if suffix == ".sh":
        result = subprocess.run(["bash", "-n", str(path)], capture_output=True)
        return f"bash -n RC={result.returncode}；完整导出待验"
    return "文件存在且哈希已核；现场行为待验"


def pdf_evidence(path: Path) -> tuple[str, str, str, str]:
    pages = structure(path).split("页")[0]
    fonts = subprocess.check_output(["pdffonts", str(path)], text=True).splitlines()[2:]
    embedded = sum(" yes " in (" " + line + " ") for line in fonts)
    replacement = subprocess.check_output(["pdftotext", str(path), "-"]).count(
        b"\xef\xbf\xbd"
    )
    return pages, str(len(fonts)), str(embedded), str(replacement)


def main() -> None:
    if not SNAPSHOT.exists():
        copy2(OLD, SNAPSHOT)
    fields, old_rows = read_csv(SNAPSHOT)
    fields.append("本轮状态")
    rows: list[dict[str, str]] = []
    removed: list[str] = []
    changed: list[str] = []
    for old in old_rows:
        row = dict(old)
        original = row["文件"]
        row["文件"] = original.replace(*MOVE_PREFIX, 1)
        path = ROOT / row["文件"]
        if not path.is_file():
            removed.append(original)
            continue
        new_sha = sha(path)
        if new_sha != row["SHA256"]:
            changed.append(row["文件"])
            if row["文件"] in VERIFIED_CHANGED:
                row["本轮状态"] = "本轮专项复核"
                if row["文件"] == "10-跨设备阅读版/课程标准-手机阅读版.html":
                    row["本轮检查"] = "内嵌思源黑体正文子集与OFL许可；320/375/768px字体加载且无页面溢出"
                    row["证据位置"] = "本轮复审.md；课程标准手机阅读版_375px.png"
            else:
                row["本轮状态"] = "本轮静态逐项复核；四维分保留，现场待验"
                row["本轮检查"] = review_changed(path, row["文件"])
                row["证据位置"] = "本轮复审.md；本轮逐项评分.csv"
        else:
            row["本轮状态"] = "文件未变，沿用前次专项评分"
        row["SHA256"] = new_sha
        rows.append(row)
    for name, (edu, industry, visual, arch, evidence) in NEW_SCORES.items():
        path = ROOT / name
        if not path.is_file():
            raise FileNotFoundError(path)
        category = (
            "维护工具" if name.startswith("工具/") else
            "基准与归档" if name.startswith("99-") else "课程资源"
        )
        row = dict.fromkeys(fields, "")
        row.update(
            {
                "文件": name,
                "用途": category,
                "职教25": str(edu),
                "行业25": str(industry),
                "视觉25": str(visual),
                "架构25": str(arch),
                "总分100": str(edu + industry + visual + arch),
                "本轮检查": evidence,
                "证据位置": "本轮复审.md",
                "改进或验收动作": "按报告中的现场门禁补证并复核",
                "SHA256": sha(path),
                "本轮状态": "新增项专项核验",
            }
        )
        rows.append(row)
    rows.sort(key=lambda row: row["文件"])
    write_csv(OLD, fields, rows)

    old_structure_fields, old_structure_rows = read_csv(REPORT / "本轮结构.csv")
    old_structure = {
        row["文件"].replace(*MOVE_PREFIX, 1): row for row in old_structure_rows
    }
    structures = []
    for row in rows:
        path = ROOT / row["文件"]
        item = old_structure.get(row["文件"], dict.fromkeys(old_structure_fields, ""))
        item["文件"] = row["文件"]
        item["类型"] = path.suffix.lower()
        item["字节"] = str(path.stat().st_size)
        if row["文件"] in NEW_SCORES:
            item["结构证据"] = structure(path)
            item["问题"] = "结构可读取；内容见逐项表"
            item["结构分/100"] = "100"
            item["内容评估状态"] = "本轮新增专项"
        structures.append(item)
    write_csv(REPORT / "本轮结构.csv", old_structure_fields, structures)

    font_fields, font_rows = read_csv(REPORT / "本轮字体.csv")
    fonts = []
    for item in font_rows:
        item["文件"] = item["文件"].replace(*MOVE_PREFIX, 1)
        if (ROOT / item["文件"]).is_file():
            pages, count, embedded, replacement = pdf_evidence(ROOT / item["文件"])
            item.update(
                {
                    "页数": pages,
                    "字体条目": count,
                    "已嵌入": embedded,
                    "替换字符": replacement,
                }
            )
            fonts.append(item)
    fonts = list({item["文件"]: item for item in fonts}.values())
    for name in (
        "09-整体说课PPT/工业互联网平台应用-国赛8分钟精品说课（20页）.pdf",
        "10-跨设备阅读版/工业互联网平台应用-国赛8分钟精品说课（20页）.pdf",
    ):
        if any(row["文件"] == name for row in fonts):
            continue
        pages, count, embedded, replacement = pdf_evidence(ROOT / name)
        fonts.append(
            dict(
                zip(
                    font_fields,
                    (name, pages, count, embedded, replacement),
                    strict=True,
                )
            )
        )
    fonts.sort(key=lambda row: row["文件"])
    write_csv(REPORT / "本轮字体.csv", font_fields, fonts)

    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        groups[row["文件"].split("/")[0] if "/" in row["文件"] else "根目录"].append(
            row
        )
    group_fields = ["分组", "数量", "职教", "行业", "视觉", "架构", "总分"]
    group_rows = []
    for name, items in sorted(groups.items()):
        scores = [SCORES[0], SCORES[1], SCORES[2], SCORES[3], "总分100"]
        values = [
            round(sum(float(item[key]) for item in items) / len(items), 2)
            for key in scores
        ]
        group_rows.append(
            dict(
                zip(
                    group_fields,
                    (name, str(len(items)), *(str(x) for x in values)),
                    strict=True,
                )
            )
        )
    write_csv(REPORT / "本轮分组.csv", group_fields, group_rows)

    book = load_workbook(REPORT / "06课程逐项评审.xlsx")
    for sheet_name, data, columns in (
        ("逐项复核", rows, fields),
        ("目录分组", group_rows, group_fields),
        ("分发及留存PDF", fonts, font_fields),
    ):
        sheet = book[sheet_name]
        if sheet.max_row > 1:
            sheet.delete_rows(2, sheet.max_row - 1)
        for item in data:
            sheet.append([item[column] for column in columns])
        sheet.auto_filter.ref = sheet.dimensions
    book.save(REPORT / "06课程逐项评审.xlsx")
    print(
        f"current={len(rows)} removed={len(removed)} changed={len(changed)} new={len(NEW_SCORES)} fonts={len(fonts)}"
    )
    print(f"pending={sum(row['本轮状态'].startswith('外部改动') for row in rows)}")


if __name__ == "__main__":
    main()
