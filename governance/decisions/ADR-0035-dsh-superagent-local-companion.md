# ADR-0035：`dsh-superagent-Local` 私有本地资产备份仓登记

- **状态**：Accepted
- **日期**：2027-01-01
- **决策者**：Doro（ReSerendipity，账号所有者）——指令「同意」批准「新建私有 `dsh-superagent-Local` 并补治理登记」方案
- **相关**：§1（命名）、§4（命名台账）、§7.1（AGENTS.md 不入库）、§10（私有资产备份仓本地上下文例外）、§11.1（dependabot 豁免）、§11.2（`ARCHITECTURE.md` 豁免）、§15（两轴分档）、§12.5；ADR-0017、ADR-0018、ADR-0019、ADR-0028、ADR-0034

## 背景

`dsh-superagent` 公开仓计划迁移到另一台电脑使用、并可能删除本机工作副本。删除前核对发现该工作副本中有 5 类被 `.gitignore` 忽略、远端未备份的本地内容：

| 本地路径 | 说明 | 性质 |
|---|---|---|
| `AGENTS.md` | 根本地契约（governance:agents-local v2），明确「仅本地保留：不入库、不推送」 | 文本 |
| `local/README.internal.md` | 对内维护说明 | 文本 |
| `local/review-2026-11-12.md` | 2026-11-12 深度审查报告（基线 v0.2.7） | 文本 |
| `local/agents/.ledger-baseline.json` | 台账门禁基线 | 文本 |
| `local/fr5-electron/`（9 个文件） | FR5 面板验证试验件（脚本 + 4 张 PNG 截图） | 文本 + 二进制 |

按 §7.1 与 ADR-0019，这些本地上下文不进入公开仓；账号已有 `SpiritPal-Local`、`Image-DuoModel-Local`、`MiniMax-H3-Lite-Local` 三个私有资产备份仓的先例（`overlay/` 镜像路径 + 合并脚本 + 只增不删）。2027-01-01 在 owner 授权下已创建私有仓 `ReSerendipity/dsh-superagent-Local`（main `e12ec34`），13 个文件按公开仓相对路径放入 `overlay/`，并附 `merge.ps1` / `merge.sh`、`OVERLAY-MANIFEST.md`、`LOCAL-LIFECYCLE.md`、`.editorconfig`、`.gitattributes`、`.github/CODEOWNERS`。已用「全新 clone 公开仓 + clone 本仓 + 运行 `merge.ps1`」验证：13/13 文件与源工作副本逐字节一致，公开仓 `git status --short` 保持洁净（重复合并在 `merge-backups/` 备份被覆盖文件，不做镜像删除）。

## 决策

1. **按命名例外登记 `dsh-superagent-Local`**：`naming_class: exception`，`naming_reason: 上游生态名派生（继承 \`dsh-superagent\`，ADR-0017 / ADR-0035）`。沿用 ADR-0018 对 `dsh-superagent-archive` 的派生例外做法，不新造豁免口径。
2. **`desired-state.json` 定位**：`private / tool / none / maintenance / risk=[] / backup: github-only`，并登记 `tracked_agents_allow: ["overlay/AGENTS.md", "overlay/local/"]`（§10 私有资产备份仓的本地上下文例外）。
3. **仓库边界**：`overlay/` 只镜像公开仓忽略的本地内容；不复制公开仓已 tracked 的 `local/agents/GOTCHAS.md` / `REVISION_LOG.md`，不复制可重建的 `node_modules/`（约 150 MB，`pnpm install` 重建）。
4. **计数同步（2027-01-01）**：台账 85 → **86 仓**、登记仓 74 → **75**（例外名 13 → **14** + Train Case 61 不变），私有仓 35 → **36**、tool 33 → **34**、maintenance 21 → **22**；公开 50、active 40、archived 24、backup 11 及其余 delivery 计数不变。§11.1 私有 dependabot 豁免 14 → **15 仓**；§11.2 `ARCHITECTURE.md` 豁免 19 → **20 仓**；`EXCLUDED_FROM_RELEASE_STANDARD` 73 → **74 项**；根 README 中英 / 徽章 / 两张 SVG（`readme-govgithub-1-20270101-r1.svg`、`readme-govgithub-3-20270101-r2.svg`）/ `ARCHITECTURE.md` / `governance/README.md` / `GOVERNANCE-EXCLUSIONS.md` / `docs/INDEX.md` 同步。
5. **不解除公开仓 `.gitignore`**：不把 `AGENTS.md` 或 `local/` 推入公开仓 `dsh-superagent`，公开仓只保留已入库的两份 `local/agents/` 台账；本 ADR 不授权删除任何本地目录（删除由 owner 自行决定）。

## 后果

- 另一台电脑克隆公开仓与私有仓、运行合并脚本并 `pnpm install` 后即可恢复完整本地工作副本；本机删除 `dsh-superagent` 目录不再造成本地上下文丢失。
- §10 私有资产备份仓本地上下文例外登记由 2 行扩至 3 行（`MiniMax-H3-Lite-Local`、`SpiritPal-Local`、`dsh-superagent-Local`）；其余私有仓未登记 `tracked_agents_allow` 的仍按 §7.1 判红。
- 新仓由 `audit-drift.py` 按 `private / tool / maintenance` 期望状态纳入周检；描述按 §21 双语格式写入，`CODEOWNERS` 与 `.editorconfig` 按 §12.5 通用工程件齐备。
- 本仓为快照式备份：本地上下文后续变化时需人工更新 `overlay/` 并提交，不会与公开仓自动同步。

## 不采用的方案

- **解除公开仓 `.gitignore` 直接推 `AGENTS.md` 与 `local/` 到公开仓**：违反该仓 `AGENTS.md` 自述「仅本地保留：不入库、不推送」与 §7.1，且把本地维护上下文暴露到公开面。
- **放进已有私有仓 `Agent-Knowledge`**：该仓定位是跨项目通用 AI 开发资产备份，不承载单仓本地工作副本；账号已有 `*-Local` 配套仓惯例，不混用。
- **只在本机打包压缩包、不上远端**：本机目录删除后即丢失，也无法服务另一台电脑，不解决迁移目标。
