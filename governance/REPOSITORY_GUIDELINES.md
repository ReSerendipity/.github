# ReSerendipity 仓库治理规范

本文件是账号 `ReSerendipity` 下**所有仓库的命名与治理权威依据**。新建仓库、重命名仓库、配置分支保护前，先读本文件。

---

## 1. 命名规范（Repository Naming Convention）

账号下所有仓库统一采用 **Train Case（单词首字母大写 + 短横线分隔）**：

- 每个独立单词首字母大写：`Image`、`MultiModel`、`KeyBackup`
- 单词之间用短横线 `-` 连接：`Image-MultiModel`
- **禁止**：下划线（`Image_MultiModel`）、全小写连写（`image-scrapers`）、无分隔长串（`WebsiteZenlessZoneZero`）

示例（正确）：
- `Image-MultiModel`
- `TTS-MultiModel`
- `Website-Genshin-Impact`
- `DraftPeek-KeyBackup`

例外（保持连写，不加短横线）：
- 品牌/专有词：`Unity`、`SpiritPal`、`GameShell`、`DraftPeek`、`ReSerendipity`
- 系统保留名：`.github`
- 技术缩写按惯例保留大写：`TTS`、`RTX`、`VSR`、`H3`、`DL`、`CI`、`ComfyUI`

密钥备份仓固定格式：**`<项目名>-KeyBackup`**，且必须为私有仓库。

### 1.4 命名台账与本地一致性（原 §4、§6）

- 现网命名台账以 **§4 表**为唯一数据源（63 行：12 个例外名 + 51 个 Train Case）；新增 / 改名先改 §4，再改远程。
- 本地克隆目录名必须与远程逐字符一致；远程重命名三步见 **§6**。
- 命名例外须先落 ADR，再改 §4；§4 表由 `check-repo-registry.sh` 对账。
- 本节是 §4 与 §6 的归口；两节保留原编号，分别作为数据附表与执行细则。

## 2. 分支规范（Branch Convention）

- 所有仓库默认分支统一为 **`main`**（不使用 `master`）。**2026-10-19 起全账号达成**：最后一个 `master`（`ComfyUI-BatchPromptLoader`）已迁移（同 commit 建 `main` → PATCH 默认分支 → 删 `master`，workflow 无 `master` 硬编码，文档引用随 PR #5 同步）。
- `main` 分支受保护 —— **逐仓实测已完成（2026-10-19，41 仓全量，取数口径见下，零无法判定）**：
  - 本仓 `.github`：2026-10-17 此前实测为 `404 Branch not protected` + `rulesets: []`（即毫无保护），现已配置经典分支保护并回读确认 `protected=true`，必需检查为 `Workflow lint (actionlint + YAML)`、`DCO sign-off (Signed-off-by)`、`Reusable workflow smoke (self-purify) / 自净化核心规则（阻断）`、`Repository registry (§4 vs GitHub)` **四项**（第四项 2026-10-18 新增，见 §4），且禁止 force push 与删除分支。
  - **`enforce_admins=false`，这是有意的**：本账号是个人账号，若设为 true 会连账号本人都无法直推 `main`，与下面第一条既有约定冲突。代价必须写明白——**保护不约束账号本人**，本人仍可绕过上述四项；对非管理员协作者与 force-push/删除操作才是真约束。要让它也约束本人，需同时改写本节，属单独决定。
  - **账号本人（Doro / ReSerendipity）可直接推送**，跳过 PR 流程；
  - **其他协作者一律走 Pull Request**，不得直接推送 `main`。
  - **实测结果（2026-10-19）**：**11 仓 `protected=true`**——`.github`、`ComfyUI-Experiment-Toolbox`、`DraftPeek`、`GameShell`（原 `GalgameShell`，2026-11-02 改名）、`Github-Repo-Scan`、`Image-DuoModel`、`MiniMax-H3-Lite`、`ReSerendipity`、`SeedVR2-Lite`、`SpiritPal`、`TTS-MultiModel`（恰为有活跃 CI / 发布链的仓 + 规范仓自身）；**其余 30 仓 `protected=false`**。其中 23 仓属排除清单（2026-10-19 豁免升级：不适用整个规范，**无需保护考量**），故**候选 7 仓**：`Agent-Knowledge`、`Card-Studio`、`Health-Info-Card`、`Image-Scrapers`、`Lineart-Painter`、`Nekogal-DL`、`Prompt-Library`（2026-10-21 第四轮豁免后，`Card-Studio` / `Health-Info-Card` / `Lineart-Painter` 已入排除清单，**候选 4 仓**：`Agent-Knowledge`、`Image-Scrapers`、`Nekogal-DL`、`Prompt-Library`）。**2026-10-29 复核：上述 4 仓均为私有仓**，按本节私有仓条款与 ADR-0004，Free 计划下服务器侧保护不可用，属平台能力缺口；**待立项项关闭**，升级 Pro 后再按同一 JSON 补发，未配置前 GitHub 侧不会拦截直推 `main`。
  - 取数口径：公开仓返 404/空数组＝确无保护；私有仓在免费档下这两个请求返 403＝**无法判定**，不得据此写「未保护」。已配置后再判，须看 `branches/main` 的 `protected` 与 protection 回读的 `contexts` 数量，别只看有没有 404。本轮用 `GET /repos/<owner>/<repo>/branches/<default>` 的 `protected` 字段（认证态），41 仓全部返回明确布尔值，零 403。
  - **保护普查刷新（2026-11-17，对账修复批次收尾，audit-drift 全量 rc=0 同日）**：`protected=true` 达 **13 仓**——原 11 仓（上条 2026-10-19 实测口径）+ `Saltline-plus`、`winlator-app`（经 ruleset `governance-baseline` 接入，`GET branches/main` 判 `protected=true`）；公开 `maintenance` 仓（Card-Studio / Health-Info-Card / Lineart-Painter）按 §15.2 不要求保护，保持 `false`。逐仓真值以 `audit-drift.py`（owner 凭据全量）为准，不另维护静态清单。
- **Ruleset 基线（2026-10-21 新增，按可见性分流）**：
  - **公开仓**统一启用两个 ruleset：`governance-baseline`（branch：`deletion` + `non_fast_forward` + `pull_request` + `required_status_checks`，检查名只填实测近 60 天成功过的项）与 `tag-protection-v`（tag：`v*` 的 `deletion` + `non_fast_forward` + `update`）。
  - **私有仓不启用 ruleset**：GitHub Free 对私有仓的 rulesets API 返回 `403 Upgrade to GitHub Pro`；**经典分支保护同样 403**（2026-10-21 实测 `PUT /branches/main/protection` on `Agent-Knowledge` → 403）。2026-10-21 用户裁决——**不为此升级计划、不做替代改造**，服务器侧保护对私有仓不可用，记为**平台能力缺口而非欠账**；替代控制是各仓本地 `.githooks/pre-push`（已有多仓在跑）与本地预检脚本。将来升级 Pro 后，ruleset 按同一 JSON 补发，经典保护按需补配。
  - 已下发范围（2026-10-21 实测）：9 个公开管辖仓 branch+tag；`ReSerendipity` 保留既有等价 branch 规则（id 25288027）并补 tag。私有仓 4 个（`Agent-Knowledge`、`Image-Scrapers`、`Nekogal-DL`、`Prompt-Library`）按上条跳过。
  - **按 lifecycle 分档（2026-10-22 新增，ADR-0006）**：`active` 的公开仓必须同时具备 `governance-baseline` 与 `tag-protection-v`；`maintenance` 只要求默认分支 `main` 与 `delete_branch_on_merge=true`（已配置的 ruleset 保留，不强制新增）；`archived` 不要求任何服务器侧保护。
- 功能开发使用独立分支（`feat/*`、`fix/*`、`ci/*`、`chore/*`），完成后合入 `main`。
- **合并后自动删除源分支（2026-10-20 新增）**：所有仓库必须将 GitHub 仓库级开关 **`delete_branch_on_merge` 设为 `true`**——PR 合并后由 GitHub 自动删除 head 分支，不依赖合并者手动加 `--delete-branch`（该参数易被遗漏，实测曾导致 13 仓积压 23 条已合并分支）。
  - 开关为**仓库级设置**，不是分支保护字段：`PATCH /repos/<owner>/<repo>` 的 `delete_branch_on_merge`。取数口径：`GET /repos/<owner>/<repo>` 的 `delete_branch_on_merge` 字段。
  - **不得删除的分支**：默认分支 `main`、Pages 部署目标 `gh-pages`、release-please 工作分支 `release-please--branches--main`（合并后由机器人自行重建，删除属正常行为）、以及刻意命名的归档/备份本地分支（`archive/*DO-NOT-PUSH*`、`backup/*`）——这些是**保留对象**，不是"漏删"。
  - **清理判据**：squash 合并会使分支不再是 `main` 的祖先，`git merge-base --is-ancestor` **不可作为判断依据**；应以其**关联 PR 状态为 `MERGED`** 为准。
  - 存量清理：开关开启后，已合并的残留分支需一次性清理（2026-10-20 已执行：13 管辖仓 23 条 + `.github` 12 条）。
  - 不适用本规范的只有 `delivery=backup` 的 10 个仓；其余仓按 §15.3 的 `delivery` 派生要求执行。`active` 公开仓仍须具备 `governance-baseline` + `tag-protection-v`，已配置的一律保留。
- 本地与远程命名保持一致；远程重命名后需同步本地 remote URL。

## 3. 密钥与敏感信息备份规范（Secret Backup）

- 含有发布签名密钥 / 私钥的项目（Tauri rsign key、RSA key、JKS 等），密钥**不得入库**（.gitignore 忽略）。
- 备份模式：私有仓库 **`<项目名>-KeyBackup`**，内含：
  - 加密包 `*.enc.7z`（7-Zip AES-256，`-mhe=on` 加密文件头）
  - `README.md`（说明用途与恢复步骤）
  - `SHA256SUMS.txt`（校验清单）
  - `backup-passwords.txt`（仅限已登记的**口令入库例外**；默认不建）
- 口令**原则上不放入仓库**，另行安全保管。若 owner 明确要求远程找回并接受“账号失守=加密失效”的风险，须在 `GOVERNANCE-EXCLUSIONS.md` 登记为**口令入库例外**，并在该仓 README 写明安全模型。当前登记：`Android-IconAutoArrange-Assets-Backup`、`MiniMax-H3-Lite-KeyBackup`、`KeyBackup-Passwords`（账号级口令保险库，见 ADR-0016）。
- 双保险：远程私有仓 + 本地加密副本。
- 参考实现：`DraftPeek-KeyBackup`（该模式的原型）。

## 4. 现网仓库命名对照（§1.4 数据附表，2026-12-13 更新，63 行）

### 例外名（品牌 / 系统保留名 / 已登记命名债务，12 个）

> **何为例外名**：已对外使用、改名代价高于规范收益的名字（外链、徽章、搜索结果、用户记忆都会断）。
> `.github` 属 GitHub **系统保留名**；`Code-Time-Machine-1024` 是**已登记债务**，
> 因 `1024` 为活动品牌长期保留。

| 仓库 | 可见性 | delivery | 例外依据 |
|---|---|---|---|
| SpiritPal | public | release | 品牌连写（§1） |
| GameShell | public | tool | 品牌连写（§1）；原名 GalgameShell，2026-11-02 远程改名 |
| DraftPeek | public | release | 品牌连写（§1） |
| Saltline-plus | public | tool | 品牌连写（第三方游戏品牌 Saltline + -plus 后缀，§1） |
| ReSerendipity | public | content | 品牌兼账号名（§1） |
| dsh-superagent | public | tool | 上游生态名（与 `deepseek-ai/dsh-superagent-prototype` 对齐，ADR-0017） |
| winlator-app | public | tool | 上游生态名派生（winlator + -app，ADR-0017 同型） |
| rewq | private | service | 历史品牌名；按 §15.5 `credentials` 管理 |
| .github | public | policy | 系统保留名（§1） |
| Code-Time-Machine-1024 | public | service | `1024` 为活动品牌，长期登记 |
| demo2 | private | content | 全小写占位名（§1）；2026-12-02 补登记 |
| Eirlys | private | tool | 品牌名（单词无分隔，§1 例外）；原名 whalemate，2026-12 远程改名 |

### Train Case（51 个）

| 仓库 | 可见性 | delivery |
|---|---|---|
| Agent-Knowledge | private | content |
| AI-Girls-Assets | private | content |
| AI-Girls-Anime | private | content |
| AI-Girls-Comic | private | content |
| Android-IconAutoArrange | public | release |
| Bilibili-Follow-Manager | private | tool |
| BookSpine-Wall | private | tool |
| Card-Studio | public | release |
| ChatGPT-Timezone-Fix | public | tool |
| ComfyUI-BatchPromptLoader | public | tool |
| ComfyUI-Exp | public | tool |
| DocScan-Swift | public | tool |
| DormitoryNotes | public | tool |
| Free-Model-Probe | public | service |
| Github-Repo-Scan | public | tool |
| Health-Info-Card | public | release |
| Hugging-Face | private | tool |
| IDPhoto-Mini | public | tool |
| Image-DuoModel | public | release |
| Image-DuoModel-Local | private | tool |
| Image-Scrapers | private | tool |
| Junction-Scanner | public | tool |
| Layered-Compact | public | tool |
| Lineart-Painter | public | release |
| Matting-Flash | public | tool |
| MiniMax-H3-Lite | public | release |
| MiniMax-H3-Lite-Local | private | tool |
| MirrorDuo | private | tool |
| Mooncake-Deconstruction | public | service |
| Multi-Tracker | public | tool |
| Nekogal-DL | private | tool |
| Object-Atlas | private | service |
| OrbitCube | private | tool |
| P0-Murder-Mystery | private | service |
| Prompt-Library | private | content |
| Prompt-Provenance | private | tool |
| RTX-VSR-Lite | public | library |
| Scan-Memories | private | tool |
| SeedVR2-Turbo | public | release |
| Subject-Courseware-Studio | private | content |
| Subtitle-Flash | public | tool |
| Superagent-Demo | private | tool |
| TripoSR-Lite | public | tool |
| TTS-MultiModel | public | release |
| Unfading-Wall | public | service |
| VOSR2-Flash | public | release |
| Website-Genshin-Impact | private | service |
| Website-Honkai-Star-Rail | private | service |
| Website-Site-Toolchain | public | tool |
| Website-Wuthering-Waves | private | service |
| Website-Zenless-Zone-Zero | private | service |

> 已登记命名例外（品牌与待改名债务，不参与 §1 命名校验）：rewq、Code-Time-Machine-1024、dsh-superagent、Saltline-plus、winlator-app、demo2、Eirlys
>
> 2026-12-13 变更（**对账修复批次 + 新仓入账**，ADR-0026）：① `TTS-Turbo` 远程仍为 **`TTS-MultiModel`**（12-03 的改名未落到远程，备份仓名亦为 `TTS-MultiModel-KeyBackup`），§4 / `desired-state.json` / README / 调用点回滚为 `TTS-MultiModel`；② `ComfyUI-Experiment-Toolbox` 远程已改名 **`ComfyUI-Exp`**（12-09 有推送）；③ `whalemate` 远程已改名 **`Eirlys`**（12-12 有推送，仍在例外名表）；④ 新登记 `AI-Girls-Anime`（private / content / active / none，2026-12-07 从 `AI-Girls-Comic` 拆出）；⑤ `DormitoryNotes` 已转 **public**，且无部署目标，delivery 由 `service` 校正为 **`tool`**。本表 62 → 63 行（例外名 12 不变，Train Case 50 → 51），合计 72 → **73 仓**（63 + 10 备份仓）；lifecycle active 39 → 40、maintenance 20 / archived 13 不变；delivery tool 30 → 31、service 12 → 11、content 7 → 8，release 11 / backup 10 / library 1 / policy 1 不变；`EXCLUDED_FROM_RELEASE_STANDARD` 61 → 62 项。
>
> 2026-12-03 事实修订：`TTS-MultiModel` 已更名 `TTS-Turbo`，§4、`desired-state.json`、README 与当前登记清单同步；`VIctory-NVIDIA` 为 DMCA 451 的不可核验 fork，按 `GOVERNANCE-EXCLUSIONS.md` §十三 豁免，不登记、不参与差集 B/C。（**2026-12-13 更正**：该改名未落到远程，远程仓名仍为 `TTS-MultiModel`，本条已被上方对账批次回滚；保留原文作历史留痕。）
>
> 2026-12-02 变更（**补登记 + 撤回待删**，owner 指令「继续」）：将远端已存在但未入账的 9 个自有非 fork 仓补登记——`AI-Girls-Assets`（private / content）、`demo2`（private / content）、`whalemate`（private / tool，撤回 2026-11-21 的 `pending_delete`）、`DocScan-Swift`、`IDPhoto-Mini`、`Layered-Compact`、`Matting-Flash`、`Subtitle-Flash`、`TripoSR-Lite`（均 public / tool）。本表 53 → 62 行（例外名 10 → 12，Train Case 43 → 50），合计 63 → 72 仓（62 + 10 备份仓）；lifecycle active 30 → 39，maintenance 20 / archived 13 不变；delivery tool 23 → 30、content 5 → 7，release 11 不变。`check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD` 52 → 61 项；`pending_delete` 清空。决策记录见 ADR-0025。
>
> 2026-11-21 变更（**lifecycle 定位校准**，owner 裁决「Image-DuoModel 不需要升，其余按审计建议执行」）：基于当日全账号 90 天窗口审计（§15.2 判据「active = 近 90 天有新功能提交或新 Release」，窗口 2026-08-23 起），**升 `active` 7 仓**——`DraftPeek`（8 feat，最近 11-15 真 PTY / 插件信任闸门；4 Release，v1.1.2 于 11-16；公开仓 governance-baseline + tag-protection-v 已具备）、`Github-Repo-Scan`（6 feat，最近 11-21 健康分功能；公开仓 rulesets 已具备）、`P0-Murder-Mystery`（9 feat 至 11-19）、`Nekogal-DL`（6 feat 至 11-08，发布链 + OpenAPI 契约）、`Website-Genshin-Impact`（12 feat 至 11-12）、`Website-Honkai-Star-Rail`（7 feat 至 11-13 版本追平 + i18n）、`Website-Zenless-Zone-Zero`（9 feat 至 11-05 多语种题库）；**降 `maintenance` 3 仓**——`AI-Girls-Comic`（11-17 建仓即 freeze Phase 0，4 commits 全 docs/chore）、`Superagent-Demo`（3 commits 全 README / 工程件）、`Image-DuoModel-Local`（3 commits 全文档回填；其「随父仓升档」的伴随理由随 `Image-DuoModel` 维持 maintenance 而消失，按自身活动口径降档）。审计候选中的 `Image-DuoModel`（9 Release 但 owner 裁决维持）、`MiniMax-H3-Lite`（Release 停在 46 天前，已稳态）、`Website-Wuthering-Waves` / `Card-Studio` / `Lineart-Painter` / `Health-Info-Card` / `Code-Time-Machine-1024`（中等证据，本轮不动）均维持原档。矩阵展示图换版 `readme-govgithub-3-20261121-r3.svg`（周检 29 / 月检 21），根 README 中英计数同步。本表行数不变，合计仍 63 仓；lifecycle active 25 → 29、maintenance 25 → 21、archived 13 不变；delivery 计数不变。
>
> 2026-11-21 变更（**撤登记**，owner 裁决「这个不需要登记，它里面几乎没有什么内容，后续是直接删除的」）：`whalemate` 从本表与 `desired-state.json` 移出，改由 `desired-state.json` 的 `pending_delete` 声明（远端仍存在、不入 §4 台账、不参与 §1 命名校验与差集 B/C，待删除），机制见 **ADR-0024** 与 `GOVERNANCE-EXCLUSIONS.md` §十二。本表 54 → 53 行（例外名 11 → 10，Train Case 43 不变），合计 64 → 63 仓（53 + 10 备份仓）；lifecycle active 26 → 25，`maintenance` 25 / `archived` 13 不变；`check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD` 53 → 52 项已同步。原 2026-11-20 登记条保留为历史记录，不再作为执行依据。
>
> 2026-11-20 变更（新仓入账，六轮分析落地批次）：登记 `Image-DuoModel-Local`（private / tool / active / none；Image-DuoModel 本地资产伴随仓，含 merge 脚本与 overlay 清单，对照 `MiniMax-H3-Lite-Local` 先例，无 AGENTS.md 故不设 `tracked_agents_allow`）与 `whalemate`（private / tool / active / none；Tauri 2 + React 桌面 AI 角色陪伴应用）。`whalemate` 取证确认无签名密钥 / 无 updater 配置 / 无 KeyBackup 仓，故 `risk=[]`；其当前 0 Release、无 CHANGELOG / release-governance，按 owner 裁决**先按 tool 登记真实状态**，待补齐发布链后再提 ADR 转 `release`。`Image-DuoModel-Local` 为合规 Train Case 名入 Train Case 表；`whalemate`（全小写产品名，非 Train Case）按 §1 入例外名表并在命名豁免声明行补录该名。本表 42 → 54 行（例外名 10 → 11 + Train Case 42 → 43），合计 62 → 64 仓（54 + 10 备份仓）；lifecycle active 24 → 26、maintenance 25 / archived 13 不变。`check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD` 51 → 53 项已同步。
>
> 2026-11-20 变更（**归档入账**，owner 指令）：`MirrorDuo`（private / tool / none）由 `active` 改为 **`archived`**。按 §15.7 顺序执行：先在仓内根 `README.md` 顶部加入统一暂时归档声明块（`93e503c`，pre-push 8 项 PASS），推送确认远端 `refs/heads/main` 同为 `93e503c` 后 `gh repo archive` 置 GitHub 只读（复核 `isArchived=true`），最后同步 `desired-state.json` 与本表。本表行数不变（52 行 = 例外名 10 + Train Case 42），合计仍 62 仓（52 + 10 备份仓）；lifecycle 计数 active 25 → 24、archived 12 → 13，`maintenance` 维持 25。本地克隆按 owner 指令在本轮收尾删除，仓内可入库内容（含 `local/` 三份台账）删除前已全部推送。
>
> 2026-11-20 例外（**单仓 `AGENTS.md` 入库**，owner 指令「解除 ignore，push」「作为例外」）：`MirrorDuo` 即将删除本地克隆，其根 `AGENTS.md`（6.9 KB，承载构建/回归命令与素材形态铁律）按 §7.1 本应只留本地、删除即永久丢失，故临时解档 → 放开 ignore 入库（`6d3ce72`，因仓内 `pre-push` 第 1 项硬编码阻断而用 `--no-verify`）→ 重新归档（复核 `isArchived=true`、远端 `AGENTS.md` 6939 B）。例外在 `desired-state.json` 登记 `tracked_agents_allow: ["AGENTS.md"]`（`audit-drift.py` 已支持该字段），范围仅限本仓，见 **ADR-0021**，不作为其他仓库先例。
>
> 2026-11-03 变更：`GalgameShell` 于 2026-11-02 远程改名为 `GameShell`（本地目录与 remote 已同步，仍属例外名「品牌连写」）；新登记 `DormitoryNotes-Godot`（private / service / active / none）与 `KeyBackup-Passwords`（private / backup / maintenance，仅 §3、不进本表，账号级口令保险库，命名例外见 ADR-0016）；本表 42 → 43 行，Train Case 34 → 35；合计 51 → 53 仓（43 + 10 备份仓）。
>
> 2026-11-17 变更（**平台动作入账**，对账修复批次）：① `DormitoryNotes-Godot` 远程已改名为 **`DormitoryNotes`**（`gh api` 实测 `full_name=ReSerendipity/DormitoryNotes`，旧名重定向生效；改名推送时间 2026-11-16 15:35 UTC，先动远程后补台账，属流程反例，§4/§6 的「先改 §4 再动远程」顺序约束后续以 ADR-0020 强化）；本表行数不变（Train Case 内改名）。② `P0-Murder-Mystery` 可见性 public → **private**（远程实测 `private=true`，owner 平台动作；该仓本就属第四轮豁免、自带 `.github/dependabot.yml`，不新增豁免登记）。本表仍 51 行（例外名 10 + Train Case 41）；合计仍 61 仓（51 + 10 备份仓）。`check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD` 与 `GOVERNANCE-EXCLUSIONS.md` §11.1 已同步改名。
>
> 2026-11-17 变更（新仓入账）：登记 `AI-Girls-Comic`（private / content / active / none；AI 模型拟人漫画《模型事务所》的设定、资产与页面生产仓，图像走 Git LFS）。本表 51 → 52 行（例外名 10 + Train Case 42）；合计 61 → 62 仓（52 + 10 备份仓）。
>
> 2026-11-08 变更（转公开已执行，事实记录）：`dsh-superagent` 的可见性已由 private 切换为 **public**，远程仓库实测 `visibility=public`（`gh api repos/ReSerendipity/dsh-superagent`）。依据是分发方式——插件必须以公开仓库地址分发，外部才能用 `dsh plugin add "git+https://github.com/ReSerendipity/dsh-superagent.git#<commit>"` 安装。切换当日一次性完成了此前约定的四件事：① 远程 visibility 切为 public；② 本表该行改为 public；③ `desired-state.json` 改为 public；④ `GOVERNANCE-EXCLUSIONS.md` §11.1 移出该行（13 → 12）。切换前已补齐 `.github/dependabot.yml`（npm 与 github-actions 两生态，`cooldown.default-days: 7`，§19.1）。原 2026-11-07「先停在切换之前」的过渡态记录由本条事实替代。
>
> 2026-11-07 变更（第二次，账号级漂移裁决）：新登记 `Prompt-Provenance`（private / tool / active / none）、`Superagent-Demo`（private / tool / active / none）、`Junction-Scanner`（public / tool / archived / none），`dsh-superagent`（private / tool / active / none）由 Train Case 转入**例外名**（上游生态名，ADR-0017）；`JunctionScanner` 远程改名为 `Junction-Scanner`、`superagent-demo` 改名为 `Superagent-Demo`（均无本地克隆，无需同步目录）；`Offer-Landing-Kit`（public / service / archived）与 `Unity`（private / tool / maintenance）远程 404 已不存在，移出台账。本表 44 → 45 行（例外名维持 8：`dsh-superagent` 顶替 `Unity`；Train Case 36 → 37）；合计 54 → 55 仓（45 + 10 备份仓）。

> 2026-11-08 变更（新仓入账）：登记 `BookSpine-Wall`、`MirrorDuo`、`OrbitCube`（均 private / tool / active / none，名为 Train Case 合规名，直接入 Train Case 表）与 `dsh-superagent-archive`（private / tool / maintenance / none；例外名，继承 `dsh-superagent` 的上游生态名，ADR-0018）。本表 45 → 49 行（例外名 8 → 9；Train Case 37 → 40）；合计 55 → 59 仓（49 + 10 备份仓）。同批修正 §15.6 遗留的旧计数（54 仓 / 44 行 → 59 仓 / 49 行）。
> `dsh-superagent-archive` 实质只读，但 GitHub `archived=false`，故 `lifecycle` 按 §15.2 判据记 `maintenance`；是否真正 archive 属平台设置，待所有者裁决。
>
> 2026-11-11 变更（集合差收敛）：按业主裁决收敛账号级集合差。① 登记 `Saltline-plus`（public / tool / active / none；第三方游戏的非官方周边工具，品牌连写 `Saltline` + `-plus`，按 §1 入例外名）；② 登记 `winlator-app`（public / tool / active / none；Android 端以 Wine + Box86/Box64 运行 Windows 应用的工具仓，上游生态名 `winlator` + `-app` 派生，ADR-0017 同型）；③ 移除 `dsh-superagent-archive`（远程已删除：2026-11-11 `gh api repos/ReSerendipity/dsh-superagent-archive` 返回 404、`gh repo list` 无该名、远端 61 仓无改名候选）。本表 50 → 51 行（例外名 9 → 10，Train Case 维持 41）；合计 60 → 61 仓（51 + 10 备份仓）；`EXCLUDED_FROM_RELEASE_STANDARD` 49 → 50 项。
>
> 2026-11-11 变更（新仓入账）：登记 `Scan-Memories`（private / tool / active / none；Three.js 三维扫描浏览工具，名字为合规 Train Case 名，直接入 Train Case 表）。本表 49 → 50 行（例外名维持 9；Train Case 40 → 41）；合计 59 → 60 仓（50 + 10 备份仓）。
>
> 2026-11-07 变更（第一次）：新登记 `dsh-superagent`（private / tool / active / none；官方原型的 Windows 适配插件，寄住官方 DeepSeek Harness）；本表 43 → 44 行，Train Case 35 → 36；合计 53 → 54 仓（44 + 10 备份仓）。远程仍有 `JunctionScanner`、`Prompt-Provenance`、`superagent-demo` 未登记与 `Offer-Landing-Kit`、`Unity` 已不存在四类既有漂移，属账号级待裁决项，本次不代为定档。
>
> 2026-11-01 变更：补登记漏登仓 `Subject-Courseware-Studio`（private / content / active / none）与 `VOSR2-Lite-KeyBackup`（private / backup / maintenance，仅 §3，不进本表）；本表 41 → 42 行，Train Case 33 → 34；合计 49 → 51 仓（42 + 9 备份仓）。
>
> 2026-10-31 变更：新增 `Object-Atlas`（private / service / active / distribution=none，私有 repo 接入治理），本表 40 → 41 行，Train Case 32 → 33；合计 48 → 49 仓（41 + 8 备份仓）。
>
> 2026-10-24 变更：新增 VOSR2-Lite（public / release / active，发布链 PR #1 已合并），本表 39 → 40 行，Train Case 31 → 32；总数 46 → 47。
>
> 2026-10-24 变更：新增 `Website-Site-Toolchain`（public / tool / active，2026-10-23 创建的结构签名门禁工具链），本表 38 → 39 行，Train Case 30 → 31；总数 45 → 46。
>
> 2026-10-23 变更：新增 `MiniMax-H3-Lite-Local`（private / tool / maintenance），本表 37 → 38 行，Train Case 29 → 30；总数 44 → 45。
>
> 2026-10-22 变更（两轴模型落地，ADR-0006）：本表由 19 行扩为 37 行 = 全部非 `backup` 仓，7 个备份仓退出本表；
> 例外名独立成表（9 行），不再依赖「豁免清单」隐藏命名问题。此前四轮豁免历史见 `GOVERNANCE-EXCLUSIONS.md`。
>
> 2026-10-22 改名：`p0-murder-mystery` → `P0-Murder-Mystery`（`gh repo rename`，旧名保留重定向），
> 从例外名表转入 Train Case；例外名 9 → 8，Train Case 28 → 29，总数仍 37。

> 2026-10-13 变更：`agent-knowledge` → `Agent-Knowledge`、`prompt-library` → `Prompt-Library`（远程 + 本地均已改名，旧名保留重定向）。
>
> 2026-10-16 变更：`Image-MultiModel` → `Image-duoModel`（远程已改名，旧名保留重定向，本表此前未跟上）；补入此前完全未登记的 `Android-IconAutoArrange`、`Free-Model-Probe`、`chatgpt-timezone-fix`；本节标题条数由 27 修正为实际 32 行。
>
> 2026-10-17 变更：`chatgpt-timezone-fix` → `ChatGPT-Timezone-Fix`（`gh repo rename`，同一仓库 id 1421498928，旧名保留重定向；本机无该仓克隆，故 §6 的目录同步三步不适用）。
>
> 2026-10-17 变更：`Image-duoModel` → `Image-DuoModel`（`gh repo rename`，同一仓库 id 1329392361；改名前后 `pushed_at=2026-10-17T03:21:29Z` 未变，据此判定无并发写入）。本机克隆目录 `Image-MultiModel` 与 remote URL 已按 §6 三步一并校正为 `Image-DuoModel`。旧名 `Image-duoModel` / `Image-MultiModel` 均保留 GitHub 重定向，外链不断。**命名不合规欠账至此清零**，§4 检查脚本不再需要任何命名欠账豁免行。
>
> 取数口径：`GET /users/ReSerendipity/repos` 只返回公开仓，标为 `private` 的行无法由该端点证实或证伪，本轮未逐一复核（含三个 `-KeyBackup` 仓与 `Image-MultiModel-KeyBackup` 这条沿用旧项目名的条目）。任何"可见性/存在性"结论都要现场重取。
>
> 2026-10-19 变更：`Image-MultiModel-KeyBackup` → `Image-DuoModel-KeyBackup`（`gh repo rename`，父仓 `Image-MultiModel` → `Image-DuoModel` 两轮改名后，备份仓名按 §3 模式 `<项目名>-KeyBackup` 跟进对齐；旧名保留 GitHub 重定向，实测旧名请求返 200）。
>
> 2026-10-19 变更（**豁免升级**，用户裁决）：**排除清单 17 项由「不适用 §10」升级为「不适用整个 REPOSITORY_GUIDELINES.md（§1-§11；2026-10-21 起随 §12-§14 新增，现行范围已扩至 §1–§14）」**。据此从本表移除 10 行：`Unity`（保留名）、`Multi-Tracker`、`Unfading-Wall`、`ComfyUI-BatchPromptLoader`、`Bilibili-Follow-Manager`、`Hugging-Face`（用户点名豁免 6 个中的 5 个短横线名）与 4 个 `*-KeyBackup`；保留名 6→5、短横线 32→23，全表 38→28 行。被移除仓不再参与 §1 命名校验与差集 B/C（脚本 `EXCLUDED_FROM_REGISTRY` 扩至 13 项），其存在与豁免语义由脚本声明与本仓 `GOVERNANCE-EXCLUSIONS.md` 承载。**已交付产物（发布文档、CHANGELOG、流水线）一律保留。**
>
> 2026-10-19 变更（**第二轮豁免**，用户裁决）：`Mooncake-Deconstruction`、`Offer-Landing-Kit`、`Android-IconAutoArrange`、`Free-Model-Probe`、`ChatGPT-Timezone-Fix`、`RTX-VSR-Lite` 六仓加入豁免清单（共 23 项）。本表再移除 6 行：短横线 23→17，全表 28→22 行；脚本 `EXCLUDED_FROM_REGISTRY` 扩至 19 项。
>
> 2026-10-18 追加：**备份仓 / 非台账副本不进本对照表**——`rewq`（非台账副本）、`Android-IconAutoArrange-Assets-Backup`（资源备份仓）、`Android-IconAutoArrange-KeyBackup`（密钥备份仓）三者未登记于此（2026-10-19 起表内也不再有任何 `*-KeyBackup` 行，本原则完全成立）。**豁免语义（2026-10-21 第四轮后）**：排除清单 29 项整体豁免整个规范；脚本 `EXCLUDED_FROM_REGISTRY`（25 项）承载「台账 + 命名」维度的豁免载体——两者同源，不可只改一处。
>
> 2026-10-20 变更（**第三轮豁免 + 备份仓补录**，用户裁决）：`Code-Time-Machine-1024`（当日新建的 TRAE 1024Builder 展示站；远程实名即此大写形式）与 `SpiritPal-KeyBackup`（§3 密钥备份仓，2026-10-20 新建、此前遗漏）加入豁免清单（**共 25 项**），**均不登记本表**；脚本 `EXCLUDED_FROM_REGISTRY` 扩至 **21 项**、`EXCLUDED_FROM_RELEASE_STANDARD` 扩至 **25 项**。用户同时裁决：**密钥/资产备份仓按性质即须豁免，不需逐仓审批**。`Code-Time-Machine-1024` 的分段 `1024` 以数字开头、不合 §1 Train Case，因整体豁免不作整改；撤销豁免前须先改名并补登本表。
>
> 2026-10-21 变更（**第四轮豁免**，用户点名）：`p0-murder-mystery`、`Health-Info-Card`、`Lineart-Painter`、`Card-Studio` 四仓加入豁免清单（**共 29 项**，均为 public），**均不登记本表**；本表再移除 3 行（后三者原登记于短横线节，`p0-murder-mystery` 此前未登记）：短横线 17→14，全表 22→19 行。脚本 `EXCLUDED_FROM_REGISTRY` 扩至 **25 项**、`EXCLUDED_FROM_RELEASE_STANDARD` 扩至 **29 项**。语义：不适用整部规范，已交付产物一律保留。
>
> 2026-10-18 新增：本节对照表已从「本地命令手工跑」改为**远端 CI 门禁**——`ci.yml` 的 `repo-registry` 作业在任何 PR 与本仓推送时自动对账，并挂 `schedule` 周检（周一 03:00 UTC），覆盖「本仓无改动、台账却被外部动作改漂移」的场景。脚本与退出码口径不变（1=有差集，2=无法判定，两者都判红），本机不再需要跑它。该作业同时是 `main` 的必需检查之一（见 §2）。
>
> 2026-10-30 变更（owner 裁决，当日定稿「远程优先、本地最少化」）：曾一度取消全部 `schedule`，
> 经澄清本仓为公开仓、Actions 为免费额度后恢复周检——`repo-registry` 作业在任何 PR 与本仓推送时
> 自动对账，并保留 `schedule` 周检（周一 03:00 UTC）覆盖「本仓无改动、台账被外部动作改漂移」的
> 场景；`drift-audit.yml` 同时提供手动触发与命中 `desired-state.json` 的 PR 触发作为补充载体。
> 本地不再承担定期对账，仅保留天然本地载体（`.githooks/pre-push`、`check-agents-md-size.sh`、owner 凭据抽查）。

## 5. 变更流程

- **新建仓库**：先跑 `.github/scripts/scaffold-repo.sh <Repo-Name> [--private|--public] [--delivery release|service|tool|content] [--create-remote]` 生成骨架（README 含治理引用、CHANGELOG、`docs/release-governance.md`、`.gitignore`、`.githooks/pre-push`，并设 `core.hooksPath`），再按脚本打印的五处清单补治理文档。**不要先手搓目录**——骨架漏项是最常见的返工来源。
- 重命名仓库：先改远程（`gh repo rename`，旧名保留重定向），再同步本地目录与 remote URL，详细步骤见 §6。
- 本地目录被占用（进程/Agent 活动）时不强行改名，等待释放后处理。
- 本规范变更需同步更新 `.github` 仓库中的本文件与 README 索引。

## 6. 本地目录与远程仓库一致性（§1.4 执行细则，2026-10-13 新增）

- **平台动作先改台账（2026-11-17 新增，ADR-0020）**：改名 / 可见性 / 归档 / 平台设置（`delete_branch_on_merge`、`allow_auto_merge`、ruleset）一律**先改台账（§4 + `desired-state.json`）再动远程**；先动了远程的，当日按对账修复批次补录并在 §4 留痕（2026-11-17 变更条为首个先例）。
- **可见性变更是不可逆平台动作（2026-12-13 新增）**：`private → public` 一旦生效，历史提交、issue、release 资产与 fork 关系全部随仓库历史公开，撤回只能转回 private 但无法收回已公开的内容。因此：① 须 owner 明确二次确认（不接受「顺手转公开」「测试需要」）；② 提交前先跑 `git log --all --diff-filter=A` 自查是否曾入库口令、密钥、内网地址；③ 变更后 24 小时内跑一次 `audit-drift.py` 复核可见性与保护项（每日排程已覆盖，见 §20）。`KeyBackup-Passwords`（明文口令台账）与各 `-KeyBackup` 仓属**永不转公开**一类，转公开即等同全量泄露。
- 本地克隆目录名必须与远程仓库名**逐字符一致**（含大小写）：远程 `Image-Scrapers` ↔ 本地 `Image-Scrapers`。
- 远程重命名后本地同步三步：
  1. `gh repo rename <新名> -R <owner>/<旧名>`（GitHub 旧名自动重定向，外链不断）；
  2. 本地更新 remote URL：`git remote set-url origin https://github.com/<owner>/<新名>.git`；
  3. 本地目录改名（Windows 文件系统大小写不敏感，须两段式：`mv Old Old.__tmp__ && mv Old.__tmp__ New`）。
- 重命名后仓库内引用旧名的位置需同步更新：文档（README）、`.github/CODEOWNERS`、hooks、CI 配置。
- 已知历史偏差（2026-10-13 已全部对齐）：`image-scrapers`→`Image-Scrapers`、`MiniMax-H3-lite`→`MiniMax-H3-Lite`、`SeedVR2-lite`→`SeedVR2-Lite`（仅本地）；`prompt-library`→`Prompt-Library`、`agent-knowledge`→`Agent-Knowledge`（远程 + 本地）。
- 2026-10-17 追加对齐：远程 `Image-MultiModel` 经 `Image-duoModel` 两次改名后定为 `Image-DuoModel`；本机克隆目录与 remote URL 已按本节三步同步为 `Image-DuoModel`。

## 7. AGENTS.md 治理（单一本地文件 / 内联完整契约 / 阅读频率拆分；2026-10-30 修订）

**定位**：每个仓库只有一个根 `AGENTS.md`，只在本机保留、不入库。根文件是**本地唯一完整版**：内联契约 v2 的全部硬约束与本仓每次开工必读的细则；不再保留 `docs/AGENTS.md` 与 `local/AGENTS.md` 第二份副本。只有特定模块/任务才读的细节按阅读频率下沉到 `local/agents/**`。

### 7.1 归属与入库

- 每个仓**只有一个** `AGENTS.md`，位于仓库根目录；`docs/AGENTS.md`、`local/AGENTS.md`、嵌套/模块级 `AGENTS.md` 一律不建、不入库。
- `AGENTS.md` **一律不入库**：在仓库**现有** `.gitignore` 中增加 `AGENTS.md`（无斜线模式，匹配任意深度），**不得删除或覆盖**密钥、大文件、构建产物、`local/` 等既有规则；不再有 `!/AGENTS.md` 白名单。
- 公开仓与私有仓同一口径：`AGENTS.md` 是本地维护者上下文，私有仓也不上传 `AGENTS.md`；唯一例外是已登记的私有资产备份仓（见本节迁移结果与 `GOVERNANCE-EXCLUSIONS.md` §十）。
- 公开可分发入口是 `docs/agent-contract.md`（tracked，逐字节复制模板）与根 `README.md`；fresh clone / CI / 协作者环境中没有 `AGENTS.md` 属预期。
- 私有仓的备份对象是非 `AGENTS.md` 的本地上下文（`local/agents/**`、`FIX_LOG.md` 等）；是否上传按各仓现有 `.gitignore` 与本节执行。
- 误入库恢复：`git rm --cached AGENTS.md` + `.gitignore` 写 `AGENTS.md` + commit + push；本地文件保留。
- **存量副本处置（2026-10-30 定稿，ADR-0011）**：`docs/AGENTS.md` 与 `local/AGENTS.md` 不再是第二份完整版，内容逐条并入根 `AGENTS.md` 后删除。清单：`local/AGENTS.md` 9 份（Agent-Knowledge、ComfyUI-Exp、DraftPeek、GalgameShell、Github-Repo-Scan、Image-DuoModel、SeedVR2-Lite、SpiritPal、TTS-MultiModel）；`docs/AGENTS.md` 5 份（Agent-Knowledge、Image-Scrapers、Nekogal-DL、Prompt-Library、ReSerendipity）。删除前必须 `git ls-files <path>` 为空；被跟踪则停止并上报。清偿进度以 ADR-0011 的执行台账为准。
- **迁移结果（2026-10-29 复核）**：非归档仓已无跟踪的根 `AGENTS.md`（`ComfyUI-BatchPromptLoader`、`VOSR2-Lite` 已于 2026-10-29 取消跟踪）；10 个归档仓仍跟踪，按只读处理，迁移需先 unarchive。`self-purify.yml` 自 2026-10-24 默认阻断，已在 6 个下游仓接入（DraftPeek / Image-DuoModel / MiniMax-H3-Lite / SeedVR2-Lite / SpiritPal / TTS-MultiModel，调用清单以 `desired-state.json` 的 `reusable_workflows.callers` 为准）；其余非归档公开仓尚未接入，依赖本地 `.githooks/pre-push` 与 `check-agents-md-size.sh`，`audit-drift.py` 对公开仓与可见私有仓兜底检查误跟踪。
- **归档仓清偿（2026-10-30，owner 指令）**：上条遗留的 10 个归档仓已按 §15.7「已归档仓补动作」流程批量处理——unarchive → API 删除跟踪的根 `AGENTS.md`（提交仅含取消跟踪，历史保留，DCO + noreply）→ 即时重新 archive，全程 `lifecycle` 保持 `archived`、`desired-state.json` 无改动。10 仓 commit：Android-IconAutoArrange `92b7db43`、Bilibili-Follow-Manager `85d419ec`、ChatGPT-Timezone-Fix `3ae57bed`、Free-Model-Probe `6ddb86d7`、Hugging-Face `a0333e57`、Mooncake-Deconstruction `bee81f6a`、Multi-Tracker `4d735b69`、Offer-Landing-Kit `eae4ce74`、RTX-VSR-Lite `33871015`、Unfading-Wall `c44abc5c`。至此**全账号跟踪树中的 `AGENTS.md` 清零**（§七 7.1 白名单路径与本条例外不受影响）。
- **私有资产备份例外**：`MiniMax-H3-Lite-Local` 的 `overlay/local/` 是公开仓本地资产的备份对象，允许按 `GOVERNANCE-EXCLUSIONS.md` §十 登记例外入库；该例外由 `desired-state.json` 的 `tracked_agents_allow` 声明，不构成其他私有仓上传 `AGENTS.md` 的依据。
- **发布验证例外**：`docs/execution/RELEASE_VERIFICATION.md` 是 §10.5 要求的发布验证产物，属 `GOVERNANCE-EXCLUSIONS.md` §七 7.1 的家族基线白名单；其余 `docs/execution/**` 仍按本节不入库。

### 7.2 质量标准

- **行数上限**：根 `AGENTS.md` ≤**300 行**（推荐 ≤150 行，唯一硬阈值）；拆分后的 `local/agents/<module|task>.md` 单文件建议 ≤300 行，超过继续按主题拆分。
- **最小结构**：本仓定位 / 开工前 / 硬约束（契约 v2 内联）/ 本仓专属红线 / 常用命令与验证 / 结构与发布 CI / 交付前 / 索引 / 维护；其中「开工前 / 硬约束 / 交付前 / 索引」四块不可删。
- **契约内联**：第 2 节必须逐字包含契约 v2 的五组条款——禁止入库清单与例外、DCO/noreply、平台设置、WIP 保护、发布链；跨仓逐字一致，由本地验收脚本比对块哈希。
- **单一职责**：全仓规则只写根文件；拆分文件只写本模块/任务内容，不复制全仓规则。
- **时效性**：文首维护「最后更新 / 契约版本」；目录结构或发布版本变化后同步更新。
- **引用可解析**：文中出现的仓内路径必须真实存在；引用 `local/` 文档时标注「本地文档，未随仓库发布」。
- **本地安全**：虽然不入库，仍不得把密钥、token、口令写进 `AGENTS.md`；需要记录位置时只写指路。
- **vendored / 上游子目录**：自带嵌套 `.git` 的第三方目录不纳入本节；其 `AGENTS.md` 归上游。

### 7.3 执行载体

- **入库侧**：`self-purify.yml` 已于 2026-10-24 翻转为阻断任何被跟踪的 `AGENTS.md`（默认开启；例外仓须先在 `GOVERNANCE-EXCLUSIONS.md` 登记理由与解除条件，再显式传 `enforce_critical_checks: false`）。
- **契约一致性**：`audit-drift.py` 比对仓内 `docs/agent-contract.md` 与 `governance/templates/agent-contract.md`，不一致判红。
- **行数检查**：`.github/scripts/check-agents-md-size.sh` 默认上限 300，检查根 `AGENTS.md` 与 `local/agents/*.md`；非 CI 门禁。
- **脚手架**：`scaffold-repo.sh` 复制 `governance/templates/AGENTS_TEMPLATE.md` 生成根 `AGENTS.md`（本地文件），并写入新仓最小 `.gitignore`（`/local/` + `AGENTS.md`）；密钥、大文件、构建产物等规则由各仓按 §3/§9 继续追加，不是替换整个 `.gitignore`。
- **调用**：`bash .github/scripts/check-agents-md-size.sh --root <仓库目录>`；可挂本地 `pre-commit`。
- **扫描口径**：只算活动文件，排除归档/备份副本、生成目录与嵌套 git 仓；`--include-nested` 显式纳入。
- **内联契约一致性**：根 `AGENTS.md` 不入库，无法进 CI；由会话自检 + 本地验收脚本（比对第 2 节块哈希与必含章节）承担，验收记录随任务台账留存。

### 7.4 自进化协议

**触发条件（任一命中，任务收尾时必须处理）**：

1. 同一失败签名第二次出现；
2. 新验证出可复用的命令 / 构建 / 测试 / 发布路径；
3. 目录结构、依赖版本、平台约束变化；
4. 用户对同一做法纠正 ≥2 次或给出长期偏好；
5. 新增安全 / 合规 / 平台硬约束；
6. 同一次验证中出现假绿 / 假红，或发现门禁 / 验证器自身有缺陷（2026-11-20，ADR-0022）。

**写到哪里**：

| 内容 | 位置 |
|---|---|
| 根入口、契约内联、硬约束、交付前、索引 | 根 `AGENTS.md`（≤300 行，本地） |
| 模块 / 任务细节 | `local/agents/<module\|task>.md`（本地） |
| 踩坑台账 / 失败签名 | `local/agents/GOTCHAS.md`（优先）；存量 `docs/agents/GOTCHAS.md` 视为历史分片 |
| 自进化修订记录 | `local/agents/REVISION_LOG.md`（优先）；存量 `docs/agents/REVISION_LOG.md` 视为历史分片 |
| 公开安全的最小契约 | `docs/agent-contract.md`（tracked，逐字节模板） |
| 一次性日志、调试过程、机器绝对路径 | 不入库，留在 `local/` 或删除 |

#### 7.4.1 GOTCHAS 台账格式

- **路径**：优先 `local/agents/GOTCHAS.md`；存量 `docs/agents/GOTCHAS.md` 保留并继续追加，不复制双份。
- **表头固定**：`| # | 坑点标题 | 触发场景 | 现象/报错 | 正确做法 | 首次发现日期 |`
- **追加纪律**：编号稳定递增、追加到表尾；一条只写一个坑；历史行不改不删；推荐带 `[sig:<kebab-case>]` 失败签名。
- **安全边界**：不得写密钥 / token / 口令 / 连接串；限制级内容只写指路，不摘正文。
- **触发**：每次踩坑 / 修 bug 后同批追加；任务收尾自检缺项视为未完成。

#### 7.4.2 REVISION_LOG 台账格式

- **路径**：优先 `local/agents/REVISION_LOG.md`；存量 `docs/agents/REVISION_LOG.md` 保留并继续追加。
- **表头固定 6 列**：`| 自进化版本 | 日期 | 触发原因 | 更新内容摘要 | 对应项目版本 | 已校验 |`
- **追加纪律**：版本唯一且单调；日期单调不减；一行一次修订；历史行不删不改；顶部协议版本号必须与最后一行对应。
- **机械校验**：有 `scripts/check_revision_log.py` 的仓继续用；没有的由任务收尾自检人工核对版本唯一 / 日期单调 / 列数一致。

#### 7.4.3 适用范围与存量处置

- **16 个非归档本地治理仓全部适用**：`.github`、Agent-Knowledge、ComfyUI-Exp、DraftPeek、GameShell、Github-Repo-Scan、Image-DuoModel、Image-Scrapers、Nekogal-DL、Prompt-Library、ReSerendipity、rewq、SeedVR2-Turbo、SpiritPal、TTS-MultiModel、VOSR2-Flash。
- 已有 `local/agents/` 台账的继续使用；只有 `docs/agents/` 的保留为历史分片并继续追加；两者都没有的新建 `local/agents/` 版本。
- 同一仓不得同时维护两份活跃台账；迁移只移动 / 追加，不删除历史；归档仓不追溯。

#### 7.4.4 模板与脚手架

- 模板：`governance/templates/GOTCHAS_TEMPLATE.md`、`governance/templates/REVISION_LOG_TEMPLATE.md`。
- `scaffold-repo.sh` 生成根 `AGENTS.md` 时同步创建 `local/agents/` 并复制两个模板（已存在则不覆盖）。
- **pre-push 强制闸**：`.github/scripts/check-ledger-append.ps1` 由各仓 `local/hooks/pre-push` 调用；代码 / 配置 / 脚本变更但 GOTCHAS 未新增行、根 `AGENTS.md` 变更但 REVISION_LOG 未新增行时阻断；提交信息写 `[skip-ledger]` 或「本次无踩坑」可放行。`.github/scripts/install-ledger-gate.ps1` 负责逐仓安装并保留原 hook 路径。
- **验收闸**：任务交付时对比 `local/agents/.ledger-baseline.json` 行数与任务基线；声明修 bug / 踩坑但台账未新增行，判 FAIL。
- **格式迁移与无损校验（ADR-0013）**：条目块 / 混杂表 → 标准 6 列表的迁移，零丢失判定禁用裸 `str.split('|')` 与逐片段包含；列数用只切未转义竖线 `re.split(r'(?<!\\)\|', …)`（判据恰 6 段），正文保全用实质词元（连续 CJK/字母数字 ≥6）包含 + CJK 字符集合差，被契约明文替换的旧抬头 / 章节标题 / 字段标签不计入丢失。编码损坏台账（PUA mojibake）须先 `mbcs→UTF-8` 反解、不可恢复字节落 `?` 并在迁移行登记计数，再标准化。**改变台账行数的迁移完成后，必须对每个受影响仓重跑 `check-ledger-append.ps1 -Root <repo>`（非 `-Enforce`）刷新 `.ledger-baseline.json`**，否则 pre-push 严格 `>` 判据在缩表后永久误拦。
- 模板只提供表头与示例行，不预填项目事实；各仓按实际追加。

**单条记录通用字段**（GOTCHAS 行或 REVISION_LOG 摘要至少覆盖）：

- 日期 + 稳定编号 / 版本；
- 触发场景 / 现象（可检索的报错原文或命令）；
- 根因（一句话）；
- 正确做法 / 命令；
- 证据（commit、run id、日志路径）；
- 适用范围与复核日期；
- 失败签名 `[sig:<kebab-case>]`（GOTCHAS 推荐）。

**变更流程**：

1. 先验证，禁止把猜测写成规范；
2. 只追加或精修，不静默改写硬约束 / 安全条款 / 治理规则；改治理口径先提 ADR；
3. `AGENTS.md` 与拆分文件是本地文件，不走 PR；`docs/agent-contract.md` 变更按 §17.2（作者可直推，非作者走 PR + DCO）；
4. 同一事实只留一处权威来源；
5. 文首维护协议版本 / 最后更新 / 对应项目版本；
6. 归档仓按 §15.7 处理。

**个性化边界**：各仓可增加架构地图、常用命令、领域术语、模块边界、已知坑；不得删减根文件四块；不得复制别仓路径 / 账号 / 端口 / 模型名。

**参考实现**：DraftPeek 的根 `AGENTS.md`（合并后的完整版）+ `docs/agents/GOTCHAS.md` + `FIX_LOG.md`（失败签名 → 假设 → 动作 → 结果）。

**定期收敛**：每个 Release 或至少每月复核，删除失效条目、合并重复签名、上提稳定结论、清理一次性内容。


### 7.5 拆分规则与标注

**拆分标准为阅读频率二分**：每次开工必读的内容留根文件；只有特定模块/任务才读的细节下沉。

**触发阈值**：根 `AGENTS.md` > 300 行；某章节只对一个模块 / 任务有效；根文件需要跳转才能读完。

**拆分去向**：统一进 `local/agents/`：

- 模块：`local/agents/<module>.md`
- 任务：`local/agents/<task>.md`
- 排障：`local/agents/GOTCHAS.md`

存量 `docs/agents/**` 保留为历史分片，不强制迁移；新增拆分优先进 `local/agents/`。禁止新增第二个 `AGENTS.md`。

**参考实践（2026-10-23 调研）**：

- [AGENTS.md 开放格式](https://agents.md/)把它定位为「给 agent 的 README」，根文件保持短小；
- [OpenAI Codex](https://github.com/openai/codex)支持从根到当前目录逐级读取嵌套 `AGENTS.md`，越深优先级越高，默认合并上限 32 KiB；
- [Claude Code memory](https://code.claude.com/docs/en/memory)建议单个指令文件 <200 行，超出后用 imports / path-scoped rules 做渐进披露；
- 社区经验：先合并重复条目，再按「每个任务都要看 / 只在某类任务看」二分；根文件常见控制在 50–150 行。

本账号适配：公开仓不跟踪嵌套 `AGENTS.md`，所以用 `local/agents/<module|task>.md` + 根索引实现同样的分层；**300 行是硬上限，推荐控制在 150 行以内**。

**根文件不再是纯路由器**：必须内联契约 v2 与每次开工必读的全部内容；只有「特定模块 / 任务才读」的细节下沉。索引表固定列：`文件 | 来源章节 | 管什么 | 什么时候读 | 最后更新`。

**完整标注（强制）**：每个拆分文件头部必须包含：

```markdown
<!-- agents-split
source: AGENTS.md#<section-anchor>
scope: <module|task>
owner: <repo/role>
updated: YYYY-MM-DD
-->
> 来源：根 `AGENTS.md` §X「章节名」｜范围：<module|task>｜最后更新：YYYY-MM-DD
> 上游入口：本地 `AGENTS.md`（本机维护上下文，不入库；公开契约入口是 `docs/agent-contract.md`）
```

根索引必须同步增加一行；如果拆分文件被跟踪（私有仓上传），提交信息写 `拆分：AGENTS.md#<section> → local/agents/<file>.md`。

**拆分纪律**：

1. 只移动，不删内容；同批更新根索引与所有引用；
2. 不新增被跟踪的嵌套 `AGENTS.md`；
3. 单个规则只在一个文件里定义；
4. 根文件 ≤300 行，拆分文件建议 ≤300 行；
5. 读取顺序：根 `AGENTS.md` → 根 `README.md` → `local/README.internal.md` → 只读相关拆分文件；
6. agent 可自行拆分，但必须完成上述标注并跑 `check-agents-md-size.sh`；
7. 内容矛盾时以代码 / 配置与治理规范为准，同批修正。

## 8. README 双版本制度（2026-10-13 新增；2026-10-19 按可见性分流；2026-11-08 补充历史沿革边界）

**本节适用范围：公开仓库。私有仓见下方例外。**

每个仓库有且仅有两份 README，分工如下：

| 文件 | 定位 | 是否入库（公开仓） |
|---|---|---|
| 根目录 `README.md` | **对外展示版**：这是什么、怎么用、怎么参与，面向 GitHub 访客；只描述当前形态与用法 | 入库、GitHub 渲染 |
| `local/README.internal.md` | **对内维护者说明**：本地环境约定、部署细节、内部字段引用、实验产物清单、维护者备忘 | **不入库**（§13.1 `local/` 容器；容器内唯一入库例外是两份台账，见 ADR-0019；2026-10-19 由 `docs/README.internal.md` 迁位） |

规则：

- **更新顺序（2026-10-23 定稿）**：默认只更新 `local/README.internal.md`；根 `README.md` 仅在用户明确要求时更新。对外版本更新时，必须同步检查安装 / 使用入口是否仍真实，避免“装修”掩盖失效。
- **适用范围例外（2026-11-12）**：与账号同名、`delivery=content` 的 profile 仓按**下文 §8.2 简历式精简模板**执行，不适用下列「中英双语 / 展示图 / badges」三项最低要求；其余公开仓不变。§8.2 是换模板而非免门禁，详见该节。
- **对外版最低要求（公开仓根 README）**：
  - 至少中英双语（中文为主 + English summary 或完整英文段）；
  - 至少 1 张项目展示图片（真实运行截图 / 真实设备照片 / 依据真实源码绘制的架构图，分级见 §8.1；**不得用效果图、设计稿或 AI 生成图充当**），必要时加 GIF 或短视频链接；
  - 带 GitHub Topics 与 badges（CI、license、version / release 至少其一）；
  - 图片 / 视频 / GIF 使用仓库内相对路径或稳定公开链接，禁止本地绝对路径；
  - 功能、限制、许可证必须真实，不得用装修掩盖未实现能力。
- **对外版更新触发**：用户明确要求；或对外可见的安装 / 使用入口已失效且属于 §18 的死引用 / 状态问题。其余默认只改内部版。
- **引用与状态检查**：根 README 的链接、图片、badges、Topics、Release / 许可证状态在每次对外更新时检查；死链、失效 badge、过时版本判红（与 §18 联动）。
- 分流判据：**陌生用户读了能否行动**——能行动的写根 `README.md`；不能行动的一律进内部版，不得写回根 README。落到一句话上：**一句话若不帮助陌生用户完成安装、使用或参与，就不该出现在根 `README.md`**。
- 判据落地三问（任一命中即进内部版）：① 是否必须使用本机路径 / 私有账号 / 内部数据才能照做？② 照做后能否得到可验证结果（装好、跑起来、配置生效）？③ 内容是否只对维护者有意义（实验记录、临时备忘、调试过程）？——**三问全否才写根 README**。
- 正例（留根）：安装与启动命令、环境变量表、端口与访问地址、Docker / APK / 桌面安装步骤、常见报错与处理。
- 反例（进内部版）：本机模型目录与盘符、内部账号与密钥、实验产物清单、维护者备忘、某次调试过程记录。
- **历史沿革不进对外版（2026-11-08 新增）**：已移除的部件、版本迁移与重建记录、调试过程、维护者备忘、历史计数都不写进根 `README.md`；其中可入库的沿革（已移除部件、迁移 / 重建记录、历史计数）归 `CHANGELOG` 与 `docs/`，维护者备忘与调试过程按上条反例进内部版。确需交代沿革时，根 README 只允许保留**一句指向**（链接 `CHANGELOG` 或对应 `docs/` 文档），不得展开叙述。
- **边界声明**：上述判据只约束**两份 README 之间**的分工；全仓文档放哪个目录（`docs/` 入库 vs `local/` 不入库）由 §13.1 规定，两者不互相替代。
- 内部版位置统一 `local/README.internal.md`（§13.1 `local/` 容器）；历史形态 `docs/README.internal.md` 与大写 `DOCS/` 变体均为旧位（`DOCS/` 历史 2026-10-13 已迁移 GalgameShell / Github-Repo-Scan；`docs/` 前缀 2026-10-19 起统一迁 `local/`）。
- 内部版不入库；已误入库的按 §7.1 恢复流程处理。
- 根 README 中的仓库链接与远程 URL 必须与实际仓库名大小写一致（例：Github-Repo-Scan 不得写 `github-repo-scan`）。
- **私有仓例外（2026-10-19 新增）**：私有仓不强制双版本分流，`local/README.internal.md` **应当入库**（与 §7.1 私有仓例外同理——尽可能上传作备份）；分流判据在私有仓仅作编写建议，不作入库闸。
- **`backup` 与 `archived` 仓的重构豁免（2026-10-22 新增）**：这两类仓不要求把 `local/README.internal.md` 入库，也不对既有 README 做双版本拆分；新建内容仍按判据书写。
- **对外版装修要求不追溯（2026-10-23）**：`backup` 与 `archived` 仓的既有 README 不强制补齐双语 / 图片 / badges；新增内容仍须真实、无死链。

### 8.1 README 展示图真实性规范（2026-10-26 新增；2026-10-26 / 10-27 三轮扩充；2026-10-27 按主题分四组，条款正文未改）

**适用范围**：公开仓根 `README.md` 的展示图；私有仓、`backup` 与 `archived` 仓按 §8 的豁免 / 不追溯条款执行。

#### 8.1.1 图源分级与数量

- **图源分级**：
  - A 类（优先）：项目真实运行截图（本机、云电脑、真机、模拟器均可，须为实际运行界面）；
  - B 类（可用）：真实设备照片 / 真实页面截图 / 依据真实源码绘制的架构、链路、流程图；
  - C 类（禁止）：AI 生成或手绘的假 UI、设计稿、代码编辑器示意、“看起来像界面”的拼图、标注 mock / 示意 / 非真实运行的图。
- **禁止 Demo 截图**：部署体验站、仿真站、在线 Demo、Pages 演示页的截图不得作为项目展示图；依赖真实后端 / GPU 才能工作的站点截图同样禁止。
- **数量目标**：有 UI 或可视产物的仓目标 3–6 张，至少 1 张真实运行截图；纯治理 / 无 UI 仓可用真实架构图替代，并在 README 说明。单 HTML 项目可截同一页面的不同状态。
- **单 HTML 例外**：`index.html` / `docs/index.html` / `dashboard.html` 即项目本体时，其 Pages 页面截图属 A 类真实页面，可保留；其余体验 / 演示 / 文档 Pages 站点不得作为截图来源并应关闭站点。

#### 8.1.2 真实性红线

- **禁止注入伪造状态**：不得用注入 CSS / JS、替换纹理或图片、隐藏或改动控件、篡改 DOM 等方式，制造应用在真实使用中不存在的界面状态。反例：WebGL 起不来时注入背面帧 + `rotateY` 伪造 3D 旋转预览；为规避控件重叠用 JS 隐藏角度指示器。环境确实缺能力时，只能改用真实可达的状态，或在 PR 说明缺失并停住。
- **真实进程要求**：交互式 / 游戏 / 带进度或统计的项目，截图必须来自真实用户路径（逐关作答、真实点击、真实提交）；不得用存档键、调试接口、`localStorage` 或脚本直接跳到结果页，否则画面里的进度、评分、统计会失真。反例：跳过前 5 个时代后，档案页「时代适配度」显示 5 个 0%、1 个 100%。
- **图注与画面一致**：新增 / 替换展示图的中英图注只能描述画面中真实可见的内容与状态，不得沿用旧图注或夸大能力。反例：把高级参数抽屉截图标注为「同一 Prompt 的原图与对比图并排比对」。
- **空态画面要求**：允许空列表 / 空历史 / 未生成状态，但空态必须包含可读说明与界面骨架（表头、筛选、引导文案或操作按钮）；禁止整屏纯白 / 纯黑、只剩一行「暂无数据」或占满整屏的空白面板。README 图片来源审计 workflow 会对近空白图（边缘能量与标准差过低）输出 `NEAR_BLANK` 告警，不阻断，供验收时优先复核。
- **能力受限画面的处置优先级**：当目标界面在当前构建 / 运行环境下无法真实呈现（依赖桌面 IPC、原生文件读取、GPU 或缺失的显示服务）时，按「删除该图与图注 → 收窄图注只描述真实可见内容 → 换用能真实渲染的构建环境重截」的顺序处置，禁止为凑齐配图数量而伪造画面。前两项在同一 PR 内改完；第三项须先确认新环境真能渲染，否则回退到删除。反例：Web 构建的角色选择页只调用同步 `getAllCharacters()`，社区角色包依赖 Tauri 文件读取，浏览器里恒为单卡——正解是删图并在注记说明该页仅在桌面 Tauri 构建可用，而不是塞假数据或裁成小图蒙混。

#### 8.1.3 取证与来源可追溯

- **取证要求**：截图须写明启动方式、端口、是否加载模型 / 权重；模型仓可只启动 UI、不加载权重，空引擎 / 空历史 / 空列表状态照实呈现；不得触发推理后把结果图冒充 UI 截图。
- **禁止复用仓内截图归档**：README 展示图必须在本次 PR / 本轮任务中新拍，不得从仓内已跟踪的 `screenshots/`、`docs/screenshots/`、`captures/` 等截图归档复制；验收以 Git blob SHA 比对，README 图与截图归档不得同源。
- **来源清单**：PR 必须附截图来源清单：云会话 chat id、云 OS / hostname、启动命令、端口、GPU / 模型加载状态、截图工具；无法提供即视为未证。
- **暂存目录不入库**：截图暂存目录默认 `.gitignore`（`screenshots/`、`docs/screenshots/`、`captures/`、`shots/`、`test-results/` 等）；README 展示图统一放 `docs/assets/readme-*`，已跟踪的归档需 `git rm -r --cached` 取消跟踪（保留本地文件）。
- **页面来源核验**：截图不得出现能识别出维护者本机设备的元素（本机桌面 / 任务栏 / 用户名 / 本地盘符 / 本机专属硬件信息）；云电脑截图应使用云桌面全屏或应用窗口。

#### 8.1.4 托管、画面与验收

- **画面质量**：不得使用带大面积纯黑 / 纯灰遮挡、半加载、引导弹窗未完成、裁切错位的截图；有首次引导 / 法律同意流程的，先完成引导再截各工作台完整界面。
- **图片托管**：优先仓内相对路径；GitHub 渲染需要稳定外链时统一用 `https://gcore.jsdelivr.net/gh/<owner>/<repo>@main/<path>`（`raw.githubusercontent.com` 在部分网络不可达），禁止本地绝对路径与临时图床。
- **禁止同名覆盖**：替换展示图必须使用新文件名（`<原名>-YYYYMMDD.<ext>`），不得原地覆盖同名文件。jsDelivr gcore 边缘缓存 `s-maxage=43200`、浏览器 `max-age=604800`，同名覆盖会让读者长期看到旧图，`purge.jsdelivr.net` 只清 CF / Fastly，清不到 gcore；换新文件名是唯一可靠做法，旧文件在同一 PR 删除或由 `git mv` 记录重命名。
- **合并后 CDN 复核**：合并后实拉一次 `https://gcore.jsdelivr.net/gh/<owner>/<repo>@main/<path>`，把返回内容的 Git blob SHA 与仓库内 blob 比对；不一致即命中旧缓存，按「禁止同名覆盖」换新文件名后重发，不得以「已合并」视为完成。
- **复核**：按 §18 README 专项复核链接、图片、badge；新增 / 替换展示图须在 PR 说明图源与真实性，验收方逐张放大检查设备来源、引导完成度与画面完整性。

### 8.2 账号主页 / profile 仓的简历式精简模板（2026-11-12 新增）

**适用范围**：`delivery=content` 且与账号同名的 profile 仓（现网仅 `ReSerendipity`）；其余 `content` 仓仍按 §8 正文执行，§15 分档矩阵不变。

**立规理由**：§8 的「对外版最低要求」是为**有安装 / 使用入口的工程仓**设计的。profile 仓没有可安装、可运行的产物，其唯一任务是让访客在**一屏内**判断「作者是谁、做什么、有哪些代表作品、去哪里看全部项目」。按 §8「陌生用户读了能否行动」的判据，此处可行动项只有「进入某个项目仓库 / 联系作者」。把双语逐段镜像、3–6 张展示图、快速开始 / 系统要求 / FAQ 与手工维护的全量项目表套用到主页上，只会让篇幅膨胀而信息密度下降——读者直接跳过，与对外展示目的相反。实测：改版前 260 行 / 24 KB，改版后 42 行 / 3.1 KB。

**豁免项**（相对 §8 正文与 §8.1，仅对上述 profile 仓生效）：

| 豁免项 | 原条款 | 替代做法 |
|---|---|---|
| 展示图（含 3–6 张目标与至少 1 张下限） | §8 最低要求、§8.1.1 | 不放展示图；仓内既有图片资产保留但不在 README 展示 |
| 完整中英双语镜像 | §8 最低要求 | 一行 English summary |
| badges 与 Topics | §8 最低要求 | 不强制；治理引用行仍必须保留（`governance/README.md`「引用方式」） |
| 快速开始 / 系统要求 / 使用示例 / FAQ / 贡献 / 安全 / 支持 / 许可证 等软件项目章节 | §8 分流判据的工程仓形态 | 压缩为「协作方式」三行 |
| 全部公开项目表 | 本仓历史 CI 契约 | 完整索引交给 GitHub 账号 `?tab=repositories`（平台原生、自动更新），或 `docs/` 附录 |

**新的最低要求**（替代被豁免项；豁免 ≠ 无要求）：

1. **一屏可读**：≤ 80 行且 ≤ 8 KB；单页，不折叠、不做分段镜像。
2. **必含四块信息**：① 一句话身份定位；② 专注领域 / 技术栈；③ 代表项目（**恰好 2 个**：账号当前 pinned、star 最高的两个仓库，一行一个、链接真实，并在表前一句话点明选取依据）；④ 协作与完整索引入口。其余项目一律交给平台索引，不得在主页铺开清单。
3. **一行英文摘要**（不逐段镜像）与**一行治理引用行**（不复制政策正文）。
4. **链接与状态真实**：项目名、仓库 slug、许可表述与死链按 §18 README 专项复核，判红。
5. **双版本分工不变**：`local/README.internal.md` 对内且不入库；§8 的更新顺序、历史沿革不进对外版等条款继续适用。

**门禁**：profile 仓的 CI 须校验上述 1–4（现网为 `ReSerendipity/.github/scripts/check_readme.py` 与 `check_public_index.py`）。**不得为了让 CI 通过而删除或绕过断言**；模板变更时同步修改断言与该仓 `AGENTS.md` 的契约描述。完整公开项目清单不再由 README 维护，链接有效性由 CI 校验，避免人工清单随仓库增删反复判红。代表项目固定为 2 个且与账号 pinned 集合一致：`check_readme.py` 校验数量与表格结构，`check_public_index.py` 通过 GraphQL 读取 pinned 集合做一致性校验（**软校验**：pinned 集合取不到时跳过该项并打印 notice，不判红，避免 API 抖动造成假失败）。

**登记**：`GOVERNANCE-EXCLUSIONS.md` §九；适用仓增删须同步本节与该表。

## 9. 本地产物与依赖不进库（2026-10-13 新增）

- 本地 agent 工作目录一律 ignore：`.qoder/`、`.workbuddy/`、`.workbuddy-ai/`、`.trae/`、`.zcode/` 等。
- `node_modules/` 等依赖目录默认不入库；**例外**：私有仓可显式声明「全量备份」策略将依赖纳入版本管理（如 `Image-Scrapers`，其 `.gitignore` 注释中的策略记录为权威依据）。
- 注意：`.gitignore` 规则对**已跟踪**文件无效——事后添加 ignore 规则不会取消跟踪；真实排除须 `git rm -r --cached`，但若该跟踪本身是仓级既定策略，应保持跟踪。
- 运行时日志与扫描快照（`*.log`、`server.log`、`scan_run*.txt` 等）不入库，已有约定以各仓 ADR 为准。

---

## 10. 发布 / 分发统一规范（Release / Package / Deployment，2026-10-18 新增）

本节把此前散在各处的发布口径收敛为**一条标准**，同时覆盖 **release（发布）、package（打包）、deployment（部署）** 三类：源头是 Image-DuoModel / SeedVR2-Lite / TTS-MultiModel 的三份 `docs/release-governance.md`、DraftPeek `docs/VERSIONING.md`，以及各仓的 `release.yml` / `docker-publish.yml` / `pages-deploy.yml`。

> **范围声明（2026-10-19 更新）**：**已完成对账号内现存仓库的下发**——共 **29 个仓**在默认分支上持有本地化 `docs/release-governance.md`，全部位于 `main`（`ComfyUI-BatchPromptLoader` 于 2026-10-19 由 `master` 迁移，`master` 分支已删），且均含「远端优先」标记。逐仓差异见 `_archive/execution-records/2026-10/release-convergence-2026-10-18.md`，剩余欠账见 §10.6。
>
> 2026-10-18 补：其中 **6 个仓**（`ComfyUI-BatchPromptLoader` / `Multi-Tracker` / `Bilibili-Follow-Manager` / `Hugging-Face` / `Unfading-Wall` / `Unity`）已由用户点名**豁免 §10**——其已落地的文档与流水线**保留不动**，仅不再纳入 §10 的要求与审计范围（详见下方排除清单）。
>
> **历史留痕（2026-10-19 至 2026-10-21）**：以下「29 项整部规范不适用」白名单已于 2026-10-22 被 ADR-0006 废止，不再作为执行依据；现行口径见 §15.3 与 `GOVERNANCE-EXCLUSIONS.md` §零。
>
> **2026-10-19 豁免升级（用户裁决）**：下方排除清单由「不适用 §10」升级为「不适用整个 REPOSITORY_GUIDELINES.md（§1-§14）」——不再要求、不再审计本规范任何章节（含 §1 命名、§2 保护、§4 台账、§7/§8、§10、§12 结构、§13 路径、§14 硬编码）；同日**第二轮点名**再增 6 仓，2026-10-20 **第三轮点名 +1、备份仓补录 +1**，2026-10-21 **第四轮点名 +4**，清单共 **29 项**。台账/命名维度的执行载体见 §4 的 2026-10-19 变更记录与脚本 `EXCLUDED_FROM_REGISTRY`（25 项）。已交付产物（发布文档、CHANGELOG、流水线、AGENTS.md 上传）**一律保留**。
>
> 下发方式：**按 §17.2 推送**（作者账号可直推；非作者逐仓开分支 + PR + 合并）；文档一律以本仓 `governance/templates/RELEASE_GOVERNANCE_TEMPLATE.md` 为结构、以本节为公共条款，只填本仓特有项，不得改写公共条款。
>
> **排除清单（2026-10-19 豁免升级：整部规范（§1–§14）不适用，共 29 项，逐条留痕）**：
>
> - **密钥 / 资产备份仓（7 个，按 §3 属备份仓、无发布链）**：`DraftPeek-KeyBackup`、`Image-DuoModel-KeyBackup`（2026-10-19 前名 `Image-MultiModel-KeyBackup`，随父仓改名跟进）、`SeedVR2-Lite-KeyBackup`、`TTS-MultiModel-KeyBackup`、`Android-IconAutoArrange-KeyBackup`（2026-10-18 补录，此前误记为"4 个"）、`Android-IconAutoArrange-Assets-Backup`（内含加密签名密钥的口令台账与 PoC APK）、`SpiritPal-KeyBackup`（2026-10-20 补录）。**此类仓按性质即须豁免，不需逐仓审批（2026-10-20 用户裁决）。**
> - **网站仓（4 个）**：`Website-Genshin-Impact`、`Website-Honkai-Star-Rail`、`Website-Wuthering-Waves`、`Website-Zenless-Zone-Zero`。
> - **非 §4 台账副本（1 个）**：`rewq`。
> - **用户点名豁免（6 个，2026-10-18）**：`ComfyUI-BatchPromptLoader`、`Multi-Tracker`、`Bilibili-Follow-Manager`、`Hugging-Face`、`Unfading-Wall`、`Unity`。
> - **用户点名豁免（第二轮，6 个，2026-10-19）**：`Mooncake-Deconstruction`、`Offer-Landing-Kit`、`Android-IconAutoArrange`、`Free-Model-Probe`、`ChatGPT-Timezone-Fix`、`RTX-VSR-Lite`。
> - **用户点名豁免（第三轮，1 个，2026-10-20）**：`Code-Time-Machine-1024`（TRAE 1024Builder 作品秀/展示站，2026-10-20 建仓；无 `.github/`、无发布链、无版本位，与 `Offer-Landing-Kit` 同类展示型仓）。其分段 `1024` 以数字开头，不符合 §1 Train Case，**因整体豁免故不作命名整改**；若将来撤销豁免，须先按 §1 改名并补登 §4 台账。
> - **用户点名豁免（第四轮，4 个，2026-10-21）**：`p0-murder-mystery`、`Health-Info-Card`、`Lineart-Painter`、`Card-Studio`。（均为公开仓；语义：不适用整部规范，产物保留。）
>   **语义边界（重要）**：豁免表示**整部规范（§1–§14）不再要求、不再审计**（不只 §10）；这些仓此前已落地的 `docs/release-governance.md`、根级 `CHANGELOG.md` 与发布链改动**一律保留、不删除、不回滚**。若将来要撤销这些产物，属单独决定。账号级安全与法律义务（密钥泄露、许可证侵权、平台规则）不因本豁免而免除。
>
> 维护规则：本清单与 §4 台账表、`check-repo-registry.sh` 的 `EXCLUDED_FROM_REGISTRY`、`check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD`、以及本仓根 `GOVERNANCE-EXCLUSIONS.md` **五处同步修改**。

> **2026-10-22 起本节的适用范围由 §15 派生**：只有 `delivery=release` 的仓取 §10 全量检查；
> `library` 只取版本号与 CHANGELOG 子集；`service` 只取部署/回滚子集；`tool` / `content` / `backup`
> 不适用本节。具体检查项再按 `distribution` 取值细分（`github-release` / `ghcr` / `pages` /
> `direct-ssh` / `none`）。**下面 2026-10-18/19 的名单与四轮豁免段落转为历史记录**，
> 不再作为现行范围口径；历史原文保留于本文件与 `GOVERNANCE-EXCLUSIONS.md`。

### 10.1 三条根原则

1. **远端优先**：发布链的构建、打包、签名、扫描、上传、推送**一律在 GitHub Actions 远端完成**；本地只保留三件轻量动作——改版本位、落 CHANGELOG、`git tag` + `git push`。**本地不执行打包 / 签名 / 镜像构建 / 发布上传**：既减少本机压力，也让产物可复现（runner 固定、依赖锁定）。
2. **tag 驱动**：`push: tags: v*` 触发发布链；禁止在本地产出交付物后手工上传充当发布。
3. **产物必须可校验（2026-10-18 修订）**：Release 资产须附 `SHA256SUMS.txt`；**防伪造**改由桌面壳的 **Tauri ed25519 签名**承担（`*.sig` / `*.sig.ed25519`，已在 SpiritPal / Image-DuoModel 实际产出）。**GPG 分离签名已裁决撤掉**——理由与善后见 `_archive/execution-records/2026-10/release-convergence-2026-10-18.md`。

### 10.2 release（发布）

- 版本号遵循 **SemVer** `MAJOR.MINOR.PATCH`，预发布用 `-alpha.N` / `-beta.N` / `-rc.N`。
- CHANGELOG 遵循 **Keep a Changelog**：每次合并 `main` 在 `[Unreleased]` 追加，`feat→Added`、`fix→Fixed`、`refactor→Changed`；发版时 `[Unreleased]` → `[VERSION] - YYYY-MM-DD`。
- **版本位须多点一致，漂一处即判红**。可参照的实现：TTS-MultiModel `tests/test_version_consistency.py::test_all_version_sites_agree` 逐条比对仓内跟踪的版本位；Image-DuoModel 已恢复 release-please 自动（`version.txt` 自动改写、`config.yaml` 顶层 `version` 由人补齐），另需 `CHANGELOG.md` 跟随。
- 发布链固定为：本地 `git tag v<X.Y.Z>` → `git push origin v<X.Y.Z>` → **远端**建 draft Release 并挂资产 → 人工审核后 `published`（DraftPeek 口径）。
- **回滚**以 `git revert` 为主（保历史、可再 forward）。**重指向或删除 tag、移动任何远端 ref 属破坏性远端动作，须仓库所有者单独授权**——`release.yml` 由 `push: tags` 触发，移动已发布 tag 会当场重跑发布链，DraftPeek 历史上因此产出过混年代 Release 资产。

### 10.3 package（打包 / 可分发产物）

- **Python**：以 `pyproject.toml` 为唯一声明源；依赖改动同步 `requirements.txt` / `requirements-lock.txt`；wheel / sdist 由远端构建。
- **容器镜像**：统一推 **ghcr.io**，`permissions: packages: write`，用 `GITHUB_TOKEN` 登录；tag 取**不可变标签**——semver（`{{version}}` / `{{major}}.{{minor}}`）+ 每次构建的 `sha`。
  - **不以 floating `latest` 作为发布基线**（SeedVR2 口径，其评估报告把 latest 列为反模式 #3）。**2026-10-18 收敛后账号内已无仓启用 floating `latest`**：TTS 的 `type=raw,value=latest,enable={{is_default_branch}}` 行已删除；GHCR 上的历史 `:latest` tag 仍在，但不再更新、不作任何下游引用的版本依据。
  - **镜像引用必须全小写**：`${{ github.repository }}` 展开带大写，而 OCI 引用规范只允许小写，Trivy 在解析阶段会直接 FATAL「could not parse reference」。TTS 与 SeedVR2 都踩过这个坑。
  - 镜像内不含模型权重（`.dockerignore` 排除 `model/`），运行时挂载。
- **桌面分发**（Tauri / NSIS / APK）：签名密钥**不入库**，按 §3 走私有 `<项目名>-KeyBackup`；构建与签名在远端完成，密钥经 Actions Secrets 注入。**防伪造仅由 Tauri 的 ed25519 更新器签名承担**（`*.sig` / `*.sig.ed25519`）；`SHA256SUMS.txt` 只用于防传输损坏；**GPG 分离签名已撤掉**（见 §10.6）。
- **npm**：`dsh-superagent` 以 npm 分发（`distribution=[npm]`，2026-11-08 登记，`@reserendipity/dsh-superagent`）；`Image-Scrapers` 的 `node_modules` 入库属 §9 已登记的私有仓例外（2026-10-18 时点口径）。

### 10.4 deployment（部署）

**判据（一句话分界）**：问「这条部署动作的**执行位置**是远端，还是使用者本机」——
- **远端可完成** → 一律远端执行，见下面「远端侧」清单；
- **只有本机才能完成** → 落在**本地运行边界**内，不在本节管辖，标准既不要求也不禁止远端化。

**远端侧（能远端的一律远端）**：GitHub Pages；镜像推送后的滚动更新；需集群 / 远程主机凭据的 K8s 或服务器部署（凭据存 GitHub Secrets，不落本地）。此类部署**默认即执行**，不需要额外授权。

**本地运行边界（明确列举，边界内不做远端化改造）**：
- 本机运行的自部署服务（本地 Web 服务、本地 API 端点）；
- 桌面应用（Tauri / NSIS / APK）的**安装与运行**——注意其**构建与打包**仍按 §10.3 在远端完成，二者是两件事；
- 本机 GPU 推理进程、本地引擎进程（如本机 ComfyUI）；
- 在本机用 `docker-compose.yml` 拉起容器——**镜像由远端 ghcr 构建提供，容器运行在本机**。

边界内的事项是**运行态而非构建态**，因此**不构成本机算力负担**，无需为"减负"做任何改造。

**执行授权规则（2026-10-18 追加）**：
- 能远端完成的部署动作 → **默认执行**（远端），无需另行确认；
- 不能远端完成、且使用者**未明确提出**的部署动作 → **一律不做**：不主动在本机执行、不主动做远端化改造、不要求使用者配合改动本地环境。

**部署前扫描与供应链元数据（2026-10-18 收敛）**：
- 部署前扫描：镜像发布前须经 **Trivy**（`CRITICAL,HIGH`、`ignore-unfixed`），**默认阻断**；豁免须在 `.trivyignore.yaml` 逐条登记理由与 expiration。**2026-10-18 收敛结果**：TTS 与 SeedVR2 的 `docker-publish.yml` 均为阻断（`exit-code: '1'`）；SeedVR2 转阻断前实测该镜像在门禁口径下**零发现**（日志中无 CVE 行、无 `Total:` 行），故不需要任何存量豁免条目。**2026-10-18 批 4 收敛**：MiniMax-H3-Lite 的 `docker-scan.yml` 亦已转阻断（PR #98），账号内镜像扫描已统一为阻断口径。
- SBOM / provenance：**推荐开启**。SeedVR2-Turbo 与 MiniMax-H3-Lite 用 buildx 内联字段（`provenance: true` + `sbom: true`）；TTS 因发布链是「build（`push: false`）→ Trivy 扫 → 手动 `docker push`」，buildx 内联 attestation 不可用，已改用 `actions/attest-sbom` + `attest-build-provenance` 绑定**已推送 digest**（机制等价替代，实证见 `_archive/execution-records/2026-10/release-convergence-2026-10-18.md`）。

### 10.5 发布验证产物

发布后须留可复核记录，落 `docs/execution/RELEASE_VERIFICATION.md`。该路径是 §七 7.1 家族基线白名单的发布类放行项（`self-purify.yml` 同步放行）；其余 `docs/execution/**` 仍按 §7 不入库。

### 10.6 收敛结果与剩余欠账（2026-10-18 实测更新）

> 2026-10-18 的收敛实证（29 仓发布规范落地、GPG 删除、draft 化、SBOM / provenance 等逐项证据）与非欠账说明已归档：`_archive/execution-records/2026-10/release-convergence-2026-10-18.md`。

**剩余欠账（§10.7 的核验脚本定位为审计 + 进度对账，不是每 PR 门禁，故下面各项不阻断合并）**

| 项 | 实测现状 | 待办 |
|---|---|---|
| 私有仓 Actions 账单/额度 | Prompt-Library / Image-Scrapers / Nekogal-DL 的作业因账号级账单注解无法启动（annotation 原文已取证） | **账号级问题、非仓库代码问题**；由账号所有者处理 Billing 后自动恢复（用户已指示本轮跳过） |

### 10.7 本节的执行件

| 执行件 | 用途 |
|---|---|
| `governance/templates/RELEASE_GOVERNANCE_TEMPLATE.md`（2026-10-30 自仓根迁入） | 各仓发布文档的**统一模板** + 差异点采集清单；收敛时复制为各仓 `docs/release-governance.md`，只填本仓特有项 |
| `.github/scripts/check-release-standard.sh` | **收敛核验**（审计 + 进度对账，只读、无网络）；**非**每 PR 必需门禁——收敛完成前必然大面积 FAIL，挂上去只会常红；2026-10-19 起已挂入本仓 `ci.yml` 的 `schedule` 周检（`release-standard-audit` 作业，批量浅克隆后跑 `--repos-dir`），排除清单在脚本内 `EXCLUDED_FROM_RELEASE_STANDARD` 声明，与本节范围声明同源；**2026-10-30 定稿：`schedule` 周检保留，并新增 `workflow_dispatch` 手动派发（远程优先、本地最少化）** |

---

## 11. 许可证规范（License，2026-10-19 新增）

- **新创建的公开仓库**：默认 **Apache License 2.0**（SPDX: `Apache-2.0`）——建仓时随初始提交在根目录落**官方全文** `LICENSE` 文件（不用自创变体、不用改写版），版权行格式 `Copyright (c) 2026 Doro (ReSerendipity)`。
- **特殊仓豁免**：`.github`（治理规范仓）与 `ReSerendipity`（profile 仓）等"内容即文档/身份"的仓库**不需要许可证**。
- **存量仓不追溯**：本条生效（2026-10-19）前创建的仓库不强制补 LICENSE，是否补属各仓单独决定。
- **私有仓**：不需要许可证（无对外分发语义）。
- 已持有其他许可证的仓**保持原状**，不强制迁移；更换许可证属单独决定（注意 Apache-2.0 与 GPLv2 的单向兼容等约束）。

---

## 12. 项目结构规范（Repository Layout，2026-10-19 新增）

> **适用范围**：§4 台账登记仓。**定位**：不强制全仓统一布局——技术栈异构（Rust / JS / Python / Kotlin / Unity / ComfyUI 插件），语言生态的固定布局（ComfyUI 插件、Unity `Assets/`、Kotlin `src/test/`、Rust 工作区）**不迁就本节**；本节只钉死跨仓通用件的位置。
> **实测依据（2026-10-19，23 管辖仓全量普查）**：`docs/` 14/14、`.github/` 13/14、`tests/` 9/14、`scripts/` 7/14；根目录散落文档 93 个 + 散落脚本约 52 个（合计 150 文件 / 20 仓）；仓内引用面 ≈949 处。

### 12.1 位置约定（硬条款）

| 对象 | 位置 | 说明 |
|---|---|---|
| 文档（`.md`，本表"留根例外"除外） | `docs/`（小写；`DOCS/` 禁用） | 延续 §8 并扩展到全部文档；`docs/` 为**纯入库**目录 |
| `README.md` / `CHANGELOG.md` / `LICENSE` | **留根** | §8 / §10.2 / §11 约定 |
| 语言/框架入口与构建配置（`pyproject.toml`、`package.json`、`Cargo.toml`、`Dockerfile`、`Makefile`、`*.csproj`、`manifest.json` 等） | **留根** | 语言惯例优先 |
| 自动化脚本（`.py` / `.ps1` / `.sh` / `.mjs` / `.js`） | `scripts/` | 可按需分子目录 |
| 测试 | `tests/` | 语言惯例优先（内联 `#[cfg(test)]`、`src/test/` 不强迁） |
| 构建产物（`dist/`、`target/`、`build/`、`out/`） | 不入库 | §9 具体化；普查 0 仓违规 |
| 归档 | `_archive/`（下划线前缀） | 前缀即"非活动区"，§10 审计自动豁免 |
| 仅本地内容（内部说明 / agent 上下文 / 实验记录 / 纯历史） | `local/`（根目录） | **§13.1 的唯一 ignore 容器**，整体不入库 |
| 数据文件 | `data/` | 引导级 |
| 仓级 CI | `.github/workflows/` | GitHub 硬要求 |
| 代码归属 | `.github/CODEOWNERS` | 只用这一处；GitHub 也认根与 `docs/`，统一收口避免三处漂移 |
| 编辑器一致性 | `.editorconfig`（根） | 与 `.gitattributes` 的 `eol=lf` 同口径；不得改成 `crlf` |
| 依赖更新 | `.github/dependabot.yml` | GitHub 唯一合法位置 |
| 架构说明 | `ARCHITECTURE.md`（根） | 分档与豁免见 §12.5 |
| Agent skill | `skills/<kebab-case>/SKILL.md` | 每个 skill 一个独立子目录；frontmatter 必填 `name` + `description`；可带 `references/` `scripts/` `assets/`。产品数据、学习素材、采集的外部 skill 文档不在此列（见 §12.5 条款 9） |
| 安全策略 | `SECURITY.md`（根） | 已存在的 `docs/SECURITY.md` 视为合规、不迁；GitHub 也认 `.github/`，新补一律写根 |
| 贡献指南 | `CONTRIBUTING.md`（根） | 公开 `release` / `service` / `policy` 仓必建（§12.5 条款 10） |
| 行为准则 | `CODE_OF_CONDUCT.md`（根） | 公开仓必建；不自行改写核心条款 |

**例外（2026-11-03 新增）**：

- `.github/scripts/` 是 **Actions 专用脚本的合法位置**，不受本表「自动化脚本 → `scripts/`」约束。理由：这些脚本被 `.github/workflows/*` 直接引用，迁到 `scripts/` 会让每个 workflow 的调用路径跨目录；GitHub 自身也把 Actions 资产约定在 `.github/` 下。
- 测试同理：`.github/scripts/tests/` 是该类脚本的测试与夹具，合法。
- **运维验证脚本不是测试**：带副作用（改配置、下载权重、跑真实推理）的手工验证脚本留在 `scripts/`，不进 `tests/`。`tests/` 的语义是「pytest 等框架可自动收集的测试套件」；`test_*.py` / `*_test.py` 一旦进 `tests/` 会被 pytest 收集并执行，副作用会在 CI 里直接报错（2026-11-03 Image-DuoModel CI 实测）。
- 除上述例外外，其他脚本与测试仍按本表进 `scripts/` / `tests/`；`ComfyUI-*` 插件根的 `__init__.py` 与节点文件按语言惯例留根。

### 12.2 存量收敛（方案 A：全量迁移，2026-10-19 裁决）

- **范围**：17 个管辖仓的散落文件迁移（git mv 保留历史）+ 仓内引用同步修链；普查口径 23 仓实测 150 文件 / ≈949 处引用，其中 6 仓随第二轮豁免移出批次，批次实际规模以逐仓清单为准。
- **迁移映射**：根级非入口 `.md` → `docs/`；根级脚本 → `scripts/`；`docs/README.internal.md` → `local/README.internal.md`；`docs/agents/**` → `local/agents/**`（公开仓已跟踪的同步 `git rm --cached`，见 §7）；纯历史类散落文档 → `_archive/`（**增量判据**为不提交，见 §13.1）。
- **执行方式**：豆包 agent 并行（本机有克隆的仓走**本地电脑**模式，无克隆的仓走**云电脑**模式）；agent 只开 PR **不合并**，本机逐仓独立验收后合并。
- **例外注记**：私有仓 CI 因账号账单挂起时，其 PR 照旧开 + admin 合并，标注"CI 不可验证"。
- **验收标准（每 PR）**：①diff 仅含 rename + 引用修链 + `.gitignore`/workflow 路径同步；②修链后仓内 `git grep` 旧路径**零命中**（§13 允许的历史叙事除外，但"照此操作"引用必须更新）；③文档内相对链接渲染有效。
- **完成判据**：普查复跑，根目录散落文档/脚本 = 0，本节欠账清零。

### 12.3 存量收敛结果（2026-10-19，已归档）

> 17 仓结构迁移完成：根目录散落文档 / 脚本清零，4 项合规保留如实记录，本节欠账 2026-10-19 清零。
> 逐仓 PR 表与复跑普查原文见 `_archive/execution-records/2026-10/layout-migration-2026-10-19.md`。

### 12.4 路径与文档分流（原 §13）

- 仓内路径一律 `/` 相对仓根、逐字符一致；禁止机器绝对路径进入可执行文件 / 配置。
- 文档入库三问与 `local/` 容器见 **§13.1**；`local/` 是唯一本地容器，`AGENTS.md` 与 `local/agents/**` 均属本地上下文（§7）。
- 本节是 §13 的归口；§13 保留原编号作为执行细则。

### 12.5 通用工程件覆盖（2026-11-03 新增）

**定位**：把市面仓库普遍具备、且**厂商中立**的四类工程件收编进治理，使任何模型厂商或工具接手时不必重新摸索工程约束。厂商私有入口（`CLAUDE.md`、`GEMINI.md`、`.cursor/rules`、`.clinerules`、`.windsurf/rules`、`.github/copilot-instructions.md`、`.github/instructions/**`、`memory-bank/`）**一律不建**——引入即为每家工具维护一份副本，违反「同一事实只留一处权威来源」。

**适用范围**：非 `archived` 且非 `backup` 的仓库（按 `desired-state.json` 判定）。

| 文件 | 覆盖要求 | 豁免条件 |
|---|---|---|
| `.editorconfig` | **全部适用仓** | 无。已有文件保持原状，不覆盖 |
| `.github/CODEOWNERS` | **全部适用仓** | 无。已有分区清单保持原状，不简化 |
| `.github/dependabot.yml` | **公开仓全部** | **私有仓**可豁免，须在 `GOVERNANCE-EXCLUSIONS.md` §十一 登记 |
| `ARCHITECTURE.md` | `release` / `service` / `policy`，以及**有多个独立组件的 `tool`** | `content` 仓、无独立代码组件的单文件插件与小工具，须登记 |

**条款**：

1. **不覆盖纪律**：四件中任何已存在的文件一律保持原状。补齐只针对缺失项，避免格式化型回归。
   - `.editorconfig` 的既有差异是真实需求（`DraftPeek` 的 Kotlin 段、`VOSR2-Flash` 的 `bat/cmd` CRLF 段），不得用统一模板抹平。
2. **模板为唯一来源**：新增内容一律从 `governance/templates/` 派生；`scaffold-repo.sh` 建新仓时按 `--visibility` 与 `--delivery` 生成对应件。
3. **dependabot 冷却期**：`cooldown.default-days` 不得低于 **7**。语义：新版本发布后先等若干天再生成 PR，避开「上游刚发布即升级」的投毒窗口；安全补丁类更新不受冷却影响。
   - **实测口径（2026-11-03）**：`github-actions` 生态的 `cooldown` **只支持 `default-days`**；写 `semver-major-days` / `semver-minor-days` / `semver-patch-days` 会让 Dependabot 判配置非法（`The property '#/updates/0/cooldown/semver-major-days' is not supported for the package ecosystem 'github-actions'`）。`pip` / `npm` / `cargo` / `gradle` 四种生态支持全部四个字段。
4. **dependabot 豁免须显式声明**：私有仓不开 dependabot 属**放弃自动依赖发现**的安全取舍，不是「不需要」。豁免登记必须写明风险与解除条件（升级 Pro 使 `allow_auto_merge` 可用，或以人工季度 `pip-audit` / `npm audit` 替代）。
5. **`ARCHITECTURE.md` 质量要求**：六节齐全（定位 / 组件与依赖方向 / 数据流 / 外部依赖 / 边界与非目标 / 变更影响面），每节必须引用本仓真实目录，不得套用模板空话。`README.md` 已有架构图或 SVG 的仓直接文字化复用，不重画。
6. **审计载体**：`audit-drift.py` 的 `check_repo` 按本节分档判定文件存在性；私有仓对 Actions 默认令牌不可见时记 `unverified`，不记 `drift`。
7. **`GOVERNANCE.md` 不建**：GitHub 社区健康文件标准列表不含该项；治理说明继续由 `governance/README.md` 承担，避免双写。
8. **`docs/adr/` 不迁移**：市面 `docs/adr/` 承载项目架构决策；本账号 ADR（`governance/decisions/`）是治理规则变更记录，属治理正文的一部分，迁出会把规则与依据拆到两处。
9. **`skills/` 边界与单一副本（2026-11-03 新增）**：
   - **只放 agent 运维 skill**：位置 `skills/<kebab-case>/SKILL.md`，frontmatter 必填 `name` 与触发导向的 `description`，复杂 skill 可带 `references/` `scripts/` `assets/`。
   - **不算 skill、留各自目录**：产品数据里的提示词资产（如 `workflows/blueprints/skills/`）、学习素材（如 `overlay/skills-learning/`）、采集的外部 skill 文档（如 `Prompt-Library/docs/规范文档/MS技能-*`）、工具自带的 skill（如 `tools/xbrowser/`）。这些混进 `skills/` 会把产品内容与运维 skill 混为一谈。
   - **同一 skill 只留一份归档副本**：本账号归档仓为 `Agent-Knowledge/skills/`；其他仓需要引用时写一行指针，不复制正文。2026-11-03 已把散落在 6 个仓的 `docs/SKILL.md`（`bilibili-repo-harvest`）收敛到该归档仓。
   - **`.qoder/` 等工具本地目录不入库**：若历史误跟踪，迁移到 `skills/<name>/` 后从版本库删除，`.gitignore` 保留排除规则。
   - **双语不强制**：需要时用 `SKILL.zh_CN.md` 平级配对，并在 `skills/README.md` 索引登记。
   - **有 `skills/` 的仓必须有 `skills/README.md` 索引**：列当前 skill 与一句话用途，新增 skill 时同步。
10. **社区健康文件分档（2026-11-03 新增）**：
    | 文件 | 范围 | 豁免 / 位置说明 |
    |---|---|---|
    | `SECURITY.md` | **全部公开仓** | 无豁免。已存在 `docs/SECURITY.md` 或 `.github/SECURITY.md` 视为合规，不迁 |
    | `CODE_OF_CONDUCT.md` | **全部公开仓** | 无豁免 |
    | `CONTRIBUTING.md` | **公开 `release` / `service` / `policy`** | 公开 `tool` / `content` 不强制（无外部贡献流） |
    | `LICENSE` | 公开仓 | §11 已登记 `.github` 与身份仓豁免 |
    | `CHANGELOG.md` | `release` | §10.2 |
    | `SUPPORT.md` | 不强制 | 个人账号无支持渠道，写了也是空壳 |
    | `.github/ISSUE_TEMPLATE` / `PULL_REQUEST_TEMPLATE.md` | 不强制 | 公开仓已覆盖过半；硬补会向 tool 仓塞模板噪音 |

**纪律**：三份模板只写真实通道与承诺（DCO、测试命令、报告入口），不复制别人的正文；`SECURITY.md` 中的漏洞报告入口必须指向本仓 `security/advisories/new`。

**同一文件不得双份**：一份文件只能落在一个位置，不得同时在根与 `.github/` 各放一份。唯一例外是「入口页 + 详情页」分工——根文件只写一句指向，并显式声明完整版所在路径（先例：`Image-DuoModel` 的根 `SECURITY.md` 指向 `.github/SECURITY.md`）。

## 13. 路径规范（§12.4 执行细则，2026-10-19 新增）

> **适用范围**：§4 台账登记仓。**痛点**：本机 Windows + 远端 Linux runner 双环境长期共存；Windows 大小写不敏感会掩盖路径漂移，Linux 会炸。

- 引用**仓库内路径**（文档与代码）：一律 `/` 分隔、相对仓根、与文件系统**逐字符一致**（含大小写）。
- **禁止机器特定绝对路径进入可执行文件与配置**（`C:\Users\...`、`/home/<user>/...`）——用环境变量 / CLI 参数 / 相对路径 + 配置承载。
- **文档叙事中的本机路径允许**（case-study / SOP / 审计报告属历史事实记录）；"照此操作"的步骤不得依赖机器特定路径。
- 跨平台写法：PowerShell 用 `Join-Path`/`Split-Path`（不手工拼 `\`）；bash 用 POSIX；Python 用 `pathlib`；workflow 内按 Linux runner 书写。
- 配置文件中的路径基准 = 相对仓根，除非文件自己声明基准。

### 13.1 文档入库分流（`local/` 容器，2026-10-19 定稿）

**判据（三问决策树，新建任何文档时按序问）**：

```
Q1 内容含敏感或本机环境细节？（密钥/token/内网地址/C:\Users\Doro/服务器信息）
   ├─ 是 → 仅本地（不入库）
Q2 陌生协作者 clone 后能否凭它行动？（能跑 / 能复现 / 能参与 / 能懂架构）
   ├─ 能 → 入库 docs/
Q3 都不是（纯历史：审计快照 / 一次性评估 / 执行对照 / 实验记录）
   → 仅本地（增量不提交；确有长期档案价值的走 _archive/ 入库）
```

- **公开 / 私有上传策略（2026-10-23 明确）**：公开仓遵循「非必要不上传」——只有陌生协作者能据此行动的文档才进 `docs/`，其余留在 `local/`；私有仓相反，**尽可能把可备份的 Markdown 上传入库**（密钥、token、口令除外；`AGENTS.md` 按 §7.1 始终只留本地），作为远程备份。

**物理载体（`.gitignore` 模板，每仓统一；2026-11-12 由 ADR-0019 改为四段式）**：

```gitignore
/local/*                    # 仅本地容器：内部说明、agent 上下文、实验记录、纯历史（§13.1）
!/local/agents/             # 放行 agents 这一子目录本身
/local/agents/*             # 其内容默认仍仅本地
!/local/agents/GOTCHAS.md   # 自进化台账入库（ADR-0019）
!/local/agents/REVISION_LOG.md
AGENTS.md                   # §7 家族（无斜线模式，匹配任意深度）
```

- `local/` 是**唯一**的仅本地容器；`docs/` 由此保持**纯入库**语义（治理文档与对外文档不受任何 ignore 影响）。
- **例外只有台账**：`GOTCHAS.md` 与 `REVISION_LOG.md` 入库（ADR-0019），其余 `local/**` 一律不入库，含 `.ledger-baseline.json`（机器本地态）。
- **写法铁律**：git 无法在父目录被排除时重新包含其子文件。必须先 `/local/*`（排除内容）再逐级反包含；在 `/local/` 之后叠 `!local/agents/GOTCHAS.md` **不生效**（`git check-ignore` 仍命中 `/local/`，`git add` 被拒）。存量形态等价改写：无前导斜杠的 `local/` 同法处理；已是 `/local/*` 的只补后三段；`docs/agents/` 形态写 `docs/agents/*` + 两条反包含。
- 迁移映射：`docs/README.internal.md` → `local/README.internal.md`（§8）；`docs/agents/**` → `local/agents/**`（§7）；`docs/local/` 概念废除（未实施即由 `local/` 取代）。
- **边界案例**：双语配对（`X.md` + `X.zh_CN.md`）跟随主文档判定；生成类文档（API docs / coverage 报告）属构建产物不入库（§9）；已在 `docs/` 下的存量历史文档**不迁移、保留原位**，新增的不提交。

## 14. 硬编码规范（Hardcoding，2026-10-19 新增）

> **适用范围**：§4 台账登记仓。**分层口径**对齐 §10 核验脚本的 FAIL/WARN 精神。

**禁止入库（FAIL 级）**：

1. 敏感值：密钥 / token / 口令 / 连接串——延续 §3 与 §10.3/§10.4 的 Secrets 口径（收拢，不新增语义）。
2. 机器特定值：本机绝对路径、本机用户名（`Doro`）、内网 IP / 主机名——出现在可执行文件与配置中即违规。

**应避免（WARN 级）**：

3. owner / 仓库名字面量：**集中在文件顶部 `env:` 声明一次**（范式：规范仓 `ci.yml` 的 `REGISTRY_OWNER`）。存量 workflow 字面量随各仓下次改 workflow 时顺手收敛，不专项迁移。
4. 魔数：提取为具名常量；阈值类必须注释来源（§7 的"300 行上限带实测分布出处"为正面示范）。
5. 版本号字面量不得出现第三处：以 §10.2 唯一权威版本位为准。

**允许**：公开文档 URL、第三方公开端点、文档叙事中的历史路径 / 用户名（与 §13「文档叙事中的本机路径允许」同口径）。

**载体**：本节与 §12/§13 先纯条款落地；账号级审计脚本以 SpiritPal `scripts/check_no_hardcoded_paths.py` 为参考实现，收敛批次完成后单独立项。

---

## 15. 治理分档（Governance Tiers，2026-10-22 新增）

> **定位**：把「哪些条款适用、查多严、多久查一次」从人记转为可派生的声明。唯一机器可读载体是
> `governance/desired-state.json`；本节是它的人类可读版本，两者由 `audit-drift.py` 与
> `check-governance-consistency.sh` 对账。

### 15.1 两轴模型

单一 profile 会把三件互不相关的事压进一个值：交付形态、维护状态、敏感级别，导致「active 的静态站」
与「active 的桌面应用」被塞进同一档，条款只能取并集。本节拆为两个正交轴：

| 轴 | 取值 | 决定什么 |
|---|---|---|
| **lifecycle**（主轴） | `active` / `maintenance` / `archived` | 变更许可、审计频率、平台要求 |
| **delivery**（副轴） | `release` / `library` / `service` / `tool` / `content` / `backup` / `policy` | 适用哪些章节 |
| distribution | `github-release` / `ghcr` / `pages` / `direct-ssh` / `none` | 触发 §10 的哪几条检查 |
| risk | `signing-key` / `credentials` | 额外的禁止项 |
| backup | `github-only` / `key-only` / `separate-encrypted` | 副本策略（ADR-0005） |

### 15.2 lifecycle

| lifecycle | 判据 | 变更许可 | 审计 |
|---|---|---|---|
| `active` | 近 90 天有新功能提交或新 Release | 允许新功能 | 周检 |
| `maintenance` | 只修 bug / 依赖 / 安全 | 仅修复与密钥轮换 | 月检 |
| `archived` | GitHub 已归档（暂时归档，可 unarchive） | 平台只读 | 不检查 |

> **2026-10-30 修订（owner 裁决，当日定稿「远程优先、本地最少化」）**：本表的「周检 / 月检」频度由
> Actions `schedule` 承担——本仓为公开仓，远端分钟数走免费额度，故远端定期对账保留并恢复；
> 各载体（`drift-audit.yml`、`ci.yml` 的 `release-standard-audit`、`scorecard.yml`、
> `readme-image-provenance.yml`）同时保留 `workflow_dispatch` 手动入口。本地不再承担定期任务，
> 只保留天然本地的执行件：私有仓完整核对（owner 凭据）、`.githooks/pre-push`、AGENTS.md 行数检查。
> **定稿条款见 §20（ADR-0010）；私有仓盲区的可选远端补齐路径同样见 §20.4。**

active 与 maintenance 的**适用条款完全相同**，差别只有变更许可、审计频率与平台要求三处。
「有没有偷偷加功能」审计查不出，靠提交审查与 PR 约定。

平台要求：`active` 的公开仓必须有 `governance-baseline` + `tag-protection-v`；`maintenance`
只要求 `main` + `delete_branch_on_merge=true`（已配置的 ruleset 保留）；`archived` 不要求。
私有仓在 Free 计划下无服务器侧保护能力，以本地 `.githooks/pre-push` 作为替代控制（ADR-0004）。

### 15.3 delivery → 适用条款

| delivery | 适用 | 不适用 |
|---|---|---|
| `release` | §1–§14 全部（§10 按 distribution 取子集） | — |
| `library` | §1、§2、§7、§8、§9、§10（仅版本/CHANGELOG）、§11、§12（含原 §13）、§14 | 产物完整性、SBOM、镜像扫描 |
| `service` | §1、§2、§7、§8、§9、§10（部署/回滚）、§11、§12（含原 §13）、§14 | §10 版本/产物子集、§3 |
| `tool` | §1、§2、§7、§8、§9、§11、§12（含原 §13）、§14 | §3、§10 |
| `content` | §1、§2、§7、§8、§9、§12（含原 §13） | §3、§10、§11、§14 |
| `backup` | §3（KeyBackup 结构、允许轮换更新） | 其余全部 |
| `policy` | §1–§21 自身维护 | §10 发布链 |

> **跨 delivery 通用条款（2026-10-23）**：§17、§18 不参与本表裁剪，对全部 `delivery` 类型生效；§16 已并入 §7，按 §7 的适用范围执行；`backup` 仓仅在其 §3 允许的维护动作中适用 §7 / §17 / §18。**2026-10-30 增补：§20（CI 远程化与本地最小化）同为跨档通用条款。**
>
> **2026-12-13 增补（ADR-0026）**：`service` 的私有演进期允许 `distribution=none`（尚无部署目标，不触发 §10 部署/回滚子集）；一旦转为公开仓，必须在同批次补 `pages` / `direct-ssh` 等部署目标，或改判为 `tool` / `content`。`check-desired-state.py` 按此口径放行私有 `service + none`，公开仓仍判红。

### 15.4 distribution → §10 检查子集

| distribution | 生效检查 |
|---|---|
| `github-release` | 资产 SHA256、Release 说明、回滚 |
| `ghcr` | Trivy、provenance、SBOM |
| `pages` | 部署回滚 |
| `direct-ssh` | 部署脚本回滚 |
| `npm` | 版本-tag 一致性、发布完整性（2026-11-17 补记，`desired-state.json` 已先行定义） |
| `none` | 无发布检查 |

### 15.5 风险标签与例外

- `signing-key`：签名私钥不得入库；备份按 §3。当前登记：`DraftPeek`、`Image-DuoModel`、`SeedVR2-Turbo`、`TTS-MultiModel`、`SpiritPal`、`Android-IconAutoArrange`、`MiniMax-H3-Lite`；`VOSR2-Flash`（2026-11-18 审查批次补登记：`desktop/tauri.key` rsign 加密私钥 + `desktop/tauri.key.pub` 随库 + updater 插件 pubkey 在位，`VOSR2-Lite-KeyBackup` 已按 §3 备份；此前 `risk=[]` 属定位漂移）；`MiniMax-H3-Lite` 的清单签名私钥已于 2026-10-29 轮换，old/new 两组密钥加密备份在 `MiniMax-H3-Lite-KeyBackup`（7z AES-256），`MiniMax-H3-Lite-Local` 不再保存明文私钥。
- `credentials`：仓库内含服务器/账号凭据相关内容（当前仅 `rewq`）；硬约束是 `.gitignore`
  排除 `ssh-backup/` 与私钥，不限制正常提交。
- 命名例外（品牌 / 系统保留名 / 已登记债务）见 §4；任何新增例外须先落 ADR，再改 §4。

### 15.6 73 仓定位

完整定位（含 visibility、distribution、risk、backup）以 `governance/desired-state.json`
为唯一事实来源；§4 的 63 行是其中**非备份仓**的命名台账，10 个 `backup` 仓不登记。
已裁决**不登记、待删除**的远端仓以 JSON 顶层 `pending_delete` 声明：不计入 73 仓、
不计未登记漂移、不参与 §1 命名校验与发布审计，台账口径见 `GOVERNANCE-EXCLUSIONS.md` §十二，机制见 ADR-0024。
当前 `pending_delete` 为空；原 `whalemate` 已于 2026-12-02 保留并补登记（ADR-0025），2026-12 远程改名为 `Eirlys` 后仍按同一仓登记。
修改定位须同时改文档与 JSON，`check-governance-consistency.sh` 会校验计数一致。

### 15.7 归档操作规范（暂时归档，2026-10-23 新增）

本账号的归档一律是**暂时归档（temporary archive）**：不是永久归档、不是项目终止，也不删除仓库。归档只把仓库切换为 GitHub 只读状态，可随时 unarchive 恢复。

| 项 | 要求 |
|---|---|
| 性质 | 暂时只读；代码、历史、已有 Release / Pages 保留；公开仓可克隆、Star、Fork，私有仓仅限现有协作者 |
| README | **归档前**必须在仓库根 `README.md` 顶部加入下方统一声明块；README 未更新不得归档 |
| 恢复 | unarchive → 更新 README（移除或改写声明）→ 把 `desired-state.json` 的 `lifecycle` 改回 `active` / `maintenance` → 跑 `audit-drift.py` 确认无漂移 |
| 已归档仓补声明 | 先 unarchive，补 README 并合并，再重新 archive；期间 `lifecycle` 保持 `archived` |
| 审计 | 归档仓按 §15.2 跳过常规审计；README 存在性仍属基础要求 |

统一声明块（逐字复制，仅日期按实际归档日调整）：

```markdown
> **状态：暂时归档（Temporary Archive）｜YYYY-MM-DD**
>
> 本仓库处于 GitHub 只读归档状态。这是**暂时归档**，不是永久归档，也不代表项目终止。
> 归档期间，代码、提交历史以及已有的 Release / Pages 保持可访问；公开仓可克隆、Star、Fork，私有仓仅限现有协作者。不能提交代码、发起 Issue / PR、评论或发布新版本。
> 恢复开发时，由仓库所有者解除归档（unarchive），更新本声明，并同步修改治理台账中的 `lifecycle`。
> 治理口径见 [ReSerendipity/.github 治理规范 §15.7](https://github.com/ReSerendipity/.github/blob/main/governance/REPOSITORY_GUIDELINES.md)。
```

## 16. AGENTS.md 自进化与拆分（已并入 §7.4 / §7.5）

> 本节内容已合并至 §7.4「自进化协议」与 §7.5「拆分规则与标注」；保留本节编号作为历史锚点，不再单独维护正文。

## 17. 任务完成后的清理、提交与 CI 收敛（2026-10-23 新增）

**完成定义**：任务只有同时满足以下五项才算完成，缺一项只能报「未完成 + 阻塞原因」。

1. 改动已实现并通过本地验证；
2. 工作区干净：`git status` 只剩本次有意改动；
3. 提交已分批、显式路径、DCO 签名；
4. 有 CI 的仓已盯到终态；无 CI 的仓本地检查全绿；
5. 该推送的已推送、该合并的已合并，临时资源已清理。

**通用性说明**：本节为账号级通用条款，适用于所有 `delivery` 类型；§15.3 的条款裁剪只针对 §1–§15，不裁剪本节。

**自主收口（2026-11-01 新增，ADR-0015）**：提交、推送、合并与 CI 监控由执行方在任务结尾自主完成，不得询问用户；只有 §17.2 列出的四类例外需先征询。未推送 / 应合并未合并 / CI 未到终态，只能报「未完成 + 阻塞原因」。

### 17.1 清理

- 删除本次产生的临时脚本、调试输出、截图、日志、缓存、一次性数据；确需保留的交付物放 `docs/` 或用户指定目录。
- 不删除用户未提交的 WIP、无关文件、他人分支；发现时保持原样并在汇报中列出。
- 停止本次启动的后台进程 / 本地服务器 / 文件监听，释放端口。
- 检查生成物与依赖目录（`node_modules/`、`.venv/`、`dist/`、模型权重等）未被误跟踪。
- 检查密钥、token、口令、机器绝对路径不入库；有 gitleaks 的仓跑一次。
- 归档 / 备份 / 本地上下文按 §7、§9、§13.1 分流，不把 `local/` 或 `.qoder/` 带进提交。

### 17.2 分批提交

- 用 `git add -- <显式路径>`，禁止 `git add -A` / `git add .`；提交前 `git diff --cached` 核对。
- 按逻辑单元分批：代码、测试、文档、治理台账各自成批；每批可独立回滚、独立说明。
- 每批一个 Conventional Commits 主题，正文写「为什么」；必须 `git commit -s`，身份用 noreply。
- 不把无关改动混进同一批；不改写已推送的提交；不 force push。
- 每批提交前跑该批相关的最小检查；全部批次完成后再跑一次全量检查。
- 推送前确认目标分支与远端一致；按以下策略选择直推或 PR：
  - **作者账号 + 未检测到多 agent + 本地预检全绿 + 该仓 `enforce_admins=false`（或未受保护）**：默认直推当前分支，包括 `main`；直推仍须 DCO、`pre-push`、CI 盯终态，GitHub 若记为 bypass 需如实留痕。
  - **作者账号 + 检测到多 agent（含跨机 / 跨克隆）**：自动开分支 + PR（见 §17.5 判定矩阵与跨机边界）。
  - **非作者协作者**：分支 + PR + 必需检查 + 审批。
  - **`enforce_admins=true` 或平台拒绝直推**：分支 + PR。
  - **自主提交与推送（2026-11-01 新增，ADR-0015）**：本地检查全绿后，执行方自行按上述策略提交并推送，需要 PR 时自行开 PR，并在必检全绿、无冲突时合并；**不得在提交 / 推送 / 合并前询问用户**。例外（仍须先询问）：破坏性远端动作、平台设置变更、凭据 / 权限缺失、任务明确要求先评审。

### 17.3 CI 收敛

**顺序固定（2026-10-23）**：先 commit 使工作区干净 → 再 push 触发 CI → 盯到绿色；失败时先在本地复现 / 修复，再 commit、再 push，循环直到绿色。禁止在工作区未提交时 push，禁止用 `--no-verify` 绕过。

**自主监控（2026-11-01 新增，ADR-0015）**：push / PR 后由执行方自行盯到 `completed` 并读 `conclusion`；失败按本节闭环。不得把 CI 留给用户查看，也不得在未到终态时结束任务；超时须在汇报中给出 run id 与当前状态。

**有 CI（存在 `.github/workflows/` 或平台等价配置）**：

1. push 后立即记录 run id，用 `gh run list` / `gh run view` 或 PR checks 盯到 `completed`；
2. 不以 `gh run watch` 的退出码单独作为结论，必须读 `conclusion` 与失败日志；
3. 失败先归类：代码 / 测试 / 配置 / 外部依赖（账单、权限、网络）。代码类当场修，补提交再推；同一失败签名第二次出现禁止同方向重试，按 §7.4 记录；
4. 外部阻塞不绕过：不用 `--no-verify`、不关检查、不删工作流；如实记录阻塞点、证据与需要谁处理；
5. 合并后复核默认分支的 CI 终态；红则继续修，不把红留在 main。

**无 CI**：

1. 按 README / `docs/release-governance.md` 的命令跑构建、测试、lint；没有成文命令时，至少跑一次可复现的冒烟验证并记录命令与结果；
2. 失败按「复现 → 定位 → 最小修复 → 重跑」闭环；不跳过、不伪造通过；
3. 修复后重新提交（仍按 §17.2 分批）并推送；无远端的本地仓至少保证工作区干净、提交完整。

### 17.4 收尾汇报

最终回复必须给出：改了哪些文件、分了几批提交（列出 commit）、跑了哪些检查及结果、CI 终态、未解决项与风险。禁止用「应该没问题」「大概通过」代替证据；未完成就写未完成。

**可直接复制的自检块**：

```markdown
## 任务收尾自检
- [ ] `git status` 仅含本次改动，临时产物已清理
- [ ] 后台进程 / 本地服务已停止
- [ ] 提交按逻辑分批，显式路径，`-s` 签名
- [ ] 本地构建 / 测试 / lint 通过（记录命令）
- [ ] 有 CI：已盯到终态；无 CI：本地检查全绿
- [ ] 失败已修复，或如实记录外部阻塞
- [ ] 需要推送 / 合并的已完成，分支已清理
- [ ] 退出码是直取（`${PIPESTATUS[0]}` 或重定向落文件），非经 `tail` / `grep -q` 管道截取
- [ ] 这个「通过」不是 `SKIPPED` / 无输出 / 文件没找到的伪装（对齐 §20 分层）
- [ ] 验证过程只读，未写脏被测对象；「证明三件套」齐全（非空输出 + 显式退出码 + 内容子串匹配，空输出记「未证」）
```

> 上述三条验证可信度检查由 ADR-0022 引入。典型反例见 GOTCHAS：管道吞退出码（#33 / rewq #38）、`grep -q` 假阴性、测试统计 FAIL 却不设退出码。

### 17.5 多 Agent 并发与开工前工作区判定（2026-10-23 新增；2026-10-31 补充执行件与跨机边界，ADR-0014）

> 2026-10-31 修订（ADR-0014）：四查项、阈值与判定矩阵不变；新增只读执行件 `check-agent-session.sh`，并写明跨机 / 跨克隆的观测边界。

**开工前四查（每个仓开始任务前必做）**：

1. `git fetch` + `git status --short` + `git log --oneline -5` + `git rev-list --left-right --count origin/main...HEAD`；
2. `git worktree list --porcelain`：同一仓多个工作区即多 agent 迹象；
3. `.git/agent-session.lock`：存在且心跳在 10 分钟内，视为有活跃会话；
4. 对 dirty 文件取 `LastWriteTime`，与当前时间比较：≤10 分钟 = 高度活跃；10–30 分钟 = 不确定，继续查锁/进程/近期提交；>30 分钟 = 大概率空闲。

**判定矩阵**：

| 工作区 | 其他 agent | 动作 |
|---|---|---|
| 干净 | 无 | 直接开始 |
| 干净 | 有 | 暂缓，或开独立分支 + PR |
| 不干净 | 有 | 暂缓 / 开分支 + PR；不碰当前工作树 |
| 不干净 | 无（mtime 久远 / 无锁） | 先解决遗留：逐项确认归属；能独立提交的单独提交；不能确认的保留并报告；禁止 reset / stash / 覆盖 |
| 不干净 | 不确定 | 按「有 agent」处理，暂缓或开分支 + PR |

**判定口径**：

- mtime 只是线索，必须与 worktree、锁、近期提交、远端分支组合判断；单看 mtime 不下结论。
- 活跃阈值默认 10 / 30 分钟；项目可调整，但必须在报告中写明实际阈值。
- 发现陌生提交或 `git status` 突然干净：先 `git log` / `git reflog` 取证，不覆盖、不 reset、不 force push。
- 遗留处理：只提交本次任务相关文件；无关 WIP 保持原样并在报告中列出；不得删除、stash 或 reset 用户改动。
- 锁过期：>30 分钟且进程不存在，核对后清理；活锁不删。

**跨机边界（2026-10-31 补充，ADR-0014）**：

- `agent-session.lock`、`git worktree list`、dirty mtime 都只存在于当前克隆；云电脑 / 另一台机器各有独立 `.git`，互相不可见。跨机并行时前三查失效，唯一有效信号是远端 `refs/heads/agent/*` 分支与开放 PR。
- 因此**跨机场景一律分支 + PR，禁止直推 `main`**；PR 是唯一串行点，先合并者为准，后到者等合并后 rebase。
- 本机判定用执行件 `bash .github/scripts/check-agent-session.sh`：输出 `VERDICT: START | BRANCH | DEFER | LEGACY`；`--acquire --session <id>` / `--release --session <id>` 管锁，长任务每 ≤10 分钟重跑 `--acquire` 刷新心跳。远端不可达时脚本降级为「远端未知」并提示，不误判为无并发；dirty 以内容差异为准，stat-only 假阳性（`git status` 报 `M` 但哈希与 HEAD 一致）不计。

**处理**：

- **未检测到其他 agent**：原子获取 `.git/agent-session.lock`（session id / pid / 开始时间 / 心跳；执行件 `--acquire`，linked worktree 归到 `git rev-parse --git-common-dir`），按 §17.2 直推；收尾 `--release`。此路径只在单机单克隆内有效。
- **检测到**：不加共享锁，立即从当前 HEAD 开 `agent/<session>/<task>-<yyyymmddHHMM>`，在该分支提交并推送，开 PR；不碰 `main`。
- **共享文件**：`AGENTS.md`、根 README、`desired-state.json`、治理文档即使分支不同也要串行改；后到者等合并后 rebase。
- **收尾**：合并后删除分支与 worktree，释放锁；跑一次全量审计。

## 18. Markdown 文档健康规范（2026-10-23 新增）

**目标**：文档不仅要存在，还要能从正确入口被找到、链接可解析、副本不漂移、状态与平台一致。

**适用范围**：所有 tracked Markdown（README、`docs/**`、治理文档、模板、Issue / PR 模板）与本地 `AGENTS.md`。`local/` 与 `.qoder/` 属本地内容，不纳入 tracked 入链检查；被 tracked 文档引用时必须标注「本地文档，未随仓库发布」。

**与既有条款的关系**：文档放在哪里仍由 §7、§8、§12.4 决定；§18 只检查可发现性与一致性，不重新定义分流。

### 18.1 六项必查

| 项 | 要求 | 判红条件 |
|---|---|---|
| 入链 | 每个 tracked Markdown 至少有一个 tracked 入口链接（根 README、docs 索引、治理索引之一）；本地 `AGENTS.md` 可作本地入口，但不计入 tracked 入链。**合法局部入口**（2026-11-20，ADR-0023）：`skills/<name>/SKILL.md` 是该 skill 下 `references/`/`scripts/` 文档的入口，同级目录 `README.md` 是 `reports/`/notes 的入口；`_archive/**`、`docs/adr/**`、`docs/audits/**` 不参与入链检查 | 活跃 `docs/` 下非入口、且无任何路径引用的孤儿文档 |
| 路径 | 相对链接可解析；大小写与实际文件名一致。**豁免**（ADR-0023）：指向 `local/**`、根 `AGENTS.md`、`docs/agent-contract.md` 模板占位的相对链接，只要已标注「本地文档，未随仓库发布」或属模板内相对引用，即不判死链 | 死链、迁移后旧路径、未标注的 `local/` 链接 |
| 命名 | 每个仓只有一个根 `AGENTS.md`（本地、不入库）；拆分文件统一 `local/agents/<module\|task>.md`；公开契约统一 `docs/agent-contract.md` | 同一内容两个名字，或与 §7.5 冲突 |
| 快照 | 历史文档中的计数、版本、状态必须带「截至 YYYY-MM-DD」，或改为指向 `desired-state.json` 等单一来源。**豁免**（ADR-0023）：ADR 正文（`governance/decisions/**`，`decisions/README.md` 明确不可改）与 `_archive/**` 的历史计数是决策既成事实，不要求加日期 | 活跃文档无日期且与现状不符的计数 |
| 状态 | `archived` / WIP / 迁移中 / 已取代 必须与平台、`desired-state.json`、ADR 状态联动 | 归档恢复后声明未移除、WIP 无期限、旧 ADR 未标 Superseded |
| 执行件 | 规范变更时同步更新脚本注释、错误提示、模板与检查逻辑中的旧路径 / 旧条款 / 旧计数 | 规范与脚本提示冲突 |

> 测试夹具（`.github/scripts/tests/fixtures/**`）与 CI 模板不是文档实体，不纳入入链检查。

### 18.2 编码与渲染

- 统一 LF；除确需 BOM 的文件外不带 BOM；禁止 CRLF 造成全文件 diff。
- 中文标题锚点易碎：跨文档引用优先链接文件，不依赖 `#中文标题`；必须用锚点时，改标题须同批改所有引用。
- 单文件超过 256 KB 或表格列数超过 8 时，拆分为子文档并在索引中登记。
- 嵌套代码围栏的外层反引号数量必须多于内层，避免渲染截断。

### 18.3 审计方式

- 首次全仓审查用只读脚本或手工清单完成，输出「孤儿、死链、旧路径、硬编码快照、状态残留、编码问题」六类报告。**审查脚本本身须先自验证**（ADR-0022 第 6 触发 + ADR-0023 背景）：未经正反例校验的审查数字不可用，v1 报 725 孤儿/100 死链经排除历史目录与收窄正则后收敛到 21/125，说明工具误差远大于真实问题。
- **判据细化与首审结果**：2026-11-20 首审（28 仓 / 1,321 篇活跃 Markdown）结论为「判据不清导致的假阳性为主」，已按 ADR-0023 细化 §18.1 三项判据并归档报告至 `_archive/audits/2026-11/`。按细化判据重跑后，快照/命名假阳性归零；死链逐仓取证结论为**全部不属于本仓可改范围**（模板/本地链接占位、用户 WIP 中的未跟踪文件、vendored 上游嵌套仓的站点绝对路径），故本轮未修改任何文档。**升级门禁的前置条件是审查工具补齐这两项豁免（嵌套 git 仓、`/` 开头绝对路径）并重跑归零，而非靠改文档去迁就工具误报**。
- 本节暂不绑定新的 CI 门禁；待首次审查收敛后，再按 `delivery` 分档决定哪些检查升级为阻断（升级须另立 ADR）。
- 与现有执行件分工：`self-purify.yml` 查本地治理文档是否误入库，`audit-drift.py` 查期望状态与平台漂移，§18 查文档自身是否可用。
- `AGENTS.md` 相关审查：按 §7 检查“是否只有一个本地根文件、是否被误跟踪、拆分文件标注是否完整”，不把本地文件缺失判为违规。
- **README 专项**：根 README 的站内 / 站外链接、图片 / GIF / 视频、badges、Topics、Release 与许可证状态，按 §8 的对外更新触发复核；死链、失效 badge、过时版本或状态判红。

### 18.4 活动区瘦身与归档可见性（2026-11-19 新增）

**目标**：活动区（tracked 且非 `_archive/`）只承载现行条款与未完成事项；历史原文、已完成项、一次性执行记录迁入 `_archive/`。衡量指标是**单次读取的无效上下文占比**，不是仓库总字节（依据：2026-11-19 全账号 21 仓 3313 篇 Markdown 实测，P50 5.8 KB / P75 12.2 KB / P90 23.2 KB，各仓 P90 在 8.5–36.5 KB 之间，固定 8 KB 阈值会命中 P75 以下的大半文档，等于没有门槛）。

1. **可迁 / 不可迁**
   - 可迁：已完成 TODO 与勾选项；被 ADR 或后继文档取代的历史原文；一次性执行记录（PR 表、复跑结果、逐仓清单）；重复的变更叙事。
   - 不可迁：未完成项；现行条款与仍被引用的定义；追加型台账（GOTCHAS / REVISION_LOG / CHANGELOG）；ADR 正文；§4 命名台账等事实源。
2. **默认可见性**：归档不进入默认读取面——活跃文档不直接引用归档正文，只留「日期＋结论＋PR」一行摘要；`_archive/` 仅在 `_archive/INDEX.md` 登记并标「历史，仅追溯」。追溯时按索引单点打开，跳数 ≤1；检索默认排除 `_archive/**`。文档归档不改变 `lifecycle`，与 §15.7 仓归档区分。
3. **归档件自述**：每个归档文件首行固定写「归档日｜原路径｜被谁取代或结论｜正文未改，不作执行依据」；按 `<类别>/<YYYY-MM>/` 分层；文件名避开 `todo` / `待办` / `roadmap` 等活跃关键词。
4. **动迁门槛（按文档类型分轨，不设绝对值）**
   - **TODO / 清单类**（文件名含 TODO、ROADMAP、PENDING、CHECKLIST、STATUS、进度）：不看体积，按**已完成条目占比 ≥ 30%**（按条数或已归档字节）判定。
   - **记录 / 叙事类**（执行记录、历史原文、变更叙事、一次性报告）：单文件 ≥ **max(16 KB, 本仓 Markdown P90)**，且该段落 **90 天无修改、无入链引用**；两条不满足则先登记不动。
   - **追加型台账**：不归档，按年 / 按季度分片，单片 ≤ 128 KB，索引保留入口（先例：`Image-Scrapers/CHANGELOG-2026-part1/part2`）。
   - **全局上限**沿用 §18.2：单文件 > 256 KB 必须拆分。
5. **索引维护**：`_archive/INDEX.md` 六列（原路径 / 归档后路径 / 归档日 / 类别 / 一句话结论 / 是否仍被引用），每季度复核；`docs/INDEX.md` 对应行状态改「历史」。

## 19. Dependabot 与依赖升级处置（2026-10-27 新增）

**目标**：把依赖升级从「逐条等 owner 点头」改为**查证型自动通道**——机器能证伪的让 CI 与闸门证伪，人只裁决机器证伪不了的。本节条款由 2026-10-27 的 30 个堆积 PR 清债实战提炼，owner 指示：减少人工等待。

### 19.1 处置矩阵

| PR 类型 | 处置 | 依据 / 例外 |
|---|---|---|
| patch / minor（含 dev 依赖） | **自动通道**：owner approve + native auto-merge，不必请示 | 必检兜底；单 PR revert 即整回滚 |
| GitHub Actions SHA / 版本 bump | **自动通道**：同上 | CI 真实验证 action 行为 |
| major 跳版且无互锁 | **查证型自动通道**：approve + 挂 auto-merge，必检绿即合；查证项 = 锁集自洽 + 必检 + 回滚代价 + 告警关联，台账记录 | 2026-10-27 owner 裁决批量放行（先例：TTS #226/#233、SeedVR2 #176 等 12 PR）；必检红则 auto-merge 自然不触发 |
| 锁集互锁（pin-cross gate 红） | **人工整组迁移 PR**：把互锁包组一次性抬到互相兼容的组合，dependabot 分拆 PR 关闭留痕 | 先例：TTS AI 栈（transformers↔hub↔tokenizers、omegaconf↔antlr4↔hydra-core）三 PR 互斥，#234 整组合入 |
| 被锁内他包钉住（上游约束型） | **不合不等**：PR 保持开放或由 dependabot 关闭重开，等上游出新版连带升级 | 先例：Image-DuoModel filelock/virtualenv 被 diffusers/huggingface_hub 等钉住，Lock Solvability 拦截是真实信号 |
| 归档仓的 PR | 剔除欠账，不处置 | 归档仓只读，PR 无法关闭 / 合并 / 评论（先例 RTX-VSR-Lite #11） |

### 19.2 机制实证（避坑）

- **ruleset 的 Dependabot 旁路不豁免** `require_extra_approval_for_unattributed_changes`——owner approve 仍是 native auto-merge 的必要环节；approve 即触发合并（其余条件满足时）。
- 新仓 `allow_auto_merge` 必须 `true`（2026-10-27 补开 GalgameShell；新建仓由 `scaffold-repo.sh` 落实，未覆盖时手动设置）。2026-12-13 起该字段写入 `desired-state.json` 的 `defaults.allow_auto_merge`，`audit-drift.py` 对**公开仓**断言；私有仓仍按平台缺口不判欠账。
  - 2026-11-03 实测：**私有仓无法开启**——`PATCH /repos/<owner>/<repo>` 带 `allow_auto_merge=true` 返回 200，但回读仍为 `false`（`Object-Atlas`、`Agent-Knowledge`、`DormitoryNotes-Godot`、`KeyBackup-Passwords` 一致；公开仓 `DraftPeek` 为 `true`）。按 ADR-0004 口径记为平台能力缺口，不逐仓算欠账；公开仓新仓仍按本条落实。
- `gh run rerun` 重跑同一 SHA，**不重算 PR merge base**——旧 base 的红要用 `@dependabot rebase` 拿新 base 的新信号。
- TTS 的必检清单在 classic 分支保护而非 ruleset（两套并存时以并集为准）；排查卡点先看 `required_status_checks` 再看分支保护。
- 钉版抬升时 **grep workflows 里的旧同图约束**：CI 安装步骤的 `pip install "huggingface-hub<1.0" ...` 这类时代产物会与主锁冲突，pip check 红在安装步（先例 TTS ci.yml 随 5.20.2 迁移改 `<2.0`）。

### 19.3 运行时引擎大版的冒烟门禁
跨大版升级运行时引擎依赖（transformers / torch / onnx 等推理路径核心）合并后，**发版前必须完成真机冒烟**：CI 单测不覆盖 GPU 真推理，导入级测试通过不等于推理可用。PR 正文标注硬性 TODO，冒烟记录按 §10 证据口径回填（先例：TTS transformers 5.20.2 迁移 #234）。

### 19.4 GitHub Actions 引用钉版（2026-12-13 新增）

- **要求**：`uses:` 一律钉 **40 位 commit SHA**（可带 `# v4` 注释）；`./` 本地复用除外。tag（`@v4`）可被上游移动，等于把执行权限交给上游账号。
- **dependabot 的 actions bump 不豁免**：它提的 PR 若只把 tag 从 v4 换到 v7，合并不满足本条；正确做法是合入后同批把 SHA 钉上，或在 PR 里直接改成 SHA（dependabot 会跟随）。
- **现状（2026-12-13 实测）**：24 个仓共 **314 处**仍是 tag——`actions/checkout` 118、`actions/setup-python` 54、`actions/setup-node` 30、`actions/upload-artifact` 22；缺口最集中 `Image-DuoModel` 85、`MiniMax-H3-Lite` 60。`.github` 与 `Layered-Compact` 已全钉。
- **口径**：314 是 `GOVERNANCE_READ_PAT` 全量口径（73 仓里 25 个私有仓本地不可读，记为跳过）。用默认令牌只读公开仓时会得到「228 处 / 17 仓」，那是偏小值，不能当作缺口缩小。
- **检测**：`.github/scripts/check-action-pins.py` 只读扫描全账号，默认 rc=0 只报数字（drift-audit 在 schedule / dispatch 跑并写 summary，PR 事件跳过以免输出偏小口径）；`--fail-on-tag` 留给收口后接门禁。改造要逐仓改 workflow 并等各自 CI，按独立批次推进，不并入台账批次。

---

## 20. CI 远程化与本地最小化（2026-10-30 新增，ADR-0010）

**定位**：把 §10.1 的「远端优先」从发布链泛化到**检查与审计层**。历史锚点：§4 变更记录（2026-10-18 对照表挪上远端）、§15.2 定稿注（2026-10-30 频度由 Actions 承担）。本节与 §17、§18 同为跨 `delivery` 通用条款，不参与 §15.3 裁剪。

**条款**：

1. **远端载体优先**：每条可执行检查必须有远端载体——PR / 推送门禁、`schedule`（公开仓走免费分钟数）、或 `workflow_dispatch` 手动，三者按 §15.2 频度择一或并存。**本地机器不得承载任何定时任务**。
2. **天然本地载体**（允许、且只能留在本地）：`.githooks/pre-push`（私有仓无服务器侧保护的替代控制，ADR-0004）、`check-agents-md-size.sh`（AGENTS.md 不入库，CI 不可见）、`scaffold-repo.sh`（建仓动作），以及第 4 条补齐前的私有仓完整核对。
3. **口径一致**：远端与本地跑同一脚本、同一退出码纪律（0=clean；1=gap/drift/FAIL；2=无法判定时失败关闭），不得出现「同一承诺两种判定」。
4. **私有仓远端盲区（可选补齐）**：Actions 默认令牌对 37 个私有仓记 `UNVERIFIABLE`（§15.2）；可配置只读 fine-grained PAT 到本仓 Secret `GOVERNANCE_READ_PAT`（权限取最小：Contents / Metadata / Administration 只读，设到期日）。`drift-audit.yml` 在 **schedule / workflow_dispatch** 使用它，**PR 触发表达式层固定回退默认令牌**——Secret 不进任何 PR 运行上下文。配置后周检即远程覆盖 72 仓，无需 owner 本机凭据；同时按「远程可见而 desired-state 无」判 DRIFT，自动发现未登记仓（公开仓无需 PAT，私有仓需 PAT）。
5. **私有仓不加定时作业**：私有仓 Actions 分钟数受账号账单限制（§10.6 实测欠账），不得为其新增 `schedule`。

**代价（如实写明）**：远端载体受 GitHub 可用性影响；`UNVERIFIABLE`/`PARTIAL` 不是通过——未配置 `GOVERNANCE_READ_PAT` 时，私有仓完整核对仍依赖 owner 本地凭据（第 2 条）。

**不采用**：本机 crontab / 任务计划承载周检（关机断网即漏检，回到「记性 + 算力」两重依赖）；把全权 OAuth token 塞进 Secret（违反最小权限与第 4 条只读口径）。

## 21. GitHub 仓库描述（2026-11-07 新增）

**目标**：用仓库页面上的短描述，让读者快速了解项目类别与核心用途；描述是稳定的项目摘要，不是版本公告或发行说明。

**适用范围**：ReSerendipity 账号下全部 GitHub 仓库，包括公开仓、私有仓、备份仓与已归档仓。

**规范**：

1. **中英双语**：同一描述包含中文和英文，使用 `中文描述 | English description` 分隔；两种语言表达相同的项目定位与核心用途，不要求逐字直译。
2. **简短定义**：优先用一两句说明「这是什么」及「主要解决什么问题 / 提供什么用途」。可补充一项稳定且有辨识度的特征；不必罗列完整功能、技术栈或使用说明。
3. **优先稳定事实**：描述项目长期成立的类别、用途和核心方式。避免易过期信息，包括版本号、精确数量、当前 Release 或安装包形态、临时支持的平台 / 模型列表、价格、开发进度、归档状态等。此类信息放在 README、Release 或其他适当文档中维护。
4. **准确且可核实**：以项目当前实际定位和主要实现为准，参考 README、源码与实际交付物；不把计划能力写成已实现能力，不用无法证实的夸大表述。项目核心定位发生改变时再更新描述，不因常规版本或发行包变化而例行修改。
5. **平台长度限制**：中英文及分隔符合计不得超过 GitHub 仓库描述字段的 350 字符上限；尽量留出余量，避免把描述写成迷你 README。

**示例**：

- `本地视频与图像超分工具，提供独立 Web 界面，无需 ComfyUI。 | A local video and image super-resolution tool with a standalone web UI; no ComfyUI required.`
- `Android 原生代码与文本编辑器，提供终端、Markdown 预览与语法高亮。 | A native Android code and text editor with a terminal, Markdown preview, and syntax highlighting.`

---
