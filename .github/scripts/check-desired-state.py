#!/usr/bin/env python3
"""Offline consistency check for desired-state and local governance wiring."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
USES_RE = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)", re.MULTILINE)
CRON_RE = re.compile(r"cron:\s*['\"]([^'\"]+)['\"]")
POLICY_FILES = (
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "ARCHITECTURE.md",
    ".editorconfig",
    ".github/CODEOWNERS",
    ".github/dependabot.yml",
    "docs/agent-contract.md",
    "governance/REPOSITORY_GUIDELINES.md",
    "governance/GOVERNANCE-EXCLUSIONS.md",
    "governance/desired-state.json",
    "governance/decisions/README.md",
    "governance/templates/agent-contract.md",
    "governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md",
    ".github/workflows/ci.yml",
    ".github/workflows/drift-audit.yml",
    ".github/scripts/check-governance-consistency.sh",
    ".github/scripts/audit-drift.py",
)
DISTRIBUTION_ANCHORS = {
    "sha256": re.compile(r"sha256", re.IGNORECASE),
    "release-notes": re.compile(r"release[-_ ]notes|发布说明", re.IGNORECASE),
    "rollback": re.compile(r"rollback|回滚", re.IGNORECASE),
    "trivy": re.compile(r"trivy", re.IGNORECASE),
    "provenance": re.compile(r"provenance", re.IGNORECASE),
    "sbom": re.compile(r"sbom", re.IGNORECASE),
    "deploy-rollback": re.compile(
        r"deploy.*rollback|rollback.*deploy|部署.*回滚|回滚.*部署", re.IGNORECASE
    ),
    "version-tag-consistency": re.compile(
        r"version.*tag|tag.*version|版本.*tag|tag.*版本", re.IGNORECASE
    ),
    "integrity": re.compile(r"integrity|完整性", re.IGNORECASE),
}


class InputError(Exception):
    pass


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise InputError(f"读取失败：{path}: {exc}") from exc


def load_desired(root: Path) -> dict:
    path = root / "governance" / "desired-state.json"
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        raise InputError(f"JSON 解析失败：{path}: {exc}") from exc
    if not isinstance(data, dict):
        raise InputError("desired-state.json 顶层必须是对象")
    for key in ("owner", "rules", "repos", "reusable_workflows"):
        if key not in data:
            raise InputError(f"desired-state.json 缺少 {key}")
    if not isinstance(data["rules"], dict) or not isinstance(data["repos"], list):
        raise InputError("desired-state.json 的 rules/repos 类型非法")
    return data


def cron_cadence(expression: str) -> str | None:
    fields = expression.split()
    if len(fields) != 5:
        return None
    day_of_month, day_of_week = fields[2], fields[4]
    if day_of_week != "*":
        return "weekly"
    if day_of_month != "*":
        return "monthly"
    return None


def executable_lines(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


def check_root(root: Path) -> int:
    data = load_desired(root)
    rules = data["rules"]
    repos = data["repos"]
    failures: list[str] = []
    checks = 0

    def expect(condition: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not condition:
            failures.append(message)

    names = [repo.get("name") for repo in repos if isinstance(repo, dict)]
    expect(all(isinstance(name, str) and name for name in names), "存在缺少 name 的仓条目")
    expect(len(names) == len(set(names)), "仓名存在重复")
    known_names = set(names)
    lifecycles = rules.get("lifecycle") or {}
    deliveries = rules.get("delivery") or {}
    distributions = rules.get("distribution") or {}

    invalid_fields: list[str] = []
    missing_distribution: list[str] = []
    naming_errors: list[str] = []
    used_distributions: set[str] = set()
    used_lifecycles: set[str] = set()
    for repo in repos:
        if not isinstance(repo, dict):
            continue
        name = repo.get("name", "<unnamed>")
        lifecycle = repo.get("lifecycle")
        delivery = repo.get("delivery")
        dist = repo.get("distribution")
        naming_class = repo.get("naming_class")
        naming_reason = repo.get("naming_reason")
        if naming_class not in (None, "exception"):
            naming_errors.append(f"{name}: naming_class={naming_class!r}")
        if naming_class == "exception" and not (
            isinstance(naming_reason, str) and naming_reason.strip()
        ):
            naming_errors.append(f"{name}: naming_class=exception 缺少 naming_reason")
        if naming_class != "exception" and naming_reason:
            naming_errors.append(f"{name}: 非 exception 仓不应填写 naming_reason")
        if lifecycle not in lifecycles:
            invalid_fields.append(f"{name}: lifecycle={lifecycle!r}")
        else:
            used_lifecycles.add(lifecycle)
        if delivery not in deliveries:
            invalid_fields.append(f"{name}: delivery={delivery!r}")
        if not isinstance(dist, list) or not dist:
            invalid_fields.append(f"{name}: distribution 必须是非空数组")
            continue
        for item in dist:
            if item not in distributions:
                invalid_fields.append(f"{name}: distribution={item!r}")
            else:
                used_distributions.add(item)
        # archived 仓保留历史 distribution 事实，但不要求仍有在线部署/分发能力（§15.2/§15.7）。
        # 私有 service 允许「演进期未部署」：distribution=none 不触发 §10 部署检查；
        # 转 public 前必须补部署目标或改判 delivery（§15.3，ADR-0026）。
        staged_private_service = delivery == "service" and repo.get("visibility") == "private"
        if (
            lifecycle != "archived"
            and (deliveries.get(delivery) or {}).get("requires_distribution")
            and set(dist) <= {"none"}
            and not staged_private_service
        ):
            missing_distribution.append(str(name))
    expect(not naming_errors, "命名例外字段不合法：" + "；".join(naming_errors))
    expect(not invalid_fields, "字段引用无规则：" + "；".join(invalid_fields))
    expect(not missing_distribution, "requires_distribution 但仅 distribution=none：" + "；".join(missing_distribution))

    pending = data.get("pending_delete") or []
    expect(not (set(pending) & known_names), "pending_delete 与 repos 重叠")

    pins = data["reusable_workflows"]
    pinned_ref = (pins.get("pinned_ref") or "").strip()
    expect(not pinned_ref or bool(SHA_RE.fullmatch(pinned_ref)), "reusable_workflows.pinned_ref 不是 40 位 SHA")
    pin_errors: list[str] = []
    for caller in pins.get("callers") or []:
        repo = caller.get("repo")
        file = caller.get("file")
        workflow = caller.get("workflow")
        ref = (caller.get("ref") or pinned_ref).strip()
        if repo not in known_names:
            pin_errors.append(f"{repo}: 未登记")
        if not isinstance(file, str) or not file or Path(file).is_absolute() or ".." in Path(file).parts:
            pin_errors.append(f"{repo}: file 路径非法")
        if not isinstance(workflow, str) or not (root / ".github" / "workflows" / workflow).is_file():
            pin_errors.append(f"{repo}: workflow 不存在 {workflow}")
        if not SHA_RE.fullmatch(ref):
            pin_errors.append(f"{repo}: ref 不是 40 位 SHA")
    expect(not pin_errors, "复用工作流声明不一致：" + "；".join(pin_errors))

    drift_path = root / ".github" / "workflows" / "drift-audit.yml"
    audit_path = root / ".github" / "scripts" / "audit-drift.py"
    drift_text = read_text(drift_path) if drift_path.is_file() else ""
    audit_text = read_text(audit_path) if audit_path.is_file() else ""
    expect(bool(drift_text), "缺少 .github/workflows/drift-audit.yml")
    expect(bool(audit_text), "缺少 .github/scripts/audit-drift.py")
    cadences = {cadence for expr in CRON_RE.findall(drift_text) if (cadence := cron_cadence(expr))}
    for lifecycle in sorted(used_lifecycles):
        audit = (lifecycles.get(lifecycle) or {}).get("audit")
        if audit in {"weekly", "monthly"}:
            expect(audit in cadences, f"lifecycle={lifecycle} 要求 {audit}，drift-audit.yml 无对应 schedule")
        elif audit == "skip":
            expect(
                bool(re.search(r"--lifecycle|--exclude-archived", drift_text)),
                "lifecycle=archived 要求 skip，但 drift-audit.yml 未传过滤参数",
            )

    automation_files = [
        path
        for path in (root / ".github" / "scripts").glob("*")
        if path.is_file() and path.suffix in {".sh", ".py", ".ps1"}
    ] + list((root / ".github" / "workflows").glob("*.yml"))
    automation_text = "\n".join(executable_lines(read_text(path)) for path in automation_files)
    for distribution in sorted(used_distributions - {"none"}):
        required = (distributions.get(distribution) or {}).get("checks") or []
        missing = [item for item in required if item not in DISTRIBUTION_ANCHORS or not DISTRIBUTION_ANCHORS[item].search(automation_text)]
        expect(not missing, f"distribution={distribution} 本地执行件缺少检查锚点：{', '.join(missing)}")

    for repo in repos:
        if isinstance(repo, dict) and repo.get("name") == ".github" and repo.get("delivery") == "policy":
            missing = [path for path in POLICY_FILES if not (root / path).is_file()]
            expect(not missing, "policy 仓缺少必需文件：" + "；".join(missing))
            break

    contract = root / "docs" / "agent-contract.md"
    template = root / "governance" / "templates" / "agent-contract.md"
    if contract.is_file() and template.is_file():
        expect(contract.read_bytes() == template.read_bytes(), "docs/agent-contract.md 与模板不逐字节一致")
    else:
        expect(False, "缺少 agent-contract.md 或模板")

    workflow_errors: list[str] = []
    for workflow in sorted((root / ".github" / "workflows").glob("*.yml")):
        text = read_text(workflow)
        active = executable_lines(text)
        for ref in USES_RE.findall(active):
            if ref.startswith("./"):
                if not (root / ref[2:]).is_file():
                    workflow_errors.append(f"{workflow.relative_to(root)}: 本地引用不存在 {ref}")
            elif not re.search(r"@[0-9a-f]{40}$", ref):
                workflow_errors.append(f"{workflow.relative_to(root)}: action 未固定完整 SHA {ref}")
        expect(
            bool(re.search(r"^permissions:\s*\n\s+contents:\s*read\s*$", active, re.MULTILINE)),
            f"{workflow.relative_to(root)} 未声明 contents: read",
        )
        expect("pull_request_target" not in active, f"{workflow.relative_to(root)} 使用 pull_request_target")
    expect(not workflow_errors, "工作流引用/固定不一致：" + "；".join(workflow_errors))

    if "docs/INDEX.md" in drift_text or "governance/templates" in drift_text:
        paths_text = drift_text.split("pull_request:", 1)[-1] if "pull_request:" in drift_text else ""
        for required in ("governance/templates/**", "docs/agent-contract.md", "docs/INDEX.md"):
            expect(required in paths_text, f"drift-audit.yml 检查 {required}，但 PR paths 未覆盖")

    script_errors: list[str] = []
    for script in automation_files:
        if script.parent.name != "scripts":
            continue
        text = read_text(script)
        if re.search(r"[A-Za-z]:[/\\]Users[/\\]", text):
            script_errors.append(f"{script.relative_to(root)}: 含机器绝对路径")
        if re.search(r"\bgit\s+add\s+-A\b", text):
            script_errors.append(f"{script.relative_to(root)}: 使用全量暂存参数")
    expect(not script_errors, "脚本违反可移植/显式暂存约束：" + "；".join(script_errors))

    print(f"desired-state self-check root={root}")
    print(f"repos={len(repos)} checks={checks}")
    for failure in failures:
        print(f"FAIL {failure}")
    print(f"summary: PASS={checks - len(failures)} FAIL={len(failures)}")
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="离线校验 desired-state 与本地工作流/文件 wiring")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="仓库根目录")
    args = parser.parse_args(argv)
    try:
        return check_root(Path(args.root).resolve())
    except InputError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
