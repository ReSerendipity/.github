# 归档：§4 命名台账变更叙事（截至 2026-12-13）

> 归档日：2026-12-14｜原路径：`governance/REPOSITORY_GUIDELINES.md` §4 表后 blockquote（原文行 152–232）
> 一句话结论：2026-10-13～2026-12-13 的逐次登账 / 改名 / 移出台账 / 各轮豁免叙事，保留原文。
> 正文未改，逐字搬运；「取数口径」与豁免语义分层随原文一并保留在此。

---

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
