#!/bin/sh
set -eu
cd "$(dirname "$0")"
node test.mjs
dir=$(mktemp -d)
app="$dir/GWECFixture.app"
mkdir -p "$app/Contents/MacOS"
cat > "$app/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleIdentifier</key><string>systems.advatar.GWECFixture</string>
<key>CFBundleName</key><string>GWECFixture</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleExecutable</key><string>GWECFixture</string>
<key>CFBundleVersion</key><string>1</string>
</dict></plist>
PLIST
xcrun swiftc -swift-version 5 Fixture.swift -o "$app/Contents/MacOS/GWECFixture"
codesign --sign - "$app"
codesign --verify --strict "$app"
"$app/Contents/MacOS/GWECFixture" --self-test
echo "Synthetic fixture: $app"
if [ "${1:-}" = "--show" ]; then open "$app"; fi
