#!/usr/bin/env python3
"""regen-inventory.py 的正反例测试（无第三方依赖，python -m unittest 可跑）。

覆盖：§4 表与 JSON 一致（正例）、可见性漂移（负例）、缺 naming_reason（负例）、
JSON 新增仓未入表（负例）、--write 修复后回归绿（正例）。
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "regen-inventory.py"

TEMPLATE = """# Guidelines

## 4. 现网仓库命名对照（§1.4 数据附表，2026-12-13 更新，{rows} 行）

### 例外名（品牌 / 系统保留名 / 已登记命名债务，{exc} 个）

> **何为例外名**：已对外使用、改名代价高于规范收益的名字。

| 仓库 | 可见性 | delivery | 例外依据 |
|---|---|---|---|
{exc_rows}

### Train Case（{tc} 个）

| 仓库 | 可见性 | delivery |
|---|---|---|
{tc_rows}

> 2026-12-13 变更：示例叙事。

## 5. 变更流程
"""


def repo(name, visibility, delivery, **extra):
    item = {
        "name": name,
        "visibility": visibility,
        "delivery": delivery,
        "distribution": ["none"],
        "lifecycle": "active",
        "risk": [],
        "backup": "github-only",
    }
    item.update(extra)
    return item


class RegenInventoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "governance").mkdir()
        self.state = {
            "version": 2,
            "owner": "ReSerendipity",
            "repos": [
                repo("A", "public", "release", naming_class="exception", naming_reason="品牌连写（§1）"),
                repo("B", "public", "tool"),
                repo("K", "private", "backup"),
            ],
        }
        self.guide_text = TEMPLATE.format(
            rows=2,
            exc=1,
            tc=1,
            exc_rows="| A | public | release | 品牌连写（§1） |",
            tc_rows="| B | public | tool |",
        )
        self.write()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self) -> None:
        (self.root / "governance" / "desired-state.json").write_text(
            json.dumps(self.state, ensure_ascii=False), encoding="utf-8"
        )
        (self.root / "governance" / "REPOSITORY_GUIDELINES.md").write_text(
            self.guide_text, encoding="utf-8"
        )

    def run_check(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *args, "--root", str(self.root)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_clean(self) -> None:
        proc = self.run_check("--check")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("2 行", proc.stdout)

    def test_visibility_drift(self) -> None:
        self.state["repos"][1]["visibility"] = "private"
        self.write()
        proc = self.run_check("--check")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("漂移", proc.stderr)

    def test_missing_reason(self) -> None:
        del self.state["repos"][0]["naming_reason"]
        self.write()
        proc = self.run_check("--check")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("naming_reason", proc.stderr)

    def test_new_repo_not_in_table(self) -> None:
        self.state["repos"].append(repo("C", "private", "content"))
        self.write()
        proc = self.run_check("--check")
        self.assertEqual(proc.returncode, 1)

    def test_write_then_clean(self) -> None:
        self.state["repos"].append(repo("C", "private", "content"))
        self.write()
        self.assertEqual(self.run_check("--check").returncode, 1)
        proc = self.run_check("--write")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.run_check("--check").returncode, 0)
        text = (self.root / "governance" / "REPOSITORY_GUIDELINES.md").read_text(encoding="utf-8")
        self.assertIn("| C | private | content |", text)
        self.assertIn("3 行", text)
        self.assertIn("示例叙事", text)  # 表后变更叙事不被覆盖


if __name__ == "__main__":
    unittest.main(verbosity=2)
