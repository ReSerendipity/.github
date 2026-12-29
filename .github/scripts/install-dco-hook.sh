#!/usr/bin/env bash
# 为既有仓库安装 DCO commit-msg 钩子（权威模板 .github/scripts/templates/commit-msg）。
# 只接管 commit-msg，不改动任何 pre-push 钩子；已有非同版 commit-msg 先备份为 .bak-*。
#
# 用法：bash .github/scripts/install-dco-hook.sh <repo-root> [<repo-root> ...]
# 退出码：0=全部安装成功；1=至少一个仓库失败；2=入参/模板不可用。
set -uo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
TEMPLATE="$SCRIPT_DIR/templates/commit-msg"

err() { echo "ERROR: $*" >&2; }

[ -f "$TEMPLATE" ] || { err "找不到权威模板：$TEMPLATE"; exit 2; }
[ $# -gt 0 ] || { err "用法：bash $0 <repo-root> [<repo-root> ...]"; exit 2; }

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
  dst="$hooks_dir/commit-msg"
  if [ -f "$dst" ] && ! cmp -s "$TEMPLATE" "$dst"; then
    bak="$dst.bak-$(date +%Y%m%d%H%M%S)"
    cp "$dst" "$bak"
    echo "BACKUP $dst -> $bak"
  fi
  cp "$TEMPLATE" "$dst"
  chmod +x "$dst"
  echo "INSTALLED $root ($hooks_path/commit-msg)"
done
exit "$RC"
