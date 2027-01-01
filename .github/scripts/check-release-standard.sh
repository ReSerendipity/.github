#!/usr/bin/env bash
# §10 发布/分发统一规范的收敛核验（依据 REPOSITORY_GUIDELINES.md §10）。
#
# 为什么需要它：§10.6 的差异清单此前只能"靠人记着逐仓看"，"收敛到哪一步"没有任何
# 可复跑判据——这正是上一轮刚治过的病（检查必须有载体，否则就退化成靠记性）。
# 本脚本把 §10 中**可机器判定**的条款做成审计载体，输出两类结果：
#   FAIL = 与已裁决口径冲突（必须改）；
#   WARN = 未采用推荐口径（可接受，但应在仓内文档说明理由）。
#
# 定位说明（重要）：它**不是**每 PR 的必需门禁——收敛完成前必然大面积 FAIL，
# 挂上去只会常红，而"常红的门禁等于没有门禁"。定位是**审计 + 收敛进度对账**；
# 收敛完成后才谈是否挂远端、以什么范围挂。
#
# 只读：不发网络请求；仅在临时目录生成 desired-state 解析缓存。
#
# 用法：
#   bash .github/scripts/check-release-standard.sh --root <单仓目录>
#   bash .github/scripts/check-release-standard.sh --repos-dir <父目录> [--skip <名字>]... [--include-archived]
# 退出码：
#   0 = clean（无 FAIL；WARN 不影响退出码）
#   1 = 存在 FAIL
#   2 = 入参不可用（目录不存在 / 参数冲突 / 未知参数）
set -uo pipefail

# Windows 的 system32\sort.exe 会顶替 GNU coreutils（-u/-o/-c 会被当文件名，且输出 CRLF）；
# 检出/遍历路径时会把 \r 带进文件名。检测到非 GNU 时前置 /usr/bin。
if ! sort --version 2>/dev/null | grep -q 'GNU coreutils'; then
  PATH="/usr/bin:$PATH"
fi

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
CENTRAL_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)
DESIRED_STATE="$CENTRAL_ROOT/governance/desired-state.json"
ROOT=''
REPOS_DIR=''
SKIPS=()
INCLUDE_ARCHIVED=0
REPO_META=''

# desired-state 逐仓元数据缓存（name / delivery / lifecycle）。
# 用 Python 解析 JSON，避免依赖单行格式；缺少文件或没有 Python 时退化为“无元数据”。
if [ -f "$DESIRED_STATE" ]; then
  if command -v python3 >/dev/null 2>&1; then
    PY=python3
  elif command -v python >/dev/null 2>&1; then
    PY=python
  else
    PY=''
  fi
  if [ -n "$PY" ]; then
    REPO_META=$(mktemp)
    trap 'rm -f "$REPO_META"' EXIT
    "$PY" - "$DESIRED_STATE" > "$REPO_META" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8-sig") as handle:
    data = json.load(handle)
for repo in data.get("repos") or []:
    print("{}\t{}\t{}".format(repo.get("name", ""), repo.get("delivery", ""), repo.get("lifecycle", "")))
PY
  fi
fi

repo_meta() {  # $1=仓库名 $2=字段号（2=delivery，3=lifecycle）
  [ -n "$REPO_META" ] || return 1
  awk -F'\t' -v n="$1" -v f="$2" '$1==n{print $f; exit}' "$REPO_META"
}

while [ $# -gt 0 ]; do
  case "$1" in
    --root)        ROOT=${2:-}; shift 2 ;;
    --root=*)      ROOT=${1#*=}; shift ;;
    --repos-dir)   REPOS_DIR=${2:-}; shift 2 ;;
    --repos-dir=*) REPOS_DIR=${1#*=}; shift ;;
    --skip)        SKIPS+=("${2:-}"); shift 2 ;;
    --skip=*)      SKIPS+=("${1#*=}"); shift ;;
    --include-archived) INCLUDE_ARCHIVED=1; shift ;;
    *) echo "ERROR: 未知参数 '$1'" >&2; exit 2 ;;
  esac
done

if [ -n "$ROOT" ] && [ -n "$REPOS_DIR" ]; then
  echo "ERROR: --root 与 --repos-dir 只能给一个" >&2; exit 2
fi
if [ -z "$ROOT" ] && [ -z "$REPOS_DIR" ]; then
  echo "ERROR: 需要 --root（单仓）或 --repos-dir（多仓）" >&2; exit 2
fi
if [ -n "$ROOT" ] && [ ! -d "$ROOT" ]; then echo "ERROR: 目录不存在：$ROOT" >&2; exit 2; fi
if [ -n "$REPOS_DIR" ] && [ ! -d "$REPOS_DIR" ]; then echo "ERROR: 目录不存在：$REPOS_DIR" >&2; exit 2; fi

# 从 desired-state.json 读取 lifecycle / delivery；缺少元数据时按“非归档、release”处理。
is_archived() {
  [ "$(repo_meta "$1" 3)" = "archived" ]
}
delivery_of() {
  repo_meta "$1" 2
}

TOTAL_FAIL=0
TOTAL_WARN=0

# 在指定目录的 workflow 文件里匹配模式，**跳过注释行**，输出 path:line:content。
# 用 awk 而不是 grep，是为了让"是否注释行"按内容判定，不依赖路径里有没有冒号
# （Windows 下的路径形如 C:/... 本身带冒号，用 grep 输出反推注释会误判）。
scan_workflows() {  # $1=ERE  $2=workflows 目录
  local re="$1" dir="$2" f
  [ -d "$dir" ] || return 0
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    awk -v re="$re" '$0 !~ /^[ \t]*#/ && $0 ~ re { printf "%s:%d:%s\n", FILENAME, NR, $0 }' "$f"
  done <<EOF
$(find "$dir" -type f \( -name '*.yml' -o -name '*.yaml' \) 2>/dev/null | sort)
EOF
}

check_one() {
  local d="$1" name="$2"
  local fails=0 warns=0 hits=''
  echo ""
  echo "== $name  ($d)"

  # ── §10.5 发布文档（路径约定）──────────────────────────────
  if [ ! -f "$d/docs/release-governance.md" ]; then
    echo "   FAIL 缺 docs/release-governance.md（§10.5 路径约定）"
    fails=$((fails+1))
  elif grep -qE '远端优先|Remote-first|remote-first' "$d/docs/release-governance.md"; then
    echo "   ok   docs/release-governance.md（含「远端优先」或英文等价「Remote-first」标记）"
  else
    echo "   WARN docs/release-governance.md 未见「远端优先」/「Remote-first」标记，可能未按模板收敛"
    warns=$((warns+1))
  fi

  # ── §10.6 GPG 已裁决撤掉 ───────────────────────────────────
  if [ -e "$d/.github/workflows/gpg-signed-release.yml" ]; then
    echo "   FAIL 存在 gpg-signed-release.yml（2026-10-18 裁决撤掉 GPG，应删除/停用）"
    fails=$((fails+1))
  fi

  local wf="$d/.github/workflows"

  # ── §10.3 不得以 floating latest 作发布基线 ────────────────
  hits=$(scan_workflows 'value=latest' "$wf")
  if [ -n "$hits" ]; then
    echo "   FAIL 镜像 tag 仍启用 floating latest（§10.3）："
    printf '%s\n' "$hits" | sed 's/^/        /'
    fails=$((fails+1))
  fi

  # ── §10.4 扫描不得停在报告模式 ─────────────────────────────
  hits=$(scan_workflows "exit-code:[ \t]*[\"']?0" "$wf")
  if [ -n "$hits" ]; then
    echo "   FAIL 存在 Trivy 报告模式 exit-code: 0（§10.4 默认阻断）："
    printf '%s\n' "$hits" | sed 's/^/        /'
    fails=$((fails+1))
  fi

  # ── §10.4 镜像链须有 provenance + sbom（推荐口径 → WARN）───
  # 两条合规路径都认：
  #   a) buildx 内联开关 provenance: true + sbom: true（构建即推送的链）；
  #   b) 推送后按 digest 绑定的 attestation（先构建不推送 → 扫描门禁 → 再推送的链，
  #      内联开关与 load 冲突，只能走 actions/attest-*）。
  if [ -n "$(scan_workflows 'docker/build-push-action' "$wf")" ]; then
    if [ -n "$(scan_workflows 'provenance:[ \t]*true' "$wf")" ] &&
       [ -n "$(scan_workflows 'sbom:[ \t]*true' "$wf")" ]; then
      echo "   ok   镜像链已开 provenance + sbom（buildx 内联）"
    elif [ -n "$(scan_workflows 'attest-build-provenance' "$wf")" ] &&
         [ -n "$(scan_workflows 'attest-sbom' "$wf")" ] &&
         [ -n "$(scan_workflows 'push-to-registry:[ \t]*true' "$wf")" ]; then
      echo "   ok   镜像链以 attestation 绑定 provenance + SBOM（推送后按 digest）"
    else
      echo "   WARN 镜像链未见 provenance + sbom：既无 buildx 内联开关，也无 attest-build-provenance + attest-sbom（§10.4 推荐口径）"
      warns=$((warns+1))
    fi
  fi

  # ── §10.2 CHANGELOG ───────────────────────────────────────
  if [ ! -f "$d/CHANGELOG.md" ]; then
    echo "   FAIL 缺 CHANGELOG.md（§10.2 Keep a Changelog）"
    fails=$((fails+1))
  fi

  TOTAL_FAIL=$((TOTAL_FAIL+fails))
  TOTAL_WARN=$((TOTAL_WARN+warns))
  if [ "$fails" -eq 0 ] && [ "$warns" -eq 0 ]; then
    echo "   clean"
  fi
}

if [ -n "$ROOT" ]; then
  ROOT_NAME=$(basename "$ROOT")
  ROOT_DELIVERY=$(delivery_of "$ROOT_NAME" || true)
  if [ -n "$ROOT_DELIVERY" ] && [ "$ROOT_DELIVERY" != "release" ]; then
    echo "跳过：$ROOT_NAME delivery=$ROOT_DELIVERY，§10 发布规范不适用（单仓模式按 desired-state 判定）"
    echo ""
    echo "=== 汇总：FAIL=0  WARN=0 ==="
    echo "clean：无 FAIL 项"
    exit 0
  fi
  if [ "$INCLUDE_ARCHIVED" -eq 0 ] && is_archived "$ROOT_NAME"; then
    echo "跳过：$ROOT_NAME lifecycle=archived（§15.2 跳过常规审计；--include-archived 可强制）"
    echo ""
    echo "=== 汇总：FAIL=0  WARN=0 ==="
    echo "clean：无 FAIL 项"
    exit 0
  fi
  check_one "$ROOT" "$ROOT_NAME"
else
  # 排除清单（2026-10-22 两轴模型）：§10 只覆盖 delivery=release 的 12 个仓，
  # 其中归档仓按 §15.2 跳过常规审计（Android-IconAutoArrange），实扫 11 个；
  # 其余 74 个仓按 delivery 派生条款，不参与发布规范审计（ADR-0006）。
  # 改清单须五处同步（§15、§4、check-repo-registry.sh、本声明、GOVERNANCE-EXCLUSIONS.md）。
  EXCLUDED_FROM_RELEASE_STANDARD=".github
Agent-Knowledge
AI-Girls-Comic
AI-Girls-Anime
AI-Girls-Shooter
Android-IconAutoArrange-Assets-Backup
Android-IconAutoArrange-KeyBackup
Bilibili-Follow-Manager
ChatGPT-Timezone-Fix
Code-Time-Machine-1024
ComfyUI-BatchPromptLoader
ComfyUI-Exp
DraftPeek-KeyBackup
Fern-KeyBackup
DormitoryNotes
dsh-superagent
dsh-superagent-Local
Free-Model-Probe
GameShell
Github-Repo-Scan
Hugging-Face
Image-DuoModel-KeyBackup
Image-DuoModel-Local
Image-Scrapers
Junction-Scanner
KeyBackup-Passwords
MiniMax-H3-Lite-KeyBackup
MiniMax-H3-Lite-Local
Mooncake-Deconstruction
Multi-Tracker
Nekogal-DL
Object-Atlas
P0-Murder-Mystery
Prompt-Library
Prompt-Provenance
ReSerendipity
rewq
RTX-VSR-Lite
Saltline-plus
Scan-Memories
SeedVR2-Lite-KeyBackup
SpiritPal-KeyBackup
SpiritPal-Local
Subject-Courseware-Studio
TTS-MultiModel-KeyBackup
Unfading-Wall
VOSR2-Lite-KeyBackup
Website-Genshin-Impact
Website-Honkai-Star-Rail
Website-Site-Toolchain
Website-Wuthering-Waves
Website-Zenless-Zone-Zero
winlator-app
BookSpine-Wall
MirrorDuo
OrbitCube
AI-Girls-Assets
DocScan-Flash
IDPhoto-Mini
Layered-Pro
Matting-Flash
Subtitle-Flash
TripoSR-Lite
Whale
Eirlys
Fake-AI-Prank
Douyin-InterestCard-EmotionSoda
TraeXmasTree
Daily-Fortune-Kit
Emotion-Special-Benchmark
Nuonuo-Pinch
Zheguang-Isle
Tengwangge-Code2Video
Comfy-Cli-Plus"

  # 待删除仓（ADR-0024 / §12）：2027-01-01 登记 3 个 Whale 临时发布中转私有仓（待 owner 确认删除）。历史：Whale 4 个临时部署 / 中转仓经 owner 2026-12-30 网页删除
  # （逐一回读 404），与 soda-shop（ADR-0032）同批按 §12 约束 3 清空。
  # 与 desired-state.pending_delete 及 check-repo-registry.sh 的 PENDING_DELETE 逐名一致。
  PENDING_DELETE="whale-rel-20261231
whale-rel-20261231-flip
whale-rel-20261231-landscape"

  # 多仓模式：只扫含 .git 的一级子目录。跳过项**逐条显式列出**，不静默吞。
  SKIPPED=()
  SCANNED=0
  while IFS= read -r d; do
    [ -n "$d" ] || continue
    name=$(basename "$d")
    if [ ! -e "$d/.git" ]; then SKIPPED+=("$name（无 .git，非仓库目录）"); continue; fi
    case "$name" in
      *-KeyBackup) SKIPPED+=("$name（§3 密钥备份仓，§10 不适用）"); continue ;;
      .github)     SKIPPED+=("$name（本规范仓自身，§10 由本仓 REPOSITORY_GUIDELINES.md 承载）"); continue ;;
      _*|.*)       SKIPPED+=("$name（下划线/点前缀：归档或本地工具目录，不在发布链范围）"); continue ;;
    esac
    skip=0
    for s in ${SKIPS[@]+"${SKIPS[@]}"}; do [ "$s" = "$name" ] && skip=1; done
    if [ "$skip" -eq 1 ]; then SKIPPED+=("$name（--skip 指定）"); continue; fi
    if printf '%s\n' "$EXCLUDED_FROM_RELEASE_STANDARD" | grep -qx "$name"; then
      SKIPPED+=("$name（§10 排除清单，不适用发布规范审计）"); continue
    fi
    if printf '%s\n' "$PENDING_DELETE" | grep -qx "$name"; then
      SKIPPED+=("$name：待删除仓（不登记），不纳入发布规范审计"); continue
    fi
    if [ "$INCLUDE_ARCHIVED" -eq 0 ] && is_archived "$name"; then
      SKIPPED+=("$name（lifecycle=archived，按 §15.2 跳过；--include-archived 可强制）"); continue
    fi
    SCANNED=$((SCANNED+1))
    check_one "$d" "$name"
  done <<EOF
$(find "$REPOS_DIR" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | sort)
EOF
  echo ""
  echo "已排除 $(printf '%s\n' "${SKIPPED[@]+"${SKIPPED[@]}"}" | grep -c . || true) 项："
  printf '%s\n' "${SKIPPED[@]+"${SKIPPED[@]}"}" | sed 's/^/  - /'
  echo "实扫 $SCANNED 个仓"
fi

echo ""
echo "=== 汇总：FAIL=$TOTAL_FAIL  WARN=$TOTAL_WARN ==="
if [ "$TOTAL_FAIL" -gt 0 ]; then
  echo "gap：存在与 §10 已裁决口径冲突的项，按上列逐条收敛"
  exit 1
fi
echo "clean：无 FAIL 项"
exit 0
