"""Refresh W03 wording and its verified offline run image in place."""
from hashlib import sha1
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
DECK = next((ROOT / "02-授课PPT").glob("W03_*.pptx"))
SHOT = ROOT / "05-PPT素材图/runshots/W03_run.png"
REPLACEMENTS = {
    "HTTP 一问一答：连接开销大，设备多时平台被打爆": "HTTP 高频遥测需评估连接与容量",
    "Broker 地址：http://<平台IP>，MQTT 端口 1883": "Broker：域名或 IP；端口以部署配置为准",
    "QoS0 与 QoS1 的取舍：遥测可容忍丢失，指令必须必达": "QoS1 至少一次；关键指令需确认与幂等",
    "程序运行结果实测（pp03 环境真跑留档）": "离线载荷校验实测（pp03 环境运行留档）",
    "以下输出为真实运行结果 —— 代码见 07-每周Python代码 / 08-工程化项目，学生可逐行复现": "以下为可复现的离线载荷校验；MQTT、Token、QoS 与平台接收须在机房另行验收",
}

prs = Presentation(DECK)
counts = {key: 0 for key in REPLACEMENTS}
for slide in prs.slides:
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                for old, new in REPLACEMENTS.items():
                    if old in run.text:
                        run.text = run.text.replace(old, new)
                        counts[old] += 1
if any(count != 1 for count in counts.values()):
    raise RuntimeError(f"Unexpected text replacement counts: {counts}")

slide = prs.slides[17]
pictures = [shape for shape in slide.shapes if shape.shape_type == 13]
if len(pictures) != 1:
    raise RuntimeError(f"Expected one run image, found {len(pictures)}")
shape = pictures[0]
slide.part.related_part(shape._element.blipFill.blip.rEmbed)._blob = SHOT.read_bytes()
width, height = Image.open(SHOT).size
box_w, box_h = 11.85, 5.2
scale = min(box_w / width, box_h / height)
draw_w, draw_h = width * scale, height * scale
shape.left = Inches(0.75 + (box_w - draw_w) / 2)
shape.top = Inches(1.62 + (box_h - draw_h) / 2)
shape.width = Inches(draw_w)
shape.height = Inches(draw_h)
prs.save(DECK)

saved = Presentation(DECK)
saved_pic = [item for item in saved.slides[17].shapes if item.shape_type == 13][0]
if saved_pic.image.sha1 != sha1(SHOT.read_bytes()).hexdigest():
    raise RuntimeError("Embedded image hash mismatch")
print(f"W03 deck: {len(counts)} text edits and run image verified")
