#!/usr/bin/env bash
# 校验 REPOSITORY_GUIDELINES.md §4 的现网仓库对照表是否与 GitHub 实际一致。
# 只读：仅向 GitHub 发 GET，不产生任何远端写入。
# 用法：bash .github/scripts/check-repo-registry.sh
# 退出码：0=clean（文档与远程一致）；1=gap（存在差集或计数不符）；2=无法判定（依赖/取数失败）。
set -uo pipefail

REPO_ROOT=$(cd "$(dirname "$0")/../.." && pwd)
GUIDELINES="$REPO_ROOT/governance/REPOSITORY_GUIDELINES.md"
DESIRED="$REPO_ROOT/governance/desired-state.json"
OWNER=${REGISTRY_OWNER:-ReSerendipity}

# §1 认可的例外：系统保留名不按 Train Case 判定。
EXEMPT_NAMES=".github"

err() { echo "ERROR: $*" >&2; }

# Windows 的 system32\sort.exe 会顶替 GNU coreutils：不认识 -u/-o/-c，会把选项当文件名，
# 轻则排序失效（命名差集静默跳过），重则 comm 报「not in sorted order」。检测到非 GNU 时前置 /usr/bin。
if ! sort --version 2>/dev/null | grep -q 'GNU coreutils'; then
  PATH="/usr/bin:$PATH"
fi

[ -f "$GUIDELINES" ] || { err "找不到 $GUIDELINES"; exit 2; }
[ -f "$DESIRED" ] || { err "找不到 $DESIRED"; exit 2; }
# 离线注入（REGISTRY_REMOTE_TSV）供门禁反例测试使用；线上未设置时仍要求 gh。
if [ -z "${REGISTRY_REMOTE_TSV:-}" ]; then
  command -v gh >/dev/null 2>&1 || { err "需要 gh（只读取数），本机未找到"; exit 2; }
fi

REMOTE_TSV=$(mktemp)
trap 'rm -f "$REMOTE_TSV"' EXIT

# 取远程权威清单（分页取满；该端点结构性地只返回公开仓库）。
# 离线注入：REGISTRY_REMOTE_TSV 指向 "name<TAB>private" 的 TSV 时跳过网络取数，
# 供门禁反例测试使用；线上未设置该变量时行为完全不变。
if [ -n "${REGISTRY_REMOTE_TSV:-}" ]; then
  [ -f "$REGISTRY_REMOTE_TSV" ] || { err "REGISTRY_REMOTE_TSV 文件不存在：$REGISTRY_REMOTE_TSV"; exit 2; }
  cp "$REGISTRY_REMOTE_TSV" "$REMOTE_TSV"
elif ! gh api "users/$OWNER/repos" --paginate --jq '.[] | "\(.name)\t\(.private)"' > "$REMOTE_TSV" 2>/dev/null; then
  err "gh api users/$OWNER/repos 取数失败（网络/凭据/限流）"
  exit 2
fi
REMOTE_N=$(grep -c . "$REMOTE_TSV" || true)
if [ "${REMOTE_N:-0}" -eq 0 ]; then
  # 空结果不是 clean：无法区分「真没有仓」与「取数被静默截断」。
  err "远程清单返回 0 条，无法判定（拒绝把空集合当通过）"
  exit 2
fi

REMOTE_PUBLIC=$(awk -F'\t' '$2=="false"{print $1}' "$REMOTE_TSV" | sort)
REMOTE_ALL=$(cut -f1 "$REMOTE_TSV" | sort)

# 「备份仓豁免」声明（2026-10-22 起）：11 个 delivery=backup 的密钥/资产备份仓不进 §4 台账，
# 也不参与差集 B/C 与 §1 命名校验；其余 74 仓全部登记。豁免语义见 ADR-0006 与 §15。
# 维护要求：本清单与 §4、§15、GOVERNANCE-EXCLUSIONS.md、check-release-standard.sh 同步修改。
EXCLUDED_FROM_REGISTRY="DraftPeek-KeyBackup
Fern-KeyBackup
Image-DuoModel-KeyBackup
SeedVR2-Lite-KeyBackup
TTS-MultiModel-KeyBackup
Android-IconAutoArrange-KeyBackup
Android-IconAutoArrange-Assets-Backup
SpiritPal-KeyBackup
MiniMax-H3-Lite-KeyBackup
VOSR2-Lite-KeyBackup
KeyBackup-Passwords"
is_excluded() { printf '%s\n' "$EXCLUDED_FROM_REGISTRY" | grep -qx "$1"; }

# 不可核验 fork 豁免（2026-12-03）：VIctory-NVIDIA 是上游 fork，但 GitHub API 对其返回
# 451 DMCA blocked，`gh repo list` 也不显示；无法用 API 证实归属，故不登记、不参与差集 B/C。
# 这是可验证性豁免，不是备份仓豁免；不得把本变量计入 EXCLUDED_FROM_REGISTRY 的 11 个备份仓。
EXCLUDED_UNVERIFIABLE_REMOTE="VIctory-NVIDIA"
is_unverifiable() { printf '%s\n' "$EXCLUDED_UNVERIFIABLE_REMOTE" | grep -qx "$1"; }

# 可核验上游 fork 豁免（2026-12-29，ADR-0031）：ComfyUI / ComfyUI_frontend 来自 Comfy-Org，
# Kerosene 来自 ACDevkit；三者 API 可正常核验，但不是账号自有治理对象，
# 不进 §4 / desired-state，不参与差集 B/C。与 11 个备份仓、VIctory-NVIDIA 分离计数。
EXCLUDED_UPSTREAM_FORK="ComfyUI
ComfyUI_frontend
Kerosene"
is_upstream_fork() { printf '%s\n' "$EXCLUDED_UPSTREAM_FORK" | grep -qx "$1"; }

# 待删除仓（ADR-0024 / §12）：2027-01-01 登记 3 个 Whale 临时发布中转私有仓（待 owner 确认删除）；此前 4 个临时仓已于 2026-12-30 删除清空。历史：Whale 部署期间创建的 4 个一次性 private 部署 / 中转仓
# （whale-bgm-tmp-20261229 / whale-deploy-tmp-20261229 / whale-deploy-v4-20261229 / whale-deploy-20261230-askfilter）
# 经 owner 2026-12-30 网页删除、逐一回读 404 后，与 soda-shop（ADR-0032）同批按 §12 约束 3 从三处清空。
# 必须与 desired-state.json 的 pending_delete 完全一致（check-governance-consistency.sh 交叉校验）。
PENDING_DELETE="whale-rel-20261231
whale-rel-20261231-flip
whale-rel-20261231-landscape"
PENDING_N=$(printf '%s\n' "$PENDING_DELETE" | grep -c . || true)
is_pending() { printf '%s\n' "$PENDING_DELETE" | grep -qx "$1"; }

# 解析 §4 两张表：抽取 (小节, 仓库名, 可见性) 与标题声明条数。
ROWS=$(awk -v RS='\r?\n' '
  /^## 4\./ { insec=1; next }
  insec && /^## / { insec=0 }
  insec && /^### / { cur=$0; sub(/^### /,"",cur); next }
  insec && /^\|/ {
    line=$0
    if (line ~ /^\|[ ]*-+/) next                 # 分隔行
    split(line, c, "|")
    name=c[2]; vis=c[3]
    gsub(/^[ \t]+|[ \t]+$/, "", name)
    gsub(/^[ \t]+|[ \t]+$/, "", vis)
    if (name=="仓库" || name=="" || vis=="") next  # 表头
    print cur "\t" name "\t" vis
  }
' "$GUIDELINES")

REGISTRY_NAMES=$(printf '%s\n' "$ROWS" | cut -f2 | sort)

# 标题声明条数 vs 实际行数
COUNT_GAPS=""
while IFS= read -r sub; do
  [ -n "$sub" ] || continue
  declared=$(printf '%s' "$sub" | grep -oE '[0-9]+ 个' | grep -oE '[0-9]+' || true)
  actual=$(printf '%s\n' "$ROWS" | awk -F'\t' -v s="$sub" '$1==s' | grep -c . || true)
  if [ -z "$declared" ]; then
    COUNT_GAPS="${COUNT_GAPS}  - 小节「${sub}」标题未声明条数（实际 ${actual} 行）\n"
  elif [ "$declared" != "$actual" ]; then
    COUNT_GAPS="${COUNT_GAPS}  - 小节「${sub}」标题声明 ${declared} 个，实际 ${actual} 行\n"
  fi
done <<EOF
$(printf '%s\n' "$ROWS" | cut -f1 | sort -u)
EOF

# 差集 A：表里声明为 public，远程却没有同名仓。
MISSING_ON_REMOTE=""
while IFS= read -r n; do
  [ -n "$n" ] || continue
  vis=$(printf '%s\n' "$ROWS" | awk -F'\t' -v x="$n" '$2==x{print $3; exit}')
  [ "$vis" = "public" ] || continue
  echo "$REMOTE_ALL" | grep -qx "$n" || MISSING_ON_REMOTE="${MISSING_ON_REMOTE}  - $n（表内标为 public）\n"
done <<EOF
$REGISTRY_NAMES
EOF

# 差集 B：远程存在，表里没登记。
UNLISTED=""
while IFS= read -r n; do
  [ -n "$n" ] || continue
  is_excluded "$n" && continue
  is_unverifiable "$n" && continue
  is_upstream_fork "$n" && continue
  is_pending "$n" && continue
  echo "$REGISTRY_NAMES" | grep -qx "$n" || UNLISTED="${UNLISTED}  - $n\n"
done <<EOF
$(cut -f1 "$REMOTE_TSV")
EOF

# 差集 C：名称违反 §1（含下划线，或某个短横线分段不以大写开头）。
# 豁免来源有两个：§1 认可的系统保留名（EXEMPT_NAMES），以及
# governance/desired-state.json 中 naming_class=exception 的登记例外（2026-12-30 起
# 改由 JSON 单一事实来源派生，不再 grep §4 尾行文案；避免文档改写导致豁免静默失效）。
if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  err "需要 python3 或 python 解析 desired-state.json 命名例外"
  exit 2
fi
DOC_EXEMPT=$("$PY" - "$DESIRED" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8-sig") as handle:
    data = json.load(handle)
for repo in data.get("repos", []):
    if isinstance(repo, dict) and repo.get("naming_class") == "exception":
        print(repo.get("name", ""))
PY
) || { err "解析 desired-state.json 命名例外失败"; exit 2; }

NONCONFORMING=""
while IFS= read -r n; do
  [ -n "$n" ] || continue
  case "$n" in
    .*) continue ;;
  esac
  if is_excluded "$n"; then continue; fi
  if is_unverifiable "$n"; then continue; fi
  if is_upstream_fork "$n"; then continue; fi
  if is_pending "$n"; then continue; fi
  if echo "$EXEMPT_NAMES" | grep -qx "$n"; then continue; fi
  if [ -n "$DOC_EXEMPT" ] && echo "$DOC_EXEMPT" | grep -qx "$n"; then continue; fi
  if echo "$n" | grep -q '_'; then
    NONCONFORMING="${NONCONFORMING}  - $n（含下划线，§1 禁止）\n"
    continue
  fi
  bad_seg=""
  IFS='-' read -ra segs <<< "$n"
  for s in "${segs[@]}"; do
    [ -n "$s" ] || continue
    case "$s" in
      [A-Z]*) ;;
      *) bad_seg="$s" ;;
    esac
  done
  [ -n "$bad_seg" ] && NONCONFORMING="${NONCONFORMING}  - $n（分段「$bad_seg」未大写开头，§1 要求 Train Case）\n"
done <<EOF
$(printf '%s\n' "$REGISTRY_NAMES" "$REMOTE_ALL" | grep -v '^$' | sort -u)
EOF

echo "仓库注册表对照检查  owner=$OWNER  基准=GitHub API 实际仓名"
echo "  远程取到 $REMOTE_N 个仓（其中公开 $(echo "$REMOTE_PUBLIC" | grep -c . || true) 个）；§4 表登记 $(printf '%s\n' "$ROWS" | grep -c . || true) 条"
echo "  口径说明：users/<owner>/repos 只返回公开仓，表内标为 private 的行无法被该端点证实，故不参与差集 A。"
  echo "  本脚本对备份仓/非台账副本有显式声明（EXCLUDED_FROM_REGISTRY），后者不参与差集 B/C。"
  echo "  另有 1 个 DMCA 451 fork（VIctory-NVIDIA）按不可核验豁免处理，不登记、不参与差集 B/C；见 GOVERNANCE-EXCLUSIONS.md §十三。"
  echo "  本脚本只排除 11 个备份仓；另有 3 个可核验上游 fork（ADR-0031）与 1 个不可核验 fork 按非自有对象豁免；§10 审计的 74 项排除见 check-release-standard.sh。"
if [ -n "$DOC_EXEMPT" ]; then
  echo "  命名例外（desired-state naming_class=exception，不参与差集 C）：$(echo "$DOC_EXEMPT" | tr '\n' ' ')"
fi
echo ""

if [ "$PENDING_N" -gt 0 ]; then
  echo "  待删除不登记：$PENDING_N 个（远端存在、不入 §4 台账；见 GOVERNANCE-EXCLUSIONS.md §十二）"
fi
echo ""

rc=0
if [ -n "$COUNT_GAPS" ]; then rc=1; printf '计数不符：\n%b\n' "$COUNT_GAPS"; fi
if [ -n "$MISSING_ON_REMOTE" ]; then rc=1; printf '表里有、远程无：\n%b\n' "$MISSING_ON_REMOTE"; fi
if [ -n "$UNLISTED" ]; then rc=1; printf '远程有、表里无：\n%b\n' "$UNLISTED"; fi
if [ -n "$NONCONFORMING" ]; then rc=1; printf '命名不合规：\n%b\n' "$NONCONFORMING"; fi

if [ "$rc" -eq 0 ]; then
  echo "clean：§4 对照表与远程一致"
else
  echo "gap：见上列差集，需按现网真值更新 REPOSITORY_GUIDELINES.md §4"
fi
exit "$rc"