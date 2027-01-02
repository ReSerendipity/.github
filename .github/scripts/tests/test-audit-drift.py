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
OWN_EMAIL = "259081123+ReSerendipity@users.noreply.github.com"
DEFAULT_COMMITS = [
    {
        "sha": "a" * 40,
        "commit": {
            "author": {"name": "Doro", "email": OWN_EMAIL},
            "committer": {"name": "Doro", "email": OWN_EMAIL},
        },
    }
]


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


def fake_api(facts, rs_name="custom-name", baseline_rules=None, tag_rules=None,
             files=None, vuln=None, asf=None, default_setup=None, commits=None):
    baseline_rules = baseline_rules or rules(
        "deletion", "non_fast_forward", "pull_request",
        "required_status_checks", checks=("ci",),
    )
    tag_rules = tag_rules or rules("deletion", "non_fast_forward", "update")
    files = files or FILES
    vuln_result = ({}, None) if vuln is None else vuln
    asf_result = ({"enabled": True, "paused": False}, None) if asf is None else asf
    setup_result = ({"state": "configured"}, None) if default_setup is None else default_setup
    commits_result = (DEFAULT_COMMITS, None) if commits is None else commits

    def _api(path):
        if path.endswith("/branches/main"):
            return {"protected": True}, None
        if "/commits?per_page=" in path:
            return commits_result
        if path.endswith("/rulesets"):
            return [
                {"id": 1, "name": rs_name, "target": "branch"},
                {"id": 2, "name": "tag-protection-v", "target": "tag"},
            ], None
        if path.endswith("/rulesets/1"):
            return {"target": "branch", "rules": baseline_rules}, None
        if path.endswith("/rulesets/2"):
            return {"target": "tag", "rules": tag_rules}, None
        if path.endswith("/vulnerability-alerts"):
            return vuln_result
        if path.endswith("/automated-security-fixes"):
            return asf_result
        if path.endswith("/code-scanning/default-setup"):
            return setup_result
        if "/git/trees/" in path:
            return files, None
        if path.endswith("/contents/README.md"):
            return {"content": README}, None
        if path.startswith("repos/o/"):
            return facts, None
        return None, "HTTP 404"

    return _api


def public_spec(name="Repo", lifecycle="active"):
    return {
        "name": name, "visibility": "public", "delivery": "tool",
        "lifecycle": lifecycle, "distribution": ["none"], "risk": [],
    }


def public_facts(name="Repo", **overrides):
    facts = {
        "name": name, "id": "R_sec", "private": False, "archived": False, "fork": False,
        "default_branch": "main", "delete_branch_on_merge": True,
        "allow_auto_merge": True, "permissions": {"admin": True},
        "security_and_analysis": {
            "secret_scanning": {"status": "enabled"},
            "secret_scanning_push_protection": {"status": "enabled"},
            "dependabot_security_updates": {"status": "enabled"},
        },
    }
    facts.update(overrides)
    return facts


def security_drift(out):
    return [item for item in out["drift"] if "§22.1" in item]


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


    def test_public_security_baseline_pass(self):
        """§22.1：公开非归档非 fork 仓开关全开时不得报 §22.1 漂移。"""
        with patch.object(audit, "gh_api", side_effect=fake_api(public_facts())):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        self.assertEqual(security_drift(out), [])

    def test_public_security_baseline_flags_disabled_switches(self):
        """§22.1 B1/B2/B3/B4：未开启的开关必须判 drift。"""
        facts = public_facts(security_and_analysis={
            "secret_scanning": {"status": "disabled"},
            "secret_scanning_push_protection": {"status": "disabled"},
            "dependabot_security_updates": {"status": "disabled"},
        })
        api = fake_api(
            facts,
            vuln=(None, "gh: Vulnerability alerts are disabled. (HTTP 404)"),
            asf=({"enabled": False, "paused": False}, None),
            default_setup=({"state": "not-configured"}, None),
        )
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        text = "\n".join(security_drift(out))
        self.assertIn("§22.1 B1", text)
        self.assertIn("§22.1 B2", text)
        self.assertIn("§22.1 B3", text)
        self.assertIn("Secret scanning 未开启（§22.1 B4）", text)
        self.assertIn("push protection 未开启（§22.1 B4）", text)

    def test_public_security_baseline_accepts_workflow_codeql(self):
        """§22.1 B3：default setup 非 configured 但有 codeql.yml 的 workflow-based 分析应视为启用。"""
        files = {"tree": [
            {"path": "README.md"}, {"path": ".editorconfig"},
            {"path": ".github/workflows/codeql.yml"},
        ]}
        api = fake_api(public_facts(), files=files, default_setup=({"state": "not-configured"}, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        self.assertNotIn("§22.1 B3", "\n".join(security_drift(out)))

    def test_public_security_baseline_limited_when_unreadable(self):
        """令牌读不到安全接口 / security_and_analysis 时记 limited，不判 drift。"""
        facts = public_facts()
        del facts["security_and_analysis"]
        api = fake_api(
            facts,
            vuln=(None, "gh: Resource not accessible by integration (HTTP 403)"),
            asf=(None, "gh: Resource not accessible by integration (HTTP 403)"),
            default_setup=(None, "gh: Resource not accessible by integration (HTTP 403)"),
        )
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        self.assertEqual(security_drift(out), [])
        limited = "\n".join(out["limited"])
        self.assertIn("vulnerability-alerts 读取受限", limited)
        self.assertIn("automated-security-fixes 读取受限", limited)
        self.assertIn("code-scanning/default-setup 读取受限", limited)
        self.assertIn("security_and_analysis", limited)

    def test_public_security_baseline_skips_archived_fork_private(self):
        """§22.1 不适用于 archived / fork / private 仓。"""
        archived = public_facts("Repo", archived=True)
        api = fake_api(archived, vuln=(None, "HTTP 404"), asf=({"enabled": False}, None),
                       default_setup=({"state": "not-configured"}, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec("Repo", lifecycle="archived"), "# contract\n")
        self.assertEqual(security_drift(out), [])
        self.assertFalse(any("§22.1" in item for item in out["limited"]))

        fork_facts = public_facts("Repo", fork=True)
        api = fake_api(fork_facts, vuln=(None, "HTTP 404"), asf=({"enabled": False}, None),
                       default_setup=({"state": "not-configured"}, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        self.assertEqual(security_drift(out), [])
        self.assertFalse(any("§22.1" in item for item in out["limited"]))

        private_spec = dict(public_spec(), visibility="private")
        private_facts = public_facts("Repo", id="R_priv", permissions={"admin": True})
        private_facts["private"] = True
        api = fake_api(private_facts, vuln=(None, "HTTP 404"), asf=({"enabled": False}, None),
                       default_setup=({"state": "not-configured"}, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", private_spec, "# contract\n")
        self.assertEqual(security_drift(out), [])
        self.assertFalse(any("§22.1" in item for item in out["limited"]))

    def test_identity_email_helper(self):
        """ADR-0039：可疑身份邮箱判定（旧式 noreply 串号 / .local 自拟 / 现代 noreply 放行）。"""
        for bad in (
            "doro@users.noreply.github.com",
            "bot@users.noreply.github.com",
            "zwork@local",
            "dev@tts-multimodel.local",
        ):
            self.assertTrue(audit.suspicious_identity_email(bad), bad)
        for ok in (
            OWN_EMAIL,
            "259081123+reserendipity@users.noreply.github.com",
            "ReSerendipity@users.noreply.github.com",
            "12345+someone@users.noreply.github.com",
            "noreply@github.com",
            "zengyangc@outlook.com",
            "",
        ):
            self.assertFalse(audit.suspicious_identity_email(ok), ok)

    def test_latest_commit_suspicious_email_reports_drift(self):
        """ADR-0039：默认分支最新提交的 author/committer 命中可疑邮箱必须判 drift。"""
        bad_commits = [
            {
                "sha": "b" * 40,
                "commit": {
                    "author": {"name": "Doro", "email": "doro@users.noreply.github.com"},
                    "committer": {"name": "Doro", "email": "doro@users.noreply.github.com"},
                },
            }
        ]
        api = fake_api(public_facts(), commits=(bad_commits, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        self.assertTrue(any("ADR-0039" in item for item in out["drift"]))
        self.assertTrue(any("doro@users.noreply.github.com" in item for item in out["drift"]))

    def test_latest_commit_own_email_passes(self):
        """ADR-0039：本人 noreply 与带 +id 的上游 noreply 不得误报。"""
        commits = [
            {
                "sha": "c" * 40,
                "commit": {
                    "author": {"name": "Doro", "email": OWN_EMAIL},
                    "committer": {"name": "Doro", "email": OWN_EMAIL},
                },
            },
            {
                "sha": "d" * 40,
                "commit": {
                    "author": {"name": "Upstream", "email": "12345+upstream@users.noreply.github.com"},
                    "committer": {"name": "GitHub", "email": "noreply@github.com"},
                },
            },
        ]
        api = fake_api(public_facts(), commits=(commits, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        self.assertFalse(any("ADR-0039" in item for item in out["drift"]))

    def test_latest_commit_identity_skipped_for_fork_and_archived(self):
        """ADR-0039：fork 与 archived 仓跳过最新提交身份邮箱检查。"""
        bad_commits = [
            {
                "sha": "e" * 40,
                "commit": {
                    "author": {"email": "bot@users.noreply.github.com"},
                    "committer": {"email": "bot@users.noreply.github.com"},
                },
            }
        ]
        fork_facts = public_facts("Repo", fork=True)
        api = fake_api(fork_facts, commits=(bad_commits, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec(), "# contract\n")
        self.assertFalse(any("ADR-0039" in item for item in out["drift"]))
        archived_facts = public_facts("Repo", archived=True)
        api = fake_api(archived_facts, commits=(bad_commits, None))
        with patch.object(audit, "gh_api", side_effect=api):
            out = audit.check_repo("o", public_spec("Repo", lifecycle="archived"), "# contract\n")
        self.assertFalse(any("ADR-0039" in item for item in out["drift"]))


if __name__ == "__main__":
    unittest.main()
