#!/usr/bin/env bash
# Tests, builds and packs dist/Bleed-<version>-windows-x64.zip for any 64-bit PC.
set -euo pipefail
cd "$(dirname "$0")/.."; . ./env.sh
v=$(sed -n 's/^    version: "\(.*\)"/\1/p' package.blood); out="dist/Bleed-$v"
for f in libmpv-2 vulkan-1 vcruntime140; do [ -f "vendor/bin/$f.dll" ] || { echo "vendor/bin/$f.dll is missing. licences/README.txt says where it comes from."; exit 1; }; done
blood test
mkdir -p "$out"
BLOOD_CPU=generic blood build bleed.main --release --lto thin -o "$out/Bleed.exe"
cp vendor/bin/*.dll "$out/"; cp -r licences LICENSE "$out/"; mkdir -p "$out/fonts"; cp assets/fonts/*.ttf "$out/fonts/"
"$SYSTEMROOT/System32/tar.exe" -a -cf "$out-windows-x64.zip" -C dist "Bleed-$v"
ls -la "$out" "$out-windows-x64.zip"; sha256sum "$out-windows-x64.zip"
