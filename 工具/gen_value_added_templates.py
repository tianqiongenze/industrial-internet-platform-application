"""生成教学增值评价的无数据图模板；真实班级数据须另行审核后填入。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "04-考核评价/charts"
FONT_PATH = ROOT.parent / "fonts/SourceHanSansCN-Regular.otf"
if not FONT_PATH.is_file():
    raise FileNotFoundError(f"图表所需中文字体不存在：{FONT_PATH}")
font_manager.fontManager.addfont(str(FONT_PATH))
FONT = font_manager.FontProperties(fname=str(FONT_PATH))
plt.rcParams["font.family"] = FONT.get_name()
plt.rcParams["axes.unicode_minus"] = False


def make_radar() -> None:
    """六维采集矩阵，确保缩入说课页后标签仍可读。"""
    labels = [
        "OT/PLC 点位识读",
        "南向协议接入联调",
        "物模型与规则引擎",
        "TDengine 时序分析",
        "大屏与工单闭环",
        "工程规范与协作",
    ]
    fig, ax = plt.subplots(figsize=(13.64, 13.55), dpi=100, facecolor="white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.text(
        0.5,
        0.94,
        "六维能力三阶段采集模板",
        ha="center",
        fontsize=32,
        fontproperties=FONT,
        color="#142f56",
    )
    for x, label in (
        (0.23, "能力维度"),
        (0.58, "W01"),
        (0.74, "W08"),
        (0.90, "W16"),
    ):
        ax.text(
            x,
            0.86,
            label,
            ha="center",
            va="center",
            fontsize=27,
            fontproperties=FONT,
            color="#2454a6",
        )
    for i, label in enumerate(labels):
        y = 0.75 - i * 0.11
        ax.add_patch(
            FancyBboxPatch(
                (0.04, y - 0.043),
                0.92,
                0.087,
                boxstyle="round,pad=0.005",
                facecolor="#eef4fc" if i % 2 == 0 else "#ffffff",
                edgecolor="#b8cbe5",
            )
        )
        ax.text(
            0.23,
            y,
            label,
            ha="center",
            va="center",
            fontsize=26,
            fontproperties=FONT,
            color="#142f56",
        )
        for x in (0.58, 0.74, 0.90):
            ax.text(
                x,
                y,
                "待填",
                ha="center",
                va="center",
                fontsize=25,
                fontproperties=FONT,
                color="#3763a1",
            )
    fig.text(
        0.5,
        0.08,
        "无真实班级逐人评分与配对明细",
        ha="center",
        fontsize=26,
        fontproperties=FONT,
        color="#9b341d",
    )
    fig.text(
        0.5,
        0.045,
        "本图仅示采集结构，不表示已产生教学增值",
        ha="center",
        fontsize=23,
        fontproperties=FONT,
        color="#9b341d",
    )
    fig.savefig(OUT / "fig01_value_added_radar.png", dpi=100)
    plt.close(fig)


def make_progression() -> None:
    fig, ax = plt.subplots(figsize=(21.78, 9.27), dpi=100, facecolor="white")
    fig.subplots_adjust(left=0.08, right=0.96, top=0.83, bottom=0.18)
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(0, 100)
    ax.set_xticks(
        range(3),
        ["W01 诊断前测", "W08 过程核验", "W16 期末后测"],
        fontsize=42,
        fontproperties=FONT,
        color="#142f56",
    )
    ax.set_ylabel("D/C/B/A 分层比例（%）", fontsize=34, fontproperties=FONT)
    ax.tick_params(axis="y", labelsize=26)
    for label in ax.get_xticklabels():
        label.set_fontproperties(FONT)
        label.set_fontsize(42)
    ax.grid(axis="y", color="#e0e7f0")
    for i in range(3):
        ax.text(
            i,
            50,
            "待采集",
            ha="center",
            va="center",
            fontsize=38,
            fontproperties=FONT,
            color="#2454a6",
            bbox={
                "facecolor": "#eaf2ff",
                "edgecolor": "#a6c3ea",
                "boxstyle": "round,pad=0.7",
            },
        )
    fig.suptitle(
        "班级三阶段分层达标统计模板",
        y=0.94,
        fontsize=29,
        fontproperties=FONT,
        color="#142f56",
        weight="bold",
    )
    fig.text(
        0.5,
        0.06,
        "无真实班级原始成绩；及格率、优良率和优秀率均待计算",
        ha="center",
        fontsize=30,
        fontproperties=FONT,
        color="#9b341d",
    )
    fig.savefig(OUT / "fig02_pre_mid_post_progression.png", dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    make_radar()
    make_progression()
    print("Generated empty value-added chart templates")
