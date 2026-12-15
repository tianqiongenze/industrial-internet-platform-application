"""以固定 390 像素宽重建课程 PDF 的窄屏抽样图。"""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(__file__).with_name("手机宽度抽样拼图.png")
FONT = Path.home() / "Library/Fonts/simhei.ttf"
CELL_WIDTH = 390
CELL_HEIGHT = 600
LABEL_HEIGHT = 30
SAMPLES = (
    ("工业互联网应用专业《工业互联网平台应用》课程标准.pdf", (1, 4, 8, 14), "课程标准"),
    ("W07_规则引擎与告警链编排.pdf", (1, 18, 22), "W07 课件"),
    ("项目文档总集.pdf", (1, 23, 24, 25), "项目文档总集"),
)


def main() -> None:
    if not FONT.exists():
        raise FileNotFoundError(f"缺少拼图中文标签字体: {FONT}")
    font = ImageFont.truetype(str(FONT), 14)
    canvas = Image.new("RGB", (CELL_WIDTH * 4, CELL_HEIGHT * 3), "white")
    draw = ImageDraw.Draw(canvas)
    slot = 0
    for filename, pages, label in SAMPLES:
        pdf_path = ROOT / "10-跨设备阅读版" / filename
        for page_number in pages:
            with TemporaryDirectory() as directory:
                stem = Path(directory) / "page"
                subprocess.run(
                    [
                        "pdftoppm", "-f", str(page_number), "-l", str(page_number),
                        "-scale-to-x", str(CELL_WIDTH), "-scale-to-y", "-1",
                        "-singlefile", "-png", str(pdf_path), str(stem),
                    ],
                    check=True,
                    capture_output=True,
                )
                with Image.open(stem.with_suffix(".png")) as rendered:
                    snapshot = rendered.convert("RGB")
                x = (slot % 4) * CELL_WIDTH
                y = (slot // 4) * CELL_HEIGHT
                canvas.paste(snapshot, (x, y))
                draw.text((x + 8, y + CELL_HEIGHT - LABEL_HEIGHT + 4), f"{label} · 第 {page_number} 页", font=font, fill="#1f2937")
                slot += 1
    canvas.save(OUTPUT)
    print(f"{OUTPUT}: {slot} pages, {canvas.width}x{canvas.height}")


if __name__ == "__main__":
    main()
