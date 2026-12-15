# 启明智造·数控机加车间预测性维护 —— 贯穿项目工程

> 《工业互联网平台应用》（B46031017，80 学时）全程贯穿项目
> 一个项目贯通 16 周：每个教学模块交付本项目的一个子系统，期末拼装成完整工程。

> **当前接线状态（2026-12-09复核）**：本仓库已经能分别运行设备模拟器、平台底座、离线数据分析和教学工单示例；新增 `bridge/tb_to_tdengine.py` 提供 ThingsBoard 遥测到 TDengine 的轮询桥接，已过模拟HTTP契约测试，但尚未在真实双平台完成联调。`analysis/gen_dataset.py` 仍生成独立教学数据，规则链到工单接口仍只提供配置指南和教学 Mock。故“采—传—存—用全链路”仍是课程验收目标，不是仓库已完成的实测结论。

## 一、项目故事线（写给学生）

你是"启明智造有限公司"数字化转型项目组的平台实施工程师。公司机加车间有 3 台
数控机床（CNC-01/02/03），存在三大痛点：**设备状态靠人巡、故障靠事后抢修、
数据躺在各机床孤岛上**。你的任务是在 16 周内交付一套"采-传-存-用"全链路的
设备预测性维护平台，最终通过甲方验收答辩。

| 周次 | 你交付的项目里程碑 |
|---|---|
| W1~2 | 子系统① 平台底座：ThingsBoard+TDengine 容器化部署 |
| W3~4 | 子系统② 南向接入：MQTT 直连 + PLC/Modbus 经网关采集 |
| W5~6 | 子系统③ 数字孪生：机床物模型 + 云端反控 |
| W7 | 子系统④ 规则引擎：超温告警链 |
| W8~11 | 子系统⑤ 数据与 AI：时序入库→清洗聚合→健康度→孤立森林预警 |
| W12~13 | 子系统⑥ 应用层：监控大屏 + 工单闭环 App |
| W14~16 | 系统集成联调 → 验收答辩 |

## 二、目录结构

```
├── docker-compose.yml          # 平台底座容器编排（ThingsBoard + TDengine + workshop-app，含 8GB 机房内存限幅）
├── requirements.txt            # Python 依赖（含 pytest/pyyaml 测试工具）
├── workshop_app/
│   └── app.py                  # 轻量级工单闭环服务（标准库 HTTP + SQLite，监听 18080，规则链容器内直连）
├── simulator/
│   ├── cnc_mqtt_simulator.py   # 实训3：MQTT 遥测模拟器（标准 ThingsBoard {"ts","values"} 载荷，支持 --dry-run）
│   └── plc_modbus_simulator.py # 实训4：Modbus TCP PLC 从站模拟器（40003 气压 kPa×10 = 6400 → 0.64 MPa）
├── bridge/                     # ThingsBoard 遥测拉取→TDengine 写入；真实联调待验
├── analysis/                   # 数据与 AI 子系统（已在本仓库真跑验证）
│   ├── gen_dataset.py          # 生成 7 天 30240 行离线数据集
│   ├── 01_clean_aggregate.py   # 实训9：量程清洗 + 5min 聚合
│   ├── 02_health_score.py      # 实训10：健康度评分
│   ├── 03_iforest_anomaly.py   # 实训11：手写孤立森林异常检测
│   └── output/                 # 教学基准数据集与本地生成图表
├── sql/tdengine_init.sql       # 实训8：TDengine 超级表建表脚本
└── docs/
    ├── 物模型设计表-数控机床.md  # 实训5：物模型工程文件
    └── 规则链配置指南.md        # 实训7/13：告警→工单规则链（直连 workshop-app:18080）
```

## 三、快速开始（时长由机房实测）

默认端口只绑定本机 `127.0.0.1`。如由教师机向机房其他终端开放，须先按学校网络策略限定访问来源、修改 ThingsBoard 初始密码并在受控网络中设置 `BIND_HOST`；不要把教学默认账号或 MQTT 明文端口直接暴露到公网。

```bash
# 1. 部署平台底座（需已安装 Docker Desktop）
docker compose up -d
# 浏览器打开 http://localhost:8080
# 租户账号 tenant@thingsboard.org / tenant

# 确认容器健康、平台登录与 TDengine 数据卷；再执行 sql/tdengine_init.sql
# 首次建库、设备创建与凭据注入需人工完成，详见现场双平台联调验收单

# 2. 安装 Python 依赖
pip install -r requirements.txt

# 3. 平台建 3 台设备，在受控终端分别注入 TB_TOKEN_CNC01、TB_TOKEN_CNC02、TB_TOKEN_CNC03
#    不要把 Token 写进源码、.env 或命令行历史；缺一项时模拟器拒绝连接
python simulator/cnc_mqtt_simulator.py

# 4. 观察数据：设备详情 → 最新遥测 / 最近遥测图表

# 5. （第 4 周）双终端验证 PLC 链路
python simulator/plc_modbus_simulator.py            # 终端A：从站
python simulator/plc_modbus_simulator.py --client   # 终端B：读表客户端

# 6. （第 8~11 周）时序分析三连
cd analysis
python gen_dataset.py && python 01_clean_aggregate.py \
  && python 02_health_score.py && python 03_iforest_anomaly.py
```

### 3.1 高职机房内网离线镜像导入方案（无外网环境）

为适应高职机房外网受限及 8GB 内存终端环境，`docker-compose.yml` 已为 ThingsBoard 启用 `JAVA_OPTS="-Xms512m -Xmx1024m"` 与容器 `mem_limit` 保护（总计 ≤3.3GB）。教师可在有网环境预先打包镜像并分发至机房：

```bash
# 1. 有网环境预拉取并导出离线归档包（约 1.5 GB）
docker pull thingsboard/tb-postgres:3.6.3
docker pull tdengine/tdengine:3.3.2.0
docker pull python:3.11-slim
docker save -o iiot_lab_images.tar \
  thingsboard/tb-postgres:3.6.3 \
  tdengine/tdengine:3.3.2.0 \
  python:3.11-slim

# 2. 机房内网拷贝 iiot_lab_images.tar 后离线导入并启动
docker load -i iiot_lab_images.tar
docker compose up -d
# 验证三服务健康状态（含容器内工单服务）
curl -fsS http://127.0.0.1:18080/health
```

### 3.2 纯 Python 仿真兜底运行模式（无 Docker / 低配机房）

当教学机房未安装 Docker Desktop 或内存不足 8GB 时，可一键切换至纯 Python 仿真兜底链路，完整验证遥测格式、Modbus 寄存器解码、工单闭环 API 与时序分析算法：

```bash
# 1. 离线验证 CNC MQTT 标准载荷 {"ts": <ms>, "values": {...}}
python simulator/cnc_mqtt_simulator.py --fault CNC-02 --dry-run 2

# 2. 离线验证 PLC Modbus 寄存器生成与量纲解码（40003: 6400 → 640.0 kPa = 0.64 MPa）
python simulator/plc_modbus_simulator.py --dry-run 2

# 3. 本地启动轻量级工单服务（零第三方依赖）并模拟规则链 POST 回调
python workshop_app/app.py --host 127.0.0.1 --port 18080 --db /tmp/workshop.sqlite3
# 另开终端测试：
curl -X POST http://127.0.0.1:18080/api/workorders \
  -H "Content-Type: application/json" \
  -d '{"alarm_id":"ALM-001","device":"CNC-02","type":"spindle_overheat","severity":"P1","desc":"主轴轴承温度超限"}'
curl http://127.0.0.1:18080/api/workorders

# 4. 运行全量离线契约测试
pytest -q tests/test_capstone_e2e.py bridge/test_tb_to_tdengine.py
```

## 四、本仓库真跑读数（教学基准线）

| 环节 | 读数 |
|---|---|
| 数据集 | 30240 行 / 7 天 / 1min 粒度 / 3 台机床 / 6 点位 |
| 清洗 | CNC-02振动缺失103、量程外46；温度缺失96、量程外58，分别剔除量程外值并插值；原149/154为含缺失的待处理合计 |
| 聚合 | 5min 窗口 → 2016 行 |
| 健康度（近 24h 均值） | CNC-01 **92.7** / CNC-02 **35.1** / CNC-03 **95.0** |
| 孤立森林 | 100 树×256 采样，97 分位阈值 0.599，检出 33 点，**精确率 97%** |
| 对照 3σ 法 | 仅检出 2 点（精确率 100%、召回率 0.6%，对比孤立森林精确率 97.0%、召回率 10.2%；均针对本教学注入真值窗口，不外推为普遍结论） |
| 证据链（数字→证据） | 孤立森林行读数证据：`05-PPT素材图/runshots/W11_run.png` 截图 + `../06-Jupyter实训/W11_孤立森林检测_教师版.ipynb`（证据→数字：截图/notebook 输出即本表读数来源） |

## 五、软硬解耦与产线迁移说明

1. **OT/IT 软硬解耦的模块化实训策略**：PLC 侧由 `plc_modbus_simulator.py` 与标准 Modbus TCP 协议栈承担，将学生的先修 PLC 识图/寄存器解码能力与工业互联网平台侧的采集建模、规则引擎、时序分析能力清晰分工、无缝衔接。
2. **有实体设备时另行验收**：先完成网关协议、设备授权、网络隔离、现场联锁、异常断连及回滚验证，再把模拟数据源切换到真实网关；不能仅替换 Token 就认为生产链路可用。

## 贯穿链路待接线与验收

| 连接 | 当前证据 | 验收前必须完成 |
|---|---|---|
| 模拟机床 → ThingsBoard | `simulator/cnc_mqtt_simulator.py` 可发送；平台侧结果未在本轮实测 | 设备 Token、6 点位遥测及断线重连截图/日志 |
| ThingsBoard → TDengine | 已有 `bridge/tb_to_tdengine.py` 与模拟HTTP契约测试；真实双平台结果未实测 | 按 `bridge/README.md` 核对目标、设备ID/时间戳和六点位；实测断连重试、积压与去重 |
| TDengine → 清洗/健康度/异常检测 | 当前分析链读取 `gen_dataset.py` 离线 CSV | 从 TDengine 读取同一批真实遥测并与离线基准对照 |
| 告警 → 工单 | 规则链指南和 W13 Mock 示例 | 在受控环境接真实 API，验证鉴权、幂等、失败重投与工单状态闭环 |

教学单节点 Compose 只证明本地拓扑可启动；多节点部署、持久化备份、TLS、密钥管理和高可用均为 **DEFERRED**，需在生产设计与独立验收中落实。

## 版本演进与升级路径（round6 补，联网核实口径）

- **教学锁定版**：本课程锁定 ThingsBoard `tb-postgres:3.6.3` + TDengine `3.3.2.0`（离线教学机房锁定，教学稳定性优先）。
- **停更披露**：ThingsBoard 已于 2026-09-29 宣布 CE/PE 合并为单一 source-available 产品（BSL 许可），3.6.3 不再单独发安全补丁；最新版 4.4.1（2026-11-27），4.2+ 提供原生 AI 规则引擎、Alarm Rules 2.0、Edge 4.2、SCADA HMI symbols、Remote Agent。
- **升级路径（教师参考，不作为学生实训内容）**：4.x 升级涉及数据卷迁移（`tb-postgres` 卷 schema 变更）、规则链兼容性验证（Alarm Rules 2.0 与 3.6 规则链结构差异）、仪表板重做评估；建议先在教师机 4.4.1 沙箱演练后再决定机房升级。
- **TDengine**：官网已演进为"AI-native 工业数据平台"（IDMP 2.0.3，2026-11-06），3.x 仍为长期支持口径；本课程 3.3.2.0 的时序 SQL 教学内容在 3.x 全系兼容。

开课现场逐项记录见 [双平台联调验收单](docs/现场双平台联调验收单.md)。当前状态为待现场测，需保留平台原始读回和签认。
