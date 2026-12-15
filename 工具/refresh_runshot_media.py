"""把真跑截图原位更新到每周PPT第18页，保留其余可编辑内容与备注。"""
from hashlib import sha1
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches

root=Path(__file__).resolve().parents[1]
for week in range(1,17):
    deck=next((root/'02-授课PPT').glob(f'W{week:02}_*.pptx'))
    shot=root/'05-PPT素材图/runshots'/f'W{week:02}_run.png'
    prs=Presentation(deck)
    slide=prs.slides[17]
    pictures=[shape for shape in slide.shapes if shape.shape_type==13]
    if len(pictures)!=1:
        raise RuntimeError(f'{deck.name}: expected one runshot, found {len(pictures)}')
    shape=pictures[0]
    part=slide.part.related_part(shape._element.blipFill.blip.rEmbed)
    part._blob=shot.read_bytes()
    width,height=Image.open(shot).size
    box_w,box_h=11.85,5.2
    scale=min(box_w/width,box_h/height)
    draw_w,draw_h=width*scale,height*scale
    shape.left=Inches(0.75+(box_w-draw_w)/2)
    shape.top=Inches(1.62+(box_h-draw_h)/2)
    shape.width=Inches(draw_w)
    shape.height=Inches(draw_h)
    prs.save(deck)
    saved=Presentation(deck)
    saved_pic=[sh for sh in saved.slides[17].shapes if sh.shape_type==13][0]
    if saved_pic.image.sha1!=sha1(shot.read_bytes()).hexdigest():
        raise RuntimeError(f'{deck.name}: media hash mismatch')
    print(f'W{week:02}: {width}x{height} embedded')
