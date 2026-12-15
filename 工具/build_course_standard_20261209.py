import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Any, Sequence
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from pathlib import Path
from io import BytesIO
from copy import deepcopy
from zipfile import ZipFile
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.section import WD_SECTION_START

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "99-审核基准/外部参考归档/02.工业互联网应用专业《电气制图与CAD》课程标准.docx"
OUTPUT = ROOT / "00-课程设计方案/工业互联网应用专业《工业互联网平台应用》课程标准.docx"
src = Document(str(TEMPLATE))
doc = Document()
a = doc.sections[0]
b = src.sections[0]
a.page_width, a.page_height = b.page_width, b.page_height
a.top_margin, a.bottom_margin = b.top_margin, b.bottom_margin
a.left_margin, a.right_margin = b.left_margin, b.right_margin
a.header_distance, a.footer_distance = b.header_distance, b.footer_distance
a.different_first_page_header_footer = True
cover_page_number = OxmlElement("w:pgNumType")
cover_page_number.set(qn("w:start"), "1")
a._sectPr.append(cover_page_number)
footer_p = a.footer.paragraphs[0]
footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer_p._p.append(field)

styles = doc.styles
for name in ("Normal", "Title", "Heading 1", "Heading 2"):
    s = styles[name]
    s.font.name = "方正仿宋_GBK"
    s.font.size = Pt(
        {"Normal": 16, "Title": 30, "Heading 1": 16, "Heading 2": 16}[name]
    )
    s.paragraph_format.line_spacing = src.paragraphs[44].paragraph_format.line_spacing
    if name == "Normal":
        s.paragraph_format.space_after = src.styles[
            "Normal"
        ].paragraph_format.space_after
    if name.startswith("Heading"):
        from docx.shared import RGBColor

        s.font.color.rgb = RGBColor(0, 0, 0)
    s.element.get_or_add_rPr().get_or_add_rFonts().set(
        qn("w:eastAsia"), "方正仿宋_GBK"
    )
for name, size, indent in (("toc 1", 14, 0), ("toc 2", 12, 0.65)):
    s = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    s.base_style = styles["Normal"]
    s.font.name = "方正仿宋_GBK" if name == "toc 1" else "方正楷体_GBK"
    s.font.size = Pt(size)
    s.element.get_or_add_rPr().get_or_add_rFonts().set(
        qn("w:eastAsia"), "方正仿宋_GBK" if name == "toc 1" else "方正楷体_GBK"
    )
    s.paragraph_format.left_indent = Cm(indent)
    s.paragraph_format.space_after = Pt(0)


def para(text: str="", style: str | None=None) -> Any:
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    font_name = {"Heading 1": "方正黑体_GBK", "Heading 2": "方正楷体_GBK"}.get(
        style or "", "方正仿宋_GBK"
    )
    r.font.name = font_name
    r._element.get_or_add_rPr().get_or_add_rFonts().set(
        qn("w:eastAsia"), font_name
    )
    if style in ("Heading 1", "Heading 2"):
        bookmark_id = len(doc.paragraphs) + 100
        start = OxmlElement("w:bookmarkStart")
        start.set(qn("w:id"), str(bookmark_id))
        start.set(qn("w:name"), "h_" + str(bookmark_id))
        end = OxmlElement("w:bookmarkEnd")
        end.set(qn("w:id"), str(bookmark_id))
        p._p.insert(0, start)
        p._p.append(end)
    return p


def table(headers: Sequence[str], rows: Sequence[Sequence[str]], font_size: float=10) -> Any:
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, x in enumerate(headers):
        t.rows[0].cells[i].text = x
    for row in rows:
        c = t.add_row().cells
        for i, x in enumerate(row):
            c[i].text = str(x)
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = Pt(max(font_size + 3, 12))
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    r.font.name = "方正仿宋_GBK"
                    r.font.size = Pt(font_size)
                    r._element.get_or_add_rPr().get_or_add_rFonts().set(
                        qn("w:eastAsia"), "方正仿宋_GBK"
                    )
    for cell in t.rows[0].cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    for row in t.rows:
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
    return t


def match_template_columns(target: Any, template_index: int) -> None:
    target.autofit = False
    source_columns = src.tables[template_index]._tbl.tblGrid.gridCol_lst
    for i, source_column in enumerate(source_columns):
        target.columns[i].width = source_column.w


def match_info_table_cells(target: Any) -> None:
    """复制CAD课程信息表对应行的底纹和段落对齐。"""
    source = src.tables[1]
    row_map = {i: i for i in range(14)}
    for target_row, source_row in row_map.items():
        target.rows[target_row].height = source.rows[source_row].height
        target.rows[target_row].height_rule = source.rows[source_row].height_rule
        for column in range(5):
            cell = target.rows[target_row].cells[column]
            template_cell = source.rows[source_row].cells[column]
            # python-docx 合并单元格会带入空段落，导致原本一行的表头膨胀。
            for empty in list(cell.paragraphs)[1:]:
                if not empty.text.strip():
                    empty._element.getparent().remove(empty._element)
            props = cell._tc.get_or_add_tcPr()
            old_shading = props.find(qn("w:shd"))
            if old_shading is not None:
                props.remove(old_shading)
            shading = template_cell._tc.get_or_add_tcPr().find(qn("w:shd"))
            if shading is not None:
                props.append(deepcopy(shading))
            if cell.paragraphs and template_cell.paragraphs:
                cell.paragraphs[0].alignment = template_cell.paragraphs[0].alignment


with ZipFile(TEMPLATE) as z:
    logo = BytesIO(z.read("word/media/image1.png"))
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(112)
p.paragraph_format.space_after = Pt(43)
p.add_run().add_picture(logo, width=Cm(16.0))
p = para("《工业互联网平台应用》")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.runs[0].font.size = Pt(30)
p.runs[0].font.name = "方正小标宋_GBK"
p.runs[0]._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "方正小标宋_GBK")
p.paragraph_format.space_before = Pt(11)
p = para("课程标准")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.runs[0].font.size = Pt(30)
p.runs[0].font.name = "方正小标宋_GBK"
p.runs[0]._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "方正小标宋_GBK")
p.paragraph_format.space_before = Pt(11)
p.paragraph_format.space_after = Pt(32)
for line in (
    "部    门： 智能控制学院",
    "制    订： 工业互联网应用专业教学团队",
    "课程负责人： 待学院审定",
    "二级学院院长： 待学院审定",
    "制订时间： 2026 年 12 月",
):
    p = para(line)
    p.paragraph_format.space_before = Pt(11)
    p.runs[0].font.size = Pt(18)
    p.runs[0].font.name = "黑体"
    p.runs[0]._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "黑体")
imprint = a.first_page_footer.paragraphs[0]
imprint.alignment = WD_ALIGN_PARAGRAPH.CENTER
imprint_run = imprint.add_run("重庆现代制造职业学院 编印")
imprint_run.font.size = Pt(16)
imprint_run.font.name = "黑体"
imprint_run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "黑体")
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
para("\u200b")  # 模板封面与目录之间保留一页空白页
body_section = doc.add_section(WD_SECTION_START.NEW_PAGE)
template_body_section = src.sections[1]
body_section.page_width = template_body_section.page_width
body_section.page_height = template_body_section.page_height
body_section.top_margin = template_body_section.top_margin
body_section.bottom_margin = template_body_section.bottom_margin
body_section.left_margin = template_body_section.left_margin
body_section.right_margin = template_body_section.right_margin
body_section.header_distance = template_body_section.header_distance
body_section.footer_distance = template_body_section.footer_distance
body_section.different_first_page_header_footer = True
body_page_number = OxmlElement("w:pgNumType")
body_page_number.set(qn("w:fmt"), "numberInDash")
body_page_number.set(qn("w:start"), "1")
body_section._sectPr.append(body_page_number)
for footer in (body_section.first_page_footer, body_section.footer):
    footer.is_linked_to_previous = False
    footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    page_field = OxmlElement("w:fldSimple")
    page_field.set(qn("w:instr"), "PAGE")
    footer.paragraphs[0]._p.append(page_field)
toc_title = para("目 录")
toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
toc_title.runs[0].font.size = Pt(16)
toc_pages = {
    "一、课程概述": 2,
    "（一）课程基本信息": 2,
    "（二）课程性质与定位": 3,
    "（三）课程基本教学理念": 3,
    "（四）对接岗课赛证创": 4,
    "二、教学目标": 5,
    "（一）知识目标": 5,
    "（二）能力目标": 5,
    "（三）素质目标": 6,
    "（四）研究与创新": 6,
    "（五）可持续发展": 7,
    "三、教学内容": 7,
    "（一）教学方式": 7,
    "（二）教学任务与工作内容": 8,
    "四、课程实施保障条件": 10,
    "（一）实训（实习）条件": 10,
    "（二）教学团队": 10,
    "（三）学习资源": 11,
    "五、学习评价": 12,
    "（一）课程评价": 12,
    "（二）通过标准": 12,
}
for heading in (
    "一、课程概述",
    "（一）课程基本信息",
    "（二）课程性质与定位",
    "（三）课程基本教学理念",
    "（四）对接岗课赛证创",
    "二、教学目标",
    "（一）知识目标",
    "（二）能力目标",
    "（三）素质目标",
    "（四）研究与创新",
    "（五）可持续发展",
    "三、教学内容",
    "（一）教学方式",
    "（二）教学任务与工作内容",
    "四、课程实施保障条件",
    "（一）实训（实习）条件",
    "（二）教学团队",
    "（三）学习资源",
    "五、学习评价",
    "（一）课程评价",
    "（二）通过标准",
):
    p = doc.add_paragraph(style="toc 1" if heading[0] in "一二三四五" else "toc 2")
    p.paragraph_format.tab_stops.add_tab_stop(
        Cm(15), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    p.add_run(heading + "\t- " + str(toc_pages[heading]) + " -")
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
para("一、课程概述", "Heading 1")
para(
    "编制依据：工业互联网应用专业人才培养方案；教育部《工业互联网应用专业教学标准（高等职业教育专科）》（2025年修订）；本课程项目制教学方案。"
)
marker = deepcopy(src.tables[0]._tbl)
if "--pdf" in sys.argv:
    spacer_before = doc.add_paragraph()
    spacer_before.paragraph_format.line_spacing = Pt(1)
    spacer_before.paragraph_format.space_after = Pt(0)
    # 仅导出副本适配 Writer，正式稿保留原模板浮动属性。
    for element in marker.xpath("./w:tblPr/w:tblpPr | ./w:tblPr/w:tblBorders"):
        element.getparent().remove(element)
    marker.xpath(".//w:trHeight")[0].set(qn("w:hRule"), "exact")
    doc._element.body.insert_element_before(marker, "w:sectPr")
    spacer = doc.add_paragraph()
    spacer.paragraph_format.line_spacing = Pt(1)
    spacer.paragraph_format.space_after = Pt(0)
para("（一）课程基本信息", "Heading 2")
if "--pdf" not in sys.argv:
    doc._element.body.insert_element_before(marker, "w:sectPr")
info_table = table(
    ["课程代码", "", "B46031017", "开课学院", "智能控制学院"],
    [
        ("课程名称", "", "工业互联网平台应用", "", ""),
        ("面向的职业及岗位", "", "平台实施与运维、设备接入、工业数据应用", "", ""),
        ("学分", "", "5", "总学时", "80"),
        ("理论学时", "", "40", "实习（训）学时", "40"),
        ("本课程与其它课程的关系", "", "", "", ""),
        ("序号", "前续课程", "衔接的知识点、技能点、工具", "", ""),
        ("1", "程序设计基础", "Python与数据处理基础", "", ""),
        ("2", "工业数据采集技术", "MQTT、Modbus与设备点位", "", ""),
        ("3", "网络与通信技术基础", "现场网络与安全隔离基础", "", ""),
        ("序号", "后续课程", "衔接的知识点、技能点、工具", "", ""),
        ("1", "工业边缘计算应用技术", "网关、边缘设备接入与服务治理", "", ""),
        ("2", "工业控制系统安全", "反控鉴权、联锁与安全审计", "", ""),
        ("3", "毕业设计", "系统集成与工程交付", "", ""),
    ],
    font_size=12,
)
match_template_columns(info_table, 1)
for i in range(5):
    info_table.rows[i].cells[0].merge(info_table.rows[i].cells[1])
for i in (1, 2):
    info_table.rows[i].cells[2].merge(info_table.rows[i].cells[4])
info_table.rows[5].cells[0].merge(info_table.rows[5].cells[4])
for i in range(6, len(info_table.rows)):
    info_table.rows[i].cells[2].merge(info_table.rows[i].cells[4])
match_info_table_cells(info_table)
para(
    "教材：王翠凤、刘浪、朱晓红主编《工业互联网平台应用》，高等教育出版社，2024-08，ISBN 978-7-04-061951-5；杜雪飞《工业互联网预测性维护》作延伸参考。课程按贯穿项目实施，不按教材目录逐章讲授。"
)
para("（二）课程性质与定位", "Heading 2")
para(
    "以“启明智造·数控机加车间预测性维护”为贯穿项目，完成平台部署、设备接入、物模型、规则链、时序分析、健康评估、可视化与工单闭环。教学环境采用 ThingsBoard 与 TDengine 的固定版本，模拟设备数据用于教学验证；真实设备接入须经现场安全审批。"
)
para("1.课程性质：本课程是工业互联网应用专业的项目化专业课，面向平台实施、设备接入、数据应用及运维岗位。80学时内以可运行工程与可追溯证据为主要学习成果，教材提供概念和案例支撑，教学进度按岗位任务与项目依赖编排。")
para("2.能力边界：课堂单机或隔离网络部署仅验证功能链与故障排查方法，不等同生产高可用。进入企业现场前须重新完成设备接线审批、账号权限、网络隔离、时钟同步、容量估算、备份恢复与回退评审；真实控制指令不得由模拟演示直接迁移。")
para("（三）课程基本教学理念", "Heading 2")
para(
    "按资讯、计划、决策、实施、检查、评估六步组织每周任务；校内教师负责知识与过程指导，教师依据成果、数据和安全记录验收；企业导师参与时签认。每周5学时按25/25/20/90/25/15分钟安排，合计200分钟；理论与实践按全课程40/40学时核算。"
)
para("1.工学结合：每周以工单式任务启动，学生先确认设备、数据、接口和验收口径，再选择实施路径。教师提供演示环境与故障样例，学生在小组内轮换实施、测试、记录和复核角色；每项成果留版本、参数、时间、运行日志及问题处置记录。")
para("2.理实相融：协议与平台概念在真实运行命令、消息、数据库记录和界面上验证；算法讲授同时说明单位、采样频率、缺失值、设备工况和阈值来源。教学模拟值只服务训练，工程结论须引用现场设备手册、运行基线与授权数据。")
para("3.分层与反馈：基础任务要求全员完成端到端最小链路，进阶任务比较方案与性能，挑战任务围绕异常工况、安全或可移植性改进。每周按六步法提交可复现证据，教师据错误类型给出补练与复测，不以截图代替数据和接口实测。")
para("（四）对接岗课赛证创", "Heading 2")
para(
    "岗位对接平台实施与运维、设备数据应用；课程以16周贯穿任务形成版本化工程；赛项能力对接联调、排错与答辩；证书能力对接工业互联网实施运维和预测性维护；创新成果为设备健康服务原型。各项以部署记录、运行日志、任务单和演示材料核验。"
)
para("岗位证据分别为：部署拓扑与故障恢复记录、设备点位和物模型映射、遥测与告警的消息链、时序数据质量报告、评分或异常检测的输入输出、工单状态流转和交付答辩。赛证对接以现行赛项和证书标准中的可核对能力点为准，不将本课程证书训练表述为获得证书。")
para("二、教学目标", "Heading 1")
for title, body in [
    (
        "（一）知识目标",
        "理解边缘、网络、平台、应用部署层次与 IaaS/PaaS/SaaS 服务层次；掌握 MQTT/Modbus、物模型、规则链、时序数据、健康评分与异常检测的适用边界。",
    ),
    (
        "（二）能力目标",
        "能在隔离实训环境部署平台并接入模拟机床；完成遥测、告警、看板与工单的端到端联调；能解释清洗规则、阈值、健康分与异常结果，并提交复现证据。",
    ),
    (
        "（三）素质目标",
        "形成工业数据可信、最小权限、变更留痕、现场安全与团队交付意识。",
    ),
    (
        "（四）研究与创新",
        "能比较不同平台及教材案例的部署、协议和数据模型，提出有证据的改进方案。",
    ),
    (
        "（五）可持续发展",
        "具备版本迁移、接口替换、运行监测和故障复盘能力；能区分教学拓扑与生产多节点架构。",
    ),
]:
    para(title, "Heading 2")
    para(body)
    if title == "（一）知识目标":
        para("1.解释边缘采集、消息传输、平台存储、规则处理与应用展示的职责和故障传播路径；能够区分设备协议、传输协议和平台 API。")
        para("2.说明时序数据的时间戳、标签、采样、聚合、缺失与异常处理原则；能解释健康分的权重、定标与阈值敏感性，识别模拟数据和现场数据的证据等级。")
        para("3.理解账号权限、令牌、网络隔离、备份、监控和变更回退对工业现场的影响；区分课程单机拓扑与可水平扩展部署。")
    elif title == "（二）能力目标":
        para("1.依据部署清单安装和验证平台，记录版本、镜像、端口、账号权限及恢复步骤；在隔离环境中模拟 MQTT/Modbus 设备接入，并用消息与数据库记录交叉核验。")
        para("2.设计设备属性、事件与服务，配置带防抖的规则链；能够用可复现的输入触发告警，追踪工单创建、确认、处置与关闭，识别重复事件和错误状态迁移。")
        para("3.对一周机床遥测执行清洗、聚合与分级，提交缺失、量程外和停机数据的分类统计；按实验记录说明参数变化对结果的影响，不以离线基准替代现场验收。")
        para("4.完成看板与接口联调，按既定验收项给出成功、失败和未验证证据，能够定位至少一个跨组件故障并提出回退方案。")
    elif title == "（三）素质目标":
        para("1.遵守工业现场授权、设备联锁和数据安全要求；不共享生产令牌、不连接未经批准的设备、不伪造日志、截图或签认。")
        para("2.以可追溯记录和双人复核完成小组交付，能够清晰报告风险、未验证项与后续处理责任；尊重企业数据保密边界。")
    elif title == "（四）研究与创新":
        para("围绕协议适配、时序压缩、告警误报或健康度定标提出一个改进假设，给出对照实验、输入范围、评价指标和失败条件。创新加分以可复现改进与成本权衡为据，不以增加技术名词或界面效果为据。")
    elif title == "（五）可持续发展":
        para("每学期复核平台和教材版本、设备协议与数据规范。学生能够从服务依赖、容量、备份恢复和安全边界解释由教学拓扑迁移到多节点部署的前置条件；对未完成的真实平台联调作明确标识。")
para("三、教学内容", "Heading 1")
para("（一）教学方式", "Heading 2")
para(
    "项目制与理实一体教学；16周各5学时，课堂采用六步法，Notebook用于数据/接口验证，工程项目用于验收。教师依据周任务单记录过程与安全证据。"
)
para("1.资讯与计划：教师给出需求、设备和数据边界；学生查阅平台文档、协议与教材，确认字段、单位、时间戳和验收指标，形成资源、分工及风险清单。")
para("2.决策与实施：小组对比至少两种实现或参数方案，记录选择理由；按版本化工程实施，先完成最小链路，再接入告警、分析与应用，不在生产域试运行教学脚本。")
para("3.检查与评估：以接口响应、消息记录、数据库结果、程序输出和现场演示互证；按预期、实测、偏差和复测四栏记录。教师评价技术、规范和协作；企业导师参与时签认。")
para("（二）教学任务与工作内容", "Heading 2")
task_groups = [
    ("W01—02 底座", 10, "平台部署", "部署验收", "账号规范", "TB", "PC"),
    ("W03—04 接入", 10, "协议点位", "遥测核验", "身份规范", "网关", "模拟器"),
    ("W05—06 模型", 10, "属性服务", "反控授权", "联锁规范", "TB", "模拟器"),
    ("W07 告警", 5, "规则防抖", "告警复核", "分级规范", "TB", "模拟器"),
    ("W08—09 时序", 10, "时序清洗", "入库聚合", "质量规范", "TD", "PC"),
    ("W10—11 健康", 10, "评分异常", "结果解释", "数据诚信", "Py", "PC"),
    ("W12—13 应用", 10, "看板工单", "状态闭环", "鉴权规范", "API", "PC"),
    ("W14—16 集成", 15, "接口交付", "联调验收", "安全规范", "TB/Py", "机房"),
]
assert sum(item[1] for item in task_groups) == 80
task_rows = [
    (
        "平台实施与运维" if name.startswith("W01") else "",
        name,
        "六步法",
        knowledge,
        ability,
        "安全留痕",
        standard,
        software,
        hardware,
        f"{hours}学时",
    )
    for name, hours, knowledge, ability, standard, software, hardware in task_groups
]
task_table = table(
    [
        "对接岗位",
        "典型任务",
        "任务流程（或环节）",
        "学习目标",
        "",
        "",
        "",
        "",
        "",
        "教学设计",
    ],
    [
        (
            "",
            "",
            "",
            "知识目标",
            "能力目标",
            "素质目标",
            "标准与规范",
            "软件工具",
            "硬件设备",
            "",
        )
    ]
    + task_rows,
    font_size=11,
)
match_template_columns(task_table, 2)
task_table.cell(0, 3).merge(task_table.cell(0, 8))
for column in range(3):
    task_table.cell(0, column).merge(task_table.cell(1, column))
task_table.cell(2, 0).merge(task_table.cell(9, 0))
for row in task_table.rows[:2]:
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
para("表注：六步法依次为资讯、计划、决策、实施、检查、评估；TB=ThingsBoard，TD=TDengine，Py=Python，PC=计算机。各任务完整协议、设备、标准及验收证据见对应周任务单。")
para(
    "学时归集：16周共80学时，每学时40分钟。每周合堂2学时、分班3学时。合堂均计理论，奇数周分班含1学时理论和2学时实训，偶数周分班3学时均为实训。"
)
para(
    "奇数周分班理论依次讲授选型依据、报文语义、量程依据、迟滞条件、插值边界、异常判读、工单状态和性能指标。八个奇数周共24学时理论、16学时实训，八个偶数周共16学时理论、24学时实训，合计理论40学时、实训40学时。"
)
para("各周细化目标、操作步骤、验收证据与参数见《16周六步法任务单》和版本化工程；本标准以教学任务表规定岗位任务与学时，不重复全文。")
para("任务依赖与阶段门：W01—W04完成平台和设备数据可达；W05—W07完成模型、反控安全和告警；W08—W11完成时序质量、健康分与异常解释；W12—W13形成展示与工单闭环；W14—W16以接口契约、失败注入、验收记录和答辩收束。前一阶段未取得真实接口证据时，后一阶段须标注模拟或离线模式，不得宣称端到端真实集成。")
para("四、课程实施保障条件", "Heading 1")
for title, body in [
    (
        "（一）实训（实习）条件",
        "具备可隔离的计算机实训室、容器运行环境、平台与时序库镜像、教学数据及备份；使用模拟设备完成反控练习，严禁将教学令牌接入真实生产设备。",
    ),
    (
        "（二）教学团队",
        "教师应同时具备工业协议、平台部署、数据分析与职业教育项目教学能力；有企业导师时参与任务评审和安全验收。",
    ),
    (
        "（三）学习资源",
        "使用16周PPT、六步法任务单、学生/教师Notebook、每周Python代码、工程化项目和机试题；王翠凤等《工业互联网平台应用》为主教材，杜雪飞等《工业互联网预测性维护》作延伸参考，工业大数据分析教材作拓展。",
    ),
]:
    para(title, "Heading 2")
    para(body)
    if title == "（一）实训（实习）条件":
        para("1.每组具备可运行课程版本的计算机、隔离网络、容器运行环境、平台和时序库、模拟网关及机床遥测数据；教师提前验证安装包、镜像、磁盘空间、端口和账号额度，准备离线数据与故障演示路径。")
        para("2.实训数据与生产网络分离，最小权限账号按组发放并可撤销；反控只连接批准的模拟终端。实施前备份配置和数据，演示后回收令牌并记录异常。课堂若使用真实设备，另按学校与企业现场规程完成审批、联锁和监护。")
    elif title == "（二）教学团队":
        para("1.主讲教师应具备工业通信、平台部署、Python数据处理与项目教学能力，能够复跑示例、识别现场风险并指导故障定位；实训指导人员须熟悉机房网络、账号和备份恢复。")
        para("2.企业导师参与时提供脱敏岗位任务和验收意见，重点核对协议点位、数据质量、工单流程和安全约束。教师保留最终成绩评定责任，企业材料不得直接包含未授权的生产数据或凭据。")
    elif title == "（三）学习资源":
        para("1.教材用于平台概念、功能和案例对照；教学主线按本标准的八个任务群组织。每周的PPT、Notebook、代码、工程项目、任务单与测试记录应使用相同设备标识、字段单位和评分口径。")
        para("2.课程资源同时提供可编辑文件和嵌入字体的PDF阅读版；以版本号、生成日期和文件清单管理。对手机阅读，应核对表格缩放、图片文字及页脚；编辑版字体替换须在实际使用设备上检查。")
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
para("五、学习评价", "Heading 1")
para("（一）课程评价", "Heading 2")
evaluation_table = table(
    ["评价方式", "评价内容", "所占权重", "评分标准"],
    [
        ("过程评价（平时成绩）", "考勤规范", "10%", "依据签到、操作规范和安全记录核分。"),
        ("", "随堂测评", "10%", "按随堂测评记录计算平均分。"),
        ("", "16周任务单与项目验收", "30%", "逐项核对任务单、运行证据及教师验收记录。"),
        ("考试评价（期末）", "期末机试与答辩", "50%", "机试占总评35%，按A/B卷评分细则计分。答辩占总评15%，按答辩评分细则计分。"),
        ("通过标准", "各项按百分制评分，按上述权重加权求和。总评达到60分且满足下列交付条件。", "", ""),
    ],
    font_size=10.5,
)
match_template_columns(evaluation_table, 3)
evaluation_table.cell(1, 0).merge(evaluation_table.cell(3, 0))
evaluation_table.cell(5, 1).merge(evaluation_table.cell(5, 3))
# 复制实际单元格宽度、底纹和边框，避免仅设置网格时编辑器重排。
for target, original in zip(doc.tables[1:], src.tables[1:], strict=True):
    for row, model in zip(target.rows, original.rows, strict=True):
        for cell, ref in zip(row._tr.tc_lst, model._tr.tc_lst, strict=True):
            assert (cell.grid_span, cell.vMerge) == (ref.grid_span, ref.vMerge)
            cell.replace(cell.tcPr, deepcopy(ref.tcPr))
para("（二）通过标准", "Heading 2")
para(
    "课程总评达到60分且完成期末机试、安全记录与关键任务交付。反控越权、擅接真实生产设备、泄露凭据、伪造运行证据或绕过安全联锁等行为按校规处理；相关任务判零并启动复核。具体扣分与申诉依学校制度执行。"
)
para(
    "质量保障与持续改进：每学期核对平台版本、镜像来源、教材版次和评分闭合；抽样复跑W03、W06、W11、W13、W16，记录学生难点与企业反馈，按变更记录修订。"
)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
if "--pdf" in sys.argv:
    output_dir = ROOT / "10-跨设备阅读版"
    output_dir.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        temporary_doc = Path(tmp) / OUTPUT.name
        doc.save(str(temporary_doc))
        subprocess.run(
            ["soffice", f"-env:UserInstallation={(Path(tmp) / 'profile').as_uri()}",
             "--headless", "--convert-to", "pdf", "--outdir", tmp, str(temporary_doc)],
            check=True, timeout=120,
        )
        from shutil import copyfile
        copyfile(temporary_doc.with_suffix(".pdf"), output_dir / OUTPUT.with_suffix(".pdf").name)
else:
    doc.save(str(OUTPUT))
    print(OUTPUT)
