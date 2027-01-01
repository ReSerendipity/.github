# ADR-0036：账号登记漂移收敛（Superagent-Demo 退出、Comfy-Cli-Plus 入账、Whale 临时中转仓列 pending_delete）

- **状态**：Accepted
- **日期**：2027-01-01
- **决策者**：Doro（ReSerendipity，账号所有者）——owner 授权按「复核提交推送 → 清登记漂移 → 处理待决项 → 全量验收」执行
- **相关**：§4（台账）、§12（待删除仓）、§15（治理分档）、ADR-0024（`pending_delete` 机制）、ADR-0033（Whale 临时部署仓先例）、`GOVERNANCE-EXCLUSIONS.md` §十一 / §十二、`governance/README.md`

## 背景

2027-01-01 全量 `check-governance-consistency.sh`（owner 凭据，full 模式）在完成 `dsh-superagent-Local` 登记后仍报 5 项账号登记漂移：

- `desired-state` 有、远程无：`Superagent-Demo`（`GET /repos/ReSerendipity/Superagent-Demo` 返回 404，无改名重定向）。
- 远程有、`desired-state` 无：`Comfy-Cli-Plus`（public，2026-12-31 创建，独立非 fork 项目）与 3 个 Whale 临时发布中转私有仓——`whale-rel-20261231`、`whale-rel-20261231-flip`、`whale-rel-20261231-landscape`（均无本地目录，描述自述临时/发布后删除）。

## 决策

1. **`Superagent-Demo` 退出登记**：远端 404 已不存在，从 `desired-state.json` 移出；同步从 `GOVERNANCE-EXCLUSIONS.md` §11.1（15→14 仓）与 §11.2（20→19 仓）移除；`check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD` 同步移出。
2. **`Comfy-Cli-Plus` 正式入账**：public / tool / active / none / github-only；它是基于 `Comfy-Org/comfy-cli` 基线维护的独立非 fork 仓库（GPL-3.0），按自有 active 工具仓纳入 `desired-state.json`；同步加入 `EXCLUDED_FROM_RELEASE_STANDARD`（非 release 仓）。
3. **3 个 Whale 临时发布中转仓列入 `pending_delete`**：不登记、不计入 86 仓；`desired-state.json.pending_delete`、`check-repo-registry.sh` 与 `check-release-standard.sh` 的 `PENDING_DELETE`、`GOVERNANCE-EXCLUSIONS.md` §十二 四处同步。是否删除及删除时机由 owner 决定；删除并回读 404 后按 §12 约束 3 同批清空四处名单。
4. **口径变化**：总数维持 **86 仓**（75 登记 = 例外名 14 + Train Case 61，备份仓 11）；public 50→**51**、private 36→**35**；active 40→**41**、maintenance 22→**21**、archived 24；delivery 计数不变（tool 34）。§4 由 `regen-inventory.py --write` 回填，根 README 中英、治理 README、矩阵 SVG（换版 `readme-govgithub-3-20270101-r3.svg`）与架构 SVG 同步。

## 后果

- 全量 `check-governance-consistency.sh` 的 5 项账号漂移清零；`pending_delete` 3 项由 full 模式校验「远端存在」且不计入未登记漂移。
- 代价 / 风险：3 个临时中转仓在 owner 删除前仍占私有仓配额；`whale-rel-20261231` 仍保留 30MB 分片文件，删除前需 owner 确认不再需要中转下载。`Comfy-Cli-Plus` 为新登记仓，本次只做登记与口径对齐，不代替其仓库内治理工程件补齐与审计（另按 owner 指示单列）。
- 边界：本 ADR 不删除任何远端仓，不改动 Whale / Comfy-Cli-Plus 项目代码，仅调整治理台账、校验脚本与派生文档。

## 不采用的方案

- **把 `Superagent-Demo` 留在 `desired-state` 等它恢复**：远端已 404 且无恢复依据，违反「远程优先」与 §12 约束（登记 + 远程双向差集红）。
- **把 3 个 Whale 临时中转仓补登记为正式自有仓**：内容为一次性发布中转、无发布链与治理职责，不符合 §4 台账口径；应走 `pending_delete`。
- **本批直接删除 3 个中转仓**：删除为不可逆平台动作，且 `whale-rel-20261231` 仍含分片文件，须 owner 确认不再使用后另行删除并回读 404。
- **把 `Comfy-Cli-Plus` 当上游 fork 豁免**：远端 `fork=false` 且为账号自有的独立增强版仓库，不符合「可核验上游 fork」豁免类别。
