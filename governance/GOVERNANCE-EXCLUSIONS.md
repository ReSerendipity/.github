# 治理分档与例外记录（GOVERNANCE-EXCLUSIONS）

> **本文件定位**：治理分档与例外记录的**正式载体**，承载于规范仓（2026-10-19 由本地根目录移入，随仓版本管理）。
> **权威条款**：`REPOSITORY_GUIDELINES.md` §15（治理分档）与 §4（命名台账）。
> **最后更新**：2027-01-02（2026-10-29 起的登账 / 改名 / 移出台账明细见 `_archive/change-notes/2026-11-exclusions-updates.md`；口径真值见 §四 与 `desired-state.json`）
>
> **同步规则（改一处即改五处）**：
> 1. 规范仓 `REPOSITORY_GUIDELINES.md` 的 §15 与 §4
> 2. 校验脚本 `check-repo-registry.sh` 的 `EXCLUDED_FROM_REGISTRY`（11 项备份仓）
> 3. 校验脚本 `check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD`（76 项非 release 仓，88 − 12）
> 4. `governance/README.md` 与根 `README.md` 的索引
> 5. 本文件

---

## 零、现行口径（2026-10-22 起，ADR-0006）

**本文件自 2026-10-22 起是「治理分档与例外记录」，不再是「整部规范不适用」的白名单。** 现行规则：

1. **`delivery=backup` 的 11 个仓**（密钥 / 资产备份仓）整部规范不适用，只按 §3 的 `<项目名>-KeyBackup` 结构、`SHA256SUMS.txt` 与轮换更新要求管理；不进 §4 台账，不参与 §1 命名与 §10 审计。**2026-11-03 补登记**：`KeyBackup-Passwords`（账号级口令保险库，名字不取 `<项目名>-KeyBackup` 形态，命名例外见 ADR-0016；内含明文口令台账，风险口径同下表「口令入库例外」）。现行 11 仓清单以 `desired-state.json` 为准。**2026-12-13 复核**：该仓为 private，GitHub 的 secret scanning / push protection 对私有仓不可用（实测 PATCH 返回 422 `Secret scanning is not available for this repository`），故这一类**只有账号控制**（强密码 + 2FA + 最小 scope 令牌）而无平台层兜底；补偿控制见同条 §3 的「可见性变更二次确认」条款。
2. **其余 77 个仓**按 §15 的 `delivery × lifecycle` 派生适用条款；`lifecycle` 只决定变更许可与审计频率，不改变条款范围。
3. **命名例外**（品牌 / 系统保留名 / 上游生态名 / 已登记债务）见 §4「例外名」表；新增例外须先落 ADR。
4. **`rewq` 的硬约束收窄**：`.gitignore` 必须排除 `ssh-backup/`、`.ssh/` 与 `*.pem` / `*.key` 等私钥；正常提交与推送不受限制（§15.5）。

> §一–§二 是 2026-10-18 至 10-21 四轮豁免**历史原文**的归档指针（原文见 `_archive/exclusions/2026-10-four-rounds-legacy.md`）；「29 项不适用整部规范」的语义**已被 ADR-0006 取代**，不再作为执行依据。§三–§五 为现行记载。

---

## 一、旧豁免语义（已归档）

> 2026-10-19 / 10-21 的旧豁免语义（29 项不适用整部规范）已被 ADR-0006 取代，不再作为执行依据。
> 原文见 `_archive/exclusions/2026-10-four-rounds-legacy.md`（§一）。

## 二、豁免清单（29 项，已归档）

> 清单随 ADR-0006 两轴模型停止维护；现行例外以 §零 与 §六–§十一 为准。
> 原文见 `_archive/exclusions/2026-10-four-rounds-legacy.md`（§二）。

---

## 三、脚本载体对照（豁免的可执行形态）

| 脚本 | 清单名 | 项数 | 覆盖维度 |
|---|---|---|---|
| `check-repo-registry.sh` | `EXCLUDED_FROM_REGISTRY` | **11** | 差集 B/C 只看备份仓与 3 个上游 fork；其余 77 仓全部参与 §1 命名校验 |
| `check-release-standard.sh` | `EXCLUDED_FROM_RELEASE_STANDARD` | **76** | §10 收敛审计只覆盖 12 个 `release` 仓（88 − 12 = 76） |

> 如某备份仓**转为公开**，仍需保留在 `EXCLUDED_FROM_REGISTRY`（否则差集 B/C 报红）——脚本注释已写明。

---

## 四、账号仓总览（2027-01-02 复核，共 88 个）

| 分组 | 数量 | 说明 |
|---|---|---|
| **§4 登记（含规范仓）** | 77 | 按 §15 派生适用条款；命名例外见 §4 |
| **备份仓** | 11 | `delivery=backup`，只按 §3 管理，不进 §4 |
| 合计 | 88 | 台账口径 88 个；2026-12-16 增补批次登记 `SpiritPal-Local`（private / tool / maintenance，SpiritPal 私有资产备份仓），2026-12-29 补登记 `Fern`（public / release / active / github-release / `signing-key`，Android 端侧 AI 工具箱），2026-12-29 AIGC 审查批次补登记 `AI-Girls-Shooter`（private / content / active），2026-12-29 补登记 `Fern-KeyBackup`（private / backup / maintenance，Fern 签名材料加密备份仓，§3 / ADR-0016），2026-12-29 账号级漂移收敛批次登记 `Fake-AI-Prank`、`Whale`（原 `demo2` 改名归并）与 7 个私有项目仓，§12 曾声明 `whale-index-tmp-20261227` 待删除并于 2026-12-29 owner 确认删仓后同批清空，3 个上游 fork 按 §十三.2 豁免；2026-12-29 归档批次补登记 `Tengwangge-Code2Video`（public / content / archived），并将 `Scan-Memories`、`Subject-Courseware-Studio`、`Object-Atlas`、`OrbitCube`、`TraeXmasTree` 转公开并暂时归档；同日第二批将 `Douyin-InterestCard-EmotionSoda`、`dailyFortuneKit`、`emotionSpecialBenchmark`、`nuonuoPinch`、`soda-shop`、`zheguang-isle` 转公开并暂时归档；同日命名规范化与工程整合批次将 `soda-shop` 并入 `Douyin-InterestCard-EmotionSoda`（列入 `pending_delete`），并将 `Zheguang-Isle`、`Daily-Fortune-Kit`、`Nuonuo-Pinch`、`Emotion-Special-Benchmark` 登记为 Train Case（撤销对应命名例外），台账 86 → 85 仓；2026-12-30 审查修复批次将 4 个 Whale 临时部署 / 中转仓列入 §12 `pending_delete`，同日 owner 网页删除（回读 404）后同批清空；2027-01-01 登记批次新增 `dsh-superagent-Local`（private / tool / maintenance / `none` / `github-only`，`dsh-superagent` 的私有本地资产备份仓，ADR-0035），台账 85 → 86 仓、登记仓 74 → 75（例外名 13 → 14 + Train Case 61），§11.1 14 → 15、§11.2 19 → 20，**零差额**；2027-01-01 账号登记漂移收敛：`Superagent-Demo` 远端 404 移出，新增 `Comfy-Cli-Plus`（public / tool / active / none / github-only），3 个 Whale 临时发布中转仓（`whale-rel-20261231`、`whale-rel-20261231-flip`、`whale-rel-20261231-landscape`）列入 §12 `pending_delete`；台账维持 86 仓、登记仓 75（例外名 14 + Train Case 61），public 50→51 / private 36→35，lifecycle active 40→41 / maintenance 22→21 / archived 24，delivery tool 计数不变，§11.1 15→14、§11.2 20→19，**零差额**；2027-01-02 固定中转仓与临时仓清理批次：owner 删除 6 个 `whale-rel-*` 临时中转仓（逐一回读 404）并清空 `pending_delete` 3 项，新增固定中转仓 `Whale-Relay`（private / tool / maintenance / `none` / `github-only`，ADR-0038）；台账 86 → **87 仓**、登记仓 75 → **76**（例外名 14 + Train Case **62**）、private 35 → **36**、maintenance 21 → **22**、tool 34 → **35**、§11.1 14 → **15**、§11.2 19 → **20**、`EXCLUDED_FROM_RELEASE_STANDARD` 74 → **75**，**零差额**；2027-01-02 snow-lantern 投稿作品登记批次：新增投稿作品仓 `snow-lantern`（private / content / maintenance / none / github-only，命名例外：作品代号全小写连字符 snow-lantern，ADR-0040）；台账 87 → **88 仓**、登记仓 76 → **77**（例外名 14 → **15** + Train Case 62 不变）、private 36 → **37**、maintenance 22 → **23**、content 16 → **17**、§11.1 15 → **16**、§11.2 20 → **21**、`EXCLUDED_FROM_RELEASE_STANDARD` 75 → **76**，**零差额** |

> **2026-11-07 删除留痕**：`Offer-Landing-Kit`（public / service / archived）与 `Unity`（private / tool / maintenance）在 owner 凭据下 `GET /repos/ReSerendipity/<name>` 均返回 404（无改名跳转），判定为远程已不存在，从 `desired-state.json` 与 §4 台账移除；若后续确认是改名或转移，按 §6 改名流程重新入账。

### §4 台账现状（2027-01-02 复核）

- 台账登记 **77 条**（例外名 15 + Train Case 62），覆盖全部非 `backup` 仓。
- 台账之外的备份仓 **11 个**，全部在 `EXCLUDED_FROM_REGISTRY` 显式声明。
- 合并前 `check-repo-registry.sh` 与 `check-governance-consistency.sh` 必须 `rc=0`。

### 分支保护实测（2026-10-19，41 仓全量，零无法判定）

- `protected=true`（11）：`.github`、ComfyUI-Exp、DraftPeek、GameShell（原 `GalgameShell`，2026-11-02 改名）、Github-Repo-Scan、Image-DuoModel、MiniMax-H3-Lite、ReSerendipity、SeedVR2-Turbo、SpiritPal、TTS-MultiModel。
- `protected=false`（30）：其中 23 仓属本豁免清单（2026-10-19 实测口径；清单现为 29 项，无需考量）；**候选 7 仓**：Agent-Knowledge、Card-Studio、Health-Info-Card、Image-Scrapers、Lineart-Painter、Nekogal-DL、Prompt-Library。（2026-10-21 第四轮豁免后，Card-Studio / Health-Info-Card / Lineart-Painter 已豁免，**候选 4 仓**：Agent-Knowledge、Image-Scrapers、Nekogal-DL、Prompt-Library。**2026-10-29 复核：这 4 仓均为私有仓，按 ADR-0004 属平台能力缺口，待立项项关闭，不再作为保护欠账。**）
- **2026-11-17 普查刷新（对账修复批次收尾）**：`protected=true` 11 → **13 仓**（+`Saltline-plus`、`winlator-app`，经 ruleset `governance-baseline` 接入）；公开 maintenance 仓（Card-Studio / Health-Info-Card / Lineart-Painter）按 §15.2 不要求。逐仓真值以 `audit-drift.py` 为准（同日全量 rc=0）。
- **2026-12-13 补齐**：6 个新公开仓（TripoSR-Lite / Subtitle-Flash / Matting-Flash / Layered-Pro / IDPhoto-Mini / DocScan-Flash）与 `DormitoryNotes` 均已建 `governance-baseline` + `tag-protection-v`。`Layered-Pro` 的 `quality-gate` 当日上午复位并已绑为 required check（mypy 配置编码 / CLI UTF-8 输出 / 测试宿主依赖三处修复，见 ADR-0027），`audit-drift.py` 的白名单同步清空。（2026-12-31 改名同步：原 `Layered-Compact`、`DocScan-Swift`。）

---

## 五、规范仓自身的强制载体（供对照）

| 载体 | 强制的条款 | 性质 |
|---|---|---|
| `ci.yml`：5 个 push/PR 常驻作业（`Workflow lint` / `DCO sign-off` / `self-purify（阻断）` / `Repository registry`（含 `check-governance-consistency.sh --public-only`，亦随 schedule 运行）/ `Governance gates negative tests`）+ 2 个按需远端作业（`Release standard audit`：schedule / workflow_dispatch；`python-quality-smoke`：仅 workflow_dispatch） | §1 / §2 / §4 / §7-§8 / 提交签名 / §15 期望状态一致性（公开子集）/ §10 周检审计 / 质量底线自测 | 硬门禁 + 周检（2026-10-30 定稿：远程优先、本地最少化，schedule 与手动并存） |
| `.github/scripts/check-repo-registry.sh` | §4 台账 + §1 命名 + 台账豁免声明（11 项） | CI + 周检 |
| `.github/scripts/check-release-standard.sh` | §10 收敛核验（豁免 74 项） | 周检审计（2026-10-19 挂入 `ci.yml` schedule，2026-10-30 起另可 `workflow_dispatch` 手动派发） |
| `.github/workflows/python-quality-baseline.yml`（经 `ci.yml` 的 `python-quality-smoke` 作业） | 家族质量底线（覆盖率 + mypy ratchet）自测载体：fixtures/py_smoke 样例包 | 手动派发（2026-10-30 起，§20/ADR-0010；改动本基线合并前须跑绿） |
| `.github/scripts/check-agents-md-size.sh` | §7 的 300 行上限（全部适用仓；本地脚本按 `--root` 扫描） | 本地命令 |
| `governance/templates/RELEASE_GOVERNANCE_TEMPLATE.md` | §10 下发模板 | 模板 |

---

## 六、生成物入库例外（按仓登记，2026-10-24）

§9 默认要求构建产物与运行时快照不入库。下列仓因分发或历史决策需要，**登记为例外**；除表内文件外不得新增同类入库：

| 仓库 | 文件 | 理由 | 依据 |
|---|---|---|---|
| `Github-Repo-Scan` | `scan-data.json`、`dashboard.html`、`all_repos_report.txt`、`scan_run*.txt` | 每次扫描的快照随主分支入库以保留可回溯性，接受大 diff | 本仓 `docs/adr/0003-snapshot-committing.md` |
| `P0-Murder-Mystery` | `index.html`、`P0事故剧本杀.html` | `build.py` 生成的单文件游戏；`index.html` 为本地离线入口，另一份为分享副本（本仓无 Pages 部署，`distribution=none`） | 本仓 `README.md`「构建与输出」 |
| `SpiritPal` | `src-tauri/binaries/spiritpal-mcp-*`（5 个：4 个 Android triple + 1 个 Windows） | Android `externalBin` 所需的预编译 sidecar；当前无 Android 交叉构建步骤，移除会阻断打包。Windows 副本由 CI 每次重建，待清理 | 本仓 `ci.yml` externalBin 注释 |
| `dsh-superagent` | `lib/`（tsdown 构建产物） | `dsh plugin add git+…#<commit>` 直接消费入库产物，安装时无需构建工具链；`package.json` 的 `files` 与 `main`/`types` 均指向 `lib`，移除会让 git / tarball 安装失效 | 本仓 `CONTRIBUTING.md` 第 4 条；`scripts/release-check.ps1` 的「committed lib matches a fresh build」检查 |

> 例外仅限上表；新增生成物入库须先修改本节并说明可验证理由。`Image-DuoModel` 的 `release/build_metadata.json` / `release/sbom.json` 已于 2026-10-24 改为不入库。

---

## 七、本地治理目录公开例外（按仓登记，2026-10-24；2026-10-29 补登 SpiritPal 与家族基线白名单）

§7.1 默认要求 `docs/plans|project|_devarchive|agents|execution` 为本地治理目录、不入库。下列仓已将其中部分目录作为**公开文档层**随仓分发（`docs/DOD.md` 等要求新增模块在模块图登记），经裁决登记为例外：

| 仓库 | 例外路径 | 理由 | 载体 | 解除条件 |
|---|---|---|---|---|
| `SeedVR2-Turbo` | `docs/plans/`、`docs/project/` | 部署手册与架构 / 约束 / 模块图 / 上手引导属随仓分发的公开文档，移出会打断仓内引用链 | 本仓 `self-purify.yml` 传 `extra_exempt_regex: '^docs/(plans\|project)/'` | 文档迁出受限目录并更新引用后删除该输入 |
| `SpiritPal` | `docs/execution/` | 执行记录与证据截图按本仓 LOCAL_RULES 定为公开层归档，随仓分发以保留可回溯证据 | 本仓 `self-purify.yml` 传 `extra_exempt_regex: '^docs/execution/'` | 执行记录迁出受限目录并更新引用后删除该输入 |

> 例外由调用仓在自身 workflow 声明，家族基线不放宽；新增同类例外须先登记本节。

### 7.1 家族基线白名单（不按仓登记，2026-10-29）

`self-purify.yml` 的基线正则固定放行以下已审定文件，属全家族例外，不在按仓表中逐仓重复登记：

- `docs/execution/RELEASE_VERIFICATION.md`（§10.5 发布验证产物）
- `docs/execution/执行对照表-桌面分发与安全加固-20260910.md`、`docs/execution/落地执行总结-桌面分发与安全加固-20260910.md`、`docs/execution/依赖与安全跟踪机制-20260911.md`
- `docs/project/KNOWN_GOTCHAS.md`、`docs/project/AI_DEV_SOPS.md`
- `docs/reports/执行对照表-桌面分发与安全加固-20260910.md`、`docs/reports/落地执行总结-桌面分发与安全加固-20260910.md`（当前不在受限目录正则内，保留以防正则扩展）

> 本清单与 `self-purify.yml` 的白名单正则必须同步修改；改一处即视为改全家族门禁。

### 7.2 已确认无需登记（2026-12-03）

| 仓库 | 路径 | 复核结论 | 证据 |
|---|---|---|---|
| `AI-Girls-Assets` | 根 `AGENTS.md` | **不构成例外**：文件未被 Git 跟踪，`git check-ignore` 命中 `.gitignore:13:AGENTS.md`，工作区 clean | `git ls-files` 无 `AGENTS.md`；`git status --porcelain` 为空 |

> 该仓无需 `tracked_agents_allow`，也无需 `git rm --cached`；若日后要公开根 `AGENTS.md`，须先移出 `.gitignore` 并按 §7.1 登记。

---

## 八、暂缓项（非豁免，2026-10-24）

- `Website-Genshin-Impact`、`Website-Honkai-Star-Rail`、`Website-Wuthering-Waves`、`Website-Zenless-Zone-Zero`：§8 README 对外装修与 §14 本地路径清理**暂缓**。这是用户明确的暂缓，不是豁免；四仓仍按 `delivery=service` 参与其余条款。解除条件：用户明确要求，或对外可见性变化。
- `Unity`（private / tool / maintenance）：~~游戏类项目，位于另一台设备，用户 2026-10-24 明确暂缓；`local/README.internal.md` 未补，其余条款保留约束。解除条件：设备可用且用户明确要求。~~ **2026-11-07 作废**：该仓已随账号级漂移裁决移出台账（当日复测 `GET /repos/ReSerendipity/Unity` 仍返回 404 且无改名跳转，见 §四 删除留痕与 ADR-0017），暂缓对象不复存在；若日后重建同名仓，按新仓登记，不恢复本条。

---

## 九、README 展示图例外（按仓登记，2026-10-25）

§8 要求公开仓根 README 至少 1 张展示图。下列仓经裁决不按 §8 正文的对外装修要求执行，登记以防被视为漏项：

| 仓库 | 豁免范围 | 理由 | 依据 | 解除条件 |
|---|---|---|---|---|
| `Website-Site-Toolchain` | 根 README 全部改造项 | 纯 CLI 结构签名门禁工具链，无界面、无产物截图；架构图与正文重复，不产生展示价值 | 本表（2026-10-25） | 出现可视化产物，或用户明确要求改造时 |
| `ReSerendipity` | 展示图、完整双语镜像、badges / Topics、软件项目章节、全部公开项目表 | 与账号同名的 `content` 主页仓，唯一任务是让访客一屏内了解作者身份与代表作品；长文与配图降低信息密度，读者会直接跳过。代表项目只保留 2 个 pinned 仓库，其余交给平台索引 | [§8.2 简历式精简模板](REPOSITORY_GUIDELINES.md)（2026-11-12） | 该仓不再承担 profile 展示职责，或用户明确要求恢复完整装修时 |

> `ReSerendipity` 是**换模板**而非免门禁：仍须满足 §8.2 的五条最低要求，并由 CI 校验。其余公开非归档仓仍按 §8 正文执行（中英双语、展示图、徽章、Topics）。

---

## 十、私有资产备份仓的本地上下文例外（2026-10-29）

§7.1 默认要求 `AGENTS.md` 不入库。`MiniMax-H3-Lite-Local` 是公开仓 `MiniMax-H3-Lite` 的私有资产备份仓，`overlay/local/` 即其备份对象；`SpiritPal-Local` 是公开仓 `SpiritPal` 的私有资产备份仓，`overlay/AGENTS.md` 与 `overlay/local/` 即其备份对象；`dsh-superagent-Local` 是公开仓 `dsh-superagent` 的私有资产备份仓，`overlay/AGENTS.md` 与 `overlay/local/` 即其备份对象（2027-01-01 登记，ADR-0035）；删除会丢失本地上下文。经复核登记例外：

| 仓库 | 例外路径 | 理由 | 载体 | 解除条件 |
|---|---|---|---|---|
| `MiniMax-H3-Lite-Local` | `overlay/local/`（含 `AGENTS.md`、`agents/**`） | 私有资产备份仓的本职即备份公开仓不入库的本地上下文 | `desired-state.json` 的 `tracked_agents_allow: ["overlay/local/"]`；`audit-drift.py` 按前缀放行 | 该仓不再承担备份职责，或本地上下文迁出 `overlay/local/` |
| `SpiritPal-Local` | `overlay/AGENTS.md`、`overlay/local/`（含 `local/**`） | 私有资产备份仓的本职即备份公开仓不入库的本地上下文 | `desired-state.json` 的 `tracked_agents_allow: ["overlay/AGENTS.md", "overlay/local/"]`；`audit-drift.py` 按前缀放行 | 该仓不再承担备份职责，或本地上下文迁出 `overlay/` |
| `dsh-superagent-Local` | `overlay/AGENTS.md`、`overlay/local/`（含 `local/**`） | 私有资产备份仓的本职即备份公开仓不入库的本地上下文（`dsh-superagent` 的 `AGENTS.md`、`local/` 与 `local/fr5-electron/`） | `desired-state.json` 的 `tracked_agents_allow: ["overlay/AGENTS.md", "overlay/local/"]`；`audit-drift.py` 按前缀放行 | 该仓不再承担备份职责，或本地上下文迁出 `overlay/` |

> 该例外不放宽其他私有仓：未登记 `tracked_agents_allow` 的仓仍按 §7.1 判红。

---

## 十一、通用工程件覆盖豁免（2026-11-03）

[§12.5](REPOSITORY_GUIDELINES.md#125-通用工程件覆盖2026-11-03-新增) 要求非归档、非 `backup` 仓补齐四类厂商中立工程件。下列仓按分档豁免，登记以免被误判为漏项。

### 11.1 私有仓 `dependabot.yml` 豁免（16 仓）

| 仓库 | 理由 | 风险（显式声明） | 解除条件 |
|---|---|---|---|
| `Agent-Knowledge` | 私有仓 `allow_auto_merge=false`（§19.2 平台缺口），PR 只能人工合 | **依赖漏洞无自动发现** | 升级 Pro 后 `allow_auto_merge` 可用，或改为人工季度 `pip-audit` |
| `Image-Scrapers` | 同上 | 同上（且该仓 `node_modules/` 已入库，见独立议题） | 同上 |
| `MiniMax-H3-Lite-Local` | 同上；本仓为资产备份仓，无独立依赖清单 | 同上 | 同上 |
| `SpiritPal-Local` | 同上；本仓为资产备份仓，无独立依赖清单 | 同上 | 同上 |
| `dsh-superagent-Local` | 同上；本仓为资产备份仓，无独立依赖清单 | 同上 | 同上 |
| `Nekogal-DL` | 同上 | 同上 | 同上 |
| `Prompt-Library` | 同上 | 同上 | 同上 |
| `rewq` | 同上 | 同上 | 同上 |
| `AI-Girls-Comic` | 私有仓；当前无 package.json / pyproject.toml / requirements 等依赖清单 | **无自动依赖发现** | 引入依赖清单后直接配置 dependabot，或改为人工季度审计 |
| `AI-Girls-Assets` | 私有仓；当前无 package.json / pyproject.toml / requirements 等依赖清单 | **无自动依赖发现** | 同上 |
| `AI-Girls-Anime` | 私有仓；当前无 package.json / pyproject.toml / requirements 等依赖清单 | **无自动依赖发现** | 同上 |
| `AI-Girls-Shooter` | 私有仓；纯前端 HTML5 Canvas 游戏，无 package.json / pyproject.toml 等依赖清单 | **无自动依赖发现** | 引入依赖清单后直接配置 dependabot，或改为人工季度审计 |
| `Prompt-Provenance` | 私有仓；当前无已声明的包/依赖清单，核心脚本使用 Node/Python 标准库，媒体校验依赖外部工具 | **无自动依赖发现** | 人工季度复核，或引入清单后直接配置 dependabot |
| `Image-DuoModel-Local` | 私有仓；`Image-DuoModel` 的本地资产备份仓（overlay / 合并脚本），无 package.json / pyproject.toml 等依赖清单 | **无自动依赖发现** | 引入依赖清单后直接配置 dependabot，或改为人工季度审计 |
| `Whale-Relay` | 私有仓；Whale 发布固定中转仓，仅 README 与治理工程件，无 package.json / pyproject.toml 等依赖清单 | **无自动依赖发现** | 引入依赖清单后直接配置 dependabot，或改为人工季度审计 |
| `snow-lantern` | 私有仓；TRAE 社区圣诞投稿互动作品，无 package.json / pyproject.toml / requirements 等依赖清单（`tools/*.mjs` 直接驱动本机 Edge headless CDP） | **无自动依赖发现** | 引入依赖清单后直接配置 dependabot，或改为人工季度审计 |

> **这不是「不需要」，是「放弃自动依赖发现」。** 豁免仓不得因此被视为已满足依赖安全；季度人工审计是本条的替代控制。
> `Website-Genshin-Impact`、`Website-Honkai-Star-Rail`、`Website-Zenless-Zone-Zero`、`Website-Wuthering-Waves` 虽为私有仓但均已自配 `.github/dependabot.yml`，不在此表（2026-12-30 复核）。
>
> **历史修订（2026-10-24～2026-12-29，摘要）**：2026-11-07 `Unity` 移出（14→13）；2026-11-08 `dsh-superagent` 公开化移出（13→12），同日晚些时候旧仓改名为存档仓再入表（12→13）；2026-11-17 移除已删除的 `dsh-superagent-archive`、`DormitoryNotes-Godot` 随远程改名同步为 `DormitoryNotes`（原文记 16→15，中间增加项未在本摘要展开）；2026-12-05 补登 `AI-Girls-Comic` / `AI-Girls-Assets` / `Prompt-Provenance`（15→18）；2026-12-13 `DormitoryNotes` 转公开移出、补登 `AI-Girls-Anime`（18→18）；2026-12-16 补登 `SpiritPal-Local`（18→19）；2026-12-29 AIGC 审查补登 `AI-Girls-Shooter`（19→20）；同日 ADR-0031 曾把 7 个抖音 `content` 仓暂挂入本表（20→27），该 7 仓其后转公开 / 归档或合并删除，均不再属于适用范围；2026-12-29 `demo2` 随远程改名同步为 `Whale`（已自带 dependabot，不属豁免）。
>
> **2026-12-30 规范审查重整**：以 `desired-state.json` 与平台实测为准——移除 4 个已归档行（`MirrorDuo`、`OrbitCube`、`Object-Atlas`、`Subject-Courseware-Studio`）和 3 个已自配 dependabot 的 `Website-*` 行；补登 2 个漏报私有仓（`Image-DuoModel-Local`、`Superagent-Demo`）。本表由 20 行（与旧标题「27 仓」不符）重整为 **15 仓**（与标题一致），并由 `check-governance-consistency.sh` 校验表行数、仓存在性与适用条件。
>
> **2026-12-31 可见性变更**：`BookSpine-Wall` 按 §6 流程由 private 转 public，从本表移出（15→14 仓）；同时按公开仓补齐 `.github/dependabot.yml`、`.coderabbit.yaml` 等公开仓必需件。§11.2 的单文件 HTML `ARCHITECTURE.md` 豁免保留。
>
> **2027-01-01 登记批次**：补登 `dsh-superagent-Local`（private；`dsh-superagent` 的私有本地资产备份仓，无独立依赖清单），本表 14 → **15 仓**。
>
> **2027-01-01 账号登记漂移收敛**：Superagent-Demo 远端 404 已从 desired-state 移出，同步从本表移除（15 → **14 仓**）。
>
> **2027-01-02 固定中转仓登记**：补登 `Whale-Relay`（private；Whale 发布固定中转仓，仅 README，无依赖清单），本表 14 → **15 仓**。
>
> **2027-01-02 投稿作品仓登记**：补登 `snow-lantern`（private；TRAE 社区投稿作品，无依赖清单），本表 15 → **16 仓**。

### 11.2 `ARCHITECTURE.md` 豁免（21 仓）

| 仓库 | delivery | 理由 | 解除条件 |
|---|---|---|---|
| `Agent-Knowledge` | content | 内容即交付物，无代码组件 | 出现可执行组件时 |
| `Prompt-Library` | content | 同上 | 同上 |
| `ReSerendipity` | content | 身份/profile 仓，内容即 README | 同上 |
| `ComfyUI-BatchPromptLoader` | tool | 单文件 ComfyUI 插件（15 跟踪文件），无分层 | 拆出多组件时 |
| `Github-Repo-Scan` | tool | 单入口脚本 + 一个 dashboard（47 文件） | 组件数增加时 |
| `Nekogal-DL` | tool | 单入口爬虫（64 文件） | 同上 |
| `MiniMax-H3-Lite-Local` | tool | 资产备份仓（`overlay/local/`），无代码架构；365 文件不构成复杂度 | 该仓转为工程项目时 |
| `SpiritPal-Local` | tool | 资产备份仓（`overlay/AGENTS.md`、`overlay/local/` 等），无代码架构；509 跟踪文件不构成复杂度 | 该仓转为工程项目时 |
| `BookSpine-Wall` | tool | 单文件 HTML 交付（`index.html` 即项目本体），无分层组件；证据与文档随仓 | 拆出多组件或引入构建链时 |
| `Whale` | content | 交付物是视觉小说本体（`src/story/` 剧本 JSON + `src/assets/` 素材 + 单一 Vite 前端）；`src/engine/`、`src/components/` 是同一交付的内部实现，不构成多个可独立部署的组件，按 §12.5 第 3 行 `content` 档豁免 | 出现独立可部署组件（后端服务、独立 CLI/插件、需分别发版的分包）时 |
| `AI-Girls-Shooter` | content | 交付物是 HTML5 Canvas 游戏本体（`index.html` + `js/` + `css/` + `assets/`）；前端脚本与素材是同一交付的内部实现，无分层可独立部署组件，按 §12.5 第 3 行 `content` 档豁免 | 出现独立可部署组件（后端服务、独立 CLI/插件、需分别发版的分包）时 |
| `AI-Girls-Assets` | content | 内容 / 素材即交付物，无独立代码架构，按 §12.5 第 3 行 `content` 档豁免 | 出现可执行组件时 |
| `AI-Girls-Anime` | content | 内容 / 素材即交付物，无独立代码架构，按 §12.5 第 3 行 `content` 档豁免 | 同上 |
| `AI-Girls-Comic` | content | 内容 / 素材即交付物，无独立代码架构，按 §12.5 第 3 行 `content` 档豁免 | 同上 |
| `Image-DuoModel-Local` | tool | 私有本地资产备份仓（`overlay/` 与合并脚本），无独立分层代码架构；与 `MiniMax-H3-Lite-Local` 同型 | 该仓转为工程项目时 |
| `dsh-superagent-Local` | tool | 私有本地资产备份仓（`overlay/` 与合并脚本），无独立分层代码架构；与 `Image-DuoModel-Local` 同型 | 该仓转为工程项目时 |
| `Saltline-plus` | tool | 单组件静态浏览器游戏增强版（单页入口 + 构建 / 校验脚本），无独立多组件 | 拆出多组件或引入独立可部署后端时 |
| `winlator-app` | tool | 上游 Winlator Android 应用源码镜像（单 app 模块），非本账号多组件自研工程 | 出现多模块或自研扩展时 |
| `Fake-AI-Prank` | tool | 单进程本地整蛊工具（`server/` 托管 `public/` 静态页与预写数据），无独立多组件 | 拆出多组件时 |
| `Whale-Relay` | tool | 固定发布中转仓，仅 README 与治理工程件，无独立代码组件 | 出现可执行组件时 |
| `snow-lantern` | content | TRAE 社区投稿互动作品（`dist/index.html` 单文件 + 源码 / 测试 / 投稿物料），无分层可独立部署组件，按 §12.5 条款 5 的 `content` 档豁免 | 出现独立可部署组件（后端服务、独立 CLI/插件、需分别发版的分包）时 |

> 其余 `tool` 仓（`GameShell`、`Image-Scrapers`、`ComfyUI-Exp`、`Website-Site-Toolchain`）跟踪文件均 >100 且多组件，须写 `ARCHITECTURE.md` 且均已落地；`OrbitCube` 已于 2026-12-29 归档，不再要求。（2026-11-07：原列出的 `Unity` 已随 §四 删除留痕移出台账，从本句移除。）
>
> **历史修订（2026-12-14～2026-12-29，摘要）**：2026-12-14 补登记 `demo2`（10→11）；2026-12-16 补登记 `SpiritPal-Local`（11→12）；2026-12-29 AIGC 审查补登记 `AI-Girls-Shooter`（12→13）；2026-12-29 ADR-0031 将 `demo2` 随远程改名同步为 `Whale` 并把 7 个抖音 `content` 仓暂挂补入（13→20，原文旧标题与表行数不符），该 7 仓其后转公开 / 归档或合并删除，不再属于适用范围。
>
> **2026-12-30 规范审查重整**：按 `desired-state.json` 与非归档非 `backup` 仓实测——移除 2 个已归档行（`Subject-Courseware-Studio`、`MirrorDuo`）；`demo2` 行改为现名 `Whale`；补登 8 个缺 `ARCHITECTURE.md` 且未登记的适用仓（3 个 `content`：`AI-Girls-Assets`、`AI-Girls-Anime`、`AI-Girls-Comic`；5 个 `tool`：`Image-DuoModel-Local`、`Superagent-Demo`、`Saltline-plus`、`winlator-app`、`Fake-AI-Prank`）。本表由 13 行（与旧标题「20 仓」不符）重整为 **19 仓**（与标题一致；`content` 8 条覆盖全部非归档 `content` 仓），并由 `check-governance-consistency.sh` 校验表行数、仓存在性、适用条件与 `content` 全覆盖。
>
> **2027-01-01 登记批次**：补登记 `dsh-superagent-Local`（private / tool / maintenance，私有本地资产备份仓），本表 19 → **20 仓**，并由 `check-governance-consistency.sh` 校验表行数与标题一致。
>
> **2027-01-01 账号登记漂移收敛**：Superagent-Demo 远端 404 已从 desired-state 移出，同步从本表移除（20 → **19 仓**）。
>
> **2027-01-02 固定中转仓登记**：补登 `Whale-Relay`（tool），本表 19 → **20 仓**。
>
> **2027-01-02 投稿作品仓登记**：补登记 `snow-lantern`（content），本表 20 → **21 仓**。

### 11.3 不建、不迁（口径固化）

- **不建 `GOVERNANCE.md`**：非 GitHub 社区健康文件标准项；职责由 `governance/README.md` 承担。
- **不建任何厂商私有入口**：`CLAUDE.md`、`GEMINI.md`、`.cursor/rules`、`.clinerules`、`.windsurf/rules`、`.github/copilot-instructions.md`、`.github/instructions/**`、`memory-bank/`。
- **不迁 `governance/decisions/` → `docs/adr/`**：ADR 是治理规则变更记录，属治理正文一部分。
- **不迁 `.github/scripts/` → `scripts/`、`.github/scripts/tests/` → `tests/`**：Actions 专用脚本按 §12.1 例外留原位。

### 11.4 运维验证脚本留 `scripts/`（不按 `tests/` 归位）

这些文件名字像测试，实际是带副作用的手工验证脚本（改配置文件、下载权重、跑真实推理）。迁入 `tests/` 会被 pytest 自动收集并在 CI 中执行，2026-11-03 已实测导致 `Image-DuoModel` 的 Python 3.12 作业直接报错，故回滚原位并登记。

| 仓库 | 文件 | 性质 | 解除条件 |
|---|---|---|---|
| `Image-DuoModel` | `scripts/test_portable_mode.py` | 会备份并改写 `config.yaml` 后回滚，属运维验证 | 改造成无副作用的纯单元测试后进 `tests/` |
| `Lineart-Painter` | `scripts/smoke_test.py` | 跑真实管线并写 `smoke_out/`，被 `ci.yml` / `release.yml` 当作门禁命令调用 | 同上 |
| `Lineart-Painter` | `scripts/webui_test.py` | 起 Web 请求处理检查，需运行环境 | 同上 |
| `Lineart-Painter` | `scripts/_a2s_test.py` | 独立推理脚本，下划线前缀本就不被 pytest 收集 | 同上 |

---

## 十二、待删除仓（0 仓，2027-01-02）

有些仓在远端仍然存在，但已裁决**不纳入 §4 台账**（内容近乎为空、无发布链、不承担任何治理职责），计划直接删除。这类仓既不该占用命名例外，也不该被漂移审计长期报「未登记」，故单列本节。

**当前清单：空（无待删除仓）**。

**已清空记录**：3 个 Whale 临时发布中转私有仓（`whale-rel-20261231`、`whale-rel-20261231-flip`、`whale-rel-20261231-landscape`，均 private、无本地目录；创建时间 2026-12-31T10:17:34Z / 10:57:56Z / 14:49:33Z）按 ADR-0024 / ADR-0036 列入 `pending_delete`；owner 于 2027-01-02 网页删除全部 3 仓，逐一 `gh api repos/ReSerendipity/<名>` 回读 404，已按本节约束 3 在同一批提交中从 `desired-state.json` 与两个 bash 脚本清空 `pending_delete` 并删掉清单表（ADR-0038）。同日另有 3 个 2027-01-01 部署临时仓 `whale-rel-20270101-v2` / `whale-rel-20270101-perf` / `whale-rel-20270101-dossier` 由 owner 一并删除（回读 404，从未入账）；按 ADR-0038 后续发布统一使用固定中转仓 `Whale-Relay`，不再新建一次性中转仓。

**已清空记录**：4 个 Whale 临时部署 / 中转仓（`whale-deploy-tmp-20261229`、`whale-bgm-tmp-20261229`、`whale-deploy-v4-20261229`、`whale-deploy-20261230-askfilter`，均 private、无本地目录；创建时间 2026-12-29T06:03:55Z / 06:25:19Z / 11:26:56Z / 2026-12-30T11:47:41Z）按 ADR-0033 列入 `pending_delete`；owner 于 2026-12-30 网页删除全部 4 仓，逐一 `gh api repos/ReSerendipity/<名>` 回读 404，已按本节约束 3 在同一批提交中从 `desired-state.json` 与两个 bash 脚本清空 `pending_delete` 并删掉清单表。

**已清空记录**：`soda-shop` 按 ADR-0032 置 `pending_delete`，2026-12-30 回读远端已删除（`gh api repos/ReSerendipity/soda-shop` 返回 404，`gh repo list` 无此仓），已按本节约束 3 从 `desired-state.json` 与两个 bash 脚本清空；`whale-index-tmp-20261227`（private，2026-12-27 建；描述自述 `temp transfer repo for whale index.html (can be deleted)`，无本地目录）按 ADR-0031 声明待删除，owner 于 2026-12-29 确认删除远端仓（回读 404）后同批清空。原 `whalemate`（private / tool）于 2026-11-21 曾被裁决待删除，2026-12-02 owner 决定保留并补登记，已按新仓登记流程进入 §4 与 `desired-state.json`（ADR-0025）；该仓 2026-12 远程改名为 `Eirlys`，仍按同一仓登记。

**约束**：

1. `pending_delete` 是**唯一事实源**；两个 bash 脚本的 `PENDING_DELETE` 必须与它逐名一致，`check-governance-consistency.sh` 交叉校验（数量与名单双向）。
2. 本节仓**不计入** §四 总览、§4 台账与 `EXCLUDED_FROM_RELEASE_STANDARD`；`pending_delete` 与 `repos[]` 不得重叠（脚本判错）。
3. 仓删除后，须在**同一批提交**里从 `desired-state.json` 的 `pending_delete` 与两个脚本的 `PENDING_DELETE` 移除，并删掉本节对应行；本节不留空壳条目。
4. 若某仓从「待删除」改回正式治理对象，须按新仓登记流程重新入账（§4 + `desired-state.json`），不得只删 `pending_delete` 条目。

---

## 十三、非自有 fork 豁免

### 13.1 不可核验 fork（DMCA 451，2026-12-03）

有些远端仓因平台级 DMCA 封锁，API 无法返回元数据，`gh repo list` 也不显示。它们不是自有治理对象，也无法完成归属与可见性核验，故不登记进 §4 / `desired-state.json`，不参与 `check-repo-registry.sh` 的差集 B/C。

| 仓名 | 状态 | 处理 |
|---|---|---|
| `VIctory-NVIDIA` | 上游 fork；`GET /repos/ReSerendipity/VIctory-NVIDIA` 返回 451 DMCA blocked；`gh repo list` 不显示 | 不登记；`EXCLUDED_UNVERIFIABLE_REMOTE` 显式豁免；平台恢复可访问后重新评估 |

## 十三.2 可核验上游 fork（2026-12-29，ADR-0031）

与 13.1 的 451 阻塞 fork 不同，下列上游 fork 可由 GitHub API 正常核验，但属外部项目副本，**不是账号自有治理对象**：不进 §4 / `desired-state.json`、不计入 §四总览，由 `check-repo-registry.sh` 的 `EXCLUDED_UPSTREAM_FORK` 与 `check-governance-consistency.sh` 差集排除。账号新增上游 fork 须补登本表与该白名单（fail-closed，不自动放行）。

| 仓名 | 上游 | 处理 |
|---|---|---|
| `ComfyUI` | `Comfy-Org/ComfyUI` | 不登记；`EXCLUDED_UPSTREAM_FORK` 显式豁免 |
| `ComfyUI_frontend` | `Comfy-Org/ComfyUI_frontend` | 不登记；`EXCLUDED_UPSTREAM_FORK` 显式豁免（含下划线命名，§1 不适用外部 fork） |
| `Kerosene` | `ACDevkit/Kerosene` | 不登记；`EXCLUDED_UPSTREAM_FORK` 显式豁免 |

**约束**：本清单与 13.1 的 1 个不可核验 fork、`EXCLUDED_FROM_REGISTRY` 的 11 个备份仓分离计数；不得把本类仓计入 §四 的 88 仓总览，也不得用本豁免掩盖自有仓的登记缺口。


## 十四、私有仓公开前必须脱敏（2027-01-01）

以下 `private` 仓的运维叙事与 fail2ban 配置包含服务器公网 IP、ECS 实例 ID、安全组 ID 等敏感字面量。按 §15.2、§6 与审计建议，private 期间保留可追溯原文；**转 public 前必须完成专项脱敏复核**，不得直接改可见性。

**2027-01-01 整改进展**：B1 的 P1-1～P1-5 已完成并本地验证（部署/运维脚本默认主机改为读取本地 ignored 的 `local/deploy.env`，ECS 实例 ID、安全组 ID、Edge 路径改为环境变量或占位符）；`local/agents/GOTCHAS.md` 与 `REVISION_LOG.md` 已按 ≤128 KB 拆分为 2026 分片加活跃入口。上表剩余保留项仍须在转 public 前按 P1-6 方案 A、P1-7 专项处理。

| 仓名 | private 期间保留项 | 转 public 前必须处理 |
|---|---|---|
| `rewq` | `docs/TODO.md`、`docs/云端与网站两轮审查-2026-11-22.md`、`docs/安全审查与加固-2026-12-18.md`、`docs/被攻击应急手册.md`、`_archive/` 与 `README.md` 中的服务器 IP / 实例 ID / 安全组叙事；`ops/fail2ban/jail.d/rewq*.local` 的 `ignoreip` 及 `ops/tests/test_fail2ban_admin.py`、`ops/verify-server-parity.sh` 的对应校验；`local/agents/GOTCHAS.md` 及 2026 分片的历史证据 | 统一替换为 `<服务器IP>` / `<实例ID>` / `<安全组ID>` / `__REWQ_PUBLIC_IP__` 占位并更新 fail2ban 渲染脚本与测试（B1 报告 P1-6 方案 A、P1-7）；复核 `git grep -nE '([0-9]{1,3}\.){3}[0-9]{1,3}|i-[a-z0-9]{8,}|sg-[a-z0-9]{8,}' -- ':!site'` 仅剩环回/示例段；事实迁至私有 `local/服务器信息备忘.md` | 
