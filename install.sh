#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${TEAM_ID:?请先设置 TEAM_ID 为你在 Xcode 中的开发团队编号}"
[[ "$TEAM_ID" != YOURTEAMID && "$TEAM_ID" =~ ^[A-Za-z0-9]{10}$ ]] || { echo "请检查团队编号"; exit 1; }
export IPHONE_DROP_BUNDLE="${IPHONE_DROP_BUNDLE:-dev.iphonedrop.t$TEAM_ID}"
command -v xcodegen >/dev/null || { echo '请先运行 brew install xcodegen'; exit 1; }
(cd ios && xcodegen generate)
xcodebuild -quiet -project ios/DirectDrop.xcodeproj -scheme DirectDrop \
  -configuration Debug -destination 'generic/platform=iOS' -derivedDataPath "$PWD/.build" \
  -allowProvisioningUpdates DEVELOPMENT_TEAM="$TEAM_ID" PRODUCT_BUNDLE_IDENTIFIER="$IPHONE_DROP_BUNDLE" build
bin/iphone-drop install .build/Build/Products/Debug-iphoneos/DirectDrop.app
