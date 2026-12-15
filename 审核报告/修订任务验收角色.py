"""在隔离目录修订任务验收角色口径，保留原版式对象与公式。"""

from pathlib import Path

from docx import Document
from openpyxl import load_workbook
from pptx import Presentation


ROOT = Path(__file__).resolve().parent.parent
OUT = Path('/tmp/course06-role-candidates')
OUT.mkdir(exist_ok=True)

REPLACEMENTS = {
    '企业导师依据可运行成果、数据可信性和安全记录参与验收': '教师依据成果、数据和安全记录验收；企业导师参与时签认',
    '教师和企业导师分别评价技术正确性、职业规范及团队协作': '教师评价技术、规范和协作；企业导师参与时签认',
    '企业导师参与任务评审和安全验收': '有企业导师时参与任务评审和安全验收',
    '2.企业导师提供脱敏岗位任务和验收意见': '2.企业导师参与时提供脱敏岗位任务和验收意见',
    '（企业元占成绩 30%，师傅签认验收），缺一次扣实训分': '（16次任务单均分占总评30%；签认人注明模拟甲方或企业导师身份），缺交由教师核实后计零',
    '企业元验收（师傅/甲方代表·启明智造设备科 签认处；企业元占成绩 30%，以本任务单 16 次验收均分承载）': '任务验收（模拟甲方/企业导师签认；16次任务单均分占总评30%，签认人注明角色）',
    '任务单/企业元验收 30%': '任务单与验收 30%',
    '企业元占成绩 30% 以《六步法任务单》16 次师傅签认验收均分承载': '任务单与验收占成绩 30%，以《六步法任务单》16 次验收均分承载；签认人须注明模拟甲方或企业导师身份',
    '企业导师签认验收，占成绩 30%': '任务单验收占成绩30%；签认人注明角色',
    '学校元指导+企业元验收(占成绩30%)，模拟企业工作流程': '教师指导+模拟甲方验收；任务单占总评30%',
    '学校元指导 + 企业元验收': '教师指导 + 模拟甲方验收',
    '过程考核：分层验收 + 企业元30%': '过程考核：分层验收 + 任务单30%',
    '企业元验收栏（师傅签认）': '任务验收栏（签认人注明角色）',
    '◆ 企业元（师傅）': '◆ 企业导师（如参与）',
    '师傅签认(功能/参数/数据)': '参与时复核功能/参数/数据',
    '占课程总评30%': '任务单占总评30%',
    '学校元+企业元30%，完整行动内核': '教师指导+任务验收30%，完整行动内核',
    '学校元指导+企业元验收(30%)': '教师指导+模拟甲方验收(任务单30%)',
    '分层验收线/企业元/师傅/安全重申/反思三问': '分层验收线/签认角色/任务证据/安全重申/反思三问',
    '企业元30%签认': '任务单30%验收',
}


def replace_text(text: str) -> str:
    for old, new in REPLACEMENTS.items():
        text = text.replace(old, new)
    return text


def update_docx(relative: str) -> int:
    doc = Document(ROOT / relative)
    changes = 0
    paragraphs = list(doc.paragraphs)
    paragraphs.extend(p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs)
    for paragraph in paragraphs:
        for run in paragraph.runs:
            new = replace_text(run.text)
            if new != run.text:
                run.text = new
                changes += 1
    dest = OUT / Path(relative).name
    doc.save(dest)
    return changes


def update_pptx(relative: str) -> int:
    prs = Presentation(ROOT / relative)
    changes = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    new = replace_text(run.text)
                    if new != run.text:
                        run.text = new
                        changes += 1
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            for paragraph in slide.notes_slide.notes_text_frame.paragraphs:
                for run in paragraph.runs:
                    new = replace_text(run.text)
                    if new != run.text:
                        run.text = new
                        changes += 1
    prs.save(OUT / Path(relative).name)
    return changes


def update_xlsx(relative: str) -> int:
    book = load_workbook(ROOT / relative)
    changes = 0
    for sheet in book:
        for row in sheet:
            for cell in row:
                if isinstance(cell.value, str):
                    new = replace_text(cell.value)
                    if new != cell.value:
                        cell.value = new
                        changes += 1
    book.save(OUT / Path(relative).name)
    return changes


if __name__ == '__main__':
    for path in (
        '00-课程设计方案/工业互联网应用专业《工业互联网平台应用》课程标准.docx',
        '03-六步法任务单/六步法任务单-16周合订本.docx',
        '04-考核评价/期末机试试题与评分细则.docx',
    ):
        print(path, update_docx(path))
    path = '04-考核评价/过程考核评分表.xlsx'
    print(path, update_xlsx(path))
    path = '09-整体说课PPT/工业互联网平台应用-整体说课.pptx'
    print(path, update_pptx(path))
