#!/usr/bin/env bash
# 为既有仓库安装本地治理钩子（权威模板 .github/scripts/templates/）：
#   - commit-msg：强制 DCO Signed-off-by + 提交身份邮箱白名单（ADR-0030 / ADR-0039）
#   - pre-push（可选，--with-pre-push）：保护 main + 扫描待推送提交身份邮箱（ADR-0039）
# 默认只接管 commit-msg，不改动任何 pre-push 钩子；已有非同版文件先备份为 .bak-*。
#
# 用法：bash .github/scripts/install-dco-hook.sh [--with-pre-push] <repo-root> [<repo-root> ...]
# 退出码：0=全部安装成功；1=至少一个仓库失败；2=入参/模板不可用。
set -uo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
TEMPLATE="$SCRIPT_DIR/templates/commit-msg"
PRE_PUSH_TEMPLATE="$SCRIPT_DIR/templates/pre-push"
WITH_PRE_PUSH=0

err() { echo "ERROR: $*" >&2; }

while [ $# -gt 0 ]; do
  case "$1" in
    --with-pre-push) WITH_PRE_PUSH=1; shift ;;
    --) shift; break ;;
    -*) err "未知参数：$1"; exit 2 ;;
    *) break ;;
  esac
done

[ -f "$TEMPLATE" ] || { err "找不到权威模板：$TEMPLATE"; exit 2; }
if [ "$WITH_PRE_PUSH" -eq 1 ] && [ ! -f "$PRE_PUSH_TEMPLATE" ]; then
  err "找不到 pre-push 模板：$PRE_PUSH_TEMPLATE"
  exit 2
fi
[ $# -gt 0 ] || { err "用法：bash $0 [--with-pre-push] <repo-root> [<repo-root> ...]"; exit 2; }

install_one() {  # $1=source template $2=dst path $3=label
  local src="$1" dst="$2" label="$3"
  if [ -f "$dst" ] && ! cmp -s "$src" "$dst"; then
    local bak="$dst.bak-$(date +%Y%m%d%H%M%S)"
    cp "$dst" "$bak"
    echo "BACKUP $dst -> $bak"
  fi
  cp "$src" "$dst"
  chmod +x "$dst"
  echo "INSTALLED $label"
}

RC=0
for root in "$@"; do
  if [ ! -d "$root/.git" ]; then
    err "不是 git 仓库：$root"
    RC=1
    continue
  fi
  hooks_path=$(git -C "$root" config --get core.hooksPath 2>/dev/null || true)
  if [ -z "$hooks_path" ]; then
    hooks_path=".githooks"
    git -C "$root" config core.hooksPath "$hooks_path"
  fi
  case "$hooks_path" in
    /*) hooks_dir="$hooks_path" ;;
    *) hooks_dir="$root/$hooks_path" ;;
  esac
  mkdir -p "$hooks_dir"
  install_one "$TEMPLATE" "$hooks_dir/commit-msg" "$root ($hooks_path/commit-msg)"
  if [ "$WITH_PRE_PUSH" -eq 1 ]; then
    install_one "$PRE_PUSH_TEMPLATE" "$hooks_dir/pre-push" "$root ($hooks_path/pre-push)"
  fi
done
exit "$RC"
