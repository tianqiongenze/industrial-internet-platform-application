# -*- coding: utf-8 -*-
"""PPT 布局体检器（高级美工视角的程序化预筛）：逐页检测常见布局问题。
用法：/opt/anaconda3/envs/pp03/bin/python 工具/ppt_layout_lint.py
覆盖 02-授课PPT/*.pptx + 09-整体说课PPT/*.pptx。输出问题清单+统计，供人工渲染复核。
检查项：越界/文本溢出(CJK估算)/页脚碰撞/正文小字(<14pt非页脚)/空页/图片越界或变形/文本框重叠。
"""
import os
import glob
import math
from pptx import Presentation

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMU_IN = 914400.0
FILES = sorted(glob.glob(os.path.join(BASE, "02-授课PPT", "*.pptx"))) + \
        sorted(glob.glob(os.path.join(BASE, "09-整体说课PPT", "工业互联网平台应用-整体说课.pptx")))

def inches(v):
    return v / EMU_IN if v is not None else None

def est_lines(text, box_w_in, font_pt):
    if not text.strip():
        return 0
    # CJK 字宽≈font_pt；ASCII≈0.55*font_pt。混合按 0.75*font_pt 估
    cw = 0.78 * font_pt / 72.0  # 每字符宽(in)
    if box_w_in <= 0:
        return 1
    per_line = max(1, int(box_w_in / cw))
    total = 0
    for seg in text.split("\n"):
        total += max(1, math.ceil(len(seg) / per_line))
    return total

def run():
    issues = []
    stats = {}
    for f in FILES:
        prs = Presentation(f)
        SW, SH = inches(prs.slide_width), inches(prs.slide_height)
        name = os.path.basename(f)
        for idx, slide in enumerate(prs.slides, 1):
            textboxes = []
            has_content = False
            for sh in slide.shapes:
                try:
                    l, t = inches(sh.left), inches(sh.top)
                    w, h = inches(sh.width), inches(sh.height)
                except Exception:
                    continue
                if l is None:
                    continue
                # 越界
                if l < -0.05 or t < -0.05 or l + w > SW + 0.05 or t + h > SH + 0.05:
                    issues.append((name, idx, "越界", f"{sh.shape_type} L{l:.2f} T{t:.2f} R{l+w:.2f} B{t+h:.2f}"))
                    stats["越界"] = stats.get("越界", 0) + 1
                # 图片变形（宽高比与像素比不符）
                if sh.shape_type == 13 and sh.image is not None:
                    try:
                        iw, ih = sh.image.size
                        if ih and w and h:
                            ar_shape, ar_img = w / h, iw / ih
                            if abs(ar_shape - ar_img) / ar_img > 0.08:
                                issues.append((name, idx, "图片变形", f"框比{ar_shape:.2f} 图比{ar_img:.2f}"))
                                stats["图片变形"] = stats.get("图片变形", 0) + 1
                    except Exception:
                        pass
                if sh.has_text_frame:
                    txt = sh.text_frame.text
                    if txt.strip():
                        has_content = True
                        # 溢出估算
                        sizes = [r.font.size.pt for p in sh.text_frame.paragraphs for r in p.runs if r.font.size]
                        fs = max(sizes) if sizes else 16
                        need = est_lines(txt, w, fs) * fs * 1.3 / 72.0
                        if need > h + 0.12 and h > 0.1:
                            issues.append((name, idx, "文本溢出", f"需{need:.2f}in>框{h:.2f}in @{fs}pt '{txt[:14]}'"))
                            stats["文本溢出"] = stats.get("文本溢出", 0) + 1
                        # 页脚碰撞：正文文本底边越过 7.06in（页脚带）且非页脚本身
                        if t + h > 7.08 and t < 6.9 and fs >= 14:
                            issues.append((name, idx, "页脚碰撞", f"底{t+h:.2f}>7.08 '{txt[:14]}'"))
                            stats["页脚碰撞"] = stats.get("页脚碰撞", 0) + 1
                        # 小字（非页脚带 t<7.0）
                        for p in sh.text_frame.paragraphs:
                            for r in p.runs:
                                if r.font.size and r.font.size.pt < 14 and r.text.strip() and t < 7.0:
                                    issues.append((name, idx, "正文小字", f"{r.font.size.pt}pt '{r.text[:14]}'"))
                                    stats["正文小字"] = stats.get("正文小字", 0) + 1
                        textboxes.append((l, t, w, h, txt))
            if not has_content:
                # 空页（无文本；纯图片页不算空）
                pics = sum(1 for sh in slide.shapes if sh.shape_type == 13)
                if pics == 0:
                    issues.append((name, idx, "空页", "无文本无图片"))
                    stats["空页"] = stats.get("空页", 0) + 1
            # 文本框重叠（粗略：两文本框交叠面积>较小框50%且都含文字）
            for i in range(len(textboxes)):
                for j in range(i + 1, len(textboxes)):
                    a, b = textboxes[i], textboxes[j]
                    ox = max(0, min(a[0]+a[2], b[0]+b[2]) - max(a[0], b[0]))
                    oy = max(0, min(a[1]+a[3], b[1]+b[3]) - max(a[1], b[1]))
                    inter = ox * oy
                    amin = min(a[2]*a[3], b[2]*b[3])
                    if amin > 0 and inter / amin > 0.55:
                        issues.append((name, idx, "文本重叠", f"'{a[4][:8]}'×'{b[4][:8]}'"))
                        stats["文本重叠"] = stats.get("文本重叠", 0) + 1
    print(f"体检文件数：{len(FILES)}｜总页数：{sum(len(Presentation(f).slides._sldIdLst) for f in FILES)}")
    print("==== 分类统计 ====")
    for k, v in sorted(stats.items(), key=lambda x: -x[1]):
        print(f"  {k}: {v}")
    print("==== 明细（前80条）====")
    for it in issues[:80]:
        print(f"  [{it[0]} P{it[1]:02d}] {it[2]} — {it[3]}")
    # 导出全量
    with open(os.path.join(BASE, "审核报告", "round5", "PPT布局体检明细.txt"), "w") as fp:
        fp.write(f"文件 {len(FILES)} 件；课件 {sum(len(Presentation(f).slides) for f in FILES)} 页；启发式布局问题 {len(issues)} 条。\n")
        if not issues:
            fp.write("未检出结构性布局异常；此检查不替代逐页人工视觉审核。\n")
        for it in issues:
            fp.write(f"[{it[0]} P{it[1]:02d}] {it[2]} — {it[3]}\n")
    print(f"\n全量明细写入 审核报告/round5/PPT布局体检明细.txt（共{len(issues)}条）")

if __name__ == "__main__":
    run()
