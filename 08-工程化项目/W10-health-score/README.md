# W10 工程化实训项目：健康度评分

> 贯穿项目里程碑对应：第 10 周 ｜ 工程名：`health-score`

## 一、工程目标
三维劣化度加权评分与权重实验

## 二、目录结构
```
W10-health-score/
├── README.md          # 本文件（工程说明与验收）
├── main.py            # 工程入口（python main.py 直接运行；json.load 同目录 config.json）
├── config.json        # 关键参数抽离（由 main.py 加载，参数改动不动代码）
├── requirements.txt   # 依赖清单
├── docs/              # 国标四件套 D1~D4
└── _shots/            # 运行留档（run.log + 图/CSV/JSON，build.py 真跑生成）
```

## 三、运行方式
```bash
pip install -r requirements.txt
python main.py            # 默认运行（自动加载 config.json）
TELEMETRY_INPUT=/path/to/export.csv TELEMETRY_OUTPUT_DIR=/path/to/independent-output python main.py  # 现场导出模式
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离至 config.json 并由 main.py 加载（json.load），修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

现场导出模式仅核验输入列与运行态评分，写入独立目录；离线三设备固定均值不是现场验收条件。现场源数据须含 `ts,device,status,vibration,bearing_temp,motor_current`，额定电流目前仅配置 CNC-01/02/03，新增设备先补配置并审核量纲。

运行结果包含 `health_1h.csv`（封顶健康分）、`health_grade_1h.csv`（良好/关注/检修；无评分窗口留空）和 `w10_health.png`。分级阈值与 D1 一致：≥85 良好，70~<85 关注，<70 检修。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W10_health-score.py`
- Notebook 版：`06-Jupyter实训/W10_健康度评分_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。

## 六、四档实测判定表

| 档位 | 可核验判据 | 本周状态 |
|---|---|---|
| A 真实联调通过 | 在真实平台/设备或已批准的机房环境完成端到端联调，有运行日志和验收签认 | 未取得此证据 |
| B 本地模拟通过 | 本地脚本与工程入口可运行，输出与教学预期一致；不代表真实联调 | 当前档位 |
| C 待集成核验 | 仍有跨组件接口、业务指标或现场条件未验收 | 真实平台侧仍待核验 |
| D 失败/无证据 | 运行失败或关键验收证据缺失，应停止声称通过并整改 | 非当前档位 |

本周判定：**B**。依据为本目录`_shots/run.log`中的本地运行结果；该日志仅证明相应教学脚本在记录环境中执行。
