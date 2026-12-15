# -*- coding: utf-8 -*-
# W16 教学评分计算；非自动采证或真实考生成绩

# -*- coding: utf-8 -*-
"""实训16：按正式A/B卷评分结构计算；人工核验结果须附证据。"""

from decimal import Decimal, ROUND_HALF_UP
import math
import json
import os

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


# %% [markdown]
# ## 任务背景
# 正式试卷：任务1~4原始90分折算功能60分；规范25分；效率15分。
# 该脚本只计算人工核验后的分数，不连接平台，不自动判断学生操作。

# %%
RUBRIC = [
    ("任务1 设备接入", [("device_created", 8), ("telemetry_3points", 12)]),
    (
        "任务2 物模型",
        [("profile_bound", 8), ("attrs_6_with_range", 8), ("static_ok", 4)],
    ),
    (
        "任务3 告警规则",
        [("rule_set", 10), ("hysteresis", 8), ("alarm_active_evidence", 7)],
    ),
    ("任务4 曲线组件", [("curve_bound", 12), ("threshold_line", 8), ("naming_ok", 5)]),
]
GRADE_THRESHOLDS = {
    "excellent": PARAMS["grade_excellent"],
    "good": PARAMS["grade_good"],
    "pass": PARAMS["grade_pass"],
}


def time_score(minutes):
    if (
        not isinstance(minutes, (int, float))
        or isinstance(minutes, bool)
        or not math.isfinite(minutes)
        or minutes < 0
    ):
        raise ValueError("完成用时须为非负有限分钟数")
    if minutes <= 25:
        return 15
    if minutes <= 30:
        return 13
    if minutes <= 40:
        return 10
    return max(0, 10 - 2 * math.ceil((minutes - 40) / 2))


def grade(submission, thresholds=GRADE_THRESHOLDS):
    if not isinstance(submission, dict):
        raise ValueError("评分输入须为字典")
    if not isinstance(thresholds, dict) or not (
        0
        < thresholds.get("pass", 0)
        < thresholds.get("good", 0)
        < thresholds.get("excellent", 0)
        <= 100
    ):
        raise ValueError("评级阈值须递增且不超过100")
    if submission.get("mode") not in {"DEMO", "MANUAL_VERIFIED"}:
        raise ValueError("须标明DEMO或MANUAL_VERIFIED模式")
    if (
        not isinstance(submission.get("engineering_score"), int)
        or isinstance(submission["engineering_score"], bool)
        or not 0 <= submission["engineering_score"] <= 25
    ):
        raise ValueError("工程规范须由教师按正式细则核定0~25分")
    for field in ("core_link_confirmed", "redline"):
        if not isinstance(submission.get(field), bool):
            raise ValueError(f"{field}须由教师明确核定")
    checks, evidence = submission.get("checks"), submission.get("evidence")
    if not isinstance(checks, dict) or not isinstance(evidence, dict):
        raise ValueError("功能检查与证据须为字典")
    expected = {key for _, items in RUBRIC for key, _ in items}
    if set(checks) != expected or set(evidence) != expected:
        raise ValueError("11项功能检查与证据编号须完整且不能多列")
    if any(value not in {"PASS", "FAIL"} for value in checks.values()):
        raise ValueError("每项检查须为PASS或FAIL")
    if any(
        not isinstance(value, str) or not value.strip() for value in evidence.values()
    ):
        raise ValueError("每项检查须有证据编号")
    if any(
        not isinstance(submission.get(field), str) or not submission[field].strip()
        for field in ("engineering_evidence", "time_evidence")
    ):
        raise ValueError("规范与完成用时须有证据编号")
    if submission["redline"] and (
        not isinstance(submission.get("redline_evidence"), str)
        or not submission["redline_evidence"].strip()
    ):
        raise ValueError("红线清零须有监考证据编号")
    if submission["mode"] == "MANUAL_VERIFIED" and any(
        value.startswith("DEMO-")
        for value in (
            *evidence.values(),
            submission["engineering_evidence"],
            submission["time_evidence"],
        )
    ):
        raise ValueError("真实评分不能沿用DEMO证据编号")
    detail = []
    # @ANS 按正式细则：失败项扣该项50%，90分原始功能项折算为60分
    function_half = sum(
        weight * (2 if checks[key] == "PASS" else 1)
        for _, items in RUBRIC
        for key, weight in items
    )
    function_score = int(
        (Decimal(function_half) * 60 / 180).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
    )
    # @END
    for task, items in RUBRIC:
        detail.append(
            (
                task,
                sum(
                    weight * (1 if checks[key] == "PASS" else 0.5)
                    for key, weight in items
                ),
            )
        )
    efficiency = time_score(submission["minutes"])
    raw_total = function_score + submission["engineering_score"] + efficiency
    reason = "正常"
    if submission["redline"]:
        total, reason = 0, "红线清零"
    elif not submission["core_link_confirmed"] or any(
        checks[key] == "FAIL"
        for key in (
            "device_created",
            "telemetry_3points",
            "rule_set",
            "alarm_active_evidence",
        )
    ):
        total, reason = (
            min(raw_total, thresholds["pass"] - 1),
            "核心链路未通过：总评不及格",
        )
    else:
        total = raw_total
    label = (
        "优"
        if total >= thresholds["excellent"]
        else "良"
        if total >= thresholds["good"]
        else "及格"
        if total >= thresholds["pass"]
        else "不及格"
    )
    return {
        "total": total,
        "raw_total": raw_total,
        "function": function_score,
        "engineering": submission["engineering_score"],
        "time": efficiency,
        "label": label,
        "reason": reason,
        "detail": detail,
        "mode": submission["mode"],
    }


checks = {key: "PASS" for _, items in RUBRIC for key, _ in items}
checks["attrs_6_with_range"] = "FAIL"
submission = {
    "mode": "DEMO",
    "student": "教学样例-非真实考生",
    "checks": checks,
    "evidence": {key: f"DEMO-{key}" for key in checks},
    "engineering_score": 22,
    "engineering_evidence": "DEMO-规范核定",
    "minutes": 35,
    "time_evidence": "DEMO-录屏计时",
    "core_link_confirmed": True,
    "redline": False,
}

# %%
result = grade(submission)
print("=== 教学样例评分计算（DEMO，非真实考生成绩） ===")
print(
    f"功能{result['function']}/60｜规范{result['engineering']}/25｜时间{result['time']}/15"
)
print(
    f"原始总分{result['raw_total']}；规则后总分{result['total']}/100；{result['label']}；{result['reason']}"
)
print("11项功能及规范/计时的证据编号均为DEMO；真实评分须教师核验平台、录屏和日志。")
