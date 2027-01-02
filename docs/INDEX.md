# 文档索引（docs/INDEX）

> 最后核对：2027-01-02　｜　维护：文档整理工单 WO-DOC-B01
> 本文件是 `.github` 仓 Markdown 的机器可读总索引：本次变更纳入后，仓根 6 篇 + `docs/` 3 篇 + `governance/` 55 篇 + `.github/` 3 篇 + `local/` 2 篇 = 69 篇；另有 `_archive/` 7 篇，`git ls-files '*.md'` 总计 76 篇。本地 `AGENTS.md` 与 `local/README.internal.md` 不入库；`local/` 仅两份台账按 ADR-0019 入库。
> **权威顺序**（照 [`governance/README.md`](../governance/README.md)「权威顺序」）：本仓 `governance/` 政策文档 > 各仓 `docs/` > 各仓 `README.md`；本文件只是索引，不承载政策正文。

## 状态口径

| 状态 | 含义 |
|---|---|
| 现行 | 仍是有效政策、模板、清单或登记表 |
| 历史 | 时点记录或已被取代的记录，只作追溯 |
| 废弃 | 已被后继文档取代（ADR 被取代时在旧文首标 `Superseded by ADR-XXXX`） |
| 模板 | 供各仓复制使用的模板（正文以模板为准，改动须同步各仓副本） |
| 本地 | 仅本地保留、不入库 |

## 一、仓根入口文档

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| [`README.md`](../README.md) | 组织默认社区健康文件与复用工作流的说明入口 | 现行 | 2026-12-31 |
| `AGENTS.md`（本地，不入库） | 本仓编码代理契约（内联契约 v2 与必读内容）；GitHub 上无此文件，本地 `Read` 使用 | 本地 | 2026-12-13 |
| [`ARCHITECTURE.md`](../ARCHITECTURE.md) | 本仓结构说明：治理手册 / 模板 / 工作流 / 脚本的分工 | 现行 | 2026-12-31 |
| [`CONTRIBUTING.md`](../CONTRIBUTING.md) | 贡献指南（组织级默认） | 现行 | 2026-11-10 |
| [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md) | 行为准则（组织级默认） | 现行 | 2026-11-10 |
| [`SECURITY.md`](../SECURITY.md) | 安全策略与漏洞披露（组织级默认） | 现行 | 2026-11-10 |
| [`SUPPORT.md`](../SUPPORT.md) | 支持渠道说明（组织级默认） | 现行 | 2026-11-10 |

## 二、docs/（本仓自用文档）

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| [`agent-contract.md`](agent-contract.md) | Agent 契约 v2 的仓内副本，**须与 `governance/templates/agent-contract.md` 逐字节一致**（漂移审计校验） | 现行（模板副本） | 2026-11-10 |
| [`GOVERNANCE_MAP.md`](GOVERNANCE_MAP.md) | 治理地图、维护者索引、目录职责与构建/运行/测试命令 | 现行 | 2026-12-31 |

## 三、governance/（政策单一事实来源）

### 3.1 政策正文

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| [`README.md`](../governance/README.md) | 治理手册入口：文件分工表、权威顺序、引用方式（含 2026-10-27 允许形态）、新建仓脚手架、变更流程 | 现行 | 2026-12-31 |
| [`REPOSITORY_GUIDELINES.md`](../governance/REPOSITORY_GUIDELINES.md) | 治理规范 §1–§22（命名与目录、分支、密钥备份、变更流程、本地 `AGENTS.md`、README 双版本与展示图真实性、§8.2 profile 仓简历式精简模板（2 个 pinned 代表项目）、发布分发、许可证、结构与路径、治理分档、Markdown 文档健康、依赖升级、CI 远程化、仓库描述、安全基线与月度巡检（§22，ADR-0037：新仓安全基线、依赖豁免 SOP、月度复扫 SOP）、AI 代码审查机器人 CodeRabbit 接入（§12.5 条款 11）、提交身份邮箱门禁（§17.2，ADR-0039）） | 现行 | 2027-01-02 |
| [`GOVERNANCE-EXCLUSIONS.md`](../governance/GOVERNANCE-EXCLUSIONS.md) | 治理分档与例外记录：现行口径、备份仓与命名/发布载体对照、§六–§十 例外；四轮豁免历史原文已归档（`_archive/exclusions/2026-10-four-rounds-legacy.md`） | 现行 | 2026-12-30 |

### 3.2 决策记录 `decisions/`（ADR-0001 ~ ADR-0040，编号不重用）

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| [`README.md`](../governance/decisions/README.md) | ADR 索引与格式约定（编号规则、状态取值、必含小节） | 现行 | 2026-12-30 |
| [`ADR-0001-single-source-governance.md`](../governance/decisions/ADR-0001-single-source-governance.md) | 政策单一事实来源：`governance/` 立为唯一正文，各仓只放引用行 | 现行 | 2026-11-10 |
| [`ADR-0002-exclusion-semantics.md`](../governance/decisions/ADR-0002-exclusion-semantics.md) | 治理豁免的语义定义（什么算例外、如何登记） | 现行 | 2026-11-10 |
| [`ADR-0003-enforce-admins-false.md`](../governance/decisions/ADR-0003-enforce-admins-false.md) | Ruleset 不强制 admin，admin 直推的边界与替代门禁 | 现行 | 2026-11-10 |
| [`ADR-0004-private-repo-protection-gap.md`](../governance/decisions/ADR-0004-private-repo-protection-gap.md) | 私有仓分支保护缺口的事实记录与处置 | 现行 | 2026-11-10 |
| [`ADR-0005-repo-backup-local-mirror.md`](../governance/decisions/ADR-0005-repo-backup-local-mirror.md) | 仓备份采用本地镜像而非远端 fork | 现行 | 2026-11-10 |
| [`ADR-0006-two-axis-profiling.md`](../governance/decisions/ADR-0006-two-axis-profiling.md) | 仓库两轴定位（`delivery` / `lifecycle`） | 现行 | 2026-11-10 |
| [`ADR-0007-public-agent-contract.md`](../governance/decisions/ADR-0007-public-agent-contract.md) | 公开仓根 `AGENTS.md` 精简版与 `docs/agent-contract.md` | 废弃（Superseded by ADR-0008） | 2026-11-10 |
| [`ADR-0008-single-local-agents-md.md`](../governance/decisions/ADR-0008-single-local-agents-md.md) | 单一本地 `AGENTS.md`、不入库、≤300 行（§7.5 路由条款由 ADR-0011 修订） | 现行 | 2026-11-10 |
| [`ADR-0009-agent-contract-v2.md`](../governance/decisions/ADR-0009-agent-contract-v2.md) | Agent 契约 v2 定稿与逐字节一致性要求 | 现行 | 2026-11-10 |
| [`ADR-0010-ci-remote-first.md`](../governance/decisions/ADR-0010-ci-remote-first.md) | CI 远程优先、本地最小化 | 现行 | 2026-11-10 |
| [`ADR-0011-inline-full-agents-md.md`](../governance/decisions/ADR-0011-inline-full-agents-md.md) | 根 `AGENTS.md` 内联全文（修订 ADR-0008 §7.5 路由条款） | 现行 | 2026-11-10 |
| [`ADR-0012-self-evolution-ledgers.md`](../governance/decisions/ADR-0012-self-evolution-ledgers.md) | 自进化台账标准化（GOTCHAS / REVISION_LOG） | 现行 | 2026-11-10 |
| [`ADR-0013-ledger-migration-and-lossless-verification.md`](../governance/decisions/ADR-0013-ledger-migration-and-lossless-verification.md) | 台账迁移与无损校验方法 | 现行 | 2026-11-10 |
| [`ADR-0014-multi-agent-concurrency-enforcement.md`](../governance/decisions/ADR-0014-multi-agent-concurrency-enforcement.md) | 多 agent 并发的执行件与跨机边界（补 §17.5） | 现行 | 2026-11-10 |
| [`ADR-0015-autonomous-commit-push-ci-monitoring.md`](../governance/decisions/ADR-0015-autonomous-commit-push-ci-monitoring.md) | 执行方自主提交、推送、合并与 CI 监控的授权边界 | 现行 | 2026-11-10 |
| [`ADR-0016-account-password-vault-naming.md`](../governance/decisions/ADR-0016-account-password-vault-naming.md) | 账号级口令保险库 `KeyBackup-Passwords` 的命名例外 | 现行 | 2026-11-10 |
| [`ADR-0017-dsh-superagent-upstream-naming.md`](../governance/decisions/ADR-0017-dsh-superagent-upstream-naming.md) | `dsh-superagent` 上游生态名例外与同批新增仓命名裁决 | 现行 | 2026-11-10 |
| [`ADR-0018-new-repo-registration-and-archive-name.md`](../governance/decisions/ADR-0018-new-repo-registration-and-archive-name.md) | `dsh-superagent-archive` 例外名继承、`BookSpine-Wall` / `MirrorDuo` / `OrbitCube` 入账、遗留计数修正 | 现行 | 2026-11-10 |
| [`ADR-0019-ledger-versioning.md`](../governance/decisions/ADR-0019-ledger-versioning.md) | 自进化台账纳入版本控制：取代 ADR-0013 第 5 条，修订 §13.1 `local/` 容器模板为四段式 | 现行 | 2026-11-12 |
| [`ADR-0020-ledger-inventory-and-draftpeek-dual-track.md`](../governance/decisions/ADR-0020-ledger-inventory-and-draftpeek-dual-track.md) | 修正 ADR-0019 第 6 条脱敏盘点（补计 TTS-MultiModel）并追认 DraftPeek「公开续写台账 + 本地历史分片」双轨 | 现行 | 2026-11-17 |
| [`ADR-0021-mirrordou-archive-agents-md.md`](../governance/decisions/ADR-0021-mirrordou-archive-agents-md.md) | MirrorDuo 归档时入库根 `AGENTS.md` 的单仓例外 | 现行 | 2026-11-20 |
| [`ADR-0022-verification-trust-and-gate-coverage.md`](../governance/decisions/ADR-0022-verification-trust-and-gate-coverage.md) | 验证可信度入规与门禁覆盖；复用 `reusable_workflows.callers` 作接入期望 | 现行 | 2026-11-20 |
| [`ADR-0023-doc-health-criteria-refinement.md`](../governance/decisions/ADR-0023-doc-health-criteria-refinement.md) | §18.1 文档健康判据细化与首审结果归档 | 现行 | 2026-11-20 |
| [`ADR-0024-pending-delete-repos.md`](../governance/decisions/ADR-0024-pending-delete-repos.md) | 待删除仓 `pending_delete` 机制（`whalemate` 单仓案例由 ADR-0025 取代） | 现行（机制） | 2026-12-02 |
| [`ADR-0025-whalemate-retain-and-register-nine.md`](../governance/decisions/ADR-0025-whalemate-retain-and-register-nine.md) | `whalemate` 保留并补登记 9 个自有非 fork 仓；清空 `pending_delete` | 现行 | 2026-12-02 |
| [`ADR-0026-ledger-reconciliation-and-private-service-none.md`](../governance/decisions/ADR-0026-ledger-reconciliation-and-private-service-none.md) | 2026-12-13 台账对账（TTS/ComfyUI/Eirlys/AI-Girls-Anime/DormitoryNotes）与私有 service 演进期 `distribution=none` 例外 | 现行 | 2026-12-13 |
| [`ADR-0027-visibility-change-guard-and-private-scanning-gap.md`](../governance/decisions/ADR-0027-visibility-change-guard-and-private-scanning-gap.md) | 可见性变更二次确认与 24h 复核；drift-audit 日检；私有仓 secret scanning 不可用的补偿控制 | 现行 | 2026-12-13 |
| [`ADR-0028-derive-inventory-from-desired-state.md`](../governance/decisions/ADR-0028-derive-inventory-from-desired-state.md) | §4 台账由 `desired-state.json` 派生（`regen-inventory.py --check` 入 CI），`naming_class`/`naming_reason` 进 JSON | 现行 | 2026-12-14 |
| [`ADR-0029-section4-narrative-outsourcing.md`](../governance/decisions/ADR-0029-section4-narrative-outsourcing.md) | §4 表后 81 行变更叙事逐字迁入 `_archive/change-notes/`，§4 只留指针；不整体拆规范 | 现行 | 2026-12-14 |
| [`ADR-0030-local-dco-commit-msg-hook.md`](../governance/decisions/ADR-0030-local-dco-commit-msg-hook.md) | DCO 本地 `commit-msg` 强制钩子：权威模板、批量安装器与脚手架；§17.2 追加载体说明 | 现行 | 2026-12-29 |
| [`ADR-0031-account-drift-convergence.md`](../governance/decisions/ADR-0031-account-drift-convergence.md) | 账号级远端漂移收敛：上游 fork 豁免、命名例外登记、`demo2`→`Whale` 改名归并、临时仓 `pending_delete` | 现行 | 2026-12-29 |
| [`ADR-0032-douyin-rename-and-emotionsoda-merge.md`](../governance/decisions/ADR-0032-douyin-rename-and-emotionsoda-merge.md) | 抖音四仓改 Train Case（撤销 5 个命名例外）、`soda-shop` 并入 `Douyin-InterestCard-EmotionSoda` 并置 `pending_delete`（85 仓） | 现行 | 2026-12-29 |
| [`ADR-0033-whale-temp-deploy-repos-pending-delete.md`](../governance/decisions/ADR-0033-whale-temp-deploy-repos-pending-delete.md) | Whale 临时部署 / 中转仓 4 个列入 `pending_delete`、清空已删 `soda-shop`（85 仓不变） | 现行 | 2026-12-30 |
| [`ADR-0034-coderabbit-public-repo-review.md`](../governance/decisions/ADR-0034-coderabbit-public-repo-review.md) | 公开仓接入 CodeRabbit：`.coderabbit.yaml` 入 §12.5 条款 11、`audit-drift` 必需文件、安装名单 = 全部公开仓（Only select，网页手工维护） | 现行 | 2026-12-31 |
| [`ADR-0035-dsh-superagent-local-companion.md`](../governance/decisions/ADR-0035-dsh-superagent-local-companion.md) | 新登记 `dsh-superagent-Local` 私有本地资产备份仓：例外名继承 `dsh-superagent`（ADR-0017）、`tracked_agents_allow`、§11.2 豁免 | 现行 | 2027-01-01 |
| [`ADR-0036-account-registry-drift-convergence.md`](../governance/decisions/ADR-0036-account-registry-drift-convergence.md) | 账号登记漂移收敛：`Superagent-Demo` 404 退出、`Comfy-Cli-Plus` 入账、3 个 Whale 临时中转仓列 `pending_delete`（86 仓不变） | 现行 | 2027-01-01 |
| [`ADR-0037-security-baseline-exemption-and-monthly-rescan.md`](../governance/decisions/ADR-0037-security-baseline-exemption-and-monthly-rescan.md) | 安全整改固化：公开仓新仓安全基线（§22.1）、依赖豁免 SOP（§22.2，新增模板 `DEPENDENCY_EXEMPTION_TEMPLATE.md`）、月度全仓复扫 SOP（§22.3） | 现行 | 2027-01-01 |
| [`ADR-0038-whale-relay-fixed-relay-repo.md`](../governance/decisions/ADR-0038-whale-relay-fixed-relay-repo.md) | 固定 Whale 发布中转仓 `Whale-Relay` 入账（private / tool / maintenance）；清空已删除 6 个 `whale-rel-*` 临时仓的 `pending_delete`（87 仓） | 现行 | 2027-01-02 |
| [`ADR-0039-commit-identity-email-guard.md`](../governance/decisions/ADR-0039-commit-identity-email-guard.md) | 提交身份邮箱门禁：`commit-msg` 白名单、`pre-push` 待推送提交扫描、`audit-drift.py` 最新 5 提交远端兜底；§17.2 增载体说明；`install-dco-hook.sh` 加 `--with-pre-push` | 现行 | 2027-01-02 |
| [`ADR-0040-snow-lantern-registration.md`](../governance/decisions/ADR-0040-snow-lantern-registration.md) | 登记投稿作品仓 `snow-lantern`（private / content / maintenance；命名例外：作品代号全小写连字符）；同批补齐 `.editorconfig` / `.github/CODEOWNERS`、双语描述与 `delete_branch_on_merge`；台账 88 仓 | 现行 | 2027-01-02 |

### 3.3 模板 `templates/`

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| [`agent-contract.md`](../governance/templates/agent-contract.md) | Agent 契约 v2 模板：各仓 `docs/agent-contract.md` 逐字节复制，漂移审计校验 | 模板 | 2026-11-10 |
| [`AGENTS_TEMPLATE.md`](../governance/templates/AGENTS_TEMPLATE.md) | 本地 `AGENTS.md` 模板：内联契约 v2、本地唯一完整版（不入库、≤300 行） | 模板 | 2026-11-10 |
| [`ARCHITECTURE_TEMPLATE.md`](../governance/templates/ARCHITECTURE_TEMPLATE.md) | 仓 `ARCHITECTURE.md` 模板 | 模板 | 2026-11-10 |
| [`CODE_OF_CONDUCT_TEMPLATE.md`](../governance/templates/CODE_OF_CONDUCT_TEMPLATE.md) | 行为准则模板 | 模板 | 2026-11-10 |
| [`CONTRIBUTING_TEMPLATE.md`](../governance/templates/CONTRIBUTING_TEMPLATE.md) | 贡献指南模板（含分支约定、行为准则引用） | 模板 | 2026-11-10 |
| [`GOTCHAS_TEMPLATE.md`](../governance/templates/GOTCHAS_TEMPLATE.md) | 自进化坑点台账模板（§7.4.1） | 模板 | 2026-11-10 |
| [`RELEASE_GOVERNANCE_TEMPLATE.md`](../governance/templates/RELEASE_GOVERNANCE_TEMPLATE.md) | §10 发布文档统一模板（2026-10-30 自仓根迁入） | 模板 | 2026-11-10 |
| [`REVISION_LOG_TEMPLATE.md`](../governance/templates/REVISION_LOG_TEMPLATE.md) | 自进化修订记录模板（§7.4.2） | 模板 | 2026-11-10 |
| [`SECURITY_TEMPLATE.md`](../governance/templates/SECURITY_TEMPLATE.md) | 安全策略模板 | 模板 | 2026-11-10 |
| [`SKILL_TEMPLATE.md`](../governance/templates/SKILL_TEMPLATE.md) | Skill 编写模板 | 模板 | 2026-11-10 |
| [`CODEOWNERS.template`](../governance/templates/CODEOWNERS.template) | 通用 `CODEOWNERS` 模板（`* @ReSerendipity` 单一 owner，可追加例外） | 模板 | 2026-11-29 |
| [`dependabot.template.yml`](../governance/templates/dependabot.template.yml) | 通用 Dependabot 配置模板（仅 npm 与 github-actions，窗口 weekly） | 模板 | 2026-11-29 |
| [`coderabbit.template.yaml`](../governance/templates/coderabbit.template.yaml) | 通用 CodeRabbit 评审配置模板（公开仓 `.coderabbit.yaml`，§12.5 条款 11 / ADR-0034） | 模板 | 2026-12-31 |
| [`DEPENDENCY_EXEMPTION_TEMPLATE.md`](../governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md) | 依赖豁免 Issue 模板（§22.2 / ADR-0037）：标题格式与「豁免对象 / 可达性 / 处置」三段正文占位符 | 模板 | 2027-01-01 |
| [`editorconfig.template`](../governance/templates/editorconfig.template) | 通用 `.editorconfig` 模板（LF/CRLF 按扩展名与仓库特例） | 模板 | 2026-11-29 |
| [`gitignore.template`](../governance/templates/gitignore.template) | 通用 `.gitignore` 模板（Python/Node + 本账号特有排除） | 模板 | 2026-11-29 |

> `governance/desired-state.json` 为**声明式期望状态**（88 仓两轴定位 + 复用工作流调用点，漂移审计数据源），非 Markdown，不在本索引正文；口径说明见 [`governance/README.md`](../governance/README.md)。

## 四、.github/（平台配置文件）

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| [`.github/PULL_REQUEST_TEMPLATE.md`](../.github/PULL_REQUEST_TEMPLATE.md) | PR 模板（DCO 签署与验证栏位） | 现行 | 2026-11-10 |
| `.github/scripts/tests/fixtures/release-ok/`（2 篇：`CHANGELOG.md`、`docs/release-governance.md`） | 发布校验脚本的**测试夹具**，非文档 | 夹具 | 2026-11-10 |
| `.github/workflows/`（7 个 yml：`ci` / `dco-signoff` / `drift-audit` / `python-quality-baseline` / `readme-image-provenance` / `scorecard` / `self-purify`） | 复用工作流与门禁，**本轮工单明确不改 `workflows/*`**，仅登记 | 现行 | 2026-11-10 |

## 五、local/（本机维护层；仅台账例外入库）

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| `local/README.internal.md`（本地，不入库） | 本地维护层说明；GitHub 上无此文件 | 本地 | 2026-12-13 |
| [`local/agents/GOTCHAS.md`](../local/agents/GOTCHAS.md) | 坑点台账（§7.4.1） | 现行（ADR-0019 起入库） | 2026-12-30 |
| [`local/agents/REVISION_LOG.md`](../local/agents/REVISION_LOG.md) | 修订记录（§7.4.2） | 现行（ADR-0019 起入库） | 2026-12-30 |

## 六、索引维护规则

1. **新增政策文件**：进 `governance/` 并在 §3 补一行；同时按 [`governance/README.md`](../governance/README.md) §变更流程 做五处同步（规范正文、`check-repo-registry.sh`、`check-release-standard.sh`、治理 README、`GOVERNANCE-EXCLUSIONS.md`）。
2. **新增 ADR**：四位递增、不复用编号；在 [`decisions/README.md`](../governance/decisions/README.md) 索引与本文件 §3.2 同步补行；被取代的旧 ADR 在文首标 `Superseded by ADR-XXXX`，正文不改。
3. **模板改动**：`templates/*` 改动即视为政策变更，须同步各仓已复制的副本（`agent-contract.md` 走漂移审计），本文件同步刷新「核对日期」。
4. **`workflows/*`**：本索引只做登记，正文改动不在文档整理范围内。
5. **核对日期**：整仓复核时统一刷新。

## 七、_archive/（文档归档区，2026-11-19 新增）

| 文档 | 用途 | 状态 | 核对日期 |
|---|---|---|---|
| [`INDEX.md`](../_archive/INDEX.md) | 归档索引：原路径 / 归档后路径 / 归档日 / 类别 / 一句话结论 / 引用状态；归档区按 §12.1 自动豁免 §10 审计 | 现行 | 2026-11-19 |
