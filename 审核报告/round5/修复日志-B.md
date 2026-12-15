# 第五轮修复日志 · B 路（Python 数据管线 / 代码工程）

> 课程：工业互联网平台应用（B46031017）｜ 执行：彭森宇（Python 后端）｜ 日期：2026-11-15
> 解释器：/opt/anaconda3/envs/pp03/bin/python（Python 3.12.11；numpy 2.5.4 / pandas 3.0.6 / matplotlib 3.11.2 / sklearn 1.9.1，四包齐全，无需补装）
> 铁则：改生成器源 → 跑脚本 → 全量重出；改前备份至 99-审核基准/备份/round5/B/（259 文件，源码+产物）。
> 数据诚信红线：30240 行 / 7 天 / 1min / 3 机床 / 6 点位、缺失 103、振动尖峰 149 / 温度尖峰 154、5min→2016、稳态 1099、健康度 92.7/35.1/95.0、孤立森林 100 树×256 / 阈值 0.599 / 检出 33 / 精确率 97%、3σ 仅 2 点；种子 2024/42。

## 改前基线实测（分析四脚本链真跑，rc=0）

| 项 | 实测 | 红线 | 结论 |
|---|---|---|---|
| 总行数 | 30240 | 30240 | ✓ |
| 缺失 / 振动尖峰 / 温度尖峰 | 103 / 149 / 154 | 103/149/154 | ✓ |
| 5min 聚合 | 2016 | 2016 | ✓ |
| 近 24h 健康度 | 92.7 / 35.1 / 95.0 | 92.7/35.1/95.0 | ✓ |
| 稳态过滤 | 2016→1099 | 1099 | ✓ |
| 阈值 / 检出 / 精确率 | 0.599 / 33 / 97% | 0.599/33/97% | ✓ |
| 3σ 对照 | 2 点 | 2 | ✓ |

B11 改前已达标：W05 main.py 真跑「四查全部通过」rc=0（规则②已限动态遥测、④静态禁 range，rated_current=double+static 无 range，两查均跳过，不再互斥）；W11 三处（03/07/08）真跑均「稳态 1099｜检出 33｜精确率 97%」「3σ 2 点」一致。

---

## 逐项修复记录

### B1【H2】08 工程 config.json 真实接线（16 周）

- **改前实测**：`grep json.load 08/W*/main.py` 真实命中 0（W03 的 `json.loads(payload)` 为载荷解析非配置）；16 份 config.json 共用同一模板 `{vib_max:8, alarm_temp:70, hold_points:12, hysteresis:65}`，与各周真实参数不符；main.py 仅头部注释提及 config，无加载。
- **源改动**（`工具/weekly/build.py`）：
  - 新增 `CONFIG_SPEC`（16 周真实 params + bindings）：W01 weights、W02 min_free_gb/ports/services、W03 topic/n_samples/degrade、W04 scale_divisor、W05 naming_regex、W06 rate_min/max、W07 trig/hold/clear/clear_hold、W08 vib_alarm、W09 vib_max、W10 weights/rated、W11 n_trees/sample/seed/quantile、W12 max_widgets/refresh_min/max、W13 kpi_target_min/mock_api_port、W14 datasource、W15 n_samples/load_need、W16 grade 阈值。
  - `build_projects()`：config.json 写入各周真实 params（不再共模板）；main.py 头部注入 `CONFIG_BOOTSTRAP`（`import json,os; CFG=json.load(同目录 config.json); PARAMS=CFG["params"]`），并按 bindings 把关键硬编码参数替换为 `PARAMS[...]` lookup（配置驱动）。07 单文件版/notebook 保持硬编码独立可跑，08 工程版配置驱动，二者参数值一致。
  - 绑定未命中即 `raise RuntimeError`（防源漂移静默回退）。
  - README 验收 2 改「关键参数已抽离至 config.json 并由 main.py 加载（json.load），修改配置不需改代码」；目录结构补 `_shots/`、`docs/`、W13 `mock_api.py`。
- **同步**（`工具/gen_weekdocs.py` D2 §3）：配置表述改「关键参数已抽离并由 main.py 通过 json.load 加载」。D1 §5 验收准则无 config 专项，故表述落点为 README 验收 2 + D2 配置说明（均在写权限内）。
- **重出**：`build.py` → 16 工程 main.py/config.json 重出。
- **改后断言**：`grep -l json.load 08/W*/main.py | wc -l = 16`（≥8 ✓）；各周 config params 互异且为真实值（W01 weights / W07 trig70 hold12 / W09 vib_max8 / W11 100树256seed42q0.97 / W13 kpi240）；16×08 main.py 独立真跑 **rc=0 16/16**；W01 08(config) 与 07 输出逐字一致（配置接线不改行为）。

### B2【H4】W01 学生版挖空

- **改前实测**：W01 学生版 == 教师版逐字节 True；学生版 TODO=0；教师版含完整权重+综合得分答案。
- **源改动**（`工具/weekly/kit_a.py` SCRIPTS_A[1]）：在权重设定+断言、加权合成综合得分两处补 `#@ANS … #@END` 挖空标记（`hollow()` 据此生成学生版 TODO）。
- **重出**：`build.py` 三件套重出。
- **改后断言**：W01 学生≠教师（False ✓）；学生版 TODO=2；教师版含答案（权重 0.4 ✓）；executed 输出块=4 且 error=0。**16 周学生版 TODO 全 >0**（W01=2/W02=2/W03=2/W04~W16 各 1，合计 19）；16 周 executed 均带输出且无 error（16/16）。

### B3【M17】W07 TC-01 防抖用例覆盖

- **改前实测**：`temp[40:52]=68.2`（<70℃）不进持续计数器，防抖分支空转。
- **源改动**：`kit_a.py` SCRIPTS_A[7] 改 `temp[40:51]=71.5`（越限 71.5℃ 共 11 点=55s<60s，计数器达 11 即清零，边界内回落，覆盖防抖分支且不触发）；防抖验证打印同步改 71.5℃ 口径。`gen_weekdocs.py` W07 TC-01 用例描述同步改「40~51 点 71.5℃ 越限 11 点(55s<60s)后边界内回落 → 计数器达 11 即清零，不触发 PASS」。
- **重出**：`build.py`（07/08/notebook/runshot）+ `gen_weekdocs.py`（D3）。
- **改后断言**：W07 真跑「防抖验证：40~51 点 71.5℃ 越限 11 点(55s<60s)边界内回落未触发 -> PASS」「触发验证：持续超限段触发 1 次 -> PASS」；TRIGGER 事件 10:10:55 正常；07 与 08 输出一致。

### B4【M11】16 周工程 _shots/ 运行留档

- **改前实测**：仅 W01/W07/W09/W10/W11/W12 有 _shots（脚本自带图产物），W02~W06/W08/W13~W16 缺。
- **源改动**（`build.py`）：新增 `build_shots()` 步骤⑤——逐周真跑 `08/W*/main.py`（cwd=工程目录），stdout+stderr 存 `_shots/run.log`，脚本自带图/CSV/JSON 落 `_shots/`；可再生（每次 build 重出）。
- **改后断言**：**16/16 周 _shots/run.log 存在**，真跑 rc=0 16/16；有图周存 PNG（W01/W07/W09/W10/W11），W09 另含 cleaned_5min_w09.csv，W12 含 dashboard.json。

### B5【M7】W13 可部署极简工单 HTTP API

- **改前实测**：W13 仅进程内 FSM 仿真（main.py），无可部署 HTTP API；lessons_data.py:1204 承诺「Python 极简工单 API（零依赖）」无载体。
- **源改动**（`build.py` 新增 `MOCK_API_W13` 源串，`build_projects()` 对 W13 落盘 `mock_api.py`，可再生）：仅 stdlib（http.server/json/threading/argparse），端点 `GET /health`、`POST /workorders`（幂等建单）、`GET /workorders`、`GET /workorders/<id>`、`POST /workorders/<id>/take`、`POST /workorders/<id>/close`；FSM 待接单→处理中→已闭环，非法流转 409；闭环 KPI 自动计算。**未改 lessons_data.py**。
- **真跑验证**（端口 8013）：
  - 启动命令：`cd 08-工程化项目/W13-workorder-fsm && /opt/anaconda3/envs/pp03/bin/python mock_api.py --port 8013`
  - curl 实测：`GET /health`→200；`POST /workorders`(ALM-001)→201 WO-0001；重复 ALM-001→200 duplicated（幂等）；`GET /workorders`→200 列表；`GET /workorders/WO-0001`→200；`take`→200 处理中；`close`→200 已闭环 kpi_min=0.0；重复 close→**409 illegal_transition**；已闭环 take→**409**；`GET WO-9999`→**404**。各端点全通过。

### B6【low】健康度超量程封顶

- **改前实测**：health_1h.csv max=102.0（177 单元格 >100，0 单元格 <0），与「0~100」矛盾；近 24h 均值 92.7/35.1/95.0。**实测 clip(0,100) 与 clip(upper=100) 均使基准漂移**（CNC-01 92.7→92.0、CNC-03 95.0→94.3，因近 24h 含 16 个 >100 健康时段单元格）。
- **源改动**（`analysis/02_health_score.py`）：`health_raw=100*(1-deg)/0.98`（原始），`health=health_raw.clip(0,100)`（发布封顶）；health_1h.csv 与 fig-02 用封顶版（max≤100），fig-02 ylim (40,102)→(40,100)；**课程基准按未封顶 health_raw 计近 24h 均值并打印 92.7/35.1/95.0（红线保留）**，另透明披露封顶版均值 92.0/35.1/94.3 与口径说明。docstring 同步。
- **一致性扩展**（`kit_b.py` SCRIPTS_B[10]，同源算法）：W10 同样 health_raw/clip、基准按未封顶、ylim (20,102)→(20,100)，stdout 基准 92.7/35.1/95.0 不变。
- **改后断言**：health_1h.csv **max=100.0**（矛盾消除）；02 打印基准 **92.7/35.1/95.0 不变**；W10 run.log 基准 92.7/35.1/95.0；其余红线全不变。
- **口径说明**：封顶仅作用于发布产物；基准 92.7/35.1/95.0 为未封顶归一化评分的近 24h 均值（数据诚信红线，禁改）。任何硬封顶都会使封顶版均值降至 92.0/94.3，故基准按未封顶口径保留并双口径披露。

### B7【low】退化起点四口径统一

- **改前实测**：gen_dataset.py:11「第 6 天」/ :53「第 5 天周五中午」/ 代码 hours=96（周五零点）/ 03:112 真值 11-06 12:00 / fig-01 底纹 11-07，五处漂移。
- **真实起点判定**（以代码行为+03 真值标签为准）：注入起点 = 2026-11-06 00:00（第 5 天周五零点，hours=96），72h 爬坡至 11-09 00:00；评估真值窗口自 2026-11-06 12:00（保守滞后 12h）。
- **源改动**（仅注释/docstring/图底纹，**禁改数据逻辑与真值标签**）：
  - `gen_dataset.py`:11 改「第 5 天周五 2026-11-06 00:00 起注入…72h 爬坡」；:53 degrade_factor docstring 统一口径（注入周五零点 / 真值周五中午 / 相差 12h 保守口径），代码 `(hours-96)/72` 不动。
  - `01_clean_aggregate.py` fig-01 底纹 11-07→**11-06 12:00**，label「退化真值区间（11-06 12:00 起，与 03 真值标签一致）」。
  - `03_iforest_anomaly.py` fig-03 底纹 11-06→**11-06 12:00** 对齐；真值标签 `t>="2026-11-06 12:00:00"` 不动，仅加口径注释。
- **改后断言**：分析链重跑基准全不变（30240/103/149/154/2016/1099/0.599/33/97%/3σ2）；fig-01/02/03 重出（mtime 15:40）。

### B8【low】01 docstring 与 LwM2M 端口

- **改前实测**：01_clean_aggregate.py:8 docstring「3σ 离群点剔除」与实现（量程过滤 clean_series）矛盾。
- **源改动**：docstring 改「物理量程过滤（剔除传感器故障尖峰）…工业清洗用量程过滤而非统计 3σ，3σ 留给第 11 周做检测方法」，与实现一致。
- **LwM2M 端口 5699**：grep 定位在 `01-贯穿项目工程/docker-compose.yml:36`（`"5699:5699" # LwM2M（选配）`），**不在 01_clean_aggregate.py 内**，且 docker-compose.yml 不在本路写权限（仅 analysis/sql/simulator）→ **记待办**：建议有权限者改 TB 默认 5685(UDP)/5687(TCP) 或加非标端口注释。本轮未改（越权）。

### B9【M18】D4 八特性 GB/T 25000.10-2016 裁剪脚注

- **改前实测**：D4「八特性」含功能性/可靠性/易用性/效率/维护性/可移植性/安全性/使用质量，缺国标「兼容性」、混入「使用质量」（属使用质量模型），与 GB/T 25000.10-2016 产品质量八特性不符。
- **源改动**（`gen_weekdocs.py` d4()）：八特性表后加脚注——列国标八特性（功能性/性能效率/兼容性/易用性/可靠性/信息安全性/维护性/可移植性），声明本课程聚焦七项（效率=性能效率、安全性=信息安全性简称）+ 使用质量（同标准使用质量模型，对接任务单闭环）；裁剪理由：兼容性在单周本地教学工程非验收重点故裁剪，引入使用质量承载双元制闭环验收。
- **重出**：`gen_weekdocs.py` → 64 份；**16/16 D4 含「八特性裁剪声明」脚注**。

### B10【low】__pycache__/*.pyc 清理

- **改前实测**：08/W11、工具/、工具/weekly/ 等共 5 处 __pycache__（含 cpython-311/312/313/314 多版本 .pyc）。
- **源改动**：`build.py` 末尾新增 `cleanup_pycache()` 步骤⑥（清 08/工具/07/analysis）；`gen_weekdocs.py` main() 末尾加同口径清理（保证 build→gen_weekdocs 工作流末态干净）。
- **改后断言**：build 清理 ×5；终态 `find … __pycache__/*.pyc | wc -l = 0`（验证跑再生缓存已最终清理）。

### B11 W05 校验器 / W11 种子一致性（验证项）

- **W05**：改前已达标（第四轮修规则②限动态遥测、④静态禁 range，rated_current=double+static 无 range 两查均跳过，不再互斥）。配置接线后复跑 main.py：**「四查全部通过，物模型可提交评审」rc=0**，`{命名:0,量程:0,出处:0,台账分离:0}`。无需再改 kit_a。
- **W11**：03/07/08 三处真跑均「稳态样本：1099｜孤立森林检出 33 点，精确率 97%（基准 33 点 / 97%）」「对照 3σ 法：仅检出 2 点」一致；03 另打印「阈值 0.599」「3σ 2 点｜孤立森林 33 点（97%）」。种子 42 固定（03 全局 np.random.seed(42)+default_rng(42) 双播种）。

---

## 全量重出与终验（真跑）

| 步骤 | 命令 | 结果 |
|---|---|---|
| 总生成器 | `工具/weekly/build.py` | 07×16 rc=0｜runshots×16｜notebook×48｜工程×16（_shots 16/16 rc=0）｜清理×5 |
| 文档生成器 | `工具/gen_weekdocs.py` | 64 份四件套｜16 D4 脚注｜末态清理 |
| 07 独立真跑 | 16 脚本逐个 | **rc=0 16/16** |
| 08 独立真跑 | 16 main.py 逐个 | **rc=0 16/16** |
| 分析链 | gen_dataset→01→02→03 | 基准全不变（见下） |

**基准线终验（红线，全部不变）**：30240 行 / 缺失 103 / 振动尖峰 149 / 温度尖峰 154 / 5min→2016 / 稳态 1099 / 健康度 **92.7/35.1/95.0**（未封顶基准口径）/ 阈值 0.599 / 检出 33 / 精确率 97% / 3σ 2 点；种子 2024/42 固定。health_1h.csv 发布版 max=100.0（B6 封顶，基准口径保留）。

**关键断言汇总**：W01 学生≠教师且 TODO=2 ✓｜16 周学生版 TODO 全 >0（合计 19）✓｜16 周 _shots/run.log ✓｜W05 四查通过 ✓｜W11 三处 97% ✓｜json.load 16 周（≥8）✓｜16 executed 带输出无 error ✓｜pycache 终态 0 ✓。

## 待办（越权项，移交有权限者）

- **B8 端口**：`01-贯穿项目工程/docker-compose.yml:36` LwM2M `5699:5699` 非标（TB 默认 5685/5687）。docker-compose.yml 不在本路写权限（analysis/sql/simulator），未改；建议改 5685/5687 或加注释。

## 备份与源改动清单

- 备份：`99-审核基准/备份/round5/B/`（259 文件：sources/工具+analysis，products/06+07+08+runshots+analysis-output）。
- 改源：`工具/weekly/build.py`（B1/B4/B5/B10）、`工具/weekly/kit_a.py`（B2/B3）、`工具/weekly/kit_b.py`（B6 W10 同步）、`工具/gen_weekdocs.py`（B1/B3/B9/B10）、`analysis/gen_dataset.py`（B7）、`analysis/01_clean_aggregate.py`（B7/B8）、`analysis/02_health_score.py`（B6）、`analysis/03_iforest_anomaly.py`（B7）。
- 未改：lessons_data.py（B5 禁改）、docker-compose.yml（越权）、02-授课PPT、05-PPT素材图/p*.png、真值标签与数据生成逻辑（红线）。
- 环境：pp03 四包齐全，无补装。未 git commit。