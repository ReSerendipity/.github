# 治理地图与维护者索引

> 适用范围：`ReSerendipity/.github` 治理枢纽。本文只描述本仓结构与执行关系；政策正文以 `governance/` 为准。

## 1. 目录职责树

```text
.
├── governance/                  # 政策单一事实来源
│   ├── REPOSITORY_GUIDELINES.md # 人读规范 §1–§22
│   ├── GOVERNANCE-EXCLUSIONS.md # 分档、例外与豁免登记
│   ├── desired-state.json       # 机器可读期望状态与复用工作流调用点
│   ├── decisions/               # ADR：决策理由与历史
│   └── templates/               # 下游仓派生模板
├── .github/
│   ├── workflows/               # CI、漂移审计、DCO、质量与安全载体
│   ├── scripts/                 # 只读检查器与仓库脚手架
│   └── scripts/tests/           # 正反例、纯函数与临时仓测试
├── docs/
│   ├── INDEX.md                 # 公开文档总索引
│   ├── GOVERNANCE_MAP.md        # 本文：结构、入口与命令
│   └── agent-contract.md        # Agent 契约 v2 的 tracked 副本
├── local/                       # 本机维护层；仅两份台账按 ADR-0019 入库
│   ├── agents/GOTCHAS.md        # 踩坑台账
│   ├── agents/REVISION_LOG.md   # 根 AGENTS.md 修订台账
│   └── hooks/                   # 本机 pre-push 包装器（不入库）
├── _archive/                    # 历史文档与审计快照
├── README.md                    # 对外说明与快速开始
├── ARCHITECTURE.md              # 本仓组件、依赖方向与影响面
├── CONTRIBUTING.md              # 贡献与 DCO
├── SECURITY.md                  # 安全披露
├── CODE_OF_CONDUCT.md           # 行为准则
└── SUPPORT.md                   # 支持入口
```

## 2. 规范 → 文件 → 工作流

| 规范/事实源 | 主要文件 | 执行载体 | 维护入口 |
|---|---|---|---|
| 治理正文 | `governance/REPOSITORY_GUIDELINES.md` | `audit-drift.py`、`check-release-standard.sh` | 改口径前先提 ADR，并同步索引 |
| 仓库定位 | `governance/desired-state.json` | `check-governance-consistency.sh`、`check-repo-registry.sh`、`audit-drift.py` | 增删/改档须同步排除数组与派生文档；§4 两张表由 `governance/scripts/regen-inventory.py --write` 回填，不手改 |
| 例外与豁免 | `governance/GOVERNANCE-EXCLUSIONS.md` | `audit-drift.py`、两份排除数组、`self-purify.yml` | 新例外先登记理由与解除条件 |
| Agent 契约 | `governance/templates/agent-contract.md` | `docs/agent-contract.md`、`drift-audit.yml` | 两份副本必须逐字节一致 |
| 新仓骨架 | `governance/templates/*` | `scaffold-repo.sh` | 生成后人工补定位、台账与平台设置 |
| 社区健康文件 | 根 `SECURITY.md` / `CONTRIBUTING.md` / `CODE_OF_CONDUCT.md` / `SUPPORT.md` | GitHub 组织默认回退、`audit-drift.py` | 只在真实通道与承诺变化时更新 |
| 提交签名 | `CONTRIBUTING.md`、`check-signoff.sh` | `ci.yml`、`dco-signoff.yml` | 每个新提交带 `Signed-off-by` |
| 提交身份邮箱门禁 | 规范 §17.2（ADR-0039）、`.github/scripts/templates/commit-msg` / `pre-push` | `commit-msg` 白名单、`pre-push` 待推送提交扫描、`audit-drift.py` 最新 5 提交兜底、`install-dco-hook.sh [--with-pre-push]` | 身份只用本人 noreply（`259081123+ReSerendipity@users.noreply.github.com` 或旧式 `ReSerendipity@users.noreply.github.com`），禁止自拟旧式 noreply 与 `*.local`；逃生阀 `SKIP_GOVERNANCE_HOOKS=1` |
| 工作流质量 | `.github/workflows/*.yml` | `ci.yml` 的 actionlint/YAML、反例测试 | 改 workflow 必须跑静态与语义检查 |
| README 图真实性 | `REPOSITORY_GUIDELINES.md` §8.1 | `readme-image-provenance.yml` | 新图换名、记录来源、不得伪造 UI |
| 期望状态本地 wiring | `desired-state.json` + 本地 workflow/文件 | `check-desired-state.py` | 离线自检；不替代远端漂移审计 |
| workflow 供应链 | 各仓 `.github/workflows/**`、规范 §19.4 | `check-action-pins.py`、`drift-audit.yml` | 阻断（`--fail-on-tag`）；`uses:` 钉 40 位 SHA，归档仓按 lifecycle 豁免 |
| AI 代码审查（CodeRabbit） | 公开非归档仓 `.coderabbit.yaml`、规范 §12.5 条款 11 / ADR-0034 | `audit-drift.py` 必需文件断言；`scaffold-repo.sh --public` 生成 | 安装名单 = 全部公开仓（Only select），在 GitHub 安装设置页手选；新增公开仓 / 转私有 / 删仓时同步勾选或移除 |
| 公开仓安全基线 / 月度复扫 | 规范 §22（§22.1–§22.3，ADR-0037）、`governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md` | `audit-drift.py`（公开仓安全开关断言）、`scaffold-repo.sh` 人工接入清单、月度复扫 SOP | 新公开仓按 §22.1 建仓并 1 周内复查；每月按 §22.3 出 20 列 CSV + 对比报告 |

## 3. 维护者索引

| 要做什么 | 先读 | 必改/必查 | 验证 |
|---|---|---|---|
| 新增或下架仓库 | `desired-state.json`、规范 §4/§15 | 改 JSON → `regen-inventory.py --write` → §4 表与标题计数自动回填；再同步两份排除数组、治理 README、例外表与派生计数 | `check-repo-registry.sh`、`check-governance-consistency.sh`、`audit-drift.py`、`regen-inventory.py --check` |
| 改变治理口径 | 规范相关章节、ADR 索引 | 新 ADR、规范正文、受影响脚本与文档 | 相关反例测试 + 远端 CI |
| 修改门禁脚本 | 脚本与对应规范章节 | 正反例测试、退出码口径、调用 workflow | `run-negative-tests.sh` 或对应测试 |
| 修改 reusable workflow | workflow 头部维护约定 | `desired-state.json` 的调用点与 pin、试点仓 | actionlint + 手动冒烟 |
| 更新 Agent 契约 | 模板与 `docs/agent-contract.md` | 两份逐字节同步 | `check-desired-state.py`、`audit-drift.py` |
| 新建仓库 | `scaffold-repo.sh` 用法 | 生成骨架、定位登记、平台设置、本地台账；公开仓按 §22.1 开安全开关并 1 周内复查 | 脚手架反例 + 登记差集 |
| 执行月度复扫 / 处置依赖豁免 | 规范 §22.2 / §22.3、`DEPENDENCY_EXEMPTION_TEMPLATE.md` | 20 列 CSV + 对比报告（阈值 T1–T7）；豁免 Issue 按模板建、`tolerable_risk` 引用、到期复审 | `audit-drift.py`、阈值逐项证据、遗留清单交 owner 升级 |
| 处理安全风险 | `SECURITY.md`、workflow permissions/token | 最小权限、完整 SHA、secret 扫描 | gitleaks、Scorecard、drift audit |
| 更新公开文档 | `docs/INDEX.md`、根 README | 索引、链接、计数、图片来源 | 本地链接检查、README 图审计 |

## 4. 构建、运行与测试

本仓没有可安装制品或发布包；“构建”是生成新仓骨架，“运行”是执行校验脚本或 GitHub Actions。

```bash
# 离线自检：desired-state 与本地工作流/文件 wiring
python -B .github/scripts/check-desired-state.py

# §4 台账生成面：--check 只比对不写盘（CI 门禁），--write 供改 JSON 后回填
python -B governance/scripts/regen-inventory.py --check

# 自检器正反例（标准库 unittest，不需要 gh/网络）
python -B .github/scripts/tests/test-check-desired-state.py
python -B governance/scripts/tests/test_regen_inventory.py

# 现有门禁反例（Linux/CI；Windows 无 python3 时需临时 shim）
bash .github/scripts/tests/run-negative-tests.sh

# PowerShell 台账门禁正反例
pwsh -NoProfile -File .github/scripts/tests/check-ledger-gate.ps1

# 远端只读对账（需要 gh 与相应凭据）
bash .github/scripts/check-repo-registry.sh
bash .github/scripts/check-governance-consistency.sh --public-only
python -B .github/scripts/audit-drift.py

# 生成新仓本地骨架（不创建远端）
bash .github/scripts/scaffold-repo.sh <Repo-Name> --private --delivery tool --repos-root <parent-dir>
```

退出码统一为：`0` = clean；`1` = 发现 gap；`2` = 输入/环境无法判定。`check-desired-state.py` 当前只做本地静态 wiring 检查：它能证明声明、文件、schedule、pin 与本地引用是否对齐，不能证明下游仓远端内容、平台保护、Secret 实际权限或 Action 运行终态。

## 5. 变更边界

- 不改 `desired-state.json` 时，不要顺手改仓定位；改定位必须走完整同步链。
- 不改 workflow 时，不要把本地脚本新增检查写成“CI 已强制”。
- 不改治理口径时，不把本审计报告中的建议直接复制成政策正文。
- 任何远端写入、平台设置、依赖升级、PR 或合并默认需要单独授权；2026-12-13 owner 已明确授权本轮「逐个执行任务」的治理修复，超出本轮的远端写入仍需重新确认。
