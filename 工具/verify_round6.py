# -*- coding: utf-8 -*-
"""当前目录结构与教学资源静态门禁；现场平台验证另行采证。"""
import glob
import json
import re
import os
import subprocess
import sys
from pptx import Presentation
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
PASS, FAIL = [], []
def chk(name, cond):
    (PASS if cond else FAIL).append(name)

# A 备注覆盖 16 deck × 22页
ok = 0
for p in sorted(glob.glob('02-授课PPT/*.pptx')):
    prs = Presentation(p)
    ok += all(s.has_notes_slide and s.notes_slide.notes_text_prompt if False else
              (s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip()) for s in prs.slides)
chk('A1_备注覆盖16deck', ok == 16)

# B W01 双载体锚点
prs = Presentation('02-授课PPT/W01_平台认知与架构解析.pptx')
chk('B1_W01deck锚点', any('树根互联' in sh.text_frame.text
    for s in prs.slides for sh in s.shapes if sh.has_text_frame))
nbp = '06-Jupyter实训/W01_平台调研数据比对_教师版.ipynb'
nb = json.load(open(nbp))
chk('B2_W01nb示例来源标识', any('课堂示例评分' in ''.join(c.get('source', [])) for c in nb['cells']))

# C 07 代码元数据头 16/16 + py_compile
n = 0
for f in sorted(glob.glob('07-每周Python代码/W*.py')):
    if re.match(r'^# -\*- coding: utf-8 -\*-\n"""', open(f, encoding='utf-8').read()):
        n += 1
chk('C1_py编码和文档头16', n == 16)
bad = []
for f in sorted(glob.glob('07-每周Python代码/W*.py')):
    r = subprocess.run([sys.executable, '-m', 'py_compile', f], capture_output=True)
    if r.returncode:
        bad.append(f)
chk('C2_py_compile16', not bad)

# D 16 工程 README 四档判定表
n = sum('四档实测判定表' in open(f, encoding='utf-8').read()
        for f in sorted(glob.glob('08-工程化项目/*/README.md')))
chk('D1_四档表16', n == 16)

# E 贯穿工程 README 版本口径节
chk('E1_版本口径节', '版本演进与升级路径' in
    open('01-贯穿项目工程-数控机加车间预测性维护/README.md', encoding='utf-8').read())

# F 基准线守护（round5 口径，数据诚信）
lk = open('01-贯穿项目工程-数控机加车间预测性维护/README.md', encoding='utf-8').read()
for name, val in [('F1_30240', '30240'), ('F2_阈值0.599', '0.599'), ('F3_检出33', '33 点'),
                  ('F4_精确率97', '97%'), ('F5_健康度三值', '35.1')]:
    chk(name, val in lk)
# 03脚本阈值未被改动
src = open('01-贯穿项目工程-数控机加车间预测性维护/analysis/03_iforest_anomaly.py', encoding='utf-8').read()
chk('F6_阈值0.97分位', 'np.quantile(score, 0.97)' in src)

# G lessons_data 完整性
sys.path.insert(0, '工具')
import lessons_data  # noqa: E402 -- 工作目录设置后再加载课程数据
chk('G1_LESSONS16', len(lessons_data.LESSONS) == 16)
chk('G2_W01锚点字段', 'textbook_anchor' in lessons_data.W01 if hasattr(lessons_data, 'W01') else
    any('textbook_anchor' in d for d in lessons_data.LESSONS))

# H PPT 页数与六步法守恒（16×22；六步词每deck≥8）
n = 0
for p in sorted(glob.glob('02-授课PPT/*.pptx')):
    prs = Presentation(p)
    ok22 = 22 <= len(prs.slides) <= 23 and all(
        s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip()
        for s in prs.slides
    )
    hits = 0
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame:
                hits += sum(1 for k in ['资讯', '计划', '决策', 'implementation'.replace('implementation', '实施'), '检查', '评估'] if k in sh.text_frame.text)
    n += (ok22 and hits >= 8)
chk('H1_16deck页数备注与六步守恒', n == 16)

# I Jupyter 48nb 守恒（学生版TODO>0 / executed errs=0）
ok1 = ok2 = 0
for p in sorted(glob.glob('06-Jupyter实训/*_学生版.ipynb')):
    nbx = json.load(open(p))
    src = '\n'.join(''.join(c.get('source', [])) for c in nbx['cells'] if c['cell_type'] == 'code')
    ok1 += src.count('TODO') > 0
for p in sorted(glob.glob('06-Jupyter实训/*_教师版.ipynb')):
    nbx = json.load(open(p, encoding='utf-8'))
    code = [c for c in nbx['cells'] if c['cell_type'] == 'code']
    try:
        for cell in code:
            compile(''.join(cell.get('source', [])), p, 'exec')
        ok2 += bool(code) and all(
            not any(o.get('output_type') == 'error' for o in cell.get('outputs', []))
            for cell in code
        )
    except SyntaxError:
        pass
chk('I1_学生版TODO16', ok1 == 16)
chk('I2_教师版代码可解析16_非执行证明', ok2 == 16)

# J 任务单/考核产物存在
chk('J1_任务单docx', os.path.exists('03-六步法任务单/六步法任务单-16周合订本.docx'))
chk('J2_考核docx', os.path.exists('04-考核评价/期末机试试题与评分细则.docx'))
chk('J3_过程表xlsx', os.path.exists('04-考核评价/过程考核评分表.xlsx'))
chk('J4_说课pptx', os.path.exists('09-整体说课PPT/工业互联网平台应用-整体说课.pptx'))

print(f'PASS {len(PASS)}  FAIL {len(FAIL)}')
for f in FAIL:
    print('FAIL:', f)
sys.exit(1 if FAIL else 0)
