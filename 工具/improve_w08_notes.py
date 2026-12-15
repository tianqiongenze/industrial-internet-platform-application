"""给 W08 关键技术页补可操作的教师讲授提示。"""

from pathlib import Path

from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
PPT = ROOT / "02-授课PPT/W08_工业时序数据库应用.pptx"
NOTES = {
    6: "讲授：让学生把第5周物模型的静态设备属性映射到 TAGS，把振动、温度等随时间变化的遥测映射到列。现场请两组说明若把振动写入 TAGS 会造成什么问题。验收：能解释一类设备一张超级表、一台设备一张子表。",
    12: "讲授：打开课程工程 tdengine_init.sql，逐段核对库名、超级表列、TAGS 和三个子表。KEEP 365 是本实训的保留策略示例，不代表生产统一要求。让学生指出列名与物模型属性不一致时的转换责任。",
    13: "演示：先 INSERT 一条带时间戳的 CNC-01 遥测，再 SELECT 按设备与时间读回；随后分别运行降采样、窗口聚合和案例超限筛查。2.8 mm/s 仅是案例筛选线，不能解释为 ISO 的通用报警限值。要求截图保留查询语句和结果。",
    14: "边界说明：规则链转发是集成方案，课堂已验证部分是离线样例与桥接契约测试；未做真实 ThingsBoard→TDengine 联调时不得写‘已打通’。比较全量、抽样、先聚合三种方案的明细追溯与成本，再让学生在计划单写选择理由。",
    16: "分组实训：组长分配建库、写入读回、三类查询和设计说明四项任务。教师巡回时先检查数据库连接目标与现有库表，避免误写生产库。验收用 INSERT→SELECT 的同一条设备/时间记录证明持久化，截图须包含语句与结果。",
    20: "交叉检查：另一组复跑建表脚本和三条查询，核对截图里的时间窗口、设备编号与数值口径；仅有截图没有可复跑 SQL 不签字。记录 KEEP 365 选择理由，并在任务单标注本地教学模拟或真实平台实测模式。",
}


def main() -> None:
    presentation = Presentation(PPT)
    for page, note in NOTES.items():
        presentation.slides[page - 1].notes_slide.notes_text_frame.text = note
    presentation.save(PPT)
    print(f"W08 updated notes: {len(NOTES)} / {len(presentation.slides)}")


if __name__ == "__main__":
    main()
