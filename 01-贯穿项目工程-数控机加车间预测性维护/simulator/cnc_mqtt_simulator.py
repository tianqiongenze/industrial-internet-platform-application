# -*- coding: utf-8 -*-
"""
启明智造·数控机加车间预测性维护 —— CNC 设备 MQTT 遥测模拟器（实训版）
=====================================================================
对应课程：第 3 周「MQTT 设备模拟上云联调」
用途：在机房电脑上模拟 3 台数控机床向 ThingsBoard 推送遥测数据，
      每台机床使用独立的 Access Token（在 ThingsBoard 设备详情页复制）。

安装依赖：pip install paho-mqtt
运行：
    python cnc_mqtt_simulator.py                          # 正常工况
    python cnc_mqtt_simulator.py --fault CNC-02           # 注入 CNC-02 轴承退化
    python cnc_mqtt_simulator.py --host 192.168.1.100     # 指定平台地址

ThingsBoard 接入三要素（先在平台建好设备，并通过受控终端注入 TB_TOKEN_CNC01/02/03）：
  1. Broker 主机名或IP：<平台IP>（不带 http:// 前缀），TCP端口 1883（MQTT）
  2. 用户名 = 设备 Access Token（密码留空）
  3. 遥测主题：v1/devices/me/telemetry，载荷为 ThingsBoard 标准带时间戳 JSON：
     {"ts": 1734163200000, "values": {"spindle_speed": ..., "vibration": ...}}
"""
import argparse
import json
import os
import time
import random
import math
from datetime import datetime

try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None  # 延迟至连接 Broker 时校验，方便纯离线单元测试导入 read_point/build_tb_payload

# ========== 教学配置；设备凭据仅从进程环境读取 ==========
THINGSBOARD_HOST = "127.0.0.1"          # ThingsBoard 服务器地址
THINGSBOARD_PORT = 1883                  # MQTT 端口
PUBLISH_INTERVAL = 5                     # 上报周期（秒），教学演示用 5s

DEVICES = {
    "CNC-01": {"type": "VMC850立式加工中心"},
    "CNC-02": {"type": "CK6150数控车床"},
    "CNC-03": {"type": "VMC850立式加工中心"},
}
# =========================================================

FAULT_MACHINES = set()          # --fault 注入退化的机床
START_TS = time.time()


def load_tokens() -> dict[str, str]:
    """加载三台设备独立凭据，缺一项即拒绝连接。"""
    names = {device: f"TB_TOKEN_{device.replace('-', '')}" for device in DEVICES}
    missing = [env_name for env_name in names.values() if not os.environ.get(env_name)]
    if missing:
        raise ValueError("缺少设备 Token 环境变量: " + ", ".join(missing))
    return {device: os.environ[env_name] for device, env_name in names.items()}


def read_point(device: str, t: float) -> dict:
    """按物理规律生成一个采样点（与离线数据集同源模型）"""
    now = datetime.now()
    hour = now.hour + now.minute / 60
    running = (8 <= hour < 20) or (random.random() < 0.4)   # 白班常开

    if not running:
        return {"spindle_speed": 0, "vibration": round(abs(random.gauss(0.12, 0.05)), 3),
                "bearing_temp": round(36 + 4 * math.sin(hour / 24 * 2 * math.pi), 1),
                "motor_current": 0.3, "feed_rate": 0, "status": "idle"}

    speed = 3000 + 3000 * abs(math.sin(hour / 3.8)) + random.gauss(0, 250)
    vib = 1.35 + 0.45 * speed / 8000 + random.gauss(0, 0.12)
    temp = 42 + 24 * speed / 8000 + random.gauss(0, 1.2)
    if device in FAULT_MACHINES:                     # 轴承退化：随运行时间缓变加重
        k = min((t - START_TS) / 600, 1.0)           # 10 分钟内爬满（课堂演示可观察）
        vib += 1.3 * k
        temp += 12 * k
    rated = 18.0 if device == "CNC-02" else 22.0
    return {"spindle_speed": round(speed, 1),
            "vibration": round(vib, 3),
            "bearing_temp": round(temp, 1),
            "motor_current": round(rated * (0.45 + 0.35 * speed / 8000)
                                   + random.gauss(0, 0.5), 2),
            "feed_rate": round(80 + random.gauss(0, 8), 1),
            "status": "running"}


def build_tb_payload(device: str, ts: float | None = None) -> dict:
    """构造符合 ThingsBoard MQTT Telemetry API 规范的嵌套载荷。

    ThingsBoard 官方规范要求：自定义采样时间戳必须采用
    ``{"ts": <epoch_ms>, "values": {<key>: <val>, ...}}`` 嵌套结构，
    不能将 ``ts`` 与遥测字段平铺在同一层级（否则平台会将 ``ts`` 误存为普通属性）。
    """
    sample_ts = time.time() if ts is None else ts
    values = read_point(device, sample_ts)
    return {
        "ts": int(sample_ts * 1000),
        "values": values,
    }


def main():
    global FAULT_MACHINES
    ap = argparse.ArgumentParser(description="CNC 遥测模拟器")
    ap.add_argument("--host", default=THINGSBOARD_HOST)
    ap.add_argument("--fault", nargs="*", default=[], help="注入退化的机床编号，如 CNC-02")
    ap.add_argument("--dry-run", type=int, default=0, help="离线自检模式：仅打印 N 轮标准载荷，不连接 MQTT Broker")
    args = ap.parse_args()
    FAULT_MACHINES = set(args.fault)

    if args.dry_run > 0:
        for i in range(args.dry_run):
            ts = time.time()
            for name in DEVICES:
                payload = build_tb_payload(name, ts)
                print(f"[DRY-RUN #{i + 1}] {name} → {json.dumps(payload, ensure_ascii=False)}")
        return

    if mqtt is None:
        raise SystemExit("请先安装依赖：pip install paho-mqtt")

    try:
        tokens = load_tokens()
    except ValueError as exc:
        ap.error(str(exc))

    clients = {}
    for name, cfg in DEVICES.items():
        api_ver = getattr(mqtt, "CallbackAPIVersion", None)
        if api_ver is not None:
            cli = mqtt.Client(api_ver.VERSION2, client_id=f"sim-{name}", protocol=mqtt.MQTTv311)
        else:
            cli = mqtt.Client(client_id=f"sim-{name}", protocol=mqtt.MQTTv311)
        cli.username_pw_set(tokens[name])            # ThingsBoard：Token 即用户名
        cli.connect(args.host, THINGSBOARD_PORT, keepalive=60)
        cli.loop_start()
        clients[name] = cli
        print(f"[OK] {name}({cfg['type']}) 已连接 ThingsBoard")

    print(f"开始上报，周期 {PUBLISH_INTERVAL}s，Ctrl+C 停止；注入退化：{FAULT_MACHINES or '无'}")
    try:
        while True:
            ts = time.time()
            for name, cli in clients.items():
                payload = build_tb_payload(name, ts)
                cli.publish("v1/devices/me/telemetry", json.dumps(payload), qos=0)
                flag = " ◆退化" if name in FAULT_MACHINES else ""
                print(f"{name}{flag} → {payload}")
            time.sleep(max(0, PUBLISH_INTERVAL - (time.time() - ts)))
    except KeyboardInterrupt:
        print("\n模拟器停止")
    finally:
        for cli in clients.values():
            cli.loop_stop()
            cli.disconnect()


if __name__ == "__main__":
    main()
