# -*- coding: utf-8 -*-
"""
实训 11-1：无监督异常检测——孤立森林原理实现与预警（贯穿项目·AI 子系统）
======================================================================
对应课程：第 11 周「工业设备异常检测实战（AI 赋能）」
特色：为让学生看清原理，本脚本用纯 NumPy 手写 Isolation Forest 核心算法
      （教学版），并与统计 3σ 法对比；实训机上可再用 sklearn 一行对照。
输入：output/cleaned_5min.csv（第 9 周产出）
输出：图 fig-03-iforest.png + 异常明细 output/anomalies.csv

孤立森林核心思想（讲给学生的一句话）：
  "离群点又少又怪，随便切几刀就把它孤零零分出来了 → 路径短 → 异常分高"
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
EULER_GAMMA = 0.5772156649


def c_factor(n):
    """平均搜索路径长度常数 c(n) = 2H(n-1) - 2(n-1)/n"""
    if n <= 1:
        return 0.0
    if n == 2:
        return 1.0
    return 2.0 * (np.log(n - 1) + EULER_GAMMA) - 2.0 * (n - 1) / n


class INode:
    __slots__ = ("f", "p", "left", "right", "size", "is_leaf")

    def __init__(self, size):
        self.size = size
        self.is_leaf = size <= 1
        self.f = self.p = None
        self.left = self.right = None


def build_tree(X, height):
    node = INode(len(X))
    if node.is_leaf or height <= 0:
        return node
    f = np.random.randint(X.shape[1])
    lo, hi = X[:, f].min(), X[:, f].max()
    if lo == hi:
        return node
    p = np.random.uniform(lo, hi)
    mask = X[:, f] < p
    node.f, node.p = f, p
    node.left = build_tree(X[mask], height - 1)
    node.right = build_tree(X[~mask], height - 1)
    return node


def path_length(x, node, depth=0):
    while (not node.is_leaf) and (node.f is not None):   # f=None 为不可分裂节点，按叶处理
        if x[node.f] < node.p:
            node, depth = node.left, depth + 1
        else:
            node, depth = node.right, depth + 1
    return depth + c_factor(node.size)


class IsolationForest:
    """教学版孤立森林：n_trees 棵随机二叉树，子采样 sample=256"""

    def __init__(self, n_trees=100, sample=256, seed=42):
        self.t, self.s, self.seed = n_trees, sample, seed

    def fit_predict(self, X):
        rng = np.random.default_rng(self.seed)
        np.random.seed(self.seed)  # build_tree 用旧式全局 RNG，必须同步播种，否则每次跑结果漂移
        n = len(X)
        self.forest = []
        for _ in range(self.t):
            idx = rng.choice(n, min(self.s, n), replace=False)
            self.forest.append(build_tree(X[idx], int(np.ceil(np.log2(max(self.s, 2))))))
        E = np.zeros(n)
        for i in range(n):
            E[i] = np.mean([path_length(X[i], tr) for tr in self.forest])
        scores = 2 ** (-E / c_factor(self.s))
        return scores


# ================= 主流程 =================
agg = pd.read_csv(os.path.join(OUT, "cleaned_5min.csv"), parse_dates=["ts"])
# 工业清洗三连：① 量程过滤（传感器故障尖峰）② 稳态过滤（剔除开停机过渡段）
n0 = len(agg)
agg = agg[(agg["vib_mean"] > 1.0) &                          # 稳态加工样本
          agg["temp_mean"].between(35, 90)].copy()           # 剔除温度传感器故障尖峰
print(f"量程+稳态过滤：{n0} → {len(agg)}（剔除 {n0 - len(agg)} 点）")
data = agg[["vib_mean", "temp_mean"]].dropna()
X = data.values

# --- 模型 1：统计 3σ 法（只看单变量振动） ---
mu, sd = X[:, 0].mean(), X[:, 0].std()
anom_3sigma = X[:, 0] > mu + 3 * sd

# --- 模型 2：孤立森林（振动+温度双变量） ---
iso = IsolationForest(n_trees=100, sample=256, seed=42)
score = iso.fit_predict(X)
th = np.quantile(score, 0.97)      # 动态阈值：分数前 3% 判为异常
anom_iso = score > th
print(f"异常分数阈值（97 分位）：{th:.3f}")

# --- 与退化真值对齐评估（工程口径：报警可信度看精确率） ---
# 真值窗口起点 2026-11-06 12:00（周五中午）：退化注入实自周五零点起（gen_dataset.degrade_factor，
# hours=96，72h 爬坡），评估真值保守滞后 12h 起算。此标签为基准红线，禁改。
t = agg.loc[data.index, "ts"]
truth_degrade = (t >= "2026-11-06 12:00:00").values
tp_iso = (anom_iso & truth_degrade).sum()
precision = tp_iso / max(anom_iso.sum(), 1)   # 检出精确率：报警里多少是真退化
print(f"检出精确率：{precision:.0%}（检出 {anom_iso.sum()} 点，其中 {tp_iso} 点落在退化真值区间）")
recall = tp_iso / max(truth_degrade.sum(), 1)
precision_3sigma = (anom_3sigma & truth_degrade).sum() / max(anom_3sigma.sum(), 1)
recall_3sigma = (anom_3sigma & truth_degrade).sum() / max(truth_degrade.sum(), 1)

res = agg.loc[data.index, ["vib_mean", "temp_mean"]].copy()
res["ts"] = t.values
res["iso_score"] = score.round(4)
res["is_anomaly"] = anom_iso
res["truth_degrade"] = truth_degrade
res.to_csv(os.path.join(OUT, "anomalies.csv"), index=False, encoding="utf-8-sig")

# ================= 可视化 =================
fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
ax = axes[0]
ax.scatter(X[~anom_iso, 0], X[~anom_iso, 1], s=7, c="#CBD5E1", label="正常样本")
sc = ax.scatter(X[anom_iso, 0], X[anom_iso, 1], s=16, c="#EF4444", label="孤立森林·异常")
ax.axvline(2.8, color="#F59E0B", ls="--", lw=1.4, label="振动报警线 2.8")
ax.set_xlabel("5min 主轴振动均值 (mm/s)")
ax.set_ylabel("5min 轴承温度均值 (℃)")
ax.set_title("(a) 振动-温度特征空间：右上角异常簇\n（振动高+温度高 = 典型轴承劣化模式）",
             fontsize=11.5, fontweight="bold")
ax.legend(fontsize=9)
ax.grid(alpha=0.3)

ax = axes[1]
ax.plot(t, X[:, 0], color="#2563EB", lw=0.9, label="主轴振动(5min均值)")
ax.scatter(t[anom_iso & ~truth_degrade], X[anom_iso & ~truth_degrade, 0],
           s=12, c="#F59E0B", label="零星误报(正常工况波动)", zorder=5)
ax.scatter(t[anom_iso & truth_degrade], X[anom_iso & truth_degrade, 0],
           s=18, c="#EF4444", label="退化期异常（命中真值区间）", zorder=5)
ax.axhline(2.8, color="#EF4444", ls="--", lw=1.3, label="固定阈值 2.8")
ax.axvspan(pd.Timestamp("2026-11-06 12:00"), pd.Timestamp("2026-11-09"),
           color="#FEE2E2", alpha=0.45, label="退化真值区间（11-06 12:00 起）")
ax.set_xlabel("时间")
ax.set_ylabel("振动 (mm/s)")
ax.set_title(f"(b) 教学真值窗口：检出 {anom_iso.sum()} 点，精确率 {precision:.0%}，召回率 {recall:.1%}\n"
             "高精确率伴随低召回率；阈值须按漏报代价重新评估",
             fontsize=11.5, fontweight="bold")
ax.legend(fontsize=8.5, loc="upper left")
ax.grid(alpha=0.3)
fig.suptitle("CNC-02 主轴轴承早期故障：孤立森林（纯 NumPy 教学版，100 棵树×256 采样）检测结果",
             fontsize=13, fontweight="bold", y=1.02)
fig.tight_layout()
fig.autofmt_xdate(rotation=30)  # 防止日期刻度标签互相叠压
fig.savefig(os.path.join(OUT, "fig-03-iforest.png"), dpi=150, bbox_inches="tight")
print(f"同一教学真值窗口：iForest 精确率 {precision:.1%}、召回率 {recall:.1%}；"
      f"3σ 检出 {anom_3sigma.sum()} 点，精确率 {precision_3sigma:.1%}、召回率 {recall_3sigma:.1%}")
print("两法阈值与输入维度不同；此对照说明本教学数据上的取舍，不证明普遍优越。")
print("图已保存：fig-03-iforest.png；明细：anomalies.csv")
