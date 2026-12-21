"""Inspect teaching diagrams separately from answer correctness. No browser data is read."""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server


def mismatch(num, frames, args=None):
    last = frames[-1]
    diagram, result = last["diagram"], last["result"]
    kind = diagram["kind"]
    if kind in ("backtrack", "board"):
        count = diagram.get("total_ans", diagram.get("ans_count"))
        if count != len(result):
            return "回溯", "已收集解数", count, len(result)
    if kind == "histogram" and (diagram["best"] or 0) != result:
        return "柱状图", "最大面积", diagram["best"] or 0, result
    if num in (215, 347):
        prev = frames[-2]["diagram"].get("heap")
        if prev and not diagram.get("heap"):
            return "堆", "堆元素数", 0, f"上一步有 {len(prev)} 项，核实清空原因"
    if num in (121, 45, 763):
        label, shown, expected = {
            121: ("最大利润", diagram.get("best") or 0, result),
            45: ("跳跃次数", diagram.get("steps") or 0, result),
            763: ("片段数", len(diagram.get("ans") or []), len(result) if num == 763 else 0),
        }[num]
        if shown != expected:
            return "贪心", label, shown, expected
    # An odd sum is a proof of impossibility. Require a visible explanation
    # and verify the actual input and answer before allowing a missing table.
    if (num == 416 and kind == "dp1d" and args and sum(args[0]) % 2
            and result is False and "奇数" in (diagram.get("note") or "")
            and "无需建表" in diagram["note"]):
        return None
    if (kind == "dp2d" and diagram["grid"] is None) or (
        kind == "dp1d" and diagram["mode"] == "table" and diagram["dp"] is None
    ):
        return "动态规划", "状态表", "准备初始化", "显示最终状态或说明边界结果"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Optional UTF-8 CSV report path")
    options = parser.parse_args()
    issues = []
    checked = 0
    for problem in server.PROBLEMS:
        if not problem.get("structure"):
            continue
        for index, case in enumerate(problem["cases"], 1):
            frames = server.lesson(problem, case["args"])
            checked += 1
            issue = mismatch(problem["id"], frames, case["args"])
            if issue:
                issues.append((problem["id"], problem["name"], index, len(frames), *issue))
    if options.csv:
        with options.csv.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["题号", "题名", "用例", "总帧数", "类型", "检查内容", "末帧显示", "预期或复核依据"])
            writer.writerows(issues)
    print(f"Checked {checked} structured lessons, flagged {len(issues)} cases in {len({r[0] for r in issues})} problems.")
    for kind, count in Counter(r[4] for r in issues).items():
        print(kind, count)
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
