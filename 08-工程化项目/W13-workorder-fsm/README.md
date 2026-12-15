# W13 工程化实训项目：工单状态机

> 贯穿项目里程碑对应：第 13 周 ｜ 工程名：`workorder-fsm`

## 一、工程目标
告警建单幂等与闭环 KPI 状态机测试

## 二、目录结构
```
W13-workorder-fsm/
├── README.md          # 本文件（工程说明与验收）
├── main.py            # 工程入口（python main.py 直接运行；json.load 同目录 config.json）
├── config.json        # 关键参数抽离（由 main.py 加载，参数改动不动代码）
├── mock_api.py        # W13 本机演示工单 HTTP API（stdlib）
├── workorder_demo.html # 同源响应式本机工单页（/app）
├── requirements.txt   # 依赖清单
├── docs/              # 国标四件套 D1~D4
└── _shots/            # 本地状态机运行日志 run.log
```

## 三、运行方式
```bash
python main.py            # 默认运行（自动加载 config.json）
python -m unittest discover -s tests -v  # 本机HTTP契约测试
python mock_api.py       # 本机浏览器访问 http://127.0.0.1:8013/app
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离至 config.json 并由 main.py 加载（json.load），修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W13_workorder-fsm.py`
- Notebook 版：`06-Jupyter实训/W13_工单状态机_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。

## 六、四档实测判定表

| 档位 | 可核验判据 | 本周状态 |
|---|---|---|
| A 真实联调通过 | 在真实平台/设备或已批准的机房环境完成端到端联调，有运行日志和验收签认 | 未取得此证据 |
| B 本地模拟通过 | 本地脚本与工程入口可运行，输出与教学预期一致；不代表真实联调 | 当前档位 |
| C 待集成核验 | 仍有跨组件接口、业务指标或现场条件未验收 | 真实平台侧仍待核验 |
| D 失败/无证据 | 运行失败或关键验收证据缺失，应停止声称通过并整改 | 非当前档位 |

本周判定：**B**。依据为本目录`_shots/run.log`中的本地运行结果；该日志仅证明相应教学脚本在记录环境中执行。

## 七、本机工单 HTTP 契约测试

`mock_api.py` 是内存态教学模拟服务，默认监听 `127.0.0.1`；默认端口取自 `config.json.params.mock_api_port`，`--port` 可覆盖。运行 `python -m unittest discover -s tests -v` 可启动临时本机服务，验证建单、重复告警幂等、非法流转、接单、闭环及W12拟接的`GET /api/workorders?status=open`列表契约。测试显式绕过系统代理访问loopback。`main.py`用可控时钟推进2.5小时得到150分钟闭环KPI，不修改已闭环记录。

`/app` 提供本机响应式工单页，使用系统字体回退链和 UTF-8，可在桌面与手机宽度浏览器演示。手机访问须在受控局域网显式指定监听地址，且此服务无鉴权，不能暴露到公网。

该服务无身份鉴权、数据库持久化或跨进程幂等保证，仅供本地演示；真实平台工单接入与上线验收仍需完成认证授权、持久化、事件可靠性、并发和接口契约验证。`main.py` 的本地状态机输出与 `mock_api.py` 的 HTTP 契约是两个独立证据。
