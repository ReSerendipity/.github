# ADR-0030：DCO 本地 commit-msg 强制钩子

- **状态**：Accepted
- **日期**：2026-12-29
- **决策者**：Doro（ReSerendipity，账号所有者）——2026-12-29 批准 AIGC 目录治理审查整改执行；本 ADR 为执行期对该口径变更的正式留痕
- **相关**：§17.2（分批提交）、§2 / ADR-0004（私有仓本地替代控制）、`CONTRIBUTING.md`（DCO）、`.github/scripts/check-signoff.sh`、`.github/workflows/dco-signoff.yml`、GOTCHAS #86 / #87、REVISION_LOG v2.17

## 背景

既有治理体系的本地钩子只有 `pre-push`（阻止删除 / 非快进推送 `main`，以及 `check-ledger-append.ps1` 台账闸，见 ADR-0004 与 §7.4），**`commit-msg` 环节为空**。DCO 的强制此前依赖两处：§17.2 与 `CONTRIBUTING.md` 的文字要求（`git commit -s`），以及 CI 侧的 `dco-signoff.yml` 复用工作流；但调用方大多未接入，已接入的 `Prompt-Library` 也只配 `workflow_dispatch`（未启用自动触发）。

AIGC 8 仓审查实测出 43 笔历史缺 `Signed-off-by` 的提交，均在 2026-11 之后。机制性成因是：**不带 `-s` 的 `git commit` 可直接成功，直推 `main` 亦无本地拦截**；CI 未启用自动触发时缺签完全不可见。按 ADR-0004 的「私有仓 Free 计划无服务器侧保护，以本地控制替代」同一逻辑，DCO 也应在提交阶段有可执行载体，而不只靠约定与事后 CI。

## 决策

1. **新增权威模板** `.github/scripts/templates/commit-msg`（POSIX sh）：与 `.github/scripts/check-signoff.sh` 使用同一 `Signed-off-by: <非空>` 判定口径；取不到消息文件则 fail-closed；跳过 git 自动生成的 merge 提交（与 `--no-merges` 一致）；沿用 `SKIP_GOVERNANCE_HOOKS=1` 逃生阀。
2. **新增批量安装器** `.github/scripts/install-dco-hook.sh <repo-root> [...]`：自动解析目标仓 `core.hooksPath`（未设则设 `.githooks`），只接管 `commit-msg`、不触碰任何 `pre-push`，已有非同版钩子先备份 `.bak-*`。
3. **新仓脚手架** `.github/scripts/scaffold-repo.sh` 同步生成 `.githooks/commit-msg`（含可执行位与 `--create-remote` 暂存清单），使新仓开箱即带本地 DCO 门禁。
4. **§17.2 追加载体说明**：明确本地 `commit-msg` 钩子拒绝缺签提交、逃生阀仅限授权排障；`README.md` 中英、`CONTRIBUTING.md` 同步。硬约束本身（「必须 `git commit -s`，身份用 noreply」）未改写。
5. **治理仓 + AIGC 8 仓全量安装**（9/9），并按各仓信息流分流：`.githooks` 组 5 仓入库，`local/hooks` 组随 `/local/*` 仅本地生效；本 ADR 不追溯改写历史缺签提交，也不擅自启用各仓 CI 自动触发。

## 后果

- 正例 / 负例 / 逃生阀 / fail-closed / 自动 merge 跳过五类场景在临时仓与真实 9 仓均实测通过；此后本机缺签提交在 `commit` 阶段即被拒绝。
- 代价：本地钩子依赖安装态，换克隆或新机须重跑 `install-dco-hook.sh`（或由脚手架生成）；逃生阀与 `pre-push` 共享 `SKIP_GOVERNANCE_HOOKS=1`，需按 §17.2/§17.3 纪律约束使用；部分仓的钩子文件入库、部分仅本地，属于既有 `.githooks` 与 `local/hooks` 两形态的延续，不是第二份规范正文。
- 规范正文与索引同步：§17.2、`README.md`、`CONTRIBUTING.md`、`governance/decisions/README.md`、`docs/INDEX.md`；台账记 GOTCHAS #86 / #87、REVISION_LOG v2.17。

## 不采用的方案

- **只依赖 CI 自动触发**：私有仓 Free 计划的服务器侧保护不可用（ADR-0004），且调用方需逐仓开 `pull_request` / `push`；事后标红不能阻止本地误提交，本次不擅自启用自动触发，留作单独决定。
- **升级 GitHub Pro 以启用 ruleset / commit 签名保护**：ADR-0004 已裁决不为一年的订阅成本改变账号模型，本 ADR 沿用该裁决。
- **追溯改写 43 笔历史缺签提交**：§17.2 禁止改写已推送的提交，且多为旧批次历史；新提交起严格执行即可。
