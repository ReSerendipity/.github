# ADR-0025：whalemate 保留并补登记 9 个自有非 fork 仓

- **状态**：Accepted
- **日期**：2026-12-02
- **决策者**：Doro（ReSerendipity，账号所有者）——2026-12-02 指示「那还是不删了」，随后「继续」
- **相关**：§1（命名）、§4（命名台账）、§15（两轴分档）、ADR-0018（同批入账）、ADR-0024（pending_delete 机制）

## 背景

2026-11-21，`whalemate` 曾按 owner 裁决从 §4 与 `desired-state.json` 移出，转入 `pending_delete`，计划删除（ADR-0024）。2026-12-02 owner 在确认本地 `demo` 目录实际指向 `whalemate` 后决定**保留不删**，并要求把远端已存在但未入账的 9 个自有非 fork 仓一并补登记。

当时远端 72 仓：自有非 fork 71 + fork 1（`winlator-app`，已登记）；`desired-state.json` 63 仓，差集 9 个自有非 fork：

| 仓 | 可见性 | 实质 | 命名 |
|---|---|---|---|
| `TripoSR-Lite` | public | 本地单图生成 3D 网格工作台（Python + Tauri） | 合规 Train Case |
| `Subtitle-Flash` | public | 本地语音转字幕工作台（Python + Tauri） | 合规 Train Case |
| `Matting-Flash` | public | 本地抠图与透明背景工作台（Python + Tauri） | 合规 Train Case |
| `Layered-Compact` | public | 动漫插画图层拆分 + PSD 导出工作台（Python + Tauri） | 合规 Train Case |
| `IDPhoto-Mini` | public | 本地证件照制作工具（Python + Tauri） | 合规 Train Case |
| `DocScan-Swift` | public | 本地 OCR 与文档解析工作台（Python + Tauri） | 合规 Train Case |
| `AI-Girls-Assets` | private | AI 娘视觉参考素材库（从 `AI-Girls-Comic` 拆分） | 合规 Train Case |
| `demo2` | private | 原创中文视觉小说《海不记得自己是一条鱼》 | 全小写占位名，入例外名 |
| `whalemate` | private | 鲸伴 WhaleMate，Tauri 2 + React 桌面 AI 角色陪伴应用 | 全小写产品名，入例外名 |

## 决策

1. **撤回删除**：从 `desired-state.json` 移除 `pending_delete: ["whalemate"]`；两份校验脚本的 `PENDING_DELETE` 清空；`GOVERNANCE-EXCLUSIONS.md` §十二改为「当前无」。
2. **补登记 9 仓**，均 `lifecycle=active`、`distribution=["none"]`、`risk=[]`、`backup=github-only`：
   - 六个 Python/Tauri 本地工具：`public / tool`；
   - `demo2`：`private / content`；
   - `whalemate`：`private / tool`（延续 2026-11-20 的真实状态口径：0 Release、无签名密钥 / updater / KeyBackup，待补齐发布链后再议转 `release`）；
   - `AI-Girls-Assets`：`private / content`。
3. **台账与计数**：§4 由 53 行增至 62 行（例外名 10 → 12，Train Case 43 → 50）；合计 63 → 72 仓（62 + 10 备份仓）；lifecycle active 30 → 39，maintenance 20 / archived 13 不变；delivery tool 23 → 30、content 5 → 7，release 11 / service 12 / library 1 / policy 1 / backup 10 不变；`EXCLUDED_FROM_RELEASE_STANDARD` 52 → 61 项。
4. **同步载体**：`desired-state.json`、`REPOSITORY_GUIDELINES.md` §4/§15、`GOVERNANCE-EXCLUSIONS.md`、`governance/README.md`、根 `README.md`、两份校验脚本、治理架构与分档矩阵 SVG 同批更新。

## 后果

- 远端 72 仓与 `desired-state.json` 72 条零差额；`check-governance-consistency.sh` 为 `clean`。
- `check-repo-registry.sh` 仍会因历史 fork `VIctory-NVIDIA`（`gh api` 返回 451、DMCA blocked）报 1 项「远程有、表里无」；该仓不是本次 9 个自有非 fork 仓，未纳入本轮登记，另行处置。
- `demo` 本地目录继续对应 `ReSerendipity/whalemate`，不再有「待删除」语义。
- `AI-Girls-Assets` 根 `AGENTS.md` 当前为 git 跟踪状态，属既有事实；本 ADR 不新增 §7.1 例外，若后续自 purify 判红，另立 ADR 处理。
- 本轮只改本地工作区，未 commit / push。
