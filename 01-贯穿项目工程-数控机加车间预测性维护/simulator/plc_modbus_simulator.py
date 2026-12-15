# -*- coding: utf-8 -*-
"""
启明智造·数控机加车间预测性维护 —— PLC（Modbus TCP）从站模拟器（实训版）
=======================================================================
对应课程：第 4 周「工业现场总线与网关边缘协议接入」
用途：在本机模拟一台西门子 S7-1200 风格的 PLC（Modbus TCP 从站），
      保持寄存器（4x）中维护车间公共辅控点位，供 ThingsBoard IoT 网关
      或 pymodbus 客户端轮询采集——学生无需真实 PLC 即可完成南向采集链路。

安装依赖：pip install pymodbus==3.6.9
运行：python plc_modbus_simulator.py            # 监听 0.0.0.0:5020
验证：另开终端 python plc_modbus_simulator.py --client   # 内置读表客户端

寄存器地址表（对应《物模型设计表》车间公共辅控子系统）：
  40001  X轴位置        μm     Int16
  40002  主轴负载       %      Int16
  40003  气源压力       kPa    Int16（×10 编码；标准 0.64 MPa = 640.0 kPa → 寄存器值 6400）
  40004  冷却液液位     %      Int16
  40005  车间温度       ℃     Int16（×10 编码；24.5 ℃ → 寄存器值 245）
  40006  设备运行字     bit0=运行 bit1=报警
"""
import argparse
import random
import threading
import time

try:
    from pymodbus.server import StartTcpServer
    from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
    from pymodbus.client import ModbusTcpClient
except ImportError:
    StartTcpServer = None  # 延迟至启动网络服务时校验，便于纯离线单元测试
    ModbusSequentialDataBlock = None
    ModbusSlaveContext = None
    ModbusServerContext = None
    ModbusTcpClient = None

PORT = 5020
reg_lock = threading.Lock()


def sample_registers() -> list[int]:
    """生成一帧 6 路保持寄存器（40001~40006）物理合规采样值。"""
    return [
        max(0, min(32767, int(random.gauss(12000, 3000)))),   # 40001 X轴位置 μm，Int16可表示
        max(0, min(100, int(random.gauss(62, 6)))),           # 40002 主轴负载 %
        max(0, min(32767, int(random.gauss(6400, 150)))),     # 40003 气源压力 kPa×10（6400→640.0 kPa=0.64 MPa）
        max(0, min(100, int(random.gauss(78, 4)))),           # 40004 冷却液液位 %
        max(0, min(32767, int(random.gauss(245, 8)))),        # 40005 车间温度 ℃×10（245→24.5 ℃）
        0b01 if random.random() > 0.02 else 0b11,             # 40006 运行字（bit0=运行，2% 概率置位 bit1=报警）
    ]


def decode_registers(registers: list[int]) -> dict:
    """将 6 路保持寄存器原始值按量纲解码为工程物理量。"""
    air_kpa = round(registers[2] / 10.0, 1)
    return {
        "x_position_um": registers[0],
        "spindle_load_pct": registers[1],
        "air_pressure_kpa": air_kpa,
        "air_pressure_mpa": round(air_kpa / 1000.0, 3),
        "coolant_level_pct": registers[3],
        "room_temp_c": round(registers[4] / 10.0, 1),
        "run_word": registers[5],
    }


def background_updater(context):
    """每 2 秒按工况刷新寄存器（模拟现场 PLC 扫描周期）"""
    while True:
        with reg_lock:
            vals = context[0].getValues(3, 0, count=8)
            sampled = sample_registers()
            vals[:6] = sampled
            context[0].setValues(3, 0, vals)
        time.sleep(2)


def run_client():
    """内置读表客户端：演示网关轮询 PLC 并按量纲解码的过程"""
    if ModbusTcpClient is None:
        raise SystemExit("请先安装依赖：pip install pymodbus==3.6.9")
    cli = ModbusTcpClient("127.0.0.1", port=PORT)
    cli.connect()
    names = ["X轴位置μm", "主轴负载%", "气压kPa×10", "冷却液液位%", "车间温度℃×10", "设备运行字"]
    for i in range(5):
        rr = cli.read_holding_registers(address=0, count=6, slave=1)
        raw = {n: v for n, v in zip(names, rr.registers)}
        decoded = decode_registers(list(rr.registers))
        print(f"第{i + 1}次轮询 原始寄存器：{raw} | 解码物理量：{decoded}")
        time.sleep(2)
    cli.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client", action="store_true", help="以客户端模式轮询验证")
    ap.add_argument("--dry-run", type=int, default=0, help="离线自检模式：打印 N 帧寄存器与解码物理量")
    args = ap.parse_args()
    if args.dry_run > 0:
        for i in range(args.dry_run):
            regs = sample_registers()
            print(f"[DRY-RUN #{i + 1}] raw={regs} decoded={decode_registers(regs)}")
        return
    if args.client:
        time.sleep(1)
        run_client()
        return
    if StartTcpServer is None:
        raise SystemExit("请先安装依赖：pip install pymodbus==3.6.9")

    store = ModbusSlaveContext(zero_mode=True,
                               hr=ModbusSequentialDataBlock(0, [0] * 100))
    context = ModbusServerContext(slaves=store, single=True)
    threading.Thread(target=background_updater, args=(context,), daemon=True).start()
    print(f"PLC 从站模拟器已启动：0.0.0.0:{PORT}（Modbus TCP，从站地址 1）")
    print("寄存器表：40001 X轴位置 | 40002 主轴负载 | 40003 气压kPa×10(6400→0.64MPa) | 40004 液位 | 40005 温度℃×10 | 40006 运行字")
    StartTcpServer(context, address=("0.0.0.0", PORT))


if __name__ == "__main__":
    main()
