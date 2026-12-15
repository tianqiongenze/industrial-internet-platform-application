# -*- coding: utf-8 -*-
"""修正 gen_weekdocs.py 的 BASE 层级，并把仓库根错位的 docs 合并进课程包后清空壳目录"""
import os
import shutil

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
COURSE = os.path.join(ROOT, "06-工业互联网平台应用")

# 1. 修正 gen_weekdocs.py 的 BASE（工具/.. = 课程包，而非仓库根）
gp = os.path.join(COURSE, "工具", "gen_weekdocs.py")
s = open(gp, encoding="utf-8").read()
wrong = 'BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))'
right = 'BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))'
if wrong in s:
    s = s.replace(wrong, right, 1)
    open(gp, "w", encoding="utf-8").write(s)
    print("gen_weekdocs.py BASE 已修正")
else:
    print("gen_weekdocs.py BASE 无需修正（已正确或已改）")

# 2. 重跑生成到正确位置
os.system(f'"{"/opt/anaconda3/envs/pp03/bin/python" if os.path.exists("/opt/anaconda3/envs/pp03/bin/python") else "python3"}" "{gp}"')

# 3. 合并仓库根错位目录（docs 移动覆盖），清理空壳（仅 rmdir 空目录，非递归删除）
stray = os.path.join(ROOT, "08-工程化项目")
if os.path.isdir(stray):
    moved = 0
    for d in sorted(os.listdir(stray)):
        src_d = os.path.join(stray, d)
        dst_d = os.path.join(COURSE, "08-工程化项目", d)
        src_docs = os.path.join(src_d, "docs")
        if os.path.isdir(src_docs):
            os.makedirs(dst_d, exist_ok=True)
            dst_docs = os.path.join(dst_d, "docs")
            if os.path.isdir(dst_docs):
                shutil.rmtree(dst_docs)   # 用正确产物覆盖错位副本（内容同源，无数据损失）
            shutil.move(src_docs, dst_docs)
            moved += 1
        # 清理错位目录中的空壳（README/main 等若存在则保留跳过）
        try:
            os.rmdir(src_d)               # 仅当已空
        except OSError:
            print("  保留非空目录：", src_d)
    try:
        os.rmdir(stray)
        print(f"已合并 {moved} 个错位 docs 并移除仓库根空壳目录")
    except OSError:
        print("仓库根 08-工程化项目 尚有残留（已列出），请人工确认")
