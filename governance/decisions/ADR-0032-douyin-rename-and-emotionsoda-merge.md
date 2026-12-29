# ADR-0032：抖音五仓命名规范化与 EmotionSoda 工程整合

- **状态**：Accepted
- **日期**：2026-12-29
- **决策者**：Doro（ReSerendipity，账号所有者）——owner 在六仓公开归档后指出命名未按既往 Train Case 流程，并要求把配套的 `Douyin-InterestCard-EmotionSoda` 与 `soda-shop` 整合为 1 个仓库
- **相关**：§1（命名规范）、§4（命名台账）、§6（改名三步）、§12（待删除仓）、§15.7（暂时归档）、ADR-0031、`GOVERNANCE-EXCLUSIONS.md` §四、`local/agents/GOTCHAS.md` #94、REVISION_LOG v2.24

## 背景

2026-12-29 归档批次（二）将六个抖音/活动仓转为 public/archived 时，沿用了 ADR-0031 为 `dailyFortuneKit`、`emotionSpecialBenchmark`、`nuonuoPinch`、`soda-shop`、`zheguang-isle` 登记的命名例外，没有按既往归档批次先做 Train Case 规范化。owner 明确纠正：命名例外不能成为跳过改名的默认路径。

同时 `Douyin-InterestCard-EmotionSoda`（交付包：设计方案、离线原型、待部署快照、发布物料）与 `soda-shop`（官方兴趣卡工程：Taro + React 18 + TypeScript + pnpm 10.4.1）是同一作品《情绪汽水铺》的配套仓。owner 要求整合为 1 个仓库，消除双仓维护与查找成本。两仓 tracked 文件哈希对比仅 16 个同内容文件，并非重复副本，整合时必须保留交付包与完整工程两部分内容及原提交历史。

## 决策

1. **`soda-shop` 并入 `Douyin-InterestCard-EmotionSoda`**：用 `git subtree add --prefix=08-官方工程` 将 `soda-shop` 的完整提交历史并入主仓；`03-待部署工程/` 的快照与部署记录保持不动，完整可运行工程统一放在 `08-官方工程/`；根 README 与 `08-官方工程/README.md` 更新为单仓说明。`soda-shop` 登记为 `pending_delete`（不登记、不计入 85 仓；`check-repo-registry.sh` 与 `check-release-standard.sh` 的 `PENDING_DELETE` 同步），待远端仓实际删除回读 404 后按 §12 清空。
2. **四个保留仓改为 Train Case**：`zheguang-isle` → `Zheguang-Isle`、`dailyFortuneKit` → `Daily-Fortune-Kit`、`nuonuoPinch` → `Nuonuo-Pinch`、`emotionSpecialBenchmark` → `Emotion-Special-Benchmark`；撤销 ADR-0031 中对应的命名例外（`naming_class` / `naming_reason` 从 `desired-state.json` 移除，进入 §4 Train Case 表）。`Douyin-InterestCard-EmotionSoda` 本身已符合 Train Case，保留名称。
3. **按 §6 执行改名三步**：先更新台账，再 `gh repo rename`（旧名自动重定向）、同步本地 remote URL 与目录名；仓内 README、`.github/CODEOWNERS` 同步新名。
4. **派生面同步**：`regen-inventory.py --write` 回填 §4（74 行 = 例外名 13 + Train Case 61）；台账 85 仓（登记 74 + 备份 11），active 39 / maintenance 22 / archived 24，public 49 / private 36，delivery content 16；README、GOVERNANCE-EXCLUSIONS、docs/INDEX、ARCHITECTURE 与 SVG r4 同步。

## 后果

- 账号台账与命名一致性恢复：五个最终仓库名全部为 Train Case（`Douyin-InterestCard-EmotionSoda`、`Zheguang-Isle`、`Daily-Fortune-Kit`、`Nuonuo-Pinch`、`Emotion-Special-Benchmark`）；`soda-shop` 在删除前作为 `pending_delete` 不计入台账。
- 原 `soda-shop` 提交历史保留在 `08-官方工程/` 的 subtree 合并中；交付包原有 01–07 目录与发布物料无丢失。
- 代价：`soda-shop` 旧远端仓删除依赖 token 的 `delete_repo` scope 或 owner 网页操作，未删除前暂时以 `pending_delete` 声明；旧名重定向由 GitHub 保留。
- 不改动边界：不追溯改写历史提交；不删除本地目录（owner 2026-12-29 指示「关于最后的删除，先不要执行」）。

## 不采用的方案

- **保留 5 个命名例外不改名**：owner 已明确否定，且与 Train Case 主口径不一致。
- **把两仓合并为全新仓库**：会额外增加一次重命名/删除，且现有 `Douyin-InterestCard-EmotionSoda` URL 与提交历史可直接承接。
- **只复制 `soda-shop` 最新文件、丢弃其历史**：历史与提交追溯会丢失，不采用。
