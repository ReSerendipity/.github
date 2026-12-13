#!/usr/bin/env python3
"""从 governance/desired-state.json 重建 REPOSITORY_GUIDELINES.md §4 台账表。

背景（2026-12-13 结构性风险 1/2）：同一事实有三处载体——JSON、§4 表（63 行）、
README 计数；§4 由人工逐行维护，`check-governance-consistency.sh` 又用 grep/awk
从 Markdown 取数，措辞一变就断（GOTCHAS #61 已发生过一次）。

本脚本把 §4 的两张表变成 JSON 的纯派生面：
  例外名表 ← JSON 中 naming_class=exception 的仓（含 naming_reason）
  Train Case 表 ← JSON 中其余非 backup 仓
存量顺序保持不变（按现有表解析出的顺序），JSON 新增仓追加到 Train Case 末尾，
JSON 删除的仓从表中移除；表前的「何为例外名」说明块与表后的变更叙事原样保留。

用法：
  python3 -B governance/scripts/regen-inventory.py --check   # CI：只比对，不一致 exit 1
  python3 -B governance/scripts/regen-inventory.py --write   # 本地：写回 §4

退出码：0=一致/已写入；1=与 JSON 不一致（--check）；2=文件结构无法解析。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE_REL = Path("governance") / "desired-state.json"
GUIDE_REL = Path("governance") / "REPOSITORY_GUIDELINES.md"

SEC4_START = "## 4. "
SEC4_END = "## 5. "
EXC_HEADING_RE = re.compile(r"^### 例外名（品牌 / 系统保留名 / 已登记命名债务，(\d+) 个）$")
TC_HEADING_RE = re.compile(r"^### Train Case（(\d+) 个）$")
ROW_RE = re.compile(r"^\| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|(?: ([^|]+?) \|)?$")


def load_state(state_path: Path) -> dict:
    return json.loads(state_path.read_text(encoding="utf-8"))


def wanted(state: dict) -> tuple[list[dict], list[dict]]:
    exceptions, trains = [], []
    for repo in state["repos"]:
        if repo["delivery"] == "backup":
            continue
        if repo.get("naming_class") == "exception":
            exceptions.append(repo)
        else:
            trains.append(repo)
    return exceptions, trains


def parse_section(lines: list[str]) -> dict:
    start = next(i for i, line in enumerate(lines) if line.startswith(SEC4_START))
    end = next(i for i, line in enumerate(lines[start + 1 :], start + 1) if line.startswith(SEC4_END))

    exc_heading = next(i for i in range(start, end) if EXC_HEADING_RE.match(lines[i]))
    tc_heading = next(i for i in range(start, end) if TC_HEADING_RE.match(lines[i]))

    first_exc_row = next(i for i in range(exc_heading + 1, tc_heading) if lines[i].startswith("|"))
    last_tc_row = max(i for i in range(tc_heading, end) if lines[i].startswith("|"))

    exc_order, tc_order = [], []
    for i in range(first_exc_row, tc_heading):
        row = ROW_RE.match(lines[i])
        if row and row.group(1).strip() not in ("仓库", "---"):
            exc_order.append(row.group(1).strip())
    for i in range(tc_heading + 1, last_tc_row + 1):
        row = ROW_RE.match(lines[i])
        if row and row.group(1).strip() not in ("仓库", "---"):
            tc_order.append(row.group(1).strip())

    return {
        "start": start,
        "end": end,
        "exc_heading": exc_heading,
        "tc_heading": tc_heading,
        "intro": lines[exc_heading + 1 : first_exc_row],  # 空行 + 「何为例外名」引用块 + 空行
        "exc_order": exc_order,
        "tc_order": tc_order,
        "last_tc_row": last_tc_row,
        "heading": lines[start],
    }


def render(exceptions: list[dict], trains: list[dict], exc_order: list[str], tc_order: list[str], intro: list[str]) -> list[str]:
    by_name = {r["name"]: r for r in exceptions + trains}

    exc_final = [n for n in exc_order if n in by_name and by_name[n].get("naming_class") == "exception"]
    tc_final = [n for n in tc_order if n in by_name and by_name[n].get("naming_class") != "exception"]
    for repo in exceptions:
        if repo["name"] not in exc_final:
            exc_final.append(repo["name"])
    for repo in trains:
        if repo["name"] not in tc_final:
            tc_final.append(repo["name"])
    if len(exc_final) != len(exceptions) or len(tc_final) != len(trains):
        raise SystemExit("FATAL: 表顺序重建后数量与 JSON 不符")

    out = [f"### 例外名（品牌 / 系统保留名 / 已登记命名债务，{len(exceptions)} 个）"]
    out += intro
    out += ["| 仓库 | 可见性 | delivery | 例外依据 |", "|---|---|---|---|"]
    for name in exc_final:
        repo = by_name[name]
        reason = repo.get("naming_reason", "").strip()
        if not reason:
            raise SystemExit(f"FATAL: {name} 缺 naming_reason，无法生成例外依据列")
        out.append(f"| {name} | {repo['visibility']} | {repo['delivery']} | {reason} |")

    out += ["", f"### Train Case（{len(trains)} 个）", "", "| 仓库 | 可见性 | delivery |", "|---|---|---|"]
    for name in tc_final:
        repo = by_name[name]
        out.append(f"| {name} | {repo['visibility']} | {repo['delivery']} |")
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    parser.add_argument("--root", default=str(ROOT), help="仓库根（测试用；默认按脚本位置推导）")
    args = parser.parse_args()

    root = Path(args.root)
    state_path = root / STATE_REL
    guide_path = root / GUIDE_REL

    text = guide_path.read_text(encoding="utf-8")
    lines = text.split("\n")
    state = load_state(state_path)
    exceptions, trains = wanted(state)
    meta = parse_section(lines)

    total_rows = len(exceptions) + len(trains)
    heading = meta["heading"]
    m = re.search(r"，(\d+) 行）", heading)
    if not m:
        print("FAIL: §4 标题未找到「，<N> 行）」声明", file=sys.stderr)
        return 2
    new_heading = heading[: m.start()] + f"，{total_rows} 行）" + heading[m.end() :]

    table = render(exceptions, trains, meta["exc_order"], meta["tc_order"], meta["intro"])

    rebuilt_lines = (
        lines[: meta["start"]]
        + [new_heading]
        + lines[meta["start"] + 1 : meta["exc_heading"]]
        + table
        + lines[meta["last_tc_row"] + 1 :]
    )
    rebuilt = "\n".join(rebuilt_lines)

    if args.write:
        guide_path.write_text(rebuilt, encoding="utf-8", newline="\n")
        print(f"written: §4 = {len(exceptions)} 例外名 + {len(trains)} Train Case = {total_rows} 行")
        return 0

    if rebuilt != text:
        old_lines, new_lines = text.split("\n"), rebuilt.split("\n")
        for idx, (a, b) in enumerate(zip(old_lines, new_lines)):
            if a != b:
                print(f"FAIL: §4 与 desired-state.json 漂移（首个差异在第 {idx + 1} 行）", file=sys.stderr)
                print(f"  - {a}", file=sys.stderr)
                print(f"  + {b}", file=sys.stderr)
                break
        else:
            print(f"FAIL: 行数不同（{len(old_lines)} vs {len(new_lines)}）", file=sys.stderr)
        print("  修复：python3 -B governance/scripts/regen-inventory.py --write", file=sys.stderr)
        return 1

    declared = int(m.group(1))
    print(f"ok: §4 = {len(exceptions)} 例外名 + {len(trains)} Train Case = {total_rows} 行（标题声明 {declared}，JSON 一致）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
