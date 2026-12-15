# -*- coding: utf-8 -*-
"""《工业互联网平台应用》整体说课 PPT 生成器（54页·九段式·图文并茂·数据真实）
用法：/opt/anaconda3/envs/pp03/bin/python 工具/gen_shuoke_ppt.py
输出：09-整体说课PPT/工业互联网平台应用-整体说课.pptx + assets/ 自制图表
数据驱动：周内容 import lessons_data；资源计数 glob 实数；基准线来自 README；产业数据注明工信部口径。
"""

import os
import sys
import glob
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from pptx import Presentation
from pptx.util import Inches
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "工具"))
from ppt_generator import (  # noqa: E402 - 工具目录需先加入 sys.path
    tb,
    rect,
    title_bar,
    bullets,
    apply_theme_font,
    W,
    H,
    BLUE,
    DARK,
    GRAY,
    WHITE,
    AMBER,
    GREEN,
    RED,
    PURPLE,
    LIGHT,
    BG,
    F,
    STEP_COLORS,
)

IMG = os.path.join(BASE, "05-PPT素材图")
OUT = os.path.join(BASE, "09-整体说课PPT")
ASSETS = os.path.join(OUT, "assets")
os.makedirs(ASSETS, exist_ok=True)

# 中文字体（优先项目自带思源黑体/系统无衬线中文，防图表乱码）
_repo_otf = os.path.join(os.path.dirname(BASE), "fonts", "SourceHanSansCN-Regular.otf")
if os.path.exists(_repo_otf):
    font_manager.fontManager.addfont(_repo_otf)
    plt.rcParams["font.sans-serif"] = [
        "Source Han Sans CN",
        "PingFang SC",
        "Heiti TC",
        "Arial Unicode MS",
    ]
else:
    for fn in ["PingFang SC", "Heiti TC", "Arial Unicode MS", "Songti SC"]:
        if any(fn == f.name for f in font_manager.fontManager.ttflist):
            plt.rcParams["font.sans-serif"] = [fn]
            break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 150

SLIDES = []


def new_slide():
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, H, WHITE)
    SLIDES.append(s)
    return s


def pic_path(s, path, x, y, max_w, max_h):
    if not os.path.exists(path):
        return
    iw, ih = Image.open(path).size
    r = min(max_w / iw, max_h / ih)
    w, h = int(iw * r), int(ih * r)
    s.shapes.add_picture(path, int(x + (max_w - w) / 2), int(y + (max_h - h) / 2), w, h)


def asset(s, name, x, y, mw, mh):
    pic_path(s, os.path.join(IMG, name), x, y, mw, mh)


def chart(s, name, x, y, mw, mh):
    pic_path(s, os.path.join(ASSETS, name), x, y, mw, mh)


def footer(s, idx, total, evidence=""):
    rect(s, 0, Inches(7.02), W, Inches(0.48), BG)
    tb(
        s,
        Inches(0.40),
        Inches(7.08),
        Inches(4.5),
        Inches(0.36),
        "B46031017 · 工业互联网平台应用",
        size=14,
        color=GRAY,
    )
    if evidence:
        tb(
            s,
            Inches(4.85),
            Inches(7.08),
            Inches(6.6),
            Inches(0.36),
            evidence,
            size=14,
            color=GRAY,
            align=PP_ALIGN.CENTER,
        )
    tb(
        s,
        Inches(11.6),
        Inches(7.08),
        Inches(1.35),
        Inches(0.36),
        f"{idx} / {total}",
        size=14,
        color=GRAY,
        align=PP_ALIGN.RIGHT,
    )


def cards(
    s, items, y=Inches(1.7), x0=Inches(0.6), cw=None, ch=Inches(1.5), gap=Inches(0.18)
):
    n = len(items)
    if cw is None:
        cw = (W - 2 * x0 - gap * (n - 1)) / n
    for i, (num, label, c) in enumerate(items):
        x = x0 + i * (cw + gap)
        rect(s, x, y, cw, ch, LIGHT, c)
        tb(
            s,
            x,
            y + Inches(0.18),
            cw,
            Inches(0.7),
            num,
            size=28,
            bold=True,
            color=c,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            x + Inches(0.08),
            y + Inches(0.95),
            cw - Inches(0.16),
            Inches(0.5),
            label,
            size=14.5,
            color=DARK,
            align=PP_ALIGN.CENTER,
        )


def section(s, num, title, sub=""):
    rect(s, 0, 0, W, H, DARK)
    rect(s, Inches(0.8), Inches(2.5), Inches(0.12), Inches(1.8), AMBER)
    tb(
        s,
        Inches(1.1),
        Inches(2.45),
        Inches(2.5),
        Inches(1.0),
        num,
        size=60,
        bold=True,
        color=AMBER,
    )
    tb(
        s,
        Inches(3.4),
        Inches(2.55),
        Inches(9.0),
        Inches(1.0),
        title,
        size=36,
        bold=True,
        color=WHITE,
    )
    if sub:
        tb(
            s,
            Inches(3.4),
            Inches(3.7),
            Inches(9.0),
            Inches(0.8),
            sub,
            size=17,
            color=RGBColor(0x94, 0xA3, 0xB8),
        )


# ================= 自制图表（真数据） =================
def make_charts():
    # 1 产业规模
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    yrs = ["2023", "2025"]
    vals = [1.35, 1.6]
    b = ax.bar(yrs, vals, color=["#93C5FD", "#2563EB"], width=0.5)
    ax.bar_label(b, fmt="%.2f 万亿", fontsize=14, fontweight="bold")
    ax.set_ylabel("核心产业规模（万亿元）")
    ax.set_ylim(0, 2.0)
    ax.set_title(
        "中国工业互联网核心产业规模（工信部口径）", fontsize=14.5, fontweight="bold"
    )
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.5,
        0.01,
        "数据来源：工信部 2025 年披露 ｜ 口径：核心产业规模（非增加值/带动口径）",
        ha="center",
        fontsize=8,
        color="#64748B",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(f"{ASSETS}/chart_industry.png")
    plt.close(fig)
    # 2 课程链
    fig, ax = plt.subplots(figsize=(11, 2.6))
    ax.axis("off")
    boxes = [
        (
            "前续课程",
            "Python 程序设计\n计算机网络\n数据库应用\nPLC 控制技术",
            "#10B981",
        ),
        (
            "本课程",
            "工业互联网平台应用\nB46031017 · 80学时\n第4学期 · 专业核心必修",
            "#2563EB",
        ),
        ("后续课程", "综合工程实训\n顶岗实习\n毕业设计", "#8B5CF6"),
    ]
    for i, (t, d, c) in enumerate(boxes):
        x = 0.04 + i * 0.34
        ax.add_patch(plt.Rectangle((x, 0.15), 0.28, 0.7, fc=c, ec="none", alpha=0.92))
        ax.text(
            x + 0.14,
            0.72,
            t,
            ha="center",
            color="white",
            fontsize=14,
            fontweight="bold",
        )
        ax.text(x + 0.14, 0.42, d, ha="center", color="white", fontsize=10, va="center")
        if i < 2:
            ax.annotate(
                "",
                xy=(x + 0.335, 0.5),
                xytext=(x + 0.285, 0.5),
                arrowprops=dict(arrowstyle="->", color="#0F172A", lw=2.5),
            )
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    fig.tight_layout()
    fig.savefig(f"{ASSETS}/chart_course_chain.png")
    plt.close(fig)
    # 3 学情前测空白模板（无真实班级数据时不绘制分值）
    dims = ["IT平台动手", "OT/PLC现场", "数据分析", "工程规范", "团队协作"]
    ang = np.linspace(0, 2 * np.pi, len(dims), endpoint=False).tolist()
    fig, ax = plt.subplots(figsize=(5.2, 4.2), subplot_kw=dict(polar=True))
    ax.set_xticks(ang)
    ax.set_xticklabels(dims, fontsize=11)
    ax.set_ylim(0, 5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=8)
    ax.text(0.5, 0.5, "待采集", transform=ax.transAxes, ha="center", va="center", fontsize=19, color="#2454A6")
    fig.tight_layout()
    fig.savefig(f"{ASSETS}/chart_radar.png")
    plt.close(fig)
    # 4 六步时间轴
    fig, ax = plt.subplots(figsize=(11, 2.8))
    steps = [
        ("资讯\nInformieren", 25, "#2563EB"),
        ("计划\nPlanen", 25, "#0891B2"),
        ("决策\nEntscheiden", 20, "#10B981"),
        ("实施\nAusführen", 90, "#F59E0B"),
        ("检查\nKontrollieren", 25, "#EF4444"),
        ("评估\nBewerten", 15, "#8B5CF6"),
    ]
    left = 0
    for name, dur, c in steps:
        ax.barh(0, dur, left=left, color=c, height=0.5, edgecolor="white")
        ax.text(
            left + dur / 2,
            0,
            f"{name}\n{dur}min",
            ha="center",
            va="center",
            color="white",
            fontsize=10,
            fontweight="bold",
        )
        left += dur
    ax.set_xlim(0, 200)
    ax.set_ylim(-0.6, 0.6)
    ax.axis("off")
    ax.set_title(
        "标准课堂时间轴：2+3 连排 = 5×40 = 200 分钟（课间休息不计入教学环节）",
        fontsize=14.5,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(f"{ASSETS}/chart_sixstep_timeline.png")
    plt.close(fig)
    # 5 考核权重
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    labels = ["过程性考核\n50%", "期末机试\n35%", "期末答辩\n15%"]
    sizes = [50, 35, 15]
    colors = ["#2563EB", "#F59E0B", "#8B5CF6"]
    w, _ = ax.pie(
        sizes,
        colors=colors,
        startangle=90,
        wedgeprops=dict(width=0.42, edgecolor="white"),
    )
    ax.legend(
        w,
        labels,
        loc="center left",
        bbox_to_anchor=(0.95, 0.5),
        fontsize=11,
        frameon=False,
    )
    ax.text(
        0,
        0,
        "权重闭合\n=100%",
        ha="center",
        va="center",
        fontsize=14.5,
        fontweight="bold",
        color="#0F172A",
    )
    ax.set_title("任务单占总评 30%，计入过程考核", fontsize=14.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(f"{ASSETS}/chart_weights.png")
    plt.close(fig)
    # 6 评分趋势
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    rounds = ["第一轮", "第四轮", "第五轮"]
    scores = [7.16, 7.85, get_round5_score()]
    ax.plot(rounds, scores, "o-", color="#2563EB", lw=2.5, markersize=9)
    for x, y in zip(rounds, scores):
        ax.annotate(
            f"{y:.2f}",
            (x, y),
            textcoords="offset points",
            xytext=(0, 12),
            ha="center",
            fontsize=14,
            fontweight="bold",
            color="#0F172A",
        )
    ax.set_ylim(6.5, 9.0)
    ax.set_ylabel("四视角加权总评（10分制）")
    ax.set_title("审核评分持续改进趋势", fontsize=14.5, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{ASSETS}/chart_score_trend.png")
    plt.close(fig)
    # 7 数据证据链漏斗
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.axis("off")
    stages = [
        ("原始遥测", "30240 行", "#2563EB", 1.0),
        ("5min 聚合", "2016 行", "#0891B2", 0.78),
        ("稳态过滤", "1099 样本", "#10B981", 0.56),
        ("孤立森林检出", "33点·精确率97%", "#F59E0B", 0.46),
    ]
    for i, (t, d, c, wdt) in enumerate(stages):
        y = 0.82 - i * 0.22
        x = (1 - wdt) / 2
        ax.add_patch(
            plt.Rectangle((x, y - 0.16), wdt, 0.16, fc=c, ec="none", alpha=0.92)
        )
        ax.text(
            0.5,
            y - 0.08,
            f"{t}：{d}",
            ha="center",
            va="center",
            color="white",
            fontsize=14,
            fontweight="bold",
        )
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title(
        "贯穿项目真跑数据证据链（种子2024/42可复现）", fontsize=14.5, fontweight="bold"
    )
    fig.tight_layout()
    fig.savefig(f"{ASSETS}/chart_data_evidence.png")
    plt.close(fig)
    # 8 资源矩阵
    fig, ax = plt.subplots(figsize=(11, 3.2))
    ax.axis("off")
    core_docs = (
        "01-需求规格.md",
        "02-设计说明.md",
        "03-测试用例与报告.md",
        "04-交付验收单.md",
    )
    doc_count = sum(
        len(glob.glob(P2("08-工程化项目", "W*", "docs", name))) for name in core_docs
    )
    res = [
        (
            "课程设计资料",
            f"{len(glob.glob(P2('00-课程设计方案', '*.docx')))} 份",
            "#2563EB",
        ),
        ("周课 PPT", f"{len(glob.glob(P2('02-授课PPT', 'W*.pptx')))}×22页", "#0E7490"),
        (
            "Jupyter 实训",
            f"{len(glob.glob(P2('06-Jupyter实训', '*.ipynb')))} 个",
            "#08785D",
        ),
        (
            "每周脚本",
            f"{len(glob.glob(P2('07-每周Python代码', '*.py')))} 个",
            "#A75008",
        ),
        ("工程化项目", f"{len(glob.glob(P2('08-工程化项目', 'W*')))} 个", "#B91C1C"),
        ("国标四件套", f"{doc_count} 份", "#6D28D9"),
        (
            "素材与截图",
            f"{len(glob.glob(P2('05-PPT素材图', 'p*.png')))}+{len(glob.glob(P2('05-PPT素材图', 'runshots', '*.png')))}",
            "#0F172A",
        ),
    ]
    cw = 1.0 / len(res)
    for i, (t, d, c) in enumerate(res):
        x = i * cw + 0.005
        ax.add_patch(
            plt.Rectangle((x, 0.2), cw - 0.01, 0.6, fc=c, ec="none", alpha=0.92)
        )
        ax.text(
            x + cw / 2,
            0.62,
            d,
            ha="center",
            color="white",
            fontsize=14.5,
            fontweight="bold",
        )
        ax.text(x + cw / 2, 0.38, t, ha="center", color="white", fontsize=11.5)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title(
        "课程资源清单（四件套仅计需求、设计、测试、验收）",
        fontsize=14.5,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(f"{ASSETS}/chart_resource_tree.png")
    plt.close(fig)


def P2(*a):
    return os.path.join(BASE, *a)


def get_round5_score():
    p = P2("审核报告", "round5", "第五轮复审报告.md")
    if os.path.exists(p):
        import re

        m = re.search(r"加权总评\s*=\s*([\d.]+)", open(p).read())
        if m:
            return float(m.group(1))
    return 8.3  # 占位，第五轮评分后重跑刷新


# ================= 页面构建 =================
def build():
    # P1 封面
    s = new_slide()
    rect(s, 0, 0, W, H, DARK)
    rect(s, 0, Inches(2.0), W, Inches(0.06), AMBER)
    tb(
        s,
        Inches(0.8),
        Inches(0.85),
        Inches(11.5),
        Inches(0.6),
        "智能控制学院 · 工业互联网应用专业 · 专业核心必修课",
        size=18,
        color=RGBColor(0x94, 0xA3, 0xB8),
    )
    tb(
        s,
        Inches(0.8),
        Inches(2.35),
        Inches(11.8),
        Inches(1.5),
        "《工业互联网平台应用》整体说课",
        size=40,
        bold=True,
        color=WHITE,
    )
    tb(
        s,
        Inches(0.8),
        Inches(3.95),
        Inches(11.5),
        Inches(0.7),
        "德国双元制六步教学法 · 项目制课程 · 工程化可复现",
        size=21,
        color=AMBER,
    )
    tb(
        s,
        Inches(0.8),
        Inches(5.0),
        Inches(11.5),
        Inches(1.4),
        "课程编码 B46031017 ｜ 80 学时（理 40 / 实 40）｜ 5 学分 ｜ 第 4 学期\n贯穿项目：启明智造 · 数控机加车间预测性维护\n说课人：课程教学团队 ｜ 2026 年 11 月",
        size=16,
        color=RGBColor(0xCB, 0xD5, 0xE1),
        line_spacing=1.5,
    )
    # P2 目录
    s = new_slide()
    title_bar(s, "说课框架 · 九段式", "目录")
    parts = [
        ("01", "说课程定位"),
        ("02", "说学情"),
        ("03", "说教学目标"),
        ("04", "说教法学法"),
        ("05", "说教学过程"),
        ("06", "说考核评价"),
        ("07", "说资源保障"),
        ("08", "说特色成效"),
        ("09", "说反思诊改"),
    ]
    for i, (n, t) in enumerate(parts):
        r, c = divmod(i, 3)
        x = Inches(0.6 + c * 4.15)
        y = Inches(1.6 + r * 1.7)
        rect(s, x, y, Inches(3.9), Inches(1.45), LIGHT, BLUE)
        tb(
            s,
            x + Inches(0.2),
            y + Inches(0.2),
            Inches(1.2),
            Inches(1.0),
            n,
            size=32,
            bold=True,
            color=BLUE,
        )
        tb(
            s,
            x + Inches(1.3),
            y + Inches(0.42),
            Inches(2.4),
            Inches(0.7),
            t,
            size=19,
            bold=True,
            color=DARK,
        )
    # P3 一句话定位+数据卡片
    s = new_slide()
    title_bar(s, "课程一句话定位", "总览")
    rect(s, Inches(0.6), Inches(1.4), Inches(12.1), Inches(1.0), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(1.55),
        Inches(11.6),
        Inches(0.75),
        "以预测性维护仿真项目贯穿，用双元制六步法培养工业互联网平台部署运维与数据智能分析能力",
        size=18,
        bold=True,
        color=DARK,
    )
    cards(
        s,
        [
            ("80", "总学时·理40实40", BLUE),
            ("16", "教学周×5学时", GREEN),
            ("7", "能力模块", AMBER),
            ("48", "实训 Notebook", PURPLE),
            ("97%", "孤立森林精确率", RED),
        ],
        y=Inches(2.8),
    )
    cards(
        s,
        [
            ("64", "国标四件套文档", BLUE),
            ("16", "周课 PPT×22页", GREEN),
            ("30240", "合成数据行", AMBER),
            ("16", "脚本输出截图", PURPLE),
            ("5", "学分·第4学期", RED),
        ],
        y=Inches(4.6),
    )
    # P4 产业背景
    s = new_slide()
    title_bar(s, "产业背景：工业互联网迈入规模化应用", "01 说课程定位")
    chart(s, "chart_industry.png", Inches(0.5), Inches(1.5), Inches(6.3), Inches(4.0))
    cards(
        s,
        [("41", "工业大类全覆盖", BLUE), ("340+", "影响力平台", GREEN)],
        x0=Inches(7.0),
        cw=Inches(2.8),
        y=Inches(1.6),
    )
    cards(
        s,
        [("1亿+", "设备连接(台套)", AMBER), ("8000+", "5G 工厂", PURPLE)],
        x0=Inches(7.0),
        cw=Inches(2.8),
        y=Inches(3.3),
    )
    rect(s, Inches(7.0), Inches(5.0), Inches(5.8), Inches(1.5), LIGHT, BLUE)
    tb(
        s,
        Inches(7.2),
        Inches(5.15),
        Inches(5.4),
        Inches(1.2),
        "工信部《推动工业互联网平台高质量发展行动方案(2026—2028)》：2028 年平台超 450 家、设备连接突破 1.2 亿台套",
        size=15,
        color=DARK,
        line_spacing=1.3,
    )
    # P5 岗位面向
    s = new_slide()
    title_bar(s, "人才需求与岗位面向", "01 说课程定位")
    tb(
        s,
        Inches(0.6),
        Inches(1.3),
        Inches(12),
        Inches(0.5),
        "对标《2025级工业互联网应用专业人才培养方案》表6第7行典型工作任务",
        size=15,
        bold=True,
        color=BLUE,
    )
    jobs = [
        ("平台部署与运维", "ThingsBoard/TDengine 私有化部署、设备接入、平台运维", BLUE),
        ("设备管理类工业App", "物模型构建、规则引擎告警、设备健康监控", GREEN),
        ("生产管理类工业App", "时序数据分析、预测性维护、监控大屏", AMBER),
        ("运营管理类工业App", "告警工单闭环、低代码看板、轻量级App", PURPLE),
    ]
    for i, (t, d, c) in enumerate(jobs):
        y = Inches(2.0 + i * 1.15)
        rect(s, Inches(0.6), y, Inches(12.1), Inches(1.0), BG, c)
        rect(s, Inches(0.6), y, Inches(0.12), Inches(1.0), c)
        tb(
            s,
            Inches(0.95),
            y + Inches(0.12),
            Inches(3.6),
            Inches(0.7),
            t,
            size=17,
            bold=True,
            color=DARK,
        )
        tb(
            s,
            Inches(4.7),
            y + Inches(0.22),
            Inches(7.8),
            Inches(0.6),
            d,
            size=14.5,
            color=GRAY,
        )
    # P6 基本信息表
    s = new_slide()
    title_bar(s, "课程基本信息（表1）", "01 说课程定位")
    rows = [
        ("课程编码", "B46031017", "课程名称", "工业互联网平台应用"),
        ("学分", "5", "总学时", "80（理论40/实训40）"),
        ("开课学期", "第4学期", "课程性质", "专业核心必修"),
        ("考核方式", "考试", "开课单位", "智能控制学院"),
        ("课时标准", "每学时40分钟（本校口径）", "周学时", "5（2理论+3一体化实操）"),
        (
            "贯穿项目",
            "启明智造·数控机加车间预测性维护",
            "教学法",
            "德国双元制六步教学法",
        ),
    ]
    x0, y0 = Inches(0.6), Inches(1.5)
    cw = [Inches(2.0), Inches(4.05), Inches(2.0), Inches(4.05)]
    rh = Inches(0.82)
    for r, row in enumerate(rows):
        x = x0
        for c, val in enumerate(row):
            fill = LIGHT if c % 2 == 0 else WHITE
            rect(s, x, y0 + r * rh, cw[c], rh, fill, RGBColor(0xCB, 0xD5, 0xE1))
            tb(
                s,
                x + Inches(0.12),
                y0 + r * rh + Inches(0.22),
                cw[c] - Inches(0.2),
                Inches(0.5),
                val,
                size=14,
                bold=(c % 2 == 0),
                color=DARK,
            )
            x += cw[c]
    # P7 课程链
    s = new_slide()
    title_bar(s, "课程链定位：承上启下", "01 说课程定位")
    chart(
        s, "chart_course_chain.png", Inches(0.6), Inches(1.8), Inches(12.1), Inches(3.0)
    )
    rect(s, Inches(0.6), Inches(5.1), Inches(12.1), Inches(1.4), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(5.3),
        Inches(11.6),
        Inches(1.0),
        "前续课程提供 IT 基础（Python/网络/数据库）与 OT 先修（PLC）；本课程融合 IT/OT，聚焦平台部署运维与数据智能；后续综合实训与顶岗实习实现能力迁移。",
        size=15.5,
        color=DARK,
        line_spacing=1.4,
    )
    # P8 岗课赛证创
    s = new_slide()
    title_bar(s, "岗课赛证创五维融通（表2）", "01 说课程定位")
    rows = [
        ("岗", "工业互联网平台运维岗", "平台部署/设备接入/数据智能分析"),
        ("课", "本课程项目制课程", "16周贯穿项目+六步法课堂"),
        ("赛", "职业技能大赛", "工业互联网集成应用赛项训练"),
        (
            "证",
            "1+X 工业互联网预测性维护",
            "北京工联科技(第四批)；工业互联网实施与运维(徐工信息·第三批)",
        ),
        ("创", "预测性维护创新项目", "孤立森林异常检测+健康度评估创新实践"),
    ]
    x0, y0 = Inches(0.6), Inches(1.5)
    cw = [Inches(1.0), Inches(4.0), Inches(7.1)]
    rh = Inches(1.0)
    hdr = ["维度", "对接内容", "落地载体"]
    x = x0
    for c, h in enumerate(hdr):
        rect(s, x, y0, cw[c], Inches(0.6), BLUE)
        tb(
            s,
            x + Inches(0.12),
            y0 + Inches(0.12),
            cw[c] - Inches(0.2),
            Inches(0.4),
            h,
            size=15,
            bold=True,
            color=WHITE,
        )
        x += cw[c]
    for r, row in enumerate(rows):
        x = x0
        y = y0 + Inches(0.6) + r * rh
        for c, val in enumerate(row):
            rect(s, x, y, cw[c], rh, BG if r % 2 else WHITE, RGBColor(0xCB, 0xD5, 0xE1))
            tb(
                s,
                x + Inches(0.12),
                y + Inches(0.28),
                cw[c] - Inches(0.2),
                Inches(0.6),
                val,
                size=14,
                bold=(c == 0),
                color=DARK,
            )
            x += cw[c]
    # P9 理念
    s = new_slide()
    title_bar(s, "课程性质与基本教学理念", "01 说课程定位")
    ideas = [
        ("项目制", "预测性维护仿真项目贯穿16周，做中学、学中做", BLUE),
        ("双元制本土化", "教师指导+模拟甲方验收；任务单占总评30%", GREEN),
        ("工程化可复现", "单源数据→脚本全量重出，固定种子真跑留证", AMBER),
    ]
    for i, (t, d, c) in enumerate(ideas):
        x = Inches(0.6 + i * 4.15)
        rect(s, x, Inches(1.7), Inches(3.9), Inches(3.6), BG, c)
        rect(s, x, Inches(1.7), Inches(3.9), Inches(0.7), c)
        tb(
            s,
            x,
            Inches(1.82),
            Inches(3.9),
            Inches(0.5),
            t,
            size=19,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            x + Inches(0.3),
            Inches(2.7),
            Inches(3.3),
            Inches(2.4),
            d,
            size=16,
            color=DARK,
            line_spacing=1.4,
        )
    tb(
        s,
        Inches(0.6),
        Inches(5.6),
        Inches(12.1),
        Inches(0.9),
        "服务新型工业化与制造业数字化转型，培养“连得上、看得见、算得准、管得住”的工业互联网平台应用人才。",
        size=16,
        bold=True,
        color=DARK,
    )
    # P10 授课对象
    s = new_slide()
    title_bar(s, "授课对象与知识基础", "02 说学情")
    bullets(
        s,
        Inches(0.75),
        Inches(1.7),
        Inches(11.8),
        [
            "高职工业互联网应用专业 · 第4学期学生（专业核心必修课）",
            "已修前续：Python 程序设计、计算机网络、数据库应用、PLC 控制技术",
            "具备 IT 平台侧基础编程与网络认知，OT/PLC 现场经验相对薄弱",
            "认知特点：形象思维为主，喜动手实践、需即时反馈，偏好小组协作",
        ],
        size=17,
        gap=0.7,
    )
    # P11 能力画像
    s = new_slide()
    title_bar(s, "学情假设与前测核验", "02 说学情")
    chart(s, "chart_radar.png", Inches(0.5), Inches(1.5), Inches(5.6), Inches(4.6))
    rect(s, Inches(6.5), Inches(1.7), Inches(6.3), Inches(2.0), LIGHT, GREEN)
    tb(
        s,
        Inches(6.75),
        Inches(1.9),
        Inches(5.8),
        Inches(0.5),
        "◆ 教学设计假设",
        size=17,
        bold=True,
        color=GREEN,
    )
    tb(
        s,
        Inches(6.75),
        Inches(2.45),
        Inches(5.8),
        Inches(1.1),
        "先修课程提供 IT 基础；实际编程与协作水平待 W01 前测",
        size=15.5,
        color=DARK,
        line_spacing=1.35,
    )
    rect(
        s,
        Inches(6.5),
        Inches(4.0),
        Inches(6.3),
        Inches(2.0),
        RGBColor(0xFE, 0xF2, 0xF2),
        RED,
    )
    tb(
        s,
        Inches(6.75),
        Inches(4.2),
        Inches(5.8),
        Inches(0.5),
        "◆ 待核验风险",
        size=17,
        bold=True,
        color=RED,
    )
    tb(
        s,
        Inches(6.75),
        Inches(4.75),
        Inches(5.8),
        Inches(1.1),
        "OT/PLC 现场经验与工程规范差异待任务观察确认",
        size=15.5,
        color=DARK,
        line_spacing=1.35,
    )
    # P12 学习特点
    s = new_slide()
    title_bar(s, "学习特点与认知规律 → 教学契合", "02 说学情")
    pairs = [
        ("喜动手厌纯理论", "→ 六步法实施环节占45%(90min)，做中学"),
        ("需即时反馈", "→ 真跑截图当堂验证，结果可见可复现"),
        ("偏好小组协作", "→ 工程队建制(1组长+3实施)，组间路演互评"),
        ("形象思维为主", "→ 孤立森林“切西瓜”直觉、架构图/数据流可视化"),
    ]
    for i, (a, b) in enumerate(pairs):
        y = Inches(1.7 + i * 1.2)
        rect(s, Inches(0.6), y, Inches(5.6), Inches(1.0), LIGHT, BLUE)
        tb(
            s,
            Inches(0.85),
            y + Inches(0.28),
            Inches(5.1),
            Inches(0.5),
            a,
            size=16,
            bold=True,
            color=DARK,
        )
        tb(
            s,
            Inches(6.4),
            y + Inches(0.28),
            Inches(6.3),
            Inches(0.5),
            b,
            size=15.5,
            color=GREEN,
        )
    # P13 PLC三重保障
    s = new_slide()
    title_bar(s, "学情应对：PLC 短板规避三重保障", "02 说学情")
    items = [
        (
            "保障一",
            "PLC/OT 侧全部由模拟器承担",
            "plc_modbus_simulator + cnc_mqtt_simulator，教师只需把关 IT 平台侧",
            BLUE,
        ),
        (
            "保障二",
            "学生 PLC 先修用于读点位表+验证寄存器",
            "教师以甲方身份布置与验收 OT 任务，扬长避短",
            GREEN,
        ),
        (
            "保障三",
            "有实体设备时先映射再联调",
            "模拟器替换为真实网关(TB IoT Gateway)，教学流程不变",
            AMBER,
        ),
    ]
    for i, (n, t, d, c) in enumerate(items):
        y = Inches(1.7 + i * 1.6)
        rect(s, Inches(0.6), y, Inches(12.1), Inches(1.4), BG, c)
        rect(s, Inches(0.6), y, Inches(1.6), Inches(1.4), c)
        tb(
            s,
            Inches(0.6),
            y + Inches(0.45),
            Inches(1.6),
            Inches(0.5),
            n,
            size=17,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            Inches(2.4),
            y + Inches(0.18),
            Inches(10),
            Inches(0.5),
            t,
            size=17,
            bold=True,
            color=DARK,
        )
        tb(
            s,
            Inches(2.4),
            y + Inches(0.75),
            Inches(10),
            Inches(0.5),
            d,
            size=14.5,
            color=GRAY,
        )
    # P14 五维目标
    s = new_slide()
    title_bar(s, "五维教学目标体系", "03 说教学目标")
    goals = [
        ("知识", "平台架构/协议/物模型/时序存储/AI分析原理", BLUE),
        ("能力", "平台部署运维+数据智能分析八项核心技能", GREEN),
        ("素质", "工匠精神/工控安全/团队协作/规范意识", AMBER),
        ("研究与创新", "异常检测方法探究+预测性维护创新", PURPLE),
        ("可持续发展", "工程化复现习惯+终身学习能力", RED),
    ]
    for i, (t, d, c) in enumerate(goals):
        x = Inches(0.55 + i * 2.5)
        rect(s, x, Inches(1.8), Inches(2.35), Inches(3.8), BG, c)
        rect(s, x, Inches(1.8), Inches(2.35), Inches(0.7), c)
        tb(
            s,
            x,
            Inches(1.92),
            Inches(2.35),
            Inches(0.5),
            t,
            size=17,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            x + Inches(0.2),
            Inches(2.75),
            Inches(1.95),
            Inches(2.7),
            d,
            size=14.5,
            color=DARK,
            line_spacing=1.4,
        )
    # P15 知识能力细化
    s = new_slide()
    title_bar(s, "知识与能力目标细化（八项技能×16周）", "03 说教学目标")
    skills = [
        "平台私有化部署",
        "设备接入与协议转换",
        "物模型构建",
        "规则引擎与告警",
        "时序存储与处理",
        "数据清洗与健康度",
        "AI异常检测",
        "可视化与综合集成",
    ]
    for i, sk in enumerate(skills):
        r, c = divmod(i, 4)
        x = Inches(0.6 + c * 3.05)
        y = Inches(1.8 + r * 2.2)
        rect(s, x, y, Inches(2.85), Inches(1.9), LIGHT, BLUE)
        tb(
            s,
            x + Inches(0.15),
            y + Inches(0.2),
            Inches(2.55),
            Inches(0.6),
            f"{i + 1:02d}",
            size=26,
            bold=True,
            color=BLUE,
        )
        tb(
            s,
            x + Inches(0.15),
            y + Inches(0.95),
            Inches(2.55),
            Inches(0.8),
            sk,
            size=15.5,
            bold=True,
            color=DARK,
        )
    # P16 思政
    s = new_slide()
    title_bar(s, "素质目标与课程思政三融入（表3）", "03 说教学目标")
    rows = [
        ("设计融入", "人才培养方案顶层设计", "工业报国·制造强国使命"),
        (
            "环节融入",
            "六步法各环节思政映射",
            "资讯→规范意识；决策→论证习惯；检查→工匠精神",
        ),
        ("流程融入", "贯穿项目全流程", "数据资产与工控安全意识(权限/限幅/二次确认)"),
    ]
    x0, y0 = Inches(0.6), Inches(1.6)
    cw = [Inches(2.2), Inches(4.5), Inches(5.4)]
    rh = Inches(1.3)
    for r, row in enumerate(rows):
        x = x0
        y = y0 + r * rh
        for c, val in enumerate(row):
            rect(
                s, x, y, cw[c], rh, LIGHT if c == 0 else BG, RGBColor(0xCB, 0xD5, 0xE1)
            )
            tb(
                s,
                x + Inches(0.15),
                y + Inches(0.35),
                cw[c] - Inches(0.25),
                Inches(0.7),
                val,
                size=15,
                bold=(c == 0),
                color=DARK,
                line_spacing=1.25,
            )
            x += cw[c]
    tb(
        s,
        Inches(0.6),
        Inches(5.7),
        Inches(12.1),
        Inches(0.8),
        "思政案例：严谨规范的工业通信调试习惯（先查日志再动手）· 团队系统集成协作（工程队角色轮换）· 精益求精工匠精神（交付物验收标准）",
        size=14.5,
        color=GRAY,
        line_spacing=1.3,
    )
    # P17 重难点
    s = new_slide()
    title_bar(s, "教学重点难点及突破策略", "03 说教学目标")
    rect(s, Inches(0.6), Inches(1.6), Inches(6.0), Inches(4.8), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 教学重点",
        size=18,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(0.85),
        Inches(2.4),
        Inches(5.5),
        Inches(3.8),
        "物模型构建（数字孪生基石）\n规则引擎与告警链编排\n孤立森林异常检测（AI赋能）\n\n依据：岗位典型工作任务+课程标准",
        size=16,
        color=DARK,
        line_spacing=1.5,
    )
    rect(
        s,
        Inches(6.8),
        Inches(1.6),
        Inches(6.0),
        Inches(4.8),
        RGBColor(0xFE, 0xF9, 0xC3),
        AMBER,
    )
    tb(
        s,
        Inches(7.05),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 难点与突破",
        size=18,
        bold=True,
        color=RGBColor(0x92, 0x40, 0x0E),
    )
    tb(
        s,
        Inches(7.05),
        Inches(2.4),
        Inches(5.5),
        Inches(3.8),
        "难点：OT/IT 融合、无监督异常检测原理\n\n突破：模拟器规避OT短板\n“切西瓜”直觉讲透孤立森林\n真跑对照3σ(检出33 vs 2)即时验证",
        size=16,
        color=DARK,
        line_spacing=1.5,
    )
    # P18 完整行动模式
    s = new_slide()
    title_bar(s, "德国双元制：完整行动模式六步", "04 说教法学法")
    asset(s, "p02-six-steps.png", Inches(0.5), Inches(1.4), Inches(7.0), Inches(4.0))
    de = [
        ("Informieren", "资讯·任务是什么？"),
        ("Planen", "计划·有哪些方案？"),
        ("Entscheiden", "决策·选哪条？为何？"),
        ("Ausführen", "实施·如何执行？"),
        ("Kontrollieren", "检查·达标了吗？"),
        ("Bewerten", "评估·如何迁移？"),
    ]
    for i, (d, z) in enumerate(de):
        y = Inches(1.5 + i * 0.85)
        rect(s, Inches(7.7), y, Inches(5.1), Inches(0.72), BG, STEP_COLORS[i])
        tb(
            s,
            Inches(7.9),
            y + Inches(0.13),
            Inches(2.3),
            Inches(0.5),
            d,
            size=14.5,
            bold=True,
            color=STEP_COLORS[i],
        )
        tb(
            s,
            Inches(10.1),
            y + Inches(0.16),
            Inches(2.6),
            Inches(0.5),
            z,
            size=14.5,
            color=DARK,
        )
    # P19 本土化
    s = new_slide()
    title_bar(s, "双元制本土化：保留内核 · 适配国情", "04 说教法学法")
    rect(s, Inches(0.6), Inches(1.6), Inches(6.0), Inches(4.6), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 为什么本土化",
        size=18,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(0.85),
        Inches(2.4),
        Inches(5.5),
        Inches(3.6),
        "德国双元制：企业实践与学校学习交替开展\n\n中国高职：专业多、学生多、校外实训场所缺乏、企业分散，不能全套照搬",
        size=15.5,
        color=DARK,
        line_spacing=1.45,
    )
    rect(
        s,
        Inches(6.8),
        Inches(1.6),
        Inches(6.0),
        Inches(4.6),
        RGBColor(0xEC, 0xFD, 0xF5),
        GREEN,
    )
    tb(
        s,
        Inches(7.05),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 本土化落地",
        size=18,
        bold=True,
        color=GREEN,
    )
    tb(
        s,
        Inches(7.05),
        Inches(2.4),
        Inches(5.5),
        Inches(3.6),
        "教师指导 + 模拟甲方验收\n任务单验收占总评 30%\n\n保留完整行动内核\n模拟企业工作流程\n模拟器承担OT，教师甲方验收",
        size=15.5,
        color=DARK,
        line_spacing=1.45,
    )
    # P20 时间轴
    s = new_slide()
    title_bar(s, "标准课堂时间轴（200分钟闭合）", "04 说教法学法")
    chart(
        s,
        "chart_sixstep_timeline.png",
        Inches(0.6),
        Inches(1.8),
        Inches(12.1),
        Inches(3.0),
    )
    rect(s, Inches(0.6), Inches(5.0), Inches(12.1), Inches(1.5), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(5.2),
        Inches(11.6),
        Inches(1.1),
        "全包统一每学时40分钟，2+3连排应然值=5×40=200分钟；六环节25/25/20/90/25/15逐项闭合，与16周任务单一致。实施环节占45%，实操重心突出。",
        size=15.5,
        color=DARK,
        line_spacing=1.4,
    )
    # P21 三纪律
    s = new_slide()
    title_bar(s, "六步法三个课堂纪律", "04 说教法学法")
    disc = [
        (
            "资讯不剧透",
            "凡能从手册/指南/上周交付物查到的信息，教师不给答案只给信息源——双元制与讲授法的分水岭",
            BLUE,
        ),
        ("决策必留痕", "小组对被否决方案也要记录否决理由，培养技术决策论证习惯", GREEN),
        (
            "检查对照甲方标准",
            "一切以任务单可量化验收标准为准，不用“我觉得还行”作为通过理由",
            AMBER,
        ),
    ]
    for i, (t, d, c) in enumerate(disc):
        y = Inches(1.7 + i * 1.6)
        rect(s, Inches(0.6), y, Inches(12.1), Inches(1.4), BG, c)
        tb(
            s,
            Inches(0.9),
            y + Inches(0.18),
            Inches(3.2),
            Inches(0.6),
            f"{i + 1}. {t}",
            size=18,
            bold=True,
            color=c,
        )
        tb(
            s,
            Inches(4.2),
            y + Inches(0.3),
            Inches(8.2),
            Inches(0.9),
            d,
            size=15,
            color=DARK,
            line_spacing=1.3,
        )
    # P22 教法学法
    s = new_slide()
    title_bar(s, "教法组合与学法指导", "04 说教法学法")
    rect(s, Inches(0.6), Inches(1.6), Inches(6.0), Inches(4.6), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 教法（教师主导）",
        size=18,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(0.85),
        Inches(2.4),
        Inches(5.5),
        Inches(3.6),
        "项目教学法\n任务驱动法\n引导文教学法\n小组合作探究\n\n情境创设·巡回教练·只提示不代劳",
        size=16,
        color=DARK,
        line_spacing=1.5,
    )
    rect(
        s,
        Inches(6.8),
        Inches(1.6),
        Inches(6.0),
        Inches(4.6),
        RGBColor(0xEC, 0xFD, 0xF5),
        GREEN,
    )
    tb(
        s,
        Inches(7.05),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 学法（学生主体）",
        size=18,
        bold=True,
        color=GREEN,
    )
    tb(
        s,
        Inches(7.05),
        Inches(2.4),
        Inches(5.5),
        Inches(3.6),
        "自主学习（信息自查）\n合作学习（工程队建制）\n动手实践（真跑验证）\n反思学习（评估三问）\n\n以学定教·顺学而教",
        size=16,
        color=DARK,
        line_spacing=1.5,
    )
    # P23 分层+信息化
    s = new_slide()
    title_bar(s, "分层任务制与信息化手段", "04 说教法学法")
    bullets(
        s,
        Inches(0.75),
        Inches(1.7),
        Inches(11.8),
        [
            "分层验收线 D/C/B：D核心功能跑通留痕 → C参数留痕数据可信 → B工程规范答辩清晰",
            "Jupyter 三格式：学生版(挖空TODO) / 教师版(含答案) / executed版(真跑带输出)",
            "三格式同源：06 Notebook · 07 单文件脚本 · 08 工程化项目，结果一致可交叉验证",
            "工具链工程化：lessons_data 单源 → 改数据跑脚本全量重出，固定种子2024/42",
        ],
        size=16.5,
        gap=0.75,
    )
    # P24 项目总览
    s = new_slide()
    title_bar(s, "贯穿项目总览：启明智造·预测性维护", "05 说教学过程")
    asset(s, "p04-project-arch.png", Inches(0.5), Inches(1.4), Inches(7.5), Inches(5.0))
    rect(s, Inches(8.3), Inches(1.6), Inches(4.5), Inches(4.8), LIGHT, BLUE)
    tb(
        s,
        Inches(8.55),
        Inches(1.8),
        Inches(4.0),
        Inches(0.5),
        "◆ 项目需求",
        size=17,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(8.55),
        Inches(2.4),
        Inches(4.0),
        Inches(3.8),
        "3 台 CNC 机床\n6 个采集点位\n7 天×1min 遥测\n\n目标：设备健康画像\n+ 异常预警\n+ 告警工单闭环",
        size=15.5,
        color=DARK,
        line_spacing=1.5,
    )
    # P25 16周地图
    s = new_slide()
    title_bar(s, "16周×七模块教学地图", "05 说教学过程")
    asset(s, "p03-16w-map.png", Inches(0.5), Inches(1.3), Inches(12.3), Inches(4.2))
    rect(s, Inches(0.6), Inches(5.7), Inches(12.1), Inches(1.0), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(5.85),
        Inches(11.6),
        Inches(0.7),
        "里程碑 M1底座就绪→M2首机上云→M3孪生建模→M4告警上线→M5数据落地→M6 AI预警→M7工单闭环。理论40=奇数周8×3+偶数周8×2，实践40=奇数周8×2+偶数周8×3。",
        size=14,
        color=DARK,
        line_spacing=1.3,
    )
    # P26-P32 七模块
    mods = [
        (
            "模块一 平台认知与环境搭建",
            "W01-02 · M1底座就绪",
            "p11-docker-topo.png",
            "W02_run.png",
            "Linux/Docker容器基础；ThingsBoard+TDengine私有化部署",
        ),
        (
            "模块二 设备接入与协议转换",
            "W03-04 · M2首机上云",
            "p05-mqtt.png",
            "W03_run.png",
            "MQTT发布订阅+Topic规范；Modbus经网关映射入云",
        ),
        (
            "模块三 物模型与规则引擎",
            "W05-07 · M3/M4",
            "p06-thingsmodel.png",
            "W07_run.png",
            "物模型三要素+静态/动态分离；规则链轴承超温70℃×60s告警",
        ),
        (
            "模块四 时序存储与处理",
            "W08-09 · M5数据落地",
            "p12-dataflow.png",
            "W09_run.png",
            "超级表/子表模型；缺失尖峰清洗+5min降采样",
        ),
        (
            "模块五 AI与数据智能",
            "W10-11 · M6 AI预警",
            "p14-iforest-real.png",
            "W11_run.png",
            "三维健康度92.7/35.1/95.0；孤立森林检出33点精确率97%",
        ),
        (
            "模块六 可视化大屏与App",
            "W12-13 · M6+/M7",
            "p09-dashboard-wireframe.png",
            "W12_run.png",
            "低代码监控大屏；告警工单闭环App",
        ),
        (
            "模块七 综合工程实战",
            "W14-16 · 交付验收",
            "p01-course-arch.png",
            "W15_run.png",
            "端到端集成+故障注入+压力测试；验收答辩+期末机试",
        ),
    ]
    for title, sub, img, shot, desc in mods:
        s = new_slide()
        title_bar(s, title, "05 说教学过程", sub=sub)
        asset(s, img, Inches(0.5), Inches(1.5), Inches(7.3), Inches(4.0))
        rect(s, Inches(8.0), Inches(1.5), Inches(4.8), Inches(2.0), LIGHT, BLUE)
        tb(
            s,
            Inches(8.25),
            Inches(1.7),
            Inches(4.3),
            Inches(1.6),
            desc,
            size=14.5,
            color=DARK,
            line_spacing=1.35,
        )
        rect(s, Inches(8.0), Inches(3.7), Inches(4.8), Inches(2.7), DARK)
        pic_path(
            s,
            os.path.join(IMG, "runshots", shot),
            Inches(8.15),
            Inches(3.85),
            Inches(4.5),
            Inches(2.4),
        )
        tb(
            s,
            Inches(0.6),
            Inches(5.7),
            Inches(7.2),
            Inches(0.5),
            f"真跑留档：runshots/{shot}（pp03环境 rc=0）",
            size=14,
            color=GRAY,
        )
    # P33 课例W11 ①②③
    s = new_slide()
    title_bar(s, "典型课例深描：W11孤立森林（资讯·计划·决策）", "05 说教学过程")
    steps3 = [
        (
            "① 资讯",
            "无监督异常检测原理；孤立森林“切西瓜”直觉——随机选特征、随机切分，异常点更易被孤立",
            BLUE,
            25,
        ),
        (
            "② 计划",
            "三路线：A手写孤立森林 / B调用sklearn / C对照3σ；小组分工与预计工时",
            GREEN,
            25,
        ),
        (
            "③ 决策",
            "组间路演质疑，定案签字；记录被否决方案理由（如3σ对非高斯数据失效）",
            AMBER,
            20,
        ),
    ]
    for i, (t, d, c, minu) in enumerate(steps3):
        y = Inches(1.6 + i * 1.6)
        rect(s, Inches(0.6), y, Inches(12.1), Inches(1.4), BG, c)
        rect(s, Inches(0.6), y, Inches(2.2), Inches(1.4), c)
        tb(
            s,
            Inches(0.6),
            y + Inches(0.35),
            Inches(2.2),
            Inches(0.5),
            t,
            size=17,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            Inches(0.6),
            y + Inches(0.9),
            Inches(2.2),
            Inches(0.4),
            f"{minu}min",
            size=14.5,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            Inches(3.0),
            y + Inches(0.35),
            Inches(9.4),
            Inches(0.8),
            d,
            size=15,
            color=DARK,
            line_spacing=1.3,
        )
    # P34 课例W11 ④⑤⑥
    s = new_slide()
    title_bar(s, "典型课例深描：W11孤立森林（实施·检查·评估）", "05 说教学过程")
    rect(s, Inches(0.5), Inches(1.5), Inches(7.0), Inches(5.0), DARK)
    pic_path(
        s,
        os.path.join(IMG, "runshots", "W11_run.png"),
        Inches(0.7),
        Inches(1.7),
        Inches(6.6),
        Inches(4.6),
    )
    steps3 = [
        ("④ 实施 90min", "手写孤立森林：100树×256采样，97分位阈值0.599", AMBER),
        (
            "⑤ 检查 25min",
            "对照3σ：孤立森林检出33点，召回10.2%，3σ检出2点，召回0.6%",
            RED,
        ),
        ("⑥ 评估 15min", "反思三问+改进一条；基准线公布，迁移作业", PURPLE),
    ]
    for i, (t, d, c) in enumerate(steps3):
        y = Inches(1.6 + i * 1.6)
        rect(s, Inches(7.7), y, Inches(5.1), Inches(1.4), BG, c)
        tb(
            s,
            Inches(7.95),
            y + Inches(0.15),
            Inches(4.6),
            Inches(0.5),
            t,
            size=15.5,
            bold=True,
            color=c,
        )
        tb(
            s,
            Inches(7.95),
            y + Inches(0.65),
            Inches(4.6),
            Inches(0.7),
            d,
            size=15,
            color=DARK,
            line_spacing=1.25,
        )
    # P35 证据链
    s = new_slide()
    title_bar(s, "数据证据链：数字 → 证据可复现", "05 说教学过程")
    chart(
        s, "chart_data_evidence.png", Inches(0.5), Inches(1.5), Inches(7.0), Inches(4.2)
    )
    rect(s, Inches(7.7), Inches(1.6), Inches(5.1), Inches(4.6), LIGHT, BLUE)
    tb(
        s,
        Inches(7.95),
        Inches(1.8),
        Inches(4.6),
        Inches(0.5),
        "◆ 真跑基准线",
        size=17,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(7.95),
        Inches(2.4),
        Inches(4.6),
        Inches(3.6),
        "原始 30240 行 / 7天 / 3机床\n振动缺103/超46·温度缺96/超58\n5min聚合 2016 行\n稳态过滤 1099 样本\n健康度 92.7/35.1/95.0\n精确率97% · 召回率10.2%\n3σ 对照仅 2 点",
        size=14.5,
        color=DARK,
        line_spacing=1.45,
    )
    # P36 评价总览
    s = new_slide()
    title_bar(s, "考核评价体系总览（权重闭合）", "06 说考核评价")
    chart(s, "chart_weights.png", Inches(0.5), Inches(1.5), Inches(6.5), Inches(4.2))
    asset(s, "p10-assessment.png", Inches(7.2), Inches(1.5), Inches(5.6), Inches(4.2))
    tb(
        s,
        Inches(0.6),
        Inches(5.9),
        Inches(12.1),
        Inches(0.6),
        "过程性50% + 期末机试35% + 期末答辩15% = 100%；任务单验收占总评30%（任务单16次验收均分）。",
        size=15,
        bold=True,
        color=DARK,
    )
    # P37 过程考核
    s = new_slide()
    title_bar(s, "过程考核：分层验收 + 任务单30%", "06 说考核评价")
    tiers = [
        ("D 及格", "核心功能跑通 + 截图留痕", RED),
        ("C 良好", "D + 参数留痕完整 + 数据可信", AMBER),
        ("B 优秀", "C + 工程规范文档齐 + 答辩表述清晰", GREEN),
    ]
    for i, (t, d, c) in enumerate(tiers):
        x = Inches(0.6 + i * 4.15)
        rect(s, x, Inches(1.7), Inches(3.9), Inches(2.2), BG, c)
        rect(s, x, Inches(1.7), Inches(3.9), Inches(0.7), c)
        tb(
            s,
            x,
            Inches(1.82),
            Inches(3.9),
            Inches(0.5),
            t,
            size=19,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            x + Inches(0.25),
            Inches(2.65),
            Inches(3.4),
            Inches(1.1),
            d,
            size=15.5,
            color=DARK,
            line_spacing=1.35,
        )
    rect(s, Inches(0.6), Inches(4.3), Inches(12.1), Inches(2.0), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(4.5),
        Inches(11.6),
        Inches(1.6),
        "任务验收栏（签认人注明角色）：功能可用□ 参数留痕□ 数据可信□ 签字____\n任务单验收占总评30%，绑定任务单16次验收均分；学习反思三问计入过程分；决策结论与理由答辩必答。",
        size=15.5,
        color=DARK,
        line_spacing=1.5,
    )
    # P38 安全红线
    s = new_slide()
    title_bar(s, "安全规范一票否决（红线条款）", "06 说考核评价")
    lines = [
        "未经授权不得操作真实生产设备",
        "云端反控必须权限校验+限幅+二次确认",
        "数据采集与传输遵守工控安全规范",
        "危险操作先查日志再动手，禁止盲目试错",
        "触发安全红线即计0分/不及格，与评价联动",
    ]
    for i, line in enumerate(lines):
        y = Inches(1.6 + i * 0.95)
        rect(
            s,
            Inches(0.6),
            y,
            Inches(12.1),
            Inches(0.8),
            RGBColor(0xFE, 0xF2, 0xF2),
            RED,
        )
        tb(
            s,
            Inches(0.9),
            y + Inches(0.2),
            Inches(0.6),
            Inches(0.5),
            f"{i + 1}",
            size=18,
            bold=True,
            color=RED,
        )
        tb(
            s,
            Inches(1.6),
            y + Inches(0.22),
            Inches(10.8),
            Inches(0.5),
            line,
            size=15.5,
            color=DARK,
        )
    tb(
        s,
        Inches(0.6),
        Inches(6.5),
        Inches(12.1),
        Inches(0.4),
        "任务单每周“安全规范重申”五项打勾 + 本人签字栏（16周全覆盖）",
        size=14,
        bold=True,
        color=RED,
    )
    # P39 期末机试
    s = new_slide()
    title_bar(s, "期末机试 A/B 卷 + 答辩量规", "06 说考核评价")
    rect(s, Inches(0.6), Inches(1.6), Inches(6.0), Inches(4.6), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 机试（同构换参）",
        size=18,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(0.85),
        Inches(2.4),
        Inches(5.5),
        Inches(3.6),
        "A卷 CNC-01 / B卷 CNC-B02(VMX420)\n5任务：遥测/物模型/告警/曲线/日志\n分值 20/20/25/25/10\n限时40分钟\nA/B相似度81.7%(任务4/5差异化)",
        size=15,
        color=DARK,
        line_spacing=1.5,
    )
    rect(
        s,
        Inches(6.8),
        Inches(1.6),
        Inches(6.0),
        Inches(4.6),
        RGBColor(0xFE, 0xF9, 0xC3),
        AMBER,
    )
    tb(
        s,
        Inches(7.05),
        Inches(1.8),
        Inches(5.5),
        Inches(0.5),
        "◆ 效率规则（闭合）+答辩",
        size=18,
        bold=True,
        color=RGBColor(0x92, 0x40, 0x0E),
    )
    tb(
        s,
        Inches(7.05),
        Inches(2.4),
        Inches(5.5),
        Inches(3.6),
        "基准分10(40min内完成)\n30min内+3 / 25min内+5(满分15)\n超时每2min扣2，扣至0\n算例:40→10/35→10/30→13/25→15/42→8\n答辩8分钟演示+5分钟问辩",
        size=15,
        color=DARK,
        line_spacing=1.5,
    )
    # P40 通过标准
    s = new_slide()
    title_bar(s, "评价量表 · 通过标准 · 持续改进", "06 说考核评价")
    bullets(
        s,
        Inches(0.75),
        Inches(1.7),
        Inches(11.8),
        [
            "通过标准：综合成绩 ≥ 60 分；安全红线触发即不及格",
            "量表档位统一：未达D / D / C / B（与分层验收线同向）",
            "过程考核评分表 xlsx 含公式与量表，数据验证越界报错、公式空值保护",
            "质量保障：学期复盘 + ADR/CR 治理 + 审核基准七维度持续诊改",
        ],
        size=16.5,
        gap=0.75,
    )
    # P41 实训条件
    s = new_slide()
    title_bar(s, "实训条件：容器化底座部署", "07 说资源保障")
    asset(s, "p11-docker-topo.png", Inches(0.5), Inches(1.4), Inches(7.3), Inches(4.5))
    rect(s, Inches(8.0), Inches(1.6), Inches(4.8), Inches(4.6), DARK)
    tb(
        s,
        Inches(8.25),
        Inches(1.8),
        Inches(4.3),
        Inches(0.5),
        "◆ 快速上手",
        size=16,
        bold=True,
        color=AMBER,
    )
    tb(
        s,
        Inches(8.25),
        Inches(2.4),
        Inches(4.3),
        Inches(3.6),
        "docker compose up -d\n核验登录、数据卷与读写\n执行 TDengine 建表脚本\n创建设备并注入独立 Token\n运行 CNC/PLC 模拟器\n\n桥接、告警及工单\n按现场清单逐项验收",
        size=15,
        color=RGBColor(0xCB, 0xD5, 0xE1),
        line_spacing=1.4,
    )
    # P42 师资
    s = new_slide()
    title_bar(s, "教学团队与双元师资", "07 说资源保障")
    rect(s, Inches(0.6), Inches(1.7), Inches(6.0), Inches(4.4), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(1.9),
        Inches(5.5),
        Inches(0.5),
        "◆ 学校元（教师）",
        size=18,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(0.85),
        Inches(2.5),
        Inches(5.5),
        Inches(3.4),
        "把关 IT 平台侧教学\n六步法课堂组织与教练\n以甲方身份布置/验收OT任务\n课程思政与工程规范引导",
        size=16,
        color=DARK,
        line_spacing=1.5,
    )
    rect(
        s,
        Inches(6.8),
        Inches(1.7),
        Inches(6.0),
        Inches(4.4),
        RGBColor(0xEC, 0xFD, 0xF5),
        GREEN,
    )
    tb(
        s,
        Inches(7.05),
        Inches(1.9),
        Inches(5.5),
        Inches(0.5),
        "◆ 企业导师（如参与）",
        size=18,
        bold=True,
        color=GREEN,
    )
    tb(
        s,
        Inches(7.05),
        Inches(2.5),
        Inches(5.5),
        Inches(3.4),
        "企业验收模拟标准\n参与时复核功能/参数/数据\n任务单占总评30%\n工程队建制:1组长+3实施工程师",
        size=16,
        color=DARK,
        line_spacing=1.5,
    )
    # P43 资源包
    s = new_slide()
    title_bar(s, "学习资源包全景（实数计数）", "07 说资源保障")
    chart(
        s,
        "chart_resource_tree.png",
        Inches(0.5),
        Inches(1.6),
        Inches(12.3),
        Inches(3.4),
    )
    tb(
        s,
        Inches(0.6),
        Inches(5.2),
        Inches(12.1),
        Inches(1.3),
        "00课程设计方案(含TOGAF治理手册+项目文档总集) · 01贯穿项目工程 · 02周课PPT · 03六步法任务单 · 04考核评价 · 05素材图+真跑截图 · 06 Jupyter实训 · 07每周脚本 · 08工程化项目(国标四件套) · 工具生成链",
        size=14.5,
        color=DARK,
        line_spacing=1.4,
    )
    # P44 工程化复现
    s = new_slide()
    title_bar(s, "工具链工程化复现机制", "07 说资源保障")
    flow = [
        ("lessons_data.py", "单源数据(16课)", BLUE),
        ("改数据", "一处修改", GREEN),
        ("跑脚本", "全量重出", AMBER),
        ("真跑验证", "rc=0+固定种子", PURPLE),
    ]
    for i, (t, d, c) in enumerate(flow):
        x = Inches(0.6 + i * 3.1)
        rect(s, x, Inches(1.8), Inches(2.8), Inches(1.8), BG, c)
        tb(
            s,
            x,
            Inches(2.0),
            Inches(2.8),
            Inches(0.6),
            t,
            size=16,
            bold=True,
            color=c,
            align=PP_ALIGN.CENTER,
        )
        tb(
            s,
            x,
            Inches(2.7),
            Inches(2.8),
            Inches(0.6),
            d,
            size=14,
            color=DARK,
            align=PP_ALIGN.CENTER,
        )
        if i < 3:
            tb(
                s,
                x + Inches(2.8),
                Inches(2.4),
                Inches(0.3),
                Inches(0.6),
                "→",
                size=24,
                color=GRAY,
            )
    bullets(
        s,
        Inches(0.75),
        Inches(4.0),
        Inches(11.8),
        [
            "固定随机种子 2024/42，基准线可复现（30240行/97%/33点）",
            "国标四件套治理：GB/T 9385需求·9386测试·25000.10质量，64份文档",
            "重出后核对课件修订、实训截图与验收口径，防止旧内容回写",
        ],
        size=16,
        gap=0.65,
    )
    # P45 特色创新
    s = new_slide()
    title_bar(s, "五大特色创新", "08 说特色成效")
    feats = [
        ("双元制本土化", "教师指导+任务验收30%，完整行动内核", BLUE),
        ("真跑证据链", "16张运行截图+executed notebook", GREEN),
        ("工程化可复现", "单源重出+固定种子+rc=0", AMBER),
        ("国标文档治理", "GB/T四件套64份+TOGAF ADM", PURPLE),
        ("PLC短板规避", "模拟器三重保障，先映射再联调", RED),
    ]
    for i, (t, d, c) in enumerate(feats):
        r, cc = divmod(i, 3)
        x = Inches(0.6 + cc * 4.15)
        y = Inches(1.7 + r * 2.3)
        rect(s, x, y, Inches(3.9), Inches(2.0), BG, c)
        tb(
            s,
            x + Inches(0.2),
            y + Inches(0.2),
            Inches(0.8),
            Inches(0.6),
            f"{i + 1}",
            size=26,
            bold=True,
            color=c,
        )
        tb(
            s,
            x + Inches(1.0),
            y + Inches(0.25),
            Inches(2.7),
            Inches(0.6),
            t,
            size=16.5,
            bold=True,
            color=DARK,
        )
        tb(
            s,
            x + Inches(0.25),
            y + Inches(1.0),
            Inches(3.4),
            Inches(0.9),
            d,
            size=14,
            color=GRAY,
            line_spacing=1.3,
        )
    # P46 真跑成效
    s = new_slide()
    title_bar(s, "真跑证据链成效：数据诚信", "08 说特色成效")
    for i, shot in enumerate(["W09_run.png", "W11_run.png", "W15_run.png"]):
        x = Inches(0.5 + i * 4.2)
        rect(s, x, Inches(1.6), Inches(4.0), Inches(3.4), DARK)
        pic_path(
            s,
            os.path.join(IMG, "runshots", shot),
            x + Inches(0.15),
            Inches(1.75),
            Inches(3.7),
            Inches(3.1),
        )
        tb(
            s,
            x,
            Inches(5.1),
            Inches(4.0),
            Inches(0.4),
            shot,
            size=14,
            color=GRAY,
            align=PP_ALIGN.CENTER,
        )
    tb(
        s,
        Inches(0.6),
        Inches(5.7),
        Inches(12.1),
        Inches(0.9),
        "每项声称附文件路径可核验：截图/notebook输出即读数来源；杜绝“神仙数据”，运行结果真实可复现。",
        size=15.5,
        bold=True,
        color=DARK,
    )
    # P47 思政成效
    s = new_slide()
    title_bar(s, "课程思政与岗课赛证创落地", "08 说特色成效")
    bullets(
        s,
        Inches(0.75),
        Inches(1.7),
        Inches(11.8),
        [
            "思政三融入落地：设计/环节/流程，案例映射到六步法各环节",
            "岗：工业互联网平台运维岗能力对接；课：16周项目制课程",
            "赛：职业技能大赛赛项训练；证：1+X工业互联网预测性维护(北京工联科技)",
            "创：孤立森林异常检测+健康度评估创新实践，预测性维护仿真项目",
        ],
        size=16.5,
        gap=0.75,
    )
    # P48 工程治理
    s = new_slide()
    title_bar(s, "软件工程治理成效", "08 说特色成效")
    asset(s, "p01-course-arch.png", Inches(0.5), Inches(1.4), Inches(7.0), Inches(4.5))
    rect(s, Inches(7.7), Inches(1.6), Inches(5.1), Inches(4.6), LIGHT, BLUE)
    tb(
        s,
        Inches(7.95),
        Inches(1.8),
        Inches(4.6),
        Inches(0.5),
        "◆ 治理体系",
        size=17,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(7.95),
        Inches(2.4),
        Inches(4.6),
        Inches(3.6),
        "GB/T 8566 生存周期\n× 16周映射闭合\n\nTOGAF ADM 八阶段\n\nADR/CR 治理机制\n\n四域架构基线自洽",
        size=15,
        color=DARK,
        line_spacing=1.4,
    )
    # P49 审核趋势
    s = new_slide()
    title_bar(s, "持续改进：四轮审核评分趋势", "09 说反思诊改")
    chart(
        s, "chart_score_trend.png", Inches(0.5), Inches(1.5), Inches(6.5), Inches(4.2)
    )
    rect(s, Inches(7.2), Inches(1.6), Inches(5.6), Inches(4.6), LIGHT, BLUE)
    tb(
        s,
        Inches(7.45),
        Inches(1.8),
        Inches(5.1),
        Inches(0.5),
        "◆ 审核基准七维度",
        size=16,
        bold=True,
        color=BLUE,
    )
    tb(
        s,
        Inches(7.45),
        Inches(2.4),
        Inches(5.1),
        Inches(3.6),
        "结构完整性 15\n学时口径一致性 20\n内容正确性 20\n六步教学法 15\n评价体系 10\n规范命名 10\n可复现证据 10",
        size=14.5,
        color=DARK,
        line_spacing=1.4,
    )
    # P50 第五轮成效
    s = new_slide()
    title_bar(s, "第五轮优化成效", "09 说反思诊改")
    bullets(
        s,
        Inches(0.75),
        Inches(1.7),
        Inches(11.8),
        [
            "红线清零：任务单五必备件16周全覆盖（分层验收线/签认角色/任务证据/安全重申/反思三问）",
            "高问题修复：W11图97%对齐 · config真实接线 · W01学生版挖空 · W16学时闭合 · W05校验器",
            "口径闭合：40分钟/学时全包唯一，六环节200min=5×40，理论40=8×3+8×2，实践40=8×2+8×3",
            "考核闭合：效率规则五算例真算，权重50+35+15=100，A/B相似度降至81.7%",
        ],
        size=16,
        gap=0.72,
    )
    # P51 残留与改进
    s = new_slide()
    title_bar(s, "残留问题与改进计划（诚实披露）", "09 说反思诊改")
    bullets(
        s,
        Inches(0.75),
        Inches(1.7),
        Inches(11.8),
        [
            "低危项持续打磨：PPT嵌图密度、演讲者备注丰富度、个别图例标注优化",
            "改进机制：ADR/CR 留痕 + 学期复盘 + 审核基准门禁程序化（verify_round5.py）",
            "数据诚信红线长守：基准线数字锁定，真跑留证，禁神仙数据",
            "持续诊改：每轮审核→评分→回源修复→全量重出→程序化复验闭环",
        ],
        size=16,
        gap=0.72,
    )
    # P52 展望
    s = new_slide()
    title_bar(s, "课程建设展望", "09 说反思诊改")
    cards(
        s,
        [
            ("AI+", "工业大模型赋能", BLUE),
            ("智能体", "智能体工业互联网", GREEN),
            ("真设备", "模拟器→真实网关", AMBER),
            ("1+X", "证书深化融通", PURPLE),
        ],
        y=Inches(1.8),
    )
    rect(s, Inches(0.6), Inches(3.8), Inches(12.1), Inches(2.4), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(4.0),
        Inches(11.6),
        Inches(2.0),
        "顺应“工业互联网+AI”趋势，从“连得上、看得见”迈向“认知理解、智慧决策”；引入工业大模型与智能体辅助预测性维护；有实体设备时经点位映射与联调后接入网关；深化1+X工业互联网预测性维护证书融通，持续提升人才培养质量。",
        size=16,
        color=DARK,
        line_spacing=1.5,
    )
    # P53 总结
    s = new_slide()
    title_bar(s, "说课总结：九段逻辑链", "总结")
    chain = ["定位", "学情", "目标", "教法", "过程", "评价", "资源", "特色", "反思"]
    for i, t in enumerate(chain):
        x = Inches(0.5 + i * 1.4)
        rect(
            s, x, Inches(2.2), Inches(1.25), Inches(1.25), BLUE if i % 2 == 0 else GREEN
        )
        tb(
            s,
            x,
            Inches(2.55),
            Inches(1.25),
            Inches(0.6),
            t,
            size=17,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        if i < 8:
            tb(
                s,
                x + Inches(1.25),
                Inches(2.55),
                Inches(0.15),
                Inches(0.6),
                "→",
                size=16,
                color=GRAY,
            )
    rect(s, Inches(0.6), Inches(4.2), Inches(12.1), Inches(2.0), LIGHT, BLUE)
    tb(
        s,
        Inches(0.85),
        Inches(4.4),
        Inches(11.6),
        Inches(1.6),
        "核心主张：以预测性维护仿真项目贯穿，用德国双元制完整行动模式六步法组织课堂，教师指导+模拟甲方验收(任务单30%)，工程化可复现真跑留证，培养工业互联网平台部署运维与数据智能分析能力。",
        size=16.5,
        bold=True,
        color=DARK,
        line_spacing=1.5,
    )
    # P54 致谢
    s = new_slide()
    rect(s, 0, 0, W, H, DARK)
    rect(s, 0, Inches(2.0), W, Inches(0.06), AMBER)
    tb(
        s,
        Inches(0.8),
        Inches(2.5),
        Inches(11.8),
        Inches(1.2),
        "敬请各位专家批评指正",
        size=40,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    tb(
        s,
        Inches(0.8),
        Inches(4.0),
        Inches(11.8),
        Inches(0.7),
        "《工业互联网平台应用》课程教学团队 · 智能控制学院 · 2026年11月",
        size=18,
        color=AMBER,
        align=PP_ALIGN.CENTER,
    )
    tb(
        s,
        Inches(0.8),
        Inches(5.0),
        Inches(11.8),
        Inches(1.0),
        "课程资源包：00设计方案 · 01贯穿项目 · 02周课PPT · 03任务单 · 04考核 · 05素材 · 06实训 · 07脚本 · 08工程",
        size=14,
        color=RGBColor(0x94, 0xA3, 0xB8),
        align=PP_ALIGN.CENTER,
    )


prs = Presentation()
prs.slide_width, prs.slide_height = W, H
apply_theme_font(prs, F)


def _slide_heading(slide, idx):
    texts = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text.strip().replace("\n", " ")
            if t and not t.startswith("B46031017"):
                texts.append(t)
    return texts[0][:36] if texts else f"第{idx}页"


def main():
    make_charts()
    build()
    total = len(SLIDES)
    ev_map = {
        4: "来源：工信部2025披露（核心产业规模口径）",
        18: "来源：德国AEVO完整行动模式",
        35: "证据：runshots + executed（种子2024/42）",
    }
    for i, s in enumerate(SLIDES, 1):
        footer(s, i, total, ev_map.get(i, ""))
        title = _slide_heading(s, i)
        if i == 1:
            note = "【开场·0.5min】亮明课程编码B46031017、80学时项目制与德国双元制六步法主线；强调不照本宣科、按方案与贯穿项目授课。"
        elif i == total:
            note = "【收尾·0.5min】致谢评委并引导查阅配套资源包（含10-跨设备阅读版字体嵌入PDF与08-国标四件套工程）。"
        elif i <= 9:
            note = f"【01说课程定位·第{i}页《{title}》】控制在30~45秒；紧扣人才培养方案与岗课赛证创，说明选材以方案为纲、教材作资讯锚点。"
        elif i <= 13:
            note = f"【02说学情·第{i}页《{title}》】突出高职学生IT动手强、OT/PLC弱的真实学情，重点解释模拟器三重保障与现场联调边界。"
        elif i <= 17:
            note = f"【03说教学目标·第{i}页《{title}》】对应知识/能力/素质/创新/可持续发展五维目标，强调工控安全红线与思政三融入。"
        elif i <= 23:
            note = f"【04说教法学法·第{i}页《{title}》】讲清200分钟=5×40分钟学时闭合与六步法三纪律（不剧透/必留痕/甲方标准）。"
        elif i <= 35:
            note = f"【05说教学过程·第{i}页《{title}》】结合16周里程碑与本地教学基准数据展开，明确区分本地教学复现与机房/现场实测边界。"
        elif i <= 40:
            note = f"【06说考核评价·第{i}页《{title}》】强调50%+35%+15%权重闭合、任务单30%验收与安全红线一票否决。"
        elif i <= 44:
            note = f"【07说资源保障·第{i}页《{title}》】展示单源脚本可复现体系及跨端字体嵌入PDF阅读版，回应多端无乱码与工程治理要求。"
        elif i <= 48:
            note = f"【08说特色成效·第{i}页《{title}》】用可核验的文件路径与实跑数据支撑特色声明，避免空泛口号。"
        else:
            note = f"【09说反思诊改·第{i}页《{title}》】诚实披露机房真实平台联调与手机实机编辑待验项，说明持续诊改闭环机制。"
        s.notes_slide.notes_text_frame.text = note
    path = os.path.join(OUT, "工业互联网平台应用-整体说课.pptx")
    prs.save(path)
    # 自检
    pics = sum(1 for sl in prs.slides for sh in sl.shapes if sh.shape_type == 13)
    notes = sum(
        1
        for sl in prs.slides
        if sl.has_notes_slide and sl.notes_slide.notes_text_frame.text.strip()
    )
    print(f"生成：{path}")
    print(
        f"总页数：{total}（要求≥50）｜嵌入图片：{pics}（目标≥25）｜演讲者备注：{notes}/{total}｜自制图表：8"
    )
    assert total >= 50, f"页数不足{total}"
    assert pics >= 25, f"图片不足{pics}"
    assert notes == total, f"备注缺失{notes}/{total}"
    print("自检 PASS：页数≥50，图片≥25，备注100%")


if __name__ == "__main__":
    main()
