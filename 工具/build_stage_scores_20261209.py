"""为16周教学主链生成可复核的阶段评分；不替代逐文件内容终审。"""

import subprocess
import sys
from pathlib import Path

from pptx import Presentation

from lessons_data import LESSONS


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "审核报告/2026-12-09_16周多视角阶段评分与教材映射.md"

# 每项25分：职业教学、工业场景、视觉与跨设备、工程实现。
# 分数为基于本地证据的专家阶段判断；现场接入和移动端尚未实测。
SCORES = [
    (23, 20, 20, 21),
    (22, 20, 20, 21),
    (23, 21, 20, 21),
    (23, 21, 20, 20),
    (23, 20, 20, 21),
    (22, 18, 20, 18),
    (23, 19, 20, 20),
    (22, 16, 20, 15),
    (22, 17, 20, 17),
    (22, 17, 20, 17),
    (21, 16, 20, 17),
    (22, 17, 20, 18),
    (22, 16, 20, 15),
    (19, 13, 20, 13),
    (19, 13, 20, 13),
    (22, 17, 20, 16),
]

# 主教材七项目简称：P1平台认知，P2组织架构，P3项目/资产，P4边缘/云网关，
# P5标识/规则，P6工业数据，P7拓展应用。预测性维护教材六项目用M1~M6。
BOOK = [
    ("P1", "M1"),
    ("P1/P2", "M6"),
    ("P4", "M1/M6"),
    ("P4", "M2/M3/M6"),
    ("P3/P5", "M6"),
    ("P5", "M6"),
    ("P5", "M4/M6"),
    ("P6", "M6"),
    ("P6", "M4"),
    ("P6", "M4"),
    ("P6/P7", "M4/M5"),
    ("P7", "M6"),
    ("P7", "M6"),
    ("P2/P3/P7", "M6"),
    ("P6/P7", "M6"),
    ("P1-P7", "M1-M6"),
]

REASONS = [
    "平台比较有数据任务；三平台案例属于课外比对，真实选型成本需更新。",
    "部署预检已修端口解析；容器真实启动与版本升级尚无本轮验收。",
    "MQTT模拟上云覆盖身份与遥测；现场设备接入仍需授权。",
    "Modbus点位映射有实训证据；真实网关与故障工况未验。",
    "物模型命名/范围校验可复跑；平台侧模型版本治理仍需验证。",
    "越权、限幅、非法参数已测；仅教学模拟，真实反控须现场安全验收。",
    "告警持续判别与清除逻辑可复现；规则链与平台实时流仍需联调。",
    "TDengine建模与查询可教学；ThingsBoard到TDengine无已验证桥接。",
    "清洗与降采样图表可复跑；数据源仍是离线CSV。",
    "健康评分有解释性练习；评分输入仍来自离线数据。",
    "手写iForest及阈值对照有教学价值；线上漂移与误报控制未验。",
    "大屏JSON可生成；平台数据源和实时更新未完整接线。",
    "状态机与Mock API可演示；真实工单服务/权限/幂等集成未验。",
    "故意保留CNC-04接口冲突作为排错题；集成准入尚未达成。",
    "函数基准已标LOCAL_ONLY，三流KPI逐项标明待联调；真实平台压力与业务指标未实测。",
    "机试/答辩评价闭合；整链交付仍受W08-W15集成缺口约束。",
]


def check_week(week):
    prefix = f"W{week:02d}"
    deck = next((ROOT / "02-授课PPT").glob(prefix + "*.pptx"))
    pdf = ROOT / "10-跨设备阅读版" / (deck.stem + ".pdf")
    prs = Presentation(deck)
    notes = sum(
        s.has_notes_slide and bool(s.notes_slide.notes_text_frame.text.strip())
        for s in prs.slides
    )
    nb = list((ROOT / "06-Jupyter实训").glob(prefix + "*.ipynb"))
    code = list((ROOT / "07-每周Python代码").glob(prefix + "*.py"))
    project = next((ROOT / "08-工程化项目").glob(prefix + "-*"))
    run = subprocess.run(
        [sys.executable, "main.py"],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if (
        len(prs.slides) != 22
        or notes != 22
        or len(nb) != 3
        or len(code) != 1
        or not pdf.exists()
    ):
        raise RuntimeError(
            f"{prefix}载体不齐：PPT={len(prs.slides)}/备注={notes}/NB={len(nb)}/代码={len(code)}/PDF={pdf.exists()}"
        )
    if run.returncode:
        raise RuntimeError(f"{prefix}工程入口运行失败：rc={run.returncode}")
    return project.name, "冲突1处" if "发现冲突 1 处" in run.stdout else "本地脚本完成"


def main():
    rows = []
    for i, lesson in enumerate(LESSONS):
        week = i + 1
        project, runtime = check_week(week)
        scores = SCORES[i]
        rows.append(
            f"| W{week:02d} {lesson['file']} | {BOOK[i][0]} | {BOOK[i][1]} | "
            f"{' / '.join(map(str, scores))} | {sum(scores)} | {runtime}；{REASONS[i]} |"
        )
    text = (
        """# 16周教学主链多视角阶段评分与教材映射

评分日期：2026-12-09。对象是每周的PPT、教师备注、三份Notebook、周脚本、工程入口与阅读版PDF组成的**教学主链**；并非全部活动文件的逐文件内容终审。

## 评分规则

四维各25分：职业教学（岗位任务、目标、过程与评价），工业场景（协议/设备/数据/安全真实性），视觉与跨设备（版式、字号、字体与阅读版），工程实现（可运行、配置接线、可复现与集成）。总分为本地证据下的**阶段分**。同一周六载体齐备、PPT22页且22页有备注、工程入口实跑rc=0是必要条件；这些条件不证明真实平台联调。17份PPTX仍存在PingFang跨系统替字风险，故视觉维统一扣5分；配套PDF已嵌入字体，本机读取通过，手机实机未测。

主教材P1—P7分别指平台认知与场景、组织架构、项目与资产、边缘/云网关、标识与规则、工业数据、拓展应用。预测性维护参考书M1—M6分别指数据采集、变频器通信、气动系统、状态监测与健康评估、专家系统、云平台。映射表示可供课前资讯或拓展阅读，**不等于照教材章节顺序授课**。

| 周次/任务 | 主教材项目 | 预测维护项目 | 职教/行业/视觉/工程 | 总分/100 | 核验证据与主要扣分原因 |
|---|---|---|---:|---:|---|
"""
        + "\n".join(rows)
        + "\n"
    )
    text += (
        f"\n**阶段平均分：{sum(map(sum, SCORES)) / len(SCORES):.3f}/100**"
        "（16周等权；仅教学主链本地证据，不是逐文件终评分或正式质量等级）。"
        "最低W14/W15均65分，主要受集成冲突与真实指标缺证据影响。\n"
    )
    text += """
## 优先升级路径

1. **W08—W13：补真实数据流。** 明确ThingsBoard遥测经桥接/消息总线写入TDengine，给出数据契约、幂等键、异常与重放策略；分析脚本改为可切换真实查询/离线教学数据，分别标注REAL/MOCK，并以接口测试证明接线。
2. **W14：修冲突后再验收。** 保留CNC-04冲突作为学生题面；教师参考实现增加修复记录、冲突清零输出和集成准入证据，不把当前rc=0作联调通过。
3. **W15：真实负载与指标。** 在批准的机房拓扑上按预设容量、延迟与错误率口径压测；记录机器规格、平台版本、采样窗口与原始数据；Mock KPI只作离线推演。
4. **视觉与跨设备。** 以嵌字PDF为跨设备阅读交付；对17份可编辑PPTX继续替换或嵌入可再分发中文字体，并在Windows、macOS、Android/iOS实际查看目录、图表、页脚和10列表。
5. **课程标准。** 继续核对CAD模板的双节结构、行距和页眉页脚，保留06课程真实内容与已核的80学时、50/35/15评价结构。

## 证据边界与教材来源

- [高等教育出版社《工业互联网平台应用》](https://xuanshu.hep.com.cn/front/book/findBookDetails?bookId=65d8cf6474ce561611bd9c2c)：ISBN 978-7-04-061951-5，七项目目录。
- [电子工业出版社《工业互联网预测性维护》](https://www.phei.com.cn/module/goods/wssd_content.jsp?bookid=64454)：ISBN 9787121470219，六项目目录。
- [教育部工业互联网应用专业教学标准（460310）](https://www.moe.gov.cn/jyb_xwfb/moe_2082/siju/zyjyycrjys/zyjygjjxbztx/17zt06_bznr/bznr_zyjyzyjxbz/gdzyjy_zk/zk_zbzzdl/zbzzdl_zdhl/202502/P020250207523505902572.pdf)。
- 本地执行证据仅覆盖代码/Notebook/工程入口；真实ThingsBoard—TDengine—分析—工单全链与跨设备视觉尚缺实测证据。\n"""
    OUT.write_text(text, encoding="utf-8")
    print(
        OUT,
        "weeks",
        len(rows),
        "range",
        min(sum(x) for x in SCORES),
        max(sum(x) for x in SCORES),
    )


if __name__ == "__main__":
    main()
