# ADR-0038：固定 Whale 发布中转仓 `Whale-Relay` 入账并清空已删临时中转仓

- **状态**：Accepted
- **日期**：2027-01-02
- **决策者**：Doro（ReSerendipity，账号所有者）——owner 删除全部 6 个一次性中转仓后指示「固定一个」中转仓复用
- **相关**：§4（台账）、§12（待删除仓）、§15（治理分档）、ADR-0024（`pending_delete` 机制）、ADR-0033 / ADR-0036（Whale 临时中转仓先例）、`GOVERNANCE-EXCLUSIONS.md` §十一 / §十二

## 背景

Whale 是单文件 HTML 视觉小说（`dist-single/index.html` 约 41.8 MB，`gzip -9n` 后约 30.4 MB）。部署服务器在本机 22 端口不可达，只能走云助手 `ops/ecs-run.sh put-url`（`put` 单次 ≤900 KB 装不下）；服务器经 `gh-proxy.com` 匿名拉 GitHub raw 分片，因此发布物必须临时放到一个公开可读的 GitHub 仓库。

2026-12-31～2027-01-01 期间，每次上线都新建一个一次性私有中转仓 `whale-rel-<日期>[-<版本>]`，共 6 个：

| 仓名 | 创建（UTC） | 入账状态 |
|---|---|---|
| `whale-rel-20261231` | 2026-12-31T10:17:34Z | 在 `pending_delete`（ADR-0036） |
| `whale-rel-20261231-flip` | 2026-12-31T10:57:56Z | 在 `pending_delete`（ADR-0036） |
| `whale-rel-20261231-landscape` | 2026-12-31T14:49:33Z | 在 `pending_delete`（ADR-0036） |
| `whale-rel-20270101-v2` | 2027-01-01T12:05:40Z | 未入账（当日漂移） |
| `whale-rel-20270101-perf` | 2027-01-01T13:43:15Z | 未入账（当日漂移） |
| `whale-rel-20270101-dossier` | 2027-01-01T14:37:58Z | 未入账（当日漂移） |

2027-01-02 owner 手动删除全部 6 个仓库（逐一 `gh api repos/ReSerendipity/<名>` 回读 404），并指示后续固定一个中转仓复用、不再每次新建。删除后 `desired-state.pending_delete` 仍含 3 项，full 模式 `check-governance-consistency.sh` 报「pending_delete 在远端已不存在（404）」gap，须按 §12 约束 3 同批清空。

## 决策

1. **清空 `pending_delete`**：按 §12 约束 3，同一批从 `desired-state.json.pending_delete`、`check-repo-registry.sh` 与 `check-release-standard.sh` 的 `PENDING_DELETE` 清空 3 项，`GOVERNANCE-EXCLUSIONS.md` §十二 清单删表并记为已清空；另 3 个 `whale-rel-20270101-*` 从未入账，仅记入已清空记录。
2. **新登记固定中转仓 `Whale-Relay`**（Train Case 合规名，不设命名例外）：`private / tool / maintenance / distribution=none / backup=github-only / risk=[]`。用 `scaffold-repo.sh Whale-Relay --private --delivery tool --create-remote` 生成合规骨架（`.editorconfig`、`.github/CODEOWNERS`、`docs/agent-contract.md`、`.githooks` 等）并推送；平台设置 `delete_branch_on_merge=true`（私有仓 `allow_auto_merge` 仍属平台缺口，不改）。
3. **登记同步**：`desired-state.json` 增 `Whale-Relay` 条目（置于 `Whale` 之后）→ 台账 **86 → 87 仓**、登记仓 **75 → 76**（例外名 14 + Train Case **62**）、备份仓 11 不变；private **35 → 36**、maintenance **21 → 22**、tool **34 → 35**；`GOVERNANCE-EXCLUSIONS.md` §11.1 私有 dependabot 豁免 **14 → 15 仓**、§11.2 `ARCHITECTURE.md` 豁免 **19 → 20 仓**、`EXCLUDED_FROM_RELEASE_STANDARD` **74 → 75**；§4 由 `regen-inventory.py --write` 回填；根 README 中英 / 徽章、`governance/README.md`、`docs/INDEX.md`、`ARCHITECTURE.md` 与两张 SVG（`readme-govgithub-1-20270102-r1.svg`、`readme-govgithub-3-20270102-r1.svg`）同步。
4. **`Whale-Relay` 使用规约**（写入该仓 README）：`main` 仅放说明与治理工程件；发布分片走 `release` 分支（每次发布用新的孤儿提交 force-push，发布后删除该分支）；发布窗口内临时 PATCH 为公开（供 `gh-proxy.com` 匿名拉 `raw.githubusercontent.com` 分片），完成后立即清空并 PATCH 回 private 并回读确认；本仓常驻，不删除、不改名；不再新建一次性中转仓。

## 后果

- 后续 Whale 发布不再产生新的 `whale-rel-*` 一次性仓库；账号固定多 1 个私有维护仓（私有仓配额 +1），需要长期持有并按 maintenance 月检。
- 发布链路不变：gzip → 4 片 → `release` 分支（钉死 commit SHA）→ 服务器经 gh-proxy 并行拉片 → 逐片 SHA-256 → `cat` 拼接 → `gzip -t` / `gzip -dc` 整包复核 → 原子 `mv` 上线 → 收尾转回 private。
- 风险：中转窗口内仓库需临时公开（仅含发布分片与 README）；SOP 要求收尾必须回读 `private=true`，失败时先转回 private。
- `pending_delete` 清空后，full 模式不再因这 3 项报 gap；`snow-lantern` 等其他未登记仓由各自批次处理，不在本 ADR 范围。

## 不采用的方案

- **继续每次新建一次性中转仓、用后手动删除**：会持续产生未登记漂移与残留空私有仓，且当前 token 无 `delete_repo` 权限，已由 owner 否决。
- **复用 Whale 主仓当中转**：主仓私有，gh-proxy 匿名拉不到；临时公开主仓会暴露源码与历史，不可接受。
- **回到 gist 或自建直链通道**：历史已证本机 `api.github.com` 走本地加速器 401/502、大包 POST 被重置（且 `--retry` 曾产生残留 gist）；不引入外部依赖。
- **把 `Whale-Relay` 登记为命名例外**：`Whale-Relay` 由两个首字母大写单词加短横线组成，符合 §1 Train Case，无需例外。
