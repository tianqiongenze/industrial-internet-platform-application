# -*- coding: utf-8 -*-
"""迁移学习完整流程图（中文）：主流程 + 四策略分支 + 迁移训练内循环 + 负迁移监控 + 反馈回路。"""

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
PURPLE = "#7030A0"
PURPLE_F = "#F0E8F7"
NAVY_F = "#E7EBF4"
INK = "#404040"

fig, ax = plt.subplots(figsize=(13, 20.8), dpi=200)
ax.set_xlim(0, 100)
ax.set_ylim(0, 160)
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


def diamond(cx, cy, w, h, text, fs=10.5):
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
        fontsize=fs,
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


def line(pts, color=NAVY, lw=1.6, dashed=False):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(
        xs,
        ys,
        color=color,
        lw=lw,
        zorder=2,
        linestyle=(0, (5, 3)) if dashed else "solid",
    )


def poly(pts, color=RED, lw=1.4, dashed=True):
    line(pts[:-1], color=color, lw=lw, dashed=dashed)
    arrow(pts[-2], pts[-1], color=color, lw=lw, dashed=dashed, ms=12)


# ---- 标题 ----
ax.text(
    50,
    156.6,
    "迁移学习完整流程图",
    ha="center",
    va="center",
    fontsize=25,
    fontweight="bold",
    color=NAVY,
)
ax.text(
    50,
    152.9,
    "Transfer Learning End-to-End Pipeline · 源域预训练 → 域差异评估 → 策略选择 → 迁移训练 → 评估 → 部署迭代",
    ha="center",
    va="center",
    fontsize=11,
    color=INK,
)

# ---- 阶段色带 ----
bands = [
    ("准备阶段", 114, 151, BLUE),
    ("策略决策", 90, 114, PURPLE),
    ("迁移训练与调优", 36, 90, AMBER),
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

# ---- 主流程：准备 ----
box(
    38,
    145,
    42,
    6.5,
    "① 目标任务与目标域分析",
    "分类 / 检测 / 分割 · 类别数\n样本量 · 标签情况 · 算力约束",
    BLUE_F,
    BLUE,
)
box(
    38,
    136,
    42,
    6.5,
    "② 源域与预训练模型选择",
    "ImageNet / COCO / 行业预训练\nResNet / ViT / EfficientNet · 许可核查",
    BLUE_F,
    BLUE,
)
box(
    38,
    127,
    42,
    6.5,
    "③ 目标域数据准备",
    "采集 · 标注 · 清洗 · 增强\n划分 训练 / 验证 / 测试",
    BLUE_F,
    BLUE,
)
box(
    38,
    118,
    42,
    6.5,
    "④ 域差异评估 (Domain Gap)",
    "t-SNE 可视化 · MMD / A-distance\n源域 vs 目标域特征分布对比",
    BLUE_F,
    BLUE,
)
diamond(38, 109, 22, 9, "目标域标签与样本量?", fs=9.8)

# ---- 四策略分支 ----
box(
    20,
    97,
    18,
    7.5,
    "特征提取",
    "冻结全部骨干·只训新头\n小样本(<1k)·域相似高",
    PURPLE_F,
    PURPLE,
    ts=10.5,
    ds=8.6,
)
box(
    41,
    97,
    18,
    7.5,
    "部分微调",
    "冻浅层·解冻深层+头\n中样本(1k–10k)·域相似",
    PURPLE_F,
    PURPLE,
    ts=10.5,
    ds=8.6,
)
box(
    62,
    97,
    18,
    7.5,
    "全量微调",
    "全解冻·分层低学习率\n大样本 或 域差异大",
    PURPLE_F,
    PURPLE,
    ts=10.5,
    ds=8.6,
)
box(
    83,
    97,
    18,
    7.5,
    "域适应(无标签)",
    "目标域无标签\n特征对齐/对抗/自训练",
    PURPLE_F,
    PURPLE,
    ts=10.5,
    ds=8.6,
)
for cx in (20, 41, 62, 83):
    arrow((38, 104.5), (cx, 100.75), color=PURPLE, lw=1.4, ms=11)
for cx in (20, 41, 62, 83):
    line([(cx, 93.25), (cx, 90)], color=PURPLE, lw=1.4)
line([(20, 90), (83, 90)], color=PURPLE, lw=1.4)
arrow((38, 90), (38, 88.3), color=PURPLE, lw=1.4, ms=11)

# ---- 迁移训练内循环面板 ----
ax.add_patch(
    FancyBboxPatch(
        (14, 56),
        56,
        32,
        boxstyle="round,pad=0.3,rounding_size=1.4",
        fc=AMBER_F,
        ec=AMBER,
        lw=1.8,
        zorder=2,
    )
)
ax.text(
    42,
    85.6,
    "⑤ 迁移训练内循环 —— 按所选策略迭代",
    ha="center",
    va="center",
    fontsize=12,
    fontweight="bold",
    color=NAVY,
    zorder=4,
)
ax.text(
    42,
    82.4,
    "⓪ 加载源域权重 → 替换任务头(新类别数) → 设置冻结掩码",
    ha="center",
    va="center",
    fontsize=9.3,
    color=INK,
    zorder=4,
)
box(
    27,
    75,
    23,
    8,
    "前向传播",
    "冻结层参数不更新\n逐层 z=W·a+b → ŷ",
    "white",
    AMBER,
    ts=10.5,
    ds=9,
)
box(
    53,
    75,
    23,
    8,
    "计算损失",
    "L(ŷ,y) 目标域标签\n域适应: 对齐/对抗损失",
    "white",
    AMBER,
    ts=10.5,
    ds=9,
)
box(
    53,
    64,
    23,
    8,
    "反向传播",
    "梯度仅流向\n解冻层与任务头",
    "white",
    AMBER,
    ts=10.5,
    ds=9,
)
box(
    27,
    64,
    23,
    8,
    "参数更新",
    "分层学习率\n头1e-3·深1e-4·浅1e-5",
    "white",
    AMBER,
    ts=10.5,
    ds=9,
)
arrow((38.5, 75), (41.5, 75), color=AMBER, lw=1.5, ms=11)
arrow((53, 71), (53, 68), color=AMBER, lw=1.5, ms=11)
arrow((41.5, 64), (38.5, 64), color=AMBER, lw=1.5, ms=11)
arrow((27, 68), (27, 71), color=AMBER, lw=1.5, ms=11)
ax.text(
    42,
    57.8,
    "每个 Batch 迭代；遍历全部数据 = 1 Epoch；早停监控验证集",
    ha="center",
    va="center",
    fontsize=9.3,
    color=INK,
    zorder=4,
)

# ---- 关键机制面板 ----
ax.add_patch(
    FancyBboxPatch(
        (72, 56),
        22,
        32,
        boxstyle="round,pad=0.3,rounding_size=1.2",
        fc="#F7F8FB",
        ec=NAVY,
        lw=1.4,
        zorder=2,
    )
)
ax.text(
    83,
    85.6,
    "关键机制与防坑",
    ha="center",
    va="center",
    fontsize=11,
    fontweight="bold",
    color=NAVY,
    zorder=4,
)
mech = [
    "浅层通用: 边缘/纹理/形状",
    "深层专用: 随任务替换",
    "分层 lr: 头 > 深 > 浅",
    "防遗忘: 低lr/冻结/EWC",
    "负迁移: 对照从零训练",
    "域差度量: MMD/A-distance",
    "无标签: UDA 对齐/对抗",
]
for i, s in enumerate(mech):
    ax.text(
        73.5, 81 - i * 3.6, s, ha="left", va="center", fontsize=8.8, color=INK, zorder=4
    )

# ---- 验证 / 评估 / 部署 ----
box(
    38,
    50,
    42,
    6.5,
    "⑥ 验证与负迁移监控",
    "val loss/acc · 与从零训练对照\n负迁移: 性能反降 → 换源/换策略",
    AMBER_F,
    AMBER,
)
diamond(38, 41, 16, 8, "验证达标?")
box(
    82,
    41,
    22,
    12,
    "策略调整",
    "解冻更多层 / 降低 lr\n加强增强 · 早停\n换源模型 / 改域适应",
    RED_F,
    RED,
    ts=10.5,
    ds=9,
)
box(
    38,
    32,
    42,
    6.5,
    "⑦ 测试集评估",
    "目标域指标: acc / F1 / mAP\n与基线(从零训)对比迁移增益",
    GREEN_F,
    GREEN,
)
diamond(38, 23, 16, 8, "测试达标?")
box(
    38,
    14,
    42,
    6.5,
    "⑧ 模型导出与部署",
    "ONNX / TorchScript 导出\n量化 · 边缘端 · 云端 API",
    NAVY_F,
    NAVY,
)
box(
    38,
    5,
    42,
    6.5,
    "⑨ 在线监控与持续迁移",
    "域漂移监测 → 增量微调\n触发再迁移闭环",
    NAVY_F,
    NAVY,
)

# ---- 主流程箭头 ----
for y0, y1 in [
    (141.75, 139.25),
    (132.75, 130.25),
    (123.75, 121.25),
    (114.75, 113.5),
    (56, 53.25),
    (46.75, 45),
    (37, 35.25),
    (28.75, 27),
    (19, 17.25),
    (10.75, 8.25),
]:
    arrow((38, y0), (38, y1))

# ---- 判定分支与反馈 ----
arrow((46, 41), (71, 41), color=RED, dashed=True)
ax.text(58, 42.6, "否", ha="center", fontsize=9.5, color=RED, fontweight="bold")
ax.text(39.8, 36.1, "是", ha="left", fontsize=9.5, color=GREEN, fontweight="bold")
poly([(93, 41), (97, 41), (97, 136), (59.3, 136)])
ax.text(
    98.7,
    90,
    "负迁移 / 策略调整反馈",
    ha="center",
    va="center",
    rotation=90,
    fontsize=8.5,
    color=RED,
)
poly([(46, 23), (82, 23), (82, 35)])
ax.text(58, 24.6, "否", ha="center", fontsize=9.5, color=RED, fontweight="bold")
ax.text(39.8, 18.1, "是", ha="left", fontsize=9.5, color=GREEN, fontweight="bold")
poly([(17, 5), (8.5, 5), (8.5, 127), (16.7, 127)])
ax.text(
    6.8,
    66,
    "再迁移 / 数据更新反馈",
    ha="center",
    va="center",
    rotation=90,
    fontsize=9,
    color=RED,
)

# ---- 图例 ----
ax.text(
    50,
    0.7,
    "图例: 圆角矩形=阶段步骤 ｜ 菱形=判定分支 ｜ 紫色=迁移策略四选一 ｜ 橙色面板=迁移训练内循环 ｜ 红色虚线=反馈回路",
    ha="center",
    va="center",
    fontsize=9,
    color=INK,
)


out = str(Path(__file__).resolve().parents[1] / "vibe_images/迁移学习完整流程图.png")
fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white", pad_inches=0.25)
print("saved:", out)
