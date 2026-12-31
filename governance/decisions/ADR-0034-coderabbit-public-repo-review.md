# ADR-0034：公开仓接入 CodeRabbit AI 代码审查（`.coderabbit.yaml` 纳入 §12.5 通用工程件）

- **状态**：Accepted
- **日期**：2026-12-31
- **决策者**：Doro（ReSerendipity，账号所有者）——owner 指示「使用电脑控制插件完成登记，并在标准治理仓库按规则注册登记，后续仓库增删改查由治理仓库检查监控」
- **相关**：§12.5（通用工程件覆盖，条款 11 新增）、§1（命名）、§5 / §6（变更流程与平台动作）、§20（CI 远程化）、`governance/templates/coderabbit.template.yaml`、`.github/scripts/audit-drift.py`、`.github/scripts/scaffold-repo.sh`、`docs/GOVERNANCE_MAP.md`、`local/agents/GOTCHAS.md` #104、REVISION_LOG v2.28

## 背景

- CodeRabbit 对**公开仓库**提供免费的 Pull Request 自动审查（含高层摘要、逐行建议、增量评审与 PR 内问答）；私有仓库属试用 / 付费档，owner 明确「私有仓库不要了，毕竟是付费的，还是算了」。
- CodeRabbit GitHub App 已安装到 `ReSerendipity` 账号（installation `199659021`）。GitHub 安装页只有 `All repositories` 与 `Only select repositories` 两档，**没有「只选所有公开仓」或按可见性自动同步**的选项；`All repositories` 会把全部私有仓一并纳入（进入付费范围）。
- 2026-12-31 已通过 Edge 网页把手选名单设为 **Only select repositories = 全部 52 个公开仓**（29 个自有活跃 + 4 个 fork + 19 个归档；保存后回读设置页显示 `Selected 52 repositories.`）。同日复核 29 个自有活跃公开仓的 `.coderabbit.yaml`：28 仓已有，`dsh-superagent` 的 PR #70（macOS job 取消导致阻塞）重跑 CI 后合并；`winlator-app` 作为登记在册的公开 fork/active 仓补配置后，30 个公开非归档登记仓全部具备该文件。
- 此前 `.coderabbit.yaml` 已推送到 29 个公开活跃仓，但治理规范、模板目录、脚手架与漂移审计均未登记，属于「已经落地但无规则、无检查」的配置；安装名单又是账号级平台设置，个人账号凭据无法通过 API 增删（实测 `PUT /user/installations/199659021/repositories/<id>` 返回 403 `You do not have permission to modify this app on ReSerendipity.`；`GET /user/installations` 需 GitHub App user token；`GET /user/installations/<id>/repositories` 仅可读且 `gh` 令牌需补 `read:user`，扩 scope 也解决不了写权限），只能网页手工维护。

## 决策

1. **规范正文（§12.5 条款 11，2026-12-31 新增）**：公开非归档仓必须包含 `.coderabbit.yaml`，新公开仓从 `governance/templates/coderabbit.template.yaml` 派生；私有仓（付费档，当前不接入）与归档仓豁免。
2. **账号级安装口径**：CodeRabbit GitHub App 使用 `Only select repositories`，**名单 = 账号当前全部公开仓**（含 fork 与归档公开仓）；不选 `All repositories`。新增公开仓或私有转公开后由 owner 在 `https://github.com/settings/installations/199659021` 勾选；仓库转私有或删除后移除勾选（避免私有仓留在付费审查范围）。保存后页面跳转 CodeRabbit 登录回调属正常，GitHub 侧已生效。
3. **模板与脚手架**：新增 `governance/templates/coderabbit.template.yaml`（中文评审、`enable_free_tier: true`、`reviews.profile: chill`、排除锁文件 / 构建产物 / `CHANGELOG*.md` / `_archive/**`）；`scaffold-repo.sh --public` 自动复制为 `.coderabbit.yaml`，并在人工接入清单加入「在 CodeRabbit 安装页勾选该仓」一步。
4. **漂移审计**：`audit-drift.py` 把 `.coderabbit.yaml` 加入公开非归档仓的必需文件（`CODERABBIT_FILE` / `PUBLIC_FILES` 同级判定），缺失判 `DRIFT`；新增单测覆盖「公开仓缺失必报 / 归档公开仓豁免」。
5. **文档与台账同步**：`governance/README.md`、`docs/GOVERNANCE_MAP.md`、`docs/INDEX.md`、根 `README.md` / `ARCHITECTURE.md` 的 ADR 区间与计数同步；`GOTCHAS.md` / `REVISION_LOG.md` 留痕。`desired-state.json` 不新增字段（安装名单不可经 API 读取或核验，写进声明式期望只会形成无检查器的冗余清单）。

## 后果

- 公开非归档仓缺 `.coderabbit.yaml` 会被 `audit-drift.py`（周检 / 手动 / 命中 desired-state 的 PR）报 DRIFT；新公开仓骨架自带该配置。
- 代价 / 风险：新增公开仓、私有转公开、转私有、删仓时各多一步 owner 网页操作；GitHub 不提供名单读取 / 自动同步，漏勾不会被 CI 自动发现，只能靠 §12.5 条款 11 的新建仓清单与 `drift-audit` 的未登记仓 / 可见性漂移告警触发人工核对。归档公开仓留在名单内不会产生新评审（只读无新 PR），无害；CodeRabbit 免费政策或配额变化时须复查是否移除归档仓。
- 边界：本 ADR 不改变任何仓库的可见性、不新增付费订阅；私有仓维持不接入。

## 不采用的方案

- **`All repositories`**：会把 36 个私有仓全部纳入 CodeRabbit（私有仓为付费 / 试用档），与 owner「只要公开仓」的要求冲突，存在计费风险。
- **只选少数活跃仓（如仅 29 个自有活跃仓）**：与 owner「公开仓全选」的指示不符；fork 与归档公开仓同属公开仓且免费档无额外成本，统一全选可避免后续逐仓判断。
- **定时脚本 / workflow 自动同步安装名单**：个人账号 OAuth / `gh` 凭据无法修改安装仓库名单（实测 403）；classic PAT 实测 401 且 owner 不想新建 classic token；GitHub App user token 需另建 GitHub App，运维成本高于收益。
- **把安装名单写进 `desired-state.json` 并加一致性断言**：名单无法通过 API 核验，断言只能核对静态文本，反而制造「看起来有检查」的假安全。
