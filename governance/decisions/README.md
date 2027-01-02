# ADR 索引与格式

> 决策记录（Architecture / Governance Decision Record）。**不可变**：已 Accepted 的 ADR 不改正文，修订以新 ADR 覆盖并在旧文首标注 `Superseded by ADR-XXXX`。

## 编号规则

- `ADR-NNNN-<kebab-title>.md`，四位递增，不复用编号。
- 状态取值：`Proposed` / `Accepted` / `Superseded by ADR-XXXX` / `Rejected`。
- 每篇必含：状态、日期、决策者、背景、决策、后果（含代价）、不采用的方案。**历史从宽（2026-12-30 说明）**：ADR-0005、0018、0021、0024～0029 早于该格式统一时点，缺「不采用的方案」一节；按 ADR 不可变原则不改正文，自 ADR-0030 起严格执行。

## 索引

| 编号 | 标题 | 状态 |
|---|---|---|
| [ADR-0001](ADR-0001-single-source-governance.md) | 治理单一事实来源（方案 A：规范仓 + 一行引用） | Accepted |
| [ADR-0002](ADR-0002-exclusion-semantics.md) | 豁免语义：2026-10-19/21「29 项整部不适用」 | Superseded by ADR-0006 |
| [ADR-0003](ADR-0003-enforce-admins-false.md) | `enforce_admins=false`：个人账号直推的取舍 | Accepted |
| [ADR-0004](ADR-0004-private-repo-protection-gap.md) | 私有仓分支保护：Free 计划能力缺口 | Accepted |
| [ADR-0005](ADR-0005-repo-backup-local-mirror.md) | 仓库备份：接受 GitHub 单远端，本地镜像暂缓 | Accepted |
| [ADR-0006](ADR-0006-two-axis-profiling.md) | lifecycle × delivery 两轴分档与 44 仓重定位 | Accepted |
| [ADR-0007](ADR-0007-public-agent-contract.md) | 公开仓根 `AGENTS.md` 精简版与 `docs/agent-contract.md` | Superseded by ADR-0008 |
| [ADR-0008](ADR-0008-single-local-agents-md.md) | 单一本地 `AGENTS.md`，不入库，300 行上限 | Accepted（§7.5 路由条款由 ADR-0011 修订） |
| [ADR-0009](ADR-0009-agent-contract-v2.md) | Agent 契约 v2：例外统一引用登记表 | Accepted |
| [ADR-0010](ADR-0010-ci-remote-first.md) | CI 远程化与本地最小化：检查必须有远端载体，私有仓盲区可选 PAT 补齐 | Accepted |
| [ADR-0011](ADR-0011-inline-full-agents-md.md) | 根 AGENTS.md 内联完整契约并取消 docs/local 副本 | Accepted |
| [ADR-0012](ADR-0012-self-evolution-ledgers.md) | 自进化台账标准化：GOTCHAS / REVISION_LOG | Accepted |
| [ADR-0013](ADR-0013-ledger-migration-and-lossless-verification.md) | 大台账格式迁移落地与无损校验口径修正 | Accepted |
| [ADR-0014](ADR-0014-multi-agent-concurrency-enforcement.md) | 多 Agent 并发的执行件与跨机边界 | Accepted |
| [ADR-0015](ADR-0015-autonomous-commit-push-ci-monitoring.md) | 执行方自主提交、推送、合并与 CI 监控 | Accepted |
| [ADR-0016](ADR-0016-account-password-vault-naming.md) | 账号级口令保险库 `KeyBackup-Passwords` 的命名例外 | Accepted |
| [ADR-0017](ADR-0017-dsh-superagent-upstream-naming.md) | `dsh-superagent` 的上游生态名例外与同批新增仓命名裁决 | Accepted |
| [ADR-0018](ADR-0018-new-repo-registration-and-archive-name.md) | `dsh-superagent-archive` 例外名继承与 `BookSpine-Wall` / `MirrorDuo` / `OrbitCube` 入账、遗留计数修正 | Accepted |
| [ADR-0019](ADR-0019-ledger-versioning.md) | 自进化台账纳入版本控制（取代 ADR-0013 第 5 条；修订 §13.1 `local/` 容器模板） | Accepted |
| [ADR-0020](ADR-0020-ledger-inventory-and-draftpeek-dual-track.md) | 台账盘点修正（补计 TTS-MultiModel，取代 ADR-0019 第 6 条）与 DraftPeek 双轨台账追认（取代 ADR-0019 第 3 条设想）；强化 §4/§6 平台动作顺序约束 | Accepted |
| [ADR-0021](ADR-0021-mirrordou-archive-agents-md.md) | `MirrorDuo` 归档时入库根 `AGENTS.md`，作为 §7.1「一律不入库」的单仓例外（`tracked_agents_allow`） | Accepted |
| [ADR-0022](ADR-0022-verification-trust-and-gate-coverage.md) | 验证可信度入规（§7.4 第6触发 + §17.4 防假绿自检）；门禁接入期望复用 `reusable_workflows.callers`，不新增 gates 字段 | Accepted |
| [ADR-0023](ADR-0023-doc-health-criteria-refinement.md) | §18.1 文档健康判据细化（入链/路径/快照豁免）、首审结果归档，维持 §18.3 暂不绑门禁 | Accepted |
| [ADR-0024](ADR-0024-pending-delete-repos.md) | 待删除仓不登记（`pending_delete`）：远端仍存在但已裁决不入 §4 台账的仓不计未登记漂移、不参与 §1 命名校验与发布审计；`whalemate` 据此撤登记 | Accepted（`whalemate` 案例由 ADR-0025 取代） |
| [ADR-0025](ADR-0025-whalemate-retain-and-register-nine.md) | `whalemate` 保留并补登记 9 个自有非 fork 仓；清空 `pending_delete`，台账 63 → 72 仓 | Accepted |
| [ADR-0026](ADR-0026-ledger-reconciliation-and-private-service-none.md) | 2026-12-13 台账对账（TTS-MultiModel / ComfyUI-Exp / Eirlys / AI-Girls-Anime / DormitoryNotes）；私有 service 演进期允许 `distribution=none`；audit-drift 判定修正与 `allow_auto_merge` 断言 | Accepted |
| [ADR-0027](ADR-0027-visibility-change-guard-and-private-scanning-gap.md) | 可见性变更为不可逆平台动作（§6 二次确认 + 24h 复核）；drift-audit 加日检把发现窗口压到 1 天；私有仓 secret scanning 不可用，明文口令保险库维持现状并如实记录补偿控制 | Accepted |
| [ADR-0028](ADR-0028-derive-inventory-from-desired-state.md) | §4 台账改为由 `desired-state.json` 派生（`regen-inventory.py`）：两张表与标题计数生成、`naming_class`/`naming_reason` 进 JSON、`--check` 入 CI 作业并自带正反例；徽章/SVG/ARCHITECTURE 计数不生成，继续由一致性脚本校验 | Accepted |
| [ADR-0029](ADR-0029-section4-narrative-outsourcing.md) | §4 表后 81 行变更叙事（2026-10-13～12-13）逐字迁入 `_archive/change-notes/`，§4 只留指针；不整体拆规范、不迁「已登记命名例外」取数行；如实记录未满 §18.4 的 90 天门槛 | Accepted |
| [ADR-0030](ADR-0030-local-dco-commit-msg-hook.md) | DCO 本地 commit-msg 强制钩子：权威模板 + 批量安装器 + 脚手架；§17.2 追加载体说明（不追溯历史、不擅自启用 CI 自动触发） | Accepted |
| [ADR-0031](ADR-0031-account-drift-convergence.md) | 账号级远端漂移收敛：3 个可核验上游 fork 豁免、8 仓入账（含 `demo2`→`Whale` 归并）、6 个平台作品命名例外、1 个临时仓 `pending_delete` | Accepted |
| [ADR-0032](ADR-0032-douyin-rename-and-emotionsoda-merge.md) | 抖音四仓改 Train Case（撤销 5 个命名例外）、`soda-shop` 并入 `Douyin-InterestCard-EmotionSoda` 并置 `pending_delete`（85 仓） | Accepted |
| [ADR-0033](ADR-0033-whale-temp-deploy-repos-pending-delete.md) | Whale 临时部署 / 中转仓 4 个列入 `pending_delete`、清空已删 `soda-shop`（85 仓不变） | Accepted |
| [ADR-0034](ADR-0034-coderabbit-public-repo-review.md) | 公开仓接入 CodeRabbit：`.coderabbit.yaml` 纳入 §12.5 条款 11、`audit-drift` 必需文件、安装名单 = 全部公开仓（Only select，网页手工维护；不选 All repositories，私有仓不接入） | Accepted |
| [ADR-0035](ADR-0035-dsh-superagent-local-companion.md) | 新登记 `dsh-superagent-Local`（`dsh-superagent` 私有本地资产备份仓）：例外名继承 ADR-0017、`overlay/AGENTS.md` + `overlay/local/` 入库例外、§11.2 豁免、台账 85 → 86 仓 | Accepted |
| [ADR-0036](ADR-0036-account-registry-drift-convergence.md) | 账号登记漂移收敛：`Superagent-Demo` 404 退出、`Comfy-Cli-Plus` 入账（public/tool/active）、3 个 Whale 临时中转仓列 `pending_delete`；总数维持 86 仓 | Accepted |
| [ADR-0037](ADR-0037-security-baseline-exemption-and-monthly-rescan.md) | 安全整改固化：公开仓安全基线（§22.1）、依赖豁免 SOP（§22.2，新增模板 `DEPENDENCY_EXEMPTION_TEMPLATE.md`）、月度全仓复扫 SOP（§22.3）；`scaffold-repo.sh` / `audit-drift.py` 同步 | Accepted |
| [ADR-0038](ADR-0038-whale-relay-fixed-relay-repo.md) | 固定 Whale 发布中转仓 `Whale-Relay` 入账（private / tool / maintenance）：用户删除全部 6 个一次性 `whale-rel-*` 临时仓（回读 404）并清空 `pending_delete`；后续发布复用同一中转仓，不再新建；台账 86 → 87 仓 | Accepted |
| [ADR-0039](ADR-0039-commit-identity-email-guard.md) | 提交身份邮箱门禁：`commit-msg` 白名单（`user.email` / `GIT_AUTHOR_EMAIL` / `GIT_COMMITTER_EMAIL`）、`pre-push` 待推送提交扫描、`audit-drift.py` 最新 5 提交远端兜底；§17.2 增载体说明；`install-dco-hook.sh` 加 `--with-pre-push` | Accepted |
| [ADR-0040](ADR-0040-snow-lantern-registration.md) | 登记投稿作品仓 `snow-lantern`（private / content / maintenance；命名例外：作品代号全小写连字符）；同批补齐 `.editorconfig` / `.github/CODEOWNERS`、双语描述与 `delete_branch_on_merge`；§11.1 / §11.2 豁免；台账 87 → 88 仓 | Accepted |

## 与规范的关系

ADR 记录**为什么这样定**；`REPOSITORY_GUIDELINES.md` 记录**现在要求什么**。两者冲突时以规范为执行口径，但改规范须先有 Accepted 的 ADR。
