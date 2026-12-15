# -*- coding: utf-8 -*-
"""生成《六步法任务单 16 周合订本》docx：每课一节，六步表格 + 学生填写区"""

import os
import sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lessons_data import LESSONS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "03-六步法任务单", "六步法任务单-16周合订本.docx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# ---- A1 分层验收线（及格 D／良好 C／优秀 B）：16 周逐周量化措辞，与各周 task.accept 基准对齐 ----
# 骨架固定：D=核心功能跑通且截图留痕；C=D+参数留痕完整且数据可信；B=C+工程规范文档齐且答辩表述清晰
GRADED_LINES = {
    1: dict(
        D="组织树与角色权限配置跑通（4 张功能截图）",
        C="4 张截图标注完整、账号/角色/权限参数留痕",
        B="《平台调研小报告》含 3 条对比结论且格式规范",
    ),
    2: dict(
        D="两容器 Up 且成功登录 ThingsBoard 租户首页",
        C="docker ps/REST 版本号截图与命令清单留痕、无重启循环数据可信",
        B="部署排错记录含 1 次真实故障的定位与解决过程",
    ),
    3: dict(
        D="平台最新遥测 6 点位持续刷新",
        C="抓包分析表主题/载荷/QoS 齐全、10 分钟无断链日志留痕",
        B="抓包分析表+遥测截图归档规范，能讲清 QoS 选择依据",
    ),
    4: dict(
        D="workshop-plc 最新遥测 6 点位齐全",
        C="3 次轮询读数 240~260 留痕、点位核对单三处一致率 100%",
        B="点位表核对单+重连观察记录完整，能解释断链恢复行为",
    ),
    5: dict(
        D="3 台设备属性与设计表抽查 3 项全对",
        C="静态属性入属性栏、单位/量程/阈值出处逐项留痕",
        B="《物模型设计表单》双签字提交、互检整改全部留痕",
    ),
    6: dict(
        D="正常指令 3 秒内返回 ack=true",
        C="越界限幅/停机二次确认/观察员拒控三类截图留痕",
        B="反控测试记录五要素齐全（签字版），能讲清安全边界",
    ),
    7: dict(
        D="超温持续 60s 告警触发（时间戳可证）",
        C="防抖/迟滞时间戳与告警三态截图留痕、通知到达值班角色",
        B="规则链逻辑图+反证实验记录完整，能解释 duration 的价值",
    ),
    8: dict(
        D="1 超级表 3 子表建立且 SELECT 可读回",
        C="三条查询结果截图、插入数据字段完整留痕",
        B="库表设计说明含「列↔属性」映射表且规范",
    ),
    9: dict(
        D="清洗统计复现基准（振动缺失103/量程外46，温度缺失96/量程外58）",
        C="聚合表 2016 行±2%、参数敏感性实验对比数据留痕",
        B="清洗前后对照图标注病灶位置、实验记录规范",
    ),
    10: dict(
        D="健康度基准复现 92.7/35.1/95.0（±1 分）",
        C="两个实验前后对比数据与一句结论留痕",
        B="健康度曲线三段式解读且数字准确（选做入库可加分）",
    ),
    11: dict(
        D="孤立森林基准复现：检出 33±5 点、精确率≥90%（基准 33 点/97%）",
        C="阈值三组实验与稳态过滤对照数据留痕、种子 42 可复现",
        B="异常检测实验报告含原理图，能脱稿讲「切西瓜」直觉",
    ),
    12: dict(
        D="6 区块组件齐全且数据实时刷新",
        C="阈值线/告警卡片配置截图、3 秒测试外组签字留痕",
        B="大屏 JSON+组件数据源对照表 100% 可追溯",
    ),
    13: dict(
        D="告警 1 分钟内触发建单且工单状态完整流转",
        C="幂等验证截图、闭环率 100% 与 KPI 数据入表留痕",
        B="工单闭环截图+KPI 记录表规范，能讲清幂等设计",
    ),
    14: dict(
        D="接口清单、数据字典与契约表静态核对完成，冲突归零并留档",
        C="逐链路现场联调记录标明通过、失败或待验及对应证据",
        B="部署方案书含架构图、回滚方案与真实平台联调签认",
    ),
    15: dict(
        D="实时、分析、业务三流逐项填写实测值与证据编号，未测项标待验",
        C="故障注入与恢复记录、监控曲线及测试环境版本留痕",
        B="三流全部现场达标并获签认，系统测试报告与彩排问题闭环",
    ),
    16: dict(
        D="机试任务逐项交付，功能证据可供人工核验",
        C="操作日志与交付物清单完整，评分明细可追溯",
        B="答辩数字可溯源且个人复盘完整；正式成绩经教师复核签字",
    ),
}

# ---- A3 六步德文名已随各步标签内联（Informieren/Planen/Entscheiden/Ausführen/Kontrollieren/Bewerten） ----


def font(run, size=10.5, bold=False, cn="宋体", color=None):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def shade(cell, hexcolor):
    tcPr = cell._element.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), hexcolor)
    tcPr.append(el)


def shade_para(p, hexcolor):
    """A5 段落级底纹：用于课后补充/反思填写区（浅黄 FFF2CC）"""
    pPr = p._p.get_or_add_pPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:fill"), hexcolor)
    pPr.append(el)


def cell_text(cell, text, size=10, bold=False, cn="宋体", color=None):
    cell.paragraphs[0].text = ""
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        r = p.add_run(ln)
        font(r, size, bold, cn, color)


doc = Document()
for s in doc.sections:
    s.top_margin = s.bottom_margin = Cm(1.8)
    s.left_margin = s.right_margin = Cm(1.9)
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# ================= 封面 =================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("《工业互联网平台应用》\n德国双元制六步法任务单\n16 周合订本")
font(r, 24, True, "黑体", (0x1E, 0x3A, 0x8A))
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run(
    "贯穿项目：启明智造·数控机加车间预测性维护\n课程编码 B46031017 ｜ 80 学时 ｜ 第 4 学期\n班级：__________  组号：__________  组长：__________"
)
font(r, 12)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run(
    "使用说明：每次课一节。白色区课前/课中填写，浅黄区（⑥评估内「学习反思三问」等课后补充区）课后补充。任务单即过程考核 30% 的直接证据（16次任务单均分占总评30%；签认人注明模拟甲方或企业导师身份），缺交由教师核实后计零。"
)
font(r, 10, False, "楷体", (0x92, 0x40, 0x0E))
doc.add_page_break()

# ================= 每课一节 =================
for L in LESSONS:
    t = L["task"]
    # 标题行
    p = doc.add_paragraph()
    r = p.add_run(f"第 {L['week']:02d} 周任务单　{t['name']}")
    font(r, 15, True, "黑体", (0x1E, 0x3A, 0x8A))
    p = doc.add_paragraph()
    r = p.add_run(
        f"里程碑：{L['milestone']}　｜　组号：______　｜　日期：______　｜　轮值角色：组长____ 接入____ 建模____ 分析____"
    )
    font(r, 9.5, False, "楷体", (0x47, 0x55, 0x69))

    # A6 任务导入：情境引语，融入资讯环节开场，不单独计时（不占分钟，200min 闭合不变）
    p = doc.add_paragraph()
    r = p.add_run("任务导入（情境引语，融入资讯环节开场，不单独计时）：")
    font(r, 10, True, "黑体", (0x92, 0x40, 0x0E))
    r = p.add_run(L["position"])
    font(r, 10, False, "楷体", (0x47, 0x55, 0x69))

    # A3 表题注：表 N 连续编号（表 1~表 16 各周六步表，表 17 尾页教师评分记录表）
    p = doc.add_paragraph()
    r = p.add_run(
        f"表 {L['week']}　第 {L['week']:02d} 周六步法任务单流程表（资讯→计划→决策→实施→检查→评估）"
    )
    font(r, 10.5, True, "黑体")

    tb = doc.add_table(rows=0, cols=2)
    tb.style = "Table Grid"
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = (Cm(2.6), Cm(14.2))

    def add_row(step, content, fill_header=True, header_color="DBEAFE"):
        row = tb.add_row()
        c0, c1 = row.cells
        cell_text(c0, step, 10.5, True, "黑体", (0x1E, 0x3A, 0x8A))
        shade(c0, header_color)
        cell_text(c1, content, 9.5)
        return c1

    # ① 资讯
    info_titles = "；".join(x[0] for x in L["info"])
    add_row(
        "① 资讯\nInformieren\n(25min)",
        f"任务情境：{L['cover_sub']}\n"
        f"核心材料：{info_titles}\n"
        f"资讯问题链（课前/课中填写）：\n"
        f"Q1 本任务要交付的核心成果是什么？\n答：________________________________________\n"
        f"Q2 依赖上一次课的哪些交付物？\n答：________________________________________\n"
        f"Q3 本组预判的最大技术风险是什么？信息源在哪？\n答：________________________________________",
    )

    # ② 计划
    plans = "\n".join(
        f"{chr(65 + i)}：{x.splitlines()[0]}" for i, x in enumerate(L["plan"])
    )
    add_row(
        "② 计划\nPlanen\n(25min)",
        f"候选技术路线：\n{plans}\n\n"
        f"本组计划表（五要素）：\n"
        f"分工（谁）：____________________________________________\n"
        f"任务（做什么）：________________________________________\n"
        f"顺序（先做什么）：______________________________________\n"
        f"工时（多少分钟）：______________________________________\n"
        f"资料（卡住找什么）：____________________________________",
    )

    # ③ 决策（A1 决策结论与理由填写处·答辩必答；A4 教师确认签字栏）
    add_row(
        "③ 决策\nEntscheiden\n(20min)",
        "决策结论与理由填写处（答辩必答）：\n"
        "选定路线：________（A/B/C）\n"
        "三条决策理由：①____________ ②____________ ③____________\n"
        "被否决路线及否决理由：____________________________________\n"
        "风险预判与对策：________________________________________\n"
        "组长签字：________　时间：________\n"
        "教师确认签字：________　日期：________（教师确认后方可进入④实施）",
    )

    # ④ 实施（A7 W11 脚本同源互指）
    steps = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(t["steps"]))
    impl_note = ""
    if L["week"] == 11:
        impl_note = (
            "\n\n脚本同源互指：01-贯穿项目工程/analysis/03_iforest_anomaly.py 与 "
            "07-每周Python代码/W11_iforest-anomaly.py 为同源脚本（随机种子 42；"
            "基准：检出 33 点、精确率 97%，对照 3σ 仅 2 点），两处运行结果一致。"
        )
    add_row(
        "④ 实施\nAusführen\n(90min)",
        f"实施步骤（按序执行，完成打勾）：\n{steps}\n\n"
        f"执行记录（命令/配置要点/遇到的问题）：\n____________________________________________________________\n"
        f"____________________________________________________________{impl_note}",
    )

    # ⑤ 检查（A1 分层验收线 D/C/B；任务单验收占成绩 30%）
    acc = "\n".join(f"☐ {a}" for a in t["accept"])
    g = GRADED_LINES[L["week"]]
    add_row(
        "⑤ 检查\nKontrollieren\n(25min)",
        f"验收标准（逐项自检 + 组间互检）：\n{acc}\n\n"
        f"分层验收线（及格 D／良好 C／优秀 B，教师评分依据）：\n"
        f"D（及格）＝核心功能跑通且截图留痕：{g['D']}\n"
        f"C（良好）＝D＋参数留痕完整且数据可信：{g['C']}\n"
        f"B（优秀）＝C＋工程规范文档齐且答辩表述清晰：{g['B']}\n\n"
        f"自检结论：____________________　互检组：______　互检结论：________________\n"
        f"双签字：自检________　互检________\n\n"
        f"安全规范重申（逐项打勾，一票否决项）：\n"
        f"☐ 断电挂牌操作　☐ 防静电腕带　☐ 设备接地确认　☐ 参数修改前数据备份　☐ 急停按钮在位\n"
        f"安全签字：________\n\n"
        f"任务验收（模拟甲方/企业导师签认；16次任务单均分占总评30%，签认人注明角色）：\n"
        f"功能可用□　参数留痕□　数据可信□　签认：________　日期：________",
    )

    # ⑥ 评估（A2 量表档位与分层验收线同向；A5 反思区浅黄底纹）
    c6 = add_row(
        "⑥ 评估\nBewerten\n(15min)",
        "评价量表（4 维勾选；档位与⑤分层验收线同向：未达D＝不及格，D＝及格，C＝良好，B＝优秀）：\n"
        "功能达成：□未达D 关键失败　□D 核心跑通　□C 全项通过　□B 一次联调成功\n"
        "工程规范：□未达D 无规范　□D 多处不规范但可运行　□C 个别不规范　□B 完全规范\n"
        "排错能力：□未达D 全靠教师　□D 协助解决　□C 提示下定位　□B 独立定位\n"
        "协作贡献：□未达D 搭车　□D 基本参与　□C 履职完整　□B 履职+技术输出\n\n"
        "学习反思三问（课后补充·浅黄区，计入过程分）：\n"
        "Q1 本周最卡的一步与你的解法：________________________________\n"
        "Q2 与企业现场做法的差距在哪：________________________________\n"
        "Q3 下周开工前要提前准备什么：________________________________\n\n"
        "本组一条「下次改进」：______________________________________\n"
        "个人收获一句话：____________________________________________",
    )
    # A5 课后补充/反思填写区：浅黄底纹 FFF2CC（自「学习反思三问」起至单元格末尾）
    in_reflection = False
    for p_ in c6.paragraphs:
        if p_.text.startswith("学习反思三问"):
            in_reflection = True
        if in_reflection:
            shade_para(p_, "FFF2CC")

    # A3 六步环节表末合计行：200min=5×40 计时闭合
    add_row(
        "∑（合计）",
        "200min=5×40（①25＋②25＋③20＋④90＋⑤25＋⑥15，六环节计时闭合；任务导入融入资讯开场不单独计时）",
        header_color="E2E8F0",
    )
    p = doc.add_paragraph()
    r = p.add_run(f"交付物：{t['deliver']}　｜　教师评分：______　评阅人：______")
    font(r, 9.5, True, "楷体", (0x92, 0x40, 0x0E))
    doc.add_page_break()

# ================= 尾页：使用统计 =================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("任务单提交与评分记录表（教师用）")
font(r, 14, True, "黑体", (0x1E, 0x3A, 0x8A))
p = doc.add_paragraph()
r = p.add_run("表 17　任务单提交与评分记录表（教师用，W01~W16）")
font(r, 10.5, True, "黑体")
tb = doc.add_table(rows=1, cols=5)
tb.style = "Table Grid"
hdr = ["周次", "任务单提交", "质量评分(100)", "互检签字", "备注"]
for j, h in enumerate(hdr):
    cell_text(tb.rows[0].cells[j], h, 10, True)
    shade(tb.rows[0].cells[j], "DBEAFE")
for L in LESSONS:
    row = tb.add_row()
    cell_text(row.cells[0], f"W{L['week']:02d}", 9.5, True)
    for j in range(1, 5):
        cell_text(row.cells[j], "", 9.5)

doc.save(OUT)
print("任务单合订本：", OUT)
