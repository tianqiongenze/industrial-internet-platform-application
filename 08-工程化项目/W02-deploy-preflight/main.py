# -*- coding: utf-8 -*-
# W02 平台部署预检 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 参数由 config.json 驱动。

# -*- coding: utf-8 -*-
"""实训2：平台部署预检 —— compose 静态检查 + 磁盘/端口自检"""

import os
import socket
import shutil
import subprocess
import yaml
import json

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(
    os.path.join(HERE, "..", "..", "01-贯穿项目工程-数控机加车间预测性维护")
)

# %% [markdown]
# ## 任务背景
# 平台部署前先完成预检，并记录不能由静态检查证明的现场条件。
# 先完成三项预检：compose 文件合法性、磁盘容量、端口占用。
# 验收标准：三项检查全部输出 PASS（或给出明确整改建议）。

# %%
compose_path = os.path.join(ROOT, "docker-compose.yml")
print("=== ① docker-compose.yml 静态校验 ===")
results = []
try:
    with open(compose_path, encoding="utf-8") as f:
        # @ANS 用 yaml.safe_load 解析 compose 配置
        cfg = yaml.safe_load(f)
    # @END
    if not isinstance(cfg, dict) or not isinstance(cfg.get("services"), dict):
        raise ValueError("compose 缺少 services 映射")
    svcs = cfg["services"]
    must = set(PARAMS["services"])
    ok1 = must <= set(svcs)
    print(
        f"服务定义：{sorted(svcs)} -> {'PASS' if ok1 else 'FAIL（缺少 ' + str(must - set(svcs)) + '）'}"
    )
    results.append(("compose 服务定义", ok1))
    tb_ports = {
        str(p).rsplit(":", 2)[-2] if ":" in str(p) else str(p)
        for p in svcs.get("thingsboard", {}).get("ports", [])
    }
    ok2 = set(PARAMS["tb_ports"]) <= tb_ports
    print(
        f"ThingsBoard 端口映射（8080/1883）：{sorted(tb_ports)} -> {'PASS' if ok2 else 'FAIL'}"
    )
    results.append(("端口映射", ok2))
    declared = cfg.get("volumes", {})
    tb_vols = svcs.get("thingsboard", {}).get("volumes", [])
    td_vols = svcs.get("tdengine", {}).get("volumes", [])
    ok3 = isinstance(declared, dict) and all(
        (name in declared and any(str(v).startswith(name + ":") for v in mounts))
        for name, mounts in (("thingsboard-data", tb_vols), ("tdengine-data", td_vols))
    )
    print(
        f"双服务数据卷声明与挂载：{'PASS' if ok3 else 'FAIL（核对 thingsboard-data / tdengine-data）'}"
    )
    results.append(("双服务数据卷", ok3))
    compose_cli = shutil.which("docker-compose")
    if compose_cli:
        check = subprocess.run(
            [compose_cli, "-f", compose_path, "config", "-q"],
            capture_output=True,
            text=True,
            timeout=20,
        )
        print(
            f"Compose 原生配置校验：{'PASS' if check.returncode == 0 else 'FAIL（' + check.stderr.strip()[:160] + '）'}"
        )
        results.append(("Compose 原生配置", check.returncode == 0))
    else:
        print("Compose 原生配置校验：待验（本机无 docker-compose 命令）")
        results.append(("Compose 原生配置", None))
except Exception as e:
    print("compose 解析失败：", e)
    results.append(("compose 解析", False))

# %%
print("\n=== ② 磁盘容量预检（要求 ≥ 20GB 空闲） ===")
# @ANS 用 shutil.disk_usage 统计根分区空闲容量
free_gb = shutil.disk_usage(ROOT).free / 1024**3
# @END
disk_ok = free_gb >= PARAMS["min_free_gb"]
print(
    f"工程目录所在文件系统空闲：{free_gb:.1f} GB -> {'PASS' if disk_ok else 'FAIL（请清理磁盘或改用降配方案）'}；Docker数据卷实际所在磁盘须另核"
)
results.append(("磁盘容量", disk_ok))

# %%
print("\n=== ③ 端口占用预检（8080/1883/6041 应可用） ===")
for port in PARAMS["ports"]:
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port))
        verdict = "PASS（可绑定）"
        ok = True
    except OSError:
        verdict = "WARN（已被占用：若为本方案容器则正常，否则需改映射）"
        ok = None
    finally:
        s.close()
    print(f"port {port}: {verdict}")
    results.append((f"端口 {port}", ok))

# %%
print("\n=== 预检汇总 ===")
hard = [name for name, ok in results if ok is False]
uncertain = [name for name, ok in results if ok is None]
print("硬性 FAIL 项：", hard or "无")
print("待人工核对项：", uncertain or "无")
print(
    "结论：",
    "FAIL（先整改）"
    if hard
    else "REVIEW（先核对待验项与Docker数据卷磁盘，再决定部署）"
    if uncertain
    else "静态预检PASS（仍须核对Docker数据卷磁盘及部署后健康状态）",
)
if hard:
    raise SystemExit(2)
if uncertain:
    raise SystemExit(3)
