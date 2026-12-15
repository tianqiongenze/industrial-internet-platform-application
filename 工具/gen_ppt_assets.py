# -*- coding: utf-8 -*-
"""生成《工业互联网平台应用》16 课 PPT 素材图（12 张示意图 + 2 张真跑数据图）"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os
import shutil

OUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "05-PPT素材图"
)
os.makedirs(OUT, exist_ok=True)
plt.rcParams["font.sans-serif"] = [
    "PingFang SC",
    "Hiragino Sans GB",
    "Heiti TC",
    "Microsoft YaHei",
    "Source Han Sans CN",
    "Noto Sans CJK SC",
]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.dpi"] = 150
C_BLUE, C_AMBER, C_GREEN, C_RED, C_PURPLE, C_GRAY = (
    "#2563EB",
    "#F59E0B",
    "#10B981",
    "#EF4444",
    "#8B5CF6",
    "#64748B",
)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved:", name)


def box(
    ax, x, y, w, h, text, fc, ec, fs=10.5, tc="#0F172A", bold=False, lw=1.4, rad=0.12
):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle=f"round,pad=0.05,rounding_size={rad}",
            fc=fc,
            ec=ec,
            lw=lw,
        )
    )
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=fs,
        color=tc,
        fontweight="bold" if bold else "normal",
    )


def arrow(ax, x1, y1, x2, y2, color="#475569", lw=1.8, rad=0.0, style="-|>"):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle=style, lw=lw, color=color, connectionstyle=f"arc3,rad={rad}"
        ),
    )


# ============ p01 课程总体架构（三层 + 模块映射） ============
def p01():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 9)
    ax.axis("off")
    box(ax, 0.4, 6.4, 11.2, 2.0, "", "#EFF6FF", C_BLUE, rad=0.18)
    ax.text(
        6.0,
        8.05,
        "应用层 SaaS —— 模块六·七",
        ha="center",
        fontsize=12,
        color=C_BLUE,
        fontweight="bold",
    )
    box(ax, 0.8, 6.7, 3.2, 0.9, "车间监控大屏", "white", C_BLUE, 10.5)
    box(ax, 4.3, 6.7, 3.2, 0.9, "设备健康榜", "white", C_BLUE, 10.5)
    box(ax, 7.8, 6.7, 3.4, 0.9, "移动工单 App", "white", C_BLUE, 10.5)
    box(ax, 0.4, 2.9, 11.2, 3.2, "", "#FDF2F8", C_PURPLE, rad=0.18)
    ax.text(
        6.0,
        5.75,
        "平台层 PaaS —— 模块三·四·五（本课程主战场）",
        ha="center",
        fontsize=12,
        color=C_PURPLE,
        fontweight="bold",
    )
    box(ax, 0.8, 4.35, 2.4, 1.05, "设备管理\n物模型", "white", C_PURPLE, 10)
    box(ax, 3.5, 4.35, 2.4, 1.05, "规则引擎\n告警", "white", C_PURPLE, 10)
    box(ax, 6.2, 4.35, 2.4, 1.05, "TDengine\n时序库", "white", C_PURPLE, 10)
    box(ax, 8.9, 4.35, 2.4, 1.05, "数据分析\n孤立森林 AI", "white", C_PURPLE, 10)
    ax.text(
        6.0,
        3.55,
        "ThingsBoard 3.6（开源·大赛同款平台）  ·  Docker 容器化部署（模块一）",
        ha="center",
        fontsize=10.5,
        color="#7C3AED",
    )
    box(ax, 0.4, 0.3, 11.2, 2.2, "", "#ECFDF5", C_GREEN, rad=0.18)
    ax.text(
        6.0,
        2.15,
        "边缘与设备层 OT —— 模块二（南向接入）",
        ha="center",
        fontsize=12,
        color="#047857",
        fontweight="bold",
    )
    box(ax, 0.8, 0.6, 3.1, 0.95, "CNC-01/02/03\n数控机床遥测", "white", C_GREEN, 9.5)
    box(ax, 4.3, 0.6, 3.1, 0.95, "PLC 辅控点\nModbus TCP", "white", C_GREEN, 9.5)
    box(ax, 7.8, 0.6, 3.4, 0.95, "工业网关\n协议转换", "white", C_GREEN, 9.5)
    arrow(ax, 2.3, 1.62, 2.3, 4.3, C_GREEN, 2.0)
    arrow(ax, 5.8, 1.62, 5.8, 4.3, C_GREEN, 2.0)
    arrow(ax, 9.5, 1.62, 9.5, 4.3, C_GREEN, 2.0)
    arrow(ax, 4.0, 5.5, 4.0, 6.6, C_PURPLE, 2.0)
    arrow(ax, 9.0, 5.5, 9.0, 6.6, C_PURPLE, 2.0)
    save(fig, "p01-course-arch.png")


# ============ p02 六步教学法 ============
def p02():
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    steps = [
        ("① 资讯", "读懂任务\n查手册与需求书", "#2563EB"),
        ("② 计划", "定分工\n排工序与工时", "#0891B2"),
        ("③ 决策", "组间路演\n论证并定案", "#10B981"),
        ("④ 实施", "动手交付\n教师巡回教练", "#F59E0B"),
        ("⑤ 检查", "对照验收单\n自检+交叉互检", "#EF4444"),
        ("⑥ 评估", "复盘反思\n迁移改进", "#8B5CF6"),
    ]
    w, gap = 1.72, 0.18
    x0 = 0.35
    for i, (t, d, c) in enumerate(steps):
        x = x0 + i * (w + gap)
        ax.add_patch(
            FancyBboxPatch(
                (x, 3.1),
                w,
                2.5,
                boxstyle="round,pad=0.08,rounding_size=0.15",
                fc="white",
                ec=c,
                lw=2.2,
            )
        )
        ax.add_patch(
            FancyBboxPatch((x, 5.05), w, 0.55, boxstyle="round,pad=0.02", fc=c, ec=c)
        )
        ax.text(
            x + w / 2,
            5.32,
            t,
            ha="center",
            va="center",
            color="white",
            fontsize=11.5,
            fontweight="bold",
        )
        ax.text(
            x + w / 2, 4.05, d, ha="center", va="center", fontsize=9.5, color="#334155"
        )
        if i < 5:
            arrow(ax, x + w + 0.02, 4.35, x + w + gap - 0.02, 4.35, "#94A3B8", 2.0)
    ax.add_patch(
        FancyArrowPatch(
            (x0 + 5 * (w + gap) + w / 2, 2.9),
            (x0 + w / 2, 2.9),
            connectionstyle="arc3,rad=-0.10",
            arrowstyle="-|>",
            mutation_scale=18,
            lw=2,
            color=C_GRAY,
        )
    )
    ax.text(
        6.0,
        1.45,
        "六步教学法课堂纪律：教师不剧透 · 决策必留痕 · 验收对标准",
        ha="center",
        fontsize=12,
        color="#0F172A",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.45", fc="#FEF9C3", ec=C_AMBER, lw=1.4),
    )
    ax.text(
        6.0,
        0.55,
        "本课程每次课（2+3 学时）完整走一遍六步 —— 16 周循环 16 次，形成工程职业本能",
        ha="center",
        fontsize=10.5,
        color=C_GRAY,
    )
    save(fig, "p02-six-steps.png")


# ============ p03 16 周课程地图 ============
def p03():
    fig, ax = plt.subplots(figsize=(11.5, 4.8))
    mods = [
        ("模块一\n平台底座", 1, 2, C_BLUE),
        ("模块二\n南向接入", 3, 4, C_GREEN),
        ("模块三\n物模型·规则", 5, 7, C_PURPLE),
        ("模块四\n时序存储处理", 8, 9, "#0891B2"),
        ("模块五\nAI 数据分析", 10, 11, C_RED),
        ("模块六\n大屏与App", 12, 13, C_AMBER),
        ("模块七\n综合实战", 14, 16, "#334155"),
    ]
    for name, s, e, c in mods:
        ax.barh(0, e - s + 1, left=s - 0.5, height=0.62, color=c, alpha=0.9)
        ax.text(
            (s + e) / 2,
            0,
            f"{name}\nW{s}~{e}",
            ha="center",
            va="center",
            fontsize=9.5,
            color="white",
            fontweight="bold",
        )
    miles = [
        (2, "M1 底座"),
        (4, "M2 接入"),
        (6, "M3 孪生"),
        (7, "M4 告警"),
        (9, "M5 落库"),
        (11, "M6 预警"),
        (13, "M7 闭环"),
        (16, "交付"),
    ]
    for w, t in miles:
        ax.plot(w, -0.55, "v", color=C_RED, ms=9)
        ax.text(w, -0.85, t, ha="center", fontsize=8.5, color=C_RED, fontweight="bold")
    ax.set_xlim(0.4, 16.6)
    ax.set_ylim(-1.2, 0.75)
    ax.set_yticks([])
    ax.set_xticks(range(1, 17))
    ax.set_xlabel("周次", fontsize=11)
    ax.set_title(
        "贯穿项目里程碑地图：8 个里程碑，每周一交付",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    save(fig, "p03-16w-map.png")


# ============ p04 贯穿项目系统架构（双路南向接入正确拓扑） ============
def p04():
    fig, ax = plt.subplots(figsize=(12.2, 6.8))
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 9.6)
    ax.axis("off")

    ax.text(
        6.8,
        9.15,
        "启明智造·机加车间预测性维护平台 —— 双路南向接入与端到端架构",
        ha="center",
        fontsize=14,
        fontweight="bold",
        color="#0F172A",
    )

    # ── 左上：路 1（CNC 机床 MQTT 直连） ──
    box(ax, 0.3, 6.15, 3.0, 2.55, "", "#ECFDF5", C_GREEN, rad=0.16, lw=1.8)
    ax.text(
        1.8,
        8.42,
        "路① 主设备层（MQTT 直连）",
        ha="center",
        fontsize=10,
        color="#047857",
        fontweight="bold",
    )
    for i, (n, t) in enumerate(
        [
            ("CNC-01", "VMC850 加工中心"),
            ("CNC-02", "CK6150 数控车床"),
            ("CNC-03", "VMC850 加工中心"),
        ]
    ):
        box(ax, 0.48, 7.62 - i * 0.65, 2.64, 0.54, f"{n} · {t}", "white", C_GREEN, 8.8)

    # ── 左中：路 2（PLC 辅控点 → 工业网关 → 平台） ──
    box(
        ax,
        0.3,
        3.45,
        2.7,
        2.15,
        "路② 车间公共辅控\nPLC 从站\n(40001~40006)\nModbus TCP :5020\n气压 640kPa / 温度",
        "#F0FDF4",
        "#059669",
        8.8,
        rad=0.16,
        lw=1.8,
    )
    box(
        ax,
        4.35,
        3.65,
        2.7,
        1.75,
        "工业边缘网关\n(TB IoT Gateway)\nModbus 轮询(2s)\n量纲解码与协议转换",
        "#FEF3C7",
        C_AMBER,
        9.0,
        bold=False,
        rad=0.16,
        lw=1.8,
    )

    # ── 右上：ThingsBoard 核心平台 ──
    box(ax, 8.2, 4.45, 5.1, 4.25, "", "#EFF6FF", C_BLUE, rad=0.18, lw=2.0)
    ax.text(
        10.75,
        8.38,
        "ThingsBoard 3.6.3 平台底座（MQTT :1883 / HTTP :8080）",
        ha="center",
        fontsize=9.2,
        color=C_BLUE,
        fontweight="bold",
    )
    box(
        ax,
        8.5,
        6.85,
        2.15,
        1.15,
        "设备管理与物模型\n属性 / 事件 / 服务",
        "white",
        C_BLUE,
        9.0,
    )
    box(
        ax,
        10.85,
        6.85,
        2.15,
        1.15,
        "规则引擎 Rule Chain\n超温防抖 60s 告警",
        "white",
        C_BLUE,
        9.0,
    )
    box(
        ax,
        8.5,
        5.25,
        2.15,
        1.15,
        "车间数字孪生大屏\n实时曲线与告警榜",
        "white",
        C_BLUE,
        9.0,
    )
    box(
        ax,
        10.85,
        5.25,
        2.15,
        1.15,
        "RPC 云端反控\n二次确认安全联锁",
        "white",
        C_BLUE,
        9.0,
    )
    ax.text(
        10.75,
        4.72,
        "8GB 机房保护：JAVA_OPTS=-Xms512m -Xmx1024m",
        ha="center",
        fontsize=8.4,
        color="#1D4ED8",
    )

    # ── 右下：数据与 AI 子系统 ──
    box(ax, 8.2, 1.35, 5.1, 2.35, "", "#FDF2F8", C_PURPLE, rad=0.18, lw=1.8)
    ax.text(
        10.75,
        3.38,
        "数据存储与 AI 预测性维护子系统",
        ha="center",
        fontsize=10.2,
        color=C_PURPLE,
        fontweight="bold",
    )
    box(
        ax,
        8.5,
        1.65,
        2.15,
        1.35,
        "TDengine 3.3.2\n超级表 cnc_telemetry\n与 workshop_aux",
        "white",
        C_PURPLE,
        8.8,
    )
    box(
        ax,
        10.85,
        1.65,
        2.15,
        1.35,
        "Python 时序分析链\n清洗→健康度评分\n→孤立森林异常预警",
        "white",
        C_PURPLE,
        8.8,
    )

    # ── 左下：容器内工单闭环服务 ──
    box(
        ax,
        1.4,
        1.35,
        5.55,
        1.75,
        "workshop-app 轻量工单闭环服务（:18080）\nPOST /api/workorders（alarm_id 幂等建单）\nCREATED → DISPATCHED → IN_PROGRESS → CLOSED",
        "#FFFBEB",
        C_AMBER,
        8.4,
        rad=0.16,
        lw=1.8,
    )

    # ── 拓扑连线（严格双路并行，CNC 不经过 PLC！） ──
    # 路1：CNC 直连 ThingsBoard（上行遥测 + 下行 RPC）
    arrow(ax, 3.35, 7.65, 8.15, 7.65, "#047857", 2.4)
    ax.text(
        5.75,
        7.88,
        'MQTT :1883 直连上行  {"ts": ms, "values": {...}}',
        ha="center",
        fontsize=8.8,
        color="#047857",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.2", fc="#ECFDF5", ec="none"),
    )
    arrow(ax, 8.15, 6.85, 3.35, 6.85, C_BLUE, 2.0)
    ax.text(
        5.75,
        6.50,
        "RPC 指令下行（远程停机 / 倍率调节）",
        ha="center",
        fontsize=8.5,
        color=C_BLUE,
        fontweight="bold",
    )

    # 路2：PLC → 工业网关 → ThingsBoard
    arrow(ax, 3.05, 4.52, 4.30, 4.52, "#059669", 2.2)
    ax.text(
        3.68,
        4.82,
        "Modbus\n:5020",
        ha="center",
        fontsize=8.2,
        color="#047857",
        fontweight="bold",
    )
    arrow(ax, 7.10, 4.52, 8.15, 5.20, C_AMBER, 2.2)
    ax.text(
        7.52,
        5.20,
        "MQTT\n:1883",
        ha="center",
        fontsize=8.2,
        color="#B45309",
        fontweight="bold",
    )

    # 平台 → TDengine 桥接
    arrow(ax, 10.75, 4.40, 10.75, 3.76, C_PURPLE, 2.2)
    ax.text(
        11.95,
        4.08,
        "Bridge 轮询 + Checkpoint",
        ha="center",
        fontsize=8.3,
        color=C_PURPLE,
        fontweight="bold",
    )

    # 规则引擎 → workshop-app 工单服务
    arrow(ax, 8.45, 4.40, 7.02, 2.30, "#D97706", 2.2)
    ax.text(
        7.35,
        3.25,
        "容器内 REST 回调\nworkshop-app:18080",
        ha="center",
        fontsize=7.8,
        color="#92400E",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#FDE68A", lw=0.8),
    )

    ax.text(
        6.8,
        0.55,
        "双路解耦规范：CNC 主设备走 MQTT 直连平台，车间公共辅控点走 PLC(Modbus) → 工业网关 → 平台；严禁将 CNC 串联经由 PLC 上云。",
        ha="center",
        fontsize=9.4,
        color="#334155",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", fc="#F1F5F9", ec="#CBD5E1"),
    )
    save(fig, "p04-project-arch.png")


# ============ p05 MQTT 发布订阅 ============
def p05():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.text(
        6.0,
        6.55,
        "MQTT 发布/订阅：设备不直接对话，一切经 Broker 中转",
        ha="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    box(ax, 0.5, 4.6, 2.6, 1.1, "CNC-01\n(publisher)", "#ECFDF5", C_GREEN, 10)
    box(ax, 0.5, 2.9, 2.6, 1.1, "CNC-02\n(publisher)", "#ECFDF5", C_GREEN, 10)
    box(ax, 0.5, 1.2, 2.6, 1.1, "CNC-03\n(publisher)", "#ECFDF5", C_GREEN, 10)
    box(
        ax,
        4.4,
        2.6,
        3.0,
        2.4,
        "MQTT Broker\nThingsBoard\n\nport 1883",
        "#EFF6FF",
        C_BLUE,
        11,
        bold=True,
    )
    box(ax, 8.6, 4.0, 3.0, 1.3, "规则引擎\n(subscriber)", "#FDF2F8", C_PURPLE, 10)
    box(ax, 8.6, 1.9, 3.0, 1.3, "仪表盘/存储\n(subscriber)", "#FDF2F8", C_PURPLE, 10)
    for y in [5.15, 3.45, 1.75]:
        arrow(ax, 3.15, y, 4.35, 3.9 if y > 3.4 else 3.5, C_GREEN, 1.8, rad=0.12)
    arrow(ax, 7.45, 4.3, 8.55, 4.55, C_BLUE, 1.8)
    arrow(ax, 7.45, 3.4, 8.55, 2.7, C_BLUE, 1.8)
    ax.text(3.0, 5.7, "PUBLISH\nv1/devices/me/telemetry", fontsize=9, color="#047857")
    ax.text(
        5.15,
        5.35,
        "主题 Topic = 信道的“地址”\n载荷 Payload = JSON 遥测",
        fontsize=9.5,
        color=C_BLUE,
    )
    ax.text(
        6.0,
        0.5,
        "身份认证：Access Token 即 MQTT 用户名（密码留空）—— 设备的“身份证+钥匙”二合一",
        ha="center",
        fontsize=10.5,
        color="#92400E",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.4", fc="#FEF3C7", ec=C_AMBER),
    )
    save(fig, "p05-mqtt.png")


# ============ p06 物模型三要素 ============
def p06():
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    ax.text(
        6.0,
        7.15,
        "物模型：给物理机床办一张“数字身份证”",
        ha="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    box(
        ax,
        0.4,
        3.6,
        3.5,
        2.7,
        "属性 Property\n\n平台持续可读\n\n转速/振动/温度\n电流/倍率/状态",
        "#EFF6FF",
        C_BLUE,
        10.5,
        bold=False,
    )
    box(
        ax,
        4.25,
        3.6,
        3.5,
        2.7,
        "事件 Event\n\n设备主动报信\n\n主轴过温/振动异常\n换刀/急停",
        "#ECFDF5",
        C_GREEN,
        10.5,
    )
    box(
        ax,
        8.1,
        3.6,
        3.5,
        2.7,
        "服务 Service\n\n平台可下发的动作\n\n远程停机/倍率设定\n刀具寿命查询",
        "#FDF2F8",
        C_RED,
        10.5,
    )
    box(
        ax,
        3.0,
        0.5,
        6.0,
        1.5,
        "CNC-02 数控车床（数字孪生体）",
        "#F8FAFC",
        "#334155",
        13,
        bold=True,
    )
    for x in [2.15, 6.0, 9.85]:
        arrow(
            ax,
            x,
            3.5,
            x if 4 < x < 8 else (4.75 if x < 4 else 7.25),
            2.05,
            "#94A3B8",
            1.8,
        )
    ax.text(
        6.0,
        2.3,
        "属性=体检指标   事件=呼救声   服务=遥控器",
        ha="center",
        fontsize=10.5,
        color=C_GRAY,
    )
    ax.text(
        6.0,
        0.05,
        "设计规范：标识符小写下划线 · 量程阈值要有出处 · 静态台账不进时序库 · 服务必须带权限约束",
        ha="center",
        fontsize=10,
        color=C_PURPLE,
        fontweight="bold",
    )
    save(fig, "p06-thingsmodel.png")


# ============ p07 规则链 ============
def p07():
    fig, ax = plt.subplots(figsize=(11.5, 5.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.text(
        6.5,
        6.15,
        "规则链：轴承超温告警→工单闭环（第 7 / 13 周交付）",
        ha="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    nodes = [
        ("遥测上报\nPost Telemetry", C_BLUE),
        ("量程过滤\n30~90℃", C_GREEN),
        ("持续判别\n≥70℃×60s", C_AMBER),
        ("创建告警\nCRITICAL", C_RED),
        ("通知班组\n邮件/消息", C_PURPLE),
        ("REST 建单\n工单系统", "#0891B2"),
    ]
    w, gap = 1.75, 0.28
    for i, (t, c) in enumerate(nodes):
        x = 0.35 + i * (w + gap)
        box(ax, x, 3.3, w, 1.5, t, "white", c, 9.8, bold=True, lw=2.0)
        if i < 5:
            arrow(ax, x + w + 0.02, 4.05, x + w + gap - 0.02, 4.05, "#94A3B8", 2.0)
    box(
        ax,
        1.3,
        0.75,
        10.4,
        1.5,
        "触发：温度达到 70 ℃ 并持续至少 60 秒。清除：温度低于 65 ℃ 并持续至少 300 秒。\n按首末有效样本时间差计时，量程外读数或采样间断时重新计时。",
        "#FEF9C3",
        C_AMBER,
        10.5,
        bold=True,
    )
    arrow(ax, 5.28, 3.2, 5.28, 2.36, C_GRAY, 1.6)
    save(fig, "p07-rulechain.png")


# ============ p08 Modbus 网关拓扑 ============
def p08():
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(
        6.0,
        5.55,
        "南向接入第二链路：PLC 寄存器 → 网关 → 平台（第 4 周）",
        ha="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    box(
        ax,
        0.4,
        2.2,
        2.7,
        1.8,
        "PLC（实训台/模拟器）\n保持寄存器 4x\n40001~40006",
        "#ECFDF5",
        C_GREEN,
        9.5,
    )
    box(
        ax,
        3.9,
        2.2,
        2.7,
        1.8,
        "工业网关\n（TB IoT Gateway）\nModbus connector\n轮询周期 2s",
        "#FEF3C7",
        C_AMBER,
        9.5,
    )
    box(
        ax,
        7.4,
        2.2,
        4.2,
        1.8,
        "ThingsBoard 平台\n网关设备（Gateway）\n子设备自动注册\n遥测入物模型",
        "#EFF6FF",
        C_BLUE,
        9.5,
    )
    arrow(ax, 3.15, 3.1, 3.85, 3.1, "#047857", 2.2)
    arrow(ax, 6.65, 3.1, 7.35, 3.1, C_AMBER, 2.2)
    ax.text(3.5, 3.45, "Modbus TCP\n:5020", ha="center", fontsize=8.5, color="#047857")
    ax.text(7.0, 3.45, "MQTT\n:1883", ha="center", fontsize=8.5, color="#92400E")
    ax.text(
        6.0,
        1.35,
        "点位核对三步：读寄存器 → 对点位表 → 查平台最新遥测，三处一致才算“采准”",
        ha="center",
        fontsize=10.5,
        color="#0F172A",
        fontweight="bold",
    )
    ax.text(
        6.0,
        0.5,
        "认证链：网关设备用 Token 连平台；PLC 侧 IP+端口+从站号=工业现场“门牌号”",
        ha="center",
        fontsize=9.5,
        color=C_GRAY,
    )
    save(fig, "p08-modbus.png")


# ============ p09 大屏线框 ============
def p09():
    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.text(
        6.0,
        6.25,
        "车间监控大屏布局线框（第 12 周实训 12 交底图）",
        ha="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    layout = [
        (
            0.4,
            3.3,
            3.4,
            2.6,
            "① 车间设备拓扑图\n3 台机床 + 运行状态着色\n绿=运行 红=告警 灰=停机",
            "#EFF6FF",
            C_BLUE,
        ),
        (
            4.0,
            3.3,
            4.0,
            2.6,
            "② 实时遥测曲线\n振动/温度 双轴时序\n阈值线 2.8 / 70 叠加",
            "#ECFDF5",
            C_GREEN,
        ),
        (
            8.2,
            3.3,
            3.4,
            2.6,
            "③ 告警中心\nActive 告警卡片\n级别/设备/持续时间",
            "#FEF2F2",
            C_RED,
        ),
        (
            0.4,
            0.4,
            3.4,
            2.6,
            "④ 设备健康榜\nCNC-02 35.1 分垫底\n点击钻取明细",
            "#FDF2F8",
            C_PURPLE,
        ),
        (
            4.0,
            0.4,
            4.0,
            2.6,
            "⑤ 健康度趋势\n7 天滚动曲线\n85/70 参考线",
            "#FFFBEB",
            C_AMBER,
        ),
        (
            8.2,
            0.4,
            3.4,
            2.6,
            "⑥ 待办工单\n班组/超时标红\n闭环率统计",
            "#F0F9FF",
            "#0891B2",
        ),
    ]
    for x, y, w, h, t, fc, ec in layout:
        box(ax, x, y, w, h, t, fc, ec, 9.5, bold=False, lw=1.8, rad=0.1)
    ax.text(
        6.0,
        0.05,
        "设计三问：值班员 3 秒能看出哪台有事吗？告警能一键变工单吗？手机上能看吗？",
        ha="center",
        fontsize=10.5,
        color=C_GRAY,
        style="italic",
    )
    save(fig, "p09-dashboard-wireframe.png")


# ============ p10 考核构成 ============
def p10():
    fig, axes = plt.subplots(
        1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1, 1.4]}
    )
    ax = axes[0]
    ax.pie(
        [50, 50],
        labels=["过程评价 50%", "结果评价 50%"],
        colors=[C_BLUE, C_AMBER],
        autopct="%d%%",
        startangle=90,
        counterclock=False,
        wedgeprops=dict(edgecolor="white", lw=2),
        textprops=dict(fontsize=11),
    )
    ax.set_title("两大板块", fontsize=12, fontweight="bold")
    ax = axes[1]
    items = [
        ("考勤与规范", 10),
        ("任务单与日志", 30),
        ("随堂测评", 10),
        ("期末机试", 35),
        ("交付报告答辩", 15),
    ]
    colors = [C_GREEN, C_BLUE, "#0891B2", C_AMBER, C_RED]
    ys = np.arange(len(items))[::-1]
    ax.barh(ys, [x[1] for x in items], color=colors, height=0.6, alpha=0.9)
    for y, (n, v) in zip(ys, items):
        ax.text(v + 0.6, y, f"{v}%", va="center", fontsize=11, fontweight="bold")
    ax.set_yticks(ys)
    ax.set_yticklabels([x[0] for x in items], fontsize=10.5)
    ax.set_xlim(0, 42)
    ax.set_xlabel("权重 %", fontsize=10.5)
    ax.set_title("五项明细（总分 100）", fontsize=12, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "p10-assessment.png")


# ============ p11 Docker 部署拓扑 ============
def p11():
    fig, ax = plt.subplots(figsize=(10.5, 5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.text(
        6.0,
        5.95,
        "第 2 周任务：拉起容器并核验登录、存储与读写",
        ha="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    box(
        ax,
        0.4,
        2.6,
        2.4,
        1.8,
        "学生机\nDocker Desktop\n16GB 内存",
        "#F8FAFC",
        "#334155",
        10,
    )
    box(
        ax,
        3.6,
        3.6,
        3.6,
        1.6,
        "容器① ThingsBoard\ntb-postgres:3.6.3\nWeb:8080 / MQTT:1883",
        "#EFF6FF",
        C_BLUE,
        9.5,
    )
    box(
        ax,
        3.6,
        1.3,
        3.6,
        1.6,
        "容器② TDengine\ntdengine:3.3.2.0\nREST:6041",
        "#FDF2F8",
        C_PURPLE,
        9.5,
    )
    box(
        ax,
        8.2,
        2.6,
        3.4,
        1.8,
        "浏览器访问\nhttp://localhost:8080\ntenant@thingsboard.org\n/ tenant",
        "#FFFBEB",
        C_AMBER,
        9.5,
    )
    arrow(ax, 2.85, 3.9, 3.55, 4.2, "#334155", 1.8)
    arrow(ax, 2.85, 3.0, 3.55, 2.3, "#334155", 1.8)
    arrow(ax, 7.25, 4.4, 8.15, 3.9, C_BLUE, 1.8)
    ax.text(
        9.9,
        1.9,
        "TDengine 由 SQL/REST 客户端另行核验",
        ha="center",
        fontsize=8.8,
        color="#92400E",
    )
    ax.text(
        6.0,
        0.5,
        "命名卷保留时容器可重建；删卷或主机损坏仍须从备份恢复",
        ha="center",
        fontsize=10.5,
        color="#065F46",
        fontweight="bold",
    )
    save(fig, "p11-docker-topo.png")


# ============ p12 项目三流数据图 ============
def p12():
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.text(
        6.0,
        6.55,
        "贯穿项目的三条数据流（期末按此验收）",
        ha="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    rows = [
        (
            "实时流",
            "模拟器/网关 → MQTT → 规则链 → 告警+入库",
            "核对刷新时延\n与超温告警",
            C_GREEN,
            4.7,
        ),
        (
            "分析流",
            "时序库 → 清洗聚合 → 健康度 → 孤立森林预警",
            "精确率 97%\n召回率 10.2%",
            C_PURPLE,
            2.9,
        ),
        (
            "业务流",
            "告警 → REST → 检修工单 → 班组闭环 → 评价",
            "建单 < 1 分钟\n闭环率 100%",
            C_AMBER,
            1.1,
        ),
    ]
    for name, chain, kpi, c, y in rows:
        box(ax, 0.4, y, 1.7, 1.4, name, c, c, 12, tc="white", bold=True)
        box(ax, 2.4, y, 6.6, 1.4, chain, "white", c, 10.5)
        box(
            ax,
            9.3,
            y,
            2.4,
            1.4,
            ("教学基准\n" if name == "分析流" else "验收目标\n") + kpi,
            "#F8FAFC",
            "#94A3B8",
            8.8,
        )
    ax.text(
        6.0,
        0.35,
        "三条流全部贯通 = 项目交付 = 课程达标",
        ha="center",
        fontsize=11.5,
        color="#0F172A",
        fontweight="bold",
    )
    save(fig, "p12-dataflow.png")


if __name__ == "__main__":
    base = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "01-贯穿项目工程-数控机加车间预测性维护",
        "analysis",
        "output",
    )
    p01()
    p02()
    p03()
    p04()
    p05()
    p06()
    p07()
    p08()
    p09()
    p10()
    p11()
    p12()
    # 复用真跑数据图
    for src, dst in [
        ("fig-02-health.png", "p13-health-real.png"),
        ("fig-03-iforest.png", "p14-iforest-real.png"),
        ("fig-01-cleaning.png", "p15-cleaning-real.png"),
    ]:
        shutil.copy(os.path.join(base, src), os.path.join(OUT, dst))
        print("copied:", dst)
    print("PPT 素材图全部完成")
