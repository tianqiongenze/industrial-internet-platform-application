# W09 工程化实训项目：数据清洗与降采样

> 贯穿项目里程碑对应：第 9 周 ｜ 工程名：`data-cleaning`

## 一、工程目标
复现清洗基准线并完成参数敏感性实验

## 二、目录结构
```
W09-data-cleaning/
├── README.md          # 本文件（工程说明与验收）
├── main.py            # 工程入口（python main.py 直接运行；json.load 同目录 config.json）
├── config.json        # 关键参数抽离（由 main.py 加载，参数改动不动代码）
├── requirements.txt   # 依赖清单
├── docs/              # 国标四件套 D1~D4
└── _shots/            # run.log、cleaned_5min_w09.csv、w09_cleaning.png
```

## 三、运行方式
```bash
pip install -r requirements.txt
python main.py            # 默认运行（自动加载 config.json）
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离至 config.json 并由 main.py 加载（json.load），修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W09_data-cleaning.py`
- Notebook 版：`06-Jupyter实训/W09_数据清洗与降采样_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。

## 六、四档实测判定表

| 档位 | 可核验判据 | 本周状态 |
|---|---|---|
| A 真实联调通过 | 在真实平台/设备或已批准的机房环境完成端到端联调，有运行日志和验收签认 | 未取得此证据 |
| B 本地模拟通过 | 本地脚本与工程入口可运行，输出与教学预期一致；不代表真实联调 | 当前档位 |
| C 待集成核验 | 仍有跨组件接口、业务指标或现场条件未验收 | 真实平台侧仍待核验 |
| D 失败/无证据 | 运行失败或关键验收证据缺失，应停止声称通过并整改 | 非当前档位 |

本周判定：**B**。依据为本目录`_shots/run.log`中的本地运行结果；该日志仅证明相应教学脚本在记录环境中执行。

## 七、实际数据流

本工程独立读取`analysis/output/telemetry_7days.csv`，只输出CNC-02的`_shots/cleaned_5min_w09.csv`及图；W10重读原始遥测，W11读取核心分析流程的`analysis/output/cleaned_5min.csv`，均不直接消费本项目输出。VIB_MAX=15实验需记录实际差异，不预设方向。真实传感器量程与平台数据链须现场核证。

教师可对照 [量程敏感性复算](docs/教师参考-量程敏感性复算.md) 检查学生实验，正式量程仍需设备资料确认。
