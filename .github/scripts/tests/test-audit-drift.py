#!/usr/bin/env python3
"""audit-drift 判定回归：不联网，mock gh_api。

覆盖三类历史缺陷：
1. 期望 private 但实际 public 时，必须按实际可见性要求保护；
2. ruleset 按规则集合而非名字匹配（等价 ruleset 换名不得误报）；
3. 远程改名必须判 drift，旧名不得 PASS。
另覆盖「新仓无成功检查」时允许暂缺 required_status_checks 的 ADR-0026 例外。
"""
from __future__ import annotations

import base64
import importlib.util
import os
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "audit-drift.py")
spec = importlib.util.spec_from_file_location("audit_drift", SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

README = base64.b64encode(b"# repo\n").decode()
FILES = {"tree": [{"path": "README.md"}, {"path": ".editorconfig"}]}


def rules(*types, checks=()):
    out = []
    for item in types:
        if item == "required_status_checks":
            out.append({
                "type": item,
                "parameters": {"required_status_checks": [{"context": c} for c in checks]},
            })
        elif item == "pull_request":
            out.append({"type": item, "parameters": {}})
        else:
            out.append({"type": item})
    return out


def fake_api(facts, rs_name="custom-name", baseline_rules=None, tag_rules=None):
    baseline_rules = baseline_rules or rules(
        "deletion", "non_fast_forward", "pull_request",
        "required_status_checks", checks=("ci",),
    )
    tag_rules = tag_rules or rules("deletion", "non_fast_forward", "update")

    def _api(path):
        if path.endswith("/branches/main"):
            return {"protected": True}, None
        if path.endswith("/rulesets"):
            return [
                {"id": 1, "name": rs_name, "target": "branch"},
                {"id": 2, "name": "tag-protection-v", "target": "tag"},
            ], None
        if path.endswith("/rulesets/1"):
            return {"target": "branch", "rules": baseline_rules}, None
        if path.endswith("/rulesets/2"):
            return {"target": "tag", "rules": tag_rules}, None
        if "/git/trees/" in path:
            return FILES, None
        if path.endswith("/contents/README.md"):
            return {"content": README}, None
        if path.startswith("repos/o/"):
            return facts, None
        return None, "HTTP 404"

    return _api


class AuditDriftTest(unittest.TestCase):
    def test_actual_public_requires_protection_and_reports_rename(self):
        spec_row = {
            "name": "OldName", "visibility": "private", "delivery": "tool",
            "lifecycle": "active", "distribution": ["none"], "risk": [],
        }
        facts = {
            "name": "NewName", "id": "R_new", "private": False, "archived": False,
            "default_branch": "main", "delete_branch_on_merge": True,
            "allow_auto_merge": True, "permissions": {"admin": True},
        }
        with patch.object(audit, "gh_api", side_effect=fake_api(facts)):
            out = audit.check_repo("o", spec_row, "# contract\n")
        self.assertTrue(any("改名为 NewName" in item for item in out["drift"]))
        self.assertFalse(any("未受保护" in item for item in out["drift"]))
        self.assertFalse(any("缺少 ruleset" in item for item in out["drift"]))

    def test_equivalent_ruleset_name_is_accepted(self):
        spec_row = {
            "name": "Repo", "visibility": "public", "delivery": "tool",
            "lifecycle": "active", "distribution": ["none"], "risk": [],
        }
        facts = {
            "name": "Repo", "id": "R_1", "private": False, "archived": False,
            "default_branch": "main", "delete_branch_on_merge": True,
            "allow_auto_merge": True, "permissions": {"admin": True},
        }
        with patch.object(audit, "gh_api", side_effect=fake_api(facts, rs_name="main: 等价规则")):
            out = audit.check_repo("o", spec_row, "# contract\n")
        self.assertFalse(any("缺少 ruleset" in item for item in out["drift"]))

    def test_empty_checks_allowlist_is_empty(self):
        """Layered-Compact 的 quality-gate 已复位，白名单不得再留任何仓名。"""
        self.assertEqual(audit.RULESET_EMPTY_CHECKS_ALLOWED, set())

    def test_empty_checks_reported_for_unlisted_repo(self):
        """未登记「暂缓」的仓缺 required check，必须判 drift。"""
        spec_row = {
            "name": "Repo", "visibility": "public", "delivery": "tool",
            "lifecycle": "active", "distribution": ["none"], "risk": [],
        }
        facts = {
            "name": "Repo", "id": "R_3", "private": False, "archived": False,
            "default_branch": "main", "delete_branch_on_merge": True,
            "allow_auto_merge": True, "permissions": {"admin": True},
        }
        baseline = rules("deletion", "non_fast_forward", "pull_request")
        with patch.object(audit, "gh_api", side_effect=fake_api(facts, baseline_rules=baseline)):
            out = audit.check_repo("o", spec_row, "# contract\n")
        self.assertTrue(any("缺少规则" in item for item in out["drift"]))

    def test_public_repo_requires_auto_merge(self):
        spec_row = {
            "name": "Repo", "visibility": "public", "delivery": "tool",
            "lifecycle": "active", "distribution": ["none"], "risk": [],
        }
        facts = {
            "name": "Repo", "id": "R_2", "private": False, "archived": False,
            "default_branch": "main", "delete_branch_on_merge": True,
            "allow_auto_merge": False, "permissions": {"admin": True},
        }
        with patch.object(audit, "gh_api", side_effect=fake_api(facts)):
            out = audit.check_repo("o", spec_row, "# contract\n")
        self.assertTrue(any("allow_auto_merge=false" in item for item in out["drift"]))

    def test_public_repo_requires_coderabbit_config(self):
        """§12.5 条款 11（ADR-0034）：公开非归档仓缺 .coderabbit.yaml 必须判 drift。"""
        spec_row = {
            "name": "Repo", "visibility": "public", "delivery": "tool",
            "lifecycle": "active", "distribution": ["none"], "risk": [],
        }
        facts = {
            "name": "Repo", "id": "R_4", "private": False, "archived": False,
            "default_branch": "main", "delete_branch_on_merge": True,
            "allow_auto_merge": True, "permissions": {"admin": True},
        }
        with patch.object(audit, "gh_api", side_effect=fake_api(facts)):
            out = audit.check_repo("o", spec_row, "# contract\n")
        self.assertTrue(any("缺少必需文件 .coderabbit.yaml" in item for item in out["drift"]))

    def test_archived_repo_exempt_from_coderabbit_config(self):
        """归档公开仓按 §12.5 条款 11 豁免 .coderabbit.yaml。"""
        spec_row = {
            "name": "Repo", "visibility": "public", "delivery": "tool",
            "lifecycle": "archived", "distribution": ["none"], "risk": [],
        }
        facts = {
            "name": "Repo", "id": "R_5", "private": False, "archived": True,
            "default_branch": "main", "delete_branch_on_merge": True,
            "allow_auto_merge": True, "permissions": {"admin": True},
        }
        with patch.object(audit, "gh_api", side_effect=fake_api(facts)):
            out = audit.check_repo("o", spec_row, "# contract\n")
        self.assertFalse(any(".coderabbit.yaml" in item for item in out["drift"]))


if __name__ == "__main__":
    unittest.main()
