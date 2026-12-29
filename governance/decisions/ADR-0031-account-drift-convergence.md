# ADR-0031：账号级远端漂移收敛（上游 fork 豁免、命名例外登记、改名归并、临时仓待删除）

- **状态**：Accepted
- **日期**：2026-12-29
- **决策者**：Doro（ReSerendipity，账号所有者）——2026-12-29 同意「处理这批账号级漂移」
- **相关**：§1（命名规范）、§4（现网仓库命名对照）、§6（本地目录与远程一致性）、§12（待删除仓）、§15（治理分档）、§21（双语描述）、`GOVERNANCE-EXCLUSIONS.md` §三/§四/§十一/§十二/§十三、`check-repo-registry.sh`、`check-governance-consistency.sh`、`check-release-standard.sh`、`audit-drift.py`、GOTCHAS #90、REVISION_LOG v2.20

## 背景

治理仓 CI 作业 `Repository registry (§4 vs GitHub)` 长期失败，与推送前基线同签名。本地 owner 凭据复核得到两类差集：

1. **公开子集（CI 可见）**：`check-repo-registry.sh` 报 4 个「远程有、表里无」——`ComfyUI`、`ComfyUI_frontend`、`Kerosene`（三者均为 `fork=true`，上游分别为 `Comfy-Org/ComfyUI`、`Comfy-Org/ComfyUI_frontend`、`ACDevkit/Kerosene`）与 `fake-ai-prank`（自有公开项目，无描述、全小写命名）；其中 `ComfyUI_frontend`（下划线）与 `fake-ai-prank`（分段 `prank` 未大写）另触发 §1 命名不合规。
2. **全账号（owner 凭据可见）**：`check-governance-consistency.sh` 无参模式报 desired-state 77 仓 vs 远程 89 仓——除上述 4 个外，另有 9 个未登记私有仓（7 个 2026-12-27/28 新建抖音与 Trae 活动作品、1 个临时中转仓 `whale-index-tmp-20261227`、1 个 `Whale`），以及 `demo2` 在期望状态有而远程无。经 `GET /repos/ReSerendipity/demo2` 回读返回 `name=Whale`（同 id 重定向），确认 `demo2` 已远程改名为 `Whale`，属 §6 改名债务而非删除。

既有豁免机制只有两类：`EXCLUDED_FROM_REGISTRY`（11 个 `delivery=backup` 仓）与 `EXCLUDED_UNVERIFIABLE_REMOTE`（`VIctory-NVIDIA`，451 DMCA 阻塞无法核验）。**可核验的上游 fork 无豁免类别**，导致每个上游 fork 都被当成自有未登记仓报红。

## 决策

1. **新增「可核验上游 fork 豁免」类别**：`check-repo-registry.sh` 定义 `EXCLUDED_UPSTREAM_FORK="ComfyUI / ComfyUI_frontend / Kerosene"`，与 `EXCLUDED_FROM_REGISTRY`（11 备份仓）和 `EXCLUDED_UNVERIFIABLE_REMOTE`（`VIctory-NVIDIA`）分离计数；差集 B/C 与 `check-governance-consistency.sh` 的 `UNLISTED` 均排除该集合。上游 fork 不是账号自有治理对象，不进 §4 / `desired-state.json`、不计入总览；`GOVERNANCE-EXCLUSIONS.md` §十三 分两小节登记两类非自有 fork。
2. **`fake-ai-prank` 按 §1 规范改名并登记**：台账单据先写 `Fake-AI-Prank`（public / tool / active / `none`），再按 §6 执行 `gh repo rename`（旧名保留重定向），并补 §21 中英双语描述；以此消除命名不合规与未登记双差集，而非扩大命名例外。
3. **`demo2` 改名债务按 §6 对账归并**：`desired-state.json` 与 §4 保留同一仓，名称改为 `Whale`（private / content / active / `none`），`naming_class=exception`，理由记品牌名（单词无分隔）及原名 `demo2`、2026-12 远程改名；§4 底部「已登记命名例外」取数行同步替换。
4. **7 个私有自有项目仓正式登记**：`Douyin-InterestCard-EmotionSoda`（Train Case）与 `TraeXmasTree`、`dailyFortuneKit`、`emotionSpecialBenchmark`、`nuonuoPinch`、`soda-shop`、`zheguang-isle`（6 个命名例外，理由均为平台作品名与投稿/物料/外链绑定、改名代价高于规范收益）；统一 private / content / active / `none`，并补 §21 双语描述。命名例外依据 §1.4 先落本 ADR 再改 §4。
5. **临时中转仓列入 `pending_delete`**：`whale-index-tmp-20261227`（描述自述 `temp transfer repo for whale index.html (can be deleted)`）按 §12 声明为待删除仓，不登记、不计入总览；同步 `desired-state.pending_delete` 与两个 bash 脚本的 `PENDING_DELETE`。本 ADR 不直接删除远端仓，避免不可逆平台动作，待 owner 确认删除后按 §12 约束 3 在同批提交里移除条目。
6. **派生面同步**：`regen-inventory.py --write` 回填 §4（74 行 = 例外名 18 + Train Case 56），同步两份排除数组、§11.1 / §11.2 通用工程件豁免、根 README 中英与 `governance/README.md` / `ARCHITECTURE.md` / `docs/INDEX.md` 计数、架构与分档矩阵 SVG 换版 r4。

## 后果

- 账号级漂移收敛：`check-repo-registry.sh`、`check-governance-consistency.sh`（`--public-only` 与全量）、`regen-inventory.py --check`、`check-desired-state.py`、`run-negative-tests.sh` 全部 `rc=0`，CI 的 `Repository registry` 作业从长期失败转为通过；台账 77 → **85 仓**（登记 66 → 74、备份 11 不变；active 42 → 50、content 9 → 16、tool 32 → 33）。
- 代价：`EXCLUDED_UPSTREAM_FORK` 是显式白名单，账号新 fork 上游仓仍需补登该名单（否则按 §1 报红，属有意 fail-closed）；6 个新增命名例外扩大了 §4 例外名集合，须在后续平台作品命名时优先使用 Train Case；`pending_delete` 的 1 个临时仓仍占用远端空间，待 owner 确认后清理。
- 不改动的边界：不追溯改写任何历史提交、不删除任何远端仓、不把上游 fork 纳入发布规范审计、不擅自变更既有仓的可见性或 delivery。

## 不采用的方案

- **把上游 fork 全部登记进 §4 / `desired-state.json`**：会把非自有治理对象纳入发布规范、分支保护与漂移审计范围，制造长期假阳性，违背 §15「只管自有仓」的分档口径。
- **把 6 个抖音/活动作品远程改名为 Train Case**：与投稿材料、平台作品名和外链绑定，改名代价高于规范收益；§4 已明确「已对外使用、改名代价高于规范收益」属例外名定义。
- **直接删除 `whale-index-tmp-20261227`**：远端删除不可逆，且 §12 已提供 `pending_delete` 这一可逆的声明式载体；删除与同批移除条目应由 owner 明确授权。
