# -*- coding: utf-8 -*-
# W01 平台调研数据比对 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# -*- coding: utf-8 -*-
"""实训1：平台调研数据比对 —— 用数据方法完成工业互联网平台选型"""

import os
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei",
    "Noto Sans CJK SC",
    "PingFang SC",
    "SimHei",
    "Arial Unicode MS",
]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots")
os.makedirs(OUT, exist_ok=True)

# %% [markdown]
# ## 任务背景
# 启明智造需要选择工业互联网平台技术路线。作为平台实施工程师，
# 你要完成主流平台三维评分（功能 / 成本 / 开放性），用数据支撑选型决策。
# 验收标准：① 评分表合理（权重和为 1）② 排序结论明确 ③ 对比图已保存。

# %%
# 三家候选平台的课堂示例评分（1~5 分制，不是厂商实测或采购结论）
raw = pd.DataFrame(
    {
        "平台": ["ThingsBoard 社区版", "华为云 IoT", "某商业教学套件"],
        "功能评分": [4.5, 4.8, 3.5],
        "成本评分": [5.0, 3.0, 2.0],  # 越高越便宜
        "开放性评分": [5.0, 3.5, 2.5],
    }
)
print("=== 课堂示例评分（5 分制） ===")
print(raw.to_string(index=False))

# %%
# @ANS 设定三维评分权重（功能/成本/开放性），并断言权重和为 1
W = PARAMS["weights"]
assert abs(sum(W.values()) - 1) < 1e-9, "权重和必须为 1"
# @END
# @ANS 按权重加权合成综合得分（向量化：评分矩阵 × 权重 Series 后按行求和，保留两位小数）
raw["综合得分"] = (raw[list(W)].astype(float) * pd.Series(W)).sum(axis=1).round(2)
# @END
rank = raw.sort_values("综合得分", ascending=False).reset_index(drop=True)
print("\n=== 加权评分排序 ===")
print(rank[["平台", "综合得分"]].to_string(index=False))
winner = rank.iloc[0]
runner_up = rank.iloc[1]
print(f"推荐（课堂示例）：{winner['平台']}，{winner['综合得分']:.2f} 分，领先第二名 {winner['综合得分'] - runner_up['综合得分']:.2f} 分")
print("选型边界：示例评分非厂商实测；实际选型须复核报价、许可、数据主权和现场兼容性。")

# %%
# 三维对比条形图
fig, ax = plt.subplots(figsize=(8.6, 4.2))
x = range(len(raw))
w = 0.24
for i, col in enumerate(["功能评分", "成本评分", "开放性评分"]):
    ax.bar([xi + (i - 1) * w for xi in x], raw[col], w, label=col)
ax.set_xticks(list(x))
ax.set_xticklabels(raw["平台"], fontsize=10)
ax.set_ylim(0, 5.5)
ax.set_ylabel("得分（5 分制）")
ax.set_title("工业互联网平台选型三维对比", fontsize=12.5, fontweight="bold")
fig.text(0.5, 0.01, "课堂示例评分｜非厂商实测或采购结论", ha="center", fontsize=9, color="#475569")
ax.legend(fontsize=9)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(os.path.join(OUT, "w01_platform_rank.png"), dpi=140)
print("\n[图已保存] w01_platform_rank.png")

# %% [markdown]
# ## 自检与结论
# - 结论模板：推荐 ______，理由是 ______（用上表的数字说话）
# - 思考：如果甲方最在乎"数据自主可控"，权重该怎么改？
