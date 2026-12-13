# ADR-0027：可见性变更守卫与私有仓密钥扫描缺口

- **状态**：Accepted
- **日期**：2026-12-13
- **决策者**：Doro（ReSerendipity，账号所有者）——2026-12-13 指示「解决残留的问题」
- **相关**：§6（平台动作顺序）、§3（密钥备份）、§20（CI 远程化）、`GOVERNANCE-EXCLUSIONS.md` §零、ADR-0004（Free 平台能力缺口）、ADR-0026（同日对账批次）

## 背景

2026-12-13 审查把「明文口令保险库」列为 P2 安全复核项：`KeyBackup-Passwords` 与 10 个 `*-KeyBackup` 仓以明文存放恢复口令，风险口径是「账号失守 = 加密失效」。同日实地复核暴露两个新事实：

1. **平台层没有兜底**：`PATCH /repos/ReSerendipity/KeyBackup-Passwords` 申请开启 `secret_scanning` / `secret_scanning_push_protection` 返回 422 `Secret scanning is not available for this repository`。私有仓在 Free 计划下既无 secret scanning，也无 push protection，GitHub 不会拦住新口令进入明文文件。
2. **可见性翻转不可逆且无触发器**：`DormitoryNotes` 于 2026-12-12 转公开并重写历史（描述原文 `history scrubbed 2026-12-12`），说明「可见性变更」是现实风险而非假设。GitHub 不提供「仓库可见性变更」的 webhook/Actions 触发器，唯一的发现手段是轮询；原 drift-audit 为周检，最坏 7 天后才知道。

## 决策

1. **§6 增「可见性变更是不可逆平台动作」**：`private → public` 须 owner 明确二次确认；提交前用 `git log --all --diff-filter=A` 自查是否曾入库口令 / 密钥 / 内网地址；变更后 24 小时内复核可见性与保护项。`KeyBackup-Passwords` 与各 `-KeyBackup` 仓列为「永不转公开」。
2. **drift-audit 加日检档**：`schedule` 在保留周一 / 每月 1 日的基础上增加每日 04:00 UTC，把可见性漂移的发现窗口从 7 天压到 1 天。公开仓走免费额度；私有仓由已配置的只读 `GOVERNANCE_READ_PAT` 覆盖。
3. **不擅自加密化保险库**：加密包必须另存一份主口令才能防单点丢失，等于把同一风险换位置；`age` / `gpg` 每次取用要交互，破坏「clone 即用」的既定工作流。改为在 `KeyBackup-Passwords` 的 README 如实记录平台缺口与补偿控制，加密形态若变更须另立 ADR。
4. **补偿控制落文档而非空喊**：`GOVERNANCE-EXCLUSIONS.md` §零 记录实测 422 与「仅账号控制」的结论，避免后来者误以为有平台防护。

## 后果

- 每日全量审计增加 Actions 次数（公开仓免费、单次约 30s）；私有仓覆盖依赖 Secret 是否仍有效，令牌过期会让对应项退回 `UNVERIFIABLE`，不判红但也不构成证据。
- 明文形态的风险没有降低，只是被准确记录 + 用更短的轮询窗口 + 二次确认纪律约束。真正降低风险只有三条路：强 2FA（已具备前提）、最小 scope 令牌、或把口令迁出仓库改由密码管理器持有（会失去「clone 即用」，本 ADR 不采纳）。
- 同日另有 `Layered-Compact` 的 `quality-gate` 复位工作（mypy 配置编码、CLI UTF-8 输出、测试对宿主环境的硬依赖），与本 ADR 无耦合，单独在子仓留痕。
