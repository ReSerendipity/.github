# ADR-0040：登记投稿作品仓 `snow-lantern`（命名例外 / 私有 content / maintenance）

- **状态**：Accepted
- **日期**：2027-01-02
- **决策者**：Doro（ReSerendipity，账号所有者）—— owner 确认《雪夜掌灯人》投稿作品已定稿静止，继续完成入账
- **相关**：§1 / §4（命名例外）、§12.5（通用工程件）、§15（治理分档）、§21（仓库描述）、§11.1 / §11.2、ADR-0019、ADR-0038（注明 `snow-lantern` 由各自批次处理）

## 背景

`snow-lantern`（《雪夜掌灯人》）是 TRAE 社区「圣诞一起 VibeCoding」投稿作品：北欧剪纸木刻版画风格的 3D 纸雕立体书互动页，含正式版单文件 `dist/index.html`（约 292 KB，零外链）、源码、构建/测试工具与投稿交付物料。仓库现状（2027-01-02 回读）：

- `private`、非 fork、非 archived，默认分支 `main`，唯一提交 `19d0422`（2027-01-01T13:19:44Z，作者 `Doro <259081123+ReSerendipity@users.noreply.github.com>`）；创建后未再推送，owner 确认作品已定稿静止。
- 仓库体积约 542 MiB（GitHub API `size` 555452 KB），tracked 文件 1536 个（含 `deliverables/` 交付截图与投稿物料、`cinematic/` 历史样张、`nordic/` 正式版源码、`src/`、`tools/`）。
- 无 `package.json` / `pyproject.toml` / `requirements*` / `Cargo.toml` 等依赖清单；`tools/*.mjs` 直接驱动本机 Edge headless CDP，`build.py` 使用 Python 标准库。
- 缺 §12.5 通用工程件 `.editorconfig` 与 `.github/CODEOWNERS`；仓库描述仅中文（缺 `| English` 双语分隔），`delete_branch_on_merge=false`。
- 该仓自创建起未登记进 `desired-state.json`，`audit-drift.py` 报「未登记」；ADR-0038 已注明 `snow-lantern` 等其他未登记仓由各自批次处理。

## 决策

1. **入账定位**：新增 `snow-lantern` 至 `governance/desired-state.json`：`private / content / maintenance / distribution=none / risk=[] / backup=github-only`。
   - `delivery=content`：TRAE 社区投稿的互动作品（单页互动绘本 + 源码 / 测试 / 投稿物料），无 release / service 发布链，也不是面向复用的工具；
   - `lifecycle=maintenance`：owner 确认作品已定稿静止（不再新增功能，`allow_new_features=false`，按月度审计）；不归档，保留安全修复与后续可维护性。
2. **登记命名例外**：`naming_class=exception`，`naming_reason="作品代号全小写连字符（《雪夜掌灯人》/ snow-lantern，§1 例外）"`；不采用远程改名为 `Snow-Lantern`——作品名、投稿物料与体验链接均已按 `snow-lantern` 定稿，避免改写静止仓库的发布标识与外部引用。
3. **计数同步**：台账 **87 → 88 仓**；登记仓 **76 → 77**（例外名 **14 → 15** + Train Case **62** 不变）；私有仓 **36 → 37**、maintenance **22 → 23**、content **16 → 17**；备份仓 11、release 12、public 51、active 41、archived 24、tool 35、service 11、library 1、policy 1 不变；§11.1 私有 dependabot 豁免 **15 → 16 仓**、§11.2 `ARCHITECTURE.md` 豁免 **20 → 21 仓**、`EXCLUDED_FROM_RELEASE_STANDARD` **75 → 76 项**（88 − 12）、`EXCLUDED_FROM_REGISTRY` 11 项不变；§4 由 `regen-inventory.py --write` 回填；根 README 中英 / 徽章、`governance/README.md`、`docs/INDEX.md`、`ARCHITECTURE.md` 与两张 SVG 换版（`readme-govgithub-1-20270102-r3.svg`、`readme-govgithub-3-20270102-r2.svg`，删除旧版）同步。
4. **仓库合规补齐（同批）**：按 §21 将仓库描述更新为双语（`中文 | English`，≤350 字符）；按平台默认口径 PATCH `delete_branch_on_merge=true`（私有仓 `allow_auto_merge` 仍属 Free 计划限制，不改）；按 §12.5 用 GitHub Git Data API 单提交补齐 `.editorconfig`（`editorconfig.template` 正文）与 `.github/CODEOWNERS`（`CODEOWNERS.template` 的 `<Repo-Name>` 替换为 `snow-lantern`），提交身份用本人 noreply 并带 `Signed-off-by`；不修改 README / 源码 / 测试 / 交付物，不更改可见性或归档状态。
5. **豁免登记**：`GOVERNANCE-EXCLUSIONS.md` §11.1 增补 `snow-lantern`（私有仓、无依赖清单、`tools/*.mjs` 仅调用本机 Edge CDP，无自动依赖发现；解除条件：引入依赖清单后配置 dependabot 或人工季度审计）；§11.2 增补 `snow-lantern`（`content` 仓、单页互动作品，无独立多组件，不建 `ARCHITECTURE.md`）。
6. **范围**：本批只做入账、合规补齐与豁免登记；不改作品内容与部署站（`traesite.cn` 体验站），不归档、不改可见性、不新建 release。

## 后果

- 账号审计恢复 clean（88 仓全部登记，`snow-lantern` 不再报未登记），命名例外 15 个；该仓适用 `content` 条款（§1/§2/§7/§8/§9/§12/§13）与 maintenance 月度审计口径。
- `snow-lantern` 仓库新增 1 个治理提交（`.editorconfig` + `.github/CODEOWNERS`），描述变为中英双语，`delete_branch_on_merge=true`；作品本体与静态发布不受影响。
- `snow-lantern` 成为继 `TraeXmasTree` 之后第二个 TRAE 活动作品登记仓，且是首个全小写作品代号命名例外；后续若品牌定名变更，另立 ADR 撤销例外并走 §6 改名。
- 本批新增/修改需维持 `/snow-lantern` 在 `EXCLUDED_FROM_RELEASE_STANDARD` 与 §11 豁免表的同步（`check-governance-consistency.sh` 会校验）。

## 不采用的方案

- **远程改名为 `Snow-Lantern`**：投稿物料、体验站与外部链接都按 `snow-lantern` 定稿，改名需平台写操作并改仓库标识；按 §4 先落命名例外更符合「静止仓库不改名」的处置。
- **归为 `service` / `tool` + `active`**：作品已定稿静止、无在线服务部署（GitHub Pages 外链在 traesite.cn）也无工具分发链；归 `content` + `maintenance` 更准确地反映定位与审计频率。
- **直接 `archived`**：owner 只说仓库静止，未要求只读归档；maintenance 仍允许安全修复与月度审计，保留可恢复性。
- **先入账、漂移留待以后修**：`audit-drift.py` 会对非归档非 fork 仓校验必需文件、描述与 `delete_branch_on_merge`，留缺只会把漂移带到周检；同批补齐更省成本。
- **把 `snow-lantern` 也当作 backup 或单独建豁免**：它是完整作品仓而非密钥/资产备份，不满足 `delivery=backup` 语义；按普通 content 仓登记，仅按 §11.1 / §11.2 登记分档豁免。
