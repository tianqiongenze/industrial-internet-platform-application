# -*- coding: utf-8 -*-
"""W08 · 5学时 · 对映PPT《工业时序数据库应用》｜对映notebook W08_教师版.ipynb（06-Jupyter实训 同名课次）
实训8：时序 SQL 工坊 —— DDL 校验 + SQLite 教学代理三查询"""
import os
import re
import sqlite3
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护"))
DATA = os.path.join(ROOT, "analysis", "output", "cleaned_5min.csv")

# %% [markdown]
# ## 任务背景
# 校验 tdengine_init.sql 的"列 ↔ 物模型属性"映射，再用 SQLite 教学代理
# 教学代理展示查询思路；输入已是 5 分钟均值，不能替代原生遥测查询验收。

# %%
sql_path = os.path.join(ROOT, "sql", "tdengine_init.sql")
ddl = open(sql_path, encoding="utf-8").read()
m = re.search(r"CREATE STABLE IF NOT EXISTS cnc_telemetry \((.*?)\)\s*TAGS", ddl, re.S)
#@ANS 用正则从 DDL 提取超级表列名
cols = re.findall(r"^\s*(\w+)\s", m.group(1), re.M) if m else []
#@END
print("=== ① DDL 校验：超级表列 ===")
print("列清单：", [c for c in cols if c != "ts"])
expect = {"spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"}
print("与物模型属性对应：", "PASS" if expect <= set(cols) else "FAIL")

# %%
print("\n=== ② SQLite 教学代理：建表导入（5min 聚合数据） ===")
df = pd.read_csv(DATA, parse_dates=["ts"])
df = df[df["vib_mean"] > 0].copy()
df.insert(0, "device", "CNC-02")     # cleaned_5min 为单设备表，补设备标签列
conn = sqlite3.connect(":memory:")
df.to_sql("cnc_telemetry", conn, index=False, if_exists="replace")
print(f"导入 {len(df)} 行（device/vib_mean/temp_mean/ts）")

# %%
print("\n=== ③ 查询一：每 30 分钟振动降采样均值（对照 TDengine INTERVAL(30m)） ===")
q1 = """SELECT strftime('%Y-%m-%d %H:%M', ts, 'start of day') d,
       (strftime('%H', ts)*2 + strftime('%M', ts)/30) halfhour,
       AVG(vib_mean) vib_mean
       FROM cnc_telemetry WHERE device='CNC-02' GROUP BY d, halfhour ORDER BY d, halfhour LIMIT 6"""
r1 = pd.read_sql(q1, conn)
print(r1.round(3).to_string(index=False))

# %%
print("\n=== ④ 查询二：正常期与退化期均值对照（非每小时聚合） ===")
q2 = """SELECT CASE WHEN ts < '2026-11-06' THEN '正常期' ELSE '退化期' END phase,
       AVG(vib_mean) vib, AVG(temp_mean) temp, COUNT(*) n
       FROM cnc_telemetry WHERE device='CNC-02' AND vib_mean>0 GROUP BY phase"""
r2 = pd.read_sql(q2, conn)
print(r2.round(3).to_string(index=False))
print("\n=== ⑤ 查询三：5 分钟均值筛查（非瞬时告警判定，案例线 2.8） ===")
q3 = "SELECT ts, vib_mean FROM cnc_telemetry WHERE vib_mean > 2.8 ORDER BY ts DESC LIMIT 5"
r3 = pd.read_sql(q3, conn)
print(r3.round(3).to_string(index=False) if not r3.empty else "（5min 均值未过 2.8，瞬时值筛查见第 7 周告警）")
conn.close()
