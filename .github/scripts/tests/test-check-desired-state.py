#!/usr/bin/env python3

from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "check-desired-state.py"
SPEC = importlib.util.spec_from_file_location("check_desired_state", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)


class DesiredStateSelfCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = {
            "version": 2,
            "owner": "Test-Owner",
            "defaults": {"default_branch": "main", "delete_branch_on_merge": True},
            "rules": {
                "lifecycle": {"active": {"audit": "weekly", "allow_new_features": True}},
                "delivery": {"tool": {"sections": ["1", "2"]}},
                "distribution": {"none": {"checks": []}},
            },
            "repos": [
                {
                    "name": "Demo-Tool",
                    "visibility": "private",
                    "delivery": "tool",
                    "distribution": ["none"],
                    "lifecycle": "active",
                    "risk": [],
                    "backup": "github-only",
                }
            ],
            "pending_delete": [],
            "reusable_workflows": {"pinned_ref": "a" * 40, "callers": []},
        }
        self.write("governance/desired-state.json", json.dumps(self.data))
        self.write(
            ".github/workflows/drift-audit.yml",
            "on:\n"
            "  schedule:\n"
            "    - cron: '0 4 * * 1'\n"
            "  pull_request:\n"
            "    paths:\n"
            "      - 'governance/templates/**'\n"
            "      - 'docs/agent-contract.md'\n"
            "      - 'docs/INDEX.md'\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  drift:\n"
            "    steps:\n"
            "      - run: python3 .github/scripts/audit-drift.py --lifecycle active\n",
        )
        self.write(".github/scripts/audit-drift.py", 'parser.add_argument("--lifecycle")\n')
        self.write("docs/agent-contract.md", "contract\n")
        self.write("governance/templates/agent-contract.md", "contract\n")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write(self, relative: str, content: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    def run_check(self) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return CHECKER.check_root(self.root)

    def test_clean_fixture(self) -> None:
        self.assertEqual(self.run_check(), 0)

    def test_monthly_cadence_missing(self) -> None:
        self.data["rules"]["lifecycle"]["maintenance"] = {"audit": "monthly"}
        repo = copy.deepcopy(self.data["repos"][0])
        repo.update(name="Demo-Maintenance", lifecycle="maintenance")
        self.data["repos"].append(repo)
        self.write("governance/desired-state.json", json.dumps(self.data))
        self.assertEqual(self.run_check(), 1)

    def test_requires_distribution_rejects_none(self) -> None:
        # 公开 service 仓没有部署目标仍须判红（ADR-0026 只豁免私有演进期）。
        self.data["rules"]["delivery"]["service"] = {
            "sections": ["1"],
            "requires_distribution": True,
        }
        repo = copy.deepcopy(self.data["repos"][0])
        repo.update(name="Demo-Public-Service", delivery="service", visibility="public")
        self.data["repos"].append(repo)
        self.write("governance/desired-state.json", json.dumps(self.data))
        self.assertEqual(self.run_check(), 1)

    def test_private_service_allows_none_during_staging(self) -> None:
        # ADR-0026 决策 2：私有 service 允许 distribution=none（演进期未部署）。
        self.data["rules"]["delivery"]["service"] = {
            "sections": ["1"],
            "requires_distribution": True,
        }
        repo = copy.deepcopy(self.data["repos"][0])
        repo.update(name="Demo-Private-Service", delivery="service", visibility="private")
        self.data["repos"].append(repo)
        self.write("governance/desired-state.json", json.dumps(self.data))
        self.assertEqual(self.run_check(), 0)

    def test_archived_requires_distribution_does_not_require_live_channel(self) -> None:
        self.data["rules"]["lifecycle"]["archived"] = {"audit": "skip", "allow_push": False}
        self.data["rules"]["delivery"]["service"] = {
            "sections": ["1"],
            "requires_distribution": True,
        }
        repo = copy.deepcopy(self.data["repos"][0])
        repo.update(name="Demo-Archived-Service", delivery="service", lifecycle="archived")
        self.data["repos"].append(repo)
        self.write("governance/desired-state.json", json.dumps(self.data))
        self.assertEqual(self.run_check(), 0)

    def test_unpinned_reusable_ref(self) -> None:
        self.data["reusable_workflows"]["pinned_ref"] = "main"
        self.write("governance/desired-state.json", json.dumps(self.data))
        self.assertEqual(self.run_check(), 1)

    def test_missing_reusable_workflow(self) -> None:
        self.data["reusable_workflows"]["callers"] = [
            {
                "repo": "Demo-Tool",
                "file": ".github/workflows/ci.yml",
                "workflow": "missing.yml",
            }
        ]
        self.write("governance/desired-state.json", json.dumps(self.data))
        self.assertEqual(self.run_check(), 1)

    def test_contract_byte_drift(self) -> None:
        self.write("docs/agent-contract.md", "contract\r\n")
        self.assertEqual(self.run_check(), 1)

    def test_unpinned_external_action(self) -> None:
        path = self.root / ".github/workflows/drift-audit.yml"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "      - uses: actions/checkout@v4\n", encoding="utf-8")
        self.assertEqual(self.run_check(), 1)

    def test_drift_pr_paths_must_cover_checked_files(self) -> None:
        path = self.root / ".github/workflows/drift-audit.yml"
        text = path.read_text(encoding="utf-8").replace("      - 'docs/INDEX.md'\n", "")
        path.write_text(text, encoding="utf-8")
        self.assertEqual(self.run_check(), 1)

    def test_machine_absolute_path_is_rejected(self) -> None:
        self.write(".github/scripts/install.ps1", "$root = 'C:/Users/Test/repo'\n")
        self.assertEqual(self.run_check(), 1)

    def test_git_add_all_is_rejected(self) -> None:
        self.write(".github/scripts/scaffold.sh", "git add -A\n")
        self.assertEqual(self.run_check(), 1)

    def test_invalid_json_is_unavailable(self) -> None:
        self.write("governance/desired-state.json", "{")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(CHECKER.main(["--root", str(self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
