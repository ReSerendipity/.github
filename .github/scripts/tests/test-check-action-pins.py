#!/usr/bin/env python3
"""check-action-pins 回归：不联网，mock gh_api。

覆盖四类判据：
1. 钉 40 位 SHA 与 `./` 本地复用不报未钉版；
2. tag（`@v4`）报未钉版；
3. 私有仓 403 / 归档仓 404 记「跳过」而不算失败；
4. `--fail-on-tag` 只在存在未钉版时 rc=1。
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "check-action-pins.py")
spec = importlib.util.spec_from_file_location("check_action_pins", SCRIPT)
pins = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pins)

WORKFLOWS = '{"name": "ci.yml", "type": "file"}, {"name": "notes.md", "type": "file"}'
PINNED = """steps:
  - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6
  - uses: ./.github/actions/local
"""
FIXTURE = os.path.join(HERE, "fixtures", "desired-state-pins.json")
TAGGED = """steps:
  - uses: actions/checkout@v4
  - uses: actions/setup-python@v6
"""


def fake_gh(workflow_text, contents_err=None):
    def gh(path, raw=False):
        if contents_err:
            return None, contents_err
        if path.endswith("/contents/.github/workflows"):
            return f"[{WORKFLOWS}]", None
        if path.endswith("/ci.yml"):
            return workflow_text, None
        return None, "404 Not Found"

    return gh


class ActionPinsTest(unittest.TestCase):
    def scan(self, gh, name='ReSerendipity'):
        with patch.object(pins, 'gh_api', gh):
            return pins.scan_repo(name)

    def run_main(self, gh, argv):
        with patch.object(pins, "gh_api", gh), \
                patch.object(pins, "DESIRED", FIXTURE), \
                contextlib.redirect_stdout(io.StringIO()):
            return pins.main(argv)

    def test_pinned_and_local_reuse_not_reported(self):
        rows, err = self.scan(fake_gh(PINNED))
        self.assertEqual(rows, [])
        self.assertIsNone(err)

    def test_tag_reported(self):
        rows, err = self.scan(fake_gh(TAGGED))
        self.assertEqual(err, None)
        self.assertEqual({row[2] for row in rows}, {"actions/checkout@v4", "actions/setup-python@v6"})

    def test_private_forbidden_counts_as_skip_not_error(self):
        rows, err = self.scan(fake_gh("", contents_err="403 Forbidden"), "Private")
        self.assertEqual(rows, [])
        self.assertIn("403", err)

    def test_fail_on_tag_returns_one_when_tag_present(self):
        rc = self.run_main(fake_gh(TAGGED), ["--only", "pins-test", "--quiet", "--fail-on-tag"])
        self.assertEqual(rc, 1)

    def test_default_mode_returns_zero_even_with_tag(self):
        rc = self.run_main(fake_gh(TAGGED), ["--only", "pins-test", "--quiet"])
        self.assertEqual(rc, 0)

    def test_archived_repos_excluded_by_default(self):
        with open(FIXTURE, encoding="utf-8") as fh:
            specs = json.load(fh)
        self.assertEqual(pins.select_repos(specs, set(), False), ["pins-test"])
        self.assertEqual(pins.select_repos(specs, set(), True), ["pins-test", "pins-archived"])
        # --only 命中归档仓时仍要尊重豁免：不把归档仓当作欠账。
        self.assertEqual(pins.select_repos(specs, {"pins-archived"}, False), [])


if __name__ == "__main__":
    unittest.main()



