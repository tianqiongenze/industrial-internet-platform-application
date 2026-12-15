# PPT 链修复规格（Wave-2 · 代理 D · 待代码链 B 完成后派发）

> 所有权（写）：工具/lessons_data.py、工具/ppt_generator.py、工具/gen_ppt_assets.py、02-授课PPT/*、05-PPT素材图/p*.png、99-审核基准/备份/round5/D/*、审核报告/round5/修复日志-D.md。
> 只读：其他一切。前置依赖：B 已完成 analysis（02_health_score clip/fig-02、03 退化起点标注、fig-03）——D 重出资产前确认 B 日志已记录分析链重跑且基准线不变。
> 铁律：改源→跑脚本→全量重出；改二进制前备份 round5/D/；基准线数字与40分钟口径不改；解释器 /opt/anaconda3/envs/pp03/bin/python。

## 修复项
D1【H1·high】W11 deck 内嵌 image2.png 为旧版（94%），与 p14-iforest-real.png（97%，md5 797abb16…）不一致。根因：deck 构建早于资产重出。修复：按 README:49 顺序先 gen_ppt_assets.py 后 ppt_generator.py 全量重出 16 deck；重出后断言每个 deck 内嵌媒体哈希均能在资产库找到匹配（NO-MATCH=0）；在 ppt_generator.py 加"内嵌媒体哈希必须与资产库一致否则报错"门禁。
D2【H5·high】lessons_data.py:1468 W16"本周 8 学时全实操"与 16×5=80 冲突。改为"本周 5 学时（理实一体）：机试（限时完成指定链路）+ 答辩（项目演示与问辩）。成绩现场公布，交付物归档入库。"核对 W16 hours 字段=5；与设计方案"理论40=16×2+答辩宣讲2+W14-15理论讲授6"一致。grep 全包"8 学时/8学时"残留=0（限 D 产物）。
D3【M5】W15 压测参数同课矛盾：S3"3设备×5s×30min" vs S6/S16"1s高频×30min"。统一为"3 设备 × 5s 周期 × 30min"（与 07/W15 脚本负载模型一致），改 lessons_data W15 相应文案。
D4【M7 文案】W13 承诺 Mock 工单 API：B 已新增 08/W13-workorder-fsm/mock_api.py。lessons_data W13 资讯/实施文案补引用路径"08-工程化项目/W13-workorder-fsm/mock_api.py（stdlib http.server，可部署）"。
D5【M8·high美工】PPT 正文 12-13pt 偏小。ppt_generator.py 字号常量提升：正文≥16pt（bullets 默认 16、图侧栏≥14→尽量16）、标题≥24、封面≥36；设单页密度门禁（要点≤6）。重出后抽查 W11 <16pt run 占比<15%。注意提字号后检查文本框不溢出（必要时精简文案或增页，保持每课≥20页）。
D6【M15】ISO 10816→ISO 20816-3:2022 替代标注：gen_ppt_assets.py p14/p15 图例 + lessons_data W05/W10 引用处加"ISO 10816-3:2009（已由 ISO 20816-3:2022 替代）"。2.8mm/s 数值不改。来源 iso.org/standard/78311.html。
D7【M10】fig-02 阈值标注被曲线遮挡：gen_ppt_assets.py（或 B 的 02_health_score fig）调整阈值标注位置/透明度避免遮挡；p13 标签遮挡同理。
D8【low】W03 振动带宽双口径互链（标称带1.3~2.0 vs 含噪声判定阈2.2 加互链说明）；W01"4类平台"分类标注（按工信部综合型/特色型/专业型或课程实际分类，注明分类依据）；W05 slide6"静态台账→TAGS"映射精确化。
D9【low】W13-16 补演讲者备注（notes_slide）；p02-six-steps 孤儿资产嵌入相关 deck；p15 双面板时间轴一致。
D10【low】lessons_data/README 阈值"0.59"→"0.599"（README 由 C 负责，D 只管 lessons_data 内若有）。

## 重出与验证
1. cd 工具 && /opt/anaconda3/envs/pp03/bin/python gen_ppt_assets.py && /opt/anaconda3/envs/pp03/bin/python ppt_generator.py（顺序不可逆）。
2. 断言：16 deck 各≥20页；每 deck 内嵌媒体哈希∈资产库哈希集（NO-MATCH=0）；W11 无94%；W11 <16pt占比<15%；lessons_data 无"8学时"；ISO20816 命中；W15 压测统一5s。
3. 渲染抽查：soffice 转 W11/W05 PDF→pdftoppm 抽 3 页 Read 看字号/无溢出。
4. 每项改前实测→源改动→重出命令→改后断言写入 修复日志-D.md。

## 汇报
≤300字：完成项、关键断言实测值、字号门禁结果、未完成项及原因。