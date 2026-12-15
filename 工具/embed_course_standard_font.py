"""将仓库内思源黑体的正文字符子集嵌入手机课程标准 HTML。"""

from __future__ import annotations

import base64
import html
import re
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "06-工业互联网平台应用/10-跨设备阅读版/课程标准-手机阅读版.html"
FONT = ROOT / "fonts/SourceHanSansCN-Regular.otf"
LICENSE = ROOT / "fonts/OFL.txt"


class BodyText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_body = False
        self.hidden_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "body":
            self.in_body = True
        elif self.in_body and tag in {"script", "style"}:
            self.hidden_depth += 1
        if self.in_body and self.hidden_depth == 0:
            self.parts.extend(value for key, value in attrs if key in {"alt", "title", "aria-label"} and value)

    def handle_endtag(self, tag: str) -> None:
        if self.in_body and tag in {"script", "style"} and self.hidden_depth:
            self.hidden_depth -= 1
        elif tag == "body":
            self.in_body = False

    def handle_data(self, data: str) -> None:
        if self.in_body and self.hidden_depth == 0:
            self.parts.append(data)


def main() -> None:
    source = PAGE.read_text(encoding="utf-8")
    source = re.sub(r'<style id="course-font">.*?</style>\s*', "", source, flags=re.S)
    source = re.sub(r'<details id="course-font-license">.*?</details>\s*', "", source, flags=re.S)
    parser = BodyText()
    parser.feed(source)
    characters = set("".join(parser.parts)) | set(chr(code) for code in range(32, 127))
    if len(characters) < 200:
        raise RuntimeError("正文字符提取异常，停止改写")

    font = TTFont(FONT, recalcTimestamp=False)
    subset = Subsetter(options=Options())
    subset.populate(unicodes={ord(char) for char in characters})
    subset.subset(font)
    buffer = BytesIO()
    font.save(buffer)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    style = (
        '<style id="course-font">\n'
        '@font-face{font-family:"CourseSourceHan";src:url("data:font/otf;base64,'
        + encoded
        + '") format("opentype");font-style:normal;font-weight:100 900;font-display:block;}\n'
        'body{font-family:"CourseSourceHan","Microsoft YaHei","PingFang SC",sans-serif;}\n'
        '</style>\n'
    )
    license_text = html.escape(LICENSE.read_text(encoding="utf-8"))
    license_block = (
        '<details id="course-font-license"><summary>内嵌字体许可</summary>'
        f'<pre style="white-space:pre-wrap;font-size:.75rem">{license_text}</pre></details>\n'
    )
    if "</head>" not in source or "</body>" not in source:
        raise RuntimeError("HTML 缺少 head/body 结束标签，停止改写")
    result = source.replace("</head>", style + "</head>", 1)
    result = result.replace("</body>", license_block + "</body>", 1)
    PAGE.write_text(result, encoding="utf-8")
    print(f"font_chars={len(characters)} subset_bytes={len(buffer.getvalue())} html_bytes={PAGE.stat().st_size}")


if __name__ == "__main__":
    main()
