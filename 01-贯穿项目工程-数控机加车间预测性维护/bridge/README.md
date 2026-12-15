# ThingsBoard → TDengine 教学桥接

本桥接通过 ThingsBoard REST API 按设备拉取完整遥测点，再写入 TDengine `workshop.cnc_01/02/03`。它是教学单进程实现，使用 SQLite 检查点；TDengine 返回非零错误时不前移检查点，下一轮重试相同时间戳。`device + timestamp` 是去重边界。长期生产使用还需多副本分片、积压监控、凭据托管和实测吞吐。

## 启动前核对目标

1. 对照 `docker-compose.yml` 确认 ThingsBoard 为本课程实例（本机默认 `127.0.0.1:8080`），TDengine 为本课程实例（默认 `127.0.0.1:6041`），数据库为 `workshop`，三张子表已由 `sql/tdengine_init.sql` 建立。不得把旧环境凭据直接用于本实例。
2. 在 ThingsBoard 建 `CNC-01/02/03` 三台设备；启动模拟器后，在各设备的 Latest telemetry 看到六项属性。
3. `.env.example` 复制为 `.env` 后只供 Compose 读取 `BIND_HOST`；它不会设置 TDengine 密码，也不会自动加载到 Python 进程。在受控终端通过环境变量提供 `TB_USER`、`TB_PASSWORD`、`TD_USER`、`TD_PASSWORD` 和 `BRIDGE_START_TS`（毫秒时间戳，桥接从此时间开始读取）。先按现场实例验证账号有效，不要把凭据写入仓库或命令行历史。
4. 可选设置 `TB_URL`、`TD_URL`、`BRIDGE_STATE_FILE`、`BRIDGE_INTERVAL`；先运行 `python bridge/tb_to_tdengine.py --once`，核对写入计数，再运行无 `--once` 的持续模式。
5. 用 `SELECT COUNT(*) FROM workshop.cnc_telemetry;` 与 ThingsBoard 各设备历史曲线按相同时间窗口比对；断开 TDengine 后恢复，核对检查点不前移且数据不重复。

## 将实测数据交给 W09/W10

桥接写入后执行 `python bridge/export_tdengine.py --output analysis/output/telemetry_live.csv`，再设置 `TELEMETRY_INPUT` 指向该文件、`TELEMETRY_OUTPUT_DIR` 指向**不同于** `analysis/output` 的现场结果目录，运行 `analysis/01_clean_aggregate.py` 和 `analysis/02_health_score.py`。若只设置输入而未设置独立输出目录，脚本会拒绝运行，避免覆盖教学基准。导出器在零行时拒绝覆盖目标文件。W11 孤立森林现有“精确率”依赖离线仿真的真值时间窗，不应直接套用于现场数据；现场只能报告异常分数和人工标注后的验证结果。

接口依据：[ThingsBoard REST API](https://thingsboard.io/docs/reference/rest-api/) 与 [TDengine REST API](https://docs.taosdata.com/developer-guide/connectors-reference/rest-api/)；教学锁定的 ThingsBoard 3.6.3 仍须在现场用其 Swagger 确认分页和历史查询行为。

当前验证：静态类型检查、Ruff 与模拟 HTTP 契约测试通过；真实 ThingsBoard 和 TDengine 联调另见审核报告，未实测时不得把模拟测试写成平台验收。
