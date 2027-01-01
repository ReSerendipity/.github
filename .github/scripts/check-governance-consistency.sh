#!/usr/bin/env bash
# 治理单一事实来源一致性检查（只读）。
#
# 断言：
#   1. governance/desired-state.json 的仓集合 == GitHub 实际仓集合（双向差集为空）
#   2. desired-state 内部合法：仓名不重复；lifecycle / delivery / distribution 取值均有规则
#   3. check-repo-registry.sh 的 EXCLUDED_FROM_REGISTRY：集合 == desired-state 的 backup 仓集合，
#      项数 == 文档声明 == desired-state 的 backup 仓数（11）
#   4. check-release-standard.sh 的 EXCLUDED_FROM_RELEASE_STANDARD：集合 == desired-state 的非 release 仓集合
#   5. governance/README.md 的「75 个登记仓」+「11 个备份仓」== desired-state 总数 86
#   6. 根 README / 规范正文 / 分档矩阵 SVG 的硬编码计数与 desired-state 一致（中英 + 图文）
#   7. 展示面反漂移：根 README 徽章 == 总数；ADR 区间 == 最大 ADR 编号且每篇 ADR 在两处索引有行；
#      docs/INDEX.md 篇数 == git ls-files 实际篇数；docs/assets 无未被引用的孤儿 readme-govgithub 图；
#      在用 SVG 内文（台账 / 例外 / Train Case 数、「台账 + 备份」== 总数、version、policy § 上限）与事实源一致；
#      full 模式下 pending_delete 名单不得含有远端已不存在（404）的仓
#   8. GOVERNANCE-EXCLUSIONS.md §11.1 / §11.2 豁免表：标题声明仓数 == 表行数；表内仓存在且非
#      archived / backup；§11.1 仅 private；§11.2 仅 content/tool 且覆盖全部非归档 content 仓
#
# 只读：仅向 GitHub 发 GET，不产生任何远端写入。
# 用法：bash .github/scripts/check-governance-consistency.sh [--public-only]
#   --public-only：只校验与公开仓有关的差集；Actions 默认 GITHUB_TOKEN 看不到
#   其他私有仓，CI 用此模式；完整 86 仓校验需本地 owner 凭据或已配置的 GOVERNANCE_READ_PAT（远程周检）。
# 退出码：0=clean；1=gap；2=无法判定（依赖/取数/文档结构失败）。
set -uo pipefail

REPO_ROOT=$(cd "$(dirname "$0")/../.." && pwd)
DESIRED="$REPO_ROOT/governance/desired-state.json"
EXCL="$REPO_ROOT/governance/GOVERNANCE-EXCLUSIONS.md"
GREAD="$REPO_ROOT/governance/README.md"
REGISTRY_SCRIPT="$REPO_ROOT/.github/scripts/check-repo-registry.sh"
RELEASE_SCRIPT="$REPO_ROOT/.github/scripts/check-release-standard.sh"
OWNER=${GOVERNANCE_OWNER:-ReSerendipity}

err() { echo "ERROR: $*" >&2; }

# Windows 的 system32\sort.exe 会顶替 GNU coreutils（不支持 -u/-o/-c，且按本地化排序），
# 会让 comm 报「not in sorted order」并全量假红。检测到非 GNU 时前置 /usr/bin，并固定排序 locale。
if ! sort --version 2>/dev/null | grep -q 'GNU coreutils'; then
  PATH="/usr/bin:$PATH"
fi
export LC_ALL=C

PUBLIC_ONLY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --public-only) PUBLIC_ONLY=1; shift ;;
    *) err "未知参数：$1"; exit 2 ;;
  esac
done

for f in "$DESIRED" "$EXCL" "$GREAD" "$REGISTRY_SCRIPT" "$RELEASE_SCRIPT"; do
  [ -f "$f" ] || { err "找不到 $f"; exit 2; }
done

command -v gh >/dev/null 2>&1 || { err "需要 gh（只读取数），本机未找到"; exit 2; }

if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  err "需要 python3 或 python 解析 desired-state.json"
  exit 2
fi

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

# ---- 解析 desired-state -----------------------------------------------------
if ! "$PY" - "$DESIRED" > "$TMP_DIR/desired.tsv" <<'PY'
import json
import sys

try:
    # 期望状态可能由 PowerShell 写出而带 UTF-8 BOM，统一按 utf-8-sig 读取。
    with open(sys.argv[1], encoding="utf-8-sig") as handle:
        data = json.load(handle)
except Exception as exc:  # noqa: BLE001 - 任何解析失败都不具备判定条件
    print(f"ERR\t无法解析期望状态：{exc}")
    sys.exit(1)

rules = data.get("rules") or {}
lifecycles = rules.get("lifecycle") or {}
deliveries = rules.get("delivery") or {}
distributions = rules.get("distribution") or {}

errors = []
names = []
print(f"OWNER\t{data.get('owner', '')}")
for repo in data.get("repos") or []:
    name = repo.get("name")
    if not name:
        errors.append("存在缺少 name 的条目")
        continue
    names.append(name)
    print(f"VIS\t{name}\t{repo.get('visibility', '')}")
    print(f"DEL\t{name}\t{repo.get('delivery', '')}")
    if repo.get("lifecycle") not in lifecycles:
        errors.append(f"{name}: lifecycle={repo.get('lifecycle')!r} 无对应规则")
    if repo.get("delivery") not in deliveries:
        errors.append(f"{name}: delivery={repo.get('delivery')!r} 无对应规则")
    for item in repo.get("distribution") or []:
        if item not in distributions:
            errors.append(f"{name}: distribution={item!r} 无对应规则")

pending = data.get("pending_delete") or []
for item in pending:
    if not isinstance(item, str) or not item:
        errors.append(f"pending_delete 存在非法项：{item!r}")
        continue
    if item in names:
        errors.append(f"pending_delete 与 repos 重叠：{item}")
    print(f"PEND\t{item}")

for name in sorted({item for item in names if names.count(item) > 1}):
    errors.append(f"仓名重复：{name}")

for key in ("delivery", "lifecycle"):
    counter = {}
    for repo in data.get("repos") or []:
        value = repo.get(key)
        counter[value] = counter.get(value, 0) + 1
    for value, count in sorted(counter.items()):
        print(f"COUNT\t{key}\t{value}\t{count}")

exc_n = 0
tc_n = 0
for repo in data.get("repos") or []:
    if repo.get("delivery") == "backup":
        continue
    if repo.get("naming_class") == "exception":
        exc_n += 1
    else:
        tc_n += 1
print(f"EXC\t{exc_n}")
print(f"TC\t{tc_n}")
print(f"VER\t{data.get('version', '')}")

print(f"TOTAL\t{len(names)}")
for name in names:
    print(f"NAME\t{name}")
for item in errors:
    print(f"ERR\t{item}")
sys.exit(1 if errors else 0)
PY
then
  err "desired-state.json 解析或结构校验失败，见上列 ERR"
  grep '^ERR' "$TMP_DIR/desired.tsv" >&2 || true
  exit 2
fi

# Windows 上 Python 的 stdout 重定向会按平台换行写 CRLF，导致 awk 取出的仓名尾带 \r；
# 与 gh（Go 写管道恒为 LF）比对时 comm 会把每行判成「双向缺失」，全量假红。
# 统一归一化为 LF，保证两侧排序口径一致。
tr -d '\r' < "$TMP_DIR/desired.tsv" > "$TMP_DIR/desired.tsv.lf" && mv "$TMP_DIR/desired.tsv.lf" "$TMP_DIR/desired.tsv"

DESIRED_OWNER=$(awk -F'\t' '$1=="OWNER"{print $2}' "$TMP_DIR/desired.tsv")
DESIRED_TOTAL=$(awk -F'\t' '$1=="TOTAL"{print $2}' "$TMP_DIR/desired.tsv")
EXC_TOTAL=$(awk -F'\t' '$1=="EXC"{print $2}' "$TMP_DIR/desired.tsv")
TC_TOTAL=$(awk -F'\t' '$1=="TC"{print $2}' "$TMP_DIR/desired.tsv")
JSON_VERSION=$(awk -F'\t' '$1=="VER"{print $2}' "$TMP_DIR/desired.tsv")
awk -F'\t' '$1=="NAME"{print $2}' "$TMP_DIR/desired.tsv" | sort > "$TMP_DIR/desired.names"
awk -F'\t' '$1=="VIS" && $3=="public"{print $2}' "$TMP_DIR/desired.tsv" | sort > "$TMP_DIR/desired.public.names"
awk -F'\t' '$1=="VIS" && $3=="private"{print $2}' "$TMP_DIR/desired.tsv" | sort > "$TMP_DIR/desired.private.names"
awk -F'\t' '$1=="DEL" && $3=="backup"{print $2}' "$TMP_DIR/desired.tsv" | sort > "$TMP_DIR/desired.backup.names"
awk -F'\t' '$1=="DEL" && $3!="release"{print $2}' "$TMP_DIR/desired.tsv" | sort > "$TMP_DIR/desired.nonrelease.names"
PRIVATE_TOTAL=$(grep -c . "$TMP_DIR/desired.private.names" || true)
awk -F'\t' '$1=="PEND"{print $2}' "$TMP_DIR/desired.tsv" | sort > "$TMP_DIR/pending.names"
PEND_N=$(grep -c . "$TMP_DIR/pending.names" || true)

if [ "$DESIRED_OWNER" != "$OWNER" ]; then
  err "desired-state.owner=$DESIRED_OWNER 与检查目标 owner=$OWNER 不一致"
  exit 2
fi

# ---- 远程仓清单 -------------------------------------------------------------
if [ "$PUBLIC_ONLY" -eq 1 ]; then
  REMOTE_JSON='name,isPrivate'
  REMOTE_JQ='.[] | select(.isPrivate==false) | .name'
else
  REMOTE_JSON='name'
  REMOTE_JQ='.[].name'
fi
if ! gh repo list "$OWNER" --limit 200 --json "$REMOTE_JSON" --jq "$REMOTE_JQ" > "$TMP_DIR/remote.names" 2>"$TMP_DIR/gh.err"; then
  err "gh repo list $OWNER 取数失败：$(cat "$TMP_DIR/gh.err")"
  exit 2
fi
sort -o "$TMP_DIR/remote.names" "$TMP_DIR/remote.names"
RELEASE_TOTAL=$(awk -F'\t' '$1=="COUNT" && $2=="delivery" && $3=="release"{print $4}' "$TMP_DIR/desired.tsv")
BACKUP_TOTAL=$(awk -F'\t' '$1=="COUNT" && $2=="delivery" && $3=="backup"{print $4}' "$TMP_DIR/desired.tsv")
if [ -z "$RELEASE_TOTAL" ] || [ -z "$BACKUP_TOTAL" ]; then
  err "无法从 desired-state 解析 release / backup 仓数"
  exit 2
fi
REMOTE_TOTAL=$(grep -c . "$TMP_DIR/remote.names" || true)
if [ "${REMOTE_TOTAL:-0}" -eq 0 ]; then
  err "远程清单返回 0 条，无法判定（拒绝把空集合当通过）"
  exit 2
fi

# ---- 从脚本里抽取排除数组 ---------------------------------------------------
extract_array() {
  local file="$1" var="$2"
  awk -v var="$var" '
    index($0, var "=\"") > 0 { inside=1; sub(".*" var "=\"", "") }
    inside {
      if (substr($0, length($0), 1) == "\"") { print substr($0, 1, length($0)-1); inside=0 }
      else print
    }
  ' "$file"
}

extract_array "$REGISTRY_SCRIPT" "EXCLUDED_FROM_REGISTRY" | grep -v '^$' | sort > "$TMP_DIR/registry.names"
extract_array "$RELEASE_SCRIPT" "EXCLUDED_FROM_RELEASE_STANDARD" | grep -v '^$' | sort > "$TMP_DIR/release.names"
extract_array "$REGISTRY_SCRIPT" "PENDING_DELETE" | grep -v '^$' | sort > "$TMP_DIR/pending.registry.names"
extract_array "$REGISTRY_SCRIPT" "EXCLUDED_UPSTREAM_FORK" | grep -v '^$' | sort > "$TMP_DIR/upstream_fork.names"
extract_array "$RELEASE_SCRIPT" "PENDING_DELETE" | grep -v '^$' | sort > "$TMP_DIR/pending.release.names"

REGISTRY_N=$(grep -c . "$TMP_DIR/registry.names" || true)
RELEASE_N=$(grep -c . "$TMP_DIR/release.names" || true)

if [ "${REGISTRY_N:-0}" -eq 0 ] || [ "${RELEASE_N:-0}" -eq 0 ]; then
  err "排除数组抽取为空，脚本结构可能已变（检查变量名与引号格式）"
  exit 2
fi

# ---- 文档声明值 -------------------------------------------------------------
DOC_REGISTRY=$(grep -E '^\| `check-repo-registry\.sh`' "$EXCL" | grep -oE '\*\*[0-9]+\*\*' | head -1 | tr -d '*')
DOC_RELEASE=$(grep -E '^\| `check-release-standard\.sh`' "$EXCL" | grep -oE '\*\*[0-9]+\*\*' | head -1 | tr -d '*')
README_REGISTERED=$(grep -oE '[0-9]+ 个登记仓' "$GREAD" | head -1 | grep -oE '[0-9]+')
README_BACKUP=$(grep -oE '[0-9]+ 个备份仓' "$GREAD" | head -1 | grep -oE '[0-9]+')

if [ -z "$DOC_REGISTRY" ] || [ -z "$DOC_RELEASE" ] || [ -z "$README_REGISTERED" ] || [ -z "$README_BACKUP" ]; then
  err "文档声明值抽取失败（GOVERNANCE-EXCLUSIONS.md 表格或 governance/README.md 措辞已变）"
  exit 2
fi

# ---- 断言 -------------------------------------------------------------------
GAPS=""

if [ "$PUBLIC_ONLY" -eq 1 ]; then
  COMPARE_DESIRED="$TMP_DIR/desired.public.names"
else
  COMPARE_DESIRED="$TMP_DIR/desired.names"
fi
MISSING_ON_REMOTE=$(comm -23 "$COMPARE_DESIRED" "$TMP_DIR/remote.names")
UNLISTED=$(comm -13 "$COMPARE_DESIRED" "$TMP_DIR/remote.names")
# 待删除仓（desired-state.pending_delete）与可核验上游 fork（ADR-0031）远端可存在，
# 属已知非自有/待清理对象，不计入漂移。
if [ -n "$UNLISTED" ] && [ "${PEND_N:-0}" -gt 0 ]; then
  UNLISTED=$(printf '%s\n' "$UNLISTED" | grep -v '^$' | comm -23 - "$TMP_DIR/pending.names" || true)
fi
if [ -n "$UNLISTED" ] && [ -s "$TMP_DIR/upstream_fork.names" ]; then
  UNLISTED=$(printf '%s\n' "$UNLISTED" | grep -v '^$' | comm -23 - "$TMP_DIR/upstream_fork.names" || true)
fi
if [ -n "$MISSING_ON_REMOTE" ]; then
  GAPS="${GAPS}desired-state 有、远程无：\n$(echo "$MISSING_ON_REMOTE" | sed 's/^/  - /')\n"
fi
if [ -n "$UNLISTED" ]; then
  GAPS="${GAPS}远程有、desired-state 无：\n$(echo "$UNLISTED" | sed 's/^/  - /')\n"
fi

NOT_IN_DESIRED=$(comm -23 "$TMP_DIR/registry.names" "$TMP_DIR/desired.names")
if [ -n "$NOT_IN_DESIRED" ]; then
  GAPS="${GAPS}EXCLUDED_FROM_REGISTRY 含 desired-state 之外的仓：\n$(echo "$NOT_IN_DESIRED" | sed 's/^/  - /')\n"
fi
NOT_IN_DESIRED=$(comm -23 "$TMP_DIR/release.names" "$TMP_DIR/desired.names")
if [ -n "$NOT_IN_DESIRED" ]; then
  GAPS="${GAPS}EXCLUDED_FROM_RELEASE_STANDARD 含 desired-state 之外的仓：\n$(echo "$NOT_IN_DESIRED" | sed 's/^/  - /')\n"
fi

REGISTRY_MISSING=$(comm -23 "$TMP_DIR/desired.backup.names" "$TMP_DIR/registry.names")
REGISTRY_EXTRA=$(comm -13 "$TMP_DIR/desired.backup.names" "$TMP_DIR/registry.names")
if [ -n "$REGISTRY_MISSING" ]; then
  GAPS="${GAPS}EXCLUDED_FROM_REGISTRY 漏列 backup 仓：\n$(echo "$REGISTRY_MISSING" | sed 's/^/  - /')\n"
fi
if [ -n "$REGISTRY_EXTRA" ]; then
  GAPS="${GAPS}EXCLUDED_FROM_REGISTRY 多列非 backup 仓：\n$(echo "$REGISTRY_EXTRA" | sed 's/^/  - /')\n"
fi
RELEASE_MISSING=$(comm -23 "$TMP_DIR/desired.nonrelease.names" "$TMP_DIR/release.names")
RELEASE_EXTRA=$(comm -13 "$TMP_DIR/desired.nonrelease.names" "$TMP_DIR/release.names")
if [ -n "$RELEASE_MISSING" ]; then
  GAPS="${GAPS}EXCLUDED_FROM_RELEASE_STANDARD 漏列非 release 仓：\n$(echo "$RELEASE_MISSING" | sed 's/^/  - /')\n"
fi
if [ -n "$RELEASE_EXTRA" ]; then
  GAPS="${GAPS}EXCLUDED_FROM_RELEASE_STANDARD 多列 release 仓：\n$(echo "$RELEASE_EXTRA" | sed 's/^/  - /')\n"
fi

[ "$REGISTRY_N" = "$DOC_REGISTRY" ] || GAPS="${GAPS}  - EXCLUDED_FROM_REGISTRY 实有 $REGISTRY_N 项，GOVERNANCE-EXCLUSIONS.md 声明 $DOC_REGISTRY 项\n"
[ "$RELEASE_N" = "$DOC_RELEASE" ] || GAPS="${GAPS}  - EXCLUDED_FROM_RELEASE_STANDARD 实有 $RELEASE_N 项，GOVERNANCE-EXCLUSIONS.md 声明 $DOC_RELEASE 项\n"
[ "$REGISTRY_N" = "$BACKUP_TOTAL" ] || GAPS="${GAPS}  - EXCLUDED_FROM_REGISTRY 实有 $REGISTRY_N 项，desired-state 的 backup 仓为 $BACKUP_TOTAL 个\n"
[ "$README_BACKUP" = "$BACKUP_TOTAL" ] || GAPS="${GAPS}  - governance/README.md 声明 $README_BACKUP 个备份仓，desired-state 为 $BACKUP_TOTAL 个\n"
[ "$RELEASE_N" = "$((DESIRED_TOTAL - RELEASE_TOTAL))" ] || GAPS="${GAPS}  - EXCLUDED_FROM_RELEASE_STANDARD 实有 $RELEASE_N 项，应为非 release 仓 $((DESIRED_TOTAL - RELEASE_TOTAL)) 个\n"
PEND_REG=$(grep -c . "$TMP_DIR/pending.registry.names" || true)
PEND_REL=$(grep -c . "$TMP_DIR/pending.release.names" || true)
[ "$PEND_REG" = "${PEND_N:-0}" ] || GAPS="${GAPS}  - check-repo-registry.sh 的 PENDING_DELETE 为 $PEND_REG 项，desired-state.pending_delete 为 ${PEND_N:-0} 项\n"
[ "$PEND_REL" = "${PEND_N:-0}" ] || GAPS="${GAPS}  - check-release-standard.sh 的 PENDING_DELETE 为 $PEND_REL 项，desired-state.pending_delete 为 ${PEND_N:-0} 项\n"
if [ "${PEND_N:-0}" -gt 0 ]; then
  [ -z "$(comm -3 "$TMP_DIR/pending.names" "$TMP_DIR/pending.registry.names" || true)" ] || GAPS="${GAPS}  - check-repo-registry.sh 的 PENDING_DELETE 名单与 desired-state.pending_delete 不一致\n"
  [ -z "$(comm -3 "$TMP_DIR/pending.names" "$TMP_DIR/pending.release.names" || true)" ] || GAPS="${GAPS}  - check-release-standard.sh 的 PENDING_DELETE 名单与 desired-state.pending_delete 不一致\n"
fi

[ "$README_REGISTERED" = "$((DESIRED_TOTAL - BACKUP_TOTAL))" ] || GAPS="${GAPS}  - governance/README.md 声明 $README_REGISTERED 个登记仓，应为 $((DESIRED_TOTAL - BACKUP_TOTAL)) 个\n"

ARITHMETIC=$((README_REGISTERED + README_BACKUP))
[ "$ARITHMETIC" = "$DESIRED_TOTAL" ] || GAPS="${GAPS}  - README 分组计数 $README_REGISTERED + $README_BACKUP = $ARITHMETIC，desired-state 共 $DESIRED_TOTAL 个仓\n"

# ---- 文档硬编码计数（防止“正文/英文表/展示图”与 JSON 再次漂移）-------------
ROOT_README="$REPO_ROOT/README.md"
GUIDE="$REPO_ROOT/governance/REPOSITORY_GUIDELINES.md"
ACTIVE_TOTAL=$(awk -F'\t' '$1=="COUNT" && $2=="lifecycle" && $3=="active"{print $4}' "$TMP_DIR/desired.tsv")
MAINT_TOTAL=$(awk -F'\t' '$1=="COUNT" && $2=="lifecycle" && $3=="maintenance"{print $4}' "$TMP_DIR/desired.tsv")
ARCHIVED_TOTAL=$(awk -F'\t' '$1=="COUNT" && $2=="lifecycle" && $3=="archived"{print $4}' "$TMP_DIR/desired.tsv")

DOC_BACKUP_ZH=$(grep -oE '[0-9]+ 个密钥/资产备份仓' "$ROOT_README" | head -1 | grep -oE '[0-9]+')
DOC_BACKUP_EN=$(grep -oE '[0-9]+ backup-repo exemptions' "$ROOT_README" | head -1 | grep -oE '[0-9]+')
DOC_LEDGER=$(grep -oE '[0-9]+ 个台账登记仓' "$ROOT_README" | head -1 | grep -oE '[0-9]+')
DOC_GUIDE_BACKUP_A=$(grep -oE 'delivery=backup[`] 的 [0-9]+ 个仓' "$GUIDE" | head -1 | grep -oE '[0-9]+')
DOC_GUIDE_BACKUP_B=$(grep -oE '[0-9]+ 个 [`]backup[`] 仓不登记' "$GUIDE" | head -1 | grep -oE '[0-9]+')
README_LC=$(grep -oE 'active [0-9]+ / maintenance [0-9]+ / archived [0-9]+' "$ROOT_README" | head -1)
SVG_MATRIX=$(ls -1 "$REPO_ROOT"/docs/assets/readme-govgithub-3-*.svg 2>/dev/null | tail -1)

if [ -z "$DOC_BACKUP_ZH" ] || [ -z "$DOC_BACKUP_EN" ] || [ -z "$DOC_LEDGER" ] || [ -z "$DOC_GUIDE_BACKUP_A" ] || [ -z "$DOC_GUIDE_BACKUP_B" ]; then
  GAPS="${GAPS}  - 文档硬编码计数抽取失败：根 README 或规范正文措辞已变，需同步本脚本\n"
else
  [ "$DOC_BACKUP_ZH" = "$BACKUP_TOTAL" ] || GAPS="${GAPS}  - 根 README 声明 $DOC_BACKUP_ZH 个备份仓，应为 $BACKUP_TOTAL 个\n"
  [ "$DOC_BACKUP_EN" = "$BACKUP_TOTAL" ] || GAPS="${GAPS}  - 根 README 英文表声明 $DOC_BACKUP_EN 个 backup exemptions，应为 $BACKUP_TOTAL 个\n"
  [ "$DOC_LEDGER" = "$((DESIRED_TOTAL - BACKUP_TOTAL))" ] || GAPS="${GAPS}  - 根 README 声明 $DOC_LEDGER 个台账登记仓，应为 $((DESIRED_TOTAL - BACKUP_TOTAL)) 个\n"
  [ "$DOC_GUIDE_BACKUP_A" = "$BACKUP_TOTAL" ] || GAPS="${GAPS}  - 规范 §2 声明 $DOC_GUIDE_BACKUP_A 个 backup 仓，应为 $BACKUP_TOTAL 个\n"
  [ "$DOC_GUIDE_BACKUP_B" = "$BACKUP_TOTAL" ] || GAPS="${GAPS}  - 规范 §15.6 声明 $DOC_GUIDE_BACKUP_B 个 backup 仓，应为 $BACKUP_TOTAL 个\n"
fi

if [ -z "$README_LC" ]; then
  GAPS="${GAPS}  - 根 README 未找到 lifecycle 计数行（active / maintenance / archived）\n"
else
  read -r R_ACTIVE R_MAINT R_ARCHIVED <<< "$(printf '%s\n' "$README_LC" | grep -oE '[0-9]+' | tr '\n' ' ')"
  [ "$R_ACTIVE" = "$ACTIVE_TOTAL" ] || GAPS="${GAPS}  - 根 README 声明 active $R_ACTIVE，应为 $ACTIVE_TOTAL\n"
  [ "$R_MAINT" = "$MAINT_TOTAL" ] || GAPS="${GAPS}  - 根 README 声明 maintenance $R_MAINT，应为 $MAINT_TOTAL\n"
  [ "$R_ARCHIVED" = "$ARCHIVED_TOTAL" ] || GAPS="${GAPS}  - 根 README 声明 archived $R_ARCHIVED，应为 $ARCHIVED_TOTAL\n"
fi

if [ -n "$SVG_MATRIX" ]; then
  SVG_MAINT=$(grep -oE '月检 · [0-9]+ 仓' "$SVG_MATRIX" | head -1 | grep -oE '[0-9]+')
  if [ -z "$SVG_MAINT" ]; then
    GAPS="${GAPS}  - 分档矩阵 SVG 未找到 maintenance 计数\n"
  else
    [ "$SVG_MAINT" = "$MAINT_TOTAL" ] || GAPS="${GAPS}  - 分档矩阵 SVG 声明 maintenance $SVG_MAINT 仓，应为 $MAINT_TOTAL\n"
  fi
fi

# ---- 展示面反漂移（徽章 / ADR 区间 / INDEX 篇数 / 孤儿图 / 在用 SVG 内文）------------
INDEX_MD="$REPO_ROOT/docs/INDEX.md"
if [ ! -f "$INDEX_MD" ]; then
  err "找不到 $INDEX_MD"
  exit 2
fi

BADGE=$(grep -oE 'governed%20repos-[0-9]+' "$ROOT_README" | head -1 | sed -E 's/.*repos-//' || true)
if [ -z "$BADGE" ]; then
  GAPS="${GAPS}  - 根 README 未找到 governed%20repos 徽章\n"
else
  [ "$BADGE" = "$DESIRED_TOTAL" ] || GAPS="${GAPS}  - 根 README 徽章写 $BADGE，desired-state 总数 $DESIRED_TOTAL\n"
fi

ADR_MAX=$(ls -1 "$REPO_ROOT"/governance/decisions/ADR-[0-9][0-9][0-9][0-9]-*.md 2>/dev/null | sed -E 's/.*ADR-([0-9]{4})-.*/\1/' | sort -n | tail -1 || true)
if [ -z "$ADR_MAX" ]; then
  GAPS="${GAPS}  - 找不到 governance/decisions/ADR-*.md，无法核对 ADR 区间\n"
else
  README_RANGES=$(grep -ohE 'ADR-0001~[0-9]{4}' "$ROOT_README" | sort -u | tr '\n' ',' || true)
  [ "$README_RANGES" = "ADR-0001~$ADR_MAX," ] || GAPS="${GAPS}  - 根 README 的 ADR 区间应为 ADR-0001~$ADR_MAX（实为 ${README_RANGES:-无}）\n"
  GREAD_RANGES=$(grep -ohE 'ADR-0001~ADR-[0-9]{4}' "$GREAD" | sort -u | tr '\n' ',' || true)
  [ "$GREAD_RANGES" = "ADR-0001~ADR-$ADR_MAX," ] || GAPS="${GAPS}  - governance/README.md 的 ADR 区间应为 ADR-0001~ADR-$ADR_MAX（实为 ${GREAD_RANGES:-无}）\n"
  INDEX_RANGES=$(grep -ohE 'ADR-0001 ~ ADR-[0-9]{4}' "$INDEX_MD" | sort -u | tr '\n' ',' || true)
  [ "$INDEX_RANGES" = "ADR-0001 ~ ADR-$ADR_MAX," ] || GAPS="${GAPS}  - docs/INDEX.md 的 ADR 区间应为 ADR-0001 ~ ADR-$ADR_MAX（实为 ${INDEX_RANGES:-无}）\n"
  for adr in "$REPO_ROOT"/governance/decisions/ADR-[0-9][0-9][0-9][0-9]-*.md; do
    base=$(basename "$adr")
    grep -qF "$base" "$REPO_ROOT/governance/decisions/README.md" || GAPS="${GAPS}  - decisions/README.md 索引缺 $base\n"
    grep -qF "$base" "$INDEX_MD" || GAPS="${GAPS}  - docs/INDEX.md 索引缺 $base\n"
  done
fi

if git -C "$REPO_ROOT" rev-parse --git-dir >/dev/null 2>&1; then
  IDX_GOV=$(grep -oE 'governance/` [0-9]+ 篇' "$INDEX_MD" | head -1 | grep -oE '[0-9]+' || true)
  IDX_TOTAL=$(grep -oE '总计 [0-9]+ 篇' "$INDEX_MD" | head -1 | grep -oE '[0-9]+' || true)
  ACT_GOV=$(git -C "$REPO_ROOT" ls-files | grep -cE '^governance/.*\.md$' || true)
  ACT_TOTAL=$(git -C "$REPO_ROOT" ls-files '*.md' | grep -c . || true)
  if [ -z "$IDX_GOV" ] || [ -z "$IDX_TOTAL" ]; then
    GAPS="${GAPS}  - docs/INDEX.md 篇数声明抽取失败（措辞已变，需同步本脚本）\n"
  else
    [ "$IDX_GOV" = "$ACT_GOV" ] || GAPS="${GAPS}  - docs/INDEX.md 声明 governance/ $IDX_GOV 篇，git ls-files 实为 $ACT_GOV 篇\n"
    [ "$IDX_TOTAL" = "$ACT_TOTAL" ] || GAPS="${GAPS}  - docs/INDEX.md 声明总计 $IDX_TOTAL 篇，git ls-files 实为 $ACT_TOTAL 篇\n"
  fi
fi

for svg in "$REPO_ROOT"/docs/assets/readme-govgithub-*.svg; do
  [ -e "$svg" ] || continue
  base=$(basename "$svg")
  grep -qF "$base" "$ROOT_README" || GAPS="${GAPS}  - docs/assets 存在未被根 README 引用的孤儿图：$base（换版须同批删除旧图）\n"
done

SVG_ARCH=$(ls -1 "$REPO_ROOT"/docs/assets/readme-govgithub-1-*.svg 2>/dev/null | tail -1 || true)
if [ -n "$SVG_ARCH" ]; then
  ARCH_TOTAL=$(grep -oE '[0-9]+ 个仓库' "$SVG_ARCH" | head -1 | grep -oE '[0-9]+' || true)
  [ "$ARCH_TOTAL" = "$DESIRED_TOTAL" ] || GAPS="${GAPS}  - 治理架构 SVG 写 $ARCH_TOTAL 个仓库，应为 $DESIRED_TOTAL\n"
  ARCH_LEDGER=$(grep -oE '[0-9]+ 台账登记仓（例外名 [0-9]+ \+ Train Case [0-9]+' "$SVG_ARCH" | head -1 || true)
  if [ -z "$ARCH_LEDGER" ]; then
    GAPS="${GAPS}  - 治理架构 SVG 未找到「N 台账登记仓（例外名 E + Train Case T」文本\n"
  else
    ARCH_REG=$(printf '%s\n' "$ARCH_LEDGER" | grep -oE '^[0-9]+')
    ARCH_EXC=$(printf '%s\n' "$ARCH_LEDGER" | grep -oE '例外名 [0-9]+' | grep -oE '[0-9]+')
    ARCH_TC=$(printf '%s\n' "$ARCH_LEDGER" | grep -oE 'Train Case [0-9]+' | grep -oE '[0-9]+')
    [ "$ARCH_REG" = "$((DESIRED_TOTAL - BACKUP_TOTAL))" ] || GAPS="${GAPS}  - 治理架构 SVG 写 $ARCH_REG 台账登记仓，应为 $((DESIRED_TOTAL - BACKUP_TOTAL))\n"
    [ "$ARCH_EXC" = "$EXC_TOTAL" ] || GAPS="${GAPS}  - 治理架构 SVG 写例外名 $ARCH_EXC 个，应为 $EXC_TOTAL\n"
    [ "$ARCH_TC" = "$TC_TOTAL" ] || GAPS="${GAPS}  - 治理架构 SVG 写 Train Case $ARCH_TC 个，应为 $TC_TOTAL\n"
  fi
  if [ -n "$ADR_MAX" ]; then
    grep -qF "ADR-0001~$ADR_MAX" "$SVG_ARCH" || GAPS="${GAPS}  - 治理架构 SVG 的 ADR 区间未更新为 ADR-0001~$ADR_MAX\n"
  fi
fi

if [ -n "$SVG_MATRIX" ]; then
  grep -qF "「$((DESIRED_TOTAL - BACKUP_TOTAL)) + $BACKUP_TOTAL」== 总数 $DESIRED_TOTAL" "$SVG_MATRIX" || GAPS="${GAPS}  - 分档矩阵 SVG 的校验文案未同步为「$((DESIRED_TOTAL - BACKUP_TOTAL)) + $BACKUP_TOTAL」== 总数 $DESIRED_TOTAL\n"
  grep -qF "version $JSON_VERSION，$DESIRED_TOTAL 条" "$SVG_MATRIX" || GAPS="${GAPS}  - 分档矩阵 SVG 未写 desired-state 版本与条数（version $JSON_VERSION，$DESIRED_TOTAL 条）\n"
  GUIDE_MAX_SEC=$(grep -oE '^## [0-9]+\.' "$GUIDE" | grep -oE '[0-9]+' | sort -n | tail -1 || true)
  if [ -n "$GUIDE_MAX_SEC" ]; then
    grep -qF "policy §1–§$GUIDE_MAX_SEC" "$SVG_MATRIX" || GAPS="${GAPS}  - 分档矩阵 SVG 未写 policy §1–§$GUIDE_MAX_SEC（规范正文最大章节）\n"
  fi
fi

# full 模式：pending_delete 名若已不在远端（404），说明删后未按 §12 约束 3 清空
if [ "$PUBLIC_ONLY" -eq 0 ] && [ "${PEND_N:-0}" -gt 0 ]; then
  while IFS= read -r pname; do
    [ -n "$pname" ] || continue
    grep -qxF "$pname" "$TMP_DIR/remote.names" || GAPS="${GAPS}  - pending_delete 的 $pname 在远端已不存在（404），应按 §12 约束 3 同批清空三处名单与 §十二 清单\n"
  done < "$TMP_DIR/pending.names"
fi

# ---- §11 豁免表反漂移（2026-12-30 新增）------------------------------------
EXC_GAPS=$("$PY" - "$DESIRED" "$EXCL" <<'PY'
import json
import re
import sys

desired_path, excl_path = sys.argv[1], sys.argv[2]
with open(desired_path, encoding="utf-8-sig") as handle:
    repos = {r["name"]: r for r in json.load(handle)["repos"]}
with open(excl_path, encoding="utf-8") as handle:
    lines = handle.read().splitlines()


def parse_section(marker):
    heading = None
    rows = []
    declared = None
    for line in lines:
        if line.startswith("### "):
            if heading is not None:
                break
            if line.startswith(marker):
                heading = line
                match = re.search(r"（(\d+) 仓）", line)
                if match:
                    declared = int(match.group(1))
            continue
        if heading is None or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells:
            continue
        first = cells[0].strip("`").strip()
        if first == "仓库" or (first and set(first) <= {"-", ":"}):
            continue
        rows.append(first)
    return declared, rows


errors = []
for marker, label in (("### 11.1 ", "§11.1"), ("### 11.2 ", "§11.2")):
    declared, rows = parse_section(marker)
    if declared is None:
        errors.append(f"{label} 标题缺少「（N 仓）」声明或小节缺失")
        continue
    if declared != len(rows):
        errors.append(f"{label} 标题声明 {declared} 仓，表内实际 {len(rows)} 行")
    if len(rows) != len(set(rows)):
        errors.append(f"{label} 表内存在重复行")
    for name in rows:
        repo = repos.get(name)
        if repo is None:
            errors.append(f"{label} 列出的 {name} 不在 desired-state.json")
            continue
        if repo.get("lifecycle") == "archived":
            errors.append(f"{label} 仍列出已归档仓 {name}")
        if repo.get("delivery") == "backup":
            errors.append(f"{label} 列入了 backup 仓 {name}")
        if label == "§11.1" and repo.get("visibility") != "private":
            errors.append(f"{label} 的 {name} 不是私有仓")
        if label == "§11.2" and repo.get("delivery") not in ("content", "tool"):
            errors.append(f"{label} 的 {name} delivery 不属于 content/tool")
    if label == "§11.2":
        missing = sorted(
            name
            for name, repo in repos.items()
            if repo.get("delivery") == "content"
            and repo.get("lifecycle") != "archived"
            and name not in rows
        )
        if missing:
            errors.append("§11.2 漏列非归档 content 仓：" + "、".join(missing))

for item in errors:
    print(f"  - {item}")
PY
)
if [ -n "$EXC_GAPS" ]; then
  GAPS="${GAPS}EXCLUSIONS §11 豁免表与实际不一致：\n${EXC_GAPS}\n"
fi

echo "治理单一事实来源一致性检查  owner=$OWNER"
if [ "$PUBLIC_ONLY" -eq 1 ]; then
  echo "  模式：public-only（远程仅公开仓；私有 $PRIVATE_TOTAL 仓需 owner 凭据本地跑）"
else
  echo "  模式：full（远程 $REMOTE_TOTAL 仓）"
fi
echo "  desired-state：$DESIRED_TOTAL 仓（release $RELEASE_TOTAL / backup $BACKUP_TOTAL）；远程：$REMOTE_TOTAL 仓"
echo "  排除数组：EXCLUDED_FROM_REGISTRY=$REGISTRY_N（文档 $DOC_REGISTRY）；EXCLUDED_FROM_RELEASE_STANDARD=$RELEASE_N（文档 $DOC_RELEASE）"
echo "  README 分组：登记 $README_REGISTERED + 备份 $README_BACKUP = $ARITHMETIC"
echo "  文档计数：备份 zh=$DOC_BACKUP_ZH / en=$DOC_BACKUP_EN；台账=$DOC_LEDGER；规范 §2=$DOC_GUIDE_BACKUP_A §15.6=$DOC_GUIDE_BACKUP_B；lifecycle=${README_LC:-n/a}"
echo "  待删除仓（不登记）：$PEND_N 个（远端可存在，不计入未登记漂移；见 GOVERNANCE-EXCLUSIONS.md §十二）"
echo "  展示面：徽章=${BADGE:-n/a}（应 $DESIRED_TOTAL）；最大 ADR=${ADR_MAX:-n/a}；docs/INDEX 篇数=${IDX_TOTAL:-n/a}（git=${ACT_TOTAL:-n/a}）"
echo ""

if [ -n "$GAPS" ]; then
  printf 'gap：\n%b' "$GAPS"
  exit 1
fi

echo "clean：desired-state、远程仓清单、两份排除数组集合、文档硬编码计数一致"
exit 0
