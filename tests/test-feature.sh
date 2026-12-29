#!/bin/bash
# Run from the root of a patched checkout. No signing, network, or device required.
set -euo pipefail
tests="$(cd "$(dirname "$0")" && pwd)"
src="SideStore"
if [[ ! -f "$src/SideStore/Core/SessionExpiryReminder.swift" || ! -f "$src/Dependencies/SideSign/Sources/Models/Errors.swift" ]]; then
    echo "请在已应用补丁的项目根目录运行，确保 SideStore 和 Dependencies/SideSign 源码齐全。" >&2
    exit 2
fi

umask 077
tmp="$(mktemp -d "${TMPDIR:-/tmp}/sidestore-tests.XXXXXXXX")"
trap 'rm -rf -- "$tmp"' EXIT
export TMPDIR="$tmp" CLANG_MODULE_CACHE_PATH="$tmp/modules"
python3 -B "$tests/check-wiring.py" "$tmp"

swift=(xcrun --no-cache --sdk macosx swiftc -swift-version 6 -parse-as-library -module-cache-path "$tmp/modules")
"${swift[@]}" -emit-object -emit-module -module-name SideSign \
    -emit-module-path "$tmp/SideSign.swiftmodule" "$tmp/ServerError.swift" -o "$tmp/SideSign.o"
"${swift[@]}" -I "$tmp" "$tmp/SideSign.o" "$tmp/Dates.swift" \
    "$src/SideStore/Core/SessionExpiryReminder.swift" "$tests/RegressionTests.swift" -o "$tmp/check"
"$tmp/check"
