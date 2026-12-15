# -*- coding: utf-8 -*-
# W11 孤立森林检测 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# -*- coding: utf-8 -*-
"""实训11：孤立森林检测 —— 手写 iForest 核心 + 对照 3σ"""

import argparse
import os
import numpy as np
from numpy.typing import NDArray
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--config", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"))
cfg_path = os.path.abspath(parser.parse_args().config)
with open(cfg_path, encoding="utf-8") as _cfg_f:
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
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(
    HERE, "..", "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output"
)
os.makedirs(os.path.join(os.path.dirname(cfg_path), "_shots"), exist_ok=True)
G = 0.5772156649


def c_factor(n: int) -> float:
    if n <= 1:
        return 0.0
    if n == 2:
        return 1.0
    return float(2.0 * (np.log(n - 1) + G) - 2.0 * (n - 1) / n)


# %% [markdown]
# ## 任务背景
# 手写孤立森林三件套：建树（随机特征+随机切点）、路径长度、森林评分。
# 口诀：离群点「又少又怪，随便切几刀就孤立」→ 路径短 → 分数高。


# %%
class INode:
    __slots__ = ("f", "p", "l", "r", "size")

    def __init__(self, size: int) -> None:
        self.size = size
        self.f: int | None = None
        self.p: float | None = None
        self.l: INode | None = None
        self.r: INode | None = None


def build(X: NDArray[np.float64], h: int) -> INode:
    n = INode(len(X))
    if len(X) <= 1 or h <= 0:
        return n
    f = np.random.randint(X.shape[1])
    lo, hi = X[:, f].min(), X[:, f].max()
    if lo == hi:
        return n
    p = np.random.uniform(lo, hi)
    n.f, n.p = f, p
    m = X[:, f] < p
    n.l = build(X[m], h - 1)
    n.r = build(X[~m], h - 1)
    return n


def path_len(x: NDArray[np.float64], node: INode, d: int = 0) -> float:
    while node.f is not None:
        if node.l is None or node.r is None or node.p is None:
            raise ValueError("内部节点缺少分支或切分点")
        node, d = (node.l if x[node.f] < node.p else node.r), d + 1
    return d + c_factor(node.size)


# %%
np.random.seed(PARAMS["seed"])
agg = pd.read_csv(os.path.join(DATA, "cleaned_5min.csv"), parse_dates=["ts"])
run = agg[(agg["vib_mean"] > 1.0) & agg["temp_mean"].between(35, 90)].copy()
X = run[["vib_mean", "temp_mean"]].values
rng = np.random.default_rng(PARAMS["seed"])
trees = [
    build(X[rng.choice(len(X), PARAMS["sample"], replace=False)], 8)
    for _ in range(PARAMS["n_trees"])
]
E = np.array([np.mean([path_len(x, tr) for tr in trees]) for x in X])
# @ANS 计算异常分数 s=2^(-E[h]/c(n))，越接近 1 越异常
print(f"实际树数 {len(trees)}，种子 {PARAMS['seed']}")
score = 2 ** (-E / c_factor(PARAMS["sample"]))
# @END
th = np.quantile(score, PARAMS["quantile"])
anom = score > th
truth = (run["ts"] >= "2026-11-06 12:00").to_numpy(dtype=bool)
precision = (anom & truth).sum() / max(anom.sum(), 1)
mu, sd = X[:, 0].mean(), X[:, 0].std()
anom3 = X[:, 0] > mu + 3 * sd

# %%
print(
    f"稳态样本：{len(X)}｜孤立森林检出 {anom.sum()} 点，精确率 {precision:.0%}（基准 33 点 / 97%）"
)
precision3 = (anom3 & truth).sum() / max(anom3.sum(), 1)
recall = (anom & truth).sum() / max(truth.sum(), 1)
recall3 = (anom3 & truth).sum() / max(truth.sum(), 1)
print(f"同一教学真值窗口：iForest 精确率 {precision:.1%}、召回率 {recall:.1%}；"
      f"3σ 检出 {anom3.sum()} 点，精确率 {precision3:.1%}、召回率 {recall3:.1%}")
print("两法阈值与输入维度不同；此对照说明本教学数据上的取舍，不证明普遍优越。")

# %%
fig, ax = plt.subplots(figsize=(8.6, 4.6))
ax.scatter(X[~anom, 0], X[~anom, 1], s=8, c="#CBD5E1", label="正常")
ax.scatter(X[anom, 0], X[anom, 1], s=16, c="#EF4444", label="孤立森林·异常")
ax.axvline(2.8, color="#F59E0B", ls="--", lw=1.2, label="固定阈值 2.8")
ax.set_xlabel("5min 振动均值 (mm/s)")
ax.set_ylabel("5min 温度均值 (℃)")
ax.set_title(
    f"特征空间检测结果（精确率 {precision:.0%}）", fontsize=12, fontweight="bold"
)
ax.legend(fontsize=9)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(os.path.dirname(cfg_path), "_shots", "w11_iforest.png"), dpi=140)
print("[图已保存] w11_iforest.png")
