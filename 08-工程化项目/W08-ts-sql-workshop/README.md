# W08 工程化实训项目：时序SQL工坊

> 贯穿项目里程碑对应：第 8 周 ｜ 工程名：`ts-sql-workshop`

## 一、工程目标
DDL 校验 + SQLite 教学代理完成30分钟降采样、阶段聚合和5分钟均值筛查。输入是已聚合CSV；课件中的原始遥测写入、5分钟降采样、每小时聚合及瞬时值筛查须在TDengine另行验收。

## 二、目录结构
```
W08-ts-sql-workshop/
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
python main.py --verbose  # 详细输出（如适用）
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离至 config.json 并由 main.py 加载（json.load），修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W08_ts-sql-workshop.py`
- Notebook 版：`06-Jupyter实训/W08_时序SQL工坊_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。

## 六、四档实测判定表

| 档位 | 可核验判据 | 本周状态 |
|---|---|---|
| A 真实联调通过 | 在真实平台/设备或已批准的机房环境完成端到端联调，有运行日志和验收签认 | 未取得此证据 |
| B 本地模拟通过 | 本地脚本与工程入口可运行，输出与教学预期一致；不代表真实联调 | 当前档位 |
| C 待集成核验 | 仍有跨组件接口、业务指标或现场条件未验收 | 真实平台侧仍待核验 |
| D 失败/无证据 | 运行失败或关键验收证据缺失，应停止声称通过并整改 | 非当前档位 |

本周判定：**B**。依据为本目录`_shots/run.log`中的本地运行结果；该日志仅证明相应教学脚本在记录环境中执行。
