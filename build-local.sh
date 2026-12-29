#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
export DEVELOPER_DIR="${DEVELOPER_DIR:-/Applications/Xcode.app/Contents/Developer}"
export GIT_TERMINAL_PROMPT=0
export COPYFILE_DISABLE=1
mkdir -p logs bin
case "${1:-all}" in
    checkout)
        fetch_pinned() {
            local dir="$1" owner="$2" revision="$3"
            test ! -e "$dir" || { echo "$dir already exists" >&2; exit 2; }
            git init -q "$dir"
            git -C "$dir" fetch --no-tags --depth 1 "https://github.com/$owner/$dir.git" "$revision"
            git -C "$dir" checkout --detach FETCH_HEAD
            git -C "$dir" submodule update --init --depth 1 --jobs 3
        }
        fetch_pinned LiveContainer LiveContainer 527ea7ec64b4a2ac9de4016cc7d20969a32e81f1
        fetch_pinned SideStore LiveContainer 6c257acf15ef95a47759aaf4ff73819d5305d03a
        fetch_pinned AnisetteKit mahee96 db8b41022697b6c19be8a5f01a1ce834145a2a26
        git -C AnisetteKit apply --whitespace=error "$ROOT/AnisetteKit.patch"
        fetch_pinned dylibify LiveContainer 5daf713df9fb07724510490c88aa8e00061be14a
        git -C LiveContainer apply --whitespace=error "$ROOT/Xcode-compat.patch"
        git -C SideStore apply --whitespace=error "$ROOT/SideStore.patch"
        git -C SideStore add -N -- SideStore/Core/SessionExpiryReminder.swift
        git -C SideStore/Dependencies/SideSign apply --whitespace=error "$ROOT/SideSign.patch"
        exit 0
        ;;
esac
test "$(git -C LiveContainer rev-parse HEAD)" = 527ea7ec64b4a2ac9de4016cc7d20969a32e81f1
test "$(git -C SideStore rev-parse HEAD)" = 6c257acf15ef95a47759aaf4ff73819d5305d03a
test "$(git -C SideStore/Dependencies/SideSign rev-parse HEAD)" = 752d1ef602aa792a432ffa1e71646dc1ecf7363c
test "$(git -C SideStore/Dependencies/minimuxer rev-parse HEAD)" = f7799c48a95a09ec4c94a8df58b0a55e0d8bb2bb
test "$(git -C LiveContainer/litehook rev-parse HEAD)" = a7e9f599d7f0b3d77008ad62bf10cb10dab6eca9
test "$(git -C dylibify rev-parse HEAD)" = 5daf713df9fb07724510490c88aa8e00061be14a
test "$(git -C AnisetteKit rev-parse HEAD)" = db8b41022697b6c19be8a5f01a1ce834145a2a26
git -C AnisetteKit diff HEAD | cmp - AnisetteKit.patch
git -C LiveContainer diff HEAD | cmp - Xcode-compat.patch
git -C dylibify diff --exit-code --quiet HEAD
git -C SideStore diff --ignore-submodules=all HEAD | cmp - SideStore.patch
git -C SideStore/Dependencies/SideSign diff HEAD | cmp - SideSign.patch
xcodebuild -version
xcrun --sdk iphoneos --show-sdk-version
command -v ldid
build_archive() {
    local name=$1 project=$2 archive=$3
    shift 3
    (
        cd "$name"
        xcodebuild archive -archivePath "$ROOT/$name/$archive" -project "$project.xcodeproj" \
          -scheme "$name" -sdk iphoneos -configuration Release -destination 'generic/platform=iOS' \
          -derivedDataPath "$ROOT/Derived-$name" -onlyUsePackageVersionsFromResolvedFile \
          -scmProvider system -skipPackageUpdates -jobs 6 "$@"
    ) >"logs/$name.log" 2>&1 || {
        grep -Ei 'error:|failed to|unexpectedly|not found' "logs/$name.log" | tail -12 || true
        tail -14 "logs/$name.log"
        return 1
    }
    tail -4 "logs/$name.log"
}
case "${1:-all}" in
    all|side|live|pack) ;;
    *) echo "Usage: bash build-local.sh [checkout|side|live|pack|all]" >&2; exit 2;;
esac
if [[ "${1:-all}" == all || "${1:-all}" == side ]]; then
    python3 check-local.py
    # Keep absolute C++ source filenames in compiled dependencies free of local account names.
    packages=${LC_LOCAL_SPM:-$(mktemp -d /private/tmp/lc318-spm.XXXXXXXX)}
    printf '%s\n' "$packages" > logs/package-directory.txt
    build_archive SideStore AltStore SideStore CODE_SIGNING_REQUIRED=NO AD_HOC_CODE_SIGNING_ALLOWED=YES \
        CODE_SIGNING_ALLOWED=NO DEVELOPMENT_TEAM=XYZ0123456 ORG_IDENTIFIER=com.SideStore \
        -clonedSourcePackagesDirPath "$packages" \
        "OTHER_CPLUSPLUSFLAGS=\$(inherited) -ffile-prefix-map=$packages=/build/packages"
fi
if [[ "${1:-all}" == all || "${1:-all}" == live ]]; then
    build_archive LiveContainer LiveContainer archive CODE_SIGN_IDENTITY="" CODE_SIGNING_REQUIRED=NO
fi
if [[ "${1:-all}" == all || "${1:-all}" == pack ]]; then
    xcrun --sdk macosx clang dylibify/main.m -framework Foundation -fobjc-arc -o bin/dylibify
    python3 pack-local.py
fi
