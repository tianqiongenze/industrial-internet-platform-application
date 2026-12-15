"""从指定格式的课程标准 DOCX 生成离线手机阅读辅助版。"""

from pathlib import Path
import subprocess

from bs4 import BeautifulSoup, NavigableString


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00-课程设计方案/工业互联网应用专业《工业互联网平台应用》课程标准.docx"
OUTPUT = ROOT / "10-跨设备阅读版/课程标准-手机阅读版.html"
TASK_LABELS = (
    "对接岗位", "典型任务", "任务流程", "知识目标", "能力目标",
    "素质目标", "标准与规范", "软件工具", "硬件设备", "教学设计",
)
STYLE = """
:root { color-scheme: light; }
html { scroll-behavior: smooth; }
body { max-width: 78rem; padding: 2rem; font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif; font-size: 16px; line-height: 1.72; }
p { margin: .7em 0; }
h1, h2, h3 { line-height: 1.35; color: #123975; }
h1 { font-size: 1.65rem; border-bottom: 2px solid #2455a5; padding-bottom: .3em; }
h2 { font-size: 1.28rem; }
.reader-note { padding: .8rem 1rem; background: #eaf2ff; border-left: 4px solid #2455a5; border-radius: .3rem; }
.reader-note a, .reader-nav a { color: #174c9c; }
.reader-nav { display: flex; flex-wrap: wrap; gap: .4rem .9rem; padding: .6rem 0 1rem; }
.reader-nav a { padding: .2rem 0; }
img { height: auto !important; max-width: 100% !important; }
.table-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 1rem 0; }
.table-scroll table { min-width: 42rem; width: 100% !important; border-collapse: collapse; }
th, td { padding: .45rem; border: 1px solid #9badc4; vertical-align: top; }
th { background: #e5eefb; }
table.task-table { min-width: 72rem; }
.task-cards { display: none; }
.task-card { border: 1px solid #b7c9e5; border-radius: .6rem; padding: .8rem 1rem; margin: .8rem 0; background: #fff; }
.task-card h3 { margin: 0 0 .55rem; font-size: 1.08rem; }
.task-card dl { display: grid; grid-template-columns: 6.4rem 1fr; gap: .15rem .6rem; margin: 0; }
.task-card dt { font-weight: 700; color: #284670; }
.task-card dd { margin: 0; overflow-wrap: anywhere; }
.empty-template-table { display: none; }
@media (max-width: 700px) {
  body { padding: 1rem; font-size: 16px; line-height: 1.65; }
  h1 { font-size: 1.38rem; } h2 { font-size: 1.16rem; }
  .task-table-wrap { display: none; }
  .task-cards { display: block; }
  .table-scroll table { min-width: 36rem; }
}
@media print { body { max-width: none; } .task-cards { display: none; } .task-table-wrap { display: block; } }
"""


def main() -> None:
    source_html = subprocess.run(
        ["pandoc", "-f", "docx", "-t", "html", "--standalone", "--embed-resources", str(SOURCE)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    soup = BeautifulSoup(source_html, "html.parser")
    tables = soup.select("table")
    if len(tables) != 4:
        raise ValueError(f"课程标准预期四表，实际 {len(tables)} 表")
    task_table = tables[2]
    body_rows = task_table.select("tbody > tr")
    if len(body_rows) != 8:
        raise ValueError(f"教学任务表预期八行，实际 {len(body_rows)} 行")
    task_cards = soup.new_tag("section", attrs={"class": "task-cards", "aria-label": "教学任务手机阅读卡片"})
    inherited_post = ""
    for row in body_rows:
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all("td", recursive=False)]
        if len(cells) == 10:
            inherited_post = cells[0]
        elif len(cells) == 9:
            cells.insert(0, inherited_post)
        if len(cells) != len(TASK_LABELS):
            raise ValueError(f"教学任务表列数异常: {len(cells)}")
        card = soup.new_tag("article", attrs={"class": "task-card"})
        heading = soup.new_tag("h3")
        heading.string = cells[1]
        card.append(heading)
        details = soup.new_tag("dl")
        for label, value in zip(TASK_LABELS, cells, strict=True):
            if label == "典型任务":
                continue
            term = soup.new_tag("dt")
            term.string = label
            description = soup.new_tag("dd")
            description.string = value
            details.extend((term, description))
        card.append(details)
        task_cards.append(card)
    task_table["class"] = "task-table"
    for index, table in enumerate(tables):
        wrapper = soup.new_tag("div", attrs={"class": "table-scroll"})
        if index == 0:
            wrapper["class"] = "empty-template-table"
        if index == 2:
            wrapper["class"] = "table-scroll task-table-wrap"
        table.wrap(wrapper)
        if index == 2:
            wrapper.insert_after(task_cards)
    first_heading = soup.select_one("h1")
    if first_heading is None:
        raise ValueError("课程标准缺少一级标题")
    # DOCX 中的印刷页码目录不适用于流式阅读，替换为可跳转目录。
    for element in list(soup.body.children):
        if element is first_heading:
            break
        if getattr(element, "name", None) == "p" and element.get_text(" ", strip=True) == "目 录":
            current = element
            while current is not first_heading:
                next_element = current.next_sibling
                current.extract()
                if next_element is None:
                    raise ValueError("印刷目录末尾缺少正文标题")
                current = next_element
            break
    note = soup.new_tag("div", attrs={"class": "reader-note"})
    note.append(NavigableString("手机阅读辅助版。正式格式以 "))
    doc_link = soup.new_tag("a", href="../00-课程设计方案/工业互联网应用专业《工业互联网平台应用》课程标准.docx")
    doc_link.string = "课程标准 DOCX"
    note.append(doc_link)
    note.append(NavigableString(" 为准；"))
    pdf_link = soup.new_tag("a", href="工业互联网应用专业《工业互联网平台应用》课程标准.pdf")
    pdf_link.string = "PDF 版"
    note.append(pdf_link)
    note.append(NavigableString("供打印与版式核对。手机屏幕下教学任务以卡片显示，内容取自同一张表。"))
    soup.body.insert(0, note)
    nav = soup.new_tag("nav", attrs={"class": "reader-nav", "aria-label": "章节目录"})
    for heading in soup.select("h1"):
        link = soup.new_tag("a", href=f"#{heading['id']}")
        link.string = heading.get_text(" ", strip=True)
        nav.append(link)
    note.insert_after(nav)
    style = soup.new_tag("style")
    style.string = STYLE
    soup.head.append(style)
    OUTPUT.write_text(str(soup), encoding="utf-8")
    print(f"{OUTPUT}: {len(body_rows)} task cards, {len(tables)} source tables")


if __name__ == "__main__":
    main()
