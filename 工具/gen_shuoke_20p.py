# -*- coding: utf-8 -*-
"""生成《工业互联网平台应用》国赛 8 分钟限时精品说课 PPT（20 页）。

统一工业蓝 VI、原生表格、高清工程图/波形图/增值实证图嵌入、每页完整演讲逐字备注。
"""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "05-PPT素材图"
EVAL_CHARTS = ROOT / "04-考核评价" / "charts"
OUT_PPTX = ROOT / "09-整体说课PPT" / "工业互联网平台应用-国赛8分钟精品说课（20页）.pptx"

# 工业蓝 VI 色板
NAVY = RGBColor(0x0F, 0x2B, 0x5B)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
SKY = RGBColor(0xE0, 0xF2, 0xFE)
EMERALD = RGBColor(0x05, 0x96, 0x69)
AMBER = RGBColor(0xD9, 0x77, 0x06)
RED = RGBColor(0xDC, 0x26, 0x26)
SLATE = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
BG = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
FONT = "Microsoft YaHei"


def set_notes(slide, text: str) -> None:
    ns = slide.notes_slide
    ns.notes_text_frame.text = text.strip()


def add_bg(slide, color: RGBColor) -> None:
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()


def add_header(slide, section: str, title: str, page_no: int) -> None:
    add_bg(slide, BG)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = AMBER
    accent.line.fill.background()

    # Section pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(0.22), Inches(2.2), Inches(0.5))
    pill.fill.solid()
    pill.fill.fore_color.rgb = BLUE
    pill.line.fill.background()
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.text = section
    pp.alignment = PP_ALIGN.CENTER
    pp.font.name = FONT
    pp.font.size = Pt(14)
    pp.font.bold = True
    pp.font.color.rgb = WHITE

    # Slide title
    tb = slide.shapes.add_textbox(Inches(2.8), Inches(0.18), Inches(9.2), Inches(0.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = WHITE

    # Page footer
    ft = slide.shapes.add_textbox(Inches(0.45), Inches(7.05), Inches(12.43), Inches(0.35))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"重庆现代制造职业学院 智能控制学院  |  《工业互联网平台应用》国赛 8 分钟精品说课    {page_no:02d} / 20"
    fp.alignment = PP_ALIGN.RIGHT
    fp.font.name = FONT
    fp.font.size = Pt(14)
    fp.font.color.rgb = MUTED


def add_card(slide, left: float, top: float, w: float, h: float, title: str, lines: list[str],
             accent: RGBColor = BLUE, fill: RGBColor = WHITE) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = BORDER
    box.line.width = Pt(1.2)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.16), Inches(w - 0.36), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT
    p0.font.size = Pt(17)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(6)

    for ln in lines:
        p = tf.add_paragraph()
        p.text = ln
        p.font.name = FONT
        p.font.size = Pt(14.5)
        p.font.color.rgb = SLATE
        p.space_after = Pt(4)


def add_table(slide, left: float, top: float, w: float, h: float, headers: list[str], rows: list[list[str]],
              col_widths: list[float] | None = None) -> None:
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(w), Inches(h))
    tbl = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.alignment = PP_ALIGN.CENTER
        p.font.name = FONT
        p.font.size = Pt(14.5)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, r_data in enumerate(rows, 1):
        bg = WHITE if r_idx % 2 == 1 else RGBColor(0xF1, 0xF5, 0xF9)
        for c_idx, val in enumerate(r_data):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.CENTER if c_idx == 0 else PP_ALIGN.LEFT
            p.font.name = FONT
            p.font.size = Pt(14)
            p.font.bold = (c_idx == 0)
            p.font.color.rgb = SLATE


def build() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ── P01 封面（深海工业蓝） ──
    s1 = prs.slides.add_slide(blank)
    add_bg(s1, NAVY)
    band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.7), Inches(13.333), Inches(0.08))
    band.fill.solid()
    band.fill.fore_color.rgb = AMBER
    band.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.3), Inches(11.5), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "《工业互联网平台应用》"
    p.font.name = FONT
    p.font.size = Pt(46)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = "双平台底座 · 六步法贯通 · 预测性维护全链路实战"
    p2.font.name = FONT
    p2.font.size = Pt(24)
    p2.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    p2.space_before = Pt(14)

    p3 = tf.add_paragraph()
    p3.text = "全国职业院校教学能力大赛 8 分钟精品说课（20 页精华版）"
    p3.font.name = FONT
    p3.font.size = Pt(18)
    p3.font.bold = True
    p3.font.color.rgb = RGBColor(0xFD, 0xE6, 0x8A)
    p3.space_before = Pt(24)

    info = s1.shapes.add_textbox(Inches(0.9), Inches(6.0), Inches(11.5), Inches(1.1))
    itf = info.text_frame
    ip = itf.paragraphs[0]
    ip.text = "课程代码：B46031017  |  80 学时（理 40 / 实 40）  |  5 学分  |  第 4 学期专业核心必修"
    ip.font.name = FONT
    ip.font.size = Pt(15)
    ip.font.color.rgb = WHITE
    ip2 = itf.add_paragraph()
    ip2.text = "开课单位：重庆现代制造职业学院 智能控制学院  |  贯穿项目：启明智造·数控机加车间预测性维护"
    ip2.font.name = FONT
    ip2.font.size = Pt(15)
    ip2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    ip2.space_before = Pt(6)
    set_notes(s1, "【0:00-0:20｜开场】各位评委专家好！今天我说课的课程是重庆现代制造职业学院智能控制学院的《工业互联网平台应用》，代码B46031017，80学时5学分。接下来我用8分钟，围绕课程定位、双平台重构、六步法实施与增值实证四个维度向各位汇报。")

    # ── P02 目录导航 ──
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "整体框架", "8 分钟汇报主线：痛点破局 → 工程重构 → 六步实施 → 实证成效", 2)
    add_card(s2, 0.55, 1.35, 2.9, 5.2, "01 课程定位与痛点", ["• 460310 专业核心枢纽课", "• 对接国赛与双 1+X 证书", "• 破解机房、协议、学情三痛点", "• P03 – P05（约 1.5 分钟）"], BLUE)
    add_card(s2, 3.65, 1.35, 2.9, 5.2, "02 贯穿项目与双底座", ["• 启明智造预测性维护总案", "• 双路南向接入正确拓扑", "• ThingsBoard + TDengine", "• P06 – P10（约 2.0 分钟）"], EMERALD)
    add_card(s2, 6.75, 1.35, 2.9, 5.2, "03 六步法与分层实训", ["• 德国双元制六步法闭环", "• 16 周 D/C/B/A 真挖空", "• 规则链直连工单与 AI 预警", "• P11 – P15（约 2.5 分钟）"], AMBER)
    add_card(s2, 9.85, 1.35, 2.9, 5.2, "04 思政评价与持续改进", ["• 4 大思政主线 16 周全覆盖", "• 六维能力三阶段采集方案", "• 班级成效待真实数据验证", "• P16 – P20（约 2.0 分钟）"], NAVY)
    set_notes(s2, "【0:20-0:40】本次汇报紧扣四个板块：课程定位、贯穿工程、六步法分层实训、课程思政与增值评价采集设计。当前无真实班级前中后测数据，不报告教学增值结果。")

    # ── P03 课程定位与岗课赛证融通 ──
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "01 课程定位", "承前启后的专业核心枢纽课：精准对接“岗—课—赛—证”", 3)
    add_table(
        s3, 0.55, 1.35, 12.23, 4.9,
        ["融通维度", "对接标准与产业需求", "本课程核心教学落点"],
        [
            ["对接岗位", "工业互联网平台实施工程师 / 平台运维工程师", "聚焦设备接入、物模型建模、规则告警、时序分析与大屏交付"],
            ["承接先修", "PLC、传感器、Linux、Python、数据库", "复盘 OT 点位识读，把增量聚焦在 IT 平台侧系统集成能力"],
            ["对接国赛", "全国职业院校技能大赛“工业互联网集成应用”", "ThingsBoard + MQTT + 规则链 + 大屏技术栈 100% 同构"],
            ["对接 1+X", "徐工信息《实施与运维》/ 工联《预测性维护》", "模块二至六映射证书考核点；模拟考核与真实获证结果待核"],
        ],
        [2.0, 4.6, 5.63],
    )
    set_notes(s3, "【0:40-1:05】本课程开设在第4学期，是承接PLC、数据库等先修课，向上支撑毕业设计与岗位实习的枢纽课。我们紧扣平台实施与运维岗位，将国赛技术栈和徐工信息、工联两项1+X证书标准直接融入模块二到模块六。")

    # ── P04 真实学情与三大痛点 ──
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "01 痛点诊断", "直面高职教学三大真痛点，精准提出工程化破局思路", 4)
    add_card(s4, 0.55, 1.35, 3.9, 5.2, "痛点① 机房硬件与网络受限", [
        "• 真实 CNC/PLC 造价高、工位少",
        "• 普通 8GB 机房跑双平台极易 OOM",
        "• 机房内网隔离，外网拉镜像困难",
        "→ 破局：双路软仿真 + JAVA_OPTS 限幅 + 离线镜像包 & 纯 Python 兜底"
    ], RED)
    add_card(s4, 4.72, 1.35, 3.9, 5.2, "痛点② 教材与工程标准脱节", [
        "• 传统实训停留在截图点点点",
        "• 忽视 MQTT 时间戳与 Modbus 倍率细节",
        "• 学生写完脚本即止步，缺工程闭环",
        "→ 破局：对标官方协议规范 + 容器内工单服务 + 12 项 E2E 自动化契约测试"
    ], AMBER)
    add_card(s4, 8.88, 1.35, 3.9, 5.2, "痛点③ 实训分层不足与学情差异", [
        "• 学生先修差异须在 W01 前测中核实",
        "• 传统实验指导书易“一路运行抄完”",
        "• 缺乏持续过程留痕与客观增值评估",
        "→ 破局：16 周 D/C/B/A 四级任务 + 六步法互检 + 三阶段采集"
    ], BLUE)
    set_notes(s4, "【1:05-1:35】针对高职教学的三大真痛点：机房8GB内存易卡死、传统实训与工业协议规范脱节、学生基础分化严重，我们分别给出了软硬解耦与内存限幅、E2E契约测试闭环、以及D/C/B/A四级真挖空的精准破局方案。")

    # ── P05 三维教学目标 ──
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "01 教学目标", "知识—技能—素养三维协同，对齐工业现场交付红线", 5)
    add_card(s5, 0.55, 1.35, 3.9, 5.2, "知识目标（懂原理）", [
        "• 掌握工业互联网边—平—用三层架构",
        "• 辨析 MQTT 嵌套载荷与 Modbus 4x 量纲",
        "• 理解物模型三要素与规则链防抖迟滞",
        "• 掌握 TDengine 超级表与孤立森林原理"
    ], BLUE)
    add_card(s5, 4.72, 1.35, 3.9, 5.2, "技能目标（能交付）", [
        "• 独立完成 Docker 双平台 + 工单服务部署",
        "• 跑通 CNC 直连与 PLC 经网关双路采集",
        "• 编写清洗、健康度评分与异常检测链路",
        "• 交付 3 秒看懂的监控大屏与工单闭环"
    ], EMERALD)
    add_card(s5, 8.88, 1.35, 3.9, 5.2, "素养目标（守红线）", [
        "• 自主可控：树立国产基础软件技术自信",
        "• 安全底线：零硬编码密钥、反控二次确认",
        "• 工匠精神：坚持三方点位与量纲核对",
        "• 科学诚信：客观披露算法局限，不造假"
    ], NAVY)
    set_notes(s5, "【1:35-1:55】围绕岗位能力画像，我们确立了知识懂原理、技能能交付、素养守红线的三维目标，特别强调把协议标准、量纲准确、工控安全与数据诚信写进每一周的验收标准。")

    # ── P06 贯穿项目总案与双路架构图 ──
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "02 贯穿项目", "一个项目贯通 16 周：启明智造·数控机加车间预测性维护", 6)
    s6.shapes.add_picture(str(ASSETS / "p04-project-arch.png"), Inches(0.55), Inches(1.18), width=Inches(12.2))
    set_notes(s6, "【1:55-2:25】全课程以“启明智造数控机加车间预测性维护”为唯一贯穿项目。请各位专家看这张双路南向架构图：CNC-01到03主设备通过MQTT 1883直连ThingsBoard，车间公共辅控点走PLC Modbus 5020经工业网关上云，严格区分双路拓扑，下游直连TDengine时序库与容器内工单服务。")

    # ── P07 16 周 8 里程碑地图 ──
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "02 内容重构", "七大模块 × 16 周工程进度：8 个里程碑，每周一交付", 7)
    s7.shapes.add_picture(str(ASSETS / "p03-16w-map.png"), Inches(0.6), Inches(1.22), width=Inches(12.1))
    add_card(s7, 0.6, 5.55, 12.1, 1.3, "校企协同与软硬解耦策略", [
        "• 日常机房通过软仿真底座全员单机可练；实训室与企业现场无缝切换实体网关/PLC 台架，零流程差异。"
    ], BLUE, SKY)
    set_notes(s7, "【2:25-2:48】我们将80学时重构为7大模块、8个工程里程碑：从W01-02搭建底座，到南向双路接入、物模型反控、规则告警、TDengine分析、大屏工单，最后W14-16综合集成答辩，做到每周都有可验收的工程产物。")

    # ── P08 高工级工程细节打磨 ──
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "02 工程底座", "对标教授级高工标准：4 项核心工程细节全量闭环", 8)
    add_table(
        s8, 0.55, 1.35, 12.23, 5.1,
        ["工程子系统", "典型教学隐患", "本课程高工级标准化实现", "自动化验证"],
        [
            ["MQTT 遥测协议", "将 ts 与遥测键平铺，平台误存属性", "严格遵循 ThingsBoard {" + '"ts": ms, "values": {...}' + "} 嵌套规范", "pytest 契约全绿"],
            ["Modbus 寄存器", "40003 气压 640 除以 10 仅 0.064 MPa", "寄存器 6400 按 kPa×10 解码还原 640.0 kPa (0.64 MPa)", "50 帧均值断言"],
            ["规则链工单联动", "容器内无法访问宿主机 127.0.0.1", "Compose 内置 workshop-app:18080 + alarm_id 幂等去重", "HTTP 全生命周期"],
            ["8GB 机房落地", "双平台默认内存易 OOM、断网难装", "JAVA_OPTS=-Xms512m -Xmx1024m + 离线镜像包 + Python 兜底", "低配机房可跑"],
        ],
        [2.0, 3.2, 4.83, 2.2],
    )
    set_notes(s8, "【2:48-3:18】为了让学生学到真本事，我们对贯穿工程做了4项高工级闭环打磨：修正MQTT标准嵌套时间戳、严格还原0.64MPa标准气源压力、在Compose内集成轻量级工单服务确保规则链100%可达，并配置JAVA_OPTS限幅与离线兜底方案，12项自动化测试全部通过。")

    # ── P09 规则引擎与工单状态机闭环 ──
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "02 核心闭环", "告警不刷屏、工单不丢失：防抖迟滞规则链 + 状态机闭环", 9)
    s9.shapes.add_picture(str(ASSETS / "p07-rulechain.png"), Inches(0.55), Inches(1.22), width=Inches(12.2))
    add_card(s9, 0.55, 5.45, 12.2, 1.4, "容器内真实工单接口（workshop_app/app.py，零第三方依赖）", [
        "• POST http://workshop-app:18080/api/workorders  →  基于 alarm_id 幂等建单，SQLite 持久化",
        "• 状态机严格校验：CREATED → DISPATCHED → IN_PROGRESS → RESOLVED → CLOSED，杜绝非法跨态流转"
    ], AMBER, WHITE)
    set_notes(s9, "【3:18-3:42】这是模块三与模块六的联动核心：轴承温度超过70℃持续60秒才触发CRITICAL告警，低于65℃持续5分钟才清除，用迟滞回差消除告警风暴；同时直连容器内workshop-app接口实现幂等建单与全生命周期闭环。")

    # ── P10 数据分析与 AI 预测性维护真跑实证 ──
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "02 AI 实战", "7 天 30,240 行真实波形：健康度评分与手写孤立森林预警", 10)
    s10.shapes.add_picture(str(ASSETS / "p13-health-real.png"), Inches(0.5), Inches(1.3), width=Inches(6.05))
    s10.shapes.add_picture(str(ASSETS / "p14-iforest-real.png"), Inches(6.75), Inches(1.3), width=Inches(6.05))
    add_card(s10, 0.5, 5.55, 12.3, 1.3, "科学诚实的数据结论（W10–W11 课堂真实基准线）", [
        "• CNC-01 健康度 92.7 / CNC-03 95.0，退化机台 CNC-02 跌至 35.1 分，精准定位主轴轴承劣化趋势。",
        "• 纯 NumPy 手写 100 棵孤立树：检出 33 异常点，精确率 97.0%、召回率 10.2%（客观对比 3σ 法，培养科学诚信）。"
    ], BLUE, SKY)
    set_notes(s10, "【3:42-4:10】在数据分析模块，学生基于7天30240行遥测数据完成清洗、三维劣化度健康评分与纯NumPy手写孤立森林。左图清晰捕捉CNC-02跌至35.1分的退化曲线；右图不仅呈现97%的高精确率，更客观披露10.2%的召回率局限，破除AI万能论。")

    # ── P11 德国双元制六步教学法 ──
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "03 教学实施", "行动导向六步教学法：16 周循环 16 次，锤炼工程职业本能", 11)
    s11.shapes.add_picture(str(ASSETS / "p02-six-steps.png"), Inches(0.9), Inches(1.18), width=Inches(11.5))
    set_notes(s11, "【4:10-4:35】在课堂实施上，我们严格践行德国双元制行动导向六步教学法：资讯、计划、决策、实施、检查、评估。教师不剧透、决策必留痕、验收对标准，16周循环16次，让高职学生把“接单—干活—交验”变成职业本能。")

    # ── P12 典型课例剖析（W07/W11） ──
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "03 课例示范", "典型课例实录（5 学时连排 200min）：资讯到评估全闭环", 12)
    add_table(
        s12, 0.55, 1.32, 12.23, 5.3,
        ["六步环节", "时长", "教师角色（发包/教练）", "学生工程队行动（1 组长 + 3 实施）", "过程留痕产物"],
        [
            ["① 资讯", "25 min", "发布甲方需求与排错文档索引", "查协议规范、识读 40001~40006 点位表", "信息检索卡"],
            ["② 计划", "25 min", "巡视提示风险点，不直接给答案", "拆解子任务、排布工时与接口契约", "小组施工计划表"],
            ["③ 决策", "20 min", "主持组间 3 分钟方案质疑路演", "论证阈值/权重选型并签字定案", "决策记录（含否决项）"],
            ["④ 实施", "90 min", "巡回排障，分层解锁 D/C/B/A 支架", "动手编码部署、联调 MQTT/规则链/AI", "可运行代码与截图"],
            ["⑤ 检查", "25 min", "发布自动化契约测试与交叉互检单", "自检 + 组间交叉互检，定位量纲/协议错", "验收核对签字单"],
            ["⑥ 评估", "15 min", "点评共性错因，升华思政与迁移", "每组提炼 1 条工程复盘与下周改进项", "复盘记录表"],
        ],
        [1.45, 1.1, 3.1, 4.38, 2.2],
    )
    set_notes(s12, "【4:35-5:00】以每周5学时连排为例，25分钟资讯查手册、25分钟定计划、20分钟路演决策、90分钟核心动手实施、25分钟交叉互检、15分钟复盘评估。每一个环节都有对应的工程留痕产物，真正做到以学生为中心。")

    # ── P13 16 周 Jupyter D/C/B/A 真挖空分层实训 ──
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "03 分层实训", "重构 16 周 Jupyter 学生版：25%–35% 真挖空 × 四级思维梯度", 13)
    add_card(s13, 0.55, 1.35, 2.9, 5.2, "D 级 · 保底填空", [
        "• 面向基础薄弱学生",
        "• 聚焦关键参数、阈值与量纲公式",
        "• 如：40003 气压 ×10 解码、70℃/65℃ 阈值",
        "• 保障 100% 学生能跑通核心链路"
    ], MUTED)
    add_card(s13, 3.65, 1.35, 2.9, 5.2, "C 级 · 核心逻辑", [
        "• 面向全体达标要求",
        "• 独立编写核心业务算法与协议构造",
        "• 如：{" + '"ts","values"' + "} 载荷组装、三维劣化度计算",
        "• 彻底杜绝“一路 Shift+Enter 跑完”"
    ], AMBER)
    add_card(s13, 6.75, 1.35, 2.9, 5.2, "B 级 · 异常处理", [
        "• 面向工程鲁棒性训练",
        "• 编写边界防护、幂等去重与异常拦截",
        "• 如：越权 RPC 拦截、量程外脏值重置",
        "• 锤炼一线平台运维排障硬实力"
    ], BLUE)
    add_card(s13, 9.85, 1.35, 2.9, 5.2, "A 级 · 拓展优化", [
        "• 面向国赛苗子与学有余力者",
        "• 权重灵敏度实验、多算法指标对比",
        "• 如：孤立森林 vs 3σ 精确/召回诊断",
        "• 助力优秀学生直通国赛集训梯队"
    ], EMERALD)
    set_notes(s13, "【5:00-5:25】针对学情分化，我们对16周Jupyter学生版进行了深度重构，将学生版与教师版的代码差异度从原来的2%到6%提升至25%到35%，每份实训均内置D保底、C核心、B异常、A拓展四级TODO梯度，让不同基础的学生都能跳一跳够得着。")

    # ── P14 立体化跨端教学资源体系 ──
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "03 资源生态", "十维立体化颗粒资源库：全流程开源可复现、手机随时学", 14)
    add_table(
        s14, 0.55, 1.35, 12.23, 5.1,
        ["资源模块", "规模与交付形态", "核心特色与使用场景"],
        [
            ["00 课程设计 & 思政库", "课标 + 设计方案 + TOGAF 手册 + 16 周思政案例库", "对齐 2025 级人培，4 大思政主线全覆盖"],
            ["01 贯穿项目完整工程", "Docker Compose + 双模拟器 + workshop-app + 12 项单测", "含 8GB 内存限幅、离线镜像导入与纯 Python 兜底"],
            ["02 授课 PPT & 05 素材", "16 份授课 PPT（352 页）+ 高清素材图", "核心文字≥14pt，PDF字体嵌入；跨端真机仍待验"],
            ["03 任务单 & 04 考核评价", "16 周六步法任务单 + A/B 机试卷 + 增值采集模板", "过程考核公式核验；真实教学成效待采集"],
            ["06-08 代码实训 & 10 跨端", "16 周 D/C/B/A Notebook + 16 套工程项目 + 23 份 PDF/H5", "覆盖从脚本到工程化跃迁，支持平板/手机自适应阅读"],
        ],
        [2.7, 4.7, 4.83],
    )
    set_notes(s14, "【5:25-5:48】目前课程资源含16份共352页周课件、16周分层Notebook和16套工程项目；阅读版提供字体嵌入PDF及课程标准手机阅读页。跨设备真机效果仍待验收。")

    # ── P15 课程思政润物无声 ──
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "04 课程思政", "四大思政主线融入 16 周工程实战：铸魂育人、守牢底线", 15)
    add_card(s15, 0.55, 1.35, 6.0, 2.5, "① 自主可控 · 科技报国（W01 / W08）", [
        "• 引入国产开源时序数据库 TDengine 替代海外同类方案",
        "• 讲述中国基础软件突围历程，厚植智能制造报国情怀"
    ], BLUE)
    add_card(s15, 6.78, 1.35, 6.0, 2.5, "② 安全红线 · 底线思维（W02 / W06 / W15）", [
        "• 严禁 Token 硬编码入源码，默认绑定 127.0.0.1 最小暴露面",
        "• RPC 远程停机强制实施“角色鉴权 + 二次确认 + 审计留痕”"
    ], RED)
    add_card(s15, 0.55, 4.1, 6.0, 2.5, "③ 精益求精 · 工匠精神（W03 / W04 / W05）", [
        "• 以 40003 气压 640 vs 6400 十倍量纲误差为戒，严守三方核对",
        "• 以一字之差的 MQTT 嵌套协议契约，锤炼一丝不苟工程品格"
    ], AMBER)
    add_card(s15, 6.78, 4.1, 6.0, 2.5, "④ 科学诚信 · 协同担当（W09 / W11 / W14）", [
        "• 原始数据不篡改，如实披露孤立森林 10.2% 召回率局限",
        "• 工程队接口契约先行、互检客观公正、工单归零有担当"
    ], EMERALD)
    set_notes(s15, "【5:48-6:15】我们建设了独立的16周课程思政案例库，把国产TDengine自主可控、工控RPC二次确认安全红线、0.64MPa精准量纲工匠精神以及直面算法召回率的科学诚信，自然融入每一次代码评审与项目验收中。")

    # ── P16 增值评价采集设计：六维能力雷达图 ──
    s16 = prs.slides.add_slide(blank)
    add_header(s16, "04 评价设计", "六维能力前—中—后测：统一量规、配对采集", 16)
    s16.shapes.add_picture(str(EVAL_CHARTS / "fig01_value_added_radar.png"), Inches(0.55), Inches(1.18), height=Inches(5.75))
    add_card(s16, 6.75, 1.35, 6.0, 5.4, "教学增值评价采集门禁", [
        "• W01 前测、W08 期中、W16 后测",
        "• 六维使用同一 0–100 分量规",
        "• 逐人匿名编号配对，记录缺测原因",
        "• 保留任务单、原始评分与复核记录",
        "• 等值性核验后再计算差值与区间",
        "• 无真实班级原始数据：暂不报告成效"
    ], BLUE)
    set_notes(s16, "【6:15-6:45】六维能力使用同一评分量规，按匿名学生编号连接前测、期中与后测。当前没有真实逐人评分和配对明细，图表保持空白，不能报告均值增长、效应量或显著性。")

    # ── P17 分层达标统计模板 ──
    s17 = prs.slides.add_slide(blank)
    add_header(s17, "04 评价设计", "D/C/B/A 分层达标：三阶段同口径统计", 17)
    s17.shapes.add_picture(str(EVAL_CHARTS / "fig02_pre_mid_post_progression.png"), Inches(0.45), Inches(1.35), width=Inches(12.4))
    set_notes(s17, "【6:45-7:08】每阶段统计应测、有效和缺测人数，再计算D/C/B/A与及格、优良、优秀率。此页是无数据模板，不能声称班级成绩提升或竞赛入选。")

    # ── P18 特色与创新总结 ──
    s18 = prs.slides.add_slide(blank)
    add_header(s18, "04 特色创新", "三大可复制、可推广的职业教育教学创新点", 18)
    add_card(s18, 0.55, 1.35, 3.9, 5.2, "创新① 双平台轻量化工程底座", [
        "• ThingsBoard + TDengine + workshop-app 一键编排",
        "• 攻克 8GB 高职机房内存与断网部署瓶颈",
        "• 12 项 E2E 自动化契约测试守住工程质量底线"
    ], BLUE)
    add_card(s18, 4.72, 1.35, 3.9, 5.2, "创新② 软硬解耦与四级真挖空", [
        "• 双路软仿真与实体产线台架无缝平滑切换",
        "• 16 周 Jupyter D/C/B/A 25%–35% 真挖空梯度",
        "• 让基础薄弱者保底、让竞赛苗子拔尖"
    ], EMERALD)
    add_card(s18, 8.88, 1.35, 3.9, 5.2, "创新③ 科学诚信导向的思政范式", [
        "• 不回避算法局限，用真实召回率开展科学诚信教育",
        "• 把安全红线、量纲纪律转化为过程考核负面清单",
        "• 实现价值引领与工程交付标准同频共振"
    ], AMBER)
    set_notes(s18, "【7:08-7:32】总结本课程的三大创新：一是适配8GB高职机房的双平台轻量化工程底座；二是软硬解耦叠加16周四级真挖空的精准分层机制；三是以科学诚信与工控红线为核心的工程思政育人范式。")

    # ── P19 教学反思与持续改进 ──
    s19 = prs.slides.add_slide(blank)
    add_header(s19, "04 反思改进", "直面短板、迭代升级：面向国家级精品金课的持续改进路线", 19)
    add_table(
        s19, 0.55, 1.4, 12.23, 4.8,
        ["反思维度", "当前可核对的缺口", "下一教学周期改进措施"],
        [
            ["薄弱知识点", "尚无逐人测评数据，无法判定薄弱维度", "采集 W01/W08/W16 六维成绩；按数据安排微课与排错卡"],
            ["产线真实度", "日常以软仿真为主，企业真实高并发波动体验偏少", "联合重庆本地制造企业引入脱敏产线历史包与实体网关联调日"],
            ["平台演进", "ThingsBoard 3.6.3 教学锁定版向 4.x 演进需平滑衔接", "建立教师机 4.4.x 沙箱演练机制，保持学生端教学稳定与技术前瞻"],
        ],
        [2.2, 4.5, 5.53],
    )
    set_notes(s19, "【7:32-7:50】当前缺口是班级逐人测评和真实企业任务尚未采集，不能断言哪个知识点最薄弱。下一周期按评分证据决定微课与排错支架，并在授权前提下引入脱敏工况。")

    # ── P20 致谢与答辩备查 ──
    s20 = prs.slides.add_slide(blank)
    add_bg(s20, NAVY)
    band2 = s20.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.6), Inches(13.333), Inches(0.08))
    band2.fill.solid()
    band2.fill.fore_color.rgb = AMBER
    band2.line.fill.background()

    tb20 = s20.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(3.2))
    tf20 = tb20.text_frame
    tf20.word_wrap = True
    q1 = tf20.paragraphs[0]
    q1.text = "敬请各位专家批评指正！"
    q1.alignment = PP_ALIGN.CENTER
    q1.font.name = FONT
    q1.font.size = Pt(44)
    q1.font.bold = True
    q1.font.color.rgb = WHITE

    q2 = tf20.add_paragraph()
    q2.text = "《工业互联网平台应用》课程教学团队  ·  重庆现代制造职业学院 智能控制学院"
    q2.alignment = PP_ALIGN.CENTER
    q2.font.name = FONT
    q2.font.size = Pt(20)
    q2.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    q2.space_before = Pt(22)

    q3 = tf20.add_paragraph()
    q3.text = "备查资源库：01-贯穿项目工程（12 项 E2E 测试全绿） | 06-Jupyter 16 周分层实训 | 09-整体说课 54 页全景备查版 | 10-跨设备阅读版"
    q3.alignment = PP_ALIGN.CENTER
    q3.font.name = FONT
    q3.font.size = Pt(14.5)
    q3.font.color.rgb = RGBColor(0xFD, 0xE6, 0x8A)
    q3.space_before = Pt(34)

    set_notes(s20, "【7:50-8:00｜收尾】以上就是《工业互联网平台应用》的8分钟说课汇报，完整54页全景说课版与全套工程实测资源均已备查，敬请各位评委专家批评指正！谢谢！")

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Generated {OUT_PPTX.name}: {len(prs.slides)} slides")


if __name__ == "__main__":
    build()
