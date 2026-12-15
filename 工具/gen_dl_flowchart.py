# -*- coding: utf-8 -*-
"""深度学习完整流程图（中文）：主流程 + 训练内循环 + 判定分支 + 反馈回路。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch
from matplotlib import font_manager

CAND = ["PingFang SC", "Heiti SC", "Arial Unicode MS", "Songti SC", "Noto Sans CJK SC"]
avail = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((c for c in CAND if c in avail), None)
if FONT is None:
    raise SystemExit("no CJK font found")
plt.rcParams["font.family"] = FONT
plt.rcParams["axes.unicode_minus"] = False
print("font:", FONT)

NAVY = "#1F3864"
BLUE = "#4472C4"
BLUE_F = "#E8EEF9"
TEAL = "#2E9E97"
TEAL_F = "#E4F4F3"
AMBER = "#D98E2B"
AMBER_F = "#FDF4E3"
AMBER_D = "#F6E2BC"
GREEN = "#548235"
GREEN_F = "#EBF3E4"
RED = "#C0504D"
RED_F = "#FBEAE9"
NAVY_F = "#E7EBF4"
INK = "#404040"

fig, ax = plt.subplots(figsize=(13, 18), dpi=200)
ax.set_xlim(0, 100)
ax.set_ylim(0, 150)
ax.axis("off")
fig.patch.set_facecolor("white")


def box(cx, cy, w, h, title, detail, fc, ec, ts=11.5, ds=9.3):
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            boxstyle="round,pad=0.25,rounding_size=1.1",
            fc=fc,
            ec=ec,
            lw=1.6,
            zorder=3,
        )
    )
    if detail:
        n = detail.count("\n") + 1
        ax.text(
            cx,
            cy + h / 2 - 1.6,
            title,
            ha="center",
            va="center",
            fontsize=ts,
            fontweight="bold",
            color=NAVY,
            zorder=4,
        )
        ax.text(
            cx,
            cy - h / 2 + n * 0.72 + 0.55,
            detail,
            ha="center",
            va="center",
            fontsize=ds,
            color=INK,
            linespacing=1.35,
            zorder=4,
        )
    else:
        ax.text(
            cx,
            cy,
            title,
            ha="center",
            va="center",
            fontsize=ts,
            fontweight="bold",
            color=NAVY,
            zorder=4,
        )


def diamond(cx, cy, w, h, text):
    ax.add_patch(
        Polygon(
            [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
            closed=True,
            fc=AMBER_D,
            ec=AMBER,
            lw=1.6,
            zorder=3,
        )
    )
    ax.text(
        cx,
        cy,
        text,
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color=NAVY,
        zorder=4,
    )


def arrow(p1, p2, color=NAVY, lw=1.6, dashed=False, ms=14):
    ax.add_patch(
        FancyArrowPatch(
            p1,
            p2,
            arrowstyle="-|>",
            mutation_scale=ms,
            color=color,
            lw=lw,
            zorder=2,
            linestyle=(0, (5, 3)) if dashed else "solid",
            shrinkA=0,
            shrinkB=0,
        )
    )


def poly(pts, color=RED, lw=1.4, dashed=True, head=True):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(
        xs[:-1],
        ys[:-1],
        color=color,
        lw=lw,
        zorder=2,
        linestyle=(0, (5, 3)) if dashed else "solid",
    )
    if head:
        arrow(pts[-2], pts[-1], color=color, lw=lw, dashed=dashed, ms=12)


# ---- 标题 ----
ax.text(
    50,
    146.6,
    "深度学习完整流程图",
    ha="center",
    va="center",
    fontsize=25,
    fontweight="bold",
    color=NAVY,
)
ax.text(
    50,
    142.9,
    "Deep Learning End-to-End Pipeline · 数据 → 建模 → 训练 → 评估 → 部署 → 迭代",
    ha="center",
    va="center",
    fontsize=11.5,
    color=INK,
)

# ---- 阶段色带 ----
bands = [
    ("数据准备", 106, 141, BLUE),
    ("模型构建", 88, 106, TEAL),
    ("训练与调优", 36, 88, AMBER),
    ("评估验收", 18, 36, GREEN),
    ("部署迭代", 1, 18, NAVY),
]
for name, y0, y1, c in bands:
    ax.add_patch(
        FancyBboxPatch(
            (1, y0),
            4,
            y1 - y0,
            boxstyle="round,pad=0.2,rounding_size=0.8",
            fc=c,
            ec="none",
            alpha=0.16,
            zorder=1,
        )
    )
    ax.text(
        3,
        (y0 + y1) / 2,
        name,
        ha="center",
        va="center",
        rotation=90,
        fontsize=11,
        fontweight="bold",
        color=c,
        zorder=2,
    )

# ---- 主流程节点 ----
box(
    40,
    136,
    44,
    6.5,
    "① 任务定义与目标设定",
    "分类 / 回归 / 检测 / 分割 / 生成\n明确评估指标、算力与时延约束",
    BLUE_F,
    BLUE,
)
box(
    40,
    127,
    44,
    6.5,
    "② 数据收集与标注",
    "采集 / 爬取 / 传感器日志\n人工标注 + 标注质检",
    BLUE_F,
    BLUE,
)
box(
    40,
    118,
    44,
    6.5,
    "③ 数据预处理与清洗",
    "缺失 / 异常 / 去重处理\n归一化 · 标准化 · 类别编码",
    BLUE_F,
    BLUE,
)
box(
    40,
    109,
    44,
    6.5,
    "④ 数据增强与数据集划分",
    "翻转 / 裁剪 / 加噪 / 合成\n训练 : 验证 : 测试 = 7 : 2 : 1",
    BLUE_F,
    BLUE,
)
box(
    40,
    100,
    44,
    6.5,
    "⑤ 模型选型与结构设计",
    "MLP / CNN / RNN / LSTM / Transformer\n层数 · 宽度 · 激活函数 · 参数初始化",
    TEAL_F,
    TEAL,
)
box(
    40,
    91,
    44,
    6.5,
    "⑥ 训练要素配置",
    "损失: 交叉熵 / MSE\n优化器: Adam / SGD · 学习率 · Batch · Epoch",
    TEAL_F,
    TEAL,
)

# ---- 训练内循环面板 ----
ax.add_patch(
    FancyBboxPatch(
        (14, 56),
        52,
        28,
        boxstyle="round,pad=0.3,rounding_size=1.4",
        fc=AMBER_F,
        ec=AMBER,
        lw=1.8,
        zorder=2,
    )
)
ax.text(
    40,
    81.6,
    "⑦ 训练内循环 —— 每个 Batch 迭代一次",
    ha="center",
    va="center",
    fontsize=12,
    fontweight="bold",
    color=NAVY,
    zorder=4,
)
box(
    27,
    73,
    23,
    8,
    "前向传播",
    "逐层 z=W·a+b\na=σ(z) 得预测 ŷ",
    "white",
    AMBER,
    ts=10.5,
    ds=9,
)
box(53, 73, 23, 8, "计算损失", "L(ŷ, y)\n衡量预测偏差", "white", AMBER, ts=10.5, ds=9)
box(
    53,
    63,
    23,
    8,
    "反向传播",
    "链式法则逐层\n求梯度 ∂L/W",
    "white",
    AMBER,
    ts=10.5,
    ds=9,
)
box(
    27,
    63,
    23,
    8,
    "参数更新",
    "W ← W − η·∂L/∂W\nAdam / SGD 步进",
    "white",
    AMBER,
    ts=10.5,
    ds=9,
)
arrow((38.5, 73), (41.5, 73), color=AMBER, lw=1.5, ms=11)
arrow((53, 69), (53, 67), color=AMBER, lw=1.5, ms=11)
arrow((41.5, 63), (38.5, 63), color=AMBER, lw=1.5, ms=11)
arrow((27, 67), (27, 69), color=AMBER, lw=1.5, ms=11)
ax.text(
    40,
    57.6,
    "循环遍历全部 Batch = 1 个 Epoch；重复多个 Epoch 至收敛",
    ha="center",
    va="center",
    fontsize=9.3,
    color=INK,
    zorder=4,
)

box(
    40,
    50,
    44,
    6.5,
    "⑧ 验证与监控",
    "验证集 loss / acc 曲线\n过拟合 · 欠拟合诊断",
    AMBER_F,
    AMBER,
)
diamond(40, 41, 16, 8, "验证达标?")
box(
    80,
    41,
    20,
    11,
    "调优与改进",
    "Dropout / L2 / 早停\n学习率调度 · 超参搜索\n改结构 · 补数据",
    RED_F,
    RED,
    ts=10.5,
    ds=9,
)
box(
    40,
    32,
    44,
    6.5,
    "⑨ 测试集评估",
    "准确率 / 精确率 / 召回率 / F1 / AUC\n混淆矩阵 · 泛化能力检验",
    GREEN_F,
    GREEN,
)
diamond(40, 23, 16, 8, "测试达标?")
box(
    40,
    14,
    44,
    6.5,
    "⑩ 模型导出与部署",
    "ONNX / TorchScript 导出\n量化 · 剪枝 · 云端 API / 边缘端",
    NAVY_F,
    NAVY,
)
box(
    40,
    5,
    44,
    6.5,
    "⑪ 在线监控与持续迭代",
    "数据漂移 / 性能衰减监测\n触发再训练闭环",
    NAVY_F,
    NAVY,
)

# ---- 主流程箭头 ----
for y0, y1 in [
    (132.75, 130.25),
    (123.75, 121.25),
    (114.75, 112.25),
    (105.75, 103.25),
    (96.75, 94.25),
    (87.75, 84.3),
    (56, 53.25),
    (46.75, 45),
    (37, 35.25),
    (28.75, 27),
    (19, 17.25),
    (10.75, 8.25),
]:
    arrow((40, y0), (40, y1))

# ---- 判定分支与反馈 ----
arrow((48, 41), (70, 41), color=RED, dashed=True)
ax.text(59, 42.6, "否", ha="center", fontsize=9.5, color=RED, fontweight="bold")
ax.text(41.8, 36.1, "是", ha="left", fontsize=9.5, color=GREEN, fontweight="bold")
poly([(80, 46.5), (80, 100), (62.3, 100)])
ax.text(
    82.3,
    73,
    "调优反馈回路",
    ha="center",
    va="center",
    rotation=90,
    fontsize=9,
    color=RED,
)
poly([(48, 23), (80, 23), (80, 35.5)])
ax.text(59, 24.6, "否", ha="center", fontsize=9.5, color=RED, fontweight="bold")
ax.text(41.8, 18.1, "是", ha="left", fontsize=9.5, color=GREEN, fontweight="bold")
poly([(18, 5), (11, 5), (11, 127), (17.7, 127)])
ax.text(
    9.2,
    66,
    "再训练 / 数据更新反馈",
    ha="center",
    va="center",
    rotation=90,
    fontsize=9,
    color=RED,
)

# ---- 关键公式面板 ----
ax.add_patch(
    FancyBboxPatch(
        (68, 104),
        30,
        35,
        boxstyle="round,pad=0.3,rounding_size=1.2",
        fc="#F7F8FB",
        ec=NAVY,
        lw=1.4,
        zorder=2,
    )
)
ax.text(
    83,
    136,
    "关键公式与机制",
    ha="center",
    va="center",
    fontsize=11.5,
    fontweight="bold",
    color=NAVY,
    zorder=4,
)
formulas = [
    "前向: z = W·a_prev + b,  a = σ(z)",
    "损失: L = −Σ y·log(ŷ)  (交叉熵)",
    "反向: ∂L/W 链式法则逐层回传",
    "更新: W ← W − η·∂L/W  (Adam)",
    "激活: ReLU / Sigmoid / Tanh / GELU",
    "正则: Dropout / L2 / 早停 / 增强",
]
for i, s in enumerate(formulas):
    ax.text(
        70, 131 - i * 4.6, s, ha="left", va="center", fontsize=9.3, color=INK, zorder=4
    )

# ---- 图例 ----
ax.text(
    50,
    0.7,
    "图例: 圆角矩形=阶段步骤 ｜ 菱形=判定分支 ｜ 橙色面板=训练内循环 ｜ 红色虚线=反馈回路 ｜ 实线箭头=主流程",
    ha="center",
    va="center",
    fontsize=9,
    color=INK,
)


out = str(Path(__file__).resolve().parents[1] / "vibe_images/深度学习完整流程图.png")
fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white", pad_inches=0.25)
print("saved:", out)
