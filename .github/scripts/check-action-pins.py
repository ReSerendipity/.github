#!/usr/bin/env python3
"""只读扫描：各仓 workflow 的 `uses:` 是否钉 40 位 SHA（§19 供应链基线）。

背景（2026-12-13 实测）：24 个仓共 314 处仍用 tag（`@v4` 等），本仓与
`Layered-Compact` 已钉版，其余是历史遗留。改造要逐仓改 workflow + 等 CI，
单独立项；本脚本只把缺口变成可见数字，默认不阻断。

用法：
    python check-action-pins.py                # 全量，打印未钉版清单
    python check-action-pins.py --only A,B     # 只扫指定仓
    python check-action-pins.py --quiet        # 只打印汇总
    python check-action-pins.py --fail-on-tag  # 有未钉版即 rc=1（未来接门禁用）

退出码：0=完成（默认只报）；1=`--fail-on-tag` 且存在未钉版；2=取数不可用。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
DESIRED = os.path.join(ROOT, "governance", "desired-state.json")
OWNER = "ReSerendipity"

SHA = re.compile(r"@[0-9a-f]{40}$")
USES = re.compile(r"^\s*(?:- )?uses:\s*(\S+)")
WORKFLOW_DIR = ".github/workflows"


def gh_api(path: str, raw: bool = False) -> tuple[str | None, str | None]:
    args = ["gh", "api", path]
    if raw:
        args += ["-H", "Accept: application/vnd.github.raw"]
    proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", check=False)
    if proc.returncode == 0:
        return proc.stdout, None
    lines = (proc.stderr or "").strip().splitlines()
    return None, lines[-1] if lines else "unknown"


def scan_repo(name: str) -> tuple[list[tuple[str, str, str]], str | None]:
    listing, err = gh_api(f"repos/{OWNER}/{name}/contents/{WORKFLOW_DIR}")
    if err:
        return [], err
    try:
        files = json.loads(listing or "[]")
    except json.JSONDecodeError:
        return [], "workflow 目录不是 JSON"
    out: list[tuple[str, str, str]] = []
    for item in files:
        fname = item.get("name", "")
        if not fname.endswith((".yml", ".yaml")):
            continue
        text, perr = gh_api(f"repos/{OWNER}/{name}/contents/{WORKFLOW_DIR}/{fname}", raw=True)
        if perr:
            continue
        for line in (text or "").splitlines():
            match = USES.match(line)
            if not match:
                continue
            ref = match.group(1)
            if ref.startswith("./"):
                continue
            if not SHA.search(ref):
                out.append((name, fname, ref))
    return out, None


def select_repos(specs: dict, only: set[str], include_archived: bool) -> list[str]:
    """归档仓只读：既改不了 workflow，也不再维护，钉版欠账按 §19.4 豁免。"""
    return [spec["name"] for spec in specs["repos"]
            if (not only or spec["name"] in only)
            and (include_archived or spec.get("lifecycle") != "archived")]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="")
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument("--fail-on-tag", action="store_true")
    parser.add_argument("--include-archived", action="store_true")
    args = parser.parse_args(argv)

    with open(DESIRED, encoding="utf-8") as handle:
        specs = json.load(handle)
    only = {item.strip() for item in args.only.split(",") if item.strip()}
    names = select_repos(specs, only, args.include_archived)

    rows: list[tuple[str, str, str]] = []
    skipped: list[str] = []
    errors: list[str] = []
    for name in names:
        found, err = scan_repo(name)
        rows.extend(found)
        if not err:
            continue
        # 私有仓无 workflows 读取权限（403）或仓库已归档/删除（404）属预期，记跳过不算失败。
        if "403" in err or "404" in err or "Not Found" in err:
            skipped.append(f"{name}: {err}")
        else:
            errors.append(f"{name}: {err}")

    if not args.quiet:
        for repo, workflow, ref in rows:
            print(f"{repo}\t{workflow}\t{ref}")

    repos = sorted({row[0] for row in rows})
    print(
        f"汇总：扫描 {len(names)} 仓 · 未钉版 {len(rows)} 处 · 涉及 {len(repos)} 仓"
        f" · 跳过 {len(skipped)} · 取数失败 {len(errors)}"
    )
    if not args.quiet:
        for item in (skipped + errors)[:10]:
            print(f"  ! {item}")
    print("口径：仅要求 `uses:` 钉 40 位 SHA；`./` 本地复用与 reusable workflow 调用点另见 audit-drift。")
    if args.fail_on_tag and rows:
        return 1
    if errors and len(errors) == len(names):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

