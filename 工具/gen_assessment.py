# -*- coding: utf-8 -*-
"""生成 04-考核评价：期末机试试题与评分细则 docx + 过程考核评分表 xlsx"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(BASE, "04-考核评价")
os.makedirs(OUTDIR, exist_ok=True)


def font(run, size=10.5, bold=False, cn="宋体", color=None):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def h1(doc, text, size=16):
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    font(r, size, True, "黑体", (0x1E, 0x3A, 0x8A))


def h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    r = p.add_run(text)
    font(r, 13, True, "黑体", (0x1E, 0x3A, 0x8A))


def h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    r = p.add_run(text)
    font(r, 11, True, "黑体", (0x0F, 0x17, 0x2A))


def caption(doc, text):
    """A3 表题注：表 N 连续编号"""
    p = doc.add_paragraph()
    r = p.add_run(text)
    font(r, 10.5, True, "黑体")


def para(doc, text, size=10.5, bold=False, cn="宋体", color=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    font(r, size, bold, cn, color)
    return p


# ================= 0. 试卷源数据区（A/B 卷同构不同参数；评分点与分值结构 20/20/25/25/10 两卷一致） =================
EXAM_META = "课程编码：B46031017 ｜ 考试形式：上机实操（闭卷·独立完成·全程录屏） ｜ 时长：40 分钟 ｜ 满分 100 分（占课程总评 35%）"
EXAM_NOTICE = "考生注意：①平台环境已预启动，模拟器代码位于桌面 workshop/simulator；②所有配置与操作必须在本机完成；③发现作弊该科记零分；④提前完成可申请检查加分。"

PAPERS = [
    {
        "title": "《工业互联网平台应用》期末机试试题（A 卷）",
        "brief": "新进一台磨齿机 CNC-TEST，要求你作为平台实施工程师，在 40 分钟内完成该设备从接入到监控的最小可用链路交付，共 5 项任务：",
        "tasks": [
            (
                "任务 1（20 分）设备创建与接入",
                "① 创建设备 CNC-TEST，机型 VMG300 磨齿机；② 配置 Access Token 接入；③ 用 MQTTX 或模拟器推送 3 条遥测（spindle_speed=4800, vibration=1.85, bearing_temp=61.5；第 3 条 vibration=3.1 用于曲线越限演示，不触发温度告警）。要求：平台最新遥测可见 3 个点位。",
            ),
            (
                "任务 2（20 分）物模型与属性规范",
                "① 为 CNC-TEST 绑定 Device Profile「磨齿机」；② 按《物模型设计表》规范录入 6 个动态属性（单位/量程/阈值注明出处）；③ 静态属性 machine_type=VMG300、rated_current=15.0。要求：属性与遥测键一一对应。",
            ),
            (
                "任务 3（25 分）告警规则配置",
                "① 配置告警规则：bearing_temp ≥ 70 持续 60s，级别 CRITICAL，类型 spindle_overheat；② 配置清除条件 <65 持续 5min（迟滞）；③ 现场演示触发：连续发送 bearing_temp 超过本卷告警阈值的载荷并保持至防抖时长，验证告警 Active。要求：防抖与迟滞参数截图留证。",
            ),
            (
                "任务 4（25 分）可视化曲线",
                "① 在大屏新建曲线组件显示 CNC-TEST 振动遥测；② 叠加 2.8mm/s 恒值线（阈值参考）；③ 组件命名规范（设备名_点位_单位）。要求：曲线实时刷新且阈值线可见。",
            ),
            (
                "任务 5（10 分）工程规范与记录",
                "① 全程命令行/界面操作记录在《机试操作日志》（时间+动作+结果三列）；② 完成后按 6S 恢复工位；③ 提交录屏与日志。",
            ),
        ],
    },
]
# ---- B 卷（备用卷，同构不同参数）：五轴加工中心 CNC-B02 / VMX420 ----
PAPERS.append(
    {
        "title": "《工业互联网平台应用》期末机试试题（B 卷）",
        "brief": "新进一台五轴加工中心 CNC-B02，要求你作为平台实施工程师，在 40 分钟内完成该设备从接入到监控的最小可用链路交付，共 5 项任务：",
        "tasks": [
            (
                "任务 1（20 分）设备创建与接入",
                "① 创建设备 CNC-B02，机型 VMX420 五轴加工中心；② 配置 Access Token 接入；③ 用 MQTTX 或模拟器推送 3 条遥测（spindle_speed=8200, vibration=2.30, bearing_temp=58.6；第 3 条 vibration=4.2 用于曲线越限演示，不触发温度告警）。要求：平台最新遥测可见 3 个点位。",
            ),
            (
                "任务 2（20 分）物模型与属性规范",
                "① 为 CNC-B02 绑定 Device Profile「五轴加工中心」；② 按《物模型设计表》规范录入 6 个动态属性（单位/量程/阈值注明出处）；③ 静态属性 machine_type=VMX420、rated_current=22.0。要求：属性与遥测键一一对应。",
            ),
            (
                "任务 3（25 分）告警规则配置",
                "① 配置告警规则：bearing_temp ≥ 75 持续 90s，级别 CRITICAL，类型 spindle_overheat；② 配置清除条件 <70 持续 5min（迟滞）；③ 现场演示触发：连续发送 bearing_temp 超过本卷告警阈值的载荷并保持至防抖时长，验证告警 Active。要求：防抖与迟滞参数截图留证。",
            ),
            (
                "任务 4（25 分）可视化曲线",
                "场景：车间值班员反馈 CNC-B02 五轴加工中心近期切削振感偏大，需要一块能一眼判读越限的振动趋势看板。① 在大屏新建曲线组件，绑定 CNC-B02 的 vibration 遥测，时间窗取最近 1 小时；② 叠加 2.8mm/s 恒值线作阈值参考，并在组件旁标注判读口径；③ 组件按「设备名_点位_单位」规则命名。要求：曲线随遥测实时刷新、阈值线清晰可见，能向值班员口头说明越限含义。",
            ),
            (
                "任务 5（10 分）工程规范与记录",
                "场景：本次交付纳入启明智造设备科验收归档，记录须可追溯。① 以「时间+动作+结果」三列填写《机试操作日志》，覆盖任务 1~4 的关键操作与异常处理；② 按 6S 标准恢复工位并清点工具量具；③ 录屏与日志打包提交，命名 学号_姓名_机试B.zip。",
            ),
        ],
    }
)

# ================= 1. 期末机试 docx =================
doc = Document()
for s in doc.sections:
    # A10 页面改 A4（210mm×297mm）
    s.page_width = Cm(21.0)
    s.page_height = Cm(29.7)
    s.top_margin = s.bottom_margin = Cm(2.0)
    s.left_margin = s.right_margin = Cm(2.2)
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

for paper in PAPERS:
    h1(doc, paper["title"], 16)
    para(doc, EXAM_META, 10.5, True, "楷体", (0x92, 0x40, 0x0E))
    para(doc, EXAM_NOTICE, 10)
    h2(doc, "任务书（甲方：启明智造设备有限公司）")
    para(doc, paper["brief"])
    for t, c in paper["tasks"]:
        h3(doc, t)
        para(doc, c, 10.5)
        para(doc, "", 6)

h2(doc, "评分细则（百分制，A/B 卷通用）")
para(
    doc,
    "试卷说明：A/B 卷同构换参、任务 4/5 场景差异化——A 卷磨齿机 CNC-TEST/VMG300，B 卷五轴加工中心 CNC-B02/VMX420；任务 1~3 仅换设备与参数，任务 4/5 情境与交付要求措辞差异化；评分点与分值结构 20/20/25/25/10 两卷一致。",
    9.5,
    False,
    "楷体",
    (0x47, 0x55, 0x69),
)
caption(doc, "表 1　期末机试评分细则表（百分制，A/B 卷通用）")
tbl = doc.add_table(rows=1, cols=4)
tbl.style = "Table Grid"
hdr = ["评分项", "分值", "评分点", "扣分规则"]
for j, htxt in enumerate(hdr):
    c = tbl.rows[0].cells[j]
    c.paragraphs[0].text = ""
    r = c.paragraphs[0].add_run(htxt)
    font(r, 10, True)
    tcPr = c._element.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), "DBEAFE")
    tcPr.append(el)
rows = [
    (
        "功能达成",
        60,
        "任务 1~4 各验收点",
        "每失败一项扣该项分值的 50%；核心链路（接入+告警）失败直接不及格",
    ),
    (
        "工程规范",
        25,
        "命名规范/属性出处/操作日志",
        "命名不规范每处扣 2；无出处阈值每处扣 3；无日志扣 10",
    ),
    (
        "效率与时间",
        15,
        "基准分 10（限时 40min 内完成）；30min 内完成 +3；25min 内完成 +5（满分 15，按所达最快档加分、不叠加）",
        "超时每 2min 扣 2（不足 2min 按 2min 计），扣至 0 为止",
    ),
    ("红线", 0, "数据造假/抄袭/误操作他组环境", "任一触发本科目记零分"),
]
for a, b, c_, d in rows:
    row = tbl.add_row()
    for j, v in enumerate([a, b, c_, d]):
        cell = row.cells[j]
        cell.paragraphs[0].text = ""
        r = cell.paragraphs[0].add_run(str(v))
        font(r, 9.5)
para(
    doc,
    "注释（分值映射说明）：任务 1~4 分值合计 90 分（20+20+25+25），评分细则表『功能达成 60 分』按比例折算计入：功能达成得分 = 任务 1~4 实得分 ÷ 90 × 60（四舍五入取整）；即卷面 90 分制映射到百分制中 60 分的功能达成项，另 40 分由工程规范 25 分 + 效率与时间 15 分构成。",
    9,
    False,
    "楷体",
    (0x47, 0x55, 0x69),
)

# ---- A8 效率规则五算例（与 xlsx「机试效率算分」表公式同步） ----
h2(doc, "效率与时间算例（40/35/30/25/42min 五档验证）")
caption(doc, "表 2　效率与时间五算例表（满分 15 分）")
tbl_eff = doc.add_table(rows=1, cols=3)
tbl_eff.style = "Table Grid"
for j, htxt in enumerate(["完成用时", "判定档位", "效率得分"]):
    c = tbl_eff.rows[0].cells[j]
    c.paragraphs[0].text = ""
    r = c.paragraphs[0].add_run(htxt)
    font(r, 10, True)
    tcPr = c._element.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), "DBEAFE")
    tcPr.append(el)
for a, b, c_ in [
    ("40min", "基准档（限时 40min 内完成）", "10"),
    ("35min", "基准档（>30min 且 ≤40min，无加分）", "10"),
    ("30min", "+3 档（≤30min）", "10+3=13"),
    ("25min", "+5 档（≤25min，满分）", "10+5=15"),
    ("42min", "超时 2min，扣 2", "10-2=8"),
]:
    row = tbl_eff.add_row()
    for j, v in enumerate([a, b, c_]):
        cell = row.cells[j]
        cell.paragraphs[0].text = ""
        r = cell.paragraphs[0].add_run(str(v))
        font(r, 9.5)
para(
    doc,
    "算例口径：超时不足 2min 按 2min 计（向上取整 ROUNDUP），扣至 0 为止（如 50min 超时 10min 扣 10→0 分；52min 扣 12 仍记 0 分）。本表与《过程考核评分表.xlsx》「机试效率算分」表公式逐值一致。",
    9,
    False,
    "楷体",
    (0x47, 0x55, 0x69),
)

h2(doc, "答辩评分细则（占课程总评 15%，细则见下表）")
caption(doc, "表 3　答辩评分细则表（占课程总评 15%）")
tbl2 = doc.add_table(rows=1, cols=3)
tbl2.style = "Table Grid"
hdr2 = ["维度", "分值", "评分要点"]
for j, htxt in enumerate(hdr2):
    c = tbl2.rows[0].cells[j]
    c.paragraphs[0].text = ""
    r = c.paragraphs[0].add_run(htxt)
    font(r, 10, True)
    tcPr = c._element.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), "DCFCE7")
    tcPr.append(el)
rows2 = [
    ("技术正确性", 40, "架构讲述无硬伤；数据结论与交付物一致；追问回答技术依据充分"),
    ("完成度", 25, "三流全通证据完整；演示现场可复现；交付物齐全"),
    ("表达与协作", 20, "8 分钟三段式结构清晰；分工讲述真实；PPT 数据页可溯源"),
    ("应变与诚实", 15, "未知问题诚实应对并给改进方向；现场排错表现"),
]
for a, b, c_ in rows2:
    row = tbl2.add_row()
    for j, v in enumerate([a, b, c_]):
        cell = row.cells[j]
        cell.paragraphs[0].text = ""
        r = cell.paragraphs[0].add_run(str(v))
        font(r, 9.5)
# ---- A11 权重闭合声明 ----
para(
    doc,
    "课程总评构成（权重闭合）：过程考核 50%（任务单与验收 30%＋考勤规范 10%＋随堂测评 10%）＋期末机试 35%＋答辩 15%＝100%。任务单与验收占成绩 30%，以《六步法任务单》16 次验收均分承载；签认人须注明模拟甲方或企业导师身份，与任务单封面「任务单即过程考核 30% 的直接证据」口径一致。",
    9.5,
    True,
    "楷体",
    (0x92, 0x40, 0x0E),
)

doc.add_paragraph("任务1—4验收点细分权重（A/B卷通用）", style="Heading 2")
doc.add_paragraph(
    "下表将任务1—4的90分分配到11个可核验点；每点失败按该点分值扣50%。任务原始得分按90分制折算至功能达成60分，采用四舍五入（0.5进位）。实际评分须保留平台状态、录屏或日志证据编号；无证据不得直接按通过录入。"
)
doc.add_paragraph(
    "工程规范25分由教师依据命名、阈值出处、操作日志及工位恢复情况核定；按前表扣分规则记录明细。时间15分依据录屏起止时刻计算。红线由监考认定后清零；核心链路未通过时保留原始分并将最终分封顶59分，同时记录原因。自动评分示例只演示计算，不自动采集平台证据。"
)
acceptance = doc.add_table(rows=1, cols=3)
acceptance.style = "Table Grid"
for j, value in enumerate(("任务", "验收点", "原始分值")):
    acceptance.rows[0].cells[j].text = value
for task, point, points in (
    ("任务1 设备接入", "设备创建", 8),
    ("任务1 设备接入", "3个遥测点位可见", 12),
    ("任务2 物模型", "Profile绑定", 8),
    ("任务2 物模型", "6项动态属性及量程", 8),
    ("任务2 物模型", "静态属性", 4),
    ("任务3 告警规则", "本卷告警阈值与防抖", 10),
    ("任务3 告警规则", "本卷清除阈值与迟滞", 8),
    ("任务3 告警规则", "Active现场证据", 7),
    ("任务4 曲线组件", "曲线绑定与刷新", 12),
    ("任务4 曲线组件", "阈值线", 8),
    ("任务4 曲线组件", "命名规范", 5),
):
    cells = acceptance.add_row().cells
    for cell, value in zip(cells, (task, point, str(points)), strict=True):
        cell.text = value
doc.save(os.path.join(OUTDIR, "期末机试试题与评分细则.docx"))
print("机试试题 docx 完成")

# ================= 2. 过程考核评分表 xlsx =================
wb = Workbook()
thin = Side(style="thin", color="94A3B8")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
hdr_fill = PatternFill("solid", fgColor="1D4ED8")
hdr_font = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
body_font = Font(name="Microsoft YaHei", size=10)

ws = wb.active
ws.title = "过程考核评分表"
ws["A1"] = "《工业互联网平台应用》过程考核评分表（占课程总评 50%）"
ws["A1"].font = Font(name="Microsoft YaHei", size=13, bold=True)
ws.merge_cells("A1:W1")
ws["A2"] = (
    "班级：______ 学期：______ 教师：______   说明：任务单 16 次，每次 100 分制登记（任务单验收占成绩30%；签认人注明角色）；"
    "过程合计(50分)＝任务单均分×30%＋考勤规范(10分)＋随堂测评(10分)，占课程总评 50%；"
    "课程总评＝过程 50%＋期末机试 35%＋答辩 15%＝100%；第 4~11 行为样例数据，正式使用请替换；"
    "评分维度见「评分维度量表」，机试效率算分见「机试效率算分」表"
)
ws["A2"].font = Font(name="Microsoft YaHei", size=9, color="475569")
ws.merge_cells("A2:W2")

# A10 单位统一：计分列一律「分」，权重在说明行表述（T 为 100 分制均分，×30% 折算 30 分）
headers = (
    ["学号", "姓名", "组号"]
    + [f"W{i:02d}任务单" for i in range(1, 17)]
    + ["任务单均分(100分制)", "考勤规范(10分)", "随堂测评(10分)", "过程合计(50分)"]
)
row = 3
for j, h in enumerate(headers, start=1):
    c = ws.cell(row=row, column=j, value=h)
    c.font = hdr_font
    c.fill = hdr_fill
    c.border = border
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
for i in range(8):
    r = row + 1 + i
    ws.cell(row=r, column=1, value=f"2025{i + 1:04d}")
    ws.cell(row=r, column=2, value=f"样例学生{i + 1}")
    ws.cell(row=r, column=3, value=(i // 2) + 1)
    for j in range(4, 20):
        ws.cell(row=r, column=j, value=None)
    # A10 空值保护：未填任何任务单分时 T 显示空；T/U/V 任一为空时 W 显示空（IFERROR 兜底）
    ws.cell(
        row=r,
        column=20,
        value=f'=IFERROR(IF(COUNT(D{r}:S{r})=0,"",ROUND(AVERAGE(D{r}:S{r}),1)),"")',
    )
    ws.cell(
        row=r,
        column=23,
        value=f'=IFERROR(IF(OR(COUNT(D{r}:S{r})<>16,COUNT(U{r}:V{r})<>2,MIN(D{r}:S{r})<0,MAX(D{r}:S{r})>100,MIN(U{r}:V{r})<0,MAX(U{r}:V{r})>10),"",ROUND(T{r}*0.3+U{r}+V{r},1)),"")',
    )
    for j in range(1, 24):
        c = ws.cell(row=r, column=j)
        c.border = border
        c.font = body_font
        c.alignment = Alignment(horizontal="center")
widths = [10, 11, 6] + [9.5] * 16 + [13, 12, 12, 12]
for j, w in enumerate(widths, start=1):
    ws.column_dimensions[chr(64 + j)].width = w
ws.freeze_panes = "D4"
ws["A12"] = (
    "填写说明：D~S 列填 0~100 分；U（考勤规范）与 V（随堂测评）按 10 分制填写；T/W 列公式自动计算（T为已录均分，W须16周及两项平时分齐全且在范围内，缺交核实后填0），请勿手工覆盖；第 4~11 行为样例学生数据，正式使用请替换。"
)
ws["A12"].font = Font(name="Microsoft YaHei", size=9, italic=True, color="666666")
# A10 数据验证：越界即弹错误提示（showErrorMessage=1）
dv1 = DataValidation(
    type="whole",
    operator="between",
    formula1="0",
    formula2="100",
    showErrorMessage=True,
    errorTitle="超出范围",
    error="任务单成绩须为 0~100 的整数",
    showInputMessage=True,
    promptTitle="任务单成绩",
    prompt="填 0~100 的整数",
)
dv1.add("D4:S11")
ws.add_data_validation(dv1)
dv2 = DataValidation(
    type="whole",
    operator="between",
    formula1="0",
    formula2="10",
    showErrorMessage=True,
    errorTitle="超出范围",
    error="考勤规范/随堂测评须为 0~10 的整数",
    showInputMessage=True,
    promptTitle="10 分制",
    prompt="填 0~10 的整数",
)
dv2.add("U4:V11")
ws.add_data_validation(dv2)

ws2 = wb.create_sheet("评分维度量表")
# A2 量表档位与任务单分层验收线同向：未达D（不合格）→D（及格）→C（良好）→B（优秀）
data2 = [
    ["维度", "未达D（不合格）", "D（及格）", "C（良好）", "B（优秀）"],
    [
        "功能达成",
        "关键项失败",
        "核心功能跑通且截图留痕",
        "全部验收项通过且参数留痕完整",
        "一次联调成功且工程文档齐",
    ],
    [
        "工程规范",
        "无规范意识",
        "多处不规范但可运行",
        "个别不规范",
        "命名/注释/日志完全规范",
    ],
    ["排错能力", "全程依赖教师", "协助下解决", "提示下定位", "独立定位并记录排错过程"],
    ["协作贡献", "搭车", "基本参与", "履职完整", "角色履职且有技术输出"],
]
for r_i, row_vals in enumerate(data2, start=1):
    for c_i, v in enumerate(row_vals, start=1):
        c = ws2.cell(row=r_i, column=c_i, value=v)
        c.border = border
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.font = Font(
            name="Microsoft YaHei",
            size=10,
            bold=(r_i == 1),
            color="FFFFFF" if r_i == 1 else "0F172A",
        )
        if r_i == 1:
            c.fill = hdr_fill
for col, w in zip("ABCDE", [12, 30, 28, 26, 24]):
    ws2.column_dimensions[col].width = w

# ---- A8 机试效率算分表（与 docx 评分细则/五算例同步；公式含空值保护与扣至 0 下限） ----
ws3 = wb.create_sheet("机试效率算分")
ws3["A1"] = (
    "期末机试「效率与时间」算分表（满分 15 分，与《期末机试试题与评分细则》docx 同步）"
)
ws3["A1"].font = Font(name="Microsoft YaHei", size=12, bold=True)
ws3.merge_cells("A1:D1")
ws3["A2"] = (
    "规则：基准分 10（限时 40min 内完成）；30min 内完成 +3；25min 内完成 +5（满分 15，按所达最快档加分、不叠加）；"
    "超时每 2min 扣 2（不足 2min 按 2min 计，ROUNDUP 向上取整），扣至 0 为止。"
)
ws3["A2"].font = Font(name="Microsoft YaHei", size=9, color="475569")
ws3.merge_cells("A2:D2")
for j, h in enumerate(
    ["完成用时(min)", "效率得分(15分制)", "算例预期", "校验"], start=1
):
    c = ws3.cell(row=3, column=j, value=h)
    c.font = hdr_font
    c.fill = hdr_fill
    c.border = border
    c.alignment = Alignment(horizontal="center", vertical="center")
EFF_FORMULA = '=IF(A{r}="","",MAX(0,IF(A{r}<=25,15,IF(A{r}<=30,13,IF(A{r}<=40,10,10-2*ROUNDUP((A{r}-40)/2,0))))))'
for i, (t, exp) in enumerate([(40, 10), (35, 10), (30, 13), (25, 15), (42, 8)]):
    r = 4 + i
    ws3.cell(row=r, column=1, value=t)
    ws3.cell(row=r, column=2, value=EFF_FORMULA.format(r=r))
    ws3.cell(row=r, column=3, value=exp)
    ws3.cell(row=r, column=4, value=f'=IF(B{r}="","",IF(B{r}=C{r},"PASS","FAIL"))')
# 第 9 行留空供教师登记真实用时（空值保护→显示空）
ws3.cell(row=9, column=1, value=None)
ws3.cell(row=9, column=2, value=EFF_FORMULA.format(r=9))
for r in range(4, 10):
    for j in range(1, 5):
        c = ws3.cell(row=r, column=j)
        c.border = border
        c.font = body_font
        c.alignment = Alignment(horizontal="center")
for col, w in zip("ABCD", [16, 18, 12, 10]):
    ws3.column_dimensions[col].width = w
dv3 = DataValidation(
    type="whole",
    operator="between",
    formula1="1",
    formula2="180",
    showErrorMessage=True,
    errorTitle="超出范围",
    error="完成用时须为 1~180 的整数（分钟）",
)
dv3.add("A4:A9")
ws3.add_data_validation(dv3)

wb.save(os.path.join(OUTDIR, "过程考核评分表.xlsx"))
print("过程考核评分表 xlsx 完成")
