# ADR-0033：Whale 临时部署中转仓入 `pending_delete` 与已删 `soda-shop` 清空

- **状态**：Accepted
- **日期**：2026-12-30
- **决策者**：Doro（ReSerendipity，账号所有者）——owner 指示按 2026-12-30 全仓审查修复清单「逐个执行」
- **相关**：§12（待删除仓）、ADR-0024（`pending_delete` 机制）、ADR-0032（`soda-shop` 并入与置 `pending_delete`）、`GOVERNANCE-EXCLUSIONS.md` §十二、`local/agents/GOTCHAS.md` #96 / #97、REVISION_LOG v2.25

## 背景

Whale 作品 2026-12-29～30 部署期间，远端新建了 4 个一次性 private 部署 / 中转仓，均未登记进 `desired-state.json`，也未列入 `pending_delete`：

| 仓名 | 创建（UTC） | 远端描述（自述） |
|---|---|---|
| `whale-deploy-tmp-20261229` | 2026-12-29T06:03:55Z | `temporary deployment transfer, safe to delete` |
| `whale-bgm-tmp-20261229` | 2026-12-29T06:25:19Z | `temporary transfer repo for whale bgm v3 deploy` |
| `whale-deploy-v4-20261229` | 2026-12-29T11:26:56Z | `temporary deploy staging for Whale v4 BGM; safe to delete` |
| `whale-deploy-20261230-askfilter` | 2026-12-30T11:47:41Z | `Temporary Whale single-file deploy relay (ask filter patch 2026-12-30); make private after deploy` |

后果：`drift-audit.yml` 在 2026-12-29 11:49Z 与 2026-12-30 11:25Z 两次 schedule 均失败（当日未登记仓 3 个，rc=1；第 4 个建于 12-30 11:47Z，晚于当次审计）；全量 `check-governance-consistency.sh` rc=1。公开模式与 push CI 为绿，是因为 4 仓均为私有、默认令牌不可见。

同时，2026-12-30 回读发现 `soda-shop` 远端已删除（`gh api repos/ReSerendipity/soda-shop` 返回 404，`gh repo list` 无此仓），但按 ADR-0032 置入的 `pending_delete` 仍留在 `desired-state.json`、两个脚本与 §十二 清单里，违反 §12 约束 3「删后同批清空」。

## 决策

1. **4 个 Whale 临时部署 / 中转仓列入 `pending_delete`**（不登记、不计入 85 仓）：`whale-bgm-tmp-20261229`、`whale-deploy-tmp-20261229`、`whale-deploy-v4-20261229`、`whale-deploy-20261230-askfilter`。`desired-state.json.pending_delete`、`check-repo-registry.sh` 与 `check-release-standard.sh` 的 `PENDING_DELETE`、`GOVERNANCE-EXCLUSIONS.md` §十二 清单四处同步；远端删除回读 404 后按 §12 约束 3 清空。
2. **清空已删 `soda-shop`**：按 §12 约束 3 从 `desired-state.json.pending_delete`、两个脚本的 `PENDING_DELETE` 与 §十二 清单同批移除；ADR-0032 的工程整合结论不受影响。
3. **台账口径不变**：85 仓（登记 74 = 例外名 13 + Train Case 61，备份仓 11），public 49 / private 36，active 39 / maintenance 22 / archived 24。
4. **门禁补强**：`check-governance-consistency.sh` 在 full 模式新增「`pending_delete` 名已不在远端（404）→ gap」断言，删后未清不再无感。

## 后果

- 全量 `check-governance-consistency.sh` 恢复 clean；`drift-audit.yml` 下一次 schedule 不再把这 4 个仓报为未登记漂移（被 `pending_delete` 豁免）。
- 代价 / 风险：4 个临时仓在删除前仍占用私有仓配额、需占用 owner 的清理精力；若 `whale-deploy-20261230-askfilter` 仍在部署窗口内使用，须先确认不再使用再删仓。
- 边界：本 ADR 不删除任何远端仓、不改动 Whale 产品仓代码，仅调整治理台账与文档；删仓属 owner 权限的不可逆平台动作，另行执行并回读 404。

## 不采用的方案

- **把 4 个临时仓补登记为正式自有仓**：内容为一次性部署中转，无发布链、无治理职责，不符合 §4 台账口径，删除时还要再走撤销登记。
- **本批直接删仓**：删除为不可逆平台动作，当前令牌未必具备 `delete_repo` scope（GOTCHAS #91），且 `whale-deploy-20261230-askfilter` 刚创建、仍在部署窗口内。
- **保留 `soda-shop` 在 `pending_delete` 中**：违反 §12 约束 3，名单与远端长期不一致。
