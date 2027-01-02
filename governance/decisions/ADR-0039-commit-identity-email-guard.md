# ADR-0039：提交身份邮箱门禁（防自拟 noreply 串号）

- **状态**：Accepted
- **日期**：2027-01-02
- **决策者**：Doro（ReSerendipity，账号所有者）
- **相关**：§17.2、ADR-0030（本地 `commit-msg` 钩子）、`.github/scripts/templates/commit-msg`、`.github/scripts/templates/pre-push`、`.github/scripts/install-dco-hook.sh`、`.github/scripts/scaffold-repo.sh`、`.github/scripts/audit-drift.py`、GOTCHAS #113

## 背景

2026-11-22 与 2026-12-03，`TTS-MultiModel`（13 笔）与 `DormitoryNotes`（4 笔）的本地提交身份曾被临时写成 `Doro <doro@users.noreply.github.com>` 与 `DormitoryNotes Bot <bot@users.noreply.github.com>`。GitHub 按提交邮箱归属贡献者，而旧式 noreply 地址 `<用户名>@users.noreply.github.com` 指向同名 GitHub 账号：两组邮箱分别命中与账号无关的 `doro` 与 `bot` 账号，使两仓 Contributors 出现非本人账号（2027-01-02 经 owner 授权一次性重写历史并重打受影响标签修复：TTS-MultiModel main `9d0a7f3`、DormitoryNotes main `0e88073`）。

既有治理只有「`git commit -s`、身份用 noreply」的文字约束与只查 `Signed-off-by` 的 `commit-msg` 钩子（ADR-0030），**没有任何可执行载体校验提交邮箱本身**；`pre-push` 只保护 main 的删除 / 非快进；`audit-drift.py` 也不检查提交身份。只要本机或 agent 的 `user.email` 被临时改错，或自拟一个 `xxx@users.noreply.github.com`，错误提交即可一路入库并推送。

## 决策

1. **`commit-msg` 钩子增加身份邮箱白名单（提交时拦截）**：`templates/commit-msg` 在 DCO 检查之外校验 `git config user.email` 与 `GIT_AUTHOR_EMAIL` / `GIT_COMMITTER_EMAIL` 环境变量，仅允许本人两个 noreply 地址：`259081123+ReSerendipity@users.noreply.github.com`（现代格式）与 `ReSerendipity@users.noreply.github.com`（旧式兼容）；未配置或命中其他值一律 fail-closed。自动生成的 merge 提交仍跳过 DCO 检查，但照常执行身份校验。逃生阀沿用 `SKIP_GOVERNANCE_HOOKS=1`。
2. **`pre-push` 钩子增加待推送提交扫描（推送前拦截）**：对每个将要更新的 ref，扫描 `remote..local` 区间的 author/committer 邮箱，命中「旧式无数字 ID 的 `<名>@users.noreply.github.com` 且不是本人」或 `*.local` / `@local` 自拟邮箱即拒绝推送并列出违规提交；带 `+<id>` 的现代 noreply 与普通邮箱放行（上游作者 / 外部贡献者不受影响）。新分支（远端尚无该 ref）以 `--not --remotes` 界定新增提交。同样提供 `SKIP_GOVERNANCE_HOOKS=1`。
3. **分发载体**：`install-dco-hook.sh` 新增可选参数 `--with-pre-push`（默认行为不变，仍只接管 `commit-msg`，不推翻 ADR-0030 的最小接管口径），传入时同步刷新 `pre-push`（已有的非同版文件先备份 `.bak-*`）；`scaffold-repo.sh` 已同时复制两份模板，仅同步提示文案；`.github` 仓 `local/hooks/pre-push` 包装器继续转调模板，不覆盖。存量仓按安装器刷新 `commit-msg`，`pre-push` 为旧模板副本或缺失的仓加 `--with-pre-push` 覆盖。
4. **远端兜底**：`audit-drift.py` 对非归档、非 fork 仓读取默认分支最新 5 个提交，author/committer 邮箱命中同一可疑规则即判 DRIFT（§17.2 / 本 ADR）；日检、周检、月检与手动派发自动覆盖。
5. **规范正文与文档**：§17.2 增加身份邮箱门禁载体说明（白名单、禁止自拟 noreply、两钩子 + 漂移审计兜底）；根 `README.md` 中英、`CONTRIBUTING.md`、`docs/INDEX.md`、`docs/GOVERNANCE_MAP.md`、`ARCHITECTURE.md`、`governance/README.md` 同步；`decisions/README.md` 增补索引；`local/agents/GOTCHAS.md`、`REVISION_LOG.md` 留痕；治理架构 SVG 换版。
6. **存量本机整改（同批）**：全局 `user.email` 保持 `259081123+ReSerendipity@users.noreply.github.com`；`Agent-Knowledge` 仓库级 `user.email` 由 `223556219+Copilot@users.noreply.github.com` 改回本人 noreply；`Eirlys` 由旧式 `ReSerendipity@users.noreply.github.com` 统一为数字格式；按安装器为本地自有克隆补齐 / 刷新钩子。
7. **不修改契约模板**：`governance/templates/agent-contract.md` 的既有表述「`git commit -s`，身份用 noreply；不得使用个人邮箱」已涵盖原则，避免触发全账号 50+ 仓逐字节同步与漂移审计。

## 后果

- 正例 / 负例 / 环境变量绕过 / 逃生阀 / merge 兼容等场景由 `run-negative-tests.sh` 新增用例覆盖；`audit-drift.py` 的新判定补单测。此后错误身份提交在 `commit` 阶段即被拒绝，被 `--no-verify` 或环境变量放行的在 `push` 阶段被拦截，远端最迟次日被漂移审计发现。
- 代价：钩子依赖安装态，换克隆 / 新机需重跑安装器（与 ADR-0030 相同）；合并上游历史若带入他人旧式 noreply 邮箱可能被 `pre-push` 拦截，需确认后显式 `SKIP_GOVERNANCE_HOOKS=1`（属预期的显式决策）；已有未推送的错误身份提交仍需人工改写，钩子只拦截新提交。
- 白名单是硬编码的本人账号邮箱，更名 / 换号需改模板并另立 ADR 记录。

## 不采用的方案

- **只靠全局 `git config` 或文档约定**：仓库级配置、环境变量与 agent 工具可随时覆盖，本次两起事故即发生在全局配置之外，无拦截能力。
- **只依赖 CI 检查**：私有仓 Free 计划无服务器侧保护（ADR-0004），且推送发生在提交之后，事后标红无法阻止错误归属已经形成。
- **在 `pre-push` 全面禁止所有非本人邮箱**：会误伤上游作者（派生仓历史、fork 同步、外部 PR），阻断正常合入；改为只命中串号 / 自拟特征。
- **顺带改写全部匿名邮箱历史**（`doro@rewq.cn`、`zwork@local`、`WorkBuddy`、`ZCode` 等）：不归属他人账号、不上 Contributors，不在本次范围；后续需要统一署名时另立 ADR。
- **修改 `agent-contract.md` 模板加入更长条款**：会触发全账号逐字节同步与漂移审计，与门禁目标不成比例。
