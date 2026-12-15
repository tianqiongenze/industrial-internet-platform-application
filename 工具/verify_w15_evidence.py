"""W15本地证据核验：保证模拟负载不会被写成真实平台KPI。"""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "08-工程化项目/W15-loadtest-kpi"
REPORT = PROJECT / "docs/03-测试实测记录_教师参考.md"
LOG = PROJECT / "_shots/run.log"


def main():
    result = subprocess.run(
        [sys.executable, "main.py"],
        cwd=PROJECT,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    output = result.stdout
    conditions = {
        "TC-01 本机函数基准运行": result.returncode == 0 and "LOCAL_ONLY" in output,
        "TC-02 六项KPI自查栏齐全": all(
            key in output
            for key in (
                "遥测 5s 刷新",
                "告警 60s 防抖触发",
                "健康度基准复现",
                "AI 预警精确率",
                "告警→建单",
                "闭环率 100%",
            )
        ),
        "TC-03 实测模式标注诚实": (
            "端到端三流KPI尚未验收" in output
            and "待平台联调" in output
            and "离线CSV通过" in output
            and "Mock服务仅供教学" in output
            and "PASS（实训3已验证）" not in output
        ),
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text(
        f"# W15工程入口本地运行（Python {sys.version.split()[0]}，rc={result.returncode}）\n"
        + output
        + ("\n[stderr]\n" + result.stderr if result.stderr else ""),
        encoding="utf-8",
    )
    lines = [
        "# W15-D3 教师参考：本地实测记录",
        "",
        "测试模式：LOCAL。对象仅为本机`read_point`函数及离线教学数据；未运行真实平台负载或端到端业务KPI。",
        "",
        "| 用例 | 结果 | 证据 |",
        "|---|---|---|",
    ]
    for name, passed in conditions.items():
        lines.append(
            f"| {name} | {'通过' if passed else '失败'} | `../_shots/run.log` |"
        )
    lines += [
        "",
        f"本地用例：**{sum(conditions.values())}/{len(conditions)}通过**。真实平台三流KPI：**未验收**。",
        "",
        "后续验收需记录ThingsBoard/TDengine/工单服务版本、部署拓扑、原始遥测、告警与工单日志、采样窗口、延迟分位数、错误率及签认。",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"W15 LOCAL {sum(conditions.values())}/{len(conditions)}，report={REPORT}")
    if not all(conditions.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
