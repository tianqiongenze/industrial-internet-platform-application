# -*- coding: utf-8 -*-
"""刷新材料文本提取基线（修复 M13：提取文本早于产物重出导致误判）。
用法：/opt/anaconda3/envs/pp03/bin/python 工具/refresh_extraction.py
从当前 docx/pptx 产物提取文本到 99-审核基准/材料文本提取/，并写时间戳清单。
"""
import os
import re
import zipfile
import glob
import datetime
from pptx import Presentation
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "99-审核基准", "材料文本提取")
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "PPT"), exist_ok=True)
def docx_text(p):
    with zipfile.ZipFile(p) as z:
        xml = z.read('word/document.xml').decode('utf-8')
    xml = re.sub(r'</w:p>', '\n', xml)
    return re.sub(r'<[^>]+>', '', xml)
def pptx_text(p):
    prs = Presentation(p); lines=[]
    for i, sl in enumerate(prs.slides, 1):
        lines.append(f"\n## slide {i}")
        for sh in sl.shapes:
            if sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    t="".join(r.text for r in para.runs)
                    if t.strip(): lines.append(t)
    return "\n".join(lines)
manifest=[]
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
# docx 产物
docx_map = {
    "03-六步法任务单/六步法任务单-16周合订本.docx":"六步法任务单-16周合订本.md",
    "00-课程设计方案/工业互联网平台应用-项目制课程设计方案.docx":"工业互联网平台应用-项目制课程设计方案.md",
    "00-课程设计方案/贯穿项目软件工程流程与TOGAF架构治理手册.docx":"贯穿项目软件工程流程与TOGAF架构治理手册.md",
    "00-课程设计方案/项目文档总集.docx":"项目文档总集.md",
    "04-考核评价/期末机试试题与评分细则.docx":"期末机试试题与评分细则.md",
}
for src, dst in docx_map.items():
    sp=os.path.join(BASE,src)
    if os.path.exists(sp):
        txt=docx_text(sp)
        open(os.path.join(OUT,dst),'w').write(f"> 提取自 {src} ｜ 提取时间 {now}\n\n"+txt)
        manifest.append(f"{dst} ← {src} ({len(txt)}字符)")
# pptx 产物
for sp in sorted(glob.glob(os.path.join(BASE,"02-授课PPT","W*.pptx"))):
    name=os.path.basename(sp).replace('.pptx','.md')
    txt=pptx_text(sp)
    open(os.path.join(OUT,"PPT",name),'w').write(f"> 提取自 02-授课PPT/{os.path.basename(sp)} ｜ 提取时间 {now}\n\n"+txt)
    manifest.append(f"PPT/{name} ({len(txt)}字符)")
# 说课 PPT
sk=os.path.join(BASE,"09-整体说课PPT","工业互联网平台应用-整体说课.pptx")
if os.path.exists(sk):
    txt=pptx_text(sk)
    open(os.path.join(OUT,"PPT","整体说课.md"),'w').write(f"> 提取自 09-整体说课PPT ｜ 提取时间 {now}\n\n"+txt)
    manifest.append(f"PPT/整体说课.md ({len(txt)}字符)")
open(os.path.join(OUT,"_提取清单.md"),'w').write(f"# 材料文本提取清单\n\n提取时间：{now}\n\n"+"\n".join(f"- {m}" for m in manifest)+"\n")
print(f"刷新完成：{len(manifest)} 份｜时间 {now}")
print("\n".join(manifest))