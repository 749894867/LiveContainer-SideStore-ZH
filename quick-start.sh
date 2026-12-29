#!/bin/bash
# Local build only. Do not pass Apple credentials or device identifiers.
set -euo pipefail
cd "$(dirname "$0")"
die() { printf '%s\n' "$*" >&2; exit 1; }
case "${1:-check}" in check|build) ;; *) die '用法：bash quick-start.sh [check|build]' ;; esac
[ "$(uname -s)" = Darwin ] || die '构建需要 macOS、完整 Xcode 和 iOS SDK。'
export DEVELOPER_DIR="${DEVELOPER_DIR:-/Applications/Xcode.app/Contents/Developer}"
for cmd in git xcrun xcodebuild python3 ldid shasum zip unzip; do
    command -v "$cmd" >/dev/null || die "缺少工具 $cmd，请先安装并加入 PATH。"
done
[ -d "$DEVELOPER_DIR" ] || die '找不到完整 Xcode，请核对 DEVELOPER_DIR。'
[ -z "${PYTHONOPTIMIZE:-}" ] || die '请取消 PYTHONOPTIMIZE，保留 Python 自检。'
python3 -c 'import sys; assert sys.version_info >= (3, 9), "Use Python 3.9+"'
xcodebuild -version
xcrun --sdk iphoneos --show-sdk-version
shasum -a 256 -c SHA256SUMS.txt
echo '环境和文件校验完成。'
[ "${1:-check}" = build ] || exit 0
for part in LiveContainer SideStore dylibify AnisetteKit; do
    [ ! -e "$part" ] || die "已有 $part，为防覆盖，首次构建请换到干净目录。已完整 checkout 时可执行 bash build-local.sh。"
done
bash build-local.sh checkout
bash build-local.sh
python3 check-zh.py
echo '本地 IPA 已生成并通过静态检查。安装前请自行签名。'
