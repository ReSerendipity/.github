#!/usr/bin/env python3
"""治理漂移审计：以 governance/desired-state.json 为期望状态，逐仓比对 GitHub 实际状态。

只读：全部经 `gh api` 发 GET，不产生任何远端写入。
退出码：0=clean；1=drift；2=无法判定（取数失败 / 输入非法）。

判定口径（与 REPOSITORY_GUIDELINES 的两轴模型一致）：
- 存在性、可见性、默认分支、归档状态、delete_branch_on_merge：全部仓库。
- 分支保护与 ruleset：仅 public + active + 非 policy 仓强制；private 仓因 Free 计划
  无服务器侧保护能力，记 SKIP（能力缺口，不判红）；maintenance 仓的 ruleset 建议
  但非必需，不判红。ruleset 不只校验名字：`governance-baseline` 必须含
  deletion / non_fast_forward / pull_request / required_status_checks 且检查清单非空，
  `tag-protection-v` 必须含 deletion / non_fast_forward / update。
- 必需文件：全部仓库需 README.md；delivery=release 另需 CHANGELOG.md 与
  docs/release-governance.md；§12.5 通用工程件按 visibility/delivery 分档
  （非归档非 backup：`.editorconfig` + `.github/CODEOWNERS`；公开仓另需
  `.github/dependabot.yml` + `.coderabbit.yaml` + `SECURITY.md` + `CODE_OF_CONDUCT.md`
  （后两者根 / `.github/` / `docs/` 任一即可）；公开 release/service/policy 另需
  `CONTRIBUTING.md`（同样三位置任一）；
  release/service/policy 与 5 个复杂 tool 另需 `ARCHITECTURE.md`）。
- SKILL.md 位置：只允许 `skills/<name>/SKILL.md`；`docs/` 下出现即 drift；
  有 `skills/` 必须有 `skills/README.md` 索引（§12.5 条款 9）。
- 契约一致性：公开非归档仓必须有 docs/agent-contract.md，且与
  governance/templates/agent-contract.md 逐字节一致（§7.3）；私有仓有则比对、无则跳过。
- 本地治理文档：非归档仓不得跟踪任何 AGENTS.md（§7.1）；可按仓登记
  `tracked_agents_allow` 前缀例外（私有资产备份仓）。
- 归档状态：archived 仓 README 必须含「状态：暂时归档」声明；非归档仓不得保留该声明
  （§15.7 / §18.1）。
- 仓库描述：非空、≤350 字符、`中文 | English` 双语格式（§21，2026-12-30 增补）。
- 公开仓安全基线（§22.1，2027-01-01 新增，ADR-0037）：公开且非 archived、非 fork 仓断言
  Dependabot alerts（GET vulnerability-alerts：204 开启 / 404 未开）、Dependabot security updates
  （automated-security-fixes.enabled）、secret_scanning + push_protection（repo 元数据），
  以及 Code scanning 启用（default setup state=configured，或文件树含
  .github/workflows/codeql.yml 的 workflow-based 分析）；令牌读不到记 limited，不判红。
- 提交身份邮箱（§17.2，2027-01-02 新增，ADR-0039）：非 archived、非 fork 仓读取默认分支最新 5 个提交，
  author/committer 邮箱命中「旧式无数字 ID 的 <名>@users.noreply.github.com 且非本人」或
  「*.local / @local 自拟邮箱」即判 DRIFT；带 +<id> 的现代 noreply 与普通邮箱放行。
  读取失败记 unverified（不判红）。
- 复用工作流 SHA 固定：pinned_ref 为空时跳过（阶段 4 前）；非空时逐个调用点断言；
  私有仓的调用点对当前凭据不可见时记 UNVERIFIABLE（与 check_repo 同口径），公开仓读取失败仍记 fatal。
- exceptions（rewq）：只校验 `.gitignore` 仍排除声明的 scope，不限制正常提交。
- 未登记仓（2026-11-01 新增）：远程可见但 desired-state 无的仓判 DRIFT；带上 --only /
  --delivery / --lifecycle 过滤时跳过该项，避免单仓排查被无关差集打断。
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
DESIRED_PATH = os.path.join(ROOT, "governance", "desired-state.json")
REGISTRY_SCRIPT = os.path.join(SCRIPT_DIR, "check-repo-registry.sh")


def upstream_fork_names():
    """沿用 check-repo-registry.sh 的 EXCLUDED_UPSTREAM_FORK（ADR-0031），不另立第四份清单。"""
    try:
        with open(REGISTRY_SCRIPT, encoding="utf-8") as handle:
            text = handle.read()
    except OSError:
        return set()
    m = re.search(r'^EXCLUDED_UPSTREAM_FORK="([^"]*)"', text, re.MULTILINE)
    return set(m.group(1).split()) if m else set()

BASE_FILES = ("README.md",)
RELEASE_FILES = ("CHANGELOG.md", "docs/release-governance.md")
# §12.5 通用工程件（2026-11-03 新增）：非归档、非 backup 仓必检前两项；
# dependabot 仅公开仓；ARCHITECTURE.md 按 delivery 或复杂 tool 白名单。
COMMON_FILES = (".editorconfig", ".github/CODEOWNERS")
# §12.5 条款 10：社区健康文件按可见性 / delivery 分档。
PUBLIC_FILES = (".github/dependabot.yml",)
# §12.5 条款 11（2026-12-31 新增，ADR-0034）：公开非归档仓必带 CodeRabbit 配置。
CODERABBIT_FILE = ".coderabbit.yaml"
# §22.1（2027-01-01 新增，ADR-0037）：已有 workflow-based CodeQL 分析的仓等效于 Code scanning 启用。
PUBLIC_SECURITY_WORKFLOWS = (
    ".github/workflows/codeql.yml",
    ".github/workflows/codeql-analysis.yml",
)
SECURITY_FILES = ("SECURITY.md", ".github/SECURITY.md", "docs/SECURITY.md")
COC_FILES = ("CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md", "docs/CODE_OF_CONDUCT.md")
CONTRIBUTING_FILES = ("CONTRIBUTING.md", ".github/CONTRIBUTING.md", "docs/CONTRIBUTING.md")
CONTRIBUTING_DELIVERIES = ("release", "service", "policy")
ARCH_COMPLEX_TOOLS = (
    "ComfyUI-Exp",
    "GameShell",
    "Image-Scrapers",
    "OrbitCube",
    "Website-Site-Toolchain",
)
# §17.2 / ADR-0039（2027-01-02 新增）：提交身份邮箱允许清单（仅本人 noreply，含旧式兼容）。
IDENTITY_ALLOWED_EMAILS = {
    "259081123+reserendipity@users.noreply.github.com",
    "reserendipity@users.noreply.github.com",
}
IDENTITY_COMMITS_SAMPLE = 5
RULESET_RULES = {
    "governance-baseline": ("branch", ("deletion", "non_fast_forward", "pull_request", "required_status_checks")),
    "tag-protection-v": ("tag", ("deletion", "non_fast_forward", "update")),
}
RULESET_REQUIRED = tuple(RULESET_RULES)
# 新仓暂无近 60 天成功检查时按 §2 暂不绑定 required check，但必须显式登记。
# 2026-12-13：Layered-Compact 的 quality-gate 已复位并绑上 required check（ADR-0027），
# 名单清空。保留机制而不是删分支，是让后续「暂缓」必须留字；空集合由单测守护。
RULESET_EMPTY_CHECKS_ALLOWED: set[str] = set()
CONTRACT_PATH = "docs/agent-contract.md"
CONTRACT_TEMPLATE = os.path.join(ROOT, "governance", "templates", "agent-contract.md")
ARCHIVE_MARKER = "状态：暂时归档"


def normalize_text(text):
    """统一换行并去掉尾部空行，用于逐字节契约比对。"""
    return text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")


def load_contract_template():
    try:
        with open(CONTRACT_TEMPLATE, encoding="utf-8-sig") as handle:
            return normalize_text(handle.read()), None
    except OSError as exc:
        return None, f"读取契约模板失败：{exc}"


def gh_api(path):
    """调用 gh api GET；返回 (data, error)。"""
    try:
        proc = subprocess.run(
            ["gh", "api", "--method", "GET", path],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        return None, "本机未找到 gh CLI"
    if proc.returncode != 0:
        return None, (proc.stderr or proc.stdout or "").strip()
    if not (proc.stdout or "").strip():
        return {}, None  # 204 No Content（如 vulnerability-alerts 开启态）
    try:
        return json.loads(proc.stdout), None
    except json.JSONDecodeError as exc:
        return None, f"响应不是合法 JSON：{exc}"


def gh_file(owner, repo, path):
    """读取仓库内单个文件的文本内容；返回 (text, error)。"""
    data, err = gh_api(f"repos/{owner}/{repo}/contents/{path}")
    if data is None:
        return None, err
    content = data.get("content") or ""
    try:
        return base64.b64decode(content).decode("utf-8", "replace"), None
    except (ValueError, TypeError) as exc:
        return None, f"base64 解码失败：{exc}"


def not_found(err):
    return "HTTP 404" in err or "Not Found" in err


def suspicious_identity_email(email):
    """ADR-0039：判断提交邮箱是否疑似串号 / 自拟身份。

    - 旧式无数字 ID 的 <name>@users.noreply.github.com 会归属同名 GitHub 账号：仅放行
      本人旧式地址，其余视为串号风险；
    - *.local / @local 为自拟本地身份（不归属任何账号），同样判可疑；
    - 带 +<id> 的现代 noreply 与普通邮箱属正常上游 / 贡献者身份，不拦截。
    """
    value = (email or "").strip().lower()
    if not value:
        return False
    if value.endswith("@users.noreply.github.com"):
        local = value.split("@", 1)[0]
        if "+" in local:
            return False
        return value not in IDENTITY_ALLOWED_EMAILS
    if value.endswith(".local") or value.endswith("@local"):
        return True
    return False


def check_commit_identity(owner, name):
    """ADR-0039 远端兜底：默认分支最新 5 个提交的 author/committer 邮箱校验。

    返回 (drift_list, error)；读取失败返回 (None, err)，由调用方记 unverified。
    """
    data, err = gh_api(
        f"repos/{owner}/{name}/commits?per_page={IDENTITY_COMMITS_SAMPLE}"
    )
    if data is None:
        return None, err
    drift = []
    if not isinstance(data, list):
        return drift, None
    for item in data:
        if not isinstance(item, dict):
            continue
        sha = str(item.get("sha", ""))[:10]
        commit = item.get("commit") or {}
        for role in ("author", "committer"):
            ident = commit.get(role) or {}
            email = ident.get("email")
            if suspicious_identity_email(email):
                drift.append(
                    f"提交 {sha} 的 {role} 邮箱疑似串号 / 自拟身份：{email}（ADR-0039）"
                )
    return drift, None


def check_public_security(owner, name, facts, paths):
    """§22.1 公开仓安全基线（ADR-0037）：平台开关 + Code scanning 启用。

    只对 public 且非 archived、非 fork 仓调用。返回 (drift, limited)；
    令牌读不到 / 接口报错记 limited（不判 DRIFT），与 dboM 的降级口径一致。
    """
    drift = []
    limited = []

    # B1 Dependabot alerts：204 无 body（gh_api 归一为 {}）即开启；404 为未开启。
    data, err = gh_api(f"repos/{owner}/{name}/vulnerability-alerts")
    if data is None:
        if not_found(err):
            drift.append("Dependabot alerts 未开启（§22.1 B1）")
        else:
            limited.append(f"vulnerability-alerts 读取受限：{err}")

    # B2 Dependabot security updates
    data, err = gh_api(f"repos/{owner}/{name}/automated-security-fixes")
    if data is None:
        limited.append(f"automated-security-fixes 读取受限：{err}")
    elif not data.get("enabled"):
        drift.append("Dependabot security updates 未开启（§22.1 B2）")

    # B4 Secret scanning + push protection（来自 repo 元数据）
    analysis = facts.get("security_and_analysis")
    if not isinstance(analysis, dict) or not analysis:
        limited.append("security_and_analysis")
    else:
        if ((analysis.get("secret_scanning") or {}).get("status")) != "enabled":
            drift.append("Secret scanning 未开启（§22.1 B4）")
        if ((analysis.get("secret_scanning_push_protection") or {}).get("status")) != "enabled":
            drift.append("push protection 未开启（§22.1 B4）")

    # B3 Code scanning：default setup configured，或已有 workflow-based codeql 分析。
    data, err = gh_api(f"repos/{owner}/{name}/code-scanning/default-setup")
    if data is None:
        limited.append(f"code-scanning/default-setup 读取受限：{err}")
    elif data.get("state") == "configured":
        pass
    elif any(item in paths for item in PUBLIC_SECURITY_WORKFLOWS):
        pass
    else:
        drift.append(
            "Code scanning 未启用（§22.1 B3：default setup 非 configured 且无 workflow-based codeql.yml）"
        )

    return drift, limited


def check_repo(owner, spec, template_text):
    name = spec["name"]
    out = {
        "name": name,
        "visible": False,
        "drift": [],
        "unverified": [],
        "skipped": [],
        "limited": [],
        "fatal": [],
    }

    facts, err = gh_api(f"repos/{owner}/{name}")
    if facts is None:
        if not_found(err) and spec["visibility"] == "private":
            out["unverified"].append("私有仓对当前凭据不可见，跳过全部平台项")
        elif not_found(err):
            out["drift"].append("仓库不存在或对当前凭据不可见")
        else:
            out["fatal"].append(f"读取仓库元数据失败：{err}")
        return out

    out["visible"] = True
    # delete_branch_on_merge / 分支保护 / ruleset 仅对 admin 可读。Actions 默认
    # GITHUB_TOKEN 对其它仓只有 read 权限，读到的 dboM 恒为 false，不能当真值。
    is_admin = bool((facts.get("permissions") or {}).get("admin"))

    actual_vis = "private" if facts.get("private") else "public"
    if actual_vis != spec["visibility"]:
        out["drift"].append(f"可见性 {actual_vis} ≠ 期望 {spec['visibility']}")
    out["remote_id"] = facts.get("id")
    out["remote_name"] = facts.get("name")
    if facts.get("name") and facts.get("name") != name:
        out["drift"].append(
            f"仓库已改名为 {facts.get('name')}（id {facts.get('id')}），台账仍用旧名"
        )

    want_archived = spec["lifecycle"] == "archived"
    if bool(facts.get("archived")) != want_archived:
        out["drift"].append(
            f"归档状态 archived={bool(facts.get('archived'))} ≠ 期望 {want_archived}"
        )

    # §21 仓库描述：非空、中英双语分隔、≤350 字符（2026-12-30 增补）。
    desc = (facts.get("description") or "").strip()
    if not desc:
        out["drift"].append("仓库描述缺失（§21）")
    elif len(desc) > 350:
        out["drift"].append(f"仓库描述超过 350 字符（{len(desc)} 字符，§21）")
    else:
        parts = [part.strip() for part in desc.split("|")]
        zh_ok = any("\u4e00" <= ch <= "\u9fff" for ch in parts[0])
        en_ok = len(parts) == 2 and any(ch.isascii() and ch.isalpha() for ch in parts[1])
        if len(parts) != 2 or not zh_ok or not en_ok:
            out["drift"].append("仓库描述不符合 §21 双语格式（应为「中文 | English」）")

    branch = facts.get("default_branch")
    if branch != "main":
        out["drift"].append(f"默认分支 {branch!r} ≠ 'main'")

    if not want_archived:
        if not is_admin:
            out["limited"].append("delete_branch_on_merge")
            out["limited"].append("allow_auto_merge")
        else:
            if not facts.get("delete_branch_on_merge"):
                out["drift"].append("delete_branch_on_merge=false")
            # §19.2：公开仓必须开 auto-merge；私有仓受 Free 计划限制，不判欠账。
            if actual_vis == "public" and not facts.get("allow_auto_merge"):
                out["drift"].append("allow_auto_merge=false（公开仓应开启）")

    required_protection = (
        actual_vis == "public"
        and spec["lifecycle"] == "active"
        and spec["delivery"] != "policy"
    )
    if required_protection and not is_admin:
        out["limited"].append("分支保护")
        out["limited"].append("ruleset")
    elif required_protection:
        protection, perr = gh_api(f"repos/{owner}/{name}/branches/{branch or 'main'}")
        if protection is None:
            out["unverified"].append(f"分支保护读取失败：{perr}")
        elif not protection.get("protected"):
            out["drift"].append("main 分支未受保护")
        rulesets, rerr = gh_api(f"repos/{owner}/{name}/rulesets")
        if rulesets is None:
            out["unverified"].append(f"ruleset 读取失败：{rerr}")
        else:
            # 按「规则集合」而不是名字判定：等价的 ruleset 可以叫别的名字
            # （如 .github 自身的 `main: CI 必需检查 + 禁止直推/强推/删除`）。
            details = {}
            for item in rulesets:
                if not isinstance(item, dict) or not item.get("id"):
                    continue
                detail, derr = gh_api(
                    f"repos/{owner}/{name}/rulesets/{item.get('id')}"
                )
                if detail is None:
                    out["unverified"].append(
                        f"ruleset {item.get('name')} 规则读取失败：{derr}"
                    )
                    continue
                details[item.get("id")] = detail
            missing = []
            for rs_name, (target, expected_rules) in RULESET_RULES.items():
                candidates = []
                # 新仓暂无成功检查时允许先缺 required_status_checks，但其余三项
                # （删分支 / 禁强推 / PR）必须在位；缺检查单独判欠账。
                match_rules = tuple(
                    rule for rule in expected_rules
                    if not (rs_name == "governance-baseline" and rule == "required_status_checks")
                )
                for item in rulesets:
                    detail = details.get(item.get("id")) if isinstance(item, dict) else None
                    if not detail or detail.get("target") != target:
                        continue
                    rules = [
                        rule for rule in (detail.get("rules") or [])
                        if isinstance(rule, dict)
                    ]
                    actual_rules = {rule.get("type") for rule in rules}
                    if set(match_rules) <= actual_rules:
                        candidates.append((item, rules, actual_rules))
                if not candidates:
                    missing.append(rs_name)
                    continue
                chosen = next(
                    (cand for cand in candidates if cand[0].get("name") == rs_name),
                    candidates[0],
                )
                _item, rules, actual_rules = chosen
                if rs_name == "governance-baseline":
                    lacking = [
                        rule for rule in expected_rules
                        if rule not in actual_rules
                    ]
                    if lacking and not (
                        lacking == ["required_status_checks"]
                        and name in RULESET_EMPTY_CHECKS_ALLOWED
                    ):
                        out["drift"].append(
                            "ruleset governance-baseline 缺少规则：" + "、".join(lacking)
                        )
                if rs_name == "governance-baseline" and "required_status_checks" in actual_rules:
                    rule = next(
                        (rule for rule in rules if rule.get("type") == "required_status_checks"),
                        {},
                    )
                    checks = (rule.get("parameters") or {}).get("required_status_checks")
                    if not checks and name not in RULESET_EMPTY_CHECKS_ALLOWED:
                        out["drift"].append(
                            "ruleset governance-baseline 的 required_status_checks 为空"
                        )
            if missing:
                out["drift"].append("缺少 ruleset：" + "、".join(missing))
    elif actual_vis == "private" and spec["lifecycle"] == "active":
        out["skipped"].append("私有仓无服务器侧保护能力（Free 计划），跳过保护项")

    paths = None
    tree, terr = gh_api(f"repos/{owner}/{name}/git/trees/{branch or 'main'}?recursive=1")
    if tree is None:
        if not_found(terr) and out["drift"]:
            pass  # 仓库已判不存在，不再叠加取树失败
        else:
            out["fatal"].append(f"读取文件树失败：{terr}")
    else:
        paths = {node.get("path") for node in tree.get("tree", [])}
        required = list(BASE_FILES)
        if spec["delivery"] == "release":
            required += list(RELEASE_FILES)
        # §12.5 通用工程件：archived 与 backup 仓不参与；私有仓 dependabot 可豁免（见
        # GOVERNANCE-EXCLUSIONS.md §十一），此处只对公开仓强制。
        if not want_archived and spec["delivery"] != "backup":
            required += list(COMMON_FILES)
            if spec["visibility"] == "public":
                required += list(PUBLIC_FILES)
                required.append(CODERABBIT_FILE)  # §12.5 条款 11（ADR-0034）
                if not any(item in paths for item in SECURITY_FILES):
                    out["drift"].append(
                        "缺少必需文件 SECURITY.md（根 / .github/ / docs/ 任一，§12.5 条款 10）")
                if not any(item in paths for item in COC_FILES):
                    out["drift"].append(
                        "缺少必需文件 CODE_OF_CONDUCT.md（根 / .github/ / docs/ 任一，§12.5 条款 10）")
                if spec["delivery"] in CONTRIBUTING_DELIVERIES and not any(
                        item in paths for item in CONTRIBUTING_FILES):
                    out["drift"].append(
                        "缺少必需文件 CONTRIBUTING.md（根 / .github/ / docs/ 任一，§12.5 条款 10）")
            if spec["delivery"] in ("release", "service", "policy") or name in ARCH_COMPLEX_TOOLS:
                required.append("ARCHITECTURE.md")
        for item in required:
            if item not in paths:
                out["drift"].append(f"缺少必需文件 {item}")

        # §12.5 条款 9：SKILL.md 只能在 skills/<name>/ 下，docs/ 下出现即位置不合规。
        misplaced = sorted(p for p in paths if p.startswith("docs/") and p.rsplit("/", 1)[-1] == "SKILL.md")
        if misplaced:
            out["drift"].append(
                "docs/ 下的 SKILL.md 位置不合规（应为 skills/<name>/SKILL.md）：" + "、".join(misplaced[:3]))
        if "skills/README.md" not in paths and any(p.startswith("skills/") for p in paths):
            out["drift"].append("有 skills/ 但缺 skills/README.md 索引（§12.5 条款 9）")

        # §7.1 非归档仓不得跟踪 AGENTS.md；私有资产备份仓可按 tracked_agents_allow 放行。
        if not want_archived:
            allow = tuple(str(item) for item in (spec.get("tracked_agents_allow") or ()) if str(item))
            tracked_agents = [
                path
                for path in paths
                if path.rsplit("/", 1)[-1] == "AGENTS.md"
                and not any(path.startswith(prefix) for prefix in allow)
            ]
            if tracked_agents:
                out["drift"].append(
                    "跟踪了 AGENTS.md（§7.1 应仅本地保留）：" + "、".join(sorted(tracked_agents)[:5])
                )

        # §7.3 公开契约逐字节一致：公开非归档仓必须存在；私有仓有则比对、无则跳过。
        if not want_archived and CONTRACT_PATH in paths:
            contract, cerr = gh_file(owner, name, CONTRACT_PATH)
            if contract is None:
                out["unverified"].append(f"读取 {CONTRACT_PATH} 失败：{cerr}")
            elif template_text is not None and normalize_text(contract) != template_text:
                out["drift"].append(
                    f"{CONTRACT_PATH} 与 governance/templates/agent-contract.md 不一致（§7.3）"
                )
        elif not want_archived and spec["visibility"] == "public":
            out["drift"].append(f"缺少 {CONTRACT_PATH}（§7.3 公开契约）")

        # §15.7 / §18.1 归档声明：归档仓必须有；非归档仓不得残留。
        if "README.md" in paths:
            readme, rerr = gh_file(owner, name, "README.md")
            if readme is None:
                out["unverified"].append(f"读取 README.md 失败：{rerr}")
            else:
                has_marker = ARCHIVE_MARKER in readme
                if want_archived and not has_marker:
                    out["drift"].append("归档仓 README 缺少「状态：暂时归档」声明（§15.7）")
                elif not want_archived and has_marker:
                    out["drift"].append("非归档仓 README 仍保留「状态：暂时归档」声明（§18.1 状态）")

    # §22.1（2027-01-01 新增，ADR-0037）：公开、非归档、非 fork 仓的安全开关基线。
    if actual_vis == "public" and not want_archived and not facts.get("fork"):
        sec_drift, sec_limited = check_public_security(owner, name, facts, paths or set())
        out["drift"].extend(sec_drift)
        out["limited"].extend(sec_limited)

    # §17.2 / ADR-0039（2027-01-02 新增）：非归档、非 fork 仓最新提交的身份邮箱兜底。
    if not want_archived and not facts.get("fork"):
        ident_drift, ident_err = check_commit_identity(owner, name)
        if ident_drift is None:
            out["unverified"].append(f"提交身份邮箱读取失败：{ident_err}")
        else:
            out["drift"].extend(ident_drift)

    return out


def check_exception(owner, name, spec, visible):
    out = {
        "name": name,
        "drift": [],
        "unverified": [],
        "skipped": [],
        "limited": [],
        "fatal": [],
    }
    if spec.get("rule") != "no-private-key-upload":
        out["skipped"].append(f"未知例外规则 {spec.get('rule')!r}，未校验")
        return out
    text, err = gh_file(owner, name, ".gitignore")
    if text is None:
        if not_found(err) and not visible:
            out["unverified"].append("私有仓对当前凭据不可见，跳过例外校验")
        elif not_found(err):
            out["drift"].append("缺少 .gitignore")
        else:
            out["fatal"].append(f"读取 .gitignore 失败：{err}")
        return out
    scope = (spec.get("scope") or "").strip()
    lines = {line.strip() for line in text.splitlines()}
    if scope not in lines:
        out["drift"].append(f".gitignore 不再排除 {scope}")
    tracked, terr = gh_api(f"repos/{owner}/{name}/git/trees/main?recursive=1")
    if tracked is None:
        if not_found(terr) and not visible:
            out["unverified"].append("私有仓对当前凭据不可见，跳过密钥目录跟踪校验")
        else:
            out["fatal"].append(f"读取文件树失败：{terr}")
    else:
        leaked = [
            node["path"]
            for node in tracked.get("tree", [])
            if scope and str(node.get("path", "")).startswith(scope)
        ]
        if leaked:
            out["drift"].append(f"已跟踪密钥目录内容：{', '.join(leaked[:5])}")
    return out


def check_pins(owner, pins, selected, visibility):
    out = {"name": "复用工作流 SHA 固定", "drift": [], "unverified": [], "skipped": [], "limited": [], "fatal": []}
    ref = (pins.get("pinned_ref") or "").strip()
    callers = [c for c in pins.get("callers", []) if c.get("repo") in selected]
    if not callers:
        return None
    if not ref:
        out["skipped"].append(
            f"pinned_ref 为空，阶段 4 前跳过（待校验 {len(callers)} 个调用点）"
        )
        return out
    for caller in callers:
        repo, path, workflow = caller.get("repo"), caller.get("file"), caller.get("workflow")
        expected = (caller.get("ref") or ref).strip()
        text, err = gh_file(owner, repo, path)
        if text is None:
            if not_found(err or "") and visibility.get(repo) == "private":
                out["unverified"].append(f"{repo}/{path}：私有仓对当前凭据不可见，跳过 pin 校验")
            else:
                out["fatal"].append(f"{repo}/{path} 读取失败：{err}")
            continue
        lines = [
            line.strip()
            for line in text.splitlines()
            if "uses:" in line and str(workflow) in line
        ]
        if not lines:
            out["drift"].append(f"{repo}/{path} 找不到 {workflow} 的调用点")
            continue
        for line in lines:
            # 允许行尾注释（# pinned YYYY-MM-DD）：只取 @ 后的 ref 字段比对。
            actual = line.rsplit("@", 1)[-1].split()[0].strip()
            if actual != expected:
                out["drift"].append(f"{repo}/{path} 未固定到 {expected[:12]}：{line}")
    return out


def load_desired(path):
    try:
        # 期望状态可能由 PowerShell 写出而带 UTF-8 BOM，统一按 utf-8-sig 读取。
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle), None
    except OSError as exc:
        return None, f"读取期望状态失败：{exc}"
    except json.JSONDecodeError as exc:
        return None, f"期望状态不是合法 JSON：{exc}"


def list_remote_repos(owner):
    """列出当前凭据可见的账号仓；返回 ([{name, id}], 错误)。

    测试或离线核对可设 AUDIT_DRIFT_REMOTE_NAMES=<文件>，每行一个仓名；
    可写 `name<TAB>id` 以覆盖改名归并判据，不触碰远端。
    """
    override = os.environ.get("AUDIT_DRIFT_REMOTE_NAMES")
    if override:
        try:
            with open(override, encoding="utf-8") as handle:
                rows = []
                for line in handle:
                    if not line.strip():
                        continue
                    parts = line.rstrip("\n").split("\t")
                    rows.append(
                        {"name": parts[0].strip(), "id": parts[1].strip() if len(parts) > 1 else None}
                    )
                return rows, None
        except OSError as exc:
            return None, f"读取 AUDIT_DRIFT_REMOTE_NAMES 失败：{exc}"
    try:
        proc = subprocess.run(
            ["gh", "repo", "list", owner, "--limit", "500", "--json", "name,id"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        return None, "本机未找到 gh CLI"
    if proc.returncode != 0:
        return None, (proc.stderr or proc.stdout or "").strip()
    try:
        rows = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return None, f"gh repo list 输出不是 JSON：{exc}"
    return [
        {"name": row.get("name"), "id": row.get("id")}
        for row in rows
        if isinstance(row, dict) and row.get("name")
    ], None


def main(argv):
    parser = argparse.ArgumentParser(description="治理漂移审计（只读）")
    parser.add_argument("--owner", default=None, help="覆盖 desired-state.json 的 owner")
    parser.add_argument("--only", default="", help="只审计指定仓库，逗号分隔")
    parser.add_argument("--delivery", default="", help="只审计指定 delivery，逗号分隔")
    parser.add_argument("--lifecycle", default="", help="只审计指定 lifecycle，逗号分隔")
    parser.add_argument("--exclude-archived", action="store_true", help="按 §15.2 跳过 lifecycle=archived 的仓")
    args = parser.parse_args(argv)

    desired, err = load_desired(DESIRED_PATH)
    if desired is None:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2

    owner = args.owner or desired.get("owner")
    if not owner:
        print("ERROR: 期望状态缺少 owner", file=sys.stderr)
        return 2

    template_text, terr = load_contract_template()
    if template_text is None:
        print(f"ERROR: {terr}", file=sys.stderr)
        return 2

    repos = desired.get("repos") or []
    only = {item.strip() for item in args.only.split(",") if item.strip()}
    deliveries = {item.strip() for item in args.delivery.split(",") if item.strip()}
    lifecycles = {item.strip() for item in args.lifecycle.split(",") if item.strip()}

    known = {spec.get("name") for spec in repos}
    unknown = only - known
    if unknown:
        print(f"ERROR: --only 含期望状态里不存在的仓库：{', '.join(sorted(unknown))}", file=sys.stderr)
        return 2

    selected = [
        spec
        for spec in repos
        if (not only or spec["name"] in only)
        and (not deliveries or spec["delivery"] in deliveries)
        and (not lifecycles or spec["lifecycle"] in lifecycles)
        and (not args.exclude_archived or spec["lifecycle"] != "archived")
    ]
    if not selected:
        print("ERROR: 过滤后没有可审计的仓库", file=sys.stderr)
        return 2

    unregistered = []
    pending_names = set(desired.get("pending_delete") or [])
    upstream_forks = upstream_fork_names()
    remote_counts = None
    remote_rows = []
    filtered = bool(only or deliveries or lifecycles)
    if not filtered:
        remote_rows, rerr = list_remote_repos(owner)
        if rerr:
            print(f"ERROR: 远程仓清单取数失败：{rerr}", file=sys.stderr)
            return 2

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda spec: check_repo(owner, spec, template_text), selected))

    if remote_rows:
        known_all = {spec.get("name") for spec in repos}
        # 改名归并：远程新名与某个期望仓的 repo id 相同，视为同一仓改名，
        # 不报「未登记」，但在该仓结果上判改名漂移（旧名不得 PASS）。
        id_to_result = {
            result.get("remote_id"): result
            for result in results
            if result.get("remote_id")
        }
        for row in remote_rows:
            remote_name = row.get("name")
            if not remote_name or remote_name in known_all or remote_name in pending_names or remote_name in upstream_forks:
                continue
            same = id_to_result.get(row.get("id")) if row.get("id") else None
            if same is not None:
                note = f"远程已改名为 {remote_name}（id {row.get('id')}），台账仍用旧名"
                if note not in same["drift"]:
                    same["drift"].append(note)
                continue
            unregistered.append(remote_name)
        unregistered.sort()
        remote_counts = (len(remote_rows), len(known_all))

    for name, spec in (desired.get("exceptions") or {}).items():
        target = next((item for item in results if item["name"] == name), None)
        if target is None:
            continue
        extra = check_exception(owner, name, spec, target.get("visible", False))
        for key in ("drift", "unverified", "skipped", "fatal"):
            target[key].extend(extra[key])

    pins_result = check_pins(
        owner,
        desired.get("reusable_workflows") or {},
        {s["name"] for s in selected},
        {spec.get("name"): spec.get("visibility") for spec in repos},
    )
    all_rows = results + ([pins_result] if pins_result else [])

    lines = [
        "治理漂移审计",
        f"  期望源：governance/desired-state.json  owner={owner}  仓库 {len(selected)} 个",
        "  口径：只读 gh api；私有仓不可见或令牌无 admin 权限时，对应项记 UNVERIFIABLE / PARTIAL（不判红），"
        "完整覆盖需在本地用 owner 凭据运行。",
    ]
    if remote_counts is not None:
        lines.append(
            f"  远程可见：{remote_counts[0]} 个仓（desired-state {remote_counts[1]} 个；"
            "差额为当前凭据不可见的私有仓，需 GOVERNANCE_READ_PAT）"
        )
    lines.append("")
    counts = {"PASS": 0, "PARTIAL": 0, "DRIFT": 0, "UNVERIFIABLE": 0, "SKIP": 0}
    drift_details = []
    unverified_details = []
    fatal_details = []
    limited_fields = set()

    for result in all_rows:
        problems = result["drift"]
        unverified = result["unverified"]
        skipped = result["skipped"]
        limited = result.get("limited") or []
        fatal = result["fatal"]
        limited_fields.update(limited)
        fatal_details.extend(f"{result['name']}: {item}" for item in fatal)
        if problems:
            status = "DRIFT"
            counts["DRIFT"] += 1
            drift_details.extend(f"{result['name']}: {item}" for item in problems)
        elif unverified:
            status = "UNVERIFIABLE"
            counts["UNVERIFIABLE"] += 1
            unverified_details.extend(f"{result['name']}: {item}" for item in unverified)
        elif limited:
            status = "PARTIAL"
            counts["PARTIAL"] += 1
        elif skipped:
            status = "SKIP"
            counts["SKIP"] += 1
        else:
            status = "PASS"
            counts["PASS"] += 1
        lines.append(f"{status:<13}{result['name']}")
        for item in problems:
            lines.append(f"               - {item}")
        for item in unverified:
            lines.append(f"               ? {item}")
        for item in skipped:
            lines.append(f"               · {item}")

    lines.append("")
    if unregistered:
        lines.append(f"未登记仓：{len(unregistered)} 个（远程可见、desired-state 无；见漂移明细）")
        drift_details.extend(f"{name}: 未登记（远程有、desired-state 无）" for name in unregistered)
    if pending_names:
        lines.append(
            f"待删除仓（不登记）：{len(pending_names)} 个 —— "
            + "、".join(sorted(pending_names))
        )
    if pins_result:
        lines.append(
            f"汇总：{len(results)} 仓 + 1 项横切校验 · PASS {counts['PASS']} · PARTIAL {counts['PARTIAL']} · "
            f"DRIFT {counts['DRIFT']} · UNVERIFIABLE {counts['UNVERIFIABLE']} · SKIP {counts['SKIP']}"
        )
    else:
        lines.append(
            f"汇总：{len(results)} 仓 · PASS {counts['PASS']} · PARTIAL {counts['PARTIAL']} · "
            f"DRIFT {counts['DRIFT']} · UNVERIFIABLE {counts['UNVERIFIABLE']} · SKIP {counts['SKIP']}"
        )
    if limited_fields:
        lines.append(
            "口径受限：当前令牌无 admin 权限，"
            + " / ".join(sorted(limited_fields))
            + " 未校验（Actions 默认 GITHUB_TOKEN）；完整覆盖需在本地用 owner 凭据运行。"
        )
    if drift_details:
        lines.append("漂移明细：")
        lines.extend(f"  - {item}" for item in drift_details)
    if unverified_details:
        lines.append("无法判定：")
        lines.extend(f"  - {item}" for item in unverified_details)
    if fatal_details:
        lines.append("取数失败：")
        lines.extend(f"  - {item}" for item in fatal_details)

    if fatal_details:
        lines.append("结论：无法判定（rc=2）")
        code = 2
    elif drift_details:
        lines.append("结论：drift（rc=1）")
        code = 1
    else:
        lines.append("结论：clean（rc=0）")
        code = 0

    report = "\n".join(lines)
    print(report)
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(report + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
