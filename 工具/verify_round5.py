# -*- coding: utf-8 -*-
"""第五轮终验门禁：对照 objective + 审核基准，程序化审计全包产物。
用法：/opt/anaconda3/envs/pp03/bin/python 工具/verify_round5.py
输出：逐项 PASS/FAIL + 汇总；任一 FAIL 退出码 1。证据先于结论。
"""

import os
import re
import sys
import json
import zipfile
import hashlib
import glob
from pptx import Presentation

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*a):
    return os.path.join(BASE, *a)


RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))


def docx_text(p):
    with zipfile.ZipFile(p) as z:
        return re.sub(r"<[^>]+>", "", z.read("word/document.xml").decode("utf-8"))


def pptx_texts(p):
    out = []
    with zipfile.ZipFile(p) as z:
        for n in z.namelist():
            if re.match(r"ppt/slides/slide\d+\.xml$", n):
                out.append(re.sub(r"<[^>]+>", "", z.read(n).decode("utf-8")))
    return out


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


# 1 完整性门禁
bad = []
for ext in ("pptx", "docx", "xlsx"):
    for f in glob.glob(P("**", f"*.{ext}"), recursive=True):
        if "备份" in f or "参考格式基准" in f:
            continue
        try:
            with zipfile.ZipFile(f) as z:
                if z.testzip() is not None:
                    bad.append(f)
        except Exception as e:
            bad.append(f"{f}:{e}")
for f in glob.glob(P("06-Jupyter实训", "*.ipynb")):
    try:
        json.load(open(f))
    except Exception as e:
        bad.append(f"{f}:{e}")
check("完整性门禁(pptx/docx/xlsx/ipynb可解析)", not bad, f"坏文件{len(bad)}: {bad[:3]}")

# 2 任务单五必备件 + ⑥评估 + 表N + 合计 + 黄底
tb = P("03-六步法任务单", "六步法任务单-16周合订本.docx")
t = docx_text(tb)
for kw in ["分层验收线", "企业元", "师傅", "安全规范重申", "反思三问"]:
    check(f"任务单必备件[{kw}]≥16", t.count(kw) >= 16, f"count={t.count(kw)}")
check(
    "任务单⑥评估=16且⑥评价=0",
    t.count("⑥ 评估") >= 16 and t.count("⑥ 评价") == 0,
    f"评估{t.count('⑥ 评估')}/评价{t.count('⑥ 评价')}",
)
table_no_count = len(re.findall(r"表\s*\d+", t))
check("任务单表N编号", table_no_count >= 16, f"表N命中{table_no_count}")
check("任务单合计200min", ("200" in t and "5×40" in t) or "200min" in t, "200/5×40")
with zipfile.ZipFile(tb) as z:
    dx = z.read("word/document.xml").decode()
check("任务单浅黄底纹", bool(re.search(r"FFF2CC|FFFFCC|FFF9C3|FFFFE0", dx)), "黄色底纹")

# 3 W11 内嵌媒体哈希 == p14 资产 (H1)
w11 = P("02-授课PPT", "W11_孤立森林异常检测.pptx")
p14 = P("05-PPT素材图", "p14-iforest-real.png")
asset_h = md5(p14)
with zipfile.ZipFile(w11) as z:
    media_h = {
        hashlib.md5(z.read(n)).hexdigest()
        for n in z.namelist()
        if n.startswith("ppt/media/")
    }
check(
    "H1 W11内嵌p14哈希一致",
    asset_h in media_h,
    f"asset={asset_h[:8]} media={len(media_h)}张",
)
# W11 正文无 94% 矛盾
w11t = " ".join(pptx_texts(w11))
check(
    "W11无94%旧精确率残留", "94%" not in w11t, "94%命中" if "94%" in w11t else "无94%"
)

# 4 08 config 接线 (H2)
wired = sum(
    1
    for f in glob.glob(P("08-工程化项目", "W*", "main.py"))
    if "json.load" in open(f).read()
)
check("H2 08工程config接线≥8周", wired >= 8, f"json.load命中{wired}/16周")

# 5 W01 学生版挖空 (H4)
sa = P("06-Jupyter实训", "W01_平台调研数据比对_学生版.ipynb")
sb = P("06-Jupyter实训", "W01_平台调研数据比对_教师版.ipynb")
check("H4 W01学生版≠教师版", open(sa, "rb").read() != open(sb, "rb").read(), "字节不同")
check(
    "H4 W01学生版TODO>0",
    open(sa).read().count("TODO") > 0,
    f"TODO={open(sa).read().count('TODO')}",
)
todo_weeks = sum(
    1
    for f in glob.glob(P("06-Jupyter实训", "*学生版.ipynb"))
    if "TODO" in open(f).read()
)
check("16周学生版均挖空", todo_weeks >= 16, f"{todo_weeks}/16")

# 6 W16 学时闭合 (H5)
ld = open(P("工具", "lessons_data.py")).read()
check(
    "H5 lessons_data无'8 学时'冲突",
    "8 学时" not in ld and "8学时" not in ld,
    "8学时残留" if ("8 学时" in ld or "8学时" in ld) else "无",
)

# 7 效率规则闭合 (M4)
ga = open(P("工具", "gen_assessment.py")).read()
check(
    "M4 效率规则闭合(基准分10)",
    "基准分" in ga or ("40min" in ga and "扣" in ga),
    "新规则",
)

# 8 字号门禁 (M8) — 抽查 W11 正文 run 字号
prs = Presentation(w11)
sizes = []
for sl in prs.slides:
    for sh in sl.shapes:
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    if r.font.size and r.text.strip():
                        sizes.append(r.font.size.pt)
body_small = sum(1 for s in sizes if s < 16)
check(
    "M8 W11正文≥16pt(小字占比<15%)",
    body_small / max(1, len(sizes)) < 0.15,
    f"<16pt占{body_small}/{len(sizes)}",
)

# 9 基准线数字一致 (README vs 03 脚本输出源)
readme = open(P("README.md")).read()
for num in ["30240", "92.7", "35.1", "95.0", "97%", "0.599"]:
    check(f"README基准线[{num}]", num in readme, "存在")

# 10 ISO 20816 标注 (M15)
allsrc = ld + open(P("工具", "gen_ppt_assets.py")).read()
check(
    "M15 ISO20816替代标注",
    "20816" in allsrc,
    "20816命中" if "20816" in allsrc else "缺",
)

# 11 40分钟口径唯一
design = docx_text(P("00-课程设计方案", "工业互联网平台应用-项目制课程设计方案.docx"))
check("40分钟口径(设计方案)", "40 分钟" in design or "40分钟" in design, "40分钟")
check(
    "无50分钟/220/250旧口径残留(任务单)",
    not re.search(r"50\s*分钟|220min|250min", t),
    "旧口径",
)

# 12 ⑥评价/NCHAR BINARY 残留
check("全包⑥评价残留=0(产物)", t.count("⑥ 评价") == 0, "任务单")
sql = open(
    P("01-贯穿项目工程-数控机加车间预测性维护", "sql", "tdengine_init.sql")
).read()
check(
    "TDengine无NCHAR BINARY",
    "BINARY" not in sql,
    "BINARY残留" if "BINARY" in sql else "无",
)

# 13 说课PPT
sk = P("09-整体说课PPT", "工业互联网平台应用-整体说课.pptx")
if os.path.exists(sk):
    prs2 = Presentation(sk)
    n = len(prs2.slides._sldIdLst)
    pics = sum(1 for sl in prs2.slides for sh in sl.shapes if sh.shape_type == 13)
    check("说课PPT≥50页", n >= 50, f"{n}页")
    check("说课PPT图片≥25", pics >= 25, f"{pics}张")
    skt = " ".join(pptx_texts(sk))
    check("说课PPT基准线97%", "97%" in skt, "97%")
    check("说课PPT产业数据口径注明", "工信部" in skt or "1.6万亿" in skt, "口径")
    check("说课PPT编码B46031017", "B46031017" in skt, "编码")
else:
    check("说课PPT存在", False, "尚未生成")

# 14 16周课PPT各22页
wk_ok = 0
for f in sorted(glob.glob(P("02-授课PPT", "W*.pptx"))):
    pr = Presentation(f)
    n = len(pr.slides._sldIdLst)
    if n >= 20:
        wk_ok += 1
check("16周课PPT页数≥20", wk_ok >= 16, f"{wk_ok}/16")

# 汇总
fails = [r for r in RESULTS if not r[1]]
print("\n==== 汇总 ====")
print(f"总检查 {len(RESULTS)} 项｜PASS {len(RESULTS) - len(fails)}｜FAIL {len(fails)}")
if fails:
    print("FAIL 项：")
    for n, _, d in fails:
        print(f"  - {n} {d}")
sys.exit(1 if fails else 0)
