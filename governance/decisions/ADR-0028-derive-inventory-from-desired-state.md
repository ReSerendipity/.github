# ADR-0028：§4 台账改为由 `desired-state.json` 派生

- **状态**：Accepted
- **日期**：2026-12-14
- **决策者**：Doro（ReSerendipity，账号所有者）——2026-12-14 批准审查报告 §6 结构性改造
- **相关**：§4（命名台账）、§2（单一事实源）、§18.4（归档门槛）、`GOTCHAS #61`、ADR-0001（单一事实源）、ADR-0026（台账对账）

## 背景

审查报告 §6 指出：仓库清单这一事实存在三个载体——`governance/desired-state.json`（机读）、`REPOSITORY_GUIDELINES.md §4`（人读两张表）、`README.md` / `ARCHITECTURE.md` 的计数——靠人工五处同步。断链不是假设：`GOTCHAS #61` 记录过一次实际不一致（§4 表与 JSON 差一仓），而发现手段是 CI 里用 `grep`/`awk` 去解析 Markdown 的措辞。措辞一变（表头加列、标题换个说法），解析器就静默失效或误报。

`naming_class` / `naming_reason` 此前只存在于 §4 表里（人读），JSON 没有；这意味着「例外名为什么例外」这一判断无法被 CI 校验，也无法在生成时复用。

## 决策

1. **§4 两张表与标题计数改为派生面**。`governance/scripts/regen-inventory.py` 读 `desired-state.json` 渲染：
   - 例外名表（仓库 / 可见性 / delivery / 例外依据），行序沿用现有表顺序，只对新增仓追加、已删仓剔除；
   - Train Case 表的 `name / visibility / delivery` 三列（其余品类列由脚本从 JSON 派生）；
   - §4 标题里的「，N 行）」；
   - 保留表前的「何为例外名」说明块与表后的变更叙事，不覆盖非表格内容。
2. **`naming_class` / `naming_reason` 进 JSON**：12 个例外名各带 `naming_class: "exception"` 与 `naming_reason`（原文照抄 §4，含反引号）。这是把「人读判断」提升为「机读事实」，让 §4 表成为纯投影。
3. **CI 强制同源**：`ci.yml` 的 `repo-registry` 作业加 `regen-inventory.py --check`（不写盘、只比对，漂移即红），并加生成器自身的正反例测试（`.github/scripts/tests/` 同风格，放 `governance/scripts/tests/`）。
4. **不改的边界**：`README.md` 徽章、`ARCHITECTURE.md` 计数、矩阵 SVG 里的数字**不纳入生成**。理由：这三处的数字是"渲染布局的一部分"（徽章是图片 URL 查询串、SVG 是图形文本节点），自动改写要重排版式且 diff 噪声大；而它们已被 `check-governance-consistency.sh` 逐项断言覆盖，断链会红。生成面只覆盖"表格 + 标题计数"，校验面继续覆盖"其余所有出现处"，两层合起来仍是单一事实源。

## 后果

- 改仓库清单的动作变成：改 JSON → `--write` 回填 → `--check` 绿 → 提交。忘回填会被 CI 红拦住，不再依赖"记得改五处"。
- `regen-inventory.py --write` 会重写整个 §4 表格区块，人工在表内做的临时批注会被覆盖；表内只允许放派生字段，判断类说明须挪到表后叙事或 ADR。
- 生成器有 5 个测试（正例 / 可见性漂移 / 缺 `naming_reason` / 新增仓未入表 / `--write` 修复后回归），防止"把断言改松"的静默退化。
- 本 ADR 只解决 §6 第一条。第二条（§4 变更叙事外迁 `_archive/change-notes/`）与第三条（`REPOSITORY_GUIDELINES.md` 瘦身边界）另见 ADR-0029 / §18.4 的既有口径。
