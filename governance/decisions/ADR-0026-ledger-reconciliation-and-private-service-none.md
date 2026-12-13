# ADR-0026：2026-12-13 台账对账、私有 service 演进期豁免与 audit-drift 判定修正

- **状态**：Accepted
- **日期**：2026-12-13
- **决策者**：Doro（ReSerendipity，账号所有者）——2026-12-13 指示「审查这个项目」「逐个执行任务」
- **相关**：§1（命名）、§4（命名台账）、§15.3 / §15.6（两轴分档与仓定位）、§19.2（allow_auto_merge 平台事实）、ADR-0006（两轴模型）、ADR-0025（上一轮补登记）

## 背景

2026-12-13 对 `ReSerendipity/.github` 做只读审查，发现台账与现网存在 5 项失真，且 CI 的「Repository registry」自 2026-12-03 起常红：

1. `TTS-Turbo`：2026-12-03 的改名只落在文档，远程仓名仍为 `TTS-MultiModel`（备份仓亦为 `TTS-MultiModel-KeyBackup`）。
2. `ComfyUI-Experiment-Toolbox`：远程已于 2026-12-09 改名为 `ComfyUI-Exp`。
3. `whalemate`：远程已于 2026-12 改名为 `Eirlys`（private / tool）。
4. `AI-Girls-Anime`：2026-12-07 新建（private / content），未登记。
5. `DormitoryNotes`：已由 private 转 public，且无部署目标；台账仍记 `service / none`，`check-desired-state.py` 因此判红（`requires_distribution` 但仅 `none`）。

同期 `audit-drift.py` 暴露三处判定缺陷与一处盲区：按期望 `visibility` 判断是否要求保护（public 仓按 private 跳过）、ruleset 按名字而非规则集合判定（`.github` 的等价 ruleset 被误报缺失）、远程改名后旧名 PASS / 新名「未登记」、`allow_auto_merge` 无断言。

## 决策

1. **以远程事实为准对账**（文档与 `desired-state.json` 同批改）：
   - `TTS-Turbo` → `TTS-MultiModel`（含 2 个复用工作流调用点；放弃未落地的改名）；
   - `ComfyUI-Experiment-Toolbox` → `ComfyUI-Exp`；
   - `whalemate` → `Eirlys`（保留在 §4 例外名表）；
   - 新增 `AI-Girls-Anime`：`private / content / active / none`；
   - `DormitoryNotes`：`visibility=public`，`delivery` 由 `service` 校正为 `tool`（无部署目标，单页 HTML + 原生 JS）。
   - 计数：§4 62 → 63 行（例外名 12 不变，Train Case 50 → 51），合计 72 → 73 仓；active 39 → 40；tool 30 → 31、service 12 → 11、content 7 → 8。
2. **私有 service 演进期豁免**：`delivery=service` 且 `visibility=private` 时允许 `distribution=["none"]`，不触发 §10 部署/回滚子集；转 public 前必须在同批次补部署目标（`pages` / `direct-ssh` 等）或改判 delivery。`check-desired-state.py` 编码该例外；公开仓 `service + none` 仍判红。`Object-Atlas` 按此保留 `service`，不强行改档。
3. **`allow_auto_merge` 入声明式期望**：`desired-state.json` 的 `defaults` 增 `allow_auto_merge: true`；`audit-drift.py` 对公开仓断言，私有仓按 §19.2 平台缺口不判欠账。
4. **audit-drift 判定修正**：保护要求改按**实际 visibility**；ruleset 存在性改按规则集合（`deletion` / `non_fast_forward` / `pull_request` / `required_status_checks`）判定，名字只作展示；远程改名按 repo `id` 归并，旧名不再 PASS；补 `allow_auto_merge` 断言与夹具测试。
5. **同步载体**：§4、§15.3 / §15.5 / §15.6、`governance/README.md`、根 `README.md`、`GOVERNANCE-EXCLUSIONS.md`、`docs/INDEX.md`、`ARCHITECTURE.md`、两份校验脚本、`check-desired-state.py`、`audit-drift.py`、`docs/GOVERNANCE_MAP.md` 与本 ADR 同批更新。

## 后果

- 远端 73 仓与 `desired-state.json` 73 条零差额；`check-repo-registry.sh`、`check-governance-consistency.sh`、`check-desired-state.py` 应全绿，CI「Repository registry」恢复。
- `DormitoryNotes` 转公开后必须自配 `.github/dependabot.yml`、`SECURITY.md`、`CODE_OF_CONDUCT.md`，并由 `audit-drift.py` 按公开仓基线校验；不再适用 §11.1 私有仓豁免。
- `Layered-Compact` 当日 `quality-gate` 为红（近 8 次全失败、无近 60 天成功检查），ruleset 只落三项核心规则、required check 暂缓绑定；同日已由 ADR-0027 后续批次复位 CI 并补绑，白名单清空。
- `TTS-MultiModel` 的备份仓名 `TTS-MultiModel-KeyBackup` 与主仓名一致，无需再改；若未来再次改名，须先改远程、再改台账，避免反向漂移。
- 本轮为治理仓自身修复；下游仓只同步复用工作流 pin（其中 ReSerendipity 含 README featured 链接修正），未改业务代码；平台设置与文件补齐另行执行并逐一回读验证。
