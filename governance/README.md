# 治理手册（governance/）

本目录是 ReSerendipity 账号的**政策文档单一事实来源**；`.github` 仍承担默认社区健康文件与复用工作流，两者分工如下。（2026-11-03 补登记 `DormitoryNotes-Godot`（service / active）与 `KeyBackup-Passwords`（backup / maintenance，命名例外见 ADR-0016），并把 `GalgameShell` 改名后的 `GameShell` 同步入账；2026-11-01 补登记 `Subject-Courseware-Studio`（content / active）与 `VOSR2-Lite-KeyBackup`（backup / maintenance）；2026-10-31 新增 `Object-Atlas`（service / active）。）

> **2026-12-13 对账批次（ADR-0026）**：`TTS-Turbo` 远程实际仍为 `TTS-MultiModel`（回滚登记）；`ComfyUI-Experiment-Toolbox` → `ComfyUI-Exp`、`whalemate` → `Eirlys`（远程改名同步）；新登记 `AI-Girls-Anime`（private / content / active）；`DormitoryNotes` 转 public、delivery 由 service 校正为 tool。台账 72 → **73 仓**，登记仓 62 → **63**。
>
> **2026-12-16 增补批次**：新登记 `SpiritPal-Local`（private / tool / maintenance，公开仓 `SpiritPal` 的私有本地资产备份仓）；台账 73 → **74 仓**，登记仓 63 → **64**。
>
> **2026-12-29 补登记（Android 审查批次）**：新登记 `Fern`（public / release / active / github-release / `signing-key`，Android 端侧 AI 工具箱）；台账 74 → **75 仓**，登记仓 64 → **65**，release 11 → **12**、active 40 → **41**。
>
> **2026-12-29 补登记（AIGC 审查批次）**：新登记 `AI-Girls-Shooter`（private / content / active / `none`，AI娘调试行动 HTML5 Canvas 横版动作射击游戏）；台账 75 → **76 仓**，登记仓 65 → **66**，active 41 → **42**、content 8 → **9**。
>
> **2026-12-29 Fern 密钥备份入账**：新登记 `Fern-KeyBackup`（private / backup / maintenance / `key-only`，§3 加密签名备份仓）；台账 76 → **77 仓**，登记仓 **66** 不变，备份仓 10 → **11**、maintenance 21 → **22**、私有仓 39 → **40**。
>
> **2026-12-29 账号级漂移收敛（ADR-0031）**：新增 8 仓（`Fake-AI-Prank`、`Douyin-InterestCard-EmotionSoda`、`TraeXmasTree`、`dailyFortuneKit`、`emotionSpecialBenchmark`、`nuonuoPinch`、`soda-shop`、`zheguang-isle`），`demo2` 随远程改名归并为 `Whale`；台账 77 → **85 仓**，登记仓 66 → **74**（例外名 18 + Train Case 56），备份仓 11 不变，active 42 → **50**、content 9 → **16**、tool 32 → **33**、私有仓 40 → **47**；3 个上游 fork 按 §十三.2 豁免，`whale-index-tmp-20261227` 列入 `pending_delete` 并于 2026-12-29 owner 确认删仓后按 §12 约束 3 同批清空。
>
> **2026-12-29 归档批次**：新登记 `Tengwangge-Code2Video`（public / content / archived / `none`，TRAE 训练营 Code-To-Video 结营作业，§1 Train Case）；`Scan-Memories`、`Subject-Courseware-Studio`、`Object-Atlas`、`OrbitCube`、`TraeXmasTree` 由 private/active 转 public/archived（六仓均按 §15.7 在 README 顶部补暂时归档声明）。台账 85 → **86 仓**，登记仓 74 → **75**（例外名 18 + Train Case 57），active 50 → **45**、archived 13 → **19**，delivery content 16 → **17**，私有仓 47 → **42**。
>
> **2026-12-29 归档批次（二）**：`Douyin-InterestCard-EmotionSoda`、`dailyFortuneKit`、`emotionSpecialBenchmark`、`nuonuoPinch`、`soda-shop`、`zheguang-isle` 六仓由 private/active 转 public/archived（均按 §15.7 在 README 顶部补暂时归档声明）；台账维持 **86 仓**、登记仓 **75**（例外名 18 + Train Case 57），active 45 → **39**、archived 19 → **25**，私有仓 42 → **36**，delivery 计数不变（content 17）。
>
> **2026-12-29 命名规范化与工程整合批次**：`soda-shop` 并入 `Douyin-InterestCard-EmotionSoda`（原提交历史保留在 `08-官方工程/`），`soda-shop` 列入 `pending_delete`；`zheguang-isle` → `Zheguang-Isle`、`dailyFortuneKit` → `Daily-Fortune-Kit`、`nuonuoPinch` → `Nuonuo-Pinch`、`emotionSpecialBenchmark` → `Emotion-Special-Benchmark` 改为 Train Case，并撤销 ADR-0031 对应 5 个命名例外；台账 86 → **85 仓**，登记仓 75 → **74**（例外名 18 → **13** + Train Case 57 → **61**），archived 25 → **24**，delivery content 17 → **16**，私有仓维持 **36**；见 ADR-0032。
>
> **2026-12-30 审查修复批次（ADR-0033）**：4 个 Whale 临时部署 / 中转私有仓（`whale-bgm-tmp-20261229`、`whale-deploy-tmp-20261229`、`whale-deploy-v4-20261229`、`whale-deploy-20261230-askfilter`）列入 `pending_delete`（不登记、不计入 85 仓）；`soda-shop` 远端已删除（回读 404）同批清空；台账维持 **85 仓**、登记仓 **74**（例外名 13 + Train Case 61）、备份仓 11，lifecycle 与 delivery 计数均不变；owner 于 2026-12-30 网页删除这 4 仓（逐一回读 404）后，按 §12 约束 3 同批清空 `pending_delete`（名单归零）。
>
> **2026-12-31 可见性变更（BookSpine-Wall）**：`BookSpine-Wall` 经全历史密钥自查后由 private 转 public（§6）；台账 85 仓不变、登记仓 74 不变，公开仓 49 → **50**、私有仓 36 → **35**；§4 由 `regen-inventory.py --write` 同步，§11.1 私有 dependabot 豁免表 15 → **14 仓**并移除本仓；仓内按公开仓补齐 `.github/dependabot.yml`、`.coderabbit.yaml`、`SECURITY.md`、`CODE_OF_CONDUCT.md`、`.github/workflows/ci.yml`，并配置 `governance-baseline` / `tag-protection-v` ruleset 与 `allow_auto_merge`、开启 Private vulnerability reporting；CodeRabbit 安装名单经 Edge 手选增至 53 仓；PR #1 的 `smoke` 通过并合并（`133b539`）；CodeRabbit 首轮手动评审的 4 项发现已修（模板 `.coderabbit.yaml` 移除 `WIP` 误排除并改指 `docs/agent-contract.md`，`CODE_OF_CONDUCT` 补私密举报入口，仓库启用 Private vulnerability reporting）；`audit-drift.py --only BookSpine-Wall` PASS。
>
> **2026-12-31 命名规范化批次（Tauri 工具 16 后缀）**：`DocScan-Swift` → `DocScan-Flash`、`Layered-Compact` → `Layered-Pro`（按 §6 先改台账后改远程，旧名保留 GitHub 重定向）；台账仍为 **85 仓**、登记仓 **74**（例外名 13 + Train Case 61）、备份仓 11，lifecycle 与 delivery 计数不变；`check-release-standard.sh` 跳过清单与 `desired-state.json` 同步，§4 由 `regen-inventory.py --write` 校验。
>
> **2027-01-01 lifecycle 校准（AI-Girls-Comic）**：`AI-Girls-Comic` 于 2026-12-27 提交 `f5bafd7`（EP02 MVP 页面、封面与 `gen_cover.py`）属新功能产出，`maintenance`「仅修 bug / 依赖 / 安全」判据不再成立；`desired-state.json` 将该仓 `lifecycle` 由 `maintenance` 恢复为 `active`（private / content / none 不变），矩阵图换版 `readme-govgithub-3-20270101-r1.svg`，根 README 中英计数同步为 active **40** / maintenance **21** / archived **24**；台账 85 仓、登记仓 74、delivery 计数均不变。
>
> **2027-01-01 私有本地资产仓登记（dsh-superagent-Local，ADR-0035）**：新登记 `dsh-superagent-Local`（private / tool / maintenance / `none` / `github-only`，`dsh-superagent` 的私有本地资产备份仓，`overlay/AGENTS.md` 与 `overlay/local/` 为公开仓不入库的本地上下文）；台账 85 → **86 仓**，登记仓 74 → **75**（例外名 13 → **14** + Train Case 61 不变），私有仓 35 → **36**、tool 33 → **34**、maintenance 21 → **22**；§11.1 私有 dependabot 豁免 14 → **15 仓**、§11.2 `ARCHITECTURE.md` 豁免 19 → **20 仓**、`EXCLUDED_FROM_RELEASE_STANDARD` 73 → **74**；根 README 中英、徽章、两张 SVG（`readme-govgithub-1-20270101-r1.svg`、`readme-govgithub-3-20270101-r2.svg`）与 `docs/INDEX.md` 同步。
>
> **2027-01-01 账号登记漂移收敛（ADR-0036）**：Superagent-Demo 远端回读 404，从 desired-state.json 与 §11 豁免表移出（§11.1 15→**14**、§11.2 20→**19**）；新增 Comfy-Cli-Plus（public / tool / active / none / github-only，基于 comfy-cli 的独立增强版）；3 个 Whale 临时发布中转私有仓（whale-rel-20261231、whale-rel-20261231-flip、whale-rel-20261231-landscape）列入 pending_delete。台账维持 **86 仓**、登记仓 **75**（例外名 14 + Train Case 61）、备份仓 **11**，公开仓 50→**51**、私有仓 36→**35**，active 40→**41** / maintenance 22→**21** / archived 24，delivery 计数不变；§4 由 
egen-inventory.py --write 同步，check-release-standard.sh 与两份 PENDING_DELETE 同步，矩阵图换版 
eadme-govgithub-3-20270101-r3.svg。
>
> **2027-01-01 安全整改固化（ADR-0037）**：`REPOSITORY_GUIDELINES.md` 新增 **§22 安全基线与月度巡检**（§22.1 新仓安全基线（公开仓）、§22.2 依赖豁免 SOP、§22.3 月度全仓复扫 SOP），§15.3 跨 delivery 通用条款补 §22；新增 ADR-0037 与模板 `governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md`；`scaffold-repo.sh` 人工接入清单、`audit-drift.py`（公开仓安全开关断言）、`check-desired-state.py`（`POLICY_FILES` 增模板）同步；根 README 中英、`docs/INDEX.md`（篇数 50/64/71→**52/66/73**、模板 15→**16**）、`docs/GOVERNANCE_MAP.md`、`ARCHITECTURE.md`、两张 SVG（`readme-govgithub-1-20270101-r2.svg`、`readme-govgithub-3-20270101-r4.svg`）与 `REVISION_LOG` / `GOTCHAS` 同步；台账 86 仓 / 75 登记 / 11 备份不变。
>
> **2027-01-02 固定 Whale 发布中转仓（Whale-Relay，ADR-0038）**：owner 当日删除全部 6 个一次性 `whale-rel-*` 临时中转仓（回读 404），按 §12 约束 3 清空 `pending_delete` 3 项与两脚本 `PENDING_DELETE`（§十二 清单删表）；新登记固定中转仓 `Whale-Relay`（private / tool / maintenance / `none` / `github-only`，`scaffold-repo.sh` 生成骨架），后续 Whale 发布统一复用它（发布时临时公开、用后清空并转回私有，不再新建仓库）。台账 86 → **87 仓**，登记仓 75 → **76**（例外名 14 + Train Case **62**）、备份仓 11 不变，private 35 → **36**、maintenance 21 → **22**、tool 34 → **35**；§11.1 14 → **15 仓**、§11.2 19 → **20 仓**、`EXCLUDED_FROM_RELEASE_STANDARD` 74 → **75**；根 README 中英、徽章、`docs/INDEX.md`、`ARCHITECTURE.md` 与两张 SVG（`readme-govgithub-1-20270102-r1.svg`、`readme-govgithub-3-20270102-r1.svg`）同步。
> **2027-01-02 提交身份邮箱门禁（ADR-0039）**：`templates/commit-msg` 增加身份邮箱白名单（`user.email` 与 `GIT_AUTHOR_EMAIL` / `GIT_COMMITTER_EMAIL`，仅本人 noreply）；`templates/pre-push` 增加待推送提交可疑邮箱扫描（非本人旧式 noreply 与 `*.local` / `@local`）；`install-dco-hook.sh` 新增可选 `--with-pre-push`（默认行为不变）；`audit-drift.py` 对非归档非 fork 仓默认分支最新 5 个提交做身份邮箱远端兜底并补单测；`run-negative-tests.sh` 补钩子正反例；同步 §17.2、`CONTRIBUTING.md`、`docs/GOVERNANCE_MAP.md`、根 README 中英（ADR 区间 0039、钩子说明、架构 SVG 换版 `readme-govgithub-1-20270102-r2.svg`）、`docs/INDEX.md`（篇数 54/68/75）与 `ARCHITECTURE.md`（39 份 ADR）；台账 87 仓 / 76 登记 / 11 备份不变。
> **2027-01-02 投稿作品仓登记（snow-lantern，ADR-0040）**：新增《雪夜掌灯人》投稿作品仓 `snow-lantern`（private / content / maintenance / `none` / `github-only`；命名例外：作品代号全小写连字符）；台账 87 → **88 仓**，登记仓 76 → **77**（例外名 14 → **15** + Train Case 62 不变）、备份仓 11 不变，private 36 → **37**、maintenance 22 → **23**、content 16 → **17**；§11.1 15 → **16 仓**、§11.2 20 → **21 仓**、`EXCLUDED_FROM_RELEASE_STANDARD` 75 → **76**；同批补齐该仓 `.editorconfig` / `.github/CODEOWNERS`、双语描述与 `delete_branch_on_merge=true`；根 README 中英、徽章、`docs/INDEX.md`（篇数 55/69/76）、`ARCHITECTURE.md` 与两张 SVG（`readme-govgithub-1-20270102-r3.svg`、`readme-govgithub-3-20270102-r2.svg`）同步。

| 文件 | 作用 | 适用范围 |
|---|---|---|
| `REPOSITORY_GUIDELINES.md` | 治理规范 §1–§22：命名与目录（§1 含原 §4/§6 归口）、分支、密钥备份、变更流程、单一本地 `AGENTS.md`（§7，含自进化 §7.4 / 拆分 §7.5）、README 双版本与展示图真实性（§8 / §8.1）、profile 仓简历式精简模板（§8.2）、本地产物、发布分发、许可证、结构与路径（§12 含原 §13 归口）、硬编码、治理分档与暂时归档（§15 / §15.7）、开工前工作区判定、任务收尾与 CI 收敛（§17）、Markdown 文档健康（§18，含 §18.4 活动区瘦身与归档可见性）、Dependabot 与依赖升级处置（§19）、CI 远程化与本地最小化（§20）、GitHub 仓库描述（§21）、AI 代码审查机器人 CodeRabbit 接入（§12.5 条款 11，ADR-0034）、安全基线与月度巡检（§22，ADR-0037） | 77 个登记仓；11 个备份仓按 §3 单独管理 |
| `GOVERNANCE-EXCLUSIONS.md` | 治理分档与例外记录：现行口径、11 个备份仓与命名/发布载体对照、四轮豁免历史原文（已归档，见 `_archive/exclusions/2026-10-four-rounds-legacy.md`），以及 §六–§十三 例外（生成物、本地治理目录、暂缓、展示图、私有资产备份、profile 精简模板、通用工程件覆盖、待删除仓、非自有 fork） | 全账号 |
| `desired-state.json` | 声明式期望状态：88 仓两轴定位 + 复用工作流调用点 + 命名例外字段（`naming_class` / `naming_reason`）；§4 台账、漂移审计与一致性检查的唯一数据源 | 全账号 |
| [`decisions/`](decisions/README.md) | ADR 决策记录（ADR-0001~ADR-0040）：为什么这样定；ADR-0007 已被 ADR-0008 取代，ADR-0008 的 §7.5 路由条款由 ADR-0011 修订；ADR-0012 标准化自进化台账；ADR-0014 给 §17.5 补执行件与跨机边界；ADR-0015 明确执行方自主提交、推送、合并与 CI 监控；ADR-0016 登记账号级口令保险库 `KeyBackup-Passwords` 的命名例外；ADR-0017 登记 `dsh-superagent` 的上游生态名例外；ADR-0018 登记 `dsh-superagent-archive` 例外名继承与 `BookSpine-Wall` / `MirrorDuo` / `OrbitCube` 入账；ADR-0019 把自进化台账纳入版本控制（取代 ADR-0013 第 5 条，修订 §13.1 `local/` 容器模板）；ADR-0020 修正台账盘点并强化 §4/§6 平台动作顺序；ADR-0021 登记 MirrorDuo 归档时入库 `AGENTS.md` 的单仓例外；ADR-0022 把验证可信度入规（§7.4 第 6 触发 + §17.4 防假绿自检）并确认接入期望复用 `reusable_workflows.callers`；ADR-0023 细化 §18.1 文档健康判据、归档首审结果，维持 §18.3 暂不绑门禁；ADR-0024 建立待删除仓 `pending_delete` 机制；ADR-0025 保留 `whalemate` 并补登记 9 个自有非 fork 仓；ADR-0026 完成 2026-12-13 台账对账、私有 service 演进期豁免与 audit-drift 判定修正；ADR-0027 把可见性变更定为不可逆平台动作（二次确认 + 24h 复核）、drift-audit 加日检，并记录私有仓 secret scanning 不可用的补偿控制；ADR-0028 把 §4 台账改为由 `desired-state.json` 派生（`regen-inventory.py --check` 入 CI，`naming_class`/`naming_reason` 进 JSON）；ADR-0029 把 §4 表后变更叙事外迁 `_archive/change-notes/`；ADR-0030 建立本地 DCO `commit-msg` 强制钩子（权威模板 + 批量安装器 + 脚手架）；ADR-0031 完成账号级远端漂移收敛（3 个可核验上游 fork 豁免、8 仓入账、`demo2`→`Whale` 归并、6 个命名例外登记、临时仓 `pending_delete`）；ADR-0032 抖音四仓改 Train Case 并撤销 5 个命名例外、`soda-shop` 并入 `Douyin-InterestCard-EmotionSoda` 并置 `pending_delete`；ADR-0033 将 4 个 Whale 临时部署 / 中转仓列入 `pending_delete` 并清空已删 `soda-shop`；ADR-0034 公开仓接入 CodeRabbit：`.coderabbit.yaml` 入 §12.5 条款 11、安装名单 = 全部公开仓（Only select，网页手工维护）；ADR-0035 新登记 `dsh-superagent-Local`（`dsh-superagent` 的私有本地资产备份仓，例外名继承 ADR-0017；§10 / §11.2 登记）；ADR-0036 账号登记漂移收敛（`Superagent-Demo` 退出、`Comfy-Cli-Plus` 入账、3 个 Whale 临时中转仓列 `pending_delete`）；ADR-0037 安全整改固化（§22 新仓安全基线、依赖豁免 SOP、月度全仓复扫 SOP；新增模板 `DEPENDENCY_EXEMPTION_TEMPLATE.md`；`audit-drift.py` 公开仓安全开关断言）；ADR-0038 固定 Whale 发布中转仓 `Whale-Relay` 入账（private / tool / maintenance）、清空已删 6 个 `whale-rel-*` 临时仓与 `pending_delete`；ADR-0039 提交身份邮箱门禁（`commit-msg` 白名单、`pre-push` 待推送提交扫描、`audit-drift.py` 最新 5 提交远端兜底；`install-dco-hook.sh` 加 `--with-pre-push`）；ADR-0040 登记投稿作品仓 `snow-lantern`（private / content / maintenance，例外名「作品代号全小写连字符」），同批补齐 `.editorconfig` / `.github/CODEOWNERS`、双语描述与合并设置 | 全账号 |
| [`templates/agent-contract.md`](templates/agent-contract.md) | Agent 契约模板（v2）：各仓 `docs/agent-contract.md` 逐字节复制，漂移审计校验；例外只引用 `GOVERNANCE-EXCLUSIONS.md` §七 | 各仓 |
| [`templates/AGENTS_TEMPLATE.md`](templates/AGENTS_TEMPLATE.md) | 本地 `AGENTS.md` 模板：根文件内联契约 v2、本地唯一完整版（不入库，≤300 行），`scaffold-repo.sh` 按此生成 | 各仓 |
| [`templates/GOTCHAS_TEMPLATE.md`](templates/GOTCHAS_TEMPLATE.md) | 自进化坑点台账模板（§7.4.1） | 各仓 |
| [`templates/REVISION_LOG_TEMPLATE.md`](templates/REVISION_LOG_TEMPLATE.md) | 自进化修订记录模板（§7.4.2） | 各仓 |
| [`templates/RELEASE_GOVERNANCE_TEMPLATE.md`](templates/RELEASE_GOVERNANCE_TEMPLATE.md) | §10 发布文档统一模板（2026-10-30 自仓根迁入 `governance/templates/`，暂缓迁入的在途 WIP 前置已消除） | 发布型仓 |
| [`templates/ARCHITECTURE_TEMPLATE.md`](templates/ARCHITECTURE_TEMPLATE.md) | 架构说明模板（仓库定位、模块边界、数据流） | 各仓 |
| [`templates/CODE_OF_CONDUCT_TEMPLATE.md`](templates/CODE_OF_CONDUCT_TEMPLATE.md) | 行为准则模板 | 公开仓 |
| [`templates/CONTRIBUTING_TEMPLATE.md`](templates/CONTRIBUTING_TEMPLATE.md) | 贡献指南模板 | 公开仓 |
| [`templates/SECURITY_TEMPLATE.md`](templates/SECURITY_TEMPLATE.md) | 安全披露模板 | 公开仓 |
| [`templates/SKILL_TEMPLATE.md`](templates/SKILL_TEMPLATE.md) | Skill 说明模板（触发条件、输入输出、边界） | Skill 仓 |
| [`templates/CODEOWNERS.template`](templates/CODEOWNERS.template) | Code owners 模板（`.github/CODEOWNERS`） | 各仓 |
| [`templates/dependabot.template.yml`](templates/dependabot.template.yml) | Dependabot 模板（`cooldown.default-days` ≥ 7） | 公开仓 / 自配仓 |
| [`templates/coderabbit.template.yaml`](templates/coderabbit.template.yaml) | CodeRabbit 评审配置模板（公开仓 `.coderabbit.yaml`，§12.5 条款 11 / ADR-0034） | 公开仓 |
| [`templates/DEPENDENCY_EXEMPTION_TEMPLATE.md`](templates/DEPENDENCY_EXEMPTION_TEMPLATE.md) | 依赖豁免 Issue 模板（§22.2 / ADR-0037）：标题格式与「豁免对象 / 可达性 / 处置」三段正文占位符 | 公开仓（有 Dependabot 告警的仓） |
| [`templates/editorconfig.template`](templates/editorconfig.template) | 编辑器一致性模板（LF） | 各仓 |
| [`templates/gitignore.template`](templates/gitignore.template) | `local/` 容器与 `AGENTS.md` ignore 四段式模板 | 各仓 |

## 权威顺序

1. 本目录政策文档 > 各仓 `docs/` > 各仓 `README.md`
2. 平台配置（ruleset、必需检查）是政策的**执行层**，不另行成文
3. 适用条款由 `desired-state.json` 的 `delivery` 派生，`lifecycle` 决定变更许可与审计频率（§15）
4. ADR 记录决策理由；与规范冲突时以规范为执行口径

## 引用方式

各仓根 `README.md` 只放一行：

```markdown
> 治理规范：[ReSerendipity/.github/governance](https://github.com/ReSerendipity/.github/tree/main/governance)
```

**不复制正文**，避免多副本漂移。

**适用范围（2026-10-27 明确）**：

| 仓类别 | 是否要求引用行 | 依据 |
|---|---|---|
| 公开仓，`lifecycle` 为 `active` / `maintenance`，`delivery` 非 `backup` | **必须** | §8 公开仓适用范围 |
| 公开仓，`archived` | 不追溯；既有变体链接（如指向 `blob/main/governance/REPOSITORY_GUIDELINES.md`）视为有效 | §8 装修不追溯（2026-10-23） |
| 私有仓 | 建议放置，不作闸（私有仓不强制双版本分流） | §8 私有仓例外 |
| `backup` 仓 | 不要求 | §15.3：`backup` 仅适用 §3 |

> **profile 仓（2026-11-12，§8.2）**：与账号同名、`delivery=content` 的主页仓仍**必须**保留本引用行，但按 §8.2 的简历式精简模板执行——不要求展示图 / badges / Topics / 完整双语镜像，代表项目恰好 2 个（账号当前 pinned、star 最高的仓库），也不在根 README 维护全部公开项目表；其余最低要求与 CI 门禁见 §8.2。

指向具体文件的变体（`REPOSITORY_GUIDELINES.md` / `CONTRIBUTING.md`）**不判为死链**，只在上述「必须」类仓要求补齐标准 `tree/main/governance` 引用行。

**允许形态（2026-10-27 明确，按现网 16 仓实测收敛为两种）**：只要指向的 URL 是 `https://github.com/ReSerendipity/.github/tree/main/governance`，以下任一形态均合规，不强制统一——

1. **引用行**（默认）：上面那行 blockquote；
2. **Governance 徽章**：`[![Governance](https://img.shields.io/badge/governance-ReSerendipity%2F.github-blue)](https://github.com/ReSerendipity/.github/tree/main/governance)`，适合已有 badge 带的仓，与 §8「带 badges」要求同处一行更协调。

徽章颜色、`alt` 文案与中英措辞（`治理规范` / `Governance` / `治理规范 / Governance`）自由；判据只有两条：**URL 指向 governance 目录**、**不复制政策正文**。

## 新建仓库

先跑脚手架，再改治理文档：

```bash
bash .github/scripts/scaffold-repo.sh <Repo-Name> [--private|--public] [--delivery release|service|tool|content] [--create-remote]
```

脚本生成 README（含治理引用）、CHANGELOG、`docs/release-governance.md`、`.gitignore`、`.githooks/pre-push`，并设置 `core.hooksPath`；不自动改治理文档，结束时打印五处同步清单。

公开仓建好后，owner 还须在 CodeRabbit GitHub App 安装页 `https://github.com/settings/installations/199659021` 的 `Only select repositories` 名单中勾选新仓并保存（§12.5 条款 11 / ADR-0034；个人账号 API 不能修改该名单，只能网页手选）。仓库转私有或删除时同步移除勾选。

## 变更流程

- 改动按 §17.2 的推送策略：作者账号可直推，非作者走分支 + PR + DCO；合并前 `check-repo-registry.sh`、`check-governance-consistency.sh` 必须 `rc=0`。CI 的 `repo-registry` 作业在每次 PR / 推送跑这两个脚本（一致性用 `--public-only`）；完整 88 仓（含私有仓）用 owner 凭据本地跑无参模式。
- 清单类改动需五处同步：规范正文、`check-repo-registry.sh` 的 `EXCLUDED_FROM_REGISTRY`、`check-release-standard.sh` 的 `EXCLUDED_FROM_RELEASE_STANDARD`、本文件、`GOVERNANCE-EXCLUSIONS.md`；另有**派生面两处**（§18.1 执行件，2026-11-17 补入清单）：workflow/脚本内注释与仓清单（如 `audit-drift.py` 的复杂 tool 白名单）、`ARCHITECTURE.md` / `AGENTS.md` 索引 / `docs/INDEX.md` 的硬编码计数
- 定位改动同时改 `desired-state.json`；`audit-drift.py` 在周检、手动触发与命中 `desired-state.json` 的 PR 上对账（2026-10-30 定稿：远程优先、本地最少化）
- GitHub 仓库描述按 §21 更新；描述本身不属于 `desired-state.json` 定位字段，除非仓库定位也改变，否则不改该台账。
- 版本记录以**条款级日期标注**写在正文本身：节标题或引用块内标「（YYYY-MM-DD 新增 / 定稿 / 修订 / 扩充）」，不另建 CHANGELOG，也不建独立的变更段落。新增小节须带落地日期；既有条款被扩充或改口径时，在标题追加日期或在该节内加留痕引用块，**不改写历史日期**（§18.1 快照）
