# -*- coding: utf-8 -*-
"""《工业互联网平台应用》16 周课 PPT 批量生成器（python-pptx）
用法：python3 ppt_generator.py 先生成审核报告/课件重生候选；加 --in-place 才更新02-授课PPT
模板：16:9 · 统一版式 · 每课按双元制六步法组织 18~22 页
"""

import os
import hashlib
import zipfile
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from PIL import Image
from pathlib import Path

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(BASE, "05-PPT素材图")
OUT = os.path.join(BASE, "02-授课PPT")
os.makedirs(OUT, exist_ok=True)

BLUE = RGBColor(0x25, 0x63, 0xEB)
DARK = RGBColor(0x0F, 0x17, 0x2A)
GRAY = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
GREEN = RGBColor(0x10, 0xB9, 0x81)
RED = RGBColor(0xEF, 0x44, 0x44)
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)
LIGHT = RGBColor(0xEF, 0xF6, 0xFF)
BG = RGBColor(0xF8, 0xFA, 0xFC)
F = "Microsoft YaHei"
A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

STEPS = ["① 资讯", "② 计划", "③ 决策", "④ 实施", "⑤ 检查", "⑥ 评估"]
STEP_COLORS = [BLUE, RGBColor(0x08, 0x91, 0xB2), GREEN, AMBER, RED, PURPLE]
W, H = Inches(13.333), Inches(7.5)


def _set_ea_font(rPr, font_name):
    from lxml import etree

    for tag in ("latin", "ea", "cs"):
        el = rPr.find(f"{A_NS}{tag}")
        if el is None:
            el = etree.SubElement(rPr, f"{A_NS}{tag}")
        el.set("typeface", font_name)


def apply_theme_font(prs, font_name=F):
    """统一母版主题字体（latin/ea/cs），消除跨设备替字风险。"""
    from lxml import etree

    for rel in prs.slide_master.part.rels.values():
        if "theme" in rel.reltype:
            root = etree.fromstring(rel.target_part.blob)
            for scheme in root.findall(f".//{A_NS}fontScheme"):
                for group in ("majorFont", "minorFont"):
                    node = scheme.find(f"{A_NS}{group}")
                    if node is None:
                        continue
                    for tag in ("latin", "ea", "cs"):
                        el = node.find(f"{A_NS}{tag}")
                        if el is not None:
                            el.set("typeface", font_name)
            rel.target_part._blob = etree.tostring(
                root, xml_declaration=True, encoding="UTF-8", standalone=True
            )


def tb(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=18,
    bold=False,
    color=DARK,
    align=PP_ALIGN.LEFT,
    wrap=True,
    line_spacing=1.15,
):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = Pt(4)
    safe_size = max(14, size)
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = ln
        r.font.name = F
        r.font.size = Pt(safe_size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font._rPr.set(f"{A_NS}lang", "zh-CN")
        _set_ea_font(r.font._rPr, F)
    return box


def rect(slide, x, y, w, h, fill, line=None, shadow=False):
    from pptx.enum.shapes import MSO_SHAPE

    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line:
        sh.line.color.rgb = line
        sh.line.width = Pt(1.2)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    try:
        sh.adjustments[0] = 0.08
    except Exception:
        pass
    sh.text_frame.word_wrap = True
    return sh


def title_bar(slide, title, week=None, sub=None):
    rect(slide, 0, 0, W, Inches(0.92), BLUE)
    tb(
        slide,
        Inches(0.45),
        Inches(0.14),
        Inches(10.6),
        Inches(0.66),
        title,
        size=24,
        bold=True,
        color=WHITE,
    )
    if week:
        tb(
            slide,
            Inches(11.1),
            Inches(0.16),
            Inches(2.0),
            Inches(0.62),
            week,
            size=16,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.RIGHT,
        )
    if sub:
        tb(
            slide,
            Inches(0.45),
            Inches(1.02),
            Inches(12.4),
            Inches(0.4),
            sub,
            size=14.5,
            color=GRAY,
        )


def bullets(slide, x, y, w, items, size=16, gap=0.52, marker="▪", mcolor=BLUE):
    import math

    yy = y
    w_in = (w - Inches(0.5)) / 914400.0
    cw = 0.78 * size / 72.0
    per = max(1, int(w_in / cw))
    for it in items:
        if isinstance(it, tuple):
            tb(
                slide,
                x + Inches(0.1),
                yy,
                w - Inches(0.2),
                Inches(gap + 0.4),
                it[0],
                size=size + 1,
                bold=True,
                color=DARK,
            )
            yy += Inches(gap + 0.28)
            for sub in it[1]:
                sub_in = (w - Inches(0.6)) / 914400.0
                s_per = max(1, int(sub_in / (0.78 * (size - 2) / 72.0)))
                s_need = max(1, math.ceil(len(sub) / s_per)) * (size - 2) * 1.3 / 72.0
                s_step = max(gap * 0.82, s_need + 0.05)
                tb(
                    slide,
                    x + Inches(0.45),
                    yy,
                    w - Inches(0.6),
                    Inches(s_step),
                    "– " + sub,
                    size=max(16, size - 2),
                    color=RGBColor(0x33, 0x41, 0x55),
                )
                yy += Inches(s_step)
        else:
            lines = max(1, math.ceil(len(it) / per))
            need = lines * size * 1.3 / 72.0
            step = max(gap + 0.12, need + 0.06)
            tb(
                slide,
                x,
                yy,
                Inches(0.4),
                Inches(step),
                marker,
                size=size,
                bold=True,
                color=mcolor,
            )
            tb(
                slide,
                x + Inches(0.42),
                yy,
                w - Inches(0.5),
                Inches(step),
                it,
                size=size,
                color=DARK,
            )
            yy += Inches(step)


def add_pic(slide, name, x, y, max_w, max_h):
    path = os.path.join(IMG, name)
    iw, ih = Image.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    w, h = int(iw * ratio), int(ih * ratio)
    slide.shapes.add_picture(
        path, int(x + (max_w - w) / 2), int(y + (max_h - h) / 2), w, h
    )


def sixsteps_slide(prs, active, note=""):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, H, WHITE)
    tb(
        s,
        Inches(0.45),
        Inches(2.3),
        Inches(12.43),
        Inches(0.6),
        note,
        size=20,
        bold=True,
        color=DARK,
        align=PP_ALIGN.CENTER,
    )
    sw, gap = Inches(1.72), Inches(0.22)
    x0 = (W - sw * 6 - gap * 5) / 2
    for i, st in enumerate(STEPS):
        x = x0 + i * (sw + gap)
        c = STEP_COLORS[i]
        if i == active:
            rect(s, x - Inches(0.08), Inches(3.35), sw + Inches(0.16), Inches(1.5), c)
            tb(
                s,
                x,
                Inches(3.75),
                sw,
                Inches(0.7),
                st,
                size=22,
                bold=True,
                color=WHITE,
                align=PP_ALIGN.CENTER,
            )
        else:
            rect(s, x, Inches(3.45), sw, Inches(1.3), RGBColor(0xE2, 0xE8, 0xF0))
            tb(
                s,
                x,
                Inches(3.78),
                sw,
                Inches(0.6),
                st,
                size=17,
                color=GRAY,
                align=PP_ALIGN.CENTER,
            )
    return s


def build_lesson(prs, L):
    wk = f"第{L['week']:02d}周"
    # ---------- 1 封面 ----------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, H, DARK)
    rect(s, 0, Inches(2.0), W, Inches(0.06), AMBER)
    tb(
        s,
        Inches(0.8),
        Inches(0.9),
        Inches(11),
        Inches(0.6),
        "《工业互联网平台应用》· B46031017 · 项目制课程",
        size=18,
        color=RGBColor(0x94, 0xA3, 0xB8),
    )
    tb(
        s,
        Inches(0.8),
        Inches(2.4),
        Inches(11.8),
        Inches(1.6),
        L["cover_title"],
        size=40,
        bold=True,
        color=WHITE,
    )
    tb(
        s,
        Inches(0.8),
        Inches(4.05),
        Inches(11.5),
        Inches(0.7),
        L["cover_sub"],
        size=20,
        color=AMBER,
    )
    tb(
        s,
        Inches(0.8),
        Inches(5.6),
        Inches(11.5),
        Inches(1.2),
        f"贯穿项目里程碑：{L['milestone']}\n德国双元制六步教学法 ｜ 合堂 2 学时 + 分班 3 学时｜理实按活动归集",
        size=16,
        color=RGBColor(0xCB, 0xD5, 0xE1),
        line_spacing=1.4,
    )
    if L["week"] == 1 and L.get("textbook_anchor"):
        tb(s, Inches(0.8), Inches(6.62), Inches(11.9), Inches(0.35),
           "教材锚点：项目一；树根互联、徐工汉云、海尔 COSMOPlat 为课外比对案例",
           size=14, color=RGBColor(0xCB, 0xD5, 0xE1))

    # ---------- 2 项目位置 ----------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, "本课在贯穿项目中的位置", wk)
    add_pic(s, "p03-16w-map.png", Inches(0.6), Inches(1.5), Inches(12.1), Inches(3.6))
    rect(s, Inches(0.6), Inches(5.4), Inches(12.1), Inches(1.5), LIGHT, BLUE)
    tb(
        s,
        Inches(0.9),
        Inches(5.6),
        Inches(11.6),
        Inches(1.15),
        f"本课里程碑：{L['milestone']}\n{L['position']}",
        size=16,
        color=DARK,
        line_spacing=1.35,
    )

    # ---------- 3 目标与回顾 ----------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, "本课目标与上周交付回顾", wk)
    tb(
        s,
        Inches(0.6),
        Inches(1.25),
        Inches(6),
        Inches(0.5),
        "◆ 学习目标",
        size=18,
        bold=True,
        color=BLUE,
    )
    bullets(s, Inches(0.75), Inches(1.85), Inches(6.1), L["goals"], size=16, gap=0.46)
    rect(
        s,
        Inches(7.2),
        Inches(1.25),
        Inches(5.6),
        Inches(5.5),
        BG,
        RGBColor(0xCB, 0xD5, 0xE1),
    )
    tb(
        s,
        Inches(7.45),
        Inches(1.45),
        Inches(5.1),
        Inches(0.5),
        "◆ 上周交付回顾",
        size=18,
        bold=True,
        color=GREEN,
    )
    tb(
        s,
        Inches(7.45),
        Inches(2.1),
        Inches(5.1),
        Inches(4.4),
        L["review"],
        size=16,
        color=DARK,
        line_spacing=1.45,
    )

    # ---------- 资讯 ----------
    for i, (t, pts, img) in enumerate(L["info"]):
        sixsteps_slide(
            prs, 0, note="① 资讯：明确任务边界 —— 信息自己去查，老师只给信息源"
        ) if i == 0 else None
        s = prs.slides.add_slide(prs.slide_layouts[6])
        title_bar(s, t, wk, sub="① 资讯环节 · 工程情境与知识输入")
        if img:
            add_pic(s, img, Inches(0.5), Inches(1.5), Inches(8.0), Inches(5.5))
            rect(
                s,
                Inches(8.8),
                Inches(1.6),
                Inches(4.1),
                Inches(5.3),
                BG,
                RGBColor(0xCB, 0xD5, 0xE1),
            )
            info_gap = 0.7 if L["week"] == 2 and i == 1 else 0.5
            bullets(s, Inches(9.0), Inches(1.85), Inches(3.7), pts, size=16, gap=info_gap)
        else:
            bullets(s, Inches(0.75), Inches(1.7), Inches(11.8), pts, size=18, gap=0.62)

    # ---------- 计划 ----------
    sixsteps_slide(prs, 1, note="② 计划：小组制定实施方案（分工 / 顺序 / 预计工时）")
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(
        s,
        "方案计划：三条候选技术路线",
        wk,
        sub="② 计划环节 · 小组研讨 10 分钟，产出计划表",
    )
    cols = [
        ("路线 A", L["plan"][0], GREEN),
        ("路线 B", L["plan"][1], BLUE),
        ("路线 C", L["plan"][2], PURPLE),
    ]
    for i, (name, txt, c) in enumerate(cols):
        x = Inches(0.6 + i * 4.15)
        rect(s, x, Inches(1.6), Inches(3.9), Inches(4.3), BG, c)
        rect(s, x, Inches(1.6), Inches(3.9), Inches(0.62), c)
        tb(
            s,
            x,
            Inches(1.68),
            Inches(3.9),
            Inches(0.5),
            name,
            size=17,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            x + Inches(0.25),
            Inches(2.45),
            Inches(3.45),
            Inches(3.3),
            txt,
            size=16,
            color=DARK,
            line_spacing=1.35,
        )
    tb(
        s,
        Inches(0.6),
        Inches(6.15),
        Inches(12.2),
        Inches(0.9),
        "计划表要求：写清「谁做 · 做什么 · 什么顺序 · 预计多少分钟 · 卡住了找什么资料」五要素",
        size=16,
        bold=True,
        color=DARK,
    )

    # ---------- 决策 ----------
    sixsteps_slide(
        prs, 2, note="③ 决策：组间路演质疑，定案并签字 —— 被否决的方案也要记录理由"
    )
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(
        s, "决策记录与风险预判", wk, sub="③ 决策环节 · 每组 2 分钟路演，回答他组质疑"
    )
    bullets(
        s, Inches(0.75), Inches(1.7), Inches(11.8), L["decision"], size=17, gap=0.62
    )

    # ---------- 实施 ----------
    for i, (t, pts, img) in enumerate(L["impl"]):
        sixsteps_slide(
            prs, 3, note="④ 实施：按计划动手，教师巡回教练 —— 只提示、不代劳"
        ) if i == 0 else None
        s = prs.slides.add_slide(prs.slide_layouts[6])
        title_bar(s, t, wk, sub="④ 实施环节 · 核心知识当堂够用")
        if img:
            add_pic(s, img, Inches(0.5), Inches(1.55), Inches(7.9), Inches(5.4))
            rect(
                s,
                Inches(8.7),
                Inches(1.7),
                Inches(4.2),
                Inches(5.1),
                BG,
                RGBColor(0xCB, 0xD5, 0xE1),
            )
            bullets(s, Inches(8.9), Inches(1.95), Inches(3.8), pts, size=16, gap=0.48)
        else:
            bullets(s, Inches(0.75), Inches(1.7), Inches(11.8), pts, size=17, gap=0.6)

    # ---------- 实训任务 ----------
    sixsteps_slide(prs, 3, note="④ 实施：实训任务工单 —— 按步骤交付，对照验收标准自检")
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(
        s,
        L["task"]["name"],
        wk,
        sub="实训任务 · 工程队建制（1 组长工程师 + 3 实施工程师）",
    )
    tb(
        s,
        Inches(0.6),
        Inches(1.5),
        Inches(6.0),
        Inches(0.5),
        "◆ 实施步骤",
        size=17,
        bold=True,
        color=BLUE,
    )
    steps = "\n".join(f"{i + 1}. {st}" for i, st in enumerate(L["task"]["steps"]))
    tb(
        s,
        Inches(0.75),
        Inches(2.05),
        Inches(5.9),
        Inches(4.9),
        steps,
        size=16,
        color=DARK,
        line_spacing=1.32,
    )
    rect(
        s,
        Inches(6.9),
        Inches(1.5),
        Inches(6.0),
        Inches(5.5),
        RGBColor(0xFE, 0xF9, 0xC3),
        AMBER,
    )
    tb(
        s,
        Inches(7.15),
        Inches(1.68),
        Inches(5.5),
        Inches(0.5),
        "◆ 验收标准（甲方口径）",
        size=17,
        bold=True,
        color=RGBColor(0x92, 0x40, 0x0E),
    )
    acc = "\n".join("✔ " + a for a in L["task"]["accept"])
    tb(
        s,
        Inches(7.15),
        Inches(2.25),
        Inches(5.55),
        Inches(2.9),
        acc,
        size=16,
        color=DARK,
        line_spacing=1.3,
    )
    tb(
        s,
        Inches(7.15),
        Inches(5.5),
        Inches(5.5),
        Inches(1.3),
        f"交付物：{L['task']['deliver']}",
        size=16,
        bold=True,
        color=RGBColor(0x92, 0x40, 0x0E),
    )

    if L["task"].get("hint"):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        title_bar(
            s, "实训排错锦囊（先查再问）", wk, sub="④ 实施环节 · 排错也是交付能力"
        )
        bullets(
            s,
            Inches(0.75),
            Inches(1.7),
            Inches(11.8),
            L["task"]["hint"],
            size=16,
            gap=0.58,
        )

    # ---------- 程序运行结果实测（真跑留档截图） ----------
    shot = os.path.join("runshots", f"W{L['week']:02d}_run.png")
    if os.path.exists(os.path.join(IMG, shot)):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        title_bar(
            s,
            "程序运行结果实测（环境版本见截图）",
            wk,
            sub="以下输出为真实运行结果 —— 代码见 07-每周Python代码 / 08-工程化项目，学生可逐行复现",
        )
        rect(s, Inches(0.55), Inches(1.42), Inches(12.25), Inches(5.6), DARK)
        add_pic(s, shot, Inches(0.75), Inches(1.62), Inches(11.85), Inches(5.2))
        tb(
            s,
            Inches(0.6),
            Inches(7.05),
            Inches(12.2),
            Inches(0.4),
            "三种实训载体：Jupyter（06）、单文件（07）、工程项目（08）；结果可交叉验证",
            size=14,
            color=GRAY,
        )

    # ---------- 检查 ----------
    sixsteps_slide(prs, 4, note="⑤ 检查：对照验收单自检 + 组间交叉互检 —— 用标准说话")
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(
        s, "交付检查清单", wk, sub="⑤ 检查环节 · 逐项打勾，双签字（自检 + 互检）后提交"
    )
    ck = "\n".join(("☑ " if i < 0 else "☐ ") + c for i, c in enumerate(L["check"]))
    tb(
        s,
        Inches(0.8),
        Inches(1.75),
        Inches(11.7),
        Inches(5.2),
        ck,
        size=16,
        color=DARK,
        line_spacing=1.5,
    )

    # ---------- 评价与作业 ----------
    sixsteps_slide(prs, 5, note="⑥ 评估：复盘反思 —— 每组一条「下次改进」写进任务单")
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, "本课小结 · 课后作业 · 下节预告", wk, sub="⑥ 评估环节")
    tb(
        s,
        Inches(0.6),
        Inches(1.45),
        Inches(5.9),
        Inches(0.5),
        "◆ 本课三句话",
        size=17,
        bold=True,
        color=BLUE,
    )
    bullets(s, Inches(0.75), Inches(2.05), Inches(5.8), L["summary"], size=16, gap=0.5)
    rect(s, Inches(6.9), Inches(1.45), Inches(6.0), Inches(2.6), BG, GREEN)
    tb(
        s,
        Inches(7.15),
        Inches(1.62),
        Inches(5.5),
        Inches(0.5),
        "◆ 课后作业",
        size=17,
        bold=True,
        color=GREEN,
    )
    tb(
        s,
        Inches(7.15),
        Inches(2.2),
        Inches(5.5),
        Inches(1.7),
        L["homework"],
        size=16,
        color=DARK,
        line_spacing=1.35,
    )
    rect(s, Inches(6.9), Inches(4.3), Inches(6.0), Inches(2.4), LIGHT, BLUE)
    tb(
        s,
        Inches(7.15),
        Inches(4.48),
        Inches(5.5),
        Inches(0.5),
        "◆ 下节预告",
        size=17,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(7.15),
        Inches(5.05),
        Inches(5.5),
        Inches(1.5),
        L["next"],
        size=16,
        color=DARK,
        line_spacing=1.35,
    )


def _asset_hashes():
    hs = set()
    for p in glob.glob(os.path.join(IMG, "*.png")) + glob.glob(
        os.path.join(IMG, "runshots", "*.png")
    ):
        hs.add(hashlib.md5(open(p, "rb").read()).hexdigest())
    return hs


def _verify_media(path, asset_hs):
    """门禁：deck 内嵌媒体哈希必须全部能在资产库找到，否则报错（防吃到旧图）。"""
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n.startswith("ppt/media/"):
                h = hashlib.md5(z.read(n)).hexdigest()
                if h not in asset_hs:
                    raise RuntimeError(
                        f"内嵌媒体与资产库不一致（旧图回归）：{path} {n} {h}"
                    )


def main():
    import argparse
    parser = argparse.ArgumentParser(description="生成16周课件")
    parser.add_argument("--in-place", action="store_true", help="明确覆盖现行课件")
    parser.add_argument("--output-dir", help="指定候选稿目录")
    args = parser.parse_args()
    if args.in_place and args.output_dir:
        parser.error("--in-place 与 --output-dir 不能同时使用")
    output_dir = OUT if args.in_place else args.output_dir or os.path.join(BASE, "审核报告", "课件重生候选")
    os.makedirs(output_dir, exist_ok=True)
    from lessons_data import LESSONS
    import glob as _g

    global glob
    glob = _g
    asset_hs = _asset_hashes()
    for L in LESSONS:
        prs = Presentation()
        prs.slide_width, prs.slide_height = W, H
        apply_theme_font(prs, F)
        build_lesson(prs, L)
        overrides = json.loads((Path(__file__).with_name("周课件核定文字.json")).read_text(encoding="utf-8"))
        for item in overrides.get(f"W{L['week']:02d}", []):
            if "geometry" in item:
                shape = prs.slides[item["slide"] - 1].shapes[item["shape"]]
                shape.left, shape.top, shape.width, shape.height = item["geometry"]
                continue
            shape = [x for x in prs.slides[item["slide"] - 1].shapes if x.has_text_frame][item["text_shape"]]
            paragraphs = shape.text_frame.paragraphs
            if len(paragraphs) != len(item["paragraphs"]) or any(len(x.runs) != 1 for x in paragraphs):
                raise RuntimeError(f"W{L['week']:02d} slide {item['slide']} curated text structure changed")
            for paragraph, content in zip(paragraphs, item["paragraphs"]):
                paragraph.runs[0].text = content
        path = os.path.join(output_dir, f"W{L['week']:02d}_{L['file']}.pptx")
        notes_map = json.loads(Path(__file__).with_name("周课件核定备注.json").read_text(encoding="utf-8"))
        notes = notes_map.get(f"W{L['week']:02d}")
        if notes is None or len(notes) != len(prs.slides):
            raise RuntimeError(f"W{L['week']:02d} notes manifest is missing or incomplete")
        for slide, note in zip(prs.slides, notes):
            slide.notes_slide.notes_text_frame.text = note
        prs.save(path)
        _verify_media(path, asset_hs)
        print(
            f"生成：W{L['week']:02d} {L['cover_title']}（{len(prs.slides._sldIdLst)}页）→ {os.path.basename(path)} [媒体哈希门禁OK]"
        )


if __name__ == "__main__":
    main()
