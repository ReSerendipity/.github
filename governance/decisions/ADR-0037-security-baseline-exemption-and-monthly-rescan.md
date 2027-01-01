# ADR-0037：安全整改固化——公开仓安全基线、依赖豁免 SOP 与月度全仓复扫 SOP

- **状态**：Accepted
- **日期**：2027-01-01
- **决策者**：Doro（ReSerendipity，账号所有者）——owner 对 04 收尾《治理仓登记提案》回复「同意，按照你的建议」
- **相关**：§22（§22.1 新仓安全基线 / §22.2 依赖豁免 SOP / §22.3 月度复扫 SOP）、§15.3（跨 delivery 通用条款）、§19（Dependabot 与依赖升级处置）、§20（CI 远程化）、`governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md`、`.github/scripts/audit-drift.py`、`.github/scripts/scaffold-repo.sh`、`.github/scripts/check-desired-state.py`、`docs/GOVERNANCE_MAP.md`、ADR-0004 / ADR-0027（私有仓平台能力缺口）、ADR-0029（不拆规范正文）、ADR-0034（登记先例）

## 背景

2027-01-01 ReSerendipity 账号完成 92 仓 GitHub 整改（01 定口径与台账 → A0–A13 并行批次 → 02 分支与 Tag 瘦身 → 03 复扫验收与对比报告）。03 复扫总体结论为**未通过**，暴露了三类需要长期机制补齐的问题：

1. **新公开仓的安全开关没有建仓即开**：2027-01-01 13:57 基线快照中，公开自建活跃 31 仓的 Dependabot 启用 29/31、Code scanning 29/31、Secret scanning 30/31；`Comfy-Cli-Plus` 与 `BookSpine-Wall` 两仓未开（后者 2026-12-31 才由 private 转 public）。A0 事后补开后，Comfy-Cli-Plus 立刻暴露 Dependabot 100 条（critical 4 / high 36 / medium 33 / low 27）与 CodeQL 首扫 4 条 high，BookSpine-Wall 首扫 2 条 high；两仓合计占复扫 Dependabot open critical+high 52 条中的 40 条，并包揽 Code scanning high 全部 6 条。另有 6 个公开仓默认分支无任何保护（02 报告）。开关的事后补开成本远高于建仓即开。
2. **无修复版本告警的豁免没有成文 SOP**：账号已有 `VOSR2-Flash #21`、`SeedVR2-Turbo #240` 两个 pillow 豁免 Issue 范本（固定标题 + 三段正文 + `--ignore-vuln` + `tolerable_risk` + 复审截止），本轮又新增 6 个豁免 Issue；但适用条件、可达性分析、复审/注销规则散落在各仓结果记录里，且出现 `[依赖阻塞]` 跟踪 Issue 被误当作豁免的情况（`Subtitle-Flash #9`，transformers 10 条 high 仍 open）。
3. **没有周期性复扫**：03 是一次性验收，之后无定期按同一 20 列口径回看全部仓库的机制，安全开关、告警存量、开放 PR、分支数可能回退。

## 决策

1. **§22.1 新仓安全基线（公开仓）**：新建公开仓（含私有转公开当日）必须满足 B1 Dependabot alerts、B2 Dependabot security updates、B3 Code scanning default setup（已有 workflow-based `codeql.yml` 分析的仓视为等效启用，不强制改 default setup）、B4 Secret scanning + push protection、B5 默认分支最小保护（禁止 force push `non_fast_forward` 与禁止删除 `deletion`，并按 §2 配齐其它保护），并在建仓后 1 周内复查、留痕（B6）。私有仓在 GitHub Free 套餐下上述开关不可用，列为已知限制，不列入强制项（沿用 ADR-0004 / ADR-0027 平台能力缺口口径）。
2. **§22.2 依赖豁免 SOP（无修复版本）**：仅适用于**无可用修复版本**的 Dependabot 告警（`first_patched_version=null`，或修复版在本仓不可安装并有实测证据）；豁免前必须先做**可达性分析**（仓内检索、调用路径、触发前提、残余风险）。标题固定为 `[依赖豁免] <包> <版本> <CVE>（无修复版本，复审截止 YYYY-MM-DD）`，正文固定三段「豁免对象 / 可达性 / 处置」（模板新增于 `governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md`）；有 `dependency-audit` / pip-audit workflow 的仓须在每条扫到该包的命令加 `--ignore-vuln <CVE>`（无此类 workflow 的不新建，Issue 注明）；Dependabot 告警逐条 `dismissed` 为 `tolerable_risk` 并在 comment 引用 Issue；默认复审截止 3 个月（2027-01-01 建 → 2027-03-31，上游有明确时间点可取更短）；上游发布修复版本后立即升级、移除 `--ignore-vuln` 并关闭豁免 Issue；`[依赖阻塞]` 跟踪 Issue 不算豁免。
3. **§22.3 月度全仓复扫 SOP**：每月一次（至少每季度一次）用与 2027-01-01 基线相同的 20 列口径复扫全部仓库，输出 `复扫-<YYYYMMDD>.csv` + 对比报告；只读；必须盯 T1–T7 阈值（公开活跃仓三项安全开关启用率 100%；Dependabot / Code scanning open critical+high = 0 或全部有豁免 Issue / 风险接受记录；开放 Dependabot PR = 0 且非机器 PR 逐条列示；fork / 归档 / 私有仓按口径单列、不计缺口；公开活跃分支数不异常增长；补充观察项 Secret scanning open=0、豁免未过期、Tag 无未经确认删除）；写明输出位置、owner 负责人与不达标升级路径。把月度复扫接入治理仓定时 workflow 仅列为后续评估项（另立 ADR，本轮不实施）。
4. **执行与载体**：
   - `scaffold-repo.sh` 人工接入清单补公开仓安全开关与 1 周复查条目（只打印提示，不自动调平台写接口）。
   - `audit-drift.py` 对 `public && !archived && !fork` 仓断言 B1 / B2 / B4 与 Code scanning 启用（`default-setup.state=="configured"` 或文件树有 `.github/workflows/codeql.yml`）；令牌读不到的项记 `limited` / `unverified`，不判 DRIFT。
   - `check-desired-state.py` 的 `POLICY_FILES` 增 `governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md`；`desired-state.json` 不加字段（安全开关按 visibility / archived / fork 派生；`GOVERNANCE-EXCLUSIONS.md` 无按仓豁免）。
   - 文档同步：根 README 中英、`governance/README.md`、`docs/INDEX.md`、`docs/GOVERNANCE_MAP.md`、`ARCHITECTURE.md`、`governance/decisions/README.md`、两张 SVG 换版（`readme-govgithub-1-20270101-r2.svg`、`readme-govgithub-3-20270101-r4.svg`）、`local/agents/REVISION_LOG.md`、`local/agents/GOTCHAS.md`。

## 后果

- 新公开仓从建仓起开关即开，避免重演「事后补开 → 100 条告警墙 + 首扫风暴」；周检/月检（`audit-drift.py`）与月度复扫双通道兜底；无修复版本告警有统一、可到期的豁免记录格式；每月有固定复扫口径与验收阈值。
- 代价 / 风险：
  - 新公开仓建仓时多 3 组平台 API 调用与 1 次 1 周复查（人工 / 派单执行）；`audit-drift.py` 新断言依赖令牌可读性（`GOVERNANCE_READ_PAT` 的 Administration 只读），读不到时只能记 `limited`、由月度复扫兜底，不能当通过。
  - 文档同步面较大：ADR 区间、§1–§21→§22（活动文档）、`docs/INDEX.md` 篇数 50/64/71→52/66/73、模板数 15→16、SVG 换版；`check-governance-consistency.sh` 的展示面断言会拦住漏改。
  - 月度复扫 v1 为人工 / agent 派单执行（不引入本地定时任务，§20），自动化需另立 ADR 并先解决跨仓告警读取权限与落盘。
  - 豁免 Issue 若不维护（过期未续期、被 release PR 自动关闭），月度复扫会判不达标，需 owner 按期复审。
- 边界：本 ADR 不含任何远端平台设置变更（6 个存量无保护分支仓、私有仓开关等均不在本次范围）；不改任何项目仓库代码或 `.github/dependabot.yml`。

## 不采用的方案

- **只留本地草稿、不登记治理仓**：违反 ADR-0001 单一事实来源，下次派单 / 换 agent 看不到规则，缺口会回退。
- **把三份草稿放在 `docs/` 或拆成独立政策文件**：`docs/` 是本仓自用文档，账号级规范正文只在 `governance/`；拆文件与 ADR-0029「不整体拆分 §1–§21」相悖。
- **只写 README 一段文字、不改脚本与审计**：回到「靠人记」，Comfy-Cli-Plus / BookSpine-Wall / 6 仓无保护会重演；ADR-0034 的登记先例要求条款、模板 / 脚手架、`audit-drift.py` 与文档同步。
- **给 `desired-state.json` 加 `security_baseline` 字段**：与实时 API 真值重复，还要改 `check-desired-state.py` schema 并逐仓填写；安全开关对 `public && !archived && !fork` 是统一要求，直接派生断言即可。
- **让 `scaffold-repo.sh` 自动调平台写接口**：改变脚本「只建本地骨架、`--create-remote` 才建远端」的边界，且需要令牌与幂等设计；先用「清单 + 精确命令 + 一周复查」成本最低。
- **本轮直接把月度复扫接进 `drift-audit.yml` 月检档**：Actions 默认 `GITHUB_TOKEN` 不能跨仓读 Dependabot / Code scanning alerts，`GOVERNANCE_READ_PAT` 当前最小权限是否可读未实测，且输出落盘方式未定；应先写 SOP 与月度人工复扫，再另立 ADR 自动化。
- **拆成 3 篇 ADR（0037 / 0038 / 0039）**：三件事同属一次整改收尾、同一日期与决策者、共用 §22 与同一批文档同步；1 篇总 ADR 更易索引（若后续需要可另立 ADR 细化）。
