-- ============================================================
-- TDengine 时序库初始化脚本（第 8 周实训 8-1）
-- 数据库：workshop   超级表：cnc_telemetry（机床遥测）
-- 设计要点：
--   1. 一类设备 = 一张超级表（STable），一台设备 = 一张子表
--   2. 标签(TAGS)存不变量（车间/机型），列存时变量（遥测点）
--   3. 与 ThingsBoard 物模型属性一一对应
-- ============================================================
CREATE DATABASE IF NOT EXISTS workshop KEEP 365 DURATION 10 BUFFER 256 WAL_LEVEL 1;
USE workshop;

-- 超级表：数控机床遥测
CREATE STABLE IF NOT EXISTS cnc_telemetry (
    ts            TIMESTAMP,        -- 时间戳（主键）
    spindle_speed FLOAT,            -- 主轴转速 rpm
    vibration     FLOAT,            -- 主轴振动 mm/s（教学示例预警线 2.8，非通用标准限值）
    bearing_temp  FLOAT,            -- 轴承温度 ℃（报警 70）
    motor_current FLOAT,            -- 主轴电机电流 A
    feed_rate     FLOAT,            -- 进给倍率 %
    status        NCHAR(8)          -- 运行状态 running/idle
) TAGS (
    device        NCHAR(16),        -- 设备编号 CNC-01/02/03
    machine_type  NCHAR(32),        -- 机型
    workshop      NCHAR(16)         -- 所属车间
);

-- 子表：三台机床（亦可通过平台规则链自动建表，此处手工示范）
CREATE TABLE IF NOT EXISTS cnc_01 USING cnc_telemetry TAGS ('CNC-01', 'VMC850立式加工中心', '机加车间');
CREATE TABLE IF NOT EXISTS cnc_02 USING cnc_telemetry TAGS ('CNC-02', 'CK6150数控车床',     '机加车间');
CREATE TABLE IF NOT EXISTS cnc_03 USING cnc_telemetry TAGS ('CNC-03', 'VMC850立式加工中心', '机加车间');

-- 超级表：车间公共辅控（来自 PLC Modbus 采集，第 4 周）
CREATE STABLE IF NOT EXISTS workshop_aux (
    ts          TIMESTAMP,
    x_position  INT,                -- X轴位置 μm
    spindle_load INT,               -- 主轴负载 %
    air_pressure INT,               -- 气源压力 kPa×10（如 6400 表示 640.0 kPa = 0.64 MPa）
    coolant_level INT,              -- 冷却液液位 %
    room_temp   INT,                -- 车间温度 ℃×10
    run_word    INT                 -- 设备运行字 bit0=运行 bit1=报警
) TAGS (
    plc_addr    NCHAR(16),
    workshop    NCHAR(16)
);

-- ---------- 教学演示查询（第 9 周聚合分析同款） ----------
-- ① 最近 24h 每台机床振动 5 分钟降采样均值
-- SELECT _wstart, device, AVG(vibration) FROM cnc_telemetry
--   WHERE ts > NOW() - 24h INTERVAL(5m) GROUP BY device;

-- ② 退化窗口：CNC-02 每小时振动/温度均值对照
-- SELECT _wstart, AVG(vibration) vib, AVG(bearing_temp) temp
--   FROM cnc_02 WHERE ts > NOW() - 7d INTERVAL(1h);

-- ③ 超阈值快查（与规则引擎告警口径一致）
-- SELECT ts, vibration, bearing_temp FROM cnc_telemetry
--   WHERE vibration > 2.8 AND ts > NOW() - 1d ORDER BY ts DESC;
